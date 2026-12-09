# Portada del juego (320x288, a 2x como los fondos): la pradera de F1 sin las plataformas de combate, el mago de
# espaldas mirando al horizonte con los cuatro elementos girando alrededor de la piedra de su bastón, y el título.
# El tercio de abajo (y >= 192) queda libre y algo más oscuro para los botones del menú.
# El nombre del juego no está decidido: el título es provisional («Mago») y se guarda también la portada sin título.
# Uso: herramientas/py src/arte/portada.py ["Título"]
# Ojo: el fondo sale del código de F1 (src/arte/fondos.py); si cambia F1, hay que volver a lanzar este script.
import rutas
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, lengua

UI = rutas.RAIZ / "assets" / "ui"
W, H = 320, 288
TERCIO = 192                               # de aquí abajo, libre para los botones
MAGO_POS = (176, 46)                       # esquina del sprite del mago (112x144)
PIEDRA = (MAGO_POS[0] + 92, MAGO_POS[1] + 16)   # la piedra del bastón, en la portada
FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
INK = "#17121f"


def fondo(k="F1"):
    """F1 (o F0) tal como lo dibuja fondos.py, pero sin las dos plataformas del combate."""
    import fondos
    if k == "F0": return fondos.f0(combate=False).img.copy()
    vacio = np.zeros((fondos.H, fondos.W), bool)
    def sin_plataforma(F, cx, cy, rx, ry, *a, **k):
        return vacio, vacio, (fondos.XX + .5 - cx) / rx, (fondos.YY + .5 - cy) / ry
    fondos.plataforma = sin_plataforma
    fondos.sombra_suelo = lambda *a, **k: vacio
    try:
        return np.array(fondos.f1().png())[..., :3].astype(float)
    except Exception as e:                                                   # si F1 está a medias, su PNG
        print("fondo: uso F1.png (", e, ")")
        return np.array(Image.open(rutas.SPRITES_HD / "fondos" / "F1.png").convert("RGB")).astype(float)


def pega(img, spr, x, y):
    """Pega un sprite RGBA (con alfa) en la imagen RGB float."""
    a = np.array(spr).astype(float); h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]; al = s[..., 3:4] / 255
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al


def luz(img, m, color, f):
    """Aclara en trama (como fondos.luz): para halos y estelas."""
    f = np.broadcast_to(np.asarray(f, float), (H, W))[m][:, None]
    a = img[m]; b = np.array(rgb(color), float)
    img[m] = a + (255 - a) * (b / 255) * f


YY, XX = np.mgrid[0:H, 0:W].astype(float) + 0.5
BY = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0)[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5


def halo(img, cx, cy, r, color, f, aplasta=1.0):
    d = np.hypot(XX - cx, (YY - cy) / aplasta) / r
    t = np.clip(1 - d, 0, 1) ** 1.6
    t = np.round(t * 5 + BY * 0.9) / 5                                     # escalones tramados, no degradado liso
    luz(img, t > 0, color, np.clip(t, 0, 1) * f)


# ---------------------------------------------------------------- los cuatro elementos, pequeños (24x24 cada uno)
def el_fuego():
    """Llama de contorno curvo con tres lenguas; el núcleo caliente abajo y en el centro."""
    C = Comp(24, 24)
    m = C.poly(curva([(12, 21.6), (6.4, 19.4), (4.4, 14.6), (5.6, 9.6), (7.8, 6.8), (8.4, 10.6), (10.0, 6.4), (12.6, 1.6),
                      (14.0, 6.0), (16.2, 8.8), (17.0, 5.0), (19.2, 9.6), (19.6, 15.2), (17.4, 19.6)], 6))
    EXT = ["#fff6c0", "#ffd860", "#ffa034", "#f2662a", "#c9321f", "#8a1f17"]
    d = np.hypot((C.xx - 12) / 5.5, (C.yy - 17) / 7.5)
    t = np.clip(d * 0.55 + (17 - C.yy) / 22, 0, 1)
    idx = np.clip(np.round(t * (len(EXT) - 1) + (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0)[C.yy.astype(int) % 4, C.xx.astype(int) % 4] * 0.8 - 0.4), 0, len(EXT) - 1).astype(int)
    C.pieza(m, np.array([rgb(c) for c in EXT])[idx])
    return C


def el_agua():
    C = Comp(24, 24)
    gota = C.poly(curva([(12, 2), (15, 8), (18.4, 13.6), (17.6, 18.6), (12, 21.6), (6.4, 18.6), (5.6, 13.6), (9, 8)], 5))
    C.pieza(gota, C.color(C.I_esfera(10.6, 13, 8, 9, spec=0.6), tonos(["#f0fcff", "#9ee0ff", "#4ab0f0", "#2a74cc", "#1a4490", "#10285a"], 8), dither=0.3), perfil="#10285a")
    C.px([(9, 11), (9, 12), (10, 10)], "#ffffff")
    return C


def el_tierra():
    C = Comp(24, 24)
    ROC = tonos(["#e8d0a8", "#b89870", "#8a6c4c", "#604832", "#3e2c1e"], 8)
    roca = C.poly(curva([(5, 15), (7, 8), (12, 4.6), (18, 6.4), (20, 12), (18.6, 18), (12, 20.4), (6.6, 19)], 4))
    caras = [(8, 9), (15, 8), (11, 15), (18, 15)]; S = np.array(caras, float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2); cel = np.argmin(d, axis=2)
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for k, (a, b) in enumerate([(-0.7, -0.6), (0.2, -0.8), (-0.3, 0.2), (0.7, 0.3)]): nx[cel == k] = a; ny[cel == k] = b
    C.pieza(roca, C.color(C._I(nx, ny, np.ones_like(nx), spec=0.1), ROC, dither=0.3), perfil=ROC[7])
    ds = np.sort(d, axis=2); ar = roca & ((ds[..., 1] - ds[..., 0]) < 1.0)
    C.rgb[ar & (C.yy < 11)] = rgb(ROC[0])
    for (x, y) in [(9, 16), (15, 12)]: C.px([(x, y)], "#6a9a3a")                 # brotes de musgo
    C.px([(10, 15), (16, 11)], "#9ccc54")
    return C


def el_aire():
    C = Comp(24, 24)
    AIR = tonos(["#ffffff", "#e0f4ee", "#a8dcd0", "#6ab0a8"], 6)
    for (r0, y0, x0, x1, grosor) in [(5.2, 9, 3, 16, 1.5), (4.0, 15, 6, 20, 1.3), (3.0, 19.6, 2, 13, 1.1)]:
        pts = [(x, y0) for x in np.linspace(x0, x1, 6)]
        ang = np.linspace(-math.pi / 2, math.pi, 8)
        pts += [(x1 + r0 * math.cos(a) * 0.9, y0 - r0 + r0 * math.sin(a) + r0) for a in np.linspace(math.pi / 2, -math.pi * 0.9, 8)][1:]
        m = np.zeros((24, 24), bool)
        for a, b in zip(pts, pts[1:]): m |= C.capsula(a, b, grosor)
        C.pieza(m, C.color(C.I_borde(m, spec=0.2) * 0.6 + 0.4, AIR, dither=0), perfil=AIR[5])
    return C


ELEMENTOS = [("fuego", el_fuego, "#ffb040"), ("agua", el_agua, "#7ad0ff"), ("tierra", el_tierra, "#e8c080"), ("aire", el_aire, "#c8f4e8")]


def magia(img):
    """Los cuatro elementos giran en arco alrededor de la piedra, por el lado del cielo, cada uno con su estela."""
    cx, cy = PIEDRA; R = 33
    angulos = [-125, -72, -18, 36]                                            # fuego, agua, tierra, aire (grados, y hacia abajo)
    for a0 in angulos:                                                       # estela: puntos que se apagan detrás de cada uno
        for k in range(14, 90):
            a = math.radians(a0 - k * 0.5)
            ancho = (-0.9, 0, 0.9) if k < 40 else (-0.5, 0.5)
            for dr in ancho:
                x, y = int(cx + (R + dr) * math.cos(a)), int(cy + (R + dr) * math.sin(a))
                f = 0.95 * (1 - (k - 14) / 76) ** 1.1
                if (k > 60 and (x + y) % 2) or not (0 <= x < W and 0 <= y < H): continue
                img[y, x] = img[y, x] + (np.array(rgb("#fff4c8")) - img[y, x]) * f
    for (nombre, fn, col), a0 in zip(ELEMENTOS, angulos):
        a = math.radians(a0); x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        halo(img, x, y, 18, col, 0.9)
        pega(img, fn().png(), int(round(x)) - 12, int(round(y)) - 12)


def hierba_delante(img, x0, x1, yb, sem=7):
    """Briznas altas delante del mago: tapan el bajo de la capa, como si estuviera metido en la hierba. Más altas en el
    centro y más bajas hacia los lados, para que no se lea como una franja; colores de la hierba de F1 a esa distancia."""
    r = np.random.RandomState(sem)
    verdes = ["#1e3234", "#2c4c3c", "#3c6440", "#548046", "#74984a", "#a2b456"]
    xm, semi = (x0 + x1) / 2, (x1 - x0) / 2
    for x in range(x0 - 10, x1 + 10):
        borde = np.clip(1 - (abs(x - xm) / (semi + 10)) ** 4, 0, 1)
        for _ in range(3):
            h = int(r.randint(4, 16) * borde * (0.75 + 0.25 * math.sin(x * 0.37) ** 2)); inc = r.uniform(-0.4, 0.4)
            base = yb + r.randint(-1, 4); xx = x + r.uniform(-0.5, 0.5)
            for k in range(h):
                px_, py_ = int(round(xx + inc * k * k / max(h, 1))), base - k
                if 0 <= px_ < W and 0 <= py_ < H:
                    c = verdes[min(5, k * 6 // max(h, 1))]
                    img[py_, px_] = rgb(c)
    for _ in range(5):                                                       # alguna florecilla
        x, y = r.randint(x0 + 6, x1 - 6), yb - r.randint(6, 11)
        for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            img[y + dy, x + dx] = rgb("#ffe08a" if (dx, dy) == (0, 0) else ("#ff8ab0" if x % 2 else "#f8f4ee"))


def jardinera_delante(img, cx, yb, rx=64):
    """Para la plaza: un arriate redondo de piedra con flores delante del mago, que tapa el bajo de la capa."""
    import fondos
    F = fondos.Fondo(); F.img = img
    fondos.sombra_suelo(F, cx, yb, rx, 8, 0.6, "#3a3040")
    tapa, canto, nx, ny = fondos.plataforma(F, cx, yb, rx, 8, 7, 301, irr=0.02)
    piedra = fondos.rampa("#5a4a50", "#7a6662", "#9a8476", "#b8a088", "#d4bc9c", "#ecd6b4", n=8)
    F.pinta(canto, piedra, 0.5 - 0.3 * nx + 0.12 * np.sin(np.floor((fondos.XX - cx) / 8) * 5.3) - 0.35 * (((fondos.XX - cx) % 8) < 1), 0.5)
    tierra = tapa & fondos.elipse(cx, yb, rx - 4, 5.6)
    F.pinta(tapa & ~tierra, piedra, 0.7 - 0.25 * nx - 0.3 * ny, 0.4)
    F.pinta(tierra, fondos.rampa("#2e2a2a", "#4a3a30", "#644c38", n=3), 0.5 - 0.3 * nx, 0.6)
    fondos.perfil_tapa(F, tapa, canto, piedra[1]); fondos.borde_claro(F, tapa, ny, "#fff0d0", 0.7); fondos.tinta(F, tapa | canto, "#2a2030")
    return F, tierra


def destellos(img, pts):
    for (x, y, r, c) in pts:
        for k in range(-r, r + 1):
            for (px_, py_) in ((x + k, y), (x, y + k)):
                if 0 <= px_ < W and 0 <= py_ < H:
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


def portada(texto=None, k="F1"):
    img = fondo(k)
    # el tercio de abajo, algo más oscuro para que los botones se lean (bajada suave tramada, no una franja)
    t = np.clip((YY - (TERCIO - 40)) / 120, 0, 1)
    t = np.round(t * 6 + BY * 0.8) / 6
    img *= (1 - 0.42 * np.clip(t, 0, 1))[..., None]
    # sombra del mago en la hierba
    m = ((XX - (MAGO_POS[0] + 56)) / 52) ** 2 + ((YY - (MAGO_POS[1] + 143)) / 8) ** 2 <= 1
    img[m] *= 0.62
    m2 = ((XX - (MAGO_POS[0] + 58)) / 40) ** 2 + ((YY - (MAGO_POS[1] + 142)) / 5) ** 2 <= 1
    img[m2] *= 0.8
    # la luz de la piedra baña la hierba y el cielo alrededor
    halo(img, PIEDRA[0], PIEDRA[1], 60, "#9bdcff", 0.22)
    pega(img, Image.open(rutas.sprite_hd("MAGO")), *MAGO_POS)
    if k == "F0":                                                            # en la plaza, detrás de un arriate con flores
        import fondos
        F, tierra = jardinera_delante(img, MAGO_POS[0] + 56, MAGO_POS[1] + 140)
        fondos.hierba(F, tierra, fondos.rampa("#1e3a2e", "#2e5a3a", "#4a7a42", "#76a04a", "#b4c05c", n=5), 302, 900, (4, 11), MAGO_POS[1] + 128, luz=lambda x, y: 0.8)
        rf = np.random.RandomState(303)
        for _ in range(160):
            x, y = rf.uniform(MAGO_POS[0] - 8, MAGO_POS[0] + 120), rf.uniform(MAGO_POS[1] + 130, MAGO_POS[1] + 146)
            if not tierra[int(y), int(x)]: continue
            pet = ["#ff6a8a", "#ffd84a", "#f8f4ee", "#c88aff", "#ff9a4a"][rf.randint(5)]
            for (dx, dy) in ((0, 0), (1, 0), (-1, 0), (0, -1), (0, 1)): F.px(x + dx, y - 3 + dy, pet if (dx, dy) != (0, 0) else "#fff4c0")
            F.px(x, y - 1, "#2e5a3a")
        img = F.img
    else:
        hierba_delante(img, MAGO_POS[0] - 4, MAGO_POS[0] + 116, MAGO_POS[1] + 146)
    halo(img, PIEDRA[0], PIEDRA[1], 9, "#e8f8ff", 0.7)
    magia(img)
    destellos(img, [(PIEDRA[0] + 1, PIEDRA[1] - 12, 3, "#ffffff"), (PIEDRA[0] - 14, PIEDRA[1] - 20, 1, "#fff4c8"),
                    (PIEDRA[0] + 16, PIEDRA[1] - 24, 2, "#e8f8ff"), (PIEDRA[0] - 30, PIEDRA[1] + 30, 1, "#fff4c8"),
                    (PIEDRA[0] + 24, PIEDRA[1] + 34, 1, "#e8f8ff")])
    if texto:
        tt = titulo(texto)
        cx_t = 96                                                            # centrado en el hueco de cielo de la izquierda
        x, y = cx_t - tt.width // 2, 14
        # un resplandor cálido detrás del título para despegarlo del cielo
        halo(img, cx_t, y + tt.height / 2, tt.width * 0.6, "#ffd08a", 0.28, aplasta=0.45)
        pega(img, tt, x, y)
        destellos(img, [(x + tt.width - 10, y + 6, 2, "#ffffff"), (x + 12, y + tt.height - 6, 1, "#fff4c8")])
    a = np.clip(img, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a, np.full((H, W), 255, np.uint8)]), "RGBA")


if __name__ == "__main__":
    texto = sys.argv[1] if len(sys.argv) > 1 else "Mago"
    UI.mkdir(parents=True, exist_ok=True)
    portada(texto).save(UI / "portada.png"); print(UI / "portada.png")
    portada(None).save(UI / "portada_sin_titulo.png"); print(UI / "portada_sin_titulo.png")
