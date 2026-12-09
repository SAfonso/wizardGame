# Fondos VERTICALES para el móvil (Sergio, 9-dic: «La pantalla de juego debería ser toda la pantalla del móvil… debería
# estar todo integrado dentro de la misma pantalla de videojuego»). PNG de 320x640: los mismos cinco lugares de F0-F4
# (aprobados; fondos.py los sigue dibujando igual), extendidos hacia arriba (más cielo, copas o techo de bosque) y hacia
# abajo (más suelo en primer plano), sin estirar nada.
# Cómo se hace: el código de cada F* se vuelve a lanzar sobre un lienzo de 320x508 (el suelo sigue hasta abajo, con las
# plataformas en su sitio nuevo) y se pega en y >= OFF; encima (y < OFF) se pinta el cielo nuevo, que continúa las mismas
# fórmulas del cielo de F* (mismos degradados, halos y haces, en coordenadas de la vista) y añade nubes, estrellas o copas.
# Geometría (la usa jugabilidad; no cambiarla):
#   horizonte                 y ≈ 260 (128 + OFF)
#   plataforma del villano    centro (224, 330), rx 72, ry 16   (villanos de hasta ~170 px; los voladores, y 140-260)
#   plataforma del mago       centro (84, 548),  rx 84, ry 20   (el mago de espaldas, 112x144, en x 20-132, y 410-560)
#   zonas de interfaz         arriba y < 48 (barra), abajo y >= 570 (botón ancho): detalle tranquilo, valores apretados;
#                             y 48-140 puede llevar un bocadillo: sin brillos fuertes
# Salida: assets/sprites/hd/fondos/V0.png … V4.png, V*_<capa>.png, V*_<recorte>.png y anim_v.json (mismo formato que
# anim.json, en coordenadas de 320x640; reutiliza los sprites de anim/). Vista para Sergio: build/revision/fondos_verticales.png
# Uso: herramientas/py src/arte/fondos_v.py            todo: V0-V4, capas, recortes, anim_v.json, GIF y la vista
#      herramientas/py src/arte/fondos_v.py V1 V3      solo esos PNG
#      herramientas/py src/arte/fondos_v.py --hoja     solo la vista (con los PNG ya generados)
import rutas
import sys, math, json, contextlib
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import BAYER
import fondos as fo

W, HV = 320, 640
OFF = 132                                    # el F* baja 132 px (múltiplo de 4: el tramado no se desplaza)
HVISTA = HV - OFF                            # alto del lienzo en el que se vuelve a pintar el F*
VILLANO_V = (224, 330, 72, 16)
MAGO_V = (84, 548, 84, 20)
BARRA, BOTON, BOCADILLO = 48, 570, 140
DIR = rutas.SPRITES_HD / "fondos"
NUM = {"V0": "F0", "V1": "F1", "V2": "F2", "V3": "F3", "V4": "F4"}


def _malla(h):
    YY, XX = np.mgrid[0:h, 0:W].astype(float)
    return YY, XX, BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5


@contextlib.contextmanager
def lienzo(h, dy=0, extra=None):
    """Las herramientas de fondos.py pintan en un lienzo de 320 x h. dy: el YY que ven es (fila - dy) (para seguir hacia
    arriba, con y negativas, las fórmulas puras del cielo de F*: degradados, halos, haces, troncos)."""
    nombres = ("H", "YY", "XX", "BY", "ruido2", "VILLANO", "MAGO", "VIL_ZONA", "suaviza", "hierba", "flores", "chispas", "V")
    guarda = {k: getattr(fo, k) for k in nombres}
    YY, XX, BY = _malla(h)
    fo.H, fo.YY, fo.XX, fo.BY = h, YY - dy, XX, BY
    fo.ruido2 = lambda sem, s, w=W, h=h: guarda["ruido2"](sem, s, w, h)
    if extra: extra(fo, guarda)
    try:
        yield fo
    finally:
        for k, v in guarda.items(): setattr(fo, k, v)


def _vista(fo, g, gancho):
    """Lo que cambia al volver a pintar un F* en 320x508: las plataformas en su sitio nuevo, lo que va detrás del villano,
    y la hierba, las flores y las chispas, que se reparten en más suelo (misma densidad)."""
    dv, dm = VILLANO_V[1] - OFF - 172, MAGO_V[1] - OFF - 282          # cuánto baja cada plataforma en la vista
    fo.VILLANO = (VILLANO_V[0], VILLANO_V[1] - OFF, 72, 16)
    fo.MAGO = (MAGO_V[0], MAGO_V[1] - OFF, 84, 20)
    vx, vy = fo.VILLANO[:2]
    fo.VIL_ZONA = lambda x, y: (x - vx) ** 2 / 80 ** 2 + (y - (vy - 60)) ** 2 / 80 ** 2 < 1
    s0 = g["suaviza"]
    fo.suaviza = lambda F, cx=vx, cy=vy - 85, rx=74, ry=86, f=0.65, bruma=None: s0(F, cx, cy, rx, ry, f, bruma)

    def y0_antes(y0):                                                  # y0 que tenía esa llamada en F* (288 de alto)
        if abs(y0 - (fo.VILLANO[1] - 16)) < 1.5: return y0 - dv
        if abs(y0 - (fo.MAGO[1] - 20)) < 1.5: return y0 - dm
        return y0

    def hierba(F, zona, ramp, sem, n, alto=(3, 7), y0=fo.HZ, **k):
        y0a = y0_antes(y0)
        n = n * ((HVISTA - y0) / max(8, 288 - y0a)) ** (4 / 3)
        if y0a == y0: alto = (alto[0], alto[1] * 1.25)                 # el primer plano nuevo está más cerca
        return g["hierba"](F, zona, ramp, sem, n, alto, y0, **k)

    def flores(F, zona, colores, sem, n, y0=fo.HZ, **k):
        n = n * ((HVISTA - y0) / max(8, 288 - y0_antes(y0))) ** 1.25
        return g["flores"](F, zona, colores, sem, n, y0, **k)

    def chispas(F, n, sem, zona, *a, **k):
        return g["chispas"](F, int(n * HVISTA / 288), sem, zona, *a, **k)
    fo.hierba, fo.flores, fo.chispas = hierba, flores, chispas
    fo.V = gancho


def pinta_ext(F, m, ramp, oscuros, t, dither=1.0):
    """F.pinta con la rampa alargada por abajo con 'oscuros' (t < 0 los usa); los tonos de 'ramp' quedan igual."""
    k, e = len(ramp), len(oscuros)
    t = np.asarray(t, float)
    F.pinta(m, list(oscuros) + list(ramp), (t * (k - 1) + e) / (k + e - 1), dither)


def potencia(y, p):
    """y ** p que sigue hacia y negativas (para alargar los degradados del cielo por arriba)."""
    return np.sign(y) * np.abs(y) ** p


def tranquilo(img, y0, y1, f, oscurece=0.0, sube=True):
    """Detalle tranquilo y valores apretados entre y0 e y1 (zonas que tapa la interfaz): acerca cada píxel a la media
    de su entorno (el grano se queda, el contraste baja) y oscurece un poco. Funde en 16 px hacia dentro."""
    media = ndimage.gaussian_filter(img, (4, 4, 0))
    y = np.arange(img.shape[0], dtype=float)[:, None]
    if sube: w = np.clip((y1 - y) / 16, 0, 1) * (y >= y0)      # zona de arriba: entera hasta y1-16, se funde hasta y1
    else: w = np.clip((y - y0) / 16, 0, 1) * (y < y1)
    w = (w * f)[..., None]
    out = img * (1 - w) + media * w
    return out * (1 - oscurece * w / max(f, 1e-6))


# ======================================================================= cada fondo, en vertical
# Cada uno tiene: arriba_virtual (fórmulas del cielo de F*, que siguen por encima de y = 0 de la vista), arriba (lo nuevo
# del cielo, en coordenadas de 320x640), encima (lo que cruza la costura: copas, nubes), delante (lo nuevo del primer
# plano, dentro de la vista, antes de las plataformas) y las zonas tranquilas.

class Vertical:
    k = None

    def arriba_virtual(self, F, fo, fase): pass
    def arriba(self, F, fo, fase): pass
    def encima(self, F, fo, fase, capas): pass
    def delante(self, F, fo, loc): pass
    def camino(self, F, fo, loc): return None
    def fin(self, F, fo, loc): pass
    tranq_arriba = (0.45, 0.10)
    tranq_abajo = (0.45, 0.12)

    def pinta(self, fase=None):
        fn = fo.FONDOS[NUM[self.k]]

        def gancho(F, donde, loc):
            if donde == "delante": return self.delante(F, fo, loc)
            if donde == "fin": return self.fin(F, fo, loc)
            if donde == "camino": return self.camino(F, fo, loc)
        with lienzo(HVISTA, extra=lambda fo_, g: _vista(fo_, g, gancho)):
            Fv = fn(fase) if fase is not None else fn()
        vista, capas_v = Fv.img.copy(), dict(Fv.capas)
        with lienzo(HV, dy=OFF) as fo_:
            F = fo_.Fondo()
            self.arriba_virtual(F, fo_, fase)
        with lienzo(HV) as fo_:
            self.arriba(F, fo_, fase)
            F.img[OFF:] = vista
            capas = {}
            for n_, m in capas_v.items():
                if n_.startswith("_"): continue
                mm = np.zeros((HV, W), bool); mm[OFF:] = m; capas[n_] = mm
            self.encima(F, fo_, fase, capas)
            img = F.img
            fa, oa = self.tranq_arriba; fb, ob = self.tranq_abajo
            img = tranquilo(img, 0, BARRA + 8, fa, oa, sube=True)
            img = tranquilo(img, BOTON - 8, HV, fb, ob, sube=False)
            F.img = img
        return F, capas


def png(F):
    a = np.clip(F.img, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)]), "RGBA")


EVITA_V = [224, 240, 86, 104]                 # elipse detrás del villano (cx, cy, rx, ry): ahí no se ven partículas


def _capa(F, capas, nombre, k):
    m = capas[nombre]
    a = np.clip(F.img, 0, 255).astype(np.uint8); o = np.zeros((HV, W, 4), np.uint8)
    o[m, :3] = a[m]; o[m, 3] = 255
    Image.fromarray(o, "RGBA").save(DIR / f"{k}_{nombre}.png")
    return f"{k}_{nombre}.png"


def _recortes(lugar, fases, k, nombre):
    """Pinta el fondo vertical con cada fase y guarda, en fila, el recorte mínimo que cambia (opaco)."""
    from fondos_anim import tira
    ims = [np.clip(lugar.pinta(f)[0].img, 0, 255).astype(np.uint8) for f in fases]
    dif = np.zeros((HV, W), bool)
    for a in ims[1:]: dif |= np.any(a != ims[0], axis=2)
    ys, xs = np.where(dif)
    x0, x1, y0, y1 = max(0, xs.min() - 1), min(W, xs.max() + 2), max(0, ys.min() - 1), min(HV, ys.max() + 2)
    fr = [Image.fromarray(a[y0:y1, x0:x1], "RGB").convert("RGBA") for a in ims]
    tira(fr).save(DIR / f"{k}_{nombre}.png")
    return {"archivo": f"{k}_{nombre}.png", "x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0), "fotogramas": len(fr)}


def _spr(k):
    im = Image.open(DIR / "anim" / f"{k}.png"); n = 4 if im.width >= im.height * 3 else 1
    return {"sprite": f"anim/{k}.png", "w": im.width // n, "h": im.height, "fotogramas": n}


def _sube(lista, dy=OFF):
    """Coordenadas de anim.json (320x288) a las de la vista vertical (misma x, y + OFF)."""
    return [(x, y + dy) + tuple(r) for (x, y, *r) in lista]


def genera(k):
    from fondos_v_lugares import LUGARES                  # V0-V4, en su propio archivo
    F, capas = LUGARES[k]().pinta()
    DIR.mkdir(parents=True, exist_ok=True)
    png(F).save(DIR / f"{k}.png"); print(DIR / f"{k}.png")
    return F, capas


def generar_anim():
    """Todo: V0-V4, sus capas y recortes, y anim_v.json (mismo formato que anim.json; coordenadas de 320x640)."""
    from fondos_v_lugares import LUGARES
    import fondos_anim
    como = json.loads((DIR / "anim.json").read_text())["como"]
    como = {c: v.replace("320x288", "320x640").replace("F*", "V*") for c, v in como.items()}
    como["coordenadas"] = ("En píxeles del PNG del fondo vertical (320x640), con el mismo criterio que anim.json: 1 px del PNG es 1 px "
                           "del lienzo. Horizonte en y ≈ 260; plataforma del villano en (224, 330), la del mago en (84, 548).")
    datos = {"como": como, "evita_villano": EVITA_V}
    spr = _spr
    # V0: la plaza
    F, capas = genera("V0")
    datos["V0"] = {"capas": [{"archivo": _capa(F, capas, "copas", "V0"), "amplitud": [1, 0], "periodo": 5.0, "desfase": 0.0}],
                   "recortes": [dict(_recortes(LUGARES["V0"](), [0, 1, 2, 3], "V0", "fuente"), modo="bucle", seg=0.16)],
                   "pulsos": [],
                   "fijos": [dict(spr("paloma"), x=196, y=402, secuencia=[0, 0, 0, 0, 0, 1, 2, 1, 2, 1, 0, 0, 3, 3, 0, 0, 0, 0], seg=0.22, espejo=False),
                             dict(spr("paloma"), x=216, y=414, secuencia=[0, 0, 3, 3, 0, 0, 0, 0, 0, 0, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0], seg=0.2, espejo=True),
                             dict(spr("mariposa"), x=44, y=272, secuencia=[0, 1, 2, 1], seg=0.12, deriva={"radio": [12, 5], "periodo": 7.0}),
                             dict(spr("mariposa_azul"), x=270, y=540, secuencia=[0, 1, 2, 1], seg=0.14, deriva={"radio": [10, 4], "periodo": 8.0})],
                   "particulas": [dict(spr("hoja"), tipo="hoja", zona=[4, 162, 76, 40], cantidad=2, vel=[5, 9], vel_azar=[3, 2], vaiven=[5, 2.6], vida=[9, 14], fundido=0.8, seg=0.28, alfa=1.0, evita=True),
                                  dict(spr("mota_luz"), tipo="mota de luz", zona=[10, 172, 300, 360], cantidad=12, vel=[1.5, -1.0], vel_azar=[1.5, 1.5], vaiven=[3, 5.0], vida=[4, 7], fundido=1.2, seg=0.35, alfa=0.8, evita=True)]}
    # V1: la pradera
    F, capas = genera("V1")
    datos["V1"] = {"capas": [{"archivo": _capa(F, capas, "copas", "V1"), "amplitud": [1, 0], "periodo": 5.5, "desfase": 0.0}],
                   "recortes": [], "pulsos": [],
                   "fijos": [dict(spr("mariposa"), x=20, y=264, secuencia=[0, 1, 2, 1], seg=0.12, deriva={"radio": [10, 5], "periodo": 6.5}),
                             dict(spr("mariposa_azul"), x=240, y=426, secuencia=[0, 1, 2, 1], seg=0.14, deriva={"radio": [12, 4], "periodo": 8.0}),
                             dict(spr("mariposa"), x=296, y=520, secuencia=[0, 1, 2, 1], seg=0.13, deriva={"radio": [9, 4], "periodo": 7.2})],
                   "particulas": [dict(spr("polen"), tipo="polen", zona=[0, 232, 320, 330], cantidad=18, vel=[2.5, -1.2], vel_azar=[1.5, 1.2], vaiven=[3, 4.5], vida=[4, 8], fundido=1.2, seg=0.3, alfa=0.85, evita=True),
                                  dict(spr("hoja"), tipo="hoja", zona=[0, 90, 70, 60], cantidad=2, vel=[5, 9], vel_azar=[2, 2], vaiven=[5, 2.8], vida=[9, 14], fundido=0.8, seg=0.28, alfa=1.0, evita=True)]}
    # V2: el bosque
    F, capas = genera("V2")
    datos["V2"] = {"capas": [{"archivo": _capa(F, capas, "copas", "V2"), "amplitud": [1, 0], "periodo": 6.0, "desfase": 0.25}],
                   "recortes": [],
                   "pulsos": [dict(sprite="anim/brillo_cian.png", x=x, y=y, alfa=[0.15, 0.45], periodo=p, desfase=f) for (x, y, p, f) in
                              [(150, 342, 3.5, 0.0), (298, 377, 4.2, 0.4), (160, 341, 3.8, 0.7), (44, 305, 4.6, 0.2), (202, 432, 4.0, 0.55),
                               (244, 524, 3.6, 0.3), (24, 390, 4.4, 0.85)]],
                   "fijos": [],
                   "particulas": [dict(spr("mota_luz"), tipo="mota en los haces de luz", zona=[20, 142, 110, 120], cantidad=9, vel=[1.2, 2.0], vel_azar=[1.0, 1.0], vaiven=[2, 5.0], vida=[5, 8], fundido=1.5, seg=0.35, alfa=0.85, evita=True),
                                  dict(spr("luciernaga"), tipo="luciérnaga", zona=[0, 272, 320, 300], cantidad=14, vel=[0, -1.5], vel_azar=[3, 2], vaiven=[6, 3.5], vida=[4, 7], fundido=1.0, seg=0.3, alfa=1.0, evita=True),
                                  dict(spr("hoja_otono"), tipo="hoja", zona=[0, 110, 320, 40], cantidad=2, vel=[4, 8], vel_azar=[2, 2], vaiven=[5, 2.8], vida=[10, 16], fundido=0.8, seg=0.3, alfa=1.0, evita=True)]}
    # V3: el paso helado
    F, capas = genera("V3")
    a3 = dict(_recortes(LUGARES["V3"](), list(range(6)), "V3", "aurora"), modo="fundido", seg=1.6)
    datos["V3"] = {"capas": [], "recortes": [a3],
                   "pulsos": [dict(sprite="anim/brillo_azul.png", x=x, y=y, alfa=[0.0, a], periodo=p, desfase=f) for (x, y, a, p, f) in
                              [(296, 394, 0.35, 4.0, 0.0), (190, 364, 0.3, 5.0, 0.5), (276, 504, 0.35, 4.4, 0.25)]],
                   "fijos": [dict(spr("destello"), x=x - 4, y=y - 4, secuencia=sq, seg=0.12) for (x, y, sq) in
                             [(298, 384, [0, 1, 2, 1, 0] + [-1] * 22), (186, 358, [-1] * 12 + [0, 1, 2, 1, 0] + [-1] * 14), (304, 400, [-1] * 6 + [0, 1, 2, 1, 0] + [-1] * 24),
                              (110, 278, [-1] * 18 + [0, 1, 2, 1, 0] + [-1] * 9), (278, 494, [-1] * 3 + [0, 1, 2, 1, 0] + [-1] * 20)]],
                   "particulas": [dict(spr("copo"), tipo="copo", zona=[0, -10, 320, 20], cantidad=40, vel=[-3, 9], vel_azar=[2, 3], vaiven=[4, 4.0], vida=[50, 75], fundido=1.0, seg=0.4, alfa=0.85, evita=True),
                                  dict(spr("destello"), tipo="escarcha que brilla en la nieve", zona=[0, 282, 320, 288], cantidad=5, vel=[0, 0], vel_azar=[0, 0], vida=[0.6, 0.6], fundido=0.1, seg=0.15, alfa=0.9, evita=True, primer_fotograma=0)]}
    # V4: las ruinas
    F, capas = genera("V4")
    l4 = dict(_recortes(LUGARES["V4"](), [0, 1, 2, 3], "V4", "llama"), modo="bucle", seg=0.14)
    datos["V4"] = {"capas": [], "recortes": [l4],
                   "pulsos": [dict(sprite="anim/brillo_ventana.png", x=26, y=212, alfa=[0.1, 0.35], periodo=5.0, desfase=0.0),
                              dict(sprite="anim/brillo_azul.png", x=140, y=270, alfa=[0.1, 0.3], periodo=1.7, desfase=0.0)] +
                             [dict(sprite="anim/brillo_violeta.png", x=x, y=y, alfa=[0.0, 0.4], periodo=p, desfase=f) for (x, y, p, f) in
                              [(306, 368, 3.6, 0.0), (214, 410, 4.4, 0.5), (16, 346, 4.0, 0.25), (122, 176, 5.0, 0.7), (262, 528, 4.2, 0.35),
                               (196, 456, 3.8, 0.8), (318, 556, 4.6, 0.15)]],
                   "fijos": [],
                   "particulas": [dict(spr("brasa"), tipo="brasa", zona=[0, 470, 320, 120], cantidad=12, vel=[1.5, -10], vel_azar=[2, 3], vaiven=[4, 3.0], vida=[5, 9], fundido=1.0, seg=0.4, alfa=0.9, evita=True),
                                  dict(spr("chispa_violeta"), tipo="mota violeta", zona=[0, 192, 320, 400], cantidad=12, vel=[0.5, -2.5], vel_azar=[1.5, 1.5], vaiven=[3, 4.0], vida=[3, 6], fundido=1.0, seg=0.25, alfa=0.9, evita=True)]}
    (DIR / "anim_v.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    print(DIR / "anim_v.json")
    return datos


def gif(datos, seg=4.0, fps=10):
    """Previsualización: simula anim_v.json como lo haría el juego (el simulador de fondos_anim, a 320x640)."""
    import fondos_anim
    from PIL import ImageDraw, ImageFont
    fondos_anim.H, fondos_anim.EVITA = HV, EVITA_V
    ks = list(NUM)
    sims = {k: fondos_anim.Sim(k, datos[k], sem=i + 3) for i, k in enumerate(ks)}
    for s_ in sims.values():
        for _ in range(30): s_.paso(0.1)
    cuadros = []
    for n in range(int(seg * fps)):
        hoja = Image.new("RGB", (len(ks) * 330 + 10, HV + 20), (28, 26, 36))
        for j, k in enumerate(ks):
            hoja.paste(sims[k].pinta().convert("RGB"), (10 + j * 330, 10)); sims[k].paso(1 / fps)
        cuadros.append(hoja)
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    cuadros[0].save(rutas.REVISION / "fondos_verticales_anim.gif", save_all=True, append_images=cuadros[1:], duration=int(1000 / fps), loop=0, optimize=True)
    print(rutas.REVISION / "fondos_verticales_anim.gif")


ESCENAS = [("V0", "TUT2", "V0 · la plaza (tutorial)"), ("V1", "T01", "V1 · la pradera (fase 1)"), ("V2", "B_CICLOPE", "V2 · el bosque viejo (fase 2)"),
           ("V3", "C28", "V3 · el paso helado (fase 3)"), ("V4", "B_TORTUGA", "V4 · las ruinas (fase 4)")]


def escena(k, villano, zonas=True):
    im = Image.open(DIR / f"{k}.png").convert("RGBA")
    v = Image.open(rutas.sprite_hd(villano)); im.alpha_composite(v, (VILLANO_V[0] - v.width // 2, VILLANO_V[1] + 4 - v.height))
    m = Image.open(rutas.sprite_hd("MAGO")); im.alpha_composite(m, (20, 416))
    if zonas:
        capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); from PIL import ImageDraw
        d = ImageDraw.Draw(capa)
        d.rectangle((0, 0, W - 1, BARRA - 1), fill=(150, 150, 150, 120))
        d.rectangle((0, BOTON, W - 1, HV - 1), fill=(150, 150, 150, 120))
        for y in range(BARRA, BOCADILLO, 4): d.line((0, y, 3, y), fill=(150, 150, 150, 200)); d.line((W - 4, y, W - 1, y), fill=(150, 150, 150, 200))
        im.alpha_composite(capa)
    return im


def hoja():
    from PIL import ImageDraw, ImageFont
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    pad = 24; colw = 2 * W + 2 * pad
    Wt = pad + len(ESCENAS) * colw; Ht = 130 + 30 + HV * 2 + pad + 40 + HV + pad
    o = Image.new("RGBA", (Wt, Ht), (28, 25, 38, 255)); d = ImageDraw.Draw(o)
    d.text((pad, 18), "Fondos verticales para el móvil (320x640): los cinco lugares aprobados, extendidos hacia arriba y hacia abajo", font=f1, fill=(232, 228, 248))
    d.text((pad, 52), "Arriba, a 2x con el mago y un villano de su fase; abajo, a tamaño real (con y sin personajes). En gris, lo que tapará la interfaz: "
                      "barra (y < 48) y botón (y ≥ 570); la raya gris de los lados marca dónde puede salir un bocadillo (y 48–140).", font=f2, fill=(170, 164, 196))
    d.text((pad, 76), "Horizonte en y ≈ 260 · plataforma del villano en (224, 330) · plataforma del mago en (84, 548). Animación: anim_v.json "
                      "(previsualización en fondos_verticales_anim.gif).", font=f2, fill=(170, 164, 196))
    for j, (k, v, nombre) in enumerate(ESCENAS):
        x = pad + j * colw; y = 130
        d.text((x, y), nombre + f"  —  villano: {v}", font=f1, fill=(232, 228, 248))
        e = escena(k, v)
        o.alpha_composite(e.resize((2 * W, 2 * HV), Image.NEAREST), (x, y + 30))
        y2 = y + 30 + 2 * HV + pad
        d.text((x, y2), "tamaño real", font=f2, fill=(170, 164, 196))
        o.alpha_composite(e, (x, y2 + 24)); o.alpha_composite(Image.open(DIR / f"{k}.png").convert("RGBA"), (x + W + pad, y2 + 24))
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    o.save(rutas.REVISION / "fondos_verticales.png"); print(rutas.REVISION / "fondos_verticales.png")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--hoja": hoja()
    elif len(sys.argv) > 1:
        for k in sys.argv[1:]: genera(k)
    else:
        datos = generar_anim(); gif(datos); hoja()
