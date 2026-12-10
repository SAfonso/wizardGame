# Familia de la piedrecita gruñona (T05, en villanos_hd.py) y su variante V_CUBITO, la piedrecita helada.
# V_CUBITO: la misma piedrecita de T05 (se importa su función, así hereda sus arreglos), cubierta de hielo y escarcha:
# la piedra con sombras azules y reflejos fríos, una capa de hielo transparente que le baja por los dos costados en
# lenguas con carámbanos colgando, escarcha blanca en las cejas, los pómulos y la base, el musgo y el brote helados.
# Pistas que no se tocan: piedra pequeña y gruñona, plantada en el suelo, con la cara de pocos amigos;
# el hielo se tiene que leer bien (es lo que la delata).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from villanos_hd import piedrecita, curva, mechon, plano_color, ROCA, MUSGO, LIQUEN
from hd2 import union_I

HIELO = tonos(["#ffffff", "#e4f6ff", "#b8e2f8", "#8cc6ee", "#62a2dc", "#4480c0", "#2e5c9a", "#1c3a6a"], 11)
MUSGO_H = tonos(["#c8e6d4", "#8ab8a0", "#5e8c78", "#3e6458", "#264238"], 7)                  # musgo helado
ESCARCHA = tonos(["#ffffff", "#f0f8ff", "#d6eaf8", "#b0cfe8", "#86aed6", "#5f86b6"], 8)


def _lum(c):
    c = np.asarray(c, float); return (c[..., 0] * 0.3 + c[..., 1] * 0.55 + c[..., 2] * 0.15) / 255


def matiz(C, m, sombra, luz, f_s=0.6, f_l=0.5):
    """Cambia el matiz de sombras y reflejos conservando la luminosidad (la misma piedra con luz de helada)."""
    c = C.rgb.astype(float); L = _lum(c)
    for col, w in ((sombra, np.clip((0.55 - L) / 0.4, 0, 1) * f_s), (luz, np.clip((L - 0.4) / 0.4, 0, 1) * f_l)):
        t = np.array(rgb(col), float); tl = _lum(t)
        dest = np.clip(t[None, None] * (L / max(tl, 1e-3))[..., None], 0, 255)
        w = (w * m)[..., None]
        c = c * (1 - w) + dest * w
    C.rgb[:] = c.astype(np.uint8)


def ruido(C, semilla, s=1.2):
    r = ndimage.gaussian_filter(np.random.RandomState(semilla).rand(C.h, C.w), s)
    return (r - r.mean()) / (r.std() + 1e-9)


def capa_hielo(C, roca, ctrl, semilla):
    """Capa de hielo transparente sobre la piedra: deja ver la piedra (más fría y clara) y tiene grosor en el borde,
    que se abomba en un labio con luz arriba a la izquierda y sombra abajo a la derecha."""
    G = C.poly(curva(ctrl, 8)) & roca
    dt = ndimage.distance_transform_edt(G)
    piedra = C.rgb.astype(float)
    Ib = C.I_borde(G, R=3.2, spec=0.7)                                             # el labio abombado
    L = _lum(piedra)
    I = np.clip((Ib - 0.45) * 0.75 + L * 0.8 - 0.14, 0, 1)
    ice = C.color(I, HIELO, dither=0.3).astype(float)
    a = np.where(dt < 2.6, 0.9, 0.5)[..., None]                                    # el labio es más grueso y más opaco
    col = np.clip(piedra * (1 - a) + ice * a, 0, 255).astype(np.uint8)
    C.pieza(G, col, perfil=HIELO[9])
    return G, dt


def burbujas(C, G, pts):
    """Burbujas de aire atrapadas en el hielo: aro claro arriba a la izquierda y fondo azul."""
    for x, y, r in pts:
        b = C.elipse(x, y, r, r) & G
        if not b.any(): continue
        C.tinte(b, HIELO[6], 0.35)
        C.tinte(b & ~C.elipse(x + 0.6, y + 0.6, r, r), "#ffffff", 0.7)
        C.px([(x + r * 0.4, y + r * 0.4)], HIELO[2])


def reflejo(C, G, ctrl, color, ancho=0.9):
    """Reflejo largo del hielo que sigue la curva de la piedra (con grosor, no una línea de 1 px)."""
    pts = curva(ctrl, 6, cerrada=False); m = np.zeros(G.shape, bool)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        t = i / max(1, len(pts) - 2); w = ancho * (0.4 + 0.6 * math.sin(math.pi * t))
        m |= C.capsula(a, b, w)
    C.rgb[m & G] = rgb(color)
    return m & G


def escarcha_sobre(C, m, semilla, f=0.75, grano=True):
    """Costra de escarcha: blanco azulado con relieve (grumos con luz arriba a la izquierda y su sombrita
    abajo a la derecha sobre lo que cubre)."""
    if not m.any(): return
    ru = ruido(C, semilla, 0.8)
    h = ndimage.gaussian_filter(m.astype(float), 0.8) + 0.25 * ru * m
    gy, gx = np.gradient(h)
    I = C._I(-gx * 2.2, -gy * 2.2, np.ones_like(gx), spec=0.3)
    base = _lum(C.rgb.astype(float))
    sombra = (ndimage.shift(m.astype(float), (1, 1), order=0) > 0) & ~m
    C.oscurece(sombra, 0.8); C.tinte(sombra, HIELO[6], 0.25)
    col = C.color(np.clip(I * 0.7 + base * 0.35, 0, 1), ESCARCHA, dither=0.35).astype(float)
    C.rgb[m] = np.clip(C.rgb[m] * (1 - f) + col[m] * f, 0, 255).astype(np.uint8)
    if grano:                                                                     # cristalitos que brillan, con su sombra
        ys, xs = np.where(ndimage.binary_erosion(m))
        rnd = random.Random(semilla)
        for _ in range(len(xs) // 22):
            k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
            C.px([(x, y)], "#ffffff"); C.px([(x + 1, y + 1)], ESCARCHA[5])


def ceja_helada(C, pts, semilla):
    """Escarcha asentada en la cara de arriba de una ceja de piedra: más gruesa en el centro, con el borde de
    arriba en grumos; la arista clara de la ceja queda a la vista justo debajo."""
    P = curva(pts, 6, cerrada=False); n = len(P) - 1
    m = np.zeros((C.h, C.w), bool)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        t0, t1 = i / n, (i + 1) / n
        w0 = 0.6 + 1.9 * math.sin(math.pi * t0) ** 0.8; w1 = 0.6 + 1.9 * math.sin(math.pi * t1) ** 0.8
        m |= C.capsula((a[0], a[1] - 1.6 - w0 * 0.6), (b[0], b[1] - 1.6 - w1 * 0.6), w0, w1)
    m &= ruido(C, semilla, 0.9) > -0.9
    return m


HIELO_T = tonos(["#ffffff", "#e8f6fc", "#c8e6f2", "#a4d0e6", "#82b6d6", "#6496c0", "#4a78a4", "#365a82", "#253e5e"], 11)   # hielo claro, poco saturado
NIEVE = tonos(["#ffffff", "#f4faff", "#e0eef8", "#c4dbee", "#a2c0e0", "#7f9fca", "#5f7cab"], 9)


def carambano(C, x, y, largo, ancho, cx=0.0, roca=None, hoja=None):
    """Carámbano: cono de hielo que nace ancho en el filo de la lámina y se afina hasta una punta de 1 px, algo
    torcido. Por columnas: brillo blanco a la izquierda, cuerpo claro, corazón azul y el lado de la sombra; el
    perfil oscuro solo por los lados y la punta (arriba se funde con la lámina de la que cuelga)."""
    t = (C.yy - y) / largo
    centro = x + cx * np.clip(t, 0, 1) ** 2
    media = ancho * np.clip(1 - t, 0, 1) ** 1.1 + 0.5
    m = (t > -0.12) & (t < 1.0) & (np.abs(C.xx - centro) < media)
    if not m.any(): return m
    u = (C.xx - centro) / np.maximum(media, 0.5)
    k = np.select([u < -0.5, u < 0.15, u < 0.6], [1, 3, 5], 7) + (t > 0.6) * (u > -0.5) * -1    # la punta, más clara
    col = np.array([rgb(c) for c in HIELO_T])[np.clip(k, 0, 10)]
    if roca is not None:                                                        # sobre la piedra se transparenta un poco
        col = np.where(((C.dueno == 0) & roca)[..., None], col * 0.85 + C.rgb.astype(float) * 0.15, col)
    C.pieza(m, np.clip(col, 0, 255).astype(np.uint8))
    lados = m & ndimage.binary_dilation(~m & (C.dueno >= 0) & ~(hoja if hoja is not None else np.zeros_like(m))) & (t > 0.08)
    C.rgb[lados] = rgb(HIELO_T[8])
    C.rgb[m & (u < -0.5) & (t > 0.05) & (t < 0.5)] = rgb("#ffffff")             # brillo nítido arriba a la izquierda
    return m


def gota(C, x, y):
    """Gota a punto de caer bajo un carámbano: cuenta redonda, brillo arriba a la izquierda."""
    g = C.elipse(x, y, 0.9, 1.2)
    C.pieza(g, plano_color(C, HIELO_T[3]), perfil=HIELO_T[8])
    C.px([(x - 0.4, y - 0.5)], "#ffffff")


def lamina(C, roca, ctrl, evita, semilla, opac=0.4, brillos=()):
    """Lámina de hielo transparente sobre la piedra: deja ver la roca, algo borrosa, más oscura y fría; el
    hielo engorda en un labio redondeado en el filo de abajo de cada lengua (luz encima, sombra debajo) y en
    los filos que miran a la luz coge una arista clara; arroja una sombra fina sobre la roca y lleva un brillo
    especular nítido."""
    Gx = C.poly(curva(ctrl, 8))
    G = Gx & roca & ~evita
    ru = ruido(C, semilla, 1.6)
    dt = ndimage.distance_transform_edt(Gx)
    gy0, gx0 = np.gradient(ndimage.gaussian_filter(Gx.astype(float), 1.0))
    abajo = np.clip(-gy0 * 4 - gx0 * 1.5, 0, 1)                                 # el filo mira hacia abajo: ahí se junta el agua
    labio = ndimage.gaussian_filter((Gx & (dt < 3.2)).astype(float) * ndimage.gaussian_filter(abajo, 1.0) * 2.5, 0.9)
    h = ndimage.gaussian_filter(Gx.astype(float), 1.2) * 0.8 + labio * 1.1 + 0.08 * ru * Gx
    gy, gx = np.gradient(h)
    I = C._I(-gx * 3.0, -gy * 3.0, np.ones_like(gx), spec=0.9, brillo=22)
    piedra = C.rgb.astype(float)
    borrosa = np.stack([ndimage.gaussian_filter(piedra[..., k], 0.8) for k in range(3)], -1)
    debajo = (piedra * 0.45 + borrosa * 0.55) * np.array([0.74, 0.88, 1.06])
    hielo = C.color(np.clip(I * 0.8 - 0.04, 0, 1), HIELO_T, dither=0.3).astype(float)
    a = np.clip(opac + 0.35 * np.clip(labio, 0, 1) + 0.06 * ru, 0, 0.85)[..., None]
    col = np.clip(debajo * (1 - a) + hielo * a, 0, 255).astype(np.uint8)
    C.rgb[G] = col[G]
    filo = G & ~ndimage.binary_erosion(Gx) & roca
    n_ = -gx0 - gy0                                                             # >0: el filo mira arriba a la izquierda
    C.tinte(filo & (n_ > 0.03), HIELO_T[0], 0.75)
    C.tinte(filo & (abajo > 0.3), HIELO_T[7], 0.35)
    sombra = (ndimage.shift(Gx.astype(float), (1, 0.6), order=0) > 0) & ~Gx & roca & ~evita
    C.oscurece(sombra, 0.74); C.tinte(sombra, "#2a3e62", 0.2)
    for pts, w in brillos:                                                     # especular: trazo blanco con grosor y halo
        P = curva(pts, 6, cerrada=False); mm = np.zeros_like(G); halo = np.zeros_like(G)
        for i, (p, q) in enumerate(zip(P, P[1:])):
            k = math.sin(math.pi * (i + 0.5) / (len(P) - 1))
            mm |= C.capsula(p, q, w * (0.3 + 0.7 * k)); halo |= C.capsula(p, q, w * (0.3 + 0.7 * k) + 0.9)
        C.tinte(halo & G & ~mm, HIELO_T[1], 0.5); C.rgb[mm & G] = rgb("#ffffff")
    return G


def hielo_en(C, m, semilla, oscuro=False):
    """Hielo metido en una hendidura: relleno azul claro con un filo blanco arriba a la izquierda."""
    if not m.any(): return
    arriba = m & ~(ndimage.shift(m.astype(float), (1, 1), order=0) > 0)
    C.rgb[m] = rgb(HIELO_T[6] if oscuro else HIELO_T[4])
    C.rgb[m & ndimage.binary_erosion(m)] = rgb(HIELO_T[7] if oscuro else HIELO_T[5])
    C.rgb[arriba] = rgb(HIELO_T[2] if oscuro else HIELO_T[1])
    ys, xs = np.where(arriba); rnd = random.Random(semilla)
    for _ in range(max(1, len(xs) // 5)):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], "#ffffff")


def cubito():
    C = piedrecita(); rnd = random.Random(20)
    roca = C.piezas[0][0]
    de = lambda perfiles: np.isin(C.dueno, [i for i, (m, p) in enumerate(C.piezas) if p in perfiles])
    piedra = (C.dueno == 0) | de({ROCA[8], ROCA[9]})
    musgo = de({MUSGO[6]}); liquen = de({LIQUEN[5]}); tallo = de({"#382412"})
    # cantos iluminados de la piedra (aristas, labios de grietas y hoyos), antes de enfriarla: ahí se agarra la escarcha
    claro = np.isin(C.rgb.view([("", np.uint8)] * 3).reshape(C.h, C.w), np.array([tuple(rgb(ROCA[0])), tuple(rgb(ROCA[1]))], dtype=[("", np.uint8)] * 3))
    oscuro = _lum(C.rgb.astype(float)) < _lum(rgb(ROCA[5]))
    cantos = claro & ndimage.binary_dilation(oscuro, structure=np.ones((3, 3))) & (C.dueno == 0)
    # la piedra se enfría: sombras azul pizarra y reflejos casi blancos; el musgo, helado
    matiz(C, piedra, "#2a3e62", "#eef8ff", 0.62, 0.55)
    C.tinte(piedra, "#9cb8d8", 0.12)
    matiz(C, musgo, "#183844", "#d6f2ee", 0.7, 0.6)
    C.tinte(musgo, "#6c9aa0", 0.22)
    C.tinte(tallo, "#9cb8d8", 0.3)
    # escarcha fina en los cantos iluminados: el canto blanquea y suelta algún cristal hacia arriba a la izquierda
    trozos = cantos & (ruido(C, 24, 1.3) > 0.35)
    C.rgb[trozos] = rgb(ESCARCHA[1])
    ys, xs = np.where(trozos)
    for x, y in zip(xs[::3], ys[::3]):                                           # cristalito que crece hacia la luz
        if C.dueno[y - 1, x - 1] == 0 and not cantos[y - 1, x - 1]: C.px([(x - 1, y - 1)], ESCARCHA[3])
    # líquenes escarchados: el amarillo se apaga y la cara de arriba de cada costra blanquea
    C.tinte(liquen, "#d0d4c0", 0.55)
    cima = liquen & ~(ndimage.shift(liquen.astype(float), (2, 0.8), order=0) > 0)
    C.rgb[cima] = rgb(ESCARCHA[1]); C.px([(x, y) for y, x in zip(*np.where(cima & (ruido(C, 21, 0.6) > 0.8)))], "#ffffff")
    # hielo dentro de la grieta del entrecejo y en las comisuras de la boca
    g = np.zeros_like(roca)
    for i, (a, b) in enumerate(zip([(64, 35), (63, 41), (64.5, 47), (63.2, 52), (64, 57)][:-1], [(64, 35), (63, 41), (64.5, 47), (63.2, 52), (64, 57)][1:])):
        g |= C.capsula(a, b, 1.1 - 0.15 * i, 1.1 - 0.15 * (i + 1))
    hielo_en(C, g & (C.dueno == 0) & (C.yy > 37), 22)
    boca = (_lum(C.rgb.astype(float)) < 0.2) & (C.yy > 74) & (C.yy < 81.5) & (C.xx > 46) & (C.xx < 82)
    hielo_en(C, boca & (np.abs(C.xx - 64) > 10.5), 23, oscuro=True)
    # nieve en almohadillas redondas asentadas sobre el musgo de la coronilla; entre ellas asoma el verde
    cap = max((m for m, p in C.piezas if p == MUSGO[6]), key=lambda m: m.sum())
    top = np.array([np.argmax(cap[:, x]) if cap[:, x].any() else 999 for x in range(C.w)], float)
    top = ndimage.minimum_filter1d(top, 3)
    for x in (46.5, 57.6, 70.5, 81.5, 89.0):                                   # mechones que asoman entre almohadillas
        for dx, ang, L in ((-0.8, -2.0, 3.2), (0.8, -1.15, 3.6)):
            mechon(C, x + dx, top[int(x)] + 2.2, ang + rnd.uniform(-0.2, 0.2), L, 1.2, MUSGO_H, MUSGO_H[6])
    almo = [(41.6, 3.6, 2.0), (51.8, 5.6, 3.0), (61.8, 3.4, 2.2), (66.6, 3.2, 2.0), (75.8, 5.4, 3.1), (85.6, 3.7, 2.3), (92.2, 2.6, 1.6)]
    partes = [(cx, top[int(cx)] + 0.8 - ry * 0.25, rx, ry) for cx, rx, ry in almo]
    nm, nI = union_I(C, partes, spec=0.3, mezcla=0.55)
    nm &= ~(np.abs(C.xx - 64) < 1.4) | (C.yy > top[64] + 0.6)                    # el tallo sale entre la nieve
    C.pieza(nm, C.color(np.clip(nI * 1.05, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[7])
    for cx, cy, rx, ry in partes:
        C.px([(cx - rx * 0.4, cy - ry * 0.55)], "#ffffff")
    for k, (m, p) in enumerate(C.piezas):                                       # las hojitas del brote, con el canto escarchado
        if p == MUSGO[6] and C.yy[m].mean() < 17 and m.sum() < 60:
            escarcha_sobre(C, m & ~(ndimage.shift(m.astype(float), (1.2, 0.6), order=0) > 0), 70 + k, 0.8, grano=False)
    puntas = musgo & ~(ndimage.shift(musgo.astype(float), (-1, 0), order=0) > 0) & (C.yy > top[None, :] + 5)   # puntas de los mechones
    escarcha_sobre(C, ndimage.binary_dilation(puntas, iterations=1) & musgo & (C.dueno < len(C.piezas) - 1), 32, 0.6, grano=False)
    # láminas de hielo que bajan por los hombros: cada lado con su forma
    evita = de({MUSGO[6], NIEVE[7], LIQUEN[5]}) & (C.yy < 40)
    Gi = lamina(C, roca, [(-10, 58), (-10, 18), (36, 18), (38.5, 36), (34.5, 40), (31.5, 45), (32.5, 51), (30.4, 55.5), (27.4, 53), (24.6, 57.5),
                          (25.2, 64), (23.2, 69.5), (20.2, 66.8), (17.4, 69.5), (16.6, 74.5), (13.6, 77.4), (10.4, 80.2), (7.2, 79.6), (-4, 80)],
                evita, 41, 0.44, brillos=[([(19.5, 53), (22.5, 48.5), (26.5, 45)], 1.1), ([(11.5, 69.5), (12.6, 65.5)], 0.7)])
    Gd = lamina(C, roca, [(140, 60), (140, 20), (98, 20), (98, 32), (99.5, 37), (103, 40.5), (106.5, 45.5), (105.4, 50.5), (107.8, 55.6), (110.2, 53.6),
                          (112.6, 58.5), (112.4, 64.6), (115.8, 67.6), (117.0, 73.5), (119.6, 78.6), (122.4, 77.5), (132, 74)], evita, 42, 0.42,
                brillos=[([(104, 42.5), (107, 45), (109.4, 49)], 0.9)])
    G = Gi | Gd
    burbujas(C, G, [(18, 55, 1.1), (21.5, 61, 0.8), (13.5, 71, 0.9), (110, 49, 1.0), (115, 61, 0.8)])
    # carámbanos que cuelgan del filo de abajo de cada lengua: largos distintos, los grandes junto a los chicos;
    # los de los extremos cuelgan ya fuera de la piedra
    def raiz(x):
        c = np.where(G[:, int(x)])[0]
        return c.max() - 0.3 if len(c) else None
    for x, L, w, cx, gt in [(8.6, 11, 2.0, -0.7, None), (11.4, 6.5, 1.3, 0.0, None), (13.6, 3.5, 0.8, 0.0, None), (17.0, 9, 1.6, 0.3, None),
                            (23.4, 14, 2.1, -0.6, (22.6, 86.0)), (26.0, 5, 1.0, 0.2, None), (30.4, 9, 1.7, 0.4, None), (32.4, 4, 0.8, 0.0, None),
                            (105.6, 7, 1.4, 0.3, None), (107.6, 3.5, 0.8, 0.0, None), (112.6, 11, 1.9, 0.5, None), (114.6, 4.5, 0.9, 0.0, None),
                            (119.4, 9, 1.8, 0.6, (120.4, 90.4)), (121.4, 4.5, 0.9, 0.2, None)]:
        y0 = raiz(x)
        if y0 is None: continue
        carambano(C, x, y0, L, w, cx, roca, G)
        if gt: gota(C, *gt)
    carambano(C, 78.6, 80.4, 3.6, 0.8, 0.2, roca, C.yy < 80.6)                                    # babilla helada en la comisura
    # escarcha en las cejas (costra blanca sobre el ceño), en los pómulos y en los guijarros
    cejas = ceja_helada(C, [(36, 45.8), (46, 49.2), (58, 53.2)], 51) | ceja_helada(C, [(92, 45.8), (82, 49.2), (70, 53.2)], 52)
    escarcha_sobre(C, cejas & roca & ~G, 53, 0.9)
    pomulos = (C.elipse(42, 66.5, 5.5, 2.4) | C.elipse(86, 66.5, 5, 2.2)) & (ruido(C, 54, 0.9) > -0.4)
    escarcha_sobre(C, pomulos & roca & ~G, 55, 0.6)
    for k, (m, p) in enumerate(C.piezas):                                          # guijarros con su gorro de escarcha
        if p == ROCA[9] and k > 0:
            ys, xs = np.where(m); tp = m & (C.yy < ys.min() + 2.2)
            escarcha_sobre(C, tp, 60 + k, 0.85, grano=False)
    # nieve acumulada en el suelo: más gruesa por delante, sube sobre la roca y tapa parte de su sombra de contacto
    bancos = [(6, 94.6, 4, 1.4), (14, 94.4, 5, 2.0), (22, 94.2, 5.5, 3.0), (30.5, 94.4, 6.5, 4.6), (39, 94.6, 6, 6.6), (47.5, 94.4, 6.5, 5.4),
              (56.5, 94.8, 7.5, 8.4), (66, 94.6, 6, 6.2), (74, 94.8, 7, 8.0), (83, 94.6, 6, 5.4), (91, 94.4, 5.5, 3.6), (99, 94.4, 5, 2.4),
              (107, 94.4, 4.5, 1.8), (113.5, 94.6, 3.5, 1.4),
              (43.5, 89.6, 3.2, 1.9), (60.5, 87.4, 3.6, 2.0), (77.5, 87.6, 3.0, 1.8), (33.5, 90.6, 2.6, 1.4), (86.5, 90.4, 2.6, 1.3)]
    bm, bI = union_I(C, bancos, spec=0.2, mezcla=0.85)
    bm &= C.yy < 94.6
    sombra_roca = np.clip((C.xx - 84) / 30, 0, 1) * 0.18                             # el lado de la sombra de la piedra, más azul
    Ib = bI * 0.86 - sombra_roca - 0.12 * np.clip((C.yy - 91.5) / 3, 0, 1)
    C.pieza(bm, C.color(np.clip(Ib, 0, 1), NIEVE, dither=0.35), perfil=NIEVE[6])
    for cx, cy, rx, ry in bancos:                                                    # el lomo de cada montoncito coge la luz
        if ry > 3: C.px([(cx - rx * 0.3, cy - ry * 0.85), (cx - rx * 0.3 + 1, cy - ry * 0.85)], "#ffffff")
    # destellos del hielo
    for x, y in [(26, 42), (103, 37)]:
        C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], HIELO_T[2])
    C.suelo = (64, 94.4, 62, 3.0)
    return C


GUIONES = {"V_CUBITO": cubito}
