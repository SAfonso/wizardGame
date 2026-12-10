# Familia del juguete de cuerda (T04): su variante, la Tropa de soldaditos de cuerda (V_TROPA). Lienzo de 128x112.
# Tres soldaditos marchando juntos. Cada uno es el soldadito de villanos_hd.soldadito() dibujado de verdad a
# menor escala (no un sprite encogido): la función base se ejecuta sobre un lienzo cuya rejilla está escalada,
# así que hereda cualquier arreglo que se le haga al soldadito y conserva el sombreado y los bordes nítidos.
# Dos ayudas de la base (correa y veta) miran las máscaras por coordenada; mientras se dibuja a escala se cambian
# por sus equivalentes de abajo, que hacen lo mismo pero buscan el píxel que toca en la rejilla escalada.
import math
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd2 import Comp
import villanos_hd as VH


class CompEscala(Comp):
    """Lienzo cuyas coordenadas son las del dibujo original (112x128) pero con menos píxeles.
    deform(x, y) -> (x, y) permite doblar una zona (la pierna que se levanta al marchar)."""
    escala = 1.0
    deform = None

    def __init__(self, w, h):
        s = self.escala
        W, H = int(math.ceil(w * s)), int(math.ceil(h * s)) + 2
        super().__init__(W, H)
        self.iy, self.ix = np.mgrid[0:H, 0:W]
        self.xx = (self.ix + 0.5) / s
        self.yy = (self.iy + 0.5) / s - 2 / s
        if self.deform: self.xx, self.yy = type(self).deform(self.xx, self.yy)

    def color(self, I, ramp, dither=0.35):                                  # el tramado va por píxel de verdad
        k = len(ramp); v = I * (k - 1) + (BAYER[self.iy % 4, self.ix % 4] - .5) * dither
        idx = np.clip(np.round(v), 0, k - 1).astype(int)
        return np.array([rgb(c) for c in ramp[::-1]])[idx]

    def px(self, pts, color):                                               # el píxel más cercano al punto original
        c = rgb(color)
        for x, y in pts:
            d = (self.xx - x) ** 2 + (self.yy - y) ** 2
            k = np.unravel_index(np.argmin(d), d.shape)
            if d[k] > (1.0 / self.escala) ** 2: continue
            self.rgb[k] = c
            if self.dueno[k] < 0: self.dueno[k] = 10 ** 6

    def I_borde(self, m, R=None, **k):                                      # el radio viene en unidades del dibujo original
        return super().I_borde(m, R=None if R is None else max(1.0, R * self.escala), **k)

    def en(self, m, x, y):
        """¿Está el punto (x, y) del dibujo original dentro de la máscara m de la rejilla escalada?"""
        i, j = int(round((y + 2 / self.escala) * self.escala - 0.5)), int(round(x * self.escala - 0.5))
        return 0 <= i < self.h and 0 <= j < self.w and bool(m[i, j])

    def trazo(self, pts, color, solo=None):                                 # línea de un píxel que sigue la deformación
        m = np.zeros((self.h, self.w), bool)
        for a, b in zip(pts, pts[1:]): m |= self.capsula(a, b, 0.56 / self.escala)
        if solo is not None: m &= solo
        self.rgb[m] = rgb(color); self.dueno[m & (self.dueno < 0)] = 10 ** 6


def correa_esc(C, pts, r, ramp, base_I, rnd, perfil):
    """villanos_hd.correa para el lienzo escalado: misma correa, costuras y cantos gastados."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r * 1.8, spec=0.15)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    C.pieza(m, C.color(np.clip(I * 0.45 + base_I * 0.6, 0, 1), ramp, dither=0.25), perfil=perfil)
    for a, b in zip(pts, pts[1:]):                                          # costuras: una puntada cada 2/escala px
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        paso = 2 / C.escala
        for k in range(int(L / paso)):
            t = (k * paso + paso / 2) / L; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            q = (x + nx * (r - 1.1 / C.escala * 0.8), y + ny * (r - 1.1 / C.escala * 0.8))
            if C.en(m, *q): C.px([q], ramp[-3])
    borde = m & ~ndimage.binary_erosion(m)
    ys, xs = np.nonzero(borde)
    for i in rnd.sample(range(len(xs)), len(xs) // 6):                      # cantos gastados
        C.rgb[ys[i], xs[i]] = rgb(ramp[1] if ys[i] < np.mean(ys) else ramp[-2])
    return m


def veta_esc(C, m, x0, ramp, rnd, n=3, amp=0.8):
    """villanos_hd.veta para el lienzo escalado: las vetas recorren la pieza en coordenadas del dibujo original."""
    H0 = int(C.h / C.escala)
    for k in range(n):
        xb = x0 + (k - (n - 1) / 2) * 1.6 + rnd.uniform(-0.3, 0.3); f = rnd.uniform(0.15, 0.3); ph = rnd.uniform(0, 6)
        for y in range(H0):
            x = xb + amp * math.sin(y * f + ph)
            if C.en(m, x, y) and (y + k) % 9 != 0:
                C.px([(x, y)], ramp[-3])
                if C.en(m, x - 1 / C.escala, y) and y % 3 == 0: C.px([(x - 1 / C.escala, y)], ramp[1])


def _paso(levanta, alto):
    """Deformación para marchar: la pierna `levanta` (-1 izquierda, 1 derecha) sube `alto` px con la rodilla."""
    def f(xx, yy):
        lado = np.clip((56 - xx) * levanta * -1 / 3 + 0.5, 0, 1)            # 1 en la pierna que sube, 0 en la otra
        t = np.clip((yy - 86) / 14, 0, 1); t = t * t * (3 - 2 * t)        # empieza bajo la chaqueta
        return xx, yy + alto * t * lado
    return f


def soldadito_a(escala, levanta, alto):
    """Ejecuta el soldadito de villanos_hd en un lienzo escalado y con la pierna levantada."""
    Cls = type("CompSold", (CompEscala,), {"escala": escala, "deform": staticmethod(_paso(levanta, alto))})
    Cls.deform = staticmethod(_paso(levanta, alto))
    viejos = VH.Comp, VH.correa, VH.veta
    VH.Comp, VH.correa, VH.veta = Cls, correa_esc, veta_esc
    try:
        return VH.soldadito()
    finally:
        VH.Comp, VH.correa, VH.veta = viejos


def boca_abierta(S):
    """El de delante canta el paso («¡Un, dos!»): boca abierta bajo el bigote, con labio y dientes."""
    hueco = S.elipse(56, 46.4, 3.0, 2.2)
    S.pieza(hueco, VH.plano_color(S, "#3a1418"), perfil="#2a0e12")
    S.pieza(S.elipse(56, 45.0, 2.4, 0.9) & hueco, VH.plano_color(S, "#f0e8dc"))
    labio = S.elipse(56, 48.6, 2.6, 1.0) & ~hueco
    S.pieza(labio, S.color(S.I_esfera(55.5, 48.2, 2.6, 1.0, spec=0.3), VH.MADERA_P), perfil=VH.MADERA_P[6])


def tropa():
    C = Comp(128, 112)
    # de atrás (más pequeño, arriba a la derecha) a delante (más grande, abajo a la izquierda): van en columna, a paso;
    # la llave de cada uno queda detrás del que le sigue y el fusil del de delante pasa por delante del de atrás
    filas = [(0.50, 72, 0, -1, 14, False), (0.57, 37, 11, -1, 14, False), (0.66, 0, 24, -1, 14, True)]
    previas = np.zeros((C.h, C.w), bool)
    for s, ox, oy, lev, alto, grita in filas:
        S = soldadito_a(s, lev, alto)
        if grita: boca_abierta(S)
        img = S.final(sombras=True)                                         # sombras y perfiles internos del soldadito
        sil = S.dueno >= 0
        m = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
        h, w = sil.shape
        y1, x1 = min(C.h, oy + h), min(C.w, ox + w)
        m[oy:y1, ox:x1] = sil[:y1 - oy, :x1 - ox]
        col[oy:y1, ox:x1] = img[:y1 - oy, :x1 - ox, :3]
        C.pieza(m, col)
        # donde tapa a uno de atrás, su borde se oscurece en su propio tono (perfil), sin tinta dentro
        borde = m & ndimage.binary_dilation(previas & ~m)
        C.rgb[borde] = (C.rgb[borde] * 0.5).astype(np.uint8)
        previas |= m
    return C


GUIONES = {"V_TROPA": tropa}
