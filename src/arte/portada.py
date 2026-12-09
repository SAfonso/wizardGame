# Portada del juego: solo el paisaje y el título (Sergio, 9-dic: «quita personajes, mago, que no cuadra nada… deja
# solamente el título y un fondo»). Dos formatos:
#   portada.png / portada_sin_titulo.png                    320x288: la pradera de F1 sin las plataformas de combate;
#                                                           título arriba y el tercio de abajo (y >= 192) libre y más oscuro.
#   portada_vertical.png / portada_vertical_sin_titulo.png  320x640 (móvil vertical, ~9:18): el mismo paisaje de F1
#                                                           extendido hacia arriba (más cielo y nubes) y hacia abajo (más
#                                                           pradera con flores y el camino); título en el tercio de arriba
#                                                           y la mitad de abajo (y >= 320) tranquila para los botones.
# El nombre del juego no está decidido: el título es provisional («Mago») y se guardan también las versiones sin título.
# Uso: herramientas/py src/arte/portada.py ["Título"]
# Ojo: el fondo sale del código de F1 (src/arte/fondos.py); si cambia F1, hay que volver a lanzar este script.
import rutas
import sys, math, contextlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.interpolate import CubicSpline
from arte import rgb, BAYER
from hd import tonos

UI = rutas.RAIZ / "assets" / "ui"
W, H = 320, 288
TERCIO = 192                               # de aquí abajo, libre para los botones (portada 320x288)
HV = 640                                   # alto de la portada vertical
MITAD_V = 320                              # de aquí abajo, libre para los botones (portada vertical)
OFF = 172                                  # en la vertical, F1 baja 172 px: encima queda cielo nuevo
FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
INK = "#17121f"


def fondo(k="F1"):
    """F1 (o F0) tal como lo dibuja fondos.py, pero sin las dos plataformas del combate."""
    import fondos
    if k == "F0": return fondos.f0(combate=False).img.copy()
    vacio = np.zeros((fondos.H, fondos.W), bool)
    def sin_plataforma(F, cx, cy, rx, ry, *a, **k):
        return vacio, vacio, (fondos.XX + .5 - cx) / rx, (fondos.YY + .5 - cy) / ry
    antes = fondos.plataforma, fondos.sombra_suelo
    fondos.plataforma = sin_plataforma
    fondos.sombra_suelo = lambda *a, **k: vacio
    try:
        return np.array(fondos.f1().png())[..., :3].astype(float)
    except Exception as e:                                                   # si F1 está a medias, su PNG
        print("fondo: uso F1.png (", e, ")")
        return np.array(Image.open(rutas.SPRITES_HD / "fondos" / "F1.png").convert("RGB")).astype(float)
    finally:
        fondos.plataforma, fondos.sombra_suelo = antes


# ---------------------------------------------------------------- la pradera de F1 en vertical (320x640)
@contextlib.contextmanager
def lienzo(h):
    """Las herramientas de fondos.py pintan sobre un lienzo de 320 x h mientras dura el bloque."""
    import fondos
    guarda = {k: getattr(fondos, k) for k in ("H", "YY", "XX", "BY", "ruido2")}
    r2 = guarda["ruido2"]
    fondos.H = h
    fondos.YY, fondos.XX = np.mgrid[0:h, 0:fondos.W].astype(float)
    fondos.BY = BAYER[fondos.YY.astype(int) % 4, fondos.XX.astype(int) % 4] - 0.5
    fondos.ruido2 = lambda sem, s, w=fondos.W, h=h: r2(sem, s, w, h)
    try:
        yield fondos
    finally:
        for k, v in guarda.items(): setattr(fondos, k, v)


def flor_grande(F, x, y, pet, cen, tallo="#2e4a30", sombra="#1e3234"):
    """Flor de primer plano (7 px): cinco pétalos de 2 px con su lado de sombra, centro con brillo y tallo con hoja."""
    for k in range(1, 7): F.px(x + (k > 4), y + 2 + k, tallo)
    F.px(x - 1, y + 6, "#4a7a42"); F.px(x - 2, y + 5, "#4a7a42")
    osc = tuple(np.array(rgb(pet), float) * 0.72)
    for (dx, dy) in ((0, -2), (-2, -1), (2, -1), (-1, 1), (1, 1)):
        for (ex, ey) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            c = osc if (ex + dx > 0 and ey + dy > 0) else pet
            F.px(x + dx + ex - 0.5, y + dy + ey - 0.5, c)
    F.px(x, y, cen); F.px(x - 1, y - 1, "#fffbe8", 0.8)


def f1_vertical():
    """F1 a 320x640: el mismo atardecer en la pradera, con el horizonte en y ≈ 296 (124 + OFF)."""
    with lienzo(HV) as fo:
        YY, XX, Hh = fo.YY, fo.XX, HV
        rampa, ondas, ruido2, elipse = fo.rampa, fo.ondas, fo.ruido2, fo.elipse
        F = fo.Fondo()
        SOL = (84, 90 + OFF)
        HZV = fo.HZ + OFF
        d_sol = np.hypot((XX - SOL[0]) / 1.6, YY - SOL[1])
        # el cielo: la rampa de F1 estirada sobre el cielo más alto (arriba, el violeta de la noche que llega)
        fo.cielo(F, rampa("#1e1e52", "#2c2c66", "#47367c", "#73448c", "#a4508e", "#d4628a", "#f07e76", "#fba066", "#ffc472", "#ffe09a", n=16),
                 np.clip(0.02 + 0.88 * (YY / HZV) ** 1.25 + 0.28 * np.exp(-(d_sol / 100) ** 2) - 0.08 * XX / W, 0, 1))
        fo.estrellas(F, 70, 11, ["#a090c8", "#c8b8e8", "#e8e0ff"], 150, cruz=0.12)
        r = np.random.RandomState(12)
        # cirros: los de F1 más otros altos, fríos y finos
        cirros = [(150, 22, 70, 2.2), (60, 34, 50, 1.8), (250, 30, 60, 2.0), (200, 12, 40, 1.5), (300, 46, 40, 1.6)]
        for (cx, cy, rx, ry) in [(c[0], c[1] + OFF, c[2], c[3]) for c in cirros] + [(40, 120, 60, 1.6), (270, 140, 70, 1.8), (120, 154, 50, 1.4)]:
            m = elipse(cx + ondas(YY, int(cx), [(4, 7)]), cy, rx, ry) & (ruido2(int(cx), (0.6, 5)) > 0.35)
            alto = cy < OFF
            F.pinta(m, rampa("#5a3c84", "#8a4c90", "#c0608e", "#f08a86", "#ffc09a", n=6),
                    (0.2 if alto else 0.4) + 0.5 * (YY - cy + ry) / (2 * ry) + 0.2 * (cx < 160) - 0.2 * alto, 0.8)
        fo.halo(F, SOL[0], SOL[1], 130, "#ff9a5a", 0.35, 1.6)
        fo.halo(F, SOL[0], SOL[1], 40, "#fff0b0", 0.55, 2.0)
        F.plano(elipse(*SOL, 11, 11), "#fff6d8"); F.plano(elipse(*SOL, 11, 11) & ~elipse(SOL[0] - 1, SOL[1] - 1, 10, 10), "#ffe6a0")
        # cúmulos: los de F1 y, más arriba, otros más oscuros (más lejos del sol) que enmarcan el título sin taparlo
        nub = rampa("#5c3a7a", "#7e4686", "#a6548a", "#d06a88", "#f08e84", "#ffb88a", "#ffdcaa", "#fff2d0", n=8)
        cumulos = [(96, 214, 62, 22, 1, 0.0), (-12, 70, 50, 15, 2, 0.05), (222, 334, 54, 18, 3, 0.1),
                   (168, 250, 92, 9, 4, 0.12), (-10, 52, 80, 8, 5, -0.05), (120, 176, 84, 6, 8, -0.05), (262, 330, 100, 8, 6, 0.12)]
        altos = [(-20, 64, 40, 13, 71, 0.22), (236, 340, 58, 16, 72, 0.25), (150, 226, 180, 10, 73, 0.12), (-14, 110, 196, 14, 74, 0.1),
                 (250, 336, 166, 12, 75, 0.15)]
        for (x0, x1, yb, alto, s, o) in [(a, b, y + OFF, h_, s_, o_) for (a, b, y, h_, s_, o_) in cumulos] + altos:
            fo.racimo(F, fo.cumulo(x0, x1, yb, alto, s), nub, s + 10, L=(-0.75, 0.25), base=yb, oscura=o, glob=0.25,
                      borde_luz=("#fff0c8", 0.55 if yb > OFF else 0.35), ruido=0.06)
        # montañas lejanas y colinas con bosquecillos (como en F1, más abajo)
        fo.cordillera(F, [(x, y + OFF) for (x, y) in [(-10, 100), (30, 86), (70, 98), (118, 78), (160, 96), (200, 88), (240, 102), (290, 84), (330, 98)]],
                      [(2.5, 23), (1.2, 9)], 7, rampa("#6a5a9c", "#8068a8", "#9c78b0", "#b888b4", n=6), 0.65, 0.4, 0.55,
                      nieve=rampa("#c89ac0", "#eab8c6", "#ffd8d0", "#fff0e0", n=4), nieve_alto=7, bruma=("#e898a0", 0.6))
        xs = np.arange(W, dtype=float)
        m2, h2 = fo.cordillera(F, [(x, y + OFF) for (x, y) in [(-10, 118), (60, 112), (130, 120), (190, 114), (260, 116), (330, 110)]],
                               [(2, 41), (0.8, 13)], 9, rampa("#4a5a6a", "#56706a", "#6a8668", "#86a06a", "#a8b46e", n=7), 0.75, 0.35, 0.35,
                               bruma=("#c08a90", 0.25))
        for (x, ry_, s) in [(22, 9, 1), (36, 7, 2), (150, 7, 3), (164, 6, 4), (186, 5, 13), (294, 10, 5), (310, 8, 6), (276, 6, 7)]:
            yb = h2[int(x)] + 2
            F.plano((np.abs(XX + .5 - x) < 1.2) & (YY > yb - ry_) & (YY < yb + 1), "#3a3040")
            fo.racimo(F, fo.copa_bolas(x, yb - ry_ - 2, ry_ * 0.9, ry_, s, (2.2, 3.6)),
                      rampa("#3c4a5e", "#4c6262", "#628062", "#86a068", "#b4b874", "#e0c080", n=7), s + 50, L=(-0.8, -0.3), hojas=0.15, ruido=0.08)
        # la pradera, hasta abajo
        Y0 = 124 + OFF
        borde = Y0 + ondas(xs, 21, [(1.2, 50), (0.6, 17)])
        suelo = YY >= borde[XX.astype(int)]
        prof = np.clip((YY - Y0) / (Hh - Y0), 0, 1)
        sol_suelo = np.exp(-(((XX - 40) / 220) ** 2)) * (1 - prof) ** 0.6
        t = 0.38 + 0.4 * sol_suelo - 0.15 * prof + 0.3 * (fo.fractal(22) - 0.5) + 0.18 * (ruido2(23, 1.0) - 0.5)
        pasto = rampa("#28403e", "#2e5040", "#3a6442", "#4a7844", "#5e8c44", "#7a9e48", "#9cb04e", "#c2be5a", "#e6c868", n=10)
        F.pinta(suelo, pasto, t, 0.8)
        # la laguna
        LY = 138 + OFF
        rio = suelo & (((XX + .5 - 96) / 58) ** 2 + ((YY + .5 - LY) / 7) ** 2 <= 1 + 0.12 * ondas(XX, 3, [(1, 23), (0.5, 7)]))
        onda = np.sin(YY * 2.1 + ondas(XX, 4, [(2.5, 11), (1, 5)])) > 0.55
        F.pinta(rio, rampa("#6c4a8a", "#a85a90", "#e07a88", "#fca878", "#ffd894", "#fff2c8", n=7),
                0.35 + 0.35 * (YY - LY + 7) / 14 + 0.25 * onda + 0.45 * np.exp(-((XX - SOL[0]) / 7) ** 2) * onda, 0.8)
        F.plano(rio & ~np.roll(rio, 1, axis=0), "#3c5a48"); F.plano(rio & ~np.roll(rio, -1, axis=0), "#fff0c8")
        fo.contorno_color(F, rio, "#2e4a40", "todo")
        # el camino: sale del horizonte como en F1, baja hacia la izquierda y vuelve en curva hacia el centro, abajo
        yo = np.arange(Hh, dtype=float) - OFF
        sp = CubicSpline([128, 200, 288, 380, 468], [186, 148, 118, 128, 168], bc_type="natural")
        cam_c = sp(np.clip(yo, 128, 468)) + 6 * np.sin(yo / 30)
        cam_w = 1 + 0.2 * (yo - 128) - 0.00012 * np.clip(yo - 288, 0, None) ** 2
        Yi = YY.astype(int)
        irr = cam_w[Yi] * 0.06 * ondas(YY, 5, [(1, 23), (0.6, 11)]) + np.clip(cam_w[Yi] / 30, 0, 1.5) * (ruido2(28, 1.2) - 0.5) * 3
        cam = suelo & (np.abs(XX + .5 - cam_c[Yi]) < cam_w[Yi] + irr) & (YY > 134 + OFF)
        u = (XX - cam_c[Yi]) / np.maximum(cam_w[Yi], 1)
        F.pinta(cam, rampa("#5a3e44", "#6a4a4a", "#8a6050", "#a87a5c", "#c8986a", "#e2b87c", n=7),
                0.6 - 0.3 * u + 0.25 * (ruido2(24, 0.9) - 0.5) + 0.2 * (1 - prof) - 0.12 * (ruido2(29, (3, 1.2)) > 0.7), 0.7)
        # orillas del camino: un ribete de hierba oscura que lo asienta en la pradera
        orilla = cam & ~ndimage.binary_erosion(cam, iterations=1)
        F.mezcla(orilla, "#3a4a3a", 0.45)
        for _ in range(200):                                         # piedrecitas, más grandes delante
            y = r.uniform(140 + OFF, Hh - 2); yi = int(y); x = cam_c[yi] + r.uniform(-0.9, 0.9) * cam_w[yi]
            esc = (y - Y0) / (Hh - Y0)
            F.px(x, y, "#5a3e42"); F.px(x - 1, y - 1, "#f0c890", 0.7)
            if esc > 0.45 and r.rand() < 0.5:
                F.px(x + 1, y, "#5a3e42"); F.px(x, y - 1, "#c8986a"); F.px(x + 1, y - 1, "#a87a5c")
        # matorrales y rocas de F1 y, delante, otros más grandes en los bordes (el centro de abajo queda despejado)
        mats = [(14, 150, 16, 10, 31), (112, 146, 12, 7, 32), (300, 156, 18, 11, 33), (226, 214, 14, 9, 34), (304, 240, 18, 12, 35)]
        mats = [(x, y + OFF, a, b, s) for (x, y, a, b, s) in mats]
        cerca = [(8, 506, 30, 18, 36), (316, 572, 34, 20, 37), (14, 646, 40, 20, 38)]
        def matorral(x, y, rx_, ry_, s):
            b = fo.copa_bolas(x, y - ry_ * 0.6, rx_, ry_ * 0.8, s, (2.5, 4.5) if y < 200 + OFF else ((3.5, 6) if y < 480 else (5, 8)))
            cerca_ = y > 480
            m = fo.racimo(F, b, rampa("#22383a", "#2c4c3c", "#3c6440", "#548046", "#74984a", "#a2b456", "#d6c466", n=8), s, L=(-0.85, -0.4),
                          hojas=0.22, base=y, borde_luz=("#ffd27a", 0.6), oscura=-0.1 if cerca_ else 0.0)
            if cerca_: fo.contorno_color(F, m, "#1a2a2c")                # de cerca, un perfil oscuro abajo a la derecha lo despega
        for m_ in mats: matorral(*m_)
        rocas = [(124, 158, 7, 5, 41), (262, 210, 10, 6, 42), (60, 270, 12, 7, 43), (6, 200, 8, 5, 44)]
        rocas = [(x, y + OFF, a, b, s) for (x, y, a, b, s) in rocas]
        rocas_cerca = [(282, 470, 16, 9, 45), (52, 590, 20, 11, 46)]
        def piedra(x, y, rx_, ry_, s):
            fo.roca(F, x, y, rx_, ry_, rampa("#3e3a54", "#56506a", "#76687c", "#9c8288", "#c8a092", n=6), s,
                    musgo=rampa("#4a6a3e", "#6a8a44", "#9aac52", n=3))
        for r_ in rocas: piedra(*r_)
        # el árbol grande de la izquierda, a contraluz
        corteza = rampa("#2a2030", "#3e2c38", "#58403e", "#7a5848", "#a07656", "#c49468", n=6)
        # (más alto que en F1: allí la copa se sale por arriba; aquí se ve entera, así que crece y se sale por la izquierda)
        fo.tronco(F, 14, 150, 162 + OFF, 5.5, 9.5, corteza, 3, 0.5, raices=7)
        for (x0_, y0_, dx_, dy_, w_, n_) in [(18, 220, 1.0, -0.8, 3.0, 30), (10, 196, -1.0, -0.9, 2.4, 22), (16, 176, 0.9, -1.0, 2.2, 20)]:
            for k in range(n_):
                F.plano(elipse(x0_ + dx_ * k, y0_ + dy_ * k, w_ * (1 - k / (n_ + 8)), w_ * (1 - k / (n_ + 8))), corteza[2 if k % 5 else 3])
        fo.racimo(F, fo.copa_bolas(22, 168, 58, 54, 61, (4.5, 9), 1.7),
                  rampa("#1e3040", "#26443e", "#325a40", "#447244", "#5c8a46", "#7ca24a", "#a6b456", "#d8c264", "#ffd878", n=9),
                  62, hojas=0.22, borde_luz=("#ffc870", 0.6), glob=0.3, oscura=0.08)
        # hierba, flores y polen
        luz_h = lambda x, y: 0.45 + 0.5 * math.exp(-((x - 40) / 200) ** 2) * (1 - (y - Y0) / (Hh - Y0)) ** 0.4
        cam_dentro = ndimage.binary_erosion(cam, iterations=2)                # la hierba de las orillas pisa el camino
        fo.hierba(F, suelo & ~rio & ~cam_dentro, rampa("#22383a", "#34583e", "#4e7a42", "#76a04a", "#b4c05c", "#f2d478", n=6), 24, 4200, (3, 12), Y0 + 2,
                  corros=0.35 + 0.65 * ruido2(26, 6), luz=luz_h)
        colores = [("#ff8ab0", "#ffe08a"), ("#ffd84a", "#e07a2a"), ("#f8f4ee", "#ffd84a"), ("#8ab6ff", "#f8f4ee"), ("#e46a8a", "#ffd0a0")]
        rq = np.random.RandomState(30)                                # abajo en el centro, menos flores: ahí van los botones
        calma = lambda x, y: y > MITAD_V + 10 and rq.rand() < 0.75 * math.exp(-((x - 160) / 95) ** 4)
        fo.flores(F, suelo & ~rio & ~cam, colores, 25, 900, Y0 + 6, evita=calma)
        # lo de delante, después de la hierba (si no, la hierba alta lo tapa) y con matas que le pisan la base
        for m_ in cerca: matorral(*m_)
        for r_ in rocas_cerca: piedra(*r_)
        pie = np.zeros_like(suelo)
        for (x, y, rx_, ry_, s) in cerca + rocas_cerca: pie |= elipse(x, y - 1, rx_ * 1.15, 5)
        fo.hierba(F, pie & suelo, rampa("#1e3234", "#2c4c3c", "#4e7a42", "#76a04a", "#b4c05c", n=5), 77, 900, (5, 12), Y0 + 2, luz=lambda x, y: 0.6)
        # matas en las orillas del camino que se inclinan sobre él (que no quede recortado)
        rt = np.random.RandomState(78); verdes = rampa("#22383a", "#34583e", "#4e7a42", "#76a04a", "#b4c05c", n=5)
        for _ in range(260):
            y = rt.uniform(150 + OFF, Hh - 1); yi = int(y); lado = rt.choice([-1, 1])
            x = cam_c[yi] + lado * (cam_w[yi] + irr[yi, int(np.clip(cam_c[yi] + lado * cam_w[yi], 0, W - 1))]) - lado * rt.uniform(0, 2)
            esc = (y - Y0) / (Hh - Y0)
            for b in range(rt.randint(2, 5)):
                h = max(2, int(rt.uniform(3, 9) * esc + 1)); inc = -lado * rt.uniform(0.15, 0.6)
                for j in range(h):
                    F.px(x + b * 0.7 * lado * -0.5 + inc * j, y - j, verdes[min(4, j * 5 // h)])
        rf = np.random.RandomState(27)                               # flores grandes delante, en corros a los lados del camino
        corro = ruido2(26, 6); puestas = 0
        for _ in range(160):
            y = rf.uniform(420, Hh - 6); x = rf.uniform(4, W - 4)
            if not (suelo[int(y), int(x)] and not cam[int(y) - 4:int(y) + 8, max(0, int(x) - 4):int(x) + 5].any()): continue
            if corro[int(y), int(x)] < 0.4 or abs(x - 160) < 70 * rf.rand(): continue
            puestas += 1
            pet, cen = colores[rf.randint(len(colores))]
            flor_grande(F, x, y, pet, cen)
        fo.chispas(F, 150, 27, YY < Hh - 8, "#fff2b0", "#ffcc70", 2.5, 0.35, grande=0.1)
        return F.img.copy()


# ---------------------------------------------------------------- tramas y luces sobre la imagen ya pintada
def _malla(h):
    YY, XX = np.mgrid[0:h, 0:W].astype(float) + 0.5
    return YY, XX, BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5


def luz(img, m, color, f):
    """Aclara en trama (como fondos.luz): para halos."""
    f = np.broadcast_to(np.asarray(f, float), m.shape)[m][:, None]
    a = img[m]; b = np.array(rgb(color), float)
    img[m] = a + (255 - a) * (b / 255) * f


def halo(img, cx, cy, r, color, f, aplasta=1.0):
    YY, XX, BY = _malla(img.shape[0])
    d = np.hypot(XX - cx, (YY - cy) / aplasta) / r
    t = np.clip(1 - d, 0, 1) ** 1.6
    t = np.round(t * 5 + BY * 0.9) / 5                                     # escalones tramados, no degradado liso
    luz(img, t > 0, color, np.clip(t, 0, 1) * f)


def oscurece_abajo(img, desde, largo, fuerza):
    """Bajada suave y tramada hacia abajo (no una franja) para que los botones se lean."""
    YY, XX, BY = _malla(img.shape[0])
    t = np.clip((YY - desde) / largo, 0, 1)
    t = np.round(t * 6 + BY * 0.8) / 6
    img *= (1 - fuerza * np.clip(t, 0, 1))[..., None]


def pega(img, spr, x, y):
    """Pega un sprite RGBA (con alfa) en la imagen RGB float."""
    a = np.array(spr).astype(float); h, w = a.shape[:2]; Hh, Ww = img.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(Ww, x + w), min(Hh, y + h)
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al


def destellos(img, pts):
    Hh, Ww = img.shape[:2]
    for (x, y, r, c) in pts:
        for k in range(-r, r + 1):
            for (px_, py_) in ((x + k, y), (x, y + k)):
                if 0 <= px_ < Ww and 0 <= py_ < Hh:
                    f = 1.0 if k == 0 else 0.75 - abs(k) / (r + 1) * 0.4
                    img[py_, px_] = img[py_, px_] + (np.array(rgb(c)) - img[py_, px_]) * f


# ---------------------------------------------------------------- el título
ORO = tonos(["#fffbe0", "#ffe88a", "#ffc84a", "#f09a2a", "#c86a1c", "#8a4214"], 12)


def titulo(texto, alto=44):
    """Letras de oro en pixel art: la fuente se rasteriza sin suavizado y se le pone volumen, perfil y tinta."""
    f = ImageFont.truetype(FUENTE, alto)
    caja = f.getbbox(texto)
    w, h = caja[2] - caja[0] + 16, caja[3] - caja[1] + 18
    im = Image.new("1", (w, h), 0); d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text((8 - caja[0], 6 - caja[1]), texto, font=f, fill=1)
    m = np.array(im, bool)
    m = ndimage.binary_closing(m, iterations=1) | m
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    by = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0)[yy.astype(int) % 4, xx.astype(int) % 4] - 0.5
    filas = np.where(m.any(axis=1))[0]; y0, y1 = filas.min(), filas.max()
    t = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)                           # de arriba (claro) a abajo (oscuro)
    dt = ndimage.distance_transform_edt(m)
    gy, gx = np.gradient(ndimage.gaussian_filter(np.minimum(dt, 3.0), 0.7))
    bisel = np.clip(-(gx * -0.6 + gy * -0.8) * 0.9, -0.5, 0.5)               # luz arriba a la izquierda en los cantos
    I = 0.1 + 0.75 * (1 - t) ** 0.9 + bisel * 0.6
    idx = np.clip(np.round((1 - np.clip(I, 0, 1)) * (len(ORO) - 1) + by * 0.6), 0, len(ORO) - 1).astype(int)
    cols = np.array([rgb(c) for c in ORO])
    out = np.zeros((h, w, 4), np.uint8)
    out[m, :3] = cols[idx][m]; out[m, 3] = 255
    # banda de brillo a media altura y borde inferior en tono caliente
    brillo = m & (np.abs(t - 0.32) < 0.04) & (dt > 1.5)
    out[brillo, :3] = rgb("#fffbe8")
    bajo = m & ~np.roll(m, -1, axis=0)
    out[bajo, :3] = rgb("#7a3414")
    # perfil púrpura de 1 px y tinta de 1 px por fuera; sombra que cae abajo a la derecha
    p1 = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
    p2 = ndimage.binary_dilation(m | p1, structure=np.ones((3, 3))) & ~(m | p1)
    sombra = np.roll(np.roll(m | p1 | p2, 2, axis=0), 2, axis=1) & ~(m | p1 | p2)
    out[p1, :3] = rgb("#5a2a5e"); out[p1, 3] = 255
    out[p2, :3] = rgb(INK); out[p2, 3] = 255
    out[sombra, :3] = rgb("#1a1030"); out[sombra, 3] = 150
    return Image.fromarray(out, "RGBA")


def pon_titulo(img, texto, cx, cy, alto):
    tt = titulo(texto, alto)
    x, y = int(cx - tt.width // 2), int(cy - tt.height // 2)
    halo(img, cx, cy, tt.width * 0.62, "#ffd08a", 0.28, aplasta=0.45)      # resplandor cálido que lo despega del cielo
    pega(img, tt, x, y)
    destellos(img, [(x + tt.width - 10, y + 6, 2, "#ffffff"), (x + 12, y + tt.height - 6, 1, "#fff4c8")])


def a_png(img):
    a = np.clip(img, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]), "RGBA")


def portada(texto=None, k="F1"):
    """320x288: la pradera sin plataformas, el título centrado arriba y el tercio de abajo más oscuro."""
    img = fondo(k)
    oscurece_abajo(img, TERCIO - 40, 120, 0.42)
    if texto: pon_titulo(img, texto, W // 2, 40, 44)
    return a_png(img)


_VERTICAL = None
def portada_vertical(texto=None):
    """320x640: F1 extendido; título en el tercio de arriba y la mitad de abajo tranquila para los botones."""
    global _VERTICAL
    if _VERTICAL is None: _VERTICAL = f1_vertical()
    img = _VERTICAL.copy()
    oscurece_abajo(img, MITAD_V - 30, 230, 0.45)
    if texto: pon_titulo(img, texto, W // 2, 118, 56)
    return a_png(img)


if __name__ == "__main__":
    texto = sys.argv[1] if len(sys.argv) > 1 else "Mago"
    UI.mkdir(parents=True, exist_ok=True)
    for nombre, im in [("portada", portada(texto)), ("portada_sin_titulo", portada(None)),
                       ("portada_vertical", portada_vertical(texto)), ("portada_vertical_sin_titulo", portada_vertical(None))]:
        im.save(UI / f"{nombre}.png"); print(UI / f"{nombre}.png", im.size)
