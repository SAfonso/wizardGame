# Villanos 26-30: la lección de tipos. Uno por tipo de hechizo, en orden fijo.
# Mismas reglas que el tutorial: tinta #17121f, luz arriba-izquierda, tramado, texturas, nada cartoon.
import rutas
import numpy as np, random, math
from arte import Lienzo, rgb, calido, fuego, INK, dibujo, linea, barra
from villanos_det import R
from PIL import Image

R.update({
    "brasa": ["#ffe27a", "#ffb43c", "#f2701f", "#cc3a1a", "#8a1f1a", "#4a1210"],
    "carbon": ["#6a5e6e", "#4c4252", "#342c3a", "#221c28", "#16121a"],
    "loma": ["#5e6a4a", "#48543a", "#363f2e", "#262c22", "#181c16"],
    "chispa": ["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc"],
    "ala": ["#e4ecf4", "#b8c4d4", "#8c98ac"],
    "babosa": ["#e8f0f8", "#c4d4e4", "#9aaec4", "#74889e", "#526478", "#36445a"],
    "roca": ["#b8ae9c", "#968c7a", "#766c5c", "#585042", "#3e382e", "#28241e"],
    "roca_c": ["#d8d0be", "#bab09c", "#9a907c", "#7a705e"],
})


def c26():  # Ascua vigía: una ascua grande con ojos, quieta al fondo, a lo lejos
    L = Lienzo(64, 52); rnd = random.Random(26)
    # loma lejana: hierba apagada por la distancia y dos piedras
    loma = L.poly([(0, 52), (0, 44), (10, 39), (24, 36), (40, 36), (54, 39), (64, 43), (64, 52)])
    m, col = L.volumen(loma, R["loma"], plano=1.5, dither=0.5)
    L.capa((m, col))
    for _ in range(40):                                                         # matas de hierba
        x, y = rnd.randint(2, 61), rnd.randint(38, 50)
        if m[y, x] and m[min(51, y + 1), x]: L.pon([(x, y)], rnd.choice(["#7a8a5a", "#6a7a4c", "#2a3024"]))
    for x, y, r in [(8, 44, 2.5), (55, 43, 2)]:
        L.capa(L.volumen(L.elipse(x, y, r * 1.3, r), R["piedra"][1:], dither=0.2))
    # la ascua: carbón agrietado con brasas que asoman por las grietas
    cuerpo = L.poly([(19, 38), (17, 30), (20, 22), (27, 17), (36, 16), (43, 20), (47, 28), (46, 36), (42, 39), (24, 40)])
    m, col = L.volumen(cuerpo, R["carbon"], dither=0.45)
    L.capa((m, col))
    grietas = [[(22, 34), (26, 30), (25, 26), (29, 22)], [(29, 22), (33, 24), (37, 21)], [(33, 24), (34, 29), (31, 33), (33, 37)],
               [(34, 29), (39, 31), (43, 29)], [(39, 31), (41, 36)], [(25, 26), (21, 25)], [(26, 30), (30, 31)]]
    brasa = np.zeros((52, 64), bool)
    for pts in grietas:
        for a, b in zip(pts, pts[1:]): brasa |= barra(L, a, b, 1.6)
    brasa &= m
    calido(L, cuerpo, brasa, "#f2701f", alcance=3.5, fuerza=0.5)
    L.img[brasa, :3] = rgb("#ffb43c")
    nucleo = brasa & ~(np.roll(brasa, 1, 0) & np.roll(brasa, -1, 0) & np.roll(brasa, 1, 1) & np.roll(brasa, -1, 1))
    L.img[brasa & ~nucleo, :3] = rgb("#ffe27a")
    L.img[nucleo, :3] = rgb("#f2701f")
    # ojos: dos rendijas de brasa viva, sin pupilas
    for x0 in (26, 35):
        dibujo(L, x0, 26, ["kkkkk", "kyway", ".kak."], {"k": "#16121a", "y": "#ffe27a", "w": "#fffbe0", "a": "#cc3a1a"})
    # llamitas encima y ceniza blanca en los bordes altos
    L.capa(fuego(L, [(27, 18, 2.2, 7, -1), (33, 16, 2.6, 10, 0.5), (39, 19, 2, 6, 1)]))
    for x, y in [(22, 23), (23, 22), (41, 21), (44, 26), (20, 28)]: L.pon([(x, y)], "#a89aa8")
    # chispas que suben y calor que tiñe la hierba de debajo
    for x, y, c in [(30, 6, "#ffb43c"), (37, 3, "#ffe27a"), (24, 9, "#f2701f"), (42, 8, "#ffb43c"), (34, 1, "#cc3a1a")]:
        L.pon([(x, y)], c)
    calido(L, loma, L.rect(22, 39, 44, 40), "#cc3a1a", alcance=4, fuerza=0.35)
    return L


def luciernaga(L, x, y, s, rnd, flip=False):
    """Una luciérnaga de chispa de perfil: cabeza a la izquierda, élitros oscuros, alas batiendo y el abdomen que brilla."""
    # halo de luz alrededor del abdomen, tramado sobre el fondo
    ax, ay = x + 2.9 * s, y + 0.7 * s
    halo = L.elipse(ax, ay, 3.6 * s, 2.8 * s) & ~L.elipse(ax, ay, 2.4 * s, 1.8 * s)
    for yy, xx in zip(*np.where(halo)):
        if L.img[yy, xx, 3] == 0 and (xx + 2 * yy) % 4 == 0: L.img[yy, xx] = (*rgb("#2f7fcc"), 255)
    # alas traseras batiendo hacia arriba, finas y pálidas
    for dx_, ang in ((0.2, -1.25), (1.2, -0.95)):
        a = barra(L, (x + dx_ * s, y - 0.8 * s), (x + dx_ * s + math.cos(ang) * 4.2 * s, y - 0.8 * s + math.sin(ang) * 4.2 * s), 1.3 * s)
        nucleo = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
        L.img[a & (L.img[..., 3] == 0) & ((L.xx + L.yy) % 2 == 0)] = (*rgb("#566078"), 255)   # ala transparente, tramada
        L.img[nucleo] = (*rgb("#b8c4d4"), 255)
    # patas
    for k in range(3):
        px = int(round(x - 0.8 * s + k * 1.3 * s)); py = int(round(y + 1.2 * s))
        L.pon([(px, py + 1), (px - 1, py + 2)], "#17121f")
    # abdomen luminoso
    abd = L.elipse(ax, ay, 2.4 * s, 1.8 * s)
    m, col = L.volumen(abd, R["chispa"], dither=0.3, amb=0.55)
    L.capa((m, col), contorno="#1e4f8c")
    # élitros oscuros con un brillo de caparazón
    eli = L.elipse(x - 0.1 * s, y - 0.2 * s, 2.3 * s, 1.5 * s)
    L.capa(L.volumen(eli, ["#7a6c8a", "#4c4466", "#2e2a40", "#1c1a2a"], dither=0.2))
    L.pon([(int(round(x - 0.6 * s)), int(round(y - 1.1 * s))), (int(round(x)), int(round(y - 1.3 * s)))], "#9a90b0")
    # cabeza con escudo naranja apagado y antenas
    hx, hy = x - 2.4 * s, y + 0.1 * s
    L.capa(L.volumen(L.elipse(hx, hy, 1.2 * s, 1.1 * s), ["#c8764e", "#a2523f", "#7a3632", "#55222a"], dither=0.1))
    L.pon([(int(round(hx - 0.5 * s)), int(round(hy + 0.4 * s)))], "#17121f")
    L.pon([(int(round(hx - 1 - s)), int(round(hy - 1 - s))), (int(round(hx - 2 - 1.6 * s)), int(round(hy - 2 - 1.4 * s)))], "#2e2a40")


def c27():  # Enjambre de luciérnagas de chispa: vuelan todas juntas, chisporroteando en azul
    L = Lienzo(64, 52); rnd = random.Random(27)
    bichos = [(13, 13, 1.0), (40, 10, 1.15), (24, 26, 1.3), (49, 27, 1.1), (10, 40, 0.95), (34, 41, 1.15), (54, 45, 0.85)]
    # arcos eléctricos que los unen: van juntas, son una
    pares = [(0, 2), (1, 2), (1, 3), (2, 3), (2, 4), (2, 5), (3, 5), (3, 6), (5, 6)]
    for a, b in pares:
        (x0, y0, _), (x1, y1, _) = bichos[a], bichos[b]
        n = 5; pts = [(x0, y0)]
        for k in range(1, n):
            t = k / n; pts.append((x0 + (x1 - x0) * t + rnd.randint(-2, 2), y0 + (y1 - y0) * t + rnd.randint(-2, 2)))
        pts.append((x1, y1))
        linea(L, pts, "#2f7fcc")
        linea(L, [(px, py - 1) for px, py in pts[1:-1]], "#9bdcff")
    for x, y, s in sorted(bichos, key=lambda b: b[2]):                              # los pequeños, más lejos, detrás
        luciernaga(L, x, y, s * 1.7, rnd)
    # destellos sueltos
    for _ in range(14):
        x, y = rnd.randint(2, 61), rnd.randint(2, 49)
        if L.img[y, x, 3] == 0: L.pon([(x, y)], rnd.choice(["#d8f4ff", "#58b4ec", "#ffffff"]))
    return L


def c28():  # Cañoncito de hierro: de pie frente a ti, cargado hasta la boca
    L = Lienzo(64, 56); rnd = random.Random(28)
    garra = ["...kkk....", "..kmlmk...", ".kmlhlmk..", "kmk.kmk.kk", "kk..kk..kk"]
    gp = {"k": "#17121f", "m": "#424656", "l": "#7d8194", "h": "#a4a8b8"}
    # patas traseras, por detrás del cuerpo
    for x0 in (40, 52):
        L.capa(L.volumen(L.poly([(x0, 40), (x0 + 5, 40), (x0 + 4, 49), (x0 + 1, 49)]), R["hierro"][1:], dither=0.2))
        dibujo(L, x0 - 3, 48, garra, gp)
    # el cañón: boca a la izquierda, culata redonda a la derecha
    tubo = L.poly([(6, 22), (14, 20), (44, 18), (56, 20), (61, 27), (60, 35), (54, 41), (44, 42), (14, 39), (6, 37)])
    m, col = L.volumen(tubo, R["hierro"], dither=0.35)
    L.capa((m, col))
    for cx_, cy_ in [(28, 34), (47, 24), (38, 38)]:                                   # óxido
        for _ in range(10):
            x, y = cx_ + rnd.randint(-3, 3), cy_ + rnd.randint(-2, 2)
            if m[y, x]: L.pon([(x, y)], rnd.choice(["#8a4a2c", "#a85a30", "#6a3020"]))
    for xb in (16, 30, 44):                                                            # aros de refuerzo con remaches
        aro = L.poly([(xb, 19.5 - (xb - 16) * 0.05), (xb + 3, 19.3), (xb + 3, 41.5), (xb, 41)]) & m
        mm, cc = L.volumen(aro | L.rect(xb, 18, xb + 3, 42) & m, R["hierro"], plano=2.5, dither=0.15)
        L.capa((mm, cc))
        for y in (24, 30, 36): L.pon([(xb + 1, y)], "#dce0ea"); L.pon([(xb + 1, y + 1)], "#2c2f3c")
    linea(L, [(18, 22), (42, 21)], "#c8ccd8")                                          # brillo largo del tubo
    linea(L, [(20, 23), (40, 22)], "#a4a8b8")
    # boca: borde grueso, el ánima negra y una bala asomando
    boca = L.elipse(7, 29.5, 5, 10)
    L.capa(L.volumen(boca, R["hierro"], dither=0.2))
    L.capa(L.plano(L.elipse(6.5, 29.5, 3, 7.5), "#0e0c14"), contorno=None)
    bala = L.elipse(6, 31, 2.6, 4)
    L.capa(L.volumen(bala, R["negro"], dither=0.1), contorno=None)
    L.pon([(5, 29)], "#8482a8")
    # culata: el ojo es la mirilla, una rendija de brasa
    dibujo(L, 48, 26, ["kkkkkk", "kyywak", ".kkkk."], {"k": "#16121a", "y": "#ffb43c", "w": "#fffbe0", "a": "#cc3a1a"})
    dibujo(L, 53, 33, ["kkk", "kak", "kkk"], {"k": "#16121a", "a": "#7a2428"})       # tornillo de la culata
    # mecha encendida
    linea(L, [(50, 18), (51, 15), (53, 13), (52, 11)], "#583418")
    L.pon([(52, 10)], "#ffe27a"); L.pon([(51, 9), (53, 9), (52, 8)], "#ffb43c"); L.pon([(54, 7), (50, 8)], "#f2701f")
    # patas delanteras
    for x0 in (12, 24):
        L.capa(L.volumen(L.poly([(x0, 38), (x0 + 5, 38), (x0 + 4, 49), (x0 + 1, 49)]), R["hierro"], dither=0.2))
        L.pon([(x0 + 1, 42), (x0 + 1, 43)], "#c8ccd8")
        dibujo(L, x0 - 3, 48, garra, gp)
    # pila de balas a su lado, listas para disparar
    for x, y in [(58, 51), (62, 51), (60, 47.5)]:
        L.capa(L.volumen(L.elipse(x, y, 2.4, 2.4), R["negro"], dither=0.1))
        L.pon([(int(x) - 1, int(y) - 1)], "#8482a8")
    # humo de la boca, del último disparo
    for x, y in [(1, 22), (2, 20), (0, 18), (3, 17)]: L.pon([(x, y)], "#8a84a0")
    return L


def c29():  # Caracol de escarcha: concha gruesa y helada, pegado al suelo
    L = Lienzo(64, 48); rnd = random.Random(29)
    # rastro de escarcha en el suelo
    rastro = L.elipse(30, 45.5, 30, 2)
    L.capa(L.volumen(rastro, R["hielo"][1:5], plano=2, dither=0.5), contorno=None)
    # cuerpo de babosa helada, con la cabeza a la izquierda
    pie = L.poly([(3, 44), (3, 36), (5, 30), (9, 27), (14, 27), (17, 31), (19, 37), (24, 39), (56, 40), (61, 44)])
    L.capa(L.volumen(pie, R["babosa"], dither=0.4))
    for x in range(10, 58, 4): L.pon([(x, 43), (x + 1, 43)], "#526478")             # pliegues del pie
    # cuernos con los ojos en la punta: oscuros, sin brillo de juguete
    for (bx, by), (tx, ty) in [((8, 29), (4, 16)), ((12, 28), (13, 15))]:
        L.capa(L.volumen(barra(L, (bx, by), (tx, ty), 2.2), R["babosa"][1:], dither=0.2))
        L.capa(L.volumen(L.elipse(tx, ty, 2, 2), R["negro"], dither=0.1))
        L.pon([(tx - 1, ty - 1)], "#9aaec4")
    L.pon([(4, 37), (5, 38), (6, 38)], "#36445a")                                     # boca
    L.pon([(2, 33)], "#9aaec4"); L.pon([(1, 35)], "#9aaec4")                          # tentáculos cortos
    # la concha: espiral gruesa de hielo facetado
    cx_, cy_, rx, ry = 38, 24, 20, 18
    concha = L.elipse(cx_, cy_, rx, ry) & (L.yy < 41)
    m, col = L.volumen(concha, R["hielo"], dither=0.4)
    dx, dy = (L.xx + .5 - cx_) / rx, (L.yy + .5 - cy_) / ry
    r = np.hypot(dx, dy); th = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi)
    esp = ((r * 3.0 - th) % 1.0)
    vuelta = 0.55 + 0.6 * np.sin(np.pi * esp)                                          # cada vuelta, redondeada
    col[m] = np.clip(col[m] * vuelta[m, None], 0, 255).astype(np.uint8)
    surco = m & (esp < 0.1) & (r > 0.1)
    col[surco] = rgb("#1e4f8c")
    L.capa((m, col))
    # costra de nieve en lo alto de la concha
    nieve = concha & (L.yy < cy_ - ry + 6 + 2 * np.sin(L.xx * 0.9)) 
    L.capa(L.volumen(nieve, ["#ffffff", "#f4fcff", "#d8f4ff", "#9bdcff"], dither=0.3), contorno=None)
    # facetas y escarcha en la concha
    for _ in range(22):
        x, y = rnd.randint(20, 57), rnd.randint(7, 40)
        if m[y, x] and not surco[y, x]: L.pon([(x, y)], rnd.choice(["#f4fcff", "#d8f4ff", "#2f7fcc"]))
    for pts in [[(24, 14), (27, 11), (30, 9)], [(22, 20), (23, 17)]]: linea(L, pts, "#ffffff")
    # carámbanos colgando del borde de la concha
    for x, h in [(26, 3), (33, 4), (41, 3), (49, 2)]:
        L.capa(L.volumen(L.poly([(x - 1.5, 39), (x + 1.5, 39), (x, 39 + h)]), R["hielo"][1:], dither=0.1))
    # copos sueltos
    for x, y in [(4, 8), (58, 4), (22, 5), (61, 18)]:
        L.pon([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#d8f4ff")
    return L


def c30():  # Sapo de roca: muy hinchado, de pie, presumiendo
    L = Lienzo(64, 56); rnd = random.Random(30)
    # patas traseras dobladas a los lados
    for sx in (1, -1):
        cxp = 32 + sx * 22
        L.capa(L.volumen(L.elipse(cxp, 44, 9, 7), R["roca"], dither=0.4))
        dibujo(L, cxp - 6 if sx > 0 else cxp - 3, 49, ["kmlmkmlmk", "kkk.k.kkk"] if True else [],
               {"k": "#17121f", "m": "#585042", "l": "#968c7a"})
    # cuerpo enorme y redondo, inflado de orgullo
    cuerpo = L.poly([(10, 50), (8, 38), (12, 26), (20, 18), (32, 15), (44, 18), (52, 26), (56, 38), (54, 50)])
    m, col = L.volumen(cuerpo, R["roca"], dither=0.45)
    L.capa((m, col))
    # buche hinchado de piedra más clara
    buche = L.elipse(32, 38, 15, 11) & m
    L.capa(L.volumen(buche, R["roca_c"], dither=0.35), contorno=None)
    for y in (33, 37, 41, 45):                                                        # arrugas del buche
        L.pon([(x, y) for x in range(22, 43) if buche[y, x] and (x + y) % 3], "#9a907c")
    # grietas, musgo y piedrecitas incrustadas
    for pts in [[(14, 30), (17, 33), (16, 37)], [(48, 24), (46, 28), (49, 31)], [(26, 19), (28, 22)], [(51, 40), (48, 43)]]:
        linea(L, pts, "#28241e")
        linea(L, [(x + 1, y) for x, y in pts], "#b8ae9c")
    for cx_, cy_ in [(18, 22), (45, 21), (12, 42)]:
        for _ in range(9):
            x, y = cx_ + rnd.randint(-3, 3), cy_ + rnd.randint(-2, 2)
            if m[y, x]: L.pon([(x, y)], rnd.choice(R["musgo"]))
    for x, y in [(20, 28), (44, 32), (38, 22)]:
        L.capa(L.volumen(L.elipse(x, y, 1.8, 1.4), R["piedra"][:4], dither=0.1))
    # ojos en lo alto: párpados pesados de piedra y una rendija amarilla
    for ex in (21, 43):
        L.capa(L.volumen(L.elipse(ex, 17, 6, 5), R["roca"], dither=0.3))
        dibujo(L, ex - 3, 16, ["kkkkkkk", "kyyAyyk", ".kkkkk."], {"k": "#17121f", "y": "#d8b830", "A": "#17121f"})
        linea(L, [(ex - 4, 14), (ex + 4, 14)], "#3e382e")                                 # párpado caído
        L.pon([(ex - 3, 13), (ex - 2, 12)], "#d8d0be")
    # boca ancha y satisfecha
    linea(L, [(12, 29), (18, 31), (32, 32), (46, 31), (52, 29)], "#17121f")
    linea(L, [(14, 31), (18, 32), (32, 33), (46, 32), (50, 31)], "#585042")
    # patas delanteras apoyadas, con dedos
    for x0 in (16, 42):
        L.capa(L.volumen(L.poly([(x0, 44), (x0 + 6, 44), (x0 + 7, 51), (x0 - 1, 51)]), R["roca"], dither=0.3))
        dibujo(L, x0 - 2, 50, [".kmk.kmk.", "kmlmkmlmk", "kkk.k.kkk"], {"k": "#17121f", "m": "#585042", "l": "#968c7a"})
    # polvillo y guijarros a sus pies
    for x, y in [(4, 53), (60, 52), (8, 54), (57, 54)]:
        L.capa(L.volumen(L.elipse(x, y, 1.6, 1.2), R["piedra"][1:], dither=0.1))
    return L


VILLANOS = {"C26": c26, "C27": c27, "C28": c28, "C29": c29, "C30": c30}

if __name__ == "__main__":
    import sys
    sel = sys.argv[1:] or list(VILLANOS)
    for k in sel:
        im = VILLANOS[k]().png(); im.save(rutas.sprite_1x(k))
        b = im.resize((im.width * 8, im.height * 8), Image.NEAREST)
        bg = Image.new("RGBA", b.size, (40, 36, 52, 255)); bg.alpha_composite(b); bg.save(f"v_{k}.png")
