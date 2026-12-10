# Hechicero de humo en su torre (B_TORRE). Una torre de piedra alta y estrecha, lejana (su escondite: desde
# ahí no le alcanzas), y arriba, asomado entre las almenas con los brazos cruzados, un hechicero hecho de humo
# con capucha y ojos violeta. Abajo, una ventana con luz violeta y musgo en la base.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import CompLuz, union_I
from villanos_hd import curva, mechon, tela, MUSGO

PIEDRA = tonos(["#d4d0dc", "#aeaabc", "#8a8698", "#686478", "#4a465c", "#322f44", "#201e2e"], 11)
JUNTA = "#2c2a3c"
HUMO = tonos(["#faf6ff", "#e0d6f2", "#bfb0dc", "#9a88c0", "#7662a0", "#54447c", "#382c58"], 10)
VIOLETA = ["#ffffff", "#f0d8ff", "#d8a8ff", "#b070f0", "#7a3cc0", "#46207a"]
TIERRA = tonos(["#8e9a6a", "#6a7a4e", "#4c5a3a", "#34402a", "#20281a"], 7)

CX = 48                                                       # eje de la torre
Y0, Y1 = 60, 134                                              # el fuste, de la cornisa al pie
R0, R1 = 19.5, 23.5                                           # radio arriba y abajo (se ensancha un poco)


def sillares(C, m, cx, radio, y_top, alto, largo, rnd, desfase=0.0, curvatura=1.2, f=1.0):
    """Muro de sillares sobre un cilindro: las juntas verticales se juntan hacia los lados (giran con la
    torre), las hiladas se arquean un poco (la vemos desde abajo), cada piedra con las esquinas gastadas,
    su bisel con luz arriba a la izquierda y un tono algo distinto. Devuelve la máscara de las juntas."""
    r = radio(C.yy)
    t = np.clip((C.xx - cx) / r, -0.999, 0.999)
    u = np.arcsin(t) * 22                                     # coordenada a lo largo de la piedra
    v = C.yy - y_top + curvatura * (1 - t * t) * 1.0          # hiladas arqueadas
    fila = np.floor(v / alto)
    off = np.where(fila % 2 == 0, 0, largo / 2) + desfase
    col_ = np.floor((u + off) / largo)
    a = ((u + off) % largo) / largo * 2 - 1                   # -1..1 dentro de la piedra
    b = (v % alto) / alto * 2 - 1
    escala_x = np.sqrt(1 - t * t)                             # a los lados la piedra se ve de canto
    mx = 1 - 1.0 / np.maximum(largo * escala_x / 2, 1.5)
    my = 1 - 0.85 / (alto / 2)
    piedra = (np.abs(a / mx) ** 7 + np.abs(b / my) ** 7) <= 1
    piedra &= m
    junta = m & ~piedra
    # bisel por piedra y volumen del cilindro
    dt = ndimage.distance_transform_edt(piedra)
    hgt = ndimage.gaussian_filter(np.clip(dt, 0, 2.2), 0.6)
    gy, gx = np.gradient(hgt)
    Ib = C._I(-gx * 1.4, -gy * 1.4, np.ones_like(gx), spec=0.1)
    Ic = C.I_cil_v(cx - 2, r * 1.05, spec=0.12)
    I = Ic * 0.75 + Ib * 0.35 - 0.06
    # cada piedra con su tono
    ids = (fila * 97 + col_ * 13).astype(int)
    var = np.vectorize(lambda k: random.Random(int(k) * 7 + 3).uniform(-0.07, 0.06))(ids)
    I = np.clip((I + var) * f, 0, 1)
    return piedra, junta, I


def poros(C, m, n, ramp, rnd, claros=None):
    ys, xs = np.where(m)
    for _ in range(n):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice(ramp))
    if claros:
        for _ in range(n // 3):
            k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], claros)


def bocanada_humo(C, partes, f=1.0, perfil=HUMO[6]):
    m, I = union_I(C, partes, spec=0.1, mezcla=0.5)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), HUMO, dither=0.4), perfil=perfil)
    return m


def voluta(C, x, y, pasos, r0, ang0, giro, rnd, f=1.0):
    """Hilo de humo que sube enroscándose y se adelgaza; bolitas que se funden en una sola forma."""
    partes = []; a = ang0; r = r0
    for k in range(pasos):
        partes.append((x, y, r * 1.1, r)); x += math.cos(a) * r * 0.9; y += math.sin(a) * r * 0.9
        a += giro; r *= 0.86
    return bocanada_humo(C, partes, f)


def torre():
    C = CompLuz(96, 144); rnd = random.Random(112)
    radio = lambda y: R0 + (R1 - R0) * np.clip((y - Y0) / (Y1 - Y0), 0, 1)
    # ---------------- el hechicero de humo, detrás del parapeto (se pinta antes para que asome)
    # una voluta que sube enroscándose desde la punta de la capucha
    voluta(C, 53, 9, 6, 3.0, -1.7, 0.6, rnd, 0.95)
    # el cuerpo de humo detrás del antepecho, en sombra bajo los brazos
    bocanada_humo(C, [(48, 42, 15, 6), (38, 40, 6, 5), (58, 40, 6, 5)], 0.62)
    # capucha: cono de humo que se dobla en la punta y se deshace en una voluta
    cap = C.poly(curva([(34, 40), (34, 28), (39, 17), (46, 9), (51, 5), (56, 8), (57, 15), (61, 24), (63, 33), (62, 41), (48, 44)], 8))
    Icap = C.I_borde(cap, spec=0.15) * 0.5 + C.I_esfera(46, 22, 18, 22, spec=0.15) * 0.55
    C.pieza(cap, tela(C, cap, HUMO, 38, 7, amp=0.45, base=Icap), perfil=HUMO[8])
    for pts in [[(40, 22), (38, 30), (38, 38)], [(58, 20), (60, 30)], [(50, 8), (54, 12)]]:   # remolinos en la tela de humo
        C.trazo(curva(pts, 4, cerrada=False), HUMO[6], solo=cap)
        C.trazo(curva([(x - 1, y) for x, y in pts], 4, cerrada=False), HUMO[1], solo=cap)
    # la capucha no tiene borde de tela: por los lados se deshace en bocanadas de humo
    for x, y, r in [(35, 37, 3.6), (34.5, 31, 3), (37, 24, 2.6), (61.5, 36, 3.6), (62, 29.5, 3), (59.5, 22, 2.6)]:
        bocanada_humo(C, [(x, y, r * 1.1, r)], 0.95 if x < 48 else 0.8, perfil=HUMO[7])
    # hueco de la capucha: oscuridad que se hace más honda hacia dentro, con el borde vuelto de la tela
    hueco = C.poly(curva([(40, 36), (40, 27), (44, 20), (48, 18), (53, 20), (56, 27), (56, 36), (48, 39)], 8))
    dh = np.sqrt(((C.xx - 48) / 8) ** 2 + ((C.yy - 29) / 10) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#0c0a16", "#161226", "#221c36", "#302a48"]): col[dh >= k * 0.3] = rgb(c)
    C.pieza(hueco, col)
    borde = hueco & ~ndimage.binary_erosion(hueco, iterations=1)
    C.rgb[borde & (C.xx < 48)] = rgb(HUMO[5]); C.rgb[borde & (C.xx >= 48) & (C.yy > 24)] = rgb(HUMO[8])
    # los ojos: cuenca, iris violeta que brilla de dentro afuera, pupila rasgada, brillo y párpado de humo
    for d in (-1, 1):
        ex, ey = 48 + d * 3.6, 28.5
        halo = hueco & C.elipse(ex, ey, 4.4, 3.2)
        dd = np.sqrt(((C.xx - ex) / 4.4) ** 2 + ((C.yy - ey) / 3.2) ** 2)
        fh = np.clip(1 - dd, 0, 1)[halo] * 0.6
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(VIOLETA[4])) * fh[:, None]).astype(np.uint8)
        globo = C.poly(curva([(ex - d * 2.6, ey + 0.3), (ex - d * 0.6, ey - 1.6), (ex + d * 2.4, ey - 1.2), (ex + d * 2.8, ey + 0.6), (ex, ey + 1.6)], 5))
        di = np.sqrt(((C.xx - ex) / 2.6) ** 2 + ((C.yy - ey) / 1.6) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(VIOLETA[1:5]): col[di >= k * 0.3] = rgb(c)
        C.pieza(globo, col)
        C.px([(ex + d * 0.3, ey - 0.6), (ex + d * 0.3, ey + 0.6)], "#1a0a2e")             # pupila rasgada
        C.px([(ex - 1, ey - 1)], "#ffffff")                                               # brillo
        C.trazo([(ex - d * 3, ey - 1.4), (ex, ey - 2.6), (ex + d * 3.2, ey - 1.8)], "#4a4064", solo=hueco)   # párpado
        C.trazo([(ex - d * 2.4, ey - 2.4), (ex + d * 2, ey - 3)], "#26203a", solo=hueco)
    # ---------------- el fuste: sillares sobre un cilindro, que se ensancha un poco hacia el pie
    fuste = (np.abs(C.xx - CX) <= radio(C.yy)) & (C.yy >= Y0 - 2) & (C.yy <= Y1 + 6)
    piedra, junta, I = sillares(C, fuste, CX, radio, Y0, 8, 13, rnd)
    col = C.color(I, PIEDRA, dither=0.35)
    col[junta] = rgb(JUNTA)
    C.pieza(fuste, col, perfil=PIEDRA[10])
    C.rgb[junta & ndimage.shift(piedra, (-1, 0), order=0)] = rgb(PIEDRA[8])            # la junta, en sombra bajo cada piedra
    poros(C, piedra, 150, [PIEDRA[7], PIEDRA[8], PIEDRA[6]], rnd, claros=PIEDRA[2])
    # desconchones: mordiscos en las aristas de algunas piedras, con su cara de rotura clara
    for x, y in [(36, 78), (60, 96), (42, 112), (55, 70), (33, 124)]:
        b = C.elipse(x, y, 2.2, 1.4) & piedra
        C.rgb[b] = rgb(PIEDRA[8]); C.rgb[b & ~ndimage.shift(b, (1, 1), order=0)] = rgb(PIEDRA[3])
    # grietas que bajan saltando de piedra en piedra
    for pts in [[(57, 62), (58, 67), (56, 71), (57, 76)], [(38, 98), (36, 103), (37, 108)]]:
        C.trazo(pts, PIEDRA[10], solo=fuste); C.trazo([(x + 1, y) for x, y in pts], PIEDRA[3], solo=fuste)
    # escurridos de humedad bajo la cornisa y la ventana
    for x in (34, 41, 52, 61):
        for k in range(rnd.randint(5, 10)):
            if fuste[62 + k, x] and (k % 3): C.oscurece(C.elipse(x, 62 + k, 0.6, 0.6), 0.85)
    # ---------------- la ventana: arco de dovelas, alféizar que sobresale y luz violeta dentro
    wx, wy0, wy1 = 48, 88, 106
    hueco_v = C.poly(curva([(43.5, wy1), (43.5, wy0 + 5), (45, wy0 + 1.5), (48, wy0), (51, wy0 + 1.5), (52.5, wy0 + 5), (52.5, wy1)], 6))
    marco = C.poly(curva([(39.5, wy1 + 1), (39.5, wy0 + 4), (42, wy0 - 2.5), (48, wy0 - 4.5), (54, wy0 - 2.5), (56.5, wy0 + 4), (56.5, wy1 + 1)], 6)) & ~hueco_v
    Im = np.clip(C.I_borde(marco, spec=0.2) * 0.6 + C.I_cil_v(CX - 2, 22, spec=0.1) * 0.5, 0, 1)
    C.pieza(marco, C.color(Im, PIEDRA, dither=0.2), perfil=PIEDRA[9])
    for a in (-60, -25, 25, 60):                                                       # juntas de las dovelas, radiales
        r_ = math.radians(a - 90)
        C.trazo([(48 + math.cos(r_) * 4.6, wy0 + 5 + math.sin(r_) * 4.6), (48 + math.cos(r_) * 8.6, wy0 + 5 + math.sin(r_) * 8.6)], PIEDRA[9], solo=marco)
    C.trazo([(48, wy0 - 0.5), (48, wy0 - 4)], PIEDRA[9], solo=marco)                   # clave del arco
    C.trazo([(41, wy0 + 3), (44, wy0 - 1.5), (48, wy0 - 3.4)], PIEDRA[1], solo=marco)
    for y in (wy0 + 10, wy0 + 16): C.trazo([(40, y), (43, y)], PIEDRA[9], solo=marco); C.trazo([(53, y), (56, y)], PIEDRA[9], solo=marco)
    # el hueco: jamba en sombra a la izquierda, fondo oscuro y una luz violeta que flota dentro
    dv = np.sqrt(((C.xx - 49) / 5) ** 2 + ((C.yy - 100) / 9) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#6a3aa8", "#3e2468", "#24163e", "#120c20"]): col[dv >= k * 0.33] = rgb(c)
    col[(C.xx < 46) & (C.yy < wy0 + 7)] = rgb("#0c0816")
    C.pieza(hueco_v, col)
    C.trazo([(44, wy0 + 6), (44, wy1)], "#0c0816", solo=hueco_v)                       # grosor del muro
    C.pieza(C.elipse(49.5, 98, 1.6, 1.6), C.color(C.I_esfera(49, 97.5, 1.6, 1.6, spec=0.8), VIOLETA[:5], dither=0))
    C.px([(49, 95), (50, 94), (50, 101)], VIOLETA[3])
    alf = C.poly(curva([(39, wy1 + 0.5), (57, wy1 + 0.5), (58, wy1 + 3.5), (38, wy1 + 3.5)], 4))
    C.pieza(alf, C.color(C.I_cil_h(wy1 + 2, 2, spec=0.3) * 0.95, PIEDRA, dither=0.2), perfil=PIEDRA[9])
    C.trazo([(45, wy1 + 0.6), (52, wy1 + 0.6)], "#9a78c8", solo=alf)                  # la luz de dentro sobre el alféizar
    # ---------------- el pie: zócalo de piedras grandes, tierra con hierba y musgo que trepa por las juntas
    base = C.poly(curva([(18, 143), (20, 134), (26, 130), (48, 129), (70, 130), (76, 134), (78, 143)], 6))
    p2, j2, I2 = sillares(C, base, CX, lambda y: 30 + 0 * y, 126, 9, 15, rnd, desfase=4, curvatura=2)
    col = C.color(np.clip(I2 * 0.92, 0, 1), PIEDRA, dither=0.35); col[j2] = rgb(JUNTA)
    C.pieza(base, col, perfil=PIEDRA[10])
    poros(C, p2, 50, [PIEDRA[7], PIEDRA[8]], rnd)
    tierra = C.poly(curva([(4, 144), (10, 139), (22, 137), (36, 140), (60, 140), (74, 137), (86, 139), (92, 144)], 6)) & (C.yy < 144)
    C.pieza(tierra, C.color(C.I_borde(tierra, spec=0.05) * 0.85, TIERRA, dither=0.4), perfil=TIERRA[6])
    for k in range(34):                                                                # matas de hierba en el borde
        x = 6 + k * 2.5 + rnd.uniform(-1, 1); y = 140 - 2.2 * math.sin(math.pi * (x - 4) / 88) + rnd.uniform(-0.5, 0.5)
        mechon(C, x, y + 1, -math.pi / 2 + rnd.uniform(-0.5, 0.5), rnd.uniform(2.5, 5), 1.2, MUSGO, MUSGO[6])
    # musgo: matas en las juntas de abajo, que se aclaran por arriba
    zona = (junta | j2) & (C.yy > 112)
    ys, xs = np.where(zona)
    for _ in range(70):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if rnd.random() < (y - 112) / 30:
            C.px([(x, y)], rnd.choice([MUSGO[2], MUSGO[3], MUSGO[4]]))
            if rnd.random() < 0.5: C.px([(x, y - 1)], MUSGO[1])
    for x, y in [(27.5, 128), (67.5, 120), (30, 112)]:                                 # matas que asoman de una junta y cuelgan
        for k in range(3): mechon(C, x + k * 1.2 - 1.2, y, math.pi / 2 + rnd.uniform(-0.25, 0.25), rnd.uniform(2, 3.4), 0.9, MUSGO, MUSGO[6])
    # ---------------- la cornisa: ménsulas que sostienen el parapeto, con los huecos en sombra entre ellas
    sombra = C.poly(curva([(22, 50), (74, 50), (73, 56), (48, 58.5), (23, 56)], 6))
    C.pieza(sombra, C.color(C.I_cil_v(CX - 3, 26) * 0.32, PIEDRA, dither=0.3), perfil=PIEDRA[10])
    for k in range(-3, 4):                                                             # ménsulas, giradas con la torre
        th = k * 0.40; mx_ = CX + math.sin(th) * 24.5; w = 3.2 * math.cos(th) + 0.5
        men = C.poly(curva([(mx_ - w, 50), (mx_ + w, 50), (mx_ + w, 55), (mx_ + w * 0.5, 59), (mx_ - w * 0.5, 59), (mx_ - w, 55)], 4))
        Im = C.I_esfera(mx_ - w * 0.5, 53, w * 1.5, 7, spec=0.2) * (0.95 - 0.25 * abs(math.sin(th)))
        C.pieza(men, C.color(np.clip(Im, 0, 1), PIEDRA, dither=0.2), perfil=PIEDRA[9])
        C.trazo([(mx_ - w * 0.5, 51), (mx_ - w * 0.5, 56)], PIEDRA[2], solo=men)
        C.trazo([(mx_ - w * 0.4, 58), (mx_ + w * 0.4, 58)], PIEDRA[8], solo=men)
    # el parapeto: antepecho corrido y dos merlones altos; entre ellos se asoma el hechicero
    par = C.poly(curva([(20, 44), (76, 44), (76.5, 50), (74, 52.4), (48, 53.6), (22, 52.4), (19.5, 50)], 4))
    for x0, x1 in [(19.5, 33), (63, 76.5)]:
        par |= C.poly(curva([(x0, 46), (x0, 32.5), (x0 + 1.2, 30.6), ((x0 + x1) / 2 + 1, 29.8), (x1 - 1.2, 30.4), (x1, 32.5), (x1, 46)], 4))
    pp, jp, Ip = sillares(C, par, CX, lambda y: 36 + 0 * y, 30, 7.5, 12, rnd, desfase=5, curvatura=0.8)
    col = C.color(np.clip(Ip * 0.86, 0, 1), PIEDRA, dither=0.35); col[jp] = rgb(JUNTA)
    C.pieza(par, col, perfil=PIEDRA[10])
    C.rgb[jp & ndimage.shift(pp, (-1, 0), order=0)] = rgb(PIEDRA[8])
    poros(C, pp, 60, [PIEDRA[7], PIEDRA[8]], rnd, claros=PIEDRA[2])
    for x0, x1 in [(19.5, 33), (63, 76.5)]:                                            # cima gastada de cada merlón
        C.trazo(curva([(x0 + 0.5, 32.5), (x0 + 2, 31), ((x0 + x1) / 2, 30.6), (x1 - 2, 31)], 3, cerrada=False), PIEDRA[1], solo=par)
        C.oscurece(par & (np.abs(C.xx - (x1 - 1.4 if x0 < 48 else x0 + 1.4)) < 1.2) & (C.yy > 31) & (C.yy < 44), 0.8)
    C.trazo([(33.5, 44.6), (62.5, 44.6)], PIEDRA[1], solo=par)                         # canto del antepecho donde apoya
    C.oscurece(par & (C.yy > 50.5), 0.8)
    for x, y in [(25, 38), (70, 47)]:                                                  # un desconchón en cada lado
        bm = C.elipse(x, y, 1.8, 1.2) & pp; C.rgb[bm] = rgb(PIEDRA[8])
    # ---------------- los brazos cruzados de humo, apoyados en el antepecho, por delante de la piedra
    def antebrazo(a, b, r0, r1, f):
        m = C.capsula(a, b, r0, r1)
        I = C.I_cil(a, b, max(r0, r1), spec=0.15) * 0.75 + C.I_borde(m) * 0.3
        C.pieza(m, C.color(np.clip(I * f, 0, 1), HUMO, dither=0.3), perfil=HUMO[8])
        return m
    abajo = antebrazo((62, 41), (40, 47), 4.2, 3.4, 0.8)                             # el derecho, debajo
    C.trazo([(55, 45.5), (60, 44)], HUMO[6], solo=abajo)
    # su mano sale por el otro lado y se apoya en el canto: dorso y tres dedos que cuelgan sobre la piedra
    mano = C.elipse(36, 46.4, 3.6, 2.8, rot=-0.2)
    C.pieza(mano, C.color(C.I_esfera(35.2, 45.6, 3.6, 2.8, spec=0.2) * 0.92, HUMO, dither=0), perfil=HUMO[8])
    for x, L in ((32.6, 4.4), (35, 5), (37.4, 4.4)):
        a_, b_ = (x + 0.6, 46.6), (x - 0.2, 46.6 + L)
        C.pieza(C.capsula(a_, b_, 1.2, 0.85), C.color(C.I_cil(a_, b_, 1.2, spec=0.25) * 0.92, HUMO, dither=0), perfil=HUMO[8])
        C.px([b_], HUMO[1]); C.px([(x - 0.6, 46.6 + L * 0.5)], HUMO[6])
    encima = antebrazo((34, 39.6), (57, 44), 4.4, 3.6, 1.0)                           # el izquierdo, encima
    for pts in [[(42, 38), (44, 42)], [(48, 39), (50, 43)]]: C.trazo(pts, HUMO[5], solo=encima)   # pliegues de la manga
    C.trazo([(36, 36.6), (50, 38.4)], HUMO[0], solo=encima)
    # puño de la manga y la mano, que se cierra sobre el otro brazo con los dedos hacia abajo
    puno = C.elipse(56.4, 43.6, 2.8, 4.4, rot=-0.3)
    C.pieza(puno, C.color(C.I_esfera(55.4, 42.4, 2.8, 4.4, spec=0.15) * 0.95, HUMO, dither=0.2), perfil=HUMO[8])
    for x in (58.6, 60.8):
        a_, b_ = (x - 0.6, 42.4), (x + 0.6, 46.8)
        C.pieza(C.capsula(a_, b_, 1.15, 0.85), C.color(C.I_cil(a_, b_, 1.15, spec=0.2) * 0.9, HUMO, dither=0), perfil=HUMO[8])
        C.px([b_], HUMO[2])
    # ---------------- hilos de humo sueltos que se escapan, encima de todo y sin contorno
    for pts, c in [([(30, 26), (29, 23), (30, 20)], HUMO[4]), ([(67, 24), (68, 21), (67, 18)], HUMO[4]), ([(66, 4), (68, 2)], HUMO[5])]:
        C.luz(pts, c)
    for x, y in [(22, 30), (74, 28), (66, 12), (44, 2), (70, 2)]: C.luz([(x, y)], HUMO[2])
    return C


GUIONES = {"B_TORRE": torre}
