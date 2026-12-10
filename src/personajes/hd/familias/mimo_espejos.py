# Mimo de espejos (B_MIMO). Lienzo de 96x128.
# Un mimo hecho de trozos de espejo, posando: una mano empuja una pared invisible y la otra en la cadera.
# Boina negra, guantes blancos, zapatos negros. La cara es una máscara lisa de espejo, sin rasgos: te ves en ella.
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color

# lo que refleja el espejo: cielo claro arriba, un horizonte nítido y el suelo oscuro y frío abajo
CIELO = ["#ffffff", "#eef4ff", "#d4e0f4", "#b4c4e2", "#94a6cc"]
SUELO = ["#7a7096", "#5e5680", "#48416a", "#343054", "#24203c"]
GUANTE = tonos(["#ffffff", "#ecebf4", "#cfccdc", "#a8a4bc", "#7c7894", "#55506c"], 9)
NEGRO = tonos(["#8a86a4", "#5c5876", "#3c3856", "#28243e", "#1a1628"], 8)
JUNTA = "#2a2a40"


def _env(u, x, y):
    """Color reflejado según la altura u (0 arriba, 1 abajo): cielo con degradado, horizonte nítido y suelo."""
    d = (BAYER[y.astype(int) % 4, x.astype(int) % 4] - 0.5) * 0.12
    out = np.zeros(u.shape + (3,), np.uint8)
    cielo = u < 0.5
    kc = np.clip(((u + d) / 0.5) * (len(CIELO) - 0.01), 0, len(CIELO) - 1).astype(int)
    ks = np.clip(((u + d - 0.5) / 0.5) * (len(SUELO) - 0.01) + 0.0, 0, len(SUELO) - 1).astype(int)
    out[cielo] = np.array([rgb(c) for c in CIELO])[kc[cielo]]
    out[~cielo] = np.array([rgb(c) for c in SUELO])[ks[~cielo]]
    return out


def espejos(C, m, rnd, cortes, escala=0.04):
    """Trozos de espejo: el cuerpo cortado por rectas que lo cruzan en ángulos distintos, así salen trozos de cantos
    rectos y tamaños muy distintos. Cada trozo, algo inclinado, refleja otro pedazo de cielo o de suelo.
    Junta oscura de un píxel; el canto del trozo que mira a la luz, un poco más claro que el propio trozo."""
    cel = np.zeros((C.h, C.w), np.int64)
    for (x0, y0, grados) in cortes:
        a = math.radians(grados)
        lado = ((C.xx - x0) * math.sin(a) - (C.yy - y0) * math.cos(a)) > 0
        cel = cel * 2 + lado
    u = np.zeros((C.h, C.w)); ids = np.unique(cel[m])
    for c in ids:
        sel = cel == c
        tilt = rnd.uniform(-0.36, 0.36); gx = rnd.uniform(-0.03, 0.03)
        sy = C.yy[sel & m].mean(); sx = C.xx[sel & m].mean()
        u[sel] = (0.5 + (C.yy - sy) * escala + (C.xx - sx) * gx + tilt)[sel]
    col = _env(u, C.xx, C.yy).astype(int)
    dif = np.zeros((C.h, C.w), bool)
    dif[:, :-1] |= cel[:, :-1] != cel[:, 1:]; dif[:-1, :] |= cel[:-1, :] != cel[1:, :]
    junta = m & dif
    labio = m & ~junta & (np.roll(junta, 1, 0) | np.roll(junta, 1, 1))
    col[labio] = np.clip(col[labio] + 34, 0, 255)
    col[junta] = rgb(JUNTA)
    # un destello donde se cruzan dos juntas que dan a la luz
    cruce = junta & (ndimage.convolve(junta.astype(int), np.ones((3, 3)), mode="constant") >= 5)
    col[cruce & (C.yy < 70)] = rgb("#ffffff")
    return col.astype(np.uint8), junta


def mimo():
    C = Comp(96, 128); rnd = random.Random(36)
    # ---- piernas: tubos de espejo en tramos que se juntan en ángulos distintos; la de atrás algo más oscura
    for (x0, x1), f in (((41, 39), 0.82), ((55, 58), 1.0)):
        a, b = (x0, 88), (x1, 118)
        m = C.capsula(a, b, 5.2, 3.8)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        t = np.clip(((C.xx - a[0]) * px_ + (C.yy - a[1]) * py_) / 5.2, -1, 1)
        u = 0.5 + t * 0.55 + 0.04 * np.sin((C.yy - 88) * 0.25) * 0
        tramo = ((C.yy - 88 + (C.xx - x0) * 0.35) // 9).astype(int)          # cortes un poco sesgados
        u = u + np.where(tramo % 2 == 0, -0.12, 0.1) + np.where(tramo % 3 == 0, 0.08, 0)
        col = _env(u, C.xx, C.yy)
        if f < 1: col = (col * f).astype(np.uint8)
        C.pieza(m, col, perfil="#2a2a40")
        for k in range(1, 4):                                                # junta entre tramos con su labio claro
            yk = 88 + k * 9
            C.trazo([(x0 - 6, yk - (x0 - 6 - x0) * 0.35 + (x1 - x0) * k / 3.4), (x0 + 6, yk - 6 * 0.35 + (x1 - x0) * k / 3.4)], JUNTA, solo=m)
            C.trazo([(x0 - 6, yk + 1 - (x0 - 6 - x0) * 0.35 + (x1 - x0) * k / 3.4), (x0 + 6, yk + 1 - 6 * 0.35 + (x1 - x0) * k / 3.4)], "#ffffff" if f == 1 else "#c8d0e4", solo=m)
    # ---- zapatos negros: suela con grosor, puntera abombada con brillo, empeine con cordón
    for x, f, d in ((38, 0.85, -1), (59, 1.0, 1)):
        suela = C.poly(curva([(x - 7 + d * 1, 124.6), (x + 8 + d * 2, 124.6), (x + 9 + d * 2, 122.6), (x - 7, 122.2)], 4))
        C.pieza(suela, C.color(C.I_cil_h(123.6, 1.6) * 0.6 * f, NEGRO, dither=0), perfil=NEGRO[7])
        zap = C.poly(curva([(x - 6, 123), (x - 5, 117.5), (x + 1, 116.4), (x + 6 + d, 118.6), (x + 9 + d * 2, 121), (x + 8 + d * 2, 123.4)], 6))
        C.pieza(zap, C.color(np.clip(C.I_esfera(x + 1, 118, 10, 7, spec=0.7, brillo=18) * f, 0, 1), NEGRO), perfil=NEGRO[7])
        C.trazo([(x - 2, 118.6), (x + 2, 117.8)], NEGRO[5]); C.px([(x - 1, 117.8), (x + 1, 117.4)], GUANTE[3])
        C.px([(x + 4 + d, 119), (x + 5 + d, 119)], "#ffffff")
    # ---- brazo de la cadera (a la izquierda): hombro, codo hacia fuera y la mano apoyada en la cadera
    def brazo(pts, r0, r1, f):
        P = curva(pts, 6, cerrada=False)
        m = np.zeros((C.h, C.w), bool); u = np.zeros((C.h, C.w))
        n = len(P) - 1
        for k, (a, b) in enumerate(zip(P, P[1:])):
            ra = r0 + (r1 - r0) * k / n
            mm = C.capsula(a, b, ra, ra); L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
            px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            t = np.clip(((C.xx - a[0]) * px_ + (C.yy - a[1]) * py_) / ra, -1, 1)
            if px_ < 0: t = -t
            nuevo = mm & ~m; u[nuevo] = (0.5 + t * 0.5 + (0.14 if (k // 7) % 2 else -0.1))[nuevo]; m |= mm
        col = _env(u, C.xx, C.yy)
        if f < 1: col = (col * f).astype(np.uint8)
        C.pieza(m, col, perfil=JUNTA)
        for k in range(7, n, 7):                                             # juntas entre trozos del brazo
            a, b = P[k - 1], P[k + 1]; L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
            px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; x, y = P[k]
            C.trazo([(x - px_ * 5, y - py_ * 5), (x + px_ * 5, y + py_ * 5)], JUNTA, solo=m)
            C.trazo([(x - px_ * 5, y - py_ * 5 + 1), (x + px_ * 5, y + py_ * 5 + 1)], "#ffffff", solo=m)
        return m
    brazo([(34, 50), (26, 60), (20, 70), (25, 78), (31, 82)], 4.6, 3.6, 0.86)
    # ---- brazo que empuja la pared invisible (a la derecha): sube desde el hombro hasta la mano abierta
    brazo([(60, 50), (69, 46), (76, 40), (80, 33)], 4.4, 3.6, 1.0)
    # ---- cuello de espejo, nacido bajo la cabeza
    cu = C.capsula((48, 48), (48, 37), 5)
    C.pieza(cu, (_env(0.5 + np.clip((C.xx - 48) / 5, -1, 1) * 0.5 + 0.1, C.xx, C.yy) * (0.55 + 0.4 * C.I_cil_v(47, 5)[..., None])).astype(np.uint8), perfil=JUNTA)
    # ---- el torso: trozos de espejo pegados, cada uno con su reflejo; talle estrecho, pecho echado hacia delante
    torso = C.poly(curva([(40, 45.6), (48, 44.6), (56, 45.6), (62, 48.5), (64.5, 55), (63, 66), (59, 77), (61.5, 88), (55, 93.5), (48, 94.5), (41, 93.5), (34.5, 88), (37, 77), (33, 66), (31.5, 55), (34, 48.5)], 8))
    cortes = [(46, 56, 28), (40, 66, -35), (52, 70, 80), (47, 79, 12), (55, 50, -62), (38, 86, 55), (58, 84, -20)]
    col, junta = espejos(C, torso, random.Random(14), cortes)
    # todo el torso es un volumen: más oscuro por el lado de la sombra, sin perder el reflejo de cada trozo
    vol = C.I_cil_v(46, 17, spec=0.0)
    col = np.clip(col * (0.62 + 0.45 * vol[..., None]), 0, 255).astype(np.uint8)
    C.pieza(torso, col, perfil=JUNTA)
    # grieta en un trozo del pecho, con su labio claro, y destellos en las aristas que dan a la luz
    # ---- mano abierta contra la pared: puño del guante, palma plana y cinco dedos estirados con nudillos
    puno = C.poly(curva([(76, 35), (80, 31), (86, 32), (85, 36), (80, 38)], 5))
    C.pieza(puno, C.color(C.I_esfera(79, 33, 6, 4, spec=0.2), GUANTE), perfil=GUANTE[8])
    palma = C.poly(curva([(78, 31), (79, 24), (82, 19), (88, 18), (90, 23), (89, 30), (85, 33)], 6))
    C.pieza(palma, C.color(C.I_esfera(82, 23, 9, 9, spec=0.25), GUANTE), perfil=GUANTE[8])
    for k, (bx, by, L) in enumerate([(81.5, 19.5, 8), (84.4, 18.6, 9), (87.2, 19, 8.4), (89.6, 20.6, 6.6)]):
        a, b = (bx, by), (bx + 0.6 + k * 0.4, by - L)
        C.pieza(C.capsula(a, b, 1.5, 1.3), C.color(C.I_cil(a, b, 1.5, spec=0.25), GUANTE, dither=0), perfil=GUANTE[8])
        C.px([(bx, by - 1)], GUANTE[1]); C.px([(b[0] + 0.5, b[1] + 3)], GUANTE[5])          # nudillo y pliegue del dedo
    pulgar = [(79, 27), (76, 23), (75.5, 19)]
    for a, b in zip(pulgar, pulgar[1:]):
        C.pieza(C.capsula(a, b, 1.8, 1.5), C.color(C.I_cil(a, b, 1.8, spec=0.25), GUANTE, dither=0), perfil=GUANTE[8])
    C.trazo([(83, 30), (85, 25)], GUANTE[5], solo=palma)                    # tendones del dorso
    C.trazo([(86, 30), (88, 25)], GUANTE[5], solo=palma)
    # ---- mano en la cadera: el puño cerrado apoyado, con los nudillos hacia ti y el pulgar por encima
    pal2 = C.elipse(32, 82, 4.6, 4.2)
    C.pieza(pal2, C.color(C.I_esfera(31, 81, 4.6, 4.2, spec=0.2), GUANTE), perfil=GUANTE[8])
    for k, y in enumerate((79, 81.6, 84.2)):
        a, b = (31, y), (36.4, y + 0.5)
        C.pieza(C.capsula(a, b, 1.5), C.color(C.I_cil(a, b, 1.5, spec=0.2), GUANTE, dither=0), perfil=GUANTE[8])
        C.px([(36, round(y) - 1)], GUANTE[1])
    C.pieza(C.capsula((30, 78), (35, 77), 1.6), C.color(C.I_cil((30, 78), (35, 77), 1.6, spec=0.2), GUANTE, dither=0), perfil=GUANTE[8])
    puno2 = C.poly(curva([(25, 78), (29, 76), (31, 80), (29, 85), (25, 84)], 5))
    C.pieza(puno2, C.color(C.I_esfera(27, 79, 4, 5, spec=0.2), GUANTE), perfil=GUANTE[8])
    # ---- la cabeza: máscara ovalada de espejo, lisa y sin rasgos, con pómulos y barbilla que se insinúan
    cab = C.poly(curva([(48, 13), (58, 16.5), (61, 26), (59.5, 33), (55, 38.6), (48, 41.4), (41, 38.6), (36.5, 33), (35, 26), (38, 16.5)], 8))
    # máscara lisa pero con forma de cara: frente, cuencas poco hondas, puente de la nariz, pómulos y barbilla.
    # No lleva rasgos pintados: lo que se ve es cómo el reflejo se dobla sobre ese relieve.
    g = lambda x, y, sx, sy, h: h * np.exp(-(((C.xx - x) / sx) ** 2 + ((C.yy - y) / sy) ** 2))
    nx0 = np.clip((C.xx - 47.5) / 13.5, -1, 1); ny0 = np.clip((C.yy - 27) / 15, -1, 1)
    hgt = np.sqrt(np.clip(1 - nx0 ** 2 - ny0 ** 2, 0, 1)) * 12
    hgt += g(43, 27, 3.2, 2.4, -2.2) + g(52.5, 27, 3.2, 2.4, -2.2)                 # cuencas
    hgt += g(47.8, 23.4, 9, 1.8, 1.2) + g(47.8, 30, 1.4, 4.2, 1.8)                 # ceja de hueso y nariz
    hgt += g(41, 32.5, 3, 2.4, 1.2) + g(54.5, 32.5, 3, 2.4, 1.2) + g(47.8, 38.4, 3.4, 2, 1.0)   # pómulos y barbilla
    hgt += g(47.8, 35.2, 3.6, 0.8, -0.8)                                           # el surco de la boca, cerrada
    hgt = ndimage.gaussian_filter(hgt, 0.6)
    gy, gx = np.gradient(hgt)
    u = 0.42 + np.clip(-gy * 0.5, -0.6, 0.6) - gx * 0.1                             # la normal que mira abajo refleja suelo
    col = _env(u, C.xx, C.yy)
    luz = C._I(-gx, -gy, np.ones_like(gx), spec=0.0)
    col = np.clip(col * (0.5 + 0.55 * luz[..., None]), 0, 255).astype(np.uint8)
    C.pieza(cab, col, perfil=JUNTA)
    # brillo de espejo: dos rayas diagonales paralelas, la ancha y la fina
    for (a, b, r) in [((38.5, 25), (42, 19.5), 1.2), ((39.5, 29), (40.5, 27.5), 0.7)]:
        C.pieza(C.capsula(a, b, r) & cab, plano_color(C, "#ffffff"))
    # ---- boina negra de fieltro, caída hacia un lado, con su rabito y el ribete que ciñe la cabeza
    boina = C.poly(curva([(34, 20), (36, 13), (44, 8.6), (54, 8.2), (63, 11), (66, 16), (62, 19.6), (50, 17.6), (40, 19.4)], 8))
    Ib = np.clip(C.I_esfera(47, 10, 20, 10, spec=0.25) * 0.75 + C.I_borde(boina) * 0.3, 0, 1)
    C.pieza(boina, C.color(Ib, NEGRO), perfil=NEGRO[7])
    rib = C.poly(curva([(37, 19.6), (48, 17.6), (59, 19.4), (59, 21.4), (48, 20), (37, 21.6)], 4))
    C.pieza(rib, C.color(C.I_cil_h(19.6, 1.6, spec=0.2) * 0.6, NEGRO, dither=0), perfil=NEGRO[7])
    for pts in [[(42, 12), (46, 15)], [(55, 11), (58, 15)]]:               # pliegues del fieltro
        C.trazo(pts, NEGRO[6], solo=boina); C.trazo([(x - 1, y) for x, y in pts], NEGRO[2], solo=boina)
    C.pieza(C.capsula((48, 8.6), (49, 4.6), 1.3, 0.9), C.color(C.I_cil((48, 8.6), (49, 4.6), 1.3, spec=0.3), NEGRO, dither=0), perfil=NEGRO[7])
    # ---- destellos que suelta al posar
    for x, y, s in [(12, 36, 4.4), (84, 62, 4.4), (14, 100, 3.4), (82, 98, 3.4)]:
        ang = np.arctan2(C.yy - y, C.xx - x); r = np.hypot(C.xx - x, C.yy - y)
        mm = r <= s * (0.28 + 0.72 * np.abs(np.cos(2 * ang)) ** 6)
        C.pieza(mm, C.color(np.clip(1.05 - r / (s * 0.9), 0, 1), tonos(["#ffffff", "#e4ecf8", "#bcc8dc", "#8e9ab4"], 5), dither=0))
    return C


GUIONES = {"B_MIMO": mimo}
