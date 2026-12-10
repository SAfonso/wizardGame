# Familia de la seta: B_SETA (seta del bosque) y V_SETAS (corro de tres setas).
# Seta grande que asoma del suelo: sombrero pardo y húmedo con la cutícula agrietada y el borde enrollado,
# láminas en sombra que convergen al pie, pie fibroso con su anillo colgante, dos ojos de ámbar brillando
# bajo el sombrero, babas que gotean del canto y esporas.
import numpy as np, random, math, warnings
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color, MUSGO, TIERRA_H

SOMBRERO = tonos(["#ecc084", "#c88e52", "#a2683a", "#7c4828", "#562e1a", "#361a0e", "#1e0e08"], 10)
PIE = tonos(["#fff8ee", "#f0e0c8", "#d8c0a4", "#b49a80", "#8a6c5c", "#5c4038"], 9)
LAMINA = tonos(["#d8bca4", "#b0927e", "#86685c", "#5e4642", "#3c2a2a", "#22161a"], 8)
CARNE = tonos(["#fff0d0", "#ecd4aa", "#c8aa80", "#9a7c58"], 5)               # la carne clara que asoma por las grietas
BABA = tonos(["#f4fcc8", "#cfe07e", "#9cb04c", "#647430", "#3a4a1c"], 7)
IRIS = ["#fff4b0", "#ffd65a", "#f0a030", "#b8601a", "#6a2c0c"]
PIEDRA = tonos(["#b8b0a4", "#8a8276", "#625c54", "#403c38"], 6)
HIERBA = tonos(["#c4e87c", "#8cc04c", "#5a9034", "#346026", "#1c3a18"], 8)
VELO = tonos(["#ffffff", "#f2efe8", "#d2cbc0", "#9a9086"], 6)                  # restos del velo de las setas jóvenes
AGUA = ["#ffffff", "#d8ecf4", "#9cc4d4", "#5a8496", "#2e4c5a"]


def matiz_sombras(ramp, hacia, fuerza):
    """El mismo material con otro matiz solo en sombras: las luces no se tocan, los oscuros viran poco a poco."""
    out = []
    for i, c in enumerate(ramp):
        f = fuerza * np.clip((i - len(ramp) * 0.35) / (len(ramp) * 0.65), 0, 1)
        a, b = np.array(rgb(c), float), np.array(rgb(hacia), float)
        lum = a.mean() / max(1.0, b.mean())                                          # conserva la luminosidad del tono
        m = a * (1 - f) + np.clip(b * lum, 0, 255) * f
        out.append("#%02x%02x%02x" % tuple(int(round(z)) for z in m))
    return out


SOMB_JOVEN = matiz_sombras(SOMBRERO, "#8a2a3a", 0.5)                          # sombras más vinosas, luces iguales


def I_columna(C, m, spec=0.1, amb=0.14):
    """Volumen de un cuerpo de pie cuya anchura cambia por filas (un pie de seta, un tallo)."""
    t = np.zeros((C.h, C.w))
    for y in np.where(m.any(axis=1))[0]:
        xs = np.where(m[y])[0]; c = (xs[0] + xs[-1] + 1) / 2; hw = max(1.0, (xs[-1] + 1 - xs[0]) / 2)
        t[y] = np.clip((C.xx[y] - c) / hw, -1, 1)
    return C._I(t, np.zeros_like(t) - 0.15, np.sqrt(np.clip(1 - t * t, 0, 1)), spec=spec, amb=amb)


def suelo(C, cx, base, rx, rnd, montes, ry=5.5):
    """Montículo de tierra húmeda e irregular, que se amontona donde se hunde cada pie: terrones, piedrecitas y grumos."""
    n = int(rx / 3)
    arriba = []
    for k in range(n + 1):
        t = -1 + 2 * k / n; x = cx + t * rx
        y = base + 3.6 * abs(t) ** 2.2 - 0.6
        for (mx, alto, ancho) in montes: y -= alto * math.exp(-((x - mx) / ancho) ** 2)
        y += rnd.uniform(-0.9, 0.7) * (1 - abs(t) ** 3)                          # bultos de terrón
        arriba.append((x, y))
    abajo = [(cx + rx * 0.97, base + ry - 1.6), (cx + rx * 0.55, base + ry - 0.2), (cx + rx * 0.1, base + ry + 0.4),
             (cx - rx * 0.35, base + ry - 0.3), (cx - rx * 0.75, base + ry - 1.1), (cx - rx * 0.98, base + ry - 2.2)]
    arriba[0] = (cx - rx, base + 3.2); arriba[-1] = (cx + rx, base + 2.8)
    m = C.poly(curva(arriba + abajo, 6))
    I = C.I_borde(m, R=4.5, spec=0.05) * 0.55 + C.I_esfera(cx - rx * 0.25, base - 3, rx * 1.15, 10) * 0.45
    I = I - np.clip((C.yy - base) / ry, 0, 1) * 0.25                               # la falda del montón se pierde en la sombra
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
    C.n_suelo = len(C.piezas)
    return m


def musgo(C, x, y, w, rnd):
    """Una mata de musgo: varias almohadillas pequeñas apiñadas, cada una con su luz y sus hojitas."""
    for k in range(int(w / 1.6)):
        bx = x - w + 1.5 + k * 3.2 + rnd.uniform(-0.6, 0.6); by = y + rnd.uniform(-0.4, 0.8); r = rnd.uniform(1.6, 2.4)
        m = C.elipse(bx, by, r, r * 0.8)
        C.pieza(m, C.color(C.I_esfera(bx - 0.5, by - 0.6, r, r * 0.8, spec=0.05) * 0.8, MUSGO, dither=0.4), perfil=MUSGO[6])
        C.px([(bx - 0.6, by - r * 0.5)], MUSGO[0]); C.px([(bx + 0.8, by + 0.2)], MUSGO[5])


def brizna(C, x, y, alto, inclina, comba):
    """Brizna de hierba: hoja fina que se arquea y se afila; el haz mira a la luz y el envés queda oscuro."""
    pts = curva([(x, y), (x + inclina * 0.25 + comba * 0.5, y - alto * 0.55), (x + inclina, y - alto)], 6, cerrada=False)
    N = len(pts)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        f = k / N; r = 0.95 * (1 - f) + 0.3
        I = C.I_cil(a, b, r, spec=0.25) * 0.7 + f * 0.35 - (0.15 if inclina > 0 else 0)
        C.pieza(C.capsula(a, b, r, r * 0.85), C.color(np.clip(I, 0, 1), HIERBA, dither=0), perfil=HIERBA[7])
    if alto > 6: C.px([pts[N // 3]], HIERBA[1] if inclina < 0 else HIERBA[3])     # nervio que coge luz


def mata(C, x, y, rnd, n=None, alto=(4, 11)):
    """Mata de hierba: briznas de distinta altura que se abren en abanico desde el mismo punto."""
    n = n or rnd.randint(3, 5)
    hojas = sorted([(rnd.uniform(-1, 1), rnd.uniform(*alto)) for _ in range(n)], key=lambda h: -h[1])
    for s, h in hojas:                                                             # las altas detrás
        brizna(C, x + s * 1.2, y + rnd.uniform(-0.3, 0.4), h, s * h * 0.55 + rnd.uniform(-0.8, 0.8), -s * rnd.uniform(0.5, 2.0))


def micelio(C, cx, base, e, rnd, hacia=None):
    """Hilos blancos del micelio que corren por la tierra desde el pie (y, si se da, hacia otra seta)."""
    destinos = hacia or [(cx + rnd.uniform(-22, 22) * e, base + rnd.uniform(0, 3)) for _ in range(4)]
    for (x1, y1) in destinos:
        pts = curva([(cx, base + 1), ((cx + x1) / 2 + rnd.uniform(-3, 3), (base + y1) / 2 + rnd.uniform(1, 3)), (x1, y1)], 8, cerrada=False)
        sol = C.dueno >= 0
        C.trazo(pts, "#cfc4b0", solo=sol)
        C.trazo([(x, y + 1) for x, y in pts[::3]], "#5a4430", solo=sol)
        for x, y in pts[2::5]: C.px([(x, y - 1)], "#f4ecdc")


def gota(C, x, y, L, e, rnd):
    """Baba viscosa que nace del canto: se extiende un poco en el borde, se estira en un hilo y engorda abajo."""
    r = max(1.7, 2.3 * e); bx, by = x + 0.3 * e, y + L
    C.tinte(C.elipse(x, y - 0.6, 2.6 * e + 0.6, 1.3), BABA[2], 0.35)              # el canto mojado alrededor
    pts = [(x - 1.3 * e - 0.3, y - 1.0), (x - 0.45, y + L * 0.35), (bx - r * 0.75, by - r * 0.55), (bx - r, by + 0.1),
           (bx - r * 0.6, by + r * 0.85), (bx + r * 0.35, by + r), (bx + r * 0.95, by + 0.2), (bx + r * 0.7, by - r * 0.6),
           (x + 0.55, y + L * 0.38), (x + 1.4 * e + 0.3, y - 1.0)]
    g = C.poly(curva(pts, 5))
    # detrás de la gota, la luz que la atraviesa deja un reflejo verde en lo que tenga detrás
    dd = np.hypot(C.xx - (bx + 0.8), C.yy - (by + 1.2))
    C.tinte(~g & (dd < r + 2.4) & (dd > r - 0.5) & (C.yy > by - 0.5) & (C.xx > bx - r * 0.5), BABA[1], 0.3)
    I = C.I_esfera(bx - 0.4 * r, by - 0.5 * r, r * 1.25, r * 1.35, spec=0.7, brillo=10)
    I = I * 0.7 + 0.28                                                             # baba translúcida: la luz la atraviesa
    I = np.where(C.yy < by - r * 0.6, I * 0.8 + 0.12, I)                           # el hilo, fino
    C.pieza(g, C.color(np.clip(I, 0, 1), BABA, dither=0), perfil=BABA[6])
    C.px([(bx - r * 0.45, by - r * 0.35)], "#ffffff")                              # brillo
    C.px([(bx - r * 0.65, by + r * 0.45)], BABA[1])                                # luz rebotada abajo, a la izquierda
    C.px([(x - 0.2, y + L * 0.3)], BABA[0])                                        # el hilo brilla por su lado de la luz


def seta_en(C, cx, base, e, rnd, somb=SOMBRERO, grietas=1.0, alto=1.0, tierra=None, brillo_dx=0.0, gotas=None):
    """Una seta con el pie en (cx, base), a escala e. Devuelve sus máscaras y el rango de piezas que la forman."""
    i0 = len(C.piezas)
    P = lambda x, y: (cx + x * e, base + y * e)
    h = alto
    # ---- la sombra del sombrero sobre la tierra (la luz viene de arriba a la izquierda: cae a la derecha del pie)
    if tierra is not None:
        sx, sy = P(7, -1.5)
        ds = np.hypot((C.xx - sx) / (31 * e), (C.yy - sy) / (4.2 * e))
        sel = tierra & (ds < 1.25) & (C.dueno >= 0) & ((C.dueno < getattr(C, "n_suelo", 0)) | (C.dueno == 10 ** 6))
        C.rgb[sel] = (C.rgb[sel] * (0.5 + 0.5 * np.clip((ds[sel] - 0.55) / 0.7, 0, 1))[:, None]).astype(np.uint8)
    # ---- láminas: la cara de abajo del sombrero, vista desde abajo, entre el canto de delante y el de detrás
    lam_pts = [(-34.4, -37.6), (-30, -40.2), (-22, -43.2), (-12, -45.4), (0, -46.2), (12, -45.4), (22, -43.2), (30, -40.2), (34.4, -37.6),
               (30.5, -35.4), (22, -33.8), (11, -32.8), (0, -32.4), (-11, -32.8), (-22, -33.8), (-30.5, -35.4)]
    lam = C.poly(curva([P(x, y) for x, y in lam_pts], 8))
    gx, gy = P(0, -39.0)                                                           # donde convergen: el arranque del pie
    ang = np.arctan2((C.yy - gy) * 4.2, C.xx - gx)
    rr = np.clip(np.hypot((C.xx - gx) / (34 * e), (C.yy - gy) / (6 * e)), 0, 1)
    raya = np.sin(ang * 34)
    col_y = np.where(lam, C.yy, np.nan)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        ytop = np.nanmin(col_y, axis=0); ybot = np.nanmax(col_y, axis=0)
    fv = np.clip((C.yy - ytop) / np.maximum(1, ybot - ytop), 0, 1)                 # 0 junto al canto de delante, 1 en el de detrás
    I = 0.2 + 0.32 * fv + 0.22 * rr ** 1.2 - 0.26 * (raya < -0.3) + 0.18 * ((raya > 0.7) & (fv > 0.2))
    I = I - 0.14 * np.clip((C.xx - gx) / (34 * e), 0, 1) - 0.12 * (fv < 0.2)       # bajo el canto de delante, lo más hondo
    C.pieza(lam, C.color(np.clip(np.nan_to_num(I), 0, 1), LAMINA, dither=0.2), perfil=LAMINA[7])
    canto_det = lam & ~np.roll(lam, -1, 0)                                         # el canto de detrás, con su grosor
    C.rgb[canto_det] = rgb(somb[5]); C.rgb[lam & np.roll(canto_det, -1, 0)] = rgb(somb[7])
    # ---- pie: columna que se ensancha hacia la base, carne fibrosa; arranca de las láminas
    pie_pts = [P(-8.6, -37.6), P(0, -39.6), P(8.8, -37.6), P(8.4, -32), P(8, -24), P(9.6, -14), P(13, -6), P(12.2, 1),
               P(-11.6, 1), P(-12.4, -6), P(-8.8, -14), P(-7.4, -24), P(-7.9, -32)]
    pie = C.poly(curva(pie_pts, 8))
    Ip = I_columna(C, pie, spec=0.12)
    C.pieza(pie, C.color(Ip, PIE, dither=0.35), perfil=PIE[8])
    for k in range(int(34 * e)):                                                  # fibras a lo largo del pie
        x0 = rnd.uniform(-8, 8); y0 = rnd.uniform(-36, -4); L = rnd.uniform(3, 8)
        x1 = x0 * (1 + L * 0.012)
        c = PIE[1] if x0 < -2 else (PIE[4] if x0 > 3 else PIE[3])
        C.trazo([P(x0, y0), P(x1, y0 + L)], c, solo=pie)
    pb = pie & (C.yy > P(0, -12)[1])                                              # la base, manchada de tierra y magulladuras
    fb = np.clip((C.yy - P(0, -12)[1]) / (12 * e), 0, 1)[pb] * 0.45
    C.rgb[pb] = (C.rgb[pb] * (1 - fb[:, None]) + np.array(rgb("#7a5838")) * fb[:, None]).astype(np.uint8)
    for k in range(int(8 * e)):                                                   # granitos de tierra pegados
        C.px([P(rnd.uniform(-10, 10), rnd.uniform(-6, 0))], rnd.choice([TIERRA_H[4], TIERRA_H[6]]))
    ys0 = P(0, -39)[1]; ys1 = P(0, -24)[1]                                         # la sombra que echa el sombrero sobre el pie
    f = np.clip((C.yy - ys0) / (ys1 - ys0), 0, 1)
    sel = pie & (C.yy < ys1)
    C.rgb[sel] = (C.rgb[sel] * (0.42 + 0.58 * f[sel])[:, None]).astype(np.uint8)
    # ---- anillo: membrana que cuelga del pie, con pliegues que se abren hacia abajo y el borde rasgado
    ay = -20.5
    an_pts = [P(x, ay - 3.0 + 0.9 * (1 - (x / 8.0) ** 2)) for x in np.linspace(-7.7, 8.1, 5)]
    an_pts += [P(10.4, ay - 0.4), P(12.6, ay + 2.6)]
    xs_b = np.linspace(12.4, -12.0, 12)
    for k, x in enumerate(xs_b):
        y = ay + 3.8 + 1.4 * (1 - (x / 12.3) ** 2) + (0.9 if k % 3 == 1 else 0) + rnd.uniform(-0.4, 0.6)   # festón irregular
        an_pts.append(P(x, y))
        if k == 3: an_pts += [P(x - 0.5, y - 2.4), P(x - 1.2, y - 0.2)]          # un desgarrón que sube
        if k == 8: an_pts += [P(x - 0.4, y + 1.8)]                                 # un jirón que cuelga más
    an_pts += [P(-12.2, ay + 2.4), P(-10.0, ay - 0.6)]
    an = C.poly(curva(an_pts, 5))
    ytp = P(0, ay - 3.0)[1]; vf = np.clip((C.yy - ytp) / (8 * e), 0, 1)
    t = np.clip((C.xx - cx - 0.3 * e) / ((8.0 + 4.4 * vf) * e), -1, 1)
    u = (C.xx - cx) / (1 + 0.55 * vf)                                              # los pliegues se abren en abanico
    pl = np.sin(2 * math.pi * u / (3.6 * e) + 0.7) * 0.6 + np.sin(2 * math.pi * u / (6.1 * e) + 2.1) * 0.3
    Ia = C._I(t + pl * vf ** 0.5, -0.1 + 0.45 * vf, np.sqrt(np.clip(1 - t * t, 0.05, 1)), spec=0.12)
    Ia = Ia - 0.18 * (pl < -0.45) * vf                                             # el fondo de cada pliegue
    C.pieza(an, C.color(np.clip(Ia, 0, 1), PIE, dither=0.3), perfil=PIE[7])
    C.trazo([P(-7.4, ay - 2.6), P(-4, ay - 2.1), P(1, ay - 2.0)], PIE[0], solo=an)  # canto de arriba, plegado, a la luz
    C.rgb[an & ~np.roll(an, -1, 0)] = rgb(PIE[6])                                  # el filo rasgado, fino y en sombra
    C.oscurece(an & (C.yy < P(0, ay - 1.2)[1]) & (C.xx > cx + 2 * e), 0.82)
    for k in range(1, 5):                                                          # sombra de contacto del anillo sobre el pie
        sh = np.roll(np.roll(an, k, 0), (k + 1) // 2, 1)
        sel = pie & ~an & sh
        C.rgb[sel] = (C.rgb[sel] * (0.5 + k * 0.11)).astype(np.uint8)
    # ---- ojos en la sombra, bajo el sombrero: cada uno en su cuenca, iris de ámbar, pupila, brillo y párpados
    brillos = []
    rx = max(1.9, 2.5 * e); ry = max(1.8, 2.3 * e)
    for d in (-1, 1):
        ex, ey = P(d * 4.4, -30.4)
        dd = np.hypot((C.xx - ex) / (rx + 1.7 * e), (C.yy - ey + 0.4 * e) / (ry + 1.6 * e))
        sel = pie & (dd < 1)                                                       # la cuenca: la carne se hunde y oscurece
        C.rgb[sel] = (C.rgb[sel] * (0.3 + 0.7 * dd[sel] ** 1.6)[:, None]).astype(np.uint8)
        C.tinte(C.elipse(ex, ey + 0.8 * e, rx * 2.3, ry * 2.2) & pie & ~C.elipse(ex, ey, rx * 1.2, ry * 1.2) & (C.yy > ey), "#d07a20", 0.2)
        C.pieza(C.elipse(ex, ey, rx + 0.5, ry + 0.4), plano_color(C, "#1c100a"))
        di = np.sqrt(((C.xx - ex) / rx) ** 2 + ((C.yy - ey) / ry) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(IRIS): col[di >= k / len(IRIS)] = rgb(c)
        C.pieza(C.elipse(ex, ey, rx, ry), col)
        C.pieza(C.elipse(ex + d * 0.2 * e, ey + 0.3 * e, max(0.6, rx * 0.32), ry * 0.66), plano_color(C, "#1a0804"))
        brillos.append((ex - rx * 0.45, ey - ry * 0.1))
        # párpado de arriba: pliegue grueso de carne, caído hacia dentro (mirada torva), con su sombra sobre el ojo
        lid = C.poly(curva([(ex - d * (rx + 1.3 * e), ey - ry * 0.35), (ex - d * rx * 0.2, ey - ry - 1.6 * e), (ex + d * (rx + 1.2 * e), ey - ry * 0.95 - 0.4 * e),
                            (ex + d * (rx + 0.6 * e), ey - ry * 0.15), (ex, ey - ry * 0.55), (ex - d * (rx + 0.5 * e), ey - ry * 0.25)], 6))
        Il = np.clip(C.I_borde(lid, spec=0.1) * 0.6 + 0.12 - (C.yy - (ey - ry)) * 0.06, 0, 1)
        C.pieza(lid, C.color(Il, PIE), perfil=PIE[8])
        C.trazo([(ex - d * rx * 0.9, ey - ry * 0.95 - 0.6 * e), (ex - d * rx * 0.1, ey - ry - 1.0 * e)], PIE[2], solo=lid)   # el canto del párpado coge luz
        lo = C.poly(curva([(ex - rx - 0.5 * e, ey + ry * 0.45), (ex, ey + ry + 0.8 * e), (ex + rx + 0.5 * e, ey + ry * 0.45), (ex, ey + ry * 0.92)], 6))
        C.pieza(lo, C.color(np.clip(C.I_borde(lo) * 0.45 + 0.14, 0, 1), PIE), perfil=PIE[8])
    C.px(brillos, "#ffffff")
    C.trazo([P(0, -33.6), P(0.2, -29.6)], PIE[4], solo=pie)                       # el caballete de carne entre las cuencas
    # ---- sombrero: cúpula ancha, húmeda y algo brillante, con el borde enrollado hacia abajo
    sp = [(-35.6, -38.6), (-36.4, -43), (-34.8, -50), (-31, -57), (-24.5, -64.5), (-13, -71), (0, -73.5), (12, -72), (23.5, -66.5), (31, -58),
          (35, -50), (36.4, -43), (35.8, -38.6), (34.2, -36.9), (30, -39.4), (22, -42.4), (12, -44.6), (0, -45.3), (-12, -44.6), (-22, -42.4), (-30, -39.4), (-34.2, -36.9)]
    sp = [(x, y if y > -45 else -44 + (y + 44) * h) for x, y in sp]
    cap = C.poly(curva([P(x, y) for x, y in sp], 10))
    Ic = C.I_esfera(*P(-5 + brillo_dx, -55), 40 * e, 31 * e * h, spec=0.38, brillo=9)
    C.pieza(cap, C.color(np.clip(Ic, 0, 1), somb, dither=0.4), perfil=somb[7])
    # el canto: el borde se enrolla hacia abajo y se ve su grosor (labio claro arriba, vuelta oscura debajo)
    zona_b = cap & (C.yy > P(0, -48)[1])
    b1 = zona_b & ~np.roll(cap, -1, 0)
    b2 = zona_b & np.roll(cap, -1, 0) & ~np.roll(cap, -2, 0)
    b3 = zona_b & np.roll(cap, -2, 0) & ~np.roll(cap, -3, 0)
    b4 = zona_b & np.roll(cap, -3, 0) & ~np.roll(cap, -4, 0)
    izq = np.clip(1 - (C.xx - cx + 30 * e) / (70 * e), 0, 1)                        # más luz cuanto más a la izquierda
    C.rgb[b1] = (C.rgb[b1] * 0.62).astype(np.uint8)
    C.rgb[b2] = (C.rgb[b2] * (0.85 + 0.2 * izq[b2])[:, None]).clip(0, 255).astype(np.uint8)
    C.rgb[b3] = (C.rgb[b3] * (1.08 + 0.3 * izq[b3])[:, None]).clip(0, 255).astype(np.uint8)
    C.rgb[b4] = (C.rgb[b4] * 0.82).astype(np.uint8)                                 # el surco por encima del labio
    # cutícula agrietada: placas con la arista de arriba clara y, en las grietas, la carne pálida
    if grietas > 0:
        n = int(30 * grietas)
        semillas = []
        dentro_c = C.elipse(*P(0, -50), 31 * e, 24 * e * h)
        for _ in range(4000):                                                      # semillas separadas: placas de tamaño parecido
            if len(semillas) >= n: break
            x, y = rnd.uniform(-30, 30), rnd.uniform(-74, -47)
            q = P(x, y * h + (1 - h) * -44)
            if 0 <= int(q[1]) < C.h and 0 <= int(q[0]) < C.w and dentro_c[int(q[1]), int(q[0])] and all(math.hypot(q[0] - a, q[1] - b) > 6.2 * e for a, b in semillas):
                semillas.append(q)
        n = len(semillas); S = np.array(semillas)
        wx = C.xx + np.sin(C.yy * 1.3 + C.xx * 0.4) * 0.9; wy = C.yy + np.sin(C.xx * 1.1) * 0.7   # grietas que serpentean
        dd = np.sqrt((wx[..., None] - S[:, 0]) ** 2 + (wy[..., None] - S[:, 1]) ** 2)
        ds = np.sort(dd, axis=2); cel = np.argmin(dd, axis=2)
        zona = cap & ndimage.binary_erosion(cap, iterations=int(3 * e) + 1) & (C.yy < P(0, -48)[1])
        grieta = zona & ((ds[..., 1] - ds[..., 0]) < 0.75)
        abomb = np.clip((ds[..., 1] - ds[..., 0]) / (5 * e), 0, 1)
        C.rgb[zona & ~grieta] = C.color(np.clip(Ic * (0.8 + 0.25 * abomb), 0, 1), somb, dither=0.4)[zona & ~grieta]
        for k in range(n):                                                         # cada placa, un poco distinta
            C.tinte(zona & (cel == k) & ~grieta, rnd.choice([somb[1], somb[5], somb[3]]), rnd.uniform(0.04, 0.14))
        sombra = zona & np.roll(grieta, -1, 0) & ~grieta                          # canto de abajo de la placa de encima
        arista = zona & np.roll(grieta, 1, 0) & ~grieta
        C.oscurece(sombra, 0.72)
        C.rgb[arista] = (C.rgb[arista] * 1.2).clip(0, 255).astype(np.uint8)
        C.rgb[grieta] = C.color(np.clip(Ic * 0.85, 0, 1), CARNE, dither=0.2)[grieta]
    # brillo húmedo y escamitas claras
    ys, xs = np.where(cap & (C.yy < P(0, -50)[1]))
    for _ in range(int(18 * e)):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([somb[0], somb[1], CARNE[1]]))
    bx = brillo_dx
    C.trazo([P(-21 + bx, -44 - 18 * h), P(-15 + bx, -44 - 23 * h), P(-8 + bx, -44 - 25.5 * h)], somb[0], solo=cap)
    C.px([P(-24 + bx, -44 - 14 * h), P(-25 + bx, -44 - 12 * h)], somb[0])
    # ---- babas que gotean del canto
    for (x, L) in (gotas if gotas is not None else [(-24, 4.5), (13, 3.6), (32.5, 5.5)]):
        X = P(x, 0)[0]; col = int(X)
        ys_ = np.where((cap | lam)[:, col])[0] if x * x > 30 * 30 else np.where(cap[:, col])[0]
        gota(C, X, ys_.max() + 0.6, L * e * 0.8 + 1.8, e, rnd)
    return {"pie": pie, "cap": cap, "lam": lam, "i0": i0, "i1": len(C.piezas)}


def collar(C, cx, base, e, rnd):
    """La tierra que se amontona contra el pie y lo tapa: el pie se hunde en el montículo."""
    P = lambda x, y: (cx + x * e, base + y * e)
    pts = [P(-17, 3.5)]
    for x in np.linspace(-15, 16, 9):
        pts.append(P(x, -2.2 + 2.6 * (abs(x) / 16) ** 2 + rnd.uniform(-0.8, 0.5)))
    pts += [P(18, 3.6), P(8, 6), P(-8, 6)]
    m = C.poly(curva(pts, 5))
    I = C.I_borde(m, R=3.5, spec=0.05) * 0.6 + C.I_esfera(*P(-5, -3), 20 * e, 7 * e) * 0.4
    I = I - 0.22 * np.clip((C.xx - cx) / (16 * e), 0, 1)                           # a la derecha, la sombra del sombrero
    C.pieza(m, C.color(np.clip(I, 0, 1), TIERRA_H, dither=0.4), perfil=TIERRA_H[6])
    ys, xs = np.where(m & ndimage.binary_erosion(m))
    for _ in range(int(9 * e)):                                                    # terrones y grumos del collar
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]; r = rnd.uniform(1.0, 1.8)
        C.pieza(C.elipse(x, y, r * 1.3, r) & m, C.color(C.I_esfera(x - 0.4, y - 0.5, r * 1.3, r, spec=0.1), TIERRA_H, dither=0.2), perfil=TIERRA_H[6])
    return m


def esporas(C, pts):
    for x, y in pts:
        C.px([(x, y)], "#e8d8a8"); C.px([(x + 1, y + 1)], "#9a8458")


def seta():
    C = Comp(96, 100); rnd = random.Random(114)
    cx, base = 47, 90
    tierra = suelo(C, cx, base, 44, rnd, [(cx, 4.5, 24)], ry=7.5)
    micelio(C, cx, base, 1.0, rnd)
    seta_en(C, cx, base, 1.0, rnd, tierra=tierra)
    collar(C, cx, base, 1.0, rnd)                                                  # el pie se hunde en la tierra
    musgo(C, cx - 22, base + 1.5, 7, rnd); musgo(C, cx + 25, base + 1.5, 6, rnd)
    for x, y in [(9, base + 3), (cx - 17, base + 2), (cx + 18, base + 1.6), (85, base + 3), (cx + 3, base + 3.4)]:
        mata(C, x, y, rnd)
    esporas(C, [(6, 38), (88, 30), (80, 12), (14, 18), (90, 58), (4, 64)])
    return C


def velo(C, cap, libre, cx, cy, rx, ry, rnd, n):
    """Restos del velo de la seta joven: copos blancos rotos pegados a la cutícula, con su grosor y su sombra."""
    hechos = 0; puestos = []
    for _ in range(600):
        if hechos >= n: break
        x, y = cx + rnd.uniform(-rx, rx), cy + rnd.uniform(-ry, ry)
        if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1 or not libre[int(y), int(x)]: continue
        if any(math.hypot(x - a, y - b) < 5 for a, b in puestos): continue
        puestos.append((x, y))
        r = rnd.uniform(1.6, 2.7); pts = [(x + r * math.cos(a) * rnd.uniform(0.6, 1.15), y + r * 0.75 * math.sin(a) * rnd.uniform(0.6, 1.15)) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        m = C.poly(pts) & cap
        if m.sum() < 2: continue
        C.oscurece(np.roll(np.roll(m, 1, 0), 1, 1) & ~m & cap, 0.7)               # sombra del copo sobre el sombrero
        C.rgb[m] = C.color(np.clip(C.I_esfera(x - 0.6, y - 0.7, r * 1.3, r, spec=0.1) * 0.9 + 0.1, 0, 1), VELO, dither=0.2)[m]
        C.rgb[m & ~np.roll(m, -1, 0)] = rgb(VELO[4])                          # el canto del copo, levantado
        hechos += 1


def cortina(C, cap, cx, x0, x1, rnd):
    """Jirones del velo que aún cuelgan del canto de la seta joven."""
    for x in np.arange(x0, x1, 1.6):
        col = int(x); ys = np.where(cap[:, col])[0]
        if not len(ys): continue
        y = ys.max() + 0.5; L = rnd.uniform(1.0, 3.2)
        C.pieza(C.capsula((x, y - 0.5), (x + rnd.uniform(-0.4, 0.4), y + L), 0.75, 0.45),
                plano_color(C, VELO[1] if x < cx else VELO[3]), perfil=VELO[5])


def rocio(C, cap, pts):
    """Gotitas de agua sobre la cutícula: lente oscura abajo, brillo arriba y su sombra."""
    for x, y in pts:
        if not cap[int(y), int(x)]: continue
        C.oscurece(C.elipse(x + 1.0, y + 1.0, 1.4, 1.0) & cap, 0.7)
        C.pieza(C.elipse(x, y, 1.4, 1.2) & cap, C.color(np.clip(1 - C.I_esfera(x - 0.4, y - 0.4, 1.4, 1.2), 0, 1), AGUA, dither=0))
        C.px([(x - 0.5, y - 0.5)], "#ffffff")


def corro():
    """Tres setas del mismo micelio: la grande delante; detrás, dos más jóvenes, del mismo pardo con las sombras más vinosas,
    menos agrietadas y con los restos blancos del velo encima."""
    C = Comp(128, 100); rnd = random.Random(440)
    tierra = suelo(C, 64, 90, 62, rnd, [(31, 3.6, 16), (64, 4.5, 20), (98, 3.4, 14)], ry=7.5)
    micelio(C, 64, 91, 1.0, rnd, hacia=[(98, 90), (31, 91), (8, 93), (120, 92)])
    d = seta_en(C, 98, 89, 0.72, rnd, somb=SOMB_JOVEN, grietas=0.3, alto=1.12, tierra=tierra, brillo_dx=9, gotas=[(30, 3)])
    i = seta_en(C, 31, 90, 0.8, rnd, somb=SOMB_JOVEN, grietas=0.5, alto=1.06, tierra=tierra, gotas=[(-28, 3.5)])
    c = seta_en(C, 64, 91, 1.0, rnd, tierra=tierra, gotas=[(-24, 4.5), (13, 3.6), (32.5, 5.0)])
    # el sombrero grande tapa la luz al de la derecha: su lado pegado al grande queda en sombra
    dist = ndimage.distance_transform_edt(~c["cap"])
    der = (C.dueno >= d["i0"]) & (C.dueno < d["i1"]) & d["cap"] & ~c["cap"]
    sel = der & (dist < 9)
    C.rgb[sel] = (C.rgb[sel] * (0.45 + 0.55 * (dist[sel] / 9) ** 0.8)[:, None]).astype(np.uint8)
    izq = (C.dueno >= i["i0"]) & (C.dueno < i["i1"]) & i["cap"] & ~c["cap"]
    sel = izq & (dist < 4)
    C.rgb[sel] = (C.rgb[sel] * (0.7 + 0.3 * dist[sel] / 4)[:, None]).astype(np.uint8)
    # lo que distingue a las jóvenes: los copos blancos del velo, y en la de la izquierda, rocío
    zona = lambda s_: s_["cap"] & ndimage.binary_erosion(s_["cap"], iterations=2) & ~ndimage.binary_dilation(c["cap"], iterations=3) & (C.dueno >= s_["i0"]) & (C.dueno < s_["i1"])
    velo(C, d["cap"], zona(d), 106, 89 - 56 * 0.72, 15, 10, rnd, 6)
    velo(C, i["cap"], zona(i), 24, 90 - 56 * 0.8, 17, 11, rnd, 6)
    rocio(C, zona(i), [(14, 49), (21, 42), (33, 37), (11, 43)])
    collar(C, 98, 89, 0.72, rnd); collar(C, 31, 90, 0.8, rnd); collar(C, 64, 91, 1.0, rnd)     # cada pie se hunde en la tierra
    musgo(C, 47, 93, 6, rnd); musgo(C, 84, 92.5, 5, rnd); musgo(C, 10, 93.5, 5, rnd)
    for x, y in [(5, 94), (17, 93), (44, 93.5), (80, 93), (116, 93.5), (60, 95)]:
        mata(C, x, y, rnd)
    esporas(C, [(4, 28), (122, 20), (110, 6), (12, 10), (62, 4), (124, 48), (2, 54)])
    return C


GUIONES = {"B_SETA": seta, "V_SETAS": corro}
