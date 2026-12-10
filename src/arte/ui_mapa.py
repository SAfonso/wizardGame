# El mapa de las siete fases (320x288, pixel art a doble resolución): genera assets/ui/MAPA.png y assets/ui/mapa.json.
# Visto desde arriba y un poco de lado, como los mapas de los cuentos: el terreno tiene relieve con la luz de arriba
# a la izquierda y lo que se alza (casas, árboles, montes, la torre) se dibuja de pie, con su sombra abajo a la derecha.
# Un camino de tierra serpentea de fase en fase. Alrededor de cada punto queda un claro limpio para el marcador del juego.
#     herramientas/py src/arte/ui_mapa.py
import rutas
import json, math, random
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER, LIGHT
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva

W, H = 320, 288
UI = rutas.RAIZ / "assets" / "ui"
YY, XX = np.mgrid[0:H, 0:W].astype(float) + 0.5
BY = BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5

# un punto por fase de datos/historia.json, en orden: de la aldea (abajo) a la torre (arriba, lo más lejano)
PUNTOS = [("aldea", 66, 238), ("bosque", 150, 210), ("paramo", 246, 236), ("cienaga", 256, 154),
          ("montana", 236, 98), ("desierto", 146, 126), ("guarida", 60, 88)]
LIBRE = 17                                                     # radio limpio alrededor de cada punto

SUELO = {
    "aldea":    tonos(["#d8e488", "#a8c464", "#7c9e4c", "#587a3e", "#3c5630", "#263822"], 10),
    "bosque":   tonos(["#8ab454", "#5e8c40", "#426c36", "#2e4e2c", "#1e3422", "#122018"], 10),
    "paramo":   tonos(["#dcc48c", "#bca068", "#987c50", "#72603e", "#50442e", "#322a1e"], 10),
    "cienaga":  tonos(["#a2ae6c", "#7c8a52", "#5a6c42", "#425236", "#2c3a2a", "#1a2620"], 10),
    "montana":  tonos(["#eef4ff", "#c8d6ec", "#9eaecc", "#7a88a8", "#565e7c", "#363a52"], 10),
    "desierto": tonos(["#fae6a8", "#ecc880", "#d4a860", "#b48848", "#8a6434", "#5c4020"], 10),
    "guarida":  tonos(["#9a8aa0", "#76668a", "#564a6c", "#3e3450", "#2a2238", "#1a1424"], 10),
}
TIERRA = tonos(["#f0dcb0", "#d4b886", "#b08e60", "#866a44", "#5c482e"], 8)
AGUA = tonos(["#bfe4f0", "#7ab4cc", "#4a86a8", "#2e5e84", "#1e3e5e", "#122640"], 10)
CHARCA = tonos(["#9ec4b0", "#5e8c84", "#3a6668", "#26484e", "#183034", "#0e1c20"], 10)
ROCA = tonos(["#d0ccd8", "#a8a2b4", "#827c90", "#5e586c", "#403c4c", "#26232e"], 10)
NIEVE = tonos(["#ffffff", "#eef4ff", "#d0def2", "#a8bad8", "#8090b4"], 8)
HOJA = tonos(["#b8dc70", "#86b44a", "#5a8c38", "#3c6a2e", "#284a24", "#18301a"], 10)
HOJA_OSC = tonos(["#86ac5a", "#5a8240", "#3e6234", "#2a4628", "#1a301e", "#0e1c12"], 10)
MADERA = tonos(["#d8a868", "#a8743e", "#7e522a", "#56361c", "#341e0e"], 8)
TEJA = tonos(["#f09070", "#cc6448", "#a04634", "#742e26", "#4a1c1a"], 8)
CAL = tonos(["#fff6e4", "#ece0c4", "#ccbc9c", "#a08e74", "#706050"], 8)
PIEDRA_T = tonos(["#8a8098", "#6a6080", "#4e4664", "#38324a", "#241f32", "#16121e"], 10)
CANA = tonos(["#b8d070", "#86a450", "#5a7a3a", "#3a5228", "#223418"], 7)


# ---------------------------------------------------------------- utilidades del lienzo grande
def ruido(escala, semilla):
    """Ruido suave de 0 a 1: una rejilla aleatoria ampliada con interpolación cúbica."""
    rs = np.random.RandomState(semilla)
    g = rs.rand(H // escala + 4, W // escala + 4)
    z = ndimage.zoom(g, escala, order=3)[:H, :W]
    return (z - z.min()) / (np.ptp(z) + 1e-9)


def fbm(semilla, escalas=(48, 24, 12, 6), pesos=(0.5, 0.27, 0.15, 0.08)):
    return sum(p * ruido(e, semilla + k) for k, (e, p) in enumerate(zip(escalas, pesos)))


def luz(Hm, k=1.0):
    """Intensidad de un relieve con la luz de arriba a la izquierda."""
    gy, gx = np.gradient(Hm * k)
    n = np.sqrt(gx * gx + gy * gy + 1)
    return np.clip((-gx * LIGHT[0] - gy * LIGHT[1] + LIGHT[2]) / n, 0, 1)


def colorea(I, ramp, dither=0.5):
    k = len(ramp); idx = np.clip(np.round(I * (k - 1) + BY * dither), 0, k - 1).astype(int)
    return np.array([rgb(c) for c in ramp[::-1]], np.uint8)[idx]


def linea_mask(pts, r):
    """Máscara de un trazo grueso que sigue una polilínea densa, y la distancia a su eje."""
    eje = np.zeros((H, W), bool)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = int(max(abs(bx - ax), abs(by - ay), 1)) * 2
        for t in np.linspace(0, 1, n + 1):
            x, y = int(ax + (bx - ax) * t), int(ay + (by - ay) * t)
            if 0 <= x < W and 0 <= y < H: eje[y, x] = True
    d = ndimage.distance_transform_edt(~eje)
    return d <= r, d


class Mapa:
    def __init__(self):
        self.rgb = np.zeros((H, W, 3), np.uint8)
        self.ocupado = np.zeros((H, W), bool)                      # donde ya hay algo de pie

    def pega(self, im, x, y, sombra=True):
        """Pega un sprite (RGBA) con el pie en (x, y); antes, su sombra en el suelo abajo a la derecha."""
        a = np.array(im); h, w = a.shape[:2]
        x0, y0 = int(round(x - w / 2)), int(round(y - h))
        if sombra:
            sm = ((XX - x - w * 0.18) / (w * 0.5)) ** 2 + ((YY - y - 1) / max(2.0, w * 0.16)) ** 2 <= 1
            self.rgb[sm] = (self.rgb[sm] * 0.72).astype(np.uint8)
        ys, xs = np.nonzero(a[..., 3] > 0)
        X, Y = xs + x0, ys + y0; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
        self.rgb[Y[ok], X[ok]] = a[ys[ok], xs[ok], :3]; self.ocupado[Y[ok], X[ok]] = True


# ---------------------------------------------------------------- sprites de lo que se alza
def arbol(rnd, r, ramp=HOJA):
    C = Comp(int(2 * r + 6), int(2 * r + 9)); cx = C.w / 2; cy = r + 2
    C.pieza(C.capsula((cx, C.h - 2), (cx + 0.3, cy + r * 0.4), 1.4, 1.1), C.color(C.I_cil((cx, C.h - 2), (cx, cy), 1.4, spec=0.2), MADERA), perfil=MADERA[6])
    partes = [(cx, cy, r, r * 0.92)] + [(cx + rnd.uniform(-0.5, 0.5) * r, cy + rnd.uniform(-0.4, 0.3) * r, r * 0.62, r * 0.56) for _ in range(3)]
    m, I = union_I(C, partes, spec=0.15, mezcla=0.55)
    C.pieza(m, C.color(I, ramp, dither=0.45), perfil=ramp[8])
    for _ in range(int(r * 1.6)):                                  # racimos de hojas con luz
        x, y = cx + rnd.uniform(-r, r) * 0.7, cy + rnd.uniform(-r, r) * 0.6
        if m[int(y), int(x)] and x + y < cx + cy + r * 0.3: C.px([(x, y)], ramp[1])
        elif m[int(y), int(x)]: C.px([(x, y)], ramp[7])
    return C.png()


def pino(rnd, h, nieve=False, ramp=HOJA_OSC):
    C = Comp(int(h * 0.75) + 4, int(h) + 4); cx = C.w / 2
    C.pieza(C.capsula((cx, C.h - 2), (cx, C.h - 5), 1.2), C.color(C.I_cil((cx, C.h - 2), (cx, C.h - 5), 1.2), MADERA), perfil=MADERA[6])
    for k in range(3):                                             # tres pisos de ramas, cada uno con su borde curvo
        y0 = 2 + k * h * 0.26; y1 = y0 + h * 0.42; a = h * (0.16 + k * 0.1)
        piso = C.poly(curva([(cx, y0), (cx + a * 0.5, y0 + (y1 - y0) * 0.5), (cx + a, y1 - 1), (cx + a * 0.3, y1 + 0.6), (cx - a * 0.3, y1 + 0.6), (cx - a, y1 - 1), (cx - a * 0.5, y0 + (y1 - y0) * 0.5)], 5))
        I = np.clip(C.I_borde(piso, spec=0.1) * 0.6 + C.I_cil_v(cx - 1, a + 1) * 0.5, 0, 1)
        C.pieza(piso, C.color(I, ramp, dither=0.4), perfil=ramp[8])
        if nieve:
            capa = piso & (C.yy < y0 + (y1 - y0) * 0.45 + (C.xx - cx) * 0.25)
            C.pieza(capa, C.color(np.clip(C.I_borde(capa) * 0.4 + 0.6, 0, 1), NIEVE, dither=0.2))
    return C.png()


def roca(rnd, r, ramp=ROCA):
    C = Comp(int(2.6 * r + 4), int(2 * r + 4)); cx, cy = C.w / 2, C.h - r - 1.5
    pts = [(cx + math.cos(a) * r * 1.3 * rnd.uniform(0.8, 1.05), cy + math.sin(a) * r * rnd.uniform(0.75, 1.0) * (0.6 if math.sin(a) > 0 else 1)) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    m = C.poly(curva(pts, 5))
    C.pieza(m, C.color(np.clip(C.I_borde(m, spec=0.2) * 0.6 + C.I_esfera(cx - 1, cy - 1, r * 1.3, r, spec=0.2) * 0.45, 0, 1), ramp, dither=0.3), perfil=ramp[8])
    C.trazo([(cx - r * 0.3, cy - r * 0.2), (cx + r * 0.1, cy + r * 0.3)], ramp[7], solo=m)
    return C.png()


def menhir(rnd, h):
    C = Comp(int(h * 0.55) + 4, int(h) + 3); cx = C.w / 2
    m = C.poly(curva([(cx - h * 0.2, C.h - 1.5), (cx - h * 0.22, h * 0.4), (cx - h * 0.1, 2), (cx + h * 0.08, 1.5), (cx + h * 0.2, h * 0.35), (cx + h * 0.22, C.h - 1.5)], 6))
    C.pieza(m, C.color(np.clip(C.I_cil_v(cx - 1, h * 0.24, spec=0.2) * 0.75 + C.I_borde(m) * 0.3, 0, 1), ROCA, dither=0.35), perfil=ROCA[8])
    for _ in range(3):
        x, y = cx + rnd.uniform(-h * 0.12, h * 0.12), rnd.uniform(h * 0.3, h * 0.9)
        C.px([(x, y)], "#8a9a5a"); C.px([(x + 1, y)], "#5a6a3a")              # liquen
    return C.png()


def arbol_seco(rnd, h, ramp=MADERA):
    """Árbol muerto: tronco que se tuerce y se inclina, raíces que asoman, y ramas retorcidas que se parten en ramitas;
    cada uno distinto (número de ramas, ángulos, largo y grosor)."""
    C = Comp(int(h * 1.3) + 8, int(h * 1.6) + 4); base = C.h - 2; cx = C.w / 2 + rnd.uniform(-1.5, 1.5)
    g = h / 14                                                     # grosor según el tamaño
    lean = rnd.uniform(-0.3, 0.3); alto_t = h * rnd.uniform(0.5, 0.72)
    tronco = [(cx, base), (cx + lean * alto_t * 0.4 + rnd.uniform(-1, 1), base - alto_t * 0.5), (cx + lean * alto_t + rnd.uniform(-1.2, 1.2), base - alto_t)]
    puntas = []

    def tramo(a, b, r0, r1):
        C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, max(r0, r1), spec=0.2), ramp, dither=0.1), perfil=ramp[6])

    def rama(p, ang, L, r, nivel):
        # una rama de dos tramos que se dobla, y al final se parte en una o dos
        codo = (p[0] + math.cos(ang) * L * 0.5, p[1] + math.sin(ang) * L * 0.5)
        ang2 = ang + rnd.uniform(-0.6, 0.6)
        fin = (codo[0] + math.cos(ang2) * L * 0.5, codo[1] + math.sin(ang2) * L * 0.5)
        tramo(p, codo, r, r * 0.8); tramo(codo, fin, r * 0.8, max(0.45, r * 0.55))
        if nivel and L > 3:
            for _ in range(rnd.choice([1, 2, 2])):
                rama(fin, ang2 + rnd.uniform(-0.8, 0.8), L * rnd.uniform(0.45, 0.7), max(0.45, r * 0.55), nivel - 1)
        else: puntas.append(fin)
    for d in (-1, 1):                                              # raíces que se agarran al suelo
        if rnd.random() < 0.8: tramo((cx, base - 2), (cx + d * rnd.uniform(2, 3.5) * g, base - 0.2), 1.3 * g, 0.5)
    for a, b in zip(tronco, tronco[1:]): tramo(a, b, 1.9 * g, 1.3 * g)
    top = tronco[-1]; arriba = -math.pi / 2 + lean * 0.8
    n = rnd.choice([2, 3, 3, 4]); lados = [(-1) ** k for k in range(n)]; rnd.shuffle(lados)
    for k in range(n):                                             # al menos una rama a cada lado
        t0 = rnd.uniform(0.5, 1.0); p = (tronco[1][0] + (top[0] - tronco[1][0]) * t0, tronco[1][1] + (top[1] - tronco[1][1]) * t0)
        ang = arriba + lados[k] * rnd.uniform(0.45, 1.2)
        rama(p, ang, h * rnd.uniform(0.25, 0.45), max(0.6, 1.1 * g), 1 if h < 13 else 2)
    if rnd.random() < 0.5:                                         # un hueco en el tronco
        y = base - alto_t * rnd.uniform(0.3, 0.5); x = cx + lean * (base - y) * 0.4
        C.px([(x, y)], ramp[7]); C.px([(x - 1, y - 1)], ramp[1])
    im = C.png(); y0 = int(np.nonzero(np.array(im)[..., 3].any(1))[0][0])
    return im.crop((0, y0, im.width, im.height))                    # sin filas vacías arriba


def casa(rnd, w=14):
    h = int(w * 1.05); C = Comp(w + 6, h + 8); cx = C.w / 2; base = C.h - 2
    pared = C.poly(curva([(cx - w / 2, base), (cx - w / 2 + 0.3, base - h * 0.48), (cx + w / 2 - 0.3, base - h * 0.48), (cx + w / 2, base)], 3))
    C.pieza(pared, C.color(np.clip(C.I_borde(pared) * 0.4 + 0.5 - (C.xx > cx + w * 0.15) * 0.25, 0, 1), CAL, dither=0.3), perfil=CAL[7])
    for x in (cx - w / 2 + 1.5, cx + w / 2 - 1.5): C.trazo([(x, base - h * 0.46), (x, base - 0.5)], MADERA[4], solo=pared)   # entramado
    C.trazo([(cx - w / 2, base - h * 0.28), (cx + w / 2, base - h * 0.28)], MADERA[4], solo=pared)
    puerta = C.poly(curva([(cx + 0.5, base), (cx + 0.6, base - 4), (cx + 2, base - 5), (cx + 3.4, base - 4), (cx + 3.5, base)], 3))
    C.pieza(puerta, C.color(C.I_borde(puerta) * 0.7, MADERA, dither=0), perfil=MADERA[6])
    ven = C.elipse(cx - w * 0.24, base - h * 0.32, 1.6, 1.4)
    C.pieza(ven, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#ffd860"), np.uint8), perfil="#8a4a18")
    C.px([(cx - w * 0.24 - 0.5, base - h * 0.32 - 0.5)], "#fff6c0")
    # chimenea por detrás del tejado, de piedra
    ch = C.poly(curva([(cx + w * 0.18, base - h * 0.62), (cx + w * 0.18, base - h - 1), (cx + w * 0.34, base - h - 1.2), (cx + w * 0.34, base - h * 0.62)], 3))
    C.pieza(ch, C.color(C.I_borde(ch, spec=0.2), ROCA, dither=0.2), perfil=ROCA[8])
    # tejado a dos aguas: el faldón de la izquierda al sol, alero que sobresale y caballete curvo
    techo = C.poly(curva([(cx - w / 2 - 2, base - h * 0.44), (cx - w * 0.2, base - h * 0.8), (cx, base - h * 0.98), (cx + w * 0.2, base - h * 0.8), (cx + w / 2 + 2, base - h * 0.44), (cx, base - h * 0.5)], 4))
    It = np.where(C.xx < cx, 0.75, 0.38) + C.I_borde(techo) * 0.2 - 0.1
    C.pieza(techo, C.color(np.clip(It, 0, 1), TEJA, dither=0.4), perfil=TEJA[7])
    for k in range(1, 4):                                          # hileras de tejas
        C.trazo([(cx - w / 2 - 1 + k * 1.6, base - h * 0.44 - k * 2.2), (cx, base - h * 0.5 - k * 2.2)], TEJA[5], solo=techo)
        C.trazo([(cx, base - h * 0.5 - k * 2.2), (cx + w / 2 + 1 - k * 1.6, base - h * 0.44 - k * 2.2)], TEJA[7], solo=techo)
    return C.png()


def sauce(rnd, r):
    """Árbol de ciénaga: tronco retorcido y copa caída de musgo que cuelga en flecos."""
    C = Comp(int(2 * r + 8), int(2.4 * r + 10)); cx = C.w / 2; cy = r + 2
    MUS = tonos(["#a8b870", "#7a8c50", "#56683c", "#3a4a2c", "#24301e", "#141c12"], 10)
    for a, b in [((cx, C.h - 2), (cx - 1.5, cy + r * 0.6)), ((cx - 1.5, cy + r * 0.6), (cx + 1, cy))]:
        C.pieza(C.capsula(a, b, 1.6, 1.3), C.color(C.I_cil(a, b, 1.6, spec=0.2), tonos(["#8a7a5a", "#64563e", "#443a2a", "#2a2218"], 6)), perfil="#1e180e")
    m, I = union_I(C, [(cx, cy, r * 1.1, r * 0.75), (cx - r * 0.5, cy + 0.5, r * 0.6, r * 0.5), (cx + r * 0.55, cy + 0.4, r * 0.6, r * 0.5)], spec=0.1, mezcla=0.5)
    C.pieza(m, C.color(I, MUS, dither=0.45), perfil=MUS[8])
    for k in range(int(r * 1.6)):                                  # flecos de musgo que cuelgan
        x = cx - r * 1.05 + k * (2.1 * r / (r * 1.6)); L = rnd.uniform(2, r * 0.9)
        y0 = cy + r * 0.45 * math.sqrt(max(0, 1 - ((x - cx) / (r * 1.15)) ** 2))
        f = C.capsula((x, y0), (x + 0.3, y0 + L), 0.6, 0.4)
        C.pieza(f, C.color(C.I_cil((x, y0), (x, y0 + L), 0.6) * 0.8, MUS, dither=0), perfil=MUS[8])
    return C.png()


def palmera(rnd, h):
    C = Comp(int(h * 1.1) + 6, int(h) + 4); cx = C.w / 2; base = C.h - 2
    pts = [(cx, base), (cx + h * 0.08, base - h * 0.4), (cx + h * 0.02, base - h * 0.75)]
    for (a, b) in zip(pts, pts[1:]):
        C.pieza(C.capsula(a, b, 1.6, 1.3), C.color(C.I_cil(a, b, 1.6, spec=0.2), MADERA), perfil=MADERA[6])
    for k in range(4): C.px([(cx + h * 0.06 * (k / 4) - 1, base - 3 - k * h * 0.17)], MADERA[5])   # anillos del tronco
    tx, ty = pts[-1]
    for ang, L in [(-2.7, h * 0.5), (-2.1, h * 0.45), (-1.0, h * 0.45), (-0.4, h * 0.5), (-1.6, h * 0.35), (2.8, h * 0.3), (0.3, h * 0.32)]:
        mid = (tx + math.cos(ang) * L * 0.55, ty + math.sin(ang) * L * 0.55 - 2)
        fin = (tx + math.cos(ang) * L, ty + math.sin(ang) * L * 0.6 + L * 0.25)
        for a, b, r0, r1 in [((tx, ty), mid, 1.7, 1.5), (mid, fin, 1.5, 0.5)]:
            C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, r0, spec=0.2), HOJA), perfil=HOJA[8])
    C.pieza(C.elipse(tx + 0.5, ty + 1, 1.8, 1.4), C.color(C.I_esfera(tx, ty + 0.5, 1.8, 1.4, spec=0.3), MADERA, dither=0))   # cocos
    return C.png()


def junco(rnd, h):
    C = Comp(9, int(h) + 3); cx = 4.5; base = C.h - 1.5
    for k, dx in enumerate((-2.4, 0, 2.2)):
        top = (cx + dx * 1.3, base - h * (0.7 + 0.3 * (k == 1)))
        C.pieza(C.capsula((cx + dx * 0.5, base), top, 0.6, 0.45), C.color(C.I_cil((cx, base), top, 0.6), CANA, dither=0), perfil=CANA[5])
        if k == 1:
            e = C.elipse(top[0], top[1] + 2, 1.1, 2.0)
            C.pieza(e, C.color(C.I_esfera(top[0] - 0.4, top[1] + 1.5, 1.1, 2.0, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
    return C.png()


def monte(rnd, w, h, nieve=0.4):
    """Un macizo: picos de cresta quebrada con hombros y collados; aristas que bajan de cada pico y separan caras al sol
    (izquierda, con la arista clara) y caras en sombra; la roca en facetas con grietas; la nieve cubre las cumbres y baja
    en lenguas por las canales entre aristas."""
    C = Comp(int(w) + 4, int(h) + 4); base = C.h - 2; x0 = 2
    rs = np.random.RandomState(rnd.randint(0, 9999))
    xs = np.arange(C.w) + 0.5
    # cumbres: la principal hacia el centro, otras más bajas a los lados y hombros en las faldas; donde se cruzan, collados
    pk = [(x0 + w * rnd.uniform(0.42, 0.58), h, w * 0.5)]
    for d in rnd.sample([-1, 1], rnd.choice([1, 2])):
        pk.append((pk[0][0] + d * w * rnd.uniform(0.22, 0.32), h * rnd.uniform(0.55, 0.8), w * rnd.uniform(0.26, 0.34)))
    for d in (-1, 1):
        if rnd.random() < 0.7: pk.append((pk[0][0] + d * w * rnd.uniform(0.34, 0.42), h * rnd.uniform(0.3, 0.45), w * 0.18))
    px_ = [p[0] for p in pk]; ph_ = [p[1] for p in pk]
    perfil = np.zeros(C.w)
    for p, hh, half in pk:
        u = np.abs(xs - p) / half
        perfil = np.maximum(perfil, hh * np.clip(1 - u, 0, 1) ** 1.6)
    escal = np.cumsum(rs.randn(C.w)) * 0.5; escal -= ndimage.gaussian_filter1d(escal, 3)
    lomo = ndimage.gaussian_filter1d(rs.randn(C.w), 2.5) * 7
    perfil = np.clip(perfil + (escal * 1.8 + lomo) * np.clip(perfil / h * 3, 0, 1), 0, None)   # la cresta se quiebra en escalones de roca
    alto = base - perfil
    pie = base - 5 * ((xs - C.w / 2) / (w / 2)) ** 2 + ndimage.gaussian_filter1d(rs.randn(C.w), 2) * 1.6
    m = (C.yy >= alto[None, :]) & (C.yy <= pie[None, :]) & (perfil[None, :] > 0.5)
    m = ndimage.binary_opening(m, iterations=1) | (m & (C.yy > base - 3))
    # aristas: de cada cumbre baja una (o dos) que se tuerce, y otra de cada hombro
    aristas = []                                                    # (y de arriba, x en cada fila)
    for p, hh in zip(px_, ph_):
        for _ in range(1):
            ytop = base - hh + 0.5; dx = rnd.uniform(-0.45, 0.45); fase = rnd.uniform(0, 6)
            x_a = p + (C.yy[:, 0] - ytop) * dx + 1.6 * np.sin((C.yy[:, 0] - ytop) / rnd.uniform(5, 9) + fase) * np.clip((C.yy[:, 0] - ytop) / 6, 0, 1)
            aristas.append((ytop, x_a))
    for k in range(rnd.randint(0, 2)):                              # espolones más bajos que nacen en la falda
        p = x0 + w * rnd.uniform(0.15, 0.85); ytop = alto[int(min(C.w - 1, p))] + rnd.uniform(3, 8)
        x_a = p + (C.yy[:, 0] - ytop) * rnd.uniform(-0.5, 0.5); aristas.append((ytop, x_a))
    # en cada fila: a la izquierda de una arista, cara al sol; a su derecha, cara en sombra hasta la vaguada
    I = np.zeros((C.h, C.w)); cara = np.zeros((C.h, C.w), int); vag = np.full((C.h, C.w), 99.0); junto = np.full((C.h, C.w), 99.0)
    for y in range(C.h):
        xa = sorted([xa_[y] for yt, xa_ in aristas if y + 0.5 >= yt])
        lim = [-1e9] + xa + [1e9]
        for k in range(len(lim) - 1):
            a, b = lim[k], lim[k + 1]
            medio = 0 < k < len(lim) - 2
            if len(lim) == 2: v = C.w / 2
            elif medio: v = a + (b - a) * (0.5 + 0.12 * math.sin(y / 5 + k * 2))
            else: v = a if k == 0 else b                             # fuera de las aristas: todo al sol a la izquierda, en sombra a la derecha
            sel = (xs > a) & (xs <= b)
            if not sel.any(): continue
            luz_ = xs[sel] > v                                       # pasada la vaguada, la ladera mira a la izquierda: al sol
            I[y, sel] = np.where(luz_, 0.74, 0.36)
            cara[y, sel] = np.where(luz_, 2 * k + 1, 2 * k)
            vag[y, sel] = np.abs(xs[sel] - v) if medio else 99
            junto[y, sel] = np.minimum(np.abs(xs[sel] - a), np.abs(xs[sel] - b))
    # facetas: escalones de roca que cortan cada cara; cada faceta con su tono y una grieta en su borde de abajo
    paso = rnd.uniform(5, 8)
    estr = np.floor((C.yy + ndimage.gaussian_filter1d(rs.randn(C.w), 3)[None, :] * 3 + C.xx * np.where(cara % 2 == 1, 0.55, -0.45)) / paso)
    tono = ((estr * 7.3 + cara * 3.1) % 5) / 5 - 0.5
    I = I + tono * 0.12 - np.clip((C.yy - (base - h * 0.35)) / (h * 0.35), 0, 1) * 0.08
    I = np.where(vag < 1.6, I - 0.08, I)                            # la vaguada, más honda
    I = np.where((junto < 1.2) & (I > 0.55), I + 0.2, I)            # arista clara del lado del sol
    C.pieza(m, C.color(np.clip(I, 0, 1), ROCA, dither=0.2), perfil=ROCA[8])
    borde_e = (estr != np.roll(estr, 1, 0)) & m & np.roll(m, 1, 0)
    trozo = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.2) > 0.55
    grieta = borde_e & trozo & (junto > 1.5)
    C.rgb[grieta] = rgb(ROCA[8])
    lab = np.roll(np.roll(grieta, -1, 0), -1, 1) & m & ~grieta & (I > 0.5)
    C.rgb[lab] = rgb(ROCA[1])                                       # labio claro sobre cada grieta
    # nieve: el manto de las cumbres y lenguas que bajan por las canales (las vaguadas entre aristas)
    ruido_n = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.0)
    prof = C.yy - alto[None, :]
    manto = prof < (perfil[None, :] * nieve * 0.9 - h * 0.1 + (ruido_n - 0.5) * 6) * (perfil[None, :] > h * 0.4)
    largo = h * rnd.uniform(0.35, 0.6)
    canal = (vag < 3.0 * np.clip(1 - prof / largo, 0, 1) ** 0.7 + (ruido_n - 0.5) * 1.4) & (prof < largo) & (perfil[None, :] > h * 0.3)
    ni = m & (manto | canal)
    ni = ndimage.binary_opening(ni) | (ni & manto)
    pie_n = m & (C.yy > pie[None, :] - 2.5 - ruido_n * 5) & (ruido_n > 0.42)            # el pie se hunde en la nieve del suelo
    ni |= ndimage.binary_opening(pie_n)
    In = np.where(I > 0.55, 0.95, 0.52) + (ruido_n - 0.5) * 0.15
    In = np.where(C.yy > pie[None, :] - 8, np.maximum(In, 0.7), In)
    C.pieza(ni, C.color(np.clip(In, 0, 1), NIEVE, dither=0.2), perfil=NIEVE[6])
    a = C.final()
    sil = a[..., 3] > 0; tinta = sil & np.all(a[..., :3] == INK, -1)
    abajo = tinta & np.roll(sil & ~tinta, 1, 0) & (C.yy > base - h * 0.45)                 # la falda se funde con el suelo, sin tinta
    a[abajo, 3] = 0
    return Image.fromarray(a, "RGBA")


def torre():
    """La torre de los farolillos: peñasco, torre de piedra con ventanas apagadas, tejado de pizarra y seis farolillos."""
    C = Comp(44, 72); cx = 22
    PIZ = tonos(["#7a6e9a", "#54487a", "#3a3058", "#26203e", "#16122a"], 9)
    # peñasco de roca oscura: varias masas redondeadas que se solapan y se hunden en el suelo, aristas gastadas al sol
    pe, Ip = union_I(C, [(cx - 1, 61, 15, 6.5), (cx - 11, 65, 9, 6), (cx + 10, 64.5, 10, 6.5), (cx - 16, 69, 6, 3.6), (cx + 17, 69, 5.4, 3.4),
                         (cx + 4, 59.5, 8, 4)], spec=0.2, mezcla=0.5)
    pe &= C.yy < 71.5
    C.pieza(pe, C.color(Ip, PIEDRA_T, dither=0.25), perfil=PIEDRA_T[8])
    canto = pe & ~ndimage.binary_erosion(pe) & (C.yy < 66) & (C.xx < cx + 8)
    C.rgb[canto & (np.roll(~pe, 1, 0) | np.roll(~pe, 1, 1))] = rgb(PIEDRA_T[1])                # arista gastada, al sol
    for pts in [[(cx - 12, 63.5), (cx - 10.5, 66.5), (cx - 11.5, 70)], [(cx + 8, 61.5), (cx + 10.5, 64.5), (cx + 10, 68)], [(cx - 3, 65.5), (cx - 1.5, 69.5)]]:
        c = curva(pts, 4, cerrada=False)
        C.trazo(c, PIEDRA_T[8], solo=pe); C.trazo([(x - 1, y) for x, y in c], PIEDRA_T[3], solo=pe)  # grieta con labio claro
    sombra_base = pe & (C.yy > 69)
    C.oscurece(sombra_base, 0.85)
    # fuste: cilindro de piedra que se estrecha hacia arriba, hiladas curvas y juntas a tresbolillo
    fuste = C.poly(curva([(cx - 8, 60), (cx - 7.5, 40), (cx - 6.5, 20), (cx + 6.5, 20), (cx + 7.5, 40), (cx + 8, 60)], 5)) | C.elipse(cx, 60, 8, 2)
    C.pieza(fuste, C.color(C.I_cil_v(cx - 1, 8, spec=0.2), PIEDRA_T, dither=0.35), perfil=PIEDRA_T[9])
    for j, y in enumerate(np.arange(23, 60, 3)):
        r = 6.5 + (y - 20) / 40 * 1.5
        C.trazo([(cx - r + k, y + 0.9 * (1 - ((k - r) / r) ** 2)) for k in np.arange(0, 2 * r + 0.1, 1)], PIEDRA_T[8], solo=fuste)
        for x in np.arange(cx - r + 1.5 + (j % 2) * 2, cx + r, 4): C.px([(x, y + 1.6 + 0.9 * (1 - ((x - cx) / r) ** 2))], PIEDRA_T[8])
    # puerta en arco al pie, y ventanas apagadas con un resplandor violeta
    puerta = C.poly(curva([(cx - 2.6, 61.5), (cx - 2.6, 57), (cx, 54.5), (cx + 2.6, 57), (cx + 2.6, 61.5)], 4))
    C.pieza(puerta, C.color(C.I_borde(puerta) * 0.5, MADERA, dither=0), perfil="#0e0a12")
    for x, y in [(cx - 2, 30), (cx + 3, 41), (cx - 1.5, 48)]:
        v = C.poly(curva([(x - 1.2, y + 2.4), (x - 1.2, y), (x, y - 1.6), (x + 1.2, y), (x + 1.2, y + 2.4)], 3))
        C.pieza(v, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#2a1838"), np.uint8), perfil="#0e0a12")
        C.px([(x, y + 0.5)], "#7a4ab0")
    # cornisa de piedra que sobresale bajo el tejado
    cor = C.elipse(cx, 21, 9.5, 2.6)
    C.pieza(cor, C.color(C.I_esfera(cx - 2, 19.5, 10, 4, spec=0.3), PIEDRA_T, dither=0.3), perfil=PIEDRA_T[9])
    # tejado cónico de pizarra con los lados curvos y la punta afilada
    tej = C.poly(curva([(cx - 10.5, 21), (cx - 6, 12.5), (cx - 2, 4.5), (cx, 0.8), (cx + 2, 4.5), (cx + 6, 12.5), (cx + 10.5, 21), (cx, 22.4)], 6))
    It = np.clip(C.I_cil_v(cx - 2, 10.5, spec=0.25) * 0.8 + C.I_borde(tej) * 0.25, 0, 1)
    C.pieza(tej, C.color(It, PIZ, dither=0.4), perfil="#100c1c")
    for y in (9, 13.5, 17.5):                                       # hileras de pizarra
        r = (y - 1) / 20 * 10.5
        C.trazo([(cx - r + k, y + 1.1 * (1 - ((k - r) / max(1, r)) ** 2)) for k in np.arange(0, 2 * r + 0.1, 1)], "#1e1830", solo=tej)
    # seis farolillos colgados del alero, apagados; dentro de cada uno, un hada presa brilla flojito
    colores = ["#ffd860", "#ff9ab8", "#a8e4ff", "#b8f08a", "#c8a8ff", "#ffb070"]
    for k, (x, y) in enumerate([(cx - 10, 26), (cx - 6, 28), (cx - 2, 29), (cx + 2, 29), (cx + 6, 28), (cx + 10, 26)]):
        C.trazo([(x, 21.5), (x, y - 2)], "#3a3050")
        f = C.elipse(x, y, 1.4, 1.9)
        C.pieza(f, C.color(C.I_esfera(x - 0.5, y - 0.6, 1.4, 1.9, spec=0.4), tonos(["#e0c070", "#a07830", "#604010", "#302008"], 5), dither=0), perfil="#201408")
        C.px([(x, y)], colores[k])
    return C.png()


# ---------------------------------------------------------------- el mapa
def mapa():
    rnd = random.Random(2026)
    M = Mapa()
    nombres = [p[0] for p in PUNTOS]
    P = np.array([(x, y) for _, x, y in PUNTOS], float)

    # regiones: zonas alrededor de cada punto con fronteras onduladas (distancias deformadas por ruido a dos escalas)
    wx = (fbm(11, (40, 20, 10, 5), (0.55, 0.28, 0.12, 0.05)) - 0.5) * 50 + (fbm(13, (16, 8), (0.7, 0.3)) - 0.5) * 22
    wy = (fbm(23, (40, 20, 10, 5), (0.55, 0.28, 0.12, 0.05)) - 0.5) * 50 + (fbm(29, (16, 8), (0.7, 0.3)) - 0.5) * 22
    peso = {"aldea": 0.92, "bosque": 1.1, "paramo": 1.0, "cienaga": 0.9, "montana": 0.85, "desierto": 0.86, "guarida": 1.0}
    D = np.stack([np.hypot(XX + wx - x, YY + wy - y) * peso[n] for n, x, y in PUNTOS], -1)
    orden = np.argsort(D, -1); d1 = np.take_along_axis(D, orden[..., :1], -1)[..., 0]; d2 = np.take_along_axis(D, orden[..., 1:2], -1)[..., 0]
    margen = d2 - d1
    # en la frontera un terreno entra en el otro en matas y lenguas (ruido estirado), no en un tramado
    rsf = np.random.RandomState(61)
    lenguas = ndimage.gaussian_filter(rsf.rand(H, W), (1.3, 2.8)); lenguas = (lenguas - lenguas.min()) / np.ptp(lenguas)
    mezcla = np.clip(lenguas * 0.7 + ruido(5, 62) * 0.3, 0, 1)
    reg = np.where(margen < 9 * np.clip((mezcla - 0.42) / 0.5, 0, 1), orden[..., 1], orden[..., 0])
    cuenta = np.stack([ndimage.uniform_filter((reg == k).astype(float), 3) for k in range(len(nombres))], -1)
    reg = np.argmax(cuenta, -1)                                                           # sin píxeles sueltos
    for k, (x, y) in enumerate(P): assert reg[int(y), int(x)] == k, nombres[k]
    REG = {n: reg == k for k, n in enumerate(nombres)}
    suave = {n: ndimage.gaussian_filter((reg == k).astype(float), 6) for k, n in enumerate(nombres)}

    # relieve: colinas suaves en todo; llano en la ciénaga; abrupto en la montaña
    alt = fbm(5) * 14
    amp = sum(suave[n] * a for n, a in [("aldea", 0.7), ("bosque", 0.9), ("paramo", 1.0), ("cienaga", 0.35), ("montana", 0.8), ("desierto", 0.3), ("guarida", 1.4)])
    Hm = alt * amp
    I = luz(Hm, 1.0)
    I = np.clip((I - 0.35) * 1.5 + 0.45, 0, 1)
    Is = np.clip(ndimage.gaussian_filter(I, 1.5) * 0.7 + 0.3, 0, 1)                    # la nieve: relieve suave, sin manchas
    # dunas: crestas que serpentean de arriba abajo; la ladera larga mira a la izquierda (al sol) y sube hasta una cresta
    # nítida, y detrás cae corta y en sombra; ondas finas del viento solo en algunos trechos de las laderas
    fase = (XX * 1.0 + YY * 0.32) / 21 + fbm(41, (48, 24), (0.7, 0.3)) * 2.4
    p = fase % 1.0
    Id = np.where(p < 0.74, 0.55 + 0.27 * (p / 0.74), 0.42 + 0.07 * ((p - 0.74) / 0.26))
    onda = np.sin(2 * math.pi * ((XX * 0.85 + YY * 0.55) / 3.3 + fbm(45, (24, 12), (0.6, 0.4)) * 5))
    Id = Id - 0.07 * ((onda > 0.55) & (ruido(9, 46) > 0.5) & (np.abs(p - 0.74) > 0.06))
    sd = np.clip(suave["desierto"] * 1.8 - 0.5, 0, 1)
    Id = Id * sd + np.clip(0.6 + (I - 0.6) * 0.5, 0, 1) * (1 - sd)                      # en la orilla del desierto las dunas se allanan
    for n in nombres:
        tex = (ruido(3, 100 + nombres.index(n)) - 0.5) * (0.05 if n in ("desierto", "montana") else 0.12)
        base_I = Id if n == "desierto" else Is if n == "montana" else I
        M.rgb[REG[n]] = colorea(np.clip(base_I + tex, 0, 1), SUELO[n], 0.2 if n in ("desierto", "montana") else 0.3)[REG[n]]

    # el camino: una curva que pasa por los siete puntos y serpentea entre ellos
    ctrl = [tuple(P[0])]
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; d = b - a; L = np.hypot(*d); nrm = np.array([-d[1], d[0]]) / L
        for t, s in ((0.33, 1), (0.66, -1)):
            ctrl.append(tuple(a + d * t + nrm * s * min(11, L * 0.12) * (1 if k % 2 or k == 2 else -1)))   # en el páramo gira abierto, sin horquilla
        ctrl.append(tuple(b))
    # no tiene cabos sueltos: sale de la puerta de una casa de la aldea y acaba en la puerta de la torre
    casa_cam = (P[0][0] - 14, P[0][1] - 12)                                                # pie de la casa donde empieza: el camino llega de frente a su puerta
    puerta_c = (casa_cam[0] + 3, casa_cam[1] - 3)
    puerta_t = (P[6][0] + 3, P[6][1] - LIBRE + 3 - 11)                                     # la puerta de la torre, sobre el peñasco
    ctrl = [puerta_c, (puerta_c[0] + 1, puerta_c[1] + 7)] + ctrl
    ctrl += [(P[6][0] + 2, P[6][1] - 10), puerta_t]
    camino = curva(ctrl, 10, cerrada=False)
    cam, dcam = linea_mask(camino, 2.6)

    # el río baja de los picos y se pierde en la ciénaga
    rio_pts = curva([(304, -4), (300, 30), (292, 62), (298, 96), (290, 124), (280, 146), (282, 170), (290, 196)], 10, cerrada=False)
    _, drio = linea_mask(rio_pts, 0)
    anchura = 2.2 + np.clip((YY - 20) / 160, 0, 1) * 2.4
    rio = drio <= anchura
    # charcas de la ciénaga: agua oscura y quieta
    charca = REG["cienaga"] & (fbm(77, (20, 10, 5), (0.6, 0.3, 0.1)) > 0.56) & (dcam > 5)
    charca |= ((XX - 292) / 22) ** 2 + ((YY - 204) / 13) ** 2 <= 1                       # la charca grande donde muere el río
    charca &= ~(np.hypot(XX - P[3][0], YY - P[3][1]) < LIBRE)
    charca = ndimage.gaussian_filter(charca.astype(float), 1.8) + (ruido(3, 78) - 0.5) * 0.25 > 0.5     # orillas curvas e irregulares
    charca &= REG["cienaga"] | (((XX - 292) / 24) ** 2 + ((YY - 204) / 15) ** 2 <= 1)
    charca &= (dcam > 5) & ~(np.hypot(XX - P[3][0], YY - P[3][1]) < LIBRE)
    agua = (rio | charca) & ~cam
    Iw = np.clip(0.5 + (ruido(4, 9) - 0.5) * 0.4 - np.clip(ndimage.distance_transform_edt(agua) / 8, 0, 0.3), 0, 1)
    M.rgb[rio & ~cam] = colorea(Iw, AGUA, 0.4)[rio & ~cam]
    M.rgb[charca & ~cam] = colorea(Iw * 0.8, CHARCA, 0.4)[charca & ~cam]
    orilla = ndimage.binary_dilation(agua, iterations=1) & ~agua & ~cam
    M.rgb[orilla] = (M.rgb[orilla] * 0.6).astype(np.uint8)
    brillo = agua & (np.roll(~agua, 1, 0)) & (BY < 0.2)                                    # la luz en el borde de arriba del agua
    M.rgb[ndimage.binary_dilation(brillo) & rio & ~charca & (BY < -0.1)] = rgb(AGUA[1])      # solo en el río; las charcas, quietas
    for _ in range(40):                                                                    # destellos en el agua
        ys, xs = np.nonzero(agua); k = rnd.randrange(len(xs)); M.rgb[ys[k], xs[k]] = rgb("#e8f8ff")
    rsd = np.random.RandomState(5)
    for (y, x) in zip(*np.nonzero(charca & (rsd.rand(H, W) < 0.012))):                    # nenúfares
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): M.rgb[min(H - 1, y + dy), min(W - 1, x + dx)] = rgb("#6a9a48" if dy == 0 else "#3e6a30")

    # el camino: el mismo de tierra en todo el mapa, algo hundido: borde oscuro fuera, la pared de arriba a la izquierda en
    # sombra y la de abajo a la derecha al sol; solo cambia de tono con el terreno (más oscuro en la arena y en la ciénaga)
    # y en la montaña se cubre de nieve, más en los bordes que en el centro pisado
    gy_c, gx_c = np.gradient(ndimage.gaussian_filter(dcam, 0.7))
    cara_c = -(gx_c + gy_c)                                       # > 0: este lado del camino está arriba a la izquierda
    Ic = 0.6 + (ruido(2, 31) - 0.5) * 0.3 + (ruido(6, 32) - 0.5) * 0.12
    pared = cam & (dcam > 1.5)
    Ic = np.where(pared & (cara_c > 0.2), Ic - 0.2, np.where(pared & (cara_c < -0.2), Ic + 0.14, Ic))
    sc = suave["cienaga"]; sp = suave["paramo"]
    M.rgb[cam] = colorea(np.clip(Ic, 0, 1), TIERRA, 0.4)[cam]
    borde = (dcam > 2.6) & (dcam <= 3.6) & ~agua
    M.rgb[borde] = (M.rgb[borde] * 0.62).astype(np.uint8)
    rgb_cam = M.rgb.copy()                                                                 # para volver a pintar la subida al peñasco

    # claros alrededor de cada punto: el suelo se aplana y se aclara un poco para el marcador
    for k, (x, y) in enumerate(P):
        d = np.hypot(XX - x, YY - y)
        claro = (d < 12) & ~cam & ~ndimage.binary_dilation(cam, iterations=1)
        f = (1.08 - 0.06 * np.clip((d - 8) / 4, 0, 1))[claro]
        M.rgb[claro] = np.clip(M.rgb[claro].astype(float) * f[:, None], 0, 255).astype(np.uint8)

    # ---------------- lo que se alza: se pinta de arriba abajo para que lo de delante tape a lo de detrás
    objetos = []                                                   # (y del pie, x, sprite)
    libre = np.ones((H, W), bool)
    for x, y in P: libre &= np.hypot(XX - x, YY - y) > LIBRE
    libre &= dcam > 4.5
    libre &= ~ndimage.binary_dilation(agua, iterations=2)

    def sitio(zona, sep, intentos, margen=6, extra=None):
        ys, xs = np.nonzero(zona & libre & (XX > margen) & (XX < W - margen) & (YY > margen + 4) & (YY < H - 3))
        hechos = []
        for _ in range(intentos):
            if not len(xs): break
            k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
            if all(math.hypot(x - a, y - b) >= sep for a, b in hechos + (extra or [])): hechos.append((x, y))
        return hechos

    # aldea: casas alrededor del punto, árboles redondos, un huerto
    ax, ay = P[0]
    objetos.append((casa_cam[1], casa_cam[0], casa(rnd, 18), "forzar"))                    # la casa donde nace el camino
    for k, (dx, dy) in enumerate([(-38, -8), (14, -26), (-38, 10), (-18, 24), (26, 6), (8, 30), (34, 28), (-44, -34)]):
        x, y = ax + dx + rnd.uniform(-2, 2), ay + dy + rnd.uniform(-2, 2)
        objetos.append((y, x, casa(rnd, rnd.choice([16, 18, 18, 20]))))
    for cx_, cy_, rx_, ry_, ang in [(ax - 34, ay - 62, 20, 11, 0.3), (ax + 4, ay - 66, 16, 10, -0.2), (ax - 40, ay + 34, 14, 7, 0.1)]:   # huertos con surcos
        hu = (((XX - cx_) * math.cos(ang) + (YY - cy_) * math.sin(ang)) / rx_) ** 2 + ((-(XX - cx_) * math.sin(ang) + (YY - cy_) * math.cos(ang)) / ry_) ** 2 <= 1
        hu &= REG["aldea"] & (dcam > 4) & (YY < H - 4)
        surco = ((XX * math.sin(ang + 1.2) + YY * math.cos(ang + 1.2)) % 4) < 1.6
        M.rgb[hu] = colorea(np.clip(I * 0.6 + 0.3, 0, 1), tonos(["#c8a868", "#a8844c", "#866238", "#5e4428", "#3a2a18"], 8), 0.4)[hu]
        M.rgb[hu & surco] = colorea(np.clip(I * 0.6 + 0.25, 0, 1), tonos(["#b8d870", "#86ac4a", "#5a8434", "#3a5a24"], 6), 0.3)[hu & surco]
        borde_h = ndimage.binary_dilation(hu) & ~hu & REG["aldea"] & (dcam > 4)
        M.rgb[borde_h & ((XX + YY) % 3 < 2)] = rgb(MADERA[3])                               # cerca de palos
        libre &= ~ndimage.binary_dilation(hu, iterations=3)
    for x, y in sitio(REG["aldea"] & (np.hypot(XX - ax, YY - ay) > 44), 18, 200):
        objetos.append((y, x, arbol(rnd, rnd.uniform(4.5, 6.5))))
    # bosque: muchos árboles juntos, de copas grandes, algunos más oscuros
    for x, y in sitio(REG["bosque"], 8.5, 2500):
        objetos.append((y, x, arbol(rnd, rnd.uniform(5, 7.5), HOJA if rnd.random() < 0.6 else HOJA_OSC)))
    # páramo: rocas, piedras de pie y algún árbol seco doblado por el viento
    for x, y in sitio(REG["paramo"], 18, 400):
        r = rnd.random()
        objetos.append((y, x, roca(rnd, rnd.uniform(2.5, 4.5), tonos(["#c8bca8", "#a0937c", "#7a6e5a", "#564c3e", "#3a3228", "#221e18"], 10)) if r < 0.6 else (menhir(rnd, rnd.uniform(10, 14)) if r < 0.8 else arbol_seco(rnd, rnd.uniform(14, 18)))))
    # ciénaga: juncos en las orillas y árboles muertos
    orillas = REG["cienaga"] & ndimage.binary_dilation(charca, iterations=4) & ~ndimage.binary_dilation(charca, iterations=1)
    for x, y in sitio(orillas, 6, 900):
        objetos.append((y, x, junco(rnd, rnd.uniform(6, 9))))
    for x, y in sitio(REG["cienaga"] & ~orillas, 16, 300):
        objetos.append((y, x, sauce(rnd, rnd.uniform(5, 6.5))))
    # montaña: picos nevados, el más alto detrás; pinos con nieve abajo
    mx, my = P[4]
    for dx, dy, w_, h_ in [(-2, -34, 76, 62), (-56, -46, 62, 46), (52, -52, 66, 54), (-84, -26, 48, 34), (44, -16, 46, 34), (-42, -18, 40, 28), (72, 8, 44, 30)]:
        x, y = mx + dx, my + dy
        if 0 < x < W and REG["montana"][min(H - 1, max(0, int(y))), int(min(W - 1, x))]:
            objetos.append((y, x, monte(rnd, w_, h_)))
    for x, y in sitio(REG["montana"] & (YY > 70), 10, 300):
        objetos.append((y, x, pino(rnd, rnd.uniform(11, 15), nieve=True)))
    # desierto: un oasis con palmeras lejos del camino, y rocas peladas
    ox, oy = P[5][0] - 34, P[5][1] + 22
    oasis = ((XX - ox) / 9) ** 2 + ((YY - oy) / 5) ** 2 <= 1
    M.rgb[oasis] = colorea(np.clip(0.55 + (ruido(3, 3) - 0.5) * 0.3, 0, 1), AGUA, 0.4)[oasis]
    M.rgb[ndimage.binary_dilation(oasis, iterations=2) & ~oasis] = rgb("#6a9a48")
    for dx, dy in [(-9, -3), (8, -4), (2, 6)]:
        objetos.append((oy + dy, ox + dx, palmera(rnd, rnd.uniform(14, 17))))
    for x, y in sitio(REG["desierto"] & ~ndimage.binary_dilation(oasis, iterations=12), 26, 300):
        objetos.append((y, x, roca(rnd, rnd.uniform(2, 3.5), tonos(["#f0d0a0", "#d0a878", "#a88058", "#7a5a3c", "#4e3824", "#2e2014"], 10))))
    # guarida: la torre sobre su peñasco, justo detrás del punto; rocas negras y árboles muertos
    gx, gy = P[6]
    objetos.append((gy - LIBRE + 3, gx + 3, torre(), "forzar"))
    MAD_G = tonos(["#6a5a6e", "#4a3e52", "#30283a", "#1e1826", "#100c16"], 8)
    for x, y in sitio(REG["guarida"], 21, 300):                     # en corros de uno a cuatro, no en filas
        for k in range(rnd.choice([1, 2, 2, 3, 4])):
            xx, yy = (x, y) if not k else (x + rnd.gauss(0, 9), y + rnd.gauss(0, 5))
            if not (0 < xx < W and 0 < yy < H) or not (REG["guarida"] & libre)[int(yy), int(xx)]: continue
            if any(math.hypot(xx - o[1], yy - o[0]) < 7 for o in objetos[-6:]): continue
            r = rnd.random()
            objetos.append((yy, xx, arbol_seco(rnd, rnd.uniform(9, 18), MAD_G) if r < 0.6 else roca(rnd, rnd.uniform(1.8, 4), PIEDRA_T)))

    # nada puede tapar el camino ni los claros de los puntos; solo los juncos se meten en el agua
    vedado = (dcam <= 3.8)
    for x, y in P: vedado |= np.hypot(XX - x, YY - y) <= LIBRE - 2
    for o in sorted(objetos, key=lambda o: o[0]):
        y, x, im = o[:3]; forzar = len(o) > 3
        a = np.array(im)[..., 3] > 0; h, w = a.shape
        x0, y0 = int(round(x - w / 2)), int(round(y - h))
        ys, xs = np.nonzero(a); X, Y = xs + x0, ys + y0; ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
        if not forzar and vedado[Y[ok], X[ok]].any(): continue
        M.pega(im, x, y)

    # el camino sube por el peñasco hasta la puerta de la torre: se vuelve a pintar encima de la roca
    subida = (dcam <= 3.6) & (YY > puerta_t[1] - 0.5) & (YY < P[6][1] - 6) & (np.abs(XX - puerta_t[0]) < 9)
    M.rgb[subida] = rgb_cam[subida]
    # humo de las chimeneas de la aldea (se va hacia la derecha)
    # marco: viñeta suave y un borde de tinta
    d_borde = np.minimum.reduce([XX, YY, W - XX, H - YY])
    vin = np.clip(1 - (10 - d_borde) / 10, 0, 1) * 0.35 + 0.65
    vin = np.where(d_borde < 10, vin, 1.0)
    M.rgb[...] = (M.rgb * vin[..., None]).astype(np.uint8)
    M.rgb[d_borde < 2] = INK
    idx = [int(np.argmin([math.hypot(x - px, y - py) for x, y in camino])) for px, py in P]   # dónde pasa el camino por cada punto
    tramos = [[(round(x), round(y)) for x, y in camino[idx[k]:idx[k + 1] + 1:3]] for k in range(len(P) - 1)]
    for k, t in enumerate(tramos): t[0] = tuple(int(v) for v in P[k]); t[-1] = tuple(int(v) for v in P[k + 1])
    return M, P, tramos


def main():
    M, P, tramos = mapa()
    UI.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(M.rgb, "RGB")
    im.save(UI / "MAPA.png")
    (UI / "mapa.json").write_text(json.dumps({"puntos": [{"x": int(x), "y": int(y)} for x, y in P],
                                               "tramos": tramos}, ensure_ascii=False) + "\n")
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    im.resize((W * 2, H * 2), Image.NEAREST).save(rutas.REVISION / "MAPA.png")
    print(UI / "MAPA.png")


if __name__ == "__main__":
    main()
