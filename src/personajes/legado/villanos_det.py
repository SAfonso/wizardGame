# Villanos del tutorial con detalle: de frente (vista de combate), 64x64 como máximo.
# Reglas: tinta #17121f, luz arriba-izquierda, 5-6 tonos con tramado, texturas, sin toque cartoon.
import rutas
import numpy as np, random
from arte import Lienzo, rgb, calido, fuego, INK, dibujo, linea, BAYER, barra
from PIL import Image

R = {
    "ladrillo": ["#e8a07a", "#c8765a", "#a2523f", "#7a3632", "#55222a", "#361620"],
    "losa": ["#d4d0dc", "#aaa6b8", "#827e94", "#5e5a72", "#403d54"],
    "hollin": ["#a298b2", "#7a7090", "#574e6a", "#3c3550", "#29243a", "#1a1626"],
    "cuerno": ["#8a7f96", "#5e5670", "#3c3550", "#26213a"],
}


def ladrillos(L, m, col, x0, x1, y0, y1, rnd, junta="#3a2a34", alto=5, ancho=10):
    for row in range(y0, y1 + 1, alto):
        off = 0 if ((row - y0) // alto) % 2 == 0 else ancho // 2
        for bx in range(x0 - off, x1 + 1, ancho):
            v = rnd.choice([-1, 0, 0, 1])
            for y in range(row, min(row + alto - 1, y1 + 1)):
                for x in range(max(x0, bx), min(bx + ancho - 1, x1 + 1)):
                    c = col[y, x].astype(float)
                    c = c * (1.1 if v > 0 else 0.86 if v < 0 else 1.0)
                    if y == row: c *= 1.14
                    if y == row + alto - 2 or x == min(bx + ancho - 2, x1): c *= 0.8
                    col[y, x] = np.clip(c, 0, 255)
            for y in range(row, min(row + alto - 1, y1 + 1)):
                if x0 <= bx + ancho - 1 <= x1: col[y, bx + ancho - 1] = rgb(junta)
        if row + alto - 1 <= y1: col[row + alto - 1, x0:x1 + 1] = rgb(junta)


def t01():
    L = Lienzo(64, 64); rnd = random.Random(11)
    # chimenea
    cuerpo = L.rect(13, 41, 50, 63)
    m, col = L.volumen(cuerpo, R["ladrillo"], R=26, plano=1.2, dither=0.3)
    ladrillos(L, m, col, 13, 50, 41, 63, rnd)
    col[41:44, 13:51] = (col[41:44, 13:51] * 0.55).astype(np.uint8)          # sombra de la losa
    for x, n in ((19, 6), (20, 4), (33, 8), (34, 5), (45, 5)):                 # chorretones de hollín
        for y in range(44, 44 + n):
            if (x + y) % 2 == 0 or y < 44 + n // 2:
                col[y, x] = (col[y, x] * 0.45).astype(np.uint8)
    L.capa((m, col))
    L.pon([(17, 52), (18, 53), (40, 48), (41, 49), (46, 58), (25, 60)], "#2a1e24")
    # fuego (se calcula ya para la luz cálida)
    lenguas = [(25, 14, 3.5, 9, -1.5), (29, 12, 4, 12, -1), (33, 11, 4.5, 15, .5), (37, 12, 4, 11, 1), (40, 14, 3, 8, 1.5)]
    fm, fcol = fuego(L, lenguas)
    # cuerpo de hollín
    hombros = L.elipse(32, 33, 15, 8)
    L.capa(L.volumen(hombros, R["hollin"], ao=0.35, dither=0.5))
    brazos = L.poly([(17, 29), (24, 32), (21, 38), (14, 38)]) | L.poly([(47, 29), (40, 32), (43, 38), (50, 38)])
    L.capa(L.volumen(brazos, R["hollin"], dither=0.5))
    cabeza = L.elipse(32, 22, 10.5, 10)
    L.capa(L.volumen(cabeza, R["hollin"], ao=0.25, dither=0.4))
    for cx, d in ((23, -1), (41, 1)):                                           # cuernos que asoman a los lados
        cu = L.poly([(cx - 2.2, 18.5), (cx + 2.2, 17), (cx + d * 6.5, 10), (cx + d * 5, 14)] if d < 0 else
                    [(cx - 2.2, 17), (cx + 2.2, 18.5), (cx + d * 5, 14), (cx + d * 6.5, 10)])
        L.capa(L.volumen(cu, R["cuerno"], dither=0.2))
        L.pon([(int(cx + d * 6), 11)], "#ffb43c")                                # punta al rojo
    # brasas en grietas, ceniza
    for pts in [[(26, 32), (27, 33), (28, 33), (29, 34)], [(37, 31), (38, 32), (38, 33)], [(25, 27), (26, 28)], [(40, 25), (41, 26)]]:
        L.pon(pts, "#f2701f"); L.pon(pts[:1], "#ffd84a")
    # ojos y boca
    L.pon([(25, 20), (26, 20), (27, 21), (28, 21)], "#ffd84a"); L.pon([(26, 21), (27, 22)], "#cc3a1a")
    L.pon([(36, 21), (37, 21), (38, 20), (39, 20)], "#ffd84a"); L.pon([(37, 22), (38, 21)], "#cc3a1a")
    dibujo(L, 25, 25, [".rrrrrrrrrrrrr.",
                       "rokokkokkokkokr",
                       "ryoyoyyoyyoyoyr",
                       ".rkrorkrrkrokr.",
                       "..r.r..r..r.r.."], {"r": "#8a1f1a", "o": "#f2701f", "y": "#ffd84a", "k": "#1a0806"})
    # losa
    losa = L.rect(9, 37, 54, 41)
    m, col = L.volumen(losa, R["losa"], R=4, plano=1.5, dither=0.4)
    col[37, 9:55] = rgb(R["losa"][0]); col[38, 9:55] = rgb(R["losa"][1])
    L.capa((m, col))
    L.img[37, 9, 3] = 0; L.img[37, 54, 3] = 0; L.img[41, 54, 3] = 0
    L.pon([(30, 39), (31, 40), (31, 41)], "#5e5a72")                            # grieta en la losa
    # manos agarradas al canto
    for hx in (17, 46):
        mano = L.elipse(hx, 37, 4.2, 2.6)
        L.capa(L.volumen(mano, R["hollin"], dither=0.3))
        for gx in (hx - 3, hx - 1, hx + 1, hx + 3):
            L.pon([(gx, 39)], "#e8e4f0"); L.pon([(gx, 40)], "#aaa6b8"); L.pon([(gx - 1, 41)], "#5e5a72")
            L.pon([(gx + 1, 39)], "#29243a")
    # fuego encima y su luz
    calido(L, L.img[..., 3] > 0, fm, "#ffae35", alcance=7, fuerza=0.5)
    L.capa((fm, fcol), contorno=INK, sin=L.img[..., 3] > 0)
    for x, y in [(21, 1), (46, 3), (51, 10), (14, 8), (31, 0), (54, 18), (11, 20)]:
        L.pon([(x, y)], "#ffb43c")
    L.pon([(21, 1), (46, 3)], "#ffe27a")
    return L


R.update({
    "paja": ["#f4e2a0", "#dcc07a", "#bc9c56", "#94763c", "#6a5228", "#463418"],
    "saco": ["#e2cfa6", "#c4ad82", "#a08a62", "#7a6848", "#544632"],
    "tela": ["#8aa0a8", "#6a8088", "#4e626c", "#38484f", "#263238"],
    "madera": ["#c48a4c", "#a06a34", "#7c4e24", "#583418", "#3a2210"],
    "hoja_o": ["#ffcc5c", "#f0a030", "#cc7420", "#9a4e18", "#683014"],
    "hoja_r": ["#f08a5a", "#cc5a3a", "#a03a2a", "#702420", "#481818"],
    "hoja_m": ["#e4c48a", "#c49a5c", "#9a7040", "#6e4c2c", "#48301e"],
    "piedra": ["#c8c4d0", "#a29eb0", "#7e7a8e", "#5c586e", "#403d52", "#2a2838"],
    "musgo": ["#9cc860", "#6e9c40", "#4a7430", "#2e4e24"],
    "gelatina": ["#d8ffa0", "#a8e868", "#78c844", "#50a030", "#347624", "#20501a"],
})


def hoja(L, cx, cy, ang, largo, ramp, rnd):
    """Hoja seca: almendra orientada con nervio central."""
    ca, sa = np.cos(ang), np.sin(ang)
    u = (L.xx + .5 - cx) * ca + (L.yy + .5 - cy) * sa
    v = -(L.xx + .5 - cx) * sa + (L.yy + .5 - cy) * ca
    m = (np.abs(u) <= largo) & (np.abs(v) <= (largo * 0.45) * (1 - (u / largo) ** 2))
    if not m.any(): return m, None
    t = np.clip(0.5 - v / (largo * 0.9) * (-sa * 0.7 + ca * 0.5) - u / (largo * 3), 0, 1)
    k = len(ramp); base = rnd.choice([0, 1, 1, 2])
    idx = np.clip((base + (1 - t) * 2.2).astype(int), 0, k - 1)
    col = np.array([rgb(c) for c in ramp])[idx]
    nervio = m & (np.abs(v) < 0.55) & (np.abs(u) < largo * 0.85)
    col[nervio] = rgb(ramp[min(k - 1, base + 2)])
    return m, col


def t02():  # Espantapájaros: paja y palos, sombrero de ala ancha
    L = Lienzo(64, 64); rnd = random.Random(2)
    palo = L.rect(30, 40, 33, 63)
    L.capa(L.volumen(palo, R["madera"], plano=1, dither=0.3))
    trav = L.rect(4, 27, 59, 29)
    m, col = L.volumen(trav, R["madera"], plano=2, dither=0.3)
    for x in range(6, 58, 7): col[28, x] = rgb(R["madera"][3])
    L.capa((m, col))
    # camisa vieja con parches, la paja asoma por todas partes
    cam = L.poly([(19, 24), (45, 24), (47, 31), (44, 46), (20, 46), (17, 31)])
    m, col = L.volumen(cam, R["tela"], ao=0.3, dither=0.5)
    for y in range(24, 47, 2):
        col[y, 19:46] = (col[y, 19:46] * 0.94).astype(np.uint8)              # trama de la tela
    L.capa((m, col))
    parche = L.rect(36, 34, 41, 39); pm, pc = L.volumen(parche, ["#c8765a", "#a2523f", "#7a3632", "#55222a"], plano=2)
    L.capa((pm, pc), contorno="#263238")
    L.pon([(36, 34), (38, 34), (40, 34), (41, 36), (41, 38), (36, 37)], "#e2cfa6")   # puntadas
    L.pon([(32, 27), (32, 30), (32, 33)], "#38484f")                               # botones
    mangas = L.poly([(17, 25), (8, 25), (8, 31), (18, 32)]) | L.poly([(47, 25), (56, 25), (56, 31), (46, 32)])
    L.capa(L.volumen(mangas, R["tela"], dither=0.5))
    # paja: manojos en puños, cuello y bajo
    def manojo(x0, y0, n, dx, dy, largo):
        for k in range(n):
            ox = x0 + k * dx + rnd.choice([-1, 0, 0, 1]); oy = y0 + k * dy
            ln = largo + rnd.randint(-1, 2)
            tone = rnd.choice([0, 1, 1, 2, 3])
            pts = [(ox + (j if dy else 0) * 0, oy + j) for j in range(ln)] if dy == 0 else [(ox - j, oy) for j in range(ln)]
            L.pon(pts, R["paja"][tone]); L.pon(pts[-1:], R["paja"][min(5, tone + 2)])
    for k in range(9):                                                           # bajo de la camisa
        x = 21 + k * 3 + rnd.choice([0, 1]); ln = rnd.randint(4, 8); t = rnd.choice([0, 1, 2, 2, 3])
        L.pon([(x, 46 + j) for j in range(ln)], R["paja"][t]); L.pon([(x, 46 + ln)], R["paja"][5])
        L.pon([(x + 1, 47 + j) for j in range(ln - 2)], R["paja"][min(5, t + 1)])
    for side, x0 in ((-1, 8), (1, 55)):                                          # puños
        for k in range(6):
            y = 25 + k; ln = rnd.randint(3, 6); t = rnd.choice([0, 1, 2, 3])
            L.pon([(x0 + side * j, y) for j in range(1, ln)], R["paja"][t])
            L.pon([(x0 + side * ln, y)], R["paja"][5])
    # ataduras de cuerda en muñecas y cintura
    for x in (9, 10, 54, 55):
        L.pon([(x, y) for y in range(25, 32)], "#7a6848"); L.pon([(x, 26), (x, 29)], "#a08a62")
    L.pon([(x, 43) for x in range(20, 45)], "#7a6848"); L.pon([(x, 44) for x in range(20, 45) if x % 2], "#544632")
    L.pon([(33, 45), (34, 46), (33, 47), (35, 47)], "#7a6848")
    # cuervo posado en el brazo derecho
    dibujo(L, 47, 16, ["....kkk...", "...kmhmk..", "..kmhemk..", "yykmmmmmk.", "..kmmmmmmk",
                       "...kmmmmmkk", "....kmmmk.k", "....k..k..."],
           {"k": "#17121f", "m": "#2e2a40", "h": "#5c5670", "y": "#f0b424", "e": "#ffd84a"})
    # cabeza de saco atada
    cab = L.elipse(32, 17, 8.5, 8.5)
    m, col = L.volumen(cab, R["saco"], dither=0.3)
    for y in range(8, 27):
        for x in range(23, 42):
            if (x + y) % 3 == 0 and m[y, x]: col[y, x] = (col[y, x] * 0.92).astype(np.uint8)   # arpillera
    L.capa((m, col))
    L.pon([(x, 24) for x in range(26, 39)], "#7a6848"); L.pon([(27, 25), (30, 25), (34, 25), (37, 25)], "#544632")  # cuerda del cuello
    for k in range(7):
        x = 26 + k * 2; L.pon([(x, 26), (x, 27)], R["paja"][rnd.choice([0, 1, 2])])
    # cara: ojos cosidos en cruz, boca de puntadas
    pal = {"k": "#2a1e24", "m": "#544632", "b": "#3a2a28", "h": "#7a6848", "l": "#e2cfa6"}
    dibujo(L, 25, 16, ["k..k", ".kk.", ".kk.", "k..k"], pal)                       # ojo cosido en cruz
    dibujo(L, 34, 16, [".bb.", "bhmb", "bmmb", ".bb."], pal)                        # ojo de botón
    L.pon([(35, 17)], "#a08a62")
    dibujo(L, 26, 21, ["k.k.k.k.k.k.k", "kkkkkkkkkkkkk", "k.k.k.k.k.k.k"], {"k": "#3a2a28"})   # boca cosida
    L.pon([(30, 11), (31, 11), (36, 19), (24, 18)], "#7a6848")                     # remiendos de la arpillera
    # sombrero de paja de ala ancha, deshilachado
    ala = L.elipse(32, 11, 19, 3.2)
    m, col = L.volumen(ala, R["paja"], plano=1.2, dither=0.45)
    for x in range(13, 52, 2): col[:, x] = (col[:, x] * 0.93).astype(np.uint8)
    L.capa((m, col))
    copa = L.poly([(24, 10), (40, 10), (38, 2), (26, 2)])
    m, col = L.volumen(copa, R["paja"], dither=0.45)
    for y in range(2, 11, 2): col[y, 24:41] = (col[y, 24:41] * 0.9).astype(np.uint8)
    L.capa((m, col))
    L.pon([(x, 9) for x in range(25, 40)], "#7c4e24")                             # cinta
    for x, y in [(13, 12), (12, 13), (51, 13), (52, 12), (20, 14), (45, 14)]:     # pajas sueltas del ala
        L.pon([(x, y)], R["paja"][3])
    return L


def t03():  # Montón de hojas secas con dos ojos y una boca que cruje
    L = Lienzo(64, 48); rnd = random.Random(5)
    perfil = []
    for x in range(2, 63, 3):
        h = 46 - int(34 * max(0, 1 - ((x - 32) / 30) ** 2) ** 0.7) - rnd.randint(0, 2)
        perfil.append((x, h))
    monton = L.poly([(1, 47)] + perfil + [(63, 47)])
    L.capa(L.volumen(monton, R["hoja_m"], ao=0.45, dither=0.45))
    sombra_cara = L.elipse(32, 28, 13, 8)
    hojas = []
    for _ in range(140):
        x, y = rnd.uniform(3, 61), rnd.uniform(10, 46)
        if not monton[int(y), int(x)]: continue
        if sombra_cara[int(y), int(x)] and rnd.random() < 0.85: continue
        hojas.append((y, x))
    hojas.sort()
    for y, x in hojas:
        ramp = R[rnd.choice(["hoja_o", "hoja_o", "hoja_r", "hoja_m"])]
        hm, hc = hoja(L, x, y, rnd.uniform(0, np.pi), rnd.uniform(2.2, 3.6), ramp, rnd)
        if hc is None: continue
        prof = (y - 10) / 37                                                       # más oscuras abajo
        hc = (hc * (1 - 0.35 * prof)).astype(np.uint8)
        hm &= monton
        L.img[hm, :3] = hc[hm]
    # cara hecha de huecos entre las hojas: cuencas profundas con brasa dentro y una boca rasgada
    cara = L.elipse(32, 29, 13, 8.5)
    L.img[cara & monton, :3] = (L.img[cara & monton, :3] * 0.62).astype(np.uint8)
    P_ = {"k": "#140c0a", "d": "#2a1810", "m": "#4a2c1c", "r": "#7a3818", "o": "#cc7420", "y": "#ffcc5c",
          "w": "#fff0b8", "a": "#f0a030", "b": "#b88a52", "c": "#9a4e18", "e": "#e0561e"}
    ojo = ["..ab.ca...",
           ".abmmdmcb.",
           "abmddkddmb",
           "bmdkroyrdm",
           "bmdkoywodm",
           ".mdkroordb",
           ".bmddkddm.",
           "..cbmmmb..",
           "....bc...."]
    dibujo(L, 19, 21, ojo, P_)
    dibujo(L, 36, 21, ojo, P_, espejo=True)
    boca = ["..a.cb..ab.ac..ba.c..",
            ".bmdmdmddmdmdmddmdmb.",
            "bmdkakdkkekdkakkdekdm",
            "mdkkckkkkakkkckkkakkd",
            "mdkkkkrkkkkkkkkrkkkdm",
            ".dkbkkkkakkkekkkbkkd.",
            ".mdmbdkdmbdkdmbdkdmm.",
            "..bcm.bc.mbc.mb.cmb.."]
    dibujo(L, 22, 31, boca, P_)
    # luz de brasa que se escapa de ojos y boca sobre las hojas de alrededor
    brillo = np.zeros((L.h, L.w), bool)
    for x, y in [(24, 25), (25, 25), (40, 25), (41, 25), (28, 35), (37, 35)]: brillo[y, x] = True
    calido(L, monton & ~cara, brillo, "#ffae35", alcance=6, fuerza=0.35)
    # ramitas que asoman
    for pts in [[(40, 15), (41, 13), (41, 12)], [(22, 17), (21, 15), (20, 14), (19, 14)]]:
        L.pon(pts, "#583418"); L.pon(pts[:1], "#7c4e24")
    for x, y, a in [(4, 44, .3), (60, 45, 2.0), (13, 46, 1.1)]:                  # hojas sueltas en el suelo
        hm, hc = hoja(L, x, y, a, 2.6, R["hoja_o"], rnd); L.capa((hm, hc))
    return L


def t05():  # Roca pequeña con cejas enfadadas
    L = Lienzo(64, 48); rnd = random.Random(8)
    silu = L.poly([(4, 47), (6, 30), (13, 16), (24, 8), (38, 7), (50, 13), (58, 26), (61, 47)])
    L.capa(L.plano(silu, R["piedra"][2]))
    caras = [  # facetas: polígono y tono (luz arriba-izquierda)
        ([(6, 30), (13, 16), (24, 8), (26, 20), (16, 32)], 0),
        ([(24, 8), (38, 7), (40, 18), (26, 20)], 1),
        ([(38, 7), (50, 13), (58, 26), (46, 28), (40, 18)], 2),
        ([(6, 30), (16, 32), (14, 47), (4, 47)], 2),
        ([(16, 32), (26, 20), (40, 18), (46, 28), (44, 40), (20, 41)], 1),
        ([(46, 28), (58, 26), (61, 47), (44, 47), (44, 40)], 4),
        ([(14, 47), (20, 41), (44, 40), (44, 47)], 3),
    ]
    for pts, t in caras:
        fm = L.poly(pts) & silu
        m, col = L.volumen(fm, R["piedra"][t:t + 3], plano=3, dither=0.45)
        L.img[m, :3] = col[m]
    for (a, b) in [((13, 16), (26, 20)), ((26, 20), (40, 18)), ((40, 18), (46, 28)), ((16, 32), (20, 41)), ((46, 28), (44, 40))]:
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
        L.pon([(round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n)) for k in range(n)], R["piedra"][0] if a[1] < 25 and a[0] < 30 else R["piedra"][4])
    # musgo en la coronilla
    musgo = L.elipse(30, 10, 9, 3.5) & silu
    for _ in range(18):
        x, y = rnd.randint(21, 39), rnd.randint(11, 15)
        if silu[y, x]: musgo[y, x] = True
    L.capa(L.volumen(musgo, R["musgo"], dither=0.3), contorno=None)
    for x in range(20, 41, 2):                                                       # hebras de musgo colgando
        ln = rnd.randint(1, 4)
        for j in range(ln):
            y = 13 + j + (2 if abs(x - 30) > 6 else 0)
            if silu[y, x]: L.pon([(x, y)], R["musgo"][2 if j < ln - 1 else 3])
    for x, y in [(12, 28), (14, 30), (13, 32), (49, 20), (51, 22), (36, 41), (38, 42), (22, 44)]:   # liquen
        L.pon([(x, y)], "#c8d07a"); L.pon([(x + 1, y)], "#9ca85a")
    dibujo(L, 27, 4, ["..g.g", ".gGg.", "..k..", "..k.."], {"g": "#6e9c40", "G": "#9cc860", "k": "#4a7430"})   # brote
    # ceño de piedra y ojos hundidos
    ceja = L.poly([(17, 21), (30, 25), (30, 28), (17, 25)]) | L.poly([(47, 21), (34, 25), (34, 28), (47, 25)])
    L.capa(L.volumen(ceja, R["piedra"][0:4], plano=1.5, dither=0.3), contorno=None)
    L.pon([(x, 26 + (x - 17) * 4 // 13) for x in range(17, 31)] + [(x, 26 + (47 - x) * 4 // 13) for x in range(34, 48)], R["piedra"][4])
    for ex in (24, 40):
        L.capa(L.plano(L.elipse(ex, 30.5, 3.4, 1.8), "#221f2e"), contorno=None)
        L.pon([(ex - 2, 30), (ex + 2, 30)], R["piedra"][4])
    L.pon([(x, 38 + (1 if 28 < x < 36 else 0)) for x in range(25, 40)], "#2a2838")   # boca apretada
    # grietas
    for pts in [[(50, 31), (51, 33), (50, 35), (52, 37), (53, 40), (55, 42)], [(51, 35), (54, 34), (56, 35)], [(11, 36), (12, 38), (11, 40), (13, 43)], [(36, 16), (37, 18), (36, 20)]]:
        linea(L, pts, "#2a2838")
        if pts[0][0] < 40: linea(L, [(x - 1, y) for x, y in pts[:3]], "#a29eb0")
    for x, y, r in [(2, 46, 2), (62, 46, 1.6), (57, 47, 1.3)]:                     # guijarros
        L.capa(L.volumen(L.elipse(x, y, r, r * .8), R["piedra"][1:5]))
    return L


def t06():  # Gelatina verde que tiembla
    L = Lienzo(64, 52); rnd = random.Random(6)
    gota = L.poly([(4, 50), (6, 34), (13, 20), (22, 11), (33, 8), (44, 12), (53, 22), (58, 36), (60, 50)])
    L.capa(L.volumen(gota, R["gelatina"], dither=0.45))
    # cosas atrapadas dentro, vistas a través del verde
    dibujo(L, 13, 39, [".oo......", "o..oooooo", ".oo...o.o"], {"o": "#b8a050"})                                  # llave vieja
    L.pon([(14, 39), (15, 39)], "#e8d890")

    for x, y, r in [(20, 26, 1.6), (46, 24, 1.2), (36, 44, 1.4), (28, 16, 1), (52, 34, 1)]:   # burbujas
        b = L.elipse(x, y, r, r)
        L.img[b & gota, :3] = rgb(R["gelatina"][1]); L.pon([(int(x - r / 2), int(y - r / 2))], "#f4ffe0")
    # núcleo más denso y ojos flotando dentro
    nucleo = L.elipse(32, 31, 13, 9)
    L.img[nucleo & gota, :3] = (L.img[nucleo & gota, :3] * 0.82).astype(np.uint8)
    for ex in (25, 38):
        ojo = L.elipse(ex, 28, 3.4, 4)
        L.img[ojo & gota, :3] = (L.img[ojo & gota, :3] * 0.55).astype(np.uint8)
        L.capa(L.plano(L.elipse(ex, 28.5, 1.8, 2.6), "#102408"), contorno=None)
        L.pon([(ex - 2, 25), (ex - 1, 24)], "#78c844")                             # membrana del ojo
    # brillos especulares fuertes arriba-izquierda
    L.pon([(16, 19), (17, 18), (18, 17), (19, 16), (20, 15), (15, 21), (14, 23)], "#f4ffe0")
    L.pon([(17, 20), (18, 19), (19, 18)], "#d8ffa0")
    L.pon([(30, 12), (31, 12), (32, 12)], "#f4ffe0")
    linea(L, [(49, 20), (52, 25), (54, 31)], "#c8f090")                             # reflejo del borde
    for x, y in [(11, 30), (10, 36)]: L.pon([(x, y)], "#f4ffe0")
    gote = L.poly([(57, 38), (60, 38), (60, 45), (58.5, 47), (57, 45)])                # goterón resbalando
    L.capa(L.volumen(gote, R["gelatina"][1:], dither=0.2), contorno=None)
    # gotas y charco
    charco = L.elipse(32, 50.5, 30, 1.6)
    L.capa(L.volumen(charco, R["gelatina"][2:]), contorno=None)
    for x, y in [(9, 48), (57, 47)]:
        L.capa(L.volumen(L.elipse(x, y, 1.5, 1.8), R["gelatina"][1:]))
    return L


R.update({
    "rojo": ["#f08070", "#d85a50", "#a83a34", "#7a2428", "#4e161c"],
    "azul": ["#8aa4d8", "#6e88c0", "#4a5f94", "#33426c", "#222c4a"],
    "oro": ["#fff6b0", "#ffe066", "#f0b424", "#c48412", "#86520c"],
    "negro": ["#5c5670", "#433e58", "#2e2a40", "#1c1a2a"],
    "porcelana": ["#fff4e8", "#f0dcc8", "#d4b8a4", "#a88a7c"],
    "hierro": ["#a4a8b8", "#7d8194", "#5c6072", "#424656", "#2c2f3c", "#1c1e28"],
    "hielo": ["#f4fcff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"],
    "pelo_m": ["#8a7fae", "#6a6090", "#4c4670", "#34304c", "#221f34"],
    "niebla": ["#f4f2fa", "#dcd8e8", "#bcb8cc", "#948fa8", "#6c6684", "#4c4766"],
    "planta": ["#b4e06a", "#86c048", "#5e9a3a", "#3e7430", "#285224", "#183418"],
    "boca": ["#ff6a5a", "#d42a30", "#a01824", "#6a101c", "#3a0a14"],
    "tierra": ["#a07a4c", "#7e5a36", "#5e4026", "#40291a", "#281a10"],
    "capa": ["#6e6890", "#545074", "#3c3858", "#2a2740", "#1a182a"],
    "hojalata": ["#ffffff", "#dce4f0", "#aab6c8", "#7c889e", "#566078", "#3a4256"],
})


def t04():  # Soldadito de cuerda con la llave en la espalda
    L = Lienzo(56, 64); rnd = random.Random(4)
    ORO = {"k": "#17121f", "w": "#fff6b0", "y": "#ffe066", "o": "#f0b424", "d": "#c48412", "b": "#86520c", ".": None}
    # llave de cuerda: aro de dos lóbulos calados, asoma por detrás a la derecha
    dibujo(L, 1, 20, [".kkkk.kkkk.", "kwyyokyoodk", "kyk..k..kdk", "kyk..k..kdk", "kodkkkkkkdk", ".kddbkbddk.", "..kkk.kkk.."], ORO)
    dibujo(L, 11, 22, ["kkkkkk", "yoodbk", "kkkkkk"], ORO)
    # piernas con franja, botas de charol
    for x0 in (20, 29):
        L.capa(L.volumen(L.rect(x0, 44, x0 + 6, 55), R["azul"], dither=0.3))
        L.pon([(x0 + 5, y) for y in range(44, 55)], "#f0dcc8")
        L.capa(L.volumen(L.rect(x0 - 1, 56, x0 + 7, 63), R["negro"], dither=0.2))
        L.pon([(x0, 57), (x0 + 1, 57), (x0, 58)], "#a8a2c4")
        L.pon([(x0 - 1, 63), (x0 + 7, 63)], "#1c1a2a")
    # casaca con faldones, correaje cruzado, botonadura doble
    cas = L.poly([(17, 25), (39, 25), (41, 44), (38, 46), (28, 45), (18, 46), (15, 44)])
    m, col = L.volumen(cas, R["rojo"], dither=0.3)
    L.capa((m, col))
    L.pon([(28, y) for y in range(25, 45)], "#7a2428")                              # costura de hojalata
    for y in (28, 32, 36):
        for x in (25, 31): dibujo(L, x, y, ["yo", "od"], ORO)                       # botones dorados
    for y in range(26, 41):
        x = 18 + (y - 26) * 20 // 15
        L.pon([(x, y), (x + 1, y)], "#f4ecdc"); L.pon([(x + 2, y)], "#c4b4a4")       # correaje blanco
    L.pon([(x, 41) for x in range(16, 41)], "#f0b424"); L.pon([(x, 42) for x in range(16, 41)], "#86520c")  # cinturón
    dibujo(L, 26, 40, ["kkkk", "kwyk", "kodk", "kkkk"], ORO)                       # hebilla
    L.pon([(18, 34), (39, 30), (37, 43)], "#4e161c")                               # pintura saltada: se ve la chapa
    L.pon([(19, 34), (40, 30)], "#9aa6ba")
    # charreteras con flecos
    for cx in (17, 39):
        L.capa(L.volumen(L.elipse(cx, 26, 4.5, 2.2), R["oro"], dither=0.2))
        for k in range(-3, 4, 2): L.pon([(cx + k, 28), (cx + k, 29)], "#f0b424"); L.pon([(cx + k, 30)], "#86520c")
    # brazos con bocamanga dorada y guante blanco
    for x0 in (11, 41):
        L.capa(L.volumen(L.rect(x0, 27, x0 + 4, 40), R["rojo"], dither=0.3))
        L.capa(L.volumen(L.rect(x0, 37, x0 + 4, 39), R["oro"], plano=2))
        L.capa(L.volumen(L.elipse(x0 + 2, 42, 2.6, 2.4), R["porcelana"]))
    # fusil: culata de madera, cañón, abrazaderas de latón y bayoneta
    L.capa(L.volumen(L.poly([(46, 40), (50, 40), (51, 48), (46, 48)]), R["madera"], dither=0.2))
    L.capa(L.volumen(L.rect(47, 10, 48, 40), R["negro"], plano=2))
    for y in (16, 26, 36): L.pon([(47, y), (48, y)], "#f0b424")
    linea(L, [(48, 3), (48, 9)], "#d0d8e6"); L.pon([(47, 4), (47, 6), (47, 8)], "#7c889e"); L.pon([(48, 2)], "#ffffff")
    # cara de hojalata pintada, bigote retorcido, pintura gastada
    cara = L.elipse(28, 19, 6.5, 6.5)
    L.capa(L.volumen(cara, R["porcelana"], dither=0.2))
    L.pon([(25, 18), (31, 18)], "#1c1a2a"); L.pon([(25, 17), (31, 17)], "#fffaf0")
    dibujo(L, 23, 20, ["k.......k", ".kkk.kkk."], {"k": "#2e2018"})                       # bigote fino retorcido
    L.pon([(22, 21), (33, 21)], "#e8a090"); L.pon([(27, 23), (28, 23), (29, 23)], "#a83a34")
    L.pon([(30, 15), (24, 21)], "#a88a7c")
    # chacó alto con penacho, cordones dorados y visera de charol
    morr = L.poly([(21, 14), (35, 14), (34, 2), (22, 2)])
    m, col = L.volumen(morr, R["negro"], dither=0.3)
    for y in range(2, 14):
        for x in range(21, 36):
            if m[y, x] and (x * 7 + y * 3) % 6 == 0: col[y, x] = (col[y, x] * 1.3).clip(0, 255).astype(np.uint8)
    L.capa((m, col))
    dibujo(L, 25, 5, ["..kk..", ".kwyk.", "kwyyok", "kyoodk", ".kodk.", "..kk.."], ORO)    # placa
    linea(L, [(22, 10), (25, 12), (28, 11), (31, 12), (34, 10)], "#f0b424")           # cordón
    L.pon([(24, 12), (30, 12)], "#ffe066"); L.pon([(34, 11), (35, 12), (35, 13)], "#c48412")
    L.capa(L.volumen(L.rect(21, 14, 35, 15), R["negro"][1:], plano=2))
    L.pon([(23, 14), (24, 14)], "#8a84a0")
    pen = L.poly([(22, 3), (19, -1), (21, -1), (25, 2)])                              # penacho
    L.capa(L.volumen(L.elipse(21, 1.5, 2.2, 3), ["#ffffff", "#f0dcc8", "#d85a50", "#a83a34"], dither=0.2))
    L.pon([(35, y) for y in range(14, 21)], "#c48412")                                # barboquejo
    return L


def t07():  # Cazo de hierro con patitas y la tapa como sombrero
    L = Lienzo(64, 58); rnd = random.Random(7)
    # mango por detrás: madera con tiras de cuero y un aro para colgarlo
    L.capa(L.volumen(L.rect(46, 26, 60, 30), R["madera"], plano=2, dither=0.2))
    for x in (50, 51, 55, 56): L.pon([(x, y) for y in range(26, 31)], "#583418")
    L.pon([(50, 26), (55, 26)], "#a06a34")
    L.capa(L.volumen(L.elipse(62, 28, 2.4, 3), R["hierro"], dither=0.1))
    L.capa(L.plano(L.elipse(62, 28, 1, 1.5), "#0e0c14"), contorno=None)
    # patas de hierro forjado acabadas en garras de tres dedos
    for x0 in (16, 29, 42):
        L.capa(L.volumen(L.poly([(x0, 44), (x0 + 4, 44), (x0 + 3, 51), (x0 + 1, 51)]), R["hierro"], dither=0.2))
        L.pon([(x0 + 1, 47), (x0 + 3, 47)], "#c8ccd8")
        dibujo(L, x0 - 3, 50, ["...kkk....", "..kmlmk...", ".kmlhlmk..", "kmk.kmk.kk", "kk..kk..kk"],
               {"k": "#17121f", "m": "#424656", "l": "#7d8194", "h": "#a4a8b8"})
    # cuerpo: hollín abajo, óxido en manchas, remaches, abolladuras
    olla = L.poly([(8, 22), (56, 22), (54, 40), (48, 46), (16, 46), (10, 40)])
    m, col = L.volumen(olla, R["hierro"], dither=0.3)
    for y in range(36, 47):
        col[y][m[y]] = (col[y][m[y]] * (0.9 - (y - 36) * 0.045)).astype(np.uint8)
    L.capa((m, col))
    for cx, cy in [(20, 36), (45, 32), (37, 42)]:                                     # óxido
        for _ in range(9):
            x, y = cx + rnd.randint(-3, 3), cy + rnd.randint(-2, 2)
            if m[y, x]: L.pon([(x, y)], rnd.choice(["#8a4a2c", "#a85a30", "#6a3020"]))
    L.pon([(x, 26) for x in range(10, 55)], "#2c2f3c"); L.pon([(x, 27) for x in range(10, 55)], "#a4a8b8")
    L.pon([(x, 28) for x in range(10, 55) if x % 2], "#5c6072")
    for x in (13, 24, 40, 51): L.pon([(x, 30)], "#e0e4ec"); L.pon([(x, 31)], "#2c2f3c")
    for x, y in [(14, 33), (15, 34), (15, 35), (16, 36)]: L.pon([(x, y)], "#c8ccd8")     # brillo
    dibujo(L, 29, 37, [".kk.", "klmk", ".mk."], {"k": "#1c1e28", "m": "#2c2f3c", "l": "#7d8194"})   # abolladura
    # boca de la olla: oscuridad, ojos de brasa y un hilo de luz
    L.capa(L.volumen(L.elipse(32, 21, 25, 3), R["hierro"], plano=1.5, dither=0.2))
    L.capa(L.plano(L.elipse(32, 20.5, 22, 2), "#0e0c14"), contorno=None)
    calido(L, L.elipse(32, 22, 24, 3) & (L.img[..., 3] > 0), L.rect(24, 20, 40, 20), "#cc6a1a", alcance=3, fuerza=0.25)
    L.capa(L.plano(L.elipse(32, 20.5, 21, 1.6), "#0e0c14"), contorno=None)
    for ex in (25, 39):
        dibujo(L, ex - 2, 19, [".o.o.", "oyway"], {"o": "#cc3a1a", "y": "#ffd84a", "w": "#fff6c4", "a": "#f2701f"})
    # tapa ladeada con su ribete y el pomo de madera torneada
    tapa = L.poly([(9, 17), (54, 13), (55, 16), (10, 20)])
    L.capa(L.volumen(tapa, R["hierro"], plano=1.2, dither=0.25))
    linea(L, [(10, 17), (54, 13)], "#c8ccd8")
    cup = L.elipse(32, 12, 15, 4)
    L.capa(L.volumen(cup, R["hierro"], dither=0.3), sin=tapa)
    for x, y in [(22, 11), (26, 10), (38, 10)]: L.pon([(x, y)], "#e0e4ec")
    dibujo(L, 28, 2, ["..kkk..", ".kwhmk.", "kwhhmdk", ".khmdk.", "..kmk..", ".kmhdk.", ".kkkkk."],
           {"k": "#17121f", "w": "#f0c890", "h": "#c48a4c", "m": "#a06a34", "d": "#583418"})
    # vapor que se escapa en volutas
    for pts in [[(9, 16), (7, 14), (8, 12), (6, 10), (7, 8)], [(55, 12), (57, 10), (56, 8), (58, 6)]]:
        for j, p in enumerate(pts):
            if j < 3 or j % 2 == 0: L.pon([p], "#8a84a0" if j < 2 else "#5c5670")
    return L


def t08():  # Murciélago con alas de hielo, vuela
    L = Lienzo(64, 48); rnd = random.Random(9)
    luz_hielo = np.array([-0.4, -0.7, 0.6]) / np.linalg.norm([-0.4, -0.7, 0.6])
    for d in (-1, 1):
        P_ = lambda x, y: (32 + d * x, y)
        ala = L.poly([P_(6, 14), P_(16, 6), P_(30, 3), P_(31, 10), P_(27, 24), P_(22, 20), P_(18, 28), P_(13, 22), P_(8, 26)])
        m, col = L.volumen(ala, R["hielo"], dither=0.25, luz=luz_hielo)
        L.capa((m, col))
        for a, b in [((16, 6), (22, 20)), ((30, 3), (27, 24)), ((16, 6), (13, 22)), ((30, 3), (18, 28))]:
            linea(L, [P_(*a), P_(*b)], "#2f7fcc")                                   # varillas
        for a, b in [((20, 9), (24, 13)), ((26, 7), (24, 12)), ((12, 15), (15, 18))]:
            linea(L, [P_(*a), P_(*b)], "#f4fcff")                                   # grietas brillantes del hielo
        for x, y, ln in [(22, 20, 4), (18, 28, 3), (13, 22, 4), (27, 24, 5), (8, 26, 3), (25, 22, 2)]:
            L.capa(L.volumen(L.poly([P_(x - 1, y), P_(x + 1, y), P_(x, y + ln)]), R["hielo"][1:], dither=0.1), contorno=INK)
            L.pon([P_(x, y + ln - 1)], "#f4fcff")
        dibujo(L, 32 + d * 30 - (1 if d < 0 else 0), 1, ["kk", "kh"] if d < 0 else ["kk", "hk"], {"k": "#17121f", "h": "#d8f4ff"})  # garfio del ala
    # cuerpo peludo con borde de mechones y pecho más claro
    cuerpo = L.elipse(32, 22, 8, 11)
    for k in range(10):                                                              # mechones del contorno
        a = k / 10 * 2 * np.pi
        cuerpo |= L.elipse(32 + 8.5 * np.cos(a), 22 + 11 * np.sin(a), 1.4, 1.4)
    m, col = L.volumen(cuerpo, R["pelo_m"], dither=0.3)
    for y in range(11, 35):
        for x in range(22, 43):
            if m[y, x] and (x + y * 2) % 4 == 0: col[y, x] = (col[y, x] * 0.8).astype(np.uint8)
    L.capa((m, col))
    pecho = L.poly([(27, 24), (37, 24), (32, 33)])
    m2, c2 = L.volumen(pecho, ["#b8b0d8", "#968cbc", "#7a70a0", "#5c5480"], dither=0.3)
    L.img[m2, :3] = c2[m2]
    for x, y in [(27, 14), (28, 16), (36, 13), (25, 20), (38, 18), (30, 30), (34, 29)]: L.pon([(x, y)], "#d8f4ff")
    # orejas con el interior escarchado
    for d in (-1, 1):
        L.capa(L.volumen(L.poly([(32 + d * 2.5, 14), (32 + d * 7.5, 14), (32 + d * 6.5, 2)]), R["pelo_m"], dither=0.2))
        linea(L, [(32 + d * 5, 12), (32 + d * 6, 6)], "#9bdcff"); L.pon([(32 + d * 5, 13)], "#58b4ec")
    # cara: ojos helados, hoja nasal, boca con colmillos
    P2 = {"k": "#17121f", "w": "#f4fcff", "b": "#9bdcff", "d": "#2f7fcc", "n": "#221f34", "m": "#4c4670", "r": "#6a2a48"}
    dibujo(L, 27, 17, ["kbw.....wbk", ".kd.....dk."], P2)
    dibujo(L, 30, 19, [".mkm.", "mknkm", ".kkk."], P2)                              # hoja nasal
    dibujo(L, 29, 22, ["krrrrrk", "kw.r.wk", ".w...w."], P2)                        # boca y colmillos
    # patas encogidas con garras
    for x in (29, 35):
        dibujo(L, x - 1, 33, [".k.", "kmk", "k.k"], P2)
    for x, y in [(4, 36), (60, 34), (10, 42), (52, 44), (32, 46), (20, 39), (45, 40)]:
        dibujo(L, x - 1, y - 1, [".b.", "bwb", ".b."] if (x + y) % 3 == 0 else ["w"], P2)
    return L


def t10():  # Planta con dientes que asoma del suelo
    L = Lienzo(64, 56); rnd = random.Random(10)
    # montículo de tierra con raíces
    mont = L.elipse(32, 53, 26, 5)
    m, col = L.volumen(mont, R["tierra"], dither=0.4)
    L.capa((m, col))
    for pts in [[(18, 51), (15, 53), (12, 54)], [(44, 51), (48, 52), (51, 54)], [(30, 54), (28, 55)]]:
        L.pon(pts, "#7e5a36")
    for _ in range(14):
        x, y = rnd.randint(10, 54), rnd.randint(50, 55)
        if m[y, x]: L.pon([(x, y)], rnd.choice(["#281a10", "#a07a4c"]))
    # hojas anchas a los lados: borde dentado, nervios y la punta enroscada
    for d in (-1, 1):
        X = lambda x: 32 + d * x
        contorno_h = [(3, 49), (8, 44), (14, 40), (20, 37), (25, 36), (29, 37), (28, 40), (24, 44), (17, 48), (10, 51), (4, 51)]
        dentado = []
        for k, (x, y) in enumerate(contorno_h):
            dentado.append((X(x), y))
            if 2 <= k <= 5: dentado.append((X(x + 1.5), y - 2))                     # dientes del borde de arriba
        hm = L.poly(dentado)
        m, col = L.volumen(hm, R["planta"], dither=0.3)
        L.capa((m, col))
        linea(L, [(X(5), 50), (X(12), 46), (X(20), 41), (X(26), 39)], "#285224")    # nervio central en relieve
        linea(L, [(X(5), 49), (X(12), 45), (X(20), 40), (X(25), 38)], "#c8ec88")
        for x0, y0 in [(9, 47), (14, 44), (19, 41)]:                                 # nervios secundarios
            linea(L, [(X(x0), y0 - 1), (X(x0 + 2), y0 - 4)], "#a8d870")
            linea(L, [(X(x0), y0 + 1), (X(x0 + 3), y0 + 3)], "#285224")
        L.pon([(X(27), 37), (X(28), 38)], "#b4e06a")                                 # punta enroscada con luz
        L.pon([(X(26), 39), (X(27), 40)], "#285224")
        for x, y in [(16, 43), (22, 39)]: L.pon([(X(x), y)], "#a03a2a")              # manchas rojizas
    # tallo grueso y curvado
    tallo = L.poly([(28, 50), (34, 50), (37, 36), (34, 28), (29, 28), (31, 37)])
    m, col = L.volumen(tallo, R["planta"], dither=0.3)
    L.capa((m, col))
    for y in (46, 40, 34): L.pon([(31 + (y < 40), y), (32 + (y < 40), y)], "#285224")
    for x, y, d in [(28, 44, -1), (35, 39, 1), (29, 33, -1)]:                            # espinas
        L.pon([(x + d, y), (x + 2 * d, y - 1)], "#d4e890"); L.pon([(x + d, y + 1)], "#285224")
    # cabeza: dos mandíbulas abiertas de frente
    sup = L.poly([(10, 18), (20, 6), (32, 2), (44, 6), (54, 18), (44, 16), (32, 14), (20, 16)])
    inf = L.poly([(12, 23), (20, 26), (32, 28), (44, 26), (52, 23), (46, 33), (32, 37), (18, 33)])
    boca = L.poly([(14, 18), (20, 16), (32, 14), (44, 16), (50, 18), (48, 24), (44, 26), (32, 28), (20, 26), (16, 24)])
    L.capa(L.volumen(boca, R["boca"], dither=0.3))
    L.capa(L.plano(L.elipse(32, 21, 9, 4), "#2a0810"), contorno=None)              # garganta
    L.capa(L.plano(L.elipse(32, 21.5, 5, 2.2), "#14040a"), contorno=None)
    for (m_, rmp) in [(sup, R["planta"]), (inf, R["planta"][1:])]:
        m, col = L.volumen(m_, rmp, dither=0.3)
        L.capa((m, col))
    for x, y in [(24, 10), (40, 10), (32, 7), (22, 31), (42, 31)]:                   # manchas rojizas
        L.pon([(x, y), (x + 1, y)], "#a03a2a")
    for k, x in enumerate(range(17, 48, 4)):                                        # dientes arriba y abajo
        yt = 16 + (1 if 22 < x < 42 else 0) - (1 if x in (17, 45) else 0)
        L.pon([(x, yt), (x + 1, yt), (x, yt + 1)], "#f4f0e0"); L.pon([(x + 1, yt + 1)], "#b8ad96")
        yb = 26 + (1 if 22 < x < 42 else 0)
        L.pon([(x + 2, yb), (x + 3, yb), (x + 3, yb - 1)], "#f4f0e0"); L.pon([(x + 2, yb - 1)], "#b8ad96")
    L.pon([(26, 23), (26, 24), (26, 25), (38, 24), (38, 25)], "#c8e8a0")           # baba
    # pelos de la trampa a lo largo del labio de arriba y de abajo
    for d in (-1, 1):
        for x, y in [(11, 17), (13, 13), (16, 10), (19, 7), (23, 5), (27, 3)]:
            X = 32 + d * (32 - x)
            linea(L, [(X, y), (X - d * 2, y - 3)], "#d4e890"); L.pon([(X - d * 2, y - 3)], "#f4f0c0")
        for x, y in [(13, 25), (16, 29), (20, 32), (25, 34)]:
            X = 32 + d * (32 - x)
            linea(L, [(X, y), (X - d * 2, y + 3)], "#b4e06a")
    # venas rojas en la cara interna y gotas de jugo
    for pts in [[(19, 18), (23, 19), (25, 18)], [(39, 18), (42, 19), (45, 18)], [(19, 24), (23, 23)], [(41, 23), (45, 24)]]:
        linea(L, pts, "#6a101c")
    L.pon([(25, 27), (25, 28), (25, 29), (39, 27), (39, 28)], "#c8e8a0"); L.pon([(25, 30), (39, 29)], "#e8f8c8")
    return L


def t11():  # Capa y sombrero sobre un cuerpo de niebla
    L = Lienzo(60, 66); rnd = random.Random(12)
    # niebla de abajo: jirones que se enroscan y se deshacen
    base = L.poly([(16, 46), (42, 46), (40, 54), (34, 52), (31, 60), (27, 53), (22, 58), (19, 51)])
    m, col = L.volumen(base, R["niebla"][1:], dither=0.35)
    L.capa((m, col), contorno=None)
    for pts in [[(19, 51), (15, 55), (12, 54), (11, 51), (13, 50)], [(40, 53), (45, 57), (48, 56), (48, 53), (46, 52)],
                [(31, 60), (30, 63), (27, 64), (25, 62)], [(22, 58), (20, 62), (17, 63)]]:
        for j, p in enumerate(pts):
            L.pon([p], "#bcb8cc" if j < 2 else "#948fa8")
            if j < len(pts) - 1: L.pon([(p[0], p[1] + 1)], "#6c6684")
    from arte import BAYER as B
    fade = np.clip((L.yy - 50) / 14, 0, 1)
    L.img[(B[L.yy % 4, L.xx % 4] < fade * 0.8) & (L.img[..., 3] > 0) & (L.yy > 52)] = 0
    # capa con broche, pliegues y bajo desgarrado
    capa = L.poly([(18, 18), (42, 18), (48, 32), (50, 48), (45, 46), (42, 50), (38, 46), (33, 51), (29, 46), (24, 50), (20, 46), (15, 49), (10, 48), (12, 32)])
    m, col = L.volumen(capa, R["capa"], dither=0.3)
    for x in (19, 25, 35, 42):
        for y in range(26, 50):
            if m[y, x]:
                col[y, x] = (col[y, x] * 0.7).astype(np.uint8)
                if m[y, x - 1]: col[y, x - 1] = (col[y, x - 1] * 1.15).clip(0, 255).astype(np.uint8)
    L.capa((m, col))
    for x, y in [(26, 47), (39, 48), (16, 46)]: L.pon([(x, y), (x + 1, y + 1)], "#1a182a")   # rotos
    dibujo(L, 28, 22, [".kk.", "kwyk", "kydk", ".kk."], {"k": "#17121f", "w": "#fff6b0", "y": "#f0b424", "d": "#86520c"})  # broche
    # brazo de niebla empuñando una daga con guarda
    brazo = L.poly([(13, 30), (6, 35), (7, 38), (15, 34)])
    L.capa(L.volumen(brazo, R["niebla"][1:], dither=0.3))
    dibujo(L, 0, 30, ["w.....", ".lk...", "..lk..", "...gg.", "..ggbg", "....bb"],
           {"w": "#ffffff", "l": "#d0d8e6", "k": "#566078", "g": "#f0b424", "b": "#583418"})
    # cabeza de niebla, pañuelo con nudo y la sombra del ala
    L.capa(L.volumen(L.elipse(30, 15, 7, 6.5), R["niebla"][2:], dither=0.3))
    panu = L.poly([(23, 15), (37, 15), (36, 21), (30, 24), (24, 21)])
    m, col = L.volumen(panu, R["rojo"], dither=0.3)
    L.capa((m, col))
    for x, y in [(26, 17), (29, 19), (32, 17), (34, 19), (28, 21)]: L.pon([(x, y)], "#ffb0a0")   # lunares
    L.capa(L.volumen(L.poly([(37, 16), (41, 18), (40, 20), (37, 19)]), R["rojo"], dither=0.2))   # nudo
    L.capa(L.plano(L.rect(24, 12, 36, 15), "#120f1e"), contorno=None)
    # sombrero con pluma
    ala = L.elipse(30, 10, 16, 2.6)
    L.capa(L.volumen(ala, R["capa"], plano=1.2, dither=0.3))
    copa = L.poly([(22, 9), (38, 9), (36, 1), (24, 1)])
    m, col = L.volumen(copa, R["capa"], dither=0.3)
    L.capa((m, col))
    L.pon([(x, 8) for x in range(23, 38)], "#7a2428"); L.pon([(x, 7) for x in range(23, 38) if x % 3 == 0], "#a83a34")
    pluma = [(38, 7), (40, 5), (42, 3), (44, 2), (46, 1)]
    linea(L, pluma, "#d8d4e8")
    for x, y in pluma[1:]: L.pon([(x, y + 1), (x + 1, y + 1)], "#948fa8")
    L.pon([(25, 2), (26, 2), (24, 4)], "#8a84a8")
    for ex in (27, 33):                                                               # ojos que brillan bajo el ala
        dibujo(L, ex - 1, 13, ["bwb", ".d."], {"b": "#58b4ec", "w": "#e4f6ff", "d": "#2f7fcc"})
    return L


def t12():  # Escarabajo de hojalata que corretea
    L = Lienzo(64, 48); rnd = random.Random(13)
    HJ = {"k": "#17121f", "w": "#ffffff", "l": "#dce4f0", "m": "#aab6c8", "d": "#7c889e", "s": "#566078", "z": "#3a4256"}
    # patas gruesas de chapa: muslo, tibia con espolón y pie en garra
    for d in (-1, 1):
        for (y0, kx, ky, fx, fy) in [(20, 21, 22, 25, 28), (27, 23, 31, 27, 38), (32, 20, 39, 23, 45)]:
            A, K, F = (32 + d * 12, y0), (32 + d * kx, ky), (32 + d * fx, fy)
            L.capa(L.volumen(barra(L, A, K, 3.6), R["hojalata"][1:], dither=0.15))
            L.capa(L.volumen(barra(L, K, F, 2.6), R["hierro"], dither=0.15))
            L.pon([K], "#ffffff"); L.pon([(K[0] + d, K[1] + 1)], "#3a4256")
            mid = ((K[0] + F[0]) // 2 + d, (K[1] + F[1]) // 2)
            L.pon([mid, (mid[0] + d, mid[1] - 1)], "#dce4f0")                      # espolón
            L.pon([(F[0] - 1, F[1]), (F[0] + 1, F[1])], "#17121f")                  # garra
    # caparazón: élitros con grabado, remaches y la llave de cuerda encima
    for d in (-1, 1):
        el = L.poly([(32, 6), (32 + d * 14, 10), (32 + d * 19, 22), (32 + d * 15, 34), (32, 37)])
        m, col = L.volumen(el, R["hojalata"], dither=0.25)
        L.capa((m, col))
        linea(L, [(32 + d * 4, 10), (32 + d * 12, 14), (32 + d * 15, 23), (32 + d * 12, 31), (32 + d * 4, 34)], "#7c889e")   # grabado
        for x, y in [(32 + d * 8, 12), (32 + d * 15, 19), (32 + d * 13, 28), (32 + d * 6, 32)]:
            L.pon([(x, y)], "#ffffff"); L.pon([(x, y + 1)], "#3a4256")
        for x, y in [(32 + d * 9, 20), (32 + d * 10, 24)]: L.pon([(x, y), (x + d, y)], "#566078")   # rayas de chapa
    L.pon([(32, y) for y in range(7, 37)], "#3a4256")
    for x, y in [(25, 11), (24, 12), (23, 14), (22, 16), (21, 18)]: L.pon([(x, y)], "#ffffff")
    dibujo(L, 27, 0, [".kkk.kkk.", "kllmkmldk", "kldkkkdsk", ".kkkmkkk.", "....m....", "...kmk..."], HJ)   # llave de cuerda
    # cabeza con cuerno de rinoceronte, mandíbulas dentadas, ojos de cristal ámbar y antenas segmentadas
    cab = L.elipse(32, 36, 9.5, 6)
    L.capa(L.volumen(cab, R["hierro"], dither=0.25))
    cuerno = L.poly([(30, 34), (34, 34), (33.5, 26), (35, 22), (32.5, 24), (31, 28)])
    L.capa(L.volumen(cuerno, R["hojalata"][1:], dither=0.2))
    L.pon([(31, 31), (31, 29)], "#ffffff")
    for d in (-1, 1):
        dibujo(L, 32 + d * 6 - (3 if d < 0 else 0), 39, ["kkkk", "kmmlk", ".kdmk", "..kk."] if d > 0 else ["kkkk", "klmmk", "kmdk.", ".kk.."], HJ)
        dibujo(L, 32 + d * 5 - 2, 33, [".kk.", "kayk", "korK", ".kk."].copy(),
               {"k": "#17121f", "a": "#fff6c4", "y": "#ffd84a", "o": "#ffb43c", "r": "#cc6a1a", "K": "#17121f"})
        linea(L, [(32 + d * 4, 31), (32 + d * 6, 28), (32 + d * 8, 26), (32 + d * 11, 25)], "#566078")
        for x, y in [(32 + d * 6, 28), (32 + d * 8, 26)]: L.pon([(x, y)], "#aab6c8")
    return L


def j01():  # Dama gigante de niebla con corona de humo (jefe)
    L = Lienzo(72, 84); rnd = random.Random(14)
    # vestido que se deshace en jirones
    ves = L.poly([(26, 30), (46, 30), (52, 50), (60, 70), (54, 68), (50, 78), (44, 72), (38, 82), (32, 74), (26, 80), (20, 70), (12, 72), (18, 52)])
    m, col = L.volumen(ves, R["niebla"], dither=0.4)
    for x in (24, 30, 36, 42, 48):                                                   # pliegues verticales
        for y in range(36, 80):
            if m[y, x] and (y // 3) % 2 == 0: col[y, x] = (col[y, x] * 0.86).astype(np.uint8)
    L.capa((m, col))
    # bajo transparente: se pierde en tramado
    from arte import BAYER
    fade = np.clip((L.yy - 62) / 20, 0, 1)
    quita = (BAYER[L.yy % 4, L.xx % 4] < fade) & (L.img[..., 3] > 0)
    L.img[quita] = 0
    # mangas largas que caen y se funden con el vestido
    bI = L.poly([(27, 31), (18, 40), (12, 56), (8, 66), (14, 64), (20, 50), (29, 38)])
    bD = L.poly([(45, 31), (54, 40), (60, 56), (64, 66), (58, 64), (52, 50), (43, 38)])
    m, col = L.volumen(bI | bD, R["niebla"][1:], dither=0.4)
    L.capa((m, col))
    for x, y in [(10, 62), (12, 60), (62, 62), (60, 60)]:
        L.pon([(x, y)], R["niebla"][4])
    # melena larga de niebla que cae por los hombros
    pelo = L.poly([(26, 14), (36, 7), (46, 14), (50, 30), (52, 46), (46, 40), (42, 32), (30, 32), (26, 40), (20, 46), (22, 30)])
    m, col = L.volumen(pelo, R["niebla"][2:], dither=0.4)
    for x in (24, 28, 44, 48):
        for y in range(18, 46):
            if m[y, x] and y % 4: col[y, x] = (col[y, x] * 0.85).astype(np.uint8)
    L.capa((m, col))
    # cara alargada y pálida, ojos huecos sin brillo
    cara = L.poly([(31, 14), (41, 14), (42, 22), (39, 29), (36, 31), (33, 29), (30, 22)])
    L.capa(L.volumen(cara, R["niebla"][:4], dither=0.3))
    for ex in (33, 39):
        L.capa(L.plano(L.poly([(ex - 2, 19), (ex + 2, 19), (ex + 1, 22), (ex - 1, 22)]), "#2a2640"), contorno=None)
    L.pon([(32, 23), (40, 23)], "#948fa8")
    L.pon([(35, 27), (36, 27), (37, 27)], "#6c6684")
    # corona: aro labrado con gemas frías y cinco agujas de humo que se enroscan y se deshacen
    for k, (x, h, lean) in enumerate([(28, 7, -2), (32, 10, -1), (36, 13, 0), (40, 10, 1), (44, 7, 2)]):
        ag = L.poly([(x - 1.8, 14), (x + 1.8, 14), (x + lean * .6 + .6, 14 - h * .6), (x + lean, 14 - h), (x + lean * .6 - .6, 14 - h * .6)])
        L.capa(L.volumen(ag, R["negro"], dither=0.2))
        tx, ty = int(round(x + lean)), 14 - h
        L.pon([(tx, ty + 1)], "#9bdcff"); L.pon([(tx, ty + 2)], "#58b4ec")         # gema en la punta
        d = -1 if lean < 0 else 1
        humo = [(tx, ty - 1), (tx + d, ty - 2), (tx + d, ty - 3), (tx, ty - 4), (tx - d, ty - 5)]
        for j, p in enumerate(humo):                                                  # voluta que se deshace
            if j < 3 or (p[0] + p[1]) % 2 == 0:
                L.pon([p], "#6c6684" if j < 2 else "#4c4766")
    aro = L.rect(26, 13, 46, 16)
    m, col = L.volumen(aro, R["negro"], plano=2, dither=0.2)
    L.capa((m, col))
    L.pon([(x, 14) for x in range(27, 46) if x % 2 == 0], "#8a84a8")                # filigrana
    L.pon([(x, 15) for x in range(27, 46) if x % 2 == 1], "#5c5670")
    for gx, big in ((30, 0), (36, 1), (42, 0)):                                       # gemas del aro
        gem = [".k.", "kwk", ".k."] if not big else ["..k..", ".kwgk", "kwggk", ".kgbk", "..k.."]
        dibujo(L, gx - (2 if big else 1), 13 - (1 if big else 0), gem, {"k": "#17121f", "w": "#e4f6ff", "g": "#9bdcff", "b": "#2f7fcc"})
    # collar de gemas y borde del escote
    for x in range(28, 45):
        y = 31 + int(2.2 * (1 - ((x - 36) / 8.5) ** 2))
        L.pon([(x, y)], "#948fa8")
        if x % 3 == 0: L.pon([(x, y + 1)], "#9bdcff")
    dibujo(L, 35, 33, [".k.", "kgk", "kbk", ".k."], {"k": "#17121f", "g": "#9bdcff", "b": "#2f7fcc"})
    # escarcha bordada en el vestido
    for x0, y0 in [(22, 46), (30, 52), (42, 48), (48, 56), (26, 58), (38, 60)]:
        for dx, dy in [(0, 0), (1, -1), (-1, -1), (1, 1), (-1, 1), (0, -2), (0, 2), (2, 0), (-2, 0)]:
            if L.img[y0 + dy, x0 + dx, 3]: L.pon([(x0 + dx, y0 + dy)], "#f4fcff" if (dx, dy) == (0, 0) else "#c8e4f4")
    # volutas sueltas
    for x, y in [(6, 40), (8, 38), (64, 30), (66, 28), (4, 60), (68, 66)]:
        L.pon([(x, y)], "#bcb8cc")
    return L


VILLANOS = {"T01": t01, "T02": t02, "T03": t03, "T04": t04, "T05": t05, "T06": t06, "T07": t07,
            "T08": t08, "J01": j01, "T10": t10, "T11": t11, "T12": t12}

if __name__ == "__main__":
    import sys
    sel = sys.argv[1:] or list(VILLANOS)
    for k in sel:
        im = VILLANOS[k]().png(); im.save(rutas.sprite_1x(k))
        b = im.resize((im.width * 8, im.height * 8), Image.NEAREST)
        bg = Image.new("RGBA", b.size, (40, 36, 52, 255)); bg.alpha_composite(b); bg.save(f"v_{k}.png")
