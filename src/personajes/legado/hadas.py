# Las hadas: cuerpo y alas por separado (dos posiciones de alas para el aleteo).
# Mismo estilo que los villanos: tinta, luz arriba-izquierda, tonos con tramado, sin toque cartoon.
import rutas
import numpy as np
from arte import Lienzo, rgb, dibujo, linea, barra, calido, INK
from PIL import Image

R = {
    "piel": ["#fbe0c4", "#f3c49d", "#e0a982", "#c98b6c", "#a3564a"],
    "pelo_oro": ["#fff6c8", "#ffe28a", "#f0c050", "#c8902c", "#8a5a1c"],
    "pelo_blanco": ["#ffffff", "#ecebf5", "#c8c4dc", "#9a94b8", "#6c6684"],
    "vestido": ["#ffffff", "#e8eef8", "#c4d0e4", "#96a4c4", "#6a7698"],
    "ala": ["#ffffff", "#e4f6ff", "#bce4f8", "#8cc8ec", "#5a9cd0"],
    "pluma": ["#ffffff", "#f4f0fa", "#dcd6ec", "#b4acd0", "#847ca8"],
    "rosa": ["#ffd0dc", "#ff9ab4", "#e8607c", "#b83a58", "#7a2038"],
    "oro": ["#fff6b0", "#ffe066", "#f0b424", "#c48412", "#86520c"],
    "hielo": ["#f4fcff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"],
    "fresa": ["#ffd6e4", "#ffa4c4", "#f07098", "#c84470", "#8a2448"],
    "menta": ["#e4fff0", "#b4f0d0", "#7cd8a8", "#48ac7c", "#2a7a54"],
    "choco": ["#c89a78", "#a07050", "#7a4e34", "#583420", "#3a2014"],
    "barquillo": ["#ffe0a0", "#f0c070", "#d09a48", "#a8722c", "#7a4e1c"],
    "ala_sombra": ["#9a88c8", "#7464a4", "#544680", "#3a2e60", "#221a40"],
    "capa_sombra": ["#4e4270", "#382e56", "#261e3e", "#181028", "#0c0818"],
    "obsidiana": ["#8a7aa8", "#5c4e7a", "#3a3052", "#221a34", "#120c1e"],
    "ala_metal": ["#ffffff", "#dce4f0", "#aab6c8", "#7c889e", "#566078"],
    "acero": ["#ffffff", "#d6dee8", "#a4b0c0", "#76829a", "#505a70", "#343a4c"],
}
ELEM = {"fuego": "#f2701f", "agua": "#36a2e0", "tierra": "#8e6638", "aire": "#c8f0e8"}


def gota(L, base, ang, largo, ancho, ensancha=0.45):
    """Máscara de un ala en forma de lágrima que sale de base en el ángulo ang (radianes)."""
    ca, sa = np.cos(ang), np.sin(ang)
    px, py = L.xx + .5 - base[0], L.yy + .5 - base[1]
    u = px * ca + py * sa; w = -px * sa + py * ca
    s = np.clip(u / largo, 0, 1)
    perfil = ancho * np.sin(np.pi * s) ** 0.6 * ((1 - ensancha) + ensancha * s)
    return (u >= 0) & (u <= largo) & (np.abs(w) <= perfil)


def ala_hada(L, base, d, abierta, escala=1.0, ramp="ala", brillo="#ffffff"):
    """Par de alas de libélula de un lado (d=-1 izquierda, 1 derecha): translúcidas, con nervios."""
    rad = np.radians
    sup_ang = rad(-58 if abierta else -28); inf_ang = rad(28 if abierta else 44)
    if d < 0: sup_ang, inf_ang = np.pi - sup_ang, np.pi - inf_ang
    largo_s, largo_i = (22 if abierta else 19) * escala, (14 if abierta else 12) * escala
    for ang, largo, ancho in ((inf_ang, largo_i, 5.2 * escala), (sup_ang, largo_s, 7.5 * escala)):
        m = gota(L, base, ang, largo, ancho)
        mm, col = L.volumen(m, R[ramp], dither=0.35, plano=0.6)
        L.capa((mm, col), contorno=R[ramp][-1])
        for desv, frac in ((0, 0.92), (0.28, 0.75), (-0.28, 0.75)):          # nervios desde la base
            fin = (base[0] + np.cos(ang + desv * d * 0) * largo * frac * np.cos(desv) - np.sin(ang) * largo * 0.25 * np.sin(desv) * 2,
                   base[1] + np.sin(ang) * largo * frac * np.cos(desv) + np.cos(ang) * largo * 0.25 * np.sin(desv) * 2)
            linea(L, [base, (int(round(fin[0])), int(round(fin[1])))], R[ramp][-2])
        tip = (int(base[0] + np.cos(ang) * largo * 0.7), int(base[1] + np.sin(ang) * largo * 0.7))
        L.pon([tip], brillo)
        L.pon([(tip[0] + (1 if d > 0 else -1), tip[1] - 1)], brillo)


def ala_plumas(L, base, d, abierta, escala=1.0, ramp="pluma"):
    """Ala de ave de un lado: plumas largas en abanico (de atrás adelante) y plumón en la base."""
    angs = (-62, -46, -31, -16, -2) if abierta else (-34, -20, -7, 6, 18)
    largos = (22, 24, 22, 19, 15)
    for k, (a, lg) in enumerate(zip(angs, largos)):
        ang = np.radians(a)
        if d < 0: ang = np.pi - ang
        m = gota(L, base, ang, lg * escala * (1 if abierta else 0.9), 4.2 * escala, ensancha=0.35)
        mm, col = L.volumen(m, R[ramp], dither=0.2)
        L.capa((mm, col))
        mid = (int(base[0] + np.cos(ang) * lg * escala * 0.55), int(base[1] + np.sin(ang) * lg * escala * 0.55))
        L.pon([mid], R[ramp][3])                                                # cañón de la pluma
    plumon = L.elipse(base[0] + d * 7 * escala, base[1] - (3 if abierta else 0), 8 * escala, 5.5 * escala)
    L.capa(L.volumen(plumon, R[ramp], dither=0.2))
    for k in range(3):                                                          # escamas del plumón
        x = int(base[0] + d * (3 + k * 3) * escala); y = int(base[1] + 1 - (2 if abierta else 0))
        L.pon([(x, y), (x + d, y + 1)], R[ramp][2])


def alas(L, cx, cy, abiertas, ramp="ala", grande=1.0, plumas=False, brillo="#ffffff"):
    for d in (-1, 1):
        base = (cx + d * 2, cy)
        if plumas: ala_plumas(L, base, d, abiertas, grande * 0.85, ramp)
        else: ala_hada(L, base, d, abiertas, grande * 0.85, ramp, brillo)


def guardar(nombre, cuerpo, alaA, alaB):
    for suf, L in (("", cuerpo), ("_alaA", alaA), ("_alaB", alaB)):
        L.png().save(rutas.sprite_1x(f"HADA_{nombre}{suf}"))


# ---------- 1. Hada de los Elementos
def elementos(W=64, H=60):
    B = Lienzo(W, H)
    cx = 32
    # melena larga clara por detrás
    pelo = B.poly([(cx - 5, 10), (cx + 5, 10), (cx + 8, 18), (cx + 9, 30), (cx + 6, 27), (cx + 4, 32), (cx + 2, 22), (cx - 2, 22), (cx - 4, 32), (cx - 6, 27), (cx - 9, 30), (cx - 8, 18)])
    B.capa(B.volumen(pelo, R["pelo_blanco"], dither=0.3))
    # vestido largo con el bajo en cuatro colores de elemento
    vest = B.poly([(cx - 5, 22), (cx + 5, 22), (cx + 11, 46), (cx - 11, 46)])
    m, col = B.volumen(vest, R["vestido"], dither=0.3)
    B.capa((m, col))
    for k, (e, c) in enumerate(ELEM.items()):
        x0 = cx - 11 + k * 5.5
        for x in range(int(x0), int(x0 + 5.5) + 1):
            for y in range(41, 47):
                if m[y, x] and (y > 42 or (x + y) % 2 == 0):
                    B.pon([(x, y)], c)
    linea(B, [(cx - 4, 27), (cx + 4, 27)], R["oro"][2])                     # cinturón
    B.pon([(cx, 27)], R["oro"][0])
    # pies que cuelgan
    for d in (-1, 1): B.capa(B.volumen(B.elipse(cx + d * 3, 48, 1.6, 1.6), R["piel"], dither=0.0))
    # brazos: uno sube la varita
    B.capa(B.volumen(barra(B, (cx - 5, 24), (cx - 11, 31), 2.6), R["piel"], dither=0.0))
    B.capa(B.volumen(barra(B, (cx + 5, 24), (cx + 11, 16), 2.6), R["piel"], dither=0.0))
    linea(B, [(cx + 12, 16), (cx + 15, 9)], R["oro"][2])                    # varita
    dibujo(B, cx + 13, 5, [".w.", "wyw", ".w."], {"w": "#ffffff", "y": "#ffe066"})
    # cabeza y cara
    B.capa(B.volumen(B.elipse(cx, 14, 5.2, 5.6), R["piel"], dither=0.0))
    flequillo = B.poly([(cx - 6, 13), (cx - 5, 8), (cx, 7), (cx + 5, 8), (cx + 6, 13), (cx + 2, 11), (cx - 2, 11)])
    B.capa(B.volumen(flequillo, R["pelo_blanco"], dither=0.2))
    B.pon([(cx - 2, 14), (cx - 2, 15), (cx + 2, 14), (cx + 2, 15)], "#2a1e34"); B.pon([(cx - 3, 13), (cx + 3, 13)], "#c8c4dc")
    B.pon([(cx - 3, 17), (cx + 3, 17)], "#f0b4a0"); B.pon([(cx, 18)], "#c98b6c")
    # diadema con cuatro gemas
    linea(B, [(cx - 5, 9), (cx + 5, 9)], R["oro"][2])
    for k, c in enumerate(ELEM.values()): B.pon([(cx - 4 + k * 3, 8)], c)
    alaA, alaB = Lienzo(W, H), Lienzo(W, H)
    alas(alaA, cx, 23, True, grande=1.35); alas(alaB, cx, 23, False, grande=1.35)
    guardar("ELEMENTOS", B, alaA, alaB)


# ---------- 2. Hado del Amor (querubín)
def amor(W=64, H=56):
    B = Lienzo(W, H)
    cx = 32
    # cuerpecillo regordete y banda rosa cruzada
    B.capa(B.volumen(B.elipse(cx, 32, 8, 9), R["piel"], dither=0.0))
    for d in (-1, 1):                                                      # piernas dobladas
        B.capa(B.volumen(B.elipse(cx + d * 4, 42, 3.4, 3), R["piel"], dither=0.0))
    banda = B.poly([(cx - 8, 26), (cx - 5, 24), (cx + 8, 36), (cx + 5, 38)])
    B.capa(B.volumen(banda, R["rosa"], dither=0.2))
    B.capa(B.volumen(B.poly([(cx + 6, 37), (cx + 10, 40), (cx + 7, 44), (cx + 5, 40)]), R["rosa"], dither=0.2))   # lazo que cuelga
    # brazos con el arco dorado y la flecha con punta de corazón
    B.capa(B.volumen(barra(B, (cx - 7, 29), (cx - 13, 25), 3), R["piel"], dither=0.0))
    B.capa(B.volumen(barra(B, (cx + 7, 29), (cx + 12, 28), 3), R["piel"], dither=0.0))
    for y in range(17, 34):                                                # arco
        x = cx - 15 + int(2.6 * (1 - ((y - 25.5) / 8.5) ** 2))
        B.pon([(x, y)], R["oro"][1 if y < 25 else 2])
    linea(B, [(cx - 15, 17), (cx - 14, 25), (cx - 15, 33)], "#fff6d8")    # cuerda
    linea(B, [(cx - 14, 25), (cx + 12, 25)], "#c48412")                    # flecha
    dibujo(B, cx + 12, 22, [".rr.rr", "rwrrrr", "rrrrrr", ".rrrr.", "..rr.."], {"r": "#e8607c", "w": "#ffd0dc"})  # punta de corazón
    dibujo(B, cx - 17, 23, ["w.w", ".w.", "w.w"], {"w": "#fff6d8"})        # plumas de la flecha
    # cabeza con rizos dorados
    B.capa(B.volumen(B.elipse(cx, 15, 7, 7), R["piel"], dither=0.0))
    for k in range(9):
        a = np.pi * (1.12 + k / 8 * 0.76)
        x, y = cx + 7 * np.cos(a), 14 + 7 * np.sin(a)
        B.capa(B.volumen(B.elipse(x, y, 2.6, 2.4), R["pelo_oro"], dither=0.2))
    B.pon([(cx - 2, 15), (cx - 2, 16), (cx + 2, 15), (cx + 2, 16)], "#2a1e34"); B.pon([(cx - 3, 14), (cx + 3, 14)], "#c8902c")
    B.pon([(cx - 4, 18), (cx + 4, 18)], "#f0a8a0")
    B.pon([(cx - 1, 20), (cx, 20), (cx + 1, 20)], "#c98b6c")
    # aureola
    for x in range(cx - 5, cx + 6):
        B.pon([(x, 4 if abs(x - cx) < 4 else 5)], R["oro"][0 if x < cx else 1])
    alaA, alaB = Lienzo(W, H), Lienzo(W, H)
    alas(alaA, cx, 24, True, "pluma", 1.3, plumas=True); alas(alaB, cx, 24, False, "pluma", 1.3, plumas=True)
    guardar("AMOR", B, alaA, alaB)


# ---------- 3. Hada Helada (dentro de un cubito de hielo)
def helada(W=64, H=60):
    from scipy import ndimage
    cx = 32
    B = Lienzo(W, H)
    alaL = Lienzo(W, H); alas(alaL, cx, 22, True, "ala", 1.3)
    # el hada, en tonos fríos: melena larga, vestido, brazos cruzados sobre el pecho
    pelo = B.poly([(cx - 5, 9), (cx + 5, 9), (cx + 8, 18), (cx + 9, 32), (cx + 5, 28), (cx + 3, 34), (cx + 1, 22), (cx - 1, 22), (cx - 3, 34), (cx - 5, 28), (cx - 9, 32), (cx - 8, 18)])
    B.capa(B.volumen(pelo, R["pelo_blanco"], dither=0.2))
    B.capa(B.volumen(B.poly([(cx - 5, 22), (cx + 5, 22), (cx + 10, 46), (cx - 10, 46)]), ["#ffffff", "#e4f2fc", "#bcd8f0", "#8cb4dc", "#6a8cc0"], dither=0.2))
    B.capa(B.volumen(barra(B, (cx - 5, 26), (cx + 3, 30), 2.6), R["piel"], dither=0.0))
    B.capa(B.volumen(barra(B, (cx + 5, 26), (cx - 3, 31), 2.6), R["piel"], dither=0.0))
    for d in (-1, 1): B.capa(B.volumen(B.elipse(cx + d * 3, 48, 1.6, 1.6), R["piel"], dither=0.0))
    B.capa(B.volumen(B.elipse(cx, 14, 5.2, 5.6), R["piel"], dither=0.0))
    B.capa(B.volumen(B.poly([(cx - 6, 13), (cx - 5, 8), (cx, 7), (cx + 5, 8), (cx + 6, 13), (cx + 2, 11), (cx - 2, 11)]), R["pelo_blanco"], dither=0.1))
    B.pon([(cx - 3, 15), (cx - 2, 15), (cx + 2, 15), (cx + 3, 15)], "#2a1e34")            # ojos cerrados
    B.pon([(cx - 1, 18), (cx, 18)], "#c98b6c")
    # alas detrás y todo junto
    img = alaL.img.copy()
    m_b = B.img[..., 3] > 0
    img[m_b] = B.img[m_b]
    forma = img[..., 3] > 0
    # congelar: todo tintado de hielo y una costra de hielo facetado que sigue la silueta
    hielo = np.array(rgb("#9bdcff"))
    img[forma, :3] = (img[forma, :3] * 0.5 + hielo * 0.5).astype(np.uint8)
    costra = ndimage.binary_dilation(forma, iterations=2) & ~forma
    L = Lienzo(W, H); L.img = img
    mc, col = L.volumen(ndimage.binary_dilation(forma, iterations=2), R["hielo"], dither=0.3, plano=0.8)
    img[costra, :3] = col[costra]; img[costra, 3] = 255
    todo = forma | costra
    for (x0, y0, x1, y1) in [(10, 8, 28, 40), (36, 4, 50, 30), (20, 30, 44, 54), (14, 20, 30, 12), (40, 22, 56, 40)]:   # facetas
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n + 1):
            x = round(x0 + (x1 - x0) * k / n); y = round(y0 + (y1 - y0) * k / n)
            if 0 <= x < W and 0 <= y < H and todo[y, x]:
                img[y, x, :3] = np.minimum(255, img[y, x, :3].astype(int) + 45)
    borde = ndimage.binary_dilation(todo) & ~todo
    img[borde] = (*rgb("#1e4f8c"), 255)
    contorno_ext = ndimage.binary_dilation(todo, iterations=2) & ~ndimage.binary_dilation(todo)
    img[contorno_ext & (img[..., 3] == 0)] = (*INK, 255)
    L.img = img
    ys, xs = np.where(todo)
    for x in range(xs.min() + 2, xs.max() - 1, 5):                           # carámbanos colgando del borde de abajo
        col_y = ys[xs == x]
        if len(col_y) == 0: continue
        y = col_y.max()
        for j in range(1, 4 - (x % 2)):
            if y + j < H: L.pon([(x, y + j)], "#d8f4ff" if j < 2 else "#9bdcff")
    for x, y in [(cx - 7, 12), (cx - 8, 13), (cx + 12, 6), (cx - 14, 10), (cx + 3, 26), (cx - 6, 40), (cx + 18, 18)]:   # destellos
        if todo[y, x]: L.pon([(x, y)], "#ffffff")
    vacio = Lienzo(W, H)
    guardar("HELADA", L, vacio, vacio)


# ---------- 4. Hado de los Sabores (helado de tres bolas con alas)
def sabores(W=64, H=64):
    B = Lienzo(W, H)
    cx = 32
    # barquillo con su rejilla y una carita
    cono = B.poly([(cx - 9, 36), (cx + 9, 36), (cx, 62)])
    m, col = B.volumen(cono, R["barquillo"], dither=0.2)
    for y in range(36, 63):
        for x in range(cx - 9, cx + 10):
            if m[y, x] and ((x + y) % 5 == 0 or (x - y) % 5 == 0): col[y, x] = rgb(R["barquillo"][3])
    B.capa((m, col))
    B.pon([(cx - 3, 42), (cx + 3, 42)], "#3a2014"); B.pon([(cx - 1, 45), (cx, 46), (cx + 1, 45)], "#7a4e1c")
    # tres bolas: menta abajo, fresa en medio, chocolate arriba; con goterones
    for (y, r, ramp) in [(32, 10, "menta"), (22, 9, "fresa"), (13, 8, "choco")]:
        bola = B.elipse(cx, y, r, r * 0.82)
        for k in range(-r + 2, r - 1, 4):                                  # borde ondulado que gotea
            bola |= B.elipse(cx + k, y + r * 0.7, 2, 2.2)
        B.capa(B.volumen(bola, R[ramp], dither=0.3))
    for x, y, ramp in [(cx - 6, 40, "menta"), (cx + 5, 41, "menta"), (cx + 3, 29, "fresa"), (cx - 4, 19, "choco")]:
        B.capa(B.volumen(B.elipse(x, y, 1.3, 2.2), R[ramp], dither=0.1))
    for x, y, c in [(cx - 3, 20, "#fff6b0"), (cx + 2, 18, "#a4e8ff"), (cx - 5, 23, "#ffffff"), (cx + 5, 22, "#ffe066"),
                    (cx - 2, 31, "#ffffff"), (cx + 4, 33, "#ffd6e4")]:     # virutas de colores
        B.pon([(x, y)], c)
    # guinda
    B.capa(B.volumen(B.elipse(cx + 1, 4, 2.6, 2.6), ["#ff8a8a", "#e83a3a", "#a81c28", "#6a101c"], dither=0.1))
    linea(B, [(cx + 2, 2), (cx + 4, -1)], "#5e9a3a")
    B.pon([(cx, 3)], "#ffffff")
    alaA, alaB = Lienzo(W, H), Lienzo(W, H)
    alas(alaA, cx, 24, True, "pluma", 1.25, plumas=True); alas(alaB, cx, 24, False, "pluma", 1.25, plumas=True)
    guardar("SABORES", B, alaA, alaB)


# ---------- 5. Hado de las Sombras
def sombras(W=64, H=64):
    B = Lienzo(W, H)
    cx = 30
    # capa con capucha, el bajo deshilachado en jirones de humo
    capa = B.poly([(cx, 5), (cx + 7, 10), (cx + 9, 20), (cx + 13, 50), (cx + 10, 47), (cx + 8, 53), (cx + 5, 48), (cx + 2, 55),
                   (cx - 1, 49), (cx - 4, 54), (cx - 7, 48), (cx - 10, 52), (cx - 13, 47), (cx - 9, 20), (cx - 7, 10)])
    m, col = B.volumen(capa, R["capa_sombra"], dither=0.3)
    for x in (cx - 5, cx + 1, cx + 6):                                       # pliegues
        for y in range(24, 50):
            if m[y, x]: col[y, x] = (col[y, x] * 0.7).astype(np.uint8)
    B.capa((m, col))
    # cuernos de obsidiana que asoman de la capucha
    for d in (-1, 1):
        cu = B.poly([(cx + d * 3, 8), (cx + d * 6, 10), (cx + d * 9, 1), (cx + d * 7, 4)])
        B.capa(B.volumen(cu, R["obsidiana"], dither=0.1))
    # hueco de la capucha: oscuridad y ojos violeta que brillan
    B.capa(B.plano(B.elipse(cx, 17, 4.6, 5.2), "#07040c"), contorno=None)
    dibujo(B, cx - 3, 16, ["a...a", "w...w"] if False else ["c...c", "w.k.w", "c...c"], {"c": "#6b2cc0", "w": "#ecc8ff", "k": "#07040c"})
    # brazo con guantelete y la hoz de luz violeta
    B.capa(B.volumen(barra(B, (cx + 7, 26), (cx + 12, 32), 3.2), R["capa_sombra"], dither=0.2))
    B.capa(B.volumen(B.elipse(cx + 12, 33, 2.4, 2.2), R["obsidiana"], dither=0.1))
    # rayitos que salen de la mano: núcleo claro, halo violeta, ramas que se abren
    from scipy import ndimage
    rayos = [[(cx + 14, 32), (cx + 17, 29), (cx + 16, 26), (cx + 20, 23), (cx + 19, 20), (cx + 23, 16)],
             [(cx + 15, 33), (cx + 19, 32), (cx + 21, 34), (cx + 25, 32), (cx + 27, 34), (cx + 32, 32)],
             [(cx + 14, 35), (cx + 17, 38), (cx + 16, 41), (cx + 20, 43), (cx + 19, 46), (cx + 23, 49)],
             [(cx + 20, 23), (cx + 23, 24)], [(cx + 25, 32), (cx + 27, 29)], [(cx + 20, 43), (cx + 23, 42)]]
    nucleo = np.zeros((H, W), bool)
    for r_ in rayos:
        for (a_, b_) in zip(r_, r_[1:]):
            n = max(abs(b_[0] - a_[0]), abs(b_[1] - a_[1]))
            for k in range(n + 1):
                x = round(a_[0] + (b_[0] - a_[0]) * k / n); y = round(a_[1] + (b_[1] - a_[1]) * k / n)
                if 0 <= x < W and 0 <= y < H: nucleo[y, x] = True
    sombra = np.roll(nucleo, 1, axis=0) & ~nucleo & (B.img[..., 3] == 0)        # halo fino debajo de cada rayo
    B.img[sombra] = (*rgb("#9a48ec"), 255)
    B.img[nucleo] = (*rgb("#ecc8ff"), 255)
    for r_ in rayos[:3]:                                                          # el tramo más cercano a la mano, al blanco
        for (a_, b_) in zip(r_[:3], r_[1:3]):
            linea(B, [a_, b_], "#ffffff")
    for x, y in [(cx + 23, 16), (cx + 32, 32), (cx + 23, 49), (cx + 14, 33)]: B.pon([(x, y)], "#ffffff")
    for x, y in [(cx + 26, 18), (cx + 30, 27), (cx + 29, 38), (cx + 25, 46)]: B.pon([(x, y)], "#c684ff")   # chispas sueltas
    brillo = np.zeros((H, W), bool); brillo[20:46, cx + 13:cx + 31] = True
    calido(B, B.img[..., 3] > 0, brillo & (B.img[..., 3] > 0), "#9a48ec", alcance=5, fuerza=0.3)
    for x, y in [(cx - 12, 56), (cx - 8, 58), (cx + 9, 57), (cx + 3, 59), (cx - 2, 61)]:   # volutas de humo
        B.pon([(x, y)], "#4e4270")
    alaA, alaB = Lienzo(W, H), Lienzo(W, H)
    alas(alaA, cx, 20, True, "ala_sombra", 1.35, brillo="#c684ff"); alas(alaB, cx, 20, False, "ala_sombra", 1.35, brillo="#c684ff")
    guardar("SOMBRAS", B, alaA, alaB)


# ---------- 6. Hada Mantium (de metal)
def mantium(W=64, H=64):
    B = Lienzo(W, H)
    cx = 30
    # melena de láminas de metal
    pelo = B.poly([(cx - 6, 8), (cx + 6, 8), (cx + 9, 16), (cx + 10, 28), (cx + 7, 24), (cx + 6, 30), (cx + 2, 22), (cx - 2, 22), (cx - 6, 30), (cx - 7, 24), (cx - 10, 28), (cx - 9, 16)])
    m, col = B.volumen(pelo, R["acero"], dither=0.2)
    for x in range(cx - 9, cx + 10, 3):
        for y in range(10, 30):
            if m[y, x]: col[y, x] = (col[y, x] * 0.78).astype(np.uint8)
    B.capa((m, col))
    # falda de placas superpuestas, con remaches
    for k, (y0, w) in enumerate([(38, 9), (43, 11), (48, 13)]):
        placa = B.poly([(cx - w + 1, y0), (cx + w - 1, y0), (cx + w + 1, y0 + 6), (cx - w - 1, y0 + 6)])
        mm, cc = B.volumen(placa, R["acero"], dither=0.2)
        B.capa((mm, cc))
        for x in range(cx - w + 2, cx + w - 1, 4): B.pon([(x, y0 + 2)], "#ffffff"); B.pon([(x, y0 + 3)], "#343a4c")
    # coraza
    coraza = B.poly([(cx - 9, 21), (cx + 9, 21), (cx + 9, 32), (cx + 6, 39), (cx - 6, 39), (cx - 9, 32)])
    B.capa(B.volumen(coraza, R["acero"], dither=0.2))
    linea(B, [(cx, 23), (cx, 38)], "#76829a"); linea(B, [(cx - 6, 33), (cx + 6, 33)], "#505a70")
    B.pon([(cx - 4, 25), (cx - 3, 26), (cx - 5, 27)], "#ffffff")              # reflejo
    for x in (cx - 6, cx + 6): B.pon([(x, 24)], "#ffffff")
    # hombreras grandes y brazos fuertes abiertos, guanteletes con garras curvas en las puntas de los dedos
    for d in (-1, 1):
        B.capa(B.volumen(B.elipse(cx + d * 9, 23, 5, 3.6), R["acero"], dither=0.2))
        B.pon([(cx + d * 9 - 1, 21), (cx + d * 9, 21)], "#ffffff")
        B.capa(B.volumen(barra(B, (cx + d * 10, 25), (cx + d * 14, 34), 4.4), R["acero"], dither=0.2))
        B.capa(B.volumen(B.elipse(cx + d * 15, 36, 3.2, 2.8), R["acero"], dither=0.1))
        for k in range(4):                                                    # cuatro garras curvas por mano
            x0 = cx + d * (12 + k * 1.6); y0 = 38
            pts = [(round(x0), y0), (round(x0), y0 + 2), (round(x0 + d * 0.5), y0 + 4), (round(x0 + d * 1.5), y0 + 6), (round(x0 + d * 3), y0 + 7)]
            for (a_, b_) in zip(pts, pts[1:]):
                linea(B, [(a_[0] - d, a_[1]), (b_[0] - d, b_[1])], "#17121f")
            linea(B, pts, "#dce4f0"); B.pon([pts[-1], pts[-2]], "#ffffff"); B.pon([pts[1]], "#a4b0c0")
    # cara de metal pulido, ojos azules
    B.capa(B.volumen(B.elipse(cx, 15, 5, 5.4), ["#f4f6fa", "#dce4f0", "#b8c2d2", "#8e9ab0"], dither=0.0))
    flequillo = B.poly([(cx - 6, 13), (cx - 5, 8), (cx, 7), (cx + 5, 8), (cx + 6, 13), (cx + 3, 10), (cx - 1, 12), (cx - 3, 10)])
    B.capa(B.volumen(flequillo, R["acero"], dither=0.1))
    B.pon([(cx - 2, 15), (cx - 2, 16), (cx + 2, 15), (cx + 2, 16)], "#2f7fcc"); B.pon([(cx - 2, 15), (cx + 2, 15)], "#9bdcff")
    B.pon([(cx - 1, 19), (cx, 19), (cx + 1, 19)], "#8e9ab0")
    # pies de metal
    for d in (-1, 1): B.capa(B.volumen(B.elipse(cx + d * 4, 56, 2, 1.8), R["acero"], dither=0.0))
    alaA, alaB = Lienzo(W, H), Lienzo(W, H)
    alas(alaA, cx, 22, True, "ala_metal", 1.35); alas(alaB, cx, 22, False, "ala_metal", 1.35)
    for L in (alaA, alaB):                                                    # remaches en la raíz de las alas
        for d in (-1, 1): L.pon([(cx + d * 5, 21), (cx + d * 7, 19)], "#343a4c")
    guardar("MANTIUM", B, alaA, alaB)


if __name__ == "__main__":
    elementos(); amor(); helada(); sabores(); sombras(); mantium()
    hojas = []
    for n in ("HELADA", "MANTIUM"):
        for a in ("alaA", "alaB"):
            c = Image.open(rutas.sprite_1x(f"HADA_{n}_{a}")).copy(); c.alpha_composite(Image.open(rutas.sprite_1x(f"HADA_{n}"))); hojas.append(c)
    Z = 5; W = max(h.width for h in hojas); H = max(h.height for h in hojas)
    s = Image.new("RGBA", (len(hojas) * (W * Z + 10), H * Z + 10), (24, 20, 40, 255))
    for i, h in enumerate(hojas):
        s.alpha_composite(h.resize((h.width * Z, h.height * Z), Image.NEAREST), (i * (W * Z + 10) + 5, 5))
    s.save("hadas_hoja.png")
