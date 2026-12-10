# Mapa del viaje: un pergamino con el camino señalado y siete paradas dibujadas a mano (tinta parda irregular y
# acuarela con algo de tramado; nada de luz de sprite dentro del papel). Todo a 2x, como la interfaz.
#   mapa.png         el mapa completo, con el camino entero (para enseñarlo o para el modo desarrollador)
#   mapa_base.png    el mismo mapa sin el camino (el juego pinta encima lo recorrido)
#   mapa_camino.png  solo el camino entero, sobre transparente, del mismo tamaño que el mapa
#   mapa_tramo1..6   solo el tramo k (de la parada k-1 a la k), sobre transparente, del mismo tamaño
#   mapa.json        tamaño, paradas, la polilínea de cada tramo y los marcadores con su punto de anclaje
#   mapa_hecho.png, mapa_actual_a/_b.png, mapa_bloqueado.png: marcadores que se ponen encima de cada parada
# Paradas: 0 la plaza del pueblo (tutorial), 1 la pradera (1-10), 2 el bosque viejo (11-25), 3 el paso helado
# (26-55), 4 las ruinas con la luna roja (56-105), 5 y 6 dos lugares lejanos aún sin decidir, tapados por niebla.
# Uso: herramientas/py src/arte/mapa.py
import rutas
import json, math
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER
from hd import tonos
from hd2 import Comp, MADERA, HIERRO
from villanos_hd import curva, GRIS
from cartel import PAPEL, LACRE, ORO

UI = rutas.RAIZ / "assets" / "ui"
W, H = 288, 400
TINTA = "#3e2616"                  # tinta sepia de los dibujos
TINTA_CLARA = "#6a4628"            # donde la pluma carga menos
CAMINO = ("#a8382a", "#74221a")    # tinta roja del camino: trazo y su lado de sombra

# las siete paradas (x, y en píxeles del PNG) y dónde va el dibujo de cada una
PARADAS = [
    {"id": 0, "nombre": "La plaza del pueblo", "villanos": "tutorial", "xy": (122, 364)},
    {"id": 1, "nombre": "La pradera", "villanos": "1-10", "xy": (172, 318)},
    {"id": 2, "nombre": "El bosque viejo", "villanos": "11-25", "xy": (122, 262)},
    {"id": 3, "nombre": "El paso helado", "villanos": "26-55", "xy": (166, 210)},
    {"id": 4, "nombre": "Las ruinas de la luna roja", "villanos": "56-105", "xy": (120, 154)},
    {"id": 5, "nombre": "Lejos (sin decidir)", "villanos": "106-165", "xy": (168, 100)},
    {"id": 6, "nombre": "Más lejos (sin decidir)", "villanos": "166-", "xy": (124, 58)},
]
# puntos de paso de cada tramo, para que el camino serpentee en vez de ir en zigzag
MEDIOS = [[(162, 372), (188, 352)],
          [(150, 300), (176, 286), (152, 270)],
          [(142, 246), (132, 230), (150, 222)],
          [(186, 186), (160, 172), (142, 168)],
          [(98, 130), (128, 118), (146, 110)],
          [(186, 82), (158, 70)]]


def ruido(h, w, sigma, semilla, wrap=False):
    r = np.random.RandomState(semilla).rand(h, w)
    n = ndimage.gaussian_filter(r, sigma, mode="wrap" if wrap else "reflect")
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


# ---------------------------------------------------------------- herramientas de dibujo a mano
class Vista:
    """El lienzo visto a otra escala alrededor de un punto: los dibujitos se escriben en sus medidas de boceto y
    salen más grandes sin engordar el trazo (la pluma sigue siendo de 1-2 px)."""

    def __init__(self, C, cx=0.0, cy=0.0, s=1.0):
        self.R, self.cx, self.cy, self.s = C, cx, cy, s
        self.w, self.h, self.rgb = C.w, C.h, C.rgb
        self.xx = (C.xx - cx) / s + cx; self.yy = (C.yy - cy) / s + cy

    def a(self, x, y): return (self.cx + (x - self.cx) * self.s, self.cy + (y - self.cy) * self.s)
    def elipse(self, cx, cy, rx, ry, rot=0.0):
        return ((self.xx - cx) / rx) ** 2 + ((self.yy - cy) / ry) ** 2 <= 1
    def poly(self, pts): return self.R.poly([self.a(x, y) for x, y in pts])


class Pluma:
    """Dibuja a tinta y acuarela sobre el rgb de un Comp, solo dentro de la hoja (no toca la silueta)."""

    def __init__(self, C, hoja, semilla=7):
        self.R, self.hoja = C, hoja
        self.C = Vista(C)
        self.rnd = np.random.RandomState(semilla)
        self.n1 = ruido(C.h, C.w, 2.0, semilla + 1)
        self.n2 = ruido(C.h, C.w, 0.8, semilla + 2)

    def escala(self, cx, cy, s):
        self.C = Vista(self.R, cx, cy, s); return self

    def _pon(self, x, y, col):
        if 0 <= x < self.C.w and 0 <= y < self.C.h and self.hoja[y, x]:
            self.C.rgb[y, x] = rgb(col)

    def linea(self, pts, col=TINTA, cerrada=False, grosor=0.35, temblor=0.35, claro=TINTA_CLARA, suave=True, n=8):
        """Trazo de pluma: tiembla un poco, engorda y adelgaza, y a ratos carga menos tinta."""
        pts = [self.C.a(x, y) for x, y in pts]
        P = curva(pts, n, cerrada) if (suave and len(pts) > 2) else list(pts)
        if cerrada and not suave: P = P + [P[0]]
        if cerrada and suave: P = P + [P[0]]
        dens = []
        for a, b in zip(P, P[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, int(L / 0.3))
            dens += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
        dens.append(P[-1])
        f1, f2 = self.rnd.uniform(0.15, 0.3), self.rnd.uniform(0.05, 0.12); ph1, ph2 = self.rnd.uniform(0, 6, 2)
        s = 0.0; prev = dens[0]; hechos = set()
        for i, (x, y) in enumerate(dens):
            s += math.hypot(x - prev[0], y - prev[1]); prev = (x, y)
            j = dens[min(i + 1, len(dens) - 1)]; q = dens[max(i - 1, 0)]
            dx, dy = j[0] - q[0], j[1] - q[1]; L = math.hypot(dx, dy) + 1e-9; nx, ny = -dy / L, dx / L
            off = temblor * (math.sin(s * f1 + ph1) * 0.7 + math.sin(s * f2 * 3.1 + ph2) * 0.5)
            px, py = int(math.floor(x + nx * off)), int(math.floor(y + ny * off))
            g = grosor * (0.55 + 0.45 * math.sin(s * f2 + ph2))
            for (u, v) in [(px, py)] + ([(px + (1 if abs(ny) > abs(nx) else 0), py + (0 if abs(ny) > abs(nx) else 1))] if g > 0.3 else []):
                if (u, v) in hechos: continue
                hechos.add((u, v))
                self._pon(u, v, claro if (claro and self.n2[min(v, self.C.h - 1) % self.C.h, u % self.C.w] > 0.72) else col)

    def lavado(self, m, pig, fuerza=0.5, borde=0.28, irregular=True, sombra=None, niveles=(0.0, 0.22, 0.38, 0.54, 0.7, 0.86)):
        """Acuarela: tiñe el papel (multiplica) con un pigmento; borde irregular, el agua se acumula en el
        borde y el tono se reparte en pocos niveles con tramado, como un lavado pintado a mano."""
        C = self.R
        mf = ndimage.gaussian_filter(m.astype(float), 1.1)
        if irregular: mf = mf + (self.n1 - 0.5) * 0.55
        m2 = (mf > 0.5) & self.hoja
        if not m2.any(): return m2
        anillo = m2 & ~ndimage.binary_erosion(m2, iterations=1)
        anillo2 = m2 & ~ndimage.binary_erosion(m2, iterations=2) & ~anillo
        d = fuerza * (0.78 + 0.5 * (self.n1 - 0.5) + 0.25 * (self.n2 - 0.5))
        d = d + borde * anillo + borde * 0.4 * anillo2
        if sombra is not None: d = d + sombra
        d = np.clip(d + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.16, 0, 0.98)
        lv = np.array(niveles); idx = np.abs(d[..., None] - lv[None, None, :]).argmin(-1); d = lv[idx]
        p = np.array(rgb(pig), float) / 255.0
        base = C.rgb.astype(float)
        mezcla = base * (1 - d[..., None]) + base * p[None, None, :] * d[..., None]
        C.rgb[m2] = np.clip(mezcla[m2], 0, 255).astype(np.uint8)
        return m2

    def blanco(self, m, col=PAPEL[0], fuerza=0.75):
        """Gouache claro (nieve, niebla): aclara el papel hacia un color, con borde irregular."""
        C = self.R
        mf = ndimage.gaussian_filter(m.astype(float), 1.0) + (self.n1 - 0.5) * 0.4
        m2 = (mf > 0.5) & self.hoja
        d = np.clip(fuerza * (0.85 + 0.3 * (self.n2 - 0.5)) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.2, 0, 1)
        d = np.round(d * 3) / 3
        c = np.array(rgb(col), float)
        C.rgb[m2] = np.clip(C.rgb[m2] * (1 - d[m2, None]) + c * d[m2, None], 0, 255).astype(np.uint8)
        return m2

    def tramado(self, m, col=TINTA_CLARA, paso=3, dir=1, hueco=0.0):
        """Rayado a pluma en diagonal para las sombras; se corta a trozos para que no sea mecánico."""
        C = self.R; xi, yi = C.xx.astype(int), C.yy.astype(int)
        r = ((xi + dir * yi) % paso == 0) & m & self.hoja & (self.n2 > hueco)
        C.rgb[r] = rgb(col)

    def punto(self, x, y, col=TINTA):
        x, y = self.C.a(x, y); self._pon(int(x), int(y), col)


# ---------------------------------------------------------------- el pergamino
def pergamino(C):
    """Hoja de pergamino gastada que cuelga de un rollo arriba, con la esquina de abajo a la derecha doblada."""
    rnd = np.random.RandomState(11)
    x0, x1, y0, y1 = 14, 274, 14, 390
    pts = []
    for k in range(23): pts.append((x0 + (x1 - x0) * k / 22, y0 + rnd.uniform(-0.6, 0.6)))
    for k in range(1, 32): pts.append((x1 + rnd.uniform(-1.6, 1.2) + (1.2 if k % 7 == 3 else 0), y0 + (y1 - y0) * k / 31))
    for k in range(1, 23): pts.append((x1 - (x1 - x0) * k / 22, y1 + rnd.uniform(-1.4, 1.4) - (1.6 if k % 6 == 2 else 0)))
    for k in range(1, 31): pts.append((x0 + rnd.uniform(-1.2, 1.6) - (1.4 if k % 8 == 5 else 0), y1 - (y1 - y0) * k / 31))
    hoja = C.poly(pts)
    # una mordida en el borde izquierdo y un desgarrón pequeño abajo
    hoja &= ~C.elipse(x0 - 1, 232, 4, 6) & ~C.poly([(120, y1 + 3), (124, y1 - 5), (128, y1 + 3)])
    # la esquina doblada: se quita del papel y se pinta la solapa (el revés) encima
    doblez = 32
    hoja &= ~((C.xx - x1) + (C.yy - y1) > -doblez)
    yy, xx = C.yy, C.xx
    cx_ = ((C.xx - x0) - (x1 - x0) / 2) / ((x1 - x0) / 2); cy_ = ((C.yy - y0) - (y1 - y0) / 2) / ((y1 - y0) / 2)
    I = 0.88 - 0.32 * np.clip(np.maximum(np.abs(cx_), np.abs(cy_)) - 0.72, 0, 1) * 3.4 - 0.05 * (yy - y0) / (y1 - y0)
    man = ruido(C.h, C.w, 7.0, 3); man2 = ruido(C.h, C.w, 2.2, 4)
    I = I - 0.26 * np.clip(man - 0.6, 0, 1) * 2.8 - 0.06 * (man2 - 0.5)
    C.pieza(hoja, C.color(np.clip(I, 0, 1), PAPEL, 0.32))
    borde = hoja & ~ndimage.binary_erosion(hoja, iterations=2)
    C.tinte(borde, "#8a6c42", 0.45)
    C.tinte(hoja & ~ndimage.binary_erosion(hoja, iterations=1), "#64492a", 0.35)
    # pliegues viejos del papel doblado en cuatro: una raya clara y una oscura que se cortan
    for (a, b, cl, os) in (((x0 + 3, 202), (x1 - 3, 204), (0, -1), (0, 1)), ((144, y0 + 16), (146, y1 - 6), (-1, 0), (1, 0))):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
        for k in range(n):
            if man2[int(a[1] + (b[1] - a[1]) * k / n), int(a[0] + (b[0] - a[0]) * k / n)] < 0.25: continue
            x = int(a[0] + (b[0] - a[0]) * k / n); y = int(a[1] + (b[1] - a[1]) * k / n)
            if hoja[y, x]: C.tinte((C.xx.astype(int) == x) & (C.yy.astype(int) == y), PAPEL[5], 0.35)
            u, v = x + os[0], y + os[1]
            if hoja[v, u]: C.tinte((C.xx.astype(int) == u) & (C.yy.astype(int) == v), PAPEL[0], 0.5)
    # la solapa doblada: el revés del papel, más pálido y algo más frío, con la arista de la dobladura
    fx, fy = x1 - doblez, y1                                   # extremos del pliegue (en la diagonal)
    gx, gy = x1, y1 - doblez
    solapa = C.poly([(fx + 1, fy + 1), (gx + 1, gy + 1), (gx - 20, gy + 8), (fx - 8, fy - 20)])
    solapa = C.poly(curva([(fx + 1, fy + 0.5), (gx + 0.5, gy + 1), (gx - 12, gy + 4), (gx - 22, gy + 10), (fx - 10, fy - 22), (fx - 4, fy - 12)], 6))
    t = ((C.xx - fx) + (C.yy - fy)) / -24
    Is = np.clip(0.95 - 0.35 * np.clip(t, 0, 1) - 0.25 * (1 - np.clip(t * 3, 0, 1)), 0, 1)
    REVES = tonos(["#f6ecd2", "#e6d6b0", "#cdb88c", "#a88e62", "#7a6040"], 9)
    C.pieza(solapa, C.color(Is, REVES, 0.3), REVES[-1])
    # sombra de la solapa sobre la hoja
    sh = ndimage.shift(solapa.astype(float), (2.5, 2.5), order=0) > 0
    C.oscurece(sh & hoja & ~solapa, 0.78)
    return hoja, solapa


def rollo_arriba(C):
    """El rollo de arriba: el papel enrollado, de punta a punta, con las espirales a la vista y pomos de madera."""
    xa, xb, cy, r = 12, 276, 13, 8
    cuerpo = (C.xx >= xa) & (C.xx <= xb) & (np.abs(C.yy - cy) <= r)
    I = C.I_cil_h(cy, r, spec=0.12)
    C.pieza(cuerpo, C.color(I * 0.95, PAPEL, 0.45), PAPEL[-3])
    for dy in (-3, 4): C.trazo([(xa + 3, cy + dy), (xb - 3, cy + dy + 0.5)], PAPEL[6], solo=cuerpo)
    for x, d in ((xa, -1), (xb, 1)):
        cara = C.elipse(x, cy, 2.6, r)
        I2 = 0.72 - 0.25 * (C.yy - cy) / r
        C.pieza(cara, C.color(np.clip(I2, 0, 1), PAPEL, 0.3), PAPEL[-3])
        ang = np.arctan2((C.yy - cy) / r, (C.xx - x) / 2.6); rr = np.hypot((C.xx - x) / 2.6, (C.yy - cy) / r)
        esp = cara & (np.abs(((rr * 3 - ang / (2 * math.pi)) % 1) - 0.5) < 0.16) & (rr > 0.15)
        C.rgb[esp] = rgb(PAPEL[7])
        # cuello y pomo de madera torneada
        cu = (np.abs(C.yy - cy) <= 2.2) & (C.xx >= min(x, x + d * 5)) & (C.xx <= max(x, x + d * 5))
        C.pieza(cu, C.color(C.I_cil_h(cy, 2.2, spec=0.2), MADERA), MADERA[-2])
        bx = x + d * 7.5
        bola = C.elipse(bx, cy, 3.6, 4.4)
        C.pieza(bola, C.color(C.I_esfera(bx - 0.6, cy - 0.8, 3.6, 4.4, spec=0.35, brillo=18), MADERA), MADERA[-2])
        an = (np.abs(C.xx - (x + d * 2.4)) <= 0.9) & (np.abs(C.yy - cy) <= 3.4)
        C.pieza(an, C.color(C.I_cil_h(cy, 3.4, spec=0.3), MADERA), MADERA[-2])
    return cuerpo


# ---------------------------------------------------------------- los dibujitos de cada parada
def d_plaza(P, cx, cy):
    """La plaza del pueblo: el campanario entre dos casitas de tejado rojo y un arbolito."""
    C = P.C
    # campanario
    torre = C.poly([(cx - 5, cy + 6), (cx - 5, cy - 22), (cx + 5, cy - 22), (cx + 5, cy + 6)])
    tej_t = C.poly([(cx - 7, cy - 21), (cx, cy - 33), (cx + 7, cy - 21)])
    casaA = C.poly([(cx - 24, cy + 8), (cx - 24, cy - 6), (cx - 7, cy - 6), (cx - 7, cy + 8)])
    tejA = C.poly([(cx - 27, cy - 5), (cx - 21, cy - 14), (cx - 10, cy - 14), (cx - 4, cy - 5)])
    casaB = C.poly([(cx + 6, cy + 8), (cx + 6, cy - 2), (cx + 22, cy - 2), (cx + 22, cy + 8)])
    tejB = C.poly([(cx + 3, cy - 1), (cx + 14, cy - 11), (cx + 25, cy - 1)])
    copa = C.elipse(cx + 30, cy - 3, 6, 6)
    P.lavado(torre | casaA | casaB, "#e8d8b8", 0.35)
    P.lavado(torre & (C.xx > cx + 1), "#a89070", 0.35, 0.1, irregular=False)
    P.lavado(tejA | tejB | tej_t, "#c8503a", 0.62)
    P.lavado(copa, "#6aa048", 0.6)
    P.tramado(copa & (C.xx > cx + 30) & (C.yy > cy - 4), paso=3)
    P.lavado(C.elipse(cx, cy + 10, 34, 3.4), "#b0a080", 0.45)              # el empedrado
    for pts in ([(cx - 5, cy + 7), (cx - 5, cy - 22), (cx + 5, cy - 22), (cx + 5, cy + 7)],
                [(cx - 7, cy - 21), (cx, cy - 33), (cx + 7, cy - 21), (cx - 7, cy - 21)],
                [(cx - 24, cy + 8), (cx - 24, cy - 6)], [(cx - 7, cy - 6), (cx - 7, cy + 8)],
                [(cx - 27, cy - 5), (cx - 21, cy - 14), (cx - 10, cy - 14), (cx - 4, cy - 5), (cx - 27, cy - 5)],
                [(cx + 6, cy - 2), (cx + 6, cy + 8)], [(cx + 22, cy - 2), (cx + 22, cy + 8)],
                [(cx + 3, cy - 1), (cx + 14, cy - 11), (cx + 25, cy - 1), (cx + 3, cy - 1)]):
        P.linea(pts, suave=False, grosor=0.25)
    P.linea([(cx - 2.5, cy - 12), (cx - 2.5, cy - 16), (cx, cy - 18), (cx + 2.5, cy - 16), (cx + 2.5, cy - 12)], suave=False, grosor=0)   # la ventana de la campana
    P.punto(cx, cy - 13)
    for (x0, y0) in ((cx - 21, cy - 2), (cx - 13, cy - 2), (cx + 9, cy + 1), (cx + 17, cy + 1)):   # ventanas
        P.linea([(x0, y0), (x0 + 3, y0), (x0 + 3, y0 + 3), (x0, y0 + 3), (x0, y0)], suave=False, grosor=0, temblor=0.1)
    P.linea([(cx - 2, cy + 7), (cx - 2, cy + 1), (cx, cy - 1), (cx + 2, cy + 1), (cx + 2, cy + 7)], suave=False, grosor=0)   # puerta
    P.linea([(cx + 25, cy - 3), (cx + 25, cy - 8), (cx + 30, cy - 10), (cx + 35, cy - 7), (cx + 36, cy - 2), (cx + 33, cy + 2), (cx + 27, cy + 2)], cerrada=True, grosor=0.2)
    P.linea([(cx + 30, cy + 2), (cx + 30, cy + 8)], suave=False, grosor=0.5)
    P.linea([(cx - 32, cy + 9), (cx - 10, cy + 8.5), (cx + 12, cy + 9.2), (cx + 38, cy + 8.6)], grosor=0.15, temblor=0.5)   # el suelo
    for x in range(int(cx - 28), int(cx + 36), 7): P.linea([(x, cy + 11), (x + 2, cy + 11)], col=TINTA_CLARA, suave=False, grosor=0, temblor=0)


def d_pradera(P, cx, cy):
    """La pradera: dos lomas suaves, un árbol solo y unas flores."""
    C = P.C
    loma1 = C.poly(curva([(cx - 34, cy + 10), (cx - 26, cy - 2), (cx - 10, cy - 8), (cx + 4, cy - 2), (cx + 12, cy + 10)], 8, cerrada=False) + [(cx + 12, cy + 12), (cx - 34, cy + 12)])
    loma2 = C.poly(curva([(cx - 8, cy + 10), (cx + 4, cy - 4), (cx + 20, cy - 12), (cx + 32, cy - 4), (cx + 36, cy + 10)], 8, cerrada=False) + [(cx + 36, cy + 12), (cx - 8, cy + 12)])
    P.lavado(loma1, "#9ac860", 0.5)
    P.lavado(loma2 & ~loma1, "#7ab050", 0.55)
    P.tramado(loma2 & ~loma1 & (C.xx > cx + 22), paso=4)
    copa = C.elipse(cx + 20, cy - 24, 8, 7) | C.elipse(cx + 14, cy - 20, 5, 4.6) | C.elipse(cx + 26, cy - 20, 5, 4.6)
    P.lavado(copa, "#4e9040", 0.66)
    P.tramado(copa & (C.xx > cx + 21) & (C.yy > cy - 24), paso=3)
    P.linea([(cx - 34, cy + 10), (cx - 26, cy - 2), (cx - 10, cy - 8), (cx + 4, cy - 2), (cx + 10, cy + 6)], grosor=0.3)
    P.linea([(cx - 2, cy + 3), (cx + 4, cy - 4), (cx + 20, cy - 12), (cx + 32, cy - 4), (cx + 37, cy + 10)], grosor=0.3)
    P.linea([(cx + 12, cy - 19), (cx + 10, cy - 24), (cx + 14, cy - 28), (cx + 20, cy - 31), (cx + 27, cy - 28), (cx + 31, cy - 22), (cx + 29, cy - 17), (cx + 24, cy - 16), (cx + 16, cy - 16)], cerrada=True, grosor=0.2)
    P.linea([(cx + 20, cy - 16), (cx + 19.5, cy - 11)], suave=False, grosor=0.6)
    P.linea([(cx + 17, cy - 10.5), (cx + 23, cy - 11)], suave=False, grosor=0, temblor=0.2)
    for (x, y, c) in ((cx - 22, cy + 3, "#d84a3a"), (cx - 14, cy + 6, "#f0c040"), (cx - 6, cy + 1, "#d84a3a"), (cx + 8, cy + 6, "#f0c040"), (cx + 24, cy + 4, "#d84a3a"), (cx - 28, cy + 8, "#f0c040")):
        P.punto(x, y - 1, c); P.punto(x - 1, y, c); P.punto(x + 1, y, c); P.punto(x, y, "#fff0b0"); P.punto(x, y + 1, "#3e6a30")
    for (x, y) in ((cx - 18, cy - 2), (cx - 30, cy + 5), (cx + 2, cy + 8), (cx + 30, cy + 2)):     # matas de hierba
        P.linea([(x - 1, y + 1), (x, y - 1)], suave=False, grosor=0, temblor=0); P.linea([(x + 1, y + 1), (x + 2, y - 1)], suave=False, grosor=0, temblor=0)


def d_bosque(P, cx, cy):
    """El bosque viejo: árboles de copa gorda y nudosa que se apiñan, y dos abetos al fondo."""
    C = P.C
    arboles = [(-16, -8, 9), (16, -10, 8), (0, -14, 11), (-26, 2, 7), (26, 0, 7), (-8, 2, 8), (10, 2, 8)]
    abetos = [(-34, -6, 6, 18), (34, -8, 6, 18)]
    for (dx, dy, r, h) in abetos:
        x, y = cx + dx, cy + dy
        m = C.poly([(x - r, y + 6), (x, y - h + 6), (x + r, y + 6)])
        P.lavado(m, "#2e6a4a", 0.6)
        P.tramado(m & (C.xx > x), paso=3)
        P.linea([(x - r, y + 6), (x - r * 0.4, y - 2), (x - r * 0.7, y - 1), (x, y - h + 6), (x + r * 0.7, y - 1), (x + r * 0.4, y - 2), (x + r, y + 6), (x - r, y + 6)], suave=False, grosor=0.2)
        P.linea([(x, y + 6), (x, y + 9)], suave=False, grosor=0.5)
    for (dx, dy, r) in sorted(arboles, key=lambda a: a[1]):
        x, y = cx + dx, cy + dy
        rnd = np.random.RandomState(int(abs(dx * 7 + dy * 3)) + 1)
        n = 9; pts = []
        for k in range(n):
            a = -math.pi / 2 + k * 2 * math.pi / n
            rr = r * (1.0 if k % 2 == 0 else 0.82) + rnd.uniform(-0.6, 0.6)
            pts.append((x + rr * math.cos(a), y + rr * 0.86 * math.sin(a)))
        m = C.poly(curva(pts, 6))
        P.lavado(m, "#4a8a3a" if r > 8 else "#5a9a44", 0.62, sombra=0.18 * (C.xx > x + 1) * (C.yy > y - 1))
        P.tramado(m & ((C.xx - x) + (C.yy - y) > r * 0.4), paso=3)
        P.linea(pts, cerrada=True, grosor=0.25, temblor=0.25, n=6)
        tr = C.poly([(x - 1.6, y + r * 0.7), (x - 2.4, y + r * 0.86 + 6), (x + 2.4, y + r * 0.86 + 6), (x + 1.6, y + r * 0.7)])
        P.lavado(tr, "#7a5030", 0.6)
        P.linea([(x - 1.6, y + r * 0.75), (x - 2, y + r * 0.86 + 3), (x - 3.4, y + r * 0.86 + 6)], grosor=0, temblor=0.15)
        P.linea([(x + 1.6, y + r * 0.75), (x + 2, y + r * 0.86 + 3), (x + 3.4, y + r * 0.86 + 6)], grosor=0, temblor=0.15)
    P.linea([(cx - 40, cy + 15), (cx - 10, cy + 14), (cx + 20, cy + 15.5), (cx + 40, cy + 14)], grosor=0.1, temblor=0.6)


def d_helado(P, cx, cy):
    """El paso helado: dos picos con nieve en la cumbre, el lado de sombra azul y rayado, y unos copos."""
    C = P.C
    picos = [(cx - 12, cy - 30, 22, cy + 10), (cx + 16, cy - 22, 20, cy + 10)]
    for k, (px_, py_, a, base) in enumerate(picos):
        izq = [(px_ - a, base), (px_ - a * 0.55, base - 14), (px_ - a * 0.3, py_ + 12), (px_ - 2, py_ + 2), (px_, py_)]
        der = [(px_, py_), (px_ + 3, py_ + 5), (px_ + a * 0.35, py_ + 14), (px_ + a * 0.6, base - 10), (px_ + a, base)]
        m = C.poly(izq + der[1:])
        luz = m & (C.xx < px_ + (C.yy - py_) * 0.15)
        P.lavado(m, "#a8c8e8", 0.42)
        P.lavado(m & ~luz, "#6a8ac0", 0.5)
        P.tramado(m & ~luz, col="#4a5a8a", paso=3)
        nieve = m & (C.yy < py_ + 12 + 2.5 * np.sin(C.xx * 0.9))
        P.blanco(nieve, "#fbf8f0", 0.9)
        if k == 1: P.blanco(nieve & ~luz, "#dfe8f4", 0.6)
        P.linea(izq + der[1:], suave=False, grosor=0.3, temblor=0.3)
        P.linea([(px_ - a * 0.32, py_ + 12), (px_ - 4, py_ + 10), (px_ + 1, py_ + 13), (px_ + 6, py_ + 10), (px_ + a * 0.36, py_ + 14)], grosor=0, temblor=0.2, col=TINTA_CLARA)
    for (x, y) in ((cx - 34, cy - 20), (cx + 32, cy - 34), (cx + 4, cy - 38), (cx - 30, cy - 4), (cx + 38, cy - 12)):   # copos
        P.punto(x, y, "#5a7ab0"); P.punto(x - 1, y, "#9ab4dc"); P.punto(x + 1, y, "#9ab4dc"); P.punto(x, y - 1, "#9ab4dc"); P.punto(x, y + 1, "#9ab4dc")
    P.linea([(cx - 38, cy + 11), (cx, cy + 10), (cx + 38, cy + 11)], grosor=0.1, temblor=0.5)


def d_ruinas(P, cx, cy):
    """Las ruinas: un arco roto, dos columnas partidas y un sillar caído, bajo una luna roja enorme."""
    C = P.C
    # la luna, detrás de todo
    lx, ly = cx + 12, cy - 31
    luna = C.elipse(lx, ly, 12, 12)
    P.lavado(luna, "#e04030", 0.7, borde=0.22)
    P.lavado(C.elipse(lx + 3, ly + 2, 10, 10) & luna & ~C.elipse(lx - 3, ly - 3, 9, 9), "#7a1a22", 0.4, borde=0.1, irregular=False)
    pts = [(lx + 12 * math.cos(a), ly + 12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
    P.linea(pts, cerrada=True, grosor=0.2, temblor=0.2)
    for (x, y) in ((lx - 4, ly - 3), (lx + 3, ly + 4), (lx + 5, ly - 5)): P.punto(x, y, "#9a2a2a"); P.punto(x + 1, y, "#9a2a2a")
    PIEDRA = "#a8a0b8"
    # el arco roto: dos pilares, y el arco solo llega hasta la mitad
    a1 = C.poly([(cx - 22, cy + 10), (cx - 22, cy - 12), (cx - 16, cy - 12), (cx - 16, cy + 10)])
    a2 = C.poly([(cx + 2, cy + 10), (cx + 2, cy - 12), (cx + 8, cy - 12), (cx + 8, cy + 10)])
    ang = np.degrees(np.arctan2(-(C.yy - (cy - 12)), C.xx - (cx - 7)))
    rr = np.hypot(C.xx - (cx - 7), C.yy - (cy - 12))
    mella = (rr > 11.5) & (ang > 40) & (ang < 58)                         # le falta un trozo de dovela
    arco = (rr <= 15) & (rr >= 9) & (C.yy <= cy - 11) & (ang >= -1) & (ang <= 181) & ~mella
    col1 = C.poly([(cx + 16, cy + 10), (cx + 16, cy - 10), (cx + 19, cy - 13), (cx + 22, cy - 9), (cx + 22, cy + 10)])
    col2 = C.poly([(cx - 34, cy + 10), (cx - 34, cy - 2), (cx - 31, cy - 4), (cx - 28, cy - 1), (cx - 28, cy + 10)])
    sillar = C.poly([(cx + 26, cy + 10), (cx + 27, cy + 3), (cx + 35, cy + 4), (cx + 36, cy + 10)])
    todo = a1 | a2 | arco | col1 | col2 | sillar
    P.lavado(todo, PIEDRA, 0.55)
    P.tramado(arco & (rr > 12.5), col="#5a4a6a", paso=3)
    P.tramado(todo & (((C.xx > cx - 19) & (C.xx < cx - 15)) | ((C.xx > cx + 5) & (C.xx < cx + 9)) | ((C.xx > cx + 19) & (C.xx < cx + 23)) | ((C.xx > cx - 31) & (C.xx < cx - 27))), col="#5a4a6a", paso=3)
    for pts in ([(cx - 22, cy + 10), (cx - 22, cy - 12)], [(cx - 16, cy + 10), (cx - 16, cy - 10)],
                [(cx + 2, cy + 10), (cx + 2, cy - 12)], [(cx + 8, cy + 10), (cx + 8, cy - 12)],
                [(cx + 16, cy + 10), (cx + 16, cy - 10), (cx + 19, cy - 13), (cx + 22, cy - 9), (cx + 22, cy + 10)],
                [(cx - 34, cy + 10), (cx - 34, cy - 2), (cx - 31, cy - 4), (cx - 28, cy - 1), (cx - 28, cy + 10)],
                [(cx + 26, cy + 10), (cx + 27, cy + 3), (cx + 35, cy + 4), (cx + 36, cy + 10)]):
        P.linea(pts, suave=False, grosor=0.3, temblor=0.25)
    ext = [(cx - 7 + 15 * math.cos(math.radians(a)), cy - 12 - 15 * math.sin(math.radians(a))) for a in range(180, 57, -6)]
    ext2 = [(cx - 7 + 15 * math.cos(math.radians(a)), cy - 12 - 15 * math.sin(math.radians(a))) for a in range(40, -1, -6)] + [(cx + 8, cy - 12)]
    inn = [(cx - 7 + 9 * math.cos(math.radians(a)), cy - 12 - 9 * math.sin(math.radians(a))) for a in range(180, -1, -10)]
    P.linea(ext, grosor=0.3); P.linea(ext2, grosor=0.3); P.linea(inn, grosor=0.2)
    P.linea([ext[-1], (cx - 7 + 11.5 * math.cos(math.radians(57)), cy - 12 - 11.5 * math.sin(math.radians(57))), (cx - 7 + 11.5 * math.cos(math.radians(41)), cy - 12 - 11.5 * math.sin(math.radians(41))), ext2[0]], suave=False, grosor=0)
    for a in (158, 134, 110, 86, 64, 30):                                         # juntas de las dovelas
        r0, r1 = 9.4, 14.6
        P.linea([(cx - 7 + r0 * math.cos(math.radians(a)), cy - 12 - r0 * math.sin(math.radians(a))), (cx - 7 + r1 * math.cos(math.radians(a)), cy - 12 - r1 * math.sin(math.radians(a)))], col=TINTA_CLARA, suave=False, grosor=0, temblor=0)
    for (x0, x1, y) in ((cx - 22, cx - 16, cy - 4), (cx - 22, cx - 16, cy + 3), (cx + 2, cx + 8, cy + 2), (cx - 34, cx - 28, cy + 4)):   # juntas de los sillares
        P.linea([(x0 + 1, y), (x1 - 1, y + 0.4)], col=TINTA_CLARA, suave=False, grosor=0, temblor=0.2)
    P.linea([(cx + 19, cy - 6), (cx + 19, cy + 8)], col=TINTA_CLARA, suave=False, grosor=0, temblor=0.2)   # estría
    for (x, y) in ((cx - 40, cy - 30), (cx - 30, cy - 36), (cx + 28, cy - 30)):                         # murciélagos
        P.linea([(x - 3, y - 1), (x - 1.5, y), (x, y + 1), (x + 1.5, y), (x + 3, y - 1)], suave=False, grosor=0, temblor=0)
    P.linea([(cx - 40, cy + 11), (cx, cy + 10.4), (cx + 40, cy + 11)], grosor=0.1, temblor=0.5)


def bocanada(P, cx, cy, rx, ry, semilla):
    """Nube de niebla: bocanadas redondas que se solapan (más gordas en el centro) y se deshacen por abajo;
    nunca hilos ni volutas que cuelgan."""
    C = P.C; rnd = np.random.RandomState(semilla)
    n = max(4, int(rx / 6))
    bolas = []
    for k in range(n):
        u = -1 + 2 * (k + 0.5) / n
        r = ry * (0.75 + 0.55 * (1 - u * u)) + rnd.uniform(-0.8, 0.8)
        bolas.append((cx + u * (rx - r * 0.6), cy - r * 0.35 + rnd.uniform(-1, 1), r))
    m = np.zeros((C.h, C.w), bool)
    for (x, y, r) in bolas: m |= C.elipse(x, y, r, r * 0.92)
    m &= C.yy < cy + ry * 0.55 + 1.2 * np.sin(C.xx * 0.5 + semilla)
    P.blanco(m, "#fcf8ee", 0.84)
    P.lavado(m & (C.yy > cy + ry * 0.05), "#b8b0cc", 0.3, borde=0.0, irregular=False)
    # contorno solo por arriba, de bocanada en bocanada; abajo la nube se deshace
    for (x, y, r) in bolas:
        arco = [(x + r * math.cos(a), y + r * 0.92 * math.sin(a)) for a in np.linspace(math.pi * 0.95, math.pi * 2.05, 12)]
        fuera = [p for p in arco if not any(((p[0] - X) / R2) ** 2 + ((p[1] - Y) / (R2 * 0.92)) ** 2 < 0.9 for (X, Y, R2) in bolas if (X, Y) != (x, y))
                 and p[1] < cy + ry * 0.4]
        if len(fuera) >= 3: P.linea(fuera, col="#8a7a70", claro="#b0a08c", grosor=0, temblor=0.12)
    return m


def d_lejos1(P, cx, cy):
    """Un lugar lejano sin decidir: una silueta de torres muy vaga, casi borrada, y la niebla delante."""
    C = P.C
    m = C.poly([(cx - 22, cy + 8), (cx - 22, cy - 8), (cx - 18, cy - 14), (cx - 14, cy - 8), (cx - 14, cy - 2), (cx - 4, cy - 2), (cx - 4, cy - 20),
                (cx + 1, cy - 28), (cx + 6, cy - 20), (cx + 6, cy - 4), (cx + 16, cy - 4), (cx + 16, cy - 12), (cx + 20, cy - 16), (cx + 24, cy - 12), (cx + 24, cy + 8)])
    P.lavado(m, "#8a86a4", 0.3, borde=0.12)
    P.linea([(cx - 22, cy - 8), (cx - 18, cy - 14), (cx - 14, cy - 8)], col="#9a8a78", claro=None, suave=False, grosor=0)
    P.linea([(cx - 4, cy - 20), (cx + 1, cy - 28), (cx + 6, cy - 20)], col="#9a8a78", claro=None, suave=False, grosor=0)
    P.linea([(cx + 16, cy - 12), (cx + 20, cy - 16), (cx + 24, cy - 12)], col="#9a8a78", claro=None, suave=False, grosor=0)
    bocanada(P, cx - 4, cy + 4, 36, 8, 21)
    bocanada(P, cx + 20, cy - 12, 18, 6, 22)


def d_lejos2(P, cx, cy):
    """El otro lugar lejano: una montaña con algo en la cima que apenas se adivina, tapada por nubes."""
    C = P.C
    m = C.poly(curva([(cx - 40, cy + 12), (cx - 20, cy - 6), (cx - 6, cy - 20), (cx + 4, cy - 22), (cx + 18, cy - 8), (cx + 40, cy + 12)], 8, cerrada=False))
    P.lavado(m, "#9a90a8", 0.28, borde=0.1)
    P.linea([(cx - 20, cy - 6), (cx - 6, cy - 20), (cx + 4, cy - 22), (cx + 18, cy - 8)], col="#9a8a78", claro=None, grosor=0)
    P.linea([(cx - 2, cy - 22), (cx - 1, cy - 30), (cx + 1, cy - 31), (cx + 2, cy - 22)], col="#9a8a78", claro=None, suave=False, grosor=0)
    P.lavado(C.elipse(cx, cy - 32, 4, 3), "#c8a0e0", 0.22, borde=0.1)
    bocanada(P, cx - 12, cy - 2, 32, 8, 31)
    bocanada(P, cx + 20, cy + 8, 22, 6, 32)


def rio(P):
    """Un arroyo que baja de la derecha y cruza el camino entre la pradera y el bosque, con un puentecito de tablas."""
    C = P.C
    eje = curva([(278, 236), (250, 244), (222, 256), (196, 270), (168, 284), (140, 292), (104, 292), (70, 296), (36, 294), (8, 298)], 10, cerrada=False)
    ancho = lambda x: 1.8 + 1.8 * (278 - x) / 270
    m = np.zeros((C.h, C.w), bool)
    for (x, y) in eje: m |= (C.xx - x) ** 2 + (C.yy - y) ** 2 <= ancho(x) ** 2
    P.lavado(m, "#78b4e0", 0.52, borde=0.16, niveles=(0.0, 0.3, 0.45, 0.6))
    # las orillas, a trozos y con la pluma ligera; y brillos del agua
    for d in (-1, 1):
        orilla = [(x, y + d * (ancho(x) + 0.6)) for (x, y) in eje[::3]]
        trozo = []
        for i, q in enumerate(orilla):
            if (i // 4 + (d > 0)) % 3 == 2 or 158 < q[0] < 180: 
                if len(trozo) > 1: P.linea(trozo, grosor=0, temblor=0.2, col=TINTA_CLARA, claro="#8a6a48")
                trozo = []
            else: trozo.append(q)
        if len(trozo) > 1: P.linea(trozo, grosor=0, temblor=0.2, col=TINTA_CLARA, claro="#8a6a48")
    for (x, y) in ((244, 246), (212, 261), (128, 292), (84, 294), (40, 294)):
        P.linea([(x - 2, y), (x, y - 0.6), (x + 2, y)], col="#f4f8f0", claro=None, suave=False, grosor=0, temblor=0)
    # el puente de tablas donde lo cruza el camino
    pu = C.R.poly([(158, 280), (176, 277), (178, 291), (160, 294)])
    P.lavado(pu, "#b08050", 0.62, irregular=False)
    P.tramado(pu & (C.yy > 289), col="#7a5030", paso=2)
    P.linea([(158, 280), (176, 277)], suave=False, grosor=0.4); P.linea([(160, 294), (178, 291)], suave=False, grosor=0.4)
    for t in (0.25, 0.5, 0.75): P.linea([(158 + 2 * t, 280 + 14 * t), (176 + 2 * t, 277 + 14 * t)], col=TINTA_CLARA, suave=False, grosor=0, temblor=0)


def matas(P):
    """Unos pocos garabatos sueltos a lo largo del camino: matas de hierba y arbolitos."""
    C = P.C
    for (x, y) in ((148, 338), (206, 338), (92, 228), (198, 242), (96, 186), (146, 196), (198, 140), (92, 106)):
        for (dx, h) in ((-2.2, 2.5), (0, 3.6), (2.2, 2.6)):
            P.linea([(x + dx * 0.4, y + 1), (x + dx, y + 1 - h)], suave=False, grosor=0, temblor=0, col=TINTA_CLARA, claro=None)
        P.punto(x, y + 1, TINTA)
    for (x, y) in ((206, 372), (196, 160)):
        m = C.R.elipse(x, y - 5, 3.6, 3.4) | C.R.elipse(x - 2.4, y - 3.4, 2.6, 2.4) | C.R.elipse(x + 2.4, y - 3.4, 2.6, 2.4)
        P.lavado(m, "#6aa048", 0.6, irregular=False)
        P.tramado(m & (C.xx > x + 1) & (C.yy > y - 5), paso=2)
        P.linea([(x - 4.6, y - 3), (x - 4, y - 6), (x - 1.4, y - 8.4), (x + 2, y - 8.2), (x + 4, y - 6), (x + 5, y - 3), (x + 2.5, y - 1.2), (x - 2.5, y - 1.2)], cerrada=True, grosor=0, temblor=0.1)
        P.linea([(x, y - 1.4), (x, y + 2)], suave=False, grosor=0, temblor=0)
        P.linea([(x - 3, y + 2.2), (x + 3, y + 2)], suave=False, grosor=0, temblor=0, col=TINTA_CLARA, claro=None)


def rosa_vientos(P, cx, cy):
    """Una rosa de los vientos pequeña, a pluma, con la N."""
    C = P.C
    for k, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
        L = 13 if k % 2 == 0 else 10
        px_, py_ = -dy, dx
        pts = [(cx + dx * L, cy + dy * L), (cx + px_ * 3, cy + py_ * 3), (cx, cy), (cx - px_ * 3, cy - py_ * 3)]
        m = C.poly(pts)
        mitad = C.poly([(cx + dx * L, cy + dy * L), (cx + px_ * 3, cy + py_ * 3), (cx, cy)])
        P.lavado(mitad, "#c8503a" if k == 0 else "#c8a060", 0.55, irregular=False, borde=0.1)
        P.linea(pts + [pts[0]], suave=False, grosor=0, temblor=0.1)
    for a in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        if int(a * 10) % 3: P.punto(cx + 7 * math.cos(a), cy + 7 * math.sin(a), TINTA_CLARA)
    nx, ny = cx - 2, cy - 22                                                                  # la N
    P.linea([(nx, ny + 4), (nx, ny), (nx + 3, ny + 4), (nx + 3, ny)], suave=False, grosor=0, temblor=0)


# ---------------------------------------------------------------- el camino
def tramos():
    """Polilínea de cada tramo (k = 1..6, de la parada k-1 a la k): una curva suave que pasa por sus puntos de paso."""
    ctrl, idx = [], []
    for k in range(6):
        idx.append(len(ctrl)); ctrl.append(PARADAS[k]["xy"]); ctrl += MEDIOS[k]
    idx.append(len(ctrl)); ctrl.append(PARADAS[6]["xy"])
    n = 14; P = curva(ctrl, n, cerrada=False)
    return [P[idx[k] * n:idx[k + 1] * n + 1] for k in range(6)]


def remuestrea(P, paso=1.0):
    """Puntos cada `paso` píxeles a lo largo de la polilínea."""
    out = [P[0]]; acc = 0.0
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L == 0: continue
        t = paso - acc
        while t <= L:
            out.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)); t += paso
        acc = L - (t - paso)
    if math.hypot(out[-1][0] - P[-1][0], out[-1][1] - P[-1][1]) > 0.3: out.append(P[-1])
    return out


def pinta_camino(img, poli, hoja, guion=5, hueco=3, salta=6):
    """Pinta un tramo en trazos de tinta roja (guiones de 2 px de grueso), dejando libre el círculo de cada parada."""
    pts = remuestrea(poli, 0.5); s = 0.0; prev = pts[0]; L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    out = np.zeros(img.shape[:2], bool)
    for i, (x, y) in enumerate(pts):
        s += math.hypot(x - prev[0], y - prev[1]); prev = (x, y)
        if s < salta or s > L - salta: continue
        if (s - salta) % (guion + hueco) > guion: continue
        u, v = int(math.floor(x)), int(math.floor(y))
        for (a, b) in ((u, v), (u + 1, v), (u, v + 1), (u + 1, v + 1)):
            if 0 <= a < img.shape[1] and 0 <= b < img.shape[0] and hoja[b, a]: out[b, a] = True
    # el lado de abajo a la derecha de cada guion, más oscuro: la tinta se acumula
    sombra = out & ~np.roll(np.roll(out, -1, 0), -1, 1)
    img[out, :3] = rgb(CAMINO[0]); img[sombra, :3] = rgb(CAMINO[1]); img[out, 3] = 255
    return out


def mapa():
    C = Comp(W, H)
    hoja, solapa = pergamino(C)
    rollo_arriba(C)
    P = Pluma(C, hoja & ~solapa)
    rio(P); matas(P)
    d_plaza(P.escala(62, 346, 1.3), 62, 346)
    d_pradera(P.escala(226, 300, 1.3), 226, 300)
    d_bosque(P.escala(66, 252, 1.2), 66, 252)
    d_helado(P.escala(222, 198, 1.3), 222, 198)
    d_ruinas(P.escala(64, 140, 1.22), 64, 140)
    d_lejos1(P.escala(224, 88, 1.15), 224, 88)
    d_lejos2(P.escala(70, 60, 1.15), 70, 60)
    rosa_vientos(P.escala(228, 364, 1.25), 228, 364)
    P.escala(0, 0, 1)
    # las paradas: un circulito de tinta con el papel dentro (los marcadores van encima)
    for p in PARADAS:
        x, y = p["xy"]
        anillo = (np.hypot(C.xx - x, C.yy - y) <= 4.6) & (np.hypot(C.xx - x, C.yy - y) > 3.2)
        dentro = np.hypot(C.xx - x, C.yy - y) <= 3.2
        C.tinte(dentro & hoja, PAPEL[0], 0.6)
        C.rgb[anillo & hoja] = rgb(TINTA)
        C.rgb[anillo & hoja & (C.xx > x + 1) & (C.yy > y + 1)] = rgb(TINTA_CLARA)
    base = C.final()
    return base, hoja & ~solapa


def marca_hecho():
    """Sello de lacre pequeño con una estrella: tramo terminado (18x18)."""
    C = Comp(18, 18); cx, cy = 9, 9
    pts = [(cx + (6.6 + (0.9 if k % 3 == 0 else 0) - (0.5 if k % 4 == 1 else 0)) * math.cos(k * math.pi / 6),
            cy + (6.6 + (0.9 if k % 3 == 0 else 0) - (0.5 if k % 4 == 1 else 0)) * math.sin(k * math.pi / 6)) for k in range(12)]
    m = C.poly(curva(pts, 6))
    C.pieza(m, C.color(C.I_esfera(cx, cy, 7.5, 7.5, spec=0.35, brillo=14) * 0.9 + 0.05, LACRE))
    hundido = C.elipse(cx, cy, 4.4, 4.4)
    C.pieza(hundido, C.color(np.clip(0.5 + 0.35 * ((C.xx - cx) + (C.yy - cy)) / 5, 0, 1), LACRE, 0.2), LACRE[-3])
    est = [(cx + (3.8 if k % 2 == 0 else 1.6) * math.sin(k * math.pi / 5), cy - (3.8 if k % 2 == 0 else 1.6) * math.cos(k * math.pi / 5)) for k in range(10)]
    e = C.poly(est)
    C.pieza(e, C.color(np.clip(0.95 - 0.35 * ((C.xx - cx) + (C.yy - cy)) / 4, 0, 1), LACRE, 0.1), LACRE[-1])
    C.px([(cx - 4, cy - 5), (cx - 5, cy - 4)], "#ffd0c0")
    return C


def marca_actual(brillo=False):
    """El sombrero del mago (gris, cinta oscura y hebilla de oro delante): aquí estás. 24x28.
    El fotograma b lleva la punta y la hebilla encendidas y dos destellos, para que parpadee."""
    C = Comp(24, 28); cx = 12
    ala = C.elipse(cx, 22, 10.6, 3.6)
    C.pieza(ala, C.color(C.I_esfera(cx - 2, 20, 12, 5, spec=0.15) * 0.95, GRIS), perfil=GRIS[9])
    cono = C.poly(curva([(cx - 6.6, 22), (cx - 5.4, 14), (cx - 3, 8), (cx + 0.5, 3.4), (cx + 4.6, 1.6), (cx + 6.4, 3.4), (cx + 3.6, 4.6), (cx + 2.4, 9), (cx + 5, 15), (cx + 6.6, 22)], 5))
    Ic = C.I_borde(cono, spec=0.1) * 0.55 + C.I_esfera(cx - 1, 14, 9, 11, spec=0.1) * 0.5
    C.pieza(cono, C.color(np.clip(Ic, 0, 1), GRIS), perfil=GRIS[9])
    C.trazo([(cx - 1, 11), (cx + 1, 15)], GRIS[7], solo=cono); C.trazo([(cx - 3, 9), (cx - 1, 5)], GRIS[0], solo=cono)
    cinta = cono & (C.yy >= 17.5) & (C.yy <= 20.5)
    NEG = tonos(["#6c6c7c", "#42424f", "#22222c", "#121218"], 6)
    yb = np.clip((C.yy - 19) / 2, -1, 1)
    C.pieza(cinta, C.color(C._I(np.zeros_like(yb) - 0.2, yb, np.sqrt(1 - yb * yb), spec=0.2), NEG), perfil="#121218")
    heb = (np.abs(C.xx - (cx - 0.5)) <= 2.0) & (C.yy >= 16.6) & (C.yy <= 21.4)
    HEB = ORO + ["#8a4214"]
    C.pieza(heb, C.color(np.clip(C.I_borde(heb, R=1.5, spec=0.6) * 0.6 + (0.45 if brillo else 0.3), 0, 1), HEB, 0), "#8a4214")
    C.pieza(heb & (np.abs(C.xx - (cx - 0.5)) <= 0.9) & (C.yy >= 18) & (C.yy <= 20), C.color(np.zeros_like(C.xx) + 0.3, NEG, 0))
    if brillo:
        C.px([(cx - 2, 17)], "#ffffff")
        for (x, y, r) in ((cx + 6, 2, 2), (cx - 9, 10, 1)):
            for k in range(-r, r + 1): C.px([(x + k, y), (x, y + k)], "#ffffff" if k == 0 else "#ffe08a")
    return C


def marca_bloqueado():
    """Candadito de hierro (14x18): tramo al que aún no se puede ir."""
    C = Comp(14, 18); cx = 7
    arco = C.elipse(cx, 7, 4.6, 5.2) & ~C.elipse(cx, 7, 2.6, 3.4) & (C.yy < 9)
    C.pieza(arco, C.color(C.I_borde(arco, R=1.2, spec=0.5) * 0.7 + 0.2, HIERRO, 0.2), HIERRO[-2])
    cuerpo = C.poly(curva([(cx - 5.4, 8.4), (cx + 5.4, 8.4), (cx + 5.8, 12), (cx + 5.4, 16), (cx - 5.4, 16), (cx - 5.8, 12)], 4))
    LAT = tonos(["#fff6c4", "#f0cc6a", "#c89234", "#8a5a1c", "#4e3010"], 7)
    C.pieza(cuerpo, C.color(np.clip(C.I_borde(cuerpo, R=3, spec=0.5) * 0.7 + 0.25 - 0.15 * (C.yy - 8) / 8, 0, 1), LAT, 0.2), LAT[-1])
    C.px([(cx, 11), (cx, 12), (cx, 13)], "#2e1a0c"); C.px([(cx - 1, 11), (cx + 1, 11)], "#4e3010")
    C.px([(cx - 3, 9.6), (cx - 4, 10.6)], "#fffbe0")
    return C


def guarda():
    UI.mkdir(parents=True, exist_ok=True)
    base, hoja = mapa()
    Image.fromarray(base, "RGBA").save(UI / "mapa_base.png")
    polis = tramos()
    cam = np.zeros_like(base)
    tr_json = []
    for k, poli in enumerate(polis, start=1):
        capa = np.zeros_like(base)
        pinta_camino(capa, poli, hoja)
        Image.fromarray(capa, "RGBA").save(UI / f"mapa_tramo{k}.png")
        cam[capa[..., 3] > 0] = capa[capa[..., 3] > 0]
        pts = remuestrea(poli, 2.0)
        L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
        tr_json.append({"tramo": k, "de": k - 1, "a": k, "png": f"mapa_tramo{k}.png", "largo": round(L, 1),
                        "puntos": [[round(x, 1), round(y, 1)] for x, y in pts]})
    Image.fromarray(cam, "RGBA").save(UI / "mapa_camino.png")
    full = Image.fromarray(base, "RGBA"); full.alpha_composite(Image.fromarray(cam, "RGBA")); full.save(UI / "mapa.png")
    marcas = {"mapa_hecho": marca_hecho().png(), "mapa_actual_a": marca_actual(False).png(), "mapa_actual_b": marca_actual(True).png(),
              "mapa_bloqueado": marca_bloqueado().png()}
    for k, im in marcas.items(): im.save(UI / f"{k}.png")
    datos = {
        "como": ("Todo en píxeles del PNG (a 2x, como los sprites hd). Pinta mapa_base.png; encima, para cada tramo ya "
                 "recorrido, su mapa_tramoK.png entero (mismo tamaño que el mapa, en 0,0). Para que el camino avance al "
                 "liberar un hada, revela el tramo nuevo poco a poco: recorta mapa_tramoK.png con círculos de radio 4 "
                 "centrados en los puntos de 'puntos' (cada 2 px, en orden) hasta la fracción f del tramo (f de 0 a 1 "
                 "en ~1,5 s). Luego pon en cada parada su marcador con el punto de anclaje en 'xy' de la parada: "
                 "hecho en las terminadas, actual (alternando _a y _b cada ~0,4 s) en la que toca y bloqueado en las "
                 "demás. Tramo k = de la parada k-1 a la k; al vencer al último villano del tramo k se libera su hada "
                 "y se revela el tramo k."),
        "tamano": [W, H],
        "png": {"mapa": "mapa.png", "base": "mapa_base.png", "camino": "mapa_camino.png"},
        "paradas": [{"id": p["id"], "nombre": p["nombre"], "villanos": p["villanos"], "xy": list(p["xy"])} for p in PARADAS],
        "tramos": tr_json,
        "marcadores": {
            "hecho": {"png": "mapa_hecho.png", "tamano": [18, 18], "ancla": [9, 9]},
            "actual": {"png": ["mapa_actual_a.png", "mapa_actual_b.png"], "tamano": [24, 28], "ancla": [12, 25], "cada_ms": 400},
            "bloqueado": {"png": "mapa_bloqueado.png", "tamano": [14, 18], "ancla": [7, 11]},
        },
        "camino": {"color": CAMINO[0], "sombra": CAMINO[1], "grueso": 2, "guion": 5, "hueco": 3},
    }
    (UI / "mapa.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    print(UI / "mapa.png", UI / "mapa.json")


if __name__ == "__main__":
    guarda()
