# Familia del escarabajo de hojalata (base: T12, escarabajo() en villanos_hd.py). Las variantes parten del
# dibujo base, importado y no copiado, para que hereden sus arreglos: conservan la chapa, la costura remachada,
# la llave de cuerda y el cuerno; cambian el matiz de sombras y reflejos y llevan encima su material
# (cristales violeta que nacen de una costra de drusa agarrada a la chapa, o helechos de escarcha, nieve y carámbanos).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from villanos_hd import escarabajo, curva
from canones import local, mezcla, CRIS
from canones import matiz, placa_nieve, HIELO
from arte import BAYER

PATAS, CABEZA, PRONOTO, ELITROS, LLAVE, CUERNO = 48, 48, 61, 62, range(69, 74), 74   # índices de pieza en el T12
CENTRO = (64, 39)                                                           # centro de los élitros
RODILLA = [k * 8 + 1 for k in range(6)]                                     # la bola de la rodilla de cada pata


def borde_en(m, x0, y0, ang, atras=2.5):
    """Punto del contorno de m al salir de (x0, y0) en la dirección ang, metido `atras` px hacia dentro."""
    t = 0.0
    while True:
        x, y = x0 + math.cos(ang) * (t + 1), y0 + math.sin(ang) * (t + 1)
        if not (0 <= int(x) < m.shape[1] and 0 <= int(y) < m.shape[0]) or not m[int(y), int(x)]: break
        t += 1
    return x0 + math.cos(ang) * (t - atras), y0 + math.sin(ang) * (t - atras)


# ---------------------------------------------------------------- cristal
def reflejo_tono(C, zona, x, y, R, f=0.7):
    """La luz del cristal sobre la chapa cercana: tiñe de violeta sin cambiar la luminosidad, así la chapa
    conserva sus abolladuras, su horizonte y su brillo; el tinte cae con la distancia al racimo."""
    d = np.hypot(C.xx - x, C.yy - y)
    c = C.rgb.astype(float); L = (c @ np.array([0.3, 0.55, 0.15]))[..., None]
    w = (np.clip(1 - d / R, 0, 1) ** 1.2 * f * zona)[..., None] * (1 - 0.65 * np.clip((L / 255 - 0.78) / 0.18, 0, 1))
    tinte = np.array(rgb("#b088f0"), float); tl = tinte @ np.array([0.3, 0.55, 0.15])
    dest = np.clip(tinte[None, None] * (L / tl), 0, 255)
    C.rgb[:] = (c * (1 - w) + dest * w).astype(np.uint8)


def prisma_luz(C, x, y, ang, L, w, prof=1.0, brillo=True):
    """Prisma de amatista en una sola pieza y sin tinta: tres caras planas que miran a la luz de arriba a la
    izquierda (la clara a la izquierda, la media de frente, la oscura a la derecha), sea cual sea su inclinación;
    nace más apagado en la costra, se aclara hacia la punta piramidal y lleva un brillo en ella."""
    ca, sa = math.cos(ang), math.sin(ang)
    u, v = local(C, x, y, ang)
    s = w * 1.3
    esc = np.clip((L - u) / s, 0, 1)
    lado = 1.0 if (ca - sa) > 0 else -1.0                                   # que v < 0 sea siempre la cara de luz
    vn = lado * v / (w * np.maximum(esc, 1e-3))
    m = (u >= -1) & (u <= L) & (np.abs(vn) <= 1) & (esc > 0.03)
    if not m.any(): return m
    t = np.clip(u / L, 0, 1)
    I = np.where(vn < -0.38, 0.84, np.where(vn < 0.3, 0.54, 0.26))           # luz, frente y sombra
    I = I + np.where(vn < -0.38, 0.12, 0.0) * (1 - np.abs(vn + 0.7) / 0.35).clip(0, 1)   # la cara de luz brilla en su centro
    I = I * (0.62 + 0.38 * t ** 0.8)                                       # sale de la costra en penumbra
    punta = esc < 1
    I = I + punta * np.where(vn < -0.38, 0.14, np.where(vn < 0.3, 0.06, -0.04))
    C.pieza(m, C.color(np.clip(I * prof, 0, 1), CRIS, dither=0.12))
    P = lambda uu, vv: (x + ca * uu - sa * vv * lado, y + sa * uu + ca * vv * lado)
    if brillo and L > 6:                                                    # arista viva entre la cara de luz y el frente, hacia la punta
        ar = m & (u > L * 0.4) & (np.abs(vn + 0.38) * w * np.maximum(esc, 0.3) < 0.5)
        C.rgb[ar] = rgb(CRIS[1])
    if brillo:                                                              # brillo en la punta, en la cara de luz
        C.px([P(L - s * 0.75, -w * 0.45)], "#ffffff")
        if L > 7: C.px([P(L - s * 0.75 - 1.2, -w * 0.5)], CRIS[0])
    return m


def drusa(C, P, ru, rv, rnd, zona, I0=0.0, paso=1.7):
    """Costra de drusa: una masa irregular de cristalitos apretados. Cada cristalito es una faceta con su propia
    inclinación (las que miran arriba a la izquierda, claras); la masa abomba, con el labio de arriba a la
    izquierda en luz y el de abajo a la derecha hundido en sombra."""
    pts = []
    for k in range(10):
        a = 2 * math.pi * k / 10
        r = rnd.uniform(0.78, 1.18)
        pts.append(P(math.cos(a) * ru * r, math.sin(a) * rv * r))
    m = C.poly(curva(pts, 5)) & zona
    if not m.any(): return m
    semillas = np.zeros_like(m); ys, xs = np.where(m)
    orden = list(range(len(xs))); rnd.shuffle(orden); puestas = []
    for k in orden:                                                         # semillas separadas: facetas de tamaño parejo
        if all((xs[k] - a) ** 2 + (ys[k] - b) ** 2 >= paso ** 2 for a, b in puestas):
            puestas.append((xs[k], ys[k])); semillas[ys[k], xs[k]] = True
    _, (iy, ix) = ndimage.distance_transform_edt(~semillas, return_indices=True)
    cel = iy * C.w + ix
    luz = {}
    for a, b in puestas:
        t = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(0.2, 0.85)
        luz[b * C.w + a] = math.cos(t) * r * -0.7 + math.sin(t) * r * -0.7  # proyección de la faceta hacia la luz
    f = np.vectorize(lambda c: luz.get(c, 0.0))(cel)
    I = 0.26 + 0.5 * f + 0.3 * C.I_borde(m, R=2.0) + I0
    # dentro de cada faceta, el píxel más cercano a la luz brilla y el borde de abajo-derecha se apaga
    vecino = ndimage.shift(cel, (1, 1), order=0, mode="nearest") != cel
    I = I - 0.14 * (vecino & m)
    C.pieza(m, C.color(np.clip(I, 0, 1), CRIS, dither=0.0))
    return m


def racimo(C, x, y, ang, tam, rnd, metal, cris):
    """Racimo de amatista que revienta la chapa: nace de una costra de drusa (cristalitos apretados, más ancha
    que la base de los prismas) agarrada a la hojalata, con sombra de contacto violeta abajo a la derecha y el
    reflejo violeta en el metal de alrededor."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    W = 3.0 * tam + 1.3                                                     # medio ancho de la costra
    n0 = len(C.piezas)
    # la costra ancha, detrás: se extiende por la chapa alrededor de la base
    drusa(C, P, 1.6 * tam + 3.2, W + 2.6, rnd, C.dueno >= -1, I0=0.05)
    # prismas, de atrás adelante: los de atrás más apagados
    for da, dv, fl, fw, pr in [(-0.5, -0.45, 0.5, 0.72, 0.8), (0.75, 0.6, 0.38, 0.8, 0.84), (0.28, 0.3, 0.68, 0.85, 0.93), (-0.1, -0.12, 1.0, 1.1, 1.0)][: 3 if tam < 0.75 else 4]:
        bx, by = P(-0.6, dv * W)
        prisma_luz(C, bx, by, ang + da * 0.95, 16 * tam * fl + 3, 2.7 * tam * fw + 0.2, pr)
    # delante, más cristalitos que tapan la raíz de los prismas
    Q = lambda uu, vv: P(uu - 0.4, vv)
    drusa(C, Q, 1.6 * tam + 1.0, W + 0.4, rnd, C.dueno >= -1, I0=-0.02, paso=1.5)
    nuevas = (C.dueno >= n0)
    for i in range(n0, len(C.piezas)):                                      # entre cristales, el de delante lleva su perfil violeta hondo
        vis = C.dueno == i
        detras = (cris | ((C.dueno >= n0) & (C.dueno < i))) & ~vis
        C.rgb[vis & ndimage.binary_dilation(detras) & ~ndimage.binary_dilation(~(C.dueno >= 0) | ((C.dueno < n0) & ~cris))] = rgb(CRIS[7])
    cris |= nuevas
    # sombra de contacto violeta sobre el metal, abajo a la derecha del racimo (el canto de la chapa no la recibe:
    # queda entero, con su grosor, entre un racimo y otro)
    canto = C.piezas[ELITROS][0] & ~ndimage.binary_erosion(C.piezas[ELITROS][0], iterations=3)
    sh = ndimage.shift(nuevas.astype(float), (1.6, 1.3), order=0) > 0
    sh2 = ndimage.shift(nuevas.astype(float), (3.0, 2.4), order=0) > 0
    bajo = (C.dueno >= 0) & (C.dueno < n0) & ~cris
    mezcla(C, sh & bajo & ~canto, "#3c1a6e", 0.5)
    mezcla(C, sh & bajo & canto, "#5a3a90", 0.25)
    mezcla(C, sh2 & ~sh & bajo & ~canto, "#4a2a80", 0.25)
    # la luz del cristal rebota en el metal pegado a él
    reflejo_tono(C, bajo & ~sh, *P(2, 0), R=W * 2.4 + 6, f=0.75)
    return P(4 * tam + 2, 0)


def brillo_suave(C, zona, rampa=("#b2aed2", "#c6c0e2", "#d8d2ee", "#e8e4f6", "#f6f4fe")):
    """El reflejo especular de la chapa en rampa: los blancos quemados se funden en 4 tonos de acero lila
    (lo oscuro, como las abolladuras, no se toca)."""
    L = (C.rgb.astype(float) @ np.array([0.3, 0.55, 0.15])) / 255
    z = zona & (L > 0.74)
    Ls = ndimage.gaussian_filter(np.where(zona, L, 0.6), 1.1)
    t = np.clip((Ls - 0.7) / 0.3, 0, 1) * (len(rampa) - 1) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.7
    idx = np.clip(np.round(t), 0, len(rampa) - 1).astype(int)
    cols = np.array([rgb(c) for c in rampa])
    C.rgb[z] = cols[idx][z]


def alisa(C, zona, sigma):
    """Funde los escalones de la chapa en una rampa continua (con un tramado suave para que siga siendo pixel art)."""
    z = zona.astype(float)
    den = ndimage.gaussian_filter(z, sigma) + 1e-6
    c = np.stack([ndimage.gaussian_filter(C.rgb[..., k] * z, sigma) / den for k in range(3)], -1)
    c += ((BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 6)[..., None]
    C.rgb[zona] = np.clip(c, 0, 255).astype(np.uint8)[zona]


def rebote(C, zona, x, y, R, f, color="#9a82d6"):
    """Luz violeta rebotada desde un racimo: levanta las sombras de la chapa cercana en rampa tramada."""
    L = (C.rgb.astype(float) @ np.array([0.3, 0.55, 0.15])) / 255
    d = np.hypot(C.xx - x, C.yy - y)
    w = np.clip(1 - d / R, 0, 1) ** 1.3 * f * np.clip((0.5 - L) / 0.25, 0, 1)
    z = zona & (w > 0)
    mezcla(C, z, color, np.clip(w, 0, 0.6))


def luz_en_patas(C, patas, cris, R=16.0):
    """Toque de luz violeta en el lado de la pata que mira al cristal más cercano, sin cambiar su color base:
    el canto que da al cristal se aclara en violeta y el píxel de dentro lo recoge más flojo."""
    d, (iy, ix) = ndimage.distance_transform_edt(~cris, return_indices=True)
    a = np.round(np.arctan2(iy + 0.5 - C.yy, ix + 0.5 - C.xx) / (math.pi / 4)).astype(int) % 8
    w = np.clip(1 - d / R, 0, 1) ** 0.8
    for k in range(8):
        sx, sy = int(round(math.cos(k * math.pi / 4))), int(round(math.sin(k * math.pi / 4)))
        fuera = ~np.roll(np.roll(patas, -sy, 0), -sx, 1)                    # el vecino hacia el cristal no es pata
        cara = patas & fuera & (a == k) & (w > 0)
        dentro = patas & np.roll(np.roll(cara, -sy, 0), -sx, 1) & ~cara        # el píxel de al lado, más flojo
        tinte = lambda z, col, g: mezcla(C, z, col, np.clip(w * g, 0, 0.75))
        tinte(cara, "#dcbcff", 1.3)
        tinte(dentro & (w > 0), "#a484e0", 0.7)


def escarabajo_cristal():
    C = escarabajo(); rnd = random.Random(22)
    # la hojalata recoge en sus sombras un poco del violeta (las luces casi no cambian: sigue siendo plateada)
    matiz(C, "#2e1a52", "#f2eaff", 0.36, 0.12)
    el = C.piezas[ELITROS][0]
    plancha = C.dueno == ELITROS
    brillo_suave(C, plancha)
    # la mitad derecha, en sombra: la banda del horizonte en rampa, sin bloques de borde recto
    lejos = ndimage.binary_erosion(el, iterations=4)
    alisa(C, plancha & lejos & (C.xx > 68) & (C.yy > 30) & ~C.elipse(84, 46, 5.5, 5.5), 1.4)
    metal = (C.dueno >= 0)
    patas = (C.dueno >= 0) & (C.dueno < PATAS)
    cris = np.zeros_like(metal)
    focos = []
    # racimos que nacen del canto de los élitros, metidos en la chapa, y se abren hacia fuera y hacia arriba
    for ang, tam, atras, gira in ((-2.68, 1.1, 4.0, 0.15), (-2.02, 0.72, 4.0, 0.15), (-1.05, 0.8, 4.5, -0.1),
                                  (-0.3, 0.85, 5.0, -0.2), (0.32, 0.8, 6.0, -0.55), (2.78, 0.72, 6.0, 0.6)):
        x, y = borde_en(el, *CENTRO, ang, atras=atras)
        focos.append((*racimo(C, x, y, ang + gira, tam, rnd, metal, cris), 14 * tam + 4))
    # dos brotes en medio de la chapa, que apuntan a la luz
    for x, y, ang, tam in ((50, 47, -2.15, 0.75), (81, 31, -1.95, 0.68)):
        focos.append((*racimo(C, x, y, ang, tam, rnd, metal, cris), 14 * tam + 4))
    # luz violeta rebotada en las sombras de la chapa, junto a los racimos de la derecha y de abajo
    plancha = C.dueno == ELITROS
    for fx, fy, R in focos:
        rebote(C, plancha, fx, fy, R * 0.9, 0.5)
    luz_en_patas(C, patas & (C.dueno >= 0) & (C.dueno < PATAS), cris)
    return C


# ---------------------------------------------------------------- escarcha
def perfil_y(m, arriba=True):
    """Para cada columna, la fila de arriba (o de abajo) de la máscara, como función continua de x."""
    cols = m.any(0); xs = np.where(cols)[0]
    ys = m.argmax(0) if arriba else m.shape[0] - 1 - m[::-1].argmax(0)
    ys = ndimage.gaussian_filter1d(ys[xs].astype(float), 1.0)
    return lambda x: float(np.interp(x - 0.5, xs, ys))


def velo_escarcha(C, zona, borde, ancho, semilla, claro="#e6f0fa", hondo="#7890bc", f=(0.18, 0.5)):
    """Escarcha mate que se agarra a los bordes: cubre desde `borde` hacia dentro con un límite ondulado y
    tramado, más espesa junto al borde, y hacia dentro se aclara y deja ver la chapa."""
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


def _deposita(acc, x, y, a):
    """Deja a en (x, y) repartido entre los cuatro píxeles vecinos, quedándose con el máximo: el trazo es fino
    y suave, sin escalones, y no engorda al pasar dos veces por el mismo sitio."""
    x0, y0 = int(math.floor(x)), int(math.floor(y)); fx, fy = x - x0, y - y0
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        if 0 <= x0 + dx < acc.shape[1] and 0 <= y0 + dy < acc.shape[0]:
            acc[y0 + dy, x0 + dx] = max(acc[y0 + dy, x0 + dx], a * min(1.0, w * 1.6))


def pluma(acc, x, y, ang, L, rnd, nivel, g=1.0):
    """Helecho de escarcha: un tallo que se curva siempre hacia el mismo lado y se afina (más grueso y opaco en
    la raíz, casi transparente en la punta), y que suelta barbas hacia delante, alternas y cada vez más
    cortas y tenues, que a su vez se curvan y echan barbillas."""
    curv = rnd.choice((-1, 1)) * rnd.uniform(0.06, 0.12) * (1.0 if nivel > 0 else 1.4)
    paso = 0.4; k = 0.0; lado = rnd.choice((-1, 1)); sig = rnd.uniform(1.6, 2.4)
    while k < L:
        ang += curv * paso
        x, y = x + math.cos(ang) * paso, y + math.sin(ang) * paso; k += paso
        t = k / L
        _deposita(acc, x, y, g * (1.0 - 0.7 * t))
        if nivel == 2 and t < 0.3:                                          # la raíz del tallo, de dos píxeles
            _deposita(acc, x - math.sin(ang) * 0.8, y + math.cos(ang) * 0.8, g * 0.7 * (1 - t / 0.3))
        if nivel > 0 and k >= sig and t < 0.85:
            bl = max(1.5, L * (0.38 if nivel > 1 else 0.3) * (1 - t) ** 0.8 * rnd.uniform(0.8, 1.1))
            pluma(acc, x, y, ang + lado * rnd.uniform(0.5, 0.7), bl, rnd, nivel - 1, g * 0.75)
            lado = -lado; sig += rnd.uniform(1.4, 2.0) * (1.3 if nivel > 1 else 1.0)


def pinta_escarcha(C, acc, solo):
    """La escarcha acumulada: su sombra azul abajo a la derecha la levanta de la chapa y encima el blanco frío."""
    a = np.clip(acc, 0, 1)
    sh = np.clip(ndimage.shift(a, (1, 1), order=0) - a, 0, 1)
    mezcla(C, solo & (sh > 0.08), "#1c2e5c", sh * 0.45)
    mezcla(C, solo & (a > 0.08), "#f0f8ff", np.clip(a * 1.1, 0, 0.92))


def cono_hielo(C, x, y, L, w, rnd, f=1.0, solo=None, perfil=HIELO[6]):
    """Carámbano: un cono de hielo que nace ancho (3 o 4 px) y se afina hasta la punta, algo torcido; la cara de
    la izquierda clara con un brillo arriba, el frente azul y la cara de la derecha honda; la punta, más clara."""
    tor = rnd.uniform(-0.7, 0.7)
    yy = C.yy - y; s = np.clip(yy / L, 0, 1)
    cx = x + tor * s ** 2
    hw = w * (1 - s) ** 1.25 + 0.15
    t = (C.xx - cx) / hw
    m = (yy >= -1.2) & (yy <= L) & (np.abs(t) <= 1)
    if solo is not None: m &= solo
    I = np.where(t < -0.25, 0.97, np.where(t < 0.35, 0.72, 0.44)) * (1.0 - 0.2 * s) + 0.12 * (s > 0.8)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), HIELO, dither=0.15), perfil=perfil)
    C.px([(x - w * 0.5, y + 0.9)], "#ffffff")
    if L > 5: C.px([(x - w * 0.35 + tor * 0.1, y + 2.0)], HIELO[0])
    return m


def monton(C, cx, cy, ry, carga, lado, rnd, sombra=False):
    """Nieve sobre una rodilla (bola de centro cx, cy y radio ry): un montón de lomo ondulado, con dos o tres
    jorobas redondas de altura distinta, cargado hacia `lado`; por debajo abraza la bola y por el lado cargado
    cae más, en un faldón con labio redondo. `carga` va de casi nada (una costra) a un montón que rebosa."""
    ancho = ry + 0.4 + 2.0 * carga; alto = 1.2 + 2.1 * carga
    sx = lado * rnd.uniform(0.3, 0.9) * carga
    jorobas = [(cx + sx + rnd.uniform(-0.55, 0.55) * ancho, alto * rnd.uniform(0.15, 0.35), rnd.uniform(1.8, 2.6)) for _ in range(2 + int(carga > 0.6))]
    X = C.xx[0]
    dome = np.sqrt(np.clip(1 - ((X - cx - sx) / ancho) ** 2, 0, 1))
    h = alto * dome + sum(j * np.exp(-((X - xj) / wj) ** 2) for xj, j, wj in jorobas) * dome
    ytop = cy - ry + 0.7 - h
    rodilla = cy - np.sqrt(np.clip(ry * ry - (X - cx) ** 2, 0, None))
    caida = 0.8 + 1.4 * carga * np.clip(0.5 + 0.5 * lado * (X - cx) / ry, 0, 1) ** 1.5
    fuera = np.clip((np.abs(X - cx) - ry * 0.7) / (ancho - ry * 0.7 + 1e-3), 0, 1)
    ybot = np.maximum(rodilla + caida, ytop + 1.4) * (1 - fuera) + (ytop + 1.6 + 0.6 * carga) * fuera
    m = (dome > 0)[None] & (C.yy >= ytop[None]) & (C.yy <= ybot[None])
    m = ndimage.gaussian_filter(m.astype(float), 0.55) > 0.45
    placa_nieve(C, m, rnd, sparks=0.08)
    if sombra: mezcla(C, m, "#5678ac", 0.26)                               # las patas de la derecha van en sombra
    return m


def manto_lomo(C, xa, xb, top, rnd, hmax):
    """Nieve posada en el lomo de los élitros: gruesa donde la chapa mira arriba y casi nada donde cae por los
    lados; asoma un poco sobre el canto y su borde de abajo se ondula en lenguas y goterones."""
    f1, p1, f2, p2 = rnd.uniform(0.25, 0.4), rnd.uniform(0, 6), rnd.uniform(0.6, 0.9), rnd.uniform(0, 6)
    lenguas = [(rnd.uniform(xa + 3, xb - 3), rnd.uniform(1.4, 2.4), rnd.uniform(1.3, 2.2)) for _ in range(4)]

    def h(x):
        pend = abs(top(x + 1) - top(x - 1)) / 2
        return hmax * max(0.0, 1 - pend / 1.1) ** 1.3 * (0.85 + 0.15 * math.sin(x * f1 + p1)) + 0.5
    xs = np.arange(xa, xb + 0.01, 1.0)
    sup = [(x, top(x) - 0.35 * h(x) - 0.2) for x in xs]
    inf = [(x, top(x) + 0.75 * h(x) + 0.5 * h(x) * (0.5 + 0.5 * math.sin(x * f2 + p2)) * 0.6
            + sum(hh * math.exp(-((x - xc) / an) ** 2) for xc, hh, an in lenguas) * min(1, h(x) / 2)) for x in xs]
    m = C.poly(curva(sup + inf[::-1], 2))
    placa_nieve(C, m, rnd, sparks=0.12)
    return m


def escarabajo_hielo():
    C = escarabajo(); rnd = random.Random(49)
    el = C.piezas[ELITROS][0]
    chapa = (C.dueno == ELITROS) | (C.dueno == PRONOTO)
    patas = (C.dueno >= 0) & (C.dueno < PATAS)
    cabeza = (C.dueno >= CABEZA) & (C.dueno <= 50) | (C.dueno == CUERNO)
    # la hojalata, helada: sombras en azul hondo y reflejos blanco frío (el latón y los ojos no se tocan)
    matiz(C, "#1c3266", "#eaf6ff", 0.4, 0.3)
    # el reflejo del cielo en la chapa, en rampa de acero frío y no en blanco quemado: así la chapa se lee acero
    brillo_suave(C, C.dueno == ELITROS, ("#a4b6d0", "#bacadf", "#d0dcec", "#e2ebf6", "#f4f9ff"))
    # escarcha mate agarrada al borde de los élitros y a la costura, fina
    borde = ~ndimage.binary_erosion(el, iterations=1) & el
    borde |= C.piezas[63][0] & ~ndimage.binary_erosion(C.piezas[63][0])
    velo_escarcha(C, chapa, borde, 3.5, 49, f=(0.08, 0.42))
    # escarcha en las patas, la cabeza y el cuerno: más gruesa en los cantos de arriba, donde se posa
    arriba = lambda z: z & ~np.roll(z, 1, 0)
    for zona, ancho, sem in ((patas, 2.2, 51), ((C.dueno == PRONOTO), 3, 52), (cabeza, 2.4, 53)):
        velo_escarcha(C, zona, arriba(zona) | arriba(np.roll(zona, -1, 1)), ancho, sem, f=(0.15, 0.6))
    # helechos de escarcha que suben desde el canto de abajo de los élitros y salen de la costura hacia los lados
    acc = np.zeros((C.h, C.w))
    for ang, L, niv in ((0.5, 12, 2), (0.95, 15, 2), (1.3, 11, 2), (1.85, 13, 2), (2.25, 16, 2), (2.7, 10, 2), (0.05, 7, 1), (3.2, 8, 1)):
        x, y = borde_en(el, *CENTRO, ang, atras=2.5)
        pluma(acc, x, y, ang + math.pi + rnd.uniform(-0.3, 0.3), L, rnd, niv)
    for y, d, L in ((27, -1, 8), (44, -1, 10), (34, 1, 9), (49, 1, 8)):   # desde la costura
        x = 64 + d * 2.6
        pluma(acc, x, y, (math.pi if d < 0 else 0) + d * rnd.uniform(0.15, 0.4) * (1 if y > 40 else -1), L, rnd, 2 if L > 7 else 1, 0.95)
    pinta_escarcha(C, acc, (C.dueno == ELITROS))
    # en la cabeza y en el cuerno, escarcha fina en plumitas
    acc = np.zeros((C.h, C.w))
    for x, y, a, L, g in ((50, 89, -0.5, 6.5, 1.3), (79, 88.5, -2.5, 6, 1.1), (66, 78, -1.65, 10, 1.2), (60, 90.5, -0.1, 4, 1.0), (70, 90.5, -2.9, 4.5, 1.0)):
        pluma(acc, x, y, a, L, rnd, 1, g)
    pinta_escarcha(C, acc, cabeza)
    cab_vis = (C.dueno == CABEZA)
    canto = cab_vis & ~np.roll(cab_vis, 1, 1) & (C.yy > 78)                  # el canto de la izquierda de la cabeza, escarchado
    mezcla(C, canto | (cab_vis & np.roll(canto, 1, 1)), "#e2eefa", 0.55)
    for i in (51, 56):                                                      # escarcha en el canto alto del cerco de cada ojo
        cerco = (C.dueno == i) | (C.dueno == i + 1)
        alto_ = cerco & ~np.roll(cerco, 1, 0) & (C.yy < 84)
        mezcla(C, alto_, "#eef8ff", 0.8)
        mezcla(C, cerco & np.roll(alto_, 1, 0), "#b8d0ea", 0.4)
    for k, (x, an) in enumerate(((54.6, 0.35), (73.2, 0.25))):              # un poco de nieve en el canto alto de cada ojo
        cerco = (C.dueno == (52 if x < 64 else 57)); ys, xs = np.where(cerco)
        monton(C, xs.mean(), ys.min() + 2.6, 2.4, an, -1 if k == 0 else 1, rnd, sombra=(k == 1))
    # nieve en el lomo: gruesa arriba, fina por los lados; se aparta del collarín de la llave
    top = perfil_y(el)
    nieve = manto_lomo(C, 29, 58, top, rnd, 7.0) | manto_lomo(C, 70, 99, top, rnd, 6.4)
    # bajo la nieve, la chapa vuelve a su tono medio y recibe la sombra azul de contacto: la capa tiene grosor
    d = ndimage.distance_transform_edt(~nieve)
    bajo = (C.dueno == ELITROS) & ~nieve & (C.yy > np.vectorize(top)(C.xx)) & (d < 6.5)
    mezcla(C, bajo, "#8ea4c6", np.clip(0.75 * (1 - d / 6.5), 0, 0.75))
    mezcla(C, bajo & (d < 1.6), "#2a4682", 0.62)
    mezcla(C, bajo & (d >= 1.6) & (d < 2.9), "#3a5c98", 0.38)
    # bajo el canto de los élitros cuelgan carámbanos sobre el pronoto, cada uno con su gota de hielo en la raíz
    fondo = perfil_y(el, arriba=False)
    vis_el = C.dueno == ELITROS
    for x, Lc, an in ((44.5, 7.5, 2.0), (50, 4.5, 1.6), (55, 6.0, 1.8), (76, 5.0, 1.7), (81.5, 8.5, 2.1), (87, 4.0, 1.5)):
        y0 = fondo(x) - 0.6
        raiz = C.elipse(x, y0, an + 1.2, 1.3) & vis_el
        mezcla(C, raiz, "#e6f2fc", 0.7)
        cono_hielo(C, x, y0, Lc, an, rnd, solo=~vis_el, perfil=None)
    # la llave: escarcha en el canto de arriba de las anillas y un carámbano bajo cada una
    vis_llave = np.isin(C.dueno, list(LLAVE))
    sup = vis_llave & ~np.roll(vis_llave, 1, 0)
    sup2 = vis_llave & np.roll(sup, 1, 0)
    mezcla(C, sup, "#eaf6ff", 0.75); mezcla(C, sup2, "#cfe4f6", 0.4)
    for x, Lc, an in ((56, 7.5, 1.9), (72.5, 5.5, 1.6)):
        cono_hielo(C, x, 8.6, Lc, an, rnd, solo=~vis_llave)
    # nieve en las rodillas: cada montón distinto (uno casi pelado, otros cargados hacia un lado), más azul en las
    # patas de la sombra; de algunas rodillas cuelga un carámbano
    cargas = [0.95, 0.4, 0.7, 0.55, 1.1, 0.25]
    for k, i in enumerate(RODILLA):
        m = C.piezas[i][0]; ys, xs = np.where(m)
        cx, cy = xs.mean(), ys.mean(); ry = (ys.max() - ys.min() + 1) / 2
        d = 1 if k < 3 else -1
        monton(C, cx, cy, ry, cargas[k], -d if k % 2 else d, rnd, sombra=(k >= 3))
        if k in (0, 2, 4):
            cono_hielo(C, cx + d * rnd.uniform(0.4, 1.2), cy + ry * 0.6, rnd.uniform(5.5, 8.0), 1.8, rnd, f=(0.85 if k >= 3 else 1.0))
    return C


GUIONES = {"V_ESC_CRISTAL": escarabajo_cristal, "V_ESC_HIELO": escarabajo_hielo}
