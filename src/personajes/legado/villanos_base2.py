# Villanos base nuevos para los tramos Aprender (13-25) y Combinar (31-55).
# Mismas reglas: tinta #17121f, luz arriba-izquierda, tramado, texturas, nada cartoon.
import rutas
import numpy as np, random, math
from arte import Lienzo, rgb, calido, fuego, INK, dibujo, linea, barra, BAYER
from villanos_det import R
import villanos_tipos  # noqa: añade sus rampas a R
from PIL import Image

R.update({
    "papel": ["#fff8e8", "#efe4c8", "#d8c8a0", "#b4a07a", "#8a7656", "#5e4e3a"],
    "pelusa": ["#b8aca0", "#968a7e", "#746a60", "#524a44", "#36302e"],
    "sombrero_seta": ["#d8a868", "#b47e46", "#8e5a32", "#6a3e24", "#462616", "#2c160e"],
    "pie_seta": ["#fff4e8", "#efdcc4", "#d0b8a0", "#a88a7c", "#7a6058"],
    "piel": ["#e8b894", "#c8906c", "#a06a50", "#784a3a", "#4e2e26", "#321c18"],
    "pelaje": ["#c8a070", "#a07a4c", "#7c5a36", "#5a3e24", "#3a2616"],
    "carne": ["#f0b0a8", "#d88a86", "#b0606a", "#84404e", "#5a2836", "#381624"],
    "membrana": ["#9a6a8a", "#784e6e", "#583654", "#3c223a", "#261424"],
    "laton": ["#fff0b0", "#e8c060", "#c08a30", "#8a5a20", "#5a3812", "#3a220a"],
    "medusa": ["#fce0ff", "#e8b0f0", "#c47ad8", "#9a50b8", "#6a3088", "#3e1a58"],
    "anguila": ["#6a8ac8", "#4a66a8", "#344a86", "#243464", "#182244", "#0e142c"],
    "basalto": ["#7a6a6e", "#5a4c52", "#40363c", "#2c2428", "#1c1618"],
    "pico": ["#c8b490", "#a08a68", "#7a6648", "#544430", "#36281c"],
    "nube_t": ["#8a88a8", "#6c6a8c", "#504e70", "#3a3856", "#26243e", "#18162a"],
    "espejo": ["#ffffff", "#e4ecf8", "#bcc8dc", "#8e9ab4", "#66708c", "#444c66"],
    "cristal": ["#ffffff", "#ecc8ff", "#c684ff", "#9a48ec", "#6b2cc0", "#481c88"],
    "mimo": ["#f4f2fa", "#d8d4e4", "#aaa6bc", "#7c7890", "#524e66"],
})
K = "#17121f"


def remaches(L, pts, claro="#fff0b0", oscuro="#3a220a"):
    for x, y in pts: L.pon([(x, y)], claro); L.pon([(x + 1, y + 1)], oscuro)


def motas(L, m, n, colores, rnd, zona=None):
    ys, xs = np.where(m if zona is None else (m & zona))
    for _ in range(n):
        if len(xs) == 0: return
        k = rnd.randrange(len(xs)); L.pon([(xs[k], ys[k])], rnd.choice(colores))


# ---------------------------------------------------------------- A. Polilla de papel
def polilla():
    L = Lienzo(64, 52); rnd = random.Random(101)
    alas = []
    for s in (1, -1):
        sup = L.poly([(32 + s * 3, 20), (32 + s * 12, 6), (32 + s * 24, 2), (32 + s * 30, 8), (32 + s * 29, 17), (32 + s * 20, 24), (32 + s * 4, 25)])
        inf = L.poly([(32 + s * 3, 25), (32 + s * 18, 26), (32 + s * 25, 33), (32 + s * 22, 42), (32 + s * 13, 45), (32 + s * 6, 38)])
        alas += [inf, sup]
    for a in alas:
        m, col = L.volumen(a, R["papel"], plano=2.5, dither=0.3)
        L.capa((m, col))
    todo = alas[0] | alas[1] | alas[2] | alas[3]
    # renglones de letra impresa, rotos por los pliegues
    for y in range(6, 44, 3):
        for x in range(4, 60):
            if todo[y, x] and todo[y, min(63, x + 1)] and (x * 7 + y * 3) % 11 < 7 and abs(x - 32) > 5:
                L.pon([(x, y)], "#6e6250" if (x + y) % 5 else "#8a7656")
    # pliegues de papel doblado y bordes rotos
    for s in (1, -1):
        linea(L, [(32 + s * 6, 21), (32 + s * 26, 6)], "#b4a07a")
        linea(L, [(32 + s * 7, 21), (32 + s * 27, 7)], "#fff8e8")
        linea(L, [(32 + s * 6, 28), (32 + s * 21, 41)], "#b4a07a")
        for x, y in [(32 + s * 29, 12), (32 + s * 24, 3), (32 + s * 22, 40)]:
            L.img[y, x] = (0, 0, 0, 0)
    # ojos de las alas: manchas de tinta corrida, como sellos
    for s in (1, -1):
        L.capa(L.volumen(L.elipse(32 + s * 18, 13, 3.2, 3.2), ["#8a3a3a", "#6a2428", "#4a161c"], dither=0.2), contorno=None)
        L.pon([(32 + s * 18 - 1, 12)], "#b46a5a")
    # cuerpo peludo y antenas plumosas
    cuerpo = L.elipse(32, 26, 3.6, 13)
    L.capa(L.volumen(cuerpo, R["pelusa"], dither=0.5))
    for y in range(17, 38, 3): L.pon([(31, y), (33, y + 1)], "#524a44")
    L.capa(L.volumen(L.elipse(32, 13, 3.4, 3), R["pelusa"], dither=0.3))
    for ex in (30, 34): L.pon([(ex, 13)], "#0e0c14")
    for s in (1, -1):
        pts = [(32 + s * 2, 11), (32 + s * 5, 6), (32 + s * 9, 2)]
        linea(L, pts, "#524a44")
        for x, y in pts[1:]: L.pon([(x + s, y + 1), (x - s, y - 1)], "#968a7e")
    # polvillo de las escamas
    for x, y in [(6, 30), (58, 34), (12, 48), (50, 49), (28, 50)]: L.pon([(x, y)], "#d8c8a0")
    return L


# ---------------------------------------------------------------- B. Seta
def seta(L=None, cx=32, base=47, esc=1.0, rnd=None):
    propio = L is None
    if propio: L = Lienzo(48, 50); rnd = random.Random(102); cx = 24; base = 46
    e = esc
    pie = L.poly([(cx - 5 * e, base), (cx - 4 * e, base - 14 * e), (cx - 3.5 * e, base - 20 * e), (cx + 3.5 * e, base - 20 * e), (cx + 4 * e, base - 14 * e), (cx + 6 * e, base)])
    L.capa(L.volumen(pie, R["pie_seta"], dither=0.4))
    for y in range(int(base - 18 * e), int(base), 3): L.pon([(int(cx + 2 * e), y)], "#d0b8a0")
    anillo = L.elipse(cx, base - 15 * e, 6 * e, 1.8 * e)
    L.capa(L.volumen(anillo, R["pie_seta"], dither=0.2))
    laminas = L.elipse(cx, base - 21 * e, 15 * e, 3.2 * e)
    m, col = L.volumen(laminas, ["#a88a7c", "#7a6058", "#5a4440", "#3a2a2a"], dither=0.2)
    for x in range(L.w):
        if (x - int(cx)) % 2 == 0: col[:, x] = (col[:, x] * 0.7).astype(np.uint8)
    L.capa((m, col))
    # ojos en la sombra, bajo el sombrero
    for s in (-1, 1):
        L.pon([(int(cx + s * 3 * e), int(base - 17 * e)), (int(cx + s * 3 * e) + s, int(base - 17 * e))], "#ffcc40")
    sombrero = L.poly([(cx - 17 * e, base - 21 * e), (cx - 14 * e, base - 30 * e), (cx - 6 * e, base - 36 * e), (cx + 4 * e, base - 37 * e),
                       (cx + 13 * e, base - 32 * e), (cx + 17 * e, base - 23 * e), (cx + 12 * e, base - 20 * e), (cx - 12 * e, base - 20 * e)])
    m, col = L.volumen(sombrero, R["sombrero_seta"], dither=0.45)
    L.capa((m, col))
    ys, xs = np.where(m)                                                            # escamas y grietas del sombrero
    for k in range(0, len(xs), 7):
        x, y = xs[k], ys[k]
        if (x * 3 + y * 5) % 4 == 0 and m[min(L.h - 1, y + 1), x]: L.pon([(x, y)], "#2c160e"); L.pon([(x, y + 1)], "#d8a868")
    linea(L, [(int(cx - 10 * e), int(base - 31 * e)), (int(cx - 4 * e), int(base - 35 * e))], "#ecc48a")
    for x, y in [(cx + 12 * e, base - 24 * e), (cx - 13 * e, base - 23 * e)]:      # babas que gotean del borde
        L.pon([(int(x), int(y)), (int(x), int(y) + 1)], "#c8d878")
    if propio:
        tierra = L.elipse(24, 48.5, 18, 2.6)
        L.capa(L.volumen(tierra, R["tierra"], dither=0.4))
        for x, y in [(7, 47), (40, 46), (12, 45), (36, 48)]: L.pon([(x, y), (x, y - 1)], "#5e9a3a")
        for x, y in [(4, 30), (44, 22), (40, 10), (8, 14)]: L.pon([(x, y)], "#d8c090")    # esporas
    return L


# ---------------------------------------------------------------- C. Cíclope
def ciclope():
    L = Lienzo(56, 64); rnd = random.Random(103)
    # cayado de pastor detrás, a su derecha
    L.capa(L.volumen(barra(L, (47, 62), (47, 14), 2.4), R["madera"], dither=0.2))
    gancho = barra(L, (47, 14), (49, 8), 2.4) | barra(L, (49, 8), (53, 7), 2.4) | barra(L, (53, 7), (55, 11), 2.4)
    L.capa(L.volumen(gancho, R["madera"], dither=0.2))
    # piernas y sandalias
    for x0 in (18, 30):
        L.capa(L.volumen(L.poly([(x0, 46), (x0 + 7, 46), (x0 + 7, 60), (x0, 60)]), R["piel"], dither=0.3))
        L.capa(L.volumen(L.rect(x0 - 1, 59, x0 + 8, 62), R["madera"][1:], plano=2, dither=0.1))
        linea(L, [(x0, 55), (x0 + 7, 53)], "#5a3e24")
    # cuerpo con túnica de pelaje
    torso = L.poly([(13, 48), (11, 34), (15, 24), (28, 21), (41, 24), (45, 34), (43, 48)])
    m, col = L.volumen(torso, R["piel"], dither=0.35)
    L.capa((m, col))
    tunica = L.poly([(12, 49), (13, 36), (20, 30), (30, 40), (44, 32), (44, 49), (37, 51), (28, 48), (19, 51)])
    m2, c2 = L.volumen(tunica, R["pelaje"], dither=0.5)
    L.capa((m2, c2))
    for _ in range(60):
        x, y = rnd.randint(12, 44), rnd.randint(31, 50)
        if m2[y, x]: L.pon([(x, y)], rnd.choice(["#3a2616", "#c8a070", "#5a3e24"]))
    for x in range(13, 44, 3): L.pon([(x, 50 + (x % 2))], "#3a2616")               # flecos
    # brazos
    L.capa(L.volumen(barra(L, (14, 27), (8, 44), 6), R["piel"], dither=0.3))
    L.capa(L.volumen(barra(L, (42, 27), (46, 40), 6), R["piel"], dither=0.3))
    L.capa(L.volumen(L.elipse(46, 40, 3.4, 3), R["piel"], dither=0.2))           # mano en el cayado
    # cabeza ancha con un solo ojo enorme, ceja gruesa
    cab = L.poly([(17, 22), (16, 12), (20, 5), (28, 3), (36, 5), (40, 12), (39, 22), (33, 25), (23, 25)])
    L.capa(L.volumen(cab, R["piel"], dither=0.35))
    ojo = L.elipse(28, 12, 6.5, 5)
    L.capa(L.volumen(ojo, ["#fff8f0", "#f0e0d8", "#d8c0b8", "#b09090"], dither=0.2))
    for pts in [[(22, 12), (24, 11)], [(33, 15), (34, 14)], [(23, 15), (24, 14)]]: linea(L, pts, "#c86a6a")    # venillas
    L.capa(L.volumen(L.elipse(28.5, 12.5, 3, 3.2), ["#c8a040", "#8a6a20", "#5a4010"], dither=0.1), contorno=None)
    L.capa(L.plano(L.elipse(28.5, 12.5, 1.2, 2), "#0e0c14"), contorno=None)
    L.pon([(27, 11)], "#ffffff")
    ceja = L.poly([(19, 7), (28, 4), (38, 7), (38, 9), (28, 7), (19, 9)])
    L.capa(L.volumen(ceja, R["pelaje"][2:], dither=0.2))
    # nariz ancha, boca torcida y barba corta
    L.pon([(27, 19), (28, 19), (29, 19), (26, 18), (30, 18)], "#784a3a")
    linea(L, [(23, 22), (27, 23), (33, 22)], "#321c18")
    for x in range(20, 37, 2): L.pon([(x, 24), (x + 1, 25)], "#5a3e24")
    # orejas pequeñas y pelo ralo
    for x in (15, 40): L.capa(L.volumen(L.elipse(x, 13, 2, 3), R["piel"], dither=0.1))
    for x in range(21, 36, 3): L.pon([(x, 3), (x + 1, 2)], "#3a2616")
    return L


# ---------------------------------------------------------------- D. Ojo volador
def ojo_volador():
    L = Lienzo(64, 48); rnd = random.Random(104)
    for s in (-1, 1):                                                               # alas de membrana
        hueso = [(32 + s * 10, 20), (32 + s * 22, 6), (32 + s * 30, 4)]
        ala = L.poly([(32 + s * 10, 18), (32 + s * 22, 5), (32 + s * 31, 3), (32 + s * 30, 14), (32 + s * 26, 22), (32 + s * 20, 20), (32 + s * 16, 27), (32 + s * 11, 26)])
        L.capa(L.volumen(ala, R["membrana"], plano=1.5, dither=0.4))
        linea(L, hueso, "#261424")
        linea(L, [(32 + s * 22, 6), (32 + s * 26, 21)], "#3c223a"); linea(L, [(32 + s * 22, 6), (32 + s * 19, 20)], "#3c223a")
        L.pon([(32 + s * 31, 3)], "#c8b490")                                         # uña
    # el ojo: globo carnoso con párpados
    glob = L.elipse(32, 24, 13, 12)
    L.capa(L.volumen(glob, R["carne"], dither=0.4))
    blanco = L.elipse(32, 24, 10, 8)
    L.capa(L.volumen(blanco, ["#fff8f0", "#f4e4dc", "#dcc4bc", "#b89a98"], dither=0.25), contorno="#5a2836")
    for pts in [[(23, 22), (26, 23), (27, 21)], [(40, 27), (37, 26)], [(25, 28), (27, 27)], [(39, 20), (37, 21)]]: linea(L, pts, "#c84a5a")
    L.capa(L.volumen(L.elipse(33, 24, 5, 5.5), ["#e8c040", "#c88a20", "#8a5a10", "#5a3808"], dither=0.2), contorno=None)
    L.capa(L.plano(L.elipse(33, 24, 1.2, 4.2), "#0e0c14"), contorno=None)
    L.pon([(30, 21), (31, 21), (30, 22)], "#ffffff")
    parp = L.elipse(32, 15, 12, 5) & glob & (L.yy < 17)
    L.capa(L.volumen(parp, R["carne"][1:], dither=0.3), contorno=None)
    linea(L, [(21, 17), (26, 16), (32, 16), (38, 16), (43, 17)], "#381624")
    # tentáculos que cuelgan
    for x0, d in [(28, -1), (32, 0), (36, 1)]:
        pts = [(x0, 35), (x0 + d, 39), (x0, 42), (x0 + d * 2, 45)]
        for a, b in zip(pts, pts[1:]): L.capa(L.volumen(barra(L, a, b, 2), R["carne"][1:], dither=0.1))
    return L


# ---------------------------------------------------------------- E. Topo autómata
def topo(L=None, cx=32, base=47, esc=1.0):
    propio = L is None
    if propio: L = Lienzo(64, 50); cx = 32; base = 46
    e = esc
    # montón de tierra del que asoma
    mont = L.poly([(cx - 30 * e, base + 2), (cx - 20 * e, base - 6 * e), (cx - 8 * e, base - 9 * e), (cx + 8 * e, base - 9 * e), (cx + 22 * e, base - 5 * e), (cx + 30 * e, base + 2)])
    L.capa(L.volumen(mont, R["tierra"], dither=0.5))
    # cuerpo de latón con remaches y un engranaje a la vista
    cuerpo = L.poly([(cx - 16 * e, base - 6 * e), (cx - 16 * e, base - 20 * e), (cx - 10 * e, base - 28 * e), (cx + 4 * e, base - 30 * e), (cx + 14 * e, base - 24 * e), (cx + 16 * e, base - 8 * e)])
    m, col = L.volumen(cuerpo, R["laton"], dither=0.35)
    L.capa((m, col))
    gx, gy = cx + 7 * e, base - 16 * e
    rueda = L.elipse(gx, gy, 6 * e, 6 * e)
    dientes = rueda.copy()
    for k in range(8):
        a = k * math.pi / 4
        dientes |= L.elipse(gx + math.cos(a) * 6.5 * e, gy + math.sin(a) * 6.5 * e, 1.4 * e, 1.4 * e)
    L.capa(L.volumen(dientes, R["hierro"], dither=0.2))
    L.capa(L.plano(L.elipse(gx, gy, 2 * e, 2 * e), "#2c2f3c"))
    remaches(L, [(int(cx - 13 * e), int(base - 18 * e)), (int(cx - 13 * e), int(base - 10 * e)), (int(cx - 2 * e), int(base - 27 * e)), (int(cx + 12 * e), int(base - 22 * e))])
    # cabeza con morro de taladro, a la izquierda
    cab = L.elipse(cx - 12 * e, base - 20 * e, 8 * e, 7 * e)
    L.capa(L.volumen(cab, R["laton"], dither=0.3))
    tal = L.poly([(cx - 18 * e, base - 24 * e), (cx - 29 * e, base - 20 * e), (cx - 18 * e, base - 16 * e)])
    m3, c3 = L.volumen(tal, R["hierro"], dither=0.2)
    for x in range(L.w):
        if (x + int(cx)) % 3 == 0: c3[:, x] = (c3[:, x] * 0.65).astype(np.uint8)
    L.capa((m3, c3))
    # gafas de minero redondas con cristal que brilla
    for ox in (-14, -8):
        L.capa(L.volumen(L.elipse(cx + ox * e, base - 24 * e, 2.6 * e, 2.6 * e), R["hierro"], dither=0.1))
        L.capa(L.plano(L.elipse(cx + ox * e, base - 24 * e, 1.3 * e, 1.3 * e), "#ffb43c"), contorno=None)
    # garras de pala apoyadas en la tierra
    for ox in (-10, 6):
        L.capa(L.volumen(L.poly([(cx + ox * e, base - 8 * e), (cx + (ox + 8) * e, base - 8 * e), (cx + (ox + 9) * e, base - 3 * e), (cx + (ox - 1) * e, base - 3 * e)]), R["hierro"], dither=0.2))
        for k in range(3): L.pon([(int(cx + (ox + 1 + k * 3) * e), int(base - 3 * e))], "#c8ccd8")
    if propio:
        for x, y in [(4, 30), (8, 26), (58, 28), (54, 24), (12, 20)]:                  # terrones que saltan
            L.capa(L.volumen(L.elipse(x, y, 1.6, 1.3), R["tierra"], dither=0.1))
        linea(L, [(int(cx + 4), int(base - 30)), (int(cx + 4), int(base - 34))], "#5c6072")    # chimenea con humo
        for x, y in [(36, 13), (37, 11), (35, 9)]: L.pon([(x, y)], "#8a84a0")
    return L


# ---------------------------------------------------------------- F. Medusa
def medusa(ramp=None, brillo="#fce0ff"):
    ramp = ramp or R["medusa"]
    L = Lienzo(52, 60); rnd = random.Random(106)
    # tentáculos largos detrás
    for k, x0 in enumerate([14, 20, 26, 32, 38]):
        pts = [(x0, 26)]
        for j in range(1, 7): pts.append((x0 + round(2.5 * math.sin(j * 0.9 + k)), 26 + j * 5))
        for a, b in zip(pts, pts[1:]): L.capa(L.volumen(barra(L, a, b, 1.6 if k % 2 else 2.2), ramp[1:], dither=0.1))
    # brazos orales con volantes
    for x0 in (22, 30):
        br = L.poly([(x0 - 3, 26), (x0 + 3, 26), (x0 + 4, 36), (x0 + 1, 44), (x0 - 2, 40), (x0 - 4, 32)])
        L.capa(L.volumen(br, ramp[:5], dither=0.3))
        for y in range(29, 42, 3): L.pon([(x0 - 3 + (y % 2), y)], ramp[0])
    # campana translúcida
    camp = L.poly([(6, 26), (7, 16), (13, 7), (26, 3), (39, 7), (45, 16), (46, 26), (40, 28), (33, 26), (26, 29), (19, 26), (12, 28)])
    m, col = L.volumen(camp, ramp, dither=0.45)
    L.capa((m, col))
    org = L.elipse(26, 17, 11, 6)
    L.img[org & m, :3] = (L.img[org & m, :3] * 0.8).astype(np.uint8)
    for k in range(4):                                                              # gónadas en trébol
        a = k * math.pi / 2 + 0.4
        L.capa(L.volumen(L.elipse(26 + math.cos(a) * 5, 17 + math.sin(a) * 3, 2.4, 1.6), ramp[2:], dither=0.1), contorno=None)
    for x, y in [(13, 12), (14, 11), (15, 10), (16, 9), (12, 14)]: L.pon([(x, y)], brillo)
    L.pon([(x, y) for x, y in [(24, 5), (25, 5), (26, 5)]], "#ffffff")
    for x in range(8, 46, 4): L.pon([(x, 26 + (x // 4) % 2)], ramp[0])               # puntitos del borde
    return L


# ---------------------------------------------------------------- G. Gigante de piedra (jefe)
def gigante():
    L = Lienzo(72, 84); rnd = random.Random(107)
    # piernas como columnas
    for x0 in (20, 40):
        p = L.poly([(x0, 62), (x0 + 12, 62), (x0 + 13, 82), (x0 - 1, 82)])
        L.capa(L.volumen(p, R["roca"], dither=0.4))
        linea(L, [(x0 + 1, 70), (x0 + 11, 71)], "#28241e")
    # brazos enormes con puños de roca
    for s in (-1, 1):
        L.capa(L.volumen(barra(L, (36 + s * 18, 30), (36 + s * 26, 56), 11), R["roca"], dither=0.4))
        L.capa(L.volumen(L.elipse(36 + s * 27, 61, 8, 7), R["roca"], dither=0.35))
        for k in range(3): linea(L, [(36 + s * 27 - 5 + k * 4, 57), (36 + s * 27 - 5 + k * 4, 60)], "#3e382e")
    # torso de bloques
    torso = L.poly([(14, 64), (12, 40), (18, 26), (36, 22), (54, 26), (60, 40), (58, 64)])
    m, col = L.volumen(torso, R["roca"], dither=0.45)
    for (x0, y0, x1, y1) in [(14, 30, 34, 44), (36, 28, 58, 42), (14, 46, 30, 64), (31, 44, 46, 64), (47, 44, 58, 64)]:
        sel = m & L.rect(x0, y0, x1, y1)
        col[sel] = np.clip(col[sel] * rnd.choice([0.9, 1.0, 1.08]), 0, 255).astype(np.uint8)
    L.capa((m, col))
    for pts in [[(14, 45), (58, 43)], [(34, 26), (34, 44)], [(30, 45), (31, 64)], [(46, 44), (46, 64)]]:
        linea(L, pts, "#28241e"); linea(L, [(x + 1, y + 1) for x, y in pts], "#b8ae9c")
    motas(L, m, 45, R["musgo"], rnd, L.rect(10, 22, 62, 34))
    motas(L, m, 30, ["#28241e", "#b8ae9c"], rnd)
    # cabeza pequeña para el cuerpo, metida entre los hombros
    cab = L.poly([(28, 24), (27, 14), (31, 9), (41, 9), (45, 14), (44, 24), (36, 26)])
    L.capa(L.volumen(cab, R["roca"], dither=0.35))
    linea(L, [(29, 15), (35, 16)], "#28241e"); linea(L, [(37, 16), (43, 15)], "#28241e")
    for ex in (32, 40): L.pon([(ex, 17), (ex + 1, 17)], "#d8e080")
    linea(L, [(33, 22), (39, 22)], "#28241e")
    # nubes alrededor de la cabeza: es tan alto que está en las nubes
    for x, y, rx, ry in [(10, 12, 10, 5), (60, 10, 11, 5), (20, 4, 9, 4), (52, 3, 9, 3), (36, 3, 8, 3)]:
        n = L.elipse(x, y, rx, ry) & ~cab
        L.capa(L.volumen(n, R["niebla"], dither=0.4), contorno="#6c6684")
    return L


# ---------------------------------------------------------------- H. Anguila de tormenta
def anguila(ramp=None, raya="#9bdcff"):
    ramp = ramp or R["anguila"]
    L = Lienzo(64, 48); rnd = random.Random(108)
    pts = [(60, 40), (54, 33), (46, 34), (40, 40), (32, 42), (25, 36), (22, 27), (18, 20)]
    cuerpo = np.zeros((48, 64), bool)
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        cuerpo |= barra(L, a, b, 4 + k * 1.5)
    cuerpo |= L.poly([(60, 40), (63, 33), (63, 46)])                                 # cola en aleta
    aleta = np.zeros((48, 64), bool)
    for a, b in zip(pts[1:], pts[2:]):
        aleta |= barra(L, (a[0], a[1] - 5), (b[0], b[1] - 5), 2.4)
    aleta &= ~cuerpo
    L.capa(L.volumen(aleta, ramp[1:], plano=1, dither=0.3))
    m, col = L.volumen(cuerpo, ramp, dither=0.4)
    L.capa((m, col))
    for a, b in zip(pts, pts[1:]):                                                  # rayas luminosas
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
        for k in range(0, n, 3):
            x = round(a[0] + (b[0] - a[0]) * k / n); y = round(a[1] + (b[1] - a[1]) * k / n)
            if m[y, x]: L.pon([(x, y)], raya)
    # cabeza con mandíbula abierta y dientecitos
    cab = L.poly([(3, 16), (9, 9), (18, 9), (25, 15), (24, 24), (16, 27), (6, 25)])
    L.capa(L.volumen(cab, ramp, dither=0.3))
    L.capa(L.plano(L.poly([(2, 18), (15, 19), (16, 21), (3, 24)]), "#3a0a14"))
    L.pon([(4, 18), (6, 19), (8, 19), (10, 19), (12, 19), (5, 23), (7, 22), (9, 22), (11, 22)], "#e8e4f8")
    dibujo(L, 13, 12, ["kkk", "kwc", ".kk"], {"k": K, "w": "#ffffff", "c": raya})
    linea(L, [(18, 16), (22, 20), (20, 24)], ramp[4])                                 # agallas
    # chispas a su alrededor
    for x0, y0 in [(30, 26), (46, 28), (12, 8), (54, 30), (26, 44)]:
        linea(L, [(x0, y0), (x0 + 2, y0 - 2), (x0 + 1, y0 - 3), (x0 + 3, y0 - 5)], raya)
    return L


# ---------------------------------------------------------------- J. Tortuga de brasas
def tortuga():
    L = Lienzo(64, 46); rnd = random.Random(109)
    for x0 in (14, 22, 40, 48):                                                     # patas
        L.capa(L.volumen(L.elipse(x0, 39, 4, 4.5), R["basalto"], dither=0.3))
        L.pon([(x0 - 2, 43), (x0, 43), (x0 + 2, 43)], "#c8b490")
    cab = L.poly([(2, 30), (4, 24), (10, 22), (16, 26), (16, 34), (8, 36)])         # cabeza con pico
    L.capa(L.volumen(cab, R["basalto"], dither=0.3))
    L.capa(L.volumen(L.poly([(1, 29), (5, 27), (6, 33), (2, 33)]), R["pico"], dither=0.1))
    dibujo(L, 7, 26, ["kkk", "kyw"], {"k": K, "y": "#ffb43c", "w": "#fffbe0"})
    concha = L.poly([(12, 38), (13, 26), (20, 15), (32, 11), (46, 14), (54, 24), (56, 38)])
    m, col = L.volumen(concha, R["basalto"], dither=0.45)
    L.capa((m, col))
    # placas de la concha separadas por grietas de brasa viva
    grietas = [[(20, 37), (22, 28), (30, 24), (38, 26), (44, 36)], [(30, 24), (28, 15)], [(38, 26), (42, 15)], [(22, 28), (15, 27)], [(44, 30), (54, 30)]]
    br = np.zeros(m.shape, bool)
    for pts in grietas:
        for a, b in zip(pts, pts[1:]): br |= barra(L, a, b, 1.8)
    br &= m
    calido(L, concha, br, "#f2701f", alcance=3.5, fuerza=0.5)
    L.img[br, :3] = rgb("#ffb43c")
    for x, y in [(25, 30), (33, 18), (47, 22), (36, 32)]: L.pon([(x, y)], "#ffe27a")
    linea(L, [(13, 38), (56, 38)], "#2c2428")
    for x, y in [(22, 17), (24, 15), (27, 13)]: L.pon([(x, y)], "#9a8a8e")
    for x, y, c in [(30, 8, "#ffb43c"), (38, 5, "#f2701f"), (26, 4, "#cc3a1a"), (44, 9, "#ffe27a")]: L.pon([(x, y)], c)   # ascuas que suben
    for x, y in [(33, 9), (34, 7), (33, 5), (41, 10), (42, 8)]: L.pon([(x, y)], "#5a4c52")
    return L


# ---------------------------------------------------------------- K. Cangrejo de roca
def cangrejo():
    L = Lienzo(64, 46); rnd = random.Random(110)
    for s in (-1, 1):
        for k in range(3):                                                         # patas
            a = (32 + s * (10 + k * 4), 32); b = (32 + s * (16 + k * 5), 38); c = (32 + s * (18 + k * 5), 44)
            L.capa(L.volumen(barra(L, a, b, 2.4) | barra(L, b, c, 2), R["roca"], dither=0.2))
        # pinzas grandes
        L.capa(L.volumen(barra(L, (32 + s * 12, 26), (32 + s * 20, 18), 4), R["roca"], dither=0.2))
        palma = L.elipse(32 + s * 22, 17, 6, 5)
        L.capa(L.volumen(palma, R["roca"], dither=0.35))
        dedo1 = L.poly([(32 + s * 21, 13), (32 + s * 25, 5), (32 + s * 30, 3), (32 + s * 28, 8), (32 + s * 25, 13)])
        dedo2 = L.poly([(32 + s * 25, 17), (32 + s * 30, 12), (32 + s * 31, 15), (32 + s * 27, 19)])
        L.capa(L.volumen(dedo1, R["roca"], dither=0.2)); L.capa(L.volumen(dedo2, R["roca"], dither=0.2))
        L.pon([(32 + s * 27, 6), (32 + s * 28, 13)], "#d8d0be")
    cara = L.poly([(14, 32), (16, 24), (24, 18), (40, 18), (48, 24), (50, 32), (44, 36), (20, 36)])
    m, col = L.volumen(cara, R["roca"], dither=0.45)
    L.capa((m, col))
    motas(L, m, 20, R["musgo"], rnd, L.rect(14, 16, 50, 24))
    for x, y in [(22, 28), (40, 25), (30, 32), (45, 30)]:                           # percebes
        L.capa(L.volumen(L.elipse(x, y, 1.6, 1.4), R["porcelana"], dither=0.1))
        L.pon([(x, y)], "#5c586e")
    for pts in [[(24, 22), (28, 26), (27, 30)], [(38, 21), (36, 27)]]:
        linea(L, pts, "#28241e")
    for s in (-1, 1):                                                               # ojos en pedúnculos
        L.capa(L.volumen(barra(L, (32 + s * 4, 19), (32 + s * 5, 12), 1.6), R["roca"], dither=0.1))
        L.capa(L.volumen(L.elipse(32 + s * 5, 11, 1.8, 1.8), R["negro"], dither=0.1))
        L.pon([(32 + s * 5 - 1, 10)], "#c8c4d0")
    linea(L, [(28, 33), (32, 34), (36, 33)], "#28241e")
    return L


# ---------------------------------------------------------------- L. Nube de tormenta
def nube():
    L = Lienzo(64, 56); rnd = random.Random(111)
    # rayos que cuelgan y que tiene preparados para lanzar
    for pts in [[(20, 30), (17, 38), (21, 39), (16, 50)], [(44, 32), (47, 40), (43, 41), (48, 52)]]:
        linea(L, pts, "#ffffff", grosor=1); linea(L, [(x + 1, y) for x, y in pts], "#9bdcff")
    for x in range(10, 56, 5):                                                     # lluvia
        y0 = 30 + (x * 7) % 9
        L.pon([(x, y0 + 4), (x - 1, y0 + 6), (x - 2, y0 + 10)], "#58b4ec")
    nub = np.zeros((56, 64), bool)
    for x, y, rx, ry in [(14, 22, 10, 8), (26, 14, 12, 10), (40, 13, 12, 10), (52, 21, 10, 8), (32, 25, 20, 8), (20, 28, 10, 5), (44, 28, 10, 5)]:
        nub |= L.elipse(x, y, rx, ry)
    m, col = L.volumen(nub, R["nube_t"], dither=0.5)
    L.capa((m, col))
    for x, y in [(18, 12), (20, 10), (30, 6), (32, 5), (44, 6)]: L.pon([(x, y)], "#a8a6c4")
    # ojos: dos rendijas que brillan dentro de la nube, y un ceño de nube más oscura
    ceno = L.poly([(20, 15), (31, 19), (33, 19), (44, 15), (44, 17), (33, 21), (31, 21), (20, 17)])
    L.img[ceno & m, :3] = rgb("#26243e")
    for x0 in (23, 36):
        dibujo(L, x0, 20, ["kkkkk", "kwwck", ".kkk."], {"k": "#18162a", "w": "#ffffff", "c": "#9bdcff"})
    calido(L, nub, L.rect(22, 21, 42, 21), "#58b4ec", alcance=3, fuerza=0.3)
    # chispas en el borde
    for x, y in [(6, 18), (58, 26), (34, 33)]: L.pon([(x, y), (x + 1, y - 1)], "#d8f4ff")
    return L


# ---------------------------------------------------------------- M. Hechicero de humo en su torre
def torre():
    L = Lienzo(48, 72); rnd = random.Random(112)
    # torre de piedra, alta y estrecha, vista de lejos
    tor = L.poly([(12, 71), (14, 26), (34, 26), (36, 71)])
    m, col = L.volumen(tor, R["piedra"], plano=1.5, dither=0.3)
    L.capa((m, col))
    for y in range(28, 71, 4):
        off = 0 if (y // 4) % 2 else 3
        L.pon([(x, y) for x in range(13, 36) if m[y, x]], "#403d52")
        for x in range(14 + off, 35, 6):
            if m[y + 1, x]: L.pon([(x, y + 1), (x, y + 2), (x, y + 3)], "#403d52")
    motas(L, m, 20, R["musgo"], rnd, L.rect(10, 56, 38, 71))
    L.capa(L.plano(L.poly([(22, 44), (26, 44), (26, 52), (22, 52)]), "#0e0c14"))     # ventana con luz
    L.pon([(23, 46), (24, 46), (23, 47)], "#c684ff")
    # almenas
    alm = L.rect(10, 20, 38, 26)
    for x in range(10, 38, 6): alm &= ~L.rect(x + 3, 20, x + 5, 22)
    L.capa(L.volumen(alm, R["piedra"], plano=2, dither=0.2))
    # el hechicero de humo asomado arriba: capucha y cuerpo que se deshace
    humo = L.poly([(16, 21), (17, 12), (21, 6), (26, 4), (30, 7), (32, 13), (33, 21)])
    L.capa(L.volumen(humo, R["niebla"][1:], dither=0.5), sin=alm)
    L.capa(L.plano(L.elipse(25, 11, 3.5, 3), "#26243e"), contorno=None)
    L.pon([(23, 11), (27, 11)], "#c684ff")
    for x, y in [(34, 12), (36, 10), (37, 7), (15, 14), (13, 11), (12, 8), (29, 2), (31, 0)]:
        L.pon([(x, y)], "#bcb8cc")
    # brazos cruzados de humo sobre la almena
    linea(L, [(18, 19), (24, 18), (30, 19)], "#948fa8")
    return L


# ---------------------------------------------------------------- N. Mimo de espejos
def mimo():
    L = Lienzo(48, 64); rnd = random.Random(113)
    # piernas finas y zapatos
    for x0 in (19, 26):
        L.capa(L.volumen(L.rect(x0, 44, x0 + 4, 60), R["espejo"], plano=1, dither=0.3))
        L.capa(L.volumen(L.elipse(x0 + 2, 61, 4, 2), R["negro"], dither=0.1))
    # cuerpo de teselas de espejo
    torso = L.poly([(16, 46), (15, 30), (18, 22), (30, 22), (33, 30), (32, 46)])
    m, col = L.volumen(torso, R["espejo"], dither=0.3)
    L.capa((m, col))
    for pts in [[(15, 29), (24, 23)], [(15, 37), (31, 26)], [(17, 45), (33, 33)], [(25, 46), (33, 41)], [(19, 23), (27, 45)], [(28, 23), (21, 34)]]:
        linea(L, pts, "#444c66")
    for sel_, f in [(L.poly([(16, 30), (24, 24), (22, 33)]), 1.15), (L.poly([(24, 35), (31, 28), (31, 38)]), 0.8), (L.poly([(17, 44), (21, 38), (25, 45)]), 1.2)]:
        z = sel_ & m; L.img[z, :3] = np.clip(L.img[z, :3] * f, 0, 255).astype(np.uint8)
    for x, y in [(18, 25), (19, 24), (23, 31), (24, 30), (28, 37), (17, 40)]: L.pon([(x, y)], "#ffffff")   # reflejos
    linea(L, [(20, 27), (30, 41)], "#e4ecf8")
    # brazos de mimo: uno empuja una pared invisible, el otro en la cadera
    L.capa(L.volumen(barra(L, (31, 25), (40, 18), 3), R["espejo"], dither=0.2))
    L.capa(L.volumen(L.poly([(39, 10), (44, 10), (44, 18), (39, 18)]), R["mimo"], dither=0.1))
    for y in (11, 13, 15): L.pon([(44, y)], "#aaa6bc")
    L.capa(L.volumen(barra(L, (17, 25), (11, 34), 3), R["espejo"], dither=0.2))
    L.capa(L.volumen(barra(L, (11, 34), (16, 40), 3), R["espejo"], dither=0.2))
    L.capa(L.volumen(L.elipse(16, 40, 2, 2), R["mimo"], dither=0.1))
    # cabeza: máscara lisa de espejo, sin rasgos, que refleja; boina
    cab = L.elipse(24, 14, 6, 7)
    L.capa(L.volumen(cab, R["espejo"], dither=0.2))
    linea(L, [(20, 10), (22, 8)], "#ffffff"); L.pon([(21, 12), (27, 18)], "#ffffff")
    L.pon([(x, 16) for x in range(21, 28)], "#8e9ab4")                                # reflejo del suelo
    boina = L.poly([(17, 9), (19, 5), (25, 4), (31, 6), (31, 9), (24, 8)])
    L.capa(L.volumen(boina, R["negro"], dither=0.2))
    L.pon([(24, 3)], "#2e2a40")
    # destellos
    for x, y in [(6, 16), (42, 30), (8, 50), (40, 50)]: L.pon([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#e4ecf8")
    return L


# ---------------------------------------------------------------- O. Hidra de cristal (jefe)
def hidra():
    L = Lienzo(72, 84); rnd = random.Random(115)
    def facetas(m, col, n):
        ys, xs = np.where(m)
        for _ in range(n):
            k = rnd.randrange(len(xs)); x0, y0 = xs[k], ys[k]
            tri = L.poly([(x0, y0), (x0 + rnd.randint(3, 7), y0 + rnd.randint(-2, 4)), (x0 + rnd.randint(-2, 3), y0 + rnd.randint(4, 8))]) & m
            col[tri] = np.clip(col[tri].astype(int) + rnd.choice([-35, 25, 45]), 0, 255).astype(np.uint8)
    cuellos = [((30, 52), (16, 30), (12, 14)), ((36, 50), (36, 26), (34, 8)), ((42, 52), (54, 32), (60, 18)), ((26, 56), (8, 44), (4, 34))]
    for a, b, c in cuellos:
        cu = barra(L, a, b, 7) | barra(L, b, c, 6)
        m, col = L.volumen(cu, R["cristal"], dither=0.35); facetas(m, col, 6); L.capa((m, col))
    for (_, _, (hx, hy)), d in zip(cuellos, (-1, -1, 1, -1)):
        cab = L.poly([(hx - 5, hy + 3), (hx - 4, hy - 3), (hx + 2, hy - 5), (hx + 6, hy - 1), (hx + 5, hy + 4)])
        m, col = L.volumen(cab, R["cristal"], dither=0.3); L.capa((m, col))
        L.capa(L.volumen(L.poly([(hx - 3, hy - 3), (hx - 1, hy - 9), (hx + 1, hy - 4)]), R["cristal"][:4], dither=0.1))   # cuerno
        L.pon([(hx - 2, hy), (hx - 1, hy)], "#ffffff"); L.pon([(hx - 1, hy + 1)], "#ff5adc")
        linea(L, [(hx - 5, hy + 3), (hx + 1, hy + 3)], "#2b1252")
    cuerpo = L.poly([(14, 82), (16, 64), (24, 52), (36, 48), (50, 52), (58, 64), (60, 82)])
    m, col = L.volumen(cuerpo, R["cristal"], dither=0.4); facetas(m, col, 18); L.capa((m, col))
    for x0, h in [(20, 10), (30, 14), (44, 12), (52, 8)]:                         # púas de cristal en el lomo
        L.capa(L.volumen(L.poly([(x0 - 3, 58), (x0 + 3, 58), (x0 + 1, 58 - h)]), R["cristal"][:5], dither=0.2))
    for x, y in [(22, 70), (36, 62), (48, 74), (30, 78)]: L.pon([(x, y), (x + 1, y - 1)], "#ffffff")
    return L


BASES = {"B_POLILLA": polilla, "B_SETA": seta, "B_CICLOPE": ciclope, "B_OJO": ojo_volador, "B_TOPO": topo, "B_MEDUSA": medusa,
         "B_GIGANTE": gigante, "B_ANGUILA": anguila, "B_TORTUGA": tortuga, "B_CANGREJO": cangrejo, "B_NUBE": nube,
         "B_TORRE": torre, "B_MIMO": mimo, "B_HIDRA": hidra}

if __name__ == "__main__":
    import sys
    sel = sys.argv[1:] or list(BASES)
    for k in sel:
        im = BASES[k]().png(); im.save(rutas.sprite_1x(k))
        b = im.resize((im.width * 8, im.height * 8), Image.NEAREST)
        bg = Image.new("RGBA", b.size, (40, 36, 52, 255)); bg.alpha_composite(b); bg.save(f"v_{k}.png")
