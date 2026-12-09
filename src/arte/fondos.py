# Fondos de la escena de combate, uno por fase (tramo entre hadas). PNG de 320x288 (la escena lógica de 160x144 a 2x),
# con las dos plataformas ya pintadas en el material de cada lugar:
#   la del villano: centro (232,172), rx 72, ry 16   (en la escena lógica: (116,86), 36, 8)
#   la del mago:    centro (76,282),  rx 84, ry 20   (en la escena lógica: (38,141), 42, 10)
# Progresión: F1 pradera al atardecer → F2 bosque viejo al anochecer → F3 paso helado de noche → F4 ruinas encantadas
# a medianoche con luna roja. Más tarde, más frío y más mágico, pero siempre con luz y color (16 bits tardío, no Game Boy).
# Pintado por planos (lejano, medio, cercano) con perspectiva atmosférica; rampas de 5 a 12 tonos con tramado.
# Legibilidad: la zona que queda detrás del villano se suaviza (menos contraste y detalle fino, algo de bruma), el punto
# más brillante de cada fondo queda a la izquierda, y la plataforma del villano lleva un borde claro que la recorta.
# F0 es la plaza del pueblo del tutorial (más sencilla, el punto de partida).
# Uso: herramientas/py src/arte/fondos.py [F0 F1 F2 F3 F4]
import rutas
import sys, math
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import rgb, BAYER

W, H = 320, 288
HZ = 128                                                    # horizonte (y = 64 en la escena lógica)
YY, XX = np.mgrid[0:H, 0:W].astype(float)
BY = BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5
VILLANO = (232, 172, 72, 16)
MAGO = (76, 282, 84, 20)
SALIDA = rutas.SPRITES_HD / "fondos"
LUZ = np.array([-0.62, -0.78])                              # hacia la luz: arriba a la izquierda


def _c(c): return np.array(rgb(c) if isinstance(c, str) else c, float)


def rampa(*paradas, n=8):
    """n tonos interpolados entre varias paradas (de oscuro a claro)."""
    p = np.array([_c(c) for c in paradas]); k = len(p) - 1
    out = []
    for i in range(n):
        u = i / (n - 1) * k; j = min(int(u), k - 1); f = u - j
        out.append(tuple(p[j] * (1 - f) + p[j + 1] * f))
    return out


def ondas(x, sem, pares):
    """Ruido 1D suave: suma de senos de (amplitud, longitud de onda) con fases al azar."""
    r = np.random.RandomState(sem); out = 0
    for a, l in pares: out = out + a * np.sin(2 * math.pi * x / l + r.uniform(0, 6.28))
    return out


def ruido2(sem, s, w=W, h=H):
    """Ruido 2D suave en [0,1]; s puede ser (sy, sx) para estirarlo."""
    r = np.random.RandomState(sem); n = ndimage.gaussian_filter(r.rand(h, w), s)
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


def fractal(sem, escalas=((8, 0.5), (3, 0.3), (1.2, 0.2))):
    return sum(p * ruido2(sem + i, s) for i, (s, p) in enumerate(escalas))


def elipse(cx, cy, rx, ry): return ((XX + .5 - cx) / rx) ** 2 + ((YY + .5 - cy) / ry) ** 2 <= 1


class Fondo:
    def __init__(self): self.img = np.zeros((H, W, 3), float); self.capas = {}

    def pinta(self, m, ramp, t, dither=0.7):
        """Rampa de oscuro a claro; t en [0,1] (escalar o mapa) con tramado ordenado."""
        cols = np.array([_c(c) for c in ramp]); k = len(ramp)
        t = np.broadcast_to(np.asarray(t, float), (H, W))
        idx = np.clip(np.round(np.clip(t, 0, 1) * (k - 1) + BY * dither), 0, k - 1).astype(int)
        self.img[m] = cols[idx][m]

    def plano(self, m, c): self.img[m] = _c(c)

    def mezcla(self, m, c, f):
        f = np.broadcast_to(np.asarray(f, float), (H, W))[m][:, None]
        self.img[m] = self.img[m] * (1 - f) + _c(c) * f

    def luz(self, m, c, f):
        """Mezcla en «trama» (aclara sin quemar): para halos, rayos y resplandores."""
        f = np.broadcast_to(np.asarray(f, float), (H, W))[m][:, None]
        a = self.img[m]; b = _c(c)
        self.img[m] = a + (255 - a) * (b / 255) * f

    def oscurece(self, m, f): self.img[m] *= f

    def px(self, x, y, c, f=1.0):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H: self.img[y, x] = self.img[y, x] * (1 - f) + _c(c) * f

    def png(self):
        a = np.clip(self.img, 0, 255).astype(np.uint8)
        return Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]), "RGBA")


# ---------- cielo y luces
def cielo(F, ramp, t):
    F.pinta(YY < H, ramp, t, 1.0)


def halo(F, cx, cy, r, c, f, potencia=2.0, m=None):
    d = np.hypot(XX + .5 - cx, YY + .5 - cy); k = np.clip(1 - d / r, 0, 1) ** potencia * f
    m = (k > 0.004) if m is None else (m & (k > 0.004))
    F.luz(m, c, k)


def estrellas(F, n, sem, colores, ymax=100, evita=None, cruz=0.1, zona=None):
    r = np.random.RandomState(sem)
    for _ in range(n):
        x, y = r.randint(0, W), r.randint(0, ymax)
        if evita and evita(x, y): continue
        if zona is not None and not zona[y, x]: continue
        c = colores[r.randint(len(colores))]; F.px(x, y, c)
        if r.rand() < cruz:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): F.px(x + dx, y + dy, c, 0.5)


def astro(F, cx, cy, r, ramp, sem=3, mares=0.25, creciente=None):
    """Luna o sol esférico con mares; creciente = desplazamiento de la sombra que lo recorta."""
    m = elipse(cx, cy, r, r)
    if creciente:
        dx, dy = creciente; m &= ~elipse(cx + dx, cy + dy, r, r)
    nx, ny = (XX + .5 - cx) / r, (YY + .5 - cy) / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
    t = np.clip(0.3 - 0.4 * nx - 0.45 * ny + 0.5 * nz, 0, 1) - mares * (ruido2(sem, 1.4) > 0.6) - 0.5 * mares * (ruido2(sem + 1, 0.8) > 0.7)
    F.pinta(m, ramp, t, 0.6)
    return m


def rayos(F, ox, oy, angulos, c, f, largo=400, m=None):
    """Haces de luz que salen de (ox, oy): lista de (ángulo en grados, anchura en grados)."""
    ang = np.degrees(np.arctan2(YY + .5 - oy, XX + .5 - ox)); d = np.hypot(XX - ox, YY - oy)
    tot = np.zeros((H, W))
    for a, w in angulos:
        tot = np.maximum(tot, np.clip(1 - np.abs(ang - a) / w, 0, 1) ** 1.5)
    k = tot * np.clip(1 - d / largo, 0, 1) * f
    mm = k > 0.01 if m is None else (m & (k > 0.01))
    F.luz(mm, c, k)


# ---------- volúmenes: nubes y follaje (racimos de esferas)
def racimo(F, bolas, ramp, sem, L=(-0.62, -0.78), hojas=0.0, base=None, oscura=0.0, glob=0.35, borde_luz=None,
           centro=None, dither=0.7, ruido=0.12, nitidez=1.0, aplasta=1.0):
    """Masa de bolas que se solapan (nube, copa, matorral). Cada bola con su luz; las que miran a la luz, encima.
    hojas > 0 recorta el borde de cada bola en hojitas; base corta la masa por abajo (nubes de panza plana)."""
    if not bolas: return np.zeros((H, W), bool)
    xs = [b[0] for b in bolas]; ys = [b[1] for b in bolas]; rs = [b[2] for b in bolas]
    x0 = max(0, int(min(x - r for x, r in zip(xs, rs))) - 3); x1 = min(W, int(max(x + r for x, r in zip(xs, rs))) + 4)
    y0 = max(0, int(min(y - r for y, r in zip(ys, rs))) - 3); y1 = min(H, int(max(y + r for y, r in zip(ys, rs))) + 4)
    if x0 >= x1 or y0 >= y1: return np.zeros((H, W), bool)
    ly, lx = np.mgrid[y0:y1, x0:x1].astype(float); ly += .5; lx += .5
    cx = np.mean(xs) if centro is None else centro[0]; cy = np.mean(ys) if centro is None else centro[1]
    gx = max(1, (max(xs) - min(xs)) / 2 + np.mean(rs)); gy = max(1, (max(ys) - min(ys)) / 2 + np.mean(rs))
    Lx, Ly = L; r = np.random.RandomState(sem)
    orden = sorted(range(len(bolas)), key=lambda i: (xs[i] - cx) * Lx + (ys[i] - cy) * Ly)
    t = np.full(lx.shape, np.nan); occ = np.zeros(lx.shape, bool)
    for i in orden:
        bx, by, br = bolas[i]
        dx, dy = lx - bx, (ly - by) / aplasta; d = np.hypot(dx, dy)
        lim = br
        if hojas:
            a = np.arctan2(dy, dx); fase = r.uniform(0, 6.28)
            lim = br * (1 - hojas * (0.5 + 0.5 * np.sin(a * max(5, int(br * 1.6)) + fase)) ** 3)
        mm = d <= lim
        if base is not None: mm &= ly <= base + 0.8 * np.sin(lx * 0.3 + bx)
        nx, ny = dx / br, dy / br; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        lit = nx * Lx + ny * Ly + 0.35 * nz
        g = (bx - cx) / gx * Lx + (by - cy) / gy * Ly
        tt = 0.42 + 0.34 * lit + glob * g - oscura + r.uniform(-0.05, 0.05)
        t[mm] = tt[mm]; occ |= mm
    if ruido:
        t = t + ruido * (np.random.RandomState(sem + 7).rand(*t.shape) - 0.5) * nitidez
    full = np.zeros((H, W), bool); full[y0:y1, x0:x1] = occ
    T = np.zeros((H, W)); T[y0:y1, x0:x1] = np.nan_to_num(t)
    F.pinta(full, ramp, T, dither)
    if borde_luz is not None:                                # luz de contorno en el borde que mira a la luz
        c, f = borde_luz
        sh = np.roll(np.roll(full, int(round(-Lx * 1.6)), axis=1), int(round(-Ly * 1.6)), axis=0)
        F.mezcla(full & ~sh, c, f)
    return full


def cumulo(x0, x1, yb, alto, sem, puntas=1.0):
    """Bolas de un cúmulo: panza plana en yb, más alto en el centro."""
    r = np.random.RandomState(sem); bolas = []
    x = x0
    while x < x1:
        u = (x - x0) / max(1, x1 - x0); campana = math.sin(math.pi * u) ** 0.8
        rr = alto * (0.35 + 0.65 * campana) * r.uniform(0.6, 1.0)
        bolas.append((x, yb - rr * 0.55, rr))
        if campana > 0.4 and r.rand() < puntas:
            r2 = rr * r.uniform(0.5, 0.8); bolas.append((x + r.uniform(-4, 4), yb - rr * 0.55 - rr * r.uniform(0.6, 1.0), r2))
        x += rr * r.uniform(0.6, 1.0)
    return bolas


def copa_bolas(cx, cy, rx, ry, sem, rc=(4, 7), dens=1.4):
    """Bolas de hojas repartidas en una elipse (copa de árbol o matorral)."""
    r = np.random.RandomState(sem); n = int(dens * rx * ry / (np.mean(rc) ** 2)) + 3; bolas = []
    for _ in range(n):
        a = r.uniform(0, 6.28); d = math.sqrt(r.rand()) * 0.85
        bolas.append((cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry, r.uniform(*rc)))
    return bolas


# ---------- relieve
def cordillera(F, picos, pares, sem, ramp, t0=0.55, t1=0.25, contraste=0.5, nieve=None, nieve_alto=10, base=None,
               bruma=None):
    """Cordillera con barrancos: caras que miran a la izquierda, con luz. nieve = rampa de la nieve.
    bruma = (color, fuerza): la base se pierde en la neblina."""
    xs = np.arange(W, dtype=float)
    px_, py_ = zip(*picos); h = np.interp(xs, px_, py_) - ondas(xs, sem, pares)
    hh = h[XX.astype(int)]
    m = YY >= hh
    if base is not None: m &= YY < base
    z = ruido2(sem + 3, (6, 2.2)) * 0.6 + ruido2(sem + 4, (2.5, 1.0)) * 0.4
    crest = -np.gradient(h)[XX.astype(int)]
    gx = np.gradient(z, axis=1) * 14 + 0.9 * crest * np.exp(-(YY - hh) / 30)
    prof = np.clip((YY - hh) / 40, 0, 1)
    t = t0 + (t1 - t0) * prof + contraste * np.clip(-gx, -0.6, 0.6)
    F.pinta(m, ramp, t, 0.6)
    if nieve is not None:
        alto = nieve_alto * (0.5 + 1.0 * ruido2(sem + 9, 1.8)) * (1 - 0.6 * (hh - h.min()) / max(1, h.max() - h.min()))
        cap = m & (YY < hh + alto) & ((-gx > -0.15) | (YY < hh + alto * 0.5))
        F.pinta(cap, nieve, 0.45 + 0.9 * np.clip(-gx, -0.5, 0.5) - 0.2 * np.clip((YY - hh) / nieve_alto, 0, 1), 0.6)
    if bruma is not None:
        c, f = bruma; F.mezcla(m, c, np.clip((YY - hh) / 26, 0, 1) ** 1.3 * f)
    return m, h


def contorno_color(F, m, c, lados="abajo"):
    """Contorno de color (no tinta) por dentro de la máscara; 'todo' o solo abajo y derecha (lado de sombra)."""
    if lados == "todo":
        b = m & ~ndimage.binary_erosion(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    else:
        b = m & (~np.roll(m, -1, axis=0) | ~np.roll(m, -1, axis=1))
    F.plano(b, c)


def tronco(F, x0, y0, y1, w0, w1, ramp, sem, t0=0.5, musgo=None, raices=0):
    """Tronco de pie: cilindro algo torcido, estrías de corteza y, si se pide, musgo y raíces que se abren abajo."""
    t = np.clip((YY - y0) / max(1, y1 - y0), 0, 1)
    cx = x0 + ondas(YY, sem, [(1.2, 300), (0.4, 70)]); w = w0 + (w1 - w0) * t ** 2.2 + raices * np.clip((t - 0.82) / 0.18, 0, 1) ** 2
    m = (np.abs(XX + .5 - cx) <= w) & (YY >= y0) & (YY <= y1)
    u = np.clip((XX + .5 - cx) / np.maximum(w, 1), -1, 1)
    estr = 0.16 * (np.sin(u * (3 + w0) + ondas(YY, sem + 1, [(1.4, 30), (0.6, 9)])) > 0.55)
    nud = 0.15 * (ruido2(sem + 2, (2.5, 0.8)) > 0.7)
    F.pinta(m, ramp, t0 - 0.42 * u - estr - nud + 0.06 * (1 - t), 0.6)
    if musgo is not None:
        mm = m & (ruido2(sem + 5, (3, 1.2)) > 0.72 - 0.3 * t) & (u > -0.2)
        F.pinta(mm, musgo, 0.6 - 0.5 * u, 0.6)
    return m


def hierba(F, zona, ramp, sem, n, alto=(3, 7), y0=HZ, evita=None, inclina=0.25, briznas=(2, 5), corros=None, luz=None):
    """Matas de briznas: base oscura, punta clara (luz de contorno). Más pequeñas y apretadas cuanto más lejos.
    luz(x, y) en [0,1] decide cuánto brillan las puntas (más en lo soleado)."""
    r = np.random.RandomState(sem); cols = [_c(c) for c in ramp]; k = len(cols)
    for _ in range(int(n)):
        y = y0 + (H - y0) * r.rand() ** 0.75; x = r.uniform(-2, W + 2)
        yi, xi = int(min(H - 1, y)), int(np.clip(x, 0, W - 1))
        if not zona[yi, xi]: continue
        if corros is not None and r.rand() > corros[yi, xi]: continue
        if evita is not None and evita(x, y): continue
        esc = 0.35 + 0.65 * (y - y0) / (H - y0)
        lz = r.uniform(0.5, 1.0) if luz is None else float(np.clip(luz(x, y) + r.uniform(-0.15, 0.15), 0, 1))
        for b in range(r.randint(*briznas)):
            h = max(1, int(round(r.uniform(*alto) * esc))); dx = r.uniform(-1, 1) * 1.5 * esc
            ln = inclina * r.uniform(-1.5, 1.5) + dx * 0.3
            for j in range(h):
                xx_ = int(round(x + dx + ln * j)); yy_ = int(y) - j
                if 0 <= xx_ < W and 0 <= yy_ < H and zona[yy_, xx_]:
                    f = j / max(1, h - 1)
                    idx = int(round(f * lz * (k - 1)))
                    F.img[yy_, xx_] = cols[idx]


def flores(F, zona, colores, sem, n, y0=HZ, evita=None, tallo="#2e4a30"):
    """Flores de 1 a 5 px con su centro; más grandes cerca."""
    r = np.random.RandomState(sem)
    for _ in range(int(n)):
        y = y0 + (H - y0) * r.rand() ** 0.8; x = r.uniform(0, W)
        if not zona[int(min(H - 1, y)), int(x)] or (evita and evita(x, y)): continue
        pet, cen = colores[r.randint(len(colores))]
        esc = (y - y0) / (H - y0)
        if esc < 0.25: F.px(x, y, pet); continue
        F.px(x, y + 1, tallo); F.px(x, y + 2, tallo)
        if esc < 0.55:
            F.px(x, y, pet); F.px(x + 1, y, pet); F.px(x, y - 1, cen, 0.6)
        else:
            for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)): F.px(x + dx, y + dy, pet)
            F.px(x, y, cen); F.px(x - 1, y - 1, pet, 0.5)


def roca(F, cx, cy, rx, ry, ramp, sem, musgo=None, nieve=None, sombra=0.65, contorno=None):
    """Roca de caras talladas: luz arriba a la izquierda, caras planas a trozos, contorno de color y sombra de contacto."""
    ang = np.arctan2(YY + .5 - cy, XX + .5 - cx)
    rr = np.hypot((XX + .5 - cx) / rx, (YY + .5 - cy) / ry)
    m = (rr <= 1 + 0.12 * ondas(ang * 6, sem, [(1, 3.1), (0.5, 1.3)])) & (YY <= cy + ry * 0.45)
    sm = elipse(cx + rx * 0.25, cy + ry * 0.45, rx * 1.1, ry * 0.35) & ~m
    F.oscurece(sm, sombra)
    nx, ny = (XX + .5 - cx) / rx, (YY + .5 - cy) / ry
    fac = np.floor(np.arctan2(ny, nx) / 0.9 + 3 * rr)
    hsh = (np.sin(fac * 12.9 + sem) * 437.5) % 1
    t = 0.55 - 0.35 * nx - 0.45 * ny + 0.2 * (hsh - 0.5)
    F.pinta(m, ramp, t, 0.5)
    if musgo is not None: F.pinta(m & (ny < -0.1 + 0.4 * ruido2(sem, 1.2)) & (ruido2(sem + 1, 1.5) > 0.45), musgo, 0.7 - 0.5 * nx, 0.5)
    if nieve is not None: F.pinta(m & (ny < -0.25 + 0.3 * ruido2(sem, 1.2)), nieve, 0.75 - 0.4 * nx, 0.4)
    contorno_color(F, m, contorno or ramp[0])
    return m


def helecho(F, x, y, esc, ramp, sem, n=5, sombra=True):
    """Helecho: frondas en arco con foliolos; la cara de arriba de cada foliolo, con luz. Primero su sombra, desplazada."""
    if sombra:
        helecho(F, x + 1, y + 1, esc, [ramp[0]] * len(ramp), sem, n, False)
    r = np.random.RandomState(sem); cols = [_c(c) for c in ramp]; k = len(cols)
    for i in range(n):
        a0 = math.radians(-90 + (i - (n - 1) / 2) * 32 + r.uniform(-8, 8)); L = esc * r.uniform(10, 16)
        cur = r.uniform(0.02, 0.05) * (1 if math.cos(a0) >= 0 else -1)
        px_, py_, a = x, y, a0
        for j in range(int(L)):
            px_ += math.cos(a); py_ += math.sin(a); a += cur * 1.6 + 0.012 * esc * (1 if math.cos(a) >= 0 else -1)
            u = j / L; hoja = max(0.0, esc * 3.2 * math.sin(math.pi * min(1, u * 1.1)))
            F.px(px_, py_, cols[1])
            if j % 2 == 0 and u > 0.12:
                for sgn in (-1, 1):
                    for q in range(1, int(round(hoja)) + 1):
                        qx = px_ + sgn * q * math.cos(a + math.pi / 2) + q * 0.35 * math.cos(a)
                        qy = py_ + sgn * q * math.sin(a + math.pi / 2) + q * 0.35 * math.sin(a)
                        lz = 0.55 + 0.35 * (-sgn * math.sin(a + math.pi / 2) > 0) - 0.3 * u * 0 - 0.25 * (q / (hoja + 1))
                        F.px(qx, qy, cols[int(np.clip(round(lz * (k - 1)), 1, k - 1))])


def seta(F, x, y, esc, sombrero, pie, sem, brilla=None, motas=None):
    """Seta: pie cilíndrico y sombrero en cúpula con luz arriba a la izquierda; brilla = (color, radio) para las que dan luz."""
    rx, ry = 2.6 * esc, 1.8 * esc
    if brilla: halo(F, x, y - ry, brilla[1], brilla[0], 0.55, 1.6)
    pm = (np.abs(XX + .5 - x) <= max(0.8, 0.8 * esc)) & (YY >= y - ry) & (YY <= y + 1.2 * esc)
    F.pinta(pm, pie, 0.7 - 0.6 * (XX - x) / max(1, esc), 0.3)
    cm = elipse(x, y - ry, rx, ry * 1.4) & (YY <= y - ry + 0.6 * esc)
    F.pinta(cm, sombrero, 0.55 - 0.45 * (XX + .5 - x) / rx - 0.45 * (YY + .5 - y + ry) / ry, 0.4)
    if motas:
        r = np.random.RandomState(sem)
        for _ in range(int(2 + esc * 1.5)):
            F.px(x + r.uniform(-0.7, 0.5) * rx, y - ry + r.uniform(-1, 0.1) * ry, motas)
    contorno_color(F, cm | pm, sombrero[0])


def cristales(F, x, y, esc, ramp, sem, n=5, brillo=None):
    """Racimo de cristales que salen del suelo: cada uno con una cara en luz y otra en sombra y el filo claro."""
    r = np.random.RandomState(sem)
    if brillo: halo(F, x, y - 6 * esc, 14 * esc, brillo, 0.4, 1.6)
    piezas = sorted([(r.uniform(-30, 30), r.uniform(7, 15) * esc, r.uniform(1.6, 2.8) * esc, r.uniform(-3, 3) * esc) for _ in range(n)],
                    key=lambda p: -p[1])
    todo = np.zeros((H, W), bool)
    for ang, L, w, dx in piezas:
        a = math.radians(ang - 90); ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
        px_, py_ = XX + .5 - (x + dx), YY + .5 - y
        s_ = px_ * ux + py_ * uy; q = px_ * vx + py_ * vy
        ancho = w * np.where(s_ < L * 0.75, 1, np.clip((L - s_) / (L * 0.25), 0, 1))
        m = (s_ >= -1) & (s_ <= L) & (np.abs(q) <= ancho)
        F.pinta(m, ramp, np.where(q < 0, 0.75, 0.35) + 0.2 * s_ / L, 0.4)
        F.plano(m & (np.abs(q) < 0.6), ramp[-1])
        todo |= m
    contorno_color(F, todo, ramp[0], "todo")
    return todo


def suaviza(F, cx=232, cy=108, rx=74, ry=74, f=0.65, bruma=None):
    """Zona detrás del villano: menos contraste y detalle fino, y algo de bruma. No toca nada más."""
    w = np.exp(-(((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2) ** 1.4 * 1.2) * f
    fino = ndimage.gaussian_filter(F.img, (1.0, 1.0, 0)); medio = ndimage.gaussian_filter(F.img, (6, 6, 0))
    obj = fino * 0.55 + medio * 0.45
    if bruma is not None: obj = obj * (1 - bruma[1]) + _c(bruma[0]) * bruma[1]
    F.img = F.img * (1 - w[..., None]) + obj * w[..., None]
    # vuelve a dar grano de píxel a lo suavizado para que no quede borroso de ordenador
    F.img += (BY[..., None] * 5) * w[..., None]


def chispas(F, n, sem, zona, nucleo, halo_c, r_halo=3.0, f_halo=0.5, evita=None, grande=0.15):
    """Luciérnagas, polen, brasas o motas de magia: núcleo de 1 px (o cruz) con halo suave."""
    r = np.random.RandomState(sem)
    for _ in range(n):
        x, y = r.uniform(0, W), r.uniform(0, H)
        if not zona[int(y), int(x)] or (evita and evita(x, y)): continue
        g = r.rand() < grande; rh = r_halo * (1.6 if g else 1.0)
        x0, x1, y0, y1 = int(max(0, x - rh - 1)), int(min(W, x + rh + 2)), int(max(0, y - rh - 1)), int(min(H, y + rh + 2))
        ly, lx = np.mgrid[y0:y1, x0:x1]; d = np.hypot(lx + .5 - x, ly + .5 - y)
        k = np.clip(1 - d / rh, 0, 1) ** 2 * f_halo
        a = F.img[y0:y1, x0:x1]; b = _c(halo_c)
        F.img[y0:y1, x0:x1] = a + (255 - a) * (b / 255) * k[..., None]
        F.px(x, y, nucleo)
        if g:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): F.px(x + dx, y + dy, nucleo, 0.6)


# ---------- plataformas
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


def sombra_suelo(F, cx, cy, rx, ry, f=0.6, c=None):
    m = elipse(cx + 6, cy + 5, rx + 7, ry + 5)
    k = np.clip(1 - np.hypot((XX + .5 - cx - 6) / (rx + 7), (YY + .5 - cy - 5) / (ry + 5)), 0, 1) ** 0.5
    if c is None: F.img[m] *= (1 - (1 - f) * k[m])[:, None]
    else: F.mezcla(m, c, (1 - f) * k)
    return m


def tinta(F, m, c="#17121f"):
    ext = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
    F.plano(ext, c)


def perfil_tapa(F, tapa, canto, c):
    """La tapa, donde tapa al canto, con su tono más oscuro (línea de labio)."""
    F.plano(tapa & np.roll(canto, -1, axis=0), c)


def borde_claro(F, tapa, ny, c, f=1.0):
    """Luz de contorno en el borde de atrás de la tapa: separa la plataforma (y al villano) del fondo."""
    b = tapa & ~np.roll(tapa, 1, axis=0) & (ny < 0.2)
    b |= tapa & ~np.roll(tapa, 1, axis=1) & (ny < 0.0)
    F.mezcla(b, c, f)
    b2 = tapa & ~np.roll(tapa, 2, axis=0) & ~b & (ny < -0.2)
    F.mezcla(b2, c, f * 0.45)


VIL_ZONA = lambda x, y: (x - 232) ** 2 / 80 ** 2 + (y - 120) ** 2 / 70 ** 2 < 1      # detrás del villano
MAGO_ZONA = lambda x, y: x < 150 and y > 160                                            # tapado por el mago
V = None                                    # versión vertical (src/arte/fondos_v.py): pinta lo suyo en estos ganchos


def _gancho(F, donde, loc):
    return None if V is None else V(F, donde, loc)


# ---------- F1: la pradera al atardecer (villanos 1-10)
def f1():
    F = Fondo()
    SOL = (84, 90)
    d_sol = np.hypot((XX - SOL[0]) / 1.6, YY - SOL[1])
    cielo(F, rampa("#2c2c66", "#47367c", "#73448c", "#a4508e", "#d4628a", "#f07e76", "#fba066", "#ffc472", "#ffe09a", n=14),
          np.clip(0.05 + 0.82 * (YY / HZ) ** 1.15 + 0.28 * np.exp(-(d_sol / 90) ** 2) - 0.08 * XX / W, 0, 1))
    estrellas(F, 22, 11, ["#a090c8", "#c8b8e8"], 30, evita=lambda x, y: x < 110)
    # cirros altos, encendidos por debajo
    r = np.random.RandomState(12)
    for (cx, cy, rx, ry) in [(150, 22, 70, 2.2), (60, 34, 50, 1.8), (250, 30, 60, 2.0), (200, 12, 40, 1.5), (300, 46, 40, 1.6)]:
        m = elipse(cx + ondas(YY, int(cx), [(4, 7)]), cy, rx, ry) & (ruido2(int(cx), (0.6, 5)) > 0.35)
        F.pinta(m, rampa("#8a4c90", "#c0608e", "#f08a86", "#ffc09a", n=5), 0.3 + 0.6 * (YY - cy + ry) / (2 * ry) + 0.25 * (cx < 160), 0.8)
    # sol y su resplandor
    halo(F, SOL[0], SOL[1], 120, "#ff9a5a", 0.35, 1.6)
    halo(F, SOL[0], SOL[1], 40, "#fff0b0", 0.55, 2.0)
    F.plano(elipse(*SOL, 11, 11), "#fff6d8"); F.plano(elipse(*SOL, 11, 11) & ~elipse(SOL[0] - 1, SOL[1] - 1, 10, 10), "#ffe6a0")
    # cúmulos con panza dorada: luz del sol que se pone, desde abajo a la izquierda
    nub = rampa("#5c3a7a", "#7e4686", "#a6548a", "#d06a88", "#f08e84", "#ffb88a", "#ffdcaa", "#fff2d0", n=8)
    for (x0, x1, yb, alto, s, o) in [(96, 214, 62, 22, 1, 0.0), (-12, 70, 50, 15, 2, 0.05), (222, 334, 54, 18, 3, 0.1),
                                     (168, 250, 92, 9, 4, 0.12), (-10, 52, 80, 8, 5, -0.05), (120, 176, 84, 6, 8, -0.05), (262, 330, 100, 8, 6, 0.12)]:
        racimo(F, cumulo(x0, x1, yb, alto, s), nub, s + 10, L=(-0.75, 0.25), base=yb, oscura=o, glob=0.25,
               borde_luz=("#fff0c8", 0.55), ruido=0.06)
    # montañas lejanas, lavanda por la distancia, con nieve rosada
    cordillera(F, [(-10, 100), (30, 86), (70, 98), (118, 78), (160, 96), (200, 88), (240, 102), (290, 84), (330, 98)],
               [(2.5, 23), (1.2, 9)], 7, rampa("#6a5a9c", "#8068a8", "#9c78b0", "#b888b4", n=6), 0.65, 0.4, 0.55,
               nieve=rampa("#c89ac0", "#eab8c6", "#ffd8d0", "#fff0e0", n=4), nieve_alto=7, bruma=("#e898a0", 0.6))
    # colinas medias con bosquecillos
    xs = np.arange(W, dtype=float)
    m2, h2 = cordillera(F, [(-10, 118), (60, 112), (130, 120), (190, 114), (260, 116), (330, 110)], [(2, 41), (0.8, 13)], 9,
                        rampa("#4a5a6a", "#56706a", "#6a8668", "#86a06a", "#a8b46e", n=7), 0.75, 0.35, 0.35, bruma=("#c08a90", 0.25))
    for (x, ry_, s) in [(22, 9, 1), (36, 7, 2), (150, 7, 3), (164, 6, 4), (186, 5, 13), (294, 10, 5), (310, 8, 6), (276, 6, 7)]:
        yb = h2[int(x)] + 2
        F.plano((np.abs(XX + .5 - x) < 1.2) & (YY > yb - ry_) & (YY < yb + 1), "#3a3040")
        racimo(F, copa_bolas(x, yb - ry_ - 2, ry_ * 0.9, ry_, s, (2.2, 3.6)), rampa("#3c4a5e", "#4c6262", "#628062", "#86a068", "#b4b874", "#e0c080", n=7),
               s + 50, L=(-0.8, -0.3), hojas=0.15, ruido=0.08)
    yv = np.arange(H, dtype=float)
    # la pradera
    borde = 124 + ondas(xs, 21, [(1.2, 50), (0.6, 17)])
    suelo = YY >= borde[XX.astype(int)]
    prof = np.clip((YY - 124) / (H - 124), 0, 1)
    sol_suelo = np.exp(-(((XX - 40) / 220) ** 2)) * (1 - prof) ** 0.6
    t = 0.38 + 0.4 * sol_suelo - 0.15 * prof + 0.3 * (fractal(22) - 0.5) + 0.18 * (ruido2(23, 1.0) - 0.5)
    pasto = rampa("#28403e", "#2e5040", "#3a6442", "#4a7844", "#5e8c44", "#7a9e48", "#9cb04e", "#c2be5a", "#e6c868", n=10)
    F.pinta(suelo, pasto, t, 0.8)
    # la laguna, con el cielo y el sol reflejados
    ang_ = np.arctan2(YY + .5 - 138, (XX + .5 - 96) / 8)
    rio = suelo & (((XX + .5 - 96) / 58) ** 2 + ((YY + .5 - 138) / 7) ** 2 <= 1 + 0.12 * ondas(XX, 3, [(1, 23), (0.5, 7)]))
    onda = np.sin(YY * 2.1 + ondas(XX, 4, [(2.5, 11), (1, 5)])) > 0.55
    F.pinta(rio, rampa("#6c4a8a", "#a85a90", "#e07a88", "#fca878", "#ffd894", "#fff2c8", n=7),
            0.35 + 0.35 * (YY - 131) / 14 + 0.25 * onda + 0.45 * np.exp(-((XX - SOL[0]) / 7) ** 2) * onda, 0.8)
    F.plano(rio & ~np.roll(rio, 1, axis=0), "#3c5a48"); F.plano(rio & ~np.roll(rio, -1, axis=0), "#fff0c8")
    contorno_color(F, rio, "#2e4a40", "todo")
    # camino de tierra que se pierde hacia el horizonte, entre las dos plataformas
    cam_c = 186 - 0.5 * (yv - 130) + 10 * np.sin(yv / 30)
    cam_w = 1 + 0.22 * (yv - 128)
    cam = suelo & (np.abs(XX + .5 - cam_c[YY.astype(int)]) < cam_w[YY.astype(int)] * (1 + 0.15 * ondas(YY, 5, [(1, 7)]))) & (YY > 134)
    c_ = _gancho(F, "camino", locals())
    if c_ is not None: cam = c_
    F.pinta(cam, rampa("#6a4a4a", "#8a6050", "#a87a5c", "#c8986a", "#e2b87c", n=6),
            0.55 - 0.3 * (XX - cam_c[YY.astype(int)]) / np.maximum(cam_w[YY.astype(int)], 1) + 0.25 * (ruido2(24, 0.9) - 0.5) + 0.2 * (1 - prof), 0.7)
    for _ in range(60):                                       # piedrecitas del camino
        y = r.uniform(140, 288); x = cam_c[int(y)] + r.uniform(-1, 1) * cam_w[int(y)]
        F.px(x, y, "#5a3e42"); F.px(x - 1, y - 1, "#f0c890", 0.7)
    # matorrales y rocas
    for (x, y, rx_, ry_, s) in [(14, 150, 16, 10, 31), (112, 146, 12, 7, 32), (300, 156, 18, 11, 33), (160, 214, 14, 9, 34), (304, 240, 18, 12, 35)]:
        b = copa_bolas(x, y - ry_ * 0.6, rx_, ry_ * 0.8, s, (2.5, 4.5) if y < 200 else (3.5, 6))
        racimo(F, b, rampa("#22383a", "#2c4c3c", "#3c6440", "#548046", "#74984a", "#a2b456", "#d6c466", n=8), s, L=(-0.85, -0.4),
               hojas=0.22, base=y, borde_luz=("#ffd27a", 0.6))
    for (x, y, rx_, ry_, s) in [(124, 158, 7, 5, 41), (262, 210, 10, 6, 42), (178, 270, 12, 7, 43), (6, 200, 8, 5, 44)]:
        roca(F, x, y, rx_, ry_, rampa("#3e3a54", "#56506a", "#76687c", "#9c8288", "#c8a092", n=6), s,
             musgo=rampa("#4a6a3e", "#6a8a44", "#9aac52", n=3))
    # árbol grande a la izquierda, a contraluz con borde dorado
    corteza = rampa("#2a2030", "#3e2c38", "#58403e", "#7a5848", "#a07656", "#c49468", n=6)
    tronco(F, 16, 40, 162, 5, 8.5, corteza, 3, 0.5, raices=6)
    for (x0_, y0_, dx_, dy_, w_) in [(19, 74, 1.0, -0.8, 2.6), (12, 60, -1.0, -0.9, 2.2)]:     # ramas que se pierden en la copa
        for k in range(22):
            F.plano(elipse(x0_ + dx_ * k, y0_ + dy_ * k, w_ * (1 - k / 30), w_ * (1 - k / 30)), corteza[2 if k % 5 else 3])
    F.capas["copas"] = racimo(F, copa_bolas(26, 30, 46, 36, 61, (4, 8), 1.7), rampa("#1e3040", "#26443e", "#325a40", "#447244", "#5c8a46", "#7ca24a", "#a6b456", "#d8c264", "#ffd878", n=9),
           62, hojas=0.22, borde_luz=("#ffc870", 0.6), glob=0.3, oscura=0.08)
    # hierba, flores y polen
    luz_h = lambda x, y: 0.45 + 0.5 * math.exp(-((x - 40) / 200) ** 2) * max(0, 1 - (y - 124) / (H - 124)) ** 0.4
    hierba(F, suelo & ~rio & ~cam, rampa("#22383a", "#34583e", "#4e7a42", "#76a04a", "#b4c05c", "#f2d478", n=6), 24, 1500, (3, 8), 126,
           corros=0.35 + 0.65 * ruido2(26, 6), luz=luz_h)
    flores(F, suelo & ~rio & ~cam, [("#ff8ab0", "#ffe08a"), ("#ffd84a", "#e07a2a"), ("#f8f4ee", "#ffd84a"), ("#8ab6ff", "#f8f4ee"), ("#e46a8a", "#ffd0a0")],
           25, 380, 130, evita=lambda x, y: VIL_ZONA(x, y) and y < VILLANO[1] + 4)
    _gancho(F, "delante", locals())
    suaviza(F, f=0.6, bruma=("#e8a090", 0.12))
    chispas(F, 70, 27, YY < 280, "#fff2b0", "#ffcc70", 2.5, 0.35, evita=VIL_ZONA, grande=0.1)
    # plataformas: montículos de hierba con canto de tierra
    for (cx, cy, rx, ry), gro, s in [(VILLANO, 8, 31), (MAGO, 10, 32)]:
        sombra_suelo(F, cx, cy, rx, ry, 0.55, "#1e2a3a")
        tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, gro, s)
        tc = 0.6 - 0.25 * nx - 0.3 * ny + 0.22 * (ruido2(s, 1.6) - 0.5)
        F.pinta(tapa, rampa("#2c4a3e", "#3a6040", "#4e7844", "#689046", "#86a44c", "#a8b656", "#ccc462", n=7), tc)
        cant = 0.55 - 0.32 * nx - 0.05 * (YY - cy - ry * np.sqrt(np.clip(1 - nx * nx, 0, 1)))
        cant = cant - 0.25 * (ondas(XX, s + 1, [(1, 7), (0.6, 3)]) > 0.9) + 0.15 * (ruido2(s + 4, 0.8) > 0.75)
        F.pinta(canto, rampa("#3a2430", "#54303a", "#70423e", "#8e5a46", "#ae7652", n=6), cant)
        perfil_tapa(F, tapa, canto, "#2c4a3e")
        rr = np.random.RandomState(s + 2)                          # flecos de hierba que cuelgan sobre el canto
        for _ in range(int(rx * 1.2)):
            a = rr.uniform(0.05, math.pi - 0.05); x = cx + rx * math.cos(a) * 0.98; y = cy + ry * math.sin(a)
            for k in range(rr.randint(1, 4)): F.px(x, y + k, "#3a6040" if k else "#5a8044")
        hierba(F, tapa, rampa("#2c4a3e", "#4e7844", "#86a44c", "#ccc462", "#f4d888", n=5), s + 3, rx * 5, (2, 4), cy - ry,
               luz=lambda x, y: 0.75)
        borde_claro(F, tapa, ny, "#f8e0a0", 0.85)
        if (cx, cy) == MAGO[:2]:
            flores(F, tapa, [("#ff8ab0", "#ffe08a"), ("#f8f4ee", "#ffd84a")], s + 5, 30, cy - ry)
        tinta(F, tapa | canto, "#1e1828")
    _gancho(F, "fin", locals())
    return F


# ---------- F2: el bosque viejo al anochecer (villanos 11-25)
def f2():
    F = Fondo()
    cielo(F, rampa("#24306a", "#3a3e7e", "#5c4a8a", "#8c5a8e", "#c4708a", "#f0967a", "#ffc47e", "#ffe2a4", n=12),
          np.clip(0.08 + 0.85 * (YY / 132) ** 1.3 + 0.25 * np.exp(-(((XX - 70) / 90) ** 2 + ((YY - 110) / 50) ** 2)) - 0.1 * XX / W, 0, 1))
    estrellas(F, 14, 31, ["#b0a8e0", "#d8d0f0"], 40, evita=lambda x, y: x > 150)
    astro(F, 92, 30, 7, rampa("#b8b0d0", "#dcd4e8", "#f4f0f8", "#ffffff", n=4), 5, 0.15)
    halo(F, 92, 30, 30, "#c8c0f0", 0.35)
    # tres capas de bosque lejano, cada una más cerca, más oscura y más verde
    for capa, (yb, hmin, hmax, ramp, sem, bru) in enumerate([
            (122, 34, 52, rampa("#6c6a9a", "#7e7aa6", "#948cb0", "#b0a0b8", n=5), 101, 0.0),
            (128, 26, 46, rampa("#4a5a80", "#566c88", "#68828c", "#86988e", n=5), 102, 0.0),
            (134, 18, 34, rampa("#2e4a5e", "#365c62", "#447066", "#5a866a", "#78986c", n=6), 103, 0.0)]):
        r = np.random.RandomState(sem); x = -8
        while x < W + 8:
            h = r.uniform(hmin, hmax); w = h * r.uniform(0.22, 0.32)
            if r.rand() < 0.6:                                    # abeto: pisos de ramas
                for k in range(5):
                    y0 = yb - h + k * h / 5.5; ww = w * (0.35 + 0.65 * (k + 1) / 5)
                    m = (YY >= y0) & (YY <= y0 + h / 4.2) & (np.abs(XX + .5 - x) <= ww * (YY - y0 + 1) / (h / 4.2 + 1))
                    F.pinta(m, ramp, 0.55 - 0.5 * (XX - x) / max(1, ww) + 0.1 * capa - 0.15 * (YY - y0) / (h / 4.2), 0.6)
                F.pinta((np.abs(XX + .5 - x) < 1 + capa * 0.4) & (YY > yb - h * 0.2) & (YY < yb), ramp, 0.2)
            else:                                                 # árbol de copa redonda
                F.pinta((np.abs(XX + .5 - x) < 1 + capa * 0.5) & (YY > yb - h * 0.5) & (YY < yb), ramp, 0.25)
                racimo(F, copa_bolas(x, yb - h * 0.65, w * 1.3, h * 0.32, sem + int(x) + 400, (2 + capa, 3.5 + capa)), ramp, sem + int(x),
                       hojas=0.15, ruido=0.08)
            x += w * r.uniform(1.2, 2.0)
        F.mezcla(YY > yb - 30, "#a898c0", np.clip((YY - (yb - 30)) / 34, 0, 1) ** 1.5 * (0.45 - 0.12 * capa))   # neblina al pie
    # haces de luz del ocaso que entran por el claro
    rayos(F, 20, -30, [(58, 4.5), (66, 3), (74, 5), (83, 2.5)], "#ffd890", 0.32, 330)
    # troncos medios, con musgo y corteza
    corteza = rampa("#2a2236", "#3a2c3c", "#4e3a40", "#664c48", "#806050", "#9c785c", n=6)
    musgo = rampa("#2e5240", "#3e6a44", "#5a8848", "#84a454", n=4)
    musgo_t = rampa("#2a4a3e", "#36603e", "#4c7a44", "#6c9450", n=4)
    for (x, w0, w1, s) in [(126, 3.5, 5.5, 2), (196, 4, 6, 3), (70, 7, 11, 1), (268, 7, 11, 4), (312, 9, 13, 5), (8, 8, 12, 6)]:
        tronco(F, x, 0, 142, w0, w1, corteza, s + 200, 0.5, musgo=musgo_t, raices=7)
        F.luz((np.abs(XX + .5 - x + w0 * 0.8 + ondas(YY, s + 200, [(1.2, 300), (0.4, 70)])) < 1) & (YY < 142) & (YY > 30), "#ffb070", 0.3)
    # copas que cierran el cielo, con el claro arriba a la izquierda
    hoja = rampa("#16243a", "#1a343e", "#224640", "#2c5a42", "#3a7044", "#4e8646", "#6c9c4c", "#94b456", "#c4c866", n=9)
    for (cx, cy, rx, ry, s) in [(190, 2, 80, 26, 1), (292, 8, 60, 34, 2), (244, 36, 38, 16, 3), (150, 24, 30, 14, 4),
                                (-4, 24, 34, 44, 5), (330, 64, 26, 30, 6), (120, 0, 44, 14, 7), (36, -4, 30, 12, 8), (70, 10, 16, 10, 9)]:
        m_ = racimo(F, copa_bolas(cx, cy, rx, ry, s + 300, (4, 8), 1.6), hoja, s + 310, hojas=0.25, borde_luz=("#ffc878", 0.5),
                    glob=0.3, oscura=0.05)
        if not (150 <= cx <= 310):                                      # las de detrás del villano no se mecen
            F.capas["copas"] = F.capas.get("copas", np.zeros((H, W), bool)) | m_
    # el suelo: musgo, hojarasca y charcos de luz
    xs = np.arange(W, dtype=float); borde = 134 + ondas(xs, 41, [(1.5, 60)])
    suelo = YY >= borde[XX.astype(int)]
    prof = np.clip((YY - 134) / (H - 134), 0, 1)
    charco = np.exp(-(((XX - 110) / 70) ** 2 + ((YY - 196) / 34) ** 2)) * 0.9 + np.exp(-(((XX - 40) / 40) ** 2 + ((YY - 150) / 14) ** 2)) * 0.6
    t = 0.42 - 0.12 * prof + 0.35 * charco + 0.3 * (fractal(42) - 0.5) + 0.15 * (ruido2(43, 1.0) - 0.5)
    F.pinta(suelo, rampa("#1e2a3a", "#24383c", "#2c4a3e", "#386040", "#4a7644", "#628c48", "#80a24e", "#a6b85a", "#d0c46a", n=10), t, 0.8)
    hoj = suelo & (ruido2(44, 1.2) > 0.6) & (ruido2(45, 5) > 0.7)
    F.pinta(hoj, rampa("#5a2a30", "#8a3e30", "#b85e34", "#dc8a40", "#f0b860", n=5), 0.3 + 0.6 * charco + 0.3 * (ruido2(46, 0.7) - 0.5), 0.7)
    # sendero
    yv = np.arange(H, dtype=float)
    cam_c = 150 - 0.3 * (yv - 136) + 14 * np.sin(yv / 26)
    cam_w = 1 + 0.16 * (yv - 134)
    cam = suelo & (np.abs(XX + .5 - cam_c[YY.astype(int)]) < cam_w[YY.astype(int)] * (1 + 0.2 * ondas(YY, 5, [(1, 7)]))) & (YY > 138)
    c_ = _gancho(F, "camino", locals())
    if c_ is not None: cam = c_
    F.pinta(cam, rampa("#3a2c3a", "#54403e", "#705646", "#8e6e50", "#b08c60", n=5), 0.4 + 0.45 * charco + 0.25 * (ruido2(47, 0.9) - 0.5), 0.7)
    # rocas, matorrales, helechos, setas
    for (x, y, rx_, ry_, s) in [(30, 170, 10, 6, 51), (176, 156, 7, 4, 52), (300, 230, 14, 8, 53), (186, 262, 10, 6, 54)]:
        roca(F, x, y, rx_, ry_, rampa("#2a2a44", "#3c3c56", "#545868", "#707a74", "#94987c", n=5), s, musgo=musgo)
    for (x, y, rx_, ry_, s) in [(296, 156, 20, 12, 61), (10, 214, 16, 12, 62), (120, 152, 12, 7, 63)]:
        racimo(F, copa_bolas(x, y - ry_ * 0.6, rx_, ry_ * 0.8, s, (3, 5.5)), hoja, s, hojas=0.25, base=y, borde_luz=("#ffc878", 0.45))
    for (x, y, e, s) in [(150, 214, 1.4, 81), (156, 216, 1.0, 82), (140, 210, 0.8, 83), (298, 250, 1.6, 84), (306, 252, 1.1, 85), (44, 176, 1.0, 86)]:
        seta(F, x, y, e, rampa("#1e6a72", "#2a90a0", "#4ac0c8", "#8ae8e0", "#d4fff4", n=5), rampa("#9a9cae", "#c8ccd4", "#eef0f0", n=3), s,
             brilla=("#7af0e0", 9 * e), motas="#e8fff8")
    hierba(F, suelo & ~cam, rampa("#1e2e3a", "#2a4a3e", "#3e6a44", "#5e8c4a", "#94b056", "#d0c86a", n=6), 46, 900, (3, 7), 134,
           corros=0.25 + 0.6 * ruido2(48, 6), luz=lambda x, y: 0.35 + 0.65 * min(1, math.exp(-(((x - 110) / 70) ** 2 + ((y - 196) / 34) ** 2)) * 0.9 + 0.2))
    flores(F, suelo & ~cam, [("#9ab0ff", "#e8eeff"), ("#c090ff", "#f0e0ff"), ("#f8f4ee", "#ffe080")], 49, 70, 138,
           evita=lambda x, y: VIL_ZONA(x, y) and y < VILLANO[1] + 4)
    helecho_r = rampa("#142a30", "#2a5a3a", "#44803e", "#68a046", "#9cc254", "#d4dc6a", n=6)
    for (x, y, e, s) in [(160, 202, 1.1, 71), (16, 166, 1.0, 72), (292, 280, 1.7, 73), (176, 288, 1.5, 74), (308, 190, 1.2, 75), (100, 168, 0.8, 76)]:
        helecho(F, x, y, e, helecho_r, s)
    _gancho(F, "delante", locals())
    suaviza(F, f=0.6, bruma=("#8a8ab0", 0.12))
    chispas(F, 60, 87, YY < 270, "#f4ffb0", "#c8f060", 4.0, 0.45, evita=VIL_ZONA, grande=0.2)
    # plataforma del villano: un tocón grande cortado a ras, con anillos, musgo y setas
    cx, cy, rx, ry = VILLANO
    sombra_suelo(F, cx, cy, rx, ry, 0.5, "#14182a")
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 12, 51, irr=0.03)
    rr = np.hypot(nx, ny) + 0.03 * ondas(np.arctan2(ny, nx) * 8, 52, [(1, 3.3)])
    tc = 0.62 - 0.2 * nx - 0.3 * ny + 0.08 * (ruido2(53, 1.2) - 0.5) + 0.06 * np.sin(rr * 26)
    F.pinta(tapa, rampa("#4a2e36", "#62403e", "#7c5446", "#966a4e", "#ae7e58", "#c49464", "#d8ac74", n=8), tc - 0.06, 0.5)
    linea = np.abs(((rr * 5.2) % 1) - 0.5) < 0.09
    F.mezcla(tapa & linea & (rr < 0.86) & (rr > 0.08), "#4e3036", 0.65)
    F.mezcla(tapa & np.roll(linea, 1, axis=0) & ~linea & (rr < 0.86) & (rr > 0.08) & (ny < 0), "#e0b880", 0.35)
    F.pinta(tapa & (rr > 0.88), rampa("#2e2232", "#46323a", "#604640", "#7c5c4a", n=4), 0.65 - 0.4 * nx - 0.4 * ny)   # anillo de corteza
    for a in (0.5, 2.6, 4.2):                                 # grietas de secado
        g = tapa & (np.abs(np.arctan2(ny, nx) - a + 0.08 * np.sin(rr * 20)) < 0.035) & (rr > 0.2) & (rr < 0.86)
        F.plano(g, "#4a3034"); F.plano(np.roll(g, 1, axis=1) & ~g & tapa, "#f0d498")
    cortez = 0.55 - 0.35 * nx - 0.3 * (np.sin(XX * 1.1 + 0.6 * ondas(YY, 54, [(1.5, 9)]) + 2 * ruido2(54, (3, 0.6))) > 0.5)
    F.pinta(canto, rampa("#20182a", "#2e2232", "#46323a", "#604640", "#7c5c4a", "#9a7656", n=6), cortez)
    musg = (tapa | canto) & (rr > 0.84) & (ruido2(55, 2.2) > 0.58) & ((YY > cy) | (nx < -0.5))
    F.pinta(musg, musgo, 0.65 - 0.3 * nx - 0.3 * ny)
    perfil_tapa(F, tapa & ~musg, canto, "#4a3034")
    borde_claro(F, tapa, ny, "#ffe2a0", 0.8)
    tinta(F, tapa | canto, "#1a1424")
    for (x, y, e, s) in [(cx - 66, cy + 14, 1.2, 88), (cx - 60, cy + 16, 0.8, 89), (cx + 66, cy + 12, 1.0, 90)]:
        seta(F, x, y, e, rampa("#1e6a72", "#2a90a0", "#4ac0c8", "#8ae8e0", "#d4fff4", n=5), rampa("#9a9cae", "#c8ccd4", "#eef0f0", n=3), s,
             brilla=("#7af0e0", 8 * e), motas="#e8fff8")
    # la del mago: un montículo de musgo con raíces
    cx, cy, rx, ry = MAGO
    sombra_suelo(F, cx, cy, rx, ry, 0.5, "#14182a")
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 10, 56)
    F.pinta(tapa, rampa("#24403e", "#2e5640", "#3e6c44", "#548448", "#6e9a4e", "#90b058", "#b8c466", n=7),
            0.58 - 0.22 * nx - 0.32 * ny + 0.25 * (ruido2(57, 1.4) - 0.5))
    F.pinta(canto, rampa("#20182a", "#34283a", "#4c3a40", "#665048", n=4), 0.5 - 0.3 * nx + 0.2 * (ruido2(59, 0.8) > 0.7))
    for a0 in (0.4, 1.2, 2.3):
        x, y = cx + rx * math.cos(a0), cy + ry * math.sin(a0) - 2
        for k in range(12):
            F.px(x + k * math.cos(a0) * 1.2, y + k * 0.5, "#7c5c4a"); F.px(x + k * math.cos(a0) * 1.2, y + k * 0.5 + 1, "#2e2232")
    perfil_tapa(F, tapa, canto, "#24403e")
    hierba(F, tapa, rampa("#24403e", "#3e6c44", "#6e9a4e", "#b8c466", n=4), 58, 380, (2, 4), cy - ry, luz=lambda x, y: 0.8)
    borde_claro(F, tapa, ny, "#e8e0a0", 0.6)
    tinta(F, tapa | canto, "#1a1424")
    _gancho(F, "fin", locals())
    return F


def pino(F, x, yb, h, w, ramp, nieve, sem):
    """Abeto nevado: pisos de ramas caídas con la nieve encima, luz por la izquierda."""
    r = np.random.RandomState(sem); pisos = max(3, int(h / 6))
    F.pinta((np.abs(XX + .5 - x) < max(1, w * 0.12)) & (YY > yb - 4) & (YY <= yb), ramp, 0.15)
    for k in range(pisos):
        y0 = yb - h + k * h / (pisos + 0.6); alto = h / pisos * 1.5; ww = w * (0.3 + 0.7 * (k + 1) / pisos)
        u = np.clip((YY + .5 - y0) / alto, -1, 2)
        borde = ww * np.abs(u) ** 0.85 * (1 + 0.12 * np.sin(XX * 1.7 + k + sem))
        m = (u >= 0) & (u <= 1) & (np.abs(XX + .5 - x) <= borde)
        F.pinta(m, ramp, 0.55 - 0.5 * (XX + .5 - x) / max(1, ww) - 0.25 * u, 0.6)
        cap = m & (u < 0.55 + 0.15 * np.sin(XX * 2.1 + sem + k)) & ((XX + .5 - x) < ww * 0.55)
        cap &= (np.roll(~m, 1, axis=0) | np.roll(~m, 2, axis=0) | (u < 0.35))
        F.pinta(cap, nieve, 0.7 - 0.5 * (XX + .5 - x) / max(1, ww), 0.5)


def f3(fase=None):
    """fase (0..5): solo ondula la aurora (la parte de la izquierda), para animarla fundiendo fotogramas."""
    F = Fondo()
    cielo(F, rampa("#0c1440", "#14205a", "#1c3070", "#244684", "#2e6090", "#3c7c9a", "#58989e", "#80b4a6", n=12),
          np.clip(0.04 + 0.85 * (YY / 130) ** 1.25 - 0.06 * XX / W, 0, 1))
    # vía láctea: una banda en diagonal de bruma y estrellas apretadas
    via = np.exp(-(((YY - 10 - 0.42 * XX) * 0.9) / 16) ** 2) * (0.6 + 0.6 * ruido2(60, 3))
    F.luz(via > 0.03, "#7a8ad0", via * 0.35)
    F.luz(via > 0.03, "#d0a0e0", via * ruido2(61, 1.5) * 0.18)
    estrellas(F, 260, 62, ["#ffffff", "#c8d8ff", "#ffe8c8", "#a0b8f0"], 120, zona=via > 0.35, cruz=0.04)
    estrellas(F, 110, 63, ["#ffffff", "#c8d8ff", "#a0b8f0", "#7a90d0"], 110, cruz=0.12)
    # aurora: cortinas con rayos verticales, verde abajo y magenta arriba; más intensa a la izquierda
    ph = 0.0 if fase is None else 2 * math.pi * fase / 6
    wa = np.clip(1 - XX / 200, 0, 1) ** 1.5 * (fase is not None)               # solo se mueve a la izquierda, lejos del villano
    cint = 46 + ondas(XX, 61, [(12, 170), (5, 53)]) + 0.12 * XX + wa * 2.5 * (np.sin(XX / 37 + ph) - np.sin(XX / 37))
    fila = 0.55 + 0.45 * np.sin(XX * 0.55 + ondas(XX, 62, [(3, 37)]) + wa * 1.1 * np.sin(ph + XX / 60)) ** 2 * (0.6 + 0.4 * ruido2(64, (0.5, 3)))
    caida = np.clip(1.15 - XX / 270, 0.15, 1)
    abajo = np.exp(-((YY - cint) / 7) ** 2 * (YY > cint)) * (YY <= cint + 30)
    cuerpo = np.where(YY < cint, np.exp(-((cint - YY) / 26) ** 2), abajo)
    aur = cuerpo * fila * caida
    F.luz(aur > 0.02, "#40f0a0", aur * 0.7)
    F.luz((aur > 0.02) & (YY < cint), "#c060d0", np.clip((cint - YY) / 30, 0, 1) * aur * 0.6)
    F.luz((aur > 0.3) & (np.abs(YY - cint) < 2), "#c8ffe0", aur * 0.6)
    cint2 = 28 + ondas(XX, 65, [(8, 120)]) + 0.2 * XX
    aur2 = np.exp(-((YY - cint2) / 10) ** 2) * (0.5 + 0.5 * np.sin(XX * 0.8) ** 2) * np.clip(0.9 - XX / 320, 0, 1) * 0.5
    F.luz(aur2 > 0.02, "#60d0f0", aur2 * 0.6)
    astro(F, 40, 26, 8, rampa("#a8b8d8", "#c8d4ec", "#e4ecf8", "#ffffff", n=4), 6, 0.18, creciente=(-4, -2))
    halo(F, 40, 26, 34, "#a0c0ff", 0.3)
    # cordilleras nevadas: la lejana, pálida y teñida de aurora; la media, con más contraste
    roca_l = rampa("#3a5488", "#46649a", "#5676a8", "#6a8ab4", n=5)
    nieve_l = rampa("#7a9cc8", "#98b8dc", "#b8d4ec", "#d8ecf8", "#f0fcff", n=5)
    cordillera(F, [(-10, 96), (30, 72), (64, 88), (108, 50), (150, 80), (186, 70), (226, 92), (270, 74), (330, 90)], [(2.5, 23), (1.2, 9)],
               64, roca_l, 0.6, 0.3, 0.6, nieve=nieve_l, nieve_alto=22, bruma=("#7ab0c0", 0.55))
    F.luz(YY < 110, "#40f0a0", np.exp(-(((XX - 100) / 90) ** 2)) * 0.12 * (YY > 48))
    roca_m = rampa("#1e2c5a", "#28386a", "#34487a", "#425a88", "#526c94", n=5)
    nieve_m = rampa("#5a76b0", "#7896c8", "#9ab6dc", "#c0d8f0", "#e8f6ff", n=5)
    cordillera(F, [(-10, 110), (40, 96), (90, 112), (140, 100), (180, 114), (230, 104), (290, 110), (330, 100)], [(2, 31), (1, 11)],
               66, roca_m, 0.6, 0.3, 0.6, nieve=nieve_m, nieve_alto=12, bruma=("#5a86b0", 0.5))
    # lago helado en el valle, con la aurora reflejada
    xs = np.arange(W, dtype=float); borde = 126 + ondas(xs, 66, [(1.6, 70)])
    suelo = YY >= borde[XX.astype(int)]
    lago = suelo & (((XX + .5 - 116) / 92) ** 2 + ((YY + .5 - 136) / 8) ** 2 <= 1 + 0.15 * ondas(XX, 67, [(1, 31), (0.5, 9)]))
    refl = np.exp(-(((XX - 90) / 60) ** 2)) * (0.6 + 0.4 * np.sin(XX * 0.55) ** 2)
    F.pinta(lago, rampa("#1c2c5c", "#24447a", "#2e5e8c", "#3c8098", "#56a8a8", "#90e0c0", n=6),
            0.3 + 0.5 * refl + 0.12 * (np.sin(XX * 0.3 + YY * 3) > 0.7) - 0.15 * (YY - 128) / 16, 0.8)
    grieta = lago & (np.abs(np.sin(XX * 0.21 + ondas(YY, 68, [(3, 13)]) + YY * 0.9)) < 0.06)
    F.plano(grieta, "#c8f0ff")
    F.plano(lago & ~np.roll(lago, 1, axis=0), "#e8f8ff")
    contorno_color(F, lago, "#1a2c58", "todo")
    # campo de nieve: ventisqueros con la cresta iluminada y la sombra azul y violeta detrás
    prof = np.clip((YY - 126) / (H - 126), 0, 1)
    duna = ruido2(67, (5, 22)) * 0.7 + ruido2(68, (2.5, 9)) * 0.3
    gy = np.gradient(duna, axis=0) * 30 * (0.4 + prof) - np.gradient(duna, axis=1) * 10
    t = 0.66 - 0.3 * prof + np.clip(-gy, -0.3, 0.3) * 0.7 + 0.12 * (duna - 0.5) + 0.05 * (ruido2(69, 0.8) - 0.5)
    nieve = rampa("#2c3070", "#384686", "#46609c", "#587cb0", "#7096c4", "#8cb2d6", "#acccE4", "#cce2f0", "#eaf6ff", n=10)
    F.pinta(suelo & ~lago, nieve, t, 0.8)
    F.luz(suelo & ~lago, "#40f0a0", np.exp(-(((XX - 90) / 120) ** 2 + ((YY - 140) / 40) ** 2)) * 0.12)
    # pinares nevados a los lados
    pino_r = rampa("#0e1a34", "#142844", "#1c3a52", "#24505e", "#2e6268", n=5)
    pino_n = rampa("#6a8ac0", "#90b0d8", "#c0dcf0", "#f0fcff", n=4)
    r = np.random.RandomState(79); lejos = []
    for x in np.arange(-4, W + 4, 5.5):                         # linde de pinar al fondo, pequeño y azulado
        if 60 < x < 200 and r.rand() < 0.7: continue
        lejos.append((x + r.uniform(-2, 2), 127 + r.uniform(0, 3), r.uniform(7, 13), r.uniform(2.5, 4), int(x) + 100))
    for (x, yb, h, w, s) in sorted(lejos, key=lambda p: p[1]):
        pino(F, x, yb, h, w, rampa("#1e3466", "#284676", "#345a86", "#406a90", n=4), rampa("#7a9ccc", "#a8c8e4", "#d8ecf8", n=3), s)
    for (x, yb, h, w, s) in [(150, 132, 14, 5, 1), (162, 133, 18, 6, 2), (174, 132, 12, 4.5, 3), (254, 133, 14, 5, 4), (266, 134, 11, 4, 5),
                             (128, 134, 16, 6, 12), (6, 142, 40, 13, 6), (26, 138, 30, 10, 7), (44, 140, 22, 8, 8), (60, 136, 15, 6, 13),
                             (282, 140, 30, 10, 9), (304, 146, 46, 15, 10), (320, 138, 32, 11, 11)]:
        pino(F, x, yb, h, w, pino_r, pino_n, s)
    pino(F, 10, 172, 104, 24, pino_r, pino_n, 14)
    for (x, y, e, s) in [(296, 274, 2.4, 91), (190, 240, 1.5, 92), (112, 154, 0.8, 93), (306, 280, 1.4, 94)]:
        cristales(F, x, y, e, rampa("#1e3c8a", "#2a64b0", "#40a0d8", "#7ad8f0", "#d0fcff", n=5), s, brillo="#60c8ff")
    for (x, y, rx_, ry_, s) in [(186, 150, 8, 4, 71), (30, 178, 10, 6, 72), (300, 222, 16, 9, 73), (176, 270, 16, 9, 74), (124, 158, 6, 3, 75), (250, 250, 9, 5, 76)]:
        roca(F, x, y, rx_, ry_, rampa("#1c2048", "#2a3060", "#3c4676", "#566290", "#7a86aa", n=5), s, nieve=pino_n, contorno="#161a40")
    # destellos de escarcha y huellas de algún bicho
    r = np.random.RandomState(73)
    for _ in range(120):
        x, y = r.uniform(0, W), r.uniform(134, 288)
        if not suelo[int(y), int(x)] or lago[int(y), int(x)] or VIL_ZONA(x, y): continue
        F.px(x, y, "#ffffff" if r.rand() < 0.5 else "#bfe8ff")
        if r.rand() < 0.15: F.px(x + 1, y, "#bfe8ff", 0.5); F.px(x - 1, y, "#bfe8ff", 0.5); F.px(x, y - 1, "#bfe8ff", 0.5)
    for k in range(9):
        x, y = 196 - k * 7 + 2 * (k % 2), 286 - k * 6
        F.plano(elipse(x, y, 1.6, 1), "#3c4c8a"); F.px(x - 1, y - 1, "#2c3070")
    _gancho(F, "delante", locals())
    suaviza(F, f=0.6, bruma=("#7aa0c8", 0.12))
    # plataformas: losa de roca con capa de nieve y canto de hielo con carámbanos
    for (cx, cy, rx, ry), gro, s in [(VILLANO, 9, 71), (MAGO, 11, 72)]:
        sombra_suelo(F, cx, cy, rx, ry, 0.55, "#24286a")
        tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, gro, s, irr=0.05)
        tc = 0.58 - 0.22 * nx - 0.3 * ny + 0.18 * (ruido2(s, 2.5) - 0.5)
        F.pinta(tapa, rampa("#3e5294", "#4c68a8", "#6080b8", "#7898c8", "#92b2d8", "#b0cce6", "#cce2f2", n=7), tc - 0.05)
        rc = tapa & (ruido2(s + 1, 2.2) > 0.72) & (np.hypot(nx, ny) > 0.55)
        F.pinta(rc, rampa("#283064", "#384478", "#4a5a8c", n=3), 0.6 - 0.4 * nx)
        fac = np.floor(XX / 9 + ondas(YY, s + 2, [(0.6, 7)]))
        hielo = 0.5 - 0.3 * nx + 0.2 * ((fac % 3) - 1) - 0.04 * (YY - cy - ry)
        F.pinta(canto, rampa("#1a3a7a", "#20589a", "#2a7cb4", "#40a2cc", "#6ac8e0", "#a8ecf4", n=6), hielo)
        F.plano(canto & (np.abs(((XX - cx) % 9) - 1) < 0.5) & (ruido2(s + 4, 0.7) > 0.5), "#d8f8ff")
        perfil_tapa(F, tapa, canto, "#465a9a")
        cuerpo = tapa | canto
        rr = np.random.RandomState(s + 3)                       # carámbanos colgando del canto
        bajo = np.zeros_like(cuerpo)
        for _ in range(int(rx / 3)):
            a = rr.uniform(0.15, math.pi - 0.15); x = cx + rx * math.cos(a) * 0.97
            ycol = np.where(cuerpo[:, int(x)])[0]
            if not len(ycol): continue
            y = ycol.max(); L = rr.randint(2, 8)
            for k in range(1, L + 1):
                ww = 1.3 * (1 - k / (L + 1))
                bajo |= (np.abs(XX + .5 - x) <= ww + 0.2) & (YY == y + k)
        F.pinta(bajo, rampa("#2a7cb4", "#6ac8e0", "#c8f4ff", n=3), 0.6 - 0.4 * (XX % 2))
        borde_claro(F, tapa, ny, "#ffffff", 0.85)
        tinta(F, cuerpo | bajo, "#141a3a")
    chispas(F, 140, 77, YY < 288, "#ffffff", "#c0e0ff", 2.0, 0.35, evita=lambda x, y: VIL_ZONA(x, y) and False, grande=0.25)
    _gancho(F, "fin", locals())
    return F


def muro(F, x0, x1, perfil, ybase, ramp, sem, alto=6, ancho=10, t0=0.6, luz_c=None):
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
    t = t0 - 0.3 * (XX - x0) / max(1, x1 - x0) + 0.2 * (hsh - 0.5) - 0.4 * junta + 0.2 * arista + 0.08 * (ruido2(sem, 0.8) - 0.5)
    F.pinta(m, ramp, t, 0.5)
    return m


def hiedra(F, m, sem, ramp, dens=0.55):
    """Hiedra que cuelga por la obra: manchas de hojas que bajan desde arriba."""
    caida = ruido2(sem, (6, 1.2)) > dens
    hj = m & caida & (ruido2(sem + 1, 0.7) > 0.4)
    F.pinta(hj, ramp, 0.4 + 0.5 * (ruido2(sem + 2, 0.6)), 0.5)


def f4(fase=None):
    """fase (0..3): solo cambia la llama azul del pebetero, para animarla."""
    F = Fondo()
    LUNA = (60, 44)
    d_l = np.hypot(XX - LUNA[0], (YY - LUNA[1]) * 1.2)
    cielo(F, rampa("#160a34", "#22104a", "#34145a", "#4c1866", "#6a1e6c", "#8c286c", "#b03a68", "#d45a64", "#f08a6a", n=13),
          np.clip(0.06 + 0.7 * (YY / 132) ** 1.3 + 0.38 * np.exp(-(d_l / 80) ** 2) - 0.1 * XX / W, 0, 1))
    estrellas(F, 70, 84, ["#f0d0ff", "#ffc8d8", "#c8a8f0"], 90, evita=lambda x, y: math.hypot(x - LUNA[0], y - LUNA[1]) < 40, cruz=0.12)
    halo(F, *LUNA, 110, "#ff6070", 0.35, 1.8)
    halo(F, *LUNA, 40, "#ffb0a0", 0.4, 2.0)
    astro(F, *LUNA, 19, rampa("#6a1a30", "#902432", "#b8343a", "#dc5040", "#f47a56", "#ffa878", "#ffd0a8", n=7), 8, 0.2)
    # nubarrones morados con el borde encendido por la luna roja
    nub = rampa("#24103e", "#30144c", "#42185a", "#581e64", "#7a2866", "#a43a64", "#d45c60", "#ff9070", n=8)
    for (x0, x1, yb, alto, sb, o) in [(96, 220, 30, 13, 1, 0.05), (200, 334, 52, 16, 2, 0.12), (-12, 40, 78, 10, 3, 0.0), (110, 190, 76, 8, 4, 0.1),
                                      (230, 330, 94, 8, 5, 0.2)]:
        racimo(F, cumulo(x0, x1, yb, alto, sb + 20), nub, sb + 30, L=(-0.8, -0.5), base=yb, oscura=o + 0.08, glob=0.3,
               borde_luz=("#ff8a70", 0.5), ruido=0.06, centro=(LUNA[0] + 40, LUNA[1]), aplasta=0.55)
    # castillo en ruinas en una loma lejana, en la bruma
    lejos = rampa("#4a2060", "#5a2a6c", "#6c3474", "#80407a", n=4)
    m_l, h_l = cordillera(F, [(-10, 116), (60, 108), (110, 112), (170, 118), (240, 110), (330, 116)], [(1.5, 40)], 81, lejos, 0.6, 0.4, 0.4,
                          bruma=("#a04870", 0.3))
    cas = np.zeros((H, W), bool)
    for (x, w, top) in [(84, 5, 72), (96, 9, 88), (110, 4, 80), (122, 8, 92), (132, 4, 84)]:
        cas |= (np.abs(XX + .5 - x) <= w) & (YY >= top) & (YY < 112)
        cas |= (np.abs(XX + .5 - x) <= w + 1) & (YY >= top - 3) & (YY < top) & ((XX.astype(int) // 2) % 2 == 0)
    cas &= ~((np.abs(XX + .5 - 116) < 3) & (YY > 98))
    F.pinta(cas, lejos, 0.65 - 0.25 * ((XX.astype(int) % 9) > 5), 0.5)
    for (x, y) in [(84, 78), (96, 94), (122, 98)]: F.px(x, y, "#ffb0e0"); F.px(x, y + 1, "#c070d0")   # ventanitas con luz
    F.mezcla(YY > 90, "#a04870", np.clip((YY - 90) / 40, 0, 1) ** 1.5 * 0.35)
    # torre rota a la izquierda, con hiedra y una ventana con luz de magia
    piedra = rampa("#2a1838", "#3a2244", "#4c2e50", "#62405c", "#7c5468", "#9a6c74", "#c08a80", n=7)
    tor = muro(F, 4, 50, lambda x: np.interp(x, [4, 12, 18, 28, 36, 50], [40, 40, 54, 48, 62, 80]), 140, piedra, 1, 6, 10, 0.72)
    hiedra(F, tor, 3, rampa("#18302e", "#22443a", "#305a40", "#467248", n=4))
    ven = (elipse(26, 74, 3.5, 3.5) | ((np.abs(XX + .5 - 26) <= 3.5) & (YY >= 74) & (YY < 88))) & tor
    halo(F, 26, 80, 22, "#c070ff", 0.45)
    F.pinta(ven, rampa("#9a50e0", "#c880ff", "#f4d0ff", n=3), 0.9 - np.hypot(XX - 26, YY - 82) / 10, 0.5)
    tinta(F, tor, "#1a0e26")
    # arcada a la derecha (queda detrás del villano: se suaviza luego)
    pf = rampa("#2a1636", "#341c42", "#40244c", "#4e2e56", "#5e3a60", n=5)
    arc = np.zeros((H, W), bool)
    for x0, top in ((160, 88), (206, 104), (252, 90), (298, 96)):
        arc |= muro(F, x0 - 5, x0 + 5, lambda x, top=top: np.full_like(x, top), 136, pf, x0, 5, 6, 0.6)
    for x0, roto in ((160, False), (252, True)):
        dx = XX + .5 - (x0 + 23); dy = YY + .5 - 96
        anillo = (dx ** 2 / 28 ** 2 + dy ** 2 / 14 ** 2 <= 1) & (dx ** 2 / 18 ** 2 + dy ** 2 / 8 ** 2 > 1) & (dy < 0)
        if roto: anillo &= dx < 4 + ondas(YY, 3, [(2, 5)])
        ang = np.arctan2(dy, dx); dov = (np.abs(((ang / 0.32) % 1) - 0.5) > 0.42)
        F.pinta(anillo, pf, 0.65 - 0.3 * (dx / 28) - 0.5 * dov, 0.4)
        arc |= anillo
    tinta(F, arc, "#1e1028")
    # islas de roca flotando, con cristales que brillan y raíces colgando
    for (cx, cy, rx, s) in [(118, 50, 16, 85), (150, 80, 9, 86), (196, 18, 10, 87)]:
        hond = rx * 1.3
        perf = lambda y: rx * np.clip(1 - np.clip((y - cy) / hond, 0, 1) ** 1.7, 0, 1) ** 0.7 * (0.9 + 0.1 * np.sin(y * 1.3 + s))
        rc = (YY >= cy) & (np.abs(XX + .5 - cx) <= perf(YY + .5))
        tp = elipse(cx, cy, rx, 3)
        F.pinta(rc, rampa("#24122e", "#341a3e", "#48244c", "#5e3058", "#7a4064", n=5), 0.55 - 0.45 * (XX - cx) / rx - 0.5 * (YY - cy) / hond, 0.6)
        F.pinta(tp, rampa("#1e3a3a", "#2a5040", "#3e6a48", "#5a8450", n=4), 0.6 - 0.5 * (XX - cx) / rx, 0.6)
        isla = rc | tp
        rr_ = np.random.RandomState(s)
        for _ in range(5):
            x = cx + rr_.uniform(-0.6, 0.6) * rx; ycol = np.where(isla[:, int(x)])[0]; y = ycol.max() if len(ycol) else cy
            for k in range(rr_.randint(3, 10)): F.px(x + 0.5 * math.sin(k * 0.7 + s), y + k, "#3a2440")
        tinta(F, isla, "#1a0e26")
        cristales(F, cx + rx * 0.2, cy, 0.6 + rx / 30, rampa("#3a1a7a", "#6a2ab0", "#a050e0", "#e090ff", "#ffe0ff", n=5), s, 3, brillo="#c060ff")
    # el patio: losas en perspectiva, juntas con musgo y grietas con un hilo de magia
    xs_ = np.arange(W, dtype=float); borde = 134 + ondas(xs_, 90, [(1, 40)])
    suelo = YY >= borde[XX.astype(int)]
    d = np.maximum(YY - 118, 1)
    fila = np.floor(np.log(d) * 10)
    u = (XX - 160) / d * 4 + fila * 0.5
    junta_v = np.abs(u - np.round(u)) * d / 4 < 0.5
    junta_h = np.abs(np.diff(np.pad(fila, ((1, 0), (0, 0)), mode="edge"), axis=0)) > 0
    nitidez = np.clip((YY - 140) / 40, 0, 1)
    hsh = np.sin(fila * 7.7 + np.floor(u) * 3.3)
    prof = np.clip((YY - 128) / (H - 128), 0, 1)
    luz_l = np.exp(-(((XX - 60) / 160) ** 2)) * (1 - prof) ** 0.5
    t = 0.5 + 0.25 * luz_l - 0.15 * prof + 0.14 * hsh * nitidez - 0.45 * (junta_v | junta_h) * nitidez + 0.1 * (ruido2(92, 1.0) - 0.5)
    F.pinta(suelo, rampa("#1e1030", "#2a163a", "#381e46", "#482852", "#5a345c", "#704466", "#8c566c", "#b07070", n=8), t, 0.6)
    F.mezcla(suelo & ~(junta_v | junta_h), "#ff7070", luz_l * 0.12)
    musg = suelo & (ruido2(93, 3) > 0.6) & (junta_v | junta_h) & (YY > 146)
    F.pinta(musg, rampa("#1e3436", "#2a4a3e", "#3e6446", n=3), 0.5 + 0.4 * luz_l, 0.6)
    r = np.random.RandomState(94)
    for (x, y) in [(150, 246), (206, 268), (290, 236), (40, 186), (176, 160)]:
        pts = []
        for k in range(r.randint(14, 24)):
            x += r.choice([-1, 0, 1]); y += r.choice([-1, 0, 0, 1]) * 0.6; pts.append((x, y))
        for (px_, py_) in pts: halo(F, px_, py_, 4, "#a040ff", 0.12)
        for (px_, py_) in pts: F.px(px_, py_, "#e8b0ff"); F.px(px_ + 1, py_ + 1, "#3a1850")
    # charco con la luna y el cielo reflejados
    ch = suelo & (((XX + .5 - 204) / 24) ** 2 + ((YY + .5 - 216) / 4.5) ** 2 <= 1 + 0.2 * ondas(XX, 108, [(1, 13), (0.5, 5)]))
    F.pinta(ch, rampa("#24103e", "#34145a", "#4c1866", "#6a1e6c", "#a83a68", "#e07a70", n=6),
            0.25 + 0.25 * (np.sin(YY * 2.2 + ondas(XX, 109, [(2, 9)])) > 0.5) + 0.4 * np.exp(-((XX - 196) / 4) ** 2), 0.7)
    F.plano(ch & ~np.roll(ch, 1, axis=0), "#1e1030"); F.plano(ch & ~np.roll(ch, -1, axis=0), "#b07070")
    # tambores de columna caídos y un pebetero con fuego de magia
    for (x, y, rx_, ry_, s) in [(186, 154, 9, 5, 95), (296, 214, 15, 8, 96), (20, 176, 11, 6, 97), (180, 270, 13, 7, 98)]:
        roca(F, x, y, rx_, ry_, rampa("#2a1838", "#40284c", "#5a3c5e", "#7a566e", "#a2747c", n=5), s,
             musgo=rampa("#1e3a3a", "#2a5040", "#3e6a48", n=3), contorno="#1e1030")
    bx, by = 140, 150
    F.pinta((np.abs(XX + .5 - bx) <= 1.5) & (YY > by - 6) & (YY <= by), piedra, 0.5 - 0.3 * (XX - bx), 0.3)
    cuenco = elipse(bx, by - 7, 5, 2.4) & (YY >= by - 8)
    F.pinta(cuenco, piedra, 0.6 - 0.15 * (XX - bx), 0.3)
    halo(F, bx, by - 12, 26, "#60e0ff", 0.5)
    phl = 0.0 if fase is None else [0.0, 1.6, 3.2, 4.8][fase]
    dh = 0 if fase is None else [0, 1, 0, -1][fase]
    for k, (w, h, c) in enumerate([(4, 11, "#3a7af0"), (3, 9, "#60c8ff"), (2, 6, "#c8f8ff")]):
        h = h + dh * (1 if k < 2 else 0)
        fl = (YY < by - 8) & (YY > by - 8 - h) & (np.abs(XX + .5 - bx - 0.8 * np.sin((YY - by) * 0.5 + phl)) < w * np.clip((YY - (by - 8 - h)) / h, 0, 1) ** 0.7)
        F.plano(fl, c)
    tinta(F, cuenco, "#1e1030")
    # columna caída en primer plano, a la derecha, y cristales de magia que brotan entre las losas
    cxl, cyl, L_, R_ = 268, 262, 40, 9
    a_ = math.radians(-12); ux, uy = math.cos(a_), math.sin(a_)
    s_ = (XX + .5 - cxl) * ux + (YY + .5 - cyl) * uy; q_ = -(XX + .5 - cxl) * uy + (YY + .5 - cyl) * ux
    col_m = (np.abs(s_) <= L_) & (np.abs(q_) <= R_ * (1 + 0.04 * np.sin(s_ * 0.9)))
    col_m &= ~((s_ > L_ - 10 + 6 * ruido2(102, 1.2)) & (np.abs(q_) < R_ + 1) & (s_ > L_ - 14))
    sombra_suelo(F, cxl, cyl + 6, L_, 5, 0.6, "#140a22")
    estr = 0.18 * (np.sin(q_ / R_ * 9) > 0.5)
    F.pinta(col_m, piedra, 0.55 - 0.45 * q_ / R_ - estr + 0.1 * (ruido2(103, 0.8) - 0.5), 0.5)
    tapa_c = col_m & (s_ < -L_ + 2.5)
    F.pinta(tapa_c, piedra, 0.75 - 0.3 * q_ / R_, 0.4)
    hiedra(F, col_m, 104, rampa("#18302e", "#22443a", "#305a40", "#467248", n=4), 0.6)
    tinta(F, col_m, "#1a0e26")
    for (x, y, e, s0) in [(306, 246, 1.6, 105), (214, 286, 1.3, 106), (16, 222, 1.0, 107)]:
        cristales(F, x, y, e, rampa("#3a1a7a", "#6a2ab0", "#a050e0", "#e090ff", "#ffe0ff", n=5), s0, 4, brillo="#c060ff")
    hierba(F, suelo & (junta_v | junta_h) & (YY > 150), rampa("#1e2a36", "#2a4a3e", "#3e6446", "#6a8c56", n=4), 99, 300, (2, 5), 140,
           corros=ruido2(93, 3), luz=lambda x, y: 0.6)
    _gancho(F, "delante", locals())
    suaviza(F, f=0.6, bruma=("#7a3a6a", 0.15))
    chispas(F, 45, 100, YY < 260, "#ffd090", "#ff6a40", 2.5, 0.4, evita=VIL_ZONA, grande=0.1)
    chispas(F, 45, 101, YY < 280, "#f0c8ff", "#a050ff", 3.5, 0.45, evita=VIL_ZONA, grande=0.2)
    # plataforma del villano: estrado redondo con un círculo de runas que brilla un poco
    cx, cy, rx, ry = VILLANO
    sombra_suelo(F, cx, cy, rx, ry, 0.5, "#140a22")
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 11, 95, irr=0.035)
    rr = np.hypot(nx, ny); ang = np.arctan2(ny, nx)
    sector = np.floor((ang + math.pi) / (2 * math.pi) * 14)
    tc = 0.56 - 0.2 * nx - 0.28 * ny + 0.08 * np.sin(sector * 9.1) + 0.1 * (ruido2(96, 1.1) - 0.5)
    F.pinta(tapa, rampa("#2e1a3c", "#3c2448", "#4c3056", "#5e3e62", "#72506e", "#8a6478", "#a87c84", n=7), tc, 0.6)
    surco = tapa & (((rr > 0.66) & (rr < 0.70)) | ((rr > 0.86) & (rr < 0.89)) | ((rr > 0.70) & (rr < 0.86) & (np.abs(np.sin(ang * 14)) < 0.08)))
    F.plano(surco, "#24142e")
    runa = tapa & (rr > 0.72) & (rr < 0.84) & (np.sin(ang * 7 + 0.4) > 0.55) & (np.sin(ang * 42) > 0.2) & (np.abs(np.sin(rr * 60)) > 0.3)
    F.luz(tapa & (rr > 0.6) & (rr < 0.95), "#a050ff", np.exp(-((rr - 0.78) / 0.12) ** 2) * 0.25)
    F.plano(runa, "#d8a0ff")
    lado = np.floor((XX - cx) / 10 + 0.5 * ((YY - cy) > ry + 4))
    tcan = 0.5 - 0.3 * nx + 0.12 * np.sin(lado * 5.3) - 0.4 * (((XX - cx) % 10) < 1) - 0.4 * (np.abs(YY - (cy + ry * np.sqrt(np.clip(1 - nx * nx, 0, 1)) + 5)) < 0.6)
    F.pinta(canto, rampa("#1e1030", "#2a163a", "#381e46", "#482852", "#5a345c", n=5), tcan, 0.5)
    perfil_tapa(F, tapa, canto, "#2e1a3c")
    desc = (tapa | canto) & (ruido2(97, 1.4) > 0.8) & (rr > 0.9)
    F.oscurece(desc, 0.75)
    borde_claro(F, tapa, ny, "#ffc0c0", 0.75)
    tinta(F, tapa | canto, "#140a20")
    # la del mago: losas rotas
    cx, cy, rx, ry = MAGO
    sombra_suelo(F, cx, cy, rx, ry, 0.5, "#140a22")
    tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, 10, 98, irr=0.05)
    pieza = np.floor((XX - cx) / 16 + np.floor((YY - cy) / 8) * 0.5)
    j = (((XX - cx + np.floor((YY - cy) / 8) * 8) % 16) < 1) | (((YY - cy) % 8) < 1)
    F.pinta(tapa, rampa("#2e1a3c", "#3c2448", "#4c3056", "#5e3e62", "#72506e", "#8a6478", n=6),
            0.58 - 0.2 * nx - 0.3 * ny + 0.1 * np.sin(pieza * 4.1) - 0.4 * j + 0.08 * (ruido2(99, 0.9) - 0.5), 0.5)
    F.pinta(tapa & j & (ruido2(98, 2) > 0.5), rampa("#1e3436", "#2a4a3e", "#3e6446", n=3), 0.5, 0.5)
    F.pinta(canto, rampa("#1e1030", "#2a163a", "#381e46", "#482852", n=4), 0.5 - 0.3 * nx, 0.5)
    perfil_tapa(F, tapa, canto, "#2e1a3c")
    borde_claro(F, tapa, ny, "#f0b0c0", 0.55)
    tinta(F, tapa | canto, "#140a20")
    _gancho(F, "fin", locals())
    return F




# ---------- F0: la plaza del pueblo por la mañana (el tutorial)
def adoquinado(F, m, sem, ramp, junta, y_fuga=96, k=19.0, c=12.0, cx=160, t0=0.5, luz=None, musgo=None, tonos_=None):
    """Suelo de adoquines en perspectiva: filas que se estrechan hacia el fondo, cada piedra un óvalo cuadrado con la
    luz arriba a la izquierda y la junta de tierra oscura; a lo lejos se funde en textura."""
    d = np.maximum(YY + .5 - y_fuga, 1)
    v = np.log(d) * k; fila = np.floor(v)
    u = (XX + .5 - cx) / d * c + fila * 0.5; col = np.floor(u)
    fu, fv = u - col - 0.5, v - fila - 0.5
    hsh = (np.sin(fila * 12.9898 + col * 78.233 + sem) * 43758.5453) % 1
    h2 = (np.sin(fila * 4.1 + col * 17.7 + sem * 0.3) * 9631.7) % 1
    forma = (np.abs(fu + 0.06 * (h2 - 0.5)) / (0.38 + 0.08 * hsh)) ** 3 + (np.abs(fv) / (0.36 + 0.06 * h2)) ** 3
    piedra = forma < 1
    nit = np.clip((YY - 138) / 50, 0, 1)                                    # lejos, sin juntas marcadas
    t = t0 + 0.1 * (hsh - 0.5) - 0.3 * (fu * 0.6 + fv * 0.9) * nit - 0.3 * (~piedra) * (0.35 + 0.65 * nit)
    t = t + 0.1 * (ruido2(sem, 0.8) - 0.5)
    if luz is not None: t = t + luz
    F.pinta(m, ramp, t, 0.6)
    F.mezcla(m & ~piedra & (nit > 0.3), junta, 0.35 * nit)
    if tonos_ is not None:                                                  # unas piedras de otro color (gris, rojiza)
        for i, c_ in enumerate(tonos_):
            F.mezcla(m & piedra & (np.abs(h2 - (0.15 + 0.3 * i)) < 0.06), c_, 0.2)
    if musgo is not None:
        F.pinta(m & ~piedra & (ruido2(sem + 5, 3) > 0.74) & (YY > 150), musgo, 0.5 + 0.3 * (ruido2(sem + 6, 0.7) - 0.5), 0.6)
    return piedra


def casa(F, x0, x1, yb, alto, sem, pared, tejado, madera, ventanas=(), puerta=None, alero=4, pico=None, entramado=True):
    """Casa de pueblo vista de frente: pared de cal con la luz por la izquierda, entramado de madera, tejado de teja con
    alero, ventanas con contraventanas y macetas. pico = x del caballete si la fachada es a dos aguas."""
    r = np.random.RandomState(sem)
    ytop = yb - alto
    borde_x = 0.6 * ondas(YY, sem, [(1, 9)])
    m = (XX + .5 >= x0 + borde_x) & (XX + .5 <= x1 - borde_x) & (YY >= ytop) & (YY < yb)
    if pico is not None:
        hp = (x1 - x0) * 0.42
        m = (XX + .5 >= x0 + borde_x) & (XX + .5 <= x1 - borde_x) & (YY < yb) & (YY >= ytop - hp * (1 - np.abs(XX + .5 - pico) / ((x1 - x0) / 2)))
    u = (XX + .5 - x0) / max(1, x1 - x0)
    tp = 0.62 - 0.2 * u + 0.12 * (ruido2(sem + 1, (2.5, 1.2)) - 0.5) - 0.18 * np.clip((YY - ytop) / alto - 0.6, 0, 1) * 0
    tp = tp - 0.18 * np.clip(1 - (YY - ytop) / 6, 0, 1) * (pico is None)              # sombra del alero
    F.pinta(m, pared, tp, 0.6)
    desc = m & (ruido2(sem + 2, 1.4) > 0.78) & (YY > ytop + 4)                          # desconchones de la cal
    F.pinta(desc, pared, 0.32 + 0.1 * (ruido2(sem + 3, 0.6) > 0.5), 0.4)
    if entramado:
        vig = m & ((np.abs(XX + .5 - x0 - 1.5) < 1.2) | (np.abs(XX + .5 - x1 + 1.5) < 1.2) | (np.abs(YY + .5 - (ytop + alto * 0.48)) < 1.0))
        F.pinta(vig, madera, 0.55 - 0.3 * (XX > (x0 + x1) / 2) + 0.15 * (ruido2(sem + 4, 0.6) - 0.5), 0.5)
    for (wx, wy, ww, wh) in ventanas:
        mv = (np.abs(XX + .5 - wx) <= ww) & (YY >= wy) & (YY < wy + wh)
        arco = elipse(wx, wy + 0.5, ww, ww * 0.7) & (YY < wy + 1)
        vid = (mv | arco) & m
        F.pinta(vid, rampa("#2a2a48", "#3a4466", "#5a7090", "#9ab8c8", n=5), 0.25 + 0.6 * np.clip(1 - (XX + .5 - wx + ww) / (2 * ww) - (YY - wy) / wh * 0.6, 0, 1), 0.5)
        F.plano(vid & (np.abs(XX + .5 - wx) < 0.6), madera[1]); F.plano(vid & (np.abs(YY + .5 - (wy + wh * 0.5)) < 0.6), madera[1])
        F.px(wx - ww * 0.5, wy + 1.5, "#e8f4ff"); F.px(wx - ww * 0.5 + 1, wy + 1.5, "#c8e0f0", 0.6)
        for sg in (-1, 1):                                                             # contraventanas verdes
            cv = (np.abs(XX + .5 - (wx + sg * (ww + 2.2))) <= 2.0) & (YY >= wy - 1) & (YY < wy + wh) & m
            F.pinta(cv, rampa("#1e3a34", "#2e5a44", "#46805a", "#6aa070", n=4), 0.65 - 0.35 * (sg > 0) - 0.3 * ((YY.astype(int) % 3) == 0), 0.4)
        mac = (np.abs(XX + .5 - wx) <= ww + 1.5) & (YY >= wy + wh) & (YY < wy + wh + 2.5)           # jardinera con flores
        F.pinta(mac, madera, 0.6 - 0.4 * (XX > wx), 0.4)
        for k in range(int(ww * 2) + 2):
            fx = wx - ww - 0.5 + k + r.uniform(-0.3, 0.3); fy = wy + wh - r.uniform(0.5, 2.0)
            F.px(fx, fy + 1, "#3e6a3a"); F.px(fx, fy, ["#ff6a7a", "#ffd25a", "#ff9ac0", "#f8f4ee"][r.randint(4)])
        F.plano((np.abs(XX + .5 - wx) <= ww + 1) & (YY == wy + wh + 3) & m, pared[0])
    if puerta:
        px_, pw, ph = puerta
        mp = ((np.abs(XX + .5 - px_) <= pw) & (YY >= yb - ph + pw * 0.6) & (YY < yb)) | (elipse(px_, yb - ph + pw * 0.6, pw, pw * 0.8) & (YY < yb - ph + pw * 0.6))
        F.pinta(mp, madera, 0.5 - 0.3 * (XX + .5 - px_) / pw - 0.25 * ((XX.astype(int) - int(px_)) % 3 == 0), 0.4)
        F.px(px_ + pw * 0.5, yb - ph * 0.45, "#ffd25a")
        arc = elipse(px_, yb - ph + pw * 0.6, pw + 1.6, pw * 0.8 + 1.6) & ~elipse(px_, yb - ph + pw * 0.6, pw, pw * 0.8) & (YY < yb - ph + pw * 0.6 + 1)
        F.pinta(arc & m, rampa("#8a7a6a", "#b8a488", "#e0ccaa", n=3), 0.7 - 0.4 * (XX > px_), 0.3)
    # el tejado: alero que sobresale, filas de teja curva con la luz arriba
    if pico is None:
        tm = (XX + .5 >= x0 - alero) & (XX + .5 <= x1 + alero) & (YY < ytop + 1) & (YY >= ytop - alto * 0.32 + 0.0 * XX)
        incl = np.clip((XX + .5 - (x0 - alero)) / max(1, (x1 - x0) + 2 * alero), 0, 1)
        tm &= YY >= ytop - alto * 0.32 + (np.abs(incl - 0.5) * 2) ** 6 * alto * 0.12
    else:
        hp = (x1 - x0) * 0.42
        lado = np.abs(XX + .5 - pico) / ((x1 - x0) / 2 + alero)
        y_cab = ytop - hp * (1 - lado) - 1
        tm = (lado <= 1) & (YY >= y_cab - 2.2) & (YY <= y_cab + 3.4)
    fila_t = np.floor((YY - ytop) / 2.6); teja = np.abs(((XX + fila_t * 2.2) % 4.4) - 2.2) / 2.2
    F.pinta(tm, tejado, 0.62 - 0.35 * teja ** 2 - 0.12 * (XX > (x0 + x1) / 2) + 0.15 * (((YY - ytop) % 2.6) < 1) + 0.12 * (ruido2(sem + 6, 1) - 0.5), 0.5)
    F.mezcla(tm & (ruido2(sem + 7, 1.6) > 0.75), "#6a7a4a", 0.35)                       # algo de musgo en las tejas
    tinta(F, tm, "#2a1a1e")
    return m | tm


def f0(fase=None, combate=True):
    """combate=False la deja sin las dos plataformas (para la portada).
    La plaza del pueblo por la mañana: casitas de cal alrededor, un árbol en su jardincillo, una fuente y el
    empedrado. Más sencilla que las fases: el punto de partida. fase (0..3) solo mueve el agua de la fuente."""
    F = Fondo(); F.capas = {}
    SOL = (52, 34)
    d_sol = np.hypot((XX - SOL[0]) / 1.4, YY - SOL[1])
    cielo(F, rampa("#3462b4", "#3e78c4", "#5492d0", "#74aad8", "#9cc0dc", "#c4d2d4", "#e8d6b8", "#ffd8a0", "#ffe6b4", n=13),
          np.clip(0.12 + 0.78 * (YY / 120) ** 1.4 + 0.3 * np.exp(-(d_sol / 70) ** 2) + 0.06 * XX / W, 0, 1))
    halo(F, SOL[0], SOL[1], 130, "#ffd890", 0.4, 1.6)
    halo(F, SOL[0], SOL[1], 30, "#fffbe8", 0.6, 2.0)
    nub = rampa("#7a86b8", "#9a9cc4", "#c0b4c8", "#e4cec4", "#fae4c8", "#fff6e0", n=6)
    for (x0, x1, yb, alto, s, o) in [(150, 250, 40, 14, 201, 0.05), (250, 334, 60, 12, 202, 0.1), (-10, 40, 74, 8, 203, 0.0), (96, 150, 70, 7, 204, 0.0)]:
        racimo(F, cumulo(x0, x1, yb, alto, s), nub, s + 10, L=(-0.7, -0.6), base=yb, oscura=o, glob=0.25, borde_luz=("#ffffff", 0.5), ruido=0.05)
    # colinas lejanas con algún árbol, verdes y azuladas por la distancia
    cordillera(F, [(-10, 104), (60, 96), (120, 104), (200, 92), (270, 100), (330, 94)], [(2, 37), (0.8, 11)], 205,
               rampa("#6a8aa0", "#7a9ca4", "#90b0a8", "#a8c0aa", n=5), 0.7, 0.4, 0.4, bruma=("#d0dcd8", 0.45))
    # el campanario del pueblo, a la izquierda (donde da la luz), detrás de las casas
    tor = (np.abs(XX + .5 - 118) <= 9 + 0.3 * ondas(YY, 206, [(1, 7)])) & (YY >= 40) & (YY < 120)
    F.pinta(tor, rampa("#9a8070", "#b89c84", "#d4b898", "#ecd4b0", "#fae8c8", n=5), 0.75 - 0.5 * (XX + .5 - 109) / 18 + 0.08 * (ruido2(207, 0.8) - 0.5), 0.5)
    hue = elipse(118, 52, 4.2, 4) | ((np.abs(XX + .5 - 118) <= 4.2) & (YY >= 52) & (YY < 60))
    F.pinta(hue, rampa("#2a2030", "#3e3040", n=2), 0.5)
    F.pinta(elipse(118, 56, 2.6, 2.8) & (YY < 58), rampa("#8a5a1a", "#c88a2a", "#f4c650", n=3), 0.75 - 0.4 * (XX > 118), 0.3)   # la campana
    cap = (YY < 40) & (YY >= 22) & (np.abs(XX + .5 - 118) <= 11.5 * (YY - 22) / 18)
    F.pinta(cap, rampa("#6a2a24", "#943a2a", "#c05a36", "#e08048", n=4), 0.7 - 0.6 * (XX > 118) + 0.1 * (((YY.astype(int)) % 3) == 0), 0.4)
    F.plano((np.abs(XX + .5 - 118) <= 0.6) & (YY >= 16) & (YY < 23), "#3a2a2a"); F.plano(elipse(118, 16, 1.6, 1.2), "#f4c650")
    tinta(F, tor | cap, "#3a2c34")
    # las casas: a la izquierda, con sol; a la derecha (detrás del villano) más bajas y tranquilas
    pared = rampa("#8a6a6a", "#a8847a", "#c4a08a", "#dabb98", "#ecd2a8", "#fae6be", n=8)
    pared2 = rampa("#8a7480", "#a68e90", "#c0a69e", "#d6bcaa", "#e6ceb4", n=7)
    tejado = rampa("#5a2a26", "#7a3628", "#9c4a2e", "#bc6236", "#d87e44", "#f0a058", n=8)
    madera = rampa("#3a2422", "#54342a", "#704632", "#8c5c3c", n=4)
    casa(F, 60, 108, 128, 44, 211, pared, tejado, madera, ventanas=[(74, 92, 4, 7), (96, 92, 4, 7)], puerta=(84, 6, 18))
    casa(F, -6, 36, 126, 52, 212, pared, tejado, madera, ventanas=[(10, 88, 4, 8)], pico=15)
    casa(F, 132, 174, 128, 36, 213, pared, tejado, madera, ventanas=[(150, 98, 3.5, 6)], puerta=(162, 5, 15))
    casa(F, 178, 236, 128, 30, 214, pared2, tejado, madera, ventanas=[(192, 104, 3.5, 5), (222, 104, 3.5, 5)], entramado=False)
    casa(F, 240, 292, 128, 38, 215, pared2, tejado, madera, ventanas=[(256, 96, 3.5, 6)], puerta=(278, 5, 15), pico=266)
    casa(F, 296, 330, 130, 46, 216, pared2, tejado, madera, ventanas=[(310, 90, 3.5, 6)])
    # banderines de fiesta entre la casa y el campanario
    for (xa, ya, xb, yb_, n) in [(60, 84, 128, 70, 9)]:
        for k in range(n * 6):
            t = k / (n * 6); x = xa + (xb - xa) * t; y = ya + (yb_ - ya) * t + 7 * math.sin(math.pi * t)
            F.px(x, y, "#5a4a4a")
        for k in range(n):
            t = (k + 0.5) / n; x = xa + (xb - xa) * t; y = ya + (yb_ - ya) * t + 7 * math.sin(math.pi * t)
            c = ["#e8503a", "#f4c040", "#4a9ad8", "#f8f0e0", "#5ab060"][k % 5]
            tri = (YY >= y) & (YY <= y + 4) & (np.abs(XX + .5 - x) <= 1.8 * (1 - (YY - y) / 5))
            F.plano(tri, c); F.mezcla(tri & (XX > x), "#000000", 0.18)
    # la plaza: empedrado de adoquines de arenisca
    xs = np.arange(W, dtype=float)
    suelo = YY >= 127 + 0.5 * ondas(xs, 220, [(1, 30)])[XX.astype(int)]
    prof = np.clip((YY - 128) / (H - 128), 0, 1)
    luz_s = 0.3 * np.exp(-(((XX - 70) / 150) ** 2)) * (1 - prof) ** 0.4 - 0.12 * prof
    sombra_casas = 0.18 * np.clip(1 - (YY - 128) / 10, 0, 1)
    F.capas["_suelo"] = suelo
    adoquinado(F, suelo, 221, rampa("#3e2c34", "#5a4040", "#7a5848", "#9a7254", "#b88c62", "#d0a672", "#e4c084", "#f4d89c", "#fff0c0", n=10), "#3a2830",
               t0=0.5, luz=luz_s - sombra_casas, musgo=rampa("#4a6a3a", "#6a8a44", "#8aa64e", n=3), tonos_=["#8a8aa0", "#c0604a"])
    # sombra del árbol sobre el empedrado, hacia abajo a la derecha
    sm_arbol = elipse(78, 168, 58, 14) & suelo
    F.mezcla(sm_arbol, "#3a2a40", 0.32 * np.clip(1 - np.hypot((XX - 78) / 58, (YY - 168) / 14), 0, 1) ** 0.4 * (ruido2(230, 1.5) > 0.3))
    # sombras de las casas y del árbol sobre el empedrado (la luz viene de arriba a la izquierda)
    F.oscurece(suelo & (YY < 134) & (XX > 60), 0.86)
    # la fuente: pila redonda de piedra, columna con su taza y el agua que cae
    fuente(F, 126, 140, fase)
    # el jardincillo con el árbol de la plaza, a la izquierda: un arriate redondo con bordillo de piedra
    jx, jy = 30, 160
    sombra_suelo(F, jx, jy, 34, 9, 0.6, "#3a3040")
    jt, jc, jnx, jny = plataforma(F, jx, jy, 34, 9, 6, 222, irr=0.03)
    piedra_b = rampa("#5a4a50", "#7a6662", "#9a8476", "#b8a088", "#d4bc9c", "#ecd6b4", n=8)
    bloque = np.floor((XX - jx) / 8 + 0.5 * ((YY - jy) > 6))
    F.pinta(jc, piedra_b, 0.5 - 0.3 * jnx + 0.12 * np.sin(bloque * 5.3) - 0.35 * (((XX - jx) % 8) < 1), 0.5)
    tierra_j = jt & elipse(jx, jy, 30, 6.6)
    F.pinta(jt & ~tierra_j, piedra_b, 0.7 - 0.25 * jnx - 0.3 * jny, 0.4)
    F.pinta(tierra_j, rampa("#2e2a2a", "#4a3a30", "#644c38", n=3), 0.5 - 0.3 * jnx, 0.6)
    perfil_tapa(F, jt, jc, piedra_b[1])
    borde_claro(F, jt, jny, "#fff0d0", 0.7)
    tinta(F, jt | jc, "#2a2030")
    corteza = rampa("#2e2228", "#463230", "#62463a", "#806048", "#a07c58", "#c09a6c", n=6)
    tronco(F, jx - 2, 60, jy - 2, 4.5, 7, corteza, 223, 0.55, raices=4)
    for (x0_, y0_, dx_, dy_, w_) in [(jx, 92, 1.0, -0.9, 2.4), (jx - 4, 80, -1.0, -0.8, 2.0)]:
        for k in range(20): F.plano(elipse(x0_ + dx_ * k, y0_ + dy_ * k, w_ * (1 - k / 28), w_ * (1 - k / 28)), corteza[2 if k % 4 else 3])
    hoja = rampa("#1e3a3a", "#28503e", "#346842", "#468046", "#5e9a48", "#7cb24c", "#a4c656", "#d0d866", "#f4e88a", n=9)
    copa = racimo(F, copa_bolas(38, 58, 48, 38, 229, (4, 8), 2.1), hoja, 225, hojas=0.22, borde_luz=("#fff0a0", 0.6), glob=0.32, oscura=0.02)
    F.capas["copas"] = copa
    flor_j = tierra_j & (ruido2(226, 0.6) > 0.35)
    hierba(F, tierra_j, rampa("#1e3a2e", "#2e5a3a", "#4a7a42", "#76a04a", "#b4c05c", n=5), 228, 160, (2, 5), jy - 8, luz=lambda x, y: 0.8)
    rf = np.random.RandomState(227)
    for _ in range(70):                                                      # flores del arriate
        x, y = rf.uniform(jx - 30, jx + 30), rf.uniform(jy - 6, jy + 6)
        if not tierra_j[int(y), int(x)] or abs(x - jx + 2) < 7: continue
        pet = ["#ff6a8a", "#ffd84a", "#f8f4ee", "#c88aff", "#ff9a4a"][rf.randint(5)]
        F.px(x, y + 1, "#2e5a3a"); F.px(x, y, pet); F.px(x + 1, y, pet, 0.8); F.px(x, y - 1, "#fff4c0", 0.5)
    # unas macetas y un banco junto a las casas de la izquierda
    for (x, y, s) in [(110, 134, 231), (58, 136, 232)]:
        mm = elipse(x, y, 4, 3) | ((np.abs(XX + .5 - x) <= 3.4 - 0.4 * (YY - y) / 4) & (YY >= y) & (YY < y + 5))
        F.pinta(mm, rampa("#6a2e22", "#9a4a2e", "#c4683a", "#e08a50", n=4), 0.7 - 0.5 * (XX > x), 0.3)
        racimo(F, copa_bolas(x, y - 3, 4, 3, s, (1.6, 2.4)), rampa("#1e3a2e", "#2e5a3a", "#4a7a42", "#76a04a", "#b4c05c", n=5), s, hojas=0.2, ruido=0.05)
        for k in range(4): F.px(x - 3 + k * 2, y - 4 - (k % 2), ["#ff6a8a", "#ffd84a"][k % 2])
        tinta(F, mm, "#3a2026")
    _gancho(F, "delante", locals())
    suaviza(F, f=0.55, bruma=("#e8dcc8", 0.12))
    chispas(F, 26, 229, (YY < 200) & (XX < 150), "#fffbe0", "#ffe8a0", 2.2, 0.3, evita=VIL_ZONA, grande=0.08)
    # plataformas: estrados redondos empedrados con bordillo de sillares
    for (cx, cy, rx, ry), gro, s in ([(VILLANO, 8, 241), (MAGO, 10, 242)] if combate else []):
        sombra_suelo(F, cx, cy, rx, ry, 0.55, "#3a3040")
        tapa, canto, nx, ny = plataforma(F, cx, cy, rx, ry, gro, s, irr=0.025)
        rr = np.hypot(nx, ny); ang = np.arctan2(ny, nx)
        anillo = np.floor(rr * 5.2); na = np.maximum(6, np.round(anillo * 7))
        ua = (ang + math.pi) / (2 * math.pi) * na + anillo * 0.37; celda = np.floor(ua)
        fu, fv = ua - celda - 0.5, rr * 5.2 - anillo - 0.5
        hsh = (np.sin(anillo * 12.9898 + celda * 78.233 + s) * 43758.5453) % 1
        pied = ((np.abs(fu) / 0.42) ** 3 + (np.abs(fv) / 0.38) ** 3 < 1) | (rr < 0.12)
        tc = 0.6 - 0.22 * nx - 0.3 * ny + 0.16 * (hsh - 0.5) - 0.35 * (fv * 0.7) * pied - 0.45 * ~pied + 0.06 * (ruido2(s, 0.8) - 0.5)
        F.pinta(tapa, rampa("#342e40", "#4a4256", "#62586c", "#7c7082", "#968898", "#b0a2aa", "#cabcba", "#e4d6c8", n=8), tc, 0.5)
        borde = tapa & (rr > 0.9)
        F.pinta(borde, piedra_b, 0.62 - 0.3 * nx - 0.4 * ny + 0.12 * np.sin(np.floor(ang * 9) * 4.1) - 0.4 * (np.abs(np.sin(ang * 9 * 1.0)) < 0.07), 0.4)
        bl = np.floor((XX - cx) / 11)
        F.pinta(canto, piedra_b, 0.48 - 0.3 * nx + 0.12 * np.sin(bl * 5.3) - 0.4 * (((XX - cx) % 11) < 1) - 0.05 * (YY - cy - ry * np.sqrt(np.clip(1 - nx * nx, 0, 1))), 0.5)
        F.oscurece(canto & (ruido2(s + 3, 1.2) > 0.8), 0.8)
        F.pinta(tapa & ~pied & (ruido2(s + 4, 2.5) > 0.7) & (rr < 0.88), rampa("#3e5a34", "#5a7a3e", "#7a9a48", n=3), 0.5, 0.6)
        perfil_tapa(F, tapa, canto, piedra_b[1])
        borde_claro(F, tapa, ny, "#fff0d0", 0.8)
        tinta(F, tapa | canto, "#2a2030")
    _gancho(F, "fin", locals())
    return F


def fuente(F, cx, cy, fase=None):
    """Fuente de piedra: pila redonda con agua que refleja el cielo, columna con una taza arriba y el chorro que cae.
    fase (0..3) cambia solo los hilos y las gotas del agua (para animarla)."""
    piedra = rampa("#5a4a50", "#7a6662", "#9a8476", "#b8a088", "#d4bc9c", "#ecd6b4", "#fff0d0", n=8)
    sombra_suelo(F, cx, cy, 24, 6, 0.6, "#3a3040")
    tapa, canto, nx, ny = plataforma(F, cx, cy, 24, 6, 7, 251, irr=0.02)
    bl = np.floor((XX - cx) / 7)
    F.pinta(canto, piedra, 0.5 - 0.35 * nx + 0.12 * np.sin(bl * 4.7) - 0.4 * (((XX - cx) % 7) < 1), 0.5)
    F.pinta(tapa, piedra, 0.72 - 0.3 * nx - 0.3 * ny, 0.4)
    agua = elipse(cx, cy + 0.2, 20.5, 4.4)
    F.pinta(agua, rampa("#3a5a8a", "#4a76a4", "#6496c0", "#8ab8d8", "#bcdcec", "#f0faff", n=6),
            0.45 - 0.3 * (YY - cy) / 4 + 0.25 * (np.sin(XX * 0.9 + YY * 2.6 + (fase or 0) * 1.6) > 0.7) - 0.15 * (XX - cx) / 20, 0.5)
    F.plano(agua & ~np.roll(agua, 1, axis=0), piedra[1])
    perfil_tapa(F, tapa, canto, piedra[1])
    borde_claro(F, tapa, ny, "#fff8e0", 0.8)
    tinta(F, tapa | canto, "#2a2030")
    # columna y taza
    col = (np.abs(XX + .5 - cx) <= 2.6) & (YY >= cy - 22) & (YY <= cy)
    F.pinta(col, piedra, 0.72 - 0.6 * (XX + .5 - cx) / 2.6, 0.3)
    F.pinta(elipse(cx, cy - 1, 4.5, 1.6) & (YY > cy - 1), piedra, 0.4)
    tz_t, tz_c, tnx, tny = plataforma(F, cx, cy - 22, 9, 2.4, 3, 252, irr=0.0)
    F.pinta(tz_c, piedra, 0.55 - 0.4 * tnx, 0.4); F.pinta(tz_t, piedra, 0.8 - 0.3 * tnx, 0.3)
    F.pinta(elipse(cx, cy - 22, 7, 1.4), rampa("#4a76a4", "#8ab8d8", "#d0ecf8", n=3), 0.6, 0.4)
    tinta(F, col | tz_t | tz_c, "#2a2030")
    F.plano(elipse(cx, cy - 27, 1.6, 2.2), piedra[5]); F.plano((np.abs(XX + .5 - cx) <= 0.7) & (YY >= cy - 27) & (YY < cy - 23), piedra[3])
    # el agua: chorrito que sube y cae en la taza, y cortinas que caen de la taza a la pila
    f = 0 if fase is None else fase
    hilo = rampa("#6496c0", "#a8d4ee", "#e8f8ff", "#ffffff", n=4)
    for sg in (-1, 1):
        for k in range(16):
            t = k / 15; x = cx + sg * (0.5 + 5.6 * t); y = cy - 29 - 5 * math.sin(math.pi * min(1, t * 0.9 + 0.08)) + 6 * t * t
            if (k + f) % 4 == 0: continue
            F.px(x, y, hilo[2 if (k + f) % 4 == 1 else 3])
        for k in range(22):                                                  # la cortina de la taza a la pila
            t = k / 21; x = cx + sg * (9.6 + 3.4 * t * t * 1.4); y = cy - 21 + t * 20
            c = hilo[1 if ((k + f * 2) % 5) else 3]
            F.px(x, y, c, 0.85); F.px(x - sg * 1, y, hilo[0], 0.5)
    rr = np.random.RandomState(260 + f)                                      # gotas y espuma donde cae
    for sg in (-1, 1):
        for _ in range(4):
            x = cx + sg * rr.uniform(10, 15); y = cy - rr.uniform(0, 3)
            F.px(x, y, "#ffffff"); F.px(x + 1, y, "#d0ecf8", 0.6)


FONDOS = {"F0": f0, "F1": f1, "F2": f2, "F3": f3, "F4": f4}

if __name__ == "__main__":
    SALIDA.mkdir(parents=True, exist_ok=True)
    for k in (sys.argv[1:] or FONDOS):
        FONDOS[k]().png().save(SALIDA / f"{k}.png"); print(SALIDA / f"{k}.png")
