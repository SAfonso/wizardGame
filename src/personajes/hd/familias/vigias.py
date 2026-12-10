# Familia de los vigías (128x104): una mole quieta al fondo, sobre una loma lejana, que mira de lejos.
# Un solo dibujo (loma, guijarros, silueta de bultos, la red de grietas y los ojos medio cerrados) y,
# encima, el material de cada uno:
#   C26            Ascua vigía: carbón agrietado con brasa viva en las grietas, ceniza arriba y llamitas.
#   V_VIGIA_GEL    Gota vigía: la misma mole hecha gelatina verde, translúcida, con burbujas y charquito.
#   V_VIGIA_PIEDRA Piedra vigía: la misma mole hecha roca, con las grietas frías, poros y musgo.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, lengua, plano_color, MUSGO

W, H = 128, 104
OJOS = [(55, 55, 1), (74, 55, -1)]                                       # (x, y, lado): -1 el de la derecha
MASAS = [(64, 58, 29, 21), (52, 46, 14, 11), (73, 43, 14, 10.5), (44, 66, 11.5, 12), (84, 64, 11, 13), (62, 72, 25, 8.5)]
BASE = 80                                                                 # donde la mole se apoya en la hierba

LOMA = tonos(["#a2ae70", "#7c8a52", "#5e6c40", "#465232", "#323a26", "#20261a", "#14180f"], 10)
HIERBA_C = ["#b4c080", "#94a462", "#7a8a52"]
HIERBA_O = ["#4a5634", "#3e4a2c", "#323c24"]
GUIJ = tonos(["#c8c0b4", "#9c968c", "#76726c", "#56525a", "#3a3842", "#24222c"], 8)

CARB = tonos(["#8a7e8c", "#625668", "#463c4e", "#30283a", "#201a28", "#120e18", "#0a070e"], 10)
CENIZA = ["#e4dcd8", "#c4b8b8", "#9c9098"]
BRASA = ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#e04a1a", "#b8261a", "#7a1410"]

GEL = tonos(["#f0ffc8", "#c0f078", "#8ad450", "#60b034", "#408a26", "#28601a", "#163a10"], 10)

PIEDRA = tonos(["#e0dacc", "#b8b0a0", "#928a7c", "#6e6862", "#504c54", "#36333e", "#22202a"], 10)
LIQUEN = ["#e0dca0", "#c0bc78", "#8e8c58"]


# ---------------------------------------------------------------- lo común: loma, guijarros, silueta, grietas
def brizna(C, x, y, h, lean, claro, oscuro, solo=None):
    """Una brizna de hierba: base en sombra, punta con luz, algo curvada."""
    pts = [(x, y), (x + lean * 0.4, y - h * 0.55), (x + lean, y - h)]
    n = max(2, int(h))
    for k in range(n + 1):
        t = k / n
        px_ = x + lean * t * t * 0.9 + lean * 0.1 * t; py_ = y - h * t
        c = oscuro if t < 0.45 else claro
        if solo is None or (0 <= int(py_) < C.h and 0 <= int(px_) < C.w and solo[int(py_), int(px_)]):
            C.px([(px_, py_)], c)


def mata(C, x, y, rnd, n=4, alto=5, solo=None, lejos=1.0):
    """Mata de briznas que se abre en abanico; las de la izquierda reciben la luz."""
    for k in range(n):
        lean = (k - (n - 1) / 2) * rnd.uniform(1.0, 1.8)
        h = alto * rnd.uniform(0.6, 1.0) * lejos
        claro = HIERBA_C[0] if lean < 0 else rnd.choice(HIERBA_C[1:])
        brizna(C, x + k * 0.8 - n * 0.4, y, h, lean, claro, rnd.choice(HIERBA_O), solo)


def loma(C, rnd):
    """Loma lejana: hierba apagada por la distancia, con matas y dos guijarros."""
    m = C.poly(curva([(-4, 92), (12, 83), (34, 77), (64, 75), (92, 77), (116, 83), (132, 90), (132, 108), (-4, 108)], 10))
    I = C.I_esfera(58, 112, 86, 40, spec=0.05) * 0.8 + C.I_borde(m) * 0.25
    C.pieza(m, C.color(np.clip(I, 0, 1), LOMA, dither=0.5), perfil=LOMA[9])
    # textura: motas de hierba más clara arriba, más oscura abajo
    ys, xs = np.where(m)
    for _ in range(70):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        C.px([(x, y)], rnd.choice([LOMA[1], LOMA[2]] if y < 90 else [LOMA[4], LOMA[3]]))
    for _ in range(34):                                                    # matitas cortas por toda la loma
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if y > 80 and m[min(C.h - 1, y + 2), x]: mata(C, x, y, rnd, n=rnd.choice((2, 3)), alto=rnd.uniform(2, 3.2))
    # guijarros: cada uno con su volumen, su brillo, una grieta y la sombra en la hierba
    for gx, gy, rx, ry in [(16, 89, 6.5, 4.6), (111, 87, 5, 3.8)]:
        C.oscurece(C.elipse(gx + 2, gy + ry * 0.8, rx + 1.5, 1.8) & m, 0.7)
        g = C.poly(curva([(gx - rx, gy + ry * 0.6), (gx - rx * 0.8, gy - ry * 0.4), (gx - rx * 0.1, gy - ry), (gx + rx * 0.7, gy - ry * 0.7), (gx + rx, gy + ry * 0.2), (gx + rx * 0.5, gy + ry)], 8))
        C.pieza(g, C.color(C.I_esfera(gx - 1, gy - 1, rx, ry, spec=0.35), GUIJ, dither=0.2), perfil=GUIJ[7])
        C.px([(gx - rx * 0.5, gy - ry * 0.5), (gx - rx * 0.5 + 1, gy - ry * 0.6)], "#ece6dc")
        C.trazo([(gx + 1, gy - ry * 0.6), (gx + 2, gy), (gx + 1, gy + 1)], GUIJ[6], solo=g)
        for dx in (-rx * 0.7, rx * 0.2, rx * 0.8): mata(C, gx + dx, gy + ry + 0.5, rnd, n=3, alto=3.5)
    # matas sueltas por la loma (las de arriba asoman por el borde)
    for x, y, n, a in [(6, 88, 4, 5), (26, 81, 3, 4), (40, 79, 4, 4.5), (96, 80, 3, 4), (120, 87, 4, 5), (30, 96, 5, 5), (56, 100, 4, 5),
                       (84, 98, 5, 5), (118, 100, 4, 4.5), (8, 101, 3, 4), (72, 92, 3, 4), (46, 90, 3, 3.5)]:
        mata(C, x, y, rnd, n=n, alto=a)
    return m


def silueta(C):
    m, I = union_I(C, MASAS, spec=0.12, mezcla=0.45)
    m &= C.yy <= BASE + 0.5
    return m, I


def celdas(C, m, semilla, n=26, paso=10.5):
    """Red de grietas sobre la mole: celdas irregulares (Voronoi con el plano ondulado), una por cada ojo."""
    rs = np.random.RandomState(semilla)
    wx = ndimage.gaussian_filter(rs.randn(C.h, C.w), 3.2); wy = ndimage.gaussian_filter(rs.randn(C.h, C.w), 3.2)
    wx *= 2.6 / (wx.std() + 1e-9); wy *= 2.6 / (wy.std() + 1e-9)
    X, Y = C.xx + wx, C.yy + wy
    rnd = random.Random(semilla)
    S = [(x, y) for x, y, _ in OJOS]
    for y in np.arange(30, BASE + 4, paso * 0.85):
        for x in np.arange(30 + (len(S) % 2) * paso * 0.4, 100, paso):
            px_, py_ = x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3)
            if 0 <= int(py_) < C.h and m[int(py_), int(px_)] and all(math.hypot(px_ - a, py_ - b) > paso * 0.75 for a, b in S):
                S.append((px_, py_))
    S = np.array(S, float)
    d = np.sqrt((X[..., None] - S[:, 0]) ** 2 + (Y[..., None] - S[:, 1]) ** 2)
    ds = np.sort(d, axis=2)
    cel = np.argmin(d, axis=2)
    grosor = ndimage.gaussian_filter(rs.randn(C.h, C.w), 4); grosor = 1 + 0.45 * grosor / (grosor.std() + 1e-9)
    sep = (ds[..., 1] - ds[..., 0]) / np.clip(grosor, 0.5, 1.6)           # unas grietas más anchas que otras
    return cel, sep, S


def ojo_vigia(C, cuerpo, x, y, lado, hueco, iris, pupila, parpado, brillo="#fffbe8", hondo=0.55):
    """Ojo medio cerrado de vigía: cuenca en sombra, hueco, iris con degradado, pupila, brillo y dos párpados con grosor."""
    rx, ry = 5.2, 3.9
    C.oscurece(C.elipse(x, y + 0.6, rx + 3, ry + 2.6) & cuerpo, hondo + 0.2)
    C.oscurece(C.elipse(x, y + 0.6, rx + 1.8, ry + 1.5) & cuerpo, hondo / (hondo + 0.2))
    C.pieza(C.elipse(x, y + 0.4, rx + 0.4, ry + 0.3), plano_color(C, hueco))
    di = np.sqrt(((C.xx - x - 0.4) / (rx - 0.6)) ** 2 + ((C.yy - y - 0.6) / (ry - 0.2)) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(iris): col[di >= k / len(iris)] = rgb(c)
    C.pieza(C.elipse(x + 0.4, y + 0.6, rx - 0.6, ry - 0.2), col)
    C.pieza(C.elipse(x + 0.6, y + 0.9, 1.0, 2.3), plano_color(C, pupila))
    C.px([(x - 1.8, y + 0.4), (x - 1.8, y + 1.4)], brillo)
    # párpado de arriba: grueso y caído, tapa medio ojo (mira sin ganas de moverse)
    sup = C.poly(curva([(x - lado * (rx + 2.2), y + 0.8), (x - lado * (rx * 0.2), y - ry - 1.8), (x + lado * (rx + 2.4), y - 1.4),
                        (x + lado * (rx + 1.2), y - 0.4), (x, y - 1.2), (x - lado * (rx + 0.6), y + 1.0)], 8))
    C.pieza(sup, C.color(C.I_borde(sup, spec=0.25) * 0.9 + 0.05, parpado), perfil=parpado[-1])
    C.trazo([(x - lado * (rx + 0.4), y + 0.4), (x, y - 1.4), (x + lado * (rx + 0.8), y - 1.0)], parpado[-2], solo=sup)   # canto que pisa el ojo
    inf = C.poly(curva([(x - lado * (rx + 1), y + 2), (x, y + ry + 1.6), (x + lado * (rx + 1.4), y + 1.4), (x + lado * rx, y + 2.6), (x, y + ry + 0.4)], 8))
    C.pieza(inf, C.color(C.I_borde(inf, spec=0.2) * 0.8, parpado), perfil=parpado[-1])
    return sup | inf


def fuego(C, lenguas, base, chispas=()):
    """Corona de fuego de una pieza: lenguas de panza redonda y punta que se retuerce, unidas;
    el color sale del calor (más hondo y más bajo, más claro), así las lenguas se funden en un solo fuego."""
    m = np.zeros((C.h, C.w), bool)
    for x, y, w, h, lean, rizo in lenguas:
        ctrl = [(x - w, y + 3), (x - w * 1.08, y - h * 0.18), (x - w * 0.78 + lean * 0.2, y - h * 0.42), (x - w * 0.3 + lean * 0.55 + rizo, y - h * 0.7),
                (x + lean, y - h), (x + w * 0.1 + lean * 0.7 - rizo * 0.6, y - h * 0.74), (x + w * 0.5 + lean * 0.4, y - h * 0.5),
                (x + w * 0.98 + lean * 0.12, y - h * 0.22), (x + w, y + 3)]
        m |= C.poly(curva(ctrl, 10))
    dt = ndimage.gaussian_filter(ndimage.distance_transform_edt(m), 0.8)
    alto = np.clip((base - C.yy) / 30, 0, 1)
    calor = np.clip(dt / 4.6, 0, 1) * (1 - alto * 0.7) + np.clip(1 - alto * 2.2, 0, 1) * 0.2 + 0.12
    calor = calor + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.16
    pal = ["#6a1210", "#a8201a", "#d8401a", "#f27a22", "#ffad38", "#ffd860", "#fff4b0"]
    idx = np.clip((np.clip(calor, 0, 1) * (len(pal) - 0.01)).astype(int), 0, len(pal) - 1)
    C.pieza(m, np.array([rgb(c) for c in pal])[idx].astype(np.uint8))
    for x, y, r, lean in chispas:                                         # lenguas sueltas que se escapan: borde naranja, corazón amarillo
        g = C.poly(curva([(x - r, y), (x - r * 0.5, y - r * 1.4), (x + lean, y - r * 3), (x + r * 0.7, y - r * 1.2), (x + r, y + r * 0.2), (x, y + r)], 8))
        col = np.zeros((C.h, C.w, 3), np.uint8); col[...] = rgb("#f27a22")
        col[ndimage.binary_erosion(g)] = rgb("#ffd860"); col[C.elipse(x, y, r * 0.5, r * 0.6) & g] = rgb("#fff4b0")
        C.pieza(g, col)
    return m


def contacto(C, cuerpo, piso, f=0.62):
    """Sombra de la mole en la hierba: más fuerte justo debajo y hacia la derecha."""
    sombra = C.elipse(68, BASE + 1.5, 31, 4) & piso & ~cuerpo
    C.oscurece(sombra, f)
    C.oscurece(C.elipse(70, BASE + 1, 24, 2.4) & piso & ~cuerpo, 0.8)


def pie_de_hierba(C, rnd, cuerpo):
    """Briznas por delante de la base: la mole está posada en la hierba, no pegada encima."""
    for x in np.arange(37, 92, 3.4):
        y = BASE + 1.5 + rnd.uniform(-0.5, 1)
        mata(C, x + rnd.uniform(-1, 1), y, rnd, n=rnd.choice((2, 3)), alto=rnd.uniform(3, 5))


# ---------------------------------------------------------------- C26 ascua vigía
def ascua():
    C = Comp(W, H); rnd = random.Random(26)
    piso = loma(C, rnd)
    # el calor de la ascua tiñe la hierba de debajo
    halo = C.elipse(64, BASE, 38, 7) & piso
    d = np.clip(1 - np.sqrt(((C.xx - 64) / 38) ** 2 + ((C.yy - BASE) / 7) ** 2), 0, 1) ** 1.5
    C.rgb[halo] = (C.rgb[halo] * (1 - 0.45 * d[halo, None]) + np.array(rgb("#e05a1c")) * 0.45 * d[halo, None]).astype(np.uint8)
    # llamitas: salen de dentro de las grietas de arriba, así que se pintan antes y la mole tapa su raíz
    fuego(C, [(47, 43, 4.5, 12, -3, 1.0), (56, 40, 6, 22, -4.5, 2.2), (68, 37, 7.5, 31, 2, -2.6), (80, 39, 6, 20, 4.5, -1.8), (86, 41, 4, 10, 3, 1.0)],
          38, chispas=[(60, 13, 1.8, -1.5), (81, 16, 1.5, 1.5)])
    cuerpo, I = silueta(C)
    cel, sep, S = celdas(C, cuerpo, 26)
    # carbón: cada terrón algo abombado, con brillo de antracita
    abomb = np.clip(sep / 7, 0, 1)
    Ic = np.clip(I * (0.66 + 0.4 * abomb), 0, 1)
    C.pieza(cuerpo, C.color(Ic, CARB, dither=0.4), perfil=CARB[9])
    # aristas altas de los terrones con luz; las bajas en sombra
    junta = cuerpo & (sep < 1.5)
    arriba = cuerpo & ~junta & ndimage.binary_dilation(junta) & np.roll(junta, 1, 0) & (C.xx < 84)
    C.rgb[arriba] = rgb(CARB[1])
    # grietas: la brasa sale más viva cuanto más abajo y más adentro (el corazón de la ascua)
    calor = np.clip((C.yy - 40) / 36, 0, 1) * 0.75 + 0.25 - np.clip(np.sqrt(((C.xx - 64) / 30) ** 2 + ((C.yy - 62) / 22) ** 2) - 0.6, 0, 1) * 0.5
    caliente = junta & (calor > 0.32)
    fria = junta & ~caliente
    C.rgb[fria] = rgb(CARB[8])
    C.rgb[cuerpo & ~junta & np.roll(fria, 1, 0) & ~np.roll(fria, -1, 0)] = rgb(CARB[2])  # labio de abajo de la grieta, con luz
    C.rgb[fria & ndimage.binary_erosion(fria | ~cuerpo) & (C.yy > 44)] = rgb("#5a1a14")   # rescoldo apagado en el fondo
    dist = ndimage.distance_transform_edt(~caliente)
    hal = cuerpo & (dist < 5) & ~junta
    f = (np.clip(1 - dist / 5, 0, 1) * np.clip(calor, 0, 1))[hal] * 0.75
    C.rgb[hal] = (C.rgb[hal] * (1 - f[:, None]) + np.array(rgb("#d0461c")) * f[:, None]).astype(np.uint8)
    nuc = ndimage.binary_erosion(caliente | ~cuerpo) & caliente
    pal = np.array([rgb(c) for c in BRASA])
    v = np.clip(calor * 5.2 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.8, 0, 6)
    i_borde = np.clip(6 - np.round(v).astype(int), 2, 6)
    C.rgb[caliente] = pal[i_borde[caliente]]
    C.rgb[nuc] = pal[np.clip(i_borde[nuc] - 2, 0, 6)]
    # brasa que asoma por abajo: el borde que pisa la hierba arde un poco
    bajo = cuerpo & (C.yy > BASE - 3) & ~ndimage.binary_erosion(cuerpo, iterations=2)
    C.tinte(bajo, "#e04a1a", 0.55)
    C.tinte(cuerpo & (C.yy > BASE - 7) & ~bajo, "#b8261a", 0.22)
    # las llamas iluminan la parte de arriba
    luz_ll = cuerpo & C.elipse(66, 38, 20, 7)
    C.tinte(luz_ll, "#ff9a2a", 0.14)
    # ceniza blanca en los bordes altos de la izquierda (la parte que mira a la luz)
    ys, xs = np.where(cuerpo & ~junta & (C.yy < 54))
    for _ in range(90):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        lado = (x - 64) / 30 + (y - 38) / 20
        if rnd.random() > 0.35 + lado * 0.5: C.px([(x, y)], rnd.choice(CENIZA))
    # poros del carbón y motas brillantes de antracita
    ys, xs = np.where(cuerpo & ~junta & (C.yy > 46))
    for _ in range(60):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([CARB[6], CARB[7]]))
    for _ in range(14):
        k = rnd.randrange(len(xs))
        if ys[k] < 64 and xs[k] < 70: C.px([(xs[k], ys[k])], CARB[0])
    # ojos: rendijas de brasa viva bajo párpados de carbón con ceniza
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#2a0806", ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#c8401a", "#7a1a10"], "#3a0a06",
                      CARB[:9], brillo="#ffffff")
        C.trazo([(x - 4, y - 4), (x + 1, y - 5.2)], CENIZA[1], solo=p)
        C.tinte(C.elipse(x, y + 4.5, 6, 2.4) & cuerpo & ~p, "#f27a22", 0.3)                # el ojo alumbra la mejilla
    contacto(C, cuerpo, piso, 0.8)
    pie_de_hierba(C, rnd, cuerpo)
    # chispas que suben, alguna con estela, y un hilo de humo
    for x, y, c in [(60, 8, "#ffad38"), (74, 3, "#ffd860"), (50, 14, "#f27a22"), (84, 12, "#ffad38"), (68, 1, "#e04a1a"),
                    (56, 4, "#ffd860"), (90, 20, "#f27a22"), (44, 22, "#e04a1a")]:
        C.px([(x, y)], c)
    for x, y in [(74, 3), (60, 8)]: C.px([(x + 0.5, y + 1.5)], "#b8261a")
    for k, (x, y) in enumerate([(80, 26), (81, 22), (80, 18), (82, 15), (83, 11)]): C.px([(x, y)], "#4a4050" if k % 2 else "#5c5262")
    return C


# ---------------------------------------------------------------- V_VIGIA_GEL gota vigía
def gota():
    C = Comp(W, H); rnd = random.Random(39)
    piso = loma(C, rnd)
    detras = C.rgb.copy()                                                  # lo que se verá a través de la gelatina
    # charquito brillante que se escurre por la hierba, por debajo de la gota
    charco = C.poly(curva([(32, BASE + 0.5), (40, BASE - 1), (88, BASE - 1), (97, BASE + 1), (90, BASE + 3.2), (64, BASE + 3.8), (38, BASE + 3)], 8))
    Ich = np.clip(0.62 - np.clip((C.yy - BASE) / 4, 0, 1) * 0.3 + C.I_esfera(52, BASE - 3, 40, 8, spec=0.5) * 0.15, 0, 1)
    C.pieza(charco, C.color(Ich, GEL[1:], dither=0.2), perfil=GEL[9])
    cuerpo, I = silueta(C)
    cel, sep, S = celdas(C, cuerpo, 39)
    # gelatina: los bultos se ablandan; el centro es denso y el borde deja pasar la luz
    dt = ndimage.distance_transform_edt(cuerpo)
    borde = np.clip(1 - dt / 9, 0, 1)
    contra = np.clip(((C.xx - 64) / 30 + (C.yy - 58) / 22) * 0.5, 0, 1)    # luz que atraviesa por abajo a la derecha
    Ig = np.clip(I * 0.62 + 0.08 + borde * contra * 0.38 - np.clip(1 - borde * 1.6, 0, 1) * 0.12, 0, 1)
    C.pieza(cuerpo, C.color(Ig, GEL, dither=0.18), perfil=GEL[9])
    # a través de la base se ve la hierba de detrás, verdosa
    trans = cuerpo & (C.yy > 72)
    t = np.clip((C.yy - 72) / 9, 0, 1)[trans] * 0.35
    verde = np.array(rgb(GEL[4]), float)
    C.rgb[trans] = (C.rgb[trans] * (1 - t[:, None]) + (detras[trans] * 0.5 + verde * 0.5) * t[:, None]).astype(np.uint8)
    # las grietas de la familia, aquí son pliegues blandos: surcos apenas más densos donde los bultos se juntan
    surco = cuerpo & (sep < 1.0) & (dt > 5) & (C.yy < 72) & (C.yy > 60)
    C.oscurece(surco, 0.93)
    # burbujas atrapadas, cada una con su borde claro y su brillo
    for x, y, r in [(46, 62, 2.6), (86, 50, 2), (78, 70, 2.8), (62, 40, 1.6), (40, 72, 1.6), (90, 64, 1.4), (68, 66, 1.2), (52, 48, 1.2)]:
        b = C.elipse(x, y, r, r) & cuerpo
        C.rgb[b] = rgb(GEL[3])
        C.rgb[b & ~ndimage.binary_erosion(b)] = rgb(GEL[1])
        C.rgb[b & C.elipse(x + r * 0.3, y + r * 0.3, r * 0.6, r * 0.6) & ~ndimage.binary_erosion(b)] = rgb(GEL[6])
        C.px([(x - r * 0.45, y - r * 0.45)], "#fbffe8")
    # una brizna tragada, vista a través del verde
    C.trazo([(70, 74), (73, 69), (74, 65)], "#5a7a30", solo=cuerpo)
    # ojos dentro de la gelatina: cuenca más densa, iris verde claro, párpados de gelatina
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#0e2408", ["#f4ffd0", "#d8ff90", "#a8e050", "#5a9a28", "#24500e"], "#06120a",
                      GEL[:9], brillo="#ffffff", hondo=0.62)
        C.px([(x - 3, y - 3.6), (x - 2, y - 4)], "#fbffe8")                        # brillo húmedo del párpado
    # brillos especulares nítidos arriba a la izquierda, siguiendo los bultos
    C.trazo(curva([(41, 58), (42, 50), (47, 41), (55, 37)], 6, cerrada=False), "#fbffe8", solo=cuerpo)
    C.trazo(curva([(43, 59), (44, 52), (48, 45)], 6, cerrada=False), GEL[1], solo=cuerpo)
    C.trazo(curva([(65, 34), (71, 33), (77, 34)], 6, cerrada=False), "#fbffe8", solo=cuerpo)
    C.trazo(curva([(37, 66), (36, 71)], 4, cerrada=False), GEL[1], solo=cuerpo)
    C.trazo(curva([(91, 56), (93, 63), (92, 71)], 6, cerrada=False), GEL[2], solo=cuerpo)      # luz rebotada en el canto
    for x, y in [(49, 39), (36, 62), (80, 36)]: C.px([(x, y)], "#fbffe8")
    # un goterón que resbala por la derecha y otro que ya cayó al charco
    gote = C.poly(curva([(91, 66), (94, 66), (94.6, 73), (93, 76.5), (91.4, 73)], 6))
    C.pieza(gote, C.color(C.I_esfera(92.4, 71, 2.4, 5, spec=0.6), GEL[1:], dither=0.1), perfil=GEL[8])
    C.px([(92, 68)], "#fbffe8")
    contacto(C, cuerpo | charco, piso, 0.7)
    for x in (30, 98): mata(C, x, BASE + 3, rnd, n=3, alto=4)                         # la hierba asoma por los lados del charco
    C.trazo(curva([(42, BASE - 0.4), (60, BASE - 1), (84, BASE - 0.6)], 6, cerrada=False), GEL[0], solo=charco)   # brillo del charco
    for x, y in [(30, BASE + 1), (99, BASE + 2)]:                                       # gotitas sueltas en la hierba
        g = C.elipse(x, y, 1.6, 1.3)
        C.pieza(g, C.color(C.I_esfera(x - 0.4, y - 0.4, 1.6, 1.3, spec=0.6), GEL[1:], dither=0), perfil=GEL[9])
    return C


# ---------------------------------------------------------------- V_VIGIA_PIEDRA piedra vigía
def piedra():
    C = Comp(W, H); rnd = random.Random(45)
    piso = loma(C, rnd)
    cuerpo, I = silueta(C)
    cel, sep, S = celdas(C, cuerpo, 45, paso=12)
    # roca: las celdas de la familia son aquí caras talladas por el tiempo, cada una con su inclinación
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    rr = random.Random(450)
    for k in range(len(S)):
        sx, sy = S[k]
        bx, by = (sx - 64) / 34, (sy - 58) / 26
        nx[cel == k] = bx * 0.9 + rr.uniform(-0.35, 0.35); ny[cel == k] = by * 0.9 + rr.uniform(-0.35, 0.35)
    If = C._I(nx, ny, np.ones_like(nx) * 0.95, spec=0.08)
    Ip = np.clip(If * 0.5 + I * 0.6 - 0.04, 0, 1)
    C.pieza(cuerpo, C.color(Ip, PIEDRA, dither=0.4), perfil=PIEDRA[9])
    # aristas: claras las de arriba, en sombra las de abajo; algunas son grietas hondas
    junta = cuerpo & (sep < 1.3)
    C.rgb[junta & (C.yy < 60)] = rgb(PIEDRA[2]); C.rgb[junta & (C.yy >= 60)] = rgb(PIEDRA[6])
    arriba = cuerpo & ~junta & ndimage.binary_dilation(junta) & np.roll(junta, 1, 0)
    C.rgb[arriba] = rgb(PIEDRA[1])
    calor = np.clip((C.yy - 40) / 36, 0, 1) * 0.75 + 0.25 - np.clip(np.sqrt(((C.xx - 64) / 30) ** 2 + ((C.yy - 62) / 22) ** 2) - 0.6, 0, 1) * 0.5
    honda = junta & (calor > 0.5)                                                   # donde la ascua tendría la brasa, la piedra se ha partido
    C.rgb[honda] = rgb("#16141a")
    luz_bajo = cuerpo & ~junta & np.roll(honda, 1, 0) & ~np.roll(honda, -1, 0)
    C.rgb[luz_bajo] = rgb(PIEDRA[3])
    # poros, motas de mineral y desconchones
    ys, xs = np.where(cuerpo & ~junta)
    for _ in range(150):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([PIEDRA[7], PIEDRA[8], PIEDRA[6], PIEDRA[7]]))
    for _ in range(24):
        k = rnd.randrange(len(xs))
        if ys[k] < 62: C.px([(xs[k], ys[k])], rnd.choice([PIEDRA[0], "#c8c4d4"]))
    for x, y in [(42, 62), (86, 58), (60, 74)]:                                     # desconchón: hueco con borde de luz arriba
        C.oscurece(C.elipse(x, y, 2.6, 1.6) & cuerpo, 0.7)
        C.trazo([(x - 2, y - 1.6), (x + 2, y - 1.6)], PIEDRA[1], solo=cuerpo)
    # líquenes en la cara de la luz
    for x, y, r in [(46, 52, 2.2), (40, 66, 1.8), (58, 44, 1.6), (88, 70, 1.6)]:
        l = C.elipse(x, y, r * 1.3, r) & cuerpo
        C.rgb[l] = rgb(LIQUEN[1]); C.rgb[l & ~ndimage.binary_erosion(l)] = rgb(LIQUEN[2])
        C.px([(x - 0.5, y - 0.5)], LIQUEN[0])
    # musgo arriba, donde la ascua tiene las llamas: matas de hebras con luz y sombra, y musgo bajando por las grietas
    tapa = cuerpo & ~ndimage.binary_erosion(cuerpo, iterations=4) & (C.yy < 46) & (C.xx > 44) & (C.xx < 88)
    ys, xs = np.where(tapa)
    for _ in range(70):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        m_ = C.elipse(x, y, rnd.uniform(1.8, 2.8), rnd.uniform(1.4, 2))
        C.pieza(m_, C.color(C.I_esfera(x - 0.5, y - 0.6, 2.4, 1.8, spec=0.1), MUSGO, dither=0.3), perfil=MUSGO[6])
    for k in range(22):
        x = rnd.uniform(48, 84); y = 36 + abs(x - 66) * 0.2 + rnd.uniform(-2, 1)
        a = -math.pi / 2 + rnd.uniform(-0.7, 0.7)
        C.trazo([(x, y), (x + math.cos(a) * 2.5, y + math.sin(a) * 2.5)], MUSGO[rnd.choice((0, 1, 2))])
    ys, xs = np.where(honda & (C.yy < 66))
    for _ in range(26):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k]), (xs[k] + 1, ys[k])], rnd.choice(MUSGO[1:4]))
    # ojos: hondos bajo cejas de roca, con un brillo de lumbre vieja
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#141210", ["#f4f6c8", "#e0e690", "#b8c060", "#7a8236", "#3e4418"], "#0c0c08",
                      PIEDRA[:9], brillo="#ffffff", hondo=0.5)
        C.trazo([(x - lado * 5.5, y - 5.4), (x, y - 6.6), (x + lado * 5, y - 5.8)], PIEDRA[1], solo=cuerpo & ~p)   # arista de la ceja
    contacto(C, cuerpo, piso, 0.62)
    pie_de_hierba(C, rnd, cuerpo)
    return C


GUIONES = {"C26": ascua, "V_VIGIA_GEL": gota, "V_VIGIA_PIEDRA": piedra}
