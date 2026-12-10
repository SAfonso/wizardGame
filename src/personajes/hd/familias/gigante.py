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
    """Luz de piedra tallada: la normal del volumen grande (glob = elipse del torso, la pierna...), un canto biselado
    que recoge la luz arriba a la izquierda y la pierde abajo a la derecha, y la cara partida en facetas planas."""
    gcx, gcy, grx, gry = glob
    nx = np.clip((C.xx - gcx) / grx, -0.9, 0.9); ny = np.clip((C.yy - gcy) / gry, -0.9, 0.9)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.08, 1))
    dt = ndimage.distance_transform_edt(m); t = np.clip(dt / R, 0, 1)
    hgt = ndimage.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * R, 0.7)
    gy, gx = np.gradient(hgt)
    nx = nx - gx * 1.3; ny = ny - gy * 1.3
    ys, xs = np.where(m)
    if facetas > 1 and len(xs) > 20:
        sem = [(xs[k], ys[k]) for k in [rnd.randrange(len(xs)) for _ in range(facetas)]]
        S = np.array(sem, float)
        cel = np.argmin((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2, axis=2)
        for k in range(facetas):
            c = (cel == k) & m
            nx[c] += rnd.uniform(-inclin, inclin); ny[c] += rnd.uniform(-inclin, inclin * 0.6)
    return C._I(nx, ny, nz, spec=spec)


def bloque(C, cx, cy, w, h, rnd, ang=0.0, f=1.0, glob=None, tono=None, redondo=0.45, facetas=3, R=2.6):
    """Un bloque de piedra tallado y gastado: esquinas romas y desconchadas, cantos algo irregulares,
    canto biselado con luz y cara en facetas planas."""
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
    I = luz_piedra(C, m, glob or (cx - w * 0.1, cy - h * 0.1, w * 0.9, h * 0.9), rnd, R=R, facetas=facetas)
    col = C.color(np.clip(I * f, 0, 1), PIEDRA, dither=0.35)
    if tono:                                                                # cada bloque de una cantera algo distinta
        col = np.clip(col * 0.88 + np.array(rgb(tono)) * 0.12, 0, 255).astype(np.uint8)
    C.pieza(m, col, perfil=PIEDRA[11])
    return m


def poros(C, m, n, rnd, dist=4):
    """Poros de la roca: hoyos con su sombra arriba a la izquierda y el labio de abajo a la derecha claro."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=2))
    if not len(xs): return
    hechos = []
    for _ in range(n * 6):
        if len(hechos) >= n: break
        k = rnd.randrange(len(xs)); x, y = int(xs[k]), int(ys[k])
        if any(abs(x - a) + abs(y - b) < dist for a, b in hechos): continue
        hechos.append((x, y))
        base = C.rgb[y, x].astype(float)
        osc = (base * 0.55).astype(np.uint8); cla = np.clip(base * 1.28 + 10, 0, 255).astype(np.uint8)
        C.rgb[y, x] = osc
        if rnd.random() < 0.45 and m[y, x + 1]: C.rgb[y, x + 1] = osc; C.rgb[y + 1, x + 2] = cla if m[y + 1, x + 2] else C.rgb[y + 1, x + 2]
        if m[y + 1, x + 1]: C.rgb[y + 1, x + 1] = cla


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

    # ---- piernas: columnas de tres piedras (muslo, rodilla, espinilla) y un pie ancho que pisa entre cascotes
    for x, f in ((52, 0.95), (92, 0.84)):
        G = (x - 6, 128, 22, 60)
        nucleo = C.capsula((x, 116), (x, 156), 13)
        C.pieza(nucleo, C.color(C.I_cil_v(x, 13) * 0.45, PIEDRA), perfil=PIEDRA[11])
        bloque(C, x + 1, 146, 27, 19, rnd, ang=0.04, f=f, glob=G)
        bloque(C, x, 133, 23, 11, rnd, ang=-0.05, f=f, glob=G, redondo=0.35)
        bloque(C, x - 1, 122, 29, 16, rnd, ang=0.05, f=f, glob=G, tono="#8a8070")
        px_ = x + (-3 if x < 70 else 3)
        pie = bloque(C, px_, 159.5, 35, 12, rnd, f=f, glob=(px_ - 8, 154, 26, 14), redondo=0.45)
        C.oscurece(pie & (C.yy > 163), 0.8)
        for dx, dy, r in [(-17, 164, 2.6), (-12, 165.6, 1.8), (17, 164.5, 2.4), (12, 166, 1.6)]:      # cascotes del suelo
            m = C.elipse(px_ + dx, dy, r * 1.3, r)
            C.pieza(m, C.color(C.I_esfera(px_ + dx - 0.6, dy - 0.6, r * 1.3, r, spec=0.2) * f, PIEDRA, dither=0.1), perfil=PIEDRA[11])

    # ---- brazos: brazo, codo y antebrazo de piedra, que nacen tapados por los hombros
    for d, f in ((-1, 1.0), (1, 0.84)):
        X = lambda x: 72 + d * (x - 72)
        G = (X(18) - 6, 92, 20, 60)
        nucleo = C.capsula((X(26), 64), (X(18), 120), 11)
        C.pieza(nucleo, C.color(C.I_cil((X(26), 64), (X(18), 120), 11) * 0.45, PIEDRA), perfil=PIEDRA[11])
        bloque(C, X(24), 82, 22, 27, rnd, ang=d * 0.12, f=f, glob=G)
        bloque(C, X(18.5), 102.5, 19, 10, rnd, ang=d * 0.1, f=f, glob=G, redondo=0.35)
        bloque(C, X(18), 116, 26, 22, rnd, ang=d * 0.05, f=f, glob=G, tono="#8a8070")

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
        bloque(C, cx, 60, 34, 30, rnd, ang=d * 0.22, f=f, redondo=0.62, glob=(cx - 9, 54, 24, 24), facetas=4, R=4)
    # ---- la piedra del cuello, entre los hombros, donde se encaja la cabeza
    bloque(C, 72, 57, 30, 13, rnd, glob=(66, 54, 30, 16), redondo=0.4)

    # ---- puños de roca: palma, cuatro dedos doblados con nudillos y el pulgar cruzado por delante
    for d, f in ((-1, 1.0), (1, 0.84)):
        X = lambda x: 72 + d * (x - 72)
        bloque(C, X(19), 132, 24, 21, rnd, ang=d * 0.05, f=f, redondo=0.4, glob=(X(19) - 6, 128, 18, 18))
        for k, (y, r, lx) in reversed(list(enumerate([(130.5, 4.0, 10), (137.4, 4.3, 11), (144.2, 4.0, 10), (150, 3.3, 8)]))):
            a, b = (X(21), y), (X(21 - lx), y + 1)
            dm = C.capsula(a, b, r, r * 0.92)
            I = C.I_cil(a, b, r, spec=0.3) * 0.7 + luz_piedra(C, dm, (X(21 - lx * 0.5) - 2, y - 1, 14, 9), rnd, R=1.5, facetas=1) * 0.35
            C.pieza(dm, C.color(np.clip(I * f, 0, 1), PIEDRA, dither=0.25), perfil=PIEDRA[11])
            kx = X(21 - lx) + d * 1.2
            C.px([(kx, y - r * 0.6), (kx + 1, y - r * 0.7)], PIEDRA[1])                       # el canto del nudillo
            C.px([(X(21 - lx * 0.45), y + r * 0.55)], PIEDRA[9])                                # el pliegue de la falange
        pa, pb = (X(27), 127), (X(14.5), 136.5)                                            # el pulgar, cruzado sobre el índice
        pul = C.capsula(pa, pb, 4.0, 3.4)
        I = C.I_cil(pa, pb, 4.0, spec=0.35) * 0.75 + C.I_borde(pul, R=2) * 0.3
        C.pieza(pul, C.color(np.clip(I * f * 1.05, 0, 1), PIEDRA, dither=0.2), perfil=PIEDRA[11])
        C.trazo([(X(25), 126), (X(17), 132)], PIEDRA[1], solo=pul)

    # ---- la cabeza: pequeña para el cuerpo; cráneo tallado, pómulos, nariz de cuña y una quijada aparte
    quij = bloque(C, 72, 51, 26, 11, rnd, redondo=0.45, glob=(66, 48, 20, 12))
    cab_m, _ = union_I(C, [(72, 33, 14.5, 14), (63, 42, 6.5, 6), (81, 42, 6.5, 6), (72, 44, 12, 5)])
    cab_m &= ~C.elipse(57, 20, 5, 4)                                                       # una lasca saltada del cráneo
    C.pieza(cab_m, C.color(np.clip(luz_piedra(C, cab_m, (68, 32, 18, 20), rnd, R=3, facetas=4, inclin=0.25), 0, 1), PIEDRA, dither=0.35), perfil=PIEDRA[11])
    for x, d in ((57.5, -1), (86.5, 1)):                                                   # orejas: lascas de piedra
        o = C.elipse(x, 38, 3.2, 5.4, rot=d * 0.15)
        C.pieza(o, C.color(C.I_esfera(x - 1, 37, 3.2, 5.4, spec=0.1) * (1 if d < 0 else 0.8), PIEDRA, dither=0.2), perfil=PIEDRA[11])
        C.pieza(C.elipse(x + d * 0.3, 38.5, 1.3, 2.8) & o, C.color(C.I_esfera(x, 39, 1.3, 2.8) * 0.45, PIEDRA, dither=0))
    # los ojos, hundidos bajo la ceja: cuenca en sombra, brillo verdoso con pupila y párpados de piedra
    C.oscurece(C.elipse(66, 37.5, 6.5, 4.2) & cab_m, 0.5); C.oscurece(C.elipse(78, 37.5, 6.5, 4.2) & cab_m, 0.55)
    for ex, ey, ff in ((66, 37.5, 1.0), (78, 37.5, 0.88)):
        C.pieza(C.elipse(ex, ey, 3.6, 2.3), plano_color(C, "#0e0c08"))
        di = np.sqrt(((C.xx - ex) / 3.0) ** 2 + ((C.yy - ey) / 1.9) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(OJO): col[di >= k / len(OJO)] = rgb(c)
        C.pieza(C.elipse(ex, ey, 3.0, 1.9), (col * ff).astype(np.uint8))
        C.pieza(C.elipse(ex + 0.4, ey + 0.2, 0.9, 1.3), plano_color(C, "#141806"))
        C.px([(ex - 1.5, ey - 0.8)], "#ffffff")
        lid = C.poly(curva([(ex - 4.5, ey - 0.4), (ex - 1, ey - 2.9), (ex + 4.2, ey - 1.9), (ex + 4.4, ey - 0.6), (ex, ey - 1.4), (ex - 3.6, ey + 0.4)], 5))
        C.pieza(lid, C.color(C.I_borde(lid, spec=0.2) * 0.8 * ff, PIEDRA, dither=0), perfil=PIEDRA[11])
        inf = C.poly(curva([(ex - 3.8, ey + 1.5), (ex, ey + 2.3), (ex + 3.8, ey + 1.5), (ex, ey + 3.3)], 4))
        C.pieza(inf, C.color(np.full((C.h, C.w), 0.5 * ff), PIEDRA, dither=0), perfil=PIEDRA[10])
    ceja = C.poly(curva([(58, 33), (64, 29.5), (72, 31.5), (80, 29.5), (86, 33), (84, 35), (78, 33.6), (72, 34.6), (66, 33.6), (60, 35)], 6))
    C.pieza(ceja, C.color(np.clip(luz_piedra(C, ceja, (66, 30, 16, 8), rnd, R=1.6, facetas=2), 0, 1), PIEDRA, dither=0.2), perfil=PIEDRA[11])
    # la nariz: cuña con el canto iluminado y las aletas en sombra
    nariz = C.poly(curva([(70.5, 36), (73.5, 36), (76, 44), (72, 46), (68, 44)], 5))
    C.pieza(nariz, C.color(C.I_cil((71, 36), (71, 46), 4.5, spec=0.2), PIEDRA, dither=0.2), perfil=PIEDRA[11])
    C.trazo([(71, 37), (70, 43)], PIEDRA[1], solo=nariz)
    C.px([(69, 45), (75, 45)], PIEDRA[10])
    # la boca: la junta entre la cara y la quijada, con el labio de abajo claro y las comisuras hundidas
    lab = C.elipse(72, 50.3, 6.4, 1.25)
    C.pieza(lab, C.color(C.I_esfera(71, 49.8, 6.4, 1.25, spec=0.3), PIEDRA, dither=0), perfil=PIEDRA[10])
    C.trazo([(64, 46.6), (68, 46.2), (72, 46.5), (76, 46.2), (80, 46.6)], PIEDRA[9], solo=cab_m)       # labio de arriba en sombra
    C.trazo([(63, 47.8), (67, 47.6), (72, 47.8), (77, 47.6), (81, 47.8)], "#16120e")
    C.trazo([(61.5, 48.5), (63, 47.4)], PIEDRA[10]); C.trazo([(82.5, 48.5), (81, 47.4)], PIEDRA[10])
    C.trazo([(67, 53), (72, 53.8), (77, 53)], PIEDRA[8], solo=quij)                         # el mentón

    # ---- textura: poros y grietas solo en la piedra (no en las nubes)
    nube_m = np.zeros((C.h, C.w), bool)
    for m in nubes: nube_m |= m
    piedra = (C.dueno >= 0)
    for k, (m, _) in enumerate(C.piezas):
        vis = (C.dueno == k) & ~nube_m
        if vis.sum() > 120: poros(C, vis, int(vis.sum() / 80), rnd)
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
