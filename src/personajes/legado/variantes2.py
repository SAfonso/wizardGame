# Variantes de familia, segunda forma: el dibujo conserva su material y sus colores; solo se le da un matiz
# en sombras y reflejos, y se le añaden encima los detalles del nuevo material (escarcha, cristales, baba,
# grietas de brasa, remaches, verdín, arena). Sustituye a los recoloreados completos de variantes.py.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import Lienzo, rgb, calido, INK, dibujo, linea, barra
from villanos_det import R
import variantes as V0

INKA = np.array(INK)


def es_tinta(a): return np.all(a[..., :3] == INKA, axis=2)


def matiz(a, sombra, luz, fuerza=0.35, zona=None):
    """Tiñe sombras hacia 'sombra' y reflejos hacia 'luz'; los tonos medios apenas cambian."""
    a = a.copy()
    m = (a[..., 3] > 0) & ~es_tinta(a)
    if zona is not None: m &= zona
    lum = (a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11) / 255
    lo, hi = np.percentile(lum[m], 5), np.percentile(lum[m], 95)
    t = np.clip((lum - lo) / max(1e-3, hi - lo), 0, 1)
    ws = np.clip(1 - t * 1.8, 0, 1) * fuerza                                     # cuánto de sombra
    wl = np.clip((t - 0.55) * 2.2, 0, 1) * fuerza * 0.9                          # cuánto de reflejo
    S, Lc = np.array(rgb(sombra), float), np.array(rgb(luz), float)
    c = a[..., :3].astype(float)
    c = c * (1 - ws[..., None]) + S * ws[..., None]
    c = c * (1 - wl[..., None]) + Lc * wl[..., None]
    a[m, :3] = np.clip(c[m], 0, 255).astype(np.uint8)
    return a


def L_de(a):
    L = Lienzo(a.shape[1], a.shape[0]); L.img = a.copy(); return L


def masc(L): return L.img[..., 3] > 0


def bordes(m):
    arriba = m & ~np.vstack([np.zeros((1, m.shape[1]), bool), m[:-1]])
    abajo = m & ~np.vstack([m[1:], np.zeros((1, m.shape[1]), bool)])
    return arriba, abajo


# ---------------------------------------------------------------- kits de material
def escarcha(L, rnd, densidad=0.8, carambanos=7):
    m = masc(L); arriba, abajo = bordes(m)
    for y, x in zip(*np.where(arriba)):
        if rnd.random() < densidad:
            L.pon([(x, y)], "#ffffff")
            if y > 0 and rnd.random() < 0.5: L.pon([(x, y - 1)], "#d8f4ff")
            if y + 1 < L.h and m[y + 1, x] and rnd.random() < 0.6: L.pon([(x, y + 1)], "#b8e4ff")
    pts = [(x, y) for y, x in zip(*np.where(abajo)) if y < L.h - 4]
    rnd.shuffle(pts); usados = []
    for x, y in pts:
        if len(usados) >= carambanos: break
        if any(abs(x - u) < 5 for u in usados): continue
        usados.append(x); h = rnd.randint(2, 5)
        L.capa(L.volumen(L.poly([(x - 1.2, y + 0.5), (x + 1.6, y + 0.5), (x + 0.2, y + 1 + h)]), R["hielo"][:5], dither=0.1))
    ys, xs = np.where(m & ~es_tinta(L.img))
    for _ in range(len(xs) // 40):                                                 # cristalitos de escarcha
        k = rnd.randrange(len(xs)); L.pon([(xs[k], ys[k])], rnd.choice(["#ffffff", "#d8f4ff"]))


def cristales(L, rnd, sitios, ramp=None, tam=1.0):
    ramp = ramp or R["cristal"]
    for (x, y, ang) in sitios:
        for k, (da, largo, ancho) in enumerate([(0, 7, 2.2), (-0.5, 5, 1.8), (0.55, 4.5, 1.6)]):
            a = ang + da; lg = largo * tam; an = ancho * tam
            tip = (x + math.cos(a) * lg, y + math.sin(a) * lg)
            px, py = -math.sin(a) * an, math.cos(a) * an
            L.capa(L.volumen(L.poly([(x + px, y + py), (x - px, y - py), tip]), ramp, dither=0.15, plano=0.5))
            L.pon([(int(round(x + math.cos(a) * lg * 0.5 - px * 0.4)), int(round(y + math.sin(a) * lg * 0.5 - py * 0.4)))], "#ffffff")


def baba(L, rnd, ramp, gotas=6, charco=True):
    m = masc(L); arriba, abajo = bordes(m)
    for y, x in zip(*np.where(arriba)):                                            # capa de baba sobre lo de arriba
        if rnd.random() < 0.85:
            L.pon([(x, y)], ramp[1])
            if y + 1 < L.h and m[y + 1, x]: L.pon([(x, y + 1)], ramp[2])
            if rnd.random() < 0.15: L.pon([(x, y)], ramp[0])
    pts = [(x, y) for y, x in zip(*np.where(abajo)) if y < L.h - 5]
    rnd.shuffle(pts); usados = []
    for x, y in pts:                                                               # goterones colgando
        if len(usados) >= gotas: break
        if any(abs(x - u) < 6 for u in usados): continue
        usados.append(x); h = rnd.randint(2, 5)
        g = L.poly([(x - 1, y), (x + 1.5, y), (x + 1.2, y + h), (x + 0.2, y + h + 1.5), (x - 0.8, y + h)])
        L.capa(L.volumen(g, ramp[1:], dither=0.1))
        L.pon([(x, y + 1)], ramp[0])
    ys, xs = np.where(m & ~es_tinta(L.img))
    for _ in range(len(xs) // 60):                                                 # brillos de baba encima
        k = rnd.randrange(len(xs)); L.pon([(xs[k], ys[k])], ramp[0])
    if charco:
        yb = np.where(m.any(1))[0].max(); xs_ = np.where(m[yb])[0]
        cx = (xs_.min() + xs_.max()) / 2; w = (xs_.max() - xs_.min()) / 2 + 3
        L.capa(L.volumen(L.elipse(cx, min(L.h - 1.5, yb + 0.5), w, 1.4) & ~m, ramp[1:], dither=0.2), contorno=None)


def grietas_brasa(L, rnd, n=6, zona=None):
    m = masc(L) & ~es_tinta(L.img)
    if zona is not None: m &= zona
    br = np.zeros(m.shape, bool)
    ys, xs = np.where(m)
    for _ in range(n):
        k = rnd.randrange(len(xs)); x, y = float(xs[k]), float(ys[k]); a = rnd.uniform(0, 6.3)
        for _ in range(rnd.randint(5, 9)):
            nx, ny = x + math.cos(a) * 2, y + math.sin(a) * 2
            br |= barra(L, (x, y), (nx, ny), 1.3); x, y = nx, ny; a += rnd.uniform(-0.9, 0.9)
    br &= m
    calido(L, m, br, "#f2701f", alcance=3, fuerza=0.45)
    L.img[br, :3] = rgb("#ffb43c")
    nuc = br & ndimage.binary_erosion(br)
    L.img[nuc, :3] = rgb("#ffe27a")


def ascuas(L, rnd, n=6):
    for _ in range(n):
        x, y = rnd.randint(1, L.w - 2), rnd.randint(1, L.h - 2)
        if L.img[y, x, 3] == 0: L.pon([(x, y)], rnd.choice(["#ffb43c", "#f2701f", "#ffe27a", "#cc3a1a"]))


def remachado(L, rnd, n=12, claro="#ffffff", oscuro="#3a4256"):
    m = masc(L) & ~es_tinta(L.img)
    m = ndimage.binary_erosion(m, iterations=2)
    ys, xs = np.where(m); hechos = []
    for _ in range(n * 6):
        if len(hechos) >= n: break
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if any(abs(x - a) + abs(y - b) < 6 for a, b in hechos): continue
        hechos.append((x, y)); L.pon([(x, y)], claro); L.pon([(x + 1, y + 1)], oscuro)


def verdin(L, rnd, n=30):
    m = masc(L) & ~es_tinta(L.img); ys, xs = np.where(m)
    for _ in range(4):
        k = rnd.randrange(len(xs)); cx, cy = xs[k], ys[k]
        for _ in range(n // 4):
            x, y = cx + rnd.randint(-3, 3), cy + rnd.randint(-2, 2)
            if 0 <= x < L.w and 0 <= y < L.h and m[y, x]: L.pon([(x, y)], rnd.choice(["#4aa08a", "#6ac0a0", "#2e7a68"]))


def arena_pie(L, rnd):
    m = masc(L); yb = np.where(m.any(1))[0].max(); xs_ = np.where(m[yb])[0]
    cx = (xs_.min() + xs_.max()) / 2; w = (xs_.max() - xs_.min()) / 2 + 6
    duna = L.elipse(cx, yb + 1, w, 3) & (L.yy <= L.h - 1) & ~m
    L.capa(L.volumen(duna, ["#f0d896", "#d8b86c", "#b8944e", "#927036"], dither=0.4), contorno=None)
    ys, xs = np.where(m & ~es_tinta(L.img))
    for _ in range(len(xs) // 25):
        k = rnd.randrange(len(xs)); L.pon([(xs[k], ys[k])], rnd.choice(["#d8b86c", "#f0d896", "#b8944e"]))
    for _ in range(14):
        x, y = rnd.randint(0, L.w - 1), rnd.randint(L.h // 2, L.h - 1)
        if L.img[y, x, 3] == 0: L.pon([(x, y)], rnd.choice(["#d8b86c", "#b8944e"]))


def cargar(k): return np.array(Image.open(V0.P + k + ".png").convert("RGBA"))


# ---------------------------------------------------------------- variantes
def murcielago_brasas():
    a = cargar("T08"); z = V0.zonas(a)
    alas = z["azul"] | (z["gris"] & (V0.hsv(a)[2] > 0.8))
    a = matiz(a, "#4a1210", "#ffb43c", 0.75, alas)                                  # las alas de hielo, al rojo
    a = matiz(a, "#2a1014", "#cc6a3a", 0.3, ~alas)
    L = L_de(a); rnd = random.Random(19)
    grietas_brasa(L, rnd, 7, alas); ascuas(L, rnd, 9)
    return L


def murcielago_hojalata():
    a = cargar("T08"); z = V0.zonas(a)
    alas = z["azul"] | (z["gris"] & (V0.hsv(a)[2] > 0.8))
    a = matiz(a, "#3a4256", "#ffffff", 0.7, alas)
    L = L_de(a); rnd = random.Random(46)
    remachado(L, rnd, 14)
    for x0 in (14, 50): linea(L, [(x0, 8), (x0 + 2, 22)], "#566078")               # costuras de chapa
    return L


def piedra_helada():
    a0 = cargar("T05"); full = V0.recolor(a0, [(V0.zonas(a0)["todo"], R["hielo"])])
    m_ = (a0[..., 3] > 0) & ~es_tinta(a0); a = a0.copy()
    a[m_, :3] = (a0[m_, :3] * 0.45 + full[m_, :3] * 0.55).astype(np.uint8)        # piedra con el hielo por encima, a medias
    a = V0.recolor(a, [(V0.zonas(a)["verde"], R["hielo"][1:5])])                    # el musgo, helado
    L = L_de(a); rnd = random.Random(20)
    escarcha(L, rnd, 0.9, 6)
    for pts in [[(20, 22), (24, 26), (23, 30)], [(40, 20), (43, 25)]]: linea(L, pts, "#d8f4ff")
    return L


def escarabajo_cristal():
    a = matiz(cargar("T12"), "#2b1252", "#ecc8ff", 0.35)
    L = L_de(a); rnd = random.Random(22)
    cristales(L, rnd, [(20, 18, -2.2), (30, 12, -1.7), (40, 13, -1.3), (48, 20, -0.8)], tam=1.25)
    return L


def escarabajo_escarcha():
    a = matiz(cargar("T12"), "#1e3a6c", "#f4fcff", 0.4)
    L = L_de(a); escarcha(L, random.Random(49), 0.9, 6); return L


def limo_cienaga():
    a = matiz(cargar("T06"), "#2a2a14", "#c8d0a0", 0.45)
    L = L_de(a); rnd = random.Random(23)
    for pts in [[(30, 40), (38, 36)], [(18, 30), (22, 33)]]: linea(L, pts, "#583418")   # ramitas atrapadas
    for x, y in [(20, 38), (42, 30), (34, 22)]: L.pon([(x, y), (x + 1, y)], "#5e4026")
    for x, y in [(26, 18), (27, 17)]: L.pon([(x, y)], "#86c048")                    # una hojita
    return L


def cazo_cobre():
    a = matiz(cargar("T07"), "#3a160e", "#ffc890", 0.45)
    L = L_de(a); verdin(L, random.Random(25), 30); return L


def sapo_baboso():
    a = matiz(cargar("C30"), "#183418", "#d8ffa0", 0.35)
    L = L_de(a); rnd = random.Random(37)
    baba(L, rnd, R["gelatina"], 7)
    corona = L.poly([(22, 7), (24, 1), (27, 5), (32, 0), (37, 5), (40, 1), (42, 7)]) | L.rect(22, 6, 42, 9)
    L.capa(L.volumen(corona, R["oro"], plano=1.5, dither=0.2))
    for x in (27, 32, 37): L.pon([(x, 7)], "#cc3a1a")
    L.pon([(30, 10), (30, 11), (35, 10)], "#a8e868")                                 # baba que cae de la corona
    return L


def sapo_brasas():
    a = matiz(cargar("C30"), "#1a0806", "#ff8a2a", 0.4)
    L = L_de(a); rnd = random.Random(43)
    buche = L.elipse(32, 38, 15, 11) & masc(L) & ~es_tinta(L.img)
    L.img[buche, :3] = (L.img[buche, :3] * 0.6 + np.array(rgb("#cc3a1a")) * 0.4).astype(np.uint8)
    grietas_brasa(L, rnd, 7); ascuas(L, rnd, 6)
    return L


def canon_hielo():
    a = matiz(cargar("C28"), "#1e3a6c", "#e8f8ff", 0.4)
    L = L_de(a); rnd = random.Random(38)
    escarcha(L, rnd, 0.9, 8)
    for x, y, r in [(58, 51, 2.4), (62, 51, 2.4), (60, 47.5, 2.4), (6, 31, 2.6)]:  # bolas de nieve en vez de balas
        L.capa(L.volumen(L.elipse(x, y, r, r), ["#ffffff", "#e8f4ff", "#b8d8f0", "#88a8c8"], dither=0.2))
    return L


def canon_cristal():
    a = matiz(cargar("C28"), "#2b1252", "#ecc8ff", 0.35)
    L = L_de(a); rnd = random.Random(50)
    cristales(L, rnd, [(22, 19, -1.9), (38, 18, -1.4), (58, 24, -0.6), (30, 41, 1.6)], tam=1.0)
    for x, y, r in [(58, 51, 2.2), (62, 51, 2.2), (60, 47.5, 2.2)]:                 # esquirlas en vez de balas
        L.capa(L.volumen(L.poly([(x - r, y + r), (x + r, y + r), (x, y - r * 1.4)]), R["cristal"], dither=0.1))
    return L


def caracol_hojalata():
    a = cargar("C29"); z = V0.zonas(a); h, s, v = V0.hsv(a)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    concha = (z["azul"] | (z["gris"] & (v > 0.85))) & (yy < 41) & (xx > 17)
    a = matiz(a, "#3a4256", "#ffffff", 0.75, concha)
    L = L_de(a); remachado(L, random.Random(40), 8); return L


def bandido_arena():
    a = cargar("T11"); z = V0.zonas(a); h, s, v = V0.hsv(a)
    cuerpo = z["gris"] & (v > 0.38)
    a = matiz(a, "#6a4e26", "#f0d896", 0.7, cuerpo)
    a = matiz(a, "#3e2c14", "#d8b86c", 0.2, ~cuerpo)
    L = L_de(a); arena_pie(L, random.Random(54)); return L


NUEVAS = {"V_CUBITO": piedra_helada,
          "V_ESC_CRISTAL": escarabajo_cristal, "V_ESC_HIELO": escarabajo_escarcha, 
          "V_SAPO_GEL": sapo_baboso, "V_SAPO_BRASAS": sapo_brasas,
          "V_CANON_HIELO": canon_hielo, "V_CANON_CRISTAL": canon_cristal,}

if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(NUEVAS)):
        NUEVAS[k]().png().save(rutas.sprite_1x(k))
