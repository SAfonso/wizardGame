# Familia del caracol (C29 caracol de escarcha y su variante V_CARACOL_HOJ, caracol de hojalata).
# Un caracol largo pegado al suelo, con la cabeza alzada a la izquierda, los ojos en lo alto de los cuernos
# y una concha enorme y GRUESA: es la pista de la lección de tipos, así que la concha se lee como una casa
# pesada de paredes gordas (labio grueso en la boca, vueltas abultadas como tubos).
# La concha es una sola vuelta en espiral que crece desde el ápice hasta la boca, abajo a la izquierda; el
# cuerpo sale de dentro de esa boca (se pinta antes que el labio) y se alarga hasta la cabeza.
# C29: concha de hielo macizo con nieve encima y carámbanos; cuerpo de babosa helada sobre una placa de hielo.
# V_CARACOL_HOJ: la misma concha, con la misma forma, hecha de chapas de hojalata solapadas y remachadas.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, plano_color

PIEL = tonos(["#eef4fa", "#c8d6e6", "#9cb0c8", "#768aa2", "#56687e", "#3c4a60", "#262f42"], 10)     # babosa helada
PIEL_L = tonos(["#eeeef2", "#ccccd6", "#a4a6b4", "#7e8092", "#5c5e70", "#40404f", "#282834"], 10)   # babosa de la de hojalata
HIELO = tonos(["#ffffff", "#e2f6ff", "#b4e2fa", "#84c4ee", "#5a9cd8", "#3c74ba", "#284f90", "#183264"], 11)
NIEVE = tonos(["#ffffff", "#eef8ff", "#d2eafa", "#a8cdec", "#7ea6d4", "#5678ac"], 8)
LATA = tonos(["#ffffff", "#e6ecf4", "#b8c2d2", "#8c98ac", "#667088", "#485068", "#2e3448", "#1a1e2c"], 11)
SOLD = tonos(["#e8e6dc", "#b4b2a8", "#88867e", "#62605a", "#42403c", "#2a2826"], 8)               # estaño de soldar, mate
OXIDO = tonos(["#e0a070", "#b86a38", "#8a4622", "#5a2a14"], 5)
OJO_C = ["#b8cce6", "#7c96c0", "#4a6292", "#22305a"]                                            # iris de hielo oscuro

AX, AY = 72, 44          # ápice de la espiral
R0, G = 48.0, 2.1        # radio de la vuelta de fuera junto a la boca, y cuánto crece la concha por vuelta
PHI0 = math.radians(128)  # dónde acaba la vuelta: la boca, abajo a la izquierda, junto a la cabeza
SUELO = 90


def relieve(C, h, k=1.0):
    """Factor de luz de un relieve pequeño (altura h) sobre una superficie: >1 donde mira a la luz."""
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.6))
    I = C._I(-gx * k, -gy * k, np.ones_like(gx))
    I0 = C._I(np.zeros_like(gx), np.zeros_like(gx), np.ones_like(gx))
    return I / I0


def espiral(C):
    """Coordenadas de la concha: T crece hacia fuera vuelta a vuelta; u es la posición dentro de la vuelta
    (0 junto a la sutura de dentro, 1 en la de fuera); a es el ángulo desde la boca."""
    dx, dy = C.xx - AX, C.yy - AY
    r = np.hypot(dx, dy) + 1e-6
    phi = np.arctan2(dy, dx)
    a = ((PHI0 - phi) % (2 * math.pi)) / (2 * math.pi)
    T = np.log(r / R0) / math.log(G) + a                                    # T < 0: dentro de la concha
    u = 1 - ((-T) % 1.0)
    rx, ry = dx / r, dy / r
    return T, u, a, rx, ry, r


def borde_fuera(a):
    """Radio del borde de fuera de la concha a la altura a (0 en la boca, 1 al dar la vuelta)."""
    return R0 * G ** (-a)


def punto(a, rr):
    phi = PHI0 - a * 2 * math.pi
    return AX + math.cos(phi) * rr, AY + math.sin(phi) * rr


def cerca_apice(r):
    """0 en el ápice, 1 a partir de las vueltas grandes: cerca del centro las vueltas se funden en un botón
    liso y la espiral solo se lee por su línea de sutura, que se va afinando."""
    return np.clip((r - 5.0) / 13.0, 0, 1) ** 1.2


def concha_I(C, T, u, rx, ry, spec=0.4, brillo=14, tubo=0.95):
    """Cada vuelta es un tubo gordo: la normal se inclina hacia el ápice en su borde de dentro y hacia fuera
    en el de fuera; encima, la cúpula de toda la concha."""
    w = (u * 2 - 1)
    w = np.sign(w) * np.abs(w) ** 0.75
    tubo = tubo * cerca_apice(np.hypot(C.xx - AX, C.yy - AY))
    gx, gy = (C.xx - AX - 3) / 42, (C.yy - AY - 6) / 42
    nx = rx * w * tubo + gx * 0.5
    ny = ry * w * tubo + gy * 0.5
    nz = np.sqrt(np.clip(1 - (w * tubo) ** 2, 0.05, 1)) + 0.2
    return C._I(nx, ny, nz, spec=spec, brillo=brillo)


# ------------------------------------------------------------------------------------------------ el cuerpo
def tentaculo(C, base, tip, r0, r1, f, ramp, arrugas=True, bulbo=False, tapa=None):
    mid = ((base[0] + tip[0]) / 2 + (1.5 if tip[1] < 50 else 0), (base[1] + tip[1]) / 2 - (0 if tip[1] < 50 else 0.8))
    pts = curva([base, mid, tip], 8, cerrada=False)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        t = k / (len(pts) - 1); rr = r0 + (r1 - r0) * t
        mm = C.capsula(p, q, rr); Ii = C.I_cil(p, q, rr, spec=0.35)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
    if bulbo:                                                                   # punta redonda y algo más gorda
        rb = r1 * 1.3
        e = C.elipse(tip[0], tip[1], rb, rb * 0.95)
        I = np.where(e, C.I_esfera(tip[0] - rb * 0.4, tip[1] - rb * 0.5, rb * 1.2, rb * 1.15, spec=0.5), I); m |= e
    if tapa is not None: m &= ~tapa                                             # nace tapado por la cabeza
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.15), perfil=ramp[8])
    if arrugas:
        for t in (0.3, 0.52, 0.7):
            p = pts[int(t * (len(pts) - 1))]
            C.oscurece(C.elipse(p[0] + 0.3, p[1] + 1.2, r0 + 1, 0.9) & m, 0.86)
    if bulbo:
        C.px([(tip[0] - r1 * 0.55, tip[1] - r1 * 0.6)], ramp[0])
    return m


def cuerpo(C, rnd, ramp, helado=True):
    """Babosa: cabeza redonda alzada a la izquierda, cuernos con ojos, cuernos cortos de punta redonda,
    boca con sus labios y un pie largo pegado al suelo."""
    tent = []
    # cuernos de arriba (largos, con el ojo en la punta). Nacen tapados por la cabeza
    for base, tip, r0, r1, f in [((27, 62), (31, 30), 3.4, 2.2, 0.8), ((19, 63), (11, 33), 3.6, 2.3, 1.0)]:
        tentaculo(C, base, tip, r0, r1, f, ramp)
        tent.append((tip, r1, f))
    # cuerpo de una pieza: cabeza, cuello que entra en la concha y pie largo hasta la cola
    partes = [(21, 66, 11.5, 10.5), (14.5, 73, 8, 7.5), (30, 73, 11, 9.5), (42, 77, 12, 8.5), (40, 72.5, 8, 7.5), (48, 73.5, 7, 7),
              (28, 86, 23, 4.6), (77, 84, 33, 7), (110, 86, 13, 5), (120, 88, 6, 3)]
    m, I = union_I(C, partes, spec=0.35, mezcla=0.3)
    base = curva([(5, 90), (60, 91.5), (118, 90.5), (126, 90)], 8, cerrada=False)
    yb = np.interp(C.xx[0], [p[0] for p in base], [p[1] for p in base])
    m = ndimage.gaussian_filter(m.astype(float), 1.6) > 0.5                  # contorno suave, sin muescas entre masas
    m &= C.yy < yb[None, :]
    # la cabeza: una bola de piel lisa y húmeda, con su propia luz
    cab = np.clip((34 - C.xx) / 10, 0, 1) * np.clip((82 - C.yy) / 3, 0, 1)
    Ih = C.I_esfera(17, 69, 16, 16, spec=0.45, brillo=12)
    I = I * (1 - cab * 0.7) + Ih * cab * 0.7
    # piel de caracol: tubérculos separados por surcos en toda la piel. En el pie son largos y van en hileras
    # a lo largo del cuerpo; en la cabeza y el cuello, más pequeños y redondos
    pie = np.clip((C.xx - 40) / 14, 0, 1) * np.clip((C.yy - 74) / 5, 0, 1)
    sem = []
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=1))
    for _ in range(2400):
        k = rnd.randrange(len(xs)); x, y = xs[k] + rnd.random(), ys[k] + rnd.random()
        e = 1.0 + 1.8 * pie[int(y), int(x)]                                       # alargamiento
        rr = rnd.uniform(3.3, 4.0) + 0.4 * pie[int(y), int(x)]
        if all((x - a) ** 2 / ee + (y - b) ** 2 > (rr * rr if ee < 1.5 else rr * rr * 0.9) for a, b, ee in sem): sem.append((x, y, e))
    S = np.array(sem)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 / S[:, 2] + (C.yy[..., None] - S[:, 1]) ** 2)
    ds = np.sort(d, axis=2)
    h = np.sqrt(np.clip((ds[..., 1] - ds[..., 0]) / 3.0, 0, 1))
    peso = 0.45 + 0.2 * pie
    F = relieve(C, ndimage.gaussian_filter(h, 0.8) * 2.4, 1.0)
    F = F / F[m].mean()
    I = np.clip(I * 1.0 * (1 + (F - 1) * peso), 0, 1)
    surco = (ds[..., 1] - ds[..., 0]) < 0.6
    I = np.where(surco, I * 0.86, I)
    C.F_piel = (F, surco)
    col = C.color(I, ramp, dither=0.06)
    C.pieza(m, col, perfil=ramp[8])
    # piel mojada: cada tubérculo que mira a la luz brilla en su lomo (puntos claros que siguen la forma)
    lom = m & (F > 1.15) & (I > 0.6) & ~surco & (ds[..., 0] < 1.2)
    C.tinte(lom, ramp[0], 0.5)
    C.piel_cuerpo = (m.copy(), col)
    # orla del pie: banda clara con pliegues que ondulan, pegada al suelo
    orla = m & (C.yy > yb[None, :] - 3.2) & (C.xx > 8)
    C.tinte(orla, ramp[3], 0.45)
    x = 12.0
    while x < 122:
        C.trazo([(x, yb[int(x)] - 3), (x - 0.6, yb[int(x)] - 0.5)], ramp[6], solo=orla)
        x += rnd.uniform(3.2, 5.6)
    # brillo húmedo grande en la cabeza, arriba a la izquierda: lámina curva con el núcleo casi blanco,
    # y otros más pequeños sobre el lomo del cuello y del pie
    for (x, y, L, H, ang, f) in [(12.6, 64.5, 4.4, 1.6, -0.75, 1.0), (7.6, 71.2, 2.2, 1.0, -1.2, 0.85), (35, 68.6, 2.8, 1.1, 0.3, 0.8),
                                 (60, 78.2, 3.6, 1.1, 0.05, 0.7), (86, 78, 3, 1.0, 0.0, 0.7), (105, 81.6, 2.6, 1.0, 0.1, 0.6)]:
        e = C.elipse(x, y, L, H, rot=ang) & m
        C.tinte(e, ramp[1], 0.5 * f)
        C.tinte(C.elipse(x - 0.4, y - 0.2, L * 0.65, max(0.8, H * 0.5), rot=ang) & m, "#ffffff", 0.9 * f)
    # el morro: el frente de la cabeza, redondo; la boca es una hendidura en sombra debajo, metida bajo el morro
    mor = C.elipse(10.5, 74.5, 5.5, 4.6) & m
    Im = np.clip(C.I_esfera(10.8, 74.8, 6.6, 5.8, spec=0.35) * 0.95 * (1 + (F - 1) * 0.6), 0, 1)
    cm = C.color(np.where(surco, Im * 0.85, Im), ramp, dither=0.06).astype(float)
    am = np.clip((1 - np.hypot((C.xx - 10.5) / 5.5, (C.yy - 74.5) / 4.6)) / 0.35, 0, 1)[mor][:, None]   # se funde con la cabeza
    C.rgb[mor] = (C.rgb[mor] * (1 - am) + cm[mor] * am).astype(np.uint8)
    bajo = m & C.elipse(11.5, 80.6, 7, 2.4) & ~C.elipse(10.5, 74.5, 5.5, 4.6)
    C.oscurece(bajo, 0.72)                                                         # el morro le hace sombra a la boca
    rend = np.zeros((C.h, C.w), bool)
    rp = curva([(5.4, 79.2), (8.2, 80.6), (11.8, 81.0), (15.6, 80.2)], 4, cerrada=False)
    for k, (p, q) in enumerate(zip(rp, rp[1:])):
        rend |= C.capsula(p, q, 0.9 - 0.4 * k / len(rp))
    C.rgb[rend & m] = rgb(ramp[9])
    C.tinte(ndimage.shift(rend, (1, 0), order=0) & m & ~rend, ramp[3], 0.4)         # el borde de abajo coge la luz del suelo
    # tentáculos menores: dos cilindros cortos que salen del morro hacia delante y abajo, con la punta redonda;
    # el de detrás, más oscuro y más corto
    tapa = C.elipse(10.8, 74.5, 4.6, 4.2)
    tentaculo(C, (10.5, 71.8), (4.4, 68.6), 2.0, 1.6, 0.72, ramp, arrugas=False, bulbo=True, tapa=tapa)
    tentaculo(C, (9.6, 75.4), (3.8, 77.2), 2.3, 1.8, 1.0, ramp, arrugas=False, bulbo=True, tapa=tapa)
    # ojos en la punta de los cuernos: bulbo de piel, globo con iris, pupila y brillo, y un párpado pesado
    for (tx, ty), r1, f in tent:
        bul = C.elipse(tx, ty, 5, 4.7)
        C.pieza(bul, C.color(np.clip(C.I_esfera(tx - 0.6, ty - 0.6, 5, 4.7, spec=0.4) * f, 0, 1), ramp), perfil=ramp[8])
        gx, gy = tx - 0.6, ty + 0.5
        glo = C.elipse(gx, gy, 3.6, 3.3)
        di = np.sqrt(((C.xx - gx) / 3.6) ** 2 + ((C.yy - gy) / 3.3) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(OJO_C): col[di >= k / len(OJO_C)] = rgb(c)
        C.pieza(glo, col)
        C.pieza(C.elipse(gx + 0.2, gy + 0.6, 1.7, 1.2), plano_color(C, "#06080e"))
        C.px([(gx - 1.6, gy - 0.2), (gx - 0.8, gy - 0.2)], "#ffffff")
        lid = bul & (C.yy < ty - 0.8 + 0.22 * (C.xx - tx))
        C.pieza(lid, C.color(np.clip(C.I_esfera(tx - 1, ty - 2.5, 5.4, 4, spec=0.35) * f, 0, 1), ramp), perfil=ramp[8])
        canto = lid & ~ndimage.shift(lid, (-1, 0), order=0)
        C.rgb[canto] = rgb(ramp[7])
        low = glo & ~C.elipse(gx, gy - 0.5, 3.6, 3.3)
        C.rgb[low] = rgb(ramp[4])
    return m, yb


# ------------------------------------------------------------------------------------------------- el suelo
def placa_hielo(C, rnd):
    """Placa de hielo bajo el caracol: cara de arriba clara, canto de delante azul con grietas, y el borde
    irregular, desconchado a bocados."""
    xs = np.linspace(4, 124, 16)
    atras = [(x, 86.8 + rnd.uniform(-0.8, 0.8)) for x in xs]
    abajo = [(x, 93.2 + 0.7 * math.sin(x * 0.31) + rnd.uniform(-0.5, 0.4)) for x in xs[::-1]]
    m = C.poly(curva([(1.5, 90.5)] + atras + [(126.5, 90)] + abajo, 5))
    for (x, y, r) in [(22, 94, 2.6), (63, 94.2, 3.2), (97, 93.8, 2.2), (125, 92, 2.4), (2, 92.6, 2)]:   # desconchones
        m &= ~C.elipse(x, y, r * 1.4, r)
    m |= C.elipse(116, 91.6, 4.5, 2.4) & ~C.elipse(119, 94, 3, 1.6)                                    # un trozo que asoma
    frente = 90.6 + 0.6 * np.sin(C.xx * 0.21) + 0.4 * np.sin(C.xx * 0.57)
    cara = m & (C.yy < frente)
    I = np.where(cara, 0.82 - 0.18 * np.clip((frente - C.yy) / 4, 0, 1),
                 0.55 - 0.3 * np.clip((C.yy - frente) / 3.5, 0, 1) + 0.1 * np.sin(C.xx * 0.9 + C.yy) * 0.5)
    C.pieza(m, C.color(np.clip(I, 0, 1), HIELO, dither=0.35), perfil=HIELO[9])
    C.tinte(m & (np.abs(C.yy - frente) < 0.8), HIELO[0], 0.7)                     # la arista coge la luz
    for pts in [[(30, 91), (32, 92.4), (31.5, 93.6)], [(74, 91), (72.5, 92.6)], [(106, 91), (108, 93)]]:   # grietas del canto
        g = np.zeros((C.h, C.w), bool)
        for p, q in zip(pts, pts[1:]): g |= C.capsula(p, q, 0.55)
        C.oscurece(g & m & ~cara, 0.65); C.tinte(ndimage.shift(g, (0, 1), order=0) & m & ~cara & ~g, HIELO[1], 0.5)
    for x in (12, 48, 88):                                                         # destellos de escarcha
        C.px([(x, 89)], "#ffffff"); C.px([(x - 1, 89), (x + 1, 89)], HIELO[1])
    return m


def rastro(C, rnd):
    """Rastro de baba que deja detrás: lámina fina y brillante, de borde ondulado, que se corta y se afina."""
    xs = np.linspace(28, 126, 18)
    arriba = [(x, 88.4 - 0.8 * math.sin(x * 0.27) + rnd.uniform(-0.4, 0.4)) for x in xs]
    abajo = [(x, 92.4 + 0.9 * math.sin(x * 0.19 + 1) + rnd.uniform(-0.5, 0.5) - 1.6 * np.clip((x - 104) / 22, 0, 1)) for x in xs[::-1]]
    m = C.poly(curva([(24, 90.6)] + arriba + [(127, 89.8)] + abajo, 5))
    m &= ~C.elipse(88, 93.2, 5, 1.6) & ~C.elipse(52, 93.4, 3.5, 1.4)
    for (x, y, r) in [(20, 91.4, 1.6), (15, 91.8, 1.1), (110, 93.2, 1.2)]:
        m |= C.elipse(x, y, r * 1.5, r)
    I = C._I(np.zeros_like(C.xx) - 0.2, np.zeros_like(C.xx) - 0.9, np.ones_like(C.xx), spec=0.5, brillo=8) * 0.75
    I = I - 0.25 * np.clip((C.yy - 89) / 4, 0, 1)
    R = tonos(["#f4f6fa", "#c8ccd8", "#9aa0b2", "#6e7488", "#4a5062"], 7)
    C.pieza(m, C.color(np.clip(I, 0, 1), R, dither=0.3), perfil=R[6])
    for (x, y, L) in [(36, 90.5, 4), (62, 90.8, 5), (96, 90.6, 3), (118, 90.4, 3)]:
        for k in range(L): C.px([(x + k, y)], "#ffffff" if 0 < k < L - 1 else R[1])
    return m


# ------------------------------------------------------------------------------------------------ la concha
def concha(C, material, rnd):
    T, u, a, rx, ry, r = espiral(C)
    m = (T < 0) & (C.yy < SUELO - 6.5 + 1.2 * np.sin(C.xx * 0.4))
    hielo = material == "hielo"
    if hielo:
        ramp, perfil = HIELO, HIELO[10]
        I = concha_I(C, T, u, rx, ry, spec=0.55, brillo=18)
        prof = np.clip(1 - np.abs(u * 2 - 1) ** 1.6, 0, 1)                    # el lomo de la vuelta casi blanco
        prof = 1 - cerca_apice(r) * (1 - prof)
        I = np.clip(I * (0.62 + 0.45 * prof), 0, 1)
        col = C.color(I, ramp, dither=0.3)
    else:
        ramp, perfil = LATA, LATA[10]
        I = concha_I(C, T, u, rx, ry, spec=0.9, brillo=26, tubo=0.85)
        col = C.color(I, ramp, dither=0.12)
    C.i_concha = len(C.piezas)
    C.pieza(m, col, perfil=perfil)
    # sutura: UNA línea en espiral que nace en el ápice, fina y suave, y se abre y se ahonda vuelta a vuelta
    # hasta llegar a la boca; la vuelta de fuera monta sobre la de dentro y le hace sombra
    ancho = r * (1 - 1 / G)
    fade = cerca_apice(r)
    t_fin = math.log(R0 / 4.2) / math.log(G)
    f_sut = np.ones((C.h, C.w))
    ts = np.linspace(1.0, t_fin, 260)
    pts = [(AX + math.cos(PHI0 - 2 * math.pi * t) * R0 * G ** -t, AY + math.sin(PHI0 - 2 * math.pi * t) * R0 * G ** -t) for t in ts]
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        s = k / (len(pts) - 2)                                                  # 0 junto a la boca, 1 en el ápice
        w = 1.3 - 0.7 * s ** 0.8
        f = 0.42 + 0.3 * s ** 1.5
        c = C.capsula(p, q, w)
        f_sut = np.where(c, np.minimum(f_sut, f), f_sut)
    sut = m & (f_sut < 1)
    C.rgb[sut] = (C.rgb[sut] * f_sut[sut][:, None]).astype(np.uint8)
    dpx = np.minimum(u, 1 - u) * ancho
    lado_luz = (rx * -0.6 + ry * -0.8)                                          # >0: mitad de la concha que mira a la luz
    sombra = m & ~sut & (u > 0.5) & ((1 - u) * ancho < 3.4) & (lado_luz > -0.2) & (fade > 0.3)
    C.rgb[sombra] = (C.rgb[sombra] * (0.78 + 0.2 * (1 - fade[sombra]))[:, None]).astype(np.uint8)
    C.tinte(m & ~sut & (u < 0.5) & (dpx < 2.4) & (lado_luz > 0) & (fade > 0.4), ramp[1], 0.45)   # canto de la vuelta de fuera
    # líneas de crecimiento: crestas suaves que cruzan la vuelta, a trechos desiguales
    for aa in ([0.07, 0.19, 0.27, 0.41, 0.5, 0.66, 0.73, 0.9] if hielo else []):
        ro = borde_fuera(aa)
        for v in range(2):
            rr0, rr1 = ro / G ** (v + 1), ro / G ** v
            pts = [punto(aa + 0.02 * t * t, rr0 + 1.5 + (rr1 - rr0 - 3) * t) for t in np.linspace(0, 1, 6)]
            cr = np.zeros((C.h, C.w), bool); so = np.zeros((C.h, C.w), bool)
            for p, q in zip(pts, pts[1:]):
                cr |= C.capsula(p, q, 0.6)
                so |= C.capsula((p[0] + 0.9, p[1] + 0.9), (q[0] + 0.9, q[1] + 0.9), 0.6)
            C.oscurece(so & ~cr & m, 0.86); C.tinte(cr & m, ramp[1], 0.3)
    # ápice: la primera vuelta es un botón liso, sin borde: solo un brillo arriba a la izquierda donde acaba la línea
    C.tinte(C.elipse(AX - 1.6, AY - 1.8, 2.6, 1.9, rot=-0.5) & m, ramp[0], 0.55)
    C.px([(AX - 2, AY - 2)], "#ffffff")
    return m, T, u, a, rx, ry, r


def boca(C, material, ramp_piel, rnd):
    """La boca de la concha: el hueco, el cuerpo que sale de dentro y, por encima, el labio: una pared gruesa
    con su cara de dentro en sombra y su canto redondo al sol."""
    hielo = material == "hielo"
    ramp = HIELO if hielo else LATA
    ux, uy = math.cos(PHI0), math.sin(PHI0)                                   # a lo largo de la boca, hacia el suelo
    nx_, ny_ = -math.sin(PHI0), math.cos(PHI0)                                # hacia fuera de la concha (arriba a la izquierda)
    p0, p1 = punto(0.0, R0 / G), punto(0.0, R0)
    A = (R0 - R0 / G) / 2 + 1.0; B = 8.4
    cx, cy = (p0[0] + p1[0]) / 2 + nx_ * 0.4, (p0[1] + p1[1]) / 2 + ny_ * 0.4
    foto = C.rgb.copy(); dueno0 = C.dueno.copy()
    rot = math.atan2(uy, ux)
    GR = 4.6                                                                   # grosor de la pared
    fuera = C.elipse(cx, cy, A, B, rot)
    dentro = C.elipse(cx + nx_ * 0.8, cy + ny_ * 0.8, A - GR, B - GR + 0.6, rot)
    du = (C.xx - cx) * ux + (C.yy - cy) * uy
    dv = (C.xx - cx) * nx_ + (C.yy - cy) * ny_
    # el hueco: hondo y oscuro; en el de hielo la luz se cuela a través de la pared y lo enciende de azul
    t = np.clip((du / (A - GR) + 1) / 2, 0, 1)
    if hielo:
        hueco = np.array(rgb("#0c1830"), float) * (1 - t[..., None]) + np.array(rgb("#2a5a96"), float) * t[..., None]
    else:
        hueco = np.array(rgb("#0c0e16"), float) * (1 - t[..., None]) + np.array(rgb("#2a2e3e"), float) * t[..., None]
    C.pieza(dentro, hueco.astype(np.uint8))
    # el cuerpo sale de dentro: llena la parte de abajo del hueco, con el lomo redondo y en sombra arriba
    lomo = -0.42 * (A - GR) + 0.4 * (A - GR) * (dv / (B - GR + 0.6)) ** 2
    cue = dentro & (du > lomo)
    Ic = C.I_esfera(cx + ux * 3 + nx_ * 3, cy + uy * 3 + ny_ * 3, A - GR + 3, B + 1, spec=0.35) * 0.95
    Ic = Ic * (0.62 + 0.38 * np.clip((du - lomo) / 4, 0, 1))                  # la concha le hace sombra arriba
    C.pieza(cue, C.color(np.clip(Ic, 0, 1), ramp_piel, dither=0.15), perfil=ramp_piel[8])
    C.tinte(cue & (du - lomo < 1.2) & (dv < 0), ramp_piel[2], 0.35)            # el canto del lomo
    # el labio: anillo grueso; cara de dentro (mira al hueco) y canto redondo (mira afuera y a ti)
    aro = fuera & ~dentro
    rad_x = (du / A ** 2 * ux + dv / B ** 2 * nx_); rad_y = (du / A ** 2 * uy + dv / B ** 2 * ny_)
    nr = np.hypot(rad_x, rad_y) + 1e-9; rad_x, rad_y = rad_x / nr, rad_y / nr
    dfo = ndimage.distance_transform_edt(fuera)                                # distancia al borde de fuera
    dfi = ndimage.distance_transform_edt(~dentro)                              # distancia al hueco
    s = np.clip(dfi / np.maximum(dfi + dfo, 1e-3), 0, 1)                       # 0 junto al hueco, 1 en el borde de fuera
    cara = s < 0.42
    w = np.clip((s - 0.42) / 0.58, 0, 1) * 2 - 1                               # -1 arriba del canto, 1 en el borde de fuera
    Nx = np.where(cara, -rad_x * 0.85, rad_x * w * 0.95)
    Ny = np.where(cara, -rad_y * 0.85, rad_y * w * 0.95)
    Nz = np.where(cara, 0.35, np.sqrt(np.clip(1 - w * w * 0.9, 0.05, 1)))
    I = C._I(Nx, Ny, Nz, spec=0.6 if hielo else 1.0, brillo=12 if hielo else 20)
    I = np.where(cara, I * 0.7, I)
    m = aro & (C.yy < SUELO - 2)
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.15), perfil=ramp[10])
    C.oscurece(m & cara & (s < 0.15), 0.8)                                     # donde la pared se mete en el hueco
    # la boca no es un tubo pegado: por detrás, el canto del labio se funde con la última vuelta, que se
    # ensancha hasta él (la concha recupera esos píxeles, sin perfil ni sombra entre los dos)
    atras = m & ~cara & (dueno0 == C.i_concha) & (dv < 0)
    al = (np.clip((-dv - 0.2) / (B * 0.75), 0, 1) ** 0.8 * 0.95)[atras][:, None]
    C.rgb[atras] = (C.rgb[atras] * (1 - al) + foto[atras] * al).astype(np.uint8)
    resto = (C.dueno == C.i_concha) | atras
    C.pieza(resto, C.rgb.copy(), perfil=None)
    C.labio = (m & ~atras, cara, s, rad_x, rad_y)
    return m


# ---------------------------------------------------------------------------------------- detalles de hielo
def nieve_encima(C, rnd, a0, a1):
    """Costra de nieve en lo alto de la concha: grumos redondos que asoman por encima del borde, gruesa en lo
    alto y fina a los lados, con el borde de abajo ondulado y algún goterón, y su sombra azul debajo."""
    T, u, a, rx, ry, r = espiral(C)
    t = np.clip((a - a0) / (a1 - a0), 0, 1)
    dentro_rango = (a > a0) & (a < a1)
    grosor = 1.5 + 5.0 * np.sin(np.pi * t) ** 0.7 + 1.1 * np.sin(a * 41) * np.sin(np.pi * t) + 0.7 * np.sin(a * 97)
    for (ak, L, w) in [(0.52, 3.2, 0.012), (0.66, 2.6, 0.01), (0.76, 3.6, 0.013)]:
        grosor = grosor + L * np.exp(-((a - ak) / w) ** 2)
    ro = borde_fuera(a)
    m = dentro_rango & (r > ro - grosor) & (r < ro + 0.6) & (T < 0.05)
    for k in range(15):                                                          # grumos que asoman por arriba
        ak = a0 + 0.02 + (a1 - a0 - 0.04) * (k + rnd.uniform(-0.3, 0.3)) / 14
        tk = (ak - a0) / (a1 - a0)
        x, y = punto(ak, borde_fuera(ak) + 0.4 + 1.2 * math.sin(math.pi * tk))
        rr = rnd.uniform(1.6, 2.8) * (0.6 + 0.5 * math.sin(math.pi * tk))
        m |= C.elipse(x, y, rr * 1.2, rr)
    m = ndimage.binary_closing(m, iterations=1)
    # sombra azulada que la nieve echa sobre las vueltas
    s1 = ndimage.shift(m.astype(float), (1.6, 1.0), order=0) > 0
    s2 = ndimage.shift(m.astype(float), (3.2, 2.0), order=0) > 0
    C.tinte(s1 & ~m, HIELO[6], 0.45); C.tinte(s2 & ~s1 & ~m, HIELO[5], 0.25)
    I = C._I(rx * 0.55 - 0.1, ry * 0.55 - 0.45, np.ones_like(rx), spec=0.3) * 0.55 + C.I_borde(m, R=2.6, spec=0.2) * 0.5
    C.pieza(m, C.color(np.clip(I, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[7])
    # cristalitos que brillan en lo alto
    for k in (2, 5, 8, 11, 13):
        ak = a0 + (a1 - a0) * k / 14
        x, y = punto(ak, borde_fuera(ak) - 0.6)
        if m[int(y), int(x)]: C.px([(x, y)], "#ffffff"); C.px([(x + 1, y + 1)], NIEVE[3])
    return m


def carambano(C, x, y, largo, ancho, curva_x=0.0):
    pts = curva([(x - ancho, y - 1), (x - ancho * 0.6, y + largo * 0.4), (x + curva_x - 0.5, y + largo), (x + curva_x + 0.5, y + largo),
                 (x + ancho * 0.7, y + largo * 0.35), (x + ancho, y - 1)], 5)
    m = C.poly(pts)
    I = C.I_cil_v(x - 0.3, ancho + 0.2, spec=0.9, brillo=10) * 0.8 + 0.25
    I = I * (1 - 0.3 * np.clip((C.yy - y) / largo, 0, 1))
    C.pieza(m, C.color(np.clip(I, 0, 1), HIELO, dither=0.1), perfil=HIELO[8])
    C.px([(x - ancho * 0.4, y + 1)], "#ffffff")
    return m


def detalles_hielo(C, m, T, u, a, r, rnd):
    _, _, _, rx, ry, _ = espiral(C)
    # burbujas atrapadas en el hielo: esferitas claras con brillo, en grupitos
    for (aa, uu, rr) in [(0.16, 0.42, 2.2), (0.2, 0.62, 1.5), (0.36, 0.45, 1.9), (0.39, 0.66, 1.3), (0.3, 0.3, 1.2)]:
        ro = borde_fuera(aa); x, y = punto(aa, ro / G + (ro - ro / G) * uu)
        b = C.elipse(x, y, rr * 1.15, rr) & m
        if not b.any(): continue
        C.pieza(b, C.color(C.I_esfera(x - rr * 0.3, y - rr * 0.3, rr * 1.4, rr * 1.3, spec=0.6) * 0.75 + 0.2, HIELO, dither=0), perfil=HIELO[7])
        C.px([(x - rr * 0.4, y - rr * 0.4)], "#ffffff")
    # luz que atraviesa el hielo: la cara en sombra se enciende por dentro en cian
    trans = m & (u > 0.25) & (u < 0.8) & (rx * 0.7 + ry * 0.7 > 0.35)
    C.tinte(trans, "#8adcff", 0.22)
    # reflejos de cristal: una lámina de luz curvada sobre el lomo de cada vuelta, arriba a la izquierda
    for (v, a0, a1, uu, w) in [(0, 0.8, 0.97, 0.62, 1.3), (1, 0.72, 0.92, 0.62, 0.9)]:
        pts = []
        for t in np.linspace(0, 1, 7):
            aa = a0 + (a1 - a0) * t; ro = borde_fuera(aa) / G ** v
            pts.append(punto(aa, ro / G + (ro - ro / G) * uu))
        ref = np.zeros((C.h, C.w), bool)
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            ref |= C.capsula(p, q, w * math.sin((k + 0.5) / 6 * math.pi) + 0.3)
        C.tinte(ref & m, "#ffffff", 0.7)


def costra_escarcha(C, zona, semilla, umbral=0.5, sigma=1.1, destellos=()):
    """Escarcha: costra de grumos blancos con forma (no puntos sueltos). Cada grumo es un bulto con su
    canto de arriba a la izquierda casi blanco, el de abajo a la derecha azulado y una sombra fina debajo;
    algunos destellos en cruz donde la luz pega de lleno."""
    rs = np.random.RandomState(semilla)
    n = ndimage.gaussian_filter(rs.rand(C.h, C.w), sigma)
    n = (n - n.mean()) / (n.std() + 1e-9)
    g = zona & (n > umbral)
    g = ndimage.binary_opening(g, structure=np.ones((2, 2))) | (g & ndimage.binary_erosion(zona, iterations=1) & (n > umbral + 0.6))
    if not g.any(): return g
    sh = lambda k, dy, dx: ndimage.shift(k.astype(float), (dy, dx), order=0) > 0
    C.oscurece(sh(g, 1, 1) & ~g & (C.dueno >= 0), 0.84)
    C.tinte(g, NIEVE[1], 0.8)
    C.tinte(g & ~sh(g, 1, 1), NIEVE[3], 0.6)                                       # canto de abajo, azulado
    C.tinte(g & ~sh(g, -1, -1), "#ffffff", 0.85)                                  # canto de arriba, al sol
    for (x, y) in destellos:
        if g[int(y), int(x)]:
            C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], NIEVE[1])
    return g


def escarcha_labio(C, rnd):
    """El canto del labio, escarchado: costra de escarcha donde le da la luz, más gruesa en lo alto."""
    m, cara, s, rx_, ry_ = C.labio
    luz = m & ~cara & ((rx_ * -0.6 + ry_ * -0.8) > 0.05)
    C.tinte(luz & (s > 0.6), NIEVE[1], 0.3)                                       # el canto al sol, blanqueado
    # grumos de escarcha montados en el canto, a trechos desiguales, cada uno con su luz y su sombra
    dfo = ndimage.distance_transform_edt(m | cara)
    borde = luz & (dfo < 1.6) & ((rx_ * -0.6 + ry_ * -0.8) > 0.2)
    ys, xs = np.where(borde)
    if not len(xs): return
    orden = np.argsort(np.arctan2(ys - ys.mean(), xs - xs.mean()))
    xs, ys = xs[orden], ys[orden]
    g = np.zeros((C.h, C.w), bool); centros = []
    k = 1
    while k < len(xs) - 1:
        x, y = xs[k] + 0.5, ys[k] + 0.5; r = rnd.uniform(1.5, 2.3)
        g |= C.elipse(x, y, r * 1.25, r); centros.append((x, y, r))
        k += int(rnd.uniform(3, 6))
    g = ndimage.binary_closing(g, iterations=1) & ~(C.dueno < 0) | (g & (C.dueno < 0) & (C.yy < SUELO - 4))
    I = C.I_borde(g, R=1.8, spec=0.3) * 0.6 + 0.4
    C.pieza(g, C.color(np.clip(I, 0, 1), NIEVE, dither=0.2), perfil=NIEVE[4])
    for (x, y, r) in centros[1::2]:
        C.px([(x - r * 0.4, y - r * 0.4)], "#ffffff")


# ------------------------------------------------------------------------------------- detalles de hojalata
def remache(C, m, x, y, rr, oxido_=0.0):
    """Remache: cabeza esférica pequeña de metal, con brillo arriba a la izquierda, su lado de abajo a la
    derecha en sombra y la sombra de contacto sobre la chapa."""
    if not m[int(y), int(x)]: return None
    C.oscurece(C.elipse(x + 0.8, y + 0.9, rr * 1.1, rr) & m, 0.55)
    if oxido_ > 0:                                                              # corona de óxido que asoma por debajo
        C.tinte(C.elipse(x + 0.5, y + 0.8, rr + 1.0, rr + 0.8) & ~C.elipse(x, y, rr, rr) & m, OXIDO[2], oxido_)
    rm = C.elipse(x, y, rr, rr * 0.95)
    I = C.I_esfera(x, y, rr * 1.15, rr * 1.1, spec=0.7, brillo=10) * 0.8 + 0.08
    C.pieza(rm, C.color(np.clip(I, 0, 1), LATA, dither=0), perfil=LATA[8])
    C.px([(x - rr * 0.45, y - rr * 0.45)], "#ffffff")
    return rm


def churrete_oxido(C, m, x, y, L, w, rnd):
    """Óxido que escurre hacia abajo: lengua que nace ancha y oscura y se afina y se aclara al bajar."""
    pts = [(x, y)]
    for k in range(5): pts.append((pts[-1][0] + rnd.uniform(-0.35, 0.45), pts[-1][1] + L / 5))
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        r0 = w * (1 - k / 5) + 0.4; r1 = w * (1 - (k + 1) / 5) + 0.4
        c = C.capsula(p, q, r0, r1) & m
        C.tinte(c, OXIDO[min(3, 1 + k // 2)] if k < 2 else OXIDO[1], 0.7 - 0.08 * k)
    C.tinte(C.capsula(pts[0], pts[1], w * 0.5 + 0.2) & m, OXIDO[3], 0.5)       # donde nace, más hondo


def abolladura(C, m, x, y, rx_, ry_, rot, prof=2.6):
    """Abolladura: hueco cóncavo y suave. La pared de arriba a la izquierda queda en sombra, la de abajo a la
    derecha se enciende y lleva el brillo en su borde inferior; sin borde duro, para que no parezca un agujero."""
    dx, dy = C.xx - x, C.yy - y
    c, s = math.cos(rot), math.sin(rot)
    uu, vv = (dx * c + dy * s) / rx_, (-dx * s + dy * c) / ry_
    h = -prof * np.exp(-(uu * uu + vv * vv) * 1.6)
    F = relieve(C, h, 1.0)
    zona = m & (uu * uu + vv * vv < 2.2)
    f = np.clip(F, 0.5, 1.3)[zona][:, None]
    C.rgb[zona] = np.clip(C.rgb[zona] * f, 0, 255).astype(np.uint8)
    C.tinte(zona & (F > 1.12), LATA[0], 0.5)                                         # la pared de abajo, encendida
    bx, by = x + rx_ * 0.45 * c - ry_ * 0.45 * s * -1, y + ry_ * 0.5
    br = C.elipse(bx, by, rx_ * 0.45, 0.7, rot) & m                                # brillo en el borde de abajo
    C.tinte(br, LATA[0], 0.75)
    C.px([(bx, by)], "#ffffff")


def detalles_lata(C, m, T, u, a, r, rnd):
    """Chapas de hojalata: cada vuelta está hecha de chapas que montan unas sobre otras. Cada chapa tiene su
    tono; donde una monta sobre la siguiente se ve su canto (que coge la luz o queda en sombra según mire) y
    su sombra sobre la de debajo, y una fila de remaches pequeños. Una de las juntas va soldada con un cordón
    de estaño, con el metal requemado a los lados. Abolladuras suaves y óxido que nace de juntas y remaches
    y escurre hacia abajo."""
    _, _, _, rx, ry, _ = espiral(C)
    vuelta = np.floor(-T).astype(int)
    L2 = np.array([-0.55, -0.65]); L2 = L2 / np.linalg.norm(L2)
    # juntas: (vuelta, a0, soldada)
    juntas = [(0, 0.13, False), (0, 0.34, False), (0, 0.5, True), (0, 0.66, False), (0, 0.85, False),
              (1, 0.22, False), (1, 0.55, False), (1, 0.86, False)]
    # 1) el tono de cada chapa: unas más claras, otras más mates o algo más frías
    tonos_ = [(1.0, 1.0), (0.86, 1.03), (1.08, 0.98), (0.92, 1.0), (1.04, 1.04), (0.88, 0.98)]
    for k in (0, 1):
        a0s = sorted(j[1] for j in juntas if j[0] == k)
        idx = np.searchsorted(np.array(a0s), a)
        for i in range(len(a0s) + 1):
            f, b = tonos_[(i + 2 * k) % len(tonos_)]
            sel = m & (vuelta == k) & (idx == i)
            c = C.rgb[sel].astype(float) * f; c[:, 2] *= b
            C.rgb[sel] = np.clip(c, 0, 255).astype(np.uint8)
    remaches = []
    for n, (k, a0, soldada) in enumerate(juntas):
        a0w = a0 + 0.012 * np.sin(u * 3.0 + n)                                     # la junta no es una raya perfecta
        da = (a - a0w + 0.5) % 1.0 - 0.5
        ds = da * 2 * math.pi * r                                                  # distancia a lo largo de la vuelta, en px
        dentro = m & (vuelta == k) & (u > 0.03) & (u < 0.97)
        phi = PHI0 - a0 * 2 * math.pi
        lado = np.array([math.sin(phi), -math.cos(phi)])                           # hacia donde crece a
        mira = float(lado @ L2)
        if soldada:
            # metal requemado a los dos lados del cordón: paja y luego azul
            C.tinte(dentro & (np.abs(ds) < 5.2) & (np.abs(ds) >= 3.2), "#6a78b8", 0.25)
            C.tinte(dentro & (np.abs(ds) < 3.4) & (np.abs(ds) >= 1.0), "#c8a060", 0.32)
            # el cordón: gotas de estaño que se montan unas sobre otras, cada una con su luz (ondas de soldadura)
            ro = borde_fuera(a0) / G ** k; ri = ro / G
            cord = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8); cord_prev = cord.copy()
            ts = np.linspace(0.92, 0.08, int((ro - ri) / 2.3))                       # se suelda de fuera hacia dentro
            own = np.full((C.h, C.w), -1); luces = []
            for q, t in enumerate(ts):
                rr_ = ri + (ro - ri) * t
                x, y = punto(a0 + 0.012 * math.sin(t * 3.0 + n), rr_)
                rb = 2.1 + 0.3 * math.sin(t * 23)
                e = C.elipse(x, y, rb, rb * 0.9)
                Ie = C.I_esfera(x, y, rb * 1.1, rb * 1.1, spec=0.6, brillo=8) * 0.8 + 0.2
                col[e] = C.color(np.clip(Ie, 0, 1), SOLD, dither=0)[e]; cord |= e; own[e] = q
                luces.append((x - rb * 0.45, y - rb * 0.5))
            # las ondas: donde una gota monta sobre la anterior queda un arco más oscuro
            sx, sy = punto(a0, ri); ex, ey = punto(a0, ro); L = math.hypot(ex - sx, ey - sy)
            dy_, dx_ = (sy - ey) / L, (sx - ex) / L                                    # hacia dentro
            vec = ndimage.shift(own.astype(float), (-round(dy_), -round(dx_)), order=0, cval=-1)
            arco = cord & (vec >= 0) & (vec != own)
            col[arco] = (col[arco] * 0.7).astype(np.uint8)
            for (hx, hy) in luces:
                hx, hy = int(round(hx)), int(round(hy))
                if cord[hy, hx]: col[hy, hx] = rgb(SOLD[0])
            cord &= m
            C.pieza(cord, col, perfil=SOLD[6])
            continue
        # el canto de la chapa de encima y su sombra sobre la de debajo
        canto = dentro & (ds > -1.1) & (ds <= 0.1)
        bisel = dentro & (ds > -2.4) & (ds <= -1.1)
        sombra = dentro & (ds > 0.1) & (ds < 3.6)
        if mira > -0.1:
            C.tinte(canto, LATA[0], 0.75)
        else:
            C.oscurece(canto, 0.62)
        C.tinte(bisel, LATA[1], 0.3)
        fs = 0.45 + 0.55 * np.clip((ds - 0.1) / 3.5, 0, 1) ** 0.8
        if mira > 0.3: fs = 0.72 + 0.28 * np.clip((ds - 0.1) / 3.5, 0, 1)
        C.rgb[sombra] = (C.rgb[sombra] * fs[sombra][:, None]).astype(np.uint8)
        # fila de remaches sobre la chapa de encima, cerca del canto
        ro = borde_fuera(a0) / G ** k; ri = ro / G
        nr = max(2, int((ro - ri) / 5.2))
        for j in range(nr):
            t = (j + 0.5) / nr + rnd.uniform(-0.04, 0.04)
            rr_ = ri + (ro - ri) * (0.08 + 0.84 * t)
            off = 3.4 / (2 * math.pi * rr_)
            x, y = punto(a0 - off + 0.012 * math.sin(t * 3.0 + n), rr_)
            remaches.append((x, y, (1.75 if k == 0 else 1.3) * rnd.uniform(0.92, 1.08), n, j))
        # óxido que se mete en la junta y nace en su punto más bajo
        if n in (1, 3, 6):
            baja = sombra & (C.yy > np.percentile(C.yy[sombra], 55))
            C.tinte(baja & (ds < 1.8), OXIDO[2], 0.45)
    # abolladuras
    abolladura(C, m, 100, 59, 4.6, 3.2, -0.5, prof=3.4)
    abolladura(C, m, 82, 25, 3.6, 2.4, 0.15, prof=2.0)
    # remaches: algunos con su corona de óxido y un churrete que baja
    ocupado = np.zeros((C.h, C.w), bool)
    for (x, y, rr, n, j) in remaches:
        oxi = 0.55 if (n, j) in ((0, 0), (3, 1), (1, 2), (6, 0)) else 0.0
        rm = remache(C, m, x, y, rr, oxi)
        if rm is not None: ocupado |= rm
        if oxi:
            churrete_oxido(C, m & ~ocupado, x + 0.4, y + rr + 0.3, rnd.uniform(5, 9), rr * 0.55, rnd)


def labio_lata(C, rnd):
    """El labio de hojalata: chapa enrollada en un cordón gordo, con su costura y algo de óxido abajo."""
    m, cara, s, rx_, ry_ = C.labio
    C.oscurece(m & ~cara & (s > 0.5) & (s < 0.6), 0.7)                          # el borde de la chapa al enrollarse
    ox = m & (s > 0.6) & ((rx_ * 0.6 + ry_ * 0.8) > 0.55)
    rs = np.random.RandomState(3)
    nz = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.2)
    C.tinte(ox & (nz > np.percentile(nz, 55)), OXIDO[2], 0.5)


# --------------------------------------------------------------------------------------------- el caracol
def caracol(material):
    C = Comp(128, 96); rnd = random.Random(29 if material == "hielo" else 40)
    hielo = material == "hielo"
    piel = PIEL if hielo else PIEL_L
    if hielo: placa_hielo(C, rnd)
    else: rastro(C, rnd)
    mc, yb = cuerpo(C, rnd, piel)
    if hielo:
        # escarcha en el lomo y la cabeza: costra de grumos sobre lo alto de la piel, más gruesa en la coronilla,
        # en la nuca y en la cola, donde más frío coge
        arriba = mc & ~ndimage.shift(mc, (3, 0), order=0) & ~((C.xx < 14) & (C.yy > 62))
        grueso = (C.elipse(22, 57, 9, 4) | C.elipse(108, 80, 18, 4)) & mc & ~ndimage.shift(mc, (5, 0), order=0)
        costra_escarcha(C, arriba | grueso, 5, 0.0, 1.5, [(20, 56), (26, 57), (104, 79), (37, 64), (114, 81)])
    m, T, u, a, rx, ry, r = concha(C, material, rnd)
    if hielo:
        detalles_hielo(C, m, T, u, a, r, rnd)
        nieve_encima(C, rnd, 0.4, 0.86)
        for (aa, L, w, cx) in [(0.13, 7, 2.6, -0.6), (0.2, 4.5, 2.1, 0.4), (0.27, 6.5, 2.4, 0.6)]:
            x, y = punto(aa, borde_fuera(aa) - 1.5)
            carambano(C, x, y, L, w, cx)
    else:
        detalles_lata(C, m, T, u, a, r, rnd)
    boca(C, material, piel, rnd)
    if hielo:
        escarcha_labio(C, rnd)
        for x, y in [(4, 14), (44, 8), (120, 20)]:                                 # copos que caen
            C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], NIEVE[3])
    else:
        labio_lata(C, rnd)
    return C


GUIONES = {"C29": lambda: caracol("hielo"), "V_CARACOL_HOJ": lambda: caracol("lata")}
