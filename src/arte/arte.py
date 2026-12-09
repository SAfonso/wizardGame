# Herramientas para villanos detallados: volumen por mapa de alturas, tramado (dither),
# luz de borde y contorno de tinta. Misma luz que el mago: arriba a la izquierda.
import numpy as np
from scipy import ndimage
from PIL import Image

INK = (0x17, 0x12, 0x1f)
LIGHT = np.array([-0.55, -0.65, 0.52]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Lienzo:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = np.zeros((h, w, 4), np.uint8)
        self.yy, self.xx = np.mgrid[0:h, 0:w]

    # ---------- máscaras
    def elipse(self, cx, cy, rx, ry):
        return ((self.xx + .5 - cx) / rx) ** 2 + ((self.yy + .5 - cy) / ry) ** 2 <= 1

    def rect(self, x0, y0, x1, y1):
        return (self.xx >= x0) & (self.xx <= x1) & (self.yy >= y0) & (self.yy <= y1)

    def poly(self, pts):
        from matplotlib.path import Path
        p = Path(pts)
        inside = p.contains_points(np.c_[self.xx.ravel() + .5, self.yy.ravel() + .5])
        return inside.reshape(self.h, self.w)

    # ---------- sombreado
    def volumen(self, m, ramp, R=None, amb=0.12, dither=0.4, ao=0.0, plano=0.0, luz=LIGHT):
        """Tono por normal estimada desde la distancia al borde (forma redondeada)."""
        dt = ndimage.distance_transform_edt(m)
        R = R or max(1.0, dt.max())
        t = np.clip(dt / R, 0, 1)
        hgt = np.sqrt(1 - (1 - t) ** 2) * R
        hgt = ndimage.gaussian_filter(hgt, 0.7)
        gy, gx = np.gradient(hgt)
        n = np.dstack([-gx, -gy, np.full_like(gx, 1.0 + plano * 4)])
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        I = np.clip(n @ luz, 0, 1) * (1 - amb) + amb
        if ao:
            ys = np.where(m)[0]
            y0, y1 = ys.min(), ys.max()
            I *= 1 - ao * np.clip((self.yy - y0) / max(1, y1 - y0), 0, 1)
        k = len(ramp)
        v = I * (k - 1) + (BAYER[self.yy % 4, self.xx % 4] - .5) * dither
        idx = np.clip(np.round(v), 0, k - 1).astype(int)
        out = np.zeros((self.h, self.w, 3), np.uint8)
        cols = np.array([rgb(c) for c in ramp[::-1]])   # ramp va de claro a oscuro
        out[:] = cols[idx]
        return m, out

    def plano(self, m, color):
        out = np.zeros((self.h, self.w, 3), np.uint8); out[:] = rgb(color)
        return m, out

    # ---------- componer
    def capa(self, mc, contorno=INK, sin=None):
        m, col = mc
        if contorno is not None:
            borde = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
            if sin is not None:
                borde &= ~sin
            c = rgb(contorno) if isinstance(contorno, str) else contorno
            self.img[borde] = (*c, 255)
        self.img[m, :3] = col[m]
        self.img[m, 3] = 255

    def pon(self, pts, color):
        c = rgb(color)
        for x, y in pts:
            if 0 <= x < self.w and 0 <= y < self.h:
                self.img[y, x] = (*c, 255)

    def tono(self, m, color):
        self.img[m & (self.img[..., 3] > 0), :3] = rgb(color)

    def png(self):
        return Image.fromarray(self.img, "RGBA")


def calido(L, zona, fuente, color, alcance=4.0, fuerza=0.55):
    """Luz de un foco (fuego, brillo) que tiñe lo que tiene cerca, con tramado."""
    d = ndimage.distance_transform_edt(~fuente)
    f = np.clip(1 - d / alcance, 0, 1) * fuerza
    f = np.where(BAYER[L.yy % 4, L.xx % 4] < f * 1.6, f, f * 0.4)
    m = zona & (L.img[..., 3] > 0) & (f > 0.05) & ~np.all(L.img[..., :3] == INK, axis=2)
    c = np.array(rgb(color))
    L.img[m, :3] = (L.img[m, :3] * (1 - f[m, None]) + c * f[m, None]).astype(np.uint8)


def fuego(L, lenguas, ext=("#ffb43c", "#f2701f", "#cc3a1a", "#8a1f1a"), nuc=("#fffbe0", "#ffe27a")):
    """Lenguas de fuego: (x base, y base, medio ancho, alto, inclinación)."""
    m_all = np.zeros((L.h, L.w), bool); col = np.zeros((L.h, L.w, 3), np.uint8)
    E = np.array([rgb(c) for c in ext]); N = np.array([rgb(c) for c in nuc])
    for bx, by, w, hgt, lean in lenguas:
        m = L.poly([(bx - w, by + 2), (bx + w, by + 2), (bx + w * .5 + lean, by - hgt * .55),
                    (bx + lean * 1.6, by - hgt), (bx - w * .6 + lean, by - hgt * .5)])
        core = L.poly([(bx - w * .45, by + 2), (bx + w * .45, by + 2), (bx + lean, by - hgt * .55)])
        t = np.clip((by + 2 - L.yy) / hgt, 0, 1)
        col[m] = E[np.clip((t * len(E)).astype(int), 0, len(E) - 1)][m]
        col[core] = N[np.clip((t * 3).astype(int), 0, len(N) - 1)][core]
        m_all |= m
    return m_all, col


def dibujo(L, x0, y0, filas, pal, espejo=False):
    """Pinta a mano un trozo: cada letra es un color de pal, '.' no pinta."""
    for j, fila in enumerate(filas):
        if espejo: fila = fila[::-1]
        for i, ch in enumerate(fila):
            if ch != "." and ch in pal:
                x, y = x0 + i, y0 + j
                if 0 <= x < L.w and 0 <= y < L.h:
                    L.img[y, x] = (*rgb(pal[ch]), 255)


def linea(L, pts, color, grosor=1):
    for (a, b) in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
        for k in range(n + 1):
            x = round(a[0] + (b[0] - a[0]) * k / n); y = round(a[1] + (b[1] - a[1]) * k / n)
            for g in range(grosor):
                if 0 <= x + g < L.w and 0 <= y < L.h:
                    L.img[y, x + g] = (*rgb(color), 255)


def barra(L, a, b, w):
    """Máscara de un segmento grueso de a a b (para patas, palos, brazos)."""
    ax, ay = a; bx, by = b
    px, py = L.xx + .5 - ax, L.yy + .5 - ay
    dx, dy = bx - ax, by - ay
    t = np.clip((px * dx + py * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
    return (px - t * dx) ** 2 + (py - t * dy) ** 2 <= (w / 2) ** 2
