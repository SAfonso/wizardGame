# Nube de tormenta (B_NUBE). Una nube negra de tormenta, arriba, que mira con dos ojos de relámpago bajo un
# ceño de nubarrón y suelta rayos y lluvia por debajo. Pistas: está en lo alto, es nube cargada (rayo).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import CompLuz, union_I
from villanos_hd import curva

NUBE = tonos(["#c4c2da", "#9896b4", "#706e8e", "#52506e", "#3a3854", "#28263c", "#1a1828", "#100e1a"], 11)
RAYO = ["#ffffff", "#e8faff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"]
LLUVIA = ["#9bdcff", "#58b4ec", "#3a7ab8", "#2a5a94"]


def bocanada(C, x, y, rx, ry, f=1.0, perfil=NUBE[6], bultos=5, rnd=None):
    """Una masa de nube: un cuerpo blando y, por su borde de arriba, bocanadas más pequeñas que rompen el
    contorno (coliflor). Todas se funden en una sola forma (union_I): se insinúan sin parecer globos.
    f oscurece las que quedan abajo o detrás."""
    partes = [(x, y, rx, ry)]
    for k in range(bultos):                                                    # por el arco de arriba
        a = math.pi * (1.08 + 0.84 * k / max(1, bultos - 1)) + (rnd.uniform(-0.12, 0.12) if rnd else 0)
        r = min(rx, ry) * ((rnd.uniform(0.38, 0.5)) if rnd else 0.44)
        partes.append((x + math.cos(a) * (rx - r * 0.7), y + math.sin(a) * (ry - r * 0.7), r * 1.12, r))
    m, I = union_I(C, partes, spec=0.06, mezcla=0.5)
    abajo = np.clip((C.yy - y) / ry, 0, 1)                                     # la panza de cada masa, cargada
    I = I * (1 - 0.38 * abajo)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), NUBE, dither=0.45), perfil=perfil)
    return m


def rayo(C, pts, grosor=1, rama=False):
    """Un rayo: tramos largos casi rectos con quiebros secos, núcleo blanco, filo azul y un resplandor
    tenue a los lados; se pinta encima de todo, sin tinta, y nace sobre la tinta de la nube."""
    glow, filo, nucleo = [], [], []
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
        for k in range(n + 1):
            x = round(a[0] + (b[0] - a[0]) * k / n); y = round(a[1] + (b[1] - a[1]) * k / n)
            nucleo.append((x, y))
            filo += [(x - 1, y), (x + grosor, y)]
            if grosor > 1: nucleo.append((x + 1, y))
            if y % 2 == 0: glow += [(x - 2, y), (x + grosor + 1, y)]
    C.luz(glow, RAYO[5], tinta=True)
    C.luz(filo, RAYO[3] if rama else RAYO[2], tinta=True)
    C.luz(nucleo, RAYO[1] if rama else RAYO[0], tinta=True)


def nube():
    C = CompLuz(128, 112); rnd = random.Random(111)
    # ---- masas de atrás: la cresta del cumulonimbo, de atrás adelante
    for x, y, rx, ry, f, b in [(66, 18, 16, 12, 0.95, 4), (50, 26, 21, 16, 0.92, 5), (82, 24, 21, 16, 0.9, 5),
                               (28, 40, 17, 13, 0.88, 4), (102, 38, 18, 14, 0.82, 4)]:
        bocanada(C, x, y, rx, ry, f, bultos=b, rnd=rnd)
    # ---- masas de delante: la panza ancha, oscura y cargada
    for x, y, rx, ry, f, b in [(16, 54, 13, 10, 0.78, 3), (112, 54, 13, 10, 0.7, 3), (40, 58, 18, 11, 0.74, 4),
                               (90, 58, 18, 11, 0.68, 4), (64, 46, 29, 19, 0.92, 6), (64, 63, 22, 8, 0.6, 3)]:
        bocanada(C, x, y, rx, ry, f, bultos=b, rnd=rnd)
    # ---- jirones que cuelgan de la panza
    for x, y, rx, ry in [(28, 65, 6, 3), (52, 70, 7, 3), (78, 70, 6, 2.6), (100, 64, 6, 3)]:
        bocanada(C, x, y, rx, ry, 0.55, bultos=0)
    nub = C.dueno >= 0
    # ---- filo de plata: el borde de arriba a la izquierda de la cresta recoge la luz
    arriba = nub & ~ndimage.shift(nub, (2, 1.5), order=0, cval=False)
    C.rgb[arriba & (C.yy < 44) & ((C.xx + C.yy) % 3 != 0)] = rgb(NUBE[0])
    # ---- relámpagos dentro de la nube: se encienden entre las masas e iluminan lo que tienen cerca
    def fogonazo(cx, cy, r, trazos):
        zona = nub & C.elipse(cx, cy, r, r * 0.8)
        d = np.sqrt((C.xx - cx) ** 2 + (C.yy - cy) ** 2) / r
        f = np.clip(1 - d, 0, 1)[zona] * 0.5
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb("#7c9ee0")) * f[:, None]).astype(np.uint8)
        for pts in trazos:
            C.trazo(pts, RAYO[2], solo=nub); C.trazo(pts[1:-1], RAYO[0], solo=nub)
    fogonazo(101, 40, 12, [[(96, 33), (99, 38), (97, 41), (102, 46)], [(99, 38), (104, 36)]])
    fogonazo(27, 44, 10, [[(30, 38), (27, 43), (29, 44), (25, 49)]])
    # la panza, encendida por dentro donde salen los rayos
    for cx in (38, 92):
        zona = nub & C.elipse(cx, 68, 16, 9)
        d = np.sqrt(((C.xx - cx) / 16) ** 2 + ((C.yy - 70) / 9) ** 2)
        f = np.clip(1 - d, 0, 1)[zona] * 0.45
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb("#6a8ad0")) * f[:, None]).astype(np.uint8)
    # ---- la cara: ceño de nubarrón y dos ojos de relámpago; el ángulo de dentro, más bajo (enfado)
    cara = C.dueno >= 0
    for d in (-1, 1):                                    # d apunta hacia fuera: ex + d*k es el lado de fuera
        ex, ey = 64 + d * 11.5, 48
        C.oscurece(C.elipse(ex, ey, 10, 6) & cara, 0.68)                                    # cuenca honda
        C.oscurece(C.elipse(ex, ey + 0.5, 8, 4.4) & cara, 0.75)
        ctrl = [(ex - d * 7.5, ey + 0.6), (ex - d * 2, ey - 2.2), (ex + d * 4, ey - 3.6), (ex + d * 7.5, ey - 2.4),
                (ex + d * 4, ey + 2.4), (ex - d * 3, ey + 2.8)]
        globo = C.poly(curva(ctrl, 6))
        di = np.sqrt(((C.xx - ex) / 7.5) ** 2 + ((C.yy - ey) / 3.4) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc"]):
            col[di >= k * 0.22] = rgb(c)
        C.pieza(globo, col)
        # iris de chispa y, en medio, la pupila: un relámpago oscuro y fino
        ix, iy = ex - d * 0.6, ey - 0.2
        C.pieza(C.elipse(ix, iy, 2.8, 2.8) & globo, C.color(C.I_esfera(ix - 0.6, iy - 0.6, 2.8, 2.8, spec=0.6),
                tonos(["#ffffff", "#bff0ff", "#58b4ec", "#2a6ab8"], 6), dither=0))
        C.px([(ix + 1, iy - 2), (ix, iy - 1), (ix + 1, iy), (ix, iy + 1), (ix - 1, iy + 2)], "#0e1a3a")
        C.px([(ix - 2, iy - 1.5)], "#ffffff")                                                 # brillo
        # párpado de abajo: reborde de nube con grosor que recorta la almendra
        pinf = C.poly(curva([(ex - d * 8, ey + 0.8), (ex, ey + 2.6), (ex + d * 8, ey - 1), (ex + d * 8, ey + 2.6), (ex, ey + 5.4), (ex - d * 7, ey + 4)], 6))
        C.pieza(pinf, C.color(C.I_esfera(ex - 1, ey + 2.4, 8, 2.8, spec=0.05) * 0.8, NUBE, dither=0.3), perfil=NUBE[8])
        C.trazo([(ex - d * 5, ey + 2.4), (ex + d * 5, ey + 1)], "#4a6aa8", solo=pinf)          # el ojo ilumina su reborde
        # ceño: bocanada gorda y oscura que baja hacia el centro y tapa el párpado de arriba
        ceja = C.poly(curva([(ex - d * 10, ey - 1.6), (ex - d * 2, ey - 8.5), (ex + d * 6, ey - 11), (ex + d * 11, ey - 8),
                             (ex + d * 8, ey - 3.6), (ex + d * 1, ey - 2.6), (ex - d * 6, ey + 0.6)], 6))
        Ic = C.I_esfera(ex + d * 2 - 1, ey - 8, 11, 5.5, spec=0.08) * 0.78
        C.pieza(ceja, C.color(np.clip(Ic, 0, 1), NUBE, dither=0.35), perfil=NUBE[9])
        C.trazo(curva([(ex - d * 7, ey - 3.6), (ex - d * 1, ey - 8.4), (ex + d * 6, ey - 10)], 4, cerrada=False), NUBE[2], solo=ceja)
        C.trazo([(ex - d * 4, ey - 1.4), (ex + d * 6, ey - 3.6)], "#5878b8", solo=ceja)         # el brillo del ojo, debajo
        # chispas que se escapan por el rabillo de fuera
        C.px([(ex + d * 9, ey - 3), (ex + d * 10, ey - 4), (ex + d * 11, ey - 4), (ex + d * 11, ey - 2)], RAYO[2])
        C.px([(ex + d * 10, ey - 4)], RAYO[0])
    # entrecejo fruncido: el pliegue hondo entre las dos cejas
    C.oscurece(C.elipse(64, 44, 2.6, 4) & cara, 0.6)
    C.trazo([(64, 39), (63.6, 42), (64.4, 46)], NUBE[9], solo=cara); C.px([(65, 40), (65, 41)], NUBE[4])
    # ---- los rayos que suelta, nacen de la panza encendida
    rayo(C, [(38, 72), (36, 80), (41, 83), (35, 95), (39, 97), (33, 108)], grosor=2)
    rayo(C, [(36, 80), (29, 86), (30, 90)], rama=True)
    rayo(C, [(92, 72), (95, 81), (90, 84), (97, 96), (93, 98), (98, 109)], grosor=2)
    rayo(C, [(96, 96), (103, 101), (103, 104)], rama=True)
    # ---- lluvia: trazos inclinados, más claros arriba, que se pierden hacia abajo
    for k in range(26):
        x = 10 + k * 4.4 + rnd.uniform(-1.5, 1.5); y0 = 70 + rnd.uniform(0, 26) + (k % 3) * 3
        L = rnd.randint(3, 6)
        pts = [(x - j * 0.4, y0 + j) for j in range(L)]
        C.luz(pts[:2], LLUVIA[0]); C.luz(pts[2:], LLUVIA[1] if y0 < 86 else LLUVIA[2])
    return C


GUIONES = {"B_NUBE": nube}
