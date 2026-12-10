# Todos los personajes a doble resolución con el método del cíclope (ver "Cómo se dibuja un villano"
# en el documento de diseño): detalle parejo, piezas integradas, volumen por forma real.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER
from hd import tonos
from hd2 import LUZ, Comp, union_I, mechon, dedos, miembro, HIERRO, PIELH, PELAJE, MADERA, CUERO
from villanos_det import R

PAL = {}


def guardar(nombre, C):
    if not hasattr(C, "final"):                         # envoltorios de familias que solo saben dar su png
        C.png().save(rutas.sprite_hd(nombre)); return
    img = C.final()
    if getattr(C, "suelo", None):                       # sombra de contacto en el suelo: semitransparente, sin tinta
        cx, cy, rx, ry = C.suelo
        d = ((C.xx - cx) / rx) ** 2 + ((C.yy - cy) / ry) ** 2
        vacio = img[..., 3] == 0
        a = np.where(d < 1, 70 + 60 * (d < 0.45), 0) * vacio
        img[a > 0, :3] = (22, 18, 30); img[a > 0, 3] = a[a > 0]
    for col, a in getattr(C, "velos", []):              # velos semitransparentes (vapor): encima de todo, sin tinta
        a = a[..., None]; base_a = img[..., 3:4] / 255.0
        out_a = a + base_a * (1 - a)
        rgbf = (col * a + img[..., :3] * base_a * (1 - a)) / np.maximum(out_a, 1e-6)
        k = a[..., 0] > 0
        img[k, :3] = np.clip(rgbf[k], 0, 255).astype(np.uint8); img[k, 3] = (out_a[k, 0] * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(rutas.sprite_hd(nombre))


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
LIQUEN = tonos(["#fff6a8", "#f2dc5c", "#d2b23c", "#a0862a", "#6a561c"], 6)


def grieta(C, m, pts, w0, w1, ramp):
    """Grieta de roca: hendidura que se afina; su labio de abajo a la derecha recibe la luz."""
    g = np.zeros(m.shape, bool); n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        g |= C.capsula(a, b, w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n)
    g &= m
    if not g.any(): return g
    sh = lambda k, dy, dx: ndimage.shift(k.astype(float), (dy, dx), order=0) > 0
    labio = sh(g, 1, 1) & m & ~g; sombra = sh(g, -1, -1) & m & ~g
    C.rgb[sombra] = (C.rgb[sombra] * 0.72).astype(np.uint8)
    C.rgb[labio] = rgb(ramp[1])
    C.rgb[g] = rgb(ramp[8]); C.rgb[g & ndimage.binary_erosion(g)] = rgb("#16120e")
    return g


def cresta(C, pts, A, wa, wb, rs, ruido_=0.6):
    """Saliente de roca tallada a lo largo de una línea: altura A, cara de arriba de anchura wa y cara de abajo wb.
    Devuelve el campo de altura y los puntos de la arista (algo quebrada por el ruido)."""
    P = np.array(pts, float); seg = P[1:] - P[:-1]; Ls = np.hypot(seg[:, 0], seg[:, 1]); Lt = Ls.sum()
    best = np.full(C.xx.shape, 1e9); dp = np.zeros_like(C.xx); tg = np.zeros_like(C.xx); acc = 0.0
    for (ax, ay), (dx, dy), L in zip(P[:-1], seg, Ls):
        t = np.clip(((C.xx - ax) * dx + (C.yy - ay) * dy) / (L * L), 0, 1)
        qx, qy = ax + t * dx, ay + t * dy; d = np.hypot(C.xx - qx, C.yy - qy)
        s_ = ((C.xx - ax) * -dy + (C.yy - ay) * dx) / L                          # positivo: por debajo de la línea
        k = d < best; best[k] = d[k]; dp[k] = s_[k]; tg[k] = (acc + t[k] * L) / Lt; acc += L
    nz = np.interp(tg, np.linspace(0, 1, 12), rs.uniform(-1, 1, 12)) * ruido_
    dp = dp + nz
    fuera = np.clip(np.maximum(-tg * Lt, (tg - 1) * Lt), 0, None)                # más allá de las puntas
    amp = A * np.clip(np.sin(np.pi * np.clip(tg, 0, 1)) * 1.6, 0, 1) ** 0.5 * np.exp(-(fuera / 1.5) ** 2)
    w = np.where(dp < 0, wa, wb)
    H = amp * np.exp(-np.abs(dp / w) ** 2.2)
    arista = []
    for k in range(int(Lt) + 1):
        tt = k / max(1, int(Lt)); acc = 0.0
        for (ax, ay), (dx, dy), L in zip(P[:-1], seg, Ls):
            if acc + L >= tt * Lt - 1e-6:
                u = (tt * Lt - acc) / L
                arista.append((ax + u * dx, ay + u * dy)); break
            acc += L
    return H, arista


def hoyo(C, x, y, r, m):
    """Hoyo de roca porosa de 2-3 px: labio claro arriba a la izquierda y fondo oscuro abajo a la derecha."""
    x, y = int(x), int(y); n = 2 if r < 1.2 else 3
    if not m[y - 1:y + n + 1, x - 1:x + n + 1].all() if y > 0 and x > 0 else True: return
    hueco = [(x + i, y + j) for i in range(n) for j in range(n) if not (n == 3 and (i, j) in ((0, 0), (2, 2), (2, 0)))]
    C.px([(x - 1, y + j) for j in range(n - 1)] + [(x + i, y - 1) for i in range(n - 1)], ROCA[1])
    C.px(hueco, ROCA[6])
    C.px([(x + n - 1, y + n - 1), (x + n - 2, y + n - 1)] if n == 3 else [(x + 1, y + 1)], ROCA[8])


def piedrecita():
    C = Comp(128, 96); rnd = random.Random(5); rs = np.random.RandomState(55)
    # la roca: contorno curvo, con mellas y desconchones; abajo se recoge hacia dentro al tocar el suelo
    roca = C.poly(curva([(12, 84.5), (8, 80), (6, 72), (12, 60), (19, 50), (24, 48), (28, 41), (39, 32), (51, 26.5), (64, 24.5),
                         (77, 25.5), (88, 29), (96, 34), (100, 38.5), (104, 38), (111, 46), (117, 57), (120, 67), (118, 73),
                         (121, 79), (118, 84.5), (112, 88.6), (102, 91.4), (95, 92.4), (93, 91), (91, 92.6), (78, 93.3), (66, 93.7),
                         (54, 93.3), (42, 92.5), (37.5, 91.9), (36, 90.4), (34.2, 91.4), (28, 90), (20, 87.8)], 8))
    # volumen: el canto redondeado del conjunto + unas caras suaves de piedra partida
    caras = [(30, 50), (58, 36), (88, 42), (24, 76), (52, 66), (86, 66), (108, 78), (64, 88)]
    S = np.array(caras, float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    normales = [(-0.5, -0.5), (-0.1, -0.8), (0.45, -0.5), (-0.6, 0.1), (-0.15, -0.2), (0.35, 0.0), (0.7, 0.25), (0.15, 0.2)]
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for k, (a, b) in enumerate(normales): nx[cel == k] = a; ny[cel == k] = b
    nx = ndimage.gaussian_filter(nx, 1.2); ny = ndimage.gaussian_filter(ny, 1.2)
    gx, gy = relieve(C, roca, 9)
    # relieve de la cara tallado en la misma piedra: cejas, pómulos, nariz, labio de abajo y mentón
    H = np.zeros_like(C.xx); aristas = []
    for x0, d_ in ((48, 1), (80, -1)):                                            # cejas: cara de arriba suave, cara de abajo a pico
        h_, ar = cresta(C, [(x0 - 12 * d_, 45.8), (x0 - 2 * d_, 49.2), (x0 + 10 * d_, 53.2)][::d_], 6.5, 4.6, 3.2, rs)
        H += h_; Hb = h_ if x0 == 48 else Hb + h_; aristas.append(ar)
    h_, ar_lab = cresta(C, [(48.5, 80.6), (55, 78.9), (64, 78.3), (73, 78.9), (79.5, 80.6)], 3.4, 1.4, 2.6, rs, ruido_=0.3)   # labio de abajo
    H += h_
    for cx_, cy_, rx_, ry_, a_ in [(44, 69, 7, 5, 3.6), (84, 69, 7, 5, 3.4), (64.5, 64, 3, 6.5, 3.6), (65, 70, 3.8, 2.6, 2.6), (64, 89, 11, 3.5, 1.6)]:
        H += a_ * np.exp(-(((C.xx - cx_) / rx_) ** 2 + ((C.yy - cy_) / ry_) ** 2))
    H = ndimage.gaussian_filter(H, 0.5)
    hy, hx = np.gradient(H)
    esf = C.I_esfera(52, 44, 76, 62, spec=0.08)
    I = C._I(nx - gx * 0.9 - hx * 1.3, ny - gy * 0.9 - hy * 1.3, np.ones_like(nx), spec=0.1) * 0.62 + esf * 0.46
    hby = np.gradient(ndimage.gaussian_filter(Hb, 0.5))[0]; Tb = Hb / 6.5                 # las cejas, más marcadas:
    I = I + np.where(hby >= 0, 0.22 * Tb, -0.6 * Tb ** 0.8)                                 # cara de arriba con luz, panza en sombra
    C.pieza(roca, C.color(np.clip(I, 0, 1), ROCA, dither=0.35), perfil=ROCA[9])
    arista = roca & ((ds[..., 1] - ds[..., 0]) < 1.0)
    C.rgb[arista & (C.yy < 62) & (C.xx < 90) & (np.abs(H) < 0.4)] = rgb(ROCA[1])
    # sombra de contacto a lo largo de la base: la roca se oscurece al recogerse hacia el suelo
    base = np.clip((C.yy - 84) / 9, 0, 1) * roca
    C.rgb[:] = (C.rgb * (1 - 0.45 * base[..., None] ** 1.3)).astype(np.uint8)
    # desconchones en los bordes: huecos cóncavos con su pared clara abajo
    for cx, cy, rx, ry in [(104, 42, 4, 3), (14, 64, 3.4, 4), (116, 80, 3, 4), (28, 44, 3.4, 2.6), (40, 89, 5, 2.4), (86, 90, 4, 2)]:
        concavo(C, C.elipse(cx, cy, rx, ry) & roca, cx, cy, rx, ry, ROCA, f=0.92)
    # grietas con su labio iluminado; la del entrecejo sube hasta el musgo
    for pts, w0, w1 in [([(24, 58), (29, 64), (27, 71), (31, 78)], 1.0, 0.4), ([(29, 64), (35, 66)], 0.7, 0.3),
                        ([(98, 50), (93, 57), (97, 64), (95, 70)], 1.0, 0.4), ([(68, 82), (74, 86), (78, 92)], 0.9, 0.4),
                        ([(64, 35), (63, 41), (64.5, 47), (63.2, 52), (64, 57)], 1.1, 0.5), ([(112, 60), (106, 63)], 0.8, 0.3)]:
        grieta(C, roca, pts, w0, w1, ROCA)
    # hoyos de la piedra porosa, también en la mitad derecha y en el centro de la cara
    zonas = roca & ~(((C.xx - 48) / 9) ** 2 + ((C.yy - 57) / 5) ** 2 < 1) & ~(((C.xx - 80) / 9) ** 2 + ((C.yy - 57) / 5) ** 2 < 1) \
        & ~(((C.xx - 64) / 17) ** 2 + ((C.yy - 79) / 5) ** 2 < 1) & (C.yy > 40)
    ys, xs = np.where(zonas); hechos = []
    while len(hechos) < 34:
        k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
        if all((x - a) ** 2 + (y - b) ** 2 > 36 for a, b in hechos):
            hechos.append((x, y)); hoyo(C, x, y, rnd.choice([0.9, 1.1, 1.3, 1.5]), roca)
    # líquenes amarillos: costras de bolitas en la cara que mira a la luz y en los lados
    for cx, cy, n in [(30, 72, 8), (98, 76, 6), (20, 60, 5), (88, 86, 5), (108, 64, 4), (46, 86, 4)]:
        for _ in range(n):
            x = cx + rnd.uniform(-3.5, 3.5); y = cy + rnd.uniform(-2.5, 2.5); r = rnd.uniform(0.8, 1.6)
            mm = C.elipse(x, y, r, r) & roca
            if mm.any(): C.pieza(mm, C.color(C.I_esfera(x - 0.3, y - 0.3, r, r, spec=0.3), LIQUEN, dither=0), perfil=LIQUEN[5])
    # cuencas hundidas bajo el saliente de las cejas
    for x0, d_ in ((48, 1), (80, -1)):
        C.oscurece(C.elipse(x0, 56.5, 11, 6.2) & roca, 0.78)
        C.oscurece(C.elipse(x0, 57, 8, 4.2) & roca, 0.82)
    # ojos: hueco oscuro, iris de brasa, pupila, brillo y párpado de piedra que corta el iris en diagonal
    for x0, d_ in ((48, 1), (80, -1)):
        C.pieza(C.elipse(x0, 58, 6.2, 3.4), plano_color(C, "#221c16"))
        ojo(C, x0 + 0.4 * d_, 58.3, 3.4, 2.7, ["#ffe68a", "#ffb43c", "#e07a20", "#9a3c12"], pupila="#1a0a04")
        a_, b_ = (x0 - 6.5 * d_, 55.0), (x0 + 5.5 * d_, 57.8)
        lid = C.capsula(a_, b_, 1.3, 1.6)
        C.pieza(lid, C.color(C.I_cil(a_, b_, 1.6, spec=0.2), ROCA, dither=0), perfil=ROCA[8])
        C.trazo([(x0 - 5 * d_, 61.6), (x0, 62.2), (x0 + 5 * d_, 61.6)], ROCA[2], solo=roca)    # párpado de abajo
    # aristas de las cejas: claras y quebradas, con mellas donde la piedra ha saltado
    for i, ar in enumerate(aristas):
        xa, xb = int(round(min(ar[0][0], ar[-1][0]))) + 1, int(round(max(ar[0][0], ar[-1][0])))
        n = xb - xa; huecos = {xa + int(n * 0.3), xa + int(n * 0.3) + 1, xa + int(n * 0.7)}
        mellas = (xa + int(n * 0.45), xa + int(n * 0.85)) if i == 0 else (xa + int(n * 0.18), xa + int(n * 0.58))
        for x in range(xa, xb):
            col = Hb[:, x]
            if col.max() < 2: continue
            yc = int(np.where(col >= col.max() * 0.8)[0].max())                      # donde la piedra cae a pico
            if x in mellas:
                C.px([(x, yc)], ROCA[8]); C.px([(x, yc + 1)], ROCA[8]); C.px([(x, yc - 1)], ROCA[4]); continue
            C.px([(x, yc + 1)], ROCA[7]); C.px([(x, yc + 2)], ROCA[6])
            if x not in huecos: C.px([(x, yc)], ROCA[0]); C.px([(x, yc - 1)], ROCA[2])
    # el ceño: la piedra se pliega entre las cejas
    C.trazo([(62, 54), (63, 58), (62, 61)], ROCA[8], solo=roca); C.trazo([(63, 54), (64, 58)], ROCA[2], solo=roca)
    # boca gruñona: dentro, la sombra que hace el labio de arriba
    boca = C.poly(curva([(48.5, 80.5), (55, 75.8), (64, 74.6), (73, 75.8), (79.5, 80.5), (73, 78.4), (64, 77.6), (55, 78.4)], 8))
    t = np.clip((C.yy - 74.6) / 3.6, 0, 1)
    pal = ["#0c0a07", "#16120d", "#241d16", "#3a3024"]
    idx = np.clip((t * 3.4 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.6).astype(int), 0, 3)
    C.pieza(boca, np.array([rgb(c) for c in pal])[idx].astype(np.uint8))
    C.trazo(curva([(50, 77.6), (56, 73.8), (64, 72.8), (72, 73.8), (78, 77.6)], 4, cerrada=False), ROCA[1], solo=roca & ~boca)
    C.trazo(curva([(51, 79), (56, 75), (64, 74.2), (72, 75), (77, 79)], 4, cerrada=False), ROCA[7], solo=roca & ~boca)
    n = len(ar_lab)                                                                                 # arista del labio de abajo, mellada
    for k, (x, y) in enumerate(ar_lab):
        if k in (0, 1, n - 2, n - 1, int(n * 0.4), int(n * 0.72)): continue
        y_ = y - 0.6
        if k == int(n * 0.55): C.px([(x, y_ + 0.5)], ROCA[7]); continue
        if not boca[int(y_), int(x)]: C.px([(x, y_)], ROCA[0])
    for x, dx in ((48.5, -1), (79.5, 1)):                                                        # pliegues de las comisuras
        C.trazo([(x, 81), (x + 1.5 * dx, 85)], ROCA[8], solo=roca); C.trazo([(x + 1 * dx, 81), (x + 2.5 * dx, 85)], ROCA[2], solo=roca)
    # musgo de la coronilla: casquete que sigue la curva de la roca, con el borde de abajo ondulado
    top = np.full(C.w, 999.0)
    for x in range(C.w):
        c_ = np.where(roca[:, x])[0]
        if len(c_): top[x] = c_[0]
    xs_m = np.arange(C.w) + 0.5; a0, a1 = 37.0, 93.0
    s_m = np.clip((xs_m - a0) / (a1 - a0), 0, 1)
    grosor = 3 + 7.5 * np.sin(np.pi * s_m) ** 0.7 + 1.4 * np.sin(xs_m * 0.55) + 0.9 * np.sin(xs_m * 1.3 + 1)
    borde = np.where((xs_m > a0) & (xs_m < a1), top + grosor, -1)
    musgo = roca & (C.yy < borde[None, :]) & (C.yy > top[None, :] - 3)
    musgo |= (C.yy >= top[None, :] - 1.5) & (C.yy < top[None, :]) & ((C.xx > a0 + 3) & (C.xx < a1 - 3))     # se abomba por encima
    Imu = C.I_esfera(58, 22, 34, 16, spec=0.15) * 0.6 + C.I_borde(musgo) * 0.45
    C.pieza(musgo, C.color(np.clip(Imu, 0, 1), MUSGO, dither=0.4), perfil=MUSGO[6])
    todo = musgo.copy()
    # mechones que cuelgan del borde: largos distintos, se abren con la curva de la roca
    for k in range(19):
        x = a0 + 3 + (a1 - a0 - 6) * (k + rnd.uniform(0.1, 0.9)) / 19
        if abs(x - 64) < 2.5: continue
        y = borde[int(x)] - 1.5
        L = rnd.choice([2, 2.5, 3, 4, 5, 6.5, 8.5]) * (0.55 + 0.6 * math.sin(math.pi * (x - a0) / (a1 - a0)))
        ang = math.pi / 2 + (x - 64) * 0.03 + rnd.uniform(-0.25, 0.25)
        tip = (x + math.cos(ang) * L, y + math.sin(ang) * L); w = rnd.uniform(1.3, 2.0)
        mm = C.capsula((x, y), tip, w, 0.5) & roca
        if mm.any():
            C.pieza(mm, C.color(C.I_cil((x, y), tip, w, spec=0.2) * 0.95, MUSGO, dither=0.2), perfil=MUSGO[6]); todo |= mm
            C.trazo([(x - 0.4, y + 1), (x - 0.4 + math.cos(ang) * L * 0.6, y + math.sin(ang) * L * 0.6)], MUSGO[1], solo=mm)
    # un mechón largo se cuela por la grieta del entrecejo
    yb = borde[64] - 1.5
    for a, b, r0, r1 in [((64, yb), (63.2, yb + 5), 1.7, 1.3), ((63.2, yb + 5), (64.2, yb + 10), 1.3, 0.9), ((64.2, yb + 10), (63.4, yb + 13), 0.9, 0.5)]:
        mm = C.capsula(a, b, r0, r1); C.pieza(mm, C.color(C.I_cil(a, b, r0, spec=0.2) * 0.8, MUSGO, dither=0.1), perfil=MUSGO[6]); todo |= mm
    sombra = (ndimage.shift(todo.astype(float), (2, 1.5), order=0) > 0) & roca & ~todo                 # sombra de contacto verdosa
    C.tinte(sombra, "#1e2a16", 0.5)
    for k in range(40):                                                                           # pelusa: hebras cortas hacia arriba
        x = 42 + rnd.uniform(0, 46); y = top[int(x)] + rnd.uniform(0.5, 2.5)
        mechon(C, x, y, -math.pi / 2 + (x - 64) * 0.025 + rnd.uniform(-0.5, 0.5), rnd.uniform(1.6, 3.2), 1.0, MUSGO, MUSGO[6])
    ys, xs = np.where(musgo)
    for _ in range(40):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([MUSGO[0], MUSGO[1], MUSGO[5]]))
    # brote: tallo con volumen y dos hojitas
    tallo = [(63, 25), (64.5, 19), (63.5, 13)]
    for a, b in zip(tallo, tallo[1:]):
        C.pieza(C.capsula(a, b, 1.4, 1.1), C.color(C.I_cil(a, b, 1.4, spec=0.3), tonos(["#c8a870", "#8a6a3e", "#5a4024", "#382412"], 6), dither=0), perfil="#382412")
    for (x, y, ang) in [(67.5, 12.5, -0.5), (60, 15, 3.5)]:
        ca, sa = math.cos(ang), math.sin(ang)
        P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
        hm = C.poly(curva([P(-4, 0), P(-1, 1.8), P(4, 0), P(-1, -1.6)], 6))
        C.pieza(hm, C.color(C.I_esfera(x - 1, y - 1, 4.5, 2.4, spec=0.3), MUSGO, dither=0), perfil=MUSGO[6])
        C.trazo([P(-3, 0), P(3, 0)], MUSGO[3], solo=hm)
    C.pieza(C.elipse(63.6, 12.4, 1.4, 1.4), C.color(C.I_esfera(63.2, 12, 1.4, 1.4, spec=0.4), MUSGO, dither=0), perfil=MUSGO[6])
    # guijarros a los pies, metidos en la sombra
    for x, y, r in [(5, 92, 2.6), (123, 91.5, 2.8), (116, 94, 1.6)]:
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 1, y - 1, r * 1.3, r, spec=0.3) * 0.8, ROCA, dither=0.1), perfil=ROCA[9])
    C.suelo = (64, 93.2, 58, 3.4)                                                                 # sombra en el suelo (ver guardar)
    return C


# ---------------------------------------------------------------- T07 cazo con patas (128x116)
VAPOR = tonos(["#ffffff", "#eceaf4", "#cfcade", "#aaa4c0", "#86809e"], 7)


def voluta(C, ctrl, r0, r1):
    """Voluta de vapor: tira curva que se afina, se riza al final y se aclara al subir."""
    pts = curva(ctrl, 6, cerrada=False); n = len(pts) - 1
    m = np.zeros((C.h, C.w), bool); t = np.zeros((C.h, C.w))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        bulto = lambda j: 1 + 0.28 * math.sin(j / n * 9.0)                  # bocanadas: se hincha y se estrecha
        ra, rb = (r0 + (r1 - r0) * i / n) * bulto(i), (r0 + (r1 - r0) * (i + 1) / n) * bulto(i + 1)
        mm = C.capsula(a, b, ra, rb) & ~m; t[mm] = i / n; m |= mm
    I = np.clip(C.I_borde(m, spec=0.1) * 0.6 + t * 0.6 - 0.12, 0, 1)
    C.pieza(m, C.color(I, VAPOR, dither=0.3))
    return m


def oxido(C, m, cx, cy, rx, ry, I, rnd, semilla):
    """Mancha de óxido: borde irregular, halo pardo alrededor, color que sigue la luz del metal y picado."""
    rs = np.random.RandomState(semilla)
    ruido_ = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.4); ruido_ = (ruido_ - ruido_.mean()) / (ruido_.std() + 1e-9)
    e = ((C.xx - cx) / rx) ** 2 + ((C.yy - cy) / ry) ** 2
    mancha = m & (e + ruido_ * 0.28 < 1)
    halo = m & ~mancha & (e + ruido_ * 0.28 < 1.9)
    C.tinte(halo, "#6a3a24", 0.32)
    ox = tonos(["#e09a62", "#b8683a", "#8e4628", "#62301c", "#3e1c12"], 7)
    C.rgb[mancha] = C.color(np.clip(I * 0.85 + 0.05, 0, 1), ox, dither=0.4)[mancha]
    ys, xs = np.where(mancha)
    for _ in range(max(1, len(xs) // 10)):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        if mancha[min(y + 1, C.h - 1), min(x + 1, C.w - 1)]: C.px([(x, y)], "#2e140c"); C.px([(x + 1, y + 1)], "#e8a46a")


def vaho(C, ctrl, r0, r1, a0, semilla):
    """Voluta de vapor como velo semitransparente (ver guardar): bocanadas de grosor irregular que nacen
    densas en la rendija, se abren, se aclaran y se deshacen al subir. Sin tinta."""
    rs = np.random.RandomState(semilla)
    pts = curva(ctrl, 8, cerrada=False); n = len(pts) - 1
    t = np.full((C.h, C.w), -1.0); I = np.zeros((C.h, C.w))
    for i, (x, y) in enumerate(pts):
        u = i / n; r = (r0 + (r1 - r0) * u ** 0.8) * (1 + 0.35 * math.sin(i * 1.3 + semilla) + rs.uniform(-0.15, 0.15))
        mm = C.elipse(x, y, r, r * 0.9) & (t < 0)
        I[mm] = C.I_esfera(x - r * 0.3, y - r * 0.35, r * 1.2, r * 1.1, spec=0.15)[mm]; t[mm] = u
    m = t >= 0
    ruido_ = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.1); ruido_ = (ruido_ - ruido_.mean()) / (ruido_.std() + 1e-9)
    a = np.clip(a0 * (1 - t) ** 1.3 + ruido_ * 0.12 * t, 0, 1) * m
    a[a < 0.12] = 0
    a = np.round(a * 4 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.6) / 4     # en escalones, con tramado
    col = C.color(np.clip(I * 0.75 + t * 0.35, 0, 1), VAPOR, dither=0.3)
    C.velos = getattr(C, "velos", []) + [(col, np.clip(a, 0, 1))]


def pata_cazo(C, x0, y0, x1, y1, f, garras, rnd):
    """Pata de hierro forjado de una sola pieza: nace tapada por la panza, baja y se ensancha hacia el pie
    sin juntas, y acaba en tres garras. garras: [(ángulo, largo, abre)] de izquierda a derecha."""
    segs = [((x0, y0), ((x0 * 0.55 + x1 * 0.45), y0 + (y1 - y0) * 0.5), 4.0, 3.3),
            (((x0 * 0.55 + x1 * 0.45), y0 + (y1 - y0) * 0.5), (x1, y1 - 2), 3.3, 4.2), ((x1, y1 - 2), (x1, y1 + 0.5), 4.2, 4.9)]
    pm, pc = miembro(C, segs, HIERRO, f=f, spec=0.35)
    C.pieza(pm, pc, perfil=HIERRO[9])
    C.trazo([(x0 - 2.2, y0 + 3), ((x0 * 0.55 + x1 * 0.45) - 1.8, y0 + (y1 - y0) * 0.5), (x1 - 2.8, y1 - 2)], HIERRO[int(2 + (1 - f) * 4)], solo=pm)  # brillo del cilindro
    orden = sorted(range(len(garras)), key=lambda k: abs(k - 1), reverse=True)      # los de los lados primero
    for k in orden:
        ang, L, abre = garras[k]; sx = k - 1
        a_ = (x1 + sx * 2.9, y1 + 1.6 - abs(sx) * 0.6)
        b_ = (a_[0] + math.cos(ang) * L, a_[1] + math.sin(ang) * L)
        dedo = C.capsula(a_, b_, 2.3, 1.7)
        C.pieza(dedo, C.color(C.I_cil(a_, b_, 2.3, spec=0.5) * f, HIERRO, dither=0), perfil=HIERRO[8])
        C.trazo([(a_[0] - 0.8, a_[1] - 0.6), ((a_[0] + b_[0]) / 2 - 0.8, (a_[1] + b_[1]) / 2 - 0.8)], HIERRO[int(1 + (1 - f) * 5)], solo=dedo)   # nudillo con luz
        ga = ang + abre                                                                              # garra: se curva hacia el suelo
        c_ = (b_[0] + math.cos(ga) * 3.0, b_[1] + math.sin(ga) * 3.0 + 0.8)
        una = C.capsula(b_, c_, 1.4, 0.3)
        C.pieza(una, C.color(C.I_cil(b_, c_, 1.4, spec=0.9) * f * 0.75, HIERRO, dither=0), perfil=HIERRO[9])


def cazo():
    C = Comp(128, 116); rnd = random.Random(7)
    # patas: la del medio, más atrás (más arriba, más oscura y medio tapada); luego las de delante
    pata_cazo(C, 64, 80, 64.5, 98, 0.7, [(2.15, 3.8, 0.5), (1.6, 3.4, 0.2), (1.0, 3.8, -0.4)], rnd)
    pata_cazo(C, 38, 80, 34, 100, 1.0, [(2.45, 5.0, 0.6), (1.75, 4.6, 0.15), (0.95, 5.4, -0.25)], rnd)
    pata_cazo(C, 90, 80, 94.5, 99, 0.9, [(2.2, 4.6, 0.4), (1.45, 5.2, -0.1), (0.6, 5.0, -0.75)], rnd)
    # el cuerpo: panza de fondo redondeado; la luz baja suave hacia el hollín de abajo
    cuerpo = C.poly(curva([(14, 46), (12.5, 56), (14.5, 67), (20, 77), (31, 85.5), (47, 90.5), (64, 92), (81, 90.5),
                           (97, 85.5), (108, 77), (113.5, 67), (115.5, 56), (114, 46)], 8))
    nx = np.clip((C.xx - 62) / 54, -1, 1)
    ny = np.clip((C.yy - 68) / 24, 0, 1) ** 1.4 * 0.9 - 0.12
    I = C._I(nx, ny, np.sqrt(np.clip(1 - nx * nx, 0.05, 1)), spec=0.55, brillo=16)
    I = I * 0.7 + C.I_borde(cuerpo) * 0.16
    hol = ndimage.gaussian_filter(np.random.RandomState(70).rand(C.h, C.w), 2.5); hol = (hol - hol.mean()) / (hol.std() + 1e-9)
    s_ = np.clip((C.yy - 66) / 24 + hol * 0.12, 0, 1)
    I = np.clip(I * (1 - 0.42 * s_), 0, 1)
    C.pieza(cuerpo, C.color(I, HIERRO, dither=0.18), perfil=HIERRO[9])
    # costura remachada bajo el reborde
    C.trazo([(15, 53), (113, 53)], HIERRO[7], solo=cuerpo); C.trazo([(15, 54), (113, 54)], HIERRO[2], solo=cuerpo)
    for cx_, cy_, rx_, ry_, sem in [(32, 68, 5.5, 3.6, 1), (88, 66, 4.4, 3.2, 2), (70, 82, 5, 2.8, 3), (100, 76, 2.6, 2.4, 4)]:
        oxido(C, cuerpo, cx_, cy_, rx_, ry_, I, rnd, sem)
    abo = C.elipse(54, 72, 4.4, 3.2) & cuerpo                                                       # abolladura
    C.oscurece(abo & (C.xx + C.yy < 126.5), 0.8); C.tinte(abo & (C.xx + C.yy > 128), HIERRO[1], 0.45)
    for x in (22, 43, 64, 85):                                                                       # remaches: bolitas con brillo
        r = 2.6
        C.pieza(C.elipse(x, 57, r, r), C.color(np.clip(C.I_esfera(x - 0.8, 56.2, r * 1.3, r * 1.3, spec=0.9, brillo=8) * 1.1, 0, 1), HIERRO, dither=0))
        C.px([(x - 1, 56)], "#f4f6fc"); C.px([(x + 1, 58), (x, 58.6)], HIERRO[7])
    # asa: mango de madera con veta, metido en un casquillo de hierro remachado a la panza
    a_, b_ = (108, 64), (125.5, 54.5)
    mango = C.capsula(a_, b_, 3.3, 2.9)
    C.pieza(mango, C.color(C.I_cil(a_, b_, 3.3, spec=0.3), MADERA, dither=0.1), perfil=MADERA[6])
    for off, c in ((-1.3, MADERA[1]), (0.6, MADERA[4]), (1.8, MADERA[5])):                      # veta a lo largo del mango
        L_ = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); ux, uy = (b_[0] - a_[0]) / L_, (b_[1] - a_[1]) / L_; px_, py_ = -uy, ux
        C.trazo([(a_[0] + px_ * off + ux * 4, a_[1] + py_ * off + uy * 4), (b_[0] + px_ * off - ux * 2, b_[1] + py_ * off - uy * 2)], c, solo=mango)
    C.pieza(C.elipse(118.4, 59.2, 1.3, 1), plano_color(C, MADERA[5])); C.px([(118.8, 59.6)], MADERA[6]); C.px([(118, 58.6)], MADERA[3])   # nudo
    hueco = C.elipse(122.8, 56.2, 1.1, 1.1) & mango                                                     # agujero para colgarlo
    C.pieza(hueco, plano_color(C, "#1a1008")); C.px([(123.4, 56.9)], MADERA[2])
    placa = C.poly(curva([(98, 58.6), (103, 57.6), (107.4, 59), (107.8, 66.6), (103, 69), (98, 68), (96.8, 63.4)], 6))
    C.pieza(placa, C.color(np.clip(C.I_esfera(99.5, 60.5, 9, 8, spec=0.6) * 1.05, 0, 1), HIERRO, dither=0.1), perfil=HIERRO[9])
    for x, y in ((99.4, 60.6), (99.8, 66.4)):                                                         # remaches de la placa
        C.pieza(C.elipse(x, y, 1.3, 1.3), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.5, 1.5, spec=0.9), HIERRO, dither=0))
        C.px([(x - 0.4, y - 0.4)], "#f4f6fc")
    ca_, cb_ = (104, 64.6), (111.8, 60.4)                                                           # casquillo: se estrecha hacia el mango
    casq = C.capsula(ca_, cb_, 3.9, 3.6)
    C.pieza(casq, C.color(C.I_cil(ca_, cb_, 3.9, spec=0.8, brillo=10), HIERRO, dither=0.1), perfil=HIERRO[9])
    C.trazo([(103.6, 61.6), (109.6, 58.2)], HIERRO[0], solo=casq); C.px([(105.5, 60.6)], "#f4f6fc")                                    # brillo del metal
    C.trazo([(113.4, 63), (112.6, 61.4)], MADERA[6], solo=mango)                                    # sombra del casquillo en la madera
    C.trazo([(110.6, 57.2), (113, 61.8)], HIERRO[6], solo=casq)                                     # boca del casquillo
    # reborde con labio y boca honda; los ojos de brasa alumbran dentro
    borde = C.elipse(64, 46, 52, 7)
    C.pieza(borde, C.color(C.I_esfera(60, 42, 54, 10, spec=0.6), HIERRO), perfil=HIERRO[9])
    boca = C.elipse(64, 45.6, 46, 4.8)
    d = ((C.xx - 64) / 46) ** 2 + ((C.yy - 45.6) / 4.8) ** 2
    hondo = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#1c1a26", "#121019", "#0a090f", "#050408"]): hondo[d < 1 - k * 0.25] = rgb(c)
    C.pieza(boca, hondo)
    for x0 in (48, 78):
        C.tinte(C.elipse(x0, 47.5, 9, 2.6) & boca, "#a8401a", 0.35)                                 # luz de brasa abajo dentro
        C.pieza(C.elipse(x0, 45.4, 6, 3.6) & boca, plano_color(C, "#030206"))                         # cuenca en sombra
        ojo(C, x0, 45.4, 4.4, 3, ["#fffbe0", "#ffe27a", "#ffb43c", "#e0601a", "#9a2a10"], pupila="#2a0804", rasgado=True)
    C.tinte(C.elipse(64, 50.5, 40, 1.6) & borde & ~boca, "#e07030", 0.25)                             # el brillo toca el labio de abajo
    # tapa ladeada: disco con canto grueso; el canto de abajo hace de párpado y recibe la luz de los ojos
    disco = C.elipse(62, 34, 48, 7, rot=-0.05)
    canto = C.elipse(62, 36.6, 48, 7, rot=-0.05) & ~disco
    col = C.color(C.I_esfera(56, 28, 52, 14, spec=0.35), HIERRO)
    ycan = C.yy - 36.6 + (C.xx - 62) * 0.05
    colc = C.color(np.clip(0.5 - np.clip(ycan / 7, 0, 1) * 0.3 - (C.xx - 62) / 140, 0, 1), HIERRO, dither=0.2)
    col[canto] = colc[canto]
    C.pieza(disco | canto, col, perfil=HIERRO[9])
    # resplandor de los ojos en el canto: cálido en el centro y se apaga hacia los lados, con tramado
    gl_ = np.zeros_like(C.xx)
    for x0 in (48, 78): gl_ = np.maximum(gl_, np.exp(-((C.xx - x0) / 10) ** 2) * np.clip((C.yy - 37) / 5, 0, 1))
    fq = np.floor(gl_ * 4 + BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]) / 4 * canto
    for lim, c, f in ((0.25, "#c85a24", 0.35), (0.5, "#ff8a30", 0.42), (0.75, "#ffc060", 0.5)):
        C.tinte(canto & (fq >= lim), c, f)
    # brillos que siguen la curva de la tapa: un reflejo largo y suave y un especular corto y nítido arriba a la izquierda
    def arco(cx, cy, rx, ry, t0, t1, n=30):
        return [(cx + rx * math.cos(t), cy + ry * math.sin(t) - (cx + rx * math.cos(t) - 62) * 0.05) for t in np.linspace(t0, t1, n)]
    C.trazo(arco(62, 34, 43, 5.2, math.radians(196), math.radians(252)), HIERRO[3], solo=disco)
    C.trazo(arco(62, 34, 41.5, 4.6, math.radians(205), math.radians(238)), HIERRO[1], solo=disco)
    C.trazo(arco(62, 34, 45.5, 6.4, math.radians(290), math.radians(318)), HIERRO[4], solo=disco)          # luz rebotada del otro lado
    C.trazo(arco(62, 34, 41.5, 4.6, math.radians(214), math.radians(224)), "#f4f6fc", solo=disco)
    C.trazo(arco(62, 36.6, 47.4, 6.6, math.radians(150), math.radians(172)), HIERRO[2], solo=canto)        # arista del canto, solo donde le da la luz
    cup = C.elipse(62, 30, 22, 6)
    C.pieza(cup, C.color(C.I_esfera(58, 26, 24, 9, spec=0.35), HIERRO), perfil=HIERRO[9])
    C.trazo(arco(62, 30, 18, 4.2, math.radians(200), math.radians(250)), HIERRO[1], solo=cup)
    C.px([(52, 27), (53, 27)], "#f4f6fc")
    pomo = C.capsula((62, 24), (62, 14), 3.2)
    C.pieza(pomo, C.color(C.I_cil((62, 24), (62, 14), 3.2, spec=0.4), MADERA), perfil=MADERA[6])
    C.trazo([(61, 15), (61, 22)], MADERA[4], solo=pomo)
    C.pieza(C.elipse(62, 12, 5.4, 4), C.color(C.I_esfera(61, 11, 5.4, 4, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 20, 4.4, 1.6), C.color(C.I_esfera(61, 19.5, 4.4, 1.6, spec=0.4), MADERA, dither=0), perfil=MADERA[6])
    # vapor que se escapa por la rendija entre la tapa y el cazo: cada lado distinto, se abre y se deshace al subir
    vaho(C, [(19, 44), (15, 40), (13, 34), (16, 28), (11, 21), (9, 13), (13, 6)], 1.8, 4.8, 1.0, 11)
    vaho(C, [(107, 43.5), (111, 39), (110, 33), (114.5, 27), (113, 19), (118, 12)], 1.6, 4.0, 1.0, 12)
    vaho(C, [(100, 43.5), (102, 39.5), (99.5, 35)], 1.1, 2.0, 0.6, 13)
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
MORT = tonos(["#7c6c6a", "#5e5052", "#44383e", "#2e242c", "#1e161c"], 8)
HOYO = ["#1a0e12", "#2a1214", "#4a1a14", "#7a2a14", "#b8461a"]


def concavo(C, m, cx, cy, rx, ry, ramp, f=1.0):
    """Desconchón: hueco cóncavo; con luz de arriba a la izquierda, su pared de arriba queda en sombra y la de abajo, clara."""
    if not m.any(): return
    nx = -(C.xx - cx) / rx; ny = -(C.yy - cy) / ry
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1)) + 0.35
    I = C._I(nx * 0.9, ny * 0.9, nz) * f
    C.rgb[m] = C.color(np.clip(I, 0, 1), ramp, dither=0.25)[m]


def poros(C, m, n, oscuro, claro, rnd):
    """Poros de piedra o barro cocido: un punto hundido con su borde de abajo a la derecha iluminado."""
    ys, xs = np.nonzero(m)
    if not len(xs): return
    for _ in range(n):
        i = rnd.randrange(len(xs)); x, y = xs[i], ys[i]
        if m[min(y + 1, C.h - 1), min(x + 1, C.w - 1)]:
            C.px([(x, y)], oscuro); C.px([(x + 1, y + 1)], claro)


def chorretones(C, m, semilla, y0, y1, f=0.7):
    """Hollín que escurre hacia abajo en churretes verticales, más denso arriba."""
    rs = np.random.RandomState(semilla)
    n = ndimage.gaussian_filter(rs.rand(C.h, C.w), (5, 0.7)); n = (n - n.min()) / (n.max() - n.min() + 1e-9)
    umbral = 0.45 + 0.5 * np.clip((C.yy - y0) / (y1 - y0), 0, 1)
    C.oscurece(m & (n > umbral), f)
    C.oscurece(m & (n > umbral + 0.12), 0.8)


def ladrillo_m(C, x0, y0, x1, y1, rnd, r=1.4):
    """Ladrillo de esquinas romas y cantos algo torcidos (cada uno distinto)."""
    j = lambda a=0.35: rnd.uniform(-a, a)
    xm = (x0 + x1) / 2
    pts = [(x0 + r + j(), y0 + j(0.25)), (xm + j(), y0 + j(0.3)), (x1 - r + j(), y0 + j(0.25)), (x1 + j(0.2), y0 + r + j()),
           (x1 + j(0.2), y1 - r + j()), (x1 - r + j(), y1 + j(0.25)), (xm + j(), y1 + j(0.3)), (x0 + r + j(), y1 + j(0.25)),
           (x0 + j(0.2), y1 - r + j()), (x0 + j(0.2), y0 + r + j())]
    return C.poly(curva(pts, 4))


def relieve(C, m, R):
    """Pendiente de un canto redondeado de radio R: (gx, gy) para sumar a una normal."""
    dt = ndimage.distance_transform_edt(m); t = np.clip(dt / R, 0, 1)
    hgt = ndimage.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * R, 0.7)
    gy, gx = np.gradient(hgt)
    return gx, gy


def chimenea(C, rnd):
    """Cuerpo de la chimenea: mortero hundido y ladrillos con volumen, poros, desconchones y hollín."""
    rs = np.random.RandomState(5)
    # el mortero va por detrás, un poco más estrecho que los ladrillos: los cantos de la chimenea los dibujan ellos
    mort = C.poly([(21.5, 81), (106.5, 81), (106.9, 92), (106.5, 104), (106.8, 116), (106.4, 128), (21.4, 128), (21.1, 116), (21.8, 104), (21.3, 92)])
    roturas = C.elipse(108.6, 100.5, 4.6, 5) | C.elipse(19.4, 114, 3.8, 4.4) | C.elipse(108.4, 123, 2.6, 2.6)   # cantos rotos
    mort &= ~roturas
    tex = ndimage.gaussian_filter(rs.rand(128, 128), 0.8)
    Im = 0.42 + (tex - 0.5) * 0.5 - 0.12 * (C.xx - 20) / 88
    C.pieza(mort, C.color(np.clip(Im, 0, 1), MORT, dither=0.4), perfil=MORT[7])
    ruido = ndimage.gaussian_filter(rs.rand(128, 128), 0.9) - 0.5
    ladrillos = np.zeros((128, 128), bool)
    for fila, y in enumerate(range(81, 128, 8)):
        off = 0 if fila % 2 == 0 else 9
        for x in range(20 - off, 108, 18):
            x0, x1 = max(20 + rnd.uniform(-1.1, 0.6), x + 1), min(108 + rnd.uniform(-0.6, 1.1), x + 16.4)
            if x1 - x0 < 3: continue
            yb0, yb1 = y + 1 + rnd.uniform(-0.2, 0.3), y + 7 + rnd.uniform(-0.3, 0.2)
            b = ladrillo_m(C, x0, yb0, x1, yb1, rnd) & ~roturas
            # esquina rota: falta un trozo y asoma el mortero (en los cantos, muerde la silueta)
            if rnd.random() < 0.3:
                ex, ey = rnd.choice([x0, x1]), rnd.choice([yb0, yb1])
                b &= ~C.elipse(ex, ey, rnd.uniform(2, 3.2), rnd.uniform(1.6, 2.4))
            gx, gy = relieve(C, b, 2.2)
            tx, ty = rnd.uniform(-0.12, 0.12), rnd.uniform(-0.1, 0.1)                    # no todos asientan igual
            I = C._I(-gx * 1.7 + tx + ruido * 0.12, -gy * 1.7 + ty + ruido * 0.12, np.ones_like(gx), spec=0.1)
            I = I * rnd.uniform(0.86, 1.06) * (1.06 - 0.22 * (C.xx - 20) / 88)              # la luz cae de la izquierda
            C.pieza(b, C.color(np.clip(I, 0, 1), LADR, dither=0.3))
            ladrillos |= b
            # desconchón cóncavo en la cara
            if rnd.random() < 0.35:
                cx, cy = rnd.uniform(x0 + 3, x1 - 3), rnd.choice([yb0 + 1.6, yb1 - 1.6])
                rx, ry = rnd.uniform(1.8, 3), rnd.uniform(1.2, 1.8)
                concavo(C, b & C.elipse(cx, cy, rx, ry), cx, cy, rx, ry, LADR, f=0.8)
            # grieta fina
            if rnd.random() < 0.2:
                cx = rnd.uniform(x0 + 3, x1 - 3)
                C.trazo([(cx, yb0 + 1), (cx + rnd.uniform(-1, 1), yb0 + 3), (cx + rnd.uniform(-1.5, 1.5), yb1 - 1)], LADR[7], solo=b)
    poros(C, ladrillos, 30, LADR[6], LADR[2], rnd)
    for _ in range(18):                                                                     # granos claros de arcilla
        x, y = rnd.uniform(20, 108), rnd.uniform(81, 128)
        if ladrillos[int(y), int(x)] and C.rgb[int(y), int(x)].sum() > 250: C.px([(x, y)], LADR[1])
    muro = mort | ladrillos
    # hollín que escurre (la sombra de la losa se pinta con ella, siguiendo su canto)
    chorretones(C, muro, 11, 78, 108, 0.8)
    return muro


def losa_remate(C, rnd):
    """Losa de piedra del remate: canto romo e irregular en todo su largo, cara de arriba con el hueco del tiro y cara frontal.
    Devuelve (atrás, delante): la parte de atrás se pinta antes que el diablillo y la de delante, después."""
    r = random.Random(17)
    arriba = [(x + r.uniform(-1.5, 1.5), 62.4 + r.uniform(-0.8, 0.7)) for x in range(18, 112, 7)]
    abajo = [(x + r.uniform(-1.5, 1.5), 80.9 + r.uniform(-1.0, 0.9)) for x in range(108, 18, -6)]
    sil = C.poly(curva([(13, 63.6)] + arriba + [(113.4, 62.6), (116.2, 64.6), (117.6, 68), (116.8, 72.5), (117.4, 76.4), (115.6, 80.4)]
                       + abajo + [(12.6, 80.4), (10.6, 76.6), (11.4, 72), (10.4, 67.4)], 5))
    mordiscos = [(116.8, 79.2, 2.6, 2.2), (11.4, 63.6, 2.6, 2.4), (10.4, 72, 1.4, 2.2)]
    mordiscos += [(x, 81.6 + r.uniform(-0.3, 0.4), r.uniform(1.4, 3.2), r.uniform(1.0, 1.9)) for x in (26, 41, 55, 79, 93, 104)]   # bocados del canto de abajo
    mordiscos += [(64.5, 82.2, 5.2, 2.5), (48.5, 81.9, 2.4, 1.5), (71.5, 81.6, 1.8, 1.2)]                                           # y uno grande en el centro
    mordiscos += [(x, 61.9 + r.uniform(-0.2, 0.3), r.uniform(1.6, 3.4), r.uniform(0.9, 1.5)) for x in (24, 38, 46, 58, 70, 82, 92, 104)]   # y del de atrás
    for e in mordiscos: sil &= ~C.elipse(*e)
    # la arista entre la cara de arriba y la frontal: ondulada, con tramos más altos y más bajos
    ye = 71.6 + 0.55 * np.sin(C.xx * 0.19 + 0.5) + 0.35 * np.sin(C.xx * 0.53) + 0.22 * np.sin(C.xx * 1.3 + 2)
    ye = ye + 1.6 * np.clip((C.xx - 113) / 4, 0, 1) ** 2 + 1.6 * np.clip((15 - C.xx) / 4, 0, 1) ** 2   # que se redondea en las esquinas
    s = np.clip((C.yy - ye + 1.5) / 3, 0, 1); s = s * s * (3 - 2 * s)
    gx, gy = relieve(C, sil, 2.6)
    rs = np.random.RandomState(7)
    ruido = ndimage.gaussian_filter(rs.rand(128, 128), 1.6) - 0.5
    nx = -gx * 1.0 + ruido * 0.5
    ny = (1 - s) * -0.8 + s * 0.2 - gy * 1.0 + ruido * 0.5
    nz = (1 - s) * 0.6 + s * 1.0
    I = C._I(nx, ny, nz, spec=0.12)
    I = I + 0.16 * np.exp(-((C.yy - ye) / 0.9) ** 2)                                       # arista clara
    I = I * (1.04 - 0.14 * (C.xx - 12) / 105) * (1 - 0.18 * np.clip((C.yy - ye - 2) / 7, 0, 1))   # la cara frontal se apaga hacia abajo
    col = C.color(np.clip(I, 0, 1), LOSA, dither=0.35)
    # el hueco del tiro en la cara de arriba: hollín negro y, al fondo, el resplandor de las brasas
    # su labio de delante no es recto: se ondula y tiene mellas donde la piedra se ha partido
    rl = np.random.RandomState(23)
    ondas = np.interp(C.xx, np.linspace(30, 98, 15), rl.uniform(-1, 1, 15))
    ry_ = 3 + np.where(C.yy > 65.4, 0.9 * ondas, 0.3 * ondas)
    hoyo = ((((C.xx - 64) / 31) ** 2 + ((C.yy - 65.4) / ry_) ** 2) <= 1) & sil
    for (mx, my, mrx, mry) in [(47, 68.2, 2.6, 1.6), (61, 68.6, 3.2, 1.5), (79, 68.1, 2.2, 1.3), (88, 67.4, 1.8, 1.1)]:
        hoyo |= C.elipse(mx, my, mrx, mry) & sil & (C.yy < 69)
    th = np.clip((C.yy - 63) / 7, 0, 1)
    idx = np.clip((th * (len(HOYO) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.7).astype(int), 0, len(HOYO) - 1)
    col[hoyo] = np.array([rgb(c) for c in HOYO])[idx][hoyo]
    C._hoyo = hoyo
    atras = sil & ((C.yy < 65.4) | hoyo)
    delante = sil & ~atras
    ia = len(C.piezas)
    C.pieza(atras, col, perfil=LOSA[8])
    return (sil, ia), delante, col, ye


def losa_delante(C, sil_ia, delante, col, ye, rnd):
    sil, ia = sil_ia
    idl = len(C.piezas)
    C.pieza(delante, col)
    # labio del tiro: la piedra que hace de borde delante del hueco, con su canto iluminado
    hoyo_ = C._hoyo
    labio = delante & ndimage.binary_dilation(hoyo_, iterations=1)
    C.rgb[labio] = (np.array(rgb(LOSA[1])) * 0.6 + C.rgb[labio] * 0.4).astype(np.uint8)
    pegado = ~sil & (C.dueno >= 0) & ndimage.binary_dilation(delante, iterations=1) & (C.yy < 70)
    C.oscurece(pegado, 0.55)                                                               # el diablillo se hunde tras el labio
    # la losa vuela sobre el muro como un bordillo: su sombra sigue el canto mellado
    muro = (C.dueno >= 0) & (C.dueno < ia) & (C.yy > 76)
    sh = lambda k, dy, dx: ndimage.shift(k.astype(float), (dy, dx), order=0) > 0
    C.oscurece(muro & sh(sil, 3, 1) & ~sil, 0.52)
    C.oscurece(muro & sh(sil, 5.5, 2) & ~sh(sil, 3, 1), 0.74)
    C.oscurece(muro & sh(sil, 7.5, 3) & ~sh(sil, 5.5, 2), 0.9)
    sil = sil & ((C.dueno == ia) | (C.dueno == idl))                                       # solo la piedra que se ve
    # el canto de abajo, redondeado: una franja de sombra justo encima del borde
    bajo = sil & ~sh(sil, -1.5, 0) & (C.yy > 76)
    C.oscurece(bajo, 0.78)
    # desconchones: en la cara, a lo largo de la arista y en las esquinas
    for cx, cy, rx, ry in [(99, 77, 3.6, 2), (24, 75.4, 2.6, 1.6), (40, 72, 3.2, 1.6), (84.5, 71.8, 2.6, 1.4), (108, 66, 2.6, 1.4), (19, 67, 2.2, 1.2),
                           (31, 71.4, 2.2, 1.3), (52, 71.8, 2.8, 1.4), (70, 78.6, 3, 1.6), (96, 71.6, 2.4, 1.2), (47, 79, 2.2, 1.3), (113, 74, 1.8, 1.6)]:
        concavo(C, sil & C.elipse(cx, cy, rx, ry), cx, cy, rx, ry, LOSA, f=0.85)
    # grietas: oscuras con el labio de abajo iluminado
    for pts in [[(57, 81), (58, 78.4), (57.4, 76.2), (59, 74)], [(110, 81), (108.6, 78), (109.4, 75.6)], [(70, 63), (72, 64.4)],
                [(33, 81), (34, 78.6), (33, 77)], [(86, 81), (85.4, 79), (87, 77.6)]]:
        C.trazo([(x + 1, y + 0.6) for x, y in pts], LOSA[2], solo=sil)
        C.trazo(pts, LOSA[8], solo=sil)
    poros(C, sil & ~C.elipse(64, 65.4, 32, 4), 18, LOSA[6], LOSA[1], rnd)
    # hollín: mancha alrededor del tiro y churretes que bajan por la cara frontal
    rs = np.random.RandomState(3)
    mancha = ndimage.gaussian_filter(rs.rand(128, 128), 1.5)
    dc = np.sqrt(((C.xx - 64) / 40) ** 2 + ((C.yy - 66) / 6) ** 2)
    C.oscurece(sil & (C.yy < ye) & (mancha > 0.42 + dc * 0.12), 0.72)
    chorretones(C, sil & (C.yy >= ye + 1) & (np.abs(C.xx - 64) < 30), 4, 68, 84, 0.84)
    # el fuego y las brasas calientan la piedra de alrededor
    calor = np.clip(1 - np.sqrt(((C.xx - 64) / 36) ** 2 + ((C.yy - 64) / 9) ** 2), 0, 1)
    for f, c in [(0.0, "#e0601a"), (0.45, "#ffad38")]:
        m = sil & (calor > f + 0.05)
        C.rgb[m] = (C.rgb[m] * (1 - calor[m, None] * 0.3) + np.array(rgb(c)) * calor[m, None] * 0.3).astype(np.uint8)


FUEGO = ["#5e0e10", "#9a1e18", "#cc3618", "#ec5e1c", "#fa8c26", "#ffb838", "#ffdc62", "#fff2a8", "#fffce6"]


def fuego(C, lenguas, recorte=None, base=None, alto=None):
    """Un fuego de varias lenguas curvas fundidas en una sola masa: cada lengua tiene un eje que serpentea,
    una anchura que late y una punta que se curva. El calor sigue la forma (más hondo, más caliente) y baja
    con la altura: núcleo claro abajo y por dentro, rojo en los bordes y en las puntas."""
    m = np.zeros((C.h, C.w), bool)
    for (x, y, w, h, lean, fase) in lenguas:
        eje = lambda t: x + lean * t ** 1.7 + 0.6 * w * math.sin(t * math.pi * 1.7 + fase) * t
        anch = lambda t: w * (1 - t) ** 0.62 * (1 + 0.24 * math.sin(t * math.pi * 2.2 + fase * 1.7))
        izq, der = [], []
        for t in (0.0, 0.15, 0.3, 0.45, 0.6, 0.74, 0.87):
            ex, e2 = eje(t), eje(t + 0.03); dy = -h * 0.03
            n = math.hypot(e2 - ex, dy); nx, ny = -dy / n, (e2 - ex) / n                  # normal hacia la derecha del eje
            a = anch(t)
            der.append((ex + nx * a * (1 + 0.16 * math.sin(t * 11 + fase)), y - h * t + ny * a))
            izq.append((ex - nx * a * (1 + 0.16 * math.sin(t * 9 + fase + 2)), y - h * t - ny * a))
        ctrl = [(x, y + w * 0.7)] + izq + [(eje(1.0), y - h)] + der[::-1]
        m |= C.poly(curva(ctrl, 8))
    if recorte is not None: m &= recorte
    ys = np.nonzero(m)[0]
    y1 = base if base is not None else ys.max(); H = alto or max(1, y1 - ys.min())
    dt = ndimage.gaussian_filter(ndimage.distance_transform_edt(m), 0.6)
    tg = np.clip((y1 - C.yy) / H, 0, 1)
    calor = 0.55 * np.clip(dt / 4.6, 0, 1) + 0.6 * (1 - tg) ** 1.4 - 0.16
    v = np.clip(calor, 0, 1) * (len(FUEGO) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.7
    col = np.array([rgb(c) for c in FUEGO])[np.clip(v.astype(int), 0, len(FUEGO) - 1)].astype(np.uint8)
    C.pieza(m, col)
    return m


S_LENGUA = [(-0.8, 0.0), (-1.1, -0.2), (-1.08, -0.42), (-0.84, -0.6), (-0.4, -0.78), (0.2, -0.92), (0.95, -1.0),
            (0.72, -0.87), (0.42, -0.76), (0.42, -0.62), (0.78, -0.45), (1.04, -0.24), (0.8, 0.0)]   # lengua en S, punta que se dobla


def fuego_s(C, lenguas, nace, sueltas=()):
    """Pelo de fuego: lenguas en S (panza abajo, cuello que se tuerce y punta que se dobla hacia un lado), de alturas
    distintas, que nacen de una línea irregular (nace: altura del nacimiento en cada columna). El calor sigue la forma:
    blanco-amarillo abajo y por dentro, rojo en los bordes y las puntas; el tramado solo toca el paso entre bandas.
    lenguas: (x, ancho, alto, sentido ±1, inclinación); sueltas: (x, y, ancho, alto, sentido, inclinación)."""
    m = np.zeros((C.h, C.w), bool)
    def una(x0, y0, w, h, sg, inc):
        pts = [(x0 + sg * u * w + inc * (-v) * h, y0 + v * h) for u, v in S_LENGUA]
        return C.poly(curva(pts + [(x0 + w * 0.6, y0 + 4), (x0 - w * 0.6, y0 + 4)], 8))
    for (x0, w, h, sg, inc) in lenguas:
        y0 = float(np.interp(x0, np.arange(C.w) + 0.5, nace)) + 1
        m |= una(x0, y0, w, h, sg, inc)
    tope = np.asarray(nace)[None, :]
    m &= C.yy < tope
    ms = np.zeros((C.h, C.w), bool)
    for (x0, y0, w, h, sg, inc) in sueltas:                                       # lenguas que se desprenden por arriba
        pts = [(x0 + sg * u * w + inc * (-v) * h, y0 + v * h) for u, v in S_LENGUA[3:-2]]
        ms |= C.poly(curva(pts, 8))
    m |= ms
    y1 = float(np.max(nace)); y0_ = float(np.nonzero(m)[0].min())
    dt = ndimage.gaussian_filter(ndimage.distance_transform_edt(m), 0.7)
    tg = np.clip((y1 - C.yy) / max(1, y1 - y0_), 0, 1)
    calor = 0.9 * np.clip(dt / 3.4, 0, 1) ** 0.9 + 0.26 * (1 - tg) ** 2 - 0.14
    calor = calor - 0.35 * np.clip(1 - (tope - C.yy) / 1.6, 0, 1) + 0.3 * ms               # junto al pelo, más rojo: el borde no queda amarillo
    v = np.clip(calor, 0, 1) * (len(FUEGO) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.1
    col = np.array([rgb(c) for c in FUEGO])[np.clip(v.astype(int), 0, len(FUEGO) - 1)].astype(np.uint8)
    C.pieza(m, col)
    return m, calor


def cuerno(C, d, ramp):
    """Cuerno que nace del cráneo: grueso en la base, se afina en curva hacia arriba; anillos con su cresta clara y brillo."""
    p = [(64 + d * 10.5, 27.5), (64 + d * 17, 23.5), (64 + d * 20.5, 17), (64 + d * 18.5, 10.5)]
    bz = lambda t: tuple((1 - t) ** 3 * p[0][j] + 3 * (1 - t) ** 2 * t * p[1][j] + 3 * (1 - t) * t * t * p[2][j] + t ** 3 * p[3][j] for j in (0, 1))
    N = 14; pts = [bz(k / N) for k in range(N + 1)]; rad = [3.8 * (1 - k / N) ** 0.8 + 0.45 for k in range(N + 1)]
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for k in range(N):
        mm = C.capsula(pts[k], pts[k + 1], rad[k], rad[k + 1]); Ii = C.I_cil(pts[k], pts[k + 1], rad[k], spec=0.45, brillo=14)
        I[mm & ~m] = Ii[mm & ~m]; I[mm & m] = np.maximum(I[mm & m], Ii[mm & m]); m |= mm
    col = C.color(I, ramp, dither=0.2)
    C.pieza(m, col, perfil=ramp[-1])
    for k in (3, 6, 9):                                                            # anillos: surco oscuro y cresta clara encima
        (ax, ay), (bx, by) = pts[k], pts[k + 1]; L = math.hypot(bx - ax, by - ay); nx, ny = -(by - ay) / L, (bx - ax) / L
        r_ = rad[k] + 0.6
        C.trazo([(ax - nx * r_, ay - ny * r_ + 0.6), (ax + nx * r_, ay + ny * r_ + 0.6)], ramp[-3], solo=m)
        C.trazo([(ax - nx * r_, ay - ny * r_ - 0.4), (ax + nx * r_ * 0.3, ay + ny * r_ * 0.3 - 0.4)], ramp[1], solo=m)
    C.tinte(m & (d * (C.xx - 64) < d * (np.array([q[0] for q in pts]).mean())) & (C.yy < 24), "#ff9a3a", 0.25)   # el fuego enciende la cara de dentro
    return m


def oreja(C, d):
    """Oreja de murciélago-diablo: contorno curvo con una mella en el borde de abajo, pabellón hundido con su pliegue,
    reborde con grosor y la cara de arriba encendida por el fuego, que se apaga hacia la punta."""
    X = lambda v: 64 + d * v
    o = C.poly(curva([(X(12.5), 27), (X(17), 21.8), (X(22), 18.2), (X(27.5), 16), (X(32.5), 15.4), (X(36.4), 16.2), (X(38.6), 17.8),
                      (X(35.8), 19.8), (X(33), 22.6), (X(31.2), 24.6), (X(29.6), 24.4), (X(28.6), 26.6), (X(25.4), 30.8), (X(21), 34.6), (X(16), 37.6), (X(12.5), 38.4)], 8))
    # volumen: una hoja gruesa que se curva (más clara arriba, donde mira a la luz y al fuego)
    lo = np.clip((np.abs(C.xx - 64) - 12) / 25, 0, 1)                                         # 0 en la base, 1 en la punta
    I = np.clip(C.I_borde(o, R=2.2, spec=0.2) * 0.55 + C.I_esfera(X(22), 24, 16, 11, spec=0.1) * 0.5 - lo * 0.12, 0, 1)
    C.pieza(o, C.color(I, CARB, dither=0.25), perfil=CARB[8])
    # el pabellón: hueco que deja un reborde gordo arriba y uno fino abajo
    hueco = C.poly(curva([(X(14.6), 29), (X(19), 24), (X(24), 20.8), (X(29.6), 18.8), (X(34.4), 18.4), (X(30.6), 22.2), (X(27.4), 25.4), (X(23.6), 29.4), (X(19), 32.8), (X(15.6), 34.2)], 8)) & o
    hueco &= ndimage.binary_erosion(o, iterations=1)
    cx, cy = X(23), 26.4
    concavo(C, hueco, cx, cy, 11, 5, tonos(["#6a4446", "#4a2e34", "#321e26", "#22121a", "#14080c"], 9), f=0.85)
    # pliegue: un cartílago que corre por dentro, con su cresta clara y la sombra que proyecta debajo
    pl = [(X(17), 30.6), (X(21.4), 27.2), (X(26), 24.4), (X(30.6), 21.6)]
    for k, (a, b) in enumerate(zip(pl, pl[1:])):
        r0 = 1.0 - k * 0.2
        C.pieza(C.capsula(a, b, r0, r0 - 0.2) & hueco, C.color(C.I_cil(a, b, r0 + 0.3, spec=0.3) * 0.75, CARB, dither=0))
    C.oscurece(hueco & ndimage.shift(C.capsula(pl[0], pl[2], 1.0).astype(float), (1.6, 0.4 * d), order=0).astype(bool) & ~C.capsula(pl[0], pl[2], 1.0), 0.7)
    C.tinte(hueco & (C.yy > 28) & (lo < 0.5), "#a8301a", 0.3)                                # brasa que asoma dentro, abajo
    # el fuego enciende el reborde de arriba: fuerte en la base, se apaga hacia la punta
    reborde = o & ~hueco & (C.yy < np.interp(np.abs(C.xx - 64), [12, 37], [29, 17]))
    fz = np.clip(0.62 * (1 - lo) ** 1.4, 0, 1)
    for c_, k_ in (("#e0601a", 1.0), ("#ffb040", 0.6)):
        mm = reborde & (fz * k_ > 0.08)
        C.rgb[mm] = (C.rgb[mm] * (1 - fz[mm, None] * k_) + np.array(rgb(c_)) * fz[mm, None] * k_).astype(np.uint8)
    for x, y in [(X(18.6), 22.8), (X(23), 20.2)]: C.px([(x, y)], "#ffd27a")                 # brillo del canto, cerca del fuego
    for x, y in [(X(33), 17.4), (X(29.5), 18.2)]: C.px([(x, y)], CARB[1])                     # el canto, ya sin fuego, cerca de la punta


def grietas_ram(C, m, troncos, semilla, alcance=5):
    """Grietas de brasa que serpentean y se ramifican: gruesas en el tronco y finas en las ramas;
    núcleo claro donde son anchas, borde naranja y un halo que calienta la piel de alrededor."""
    rs = random.Random(semilla)
    caps = []
    def rama(x, y, ang, L, r, nivel):
        paso = 1.4; n = max(2, int(L / paso))
        for k in range(n):
            ang += rs.uniform(-0.55, 0.55)
            nx_, ny_ = x + math.cos(ang) * paso, y + math.sin(ang) * paso
            r1 = max(0.42, r * (1 - 0.6 * (k + 1) / n))
            caps.append(((x, y), (nx_, ny_), r * (1 - 0.6 * k / n) if k else r, r1))
            if nivel < 2 and k in (n // 3, (2 * n) // 3) and rs.random() < 0.85:
                rama(nx_, ny_, ang + rs.choice([-1, 1]) * rs.uniform(0.6, 1.1), L * rs.uniform(0.35, 0.55), max(0.45, r * 0.55), nivel + 1)
            x, y = nx_, ny_
    for (x, y, ang, L, r) in troncos: rama(x, y, ang, L, r, 0)
    br = np.zeros(m.shape, bool); grueso = np.zeros(m.shape, bool)
    for a, b, r0, r1 in caps:
        br |= C.capsula(a, b, r0, r1)
        if r0 > 0.8: grueso |= C.capsula(a, b, r0 - 0.45, max(0.3, r1 - 0.45))
    br &= m; grueso &= br
    d = ndimage.distance_transform_edt(~br); halo = m & (d < alcance) & ~br
    f = (np.clip(1 - d / alcance, 0, 1) ** 1.6)[halo] * 0.6
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb("#d0461c")) * f[:, None]).astype(np.uint8)
    borde_osc = m & (d > 0) & (d < 1.5) & ndimage.shift(br.astype(float), (-1, -1), order=0).astype(bool) & ~br
    C.oscurece(borde_osc, 0.7)                                                     # el labio de arriba de la grieta, en sombra
    C.rgb[br] = rgb("#e25a1c")
    C.rgb[br & ndimage.binary_erosion(br)] = rgb("#ff9a32")
    C.rgb[grueso] = rgb("#ffd060")
    C.rgb[grueso & ndimage.binary_erosion(grueso)] = rgb("#fff2b0")
    return br


def mano_losa2(C, d, cuerpo_col, deltoide):
    """Brazo de una pieza (hombro tapado por el deltoides, codo, antebrazo) y una mano que agarra el canto de la losa:
    la palma arriba, cuatro dedos de distinto largo doblados sobre el canto con su nudillo, y el pulgar por encima."""
    X = lambda v: 64 + d * v
    brazo, bI = np.zeros((C.h, C.w), bool), np.zeros((C.h, C.w))
    for a_, b_, r0, r1 in [((X(19), 56), (X(28), 59.4), 4.3, 3.7), ((X(28.4), 59.6), (X(31), 65.8), 3.6, 3.1)]:
        mm = C.capsula(a_, b_, r0, r1); Ii = C.I_cil(a_, b_, max(r0, r1), spec=0.25)
        bI[mm & ~brazo] = Ii[mm & ~brazo]; bI[mm & brazo] = np.maximum(bI[mm & brazo], Ii[mm & brazo]); brazo |= mm
    codo = C.elipse(X(28.6), 59.6, 3.6, 3.4)                                                   # el codo, que asoma hacia fuera
    bI[codo] = np.maximum(bI[codo], C.I_esfera(X(28.6) - 1.4, 58.4, 4, 3.8, spec=0.3)[codo]); brazo |= codo
    C.pieza(brazo, C.color(np.clip(bI * 1.12, 0, 1), CARB, dither=0.25), perfil=CARB[8])
    C.tinte(brazo & (C.yy > 62), "#c8401a", 0.2)                                    # luz de las brasas, desde abajo
    # el deltoides del torso tapa el nacimiento del brazo (sin raya: solo su sombra de contacto)
    C.pieza(deltoide & brazo, cuerpo_col, perfil=None)
    C.oscurece(C.elipse(X(33), 71.2, 8.5, 2.6), 0.66)                                        # sombra de la mano en la losa
    MANO = tonos(["#b0a2b4", "#85778e", "#62566e", "#463b52", "#2e2638", "#1a1420"], 10)
    UNA = tonos(["#fffaee", "#e8dcc0", "#b8a680", "#7a6a4e"], 5)
    # la mano es una sola pieza: dorso sobre la losa y cuatro dedos (meñique … índice) que se doblan por el canto.
    # Cada dedo tiene su largo y su ángulo; entre ellos, solo la rendija en sombra de la parte que cuelga.
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); ide = np.full((C.h, C.w), -1)
    dorso = C.elipse(X(31.6), 67.6, 6.6, 3.4, rot=-d * 0.08)
    m |= dorso; I[dorso] = C.I_esfera(X(31.6) - 2.2, 66.4, 7.4, 4.2, spec=0.2)[dorso]
    dedos_ = [(37.8, 2.4, 1.55, 0.5), (34.4, 4.4, 1.75, 0.22), (30.8, 5.4, 1.8, 0.0), (27.2, 3.6, 1.7, -0.25)]
    nudillos = []
    for k, (bx, la, r, giro) in enumerate(dedos_):
        a_ = (X(bx), 68.4); nud = (X(bx + giro * 1.2), 71.2 + (0.4 if k == 0 else 0)); p = (X(bx + giro * 3.2), nud[1] + la)
        arr = C.capsula(a_, nud, r, r); ab = C.capsula(nud, p, r * 0.95, r * 0.62)
        t = np.clip((C.xx - a_[0]) / r, -1, 1)
        Ia = C._I(t * 0.7, np.zeros_like(t) - 0.75, np.sqrt(1 - t * t) * 0.6 + 0.25, spec=0.25)   # falange de arriba: mira al cielo
        Ib = np.clip(C.I_cil(nud, p, r, spec=0.3) * 0.95 + 0.12, 0, 1)                         # la que cuelga por el canto
        for mm, Ii in ((arr, Ia), (ab & ~arr, Ib)):
            nuevo = mm & ~(m & (ide >= 0)); I[nuevo] = Ii[nuevo]; ide[nuevo] = k; m |= mm
        nudillos.append((nud, r))
    C.pieza(m, C.color(np.clip(I * 1.08, 0, 1), MANO, dither=0.0), perfil=MANO[9])
    # rendijas entre dedos (solo donde cuelgan) y el pliegue bajo cada nudillo
    der = np.roll(ide, -1, axis=1); izq = np.roll(ide, 1, axis=1)
    rend = m & (ide >= 0) & (der >= 0) & (der != ide) & (C.yy > 71.2)
    C.rgb[rend] = rgb(MANO[8])
    for (nud, r) in nudillos:                                                                    # nudillo: bulto con luz arriba
        kn = C.elipse(nud[0] - 0.2, nud[1] - 0.3, r * 0.95, r * 0.75) & m
        C.rgb[kn] = C.color(np.clip(C.I_esfera(nud[0] - 0.9, nud[1] - 1.2, r * 1.2, r, spec=0.45) * 1.1, 0, 1), MANO, dither=0)[kn]
        C.px([(nud[0] - 0.6, nud[1] - 1.1)], MANO[0])
    for k, (bx, la, r, giro) in enumerate(dedos_):                                               # uñas de hueso, curvas
        nud = nudillos[k][0]; p = (X(bx + giro * 3.2), nud[1] + la)
        u0, u1 = (p[0] + 0.1 * d, p[1] - 0.2), (p[0] - 0.6 * d, p[1] + 1.6)
        C.pieza(C.capsula(u0, u1, r * 0.6, 0.3), C.color(np.clip(C.I_cil(u0, u1, r * 0.6, spec=0.6) + 0.25, 0, 1), UNA, dither=0), perfil=None)
    C.trazo([(X(29), 66), (X(32.5), 65.2), (X(35.5), 66.2)], MANO[1], solo=dorso)                 # luz en el dorso
    C.tinte(m & (C.yy > 72), "#c8401a", 0.12)                                                      # brasas desde abajo
    # pulgar: por encima de la losa, hacia dentro, con su uña
    pul = [(X(26.6), 66.6), (X(23.6), 68), (X(22.2), 70.4)]
    pm_, pc_ = miembro(C, [(pul[0], pul[1], 2.1, 1.85), (pul[1], pul[2], 1.85, 1.4)], MANO, spec=0.3)
    C.pieza(pm_, pc_, perfil=MANO[8])
    C.px([(pul[1][0] - 0.4, pul[1][1] - 1.3)], MANO[0])
    u0, u1 = (pul[2][0] - 0.3 * d, pul[2][1] + 0.2), (pul[2][0] - 0.9 * d, pul[2][1] + 1.6)
    C.pieza(C.capsula(u0, u1, 0.9, 0.35), C.color(np.clip(C.I_cil(u0, u1, 0.9, spec=0.6) + 0.25, 0, 1), UNA, dither=0))
    C.trazo([(pul[0][0] - 0.5 * d, pul[0][1] - 1.4), (pul[1][0], pul[1][1] - 1.3)], MANO[1], solo=pm_)   # luz a lo largo del pulgar


def mano_losa(C, d, cuerpo_col, cuerpo):
    """Brazo que nace del torso tapado por él; la palma sobre la losa y los dedos doblados por el canto, agarrándola."""
    X = lambda v: 64 + d * v
    brazo, bcol = miembro(C, [((X(20), 58), (X(29), 60.5), 4.4, 3.8), ((X(29), 60.5), (X(32), 65.5), 3.8, 3.2)], CARB, spec=0.15)
    C.pieza(brazo, bcol, perfil=CARB[8])
    C.tinte(brazo & (C.yy > 63), "#c8401a", 0.18)                                       # luz de las brasas, desde abajo
    tapa = cuerpo & brazo                                                                # el torso tapa el nacimiento del brazo
    C.pieza(tapa, cuerpo_col, perfil=CARB[8])
    C.oscurece(C.elipse(X(32.5), 70.6, 8, 2.4) & ~brazo, 0.7)                           # sombra de la mano en la losa
    MANO = tonos(["#9a8e9e", "#74687a", "#54495c", "#3a3142", "#26202c", "#16111a"], 9)
    # la mano es una sola pieza (palma, cuatro dedos doblados sobre el canto y el pulgar): así no se apilan sombras
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    def suma(mm, Ii):
        nonlocal m
        I[mm] = Ii[mm]; m |= mm
    palma = C.elipse(X(32), 67.2, 6.8, 3.6, rot=-d * 0.12)
    suma(palma, C.I_esfera(X(32) - 1.8, 66, 7.4, 4, spec=0.2))
    pulgar = [(X(26.4), 66.2), (X(23.6), 68.4), (X(24), 71.2)]
    for a_, b_, r0, r1 in [(pulgar[0], pulgar[1], 2.1, 1.8), (pulgar[1], pulgar[2], 1.8, 1.3)]:
        suma(C.capsula(a_, b_, r0, r1), C.I_cil(a_, b_, r0, spec=0.3))
    puntas = []
    for k, (bx, la) in enumerate([(27.4, 0.85), (31, 1.0), (34.6, 1.0), (38, 0.8)]):
        a_ = (X(bx), 68.2); nud = (X(bx + 0.2 * d), 71.2); p = (X(bx + 0.4 * d), 71.4 + 4.4 * la)
        t = np.clip((C.xx - a_[0]) / 1.9, -1, 1)                                         # falange de arriba: mira al cielo
        suma(C.capsula(a_, nud, 1.9, 1.85), C._I(t * 0.8, np.zeros_like(t) - 0.75, np.sqrt(1 - t * t) * 0.6 + 0.2, spec=0.25))
        suma(C.capsula(nud, p, 1.75, 1.3), C.I_cil(nud, p, 1.75, spec=0.3) * 0.97)        # la de abajo cuelga por el canto
        puntas.append((nud, p))
    C.pieza(m, C.color(np.clip(I * 1.05, 0, 1), MANO, dither=0.2), perfil=MANO[7])
    C.tinte(m & (C.yy > 72), "#c8401a", 0.12)                                             # brasas desde abajo
    xs = sorted([q[0][0] for q in puntas])
    for xa, xb in zip(xs, xs[1:]):                                                         # rendijas entre dedos
        xm = (xa + xb) / 2
        C.trazo([(xm, 72.6), (xm, 76.2)], MANO[8], solo=m)
    for nud, p in puntas:
        C.px([(nud[0] - 0.8, nud[1] - 0.6), (nud[0] + 0.2, nud[1] - 0.6)], MANO[0])         # el nudillo, en la arista, coge luz
        u0, u1 = (p[0], p[1] - 0.2), (p[0] - 0.5 * d, p[1] + 2.4)                         # uña curva de hueso
        C.pieza(C.capsula(u0, u1, 1.0, 0.4), C.color(C.I_cil(u0, u1, 1.0, spec=0.6), tonos(["#f0e4c8", "#c8b490", "#8a7656", "#4a3e2a"], 5), dither=0), perfil="#4a3e2a")
    C.pieza(C.capsula((X(24), 71), (X(24.4), 73.4), 0.9, 0.4), plano_color(C, "#c8b490"))
    C.trazo([(X(29), 65), (X(33), 64.4), (X(36), 65.4)], MANO[1], solo=palma)        # luz en el dorso


def diablillo():
    C = Comp(128, 128); rnd = random.Random(1)
    chimenea(C, rnd)
    sil, delante, col_losa, ye = losa_remate(C, rnd)
    # cuerpo encorvado de hollín, saliendo por el tiro, con brasas en las grietas
    # torso de masas redondas: trapecios, deltoides, pectorales y barriga, con la luz arriba a la izquierda
    cuerpo, cI = union_I(C, [(64, 54, 13, 5.5), (46.5, 59, 7, 6), (81.5, 59, 7, 6), (55.5, 63.5, 10.5, 8), (72.5, 63.5, 10.5, 8),
                             (64, 71, 19, 8.5)], spec=0.15, mezcla=0.5)
    cI = np.clip(cI * 0.8 + C.I_esfera(58, 54, 32, 24, spec=0.1) * 0.28, 0, 1)
    C.pieza(cuerpo, C.color(cI, CARB, dither=0.3), perfil=CARB[8])
    for d in (-1, 1):                                                                                   # surco bajo el pectoral y entre deltoides y pecho
        C.oscurece(cuerpo & C.elipse(64 + d * 9, 70.4, 9.5, 2.2) & ~C.elipse(64 + d * 9, 69.2, 9.5, 2.2), 0.8)
        C.oscurece(cuerpo & C.elipse(64 + d * 14.6, 62.5, 2.0, 5) & (C.yy > 58), 0.85)
    C.oscurece(cuerpo & C.elipse(64, 64, 1.1, 5), 0.85)                                                 # esternón
    fb = np.clip((C.yy - 60) / 10, 0, 1) ** 1.5 * 0.32                                                  # brasas del tiro, desde abajo
    C.rgb[cuerpo] = (C.rgb[cuerpo] * (1 - fb[cuerpo, None]) + np.array(rgb("#c8401a")) * fb[cuerpo, None]).astype(np.uint8)
    grietas_ram(C, cuerpo, [(51, 57.5, 1.25, 10, 1.15), (77.5, 57, 1.95, 9, 1.1), (60, 70, -1.7, 4, 0.8)], semilla=31, alcance=5)
    cuerpo_col = C.rgb.copy()
    deltoides = {d: C.elipse(64 + d * 17.5, 59, 7, 6) for d in (-1, 1)}
    COR = tonos(["#e8dcc0", "#b8a480", "#84714e", "#574830", "#2e2416", "#170f08"], 9)
    for d in (-1, 1): oreja(C, d)
    # cabeza redonda y ancha: cráneo, carrillos y mandíbula, sin aristas
    cab_m, cab_I = union_I(C, [(64, 36, 17, 14), (55, 43, 9, 7), (73, 43, 9, 7), (64, 47, 12, 7)], spec=0.18, mezcla=0.35)
    C.pieza(cab_m, C.color(cab_I, CARB), perfil=CARB[8])
    techo = 36 - 14 * np.sqrt(np.clip(1 - ((C.xx - 64) / 17) ** 2, 0, 1))                  # línea del cráneo
    luz = np.clip(1 - (C.yy - techo) / 9, 0, 1)
    for f, c in [(0.0, "#c8401a"), (0.5, "#ff9a3a")]:                                    # el fuego enciende la coronilla y la frente
        mm = cab_m & (luz > f + 0.02)
        C.rgb[mm] = (C.rgb[mm] * (1 - luz[mm, None] * 0.38) + np.array(rgb(c)) * luz[mm, None] * 0.38).astype(np.uint8)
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
    # el pelo de fuego: nace del pelo con un borde irregular sobre la frente (mechones de distinto largo)
    xs_ = np.arange(128) + 0.5
    techo1 = 36 - 14 * np.sqrt(np.clip(1 - ((xs_ - 64) / 17.5) ** 2, 0, 1))
    rn = np.random.RandomState(12)
    nace = techo1 + 2.0
    nace = nace - 1.2
    for xc, prof, anc in [(50.4, 2.0, 1.5), (54, 4.4, 1.6), (57.4, 1.4, 1.2), (60.8, 6.4, 1.8), (64.4, 2.6, 1.3), (67.8, 5.4, 1.7), (71.4, 1.6, 1.3), (74.6, 4.2, 1.5), (78, 1.8, 1.4)]:
        nace = nace + prof * np.exp(-((xs_ - xc) / anc) ** 2)                                      # cada mechón baja una pizca distinta
    nace = np.where(np.abs(xs_ - 64) < 18.5, nace, 0)
    fm, Hf = fuego_s(C, [(47.6, 3.6, 13, -1, -0.32), (53.8, 4.8, 24, -1, -0.16), (60.8, 5.6, 28, 1, -0.1), (68, 5.2, 26, -1, 0.08),
                         (74.6, 4.8, 21, 1, 0.22), (80.4, 3.4, 12, 1, 0.36)], nace,
                     sueltas=[(50.4, 9.5, 2.6, 7, -1, -0.3), (76, 8.5, 2.4, 7, 1, 0.3)])
    # el fuego ilumina la frente justo debajo de donde nace
    dfu = ndimage.distance_transform_edt(~fm)
    fz = np.clip(1 - dfu / 5, 0, 1) * cab_m * (C.yy > 20)
    for c_, k_ in (("#e0601a", 0.45), ("#ffb040", 0.25)):
        mm = (fz * k_ > 0.06) & (C.dueno >= 0) & ~fm
        C.rgb[mm] = (C.rgb[mm] * (1 - fz[mm, None] * k_) + np.array(rgb(c_)) * fz[mm, None] * k_).astype(np.uint8)
    for d in (-1, 1): cuerno(C, d, COR)                                        # los cuernos, por delante de las llamas
    losa_delante(C, sil, delante, col_losa, ye, rnd)
    # brazos que nacen del torso y manos agarradas al borde de la losa
    for d in (-1, 1): mano_losa2(C, d, cuerpo_col, deltoides[d] & cuerpo)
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
def hoja_seca(C, x, y, ang, L, W, ramp, g=1.0, canto=False, rizo=0.0, doblez=0.0, perfil=None, rnd=None):
    """Hoja seca de verdad: peciolo, panza con el borde algo rizado, punta, nervio claro y nervios laterales.
    De canto se ve como una media luna fina. g: cuánta luz le llega según dónde está en el montón."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    W = W * (0.32 if canto else 1.0)
    eje = lambda s_: doblez * math.sin(math.pi * s_) + (W * 1.3 if canto else 0) * math.sin(math.pi * s_)
    izq, der = [], []
    for i in range(11):
        s_ = i / 10; u = -L / 2 + L * s_
        w = W * (math.sin(math.pi * min(1, s_ * 1.08)) ** 0.75) * (1 + rizo * math.sin(s_ * 17 + x))
        w = max(w, 0.35 if i in (0, 10) else 0.6)
        izq.append(P(u, eje(s_) - w)); der.append(P(u, eje(s_) + w * (0.35 if canto else 1)))
    m = C.poly(curva(izq + der[::-1], 3))
    if not m.any(): return m
    # las dos mitades de la hoja miran a lados distintos del nervio (pliegue en V)
    u = (C.xx - x) * ca + (C.yy - y) * sa; v = -(C.xx - x) * sa + (C.yy - y) * ca
    s_ = np.clip((u + L / 2) / L, 0, 1); vc = doblez * np.sin(np.pi * s_)
    lado = np.sign(v - vc) * 0.5
    nxl, nyl = -sa * lado, ca * lado
    I = C._I(nxl, nyl, np.ones_like(nxl), spec=0.12) * 0.75 + C.I_borde(m) * 0.3
    if canto: I = I * 0.8
    C.pieza(m, C.color(np.clip(I * g, 0, 1), ramp, dither=0.25), perfil=perfil or ramp[-1])
    if canto: return m
    nerv = [P(-L / 2 + L * k / 6, eje(k / 6)) for k in range(6)]
    C.trazo(nerv, ramp[min(len(ramp) - 1, 1 + int((1.15 - g) * 4))], solo=m)
    for k in (0.3, 0.52, 0.72):                                                    # nervios laterales hacia la punta
        for sg in (-1, 1):
            a0 = P(-L / 2 + L * k, eje(k)); a1 = P(-L / 2 + L * (k + 0.14), eje(k) + sg * W * 0.65)
            C.trazo([a0, a1], ramp[min(len(ramp) - 1, 4 + int((1.1 - g) * 3))], solo=m)
    pc = (P(-L / 2 - L * 0.18, -doblez * 0.3)); pb = P(-L / 2 + 0.6, 0)           # peciolo
    C.pieza(C.capsula(pb, pc, 0.7, 0.5), C.color(np.zeros_like(C.xx) + 0.35 * g, ramp, dither=0), perfil=ramp[-1])
    return m


def hoja_punta(C, x, y, ang, L, W, ramp, g=1.0, canto=False, doblez=0.0):
    """Hoja del montón vista con su punta: (x, y) es el arranque, la punta sale hacia ang.
    Panza cerca del arranque, punta afilada, nervio un par de tonos más claro que la hoja y perfil oscuro.
    De canto es una media luna con grosor: cara de arriba clara, de abajo oscura."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    k_ = len(ramp) - 1
    if canto:
        izq, der = [], []
        for i in range(9):
            s_ = i / 8; c_ = doblez * 1.6 * math.sin(math.pi * s_) + 1.4 * math.sin(math.pi * s_)
            w = max(0.55, W * 0.38 * math.sin(math.pi * min(1, s_ * 1.1)) ** 0.6)
            izq.append(P(L * s_, c_ - w)); der.append(P(L * s_, c_ + w))
        m = C.poly(curva(izq + der[::-1], 3))
        if not m.any(): return m
        u = (C.xx - x) * ca + (C.yy - y) * sa; v = -(C.xx - x) * sa + (C.yy - y) * ca
        c_ = (doblez * 1.6 + 1.4) * np.sin(np.pi * np.clip(u / L, 0, 1))
        t = np.clip((v - c_) / max(0.6, W * 0.38), -1, 1)                           # de un canto al otro
        I = C._I(-sa * t, ca * t, np.sqrt(1 - t * t) + 0.2, spec=0.2)
        C.pieza(m, C.color(np.clip(I * g, 0, 1), ramp, dither=0.15), perfil=ramp[-1])
        return m
    izq, der = [], []
    for i in range(13):
        s_ = i / 12
        w = W * math.sin(math.pi * s_ ** 0.72) ** 0.85
        w = max(w, 0.3 if i in (0, 12) else 0.55)
        c_ = doblez * math.sin(math.pi * s_)
        izq.append(P(L * s_, c_ - w)); der.append(P(L * s_, c_ + w))
    m = C.poly(curva(izq + der[::-1], 3))
    if not m.any(): return m
    u = (C.xx - x) * ca + (C.yy - y) * sa; v = -(C.xx - x) * sa + (C.yy - y) * ca
    s_ = np.clip(u / L, 0, 1); lado = np.sign(v - doblez * np.sin(np.pi * s_)) * 0.55
    I = C._I(-sa * lado, ca * lado, np.ones_like(u), spec=0.12) * 0.85 + C.I_borde(m, R=2.5) * 0.2
    I = np.clip(I * g, 0, 1)
    C.pieza(m, C.color(I, ramp, dither=0.05), perfil=ramp[-1])
    media = float(I[m].mean()); base = int(round((1 - media) * k_))
    claro = ramp[max(0, base - 2)]; oscuro = ramp[min(k_, base + 2)]
    nerv = [P(L * k / 6, doblez * math.sin(math.pi * k / 6)) for k in range(6)]
    C.trazo(nerv, claro, solo=m)
    if L > 9:
        for k in (0.35, 0.6):                                                       # nervios laterales hacia la punta
            for sg in (-1, 1):
                a0 = P(L * k, doblez * math.sin(math.pi * k)); a1 = P(L * (k + 0.16), doblez * math.sin(math.pi * k) + sg * W * 0.7)
                C.trazo([a0, a1], oscuro, solo=m)
    return m


def hoja_enrollada(C, x, y, ang, L, r, ramp, g=1.0, curva_=0.6):
    """Hoja seca enrollada en canuto: cilindro algo curvo con la rendija oscura a lo largo,
    el borde que se enrolla claro y la espiral a la vista en la punta."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    pts = [P(L * k / 5, curva_ * math.sin(math.pi * k / 5)) for k in range(6)]
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        ra = r * (0.75 + 0.25 * math.sin(math.pi * (i + 0.5) / 5)); mm = C.capsula(a, b, ra, ra) & ~m
        I[mm] = C.I_cil(a, b, r * 1.1, spec=0.25)[mm]; m |= mm
    if not m.any(): return m
    C.pieza(m, C.color(np.clip(I * g, 0, 1), ramp, dither=0.15), perfil=ramp[-1])
    k_ = len(ramp) - 1
    C.trazo([P(L * k / 5, curva_ * math.sin(math.pi * k / 5) + r * 0.45) for k in range(1, 5)], ramp[min(k_, 5 + int((1 - g) * 2))], solo=m)   # rendija
    C.trazo([P(L * k / 5, curva_ * math.sin(math.pi * k / 5) - r * 0.35) for k in range(1, 5)], ramp[max(0, int((1.2 - g) * 3))], solo=m)     # borde enrollado
    ex, ey = pts[-1]                                                                  # la espiral de la punta
    C.pieza(C.elipse(ex, ey, r * 0.95, r * 0.95), C.color(np.clip(C.I_esfera(ex - 0.5, ey - 0.5, r, r, spec=0.2) * g, 0, 1), ramp, dither=0), perfil=ramp[-1])
    C.px([(ex + 0.3, ey + 0.2)], ramp[-1]); C.px([(ex - 0.6, ey - 0.6)], ramp[max(0, int((1.2 - g) * 3))])
    return m


def ramita(C, segs, nudos=()):
    """Ramita seca: cilindros con cara clara y cara oscura, corteza y algún nudo."""
    for a, b, r0, r1 in segs:
        mm = C.capsula(a, b, r0, r1)
        C.pieza(mm, C.color(C.I_cil(a, b, max(r0, r1), spec=0.25), MADERA, dither=0.1), perfil=MADERA[6])
        n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 3)
        for k in range(1, n):                                                       # anillos de corteza
            t = k / n; c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            C.px([(c[0] + 0.5, c[1])], MADERA[5])
    for x, y, r in nudos:
        C.pieza(C.elipse(x, y, r, r * 0.9), C.color(C.I_esfera(x - 0.4, y - 0.4, r, r, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
        C.px([(x + 0.3, y + 0.3)], MADERA[6])


def astilla(C, x, y, L, w, lean, ramp, sentido=1, roto=False, tuerce=0.0, f=1.0):
    """Diente de astilla: ancho en la base (2-3 px) y afilado hasta la punta, cara de la izquierda
    con luz y la de la derecha en sombra; roto acaba en un corte mellado; tuerce lo dobla a media altura."""
    tip = (x + lean * L, y + sentido * L)
    mid = (x + lean * L * 0.5 + tuerce, y + sentido * L * 0.55)
    if roto:
        pts = [(x - w, y), (mid[0] - w * 0.6, mid[1]), (tip[0] - w * 0.45, tip[1] - sentido * 0.6), (tip[0], tip[1] + sentido * 0.4),
               (tip[0] + w * 0.4, tip[1] - sentido * 0.9), (mid[0] + w * 0.6, mid[1]), (x + w, y)]
    else:
        pts = [(x - w, y), (mid[0] - w * 0.55, mid[1]), (tip[0] - 0.25, tip[1]), (tip[0] + 0.25, tip[1]), (mid[0] + w * 0.55, mid[1]), (x + w, y)]
    m = C.poly(pts)
    if not m.any(): return m
    # izquierda/derecha del eje: la cara izquierda mira a la luz
    ax_ = x + (C.yy - y) * sentido * (lean + tuerce / max(1, L) * 0.0)
    t = np.clip((C.xx - ax_) / max(0.8, w), -1, 1)
    I = (C._I(t, np.zeros_like(t) - 0.25 * sentido, np.sqrt(1 - t * t) + 0.1, spec=0.35) * 0.8 + 0.12 - 0.3 * (t > 0.15)) * f
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0))                          # sin perfil: se comería la astilla
    C.trazo([(x - w * 0.5, y + sentido), (mid[0] - w * 0.3, mid[1]), (tip[0] - 0.2, tip[1] - sentido * 1.4)], ramp[0], solo=m)   # filo con luz
    der = m & ~np.roll(m, -1, axis=1)                                                                                              # canto derecho en sombra
    C.rgb[der & (np.abs(C.yy - tip[1]) > 1.2)] = rgb(ramp[-3])
    return m


def hojarasca():
    C = Comp(128, 96); rnd = random.Random(3)
    monton = C.poly(curva([(4, 94), (6, 80), (12, 68), (22, 54), (36, 41), (52, 33), (66, 30.5), (82, 33), (98, 41),
                           (110, 53), (118, 68), (123, 82), (124, 94)], 8))
    Ig = C.I_esfera(46, 38, 76, 64, spec=0.05)                                     # luz del conjunto: arriba a la izquierda
    C.pieza(monton, C.color(Ig * 0.4, tonos(["#6a4224", "#4a2c16", "#2c180a", "#1a0e06"], 6), dither=0.4), perfil="#1a0e06")
    # ramitas de la coronilla: salen de dentro del montón (se pintan antes que las hojas)
    ramita(C, [((32, 50), (28, 30), 2.2, 1.6), ((28, 30), (25, 19), 1.6, 0.8), ((28.6, 34), (20, 27), 1.2, 0.6)], [(29.4, 38, 1.8)])
    ramita(C, [((94, 46), (99, 28), 2.2, 1.5), ((99, 28), (98, 18), 1.5, 0.7), ((98.6, 31), (107, 24), 1.1, 0.5)], [(97.6, 36, 1.7)])
    ramita(C, [((60, 36), (62, 24), 1.4, 0.7)])
    # luz de cada hoja según su sitio en el montón: fuerte arriba a la izquierda, se apaga abajo a la derecha
    sombra_m = lambda x, y: float(np.clip(0.5 * (x - 40) / 88 + 0.8 * (y - 46) / 48, 0, 1))
    gl = lambda x, y: (0.4 + 0.8 * float(Ig[int(min(C.h - 1, y)), int(min(C.w - 1, x))])) * (1 - 0.22 * sombra_m(x, y))
    cx, cy = 64, 66
    def tam(y): return float(np.clip(15 - (y - 34) / 58 * 5.5, 9.5, 15))           # más pequeñas y apretadas hacia la base
    def ramp_en(x, y):
        s_ = sombra_m(x, y); r_ = rnd.random()
        if r_ < 0.48 - 0.22 * s_: return 0
        return 1 if r_ < 0.74 - 0.12 * s_ else 2
    # reparto: hojas que no se pisan del todo (cada una deja ver su punta), más juntas abajo
    ys, xs = np.where(monton & ~((C.yy < 36) & (np.abs(C.xx - 64) > 34)))
    orden = list(range(len(xs))); rnd.shuffle(orden); sitios = []
    for k in orden:
        x, y = xs[k] + rnd.random(), ys[k] + rnd.random(); L = tam(y)
        if all((x - a) ** 2 + (y - b) ** 2 > (L * 0.52) ** 2 for a, b, _ in sitios): sitios.append((x, y, L))
    # capa de abajo: hojas en sombra que tapan los huecos
    for x, y, L in sorted(sitios, key=lambda p: -math.hypot(p[0] - cx, (p[1] - cy) * 1.3))[::2]:
        a = math.atan2(y - cy, x - cx) + rnd.uniform(-1.2, 1.2)
        hoja_punta(C, x - math.cos(a) * L * 0.3, y - math.sin(a) * L * 0.3, a, L * 0.9, L * 0.3, HOJAS_R[ramp_en(x, y)], g=gl(x, y) * 0.6,
                   doblez=rnd.uniform(-1, 1))
    # capa de arriba: de fuera hacia dentro, la punta hacia fuera y el arranque tapado por la siguiente
    for x, y, L in sorted(sitios, key=lambda p: -math.hypot(p[0] - cx, (p[1] - cy) * 1.3) + rnd.uniform(-3, 3)):
        a = math.atan2(y - cy, x - cx) + rnd.uniform(-0.75, 0.75)
        bx, by = x - math.cos(a) * L * 0.45, y - math.sin(a) * L * 0.45
        ri = ramp_en(x, y); g = gl(x, y); r_ = rnd.random()
        if ri == 2 and r_ < 0.7:
            hoja_enrollada(C, bx, by, a + rnd.uniform(-0.4, 0.4), L * 0.75, max(1.3, L * 0.14), HOJAS_R[2], g=g, curva_=rnd.uniform(-1, 1))
        elif r_ < 0.18:
            hoja_punta(C, bx, by, a, L * 0.95, L * 0.32, HOJAS_R[ri], g=g, canto=True, doblez=rnd.uniform(-1, 1))
        else:
            hoja_punta(C, bx, by, a, L, L * 0.3, HOJAS_R[ri], g=g, doblez=rnd.uniform(-1.4, 1.4))
    # sombra propia del montón: abajo a la derecha más oscuro y más pardo; sombra de contacto en la base
    f = np.clip(0.5 * (C.xx - 40) / 88 + 0.8 * (C.yy - 46) / 48, 0, 1) * monton
    base = np.clip((C.yy - 84) / 11, 0, 1) * monton
    rgbf = C.rgb.astype(float); gris = rgbf.mean(axis=2, keepdims=True) * np.array([1.05, 0.9, 0.78])
    rgbf = rgbf * (1 - 0.22 * f[..., None]) + (gris - rgbf) * (0.25 * f[..., None])
    rgbf = rgbf * (1 - 0.45 * base[..., None] ** 1.5)
    C.rgb[:] = np.clip(rgbf, 0, 255).astype(np.uint8)
    # ojos: hueco hondo entre las hojas, brasa dentro y un párpado de hoja que cae hacia el centro (mirada de enfado)
    for x0, d_ in ((50, 1), (78, -1)):
        hueco = C.poly(curva([(x0 - 8, 54), (x0 - 4, 48.5), (x0 + 4, 48.5), (x0 + 8, 54), (x0 + 4, 59), (x0 - 4, 59)], 6))
        dd = ((C.xx - x0) / 8) ** 2 + ((C.yy - 54) / 5.5) ** 2
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(["#2a1408", "#1c0d05", "#120803", "#0a0402"]): col[dd < 1 - k * 0.24] = rgb(c)
        C.pieza(hueco, col)
        C.tinte(C.elipse(x0, 56.5, 6, 2.6) & hueco, "#8a3410", 0.45)              # la brasa alumbra el fondo del hueco
        ojo(C, x0, 54.6, 4.2, 3, ["#fffbe0", "#ffe27a", "#ffb43c", "#c8601a"], pupila="#3a1206", rasgado=True)
        hoja_seca(C, x0 + 3 * d_, 61.6, (0.12 if d_ > 0 else math.pi - 0.12), 13, 2.6, HOJAS_R[2], g=0.85, doblez=-0.5)       # párpado de abajo
        hoja_seca(C, x0 - 0.5 * d_, 49.2, (0.3 if d_ > 0 else math.pi - 0.3), 19, 3.2, HOJAS_R[0], g=1.12, doblez=0.6 * d_)  # párpado de arriba
    # boca: rendija honda con dientes de astilla y un labio de hojas
    boca = C.poly(curva([(43, 71), (51, 66), (64, 65), (77, 66), (85, 71), (77, 78.5), (64, 80), (51, 78.5)], 8))
    dd = ((C.xx - 64) / 21) ** 2 + ((C.yy - 72.5) / 7) ** 2
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for k, c in enumerate(["#2a1208", "#1a0a04", "#100602", "#070302"]): col[dd < 1 - k * 0.26] = rgb(c)
    C.pieza(boca, col)
    C.tinte(C.elipse(64, 77.5, 14, 2) & boca, "#5a2008", 0.5)
    ASTILLA = tonos(["#fff0cc", "#e4c690", "#bc9a62", "#8e6c40", "#5e4428", "#3a2614"], 8)
    # de arriba: nacen bajo el labio (2-3 px de ancho) y bajan afilándose; largos distintos, una torcida y una rota
    for x, y, L, w, lean, roto, tuerce in [(50.5, 66.5, 6.5, 1.8, 0.25, False, 0), (56.5, 65.5, 9, 2.1, -0.08, False, 0.8),
                                           (63, 65.2, 6, 1.9, 0.1, True, 0), (69, 65.4, 9.5, 2.1, -0.12, False, -0.6),
                                           (75.5, 66.2, 7, 1.9, -0.28, False, 0), (80.5, 68, 4.5, 1.6, -0.35, True, 0)]:
        astilla(C, x, y, L, w, lean, ASTILLA, sentido=1, roto=roto, tuerce=tuerce)
    # de abajo: suben desde el labio de abajo, más cortas y en algo de sombra
    for x, y, L, w, lean, roto, tuerce in [(53, 80, 5, 1.8, 0.2, False, 0), (59.5, 80.8, 7, 2.0, -0.1, True, 0),
                                           (66.5, 80.8, 6.5, 2.0, 0.14, False, 0.7), (73, 80, 5.5, 1.8, -0.22, False, 0)]:
        astilla(C, x, y, L, w, lean, ASTILLA, sentido=-1, roto=roto, tuerce=tuerce, f=0.85)
    for x, y, ang, L, ramp in [(46, 66, -0.35, 13, HOJAS_R[1]), (57.5, 63.2, -0.05, 14, HOJAS_R[0]), (70.5, 63.2, 0.08, 14, HOJAS_R[2]),
                               (82, 66, 0.4, 13, HOJAS_R[1])]:                       # labio de arriba
        hoja_seca(C, x, y, ang, L, 3.2, ramp, g=gl(x, y) * 1.05, doblez=-0.8, rizo=0.1)
    for x, y, ang, L, ramp in [(50, 81.5, 0.4, 12, HOJAS_R[2]), (62, 83, 0.02, 14, HOJAS_R[1]), (75, 82, -0.35, 13, HOJAS_R[0])]:   # labio de abajo
        hoja_seca(C, x, y, ang, L, 3.2, ramp, g=gl(x, y) * 0.9, doblez=0.8, rizo=0.1)
    for x, y in [(6, 60), (120, 62), (16, 42), (112, 38)]:                          # hojitas sueltas que vuelan
        hoja_seca(C, x, y, rnd.uniform(0, 6), 9, 3, rnd.choice(HOJAS_R), g=gl(x, y) * 1.1, doblez=rnd.uniform(-1, 1))
    return C


ROJO = tonos(["#ff9a88", "#e0584c", "#b8382e", "#862420", "#561418", "#300a10"], 9)
AZUL = tonos(["#9ab4e8", "#6e88c0", "#4a5f94", "#33426c", "#222c4a", "#141a30"], 8)
ORO = tonos(["#fff8c8", "#ffe066", "#f0b424", "#c48412", "#86520c", "#4a2a06"], 8)
NEGRO_B = tonos(["#8c8ca8", "#4c4c64", "#2a2a3a", "#16161e", "#0a0a10"], 8)
MADERA_P = tonos(["#ffe8c8", "#f0c8a0", "#d8a478", "#b07a54", "#7a4e34"], 7)


def I_toro(C, cx, cy, rx, ry, g, **k):
    """Anilla (toro) vista de frente: máscara y luz de un tubo doblado en elipse."""
    ux, uy = (C.xx - cx) / rx, (C.yy - cy) / ry; dd = np.sqrt(ux * ux + uy * uy) + 1e-9
    t = np.clip((dd - 1) / g, -1, 1)
    return np.abs(dd - 1) <= g, C._I(ux / dd * t, uy / dd * t, np.sqrt(1 - t * t), **k)


def veta(C, m, x0, ramp, rnd, n=3, amp=0.8):
    """Veta de madera: líneas finas que ondulan a lo largo de la pieza, más oscuras, con un hilo claro al lado."""
    for k in range(n):
        xb = x0 + (k - (n - 1) / 2) * 1.6 + rnd.uniform(-0.3, 0.3); f = rnd.uniform(0.15, 0.3); ph = rnd.uniform(0, 6)
        for y in range(C.h):
            x = xb + amp * math.sin(y * f + ph)
            if m[y, int(round(x))] and (y + k) % 9 != 0:
                C.px([(x, y)], ramp[-3])
                if m[y, int(round(x)) - 1] and y % 3 == 0: C.px([(x - 1, y)], ramp[1])


CUERO_B = tonos(["#fffaf0", "#ece4d4", "#cdc2ac", "#a89a84", "#7e705e", "#524638"], 8)   # cuero blanqueado de la bandolera
CUERO_N = tonos(["#6e6470", "#463e4a", "#2c2630", "#1c181e", "#0e0c10"], 8)              # cuero negro del cinturón


def correa(C, pts, r, ramp, base_I, rnd, perfil):
    """Correa de cuero que sigue el cuerpo: costura a los dos lados y bordes gastados."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r * 1.8, spec=0.15)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    I = np.clip(I * 0.45 + base_I * 0.6, 0, 1)
    C.pieza(m, C.color(I, ramp, dither=0.25), perfil=perfil)
    for a, b in zip(pts, pts[1:]):                                              # costuras: puntadas a cada lado
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        for k in range(int(L / 2)):
            t = (k * 2 + 1) / L; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            for s_ in (-1, 1):
                q = (x + nx * s_ * (r - 1.1), y + ny * s_ * (r - 1.1))
                if m[int(q[1]), int(q[0])]: C.px([q], ramp[-3] if s_ > 0 else ramp[-4])
    borde = m & ~ndimage.binary_erosion(m)
    ys, xs = np.nonzero(borde)
    for i in rnd.sample(range(len(xs)), len(xs) // 6):                          # cantos gastados
        C.px([(xs[i], ys[i])], ramp[1] if ys[i] < np.mean(ys) else ramp[-2])
    return m


# ---------------------------------------------------------------- T04 soldadito de cuerda (112x128)
def soldadito():
    C = Comp(112, 128); rnd = random.Random(4)
    # llave de cuerda: el vástago sale de la espalda (tapado por la cabeza y el hombro) por un collarín de latón
    ya = lambda x: 45 + (x - 50) * 0.188                                       # eje del vástago, que sube un poco hacia fuera
    tallo = C.capsula((50, ya(50)), (15, ya(15)), 2.2)
    It = C.I_cil((50, ya(50)), (15, ya(15)), 2.2, spec=0.7, brillo=14)
    C.pieza(tallo, C.color(np.clip(It * 1.05, 0, 1), ORO, dither=0.15), perfil=ORO[7])
    C.trazo([(18, ya(18) - 1.2), (34, ya(34) - 1.2)], "#fffbe8", solo=tallo)                # especular a lo largo del cilindro
    C.trazo([(18, ya(18) + 1.4), (34, ya(34) + 1.4)], ORO[5], solo=tallo)                  # luz rebotada abajo, más apagada
    col_m = C.elipse(37.2, ya(37.2), 1.7, 3.8, rot=0.19)                                   # collarín: un aro asentado en la espalda
    C.pieza(col_m, C.color(C.I_esfera(36.6, ya(37.2) - 1.2, 2.2, 4.2, spec=0.8, brillo=16), ORO, dither=0), perfil=ORO[7])
    C.oscurece(tallo & (C.xx > 34.4) & (C.xx < 36) , 0.7)                                  # sombra del collarín sobre el vástago
    for cy in (ya(9) - 6, ya(9) + 6):                                                       # anillas: tubo de latón doblado
        am, aI = I_toro(C, 9, cy, 5.2, 4.6, 0.42, spec=0.8, brillo=18)
        C.pieza(am, C.color(aI, ORO, dither=0.15), perfil=ORO[7])
        C.px([(6, cy - 3.4), (7, cy - 3.8)], "#fffbe8")
    cas = C.capsula((16.5, ya(16)), (12.5, ya(13)), 3.2)                                     # casquillo que une las anillas al vástago
    C.pieza(cas, C.color(C.I_cil_h(ya(14), 3.2, spec=0.9, brillo=20), ORO), perfil=ORO[7])
    C.px([(13, ya(13) - 2.2), (14, ya(14) - 2.2)], "#fffbe8")
    # engranaje del mecanismo: asoma por la espalda, por encima del hombro derecho (la cabeza y la charretera lo tapan)
    gx, gy, R0, R1, N = 73.4, 38.6, 6.2, 8.0, 12
    ang = np.arctan2(C.yy - gy, C.xx - gx); rr = np.hypot(C.xx - gx, C.yy - gy)
    diente = np.clip(np.cos(N * (ang - 0.1)) * 2.2 + 0.3, -1, 1) * 0.5 + 0.5                    # dientes iguales, de flancos rectos y cabeza plana
    g = rr <= R0 + (R1 - R0) * diente
    for k in range(5):                                                                            # agujeros de aligerar, entre los radios
        g &= ~C.elipse(gx + 4.1 * math.cos(k * 2 * math.pi / 5 - 0.4), gy + 4.1 * math.sin(k * 2 * math.pi / 5 - 0.4), 1.15, 1.15)
    cara = np.clip(0.62 - 0.22 * ((C.xx - gx) + (C.yy - gy)) / R1, 0, 1)                          # la cara plana del engranaje, con su degradado
    Ig = np.clip(cara * 0.7 + C.I_borde(g, R=1.2, spec=0.5) * 0.4, 0, 1)
    C.pieza(g, C.color(Ig, ORO, dither=0), perfil=ORO[7])
    for k in range(5):                                                                            # el labio de abajo a la derecha de cada agujero, iluminado
        hx, hy = gx + 4.1 * math.cos(k * 2 * math.pi / 5 - 0.4), gy + 4.1 * math.sin(k * 2 * math.pi / 5 - 0.4)
        C.px([(hx + 1, hy + 1.4)], ORO[1])
    C.pieza(C.elipse(gx, gy, 2.8, 2.8), C.color(C.I_esfera(gx - 0.8, gy - 0.8, 3, 3, spec=0.8), ORO, dither=0), perfil=ORO[7])   # cubo
    C.pieza(g & (rr > R0 - 1.2) & (rr < R0 - 0.2) & (np.abs(ang + 2.3) < 0.9), plano_color(C, ORO[1]))                         # luz en la llanta
    C.pieza(C.elipse(gx, gy, 1.1, 1.1), C.color(C.I_esfera(gx - 0.3, gy - 0.3, 1.2, 1.2, spec=0.9), HIERRO, dither=0), perfil=HIERRO[9])   # eje de hierro
    C.px([(gx - 4.2, gy - 5.6), (gx - 5, gy - 4.8)], "#fffbe8")                                   # brillo del latón
    # piernas: pantalón azul con franja roja, botas negras brillantes
    for x in (46, 66):
        pm = C.capsula((x, 84), (x, 108), 7, 6.4)
        C.pieza(pm, C.color(C.I_cil((x, 84), (x, 108), 7, spec=0.15), AZUL), perfil=AZUL[7])
        fr = C.capsula((x + 4.2, 86), (x + 4.4, 106), 1.0)                                      # franja roja del pantalón, con su volumen
        C.pieza(fr & pm, C.color(C.I_cil((x + 4.2, 86), (x + 4.4, 106), 1.0, spec=0.2), ROJO, dither=0))
    for x, dd in ((46, -1), (66, 1)):
        # bota de charol: caña, empeine que mira hacia delante (la puntera, un poco hacia fuera) y suela
        cana = C.capsula((x, 106), (x, 117), 7.0, 7.3)
        pie = C.elipse(x + dd * 1.4, 121.2, 7.8, 4.4)
        bota = cana | pie
        Ib = np.clip(np.maximum(C.I_cil((x, 106), (x, 117), 7.3, spec=0.9, brillo=18) * (C.yy < 119), C.I_esfera(x + dd * 1.4 - 2.6, 119.4, 8.4, 5, spec=0.9, brillo=18) * (C.yy >= 117)), 0, 1)
        C.pieza(bota, C.color(Ib, NEGRO_B, dither=0.25), perfil="#06060a")
        suela = pie & (C.yy > 123.6)
        C.rgb[suela] = rgb("#3a2a24"); C.rgb[suela & (C.yy > 124.6)] = rgb("#1e1612")
        C.trazo([(x + dd * 1.4 - 5, 120), (x + dd * 1.4 - 3, 118.6)], "#d8d8ec", solo=pie)   # brillo del charol en la puntera
        vb = C.elipse(x, 106.4, 7.6, 2.6)                                                     # vuelta de la caña: un borde con grosor
        C.pieza(vb, C.color(np.clip(C.I_esfera(x - 2, 105.4, 8, 3, spec=0.6) * 1.1, 0, 1), NEGRO_B, dither=0.2), perfil="#06060a")
    # chaqueta roja: cuerpo con volumen y faldón
    chq = C.poly([(38, 44), (74, 44), (78, 88), (34, 88)])
    Icuerpo = C.I_cil_v(56, 22, spec=0.2)
    C.pieza(chq, C.color(np.clip(Icuerpo * 0.75 + C.I_borde(chq) * 0.3, 0, 1), ROJO), perfil=ROJO[8])
    C.trazo([(56, 46), (56, 86)], ROJO[6], solo=chq)
    for y in (52, 60, 68):                                                      # botones dorados a dos filas
        for x in (51, 61):
            C.pieza(C.elipse(x, y, 1.7, 1.7), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.7, 1.7, spec=0.9), ORO, dither=0), perfil=ORO[7])
    # cinturón de cuero negro: rodea el cuerpo (se curva un poco), costura y hebilla de latón
    cpts = [(35, 75.6), (45, 76.8), (56, 77.3), (67, 76.8), (77, 75.6)]
    correa(C, cpts, 2.7, CUERO_N, Icuerpo, rnd, "#06060a")
    heb = C.poly([(51.6, 73.4), (60.4, 73.4), (60.4, 81), (51.6, 81)]) & ~C.poly([(53.8, 75.6), (58.2, 75.6), (58.2, 78.8), (53.8, 78.8)])
    C.pieza(heb, C.color(C.I_borde(heb, R=1.6, spec=0.8), ORO, dither=0), perfil=ORO[7])
    C.pieza(C.capsula((53.4, 77.2), (57.4, 77.2), 0.55), plano_color(C, ORO[4]))   # el hebijón, por encima del cuero
    C.px([(53.6, 76.6)], ORO[1])
    C.px([(52.4, 74.2), (53.4, 74.2)], "#fffbe8")
    # bandolera de cuero blanqueado cruzada: baja del hombro siguiendo la curva del pecho
    bpts = [(39, 46), (47, 53.6), (56, 60.4), (65, 67.4), (74, 75)]
    correa(C, bpts, 2.8, CUERO_B, Icuerpo, rnd, CUERO_B[7])
    # charreteras con flecos
    for d in (-1, 1):
        x0 = 56 + d * 18
        ch = C.elipse(x0, 46, 7, 3.6)
        C.pieza(ch, C.color(C.I_esfera(x0 - 1, 45, 7, 3.6, spec=0.8), ORO), perfil=ORO[7])
        for k in range(-5, 6, 2): C.trazo([(x0 + k, 49), (x0 + k, 53)], ORO[3 if k % 4 else 2])
    # brazos: mangas rojas con vueltas doradas y clavija en el hombro
    for d, (ax, ay), (bx, by) in [(-1, (36, 50), (32, 77)), (1, (76, 50), (83, 70))]:
        C.pieza(C.capsula((ax, ay), (bx, by), 5.6, 5), C.color(C.I_cil((ax, ay), (bx, by), 5.6, spec=0.2), ROJO), perfil=ROJO[8])
        C.pieza(C.elipse(ax, ay, 3, 3), C.color(C.I_esfera(ax - 0.5, ay - 0.5, 3, 3, spec=0.6), MADERA_P, dither=0), perfil=MADERA_P[6])
        C.pieza(C.capsula((bx - (bx - ax) * 0.14, by - (by - ay) * 0.14), (bx, by), 6, 5.6), C.color(C.I_cil((ax, ay), (bx, by), 6, spec=0.6), ORO), perfil=ORO[7])
    # el tallo de la llave sale por detrás del brazo: sombra de contacto donde se mete
    C.oscurece(tallo & (C.xx > 24) & (C.dueno == C.dueno[58, 20]), 0.75)
    # mano izquierda colgando: dorso, cuatro dedos algo doblados y el pulgar por delante (una sola pieza de madera)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    def suma(mm, Ii):
        I[mm] = Ii[mm]; m[mm] = True
    suma(C.elipse(32, 81.6, 4.4, 3.6), C.I_esfera(31, 80.6, 4.6, 4, spec=0.3))
    for k, x in enumerate((29.4, 31.6, 33.8, 35.6)):
        a_, b_ = (x, 83), (x - 0.4 + k * 0.15, 87.4 - abs(k - 1.4) * 0.6)
        suma(C.capsula(a_, b_, 1.25, 1.0), C.I_cil(a_, b_, 1.25, spec=0.35))
    suma(C.capsula((28.4, 80), (27.6, 84.6), 1.5, 1.1), C.I_cil((28.4, 80), (27.6, 84.6), 1.5, spec=0.35))
    C.pieza(m, C.color(I, MADERA_P, dither=0.15), perfil=MADERA_P[6])
    for x in (30.5, 32.7, 34.7): C.trazo([(x, 84), (x, 86.6)], MADERA_P[5], solo=m)
    for x in (29.4, 31.6, 33.8): C.px([(x - 0.5, 82.6)], MADERA_P[0])            # nudillos
    # mano derecha en el fusil: primero la palma (detrás), luego el fusil y por delante los dedos y el pulgar
    C.pieza(C.elipse(86.6, 76, 4.2, 4.6), C.color(C.I_esfera(85.6, 75, 4.4, 4.8, spec=0.3), MADERA_P), perfil=MADERA_P[6])
    MAD_F = tonos(["#e0a868", "#b8783e", "#8e5428", "#68381a", "#40200c"], 9)
    culata = C.poly(curva([(86.4, 92), (91.4, 92), (93.2, 100), (94.6, 110), (93.8, 115), (87.6, 116), (86, 110), (86.6, 100)], 6))
    C.pieza(culata, C.color(np.clip(C.I_borde(culata, R=3, spec=0.35) * 0.7 + C.I_cil_v(89.6, 4.5) * 0.4, 0, 1), MAD_F), perfil=MAD_F[8])
    veta(C, culata, 90, MAD_F, rnd, n=3, amp=0.9)
    C.pieza(C.elipse(91.4, 106, 1.3, 1.7), plano_color(C, MAD_F[7])); C.px([(91, 104.6)], MAD_F[2])   # nudo de la madera
    cant = C.capsula((87.4, 114.8), (93.6, 114.4), 1.2)                         # cantonera de latón
    C.pieza(cant, C.color(C.I_cil_h(114.6, 1.2, spec=0.8), ORO, dither=0), perfil=ORO[7])
    caja = C.capsula((89.4, 92), (89.2, 38), 2.5, 2.3)
    C.pieza(caja, C.color(C.I_cil((89.4, 92), (89.2, 38), 2.5, spec=0.35), MAD_F), perfil=MAD_F[8])
    veta(C, caja, 89.2, MAD_F, rnd, n=2, amp=0.5)
    canon_ = C.capsula((89.6, 40), (89.6, 15), 1.5, 1.4)
    C.pieza(canon_, C.color(C.I_cil((89.6, 40), (89.6, 15), 1.5, spec=0.9, brillo=22), HIERRO), perfil=HIERRO[9])
    C.trazo([(89, 17), (89, 38)], HIERRO[0], solo=canon_)                         # brillo largo del cañón
    for y in (40, 62):                                                          # abrazaderas
        ab = C.capsula((86.6, y), (92.2, y), 1.1)
        C.pieza(ab, C.color(C.I_cil_h(y, 1.1, spec=0.8), ORO, dither=0), perfil=ORO[7])
    cub = C.capsula((89.6, 17), (89.6, 13.6), 2)                                # cubo de la bayoneta y su hoja
    C.pieza(cub, C.color(C.I_cil((89.6, 17), (89.6, 13.6), 2, spec=0.8), HIERRO), perfil=HIERRO[9])
    hoja_ = C.poly(curva([(88.4, 14), (91, 14), (90.8, 8), (90, 2.6), (89.4, 1.6), (88.8, 6)], 6))
    C.pieza(hoja_, C.color(np.where(C.xx < 89.8, 0.85, 0.45) + 0.0 * C.xx, HIERRO, dither=0), perfil=HIERRO[9])
    C.trazo([(89.6, 13), (89.6, 4)], HIERRO[5], solo=hoja_); C.px([(88.8, 9), (88.8, 10)], "#ffffff")
    # llave de disparo: pletina de hierro con el martillo y el guardamonte, a la altura de la mano
    pl = C.poly(curva([(87, 82.6), (92.6, 82.2), (93.4, 86), (92.6, 89.4), (87.4, 89.8)], 5))
    C.pieza(pl, C.color(C.I_borde(pl, R=1.6, spec=0.8), HIERRO, dither=0.1), perfil=HIERRO[9])
    mart = C.capsula((92.6, 85), (95, 81.6), 1.1, 0.8)
    C.pieza(mart, C.color(C.I_cil((92.6, 85), (95, 81.6), 1.1, spec=0.8), HIERRO, dither=0), perfil=HIERRO[9])
    for x, y in ((88.6, 84.4), (88.6, 88)): C.pieza(C.elipse(x, y, 0.9, 0.9), C.color(C.I_esfera(x - 0.3, y - 0.3, 0.9, 0.9, spec=0.8), HIERRO, dither=0))
    gm, gI = I_toro(C, 86.4, 92.4, 2.4, 2.2, 0.4, spec=0.7)
    C.pieza(gm & (C.xx < 88.6), C.color(gI, ORO, dither=0), perfil=ORO[7])
    # el puño: los dedos rodean la caja por delante, en diagonal, cada uno con su nudillo que asoma por la derecha;
    # el pulgar cierra por encima de ellos. Debajo, la sombra del puño sobre la madera.
    C.oscurece(caja & (C.yy > 82) & (C.yy < 85.6), 0.62)
    C.oscurece(caja & (C.yy >= 85.6) & (C.yy < 87.2), 0.82)
    fm = np.zeros((C.h, C.w), bool); fI = np.zeros((C.h, C.w)); fid = np.full((C.h, C.w), -1)
    dedos_f = [(72.8, 8.0, 1.7), (75.9, 8.2, 1.75), (79.0, 7.8, 1.65), (81.8, 6.6, 1.4)]          # índice … meñique
    nud_f = []
    for k, (y, L, r) in enumerate(dedos_f):
        a_, b_ = (84.8, y), (84.8 + L, y + 1.3)
        mm = C.capsula(a_, b_, r, r * 0.95)
        t = np.clip((C.yy - (y + (C.xx - 84.8) * 1.3 / L)) / r, -1, 1)                          # cada dedo es un rollo: luz arriba, sombra abajo
        Ii = C._I(np.zeros_like(t) - 0.25, t, np.sqrt(1 - t * t), spec=0.3)
        nuevo = mm & (fid < 0); fI[nuevo] = Ii[nuevo]; fid[nuevo] = k; fm |= mm
        kn = (b_[0] - 0.3, b_[1] - 0.1); nud_f.append((kn, r))
        e = C.elipse(kn[0], kn[1], r * 1.08, r * 1.02)                                            # el nudillo, una bola que sobresale
        fI[e] = C.I_esfera(kn[0] - 0.7, kn[1] - 0.8, r * 1.2, r * 1.1, spec=0.5)[e]; fid[e] = k; fm |= e
    C.pieza(fm, C.color(np.clip(fI, 0, 1), MADERA_P, dither=0.1), perfil=MADERA_P[6])
    abajo = np.roll(fid, -1, axis=0)
    C.rgb[fm & (fid >= 0) & (abajo >= 0) & (abajo != fid) & (C.xx > 86.5)] = rgb(MADERA_P[5])   # pliegue entre dedo y dedo
    for (kn, r) in nud_f: C.px([(kn[0] - 0.6, kn[1] - r * 0.7)], MADERA_P[0])
    pul = [(84.2, 71), (87.6, 72.2), (90.6, 74.8)]
    pm_, pc_ = miembro(C, [(pul[0], pul[1], 1.95, 1.7), (pul[1], pul[2], 1.7, 1.25)], MADERA_P, spec=0.4)
    C.pieza(pm_, pc_, perfil=MADERA_P[6])
    C.pieza(C.elipse(90.4, 74.5, 1.1, 0.9, rot=0.7), C.color(C.I_esfera(90, 74.1, 1.2, 1, spec=0.7) * 0.4 + 0.6, tonos(["#fff4ea", "#f0d4c0", "#c8a088"], 4), dither=0))   # uña del pulgar
    C.trazo([(85, 69.8), (88.2, 71)], MADERA_P[0], solo=pm_)                                     # luz a lo largo del pulgar
    # cabeza de madera pintada: veta suave, ojos pintados, bigote, carrillos y barboquejo dorado
    cab = C.capsula((56, 32), (56, 42), 9.6)
    C.pieza(cab, C.color(C.I_cil_v(54, 10, spec=0.5), MADERA_P), perfil=MADERA_P[6])
    for y in range(28, 44, 3): C.trazo([(48, y), (52, y + 1)], MADERA_P[3], solo=cab)
    OJO_B = tonos(["#ffffff", "#ecebf4", "#c8c4d4"], 4)
    for d, x0 in ((-1, 52), (1, 60)):
        C.oscurece(C.elipse(x0, 35.8, 3.6, 3.0) & cab, 0.88)                    # cuenca apenas tallada
        gl = C.elipse(x0, 36.2, 2.7, 2.0)
        C.pieza(gl, C.color(C.I_esfera(x0 - 0.8, 35.4, 3, 2.4) * 0.45 + 0.55, OJO_B, dither=0))
        ix, iy = x0 + d * 0.3, 36.4                                              # iris pintado: claro arriba a la izquierda, oscuro abajo
        di = np.hypot(C.xx - ix + 0.4, C.yy - iy + 0.4)
        col = np.zeros((C.h, C.w, 3), np.uint8); col[...] = rgb("#7ab8f0"); col[di > 0.9] = rgb("#3a76c4"); col[di > 1.6] = rgb("#1e3f80")
        C.pieza(C.elipse(ix, iy, 1.75, 1.75) & gl, col)
        C.px([(ix, iy)], "#0a0a16"); C.px([(ix + 0.5, iy + 0.5)], "#0a0a16")    # pupila
        C.px([(ix - 0.8, iy - 0.8)], "#ffffff")                                  # brillo
        lid = C.capsula((x0 - 2.8, 35.2 + d * 0.1), (x0 + 2.8, 34.8 - d * 0.1), 0.75)   # párpado pintado, con grosor
        C.pieza(lid, C.color(C.I_cil((x0 - 2.8, 35.2), (x0 + 2.8, 34.8), 0.9, spec=0.4), tonos(["#8a5a3a", "#5a3420", "#3a2012"], 4), dither=0))
        bx0, bx1 = (x0 - 3 * d * -1, 31.6 + (0.9 if d < 0 else 0)), (x0 + 3 * d * -1, 31.6 + (0.9 if d > 0 else 0))
        ceja = C.capsula((x0 - 2.8, 32.2 + (1.0 if d > 0 else 0)), (x0 + 2.8, 32.2 + (1.0 if d < 0 else 0)), 0.95, 0.75)   # ceja fruncida hacia el centro
        C.pieza(ceja, C.color(C.I_cil((x0 - 2.8, 32.2), (x0 + 2.8, 32.2), 1.1, spec=0.4), tonos(["#a0704a", "#6a4428", "#3e2614", "#24140a"], 5), dither=0), perfil="#24140a")
        C.tinte(C.elipse(x0 - 0.6, 41, 2.6, 1.6) & cab, "#e07070", 0.35)           # colorete pintado en los carrillos
    # bigote de mechones: cada uno nace bajo la nariz y se curva hacia fuera, con luz arriba a la izquierda
    BIG = tonos(["#c89a6a", "#9a6a40", "#6e4628", "#4a2c16", "#2a180a"], 8)
    for d in (-1, 1):
        for (ax, ay, bx, by, r0, r1) in [(56 + d * 0.5, 41.4, 56 + d * 4.6, 42.4, 1.05, 0.55), (56 + d * 0.6, 42.2, 56 + d * 3.8, 43.4, 0.85, 0.45), (56 + d * 4.2, 42.4, 56 + d * 5.6, 41.4, 0.6, 0.35)]:
            mm = C.capsula((ax, ay), (bx, by), r0, r1)
            C.pieza(mm, C.color(np.clip(C.I_cil((ax, ay), (bx, by), r0 * 1.2, spec=0.35) * 1.1, 0, 1), BIG, dither=0), perfil=BIG[7])
    C.px([(53.8, 41.4), (54.8, 41.0)], BIG[0])
    C.trazo([(54, 45.6), (58, 45.6)], "#a04a3a"); C.trazo([(54.6, 46.4), (57.4, 46.4)], "#d88a78")   # boca pintada, con el labio de abajo claro
    # barboquejo: escamas de latón que siguen la mandíbula, con grosor y brillo
    bq = [(47.4, 32.6), (47.6, 37.4), (49.2, 43), (52.4, 47.4), (56, 49), (59.6, 47.4), (62.8, 43), (64.4, 37.4), (64.6, 32.6)]
    bm = np.zeros((C.h, C.w), bool); bI = np.zeros((C.h, C.w))
    for a_, b_ in zip(bq, bq[1:]):
        mm = C.capsula(a_, b_, 0.9); Ii = C.I_cil(a_, b_, 0.9, spec=0.7, brillo=14)
        bI[mm & ~bm] = Ii[mm & ~bm]; bm |= mm
    bm &= cab
    C.pieza(bm, C.color(bI, ORO, dither=0), perfil=ORO[7])
    for a_, b_ in zip(bq[1:-2], bq[2:-1]):                                        # junta entre escama y escama
        C.px([((a_[0] + b_[0]) / 2 + 0.5, (a_[1] + b_[1]) / 2 + 0.5)], ORO[6])
    for (x, y) in bq[1:-1:2]: C.px([(x - 0.4, y - 0.6)], "#fffbe8")
    # chacó de fieltro: tronco de cono algo más ancho arriba, rampa larga de un lado a otro y textura de fieltro
    FIEL = tonos(["#9c98bc", "#6e6a90", "#4a4668", "#322f4a", "#211f33", "#141322", "#0b0a14"], 10)
    shako = C.poly(curva([(45.4, 30.4), (44.6, 20), (43.6, 9.4), (46, 7.4), (56, 6.6), (66, 7.4), (68.4, 9.4), (67.4, 20), (66.6, 30.4), (56, 31)], 6))
    semi = np.interp(C.yy, [7, 31], [12.4, 10.6])
    t = np.clip((C.xx - 55.6) / semi, -1, 1)
    rs_ = np.random.RandomState(44)
    fieltro = (ndimage.gaussian_filter(rs_.rand(C.h, C.w), 0.6) - 0.5) * 0.12
    Ish = 0.6 - 0.36 * t - 0.14 * t * t + 0.16 * np.exp(-((t + 0.52) / 0.16) ** 2) + 0.07 * np.exp(-((t - 0.86) / 0.1) ** 2) + fieltro
    C.pieza(shako, C.color(np.clip(Ish, 0, 1), FIEL, dither=0.35), perfil="#06060a")
    # galones de cordón dorado arriba y abajo: banda con grosor, luz arriba y el trenzado en diagonal
    for (yc, h_) in ((10.2, 1.5), (27.4, 1.3)):
        yy_ = yc + 0.8 * np.sqrt(np.clip(1 - ((C.xx - 56) / 12.6) ** 2, 0, 1))
        gm = shako & (np.abs(C.yy - yy_) <= h_)
        tt = np.clip((C.yy - yy_) / h_, -1, 1)
        gI = C._I(np.clip((C.xx - 56) / 13, -1, 1) * 0.6, tt, np.sqrt(1 - tt * tt) + 0.2, spec=0.6)
        C.pieza(gm, C.color(gI, ORO, dither=0), perfil=ORO[7])
        tr = gm & (((C.xx.astype(int) + C.yy.astype(int)) % 4) == 0) & (C.yy > yy_)
        C.rgb[tr] = rgb(ORO[5])
    # visera de charol: media luna con canto, reflejo largo arriba a la izquierda y el borde de abajo más claro
    vis = (C.elipse(56, 30.2, 13.4, 3.6) & (C.yy > 30.2)) | (C.elipse(56, 30.6, 11.2, 1.2))
    v_ = np.clip((C.yy - 30.2) / 3.6, 0, 1); tv = np.clip((C.xx - 56) / 13.4, -1, 1)
    Iv = 0.22 - 0.1 * tv + 0.55 * np.exp(-((v_ - 0.32) / 0.16) ** 2) * np.clip(0.6 - tv, 0, 1) + 0.25 * np.exp(-((v_ - 0.9) / 0.12) ** 2)
    C.pieza(vis, C.color(np.clip(Iv, 0, 1), NEGRO_B, dither=0.15), perfil="#06060a")
    C.oscurece(cab & (C.yy > 33) & (C.yy < 35) & ~ndimage.binary_dilation(vis, iterations=1), 0.9)
    placa = C.poly(curva([(56, 12.4), (60.6, 16), (59.2, 23.4), (56, 25), (52.8, 23.4), (51.4, 16)], 5))
    C.pieza(placa, C.color(C.I_borde(placa, spec=0.9), ORO), perfil=ORO[7])
    C.pieza(C.elipse(56, 18, 1.8, 1.8), C.color(C.I_esfera(55.5, 17.5, 1.8, 1.8, spec=0.8), ROJO, dither=0))
    pom = C.elipse(56, 5, 4.4, 4.2)
    C.pieza(pom, C.color(C.I_esfera(55, 4, 4.4, 4.2, spec=0.2), ROJO), perfil=ROJO[8])
    for k in range(10): C.px([(56 + rnd.uniform(-3, 3), 5 + rnd.uniform(-3, 3))], rnd.choice([ROJO[1], ROJO[4]]))
    return C


# ---------------------------------------------------------------- T08 murciélago de escarcha (128x96)
PIEL_M = tonos(["#b0a2cc", "#8474a6", "#5e507e", "#41365c", "#2a2240", "#181328", "#0c0a16"], 10)
MEMB_H = tonos(["#f0faff", "#bfe6fb", "#8cc6ee", "#5f9ad4", "#4472b4", "#344f8e", "#26346a", "#1a2048"], 10)   # membrana helada, translúcida
HIELO = tonos(["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"], 8)
OREJA_IN = tonos(["#b88aa8", "#8a5a80", "#603c5e", "#3e2440", "#24142a"], 7)


def bezier(p, n=10):
    """Curva de Bézier (cuadrática o cúbica) muestreada en n+1 puntos."""
    out = []
    for k in range(n + 1):
        t = k / n
        if len(p) == 3: out.append(tuple((1 - t) ** 2 * p[0][j] + 2 * (1 - t) * t * p[1][j] + t * t * p[2][j] for j in (0, 1)))
        else: out.append(tuple((1 - t) ** 3 * p[0][j] + 3 * (1 - t) ** 2 * t * p[1][j] + 3 * (1 - t) * t * t * p[2][j] + t ** 3 * p[3][j] for j in (0, 1)))
    return out


def carambano(C, x, y, L, w, rnd):
    """Carámbano: se afina hasta una punta fina, con algún abultamiento; núcleo claro y reflejo azul en el lado de la sombra."""
    b1, b2 = rnd.uniform(-0.25, 0.25), rnd.uniform(-0.3, 0.3)
    pts = [(x - w, y), (x - w * (0.8 + b1), y + L * 0.3), (x - w * 0.42, y + L * 0.62), (x - 0.15 + b2, y + L),
           (x + w * 0.38, y + L * 0.6), (x + w * (0.75 - b1), y + L * 0.28), (x + w, y)]
    m = C.poly(curva(pts, 6))
    if not m.any(): return
    I = np.clip(C.I_cil_v(x - 0.3, w * 1.05, spec=0.9, brillo=16) * 0.8 + 0.25, 0, 1)
    C.pieza(m, C.color(I, HIELO, dither=0.15), perfil=HIELO[7])
    C.trazo([(x - w * 0.35, y + 1), (x - w * 0.2, y + L * 0.55)], HIELO[0], solo=m)            # núcleo claro
    C.trazo([(x + w * 0.6, y + 1), (x + w * 0.3, y + L * 0.5)], HIELO[4], solo=m)              # reflejo azul


def cristal(C, x, y, ang, L, w):
    """Esquirla de hielo: dos caras, la de la luz clara y la otra en azul hondo, con un filo blanco."""
    ca, sa = math.cos(ang), math.sin(ang); px_, py_ = -sa * w, ca * w
    tip = (x + ca * L, y + sa * L); mid = (x + ca * L * 0.35, y + sa * L * 0.35)
    A = C.poly([(x, y), (mid[0] + px_, mid[1] + py_), tip, (mid[0] - px_, mid[1] - py_)])
    if not A.any(): return
    lado = (C.xx - x) * (-sa) + (C.yy - y) * ca                                    # de qué lado del eje cae cada píxel
    luz = (-sa * LUZ[0] + ca * LUZ[1]) < 0                                          # la cara que mira a la luz
    clara = (lado < 0) if luz else (lado >= 0)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    col[...] = rgb(HIELO[4]); col[clara] = rgb(HIELO[1])
    col[clara & (np.abs(lado) < 0.8)] = rgb(HIELO[0])
    C.pieza(A, col, perfil=HIELO[7])
    C.px([(tip[0] - ca * 0.6, tip[1] - sa * 0.6)], "#ffffff")


def ala(C, d, rnd):
    X = lambda v: 64 + d * v
    S, E, W = (X(7), 49), (X(23), 40.5), (X(36), 23.5)
    tips = [(X(61), 13), (X(62.5), 36), (X(53), 54), (X(38), 60.5)]
    B = (X(8), 60)
    mids = []
    for t_ in tips:                                                              # la articulación de cada dedo, algo doblada
        mx, my = W[0] + (t_[0] - W[0]) * 0.52, W[1] + (t_[1] - W[1]) * 0.52
        L = math.hypot(t_[0] - W[0], t_[1] - W[1]); nx, ny = -(t_[1] - W[1]) / L, (t_[0] - W[0]) / L
        s_ = 1.6 * d
        mids.append((mx + nx * s_, my + ny * s_))
    # membrana: festones curvos entre las puntas de los dedos
    borde = [S, E, W, mids[0], tips[0]]
    for a, b in zip(tips, tips[1:] + [B]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        q = (mx + (W[0] - mx) * 0.3, my + (W[1] - my) * 0.3)
        borde += bezier([a, q, b], 8)[1:]
    memb = C.poly(borde)
    dt = ndimage.distance_transform_edt(memb)
    fino = np.clip(1 - dt / 7, 0, 1)                                              # cerca del borde la membrana es fina y deja pasar la luz
    # cada paño entre dos dedos se abomba como una vela
    panos = np.zeros(memb.shape); 
    huesos_l = [(W, mids[k], tips[k]) for k in range(4)]
    for k in range(3):
        pano = C.poly([W, mids[k], tips[k], tips[k + 1], mids[k + 1]]) & memb
        panos[pano] = C.I_borde(pano, R=6, spec=0.1)[pano]
    resto = memb & (panos == 0)
    panos[resto] = C.I_borde(resto, R=6, spec=0.1)[resto]
    I = np.clip(0.22 + 0.34 * panos + 0.5 * fino ** 1.3, 0, 1)
    C.pieza(memb, C.color(I, MEMB_H, dither=0.35), perfil=MEMB_H[8])
    # escarcha: la membrana se hiela hacia fuera, en motas claras y brillos
    lejos = np.clip((np.abs(C.xx - 64) - 30) / 30, 0, 1)
    rs = np.random.RandomState(8 + d)
    helada = memb & (ndimage.gaussian_filter(rs.rand(96, 128), 1.0) > 0.62 - lejos * 0.14)
    C.tinte(helada, "#e8f8ff", 0.4)
    for _ in range(14):
        ys, xs = np.nonzero(memb & (lejos > 0.3)); i = rs.randint(len(xs)); C.px([(xs[i], ys[i])], "#ffffff")
    # venas finas que nacen de los huesos y se ramifican hacia el borde de la membrana
    rv = random.Random(40 + d)
    def vena(x, y, ang, L, nivel):
        pts = [(x, y)]
        for k in range(int(L / 1.3)):
            ang += rv.uniform(-0.3, 0.3); x += math.cos(ang) * 1.3; y += math.sin(ang) * 1.3; pts.append((x, y))
        C.trazo(pts, MEMB_H[7] if nivel == 0 else MEMB_H[6], solo=memb)
        if nivel == 0: C.trazo([(px_ - 0.7, py_ - 0.7) for px_, py_ in pts[1:-1]], MEMB_H[1], solo=memb)   # la vena abulta: luz arriba
        if nivel < 1:
            for sg in (-1, 1): vena(x, y, ang + sg * rv.uniform(0.4, 0.7), L * 0.5, nivel + 1)
    for k in range(4):
        for t0 in (0.3, 0.62):
            a = (mids[k][0] + (tips[k][0] - mids[k][0]) * t0, mids[k][1] + (tips[k][1] - mids[k][1]) * t0) if t0 > 0.5 else \
                (W[0] + (mids[k][0] - W[0]) * (t0 + 0.4), W[1] + (mids[k][1] - W[1]) * (t0 + 0.4))
            dirb = math.atan2(tips[k][1] - W[1], tips[k][0] - W[0])
            vena(a[0], a[1], dirb + d * rv.uniform(0.7, 1.0), rv.uniform(6, 9), 0)                 # hacia el borde de abajo
    for t0 in (0.35, 0.7):                                                                           # y desde el brazo hacia el cuerpo
        a = (S[0] + (E[0] - S[0]) * t0, S[1] + (E[1] - S[1]) * t0 + 2)
        vena(a[0], a[1], math.pi / 2 + d * 0.35, rv.uniform(6, 8), 0)
    # huesos del brazo y de los dedos: cilindros con su cara clara arriba y un nudillo en cada articulación
    HUESO = tonos(["#d6cce8", "#a898c4", "#7c6c9c", "#574a74", "#3a3052", "#241c36"], 10)
    hm = np.zeros(memb.shape, bool); hI = np.zeros(memb.shape)
    def hueso(a, b, r0, r1):
        mm = C.capsula(a, b, r0, r1); Ii = C.I_cil(a, b, max(r0, r1), spec=0.4, brillo=10)
        nuevo = mm & ~hm; hI[nuevo] = Ii[nuevo]; hI[mm & hm] = np.maximum(hI[mm & hm], Ii[mm & hm]); hm[mm] = True
    hueso(S, E, 3.0, 2.4); hueso(E, W, 2.4, 1.9)
    juntas = [(E, 3.1), (W, 2.8)]
    for k in range(4):
        hueso(W, mids[k], 1.65, 1.35)
        q = (mids[k][0] + (tips[k][0] - mids[k][0]) * 0.55, mids[k][1] + (tips[k][1] - mids[k][1]) * 0.55)
        hueso(mids[k], q, 1.3, 1.05); hueso(q, tips[k], 1.0, 0.6)
        juntas += [(mids[k], 2.2), (q, 1.55)]
    for (cx, cy), r in juntas:
        e = C.elipse(cx, cy, r, r * 0.92); hI[e] = np.maximum(hI[e], C.I_esfera(cx - 0.5, cy - 0.6, r * 1.1, r, spec=0.5)[e]); hm |= e
    C.pieza(hm, C.color(np.clip(hI * 1.05, 0, 1), HUESO, dither=0.15), perfil=HUESO[8])
    for (cx, cy), r in juntas: C.px([(cx - r * 0.4, cy - r * 0.6)], HUESO[0])                     # brillo en cada nudillo
    cl0, cl1 = (W[0] + d * 0.6, W[1] - 1.6), (W[0] + d * 1.2, W[1] - 5.6)           # garra del pulgar, curva
    C.pieza(C.capsula(cl0, cl1, 1.1, 0.4), C.color(C.I_cil(cl0, cl1, 1.1, spec=0.6), tonos(["#f0e8dc", "#c8bcae", "#8a7e72"], 4), dither=0), perfil="#3a3240")
    C.px([(cl1[0] - d * 0.8, cl1[1] + 0.6)], "#c8bcae")
    for (cx, cy) in [E, W] + mids[:2]: C.px([(cx - 0.2, cy - 1.6)], "#e8f8ff")        # escarcha en los nudillos
    # cristales de hielo sobre el borde de ataque, de tamaños y ángulos distintos
    for t0, L, w, da in [(0.25, 5, 1.4, -0.5), (0.55, 8, 2.0, -0.15), (0.8, 4, 1.1, 0.35)]:
        x, y = E[0] + (W[0] - E[0]) * t0, E[1] + (W[1] - E[1]) * t0 - 1.4
        cristal(C, x, y, -math.pi / 2 + d * (0.35 + da), L, w)
    for t0, L, w, da in [(0.3, 6, 1.6, 0.1), (0.62, 9, 2.2, -0.25), (0.86, 4.5, 1.2, 0.5)]:
        x, y = W[0] + (tips[0][0] - W[0]) * t0, W[1] + (tips[0][1] - W[1]) * t0 - 1
        cristal(C, x, y, -math.pi / 2 + d * (0.55 + da), L, w)
    cristal(C, mids[1][0] + d, mids[1][1], d * 0.1, 4, 1.1)
    # carámbanos que cuelgan de las puntas de los dedos y del fondo de los festones
    for (x, y), L, w in [(tips[1], 9, 1.9), (tips[2], 12, 2.2), (tips[3], 7, 1.6)]:
        carambano(C, x, y - 1, L, w, rnd)
    for a, b, L, w in [(tips[0], tips[1], 6, 1.5), (tips[1], tips[2], 8, 1.8), (tips[2], tips[3], 5, 1.4)]:
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        q = (mx + (W[0] - mx) * 0.3, my + (W[1] - my) * 0.3)
        x, y = bezier([a, q, b], 8)[5 if d > 0 else 3]
        carambano(C, x, y - 1.2, L, w, rnd)


def pelaje(C, m_tope, mechones, I_global, ramp, perfil):
    """Pelaje hecho de mechones (pintados de abajo arriba para que cada fila tape la de debajo) con la luz del conjunto."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for (x, y, ang, L, w) in mechones:
        tip = (x + math.cos(ang) * L, y + math.sin(ang) * L)
        mm = C.capsula((x, y), tip, w, 0.5)
        if m_tope is not None: mm &= m_tope
        I[mm] = np.clip(C.I_cil((x, y), tip, w, spec=0.2) * 0.35 + I_global * 0.8, 0, 1)[mm]
        m |= mm
    C.pieza(m, C.color(I, ramp, dither=0.2), perfil=perfil)
    return m


def murcielago():
    C = Comp(128, 96); rnd = random.Random(8)
    for d in (-1, 1): ala(C, d, rnd)
    # patas cortas: muslo tapado por el cuerpo, rodilla hacia fuera, tobillo y garras curvas que se cierran
    UNA = tonos(["#f4ece0", "#c4b8aa", "#8e8478", "#5e5664", "#2e2834"], 7)
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        pm, pc = miembro(C, [((X(4), 56), (X(10.5), 63.5), 3.2, 2.3), ((X(10.5), 63.5), (X(9), 70), 2.1, 1.5)], PIEL_M, spec=0.3)
        C.pieza(pm, pc, perfil=PIEL_M[8])
        C.px([(X(10.5) - 1, 62.4)], PIEL_M[1])                                    # la rodilla coge luz
        C.pieza(C.elipse(X(9), 70.6, 2.4, 1.6), C.color(C.I_esfera(X(8.4), 70, 2.4, 1.6, spec=0.4), PIEL_M, dither=0), perfil=PIEL_M[8])
        for k in (1, 0, -1):                                                     # garras: ganchos curvos con volumen, cerrados como al colgar
            xc = X(9)                                                            # las de fuera se abren y vuelven hacia dentro: un puño de garras
            if k: pts = bezier([(xc + k * 2.0, 71.4), (xc + k * 3.6, 74.4), (xc + k * 2.8, 77.6), (xc + k * 0.9, 77.4)], 7)
            else: pts = bezier([(xc, 71.8), (xc - d * 0.5, 75), (xc + d * 0.4, 77.6), (xc + d * 1.4, 76.6)], 7)
            gm = np.zeros((C.h, C.w), bool); gI = np.zeros((C.h, C.w))
            for i, (a_, b_) in enumerate(zip(pts, pts[1:])):
                r0 = 0.95 - i * 0.1; mm = C.capsula(a_, b_, r0, max(0.3, r0 - 0.1)); gI[mm & ~gm] = C.I_cil(a_, b_, r0 + 0.3, spec=0.7)[mm & ~gm]; gm |= mm
            C.pieza(gm, C.color(np.clip(gI, 0, 1), UNA, dither=0), perfil=UNA[4])
            C.px([(pts[2][0] - 0.5, pts[2][1] - 0.6)], "#ffffff")
    # cuerpo panzudo de pelaje: pecho, barriga que cuelga y bajo vientre; encima, mechones en V en filas,
    # pintados de abajo arriba (cada fila tapa la raíz de la de debajo), con luz arriba a la izquierda
    cm, cI = union_I(C, [(64, 47, 10.5, 8.5), (64, 55.5, 12.6, 9), (64, 62.5, 9, 5.2), (56.5, 43.5, 5.5, 4.6), (71.5, 43.5, 5.5, 4.6)], spec=0.1, mezcla=0.45)
    C.pieza(cm, C.color(np.clip(cI * 0.9, 0, 1), PIEL_M), perfil=PIEL_M[8])
    Ig = C.I_esfera(58, 44, 18, 21, spec=0.15)
    pel = np.zeros((C.h, C.w), bool); puntas_pecho = []
    ide = np.full((C.h, C.w), -1); Ip = np.zeros((C.h, C.w)); gotas = []
    rr_ = random.Random(81)
    for fila, y in enumerate(np.arange(63.5, 39, -3.6)):
        semi = np.interp(y, [40, 47, 55, 61, 66], [8.5, 10.6, 12.2, 9.8, 5.5])
        n = max(2, int(2 * semi / 4.2)); paso = 2 * semi / n
        for k in range(n + 1):
            x = 64 - semi + k * paso + (fila % 2) * paso * 0.5 + rr_.uniform(-0.4, 0.4)
            if abs(x - 64) > semi + 0.5: continue
            w, L = rr_.uniform(2.0, 2.4), rr_.uniform(4.6, 5.6)
            inc = (x - 64) * 0.06 + rr_.uniform(-0.25, 0.25)
            tip = (x + inc, y + L)
            gota = C.poly(curva([(x - w, y), (x - w * 0.8, y + L * 0.5), tip, (x + w * 0.85, y + L * 0.45), (x + w, y), (x, y - 1)], 5))
            gota &= cm | C.elipse(64, 64, 9, 6.5)
            if not gota.any(): continue
            Il = np.clip(0.6 - 0.34 * (C.xx - x) / w - 0.26 * (C.yy - y) / L, 0, 1)            # luz arriba a la izquierda, sombra abajo a la derecha
            i_ = len(gotas); gotas.append((x, y, w, L, tip))
            ide[gota] = i_; Ip[gota] = Il[gota]; pel |= gota
            if y < 56 and abs(x - 64) < 8 and rr_.random() < 0.6: puntas_pecho.append(tip)
    # todo el pelaje es una pieza: cada mechón con su luz, sobre la luz del conjunto
    C.pieza(pel, C.color(np.clip(0.24 + Ip * 0.45 + Ig * 0.52, 0, 1), PIEL_M, dither=0.1), perfil=PIEL_M[8])
    abajo = np.roll(ide, -1, axis=0); dcha = np.roll(ide, -1, axis=1)
    borde = pel & (ide >= 0) & (abajo != ide) & (abajo >= 0) & (C.xx > np.array([0] * 0 + [0])[0])
    C.oscurece(borde, 0.72)                                                                # el canto de abajo a la derecha de cada mechón, en sombra
    for (x, y, w, L, tip) in gotas:
        if Ig[int(y + 1), int(x)] > 0.4 and ide[int(y + 1), int(x - w * 0.4)] >= 0:
            C.px([(x - w * 0.4, y + 1), (x - w * 0.3, y + 2)], PIEL_M[1])                       # la luz en el lomo del mechón
    # orejas grandes: contorno curvo, pabellón hundido y escarcha en el borde de arriba
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        o = C.poly(curva([(X(3.5), 28), (X(5.4), 20), (X(9), 12), (X(13.4), 6.4), (X(15.6), 11), (X(16.6), 19), (X(15.4), 26), (X(11), 31)], 8))
        C.pieza(o, C.color(C.I_borde(o, R=2.6, spec=0.25), PIEL_M), perfil=PIEL_M[8])
        hu = C.poly(curva([(X(6.6), 26), (X(8.6), 18), (X(12.6), 10.4), (X(14), 17), (X(13.4), 24.4), (X(10.4), 28)], 8)) & o
        concavo(C, hu, X(10.5), 19, 4.4, 9, OREJA_IN, f=0.75)
        for k in range(3): C.trazo([(X(9 + k * 1.2), 26 - k), (X(11 + k * 0.6), 16 - k * 1.6)], OREJA_IN[4], solo=hu)   # pliegues del pabellón
        canto = o & ~hu & ~ndimage.shift(o.astype(float), (1.2, -d * 0.6), order=0).astype(bool)
        C.tinte(canto & (C.yy < 24), "#d8f4ff", 0.55)
        for (x, y) in [(X(13), 7.4), (X(10), 11.4), (X(15.6), 13), (X(7), 17)]: C.px([(x, y)], "#ffffff")
    # cabeza con cuello: el cráneo y el hocico se apoyan en el pecho y un collar de pelo tapa la unión
    hm, hI = union_I(C, [(64, 31, 10.4, 8.6), (64, 37.4, 6.2, 4.6), (57.6, 35.6, 4.6, 4.2), (70.4, 35.6, 4.6, 4.2)], spec=0.15, mezcla=0.4)
    C.pieza(hm, C.color(hI, PIEL_M), perfil=PIEL_M[8])
    Ih = C.I_esfera(61, 29, 11, 10, spec=0.1)
    coronilla = [(x, 24 + abs(x - 64) * 0.25, -math.pi / 2 - (x - 64) * 0.05 + rnd.uniform(-0.2, 0.2), rnd.uniform(2.6, 3.6), 1.4) for x in np.arange(57, 72, 2.2)]
    cor = pelaje(C, None, coronilla, Ih, PIEL_M, PIEL_M[8])
    collar = [(x, 39.6 + abs(x - 64) * 0.18, math.pi / 2 + (x - 64) * 0.05 + rnd.uniform(-0.15, 0.15), rnd.uniform(3.5, 5), 1.9) for x in np.arange(53.6, 75, 2.3)]
    col_ = pelaje(C, None, collar, Ig, PIEL_M, PIEL_M[8])
    # ojos de hielo: cuenca en sombra, globo, iris con degradado, pupila, brillo y párpado de enfado
    for d in (-1, 1):
        ojo(C, 64 + d * 5, 31.2, 2.7, 2.4, ["#ffffff", "#bfe6fb", "#58b4ec", "#2f6fbc", "#1e3f7c"], pupila="#08121e",
            cuenca=PIEL_M[7], parpado=PIEL_M[1:], ang=d * 0.9)
    # hocico: hoja nasal y boca abierta con labio, garganta en sombra y colmillos que nacen del labio
    hn = C.poly(curva([(64, 31.6), (65.8, 34.4), (65.2, 36.2), (64, 36.8), (62.8, 36.2), (62.2, 34.4)], 6))
    C.pieza(hn, C.color(C.I_borde(hn, R=1.5, spec=0.3), OREJA_IN, dither=0), perfil=OREJA_IN[5])
    C.px([(63.2, 35.8), (64.8, 35.8)], "#1a0e1a")
    boca = C.poly(curva([(58.4, 38.2), (61.4, 38.9), (64, 38.5), (66.6, 38.9), (69.6, 38.2), (68.4, 42.2), (64, 44.6), (59.6, 42.2)], 6))
    tb = np.clip((C.yy - 38.2) / 6, 0, 1)
    cb = np.zeros((C.h, C.w, 3), np.uint8); cb[...] = rgb("#0c0610")
    cb[tb > 0.4] = rgb("#2e0c1c"); cb[(tb > 0.62)] = rgb("#6a2440"); cb[(tb > 0.78) & (np.abs(C.xx - 64) < 3)] = rgb("#a04862")   # garganta honda y lengua
    C.pieza(boca, cb)
    C.trazo([(59, 38), (61.4, 38.6), (64, 38.2), (66.6, 38.6), (69, 38)], PIEL_M[2])             # labio de arriba
    C.trazo([(60, 43.2), (64, 45.4), (68, 43.2)], PIEL_M[1]); C.trazo([(60.4, 44), (64, 46.2), (67.6, 44)], PIEL_M[6])   # labio de abajo con grosor
    DIENTE = tonos(["#ffffff", "#f4f6fa", "#d8dce6", "#a4a8b8", "#6a6c80"], 6)
    encia = C.capsula((59.4, 39.2), (68.6, 39.2), 0.9)                                # encía rosada bajo el labio de arriba
    C.pieza(encia & boca, C.color(C.I_cil_h(39, 1.0, spec=0.3), tonos(["#e8a0b4", "#b8607e", "#7a3450"], 5), dither=0))
    for x0 in (61.2, 66.8):                                                            # colmillos: conos blancos que se afinan hacia abajo
        f_ = C.poly(curva([(x0 - 1.25, 39.2), (x0 - 0.9, 40.8), (x0 - 0.2, 42.6), (x0 + 0.05, 43.6), (x0 + 0.5, 42.4), (x0 + 1.0, 40.6), (x0 + 1.25, 39.2)], 5))
        C.pieza(f_, C.color(np.clip(C.I_cil_v(x0 - 0.3, 1.3, spec=0.8) * 0.5 + 0.55, 0, 1), DIENTE, dither=0), perfil=DIENTE[5])
        C.px([(x0 - 0.6, 39.6), (x0 - 0.6, 40.6)], "#ffffff")
    for x0 in (62.6, 65.4):                                                            # los de abajo, más pequeños
        f_ = C.poly(curva([(x0 - 0.8, 44.6), (x0 - 0.3, 43.2), (x0, 42.4), (x0 + 0.3, 43.2), (x0 + 0.8, 44.6)], 4))
        C.pieza(f_, C.color(np.clip(C.I_cil_v(x0 - 0.2, 0.9, spec=0.6) * 0.5 + 0.5, 0, 1), DIENTE, dither=0))
    # escarcha: en la coronilla, en el borde del collar y sobre el pecho
    for mm, n in [(cor, 10), (col_, 10)]:
        arriba = mm & ~ndimage.shift(mm.astype(float), (1, 0), order=0).astype(bool)
        ys, xs = np.nonzero(arriba)
        for i in rnd.sample(range(len(xs)), min(n, len(xs))):
            C.px([(xs[i], ys[i])], rnd.choice(["#d8f4ff", "#bfe6fb", "#ffffff"]))
    for (tx, ty) in puntas_pecho:                                                     # escarcha en las puntas de los mechones del pecho
        yy0 = int(ty - 0.8)
        if pel[yy0, int(tx)] and ide[yy0, int(tx)] >= 0 and ide[yy0, int(tx)] == ide[yy0 - 1, int(tx)]:
            C.px([(tx, ty - 0.8)], "#ffffff"); C.px([(tx, ty - 1.8)], "#bfe6fb")
    # copos que caen del aleteo
    for x, y in [(30, 80), (96, 84), (50, 90), (78, 92), (16, 70), (112, 74)]:
        C.px([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#9bdcff"); C.px([(x, y)], "#ffffff")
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
