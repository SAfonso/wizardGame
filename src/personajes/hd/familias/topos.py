# Familia del topo autómata: B_TOPO (uno, 128x100) y V_TOPOS (la cuadrilla de tres, 128x100).
# Topo de latón con taladro en el morro, engranaje en el costado y gafas de minero, que asoma de un montón de tierra.
# Pistas que tienen que leerse: latón y engranajes (autómata), taladro (cava) y la tierra de la que sale (va por abajo).
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, HIERRO, CUERO, union_I
from villanos_hd import curva, plano_color

LATON = tonos(["#fff6d2", "#f6d67e", "#dcaa4a", "#b07c2c", "#82561c", "#583612", "#30200a"], 10)
TIERRA = tonos(["#c09a68", "#9a7448", "#76552f", "#563c20", "#3a2814", "#22160a"], 9)
GUIJA = tonos(["#c8c2cc", "#9a94a2", "#6e6878", "#4a4552", "#2c2832"], 6)
HUMO = tonos(["#e4e0ec", "#b8b2c8", "#8a84a0", "#625c7a", "#423e58"], 6)
ACERO = tonos(["#eef0f8", "#b8bccc", "#868aa0", "#5c6076", "#3c3f52", "#24263a", "#121320"], 10)


def esfera(C, x, y, rx, ry, ramp, perfil=None, spec=0.4, f=1.0, dither=0.15):
    m = C.elipse(x, y, rx, ry)
    C.pieza(m, C.color(np.clip(C.I_esfera(x - rx * 0.2, y - ry * 0.25, rx, ry, spec=spec) * f, 0, 1), ramp, dither=dither), perfil=perfil)
    return m


def remache(C, x, y, r, ramp=LATON, f=1.0):
    """Remache: cúpula de 3x3 (o 2x2 en los topos pequeños) con luz arriba a la izquierda, sombra abajo a la derecha
    y su sombra sobre la chapa."""
    n = len(ramp); k = lambda i: ramp[max(0, min(n - 1, int(round(i * (n - 1) / 9 + (1 - f) * 4))))]
    x0, y0 = int(round(x)), int(round(y))
    if r >= 1.5:
        pat = [[2, 1, 5], [1, 3, 6], [5, 6, 9]]; sh = [(2, 1), (2, 2), (1, 2), (0, 2), (2, 0)]
    else:
        pat = [[1, 4], [4, 8]]; sh = [(1, 1), (0, 1), (1, 0)]
        x0 += 1; y0 += 1
    for (u, v) in sh:                                                                # sombra sobre la chapa
        uu, vv = x0 + u, y0 + v
        if 0 <= vv < C.h and 0 <= uu < C.w and C.dueno[vv, uu] >= 0: C.rgb[vv, uu] = (C.rgb[vv, uu] * 0.62).astype(np.uint8)
    for j, fila in enumerate(pat):
        for i, t in enumerate(fila):
            C.px([(x0 - 1 + i, y0 - 1 + j)], k(t))


def abolladura_(C, x, y, rx, ry, solo):
    """Chapa hundida: el lado de arriba a la izquierda en sombra y el labio de abajo a la derecha, iluminado."""
    m = C.elipse(x, y, rx, ry) & solo & (C.dueno >= 0)
    if not m.any(): return
    nx = (C.xx - x) / rx; ny = (C.yy - y) / ry
    sh = np.clip(1 - (nx + 0.3) ** 2 - (ny + 0.3) ** 2, 0, 1)                         # hondo arriba a la izquierda
    lab = np.clip(nx * 0.7 + ny * 0.7, 0, 1) * np.clip(1 - nx * nx - ny * ny, 0, 1) * 4
    fac = np.clip(1 - sh * 0.45 + np.clip(lab, 0, 1) * 0.6, 0.5, 1.5)
    C.rgb[m] = np.clip(C.rgb[m] * fac[m][:, None], 0, 255).astype(np.uint8)


def aranazo(C, pts, solo):
    """Arañazo en la chapa: un surco corto, más oscuro que la placa."""
    m = np.zeros(solo.shape, bool)
    for p, q in zip(pts, pts[1:]): m |= C.capsula(p, q, 0.5)
    C.oscurece(m & solo, 0.72)


def terron(C, x, y, r, rnd, f=1.0, perfil=None):
    """Terrón de tierra: bola aplastada e irregular con su luz arriba a la izquierda y una miga clara. Sin contorno
    propio: se separa de la tierra por su luz y por la sombra que echa abajo a la derecha."""
    pts = [(x + math.cos(a) * r * (1.25 + rnd.uniform(-0.2, 0.2)), y + math.sin(a) * r * (0.85 + rnd.uniform(-0.15, 0.15)))
           for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + rnd.uniform(0, 1)]
    m = C.poly(curva(pts, 5))
    if not m.any(): return m
    I = C.I_esfera(x - r * 0.3, y - r * 0.4, r * 1.3, r, spec=0.08) * 0.9 + 0.12
    C.pieza(m, C.color(np.clip(I * f, 0, 1), TIERRA, dither=0.3), perfil=perfil)
    if r > 2.2: C.px([(x - r * 0.5, y - r * 0.4)], TIERRA[0])
    return m


def grumos(C, m, rnd, dens=0.05, f=1.0, piedras=0.08, dist=4.0):
    """Textura de tierra removida, repartida sin rejilla: grumos de 1 a 3 px con su miga clara arriba a la izquierda y
    su sombra abajo a la derecha, algún hoyo oscuro con el labio claro debajo, y piedrecitas grises."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=1))
    if not len(xs): return
    n = int(len(xs) * dens); hechos = []
    formas = [[(0, 0), (1, 0)], [(0, 0), (1, 0), (0, 1)], [(0, 0), (1, 0), (0, 1), (1, 1)], [(0, 0), (1, 0), (2, 0), (1, 1)], [(0, 0), (1, 0), (1, 1)]]
    for _ in range(n * 8):
        if len(hechos) >= n: break
        k = rnd.randrange(len(xs)); x, y = int(xs[k]), int(ys[k])
        if any((x - a) ** 2 + (y - b) ** 2 < dist * dist for a, b in hechos): continue
        hechos.append((x, y))
        forma = rnd.choice(formas); pix = [(x + dx, y + dy) for dx, dy in forma]
        if not all(0 <= py < C.h - 1 and 0 <= px < C.w - 1 and m[py, px] for px, py in pix): continue
        u = rnd.random()
        if u < piedras:                                                              # piedrecita
            for i, (px, py) in enumerate(pix):
                C.rgb[py, px] = rgb(GUIJA[1 if i == 0 else 2])
            px, py = pix[-1]
            if m[py + 1, px + 1]: C.rgb[py + 1, px + 1] = (C.rgb[py + 1, px + 1] * 0.6).astype(np.uint8)
        elif u < 0.4:                                                                # hoyo: dentro oscuro, labio claro abajo
            for px, py in pix: C.rgb[py, px] = (C.rgb[py, px] * 0.55).astype(np.uint8)
            for px, py in pix:
                if m[py + 1, px] and (px, py + 1) not in pix:
                    C.rgb[py + 1, px] = np.clip(C.rgb[py + 1, px] * 1.25 + 10, 0, 255).astype(np.uint8)
        else:                                                                        # grumo: miga clara y su sombra
            for i, (px, py) in enumerate(pix):
                C.rgb[py, px] = np.clip(C.rgb[py, px] * (1.3 if i == 0 else 1.14) + 6, 0, 255).astype(np.uint8)
            for px, py in pix:
                q = (px + 1, py + 1)
                if q not in pix and m[q[1], q[0]]: C.rgb[q[1], q[0]] = (C.rgb[q[1], q[0]] * 0.66).astype(np.uint8)


def corona(C, x0, x1, ytop, rnd, f=1.0, rmin=1.4, rmax=4.4, paso=3.2):
    """El borde de un montón de tierra: terrones de tamaños muy distintos que se solapan, sin hilera: unos más arriba,
    otros caídos, los gordos de vez en cuando y los pequeños entre ellos; se pintan de atrás adelante."""
    x = x0 + rnd.uniform(0, paso)
    pts = []
    while x < x1:
        r = rnd.choice([rmin, rmin * 1.2, (rmin + rmax) / 2, rmax]) * rnd.uniform(0.85, 1.1)
        pts.append((x, ytop(x) + rnd.uniform(-0.6, 1.4) * r * 0.5, r))
        if rnd.random() < 0.45:                                                      # uno pequeño caído por delante
            rr = rmin * rnd.uniform(0.7, 1.0)
            pts.append((x + rnd.uniform(-1, 2), ytop(x) + r * rnd.uniform(0.9, 1.6), rr))
        x += paso * rnd.uniform(0.6, 1.5) * (0.6 + r / rmax * 0.6)
    pts.sort(key=lambda p: p[1])                                                     # los de más abajo, delante
    for x, y, r in pts: terron(C, x, y, r, rnd, f)


def guija(C, x, y, r, f=1.0):
    return esfera(C, x, y, r * 1.3, r, GUIJA, perfil=GUIJA[5], spec=0.35, f=f, dither=0.1)


def montecillo(C, masas, f=1.0, suelo=None):
    """Tierra removida: varias masas redondas que se solapan, cada una con su luz; más oscura abajo, donde toca el suelo."""
    m, I = union_I(C, masas, spec=0.04, mezcla=0.4)
    if suelo is not None: I = I * np.clip(1.06 - np.clip((C.yy - suelo) / 10, 0, 1) * 0.4, 0, 1)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), TIERRA, dither=0.4), perfil=TIERRA[8])
    return m


def topo(C, cx=64, base=92, e=1.0, semilla=18, f=1.0, humo=True, abolladura=True, garras=True):
    """El topo de latón en coordenadas de diseño (128x100, suelo en y=92); cx/base/e lo colocan y lo escalan."""
    rnd = random.Random(semilla)
    X = lambda x: cx + (x - 64) * e
    Y = lambda y: base + (y - 92) * e
    P = lambda x, y: (X(x), Y(y))
    PS = lambda pts: [P(x, y) for x, y in pts]
    s = lambda r: r * e

    # ---- tierra de atrás: el montón del que sale, con su borde de terrones
    M = lambda lst: [(X(x), Y(y), s(rx), s(ry)) for x, y, rx, ry in lst]
    fondo = montecillo(C, M([(14, 91, 9, 6), (26, 83, 12, 8), (42, 76, 13, 8), (64, 74, 22, 9), (88, 75, 14, 8), (104, 80, 13, 9), (116, 88, 8, 7)]), f * 0.88, suelo=Y(86))
    grumos(C, fondo, rnd, dens=0.032 if e > 0.8 else 0.026, f=f)
    for x, y, r in [(22, 76, 3.2), (34, 70, 2.6), (102, 72, 3), (116, 81, 2.4), (28, 73, 1.6), (108, 75, 1.8)]:
        terron(C, X(x), Y(y), s(r), rnd, f * 0.85)

    # ---- la chimenea, que nace dentro del lomo: tubo con reborde y humo que sale de dentro
    if humo:
        for k, (x, y, r) in enumerate([(84, 18.5, 3.4), (87, 12, 4.2), (84, 5.5, 3.2), (91, 4, 2.4)]):
            esfera(C, X(x), Y(y), s(r * 1.1), s(r), HUMO, perfil=None, spec=0.0, f=f * (1 - k * 0.06), dither=0.4)
    a, b = P(82, 34), P(83, 21)
    C.pieza(C.capsula(a, b, s(3.2)), C.color(C.I_cil(a, b, s(3.2), spec=0.6) * f, LATON), perfil=LATON[9])
    boca = C.elipse(X(83), Y(21), s(4.4), s(1.8))
    C.pieza(boca, C.color(C.I_esfera(X(82), Y(20), s(4.4), s(2.4), spec=0.7) * f, LATON, dither=0), perfil=LATON[9])
    C.pieza(C.elipse(X(83), Y(20.8), s(2.8), s(0.9)), plano_color(C, "#1a120c"))
    C.pieza(C.elipse(X(82.5), Y(29), s(4.2), s(1.4)), C.color(C.I_esfera(X(82), Y(28.5), s(4.2), s(1.4), spec=0.7) * f, LATON, dither=0), perfil=LATON[9])

    # ---- el cuerpo: lomo de placas de latón solapadas, como un armadillo; la de delante tapa a la de detrás
    cuerpo = C.poly(curva(PS([(34, 86), (32, 66), (38, 48), (52, 36), (70, 31), (86, 33), (100, 42), (110, 57), (114, 74), (113, 88), (70, 90)]), 10))
    cyb, ryb = Y(60), s(30)
    def I_lomo():
        I = C.I_esfera(X(64), Y(58), s(44), s(34), spec=0.55, brillo=14)
        I = I + 0.12 * np.clip((C.yy - Y(70)) / s(16), 0, 1)                       # luz rebotada de la tierra
        return np.clip(I * f, 0, 1)
    costuras = [117, 106, 94, 80, 62]                                                    # de atrás hacia delante
    # abolladuras (x, y, rx, ry) en coordenadas de diseño: chapa hundida, con el labio de arriba a la izquierda que coge
    # la luz, la pared de arriba a la izquierda de dentro en sombra, la de abajo a la derecha iluminada y el labio de abajo
    # a la derecha en sombra
    hundidos = [(110, 60, 3.5, 3), (62, 47, 3.6, 2.8)] if abolladura else []
    def I_hundido(lst):
        T = np.zeros((C.h, C.w))
        for (x, y, rx, ry) in lst:
            nx = (C.xx - X(x)) / s(rx); ny = (C.yy - Y(y)) / s(ry); r = np.sqrt(nx * nx + ny * ny)
            dentro = np.clip(1 - r, 0, 1) ** 0.5
            T += np.where(r < 1, (nx + ny) * 0.5 * dentro * 1.1 - 0.08, 0)
            lab = (r >= 0.85) & (r < 1.45)
            T += np.where(lab, -(nx + ny) / np.maximum(r, 1e-3) * 0.22 * np.clip(1.45 - r, 0, 0.6) / 0.6, 0)
        return T
    T_hund = I_hundido(hundidos)
    TOPE = 0.86                                                                          # la luz más alta: latón, no crema
    sx = lambda x0, yv: X(x0) - s(10) * np.sqrt(np.clip(1 - ((yv - cyb) / ryb) ** 2, 0, 1))
    placas = [cuerpo]
    for x0 in costuras: placas.append(cuerpo & (C.xx < sx(x0, C.yy)))
    for k, pm in enumerate(placas):
        vis = pm & ~placas[k + 1] if k + 1 < len(placas) else pm
        # cada placa abomba un poco por su cuenta: brillo en su canto de arriba a la izquierda
        Ip = I_lomo() * 0.78 + C.I_borde(vis, R=s(7), spec=0.5) * 0.3 - 0.06
        if k >= 4: Ip = Ip - 0.08 * np.clip((C.xx - X(50)) / s(22), 0, 1) * np.clip((C.yy - Y(40)) / s(30), 0, 1)
        Ip = np.minimum(Ip, TOPE + 0.1 * (Ip > 1.02)) + T_hund
        C.pieza(pm, C.color(np.clip(Ip, 0, 1), LATON, dither=0.3), perfil=LATON[9])
        if k == 0: continue
        # canto enrollado: franja clara justo dentro del borde (chapa con grosor) y sombra sobre la placa de atrás
        x0 = costuras[k - 1]
        dist = sx(x0, C.yy) - C.xx
        lab = pm & (dist >= s(1.0)) & (dist < s(2.6))
        C.rgb[lab & (C.yy < Y(72))] = rgb(LATON[1 if k < 4 else 2])
        C.rgb[lab & (C.yy >= Y(72))] = rgb(LATON[4])
        detras = placas[k - 1] & ~pm & (dist > -s(3.4)) & (dist <= 0)
        C.oscurece(detras, 0.74)
        C.oscurece(detras & (dist > -s(1.7)), 0.84)
    # el faldón: una banda de chapa remachada abajo, por delante de las placas, con su canto de arriba enrollado
    yf = lambda xv: Y(70.5) + s(4) * ((xv - X(80)) / s(34)) ** 2
    fald = cuerpo & (C.yy > yf(C.xx)) & (C.xx > X(50))
    If = I_lomo() * 0.72 + C.I_borde(fald, R=s(4), spec=0.4) * 0.3 + 0.1 * np.clip((C.yy - Y(78)) / s(6), 0, 1)
    If = np.minimum(If, TOPE) + (I_hundido([(99, 81, 4, 2.6)]) if abolladura else 0)
    C.pieza(fald, C.color(np.clip(If, 0, 1), LATON, dither=0.3), perfil=LATON[9])
    df = C.yy - yf(C.xx)
    C.rgb[fald & (df < s(1.6))] = rgb(LATON[2])
    C.rgb[fald & (df >= s(1.6)) & (df < s(2.6))] = rgb(LATON[1])
    # remaches a lo largo de cada costura, siguiendo la curva (separación desigual), y a lo largo del faldón
    rr = s(2.0) if e > 0.8 else s(1.6)
    for x0 in costuras:
        for yv in (41, 50, 59, 68):
            yy = Y(yv + rnd.uniform(-1.2, 1.2))
            xx = float(sx(x0, yy)) - s(3.6)
            if cuerpo[int(min(C.h - 1, max(0, yy))), int(min(C.w - 1, max(0, xx)))] and not fald[int(min(C.h - 1, max(0, yy))), int(min(C.w - 1, max(0, xx)))]:
                remache(C, xx, yy, rr, f=f)
    for yv in (37.5, 44, 51, 58.5, 66):
        yy = Y(yv + rnd.uniform(-0.6, 0.6))
        xx = float(sx(62, yy)) + s(3.4)
        iy, ix = int(min(C.h - 1, max(0, yy))), int(min(C.w - 1, max(0, xx)))
        if placas[4][iy, ix] and not placas[5][iy, ix] and not fald[iy, ix]:
            remache(C, xx, yy, rr, f=f)
    for xv in (58, 67, 77, 88, 98, 107):
        xx = X(xv + rnd.uniform(-1, 1)); yy = float(yf(xx)) + s(4.4)
        if fald[int(min(C.h - 1, yy)), int(min(C.w - 1, xx))]: remache(C, xx, yy, rr, f=f)
    # desgaste de la mitad trasera: abolladuras con su labio de luz y arañazos con el surco oscuro
    if abolladura:
        for pts in ([(101, 61), (103.5, 62.5)], [(97, 44.5), (99, 43.5)], [(109, 66), (110.5, 68)], [(90, 75), (93, 74.5)]):
            aranazo(C, PS(pts), cuerpo)
    # luz rebotada en el canto de abajo del lomo, que recoge el color de la tierra
    reb = cuerpo & ~ndimage.binary_erosion(cuerpo, iterations=max(1, int(round(s(2))))) & (C.yy > Y(62)) & (C.xx > X(90))
    C.tinte(reb, "#e8b070", 0.35)

    # ---- el engranaje: hueco con reborde en el costado y la rueda dentada girando dentro
    gx, gy = X(78), Y(62)
    rec = C.elipse(gx, gy, s(13.5), s(13.5))
    reb = rec & ~C.elipse(gx + s(0.5), gy + s(0.5), s(11.6), s(11.6))
    d = np.sqrt((C.xx - gx) ** 2 + (C.yy - gy) ** 2) + 1e-6
    t = np.clip((d - s(12.5)) / s(1.4), -1, 1)                                       # rosco: normal hacia fuera del anillo
    Ir = C._I((C.xx - gx) / d * t - 0.1, (C.yy - gy) / d * t, np.sqrt(np.clip(1 - t * t * 0.85, 0, 1)), spec=0.7, brillo=16)
    C.pieza(rec, plano_color(C, "#1e140c"))
    fondo_hueco = C.elipse(gx, gy, s(12), s(12))
    C.tinte(fondo_hueco & (C.xx + C.yy > gx + gy + s(4)), "#6a3c14", 0.35)       # brillo de bronce de la maquinaria de dentro
    C.pieza(reb, C.color(Ir * f, LATON, dither=0.1), perfil=LATON[9])
    giro = rnd.uniform(0, 0.6)
    nd = 10 if e > 0.8 else 8
    r_in, r_out = s(8.0), max(s(10.8), s(8.0) + 2.0)                              # dientes de al menos 2 px
    rueda = C.elipse(gx, gy, r_in + s(0.6), r_in + s(0.6))
    w0, w1 = (0.3, 0.17) if e > 0.8 else (0.34, 0.2)
    for k in range(nd):
        ang = giro + k * 2 * math.pi / nd
        pol = [(gx + math.cos(ang + da) * rd, gy + math.sin(ang + da) * rd) for da, rd in [(-w0, r_in), (-w1, r_out), (w1, r_out), (w0, r_in)]]
        rueda |= C.poly(pol)
    Ig = C.I_borde(rueda, R=max(s(2.4), 1.3), spec=0.6) * 0.55 + C.I_esfera(gx - s(2), gy - s(2), s(14), s(14), spec=0.5) * 0.5
    C.pieza(rueda, C.color(np.clip(Ig * f + (0.1 if e < 0.8 else 0), 0, 1), HIERRO, dither=0.2 if e > 0.8 else 0), perfil=HIERRO[9])
    if e < 0.8:                                                                     # el canto de cada diente: luz arriba a la izquierda
        tl = rueda & ~(np.roll(np.roll(rueda, 1, 0), 1, 1))
        C.rgb[tl] = rgb(HIERRO[1])
    # radios: entre ellos, huecos con la sombra arriba a la izquierda y el canto de abajo iluminado
    ang_r = np.arctan2(C.yy - gy, C.xx - gx) - giro
    radio = (np.abs(((ang_r * 5 / (2 * math.pi)) % 1) - 0.5) < 0.17)
    hueco = (d > s(3.9)) & (d < s(6.4)) & radio
    if hueco.any() and e > 0.8:
        C.pieza(hueco, plano_color(C, "#120c0a"))
        lab = hueco & ~ndimage.binary_erosion(hueco) & (C.xx + C.yy > gx + gy)
        C.rgb[lab] = rgb(HIERRO[4])
    C.trazo([(gx - s(6.4), gy - s(4)), (gx - s(4), gy - s(6.6))], HIERRO[0], solo=rueda)
    esfera(C, gx, gy, s(3.4), s(3.4), HIERRO, perfil=HIERRO[9], spec=0.8, f=f, dither=0)
    esfera(C, gx - s(0.3), gy - s(0.3), s(1.5), s(1.5), LATON, perfil=LATON[9], spec=0.9, f=f, dither=0)

    # ---- la tierra de delante: tapa el borde de abajo del cuerpo, que se hunde en ella
    delante = montecillo(C, M([(12, 95, 7, 4.5), (23, 91.5, 9, 6), (37, 87.5, 10, 7), (51, 84.5, 11.5, 8), (66, 83, 12, 8.5), (82, 83.5, 11, 8),
                               (96, 86, 10, 7), (108, 90.5, 9, 6), (118, 95, 6, 4), (28, 96.5, 13, 5.5), (50, 96, 15, 7.5), (75, 96.5, 17, 7.5), (100, 96.5, 14, 6.5), (88, 91, 9, 4.5), (112, 96.5, 8, 4)]), f, suelo=Y(88))
    sobre = (C.dueno >= 0) & ~delante & ndimage.binary_dilation(delante, iterations=max(1, int(round(s(3))))) & (C.yy < Y(86))
    C.oscurece(sobre, 0.78)                                                         # el latón se oscurece donde entra en la tierra
    grumos(C, delante, rnd, dens=0.036 if e > 0.8 else 0.03, f=f)
    # la corona de terrones del borde: de tamaños muy distintos, se solapan y se tapan unos a otros
    def borde(xv):                                                                   # el canto de arriba de la tierra de delante
        col = delante[:, int(min(C.w - 1, max(0, xv)))]
        return float(np.argmax(col)) if col.any() else Y(84)
    corona(C, X(40), X(116), lambda xv: borde(xv) + s(0.6), rnd, f, rmin=max(1.1, s(1.4)), rmax=max(2.0, s(4.4)), paso=max(2.2, s(3.4)))
    for x, y, r in [(70, 90, 2.2), (104, 94, 1.8), (46, 96, 1.7), (88, 89, 1.3)]:
        guija(C, X(x), Y(y), s(r), f)

    if garras:
        # ---- la pala de atrás: antebrazo de latón que nace bajo el collar y garra de acero metida en la tierra
        a, b = P(55, 66), P(51, 79)
        C.pieza(C.capsula(a, b, s(3.8), s(3.4)), C.color(np.clip(C.I_cil(a, b, s(3.8), spec=0.6) * 0.9 * f, 0, 1), LATON), perfil=LATON[9])
        C.trazo([P(53.6, 67), P(50, 77.5)], LATON[2], solo=C.capsula(a, b, s(3.8), s(3.4)))
        pal2 = C.elipse(X(50), Y(81.5), s(6.6), s(3.8), rot=-0.2)
        C.pieza(pal2, C.color(np.clip(C.I_esfera(X(47.5), Y(80), s(6.6), s(3.8), spec=0.7) * 0.95 * f + 0.06, 0, 1), ACERO), perfil=ACERO[9])
        for (a, mid, b, r) in [((45, 82.5), (43, 85), (43, 87.5), 2.0), ((49, 84), (48, 86.5), (48.5, 89), 2.1), ((53, 83.5), (53.5, 86), (54.5, 88), 1.9)]:
            for (p, q, r0, r1) in [(a, mid, r, r * 0.85), (mid, b, r * 0.85, r * 0.4)]:
                C.pieza(C.capsula(P(*p), P(*q), s(r0), s(r1)), C.color(np.clip(C.I_cil(P(*p), P(*q), s(r0), spec=0.8) * 0.92 * f + 0.05, 0, 1), ACERO, dither=0), perfil=ACERO[9])
            C.px([P(a[0] - 0.8, a[1] - 0.4)], ACERO[1])                                        # brillo del nudillo
        remache(C, X(49), Y(80.5), s(1.4), ACERO, f=f)

    # ---- el brazo de delante: nace bajo la cabeza, cilindro de latón con un puño de hierro en la muñeca
    a, b = P(45, 67), P(30, 80.5)
    brazo = C.capsula(a, b, s(5), s(4.2))
    C.pieza(brazo, C.color(C.I_cil(a, b, s(5), spec=0.55) * f, LATON), perfil=LATON[9])
    C.trazo([P(42, 67.5), P(32, 76)], LATON[1], solo=brazo)
    ax_ = np.array(b) - np.array(a); L_ = np.linalg.norm(ax_); ax_ = ax_ / L_                # puño de hierro: un aro en la muñeca
    tpos = ((C.xx - a[0]) * ax_[0] + (C.yy - a[1]) * ax_[1]) / L_
    pun = C.capsula(a, b, s(5.6), s(5.0)) & (tpos > 0.74) & (tpos < 0.74 + 2.6 / max(1, s(1)) / L_ * s(1))
    C.pieza(pun, C.color(np.clip(C.I_cil(a, b, s(5.4), spec=0.8, brillo=16) * 1.05 * f + 0.05, 0, 1), HIERRO), perfil=HIERRO[9])
    remache(C, X(33.4), Y(76.2), s(1.6), HIERRO, f=f)
    if garras:
        # la pala de delante, escarbando: palma ancha de acero y cuatro garras gruesas y curvas que se clavan en la tierra
        palma = C.elipse(X(25), Y(84), s(9), s(5), rot=-0.3)
        C.pieza(palma, C.color(np.clip(C.I_esfera(X(22.5), Y(82), s(9), s(5), spec=0.6) * f + 0.06, 0, 1), ACERO), perfil=ACERO[9])
        C.trazo(PS([(18, 83), (24, 80), (30, 80)]), ACERO[1], solo=palma)
        garras = [((16, 86), (13, 89.5), (12.5, 93), 2.5), ((20, 88), (18, 91.5), (18, 95), 2.7), ((25, 88.5), (24.5, 92), (25.5, 95.5), 2.7), ((30, 87), (31, 90.5), (33, 93.5), 2.4)]
        for (a, mid, b, r) in garras:
            for (p, q, r0, r1) in [(a, mid, r, r * 0.85), (mid, b, r * 0.85, r * 0.35)]:
                C.pieza(C.capsula(P(*p), P(*q), s(r0), s(r1)), C.color(C.I_cil(P(*p), P(*q), s(r0), spec=0.8) * f, ACERO, dither=0), perfil=ACERO[9])
            C.px([P(a[0] - 0.8, a[1] - 0.4), P(mid[0] - 0.8, mid[1] - 0.3)], ACERO[0])           # brillo del nudillo y de la uña
        remache(C, X(26), Y(83), s(1.6), ACERO, f=f)
        for x, y, r in [(16, 95, 2.4), (27, 96, 2.2), (35, 94, 1.8)]:                         # la tierra tapa las puntas
            terron(C, X(x), Y(y), s(r), rnd, f)
    else:
        # las palas, hundidas: la tierra que escarban las tapa hasta la muñeca, en terrones gordos
        for x, y, r in [(46, 83.5, 4.2), (36, 85, 4.4), (19, 87, 4.2), (27, 84.5, 5.2), (23, 79.5, 2.8), (41, 80, 2.4)]:
            terron(C, X(x), Y(y), s(r), rnd, f)
        guija(C, X(31), Y(88), s(1.9), f)

    # ---- el collar entre el cuerpo y la cabeza: aro de hierro con remaches
    col_m = C.elipse(X(48.5), Y(55.5), s(6), s(14), rot=0.12)
    C.pieza(col_m, C.color(np.clip(C.I_esfera(X(45.5), Y(51.5), s(7), s(15), spec=0.8, brillo=16) * 1.15 * f + 0.05, 0, 1), HIERRO), perfil=HIERRO[9])
    for yv in (46, 55, 64):
        remache(C, X(47.5 + abs(yv - 55) * 0.12), Y(yv), s(1.5), HIERRO, f=f)

    # ---- la cabeza: cráneo redondo que se afila en el morro
    cab = C.poly(curva(PS([(48, 43), (38, 40), (28, 44), (21, 52), (17, 59), (20, 66), (30, 70), (42, 70), (50, 63)]), 10))
    Ic = C.I_esfera(X(34), Y(54), s(20), s(17), spec=0.6, brillo=14) * 0.6 + C.I_borde(cab, spec=0.3) * 0.5
    Ic = Ic + 0.1 * np.clip((C.yy - Y(64)) / s(8), 0, 1)
    C.pieza(cab, C.color(np.clip(Ic * f, 0, 1), LATON, dither=0.3), perfil=LATON[9])
    # una placa de la frente con su canto, remachada
    fr = C.poly(curva(PS([(30, 43.5), (40, 41), (47, 44), (44, 46), (36, 46)]), 6)) & cab
    C.pieza(fr, C.color(C.I_esfera(X(36), Y(42), s(10), s(4), spec=0.7) * f, LATON, dither=0.1), perfil=LATON[9])
    # boca: la ranura baja hacia atrás y se hunde en la comisura; el labio de arriba es un rodete grueso de chapa que
    # monta sobre los dientes (luz arriba, sombra en su canto de abajo), el labio de abajo recoge la luz en su canto,
    # y la comisura se pierde en sombra junto al carrillo, bajo un moflete abombado
    ym = lambda xv: Y(65.0) + s(0.05) * (xv - X(20)) / max(e, 1e-3) + s(0.03) * (np.clip((xv - X(31)) / s(1), 0, None)) ** 2
    YM = ym(C.xx)
    zona = (C.xx > X(19.0)) & (C.xx < X(38.8))
    sup = zona & (C.yy >= YM - s(3.2)) & (C.yy < YM) & cab
    t = np.clip((C.yy - (YM - s(1.8))) / s(1.7), -1, 1)
    Is = C._I(np.zeros_like(t) - 0.2, t, np.sqrt(1 - t * t), spec=0.6, brillo=12) * 0.95
    Is = Is - 0.18 * np.clip((C.xx - X(30)) / s(9), 0, 1)                             # hacia la comisura, más en sombra
    C.pieza(sup, C.color(np.clip(Is * f, 0, 1), LATON, dither=0.1))
    hueco = zona & (C.yy >= YM) & (C.yy < YM + s(1.5)) & cab
    Ih = np.clip((C.xx - X(20)) / s(18), 0, 1) * 0.6 + np.clip((C.yy - YM) / s(1.5), 0, 1) * 0.4
    C.pieza(hueco, C.color(Ih, ["#3a2210", "#2a1808", "#1e1006", "#140a04"], dither=0.2))
    inf = (C.xx > X(20.6)) & (C.xx < X(37.4)) & (C.yy >= YM + s(1.5)) & (C.yy < YM + s(3.4)) & cab
    t2 = np.clip((C.yy - (YM + s(2.3))) / s(1.1), -1, 1)
    Ii = C._I(np.zeros_like(t2) - 0.15, t2, np.sqrt(1 - t2 * t2), spec=0.7, brillo=12) * 0.9
    Ii = Ii - 0.15 * np.clip((C.xx - X(30)) / s(7), 0, 1)
    C.pieza(inf, C.color(np.clip(Ii * f, 0, 1), LATON, dither=0.1))
    # la comisura: hoyo oscuro donde acaba la ranura, que se funde en la sombra del carrillo
    cx_, cy_ = X(38.8), float(ym(X(38.8))) + s(0.6)
    C.pieza(C.elipse(cx_, cy_, s(1.9), s(1.5)) & cab, plano_color(C, "#1e1006"))
    C.oscurece(C.elipse(cx_ + s(1.4), cy_ - s(0.4), s(3.4), s(2.6)) & cab & ~C.elipse(cx_, cy_, s(1.9), s(1.5)), 0.72)
    # el moflete: un bulto de chapa encima de la comisura, con su luz arriba a la izquierda y la arruga que baja a la boca
    mof = C.elipse(X(41), Y(62.4), s(4.2), s(3.2)) & cab
    Im = C.I_esfera(X(40), Y(61.4), s(4.4), s(3.4), spec=0.5)
    C.rgb[mof] = np.clip(C.rgb[mof] * 0.55 + C.color(np.clip(Im * f, 0, 1), LATON, dither=0.2)[mof] * 0.45, 0, 255).astype(np.uint8)
    arr = C.capsula(P(38.4, 66.6), P(41.0, 64.6), s(0.6)) & cab                               # la arruga del carrillo
    C.oscurece(arr, 0.66)
    C.rgb[(ndimage.shift(arr.astype(float), (-1, -1), order=0) > 0) & cab & ~arr] = rgb(LATON[2])
    MARFIL = tonos(["#fffaf0", "#eee2c8", "#c8b48c", "#8a7650", "#5a4a30"], 6)
    for x, dy in ((25.4, 0.5), (28.4, 0.8)):                                          # bajan desde debajo del labio
        dn = C.poly(curva(PS([(x - 1.4, 65.4 + dy), (x + 1.4, 65.8 + dy), (x + 1.2, 68.8 + dy), (x, 69.6 + dy), (x - 1.1, 68.6 + dy)]), 5))
        Id = C.I_cil_v(X(x - 0.3), s(1.5), spec=0.7) * (1 - 0.3 * np.clip((C.yy - Y(68 + dy)) / s(1.5), 0, 1))
        C.pieza(dn, C.color(np.clip(Id * f, 0, 1), MARFIL, dither=0), perfil="#5a4a30" if e > 0.8 else None)
        C.oscurece(dn & (C.yy < ym(C.xx) + s(1.0)), 0.7)                               # la sombra del labio sobre el diente
    remache(C, X(42.4), Y(68.2), s(1.6), f=f)                                         # bisagra de la quijada

    # ---- el taladro: mandril de hierro con remaches y una broca cónica con estrías en espiral
    ch = C.elipse(X(20), Y(59.5), s(3.6), s(7.8), rot=-0.06)
    C.pieza(ch, C.color(np.clip(C.I_esfera(X(18.5), Y(56.5), s(3.8), s(8), spec=0.8, brillo=16) * 1.1 * f, 0, 1), HIERRO), perfil=HIERRO[9])
    for yv in (55.5, 63.5): remache(C, X(19.4), Y(yv), s(1.1), HIERRO, f=f)
    T, B = np.array(P(2.5, 57.5)), np.array(P(18, 59.5))
    ax = (T - B) / np.linalg.norm(T - B); L = np.linalg.norm(T - B); pxv, pyv = -ax[1], ax[0]
    along = (C.xx - B[0]) * ax[0] + (C.yy - B[1]) * ax[1]
    u = np.clip(along / L, 0, 1)                                                     # 0 en la base, 1 en la punta
    v = (C.xx - B[0]) * pxv + (C.yy - B[1]) * pyv
    rr = s(7) * (1 - u) ** 0.85 + s(0.4)
    broca = (np.abs(v) <= rr) & (along >= -s(0.5)) & (along <= L)
    tt = np.clip(v / rr, -1, 1)
    hel = (u * L / s(4.4) - tt * 0.8) % 1                                            # estrías en espiral, como una rosca
    I0 = C._I(tt * pxv + 0.3 * ax[0], tt * pyv + 0.3 * ax[1], np.sqrt(np.clip(1 - tt * tt, 0.02, 1)), spec=0.9, brillo=18)
    filo = np.clip(1 - hel / 0.5, 0, 1)                                              # cada filo: sube de la estría a la arista
    Ib = I0 * (0.62 + 0.55 * filo)
    C.pieza(broca, C.color(np.clip(Ib * f, 0, 1), ACERO, dither=0.1), perfil=ACERO[9])
    C.rgb[broca & (hel > 0.9)] = rgb(ACERO[8])                                         # el fondo de la estría
    C.rgb[broca & (hel < 0.12) & (tt < 0.2)] = rgb(ACERO[0])                          # la arista viva, con luz
    C.px([P(3, 57.5)], ACERO[0])

    # ---- las gafas de minero: correa de cuero alrededor de la cabeza y dos lentes de ámbar con aro y párpado de chapa
    for (p, q) in [((36, 46), (48, 48))]:
        cor = C.capsula(P(*p), P(*q), s(2.2)) & cab
        C.pieza(cor, C.color(C.I_cil(P(*p), P(*q), s(2.2), spec=0.3) * f, CUERO, dither=0), perfil=CUERO[5])
        for k in range(3): C.px([P(39 + k * 3, 46.2 + k * 0.6)], CUERO[0])
    peq = e < 0.8                                                                    # en los topos del fondo: tamaños mínimos legibles
    for (ex, ey, r, ff) in [(26, 49, 4.0, 0.82), (37, 51, 5.4, 1.0)]:
        cxl, cyl = X(ex), Y(ey)
        rl = max(s(r), 2.3 if r < 5 else 2.9)                                         # radio de la lente
        ga = max(s(1.8), 1.4)                                                         # grosor del aro
        aro = C.elipse(cxl, cyl, rl + ga, rl + ga * 0.9)
        dd = np.sqrt((C.xx - cxl) ** 2 + (C.yy - cyl) ** 2) + 1e-6
        t2 = np.clip((dd - rl - ga * 0.4) / (ga * 0.8), -1, 1)
        Ia = C._I((C.xx - cxl) / dd * t2, (C.yy - cyl) / dd * t2, np.sqrt(np.clip(1 - t2 * t2 * 0.85, 0, 1)), spec=0.8, brillo=16)
        C.pieza(aro, C.color(np.clip(Ia * f * ff + (0.12 if peq else 0), 0, 1), HIERRO, dither=0.1), perfil=HIERRO[9])
        lente = C.elipse(cxl, cyl, rl, rl * 0.95)
        C.pieza(lente, plano_color(C, "#1a0c06"))
        di = np.sqrt(((C.xx - cxl - s(0.3)) / (rl * 0.88)) ** 2 + ((C.yy - cyl - s(0.4)) / (rl * 0.84)) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(["#fff2a8", "#ffcf5a", "#f29a2a", "#c8581a", "#7a2c10"]):
            col[di >= k * 0.2] = rgb(c)
        C.pieza(C.elipse(cxl + s(0.3), cyl + s(0.4), rl * 0.88, rl * 0.84), col)
        if peq:                                                                        # pupila: 1x2 px, bien oscura
            C.px([(cxl + 0.3, cyl), (cxl + 0.3, cyl + 1)], "#1a0806")
            C.px([(cxl - rl * 0.5, cyl - rl * 0.45)], "#ffffff")
        else:
            C.pieza(C.elipse(cxl + s(0.2), cyl + s(0.6), max(0.7, s(r * 0.22)), max(1.0, s(r * 0.46))), plano_color(C, "#1a0806"))
            C.px([(cxl - s(r * 0.45), cyl - s(r * 0.35))], "#ffffff")
            if r > 4.5: C.px([(cxl - s(r * 0.45) + 1, cyl - s(r * 0.35))], "#fff2c0")
        # párpado: media luna de chapa con grosor, caída sobre el tercio de arriba (en los pequeños, sobre el cuarto)
        cub = 0.7 if peq else 0.55
        lid = C.elipse(cxl, cyl - rl * cub, rl + s(0.8), rl * 0.7) & C.elipse(cxl, cyl, rl + s(0.6), rl + s(0.4))
        lid &= ~C.elipse(cxl + s(0.4), cyl + rl * (0.75 if peq else 0.55), rl * 1.25, rl * 0.95)
        C.pieza(lid, C.color(C.I_esfera(cxl - s(1), cyl - rl * 0.8, rl + s(1), rl * 0.8, spec=0.7) * f * ff, LATON, dither=0), perfil=LATON[9])
        C.pieza(C.elipse(X(ex - r - 1), Y(ey + 0.5), max(s(1.1), 0.9), max(s(1.1), 0.9)), C.color(C.I_esfera(X(ex - r - 1.3), Y(ey), s(1.1), s(1.1), spec=0.9) * f, HIERRO, dither=0))

    # ---- terrones que saltan del taladro
    for x, y, r in [(8, 40, 2.6), (14, 30, 1.8), (4, 49, 1.6), (22, 36, 1.4)]:
        terron(C, X(x), Y(y), s(r), rnd, f)
    return C


def b_topo():
    C = Comp(128, 100)
    topo(C)
    return C


def sombra_de(C, n0, alcance=4.5):
    """Lo que se ha pintado desde la pieza n0 tapa a lo de antes: oscurece lo de detrás junto a su contorno,
    más fuerte abajo a la derecha (la luz viene de arriba a la izquierda)."""
    nuevo = C.dueno >= n0
    viejo = (C.dueno >= 0) & ~nuevo
    dist = ndimage.distance_transform_edt(~nuevo)
    dir_ = ndimage.shift(nuevo.astype(float), (2, 1.6), order=0) > 0                  # proyectada abajo a la derecha
    for lim, fac in ((1.5, 0.6), (3.0, 0.75), (alcance, 0.88)):
        m = viejo & (dist <= lim)
        C.rgb[m] = (C.rgb[m] * fac).astype(np.uint8)
        viejo = viejo & ~m
    m = (C.dueno >= 0) & ~nuevo & dir_
    C.rgb[m] = (C.rgb[m] * 0.85).astype(np.uint8)


def ladera(C, masas, rnd, f=1.0, suelo=None, x0=0, x1=128, guijas=()):
    """Tierra removida que baja: masas redondas solapadas, su textura de grumos y piedrecitas, y en el canto de arriba
    una corona de terrones de tamaños distintos; los que ruedan ladera abajo, sueltos y más pequeños."""
    m = montecillo(C, masas, f, suelo=suelo)
    grumos(C, m, rnd, dens=0.032, f=f)
    def borde(xv):
        col = m[:, int(min(C.w - 1, max(0, xv)))]
        return float(np.argmax(col)) if col.any() else None
    xs = [x for x in range(int(x0), int(x1)) if borde(x) is not None]
    if xs: corona(C, xs[0] + 1, xs[-1] - 1, lambda xv: (borde(xv) if borde(xv) is not None else 99) + 0.8, rnd, f, rmin=1.1, rmax=2.8, paso=2.4)
    ys, xx = np.where(ndimage.binary_erosion(m, iterations=3))
    for _ in range(4 if len(xx) > 200 else 2):                                          # terrones caídos por la ladera
        k = rnd.randrange(len(xx)); terron(C, xx[k], ys[k], rnd.uniform(1.1, 2.2), rnd, f)
    for x, y, r in guijas: guija(C, x, y, r, f)
    return m


def v_topos():
    """La cuadrilla: tres topos que salen juntos; los de atrás, más pequeños y algo más oscuros."""
    C = Comp(128, 100)
    rnd = random.Random(50)
    # el topo de atrás a la derecha: la tierra baja desde él hasta el suelo, ancha, y se junta con la del de delante
    ladera(C, [(102, 59, 8, 4.5), (114, 59, 9, 5), (123, 63, 5, 5), (100, 68, 10, 6), (114, 67, 12, 7), (124, 72, 6, 7),
               (96, 78, 10, 7), (110, 78, 13, 8), (123, 82, 7, 8), (92, 89, 12, 8), (108, 89, 14, 9), (122, 92, 8, 8),
               (100, 97, 20, 4), (118, 97, 12, 4), (89, 66, 7, 6), (92, 74, 6, 6)],
           rnd, 0.78, suelo=86, x0=92, x1=128, guijas=[(110, 70, 1.3), (121, 80, 1.3), (114, 88, 1.1)])
    n0 = len(C.piezas)
    topo(C, cx=96, base=55, e=0.56, semilla=52, f=0.84, humo=True, garras=False)
    # el de atrás a la izquierda: la tierra baja desde su montón hasta la del de delante
    n1 = len(C.piezas)
    ladera(C, [(8, 73, 7, 5), (19, 72, 8, 5), (29, 75, 7, 4.5), (11, 81, 8, 6), (24, 82, 8, 5.5), (5, 89, 6, 5.5), (16, 90, 9, 6), (29, 89, 7, 5),
               (10, 96, 9, 4), (24, 96, 9, 4), (33, 82, 6, 5), (36, 88, 5, 5)],
           rnd, 0.82, suelo=90, x0=0, x1=34, guijas=[(9, 82, 1.4), (26, 92, 1.3)])
    sombra_de(C, n1, 3)
    n2 = len(C.piezas)
    topo(C, cx=38, base=68, e=0.6, semilla=53, f=0.9, humo=True, abolladura=True)
    sombra_de(C, n2)
    n3 = len(C.piezas)
    topo(C, cx=62, base=95, e=0.68, semilla=54, f=1.0, humo=False)
    sombra_de(C, n3)
    return C


GUIONES = {"B_TOPO": b_topo, "V_TOPOS": v_topos}
