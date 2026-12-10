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
HUESO = tonos(["#f4e2dc", "#d0aeb0", "#a07e8e", "#6e4e64", "#40263c"], 8)
UNA = tonos(["#fff4dc", "#e0cca4", "#a89070", "#6a5640", "#3a2c20"], 5)
ESCLERA = tonos(["#fffaf2", "#f4e6dc", "#e0c8c0", "#bc9a9c", "#8a6470", "#5a3a48"], 8)
IRIS = ["#fff0a0", "#f8cc4a", "#e0a028", "#b8761a", "#86500e", "#4e2c08"]
VENA = "#c8404e"
ROSA = tonos(["#ffe4f2", "#ffb4d8", "#ec7cb8", "#c04c90", "#86306a", "#521c44"], 8)


def _cola(C, pts, r0, r1, ramp, f=1.0, spec=0.25, dither=0.2, n=8, ex=1.0):
    """Tubo de una pieza a lo largo de una curva, que se estrecha de r0 a r1 (tentáculos, huesos del ala).
    Devuelve también, por píxel, la distancia recorrida a lo largo del tubo (para anillos)."""
    P = curva(pts, n, cerrada=False)
    Ls = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])])])
    T = (Ls / max(Ls[-1], 1e-6)) ** ex                                          # se afina según lo recorrido
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); S = np.zeros((C.h, C.w))
    s = 0.0
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = r0 + (r1 - r0) * T[k]; rb = r0 + (r1 - r0) * T[k + 1]
        mm = C.capsula(a, b, ra, rb)
        Ii = C.I_cil(a, b, max(ra, rb), spec=spec)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; S[nuevo] = s; m |= mm
        s += math.hypot(b[0] - a[0], b[1] - a[1])
    return m, C.color(np.clip(I * f, 0, 1), ramp, dither=dither), P, S


def _hueso(C, pts, r0, r1, f, spec=0.4):
    """Hueso del ala: cilindro claro con brillo en el lomo."""
    m, _, P, _ = _cola(C, pts, r0, r1, HUESO, f, spec=spec, dither=0)
    I = np.zeros((C.h, C.w)); mm = np.zeros((C.h, C.w), bool)
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
        k = C.capsula(a, b, r0 + 0.6) & ~mm; I[k] = C.I_cil(a, b, max(r0, 1.6), spec=spec)[k]; mm |= k
    C.pieza(m, C.color(np.clip((I * 1.12 + 0.06) * f, 0, 1), HUESO, dither=0), perfil=HUESO[6])


def _dist_seg(C, a, b):
    ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
    t = np.clip(((C.xx - ax) * dx + (C.yy - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(C.xx - ax - t * dx, C.yy - ay - t * dy)


def _arco(a, b, c, n=10):
    """Arco cuadrático de a a b, tirado hacia el punto de control c (festón de la membrana)."""
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]) for t in np.linspace(0, 1, n)]


def _esfera(C, x, y, r, ramp, f=1.0, perfil=None, spec=0.45):
    C.pieza(C.elipse(x, y, r, r * 0.95), C.color(np.clip(C.I_esfera(x - r * 0.3, y - r * 0.35, r * 1.1, r * 1.05, spec=spec) * f, 0, 1), ramp, dither=0), perfil=perfil)


def ala(C, d, ramp_m, f=1.0, tinte=None):
    """Ala de murciélago: muñón carnoso que asoma tras el globo, brazo y dedos de hueso que se afinan,
    nudillo en la muñeca con su garra, y membrana tensa con festones curvos entre dedo y dedo."""
    cx = 64
    X = lambda x: cx + d * x
    hombro, codo, muneca = (X(17), 39), (X(31), 29.5), (X(44), 13)
    puntas = [(X(62), 4), (X(62), 26), (X(53.5), 42), (X(35), 50)]
    raiz = (X(21), 48)
    # ---- membrana: borde de ataque por el brazo; borde de fuga en festones hundidos hacia la muñeca
    borde = curva([hombro, codo, muneca, puntas[0]], 8, cerrada=False)
    for p, q, prof in ((puntas[0], puntas[1], 0.17), (puntas[1], puntas[2], 0.2), (puntas[2], puntas[3], 0.2)):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        borde += _arco(p, q, (mx + (muneca[0] - mx) * prof * 2, my + (muneca[1] - my) * prof * 2))[1:]
    mx, my = (puntas[3][0] + raiz[0]) / 2, (puntas[3][1] + raiz[1]) / 2
    borde += _arco(puntas[3], raiz, (mx + (codo[0] - mx) * 0.3, my + (codo[1] - my) * 0.3))[1:]
    borde += [(X(15), 46)]
    memb = C.poly(borde)
    # ---- tensión: la membrana es más clara pegada al hueso y se hunde, más oscura, en el centro del panel
    huesos = [(muneca, p) for p in puntas] + [(hombro, codo), (codo, muneca)]
    dist = np.min([_dist_seg(C, a, b) for a, b in huesos], axis=0)
    hgt = ndimage.gaussian_filter(-np.minimum(dist, 9.0), 1.2)
    gy, gx = np.gradient(hgt)
    Idir = C._I(-gx * 1.4, -gy * 1.4, np.ones_like(gx), spec=0.05)
    ten = np.clip(dist / 8.0, 0, 1)
    I = Idir * 0.4 + (0.95 - 0.7 * ten) * 0.6
    fuga = ndimage.distance_transform_edt(memb)                            # el canto libre, fino, deja pasar algo de luz
    I = I + 0.1 * np.clip(2.5 - fuga, 0, 1) * (dist > 2.5)
    C.pieza(memb, C.color(np.clip(I * f, 0, 1), ramp_m, dither=0.18), perfil=ramp_m[8])
    if tinte: C.tinte(memb & (I < 0.5), tinte, 0.3)                       # matiz rosado en las sombras (variante)
    # arrugas de la membrana junto al cuerpo, donde se recoge: surcos con su labio claro
    for t0 in (0.35, 0.65):
        x0, y0 = hombro[0] + (codo[0] - hombro[0]) * t0, hombro[1] + (codo[1] - hombro[1]) * t0
        pts = [(x0, y0 + 3), (x0 + d * 1, y0 + 6), (x0 + d * 0.5, y0 + 9)]
        C.trazo(pts, ramp_m[7], solo=memb); C.trazo([(x + d, y + 1) for x, y in pts], ramp_m[2], solo=memb)
    # ---- dedos: cilindros que salen gruesos de la muñeca y se afinan, con un nudillo a media longitud
    for i, p in enumerate(puntas):
        L = math.hypot(p[0] - muneca[0], p[1] - muneca[1])
        nx, ny = -(p[1] - muneca[1]) / L, (p[0] - muneca[0]) / L
        arq = 1.6 * (1 if d > 0 else -1)
        mid = ((muneca[0] + p[0]) / 2 + nx * arq, (muneca[1] + p[1]) / 2 + ny * arq)
        _hueso(C, [muneca, mid, p], 2.6, 0.8, f)
        jx, jy = muneca[0] + (mid[0] - muneca[0]) * 0.8, muneca[1] + (mid[1] - muneca[1]) * 0.8
        _esfera(C, jx, jy, 2.4, HUESO, f, HUESO[7])
    # ---- brazo: hueso grueso del hombro al codo y del codo a la muñeca, con el codo abultado
    _hueso(C, [hombro, ((hombro[0] + codo[0]) / 2, (hombro[1] + codo[1]) / 2 + 0.6), codo], 3.6, 2.9, f)
    _hueso(C, [codo, ((codo[0] + muneca[0]) / 2 - d * 0.8, (codo[1] + muneca[1]) / 2), muneca], 2.9, 2.3, f)
    _esfera(C, *codo, 3.4, HUESO, f, HUESO[6])
    # ---- muñón carnoso del hombro, que asoma por detrás del globo y del que sale el brazo
    sx, sy = X(25), 38.5
    mun = C.poly(curva([(sx - 6.5, sy), (sx - d * 1, sy - 6), (sx + 6, sy - 3.5), (sx + 6.5, sy + 3), (sx + d * 1.5, sy + 6.5), (sx - 5.5, sy + 4.5)], 6))
    C.pieza(mun, C.color(np.clip(C.I_esfera(sx - 2, sy - 2, 7.5, 6.5, spec=0.2) * f, 0, 1), CARNE, dither=0.2), perfil=CARNE[9])
    # nudillo esférico en la muñeca, de donde nace la garra de arriba
    _esfera(C, *muneca, 4.0, HUESO, f, HUESO[6], spec=0.55)
    g = [(muneca[0] - d * 1.5, muneca[1] - 2.5), (muneca[0] - d * 2.5, muneca[1] - 6.5), (muneca[0] - d * 6, muneca[1] - 8.5)]
    m, col, _, _ = _cola(C, g, 2.0, 0.5, UNA, 1.0, spec=0.5, dither=0)
    C.pieza(m, col, perfil=UNA[4])
    # uñas en las puntas de los dedos: ganchos curvos con brillo
    for p in puntas[1:]:
        m, col, _, _ = _cola(C, [p, (p[0] + d * 1.6, p[1] + 2), (p[0] + d * 0.8, p[1] + 4.6)], 1.4, 0.4, UNA, 1.0, spec=0.5, dither=0)
        C.pieza(m, col, perfil=UNA[4])
    return memb | mun


def _rizo(pts, giro, r=3.2, vueltas=0.9):
    """Alarga una línea con un rizo al final: la punta se enrosca hacia el lado 'giro'."""
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1 - y0, x1 - x0)
    cxr, cyr = x1 + math.cos(a + giro * math.pi / 2) * r, y1 + math.sin(a + giro * math.pi / 2) * r
    a0 = math.atan2(y1 - cyr, x1 - cxr); out = list(pts)
    for k in range(1, 7):
        t = k / 6; rr = r * (1 - 0.45 * t)
        aa = a0 + giro * t * vueltas * 2 * math.pi
        out.append((cxr + math.cos(aa) * rr, cyr + math.sin(aa) * rr))
    return out


def tentaculo(C, pts, r0, ramp, giro):
    """Tentáculo colgante: se afina hasta una punta enroscada; anillos de arruga con su labio de luz."""
    m, col, P, S = _cola(C, _rizo(pts, giro, r=3.0, vueltas=0.8), r0, 0.5, ramp, spec=0.3, dither=0.0, n=10, ex=1.25)
    C.pieza(m, col, perfil=ramp[8])
    # arrugas a lo largo: surco oscuro y, justo encima, un filo claro; más juntas hacia la punta
    fase = np.sqrt(S + 4.0) * 2.3
    surco = m & (np.mod(fase, 1.0) < 0.2) & (S > 3)
    labio = m & (np.mod(fase, 1.0) >= 0.84) & (S > 3)
    borde = ndimage.distance_transform_edt(m) < 1.2                          # los surcos no llegan al contorno
    C.oscurece(surco & ~borde, 0.74)
    C.tinte(labio & ~borde, ramp[1], 0.35)
    return m


def ojo_volador(presumido=False):
    C = Comp(128, 96)
    cx, cy = 64, 44
    tinte = "#d0508e" if presumido else None
    # ---- alas, por detrás del globo; la del lado de la sombra algo más oscura
    alas = np.zeros((C.h, C.w), bool)
    for d, f in ((-1, 1.0), (1, 0.86)):
        alas |= ala(C, d, MEMB, f, tinte)
    # ---- tentáculos que cuelgan por debajo, nacidos bajo el globo; las puntas se enroscan
    tent = np.zeros((C.h, C.w), bool)
    for pts, r0, giro in [([(53, 58), (50, 68), (54, 77), (50, 85), (47, 89)], 4.6, 1),
                          ([(64, 62), (65, 72), (62, 80), (64, 87), (66, 90)], 5.0, -1),
                          ([(75, 58), (79, 68), (75, 77), (79, 84), (82, 88)], 4.6, -1)]:
        tent |= tentaculo(C, pts, r0, CARNE, giro)
    # ---- el globo de carne: una sola masa casi esférica, algo achatada por debajo
    g_m = C.poly(curva([(cx, cy - 24), (cx + 18, cy - 18), (cx + 25, cy), (cx + 19, cy + 17), (cx, cy + 23), (cx - 19, cy + 17), (cx - 25, cy), (cx - 18, cy - 18)], 8))
    I = np.clip(C.I_esfera(cx - 2, cy - 2, 26, 25, spec=0.3, brillo=10) * 0.8 + C.I_borde(g_m) * 0.25, 0, 1)
    C.pieza(g_m, C.color(I, CARNE), perfil=CARNE[9])
    # sombra del globo sobre lo que tiene detrás: alas junto a la raíz y arranque de los tentáculos
    dg = ndimage.distance_transform_edt(~g_m)
    lado = np.where(C.xx > cx, 1.0, 0.55)                                   # la luz viene de la izquierda
    k = np.clip(1 - (dg - 0.5) / 5.0, 0, 1) * lado
    zona = (alas | tent) & ~g_m & (dg < 6)
    C.rgb[zona] = (C.rgb[zona] * (1 - 0.42 * k[zona])[:, None]).astype(np.uint8)
    bajo = tent & ~g_m & (dg < 4)
    C.oscurece(bajo & (dg < 2), 0.72)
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
        C.tinte(sup, "#d0508e", 0.36)
        C.tinte(sup & (C.I_esfera(cx - 9, 27, 16, 5, spec=0.0) > 0.86), "#ffd0e8", 0.3)   # brillo nacarado, que sigue la curva
    else:
        C.trazo([(51, 28.5), (57, 26.6), (63, 26.2)], CARNE[1], solo=sup)
    canto = [(45, 37.6), (53, 33.6), (64, 32), (75, 33.6), (83, 37.6)]
    C.trazo([(x, y + 1) for x, y in canto[1:-1]], "#5a3440", solo=esc)        # sombra que el canto echa sobre el ojo
    # ---- párpado de abajo: un rodete de carne con su canto claro y mojado; el globo se oscurece al hundirse tras él
    top = [(44, 49.5), (53, 55.8), (64, 58.2), (75, 55.8), (84, 49.5)]
    bot = [(82, 53), (75, 59.6), (64, 63.4), (53, 59.6), (46, 53)]
    inf = C.poly(curva(top + bot, 8))
    C.oscurece(esc & ~inf & ndimage.binary_dilation(inf, iterations=2), 0.78)   # sombra bajo el globo ocular
    yt = np.interp(C.xx, [p[0] for p in top], [p[1] for p in top])
    yb = np.interp(C.xx, [p[0] for p in bot[::-1]], [p[1] for p in bot[::-1]])
    t = np.clip((C.yy - yt) / np.maximum(yb - yt, 1), 0, 1) * 2 - 1      # -1 en el canto, 1 en el pliegue de abajo
    I = C._I(np.clip((C.xx - cx) / 26, -1, 1) * 0.6, t * 0.9, np.sqrt(np.clip(1 - t * t, 0.05, 1)), spec=0.35, brillo=8)
    C.pieza(inf, C.color(I, CARNE, dither=0.2), perfil=CARNE[8])
    canto = inf & ~ndimage.shift(inf, (1, 0), order=0)                    # primera fila del rodete: el canto húmedo
    C.pieza(canto & (C.xx < 80), plano_color(C, "#f4b4b0"))
    C.pieza(canto & (C.xx >= 80), plano_color(C, "#d88a8e"))
    C.px([(55, 56), (56, 56)], "#fff4f0")                                     # brillo del borde húmedo
    # pliegue bajo el párpado (ojera): surco oscuro con el labio claro debajo
    C.trazo([(48, 57), (56, 62), (64, 64.6), (72, 62), (80, 57)], CARNE[8], solo=g_m & ~inf)
    C.trazo([(49, 59), (56, 63.6), (64, 66), (72, 63.6), (79, 59)], CARNE[3], solo=g_m & ~inf)
    if presumido:
        _presumido(C)
    return C


PEST = tonos(["#c888c0", "#8e4a86", "#62285c", "#421640", "#2a0c28"], 7)


def _pestana(C, base, ang, L, giro, r0):
    """Una pestaña: sale gruesa del borde del párpado, se afila hasta la punta y se riza; tubo con luz en el lomo."""
    pts = [base]; a = ang
    for k in range(6):
        a += giro * (k + 1) / 21                                            # se riza más hacia la punta
        x, y = pts[-1]; pts.append((x + math.cos(a) * L / 6, y + math.sin(a) * L / 6))
    P = curva(pts, 4, cerrada=False)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k, (p, q) in enumerate(zip(P, P[1:])):
        r = r0 * (1 - k / len(P)) ** 1.15 + 0.25
        mm = C.capsula(p, q, r, r); Ii = C.I_cil(p, q, max(r0, 1.2) + 0.3, spec=0.55)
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
    cx, cy = 64, 44
    # raya del párpado: banda oscura a lo largo del canto, como un perfilado
    raya = np.zeros((C.h, C.w), bool)
    canto = [(45, 37.6), (50, 35), (56, 33), (64, 32.2), (72, 33), (78, 35), (83, 37.6)]
    for p_, q_ in zip(canto, canto[1:]): raya |= C.capsula(p_, q_, 1.1, 1.1)
    C.pieza(raya, C.color(C.I_cil((44, 30), (84, 30), 6) * 0.5, PEST, dither=0), perfil=PEST[6])
    # pestañas de arriba: nacen del borde alto del párpado (donde se pliega sobre el globo), gruesas en la raíz,
    # afiladas en la punta, y se curvan hacia arriba y hacia fuera; el párpado queda a la vista
    pest = np.zeros((C.h, C.w), bool)
    borde = curva([(41.5, 39), (45, 31), (55, 25.5), (64, 24.6), (73, 25.5), (83, 31), (86.5, 39)], 10, cerrada=False)
    for t, L in ((0.05, 15), (0.19, 18), (0.35, 16), (0.5, 14), (0.65, 16), (0.81, 18), (0.95, 15)):
        x, y = borde[int(t * (len(borde) - 1))]
        u = (x - cx) / 26.0                                                 # -1 a la izquierda, 1 a la derecha
        ang = -math.pi / 2 + u * 0.75 + 0.05                                # salen hacia arriba...
        giro = 1.8 * u + 0.3                                                # ...y la punta se abre hacia fuera
        pest |= _pestana(C, (x, y + 0.8), ang, L, giro, 2.5)
    # sombra de las pestañas sobre el casquete (abajo a la derecha)
    g = C.dueno >= 0
    for (dy, dx), f in (((1, 1), 0.7), ((2, 2), 0.84)):
        sh = ndimage.shift(pest, (dy, dx), order=0) & ~pest & g & (C.yy < 40)
        C.oscurece(sh, f)
    # pestañas de abajo: una fila corta a lo largo del párpado inferior, hacia abajo y hacia fuera
    bajo = curva([(47, 53.5), (53, 59.4), (64, 63), (75, 59.4), (81, 53.5)], 10, cerrada=False)
    for t in (0.04, 0.22, 0.4, 0.6, 0.78, 0.96):
        x, y = bajo[int(t * (len(bajo) - 1))]
        u = (x - cx) / 18.0
        ang = math.pi / 2 - u * 1.35
        _pestana(C, (x, y), ang, 8.5 - abs(u) * 1.5, 1.4 * u, 1.5)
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
