# Familia del bandido de niebla (T11, en villanos_hd.py). Las variantes parten del dibujo base,
# importado y no copiado, para que hereden cualquier arreglo futuro del bandido.
import numpy as np, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import MADERA, HIERRO, union_I
from villanos_hd import bandido, curva, NIEBLA, CAPA_V

ARENA = tonos(["#fbf0d0", "#e8d2a0", "#ccae78", "#aa8a58", "#866a44", "#624c38", "#42322e", "#282024"], 10)
CRUZ = [[0, 1, 0], [1, 1, 1], [0, 1, 0]]
PX = 10 ** 6                                                                    # dueño de los píxeles sueltos de Comp.px


def piezas_de(C, ramp, minimo=0.7):
    """Índices de las piezas que están pintadas sobre todo con una rampa (así no dependo del orden del dibujo base)."""
    cols = {tuple(rgb(c)) for c in ramp}
    out = []
    for i in range(len(C.piezas)):
        vis = C.dueno == i
        if vis.sum() < 6: continue
        px = C.rgb[vis]
        if np.mean([tuple(p) in cols for p in px]) >= minimo: out.append(i)
    return out


def pieza_en(C, x, y):
    """La pieza visible en un punto."""
    return int(C.dueno[int(y), int(x)])


def insertar_antes(C, j, m, col, perfil=None):
    """Mete una pieza por debajo de la pieza j: solo se ve donde no la tapa nada de lo que va después,
    y final() le pone encima la sombra de contacto de lo que la tapa (lo que sale de debajo del poncho)."""
    sube = (C.dueno >= j) & (C.dueno < PX)
    C.dueno[sube] += 1
    C.piezas.insert(j, (m.copy(), perfil))
    libre = m & (C.dueno < j)
    C.rgb[libre] = col[libre]; C.dueno[libre] = j


def sin_tinta_suelta(C, suelto):
    """Los granos y hilos sueltos no llevan la tinta de la silueta alrededor (serían perdigones):
    solo conservan la de abajo, que hace de cara de sombra."""
    orig = C.final

    def final(sombras=True):
        img = orig(sombras)
        sil = C.dueno >= 0
        cerca = ndimage.binary_dilation(sil & ~suelto, structure=CRUZ)
        abajo = np.roll(suelto, 1, axis=0)
        quitar = ~sil & ~cerca & ~abajo & (img[..., 3] > 0)
        img[quitar] = 0
        return img
    C.final = final


def granos(C, pts, suelto=None):
    """Granos de arena de 1-2 px de forma irregular: el píxel de arriba a la izquierda con luz, el resto en sombra."""
    formas = [[(0, 0)], [(0, 0), (1, 0)], [(0, 0), (0, 1)], [(0, 0), (1, 0), (1, 1)], [(0, 0), (1, 1)], [(0, 0), (1, 0), (0, 1)]]
    for k, (x, y, f) in enumerate(pts):
        for j, (dx, dy) in enumerate(formas[f % len(formas)]):
            c = ARENA[2] if j == 0 else ARENA[5 if (dx + dy) > 1 else 4]
            C.px([(x + dx, y + dy)], c)
            if suelto is not None and 0 <= y + dy < C.h and 0 <= x + dx < C.w: suelto[int(y + dy), int(x + dx)] = True


def hoyos(C, m, pts):
    """Poros de la arena apelmazada: hueco en sombra con el labio claro abajo a la derecha."""
    for x, y, r in pts:
        h = C.elipse(x, y, r, r * 0.75) & m
        C.tinte(h, ARENA[8], 0.6)
        C.tinte(C.elipse(x + 0.7, y + 0.8, r, r * 0.75) & ~h & m, ARENA[1], 0.5)


def tubo(C, pts, r0, r1, spec=0.15, n=5):
    """Máscara e intensidad de un tubo curvo que se afina (brazo, dedo, hilo de arena)."""
    P = curva(pts, n, cerrada=False); m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        t = k / max(1, len(P) - 2); r = r0 + (r1 - r0) * t
        mm = C.capsula(a, b, r, r0 + (r1 - r0) * min(1, (k + 1) / max(1, len(P) - 2)))
        Ii = C.I_cil(a, b, max(r, 0.6), spec=spec)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
    return m, I


def hilo(C, pts, r0, suelto, corte=0.55, sem=0):
    """Hilo de arena que cae y se deshace: tubo fino que se rompe en trozos cada vez más cortos y acaba en granos."""
    P = curva(pts, 6, cerrada=False); n = len(P) - 1
    for k, (a, b) in enumerate(zip(P, P[1:])):
        t = k / n
        if t > corte and (k + sem) % 3 == 0: continue                          # huecos donde ya se rompe
        r = max(0.5, r0 * (1 - 0.75 * t))
        m = C.capsula(a, b, r)
        C.pieza(m, C.color(C.I_cil(a, b, max(r, 0.8), spec=0.2), ARENA, dither=0.1))
        if r < 0.95: suelto |= m
    x, y = P[-1]
    granos(C, [(round(x + 1), round(y + 2), sem), (round(x - 1), round(y + 4), sem + 3), (round(x + 1), round(y + 6), sem + 1)], suelto)


def puno(C, cx, cy, s, antes=None):
    """Puño cerrado visto de frente: el talón de la mano detrás (donde entra el antebrazo), lo que agarra (antes),
    los cuatro dedos como una sola masa redonda con los nudillos en arco y las yemas metidas, y el pulgar
    cerrado por encima del mango y del índice. s=1: índice a la izquierda; s=-1: espejo. La luz no se refleja."""
    X = lambda d: cx + s * d
    xs = [-3.75, -1.25, 1.25, 3.6]; rx = [1.45, 1.5, 1.4, 1.2]; top = [0.3, -0.6, 0.0, 1.0]; h = [8.0, 8.5, 7.8, 6.5]
    yt = [cy - 4.2 + t for t in top]
    talon = C.elipse(X(3.6), cy + 0.8, 2.6, 3.1)
    C.pieza(talon, C.color(np.clip(C.I_esfera(X(3.6) - 0.8, cy - 0.2, 2.6, 3.1) * 0.55 + 0.05, 0, 1), ARENA, dither=0.1), perfil=ARENA[8])
    if antes: antes()
    md = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k in range(4):                                                            # de índice a meñique: cada dedo, un cilindro con su nudillo
        xk = X(xs[k]); a = (xk, yt[k] + rx[k]); b = (xk - 0.2 * s, yt[k] + h[k] - rx[k])
        mk = C.capsula(a, b, rx[k]); Ik = C.I_cil(a, b, rx[k], spec=0.2)
        kn = C.elipse(xk, a[1] - 0.1, rx[k] * 1.1, rx[k] * 1.05); mk |= kn                # nudillo que abulta
        Ikn = C.I_esfera(xk - 0.2, a[1] - 0.3, rx[k] * 1.1, rx[k] * 1.05, spec=0.4)
        Ik = np.where(C.yy < a[1] + 0.6, Ikn, Ik * 0.5 + 0.3)
        nuevo = mk & ~md; I[nuevo] = Ik[nuevo]; md |= mk
    I = I * 0.5 + C.I_esfera(cx - 1.5, cy - 3, 7.5, 7) * 0.5
    I = I - 0.22 * np.clip((C.yy - (cy + 1.2)) / 3.4, 0, 1)                         # las yemas, metidas hacia la palma
    col = C.color(np.clip(I, 0, 1), ARENA, dither=0.1)
    for k in range(3):                                                            # pliegue corto bajo el valle de los nudillos y muesca entre las yemas
        xg = (X(xs[k]) + X(xs[k + 1])) / 2; yv = max(yt[k], yt[k + 1]) + 1.9; yb = min(yt[k] + h[k], yt[k + 1] + h[k + 1])
        pl = md & (np.abs(C.xx - xg) < 0.5) & (((C.yy > yv) & (C.yy < yv + 1.6 - 0.3 * k)) | (C.yy > yb - 1.6))
        col[pl] = rgb(ARENA[7])
    C.pieza(md, col, perfil=ARENA[8])
    for k in range(3):
        C.px([(X(xs[k]) - 0.5, yt[k] + 0.9)], ARENA[0 if k == 0 else 1])          # luz del nudillo
    t0, t1 = (X(-5.0), cy + 1.0), (X(0.6), cy + 0.4)                              # pulgar, con la uña en la punta
    pm = C.capsula(t0, t1, 1.6, 1.3)
    It = np.clip(C.I_cil(t0, t1, 1.6, spec=0.35) * 0.75 + 0.22, 0, 1)
    C.pieza(pm, C.color(It, ARENA, dither=0), perfil=ARENA[8])
    C.tinte(C.elipse(X(0.2), cy + 0.1, 1.0, 0.75) & pm, ARENA[0], 0.6)
    return cy + 0.7                                                               # altura del mango


def bandido_arena():
    """V_BANDIDO_ARENA: el mismo bandido, con cuerpo de arena apelmazada que se desmorona y un puñado listo para tirar."""
    C = bandido()
    suelto = np.zeros((C.h, C.w), bool)
    cuerpo_i = pieza_en(C, 60, 110)                                              # el cuerpo es lo primero que se pinta
    pon_i = pieza_en(C, 60, 80)
    mano_i = pieza_en(C, 26, 82); mango_i = pieza_en(C, 17, 78)
    capa = piezas_de(C, CAPA_V, 0.4)                                            # poncho, ala y copa
    # 0. fuera la parte de niebla: lo de debajo del poncho (jirones, flecos encima) y la mano con su mango
    bajo = (C.yy >= 91.5) & ((C.dueno == cuerpo_i) | (C.dueno == PX))
    C.dueno[bajo] = -1
    C.dueno[(C.dueno == mano_i) | (C.dueno == mango_i)] = -1
    C.dueno[(C.dueno == PX) & (C.yy < 50) & (np.abs(C.xx - 60) > 10)] = -1      # volutas de niebla junto a la cara
    # 1. remolino de arena que sale de debajo del poncho: embudo que se estrecha, se tuerce y se deshace hacia la derecha
    forma = C.poly(curva([(30, 86), (60, 85), (90, 86), (91.5, 92), (90.5, 96.5), (88, 101), (84.5, 103.5), (81.5, 107.5), (77.5, 109.5),
                          (74.5, 113.5), (71.5, 116), (70.5, 119.5), (71.5, 122.2), (74.5, 124.2), (70.5, 125.4), (66.5, 124),
                          (63.8, 120.5), (61.5, 117.5), (57, 115.5), (52.5, 111), (47, 109), (43, 105.5), (38.5, 103.5), (35.5, 99.5), (32, 96), (30, 90)], 7))
    for x, y, r in [(33.5, 98.5, 2.2), (44, 107.5, 1.9), (88.5, 99, 2.0), (79.5, 108.5, 1.8), (72.5, 115.5, 1.4)]:
        forma |= C.elipse(x, y, r * 1.2, r)                                     # terrones que abultan el borde
    for x, y, r in [(38.5, 104, 1.2), (84.5, 104.5, 1.1), (61, 117.5, 1.0)]:
        forma &= ~C.elipse(x + 1.2, y + 0.6, r * 1.3, r)                         # mordiscos donde ya se ha desprendido
    # volumen de embudo: cada fila es un cilindro, el borde de arriba en la sombra del poncho
    ys, xs_ = np.nonzero(forma); cxr = np.full(C.h, 60.0); wr = np.full(C.h, 1.0)
    for y in range(C.h):
        f = xs_[ys == y]
        if len(f): cxr[y] = (f.min() + f.max() + 1) / 2; wr[y] = max(1.5, (f.max() - f.min() + 1) / 2)
    cxr = ndimage.gaussian_filter1d(cxr, 1.5); wr = ndimage.gaussian_filter1d(wr, 1.5)
    nx = np.clip((C.xx - cxr[:, None]) / wr[:, None], -1, 1); nz = np.sqrt(np.clip(1 - nx * nx, 0, 1))
    I = C._I(nx, np.full_like(nx, 0.2), nz, spec=0.08) * 0.62 + C.I_borde(forma) * 0.3
    I = I * (1 - 0.68 * np.clip((99 - C.yy) / 6, 0, 1))                         # sombra del poncho: franja oscura bajo los flecos
    I = I - 0.12 * np.clip((C.yy - 108) / 16, 0, 1)
    # vetas en espiral: surcos que dan la vuelta al embudo (más bajos en el centro, subiendo hacia la derecha)
    v = C.yy - 0.42 * wr[:, None] * nz - 0.25 * wr[:, None] * nx + 0.8 * np.sin(nx * 2.2 + C.yy / 7)
    S = 6.6; fase = (v - 88) / S; d = (fase - np.floor(fase)) * S; banda = np.floor(fase)
    tramo = np.sin(nx * 2.4 + banda * 1.9) > -0.8
    ancho = 0.5 + 0.9 * nz
    surco = forma & tramo & (d < ancho) & (C.yy > 97)
    labio = forma & tramo & (d > S - 0.4 - 0.8 * nz) & (C.yy > 97) & ~surco
    I = np.where(surco, I * 0.55, I); I = np.where(labio, np.minimum(1, I + 0.16), I)
    for x, y, r in [(33.5, 98.5, 2.2), (44, 107.5, 1.9), (88.5, 99, 2.0), (79.5, 108.5, 1.8), (72.5, 115.5, 1.4)]:
        e = C.elipse(x, y, r * 1.2, r) & forma
        I = np.where(e, np.clip(C.I_esfera(x - 0.6, y - 0.6, r * 1.2, r, spec=0.15) * 0.55 + I * 0.4, 0, 1), I)
    col = C.color(np.clip(I, 0, 1), ARENA, dither=0.18)
    libre = forma & ((C.dueno == -1) | (C.dueno == cuerpo_i))
    C.rgb[libre] = col[libre]; C.dueno[libre] = cuerpo_i
    C.piezas[cuerpo_i] = (C.piezas[cuerpo_i][0] | forma, None)
    vis = (C.dueno == cuerpo_i) & (C.yy > 88)
    hoyos(C, vis & (C.yy > 99), [(47, 101.5, 1.2), (71, 102.5, 1.3), (58, 108, 1.1), (66.5, 113.5, 0.9)])
    # granos e hilos que se desprenden inclinados en el sentido del giro (hacia la derecha y abajo)
    for pts, r0, sem in [([(89.5, 96.5), (93, 98.5), (95.5, 101.5)], 1.1, 0), ([(84, 104.5), (87.5, 107), (89.5, 110.5)], 1.0, 1),
                         ([(76.5, 111.5), (79.5, 114), (81, 117.5)], 0.9, 2), ([(72.5, 124.5), (76.5, 125.5), (79, 128)], 0.85, 1)]:
        hilo(C, pts, r0, suelto, corte=0.35, sem=sem)
    granos(C, [(34, 104, 2), (40, 110, 4), (49, 114, 0), (59, 120, 3), (66, 128, 5), (97, 95, 1)], suelto)
    # flecos del poncho: cordoncillos con volumen por delante de la arena, que asoma entre ellos
    largos = [3.6, 5.2, 4.4, 6.0, 3.8, 4.8, 5.6, 4.0, 3.4, 5.4, 4.6, 6.2, 4.2, 3.6, 5.0, 4.4, 5.8, 3.8, 4.8, 4.0, 5.4, 3.6, 4.6, 5.2, 4.2, 3.8]
    for k, x in enumerate(range(23, 98, 3)):                                    # cada cordoncillo con su largo y su caída
        if k in (7, 16): continue                                               # alguno arrancado
        a = (x + 0.2 + 0.3 * math.sin(k * 2.3), 91.8); L = largos[k % len(largos)]
        b = (a[0] + 0.5 * math.sin(k * 1.7) + 0.5, 91.8 + L)
        C.pieza(C.capsula(a, b, 0.8, 0.55), C.color(np.clip(C.I_cil(a, b, 1.0, spec=0.15) * 0.8 + 0.15, 0, 1), CAPA_V, dither=0))
        C.px([b], CAPA_V[4])                                                    # borla de la punta
    # 2. la mano de la navaja: el antebrazo asoma por la abertura lateral del poncho y el puño se cierra sobre el mango
    C.dueno[C.dueno == pieza_en(C, 8, 75)] = -1                                  # la hoja de la navaja se rehace un poco más allá
    m, Ib = tubo(C, [(31, 86.5), (25.5, 85.8), (19.5, 84.4)], 2.9, 2.6)
    insertar_antes(C, pon_i, m, C.color(np.clip(Ib * 0.85 + 0.14, 0, 1), ARENA, dither=0.2), perfil=ARENA[8])
    cx, cy = 14.6, 79.6; yh = cy + 0.7
    def mango():
        a, b = (21.0, yh), (8.6, yh)
        C.pieza(C.capsula(a, b, 1.5), C.color(C.I_cil(a, b, 1.5, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
        C.pieza(C.elipse(21.4, yh, 1.5, 1.7), C.color(C.I_esfera(20.9, yh - 0.6, 1.5, 1.7, spec=0.5), MADERA, dither=0), perfil=MADERA[6])
        hoja_n = C.poly(curva([(9.4, yh - 1.6), (9.6, yh + 1.3), (5, yh - 0.4), (1.2, yh - 3.4), (4.2, yh - 3.5)], 4))
        C.pieza(hoja_n, C.color(np.clip(C.I_borde(hoja_n, spec=0.9) * 0.5 + 0.45, 0, 1), HIERRO, dither=0), perfil=HIERRO[9])
        C.trazo([(8.8, yh - 1.4), (4.6, yh - 2.6), (2.4, yh - 3.2)], HIERRO[0], solo=hoja_n)
    puno(C, cx, cy, 1, antes=mango)
    hilo(C, [(13.5, 86.6), (14.2, 89), (15.4, 91.4)], 0.75, suelto, corte=0.0, sem=2)   # arena que se le escapa del puño
    # 3. la otra mano, igual por el otro lado, con el puño lleno de arena: le rebosa por arriba y se le escurre entre los dedos
    pon_i = pieza_en(C, 60, 80)
    m, Ib = tubo(C, [(89, 86.5), (94.5, 85.8), (100.5, 84.4)], 2.9, 2.6)
    insertar_antes(C, pon_i, m, C.color(np.clip(Ib * 0.85 + 0.14, 0, 1), ARENA, dither=0.2), perfil=ARENA[8])
    def monton():
        mm = C.poly(curva([(100.2, 77.5), (101.2, 73.8), (103.6, 71.6), (106.2, 71.3), (108.8, 73), (110.2, 76), (109.8, 78.5), (104.9, 79)], 6))
        Im = np.clip(C.I_esfera(104, 73, 6.5, 5.5, spec=0.3) * 0.7 + 0.32, 0, 1)
        C.pieza(mm, C.color(Im, ARENA, dither=0.35), perfil=ARENA[7])
        hoyos(C, mm, [(107.2, 75.4, 0.9)])
        C.px([(102.8, 73.2), (103.8, 72.4), (104.8, 72.0)], ARENA[0])           # luz arriba a la izquierda
    puno(C, 105.6, 79.6, -1, antes=monton)
    for pts, sem in [([(104.8, 86.6), (105.8, 89.2), (107.4, 92)], 1), ([(102.4, 85.8), (103.2, 88.2), (104.6, 90.4)], 3)]:
        hilo(C, pts, 0.8, suelto, corte=0.0, sem=sem)                             # se le escurre entre los dedos
    granos(C, [(99, 71, 0), (111, 73, 2)], suelto)                               # y le rebosa por arriba
    # 4. cara de arena en la sombra del ala: pómulos y nariz con la luz de arriba a la izquierda, ojos en sus cuencas
    cara = C.dueno == pieza_en(C, 60, 40)                                       # (los índices se han movido al meter los brazos)
    mc, Ic = union_I(C, [(53.5, 41.6, 4.2, 2.8), (66.5, 41.6, 4.2, 2.8), (60, 41.2, 2.0, 3.4), (60, 37, 12, 6)], spec=0.15, mezcla=0.55)
    I = np.where(mc, Ic, C.I_esfera(57, 38, 14, 11)) * 0.55 + C.I_esfera(57, 38, 14, 11) * 0.45
    for ex in (54, 66):
        I[C.elipse(ex, 37.2, 4.4, 2.8)] *= 0.55                                  # cuencas hundidas
    ys = 39.0 + 0.06 * (C.xx - 56) - 0.02 * (C.xx - 60) ** 2                    # borde de la sombra del ala (curva, más alta a los lados)
    sombra = np.clip((ys - C.yy) / 1.2 + 0.5, 0, 1)
    I = I * (1 - 0.62 * sombra)
    C.rgb[cara] = C.color(np.clip(I, 0, 1), ARENA, dither=0.25)[cara]
    hoyos(C, cara & (C.yy > 39), [(51.5, 42.6, 0.8), (68.5, 42.8, 0.8)])
    granos(C, [(45, 42, 0), (75, 41, 1)], suelto)     # granos que se desprenden del borde
    # 5. matiz del desierto en el poncho y el sombrero: sombras más cálidas, brillos de polvo, sin recolorear
    tela = np.isin(C.dueno, [pieza_en(C, 60, 80), pieza_en(C, 30, 28), pieza_en(C, 60, 14)])
    lum = C.rgb.astype(float).mean(axis=2) / 255
    C.tinte(tela & (lum < 0.22), "#4a2a2a", 0.3)
    C.tinte(tela & (lum > 0.34), "#d8b07a", 0.12)
    C.tinte(tela & (C.yy > 80), "#9c6a3a", 0.18)                                 # la arena de abajo rebota luz cálida
    rs = np.random.RandomState(54)                                              # polvo posado en lo alto del poncho, en manchas suaves
    nub = ndimage.gaussian_filter(rs.rand(C.h, C.w), 3); nub = (nub - nub.min()) / (nub.max() - nub.min())
    poncho = C.dueno == pieza_en(C, 60, 80)
    C.tinte(poncho & (nub * np.clip((70 - C.yy) / 20, 0, 1) * 1.6 > 0.45), ARENA[2], 0.3)
    # 6. montoncitos de arena en el ala, junto a la copa: con grano, luz arriba a la izquierda y algo cayendo por el borde
    for x, y, s in [(35, 25.4, 1.0), (85, 25.4, -0.85)]:
        w = 5.2 * abs(s)
        pts = [(x - w, y + 1.4), (x - w * 0.55, y - 0.4), (x - w * 0.15, y - 2.4), (x + w * 0.25, y - 2.6), (x + w * 0.6, y - 1.0), (x + w, y + 1.3), (x + w * 0.3, y + 2.0), (x - w * 0.4, y + 2.0)]
        m = C.poly(curva(pts, 6))
        Im = np.clip(C.I_esfera(x - w * 0.35, y - 1.6, w, 3.2, spec=0.3) * 0.85 + 0.12, 0, 1)
        C.pieza(m, C.color(Im, ARENA, dither=0.35), perfil=ARENA[7])
        hoyos(C, m, [(x + w * 0.3, y + 0.4, 0.7)])
        C.px([(x - w * 0.3, y - 1.4), (x - w * 0.05, y - 2.0)], ARENA[0])
        C.px([(x + w * 0.55, y + 1.0), (x - w * 0.6, y + 1.2)], ARENA[5])
        granos(C, [(round(x - w - 1.5), round(y + 1.5), 0), (round(x + w + 1), round(y + 1.8), 4)])   # granos rodando por el ala
    granos(C, [(26, 34, 1), (25, 38, 0), (95, 35, 2)], suelto)   # y cayendo del borde
    sin_tinta_suelta(C, suelto)
    return C


GUIONES = {"V_BANDIDO_ARENA": bandido_arena}
