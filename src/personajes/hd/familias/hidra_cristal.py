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


def facetado(C, m, n, cx, cy, rx, ry, rnd, f=1.0, nucleo=None, gastado=None, trasluz=False):
    """Caras de tamaños muy distintos: unas pocas grandes en el centro y otras pequeñas hacia los bordes.
    Aristas claras solo en el lado que mira a la luz (arriba a la izquierda); en el de la sombra, la arista es apenas
    un tono más oscura que la cara. nucleo=(x, y, r): la luz que se acumula dentro del cristal, más clara.
    gastado: máscara donde las aristas se borran (roca-madre gastada)."""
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
    if nucleo:
        nx_, ny_, nr = nucleo
        I = I + 0.3 * np.exp(-((C.xx - nx_) ** 2 + (C.yy - ny_) ** 2) / (nr * nr)) * (1 - I)
    col = C.color(np.clip(I, 0, 1), CRIS, dither=0)
    Imax = ndimage.maximum_filter(I, size=3); Imin = ndimage.minimum_filter(I, size=3)
    ar &= (Imax - Imin) > 0.07
    if gastado is not None: ar &= ~gastado
    k = len(CRIS)
    hacia_luz = ((C.xx - cx) / rx + (C.yy - cy) / ry) < 0.05
    luz = ar & (Imax > 0.55) & hacia_luz; som = ar & ~luz
    idx = np.clip(np.round((1 - Imax) * (k - 1)) - 2, 0, k - 1).astype(int)
    col[luz] = np.array([rgb(c) for c in CRIS])[idx[luz]]
    ido = np.clip(np.round((1 - Imin) * (k - 1)) + 1, 0, k - 1).astype(int)
    col[som] = np.array([rgb(c) for c in CRIS])[ido[som]]
    # transparencia: las aristas de las caras de atrás se ven a través del cristal, desplazadas y tenues
    if trasluz:
        fant = ndimage.shift(ar, (4, 3), order=0) & m & ~ndimage.binary_dilation(ar) & (dt > 2)
        if gastado is not None: fant &= ~gastado
        col[fant] = (col[fant] * 0.7 + np.array(rgb(CRIS[1])) * 0.3).astype(np.uint8)
    return col, I


def destello(C, x, y, s=2, solo=None):
    """Brillo especular duro sobre una cara a la luz: núcleo blanco y cuatro rayos cortos que se apagan."""
    C.px([(x, y)], BRILLO)
    for k in range(1, s + 1):
        c = CRIS[0] if k < s else CRIS[2]
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            if solo is None or solo[int(y + dy), int(x + dx)]: C.px([(x + dx, y + dy)], c)


def cuerno(C, pts, r0, f=1.0, sombra_en=None):
    """Cuerno o cresta de cristal: una pieza curva que se afila hasta la punta, con dos caras (luz y sombra) y la
    arista del lomo clara solo por el lado de la luz. sombra_en: máscara de la pieza que lo tapa en la raíz."""
    P = curva(pts, 8, cerrada=False); n = len(P) - 1
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); tt = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = r0 * (1 - k / n) ** 0.9 + 0.35; rb = r0 * (1 - (k + 1) / n) ** 0.9 + 0.35
        mm = C.capsula(a, b, ra, rb)
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if px_ + py_ > 0: px_, py_ = -px_, -py_                               # t < 0: el lado de arriba a la izquierda
        t = np.clip(-((C.xx - a[0]) * px_ + (C.yy - a[1]) * py_) / max(ra, 0.8), -1, 1)
        tq = np.where(t < -0.05, -0.55, 0.45)                                 # dos caras planas
        Ii = C._I(-tq * px_, -tq * py_, np.sqrt(1 - tq * tq), spec=0.5, brillo=10)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; tt[nuevo] = t[nuevo]; m |= mm
    I = np.clip(_luz_interior(C, m, I, 0.25) * f, 0, 1)
    col = C.color(I, CRIS, dither=0.1)
    lomo = m & (np.abs(tt + 0.05) < 0.18)
    col[lomo] = rgb(CRIS[1] if f > 0.9 else CRIS[3])
    C.pieza(m, col, perfil=CRIS[9])
    return m


def cuello(C, pts, r0, r1, rnd, f=1.0):
    """Cuello de cristal de una pieza: un prisma de cinco caras que se dobla y se afina; aristas a lo largo, claras
    solo por el lado de la luz."""
    P = curva(pts, 10, cerrada=False); n = len(P) - 1
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); tt = np.zeros((C.h, C.w)); kk = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = r1 + (r0 - r1) * (1 - k / n) ** 1.4                                # grueso en la base, se afina hacia la cabeza
        rb = r1 + (r0 - r1) * (1 - (k + 1) / n) ** 1.4
        mm = C.capsula(a, b, ra, rb)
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
        col[ar & (tt < 0)] = rgb(CRIS[1] if f >= 0.95 else CRIS[2]); col[ar & (tt >= 0)] = rgb(CRIS[7])
    C.pieza(m, col, perfil=CRIS[9])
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
    """Cabeza de dragón tallada en cristal: cráneo abombado, hocico que se estrecha hasta una punta redondeada,
    mandíbula redonda algo abierta con dientes de cristal, cuernos que salen del cráneo y ojo encendido."""
    X = lambda u: hx + d * u * s
    Y = lambda v: hy + v * s
    Q = lambda pts: [(X(u), Y(v)) for u, v in pts]
    cab = C.poly(curva(Q([(-9, 2), (-9.6, -2.4), (-7.2, -6.2), (-2.6, -7.9), (2.4, -7.4), (6.4, -5.2), (11, -3.6), (16, -2.3),
                          (19.4, -0.8), (20.8, 1.4), (19.8, 3.6), (16.4, 4.8), (8, 5.2), (1, 5.4), (-4, 6.4), (-8, 5.6)]), 7))
    # ---- cuernos y crestas: salen del cráneo hacia atrás, curvados; los tapa el cráneo en la raíz
    cuer = np.zeros((C.h, C.w), bool)
    cuer |= cuerno(C, Q([(-3, -5.5), (-6.5, -10), (-11.5, -13.4), (-15, -13.6)]), 2.6 * s, f * 0.94)
    cuer |= cuerno(C, Q([(1, -6.2), (-1, -10.4), (-4.5, -14.2), (-6.2, -15.6)]), 2.1 * s, f)
    for u, v, L in ((-8.6, 0.6, 6.5), (-8.4, 4.6, 5)):
        cuer |= cuerno(C, Q([(u + 1, v), (u - L * 0.6, v - L * 0.25), (u - L, v + L * 0.1)]), 1.5 * s, f * 0.85)
    # ---- mandíbula de abajo, redonda, algo abierta, por detrás del hocico
    jaw = C.poly(curva(Q([(-6.4, 5.2), (0, 6.6), (8, 8.2), (14.6, 9.0), (17.6, 9.2), (17.2, 10.8), (13, 12.0), (6, 12.6), (0, 12.0), (-4.4, 10.2)]), 7))
    col, I = facetado(C, jaw, 4, X(6), Y(9.5), 12 * s, 4 * s, rnd, f * 0.86)
    C.pieza(jaw, col, perfil=CRIS[9])
    # la boca por dentro: sombra violeta profunda que se enciende un poco hacia el fondo
    boca = C.poly(curva(Q([(-1, 5.0), (8, 4.9), (17, 4.6), (17.2, 8.4), (12, 9.0), (4, 8.2), (-0.6, 6.6)]), 5))
    C.pieza(boca, C.color(np.clip(0.12 + 0.18 * np.exp(-((C.xx - X(3)) ** 2 + (C.yy - Y(6.2)) ** 2) / 16), 0, 1), CRIS, dither=0.3))
    # dientes de cristal: de arriba hacia abajo y de abajo hacia arriba, triangulares, con su cara de luz y de sombra
    for u, arriba, L in ((5, True, 3.0), (10, True, 3.4), (14.8, True, 2.8), (7.6, False, 2.4), (12.6, False, 2.6)):
        v0 = 4.9 if arriba else 8.6
        sg = 1 if arriba else -1
        w = 1.5
        t1 = C.poly([(X(u - w), Y(v0)), (X(u), Y(v0)), (X(u + 0.2), Y(v0 + sg * L))]) | C.poly([(X(u - w), Y(v0)), (X(u + 0.2), Y(v0 + sg * L)), (X(u), Y(v0))])
        t2 = C.poly([(X(u), Y(v0)), (X(u + w), Y(v0)), (X(u + 0.2), Y(v0 + sg * L))]) | C.poly([(X(u + w), Y(v0)), (X(u), Y(v0)), (X(u + 0.2), Y(v0 + sg * L))])
        izq, der = (t1, t2) if d > 0 else (t2, t1)
        C.pieza(izq | der, plano_color(C, CRIS[1] if f > 0.9 else CRIS[2]), perfil=CRIS[7])
        C.pieza(der & ~izq, plano_color(C, CRIS[4]))
    C.trazo(Q([(1, 7.0), (6, 8.4), (11, 9.0), (16, 9.2)]), CRIS[2] if f > 0.9 else CRIS[3], solo=jaw & ~boca)   # canto del labio de abajo
    # ---- cráneo y hocico de una pieza, contorno curvo, con caras talladas solo por dentro
    col, I = facetado(C, cab, 9, X(4), hy, 15 * s, 8 * s, rnd, f, nucleo=(X(6), Y(1), 6), trasluz=True)
    C.pieza(cab, col, perfil=CRIS[9])
    # sombra de contacto del cráneo en la raíz de los cuernos
    dc = ndimage.distance_transform_edt(~cab)
    C.oscurece(cuer & ~cab & (dc < 1.6), 0.6); C.oscurece(cuer & ~cab & (dc >= 1.6) & (dc < 3), 0.82)
    # labio de arriba con su canto claro, y comisura marcada: el pliegue donde se juntan los labios, hacia atrás
    C.trazo(Q([(1, 4.6), (6, 4.4), (11, 4.1), (16, 3.8)]), CRIS[1] if f > 0.9 else CRIS[3], solo=cab)
    C.trazo(Q([(-0.4, 5.6), (-2.4, 4.6), (-4.2, 4.8)]), CRIS[8], solo=cab | jaw)
    C.trazo(Q([(-0.4, 4.6), (-2.4, 3.6), (-4.2, 3.8)]), CRIS[2], solo=cab)
    C.pieza(C.elipse(X(-0.6), Y(5.9), 1.1, 1.1), plano_color(C, "#1a0636"))
    # orificio de la nariz: hoyo con su labio claro
    nx_, ny_ = X(17.2), Y(0.4)
    C.pieza(C.elipse(nx_, ny_, 1.3, 0.9), plano_color(C, CRIS[8])); C.px([(nx_ + d * 1.2, ny_ + 1)], CRIS[1])
    # ---- el ojo: cuenca en sombra, iris encendido con degradado, una sola pupila rasgada, brillo y párpados
    ex, ey = X(3.4), Y(-2)
    C.oscurece(C.elipse(ex, ey + 0.3, 5.4, 4.2) & cab, 0.62)
    C.oscurece(C.elipse(ex, ey + 0.3, 4.6, 3.5) & cab, 0.75)
    ojo_m = C.elipse(ex, ey + 0.4, 3.6, 2.7)
    di = np.hypot((C.xx - ex - d * 0.3) / 3.6, (C.yy - ey - 1.0) / 2.7)
    k = len(OJO_I)
    idx = np.clip(np.round(di * (k - 1) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.6), 0, k - 1).astype(int)
    C.pieza(ojo_m, np.array([rgb(c) for c in OJO_I])[idx].astype(np.uint8))
    pup = C.poly(curva([(ex + d * 0.3, ey - 2.6), (ex + d * 0.3 + 0.75, ey + 0.4), (ex + d * 0.3, ey + 3.2), (ex + d * 0.3 - 0.75, ey + 0.4)], 5)) & ojo_m
    C.pieza(pup, plano_color(C, "#24021e"))
    C.px([(ex - 2.0, ey - 0.9)], BRILLO); C.px([(ex - 2.6, ey + 0.1)], "#ffe0f8")
    # párpado de arriba: una ceja de arista con grosor, que echa sombra sobre el ojo
    ceja = C.poly(curva(Q([(-0.4, -2.6), (1.4, -5.0), (4.6, -5.6), (7.8, -4.0), (8.2, -2.4), (6.4, -3.0), (3.6, -3.4), (0.8, -2.0)]), 5))
    C.oscurece(ojo_m & ndimage.shift(ceja, (1.5, 0), order=0) & ~ceja, 0.7)
    Ic = np.clip(C.I_cil_h(Y(-4.2), 1.8, spec=0.4) * 0.8 + 0.15, 0, 1) * f
    C.pieza(ceja, C.color(Ic, CRIS, dither=0), perfil=CRIS[8])
    C.trazo(Q([(1.6, -4.8), (4.6, -5.3), (7.2, -3.9)]), CRIS[0] if f > 0.9 else CRIS[2], solo=ceja)
    # párpado de abajo: un canto claro y fino bajo el ojo
    C.trazo(Q([(1, 0.9), (3.4, 1.5), (6, 0.8)]), CRIS[2], solo=cab & ~ojo_m)
    # un destello duro en el cráneo, en la cara que mira a la luz
    if f > 0.85: destello(C, X(-3.5), Y(-5.2), 1, solo=cab)
    return cab | jaw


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
    cuerpo = C.poly([(25, 150), (23, 139), (31, 127), (42, 118), (55, 111), (72, 107), (88, 109), (102, 115), (114, 125), (122, 137), (124, 150), (100, 154), (72, 155), (46, 154)])
    # la roca-madre de abajo: más opaca y gastada, de contorno redondeado e irregular, hundida en el suelo
    madre = C.poly(curva([(26, 146), (36, 151), (52, 150), (70, 152), (88, 150), (106, 152), (122, 146), (126.5, 153), (124, 160.5),
                          (112, 164.5), (92, 165.6), (72, 165), (50, 166), (30, 164.4), (21, 160), (20.4, 152)], 6))
    cuerpo = cuerpo | madre
    gast = madre & (C.yy + 2.2 * np.sin(C.xx * 0.21 + 1.3) + 1.4 * np.sin(C.xx * 0.53) > 150)
    col, I = facetado(C, cuerpo, 20, 72, 136, 54, 34, random.Random(7), nucleo=(66, 133, 16), gastado=gast, trasluz=True)
    C.pieza(cuerpo, col, perfil=CRIS[9])
    # grietas de dentro: fracturas blancas que se ven a través del cristal, con su lado oscuro
    for pts in [[(44, 134), (50, 140), (49, 148)], [(88, 126), (94, 134), (100, 136)], [(66, 146), (72, 150)]]:
        C.trazo([(x + 1, y + 1) for x, y in pts], CRIS[7], solo=cuerpo); C.trazo(pts, CRIS[1], solo=cuerpo)
    # la roca-madre se oscurece y pierde el brillo donde se hunde en el suelo; su borde de arriba, gastado
    ond = 2.2 * np.sin(C.xx * 0.21 + 1.3) + 1.4 * np.sin(C.xx * 0.53)        # el límite, irregular
    t = np.clip((C.yy - 148 + ond) / 16, 0, 1) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.25
    for umbral, fct in ((0.1, 0.86), (0.45, 0.84), (0.8, 0.84)):
        C.oscurece(madre & (t > umbral), fct)
    C.tinte(madre & (C.yy + ond > 151), "#2a1a4e", 0.25)
    # hoyos y desconchones en la roca-madre: hueco en sombra con el labio claro abajo a la derecha
    for x, y in [(34, 156), (49, 160), (63, 157), (83, 159), (98, 156), (112, 158), (41, 152), (92, 162)]:
        C.pieza(C.elipse(x, y, 1.6, 1.1) & madre, plano_color(C, CRIS[8])); C.px([(x + 1, y + 1)], CRIS[5])
    # destellos duros en las caras que miran a la luz
    for x, y, k in [(50, 124, 2), (40, 134, 1), (64, 118, 1)]:
        destello(C, x, y, k, solo=cuerpo)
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
