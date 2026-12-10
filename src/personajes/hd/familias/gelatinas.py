# Familia de la gota de gelatina (T06, en src/arte/hd.py). Las variantes parten del dibujo base,
# importado y no copiado, para que hereden cualquier arreglo futuro de la gelatina.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, INK, BAYER
from hd import tonos, gelatina
from hd2 import Comp, MADERA
from villanos_hd import curva

BARRO = tonos(["#a88a5c", "#86683e", "#664c2a", "#4a361e", "#302214", "#1c140c"], 9)
CORTEZA = tonos(["#b89466", "#8e6a40", "#6a4a2a", "#4a321c", "#2c1c10"], 8)
TURBIO = "#4a4a1c"                                           # verde pardo de agua estancada


def a_comp(L):
    """Pasa un dibujo hecho con Lienzo a Comp: todo lo de dentro es la pieza 0 y la tinta se rehace en final()."""
    a = L.img; h, w = a.shape[:2]
    C = Comp(w, h)
    lleno = a[..., 3] > 0
    tinta = lleno & np.all(a[..., :3] == np.array(INK), axis=2)
    fuera = ndimage.binary_dilation(~lleno, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    cuerpo = lleno & ~(tinta & fuera)                                  # la tinta interior se queda como color
    C.rgb[:] = a[..., :3]
    C.pieza(cuerpo, C.rgb.copy())
    return C


def nubes(C, semilla, escala):
    """Campo suave 0..1 (manchas grandes, sin puntos sueltos) para la turbidez del agua."""
    rs = np.random.RandomState(semilla)
    f = ndimage.gaussian_filter(rs.rand(C.h, C.w), escala)
    f = (f - f.min()) / (f.max() - f.min() + 1e-9)
    return f


def mezcla(C, m, col, f):
    """Lo que se ve a través de la gelatina: el color del objeto mezclado con el verde que tiene delante."""
    m = m & (C.dueno == 0)
    C.rgb[m] = (C.rgb[m] * (1 - f) + col[m] * f).astype(np.uint8)


def ramita(C, pts, r, gel, f=0.62, nudos=(), rnd=None):
    """Rama sumergida: cilindro con corteza (estrías a lo largo) y nudos, vista a través del verde."""
    for a, b in zip(pts, pts[1:]):
        m = C.capsula(a, b, r, r * 0.85)
        col = C.color(C.I_cil(a, b, r, spec=0.1), CORTEZA, dither=0.2)
        borde = m & ~ndimage.binary_erosion(m)
        col[borde & (C.yy > (a[1] + b[1]) / 2 - 0.5)] = rgb(CORTEZA[7])
        mezcla(C, m, col, f)
        L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for k in range(1, int(L / 3)):                                   # estrías de la corteza, cortas y a lo largo
            t = k * 3 + (k % 2); o = (0.5 if k % 2 else -0.6) * r
            x, y = a[0] + ux * t - uy * o, a[1] + uy * t + ux * o
            mezcla(C, C.capsula((x, y), (x + ux * 1.6, y + uy * 1.6), 0.5), np.zeros_like(C.rgb) + np.array(rgb(CORTEZA[6]), np.uint8), f * 0.8)
    for x, y in nudos:                                                   # nudo: bulto con su anillo oscuro y luz arriba
        m = C.elipse(x, y, r * 0.95, r * 0.8)
        col = C.color(C.I_esfera(x - 0.3, y - 0.3, r * 0.95, r * 0.8), CORTEZA, dither=0)
        col[m & ~ndimage.binary_erosion(m)] = rgb(CORTEZA[6])
        mezcla(C, m, col, f)


def limo():
    """V_LIMO, limo de la ciénaga: la misma gota, turbia de agua estancada, con ramitas y barro dentro."""
    C = a_comp(gelatina()); rnd = random.Random(23)
    gel = C.dueno == 0
    lum = C.rgb.astype(float).mean(axis=2) / 255
    # 1. matiz de ciénaga: las sombras viran a verde pardo y los brillos a amarillo verdoso; los medios siguen verdes
    sombra = np.clip((0.62 - lum) / 0.4, 0, 1) * 0.6
    C.rgb[gel] = (C.rgb[gel] * (1 - sombra[gel, None]) + np.array(rgb(TURBIO)) * sombra[gel, None]).astype(np.uint8)
    medio = np.clip(1 - np.abs(lum - 0.55) / 0.25, 0, 1) * 0.22        # el verde medio, algo apagado: agua estancada
    C.rgb[gel] = (C.rgb[gel] * (1 - medio[gel, None]) + np.array(rgb("#7a7a3a")) * medio[gel, None]).astype(np.uint8)
    luz = np.clip((lum - 0.72) / 0.25, 0, 1) * 0.3
    C.rgb[gel] = (C.rgb[gel] * (1 - luz[gel, None]) + np.array(rgb("#f0f0a8")) * luz[gel, None]).astype(np.uint8)
    # 2. agua turbia: nubes de limo en suspensión, más densas abajo, con tramado ordenado (sin puntos sueltos)
    dentro = gel & ndimage.binary_erosion(gel, iterations=3)
    nub = nubes(C, 23, 7) * np.clip((C.yy - 10) / 60, 0.55, 1)
    bay = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
    ojos = C.elipse(50, 56, 8, 9) | C.elipse(76, 56, 8, 9)               # los ojos flotan por delante del limo
    dentro &= ~ojos
    turbio = dentro & (nub * 1.4 > 0.45 + bay * 0.35)
    C.tinte(turbio, "#5a5426", 0.42)
    C.tinte(dentro & (nub * 1.4 > 0.72 + bay * 0.3), "#3e3a1a", 0.3)
    # 3. ramitas dentro: una ahorquillada a la izquierda y otra cruzada a la derecha, más hundida (más verde delante)
    ramita(C, [(16, 66), (28, 56), (42, 48)], 2.8, gel, f=0.6, nudos=[(28, 56)])
    ramita(C, [(28, 56), (32, 46), (30, 38)], 2.0, gel, f=0.55)
    ramita(C, [(90, 72), (103, 64), (113, 62)], 2.4, gel, f=0.45, nudos=[(103, 64)])
    ramita(C, [(103, 64), (108, 54)], 1.6, gel, f=0.4)
    # 4. barro posado en el fondo: capa con su superficie ondulada iluminada arriba y piedrecitas medio enterradas
    gel_in = gel & ndimage.binary_erosion(gel, iterations=2)
    sup = 86 + 2.2 * np.sin(C.xx / 9.0) + 1.4 * np.sin(C.xx / 4.1 + 1.3) - 3.0 * np.exp(-((C.xx - 40) / 14) ** 2)
    barro = gel_in & (C.yy > sup) & (C.yy < 100)
    t = np.clip((C.yy - sup) / 6, 0, 1)
    Ib = 0.8 - 0.55 * t - 0.1 * np.clip((C.xx - 64) / 64, -1, 1)
    colb = C.color(np.clip(Ib, 0, 1), BARRO, dither=0.4)
    labio = barro & ~ndimage.shift(barro, (1, 0), order=0)               # borde de arriba de la capa, con luz
    colb[labio] = rgb(BARRO[1])
    mezcla(C, barro, colb, 0.7)
    for x, y, r in [(30, 92, 2.6), (58, 90, 2.0), (98, 93, 2.4), (74, 95, 1.6)]:     # piedrecitas en el barro
        m = C.elipse(x, y, r * 1.2, r) & (C.yy < y + 0.3)
        col = C.color(C.I_esfera(x - 0.4, y - 0.4, r * 1.2, r, spec=0.4), tonos(["#c8c0a0", "#8e8668", "#5e5842", "#36321e"], 6), dither=0)
        mezcla(C, m, col, 0.75)
        mezcla(C, C.elipse(x + 1.5, y + 0.8, r * 1.3, 0.9) & ~m & barro, np.zeros_like(C.rgb) + np.array(rgb(BARRO[7]), np.uint8), 0.5)
    for x0 in (24, 50, 80, 104):                                         # hoyos de gas en el barro, con labio claro
        y0 = int(sup[0, x0]) + 3
        h = C.elipse(x0, y0, 1.6, 1.0) & barro
        mezcla(C, h, np.zeros_like(C.rgb) + np.array(rgb(BARRO[7]), np.uint8), 0.8)
        mezcla(C, C.elipse(x0 + 0.4, y0 + 0.9, 1.7, 0.6) & ~h & barro, np.zeros_like(C.rgb) + np.array(rgb(BARRO[2]), np.uint8), 0.7)
    # 5. charco y goterón: agua de ciénaga con barro
    pie = gel & (C.yy > 98)
    C.tinte(pie, "#5a4a26", 0.45)
    C.tinte(gel & (C.xx > 112) & (C.yy > 72), "#5a5226", 0.3)
    # 6. una ramita que atraviesa la superficie y asoma por arriba, con el menisco de gelatina alrededor
    a, b = (58, 36), (71, 14); c = (78, 4)
    ramita(C, [a, b], 2.5, gel, f=0.6)
    fuera = ~gel
    rama = C.capsula(b, c, 2.5, 1.9) | C.capsula((b[0] - 1.2, b[1] + 2), b, 2.5)
    rama &= fuera | (C.yy < 18)
    C.pieza(rama, C.color(C.I_cil(b, c, 2.5, spec=0.15), CORTEZA, dither=0.2), perfil=CORTEZA[7])
    for k in range(2):                                                   # estrías de la corteza fuera
        y = 12 - k * 4; x = b[0] + (c[0] - b[0]) * (b[1] - y) / (b[1] - c[1])
        C.px([(x + 0.6, y), (x + 1.1, y - 1)], CORTEZA[6])
    brote = C.capsula((75, 9), (83, 7), 1.3, 0.8)                        # brote lateral con su yema
    C.pieza(brote & ~rama, C.color(C.I_cil((75, 9), (83, 7), 1.3), CORTEZA, dither=0), perfil=CORTEZA[7])
    C.pieza(C.elipse(84.5, 6.6, 2.0, 1.6), C.color(C.I_esfera(84, 6, 2.0, 1.6, spec=0.3), tonos(["#d8e890", "#9ab450", "#5e7a2a", "#34461a"], 5), dither=0), perfil="#2a3612")
    C.px([(b[0] - 1.4, b[1] - 2.6), (b[0] - 0.8, b[1] - 3.6)], CORTEZA[1])
    men = (C.elipse(b[0] - 0.4, b[1] + 3, 5.4, 2.6) & gel) & ~C.capsula(a, b, 2.8)  # menisco: la gelatina sube por la rama
    C.tinte(men & (C.xx < b[0]), "#f0ffd0", 0.45)
    C.tinte(men & (C.xx >= b[0]), "#2a3412", 0.25)
    # 7. lentejas de agua pegadas a la piel de la gota: hojitas redondas con su nervio y sombra en el verde
    for x, r in [(24, 2.6), (30, 2.0), (98, 2.4), (16, 2.0)]:
        y = np.argmax(gel[:, x]) + r * 0.5                               # medio hundidas en la piel, sobre el borde de arriba
        sm = C.elipse(x + 1.3, y + 1.3, r, r * 0.8) & gel
        C.oscurece(sm, 0.72)
        m = C.elipse(x, y, r, r * 0.8)
        C.pieza(m, C.color(C.I_esfera(x - 0.5, y - 0.6, r, r * 0.8, spec=0.3), tonos(["#e4f4a0", "#a8cc58", "#6e9632", "#46661e", "#2a3e12"], 6), dither=0), perfil="#24360e")
        C.px([(x + 0.4, y + 0.3)], "#46661e")
    return C


GUIONES = {"V_LIMO": limo}
