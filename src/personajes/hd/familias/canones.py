# Familia del cañoncito (base aprobada: C28 en hd2.py). Las variantes parten del mismo dibujo:
# conservan el hierro, el óxido y la forma; cambian el matiz de sombras y reflejos y llevan
# encima los detalles de su material (escarcha y nieve, o cristales que brotan del hierro).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, LIGHT, BAYER as BAYER_
from hd import tonos
from hd2 import canon, HIERRO
from villanos_hd import curva, plano_color

NIEVE = tonos(["#ffffff", "#eef8ff", "#d2eafa", "#a8cdec", "#7ea6d4", "#5678ac", "#36507e"], 9)
HIELO = tonos(["#f4feff", "#c8f0ff", "#8ed2f4", "#5aa6dc", "#3a78b8", "#24508a", "#14305a"], 9)
CRIS = tonos(["#fff4ff", "#ecc4ff", "#c890f4", "#a060dc", "#7a3cb8", "#562590", "#361466", "#1e0a3c"], 10)

BALAS = [(112, 104), (121, 104), (116.5, 97)]                              # la pila de munición del dibujo base
CHISPA = [(108, 16), (107, 15), (109, 15), (108, 14), (105, 12), (112, 13), (110, 9), (106, 15)]
HUMO = [(4, 44), (6, 40), (3, 36), (8, 34), (5, 31)]


def _lum(c):
    return c[..., 0] * 0.3 + c[..., 1] * 0.55 + c[..., 2] * 0.15


def matiz(C, sombra, luz, f_s=0.55, f_l=0.45, excluye=None):
    """Cambia el matiz de las sombras y los reflejos del hierro (solo de lo gris: óxido, lente y mecha no se tocan).
    La luminosidad se conserva, así que sigue siendo el mismo hierro con otra luz."""
    c = C.rgb.astype(float); L = _lum(c) / 255
    sat = (c.max(-1) - c.min(-1)) / (c.max(-1) + 1)
    gris = (C.dueno >= 0) & (C.dueno < 10 ** 6) & (sat < 0.32)
    if excluye is not None: gris &= ~excluye
    for col, w in ((sombra, np.clip((0.5 - L) / 0.4, 0, 1) * f_s), (luz, np.clip((L - 0.55) / 0.35, 0, 1) * f_l)):
        t = np.array(rgb(col), float); tl = _lum(t[None])[0] / 255
        dest = np.clip(t[None, None] * (L / max(tl, 1e-3))[..., None], 0, 255)
        w = (w * gris)[..., None]
        c = c * (1 - w) + dest * w
    C.rgb[:] = c.astype(np.uint8)


def metal(C):
    """Máscara del hierro pintado por piezas (sin píxeles sueltos)."""
    return (C.dueno >= 0) & (C.dueno < 10 ** 6)


def borde_alto(m):
    """Para cada columna, la primera fila ocupada (o -1)."""
    top = np.where(m.any(0), m.argmax(0), -1)
    return top


def recolorea_px(C, pts, cols):
    for (x, y), c in zip(pts, cols): C.rgb[y, x] = rgb(c)


# ---------------------------------------------------------------- hielo
def placa_nieve(C, m, rnd, sparks=0.12):
    """Sombrea una masa de nieve: la cara de arriba recibe la luz, el frente baja a azul y el labio de abajo
    queda en sombra; encima, cristalitos que brillan y algún hoyuelo azul."""
    cols = m.any(0); ytop = np.where(cols, m.argmax(0), 0); ybot = np.where(cols, C.h - 1 - m[::-1].argmax(0), 0)
    t = np.clip((C.yy - ytop[None]) / np.maximum(1, ybot - ytop + 1)[None], 0, 1)
    vert = 1.0 - 0.55 * t ** 1.4
    I = np.clip(0.45 * C.I_borde(m, R=3, spec=0.3) + 0.6 * vert, 0, 1)
    C.pieza(m, C.color(I, NIEVE, dither=0.35), perfil=NIEVE[7])
    ys, xs = np.where(m & (t < 0.4))
    for _ in range(int(len(xs) * sparks / 4)):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], "#ffffff")
    ys, xs = np.where(m & (t > 0.35) & (t < 0.8))
    for _ in range(int(len(xs) * sparks / 5)):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], NIEVE[5])


def manto_nieve(C, x0, x1, top, rnd, alto=(1.6, 4.2), bajo=(1.2, 2.6), goteo=0.35):
    """Nieve posada sobre un borde: lomo ondulado por arriba (montones suaves, no picos) y labio con
    goterones redondos por abajo."""
    f1, f2, p1, p2 = rnd.uniform(0.12, 0.2), rnd.uniform(0.3, 0.45), rnd.uniform(0, 6), rnd.uniform(0, 6)
    alt = lambda x: alto[0] + (alto[1] - alto[0]) * (0.5 + 0.35 * math.sin(x * f1 + p1) + 0.15 * math.sin(x * f2 + p2))
    n = max(3, int((x1 - x0) / 4))
    arriba = [(x0 + (x1 - x0) * k / n, top(x0 + (x1 - x0) * k / n) - alt(x0 + (x1 - x0) * k / n)) for k in range(n + 1)]
    abajo = []
    x = x1
    while x > x0:
        h = rnd.uniform(*bajo)
        if rnd.random() < goteo: h += rnd.uniform(1.8, 3.2)                     # goterón de nieve que cuelga
        abajo.append((x, top(x) + h)); x -= rnd.uniform(2.5, 4)
    pts = [(x0 - 1.5, top(x0) + 0.3)] + arriba + [(x1 + 1.5, top(x1) + 0.5)] + abajo
    m = C.poly(curva(pts, 8))
    placa_nieve(C, m, rnd)
    return m


def carambano(C, x, y, largo, ancho, rnd):
    """Forma y luz de un carámbano: nace ancho y se afila al colgar, algo torcido, con luz a la izquierda y
    núcleo azul. Devuelve (máscara, intensidad, detalles) sin pintarlo: lo pinta su costra, en una sola pieza."""
    tor = rnd.uniform(-0.9, 0.9)
    pts = curva([(x - ancho * 1.45, y - 3), (x - ancho * 0.8, y + largo * 0.22), (x - ancho * 0.3 + tor * 0.4, y + largo * 0.7),
                 (x + tor, y + largo), (x + ancho * 0.35 + tor * 0.4, y + largo * 0.66), (x + ancho * 0.85, y + largo * 0.2),
                 (x + ancho * 1.4, y - 3)], 6)
    m = C.poly(pts)
    t = np.clip((C.xx - x - tor * np.clip((C.yy - y) / largo, 0, 1)) / (ancho + 0.6), -1, 1)
    I = C._I(t, np.zeros_like(t) + 0.1, np.sqrt(1 - t * t * 0.9), spec=0.7, brillo=8)
    I = np.clip(I * (0.7 + 0.3 * np.clip((C.yy - y) / largo, 0, 1)) + 0.08, 0, 1)

    def detalles(solo):
        C.trazo([(x - ancho * 0.5, y + 1), (x - ancho * 0.25 + tor * 0.4, y + largo * 0.55)], HIELO[0], solo=solo)
        C.px([(x + tor, y + largo - 1)], "#ffffff")
    return m, I, detalles


def costra(C, xa, xb, fondo, carams, rnd, gordo=lambda x: 0.0):
    """Costra de hielo pegada bajo el canto del barril, de la que cuelgan los carámbanos: sigue la curva del hierro,
    con los dos bordes ondulados, se afila en los extremos y engorda donde gordo(x) lo pide (bajo los aros).
    Costra y carámbanos son una sola pieza de hielo translúcido, sin junta entre ellos."""
    f1, f2, p1, p2 = rnd.uniform(0.45, 0.7), rnd.uniform(1.0, 1.5), rnd.uniform(0, 6), rnd.uniform(0, 6)
    bultos = [(rnd.uniform(xa + 2, xb - 2), rnd.uniform(1.2, 2.2), rnd.uniform(1.4, 2.4)) for _ in range(2)]
    ruido = lambda x: (0.45 + 0.3 * math.sin(x * f1 + p1) + 0.25 * math.sin(x * f2 + p2)
                       + sum(h * math.exp(-((x - xc) / an) ** 2) for xc, h, an in bultos))
    xs = np.arange(xa, xb + 0.01, 1.5)
    sup, inf = [], []
    for x in xs:
        afila = math.sin(math.pi * (x - xa) / (xb - xa)) ** 0.7
        y = fondo(x)
        sup.append((x, y - (0.3 + 1.6 * ruido(x + 2.5) + 2.2 * gordo(x)) * afila))
        inf.append((x, y + (0.3 + 1.1 * ruido(x) + 1.6 * gordo(x)) * afila))
    mc =C.poly(curva(sup + inf[::-1], 3))
    # la costra mira hacia abajo: recibe poca luz directa, algo de rebote de la nieve en su labio y un brillo arriba
    hondo = np.clip((C.yy - np.interp(C.xx, xs, [p[1] for p in sup])) / 3.5, 0, 1)
    I = 0.16 + 0.55 * C.I_borde(mc, R=2.0, spec=0.6) + 0.1 * hondo
    m = mc.copy(); det = []
    for x, L in carams:
        yb = float(np.interp(x, xs, [p[1] for p in inf]))
        ancho = 1.0 + min(1.3, L * 0.1) + rnd.uniform(-0.15, 0.15)
        mk, Ik, dk = carambano(C, x, yb - 1.2, L + rnd.uniform(-0.6, 0.6), ancho, rnd)
        nuevo = mk & ~mc
        I[nuevo] = Ik[nuevo]; m |= mk; det.append(dk)
    col = C.color(np.clip(I, 0, 1), HIELO, dither=0.25).astype(float)
    detras = (C.dueno >= 0)[..., None]
    col = np.where(detras, col * 0.72 + C.rgb.astype(float) * 0.28, col)       # translúcido: deja ver el hierro y las patas
    C.pieza(m, col.astype(np.uint8), perfil=HIELO[7])
    for dk in det: dk(m)
    # brillo frío en el canto alto de la costra, donde toca el hierro, solo a ratos
    for x, y in sup[1:-1]:
        if rnd.random() < 0.35: C.trazo([(x, y + 1)] * 2, HIELO[1], solo=m)
    return m


def helecho(C, x, y, ang, L, rnd, solo, ramas=2, f=0.9):
    """Helecho de escarcha grande: un tallo que se curva y suelta ramas alternas, cada una con sus ramitas.
    Lleva relieve: cada trazo blanco tiene debajo a la derecha su sombra azul, así la escarcha se levanta del hierro."""
    trazos = []

    def crece(x, y, ang, L, nivel, f):
        lado = rnd.choice((-1, 1)); k = 0; paso_rama = rnd.uniform(1.6, 2.4)
        sig = paso_rama
        curv = rnd.uniform(-0.08, 0.08)
        while k < L:
            ang += curv + rnd.uniform(-0.1, 0.1)
            x, y = x + math.cos(ang), y + math.sin(ang); k += 1
            trazos.append((x, y, nivel, f * (1 - 0.45 * k / L)))
            if nivel > 0 and k >= sig and k < L - 1:
                crece(x, y, ang + lado * rnd.uniform(0.75, 1.05), (L - k) * rnd.uniform(0.45, 0.6), nivel - 1, f * 0.8)
                lado = -lado; sig += paso_rama * rnd.uniform(0.8, 1.25)
    crece(x, y, ang, L, ramas, f)
    for x, y, nivel, ff in trazos:                                             # primero las sombras, luego la escarcha
        punto(C, x + 1, y + 1, "#1a2c58", solo & ~escarcha_hecha(C), ff * 0.55)
    for x, y, nivel, ff in trazos:
        punto(C, x, y, "#f2faff" if nivel == ramas else "#cfe6f8", solo, ff)
        marca(C, x, y)


def escarcha_hecha(C):
    if not hasattr(C, "_escarcha"): C._escarcha = np.zeros((C.h, C.w), bool)
    return C._escarcha


def marca(C, x, y):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < C.w and 0 <= y < C.h: escarcha_hecha(C)[y, x] = True


def punto(C, x, y, color, solo, f=0.6):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < C.w and 0 <= y < C.h and solo[y, x]:
        C.rgb[y, x] = (C.rgb[y, x] * (1 - f) + np.array(rgb(color)) * f).astype(np.uint8)


def bola_nieve(C, x, y, r, rnd, solo=None):
    m = C.elipse(x, y, r, r * 0.96)
    if solo is not None: m &= solo
    I = C.I_esfera(x - 0.3, y - 0.3, r, r * 0.96, spec=0.25)
    C.pieza(m, C.color(I, NIEVE, dither=0.45), perfil=NIEVE[8])
    for _ in range(int(r * 1.5)):                                              # nieve apretada: grumos y una grieta
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(0, r * 0.8)
        px, py = int(round(x + math.cos(a) * d)), int(round(y + math.sin(a) * d))
        if 0 <= px < C.w and 0 <= py < C.h and m[py, px]: C.rgb[py, px] = rgb(rnd.choice([NIEVE[4], NIEVE[5], NIEVE[1]]))
    C.trazo([(x + r * 0.1, y + r * 0.2), (x + r * 0.45, y + r * 0.5)], NIEVE[6], solo=m)
    C.px([(x - r * 0.45, y - r * 0.5)], "#ffffff")


HFRIO = tonos(["#f4f9ff", "#d2deee", "#a6b8d2", "#7c90b2", "#5c6e94", "#445276", "#2e3a5a", "#1c2440", "#10152a"], 12)


def hierro_frio(C, cy, r_x):
    """Repinta el barril (tubo y culata) del C28 con una rampa continua de cilindro en hierro frío: canto alto
    que gira hacia atrás, banda de brillo en el tercio alto, bajada suave hasta la panza y un rebote azul abajo.
    Conserva el óxido y el hollín de la boca. Devuelve la máscara del barril."""
    it = max(range(len(C.piezas)), key=lambda i: C.piezas[i][0].sum())
    cuerpo = C.dueno == it
    c = C.rgb.astype(float); sat = (c.max(-1) - c.min(-1)) / (c.max(-1) + 1)
    oxido = cuerpo & (sat >= 0.25)
    gx = np.clip((C.xx - 106) / 14, 0, 0.995)
    r = np.where(C.xx > 106, 27 * np.sqrt(1 - gx ** 2), 21 + 6 * np.clip((C.xx - 20) / 90, 0, 1))
    t = np.clip((C.yy - cy) / r, -1, 1)
    s = lambda a, b: (lambda z: z * z * (3 - 2 * z))(np.clip((t - a) / (b - a), 0, 1))
    I = 0.64 + 0.29 * s(-1, -0.55) - 0.76 * s(-0.55, 0.88) + 0.12 * s(0.8, 1.0)
    I = I + 0.1 * np.exp(-((t + 0.5) / 0.1) ** 2)
    esf = np.sqrt(np.clip(1 - np.clip((C.xx - 103) / 18, 0, 1) ** 2, 0, 1))  # la culata se redondea hacia la derecha
    I = I * (0.45 + 0.55 * esf)
    col = C.color(np.clip(I, 0, 1), HFRIO, dither=0.45)
    keep = C.rgb.copy()
    C.rgb[cuerpo] = col[cuerpo]
    C.rgb[oxido] = keep[oxido]
    holl = cuerpo & (C.xx < 34)                                                # el hollín de la boca, como en el C28
    C.oscurece(holl & ((C.xx + C.yy) % 2 == 0), 0.82); C.oscurece(holl & (C.xx < 27), 0.85)
    for x0, y0, x1, y1 in [(46, 44, 54, 42), (72, 47, 80, 46), (50, 66, 55, 69)]:
        C.trazo([(x0, y0), (x1, y1)], HFRIO[1] if y0 < 50 else HFRIO[4], solo=cuerpo)
    return cuerpo


def canon_hielo():
    C = canon(); rnd = random.Random(38)
    cy = 58
    m0 = metal(C)
    r_x = lambda x: 21 + 6 * min(1, max(0, (x - 20) / 90))
    ARO = (34, 62, 90)

    def arriba(x):
        """Lo alto del cañón en cada columna: boca, tubo, aros y la cúpula de la culata (sin el oído de la mecha)."""
        t = []
        if 10 < x < 30: t.append(cy - 26 * math.sqrt(max(0, 1 - ((x - 20) / 10) ** 2)))
        if 20 <= x <= 106: t.append(cy - r_x(x))
        if 92 <= x < 120: t.append(cy - 27 * math.sqrt(max(0, 1 - ((x - 106) / 14) ** 2)))
        for xb in ARO:
            if xb <= x <= xb + 6: t.append(cy - r_x(xb) - 2.2)
        return min(t) if t else cy

    def abajo(x):
        t = []
        if 10 < x < 30: t.append(cy + 26 * math.sqrt(max(0, 1 - ((x - 20) / 10) ** 2)))
        if 20 <= x <= 106: t.append(cy + r_x(x))
        if 92 <= x < 120: t.append(cy + 27 * math.sqrt(max(0, 1 - ((x - 106) / 14) ** 2)))
        for xb in ARO:
            if xb <= x <= xb + 6: t.append(cy + r_x(xb) + 2.2)
        return max(t) if t else cy
    tubo = m0 & (C.yy < np.array([abajo(x + 0.5) for x in range(C.w)])[None] + 0.5) & (C.yy > 26)
    # el barril en hierro frío: una sola rampa de cilindro, del brillo del tercio alto a la sombra de la panza
    cuerpo = hierro_frio(C, cy, r_x)
    # matiz del resto (aros, patas, boca, cuenca): sombras azul hondo, reflejos blanco frío
    matiz(C, "#1c3266", "#eaf6ff", 0.6, 0.55, excluye=cuerpo)
    # luz rebotada de la nieve: la panza del tubo y de las patas recibe un azul claro
    panza = np.zeros_like(m0)
    for k in range(1, 4): panza |= m0 & ~np.roll(m0, -k, 0)
    C.tinte(panza & (C.yy > 70), "#8ec4ec", 0.22)
    # escarcha: un velo mate que sube desde la panza con el límite de arriba ondulado (trepa más por las juntas)
    # y se va oscureciendo hacia abajo con la sombra del cilindro
    ojo = C.elipse(98, 50, 11, 10)
    xs = np.arange(C.w) + 0.5
    lim = cy + 5 + 2.0 * np.sin(xs * 0.21 + 1.3) + 1.2 * np.sin(xs * 0.57 + 0.4)
    lim -= sum(7 * np.exp(-((xs - xb - 3) / 6) ** 2) for xb in ARO)
    lim += ndimage.gaussian_filter1d(np.random.default_rng(38).normal(0, 1.6, C.w), 1.2)
    d = C.yy - lim[None] + (BAYER_[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 2.2
    velo = tubo & ~ojo & (d > 0)
    w = np.clip(d / 15, 0, 1)
    c0, c1 = np.array(rgb("#b4cae6"), float), np.array(rgb("#1e3264"), float)
    fc = c0[None, None] * (1 - w[..., None]) + c1[None, None] * w[..., None]
    a = (0.2 + 0.25 * w)[velo][:, None]
    C.rgb[velo] = (C.rgb[velo] * (1 - a) + fc[velo] * a).astype(np.uint8)
    cuenca = C.elipse(98, 50, 9, 8.4) & ~C.elipse(98, 50.5, 7.4, 7)
    C.tinte(cuenca & (C.yy > 51), "#d4ecfa", 0.3)
    # helechos de escarcha: pocos y grandes, en el borde de abajo, en las juntas de los aros y alrededor de los
    # remaches de abajo; entre ellos se ve el hierro
    sitio = tubo & ~ojo
    for x, L in ((25, 12), (50, 13), (77, 14), (86.5, 9), (105, 12), (113, 8)):
        helecho(C, x, abajo(x) - 1.5, -math.pi / 2 + rnd.uniform(-0.35, 0.35), L, rnd, sitio)
    for xb in ARO:
        for xj, lado in ((xb - 1.2, -1), (xb + 7.2, 1)):
            helecho(C, xj, abajo(xj) - 3, -math.pi / 2 + lado * rnd.uniform(0.35, 0.6), rnd.uniform(8, 11), rnd, sitio, ramas=1)
        r = r_x(xb) + 2.2; ry = cy + r * 0.55
        for a in (-0.4, math.pi + 0.4, math.pi / 2 + rnd.uniform(-0.3, 0.3)):
            helecho(C, xb + 3 + math.cos(a) * 2.6, ry + math.sin(a) * 2.6, a, 4.5, rnd, sitio, ramas=1, f=0.75)
    # la munición: bolas de nieve en la pila y una en la boca, en lugar de balas de hierro
    inte = C.elipse(19, cy, 6, 19)
    bola_nieve(C, 19, cy + 5, 4.8, rnd, solo=inte)
    C.trazo([(23, cy + 6), (22, cy + 13), (20, cy + 17)], "#5a84b4")          # rebote frío en el borde del ánima
    for x, y in BALAS: bola_nieve(C, x, y, 4.8, rnd)
    # carámbanos: cuelgan de una costra de hielo que sigue el canto curvo de abajo y engorda bajo los aros;
    # más largos bajo los aros y bajo la boca
    fondo = lambda x: sum(abajo(x + o) * w for o, w in ((-2, 0.15), (-1, 0.2), (0, 0.3), (1, 0.2), (2, 0.15))) - 0.6
    bajo_aro = lambda x: sum(math.exp(-((x - xb - 3) / 3.5) ** 2) for xb in ARO)
    for xa, xb_, carams in [(12, 25.5, [(15, 4), (18.5, 8), (22.5, 5)]),
                            (33, 51, [(37.5, 9), (39.8, 11), (42.4, 6), (45, 3), (47.5, 6), (49.3, 3)]),
                            (60, 79, [(64.6, 13), (67.4, 8), (70.5, 4), (73.5, 6), (76.4, 3)]),
                            (87.5, 99.5, [(91.8, 12), (94.6, 7), (96.9, 3.5)]),
                            (109, 119, [(112.4, 7), (114.8, 5), (116.9, 3)])]:
        costra(C, xa, xb_, fondo, carams, rnd, gordo=bajo_aro)
    # nieve posada en lo alto: se amontona sobre los aros, adelgaza donde el hierro cae en curva (cúpula y
    # borde de la boca) y deja una sombra azul debajo de su reborde
    montones = lambda x: sum(2.6 * math.exp(-((x - xb - 3) / 4.5) ** 2) for xb in ARO)
    f1, p1 = rnd.uniform(0.25, 0.35), rnd.uniform(0, 6)
    xs = np.arange(12.5, 119.1, 1.5)
    suave = lambda x: sum(arriba(x + o) * w for o, w in ((-3, 0.1), (-1.5, 0.2), (0, 0.4), (1.5, 0.2), (3, 0.1)))
    alto = lambda x: min(arriba(x), suave(x))                                   # sobre el aro, la nieve rellena el escalón
    sup, inf = [], []
    for x in xs:
        d = (suave(x + 1) - suave(x - 1)) / 2
        nl = math.hypot(d, 1); nx, ny = d / nl, -1 / nl                        # normal hacia fuera
        cae = min(1, max(0.25, 1.15 - 0.55 * abs(d)))                         # en la cuesta la nieve resbala
        oido = 0.45 if 99 < x < 109 else 1.0                                  # el oído de la mecha asoma de la nieve
        g = (3.2 + 0.7 * math.sin(x * f1 + p1) + montones(x) * 1.3) * cae * oido + 0.6
        b = (1.3 + rnd.uniform(0, 1.2) + (rnd.uniform(1.5, 3) if rnd.random() < 0.18 and cae > 0.6 else 0)) * max(cae, 0.6)
        y = alto(x)
        if arriba(x) > y + 0.5: b += arriba(x) - y                              # baja hasta el hierro del tubo
        sup.append((x + nx * g, y + ny * g)); inf.append((x - nx * b, y - ny * b))
    nieve = C.poly(curva(sup + inf[::-1], 4))
    nieve &= C.yy < cy + 2
    for k in (1, 2, 3):                                                         # sombra azul bajo el reborde
        z = tubo & ~nieve & np.roll(np.roll(nieve, k, 0), k // 2, 1)
        C.tinte(z, "#24407a", 0.55 if k == 1 else 0.3)
    placa_nieve(C, nieve, rnd)
    for xb in ARO:                                                              # el montón sobre el aro proyecta su sombra a la derecha
        z = nieve & (np.abs(C.xx - xb - 8.5) < 1.5) & (C.yy > np.array([arriba(x + 0.5) for x in range(C.w)])[None] - 1.5)
        C.tinte(z, NIEVE[5], 0.4)
    ex, ey = 98, 50
    manto_nieve(C, 89, 106, lambda x: ey - 3 - (x - ex + 10) * 5 / 19 - 0.5, rnd, alto=(0.8, 1.6), bajo=(0.8, 1.4), goteo=0.2)
    # rodillas y pies con su poco de nieve
    for x0, ytop, f in ((84, 74, 0.7), (104, 74, 0.7), (30, 72, 0.95), (56, 72, 0.95)):
        yk = ytop + (104 - ytop) * 0.55
        manto_nieve(C, x0 - 3.5, x0 + 3.5, lambda x: yk - 3.6 + ((x - x0 - 0.5) / 5.6) ** 2 * 3, rnd, alto=(1.2, 1.8), bajo=(0.8, 1.2), goteo=0)
        manto_nieve(C, x0 - 4.5, x0 + 4, lambda x: 98 + ((x - x0 - 0.5) / 6) ** 2 * 2.5, rnd, alto=(1.0, 1.6), bajo=(0.7, 1.1), goteo=0)
    # la mecha helada: la chispa es un destello frío
    recolorea_px(C, CHISPA, ["#ffffff", "#d8f6ff", "#d8f6ff", "#9adcff", "#5aa8e8", "#9adcff", "#3a78c8", "#9adcff"])
    # en vez de humo, copos del último bolazo
    recolorea_px(C, HUMO, ["#d2eafa", "#ffffff", "#a8cdec", "#ffffff", "#d2eafa"])
    C.px([(10, 38), (2, 48), (9, 46)], "#eef8ff")
    return C


# ---------------------------------------------------------------- cristal
def prisma(C, x, y, ang, L, w, doble=False, perfil=True):
    """Cristal de seis caras visto de lado, en una sola pieza: tres caras planas (luz, frente, sombra) que
    convergen en la punta piramidal; arista clara entre la cara de luz y el frente, y un brillo. (x, y) es la base;
    con doble=True también acaba en punta por la base (esquirla suelta)."""
    ca, sa = math.cos(ang), math.sin(ang)
    u = (C.xx - x) * ca + (C.yy - y) * sa
    v = -(C.xx - x) * sa + (C.yy - y) * ca
    s = w * 1.35
    esc = np.clip((L - u) / s, 0, 1)
    if doble: esc = np.minimum(esc, np.clip(u / s, 0, 1))
    vn = v / (w * np.maximum(esc, 1e-3))
    m = (u >= (0 if doble else -1)) & (u <= L) & (np.abs(vn) <= 1) & (esc > 0.02)
    if not m.any(): return m
    I = np.zeros(C.xx.shape)
    for lo, hi, nv in ((-1.01, -0.3, -0.85), (-0.3, 0.35, 0.0), (0.35, 1.01, 0.85)):
        cara = (vn >= lo) & (vn < hi)
        Ic = C._I(np.full(C.xx.shape, -sa * nv), np.full(C.xx.shape, ca * nv), np.full(C.xx.shape, math.sqrt(1 - nv * nv * 0.9)), spec=0.5, brillo=6)
        I[cara] = Ic[cara] * (0.78 if nv > 0 else 1.0)
    punta = (esc < 1)
    I = I * (0.6 + 0.4 * np.clip(u / L, 0, 1)) if not doble else I * 0.95      # nace oscuro del hierro, se aclara hacia la punta
    I = np.clip(I + punta * 0.1, 0, 1)
    C.pieza(m, C.color(I, CRIS, dither=0.2), perfil=CRIS[9] if perfil else None)
    # aristas: clara entre luz y frente, oscura entre frente y sombra; veta interna y brillo
    arista = m & (np.abs(vn + 0.3) * w * np.maximum(esc, 0.2) < 0.5)
    C.rgb[arista] = rgb(CRIS[1])
    sombra = m & (np.abs(vn - 0.35) * w * np.maximum(esc, 0.2) < 0.45) & (u > 1)
    C.rgb[sombra] = rgb(CRIS[7])
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    if L > 8: C.trazo([P(L * 0.3, w * 0.0), P(L * 0.5, w * 0.12)], CRIS[2], solo=m)
    C.px([P(L - s * 0.9, -w * 0.62)], "#ffffff")
    return m


def local(C, x, y, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return (C.xx - x) * ca + (C.yy - y) * sa, -(C.xx - x) * sa + (C.yy - y) * ca


def mezcla(C, zona, color, f):
    """Mezcla un color sobre la zona con un peso por píxel (f puede ser una matriz)."""
    f = np.broadcast_to(np.asarray(f, float), zona.shape)[zona][:, None]
    C.rgb[zona] = (C.rgb[zona] * (1 - f) + np.array(rgb(color), float) * f).astype(np.uint8)


def reflejo_violeta(C, zona, x, y, R, f=0.6):
    """Luz del cristal sobre el hierro pegado a él: los brillos se vuelven lila claro y la luz rebotada de las
    sombras, violeta hondo. Solo cerca del racimo; cae rápido con la distancia."""
    d = np.hypot(C.xx - x, C.yy - y)
    peso = np.clip(1 - d / R, 0, 1) ** 1.3 * f
    z = zona & (peso > 0.03)
    if not z.any(): return
    L = _lum(C.rgb.astype(float)) / 255
    claro = z & (L > 0.5); hondo = z & (L <= 0.5)
    mezcla(C, claro, "#c49aff", peso * np.clip((L - 0.35) * 1.8, 0.4, 1))
    mezcla(C, hondo, "#5c2c9c", peso * 0.8)


def lengueta(C, P, s, base0, base1, alto, rnd):
    """Lengüeta de hierro levantada en el borde del agujero, doblada hacia fuera: canto claro arriba a la
    izquierda, sombra en el filo de abajo; al ser pieza aparte deja su sombra de contacto en el barril."""
    tip = (base1[0] + alto, base1[1] + s * rnd.uniform(1.0, 1.8))
    mid0 = ((base0[0] + tip[0]) / 2 + 0.6, (base0[1] + tip[1]) / 2 - s * 0.5)
    mid1 = ((base1[0] + tip[0]) / 2 - 0.3, (base1[1] + tip[1]) / 2 + s * 0.6)
    pts = [P(*base0), P(*mid0), P(*tip), P(*mid1), P(*base1)]
    m = C.poly(curva(pts, 5))
    if not m.any(): return m
    a, b = P(*((base0[0] + base1[0]) / 2, (base0[1] + base1[1]) / 2)), P(*tip)
    I = C.I_cil(a, b, 2.6, spec=0.4, brillo=10)
    I = np.clip(0.22 + I * 0.42, 0, 1)                                         # se ve la cara de dentro de la chapa, más oscura
    C.pieza(m, C.color(I, HIERRO, dither=0.15), perfil=HIERRO[7])
    luz = m & ~np.roll(m, 1, 0)                                                # canto roto de arriba: coge la luz
    C.rgb[luz] = rgb(HIERRO[1])
    C.rgb[luz & ~np.roll(m, 1, 1)] = rgb(HIERRO[0])
    return m


def racimo(C, x, y, ang, tam, sobre, rnd):
    """Varios prismas que brotan de un agujero roto en el hierro. El contorno del barril se hunde en el
    agujero, el canto delantero tapa la base de los cristales y a los lados asoman lengüetas levantadas."""
    Wp = 3.9 * tam + 1.6                                                        # medio ancho del boquete
    u, v = local(C, x, y, ang)
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    hund = lambda vv: -1.6 + 4.2 * (vv / Wp) ** 2                               # línea del canto roto (u), en U
    corte = -1.6 + 4.2 * (v / Wp) ** 2
    n0 = len(C.piezas)
    # grietas que se abren desde el agujero por el hierro
    for k in range(3):
        a = ang + math.pi + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.3)
        p0 = P(-0.5, (-1 if k % 2 else 1) * Wp * 0.8)
        L = rnd.uniform(3.5, 5.5) * (0.6 + 0.4 * tam)
        pts = [p0] + [(p0[0] + math.cos(a) * L * j / 3 + rnd.uniform(-0.7, 0.7), p0[1] + math.sin(a) * L * j / 3 + rnd.uniform(-0.7, 0.7)) for j in (1, 2, 3)]
        C.trazo(pts, "#14121e", solo=sobre)
        C.trazo([(px + 1, py + 1) for px, py in pts[:3]], "#9a9eb2", solo=sobre)
    guarda, guarda_d = C.rgb.copy(), C.dueno.copy()
    quita = sobre & (np.abs(v) < Wp) & (u > corte)
    C.dueno[quita] = -1                                                         # el contorno se hunde en el boquete
    hueco = (np.abs(v) < Wp * 0.92) & (u > corte - 1.4) & (u < corte + 1.6) & (u < 1.5)
    C.pieza(hueco, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#140a20"), np.uint8))
    for da, fl, fw in [(-0.55, 0.6, 0.78), (0.6, 0.66, 0.8), (0.28, 0.82, 0.86), (-0.16, 1.0, 1.0)][: 3 if tam < 0.75 else 4]:
        bx, by = P(-1.2, da * 2.6 * tam)
        prisma(C, bx, by, ang + da * 0.75, 16 * tam * fl + 2.5, 3.2 * tam * fw)
    # canto delantero del agujero: el hierro de delante vuelve a tapar la base de los cristales
    canto = sobre & ~quita & (np.abs(v) < Wp + 0.5) & (u > corte - 2.6)
    C.rgb[canto] = guarda[canto]; C.dueno[canto] = guarda_d[canto]
    filo = canto & (np.abs(v) < Wp) & (u > corte - 1.1)                        # el filo roto coge la luz
    C.rgb[filo] = rgb(HIERRO[1])
    C.rgb[filo & (v > Wp * 0.4)] = rgb(HIERRO[2])
    # lengüetas levantadas a los dos lados
    n1 = len(C.piezas)
    for s in (-1, 1):
        vv0, vv1 = s * Wp * 0.4, s * (Wp + 2.2)
        lengueta(C, P, s, (hund(vv0) - 1.4, vv0), (hund(Wp) - 1.0, vv1), rnd.uniform(4.2, 5.2) + tam * 1.5, rnd)
    zona = ((C.dueno >= 0) & (C.dueno < n0)) | ((C.dueno >= n1) & (C.dueno < 10 ** 6))
    reflejo_violeta(C, zona, *P(0.5, 0), R=Wp * 1.9 + 3, f=0.85)


def brote_rodilla(C, x, y, ang, rnd):
    """Cristales que revientan la placa de la rodilla: una grieta en la chapa con su labio, dos o tres prismas
    con cara de luz a la izquierda y de sombra a la derecha, y el violeta que rebota en la rodilla."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    u, v = local(C, x, y, ang)
    pierna = (C.dueno >= 0) & (C.dueno < 10 ** 6); n0 = len(C.piezas)
    grieta = ((u / 1.3) ** 2 + (v / 3.4) ** 2 <= 1)
    C.pieza(grieta & pierna, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#140a20"), np.uint8))
    for s in (-1, 1):                                                           # la grieta sigue por la chapa
        C.trazo([P(-0.3, s * 3.2), P(-1.2, s * 4.6), P(-1.0, s * 5.8)], "#14121e", solo=pierna)
    for da, dv, L, w in ((-0.45, -3.0, 7.0, 2.2), (0.5, 2.9, 7.5, 2.4), (0.0, 0.0, 11.0, 3.0)):   # de atrás adelante
        bx, by = P(-0.8, dv)
        prisma(C, bx, by, ang + da, L, w)
    # labio de la chapa levantado por delante: tapa la base de los prismas
    lab = C.poly(curva([P(-0.4, -3.8), P(0.9, -1.8), P(1.3, 0.4), P(0.7, 3.4), P(-1.1, 3.9), P(-1.9, 0)], 5))
    I = C._I(np.full(lab.shape, -sa * 0.3 + ca * 0.5), np.full(lab.shape, ca * 0.3 + sa * 0.5), np.full(lab.shape, 0.8), spec=0.5)
    I = np.clip(I * (0.75 + 0.35 * np.clip(u / 1.5 + 0.5, 0, 1)), 0, 1)
    C.pieza(lab, C.color(I, HIERRO, dither=0.15), perfil=HIERRO[6])
    luz = lab & (u > 0.2) & (v < 1.5)
    C.rgb[luz] = rgb(HIERRO[1])
    zona = ((C.dueno >= 0) & (C.dueno < n0)) | (C.dueno == len(C.piezas) - 1)
    reflejo_violeta(C, zona, *P(1.5, 0), R=8, f=0.85)


def trozo(C, pts, apex, rnd):
    """Fragmento de cristal roto: un poliedro visto de cerca. Cada cara (del vértice alto a cada arista) tiene su
    propia luz según hacia dónde mira; aristas claras en las caras de luz, oscuras en las de sombra, y un brillo."""
    m = C.poly(pts)
    if not m.any(): return m
    ax, ay = apex; I = np.zeros(m.shape)
    ang_px = np.arctan2(C.yy - ay, C.xx - ax)
    N = len(pts)
    angs = [math.atan2(py - ay, px - ax) for px, py in pts]
    for k in range(N):
        a0, a1 = angs[k], angs[(k + 1) % N]
        d1 = (a1 - a0) % (2 * math.pi)
        dentro = ((ang_px - a0) % (2 * math.pi)) <= d1
        mx, my = (pts[k][0] + pts[(k + 1) % N][0]) / 2 - ax, (pts[k][1] + pts[(k + 1) % N][1]) / 2 - ay
        L = math.hypot(mx, my) + 1e-6
        Ic = C._I(np.full(m.shape, mx / L * 0.8), np.full(m.shape, my / L * 0.8), np.full(m.shape, 0.6), spec=0.6, brillo=8)
        I[dentro] = Ic[dentro]
    I = np.clip(0.18 + I * 0.9 + 0.1 * np.clip(1 - np.hypot(C.xx - ax, C.yy - ay) / 6, 0, 1), 0, 1)
    C.pieza(m, C.color(I, CRIS, dither=0.15), perfil=CRIS[9])
    for px, py in pts:                                                         # aristas desde el vértice alto
        luz = (px - ax) + (py - ay) < 0
        C.trazo([(ax, ay), (ax + (px - ax) * 0.85, ay + (py - ay) * 0.85)], CRIS[1] if luz else CRIS[7], solo=m)
    C.px([(ax - 1, ay)], "#ffffff")
    return m


def canon_sin_balas():
    """El C28 tal cual, pero sin su pila de balas de hierro (aquí la munición es de cristal y no debe asomar)."""
    import hd2

    class SinBalas(hd2.Comp):
        def pieza(self, m, col, perfil=None):
            if perfil == "#0c0a18": return                                    # solo las balas de la pila llevan este perfil
            super().pieza(m, col, perfil)
    viejo = hd2.Comp; hd2.Comp = SinBalas
    try: return hd2.canon()
    finally: hd2.Comp = viejo


def canon_cristal():
    C = canon_sin_balas(); rnd = random.Random(50)
    cy = 58
    m0 = metal(C)
    top0 = borde_alto(m0 & (C.yy < 50))
    # el hierro sigue siendo el del C28, con sus sombras gris azuladas; el violeta solo aparece donde hay cristal
    for x, ang, tam in [(50, -1.68, 1.15), (79, -1.42, 0.9), (113, -0.85, 0.85), (23, -2.2, 0.7)]:
        racimo(C, x, top0[x] + 2.5, ang, tam, m0, rnd)
    brote_rodilla(C, 29, 90, -1.85, rnd)                                     # brote en la rodilla delantera
    # la boca: resplandor violeta dentro del ánima y una esquirla cargada que brilla en lo oscuro
    inte = C.elipse(19, cy, 6, 19)
    d = np.sqrt(((C.xx - 18) / 6) ** 2 + ((C.yy - cy - 6) / 12) ** 2)
    mezcla(C, inte & (d < 1), "#7a34c0", np.clip(1 - d, 0, 1) ** 1.2 * 0.6)
    C.trazo([(23, cy + 6), (22, cy + 13), (20, cy + 17)], "#8a62c4")           # el borde del ánima recoge la luz
    prisma(C, 16, cy + 9, -1.2, 10, 2.6, doble=True)
    # la pila de munición: fragmentos de cristal de tamaños distintos, unos de pie y otros caídos
    for x, y, a, L, w in [(116, 107, -1.28, 13, 3.0), (109, 107, -2.0, 9, 2.4), (123, 107, -0.75, 7, 2.0)]:
        prisma(C, x, y, a, L, w)
    trozo(C, [(102, 107), (104, 101.5), (109, 100.5), (112.5, 104), (111, 108), (104.5, 108.6)], (106.5, 103), rnd)
    trozo(C, [(117, 108), (118.5, 103.5), (122.5, 102.5), (125.5, 105.5), (124, 108.6)], (121, 105), rnd)
    trozo(C, [(112, 108.6), (113, 106), (116, 105.6), (117, 108.6)], (114.5, 106.6), rnd)
    # en vez de humo, polvo de cristal del último disparo
    recolorea_px(C, HUMO, ["#c890f4", "#fff4ff", "#a060dc", "#ecc4ff", "#7a3cb8"])
    C.px([(9, 40), (2, 46)], "#ecc4ff")
    return C


GUIONES = {"V_CANON_HIELO": canon_hielo, "V_CANON_CRISTAL": canon_cristal}
