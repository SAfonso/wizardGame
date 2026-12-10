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
    """Puño cerrado visto de frente: palma detrás, lo que agarra (antes) por delante de ella, cuatro dedos
    cerrados de índice a meñique con sus nudillos y el pulgar por encima. s=1: índice a la izquierda; s=-1: espejo."""
    X = lambda d: cx + s * d
    palma = C.poly(curva([(X(-5.4), cy - 2.6), (X(-1), cy - 4.2), (X(4.6), cy - 2.8), (X(5.8), cy + 2.2), (X(2.4), cy + 5.2), (X(-4.4), cy + 4.2)], 6))
    C.pieza(palma, C.color(np.clip(C.I_borde(palma) * 0.4 + C.I_esfera(cx - 2, cy - 2, 7, 7, spec=0.15) * 0.55, 0, 1), ARENA, dither=0.15), perfil=ARENA[8])
    if antes: antes()
    for k in range(4):                                                         # de índice a meñique
        x = X(-3.5 + 2.5 * k); y0, y1 = cy - 2.4 + 0.3 * k, cy + 3.4 - 0.5 * k; r = 1.4 - 0.06 * k
        mm = C.capsula((x + 0.2, y0), (x - 0.1, y1), r, r * 0.9)
        I = C.I_cil((x + 0.2, y0), (x - 0.1, y1), r, spec=0.2) * 0.6 + 0.46 - 0.16 * np.clip((C.yy - y0) / (y1 - y0 + 1e-6), 0, 1)
        C.pieza(mm, C.color(np.clip(I, 0, 1), ARENA, dither=0), perfil=ARENA[8])
        C.px([(x - 0.4, y0 - 0.2)], ARENA[0])                                   # nudillo con luz
        C.px([(x + 0.4, y1 + 0.3)], ARENA[7])                                   # la punta del dedo, metida
    t0, t1 = (X(3.4), cy - 3.4), (X(-3.6), cy - 2.4)                             # pulgar cerrado por encima del índice
    C.pieza(C.capsula(t0, t1, 1.45, 1.25), C.color(np.clip(C.I_cil(t0, t1, 1.45, spec=0.3) * 0.75 + 0.3, 0, 1), ARENA, dither=0), perfil=ARENA[8])
    C.px([(X(-3.6) - 0.3 * s, cy - 2.9)], ARENA[0])                            # uña del pulgar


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
    # 1. remolino de arena que sale de debajo del poncho: bolsa redonda e irregular que se deshace en hilos y granos
    forma = C.poly(curva([(30, 86), (60, 85), (90, 86), (91, 93), (89.5, 98.5), (85.5, 103.5), (81.5, 106.5), (77, 110.5),
                          (72, 113.5), (67.5, 117), (62.5, 119.5), (58, 120.5), (53.5, 118.5), (49, 116.5), (45, 112),
                          (40.5, 108.5), (36, 104), (32.5, 99), (30.5, 93)], 7))
    for x, y, r in [(33, 100.5, 2.4), (41.5, 109, 2.0), (86.5, 101, 2.3), (78, 110, 2.1), (68, 116.5, 1.7), (50, 116, 1.6)]:
        forma |= C.elipse(x, y, r * 1.15, r)                                    # terrones que abultan el borde
    for x, y, r in [(37.5, 106.5, 1.3), (83, 105.5, 1.2), (73, 113.5, 1.1)]:
        forma &= ~C.elipse(x + 1.4, y + 0.6, r * 1.2, r)                         # mordiscos donde ya se ha desprendido
    I = np.clip(C.I_borde(forma, spec=0.1) * 0.55 + C.I_esfera(52, 92, 36, 30) * 0.55 - np.clip((C.yy - 100) / 70, 0, 0.2), 0, 1)
    for x, y, r in [(33, 100.5, 2.4), (41.5, 109, 2.0), (86.5, 101, 2.3), (78, 110, 2.1), (68, 116.5, 1.7), (50, 116, 1.6)]:
        e = C.elipse(x, y, r * 1.15, r) & forma
        I = np.where(e, np.clip(C.I_esfera(x - 0.6, y - 0.6, r * 1.15, r, spec=0.2) * 0.75 + I * 0.25, 0, 1), I)
    col = C.color(I, ARENA, dither=0.3)
    libre = forma & ((C.dueno == -1) | (C.dueno == cuerpo_i))
    C.rgb[libre] = col[libre]; C.dueno[libre] = cuerpo_i
    C.piezas[cuerpo_i] = (C.piezas[cuerpo_i][0] | forma, None)
    vis = (C.dueno == cuerpo_i) & (C.yy > 88)
    for j, y0 in enumerate([96.5, 103, 109.5]):                                 # vetas del remolino: dan la vuelta, se curvan y se cortan
        yb = y0 + 0.012 * (C.xx - 58) ** 2 + 0.1 * (C.xx - 58) + 0.8 * np.sin(C.xx / 6.5 + j * 2)
        tramo = np.sin(C.xx / 4.3 + j * 1.7) > -0.45
        C.tinte(vis & tramo & (C.yy - yb >= 0) & (C.yy - yb < 1.2), ARENA[7], 0.4)
        C.tinte(vis & tramo & (yb - C.yy > 0) & (yb - C.yy <= 1.1), ARENA[1], 0.4)
    hoyos(C, vis, [(44, 100, 1.3), (70, 101.5, 1.4), (56, 107, 1.2), (64, 112, 1.0), (49, 111, 0.9)])
    C.tinte(vis & (C.yy < 96), "#241c24", 0.32)                                 # sombra del poncho sobre la arena
    C.tinte(vis & (C.yy >= 96) & (C.yy < 98), "#241c24", 0.14)
    for pts, r0, sem in [([(55.5, 118.5), (54.5, 121.5), (53, 124.5)], 1.4, 0), ([(61, 119.5), (61.8, 122.5), (63, 125.5)], 1.3, 1),
                         ([(68, 116), (70.5, 118.2), (72.5, 119.5)], 1.0, 2)]:
        hilo(C, pts, r0, suelto, corte=0.3, sem=sem)
    granos(C, [(36, 110, 2), (80, 114, 4), (47, 120, 0)], suelto)
    # flecos del poncho: cordoncillos con volumen por delante de la arena, que asoma entre ellos
    largos = [3.6, 5.2, 4.4, 6.0, 3.8, 4.8, 5.6, 4.0, 3.4, 5.4, 4.6, 6.2, 4.2, 3.6, 5.0, 4.4, 5.8, 3.8, 4.8, 4.0, 5.4, 3.6, 4.6, 5.2, 4.2, 3.8]
    for k, x in enumerate(range(23, 98, 3)):                                    # cada cordoncillo con su largo y su caída
        if k in (7, 16): continue                                               # alguno arrancado
        a = (x + 0.2 + 0.3 * math.sin(k * 2.3), 91.8); L = largos[k % len(largos)]
        b = (a[0] + 0.5 * math.sin(k * 1.7) + 0.5, 91.8 + L)
        C.pieza(C.capsula(a, b, 0.8, 0.55), C.color(np.clip(C.I_cil(a, b, 1.0, spec=0.15) * 0.8 + 0.15, 0, 1), CAPA_V, dither=0))
        C.px([b], CAPA_V[4])                                                    # borla de la punta
    # 2. la mano de la navaja: brazo que sale de debajo del poncho y puño cerrado sobre el mango
    C.dueno[C.dueno == pieza_en(C, 8, 75)] = -1                                  # la hoja de la navaja se rehace un poco más allá
    m, Ib = tubo(C, [(27, 88), (22.5, 93.5), (19.8, 90.5), (19, 86)], 3.0, 2.7)
    insertar_antes(C, pon_i, m, C.color(np.clip(Ib * 0.85 + 0.05, 0, 1), ARENA, dither=0.2), perfil=ARENA[8])
    def mango():
        a, b = (24.8, 81.8), (9.6, 79.2)
        C.pieza(C.capsula(a, b, 1.55), C.color(C.I_cil(a, b, 1.55, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
        C.pieza(C.elipse(24.6, 81.8, 1.6, 1.8), C.color(C.I_esfera(24.1, 81.2, 1.6, 1.8, spec=0.5), MADERA, dither=0), perfil=MADERA[6])
        hoja_n = C.poly(curva([(10.4, 77.6), (10.6, 80.6), (5, 78.6), (1.5, 75.8), (4.6, 75.8)], 4))
        C.pieza(hoja_n, C.color(np.clip(C.I_borde(hoja_n, spec=0.9) * 0.5 + 0.45, 0, 1), HIERRO, dither=0), perfil=HIERRO[9])
        C.trazo([(9.6, 77.9), (5, 76.6), (2.6, 76.1)], HIERRO[0], solo=hoja_n)
    puno(C, 16.8, 80.5, 1, antes=mango)
    hilo(C, [(13.6, 85.4), (13.2, 88), (13.8, 90.5)], 0.8, suelto, corte=0.0, sem=2)   # arena que se le escapa del puño
    # 3. la otra mano sale de debajo del poncho con el puño lleno de arena, que le rebosa por arriba y se le escurre por abajo
    pon_i = pieza_en(C, 60, 80)
    m, Ib = tubo(C, [(94, 88), (98.5, 93.5), (102, 90.5), (103.5, 86.5)], 3.0, 2.7)
    insertar_antes(C, pon_i, m, C.color(np.clip(Ib * 0.85 + 0.05, 0, 1), ARENA, dither=0.2), perfil=ARENA[8])
    def monton():
        mm = C.poly(curva([(100.5, 78), (101.5, 74.6), (104, 72.2), (106.6, 72), (109, 73.8), (110.4, 76.8), (110, 79), (105, 79.5)], 6))
        Im = np.clip(C.I_esfera(104.2, 73.8, 6.5, 5.5, spec=0.3) * 0.7 + 0.32, 0, 1)
        C.pieza(mm, C.color(Im, ARENA, dither=0.35), perfil=ARENA[7])
        hoyos(C, mm, [(107.4, 76.2, 0.9)])
        C.px([(103.0, 73.8), (104.0, 73.0), (105.0, 72.6)], ARENA[0])           # luz arriba a la izquierda
        C.px([(102.0, 76.0), (106.0, 75.0), (108.0, 77.0)], ARENA[4])           # granos del montón
    puno(C, 106.2, 81.2, -1, antes=monton)
    hilo(C, [(109.6, 86), (110, 88.5), (109.6, 91)], 0.8, suelto, corte=0.0, sem=1)   # se le escurre por abajo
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
