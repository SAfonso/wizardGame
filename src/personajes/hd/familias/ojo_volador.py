# Familia del Ojo volador (B_OJO) y su variante, el Ojo presumido (V_OJO_PRESUMIDO). Lienzo de 128x96.
# Un globo de carne con un ojo enorme que no parpadea, alas de murciélago y tentáculos que cuelgan.
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, plano_color

CARNE = tonos(["#f6c4b8", "#e09a92", "#c27278", "#9a5060", "#6e3446", "#46202e", "#2a1220"], 10)
MEMB = tonos(["#b48aa4", "#8e6684", "#6c4866", "#4e3050", "#341e38", "#201226"], 9)
HUESO = tonos(["#d8b8b8", "#a88290", "#7c5a6c", "#56384c", "#341e30"], 7)
UNA = tonos(["#fff4dc", "#e0cca4", "#a89070", "#6a5640", "#3a2c20"], 5)
ESCLERA = tonos(["#fffaf2", "#f4e6dc", "#e0c8c0", "#bc9a9c", "#8a6470", "#5a3a48"], 8)
IRIS = ["#fff0a0", "#f8cc4a", "#e0a028", "#b8761a", "#86500e", "#4e2c08"]
VENA = "#c8404e"
ROSA = tonos(["#ffe4f2", "#ffb4d8", "#ec7cb8", "#c04c90", "#86306a", "#521c44"], 8)


def _cola(C, pts, r0, r1, ramp, f=1.0, spec=0.25, dither=0.2):
    """Tubo de una pieza a lo largo de una curva, que se estrecha de r0 a r1 (tentáculos, dedos del ala)."""
    P = curva(pts, 8, cerrada=False)
    n = len(P) - 1
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = r0 + (r1 - r0) * k / n; rb = r0 + (r1 - r0) * (k + 1) / n
        mm = C.capsula(a, b, ra, rb)
        Ii = C.I_cil(a, b, max(ra, rb), spec=spec)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
    return m, C.color(np.clip(I * f, 0, 1), ramp, dither=dither), P


def ala(C, d, ramp_m, f=1.0, tinte=None):
    """Ala de murciélago: membrana en paneles abolsados entre los dedos, huesos con volumen y garras."""
    cx = 64
    X = lambda x: cx + d * x
    hombro, codo, muneca = (X(14), 40), (X(30), 30), (X(44), 12)
    puntas = [(X(62), 5), (X(61), 27), (X(52), 42), (X(34), 50)]
    # borde de la membrana: entre punta y punta el borde se curva hacia dentro (festón)
    borde = [hombro, codo, muneca, puntas[0], (X(58), 15), puntas[1], (X(53), 33), puntas[2], (X(42), 41), puntas[3], (X(24), 46), (X(16), 50)]
    memb = C.poly(curva(borde, 8))
    # cada panel entre dos dedos se abolsa: más luz arriba a la izquierda de cada bolsa
    huesos = [(muneca, p) for p in puntas] + [(hombro, codo), (codo, muneca)]
    dist = np.full((C.h, C.w), 99.0)
    for a, b in huesos:
        ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
        t = np.clip(((C.xx - ax) * dx + (C.yy - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        dist = np.minimum(dist, np.hypot(C.xx - ax - t * dx, C.yy - ay - t * dy))
    # la membrana se abolsa entre los huesos: cada panel recibe la luz por su lado de arriba a la izquierda
    hgt = ndimage.gaussian_filter(np.minimum(dist, 7.0) * 0.9, 1.6)
    gy, gx = np.gradient(hgt)
    I = C._I(-gx, -gy, np.ones_like(gx) * 0.9, spec=0.08) * 0.8 + C.I_borde(memb) * 0.2
    lejos = np.clip((np.abs(C.xx - cx) - 16) / 48, 0, 1)                 # hacia fuera la membrana es más fina y clara
    I = np.clip(I * (0.86 + 0.2 * lejos) * f, 0, 1)
    C.pieza(memb, C.color(I, ramp_m, dither=0.22), perfil=ramp_m[8])
    if tinte: C.tinte(memb & (I < 0.5), tinte, 0.3)                       # matiz rosado en las sombras (variante)
    # arrugas de la membrana junto al cuerpo, donde se recoge: surcos cortos con su labio claro
    for t0 in (0.3, 0.55, 0.8):
        x0, y0 = hombro[0] + (codo[0] - hombro[0]) * t0, hombro[1] + (codo[1] - hombro[1]) * t0
        pts = [(x0, y0 + 3), (x0 + d * 1, y0 + 7), (x0 + d * 0.5, y0 + 11)]
        C.trazo(pts, ramp_m[7], solo=memb); C.trazo([(x + d, y) for x, y in pts], ramp_m[3], solo=memb)
    # huesos: brazo (dos tramos de una pieza), nudillo en la muñeca y cuatro dedos que se afinan
    brazo, col, _ = _cola(C, [hombro, ((hombro[0] + codo[0]) / 2, 34), codo, muneca], 3.4, 2.4, HUESO, f)
    C.pieza(brazo, col, perfil=HUESO[6])
    for p in puntas:
        mid = ((muneca[0] + p[0]) / 2 + d * 1.5, (muneca[1] + p[1]) / 2 - 1)
        m, col, _ = _cola(C, [muneca, mid, p], 2.5, 1.3, HUESO, f, spec=0.35)
        C.pieza(m, col, perfil=HUESO[6])
    C.pieza(C.elipse(*muneca, 3.6, 3.4), C.color(C.I_esfera(muneca[0] - 1, muneca[1] - 1, 3.6, 3.4, spec=0.4) * f, HUESO, dither=0), perfil=HUESO[6])
    # garra del pulgar en la muñeca y uñas en las puntas: ganchos curvos con brillo
    g = [(muneca[0] - d * 1, muneca[1] - 2), (muneca[0] - d * 2, muneca[1] - 6), (muneca[0] - d * 5, muneca[1] - 8)]
    m, col, _ = _cola(C, g, 1.8, 0.6, UNA, 1.0, spec=0.5)
    C.pieza(m, col, perfil=UNA[4])
    for p in puntas[1:]:
        m, col, _ = _cola(C, [p, (p[0] + d * 1.5, p[1] + 2), (p[0] + d * 1, p[1] + 4.5)], 1.3, 0.5, UNA, 1.0, spec=0.5)
        C.pieza(m, col, perfil=UNA[4])
    return memb


def tentaculo(C, pts, r0, ramp, lado):
    """Tentáculo colgante que se afina; ventosas en la cara de dentro: hoyo oscuro con labio claro."""
    m, col, P = _cola(C, pts, r0, 1.0, ramp)
    C.pieza(m, col, perfil=ramp[8])
    n = len(P)
    for k in range(5, n - 6, 5):
        (x0, y0), (x1, y1) = P[k - 1], P[k + 1]
        L = math.hypot(x1 - x0, y1 - y0) + 1e-6; nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        r = r0 + (1.0 - r0) * k / n
        if r < 1.8: continue
        x, y = P[k][0] + nx * lado * r * 0.45, P[k][1] + ny * lado * r * 0.45
        rr = max(1.1, r * 0.5)
        C.pieza(C.elipse(x, y, rr + 0.5, rr + 0.3) & m, C.color(C.I_esfera(x - 0.5, y - 0.5, rr + 0.5, rr + 0.3, spec=0.3) * 0.5 + 0.5, ramp, dither=0))
        C.pieza(C.elipse(x + 0.3, y + 0.3, rr * 0.55, rr * 0.5) & m, plano_color(C, ramp[7]))
    return m


def ojo_volador(presumido=False):
    C = Comp(128, 96)
    cx, cy = 64, 44
    tinte = "#d0508e" if presumido else None
    # ---- alas, por detrás del globo; la del lado de la sombra algo más oscura
    for d, f in ((-1, 1.0), (1, 0.86)):
        ala(C, d, MEMB, f, tinte)
    # ---- tentáculos que cuelgan por debajo, nacidos bajo el globo
    for pts, r0, lado in [([(53, 58), (50, 69), (54, 78), (50, 87), (46, 90)], 3.8, 1),
                          ([(64, 62), (65, 73), (62, 82), (65, 92)], 4.2, -1),
                          ([(75, 58), (79, 69), (75, 79), (79, 87), (83, 88)], 3.8, -1)]:
        tentaculo(C, pts, r0, CARNE, lado)
    # ---- el globo de carne: una sola masa casi esférica, algo achatada por debajo
    g_m = C.poly(curva([(cx, cy - 24), (cx + 18, cy - 18), (cx + 25, cy), (cx + 19, cy + 17), (cx, cy + 23), (cx - 19, cy + 17), (cx - 25, cy), (cx - 18, cy - 18)], 8))
    I = np.clip(C.I_esfera(cx - 2, cy - 2, 26, 25, spec=0.3, brillo=10) * 0.8 + C.I_borde(g_m) * 0.25, 0, 1)
    C.pieza(g_m, C.color(I, CARNE), perfil=CARNE[9])
    if presumido: C.tinte(g_m & (I < 0.45), "#b0407a", 0.22)
    # patas de gallo en las comisuras: surcos cortos que se abren, con su labio de luz
    for d in (-1, 1):
        for a0, L in ((-0.45, 5), (0.0, 6), (0.45, 5)):
            x0, y0 = cx + d * 21, cy + 1
            pts = [(x0, y0), (x0 + d * math.cos(a0) * L * 0.5, y0 + math.sin(a0) * L * 0.5 + 0.5), (x0 + d * math.cos(a0) * L, y0 + math.sin(a0) * L)]
            C.trazo(pts, CARNE[7], solo=g_m); C.trazo([(x, y + 1) for x, y in pts[1:]], CARNE[3], solo=g_m)
    # poros: hoyos pequeños con el labio claro abajo a la derecha, en la parte baja del globo
    for x, y in [(50, 63), (57, 65), (72, 64), (79, 61), (45, 58), (84, 57), (68, 66), (60, 67)]:
        if g_m[y, x] and g_m[y + 1, x + 1]: C.px([(x, y)], CARNE[7]); C.px([(x + 1, y + 1)], CARNE[3])
    ex, ey = cx, cy + 1
    # ---- el globo blanco: esfera húmeda, más oscura bajo el párpado
    esc = C.elipse(ex, ey, 19, 15)
    Ie = C.I_esfera(ex - 2, ey - 1, 20, 17, spec=0.35, brillo=16)
    Ie = Ie * np.clip(0.5 + (C.yy - (ey - 15)) / 11, 0.5, 1.0)              # sombra del párpado de arriba
    C.pieza(esc, C.color(np.clip(Ie, 0, 1), ESCLERA, dither=0.25))
    # venas rojas que nacen del borde y se ramifican hacia el iris (oscuras por dentro, rosadas por fuera)
    for pts in [[(46, 40), (50, 41), (52, 39), (54, 40)], [(50, 41), (52, 44)], [(47, 49), (51, 48), (53, 50)], [(82, 41), (78, 42), (76, 40)], [(78, 42), (76, 45)], [(81, 50), (77, 49), (75, 51)], [(59, 57), (60, 54)], [(70, 57), (69, 54)]]:
        C.trazo([(x, y + 1) for x, y in pts], "#e4a4a4", solo=esc); C.trazo(pts, VENA, solo=esc)
    # ---- el iris: anillo oscuro por fuera, fibras radiales, más claro hacia la pupila
    ix, iy, ir = ex + 1, ey + 1, 10.5
    di = np.hypot(C.xx - ix, C.yy - iy) / ir
    ang = np.arctan2(C.yy - iy, C.xx - ix)
    fib = 0.5 + 0.5 * np.sin(ang * 22 + np.sin(ang * 5) * 1.6)
    v = (1 - di) * 0.75 + fib * 0.25 - 0.15 * np.clip((iy - C.yy) / ir, -1, 1)
    v = np.where(di > 0.84, 0.05, v)
    k = len(IRIS)
    idx = np.clip(np.round((1 - np.clip(v, 0, 1)) * (k - 1) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - .5) * 0.5), 0, k - 1).astype(int)
    iris = C.elipse(ix, iy, ir, ir) & esc
    C.pieza(iris, np.array([rgb(c) for c in IRIS])[idx].astype(np.uint8))
    C.oscurece(iris & (C.yy < iy - ir * 0.45), 0.8)                          # el párpado también le quita luz al iris
    # pupila rasgada en forma de huso, con un ribete pardo que la separa del iris
    C.pieza(C.poly(curva([(ix, iy - 9.4), (ix + 2.9, iy), (ix, iy + 9.4), (ix - 2.9, iy)], 6)) & iris, plano_color(C, "#4a2a0c"))
    C.pieza(C.poly(curva([(ix, iy - 8.6), (ix + 2, iy), (ix, iy + 8.6), (ix - 2, iy)], 6)) & iris, plano_color(C, "#0c0608"))
    # brillos: uno grande arriba a la izquierda, fuera de la pupila, y un reflejo pequeño abajo a la derecha
    C.pieza(C.elipse(ix - 6, iy - 4.5, 2, 1.6), plano_color(C, "#ffffff"))
    C.px([(ix - 7.5, iy - 2), (ix + 5, iy + 6), (ix + 6, iy + 5)], "#fff0c8")
    # ---- párpado de arriba: un pliegue grueso de carne montado sobre el globo, con su canto húmedo
    sup = C.poly(curva([(41, 40), (45, 31), (55, 25.5), (64, 24.6), (73, 25.5), (83, 31), (87, 40), (83, 37.4), (75, 33.4), (64, 31.8), (53, 33.4), (45, 37.4)], 8))
    I = C.I_esfera(cx - 5, 31, 25, 9, spec=0.4)
    C.pieza(sup, C.color(I, CARNE), perfil=CARNE[9])
    if presumido:                                                           # sombra de ojos rosada con un brillo nacarado
        C.tinte(sup, "#d0508e", 0.42); C.trazo([(51, 28.5), (57, 26.6), (63, 26.2)], "#ffd8ec", solo=sup)
    else:
        C.trazo([(51, 28.5), (57, 26.6), (63, 26.2)], CARNE[1], solo=sup)
    canto = [(45, 37.6), (53, 33.6), (64, 32), (75, 33.6), (83, 37.6)]
    C.trazo([(x, y + 1) for x, y in canto[1:-1]], "#5a3440", solo=esc)        # sombra que el canto echa sobre el ojo
    # ---- párpado de abajo: más fino, con el borde rosado y mojado
    inf = C.poly(curva([(45, 50), (53, 56.4), (64, 58.6), (75, 56.4), (83, 50), (80, 55), (64, 62), (48, 55)], 8))
    C.pieza(inf, C.color(C.I_esfera(cx - 3, 55, 22, 8, spec=0.3), CARNE), perfil=CARNE[8])
    C.trazo([(47, 51.5), (54, 55.6), (64, 57.4), (74, 55.6), (81, 51.5)], "#ec9aa2", solo=inf | esc)
    C.px([(54, 56), (55, 56.4)], "#fff0f0")                                   # brillo del borde húmedo
    if presumido:
        _presumido(C)
    return C


PEST = tonos(["#c888c0", "#8e4a86", "#62285c", "#421640", "#2a0c28"], 7)


def _pestana(C, base, ang, L, giro, r0):
    """Una pestaña larga: sale gruesa del párpado, se afina despacio y se riza; tubo con luz en el lomo."""
    pts = [base]; a = ang
    for k in range(6):
        a += giro * (k + 1) / 21                                            # se riza más hacia la punta
        x, y = pts[-1]; pts.append((x + math.cos(a) * L / 6, y + math.sin(a) * L / 6))
    P = curva(pts, 4, cerrada=False)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k, (p, q) in enumerate(zip(P, P[1:])):
        r = r0 * (1 - k / len(P)) ** 0.6 + 0.45
        mm = C.capsula(p, q, r, r); Ii = C.I_cil(p, q, r + 0.3, spec=0.5)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
    C.pieza(m, C.color(I, PEST, dither=0), perfil=PEST[6])
    return m


def _estrella(C, x, y, s):
    """Destello de cuatro puntas con lados cóncavos y núcleo blanco."""
    ang = np.arctan2(C.yy - y, C.xx - x); r = np.hypot(C.xx - x, C.yy - y)
    lim = s * (0.28 + 0.72 * np.abs(np.cos(2 * ang)) ** 6)
    m = r <= lim
    C.pieza(m, C.color(np.clip(1.05 - r / (s * 0.9), 0, 1), ROSA, dither=0))
    C.px([(x, y)], "#ffffff")


def _presumido(C):
    # raya del párpado: banda oscura y gruesa a lo largo del canto, de la que nacen las pestañas
    raya = np.zeros((C.h, C.w), bool)
    canto = [(44, 38), (49, 35), (56, 32.6), (64, 31.8), (72, 32.6), (79, 35), (84, 38)]
    for p_, q_ in zip(canto, canto[1:]): raya |= C.capsula(p_, q_, 1.5, 1.5)
    C.pieza(raya, C.color(C.I_cil((44, 30), (84, 30), 6) * 0.5, PEST, dither=0), perfil=PEST[6])
    # pestañas largas que salen del canto hacia fuera y se rizan hacia arriba en la punta; las de las comisuras, más
    for (x, y, t) in [(46, 37, -1.0), (54, 33.4, -0.45), (74, 33.4, 0.45), (82, 37, 1.0)]:
        _pestana(C, (x, y - 0.5), -math.pi / 2 + t * 1.3, 23 - abs(t) * 1.5, -1.8 * t, 2.0)
    _pestana(C, (64, 31.3), -math.pi / 2 - 0.12, 14, -0.5, 1.7)             # la del centro, corta y ladeada
    # dos pestañas cortas en las comisuras de abajo
    for (x, y, a, g) in [(49, 54, math.pi * 0.78, -0.4), (79, 54, math.pi * 0.22, 0.4)]:
        _pestana(C, (x, y), a, 7, g, 0.8)
    # una lágrima que cae por el lado de la sombra (las dunas le hacen llorar), con su rastro mojado
    C.trazo([(77, 58), (78, 60)], "#d8f4ff")
    lx, ly = 79, 64
    gota = C.poly(curva([(lx, ly - 5), (lx + 3, ly + 1), (lx + 2, ly + 4.4), (lx - 2, ly + 4.4), (lx - 3, ly + 1)], 6))
    C.pieza(gota, C.color(C.I_esfera(lx - 1, ly + 1, 3.4, 4.6, spec=0.9) * 0.6 + 0.38, tonos(["#ffffff", "#d8f4ff", "#9bdcff", "#58a4dc", "#2f6aa8"], 6), dither=0), perfil="#2f6aa8")
    C.px([(lx - 1, ly), (lx - 1, ly + 1)], "#ffffff")
    # destellos de coqueteo alrededor
    for x, y, s in [(14, 64, 5), (114, 58, 5), (34, 6, 3.6), (100, 86, 3.6)]:
        _estrella(C, x, y, s)


def ojo_base(): return ojo_volador(False)
def ojo_presumido(): return ojo_volador(True)


GUIONES = {"B_OJO": ojo_base, "V_OJO_PRESUMIDO": ojo_presumido}
