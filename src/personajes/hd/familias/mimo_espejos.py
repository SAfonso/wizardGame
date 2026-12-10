# Mimo de espejos (B_MIMO). Lienzo de 96x128.
# Un mimo hecho de trozos de espejo, posando: una mano empuja una pared invisible y la otra en la cadera.
# Boina negra, cuello vuelto negro, guantes blancos, zapatos negros. La cara es una máscara de espejo: los rasgos
# (cuencas, ojos, nariz, boca) están tallados en el propio espejo y se leen por cómo se dobla el reflejo.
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


def _luz_esp(col, lum):
    return np.clip(col * (0.5 + 0.6 * lum[..., None]), 0, 255)


def espejos(C, m, u0, lum, cortes, rnd, tilt=0.16, destellos=True):
    """Trozos de espejo sobre un volumen: el reflejo base u0 (0 cielo, 1 suelo) sale de la forma, y cada trozo,
    cortado por rectas en ángulos distintos, lo inclina un poco. La junta es el tono oscuro del propio trozo; el canto
    de arriba a la izquierda de cada trozo, más claro; y los trozos que miran a la luz llevan un destello."""
    cel = np.zeros((C.h, C.w), np.int64)
    for (x0, y0, grados) in cortes:
        a = math.radians(grados)
        lado = ((C.xx - x0) * math.sin(a) - (C.yy - y0) * math.cos(a)) > 0
        cel = cel * 2 + lado
    u = u0.copy(); brillo = []
    for c in np.unique(cel[m]):
        sel = (cel == c) & m
        if sel.sum() < 3: continue
        u[sel] += rnd.uniform(-tilt, tilt)
        if destellos and sel.sum() > 30 and lum[sel].mean() > 0.6:
            ys, xs = np.nonzero(sel); brillo.append((xs.min(), ys.min(), sel))
    col = _luz_esp(_env(np.clip(u, 0, 1), C.xx, C.yy).astype(float), lum)
    dif = np.zeros((C.h, C.w), bool)
    dif[:, :-1] |= cel[:, :-1] != cel[:, 1:]; dif[:-1, :] |= cel[:-1, :] != cel[1:, :]
    junta = m & dif
    labio = m & ~junta & (np.roll(junta, 1, 0) | np.roll(junta, 1, 1))     # canto de arriba a la izquierda del trozo
    col[labio] = np.clip(col[labio] * 1.12 + 30, 0, 255)
    col[junta] = col[junta] * 0.52                                           # junta: el tono oscuro del propio espejo
    # destello especular: una raya diagonal corta, blanca en el centro, cerca del canto iluminado del trozo
    for (x0, y0, sel) in brillo:
        ys, xs = np.nonzero(sel); k = np.argmin((xs - x0) ** 2 + (ys - y0) ** 2 * 0.6)
        cx, cy = xs.mean() * 0.4 + xs[k] * 0.6 + 2, ys.mean() * 0.4 + ys[k] * 0.6 + 2
        raya = C.capsula((cx - 1.5, cy + 1.5), (cx + 1.5, cy - 1.5), 0.9) & sel & ~junta
        halo = C.capsula((cx - 2.5, cy + 2.5), (cx + 2.5, cy - 2.5), 1.6) & sel & ~junta & ~raya
        col[halo] = np.clip(col[halo] * 0.6 + 110, 0, 255); col[raya] = 255
    return col.astype(np.uint8), junta


def _tubo(C, pts, radios, n=8):
    """Brazo o pierna de una pieza: curva con el radio que cambia a lo largo (muslo, rodilla, pantorrilla...).
    Devuelve la máscara, la coordenada de través t (-1..1) y la luz de cilindro."""
    P = curva(pts, n, cerrada=False)
    Ls = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])])])
    Lc = [0.0]
    for a, b in zip(pts, pts[1:]): Lc.append(Lc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    Lc = np.array(Lc) / Lc[-1] * Ls[-1]
    R = np.interp(Ls, Lc, radios)
    m = np.zeros((C.h, C.w), bool); T = np.zeros((C.h, C.w)); I = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        mm = C.capsula(a, b, R[k], R[k + 1]); r = max(R[k], R[k + 1])
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        if px_ > 0: px_, py_ = -px_, -py_                                    # t = -1 siempre del lado de la luz (izquierda)
        t = np.clip(-((C.xx - a[0]) * px_ + (C.yy - a[1]) * py_) / r, -1, 1)
        nuevo = mm & ~m; T[nuevo] = t[nuevo]; I[nuevo] = C.I_cil(a, b, r, spec=0.3)[nuevo]; m |= mm
    return m, T, I


def _miembro_espejo(C, pts, radios, cortes, rnd, f=1.0, bultos=()):
    """bultos: (x, y, r) de rodillas y codos, que se insinúan como un abombado que refleja cielo arriba y suelo abajo."""
    m, T, I = _tubo(C, pts, radios)
    u0 = 0.5 + T * 0.42
    for bx, by, r in bultos:
        w = np.exp(-((C.xx - bx) ** 2 + (C.yy - by) ** 2) / (r * r))
        ny = np.clip((C.yy - by) / r, -1, 1)
        u0 = u0 + w * ny * 0.32
        I = I * (1 - w * 0.6) + C.I_esfera(bx - 0.5, by - 0.5, r * 1.1, r * 1.1, spec=0.5, brillo=10) * w * 0.6
    col, _ = espejos(C, m, u0, np.clip(I * f, 0, 1), cortes, rnd, tilt=0.1)
    C.pieza(m, col, perfil=JUNTA)
    return m


def mimo():
    C = Comp(96, 128); rnd = random.Random(36)
    # ---- piernas: una pieza cada una, con muslo, rodilla insinuada, pantorrilla y tobillo; la de atrás más oscura
    _miembro_espejo(C, [(42, 88), (41.2, 96), (40.6, 103), (40.4, 110), (39, 119)], [6.4, 5.0, 4.5, 4.9, 3.2],
                    [(30, 100, 70), (44, 112, -64)], random.Random(5), 0.8, bultos=[(40.4, 103, 3.4)])
    _miembro_espejo(C, [(55, 88), (56, 96), (56.8, 103), (57.6, 110), (58.5, 119)], [6.6, 5.2, 4.7, 5.1, 3.3],
                    [(52, 97, -70), (66, 113, 62)], random.Random(8), 1.0, bultos=[(56.6, 103, 3.5)])
    # ---- zapatos negros: suela con grosor y canto claro, empeine, puntera abombada con su brillo
    for x, f, d in ((38, 0.82, -1), (59, 1.0, 1)):
        suela = C.poly(curva([(x - 7, 122.4), (x + 2, 122), (x + 9 + d * 2, 121.6), (x + 10.5 + d * 2, 123.6), (x + 8 + d * 2, 125.4), (x - 6.5, 125.4)], 5))
        C.pieza(suela, C.color(np.clip(C.I_cil_h(123.6, 1.9, spec=0.3) * 0.75 * f, 0, 1), NEGRO, dither=0), perfil=NEGRO[7])
        C.trazo([(x - 5, 122.6), (x + 8 + d * 2, 122.2)], NEGRO[1], solo=suela)   # canto claro de la suela
        zap = C.poly(curva([(x - 6.5, 122.6), (x - 5.5, 117.6), (x - 1, 115.8), (x + 3, 116.6), (x + 7 + d, 118.6), (x + 10 + d * 2, 121.2), (x + 8 + d * 2, 122.6)], 6))
        C.pieza(zap, C.color(np.clip(C.I_esfera(x - 1, 117, 11, 7, spec=0.55, brillo=14) * f, 0, 1), NEGRO), perfil=NEGRO[7])
        # puntera: una cáscara abombada con su brillo
        pt = C.elipse(x + 6 + d * 1.5, 120, 3.6, 2.4) & zap
        C.pieza(pt, C.color(np.clip(C.I_esfera(x + 5 + d * 1.5, 119, 3.8, 2.8, spec=0.9, brillo=10) * f, 0, 1), NEGRO, dither=0))
        C.px([(x + 5 + d * 1.5, 118.4), (x + 6 + d * 1.5, 118.4)], "#e8ecf8"); C.px([(x + 4 + d * 1.5, 119)], NEGRO[1])
        # empeine: el pliegue del cuero donde se dobla el pie, con su labio claro
        C.trazo([(x - 3, 118), (x + 0, 117.4), (x + 2.5, 118.2)], NEGRO[6], solo=zap)
        C.trazo([(x - 3, 119), (x + 0, 118.4), (x + 2.5, 119.2)], NEGRO[2], solo=zap)
    # ---- cuello: nace del torso (lo tapa el cuello vuelto), con la sombra de la barbilla encima
    cu = C.capsula((48, 49), (48, 37), 5.2, 4.6)
    Ic = C.I_cil_v(47, 5.2, spec=0.1)
    C.pieza(cu, _luz_esp(_env(0.5 + np.clip((C.xx - 48) / 5.2, -1, 1) * 0.4, C.xx, C.yy).astype(float), Ic).astype(np.uint8), perfil=JUNTA)
    # ---- brazo de la cadera (a la izquierda) y brazo que empuja la pared (a la derecha): una pieza cada uno
    _miembro_espejo(C, [(35, 52), (27, 60), (21.5, 69), (25, 76), (31, 80.5)], [5.0, 4.3, 3.9, 3.5, 3.2],
                    [(20, 58, 35), (30, 76, -40)], random.Random(3), 0.86, bultos=[(21.8, 69, 3.2)])
    _miembro_espejo(C, [(61, 52), (68, 48), (74, 43), (78, 37), (80.5, 33)], [5.0, 4.3, 3.9, 3.5, 3.1],
                    [(70, 52, -30), (74, 36, 50)], random.Random(4), 1.0, bultos=[(74, 43, 3.0)])
    # ---- el torso: silueta curva (hombros redondos, pecho, talle y cadera); las esquirlas solo dentro
    torso = C.poly(curva([(42, 47), (48, 46.4), (54, 47), (60, 48.2), (64, 50.5), (65.5, 55), (64.5, 61), (62, 67), (59.5, 73),
                          (59.5, 78), (61.5, 84), (61, 90), (56, 94), (48, 95), (40, 94), (35, 90), (34.5, 84), (36.5, 78),
                          (36.5, 73), (34, 67), (31.5, 61), (30.5, 55), (32, 50.5), (36, 48.2)], 6))
    # volumen: pecho abombado arriba y cadera abajo, unidos por el talle
    nx = np.clip((C.xx - 48) / 17, -1, 1)
    ny = np.clip((C.yy - 70) / 26, -1, 1)
    pecho = C.I_esfera(46, 58, 19, 14, spec=0.15); cad = C.I_esfera(46, 86, 15, 10, spec=0.1)
    lum = np.where(C.yy < 74, pecho, cad) * 0.75 + C.I_cil_v(47, 16) * 0.25
    u0 = 0.46 + nx * 0.3 + ny * 0.22
    cortes = [(46, 56, 28), (40, 66, -35), (52, 70, 80), (47, 79, 12), (55, 50, -62), (38, 86, 55), (58, 84, -20)]
    col, junta = espejos(C, torso, u0, np.clip(lum, 0, 1), cortes, random.Random(14))
    C.pieza(torso, col, perfil=JUNTA)
    # ---- cuello vuelto negro: un rodete de punto que abraza el cuello y tapa su arranque
    rod = C.poly(curva([(39.5, 48), (43, 45), (48, 44.2), (53, 45), (56.5, 48), (53, 50.4), (48, 51), (43, 50.4)], 6))
    C.pieza(rod, C.color(np.clip(C.I_esfera(46, 46, 10, 4.5, spec=0.25) * 0.85, 0, 1), NEGRO, dither=0.2), perfil=NEGRO[7])
    for x in (42.5, 45.5, 48.5, 51.5, 54):                                   # el canalé del punto
        C.trazo([(x, 46), (x + 0.4, 49.4)], NEGRO[6], solo=rod); C.trazo([(x - 1, 46.2), (x - 0.6, 49.2)], NEGRO[3], solo=rod)
    # ---- mano en la cadera: el puño del guante, el dorso y cuatro dedos que bajan y rodean la cadera; el pulgar
    # nace de la base del dorso. Todo es una sola pieza (se pinta por partes en su propio color) para que los dedos
    # se separen por su volumen y no por rayas.
    G = lambda I: C.color(np.clip(I * 0.75 + 0.3, 0, 1), GUANTE, dither=0)
    puno2 = C.poly(curva([(24.6, 77), (29, 75.4), (31.4, 78.4), (30.4, 83.4), (26.6, 84), (24, 81)], 5))
    C.pieza(puno2, G(C.I_esfera(26, 78, 5.5, 5.5, spec=0.2)), perfil=GUANTE[8])
    C.trazo([(25.4, 79.2), (29.8, 77.8)], GUANTE[6], solo=puno2); C.trazo([(25.4, 78.2), (29.6, 76.8)], GUANTE[0], solo=puno2)  # ribete del puño
    w0 = np.array([30.6, 79.6]); ax = np.array([0.55, 0.835]); pp = np.array([0.835, -0.55])
    mano = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
    def capa(m, c):
        nonlocal mano
        col[m] = c[m]; mano = mano | m
    # pulgar, por detrás: sale de la base del dorso hacia la cintura
    for a, b, r0 in [(w0 + pp * 2.2, w0 + pp * 4.6 + ax * -0.6, 1.6), (w0 + pp * 4.6 + ax * -0.6, w0 + pp * 6.4 + ax * 0.2, 1.35)]:
        capa(C.capsula(tuple(a), tuple(b), r0, r0 - 0.2), G(C.I_cil(tuple(a), tuple(b), r0 + 0.2, spec=0.35)))
    # dorso: una almohadilla abombada
    d0 = w0 + ax * 2.6
    dorso = C.elipse(d0[0], d0[1], 4.4, 3.4, rot=math.atan2(ax[1], ax[0]) + math.pi / 2)
    capa(dorso, G(C.I_esfera(d0[0] - 1.2, d0[1] - 1.4, 5.2, 4.6, spec=0.35)))
    # dedos: del meñique al índice, cada uno un cilindro que baja y, en la punta, se dobla hacia la cadera
    dedos_ = ((-3.3, 5.6), (-1.1, 7.0), (1.1, 7.4), (3.3, 6.4))
    for o, L in dedos_:
        a = w0 + ax * 4.6 + pp * o
        mid_ = a + ax * L * 0.7
        b = mid_ + (ax * 0.4 + np.array([1, 0]) * 0.6) * L * 0.45
        m1 = C.capsula(tuple(a), tuple(mid_), 1.3, 1.25); m2 = C.capsula(tuple(mid_), tuple(b), 1.25, 1.0)
        I = np.where(m1, C.I_cil(tuple(a), tuple(mid_), 1.25, spec=0.4), C.I_cil(tuple(mid_), tuple(b), 1.25, spec=0.4))
        capa(m1 | m2, G(I * (0.92 if o < 0 else 1.0)))
        k = a - ax * 0.4                                                      # nudillo: un bulto con su luz
        C_k = C.elipse(k[0], k[1], 1.2, 1.1)
        capa(C_k, G(C.I_esfera(k[0] - 0.5, k[1] - 0.6, 1.4, 1.3, spec=0.6)))
    # entre dedo y dedo, la hendidura en sombra (del nudillo a la punta)
    for (o1, L1), (o2, L2) in zip(dedos_, dedos_[1:]):
        o = (o1 + o2) / 2; a = w0 + ax * 5.2 + pp * o
        sep = C.capsula(tuple(a), tuple(a + ax * min(L1, L2) * 0.62), 0.4) & mano
        col[sep] = np.array(rgb(GUANTE[7]))
    C.pieza(mano, col, perfil=GUANTE[7])
    # la yema de cada dedo se apoya en la cadera: sombra de contacto bajo las puntas
    C.oscurece(ndimage.shift(mano, (1, 1), order=0) & ~mano & (C.dueno >= 0), 0.6)
    # ---- mano abierta contra la pared: puño del guante, palma con su eminencia y cinco dedos con nudillos
    puno = C.poly(curva([(76.5, 36), (80, 31.6), (86, 32.4), (85.6, 36.4), (80.4, 38.6)], 5))
    C.pieza(puno, C.color(C.I_esfera(79, 33, 6, 4, spec=0.2), GUANTE), perfil=GUANTE[8])
    C.trazo([(78, 35.2), (84.6, 33.2)], GUANTE[2], solo=puno); C.trazo([(78.4, 36.2), (85, 34.2)], GUANTE[6], solo=puno)
    for k, (bx, by, L) in enumerate([(81.5, 20.5, 8), (84.4, 19.6, 9), (87.2, 20, 8.4), (89.6, 21.6, 6.6)]):
        a, b = (bx, by), (bx + 0.6 + k * 0.4, by - L)
        C.pieza(C.capsula(a, b, 1.55, 1.3), C.color(C.I_cil(a, b, 1.6, spec=0.3), GUANTE, dither=0), perfil=GUANTE[8])
        C.px([(b[0] + 0.3, b[1] + L * 0.45)], GUANTE[6]); C.px([(b[0] - 0.4, b[1] + L * 0.45 - 1)], GUANTE[1])   # pliegue y nudillo
    palma = C.poly(curva([(78, 31), (78.6, 24.5), (81.6, 20), (88, 19.4), (90.4, 23.5), (89.4, 30), (85, 33)], 6))
    C.pieza(palma, C.color(C.I_esfera(83, 23, 9, 9, spec=0.25), GUANTE), perfil=GUANTE[8])
    # pulgar: nace de la base de la palma (la eminencia) y se abre hacia fuera
    em = C.elipse(80.2, 28.2, 2.8, 3.4, rot=0.5)
    C.pieza(em, C.color(C.I_esfera(79.5, 27.4, 3, 3.6, spec=0.25), GUANTE, dither=0))
    for a, b, r0, r1 in [((80, 28.5), (76.6, 24), 2.0, 1.7), ((76.6, 24), (75.6, 20.2), 1.7, 1.4)]:
        C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, r0, spec=0.3), GUANTE, dither=0), perfil=GUANTE[8])
    C.px([(76.4, 23.2)], GUANTE[1])
    C.trazo([(82.5, 29.5), (85.5, 24.5)], GUANTE[5], solo=palma); C.trazo([(83.5, 29.5), (86.5, 24.5)], GUANTE[2], solo=palma)  # pliegue de la palma
    # ---- la cabeza: cráneo, pómulos, mandíbula y barbilla con volumen; máscara de espejo con los rasgos tallados
    cab = C.poly(curva([(48, 12.5), (57, 14.5), (61, 21), (61.4, 28), (59.6, 33.6), (56, 38.4), (51.4, 41.6), (48, 42.4),
                        (44.6, 41.6), (40, 38.4), (36.4, 33.6), (34.6, 28), (35, 21), (39, 14.5)], 8))
    g = lambda x, y, sx, sy, h: h * np.exp(-(((C.xx - x) / sx) ** 2 + ((C.yy - y) / sy) ** 2))
    nx0 = np.clip((C.xx - 48) / 13.5, -1, 1); ny0 = np.clip((C.yy - 26) / 17, -1, 1)
    hgt = np.sqrt(np.clip(1 - nx0 ** 2 - ny0 ** 2, 0, 1)) * 12
    hgt += g(42.5, 27.6, 3.6, 2.8, -2.6) + g(53.5, 27.6, 3.6, 2.8, -2.6)          # cuencas
    hgt += g(48, 23.6, 10, 1.6, 1.0) + g(48, 30, 1.5, 4.4, 2.2)                   # arco de las cejas y nariz
    hgt += g(41, 33, 3.4, 2.6, 1.2) + g(55, 33, 3.4, 2.6, 1.2)                    # pómulos
    hgt += g(48, 39.6, 4.2, 2.4, 1.6) + g(42, 37.5, 3, 4, 0.7) + g(54, 37.5, 3, 4, 0.7)   # barbilla y mandíbula
    hgt = ndimage.gaussian_filter(hgt, 0.6)
    gy, gx = np.gradient(hgt)
    u = 0.2 + np.clip(-gy * 0.22, -0.4, 0.4) - gx * 0.08 + np.clip((C.yy - 34) / 30, 0, 0.2)   # la normal que mira abajo refleja suelo
    luz = C._I(-gx, -gy, np.ones_like(gx), spec=0.0)
    C.pieza(cab, _luz_esp(_env(np.clip(u, 0, 1), C.xx, C.yy).astype(float), luz * 0.8 + 0.2).astype(np.uint8), perfil=JUNTA)
    # sombra de la barbilla y la mandíbula sobre el cuello
    sh = ndimage.shift(cab, (2, 1), order=0) & ~cab & cu
    C.oscurece(sh, 0.55); C.oscurece(ndimage.shift(cab, (4, 1), order=0) & ~cab & cu & ~sh, 0.75)
    # ojos: cuenca en sombra, globo claro, iris gris con su pupila y brillo, y el párpado de arriba con grosor
    for ex, ey in ((42.6, 27.8), (53.4, 27.8)):
        cuenca = C.elipse(ex, ey, 3.9, 2.9) & cab
        C.oscurece(cuenca, 0.62)
        glob = C.elipse(ex, ey + 0.3, 2.9, 1.9)
        C.pieza(glob, C.color(np.clip(C.I_esfera(ex - 0.8, ey - 0.4, 3.2, 2.4, spec=0.3) * 0.85 + 0.1, 0, 1), GUANTE, dither=0))
        ir = C.elipse(ex + 0.5, ey + 0.4, 1.4, 1.5) & glob
        C.pieza(ir, C.color(np.clip(1.0 - np.hypot(C.xx - ex - 0.5, C.yy - ey - 0.4) / 1.6, 0, 1) * 0.5 + 0.1, tonos(["#c8d4ec", "#8494b8", "#4c5678", "#262a44"], 5), dither=0))
        C.px([(ex + 0.5, ey + 0.6)], "#0e0c18"); C.px([(ex - 0.3, ey - 0.2)], "#ffffff")
        lid = C.poly(curva([(ex - 3.6, ey + 0.4), (ex - 2, ey - 2.2), (ex + 1, ey - 2.6), (ex + 3.6, ey - 0.8), (ex + 3, ey + 0.2), (ex + 0.8, ey - 1.1), (ex - 2, ey - 0.8)], 6))
        C.pieza(lid, _luz_esp(_env(0.3 + np.clip((C.yy - ey + 2) / 3, 0, 1) * 0.45, C.xx, C.yy).astype(float), C.I_cil_h(ey - 1.4, 1.6, spec=0.2)).astype(np.uint8), perfil="#4a4866")
        C.px([(ex - 1.5, ey + 2.3), (ex, ey + 2.5), (ex + 1.5, ey + 2.3)], "#dce4f4")   # párpado de abajo: canto claro
    # nariz: puente con su lado de luz, punta abombada con brillo, aletas y la sombra que echa abajo a la derecha
    C.trazo([(47, 27), (46.6, 31)], "#ffffff", solo=cab); C.trazo([(49.4, 28), (49.8, 32)], "#5c5a7c", solo=cab)
    C.pieza(C.elipse(48, 33.2, 2.2, 1.6), C.color(np.clip(C.I_esfera(47.2, 32.4, 2.6, 2.0, spec=0.6) * 0.65 + 0.3, 0, 1), GUANTE, dither=0))
    C.px([(46.6, 34.2)], "#4a4866"); C.px([(49.4, 34.2)], "#3a3856")
    C.trazo([(48.5, 35), (51, 34.6)], "#4a4866", solo=cab)
    # boca cerrada del mimo, con una sonrisa ladeada: labio de arriba en sombra, comisuras hundidas, labio de abajo con luz
    C.trazo([(43.8, 36.6), (45, 37.2), (48, 37.4), (51, 37), (52.4, 36.2)], "#3a3856", solo=cab)
    C.px([(43.4, 36.2), (52.8, 35.8)], "#2c2a46"); C.px([(43.4, 37.2), (53, 36.8)], "#a8b0cc")   # comisuras con su hoyuelo
    lab = C.poly(curva([(44.6, 37.6), (48, 38.2), (51.6, 37.4), (50.6, 39.2), (48, 39.8), (45.4, 39.2)], 5))
    C.pieza(lab, C.color(np.clip(C.I_esfera(47, 37.8, 4.4, 2, spec=0.5), 0, 1), GUANTE, dither=0))
    C.trazo([(45.5, 40.4), (48, 40.8), (50.5, 40.4)], "#5c5a7c", solo=cab)  # sombra bajo el labio
    # brillo de espejo en la frente: una raya diagonal ancha y otra fina
    for (a, b, r) in [((38.8, 24), (41.6, 19.6), 1.1), ((39.6, 29.6), (40.4, 28.2), 0.6)]:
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
