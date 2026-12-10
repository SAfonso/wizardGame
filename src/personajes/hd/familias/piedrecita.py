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
from villanos_hd import piedrecita, curva, mechon, ROCA, MUSGO, LIQUEN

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


def carambano(C, x, y, largo, ancho, cx=0.0):
    """Carámbano: cono de hielo que cuelga y se afina, algo torcido, con el brillo a la izquierda,
    el corazón azul y una gota clara en la punta."""
    pts = curva([(x - ancho, y - 1.5), (x - ancho * 0.6, y + largo * 0.4), (x + cx - 0.4, y + largo), (x + cx + 0.4, y + largo),
                 (x + ancho * 0.7, y + largo * 0.35), (x + ancho, y - 1.5)], 6)
    m = C.poly(pts)
    I = C.I_cil_v(x - 0.3, ancho + 0.3, spec=0.9, brillo=10) * 0.75 + 0.25
    I = I * (1 - 0.35 * np.clip((C.yy - y) / largo, 0, 1))
    C.pieza(m, C.color(np.clip(I, 0, 1), HIELO, dither=0.15), perfil=HIELO[8])
    C.trazo([(x - ancho * 0.45, y), (x - ancho * 0.25 + cx * 0.4, y + largo * 0.55)], HIELO[0], solo=m)
    C.px([(x + cx, y + largo - 0.6)], "#ffffff")
    return m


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


def cubito():
    C = piedrecita(); rnd = random.Random(20)
    roca = C.piezas[0][0]
    de = lambda perfiles: np.isin(C.dueno, [i for i, (m, p) in enumerate(C.piezas) if p in perfiles])
    piedra = (C.dueno == 0) | de({ROCA[8], ROCA[9]})
    musgo = de({MUSGO[6]}); liquen = de({LIQUEN[5]}); tallo = de({"#382412"})
    # la piedra se enfría: sombras azul pizarra y reflejos casi blancos; el musgo y el liquen, helados
    matiz(C, piedra, "#2a3e62", "#eef8ff", 0.62, 0.55)
    C.tinte(piedra, "#9cb8d8", 0.12)
    matiz(C, musgo, "#183844", "#d6f2ee", 0.8, 0.7)
    C.tinte(musgo, "#6c9aa0", 0.3)
    C.tinte(liquen, "#e0eefa", 0.4); C.tinte(tallo, "#9cb8d8", 0.3)
    # el musgo y el brote, escarchados: las puntas que miran arriba blanquean
    cap = max((m for m, p in C.piezas if p == MUSGO[6]), key=lambda m: m.sum())                # el casquete de musgo
    top = np.array([np.argmax(cap[:, x]) if cap[:, x].any() else 999 for x in range(C.w)], float)
    top = ndimage.minimum_filter1d(top, 3)
    ru = ruido(C, 30, 1.0)
    # costra de escarcha encima del musgo: una masa de grumos que sigue la coronilla, más gruesa en lo alto;
    # el borde de abajo es irregular y por él asoman las puntas verdes
    xs_ = np.arange(C.w) + 0.5; a0, a1 = 40.0, 90.0; t_ = np.clip((xs_ - a0) / (a1 - a0), 0, 1)
    grosor = (2.0 + 3.2 * np.sin(np.pi * t_) ** 0.8)[None, :]
    capa = (C.yy > top[None, :] - 1.2 - 0.6 * np.sin(C.xx * 0.9) ** 2) & (C.yy < top[None, :] + grosor + 1.2 * ru) & (C.xx > a0) & (C.xx < a1)
    capa &= ~(np.abs(C.xx - 64) < 1.6) | (C.yy > 26)                                   # el tallo del brote la atraviesa
    Ic = C.I_esfera(58, 18, 36, 14, spec=0.3) * 0.55 + C.I_borde(capa, R=2.5, spec=0.3) * 0.5
    C.pieza(capa, C.color(np.clip(Ic, 0, 1), ESCARCHA, dither=0.35), perfil=ESCARCHA[5])
    for k in range(9):                                                                  # puntas de musgo que la atraviesan
        x = a0 + 4 + k * 5.2 + rnd.uniform(-1.2, 1.2)
        if abs(x - 64) < 3: continue
        y = top[int(x)] + 1.5; L = rnd.uniform(2, 3.5); ang = -math.pi / 2 + (x - 64) * 0.025 + rnd.uniform(-0.3, 0.3)
        mechon(C, x, y, ang, L, 1.1, MUSGO_H, MUSGO_H[6])
    for k, (m, p) in enumerate(C.piezas):                                          # las hojitas del brote, con el canto escarchado
        if p == MUSGO[6] and C.yy[m].mean() < 17:
            escarcha_sobre(C, m & ~(ndimage.shift(m.astype(float), (1.2, 0.6), order=0) > 0), 70 + k, 0.8, grano=False)
    puntas = musgo & ~(ndimage.shift(musgo.astype(float), (-1, 0), order=0) > 0) & (C.yy > top[None, :] + 5)   # puntas de los mechones
    escarcha_sobre(C, ndimage.binary_dilation(puntas, iterations=1) & musgo, 32, 0.6, grano=False)
    escarcha_sobre(C, musgo & (ruido(C, 33, 1.3) > 1.1) & ~capa & (C.yy > 30), 34, 0.55, grano=False)
    # capas de hielo que bajan por los costados, en lenguas
    Gi, dti = capa_hielo(C, roca, [(-4, 60), (0, 28), (40, 22), (41, 33), (35, 39), (32, 46), (33.5, 52), (31, 56), (27.5, 53), (25.5, 58),
                                    (27, 66), (24.5, 71), (20.5, 68), (16.5, 73), (14.5, 79), (10.5, 77.5), (-4, 79)], 41)
    Gd, dtd = capa_hielo(C, roca, [(132, 74), (130, 26), (88, 24), (91, 33), (97, 39), (96.5, 45), (98.5, 51), (101.5, 49.5), (103.5, 56),
                                    (104.5, 61), (107.5, 58.5), (110, 64), (111.5, 70), (114.5, 68), (118, 72.5), (132, 76)], 42)
    G = Gi | Gd
    burbujas(C, G, [(18, 52, 1.2), (20, 55, 0.8), (14, 66, 1.0), (106, 50, 1.1), (109, 53, 0.8), (113, 62, 0.9)])
    reflejo(C, Gi, [(12, 62), (16, 52), (23, 44), (31, 36)], HIELO[1], 1.2)
    reflejo(C, Gi, [(15, 55), (19, 48), (24, 43)], "#ffffff", 0.7)
    reflejo(C, Gd, [(97, 35), (104, 40), (110, 47), (115, 56)], HIELO[2], 1.0)
    reflejo(C, Gd, [(99, 36), (104, 39.5)], "#ffffff", 0.6)
    # carámbanos donde las lenguas de hielo acaban en un saliente
    for x, y, L, w, cx in [(31.2, 55, 7, 2.0, 0.3), (24.6, 70, 9, 2.3, -0.5), (8.5, 77.5, 10, 2.5, -0.7),
                           (103.6, 60, 6.5, 1.9, 0.3), (111.6, 69.5, 9, 2.3, 0.6), (117.8, 72, 6, 1.9, 0.2)]:
        carambano(C, x, y, L, w, cx)
    # escarcha en las cejas (la piedra frunce el ceño bajo una costra blanca), en los pómulos y en la base
    cejas = ceja_helada(C, [(36, 45.8), (46, 49.2), (58, 53.2)], 51) | ceja_helada(C, [(92, 45.8), (82, 49.2), (70, 53.2)], 52)
    escarcha_sobre(C, cejas & roca & ~G, 53, 0.9)
    pomulos = (C.elipse(42, 66.5, 5.5, 2.4) | C.elipse(86, 66.5, 5, 2.2)) & (ruido(C, 54, 0.9) > -0.4)
    escarcha_sobre(C, pomulos & roca, 55, 0.6)
    ru = ruido(C, 56, 1.1)
    base = roca & ~ndimage.binary_erosion(roca, iterations=3) & (C.yy > 85) & (ru > -0.5)
    base |= roca & (C.yy > 87.5) & (C.yy < 91) & (ru > 0.6) & ((C.xx < 40) | (C.xx > 88))
    escarcha_sobre(C, base, 57, 0.75)
    for k, (m, p) in enumerate(C.piezas):                                          # guijarros con su gorro de escarcha
        if p == ROCA[9] and k > 0:
            ys, xs = np.where(m); top = m & (C.yy < ys.min() + 2.2)
            escarcha_sobre(C, top, 60 + k, 0.85, grano=False)
    # parches de escarcha en la cara de la piedra que mira a la luz
    for cx, cy, rx, ry, s in [(18, 63, 5, 4, 61), (34, 80, 6, 3.5, 62), (96, 80, 5, 3, 63), (62, 38.5, 5, 2, 64)]:
        mm = roca & ~G & C.elipse(cx, cy, rx, ry) & (ruido(C, s, 1.0) + (1 - (((C.xx - cx) / rx) ** 2 + ((C.yy - cy) / ry) ** 2)) * 1.5 > 0.9)
        escarcha_sobre(C, mm, s, 0.6)
    # destellos del hielo
    for x, y in [(26, 41), (108, 44), (10, 70)]:
        C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], HIELO[2])
    return C


GUIONES = {"V_CUBITO": cubito}
