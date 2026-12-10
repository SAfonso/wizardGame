# Familia de la seta: B_SETA (seta del bosque) y V_SETAS (corro de tres setas).
# Seta grande que asoma del suelo: sombrero pardo y húmedo con la cutícula agrietada, láminas en sombra,
# pie fibroso con su anillo, dos ojos de ámbar brillando bajo el sombrero, babas que gotean del borde y esporas.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color, tela, MUSGO, TIERRA_H

SOMBRERO = tonos(["#ecc084", "#c88e52", "#a2683a", "#7c4828", "#562e1a", "#361a0e", "#1e0e08"], 10)
SOMB_JOVEN = tonos(["#f6c48a", "#dc9256", "#b8663a", "#8e4026", "#642618", "#3c140e", "#220a08"], 10)   # más rojiza
PIE = tonos(["#fff8ee", "#f0e0c8", "#d8c0a4", "#b49a80", "#8a6c5c", "#5c4038"], 9)
LAMINA = tonos(["#d8bca4", "#b0927e", "#86685c", "#5e4642", "#3c2a2a", "#22161a"], 8)
CARNE = tonos(["#fff0d0", "#ecd4aa", "#c8aa80", "#9a7c58"], 5)               # la carne clara que asoma por las grietas
BABA = tonos(["#f4fcc8", "#cfe07e", "#9cb04c", "#647430"], 5)
IRIS = ["#fff4b0", "#ffd65a", "#f0a030", "#b8601a", "#6a2c0c"]
PIEDRA = tonos(["#b8b0a4", "#8a8276", "#625c54", "#403c38"], 6)
HIERBA = tonos(["#b8e070", "#7cb444", "#4e8430", "#2e5622", "#1a3416"], 7)


def I_columna(C, m, spec=0.1, amb=0.14):
    """Volumen de un cuerpo de pie cuya anchura cambia por filas (un pie de seta, un tallo)."""
    t = np.zeros((C.h, C.w))
    for y in np.where(m.any(axis=1))[0]:
        xs = np.where(m[y])[0]; c = (xs[0] + xs[-1] + 1) / 2; hw = max(1.0, (xs[-1] + 1 - xs[0]) / 2)
        t[y] = np.clip((C.xx[y] - c) / hw, -1, 1)
    return C._I(t, np.zeros_like(t) - 0.15, np.sqrt(np.clip(1 - t * t, 0, 1)), spec=spec, amb=amb)


def suelo(C, cx, base, rx, rnd, ry=5.5):
    """Montículo de tierra húmeda: terrones, piedrecitas, musgo y briznas de hierba."""
    pts = [(cx - rx, base + 4), (cx - rx * 0.8, base - 0.5), (cx - rx * 0.45, base - 2.5), (cx - rx * 0.1, base - 3.2),
           (cx + rx * 0.3, base - 3), (cx + rx * 0.7, base - 1.2), (cx + rx, base + 4), (cx + rx * 0.5, base + ry), (cx - rx * 0.5, base + ry)]
    m = C.poly(curva(pts, 10))
    I = C.I_borde(m, spec=0.05) * 0.5 + C.I_esfera(cx - rx * 0.2, base - 2, rx * 1.1, 9) * 0.5
    C.pieza(m, C.color(np.clip(I, 0, 1), TIERRA_H, dither=0.45), perfil=TIERRA_H[7])
    ys, xs = np.where(m & ndimage.binary_erosion(m, iterations=2))
    for _ in range(int(rx * 0.9)):                                                # terrones con su luz arriba
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]; r = rnd.uniform(1.2, 2.2)
        e = C.elipse(x, y, r * 1.3, r)
        C.pieza(e & m, C.color(C.I_esfera(x - 0.4, y - 0.5, r * 1.3, r, spec=0.1), TIERRA_H, dither=0.2), perfil=TIERRA_H[6])
    for _ in range(int(rx / 7)):                                                  # piedrecitas
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        C.pieza(C.elipse(x, y, 1.8, 1.3), C.color(C.I_esfera(x - 0.4, y - 0.5, 1.8, 1.3, spec=0.4), PIEDRA, dither=0), perfil=PIEDRA[5])
    for _ in range(int(rx * 1.6)):                                                # grumos y raicillas
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([TIERRA_H[1], TIERRA_H[6], TIERRA_H[7]]))
    return m


def musgo(C, x, y, w, rnd):
    """Una mata de musgo: varias almohadillas pequeñas apiñadas, cada una con su luz y sus hojitas."""
    for k in range(int(w / 1.6)):
        bx = x - w + 1.5 + k * 3.2 + rnd.uniform(-0.6, 0.6); by = y + rnd.uniform(-0.4, 0.8); r = rnd.uniform(1.6, 2.4)
        m = C.elipse(bx, by, r, r * 0.8)
        C.pieza(m, C.color(C.I_esfera(bx - 0.5, by - 0.6, r, r * 0.8, spec=0.05) * 0.8, MUSGO, dither=0.4), perfil=MUSGO[6])
        C.px([(bx - 0.6, by - r * 0.5)], MUSGO[0]); C.px([(bx + 0.8, by + 0.2)], MUSGO[5])


def brizna(C, x, y, alto, inclina):
    """Brizna de hierba: hoja fina y curva, con la luz en el lado de arriba."""
    pts = curva([(x, y), (x + inclina * 0.3, y - alto * 0.5), (x + inclina, y - alto)], 5, cerrada=False)
    for (a, b), k in zip(zip(pts, pts[1:]), range(len(pts))):
        r = 1.0 * (1 - k / len(pts)) + 0.45
        C.pieza(C.capsula(a, b, r, r * 0.9), C.color(C.I_cil(a, b, r, spec=0.2), HIERBA, dither=0), perfil=HIERBA[6])


def micelio(C, cx, base, e, rnd, hacia=None):
    """Hilos blancos del micelio que corren por la tierra desde el pie (y, si se da, hacia otra seta)."""
    destinos = hacia or [(cx + rnd.uniform(-22, 22) * e, base + rnd.uniform(0, 3)) for _ in range(4)]
    for (x1, y1) in destinos:
        pts = curva([(cx, base + 1), ((cx + x1) / 2 + rnd.uniform(-3, 3), (base + y1) / 2 + rnd.uniform(1, 3)), (x1, y1)], 8, cerrada=False)
        sol = C.dueno >= 0
        C.trazo(pts, "#cfc4b0", solo=sol)
        C.trazo([(x, y + 1) for x, y in pts[::3]], "#5a4430", solo=sol)
        for x, y in pts[2::5]: C.px([(x, y - 1)], "#f4ecdc")


def seta_en(C, cx, base, e, rnd, somb=SOMBRERO, grietas=1.0, alto=1.0):
    """Una seta con el pie en (cx, base), a escala e. Devuelve la máscara del pie para lo que se pinte delante."""
    P = lambda x, y: (cx + x * e, base + y * e)
    gy = -41
    # ---- láminas: bajo el sombrero, radiales, más hondas y oscuras hacia el pie
    lx, ly = P(0, gy)
    lam = C.elipse(lx, ly, 30 * e, 5.4 * e)
    a = np.arctan2((C.yy - ly) / (5.4 * e), (C.xx - lx) / (30 * e))
    r = np.sqrt(((C.xx - lx) / (30 * e)) ** 2 + ((C.yy - ly) / (5.4 * e)) ** 2)
    raya = np.sin(a * 28) > 0.3
    I = np.clip(0.04 + 0.5 * r ** 1.6 - raya * 0.2 - np.clip(C.xx - lx, 0, None) / (60 * e) * 0.15, 0, 1)
    C.pieza(lam, C.color(I, LAMINA, dither=0.2), perfil=LAMINA[7])
    C.rgb[lam & ~raya & (r > 0.55) & (np.sin(a * 28) < -0.8) & (C.xx < lx)] = rgb(LAMINA[1])   # filo claro de algunas láminas
    # ---- pie: columna que se ensancha hacia la base, carne fibrosa
    pie_pts = [P(-8.4, -43), P(-7.8, -34), P(-7.4, -24), P(-8.8, -14), P(-12.4, -6), P(-11.6, 1), P(12.2, 1), P(13, -6), P(9.6, -14), P(8, -24), P(8.2, -34), P(8.6, -43)]
    pie = C.poly(curva(pie_pts, 8))
    Ip = I_columna(C, pie, spec=0.12)
    C.pieza(pie, C.color(Ip, PIE, dither=0.35), perfil=PIE[8])
    for k in range(int(34 * e)):                                                  # fibras a lo largo del pie
        x0 = rnd.uniform(-8, 8); y0 = rnd.uniform(-38, -4); L = rnd.uniform(3, 8)
        w = 7.6 + max(0, (y0 + 24)) * 0.12
        x1 = x0 * (1 + L * 0.012)
        c = PIE[1] if x0 < -2 else (PIE[4] if x0 > 3 else PIE[3])
        C.trazo([P(x0, y0), P(x1, y0 + L)], c, solo=pie)
    pb = pie & (C.yy > P(0, -12)[1])                                              # la base, manchada de tierra y magulladuras
    fb = np.clip((C.yy - P(0, -12)[1]) / (12 * e), 0, 1)[pb] * 0.45
    C.rgb[pb] = (C.rgb[pb] * (1 - fb[:, None]) + np.array(rgb("#7a5838")) * fb[:, None]).astype(np.uint8)
    for k in range(int(8 * e)):                                                   # granitos de tierra pegados
        C.px([P(rnd.uniform(-10, 10), rnd.uniform(-6, 0))], rnd.choice([TIERRA_H[4], TIERRA_H[6]]))
    # la sombra que echa el sombrero sobre lo alto del pie
    ys0 = P(0, -43)[1]; ys1 = P(0, -25)[1]
    f = np.clip((C.yy - ys0) / (ys1 - ys0), 0, 1)
    sel = pie & (C.yy < ys1)
    C.rgb[sel] = (C.rgb[sel] * (0.5 + 0.5 * f[sel])[:, None]).astype(np.uint8)
    # ---- anillo: faldita de piel colgando del pie, con pliegues y el borde festoneado
    ay = -22.5
    an_pts = [P(-8, ay - 1.6), P(-4, ay - 3), P(0, ay - 3.3), P(4, ay - 3), P(8.2, ay - 1.6)]
    for k, x in enumerate(np.linspace(11.6, -11.4, 9)):
        an_pts.append(P(x, ay + 3.6 + (1.3 if k % 2 else 0) - abs(x) * 0.08))
    an = C.poly(curva(an_pts, 6))
    base_I = I_columna(C, an, spec=0.15)
    C.pieza(an, tela(C, an, PIE, cx, 3.6 * e, amp=0.5, base=base_I), perfil=PIE[7])
    C.trazo([P(-7.4, ay - 1.4), P(-4, ay - 2.5), P(2, ay - 2.7)], PIE[0], solo=an)  # canto de arriba, a la luz
    C.oscurece(an & (C.yy < P(0, ay - 1.5)[1]), 0.8)
    # ---- ojos en la sombra, bajo el sombrero: cuenca, iris de ámbar que brilla, pupila, brillo y párpados de carne
    brillos = []
    for d in (-1, 1):
        ex, ey = P(d * 4.1, -32.4); rx, ry = 3.3 * e, 2.7 * e
        C.tinte(C.elipse(ex, ey, rx * 2.6, ry * 2.6) & pie & ~C.elipse(ex, ey, rx * 1.4, ry * 1.4), "#d07a20", 0.22)   # el brillo ilumina la carne
        C.pieza(C.elipse(ex, ey + 0.2 * e, rx + 1.2 * e, ry + 1.1 * e), plano_color(C, "#1c100a"))
        di = np.sqrt(((C.xx - ex) / rx) ** 2 + ((C.yy - ey) / ry) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(IRIS): col[di >= k / len(IRIS)] = rgb(c)
        C.pieza(C.elipse(ex, ey, rx, ry), col)
        C.pieza(C.elipse(ex + d * 0.2 * e, ey + 0.3 * e, rx * 0.34, ry * 0.62), plano_color(C, "#1a0804"))
        brillos.append((ex - rx * 0.42, ey - ry * 0.05))
        # párpado de arriba: un pliegue grueso de la carne del pie, caído hacia dentro (mirada torva)
        lid = C.poly(curva([(ex - d * (rx + 1.5 * e), ey - ry * 0.5), (ex - d * rx * 0.2, ey - ry - 1.5 * e), (ex + d * (rx + 1.3 * e), ey - ry * 0.9 - 0.6 * e),
                            (ex + d * (rx + 0.7 * e), ey - ry * 0.3), (ex, ey - ry * 0.72), (ex - d * (rx + 0.6 * e), ey - ry * 0.4)], 6))
        C.pieza(lid, C.color(np.clip(C.I_borde(lid, spec=0.1) * 0.55, 0, 1), PIE), perfil=PIE[8])
        lo = C.poly(curva([(ex - rx - 0.6 * e, ey + ry * 0.4), (ex, ey + ry + 0.7 * e), (ex + rx + 0.6 * e, ey + ry * 0.4), (ex, ey + ry * 0.95)], 6))
        C.pieza(lo, C.color(np.clip(C.I_borde(lo) * 0.45 + 0.12, 0, 1), PIE), perfil=PIE[8])
    C.px(brillos, "#ffffff")                                                      # el brillo, por debajo del párpado
    # ---- sombrero: cúpula ancha, húmeda y algo brillante, con el borde enrollado y ondulado
    h = alto
    sp = [(-34, -42), (-35, -47.5 * h ** 0.2), (-31.5, -56), (-24.5, -64.5), (-13, -71), (0, -73.5), (12, -72), (23.5, -66.5), (31, -58), (35, -48.5), (34.6, -42.6),
          (28, -41.4), (20, -39.6), (11, -39.6), (2, -38.8), (-8, -39.4), (-17, -39.2), (-26, -40.8)]
    sp = [(x, y if y > -45 else -42 + (y + 42) * h) for x, y in sp]
    cap = C.poly(curva([P(x, y) for x, y in sp], 10))
    Ic = C.I_esfera(*P(-5, -55), 40 * e, 31 * e * h, spec=0.38, brillo=9)
    rim = cap & ~ndimage.binary_erosion(cap, iterations=max(1, int(3 * e))) & (C.yy > P(0, -46)[1])
    Ic = np.where(rim, Ic * 0.7, Ic)
    C.pieza(cap, C.color(np.clip(Ic, 0, 1), somb, dither=0.4), perfil=somb[9])
    labio = cap & ndimage.binary_dilation(rim) & ~rim & (C.yy > P(0, -45)[1])        # el borde enrollado coge luz por encima
    C.rgb[labio & (C.xx < P(22, 0)[0])] = (C.rgb[labio & (C.xx < P(22, 0)[0])] * 1.18).clip(0, 255).astype(np.uint8)
    # cutícula agrietada: placas con la arista de arriba clara y, en las grietas, la carne pálida
    if grietas > 0:
        n = int(30 * grietas)
        semillas = []
        dentro_c = C.elipse(*P(0, -50), 31 * e, 24 * e * h)
        for _ in range(4000):                                                      # semillas separadas: placas de tamaño parecido
            if len(semillas) >= n: break
            x, y = rnd.uniform(-30, 30), rnd.uniform(-74, -47)
            q = P(x, y * h + (1 - h) * -42)
            if dentro_c[int(q[1]), int(q[0])] and all(math.hypot(q[0] - a, q[1] - b) > 6.2 * e for a, b in semillas): semillas.append(q)
        n = len(semillas); S = np.array(semillas)
        wx = C.xx + np.sin(C.yy * 1.3 + C.xx * 0.4) * 0.9; wy = C.yy + np.sin(C.xx * 1.1) * 0.7   # grietas que serpentean
        dd = np.sqrt((wx[..., None] - S[:, 0]) ** 2 + (wy[..., None] - S[:, 1]) ** 2)
        ds = np.sort(dd, axis=2); cel = np.argmin(dd, axis=2)
        zona = cap & ndimage.binary_erosion(cap, iterations=int(3 * e) + 1) & (C.yy < P(0, -46)[1])
        grieta = zona & ((ds[..., 1] - ds[..., 0]) < 0.75)
        abomb = np.clip((ds[..., 1] - ds[..., 0]) / (5 * e), 0, 1)
        C.rgb[zona & ~grieta] = C.color(np.clip(Ic * (0.8 + 0.25 * abomb), 0, 1), somb, dither=0.4)[zona & ~grieta]
        for k in range(n):                                                         # cada placa, un poco distinta
            C.tinte(zona & (cel == k) & ~grieta, rnd.choice([somb[1], somb[5], somb[3]]), rnd.uniform(0.04, 0.14))
        sombra = zona & np.roll(grieta, -1, 0) & ~grieta                          # canto de abajo de la placa de encima
        arista = zona & np.roll(grieta, 1, 0) & ~grieta
        C.oscurece(sombra, 0.72)
        C.rgb[arista] = (C.rgb[arista] * 1.2).clip(0, 255).astype(np.uint8)
        Ig = np.clip(Ic * 0.85, 0, 1)
        C.rgb[grieta] = C.color(Ig, CARNE, dither=0.2)[grieta]
    # brillo húmedo y escamitas claras
    ys, xs = np.where(cap & (C.yy < P(0, -50)[1]))
    for _ in range(int(18 * e)):
        k = rnd.randrange(len(xs)); C.px([(xs[k], xs[k] * 0 + ys[k])], rnd.choice([somb[0], somb[1], CARNE[1]]))
    C.trazo([P(-21, -62), P(-15, -67), P(-8, -69.5)], somb[0], solo=cap)
    C.px([P(-24, -58), P(-25, -56)], somb[0])
    # ---- babas que gotean del borde: gota que cuelga, con brillo
    for (x, y, L) in [(-27, -40.6, 4.5), (22, -40, 3.2), (31.5, -42.2, 5.5)]:
        a_, b_ = P(x, y - 0.5), P(x + 0.2, y + L)
        g = C.capsula(a_, b_, 0.8 * e, 1.5 * e)
        C.pieza(g, C.color(C.I_esfera(b_[0] - 0.4 * e, b_[1] - 1.2 * e, 1.6 * e, 2.6 * e, spec=0.6), BABA, dither=0), perfil=BABA[4])
        C.px([(b_[0] - 0.6 * e, b_[1] - 0.6 * e)], "#ffffff")
    return pie


def seta():
    C = Comp(96, 100); rnd = random.Random(114)
    cx, base = 47, 93
    suelo(C, cx, base, 42, rnd)
    micelio(C, cx, base, 1.0, rnd)
    pie = seta_en(C, cx, base, 1.0, rnd)
    # delante del pie: terrones, musgo y hierba que lo tapan, para que asome de verdad del suelo
    for x, y, r in [(cx - 10, base + 1.5, 3.2), (cx + 6, base + 2.5, 3.6), (cx - 2, base + 3, 2.8), (cx + 12, base + 1, 2.4)]:
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 0.6, y - 0.8, r * 1.3, r, spec=0.1), TIERRA_H, dither=0.3), perfil=TIERRA_H[6])
    musgo(C, cx - 22, base + 1, 7, rnd); musgo(C, cx + 25, base + 1.5, 6, rnd)
    for x, h_, inc in [(9, 9, -2), (12, 7, 2), (cx - 16, 8, -3), (cx + 18, 10, 3), (84, 8, 2), (87, 6, -1), (cx + 3, 6, 2)]:
        brizna(C, x, base + 2, h_, inc)
    for x, y in [(6, 38), (88, 30), (80, 12), (14, 18), (90, 58), (4, 64)]:       # esporas sueltas
        C.px([(x, y)], "#e8d8a8"); C.px([(x + 1, y + 1)], "#9a8458")
    return C


def corro():
    """Tres setas del mismo micelio: la grande en medio; las otras dos, más jóvenes (sombrero más rojizo, liso y redondo)."""
    C = Comp(128, 100); rnd = random.Random(440)
    suelo(C, 64, 93, 62, rnd)
    pies = [(98, 92, 0.72), (31, 93, 0.8), (64, 94, 1.0)]
    micelio(C, 64, 94, 1.0, rnd, hacia=[(98, 93), (31, 94), (8, 96), (120, 95)])
    seta_en(C, 98, 92, 0.72, rnd, somb=SOMB_JOVEN, grietas=0.35, alto=1.12)
    seta_en(C, 31, 93, 0.8, rnd, somb=SOMB_JOVEN, grietas=0.55, alto=1.06)
    seta_en(C, 64, 94, 1.0, rnd)
    for x, y, r in [(54, 95, 3.2), (70, 96, 3.6), (25, 95, 2.6), (37, 95.5, 2.4), (94, 94, 2.4), (103, 94.5, 2.2)]:
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 0.6, y - 0.8, r * 1.3, r, spec=0.1), TIERRA_H, dither=0.3), perfil=TIERRA_H[6])
    musgo(C, 47, 96, 6, rnd); musgo(C, 84, 95.5, 5, rnd); musgo(C, 10, 96, 5, rnd)
    for x, h_, inc in [(5, 8, -2), (16, 7, 2), (44, 8, -2), (80, 9, 3), (116, 9, 2), (121, 6, -2), (60, 5, 1)]:
        brizna(C, x, 96, h_, inc)
    for x, y in [(4, 30), (122, 22), (110, 8), (12, 12), (62, 6), (124, 50), (2, 56)]:   # esporas: entre todas, una nube
        C.px([(x, y)], "#e8d8a8"); C.px([(x + 1, y + 1)], "#9a8458")
    return C


GUIONES = {"B_SETA": seta, "V_SETAS": corro}
