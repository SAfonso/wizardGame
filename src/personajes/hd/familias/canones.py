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
    """Carámbano: cono algo torcido que cuelga, luz a la izquierda, núcleo azul y punta clara."""
    tor = rnd.uniform(-0.7, 0.7)
    pts = curva([(x - ancho, y - 1), (x - ancho * 0.75, y + largo * 0.3), (x - ancho * 0.25 + tor * 0.5, y + largo * 0.75), (x + tor, y + largo),
                 (x + ancho * 0.3 + tor * 0.5, y + largo * 0.7), (x + ancho * 0.8, y + largo * 0.3), (x + ancho, y - 1)], 6)
    m = C.poly(pts)
    if not m.any(): return m
    t = np.clip((C.xx - x) / (ancho + 0.5), -1, 1)
    I = C._I(t, np.zeros_like(t) + 0.1, np.sqrt(1 - t * t * 0.9), spec=0.6, brillo=10)
    I = I * (0.72 + 0.28 * np.clip((C.yy - y) / largo, 0, 1))             # más claro hacia la punta: la luz la atraviesa
    C.pieza(m, C.color(I, HIELO, dither=0.2), perfil=HIELO[8])
    C.trazo([(x - ancho * 0.45, y), (x - ancho * 0.2 + tor * 0.5, y + largo * 0.6)], HIELO[0], solo=m)
    C.px([(x + tor, y + largo - 1)], "#ffffff")
    return m


def racimo_carambanos(C, x, y, largos, rnd):
    """Un labio de hielo pegado al borde y de él cuelgan varios carámbanos, el más largo en medio."""
    n = len(largos); w = 2.2 * n + 1
    labio = C.elipse(x, y, w, 1.7)
    I = C.I_esfera(x - 1, y - 0.5, w, 1.7, spec=0.5)
    C.pieza(labio, C.color(I, HIELO, dither=0.2), perfil=HIELO[8])
    for k, L in enumerate(largos):
        carambano(C, x - w + 2.2 + k * (2 * w - 4.4) / max(1, n - 1), y + 0.5, L, rnd.uniform(1.7, 2.3), rnd)


def punto(C, x, y, color, solo, f=0.6):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < C.w and 0 <= y < C.h and solo[y, x]:
        C.rgb[y, x] = (C.rgb[y, x] * (1 - f) + np.array(rgb(color)) * f).astype(np.uint8)


def helecho(C, x, y, ang, L, solo):
    """Escarcha en helecho: un tallo fino de cristal pálido con ramitas alternas a 60 grados que se acortan."""
    for k in range(L):
        px, py = x + math.cos(ang) * k, y + math.sin(ang) * k
        punto(C, px, py, "#e6f6ff", solo)
        if k >= 1:
            d = 1 if k % 2 else -1; bl = max(1, (L - k) // 2)
            for j in range(1, bl + 1):
                punto(C, px + math.cos(ang + d * 1.05) * j, py + math.sin(ang + d * 1.05) * j, "#c4e2f6", solo, 0.45 if j == 1 else 0.3)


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
    top0 = borde_alto(m0 & (C.yy < 50))
    # matiz: sombras azul hondo, reflejos blanco frío; el óxido y la lente siguen siendo los suyos
    matiz(C, "#1c3266", "#eaf6ff", 0.6, 0.55)
    # luz rebotada de la nieve: la panza del tubo y de las patas recibe un azul claro
    panza = np.zeros_like(m0)
    for k in range(1, 4): panza |= m0 & ~np.roll(m0, -k, 0)
    C.tinte(panza & (C.yy > 70), "#8ec4ec", 0.3)
    # costra de escarcha bajo la nieve: se aclara a puntos y se pierde hacia abajo
    prof = C.yy - top0[None].astype(float)
    for d0, f in ((0, 0.55), (2, 0.4), (4, 0.25)):
        z = m0 & (prof >= d0) & (prof < d0 + 2) & (C.xx > 12) & (C.xx < 114)
        C.tinte(z & (BAYER_[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < f), "#e4f2fc", 0.6)
    # escarcha en las juntas: el canto de cada aro y el borde de la cuenca del ojo blanquean
    for xb in (34, 62, 90):
        C.tinte(m0 & (np.abs(C.xx - xb) < 1) & (C.yy < 80), "#d4ecfa", 0.45)
        C.tinte(m0 & (np.abs(C.xx - xb - 6.5) < 1.2) & (C.yy < 80) & ((C.yy.astype(int) % 3) == 0), "#d4ecfa", 0.55)
    cuenca = C.elipse(98, 50, 9, 8.4) & ~C.elipse(98, 50.5, 7.4, 7)
    C.tinte(cuenca & (C.yy > 49), "#d4ecfa", 0.35)
    # helechos de escarcha que trepan por el hierro frío desde la panza y desde los aros
    for x, y, a, L in [(47, 79, -1.95, 9), (75, 81, -1.75, 10), (100, 82, -1.45, 8), (41, 66, -0.35, 6),
                       (112, 78, -2.0, 9), (117, 62, -2.6, 7)]:
        helecho(C, x, y, a, L, m0)
    # la munición: bolas de nieve en la pila y una en la boca, en lugar de balas de hierro
    inte = C.elipse(19, cy, 6, 19)
    bola_nieve(C, 19, cy + 5, 4.8, rnd, solo=inte)
    C.trazo([(23, cy + 6), (22, cy + 13), (20, cy + 17)], "#5a84b4")          # rebote frío en el borde del ánima
    for x, y in BALAS: bola_nieve(C, x, y, 4.8, rnd)
    # carámbanos: cuelgan de la panza del tubo entre las patas, de la culata y del reborde de la boca
    def fondo_tubo(x):
        r = 21 + 6 * min(1, max(0, (x - 20) / 90))
        if x > 106: r = 27 * math.sqrt(max(0, 1 - ((x - 106) / 14) ** 2))
        return cy + r
    for x, largos in [(44, (5, 10, 6)), (70, (7, 12, 5)), (94, (8, 4)), (113, (6, 9))]:
        racimo_carambanos(C, x, fondo_tubo(x) - 0.5, largos, rnd)
    racimo_carambanos(C, 19, cy + 25, (4, 7), rnd)
    # nieve posada en lo alto: un manto sobre el tubo y la boca, otro en el párpado del ojo
    manto_nieve(C, 15, 110, lambda x: float(top0[int(round(x))]), rnd, alto=(2.2, 5), bajo=(1.6, 2.8))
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


def racimo(C, x, y, ang, tam, sobre, rnd):
    """Varios prismas que brotan del mismo punto, abiertos en abanico, con grietas y luz violeta en el hierro."""
    # grietas cortas en el hierro alrededor de la base
    for _ in range(3):
        a = ang + math.pi + rnd.uniform(-1.3, 1.3); L = rnd.uniform(3, 5) * tam
        pts = [(x, y), (x + math.cos(a) * L * 0.5 + rnd.uniform(-0.8, 0.8), y + math.sin(a) * L * 0.5 + rnd.uniform(-0.8, 0.8)), (x + math.cos(a) * L, y + math.sin(a) * L)]
        C.trazo(pts, "#24103e", solo=sobre); C.trazo([(px + 1, py) for px, py in pts[1:]], "#9a86b8", solo=sobre)
    # resplandor violeta en el hierro de alrededor: la luz que rebota en las caras
    d = np.sqrt((C.xx - x) ** 2 + (C.yy - y) ** 2); R = 10 * tam
    zona = sobre & (d < R)
    if zona.any():
        f = (1 - d[zona] / R) ** 1.5 * 0.5; c = np.array(rgb("#a868f0"), float)
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + c * f[:, None]).astype(np.uint8)
    # los prismas: primero los de atrás (pequeños, a los lados), el grande delante
    for da, fl, fw in [(-0.6, 0.55, 0.75), (0.62, 0.62, 0.8), (0.3, 0.8, 0.85), (-0.18, 1.0, 1.0)][: 3 if tam < 0.75 else 4]:
        prisma(C, x + da * 2.5 * tam, y, ang + da, 16 * tam * fl, 3.2 * tam * fw)


def canon_cristal():
    C = canon(); rnd = random.Random(50)
    cy = 58
    m0 = metal(C)
    top0 = borde_alto(m0 & (C.yy < 50))
    # matiz: sombras violeta hondo, reflejos lila; el hierro sigue siendo hierro (y su óxido, óxido)
    matiz(C, "#2c1652", "#f0e2ff", 0.55, 0.5)
    # racimos que brotan del hierro: en lo alto del tubo, en la culata, en el reborde de la boca y en una rodilla
    for x, ang, tam in [(50, -1.72, 1.15), (79, -1.4, 0.9), (113, -0.8, 0.85), (22, -2.3, 0.75)]:
        racimo(C, x, top0[x] + 3, ang, tam, m0, rnd)
    racimo(C, 29, 90, -2.55, 0.68, m0, rnd)                                    # brote en la rodilla delantera
    racimo(C, 118, 74, 0.55, 0.55, m0, rnd)                                    # y otro bajo la culata
    # la munición: una esquirla asoma en el ánima, brillando en lo oscuro; la pila es de esquirlas
    inte = C.elipse(19, cy, 6, 19)
    C.tinte(inte & C.elipse(18, cy + 5, 6, 10), "#6a2ca0", 0.35)
    prisma(C, 16, cy + 9, -1.2, 10, 2.6, doble=True)
    for x, y, a, L, w in [(105, 104, 0.05, 12, 2.8), (115, 105, -0.15, 11, 2.6), (110, 99, -0.55, 12, 2.6)]:
        prisma(C, x, y, a, L, w, doble=True)
    # en vez de humo, polvo de cristal del último disparo
    recolorea_px(C, HUMO, ["#c890f4", "#fff4ff", "#a060dc", "#ecc4ff", "#7a3cb8"])
    C.px([(9, 40), (2, 46)], "#ecc4ff")
    return C


GUIONES = {"V_CANON_HIELO": canon_hielo, "V_CANON_CRISTAL": canon_cristal}
