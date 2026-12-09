# Fondos de la escena de combate, uno por fase (tramo entre hadas). PNG de 320x288 (la escena lógica de 160x144 a 2x),
# con las dos plataformas ya pintadas en el material de cada lugar:
#   la del villano: centro (232,172), rx 72, ry 16   (en la escena lógica: (116,86), 36, 8)
#   la del mago:    centro (76,282),  rx 84, ry 20   (en la escena lógica: (38,141), 42, 10)
# Progresión: F1 pradera al atardecer → F2 bosque viejo al anochecer → F3 paso helado de noche → F4 ruinas encantadas
# a medianoche con luna roja. Más tarde, más frío y más mágico; siempre con valores apagados y poco contraste
# detrás de la plataforma del villano, para que el protagonismo sea del villano y de los efectos.
# Uso: herramientas/py src/arte/fondos.py [F1 F2 F3 F4]
import rutas
import sys, math
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER

W, H = 320, 288
HZ = 128                                                    # horizonte (y = 64 en la escena lógica)
YY, XX = np.mgrid[0:H, 0:W].astype(float)
BY = BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5
VILLANO = (232, 172, 72, 16)
MAGO = (76, 282, 84, 20)
SALIDA = rutas.SPRITES_HD / "fondos"


def ondas(x, sem, pares):
    """Ruido 1D suave: suma de senos de (amplitud, longitud de onda) con fases al azar."""
    r = np.random.RandomState(sem); out = 0
    for a, l in pares: out = out + a * np.sin(2 * math.pi * x / l + r.uniform(0, 6.28))
    return out


def ruido2(sem, s, w=W, h=H):
    """Ruido 2D suave en [0,1]."""
    r = np.random.RandomState(sem); n = ndimage.gaussian_filter(r.rand(h, w), s)
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


class Fondo:
    def __init__(self): self.img = np.zeros((H, W, 3), float)

    def pinta(self, m, ramp, t, dither=0.7):
        """Rampa de oscuro a claro; t en [0,1] (escalar o mapa) con tramado ordenado."""
        cols = np.array([rgb(c) for c in ramp], float); k = len(ramp)
        t = np.broadcast_to(np.asarray(t, float), (H, W))
        idx = np.clip(np.round(np.clip(t, 0, 1) * (k - 1) + BY * dither), 0, k - 1).astype(int)
        self.img[m] = cols[idx][m]

    def plano(self, m, c): self.img[m] = rgb(c)

    def mezcla(self, m, c, f):
        f = np.broadcast_to(np.asarray(f, float), (H, W))[m][:, None]
        self.img[m] = self.img[m] * (1 - f) + np.array(rgb(c), float) * f

    def oscurece(self, m, f): self.img[m] *= f

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H: self.img[y, x] = rgb(c)

    def png(self):
        a = np.clip(self.img, 0, 255).astype(np.uint8)
        return Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]), "RGBA")


# ---------- piezas comunes
def cielo(F, ramp, t_extra=0, potencia=1.2, hasta=HZ):
    t = np.clip(YY / hasta, 0, 1) ** potencia * 0.85 + t_extra
    F.pinta(YY < H, ramp, t, 0.9)                           # hasta abajo: el suelo se pinta encima


def estrellas(F, n, sem, colores, ymax=100, evita=None):
    r = np.random.RandomState(sem)
    for _ in range(n):
        x, y = r.randint(0, W), r.randint(0, ymax)
        if evita and evita(x, y): continue
        c = colores[r.randint(len(colores))]; F.px(x, y, c)
        if r.rand() < 0.12: F.px(x + 1, y, c); F.px(x, y + 1, c); F.px(x - 1, y, c); F.px(x, y - 1, c)


def luna(F, cx, cy, r, ramp, creciente=None, halo=None, sem=3):
    """Luna esférica con mares; creciente = desplazamiento de la sombra que la recorta."""
    if halo:
        d = np.hypot(XX - cx, YY - cy); F.mezcla((d < r * 3.2) & (d > r), halo[0], np.clip(1 - (d - r) / (r * 2.2), 0, 1) ** 2 * halo[1])
    m = (XX + .5 - cx) ** 2 + (YY + .5 - cy) ** 2 <= r * r
    if creciente:
        dx, dy = creciente; m &= (XX + .5 - cx - dx) ** 2 + (YY + .5 - cy - dy) ** 2 > r * r
    nx, ny = (XX + .5 - cx) / r, (YY + .5 - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    t = np.clip(0.35 - 0.45 * nx - 0.5 * ny + 0.45 * nz, 0, 1) - 0.25 * (ruido2(sem, 1.6) > 0.62)
    F.pinta(m, ramp, t, 0.5)
    return m


def silueta(F, base, pares, sem, ramp, t0, t1, luz=0.25, borde=2.5, picos=None):
    """Loma o cordillera: todo lo que queda por debajo de h(x). Las laderas que miran a la izquierda, con luz.
    picos: lista de (x, y) por donde pasa la cresta (si no, la cresta es base menos un ruido suave)."""
    xs = np.arange(W, dtype=float); h = base - ondas(xs, sem, pares)
    if picos: px_, py_ = zip(*picos); h = np.interp(xs, px_, py_) - ondas(xs, sem, pares)
    m = YY >= h[XX.astype(int)]
    pend = -np.gradient(h); lado = np.clip(pend * 1.5, -1, 1)[XX.astype(int)]
    prof = np.clip((YY - h[XX.astype(int)]) / 30, 0, 1)
    t = t0 + (t1 - t0) * prof + luz * lado * (YY - h[XX.astype(int)] < borde + 3 * (lado > 0))
    F.pinta(m, ramp, t)
    return m, h


def copa(F, cx, cy, r, ramp, sem, oscura=0.0, aplasta=1.0):
    """Copa de árbol redonda: masa con borde de hojas (ruido en el ángulo) y luz arriba a la izquierda."""
    ang = np.arctan2(YY + .5 - cy, XX + .5 - cx)
    rr = np.hypot(XX + .5 - cx, (YY + .5 - cy) / aplasta)
    m = rr <= r * (1 + 0.09 * ondas(ang * 20, sem, [(1, 6.0), (0.6, 2.4)]))
    nx, ny = (XX + .5 - cx) / r, (YY + .5 - cy) / (r * aplasta)
    t = np.clip(0.55 - 0.4 * nx - 0.45 * ny, 0, 1) * (0.75 + 0.5 * ruido2(sem, 1.3)) - oscura
    F.pinta(m, ramp, t, 0.8)
    return m


def tronco(F, x0, y0, y1, w0, w1, ramp, sem, t0=0.5):
    """Tronco de pie: cilindro algo torcido, con estrías de corteza."""
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    cx = x0 + ondas(YY, sem, [(1.0, 300), (0.35, 90)]); w = w0 + (w1 - w0) * t ** 2
    m = (np.abs(XX + .5 - cx) <= w) & (YY >= y0) & (YY <= y1)
    u = np.clip((XX + .5 - cx) / np.maximum(w, 1), -1, 1)
    estr = 0.12 * (np.sin(u * 7 + ondas(YY, sem + 1, [(1, 40)])) > 0.6)
    F.pinta(m, ramp, t0 - 0.35 * u - estr, 0.6)
    return m


def matas(F, zona, ramp, sem, dens, alto=(2, 5), y0=HZ, corros=None):
    """Briznas de hierba en V, más pequeñas y apretadas cuanto más lejos."""
    r = np.random.RandomState(sem); cols = [rgb(c) for c in ramp]
    n = int(dens)
    for _ in range(n):
        y = y0 + (H - y0) * r.rand() ** 0.7; x = r.uniform(0, W)
        if corros is not None and corros[int(min(H - 1, y)), int(x)] < 0.5: continue
        if not zona[int(min(H - 1, y)), int(x)]: continue
        esc = 0.4 + 0.6 * (y - y0) / (H - y0); h = int(round(r.uniform(*alto) * esc)) + 1
        luz = r.rand()
        for k in range(h):
            yy_ = int(y) - k
            for dx in (-(k // 2) - 1, 0, k // 2 + 1) if k > h // 2 else (0,):
                xx_ = int(x) + dx
                if 0 <= xx_ < W and 0 <= yy_ < H and zona[yy_, xx_]:
                    c = cols[min(len(cols) - 1, int(luz * len(cols)))] if dx <= 0 else cols[0]
                    F.img[yy_, xx_] = c


def plataforma(F, cx, cy, rx, ry, grosor, sem, irr=0.04):
    """Máscaras de una plataforma ovalada: tapa (borde irregular) y canto (grosor hacia abajo)."""
    ang = np.arctan2((YY + .5 - cy) / ry, (XX + .5 - cx) / rx)
    rr = np.hypot((XX + .5 - cx) / rx, (YY + .5 - cy) / ry)
    tapa = rr <= 1 + irr * ondas(ang * 10, sem, [(1, 4.1), (0.7, 1.7)])
    cuerpo = tapa.copy()
    for k in range(1, grosor + 1):
        cuerpo |= np.roll(tapa, k, axis=0) & (YY >= k)
    canto = cuerpo & ~tapa
    nx, ny = (XX + .5 - cx) / rx, (YY + .5 - cy) / ry
    return tapa, canto, nx, ny


def sombra_suelo(F, cx, cy, rx, ry, f=0.6):
    m = ((XX + .5 - cx - 6) / (rx + 6)) ** 2 + ((YY + .5 - cy - 5) / (ry + 4)) ** 2 <= 1
    F.oscurece(m, f); return m


def tinta(F, m):
    ext = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
    F.plano(ext, "#17121f")


def perfil_tapa(F, tapa, canto, c):
    """La tapa, donde tapa al canto, con su tono más oscuro (línea de labio)."""
    F.plano(tapa & np.roll(canto, -1, axis=0), c)


# ---------- F1: la pradera al atardecer (villanos 1-10)
def f1():
    F = Fondo()
    brillo = 0.22 * np.exp(-((XX - 60) / 110) ** 2 - ((YY - 130) / 46) ** 2)
    cielo(F, ["#1c1830", "#241e3a", "#2e2442", "#3a2b4a", "#48334e", "#583c52", "#694654", "#7a5056", "#8a5c58"], brillo, 1.5)
    estrellas(F, 26, 11, ["#5a5070", "#6e6488", "#4a4262"], 46, evita=lambda x, y: x > 150 and y > 30)
    luna(F, 44, 24, 8, ["#6e6880", "#8a849a", "#a6a0b4", "#c4bece"], creciente=(-4, -2), sem=4)
    # nubes alargadas, encendidas por debajo por el sol que se ha ido
    for (cx, cy, rx, ry, s) in [(70, 70, 46, 3.2, 1), (40, 88, 34, 2.6, 2), (130, 58, 30, 2.2, 3), (268, 80, 40, 2.4, 4), (210, 46, 22, 1.8, 5)]:
        m = ((XX + .5 - cx) / (rx * (1 + 0.12 * ondas(YY, s, [(1, 9)])))) ** 2 + ((YY + .5 - cy) / ry) ** 2 <= 1
        m &= ((XX + .5 - cx + 6) / rx) ** 2 + ((YY + .5 - cy + 2.5) / (ry + 1)) ** 2 > 0.55
        F.pinta(m, ["#3a2c4a", "#4c3652", "#5e4258", "#724e5a"], 0.45 + 0.45 * (YY - cy) / ry + (cx < 150) * 0.2, 0.6)
    # lomas lejanas, azuladas por la distancia
    m1, _ = silueta(F, 116, [(5, 140), (3, 63), (1.2, 21)], 7, ["#2a2440", "#30294a", "#372f50", "#3e3556", "#463b5c"], 0.55, 0.3, 0.3)
    # loma media con árboles redondos
    m2, h2 = silueta(F, 124, [(3.5, 110), (2, 41), (0.8, 13)], 9, ["#1e2626", "#232d2a", "#28342e", "#2e3b32", "#354336"], 0.6, 0.35, 0.35)
    for (x, r, s) in [(18, 9, 1), (31, 6, 2), (148, 7, 3), (160, 5, 4), (300, 10, 5), (285, 6, 6)]:
        tr = (np.abs(XX + .5 - x) < 1.3) & (YY > h2[int(x)] - r) & (YY < h2[int(x)] + 2); F.plano(tr, "#1c1a22")
        copa(F, x, h2[int(x)] - r - 3, r, ["#1a2224", "#202a28", "#26322c", "#2c3a30", "#344234", "#3c4a38"], s, aplasta=0.85)
    # la pradera
    suelo = YY >= 130
    xs = np.arange(W, dtype=float); borde = 130 + ondas(xs, 21, [(1.2, 50)])
    suelo = YY >= borde[XX.astype(int)]
    prof = np.clip((YY - 128) / 160, 0, 1)
    t = 0.72 - 0.62 * prof + 0.25 * (ruido2(22, 5) - 0.5) + 0.1 * (ruido2(23, 1.5) - 0.5)
    F.pinta(suelo, ["#161c1c", "#1b2220", "#202924", "#263028", "#2c372c", "#323e30", "#3a4534", "#424c38"], t)
    matas(F, suelo, ["#465238", "#3a4632", "#1a201e"], 24, 1100, (2, 6), corros=ruido2(26, 6) * 1.6)
    # florecillas apagadas, lejos de la plataforma del villano
    r = np.random.RandomState(25)
    for _ in range(40):
        x, y = r.uniform(0, 160), r.uniform(150, 280)
        if (x - 76) ** 2 / 90 ** 2 + (y - 282) ** 2 / 26 ** 2 < 1: continue
        F.px(x, y, ["#7a6a70", "#6c6a84", "#7a7058"][r.randint(3)])
    # plataformas: montículos de hierba con canto de tierra
    for (cx, cy, rx, ry), gro, s in [(VILLANO, 7, 31), (MAGO, 9, 32)]:
        sombra_suelo(F, cx, cy, rx, ry)
        tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, gro, s)
        tc = 0.62 - 0.22 * nx - 0.32 * ny + 0.25 * (ruido2(s, 2.2) - 0.5)
        F.pinta(tapa, ["#202a24", "#26322a", "#2e3a2e", "#364432", "#3e4c36", "#48563a", "#52603e"], tc)
        cant = 0.5 - 0.3 * nx - 0.06 * (YY - cy - ry * np.sqrt(np.clip(1 - nx * nx, 0, 1)))
        cant = cant - 0.2 * (ondas(XX, s + 1, [(1, 7), (0.6, 3)]) > 0.9)
        F.pinta(canto, ["#1a1416", "#22191a", "#2c201e", "#382822", "#443026"], cant)
        perfil_tapa(F, tapa, canto, "#1c241e")
        # flecos de hierba que cuelgan sobre el canto
        rr = np.random.RandomState(s + 2)
        for _ in range(int(rx * 1.1)):
            a = rr.uniform(0.05, math.pi - 0.05); x = cx + rx * math.cos(a) * 0.98; y = cy + ry * math.sin(a)
            for k in range(rr.randint(1, 4)): F.px(x, y + k, "#2c382c" if k else "#3a4834")
        matas(F, tapa, ["#56643e", "#465436", "#26302a"], s + 3, rx * 6, (1, 3), cy - ry)
        tinta(F, tapa | canto)
    return F


# ---------- F2: el bosque viejo al anochecer (villanos 11-25)
def f2():
    F = Fondo()
    cielo(F, ["#0e141c", "#121a24", "#16202a", "#1a2630", "#202c36", "#26343c", "#2c3a42"], 0, 0.9)
    estrellas(F, 10, 31, ["#3a4a58", "#4a5a66"], 40, evita=lambda x, y: x > 120)
    luna(F, 44, 24, 9, ["#5e6a78", "#7a8694", "#96a2ae", "#b4bec6"], halo=("#2e3e48", 0.5), sem=5)
    # niebla al fondo y troncos lejanos: cuanto más lejos, más claros y azulados
    F.mezcla((YY > 70) & (YY < 140), "#3a4a50", np.exp(-((YY - 118) / 22) ** 2) * 0.45)
    r = np.random.RandomState(33)
    for x in sorted(r.uniform(0, W, 22)):
        tronco(F, x, 0, 132, r.uniform(1.5, 3.2), r.uniform(3, 5), ["#202c34", "#26323a", "#2c3840", "#323e46"], int(x) + 1, 0.55)
    F.mezcla((YY > 90) & (YY < 140), "#34444a", np.exp(-((YY - 126) / 12) ** 2) * 0.5)
    for x, w0, w1 in [(78, 4, 7), (128, 3.5, 6), (205, 3, 5.5), (262, 4.5, 7.5), (300, 3.5, 6)]:
        tronco(F, x, 0, 136, w0, w1, ["#161e24", "#1a242a", "#1e2a30", "#243036", "#2a363a"], int(x) + 7, 0.5)
    # copas oscuras que cierran el cielo, con un claro arriba a la izquierda por donde asoma la luna
    for (cx, cy, rr_, s) in [(110, 6, 34, 1), (160, 0, 40, 2), (215, 10, 36, 3), (270, 2, 40, 4), (318, 16, 34, 5), (-6, 50, 22, 6),
                             (140, 30, 18, 7), (240, 36, 20, 8), (300, 44, 22, 9), (190, 28, 16, 10)]:
        copa(F, cx, cy, rr_, ["#0c1214", "#10171a", "#141c1e", "#182224", "#1c2828", "#222e2c"], s + 40, oscura=0.05, aplasta=0.7)
    # el suelo del bosque: musgo y hojarasca
    xs = np.arange(W, dtype=float); borde = 134 + ondas(xs, 41, [(1.5, 60)])
    suelo = YY >= borde[XX.astype(int)]
    prof = np.clip((YY - 130) / 158, 0, 1)
    t = 0.7 - 0.6 * prof + 0.3 * (ruido2(42, 4) - 0.5) + 0.12 * (ruido2(43, 1.2) - 0.5)
    F.pinta(suelo, ["#101412", "#141a16", "#181f1a", "#1d251e", "#222b22", "#283126", "#2e372a"], t)
    hoj = suelo & (ruido2(44, 1.0) > 0.68) & (ruido2(45, 6) > 0.5)
    F.mezcla(hoj, "#3a2e24", 0.5)
    matas(F, suelo, ["#33402e", "#2a3628", "#121614"], 46, 700, (2, 5), corros=ruido2(47, 6) * 1.6)
    # raíces de los troncos cercanos y setitas apagadas a la izquierda
    for x in (78, 128, 205, 262, 300):
        for d in (-1, 1):
            pts = [(x + d * k * 1.6, 134 + k * 0.5 + 0.02 * k * k) for k in range(9)]
            for (px_, py_) in pts: F.px(px_, py_, "#1a2228"); F.px(px_, py_ + 1, "#121a1e")
    for (x, y) in [(20, 196), (26, 199), (150, 214), (12, 230)]:
        F.plano(((XX + .5 - x) / 3) ** 2 + ((YY + .5 - y) / 1.6) ** 2 <= 1, "#5a6a60")
        F.plano(((XX + .5 - x) / 3) ** 2 + ((YY + .5 - y) / 1.6) ** 2 <= 1 & (YY > y), "#3e4a44")
        F.plano((np.abs(XX + .5 - x) < 1) & (YY > y) & (YY < y + 3), "#4a5248")
    # plataforma del villano: un tocón grande cortado a ras; la del mago, un montículo de musgo con raíces
    cx, cy, rx, ry = VILLANO
    sombra_suelo(F, cx, cy, rx, ry, 0.55)
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 11, 51, irr=0.03)
    rr = np.hypot(nx, ny * 1.0) + 0.03 * ondas(np.arctan2(ny, nx) * 8, 52, [(1, 3.3)])
    anillos = 0
    tc = 0.66 - 0.2 * nx - 0.28 * ny - anillos + 0.08 * (ruido2(53, 1.2) - 0.5)
    F.pinta(tapa, ["#221a18", "#2a201c", "#342820", "#3e3024", "#48382a", "#524030", "#5c4834", "#665038"], tc, 0.5)
    linea = np.abs(((rr * 4.2) % 1) - 0.5) < 0.09
    F.mezcla(tapa & linea & (rr < 0.88) & (rr > 0.08), "#1e1612", 0.55)
    F.pinta(tapa & (rr > 0.9), ["#1a1412", "#221a16", "#2a201a", "#32261e"], 0.6 - 0.4 * nx - 0.4 * ny)   # anillo de corteza
    grieta = tapa & (np.abs(np.arctan2(ny, nx) - 0.5) < 0.03) & (rr > 0.25)
    F.plano(grieta, "#1c1614")
    corteza = 0.55 - 0.3 * nx - 0.35 * (np.sin(XX * 0.8 + ondas(YY, 54, [(1.5, 9)])) > 0.4)
    F.pinta(canto, ["#141010", "#1a1514", "#221a18", "#2a201c", "#32261e"], corteza)
    musgo = (tapa | canto) & (rr > 0.84) & (ruido2(55, 2.2) > 0.62) & ((YY > cy) | (nx < -0.5))
    F.pinta(musgo, ["#1e2a1e", "#263424", "#2e3e2a", "#38482e"], 0.6 - 0.3 * nx - 0.3 * ny)
    perfil_tapa(F, tapa & ~musgo, canto, "#1c1614")
    tinta(F, tapa | canto)
    cx, cy, rx, ry = MAGO
    sombra_suelo(F, cx, cy, rx, ry, 0.6)
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 9, 56)
    F.pinta(tapa, ["#161e18", "#1a241c", "#202c20", "#263424", "#2c3c28", "#34442c"], 0.6 - 0.22 * nx - 0.32 * ny + 0.3 * (ruido2(57, 1.6) - 0.5))
    F.pinta(canto, ["#141010", "#1c1614", "#241c18", "#2c221c"], 0.5 - 0.3 * nx)
    for a0 in (0.4, 1.2, 2.3):                                  # raíces que salen del montículo
        x, y = cx + rx * math.cos(a0), cy + ry * math.sin(a0) - 2
        for k in range(10):
            F.px(x + k * math.cos(a0) * 1.2, y + k * 0.5, "#2e241e"); F.px(x + k * math.cos(a0) * 1.2, y + k * 0.5 + 1, "#1c1614")
    perfil_tapa(F, tapa, canto, "#161e18")
    matas(F, tapa, ["#3a4a30", "#2c3a28", "#141a16"], 58, 400, (1, 3), cy - ry)
    tinta(F, tapa | canto)
    return F


# ---------- F3: el paso helado de noche (villanos 26-55)
def f3():
    F = Fondo()
    cielo(F, ["#0a0d1a", "#0e1222", "#12172a", "#161c32", "#1a2238", "#20283e", "#262f46"], 0, 1.1)
    # aurora: cortinas verdes y frías, tenues, sobre todo a la izquierda
    xs = XX + .5
    cint = 40 + ondas(XX, 61, [(10, 150), (4, 47)]) + 0.18 * XX
    aur = np.exp(-((YY - cint) / 10) ** 2) * np.clip(1 - XX / 300, 0, 1) * (0.6 + 0.4 * np.sin(XX * 0.45 + ondas(XX, 62, [(2, 30)])) ** 2)
    aur2 = np.exp(-((YY - cint + 10) / 18) ** 2) * np.clip(1 - XX / 260, 0, 1) * 0.5
    F.mezcla(aur > 0.02, "#2c5a56", aur * 0.55)
    F.mezcla(aur2 > 0.02, "#2a3e5a", aur2 * 0.5)
    estrellas(F, 60, 63, ["#3e4866", "#55607c", "#6a7490", "#4a5470"], 100, evita=lambda x, y: x > 170 and y > 40)
    luna(F, 44, 24, 6, ["#7a8496", "#98a2b4", "#b4bccc", "#ccd2de"], halo=("#26304a", 0.45), sem=6)
    # picos nevados: roca oscura y nieve con luz en las caras de la izquierda
    def pico(sem, picos, pares, ramp_roca, ramp_nieve, t0, nieve_alto):
        m, h = silueta(F, 0, pares, sem, ramp_roca, t0, t0 - 0.3, 0.3, picos=picos)
        hh = h[XX.astype(int)]; pend = -np.gradient(h)[XX.astype(int)]
        cap = m & (YY < hh + nieve_alto * (0.55 + 0.9 * ruido2(sem + 9, 1.5)) * (1 - 0.5 * (hh - min(h)) / max(1, max(h) - min(h))))
        F.pinta(cap, ramp_nieve, 0.5 + 0.55 * np.clip(pend * 1.5, -0.6, 0.6) - 0.25 * np.clip((YY - hh) / nieve_alto, 0, 1))
        return m, h
    pico(64, [(-10, 110), (40, 84), (70, 96), (112, 58), (150, 92), (178, 80), (210, 100), (262, 88), (300, 104), (330, 96)], [(2.5, 23), (1.2, 9)],
         ["#181c2e", "#1c2234", "#22283a", "#282e40"], ["#38405a", "#444e68", "#525c76", "#606a82"], 0.6, 14)
    pico(65, [(-10, 124), (60, 112), (120, 120), (190, 110), (250, 118), (330, 108)], [(2, 31), (1, 11)],
         ["#141828", "#181c2e", "#1c2232", "#222838"], ["#2a3248", "#323a52", "#3c445c", "#464e66"], 0.6, 8)
    # pinos nevados en las laderas, a los lados
    def pino(x, yb, h, w):
        for k in range(int(h)):
            y = yb - k; ww = w * (1 - k / h) * (0.7 + 0.3 * ((k % 5) / 5))
            m = (np.abs(XX + .5 - x) <= ww) & (YY >= y) & (YY < y + 1)
            F.plano(m, "#121624")
            F.plano(m & (XX + .5 - x < -ww + 1.5) & (k % 5 < 2), "#3a4258")
        F.plano((np.abs(XX + .5 - x) < 1) & (YY >= yb) & (YY < yb + 3), "#0e1018")
    for (x, h, w) in [(8, 26, 7), (20, 18, 5), (30, 22, 6), (140, 12, 4), (150, 15, 4), (296, 24, 6), (310, 30, 7), (284, 14, 4)]:
        pino(x, 128 + (h > 20) * 2, h, w)
    # campo de nieve: valores medios y fríos, con ventisqueros
    xs = np.arange(W, dtype=float); borde = 128 + ondas(xs, 66, [(1.6, 70)])
    suelo = YY >= borde[XX.astype(int)]
    prof = np.clip((YY - 128) / 160, 0, 1)
    # ventisqueros: lomas anchas de nieve con la cresta iluminada y la sombra azul detrás
    duna = ruido2(67, 9) * 0.7 + ruido2(68, 4) * 0.3
    gy = np.gradient(duna, axis=0) * 40 - np.gradient(duna, axis=1) * 20
    t = 0.74 - 0.5 * prof + np.clip(-gy, -0.35, 0.35) * 0.6 + 0.12 * (duna - 0.5)
    F.pinta(suelo, ["#1e2334", "#23293a", "#282f40", "#2e3548", "#343c50", "#3a4358", "#424a60", "#4a5268"], t)
    r = np.random.RandomState(73)
    for _ in range(50):                                         # destellos de escarcha, pocos y apagados
        x, y = r.uniform(0, W), r.uniform(136, 288)
        if (x - 232) ** 2 / 100 ** 2 + (y - 172) ** 2 / 40 ** 2 < 1: continue
        F.px(x, y, "#5a6480")
    r = np.random.RandomState(70)
    for _ in range(14):                                         # rocas que asoman de la nieve
        x, y = r.uniform(0, W), r.uniform(140, 280)
        if (x - 232) ** 2 / 90 ** 2 + (y - 172) ** 2 / 30 ** 2 < 1 or (x - 76) ** 2 / 95 ** 2 + (y - 282) ** 2 / 30 ** 2 < 1: continue
        s = 1 + (y - 128) / 60
        m = ((XX + .5 - x) / (2.5 * s)) ** 2 + ((YY + .5 - y) / (1.4 * s)) ** 2 <= 1
        m &= YY < y + 0.4 * s
        F.pinta(m, ["#141624", "#1c2030", "#262a3a"], 0.6 - 0.5 * (XX - x) / (2.5 * s), 0.4)
        F.plano(m & ~np.roll(m, 1, axis=0), "#4a5268")
    # plataformas: losa de roca con capa de nieve y canto de hielo con carámbanos
    for (cx, cy, rx, ry), gro, s in [(VILLANO, 8, 71), (MAGO, 10, 72)]:
        sombra_suelo(F, cx, cy, rx, ry, 0.62)
        tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, gro, s, irr=0.05)
        tc = 0.6 - 0.22 * nx - 0.3 * ny + 0.18 * (ruido2(s, 2.5) - 0.5)
        F.pinta(tapa, ["#262c40", "#2e3448", "#363e52", "#3e465a", "#465066", "#505a70", "#5a6478"], tc)
        roca = tapa & (ruido2(s + 1, 2.2) > 0.72) & (np.hypot(nx, ny) > 0.55)
        F.pinta(roca, ["#1a1e2c", "#222636", "#2a2e3e"], 0.6 - 0.4 * nx)
        fac = np.floor(XX / 9 + ondas(YY, s + 2, [(0.6, 7)]))
        hielo = 0.45 - 0.3 * nx + 0.18 * ((fac % 3) - 1) - 0.04 * (YY - cy - ry)
        F.pinta(canto, ["#14203a", "#182844", "#1e3250", "#26405c", "#2e4c66"], hielo)
        perfil_tapa(F, tapa, canto, "#262c40")
        cuerpo = tapa | canto
        rr = np.random.RandomState(s + 3)                       # carámbanos colgando del canto
        bajo = np.zeros_like(cuerpo)
        for _ in range(int(rx / 4)):
            a = rr.uniform(0.15, math.pi - 0.15); x = cx + rx * math.cos(a) * 0.97
            ycol = np.where(cuerpo[:, int(x)])[0]
            if not len(ycol): continue
            y = ycol.max(); L = rr.randint(2, 6)
            for k in range(1, L + 1):
                ww = 1.2 * (1 - k / (L + 1))
                bajo |= (np.abs(XX + .5 - x) <= ww + 0.2) & (YY == y + k)
        F.pinta(bajo, ["#1e3250", "#2e4c66", "#3e5c74"], 0.5 - 0.3 * (XX % 2))
        tinta(F, cuerpo | bajo)
    return F


# ---------- F4: las ruinas encantadas a medianoche (villanos 56-105)
def f4():
    F = Fondo()
    resplandor = 0.2 * np.exp(-((YY - 128) / 40) ** 2) * (0.6 + 0.4 * np.cos((XX - 40) / 120))
    cielo(F, ["#0e0812", "#140a18", "#1a0e1e", "#201024", "#281428", "#30182c", "#3a1c30", "#442032"], resplandor, 1.3)
    # nubarrones: masas redondeadas en hileras, con luz arriba a la izquierda y apagadas
    r = np.random.RandomState(81)
    for (cy, x0, x1, ry0) in [(20, 90, 330, 7), (46, 150, 330, 6), (74, -10, 120, 5), (100, 120, 330, 4)]:
        nube = np.zeros((H, W), bool); tn = np.zeros((H, W))
        x = x0
        while x < x1:
            rx_, ry_ = r.uniform(10, 22), ry0 * r.uniform(0.8, 1.3); yb = cy + r.uniform(-2, 2)
            m = (((XX + .5 - x) / rx_) ** 2 + ((YY + .5 - yb) / ry_) ** 2 <= 1) & (YY <= cy + ry0 * 0.5 + ondas(XX, abs(int(x)) + 5, [(1.5, 45), (0.5, 17)]))
            tn[m] = (0.62 - 0.35 * (XX + .5 - x) / rx_ - 0.5 * (YY + .5 - yb) / ry_)[m]
            nube |= m; x += rx_ * r.uniform(0.9, 1.4)
        F.pinta(nube, ["#180c1a", "#1e1020", "#241426", "#2c182c", "#341c30"], tn * (0.7 + 0.3 * (cy < 60)), 0.7)
    estrellas(F, 18, 84, ["#3e2a44", "#4e3452"], 50, evita=lambda x, y: x > 150)
    luna(F, 46, 30, 13, ["#4a2428", "#5e2e2e", "#743c34", "#8a4c3c", "#9c5c46"], halo=("#3a1a28", 0.55), sem=8)
    F.mezcla((YY > 96) & (YY < 136), "#3a1c32", np.exp(-((YY - 126) / 12) ** 2) * 0.35)

    def muro(x0, x1, perfil, ybase, ramp, sem, alto=6, ancho=10, t0=0.6):
        """Obra de sillares: cada piedra entera o ausente, con esquinas comidas y la arista de arriba con luz a trozos."""
        fila = np.floor(YY / alto); off = (fila % 2) * ancho / 2
        col = np.floor((XX - x0 + off) / ancho); ccx = x0 + col * ancho - off + ancho / 2
        hsh = (np.sin(fila * 12.9898 + col * 78.233 + sem) * 43758.5453) % 1
        tope = perfil(np.clip(ccx, x0, x1))
        m = (XX >= x0) & (XX <= x1) & (YY < ybase) & (fila * alto >= tope) & ~((fila * alto < tope + alto) & (hsh < 0.35))
        lx = (XX - x0 + off) % ancho; ly = YY % alto
        esquina = ((lx < 1.5) | (lx > ancho - 1.5)) & ((ly < 1.5) | (ly > alto - 1.5)) & (hsh > 0.4)
        bordes = ~ndimage.binary_erosion(m, structure=np.ones((3, 3)))
        m &= ~(esquina & bordes)
        junta = (lx < 1) | (ly < 1)
        arista = (ly >= 1) & (ly < 2) & (hsh > 0.3)
        t = t0 - 0.25 * (XX - x0) / max(1, x1 - x0) + 0.2 * (hsh - 0.5) - 0.4 * junta + 0.18 * arista
        F.pinta(m, ramp, t, 0.4)
        return m
    piedra_lejos = ["#140c18", "#1a1020", "#201424", "#26182a", "#2c1c2e"]
    # torre rota a la izquierda, detrás del mago
    tor = muro(6, 46, lambda x: np.interp(x, [6, 14, 18, 26, 34, 46], [44, 44, 56, 50, 64, 80]), 134, piedra_lejos, 1, 6, 10, 0.65)
    ven = (((XX + .5 - 24) / 3) ** 2 + ((YY + .5 - 76) / 3) ** 2 <= 1) | ((np.abs(XX + .5 - 24) <= 3) & (YY >= 76) & (YY < 88))
    F.plano(tor & ven, "#0c060e"); F.plano(tor & ven & (XX + .5 - 24 > 1.5), "#140a16")
    tinta(F, tor)
    # arcada al fondo, a la derecha: columnas rotas a distinta altura y dos arcos, bajos y oscuros
    piedra_fondo = ["#120a16", "#160c1a", "#1a101e", "#1e1222", "#221626"]
    arc = np.zeros((H, W), bool)
    for x0, top in ((160, 88), (206, 104), (252, 90), (298, 96)):
        arc |= muro(x0 - 5, x0 + 5, lambda x, top=top: np.full_like(x, top), 134, piedra_fondo, x0, 5, 6, 0.55)
    for x0, roto in ((160, False), (252, True)):
        dx = XX + .5 - (x0 + 23); dy = YY + .5 - 96
        anillo = (dx ** 2 / 28 ** 2 + dy ** 2 / 14 ** 2 <= 1) & (dx ** 2 / 18 ** 2 + dy ** 2 / 8 ** 2 > 1) & (dy < 0)
        if roto: anillo &= dx < 4 + ondas(YY, 3, [(2, 5)])
        ang = np.arctan2(dy, dx); dov = (np.abs(((ang / 0.32) % 1) - 0.5) > 0.42)
        F.pinta(anillo, piedra_fondo, 0.6 - 0.3 * (dx / 28) - 0.5 * dov, 0.4)
        arc |= anillo
    tinta(F, arc)
    # islas de roca flotando, con su mata de hierba y raíces colgando
    for (cx, cy, rx, s) in [(116, 54, 15, 85), (146, 82, 8, 86)]:
        hond = rx * 1.3
        perf = lambda y: rx * np.clip(1 - np.clip((y - cy) / hond, 0, 1) ** 1.7, 0, 1) ** 0.7 * (0.9 + 0.1 * np.sin(y * 1.3 + s))
        roca = (YY >= cy) & (np.abs(XX + .5 - cx) <= perf(YY + .5))
        tapa_ = ((XX + .5 - cx) / rx) ** 2 + ((YY + .5 - cy) / 3) ** 2 <= 1
        F.pinta(roca, ["#140c16", "#1c121e", "#261828", "#301e30", "#3a2436"], 0.55 - 0.45 * (XX - cx) / rx - 0.5 * (YY - cy) / hond, 0.6)
        F.pinta(tapa_, ["#161a18", "#1c221e", "#222a24", "#2a3228"], 0.6 - 0.5 * (XX - cx) / rx, 0.6)
        isla = roca | tapa_
        rr_ = np.random.RandomState(s)
        for _ in range(4):
            x = cx + rr_.uniform(-0.6, 0.6) * rx; ycol = np.where(isla[:, int(x)])[0]; y = ycol.max() if len(ycol) else cy
            for k in range(rr_.randint(3, 8)): F.px(x + 0.4 * math.sin(k + s), y + k, "#1e1420")
        tinta(F, isla)
    # losas del patio en perspectiva: juntas que se pierden en la bruma del fondo, losas rotas y grietas con un hilo de magia
    xs_ = np.arange(W, dtype=float); borde = 132 + ondas(xs_, 90, [(1, 40)])
    suelo = YY >= borde[XX.astype(int)]
    d = np.maximum(YY - 118, 1)
    fila = np.floor(np.log(d) * 10)
    u = (XX - 160) / d * 4 + fila * 0.5
    junta_v = np.abs(u - np.round(u)) * d / 4 < 0.5
    junta_h = np.abs(np.diff(np.pad(fila, ((1, 0), (0, 0)), mode="edge"), axis=0)) > 0
    nitidez = np.clip((YY - 140) / 40, 0, 1)
    rot = np.sin(fila * 31.3 + np.floor(u) * 17.1) > 0.75
    prof = np.clip((YY - 128) / 160, 0, 1)
    t = 0.66 - 0.48 * prof + 0.12 * np.sin(fila * 7.7 + np.floor(u) * 3.3) * nitidez - 0.4 * (junta_v | junta_h) * nitidez \
        - 0.2 * rot * (ruido2(91, 1.2) > 0.55) + 0.08 * (ruido2(92, 1.0) - 0.5)
    F.pinta(suelo, ["#100a12", "#140c16", "#180f1a", "#1c121e", "#221624", "#281a28", "#2e1e2e"], t, 0.5)
    hierba = suelo & (ruido2(93, 3) > 0.68) & (junta_v | junta_h) & (YY > 150)
    F.plano(hierba, "#1c221e")
    r = np.random.RandomState(94)                               # grietas con un hilo de luz mágica, abajo y lejos del villano
    for (x, y) in [(150, 246), (206, 268), (290, 236)]:
        for k in range(r.randint(10, 18)):
            x += r.choice([-1, 0, 1]); y += r.choice([-1, 0, 0, 1]) * 0.6
            F.px(x, y, "#4e3460"); F.px(x + 1, y + 1, "#1c1220")
    # plataformas: estrado redondo de piedra con un círculo de runas grabado; la del mago, losas rotas
    cx, cy, rx, ry = VILLANO
    sombra_suelo(F, cx, cy, rx, ry, 0.55)
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 10, 95, irr=0.035)
    rr = np.hypot(nx, ny); ang = np.arctan2(ny, nx)
    sector = np.floor((ang + math.pi) / (2 * math.pi) * 14)
    tc = 0.58 - 0.2 * nx - 0.28 * ny + 0.08 * np.sin(sector * 9.1) + 0.1 * (ruido2(96, 1.1) - 0.5)
    F.pinta(tapa, ["#1c1420", "#221826", "#2a1e2c", "#322432", "#3a2a38", "#42303e", "#4a3644"], tc, 0.6)
    surco = tapa & (((rr > 0.66) & (rr < 0.70)) | ((rr > 0.86) & (rr < 0.89)) | ((rr > 0.70) & (rr < 0.86) & (np.abs(np.sin(ang * 14)) < 0.08)))
    F.plano(surco, "#160e1a")
    runa = tapa & (rr > 0.72) & (rr < 0.84) & (np.sin(ang * 7 + 0.4) > 0.55) & (np.sin(ang * 42) > 0.2) & (np.abs(np.sin(rr * 60)) > 0.3)
    F.plano(runa, "#4a3458")
    F.plano(tapa & (rr > 0.96), "#160e1a")
    lado = np.floor((XX - cx) / 10 + 0.5 * ((YY - cy) > ry + 4))
    tcan = 0.5 - 0.3 * nx + 0.12 * np.sin(lado * 5.3) - 0.4 * (((XX - cx) % 10) < 1) - 0.4 * (np.abs(YY - (cy + ry * np.sqrt(np.clip(1 - nx * nx, 0, 1)) + 5)) < 0.6)
    F.pinta(canto, ["#120a14", "#180e1a", "#1e1220", "#241626", "#2a1a2a"], tcan, 0.5)
    perfil_tapa(F, tapa, canto, "#1c1420")
    desc = (tapa | canto) & (ruido2(97, 1.4) > 0.8) & (rr > 0.9)    # desconchones en el borde
    F.oscurece(desc, 0.7)
    tinta(F, tapa | canto)
    cx, cy, rx, ry = MAGO
    sombra_suelo(F, cx, cy, rx, ry, 0.6)
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 10, 98, irr=0.05)
    pieza = np.floor((XX - cx) / 16 + np.floor((YY - cy) / 8) * 0.5)
    j = (((XX - cx + np.floor((YY - cy) / 8) * 8) % 16) < 1) | (((YY - cy) % 8) < 1)
    F.pinta(tapa, ["#1a121c", "#201622", "#281c2a", "#302232", "#382838", "#402e3e"], 0.58 - 0.2 * nx - 0.3 * ny + 0.1 * np.sin(pieza * 4.1) - 0.4 * j, 0.5)
    F.pinta(canto, ["#120a14", "#180e1a", "#1e1220", "#241626"], 0.5 - 0.3 * nx, 0.5)
    perfil_tapa(F, tapa, canto, "#1a121c")
    tinta(F, tapa | canto)
    return F


FONDOS = {"F1": f1, "F2": f2, "F3": f3, "F4": f4}

if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1:] or FONDOS):
        FONDOS[k]().png().save(SALIDA / f"{k}.png"); print(SALIDA / f"{k}.png")
