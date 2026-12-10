# Villanos 44–55 (tramo 3, el paso helado, final) a doble resolución, con el método de villanos_hd.py y las caras de
# dibujo (docs/estilo.md). Las variantes salen de su base ya hecha a 2x (misma forma y material base, otro matiz y el
# material nuevo encima; nunca recoloreadas enteras). El comportamiento que delata el tipo se ve en el dibujo: muchos
# juntos (setas, tropa, topos, la hidra que multiplica cabezas), te lanza cosas (murciélago de tuercas, cañón de
# cristal, bandido de arena), presume (anguila, ojo) y lejos sin atacar (piedra vigía, medusa de chispas).
# Se registran en GUIONES de villanos_hd.py:
#   herramientas/py src/personajes/hd/villanos_hd.py V_SETAS
import numpy as np, random, math
from contextlib import contextmanager
from scipy import ndimage
from PIL import Image
from arte import rgb, BAYER, INK
from hd import tonos
import hd2
from hd2 import Comp, union_I, mechon, miembro, HIERRO
from villanos_hd import curva, ojo_dibujo, pinta, plano_color, _borde_hacia, _espina, carambano
from villanos_tramo2 import linea_arriba

TINTA = "#17121f"


# ---------------------------------------------------------------- utilidades
class _Mascara(np.ndarray):
    """Máscara de un lienzo a escala: si el dibujo la consulta en un punto suelto (m[int(y), int(x)], en unidades
    del dibujo original), se traduce al píxel que toca."""
    def __array_finalize__(self, obj):
        self._s = getattr(obj, "_s", 1.0)

    def __getitem__(self, k):
        if type(k) is tuple and len(k) == 2 and all(type(v) is int for v in k):
            i = min(max(int(k[0] * self._s), 0), self.shape[0] - 1); j = min(max(int(k[1] * self._s), 0), self.shape[1] - 1)
            return np.ndarray.__getitem__(self, (i, j))
        return np.ndarray.__getitem__(self, k)


class CompE(Comp):
    """El mismo lienzo por piezas, pero el dibujo se describe en las unidades de su lienzo original y se pinta a
    escala s (s < 1: más pequeño, para grupos y cosas lejanas). Las formas se recalculan a su tamaño nuevo (no se
    reduce una imagen), así que ojos y bordes siguen limpios."""
    def __init__(self, w, h, s=1.0):
        W, H = max(1, int(round(w * s))), max(1, int(round(h * s)))
        Comp.__init__(self, W, H)
        self.s = s
        self.pi, self.pj = np.mgrid[0:H, 0:W]
        self.yy = (self.pi + 0.5) / s; self.xx = (self.pj + 0.5) / s

    def _m(self, m):
        m = m.view(_Mascara); m._s = self.s; return m

    def elipse(self, *a, **k): return self._m(Comp.elipse(self, *a, **k))
    def poly(self, pts): return self._m(Comp.poly(self, pts))
    def capsula(self, *a, **k): return self._m(Comp.capsula(self, *a, **k))

    def I_borde(self, m, R=None, **k):
        return Comp.I_borde(self, m, R=None if R is None else max(1.0, R * self.s), **k)

    def color(self, I, ramp, dither=0.35):
        k = len(ramp); v = I * (k - 1) + (BAYER[self.pi % 4, self.pj % 4] - .5) * dither
        idx = np.clip(np.round(v), 0, k - 1).astype(int)
        cols = np.array([rgb(c) for c in ramp[::-1]]); return cols[idx]

    def px(self, pts, color):
        Comp.px(self, [(x * self.s, y * self.s) for x, y in pts], color)

    def trazo(self, pts, color, solo=None):
        pts = [(x * self.s, y * self.s) for x, y in pts]
        for (a, b) in zip(pts, pts[1:]):
            n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
            for k in range(n + 1):
                x = round(a[0] + (b[0] - a[0]) * k / n); y = round(a[1] + (b[1] - a[1]) * k / n)
                if 0 <= x < self.w and 0 <= y < self.h and (solo is None or np.ndarray.__getitem__(solo, (y, x))):
                    Comp.px(self, [(x, y)], color)


@contextmanager
def a_escala(s, *modulos):
    """Mientras dura, los dibujos de esos módulos crean su lienzo a escala s."""
    viejos = [m.Comp for m in modulos]
    for m in modulos: m.Comp = lambda w, h: CompE(w, h, s)
    try:
        yield
    finally:
        for m, v in zip(modulos, viejos): m.Comp = v


class Grupo:
    """Varias figuras en un lienzo: cada una con su tinta por fuera; donde una tapa a otra, la de atrás recibe la
    sombra de contacto (abajo a la derecha) y en vez de tinta la junta es el tono de la de atrás muy oscurecido."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.uint8); self.sil = np.zeros((h, w), bool); self.tin = np.zeros((h, w), bool)
        self.encima = []

    def pon(self, C, x, y, f=1.0, tinte=None):
        """Pone la figura C (lienzo por piezas ya dibujado) con su esquina en (x, y). f < 1 la apaga (más lejos)."""
        img = C.final(); sil = C.dueno >= 0
        tin = (img[..., 3] > 0) & ~sil
        col = img[..., :3].astype(float) * f
        if tinte is not None: col = col * (1 - tinte[1]) + np.array(rgb(tinte[0]), float) * tinte[1]
        H, W = sil.shape
        S = np.zeros((self.h, self.w), bool); T = np.zeros((self.h, self.w), bool); K = np.zeros((self.h, self.w, 3))
        ys, xs = slice(max(0, y), min(self.h, y + H)), slice(max(0, x), min(self.w, x + W))
        ys0, xs0 = slice(ys.start - y, ys.stop - y), slice(xs.start - x, xs.stop - x)
        S[ys, xs] = sil[ys0, xs0]; T[ys, xs] = tin[ys0, xs0]; K[ys, xs] = col[ys0, xs0]
        atras = self.sil & ~S
        d1 = ndimage.shift(S.astype(float), (1.5, 1.2), order=0) > 0
        d2 = ndimage.shift(S.astype(float), (3, 2.4), order=0) > 0
        self.rgb[d1 & atras] = (self.rgb[d1 & atras] * 0.66).astype(np.uint8)
        self.rgb[d2 & atras & ~d1] = (self.rgb[d2 & atras & ~d1] * 0.84).astype(np.uint8)
        junta = T & atras
        self.rgb[junta] = (self.rgb[junta] * 0.42).astype(np.uint8)
        self.rgb[S] = K[S].astype(np.uint8)
        self.tin = (self.tin | T) & ~S & ~self.sil
        self.sil |= S

    def png(self, sombras=True):
        img = np.zeros((self.h, self.w, 4), np.uint8)
        img[self.sil, :3] = self.rgb[self.sil]; img[self.sil, 3] = 255
        img[self.tin, :3] = INK; img[self.tin, 3] = 255
        for f in self.encima: f(img)
        return Image.fromarray(img, "RGBA")


def sin_tinta(C, pintar):
    """Añade algo que se pinta al final, sin tinta alrededor (estelas, brillos de movimiento): pintar(img RGBA)."""
    vieja = C.final

    def final(sombras=True):
        img = vieja(sombras); pintar(img); return img
    C.final = final
    return C


def mezcla(C, m, color, f):
    """Mezcla un color sobre lo pintado, con un factor (número o mapa 0..1)."""
    f = np.broadcast_to(np.asarray(f, float), m.shape)[m][:, None]
    C.rgb[m] = (C.rgb[m] * (1 - f) + np.array(rgb(color), float) * f).astype(np.uint8)


def enfria(ramp, oscuro, claro, fo=0.35, fc=0.3):
    """La misma rampa con las sombras hacia un color y las luces hacia otro (el matiz nuevo de una variante)."""
    out = []
    n = len(ramp)
    for i, c in enumerate(ramp):
        t = i / max(1, n - 1); a = np.array(rgb(c), float)
        a = a * (1 - fo * t) + np.array(rgb(oscuro), float) * fo * t
        a = a * (1 - fc * (1 - t)) + np.array(rgb(claro), float) * fc * (1 - t)
        out.append("#%02x%02x%02x" % tuple(int(v) for v in a))
    return out


GUIONES6 = {}


# ---------------------------------------------------------------- 47 V_TROPA tropa de soldaditos de cuerda, base T04
def tropa():
    """Tres soldaditos de cuerda (T04 tal cual, el mismo juguete) marchando juntos, hombro con hombro: los dos de
    atrás algo más pequeños y apagados, el sargento delante. Muchos juntos → Explosión."""
    import villanos_hd
    with a_escala(0.6, villanos_hd):
        a = villanos_hd.soldadito()
    with a_escala(0.74, villanos_hd):
        c = villanos_hd.soldadito()
        _sargento(c)
    G = Grupo(136, 124)
    G.pon(a, 0, 30, f=0.9)
    G.pon(a, 67, 28, f=0.86)
    G.pon(c, 28, 124 - c.h)
    return G


GUIONES6["V_TROPA"] = tropa


def _rehaz(C, i, m, col, perfil):
    """Vuelve a pintar la pieza i de un lienzo ya dibujado con otra forma, en su mismo sitio del orden: queda delante
    de las piezas anteriores y detrás de las posteriores (las sombras de contacto siguen saliendo bien)."""
    nuevo = m & (C.dueno < i)
    C.rgb[nuevo] = col[nuevo] if col.ndim == 3 else col
    C.dueno[nuevo] = i
    C.piezas[i] = (m.copy(), perfil)


def _sargento(C):
    """El sargento de la tropa está delante del de la izquierda: su llave de cuerda, que en T04 sale de la espalda
    hacia la izquierda, quedaría pintada sobre la casaca del otro como dos medallones: aquí la tapa su cuerpo (la llave
    del de la izquierda sí se ve, entera, por fuera del grupo). Y el fusil se inclina un poco hacia el hombro para no
    cruzar la cara del de la derecha. Lo demás es T04 tal cual. Piezas de soldadito(): 0–6 la llave, 7–12 el fusil."""
    from villanos_hd import ORO, MADERA
    for i in range(13):                                                                 # fuera la llave y el fusil de T04
        q = C.dueno == i; C.rgb[q] = 0; C.dueno[q] = -1
    # la llave queda a su espalda, tapada por el cuerpo (la del de la izquierda sí se ve): sus piezas se quedan vacías
    for i in range(7):
        C.piezas[i] = (np.zeros_like(C.dueno, bool), None)
    # el fusil, apoyado hacia el hombro: pasa por la mano (los dedos siguen por delante) y se aleja de la cara del
    # de la derecha
    eje = lambda y: 88.6 + (y - 75.5) * 0.15                                            # x del eje a la altura y
    p = lambda y: (eje(y), y)
    culata = C.poly([(eje(102) - 3, 102), (eje(100) + 3, 100), (eje(112) + 4, 112), (eje(114) - 3, 114)])
    _rehaz(C, 7, culata, C.color(C.I_borde(culata, spec=0.3), MADERA), MADERA[6])
    _rehaz(C, 8, C.capsula(p(100), p(34), 2.2), C.color(C.I_cil(p(100), p(34), 2.2, spec=0.3), MADERA), MADERA[6])
    _rehaz(C, 9, C.capsula(p(40), p(14), 1.4), C.color(C.I_cil(p(40), p(14), 1.4, spec=0.7), HIERRO), HIERRO[9])
    _rehaz(C, 10, C.poly([(eje(14) - 1.4, 14), (eje(14) + 1.5, 14), (eje(3) + 0.6, 3), (eje(3) - 0.4, 3)]), C.color(C.I_cil(p(14), p(2), 1.4, spec=0.9), HIERRO, dither=0), HIERRO[9])
    for i, y in ((11, 60), (12, 84)):
        _rehaz(C, i, C.capsula((eje(y) - 2.5, y), (eje(y) + 2.5, y), 1), C.color(C.I_cil((eje(y) - 2.5, y), (eje(y) + 2.5, y), 1, spec=0.6), ORO, dither=0), None)


# ---------------------------------------------------------------- 44 V_SETAS corro de setas, base B_SETA
def setas():
    """Tres setas (B_SETA tal cual: la misma seta parda tímida) que asoman juntas del suelo, como hermanas: las dos
    de atrás más pequeñas, la del medio delante; sus montoncitos de tierra se juntan. Muchas juntas → Explosión."""
    import villanos_tramo2
    with a_escala(0.56, villanos_tramo2):
        a = villanos_tramo2.seta()
    with a_escala(0.72, villanos_tramo2):
        c = villanos_tramo2.seta()
    G = Grupo(128, 96)
    G.pon(a, 2, 96 - a.h - 8, f=0.92)
    G.pon(a, 72, 96 - a.h - 6, f=0.9)
    G.pon(c, 30, 96 - c.h)
    return G


GUIONES6["V_SETAS"] = setas


# ---------------------------------------------------------------- 52 V_TOPOS topos autómatas, base B_TOPO
def topos():
    """Tres topos de latón (B_TOPO tal cual) que asoman a la vez de sus montones de tierra, que se juntan en uno:
    los de atrás más pequeños y apagados. Muchos juntos → Explosión."""
    import villanos_tramo2
    figs = []
    for s_, semilla in ((0.54, 1), (0.6, 2), (0.66, 3)):
        with a_escala(s_, villanos_tramo2):
            C = villanos_tramo2.topo()
            _monton_topo(C, random.Random(520 + semilla))
        figs.append(C)
    a, b, c = figs
    G = Grupo(128, 100)                                                                 # escalonados: cada cabeza a la vista
    G.pon(a, 0, 22, f=0.86)
    G.pon(b, 20, 29, f=0.93)
    G.pon(c, 44, 100 - c.h)
    return G


GUIONES6["V_TOPOS"] = topos


def _monton_topo(C, rnd):
    """El topo de B_TOPO tal cual, pero su montón de tierra (que en B_TOPO llega al borde del lienzo y acaba recto)
    se vuelve un montón entero: el borde de abajo curvo e irregular, que sube por los dos lados y redondea las
    puntas, una franja de sombra debajo, terrones sueltos que se han caído rodando y algo más de luz en la frente y
    el hocico para que se lean las gafas y los ojos a su tamaño. Se describe en las unidades de B_TOPO."""
    from villanos_tramo2 import terrones, TIERRA_T, LATON
    rs = np.random.RandomState(rnd.randrange(10 ** 6))
    t = (C.xx - 64) / 62
    ondas = 0.9 * np.sin(C.xx / 5.3 + rnd.uniform(0, 6)) + 0.6 * np.sin(C.xx / 2.4 + rnd.uniform(0, 6))
    yb = 98.0 - 6.0 * np.abs(t) ** 2 + ondas                                             # el borde de abajo del montón
    # las dos puntas, redondas: el montón acaba en una panza, no en cuña
    puntas = C.poly(curva([(19, 0), (19.4, 76), (15.6, 81.4), (12.4, 87), (11.6, 93), (14.4, 97.6), (21, 99.6), (110, 99.6), (120.6, 97.4),
                           (124.4, 92.4), (123.2, 86), (119, 78), (116, 0)], 5))
    fuera = (C.yy > yb) | (~puntas & (C.yy > 72))
    C.rgb[fuera] = 0; C.dueno[fuera] = -1
    sil = C.dueno >= 0
    debajo = sil & (C.yy > yb - 4.2) & (C.yy > 74)                                       # la panza del montón, en sombra
    mezcla(C, debajo, TIERRA_T[7], np.clip((C.yy - (yb - 4.2)) / 4.2, 0, 1) * 0.55)
    # terrones sueltos que han rodado hasta el pie del montón, y alguno ya fuera
    lista = []
    for x in (20, 34, 52, 79, 101, 114):
        x += rnd.uniform(-3, 3); y = 98.0 - 6.0 * abs((x - 64) / 62) ** 2 - rnd.uniform(0.6, 1.8)
        lista.append((x, y, rnd.uniform(2.4, 3.6), rnd.uniform(1.7, 2.4)))
    terrones(C, lista, TIERRA_T, rnd)
    # luz en la frente y en el hocico (la cabeza de latón, no las gafas): las gafas se recortan sobre algo claro
    cab = C.poly(curva([(26, 52), (28, 40), (36, 32), (48, 30), (58, 36), (62, 48), (58, 60), (46, 66), (32, 64)], 8))
    i_cab = next(i for i, (m, _) in enumerate(C.piezas) if m.shape == cab.shape and (m == cab).all())
    lat = C.dueno == i_cab
    luz = np.clip(1 - ((C.xx - 42) / 13) ** 2 - ((C.yy - 33.4) / 4.2) ** 2, 0, 1) + np.clip(1 - ((C.xx - 38) / 10) ** 2 - ((C.yy - 56.6) / 4.4) ** 2, 0, 1)
    mezcla(C, lat & (luz > 0), LATON[1], np.clip(luz, 0, 1) * 0.55)


# ---------------------------------------------------------------- 45 V_VIGIA_PIEDRA piedra vigía (128x104), base C26
def vigia_piedra():
    """En el sitio del Ascua vigía (C26: el mismo peñasco nevado azulado por la distancia, el poste con su banderín y
    la niebla baja por delante), una roca vieja con ojos, pequeña porque está lejos: canto rodado gris con musgo y
    líquenes, un gorrito de nieve y la base hundida en la nieve. El Abuelo de la loma: párpados pesados de sueño,
    cejas de musgo que le caen sobre los ojos, nariz de bola de piedra y un bigote de musgo; mira al frente sin
    moverse. Lejos y sin atacar → Disparo."""
    from villanos_tramo4 import vigia_penasco, lejania
    from villanos_tramo3 import roca_g, contacto, NIEVE, PIEDRA_G
    from villanos_hd import MUSGO
    C = Comp(128, 104); rnd = random.Random(45); rs = np.random.RandomState(45)
    # el peñasco de C26 con la ladera derecha de canto irregular (un rellano donde se clava el poste, un escalón y
    # una panza), y el poste que baja hasta meterse en la roca
    pen = vigia_penasco(C, rnd, contorno=[(28, 94), (32, 78), (40, 66), (52, 59), (66, 57), (80, 60), (88, 63.6), (93.4, 68.4),
                                           (97.4, 69.8), (100.4, 72.4), (101.0, 76.6), (104.4, 79.0), (104.2, 82.4), (107.0, 84.0), (107.8, 87.4), (110.8, 89.6), (108, 95)],
                        pie_poste=74)
    roc = roca_g(C, [(44, 60), (42, 48), (46, 37), (55, 29), (66, 27), (77, 30), (85, 39), (87, 50), (85, 60), (66, 62.6)], rnd, 6, 1.0,
                 mordiscos=[(85, 36, 2.0)], grietas=2, ramp=PIEDRA_G, R=9)
    lejania(C, roc, 0.22)                                                              # está lejos: también se azula
    contacto(C, roc, pen, 2, 0.62)
    # el gorrito de nieve en la coronilla, que cuelga un poco por el lado de la luz
    nv, In = union_I(C, [(60, 30.4, 9, 3.4), (69, 29.0, 8, 3.6), (53, 32.6, 4, 2.4)], spec=0.2)
    nv &= roc | (C.yy < 31)
    C.pieza(nv, C.color(np.clip(In * 0.6 + 0.4, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[6])
    # musgo en la cara de sombra y abajo, y manchas de liquen claro (lleva mil años quieto)
    for x0, y0, w in ((83, 50, 4), (48, 58, 5)):
        for k in range(int(w * 1.6)):
            mechon(C, x0 + rnd.uniform(-w / 2, w / 2), y0 + rnd.uniform(-1.2, 1.2), -math.pi / 2 + rnd.uniform(-0.8, 0.8), rnd.uniform(1.2, 2.2), 1.0, MUSGO[:3] + MUSGO[2:], MUSGO[5])
    for x, y in ((50, 40), (79, 36), (55, 54), (77, 55)):
        C.px([(x, y), (x + 1, y), (x, y + 1)], "#d4d8a8")
    LIQ = tonos(["#ffffff", "#eef0e0", "#d4d8c0", "#b0b49c", "#888c78", "#626652"], 8)  # cejas y bigote de liquen blanco
    # la cara de abuelo: ojos grandes con el párpado muy pesado, caído hacia fuera (sueño y paciencia), iris
    # amarillo verdoso como el de antes, mirando al frente
    for x0, s_ in ((57.4, 1), (72.6, -1)):
        mo = ojo_dibujo(C, x0, 45.4, 5.6, 5.0, ["#fbffe0", "#eaf4a0", "#c8dc60", "#94b034", "#5c7a1e", "#2c400c"], s_,
                        ceno=0.5, inclina=-0.32, almendra=0.3, iris_t=0.92, pupila_t=0.8, mira=(0.0, 0.4), pupila="#1a2008",
                        blanco=("#fbfcf4", "#e8ecdc", "#b8bca8"), linea=TINTA, solo=roc)
        linea_arriba(C, mo)
        # ceja de abuelo: un mechón grande de liquen blanco, poblado, que cae por fuera sobre el ojo
        ce = C.poly(curva([(x0 + s_ * 5.0, 38.6), (x0 + s_ * 1.0, 35.4), (x0 - s_ * 4.0, 35.0), (x0 - s_ * 8.0, 37.4), (x0 - s_ * 9.8, 43.0),
                           (x0 - s_ * 7.0, 41.4), (x0 - s_ * 3.6, 39.8), (x0 + s_ * 1.0, 39.8), (x0 + s_ * 5.0, 40.8)], 4))
        C.pieza(ce, C.color(np.clip(0.95 - (C.yy - 38.4) / 7 + (64 - C.xx) / 80, 0, 1), LIQ, dither=0.2), perfil=LIQ[6])
        for k in range(3):
            C.trazo([(x0 - s_ * (k * 2.6 - 1.6), 36.6), (x0 - s_ * (k * 2.6 + 0.6), 39.4)], LIQ[4], solo=ce)
    # nariz de bola: un canto redondo con su luz y su sombra sobre la cara
    nar = C.elipse(65, 51.0, 4.0, 3.0)
    C.oscurece(C.elipse(66.4, 52.8, 4.0, 3.0) & roc & ~nar, 0.72)
    C.pieza(nar, C.color(np.clip(C.I_esfera(63.6, 49.8, 4.4, 3.4, spec=0.35) * 0.9 + 0.14, 0, 1), PIEDRA_G, dither=0.2), perfil=PIEDRA_G[7])
    lejania(C, nar, 0.22)
    # el bigote de liquen blanco, que le tapa la boca y cae a los lados (de abuelo)
    big = C.poly(curva([(65, 53.6), (70, 54.0), (74.0, 56.4), (76.0, 61.4), (72.6, 59.6), (68.6, 58.8), (65, 59.6), (61.4, 58.8),
                        (57.4, 59.6), (54.0, 61.4), (56.0, 56.4), (60, 54.0)], 4))
    C.pieza(big, C.color(np.clip(0.9 - (C.yy - 53) / 7 + (64 - C.xx) / 60, 0, 1), LIQ, dither=0.2), perfil=LIQ[6])
    for x in (58.6, 61.6, 64.4, 67.4, 70.4):
        C.trazo([(x, 55.4), (x + (x - 65) * 0.3, 58.6)], LIQ[4], solo=big)
    # el pie del poste, clavado en la nieve del rellano: un montoncito de nieve que lo abraza, con la sombra del
    # poste (la luz viene de la izquierda) y un filo oscuro donde la madera entra en la nieve
    pie, Ip = union_I(C, [(97.0, 70.6, 3.4, 2.8), (94.0, 72.4, 3.2, 1.8), (100.6, 72.6, 3.0, 2.0)], spec=0.2)
    pie &= pen | (C.yy < 73.4)
    C.pieza(pie, C.color(np.clip(Ip * 0.55 + 0.45, 0, 1), NIEVE, dither=0.25), perfil=NIEVE[5])
    C.px([(95.6, 68.6), (96.6, 68.4), (97.6, 68.6)], NIEVE[6])                       # donde la madera entra en la nieve
    for x, y in ((98.6, 69.4), (99.6, 70.2), (100.6, 71.0), (99.6, 71.2), (101.4, 71.8)):
        C.px([(x, y)], NIEVE[4])                                                     # la sombra del poste
    contacto(C, pie, pen & ~pie, 1, 0.78)
    # el ventisquero de la base: nieve aplastada por el viento, baja y alargada, con el lomo ondulado, la cornisa que
    # vuela un poco por la izquierda (de donde sopla) y las sombras azuladas debajo del lomo y en los surcos
    top = lambda x: 90.2 + 2.0 * math.sin(x / 9.0 + 0.4) + 0.9 * math.sin(x / 3.7 + 1.3) + max(0.0, abs(x - 64) - 50) ** 1.5 * 0.26
    xs_ = np.arange(5, 122.01, 3.0)
    arriba = [(x, top(x)) for x in xs_]
    abajo = [(123.8, 97.6), (123.0, 100.4), (118, 101.8), (64, 102.2), (10, 101.8), (4.4, 100.6), (3.4, 97.6)]
    ven = C.poly(arriba + abajo)
    T = np.array([top(x) for x in C.xx[0]])[None, :]
    prof = C.yy - T                                                                    # cuánto por debajo del lomo
    surco = np.sin(C.xx / 6.2 - prof * 0.9) * np.clip(prof / 3, 0, 1)                   # ondas que deja el viento
    Iv = 0.98 - np.clip(prof, 0, 10) / 10 * 0.58 + (64 - C.xx) / 300 - 0.08 * np.clip(surco, 0, 1)
    Iv -= (0.26 + 0.14 * np.sin(C.xx / 7.0)) * ((prof > 1.4) & (prof < 3.6))           # sombra azul bajo la cornisa
    C.pieza(ven, C.color(np.clip(Iv, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[5])
    C.rgb[ven & (prof < 1.0)] = rgb(NIEVE[0])                                         # el filo del lomo, a la luz
    C.rgb[ven & (prof >= 3.4) & (prof < 4.2) & (np.sin(C.xx / 2.3) > 0.1)] = rgb(NIEVE[2])   # el labio de la cornisa
    for x0 in (22, 47, 76, 101):                                                       # surcos del viento, largos y planos
        C.trazo(curva([(x0, top(x0) + 6.0), (x0 + 6, top(x0) + 6.6), (x0 + 13, top(x0) + 6.2)], 3, cerrada=False), NIEVE[4], solo=ven & (prof > 4.5))
    for x, y in ((14, 95), (39, 97), (58, 95.4), (88, 96.6), (112, 95)):
        C.px([(x, y)], "#ffffff")
    contacto(C, ven, pen, 2, 0.7)
    return C


GUIONES6["V_VIGIA_PIEDRA"] = vigia_piedra


# ---------------------------------------------------------------- 49 V_ESC_HIELO escarabajo de escarcha (128x96), base T12
def esc_hielo():
    """El escarabajo de hojalata (T12), la misma forma y la misma chapa, helado: las sombras y los reflejos de la
    chapa se enfrían al azul, una costra de escarcha moteada por arriba, escarcha en plumitas que sale de los cantos
    y de la costura, un gorrito de nieve en lo alto del caparazón y carámbanos colgando del canto de abajo; escarcha en
    las rodillas. El Blindado: muy ufano de su coraza, ojos azul hielo entornados de suficiencia, cejas de chapa
    rectas y la boquita de juguete con media sonrisa. Caparazón → Golpe; a ras de suelo → Bajo."""
    import villanos_hd
    from villanos_tramo3 import NIEVE
    # la chapa sigue siendo la de T12 (blanca en el brillo, con su degradado): solo las sombras y la luz rebotada se
    # van al azul frío
    HOJA_F = enfria(villanos_hd.HOJA, "#163a78", "#ffffff", fo=0.3, fc=0.0)
    rnd = random.Random(49); rs = np.random.RandomState(49)

    def encima(C, cap, pro):
        # la escarcha solo arriba y en los bordes: placas blancas que se pegan al canto de chapa, más anchas en lo
        # alto (donde se posa) y estrechas por los lados; por dentro, la chapa brillante queda a la vista
        dt = ndimage.distance_transform_edt(cap)
        ruido = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.6); ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
        ancho = np.where(C.yy < 30, 4.4, np.where(C.yy < 44, 2.6, 1.4)) + ruido * 1.3
        placas = cap & (dt < ancho) & (C.yy < 54) & ~(np.abs(C.xx - 64.5) < 1.2)
        placas = ndimage.binary_opening(placas) & placas
        Ip = np.clip(0.95 - (C.yy - 16) / 60 - np.clip(dt - 1, 0, 6) * 0.04 + (64 - C.xx) / 260, 0, 1)
        pinta(C, placas, C.color(Ip, NIEVE, dither=0.3))
        abajo = placas & ~np.roll(placas, -1, 0) & cap                                  # el canto de la placa, con su sombra
        C.rgb[abajo] = rgb(NIEVE[4])
        C.oscurece(np.roll(abajo, 1, 0) & cap & ~placas, 0.8)
        junta = placas & (np.abs(ndimage.sobel(ruido, 1)) > 0.55) & (dt > 1.5) & (rs.rand(C.h, C.w) < 0.5)
        C.rgb[junta] = rgb(NIEVE[3])                                                     # juntas entre placas
        # plumitas de escarcha que salen del borde de las placas hacia la chapa
        ys, xs = np.where(abajo & (C.yy < 46))
        for k in rs.choice(len(xs), min(len(xs), 26), replace=False):
            a = rnd.uniform(math.pi * 0.25, math.pi * 0.75); L = rnd.uniform(1.2, 2.6)
            C.trazo([(xs[k], ys[k]), (xs[k] + math.cos(a) * L, ys[k] + math.sin(a) * L)], "#f4fbff", solo=cap)
        # copos: dos estrellitas de hielo pegadas a la escarcha del borde, no en medio de la chapa
        for x, y in ((31, 49), (95, 35)):
            for a in range(6):
                t = a * math.pi / 3
                C.trazo([(x, y), (x + math.cos(t) * 3.2, y + math.sin(t) * 3.2)], "#ffffff", solo=cap)
        # nieve en lo alto del caparazón, a los dos lados de la llave
        for x0, d in ((50, -1), (78, 1)):
            nv, In = union_I(C, [(x0, 18.4, 10, 4.2), (x0 + d * 9, 21.6, 7, 3.6), (x0 - d * 6, 18.0, 5, 3.0), (x0 + d * 15, 26.4, 4, 2.8)], spec=0.2)
            nv &= cap | (C.yy < 19)
            C.pieza(nv, C.color(np.clip(In * 0.6 + 0.42, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[6])
        # carámbanos que cuelgan del canto de abajo de los élitros
        for x, L, W in ((32, 7, 1.8), (42, 10, 2.2), (53, 6, 1.6), (76, 8, 2.0), (87, 11, 2.3), (96, 6, 1.6)):
            ys_ = np.where(cap[:, int(x)])[0]
            carambano(C, x, ys_.max() - 0.5, L, W)

    def cara(C, cab):
        for x0, s_ in ((56.4, 1), (71.6, -1)):
            mo = ojo_dibujo(C, x0, 81.6, 5.8, 6.2, ["#ffffff", "#d8f4ff", "#8cd0f4", "#4a92d0", "#2a5a9e", "#142e5a"], s_,
                            ceno=0.42, inclina=0.05, mejilla=0.12, almendra=0.35, iris_t=0.95, mira=(0.3, 0.2), pupila="#0a1430",
                            blanco=("#ffffff", "#eef6ff", "#b8c8dc"), linea=TINTA, solo=cab)
            linea_arriba(C, mo)
            # ceja de chapa recta y baja: «a mí no me abolla nadie»
            ce = C.poly(curva([(x0 + s_ * 6.0, 75.6), (x0 + s_ * 1.0, 74.8), (x0 - s_ * 4.4, 74.6), (x0 - s_ * 6.6, 75.2),
                               (x0 - s_ * 4.4, 76.8), (x0 + s_ * 1.0, 77.0), (x0 + s_ * 5.4, 77.6)], 4)) & cab
            pinta(C, ce, C.color(np.clip(0.95 - (C.yy - 74.6) / 4, 0, 1), HOJA_F, dither=0))
            C.rgb[_borde_hacia(ce, 0, 1) | _borde_hacia(ce, 0, -1)] = rgb(HOJA_F[8])
        # la boquita de juguete, cerrada en media sonrisa ufana, con un diente de chapa asomando
        boca = C.poly(curva([(58.0, 88.4), (62, 89.6), (66, 89.6), (70.6, 87.6), (69.6, 90.2), (66, 91.6), (61.6, 91.4)], 5)) & cab
        pinta(C, boca, C.color(np.clip(0.8 - (C.yy - 89) / 4, 0, 1), tonos(["#d0607a", "#a03050", "#601530", "#30081a"], 5), dither=0))
        C.trazo(curva([(57.4, 88.0), (62, 89.2), (66, 89.2), (71.0, 87.0)], 3, cerrada=False), TINTA)
        C.px([(71.6, 86.4)], TINTA)
        di = C.poly([(64.0, 89.4), (66.8, 89.3), (66.6, 91.2), (64.2, 91.2)])
        pinta(C, di, plano_color(C, "#f4f8ff"))

    C = villanos_hd.escarabajo({"cap": HOJA_F, "encima": encima, "cara": cara})
    # el frío también en la cabeza y en las patas: las sombras de la chapa, al azul (los ojos no se tocan)
    sil = C.dueno >= 0
    fuera = sil & (C.yy > 52) & ~C.elipse(56.4, 81.6, 6.4, 7.0) & ~C.elipse(71.6, 81.6, 6.4, 7.0) & ~C.elipse(64, 91, 9, 4)
    L = C.rgb.astype(float).mean(axis=2) / 255
    mezcla(C, fuera, "#1a3a70", np.clip(0.5 - L, 0, 0.5) / 0.5 * 0.4)
    # escarcha en las rodillas y en el pronoto
    for d in (-1, 1):
        for rx, ry in ((30, 56), (34, 76), (48, 84)):
            x = 64 + d * (64 - rx)
            C.trazo([(x - 2, ry - 2.2), (x + 1, ry - 2.6)], "#f4fbff", solo=sil)
    C.trazo(curva([(46, 62), (54, 58.6), (64, 58.0)], 3, cerrada=False), "#f4fbff", solo=sil)
    return C


GUIONES6["V_ESC_HIELO"] = esc_hielo


# ---------------------------------------------------------------- 50 V_CANON_CRISTAL cañoncito de cristal (128x112), base C28
def esquirla(C, x, y, ang, L, W):
    """Una esquirla de cristal que vuela: rombo alargado con la cara de la luz clara y la arista blanca."""
    from villanos_tramo3 import prisma
    ux, uy = math.cos(ang), math.sin(ang)
    return prisma(C, (x - ux * L / 2, y - uy * L / 2), ang, L, W)


def canon_cristal():
    """El Cañoncito de hierro de C28 tal cual (la misma forma, el mismo hierro, el mismo ojo de mirilla) al que le
    brotan cristales violeta: el hierro con los reflejos tirando a violeta, la boca rajada con una corona de
    cristales que le crece alrededor, drusas que salen de las grietas del tubo y de la culata; la mirilla, de
    cristal. Dispara esquirlas: una asoma en la boca y dos salen volando hacia ti con su estela de brillos; la pila
    de balas es un montón de cristales. Cristal → Vapor; de frente → Medio; te dispara → Escudo."""
    from hd2 import canon
    from villanos_tramo3 import prisma, CRISTAL

    def drusa(C, x, y, angs, rnd):
        """Racimo de cristales que brota de una grieta: la boca oscura con el canto levantado y los prismas que salen
        de dentro (sin halo redondo alrededor)."""
        boca = C.poly(curva([(x - 4.4, y + 0.6), (x - 1.6, y - 1.8), (x + 2.6, y - 1.4), (x + 4.6, y + 0.8), (x + 1.0, y + 2.6), (x - 2.4, y + 2.2)], 4))
        pinta(C, boca, plano_color(C, "#241634"))
        C.rgb[_borde_hacia(boca, 0, 1) & boca] = rgb("#e0d8f0")
        for a, L, W in angs:
            prisma(C, (x + math.cos(a) * -1.2, y + math.sin(a) * -1.2), a, L, W)
        # el violeta se refleja en el hierro justo al lado de la grieta
        mezcla(C, (C.dueno >= 0) & C.elipse(x + 1, y + 2.4, 5, 2.0) & ~boca, "#9a5ae0", 0.3)
    C = canon(); rs = np.random.RandomState(50); rnd = random.Random(50)
    cy = 58
    for x, y in [(108, 16), (107, 15), (109, 15), (108, 14), (105, 12), (112, 13), (110, 9), (106, 15), (4, 44), (6, 40), (3, 36), (8, 34), (5, 31)]:
        C.dueno[y, x] = -1                                                             # fuera la chispa y el humo negro
    # la mirilla, de cristal violeta
    lente = C.elipse(97.5, 51, 5.2, 4.9)
    for a, b in (("#ffcf5a", "#fbeeff"), ("#ff9a2a", "#dcb0ff"), ("#c8501a", "#a464f0"), ("#7a2810", "#5a2496")):
        sel = lente & np.all(np.abs(C.rgb.astype(int) - np.array(rgb(a))) < 40, axis=2)
        C.rgb[sel] = rgb(b)
    # el hierro, con los reflejos y las sombras tirando a violeta (sigue siendo hierro)
    cuerpo = C.dueno >= 0
    L = C.rgb.astype(float).mean(axis=2) / 255.0
    mezcla(C, cuerpo, "#3a1e64", np.clip(0.45 - L, 0, 0.45) / 0.45 * 0.3)
    mezcla(C, cuerpo, "#f0dcff", np.clip(L - 0.5, 0, 0.5) / 0.5 * 0.3)
    # la boca rajada: grietas que salen del brocal, y la corona de cristales que brota alrededor de la boca
    for pts in ([(26, 40), (30, 37), (33, 39)], [(27, 76), (31, 79), (34, 77)], [(28, 48), (33, 46)]):
        C.trazo([(x + 1, y + 1) for x, y in pts], "#d8b8ff", solo=cuerpo); C.trazo(pts, "#140a20", solo=cuerpo)
    for x, y, angs in [(22, 39, [(-2.2, 12, 2.8), (-1.6, 9, 2.4), (-2.8, 7, 2.0)]),
                       (22, 78, [(2.3, 11, 2.6), (1.8, 8, 2.2), (2.9, 7, 2.0)]),
                       (17, 40, [(-2.6, 8, 2.2), (-3.0, 6, 1.8)])]:
        drusa(C, x, y, angs, rnd)
    # drusas que salen de las grietas del tubo y de la culata
    for x, y, angs in [(48, 36, [(-1.7, 13, 3.2), (-1.2, 9, 2.4), (-2.2, 8, 2.2)]),
                       (80, 34, [(-1.4, 11, 2.8), (-1.9, 8, 2.2)]),
                       (66, 80, [(1.6, 8, 2.2), (2.1, 6, 1.8)]),
                       (112, 64, [(-0.4, 9, 2.4), (0.3, 7, 2.0)])]:
        drusa(C, x, y, angs, rnd)
    # la pila de balas: un montón de cristales
    for x, y, angs in [(116, 104, [(-1.6, 10, 2.8), (-1.1, 8, 2.4), (-2.1, 8, 2.4), (-0.6, 6, 2.0), (-2.6, 6, 2.0)])]:
        bm = C.elipse(x, y + 1.5, 9, 3.2)
        C.dueno[(C.dueno >= 0) & C.elipse(117.6, 100, 12, 11) & (C.yy > 89) & ~C.elipse(84, 90, 6, 20) & ~C.elipse(104, 90, 6, 20)] = -1
        for a, L_, W in angs:
            prisma(C, (x + math.cos(a) * -1.0, y + math.sin(a) * -1.0), a, L_, W)
    # la esquirla que asoma en la boca y las que salen disparadas hacia ti, con su estela de brillos
    inte = C.elipse(19, cy, 6, 19)
    ins = C.poly([(14, cy + 2), (20, cy - 4), (25, cy + 1), (19, cy + 7)]) & inte
    pinta(C, ins, C.color(np.clip(0.9 - (C.xx - 14) / 14, 0, 1), CRISTAL, dither=0))
    esquirla(C, 8, 26, 2.9, 12, 2.6)
    esquirla(C, 7, 72, 3.0, 10, 2.2)

    def estela(img):
        for (x0, y0), (x1, y1) in (((15, 25), (27, 22)), ((13, 71), (25, 69))):
            for k in range(6):
                t = k / 5; x = int(round(x0 + (x1 - x0) * t)); y = int(round(y0 + (y1 - y0) * t))
                if img[y, x, 3] == 0 and k % 2 == 0:
                    img[y, x] = (*rgb("#e8d0ff"), 255)
        for x, y in ((28, 30), (4, 50), (30, 84)):
            for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                if img[y + dy, x + dx, 3] == 0: img[y + dy, x + dx] = (*rgb("#ffffff" if (dx, dy) == (0, 0) else "#d8b8ff"), 255)
    return sin_tinta(C, estela)


GUIONES6["V_CANON_CRISTAL"] = canon_cristal


# ---------------------------------------------------------------- 46 V_MURC_HOJALATA murciélago de hojalata (128x96), base T08
HOJALATA_M = tonos(["#ffffff", "#eef0f6", "#d0d4e0", "#acb2c4", "#888ea4", "#686c84", "#4c4e66", "#34344a", "#202032"], 12)
ACERO_T = tonos(["#e8ecf4", "#b8bece", "#8a90a6", "#62687e", "#42465a", "#282a3a"], 8)


def tuerca(C, x, y, r, rot, f=1.15):
    """Una tuerca de hierro: hexágono con su agujero, la cara de arriba a la luz y el canto en sombra."""
    pts = [(x + math.cos(rot + k * math.pi / 3) * r, y + math.sin(rot + k * math.pi / 3) * r * 0.92) for k in range(6)]
    m = C.poly(pts)
    C.pieza(m, C.color(np.clip(C.I_esfera(x - r * 0.4, y - r * 0.5, r * 1.6, r * 1.6, spec=0.6) * f, 0, 1), ACERO_T, dither=0.1), perfil=ACERO_T[7])
    for k in range(6):                                                                 # las aristas de las caras
        a = rot + k * math.pi / 3 + math.pi / 6
        C.px([(x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.76)], ACERO_T[0] if math.sin(a) < 0 else ACERO_T[5])
    ag = C.elipse(x, y, r * 0.42, r * 0.4)
    pinta(C, ag, plano_color(C, "#141420"))
    C.rgb[ag & ~np.roll(ag, -1, 0)] = rgb(ACERO_T[2])                                   # la rosca de dentro, con luz abajo
    return m


def murc_hojalata():
    """El Murciélago de escarcha (T08) tal cual (la misma forma, el mismo pelaje y la misma cara burlona), con las
    alas de hojalata: cada faceta del hielo es ahora una placa de chapa con su brillo, unidas por costuras con
    remaches (y huecos donde ya se le cayó alguno). En vez de carámbanos y copos, se le caen tuercas: te las tira
    desde arriba, a puñados, con su estela. Hojalata → Rayo; vuela → Alto; te lanza cosas → Escudo."""
    import villanos_hd
    from villanos_hd import _bez
    C = villanos_hd.murcielago(); rnd = random.Random(46); rs = np.random.RandomState(46)
    alas = np.zeros((C.h, C.w), bool); huesos_m = np.zeros((C.h, C.w), bool)
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        hombro = (X(10), 44); codo = (X(28), 25)
        puntas = [(X(62), 13), (X(61), 39), (X(49), 58), (X(32), 63)]
        borde = [hombro, (X(19), 31), codo] + _bez(codo, (X(46), 14), puntas[0], 8)[1:]
        for a, b, tira in [(puntas[0], puntas[1], 0.32), (puntas[1], puntas[2], 0.34), (puntas[2], puntas[3], 0.36)]:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            borde += _bez(a, (mx + (codo[0] - mx) * tira, my + (codo[1] - my) * tira), b, 8)[1:]
        borde += _bez(puntas[3], (X(22), 52), (X(9), 56), 8)[1:]
        memb = C.poly(borde)
        hs = [(hombro, codo, 2.8, 2.2)] + [(codo, p_, 1.9, 0.9) for p_ in puntas]
        hm = np.any([C.capsula(a, b, r0, r1) for a, b, r0, r1 in hs], axis=0)
        un = C.elipse(codo[0] + d * 0.2, codo[1] - 3.6, 2.6, 4.6)
        chapa = memb & ~hm & ~un
        # placas de chapa: cada una con su plano, el brillo especular y la luz rebotada cálida abajo
        sem = []
        while len(sem) < 9:
            px_, py_ = rnd.uniform(64 + min(d * 12, d * 62), 64 + max(d * 12, d * 62)), rnd.uniform(12, 62)
            if memb[int(py_), int(px_)]: sem.append((px_, py_))
        dist = np.stack([np.hypot(C.xx - sx_, (C.yy - sy_) * 1.2) for sx_, sy_ in sem])
        lab = np.argmin(dist, axis=0)
        I = np.zeros((C.h, C.w))
        for k in range(len(sem)):
            nx, ny = rnd.uniform(-0.6, 0.5), rnd.uniform(-0.6, 0.4)
            I[lab == k] = C._I(np.array(nx), np.array(ny), np.array(1.0), spec=0.5, brillo=10)
        G = C.I_esfera(64 + d * 30, 24, 42, 42, spec=0.4)
        I = np.clip(I * 0.5 + G * 0.45 + 0.04 - np.clip((C.yy - 24) / 40, 0, 1) * 0.12, 0, 1)
        C.rgb[chapa] = C.color(I, HOJALATA_M, dither=0.25)[chapa]
        mezcla(C, chapa & (C.yy > 46), "#c8a070", np.clip((C.yy - 46) / 20, 0, 1) * 0.3)
        # costuras entre placas: una línea hundida con el labio de luz y remaches a lo largo (alguno falta)
        corte = chapa & ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, d, 1))) & ndimage.binary_erosion(memb, iterations=1)
        C.rgb[np.roll(corte, 1, 0) & chapa & ~corte] = rgb(HOJALATA_M[2])
        C.rgb[corte] = rgb(HOJALATA_M[8])
        ys, xs = np.where(corte & ndimage.binary_erosion(chapa, iterations=2))
        usados = []
        for k in rs.permutation(len(xs)):
            x, y = xs[k] + 0.5, ys[k] + 0.5
            if any(abs(x - u) + abs(y - v) < 6 for u, v in usados): continue
            usados.append((x, y))
            if rs.rand() < 0.18:                                                       # el agujero del remache que se cayó
                C.px([(x, y)], "#141420"); C.px([(x - 1, y - 1)], HOJALATA_M[7])
            else:
                C.px([(x, y)], HOJALATA_M[0]); C.px([(x + 1, y + 1)], HOJALATA_M[7])
        # el canto de chapa doblada por el borde de salida, y un par de abolladuras
        filo = chapa & ~ndimage.binary_erosion(memb) & (C.yy > 28)
        C.rgb[filo] = rgb(HOJALATA_M[3])
        for x, y in ((X(44), 30), (X(36), 46)):
            h = C.elipse(x, y, 2.6, 2.0) & chapa
            C.oscurece(h & (C.xx + C.yy < x + y), 0.72); mezcla(C, h & (C.xx + C.yy > x + y + 1), "#ffffff", 0.35)
        alas |= memb; huesos_m |= hm | un
    # fuera los carámbanos y los copos (lo que cuelga por debajo de las alas y no es el murciélago)
    cuerpo = C.elipse(64, 52, 13, 15) | C.elipse(64, 32, 14.6, 12.6) | (C.elipse(64, 70, 9, 6) & (C.yy < 75)) | C.elipse(64, 18, 20, 16)
    sobra = (C.dueno >= 0) & ~(alas | ndimage.binary_dilation(cuerpo, iterations=1))
    sobra |= (C.dueno >= 0) & alas & np.all(np.abs(C.rgb.astype(int) - np.array(rgb(villanos_hd.HIELO_A[10]))) < 12, axis=2) & ~huesos_m
    C.dueno[sobra] = -1
    i_ala = [i for i, (m, p) in enumerate(C.piezas) if m.sum() > 600 and (m & alas).sum() > 0.9 * m.sum()]
    for d, i in zip((-1, 1), i_ala[:2]):
        C.dueno[C.piezas[i][0] & ~huesos_m & (C.dueno >= 0)] = i
    # las tuercas que suelta, cayendo hacia ti; una todavía en las garras
    for x, y, r, rot in ((30, 74, 4.4, 0.3), (93, 80, 4.2, 0.9), (50, 88, 3.8, 0.5), (107, 66, 3.4, 0.1), (75, 91, 3.4, 0.7)):
        tuerca(C, x, y, r, rot)
    tuerca(C, 64.4, 74.0, 3.0, 0.2)
    # el iris, de latón (la misma cara burlona de la familia)
    ojos = C.elipse(57.8, 29.6, 6.6, 5.6) | C.elipse(70.2, 29.6, 6.6, 5.6)
    for a, b in zip(["#f0fcff", "#b8ecff", "#6ccaf6", "#3496dc", "#1e62b0", "#10346e"], ["#fffbe0", "#ffe9a0", "#f4c860", "#d8a038", "#a06a20", "#523410"]):
        sel = ojos & np.all(np.abs(C.rgb.astype(int) - np.array(rgb(a))) < 10, axis=2)
        C.rgb[sel] = rgb(b)

    def estela(img):
        for x, y in ((30, 74), (92, 80), (50, 88), (106, 66), (74, 92)):
            for dx in (-1.6, 1.6):
                for k in range(3):
                    yy, xx = int(y - 6 - k * 2), int(x + dx)
                    if 0 <= yy and img[yy, xx, 3] == 0 and k != 1:
                        img[yy, xx] = (*rgb("#c8d0e4" if k == 0 else "#8a92ac"), 255)
    return sin_tinta(C, estela)


GUIONES6["V_MURC_HOJALATA"] = murc_hojalata


# ---------------------------------------------------------------- 48 V_ANGUILA_R anguila relámpago (128x96), base B_ANGUILA
def destello(C, x, y, L, color="#ffffff", punta="#bff4ff"):
    """Destello de cuatro puntas (presume)."""
    C.px([(x, y)], color)
    for k in range(1, L + 1):
        c = color if k < L else punta
        C.px([(x + k, y), (x - k, y), (x, y + k), (x, y - k)], c)


def anguila_r():
    """La Anguila de tormenta (B_ANGUILA) tal cual, la misma forma estirada y la misma piel, pero hecha de luz: el
    lomo se aclara al azul eléctrico y las luces al blanco, las rayas de chispa se encienden enteras con su halo, y
    le saltan chispas por todo el cuerpo. La Estirada presume: párpado a media asta de creída con pestañas, iris de
    chispa cian y destellos alrededor de su figura. Lo eléctrico → Tierra; de frente → Medio; presume → Mutación."""
    import villanos_tramo2 as t2
    C = t2.anguila(); rnd = random.Random(48)
    sil = C.dueno >= 0
    cab = C.poly(curva([(4, 24), (8, 15), (18, 9), (31, 8), (42, 14), (46, 24), (42, 34), (30, 38), (16, 37), (8, 34)], 8))
    ojo_v = C.elipse(27.6, 17.6, 7.4, 7.6)
    # el cuerpo de luz: las luces al blanco azulado y los medios al azul eléctrico (las sombras siguen siendo de anguila)
    L = C.rgb.astype(float).mean(axis=2) / 255
    piel = sil & ~ojo_v
    mezcla(C, piel, "#3ec0f8", np.clip((L - 0.12) / 0.3, 0, 1) * np.clip((0.75 - L) / 0.3, 0, 1) * 0.4)
    L = C.rgb.astype(float).mean(axis=2) / 255
    mezcla(C, piel, "#e8fcff", np.clip((L - 0.6) / 0.35, 0, 1) * 0.3)
    # las rayas de chispa, encendidas enteras: núcleo blanco y halo cian en la piel
    ray = sil & ~cab & np.all(np.abs(C.rgb.astype(int) - np.array(rgb("#8ef0ff"))) < 60, axis=2) & (L > 0.6)
    d = ndimage.distance_transform_edt(~ray)
    mezcla(C, sil & ~ray & (d < 3.6) & ~ojo_v, "#3ec8f8", np.clip(1 - d / 3.6, 0, 1) * 0.45)
    C.rgb[ray] = rgb("#ffffff")
    # el ojo de creída: el párpado de piel baja a media asta (cubre la parte de arriba del ojo de antes), iris cian,
    # y tres pestañas largas que salen del párpado
    cara = C.rgb.copy()
    m_nuevo = ojo_dibujo(C, 27.6, 18.0, 6.4, 6.8, ["#ffffff", "#e0fcff", "#8ef0ff", "#3ec8f8", "#1c88d8", "#0c3a78"], -1,
                         ceno=0.5, inclina=-0.12, almendra=0.3, giro=0.1, iris_t=0.9, pupila_t=0.6, mira=(-1.2, 0.8),
                         pupila="#06142a", blanco=("#ffffff", "#eaf4ff", "#b4c8e4"), solo=cab)
    linea_arriba(C, m_nuevo)
    viejo = ojo_v & cab & (C.yy < 18) & ~m_nuevo
    viejo &= np.any([np.all(np.abs(cara.astype(int) - np.array(rgb(c))) < 30, axis=2) for c in ("#ffffff", "#eaf4ff", "#b4c8e4", "#17121f", "#1a0e04") + tuple(t2.OJO_ANG)], axis=0)
    viejo = ndimage.binary_dilation(viejo) & ojo_v & cab & ~m_nuevo & (C.yy < 18.4)
    pinta(C, viejo, C.color(np.clip(0.95 - (C.yy - 10) / 9, 0, 1), t2.ANG, dither=0.2))
    for k, (dx, L_) in enumerate(((-4.6, 3.4), (-2.0, 3.8), (0.8, 3.6))):           # pestañas
        x0 = 27.6 + dx; y0 = 14.4 + abs(dx + 1) * 0.15
        C.trazo([(x0, y0), (x0 - 0.8 - k * 0.3, y0 - L_ * 0.6), (x0 - 1.8 - k * 0.4, y0 - L_)], TINTA)
    # chispas que saltan de todo el cuerpo y destellos de presumida alrededor
    for (x, y, a, L_) in [(70, 26, -1.0, 7), (100, 44, -1.3, 6), (36, 52, 2.4, 5), (118, 30, -0.7, 5), (84, 82, 1.4, 5)]:
        t2.chispa(C, x, y, a, L_, rnd)
    for x, y, L_ in ((52, 6, 3), (12, 52, 2), (92, 16, 2), (122, 78, 2), (60, 44, 2)):
        destello(C, x, y, L_)
    return C


GUIONES6["V_ANGUILA_R"] = anguila_r


# ---------------------------------------------------------------- 51 V_OJO_PRESUMIDO ojo presumido (128x96), base B_OJO
def ojo_presumido():
    """El Ojo volador (B_OJO) tal cual (la misma bola de carne, las mismas alas de cuero, los tentáculos y las
    ojeras de no dormir), presumido: el párpado de arriba baja a media asta, coqueto, con sombra de ojos lila y una
    fila de pestañas larguísimas y rizadas (se pasa la noche peinándolas), pestañitas abajo, un lunar y destellos
    alrededor. Un ojo → Arena; vuela → Alto; presume → Mutación."""
    import villanos_tramo3 as t3
    C = t3.ojo_volador(); rnd = random.Random(51)
    CARNE = t3.CARNE
    bola = C.elipse(64, 40, 25, 24); ab = C.elipse(64, 41, 19, 15)
    # el párpado a media asta: carne con su luz que baja sobre el ojo, sombra de ojos lila junto a la raya
    yl = lambda x: 38.4 - ((x - 64) / 19.0) ** 2 * 4.0
    lid = ab & (C.yy < yl(C.xx))
    arriba = bola & (C.yy < yl(C.xx) + 0.5) & (C.dueno >= 0)                          # el párpado bajado: fuera los pliegues
    pinta(C, arriba, C.color(np.clip(C.I_esfera(58, 32, 27, 26, spec=0.25) * 1.05, 0, 1), CARNE))
    i_bola = next(i for i, (m, p) in enumerate(C.piezas) if m.sum() == bola.sum() and (m == bola).all())
    C.dueno[arriba] = i_bola
    Il = np.clip(C.I_esfera(58, 30, 24, 14, spec=0.35) * 1.0, 0, 1)
    pinta(C, lid, C.color(Il, CARNE, dither=0.25))
    mezcla(C, lid & (C.yy > yl(C.xx) - 5.0), "#c878e0", np.clip((C.yy - yl(C.xx) + 5.0) / 5.0, 0, 1) * 0.6)
    C.trazo(curva([(46, 37.6), (52, 36.6), (58, 34.4), (64, 34.0), (70, 34.4), (76, 36.6), (82, 37.6)], 3, cerrada=False), CARNE[1], solo=lid)
    # la raya del párpado, gruesa (es lo que más se ve) y la sombra que echa sobre el iris
    raya = ab & (np.abs(C.yy - yl(C.xx)) < 1.0)
    C.rgb[raya] = rgb("#1a0a14")
    som = ab & (C.yy >= yl(C.xx) + 1.0) & (C.yy < yl(C.xx) + 3.0)
    C.oscurece(som, 0.75)
    # pestañas largas y rizadas: salen de la raya, hacia arriba y hacia fuera, más largas por fuera
    for k in range(7):
        t = (k - 3) / 3.0
        x0 = 64 + t * 16.0; y0 = yl(x0) - 0.4
        L = 16.0 + abs(t) * 6.0
        a = -math.pi / 2 + t * 1.1
        sg = 1 if t >= 0 else -1
        p1 = (x0 + math.cos(a) * L * 0.45, y0 + math.sin(a) * L * 0.45)
        p2 = (x0 + math.cos(a + 0.3 * sg) * L * 0.85, y0 + math.sin(a + 0.3 * sg) * L * 0.85)
        p3 = (p2[0] + math.cos(a + 1.3 * sg) * 2.4, p2[1] + math.sin(a + 1.3 * sg) * 2.4)   # el rizo de la punta
        m, T, D = _espina(C, [(x0, y0), p1, p2, p3], lambda q: 1.5 * (1 - q) ** 0.8 + 0.45, paso=0.2)
        C.pieza(m, plano_color(C, "#1a0a14"), perfil=None)
        C.rgb[m & (T > 0.15) & (T < 0.7) & (D < 0.35)] = rgb("#5a3a5a")                 # su brillo
    # pestañitas de abajo
    for k in range(5):
        t = (k - 2) / 2.0
        x0 = 64 + t * 12.0; y0 = 56.0 - abs(t) * 2.4
        C.trazo([(x0, y0), (x0 + t * 1.6, y0 + 2.6)], "#2a0a24")
    # destello del iris en estrella y un lunar
    destello(C, 59.0, 44.6, 2)
    C.pieza(C.elipse(80.6, 54.0, 1.1, 1.0), plano_color(C, "#3a1020"))
    # destellos de presumido alrededor
    for x, y, L_ in ((28, 66, 3), (100, 64, 3), (18, 22, 2), (110, 26, 2), (40, 82, 2), (90, 86, 2), (64, 4, 2)):
        destello(C, x, y, L_)
    return C


GUIONES6["V_OJO_PRESUMIDO"] = ojo_presumido


# ---------------------------------------------------------------- 55 V_MEDUSA_CH medusa de chispas (base B_MEDUSA, a 0,8: lejos)
RAYO_E = ["#ffffff", "#fffbe0", "#fff08a", "#ffd23e", "#f0a020"]


def zigzag(C, a, b, rnd, quiebros=4, r=0.8, col=RAYO_E):
    """Un arco eléctrico en zigzag de a a b: orla amarilla y núcleo blanco."""
    pts = [a]; ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) + 1e-9; px_, py_ = -uy / L, ux / L
    for k in range(1, quiebros):
        t = k / quiebros; j = (1 if k % 2 else -1) * rnd.uniform(0.8, 1.8)
        pts.append((a[0] + ux * t + px_ * j, a[1] + uy * t + py_ * j))
    pts.append(b)
    m = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]): m |= C.capsula(p, q, r)
    C.pieza(m, plano_color(C, col[3]), perfil=col[4])
    C.trazo(pts, col[0])
    return m


def medusa_ch():
    """La Medusa flotante (B_MEDUSA) tal cual (la misma campana de gelatina lila, los mismos brazos y tentáculos, la
    misma cara), cargada de electricidad y lejos, allá arriba (se dibuja más pequeña). La gelatina sigue lila: solo
    las sombras se enfrían y los brillos se vuelven más blancos. Lo eléctrico va encima y es lo que la distingue de
    la 17: un resplandor amarillo dentro de la campana, alrededor de los rayos que se ven a través; las puntas de
    los tentáculos encendidas; chispas gruesas que corren por los propios tentáculos siguiendo su curva y saltan
    de las puntas, y arcos que salen del canto de la campana. Iris amarillo de chispa.
    Lo eléctrico → Tierra; allá arriba → Alto; lejos y sin atacar → Disparo."""
    import villanos_tramo2 as t2
    with a_escala(0.8, t2):
        C = t2.medusa()
    rnd = random.Random(55); rs = np.random.RandomState(55)
    sil = C.dueno >= 0
    cara = (C.elipse(38.4, 25.6, 7.8, 8.0) | C.elipse(65.6, 25.6, 7.8, 8.0) | C.elipse(52, 37.4, 8.6, 4.4) |
            C.elipse(37.0, 35.0, 4.8, 2.6) | C.elipse(67.0, 35.0, 4.8, 2.6))
    # el lila de B_MEDUSA se queda; las sombras se enfrían hacia el índigo y los brillos se vuelven blanco frío
    L = C.rgb.astype(float).mean(axis=2) / 255
    gel = sil & ~cara
    mezcla(C, gel, "#28307a", np.clip((0.55 - L) / 0.4, 0, 1) * 0.42)
    mezcla(C, gel, "#f4f8ff", np.clip((L - 0.72) / 0.2, 0, 1) * 0.35)
    # el iris, amarillo de chispa
    ojos = C.elipse(38.4, 25.6, 7.4, 7.6) | C.elipse(65.6, 25.6, 7.4, 7.6)
    for a, b in zip(t2.OJO_MED, ["#ffffff", "#fffbd0", "#fff27a", "#ffd23e", "#e8a020", "#8a5410"]):
        sel = ojos & np.all(np.abs(C.rgb.astype(int) - np.array(rgb(a))) < 12, axis=2)
        C.rgb[sel] = rgb(b)
    camp = C.poly(curva([(9, 47), (8, 34), (14, 19), (27, 8), (42, 3), (52, 2.4), (62, 3), (77, 8), (90, 19), (96, 34), (95, 47), (80, 50), (52, 51.6), (24, 50)], 10))
    # dentro de la campana, rayos que se ven a través de la gelatina, con su resplandor amarillo alrededor
    dentro = np.zeros((C.h, C.w), bool)
    for pts in ([(16, 44), (22, 38), (19, 32), (25, 25), (22, 18)], [(88, 44), (82, 38), (86, 31), (79, 24), (82, 17)], [(42, 8), (48, 12), (53, 7), (59, 11), (64, 7)],
                [(30, 47), (36, 43), (42, 46.4), (48, 43), (54, 46.6), (60, 43), (66, 46.4), (72, 43), (76, 47)]):
        for p, q in zip(pts, pts[1:]): dentro |= C.capsula(p, q, 0.9)
    dentro &= camp & ~cara
    d = ndimage.distance_transform_edt(~dentro) / C.s
    halo = camp & ~cara & ~dentro & (d < 6.5)
    mezcla(C, halo, "#fff2a0", np.clip(1 - d / 6.5, 0, 1) ** 1.2 * 0.66)
    C.rgb[dentro] = rgb("#fffbe0")
    C.rgb[dentro & ndimage.binary_erosion(dentro | ~camp)] = rgb("#ffffff")
    # la boca de la campana, por dentro, encendida: de ahí sale la carga hacia los tentáculos
    boca = camp & ~cara & (C.yy > 40)
    mezcla(C, boca, "#fff08a", np.clip(1 - np.abs(C.yy - 47) / 7, 0, 1) * np.clip(1 - np.abs(C.xx - 52) / 44, 0, 1) * 0.22)
    # los tentáculos: sus espinas son las mismas curvas de B_MEDUSA (en sus unidades)
    ry0, cx = 48, 52
    espinas = []
    for k, x0 in enumerate([18, 28, 38, 66, 76, 86]):
        sw = 1 if k % 2 else -1
        espinas.append(curva([(x0, ry0), (x0 + sw * 3, 64), (x0 - sw * 3, 80), (x0 + sw * 3.6, 96), (x0 - sw * 1.4 + (x0 - cx) * 0.06, 114)], 14, cerrada=False))
    for k, (x0, dx) in enumerate([(34, -6), (44, -2), (60, 3), (70, 7)]):
        sw = -1 if k % 2 else 1
        espinas.append(curva([(x0, ry0 - 1), (x0 + dx * 0.4 + sw * 3, 62), (x0 + dx * 0.8 - sw * 3.4, 76), (x0 + dx + sw * 2, 88)], 14, cerrada=False))
    tent = sil & ~camp & (C.yy > 50)
    # el lado de la luz de cada tentáculo, algo encendido
    L = C.rgb.astype(float).mean(axis=2) / 255
    mezcla(C, tent, "#fbf4ff", np.clip((L - 0.5) / 0.3, 0, 1) * 0.3)
    # las puntas encendidas: el último tramo de cada tentáculo vira al amarillo y acaba en un punto blanco
    puntas = []
    for P in espinas:
        P = np.array(P); seg = np.hypot(*np.diff(P, axis=0).T); Ls = np.r_[0, np.cumsum(seg)]
        tx, ty = P[-1]
        dd = np.hypot(C.xx - tx, C.yy - ty)
        m = tent & (dd < 7)
        mezcla(C, m, "#ffe05a", np.clip(1 - dd / 7, 0, 1) ** 0.8 * 0.9)
        C.px([(tx, ty - 0.6)], "#ffffff"); C.px([(tx, ty - 2.0)], "#fffbe0")
        puntas.append((tx, ty, P[-1] - P[-4]))
    # chispas que corren por los tentáculos: siguen su eje con quiebros cortos, gruesas (orla amarilla y núcleo
    # blanco), en tramos; nunca cruzan de uno a otro
    def chispa(P, t0, t1, r=1.0):
        P = np.array(P); seg = np.hypot(*np.diff(P, axis=0).T); Ls = np.r_[0, np.cumsum(seg)]
        ts = np.linspace(t0, t1, max(3, int((t1 - t0) * Ls[-1] / 2.6)))
        pts = []
        for j, t in enumerate(ts):
            s_ = t * Ls[-1]; x = np.interp(s_, Ls, P[:, 0]); y = np.interp(s_, Ls, P[:, 1])
            i = min(len(P) - 2, np.searchsorted(Ls, s_)); tx_, ty_ = P[i + 1] - P[i]; tl = math.hypot(tx_, ty_) + 1e-9
            j_ = 0 if j in (0, len(ts) - 1) else (1 if j % 2 else -1) * rnd.uniform(0.5, 1.1)
            pts.append((x - ty_ / tl * j_, y + tx_ / tl * j_))
        m = np.zeros((C.h, C.w), bool)
        for p, q in zip(pts, pts[1:]): m |= C.capsula(p, q, r)
        m &= tent | ndimage.binary_dilation(tent, iterations=1)
        C.pieza(m, plano_color(C, RAYO_E[3]), perfil=None)
        C.trazo(pts, RAYO_E[0], solo=m)
    for k, P in enumerate(espinas):
        if k < 6:
            chispa(P, 0.42 + 0.08 * (k % 3), 0.7 + 0.06 * (k % 2), r=0.75)
        else:
            chispa(P, 0.28 + 0.1 * (k % 2), 0.72, r=1.15)
    # arcos que saltan del canto de la campana, hacia fuera
    for a, b in (((8, 32), (1, 22)), ((96, 32), (103, 22)), ((14, 14), (5, 5)), ((90, 14), (99, 5)), ((50, 3), (46, 0.5))):
        zigzag(C, a, (max(0.5, b[0]), max(0.5, b[1])), rnd, quiebros=3, r=1.25)
    for x, y in ((4, 52), (100, 54), (2, 6), (102, 4), (6, 88), (98, 92)):
        destello(C, x, y, 2, "#ffffff", "#fff08a")
    # está lejos: un velo de aire muy leve
    mezcla(C, C.dueno >= 0, "#c4c4e8", 0.08)

    # sin tinta: el resplandor de las puntas (unos píxeles de luz alrededor) y la chispa que salta de cada punta
    # siguiendo la dirección del tentáculo
    def brillo(img):
        libre = img[..., 3] == 0
        for tx, ty, (dx, dy) in puntas:
            dd = np.hypot(C.xx - tx, C.yy - ty)
            on = libre & (dd < 4.2) & (rs.rand(C.h, C.w) < np.clip(1 - dd / 4.2, 0, 1) * 0.7)
            img[on, :3] = rgb("#ffe86a"); img[on, 3] = 255
            n_ = math.hypot(dx, dy) + 1e-9; ux, uy = dx / n_, dy / n_
            for j in range(1, 4):
                x = tx + ux * (j * 1.6) + (0.9 if j % 2 else -0.9) * -uy; y = ty + uy * (j * 1.6) + (0.9 if j % 2 else -0.9) * ux
                px_, py_ = int(x * C.s), int(y * C.s)
                if 0 <= px_ < C.w and 0 <= py_ < C.h and img[py_, px_, 3] == 0:
                    img[py_, px_] = (*rgb(RAYO_E[0] if j == 1 else RAYO_E[2]), 255)
    return sin_tinta(C, brillo)


GUIONES6["V_MEDUSA_CH"] = medusa_ch


# ---------------------------------------------------------------- 54 V_BANDIDO_ARENA bandido de arena (120x132), base T11
ARENA = tonos(["#fff4d4", "#f4dca8", "#e2c080", "#c8a060", "#a47c44", "#7a5a30", "#4e381c"], 10)


def bandido_arena():
    """El Bandido de niebla (T11) con la misma figura y los mismos colores en el poncho y el sombrero (con las sombras
    algo más cálidas, del sol del desierto), pero de arena: bajo el poncho el cuerpo es arena que se escurre y se
    amontona en una duna con ondas, y la arena se le mete encima de todo: polvo en el ala del sombrero, arena en los
    pliegues del poncho y granos que caen del fleco. Con la mano de arena te tira un puñado: una nube de polvo fino
    que se abre en abanico desde la mano. Arena → Aguacero; cara a cara → Medio; te lanza cosas → Escudo."""
    from villanos_hd import tela, ROJO, NIEBLA, CAPA_V
    PONCHO = enfria(CAPA_V, "#4a2410", "#ffffff", fo=0.32, fc=0.0)                    # el de T11, con la sombra cálida
    CARA = enfria(NIEBLA, "#5a3a1c", "#e8cc98", fo=0.3, fc=0.22)
    C = Comp(120, 132); rnd = random.Random(54); rs = np.random.RandomState(54)
    # el cuerpo de arena: bajo el poncho no hay piernas, sino arena que se amontona hasta el suelo en una duna
    abajo = [(60, 120, 27, 9), (38, 124, 13, 6), (82, 123.6, 13, 6.4), (60, 111, 18, 8), (48, 114, 10, 6), (73, 113, 10, 6.4)]
    mb, Ib = union_I(C, abajo, spec=0.1, mezcla=0.55)
    mb &= C.yy < 130.5
    C.pieza(mb, C.color(np.clip(Ib * 0.9 + 0.08, 0, 1), ARENA, dither=0.4), perfil=ARENA[8])
    alto = [(34, 99, 8, 6.5), (46, 101, 9, 7.5), (60, 102, 10, 8), (74, 100, 9, 7.5), (85, 98, 7, 6)]
    ma, Ia = union_I(C, alto, spec=0.1, mezcla=0.55)
    Ia = Ia * np.clip((C.yy - 91) / 12, 0.45, 1)                                     # a la sombra del poncho
    C.pieza(ma, C.color(np.clip(Ia, 0, 1), ARENA, dither=0.45), perfil=ARENA[8])
    cuerpo = mb | ma
    # ondas de duna: líneas sinuosas que se curvan hacia abajo por los lados siguiendo el montón, cada una de su
    # largo y cortada a trozos; la cresta a la luz y la sombra debajo
    grano = cuerpo & (rs.rand(C.h, C.w) < 0.025)
    C.rgb[grano & (rs.rand(C.h, C.w) < 0.5)] = rgb(ARENA[0]); C.rgb[grano & (rs.rand(C.h, C.w) < 0.4)] = rgb(ARENA[6])
    for k, (yc, x0, x1, hueco) in enumerate(((112.4, 44, 77, 59), (117.6, 31, 89, 69), (123.0, 23, 96, 47))):
        xs_ = np.arange(x0, x1 + 0.1, 0.5)
        ys_ = yc + 0.0055 * (xs_ - 60) ** 2 + 1.2 * np.sin(xs_ / 5.6 + k * 1.9)
        zona = mb & (C.yy > 107) & ndimage.binary_erosion(mb)
        for x, y in zip(xs_, ys_):
            if abs(x - hueco) < 2.4: continue
            for (u, v, col) in ((x - 0.5, y - 1, ARENA[1]), (x, y, ARENA[5])):
                u, v = int(round(u)), int(round(v))
                if 0 <= v < C.h and 0 <= u < C.w and zona[v, u]: C.px([(u, v)], col)
    for x0 in (44, 58, 71):                                                             # chorritos que se escurren bajo el poncho
        C.trazo([(x0, 103), (x0 + 0.6, 108)], ARENA[1], solo=ma)
    # el poncho de T11, con pliegues, flecos y franjas tejidas
    pon = C.poly([(46, 48), (74, 48), (90, 62), (100, 92), (20, 92), (30, 62)])
    C.pieza(pon, tela(C, pon, PONCHO, 28, 12, amp=0.6, base=C.I_borde(pon)), perfil=PONCHO[8])
    for x in range(23, 98, 3):
        C.trazo([(x, 92), (x + 0.5, 96 + (x % 2) * 2)], PONCHO[2 + (x % 3)])
    for y0 in (66, 80):
        yb = y0 + 0.003 * (C.xx - 60) ** 2 + 1.3 * np.sin(2 * math.pi * (C.xx - 28) / 12)
        C.tinte(pon & (np.abs(C.yy - yb) < 1.3), "#d86a50", 0.62)
        C.tinte(pon & (np.abs(C.yy - yb - 2.4) < 0.6), "#e8c898", 0.4)
    # arena metida en los pliegues: se acumula, blanda, en el fondo de cada pliegue (el lado en sombra) y más
    # cuanto más abajo, sobre todo encima de las franjas y junto al borde; con algún grano de luz
    ang = 2 * math.pi * (C.xx - 28) / 12
    fondo = np.clip((np.sin(ang + 0.5) - 0.35) / 0.65, 0, 1)
    repisa = np.zeros_like(C.xx)
    for y0 in (80, 89.6):
        yb = y0 + 0.003 * (C.xx - 60) ** 2 * (y0 < 85) + 1.3 * np.sin(2 * math.pi * (C.xx - 28) / 12) * (y0 < 85)
        repisa = np.maximum(repisa, np.clip(1 - np.abs(C.yy - (yb - 2.6)) / 3.2, 0, 1))
    manchas = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.8); manchas = np.clip((manchas - manchas.mean()) / manchas.std() * 0.5 + 0.6, 0, 1)
    f = fondo * np.maximum(repisa, np.clip((C.yy - 70) / 26, 0, 1) * 0.35) * manchas
    mezcla(C, pon & (f > 0.08), ARENA[3], np.clip(f * 1.1, 0, 0.78))
    C.rgb[pon & (f > 0.45) & (rs.rand(C.h, C.w) < 0.18)] = rgb(ARENA[1])
    borde = pon & (C.yy > 89) & (rs.rand(C.h, C.w) < 0.25)
    mezcla(C, borde, ARENA[3], 0.5)
    # el brazo de arena que sale del poncho y la mano abierta que acaba de soltar el puñado
    brazo, Ib = miembro(C, [((31, 72), (23, 65), 5.4, 4.8), ((23, 65), (17, 57), 4.8, 4.2)], ARENA, f=0.95)
    C.pieza(brazo, Ib, perfil=ARENA[8])
    mano = C.elipse(15.4, 52.6, 5.2, 4.8)
    C.pieza(mano, C.color(C.I_esfera(14, 51, 5.4, 5.0, spec=0.2), ARENA, dither=0.2), perfil=ARENA[8])
    for y in (60, 64.6): C.trazo([(19.6 + (y - 60) * 0.8, y), (22.6 + (y - 60) * 0.8, y + 1.6)], ARENA[5], solo=brazo)   # arena que se agrieta
    for a in (-2.2, -1.75, -1.3, -0.85):                                                # dedos abiertos
        p0 = (15.4 + math.cos(a) * 2.4, 52.6 + math.sin(a) * 2.4); p1 = (15.4 + math.cos(a) * 7.0, 52.6 + math.sin(a) * 6.6)
        C.pieza(C.capsula(p0, p1, 1.5, 1.1), C.color(C.I_cil(p0, p1, 1.5, spec=0.2), ARENA, dither=0.1), perfil=ARENA[8])
    pul = ((12.6, 54.6), (8.6, 52.8))
    C.pieza(C.capsula(*pul, 1.6, 1.2), C.color(C.I_cil(*pul, 1.6, spec=0.2), ARENA, dither=0.1), perfil=ARENA[8])
    # pañuelo rojo de bandido con estampado
    pan = C.poly([(40, 44), (80, 44), (60, 64)])
    C.pieza(pan, C.color(C.I_borde(pan, spec=0.1) * 0.7 + 0.25, ROJO), perfil=ROJO[8])
    for x, y in [(50, 48), (60, 50), (70, 48), (55, 54), (65, 54), (60, 58)]:
        C.pieza(C.elipse(x, y, 1.4, 1.2), plano_color(C, "#f0e4d0"))
    C.trazo([(46, 46), (60, 49), (74, 46)], ROJO[6], solo=pan)
    C.pieza(C.elipse(78, 46, 3, 2.4), C.color(C.I_esfera(77, 45, 3, 2.4), ROJO, dither=0), perfil=ROJO[8])
    for a, b in [((80, 47), (86, 56)), ((80, 47), (84, 58))]:
        C.pieza(C.capsula(a, b, 1.4, 1), C.color(C.I_cil(a, b, 1.4), ROJO, dither=0), perfil=ROJO[8])
    # la cara, en la sombra del ala como en T11 (la misma sombra fría, apenas templada por la arena); brillan los
    # ojos de pillo
    cara = C.poly(curva([(48, 30), (72, 30), (73, 38), (68, 46), (60, 48), (52, 46), (47, 38)], 6))
    Ic = C.I_esfera(58, 38, 14, 12) * np.clip((C.yy - 26) / 22, 0.25, 1)
    C.pieza(cara, C.color(np.clip(Ic * 0.6, 0, 1), CARA[3:]), perfil=CARA[9])
    IRIS_A = ["#ffffff", "#fff8d0", "#ffe080", "#f0b030", "#b87418", "#6a3c0a"]
    for x0, s_, ceno, inc in ((53.2, 1, 0.4, 0.2), (66.8, -1, 0.22, -0.06)):
        C.tinte(C.elipse(x0, 39.6, 7.4, 5) & cara, "#c88a3a", 0.3)
        ojo_dibujo(C, x0, 40.2, 5.0, 3.6, IRIS_A, s_, ceno=ceno, inclina=inc, almendra=0.7, giro=0.12, iris_t=1.0,
                   blanco=("#fffaf0", "#f4e4c4", "#d0b890"), linea="#1a0e06", pupila="#3a1a04", mira=(-1.0, 0.2), solo=cara)
    C.trazo(curva([(48.2, 36.0), (51.4, 36.0), (54.6, 37.0), (57.8, 38.6)], 4, cerrada=False), "#d4d0ea", solo=cara)
    for dy in (0, 1):
        C.trazo(curva([(62.2, 36.4 + dy), (64.4, 34.8 + dy), (67.6, 34.4 + dy * 0.6), (71.0, 35.8)], 4, cerrada=False), "#d4d0ea" if dy == 0 else "#8a86ac", solo=cara)
    # sombrero de ala ancha de T11: copa con cinta, ala con canto y la pluma
    ala = C.elipse(60, 28, 36, 6.4)
    C.pieza(ala, C.color(C.I_esfera(56, 25, 38, 9, spec=0.2), PONCHO), perfil=PONCHO[8])
    C.oscurece(ala & (C.yy > 29), 0.8)
    copa = C.poly([(44, 28), (46, 12), (54, 8), (66, 8), (74, 12), (76, 28)])
    C.pieza(copa, C.color(C.I_borde(copa, spec=0.15) * 0.5 + C.I_esfera(58, 14, 18, 14) * 0.55, PONCHO), perfil=PONCHO[8])
    C.trazo([(52, 10), (60, 13), (68, 10)], PONCHO[7], solo=copa)
    cinta = copa & (C.yy > 21) & (C.yy < 27)
    C.pieza(cinta, C.color(C.I_borde(cinta) * 0.9, ROJO), perfil=ROJO[8])
    # polvo posado en lo que mira arriba: el ala por encima, más espeso hacia el canto, y un poco en la hendidura
    encima = ala & ~copa & (C.yy < 28.4)
    pol = encima & (ndimage.gaussian_filter(rs.rand(C.h, C.w), 0.9) > 0.47 + 0.05 * np.abs(C.xx - 60) / 36 * -1)
    mezcla(C, pol, ARENA[3], 0.55)
    C.rgb[pol & (rs.rand(C.h, C.w) < 0.3)] = rgb(ARENA[1])
    C.rgb[encima & ~np.roll(encima, 1, 0) & (rs.rand(C.h, C.w) < 0.6)] = rgb(ARENA[2])   # el canto de arriba, empolvado
    C.px([(56, 11.6), (63, 11.8), (60, 12.6), (58, 12.4)], ARENA[3])
    pluma = C.poly(curva([(74, 25), (77, 18), (84, 10), (92, 4), (98, 2), (96, 6), (90, 14), (82, 21), (77, 26)], 6))
    C.pieza(pluma, C.color(C.I_borde(pluma, spec=0.3) * 0.7 + 0.25, tonos(["#ffffff", "#e0dcec", "#b0acc4", "#7a7690", "#4a4660"], 7)), perfil="#3a3650")
    C.trazo(curva([(75, 26), (80, 19), (88, 10), (97, 3)], 5, cerrada=False), "#ffffff")
    for k in range(9):
        t = k / 9; x = 76 + 20 * t; y = 24 - 20 * t
        C.trazo([(x, y), (x + 2.6, y + 2.2)], "#8a86a0", solo=pluma)

    # sin tinta: el puñado de polvo fino que se abre en abanico desde la mano hacia el mago, y los granos que caen
    # del fleco y del ala
    B = ndimage.gaussian_filter(rs.rand(C.h, C.w), 0.6); B = (B - B.min()) / (B.max() - B.min())   # umbral irregular, no la rejilla
    hx, hy = 11.4, 46.6
    r = np.hypot(C.xx - hx, C.yy - hy); th = np.arctan2(C.yy - hy, C.xx - hx)
    eje = -2.0 - 0.006 * r                                                            # el abanico se abre hacia arriba y a la izquierda
    dif = np.angle(np.exp(1j * (th - eje)))
    abre = np.minimum(0.4 + r * 0.045, 1.25)
    nube = np.clip(1 - (dif / abre) ** 2, 0, 1) ** 0.5 * np.clip(r / 2.5, 0, 1) * np.clip(1 - r / 44, 0, 1) ** 1.8 * 1.25
    luz = np.clip(0.62 - dif / abre * 0.35 - r / 90, 0, 1)                              # el lado de arriba a la izquierda, a la luz
    cols = np.array([rgb(c) for c in ARENA[1:6]])
    sueltos = (rs.rand(C.h, C.w) < 0.035) & (nube > 0.05)
    caen = []
    for x0 in (22, 25, 29, 92, 95, 98):                                                # del fleco, a los lados (sobre el vacío)
        for k in range(rnd.randint(2, 4)):
            caen.append((x0 + rnd.uniform(-0.6, 0.6), 99 + k * 2.6 + rnd.uniform(0, 1.2)))
    for x0 in (36, 47, 59, 70, 83):                                                     # y sobre la arena del cuerpo
        for k in range(2):
            caen.append((x0 + rnd.uniform(-0.8, 0.8), 98.5 + k * 2.4))
    for x0, y0 in ((27, 31), (93, 31.6), (25, 33.6)):                                   # del ala
        caen.append((x0, y0)); caen.append((x0 + 0.3, y0 + 2.8))

    def polvo(img):
        libre = img[..., 3] == 0
        on = libre & (B < nube * 0.95)
        idx = np.clip(((1 - luz) * (len(cols) - 1) + (B - 0.5) * 0.8).round().astype(int), 0, len(cols) - 1)
        img[on, :3] = cols[idx][on]; img[on, 3] = 255
        g = libre & sueltos & ~on
        img[g, :3] = rgb(ARENA[2]); img[g, 3] = 255
        for k, (x, y) in enumerate(caen):
            x, y = int(round(x)), int(round(y))
            if 0 <= x < C.w and 0 <= y < C.h:
                img[y, x] = (*rgb(ARENA[1] if k % 2 else ARENA[3]), 255)
    return sin_tinta(C, polvo)


GUIONES6["V_BANDIDO_ARENA"] = bandido_arena


# ---------------------------------------------------------------- 53 B_HIDRA hidra de cristal, jefe (144x168)
CRIS = tonos(["#ffffff", "#f6e8ff", "#e0c0ff", "#c494f8", "#a46ce8", "#844cd0", "#6234aa", "#42207c", "#26104e"], 12)


def _cuello(C, P, r_fn, f=1.0):
    """Un cuello de cristal: un prisma que sigue la curva, con cuatro caras planas a lo largo (la de la izquierda a
    la luz, la de la derecha en sombra), aristas blancas a trozos y vetas de luz que se ven dentro."""
    P = np.array(P); seg = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(seg)]
    n = max(2, int(L[-1] / 0.4)); sx = np.linspace(0, L[-1], n)
    xs, ys = np.interp(sx, L, P[:, 0]), np.interp(sx, L, P[:, 1])
    tx, ty = np.gradient(xs), np.gradient(ys); tl = np.hypot(tx, ty) + 1e-9
    nx, ny = -ty / tl, tx / tl
    flip = np.where(nx < 0, -1, 1); nx, ny = nx * flip, ny * flip                    # la normal, siempre hacia la derecha
    d2 = (C.xx[..., None] - xs) ** 2 + (C.yy[..., None] - ys) ** 2
    i = np.argmin(d2, axis=2); d = np.sqrt(np.take_along_axis(d2, i[..., None], 2)[..., 0])
    t = sx[i] / L[-1]; r = np.vectorize(r_fn)(t)
    m = d <= r
    lado = np.clip(((C.xx - xs[i]) * nx[i] + (C.yy - ys[i]) * ny[i]) / np.maximum(r, 0.5), -1, 1)
    I = np.clip(0.6 - lado * 0.3, 0, 1)
    banda = np.clip(((lado + 1) / 2 * 4).astype(int), 0, 3)
    If = np.array([0.86, 0.66, 0.44, 0.26])[banda] + (1 - t) * -0.04 + t * 0.06
    If = If * f + I * 0.12
    C.pieza(m, C.color(np.clip(If, 0, 1), CRIS, dither=0.25), perfil=CRIS[10])
    rs = np.random.RandomState(int(P[0][0] * 7 + P[0][1]))
    ar1 = m & (np.abs(lado + 0.5) < 0.09) & (rs.rand(C.h, C.w) < 0.8)
    C.rgb[ar1] = rgb(CRIS[0])
    ar2 = m & (np.abs(lado - 0.5) < 0.09)
    C.rgb[ar2] = rgb(CRIS[8])
    vet = m & (np.abs(lado + 0.1 + 0.15 * np.sin(t * 9)) < 0.07) & (np.sin(t * 23) > 0.3)
    C.rgb[vet] = rgb(CRIS[1])
    return m, t, lado


def _cabeza(C, x, y, ang, esc, cara, rnd, f=1.0):
    """Una cabeza de dragón de cristal, de frente y un poco desde abajo (te mira desde arriba): cráneo de facetas,
    hocico, dos cuernos de cristal y la cara de dibujo que le toque a cada una."""
    from villanos_tramo3 import prisma
    E = lambda u, v: (x + (u * math.cos(ang) - v * math.sin(ang)) * esc, y + (u * math.sin(ang) + v * math.cos(ang)) * esc)
    # cuernos detrás del cráneo
    for d in (-1, 1):                                                                  # cuernos largos, hacia atrás y afuera
        b = E(d * 5.0, -8.0); a_ = ang - math.pi / 2 + d * 0.95
        prisma(C, b, a_, 12 * esc, 1.8 * esc)
        prisma(C, E(d * 8.4, -1.0), ang + (0 if d > 0 else math.pi) - d * 0.35, 6 * esc, 1.4 * esc)   # púas de las mejillas
    prisma(C, E(0, -10.0), ang - math.pi / 2, 6 * esc, 1.6 * esc)                     # cresta
    pts = [E(-8.6, -1), E(-7.6, -8), E(-3, -11), E(3, -11), E(7.6, -8), E(8.6, -1), E(7.0, 6), E(5.6, 12), E(0, 14.6), E(-5.6, 12), E(-7.0, 6)]
    cab = C.poly(curva(pts, 6))
    rs = np.random.RandomState(int(x * 13 + y))
    sem = np.array([E(rs.uniform(-7, 7), rs.uniform(-9, 9)) for _ in range(7)])
    d = np.sqrt((C.xx[..., None] - sem[:, 0]) ** 2 + (C.yy[..., None] - sem[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    nx = ((sem[:, 0] - x) / (9 * esc))[cel] + rs.uniform(-0.2, 0.2, 7)[cel]; ny = ((sem[:, 1] - y) / (11 * esc))[cel] + rs.uniform(-0.25, 0.1, 7)[cel]
    I = C._I(nx, ny, np.ones_like(nx), spec=0.4, brillo=10) * 0.6 + C.I_esfera(x - 3 * esc, y - 5 * esc, 11 * esc, 13 * esc, spec=0.3) * 0.45
    C.pieza(cab, C.color(np.clip(I * f, 0, 1), CRIS, dither=0.25), perfil=CRIS[10])
    ar = cab & ((ds[..., 1] - ds[..., 0]) < 0.8) & ndimage.binary_erosion(cab, iterations=2)
    C.rgb[ar & (C.xx + C.yy < x + y)] = rgb(CRIS[0]); C.rgb[ar & (C.xx + C.yy >= x + y)] = rgb(CRIS[7])
    # el hocico: la mitad de abajo, con dos orificios y la boca
    hoc = C.poly(curva([E(-6.0, 3.6), E(0, 2.2), E(6.0, 3.6), E(5.2, 12.0), E(0, 14.6), E(-5.2, 12.0)], 5)) & cab
    pinta(C, hoc, C.color(np.clip(C.I_esfera(*E(-2, 4), 8 * esc, 6 * esc, spec=0.3) * 0.9 * f, 0, 1), CRIS, dither=0.2))
    C.rgb[_borde_hacia(hoc, 0, -1) & hoc] = rgb(CRIS[1])
    for dd in (-1, 1): C.px([E(dd * 2.0, 5.2), E(dd * 2.2, 5.8)], CRIS[9])
    cara(C, E, esc, cab)
    return cab


def _ojos(C, E, esc, cab, iris, **k):
    for d in (-1, 1):
        ox, oy = E(d * 4.0, -3.6)
        mo = ojo_dibujo(C, ox, oy, 3.4 * esc, 3.2 * esc, iris, d * -1, solo=cab, linea="#1e0a30", pupila="#1a0628",
                        blanco=("#ffffff", "#f6eeff", "#cfc0e8"), **k)
        linea_arriba(C, mo, "#1e0a30")


IRIS_H = ["#ffffff", "#e8fcff", "#a0ecff", "#4cc4f0", "#2484c8", "#10447a"]


def _boca(C, E, esc, cab, ancho=1.0, abierta=0.0, sonrisa=0.0, colmillos=(-2.4, 2.4), sesgo=0.0):
    """Boca de dragón de dibujo, grande: el labio de arriba en tinta, el hueco oscuro con la lengua al fondo y
    colmillos de cristal que cuelgan del labio. sesgo > 0 abre más el lado derecho de la cara (media sonrisa)."""
    arriba = lambda u: 7.8 - sonrisa * (abs(u) / 5.0) ** 1.6 + 0.8 * (1 - (u / (5.2 * ancho)) ** 2) - sesgo * u / 5.0
    us = np.linspace(-5.2 * ancho, 5.2 * ancho, 7)
    pts = [E(u, arriba(u)) for u in us]
    abre = lambda u: abierta * (1 - (u / (5.4 * ancho)) ** 2) * (1 + sesgo * u / 5.0)
    bajo = [E(u, arriba(u) + max(0.3, abre(u))) for u in us[::-1][1:-1]]
    bo = C.poly(curva(pts + bajo, 4)) & cab
    pinta(C, bo, plano_color(C, "#2a0c3a"))
    leng = C.elipse(*E(0.8 + sesgo, arriba(0) + abierta * 0.95), 2.8 * ancho * esc, max(0.8, abierta * 0.45) * esc) & bo
    pinta(C, leng, C.color(np.clip(C.I_esfera(*E(0, arriba(0) + abierta * 0.7), 3 * esc, 1.6 * esc, spec=0.3), 0, 1), tonos(["#f8a8e8", "#d064c0", "#902c84", "#561650"], 5), dither=0))
    for u in colmillos:                                                               # colmillos de cristal
        v = arriba(u)
        di = C.poly([E(u - 1.3, v - 0.3), E(u + 1.3, v - 0.3), E(u + 0.2, v + min(3.4, abre(u) * 0.75 + 0.8))])
        pinta(C, di, plano_color(C, "#ffffff"))
        C.rgb[di & _borde_hacia(di, 1, 0)] = rgb(CRIS[3])                            # su lado en sombra
    C.rgb[bo & ~ndimage.binary_erosion(bo) & ~np.roll(bo, 1, 0)] = rgb("#1e0a30")
    C.trazo(curva(pts, 3, cerrada=False), "#1e0a30", solo=cab)
    C.rgb[np.roll(bo, 1, 0) & ~bo & cab] = rgb(CRIS[2])                               # el labio de abajo, con luz
    C.rgb[np.roll(bo, 2, 0) & ~np.roll(bo, 1, 0) & ~bo & cab] = rgb(CRIS[4])
    for d in (-1, 1):                                                                 # comisuras
        C.px([E(d * (5.6 * ancho + 0.4), arriba(d * 5.2 * ancho) - 0.6 * (sonrisa > 0) + 0.6 * (sonrisa < 0))], "#1e0a30")


def hidra():
    """Hidra gigante de cristal violeta con cuatro cabezas, jefe del Hada Helada. Una mole de cristal en drusas de la
    que salen cuatro cuellos largos de prisma, con las cabezas muy arriba (te miran desde allí); cada cabeza con su
    carácter, porque nunca se ponen de acuerdo: la de la izquierda, asustada (votó rendirse), la gruñona, la creída
    y la bocazas. En medio, un cuello cortado del que ya le brotan dos cabecitas nuevas: cortarle una cabeza no
    sirve, salen dos (hay que darles a todas: Explosión). Cristal → Vapor; desde muy arriba → Alto."""
    from villanos_tramo3 import prisma, contacto
    C = Comp(144, 168); rnd = random.Random(53)
    r_cu = lambda r0, r1: (lambda t: r0 + (r1 - r0) * t)
    # los cuellos que llevan cabeza se ensanchan arriba, como el arranque de la nuca, y entran en el cráneo por
    # detrás de la mandíbula (el último punto va dentro de la cabeza, que se pinta encima)
    r_nuca = lambda r0, r1, ens: (lambda t: r0 + (r1 - r0) * t + ens * np.clip((t - 0.62) / 0.38, 0, 1) ** 1.6)
    # los cuellos de atrás (los de fuera) y sus cabezas
    cu_a = _cuello(C, curva([(40, 128), (30, 104), (22, 80), (20, 62), (23, 48), (25.6, 40)], 8, cerrada=False), r_nuca(8.0, 4.6, 5.8), f=0.9)[0]
    cu_b = _cuello(C, curva([(104, 128), (114, 104), (122, 82), (124, 64), (121, 50), (118.6, 42)], 8, cerrada=False), r_nuca(8.0, 4.6, 5.8), f=0.85)[0]

    def asustada(C, E, esc, cab):
        _ojos(C, E, esc, cab, IRIS_H, ceno=0.02, inclina=-0.35, iris_t=0.6, pupila_t=0.9, mira=(0.6, 0.4))
        for d in (-1, 1):
            C.trazo([E(d * 1.6, -8.0), E(d * 4.6, -9.0), E(d * 6.6, -8.4)], CRIS[9], solo=cab)   # cejas subidas por dentro
        _boca(C, E, esc, cab, ancho=0.82, abierta=3.4, sonrisa=-1.4, colmillos=(-1.8, 1.8))     # boca de susto, con los dientes fuera
        C.px([E(7.4, -6.4)], "#e8fcff"); C.px([E(7.6, -5.4)], "#a0ecff")                # gota de sudor

    def grunona(C, E, esc, cab):
        _ojos(C, E, esc, cab, ["#fff8e0", "#ffe0a0", "#ffb050", "#e07020", "#a03a10", "#501a06"], ceno=0.42, inclina=0.5, almendra=0.6, rasgado=True, iris_t=0.95, mira=(0.0, 0.6))
        _boca(C, E, esc, cab, ancho=1.05, abierta=4.0, sonrisa=-1.2, colmillos=(-3.0, -1.0, 1.0, 3.0))

    def creida(C, E, esc, cab):
        _ojos(C, E, esc, cab, ["#fff0ff", "#ffc8f4", "#f080d8", "#c040b0", "#801878", "#400838"], ceno=0.5, inclina=-0.1, almendra=0.35, mejilla=0.15, iris_t=0.9, mira=(-0.4, 0.8))
        _boca(C, E, esc, cab, ancho=1.0, abierta=2.8, sonrisa=1.0, colmillos=(2.6,), sesgo=0.8)  # media sonrisa con un colmillo

    def bocazas(C, E, esc, cab):
        _ojos(C, E, esc, cab, ["#ffffe0", "#fff27a", "#ffd23a", "#f0a018", "#b06010", "#5a2a08"], ceno=0.12, inclina=0.15, mejilla=0.3, iris_t=0.95, mira=(-0.6, 0.6))
        _boca(C, E, esc, cab, ancho=1.2, abierta=4.4, sonrisa=1.4, colmillos=(-3.0, 3.0))

    ca_a = _cabeza(C, 26, 38, 0.18, 1.25, asustada, rnd, f=0.92)
    ca_b = _cabeza(C, 118, 40, -0.2, 1.25, bocazas, rnd, f=0.88)
    contacto(C, ca_a, cu_a, 3, 0.6); contacto(C, ca_b, cu_b, 3, 0.6)                 # la mandíbula hace sombra en el cuello
    # el cuello cortado del medio, del que brotan dos cabecitas nuevas
    _cuello(C, curva([(72, 128), (73, 112), (72, 98)], 6, cerrada=False), r_cu(8.6, 7.0), f=0.95)
    corte = C.elipse(72, 97.6, 7.0, 2.6)
    C.pieza(corte, C.color(np.clip(C.I_esfera(70, 96.6, 7, 2.6, spec=0.8) * 0.9 + 0.15, 0, 1), CRIS, dither=0.2), perfil=CRIS[10])
    for d, (bx, by) in ((-1, (64, 84)), (1, (81, 82))):
        _cuello(C, curva([(72 + d * 2.6, 98), (72 + d * 5.4, 92), (bx + d * 0.0, by + 4)], 5, cerrada=False), r_cu(2.8, 2.2), f=1.0)

        def bebe(C, E, esc, cab, d=d):
            _ojos(C, E, esc, cab, IRIS_H, ceno=0.0, inclina=0.0, iris_t=1.0, pupila_t=0.7, mira=(0.0, 0.4), brillos=True)
        _cabeza(C, bx, by, d * 0.25, 0.62, bebe, rnd)
    # los cuellos de delante y sus cabezas (las que más miran desde arriba)
    cu_c = _cuello(C, curva([(58, 128), (50, 100), (46, 70), (48, 44), (51, 30), (52, 24)], 8, cerrada=False), r_nuca(9.0, 5.0, 6.2))[0]
    cu_d = _cuello(C, curva([(88, 128), (96, 100), (100, 72), (98, 46), (95, 28), (94, 22)], 8, cerrada=False), r_nuca(9.0, 5.0, 6.2), f=0.96)[0]
    ca_d = _cabeza(C, 94, 20, -0.08, 1.38, creida, rnd, f=0.98)
    ca_c = _cabeza(C, 52, 22, 0.1, 1.38, grunona, rnd)
    contacto(C, ca_c, cu_c & ~ca_d, 3, 0.6); contacto(C, ca_d, cu_d & ~ca_c, 3, 0.6)
    # la mole de cristal: un montón de drusas que tapa el nacimiento de los cuellos
    mole = C.poly([(10, 165), (9, 156), (14, 148), (17, 140), (25, 134), (30, 127), (40, 124), (47, 119), (58, 118), (64, 115), (76, 116),
                   (86, 115), (96, 119), (106, 122), (113, 127), (120, 133), (126, 138), (130, 147), (135, 154), (134, 165), (110, 167),
                   (72, 167.5), (34, 167)])
    rs = np.random.RandomState(531)
    sem = np.array([(rs.uniform(14, 130), rs.uniform(118, 166)) for _ in range(13)])
    d = np.sqrt((C.xx[..., None] - sem[:, 0]) ** 2 + (C.yy[..., None] - sem[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    nx = ((sem[:, 0] - 72) / 50 + rs.uniform(-0.7, 0.7, len(sem)))[cel]; ny = ((sem[:, 1] - 148) / 22 + rs.uniform(-0.8, 0.2, len(sem)))[cel]
    I = C._I(nx, ny, np.ones_like(nx) * 0.8, spec=0.5, brillo=8) * 0.88 + C.I_borde(mole, R=14) * 0.14 - np.clip((C.yy - 130) / 40, 0, 0.2)
    I = I * 0.86 - 0.04
    C.pieza(mole, C.color(np.clip(I, 0, 1), CRIS, dither=0.2), perfil=CRIS[10])
    ar = mole & ((ds[..., 1] - ds[..., 0]) < 0.9) & ndimage.binary_erosion(mole, iterations=1)
    lum = np.clip(I, 0, 1)
    C.rgb[ar & (lum > 0.5) & (rs.rand(C.h, C.w) < 0.6)] = rgb(CRIS[1])                # aristas de las caras: luz a trozos
    C.rgb[ar & (lum <= 0.45)] = rgb(CRIS[8])
    for k in range(len(sem)):                                                           # vetas de luz dentro del cristal
        sx_, sy_ = sem[k]
        if k % 3 == 0:
            C.rgb[mole & (cel == k) & (np.abs((C.xx - sx_) + (C.yy - sy_) * 1.2) < 0.6) & (np.hypot(C.xx - sx_, C.yy - sy_) < 4)] = rgb(CRIS[1])
    for x, y, a, L, W in ((22, 140, -2.2, 22, 5.0), (34, 128, -1.9, 18, 4.2), (116, 132, -1.0, 22, 5.0), (106, 124, -1.3, 16, 4.0),
                          (60, 122, -1.65, 14, 3.4), (86, 121, -1.45, 15, 3.6), (8, 158, -2.7, 14, 3.6), (136, 156, -0.4, 14, 3.6),
                          (48, 150, -1.8, 10, 3.0), (96, 154, -1.3, 11, 3.0)):
        prisma(C, (x, y), a, L, W)
    for x, y, L in ((10, 30, 3), (136, 22, 3), (74, 4, 2), (20, 110, 2), (128, 100, 2), (72, 66, 2), (38, 90, 2)):
        destello(C, x, y, L)
    return C


GUIONES6["B_HIDRA"] = hidra
