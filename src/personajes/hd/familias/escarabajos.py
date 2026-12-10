# Familia del escarabajo de hojalata (base: T12, escarabajo() en villanos_hd.py). Las variantes parten del
# dibujo base, importado y no copiado, para que hereden sus arreglos: conservan la chapa, la costura remachada,
# la llave de cuerda y el cuerno; cambian el matiz de sombras y reflejos y llevan encima su material
# (cristales violeta que revientan la chapa, o escarcha y hielo).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from villanos_hd import escarabajo, curva, HOJA, ACERO
import canones
from canones import prisma, local, mezcla, reflejo_violeta, CRIS
from canones import matiz, helecho, manto_nieve, costra, NIEVE, HIELO
from arte import BAYER

ELITROS, PRONOTO, CABEZA = 62, 61, 48                                       # índices de pieza en el T12
CENTRO = (64, 39)                                                           # centro de los élitros


def pieza_vis(C, i):
    return C.dueno == i


def borde_en(m, x0, y0, ang, atras=2.5):
    """Punto del contorno de m al salir de (x0, y0) en la dirección ang, metido `atras` px hacia dentro."""
    t = 0.0
    while True:
        x, y = x0 + math.cos(ang) * (t + 1), y0 + math.sin(ang) * (t + 1)
        if not (0 <= int(x) < m.shape[1] and 0 <= int(y) < m.shape[0]) or not m[int(y), int(x)]: break
        t += 1
    return x0 + math.cos(ang) * (t - atras), y0 + math.sin(ang) * (t - atras)


# ---------------------------------------------------------------- cristal
def brote_chapa(C, x, y, ang, sobre, rnd, tam=1.0):
    """Cristales que revientan la chapa en medio del élitro: boquete oscuro con grietas, dos o tres prismas que
    salen hacia la luz y el labio de hojalata levantado por delante, que tapa su base."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    u, v = local(C, x, y, ang)
    n0 = len(C.piezas)
    for s in (-1, 1):                                                           # grietas por la chapa
        pts = [P(-0.3, s * 3.4 * tam), P(-1.6, s * 5.0 * tam), P(-1.2, s * 6.6 * tam)]
        C.trazo(pts, "#14121e", solo=sobre)
        C.trazo([(px + 1, py + 1) for px, py in pts[:2]], HOJA[3], solo=sobre)
    hueco = ((u / (1.6 * tam)) ** 2 + (v / (3.8 * tam)) ** 2 <= 1)
    C.pieza(hueco & sobre, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#140a20"), np.uint8))
    for da, dv, L, w in ((-0.5, -3.0, 9.0, 2.3), (0.55, 3.0, 9.5, 2.5), (0.05, 0.0, 14.0, 3.1)):   # de atrás adelante
        bx, by = P(-0.8, dv * tam)
        prisma(C, bx, by, ang + da, L * tam, w * tam)
    # labio de la chapa levantado por delante: se ve su canto claro y la cara de dentro en sombra
    lab = C.poly(curva([P(-0.4, -4.3 * tam), P(1.0, -2.0 * tam), P(1.4, 0.4), P(0.8, 3.8 * tam), P(-1.2, 4.4 * tam), P(-2.2, 0)], 5))
    I = C._I(np.full(lab.shape, -sa * 0.3 + ca * 0.5), np.full(lab.shape, ca * 0.3 + sa * 0.5), np.full(lab.shape, 0.8), spec=0.5)
    I = np.clip(I * (0.7 + 0.35 * np.clip(u / 1.5 + 0.5, 0, 1)), 0, 1)
    C.pieza(lab, C.color(I, HOJA, dither=0.15), perfil=HOJA[8])
    C.rgb[lab & (u > 0.2) & (v < 1.5)] = rgb(HOJA[1])
    zona = ((C.dueno >= 0) & (C.dueno < n0)) | (C.dueno == len(C.piezas) - 1)
    reflejo_violeta(C, zona, *P(1.5, 0), R=9 * tam, f=0.8)


def racimo(C, x, y, ang, tam, sobre, rnd, k=0.6):
    """El racimo del cañón de cristal sobre la hojalata: como la chapa es mucho más clara que el hierro, el
    reflejo violeta se rebaja para que la chapa siga siendo plateada."""
    orig = canones.reflejo_violeta
    canones.reflejo_violeta = lambda C_, zona, x_, y_, R, f=0.6: orig(C_, zona, x_, y_, R, f * k)
    try: canones.racimo(C, x, y, ang, tam, sobre, rnd)
    finally: canones.reflejo_violeta = orig


def escarabajo_cristal():
    C = escarabajo(); rnd = random.Random(22)
    el = C.piezas[ELITROS][0]
    chapa = pieza_vis(C, ELITROS)
    # racimos que revientan el borde de los élitros y salen hacia fuera, como en el dibujo de siempre
    for ang, tam in ((-2.55, 1.15), (-2.0, 0.75), (-1.05, 0.8), (-0.25, 0.85), (0.3, 0.72), (2.75, 0.75)):
        x, y = borde_en(el, *CENTRO, ang)
        racimo(C, x, y, ang, tam, chapa, rnd)
        chapa = pieza_vis(C, ELITROS)
    # dos brotes en medio de la chapa, apuntando a la luz
    for x, y, ang, tam in ((47, 51, -2.25, 1.1), (80, 31, -1.95, 0.9)):
        brote_chapa(C, x, y, ang, pieza_vis(C, ELITROS), rnd, tam)
    return C


# ---------------------------------------------------------------- escarcha
def perfil_y(m, arriba=True):
    """Para cada columna, la fila de arriba (o de abajo) de la máscara, como función continua de x."""
    cols = m.any(0); xs = np.where(cols)[0]
    ys = m.argmax(0) if arriba else m.shape[0] - 1 - m[::-1].argmax(0)
    ys = ndimage.gaussian_filter1d(ys[xs].astype(float), 1.0)
    return lambda x: float(np.interp(x - 0.5, xs, ys))


def velo_escarcha(C, zona, borde, ancho, rnd, semilla, claro="#d4e4f6", hondo="#5a76a8", f=(0.18, 0.5)):
    """Escarcha mate que se agarra a los bordes y a los hoyos: cubre desde `borde` hacia dentro con un límite
    ondulado y tramado, más espesa junto al borde, y hacia dentro se aclara y deja ver la chapa."""
    d = ndimage.distance_transform_edt(~borde)
    ruido = ndimage.gaussian_filter(np.random.RandomState(semilla).rand(C.h, C.w), 2.2)
    ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
    dd = d + ruido * ancho * 0.35 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 2.0
    w = np.clip(1 - dd / ancho, 0, 1)
    z = zona & (w > 0)
    L = (C.rgb.astype(float) @ np.array([0.3, 0.55, 0.15])) / 255
    a = (f[0] + (f[1] - f[0]) * w)
    mezcla(C, z & (L > 0.45), claro, a)
    mezcla(C, z & (L <= 0.45), hondo, a * 0.8)                              # en la sombra la escarcha es azul
    return w


RODILLAS = [(26, 22), (21, 46), (35, 70), (102, 22), (107, 46), (93, 70)]   # rodillas de las patas del T12


def escarabajo_hielo():
    C = escarabajo(); rnd = random.Random(49)
    el = C.piezas[ELITROS][0]
    chapa = pieza_vis(C, ELITROS) | pieza_vis(C, PRONOTO)
    patas = (C.dueno >= 0) & (C.dueno < CABEZA)
    # la hojalata, helada: sombras en azul hondo y reflejos blanco frío (el latón y los ojos no se tocan)
    matiz(C, "#1c3266", "#eaf6ff", 0.4, 0.35)
    # escarcha mate agarrada al borde de los élitros, a la costura y a las dos abolladuras
    borde = ~ndimage.binary_erosion(el, iterations=1) & el
    borde |= C.piezas[63][0] & ~ndimage.binary_erosion(C.piezas[63][0])
    velo_escarcha(C, chapa, borde, 8, rnd, 49, claro="#e6f0fa", hondo="#7890bc", f=(0.15, 0.6))
    abol = C.elipse(43, 32, 3, 3) | C.elipse(84, 46, 2.5, 2.5)
    velo_escarcha(C, chapa, abol, 4, rnd, 50, claro="#e6f0fa", hondo="#7890bc", f=(0.1, 0.45))
    # las patas, el pronoto, la cabeza y el cuerno también se escarchan por los bordes
    for zona, ancho, sem in ((patas, 2, 51), (pieza_vis(C, PRONOTO), 3, 52), ((C.dueno == CABEZA) | (C.dueno == 74), 2, 53)):
        velo_escarcha(C, zona, ~ndimage.binary_erosion(zona) & zona, ancho, rnd, sem, claro="#e6f0fa", hondo="#7890bc", f=(0.1, 0.4))
    # helechos de escarcha: pocos y grandes, sobre todo en la mitad baja (donde la chapa refleja el suelo y es más
    # oscura); suben del borde y salen de la costura
    for ang, L, ramas in ((-2.8, 10, 1), (0.25, 13, 2), (0.85, 16, 2), (2.15, 15, 2), (1.55, 9, 1), (2.85, 11, 2), (-0.45, 9, 1)):
        x, y = borde_en(el, *CENTRO, ang, atras=1.5)
        helecho(C, x, y, ang + math.pi + rnd.uniform(-0.3, 0.3), L, rnd, chapa, ramas=ramas)
    for y, lado, L in ((41, 1, 9), (51.5, -1, 10), (61, 1, 6)):
        helecho(C, 64 + lado * 3, y, (math.pi if lado < 0 else 0) + rnd.uniform(-0.4, 0.4), L, rnd, chapa, ramas=1, f=0.8)
    # escarcha gruesa posada en el lomo: sigue el canto alto de los élitros, engorda en lo alto y adelgaza al
    # bajar por los lados; se aparta del collarín de la llave
    top = perfil_y(el)
    for xa, xb in ((28, 57.5), (70.5, 100)):
        manto_nieve(C, xa, xb, top, rnd, alto=(1.4, 3.6), bajo=(1.2, 2.6), goteo=0.3)
    # nieve en las anillas de la llave y en las rodillas
    for cx in (57.6, 70.4):
        manto_nieve(C, cx - 5.6, cx + 5.6, lambda x, cx=cx: 5 - 4 * math.sqrt(max(0, 1 - ((x - cx) / 6.2) ** 2)) - 0.3, rnd,
                    alto=(0.8, 1.6), bajo=(0.6, 1.0), goteo=0)
    for x0, y0 in RODILLAS:
        manto_nieve(C, x0 - 3.2, x0 + 3.2, lambda x, x0=x0, y0=y0: y0 - 2.6 + ((x - x0) / 3.4) ** 2 * 2, rnd,
                    alto=(1.1, 2.0), bajo=(0.7, 1.2), goteo=0)
    return C


GUIONES = {"V_ESC_CRISTAL": escarabajo_cristal, "V_ESC_HIELO": escarabajo_hielo}
