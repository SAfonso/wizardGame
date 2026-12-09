# Variantes de familia: el mismo dibujo con otro material (otra paleta y algún detalle encima),
# y grupos hechos con varios del mismo dibujo. Así lo pide el documento: un dibujo base, varios materiales.
import rutas
import numpy as np, random, math, colorsys
from PIL import Image
from arte import Lienzo, rgb, calido, fuego, INK, dibujo, linea, barra
from villanos_det import R
import villanos_tipos as VT
import villanos_base2 as VB
from scipy import ndimage

P = str(rutas.SPRITES_1X) + "/"
R.update({
    "cobre": ["#ffd8b0", "#f0a070", "#c86a40", "#94462a", "#62281a", "#3a160e"],
    "cienaga": ["#c8d0a0", "#9aa878", "#6e7e56", "#4c5a3c", "#323e28", "#1e2618"],
    "anguila_r": ["#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c", "#102a54"],
    "chispa_m": ["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"],
    "hollin_m": ["#a8a0b4", "#7a7090", "#574e6a", "#3c3550", "#29243a"],
    "rosa": ["#ffe0f0", "#ffb0d8", "#e878b4", "#b8488a", "#7a2a5c"],
})


def cargar(k):
    return np.array(Image.open(P + k + ".png").convert("RGBA"))


def hsv(a):
    f = a[..., :3].astype(float) / 255
    mx, mn = f.max(2), f.min(2); d = mx - mn + 1e-9
    h = np.where(mx == f[..., 0], ((f[..., 1] - f[..., 2]) / d) % 6, np.where(mx == f[..., 1], (f[..., 2] - f[..., 0]) / d + 2, (f[..., 0] - f[..., 1]) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-9), 0)
    return h, s, mx


def recolor(a, reglas):
    """reglas: [(máscara, rampa de claro a oscuro)]. Cada zona se repinta por su brillo, sin tocar la tinta."""
    a = a.copy()
    tinta = np.all(a[..., :3] == INK, axis=2)
    lum = (a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11)
    for m, ramp in reglas:
        m = m & (a[..., 3] > 0) & ~tinta
        if not m.any(): continue
        lo, hi = np.percentile(lum[m], 2), np.percentile(lum[m], 98)
        t = np.clip((lum - lo) / max(1, hi - lo), 0, 1)
        cols = np.array([rgb(c) for c in ramp])
        idx = np.clip(np.round((1 - t) * (len(ramp) - 1)), 0, len(ramp) - 1).astype(int)
        a[m, :3] = cols[idx[m]]
    return a


def lienzo_de(a):
    L = Lienzo(a.shape[1], a.shape[0]); L.img = a.copy(); return L


def zonas(a):
    h, s, v = hsv(a)
    return {"azul": (h > 170) & (h < 250) & (s > 0.25), "gris": s < 0.22, "violeta": (h >= 250) & (h < 300) & (s > 0.15),
            "verde": (h > 70) & (h < 160) & (s > 0.25), "calido": ((h < 60) | (h > 330)) & (s > 0.3), "todo": a[..., 3] > 0}


# ---------------------------------------------------------------- recoloreados
def murcielago_brasas():
    a = cargar("T08"); z = zonas(a)
    a = recolor(a, [(z["azul"] | (z["gris"] & (hsv(a)[2] > 0.8)), R["brasa"]), (z["violeta"], R["carbon"])])
    L = lienzo_de(a)
    for x, y, c in [(12, 40, "#ffb43c"), (50, 42, "#f2701f"), (30, 44, "#ffe27a"), (8, 30, "#cc3a1a"), (56, 28, "#ffb43c")]:
        L.pon([(x, y)], c)
    return L


def murcielago_hojalata():
    a = cargar("T08"); z = zonas(a)
    a = recolor(a, [(z["azul"] | (z["gris"] & (hsv(a)[2] > 0.8)), R["hojalata"]), (z["violeta"], R["hierro"])])
    L = lienzo_de(a)
    ys, xs = np.where(L.img[..., 3] > 0)
    rnd = random.Random(46)
    for _ in range(14):                                                             # remaches
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if not np.all(L.img[y, x, :3] == INK): L.pon([(x, y)], "#ffffff")
    return L


def cubito():
    a = cargar("T05"); z = zonas(a)
    a = recolor(a, [(z["todo"], R["hielo"])])
    L = lienzo_de(a)
    m = L.img[..., 3] > 0
    top = m & ~np.roll(m, 1, 0)                                                     # nieve encima del borde de arriba
    for y, x in zip(*np.where(top)):
        if y > 0 and x % 3: L.pon([(x, y - 1)], "#ffffff")
    for x in range(14, 52, 7):                                                     # carámbanos abajo
        col = np.where(m[:, x])[0]
        if len(col): yb = col.max(); L.pon([(x, yb + 1), (x, yb + 2)], "#9bdcff"); L.pon([(x, yb + 3)], "#d8f4ff")
    return L


def escarabajo(material):
    a = cargar("T12"); z = zonas(a)
    ramp = R["cristal"] if material == "cristal" else R["hielo"]
    a = recolor(a, [(z["gris"] | z["azul"], ramp)])
    L = lienzo_de(a)
    if material == "hielo":
        m = L.img[..., 3] > 0; top = m & ~np.roll(m, 1, 0)
        for y, x in zip(*np.where(top)):
            if y > 0 and (x * 7) % 5 < 3: L.pon([(x, y - 1)], "#ffffff")
    else:
        for x, y in [(20, 20), (21, 19), (36, 22), (44, 26)]: L.pon([(x, y)], "#ffffff")
    return L


def limo_cienaga():
    a = cargar("T06"); z = zonas(a)
    a = recolor(a, [(z["verde"] | z["gris"], R["cienaga"])])
    L = lienzo_de(a)
    for x, y in [(20, 30), (40, 36), (30, 20)]: L.pon([(x, y), (x + 1, y)], "#7e5a36")   # barro y ramitas dentro
    linea(L, [(34, 40), (40, 38)], "#583418")
    return L


def cazo_cobre():
    a = cargar("T07"); z = zonas(a)
    h, s, v = hsv(a)
    a = recolor(a, [(z["gris"] & (v > 0.18), R["cobre"])])
    L = lienzo_de(a)
    for x, y in [(18, 34), (40, 30), (30, 40), (46, 36)]: L.pon([(x, y), (x + 1, y)], "#4aa08a")   # verdín
    return L


def sapo(material):
    a = cargar("C30"); z = zonas(a)
    if material == "gelatina":
        h, s_, v = hsv(a); ojo = (h > 40) & (h < 65) & (s_ > 0.6) & (v > 0.7)
        a = recolor(a, [(z["todo"] & ~ojo, R["gelatina"])])
        L = lienzo_de(a)
        corona = L.poly([(22, 6), (24, 0), (27, 4), (32, -1), (37, 4), (40, 0), (42, 6)]) | L.rect(22, 5, 42, 8)
        L.capa(L.volumen(corona & (L.yy >= 0), R["oro"], plano=1.5, dither=0.2))
        for x in (27, 32, 37): L.pon([(x, 6)], "#cc3a1a")
        for x, y in [(16, 24), (17, 23), (18, 22)]: L.pon([(x, y)], "#f4ffe0")
        return L
    # brasas: carbón con grietas de fuego y el buche al rojo
    a = recolor(a, [(z["gris"] | z["verde"] | z["violeta"] | (z["calido"] & (hsv(a)[2] < 0.75)), R["carbon"])])
    L = lienzo_de(a)
    m = L.img[..., 3] > 0
    buche = L.elipse(32, 38, 15, 11) & m & ~np.all(L.img[..., :3] == INK, axis=2)
    L.img[buche, :3] = (L.img[buche, :3] * 0.5 + np.array(rgb("#cc3a1a")) * 0.5).astype(np.uint8)
    br = np.zeros(m.shape, bool)
    for pts in [[(14, 30), (18, 34), (16, 38)], [(46, 24), (48, 30)], [(24, 18), (28, 22)], [(40, 44), (44, 46)], [(20, 44), (24, 46)]]:
        for p, q in zip(pts, pts[1:]): br |= barra(L, p, q, 1.6)
    br &= m
    calido(L, m, br, "#f2701f", alcance=3, fuerza=0.45); L.img[br, :3] = rgb("#ffb43c")
    for x, y in [(20, 6), (44, 4), (32, 2)]: L.pon([(x, y)], "#ffb43c")
    return L


def canon(material):
    a = cargar("C28"); z = zonas(a)
    h, s, v = hsv(a)
    ramp = R["hielo"] if material == "hielo" else R["cristal"]
    a = recolor(a, [(z["todo"] & ~z["calido"] & (v > 0.1), ramp)])
    L = lienzo_de(a)
    if material == "hielo":
        for x, y, r in [(58, 51, 2.4), (62, 51, 2.4), (60, 47.5, 2.4), (6, 31, 2.6)]:       # bolas de nieve
            L.capa(L.volumen(L.elipse(x, y, r, r), ["#ffffff", "#e8f4ff", "#b8d8f0", "#88a8c8"], dither=0.2))
        for x in range(10, 56, 6): L.pon([(x, 18), (x + 1, 18)], "#ffffff")
    else:
        for x, y in [(20, 22), (21, 21), (34, 28), (44, 34)]: L.pon([(x, y)], "#ffffff")
    return L


def caracol_hojalata():
    a = cargar("C29"); z = zonas(a)
    h, s, v = hsv(a)
    concha = (z["azul"] | (z["gris"] & (v > 0.85))) & (np.mgrid[0:a.shape[0], 0:a.shape[1]][0] < 41) & (np.mgrid[0:a.shape[0], 0:a.shape[1]][1] > 17)
    a = recolor(a, [(concha, R["hojalata"])])
    L = lienzo_de(a)
    for x, y in [(30, 14), (44, 12), (50, 26), (26, 30), (40, 34)]: L.pon([(x, y)], "#ffffff"); L.pon([(x + 1, y + 1)], "#3a4256")
    return L


def bandido_arena():
    a = cargar("T11"); z = zonas(a)
    h, s, v = hsv(a)
    a = recolor(a, [(z["todo"] & ~z["calido"], ["#fff4cc", "#f0d896", "#d8b86c", "#b8944e", "#927036", "#6a4e26", "#3e2c14"])])
    L = lienzo_de(a)
    rnd = random.Random(54)
    for _ in range(18):
        x, y = rnd.randint(0, 59), rnd.randint(40, 65)
        if L.img[y, x, 3] == 0: L.pon([(x, y)], rnd.choice(["#d8b86c", "#b8944e"]))
    return L


def ojo_presumido():
    L = VB.ojo_volador()
    a = L.img; z = zonas(a)
    a = recolor(a, [(z["violeta"] & (np.abs(np.mgrid[0:48, 0:64][1] - 32) > 12), R["rosa"])])
    L.img = a
    for x0 in range(22, 43, 3):                                                     # pestañas largas y rizadas
        L.pon([(x0, 15), (x0 - 1, 13), (x0 - 1, 12)], "#17121f")
    for x, y in [(10, 32), (54, 30), (32, 2)]: L.pon([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#ffe0f0")
    return L


def anguila_relampago():
    L = VB.anguila(R["anguila_r"], "#ffffff")
    for x0, y0 in [(36, 20), (50, 20), (28, 10)]:
        linea(L, [(x0, y0), (x0 + 3, y0 - 3), (x0 + 1, y0 - 4), (x0 + 4, y0 - 8)], "#ffe27a")
    return L


def medusa_chispas():
    L = VB.medusa(R["chispa_m"], "#ffffff")
    for x0, y0 in [(4, 20), (46, 14), (10, 44), (42, 50)]:
        linea(L, [(x0, y0), (x0 + 2, y0 - 2), (x0 + 1, y0 - 3), (x0 + 3, y0 - 5)], "#d8f4ff")
    return L


def ciclope_hondero():
    L = VB.ciclope()
    # tapa el cayado con aire y le pone una honda que gira sobre la cabeza
    caya = (L.xx >= 44) & (L.xx <= 56) & (L.yy <= 36)
    L.img[caya] = 0
    linea(L, [(46, 38), (49, 30), (52, 24), (54, 18)], "#7c5a36")
    L.capa(L.volumen(L.elipse(54, 16, 3, 2.4), R["saco"], dither=0.1))
    L.capa(L.volumen(L.elipse(54, 15, 1.6, 1.4), R["piedra"], dither=0.1))
    for x, y in [(50, 8), (55, 6), (44, 10)]: L.pon([(x, y)], "#a29eb0")             # trazas del giro
    # piedras para tirar a sus pies
    for x, y in [(6, 60), (10, 61), (8, 57)]: L.capa(L.volumen(L.elipse(x, y, 2, 1.6), R["piedra"], dither=0.1))
    return L


# ---------------------------------------------------------------- vigías (familia de la ascua)
def vigia(material):
    L = Lienzo(64, 52); rnd = random.Random(260)
    loma = L.poly([(0, 52), (0, 44), (10, 39), (24, 36), (40, 36), (54, 39), (64, 43), (64, 52)])
    m, col = L.volumen(loma, R["loma"], plano=1.5, dither=0.5); L.capa((m, col))
    for _ in range(40):
        x, y = rnd.randint(2, 61), rnd.randint(38, 50)
        if m[y, x] and m[min(51, y + 1), x]: L.pon([(x, y)], rnd.choice(["#7a8a5a", "#6a7a4c", "#2a3024"]))
    ramp = {"gelatina": R["gelatina"], "hielo": R["hielo"], "piedra": R["piedra"]}[material]
    cuerpo = L.poly([(19, 38), (17, 30), (20, 22), (27, 17), (36, 16), (43, 20), (47, 28), (46, 36), (42, 39), (24, 40)])
    L.capa(L.volumen(cuerpo, ramp, dither=0.45))
    ojos = {"gelatina": ("#102408", "#d8ffa0"), "hielo": ("#1e4f8c", "#ffffff"), "piedra": ("#28241e", "#d8e080")}[material]
    for x0 in (26, 35):
        dibujo(L, x0, 26, ["kkkkk", "kowok", ".kkk."], {"k": "#17121f", "o": ojos[0], "w": ojos[1]})
    if material == "gelatina":
        for x, y in [(22, 22), (23, 21), (24, 20)]: L.pon([(x, y)], "#f4ffe0")
        for x, y in [(30, 33), (38, 30)]: L.capa(L.volumen(L.elipse(x, y, 1.4, 1.4), R["gelatina"][1:4]), contorno=None)
        L.capa(L.volumen(L.elipse(32, 40.5, 14, 1.4), R["gelatina"][2:]), contorno=None)
    elif material == "hielo":
        for pts in [[(22, 24), (25, 20)], [(40, 22), (43, 27)]]: linea(L, pts, "#ffffff")
        for x in (24, 30, 38, 42): L.pon([(x, 40), (x, 41)], "#9bdcff")
    else:
        for pts in [[(24, 22), (28, 28), (27, 33)], [(40, 24), (38, 30)]]: linea(L, pts, "#2a2838")
        for _ in range(12):
            x, y = rnd.randint(18, 46), rnd.randint(17, 38)
            if cuerpo[y, x]: L.pon([(x, y)], rnd.choice(R["musgo"]))
    return L


# ---------------------------------------------------------------- enjambres sin chispas (avispas, moscas)
def enjambre(material):
    L = Lienzo(64, 52); rnd = random.Random(340)
    bichos = [(13, 13, 1.0), (40, 10, 1.15), (24, 26, 1.3), (49, 27, 1.1), (10, 40, 0.95), (34, 41, 1.15), (54, 45, 0.85)]
    for x, y, s in sorted(bichos, key=lambda b: b[2]):
        VT.luciernaga(L, x, y, s * 1.7, rnd)
    a = L.img; z = zonas(a)
    ramp = R["laton"] if material == "laton" else R["hollin_m"]
    a = recolor(a, [(z["azul"], ramp)])
    if material == "laton":                                                         # franjas de avispa y un engranaje en el abdomen
        h, s, v = hsv(a); amar = (h > 25) & (h < 60) & (s > 0.4)
        franja = amar & (np.mgrid[0:52, 0:64][1] % 3 == 0)
        a[franja, :3] = rgb("#3a220a")
    L.img = a
    if material == "hollin":
        for x, y in [(6, 24), (60, 16), (30, 4), (20, 48), (46, 34)]:
            L.capa(L.volumen(L.elipse(x, y, 2.4, 1.8), R["hollin_m"], dither=0.3), contorno=None)
    return L


# ---------------------------------------------------------------- grupos
def corro_setas():
    L = Lienzo(64, 50); rnd = random.Random(440)
    tierra = L.elipse(32, 48.5, 30, 2.6)
    L.capa(L.volumen(tierra, R["tierra"], dither=0.4))
    for cx, base, e in [(46, 47, 0.72), (16, 47, 0.8), (32, 48, 1.0)]:
        VB.seta(L, cx, base, e, rnd)
    for x, y in [(4, 30), (60, 22), (54, 8), (8, 14)]: L.pon([(x, y)], "#d8c090")
    return L


def topos():
    L = Lienzo(64, 50)
    for cx, base, e in [(46, 40, 0.62), (18, 43, 0.68), (34, 49, 0.82)]:
        VB.topo(L, cx, base, e)
    return L


def tropa():
    base = Image.open(P + "T04.png").convert("RGBA")
    L = Lienzo(64, 56)
    o = Image.fromarray(L.img, "RGBA")
    for x, y, e in [(30, 2, 0.5), (2, 8, 0.55), (22, 14, 0.62)]:
        im = base.resize((round(base.width * e), round(base.height * e)), Image.NEAREST)
        o.alpha_composite(im, (x, y))
    L.img = np.array(o)
    return L


VARIANTES = {"V_MURC_BRASAS": murcielago_brasas, "V_MURC_HOJALATA": murcielago_hojalata, "V_CUBITO": cubito,
             "V_ESC_CRISTAL": lambda: escarabajo("cristal"), "V_ESC_HIELO": lambda: escarabajo("hielo"), "V_LIMO": limo_cienaga,
             "V_CAZO_COBRE": cazo_cobre, "V_SAPO_GEL": lambda: sapo("gelatina"), "V_SAPO_BRASAS": lambda: sapo("brasas"),
             "V_CANON_HIELO": lambda: canon("hielo"), "V_CANON_CRISTAL": lambda: canon("cristal"), "V_CARACOL_HOJ": caracol_hojalata,
             "V_BANDIDO_ARENA": bandido_arena, "V_OJO_PRESUMIDO": ojo_presumido, "V_ANGUILA_R": anguila_relampago,
             "V_MEDUSA_CH": medusa_chispas, "V_CICLOPE_HONDA": ciclope_hondero, "V_VIGIA_GEL": lambda: vigia("gelatina"),
             "V_VIGIA_HIELO": lambda: vigia("hielo"), "V_VIGIA_PIEDRA": lambda: vigia("piedra"), "V_AVISPAS": lambda: enjambre("laton"),
             "V_MOSCAS": lambda: enjambre("hollin"), "V_SETAS": corro_setas, "V_TOPOS": topos, "V_TROPA": tropa}

if __name__ == "__main__":
    import sys
    sel = sys.argv[1:] or list(VARIANTES)
    for k in sel:
        im = VARIANTES[k]().png(); im.save(rutas.sprite_1x(k))
