# Cangrejo de roca (B_CANGREJO). Un cangrejo ancho y bajo, pegado al suelo, con el caparazón de piedra
# cubierto de percebes y musgo, las dos pinzas de roca en alto y los ojos en pedúnculos. Pista: su caparazón
# de piedra, que no se rompe a golpes.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, union_I, miembro
from villanos_hd import curva, mechon, MUSGO

ROCA = tonos(["#e0d8c4", "#bcb29c", "#968c78", "#726a5a", "#544e42", "#3a352e", "#26221e"], 11)
PERCEBE = tonos(["#f8f2e4", "#e0d4bc", "#bcae94", "#8e806c", "#5c5046"], 7)
OJO = ["#8a7aa8", "#5c5070", "#3a3248", "#1c1826"]


def textura_roca(C, m, rnd, n=None, grietas=()):
    """Roca porosa: poros oscuros, granos claros y grietas con el labio de abajo iluminado."""
    ys, xs = np.where(m)
    if not len(xs): return
    for _ in range(n or len(xs) // 16):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        C.px([(x, y)], rnd.choice([ROCA[8], ROCA[9], ROCA[7]]))
        if rnd.random() < 0.15: C.px([(x - 1, y - 1)], ROCA[2])                       # el borde del poro, de cara a la luz
    for pts in grietas:
        C.trazo(pts, ROCA[10], solo=m); C.trazo([(x + 0.6, y + 1) for x, y in pts], ROCA[3], solo=m)


def percebe(C, x, y, r, rnd, solo=None):
    """Percebe: cono bajo de placas de concha, con su cráter oscuro arriba y la sombra de contacto."""
    m = C.elipse(x, y, r * 1.15, r)
    if solo is not None: m &= ndimage.binary_erosion(solo, iterations=1)
    if not m.any(): return
    C.oscurece(C.elipse(x + 1, y + 1.2, r * 1.25, r * 1.05) & ~m, 0.7)
    C.pieza(m, C.color(C.I_esfera(x - r * 0.3, y - r * 0.4, r * 1.2, r * 1.1, spec=0.35), PERCEBE, dither=0.15), perfil=PERCEBE[6])
    for k in range(4):                                                                  # juntas de las placas
        a = k / 4 * 2 * math.pi + 0.4
        C.trazo([(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.45), (x + math.cos(a) * r * 1.05, y + math.sin(a) * r * 0.95)], PERCEBE[4], solo=m)
    C.pieza(C.elipse(x + 0.2, y - 0.1, r * 0.48, r * 0.38) & m, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#2a2224"), np.uint8))
    C.px([(x - r * 0.25, y - r * 0.5)], PERCEBE[0])


def pinza(C, s, rnd):
    """La pinza de un lado (s = -1 izquierda, 1 derecha): brazo de una pieza que nace bajo el caparazón,
    palma abombada y los dos dedos con dientes por dentro, abiertos hacia arriba."""
    ox = 64
    # brazo: mero y carpo en una sola pieza, con el pliegue de la articulación
    m, col = miembro(C, [((ox + s * 26, 62), (ox + s * 38, 52), 5.2, 5.2), ((ox + s * 38, 52), (ox + s * 44, 40), 5.4, 5)], ROCA, f=0.9, spec=0.15)
    C.pieza(m, col, perfil=ROCA[10])
    C.trazo([(ox + s * 35, 48), (ox + s * 40, 52.6), (ox + s * 42, 55)], ROCA[8], solo=m)
    for (px_, py_) in [(ox + s * 31, 56), (ox + s * 41, 45)]:                            # bultos de roca en el brazo
        e = C.elipse(px_, py_, 2.4, 1.8) & m
        C.pieza(e, C.color(C.I_esfera(px_ - 0.6, py_ - 0.6, 2.4, 1.8, spec=0.2), ROCA, dither=0.1), perfil=ROCA[8])
    textura_roca(C, m, rnd)
    # la palma: masa abombada con su cresta de arriba y el talón
    palma, Ip = union_I(C, [(ox + s * 46, 35, 9.5, 8.5), (ox + s * 49, 30, 6.5, 5.5), (ox + s * 43, 40, 6, 5)], spec=0.25, mezcla=0.45)
    # los dos dedos, gruesos y curvos, que se cierran en punta uno contra otro dejando el hueco en medio
    fijo_c = [((ox + s * 50, 30), (ox + s * 55, 20), 4.6, 3.8), ((ox + s * 55, 20), (ox + s * 56.5, 12), 3.8, 2.6), ((ox + s * 56.5, 12), (ox + s * 54, 6.5), 2.6, 1.1)]
    movil_c = [((ox + s * 42, 28), (ox + s * 41, 18), 4.0, 3.2), ((ox + s * 41, 18), (ox + s * 43.5, 10), 3.2, 2.2), ((ox + s * 43.5, 10), (ox + s * 48, 5.5), 2.2, 1.0)]
    movil, colm = miembro(C, movil_c, ROCA, f=0.88, spec=0.3)
    C.pieza(movil, colm, perfil=ROCA[9])
    fijo, colf = miembro(C, fijo_c, ROCA, f=1.0, spec=0.3)
    C.pieza(fijo, colf, perfil=ROCA[9])
    C.pieza(palma, C.color(np.clip(Ip, 0, 1), ROCA, dither=0.35), perfil=ROCA[9])
    # dientes: bultos romos por el filo de dentro de cada dedo, hacia el hueco
    for (x, y) in [(ox + s * 51.2, 21), (ox + s * 52.4, 16), (ox + s * 52.4, 11.5)]:
        C.pieza(C.elipse(x, y, 1.3, 1.2), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.3, 1.2, spec=0.3), ROCA, dither=0), perfil=ROCA[9])
    for (x, y) in [(ox + s * 44.4, 20), (ox + s * 45.6, 14.5), (ox + s * 47.4, 10)]:
        C.pieza(C.elipse(x, y, 1.2, 1.2), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.2, 1.2, spec=0.3) * 0.9, ROCA, dither=0), perfil=ROCA[9])
    # el hueco entre los dedos, en sombra donde se juntan con la palma
    C.oscurece(C.elipse(ox + s * 47.5, 26, 3, 2) & (fijo | movil | palma), 0.75)
    # puntas gastadas y claras, como piedra pulida por el mar
    C.px([(ox + s * 54.5, 7), (ox + s * 55.5, 8.5)], ROCA[0]); C.px([(ox + s * 47.5, 5.6), (ox + s * 46.5, 6.4)], ROCA[0])
    # la articulación del dedo: un botón de roca
    C.pieza(C.elipse(ox + s * 42.4, 28.4, 2.4, 2.2), C.color(C.I_esfera(ox + s * 41.8, 27.8, 2.4, 2.2, spec=0.4), ROCA, dither=0), perfil=ROCA[9])
    textura_roca(C, palma | fijo | movil, rnd, grietas=[[(ox + s * 42, 31), (ox + s * 45, 34), (ox + s * 44, 38)]])
    C.trazo(curva([(ox + s * 40, 32), (ox + s * 44, 27), (ox + s * 50, 25)], 3, cerrada=False), ROCA[1], solo=palma)
    return palma


def cangrejo():
    C = Comp(128, 92); rnd = random.Random(110)
    # ---- patas: tres por lado, de una pieza, que nacen bajo el caparazón y se clavan en el suelo
    for s in (-1, 1):
        for k in (2, 1, 0):                                                       # de la de fuera (detrás) a la de dentro
            f = 0.94 - 0.1 * k                                                    # las de atrás, más oscuras
            a = (64 + s * (22 + k * 4), 68 + k * 2)
            b = (64 + s * (39 + k * 6.5), 58 + k * 3.5)
            c = (64 + s * (49 + k * 6), 88.5)
            m, col = miembro(C, [(a, b, 4.4, 3.8), (b, c, 3.8, 1.4)], ROCA, f=f, spec=0.2)
            C.pieza(m, col, perfil=ROCA[10])
            C.pieza(C.elipse(b[0], b[1], 4.2, 3.8), C.color(C.I_esfera(b[0] - 0.8, b[1] - 0.8, 4.2, 3.8, spec=0.3) * f, ROCA, dither=0.1), perfil=ROCA[9])   # rodilla
            C.trazo([(a[0] + s * 4, a[1] - 2.4), (b[0] - s * 3, b[1] - 2.6)], ROCA[2], solo=m)
            for t in (0.35, 0.65):                                                   # espinas en el filo de la pata
                x = b[0] + (c[0] - b[0]) * t; y = b[1] + (c[1] - b[1]) * t
                C.px([(x + s * 2, y), (x + s * 3, y - 1)], ROCA[8])
            C.px([c, (c[0], c[1] - 1)], ROCA[1])                                    # la punta, gastada
            textura_roca(C, m, rnd, n=8)
    # ---- ojos en pedúnculos, que salen de las cuencas del frente del caparazón
    for s in (-1, 1):
        a, b = (64 + s * 7, 46), (64 + s * 9, 30)
        C.pieza(C.capsula(a, b, 2.6, 2.2), C.color(C.I_cil(a, b, 2.6, spec=0.2), ROCA), perfil=ROCA[9])
        for y in (35, 40): C.trazo([(a[0] + s * 0.4 - 2, y), (a[0] + s * 0.4 + 2, y + 0.5)], ROCA[8], solo=C.capsula(a, b, 2.6, 2.2))
    # ---- las pinzas
    for s in (-1, 1): pinza(C, s, rnd)
    # ---- el caparazón: domo de piedra ancho y bajo, con sus regiones abombadas y dientes en el borde
    ctrl = [(26, 72), (22, 64), (24, 56), (30, 49), (40, 44), (52, 41), (64, 40), (76, 41), (88, 44), (98, 49),
            (104, 56), (106, 64), (102, 72), (88, 76), (64, 78), (40, 76)]
    cap = C.poly(curva(ctrl, 8))
    for s in (-1, 1):                                                                   # dientes de los lados
        for k, (x, y) in enumerate([(27, 52), (23, 58), (22, 65)]):
            cap |= C.poly(curva([(64 + s * (64 - x - 1), y - 3), (64 + s * (64 - x + 3.5), y), (64 + s * (64 - x - 1), y + 3)], 3))
    _, Ireg = union_I(C, [(64, 52, 16, 11), (44, 58, 15, 12), (84, 58, 15, 12), (64, 66, 18, 9), (34, 64, 9, 9), (94, 64, 9, 9)], spec=0.2, mezcla=0.5)
    I = np.clip(Ireg * 0.55 + C.I_esfera(60, 54, 46, 28, spec=0.25) * 0.55, 0, 1)
    I = I * (1 - 0.25 * np.clip((C.yy - 68) / 10, 0, 1))
    C.pieza(cap, C.color(I, ROCA, dither=0.4), perfil=ROCA[10])
    # surcos entre las regiones del caparazón, con el labio de abajo claro
    for pts in [[(50, 45), (54, 52), (52, 60), (56, 68)], [(78, 45), (74, 52), (76, 60), (72, 68)], [(56, 68), (64, 70), (72, 68)]]:
        C.trazo(curva(pts, 4, cerrada=False), ROCA[9], solo=cap); C.trazo(curva([(x + 1, y + 1) for x, y in pts], 4, cerrada=False), ROCA[3], solo=cap)
    textura_roca(C, cap, rnd, grietas=[[(34, 54), (38, 58), (36, 63)], [(92, 52), (95, 57), (93, 60)], [(60, 44), (62, 48)]])
    # arista clara en el lomo y canto inferior en sombra con su borde
    C.trazo(curva([(32, 50), (44, 44), (58, 41.6), (70, 41.6)], 4, cerrada=False), ROCA[0], solo=cap)
    canto = cap & ~ndimage.shift(cap, (-2.5, 0), order=0, cval=False)
    C.rgb[canto & (C.yy > 66)] = rgb(ROCA[8])
    # ---- frente: cuencas de los ojos, la boca entre las placas y las antenas cortas
    for s in (-1, 1):
        C.oscurece(C.elipse(64 + s * 7, 45.6, 4, 2.4) & cap, 0.55)
    boca_p = C.poly(curva([(57, 70), (71, 70), (70, 76), (64, 77.5), (58, 76)], 4))
    C.pieza(boca_p, C.color(C.I_esfera(62, 71, 8, 5, spec=0.2) * 0.85, ROCA, dither=0.2), perfil=ROCA[9])
    C.trazo([(64, 70.5), (64, 77)], ROCA[9], solo=boca_p)                                # las dos placas que cierran la boca
    C.trazo([(59, 71.5), (69, 71.5)], ROCA[2], solo=boca_p)
    C.trazo(curva([(58, 73.6), (61, 74.6), (64, 74), (67, 74.6), (70, 73.6)], 3, cerrada=False), "#1a1612", solo=boca_p)
    for s in (-1, 1):
        C.trazo([(64 + s * 2.5, 70), (64 + s * 4, 64), (64 + s * 3, 60)], ROCA[6]); C.px([(64 + s * 3, 60)], ROCA[2])
    # ---- musgo en el lomo y percebes agarrados a la piedra
    for k in range(20):
        x = 70 + rnd.gauss(0, 7); y = 48 + rnd.gauss(0, 3)
        if cap[int(y), int(x)]: mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.8, 0.8), rnd.uniform(1.5, 3.4), 1.2, MUSGO, MUSGO[6], solo=cap)
    for k in range(18):
        x = 42 + rnd.gauss(0, 4); y = 52 + rnd.gauss(0, 2.5)
        if cap[int(y), int(x)]: C.px([(x, y)], rnd.choice([MUSGO[2], MUSGO[3], MUSGO[1]]))
    for x, y, r in [(46, 56, 3), (51, 51, 2.2), (82, 60, 3.4), (88, 55, 2.4), (77, 65, 2.2), (40, 66, 2.6), (92, 66, 2), (57, 49, 1.8)]:
        percebe(C, x, y, r, rnd, solo=cap)
    percebe(C, 64 - 46, 37, 2, rnd, solo=C.dueno >= 0)                                 # uno en la palma izquierda
    percebe(C, 64 + 42, 41, 1.8, rnd, solo=C.dueno >= 0)
    # ---- los ojos: globo oscuro y brillante, iris, pupila de barra y un párpado de concha con grosor
    for s in (-1, 1):
        ex, ey = 64 + s * 9.4, 28
        C.pieza(C.elipse(ex, ey, 4.6, 4.4), C.color(C.I_esfera(ex - 1, ey - 1, 4.6, 4.4, spec=0.2) * 0.85, ROCA), perfil=ROCA[10])   # cuenca de piedra
        globo = C.elipse(ex, ey + 0.4, 3.6, 3.4)
        di = np.sqrt(((C.xx - ex) / 3.6) ** 2 + ((C.yy - ey - 0.4) / 3.4) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(OJO): col[di >= k * 0.27] = rgb(c)
        C.pieza(globo, col)
        C.pieza(C.elipse(ex - s * 0.3, ey + 0.8, 1.8, 0.8), np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#0a0810"), np.uint8))   # pupila
        C.px([(ex - 1.6, ey - 1), (ex - 1, ey - 1.6)], "#f4f0ff")                                                   # brillo
        C.px([(ex + 1.6, ey + 2)], OJO[0])                                                                            # luz rebotada
        lid = C.poly(curva([(ex - 4.4, ey - 0.4), (ex - 2, ey - 4.4), (ex + 2, ey - 4.8), (ex + 4.6, ey - 1.4), (ex + s * 2.4, ey - 1.6), (ex - s * 2.4, ey - 2.4)], 5))
        C.pieza(lid, C.color(C.I_esfera(ex - 1.4, ey - 4, 5, 3.4, spec=0.3), ROCA, dither=0.1), perfil=ROCA[9])
    return C


GUIONES = {"B_CANGREJO": cangrejo}
