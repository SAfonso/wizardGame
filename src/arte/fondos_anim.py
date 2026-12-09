# Animación mínima de los fondos F0-F4 (encargo de Sergio, 9-dic: «que no sea una imagen estática: si hay árboles, que
# las hojas se muevan un poco, o unos copos en un haz de luz…, o una mariposita en un arbusto, algo sencillo»).
# Este script lo deja todo listo para que el juego lo conecte sin pensar:
#   assets/sprites/hd/fondos/F*_copas.png   capas que se mecen (RGBA, 320x288, van encima del F*.png completo: al moverse
#                                           1 px no dejan hueco porque debajo está el mismo dibujo)
#   assets/sprites/hd/fondos/F*_<tira>.png  recortes opacos del fondo en varios fotogramas, en fila (agua de la fuente,
#                                           llama del pebetero, aurora); se pintan encima del fondo en (x, y)
#   assets/sprites/hd/fondos/anim/*.png     sprites pequeños en tiras horizontales de fotogramas iguales
#   assets/sprites/hd/fondos/anim.json      qué se mueve en cada fondo y cómo (ver «como» dentro del propio JSON)
#   build/revision/fondos_anim.gif          previsualización: simula anim.json tal cual lo haría el juego
# Todo sutil y lento, nada llamativo detrás del villano (las partículas se apagan dentro de la elipse «evita»).
# Uso: herramientas/py src/arte/fondos_anim.py            (genera todo y la previsualización)
#      herramientas/py src/arte/fondos_anim.py --solo-gif (solo la previsualización, con lo ya generado)
import rutas
import sys, json, math
import numpy as np
from PIL import Image
import fondos
from arte import rgb
from hd import tonos
from hd2 import Comp

DIR = rutas.SPRITES_HD / "fondos"
ANIM = DIR / "anim"
W, H = 320, 288
EVITA = [232, 112, 84, 78]                       # elipse detrás del villano (cx, cy, rx, ry): ahí no se ven partículas


# ---------------------------------------------------------------- sprites pequeños
def tira(frames):
    w, h = frames[0].size; o = Image.new("RGBA", (w * len(frames), h))
    for i, f in enumerate(frames): o.paste(f, (i * w, 0))
    return o


def lienzo(w, h): return np.zeros((h, w, 4), np.uint8)


def pon(a, x, y, c, al=255):
    if 0 <= x < a.shape[1] and 0 <= y < a.shape[0]:
        a[y, x, :3] = rgb(c); a[y, x, 3] = al


def img(a): return Image.fromarray(a, "RGBA")


def mariposa(alas, cuerpo="#2a1e2a"):
    """Mariposa vista desde arriba (11x9), 4 fotogramas: abiertas, a medias, cerradas, a medias. Ala de arriba grande
    e inclinada hacia fuera con una mancha oscura, la de abajo pequeña; el cuerpo, una rayita oscura en medio."""
    fr = []
    for k, ab in enumerate((1.0, 0.6, 0.0, 0.6)):
        C = Comp(11, 9)
        for d in (-1, 1):
            if ab > 0:
                ux = 5.5 + d * (0.8 + 2.0 * ab)
                arr = C.elipse(ux, 3.0, 0.6 + 2.0 * ab, 2.4, rot=-d * 0.5 * ab)
                C.pieza(arr, C.color(C.I_esfera(ux - 0.8, 2.2, 1 + 2.4 * ab, 2.8, spec=0.2), alas, dither=0), perfil=alas[-2])
                C.px([(ux + d * 0.6 * ab, 2.4)], alas[-1])
                lx = 5.5 + d * (0.7 + 1.3 * ab)
                C.pieza(C.elipse(lx, 6.0, 0.5 + 1.2 * ab, 1.5), C.color(C.I_esfera(lx, 5.4, 1 + 1.6 * ab, 2, spec=0.1) * 0.8, alas, dither=0), perfil=alas[-2])
            else:
                C.pieza(C.elipse(5.5 + d * 0.6, 2.6, 0.9, 2.4), C.color(C.I_esfera(5.0, 2, 1.4, 2.6), alas, dither=0), perfil=alas[-2])
        C.px([(5.5, y) for y in range(2, 8)], cuerpo); C.px([(4.5, 1), (6.5, 1)], cuerpo)
        fr.append(C.png())
    return tira(fr)


def hoja(ramp):
    """Hoja que cae dando vueltas (8x8), 4 fotogramas: plana, ladeada, de canto, ladeada al otro lado."""
    fr = []
    for k, (ang, esp) in enumerate(((0.3, 1.0), (1.1, 0.6), (1.9, 0.18), (2.7, 0.6))):
        C = Comp(8, 8)
        m = C.elipse(4, 4, 3.3, max(0.7, 1.7 * esp), rot=ang)
        C.pieza(m, C.color(C.I_borde(m, spec=0.2) * 0.7 + 0.2 * esp, ramp, dither=0), perfil=ramp[-1])
        if esp > 0.5: C.trazo([(4 - 2.4 * math.cos(ang), 4 - 2.4 * math.sin(ang)), (4 + 2.4 * math.cos(ang), 4 + 2.4 * math.sin(ang))], ramp[-2], solo=m)
        fr.append(Image.fromarray(C.final(sombras=False), "RGBA"))
    return tira(fr)


def paloma():
    """Paloma de perfil mirando a la izquierda (16x13), 4 fotogramas: de pie, baja la cabeza, picotea, la levanta."""
    CU = tonos(["#e6e8f0", "#bcbfcf", "#9496ac", "#6e7088", "#4c4e66"], 7)
    AL = tonos(["#a6a8bc", "#7c7e96", "#5a5c74", "#3e4056"], 5)
    fr = []
    for cab in ((4.0, 3.6), (3.2, 6.0), (3.0, 8.8), (4.4, 3.2)):
        C = Comp(16, 13)
        for x in (8.2, 10.2):                                              # patitas rosas
            C.pieza(C.capsula((x, 9.6), (x - 0.3, 11.6), 0.6), np.zeros((13, 16, 3), np.uint8) + np.array(rgb("#e07a8a"), np.uint8))
        C.pieza(C.capsula((11.6, 6.4), (15.0, 4.8), 1.6, 1.1), C.color(C.I_cil((11.6, 6.4), (15, 4.8), 1.6), AL, dither=0), perfil=AL[4])   # cola
        cu = C.elipse(9.4, 7.4, 4.8, 3.2, rot=-0.2)
        C.pieza(cu, C.color(C.I_esfera(8.6, 6.4, 5.2, 3.6, spec=0.2), CU, dither=0), perfil=CU[6])
        C.pieza(C.capsula((6.8, 6.6), cab, 2.0, 1.6), C.color(C.I_cil((6.8, 6.6), cab, 2.0, spec=0.3), CU, dither=0), perfil=CU[6])
        cuello = C.capsula((6.8, 6.8), (cab[0] + 1.0, cab[1] + 1.4), 1.7)
        C.tinte(cuello, "#5aa08a", 0.4); C.tinte(cuello & (C.yy > cab[1] + 1.6), "#9a6ab8", 0.35)
        C.pieza(C.elipse(cab[0], cab[1], 1.9, 1.7), C.color(C.I_esfera(cab[0] - 0.5, cab[1] - 0.6, 1.9, 1.7, spec=0.3), CU, dither=0), perfil=CU[6])
        C.pieza(C.elipse(10.0, 6.8, 3.0, 1.8, rot=-0.2), C.color(C.I_esfera(9.4, 6.2, 3.2, 2, spec=0.1), AL, dither=0), perfil=AL[3])   # ala
        C.px([(9.0, 7.0), (11.0, 7.4)], AL[3])
        C.px([(cab[0] - 2.2, cab[1] + 0.4)], "#d8b8a8"); C.px([(cab[0] - 0.4, cab[1] - 0.4)], "#ff8a3a")   # pico y ojo
        fr.append(C.png())
    return tira(fr)


def punto(n, tam, colores, radios):
    """Partícula redonda de 'tam' px: núcleo y halo tramado; por fotograma, (color núcleo, color halo, radio halo, alfa)."""
    fr = []
    c0 = (tam - 1) / 2
    for k in range(n):
        a = lienzo(tam, tam); nuc, hal, rh, al = colores[k]
        for y in range(tam):
            for x in range(tam):
                d = math.hypot(x - c0, y - c0)
                if d <= rh and rh > 0:
                    f = 1 - d / (rh + 0.5)
                    if (x + y) % 2 == 0 or f > 0.3: pon(a, x, y, hal, int(al * (0.35 + 0.5 * f)))
        r = radios[k]
        for y in range(tam):
            for x in range(tam):
                if math.hypot(x - c0, y - c0) <= r: pon(a, x, y, nuc, 255)
        fr.append(img(a))
    return tira(fr)


def estrellita(n, tam, nucleo, brazo, largos):
    """Destello en cruz que crece y se apaga: largos[k] = largo de los brazos en el fotograma k (0 = solo el punto)."""
    fr = []; c = tam // 2
    for k in range(n):
        a = lienzo(tam, tam); L = largos[k]
        if L >= 0: pon(a, c, c, nucleo)
        for j in range(1, L + 1):
            al = int(255 * (1 - (j - 1) / (L + 0.5)))
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)): pon(a, c + dx * j, c + dy * j, brazo, al)
        if L >= 2:
            for (dx, dy) in ((1, 1), (-1, 1), (1, -1), (-1, -1)): pon(a, c + dx, c + dy, brazo, 120)
        fr.append(img(a))
    return tira(fr)


def copo():
    """Copo de nieve (5x5), 4 fotogramas: gira y titila."""
    fr = []
    for k in range(4):
        a = lienzo(5, 5); pon(a, 2, 2, "#ffffff")
        brazos = ((1, 0), (-1, 0), (0, 1), (0, -1)) if k % 2 == 0 else ((1, 1), (-1, 1), (1, -1), (-1, -1))
        for dx, dy in brazos: pon(a, 2 + dx, 2 + dy, "#d8ecff", 200 if k != 3 else 140)
        fr.append(img(a))
    return tira(fr)


def brillo(r, color, n_pasos=5):
    """Resplandor redondo en escalones tramados (para pintar con mezcla 'lighter' y alfa que late)."""
    t = 2 * r + 1; a = lienzo(t, t)
    from arte import BAYER
    for y in range(t):
        for x in range(t):
            d = math.hypot(x - r, y - r) / r
            f = np.clip(1 - d, 0, 1) ** 1.6
            q = round(f * n_pasos + (BAYER[y % 4, x % 4] - 0.5) * 0.9) / n_pasos
            if q > 0: pon(a, x, y, color, int(255 * min(1, q)))
    return img(a)


def sprites():
    ANIM.mkdir(parents=True, exist_ok=True)
    S = {
        "mariposa": mariposa(tonos(["#fff6c0", "#ffd84a", "#f0a030", "#b86a1c", "#6a3a14"], 6)),
        "mariposa_azul": mariposa(tonos(["#f0fbff", "#a8dcff", "#5aa0e8", "#3a64b0", "#22306a"], 6)),
        "hoja": hoja(tonos(["#d8ec8a", "#9cc854", "#64983a", "#3a6424", "#223a16"], 6)),
        "hoja_otono": hoja(tonos(["#ffd890", "#f0a050", "#c8642e", "#8a3a20", "#4a2016"], 6)),
        "paloma": paloma(),
        "polen": punto(4, 3, [("#fff0b0", "#ffe080", 0, 0), ("#fff8d0", "#ffe890", 1, 110), ("#ffffff", "#fff0a0", 1, 170), ("#fff8d0", "#ffe890", 1, 110)], [0.5] * 4),
        "mota_luz": punto(4, 3, [("#ffe8a0", "#ffe0a0", 0, 0), ("#fff4c0", "#ffe8b0", 1, 90), ("#ffffff", "#fff0c0", 1, 150), ("#fff4c0", "#ffe8b0", 1, 90)], [0.5] * 4),
        "luciernaga": punto(4, 9, [("#4a6a2a", "#c8f060", 0, 0), ("#c8f060", "#c8f060", 2.5, 90), ("#f4ffb0", "#c8f060", 4, 170), ("#e0ff90", "#c8f060", 3, 120)], [0.5, 0.5, 1.0, 0.5]),
        "copo": copo(),
        "destello": estrellita(4, 9, "#ffffff", "#c8e8ff", [0, 1, 3, 1]),
        "brasa": punto(4, 5, [("#fff0a0", "#ff9a40", 2, 200), ("#ffd060", "#ff7a30", 2, 170), ("#ff9a40", "#e04a20", 1.5, 140), ("#e0602a", "#a83018", 1, 110)], [0.6, 0.6, 0.5, 0.5]),
        "chispa_violeta": estrellita(4, 7, "#fff0ff", "#d090ff", [0, 1, 2, 1]),
        "brillo_violeta": brillo(14, "#b060ff"),
        "brillo_cian": brillo(10, "#60f0e0"),
        "brillo_azul": brillo(16, "#60c8ff"),
        "brillo_ventana": brillo(18, "#c070ff"),
    }
    for k, im in S.items(): im.save(ANIM / f"{k}.png")
    return S


# ---------------------------------------------------------------- capas y recortes del fondo
def capa(F, nombre, k):
    m = F.capas[nombre]
    a = np.clip(F.img, 0, 255).astype(np.uint8); o = np.zeros((H, W, 4), np.uint8)
    o[m, :3] = a[m]; o[m, 3] = 255
    Image.fromarray(o, "RGBA").save(DIR / f"{k}_{nombre}.png")
    return f"{k}_{nombre}.png"


def recortes(fn, fases, k, nombre):
    """Dibuja el fondo con cada fase y guarda, en fila, el recorte mínimo que cambia (opaco)."""
    ims = [np.clip(fn(f).img, 0, 255).astype(np.uint8) for f in fases]
    dif = np.zeros((H, W), bool)
    for a in ims[1:]: dif |= np.any(a != ims[0], axis=2)
    ys, xs = np.where(dif)
    x0, x1, y0, y1 = max(0, xs.min() - 1), min(W, xs.max() + 2), max(0, ys.min() - 1), min(H, ys.max() + 2)
    fr = [Image.fromarray(a[y0:y1, x0:x1], "RGB").convert("RGBA") for a in ims]
    tira(fr).save(DIR / f"{k}_{nombre}.png")
    return {"archivo": f"{k}_{nombre}.png", "x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0), "fotogramas": len(fr)}


def generar():
    S = sprites()
    def spr(k):
        im = S[k]; n = 4 if im.width >= im.height * 3 else 1
        return {"sprite": f"anim/{k}.png", "w": im.width // n, "h": im.height, "fotogramas": n}
    datos = {
        "como": {
            "coordenadas": "En píxeles del PNG del fondo (320x288). En la escena lógica (160x144) se divide entre 2; el lienzo va a 2x, así que 1 px del PNG es 1 px real.",
            "orden": "fondo F*.png → recortes (tiras opacas) → capas que se mecen → pulsos → fijos → partículas → villano y todo lo demás.",
            "capas": "PNG de 320x288 que se pinta en (dx, dy) = round(amplitud * sin(2π (t / periodo + desfase))). Va encima del fondo completo, así que al moverse no deja huecos.",
            "recortes": "Tira de fotogramas opacos (w x h cada uno, en fila) que se pinta en (x, y) tapando ese trozo del fondo. modo 'bucle': cambia de fotograma cada 'seg' s. modo 'fundido': funde del fotograma i al i+1 en 'seg' s (globalAlpha) y vuelve a empezar.",
            "pulsos": "Resplandor que se pinta centrado en (x, y) con globalCompositeOperation = 'lighter' y alfa = min + (max - min) * (0.5 + 0.5 sin(2π (t / periodo + desfase))).",
            "fijos": "Sprite de tira (w x h por fotograma) con su esquina en (x, y). 'secuencia' = fotogramas en orden, cada uno 'seg' s; luego se repite. 'deriva' (si hay): se pasea en una elipse de radios [rx, ry] alrededor de (x, y) con ese periodo (con un poco de ocho: dy usa el doble de frecuencia). 'espejo': dibujar volteado en horizontal. Un -1 en la secuencia es «no se ve» (para destellos que salen de vez en cuando).",
            "particulas": "Mantener 'cantidad' vivas. Cada una nace en un punto al azar de 'zona' [x, y, w, h], con velocidad 'vel' [vx, vy] px/s ± 'vel_azar', vive 'vida' [min, max] s (y muere si sale de la pantalla), aparece y se apaga en 'fundido' s, hace 'vaiven' [amplitud px, periodo s] en horizontal si lo tiene y pasa sus fotogramas cada 'seg' s (empezando en uno al azar, o en el 0 si 'primer_fotograma' es 0). Si 'evita' es true, su alfa se multiplica por 0 dentro de la elipse 'evita_villano' (y sube suave en un margen de 12 px). Posiciones redondeadas a píxel entero.",
            "quieto": "Con prefers-reduced-motion no se anima nada: solo el F*.png.",
        },
        "evita_villano": EVITA,
    }
    # F0: la plaza
    F = fondos.f0(); F.png().save(DIR / "F0.png")
    d0 = {"capas": [{"archivo": capa(F, "copas", "F0"), "amplitud": [1, 0], "periodo": 5.0, "desfase": 0.0}],
          "recortes": [dict(recortes(fondos.f0, [0, 1, 2, 3], "F0", "fuente"), modo="bucle", seg=0.16)],
          "pulsos": [],
          "fijos": [dict(spr("paloma"), x=188, y=226, secuencia=[0, 0, 0, 0, 0, 1, 2, 1, 2, 1, 0, 0, 3, 3, 0, 0, 0, 0], seg=0.22, espejo=False),
                    dict(spr("paloma"), x=206, y=238, secuencia=[0, 0, 3, 3, 0, 0, 0, 0, 0, 0, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0], seg=0.2, espejo=True),
                    dict(spr("mariposa"), x=44, y=140, secuencia=[0, 1, 2, 1], seg=0.12, deriva={"radio": [12, 5], "periodo": 7.0})],
          "particulas": [dict(spr("hoja"), tipo="hoja", zona=[4, 30, 76, 40], cantidad=2, vel=[5, 9], vel_azar=[3, 2], vaiven=[5, 2.6], vida=[7, 11], fundido=0.8, seg=0.28, alfa=1.0, evita=True),
                         dict(spr("mota_luz"), tipo="mota de luz", zona=[10, 40, 140, 110], cantidad=8, vel=[1.5, -1.0], vel_azar=[1.5, 1.5], vaiven=[3, 5.0], vida=[4, 7], fundido=1.2, seg=0.35, alfa=0.8, evita=True)]}
    datos["F0"] = d0
    # F1: la pradera al atardecer
    F = fondos.f1()
    datos["F1"] = {"capas": [{"archivo": capa(F, "copas", "F1"), "amplitud": [1, 0], "periodo": 5.5, "desfase": 0.0}],
                   "recortes": [], "pulsos": [],
                   "fijos": [dict(spr("mariposa"), x=20, y=132, secuencia=[0, 1, 2, 1], seg=0.12, deriva={"radio": [10, 5], "periodo": 6.5}),
                             dict(spr("mariposa_azul"), x=160, y=196, secuencia=[0, 1, 2, 1], seg=0.14, deriva={"radio": [12, 4], "periodo": 8.0})],
                   "particulas": [dict(spr("polen"), tipo="polen", zona=[0, 100, 160, 150], cantidad=10, vel=[2.5, -1.2], vel_azar=[1.5, 1.2], vaiven=[3, 4.5], vida=[4, 8], fundido=1.2, seg=0.3, alfa=0.85, evita=True),
                                  dict(spr("hoja"), tipo="hoja", zona=[0, 10, 60, 40], cantidad=1, vel=[5, 9], vel_azar=[2, 2], vaiven=[5, 2.8], vida=[7, 11], fundido=0.8, seg=0.28, alfa=1.0, evita=True)]}
    # F2: el bosque viejo al anochecer
    F = fondos.f2()
    datos["F2"] = {"capas": [{"archivo": capa(F, "copas", "F2"), "amplitud": [1, 0], "periodo": 6.0, "desfase": 0.25}],
                   "recortes": [],
                   "pulsos": [dict(sprite="anim/brillo_cian.png", x=x, y=y, alfa=[0.15, 0.45], periodo=p, desfase=f) for (x, y, p, f) in
                              [(150, 210, 3.5, 0.0), (298, 245, 4.2, 0.4), (168, 183, 3.8, 0.7), (44, 173, 4.6, 0.2)]],
                   "fijos": [],
                   "particulas": [dict(spr("mota_luz"), tipo="mota en los haces de luz", zona=[20, 10, 110, 120], cantidad=9, vel=[1.2, 2.0], vel_azar=[1.0, 1.0], vaiven=[2, 5.0], vida=[5, 8], fundido=1.5, seg=0.35, alfa=0.85, evita=True),
                                  dict(spr("luciernaga"), tipo="luciérnaga", zona=[0, 140, 320, 140], cantidad=7, vel=[0, -1.5], vel_azar=[3, 2], vaiven=[6, 3.5], vida=[4, 7], fundido=1.0, seg=0.3, alfa=1.0, evita=True),
                                  dict(spr("hoja_otono"), tipo="hoja", zona=[0, 0, 140, 30], cantidad=1, vel=[4, 8], vel_azar=[2, 2], vaiven=[5, 2.8], vida=[8, 12], fundido=0.8, seg=0.3, alfa=1.0, evita=True)]}
    # F3: el paso helado de noche
    a3 = dict(recortes(fondos.f3, list(range(6)), "F3", "aurora"), modo="fundido", seg=1.6)
    datos["F3"] = {"capas": [], "recortes": [a3], "pulsos": [dict(sprite="anim/brillo_azul.png", x=296, y=262, alfa=[0.0, 0.35], periodo=4.0, desfase=0.0),
                                                              dict(sprite="anim/brillo_azul.png", x=190, y=232, alfa=[0.0, 0.3], periodo=5.0, desfase=0.5)],
                   "fijos": [dict(spr("destello"), x=x - 4, y=y - 4, secuencia=sq, seg=0.12) for (x, y, sq) in
                             [(298, 252, [0, 1, 2, 1, 0] + [-1] * 22), (186, 226, [-1] * 12 + [0, 1, 2, 1, 0] + [-1] * 14), (304, 268, [-1] * 6 + [0, 1, 2, 1, 0] + [-1] * 24), (110, 146, [-1] * 18 + [0, 1, 2, 1, 0] + [-1] * 9)]],
                   "particulas": [dict(spr("copo"), tipo="copo", zona=[0, -10, 320, 20], cantidad=22, vel=[-3, 9], vel_azar=[2, 3], vaiven=[4, 4.0], vida=[20, 34], fundido=1.0, seg=0.4, alfa=0.85, evita=True),
                                  dict(spr("destello"), tipo="escarcha que brilla en la nieve", zona=[0, 150, 320, 138], cantidad=3, vel=[0, 0], vel_azar=[0, 0], vida=[0.6, 0.6], fundido=0.1, seg=0.15, alfa=0.9, evita=True, primer_fotograma=0)]}
    # F4: las ruinas a medianoche
    l4 = dict(recortes(fondos.f4, [0, 1, 2, 3], "F4", "llama"), modo="bucle", seg=0.14)
    datos["F4"] = {"capas": [], "recortes": [l4],
                   "pulsos": [dict(sprite="anim/brillo_ventana.png", x=26, y=80, alfa=[0.1, 0.35], periodo=5.0, desfase=0.0),
                              dict(sprite="anim/brillo_azul.png", x=140, y=138, alfa=[0.1, 0.3], periodo=1.7, desfase=0.0)] +
                             [dict(sprite="anim/brillo_violeta.png", x=x, y=y, alfa=[0.0, 0.4], periodo=p, desfase=f) for (x, y, p, f) in
                              [(306, 236, 3.6, 0.0), (214, 278, 4.4, 0.5), (16, 214, 4.0, 0.25), (122, 44, 5.0, 0.7), (152, 76, 4.6, 0.1)]],
                   "fijos": [],
                   "particulas": [dict(spr("brasa"), tipo="brasa", zona=[0, 250, 320, 38], cantidad=8, vel=[1.5, -10], vel_azar=[2, 3], vaiven=[4, 3.0], vida=[5, 9], fundido=1.0, seg=0.4, alfa=0.9, evita=True),
                                  dict(spr("chispa_violeta"), tipo="mota violeta", zona=[0, 60, 320, 220], cantidad=7, vel=[0.5, -2.5], vel_azar=[1.5, 1.5], vaiven=[3, 4.0], vida=[3, 6], fundido=1.0, seg=0.25, alfa=0.9, evita=True)]}
    (DIR / "anim.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))
    print(DIR / "anim.json")
    return datos


# ---------------------------------------------------------------- simulación (lo mismo que tendrá que hacer el juego)
class Sim:
    def __init__(self, k, d, sem=1):
        self.k, self.d = k, d; self.r = np.random.RandomState(sem)
        self.base = Image.open(DIR / f"{k}.png").convert("RGBA")
        self.cache = {}; self.parts = [[] for _ in d["particulas"]]
        self.t = 0.0
        for i, p in enumerate(d["particulas"]):                              # arranca con la escena ya poblada
            for _ in range(p["cantidad"]): self.parts[i].append(self.nace(p, edad=True))

    def im(self, ruta):
        if ruta not in self.cache: self.cache[ruta] = Image.open(DIR / ruta).convert("RGBA")
        return self.cache[ruta]

    def fot(self, ruta, w, h, i):
        return self.im(ruta).crop((i * w, 0, (i + 1) * w, h))

    def nace(self, p, edad=False):
        z = p["zona"]; r = self.r
        vida = r.uniform(*p["vida"])
        return {"x": z[0] + r.uniform(0, z[2]), "y": z[1] + r.uniform(0, z[3]), "vx": p["vel"][0] + r.uniform(-1, 1) * p["vel_azar"][0],
                "vy": p["vel"][1] + r.uniform(-1, 1) * p["vel_azar"][1], "vida": vida, "edad": r.uniform(0, vida) if edad else 0.0,
                "f0": 0 if p.get("primer_fotograma") == 0 else r.randint(p["fotogramas"]), "fase": r.uniform(0, 1)}

    def paso(self, dt):
        self.t += dt
        for i, p in enumerate(self.d["particulas"]):
            nuevas = []
            for q in self.parts[i]:
                q["edad"] += dt; q["x"] += q["vx"] * dt; q["y"] += q["vy"] * dt
                if q["edad"] > q["vida"] or not (-20 < q["y"] < H + 20 and -20 < q["x"] < W + 20): q = self.nace(p)
                nuevas.append(q)
            self.parts[i] = nuevas

    def pinta(self):
        t = self.t; o = self.base.copy(); d = self.d
        for rc in d["recortes"]:
            n = rc["fotogramas"]
            if rc["modo"] == "bucle":
                o.alpha_composite(self.fot(rc["archivo"], rc["w"], rc["h"], int(t / rc["seg"]) % n), (rc["x"], rc["y"]))
            else:
                u = t / rc["seg"]; i = int(u) % n; f = u - int(u)
                a = self.fot(rc["archivo"], rc["w"], rc["h"], i); b = self.fot(rc["archivo"], rc["w"], rc["h"], (i + 1) % n)
                o.alpha_composite(Image.blend(a, b, f), (rc["x"], rc["y"]))
        for c in d["capas"]:
            s = math.sin(2 * math.pi * (t / c["periodo"] + c["desfase"]))
            o.alpha_composite(self.im(c["archivo"]), (int(round(c["amplitud"][0] * s)), int(round(c["amplitud"][1] * s))))
        arr = np.array(o).astype(float)
        for pu in d["pulsos"]:
            g = np.array(self.im(pu["sprite"])).astype(float); h_, w_ = g.shape[:2]
            al = pu["alfa"][0] + (pu["alfa"][1] - pu["alfa"][0]) * (0.5 + 0.5 * math.sin(2 * math.pi * (t / pu["periodo"] + pu["desfase"])))
            x0, y0 = pu["x"] - w_ // 2, pu["y"] - h_ // 2
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_)
            gg = g[ya - y0:yb - y0, xa - x0:xb - x0]
            arr[ya:yb, xa:xb, :3] = np.minimum(255, arr[ya:yb, xa:xb, :3] + gg[..., :3] * (gg[..., 3:4] / 255) * al)
        o = Image.fromarray(arr.astype(np.uint8), "RGBA")
        for fj in d["fijos"]:
            sq = fj["secuencia"]; i = sq[int(t / fj["seg"]) % len(sq)]
            if i < 0: continue
            x, y = fj["x"], fj["y"]
            if "deriva" in fj:
                a = 2 * math.pi * t / fj["deriva"]["periodo"]
                x += fj["deriva"]["radio"][0] * math.sin(a); y += fj["deriva"]["radio"][1] * math.sin(2 * a)
            s = self.fot(fj["sprite"], fj["w"], fj["h"], i)
            if fj.get("espejo"): s = s.transpose(Image.FLIP_LEFT_RIGHT)
            o.alpha_composite(s, (int(round(x)), int(round(y))))
        ex, ey, erx, ery = EVITA
        for i, p in enumerate(d["particulas"]):
            for q in self.parts[i]:
                al = p["alfa"] * min(1, q["edad"] / p["fundido"], (q["vida"] - q["edad"]) / p["fundido"])
                x = q["x"]
                if "vaiven" in p: x += p["vaiven"][0] * math.sin(2 * math.pi * (t / p["vaiven"][1] + q["fase"]))
                if p["evita"]:
                    dd = math.hypot((x - ex) / erx, (q["y"] - ey) / ery)
                    al *= min(1, max(0, (dd - 1) * max(erx, ery) / 12))
                if al <= 0.02: continue
                fi = (q["f0"] + int((q["edad"]) / p["seg"])) % p["fotogramas"]
                s = self.fot(p["sprite"], p["w"], p["h"], fi)
                if al < 1:
                    a = np.array(s); a[..., 3] = (a[..., 3] * al).astype(np.uint8); s = Image.fromarray(a, "RGBA")
                xi, yi = int(round(x - p["w"] / 2)), int(round(q["y"] - p["h"] / 2))
                if -p["w"] < xi < W and -p["h"] < yi < H: o.alpha_composite(s, (max(0, xi), max(0, yi)), (max(0, -xi), max(0, -yi)))
        return o


def gif(datos, seg=4.0, fps=10):
    from PIL import ImageDraw, ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    ks = ["F0", "F1", "F2", "F3", "F4"]
    nombres = {"F0": "F0 la plaza (tutorial)", "F1": "F1 la pradera", "F2": "F2 el bosque viejo", "F3": "F3 el paso helado", "F4": "F4 las ruinas"}
    sims = {k: Sim(k, datos[k], sem=i + 3) for i, k in enumerate(ks)}
    for s in sims.values():                                                  # que ya estén en marcha
        for _ in range(20): s.paso(0.1)
    cuadros = []; tiras = {k: [] for k in ks}
    for n in range(int(seg * fps)):
        hoja = Image.new("RGB", (3 * 330 + 10, 2 * 312 + 10), (28, 26, 36)); dr = ImageDraw.Draw(hoja)
        for j, k in enumerate(ks):
            s = sims[k]; im = s.pinta(); s.paso(1 / fps)
            x, y = 10 + (j % 3) * 330, 10 + (j // 3) * 312
            hoja.paste(im.convert("RGB"), (x, y + 18)); dr.text((x, y), nombres[k], font=f, fill="#e8e4f0")
            tiras[k].append(im.convert("RGB"))
        dr.text((10 + 2 * 330, 10 + 312 + 40), "Animación de los fondos", font=f, fill="#e8e4f0")
        dr.text((10 + 2 * 330, 10 + 312 + 62), "(simulada desde anim.json,", font=f, fill="#bcb6cc")
        dr.text((10 + 2 * 330, 10 + 312 + 80), "a tamaño real, 4 s en bucle)", font=f, fill="#bcb6cc")
        cuadros.append(hoja)
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    cuadros[0].save(rutas.REVISION / "fondos_anim.gif", save_all=True, append_images=cuadros[1:], duration=int(1000 / fps), loop=0, optimize=True)
    print(rutas.REVISION / "fondos_anim.gif")
    for k in ks:                                                             # uno por fondo, ampliado a 2x, para ver el detalle
        fr = [c.resize((640, 576), Image.NEAREST) for c in tiras[k]]
        fr[0].save(rutas.REVISION / f"fondos_anim_{k}.gif", save_all=True, append_images=fr[1:], duration=int(1000 / fps), loop=0, optimize=True)
    # y una tira fija de 4 momentos de cada fondo, por si el GIF no se ve
    t4 = Image.new("RGB", (4 * 330 + 10, 5 * 298 + 10), (28, 26, 36))
    for j, k in enumerate(ks):
        for i in range(4): t4.paste(tiras[k][i * len(tiras[k]) // 4], (10 + i * 330, 10 + j * 298))
    t4.save(rutas.REVISION / "fondos_anim_tira.png"); print(rutas.REVISION / "fondos_anim_tira.png")


if __name__ == "__main__":
    if "--solo-gif" in sys.argv: datos = json.loads((DIR / "anim.json").read_text())
    else: datos = generar()
    gif(datos)
