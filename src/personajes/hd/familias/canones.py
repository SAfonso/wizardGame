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


def matiz(C, sombra, luz, f_s=0.55, f_l=0.45):
    """Cambia el matiz de las sombras y los reflejos del hierro (solo de lo gris: óxido, lente y mecha no se tocan).
    La luminosidad se conserva, así que sigue siendo el mismo hierro con otra luz."""
    c = C.rgb.astype(float); L = _lum(c) / 255
    sat = (c.max(-1) - c.min(-1)) / (c.max(-1) + 1)
    gris = (C.dueno >= 0) & (C.dueno < 10 ** 6) & (sat < 0.32)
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
    """Carámbano: nace ancho pegado al hierro y se afila al colgar, algo torcido. Es hielo translúcido: deja ver
    un poco lo que tiene detrás, lleva luz a la izquierda, núcleo azul, un hilo de brillo y la punta clara."""
    tor = rnd.uniform(-0.9, 0.9)
    pts = curva([(x - ancho * 1.45, y - 2), (x - ancho * 0.8, y + largo * 0.22), (x - ancho * 0.3 + tor * 0.4, y + largo * 0.7),
                 (x + tor, y + largo), (x + ancho * 0.35 + tor * 0.4, y + largo * 0.66), (x + ancho * 0.85, y + largo * 0.2),
                 (x + ancho * 1.4, y - 2)], 6)
    m = C.poly(pts)
    if not m.any(): return m
    t = np.clip((C.xx - x - tor * np.clip((C.yy - y) / largo, 0, 1)) / (ancho + 0.6), -1, 1)
    I = C._I(t, np.zeros_like(t) + 0.1, np.sqrt(1 - t * t * 0.9), spec=0.7, brillo=8)
    I = np.clip(I * (0.7 + 0.3 * np.clip((C.yy - y) / largo, 0, 1)) + 0.08, 0, 1)
    col = C.color(I, HIELO, dither=0.2).astype(float)
    detras = (C.dueno >= 0)[..., None]
    col = np.where(detras, col * 0.7 + C.rgb.astype(float) * 0.3, col)          # translúcido sobre el hierro y las patas
    C.pieza(m, col.astype(np.uint8), perfil=HIELO[7])
    C.trazo([(x - ancho * 0.5, y), (x - ancho * 0.25 + tor * 0.4, y + largo * 0.55)], HIELO[0], solo=m)
    if largo > 6: C.px([(x - ancho * 0.4, y + 1)], "#ffffff")
    C.px([(x + tor, y + largo - 1)], "#ffffff")
    return m


def escarcha(C, x, y, ang, L, rnd, solo, nivel=2, f=0.7):
    """Escarcha en helecho que crece sola: un tallo que se tuerce un poco a cada paso y suelta ramas a deshora,
    a un lado o al otro, cada vez más cortas y más tenues."""
    if L < 1.5: return
    px_, py_ = x, y
    for k in range(int(L)):
        ang += rnd.uniform(-0.28, 0.28)
        px_, py_ = px_ + math.cos(ang), py_ + math.sin(ang)
        punto(C, px_, py_, "#eaf8ff" if nivel == 2 else "#cfe8f8", solo, f * (1 - 0.5 * k / L))
        if nivel > 0 and k >= 1 and rnd.random() < 0.42:
            escarcha(C, px_, py_, ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.15), (L - k) * rnd.uniform(0.35, 0.65), rnd, solo, nivel - 1, f * 0.75)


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
    # matiz: sombras azul hondo, reflejos blanco frío; el óxido y la lente siguen siendo los suyos
    matiz(C, "#1c3266", "#eaf6ff", 0.6, 0.55)
    # luz rebotada de la nieve: la panza del tubo y de las patas recibe un azul claro
    panza = np.zeros_like(m0)
    for k in range(1, 4): panza |= m0 & ~np.roll(m0, -k, 0)
    C.tinte(panza & (C.yy > 70), "#8ec4ec", 0.3)
    # escarcha: un velo de motas que sube desde la panza y se pierde hacia arriba, más cerrado en las juntas
    fondo = np.array([abajo(x + 0.5) for x in range(C.w)])[None]
    alt = fondo - C.yy
    ruido = np.random.default_rng(38).random(alt.shape)
    C.tinte(tubo & (ruido < 0.5 * np.exp(-alt / 3.5)), "#d4ecfa", 0.45)
    for xb in ARO:
        for xj in (xb - 0.5, xb + 6.5):
            junta = tubo & (np.abs(C.xx - xj) < 1.4) & (C.yy > cy - 10)
            C.tinte(junta & (ruido < 0.25 + 0.3 * np.clip((C.yy - cy + 10) / 30, 0, 1)), "#d4ecfa", 0.5)
    cuenca = C.elipse(98, 50, 9, 8.4) & ~C.elipse(98, 50.5, 7.4, 7)
    C.tinte(cuenca & (C.yy > 49), "#d4ecfa", 0.35)
    # helechos de escarcha: muchos y apretados abajo, que trepan; en las juntas crecen de lado
    ojo = C.elipse(98, 50, 11, 10)
    sitio = tubo & ~ojo
    x = 23.0
    while x < 117:
        yb = abajo(x) - 1.5
        escarcha(C, x, yb, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(5, 13), rnd, sitio, f=0.85)
        x += rnd.uniform(3.5, 6.5)
    for xb in ARO:
        for xj, lado in ((xb - 1, math.pi), (xb + 7, 0.0)):
            for _ in range(3):
                y0 = rnd.uniform(cy - 2, abajo(xj) - 3)
                escarcha(C, xj, y0, lado + (-0.5 if lado == 0 else 0.5) * rnd.uniform(0.2, 1.0), rnd.uniform(4, 8), rnd, sitio, nivel=1, f=0.75)
    # la munición: bolas de nieve en la pila y una en la boca, en lugar de balas de hierro
    inte = C.elipse(19, cy, 6, 19)
    bola_nieve(C, 19, cy + 5, 4.8, rnd, solo=inte)
    C.trazo([(23, cy + 6), (22, cy + 13), (20, cy + 17)], "#5a84b4")          # rebote frío en el borde del ánima
    for x, y in BALAS: bola_nieve(C, x, y, 4.8, rnd)
    # carámbanos: nacen del canto curvo de abajo, entre las patas; más largos bajo los aros y bajo la boca
    for x, L in [(15, 4), (18.5, 8), (22.5, 5), (39, 11), (41.5, 6), (44.3, 3), (46.8, 6), (48.9, 3),
                 (64.6, 13), (67.4, 8), (70.5, 4), (73.5, 6), (76.4, 3), (91.8, 12), (94.6, 7), (96.9, 3.5),
                 (112.4, 7), (114.8, 5), (116.9, 3)]:
        ancho = 1.0 + min(1.3, L * 0.1) + rnd.uniform(-0.15, 0.15)
        carambano(C, x, abajo(x) - 0.8, L + rnd.uniform(-0.6, 0.6), ancho, rnd)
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


def boquete(C, x, y, ang, W, rnd, sobre):
    """Agujero abierto en el hierro por donde sale el cristal: grietas que se abren desde él, el hueco oscuro
    y el resplandor violeta que rebota en el metal de alrededor (solo aquí, cerca del cristal)."""
    u, v = local(C, x, y, ang)
    for _ in range(4):                                                         # grietas: surco oscuro y canto de luz abajo
        a = ang + math.pi + rnd.uniform(-1.4, 1.4); L = rnd.uniform(4, 7) * W / 3
        p0 = (x + math.cos(a) * W * 0.6, y + math.sin(a) * W * 0.6)
        pts = [p0]
        for k in range(1, 4):
            pts.append((p0[0] + math.cos(a) * L * k / 3 + rnd.uniform(-0.9, 0.9), p0[1] + math.sin(a) * L * k / 3 + rnd.uniform(-0.9, 0.9)))
        C.trazo(pts, "#0e0e18", solo=sobre)
        C.trazo([(px + 1, py + 1) for px, py in pts[:3]], "#8a8ea2", solo=sobre)
    d = np.sqrt(u ** 2 + (v * 0.8) ** 2); R = W * 2.6
    zona = sobre & (d < R)
    if zona.any(): mezcla(C, zona, "#a46ae8", (1 - np.clip(d / R, 0, 1)) ** 1.6 * 0.42)
    H = W * 0.32 + 0.8
    hueco = ((u / H) ** 2 + (v / W) ** 2 <= 1)
    C.pieza(hueco, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#120a1c"), np.uint8))
    return H


def labio(C, x, y, ang, W, H, rnd):
    """El hierro levantado alrededor del agujero: un reborde roto por delante con dientes doblados hacia fuera
    que tapan la base del cristal (y le dejan su sombra de contacto)."""
    u, v = local(C, x, y, ang)
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda uu, vv: (x + ca * uu - sa * vv, y + sa * uu + ca * vv)
    aro = ((u / (H + 2.4)) ** 2 + (v / (W + 2.2)) ** 2 <= 1) & ~((u / (H - 0.3)) ** 2 + (v / (W - 0.5)) ** 2 <= 1) & (u < 0.6)
    t = np.clip(-u / (H + 2.4), 0, 1)                                          # el canto de arriba coge la luz, el de abajo cae en sombra
    Ia = C._I(np.clip(v / (W + 2.2), -1, 1) * 0.5, -0.7 + 1.4 * t, np.full(aro.shape, 0.7), spec=0.6, brillo=10)
    C.pieza(aro, C.color(Ia, HIERRO, dither=0.2), perfil=HIERRO[6])
    n = 3 if W < 3.5 else 4
    for k in range(n):
        vk = -W * 0.9 + 1.8 * W * (k + 0.5) / n + rnd.uniform(-0.5, 0.5)
        ub = -H * math.sqrt(max(0, 1 - (vk / W) ** 2)) - 0.6
        alto = rnd.uniform(3.4, 5.0) * (1 - 0.25 * abs(vk) / W)
        lado = 1 if vk > 0 else -1
        b0, b1, tip = P(ub, vk - 2.4), P(ub, vk + 2.4), P(ub + alto, vk + lado * rnd.uniform(0.8, 1.8))
        diente = C.poly(curva([b0, P(ub + alto * 0.5, vk - 1.2 + lado * 0.4), tip, P(ub + alto * 0.5, vk + 1.2 + lado * 0.4), b1], 4))
        # chapa doblada en canal: una mitad mira a la luz, la otra a la sombra
        base = ((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2)
        I = C.I_cil(base, tip, 2.0, spec=0.6, brillo=10)
        C.pieza(diente, C.color(np.clip(I * 1.1 + 0.05, 0, 1), HIERRO, dither=0.15), perfil=HIERRO[6])
        C.px([tip], HIERRO[0] if lado < 0 else HIERRO[2])
    mezcla(C, (aro | (C.dueno == len(C.piezas) - 1)) & (u > -H - 0.5), "#b080f0", 0.25)   # reflejo del cristal en el filo


def racimo(C, x, y, ang, tam, sobre, rnd):
    """Varios prismas que brotan de un agujero del hierro, abiertos en abanico; el metal roto tapa su base."""
    W = 4.2 * tam + 0.6
    H = boquete(C, x, y, ang, W, rnd, sobre)
    for da, fl, fw in [(-0.6, 0.55, 0.75), (0.62, 0.62, 0.8), (0.3, 0.8, 0.85), (-0.18, 1.0, 1.0)][: 3 if tam < 0.75 else 4]:
        bx, by = x + math.cos(ang + math.pi / 2) * da * 3.2 * tam, y + math.sin(ang + math.pi / 2) * da * 3.2 * tam
        prisma(C, bx - math.cos(ang) * 1.5, by - math.sin(ang) * 1.5, ang + da * 0.8, 16 * tam * fl + 1.5, 3.2 * tam * fw)
    labio(C, x, y, ang, W, H, rnd)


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
    racimo(C, 28, 89, -2.35, 0.8, m0, rnd)                                      # brote en la rodilla delantera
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
