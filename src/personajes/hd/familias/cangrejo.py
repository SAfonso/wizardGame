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


def hoyos(C, m, rnd, n, rmin=1.1, rmax=2.2, grietas=(), aristas=True):
    """Roca porosa: poros de tamaños distintos (pocos grandes, más pequeños). Cada uno es un hueco de al menos
    dos píxeles: el labio de arriba a la izquierda claro, el fondo oscuro en degradado (hondo bajo el labio,
    que le echa sombra, y la pared de abajo a la derecha cogiendo luz) y el canto de abajo algo levantado.
    Grietas quebradas con la arista de abajo clara. Nada de salpicado: cada marca es una forma."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=2))
    if not len(xs): return
    puestos = []
    for _ in range(n * 8):
        if len(puestos) >= n: break
        k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
        r = rmin + (rmax - rmin) * rnd.random() ** 2.4
        if any((x - px_) ** 2 + (y - py_) ** 2 < (r + pr + 2.5) ** 2 for px_, py_, pr in puestos): continue
        h = C.elipse(x, y, r * 1.25, r * 0.95, rnd.uniform(-0.4, 0.4)) & m
        if h.sum() < 3: continue
        puestos.append((x, y, r))
        sh = lambda a, b: ndimage.shift(h, (a, b), order=0, cval=False)
        labio = (sh(-1, -1) | sh(-1, 0) | sh(0, -1)) & ~h & m                              # media luna de arriba a la izquierda
        t = ((x - C.xx) * 0.65 + (y - C.yy) * 0.76) / (r + 0.5)                          # +1 hacia arriba a la izquierda
        # todo relativo al tono de la roca de alrededor, para que en la sombra el poro no salte como una raya
        lab = labio & (t > 0.0); claro = np.array(rgb(ROCA[0]), float)
        C.rgb[lab] = (C.rgb[lab] * 0.55 + claro * 0.45).astype(np.uint8)
        hondo = h & (t > -0.1); medio = h & (t <= -0.1) & (t > -0.6); pared = h & (t <= -0.6)
        C.rgb[hondo] = (C.rgb[hondo] * (0.36 if r >= 1.6 else 0.45)).astype(np.uint8)
        C.rgb[medio] = (C.rgb[medio] * 0.58).astype(np.uint8)
        C.rgb[pared] = (C.rgb[pared] * 0.8).astype(np.uint8)
    for pts in grietas:
        C.trazo(pts, ROCA[10], solo=m); C.trazo([(x + 0.6, y + 1) for x, y in pts], ROCA[2], solo=m)
        C.trazo([(x - 0.6, y - 1) for x, y in pts[1:]], ROCA[5], solo=m)


def relieve(C, m, rnd, fuerza=1.0):
    """Superficie de roca: bultos y hoyuelos suaves de dos tamaños, iluminados desde arriba a la izquierda,
    para que entre los poros la piedra no quede lisa como el yeso. Devuelve cuánto sube o baja la luz."""
    from arte import LIGHT
    rs = np.random.RandomState(rnd.randrange(1 << 30))
    h = ndimage.gaussian_filter(rs.randn(C.h, C.w), 1.6) * 3.0 + ndimage.gaussian_filter(rs.randn(C.h, C.w), 3.2) * 6
    gy, gx = np.gradient(h)
    return np.where(m, (-gx * LIGHT[0] - gy * LIGHT[1]) * 0.4 * fuerza, 0)


def percebe(C, x, y, r, rnd, solo=None):
    """Percebe (bellota de mar): un cono bajo de placas de concha blanquecina con costillas, más claro que
    la roca, y arriba la abertura en rombo cerrada por dos placas; sombra de contacto en la piedra."""
    m = C.elipse(x, y, r * 1.2, r)
    if solo is not None: m &= ndimage.binary_erosion(solo, iterations=1)
    if not m.any(): return
    C.oscurece(C.elipse(x + 1, y + 1.2, r * 1.3, r * 1.05) & ~m, 0.72)
    C.pieza(m, C.color(C.I_esfera(x - r * 0.3, y - r * 0.5, r * 1.3, r * 1.2, spec=0.3), PERCEBE, dither=0.1), perfil=PERCEBE[6])
    for k in range(6):                                                                  # costillas de las placas
        a = k / 6 * 2 * math.pi + 0.3
        C.trazo([(x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.5), (x + math.cos(a) * r * 1.1, y + math.sin(a) * r * 0.95)],
                PERCEBE[4] if math.cos(a) + math.sin(a) > -0.3 else PERCEBE[1], solo=m)
    ab = C.poly([(x - r * 0.42, y - r * 0.1), (x, y - r * 0.4), (x + r * 0.42, y - r * 0.1), (x, y + r * 0.22)]) & m
    if not ab.any(): ab = C.elipse(x, y - 0.2, 0.6, 0.6) & m
    C.rgb[ab] = rgb("#3a2e2a")
    C.px([(x - 0.3, y - r * 0.12)], PERCEBE[3])                                          # la junta de las dos placas
    C.px([(x - r * 0.45, y - r * 0.6)], PERCEBE[0])


def bulto(C, a, b, ancho, f=1.0, spec=0.2):
    """Un segmento abombado de brazo o pata: elipse alargada entre a y b, gorda en medio, con su luz."""
    (ax, ay), (bx, by) = a, b
    cx, cy = (ax + bx) / 2, (ay + by) / 2; L = math.hypot(bx - ax, by - ay) / 2 + ancho * 0.45
    rot = math.atan2(by - ay, bx - ax); c, s_ = math.cos(rot), math.sin(rot)
    dx, dy = C.xx - cx, C.yy - cy
    u, v = (dx * c + dy * s_) / L, (-dx * s_ + dy * c) / ancho
    m = u * u + v * v <= 1
    nz = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    nx, ny = u * c - v * s_, u * s_ + v * c
    I = C._I(nx * 0.9, ny * 0.9, nz + 0.15, spec=spec)
    return m, np.clip(I * f, 0, 1)


def pinza(C, s, rnd):
    """La pinza de un lado (s = -1 izquierda, 1 derecha): mero y carpo abombados que nacen bajo el
    caparazón y se solapan, palma abombada y los dos dedos con dientes romos por dentro, abiertos hacia arriba."""
    ox = 64
    segs = []
    for (a, b, w, f) in [((ox + s * 27, 63), (ox + s * 38.5, 51), 5.0, 0.86), ((ox + s * 38, 51.5), (ox + s * 44, 40), 4.8, 0.95)]:
        m, I = bulto(C, a, b, w, f)
        C.pieza(m, C.color(I, ROCA, dither=0.3), perfil=ROCA[10])
        segs.append(m)
        # el canto delantero del segmento, gastado y claro
        C.trazo([(a[0] + (b[0] - a[0]) * 0.25 - s * 1.5, a[1] + (b[1] - a[1]) * 0.25 - 2.6), (a[0] + (b[0] - a[0]) * 0.7 - s * 1.5, a[1] + (b[1] - a[1]) * 0.7 - 2.6)], ROCA[2], solo=m)
    for mm in segs: hoyos(C, mm & (C.dueno == C.dueno[mm].max()), rnd, 2, 1.1, 1.5)
    # la palma: masa abombada con su cresta de arriba y el talón
    palma, Ip = union_I(C, [(ox + s * 46, 35, 9.5, 8.5), (ox + s * 49, 30, 6.5, 5.5), (ox + s * 43, 40, 6, 5)], spec=0.25, mezcla=0.45)
    fijo_c = [((ox + s * 50, 30), (ox + s * 55, 20), 4.6, 3.8), ((ox + s * 55, 20), (ox + s * 56.5, 12), 3.8, 2.6), ((ox + s * 56.5, 12), (ox + s * 54, 6.5), 2.6, 1.1)]
    movil_c = [((ox + s * 42, 28), (ox + s * 41, 18), 4.0, 3.2), ((ox + s * 41, 18), (ox + s * 43.5, 10), 3.2, 2.2), ((ox + s * 43.5, 10), (ox + s * 48, 5.5), 2.2, 1.0)]
    movil, colm = miembro(C, movil_c, ROCA, f=0.88, spec=0.3)
    C.pieza(movil, colm, perfil=ROCA[9])
    for (x, y, r) in [(ox + s * 44.6, 21.5, 1.7), (ox + s * 44.9, 16, 1.6), (ox + s * 46.4, 11, 1.3)]:    # dientes romos del dedo móvil
        C.pieza(C.elipse(x, y, r, r * 1.1), C.color(C.I_esfera(x - 0.6, y - 0.6, r, r * 1.1, spec=0.3) * 0.9, ROCA, dither=0), perfil=ROCA[9])
    fijo, colf = miembro(C, fijo_c, ROCA, f=1.0, spec=0.3)
    C.pieza(fijo, colf, perfil=ROCA[9])
    for (x, y, r) in [(ox + s * 50.8, 22, 1.8), (ox + s * 52, 16.5, 1.7), (ox + s * 52.4, 11.4, 1.4)]:     # y los del pulgar
        C.pieza(C.elipse(x, y, r, r * 1.1), C.color(C.I_esfera(x - 0.6, y - 0.6, r, r * 1.1, spec=0.3), ROCA, dither=0), perfil=ROCA[9])
    C.pieza(palma, C.color(np.clip(Ip, 0, 1), ROCA, dither=0.35), perfil=ROCA[9])
    C.oscurece(C.elipse(ox + s * 47.5, 26, 3, 2) & (fijo | movil | palma), 0.75)
    C.px([(ox + s * 54.5, 7), (ox + s * 55.5, 8.5)], ROCA[0]); C.px([(ox + s * 47.5, 5.6), (ox + s * 46.5, 6.4)], ROCA[0])
    C.pieza(C.elipse(ox + s * 42.4, 28.4, 2.4, 2.2), C.color(C.I_esfera(ox + s * 41.8, 27.8, 2.4, 2.2, spec=0.4), ROCA, dither=0), perfil=ROCA[9])
    hoyos(C, palma & (C.dueno == C.dueno[palma].max()), rnd, 5, 1.1, 1.8, grietas=[[(ox + s * 42, 32), (ox + s * 44.6, 34.6), (ox + s * 44, 38)]])
    C.trazo(curva([(ox + s * 40, 32), (ox + s * 44, 27), (ox + s * 50, 25)], 3, cerrada=False), ROCA[1], solo=palma)
    return palma


def cangrejo():
    C = Comp(128, 92); rnd = random.Random(110)
    # ---- patas: cuatro por lado. Cada una sube desde debajo del caparazón hacia fuera hasta una rodilla en
    # ángulo, por encima del canto, y baja doblada a la uña que se clava en el suelo. Las de atrás, más altas,
    # más cortas, más finas y más oscuras, y medio tapadas por las de delante (se pintan antes)
    PATAS = [  # raíz, rodilla, punta (dx desde el eje, y); k = 0 la de delante
        ((34, 73), (47.5, 63), (41, 90)),
        ((36, 68), (53.5, 56), (51, 89.5)),
        ((37.5, 62.5), (58.5, 49), (58.5, 85.5)),
        ((39, 57), (61.2, 42.5), (63, 77.5)),
    ]
    for s in (-1, 1):
        for k in (3, 2, 1, 0):
            (r0, r1), (k0, k1), (p0, p1) = PATAS[k]
            f = 1.0 - 0.15 * k; esc = 1 - 0.1 * k
            raiz, rod, pun = (64 + s * r0, r1), (64 + s * k0, k1), (64 + s * p0, p1)
            # la tibia baja en arco: el tobillo queda algo hacia fuera de la recta rodilla-punta
            tob = (rod[0] + (pun[0] - rod[0]) * 0.66 + s * 2.2, rod[1] + (pun[1] - rod[1]) * 0.66)
            m, I = bulto(C, raiz, rod, 3.2 * esc, f * 0.95)                                # muslo, que sube
            C.pieza(m, C.color(I, ROCA, dither=0.25), perfil=ROCA[10])
            C.trazo([(raiz[0] + (rod[0] - raiz[0]) * 0.35 - 0.6, raiz[1] + (rod[1] - raiz[1]) * 0.35 - 2.2 * esc),
                     (raiz[0] + (rod[0] - raiz[0]) * 0.75 - 0.6, raiz[1] + (rod[1] - raiz[1]) * 0.75 - 2.2 * esc)], ROCA[2] if k < 2 else ROCA[4], solo=m)
            m, I = bulto(C, rod, tob, 2.8 * esc, f)                                        # tibia, que baja
            C.pieza(m, C.color(I, ROCA, dither=0.25), perfil=ROCA[10])
            C.trazo([(rod[0] - s * 0.2 - 1.4, rod[1] + 3), (tob[0] - 1.4, tob[1] - 3)], ROCA[3] if k < 2 else ROCA[5], solo=m)
            # la rodilla: un nudo abombado en el ángulo, con su brillo arriba a la izquierda
            rk = 2.5 * esc
            C.pieza(C.elipse(rod[0], rod[1], rk, rk * 0.95), C.color(C.I_esfera(rod[0] - 0.8, rod[1] - 0.9, rk, rk * 0.95, spec=0.5) * min(1, f * 1.05), ROCA, dither=0), perfil=ROCA[10])
            ua = C.capsula(tob, pun, 1.8 * esc, 0.5)                                       # uña, que se clava en punta
            C.pieza(ua, C.color(C.I_cil(tob, pun, 1.8, spec=0.3) * f, ROCA, dither=0.1), perfil=ROCA[10])
            C.pieza(C.elipse(tob[0], tob[1], 1.9 * esc, 1.8 * esc), C.color(C.I_esfera(tob[0] - 0.6, tob[1] - 0.6, 1.9 * esc, 1.8 * esc, spec=0.35) * f, ROCA, dither=0), perfil=ROCA[10])   # tobillo
            C.px([(pun[0] - s * 0.6, pun[1] - 1.4)], ROCA[3])
    # ---- ojos en pedúnculos, que salen de las cuencas del frente del caparazón
    for s in (-1, 1):
        a, b = (64 + s * 7, 46), (64 + s * 9, 30)
        C.pieza(C.capsula(a, b, 2.6, 2.2), C.color(C.I_cil(a, b, 2.6, spec=0.2), ROCA), perfil=ROCA[9])
        for y in (35, 40): C.trazo([(a[0] + s * 0.4 - 2, y), (a[0] + s * 0.4 + 2, y + 0.5)], ROCA[8], solo=C.capsula(a, b, 2.6, 2.2))
    # ---- las piezas de la boca: placas curvas bajo el canto del caparazón, en su sombra
    for s in (-1, 1):
        pp = C.poly(curva([(64 + s * 6.4, 72), (64 + s * 10, 72.6), (64 + s * 10.4, 78), (64 + s * 8.4, 82.4), (64 + s * 6.4, 81)], 4))   # el palpo de fuera
        C.pieza(pp, C.color(np.clip(C.I_esfera(64 + s * 8.2 - 1, 75, 3, 6, spec=0.1) * 0.6, 0, 1), ROCA, dither=0.2), perfil=ROCA[10])
        pl = C.poly(curva([(64 + s * 0.4, 70), (64 + s * 6, 70.5), (64 + s * 7.4, 76), (64 + s * 5.6, 82.6), (64 + s * 2.4, 85), (64 + s * 0.5, 84.4)], 5))
        Ipl = C.I_esfera(64 + s * 3.4 - 1.2, 76, 6, 9, spec=0.2) * 0.78                  # placa curva: abombada, al sol por arriba a la izquierda
        C.pieza(pl, C.color(np.clip(Ipl, 0, 1), ROCA, dither=0.2), perfil=ROCA[10])
        C.trazo(curva([(64 + s * 1.2, 79.6), (64 + s * 3.6, 80.8), (64 + s * 6, 79.4)], 3, cerrada=False), ROCA[9], solo=pl)   # la junta de la placa
        C.trazo(curva([(64 + s * 1.4, 80.8), (64 + s * 3.6, 82), (64 + s * 5.6, 80.6)], 3, cerrada=False), ROCA[5], solo=pl)
    # ---- las pinzas
    for s in (-1, 1): pinza(C, s, rnd)
    # ---- el caparazón: domo de piedra ancho y bajo, con sus regiones abombadas y dientes en el borde
    ctrl = [(26, 72), (22, 64), (24, 56), (30, 49), (40, 44), (52, 41), (64, 40), (76, 41), (88, 44), (98, 49),
            (104, 56), (106, 64), (102, 72), (88, 76), (64, 77), (40, 76)]
    cap = C.poly(curva(ctrl, 8))
    for s in (-1, 1):                                                                   # dientes de los lados
        for k, (x, y) in enumerate([(27, 52), (23, 58), (22, 65)]):
            cap |= C.poly(curva([(64 + s * (64 - x - 1), y - 3), (64 + s * (64 - x + 3.5), y), (64 + s * (64 - x - 1), y + 3)], 3))
    _, Ireg = union_I(C, [(64, 52, 16, 11), (44, 58, 15, 12), (84, 58, 15, 12), (64, 66, 18, 9), (34, 64, 9, 9), (94, 64, 9, 9)], spec=0.2, mezcla=0.5)
    I = np.clip(Ireg * 0.55 + C.I_esfera(60, 54, 46, 28, spec=0.25) * 0.55, 0, 1)
    I = I * (1 - 0.25 * np.clip((C.yy - 68) / 10, 0, 1))
    I = np.clip(I + relieve(C, cap, rnd), 0, 1)
    C.pieza(cap, C.color(I, ROCA, dither=0.2), perfil=ROCA[10])
    # surcos entre las regiones del caparazón, con el labio de abajo claro
    for pts in [[(50, 45), (53.5, 50), (52, 54), (53.5, 58), (52.5, 62)], [(78, 45), (74.5, 50), (76, 55), (74, 59), (75.5, 64)]]:
        C.trazo(curva(pts, 3, cerrada=False), ROCA[9], solo=cap); C.trazo(curva([(x + 1, y + 0.6) for x, y in pts], 3, cerrada=False), ROCA[2], solo=cap)
    hoyos(C, cap, rnd, 18, 1.1, 2.7, grietas=[[(34, 54), (37, 57), (36.4, 60), (38, 63)], [(92, 52), (94.6, 55.4), (93.4, 59)], [(66, 66), (69, 68.4), (68.4, 71)]])
    # aristas: el lomo y el canto de arriba recogen la luz; el canto de abajo, en sombra con su borde gastado
    alto = cap & ~ndimage.shift(cap, (1, 1), order=0, cval=False)
    C.rgb[alto & (C.yy < 62) & (C.xx < 92)] = rgb(ROCA[0])
    C.trazo(curva([(32, 50), (44, 44.6), (58, 42.2), (70, 42.2)], 4, cerrada=False), ROCA[1], solo=cap)
    canto = cap & ~ndimage.shift(cap, (-2.5, 0), order=0, cval=False)
    C.rgb[canto & (C.yy > 66)] = rgb(ROCA[8])
    filo = cap & ~ndimage.shift(cap, (-1, 0), order=0, cval=False) & ndimage.shift(cap, (-3, 0), order=0, cval=False)
    # ---- frente: cuencas de los ojos y las antenas cortas
    for s in (-1, 1):
        C.oscurece(C.elipse(64 + s * 7, 45.6, 4, 2.4) & cap, 0.55)
        C.trazo([(64 + s * 2.5, 70), (64 + s * 4, 64), (64 + s * 3, 60)], ROCA[6]); C.px([(64 + s * 3, 60)], ROCA[2])
    # ---- musgo: una mata gorda en el lomo derecho y otra más pequeña a la izquierda; líquenes en manchas
    for cx_, cy_, n, sx, sy in [(71, 48, 22, 6.5, 2.8), (41, 53, 12, 4.2, 2.2)]:
        base = C.elipse(cx_, cy_ + 1, sx * 1.3, sy * 1.3) & cap
        C.pieza(base, C.color(C.I_esfera(cx_ - 1, cy_, sx * 1.3, sy * 1.3) * 0.55, MUSGO, dither=0.3), perfil=MUSGO[6])
        for k in range(n):
            x = cx_ + rnd.gauss(0, sx * 0.6); y = cy_ + rnd.gauss(0, sy * 0.6)
            if cap[int(y), int(x)]: mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.8, 0.8), rnd.uniform(1.5, 3.4), 1.2, MUSGO, MUSGO[6], solo=cap | base)
    LIQ = ["#c8c890", "#a4a870", "#7c8254"]
    for x, y, r in [(31, 60, 2.2), (96, 58, 1.8), (62, 46.5, 1.5)]:
        lq = C.elipse(x, y, r * 1.3, r) & cap & ~C.elipse(x + 0.8, y - 0.4, r * 0.5, r * 0.4)
        C.rgb[lq] = rgb(LIQ[1]); C.rgb[lq & ~ndimage.binary_erosion(lq)] = rgb(LIQ[2])
        C.rgb[lq & ~ndimage.shift(lq, (1, 1), order=0, cval=False)] = rgb(LIQ[0])
    # ---- percebes en racimos, de tamaños distintos
    for x, y, r in [(47, 57, 3.0), (50.6, 59.4, 2.0), (44, 59.6, 1.6), (83, 61, 3.2), (87.4, 58.2, 2.2), (80.4, 64, 1.7),
                    (78, 67, 2.0), (91.6, 66.4, 1.6), (56.6, 49.6, 1.7)]:
        percebe(C, x, y, r, rnd, solo=cap)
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
