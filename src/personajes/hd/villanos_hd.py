# Todos los personajes a doble resolución con el método del cíclope (ver "Cómo se dibuja un villano"
# en el documento de diseño): detalle parejo, piezas integradas, volumen por forma real.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER
from hd import tonos
from hd2 import Comp, union_I, mechon, dedos, HIERRO, PIELH, PELAJE, MADERA, CUERO
from villanos_det import R

PAL = {}


def guardar(nombre, C):
    C.png().save(rutas.sprite_hd(nombre))


def tela(C, m, ramp, x0, periodo, amp=0.55, fase=0.0, base=None, spec=0.08):
    """Tela con pliegues verticales: la normal ondula de lado a lado, como una cortina."""
    ang = 2 * math.pi * (C.xx - x0) / periodo + fase
    nx = np.sin(ang) * amp - 0.2
    ny = np.zeros_like(nx) - 0.1
    I = C._I(nx, ny, np.ones_like(nx), spec=spec)
    if base is not None: I = I * 0.6 + base * 0.45
    return C.color(np.clip(I, 0, 1), ramp, dither=0.3)


# ---------------------------------------------------------------- el mago, de espaldas (112x144)
GRIS = tonos(["#e4e4ee", "#b4b4c2", "#8e8e9e", "#6c6c7c", "#4e4e5c", "#34343f", "#1e1e28"], 10)
CAPA = tonos(["#8e8ea6", "#64647a", "#4a4a60", "#343446", "#22222f", "#14141c"], 10)
PELO = tonos(["#fffcf4", "#ece4d2", "#c8bca4", "#9a8e78", "#6a604e"], 8)
PIELM = tonos(["#f6cca6", "#e0a982", "#c48a6a", "#8a4a40", "#5a2a24"], 8)
MAD_M = tonos(["#ecbc7c", "#c08646", "#966232", "#6c4420", "#40280e"], 8)


def mago():
    C = Comp(112, 144); rnd = random.Random(21)
    REM = tonos(["#8a7a9c", "#6a5c7c", "#4e4262", "#362c48", "#201a2e", "#140f1e"], 9)
    # ---- la capa: hombros redondeados, pliegues que nacen arriba y se abren hacia abajo, bajo ondulado
    fase = lambda x, y: 50 * (x - 56) / np.maximum(y - 30, 8) + 1.3 * np.sin(19 * (x - 56) / np.maximum(y - 30, 8) + 0.6)
    xs = np.arange(100, 11, -2.0)
    bajo = [(x, 138.6 + 2.6 * math.cos(float(fase(x, 139))) + 0.6 * math.sin(x * 0.7)) for x in xs]
    contorno = [(44, 58), (56, 57), (68, 58), (80, 60), (88, 64), (91.4, 71), (89.6, 78), (87, 83), (88.6, 92), (92, 106), (96, 122), (99, 134)]
    contorno += bajo + [(13, 134), (15.6, 120), (18.6, 104), (20.4, 90), (19.4, 79), (20.6, 70), (25, 63.6), (33, 59.6)]
    capa = C.poly(curva(contorno, 4))
    I_capa = _tela_capa(C, fase)
    C.pieza(capa, C.color(I_capa, CAPA, dither=0.3), perfil=CAPA[9])
    dobl = capa & ~np.roll(capa, -2, axis=0)                                         # grosor del dobladillo
    C.oscurece(dobl, 0.78)
    # ---- el remiendo: esquinas gastadas, sigue los pliegues y la costura va justo por su borde
    rem = _remiendo_mask(C, fase)
    ph = fase(C.xx, C.yy)
    I_rem = np.clip((I_capa - 0.42) * 1.9 + 0.52, 0, 1)                                   # la tela del remiendo cae con los mismos pliegues
    C.pieza(rem, C.color(I_rem, REM, dither=0.15))                                       # sin perfil: el borde es la costura
    cara_d = rem & (np.cos(ph) < -0.35)                                                    # la cara del pliegue que mira a la derecha, en sombra
    C.oscurece(cara_d, 0.8)
    C.oscurece(rem & ~ndimage.binary_erosion(rem) & (C.yy > 117), 0.85)                   # el bajo del remiendo se dobla hacia dentro
    borde = rem & ~ndimage.binary_erosion(rem)
    ys_, xs_ = np.where(borde); ang = np.arctan2(ys_ - 112, xs_ - 60); orden = np.argsort(ang)
    for k, i in enumerate(orden):
        if k % 3 != 2:
            x, y = xs_[i], ys_[i]
            C.px([(x, y)], "#c8b890" if I_capa[y, x] > 0.42 else "#8a7c60")
    C.px([(67, 105), (68, 104)], "#9a8a6c"); C.px([(52, 119)], "#9a8a6c")              # hilos sueltos en las esquinas
    # ---- el brazo sale de debajo de la capa: manga de la misma tela que la capa, blanda, con pliegues que la rodean
    MANGA = tonos(["#9a9ab2", "#727288", "#56566c", "#3e3e52", "#2a2a3a", "#181822"], 10)
    eje = curva([(85, 66), (88, 76), (90.6, 85), (93, 92.4)], 4, cerrada=False)
    manga = _tubo(C, eje, [5.2, 5.6, 6.1, 6.6], MANGA, f=1.12, spec=0.0, perfil=MANGA[9], dither=0.2)
    for cam_, f in (([(84.2, 80.6), (88.4, 79.4), (93.4, 77.8), (96, 79)], 0.74), ([(85.4, 88.6), (89.6, 86.8), (94.4, 85), (97.4, 86.4)], 0.72),
                    ([(87.8, 84), (91.4, 82.6), (94.6, 82)], 0.84)):                         # pliegues que rodean el brazo: surco con su loma encima
        pts_ = curva(cam_, 4, cerrada=False)
        for a, b in zip(pts_, pts_[1:]):
            C.oscurece(C.capsula(a, b, 0.75) & manga, f)
            C.tinte(C.capsula((a[0] - 0.3, a[1] - 1.4), (b[0] - 0.3, b[1] - 1.4), 0.7) & manga & ~C.capsula(a, b, 0.75), MANGA[1], 0.3)
    sol = C.poly(curva([(76, 60), (88, 64), (91.4, 71), (90, 75), (86.6, 77), (82.6, 75.6), (79, 70)], 6))   # la capa tapa el arranque del brazo
    C.pieza(sol & capa, C.color(I_capa, CAPA, dither=0.3), perfil=CAPA[9])
    for k, f in ((1.2, 0.62), (2.4, 0.78), (3.6, 0.9)):                                      # sombra de la capa sobre la manga, donde sale
        C.oscurece(manga & ~capa & ndimage.binary_dilation(sol & capa, iterations=int(k * 1.6)), f ** 0.5)
    hueco = C.elipse(93.8, 93.4, 5.6, 2.8, rot=-0.32)                                       # la boca de la manga, honda y en sombra
    C.pieza(hueco, C.color(np.clip(C.I_esfera(97, 95, 6, 3) * 0.22, 0, 1), MANGA, dither=0.1))
    C.tinte(C.elipse(93.8, 93.4, 5.6, 2.8, rot=-0.32) & ~C.elipse(94.4, 94.2, 5, 2.4, rot=-0.32) & (C.xx < 95), MANGA[1], 0.5)   # el canto del bajo coge luz
    # ---- el bastón: madera algo torcida con veta larga, nudos y dos collarines tallados
    xc = lambda y: 100 + 0.7 * math.sin(y / 21) + 0.4 * math.sin(y / 7.5)
    ys_b = np.arange(142, 26, -8.0)
    palo = _tubo(C, [(xc(y), y) for y in ys_b], [3.1 + 0.3 * math.sin(y / 11) for y in ys_b], MAD_M, spec=0.2, perfil=MAD_M[7], dither=0.15)
    for dx, y0, y1, tono in [(-1.6, 32, 66, 0.86), (-0.2, 40, 74, 0.88), (1.2, 30, 58, 0.86), (1.0, 60, 92, 0.86), (-1.4, 74, 114, 0.86), (0.4, 96, 140, 0.86), (-0.8, 116, 142, 0.88), (1.6, 104, 136, 0.86)]:
        pts_ = [(xc(y) + dx * (1 - 0.25 * math.sin((y - y0) / (y1 - y0) * math.pi)), y) for y in np.arange(y0, y1, 3.0)]   # la veta se abre y se cierra
        for a, b in zip(pts_, pts_[1:]):
            C.oscurece(C.capsula(a, b, 0.55) & palo, tono - 0.07)
            if dx < 0: C.tinte(C.capsula((a[0] - 0.9, a[1]), (b[0] - 0.9, b[1]), 0.4) & palo & ~C.capsula(a, b, 0.55), MAD_M[0], 0.25)
    for y0, r in ((70, 1.8), (118, 1.5)):                                              # nudos: bulto con anillo
        x0 = xc(y0) + 0.4
        C.pieza(C.elipse(x0, y0, r * 1.2, r * 1.5), C.color(C.I_esfera(x0 - 0.5, y0 - 0.6, r * 1.2, r * 1.5, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
        C.oscurece(C.elipse(x0 + 0.2, y0 + 0.3, r * 0.6, r * 0.8) & ~C.elipse(x0 + 0.2, y0 + 0.3, r * 0.3, r * 0.4), 0.72)   # anillo del nudo
    for y in (56, 124):
        x0 = xc(y)
        C.pieza(C.elipse(x0, y, 4.4, 2.2), C.color(C.I_esfera(x0 - 1, y - 0.8, 4.4, 2.4, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
        C.oscurece(C.elipse(x0 + 0.6, y + 1.6, 3.6, 0.8) & palo, 0.7)
    # ---- la mano en el bastón, desde atrás: dorso con nudillos, los dedos se pierden por detrás del palo
    mano = _mano_baston(C, palo)
    # el bajo de la manga cae por encima de la muñeca: la mano sale de dentro
    lab = manga & ~C.elipse(98.4, 100.2, 6.6, 5.0) & (C.yy > 86) & (C.xx > 86)
    lab_m = _tubo(C, eje, [5.2, 5.6, 6.1, 6.6], MANGA, f=1.12, spec=0.0, perfil=None, dither=0.2, solo=lab)
    filo = lab_m & ndimage.binary_dilation(mano & ~lab_m) & ~ndimage.binary_dilation(~(lab_m | mano))
    C.tinte(filo & (C.xx < 96), MANGA[0], 0.45); C.oscurece(filo & (C.xx >= 96), 0.8)
    C.oscurece(mano & ~lab_m & ndimage.binary_dilation(lab_m, iterations=2), 0.78)   # sombra del bajo sobre la mano
    # ---- el pomo: madera retorcida con garras que sujetan una piedra azul
    pomo = C.poly(curva([(94, 31), (92.4, 24), (93.6, 15.6), (97.6, 9.6), (103.4, 9.2), (107.8, 14), (108.2, 22), (105.6, 29), (102.6, 32)], 6))
    nxp = (C.xx - 100.5) / 9; nyp = (C.yy - 20) / 13
    Ip = C._I(nxp + 0.35 * np.sin((C.yy - 20) * 0.55 + (C.xx - 100) * 0.3), nyp, np.sqrt(np.clip(1 - nxp * nxp - nyp * nyp, 0.05, 1)), spec=0.2)
    C.pieza(pomo, C.color(Ip, MAD_M, dither=0.15), perfil=MAD_M[7])
    for cam_ in ([(95, 28), (96.5, 22), (99, 14), (102, 11)], [(104.4, 30), (106, 24), (106.4, 17)], [(99.4, 31), (100.6, 26)]):   # veta retorcida
        pts_ = curva(cam_, 5, cerrada=False)
        for a, b in zip(pts_, pts_[1:]):
            C.oscurece(C.capsula(a, b, 0.55) & pomo, 0.75)
            C.tinte(C.capsula((a[0] - 0.9, a[1] - 0.6), (b[0] - 0.9, b[1] - 0.6), 0.45) & pomo & ~C.capsula(a, b, 0.55), MAD_M[0], 0.35)
    C.oscurece(C.elipse(101, 18.4, 4.6, 5), 0.55)                                        # el engaste
    GEMA = tonos(["#f4fcff", "#9bdcff", "#3a8ad0", "#1e4f8c", "#102a50"], 8)
    Ig = np.clip(C.I_esfera(99.8, 17.2, 3.6, 4, spec=0.9, brillo=16) * 0.8 + 0.25 * (np.abs(C.xx - C.yy * 0.3 - 95) < 0.8), 0, 1)
    C.pieza(C.elipse(101, 18, 3.6, 4), C.color(Ig, GEMA, dither=0), perfil="#14284a")
    C.px([(99.6, 15.8), (100.4, 15.2)], "#ffffff")
    for a, m_, b in [((96.4, 21.6), (97, 17), (99.4, 14.2)), ((105.8, 22), (105.4, 17.4), (103, 14.4))]:   # garras de madera
        _tubo(C, [a, m_, b], [1.6, 1.3, 0.6], MAD_M, spec=0.25, perfil=MAD_M[7], dither=0)
    # ---- el pelo: mechones largos que salen de debajo del ala y caen sobre la capa
    _pelo_mago(C, rnd)
    # ---- el sombrero. Ala: cara de abajo en sombra, canto con grosor y cara de arriba con su caída
    C.pieza(_ala_mask(C, 56, 53, 45.6, 9), C.color(np.clip(C.I_esfera(50, 46, 50, 10) * 0.3, 0, 1), GRIS, dither=0.1), perfil=GRIS[9])
    canto = _ala_mask(C, 56, 51.6, 46, 9)
    C.pieza(canto, C.color(np.clip(C.I_cil_h(52, 2.5) * 0.55 + 0.1, 0, 1), GRIS, dither=0.1), perfil=GRIS[9])
    ala = _ala_mask(C, 56, 50, 46, 9)
    na = (C.xx - 56) / 50; nb = (C.yy - 50) / 12
    Ia = C._I(na * 0.5, nb * 0.4 - 0.45, np.ones_like(na), spec=0.1)
    Ia = ndimage.gaussian_filter(Ia, 0.8)                                                  # fieltro: transiciones suaves, sin damero
    C.pieza(ala, C.color(np.clip(Ia * 0.95, 0, 1), GRIS, dither=0.08), perfil=GRIS[9])
    C.oscurece(ala & C.elipse(70, 49, 22, 5.6), 0.82)                                    # sombra del cono sobre el ala
    C.oscurece(ala & C.elipse(66, 48.6, 16, 4.4), 0.88)
    # cono de fieltro, la punta doblada a un lado, con arrugas curvas
    cono = C.poly(curva([(31, 47.6), (34, 38), (38.6, 27), (43.4, 17), (44.6, 10), (41.4, 4.4), (38.6, 1.8), (45, 1.6), (52.4, 5.6), (60, 13.4), (68, 23.6), (75.4, 35), (80.4, 47.6), (56, 51.4)], 6))
    Ic = _cono_I(C, cono)
    C.pieza(cono, C.color(Ic, GRIS, dither=0.25), perfil=GRIS[9])
    for cam_, f in (([(37, 31), (46, 34.6), (57, 35.2), (67, 32.6)], 0.8), ([(43, 19), (51, 22.6), (59, 22.4)], 0.82), ([(52, 30), (60, 28.8), (70, 30.6)], 0.88),
                    ([(44.6, 9.6), (47.6, 12.6), (51, 13.4)], 0.8), ([(42, 4.6), (45.4, 6.4), (48.4, 9.6)], 0.86)):
        pts_ = curva(cam_, 6, cerrada=False)
        for a, b in zip(pts_, pts_[1:]):
            C.oscurece(C.capsula(a, b, 0.8) & cono, f)
            C.tinte(C.capsula((a[0] - 0.3, a[1] - 1.5), (b[0] - 0.3, b[1] - 1.5), 0.7) & cono & ~C.capsula(a, b, 0.8), GRIS[0], 0.32)
    # cinta: rodea el cono (más baja en el centro, que es lo que está más cerca), con el nudo por detrás
    yt = lambda x: 39.6 + 2.2 * np.sqrt(np.clip(1 - ((x - 56) / 25) ** 2, 0, 1))
    yb = lambda x: 46.4 + 2.8 * np.sqrt(np.clip(1 - ((x - 56) / 26) ** 2, 0, 1))
    cinta = cono & (C.yy >= yt(C.xx)) & (C.yy <= yb(C.xx))
    v = np.clip((C.yy - (yt(C.xx) + yb(C.xx)) / 2) / 3.6, -1, 1); u = np.clip((C.xx - 56) / 25, -1, 1)
    CINTA = tonos(["#7c7c8c", "#52525f", "#34343f", "#22222c", "#121218"], 8)
    C.pieza(cinta, C.color(C._I(u * 0.8, v * 0.7, np.sqrt(np.clip(1 - u * u * 0.64, 0.05, 1)), spec=0.25), CINTA, dither=0.15), perfil="#121218")
    for a, b in [((65.6, 46.4), (63.6, 54.4)), ((67.4, 46.4), (71, 53.4))]:                 # cabos del nudo con el corte en uve
        _tubo(C, curva([a, ((a[0] + b[0]) / 2 + 0.6, (a[1] + b[1]) / 2), b], 4, cerrada=False), [1.8, 1.6, 1.5], CINTA, spec=0.2, perfil="#121218", dither=0)
        C.px([b], CINTA[7])
    nudo_m, nudo_I = union_I(C, [(66.4, 45, 3.2, 2.8), (63.4, 44.2, 2.4, 2.2), (69.4, 44.4, 2.4, 2.2)], spec=0.25)
    C.pieza(nudo_m, C.color(nudo_I, CINTA, dither=0), perfil="#121218")
    C.oscurece(C.elipse(66.6, 45.4, 1, 1.4), 0.6)
    return C


def _tela_capa(C, fase):
    """Luz de la capa: espalda redonda, hombros que miran arriba y pliegues que se abren hacia abajo y se marcan más al caer."""
    ph = fase(C.xx, C.yy)
    amp = 0.12 + 0.62 * np.clip((C.yy - 70) / 60, 0, 1)
    nx = np.clip((C.xx - 56) / 48, -1, 1) * 0.7 + np.sin(ph) * amp
    hombro = np.clip((80 - C.yy) / 18, 0, 1)
    ny = -0.15 - hombro * 0.75
    for hx, hy in ((28, 70), (84, 70)):                                             # cada hombro, una masa redonda
        qx, qy = (C.xx - hx) / 14, (C.yy - hy) / 12; w = np.clip(1 - qx * qx - qy * qy, 0, 1)
        nx = nx * (1 - w) + qx * w * 1.1; ny = ny * (1 - w) + (qy * 1.1 - 0.2) * w
    return np.clip(C._I(nx, ny, np.ones_like(nx), spec=0.06) * (0.92 + 0.12 * np.cos(ph) * amp), 0, 1)


def _ala_mask(C, cx, cy, rx, ry):
    """Ala del sombrero vista desde atrás y algo de arriba: elipse cuyas puntas caen un poco (fieltro blando)."""
    th = np.linspace(0, 2 * math.pi, 64, endpoint=False)
    pts = [(cx + rx * math.cos(t), cy + ry * math.sin(t) + 2.6 * math.cos(t) ** 2) for t in th]
    return C.poly(pts)


def _cono_I(C, m):
    """Luz de un cono de fieltro: por cada fila, la normal gira de izquierda a derecha según el ancho del cono en esa fila."""
    I = np.zeros(m.shape)
    nx = np.zeros(m.shape); nz = np.ones(m.shape)
    for y in range(C.h):
        xs = np.where(m[y])[0]
        if len(xs) < 2: continue
        c = (xs[0] + xs[-1]) / 2 + 0.5; hw = (xs[-1] - xs[0]) / 2 + 1
        u = np.clip((np.arange(C.w) + 0.5 - c) / hw, -1, 1)
        nx[y] = u * 0.95; nz[y] = np.sqrt(np.clip(1 - u * u * 0.9, 0.05, 1))
    ny = np.zeros(m.shape) - 0.35
    return np.clip(C._I(nx, ny, nz, spec=0.12) * 0.75 + C.I_borde(m) * 0.25, 0, 1)


def _remiendo_mask(C, fase):
    """Remiendo cosido sobre la capa: sus lados siguen las líneas de los pliegues (que se abren hacia abajo),
    arriba y abajo se ondula con ellos y las esquinas están gastadas."""
    u = (C.xx - 56) / np.maximum(C.yy - 30, 8)                                    # coordenada a lo largo de la capa: constante en cada pliegue
    ph = fase(C.xx, C.yy)
    arriba = 105.6 + 1.1 * np.sin(ph) + 0.4 * np.sin(C.xx * 0.9)
    abajo = 119.2 + 1.4 * np.sin(ph) + 0.3 * np.sin(C.xx * 1.3 + 1)
    m = (u >= -0.044) & (u <= 0.15) & (C.yy >= arriba) & (C.yy <= abajo)
    return ndimage.gaussian_filter(m.astype(float), 1.0) > 0.52                     # esquinas redondeadas y gastadas


def _mano_baston(C, palo):
    """La mano del bastón vista desde atrás: dorso con sus tendones, la fila de nudillos que rodea el palo
    y los dedos que se van por detrás de él. La muñeca sale de la boca de la manga."""
    PIEL = tonos(["#fad6b4", "#eab894", "#d29a76", "#b07a5c", "#865a46", "#5c3e34", "#3a2828"], 10)
    nud = [(95.0, 2.1), (98.0, 2.2), (101.0, 2.1), (103.8, 1.8)]                 # índice arriba, meñique abajo
    xk = 102.6
    masas = [(95.8, 95.8, 3.0, 3.2), (98.6, 99.2, 4.6, 5.8)]                      # muñeca y dorso
    masas += [(xk, y, r * 1.1, r * 1.05) for y, r in nud]                          # nudillos
    masas += [(xk + 2.0, y + 0.5, r * 0.9, r * 0.9) for y, r in nud]               # la primera falange, que ya gira
    m, I = union_I(C, masas, spec=0.18, mezcla=0.6)
    C.pieza(m, C.color(I, PIEL, dither=0.12), perfil=PIEL[9])
    C.oscurece(m & C.elipse(93.8, 93.4, 6.2, 3.6, rot=-0.32), 0.8)                # sombra de la manga sobre la muñeca
    C.oscurece(m & (C.xx > xk + 2.4), 0.8)                                         # los dedos se van por detrás del palo
    C.oscurece(m & (C.xx > xk + 3.6), 0.82)
    for (y0, r0), (y1, r1) in zip(nud, nud[1:]):                                    # pliegue entre nudillo y nudillo
        ym = (y0 + y1) / 2 + 0.1
        C.oscurece(C.capsula((xk - 0.8, ym), (xk + 4.4, ym + 0.4), 0.55) & m, 0.68)
    for y, r in nud:
        C.tinte(C.elipse(xk - 0.6, y - 0.6, r * 0.6, r * 0.5) & m, PIEL[0], 0.55)   # brillo de cada nudillo
        C.px([(xk - 1.2, y - 1.0)], PIEL[0])
    for y, r in nud[:3]:                                                            # tendones: van de la muñeca a cada nudillo
        a, b = (96.4, 96.6 + (y - 98) * 0.25), (xk - 2.2, y)
        C.tinte(C.capsula(a, b, 0.5) & m, PIEL[1], 0.45)
        C.oscurece(C.capsula((a[0] + 0.3, a[1] + 1.2), (b[0], b[1] + 1.3), 0.45) & m, 0.9)
    bajo = palo & ~m & (C.yy > 104) & (C.yy < 109.5)                                # sombra del puño sobre el palo
    C.oscurece(bajo & (C.yy < 107), 0.66); C.oscurece(bajo & (C.yy >= 107), 0.84)
    return m


def _pelo_mago(C, rnd):
    """Melena blanca que sale de debajo del ala: mechones de largo y grosor distintos, agrupados, los de los lados
    caídos sobre los hombros, y la franja de arriba en la sombra del ala."""
    melena = C.poly(curva([(34, 52), (78, 52), (81, 62), (78, 74), (69, 83), (57, 86), (45, 83), (36, 74), (32, 62)], 6))
    C.pieza(melena, C.color(np.clip(C.I_esfera(50, 58, 32, 30) * 0.35 + 0.2, 0, 1), PELO, dither=0.2), perfil=PELO[7])
    # (raíz x, puntos de paso relativos, punta, ancho): primero los de los lados, luego los del centro, que tapan
    mech = [((33, 54), [(29, 64), (24.6, 73)], (22.4, 82), 3.4, 0.86),               # caído sobre el hombro izquierdo
            ((79, 54), [(83.4, 63), (87.6, 71)], (89, 80.6), 3.0, 0.72),              # caído sobre el hombro derecho
            ((36, 54), [(34.6, 66), (32, 75)], (31.6, 81), 2.4, 0.9),
            ((76, 54), [(77.4, 66), (80.6, 74)], (80, 79), 2.8, 0.78),
            ((40, 54), [(39.4, 68), (36.4, 80)], (37.6, 90), 4.4, 0.94),
            ((72, 54), [(73, 68), (74.8, 80)], (72.6, 88), 3.8, 0.82),
            ((45, 54), [(45.2, 66), (43, 76)], (44.4, 84), 2.6, 0.96),
            ((67.5, 54), [(68.4, 68), (67, 82)], (69.4, 94), 4.2, 0.86),
            ((49.6, 54), [(50.4, 70), (48.6, 84)], (50.6, 97), 4.8, 1.0),
            ((63, 54), [(62.4, 66), (64, 76)], (62.6, 84), 2.4, 0.9),
            ((56.6, 54), [(57.4, 70), (55.8, 86)], (58, 101), 5.0, 0.96),
            ((53, 54), [(52, 64), (53.8, 72)], (51.8, 78), 2.0, 1.0),                 # mechones finos sueltos por encima
            ((60.4, 54), [(61.8, 68), (60, 80)], (61.8, 90), 2.2, 0.94)]
    for raiz_, pasos, punta, ancho, f in mech:
        cam_ = curva([raiz_] + pasos + [punta], 5, cerrada=False)
        r0 = ancho / 2 + 0.5
        _tubo(C, cam_, lambda t, r0=r0: r0 * (1 - t ** 2.4) + 0.5, PELO, f=f, spec=0.22, perfil=PELO[6], dither=0.15)
        pts_ = [(p[0] - r0 * 0.35, p[1]) for p in cam_[len(cam_) // 4:len(cam_) * 3 // 4]]
        for a_, b_ in zip(pts_, pts_[1:]):
            C.tinte(C.capsula(a_, b_, 0.45), PELO[0], 0.45 * f)                    # hebra clara
    # sombra del ala: cae abajo a la derecha sobre la franja de arriba del pelo y sobre los hombros
    ala_b = _ala_mask(C, 56, 53, 45.6, 9)
    for k, f in ((1, 0.55), (2, 0.58), (3, 0.62), (4, 0.7), (5, 0.78), (6, 0.86), (7, 0.93)):
        som = ndimage.shift(ala_b.astype(float), (k, k * 0.45), order=0) > 0.5
        C.oscurece(som & ~ala_b & ~(ndimage.shift(ala_b.astype(float), (k - 1, (k - 1) * 0.45), order=0) > 0.5), f)
        C.oscurece(som & ~ala_b, 0.97)

# ---------------------------------------------------------------- utilidades comunes
def plano_color(C, color):
    return np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb(color), np.uint8)


def ojo(C, x, y, rx, ry, iris, pupila="#0c0806", brillo="#ffffff", rasgado=False, cuenca=None, parpado=None, ang=0.0):
    """Ojo legible: (cuenca) + globo o hueco + iris con degradado + pupila + brillo (+ párpado)."""
    if cuenca: C.pieza(C.elipse(x, y, rx + 1.6, ry + 1.4), plano_color(C, cuenca))
    di = np.sqrt(((C.xx - x) / rx) ** 2 + ((C.yy - y) / ry) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(iris):                                           # del centro (claro) al borde (oscuro)
        col[di >= k / len(iris)] = rgb(c)
    C.pieza(C.elipse(x, y, rx, ry), col)
    pr, pry = (rx * 0.28, ry * 0.75) if rasgado else (rx * 0.38, ry * 0.4)
    C.pieza(C.elipse(x + rx * 0.1, y + ry * 0.1, pr, pry), plano_color(C, pupila))
    C.px([(x - rx * 0.45, y - ry * 0.4)], brillo)
    if parpado:
        lid = C.poly([(x - rx - 1.5, y - ry * 0.2 + ang), (x - rx * 0.3, y - ry - 1.4 + ang * 0.5), (x + rx + 1.5, y - ry * 0.6 - ang), (x + rx + 1.5, y - ry * 0.05 - ang), (x - rx * 0.2, y - ry * 0.45), (x - rx - 1.5, y + ry * 0.25 + ang)])
        C.pieza(lid, C.color(C.I_borde(lid, spec=0.2), parpado), perfil=parpado[-1])


def llama(C, x, y, w, h, lean=0.0):
    """Lengua de fuego: base ancha, punta que se inclina; color por altura y núcleo claro."""
    m = C.poly([(x - w, y), (x - w * 0.8, y - h * 0.35), (x - w * 0.35 + lean * 0.6, y - h * 0.7), (x + lean, y - h), (x + w * 0.45 + lean * 0.5, y - h * 0.6), (x + w * 0.9, y - h * 0.3), (x + w, y)])
    t = np.clip((y - C.yy) / h, 0, 1)
    nuc = C.poly([(x - w * 0.5, y), (x + lean * 0.5, y - h * 0.55), (x + w * 0.5, y)])
    col = np.zeros((C.h, C.w, 3), np.uint8)
    ext = ["#fff3a6", "#ffc23d", "#ff8a2a", "#f2561d", "#c9281f", "#8a1f17"]
    idx = np.clip((t * (len(ext) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.6).astype(int), 0, len(ext) - 1)
    col[...] = np.array([rgb(c) for c in ext])[np.clip(idx + 1, 0, len(ext) - 1)]
    col[nuc] = np.array([rgb(c) for c in ext])[np.clip(idx[nuc] - 1, 0, len(ext) - 1)]
    C.pieza(m, col)


def grietas_ardientes(C, m, trazos, ancho=1.4, alcance=6):
    br = np.zeros(m.shape, bool)
    for pts in trazos:
        for a, b in zip(pts, pts[1:]): br |= C.capsula(a, b, ancho / 2)
    br &= m
    d = ndimage.distance_transform_edt(~br); halo = m & (d < alcance) & ~br
    f = np.clip(1 - d / alcance, 0, 1)[halo] * 0.55
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb("#c8401a")) * f[:, None]).astype(np.uint8)
    C.rgb[br] = rgb("#f2701f")
    C.rgb[br & ndimage.binary_erosion(br)] = rgb("#ffb43c")
    C.rgb[ndimage.binary_erosion(br, iterations=2)] = rgb("#ffe27a")


ROCA = tonos(["#d0c8b8", "#a89e8c", "#827868", "#605848", "#423c32", "#28241e"], 10)
MUSGO = tonos(["#b8dc70", "#86b048", "#5a8434", "#3a5a26", "#223818"], 7)


# ---------------------------------------------------------------- T05 piedrecita gruñona (128x96)
def piedrecita():
    C = Comp(128, 96); rnd = random.Random(5)
    # la roca: caras planas (facetas) que reciben la luz cada una a su manera
    roca = C.poly([(8, 92), (10, 70), (20, 46), (38, 30), (60, 24), (84, 28), (104, 42), (116, 62), (120, 92)])
    caras = [(30, 50), (58, 36), (88, 42), (24, 76), (52, 64), (84, 66), (108, 78), (64, 86)]
    S = np.array(caras, float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    normales = [(-0.6, -0.6), (-0.1, -0.9), (0.5, -0.6), (-0.8, 0.1), (-0.2, -0.3), (0.4, -0.1), (0.8, 0.2), (0.1, 0.6)]
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for k, (a, b) in enumerate(normales): nx[cel == k] = a; ny[cel == k] = b
    I = C._I(nx, ny, np.ones_like(nx) * 0.9, spec=0.1) * 0.75 + C.I_borde(roca) * 0.35
    C.pieza(roca, C.color(np.clip(I, 0, 1), ROCA, dither=0.4), perfil=ROCA[9])
    arista = roca & ((ds[..., 1] - ds[..., 0]) < 1.2)
    C.rgb[arista & (C.yy < 60)] = rgb(ROCA[1]); C.rgb[arista & (C.yy >= 60)] = rgb(ROCA[7])
    ys, xs = np.where(roca)                                                    # poros y motas de mineral
    for _ in range(160):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([ROCA[7], ROCA[8], ROCA[2], "#b0a8c0"]))
    for pts in [[(26, 60), (32, 66), (30, 74)], [(96, 52), (92, 60), (97, 66)], [(70, 74), (76, 80)]]:   # grietas
        C.trazo(pts, ROCA[9], solo=roca); C.trazo([(x + 1, y) for x, y in pts], ROCA[1], solo=roca)
    # cejas: dos salientes de roca fruncidos, que dan sombra a los ojos
    for x0, d_ in ((48, 1), (80, -1)):
        # la ceja es la propia roca tallada: arista clara arriba, sombra profunda debajo
        C.oscurece(C.elipse(x0 - 1 * d_, 56, 10, 5) & roca, 0.55)
        C.oscurece(C.elipse(x0 - 1 * d_, 56, 7, 3) & roca, 0.8)
        C.trazo([(x0 - 12 * d_, 45), (x0 - 4 * d_, 48), (x0 + 8 * d_, 51)], ROCA[0], solo=roca)
        C.trazo([(x0 - 12 * d_, 46), (x0 - 4 * d_, 49), (x0 + 8 * d_, 52)], ROCA[2], solo=roca)
        C.trazo([(x0 - 11 * d_, 50), (x0 + 7 * d_, 54)], ROCA[8], solo=roca)
        ojo(C, x0 - 1 * d_, 57, 3.2, 1.8, ["#ffe27a", "#ffb43c", "#c8601a"], rasgado=False)
    # boca: grieta torcida con el borde de abajo iluminado
    C.trazo([(52, 74), (58, 72), (66, 73), (74, 71)], "#14100c"); C.trazo([(53, 75), (73, 72.5)], ROCA[6])
    C.trazo([(54, 76), (72, 73.6)], ROCA[2])
    # musgo arriba: mata con hebras, y una ramita
    for k in range(30):
        x = 44 + rnd.uniform(0, 38); y = 28 + abs(x - 62) * 0.18 + rnd.uniform(-1, 2)
        mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(2, 4.5), 1.6, MUSGO, MUSGO[6], solo=None)
    for k in range(16):
        x = 46 + rnd.uniform(0, 34); y = 30 + abs(x - 62) * 0.2
        mechon(C, x, y, math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(3, 8), 1.4, MUSGO, MUSGO[6])
    C.trazo([(64, 24), (66, 16), (63, 12)], MADERA[4]); C.px([(66, 16), (68, 14)], MUSGO[1])
    # guijarros a los pies
    for x, y, r in [(4, 92, 3), (122, 91, 3.4), (14, 94, 2), (112, 94, 2.2)]:
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 1, y - 1, r * 1.3, r, spec=0.3), ROCA, dither=0.1), perfil=ROCA[9])
    return C


# ---------------------------------------------------------------- T07 cazo con patas (128x116)
def cazo():
    C = Comp(128, 116); rnd = random.Random(7)
    # mango de madera por detrás, con tiras de cuero y un aro de hierro para colgarlo
    mango = C.capsula((96, 56), (120, 54), 4.6)
    C.pieza(mango, C.color(C.I_cil((96, 56), (120, 54), 4.6, spec=0.3), MADERA), perfil=MADERA[6])
    for x in (102, 108):
        t = C.capsula((x, 50), (x + 1, 61), 2)
        C.pieza(t, C.color(C.I_cil((x, 50), (x + 1, 61), 2, spec=0.2), CUERO, dither=0), perfil=CUERO[5])
    aro = C.elipse(124, 55, 4.2, 5.4) & ~C.elipse(124, 55, 2, 3.2)
    C.pieza(aro, C.color(C.I_esfera(123, 54, 4.2, 5.4, spec=0.5), HIERRO), perfil=HIERRO[9])
    # patas de hierro forjado: cilindros con anillo y pie de garra, que nacen bajo la panza
    for x0 in (36, 62, 88):
        a, b = (x0, 84), (x0 - 1, 104)
        C.pieza(C.capsula(a, b, 4.4, 3.4), C.color(C.I_cil(a, b, 4.4, spec=0.35), HIERRO), perfil=HIERRO[9])
        C.pieza(C.elipse(x0 - 0.5, 96, 5.2, 2.2), C.color(C.I_esfera(x0 - 1, 95.4, 5.2, 2.2, spec=0.5), HIERRO, dither=0), perfil=HIERRO[9])
        C.pieza(C.elipse(x0 - 1, 108, 6.4, 3.4), C.color(C.I_esfera(x0 - 2, 107, 6.4, 3.4, spec=0.3), HIERRO), perfil=HIERRO[9])
        for dx in (-5, -1, 3):
            dm = C.capsula((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, 1)
            C.pieza(dm, C.color(C.I_cil((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, spec=0.4), HIERRO, dither=0), perfil=HIERRO[9])
    # el cuerpo: cilindro panzudo; hollín abajo, óxido en manchas, abolladura con su luz
    cuerpo = C.poly([(14, 46), (114, 46), (110, 78), (98, 90), (30, 90), (18, 78)])
    nx = np.clip((C.xx - 64) / 52, -1, 1); ny = np.clip((C.yy - 60) / 44, -1, 1) * 0.6
    I = C._I(nx, ny, np.sqrt(np.clip(1 - nx * nx, 0.05, 1)), spec=0.5, brillo=16)
    C.pieza(cuerpo, C.color(I, HIERRO), perfil=HIERRO[9])
    for k, y0 in enumerate(range(66, 92, 4)):                                   # hollín que sube degradado desde abajo
        banda = cuerpo & (C.yy >= y0) & (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < 0.25 + k * 0.12)
        C.oscurece(banda, 0.86)
    for cx_, cy_ in [(34, 70), (86, 62), (70, 82)]:
        for _ in range(26):
            x, y = cx_ + rnd.randint(-5, 5), cy_ + rnd.randint(-3, 3)
            if cuerpo[y, x]: C.px([(x, y)], rnd.choice(["#8a4a2c", "#a85a30", "#6a3020", "#c87040"]))
    ab = C.elipse(60, 76, 4.4, 3.2)
    C.oscurece(ab & (C.xx > 59), 0.7); C.px([(57, 74), (58, 73)], HIERRO[1])
    # remaches de la costura y reborde con labio
    for x in (24, 46, 82, 104):
        C.pieza(C.elipse(x, 54, 1.8, 1.8), C.color(C.I_esfera(x - 0.5, 53.5, 1.8, 1.8, spec=0.8), HIERRO, dither=0), perfil=HIERRO[8])
    borde = C.elipse(64, 44, 52, 7)
    C.pieza(borde, C.color(C.I_esfera(60, 40, 54, 10, spec=0.6), HIERRO), perfil=HIERRO[9])
    boca = C.elipse(64, 43.5, 46, 4.6)
    C.pieza(boca, plano_color(C, "#0e0c14"))
    resplandor = C.elipse(64, 44.5, 34, 3)
    C.tinte(resplandor, "#cc6a1a", 0.35)
    for x0 in (50, 78):                                                        # ojos de brasa en la oscuridad
        ojo(C, x0, 44, 4, 2, ["#fffbe0", "#ffe27a", "#ffb43c", "#cc3a1a"], rasgado=True)
    # tapa ladeada: disco con canto, ribete brillante y pomo de madera torneada
    tapa = C.elipse(62, 34, 48, 7.5, rot=-0.06)
    C.pieza(tapa, C.color(C.I_esfera(56, 28, 52, 14, spec=0.6), HIERRO), perfil=HIERRO[9])
    C.trazo([(18, 36), (60, 32), (106, 28)], HIERRO[0], solo=tapa)
    cup = C.elipse(62, 30, 22, 6)
    C.pieza(cup, C.color(C.I_esfera(58, 26, 24, 9, spec=0.6), HIERRO), perfil=HIERRO[9])
    pomo = C.capsula((62, 24), (62, 14), 3.2)
    C.pieza(pomo, C.color(C.I_cil((62, 24), (62, 14), 3.2, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 12, 5.4, 4), C.color(C.I_esfera(61, 11, 5.4, 4, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 20, 4.4, 1.6), C.color(C.I_esfera(61, 19.5, 4.4, 1.6, spec=0.4), MADERA, dither=0), perfil=MADERA[6])
    # vapor que se escapa por la rendija
    for pts in [[(16, 34), (12, 28), (15, 22), (11, 16)], [(106, 28), (110, 22), (107, 16), (111, 10)]]:
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            C.pieza(C.capsula(a, b, 2 - k * 0.5, 1.6 - k * 0.5), C.color(C.I_cil(a, b, 2, spec=0.1), tonos(["#d8d4e4", "#a8a2bc", "#7a7490"], 5), dither=0.4))
    return C


# ---------------------------------------------------------------- T12 escarabajo de hojalata (128x96)
HOJA = tonos(["#ffffff", "#dce4f0", "#aab6c8", "#7c889e", "#566078", "#3a4256", "#22283a"], 10)
ACERO = tonos(["#e8eef8", "#aab6c8", "#7c889e", "#566078", "#3a4256", "#262c3e", "#161a26"], 10)


def escarabajo():
    C = Comp(128, 96); rnd = random.Random(12)
    LATON = tonos(R["oro"] + ["#5a3808"], 9)
    # patas: fémur, tibia y tarso con garra; nacen tapadas por el cuerpo y las del lado derecho van en sombra
    for d, f in ((1, 1.0), (-1, 0.6)):                                              # d=1: lado izquierdo (a la luz); d=-1: derecho, en sombra
        X = lambda x: 64 + d * (x - 64)
        for base, rod, tob, pie in [((44, 30), (14.5, 16), (8.6, 30), (5.4, 40)), ((44, 48), (12.5, 40.5), (6.6, 56), (4.4, 67)), ((50, 66), (22.5, 61.5), (16.4, 78), (13.4, 89.4))]:
            _pata_lata(C, (X(base[0]), base[1]), (X(rod[0]), rod[1]), (X(tob[0]), tob[1]), (X(pie[0]), pie[1]), d, f)
    patas = C.dueno >= 0
    # cabeza: redondeada, de acero más oscuro, metida bajo el pronoto
    cab_m, cab_I = union_I(C, [(64, 81, 15, 9), (54.5, 84, 7, 6), (73.5, 84, 7, 6), (64, 87.5, 9, 4.5)], spec=0.5)
    C.pieza(cab_m, C.color(np.clip(cab_I * 0.95, 0, 1), ACERO), perfil=ACERO[9])
    # mandíbulas: dos ganchos que se afinan hacia dentro
    for d in (-1, 1):
        cam = curva([(64 + d * 7, 87), (64 + d * 8.6, 91), (64 + d * 6.8, 94), (64 + d * 4, 94.8)], 5, cerrada=False)
        _tubo(C, cam, [2.8, 2.2, 1.4, 0.5], ACERO, f=0.95 if d < 0 else 0.8, spec=0.6, perfil=ACERO[9], dither=0)
    # pronoto: escudo entre la cabeza y los élitros, con su reborde
    pro = C.poly(curva([(40, 65), (46, 59), (64, 56.5), (82, 59), (88, 65), (85, 71), (76, 74.6), (64, 75.6), (52, 74.6), (43, 71)], 8))
    nx = (C.xx - 62) / 27; ny = (C.yy - 62) / 15
    I = _metal(C, nx, ny, np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.04, 1)))
    C.pieza(pro, C.color(I, HOJA, dither=0.06), perfil=HOJA[9])
    _bordon(C, pro, 2.2, HOJA)
    # élitros: dos chapas abombadas, con una costura central de pestaña doblada y remachada
    el_m = C.poly(curva([(64, 13), (80, 14.5), (94, 21), (101, 32), (102, 43), (98, 54), (89, 61), (77, 64.5), (64, 65.5), (51, 64.5), (39, 61), (30, 54), (26, 43), (27, 32), (34, 21), (48, 14.5)], 8))
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for d in (-1, 1):
        lado = (C.xx - 64) * d >= 0
        ex = (C.xx - (64 + d * 13)) / 26; ey = (C.yy - 36) / 32
        nx[lado] = ex[lado]; ny[lado] = ey[lado]
    for x0, y0, r, k in [(44, 33, 5.0, 0.68), (84, 47, 4.4, 0.6)]:      # abolladuras: la normal se hunde hacia dentro
        qx, qy = (C.xx - x0) / r, (C.yy - y0) / r; q2 = qx * qx + qy * qy
        dent = np.clip(1 - q2, 0, 1) ** 1.2 * k
        nx -= qx * dent; ny -= qy * dent
    nz = np.sqrt(np.clip(1 - np.clip(nx * nx + ny * ny, 0, 0.97), 0.03, 1))
    I = _metal(C, nx, ny, nz, spec=0.0)
    C.pieza(el_m, C.color(I, HOJA, dither=0.06), perfil=HOJA[9])
    _bordon(C, el_m, 2.4, HOJA)
    for x, y, f in ((39.6, 21.6, 1.0), (73.2, 19.4, 0.55), (44.6, 36.4, 0.6)):         # especulares pequeños y nítidos (el último, en el labio de la abolladura)
        C.tinte(C.elipse(x, y, 1.9, 1.3) & el_m, "#eef2fa", 0.4 * f)
        C.tinte(C.elipse(x, y, 1.0, 0.7) & el_m, "#ffffff", 0.95 * f)
    reb = el_m & (C.xx > 70) & (C.yy > 46) & ~ndimage.binary_erosion(el_m, iterations=3)   # luz rebotada tenue abajo a la derecha
    C.tinte(reb & ndimage.binary_erosion(el_m, iterations=1), "#8aa4c8", 0.14)
    # las patas nacen por debajo de la chapa: sombra de contacto alrededor del caparazón
    casco = el_m | pro
    anillo_prev = casco
    for it, f in ((1, 0.58), (2, 0.7), (3, 0.84)):
        anillo = ndimage.binary_dilation(casco, iterations=it)
        C.oscurece(patas & anillo & ~anillo_prev, f); anillo_prev = anillo
    # la costura: pestaña doblada que sobresale, con remaches de cabeza redonda
    pest = _tubo(C, curva([(64, 13), (64.3, 40), (64, 61.4)], 6, cerrada=False), [3.2, 3.4, 3.0], HOJA, f=1.0, spec=0.6, brillo=40, dither=0.06, solo=el_m)
    C.oscurece(C.capsula((65.6, 15), (65.6, 62), 0.5) & pest, 0.8)                  # el doblez de la chapa
    for y, dx in ((20, 0), (29.6, 0.3), (39.2, 0.3), (48.8, 0.2), (58.2, 0)):
        _remache(C, 64 + dx, y, 2.2, HOJA[2:] + [HOJA[-1]] * 2)
    # llave de cuerda: vástago de latón con su collarín sobre la chapa y dos anillas
    _tubo(C, [(64, 15), (64, 8)], [1.7, 1.7], LATON, spec=0.6, perfil=LATON[8], dither=0)
    for d in (-1, 1):
        _aro(C, 64 + d * 6.4, 5, 6.2, 4, 2.6, 1.5, LATON, perfil=LATON[8])
    C.pieza(C.elipse(64, 8, 2.6, 1.6), C.color(C.I_esfera(63.4, 7.4, 2.6, 1.6, spec=0.6), LATON, dither=0), perfil=LATON[8])
    col = C.elipse(64, 14.5, 4.6, 2.2)
    C.pieza(col, C.color(np.clip(C.I_esfera(63, 13.5, 4.6, 2.4, spec=0.7, brillo=20), 0, 1), LATON, dither=0), perfil=LATON[8])
    C.oscurece(C.elipse(64, 13.6, 1.8, 0.9), 0.5)                                    # el agujero por donde entra el vástago
    # cuerno: cono de acero que nace de la cabeza, pulido y con brillo
    _cuerno(C, cab_m, pro)
    # ojos: cuenca hundida, cerco de chapa remachado, lente ámbar con degradado, pupila y brillo
    for x0 in (55, 73):
        _ojo_lata(C, x0, 84)
    return C


def _cuerno(C, cab_m, pro):
    """Cuerno de acero: cono que nace ancho de la frente y se afila hacia atrás, curvado; brillo especular en su
    lado izquierdo y sombra proyectada abajo a la derecha sobre el pronoto y la cabeza."""
    cam = curva([(64, 86), (63.6, 79.4), (62, 73.4), (58.8, 68.4)], 6, cerrada=False)
    radio = lambda t: 5.6 * (1 - t) ** 1.3 + 0.3
    sombra = np.zeros((C.h, C.w), bool)
    rs = [radio(i / (len(cam) - 1)) for i in range(len(cam))]
    for (a, b), r0, r1 in zip(zip(cam, cam[1:]), rs, rs[1:]):
        sombra |= C.capsula((a[0] + 2.8, a[1] + 1.6), (b[0] + 3.4, b[1] + 2.0), r0 * 0.95, r1 * 0.95)
    C.oscurece(sombra & (pro | cab_m), 0.52)
    m = _tubo(C, cam, rs, ACERO, spec=0.5, brillo=30, perfil=ACERO[9], dither=0.08)
    for i, (a, b) in enumerate(zip(cam, cam[1:])):                                       # especular: un filo nítido en el lado izquierdo
        if i > len(cam) * 0.75: break
        r = rs[i]
        C.tinte(C.capsula((a[0] - r * 0.45, a[1]), (b[0] - rs[i + 1] * 0.45, b[1]), 0.45) & m, "#ffffff", 0.7)
    C.oscurece(m & ~ndimage.binary_erosion(m) & (C.xx > np.interp(C.yy, [p[1] for p in cam[::-1]], [p[0] for p in cam[::-1]])), 0.8)
    C.oscurece(C.elipse(64, 86.4, 6.2, 2.0) & cab_m & ~m, 0.75)                     # donde el cuerno se funde con la cabeza


def _metal(C, nx, ny, nz, spec=0.95, brillo=44):
    """Chapa pulida: luz difusa suave, un reflejo del cielo arriba y del suelo abajo con su línea de horizonte
    oscura, y un especular pequeño y nítido (no quemado)."""
    n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
    dif = C._I(nx / n, ny / n, nz / n, amb=0.2)
    t = ny / n
    cielo = np.clip(-t * 1.6 + 0.1, 0, 1) * 0.9                                   # mira arriba: refleja cielo
    suelo = np.clip(t * 1.4 - 0.25, 0, 1) * 0.45                                  # mira abajo: refleja el suelo, más apagado
    horiz = np.exp(-((t - 0.12) / 0.14) ** 2) * 0.22                              # banda oscura del horizonte
    I = dif * 0.56 + cielo * 0.26 + suelo * 0.25 - horiz * 0.8 + 0.1
    from hd2 import LUZ
    hx, hy, hz = LUZ[0], LUZ[1], LUZ[2] + 1; hn = math.sqrt(hx * hx + hy * hy + hz * hz)
    sp = np.clip((nx * hx + ny * hy + nz * hz) / n / hn, 0, 1) ** brillo
    return np.clip(np.minimum(I, 0.88) + spec * sp, 0, 1)                            # sin quemar: solo el especular llega al blanco


def _bordon(C, m, grosor, ramp):
    """Borde de la chapa doblado hacia dentro: un tubito fino que coge luz arriba a la izquierda."""
    d = ndimage.distance_transform_edt(m)
    banda = m & (d <= grosor)
    g = ndimage.gaussian_filter(d, 1.0); gy, gx = np.gradient(g)
    gn = np.sqrt(gx * gx + gy * gy) + 1e-6; ox, oy = -gx / gn, -gy / gn                 # hacia fuera
    u = np.clip(1 - d / grosor * 2, -1, 1)                                          # fuera (+1) .. dentro (-1)
    I = C._I(ox * u, oy * u, np.sqrt(np.clip(1 - u * u, 0.02, 1)), amb=0.2, spec=0.6, brillo=20)
    w = np.clip(0.5 - 0.5 * (ox + oy) / 1.41, 0, 1)                                     # 1 arriba a la izquierda, 0 abajo a la derecha
    I = I * (0.45 + 0.55 * w)                                                        # el canto que da la espalda a la luz no brilla
    C.rgb[banda] = C.color(I, ramp, dither=0.06)[banda]
    C.oscurece(m & (d > grosor) & (d <= grosor + 1.2), 0.88)                      # el surco donde se dobla


def _remache(C, x, y, r, ramp=None):
    ramp = ramp or HOJA
    C.pieza(C.elipse(x, y, r, r), C.color(C.I_esfera(x - 0.4, y - 0.4, r, r, spec=0.9, brillo=20), ramp, dither=0))
    C.px([(x - 0.6, y - 0.6)], "#ffffff")


def _aro(C, cx, cy, rx, ry, rxi, ryi, ramp, perfil=None):
    """Anilla de metal (un toro visto de frente): luz y sombra a los dos lados del aro y especular arriba a la izquierda."""
    m = C.elipse(cx, cy, rx, ry) & ~C.elipse(cx, cy, rxi, ryi)
    ang = np.arctan2((C.yy - cy) / ry, (C.xx - cx) / rx)
    dist = np.sqrt(((C.xx - cx) / rx) ** 2 + ((C.yy - cy) / ry) ** 2)
    di = (rxi / rx + ryi / ry) / 2
    u = np.clip((dist - di) / (1 - di) * 2 - 1, -1, 1)
    I = C._I(np.cos(ang) * u, np.sin(ang) * u, np.sqrt(np.clip(1 - u * u, 0.02, 1)), spec=0.8, brillo=18)
    C.pieza(m, C.color(I, ramp, dither=0), perfil=perfil)
    return m


def _ojo_lata(C, x, y):
    cuenca = C.elipse(x, y, 4.6, 4)
    C.pieza(cuenca, C.color(np.clip(C.I_esfera(x + 1, y + 1, 4.6, 4) * 0.35, 0, 1), ACERO, dither=0))
    _aro(C, x, y, 4.4, 3.9, 3.1, 2.7, ACERO, perfil=ACERO[9])                         # cerco de chapa
    di = np.sqrt(((C.xx - x + 0.6) / 3) ** 2 + ((C.yy - y + 0.6) / 2.7) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#fff0a8", "#ffcf5a", "#f09a2a", "#c0601a", "#6a3010"]):
        col[di >= k * 0.24] = rgb(c)
    lente = C.elipse(x, y, 3.1, 2.7)
    C.pieza(lente, col)
    C.pieza(C.elipse(x + 0.3, y + 0.4, 1.1, 1.3), plano_color(C, "#1a0a06"))
    C.px([(x - 1.4, y - 1.2)], "#ffffff"); C.px([(x - 0.4, y - 1.6)], "#fff6d8")
    C.oscurece(lente & (C.yy < y - 1.2), 0.78)                                        # el cerco da sombra arriba
    _remache(C, x - 3.6, y - 2.6, 0.9, ACERO)


def _pata_lata(C, base, rod, tob, pie, d, f):
    """Pata de escarabajo de lata: fémur grueso, rodilla, tibia que se afina, tarso de tres artejos y garra."""
    _tubo(C, [base, ((base[0] + rod[0]) / 2, (base[1] + rod[1]) / 2 - 1.5), rod], [3.6, 3.2, 2.5], HOJA, f=f, spec=0.6, brillo=20, perfil=HOJA[9], dither=0.15)
    C.pieza(C.elipse(rod[0], rod[1], 2.8, 2.8), C.color(C.I_esfera(rod[0] - 0.6, rod[1] - 0.6, 2.8, 2.8, spec=0.7) * f, HOJA, dither=0), perfil=HOJA[9])
    _tubo(C, [rod, tob], [2.5, 1.6], HOJA, f=f, spec=0.6, brillo=20, perfil=HOJA[9], dither=0.15)
    dx, dy = pie[0] - tob[0], pie[1] - tob[1]
    for k, (t0, t1, r) in enumerate([(0.0, 0.36, 1.6), (0.36, 0.68, 1.4), (0.68, 0.95, 1.2)]):   # artejos del tarso
        a = (tob[0] + dx * t0, tob[1] + dy * t0); b = (tob[0] + dx * t1, tob[1] + dy * t1)
        _tubo(C, [a, b], [r, r * 0.8], HOJA, f=f * 0.95, spec=0.6, perfil=HOJA[9], dither=0)
    L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    for s in (-1, 1):                                                                # garra: dos uñas curvas
        a = (pie[0], pie[1]); m_ = (pie[0] + ux * 2 + s * uy * 1.6, pie[1] + uy * 2 - s * ux * 1.6); b = (pie[0] + ux * 3.4 + s * uy * 0.8, pie[1] + uy * 3.6 - s * ux * 0.6)
        _tubo(C, [a, m_, b], [1.0, 0.7, 0.3], ACERO, f=f, spec=0.6, dither=0)

LADR = tonos(["#f0a880", "#cc7658", "#a8523e", "#7e3630", "#552228", "#36141c"], 8)
CARB = tonos(["#7a6e7e", "#56495c", "#3c3244", "#28202e", "#18121e", "#0c080e"], 9)
LOSA = tonos(["#e0dce8", "#b4b0c4", "#8a869e", "#646078", "#444056", "#2a2838"], 9)


def curva(pts, n=12, cerrada=True):
    """Spline de Catmull-Rom: convierte unos pocos puntos de control en un contorno suave."""
    P = list(pts); out = []
    N = len(P) if cerrada else len(P) - 1
    for i in range(N):
        if cerrada:
            p0, p1, p2, p3 = P[(i - 1) % len(P)], P[i], P[(i + 1) % len(P)], P[(i + 2) % len(P)]
        else:
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not cerrada: out.append(P[-1])
    return out


def lengua(C, x, y, w, h, lean=0.0, onda=0.0):
    """Lengua de fuego de contorno curvo: se ondula al subir; núcleo caliente abajo y en el eje."""
    ctrl = [(x - w, y + 1), (x - w * 0.85 + lean * 0.15, y - h * 0.28), (x - w * 0.45 + lean * 0.5 + onda, y - h * 0.62),
            (x + lean, y - h), (x + w * 0.25 + lean * 0.65 - onda, y - h * 0.5), (x + w * 0.8 + lean * 0.2, y - h * 0.22), (x + w, y + 1)]
    m = C.poly(curva(ctrl, 10))
    if not m.any(): return m
    t = np.clip((y - C.yy) / h, 0, 1)
    eje = x + lean * t ** 1.3 + onda * np.sin(t * math.pi) * 0.7
    lado = np.abs(C.xx - eje) / np.maximum(0.8, w * (1 - t) ** 0.8)
    calor = np.clip(1 - t * 0.85 - lado * 0.55 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.18, 0, 1)
    pal = ["#7a1410", "#b8261a", "#e04a1a", "#f27a22", "#ffad38", "#ffd860", "#fff4b0"]
    idx = np.clip((calor * (len(pal) - 0.01)).astype(int), 0, len(pal) - 1)
    C.pieza(m, np.array([rgb(c) for c in pal])[idx].astype(np.uint8))
    return m


# ---------------------------------------------------------------- T01 diablillo de la chimenea (128x128)
def diablillo():
    C = Comp(128, 128); rnd = random.Random(1)
    # cuerpo encorvado de hollín, por detrás del remate, con brasas en las grietas
    cuerpo = C.poly(curva([(36, 76), (39, 60), (52, 51), (76, 51), (89, 60), (92, 76)], 10))
    C.pieza(cuerpo, C.color(C.I_esfera(60, 56, 30, 22, spec=0.15), CARB), perfil=CARB[8])
    grietas_ardientes(C, cuerpo, [[(48, 58), (53, 63), (51, 70)], [(78, 56), (74, 63), (79, 70)]], alcance=5)
    # el fuego de detrás: nace de la coronilla
    for x, y, w, h, lean, onda in [(50, 31, 5, 15, -5, 1.6), (60, 27, 6, 24, -2, -2), (70, 27, 6.4, 28, 3, 2.4), (79, 31, 5, 17, 6, -1.4)]:
        lengua(C, x, y, w, h, lean, onda)
    # cuernos cortos y curvos, con anillos, que salen de la frente
    for d in (-1, 1):
        bx, by = 64 + d * 13, 30
        cu = C.poly(curva([(bx - 3.4, by + 2), (bx - 3 + d * 3, by - 6), (bx + d * 8, by - 12), (bx + d * 10, by - 11), (bx + d * 5, by - 5), (bx + 3.4, by + 2)], 8))
        C.pieza(cu, C.color(C.I_borde(cu, spec=0.4), tonos(["#d8c8a8", "#9a8a6c", "#64563e", "#3a3022", "#1e180e"], 8)), perfil="#140e08")
        for k in range(3):
            C.trazo([(bx + d * k * 2.4 - 2.4, by - k * 3.4 - 1), (bx + d * k * 2.4 + 2, by - k * 3.4 - 2)], "#2e261a", solo=cu)
    # orejas puntiagudas que salen de los lados del cráneo
    for d in (-1, 1):
        o = C.poly(curva([(64 + d * 15, 31), (64 + d * 26, 27), (64 + d * 31, 25), (64 + d * 24, 35), (64 + d * 16, 40)], 8))
        C.pieza(o, C.color(C.I_borde(o, spec=0.25), CARB), perfil=CARB[8])
        C.trazo([(64 + d * 18, 33), (64 + d * 26, 29)], "#a8301a", solo=o)
    # cabeza redonda y ancha: cráneo, carrillos y mandíbula, sin aristas
    cab_m, cab_I = union_I(C, [(64, 36, 17, 14), (55, 43, 9, 7), (73, 43, 9, 7), (64, 47, 12, 7)], spec=0.18, mezcla=0.35)
    C.pieza(cab_m, C.color(cab_I, CARB), perfil=CARB[8])
    C.tinte(cab_m & (C.yy < 33), "#e0601a", 0.28); C.tinte(cab_m & (C.yy < 29), "#ffad38", 0.22)   # el fuego ilumina la frente
    grietas_ardientes(C, cab_m, [[(54, 27), (57, 31), (55, 34)], [(75, 27), (72, 32)]], alcance=4)
    for d in (-1, 1):                                                          # ceño de hueso y ojos de brasa hundidos
        C.oscurece(C.elipse(64 + d * 7, 38, 6.4, 4) & cab_m, 0.55)
        C.trazo([(64 + d * 2, 34), (64 + d * 7, 32.6), (64 + d * 12.6, 34.4)], CARB[1], solo=cab_m)
        C.trazo([(64 + d * 2, 35), (64 + d * 12.6, 35.4)], CARB[7], solo=cab_m)
        ojo(C, 64 + d * 7, 38.4, 3.6, 2.4, ["#fffbe0", "#ffe27a", "#ffb43c", "#cc3a1a"], pupila="#3a0806", rasgado=True)
    C.trazo([(62, 42), (64, 43.4), (66, 42)], CARB[1], solo=cab_m)
    C.px([(62.4, 43.6), (65.6, 43.6)], "#1a0e10")
    # sonrisa ancha de oreja a oreja: labio con grosor, brasa dentro, dientes irregulares
    bo = C.poly(curva([(50, 45.4), (57, 48.4), (64, 49), (71, 48.4), (78, 45.4), (74, 52), (64, 55), (54, 52)], 8))
    C.pieza(bo, plano_color(C, "#3a0a0a"))
    C.tinte(C.elipse(64, 52, 9, 2.4) & bo, "#f2701f", 0.65)
    C.trazo([(51, 45.6), (57, 48.8), (64, 49.4), (71, 48.8), (77, 45.6)], CARB[0])
    for x, h, abajo in [(55, 2.6, False), (59, 3, False), (64, 3.6, False), (69, 3, False), (73, 2.4, False), (58, 2.4, True), (64, 2.8, True), (70, 2.2, True)]:
        y0 = 48.6 - abs(x - 64) * 0.12 if not abajo else 53.6 - abs(x - 64) * 0.05
        dd = C.poly([(x - 1.3, y0), (x + 1.3, y0), (x + 0.2, y0 + (h if not abajo else -h))])
        C.pieza(dd, C.color(C.I_borde(dd, spec=0.5) * 0.6 + 0.35, tonos(["#f4ecd8", "#c8b898", "#8a7a5a"], 4), dither=0))
    # llamas de delante, que tapan el nacimiento del pelo
    for x, y, w, h, lean, onda in [(55, 30, 4.4, 11, -4, 1), (64, 28, 5, 14, -1, -1.4), (73, 30, 4.4, 12, 4, 1.2)]:
        lengua(C, x, y, w, h, lean, onda)
    # el remate de la chimenea: losa con canto y cara frontal
    losa_top = C.poly([(12, 66), (116, 66), (112, 72), (16, 72)])
    C.pieza(losa_top, C.color(C.I_borde(losa_top, spec=0.3) * 0.9 + 0.1, LOSA), perfil=LOSA[8])
    losa = C.poly([(12, 72), (116, 72), (116, 80), (12, 80)])
    C.pieza(losa, C.color(C._I(np.zeros_like(C.xx) - 0.1, np.zeros_like(C.xx) + 0.3, np.ones_like(C.xx)) * 0.85, LOSA), perfil=LOSA[8])
    for x in (30, 58, 94): C.trazo([(x, 73), (x + 1, 79)], LOSA[7], solo=losa)
    C.oscurece(losa_top & (C.xx > 40) & (C.xx < 90) & (C.yy < 70), 0.85)                   # hollín
    # manos agarradas al borde: palma encima de la losa y dedos con garras por delante del canto
    for d in (-1, 1):
        x0 = 64 + d * 30
        C.pieza(C.elipse(x0, 66, 7, 4), C.color(C.I_esfera(x0 - 1, 64, 7, 4, spec=0.15), CARB), perfil=CARB[8])
        for k in range(4):
            fx = x0 - 5 + k * 3.3
            a, b = (fx, 67), (fx + d * 0.3, 75)
            C.pieza(C.capsula(a, b, 1.5, 1.1), C.color(C.I_cil(a, b, 1.5, spec=0.2), CARB, dither=0), perfil=CARB[8])
            C.pieza(C.poly([(fx - 1, 75), (fx + 1, 75), (fx + 0.2, 78)]), plano_color(C, "#d8c8a8"))
    # chimenea de ladrillo: cada ladrillo con su volumen, juntas de mortero y manchas de hollín arriba
    muro = C.poly([(20, 80), (108, 80), (108, 128), (20, 128)])
    C.pieza(muro, plano_color(C, "#3a2a30"), perfil="#2a1e24")
    for fila, y in enumerate(range(80, 128, 8)):
        off = 0 if fila % 2 == 0 else 9
        for x in range(20 - off, 108, 18):
            x0, x1 = max(20, x + 1), min(107, x + 16)
            if x1 - x0 < 3: continue
            b = C.poly([(x0, y + 1), (x1, y + 1), (x1, y + 7), (x0, y + 7)])
            tono = rnd.uniform(0.85, 1.08)
            C.pieza(b, C.color(np.clip(C.I_borde(b, spec=0.15) * tono, 0, 1), LADR, dither=0.35))
            for _ in range(3):
                C.px([(rnd.uniform(x0, x1), rnd.uniform(y + 2, y + 6))], rnd.choice([LADR[6], LADR[2]]))
            if rnd.random() < 0.25: C.px([(x1 - 1, y + 2), (x1 - 2, y + 2)], "#3a2a30")   # desconchón
    ruido_h = np.random.RandomState(11).rand(128, 128)
    hollin = muro & (ruido_h < np.clip((100 - C.yy) / 22, 0, 0.9))                       # hollín que se aclara hacia abajo
    C.oscurece(hollin, 0.7)
    # chispas
    for x, y, c in [(40, 14, "#ffb43c"), (90, 20, "#ffe27a"), (34, 30, "#f2701f"), (96, 8, "#ffb43c"), (70, 2, "#cc3a1a"), (48, 4, "#ffe27a")]:
        C.px([(x, y)], c)
    return C


PAJA = tonos(["#fff0b0", "#e8cc7a", "#c8a650", "#9e7c34", "#6e5420", "#463410"], 8)
SACO = tonos(["#e8d4a8", "#c8b082", "#a08a62", "#7a6848", "#544632", "#342a1e"], 9)
TELA_V = tonos(["#9cb4b8", "#748e94", "#56707a", "#3e525c", "#2a3840", "#1a242a"], 9)


# ---------------------------------------------------------------- T02 espantapájaros (128x128)
def espantapajaros():
    C = Comp(128, 128); rnd = random.Random(2)
    CUER = tonos(["#e8d8a8", "#b89f78", "#7a6448", "#4a3a28"], 6)
    # el palo: sube desde el suelo y se mete bajo la camisa
    C.pieza(C.capsula((64, 80), (64, 128), 3.6), C.color(C.I_cil((64, 80), (64, 128), 3.6, spec=0.2), MADERA), perfil=MADERA[6])
    for y in range(92, 128, 4): C.px([(63 + (y // 4) % 2, y)], MADERA[4])
    # la paja de relleno se pinta ANTES que la tela: así sale de dentro (puños, bajo, cuello)
    for d in (-1, 1):                                                            # puños
        for k in range(12):
            a = (math.pi if d < 0 else 0) + rnd.uniform(-0.6, 0.6) + d * 0.15
            mechon(C, 64 + d * 44, 54 + rnd.uniform(-4, 5), a, rnd.uniform(7, 13), 1.5, PAJA, PAJA[7])
    for k in range(24):                                                          # bajo de la camisa
        x = 41 + k * 2 + rnd.uniform(-1, 1)
        mechon(C, x, 86, math.pi / 2 + rnd.uniform(-0.35, 0.35), rnd.uniform(6, 14), 1.4, PAJA, PAJA[7])
    for k in range(14):                                                          # cuello, saliendo entre el saco y la camisa
        mechon(C, 54 + k * 1.5, 47, math.pi / 2 + rnd.uniform(-1.2, 1.2), rnd.uniform(4, 8), 1.3, PAJA, PAJA[7])
    # la camisa: una sola pieza colgada del travesaño; las mangas cuelgan en comba entre hombro y puño
    contorno = curva([(46, 44), (56, 41), (72, 41), (82, 44), (96, 46), (106, 47), (110, 50), (109, 60), (104, 63), (96, 60), (86, 58),
                      (88, 72), (90, 88), (78, 86), (66, 89), (54, 86), (40, 88), (40, 72), (42, 58), (32, 60), (24, 63), (19, 60), (18, 50),
                      (22, 47), (32, 46)], 6)
    cam = C.poly(contorno)
    pliegue = C.I_borde(cam) * 0.5
    ang = np.where(np.abs(C.xx - 64) > 22, (C.yy - 47) * 0.55 + (C.xx * 0.08), (C.xx - 40) * 0.5)   # en mangas los pliegues cuelgan, en el pecho caen rectos
    nx = np.sin(ang) * 0.55 - 0.2; ny = np.where(np.abs(C.xx - 64) > 22, np.cos(ang) * 0.35, -0.1)
    I = np.clip(C._I(nx, ny, np.ones_like(nx), spec=0.05) * 0.65 + pliegue * 0.5, 0, 1)
    C.pieza(cam, C.color(I, TELA_V, dither=0.3), perfil=TELA_V[8])
    for d in (-1, 1):                                                            # la comba de la manga: sombra bajo el travesaño
        C.trazo(curva([(64 + d * 26, 49), (64 + d * 34, 52), (64 + d * 42, 52)], 6, cerrada=False), TELA_V[6], solo=cam)
        C.trazo(curva([(64 + d * 26, 47.6), (64 + d * 34, 50.6), (64 + d * 42, 50.4)], 6, cerrada=False), TELA_V[1], solo=cam)
        for x0 in (30, 36):                                                      # arrugas que cuelgan
            C.trazo([(64 + d * (64 - x0), 53), (64 + d * (64 - x0) + d * 1.5, 59)], TELA_V[6], solo=cam)
    for x in range(41, 90, 2):                                                   # bajo roto, deshilachado
        if rnd.random() < 0.5: C.px([(x, 87 + rnd.randint(0, 2))], TELA_V[7])
    # cuello de la camisa: dos solapas
    for d in (-1, 1):
        sol = C.poly(curva([(64, 46), (64 + d * 9, 43), (64 + d * 11, 48), (64 + d * 5, 53)], 6))
        C.pieza(sol, C.color(C.I_borde(sol, spec=0.1) * 0.8 + 0.15, TELA_V), perfil=TELA_V[8])
    # tapeta con botones cosidos y un remiendo con puntadas
    C.trazo([(64, 53), (65, 86)], TELA_V[6], solo=cam)
    for y in (58, 67, 76):
        C.pieza(C.elipse(66.5, y, 1.8, 1.8), C.color(C.I_esfera(66, y - 0.5, 1.8, 1.8, spec=0.6), tonos(["#e8d8b8", "#a89070", "#6a5038"], 5), dither=0))
        C.px([(66, y), (67, y)], "#3a2a1a")
    rem = C.poly(curva([(72, 64), (82, 63), (83, 74), (72, 75)], 4))
    C.pieza(rem, C.color(C.I_borde(rem, spec=0.05) * 0.8 + 0.15, tonos(["#d89070", "#b06048", "#80402e", "#502418"], 7)), perfil="#3a1810")
    for k in range(0, 12, 2): C.px([(72 + k, 62.6), (72 + k, 75.6), (71.4, 64 + k), (83.6, 63.6 + k)], "#e8d8b0")
    # cuerda atada en los puños y en la cintura, con el nudo y los cabos
    for d in (-1, 1):
        xp = 64 + d * 41
        cu = C.capsula((xp, 47), (xp + d * 0.5, 61), 1.7)
        C.pieza(cu, C.color(C.I_cil((xp, 47), (xp, 61), 1.7, spec=0.2), CUER, dither=0), perfil=CUER[5])
        for y in range(48, 61, 2): C.px([(xp, y)], CUER[3])
        for a, b in [((xp, 61), (xp - d * 1, 67)), ((xp, 61), (xp + d * 2, 66))]:
            C.pieza(C.capsula(a, b, 1, 0.8), C.color(C.I_cil(a, b, 1), CUER, dither=0), perfil=CUER[5])
    cint = curva([(41, 81), (52, 83), (64, 83.4), (76, 83), (88, 81)], 6, cerrada=False)
    for a, b in zip(cint, cint[1:]):
        C.pieza(C.capsula(a, b, 1.7), C.color(C.I_cil(a, b, 1.7, spec=0.2), CUER, dither=0))
    for a, b in [((54, 84), (52, 92)), ((54, 84), (57, 91))]:
        C.pieza(C.capsula(a, b, 1.1, 0.8), C.color(C.I_cil(a, b, 1.1), CUER, dither=0), perfil=CUER[5])
    C.pieza(C.elipse(54, 84, 2.6, 2.2), C.color(C.I_esfera(53, 83, 2.6, 2.2), CUER, dither=0), perfil=CUER[5])
    # la cabeza: un saco relleno, abultado y desigual, fruncido y atado al cuello
    saco = C.poly(curva([(52, 44), (49, 36), (50, 26), (56, 19), (64, 17), (73, 19), (79, 26), (79, 36), (75, 44), (68, 47), (60, 47)], 8))
    Is = C.I_borde(saco, spec=0.05) * 0.5 + C.I_esfera(61, 29, 17, 16) * 0.55
    C.pieza(saco, C.color(np.clip(Is, 0, 1), SACO, dither=0.2), perfil=SACO[8])
    trama = saco & (((C.xx.astype(int) + C.yy.astype(int)) % 3 == 0) | ((C.xx.astype(int) - C.yy.astype(int)) % 4 == 0))
    C.oscurece(trama, 0.9)
    for a in (-0.9, -0.4, 0.2, 0.7):                                             # pliegues del fruncido, hacia el nudo del cuello
        C.trazo([(64 + math.sin(a) * 4, 45), (64 + math.sin(a) * 12, 38)], SACO[6], solo=saco)
    nudo = curva([(54, 45), (60, 47.4), (68, 47.4), (74, 45)], 6, cerrada=False)
    for a, b in zip(nudo, nudo[1:]):
        C.pieza(C.capsula(a, b, 1.6), C.color(C.I_cil(a, b, 1.6, spec=0.2), CUER, dither=0))
    # la cara cosida: dos parches de tela oscura como ojos, con puntadas alrededor, y la boca de puntadas en cruz
    for x0 in (57, 71):
        pa = C.poly(curva([(x0 - 3.6, 31), (x0, 28.6), (x0 + 3.6, 31), (x0 + 3, 35), (x0 - 3, 35)], 5))
        C.pieza(pa, C.color(C.I_borde(pa) * 0.5, tonos(["#4a3a2a", "#2a1e14", "#140c08"], 5), dither=0), perfil="#0c0804")
        C.px([(x0 - 1.4, 30.6)], "#8a7a5a")
        for k in range(6):
            a = k * math.pi / 3; C.px([(x0 + math.cos(a) * 5, 32 + math.sin(a) * 4)], "#3a2a18")
    C.trazo(curva([(55, 40.4), (60, 41.2), (64, 41), (68, 41.2), (73, 40.4)], 4, cerrada=False), "#3a2a18")
    for x in range(56, 73, 3):
        C.trazo([(x - 1, 39.4), (x + 1, 42.4)], "#5a4428"); C.trazo([(x + 1, 39.4), (x - 1, 42.4)], "#5a4428")
    # el sombrero de paja: la copa encaja en la cabeza y el ala le da sombra a la frente
    C.oscurece(saco & (C.yy < 29) & (C.yy > 22), 0.78)
    ala = C.poly(curva([(30, 24), (44, 20), (64, 19), (84, 20), (98, 24), (96, 28), (80, 27), (64, 27.6), (48, 27), (32, 28)], 6))
    C.pieza(ala, C.color(C.I_borde(ala, spec=0.1) * 0.5 + C.I_esfera(60, 20, 34, 9) * 0.5, PAJA), perfil=PAJA[7])
    tej = ala & ((C.xx.astype(int) // 2 + C.yy.astype(int)) % 3 == 0)
    C.oscurece(tej, 0.85)
    for k in range(16):                                                          # borde deshilachado del ala
        x = 32 + k * 4.2 + rnd.uniform(-1, 1); y = 27.5 - abs(x - 64) * 0.03
        C.trazo([(x, y), (x + rnd.uniform(-1.5, 1.5), y + rnd.uniform(2, 4))], PAJA[3])
    C.pieza(C.elipse(46, 24, 3, 1.4) & ala, plano_color(C, "#2a2010"))
    copa = C.poly(curva([(48, 22), (49, 12), (55, 6), (64, 5), (73, 6), (79, 12), (80, 22), (64, 23)], 6))
    C.pieza(copa, C.color(np.clip(C.I_borde(copa, spec=0.1) * 0.5 + C.I_esfera(60, 10, 17, 14) * 0.55, 0, 1), PAJA), perfil=PAJA[7])
    C.oscurece(copa & ((C.yy.astype(int) % 3) == 0), 0.88)
    C.trazo([(56, 8), (64, 10), (72, 8)], PAJA[6], solo=copa)
    cinta = copa & (C.yy > 16) & (C.yy < 21.4)
    C.pieza(cinta, C.color(C.I_borde(cinta) * 0.9, tonos(["#c86a5a", "#8a3a30", "#5a1e1a"], 6)), perfil="#3a1010")
    # el cuervo, posado de verdad sobre la manga (las patas agarran la tela)
    NEGRO = tonos(["#6a6a8a", "#44445c", "#2a2a3a", "#16161e"], 7)
    for x in (98, 101):
        C.trazo([(x, 45), (x - 0.5, 48)], "#3a3a44"); C.px([(x - 1.5, 48), (x + 0.5, 48)], "#3a3a44")
    cu = C.poly(curva([(92, 40), (97, 35), (104, 36), (108, 40), (114, 44), (106, 44), (98, 45)], 6))
    C.pieza(cu, C.color(C.I_esfera(98, 37, 10, 6, spec=0.5), NEGRO), perfil="#0c0c12")
    for k in range(3): C.trazo([(100 + k * 3, 39), (105 + k * 3, 43)], NEGRO[1], solo=cu)           # plumas del ala
    cab = C.elipse(94, 34, 3.6, 3.2)
    C.pieza(cab, C.color(C.I_esfera(93, 33, 3.6, 3.2, spec=0.5), NEGRO), perfil="#0c0c12")
    pico = C.poly([(91, 33.4), (86.6, 35), (91, 35.6)])
    C.pieza(pico, C.color(C.I_borde(pico, spec=0.4), tonos(["#a8a8b8", "#5a5a6a", "#2a2a34"], 4), dither=0))
    C.px([(93, 33)], "#ffcf5a")
    return C


HOJAS_R = [tonos(R["hoja_o"], 7), tonos(R["hoja_r"], 7), tonos(R["hoja_m"], 7)]


def hoja(C, x, y, ang, L, W, ramp, perfil="#2a1408"):
    """Hoja seca: punta, panza, nervio central y algo de curva."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    pts = [P(-L * 0.5, 0), P(-L * 0.25, W * 0.9), P(L * 0.15, W), P(L * 0.5, 0), P(L * 0.15, -W * 0.8), P(-L * 0.25, -W * 0.7)]
    m = C.poly(pts)
    if not m.any(): return
    I = C.I_borde(m, spec=0.15) * 0.7 + C._I(np.zeros_like(C.xx) - sa * 0.4, np.zeros_like(C.xx) + ca * 0.2, np.ones_like(C.xx)) * 0.35
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.25), perfil=perfil)
    C.trazo([P(-L * 0.5, 0), P(L * 0.45, 0)], ramp[5], solo=m)
    for t in (-0.15, 0.15): C.trazo([P(t * L, 0), P(t * L + L * 0.15, W * 0.6)], ramp[4], solo=m)


# ---------------------------------------------------------------- T03 montón de hojarasca (128x96)
def hojarasca():
    C = Comp(128, 96); rnd = random.Random(3)
    monton = C.poly([(4, 94), (10, 72), (24, 50), (44, 34), (64, 28), (86, 32), (106, 48), (118, 70), (124, 94)])
    C.pieza(monton, C.color(C.I_borde(monton) * 0.45, tonos(["#5a3a1e", "#3a2412", "#1e1208"], 6), dither=0.4), perfil="#1a0e06")
    hojas = []
    for _ in range(170):
        ys, xs = np.where(monton); k = rnd.randrange(len(xs))
        hojas.append((xs[k], ys[k], rnd.uniform(0, 6.3), rnd.uniform(9, 15), rnd.uniform(3, 5), rnd.choice(HOJAS_R)))
    for x, y, a, L, W, ramp in sorted(hojas, key=lambda h: h[1]):
        hoja(C, x, y, a, L, W, ramp)
    for x, y in [(30, 34), (96, 30)]:                                          # ramitas que asoman
        C.pieza(C.capsula((x, y + 14), (x + 4, y), 1.4, 0.8), C.color(C.I_cil((x, y + 14), (x + 4, y), 1.4), MADERA, dither=0), perfil=MADERA[6])
        C.pieza(C.capsula((x + 2, y + 6), (x - 3, y + 1), 1, 0.6), C.color(C.I_cil((x + 2, y + 6), (x - 3, y + 1), 1), MADERA, dither=0), perfil=MADERA[6])
    # dos huecos en sombra con los ojos de brasa, y una boca de rendija con dientes de ramita
    for x0 in (50, 78):
        C.pieza(C.elipse(x0, 54, 8, 6), plano_color(C, "#160c06"))
        C.tinte(C.elipse(x0, 54, 6, 4), "#7a3010", 0.5)
        ojo(C, x0, 54.5, 3.6, 2.6, ["#fffbe0", "#ffe27a", "#ffb43c", "#c8601a"], pupila="#3a1206", rasgado=True)
    boca = C.poly([(46, 70), (58, 66), (72, 67), (84, 70), (74, 76), (56, 76)])
    C.pieza(boca, plano_color(C, "#120a04"))
    C.tinte(C.elipse(64, 74, 12, 2) & boca, "#5a2008", 0.6)
    for x, abajo in [(52, False), (58, False), (65, False), (71, False), (78, False), (55, True), (62, True), (69, True), (75, True)]:
        y0 = 68.5 if not abajo else 75
        d = C.capsula((x, y0), (x + 0.5, y0 + (4 if not abajo else -4)), 1.1, 0.5)
        C.pieza(d, C.color(C.I_cil((x, y0), (x + 0.5, y0 + 4), 1.1, spec=0.3), tonos(["#c8a070", "#8a6a44", "#5a4028"], 5), dither=0))
    for x, y in [(6, 60), (120, 64), (18, 40), (110, 36)]:                     # hojitas sueltas cayendo
        hoja(C, x, y, rnd.uniform(0, 6), 8, 2.6, rnd.choice(HOJAS_R))
    return C


ROJO = tonos(["#ff9a88", "#e0584c", "#b8382e", "#862420", "#561418", "#300a10"], 9)
AZUL = tonos(["#9ab4e8", "#6e88c0", "#4a5f94", "#33426c", "#222c4a", "#141a30"], 8)
ORO = tonos(["#fff8c8", "#ffe066", "#f0b424", "#c48412", "#86520c", "#4a2a06"], 8)
NEGRO_B = tonos(["#8c8ca8", "#4c4c64", "#2a2a3a", "#16161e", "#0a0a10"], 8)
MADERA_P = tonos(["#ffe8c8", "#f0c8a0", "#d8a478", "#b07a54", "#7a4e34"], 7)


# ---------------------------------------------------------------- T04 soldadito de cuerda (112x128)
def soldadito():
    C = Comp(112, 128); rnd = random.Random(4)
    # llave de cuerda por detrás de la espalda
    C.pieza(C.capsula((70, 70), (98, 66), 2), C.color(C.I_cil((70, 70), (98, 66), 2, spec=0.6), ORO), perfil=ORO[7])
    for dy in (-1, 1):
        ala = C.elipse(102, 66 + dy * 6, 5, 4.4) & ~C.elipse(102, 66 + dy * 6, 2, 1.8)
        C.pieza(ala, C.color(C.I_esfera(101, 65 + dy * 6, 5, 4.4, spec=0.7), ORO), perfil=ORO[7])
    # fusil al hombro: culata de madera, cañón de hierro y bayoneta
    culata = C.poly([(86, 102), (92, 100), (93, 112), (86, 114)])
    C.pieza(culata, C.color(C.I_borde(culata, spec=0.3), MADERA), perfil=MADERA[6])
    C.pieza(C.capsula((89, 100), (89, 34), 2.2), C.color(C.I_cil((89, 100), (89, 34), 2.2, spec=0.3), MADERA), perfil=MADERA[6])
    C.pieza(C.capsula((89, 40), (89, 14), 1.4), C.color(C.I_cil((89, 40), (89, 14), 1.4, spec=0.7), HIERRO), perfil=HIERRO[9])
    C.pieza(C.poly([(88, 14), (90.4, 14), (89.4, 2)]), C.color(C.I_cil((89, 14), (89, 2), 1.4, spec=0.9), HIERRO, dither=0), perfil=HIERRO[9])
    for y in (60, 84): C.pieza(C.capsula((86.5, y), (91.5, y), 1), C.color(C.I_cil((86.5, y), (91.5, y), 1, spec=0.6), ORO, dither=0))
    # piernas: pantalón azul con franja roja, botas negras brillantes
    for x in (46, 66):
        pm = C.capsula((x, 84), (x, 108), 7, 6.4)
        C.pieza(pm, C.color(C.I_cil((x, 84), (x, 108), 7, spec=0.15), AZUL), perfil=AZUL[7])
        C.trazo([(x + 4, 86), (x + 4, 106)], ROJO[2], solo=pm)
        bota = C.capsula((x, 106), (x, 118), 7.2, 7.4) | C.elipse(x - 2, 121, 9, 4.6)
        C.pieza(bota, C.color(np.maximum(C.I_cil((x, 106), (x, 118), 7.2, spec=0.9, brillo=24), C.I_esfera(x - 3, 119, 9, 4.6, spec=0.9, brillo=24) * (C.yy > 117)), NEGRO_B), perfil="#06060a")
        C.trazo([(x - 6, 109), (x + 6, 109)], NEGRO_B[1], solo=bota)
    # chaqueta roja: cuerpo con volumen, faldón, cinturón con hebilla
    chq = C.poly([(38, 44), (74, 44), (78, 88), (34, 88)])
    C.pieza(chq, C.color(np.clip(C.I_cil_v(56, 22, spec=0.2) * 0.75 + C.I_borde(chq) * 0.3, 0, 1), ROJO), perfil=ROJO[8])
    C.trazo([(56, 46), (56, 86)], ROJO[6], solo=chq)
    for y in (52, 60, 68):                                                      # botones dorados a dos filas
        for x in (51, 61):
            C.pieza(C.elipse(x, y, 1.7, 1.7), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.7, 1.7, spec=0.9), ORO, dither=0), perfil=ORO[7])
    cint = C.poly([(35, 74), (77, 74), (77, 79), (35, 79)])
    C.pieza(cint, C.color(C._I(np.zeros_like(C.xx), np.clip((C.yy - 76.5) / 2.5, -1, 1), np.ones_like(C.xx), spec=0.8), NEGRO_B), perfil="#06060a")
    heb = C.poly([(52, 73), (60, 73), (60, 80), (52, 80)]) & ~C.poly([(54, 75), (58, 75), (58, 78), (54, 78)])
    C.pieza(heb, C.color(C.I_borde(heb, spec=0.8), ORO, dither=0), perfil=ORO[7])
    # bandolera blanca cruzada
    band = C.capsula((40, 46), (74, 76), 2.6) & chq
    C.pieza(band, C.color(C.I_cil((40, 46), (74, 76), 2.6, spec=0.3), tonos(["#ffffff", "#e4e0ec", "#b8b4c8", "#8a869e"], 6)), perfil="#5a566e")
    # charreteras con flecos
    for d in (-1, 1):
        x0 = 56 + d * 18
        ch = C.elipse(x0, 46, 7, 3.6)
        C.pieza(ch, C.color(C.I_esfera(x0 - 1, 45, 7, 3.6, spec=0.8), ORO), perfil=ORO[7])
        for k in range(-5, 6, 2): C.trazo([(x0 + k, 49), (x0 + k, 53)], ORO[3 if k % 4 else 2])
    # brazos: mangas rojas con vueltas doradas, articulación de clavija en el hombro, manos de madera pintada
    for d, (ax, ay), (bx, by) in [(-1, (36, 50), (32, 78)), (1, (76, 50), (84, 72))]:
        C.pieza(C.capsula((ax, ay), (bx, by), 5.6, 5), C.color(C.I_cil((ax, ay), (bx, by), 5.6, spec=0.2), ROJO), perfil=ROJO[8])
        C.pieza(C.elipse(ax, ay, 3, 3), C.color(C.I_esfera(ax - 0.5, ay - 0.5, 3, 3, spec=0.6), MADERA_P, dither=0), perfil=MADERA_P[6])
        C.pieza(C.capsula((bx - (bx - ax) * 0.12, by - (by - ay) * 0.12), (bx, by), 6, 5.6), C.color(C.I_cil((ax, ay), (bx, by), 6, spec=0.6), ORO), perfil=ORO[7])
    mano_i = C.elipse(32, 83, 4.6, 4.4)
    C.pieza(mano_i, C.color(C.I_esfera(31, 82, 4.6, 4.4, spec=0.4), MADERA_P), perfil=MADERA_P[6])
    C.trazo([(29, 85), (35, 85)], MADERA_P[5], solo=mano_i)
    C.pieza(C.elipse(87, 75, 4.6, 4.4), C.color(C.I_esfera(86, 74, 4.6, 4.4, spec=0.4), MADERA_P), perfil=MADERA_P[6])
    for y in (73, 75.5, 78): C.pieza(C.capsula((84, y), (91, y), 1.2), C.color(C.I_cil((84, y), (91, y), 1.2, spec=0.4), MADERA_P, dither=0), perfil=MADERA_P[6])
    # cabeza de madera pintada: veta suave, ojos pintados, bigote, carrillos y barboquejo dorado
    cab = C.capsula((56, 32), (56, 42), 9.6)
    C.pieza(cab, C.color(C.I_cil_v(54, 10, spec=0.5), MADERA_P), perfil=MADERA_P[6])
    for y in range(28, 44, 3): C.trazo([(48, y), (52, y + 1)], MADERA_P[3], solo=cab)
    for x0 in (52, 60):
        C.pieza(C.elipse(x0, 36, 1.6, 2), plano_color(C, "#1a1420")); C.px([(x0 - 0.6, 35)], "#ffffff")
        C.trazo([(x0 - 2, 33.4), (x0 + 1.6, 33)], "#5a3a24")
        C.tinte(C.elipse(x0 - 1, 41, 2.6, 1.6) & cab, "#e07070", 0.35)
    bigote = C.poly([(50, 42), (56, 40.6), (62, 42), (60, 43.6), (56, 42.6), (52, 43.6)])
    C.pieza(bigote, C.color(C.I_borde(bigote, spec=0.3), tonos(["#6a4a30", "#3a2618", "#1e120a"], 5), dither=0))
    C.trazo([(53, 45.5), (59, 45.5)], "#a04a3a")
    C.trazo([(47, 36), (49, 46), (56, 49.5), (63, 46), (65, 36)], ORO[2], solo=cab)
    # chacó: cilindro negro brillante con visera, placa dorada y pompón rojo
    shako = C.poly([(45, 30), (67, 30), (69, 8), (43, 8)])
    C.pieza(shako, C.color(C.I_cil_v(54, 13, spec=0.8, brillo=20), NEGRO_B), perfil="#06060a")
    vis = C.elipse(56, 31, 13, 2.8) & (C.yy > 30)
    C.pieza(vis, C.color(C.I_esfera(54, 29, 13, 3.6, spec=0.9, brillo=22), NEGRO_B), perfil="#06060a")
    placa = C.poly([(56, 12), (61, 16), (59, 24), (53, 24), (51, 16)])
    C.pieza(placa, C.color(C.I_borde(placa, spec=0.9), ORO), perfil=ORO[7])
    C.pieza(C.elipse(56, 18, 1.8, 1.8), C.color(C.I_esfera(55.5, 17.5, 1.8, 1.8, spec=0.8), ROJO, dither=0))
    C.trazo([(43, 9), (69, 9)], ORO[2], solo=shako)
    pom = C.elipse(56, 5, 4.4, 4.2)
    C.pieza(pom, C.color(C.I_esfera(55, 4, 4.4, 4.2, spec=0.2), ROJO), perfil=ROJO[8])
    for k in range(10): C.px([(56 + rnd.uniform(-3, 3), 5 + rnd.uniform(-3, 3))], rnd.choice([ROJO[1], ROJO[4]]))
    # engranaje asomando por la juntura de la cadera: es un mecanismo
    g = C.elipse(77, 86, 4.6, 4.6)
    for k in range(8):
        a = k * math.pi / 4; g |= C.elipse(77 + math.cos(a) * 5, 86 + math.sin(a) * 5, 1.4, 1.4)
    C.pieza(g & ~C.elipse(77, 86, 1.6, 1.6), C.color(C.I_esfera(76, 85, 6, 6, spec=0.7), ORO), perfil=ORO[7])
    return C


# ---------------------------------------------------------------- T08 murciélago de escarcha (128x96)
PIEL_M = tonos(["#a898c8", "#7a6a9e", "#544874", "#382e52", "#221c34", "#120e1e"], 9)
MEMB = tonos(["#8a7aaa", "#665a86", "#4a4066", "#32294a", "#1e1830"], 7)
HIELO = tonos(["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"], 8)


def murcielago():
    C = Comp(128, 96); rnd = random.Random(8)
    for d in (-1, 1):
        # huesos de los dedos del ala
        hombro = (64 + d * 12, 40); codo = (64 + d * 30, 26); dedos_ = [(64 + d * 62, 16), (64 + d * 58, 40), (64 + d * 46, 56), (64 + d * 30, 58)]
        memb = C.poly([hombro, codo, dedos_[0], (64 + d * 56, 30), dedos_[1], (64 + d * 50, 50), dedos_[2], (64 + d * 38, 56), dedos_[3], (64 + d * 18, 52)])
        I = C.I_borde(memb, spec=0.1) * 0.6 + 0.2
        C.pieza(memb, C.color(np.clip(I, 0, 1), MEMB, dither=0.35), perfil=MEMB[6])
        lejos = np.clip((np.abs(C.xx - 64) - 26) / 34, 0, 1)                     # la escarcha cubre la membrana hacia fuera
        helada = memb & (np.random.RandomState(8 + d).rand(96, 128) < lejos * 0.9)
        C.rgb[helada] = (C.rgb[helada] * 0.45 + np.array(rgb("#bfe8ff")) * 0.55).astype(np.uint8)
        for p_ in dedos_:                                                   # pliegues de la membrana entre dedos
            C.trazo([codo, p_], MEMB[5], solo=memb)
        C.pieza(C.capsula(hombro, codo, 2.6, 2), C.color(C.I_cil(hombro, codo, 2.6, spec=0.3), PIEL_M), perfil=PIEL_M[8])
        for p_ in dedos_:
            C.pieza(C.capsula(codo, p_, 1.6, 0.8), C.color(C.I_cil(codo, p_, 1.6, spec=0.3), PIEL_M, dither=0), perfil=PIEL_M[8])
        C.pieza(C.poly([(codo[0], codo[1]), (codo[0] - d * 2, codo[1] - 6), (codo[0] + d * 2, codo[1] - 1)]), plano_color(C, "#d8d0c0"))   # garra del pulgar
        # cristales de hielo creciendo sobre los huesos y el borde
        sitios = [(codo[0] + (p_[0] - codo[0]) * t, codo[1] + (p_[1] - codo[1]) * t) for p_ in dedos_[:3] for t in (0.45, 0.85)]
        for (x, y) in sitios:
            for k, (da, L, W) in enumerate([(0, 10, 2.6), (-0.6, 7, 2), (0.6, 6, 1.8)]):
                a = -math.pi / 2 + d * 0.3 + da
                tip = (x + math.cos(a) * L, y + math.sin(a) * L)
                px_, py_ = -math.sin(a) * W, math.cos(a) * W
                cr = C.poly([(x + px_, y + py_), (x - px_, y - py_), tip])
                C.pieza(cr, C.color(C.I_borde(cr, spec=0.9) * 0.6 + 0.4, HIELO, dither=0.1), perfil=HIELO[7])
        for p_ in dedos_[1:]:                                               # carámbanos colgando de las puntas
            cr = C.poly([(p_[0] - 2, p_[1]), (p_[0] + 2, p_[1]), (p_[0], p_[1] + rnd.uniform(7, 11))])
            C.pieza(cr, C.color(C.I_borde(cr, spec=0.8) * 0.6 + 0.4, HIELO, dither=0), perfil=HIELO[7])
    # cuerpo de pelaje en mechones, patitas con garras
    cuerpo = C.elipse(64, 50, 12, 15)
    C.pieza(cuerpo, C.color(C.I_esfera(61, 46, 13, 16, spec=0.1), PIEL_M), perfil=PIEL_M[8])
    for k in range(40):
        x = 64 + rnd.uniform(-10, 10); y = 38 + rnd.uniform(0, 24)
        mechon(C, x, y, math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(3, 5), 1.4, PIEL_M, PIEL_M[8], solo=cuerpo)
    for d in (-1, 1):
        C.pieza(C.capsula((64 + d * 5, 62), (64 + d * 6, 70), 1.6), C.color(C.I_cil((64 + d * 5, 62), (64 + d * 6, 70), 1.6), PIEL_M, dither=0), perfil=PIEL_M[8])
        for k in (-1, 1): C.pieza(C.poly([(64 + d * 6 + k * 1.4, 70), (64 + d * 6 + k * 1.4 + 0.8, 70), (64 + d * 6 + k * 2, 73)]), plano_color(C, "#d8d0c0"))
    # cabeza: orejas grandes con el interior en sombra, hocico con hoja nasal, colmillos, ojos de hielo
    for d in (-1, 1):
        o = C.poly([(64 + d * 4, 30), (64 + d * 15, 12), (64 + d * 14, 32)])
        C.pieza(o, C.color(C.I_borde(o, spec=0.2), PIEL_M), perfil=PIEL_M[8])
        oi = C.poly([(64 + d * 7, 29), (64 + d * 13.5, 17), (64 + d * 12.5, 30)])
        C.pieza(oi, C.color(C.I_borde(oi) * 0.7, tonos(["#c87a9a", "#8a4a6a", "#5a2a44"], 5)))
    cab = C.elipse(64, 34, 10, 8.4)
    C.pieza(cab, C.color(C.I_esfera(61, 31, 10, 8.4, spec=0.15), PIEL_M), perfil=PIEL_M[8])
    for x0 in (59, 69):
        ojo(C, x0, 32, 2.2, 1.8, ["#ffffff", "#9bdcff", "#2f7fcc"], pupila="#0a1a30")
    hoc = C.elipse(64, 38, 5, 3.6)
    C.pieza(hoc, C.color(C.I_esfera(63, 37, 5, 3.6, spec=0.3), PIEL_M), perfil=PIEL_M[8])
    hn = C.poly([(64, 33), (66.4, 36), (64, 37.6), (61.6, 36)])
    C.pieza(hn, C.color(C.I_borde(hn, spec=0.3), tonos(["#c87a9a", "#8a4a6a", "#5a2a44"], 5), dither=0), perfil="#2a1020")
    C.trazo([(60, 40.5), (64, 41.5), (68, 40.5)], "#1a0e1a")
    for x0 in (61.5, 66.5):
        C.pieza(C.poly([(x0 - 0.9, 40.6), (x0 + 0.9, 40.6), (x0, 44)]), C.color(C.I_borde(C.poly([(x0 - 0.9, 40.6), (x0 + 0.9, 40.6), (x0, 44)]), spec=0.6), tonos(["#ffffff", "#e8e0d8", "#a8a098"], 4), dither=0))
    # escarcha en el lomo y copos sueltos
    for x, y in [(30, 80), (96, 84), (50, 90), (78, 92)]:
        C.px([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#d8f4ff"); C.px([(x, y)], "#ffffff")
    return C


PLANTA = tonos(["#c8ec80", "#96cc50", "#68a43a", "#467c2e", "#2c5824", "#183618"], 9)
BOCA_R = tonos(["#ff8a7a", "#e04050", "#b02438", "#7a1428", "#4a0a1a"], 8)
TIERRA_H = tonos(["#b08a5a", "#8a6640", "#644828", "#40301a", "#24180c"], 8)
NIEBLA = tonos(["#ffffff", "#eae6f4", "#cfcade", "#aaa4c0", "#8680a0", "#625c7e", "#423e5c"], 10)
CAPA_V = tonos(["#8a82b0", "#625a8a", "#463e68", "#2e284a", "#1c1830", "#0e0c1a"], 9)


# ---------------------------------------------------------------- T10 raíz carnívora (128x112)
def raiz():
    C = Comp(128, 112); rnd = random.Random(10)
    RAIZ_C = tonos(["#e8cca0", "#b8946a", "#86664a", "#5a4230", "#36261a"], 7)
    DIENTE = tonos(["#fffef6", "#f2ecd4", "#d4caa8", "#a89c78", "#6e6448"], 7)
    BABA = tonos(["#ffffff", "#e4f8d8", "#b4dca4", "#80b070"], 6)
    # raíces que asoman por los lados del montón: tubos que se afinan, con raicillas
    for pts, r0 in [([(36, 103), (24, 104), (14, 108), (6, 109)], 2.6), ([(92, 102), (104, 103), (114, 107), (122, 108)], 2.8), ([(58, 107), (49, 110), (44, 111)], 1.8)]:
        cam = curva(pts, 6, cerrada=False)
        _tubo(C, cam, lambda t, r0=r0: r0 * (1 - 0.75 * t) + 0.3, RAIZ_C, spec=0.25, perfil=RAIZ_C[6])
        x, y = pts[-2]; d = 1 if pts[-1][0] > pts[0][0] else -1
        _tubo(C, curva([(x, y), (x + d * 2, y - 3), (x + d * 4, y - 4.5)], 4, cerrada=False), lambda t: 1.1 - 0.7 * t, RAIZ_C, spec=0.2, perfil=RAIZ_C[6])
    # el montón de tierra: más alto junto al agujero, con el borde de arriba a terrones y laderas que se apoyan curvas
    mont = C.poly(curva([(16, 110), (20, 104), (28, 99.5), (38, 97), (46, 94), (54, 93.4), (60, 91.5), (68, 92), (76, 91.8), (84, 94.4), (92, 95.4), (100, 98.6), (108, 102.6), (113, 107.4), (111, 110.4), (103, 109.6), (95, 111.2), (86, 110.2), (77, 111.6), (68, 110.4), (58, 111.6), (48, 110.6), (38, 111.5), (29, 110.2), (20, 110.8)], 8))
    Im = np.clip(C.I_esfera(58, 100, 50, 14, spec=0.04) * 0.6 + C.I_borde(mont) * 0.5, 0, 1)
    C.pieza(mont, C.color(Im, TIERRA_H, dither=0.4), perfil=TIERRA_H[7])
    for x, y, rx, ry in [(36, 104, 2.2, 1.4), (88, 106, 2.6, 1.6), (54, 108, 1.8, 1.1), (100, 107, 1.6, 1), (26, 107, 1.5, 1), (72, 108.5, 1.4, 0.9)]:   # hoyos con su labio
        C.oscurece(C.elipse(x, y, rx, ry) & mont, 0.55)
        C.oscurece(C.elipse(x - 0.6, y - 0.4, rx * 0.7, ry * 0.7) & mont, 0.7)
        C.px([(x + rx * 0.6, y + ry * 0.7)], TIERRA_H[1]); C.px([(x - rx * 0.4, y - ry - 0.4)], TIERRA_H[6])
    for x, y, r in [(30, 101, 2.2), (44, 96.8, 1.5), (95, 99.6, 1.8), (82, 103.5, 1.3), (20, 106.5, 1.3), (62, 109.2, 1.2)]:   # terrones sueltos
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 0.8, y - 0.8, r * 1.3, r, spec=0.08), TIERRA_H, dither=0.15), perfil=TIERRA_H[7])
    # el agujero del que asoma la planta
    hueco = C.elipse(64, 98, 13, 4.2)
    C.pieza(hueco, C.color(np.clip(C.I_esfera(68, 101, 14, 5) * 0.35, 0, 1), TIERRA_H, dither=0.2))
    # hojas de la base: curvas, dentadas, con nervio central y punta afilada, naciendo del agujero
    _hoja_dentada(C, (62, 98), (8, 78), 9, 7.6, f=1.0, rnd=rnd)
    _hoja_dentada(C, (67, 98), (118, 74), -10, 7.0, f=0.9, rnd=rnd)
    # tallo: se curva y se ensancha al entrar en la tierra y en la cabeza
    cam = curva([(65, 103), (68, 94), (66, 84), (61, 76), (60, 66)], 6, cerrada=False)
    tallo = _tubo(C, cam, lambda t: 6.4 - 9.5 * t * (1 - t) * 1.05 + 1.4 * t ** 3, PLANTA, spec=0.25, perfil=PLANTA[8], solo=(C.yy < 99) | hueco)
    for dx, f in ((-2.2, 0.86), (2.4, 0.86)):                                     # estrías a lo largo
        for a, b in zip(cam, cam[1:]):
            C.oscurece(C.capsula((a[0] + dx, a[1]), (b[0] + dx, b[1]), 0.6) & tallo, f)
    for a, b in zip(cam[3:-4], cam[4:-3]):
        C.tinte(C.capsula((a[0] - 1.2, a[1]), (b[0] - 1.2, b[1]), 0.5) & tallo, PLANTA[0], 0.45)
    C.oscurece(tallo & (C.yy < 74), 0.8); C.oscurece(tallo & (C.yy < 71), 0.8)          # sombra bajo los lóbulos
    C.oscurece(tallo & (C.yy > 96), 0.82)
    # labio de tierra por delante: tapa el pie del tallo y el arranque de las hojas, con el borde a terrones
    _terrones(C, rnd)
    for x, y, r in [(104, 103, 2.4), (22, 104, 2)]:                               # guijarros
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 1, y - 1, r * 1.3, r, spec=0.35), ROCA, dither=0.1), perfil=ROCA[9])
    # ---- la trampa
    yu = lambda x: 45.5 + 0.005 * (x - 64) ** 2                                   # borde del lóbulo de arriba
    yl = lambda x: 66.5 - 0.0083 * (x - 64) ** 2                                  # borde del lóbulo de abajo
    sup_pts = [(26, 52), (27, 40), (35, 28), (49, 20), (64, 17.5), (79, 20), (93, 28), (101, 40), (102, 52)]
    inf_pts = [(101, 60), (95, 71), (81, 78), (64, 80.5), (47, 78), (33, 71), (27, 60)]
    # pelos del borde: espinas que salen de detrás del canto, más largas a los lados
    for pts_, c0, dirc in ((curva(sup_pts, 6, cerrada=False), (64, 52), 1), (curva(inf_pts, 6, cerrada=False), (64, 52), 1)):
        for k in range(2, len(pts_) - 2, 3):
            x, y = pts_[k]
            vx, vy = x - c0[0], (y - c0[1]) * 1.6; n = math.hypot(vx, vy) + 1e-6; vx, vy = vx / n, vy / n
            L = 4.5 + 2.5 * abs(vx) + rnd.uniform(-0.8, 0.8)
            dob = 0.25 * (1 if vx > 0 else -1)
            tip = (x + vx * L - vy * dob * L, y + vy * L + vx * dob * L)
            _tubo(C, [(x - vx * 2, y - vy * 2), (x + vx * L * 0.5, y + vy * L * 0.5), tip], [1.3, 0.9, 0.3], PLANTA, spec=0.3, perfil=PLANTA[8], dither=0)
    # la boca abierta: cara interior roja y garganta honda
    boca = C.poly(curva([(27, 53), (38, 47), (64, 44.5), (90, 47), (101, 53), (93, 62), (64, 68), (35, 62)], 8))
    dz = np.sqrt(((C.xx - 64) / 30) ** 2 + ((C.yy - 56.5) / 8) ** 2)
    Ib = np.clip(dz * 1.1 - 0.12, 0, 1) * np.where(C.yy > 56, 1.0, 0.72)
    GARG = BOCA_R + ["#2a0612", "#14020a"]
    C.pieza(boca, C.color(np.clip(Ib, 0, 1), GARG, dither=0.3), perfil=GARG[-1])
    for x, y in [(44, 60), (52, 62.5), (76, 62), (84, 59.5), (60, 63.5), (69, 63.4)]:     # glándulas del interior
        C.pieza(C.elipse(x, y, 1.1, 0.8), C.color(C.I_esfera(x - 0.3, y - 0.3, 1.1, 0.8, spec=0.5), BOCA_R, dither=0))
    # dientes: conos blancos con volumen en los dos bordes, que se meten hacia la garganta
    for arriba in (True, False):
        xs_ = np.linspace(33, 95, 12 if arriba else 11) + (0 if arriba else 2.8)
        for x in xs_:
            x += rnd.uniform(-0.6, 0.6)
            yb = yu(x) - 2.2 if arriba else yl(x) + 2.2
            L = 9.5 - abs(x - 64) * 0.09 + rnd.uniform(-0.8, 0.6)
            s = 1 if arriba else -1; inc = (64 - x) * 0.025
            pts_ = [(x, yb), (x + inc * L * 0.4, yb + s * L * 0.55), (x + inc * L, yb + s * L)]
            _tubo(C, pts_, [2.3, 1.5, 0.4], DIENTE, f=1.0 if arriba else 0.95, spec=0.5, perfil=DIENTE[4], dither=0)
    # babas: hilos transparentes que cuelgan del labio y acaban en gota
    for x0, L, ladeo in ((58.3, 5.5, -1.2), (69.8, 4.5, 1.0)):
        y0 = yu(x0) + 2
        cam = curva([(x0, y0), (x0 + ladeo, y0 + L * 0.55), (x0 + ladeo * 0.4, y0 + L)], 5, cerrada=False)
        hilo = np.zeros((C.h, C.w), bool)
        for a, b in zip(cam, cam[1:]): hilo |= C.capsula(a, b, 0.9 - 0.3 * (b[1] - y0) / L)
        C.tinte(hilo, "#d8f4c8", 0.7)
        C.tinte(hilo & (C.xx < np.interp(C.yy, [c[1] for c in cam], [c[0] for c in cam])), "#ffffff", 0.35)
        _gota_baba(C, *cam[-1])
    # lóbulo de abajo: cuenco abombado, con su canto claro mirando arriba
    inf = C.poly(curva([(27, 56), (36, 62), (50, 65.5), (64, 66.5), (78, 65.5), (92, 62), (101, 56)] + inf_pts, 8))
    I_inf = np.clip(C.I_esfera(56, 60, 44, 22, spec=0.2) * 0.75 + C.I_borde(inf) * 0.3, 0, 1)
    C.pieza(inf, C.color(I_inf, PLANTA), perfil=PLANTA[8])
    _canto(C, inf, arriba=True, ramp=PLANTA)
    # lóbulo de arriba: concha abombada, canto con grosor sobre la boca
    sup = C.poly(curva(sup_pts + [(92, 50), (78, 46.5), (64, 45.5), (50, 46.5), (36, 50)], 8))
    I_sup = np.clip(C.I_esfera(54, 26, 44, 30, spec=0.35, brillo=14) * 0.8 + C.I_borde(sup) * 0.25, 0, 1)
    C.pieza(sup, C.color(I_sup, PLANTA), perfil=PLANTA[8])
    _canto(C, sup, arriba=False, ramp=PLANTA)
    # surcos suaves que bajan hacia el canto (la nervadura del lóbulo)
    for m_, arriba in ((sup, True), (inf, False)):
        dentro = ndimage.binary_erosion(m_, iterations=3)
        for k in (-3, -1.5, 0, 1.5, 3):
            if arriba: a, b = (64 + k * 5, 24 + abs(k) * 2.2), (64 + k * 9, 44 - abs(k) * 1.5)
            else: a, b = (64 + k * 9, 69 - abs(k) * 0.8), (64 + k * 5.5, 79 - abs(k) * 1.2)
            surco = C.capsula(a, b, 0.7) & dentro
            C.oscurece(surco, 0.86)
            C.tinte(C.capsula((a[0] - 1, a[1]), (b[0] - 1, b[1]), 0.5) & dentro & ~surco, PLANTA[1], 0.3)
    # motas rojas: manchitas con su bulto, de distinto tamaño
    for x, y, r in [(44, 30, 2.5), (58, 24, 1.9), (80, 27, 2.2), (90, 38, 1.8), (36, 42, 2.0), (70, 36, 1.8), (52, 37.6, 1.9), (42, 72, 2.2), (60, 75.4, 1.8), (82, 71, 2.0), (93, 64, 1.8)]:
        _mota(C, x, y, r)
    return C


def _tubo(C, pts, radios, ramp, f=1.0, spec=0.2, perfil=None, dither=0.3, solo=None, brillo=12):
    """Tubo que sigue un camino y cambia de grosor (tallos, raíces, dientes, patas): cada píxel toma
    la luz del tramo cuyo eje tiene más cerca, así no se ven costuras entre tramos."""
    n = len(pts)
    rs = [radios(i / max(1, n - 1)) for i in range(n)] if callable(radios) else list(radios)
    if len(rs) != n:
        rs = list(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rs)), rs))
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); best = np.full((C.h, C.w), np.inf)
    for i in range(n - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]; r0, r1 = rs[i], rs[i + 1]
        dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) + 1e-6
        tt = np.clip(((C.xx - ax) * dx + (C.yy - ay) * dy) / (L * L), 0, 1)
        r = r0 + (r1 - r0) * tt
        qx, qy = C.xx - ax - tt * dx, C.yy - ay - tt * dy; d = np.sqrt(qx * qx + qy * qy)
        mm = d <= r
        px, py = -dy / L, dx / L
        s = np.clip((qx * px + qy * py) / np.maximum(r, 0.3), -1, 1)
        Ii = C._I(s * px, s * py, np.sqrt(1 - s * s), spec=spec, brillo=brillo)
        q = d / np.maximum(r, 0.3)
        upd = mm & (q < best); I[upd] = Ii[upd]; best[upd] = q[upd]; m |= mm
    if solo is not None: m &= solo
    if m.any(): C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=dither), perfil=perfil)
    return m


def _canto(C, m, arriba, ramp, grosor=3.0):
    """Canto con grosor en el borde de un lóbulo: el borde que da a la boca se lee como un labio redondo,
    más claro y amarillento, con la cara de delante cogiendo luz y la de dentro en sombra."""
    sh = int(round(grosor)) if arriba else -int(round(grosor))              # mira si hay lóbulo 'grosor' px hacia la boca
    banda = m & ~np.roll(m, sh, axis=0)
    d = ndimage.distance_transform_edt(m)
    t = np.clip(d / grosor, 0, 1)
    ny = (1 - t * 2) * (-1 if arriba else 1)                                     # cara de dentro hacia la boca, de fuera hacia el lóbulo
    I = C._I(np.zeros_like(ny) - 0.25, ny * 0.85, np.sqrt(np.clip(1 - ny * ny * 0.72, 0.05, 1)), spec=0.45)
    LAB = tonos(["#f0f8a8", "#c8e070", "#94c048", "#68983a", "#467028", "#2c4c1c"], 8)
    C.rgb[banda] = C.color(I, LAB, dither=0.15)[banda]


def _hoja_dentada(C, base, tip, curv, W, f=1.0, rnd=None, ramp=None):
    """Hoja curva de borde dentado: plegada por el nervio central (una mitad más clara que la otra),
    nervios laterales que van hacia la punta y punta afilada."""
    ramp = ramp or PLANTA
    (bx, by), (tx, ty) = base, tip
    mx, my = (bx + tx) / 2, (by + ty) / 2; L = math.hypot(tx - bx, ty - by)
    px, py = -(ty - by) / L, (tx - bx) / L
    if py > 0: px, py = -px, -py                                                  # la normal 'p' apunta hacia arriba
    cx, cy = mx + px * curv, my + py * curv
    N = 48; T = np.linspace(0, 1, N)
    S = np.array([((1 - t) ** 2 * bx + 2 * (1 - t) * t * cx + t * t * tx, (1 - t) ** 2 * by + 2 * (1 - t) * t * cy + t * t * ty) for t in T])
    tg = np.gradient(S, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]
    nrm = np.stack([-tg[:, 1], tg[:, 0]], 1)
    nrm[nrm[:, 1] > 0] *= -1                                                      # 'arriba' de la hoja
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    k = np.argmin(d, axis=2); t = T[k]
    lado = (C.xx - S[k, 0]) * nrm[k, 0] + (C.yy - S[k, 1]) * nrm[k, 1]
    w = W * np.sin(np.pi * np.clip(t, 0, 1) ** 0.75) ** 0.9 * (1 - 0.15 * t) + 0.6 * (t < 0.15)
    dientes = 9
    saw = (t * dientes + (lado > 0) * 0.5) % 1                                    # dientes de sierra que miran a la punta
    w_e = w * (1 + 0.22 * saw * (t > 0.12) * (t < 0.95))
    m = (np.abs(lado) <= w_e) & (t > 0.0)
    s = np.clip(lado / np.maximum(w, 0.5), -1, 1)
    nx = nrm[k, 0] * s * 0.75 + 0.05; ny = nrm[k, 1] * s * 0.75 - 0.45
    I = C._I(nx, ny, np.ones_like(nx), spec=0.25) * 0.85 + 0.08 * (lado > 0)
    nervio = np.abs(s) < 0.14
    lat = (np.abs((t * 7 - np.abs(s) * 0.9) % 1) < 0.07) & (np.abs(s) > 0.2) & (np.abs(s) < 0.8)
    I = np.where(nervio, np.clip(I + 0.25, 0, 1), I)
    I = np.where((s < -0.14) & (s > -0.3), I * 0.75, I)                           # sombra bajo el nervio
    I = np.where(lat, I * 0.84, I)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.25), perfil=ramp[8])
    for tt, ss, r in ((0.45, 0.42, 2.0), (0.7, -0.38, 1.8), (0.3, -0.48, 1.9), (0.58, 0.1, 1.7)):
        i = int(tt * (N - 1)); x = S[i, 0] + nrm[i, 0] * ss * W * 0.8; y = S[i, 1] + nrm[i, 1] * ss * W * 0.8
        _mota(C, x, y, r * f ** 0.5, solo=m)
    return m


def _terrones(C, rnd):
    """Terrones sueltos alrededor del pie del tallo: grumos irregulares de distinto tamaño, unos encima de otros,
    cada uno con su cara de luz, su sombra y algún poro; tapan el arranque del tallo sin formar una franja."""
    for cx, cy, rx, ry in [(49.5, 101.6, 3.4, 2.4), (84, 102.6, 3.0, 2.2), (57, 102.4, 4.4, 2.8), (76.6, 102.8, 4.6, 2.9),
                           (66.6, 103.4, 4.0, 2.4), (53.2, 99.4, 2.6, 1.9), (71.4, 99.6, 3.0, 2.0), (61.2, 99.8, 2.4, 1.7), (80.4, 99.8, 2.0, 1.5)]:
        pts = [(cx + rx * math.cos(a) * rnd.uniform(0.78, 1.12), cy + ry * math.sin(a) * rnd.uniform(0.75, 1.1)) for a in np.linspace(0, 2 * math.pi, 7, endpoint=False) + rnd.uniform(0, 1)]
        t = C.poly(curva(pts, 5))
        I = np.clip(C.I_esfera(cx - rx * 0.3, cy - ry * 0.35, rx * 1.15, ry * 1.2, spec=0.06) * 0.85 + C.I_borde(t) * 0.3 + 0.05, 0, 1)
        C.pieza(t, C.color(I, TIERRA_H, dither=0.25), perfil=TIERRA_H[6])
        px_, py_ = cx + rx * 0.25, cy + ry * 0.2                                         # un poro con su labio claro
        C.oscurece(C.elipse(px_, py_, 0.9, 0.7) & t, 0.6); C.px([(px_ + 0.6, py_ + 0.9)], TIERRA_H[2])


def _mota(C, x, y, r, solo=None):
    """Mota roja de la dionea: un granito redondo y abombado, con su brillo arriba a la izquierda y sombra abajo."""
    MOTA = tonos(["#ffb49a", "#ff6a58", "#d8343a", "#a01c2a", "#6a1020", "#420a16"], 8)
    m = C.elipse(x, y, r, r * 0.92)
    if solo is not None: m &= solo
    if not m.any(): return
    C.pieza(m, C.color(C.I_esfera(x - 0.4, y - 0.4, r, r * 0.92, spec=0.5, brillo=10), MOTA, dither=0))
    C.oscurece(m & ~C.elipse(x - 0.5, y - 0.5, r * 0.85, r * 0.8), 0.72)                # canto en sombra abajo a la derecha
    C.px([(x - r * 0.45, y - r * 0.45)], "#ffe4d8")                                     # brillo


def _gota_baba(C, gx, gy):
    """Gota de baba que cuelga del hilo: estrecha arriba y redonda abajo, translúcida (deja ver la boca),
    con el brillo arriba a la izquierda y la luz que la atraviesa abajo a la derecha."""
    cuello = C.capsula((gx, gy - 0.4), (gx, gy + 2.6), 0.7, 1.7)
    bola = C.elipse(gx, gy + 3.6, 2.7, 2.6)
    g = cuello | bola
    C.tinte(g, "#b4e49c", 0.6)                                                        # el verde de la baba sobre lo que hay detrás
    C.tinte(g & ~ndimage.binary_erosion(g) & (C.xx + C.yy > gx + gy + 2.6), "#2e5a22", 0.75)   # canto de la gota, más denso abajo a la derecha
    C.tinte(g & ~ndimage.binary_erosion(g) & (C.xx + C.yy <= gx + gy + 2.6), "#5e9448", 0.6)
    C.tinte(C.elipse(gx + 0.6, gy + 4.6, 1.2, 0.8) & g, "#f2ffe8", 0.6)               # luz que atraviesa la gota
    C.tinte(C.capsula((gx - 0.9, gy + 2.2), (gx - 1.1, gy + 3.6), 0.55) & g, "#ffffff", 0.85)   # brillo
    C.px([(gx - 1.2, gy + 2.4)], "#ffffff")
    C.oscurece(C.elipse(gx + 1, gy + 6.6, 1.8, 0.6) & ~g, 0.8)                          # su sombra en el diente o la boca

# ---------------------------------------------------------------- T11 bandido de niebla (120x132)
def bandido():
    C = Comp(120, 132); rnd = random.Random(11)
    # cuerpo de niebla que se deshace hacia abajo en jirones
    cuerpo = C.poly([(36, 70), (84, 70), (88, 104), (74, 124), (60, 116), (46, 126), (32, 104)])
    I = C.I_borde(cuerpo, spec=0.1) * 0.7 + 0.2
    C.pieza(cuerpo, C.color(np.clip(I, 0, 1), NIEBLA[2:], dither=0.5))
    ruido = np.random.RandomState(3).rand(132, 120)
    deshace = cuerpo & (ruido < np.clip((C.yy - 96) / 30, 0, 1))
    C.rgb[deshace] = rgb("#2a2640"); C.dueno[deshace & (ruido < np.clip((C.yy - 108) / 20, 0, 1))] = -1
    for k in range(9):
        x = 38 + k * 6; y = 108 + rnd.uniform(0, 10)
        C.trazo([(x, y), (x + rnd.uniform(-3, 3), y + 6), (x + rnd.uniform(-4, 4), y + 11)], NIEBLA[4])
    # poncho con pliegues, flecos y un remiendo
    pon = C.poly([(46, 48), (74, 48), (90, 62), (100, 92), (20, 92), (30, 62)])
    C.pieza(pon, tela(C, pon, CAPA_V, 28, 12, amp=0.6, base=C.I_borde(pon)), perfil=CAPA_V[8])
    for x in range(23, 98, 3):
        C.trazo([(x, 92), (x + 0.5, 96 + (x % 2) * 2)], CAPA_V[2 + (x % 3)])
    for y0 in (66, 80):                                                          # franjas tejidas que siguen la caída y los pliegues
        yb = y0 + 0.003 * (C.xx - 60) ** 2 + 1.3 * np.sin(2 * math.pi * (C.xx - 28) / 12)
        banda = pon & (np.abs(C.yy - yb) < 1.3)
        C.tinte(banda, "#d86a50", 0.62)
        C.tinte(pon & (np.abs(C.yy - yb - 2.4) < 0.6), "#e8c898", 0.4)
    # mano de niebla con una navaja
    mano = C.elipse(24, 80, 4.6, 4)
    C.pieza(mano, C.color(C.I_esfera(23, 79, 4.6, 4), NIEBLA[1:]), perfil=NIEBLA[8])
    C.pieza(C.capsula((20, 79), (14, 77), 1.6), C.color(C.I_cil((20, 79), (14, 77), 1.6, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
    hoja_n = C.poly([(14, 76), (14, 78.6), (4, 74), (6, 73)])
    C.pieza(hoja_n, C.color(C.I_borde(hoja_n, spec=0.9) * 0.5 + 0.45, HIERRO, dither=0), perfil=HIERRO[9])
    # pañuelo rojo de bandido con estampado
    pan = C.poly([(40, 44), (80, 44), (60, 64)])
    C.pieza(pan, C.color(C.I_borde(pan, spec=0.1) * 0.7 + 0.25, ROJO), perfil=ROJO[8])
    for x, y in [(50, 48), (60, 50), (70, 48), (55, 54), (65, 54), (60, 58)]:
        C.pieza(C.elipse(x, y, 1.4, 1.2), plano_color(C, "#f0e4d0"))
    C.trazo([(46, 46), (60, 49), (74, 46)], ROJO[6], solo=pan)
    C.pieza(C.elipse(78, 46, 3, 2.4), C.color(C.I_esfera(77, 45, 3, 2.4), ROJO, dither=0), perfil=ROJO[8])   # nudo
    for a, b in [((80, 47), (86, 56)), ((80, 47), (84, 58))]:
        C.pieza(C.capsula(a, b, 1.4, 1), C.color(C.I_cil(a, b, 1.4), ROJO, dither=0), perfil=ROJO[8])
    # cara: niebla en la sombra del ala, solo se ven los ojos
    # la cabeza es la misma niebla del cuerpo, que sube por el cuello y se mete bajo el ala: en sombra, se desdibuja por los lados
    cara = C.poly(curva([(48, 30), (72, 30), (73, 38), (68, 46), (60, 48), (52, 46), (47, 38)], 6))
    Ic = C.I_esfera(58, 38, 14, 12) * np.clip((C.yy - 26) / 22, 0.25, 1)          # cuanto más cerca del ala, más oscura
    C.pieza(cara, C.color(np.clip(Ic * 0.6, 0, 1), NIEBLA[3:]), perfil=NIEBLA[9])
    for k in range(6):                                                          # jirones que escapan por los lados de la cara
        d = -1 if k % 2 else 1; y = 34 + k * 2
        C.trazo([(60 + d * 12, y), (60 + d * (15 + k % 3), y - 1), (60 + d * (17 + k % 2), y - 3)], NIEBLA[5])
    for x0 in (54, 66):
        ojo(C, x0, 37, 2.8, 1.6, ["#ffffff", "#c8f0ff", "#58b4ec"], pupila="#1e4f8c", rasgado=True)
    # sombrero de ala ancha: copa con cinta, ala con canto y pluma con barbas
    ala = C.elipse(60, 28, 36, 6.4)
    C.pieza(ala, C.color(C.I_esfera(56, 25, 38, 9, spec=0.2), CAPA_V), perfil=CAPA_V[8])
    C.oscurece(ala & (C.yy > 29), 0.8)
    copa = C.poly([(44, 28), (46, 12), (54, 8), (66, 8), (74, 12), (76, 28)])
    C.pieza(copa, C.color(C.I_borde(copa, spec=0.15) * 0.5 + C.I_esfera(58, 14, 18, 14) * 0.55, CAPA_V), perfil=CAPA_V[8])
    C.trazo([(52, 10), (60, 13), (68, 10)], CAPA_V[7], solo=copa)               # hendidura de la copa
    cinta = copa & (C.yy > 21) & (C.yy < 27)
    C.pieza(cinta, C.color(C.I_borde(cinta) * 0.9, ROJO), perfil=ROJO[8])
    pluma = C.poly(curva([(74, 25), (77, 18), (84, 10), (92, 4), (98, 2), (96, 6), (90, 14), (82, 21), (77, 26)], 6))   # pluma con su barba
    C.pieza(pluma, C.color(C.I_borde(pluma, spec=0.3) * 0.7 + 0.25, tonos(["#ffffff", "#e0dcec", "#b0acc4", "#7a7690", "#4a4660"], 7)), perfil="#3a3650")
    C.trazo(curva([(75, 26), (80, 19), (88, 10), (97, 3)], 5, cerrada=False), "#ffffff")
    for k in range(9):
        t = k / 9; x = 76 + 20 * t; y = 24 - 20 * t
        C.trazo([(x, y), (x + 2.6, y + 2.2)], "#8a86a0", solo=pluma)
    return C


# ---------------------------------------------------------------- J01 señora de la niebla, jefe (144x168)
def dama():
    C = Comp(144, 168); rnd = random.Random(9)
    rs = np.random.RandomState(9)
    # melena de niebla que cae por detrás, ondulada
    pts = [(52, 22), (92, 22), (100, 40)]
    for k in range(8): pts.append((104 + 4 * math.sin(k), 50 + k * 9))
    pts += [(96, 122), (92, 84), (52, 84), (48, 122)]
    for k in range(8): pts.append((40 - 4 * math.sin(k), 113 - k * 9))
    pts += [(44, 40)]
    pelo = C.poly(pts)
    C.pieza(pelo, tela(C, pelo, NIEBLA[2:], 30, 9, amp=0.7, base=C.I_borde(pelo)), perfil=NIEBLA[9])
    # vestido de niebla: se ensancha y se deshace en jirones abajo
    ves = C.poly(curva([(54, 64), (90, 64), (100, 100), (112, 134), (124, 162), (72, 158), (20, 162), (32, 134), (44, 100)], 6))
    C.pieza(ves, tela(C, ves, NIEBLA, 40, 14, amp=0.55, base=C.I_borde(ves)), perfil=NIEBLA[8])
    deshace = ves & (rs.rand(168, 144) < np.clip((C.yy - 128) / 36, 0, 1))
    C.dueno[deshace & (rs.rand(168, 144) < 0.7)] = -1
    C.rgb[deshace] = rgb(NIEBLA[6])
    for k in range(14):
        x = 26 + k * 7; y = 150 + rnd.uniform(0, 8)
        C.trazo([(x, y), (x + rnd.uniform(-4, 4), y + 6), (x + rnd.uniform(-6, 6), y + 12)], NIEBLA[5])
    for x, y in [(60, 100), (84, 112), (70, 128), (52, 124), (94, 136)]:            # copos bordados en el vestido
        for a in range(0, 180, 60):
            dx, dy = math.cos(math.radians(a)) * 3, math.sin(math.radians(a)) * 3
            C.trazo([(x - dx, y - dy), (x + dx, y + dy)], "#d8f4ff", solo=ves)
        C.px([(x, y)], "#ffffff")
    # cuerpo y brazos de mangas largas; manos unidas delante, con dedos
    torso = C.poly(curva([(60, 47), (84, 47), (92, 53), (85, 66), (84, 80), (60, 80), (59, 66), (52, 53)], 6))
    C.pieza(torso, C.color(np.clip(C.I_cil_v(70, 20, spec=0.2) * 0.7 + C.I_borde(torso) * 0.35, 0, 1), NIEBLA), perfil=NIEBLA[8])
    for k in range(5): C.trazo([(62 + k * 5, 56), (64 + k * 3.6, 78)], NIEBLA[4], solo=torso)     # costuras del corpiño
    for d in (-1, 1):                                                          # mangas de campana que caen hasta las manos
        man = C.poly(curva([(72 + d * 19, 49), (72 + d * 25, 54), (72 + d * 26, 70), (72 + d * 27, 88), (72 + d * 22, 99), (72 + d * 6, 97), (72 + d * 9, 84), (72 + d * 13, 60)], 6))
        C.pieza(man, tela(C, man, NIEBLA, 72 + d * 18, 7, amp=0.6, base=C.I_borde(man)), perfil=NIEBLA[8])
        C.trazo([(72 + d * 22, 98), (72 + d * 6, 96)], NIEBLA[6], solo=man)
    PIEL_P = tonos(["#ffffff", "#e8e4f4", "#c4bed8", "#9a94b4", "#6e6890"], 8)
    manos = C.elipse(72, 94, 7, 5)
    C.pieza(manos, C.color(C.I_esfera(71, 91, 7, 5, spec=0.3), PIEL_P), perfil=PIEL_P[7])
    for k in range(4): C.trazo([(66 + k * 3.4, 92), (67 + k * 3.4, 98)], PIEL_P[5], solo=manos)
    # cuello y cara pálida como una máscara: pómulos altos, ojos hundidos que brillan, labios finos
    C.pieza(C.capsula((72, 50), (72, 42), 6), C.color(C.I_cil((72, 50), (72, 42), 6), PIEL_P), perfil=PIEL_P[7])
    cara_m, cara_I = union_I(C, [(72, 32, 13, 15), (65, 36, 5, 4), (79, 36, 5, 4), (72, 44, 7, 4)], spec=0.2)
    C.pieza(cara_m, C.color(cara_I, PIEL_P), perfil=PIEL_P[7])
    for x0 in (66, 78):
        C.oscurece(C.elipse(x0, 31, 5, 3.4) & cara_m, 0.6)
        ojo(C, x0, 31.5, 3, 1.8, ["#ffffff", "#bfe8ff", "#58b4ec", "#1e4f8c"], pupila="#0a1a30", rasgado=False)
        C.trazo([(x0 - 4, 28), (x0, 27), (x0 + 4, 28.4)], PIEL_P[6], solo=cara_m)
    C.trazo([(72, 33), (72, 38)], PIEL_P[3], solo=cara_m); C.px([(71, 39), (73, 39)], PIEL_P[5])
    C.trazo([(68, 42.4), (72, 41.8), (76, 42.4)], "#6a6490"); C.trazo([(69, 43.6), (75, 43.6)], "#a8a2c4")
    # corona de humo helado: aro con puntas de hielo y gemas
    aro = C.elipse(72, 19, 17, 4.6) & ~C.elipse(72, 18, 15, 3)
    C.pieza(aro, C.color(C.I_esfera(70, 17, 17, 5, spec=0.6), tonos(["#d8d4e8", "#8a86a0", "#4a4660", "#26243a"], 7)), perfil="#14121e")
    for k, (x, h) in enumerate([(56, 10), (62, 14), (67, 18), (72, 22), (77, 18), (82, 14), (88, 10)]):
        pu = C.poly([(x - 2.2, 18), (x + 2.2, 18), (x, 18 - h)])
        C.pieza(pu, C.color(C.I_borde(pu, spec=0.9) * 0.5 + 0.45, HIELO), perfil=HIELO[7])
        if k % 2 == 1: C.pieza(C.elipse(x, 16, 1.6, 1.8), C.color(C.I_esfera(x - 0.5, 15.5, 1.6, 1.8, spec=0.9), tonos(["#ffffff", "#9bdcff", "#2f7fcc", "#14306a"], 5), dither=0))
    for k in range(6):                                                         # humo que sube de la corona
        x = 58 + k * 6; C.trazo([(x, 6), (x + rnd.uniform(-2, 2), 2), (x + rnd.uniform(-3, 3), -2)], NIEBLA[3])
    return C

GUIONES = {"T10": raiz, "T11": bandido, "J01": dama, "T03": hojarasca, "T04": soldadito, "T08": murcielago, "T01": diablillo, "T02": espantapajaros, "MAGO": mago, "T05": piedrecita, "T07": cazo, "T12": escarabajo}

if __name__ == "__main__":
    import sys, importlib
    from pathlib import Path
    # Las familias nuevas viven en familias/<nombre>.py, cada una con su propio GUIONES,
    # para que varios artistas puedan dibujar a la vez sin tocar este archivo.
    FAM = Path(__file__).parent / "familias"
    sys.path.insert(0, str(FAM))
    for f in sorted(FAM.glob("*.py")):
        GUIONES.update(importlib.import_module(f.stem).GUIONES)
    for k in (sys.argv[1:] or list(GUIONES)):
        guardar(k, GUIONES[k]())
