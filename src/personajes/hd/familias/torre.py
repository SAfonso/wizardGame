# Hechicero de humo en su torre (B_TORRE). Una torre de piedra alta y estrecha, lejana (su escondite: desde
# ahí no le alcanzas), y arriba, asomado entre las almenas con los brazos cruzados, un hechicero hecho de humo
# con capucha y ojos violeta. Abajo, una ventana con luz violeta y musgo en la base.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER, INK
from hd import tonos
from hd2 import Comp, CompLuz, union_I
from villanos_hd import curva, mechon, MUSGO

PIEDRA = tonos(["#d4d0dc", "#aeaabc", "#8a8698", "#686478", "#4a465c", "#322f44", "#201e2e"], 11)
JUNTA = "#2c2a3c"
HUMO = tonos(["#faf6ff", "#e0d6f2", "#bfb0dc", "#9a88c0", "#7662a0", "#54447c", "#382c58"], 10)
VIOLETA = ["#ffffff", "#f0d8ff", "#d8a8ff", "#b070f0", "#7a3cc0", "#46207a"]
TIERRA = tonos(["#8e9a6a", "#6a7a4e", "#4c5a3a", "#34402a", "#20281a"], 7)

CX = 48                                                       # eje de la torre
Y0, Y1 = 55, 134                                              # el fuste, de las ménsulas al pie
R0, R1 = 13.5, 21                                           # radio arriba y abajo: se estrecha al subir
BRUMA = "#7083b8"                                             # el aire frío que se interpone hacia lo alto


class CompHumo(CompLuz):
    """CompLuz en la que la tinta de la silueta se puede cortar: donde el humo se aclara y se deshace, la raya
    negra se abre (parte se vuelve humo claro en tramado y parte desaparece) antes de pintar las luces."""
    def __init__(self, w, h):
        super().__init__(w, h); self.cortes = []

    def corta(self, m, color, dens):
        self.cortes.append((m, color, dens))

    def final(self, sombras=True):
        img = Comp.final(self, sombras)
        yy, xx = self.yy.astype(int), self.xx.astype(int)
        for m, col, dens in self.cortes:
            es_tinta = (img[..., 3] == 255) & np.all(img[..., :3] == np.array(INK, np.uint8), axis=2)
            z = es_tinta & m; queda = BAYER[yy % 4, xx % 4] < dens
            img[z & queda, :3] = rgb(col); img[z & ~queda, 3] = 0
        es_tinta = (img[..., 3] == 255) & np.all(img[..., :3] == np.array(INK, np.uint8), axis=2)
        libre = img[..., 3] == 0
        for x, y, col, t in self.luces:
            if 0 <= x < self.w and 0 <= y < self.h and (libre[y, x] or (t and es_tinta[y, x])):
                img[y, x, :3] = rgb(col); img[y, x, 3] = 255
        return img


def sillares(C, m, cx, radio, y_top, y_bot, alto0, alto1, largo, desfase=0.0, curvatura=1.0, f=1.0, largo1=None, contraste0=1.0):
    """Muro de sillares sobre un cilindro: las juntas verticales se juntan hacia los lados (giran con la
    torre), las hiladas se arquean un poco y se hacen más bajas hacia arriba (alto0 arriba, alto1 abajo:
    la torre se aleja), cada piedra con las esquinas gastadas, su bisel con luz arriba a la izquierda y un
    tono algo distinto. largo1: largo de las piedras abajo (arriba, largo), para que hacia lo alto se vean más
    pequeñas; contraste0: cuánto contraste queda arriba (la lejanía lo apaga). Devuelve piedra, juntas e intensidad."""
    r = radio(C.yy)
    t = np.clip((C.xx - cx) / r, -0.999, 0.999)
    u = np.arcsin(t) * 22                                     # coordenada a lo largo de la piedra
    filas = np.arange(C.h) + 0.5
    alto = alto0 + (alto1 - alto0) * np.clip((filas - y_top) / max(1, y_bot - y_top), 0, 1)
    g = np.cumsum(1 / alto); g = g - np.interp(y_top, filas, g)
    v = np.interp(C.yy + curvatura * (1 - t * t), filas, g)   # hiladas arqueadas, en unidades de hilada
    fila = np.floor(v)
    nfilas = max(1.0, float(np.interp(y_bot, filas, g)))
    tt = np.clip(fila / nfilas, 0, 1)                         # 0 arriba, 1 abajo, constante en cada hilada
    L = largo if largo1 is None else largo + (largo1 - largo) * tt
    off = np.where(fila % 2 == 0, 0, L / 2) + desfase
    col_ = np.floor((u + off) / L)
    a = ((u + off) % L) / L * 2 - 1                           # -1..1 dentro de la piedra
    b = (v % 1) * 2 - 1
    escala_x = np.sqrt(1 - t * t)                             # a los lados la piedra se ve de canto
    mx = 1 - 1.0 / np.maximum(L * escala_x / 2, 1.5)
    al = np.interp(C.yy, filas, alto)
    my = 1 - 0.8 / (al / 2)
    piedra = (np.abs(a / mx) ** 6 + np.abs(b / my) ** 6) <= 1
    piedra &= m
    junta = m & ~piedra
    dt = ndimage.distance_transform_edt(piedra)
    hgt = ndimage.gaussian_filter(np.clip(dt, 0, 1.8), 0.6)
    gy, gx = np.gradient(hgt)
    Ib = C._I(-gx * 1.3, -gy * 1.3, np.ones_like(gx), spec=0.1)
    Ic = C.I_cil_v(cx - 2, r * 1.05, spec=0.12)
    I = Ic * 0.78 + Ib * 0.3 - 0.05
    ids = (fila * 97 + col_ * 13).astype(int)
    var = np.vectorize(lambda k: random.Random(int(k) * 7 + 3).uniform(-0.06, 0.05))(ids)
    I = (I + var) * f
    k = contraste0 + (1 - contraste0) * tt
    I = np.clip(0.52 + (I - 0.52) * k, 0, 1)
    return piedra, junta, I


def poros(C, m, n, ramp, rnd, claros=None):
    ys, xs = np.where(m)
    for _ in range(n):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice(ramp))
    if claros:
        for _ in range(n // 3):
            k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], claros)


def mezcla(C, m, f, color):
    """Funde la máscara con un color, con una fuerza por píxel (f es un campo 0..1)."""
    m = m & (C.dueno >= 0); c = np.array(rgb(color), float); ff = f[m][:, None]
    C.rgb[m] = (C.rgb[m] * (1 - ff) + c * ff).astype(np.uint8)


def jiron(C, pts, c0, c1, a0=1.2, a1=3.4, tinta_hasta=0.15):
    """Jirón de humo que se desprende y sube: nace estrecho y en el tono del humo, pegado a la silueta (sobre la
    tinta, que así se abre), y al subir se ensancha, se curva, se aclara y se deshace en tramado ordenado hasta
    desaparecer; sin punta ni punto final. El lado de la luz, más claro. Va en la capa de luces, sin tinta."""
    tr = curva(pts, 14, cerrada=False); n = len(tr)
    A, B = np.array(rgb(c0), float), np.array(rgb(c1), float)
    hecho = set()
    for k in range(n):
        x, y = tr[k]; t = k / max(1, n - 1)
        x2, y2 = tr[min(n - 1, k + 1)]; x1, y1 = tr[max(0, k - 1)]
        tx, ty = x2 - x1, y2 - y1; L = math.hypot(tx, ty) + 1e-9; nx, ny = -ty / L, tx / L
        if nx + ny > 0: nx, ny = -nx, -ny                                       # n mira hacia la luz
        col = A * (1 - min(1, t / 0.45)) + B * min(1, t / 0.45)
        if t > 0.45:                                                             # se apaga hacia el violeta oscuro del aire
            u = (t - 0.45) / 0.55
            col = B * (1 - 0.5 * u) + np.array(rgb(HUMO[4]), float) * 0.5 * u
        w = a0 + (a1 - a0) * t ** 0.8
        dens = 1.0 if t < 0.62 else max(0.0, 1 - (t - 0.62) / 0.45)            # cuánto humo queda
        for o in np.arange(-w / 2, w / 2 + 0.01, 0.5):
            xi, yi = int(round(x + nx * o)), int(round(y + ny * o))
            if (xi, yi) in hecho: continue
            hecho.add((xi, yi))
            lado = o / max(w / 2, 0.5)                                           # +1 del lado de la luz
            borde = abs(lado)
            if BAYER[yi % 4, xi % 4] >= dens * (1 - 0.5 * borde ** 2 * min(1, t / 0.4)): continue  # se deshace, antes por los bordes
            c = col * (1 + 0.1 * lado) if lado > 0.3 else (col * 0.84 if lado < -0.3 else col)
            C.luz([(xi, yi)], "#%02x%02x%02x" % tuple(int(np.clip(z, 0, 255)) for z in c), tinta=t < tinta_hasta)


def mata(C, x, y, r, rnd, solo=None):
    """Mata de musgo: varios cojines pequeños que se solapan (contorno irregular), cada uno con su luz arriba a
    la izquierda, hojitas claras asomando por ese lado y la panza en sombra; echa sombra en la piedra."""
    partes = [(x, y, r, r * 0.75)]
    for k in range(6):
        a = k / 6 * 2 * math.pi + rnd.uniform(-0.4, 0.4); d = r * rnd.uniform(0.55, 0.85)
        partes.append((x + math.cos(a) * d, y + math.sin(a) * d * 0.7, r * rnd.uniform(0.38, 0.55), r * rnd.uniform(0.34, 0.5)))
    m, I = union_I(C, partes, spec=0.1, mezcla=0.5)
    if solo is not None: m &= solo
    C.pieza(m, C.color(np.clip(I * 0.78, 0, 1), MUSGO, dither=0.4), perfil=None)
    sombra_ = m & ~ndimage.shift(m, (-1, -1), order=0, cval=False)                    # el borde de abajo a la derecha, hondo
    C.rgb[sombra_] = rgb(MUSGO[6])
    borde = m & ~ndimage.shift(m, (1, 1), order=0, cval=False)                     # el lado de la luz
    ys, xs = np.where(borde)
    for k in range(len(xs)):
        if (xs[k] + 2 * ys[k]) % 3 == 0:
            C.px([(xs[k], ys[k])], MUSGO[0])
            if m[ys[k] + 1, xs[k] + 1]: C.px([(xs[k] + 1, ys[k] + 1)], MUSGO[2])
    for k in range(5):                                                                   # hojitas que asoman arriba
        hx = x - r * 0.9 + k * r * 0.45 + rnd.uniform(-0.4, 0.4); hy = y - r * 0.75 + abs(k - 1.5) * 0.5
        if m[int(hy + 1), int(hx)] and not m[int(hy), int(hx)]:
            C.px([(hx, hy)], MUSGO[1] if k % 2 else MUSGO[0])
    abajo = m & ~ndimage.shift(m, (-1, 0), order=0, cval=False)
    C.rgb[abajo] = (C.rgb[abajo] * 0.7).astype(np.uint8)
    return m


def torre():
    C = CompHumo(96, 144); rnd = random.Random(112)
    radio = lambda y: R0 + (R1 - R0) * np.clip((y - Y0) / (Y1 - Y0), 0, 1)
    brillos = np.zeros((C.h, C.w), bool)                     # lo que da luz propia no se empaña
    # ================= el fuste: sillares pequeños sobre un cilindro que se estrecha hacia arriba
    fuste = (np.abs(C.xx - CX) <= radio(C.yy)) & (C.yy >= Y0 - 2) & (C.yy <= Y1 + 4)
    # hiladas cada vez más bajas y piedras más cortas hacia arriba, con menos contraste: la torre se aleja
    piedra, junta, I = sillares(C, fuste, CX, radio, Y0, Y1, 2.9, 6.2, 5.6, largo1=9.6, contraste0=0.5)
    col = C.color(I, PIEDRA, dither=0.3)
    C.pieza(fuste, col, perfil=PIEDRA[10])
    lej = np.clip((Y1 - C.yy) / (Y1 - Y0), 0, 1)                                         # 0 al pie, 1 arriba
    fj = (0.55 + 0.27 * lej)[junta]
    C.rgb[junta] = (C.rgb[junta] * fj[:, None]).astype(np.uint8)
    jj = junta & ndimage.shift(piedra, (-1, 0), order=0)
    C.rgb[jj] = (C.rgb[jj] * 0.88).astype(np.uint8)
    poros(C, piedra & (C.yy > 90), 45, [PIEDRA[7], PIEDRA[6]], rnd)
    for x, y in [(37, 76), (57, 98), (41, 114), (54, 68), (35, 124)]:                  # desconchones en las aristas
        b_ = C.elipse(x, y, 1.6, 1.0) & piedra
        C.rgb[b_] = rgb(PIEDRA[7]); C.rgb[b_ & ~ndimage.shift(b_, (1, 1), order=0)] = rgb(PIEDRA[3])
    for pts in [[(56, 60), (57, 64), (55, 67), (56, 71)], [(39, 100), (37.5, 104), (38.5, 108)]]:   # grietas
        C.trazo(pts, PIEDRA[9], solo=fuste); C.trazo([(x + 1, y) for x, y in pts], PIEDRA[4], solo=fuste)
    for x in (37, 44, 52, 58):                                                          # escurridos de humedad
        for k in range(rnd.randint(4, 8)):
            if fuste[58 + k, x] and (k % 3): C.oscurece(C.elipse(x, 58 + k, 0.6, 0.6), 0.86)
    # ================= la ventana: arco de dovelas, alféizar y la luz violeta que lo baña todo cerca
    wx, wy0, wy1 = 48, 84, 97
    hueco_v = C.poly(curva([(45, wy1), (45, wy0 + 3.5), (46.2, wy0 + 1), (48, wy0), (49.8, wy0 + 1), (51, wy0 + 3.5), (51, wy1)], 6))
    marco = C.poly(curva([(42.4, wy1 + 0.6), (42.4, wy0 + 3), (44.4, wy0 - 1.8), (48, wy0 - 3.2), (51.6, wy0 - 1.8), (53.6, wy0 + 3), (53.6, wy1 + 0.6)], 6)) & ~hueco_v
    Im = np.clip(C.I_borde(marco, spec=0.2) * 0.6 + C.I_cil_v(CX - 2, 18, spec=0.1) * 0.5, 0, 1)
    C.pieza(marco, C.color(Im, PIEDRA, dither=0.2), perfil=PIEDRA[9])
    for a_ in (-55, 0, 55):                                                             # juntas radiales de las dovelas
        r_ = math.radians(a_ - 90)
        C.trazo([(48 + math.cos(r_) * 3.4, wy0 + 3.5 + math.sin(r_) * 3.4), (48 + math.cos(r_) * 6.4, wy0 + 3.5 + math.sin(r_) * 6.4)], PIEDRA[8], solo=marco)
    C.trazo([(43, wy0 + 2.5), (45, wy0 - 1), (47.5, wy0 - 2.4)], PIEDRA[1], solo=marco)
    for y in (wy0 + 8,): C.trazo([(42.6, y), (44.6, y)], PIEDRA[8], solo=marco); C.trazo([(51.6, y), (53.4, y)], PIEDRA[8], solo=marco)
    # el hueco: el intradós (el grosor del muro por dentro del arco y la jamba) cogiendo la luz violeta
    dv = np.sqrt(((C.xx - 48.5) / 3.6) ** 2 + ((C.yy - 93) / 7) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#7a44c0", "#4a2a7c", "#2a1846", "#160e26"]): col[dv >= k * 0.33] = rgb(c)
    C.pieza(hueco_v, col)
    intra = hueco_v & ~ndimage.shift(hueco_v, (1.6, -1.6), order=0, cval=False)     # arriba y a la derecha: la rosca vista por dentro
    C.rgb[intra] = rgb("#8a64b4"); C.rgb[intra & (C.yy > wy0 + 6)] = rgb("#6c4c98")
    C.rgb[hueco_v & (C.xx < 46) & (C.yy > wy0 + 2)] = rgb("#1a1030")                # jamba izquierda, de espaldas a la luz
    C.pieza(C.elipse(48.6, 92, 1.3, 1.3), C.color(C.I_esfera(48.2, 91.6, 1.3, 1.3, spec=0.8), VIOLETA[:5], dither=0))
    C.px([(48, 89), (49, 88), (49, 95)], VIOLETA[3])
    brillos |= hueco_v
    # el alféizar: una losa gastada, con las esquinas comidas, algo de vuelo y su sombra en el muro; la luz
    # violeta solo en su canto (se pone después de la bruma)
    alf = C.poly(curva([(41.8, wy1 + 0.8), (43.4, wy1 - 0.2), (46, wy1 + 0.2), (49.6, wy1 - 0.3), (53, wy1 + 0.1), (54.6, wy1 + 0.6),
                        (55.2, wy1 + 2.2), (53.6, wy1 + 3.6), (50.4, wy1 + 3.2), (47.6, wy1 + 3.8), (44.2, wy1 + 3.3), (41.4, wy1 + 2.8)], 5))
    alf &= ~C.elipse(51.6, wy1 - 0.4, 1.3, 0.9)                                         # una mella en el canto de arriba
    C.pieza(alf, C.color(np.clip(C.I_cil_h(wy1 + 1.0, 2.2, spec=0.25) * 0.95, 0, 1), PIEDRA, dither=0.25), perfil=None)
    for x, y in [(43, wy1 + 2), (52.4, wy1 + 2.4), (46.6, wy1 + 2.6)]:                   # mellas y poros, con su cara clara
        bm = C.elipse(x, y, 0.9, 0.7) & alf
        C.rgb[bm] = rgb(PIEDRA[8]); C.px([(x - 0.6, y - 0.6)], PIEDRA[3])
    bajo = fuste & ~alf & ndimage.shift(alf, (2, 1), order=0, cval=False)
    C.rgb[bajo] = (C.rgb[bajo] * 0.62).astype(np.uint8)
    # ================= el pie: zócalo de piedras grandes, tierra con hierba y musgo que trepa por las juntas
    base = C.poly(curva([(20, 143), (22, 135), (27, 131), (48, 130), (69, 131), (74, 135), (76, 143)], 6))
    p2, j2, I2 = sillares(C, base, CX, lambda y: 28 + 0 * y, 127, 144, 6, 6, 13, desfase=4, curvatura=2)
    col = C.color(np.clip(I2 * 0.92, 0, 1), PIEDRA, dither=0.35); col[j2] = rgb(JUNTA)
    C.pieza(base, col, perfil=PIEDRA[10])
    poros(C, p2, 40, [PIEDRA[7], PIEDRA[8]], rnd)
    tierra = C.poly(curva([(4, 144), (10, 139), (22, 137), (36, 140), (60, 140), (74, 137), (86, 139), (92, 144)], 6)) & (C.yy < 144)
    C.pieza(tierra, C.color(C.I_borde(tierra, spec=0.05) * 0.85, TIERRA, dither=0.4), perfil=TIERRA[6])
    for k in range(34):
        x = 6 + k * 2.5 + rnd.uniform(-1, 1); y = 140 - 2.2 * math.sin(math.pi * (x - 4) / 88) + rnd.uniform(-0.5, 0.5)
        mechon(C, x, y + 1, -math.pi / 2 + rnd.uniform(-0.5, 0.5), rnd.uniform(2.5, 5), 1.2, MUSGO, MUSGO[6])
    zona = (junta | j2) & (C.yy > 114)
    ys, xs = np.where(zona)
    for _ in range(60):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if rnd.random() < (y - 114) / 28:
            C.px([(x, y)], rnd.choice([MUSGO[2], MUSGO[3], MUSGO[4]]))
            if rnd.random() < 0.5: C.px([(x, y - 1)], MUSGO[1])
    for x, y in [(29.5, 128), (65.5, 121)]:
        for k in range(3): mechon(C, x + k * 1.2 - 1.2, y, math.pi / 2 + rnd.uniform(-0.25, 0.25), rnd.uniform(2, 3.2), 0.9, MUSGO, MUSGO[6])
    mata(C, 32.6, 116.6, 3.6, random.Random(7), solo=fuste | ndimage.binary_dilation(fuste, iterations=1))
    # ================= la cornisa: sombra del parapeto sobre el fuste y ménsulas con volumen
    sombra_fuste = fuste & (C.yy < Y0 + 9)
    mezcla(C, sombra_fuste, np.clip(1 - (C.yy - Y0) / 9, 0, 1) * 0.6, "#1c1a2a")
    fondo = C.poly(curva([(30, 49), (66, 49), (65.4, 56), (48, 57.6), (30.6, 56)], 6))   # el hueco hondo entre ménsulas
    C.pieza(fondo, C.color(np.clip(C.I_cil_v(CX - 3, 18) * 0.12, 0, 1), PIEDRA, dither=0.3), perfil=PIEDRA[10])
    for k in range(-2, 3):                                                             # ménsulas, giradas con la torre
        th = k * 0.6; mx_ = CX + math.sin(th) * 16.5; w = 2.9 * math.cos(th) + 0.5
        # perfil de cuarto de bocel: ancha arriba, se recoge en curva hacia el muro
        men = C.poly(curva([(mx_ - w, 49), (mx_ + w, 49), (mx_ + w, 53.4), (mx_ + w * 0.7, 56.6), (mx_, 58.8), (mx_ - w * 0.7, 56.6), (mx_ - w, 53.4)], 4))
        cara = 1.0 - 0.3 * abs(math.sin(th))
        lado = np.clip((C.xx - (mx_ - w)) / (2 * w), 0, 1)                             # de la cara iluminada a la de sombra
        Im = (1.0 - 0.6 * lado) * cara * (1 - 0.5 * np.clip((C.yy - 54) / 4.5, 0, 1))   # y se apaga hacia abajo
        C.pieza(men, C.color(np.clip(Im, 0, 1), PIEDRA, dither=0.3), perfil=PIEDRA[9])
        C.trazo([(mx_ - w + 0.6, 51.4), (mx_ - w + 0.6, 54)], PIEDRA[1], solo=men)      # arista viva al sol
        sm = C.poly(curva([(mx_ - w * 0.2, 58.8), (mx_ + w * 0.9, 57), (mx_ + w * 1.5, 61), (mx_ + w * 0.2, 62)], 3)) & fuste
        C.rgb[sm & (C.dueno != len(C.piezas) - 1)] = (C.rgb[sm & (C.dueno != len(C.piezas) - 1)] * 0.62).astype(np.uint8)   # su sombra en el muro
    # ================= el hechicero, detrás del parapeto (se pinta antes que la piedra que lo tapa)
    n0 = len(C.piezas)
    manto = C.poly(curva([(34, 47), (34.6, 37.6), (40, 33.6), (48, 32.6), (56, 33.6), (61.4, 37.6), (62, 47)], 5))
    C.pieza(manto, C.color(np.clip(C.I_esfera(46, 34, 15, 9) * 0.34, 0, 1), HUMO, dither=0.2), perfil=HUMO[9])
    n1 = len(C.piezas)
    # ================= el parapeto: antepecho corrido y dos merlones de sillares gastados
    RP = 19.5
    par = C.poly(curva([(28.8, 43.6), (67.2, 43.6), (67.6, 48), (66, 50.4), (48, 51.4), (30, 50.4), (28.4, 48)], 4))
    merlones = []
    for x0, x1, s_ in [(28.4, 35.8, -1), (60.2, 67.6, 1)]:
        mm = C.poly(curva([(x0, 45), (x0 + 0.2, 32.6), (x0 + 1.4, 31), ((x0 + x1) / 2 - 0.5, 30.4), (x1 - 1.8, 30.8), (x1 - 0.5, 31.8), (x1, 33.4), (x1, 45)], 4))
        mm &= ~C.elipse(x1 - 0.2 if s_ < 0 else x0 + 0.2, 31.4, 1.5, 1.2)            # una esquina mordida
        mm &= ~C.elipse((x0 + x1) / 2 + s_ * 1.6, 30.2, 1.3, 0.7)
        merlones.append(mm); par |= mm
    pp, jp, Ip = sillares(C, par, CX, lambda y: RP + 0 * y, 30.5, 51, 4.4, 4.4, 7, desfase=3, curvatura=0.6)
    col = C.color(np.clip(Ip * 0.9, 0, 1), PIEDRA, dither=0.3)
    C.pieza(par, col, perfil=PIEDRA[10])
    C.rgb[jp] = (C.rgb[jp] * 0.6).astype(np.uint8)
    for mm, s_ in zip(merlones, (-1, 1)):                                              # aristas gastadas de cada merlón
        top = mm & ~ndimage.shift(mm, (1, 0), order=0, cval=False)
        C.rgb[top] = rgb(PIEDRA[2])
        izq = mm & ~ndimage.shift(mm, (0, 1), order=0, cval=False) & (C.yy < 44)
        C.rgb[izq] = rgb(PIEDRA[3])
        der = mm & ~ndimage.shift(mm, (0, -1), order=0, cval=False) & (C.yy < 44)
        C.rgb[der] = (C.rgb[der] * 0.7).astype(np.uint8)
    for x, y in [(31, 38), (65, 41), (40, 49), (62.5, 34)]:                            # desconchones con la cara de rotura clara
        bm = C.elipse(x, y, 1.4, 0.9) & pp
        C.rgb[bm] = rgb(PIEDRA[8]); C.rgb[bm & ~ndimage.shift(bm, (1, 1), order=0)] = rgb(PIEDRA[3])
    C.trazo([(36.4, 44.2), (59.6, 44.2)], PIEDRA[1], solo=par)                         # canto del antepecho, donde apoya
    C.oscurece(par & (C.yy > 49), 0.8)
    n2 = len(C.piezas)
    # ================= los brazos cruzados: dos mangas de humo que nacen bajo la capucha, se cruzan por delante
    # del pecho (la de encima, a la luz, echa sombra sobre la de debajo) y acaban en una boca de manga de la que
    # sale la mano, apoyada en el canto con los dedos de garra colgando por delante de la piedra
    def manga(a, b, r0, r1, f, pliegues=()):
        m = C.capsula(a, b, r0, r1)
        I = 0.2 + C.I_cil(a, b, max(r0, r1), spec=0.2) * 0.62 + C.I_borde(m) * 0.25
        C.pieza(m, C.color(np.clip(I * f, 0, 1), HUMO, dither=0.15), perfil=HUMO[7] if f > 0.9 else None)
        for pts in pliegues:                                                           # pliegue: hondo oscuro y loma clara encima
            C.trazo(curva(pts, 3, cerrada=False), HUMO[7] if f > 0.8 else HUMO[8], solo=m)
            C.trazo(curva([(x - 0.7, y - 0.7) for x, y in pts], 3, cerrada=False), HUMO[2] if f > 0.8 else HUMO[5], solo=m)
        # la boca de la manga: un óvalo abierto, con el borde claro y el hueco oscuro
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        boca = C.elipse(b[0], b[1], 1.5, r1 * 1.05, ang)
        C.pieza(boca, C.color(C.I_esfera(b[0] - 0.6, b[1] - 0.8, 1.5, r1, spec=0.2) * f, HUMO, dither=0.1), perfil=None)
        hueco = C.elipse(b[0] + math.cos(ang) * 0.5, b[1] + math.sin(ang) * 0.5 + 0.4, 0.8, r1 * 0.6, ang) & boca
        C.rgb[hueco] = rgb(HUMO[9])
        return m

    def mano(xc, s_, f):
        """Mano de humo apoyada en el canto: dorso abombado encima de la piedra, pulgar hacia el cuerpo y tres
        dedos que cuelgan por delante del antepecho y acaban en garra; cada dedo echa sombra en la piedra."""
        y0 = 43.2
        dor = C.elipse(xc, y0, 2.9, 1.7)
        C.pieza(dor, C.color(np.clip((0.25 + C.I_esfera(xc - 0.9, y0 - 1.0, 2.9, 1.7, spec=0.25) * 0.8) * f, 0, 1), HUMO, dither=0), perfil=None)
        pa, pb = (xc - s_ * 2.2, y0 + 0.2), (xc - s_ * 3.6, y0 + 1.6)                   # el pulgar
        C.pieza(C.capsula(pa, pb, 0.9, 0.7), C.color(np.clip((0.2 + C.I_cil(pa, pb, 0.9, spec=0.2) * 0.8) * f * 0.92, 0, 1), HUMO, dither=0), perfil=None)
        for k, dx in enumerate((-1.7, 0.1, 1.9)):
            L = 3.2 + 0.7 * (k == 1)
            a, b = (xc + dx, y0 + 0.6), (xc + dx + s_ * 0.4, y0 + 0.6 + L)
            dm = C.capsula(a, b, 0.95, 0.7)
            C.pieza(dm, C.color(np.clip((0.25 + C.I_cil(a, b, 0.95, spec=0.25) * 0.75) * f * (1 - 0.06 * k), 0, 1), HUMO, dither=0), perfil=None)
            C.px([(xc + dx - 0.4, y0 + 0.9)], HUMO[1])                                 # el nudillo, a la luz
            C.px([(b[0], b[1] + 0.3)], HUMO[9])                                          # la garra
    manga((58, 31.6), (45.6, 40.6), 2.4, 2.8, 0.84, pliegues=[[(54.4, 33.6), (53.4, 35.8), (53.8, 37.6)]])   # el derecho, debajo
    mano(41.8, -1, 0.92)
    encima = manga((38, 31.6), (50.4, 40.6), 2.6, 3.0, 1.08, pliegues=[[(44.4, 34.6), (43.6, 37), (44.2, 39)]])
    mano(54.4, 1, 1.1)
    C.trazo([(39.6, 31.4), (46.6, 36.4)], HUMO[0], solo=encima)                        # el lomo de la manga, al sol
    # ================= la capucha: cono de humo cuyo borde de abajo se deshace en volutas sobre las mangas y cuya
    # punta se dobla y se va en un jirón; tapa el nacimiento de las mangas
    DY = -3.4
    cap = C.poly(curva([(x, y + DY) for x, y in [
        (35.2, 37.8), (35.6, 35), (37.6, 31.4), (38.2, 27.6), (40.2, 23.8), (42.2, 20.8), (44.8, 17.6), (47.8, 14.8),
        (50.8, 12.8), (53.2, 11.8), (54.8, 13.2), (54.6, 16), (56, 19.4), (56.4, 23), (57.8, 26.6), (58, 30.6),
        (59.4, 34.2), (60.6, 37.6),
        (58.8, 37.4), (57.4, 38.4), (55.6, 37.2), (53.4, 38.4), (51, 37.4), (48.2, 38.4), (45.4, 37.4), (43, 38.4),
        (40.8, 37.2), (38.8, 38.4), (37, 37.6)]], 6))
    for mm in merlones: cap &= ~mm                                                     # detrás de los merlones
    Icap = C.I_borde(cap, spec=0.12) * 0.45 + C.I_esfera(45, 24 + DY, 14, 18, spec=0.12) * 0.6
    Icap = Icap * (1 - 0.28 * np.clip((C.yy - 30 - DY) / 6, 0, 1))                     # abajo, en sombra sobre las mangas
    C.pieza(cap, C.color(np.clip(Icap, 0, 1), HUMO, dither=0.3), perfil=HUMO[8])
    for pts in [[(40.6, 26), (39.8, 31), (40.4, 35)], [(55.6, 22), (57, 30)], [(50.4, 14.2), (53.6, 12.8)]]:   # remolinos en el humo
        pts = [(x, y + DY) for x, y in pts]
        C.trazo(curva(pts, 4, cerrada=False), HUMO[6], solo=cap)
        C.trazo(curva([(x - 1, y) for x, y in pts], 4, cerrada=False), HUMO[1], solo=cap)
    # el borde de abajo se enrosca en festones: cada uno con la loma clara y su panza en sombra
    for vx in (39.6, 44.2, 49.4, 54.4, 58.6):
        lob = cap & C.elipse(vx, 36.6 + DY, 2.4, 1.6)
        C.rgb[lob & (C.xx < vx) & (C.yy < 36.4 + DY)] = rgb(HUMO[3])
    # hueco de la capucha: oscuridad que se hace más honda hacia dentro
    hueco = C.poly(curva([(x, y + DY) for x, y in [(43, 33.4), (43, 27.6), (45.2, 22.4), (48, 21), (51.2, 22.4), (53.2, 27.6), (53.2, 33.4), (48, 34.6)]], 8))
    dh = np.sqrt(((C.xx - 48) / 6) ** 2 + ((C.yy - 28.5 - DY) / 7.5) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#0c0a16", "#161226", "#221c36", "#302a48"]): col[dh >= k * 0.3] = rgb(c)
    C.pieza(hueco, col)
    borde = hueco & ~ndimage.binary_erosion(hueco, iterations=1)
    C.rgb[borde & (C.xx < 48)] = rgb(HUMO[5]); C.rgb[borde & (C.xx >= 48) & (C.yy > 24 + DY)] = rgb(HUMO[8])
    # los ojos: halo, iris violeta que brilla de dentro afuera, pupila rasgada, brillo y sombra del párpado
    for d in (-1, 1):
        ex, ey = 48 + d * 2.7, 28 + DY
        halo = hueco & C.elipse(ex, ey, 3.4, 2.6)
        dd = np.sqrt(((C.xx - ex) / 3.4) ** 2 + ((C.yy - ey) / 2.6) ** 2)
        fh = np.clip(1 - dd, 0, 1)[halo] * 0.6
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(VIOLETA[4])) * fh[:, None]).astype(np.uint8)
        globo = C.poly(curva([(ex - d * 2, ey + 0.3), (ex - d * 0.4, ey - 1.3), (ex + d * 1.9, ey - 1), (ex + d * 2.2, ey + 0.5), (ex, ey + 1.3)], 5))
        di = np.sqrt(((C.xx - ex) / 2.1) ** 2 + ((C.yy - ey) / 1.3) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(VIOLETA[1:5]): col[di >= k * 0.3] = rgb(c)
        C.pieza(globo, col)
        C.px([(ex + d * 0.3, ey)], "#1a0a2e")
        C.px([(ex - 0.8, ey - 0.8)], "#ffffff")
        C.trazo([(ex - d * 2.4, ey - 1.6), (ex + d * 2.4, ey - 2.2)], "#26203a", solo=hueco)
        brillos |= halo | globo
    mago = np.zeros((C.h, C.w), bool)
    for k_ in list(range(n0, n1)) + list(range(n2, len(C.piezas))):
        mago |= C.dueno == k_
    # ================= la lejanía: hacia lo alto el aire enfría, azulea y apaga los tonos (al hechicero, menos)
    nub = (C.dueno >= 0) & ~brillos
    f = 0.5 * np.clip((Y1 - C.yy) / (Y1 - 26), 0, 1) ** 0.85
    f = np.where((C.yy > 47) & (C.yy < 60), f * 0.6, f)                               # la cornisa, de cerca, conserva su relieve
    f = np.where(mago, f * 0.35, f)
    mezcla(C, nub, f, BRUMA)
    # ================= la luz de la ventana, encima de la bruma: baña los sillares de al lado y, más débil, los de
    # debajo del alféizar; en el alféizar solo enciende su canto
    gl = np.sqrt(((C.xx - 48.3) / 13) ** 2 + ((C.yy - 91) / 13.5) ** 2)
    mezcla(C, (fuste | marco) & ~hueco_v & ~alf & (gl < 1), np.clip(1 - gl, 0, 1) ** 1.15 * 0.5, "#8c5ad0")
    gb = np.sqrt(((C.xx - 48.3) / 8.5) ** 2 + ((C.yy - 101.5) / 4.2) ** 2)
    mezcla(C, fuste & ~alf & (gb < 1), np.clip(1 - gb, 0, 1) * 0.3, "#7a4cc0")
    canto_alf = alf & ~ndimage.shift(alf, (1, 0), order=0, cval=False)
    fa = np.clip(1 - np.abs(C.xx - 48.3) / 5.2, 0, 1) ** 1.2
    fa = fa * (0.8 + 0.2 * (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] > 0.4))     # el canto gastado no brilla parejo
    mezcla(C, canto_alf, fa * 0.9, "#d4b4f8")
    mezcla(C, alf & ndimage.shift(canto_alf, (1, 0), order=0, cval=False), fa * 0.5, "#a47ad8")
    mezcla(C, alf & ~canto_alf & (C.yy < wy1 + 2.4), np.clip(1 - np.abs(C.xx - 48.3) / 8, 0, 1) * 0.25, "#8c5ad0")
    # ================= jirones de humo: se desprenden de la punta y de los lados de la capucha y suben
    D = -3.4
    C.corta(C.elipse(54.2, 12.4 + D, 3.4, 2.8), HUMO[3], 0.5)
    jiron(C, [(54, 12.6 + D), (56, 10 + D), (56.6, 7 + D), (55.2, 4.4 + D), (52.4, 3.4 + D)], HUMO[4], HUMO[1], a0=2.4, a1=5.0, tinta_hasta=0.25)
    for raiz, pts, a0, a1 in [((38.4, 28 + D), [(38.8, 28.4 + D), (36.4, 26.4 + D), (35.4, 23 + D), (36.4, 19.6 + D), (35.2, 16 + D), (35.8, 12.6 + D)], 2.2, 4.4),
                              ((58, 30.6 + D), [(57.8, 31 + D), (60.4, 29 + D), (61.2, 25.6 + D), (60.2, 22.4 + D), (61.4, 19 + D)], 2.0, 4.0)]:
        C.corta(C.elipse(raiz[0], raiz[1], 2.2, 2.4), HUMO[5], 0.5)
        jiron(C, pts, HUMO[5], HUMO[2], a0=a0, a1=a1)
    return C


GUIONES = {"B_TORRE": torre}
