# Hechicero de humo en su torre (B_TORRE). Una torre de piedra alta y estrecha, lejana (su escondite: desde
# ahí no le alcanzas), y arriba, asomado entre las almenas con los brazos cruzados, un hechicero hecho de humo
# con capucha y ojos violeta. Abajo, una ventana con luz violeta y musgo en la base.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import CompLuz, union_I
from villanos_hd import curva, mechon, MUSGO

PIEDRA = tonos(["#d4d0dc", "#aeaabc", "#8a8698", "#686478", "#4a465c", "#322f44", "#201e2e"], 11)
JUNTA = "#2c2a3c"
HUMO = tonos(["#faf6ff", "#e0d6f2", "#bfb0dc", "#9a88c0", "#7662a0", "#54447c", "#382c58"], 10)
VIOLETA = ["#ffffff", "#f0d8ff", "#d8a8ff", "#b070f0", "#7a3cc0", "#46207a"]
TIERRA = tonos(["#8e9a6a", "#6a7a4e", "#4c5a3a", "#34402a", "#20281a"], 7)

CX = 48                                                       # eje de la torre
Y0, Y1 = 55, 134                                              # el fuste, de las ménsulas al pie
R0, R1 = 13.5, 21                                           # radio arriba y abajo: se estrecha al subir
BRUMA = "#7c84a8"                                             # el aire frío que se interpone hacia lo alto


def sillares(C, m, cx, radio, y_top, y_bot, alto0, alto1, largo, desfase=0.0, curvatura=1.0, f=1.0):
    """Muro de sillares sobre un cilindro: las juntas verticales se juntan hacia los lados (giran con la
    torre), las hiladas se arquean un poco y se hacen más bajas hacia arriba (alto0 arriba, alto1 abajo:
    la torre se aleja), cada piedra con las esquinas gastadas, su bisel con luz arriba a la izquierda y un
    tono algo distinto. Devuelve la piedra, las juntas y la intensidad."""
    r = radio(C.yy)
    t = np.clip((C.xx - cx) / r, -0.999, 0.999)
    u = np.arcsin(t) * 22                                     # coordenada a lo largo de la piedra
    filas = np.arange(C.h) + 0.5
    alto = alto0 + (alto1 - alto0) * np.clip((filas - y_top) / max(1, y_bot - y_top), 0, 1)
    g = np.cumsum(1 / alto); g = g - np.interp(y_top, filas, g)
    v = np.interp(C.yy + curvatura * (1 - t * t), filas, g)   # hiladas arqueadas, en unidades de hilada
    fila = np.floor(v)
    off = np.where(fila % 2 == 0, 0, largo / 2) + desfase
    col_ = np.floor((u + off) / largo)
    a = ((u + off) % largo) / largo * 2 - 1                   # -1..1 dentro de la piedra
    b = (v % 1) * 2 - 1
    escala_x = np.sqrt(1 - t * t)                             # a los lados la piedra se ve de canto
    mx = 1 - 1.0 / np.maximum(largo * escala_x / 2, 1.5)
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
    I = np.clip((I + var) * f, 0, 1)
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


def jiron(C, pts, c0, c1, ancho=2.6, corte=0.45, fin="#4a4466"):
    """Jirón de humo que se desprende y sube enroscándose: nace grueso y en el tono del humo (pegado a la
    silueta, sobre la tinta), con su lado de la luz más claro; se aclara y adelgaza, y al final se deshace en
    tramado hasta perderse en el aire. Va en la capa de luces, sin tinta propia."""
    tr = curva(pts, 12, cerrada=False); n = len(tr)
    A, B, F = np.array(rgb(c0), float), np.array(rgb(c1), float), np.array(rgb(fin), float)
    hecho = set()
    for k in range(n):
        x, y = tr[k]; t = k / max(1, n - 1)
        x2, y2 = tr[min(n - 1, k + 1)]; x1, y1 = tr[max(0, k - 1)]
        tx, ty = x2 - x1, y2 - y1; L = math.hypot(tx, ty) + 1e-9; nx, ny = -ty / L, tx / L
        if nx + ny > 0: nx, ny = -nx, -ny                                       # n mira hacia la luz
        col = A * (1 - t / corte) + B * (t / corte) if t < corte else B * (1 - (t - corte) / (1 - corte)) + F * ((t - corte) / (1 - corte))
        w = ancho * (1 - t) ** 1.2 + 0.6
        for o in np.arange(-w / 2, w / 2 + 0.01, 0.5):
            xi, yi = int(round(x + nx * o)), int(round(y + ny * o))
            if (xi, yi) in hecho: continue
            if t > 0.62 and (xi + yi) % 2: continue                              # se deshace
            hecho.add((xi, yi))
            lado = o / max(w / 2, 0.5)                                           # +1 del lado de la luz
            c = col * (1 + 0.12 * lado) if lado > 0.3 else (col * 0.82 if lado < -0.3 else col)
            C.luz([(xi, yi)], "#%02x%02x%02x" % tuple(int(np.clip(z, 0, 255)) for z in c), tinta=t < 0.2)


def torre():
    C = CompLuz(96, 144); rnd = random.Random(112)
    radio = lambda y: R0 + (R1 - R0) * np.clip((y - Y0) / (Y1 - Y0), 0, 1)
    brillos = np.zeros((C.h, C.w), bool)                     # lo que da luz propia no se empaña
    # ================= el fuste: sillares pequeños sobre un cilindro que se estrecha hacia arriba
    fuste = (np.abs(C.xx - CX) <= radio(C.yy)) & (C.yy >= Y0 - 2) & (C.yy <= Y1 + 4)
    piedra, junta, I = sillares(C, fuste, CX, radio, Y0, Y1, 4.2, 5.6, 8.5)
    col = C.color(I, PIEDRA, dither=0.3)
    C.pieza(fuste, col, perfil=PIEDRA[10])
    C.rgb[junta] = (C.rgb[junta] * 0.55).astype(np.uint8)
    C.rgb[junta & ndimage.shift(piedra, (-1, 0), order=0)] = (C.rgb[junta & ndimage.shift(piedra, (-1, 0), order=0)] * 0.85).astype(np.uint8)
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
    alf = C.poly(curva([(42, wy1 + 0.2), (54, wy1 + 0.2), (55, wy1 + 2.8), (41, wy1 + 2.8)], 4))
    C.pieza(alf, C.color(C.I_cil_h(wy1 + 1.5, 1.6, spec=0.3) * 0.95, PIEDRA, dither=0.2), perfil=PIEDRA[9])
    C.rgb[alf & (C.yy < wy1 + 1.2) & (C.xx > 44) & (C.xx < 53)] = rgb("#b49ad8")    # la cara de arriba del alféizar, bañada
    # el resplandor cae sobre el marco y los sillares vecinos, más fuerte abajo (donde da el alféizar)
    gl = np.sqrt(((C.xx - 48.5) / 11) ** 2 + ((C.yy - 94) / 12) ** 2)
    mezcla(C, (fuste | marco | alf) & ~hueco_v & (gl < 1), np.clip(1 - gl, 0, 1) ** 1.3 * 0.55, "#9a6ad8")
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
    for x, y in [(29.5, 128), (65.5, 121), (32, 116)]:
        for k in range(3): mechon(C, x + k * 1.2 - 1.2, y, math.pi / 2 + rnd.uniform(-0.25, 0.25), rnd.uniform(2, 3.2), 0.9, MUSGO, MUSGO[6])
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
    manto = C.poly(curva([(37, 46), (37.5, 36), (44, 33), (52, 33), (58.5, 36), (59, 46)], 5))
    C.pieza(manto, C.color(np.clip(C.I_esfera(46, 36, 14, 9) * 0.55, 0, 1), HUMO, dither=0.35), perfil=HUMO[8])
    # ================= el parapeto: antepecho corrido y dos merlones de sillares gastados
    RP = 19.5
    par = C.poly(curva([(28.8, 43.6), (67.2, 43.6), (67.6, 48), (66, 50.4), (48, 51.4), (30, 50.4), (28.4, 48)], 4))
    merlones = []
    for x0, x1, s_ in [(28.4, 38.2, -1), (57.8, 67.6, 1)]:
        mm = C.poly(curva([(x0, 45), (x0 + 0.2, 32.6), (x0 + 1.6, 31), ((x0 + x1) / 2 - 0.5, 30.4), (x1 - 2.2, 30.8), (x1 - 0.6, 31.8), (x1, 33.4), (x1, 45)], 4))
        mm &= ~C.elipse(x1 - 0.2 if s_ < 0 else x0 + 0.2, 31.4, 1.6, 1.3)            # una esquina mordida
        mm &= ~C.elipse((x0 + x1) / 2 + s_ * 2, 30.2, 1.4, 0.7)
        merlones.append(mm); par |= mm
    pp, jp, Ip = sillares(C, par, CX, lambda y: RP + 0 * y, 30.5, 51, 4.4, 4.4, 8, desfase=3, curvatura=0.6)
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
    for x, y in [(31, 38), (65, 41), (44, 49), (61, 34)]:                              # desconchones con la cara de rotura clara
        bm = C.elipse(x, y, 1.4, 0.9) & pp
        C.rgb[bm] = rgb(PIEDRA[8]); C.rgb[bm & ~ndimage.shift(bm, (1, 1), order=0)] = rgb(PIEDRA[3])
    C.trazo([(38.6, 44.2), (57.4, 44.2)], PIEDRA[1], solo=par)                         # canto del antepecho, donde apoya
    C.oscurece(par & (C.yy > 49), 0.8)
    # ================= los brazos cruzados: mangas de humo que salen de la capucha y se apoyan en la piedra
    def manga(a, b, r0, r1, f):
        m = C.capsula(a, b, r0, r1)
        I = C.I_cil(a, b, max(r0, r1), spec=0.12) * 0.7 + C.I_borde(m) * 0.32
        C.pieza(m, C.color(np.clip(I * f, 0, 1), HUMO, dither=0.3), perfil=HUMO[8])
        return m
    def mano(x, y, s_, f):
        """Dorso de humo apoyado en el canto y tres dedos de garra que cuelgan por delante de la piedra."""
        dor = C.elipse(x, y, 2.9, 1.7)
        C.pieza(dor, C.color(C.I_esfera(x - 0.8, y - 0.8, 2.9, 1.7, spec=0.2) * f, HUMO, dither=0), perfil=HUMO[6])
        x0, y0 = int(round(x)), int(round(y))
        for k, dx in enumerate((-2, 0, 2)):
            L = 3 + (k == 1)
            for j in range(L):                                                    # el dedo, de la luz a la sombra
                C.px([(x0 + dx, y0 + 1 + j)], HUMO[min(8, 2 + j * 2)] if j < L - 1 else HUMO[9])   # la garra, oscura
            C.px([(x0 + dx - 1 + (k == 0) * 0, y0 + 1)], HUMO[1]) if k == 0 else None
            for j in range(1, L + 1):                                             # sombra del dedo en la piedra
                if C.dueno[y0 + j, x0 + dx + 1] >= 0 and not dor[y0 + j, x0 + dx + 1]:
                    C.rgb[y0 + j, x0 + dx + 1] = (C.rgb[y0 + j, x0 + dx + 1] * 0.6).astype(np.uint8)
        C.px([(x0 - 2, y0 - 1), (x0, y0 - 1)], HUMO[1])                            # nudillos
    debajo = manga((56.6, 35.4), (42, 41.2), 2.4, 2.9, 0.72)                         # el derecho, debajo
    C.trazo([(50.6, 38.2), (51.6, 40.6)], HUMO[7], solo=debajo)
    C.pieza(C.elipse(42.2, 41.2, 1.7, 2.8, rot=0.35), C.color(C.I_esfera(41.6, 40.4, 1.7, 2.8, spec=0.15) * 0.8, HUMO, dither=0.2), perfil=HUMO[8])
    mano(39.4, 42.6, -1, 1.05)
    encima = manga((39.4, 35.4), (54.4, 40.8), 2.6, 3.1, 1.0)                         # el izquierdo, encima
    for pts in [[(44.6, 36.2), (45.4, 39.6)], [(49, 37.8), (49.8, 41.2)]]: C.trazo(pts, HUMO[6], solo=encima)   # pliegues de la manga
    C.trazo([(41, 34.4), (50, 37.2)], HUMO[1], solo=encima)
    C.pieza(C.elipse(54.4, 40.8, 1.8, 3.1, rot=-0.35), C.color(C.I_esfera(53.8, 40, 1.8, 3.1, spec=0.15), HUMO, dither=0.2), perfil=HUMO[8])   # boca de la manga
    mano(56.8, 42.6, 1, 1.15)
    # ================= la capucha: cono de humo que se dobla en la punta; tapa el nacimiento de las mangas
    cap = C.poly(curva([(37.6, 39.4), (38, 32), (40.2, 24.6), (43.8, 19), (48, 15), (52.4, 11.6), (56.4, 10), (57.8, 12),
                        (56.2, 15.6), (56.6, 21), (57.8, 27.4), (58.6, 34), (58.4, 39.4), (55.6, 38.6), (52, 36), (48, 35.4), (44, 36), (40.4, 38.6)], 6))
    for mm in merlones: cap &= ~mm                                                     # detrás de los merlones
    Icap = C.I_borde(cap, spec=0.12) * 0.45 + C.I_esfera(45, 24, 14, 18, spec=0.12) * 0.6
    Icap = Icap * (1 - 0.35 * np.clip((C.yy - 33) / 6, 0, 1))                         # abajo, en sombra sobre las mangas
    C.pieza(cap, C.color(np.clip(Icap, 0, 1), HUMO, dither=0.3), perfil=HUMO[8])
    for pts in [[(41, 25), (40.2, 31), (40.6, 36)], [(55.6, 22), (57, 30)], [(51, 14), (54.6, 12.4)]]:   # remolinos en el humo
        C.trazo(curva(pts, 4, cerrada=False), HUMO[6], solo=cap)
        C.trazo(curva([(x - 1, y) for x, y in pts], 4, cerrada=False), HUMO[1], solo=cap)
    # hueco de la capucha: oscuridad que se hace más honda hacia dentro
    hueco = C.poly(curva([(43, 33.6), (43, 27.6), (45.2, 22.4), (48, 21), (51.2, 22.4), (53.2, 27.6), (53.2, 33.6), (48, 35)], 8))
    dh = np.sqrt(((C.xx - 48) / 6) ** 2 + ((C.yy - 28.5) / 7.5) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#0c0a16", "#161226", "#221c36", "#302a48"]): col[dh >= k * 0.3] = rgb(c)
    C.pieza(hueco, col)
    borde = hueco & ~ndimage.binary_erosion(hueco, iterations=1)
    C.rgb[borde & (C.xx < 48)] = rgb(HUMO[5]); C.rgb[borde & (C.xx >= 48) & (C.yy > 24)] = rgb(HUMO[8])
    # los ojos: halo, iris violeta que brilla de dentro afuera, pupila rasgada, brillo y sombra del párpado
    for d in (-1, 1):
        ex, ey = 48 + d * 2.7, 28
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
    # ================= la lejanía: hacia lo alto el aire enfría y apaga los tonos
    nub = (C.dueno >= 0) & ~brillos
    f = 0.42 * np.clip((Y1 - C.yy) / (Y1 - 26), 0, 1) ** 0.9
    f = np.where((C.yy > 47) & (C.yy < 60), f * 0.6, f)                               # la cornisa, de cerca, conserva su relieve
    mezcla(C, nub, f, BRUMA)
    # ================= jirones de humo: se desprenden de la punta y los bordes y suben enroscándose
    jiron(C, [(56.6, 10.6), (59, 7), (58.6, 3.4), (55.6, 1.8), (53.4, 3)], HUMO[3], HUMO[1], ancho=2.6)
    jiron(C, [(40.4, 25.4), (37.4, 25.4), (34.8, 24), (33.2, 21.6), (30.6, 20.8)], HUMO[5], HUMO[4], ancho=1.4)
    jiron(C, [(57.2, 22.6), (60.4, 22.6), (63.4, 21.4), (65.6, 18.8), (68.4, 17.8), (70.6, 18.6)], HUMO[4], HUMO[3], ancho=1.8)
    jiron(C, [(58.4, 28.6), (61.4, 28.8), (64.2, 27.6), (66.8, 26.2), (69.4, 26.4)], HUMO[5], HUMO[4], ancho=1.2)
    for pts in ([(44, 9), (45.6, 7.4), (47.8, 7), (49.6, 5.6)], [(66, 17), (67.6, 15), (67.4, 12.6), (68.8, 10.6)]):
        jiron(C, pts, HUMO[3], HUMO[2], ancho=0.3, corte=0.3)
    return C


GUIONES = {"B_TORRE": torre}
