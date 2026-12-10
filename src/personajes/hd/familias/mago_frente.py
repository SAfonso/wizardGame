# El mago de frente, de cuerpo entero y de pie (112x160): para la historia y el menú, encima del cielo de noche.
# Parte del diseño de assets/sprites/mago_frontal/ y comparte colores con el mago de espaldas (mago() en villanos_hd.py):
# sombrero y túnica grises, capa oscura, pelo y barba blancos, cinturón de cuerda y bastón con la piedra azul.
import math, random
import numpy as np
from scipy import ndimage
from hd import tonos
from hd2 import Comp, union_I, mechon, dedos
from villanos_hd import curva, GRIS, CAPA, PELO, PIELM, MAD_M

CUERDA = tonos(["#f0e4c4", "#dcc8a2", "#b89f78", "#927a58", "#6e5a40", "#4a3a28"], 8)
ZAPATO = tonos(["#9a6a50", "#6a4030", "#4f2e22", "#3a2018", "#2a1610"], 7)
FORRO = tonos(["#7a6e92", "#5a4e72", "#423a58", "#2c263e", "#1c1828"], 8)       # forro de la capa, algo más violeta
LATON = tonos(["#fff0c0", "#e0bc68", "#b08436", "#7a5418", "#46300c"], 7)       # hebilla del sombrero
GEMA = tonos(["#e8f8ff", "#9bdcff", "#3a8ad0", "#1e4f8c"], 6)
BARBA = tonos(["#ffffff", "#f6f2e8", "#e4dccc", "#c8bea8", "#a49a86", "#7a7062", "#544c44"], 10)   # barba y pelo blancos
CINTA = tonos(["#6c6c7c", "#42424f", "#22222c", "#121218"], 8)
OJO_B = tonos(["#f0e8e4", "#d0c2bc", "#9a8a88", "#6a5a5a"], 5)
IRIS = tonos(["#a8dcf8", "#4a8ac0", "#2a5288", "#142a50"], 5)


def mecha(C, pts, r0, r1, ramp, perfil, solo=None, f=1.0):
    """Mecha de pelo ondulada: tubo que sigue una curva y se afila; luz arriba a la izquierda y una hebra clara dentro."""
    camino = curva(pts, 6, cerrada=False); n = len(camino) - 1
    m = np.zeros((C.h, C.w), bool)
    for i, (a, b) in enumerate(zip(camino, camino[1:])):
        m |= C.capsula(a, b, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    if solo is not None: m &= solo
    if not m.any(): return m
    I = C.I_borde(m, R=r0 + 0.5, spec=0.25) * 0.6 + 0.4
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.2), perfil=perfil)
    C.trazo([(x - 0.6, y) for x, y in camino[1:int(n * 0.6)]], ramp[1] if f > 0.9 else ramp[3], solo=m)
    return m


def mechon_g(C, pts, w0, w1, ramp, perfil, f=1.0, rnd=None, hebras=((-0.3, 0.45, 0.9),), luz=True):
    """Un mechón agrupado (barba, melena, bigote): una sola masa que se afila siguiendo una curva, con su luz arriba a la
    izquierda, el lado derecho y la punta en sombra, un par de surcos entre las hebras y un reflejo en la raíz."""
    camino = curva(pts, 8, cerrada=False); n = len(camino) - 1
    m = np.zeros((C.h, C.w), bool)
    for i, (a, b) in enumerate(zip(camino, camino[1:])):
        m |= C.capsula(a, b, w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n)
    if not m.any(): return m
    P = np.array(camino)
    ys, xs = np.nonzero(m)
    d = (xs[:, None] + 0.5 - P[None, :, 0]) ** 2 + (ys[:, None] + 0.5 - P[None, :, 1]) ** 2
    tt = np.zeros((C.h, C.w)); tt[ys, xs] = np.argmin(d, 1) / n                 # 0 en la raíz, 1 en la punta
    I = C.I_borde(m, R=w0 * 0.9 + 0.6, spec=0.22) * 0.95 + 0.08
    I = I * (1.06 - 0.3 * tt)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.1), perfil=perfil)
    def lado(o, t0, t1):                                                          # una línea paralela al eje, desplazada o·ancho
        out = []
        for i in range(int(t0 * n), max(int(t0 * n) + 2, int(t1 * n))):
            i = min(i, n - 1); (ax, ay), (bx, by) = camino[i], camino[i + 1]
            L = math.hypot(bx - ax, by - ay) + 1e-9; nx, ny = -(by - ay) / L, (bx - ax) / L
            if nx + ny > 0: nx, ny = -nx, -ny                                     # o > 0: hacia la luz (arriba a la izquierda)
            r = w0 + (w1 - w0) * i / n
            out.append((ax + nx * o * r, ay + ny * o * r))
        return out
    for o, t0, t1 in hebras:                                                      # surcos entre las hebras
        C.trazo(lado(o, t0, t1), ramp[5] if f > 0.8 else ramp[6], solo=m)
    if luz:
        C.trazo(lado(0.45, 0.08, 0.38), ramp[0], solo=ndimage.binary_erosion(m))   # reflejo en la cara de la luz
    return m


def pliegues(C, m, ramp, folds, base=None, spec=0.08, dither=0.25):
    """Tela que cuelga: cada pliegue es una loma que se abre hacia abajo (de x arriba a x abajo, cada vez más ancha);
    la luz de la izquierda da en su ladera izquierda y la derecha queda en sombra."""
    hgt = np.zeros((C.h, C.w))
    for xt, yt, xb, yb, w0, w1, A in folds:
        t = np.clip((C.yy - yt) / (yb - yt), 0, 1)
        xf = xt + (xb - xt) * t + 0.8 * np.sin(t * math.pi)
        w = w0 + (w1 - w0) * t
        nace = np.clip((C.yy - yt) / 7, 0, 1)
        hgt += A * nace * np.exp(-((C.xx - xf) / w) ** 2)
    hgt = ndimage.gaussian_filter(hgt, 0.6)
    gy, gx = np.gradient(hgt)
    I = C._I(-gx, -gy * 0.4 - 0.1, np.ones_like(gx), spec=spec)
    if base is not None: I = I * 0.65 + base * 0.4
    return C.color(np.clip(I, 0, 1), ramp, dither=dither), hgt


def mago_frente():
    C = Comp(112, 160); rnd = random.Random(31)
    cx = 52                                                      # eje del cuerpo; el bastón va a la derecha

    # ---- zapatos de cuero: asoman bajo el dobladillo con la puntera hacia fuera y algo levantada, suela con grosor
    for d in (-1, 1):
        x = cx + d * 8
        suela = C.poly(curva([(x - d * 5, 156), (x + d * 6, 156), (x + d * 10, 155.4), (x + d * 10.5, 157.6), (x + d * 4, 158.6), (x - d * 5, 158.6)], 6))
        C.pieza(suela, C.color(C.I_borde(suela) * 0.5, ZAPATO), perfil=ZAPATO[6])
        pie = C.poly(curva([(x - d * 5, 157), (x - d * 5.5, 150), (x, 147.5), (x + d * 5, 149.5), (x + d * 9, 152.5), (x + d * 11.5, 153), (x + d * 10.5, 156.2), (x + d * 4, 157)], 6))
        C.pieza(pie, C.color(C.I_esfera(x + d * 1.5 - 2, 150.5, 10, 7, spec=0.45), ZAPATO), perfil=ZAPATO[6])
        C.trazo([(x - 2, 151.5), (x + d * 3, 151.6), (x + d * 7, 153)], ZAPATO[0], solo=pie)      # brillo del cuero
        C.trazo([(x - d * 4, 156.4), (x + d * 9, 156.4)], ZAPATO[5], solo=pie)                  # pliegue sobre la suela
        for k in range(3): C.px([(x + d * (2 + k * 2.6), 155.2)], ZAPATO[2])                    # costura de la pala

    # ---- túnica gris: cae hasta el suelo y se abre abajo; pliegues que nacen en el cinturón y se ensanchan hacia el bajo,
    # cada uno con su ladera al sol y su ladera en sombra; el bajo ondula con los pliegues y se monta sobre los zapatos
    folds = [(cx - 12, 102, cx - 21, 151, 1.8, 3.6, 4.2), (cx - 6, 104, cx - 11, 151, 1.6, 3.0, 3.4), (cx - 1, 103, cx - 1, 151, 1.7, 3.4, 4.0),
             (cx + 5, 105, cx + 9, 151, 1.5, 2.8, 3.0), (cx + 11, 102, cx + 19, 151, 1.9, 3.8, 4.4), (cx - 16, 120, cx - 25, 151, 1.6, 2.6, 2.6),
             (cx + 15, 122, cx + 24, 151, 1.4, 2.4, 2.4), (cx - 9, 126, cx - 16, 151, 1.2, 2.0, 1.8), (cx + 3, 128, cx + 4, 151, 1.1, 1.8, 1.6)]
    bajo = []                                                    # el bajo: baja en cada loma y sube en cada valle
    for x in np.arange(cx - 27, cx + 27.1, 1.5):
        h = sum(A * math.exp(-((x - xb) / w1) ** 2) for xt, yt, xb, yb, w0, w1, A in folds)
        bajo.append((x, 148.4 + min(h, 4.4) * 0.95))
    tun = C.poly([(cx - 9, 64), (cx - 17, 69), (cx - 19, 84), (cx - 18, 102), (cx - 21, 122), (cx - 25, 140), (cx - 27, 149)] + bajo
                 + [(cx + 27, 149), (cx + 24, 140), (cx + 21, 122), (cx + 18, 102), (cx + 19, 84), (cx + 17, 69), (cx + 9, 64)])
    tun = ndimage.binary_opening(tun, iterations=1) | (tun & (C.yy < 140))
    base = C.I_borde(tun) * 0.55 + C.I_cil_v(cx - 3, 26, spec=0.08) * 0.5
    col, hgt = pliegues(C, tun, GRIS, [f[:6] + (f[6] * 1.35,) for f in folds], base=base)
    C.pieza(tun, col, perfil=GRIS[9])
    fondo = tun & ~ndimage.binary_erosion(tun, iterations=2) & (C.yy > 146)
    C.oscurece(fondo & (hgt < 1.6), 0.8)                                                     # el canto del bajo, en los valles, enseña el revés
    # ---- cinturón de cuerda trenzada: hebras que se cruzan, nudo a un lado y dos cabos con borla deshilachada
    cy_b = lambda x: 104 + 0.006 * (x - cx) ** 2
    for x in np.arange(cx - 20, cx + 20.5, 2.0):
        y = cy_b(x)
        h = C.elipse(x, y, 1.9, 1.5, rot=-0.7)
        C.pieza(h, C.color(C.I_esfera(x - 0.5, y - 0.6, 1.9, 1.5, spec=0.25), CUERDA, dither=0), perfil=CUERDA[6])
    nudo = C.elipse(cx - 7, 105, 3.2, 2.8)
    C.pieza(nudo, C.color(C.I_esfera(cx - 8, 104, 3.2, 2.8, spec=0.3), CUERDA, dither=0), perfil=CUERDA[6])
    C.trazo([(cx - 9, 104), (cx - 6, 106.5)], CUERDA[5], solo=nudo)
    for k, (a, b) in enumerate([((cx - 8, 107), (cx - 11, 122)), ((cx - 6, 107), (cx - 5, 119))]):
        tramo = C.capsula(a, b, 1.4, 1.2)
        C.pieza(tramo, C.color(C.I_cil(a, b, 1.4, spec=0.25), CUERDA, dither=0), perfil=CUERDA[6])
        for t in (0.3, 0.6): C.px([(a[0] + (b[0] - a[0]) * t + 0.6, a[1] + (b[1] - a[1]) * t)], CUERDA[4])   # vueltas del cabo
        bx, by = b
        bor = C.poly(curva([(bx - 2, by - 1), (bx + 2, by - 1), (bx + 2.6, by + 4), (bx - 2.6, by + 4)], 4))
        C.pieza(bor, C.color(C.I_borde(bor, spec=0.2), CUERDA, dither=0), perfil=CUERDA[6])
        for dx in (-2, -1, 0, 1, 2): C.px([(bx + dx, by + 4.6 + (dx % 2))], CUERDA[3 if dx % 2 else 2])   # flecos
        C.trazo([(bx - 2, by), (bx + 2, by)], CUERDA[5], solo=bor)                         # atadura de la borla

    # ---- capa oscura: dos paños que caen de los hombros hasta el suelo, el borde vuelto enseña el forro
    for d in (-1, 1):
        pts = [(cx + d * 12, 66), (cx + d * 21, 70), (cx + d * 25, 90), (cx + d * 29, 118), (cx + d * 33, 140), (cx + d * 36, 155),
               (cx + d * 29, 157), (cx + d * 22, 156), (cx + d * 20, 132), (cx + d * 17, 108), (cx + d * 16, 86)]
        panel = C.poly(curva(pts, 8))
        fc = [(cx + d * 22, 78, cx + d * 29, 157, 1.6, 3.2, 3.0), (cx + d * 25, 96, cx + d * 33.5, 157, 1.4, 2.6, 2.4), (cx + d * 20, 110, cx + d * 24, 156, 1.2, 2.2, 2.0)]
        col, _ = pliegues(C, panel, CAPA, fc, base=C.I_borde(panel), dither=0.3)
        C.pieza(panel, col, perfil=CAPA[9])
        # el forro asoma en el borde de dentro, como una franja que sigue la caída
        borde_in = panel & (np.abs(C.xx - (cx + d * (16 + (C.yy - 86) * 0.09))) < 2.2) & (C.yy > 84)
        C.pieza(borde_in, C.color(C.I_cil_v(cx + d * 18, 3, spec=0.1) * 0.85, FORRO, dither=0.2), perfil=FORRO[7])
        for y in range(90, 154, 4):                                                       # puntadas del borde
            C.px([(cx + d * (19 + (y - 86) * 0.09), y)], CAPA[2])

    # ---- brazo izquierdo (a la izquierda del dibujo): cuelga junto al cuerpo, manga de campana con su puño vuelto
    man_i = C.poly(curva([(cx - 16, 70), (cx - 23, 76), (cx - 27, 94), (cx - 32, 109), (cx - 33, 114), (cx - 25, 115.5), (cx - 18, 114), (cx - 17, 106), (cx - 16, 88)], 8))
    fm = [(cx - 21, 78, cx - 28, 114, 1.4, 2.4, 2.6), (cx - 18, 90, cx - 21, 114, 1.2, 2.0, 1.8)]
    col, _ = pliegues(C, man_i, GRIS, fm, base=C.I_borde(man_i))
    C.pieza(man_i, col, perfil=GRIS[9])
    boca_i = C.elipse(cx - 25.5, 116.2, 5.6, 2.2, rot=-0.04)                               # la abertura de la manga, en sombra
    C.pieza(boca_i, C.color(C.I_esfera(cx - 25, 116, 4.6, 1.8) * 0.25, GRIS, dither=0))
    # la mano sale de dentro de la manga: muñeca, dorso, dedos juntos y algo doblados, pulgar delante
    mun = C.capsula((cx - 25, 114.5), (cx - 25.4, 119.5), 2.6)
    C.pieza(mun, C.color(C.I_cil((cx - 25, 114.5), (cx - 25.4, 119.5), 2.6, spec=0.15), PIELM), perfil=PIELM[7])
    # dorso y dedos en una sola masa (los dedos juntos y algo doblados hacia dentro), separados por surcos; pulgar delante
    mano_m, mano_I = union_I(C, [(cx - 25.6, 121, 4.4, 3.6), (cx - 25.4, 125.2, 4, 3.6), (cx - 25, 127.4, 3.2, 2)], spec=0.15, mezcla=0.5)
    C.pieza(mano_m, C.color(mano_I, PIELM, dither=0.1), perfil=PIELM[7])
    for x0 in (cx - 27.4, cx - 25.4, cx - 23.4):                                              # surcos entre los dedos
        C.trazo([(x0, 123.6), (x0 + 0.3, 126.4), (x0 + 0.6, 128.2)], PIELM[5], solo=mano_m)
    for x0 in (cx - 28.6, cx - 26.6, cx - 24.6, cx - 22.6):
        C.px([(x0, 123.2)], PIELM[1]); C.px([(x0 + 0.2, 125.6)], PIELM[2])                     # nudillos y la luz de cada dedo
    for x0 in (cx - 27.8, cx - 25.8, cx - 23.8): C.px([(x0, 127.6)], "#f6dcc4")              # uñas
    C.pieza(C.capsula((cx - 21.8, 120), (cx - 20.6, 124.6), 1.5), C.color(C.I_cil((cx - 21.8, 120), (cx - 20.6, 124.6), 1.5, spec=0.2), PIELM), perfil=PIELM[7])   # pulgar
    C.px([(cx - 20.6, 124.6)], "#f6dcc4")
    C.trazo([(cx - 28, 119.5), (cx - 25, 119)], PIELM[1], solo=mano_m)                        # luz en el dorso
    # puño vuelto de la manga: un rollo de tela con su canto al sol, un pliegue y el perfil oscuro sobre la muñeca
    puno_pts = curva([(cx - 33, 112.6), (cx - 29, 111.6), (cx - 24, 111.8), (cx - 19.2, 112.8), (cx - 18.6, 115), (cx - 21, 116.8), (cx - 25.5, 117.6), (cx - 30, 117), (cx - 33.2, 115.4)], 6)
    puno = C.poly(puno_pts)
    Ip = C.I_cil_h(114.4, 3.4, spec=0.15) * 0.7 + C.I_borde(puno) * 0.3
    C.pieza(puno, C.color(np.clip(Ip, 0, 1), GRIS, dither=0.2), perfil=GRIS[9])
    C.trazo(curva([(cx - 31.6, 113.2), (cx - 28, 112.5), (cx - 25, 112.6)], 4, cerrada=False), GRIS[1], solo=puno)
    C.trazo([(cx - 27, 113.4), (cx - 26, 116.4)], GRIS[7], solo=puno); C.trazo([(cx - 28, 113.4), (cx - 27, 116.2)], GRIS[2], solo=puno)   # pliegue del puño
    C.trazo([(cx - 21, 113.2), (cx - 20.4, 116)], GRIS[7], solo=puno)

    # ---- brazo derecho: el antebrazo sale hacia el bastón y la mano lo agarra
    man_d = C.poly(curva([(cx + 15, 70), (cx + 22, 74), (cx + 30, 88), (cx + 38, 94), (cx + 41, 100), (cx + 37, 105), (cx + 28, 102), (cx + 18, 94), (cx + 16, 84)], 8))
    fd = [(cx + 20, 74, cx + 30, 100, 1.4, 2.2, 2.4), (cx + 24, 84, cx + 36, 103, 1.2, 2.0, 2.0)]
    col, _ = pliegues(C, man_d, GRIS, fd, base=C.I_borde(man_d))
    C.pieza(man_d, col, perfil=GRIS[9])
    for pts in [[(cx + 22, 82), (cx + 28, 92)], [(cx + 27, 96), (cx + 34, 100)]]:            # arrugas del codo
        C.trazo(pts, GRIS[7], solo=man_d); C.trazo([(x - 1, y - 1) for x, y in pts], GRIS[2], solo=man_d)
    boca_d = C.elipse(cx + 39.5, 101.5, 2, 4.4, rot=-0.5)
    C.pieza(boca_d, C.color(C.I_esfera(cx + 39, 101, 2, 4.4) * 0.3, GRIS, dither=0), perfil=GRIS[9])
    sx = cx + 46                                                                              # el bastón
    C.pieza(C.elipse(sx - 1.6, 101, 4.4, 5.6), C.color(C.I_esfera(sx - 2.4, 100, 4.4, 5.6, spec=0.12), PIELM), perfil=PIELM[7])   # palma, por detrás del palo
    palo = C.capsula((sx, 159), (sx, 26), 2.8)
    C.pieza(palo, C.color(C.I_cil((sx, 159), (sx, 26), 2.8, spec=0.3), MAD_M), perfil=MAD_M[7])
    for y in range(30, 158, 4): C.px([(sx - 1 + (y // 4) % 2, y), (sx - 1 + (y // 4) % 2, y + 1)], MAD_M[5])   # veta
    for y in (62, 132):                                                                        # nudos de la madera
        C.pieza(C.elipse(sx, y, 3.6, 1.8), C.color(C.I_esfera(sx - 0.6, y - 0.6, 3.6, 1.8, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
    C.px([(sx + 1, 116), (sx + 1, 117)], MAD_M[6]); C.px([(sx + 1, 118)], MAD_M[3])         # un nudo pequeño
    # el puño cerrado sobre el palo: el dorso sale de la manga y cada dedo se dobla por delante del palo en dos falanges,
    # con su nudillo redondo (luz arriba a la izquierda) y la yema metida hacia la palma; largos distintos (el corazón es
    # el más largo y el meñique el más corto) y el pulgar cruza por delante, en diagonal, sobre el índice
    dorso_m, dorso_I = union_I(C, [(sx - 5.2, 101.6, 3.6, 5.6), (sx - 3.6, 103, 3, 4.6)], spec=0.15, mezcla=0.5)
    C.pieza(dorso_m, C.color(np.clip(dorso_I * 0.8 + 0.12, 0, 1), PIELM, dither=0.1), perfil=PIELM[7])
    largos = (0.4, 1.1, 0.6, -0.5)                                                             # índice, corazón, anular, meñique
    for k in (3, 2, 1, 0):                                                                     # de abajo arriba: cada dedo tapa al de debajo
        y = 97.8 + k * 3.1
        L = largos[k]
        r = 1.9 - k * 0.1
        dm, dI = union_I(C, [(sx - 2.6, y, r + 0.5, r + 0.1), (sx + 0.6, y + 0.3, r + 0.2, r - 0.1), (sx + 2.6 + L, y + 0.9, r - 0.2, r - 0.25)], spec=0.2, mezcla=0.45)
        C.pieza(dm, C.color(np.clip(dI * 0.75 + 0.22, 0, 1), PIELM, dither=0), perfil=PIELM[7])
        C.px([(sx - 3.4, y - 0.8)], PIELM[0])                                                  # brillo del nudillo
        C.px([(sx + 0.2, y - 0.4)], PIELM[1])                                                  # brillo de la segunda falange
        C.px([(sx + 1.8, y + 0.6)], PIELM[5])                                                  # pliegue de la articulación
    pul = [(sx - 6.4, 96.6), (sx - 3.2, 96.8), (sx - 0.4, 98.6), (sx + 1.4, 100.4)]
    pm = np.zeros((C.h, C.w), bool)
    for i, (a, b) in enumerate(zip(pul, pul[1:])): pm |= C.capsula(a, b, 2.0 - i * 0.25, 1.75 - i * 0.25)
    C.oscurece(ndimage.binary_dilation(pm) & ~pm & (C.yy > 98), 0.78)                         # su sombra sobre el índice
    C.pieza(pm, C.color(np.clip(C.I_borde(pm, spec=0.3) * 0.6 + C.I_esfera(sx - 3.6, 96.2, 4, 2.4, spec=0.2) * 0.45, 0, 1), PIELM, dither=0.05), perfil=PIELM[7])
    C.px([(sx - 4.2, 95.8), (sx - 3.2, 95.8)], PIELM[0])
    C.px([(sx + 1.2, 99.6)], "#f6dcc4")                                                        # uña del pulgar
    # pomo: el mismo nudo macizo de madera retorcida del mago de espaldas, visto por delante (su silueta, al revés),
    # con la piedra azul engastada en un hueco con labio
    nudo_p = C.poly(curva([(sx + 7.6, 28.4), (sx + 3, 30.4), (sx - 2.6, 30.2), (sx - 6.6, 28.6), (sx - 8.2, 23.4), (sx - 7.8, 18.6),
                           (sx - 5.6, 13.2), (sx - 3.6, 9.4), (sx + 0.6, 6.8), (sx + 4.4, 7.6), (sx + 7.8, 10.8), (sx + 6.6, 14.6),
                           (sx + 5.4, 19.4), (sx + 7.2, 23.6)], 6))
    In = C.I_borde(nudo_p, spec=0.3) * 0.55 + C.I_esfera(sx - 1.5, 17, 9, 12, spec=0.25) * 0.5
    C.pieza(nudo_p, C.color(np.clip(In, 0, 1), MAD_M, dither=0.25), perfil=MAD_M[7])
    for pts, c in [([(sx - 6, 26.5), (sx - 4.6, 21), (sx - 4.8, 15.6), (sx - 2.6, 10.6)], 6), ([(sx + 5.4, 27.4), (sx + 3.4, 23.6), (sx + 3.6, 19.8)], 6),
                   ([(sx + 1.6, 9), (sx + 5, 11.6)], 6), ([(sx - 6.8, 24), (sx - 6.2, 19.6)], 2), ([(sx - 1.8, 8.6), (sx - 4.4, 12.6)], 1)]:
        C.trazo(curva(pts, 3, cerrada=False), MAD_M[c], solo=ndimage.binary_erosion(nudo_p))   # veta retorcida y aristas al sol
    for x, y in ((sx + 4.6, 25.6), (sx - 5.2, 13.4)):                                          # nudillos de la madera: hoyo con labio claro
        C.px([(x, y)], MAD_M[7]); C.px([(x - 1, y - 1)], MAD_M[1]); C.px([(x + 1, y)], MAD_M[5])
    hueco = C.elipse(sx - 0.2, 17.4, 4.2, 4.6)                                                 # engaste: labio de madera y hueco en sombra
    C.oscurece(hueco & nudo_p & ~C.elipse(sx - 0.2, 17.4, 3.4, 3.8), 0.7)
    C.trazo(curva([(sx + 3.6, 16), (sx + 3.4, 20), (sx + 1, 22.2), (sx - 2.4, 21.6)], 3, cerrada=False), MAD_M[0], solo=nudo_p)   # el labio de abajo, al sol
    gema = C.elipse(sx - 0.2, 17.2, 3, 3.4)
    C.pieza(gema, C.color(C.I_esfera(sx - 1.2, 16.2, 3, 3.4, spec=0.8), GEMA, dither=0), perfil="#14284a")
    C.px([(sx - 1.4, 15.4), (sx - 0.6, 14.8)], "#ffffff"); C.px([(sx + 1.2, 19.4)], GEMA[1])
    for y, w in ((31.2, 3.4), (33.6, 3.2)):                                                     # el cuello del pomo se funde con el palo
        C.pieza(C.elipse(sx, y, w, 1.5), C.color(C.I_esfera(sx - 0.6, y - 0.5, w, 1.5, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])

    # ---- la capa sobre los hombros: el borde de la esclavina tapa el nacimiento de las mangas
    for d in (-1, 1):
        hom = C.poly(curva([(cx + d * 9, 64), (cx + d * 18, 66), (cx + d * 25, 72), (cx + d * 26, 80), (cx + d * 21, 82), (cx + d * 15, 78), (cx + d * 10, 72)], 8))
        C.pieza(hom, C.color(np.clip(C.I_borde(hom, spec=0.12) * 0.5 + C.I_esfera(cx + d * 16, 66, 14, 12, spec=0.1) * 0.55, 0, 1), CAPA), perfil=CAPA[9])
        C.trazo([(cx + d * 15, 78.5), (cx + d * 21, 81.4), (cx + d * 25, 79.6)], CAPA[2], solo=hom)   # canto del borde
    # cordón que cierra la capa: cuerda con un broche de latón a cada lado
    for x in np.arange(cx - 14, cx + 14.5, 1):
        y = 70 + 0.012 * (x - cx) ** 2
        C.px([(x, y)], CUERDA[1] if int(x) % 2 else CUERDA[3]); C.px([(x, y + 1)], CUERDA[5])
    for d in (-1, 1):
        C.pieza(C.elipse(cx + d * 14, 72, 2.2, 2.2), C.color(C.I_esfera(cx + d * 14 - 0.6, 71.4, 2.2, 2.2, spec=0.7), LATON, dither=0), perfil=LATON[6])

    # ---- cara: frente, pómulos, mejillas y mentón en una sola masa; sin perfil propio, el pelo la tapa por los lados
    fy = 61                                                                                    # altura de los ojos
    cara_m, cara_I = union_I(C, [(cx, fy - 3, 11.5, 8), (cx - 7, fy + 3.4, 5.2, 4.4), (cx + 7, fy + 3.4, 5.2, 4.4), (cx, fy + 6.5, 8.5, 5)], spec=0.1)
    C.pieza(cara_m, C.color(cara_I, PIELM, dither=0.25))
    for d in (-1, 1): C.tinte(C.elipse(cx + d * 7, fy + 3.6, 3, 2) & cara_m, "#d8786a", 0.3)   # mejillas coloradas
    # ojos: cuenca honda, globo, iris azul con degradado, pupila, párpado de arriba con grosor y bolsa debajo
    globos = []
    for d in (-1, 1):
        ex, ey = cx + d * 4.8, fy
        C.oscurece(C.elipse(ex, ey - 0.6, 3.8, 3) & cara_m, 0.72)                                  # cuenca
        C.oscurece(C.elipse(ex + 0.6, ey - 1.2, 3, 1.8) & cara_m, 0.88)
        globo = C.elipse(ex, ey + 0.2, 2.4, 1.5)
        C.pieza(globo, C.color(C.I_esfera(ex - 0.8, ey - 0.4, 2.4, 1.5, spec=0.3), OJO_B, dither=0))
        iris = C.elipse(ex + d * 0.3, ey + 0.3, 1.3, 1.5) & globo
        C.pieza(iris, C.color(C.I_esfera(ex + d * 0.3 - 0.5, ey - 0.2, 1.3, 1.5, spec=0.2), IRIS, dither=0))
        C.px([(ex + d * 0.3, ey + 0.6)], "#0c0a12")                                                # pupila
        globos.append((ex + d * 0.3 - 0.9, ey - 0.2))
        par = C.elipse(ex, ey - 0.2, 2.9, 2.0) & ~C.elipse(ex + 0.1, ey + 0.8, 2.6, 1.7) & (C.yy < ey + 0.4)   # párpado de arriba
        C.pieza(par, C.color(C.I_esfera(ex - 0.8, ey - 1.6, 3, 1.8, spec=0.2) * 0.9, PIELM, dither=0))
        C.trazo([(ex - 2.4, ey - 0.4), (ex - 1, ey - 1), (ex + 1, ey - 1), (ex + 2.4, ey - 0.4)], PIELM[7], solo=globo | par)   # pestañas
        C.trazo([(ex - 1.8, ey + 2), (ex, ey + 2.3), (ex + 1.8, ey + 2)], PIELM[1], solo=cara_m)    # párpado de abajo, al sol
        C.trazo([(ex - 1.6, ey + 3.1), (ex + 1.6, ey + 3.1)], PIELM[5], solo=cara_m)               # bolsa
        C.px([(ex + d * 3.4, ey + 0.8), (ex + d * 3.9, ey + 1.9)], PIELM[5])                       # patas de gallo

    # ---- pelo blanco: cae en mechones agrupados y ondulados por los lados de la cara desde debajo del ala, tapando las sienes
    # la melena se abre hacia los hombros: cada mechón nace pegado a la sien y se curva hacia fuera sobre la capa, con
    # puntas a alturas distintas; detrás, una masa en sombra hecha de los mismos mechones engordados (sin cantos rectos)
    melena = {  # (x raíz, abertura hacia fuera, y de la punta, ancho): de fuera adentro, los de dentro tapan
        -1: [(16.5, 10.5, 84, 3.0), (14.8, 7.5, 91, 3.2), (13.0, 5.0, 79, 2.8), (11.4, 2.6, 73, 2.2)],
        1: [(16.5, 9.5, 88, 3.0), (14.8, 7.0, 80, 3.2), (13.0, 4.6, 86, 2.8), (11.4, 2.2, 75, 2.2)]}
    rutas_m = {}
    for d in (-1, 1):
        lista = []
        for k, (xo, ab, yf, w) in enumerate(melena[d]):
            yf += rnd.uniform(-1, 1)
            lista.append(([(cx + d * xo, 51.5), (cx + d * (xo + 1.6), 59), (cx + d * (xo + 1.2 + ab * 0.25), 66),
                           (cx + d * (xo + ab * 0.7), 73 + k * 0.6), (cx + d * (xo + ab), yf)], w))
        rutas_m[d] = lista
        sombra = np.zeros((C.h, C.w), bool)
        for pts, w in lista:
            cam = curva(pts, 8, cerrada=False); n = len(cam) - 1
            for i, (a, b) in enumerate(zip(cam, cam[1:])):
                sombra |= C.capsula(a, b, w + 1.2 - (w + 0.4) * i / n, w + 1.2 - (w + 0.4) * (i + 1) / n)
        C.oscurece(ndimage.binary_dilation(sombra) & ~sombra & (C.yy > 64), 0.7)              # sombra de contacto sobre la capa
        C.pieza(sombra, C.color(np.clip(C.I_borde(sombra) * 0.3 + 0.05, 0, 1), BARBA, dither=0), perfil=BARBA[8])
        for k, (pts, w) in enumerate(lista):
            mechon_g(C, pts, w, 1.1, BARBA, BARBA[7], f=(0.9 if d < 0 else 0.76) - k * 0.03)

    # ---- barba larga hasta el cinturón: una masa en sombra y, encima, mechones agrupados y ondulados que van a la punta
    bar = C.poly(curva([(cx - 11, 66), (cx - 13, 74), (cx - 13, 84), (cx - 10, 96), (cx - 5, 104), (cx, 110), (cx + 4, 104), (cx + 9, 96),
                        (cx + 12, 84), (cx + 12, 74), (cx + 10, 66), (cx + 5, 67), (cx, 68), (cx - 5, 67)], 8))
    C.pieza(bar, C.color(np.clip(C.I_borde(bar) * 0.35 + 0.05, 0, 1), BARBA, dither=0), perfil=BARBA[7])
    grupos = [  # (puntos, ancho raíz, ancho punta, luz): de los lados al centro y de atrás adelante
        ([(cx - 10.4, 67), (cx - 12.4, 74), (cx - 10.6, 80), (cx - 11, 87), (cx - 7.4, 95)], 3.3, 0.9, 0.92),
        ([(cx + 10.2, 67), (cx + 12, 74), (cx + 10, 80), (cx + 10.4, 86), (cx + 7, 93)], 3.3, 0.9, 0.74),
        ([(cx - 6, 67), (cx - 8.4, 76), (cx - 5.6, 85), (cx - 6.6, 94), (cx - 3, 103)], 3.6, 0.9, 0.98),
        ([(cx + 6, 67), (cx + 7.8, 76), (cx + 5, 84), (cx + 5.8, 92), (cx + 2.8, 100)], 3.4, 0.9, 0.82),
        ([(cx - 0.4, 69), (cx + 2.2, 78), (cx - 0.8, 88), (cx + 1.4, 98), (cx + 0.2, 110)], 3.8, 0.9, 0.94),
    ]
    for pts, w0, w1, f in grupos:
        mechon_g(C, pts, w0, w1, BARBA, BARBA[7], f=f)
    for x, y, a in [(cx - 1.4, 107, 0.2), (cx + 2.4, 104, -0.35), (cx - 4.4, 101, 0.45)]:     # la punta se deshace en hebras
        mechon(C, x, y, math.pi / 2 + a, 3.4, 0.9, BARBA, BARBA[7])
    C.oscurece(C.elipse(cx, fy + 13, 9, 4) & bar, 0.86)                                       # el bigote da sombra a la barba
    # bigote: dos mechones gruesos que nacen bajo la nariz, tapan la boca y caen por los lados hasta la barba
    for d in (1, -1):
        pts = [(cx + d * 0.6, fy + 5.6), (cx + d * 4.6, fy + 6.6), (cx + d * 8.6, fy + 9.2), (cx + d * 10.6, fy + 13), (cx + d * 10.4, fy + 16.4)]
        mechon_g(C, pts, 3.0, 0.8, BARBA, BARBA[8], f=1.0 if d < 0 else 0.86)
    C.trazo([(cx, fy + 6), (cx, fy + 8)], BARBA[6])                                           # la raya entre los dos mechones

    # nariz: puente que se ensancha, punta redonda con su brillo, aletas; la cara derecha en sombra y su sombra en el bigote
    nar_m, nar_I = union_I(C, [(cx, fy - 1.4, 1.5, 2.6), (cx + 0.2, fy + 1.6, 1.9, 2.4), (cx + 0.3, fy + 4.2, 2.6, 2.2),
                               (cx - 2.2, fy + 5, 1.6, 1.3), (cx + 2.8, fy + 5, 1.6, 1.3)], spec=0.3, mezcla=0.55)
    C.pieza(nar_m, C.color(nar_I, PIELM, dither=0.1))
    C.oscurece(nar_m & (C.xx > cx + 1.4), 0.86)
    C.oscurece(nar_m & (C.yy > fy + 5.4), 0.8)
    C.px([(cx - 0.6, fy + 3.2), (cx - 1, fy + 0.5)], PIELM[0])                                   # brillo en la punta y en el puente
    C.px([(cx - 2, fy + 6), (cx + 2.6, fy + 6)], PIELM[7])                                       # fosas
    C.px([(cx + 3.8, fy + 3.5), (cx + 3.8, fy + 4.5)], PIELM[5])                                 # surco de la aleta
    # cejas blancas y pobladas: mechones que nacen junto al ceño y caen hacia fuera sobre las cuencas
    for d in (-1, 1):
        for k in range(4):                                                                       # de dentro afuera: cada uno tapa al anterior
            x0 = cx + d * (2.2 + k * 1.5)
            mecha(C, [(x0, fy - 3.8 - k * 0.3), (x0 + d * 2.2, fy - 5 - k * 0.2), (x0 + d * (4 + k * 0.4), fy - 3.6 + k * 0.5), (x0 + d * (4.8 + k * 0.5), fy - 1.8 + k * 0.6)],
                  1.6 - k * 0.08, 0.55, BARBA, BARBA[6], f=1.06 if d < 0 else 0.98)
    C.trazo([(cx - 1, fy - 3.6), (cx - 0.4, fy - 1.8)], PIELM[6]); C.trazo([(cx + 1, fy - 3.6), (cx + 0.6, fy - 1.8)], PIELM[6])   # ceño

    # sombra del ala: cae sobre la frente, las cejas, los ojos y el arranque del pelo, más fuerte y más larga a la derecha
    bajo_ala = (C.yy > 52.5) & (np.abs(C.xx - cx - 1) < 23)
    for lim, f in ((56.6, 0.78), (59.4, 0.85), (62.2, 0.9)):
        borde = lim + 0.16 * (C.xx - cx) + (np.abs(C.xx - cx) / 23) ** 2 * 2 + ((C.xx.astype(int) + C.yy.astype(int)) % 2) * 0.6
        C.oscurece(bajo_ala & (C.yy < borde), f)
    lados = bajo_ala & (np.abs(C.xx - cx) > 9.5) & (C.yy < 60 + (np.abs(C.xx - cx) - 10) * 0.15)   # el ala tapa la luz al arranque de la melena
    C.oscurece(lados, 0.8)
    C.oscurece(lados & (C.yy < 56), 0.85)
    for x, y in globos: C.px([(x, y)], "#ffffff")                                              # el brillo de los ojos sigue vivo

    # ---- sombrero: ala ancha con grosor en el canto, cono de tela con arrugas, cinta y hebilla delante
    ala = C.elipse(cx, 47.5, 39, 6)
    C.pieza(ala, C.color(C.I_esfera(cx - 5, 43.5, 41, 9.5, spec=0.15) * 0.95, GRIS), perfil=GRIS[9])
    canto = ala & ~C.elipse(cx, 46.6, 38, 5.1)
    C.oscurece(canto & (C.yy > 47.5), 0.72)
    C.oscurece(ala & (C.yy > 51) & (np.abs(C.xx - cx) < 22), 0.85)                           # el ala se dobla un poco hacia la cara
    for x in range(cx - 36, cx + 37, 3): C.px([(x, 48.1 + 5.2 * math.sqrt(max(0, 1 - ((x - cx) / 39) ** 2)) * 0.9)], GRIS[8])   # costura del ala
    cono = C.poly(curva([(cx - 19, 47), (cx - 17, 36), (cx - 12, 24), (cx - 7, 15), (cx - 5, 9), (cx - 8, 4), (cx - 10, 2), (cx - 5, 1.5), (cx + 1, 5), (cx + 4, 12),
                         (cx + 10, 23), (cx + 14, 34), (cx + 18, 47)], 8))
    Ic = C.I_borde(cono, spec=0.1) * 0.5 + C.I_cil_v(cx - 2, 18, spec=0.12) * 0.55
    C.pieza(cono, C.color(np.clip(Ic, 0, 1), GRIS), perfil=GRIS[9])
    for pts in [[(cx - 6, 20), (cx - 3, 26), (cx - 4, 31)], [(cx + 4, 16), (cx + 6, 23)], [(cx + 8, 28), (cx + 11, 34)], [(cx - 12, 30), (cx - 10, 36)], [(cx - 3, 12), (cx - 1, 16)]]:
        C.trazo(pts, GRIS[7], solo=cono); C.trazo([(x - 1, y) for x, y in pts], GRIS[1], solo=cono)
    C.trazo([(cx - 9, 3), (cx - 6, 2.6), (cx - 3, 4)], GRIS[0], solo=cono)                    # luz en la punta
    C.trazo([(cx - 6, 7), (cx - 3, 7.5), (cx, 9)], GRIS[6], solo=cono)                         # la punta se dobla
    cinta = cono & (C.yy >= 39) & (C.yy <= 46)
    yb = np.clip((C.yy - 42.5) / 4, -1, 1)
    C.pieza(cinta, C.color(C._I(np.zeros_like(yb) - 0.2, yb, np.sqrt(1 - yb * yb), spec=0.2), CINTA), perfil=CINTA[7])
    for x in range(cx - 17, cx + 18, 3): C.px([(x, 40)], "#7c7c8c")
    # hebilla de latón: marco con los cantos gastados, pasador y la cinta que entra por ella
    hx, hy = cx + 1, 42.5
    marco = C.poly(curva([(hx - 4.4, hy - 3.6), (hx + 4.4, hy - 3.6), (hx + 4.6, hy + 3.6), (hx - 4.6, hy + 3.6)], 3)) & ~C.poly(curva([(hx - 2.4, hy - 1.8), (hx + 2.4, hy - 1.8), (hx + 2.4, hy + 1.8), (hx - 2.4, hy + 1.8)], 3))
    C.pieza(marco, C.color(np.clip(C.I_esfera(hx - 1.5, hy - 1.5, 6, 5, spec=0.7), 0, 1), LATON, dither=0), perfil=LATON[6])
    C.pieza(C.capsula((hx, hy - 1.6), (hx, hy + 1.6), 0.7), C.color(C.I_cil((hx, hy - 1.6), (hx, hy + 1.6), 0.7, spec=0.6), LATON, dither=0))   # pasador
    C.px([(hx - 3, hy - 3)], LATON[0]); C.px([(hx + 3, hy + 3)], LATON[4])
    return C


GUIONES = {"MAGO_FRENTE": mago_frente}
