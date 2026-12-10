# Familia del topo autómata: B_TOPO (uno, 128x100) y V_TOPOS (la cuadrilla de tres, 128x100).
# Topo de latón con taladro en el morro, engranaje en el costado y gafas de minero, que asoma de un montón de tierra.
# Pistas que tienen que leerse: latón y engranajes (autómata), taladro (cava) y la tierra de la que sale (va por abajo).
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, HIERRO, CUERO, union_I
from villanos_hd import curva, plano_color

LATON = tonos(["#fff6d2", "#f6d67e", "#dcaa4a", "#b07c2c", "#82561c", "#583612", "#30200a"], 10)
TIERRA = tonos(["#c09a68", "#9a7448", "#76552f", "#563c20", "#3a2814", "#22160a"], 9)
GUIJA = tonos(["#c8c2cc", "#9a94a2", "#6e6878", "#4a4552", "#2c2832"], 6)
HUMO = tonos(["#e4e0ec", "#b8b2c8", "#8a84a0", "#625c7a", "#423e58"], 6)
ACERO = tonos(["#eef0f8", "#b8bccc", "#868aa0", "#5c6076", "#3c3f52", "#24263a", "#121320"], 10)


def esfera(C, x, y, rx, ry, ramp, perfil=None, spec=0.4, f=1.0, dither=0.15):
    m = C.elipse(x, y, rx, ry)
    C.pieza(m, C.color(np.clip(C.I_esfera(x - rx * 0.2, y - ry * 0.25, rx, ry, spec=spec) * f, 0, 1), ramp, dither=dither), perfil=perfil)
    return m


def remache(C, x, y, r, ramp=LATON, f=1.0):
    """Remache: cúpula pequeña. A tamaño de 2-3 px se pinta a mano: brillo arriba a la izquierda, sombra abajo a la derecha."""
    if r >= 1.9:
        m = C.elipse(x, y, r, r * 0.9)
        C.pieza(m, C.color(np.clip(C.I_esfera(x - r * 0.3, y - r * 0.3, r * 1.1, r, spec=0.9) * 0.8 * f + 0.22, 0, 1), ramp, dither=0), perfil=ramp[-4])
        return
    x0, y0 = int(round(x)), int(round(y)); n = len(ramp)
    k = lambda i: ramp[min(n - 1, int(i + (1 - f) * 6))]
    C.px([(x0 - 1, y0 - 1)], k(0)); C.px([(x0, y0 - 1), (x0 - 1, y0)], k(n * 0.3)); C.px([(x0, y0)], k(n * 0.55))
    if 0 <= y0 + 1 < C.h and 0 <= x0 + 1 < C.w and C.dueno[y0 + 1, x0 + 1] >= 0: C.rgb[y0 + 1, x0 + 1] = (C.rgb[y0 + 1, x0 + 1] * 0.7).astype(np.uint8)


def terron(C, x, y, r, rnd, f=1.0):
    """Terrón de tierra: bola aplastada e irregular con su luz arriba a la izquierda y una miga clara."""
    pts = [(x + math.cos(a) * r * (1.25 + rnd.uniform(-0.2, 0.2)), y + math.sin(a) * r * (0.85 + rnd.uniform(-0.15, 0.15)))
           for a in np.linspace(0, 2 * math.pi, 6, endpoint=False) + rnd.uniform(0, 1)]
    m = C.poly(curva(pts, 5))
    if not m.any(): return m
    I = C.I_esfera(x - r * 0.3, y - r * 0.4, r * 1.3, r, spec=0.05) * 0.8 + C.I_borde(m, spec=0.05) * 0.25
    C.pieza(m, C.color(np.clip(I * f, 0, 1), TIERRA, dither=0.3), perfil=TIERRA[8])
    if r > 2.2: C.px([(x - r * 0.5, y - r * 0.4)], TIERRA[0])
    return m


def guija(C, x, y, r, f=1.0):
    return esfera(C, x, y, r * 1.3, r, GUIJA, perfil=GUIJA[5], spec=0.35, f=f, dither=0.1)


def montecillo(C, masas, f=1.0, suelo=None):
    """Tierra removida: varias masas redondas que se solapan, cada una con su luz; más oscura abajo, donde toca el suelo."""
    m, I = union_I(C, masas, spec=0.04, mezcla=0.4)
    if suelo is not None: I = I * np.clip(1.06 - np.clip((C.yy - suelo) / 10, 0, 1) * 0.4, 0, 1)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), TIERRA, dither=0.4), perfil=TIERRA[8])
    return m


def topo(C, cx=64, base=92, e=1.0, semilla=18, f=1.0, humo=True, abolladura=True):
    """El topo de latón en coordenadas de diseño (128x100, suelo en y=92); cx/base/e lo colocan y lo escalan."""
    rnd = random.Random(semilla)
    X = lambda x: cx + (x - 64) * e
    Y = lambda y: base + (y - 92) * e
    P = lambda x, y: (X(x), Y(y))
    PS = lambda pts: [P(x, y) for x, y in pts]
    s = lambda r: r * e

    # ---- tierra de atrás: el montón del que sale, con su borde de terrones
    M = lambda lst: [(X(x), Y(y), s(rx), s(ry)) for x, y, rx, ry in lst]
    fondo = montecillo(C, M([(14, 91, 9, 6), (26, 83, 12, 8), (42, 76, 13, 8), (64, 74, 22, 9), (88, 75, 14, 8), (104, 80, 13, 9), (116, 88, 8, 7)]), f * 0.88, suelo=Y(86))
    for x, y, r in [(22, 76, 3.2), (34, 70, 2.6), (102, 72, 3), (116, 81, 2.4)]:
        terron(C, X(x), Y(y), s(r), rnd, f * 0.85)

    # ---- la chimenea, que nace dentro del lomo: tubo con reborde y humo que sale de dentro
    if humo:
        for k, (x, y, r) in enumerate([(84, 18.5, 3.4), (87, 12, 4.2), (84, 5.5, 3.2), (91, 4, 2.4)]):
            esfera(C, X(x), Y(y), s(r * 1.1), s(r), HUMO, perfil=None, spec=0.0, f=f * (1 - k * 0.06), dither=0.4)
    a, b = P(82, 34), P(83, 21)
    C.pieza(C.capsula(a, b, s(3.2)), C.color(C.I_cil(a, b, s(3.2), spec=0.6) * f, LATON), perfil=LATON[9])
    boca = C.elipse(X(83), Y(21), s(4.4), s(1.8))
    C.pieza(boca, C.color(C.I_esfera(X(82), Y(20), s(4.4), s(2.4), spec=0.7) * f, LATON, dither=0), perfil=LATON[9])
    C.pieza(C.elipse(X(83), Y(20.8), s(2.8), s(0.9)), plano_color(C, "#1a120c"))
    C.pieza(C.elipse(X(82.5), Y(29), s(4.2), s(1.4)), C.color(C.I_esfera(X(82), Y(28.5), s(4.2), s(1.4), spec=0.7) * f, LATON, dither=0), perfil=LATON[9])

    # ---- el cuerpo: lomo de placas de latón solapadas, como un armadillo; la de delante tapa a la de detrás
    cuerpo = C.poly(curva(PS([(34, 86), (32, 66), (38, 48), (52, 36), (70, 31), (86, 33), (100, 42), (110, 57), (114, 74), (113, 88), (70, 90)]), 10))
    cyb, ryb = Y(60), s(30)
    def I_lomo():
        I = C.I_esfera(X(64), Y(58), s(44), s(34), spec=0.55, brillo=14)
        I = I + 0.12 * np.clip((C.yy - Y(70)) / s(16), 0, 1)                       # luz rebotada de la tierra
        return np.clip(I * f, 0, 1)
    costuras = [96, 80, 62]                                                         # de atrás hacia delante
    sx = lambda x0, yv: X(x0) - s(10) * np.sqrt(np.clip(1 - ((yv - cyb) / ryb) ** 2, 0, 1))
    placas = [cuerpo]
    for x0 in costuras: placas.append(cuerpo & (C.xx < sx(x0, C.yy)))
    for k, pm in enumerate(placas):
        col = C.color(I_lomo(), LATON, dither=0.3)
        C.pieza(pm, col, perfil=LATON[9])
        if k == 0: continue
        # canto enrollado: franja clara justo dentro del borde (chapa con grosor) y sombra sobre la placa de atrás
        x0 = costuras[k - 1]
        dist = sx(x0, C.yy) - C.xx
        lab = pm & (dist >= s(1.0)) & (dist < s(2.6))
        C.rgb[lab & (C.yy < Y(72))] = rgb(LATON[1 if k < 3 else 2])
        C.rgb[lab & (C.yy >= Y(72))] = rgb(LATON[4])
        detras = placas[k - 1] & ~pm & (dist > -s(3.4)) & (dist <= 0)
        C.oscurece(detras, 0.74)
        C.oscurece(detras & (dist > -s(1.7)), 0.84)
    # remaches a lo largo de cada costura, siguiendo la curva (separación desigual)
    for x0 in costuras:
        for yv in (40, 49, 58, 68, 77):
            yy = Y(yv + rnd.uniform(-1, 1))
            xx = float(sx(x0, yy)) - s(3.4)
            if cuerpo[int(min(C.h - 1, max(0, yy))), int(min(C.w - 1, max(0, xx)))]: remache(C, xx, yy, s(1.6), f=f)
    # una abolladura con su luz en el borde de abajo
    if abolladura:
        ab = C.elipse(X(92), Y(64), s(4), s(3))
        C.oscurece(ab & cuerpo & (C.yy < Y(64) + s(1)), 0.74)
        C.trazo(PS([(89, 66.5), (92, 67.2), (95, 66)]), LATON[1], solo=cuerpo)

    # ---- el engranaje: hueco con reborde en el costado y la rueda dentada girando dentro
    gx, gy = X(78), Y(62)
    rec = C.elipse(gx, gy, s(13.5), s(13.5))
    reb = rec & ~C.elipse(gx + s(0.5), gy + s(0.5), s(11.6), s(11.6))
    d = np.sqrt((C.xx - gx) ** 2 + (C.yy - gy) ** 2) + 1e-6
    t = np.clip((d - s(12.5)) / s(1.4), -1, 1)                                       # rosco: normal hacia fuera del anillo
    Ir = C._I((C.xx - gx) / d * t - 0.1, (C.yy - gy) / d * t, np.sqrt(np.clip(1 - t * t * 0.85, 0, 1)), spec=0.7, brillo=16)
    C.pieza(rec, plano_color(C, "#1e140c"))
    fondo_hueco = C.elipse(gx, gy, s(12), s(12))
    C.tinte(fondo_hueco & (C.xx + C.yy > gx + gy + s(4)), "#6a3c14", 0.35)       # brillo de bronce de la maquinaria de dentro
    C.pieza(reb, C.color(Ir * f, LATON, dither=0.1), perfil=LATON[9])
    giro = rnd.uniform(0, 0.6)
    rueda = C.elipse(gx, gy, s(8.6), s(8.6))
    for k in range(10):
        ang = giro + k * 2 * math.pi / 10
        pol = [(gx + math.cos(ang + da) * rd, gy + math.sin(ang + da) * rd) for da, rd in [(-0.3, s(8)), (-0.17, s(10.8)), (0.17, s(10.8)), (0.3, s(8))]]
        rueda |= C.poly(pol)
    Ig = C.I_borde(rueda, R=s(2.4), spec=0.6) * 0.55 + C.I_esfera(gx - s(2), gy - s(2), s(14), s(14), spec=0.5) * 0.5
    C.pieza(rueda, C.color(np.clip(Ig * f, 0, 1), HIERRO, dither=0.2), perfil=HIERRO[9])
    # radios: entre ellos, huecos con la sombra arriba a la izquierda y el canto de abajo iluminado
    ang_r = np.arctan2(C.yy - gy, C.xx - gx) - giro
    radio = (np.abs(((ang_r * 5 / (2 * math.pi)) % 1) - 0.5) < 0.17)
    hueco = (d > s(3.9)) & (d < s(6.4)) & radio
    if hueco.any():
        C.pieza(hueco, plano_color(C, "#120c0a"))
        lab = hueco & ~ndimage.binary_erosion(hueco) & (C.xx + C.yy > gx + gy)
        C.rgb[lab] = rgb(HIERRO[4])
    C.trazo([(gx - s(6.4), gy - s(4)), (gx - s(4), gy - s(6.6))], HIERRO[0], solo=rueda)
    esfera(C, gx, gy, s(3.4), s(3.4), HIERRO, perfil=HIERRO[9], spec=0.8, f=f, dither=0)
    esfera(C, gx - s(0.3), gy - s(0.3), s(1.5), s(1.5), LATON, perfil=LATON[9], spec=0.9, f=f, dither=0)

    # ---- la tierra de delante: tapa el borde de abajo del cuerpo, que se hunde en ella
    delante = montecillo(C, M([(12, 95, 7, 4.5), (23, 91.5, 9, 6), (37, 87.5, 10, 7), (51, 84.5, 11.5, 8), (66, 83, 12, 8.5), (82, 83.5, 11, 8),
                               (96, 86, 10, 7), (108, 90.5, 9, 6), (118, 95, 6, 4), (64, 96, 56, 4.4)]), f, suelo=Y(88))
    sobre = (C.dueno >= 0) & ~delante & ndimage.binary_dilation(delante, iterations=max(1, int(round(s(3))))) & (C.yy < Y(86))
    C.oscurece(sobre, 0.78)                                                         # el latón se oscurece donde entra en la tierra
    # la corona de terrones del borde: más gordos arriba, se apilan y se tapan unos a otros
    for x, y, r in [(100, 79, 3.4), (96, 81.5, 2.2), (78, 77.5, 4.2), (84, 80, 2.6), (72, 80.5, 2.4), (52, 78.5, 3.2), (57, 81, 2),
                    (113, 85, 2.6), (64, 89, 1.8), (88, 91, 2.4), (36, 90, 2)]:
        terron(C, X(x + rnd.uniform(-0.8, 0.8)), Y(y + rnd.uniform(-0.5, 0.5)), s(r), rnd, f)
    for x, y, r in [(70, 90, 2.2), (104, 94, 1.8), (46, 96, 1.7)]:
        guija(C, X(x), Y(y), s(r), f)

    # ---- la pala de atrás: asoma junto a la de delante, más oscura, con las garras metidas en la tierra
    a, b = P(52, 74), P(50, 80)
    C.pieza(C.capsula(a, b, s(3.8), s(3.4)), C.color(C.I_cil(a, b, s(3.8), spec=0.5) * 0.75 * f, LATON), perfil=LATON[9])
    pal2 = C.elipse(X(50), Y(81), s(6.6), s(3.8), rot=-0.2)
    C.pieza(pal2, C.color(C.I_esfera(X(48), Y(80), s(6.6), s(3.8), spec=0.6) * 0.75 * f, ACERO), perfil=ACERO[9])
    for (a, mid, b, r) in [((45, 82), (43, 84.5), (43, 87), 2.0), ((49, 83.5), (48, 86), (48.5, 88.5), 2.1), ((53, 83), (53.5, 85.5), (54.5, 87.5), 1.9)]:
        for (p, q, r0, r1) in [(a, mid, r, r * 0.85), (mid, b, r * 0.85, r * 0.4)]:
            C.pieza(C.capsula(P(*p), P(*q), s(r0), s(r1)), C.color(C.I_cil(P(*p), P(*q), s(r0), spec=0.8) * 0.75 * f, ACERO, dither=0), perfil=ACERO[9])

    # ---- el brazo de delante: nace bajo la cabeza, cilindro de latón con perno en el codo
    a, b = P(42, 70), P(30, 80)
    brazo = C.capsula(a, b, s(5), s(4.2))
    C.pieza(brazo, C.color(C.I_cil(a, b, s(5), spec=0.55) * f, LATON), perfil=LATON[9])
    C.trazo([P(39, 69), P(29, 77)], LATON[1], solo=brazo)
    remache(C, X(35), Y(75.5), s(2.2), f=f)
    # la pala de delante, escarbando: palma ancha de acero y cuatro garras gruesas y curvas que se clavan en la tierra
    palma = C.elipse(X(26), Y(83), s(9), s(5), rot=-0.3)
    C.pieza(palma, C.color(C.I_esfera(X(23.5), Y(81), s(9), s(5), spec=0.6) * f, ACERO), perfil=ACERO[9])
    C.trazo(PS([(19, 82), (25, 79), (31, 79)]), ACERO[1], solo=palma)
    garras = [((17, 85), (14, 88.5), (13.5, 92), 2.5), ((21, 87), (19, 90.5), (19, 94), 2.7), ((26, 87.5), (25.5, 91), (26.5, 94.5), 2.7), ((31, 86), (32, 89.5), (34, 92.5), 2.4)]
    for (a, mid, b, r) in garras:
        for (p, q, r0, r1) in [(a, mid, r, r * 0.85), (mid, b, r * 0.85, r * 0.35)]:
            C.pieza(C.capsula(P(*p), P(*q), s(r0), s(r1)), C.color(C.I_cil(P(*p), P(*q), s(r0), spec=0.8) * f, ACERO, dither=0), perfil=ACERO[9])
        C.px([P(a[0] - 0.8, a[1] - 0.4), P(mid[0] - 0.8, mid[1] - 0.3)], ACERO[0])           # brillo del nudillo y de la uña
    remache(C, X(27), Y(82), s(1.5), ACERO, f=f)
    for x, y, r in [(17, 94, 2.4), (28, 95, 2.2), (36, 93, 1.8)]:                         # la tierra tapa las puntas
        terron(C, X(x), Y(y), s(r), rnd, f)

    # ---- el collar entre el cuerpo y la cabeza: aro de hierro con remaches
    col_m = C.elipse(X(48), Y(57), s(6), s(16), rot=0.12)
    C.pieza(col_m, C.color(np.clip(C.I_esfera(X(45), Y(53), s(7), s(17), spec=0.8, brillo=16) * 1.1 * f, 0, 1), HIERRO), perfil=HIERRO[9])
    for yv in (46, 56, 66):
        remache(C, X(47 + abs(yv - 56) * 0.12), Y(yv), s(1.5), HIERRO, f=f)

    # ---- la cabeza: cráneo redondo que se afila en el morro
    cab = C.poly(curva(PS([(48, 43), (38, 40), (28, 44), (21, 52), (17, 59), (20, 66), (30, 70), (42, 70), (50, 63)]), 10))
    Ic = C.I_esfera(X(34), Y(54), s(20), s(17), spec=0.6, brillo=14) * 0.6 + C.I_borde(cab, spec=0.3) * 0.5
    Ic = Ic + 0.1 * np.clip((C.yy - Y(64)) / s(8), 0, 1)
    C.pieza(cab, C.color(np.clip(Ic * f, 0, 1), LATON, dither=0.3), perfil=LATON[9])
    # una placa de la frente con su canto, remachada
    fr = C.poly(curva(PS([(30, 43.5), (40, 41), (47, 44), (44, 46), (36, 46)]), 6)) & cab
    C.pieza(fr, C.color(C.I_esfera(X(36), Y(42), s(10), s(4), spec=0.7) * f, LATON, dither=0.1), perfil=LATON[9])
    # boca: una ranura bajo el morro, el labio de abajo con luz y dos incisivos de marfil
    C.trazo(PS([(20, 65), (25, 66.6), (31, 67.4), (37, 67.6)]), "#2a1606", solo=cab)
    C.trazo(PS([(21, 66), (26, 67.6), (36, 68.6)]), LATON[2], solo=cab)
    for x in (22.5, 26):
        dn = C.poly(PS([(x - 1.2, 65.6), (x + 1.2, 66.0), (x + 0.9, 69.6), (x - 0.8, 69.4)]))
        C.pieza(dn, C.color(C.I_borde(dn, spec=0.6) * f, tonos(["#fffaf0", "#e8dcc4", "#b0a080", "#6a5a40"], 5), dither=0), perfil="#4a3a26")
    remache(C, X(40), Y(66.5), s(1.6), f=f)                                          # bisagra de la quijada

    # ---- el taladro: mandril de hierro con remaches y una broca cónica con estrías en espiral
    ch = C.elipse(X(20), Y(59.5), s(3.6), s(7.8), rot=-0.06)
    C.pieza(ch, C.color(np.clip(C.I_esfera(X(18.5), Y(56.5), s(3.8), s(8), spec=0.8, brillo=16) * 1.1 * f, 0, 1), HIERRO), perfil=HIERRO[9])
    for yv in (55.5, 63.5): remache(C, X(19.4), Y(yv), s(1.1), HIERRO, f=f)
    T, B = np.array(P(2.5, 57.5)), np.array(P(18, 59.5))
    ax = (T - B) / np.linalg.norm(T - B); L = np.linalg.norm(T - B); pxv, pyv = -ax[1], ax[0]
    along = (C.xx - B[0]) * ax[0] + (C.yy - B[1]) * ax[1]
    u = np.clip(along / L, 0, 1)                                                     # 0 en la base, 1 en la punta
    v = (C.xx - B[0]) * pxv + (C.yy - B[1]) * pyv
    rr = s(7) * (1 - u) ** 0.85 + s(0.4)
    broca = (np.abs(v) <= rr) & (along >= -s(0.5)) & (along <= L)
    tt = np.clip(v / rr, -1, 1)
    hel = (u * L / s(4.4) - tt * 0.8) % 1                                            # estrías en espiral, como una rosca
    I0 = C._I(tt * pxv + 0.3 * ax[0], tt * pyv + 0.3 * ax[1], np.sqrt(np.clip(1 - tt * tt, 0.02, 1)), spec=0.9, brillo=18)
    filo = np.clip(1 - hel / 0.5, 0, 1)                                              # cada filo: sube de la estría a la arista
    Ib = I0 * (0.62 + 0.55 * filo)
    C.pieza(broca, C.color(np.clip(Ib * f, 0, 1), ACERO, dither=0.1), perfil=ACERO[9])
    C.rgb[broca & (hel > 0.9)] = rgb(ACERO[8])                                         # el fondo de la estría
    C.rgb[broca & (hel < 0.12) & (tt < 0.2)] = rgb(ACERO[0])                          # la arista viva, con luz
    C.px([P(3, 57.5)], ACERO[0])

    # ---- las gafas de minero: correa de cuero alrededor de la cabeza y dos lentes de ámbar con aro y párpado de chapa
    for (p, q) in [((36, 46), (48, 48))]:
        cor = C.capsula(P(*p), P(*q), s(2.2)) & cab
        C.pieza(cor, C.color(C.I_cil(P(*p), P(*q), s(2.2), spec=0.3) * f, CUERO, dither=0), perfil=CUERO[5])
        for k in range(3): C.px([P(39 + k * 3, 46.2 + k * 0.6)], CUERO[0])
    for (ex, ey, r, ff) in [(26, 49, 4.0, 0.82), (37, 51, 5.4, 1.0)]:
        aro = C.elipse(X(ex), Y(ey), s(r + 1.8), s(r + 1.6))
        dd = np.sqrt((C.xx - X(ex)) ** 2 + (C.yy - Y(ey)) ** 2) + 1e-6
        t2 = np.clip((dd - s(r + 0.7)) / s(1.4), -1, 1)
        Ia = C._I((C.xx - X(ex)) / dd * t2, (C.yy - Y(ey)) / dd * t2, np.sqrt(np.clip(1 - t2 * t2 * 0.85, 0, 1)), spec=0.8, brillo=16)
        C.pieza(aro, C.color(Ia * f * ff, HIERRO, dither=0.1), perfil=HIERRO[9])
        lente = C.elipse(X(ex), Y(ey), s(r), s(r * 0.95))
        C.pieza(lente, plano_color(C, "#1a0c06"))
        di = np.sqrt(((C.xx - X(ex) - s(0.3)) / s(r * 0.88)) ** 2 + ((C.yy - Y(ey) - s(0.4)) / s(r * 0.84)) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(["#fff2a8", "#ffcf5a", "#f29a2a", "#c8581a", "#7a2c10"]):
            col[di >= k * 0.2] = rgb(c)
        C.pieza(C.elipse(X(ex) + s(0.3), Y(ey) + s(0.4), s(r * 0.88), s(r * 0.84)), col)
        C.pieza(C.elipse(X(ex) + s(0.2), Y(ey) + s(0.6), max(0.7, s(r * 0.22)), max(1.0, s(r * 0.46))), plano_color(C, "#1a0806"))
        C.px([(X(ex) - s(r * 0.45), Y(ey) - s(r * 0.35))], "#ffffff")
        if r > 4.5: C.px([(X(ex) - s(r * 0.45) + 1, Y(ey) - s(r * 0.35))], "#fff2c0")
        # párpado: media luna de chapa con grosor, caída sobre el tercio de arriba
        lid = C.elipse(X(ex), Y(ey) - s(r * 0.55), s(r + 0.8), s(r * 0.7)) & C.elipse(X(ex), Y(ey), s(r + 0.6), s(r + 0.4))
        lid &= ~C.elipse(X(ex) + s(0.4), Y(ey) + s(r * 0.55), s(r * 1.25), s(r * 0.95))
        C.pieza(lid, C.color(C.I_esfera(X(ex) - s(1), Y(ey) - s(r * 0.8), s(r + 1), s(r * 0.8), spec=0.7) * f * ff, LATON, dither=0), perfil=LATON[9])
        C.pieza(C.elipse(X(ex - r - 1), Y(ey + 0.5), s(1.1), s(1.1)), C.color(C.I_esfera(X(ex - r - 1.3), Y(ey), s(1.1), s(1.1), spec=0.9) * f, HIERRO, dither=0))

    # ---- terrones que saltan del taladro
    for x, y, r in [(8, 40, 2.6), (14, 30, 1.8), (4, 49, 1.6), (22, 36, 1.4)]:
        terron(C, X(x), Y(y), s(r), rnd, f)
    return C


def b_topo():
    C = Comp(128, 100)
    topo(C)
    return C


def v_topos():
    """La cuadrilla: tres topos que salen juntos; los de atrás, más pequeños y algo más oscuros."""
    C = Comp(128, 100)
    # un solo terreno removido por debajo de los tres, para que salgan de la misma tierra
    montecillo(C, [(10, 80, 7, 5), (22, 82, 9, 6), (14, 89, 9, 6), (34, 86, 9, 5), (100, 75, 9, 5), (112, 77, 8, 6), (121, 83, 6, 5),
                   (110, 87, 9, 6), (96, 84, 9, 5)], 0.74, suelo=84)
    rnd = random.Random(50)
    for x, y, r in [(18, 78, 2.4), (8, 86, 2), (114, 74, 2.2), (122, 80, 1.8), (104, 86, 2)]:
        terron(C, x, y, r, rnd, 0.8)
    topo(C, cx=95, base=63, e=0.52, semilla=52, f=0.82, humo=True)
    topo(C, cx=37, base=69, e=0.56, semilla=53, f=0.88, humo=True, abolladura=False)
    topo(C, cx=66, base=94, e=0.66, semilla=54, f=1.0, humo=False)
    return C


GUIONES = {"B_TOPO": b_topo, "V_TOPOS": v_topos}
