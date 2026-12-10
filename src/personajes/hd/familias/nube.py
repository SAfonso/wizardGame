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


def nubarron(C, lobulos, relieves=()):
    """La nube como un solo relieve: cada lóbulo es un bollo (media esfera achatada) y el conjunto toma, en
    cada píxel, el bollo que más sobresale; los de delante tienen más altura (z). La luz sale de la normal de
    ese relieve suavizado, así que entre bollos no hay líneas: el de detrás se hunde en sombra bajo el borde
    del de delante (oclusión) y cada bollo tiene su luz arriba a la izquierda y su panza oscura.
    lobulos: (x, y, rx, ry, z, rot). relieves: bultos que se suman encima (ceño, mejillas)."""
    H = np.full((C.h, C.w), -1e3); m = np.zeros((C.h, C.w), bool)
    for x, y, rx, ry, z, rot in lobulos:
        dx, dy = C.xx - x, C.yy - y; c, s_ = math.cos(rot), math.sin(rot)
        u, v = (dx * c + dy * s_) / rx, (-dx * s_ + dy * c) / ry
        d2 = u * u + v * v; e = d2 <= 1
        h = z + 0.85 * min(rx, ry) * np.sqrt(np.clip(1 - d2, 0, 1))
        H = np.where(e & (h > H), h, H); m |= e
    base = H.copy()
    for x, y, rx, ry, alto, rot in relieves:
        dx, dy = C.xx - x, C.yy - y; c, s_ = math.cos(rot), math.sin(rot)
        u, v = (dx * c + dy * s_) / rx, (-dx * s_ + dy * c) / ry
        H = H + alto * np.sqrt(np.clip(1 - u * u - v * v, 0, 1)) ** 0.7 * m
    Hs = np.where(m, H, 0.0)
    Hs = ndimage.gaussian_filter(Hs, 0.7)
    gy, gx = np.gradient(Hs)
    I = C._I(-gx * 0.9, -gy * 0.9, np.ones_like(gx), amb=0.16, spec=0.05)
    lleno = ndimage.gaussian_filter(np.where(m, H, 0.0), 4.0) / np.maximum(ndimage.gaussian_filter(m.astype(float), 4.0), 0.2)
    ocl = np.clip((lleno - H) / 5.0, 0, 1)                                    # hundido entre bollos: en sombra
    I = I * (1 - 0.55 * ocl)
    return m, I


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
    # ---- los bollos: cresta de atrás (baja), masas de los lados, la cara delante y la panza achatada
    L = [  # x, y, rx, ry, z, rot
        (60, 15, 11, 9.5, 0, 0), (75, 13, 9, 8, 0, 0.2), (46, 22, 12, 10, 0, -0.2), (88, 21, 13, 11, 1, 0.1),
        (33, 31, 11, 9, 2, 0), (101, 32, 12, 10, 2, 0.15), (66, 23, 13, 10, 2, 0), (52, 30, 12, 9, 3, 0),
        (19, 43, 12, 10, 3, 0.1), (110, 43, 12.5, 10, 3, -0.1), (36, 41, 13, 11, 5, 0), (92, 39, 14, 11, 5, 0),
        (7, 54, 6.5, 6, 4, 0), (64, 47, 24, 17, 8, 0),
        (20, 59, 11, 7, 9, 0.1), (37, 63, 11, 6.5, 10, -0.05), (54, 66, 10, 5.5, 11, 0), (72, 66, 11, 6, 11, 0.05),
        (91, 62, 12, 7, 10, 0), (109, 57, 10, 6.5, 9, -0.1), (121, 51, 5.5, 5, 6, 0),
    ]
    # ceño: dos bollos que bajan hacia el centro y se aprietan; mejillas de nube bajo los ojos
    EX, EY = 11.5, 48
    R = [(64 - EX + 1, EY - 7, 10.5, 4.6, 5.5, 0.3), (64 + EX - 1, EY - 7, 10.5, 4.6, 5.5, -0.3),
         (64 - EX + 1, EY + 5.5, 8, 3.2, 2.8, -0.12), (64 + EX - 1, EY + 5.5, 8, 3.2, 2.8, 0.12),
         ]
    m, I = nubarron(C, L, R)
    # las cuencas: la propia nube se hunde en sombra alrededor de cada ojo
    for d in (-1, 1):
        dd = np.sqrt(((C.xx - 64 - d * EX) / 10.5) ** 2 + ((C.yy - EY) / 6.5) ** 2)
        I = I * (1 - 0.42 * np.clip(1 - dd, 0, 1) ** 0.8)
    # el pliegue del entrecejo: los dos bollos del ceño se aprietan y dejan una sombra honda entre ellos
    dd = np.sqrt(((C.xx - 64) / 2.6) ** 2 + ((C.yy - EY + 5) / 5.5) ** 2)
    I = I * (1 - 0.5 * np.clip(1 - dd, 0, 1))
    I = I * (1 - 0.32 * np.clip((C.yy - 40) / 30, 0, 1))                         # la panza, cargada y más oscura
    C.pieza(m, C.color(np.clip(I, 0, 1), NUBE, dither=0.3), perfil=None)
    nub = m
    # ---- filo de plata: el canto de arriba a la izquierda de la cresta recoge la luz
    arriba = nub & ~ndimage.shift(nub, (1, 1), order=0, cval=False)
    C.rgb[arriba & (C.yy < 46) & (C.xx < 100)] = rgb(NUBE[1])
    C.rgb[arriba & (C.yy < 30) & (C.xx < 80) & ((C.xx + C.yy) % 2 == 0)] = rgb(NUBE[0])
    # ---- relámpagos dentro de la nube: se encienden entre los bollos e iluminan lo que tienen cerca
    def fogonazo(cx, cy, r, trazos):
        zona = nub & C.elipse(cx, cy, r, r * 0.8)
        d = np.sqrt((C.xx - cx) ** 2 + (C.yy - cy) ** 2) / r
        f = np.clip(1 - d, 0, 1)[zona] * 0.5
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb("#7c9ee0")) * f[:, None]).astype(np.uint8)
        for pts in trazos:
            C.trazo(pts, RAYO[2], solo=nub); C.trazo(pts[1:-1], RAYO[0], solo=nub)
    fogonazo(101, 36, 12, [[(96, 29), (99, 34), (97, 37), (102, 42)], [(99, 34), (104, 32)]])
    fogonazo(27, 40, 10, [[(30, 34), (27, 39), (29, 40), (25, 45)]])
    # la panza, encendida por dentro donde salen los rayos
    for cx in (38, 92):
        zona = nub & C.elipse(cx, 66, 16, 9)
        d = np.sqrt(((C.xx - cx) / 16) ** 2 + ((C.yy - 68) / 9) ** 2)
        f = np.clip(1 - d, 0, 1)[zona] * 0.45
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb("#6a8ad0")) * f[:, None]).astype(np.uint8)
    # ---- los ojos de relámpago: almendra que asoma bajo el ceño, iris cian con pupila oscura y un brillo
    ceño = np.zeros_like(nub)
    for (x, y, rx, ry, _, rot) in R[:2]:
        ceño |= C.elipse(x, y + 0.6, rx * 0.93, ry * 0.93, rot)
    for d in (-1, 1):                                    # d apunta hacia fuera: ex + d*k es el lado de fuera
        ex, ey = 64 + d * EX, EY
        alm = C.poly(curva([(ex - d * 7, ey + 0.6), (ex - d * 2, ey - 3.6), (ex + d * 4, ey - 4.2), (ex + d * 7.8, ey - 1.6),
                            (ex + d * 4, ey + 3), (ex - d * 3, ey + 3.2)], 6)) & ~ceño
        # el ojo enciende la cuenca: un halo azul suave alrededor de la almendra
        dist = ndimage.distance_transform_edt(~alm)
        halo = nub & ~alm & (dist < 4)
        fh = (np.clip(1 - dist / 4, 0, 1) * 0.35)[halo]
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb("#5a86d8")) * fh[:, None]).astype(np.uint8)
        # globo: blanco azulado que se apaga hacia los rabillos y bajo el párpado
        di = np.sqrt(((C.xx - ex) / 7.5) ** 2 + ((C.yy - ey - 0.8) / 3.6) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(["#e8faff", "#c4ecff", "#9bdcff", "#6cbcf0"]):
            col[di >= 0.25 + k * 0.22] = rgb(c)
        col[di < 0.25] = rgb("#e8faff")
        C.rgb[alm] = col[alm]
        # iris: degradado cian, más claro abajo (brilla por dentro), anillo oscuro, pupila y brillo
        ix, iy = ex - d * 0.8, ey - 0.2
        ri = np.sqrt(((C.xx - ix) / 3.4) ** 2 + ((C.yy - iy) / 3.4) ** 2)
        iris = alm & (ri <= 1)
        t = np.clip((C.yy - (iy - 3)) / 6, 0, 1)
        IRIS = ["#1e4f8c", "#2f7fcc", "#3fa2e4", "#58b4ec", "#8ad2f8"]
        k = np.clip((t * 3.2 + (1 - ri) * 1.2 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.5).round(), 0, 4).astype(int)
        colI = np.array([rgb(c) for c in IRIS])[k]
        colI[ri > 0.82] = rgb("#1e4f8c")
        C.rgb[iris] = colI[iris]
        pup = alm & (((C.xx - ix) / 1.3) ** 2 + ((C.yy - iy - 0.2) / 2.1) ** 2 <= 1)
        C.rgb[pup] = rgb("#0a1430")
        C.px([(ix - 1.6, iy - 1.4)], "#ffffff"); C.px([(ix + 1.2, iy + 1.6)], "#bff0ff")
        # el párpado de nube echa sombra sobre la parte alta del ojo
        sombra = alm & ndimage.binary_dilation(ceño, iterations=2) & ~ndimage.binary_dilation(ceño, iterations=0)
        C.rgb[sombra] = (C.rgb[sombra] * 0.62).astype(np.uint8)
        # rabillos: la almendra se cierra con la nube de alrededor, sin marco
        rab = alm & ~ndimage.binary_erosion(alm, iterations=1) & (np.abs(C.xx - ex) > 5)
        C.rgb[rab] = (C.rgb[rab] * 0.75).astype(np.uint8)
        # el canto de abajo del ceño recoge el resplandor del ojo
        filo = ceño & ndimage.binary_dilation(alm, iterations=1)
        C.tinte(filo, "#7ea4e8", 0.45)
        # chispa que se escapa por el rabillo de fuera: nace pegada a la punta de la almendra, sin hueco, se
        # quiebra hacia arriba y se apaga; la nube de alrededor coge su resplandor
        ys_, xs_ = np.where(alm)
        k_ = np.argmax(d * xs_); px0, py0 = xs_[k_], ys_[k_]                             # la punta de fuera del ojo
        chis = [(px0 + d * 1, py0), (px0 + d * 2, py0 - 1), (px0 + d * 3, py0 - 1), (px0 + d * 4, py0 - 2), (px0 + d * 4, py0 - 3)]
        dc = np.sqrt((C.xx - px0 - d * 2.5) ** 2 + (C.yy - py0 + 1.5) ** 2)
        zc = nub & ~alm & (dc < 4)
        fc = (np.clip(1 - dc / 4, 0, 1) * 0.5)[zc]
        C.rgb[zc] = (C.rgb[zc] * (1 - fc[:, None]) + np.array(rgb("#6aa6e8")) * fc[:, None]).astype(np.uint8)
        for j, (x_, y_) in enumerate(chis):
            C.px([(x_, y_)], [RAYO[1], RAYO[1], RAYO[2], RAYO[2], RAYO[3]][j])
    # ---- los rayos que suelta: nacen dentro de la panza, abren la tinta al salir y encienden los bollos de alrededor
    def salida(cx):
        yb = np.where(nub[:, cx])[0].max()                                     # el canto de abajo de la nube
        # los bollos de alrededor, iluminados desde la salida: más fuerte cerca y en su panza
        d = np.sqrt(((C.xx - cx - 0.5) / 13) ** 2 + ((C.yy - yb + 1) / 9) ** 2)
        zona = nub & (d < 1)
        f = (np.clip(1 - d, 0, 1) ** 1.1 * 0.62)[zona]
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb("#78b8f0")) * f[:, None]).astype(np.uint8)
        canto = nub & ~ndimage.shift(nub, (-1, 0), order=0, cval=False) & (np.abs(C.xx - cx - 0.5) < 9) & (C.yy > yb - 5)
        C.rgb[canto & (np.abs(C.xx - cx - 0.5) < 4.5)] = rgb(RAYO[2])
        C.rgb[canto & (np.abs(C.xx - cx - 0.5) >= 4.5)] = rgb(RAYO[3])
        # el tronco del rayo, ya encendido dentro de la nube
        for (x, y, c) in [(cx + 1, yb - 7, RAYO[3]), (cx + 1, yb - 6, RAYO[2]), (cx, yb - 5, RAYO[2]), (cx, yb - 4, RAYO[1]),
                          (cx - 1, yb - 3, RAYO[1]), (cx, yb - 3, RAYO[0]), (cx, yb - 2, RAYO[0]), (cx + 1, yb - 2, RAYO[1]),
                          (cx, yb - 1, RAYO[0]), (cx + 1, yb - 1, RAYO[0]), (cx, yb, RAYO[0]), (cx + 1, yb, RAYO[0])]:
            C.px([(x, y)], c)
        for (x, y) in [(cx - 1, yb - 1), (cx + 2, yb - 1), (cx - 1, yb), (cx + 2, yb), (cx - 1, yb - 2), (cx + 2, yb - 3)]:
            C.px([(x, y)], RAYO[2])
        # la tinta se abre donde sale: el canto de abajo pasa a resplandor
        for x in range(cx - 4, cx + 6):
            col_ = np.where(nub[:, x])[0]
            if not len(col_): continue
            y = col_.max() + 1; dx = abs(x - cx - 0.5)
            C.luz([(x, y)], RAYO[0] if dx < 1 else (RAYO[2] if dx < 2.5 else (RAYO[3] if dx < 4 else RAYO[4])), tinta=True)
        return yb + 1
    y1 = salida(38)
    rayo(C, [(38, y1), (36, 80), (41, 83), (35, 95), (39, 97), (33, 108)], grosor=2)
    rayo(C, [(36, 80), (29, 86), (30, 90)], rama=True)
    y2 = salida(92)
    rayo(C, [(92, y2), (95, 81), (90, 84), (97, 96), (93, 98), (98, 109)], grosor=2)
    rayo(C, [(96, 96), (103, 101), (103, 104)], rama=True)
    # ---- lluvia: trazos inclinados, más claros arriba, que se pierden hacia abajo
    for k in range(26):
        x = 10 + k * 4.4 + rnd.uniform(-1.5, 1.5); y0 = 72 + rnd.uniform(0, 24) + (k % 3) * 3
        L_ = rnd.randint(3, 6)
        pts = [(x - j * 0.4, y0 + j) for j in range(L_)]
        C.luz(pts[:2], LLUVIA[0]); C.luz(pts[2:], LLUVIA[1] if y0 < 86 else LLUVIA[2])
    return C


GUIONES = {"B_NUBE": nube}
