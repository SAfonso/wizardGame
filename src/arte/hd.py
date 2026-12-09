# Prueba a doble resolución (escena 320x288): el mago de espaldas y tres villanos dibujados a 2x,
# con más detalle (texturas, vetas, costuras, reflejos de un píxel). Mismas reglas de estilo:
# tinta #17121f, luz arriba-izquierda, rampas con cambio de tono, tramado suave, nada cartoon.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import Lienzo, rgb, calido, INK, barra, BAYER
from villanos_det import R
import villanos_base2  # noqa: rampas

K = 2  # escala: las coordenadas se escriben en la rejilla de antes y se multiplican


def tonos(ramp, n):
    """Interpola la rampa a n tonos (de claro a oscuro) para sombrear más suave a 2x."""
    c = np.array([rgb(x) for x in ramp], float); t = np.linspace(0, len(c) - 1, n)
    out = [c[int(math.floor(v))] * (1 - (v % 1)) + c[min(len(c) - 1, int(math.floor(v)) + 1)] * (v % 1) for v in t]
    return ["#%02x%02x%02x" % tuple(int(round(z)) for z in o) for o in out]


class HD(Lienzo):
    def E(self, cx, cy, rx, ry): return self.elipse(cx * K, cy * K, rx * K, ry * K)
    def P(self, pts): return self.poly([(x * K, y * K) for x, y in pts])
    def B(self, a, b, w): return barra(self, (a[0] * K, a[1] * K), (b[0] * K, b[1] * K), w * K)
    def px(self, pts, color):                                       # píxeles sueltos, en la rejilla fina
        self.pon(pts, color)
    def trazo(self, pts, color):                                    # línea de un píxel fino entre puntos (rejilla fina)
        for (a, b) in zip(pts, pts[1:]):
            n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
            for k in range(n + 1):
                self.pon([(round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n))], color)


def sin_tinta(L, m): return m & ~np.all(L.img[..., :3] == np.array(INK), axis=2)


def ruido(L, m, n, colores, rnd):
    ys, xs = np.where(m)
    for _ in range(n):
        k = rnd.randrange(len(xs)); L.pon([(xs[k], ys[k])], rnd.choice(colores))


# ---------------------------------------------------------------- mago de espaldas (112x144)
def mago():
    L = HD(56 * K, 72 * K); rnd = random.Random(21)
    gris = tonos(["#e0e0ea", "#b2b2c0", "#8e8e9e", "#6c6c7c", "#4e4e5c", "#2c2c38"], 8)
    capa_r = tonos(["#8a8aa0", "#5e5e72", "#46465a", "#323244", "#1c1c2a"], 8)
    pelo = tonos(["#fffcf4", "#e4dcc8", "#b8ad96", "#7a705e"], 6)
    madera = tonos(["#e4b474", "#b47c40", "#8e5c2c", "#6a421e", "#3a2410"], 7)
    piel = tonos(["#f6cca6", "#e0a982", "#c98b6c", "#8a4a40"], 5)
    # bastón: vetas finas, nudos con anillo y pomo retorcido
    palo = L.rect(88, 28, 93, 143)
    m, col = L.volumen(palo, madera, plano=1, dither=0.2)
    for y in range(30, 143, 3): col[y, 90 + (y // 7) % 2] = rgb(madera[5])
    L.capa((m, col))
    for y in (50, 84, 118):
        L.capa(L.volumen(L.elipse(90.5, y, 4.2, 2.2), madera, dither=0.1)); L.px([(88, y - 1)], madera[0])
    pomo = L.P([(41, 14), (49, 14), (50, 9), (47, 4), (44, 3), (41, 6), (42, 10)])
    L.capa(L.volumen(pomo, madera, dither=0.1))
    L.trazo([(86, 12), (89, 16), (92, 20), (95, 16), (93, 12)], madera[6]); L.trazo([(84, 18), (88, 22)], madera[6])
    L.px([(86, 10), (85, 12), (87, 9)], madera[0])
    # capa con pliegues suaves, dobladillo cosido y un remiendo
    capa = L.P([(14, 34), (38, 34), (43, 50), (46, 72), (6, 72), (9, 50)])
    m, col = L.volumen(capa, capa_r, ao=0.25, dither=0.3)
    for x0 in (30, 42, 54, 66, 78):                                          # pliegues: sombra y borde de luz
        for y in range(80, 144):
            x = x0 + int(3 * math.sin(y / 9 + x0))
            if m[y, x]:
                col[y, x] = (col[y, x] * 0.7).astype(np.uint8)
                if m[y, x + 1]: col[y, x + 1] = (col[y, x + 1] * 0.85).astype(np.uint8)
                if m[y, x - 1]: col[y, x - 1] = np.clip(col[y, x - 1] * 1.15, 0, 255).astype(np.uint8)
    L.capa((m, col))
    for x in range(14, 92, 3):                                                # puntadas del dobladillo
        L.px([(x, 139)], capa_r[1])
    remiendo = L.rect(56, 108, 67, 119) & m
    L.capa(L.volumen(remiendo, tonos(["#7a6a8a", "#5a4c6a", "#3c324a"], 5), plano=2, dither=0.2))
    for x in range(56, 68, 2): L.px([(x, 107), (x, 120)], "#c8b890")
    for y in range(108, 120, 2): L.px([(55, y), (68, y)], "#c8b890")
    # hombros de la túnica, cordón con broche de latón
    for d in (-1, 1):
        L.capa(L.volumen(L.E(26 + d * 11, 37, 6, 4.5), gris, dither=0.25))
    for x in range(34, 72):
        L.px([(x, 70)], "#b89f78" if x % 3 else "#dcc8a2"); L.px([(x, 71)], "#6e5a40")
    L.capa(L.volumen(L.elipse(52, 71, 3, 2.4), tonos(R["oro"], 5), dither=0.1)); L.px([(51, 70)], "#ffffff")
    # brazo hacia el bastón y mano con dedos
    manga = L.P([(33, 36), (41, 40), (44, 46), (40, 48), (34, 42)])
    m, col = L.volumen(manga, gris, dither=0.25); L.capa((m, col))
    L.trazo([(70, 76), (80, 84), (84, 90)], gris[6])
    mano = L.elipse(88, 92, 6, 5.6); L.capa(L.volumen(mano, piel, dither=0.15))
    for y in (89, 92, 95): L.trazo([(84, y), (91, y)], piel[3])
    L.px([(86, 88), (87, 88)], piel[0])
    # pelo largo y blanco, mechón a mechón
    pelo_m = L.P([(16, 25), (36, 25), (37, 33), (35, 41), (33, 38), (31, 45), (28, 40), (26, 47), (24, 40), (21, 45), (19, 38), (17, 42), (15, 33)])
    m, col = L.volumen(pelo_m, pelo, dither=0.25)
    for x0 in range(33, 74, 3):
        for y in range(52, 94):
            x = x0 + int(1.5 * math.sin(y / 6 + x0 * 0.7))
            if m[y, x] and (y + x0) % 7: col[y, x] = (col[y, x] * 0.8).astype(np.uint8)
    L.capa((m, col))
    for x0 in (38, 50, 60):
        L.trazo([(x0, 54), (x0 - 1, 66), (x0 + 1, 78)], pelo[0])
    # sombrero: ala ancha con canto, cono de tela con arrugas, cinta con hebilla
    ala = L.E(26, 24, 22, 4.5)
    m, col = L.volumen(ala, gris, plano=1.0, dither=0.25); L.capa((m, col))
    for x in range(16, 90):
        if m[54, x]: L.px([(x, 54)], gris[7])
        if m[53, x] and x % 4 == 0: L.px([(x, 53)], gris[6])
    cono = L.P([(15, 23), (37, 23), (34, 14), (30, 8), (26, 4), (21, 1), (17, 2), (19, 6), (19, 13)])
    m, col = L.volumen(cono, gris, dither=0.3); L.capa((m, col))
    for pts in [[(58, 30), (62, 34), (60, 40)], [(48, 20), (52, 26)], [(66, 40), (70, 44)], [(40, 30), (42, 36)]]:
        L.trazo(pts, gris[6]); L.trazo([(x - 1, y) for x, y in pts], gris[1])
    banda = m & (L.yy >= 39) & (L.yy <= 46)
    mb, cb = L.volumen(banda, tonos(["#6c6c7c", "#42424f", "#22222c"], 6), plano=2, dither=0.2)
    L.img[banda, :3] = cb[banda]
    L.trazo([(31, 38), (74, 38)], "#22222c")
    hebilla = L.rect(47, 39, 54, 46)
    L.img[hebilla & ~L.rect(49, 41, 52, 44), :3] = rgb("#c8a040"); L.px([(47, 39), (48, 39)], "#ffe9a0")
    L.trazo([(40, 16), (42, 12), (44, 8)], gris[0])                                 # luz en la arista
    return L


# ---------------------------------------------------------------- gelatina (128x104)
def gelatina():
    L = HD(64 * K, 52 * K); rnd = random.Random(6)
    gel = tonos(["#e8ffb8", "#a8e868", "#78c844", "#50a030", "#347624", "#1a4414"], 9)
    gota = L.P([(4, 50), (6, 34), (13, 20), (22, 11), (33, 8), (44, 12), (53, 22), (58, 36), (60, 50)])
    m, col = L.volumen(gota, gel, dither=0.35)
    L.capa((m, col))
    # profundidad: más denso hacia el centro y el fondo; borde interior más claro (luz que atraviesa)
    nucleo = L.E(32, 32, 16, 11) & m
    L.img[nucleo, :3] = (L.img[nucleo, :3] * 0.85).astype(np.uint8)
    borde = m & ~ndimage.binary_erosion(m, iterations=3) & (L.yy < 90)
    L.img[sin_tinta(L, borde), :3] = np.clip(L.img[sin_tinta(L, borde), :3] * 1.12 + 8, 0, 255).astype(np.uint8)
    # cosas atrapadas: una llave, una moneda, una espina de pez, vistas a través del verde
    for x, y in [(26, 78), (27, 78), (28, 78), (29, 78), (30, 78), (31, 78), (32, 78), (33, 78), (34, 78), (35, 78)]:
        L.px([(x, y)], "#8a8040")
    L.capa(L.volumen(L.elipse(24, 78, 3, 3), ["#c8b860", "#a09040", "#706020"]), contorno="#3a5a20")
    L.px([(24, 78)], "#5a7a30"); L.px([(33, 79), (35, 79)], "#8a8040")
    L.capa(L.volumen(L.elipse(86, 84, 3.4, 2.4), ["#e8c860", "#b89030", "#806020"]), contorno="#3a5a20"); L.px([(85, 83)], "#fff0b0")
    L.trazo([(66, 62), (78, 60)], "#c8d8a0")
    for x in range(68, 78, 2): L.px([(x, 59), (x, 63)], "#c8d8a0")
    for x, y, r in [(40, 52, 3), (92, 48, 2.4), (72, 88, 2.8), (56, 32, 2), (104, 68, 2), (30, 66, 1.6), (80, 40, 1.4)]:   # burbujas
        b = L.elipse(x, y, r, r) & m
        L.img[b, :3] = rgb(gel[2]); L.img[b & ~ndimage.binary_erosion(b), :3] = rgb(gel[1])
        L.px([(int(x - r / 2), int(y - r / 2))], "#f8ffe8")
    cara_gelatina(L, m, gel)
    # brillos especulares nítidos arriba-izquierda y reflejo del borde
    L.trazo([(28, 42), (31, 37), (35, 33), (39, 30), (43, 27)], "#f8ffe8")
    L.trazo([(29, 44), (32, 39), (36, 35)], "#d8ffa0")
    L.trazo([(60, 22), (66, 21)], "#f8ffe8")
    L.trazo([(98, 40), (104, 50), (108, 62)], "#c8f090")
    for x, y in [(22, 60), (20, 72)]: L.px([(x, y)], "#f8ffe8")
    gote = L.poly([(115, 76), (118, 76), (118.5, 84), (117, 87), (115.5, 84)])           # goterón resbalando
    L.capa(L.volumen(gote, gel[1:], dither=0.1), contorno=None)
    charco = L.E(32, 50.5, 30, 1.6)
    L.capa(L.volumen(charco, gel[3:], dither=0.2), contorno=None)
    for x, y in [(9, 48), (57, 47)]:
        L.capa(L.volumen(L.E(x, y, 1.5, 1.8), gel[1:], dither=0.1))
    return L


def cara_gelatina(L, m, gel):
    """Cara de dibujo de la gelatina: presumida y temblona («¡bloing!»). Ojos enormes y brillantes con el párpado
    de arriba entornado, de quien se sabe guapa, y el borde de abajo subido por los mofletes; colorete, rayitas de
    temblor junto a los ojos y una boquita pequeña y pícara de lado. Se pinta con ojo_dibujo sobre el lienzo antiguo."""
    from villanos_hd import ojo_dibujo
    from hd2 import Comp
    C = Comp(L.w, L.h); C.rgb = L.img[..., :3]; C.dueno = np.where(L.img[..., 3] > 0, 0, -1)
    dentro = m & ~ndimage.binary_dilation(~m, iterations=2)
    IRIS = ["#d8ffb0", "#9ef070", "#5cc848", "#2e9a3a", "#16642c", "#0a3a1c"]
    for x0, s in ((48.0, 1), (80.0, -1)):
        C.oscurece(C.elipse(x0 + 0.8, 51.6, 11.2, 12.0) & dentro, 0.86)             # la gelatina se espesa alrededor
        ojo_dibujo(C, x0, 50.0, 9.6, 11.0, IRIS, s, ceno=0.38, inclina=-0.25, mejilla=0.34, almendra=0.15,
                   pupila="#06200e", pupila_t=0.9, mira=(s * 0.8, 0.0), linea="#0e2410",
                   blanco=("#fbfff0", "#e8f6d0", "#b8d8a0"), solo=dentro)
        # tercer brillo, el de la presumida: una estrellita en el iris
        ix, iy = x0 + s * 0.8 + s * 9.6 * 0.08 + 2.6, 50.0 + 11.0 * 0.12 + 1.4
        C.px([(ix, iy - 1), (ix - 1, iy), (ix, iy), (ix + 1, iy), (ix, iy + 1)], "#ffffff")
        # mofletes: colorete de dibujo, un velo rosado con tres rayitas encima y un brillito
        mx = x0 - s * 1.5
        C.tinte(C.elipse(mx, 63.8, 6.4, 3.0) & dentro, "#ff7c98", 0.3)
        for k in (-3, 0, 3):
            C.trazo([(mx + k - 0.8, 65.2), (mx + k + 1.0, 62.4)], "#ff9cb4", solo=dentro)
        # rayitas de temblor junto al ojo, por fuera: ¡bloing!
        xo = x0 - s * 12.6
        for dy, l in ((-6.0, 2.6), (6.0, 2.6)):
            C.trazo([(xo, 50 + dy), (xo - s * l, 50 + dy * 1.25)], gel[4] if s > 0 else gel[0], solo=dentro)
        C.trazo([(xo - s * 0.6, 50), (xo - s * 3.2, 50)], gel[4] if s > 0 else gel[0], solo=dentro)
    # boquita pequeña y pícara, ladeada: sube por un lado y asoma la punta de la lengua
    bo = C.poly([(57.0, 69.6), (60.6, 70.8), (64.0, 70.6), (68.4, 68.2), (69.4, 69.4), (66.6, 73.0), (62.6, 74.0), (59.0, 72.6)]) & dentro
    C.rgb[bo] = np.array([0x1a, 0x3a, 0x14], np.uint8)
    C.rgb[bo & ~ndimage.binary_erosion(bo)] = np.array([0x0c, 0x22, 0x0a], np.uint8)
    lengua = C.elipse(63.6, 73.0, 2.6, 1.6) & bo
    C.rgb[lengua] = np.array([0xe0, 0x6a, 0x7a], np.uint8); C.px([(62.8, 72.6)], "#ffb0bc")
    C.px([(69.6, 67.6), (70.4, 66.8)], gel[5])                                       # el hoyuelo de la comisura que sube
    L.img[..., :3] = C.rgb


# ---------------------------------------------------------------- cañoncito de hierro (128x112)
def canon():
    L = HD(64 * K, 56 * K); rnd = random.Random(28)
    hierro = tonos(["#b8bccc", "#8d91a4", "#6a6e82", "#4c5064", "#2e3140", "#1a1c26"], 9)
    garra_r = tonos(["#8d91a4", "#4c5064", "#1a1c26"], 4)
    def pata(x0, y0, y1):
        p = L.P([(x0, y0), (x0 + 5, y0), (x0 + 4, y1), (x0 + 1, y1)])
        m, col = L.volumen(p, hierro, dither=0.2); L.capa((m, col))
        L.trazo([(x0 * K + 3, y0 * K + 4), (x0 * K + 3, y1 * K - 4)], hierro[1])
        for k in range(3):                                                  # garra de tres dedos, a 2x
            gx = x0 * K - 4 + k * 6
            d = L.P([((gx) / K, (y1 * K) / K), ((gx + 5) / K, (y1 * K) / K), ((gx + 6) / K, (y1 * K + 6) / K), ((gx + 1) / K, (y1 * K + 5) / K)])
            L.capa(L.volumen(d, garra_r, dither=0.1)); L.px([(gx + 2, y1 * K + 1)], hierro[0])
    for x0 in (40, 52): pata(x0, 40, 49)
    tubo = L.P([(6, 22), (14, 20), (44, 18), (56, 20), (61, 27), (60, 35), (54, 41), (44, 42), (14, 39), (6, 37)])
    m, col = L.volumen(tubo, hierro, dither=0.3)
    L.capa((m, col))
    # óxido en manchas con gotera, arañazos, hollín cerca de la boca
    for cx_, cy_ in [(56, 68), (94, 48), (76, 76)]:
        for _ in range(40):
            x, y = cx_ + rnd.randint(-6, 6), cy_ + rnd.randint(-4, 4)
            if m[y, x]: L.px([(x, y)], rnd.choice(["#8a4a2c", "#a85a30", "#6a3020", "#c87040"]))
        for k in range(rnd.randint(3, 6)): L.px([(cx_ + 1, cy_ + 4 + k)], "#8a4a2c")
    for pts in [[(40, 56), (48, 54)], [(66, 64), (72, 66)], [(84, 58), (88, 55)]]: L.trazo(pts, hierro[1])
    hollin = L.elipse(20, 59, 10, 18) & m
    L.img[sin_tinta(L, hollin), :3] = (L.img[sin_tinta(L, hollin), :3] * 0.7).astype(np.uint8)
    for xb in (32, 60, 88):                                                    # aros con remaches de cabeza redonda
        aro = L.rect(xb, 36, xb + 6, 84) & m
        L.capa(L.volumen(aro, hierro, plano=2.5, dither=0.1))
        for y in (46, 58, 70):
            L.capa(L.volumen(L.elipse(xb + 3, y, 1.8, 1.8), hierro[:5], dither=0), contorno=hierro[7]); L.px([(xb + 2, y - 1)], "#ffffff")
    L.trazo([(36, 43), (84, 41)], "#e0e4ee"); L.trazo([(38, 45), (82, 43)], hierro[1])
    # boca: reborde grueso, ánima con estrías y la bala asomando
    L.capa(L.volumen(L.E(7, 29.5, 5, 10), hierro, dither=0.2))
    L.capa(L.plano(L.E(6.5, 29.5, 3, 7.5), "#0c0a12"), contorno=None)
    for y in range(48, 72, 4): L.px([(11, y), (12, y + 1)], "#22202c")
    bala = L.E(6, 31, 2.6, 4)
    L.capa(L.volumen(bala, tonos(R["negro"], 6), dither=0.1), contorno=None)
    L.px([(9, 56), (10, 55)], "#a4a2c0")
    # mirilla con brasa dentro (el ojo) y tornillo de la culata
    L.capa(L.plano(L.rect(96, 51, 107, 57), "#16121a"))
    for x in range(97, 107): L.px([(x, 53), (x, 54)], "#ffb43c" if 99 < x < 104 else "#cc3a1a")
    L.px([(101, 53), (102, 53)], "#fffbe0")
    L.capa(L.volumen(L.elipse(108, 68, 3, 3), hierro, dither=0)); L.trazo([(106, 68), (110, 68)], hierro[7])
    # mecha trenzada con chispa
    L.trazo([(100, 36), (101, 32), (103, 28), (106, 25), (105, 22)], "#583418"); L.trazo([(101, 36), (102, 32)], "#8a5a2c")
    for x, y, c in [(105, 21, "#fffbe0"), (104, 20, "#ffe27a"), (106, 20, "#ffe27a"), (105, 19, "#ffb43c"), (103, 18, "#f2701f"), (108, 17, "#ffb43c"), (101, 16, "#cc3a1a")]:
        L.px([(x, y)], c)
    for x0 in (12, 24): pata(x0, 38, 49)
    for x, y in [(58, 51), (62, 51), (60, 47.5)]:                              # pila de balas
        L.capa(L.volumen(L.E(x, y, 2.4, 2.4), tonos(R["negro"], 6), dither=0.1))
        L.px([(int(x * K) - 2, int(y * K) - 2)], "#a4a2c0")
    for x, y in [(2, 44), (4, 40), (1, 36), (6, 34), (3, 31)]: L.px([(x, y)], "#8a84a0")   # humo del último disparo
    return L


# ---------------------------------------------------------------- tortuga de brasas (128x92)
def tortuga():
    L = HD(64 * K, 46 * K); rnd = random.Random(109)
    bas = tonos(["#8a7a7e", "#5a4c52", "#40363c", "#2c2428", "#16101a"], 8)
    pico = tonos(R["pico"], 6)
    for x0 in (14, 22, 40, 48):                                                 # patas escamosas con uñas
        pm = L.E(x0, 39, 4, 4.5)
        m, col = L.volumen(pm, bas, dither=0.3); L.capa((m, col))
        for _ in range(10):
            x, y = x0 * K + rnd.randint(-5, 5), 78 + rnd.randint(-6, 6)
            if m[y, x]: L.px([(x, y)], bas[1])
        for k in (-4, 0, 4): L.px([(x0 * K + k, 87), (x0 * K + k, 88)], pico[1])
    cab = L.P([(2, 30), (4, 24), (10, 22), (16, 26), (16, 34), (8, 36)])
    m, col = L.volumen(cab, bas, dither=0.3); L.capa((m, col))
    for _ in range(18):
        x, y = rnd.randint(8, 30), rnd.randint(46, 70)
        if m[y, x]: L.px([(x, y)], bas[1] if rnd.random() < 0.5 else bas[5])
    L.capa(L.volumen(L.P([(1, 29), (5, 27), (6, 33), (2, 33)]), pico, dither=0.1))
    L.trazo([(4, 62), (10, 62)], pico[4])
    L.capa(L.plano(L.rect(14, 52, 22, 56), "#16101a"))
    for x in range(15, 22): L.px([(x, 54)], "#ffb43c" if 16 < x < 20 else "#cc3a1a")
    L.px([(17, 53)], "#fffbe0")
    L.trazo([(12, 50), (20, 49), (24, 51)], bas[6])                               # ceja de escama
    concha = L.P([(12, 38), (13, 26), (20, 15), (32, 11), (46, 14), (54, 24), (56, 38)])
    m, col = L.volumen(concha, bas, dither=0.4)
    L.capa((m, col))
    grietas = [[(20, 37), (22, 28), (30, 24), (38, 26), (44, 36)], [(30, 24), (28, 15)], [(38, 26), (42, 15)], [(22, 28), (15, 27)], [(44, 30), (54, 30)]]
    br = np.zeros(m.shape, bool)
    for pts in grietas:
        for a, b in zip(pts, pts[1:]): br |= L.B(a, b, 1.4)
    br &= m
    calido(L, m, br, "#f2701f", alcance=7, fuerza=0.5)
    L.img[br, :3] = rgb("#f2701f")
    nuc = br & ndimage.binary_erosion(br)
    L.img[nuc, :3] = rgb("#ffb43c")
    L.img[nuc & ndimage.binary_erosion(nuc), :3] = rgb("#ffe27a")
    # placas con textura de roca volcánica: poros y aristas
    ruido(L, sin_tinta(L, m & ~br), 120, [bas[1], bas[6], bas[7]], rnd)
    for pts in [[(48, 40), (52, 34)], [(68, 30), (74, 34)], [(86, 44), (92, 40)], [(60, 60), (66, 56)]]:
        L.trazo(pts, bas[0])
    L.trazo([(26, 76), (112, 76)], "#2c2428")
    for x in range(28, 112, 4): L.px([(x, 75)], bas[2])
    for x, y, c in [(60, 14, "#ffb43c"), (76, 8, "#f2701f"), (52, 6, "#cc3a1a"), (88, 16, "#ffe27a"), (70, 2, "#ffb43c")]: L.px([(x, y)], c)
    for x, y in [(66, 18), (67, 15), (66, 12), (82, 20), (83, 17)]: L.px([(x, y)], "#5a4c52")
    return L


HDS = {"T06": gelatina}   # de la primera prueba a 2x solo sigue en uso la gelatina; el mago, el cañón y la tortuga se rehicieron

if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(HDS)):
        HDS[k]().png().save(rutas.sprite_hd(k))
