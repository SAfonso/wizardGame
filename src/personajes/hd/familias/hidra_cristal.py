# Hidra de cristal (B_HIDRA), jefe del Hada Helada. Lienzo de 144x168.
# Un cuerpo de cristal violeta, macizo y lleno de púas, del que salen cuatro cuellos largos con cuatro cabezas que
# miran desde arriba. Cristal: caras planas que reciben la luz cada una a su manera, aristas claras, brillo duro
# y una luz que pasa por dentro y sale por el lado de la sombra.
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color

CRIS = tonos(["#ffffff", "#f2dcff", "#d8acff", "#bc80fa", "#9a58ea", "#7638cc", "#5424a4", "#381878", "#220c4e"], 11)
BRILLO = "#ffffff"
OJO_I = ["#fff4ff", "#ffb4f0", "#ff5adc", "#c822b0", "#7a0e6a"]
SUELO = tonos(["#5a5272", "#3e3854", "#2a2640", "#1a1828"], 6)


def _I_caras(C, m, semillas, cx, cy, rx, ry, rnd, jit=0.32):
    """Intensidad por caras planas: cada celda toma la normal de la esfera en su semilla, algo torcida al azar.
    Devuelve la intensidad y la máscara de las aristas entre caras."""
    S = np.array(semillas, float)
    d = (C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2
    cel = np.argmin(d, axis=2)
    I = np.zeros((C.h, C.w))
    for i, (sx, sy) in enumerate(semillas):
        nx = (sx - cx) / rx + rnd.uniform(-jit, jit); ny = (sy - cy) / ry + rnd.uniform(-jit, jit)
        nz = math.sqrt(max(0.05, 1 - min(0.95, nx * nx + ny * ny)))
        Ii = C._I(np.full_like(C.xx, nx), np.full_like(C.xx, ny), np.full_like(C.xx, nz), spec=0.3, brillo=16) * 0.8
        I[cel == i] = Ii[cel == i]
    ar = np.zeros((C.h, C.w), bool)
    ar[:, :-1] |= cel[:, :-1] != cel[:, 1:]; ar[:-1, :] |= cel[:-1, :] != cel[1:, :]
    return I, ar & m, cel


def _luz_interior(C, m, I, f=0.32):
    """La luz atraviesa el cristal: el lado de la sombra no se apaga del todo, se enciende por dentro."""
    dt = ndimage.distance_transform_edt(m)
    dentro = np.clip(dt / 6, 0, 1)
    return np.clip(I + f * dentro * (1 - I) * 0.8, 0, 1)


def facetado(C, m, n, cx, cy, rx, ry, rnd, f=1.0):
    """Caras de tamaños muy distintos: unas pocas grandes en el centro y otras pequeñas hacia los bordes."""
    ys, xs = np.where(m)
    dt = ndimage.distance_transform_edt(m)
    sem = []; intentos = 0
    while len(sem) < n and intentos < 5000:
        intentos += 1
        k = rnd.randrange(len(xs)); p = (xs[k] + 0.5, ys[k] + 0.5)
        sep = max(rx, ry) * 1.25 / math.sqrt(n) * (0.55 + 0.9 * min(1, dt[ys[k], xs[k]] / (max(rx, ry) * 0.5)))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > sep ** 2 for q in sem):
            sem.append(p)
    I, ar, cel = _I_caras(C, m, sem, cx, cy, rx, ry, rnd)
    I = _luz_interior(C, m, I) * f
    I = I * 0.9 + C.I_esfera(cx - rx * 0.2, cy - ry * 0.2, rx * 1.3, ry * 1.3) * 0.12   # cada cara, un poco más clara hacia la luz
    col = C.color(np.clip(I, 0, 1), CRIS, dither=0)
    # aristas solo donde dos caras se ven distintas: un tono más clara que la cara más clara (o oscura, en la sombra)
    Imax = ndimage.maximum_filter(I, size=3); Imin = ndimage.minimum_filter(I, size=3)
    ar &= (Imax - Imin) > 0.07
    k = len(CRIS)
    idx = np.clip(np.round((1 - Imax) * (k - 1)) - 2, 0, k - 1).astype(int)
    luz = ar & (Imax > 0.4); som = ar & ~luz
    col[luz] = np.array([rgb(c) for c in CRIS])[idx[luz]]; col[som] = rgb(CRIS[8])
    return col, I


def cuello(C, pts, r0, r1, rnd, f=1.0):
    """Cuello de cristal: un prisma de cinco caras que se dobla; tramos de crecimiento con su arista clara."""
    P = curva(pts, 10, cerrada=False); n = len(P) - 1
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); tt = np.zeros((C.h, C.w)); kk = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = r0 + (r1 - r0) * k / n
        mm = C.capsula(a, b, ra, ra)
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        t = np.clip(((C.xx - a[0]) * px_ + (C.yy - a[1]) * py_) / ra, -1, 1)
        if px_ < 0: t = -t; px_, py_ = -px_, -py_
        tq = np.clip(np.round(t * 2.2) / 2.2, -0.96, 0.96)                    # caras planas del prisma
        Ii = C._I(tq * px_, tq * py_, np.sqrt(1 - tq * tq), spec=0.6, brillo=12)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; tt[nuevo] = t[nuevo]; kk[nuevo] = k; m |= mm
    I = _luz_interior(C, m, I, 0.3) * f
    col = C.color(np.clip(I, 0, 1), CRIS, dither=0.12)
    # aristas del prisma, a lo largo del cuello
    for e in (-0.68, -0.23, 0.23, 0.68):
        ar = m & (np.abs(tt - e) < 0.09)
        col[ar & (tt < 0)] = rgb(CRIS[1] if f >= 0.95 else CRIS[3]); col[ar & (tt >= 0)] = rgb(CRIS[6])
    C.pieza(m, col, perfil=CRIS[9])
    # juntas de crecimiento: cada tramo, de largo distinto, monta un poco sobre el siguiente
    k = 0; paso = [9, 13, 8, 11, 14, 10]
    j = 0
    while True:
        k += paso[j % len(paso)]; j += 1
        if k >= n - 4: break
        (x0, y0), (x1, y1) = P[k - 1], P[k + 1]; L = math.hypot(x1 - x0, y1 - y0) + 1e-6
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L; x, y = P[k]; r = r0 + (r1 - r0) * k / n
        tx, ty = (x1 - x0) / L, (y1 - y0) / L
        a, b = (x - nx * r, y - ny * r), (x + nx * r, y + ny * r)
        mid = (x + tx * 1.5, y + ty * 1.5)
        C.trazo([a, mid, b], CRIS[7], solo=m)
        C.trazo([(a[0] - tx, a[1] - ty), (mid[0] - tx, mid[1] - ty), (b[0] - tx, b[1] - ty)], CRIS[1], solo=m)
    return m, P


def punta(C, x, y, w, h, ang=0.0, f=1.0, perfil=True):
    """Púa de cristal: prisma de seis caras con la punta tallada. Dos caras se ven: la de la luz y la de la sombra."""
    ca, sa = math.cos(ang), math.sin(ang)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)            # u a lo ancho, v hacia arriba (negativo)
    bl, bm, br = T(-w, 0), T(w * 0.15, w * 0.3), T(w, 0)
    sl, sm, sr = T(-w * 0.9, -h * 0.68), T(w * 0.12, -h * 0.64), T(w * 0.85, -h * 0.7)
    tip = T(w * 0.05, -h)
    caras = [([bl, bm, sm, sl], 0.86), ([bm, br, sr, sm], 0.42), ([sl, sm, tip], 1.0), ([sm, sr, tip], 0.6)]
    todo = np.zeros((C.h, C.w), bool)
    for pts, v in caras:
        mm = C.poly(pts) | C.poly(pts[::-1])
        todo |= mm
    I = np.zeros((C.h, C.w))
    for pts, v in caras:
        mm = C.poly(pts)
        grad = np.clip(1 - ((C.xx - x) * -sa + (C.yy - y) * ca) / -h, 0, 1)   # algo más clara hacia la punta
        I[mm] = (v * (0.78 + 0.22 * grad))[mm]
    I = np.clip(_luz_interior(C, todo, I, 0.22) * f, 0, 1)
    C.pieza(todo, C.color(I, CRIS, dither=0.1), perfil=CRIS[9] if perfil else None)
    C.trazo([bm, sm, tip], CRIS[0] if f > 0.9 else CRIS[2], solo=todo)        # arista del lomo, la más clara
    C.trazo([sl, sm], CRIS[2], solo=todo)
    return todo


def cabeza(C, hx, hy, d, rnd, f=1.0, s=1.25):
    """Cabeza de dragón tallada en cristal: cráneo, hocico largo, mandíbula, cuernos, ceja de arista y ojo encendido."""
    X = lambda u: hx + d * u * s
    Y = lambda v: hy + v * s
    # cuernos: nacen por detrás del cráneo, tapados por él
    punta(C, X(-5), Y(-3), 2.8 * s, 15 * s, ang=-d * 0.75, f=f * 0.92)
    punta(C, X(-1), Y(-5), 2.2 * s, 10 * s, ang=-d * 0.45, f=f)
    # crestas de la nuca, más pequeñas cuanto más abajo
    for k, (u, v, h) in enumerate([(-8, 2, 7), (-8.5, 7, 5.5)]):
        punta(C, X(u), Y(v), 1.8 * s, h * s, ang=-d * 1.35, f=f * 0.85)
    # mandíbula de abajo, algo abierta, por detrás del hocico
    jaw = C.poly(curva([(X(-4), Y(4)), (X(4), Y(6.4)), (X(14), Y(7.6)), (X(17), Y(6.8)), (X(12), Y(9.6)), (X(2), Y(10.2)), (X(-5), Y(7.6))], 6))
    col, I = facetado(C, jaw, 4, X(6), Y(8), 12 * s, 4 * s, rnd, f * 0.85)
    C.pieza(jaw, col, perfil=CRIS[9])
    # cráneo y hocico de una pieza, con caras talladas
    cab = C.poly(curva([(X(-8), Y(2)), (X(-7), Y(-4)), (X(-2), Y(-7)), (X(5), Y(-6)), (X(11), Y(-2.6)), (X(18), Y(-0.6)), (X(20), Y(2.6)), (X(17), Y(5.6)), (X(8), Y(5.8)), (X(0), Y(6.6)), (X(-6), Y(6))], 7))
    col, I = facetado(C, cab, 10, X(3), hy, 14 * s, 8 * s, rnd, f)
    C.pieza(cab, col, perfil=CRIS[9])
    # la boca, en sombra violeta profunda, con la luz de dentro
    boca = C.poly(curva([(X(-1), Y(6.2)), (X(8), Y(6.2)), (X(16), Y(5.8)), (X(14), Y(7.6)), (X(6), Y(8)), (X(0), Y(7.4))], 4))
    C.pieza(boca, plano_color(C, "#2a0c4e")); C.trazo([(X(2), Y(7.4)), (X(10), Y(7.4))], "#7a2aa8", solo=boca)
    # dientes: puntas pequeñas que asoman entre el hocico y la mandíbula
    for u in (5, 10.5, 15):
        t = C.poly([(X(u - 1.3), Y(5.6)), (X(u + 1.3), Y(5.8)), (X(u + 0.3), Y(9.4))])
        C.pieza(t, C.color(np.full_like(C.xx, 0.92) * f, CRIS, dither=0), perfil=CRIS[7])
    # orificio de la nariz: hoyo con labio claro
    C.px([(X(17), Y(0.6))], CRIS[8]); C.px([(X(17) + d * 0.6, Y(1.6))], CRIS[2])
    # el ojo: cuenca honda, globo que brilla, pupila rasgada, brillo y una ceja de arista que lo cubre
    ex, ey = X(3.5), Y(-1)
    C.pieza(C.elipse(ex, ey, 4.2 * s, 3.2 * s), plano_color(C, "#2a0c4e"))
    di = np.hypot((C.xx - ex) / (3.2 * s), (C.yy - ey - 0.3) / (2.4 * s))
    colo = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(OJO_I): colo[di >= k / len(OJO_I)] = rgb(c)
    C.pieza(C.elipse(ex, ey + 0.3, 3.2 * s, 2.4 * s), colo)
    C.pieza(C.elipse(ex + d * 0.4, ey + 0.4, 0.8, 2.2 * s), plano_color(C, "#3a0436"))
    C.px([(ex - 1.6 * s, ey - 1)], BRILLO)
    ceja = C.poly(curva([(X(-1.5), Y(-3)), (X(3), Y(-5.8)), (X(8.5), Y(-3.4)), (X(7.5), Y(-2.4)), (X(3), Y(-3.8)), (X(-0.5), Y(-1.6))], 4))
    C.pieza(ceja, C.color(np.full_like(C.xx, 0.85) * f, CRIS, dither=0), perfil=CRIS[8])
    C.trazo([(X(0), Y(-3.4)), (X(3), Y(-5.2)), (X(7), Y(-3.6))], CRIS[0] if f > 0.9 else CRIS[2], solo=ceja)


def hidra():
    C = Comp(144, 168); rnd = random.Random(53)
    # ---- los cuatro cuellos, de atrás adelante, con sus cabezas; los de atrás algo más apagados
    cuellos = [
        ([(70, 112), (74, 80), (76, 50), (76, 28)], 8.5, 5.6, (68, 20), -1, 0.82),     # el del centro, el más alto, detrás
        ([(88, 114), (104, 86), (110, 60), (110, 44)], 8.5, 5.6, (116, 38), 1, 0.9),    # el de la derecha
        ([(54, 120), (40, 110), (35, 98), (35, 88)], 8.5, 5.6, (28, 82), -1, 0.9),      # el de abajo a la izquierda
        ([(60, 112), (44, 84), (38, 60), (38, 44)], 8.5, 5.6, (31, 38), -1, 1.0),       # el de la izquierda, delante
    ]
    for pts, r0, r1, (hx, hy), d, f in cuellos:
        cuello(C, pts, r0, r1, rnd, f)
        cabeza(C, hx, hy, d, rnd, f)
    # ---- púas del lomo, detrás del cuerpo: asoman por encima del borde
    for x, y, w, h, a in [(46, 122, 4, 18, -0.5), (60, 112, 4.6, 22, -0.18), (84, 110, 4.6, 24, 0.12), (100, 118, 4, 18, 0.45), (72, 108, 3.4, 14, 0.0)]:
        punta(C, x, y, w, h, ang=a, f=0.92)
    # ---- el cuerpo: masa de cristal tallada, hundida en el suelo; el borde de abajo, irregular
    # el cristal sí es recto: contorno de caras talladas, con los vértices irregulares
    cuerpo = C.poly([(24, 164), (20, 152), (23, 139), (31, 127), (42, 118), (55, 111), (72, 107), (88, 109), (102, 115), (114, 125), (122, 137), (126, 150), (122, 164), (98, 166), (72, 165), (46, 166)])
    col, I = facetado(C, cuerpo, 20, 72, 136, 54, 34, random.Random(7))
    C.pieza(cuerpo, col, perfil=CRIS[9])
    # grietas de dentro: fracturas blancas que se ven a través del cristal, con su lado oscuro
    for pts in [[(44, 134), (50, 140), (49, 148)], [(88, 126), (94, 134), (100, 136)], [(66, 146), (72, 150)]]:
        C.trazo([(x + 1, y + 1) for x, y in pts], CRIS[7], solo=cuerpo); C.trazo(pts, CRIS[1], solo=cuerpo)
    # la base se oscurece donde se hunde en el suelo
    t = np.clip((C.yy - 146) / 18, 0, 1) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.25
    for umbral, fct in ((0.25, 0.88), (0.6, 0.86), (0.85, 0.85)):
        C.oscurece(cuerpo & (t > umbral), fct)
    # ---- púas delante, en los hombros y en el flanco, de tamaños distintos
    # ---- en cada hombro, un racimo de púas que nacen juntas del cuerpo, de tamaños distintos
    for x, y, w, h, a in [(36, 130, 4.4, 17, -0.85), (40, 127, 3, 11, -0.4), (33, 136, 2.6, 9, -1.25),
                          (108, 130, 4.2, 16, 0.8), (104, 126, 2.8, 10, 0.35), (112, 136, 2.4, 8, 1.2)]:
        punta(C, x, y, w, h, ang=a)
    # ---- el suelo donde se apoya: una franja de tierra helada con el borde de arriba irregular, y cascotes de cristal
    suelo = C.poly(curva([(10, 168), (12, 163.4), (22, 160.6), (34, 161.8), (46, 159.8), (60, 162.4), (74, 160.2), (88, 162.6), (102, 159.6), (116, 161.4), (128, 160.4), (136, 164), (138, 168)], 6)) & (C.yy < 168)
    C.pieza(suelo, C.color(np.clip(C.I_borde(suelo, R=3) * 0.6 + 0.12, 0, 1), SUELO, dither=0.3), perfil=SUELO[5])
    C.oscurece(suelo & (C.yy < 163.5) & (C.xx > 24) & (C.xx < 122), 0.7)       # sombra de contacto bajo el cuerpo
    for x, y, w, h, a in [(16, 165, 2.4, 7, -0.5), (21, 166, 1.8, 5, 0.3), (126, 165, 2.6, 8, 0.45), (132, 166, 1.8, 5, -0.2)]:
        punta(C, x, y, w, h, ang=a, f=0.9)
    # ---- escarcha suelta en el aire: el frío del Hada Helada
    for x, y in [(8, 128), (136, 100), (100, 14), (40, 8)]:
        C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#d8c8ff")
    return C


GUIONES = {"B_HIDRA": hidra}
