# Familia de los vigías (128x104): una mole quieta al fondo, sobre una loma lejana, que mira de lejos.
# Un solo dibujo (loma, guijarros, silueta de bultos hundida en la hierba y los ojos medio cerrados) y,
# encima, el material de cada uno:
#   C26            Ascua vigía: carbón poroso y agrietado con brasa viva en las grietas y llamas arriba.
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
BRASA = ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#e04a1a", "#b8261a", "#7a1410"]

GEL = tonos(["#f0ffc8", "#c0f078", "#8ad450", "#60b034", "#408a26", "#28601a", "#163a10"], 10)
GEL16 = tonos(["#f0ffc8", "#c0f078", "#8ad450", "#60b034", "#408a26", "#28601a", "#163a10"], 18)   # pasos cortos: degradado sin damero

PIEDRA = tonos(["#e0dacc", "#b8b0a0", "#928a7c", "#6e6862", "#504c54", "#36333e", "#22202a"], 10)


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


def ruido(C, semilla, sigma):
    """Ruido suave (gaussiano filtrado) normalizado: relieve, manchas y bordes irregulares."""
    n = ndimage.gaussian_filter(np.random.RandomState(semilla).randn(C.h, C.w), sigma)
    return n / (n.std() + 1e-9)


def silueta(C):
    """La mole: bultos unidos y un pie ancho hundido en la hierba, cortado por una línea irregular.
    Devuelve la máscara y la altura de cada píxel (cada bulto, un casquete que sobresale del conjunto)."""
    m = np.zeros((C.h, C.w), bool); Hm = np.zeros((C.h, C.w)); bloque = np.full((C.h, C.w), -1)
    for i, (cx, cy, rx, ry) in enumerate(MASAS + [(64, 77, 27, 6.5)]):
        z = 1 - ((C.xx - cx) / rx) ** 2 - ((C.yy - cy) / ry) ** 2
        e = z > 0; m |= e
        h = np.sqrt(np.clip(z, 0, 1)) * (rx + ry) * 0.45
        bloque[e & (h >= Hm)] = min(i, len(MASAS) - 1)                      # el pie hundido es el mismo bloque que la base
        Hm = np.where(e, np.maximum(Hm, h), Hm)
    x = C.xx[0]
    corte = BASE + 0.4 + 1.5 * np.sin(x * 0.17 + 0.9) + 0.8 * np.sin(x * 0.47 + 2.1) + 0.5 * np.sin(x * 1.3 + 0.3)
    m &= C.yy <= corte[None, :]
    Hm[~m] = 0; bloque[~m] = -1
    C.bloque = bloque                                                       # qué bulto manda en cada píxel (para sus cantos)
    return m, Hm


def luz_relieve(C, m, Hm, det, spec=0.1, mezcla=0.6):
    """Luz por la normal de la altura (bultos + relieve fino); devuelve la luz y la curvatura
    (positiva en los pliegues hondos, negativa en las aristas)."""
    Hs = ndimage.gaussian_filter(Hm, 0.8) + det * m
    gy, gx = np.gradient(Hs)
    Ih = C._I(-gx, -gy, np.ones_like(gx) * 1.1, spec=spec)
    lap = ndimage.laplace(ndimage.gaussian_filter(Hs, 0.6))
    return np.clip(Ih * mezcla + C.I_borde(m, spec=spec) * (1 - mezcla), 0, 1), lap


def cantos(C, m, I, lap, claro, hondo, f=0.45, crestas=1.0):
    """Aristas de cada bloque con luz (las que miran arriba a la izquierda) y pliegues entre bultos en sombra.
    Donde un bulto asoma sobre otro, su canto de arriba a la izquierda recibe luz y el de abajo a la derecha hace sombra."""
    interior = ndimage.binary_erosion(m, iterations=2)
    if crestas: C.tinte(interior & (lap < -0.55) & (I > 0.42), claro, f * 0.6 * crestas)
    C.tinte(interior & (lap > 0.6), hondo, f * 0.6)
    b = C.bloque; area = np.bincount(b[b >= 0].ravel(), minlength=16)
    for dy, dx in ((1, 1), (1, 0), (0, 1)):
        q = np.roll(np.roll(b, dy, 0), dx, 1)                               # el vecino de arriba a la izquierda
        frontera = interior & (q >= 0) & (q != b) & (b >= 0)
        if not frontera.any(): continue
        menor = area[np.clip(b, 0, None)] < area[np.clip(q, 0, None)]
        C.tinte(frontera & menor & (I > 0.3), claro, f)                    # canto del bulto que asoma, de cara a la luz
        C.oscurece(frontera & ~menor, 0.72)                                 # bajo el bulto, la sombra


def aristas(C, m, I, claro, f=0.6, ancho=2.2):
    """Arista clara en los cantos de cada bloque que miran a la luz: en el contorno y donde un bulto asoma sobre otro.
    Ancha en el hombro, se afina y se pierde hacia los lados; se corta a trozos, como un canto gastado."""
    dt = ndimage.distance_transform_edt(m)
    gy_, gx_ = np.gradient(ndimage.gaussian_filter(dt, 1.2))
    haz = (gx_ * -LUZ_XY[0] + gy_ * -LUZ_XY[1]) / (np.hypot(gx_, gy_) + 1e-6)   # 1 donde el canto mira a la luz
    gastado = ruido(C, 4711, 1.3) > -0.7
    w = 0.6 + ancho * np.clip((haz - 0.35) / 0.6, 0, 1)
    borde = m & (dt <= w) & (haz > 0.35) & gastado & (C.yy < BASE - 4)
    C.tinte(borde, claro, f)
    C.tinte(borde & (dt <= 1) & (haz > 0.8), claro, f * 0.6)
    # el canto de cada bulto sobre el de al lado: una línea clara de grosor variable
    b = C.bloque; area = np.bincount(b[b >= 0].ravel(), minlength=16)
    interior = ndimage.binary_erosion(m, iterations=2)
    menor = np.zeros_like(m)
    for dy, dx in ((1, 1), (1, 0), (0, 1), (2, 1), (1, 2)):
        q = np.roll(np.roll(b, dy, 0), dx, 1)
        menor |= interior & (q >= 0) & (q != b) & (b >= 0) & (area[np.clip(b, 0, None)] < area[np.clip(q, 0, None)])
    C.tinte(menor & gastado & (I > 0.4), claro, f * 0.8)


def rama(rnd, x, y, ang, largo, ancho, nivel=0, out=None, tiron=0.45, ramas=0.18, caida=0.9):
    """Grieta que avanza a tirones, se estrecha y suelta ramas más cortas. Segmentos (a, b, ancho)."""
    out = [] if out is None else out
    paso = 1.5; n = max(2, int(largo / paso)); a0 = ang
    for k in range(n):
        t = k / n
        ang = ang * 0.6 + a0 * 0.4 + rnd.uniform(-tiron, tiron)
        nx, ny = x + math.cos(ang) * paso, y + math.sin(ang) * paso
        w = ancho * (1 - t) ** caida + 0.3
        out.append(((x, y), (nx, ny), w))
        if nivel < 2 and 1 < k < n - 3 and rnd.random() < ramas:
            rama(rnd, nx, ny, a0 + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.1), largo * (1 - t) * rnd.uniform(0.35, 0.6), w * 0.6, nivel + 1, out, tiron, ramas, caida)
        x, y = nx, ny
    return out


def grietas(C, m, troncos, semilla, tiron=0.45, ramas=0.18, caida=0.9):
    """Pocas grietas ramificadas: máscara y ancho de cada píxel (anchas en el arranque, hilo en la punta)."""
    rnd = random.Random(semilla); Wg = np.zeros((C.h, C.w))
    for x, y, ang, largo, ancho in troncos:
        for a, b, w in rama(rnd, x, y, ang, largo, ancho, tiron=tiron, ramas=ramas, caida=caida):
            if w >= 1.6:
                c = C.capsula(a, b, max(0.85, w / 2))
            else:                                                           # punta: hilo de un píxel, sin huecos
                c = np.zeros_like(m); n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 3) + 1
                for k in range(n + 1):
                    xi = int(a[0] + (b[0] - a[0]) * k / n); yi = int(a[1] + (b[1] - a[1]) * k / n)
                    if 0 <= xi < C.w and 0 <= yi < C.h: c[yi, xi] = True
            Wg[c] = np.maximum(Wg[c], w)
    Wg[~m] = 0
    return Wg > 0, Wg


def labios(C, cuerpo, g, claro, f_luz=0.5, f_sombra=0.7):
    """Labio claro arriba a la izquierda de la grieta y sombra al otro lado."""
    arriba = cuerpo & ~g & (np.roll(g, -1, 0) | np.roll(g, -1, 1))
    abajo = cuerpo & ~g & ~arriba & (np.roll(g, 1, 0) | np.roll(g, 1, 1))
    C.tinte(arriba, claro, f_luz)
    C.oscurece(abajo, f_sombra)


def poros(C, zona, rnd, grupos, claro, n=(4, 8), hondo=0.42, peso=None):
    """Poros en grupos: hoyos de 1 a 3 px, lo más hondo arriba a la izquierda (la pared que no ve la luz)
    y un labio claro abajo a la derecha. peso: dónde se agrupan más (por ejemplo, en la sombra)."""
    ys, xs = np.where(zona)
    if not len(xs): return
    p = None if peso is None else peso[ys, xs] / peso[ys, xs].sum()
    rs = np.random.RandomState(rnd.randrange(1 << 30))
    cl = np.array(rgb(claro), float); hechos = np.zeros_like(zona)
    for _ in range(grupos):
        k = rs.choice(len(xs), p=p); cx, cy = xs[k], ys[k]
        for _ in range(rnd.randint(*n)):
            x = int(round(cx + rnd.gauss(0, 1.9))); y = int(round(cy + rnd.gauss(0, 1.3)))
            rx, ry = rnd.choice(((0.6, 0.6), (0.6, 0.6), (0.6, 0.6), (0.6, 0.6), (1.1, 1.1), (0.6, 1.1), (1.1, 0.6)))
            h = C.elipse(x + rx, y + ry, rx, ry)
            if not h.any() or (h & ~zona).any() or (ndimage.binary_dilation(h, iterations=1) & hechos).any(): continue
            hechos |= h
            labio = np.roll(np.roll(h, 1, 0), 1, 1) & ~h & zona               # el labio de abajo a la derecha, de cara a la luz
            C.rgb[labio] = (C.rgb[labio] * 0.3 + cl * 0.7).astype(np.uint8)
            C.rgb[h] = (C.rgb[h] * hondo).astype(np.uint8)
            pared = h & ~np.roll(np.roll(h, 1, 0), 1, 1)                    # la pared de arriba a la izquierda, más honda
            if h.sum() > 1: C.rgb[pared] = (C.rgb[pared] * 0.72).astype(np.uint8)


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


def contacto(C, cuerpo, piso, f=0.62):
    """Sombra de la mole en la hierba: corrida abajo a la derecha, más fuerte junto al pie."""
    C.oscurece(C.elipse(73, BASE + 2.2, 32, 4.4) & piso & ~cuerpo, f)
    C.oscurece(C.elipse(79, BASE + 1.6, 19, 2.4) & piso & ~cuerpo, 0.78)


def pie_hundido(C, semilla, cuerpo, piso, sombra=0.42, verde=0.22, respeta=None):
    """La mole hundida en la hierba, sin tinta en el suelo: la roca se apaga al entrar en la tierra y por delante
    crecen matas de distinta altura y forma, a saltos, que tapan el borde a ratos. Devuelve la máscara de la hierba."""
    bajo = np.where(cuerpo.any(0), C.h - 1 - np.argmax(cuerpo[::-1], 0), -1)
    d = bajo[None, :] - C.yy + 0.5                                          # distancia al borde de abajo, por columnas
    f = np.clip(1 - d / 6, 0, 1) ** 1.3 * (sombra + 0.2 * np.clip((C.xx - 50) / 40, 0, 1))
    z = cuerpo & (f > 0)
    if respeta is not None: z &= ~respeta
    C.rgb[z] = (C.rgb[z] * (1 - f[z, None])).astype(np.uint8)
    C.tinte(cuerpo & (d < 1.6), "#3e4a2c", verde)                           # luz verdosa que rebota de la hierba
    lado = cuerpo & ndimage.binary_dilation(piso & ~cuerpo) & (d > 2)        # donde la mole pisa la loma por los lados
    C.oscurece(lado & (C.xx > 64), 0.78)
    # matas por delante: grupos de briznas en abanico, cada mata con su altura, separadas a saltos
    ramp = tonos(["#c4cc8a", "#a2b06a", "#7e8e52", "#5e6c40", "#465232", "#323c26", "#20261a"], 10)
    val = np.full((C.h, C.w), -1.0)
    rnd = random.Random(semilla)                                            # la hierba no cambia aunque cambie lo demás
    xs_ = np.where(bajo >= BASE - 3.5)[0]; x = xs_.min() + rnd.uniform(0, 1.5)        # solo donde la mole toca el suelo
    # matas de tres tamaños, a saltos: una alta que sube por la roca, otras bajas, y huecos donde la roca entra en la tierra
    tipos = {"alta": ((7.5, 10.5), (5, 7)), "media": ((4.5, 6.0), (3, 5)), "baja": ((2.5, 3.5), (2, 3))}
    orden = ["alta", "baja", "media", "alta", "media", "baja", "alta", "media", "baja", "media", "alta", "baja"]
    rnd.shuffle(orden); i = 0
    while x < xs_.max() + 1:
        xi = int(np.clip(x, xs_.min(), xs_.max()))
        (a0, a1), (n0, n1) = tipos[orden[i % len(orden)]]; i += 1
        alto = rnd.uniform(a0, a1); n = rnd.randint(n0, n1)
        yb = bajo[xi] + rnd.uniform(1.6, 3.0)
        for k in range(n):
            u = (k - (n - 1) / 2) / max(1, (n - 1) / 2)                     # -1 izquierda, 1 derecha
            h = alto * rnd.uniform(0.6, 1.0) * (1 - 0.3 * abs(u))
            lean = u * rnd.uniform(1.0, 2.2) + rnd.uniform(-0.6, 0.6)
            bx = x + u * n * 0.4 + rnd.uniform(-0.4, 0.4)
            pasos = max(3, int(h * 3))
            for j in range(pasos + 1):
                t = j / pasos
                px_ = bx + lean * t * t * 0.9 + lean * 0.1 * t; py_ = yb - h * t
                r = 0.62 * (1 - t) + 0.3
                m = C.elipse(px_, py_, r, r * 0.8)
                val[m] = 0.1 + 0.85 * t ** 0.8 + (0.1 if u < 0 else -0.06) + rnd.uniform(-0.04, 0.04)
        x += n * 0.9 + rnd.choice((1.5, 2.5, 5.0, 7.5))                     # a veces juntas, a veces con hueco
    pinta = val >= 0
    C.pieza(pinta, C.color(np.clip(val, 0, 1), ramp, dither=0.25))
    C.dueno[pinta & ~cuerpo] = 0                                            # sobre la loma, es la loma misma: sin sombra que la corte
    return pinta


def alto_de(cuerpo):
    """Fila del borde de arriba de la mole en cada columna."""
    return np.where(cuerpo.any(0), np.argmax(cuerpo, 0), 999)


def fuego(C, lenguas, base):
    """Corona de fuego de una pieza: lenguas de panza redonda y punta que se retuerce, unidas por la raíz;
    el color sale del calor (más hondo y más bajo, más claro). Devuelve la máscara y el color, sin pintar."""
    m = np.zeros((C.h, C.w), bool)
    for x, y, w, h, lean, rizo in lenguas:
        ctrl = [(x - w, y + 3), (x - w * 1.08, y - h * 0.18), (x - w * 0.78 + lean * 0.2, y - h * 0.42), (x - w * 0.3 + lean * 0.55 + rizo, y - h * 0.7),
                (x + lean, y - h), (x + w * 0.1 + lean * 0.7 - rizo * 0.6, y - h * 0.74), (x + w * 0.5 + lean * 0.4, y - h * 0.5),
                (x + w * 0.98 + lean * 0.12, y - h * 0.22), (x + w, y + 3)]
        m |= C.poly(curva(ctrl, 10))
    m = ndimage.binary_opening(m, iterations=1)                           # fuera hilos sueltos de un píxel
    lab, n = ndimage.label(m)
    if n > 1: m = lab == (np.argmax(np.bincount(lab.ravel())[1:]) + 1)
    dt = ndimage.gaussian_filter(ndimage.distance_transform_edt(m), 0.8)
    alto = np.clip((base - C.yy) / 30, 0, 1)
    calor = np.clip(dt / 4.6, 0, 1) * (1 - alto * 0.7) + np.clip(1 - alto * 2.4, 0, 1) * 0.22 + 0.1
    calor = calor + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.16
    pal = ["#6a1210", "#a8201a", "#d8401a", "#f27a22", "#ffad38", "#ffd860", "#fff4b0"]
    idx = np.clip((np.clip(calor, 0, 1) * (len(pal) - 0.01)).astype(int), 0, len(pal) - 1)
    return m, np.array([rgb(c) for c in pal])[idx].astype(np.uint8)


def chispa(C, x, y, r, lean):
    """Chispa en gota que se escapa: borde naranja, corazón amarillo."""
    g = C.poly(curva([(x - r, y), (x - r * 0.5, y - r * 1.4), (x + lean, y - r * 3), (x + r * 0.7, y - r * 1.2), (x + r, y + r * 0.2), (x, y + r)], 8))
    col = np.zeros((C.h, C.w, 3), np.uint8); col[...] = rgb("#f27a22")
    col[ndimage.binary_erosion(g)] = rgb("#ffd860"); col[C.elipse(x, y, r * 0.5, r * 0.6) & g] = rgb("#fff4b0")
    C.pieza(g, col)


# ---------------------------------------------------------------- C26 ascua vigía
def ascua():
    C = Comp(W, H); rnd = random.Random(26)
    piso = loma(C, rnd)
    # el calor de la ascua tiñe la hierba de debajo
    d = np.clip(1 - np.sqrt(((C.xx - 62) / 40) ** 2 + ((C.yy - BASE) / 8) ** 2), 0, 1) ** 1.5
    halo = piso & (d > 0)
    C.rgb[halo] = (C.rgb[halo] * (1 - 0.4 * d[halo, None]) + np.array(rgb("#e05a1c")) * 0.4 * d[halo, None]).astype(np.uint8)
    cuerpo, Hm = silueta(C)
    det = ruido(C, 261, 1.6) * 0.55 + ruido(C, 262, 3.6) * 1.3
    I, lap = luz_relieve(C, cuerpo, Hm, det, spec=0.3)
    # carbón: negro violáceo con brillo de antracita en los bultos que miran a la luz
    C.pieza(cuerpo, C.color(np.clip(I * 0.9, 0, 1), CARB, dither=0.35))   # sin perfil: abajo se hunde en la hierba, no se recorta
    ic = len(C.piezas) - 1
    cantos(C, cuerpo, I, lap, CARB[1], CARB[9], 0.5, crestas=0)
    aristas(C, cuerpo, I, CARB[0], 0.55)
    ceniza = np.zeros_like(cuerpo)                                          # sin costras de ceniza: quedaban como parches pegados
    # poros del carbón, en grupos por la parte de abajo
    ojos = np.zeros_like(cuerpo)
    for x, y, _ in OJOS: ojos |= C.elipse(x, y, 10, 8)
    peso = 1.0 + (C.yy < 56) * 0.9 + (C.xx < 56) * 0.6                     # también arriba y a la izquierda, no solo junto al fuego
    poros(C, ndimage.binary_erosion(cuerpo, iterations=3) & ~ojos & ~ndimage.binary_dilation(ceniza) & (C.yy > 37), rnd, 17, CARB[0],
          hondo=0.5, peso=peso)
    # grietas de lava: nacen anchas y calientes en el pie y se apagan y se pierden hacia arriba
    g, Wg = grietas(C, cuerpo & ~ojos, [(50, 82, -1.2, 28, 2.8), (72, 82, -1.95, 24, 3.0), (89, 75, -2.35, 13, 1.7),
                                         (37, 71, -0.45, 10, 1.4)], 2612, tiron=0.4, ramas=0.26)
    calor = np.clip(Wg / 3.4, 0, 1) * 0.75 + np.clip((C.yy - 46) / 34, 0, 1) * 0.35
    # la grieta de la frente nace de la raíz de la llama: quebrada, ancha y amarilla arriba, se enfría al bajar
    top = alto_de(cuerpo)
    t0 = top[64] + 0.5
    gf = np.zeros_like(cuerpo); Wf = np.zeros((C.h, C.w))
    for pts, w0, w1 in [([(64.5, t0), (63.0, t0 + 2.6), (64.8, t0 + 5.2), (63.3, t0 + 7.8), (64.3, t0 + 10.2), (63.6, t0 + 12.6)], 3.6, 0.7),
                        ([(64.8, t0 + 5.2), (66.6, t0 + 6.6), (67.4, t0 + 8.8), (69.2, t0 + 10.0)], 1.6, 0.5),
                        ([(63.3, t0 + 7.8), (61.4, t0 + 8.6), (60.2, t0 + 10.6)], 1.2, 0.5)]:
        L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); acc = 0
        for a, b in zip(pts, pts[1:]):                                       # tramos quebrados que se afinan al bajar
            l = math.dist(a, b); wa = w0 + (w1 - w0) * acc / L; wb = w0 + (w1 - w0) * (acc + l) / L; acc += l
            c = C.capsula(a, b, max(0.5, wa / 2), max(0.5, wb / 2)) & cuerpo & ~ojos
            Wf[c] = np.maximum(Wf[c], (wa + wb) / 2); gf |= c
    calor_f = 0.42 + np.clip(1 - (C.yy - top[64]) / 15, 0, 1) * 0.5 + np.clip(Wf / 3, 0, 1) * 0.2
    calor = np.where(gf, np.maximum(calor, calor_f), calor); g = g | gf; Wg = np.maximum(Wg, Wf)
    dist, (iy, ix) = ndimage.distance_transform_edt(~g, return_indices=True)
    cerca = calor[iy, ix]
    alc = 1.2 + 3.6 * cerca
    hal = cuerpo & ~g & (dist < alc)
    f = (np.clip(1 - dist / alc, 0, 1) ** 1.3 * np.clip(cerca, 0, 1))[hal] * 0.65
    C.rgb[hal] = (C.rgb[hal] * (1 - f[:, None]) + np.array(rgb("#d0461c")) * f[:, None]).astype(np.uint8)
    C.tinte(hal & (dist < 1.6) & (cerca > 0.55), "#f27a22", 0.45)
    e = ndimage.distance_transform_edt(g)
    pal = np.array([rgb(c) for c in BRASA + ["#4a1410", CARB[7]]])
    v = (1 - np.clip(calor, 0, 1)) * 5.4 + (2.2 - np.clip(e, 1, 2.2)) * 1.3 - 0.6
    v = v + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.9 * (Wg > 1.6)
    C.rgb[g] = pal[np.clip(np.round(v), 0, 8).astype(int)][g]
    col_f = C.rgb.copy()                                                    # la grieta de la frente, para repasarla sobre el resplandor
    # el pie arde un poco donde pisa la hierba
    bajo = cuerpo & (C.yy > BASE - 3) & ~ndimage.binary_erosion(cuerpo, iterations=2)
    C.tinte(bajo, "#e04a1a", 0.4)
    # el fuego sale de una grieta del casquete: las lenguas nacen todas de la misma raíz, que arde dentro de la roca
    top = alto_de(cuerpo)
    lenguas = [(57, 0, 4.6, 16, -4, 1.6), (64, 0, 6.5, 30, 1.5, -2.4), (72, 0, 5.5, 22, 4, -1.6), (78, 0, 3.6, 11, 3, 1.0)]
    lenguas = [(x, top[int(x)] + 1.5, w, h + 2, lean, rizo) for x, _, w, h, lean, rizo in lenguas]
    mf, colf = fuego(C, lenguas, 38)
    prof = C.yy - top[None, :]
    raiz = mf & cuerpo & (prof < 2.6)
    mf = (mf & ~cuerpo) | raiz
    C.rgb[mf] = colf[mf]; C.dueno[mf] = ic                                    # misma pieza que la roca: sin tinta entre fuego y roca
    C.rgb[raiz & (prof < 1.5)] = rgb("#fff4b0"); C.rgb[raiz & (prof >= 1.5)] = rgb("#ffad38")
    # los cantos cercanos al fuego se encienden de amarillo y naranja
    df = ndimage.distance_transform_edt(~mf)
    luz = cuerpo & ~mf & (df < 8)
    fl = (np.clip(1 - df / 8, 0, 1) ** 1.2 * (0.35 + I * 0.5))[luz]
    C.rgb[luz] = (C.rgb[luz] * (1 - fl[:, None] * 0.75) + np.array(rgb("#ff8a2a")) * fl[:, None] * 0.75).astype(np.uint8)
    C.tinte(cuerpo & ~mf & (df < 2.2), "#ffd860", 0.45)
    C.rgb[gf & ~mf] = col_f[gf & ~mf]                                       # la grieta sigue leyéndose dentro del resplandor
    # ojos: rendijas de brasa viva bajo párpados de carbón
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#2a0806", ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#c8401a", "#7a1a10"], "#3a0a06",
                      CARB[:9], brillo="#ffffff")
        C.tinte(C.elipse(x, y + 4.5, 6, 2.4) & cuerpo & ~p, "#f27a22", 0.3)                # el ojo alumbra la mejilla
    contacto(C, cuerpo, piso, 0.78)
    hierba = pie_hundido(C, 2601, cuerpo, piso, sombra=0.3, verde=0.12, respeta=hal | g)
    # luz naranja en la hierba donde arrancan las grietas
    brillo = np.zeros((C.h, C.w))
    for x in (50, 72, 89): brillo += np.exp(-(((C.xx - x) / 7) ** 2 + ((C.yy - BASE - 2) / 3.5) ** 2))
    zona = ((~cuerpo & (C.dueno >= 0) & (C.yy > BASE - 2)) | hierba)
    fb = (np.clip(brillo, 0, 1) * 0.4)[zona]
    C.rgb[zona] = (C.rgb[zona] * (1 - fb[:, None]) + np.array(rgb("#ff8a2a")) * fb[:, None]).astype(np.uint8)
    # chispas que suben: gotitas de fuego y puntos de brasa
    for x, y, r, lean in [(56, 14, 1.7, -1.5), (80, 16, 1.5, 1.5)]: chispa(C, x, y, r, lean)
    for x, y, c in [(68, 2, "#ffd860"), (52, 22, "#f27a22"), (86, 9, "#ffad38"), (61, 5, "#e04a1a"), (88, 24, "#f27a22")]:
        C.px([(x, y)], c)
    return C


# ---------------------------------------------------------------- V_VIGIA_GEL gota vigía
def gota():
    C = Comp(W, H); rnd = random.Random(39)
    piso = loma(C, rnd)
    detras = C.rgb.copy()                                                  # lo que se verá a través de la gelatina
    # charco: contorno curvo e irregular, el suelo se ve a través
    charco = C.poly(curva([(27, BASE + 2.4), (33, BASE - 1.2), (52, BASE - 2.5), (76, BASE - 2.5), (96, BASE - 0.8), (104, BASE + 2.2), (100, BASE + 5.2),
                           (88, BASE + 6.6), (79, BASE + 5), (67, BASE + 7.6), (53, BASE + 5.6), (43, BASE + 7), (32, BASE + 5.4)], 8))
    Ich = C.I_esfera(60, BASE - 6, 50, 12, spec=0.4)
    gelc = C.color(Ich, GEL16[3:], dither=0.15).astype(float)
    C.pieza(charco, (detras * 0.5 + gelc * 0.5).astype(np.uint8))
    cuerpo, Hm = silueta(C)
    # la gelatina se aplasta y se abre hacia el charco: un faldón curvo, como una gota que moja el suelo
    arriba = cuerpo & (C.yy < BASE - 7)
    fila = np.where(arriba[int(BASE - 8)])[0]; L, R = fila.min() + 0.5, fila.max() + 0.5
    falda = C.poly(curva([(L + 0.5, BASE - 10), (L - 0.6, BASE - 5.5), (L - 3.5, BASE - 1.8), (L - 6.5, BASE + 0.6), (L + 6, BASE + 1.8), (64, BASE + 2.2),
                          (R - 6, BASE + 1.8), (R + 6.5, BASE + 0.6), (R + 3.5, BASE - 1.8), (R + 0.6, BASE - 5.5), (R - 0.5, BASE - 10)], 10))
    cuerpo = arriba | falda
    for y in range(int(BASE - 16), int(BASE + 3)):                             # sin muescas donde el faldón se junta con los bultos
        xs = np.where(cuerpo[y])[0]
        if len(xs): cuerpo[y, xs.min():xs.max() + 1] = True
    suave = ndimage.gaussian_filter(cuerpo.astype(float), 1.3) > 0.5          # contorno del faldón sin escalones
    cuerpo = np.where(C.yy > BASE - 18, suave, cuerpo)
    cuerpo = ndimage.binary_closing(cuerpo, iterations=2) | cuerpo
    det = ruido(C, 391, 4) * 0.6
    I, lap = luz_relieve(C, cuerpo, Hm, det, spec=0.0, mezcla=0.5)
    dt = ndimage.distance_transform_edt(cuerpo)
    dtc = ndimage.distance_transform_edt(cuerpo | charco)                  # abajo no hay borde: el cuerpo sigue en el charco
    # gelatina: el borde es donde más gelatina se atraviesa, oscuro y saturado; el centro, claro; la luz de arriba a la izquierda encima
    centro = np.clip(dtc / 11, 0, 1) ** 0.8
    Ig = np.clip(0.02 + centro * 0.7 + (I - 0.5) * 0.35, 0, 1)
    colc = C.rgb.copy()
    C.pieza(cuerpo, C.color(ndimage.gaussian_filter(Ig, 0.7), GEL16, dither=0.18))   # sin perfil: con el charco es la misma gelatina
    # el pie se funde con el charco en las últimas filas, sin raya de corte
    bajo = np.where(cuerpo.any(0), C.h - 1 - np.argmax(cuerpo[::-1], 0), -1)
    fm = np.clip(1 - (bajo[None, :] - C.yy + 0.5) / 4.5, 0, 1) * 0.75
    zf = cuerpo & charco & (fm > 0)
    C.rgb[zf] = (C.rgb[zf] * (1 - fm[zf, None]) + colc[zf] * fm[zf, None]).astype(np.uint8)
    ic = len(C.piezas) - 1
    C.dueno[charco & ~cuerpo] = ic
    # el suelo visto a través, en la parte baja: la hierba de detrás, aumentada y verdosa, que se funde hacia arriba
    ys, xs = np.where(cuerpo & (C.yy > 60))
    sy = np.clip((77 + (ys - 60) * 0.85).astype(int), 0, C.h - 1); sx = np.clip((64 + (xs - 64) * 0.8).astype(int), 0, C.w - 1)
    a = (np.clip((ys - 60) / 16, 0, 1) ** 0.8 * 0.68 * np.clip(dtc[ys, xs] / 3, 0, 1) * np.clip((bajo[xs] - ys) / 5, 0, 1))[:, None]
    verde = np.array(rgb(GEL[3]), float)
    C.rgb[ys, xs] = (C.rgb[ys, xs] * (1 - a) + (detras[sy, sx] * 0.7 + verde * 0.3) * a).astype(np.uint8)
    # en el lado en sombra, abajo a la derecha, solo un reflejo débil y más oscuro que la luz de arriba
    gy_, gx_ = np.gradient(ndimage.gaussian_filter(dt, 1.0))
    haz = -(gx_ * LUZ_XY[0] + gy_ * LUZ_XY[1]) / (np.hypot(gx_, gy_) + 1e-6)
    C.tinte(cuerpo & (dt >= 2) & (dt < 3) & (haz < -0.7) & (C.yy < BASE - 4), GEL[4], 0.3)
    # burbujas de tamaños distintos: brillo arriba a la izquierda, borde de abajo más oscuro; las hondas, apagadas
    for x, y, r, hondo in [(45, 66, 2.9, 0), (86, 49, 2.1, 0), (78, 70, 1.6, 0), (63, 41, 1.3, 0.6), (40, 74, 1.1, 0), (90, 64, 2.3, 0.65),
                           (49, 47, 1.0, 0.4), (62, 66, 1.8, 0.7), (83, 60, 0.9, 0)]:
        burbuja(C, cuerpo, x, y, r, hondo)
    for x, y, r in [(70, 76, 0.7), (71, 71.5, 0.9), (69.5, 67, 1.2)]:                    # hilo de burbujitas que sube
        burbuja(C, cuerpo, x, y, r)
    # ojos dentro de la gelatina: cuenca más densa, iris verde claro, párpados de gelatina
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#0e2408", ["#f4ffd0", "#d8ff90", "#a8e050", "#5a9a28", "#24500e"], "#06120a",
                      GEL[:9], brillo="#ffffff", hondo=0.62)
        C.px([(x - 3, y - 3.6), (x - 2, y - 4)], "#fbffe8")                        # brillo húmedo del párpado
    # brillo del contorno: continuo y curvo, ancho en el hombro y que se estrecha a los lados
    mira = cuerpo & (dt >= 1) & (haz > 0.25) & (C.yy < 70)
    ancho = 1.0 + 2.2 * np.clip((haz - 0.25) / 0.65, 0, 1) ** 1.5
    banda = mira & (dt < ancho + 0.5)
    C.tinte(banda, GEL[1], 0.7)
    C.rgb[banda & (dt < ancho - 0.6) & (haz > 0.75)] = rgb("#f4ffd8")
    # especular grande y nítido arriba a la izquierda, y uno pequeño en el otro bulto
    for x, y, rx, ry, rot in [(46.5, 45, 6.2, 2.7, -0.85), (69, 36.5, 3.4, 1.4, -0.2)]:
        e = C.elipse(x, y, rx, ry, rot) & cuerpo
        C.rgb[e] = rgb(GEL[0]); C.rgb[ndimage.binary_erosion(e)] = rgb("#ffffff")
    C.px([(44, 49), (45, 50)], "#fbffe8"); C.px([(65, 38)], "#fbffe8")
    # sombra de contacto en el charco: sigue el contorno del faldón, suave, más honda a la derecha
    fuera = ndimage.distance_transform_edt(~cuerpo)
    zc = charco & ~cuerpo & (fuera < 4) & (C.yy > BASE - 6)
    lados = np.clip((np.abs(C.xx - (L + R) / 2) - (R - L) / 2 + 5) / 6, 0, 1)   # junto al faldón, no bajo el centro
    fs = (np.clip(1 - fuera / 4, 0, 1) ** 1.2 * (0.3 + 0.38 * np.clip((C.xx - 54) / 34, 0, 1)) * lados)[zc]
    C.rgb[zc] = (C.rgb[zc] * (1 - fs[:, None])).astype(np.uint8)
    contacto(C, cuerpo | charco, piso, 0.7)
    for x in (27, 104): mata(C, x, BASE + 3.4, rnd, n=3, alto=4)                         # la hierba asoma por los lados del charco
    for x in (47, 82): mata(C, x, BASE + 7.5, rnd, n=2, alto=3)
    # el charco se cierra con un borde curvo que brilla: más claro a la izquierda, de cara a la luz
    filo = charco & ~cuerpo & ~ndimage.binary_erosion(charco)
    C.tinte(filo, GEL[1], 0.35)
    C.tinte(filo & ((C.xx < 70) | (C.yy < BASE)), GEL[0], 0.45)
    C.trazo(curva([(34, BASE + 0.6), (38, BASE - 0.8), (44, BASE - 1.4)], 4, cerrada=False), "#f4ffd8", solo=charco & ~cuerpo)
    C.px([(37, BASE + 4), (62, BASE + 6), (92, BASE + 4)], "#fbffe8")
    return C


LUZ_XY = (-0.646, -0.763)                                                  # la luz en el plano: arriba a la izquierda


def burbuja(C, cuerpo, x, y, r, hondo=0.0):
    """Burbuja de aire dentro de la gelatina: más clara, borde de abajo oscuro, brillo arriba; si está honda, apagada."""
    b = C.elipse(x, y, r, r) & cuerpo
    if not b.any(): return
    viejo = C.rgb[b].astype(float)
    f = 1 - hondo
    C.tinte(b, GEL[1], 0.45 * f + 0.1)
    abajo = b & ~C.elipse(x - 0.6, y - 0.7, r, r)
    C.tinte(abajo, GEL[7], 0.6 * f + 0.15)
    if r > 1.5: C.tinte(b & C.elipse(x + r * 0.35, y + r * 0.45, r * 0.4, r * 0.3), GEL[0], 0.5 * f)      # luz que sale por abajo
    C.px([(x - r * 0.45, y - r * 0.45)], "#ffffff" if hondo < 0.3 else GEL[1])
    if r > 2.2 and hondo < 0.3: C.px([(x - r * 0.45 + 1, y - r * 0.45)], GEL[0])


# ---------------------------------------------------------------- V_VIGIA_PIEDRA piedra vigía
def piedra():
    C = Comp(W, H); rnd = random.Random(45)
    piso = loma(C, rnd)
    cuerpo, Hm = silueta(C)
    det = ruido(C, 451, 1.5) * 0.2 + ruido(C, 452, 3.4) * 1.3
    I, lap = luz_relieve(C, cuerpo, Hm, det, spec=0.1)
    C.pieza(cuerpo, C.color(np.clip(I * 1.02 - 0.03, 0, 1), PIEDRA, dither=0.35))   # sin perfil: se hunde en la hierba
    ic = len(C.piezas) - 1
    cantos(C, cuerpo, I, lap, PIEDRA[0], PIEDRA[8], 0.5, crestas=0)
    aristas(C, cuerpo, I, PIEDRA[0], 0.6)
    ojos = np.zeros_like(cuerpo)
    for x, y, _ in OJOS: ojos |= C.elipse(x, y, 8.5, 6.5)
    # pocas grietas hondas y ramificadas
    g, Wg = grietas(C, cuerpo & ~ojos, [(63, 37, 1.6, 19, 3.6), (34, 58, 0.45, 20, 3.6), (82, 82, -2.0, 20, 3.8),
                                         (95, 52, 2.5, 13, 2.8)], 4513, tiron=0.65, ramas=0.38, caida=1.1)
    labios(C, cuerpo, g, PIEDRA[0], 0.6, 0.66)
    e = ndimage.distance_transform_edt(g)
    C.rgb[g] = rgb(PIEDRA[8]); C.rgb[g & ((e > 1) | (Wg < 1.6))] = rgb("#1a181e"); C.rgb[g & (Wg > 2.4) & (e > 1)] = rgb("#100e14")
    # poros en grupos y algún desconchón
    peso = (1 - I) ** 1.5 + 0.35                                              # más poros en la parte en sombra
    poros(C, ndimage.binary_erosion(cuerpo, iterations=3) & ~ojos & ~ndimage.binary_dilation(g, iterations=2), rnd, 18, PIEDRA[0],
          n=(3, 6), hondo=0.55, peso=peso)
    poros(C, ndimage.binary_erosion(cuerpo, iterations=3) & ~ojos & ~ndimage.binary_dilation(g, iterations=2) & (I > 0.55), rnd, 7, "#f4f0e6",
          n=(3, 5), hondo=0.62, peso=I ** 2)                                  # y algunos grupos en los planos con luz
    # sin líquenes: en tan poco sitio quedaban como píxeles sueltos; lo verde vivo es el musgo de arriba
    # musgo: una masa irregular en lo alto que cae en mechones por los lados y se mete en la grieta de arriba
    top = alto_de(cuerpo)
    prof = C.yy - top[None, :]
    n1 = ruido(C, 453, 1.2); n2 = ruido(C, 454, 2.6)
    grosor = 5.2 + 1.8 * n2 + 1.0 * n1 - np.clip((np.abs(C.xx - 65) - 19) / 3, 0, 9) * 1.4
    M = cuerpo & (prof < grosor)
    for x in range(44, 88, 3):                                              # matas que asoman por encima del canto
        if grosor[top[x] + 1, x] > 1.5:
            r = rnd.uniform(1.4, 2.6); M |= C.elipse(x + rnd.uniform(-1, 1), top[x] + 0.6, r * 1.25, r)
    for x0, y0, dx, L, w in [(43, 40, -0.5, 11, 2.0), (48, 40, -0.15, 6, 1.4), (87, 39, 0.55, 13, 2.0), (82, 38, 0.15, 7, 1.4), (58, 40, 0, 5, 1.3)]:
        pts = [(x0, y0)]
        for k in range(int(L)):                                             # mechón que cae pegado a la roca
            x_, y_ = pts[-1]; pts.append((x_ + dx * 0.6 + rnd.uniform(-0.3, 0.3), y_ + 1))
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            M |= C.capsula(a, b, max(0.6, w * (1 - k / L)))
    M |= g & (prof < 10) & (C.xx > 58) & (C.xx < 70) & ndimage.binary_dilation(M, iterations=12)
    ys, xs = np.where(M)
    Hmu = np.zeros((C.h, C.w))
    for _ in range(len(xs) // 3):                                           # el musgo son matitas redondas apretadas
        k = rnd.randrange(len(xs)); r = rnd.uniform(1.0, 1.9)
        Hmu = np.maximum(Hmu, np.sqrt(np.clip(1 - ((C.xx - xs[k]) / r) ** 2 - ((C.yy - ys[k]) / r) ** 2, 0, 1)) * r)
    gy_, gx_ = np.gradient(Hmu * 1.3)
    Imu = np.clip(C._I(-gx_, -gy_, np.ones_like(gx_), spec=0.15) * 0.75 + C.I_borde(M) * 0.4 - 0.1, 0, 1)
    Imu[~M] = 0
    Imu -= np.clip((C.yy - top[None, :] - 4) / 10, 0, 0.4)                  # lo que cuelga queda en sombra
    C.pieza(M, C.color(np.clip(Imu, 0, 1), MUSGO, dither=0.4))
    C.oscurece(cuerpo & ~M & np.roll(np.roll(M, 1, 0), 1, 1), 0.62)       # sombra de contacto del musgo en la roca
    # ojos: hondos bajo cejas de roca, con un brillo de lumbre vieja
    for x, y, lado in OJOS:
        p = ojo_vigia(C, cuerpo, x, y, lado, "#141210", ["#f4f6c8", "#e0e690", "#b8c060", "#7a8236", "#3e4418"], "#0c0c08",
                      PIEDRA[:9], brillo="#ffffff", hondo=0.5)
        C.trazo([(x - lado * 5.5, y - 5.4), (x, y - 6.6), (x + lado * 5, y - 5.8)], PIEDRA[1], solo=cuerpo & ~p & ~M)   # arista de la ceja
    contacto(C, cuerpo, piso, 0.55)
    pie_hundido(C, 4501, cuerpo, piso)
    return C


GUIONES = {"C26": ascua, "V_VIGIA_GEL": gota, "V_VIGIA_PIEDRA": piedra}
