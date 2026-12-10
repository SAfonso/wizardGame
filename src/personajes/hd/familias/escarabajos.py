# Familia del escarabajo de hojalata (base: T12, escarabajo() en villanos_hd.py). Las variantes parten del
# dibujo base, importado y no copiado, para que hereden sus arreglos: conservan la chapa, la costura remachada,
# la llave de cuerda y el cuerno; cambian el matiz de sombras y reflejos y llevan encima su material
# (cristales violeta que nacen de una costra de drusa en la chapa, o escarcha, nieve y carámbanos).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from villanos_hd import escarabajo, curva
from canones import local, mezcla, CRIS
from canones import matiz, placa_nieve, carambano, HIELO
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
    w = (np.clip(1 - d / R, 0, 1) ** 1.2 * f * zona)[..., None]
    c = C.rgb.astype(float); L = (c @ np.array([0.3, 0.55, 0.15]))[..., None]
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


def racimo(C, x, y, ang, tam, rnd, metal, cris):
    """Racimo de amatista que revienta la chapa: grietas con labio claro en la hojalata, una costra de drusa
    (masa oscura de puntitas) de la que nacen los prismas, sombra de contacto violeta abajo a la derecha y
    el reflejo violeta en el metal de alrededor."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    W = 3.0 * tam + 1.3                                                     # medio ancho de la costra
    sobre = metal & (C.dueno == ELITROS)
    # grietas en la chapa que salen de la costra: surco oscuro y, debajo a la derecha, su labio que coge luz
    for k in range(3):
        a = ang + math.pi + (k - 1) * rnd.uniform(0.7, 1.1)
        p0 = P(-0.5, (k - 1) * W * 0.7)
        Lg = rnd.uniform(3.5, 5.5) * (0.6 + 0.4 * tam)
        pts = [p0] + [(p0[0] + math.cos(a) * Lg * j / 3 + rnd.uniform(-0.6, 0.6), p0[1] + math.sin(a) * Lg * j / 3 + rnd.uniform(-0.6, 0.6)) for j in (1, 2, 3)]
        C.trazo([(px + 0.6, py + 0.8) for px, py in pts[:3]], "#c4c8d8", solo=sobre)
        C.trazo(pts, "#3a2a52", solo=sobre)
    n0 = len(C.piezas)
    # prismas, de atrás adelante: los de atrás más apagados
    for da, dv, fl, fw, pr in [(-0.5, -0.45, 0.5, 0.72, 0.8), (0.75, 0.6, 0.38, 0.8, 0.84), (0.28, 0.3, 0.68, 0.85, 0.93), (-0.1, -0.12, 1.0, 1.1, 1.0)][: 3 if tam < 0.75 else 4]:
        bx, by = P(-0.6, dv * W)
        prisma_luz(C, bx, by, ang + da * 0.95, 16 * tam * fl + 3, 2.7 * tam * fw + 0.2, pr)
    # costra de drusa: masa irregular y oscura pegada a la chapa, que tapa la base de los prismas
    pts = []
    for k in range(9):
        a = 2 * math.pi * k / 9
        r = rnd.uniform(0.8, 1.15)
        pts.append(P(0.2 + math.cos(a) * (1.6 * tam + 1.2) * r, math.sin(a) * (W + 1.2) * r))
    dr = C.poly(curva(pts, 5))
    I = 0.18 + 0.38 * C.I_borde(dr, R=2.2)
    C.pieza(dr, C.color(np.clip(I, 0, 1), CRIS, dither=0.4))
    # sobre la costra, puntitas de cristal que miran hacia fuera, de tamaños distintos
    for k in range(2 if tam < 0.8 else 3):                                  # puntitas de la drusa, cortas y casi derechas
        vv = (k / max(1, (1 if tam < 0.8 else 2)) - 0.5) * 2 * W * 0.7 + rnd.uniform(-0.5, 0.5)
        bx, by = P(rnd.uniform(-0.4, 0.6), vv)
        prisma_luz(C, bx, by, ang + rnd.uniform(-0.35, 0.35) + 0.25 * vv / W, rnd.uniform(2.0, 2.8), rnd.uniform(1.0, 1.25), 0.78, brillo=False)
    nuevas = (C.dueno >= n0)
    for i in range(n0, len(C.piezas)):                                      # entre cristales, el de delante lleva su perfil violeta hondo
        vis = C.dueno == i
        detras = (cris | ((C.dueno >= n0) & (C.dueno < i))) & ~vis
        C.rgb[vis & ndimage.binary_dilation(detras) & ~ndimage.binary_dilation(~(C.dueno >= 0) | ((C.dueno < n0) & ~cris))] = rgb(CRIS[7])
    cris |= nuevas
    # sombra de contacto violeta sobre el metal, abajo a la derecha del racimo
    sh = ndimage.shift(nuevas.astype(float), (1.6, 1.3), order=0) > 0
    sh2 = ndimage.shift(nuevas.astype(float), (3.0, 2.4), order=0) > 0
    bajo = (C.dueno >= 0) & (C.dueno < n0) & ~cris
    mezcla(C, sh & bajo, "#3c1a6e", 0.55)
    mezcla(C, sh2 & ~sh & bajo, "#4a2a80", 0.3)
    # la luz del cristal rebota en el metal pegado a él
    reflejo_tono(C, bajo & ~sh, *P(2, 0), R=W * 2.4 + 6, f=0.75)


def escarabajo_cristal():
    C = escarabajo(); rnd = random.Random(22)
    # la hojalata recoge en sus sombras un poco del violeta (las luces casi no cambian: sigue siendo plateada)
    matiz(C, "#2e1a52", "#f2eaff", 0.42, 0.12)
    el = C.piezas[ELITROS][0]
    metal = (C.dueno >= 0)
    cris = np.zeros_like(metal)
    # racimos que nacen del canto de los élitros, metidos en la chapa, y se abren hacia fuera y hacia arriba
    for ang, tam, atras, gira in ((-2.68, 1.1, 4.0, 0.15), (-2.02, 0.72, 4.0, 0.15), (-1.05, 0.8, 4.5, -0.1),
                                  (-0.3, 0.85, 5.0, -0.2), (0.32, 0.8, 6.0, -0.55), (2.78, 0.72, 6.0, 0.6)):
        x, y = borde_en(el, *CENTRO, ang, atras=atras)
        racimo(C, x, y, ang + gira, tam, rnd, metal, cris)
    # dos brotes en medio de la chapa, que apuntan a la luz
    for x, y, ang, tam in ((50, 47, -2.15, 0.75), (81, 31, -1.95, 0.68)):
        racimo(C, x, y, ang, tam, rnd, metal, cris)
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
    """Suma a en (x, y) repartido entre los cuatro píxeles vecinos: el trazo queda suave, sin escalones."""
    x0, y0 = int(math.floor(x)), int(math.floor(y)); fx, fy = x - x0, y - y0
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        if 0 <= x0 + dx < acc.shape[1] and 0 <= y0 + dy < acc.shape[0]: acc[y0 + dy, x0 + dx] += a * w


def pluma(acc, x, y, ang, L, rnd, nivel, g=1.0):
    """Helecho de escarcha: un tallo que se curva siempre hacia el mismo lado y se afina, y que suelta barbas
    hacia delante (no en cruz), alternas y cada vez más cortas, que a su vez se curvan y echan barbillas."""
    curv = rnd.choice((-1, 1)) * rnd.uniform(0.09, 0.15) * (1.0 if nivel > 0 else 1.4)
    paso = 0.45; k = 0.0; lado = rnd.choice((-1, 1)); sig = rnd.uniform(1.0, 1.6)
    while k < L:
        ang += curv * paso
        x, y = x + math.cos(ang) * paso, y + math.sin(ang) * paso; k += paso
        t = k / L
        _deposita(acc, x, y, g * (1.0 - 0.55 * t) * paso * 2.0)
        if nivel > 0 and k >= sig and t < 0.88:
            bl = max(1.2, L * (0.42 if nivel > 1 else 0.32) * (1 - t) ** 0.8 * rnd.uniform(0.8, 1.1))
            pluma(acc, x, y, ang + lado * rnd.uniform(0.45, 0.65), bl, rnd, nivel - 1, g * 0.72)
            lado = -lado; sig += rnd.uniform(0.9, 1.3) * (1.4 if nivel > 1 else 1.0)


def pinta_escarcha(C, acc, solo):
    """La escarcha acumulada: su sombra azul abajo a la derecha la levanta de la chapa y encima el blanco frío."""
    a = np.clip(acc, 0, 1)
    sh = np.clip(ndimage.shift(a, (1, 1), order=0) - a, 0, 1)
    mezcla(C, solo & (sh > 0.05), "#1c2e5c", sh * 0.5)
    mezcla(C, solo & (a > 0.05), "#f0f8ff", np.clip(a * 0.95, 0, 0.95))


def monton(C, x, ytop, ancho, alto, rnd, sombra=False, caramb=None, labio=1.0):
    """Montoncito de nieve posado sobre una rodilla: lomo redondeado y algo torcido, labio de abajo que se
    ondula y se pega al metal, sombra azul en su cara de abajo y, si toca, un carámbano colgando."""
    sesgo = rnd.uniform(-0.3, 0.3) * ancho
    arriba = [(x - ancho, ytop + 1.4), (x - ancho * 0.7, ytop - alto * rnd.uniform(0.35, 0.6)),
              (x - ancho * 0.25 + sesgo * 0.3, ytop - alto * rnd.uniform(0.85, 1.0)), (x + ancho * 0.2 + sesgo * 0.3, ytop - alto * rnd.uniform(0.65, 1.0)),
              (x + ancho * 0.65, ytop - alto * rnd.uniform(0.3, 0.55)), (x + ancho, ytop + 1.2)]
    abajo = [(x + ancho * 0.6, ytop + rnd.uniform(1.6, 2.4) * labio), (x + rnd.uniform(-0.2, 0.4) * ancho, ytop + rnd.uniform(1.4, 2.8) * labio),
             (x - ancho * 0.55, ytop + rnd.uniform(1.6, 2.4) * labio)]
    m = C.poly(curva(arriba + abajo, 6))
    placa_nieve(C, m, rnd, sparks=0.1)
    if sombra: mezcla(C, m, "#5678ac", 0.28)                               # las patas de la derecha van en sombra
    if caramb:
        cx, Lc = caramb
        mk, Ik, det = carambano(C, cx, ytop + 1.4, Lc, 0.9, rnd)
        mk &= ~m
        col = C.color(np.clip(Ik * (0.8 if sombra else 1.0), 0, 1), HIELO, dither=0.25)
        C.pieza(mk, col, perfil=HIELO[6]); det(mk)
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
    llave = np.isin(C.dueno, list(LLAVE))
    # la hojalata, helada: sombras en azul hondo y reflejos blanco frío (el latón y los ojos no se tocan)
    matiz(C, "#1c3266", "#eaf6ff", 0.4, 0.35)
    # escarcha mate agarrada al borde de los élitros, a la costura y a las dos abolladuras
    borde = ~ndimage.binary_erosion(el, iterations=1) & el
    borde |= C.piezas[63][0] & ~ndimage.binary_erosion(C.piezas[63][0])
    velo_escarcha(C, chapa, borde, 7, 49, f=(0.12, 0.55))
    abol = C.elipse(43, 32, 3, 3) | C.elipse(84, 46, 2.5, 2.5)
    velo_escarcha(C, chapa, abol, 4, 50, f=(0.1, 0.45))
    # escarcha en las patas, la cabeza y el cuerno: más gruesa en los cantos de arriba, donde se posa
    arriba = lambda z: z & ~np.roll(z, 1, 0)
    for zona, ancho, sem in ((patas, 2.2, 51), ((C.dueno == PRONOTO), 3, 52), (cabeza, 2.4, 53)):
        velo_escarcha(C, zona, arriba(zona) | arriba(np.roll(zona, -1, 1)), ancho, sem, f=(0.15, 0.6))
    # helechos de escarcha que suben desde el canto de abajo de los élitros, en curvas plumosas
    acc = np.zeros((C.h, C.w))
    for ang, L, niv in ((0.42, 14, 2), (0.9, 17, 2), (1.3, 13, 2), (1.85, 15, 2), (2.25, 18, 2), (2.72, 12, 1), (-0.1, 9, 1), (3.3, 9, 1)):
        x, y = borde_en(el, *CENTRO, ang, atras=2.5)
        pluma(acc, x, y, ang + math.pi + rnd.uniform(-0.35, 0.35), L, rnd, niv)
    for x, y, a, L in ((44, 37, 0.4, 6), (85, 52, -2.6, 6)):                 # dos helechitos que nacen de las abolladuras
        pluma(acc, x, y, a, L, rnd, 1, 0.8)
    pinta_escarcha(C, acc, (C.dueno == ELITROS))
    # en la cabeza y en el cuerno, escarcha fina en plumitas
    acc = np.zeros((C.h, C.w))
    for x, y, a, L, g in ((50, 89, -0.5, 6.5, 1.3), (79, 88.5, -2.5, 6, 1.1), (66, 78, -1.65, 10, 1.2), (60, 90.5, -0.1, 4, 1.0), (70, 90.5, -2.9, 4.5, 1.0)):
        pluma(acc, x, y, a, L, rnd, 1, g)
    pinta_escarcha(C, acc, cabeza)
    cab_vis = (C.dueno == CABEZA)
    canto = cab_vis & ~np.roll(cab_vis, 1, 1) & (C.yy > 78)                  # el canto de la izquierda de la cabeza, escarchado
    mezcla(C, canto | (cab_vis & np.roll(canto, 1, 1)), "#e2eefa", 0.55)
    for x, an, al, so in ((54.6, 3.4, 1.8, False), (73.2, 3.0, 1.5, True)):      # un poco de nieve en el canto alto de cada ojo
        cerco = (C.dueno == (52 if x < 64 else 57))
        ys, xs = np.where(cerco)
        monton(C, x, ys.min() + 0.9, an, al, rnd, sombra=so, labio=0.55)
    for i in (51, 56):                                                      # escarcha en el canto alto del cerco de cada ojo
        cerco = (C.dueno == i) | (C.dueno == i + 1)
        alto_ = cerco & ~np.roll(cerco, 1, 0) & (C.yy < 84)
        mezcla(C, alto_, "#eef8ff", 0.8)
        mezcla(C, cerco & np.roll(alto_, 1, 0), "#b8d0ea", 0.4)
    # nieve en el lomo: gruesa arriba, fina por los lados; se aparta del collarín de la llave
    top = perfil_y(el)
    manto_lomo(C, 29, 58, top, rnd, 7.0)
    manto_lomo(C, 70, 99, top, rnd, 6.4)
    # bajo el canto de los élitros cuelgan carámbanos sobre el pronoto, cada uno con su gota de hielo en la raíz
    fondo = perfil_y(el, arriba=False)
    vis_el = C.dueno == ELITROS
    for x, Lc, an in ((44.5, 5.5, 1.2), (50, 3.5, 1.0), (55, 4.5, 1.1), (76, 4, 1.0), (81.5, 6, 1.25), (87, 3.5, 1.0)):
        y0 = fondo(x) - 0.4
        mk, Ik, det = carambano(C, x, y0, Lc, an, rnd)
        raiz = C.elipse(x, y0 - 0.6, an + 1.2, 1.3) & vis_el
        mezcla(C, raiz, "#e6f2fc", 0.7)
        C.pieza(mk & ~vis_el, C.color(np.clip(Ik * 0.75 + 0.22, 0, 1), HIELO, dither=0.25), perfil=HIELO[6]); det(mk & ~vis_el)
    # la llave: escarcha en el canto de arriba de las anillas y un carámbano bajo cada una
    vis_llave = np.isin(C.dueno, list(LLAVE))
    sup = vis_llave & ~np.roll(vis_llave, 1, 0)
    sup2 = vis_llave & np.roll(sup, 1, 0)
    mezcla(C, sup, "#eaf6ff", 0.75); mezcla(C, sup2, "#cfe4f6", 0.4)
    for x, Lc in ((55.5, 5), (72.5, 4)):
        mk, Ik, det = carambano(C, x, 9.4, Lc, 0.9, rnd)
        C.pieza(mk & ~vis_llave, C.color(Ik, HIELO, dither=0.25), perfil=HIELO[6]); det(mk)
    # nieve en las rodillas: cada montón distinto, más azul en las patas de la sombra, alguno con carámbano
    for k, i in enumerate(RODILLA):
        m = C.piezas[i][0]; ys, xs = np.where(m)
        cx, cy = xs.mean(), ys.min()
        d = 1 if k < 3 else -1
        ancho = rnd.uniform(2.8, 4.8); alto = rnd.uniform(2.2, 3.8)
        car = (cx + d * rnd.uniform(1.0, 2.2), rnd.uniform(4.0, 5.5)) if k in (0, 2, 4) else None
        monton(C, cx + rnd.uniform(-0.6, 0.6), cy + 0.8, ancho, alto, rnd, sombra=(k >= 3), caramb=car)
    return C


GUIONES = {"V_ESC_CRISTAL": escarabajo_cristal, "V_ESC_HIELO": escarabajo_hielo}
