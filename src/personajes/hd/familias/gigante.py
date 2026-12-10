# B_GIGANTE, el Coloso (144x168): gigante de bloques de piedra con la cabeza entre las nubes.
# Pistas que tienen que leerse: piedra (bloques con juntas, poros y musgo), enorme y alto (la cabeza pequeña
# metida entre los hombros, con nubes alrededor), brazos colgando con puños de roca y piernas como columnas.
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, union_I, mechon
from villanos_hd import curva, plano_color, MUSGO, NIEBLA

PIEDRA = tonos(["#e6ddc8", "#c2b8a2", "#9e9480", "#7c7362", "#5e5748", "#433d34", "#2a2621"], 12)
JUNTA = tonos(["#5e574a", "#423c33", "#2c2822", "#1c1914"], 6)           # el fondo de las juntas entre bloques
OJO = ["#fbffd0", "#e8f088", "#c8d250", "#8a9a2a", "#4a5414"]          # brillo amarillo verdoso de los ojos


def luz_piedra(C, m, glob, rnd, R=2.6, facetas=3, inclin=0.3, spec=0.12):
    """Luz de piedra tallada: caras casi planas (la normal del volumen grande, suavizada), un chaflán en el canto
    que recoge la luz arriba a la izquierda y la pierde abajo a la derecha, y la cara partida en facetas planas."""
    gcx, gcy, grx, gry = glob
    nx = np.clip((C.xx - gcx) / grx, -0.9, 0.9) * 0.7; ny = np.clip((C.yy - gcy) / gry, -0.9, 0.9) * 0.7
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.08, 1))
    dt = ndimage.distance_transform_edt(m); t = np.clip(dt / R, 0, 1)
    hgt = ndimage.gaussian_filter(t * R, 0.45)                              # chaflán recto: la cara de dentro queda plana
    gy, gx = np.gradient(hgt)
    nx = nx - gx * 1.6; ny = ny - gy * 1.6
    ys, xs = np.where(m)
    if facetas > 1 and len(xs) > 20:
        sem = [(xs[k], ys[k]) for k in [rnd.randrange(len(xs)) for _ in range(facetas)]]
        S = np.array(sem, float)
        cel = np.argmin((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2, axis=2)
        for k in range(facetas):
            c = (cel == k) & m
            nx[c] += rnd.uniform(-inclin, inclin); ny[c] += rnd.uniform(-inclin, inclin * 0.6)
    return C._I(nx, ny, nz, spec=spec)


def cantos(C, m, col, tono=None, luz=1, sombra=8, cara=0):
    """Aristas de la piedra. El píxel de fuera lo pisa el perfil oscuro al juntar piezas, así que la arista clara de arriba
    a la izquierda va en los dos píxeles de justo dentro; abajo a la derecha, el canto oscuro y, si cara > 0, una cara
    en sombra de ese ancho (la piedra tallada tiene canto, no es una almohada)."""
    fuera = lambda dy, dx: ~np.roll(np.roll(m, dy, 0), dx, 1)
    tl1 = m & fuera(1, 1); tl2 = m & fuera(2, 2) & ~tl1; tl3 = m & fuera(3, 3) & ~tl1 & ~tl2
    br = m & fuera(-1, -1) & ~tl1
    col = col.astype(float)
    if cara:
        for w, fac in ((cara, 0.84), (max(1, cara - 2), 0.74)):
            band = m & fuera(-w, -w) & ~tl1 & ~tl2
            col[band] *= fac
    t = np.array(rgb(tono), float) if tono else None
    for msk, k in ((tl3, luz + 2), (tl2, luz), (tl1, luz), (br, sombra)):
        c = np.array(rgb(PIEDRA[k]), float)
        if t is not None: c = c * 0.82 + t * 0.18
        col[msk] = c
    return col.astype(np.uint8)


# canteras: cada bloque toma un poco de una piedra distinta (ocre, gris frío, verdosa, rojiza)
CANTERAS = ["#a88c60", "#7e8288", "#7c8a68", "#9a7866", "#8a8070", "#a8a088"]


def bloque(C, cx, cy, w, h, rnd, ang=0.0, f=1.0, glob=None, tono=None, redondo=0.45, facetas=3, R=2.6, cara=4, inclin=0.42):
    """Un bloque de piedra tallado y gastado: esquinas romas y desconchadas, cantos algo irregulares,
    canto biselado con arista clara y cara en facetas planas."""
    pts = []
    for k, (ux, uy) in enumerate([(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)]):
        j = 0.0 if k % 2 else redondo
        x = ux * (1 - j * 0.45) * w / 2 + rnd.uniform(-1, 1) * w * 0.06
        y = uy * (1 - j * 0.45) * h / 2 + rnd.uniform(-1, 1) * h * 0.07
        c, s = math.cos(ang), math.sin(ang)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    m = C.poly(curva(pts, 6))
    if rnd.random() < 0.6:                                                   # una esquina desconchada
        q = pts[rnd.choice([0, 2, 4, 6])]
        m &= ~C.elipse(q[0], q[1], min(w, h) * 0.18, min(w, h) * 0.14, rot=rnd.uniform(0, 3))
    I = luz_piedra(C, m, glob or (cx - w * 0.1, cy - h * 0.1, w * 0.9, h * 0.9), rnd, R=R, facetas=facetas, inclin=inclin)
    tono = tono or rnd.choice(CANTERAS)
    f = f * rnd.uniform(0.9, 1.0)
    col = C.color(np.clip(I * f, 0, 1), PIEDRA, dither=0.3)
    col = np.clip(col * 0.8 + np.array(rgb(tono)) * 0.2, 0, 255).astype(np.uint8)
    col = cantos(C, m, col, tono, luz=1 if f > 0.9 else 3, sombra=9, cara=cara if min(w, h) > 14 else 0)
    C.pieza(m, col, perfil=PIEDRA[11])
    return m


def canto(C, cx, cy, rx, ry, rnd, f=1.0, tono=None, ang=0.0, R=None, facetas=2, perfil=PIEDRA[11], redondez=0.5):
    """Canto rodado: contorno ovalado e irregular, volumen redondo con facetas suaves y arista clara arriba a la izquierda."""
    n = 7; a0 = rnd.uniform(0, 1)
    pts = []
    for k in range(n):
        a = a0 + k * 2 * math.pi / n
        r = 1 + rnd.uniform(-0.1, 0.08)
        u, v = math.cos(a) * rx * r, math.sin(a) * ry * r
        pts.append((cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)))
    m = C.poly(curva(pts, 6))
    I = luz_piedra(C, m, (cx - rx * 0.2, cy - ry * 0.25, rx * 1.05, ry * 1.05), rnd, R=R or min(rx, ry) * 0.6, facetas=facetas, inclin=0.2)
    I = I * (1.05 - redondez) + C.I_esfera(cx - rx * 0.25, cy - ry * 0.3, rx * 1.1, ry * 1.1, spec=0.3) * redondez
    tono = tono or rnd.choice(CANTERAS)
    col = C.color(np.clip(I * f, 0, 1), PIEDRA, dither=0.25)
    col = np.clip(col * 0.8 + np.array(rgb(tono)) * 0.2, 0, 255).astype(np.uint8)
    col = cantos(C, m, col, tono, luz=1 if f > 0.9 else 3, sombra=9)
    C.pieza(m, col, perfil=perfil)
    return m


def poros(C, m, n, rnd, dist=6):
    """Roca porosa: grupos de hoyos de 1 a 3 px; dentro en sombra (más honda arriba a la izquierda)
    y el labio de abajo a la derecha, claro."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=3))
    if not len(xs): return
    formas = [[(0, 0)], [(0, 0), (1, 0)], [(0, 0), (1, 0), (0, 1), (1, 1)], [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (0, 1)]]
    hechos = []
    for _ in range(max(1, n // 3) * 6):
        if len(hechos) >= n: break
        k = rnd.randrange(len(xs)); x0, y0 = int(xs[k]), int(ys[k])
        if any(abs(x0 - a) + abs(y0 - b) < dist * 2 for a, b in hechos): continue
        for j in range(rnd.randint(3, 6)):                                   # un grupo de hoyos
            x, y = x0 + rnd.randint(-3, 3), y0 + rnd.randint(-2, 2)
            forma = rnd.choice(formas if j == 0 else formas[:2] + formas[4:])
            pix = [(x + dx, y + dy) for dx, dy in forma]
            if not all(0 <= py + 1 < C.h and 0 <= px + 1 < C.w and m[py, px] for px, py in pix): continue
            hechos.append((x, y))
            base = C.rgb[y, x].astype(float)
            lab = {(px + 1, py + 1) for px, py in pix} | {(px + 1, py) for px, py in pix if (px + 1, py + 1) in pix}
            for px, py in lab - set(pix):
                if m[py, px]: C.rgb[py, px] = np.clip(C.rgb[py, px].astype(float) * 1.22 + 14, 0, 255).astype(np.uint8)
            for i, (px, py) in enumerate(pix):
                C.rgb[py, px] = (base * (0.42 if i == 0 else 0.6)).astype(np.uint8)


def grieta(C, pts, m, ancho=1.0):
    """Grieta con grosor: fondo oscuro, sombra a su izquierda de arriba y labio claro abajo a la derecha."""
    g = np.zeros(m.shape, bool)
    for a, b in zip(pts, pts[1:]): g |= C.capsula(a, b, ancho * 0.6)
    g &= m
    lab = ndimage.shift(g.astype(float), (1, 1), order=0) > 0
    C.rgb[lab & m & ~g] = np.clip(C.rgb[lab & m & ~g] * 1.25 + 12, 0, 255).astype(np.uint8)
    C.rgb[g] = (C.rgb[g] * 0.42).astype(np.uint8)


def musgo(C, x0, x1, ytop, rnd, n=14, colgando=4, solo=None):
    """Mata de musgo que crece encima de un bloque: hebras cortas hacia arriba y alguna que cuelga por el canto."""
    for k in range(n):
        x = x0 + (x1 - x0) * (k + rnd.uniform(0.1, 0.9)) / n; y = ytop(x) + rnd.uniform(-0.5, 1.2)
        mechon(C, x, y + 1, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(2, 4.2), rnd.uniform(1.3, 1.9), MUSGO, MUSGO[6])
    for k in range(colgando):
        x = x0 + (x1 - x0) * rnd.uniform(0.1, 0.9); y = ytop(x)
        mechon(C, x, y + 1, math.pi / 2 + rnd.uniform(-0.25, 0.25), rnd.uniform(4, 8), 1.4, MUSGO, MUSGO[6], solo=solo)


def nube(C, bolas, f=1.0):
    m, I = union_I(C, bolas, spec=0.0, mezcla=0.6)
    C.pieza(m, C.color(np.clip((I * 0.8 + 0.22) * f, 0, 1), NIEBLA, dither=0.45), perfil=NIEBLA[8])
    return m


def gigante():
    C = Comp(144, 168); rnd = random.Random(24)
    TOR = (58, 64, 58, 66)                                                  # el volumen del torso: la luz cae a la derecha y abajo
    nubes = []

    # ---- nubes de detrás: la cabeza asoma entre ellas
    nubes.append(nube(C, [(18, 26, 14, 8), (34, 18, 13, 9), (30, 30, 12, 6), (8, 34, 8, 5)], 0.86))
    nubes.append(nube(C, [(110, 16, 14, 9), (126, 24, 14, 8), (136, 32, 8, 5), (112, 30, 12, 6)], 0.82))
    nubes.append(nube(C, [(54, 14, 12, 7), (72, 8, 14, 7), (90, 12, 12, 7)], 0.76))

    # ---- piernas: un núcleo oscuro (las juntas) y encima tres piedras apiladas que sobresalen del contorno,
    #      cada una con su anchura y su ladeo; la rodilla es un canto rodado que monta sobre muslo y espinilla
    for x, f in ((52, 0.95), (92, 0.84)):
        d = -1 if x < 72 else 1                                                # hacia fuera
        G = (x - 6, 128, 22, 60)
        nucleo = C.capsula((x, 116), (x + d, 154), 11)
        C.pieza(nucleo, C.color(C.I_cil_v(x, 11) * 0.5, JUNTA), perfil=PIEDRA[11])
        bloque(C, x - d * 1.5, 151, 29, 16, rnd, ang=-d * 0.08, f=f, glob=G, redondo=0.6)            # espinilla
        bloque(C, x + d * 1.5, 124, 33, 18, rnd, ang=d * 0.07, f=f, glob=G, redondo=0.55)            # muslo
        canto(C, x + d * 2.5, 138, 16.5, 7.8, rnd, f=f * 1.04, ang=d * 0.1, tono="#8a8070")                             # rodilla
        # el pie: empeine abombado y gastado, y delante tres dedos de piedra de tamaños distintos que se solapan
        px_ = x + d * 3
        GP = (px_ - 8, 156, 26, 12)
        bloque(C, px_, 159.5, 34, 11, rnd, f=f, glob=GP, redondo=0.95, R=3.4)
        for dx, rx, ry, dy in [(-11.5, 4.4, 3.4, 0.5), (-4, 5.4, 4.0, 0.0), (5.5, 6.8, 4.5, -0.3)]:
            dx = -dx * d                                                      # de fuera hacia dentro: el dedo gordo, dentro
            canto(C, px_ + dx, 161.8 + dy, rx, ry, rnd, f=f * 1.03, ang=rnd.uniform(-0.15, 0.15), redondez=0.7)
        sombra = C.elipse(px_, 166.6, 21, 2.0) & (C.dueno >= 0)                     # donde pisa, la piedra se oscurece
        C.oscurece(sombra, 0.75)
        for dx, dy, r in [(-21, 163.5, 2.8), (22, 165.2, 1.9)]:                     # cascotes del suelo
            m = C.elipse(px_ + dx * -d, dy, r * 1.3, r)
            C.pieza(m, C.color(C.I_esfera(px_ - dx * d - 0.6, dy - 0.6, r * 1.3, r, spec=0.2) * f, PIEDRA, dither=0.1), perfil=PIEDRA[11])

    # ---- brazos: cantos rodados de tamaños distintos, ensartados de hombro a muñeca; sobresalen del contorno
    #      cada uno a su manera, el codo es una piedra que asoma hacia fuera y atrás, y entre ellos se ve el núcleo.
    #      Se pintan de abajo arriba: cada piedra de arriba monta sobre la de abajo y le echa su sombra.
    for d, f in ((-1, 1.0), (1, 0.84)):
        X = lambda x: 72 + d * (x - 72)
        nucleo = C.capsula((X(26), 66), (X(20), 124), 9)
        C.pieza(nucleo, C.color(C.I_cil((X(26), 66), (X(20), 124), 9) * 0.42, JUNTA), perfil=PIEDRA[11])
        r2 = random.Random(70 + d)
        #        x      y    rx    ry   giro  redondez  tono
        for (x, y, rx, ry, a, rd, t) in [(21.5, 124.5, 9.5, 5.6, 0.06, 0.6, "#8a8070"),           # muñeca
                                         (13.2, 117.0, 4.6, 6.2, 0.25, 0.7, None),               # lasca de fuera del antebrazo
                                         (21.0, 112.5, 11.0, 8.6, -0.12, 0.5, None),              # antebrazo
                                         (15.5, 101.5, 7.4, 6.0, 0.5, 0.8, "#8a8070"),            # codo, hacia fuera
                                         (24.0, 99.5, 6.0, 5.0, -0.3, 0.6, None),                # piedra de dentro del codo
                                         (20.5, 89.5, 10.0, 8.4, -0.22, 0.55, None),              # bíceps
                                         (14.5, 81.0, 5.2, 6.4, 0.2, 0.7, None),                 # lasca de fuera del hombro
                                         (25.0, 76.0, 11.0, 11.5, 0.15, 0.45, "#8a8070")]:        # el brazo, bajo el hombro
            canto(C, X(x), y, rx, ry, r2, f=f * (1.0 if rx > 6 else 0.94), tono=t, ang=d * a, facetas=3, redondez=rd)

    # ---- el torso: un núcleo oscuro (que se ve en las juntas) y encima los bloques, trabados como un muro
    tor = C.poly(curva([(30, 60), (52, 50), (92, 50), (114, 60), (120, 96), (110, 122), (72, 126), (34, 122), (24, 96)], 8))
    C.pieza(tor, C.color(C.I_borde(tor) * 0.4, JUNTA), perfil=PIEDRA[11])
    for (cx, cy, w, h, a, t) in [(28, 96, 16, 36, 0.06, None), (116, 96, 16, 36, -0.06, None),               # costados
                                 (53, 119, 40, 21, 0.03, "#8a8070"), (92, 119, 38, 21, -0.04, None),         # cadera
                                 (39, 97, 31, 28, -0.04, None), (72, 98, 34, 28, 0.02, "#7a7466"), (105, 97, 31, 28, 0.05, None),   # barriga
                                 (51, 73, 46, 30, 0.05, None), (94, 73, 44, 30, -0.05, "#8a8070")]:          # pecho
        bloque(C, cx, cy, w, h, rnd, ang=a, glob=TOR, tono=t, facetas=4)
    # ---- hombros: dos peñascos que tapan el nacimiento de los brazos
    for d, f in ((-1, 1.0), (1, 0.9)):
        cx = 72 + d * 42
        bloque(C, cx, 60, 34, 30, rnd, ang=d * 0.22, f=f, redondo=0.62, glob=(cx - 9, 54, 24, 24), facetas=4, R=4, tono="#8a8070")
    # ---- la piedra del cuello, entre los hombros, donde se encaja la cabeza
    bloque(C, 72, 57, 30, 13, rnd, glob=(66, 54, 30, 16), redondo=0.4)

    # ---- puños de roca, colgando con los nudillos hacia delante: primero los dedos doblados (más oscuros, debajo),
    #      encima el dorso de la mano, luego la fila de nudillos (esferas de tamaños distintos, cada una con su brillo)
    #      y el pulgar que cruza por el lado de dentro
    for d, f in ((-1, 1.0), (1, 0.84)):
        X = lambda x: 72 + d * (x - 72)
        dentro = 1 if X(19) < 72 else -1
        cx = X(19)
        r2 = random.Random(90 + d)
        #        dx    dy   r    largo   (del meñique, fuera, al índice, dentro): en arco, los de en medio más bajos
        nud = [(-8.8, 1.6, 3.2, 2.0), (-3.6, 0.2, 4.4, 3.2), (2.2, 0.6, 4.7, 2.8), (7.8, 2.0, 3.6, 2.2)]
        for dx, dy, r, L in nud:                                                            # yemas de los dedos doblados
            p0 = (cx + dx * dentro, 141 + dy); p1 = (cx + dx * dentro + dentro * 0.8, 141.5 + dy + L)
            dm = C.capsula(p0, p1, r * 0.8, r * 0.66)
            I = C.I_cil(p0, p1, r * 0.8, spec=0.25) * 0.7 + C.I_esfera(p1[0] - 1, p1[1] - 1, r, r) * 0.3
            col = C.color(np.clip(I * f * 0.8, 0, 1), PIEDRA, dither=0.15)
            C.pieza(dm, col, perfil=PIEDRA[11])
        canto(C, cx, 130.5, 12.5, 7.6, r2, f=f, ang=d * 0.05, tono="#8a8070", facetas=3, redondez=0.55)   # el dorso
        for k in (0, 3, 1, 2):                                                             # nudillos: esferas de piedra; los
            dx, dy, r, L = nud[k]                                                          # gordos de en medio, delante
            x, y = cx + dx * dentro, 137.4 + dy
            pts = [(x + math.cos(t) * r * (1 + r2.uniform(-0.07, 0.05)), y + math.sin(t) * r * 0.98 * (1 + r2.uniform(-0.07, 0.05)))
                   for t in np.linspace(0, 2 * math.pi, 8, endpoint=False) + r2.uniform(0, 1)]
            m = C.poly(curva(pts, 6))
            I = C.I_esfera(x - r * 0.25, y - r * 0.3, r * 1.1, r * 1.0, spec=0.45, brillo=9)
            col = C.color(np.clip((I - 0.12) * 1.25 * f, 0, 1), PIEDRA, dither=0.12)
            col = np.clip(col * 0.84 + np.array(rgb("#8a8070")) * 0.16, 0, 255).astype(np.uint8)
            C.pieza(m, col, perfil=PIEDRA[11])
            hx, hy = x - r * 0.4, y - r * 0.42                                                  # el brillo del nudillo
            C.px([(hx, hy)], PIEDRA[1] if f > 0.9 else PIEDRA[2])
            if r > 3.5: C.px([(hx + 1, hy), (hx, hy + 1)], PIEDRA[3])
        # el pulgar: sale del dorso por dentro, baja y se dobla por delante del índice
        pa, pm, pb = (cx + dentro * 12, 129), (cx + dentro * 12.8, 136.5), (cx + dentro * 9.6, 143)
        for (p0, p1, r0, r1) in ((pa, pm, 4.4, 4.0), (pm, pb, 4.0, 3.5)):
            pul = C.capsula(p0, p1, r0, r1)
            I = C.I_cil(p0, p1, r0, spec=0.3) * 0.65 + luz_piedra(C, pul, (p0[0] - 2, p0[1] + 3, 8, 8), r2, R=2, facetas=1) * 0.4
            col = C.color(np.clip(I * f, 0, 1), PIEDRA, dither=0.2)
            C.pieza(pul, cantos(C, pul, col, "#8a8070", luz=1, sombra=9), perfil=PIEDRA[11])
        canto(C, pb[0] - dentro * 0.4, pb[1] + 1.8, 3.9, 3.4, r2, f=f * 1.05, facetas=1, redondez=0.9)      # la yema del pulgar
        C.px([(pb[0] - dentro * 0.4 - 1.5, pb[1] + 0.4)], PIEDRA[1])

    # ---- la cabeza: pequeña para el cuerpo; cráneo tallado, pómulos, nariz de cuña y una quijada aparte
    quij = bloque(C, 72, 51, 26, 11, rnd, redondo=0.45, glob=(66, 48, 20, 12))
    cab_m, _ = union_I(C, [(72, 33, 14.5, 14), (63, 42, 6.5, 6), (81, 42, 6.5, 6), (72, 44, 12, 5)])
    cab_m &= ~C.elipse(57, 20, 5, 4)                                                       # una lasca saltada del cráneo
    C.pieza(cab_m, C.color(np.clip(luz_piedra(C, cab_m, (68, 30, 18, 24), rnd, R=3, facetas=4, inclin=0.25) * 0.85 + 0.14, 0, 1), PIEDRA, dither=0.35), perfil=PIEDRA[11])
    for x, d in ((57.5, -1), (86.5, 1)):                                                   # orejas: lascas de piedra
        o = C.elipse(x, 38, 3.2, 5.4, rot=d * 0.15)
        C.pieza(o, C.color(C.I_esfera(x - 1, 37, 3.2, 5.4, spec=0.1) * (1 if d < 0 else 0.8), PIEDRA, dither=0.2), perfil=PIEDRA[11])
        C.pieza(C.elipse(x + d * 0.3, 38.5, 1.3, 2.8) & o, C.color(C.I_esfera(x, 39, 1.3, 2.8) * 0.45, PIEDRA, dither=0))
    # los ojos, hundidos bajo la ceja: cuenca honda, brillo propio que alumbra el fondo de la cuenca,
    # pupila rasgada, reflejo, y los párpados de piedra con grosor
    for ex, ey, ff in ((65.5, 37.8, 1.0), (78.5, 37.8, 0.9)):
        C.oscurece(C.elipse(ex, ey + 0.2, 6.0, 4.3) & cab_m, 0.6)
        C.oscurece(C.elipse(ex, ey + 0.2, 5.2, 3.6) & cab_m, 0.55)
        C.oscurece(C.elipse(ex + 0.3, ey + 0.3, 4.4, 3.0) & cab_m, 0.6)
        C.tinte(C.elipse(ex, ey + 1.6, 5.2, 2.4) & cab_m & (C.yy > ey + 1), "#b0c040", 0.22 * ff)   # el ojo alumbra la cuenca
        C.pieza(C.elipse(ex, ey, 3.8, 2.6), plano_color(C, "#0e0c08"))
        di = np.sqrt(((C.xx - ex + 0.5) / 3.3) ** 2 + ((C.yy - ey + 0.3) / 2.2) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(OJO): col[di >= k / len(OJO)] = rgb(c)
        C.pieza(C.elipse(ex, ey, 3.3, 2.15), (col * ff).astype(np.uint8))
        C.pieza(C.elipse(ex + 0.4, ey + 0.3, 0.75, 1.7), plano_color(C, "#141806"))      # pupila rasgada
        # párpado de arriba: una lasca que tapa el tercio de arriba, con su canto de abajo en sombra
        lid = C.poly(curva([(ex - 4.8, ey - 0.4), (ex - 2.2, ey - 3.3), (ex + 2.6, ey - 3.3), (ex + 4.8, ey - 1.0),
                            (ex + 3.0, ey - 1.0), (ex + 0.2, ey - 1.5), (ex - 2.8, ey - 0.8)], 6))
        Il = C.I_esfera(ex - 1.2, ey - 3.6, 5.2, 3.0, spec=0.2) * ff
        Il = Il - 0.25 * np.clip((C.yy - (ey - 1.6)) / 1.2, 0, 1)
        C.pieza(lid, C.color(np.clip(Il, 0, 1), PIEDRA, dither=0))
        # párpado de abajo: un reborde que recoge la luz del ojo
        inf = C.poly(curva([(ex - 3.9, ey + 1.6), (ex, ey + 2.3), (ex + 3.9, ey + 1.5), (ex + 3.2, ey + 3.3), (ex, ey + 3.8), (ex - 3.2, ey + 3.2)], 5))
        Ii = C.I_esfera(ex - 1, ey + 1.6, 5, 2.2, spec=0.1) * 0.85 * ff
        col = C.color(np.clip(Ii, 0, 1), PIEDRA, dither=0)
        col = np.clip(col * 0.85 + np.array(rgb("#b0c040")) * 0.15, 0, 255).astype(np.uint8)
        C.pieza(inf, col)
        C.px([(ex - 1.6, ey + 0.2)], "#fcffe4" if ff > 0.95 else "#f0f8c0")             # el brillo, bajo el párpado
        C.oscurece((C.elipse(ex, ey + 0.3, 5.4, 2.8) & ~C.elipse(ex, ey, 3.9, 2.7) & ~inf & ~lid) & cab_m, 0.7)   # el fondo de la cuenca
        C.px([(ex + 0.5, ey + 0.2), (ex + 0.5, ey + 1.1)], "#0a0c02")                      # la pupila, que asome
    ceja = C.poly(curva([(57.5, 33.5), (64, 29.5), (72, 31.5), (80, 29.5), (86.5, 33.5), (85, 35.6), (78.5, 34.4), (72, 35.2), (65.5, 34.4), (59, 35.6)], 6))
    Ic = luz_piedra(C, ceja, (66, 30, 16, 8), rnd, R=1.8, facetas=2)
    col = C.color(np.clip(Ic, 0, 1), PIEDRA, dither=0.2)
    C.pieza(ceja, cantos(C, ceja, col, "#8a8070", luz=1, sombra=9), perfil=PIEDRA[11])
    # la nariz: cuña con el canto iluminado y las aletas en sombra
    nariz = C.poly(curva([(70.5, 36), (73.5, 36), (76, 44), (72, 46), (68, 44)], 5))
    C.pieza(nariz, C.color(C.I_cil((71, 36), (71, 46), 4.5, spec=0.2), PIEDRA, dither=0.2), perfil=PIEDRA[11])
    C.trazo([(71, 37), (70, 43)], PIEDRA[1], solo=nariz)
    C.px([(69, 45), (75, 45)], PIEDRA[10])
    # la boca: una grieta honda entre la cara y la quijada; labio de arriba en sombra bajo la nariz,
    # labio de abajo grueso con el canto de arriba iluminado, y las comisuras hundidas
    sup = C.poly(curva([(62.5, 47.4), (67, 46.4), (72, 46.8), (77, 46.4), (81.5, 47.4), (80, 48.6), (72, 48.3), (64, 48.6)], 6))
    Is = C.I_cil_h(46.9, 2.0, spec=0.1) * 0.8 + 0.12
    C.pieza(sup, C.color(np.clip(Is, 0, 1), PIEDRA, dither=0.2))
    boca = C.poly(curva([(61.5, 48.4), (66, 47.9), (72, 48.4), (78, 47.9), (82.5, 48.4), (82.5, 50.2), (78, 50.4), (72, 51.0), (66, 50.4), (61.5, 50.2)], 6))
    Ib = np.clip(0.25 + 0.5 * np.clip((C.yy - 48) / 2.5, 0, 1) * (1 - np.abs(C.xx - 72) / 12), 0, 1)
    C.pieza(boca, C.color(Ib, ["#4a3a2c", "#3a2e24", "#2a221a", "#1c1610", "#120e0a"], dither=0.2))
    inf = C.poly(curva([(63.5, 50.6), (68, 50.8), (72, 51.3), (76, 50.8), (80.5, 50.6), (79, 53.0), (72, 54.0), (65, 53.0)], 6))
    Ii = np.clip(C.I_esfera(70, 50.4, 10, 3.6, spec=0.3) * 1.1 + 0.05, 0, 1)
    col = C.color(np.clip(Ii, 0, 1), PIEDRA, dither=0.15)
    C.pieza(inf, cantos(C, inf, col, "#8a8070", luz=1, sombra=8))
    C.oscurece(C.poly(curva([(64, 53.6), (72, 54.8), (80, 53.6), (78, 55.4), (72, 56.2), (66, 55.4)], 5)) & ~inf, 0.7)   # sombra del labio en el mentón
    for x, dd in ((61.5, -1), (82.5, 1)):                                                   # comisuras: hoyo y arruga que baja
        C.pieza(C.elipse(x, 49.3, 1.4, 1.2), plano_color(C, "#16120e"))
        grieta(C, [(x + dd * 0.4, 50.4), (x + dd * 1.2, 53)], C.dueno >= 0, ancho=1.2)
    C.trazo([(67, 55), (72, 55.6), (77, 55)], PIEDRA[8], solo=quij)                         # el mentón

    # ---- textura: poros y grietas solo en la piedra (no en las nubes)
    nube_m = np.zeros((C.h, C.w), bool)
    for m in nubes: nube_m |= m
    piedra = (C.dueno >= 0)
    cara = C.elipse(72, 43, 16, 13)
    for k, (m, _) in enumerate(C.piezas):
        vis = (C.dueno == k) & ~nube_m & ~cara                                         # la cara, limpia: que se lean ojos y boca
        if vis.sum() > 120: poros(C, vis, int(vis.sum() / 58), rnd, dist=5)
    for pts in [[(44, 64), (48, 70), (46, 76)], [(100, 92), (104, 98), (102, 104)], [(60, 114), (64, 120)], [(20, 110), (24, 116), (22, 122)],
                [(118, 82), (121, 90)], [(90, 140), (93, 146), (91, 152)], [(48, 142), (52, 148)], [(78, 62), (84, 66)], [(74, 22), (78, 27)]]:
        grieta(C, pts, piedra & ~nube_m)

    # ---- musgo en los hombros, la cabeza y los cantos de arriba del pecho
    musgo(C, 18, 46, lambda x: 47 + abs(x - 31) * 0.42, rnd, n=16, colgando=4)
    musgo(C, 100, 126, lambda x: 47 + abs(x - 113) * 0.42, rnd, n=13, colgando=3)
    musgo(C, 65, 79, lambda x: 20 + abs(x - 72) * 0.22, rnd, n=8, colgando=0)
    musgo(C, 34, 58, lambda x: 60.5 + (x - 34) * 0.04, rnd, n=8, colgando=2)

    # ---- nubes de delante: jirones que tapan los cantos de los hombros
    nube(C, [(6, 46, 7, 4), (16, 44, 9, 5), (26, 47, 7, 4)], 0.92)
    nube(C, [(120, 46, 8, 4), (130, 43, 9, 5), (139, 46, 5, 3.5)], 0.86)
    return C


GUIONES = {"B_GIGANTE": gigante}
