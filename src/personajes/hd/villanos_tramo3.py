# Villanos 19–25 (tramo 2, segunda mitad) a doble resolución, con el método de villanos_hd.py y las caras de dibujo
# (docs/estilo.md). Las variantes (V_*) parten de su base ya aprobada a 2x: misma forma y mismo material base, con
# otro matiz en sombras y reflejos y los detalles del material nuevo encima; nunca se recolorea el sprite entero.
# Las bases aprobadas no se tocan: aquí se copian o se llaman con parámetros cuyo valor por defecto las deja igual.
# Se registran en GUIONES de villanos_hd.py, así que se generan igual:
#   herramientas/py src/personajes/hd/villanos_hd.py V_CAZO_COBRE
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER, INK
from hd import tonos
from hd2 import Comp, union_I, mechon
from villanos_hd import (curva, ojo_dibujo, pinta, plano_color, _borde_hacia, _espina, voluta, HIERRO, MADERA, ROCA,
                         MUSGO, piedrecita, escarabajo, cara_escarabajo, HOJA, carambano, _bez, PIEL_M, PELO_M, CARA_M, COLM,
                         grietas_ardientes, lengua_viva)
from villanos_tramo2 import linea_arriba, sube, chispa, terrones

TINTA = "#17121f"


def manchas(C, m, cx, cy, rx, ry, rnd, sigma=1.0, umbral=1.0):
    """Placa de borde comido (para verdín, escarcha, barro): elipse deformada por ruido suave."""
    r = ndimage.gaussian_filter(np.array([[rnd.random() for _ in range(C.w)] for _ in range(C.h)]), sigma)
    r = (r - r.mean()) / r.std()
    d = np.sqrt(((C.xx - cx) / rx) ** 2 + ((C.yy - cy) / ry) ** 2)
    return m & (d + r * 0.3 < umbral), r


# ---------------------------------------------------------------- 25 V_CAZO_COBRE cazo de cobre (128x116)
COBRE = tonos(["#ffe2b8", "#ffb070", "#ee8646", "#d0622e", "#a84424", "#7c2c1c", "#521a14", "#2e0c0c"], 10)
VERDIN = tonos(["#c8f8dc", "#86dcb4", "#4eb48e", "#2e8a70", "#1c6052", "#0e3a34"], 7)


def verdin(C, m, pts, rnd, I=None):
    """Verdín: costra verde azulada que nace en las juntas, granulosa, con su punto de luz y alguna lágrima que baja."""
    for x, y, rx, ry, lagrima in pts:
        pl, r = manchas(C, m, x, y, rx, ry, rnd, 0.8)
        if not pl.any(): continue
        Iv = np.clip((I if I is not None else 0.6) * 0.7 + 0.25 + r * 0.12, 0, 1)
        col = C.color(Iv, VERDIN, dither=0.5)
        borde = pl & ~ndimage.binary_erosion(pl)
        C.rgb[pl] = col[pl]
        C.rgb[borde] = (C.rgb[borde] * 0.5 + np.array(rgb(VERDIN[4])) * 0.5).astype(np.uint8)
        grano = pl & (r > 1.0)
        C.rgb[grano] = rgb(VERDIN[0])
        if lagrima:
            ys = np.where(pl[:, int(x)])[0]
            if len(ys):
                for k in range(lagrima):
                    yy = ys.max() + 1 + k
                    if yy < C.h and m[yy, int(x)]:
                        f = 0.8 - 0.6 * k / lagrima
                        C.rgb[yy, int(x)] = (C.rgb[yy, int(x)] * (1 - f) + np.array(rgb(VERDIN[3])) * f).astype(np.uint8)


def cazo_cobre():
    C = Comp(128, 116); rnd = random.Random(25)
    # vapor: como el del cazo de hierro, sale de la rendija entre tapa y reborde
    voluta(C, [(18, 40), (13, 34), (11, 27), (14, 21), (12, 14)], 2.0, 5.6, [(9, 8, 3.6), (15, 4.5, 2.4), (10, 1.8, 1.3)], rnd)
    voluta(C, [(106, 32), (110, 27), (110, 21), (113, 15)], 1.8, 4.6, [(116, 9, 3.0), (111, 5, 1.8), (116, 2, 1.1)], rnd)
    # patas de hierro forjado (las mismas del cazo de hierro), con verdín donde se unen al cobre
    for x0 in (36, 62, 88):
        a, b = (x0, 84), (x0 - 1, 104)
        C.pieza(C.capsula(a, b, 4.4, 3.4), C.color(C.I_cil(a, b, 4.4, spec=0.35), HIERRO), perfil=HIERRO[9])
        C.pieza(C.elipse(x0 - 0.5, 96, 5.2, 2.2), C.color(C.I_esfera(x0 - 1, 95.4, 5.2, 2.2, spec=0.5), COBRE, dither=0), perfil=COBRE[9])
        C.pieza(C.elipse(x0 - 1, 108, 6.4, 3.4), C.color(C.I_esfera(x0 - 2, 107, 6.4, 3.4, spec=0.3), HIERRO), perfil=HIERRO[9])
        for dx in (-5, -1, 3):
            dm = C.capsula((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, 1)
            C.pieza(dm, C.color(C.I_cil((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, spec=0.4), HIERRO, dither=0), perfil=HIERRO[9])
        anillo = C.elipse(x0 - 0.5, 96, 5.2, 2.2)
        verdin(C, anillo, [(x0 + 1.5, 97, 3.2, 1.4, 0)], rnd)
    # el cuerpo: la misma panza, de cobre bruñido: reflejos dorados y rosados, sombras de vino y luz rebotada fría
    cuerpo = C.poly(curva([(18, 46), (40, 47), (64, 47.5), (88, 47), (110, 46), (115.5, 54), (116.5, 64), (113, 75),
                           (104, 85), (86, 91.5), (64, 93), (42, 91.5), (24, 85), (15, 75), (11.5, 64), (12.5, 54)], n=8))
    nx = np.clip((C.xx - 64) / 54, -0.98, 0.98); ny = np.clip((C.yy - 60) / 40, -0.95, 0.95)
    nz = np.sqrt(np.clip(1 - nx * nx * 0.9 - ny * ny * 0.6, 0.04, 1))
    I = C._I(nx, ny * 0.8, nz, spec=0.6, brillo=22) * 0.92
    I = I * (1 - 0.18 * np.clip((C.yy - 72) / 20, 0, 1))
    dt = ndimage.distance_transform_edt(cuerpo)
    filo = np.clip(1 - dt / 3.5, 0, 1) * np.clip(nx * 0.6 + ny * 0.9 - 0.25, 0, 1)
    I = I + 0.22 * filo
    col = C.color(np.clip(I, 0, 1), COBRE, dither=0.1)
    reb = cuerpo & (filo > 0.25)                                                    # la luz rebotada, verdosa
    col[reb] = (col[reb] * 0.6 + np.array(rgb(VERDIN[2])) * 0.4).astype(np.uint8)
    C.pieza(cuerpo, col, perfil=COBRE[9])
    # bruñido: el reflejo de la ventana, en dos trazos curvos nítidos, y el horizonte de la cocina en la panza
    C.trazo(curva([(24, 58), (28, 53.6), (36, 51.4)], 4, cerrada=False), "#fffaf0", solo=cuerpo)
    C.trazo(curva([(22, 64), (23, 61)], 3, cerrada=False), "#fffaf0", solo=cuerpo)
    C.trazo(curva([(30, 56.6), (36, 54)], 3, cerrada=False), COBRE[1], solo=cuerpo)
    # el destello del presumido: una estrellita sobre el brillo
    for x, y, L in ((33, 55, 3), (92, 58, 2)):
        C.px([(x + k, y) for k in range(-L, L + 1)] + [(x, y + k) for k in range(-L, L + 1)], "#fff4dc")
        C.px([(x, y)], "#ffffff")
    ab = C.elipse(60, 78, 4.4, 3.2)                                             # la misma abolladura, con su luz
    C.oscurece(ab & (C.xx > 59), 0.78); C.px([(57, 76), (58, 75)], COBRE[1])
    # remaches de la costura, con su corona de verdín
    for x in (24, 46, 82, 104):
        verdin(C, cuerpo, [(x + 0.6, 54.8, 3.6, 2.6, 4 if x in (46, 104) else 2)], rnd)
        C.pieza(C.elipse(x, 54, 1.8, 1.8), C.color(C.I_esfera(x - 0.5, 53.5, 1.8, 1.8, spec=0.8), COBRE, dither=0), perfil=COBRE[8])
    # el verdín también se agarra a la panza bajo el reborde, a trozos, y en la costura del fondo
    verdin(C, cuerpo, [(36, 49.5, 5, 1.8, 3), (88, 49.6, 4, 1.6, 2), (64, 91.0, 6, 1.4, 0)], rnd)
    # mango: el mismo, en su abrazadera (de cobre), con verdín en los remaches
    C.oscurece(C.elipse(110, 63, 5.5, 5) & cuerpo, 0.68)
    C.oscurece(C.elipse(109, 60.5, 3.5, 2.6) & cuerpo, 0.85)
    a_, b_ = (112, 57), (121.5, 53)
    mango = C.capsula(a_, b_, 3.6, 3.2)
    C.pieza(mango, C.color(C.I_cil(a_, b_, 3.6, spec=0.25), MADERA, dither=0.2), perfil=MADERA[6])
    C.trazo([(117, 53.2), (121, 51.6)], MADERA[5], solo=mango)
    C.trazo([(118, 56.2), (121, 55)], MADERA[5], solo=mango)
    C.px([(119.5, 54.2)], MADERA[6]); C.px([(119, 53.6)], MADERA[2])
    aro = C.elipse(124.6, 52.2, 2.2, 2.9) & ~C.elipse(124.6, 52.2, 0.9, 1.4)
    C.pieza(aro, C.color(C.I_esfera(124, 51.4, 2.2, 2.9, spec=0.5), COBRE, dither=0), perfil=COBRE[9])
    C.pieza(C.elipse(121.8, 52.9, 1.6, 3.1, rot=-0.4) & mango, C.color(C.I_esfera(121.4, 52.2, 2, 3.2, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
    placa = C.poly(curva([(107.5, 50.5), (111.5, 50.5), (113, 56), (112, 62), (108, 62.5), (106.5, 56.5)], n=6))
    C.pieza(placa, C.color(C.I_esfera(108, 54, 5.5, 7.5, spec=0.55), COBRE, dither=0.2), perfil=COBRE[9])
    collar = C.capsula((112.6, 56.8), (115.2, 55.8), 4.4, 4.2)
    C.pieza(collar, C.color(C.I_cil((112.6, 56.8), (115.2, 55.8), 4.4, spec=0.6), COBRE, dither=0.1), perfil=COBRE[9])
    verdin(C, placa | collar, [(110.4, 61, 3.0, 2.0, 0), (114.6, 59, 2.4, 1.6, 0)], rnd)
    for x, y in [(109.4, 52.6), (109.4, 60)]:
        C.pieza(C.elipse(x, y, 1.3, 1.3), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.3, 1.3, spec=0.9), COBRE, dither=0), perfil=COBRE[8])
    # reborde con labio
    borde = C.elipse(64, 44, 52, 7)
    C.pieza(borde, C.color(C.I_esfera(60, 40, 54, 10, spec=0.8), COBRE), perfil=COBRE[9])
    verdin(C, borde, [(20, 47.6, 5, 1.6, 0), (104, 47.4, 7, 1.6, 0), (70, 49.6, 5, 1.2, 0)], rnd)
    # la rendija y los ojos: el señorito te mira de frente, con los párpados a media asta (se sabe guapo)
    boca = C.elipse(64, 43.5, 46, 4.6) | (C.elipse(63, 38.5, 44, 7) & (C.yy < 43.5))
    C.pieza(boca, plano_color(C, "#0e0c14"))
    resplandor = C.elipse(64, 44, 36, 4)
    C.tinte(resplandor & boca, "#cc6a1a", 0.32)
    for x0, inc, s_ in ((48, 0.12, 1), (78, -0.12, -1)):
        y0 = 41.2; rx, ry = 7.0, 8.0
        globo = C.elipse(x0, y0, rx, ry, rot=inc) & boca
        C.pieza(globo, C.color(C.I_esfera(x0 - 2, y0 - 2, rx * 1.4, ry * 1.4, spec=0.1) * 0.5 + 0.5,
                               tonos(["#fff8e8", "#f0dcc0", "#c8a888"], 5), dither=0.2), perfil="#2a1a14")
        ix, iy = x0, y0 + 1.2                                                    # de frente: miran al mago
        iris = C.elipse(ix, iy, 4.8, 5.8) & globo
        t = 0.15 + 0.85 * (1 - np.clip((C.yy - (iy - 5)) / 9, 0, 1))
        C.pieza(iris, C.color(t, tonos(["#ffe27a", "#ffb43c", "#e86a1a", "#b8301a", "#6a1410"], 7), dither=0.3), perfil="#4a0e0a")
        C.pieza(C.elipse(ix, iy + 0.4, 2.2, 3.2) & globo, plano_color(C, "#1a0808"))
        C.pieza(C.elipse(ix - 1.8, iy - 0.6, 1.8, 1.7) & globo, plano_color(C, "#ffffff"))
        C.px([(ix + 1.8, iy + 2.6), (ix + 2.6, iy + 2.6)], "#fff4d0")
        # párpado de cobre bruñido, caído y recto: corta medio ojo y baja un poco hacia fuera (suficiencia)
        lid = globo & (C.yy < y0 - 2.4 + (C.xx - x0) * s_ * -0.14)
        C.pieza(lid, C.color(np.clip(0.95 - (C.yy - (y0 - ry)) / 7, 0, 1), COBRE, dither=0), perfil="#2a1a14")
        canto = lid & ~np.roll(lid, -1, axis=0)
        C.rgb[canto] = rgb("#1a0c0c")
        C.rgb[np.roll(canto, -1, axis=0) & lid] = rgb(COBRE[1])
    # tapa ladeada: disco con canto, ribete brillante y pomo de madera torneada; verdín en el canto y en el pomo
    tapa = C.elipse(62, 28.5, 48, 7.5, rot=-0.06)
    C.pieza(tapa, C.color(C.I_esfera(56, 22.5, 52, 14, spec=0.85), COBRE), perfil=COBRE[9])
    C.trazo([(18, 30.5), (60, 26.5), (106, 22.5)], "#fffaf0", solo=tapa)
    verdin(C, tapa, [(30, 34.4, 6, 1.4, 0), (96, 29.8, 5, 1.4, 0)], rnd)
    cup = C.elipse(62, 24.5, 22, 6)
    C.pieza(cup, C.color(C.I_esfera(58, 20.5, 24, 9, spec=0.85), COBRE), perfil=COBRE[9])
    C.trazo(curva([(46, 22.6), (54, 20.4), (62, 19.6)], 3, cerrada=False), "#fffaf0", solo=cup)
    verdin(C, cup, [(74, 29.0, 5, 1.2, 0)], rnd)
    pomo = C.capsula((62, 18.5), (62, 8.5), 3.2)
    C.pieza(pomo, C.color(C.I_cil((62, 18.5), (62, 8.5), 3.2, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 6.5, 5.4, 4), C.color(C.I_esfera(61, 5.5, 5.4, 4, spec=0.4), MADERA), perfil=MADERA[6])
    ar = C.elipse(62, 14.5, 4.4, 1.6)
    C.pieza(ar, C.color(C.I_esfera(61, 14, 4.4, 1.6, spec=0.6), COBRE, dither=0), perfil=COBRE[9])
    verdin(C, ar, [(63.6, 15.2, 2.6, 1.0, 0)], rnd)
    return C


GUIONES3 = {"V_CAZO_COBRE": cazo_cobre}


# ---------------------------------------------------------------- 20 V_CUBITO piedrecita helada (128x96)
HIELO_C = tonos(["#ffffff", "#e8f8ff", "#bce6fa", "#8cc8ee", "#5ea2d8", "#3c78b8", "#26508c", "#18325e"], 10)
NIEVE = tonos(["#ffffff", "#f2f8ff", "#d8e8f8", "#b4cae4", "#8aa2c8", "#647aa4"], 8)


def cubito():
    """La Piedrecita gruñona de T05, la misma roca y la misma cara, pero dormida en la nevera: las sombras se
    enfrían, el hielo la cubre en una costra vidriada con su brillo, la escarcha crece en aristas y cantos,
    le cuelgan carámbanos de las cejas y del canto, y la nieve le tapa el musgo. Gruñe igual, pero tiritando."""
    C = piedrecita(); rnd = random.Random(20); rs = np.random.RandomState(20)
    roca = np.zeros((C.h, C.w), bool); roca[:] = C.piezas[0][0]
    # 1) matiz frío: la roca sigue siendo roca (su luz y sus facetas), con las sombras azuladas y los claros blancos
    v = C.rgb.astype(float); lum = v.mean(axis=2, keepdims=True) / 255
    frio = np.array([0.80, 0.92, 1.12]); claro = np.array([235, 246, 255], float)
    nuevo = np.clip(v * frio * 0.9 + claro * np.clip(lum - 0.55, 0, 1) * 0.5 + np.array([4, 12, 26]), 0, 255)
    sin_ojos = roca.copy()
    for x0 in (46, 82): sin_ojos &= ~C.elipse(x0, 58.5, 10.6, 9.4)
    # toda la roca, también el párpado plano y la cuenca: los ojos se vuelven a pintar enteros en el paso 6
    C.rgb[roca] = nuevo[roca].astype(np.uint8)
    # 2) costra de hielo vidriado por arriba y por la izquierda: lámina translúcida con su canto y un brillo nítido
    costra = roca & (C.yy < 40 + (C.xx - 64) * 0.08 + 4 * np.sin(C.xx / 9)) | (roca & (C.xx < 20 + 3 * np.sin(C.yy / 4.5) + (C.yy - 40) * -0.08) & (C.yy < 74))
    costra &= sin_ojos
    I = np.clip(C.I_esfera(52, 26, 70, 54, spec=0.9, brillo=10), 0, 1)
    col = C.color(I, HIELO_C, dither=0.3)
    C.rgb[costra] = (C.rgb[costra] * 0.42 + col[costra] * 0.58).astype(np.uint8)
    canto = costra & ~ndimage.binary_erosion(costra | ~roca) & roca
    C.rgb[canto] = rgb(HIELO_C[1])
    C.rgb[np.roll(canto, 1, 0) & roca & ~costra] = rgb(HIELO_C[6])            # sombra del canto del hielo
    for pts in [[(24, 50), (30, 40), (40, 33)], [(14, 72), (16, 64)], [(70, 30), (80, 31)]]:
        C.trazo(curva(pts, 4, cerrada=False) if len(pts) > 2 else pts, "#ffffff", solo=costra)
    # 3) escarcha: plumitas blancas que crecen de las aristas y del contorno de arriba
    sil = roca & ~ndimage.binary_erosion(roca, iterations=2) & (C.yy < 80)
    ys, xs = np.where(sil)
    for k in rs.choice(len(xs), 70, replace=False):
        x, y = xs[k], ys[k]
        a = rnd.uniform(0, 2 * math.pi); L = rnd.uniform(1.4, 3.0)
        C.trazo([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], "#f4fbff", solo=roca)
    motas = roca & (rs.rand(C.h, C.w) < 0.012) & sin_ojos & (C.yy < 70)
    C.rgb[motas] = rgb("#f0f8ff")
    # 4) nieve que tapa el musgo: un gorro de bollos blandos con luz arriba; asoman dos hebras de musgo heladas
    gorro, Ig = union_I(C, [(42, 34, 6, 4.4), (50, 30, 8, 5.6), (60, 27.4, 9, 6.4), (70, 27.6, 9, 6.2), (80, 30.4, 8, 5.4),
                            (88, 35, 6, 4.2), (56, 35, 8, 5), (72, 35, 8, 5)], spec=0.25)
    C.pieza(gorro, C.color(np.clip(Ig * 0.75 + 0.3, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[7])
    for x, y, L, a in [(48, 37, 4, 2.0), (62, 39, 3.6, 1.6), (77, 38, 4, 1.2), (85, 36.6, 3, 1.0)]:    # hebras de musgo helado
        mechon(C, x, y, a, L, 1.3, tonos(["#d8f0e8", "#8cbca4", "#527e64", "#2e4a3a"], 6), "#2e4a3a")
    for x, y in [(54, 26.6), (66, 23.4), (76, 26), (46, 31)]: C.px([(x, y), (x + 1, y)], "#ffffff")
    C.trazo([(64, 24), (66, 16), (63, 12)], "#6a4a2c"); C.px([(66, 16), (68, 14)], "#e8f8ff"); C.px([(63, 12), (65, 18)], "#ffffff")
    # 5) carámbanos: cuelgan de las cejas (el ceño helado) y del canto de la roca
    for x, y, L, W in [(31.4, 52.2, 7, 1.7), (36, 53.2, 4.6, 1.3), (96.6, 52.2, 7, 1.7), (92, 53.2, 4.6, 1.3),
                       (11, 70, 7, 1.6), (14, 64, 4, 1.2), (117.6, 66, 6, 1.5)]:
        carambano(C, x, y, L, W)
    # 6) los ojos, los mismos de gruñón, ahora con el iris frío; y el tiritar: rayitas a los lados y los dientes
    #    que castañetean (una rayita de vibración bajo la boca)
    for x0, s in ((46, 1), (82, -1)):
        ojo_dibujo(C, x0, 58.5, 9.6, 8.4, ["#f4fcff", "#c8ecff", "#86c8f0", "#4a92d0", "#2a5a9e", "#142e5a"], s,
                   ceno=0.44, inclina=0.12, solo=roca, mira=(s * 0.8, 0.6), blanco=("#ffffff", "#e8f2fc", "#b4c4dc"))
    for d, x in ((-1, 4.6), (1, 123.4)):                                       # rayitas de tiritar a los lados
        for k in (0, 1):
            xx = x + d * k * 2.2
            C.trazo(curva([(xx, 54 + k), (xx + d * 1.0, 58 + k * 0.5), (xx, 62)], 3, cerrada=False), "#d8f0ff")
    for x in (52, 60, 68, 76):
        C.px([(x, 86.4), (x + 1, 85.6), (x + 2, 86.4)], "#e8f8ff")
    for i in range(len(C.piezas)):                                             # la gravilla, también escarchada
        m_, _ = C.piezas[i]
        if m_.sum() < 40 and (C.yy[m_] > 88).all():
            C.rgb[m_] = (C.rgb[m_] * 0.6 + np.array([200, 225, 245]) * 0.4).astype(np.uint8)
    return C


GUIONES3["V_CUBITO"] = cubito


# ---------------------------------------------------------------- 22 V_ESC_CRISTAL escarabajo de cristal (128x96)
CRISTAL = tonos(["#ffffff", "#f2dcff", "#d8a8ff", "#b878f4", "#9450dc", "#7036b8", "#4c2286", "#2c1254"], 10)
HOJA_V = tonos(["#ffffff", "#e6e8f2", "#bcbccc", "#9290aa", "#6c6290", "#4a3e70", "#2a2048"], 10)


def prisma(C, base, ang, L, W):
    """Un cristal: prisma de punta piramidal visto de lado; cara de la luz clara, la otra violeta, arista blanca."""
    ux, uy = math.cos(ang), math.sin(ang); px_, py_ = -uy, ux
    bx, by = base
    p = lambda a, b: (bx + ux * a + px_ * b, by + uy * a + py_ * b)
    pts = [p(0, -W), p(L * 0.72, -W), p(L, 0), p(L * 0.72, W), p(0, W)]
    m = C.poly(pts)
    lado = (C.xx - bx) * px_ + (C.yy - by) * py_
    a_ = (C.xx - bx) * ux + (C.yy - by) * uy
    luz_izq = (px_ * -0.7 + py_ * -0.7) > 0                                  # qué mitad mira a la luz
    cara_luz = (lado < 0) if luz_izq else (lado > 0)
    I = np.where(cara_luz, 0.82, 0.38) + np.clip(a_ / L, 0, 1) * 0.12 - (a_ > L * 0.72) * 0.08
    C.pieza(m, C.color(np.clip(I, 0, 1), CRISTAL, dither=0.25), perfil=CRISTAL[9])
    C.trazo([p(1, 0), p(L * 0.72, 0), p(L - 0.6, 0)], "#ffffff", solo=m)
    C.trazo([p(L * 0.72, -W + 0.5), p(L * 0.72, W - 0.5)], CRISTAL[2], solo=m)
    return m


def drusa(C, x, y, angs, rnd):
    """Un racimo de cristales que brotan de una grieta del caparazón: la chapa se abre en una boca oscura con el
    canto levantado, el violeta se refleja alrededor y los prismas salen de dentro."""
    cerca = C.elipse(x, y, 8, 6) & (C.dueno >= 0)
    C.tinte(cerca, "#b070f0", 0.22)
    boca = C.poly(curva([(x - 4.4, y + 0.6), (x - 1.6, y - 1.8), (x + 2.6, y - 1.4), (x + 4.6, y + 0.8), (x + 1.0, y + 2.6), (x - 2.4, y + 2.2)], 4))
    pinta(C, boca, plano_color(C, "#241634"))
    C.rgb[_borde_hacia(boca, 0, 1) & boca] = rgb("#e0d8f0")                    # el canto de abajo, levantado y con luz
    for a, L, W in angs:
        prisma(C, (x + math.cos(a) * -1.2, y + math.sin(a) * -1.2), a, L, W)


def desconchon(C, x, y, angs, rnd, cap, rx=7.6, ry=5.2):
    """Cristales que asoman de un desconchón de la chapa: un trozo de chapa saltado de borde mellado, con el grosor
    de la chapa a la vista (la pared de arriba a la izquierda en sombra, la de abajo a la derecha con luz), un labio
    levantado, grietas que salen de él y los prismas brotando de dentro, con su cara de la luz arriba a la izquierda
    y sombra de contacto sobre el fondo del agujero y la chapa."""
    rs = np.random.RandomState(rnd.randrange(10 ** 6))
    pts = []
    for k in range(11):
        a = 2 * math.pi * k / 11 + rs.uniform(-0.15, 0.15); r = 1 + rs.uniform(-0.28, 0.12) * (1 if k % 2 else 0.4)
        pts.append((x + math.cos(a) * rx * r, y + math.sin(a) * ry * r))
    hueco = C.poly(pts) & cap
    # la pared de la chapa, dentro del borde: arriba a la izquierda en sombra, abajo a la derecha con luz
    canto = hueco & ~ndimage.binary_erosion(hueco)
    sombra_c = canto & (((C.xx - x) / rx + (C.yy - y) / ry) < 0.2)
    pinta(C, hueco, C.color(np.clip(0.2 + (C.yy - y + ry) / (2 * ry) * 0.12, 0, 1), CRISTAL, dither=0.2))
    fondo = hueco & ~ndimage.binary_dilation(canto)
    C.rgb[fondo] = rgb("#1e1030")
    C.rgb[sombra_c] = rgb("#140a20")
    C.rgb[canto & ~sombra_c] = rgb(HOJA_V[3])
    C.rgb[canto & ~sombra_c & (((C.xx - x) / rx + (C.yy - y) / ry) > 0.9)] = rgb(HOJA_V[1])
    # alrededor: la chapa se ha abombado al saltar; borde de arriba a la izquierda claro, sombra hacia abajo a la derecha
    fuera = ndimage.binary_dilation(hueco, iterations=1) & ~hueco & cap
    C.rgb[fuera & (((C.xx - x) / rx + (C.yy - y) / ry) < -0.3) & (rs.rand(C.h, C.w) < 0.6)] = rgb(HOJA_V[1])
    C.oscurece(fuera & (((C.xx - x) / rx + (C.yy - y) / ry) > 0.6), 0.72)
    # grietas que salen del desconchón: surco oscuro y el labio de abajo con luz
    for a in (rs.uniform(2.6, 3.0), rs.uniform(-0.5, -0.1), rs.uniform(1.2, 1.7)):
        L = rs.uniform(3.5, 5.5); x0, y0 = x + math.cos(a) * rx * 0.95, y + math.sin(a) * ry * 0.95
        q = [(x0, y0), (x0 + math.cos(a + 0.4) * L * 0.5, y0 + math.sin(a + 0.4) * L * 0.5), (x0 + math.cos(a - 0.2) * L, y0 + math.sin(a - 0.2) * L)]
        C.trazo([(u + 0.8, v + 0.8) for u, v in q], HOJA_V[6], solo=cap & ~ndimage.binary_dilation(hueco))   # el lado en sombra
        C.trazo(q, HOJA_V[9], solo=cap & ~hueco)
    # los cristales, de dentro afuera: la base queda en el fondo del agujero
    for a, L, W in angs:
        prisma(C, (x + math.cos(a) * -0.4, y + 1.8 + math.sin(a) * -0.4), a, L, W)
    # el labio de chapa de abajo, levantado, tapa la base de los cristales: salen de dentro
    lab = C.poly([(x - rx * 0.95, y + ry * 0.15), (x - rx * 0.4, y + ry * 0.55), (x + rx * 0.3, y + ry * 0.6), (x + rx * 0.95, y + ry * 0.1),
                  (x + rx * 1.0, y + ry * 0.55), (x + rx * 0.4, y + ry * 1.15), (x - rx * 0.4, y + ry * 1.1), (x - rx * 1.0, y + ry * 0.6)]) & cap
    It = np.clip(0.85 - (C.yy - y - ry * 0.3) / (ry * 0.9) * 0.45 - (C.xx - x) / rx * 0.15, 0, 1)
    C.pieza(lab, C.color(It, HOJA_V, dither=0.2), perfil=HOJA_V[8])
    C.rgb[_borde_hacia(lab, 0, -1) & lab] = rgb(HOJA_V[0])


def esc_cristal():
    """El escarabajo de hojalata (T12 arreglado), la misma forma y la misma chapa, pulida como un espejo: los
    reflejos y las sombras tiran a violeta, y del caparazón le brotan drusas de cristales violeta. El Relumbrón
    presume: ojos violeta entornados de gusto, la mejilla subida, y la misma boquita de juguete, ufana."""
    rnd = random.Random(22)

    def encima(C, cap, pro):
        # espejo: reflejo de ventana nítido arriba a la izquierda y destellos
        for x, y, L in ((40, 30, 3), (90, 26, 2)):
            C.px([(x + k, y) for k in range(-L, L + 1)] + [(x, y + k) for k in range(-L, L + 1)], "#ffffff")
        C.trazo(curva([(33, 34), (36, 28), (42, 23)], 4, cerrada=False), "#ffffff", solo=cap)
        # drusas de cristal, por el canto alto de los élitros (como en el de antes) y una pequeña en el pronoto
        for x, y, angs in [(33, 31, [(-2.25, 17, 3.6), (-1.7, 12, 2.8), (-2.85, 9, 2.4)]),
                           (50, 22, [(-1.8, 15, 3.4), (-1.3, 10, 2.6), (-2.3, 9, 2.4)]),
                           (80, 22, [(-1.35, 15, 3.4), (-1.85, 10, 2.6), (-0.85, 9, 2.4)]),
                           (96, 32, [(-0.9, 17, 3.6), (-1.45, 12, 2.8), (-0.3, 9, 2.4)])]:
            drusa(C, x, y, angs, rnd)
        # en el centro de cada élitro, los cristales asoman de un desconchón de la chapa
        for x, y, angs in [(39, 50, [(-2.0, 11, 2.8), (-1.45, 8, 2.2), (-2.6, 7, 2.0)]),
                           (89, 50, [(-1.15, 11, 2.8), (-1.7, 8, 2.2), (-0.55, 7, 2.0)])]:
            desconchon(C, x, y, angs, rnd, cap)

    def cara(C, cab):
        for x0, s_ in ((56.4, 1), (71.6, -1)):
            mo = ojo_dibujo(C, x0, 81.6, 5.8, 6.6, ["#fbeaff", "#e0b0ff", "#b878f4", "#8a48d8", "#5a2496", "#2e1050"], s_,
                            ceno=0.26, inclina=-0.1, mejilla=0.22, almendra=0.2, iris_t=0.95, mira=(0.0, 0.2), pupila="#1a0830",
                            blanco=("#ffffff", "#f2eefa", "#c4bcd8"), linea=TINTA, solo=cab)
            linea_arriba(C, mo)
            # ceja de chapa arqueada y alta, por fuera: suficiencia
            ce = C.poly(curva([(x0 + s_ * 5.0, 75.0), (x0 + s_ * 1.0, 73.2), (x0 - s_ * 3.6, 72.0), (x0 - s_ * 6.8, 72.8),
                               (x0 - s_ * 4.0, 73.6), (x0 + s_ * 1.0, 74.8), (x0 + s_ * 4.6, 76.4)], 4)) & cab
            pinta(C, ce, C.color(np.clip(0.95 - (C.yy - 72) / 5, 0, 1), HOJA_V, dither=0))
            C.rgb[_borde_hacia(ce, 0, 1) | _borde_hacia(ce, 0, -1)] = rgb(HOJA_V[8])
        # boquita ufana: la misma sonrisa de juguete, ladeada hacia arriba por un lado
        boca = C.poly(curva([(57.6, 88.6), (61, 89.6), (64, 89.8), (68.4, 89.2), (71.8, 87.6), (70.6, 90.4), (67.6, 92.6), (63.6, 93.4), (59.4, 92.2)], 5)) & cab
        pinta(C, boca, C.color(np.clip(0.8 - (C.yy - 89) / 5, 0, 1), tonos(["#d0607a", "#a03050", "#601530", "#30081a"], 5), dither=0))
        leng = C.elipse(64.6, 92.4, 3.8, 1.7) & boca
        pinta(C, leng, C.color(C.I_esfera(63.6, 91.6, 3.8, 2.2, spec=0.3), tonos(["#ffa8bc", "#e8708e", "#b04068"], 5), dither=0))
        C.rgb[boca & ~ndimage.binary_erosion(boca) & (C.yy > 89.6)] = rgb(TINTA)
        C.trazo(curva([(57.2, 88.2), (61, 89.2), (64, 89.4), (68.4, 88.8), (72.2, 87.0)], 3, cerrada=False), TINTA)
        C.px([(56.6, 87.8), (72.8, 86.2)], TINTA)
        for x in (61.4, 65.0):
            di = C.poly([(x - 0.4, 89.4), (x + 2.8, 89.1), (x + 2.6, 91.6), (x + 1.2, 92.0), (x - 0.2, 91.6)])
            pinta(C, di, plano_color(C, "#f4f8ff"))

    return escarabajo({"cap": HOJA_V, "encima": encima, "cara": cara})


GUIONES3["V_ESC_CRISTAL"] = esc_cristal


# ---------------------------------------------------------------- 23 V_LIMO limo de la ciénaga (128x104), base T06
def limo():
    """La Gota de gelatina de T06: la misma forma, la misma gelatina translúcida con su canto claro y sus brillos,
    pero de la ciénaga: el verde se enturbia hacia el oliva y el pardo, abajo se posa el barro, y dentro flotan
    ramitas, una hoja podrida y burbujas de pantano; encima, lentejas de agua. Deja un rastro de baba al escurrirse.
    El Escurridizo mira de reojo, con ojos de pillo, y sonríe de medio lado."""
    from hd import HD, sin_tinta, K
    from hd2 import Comp
    L = HD(64 * K, 52 * K); rnd = random.Random(23)
    gel = tonos(["#e4ecb0", "#b4c474", "#8a9c50", "#66783a", "#46562a", "#28321a"], 9)
    # rastro de baba en el suelo, detrás: por donde ha venido escurriéndose
    rastro = L.E(52, 50.6, 11, 1.2) | L.E(60, 50.4, 4, 1.0)
    L.capa(L.volumen(rastro, gel[3:], dither=0.2), contorno=None)
    gota = L.P([(4, 50), (6, 34), (13, 20), (22, 11), (33, 8), (44, 12), (53, 22), (58, 36), (60, 50)])
    m, col = L.volumen(gota, gel, dither=0.35)
    L.capa((m, col))
    nucleo = L.E(32, 32, 16, 11) & m
    L.img[nucleo, :3] = (L.img[nucleo, :3] * 0.85).astype(np.uint8)
    borde = m & ~ndimage.binary_erosion(m, iterations=3) & (L.yy < 90)
    L.img[sin_tinta(L, borde), :3] = np.clip(L.img[sin_tinta(L, borde), :3] * 1.12 + 8, 0, 255).astype(np.uint8)
    # turbia: el barro se posa abajo, en nubes que se deshacen hacia arriba
    rr = ndimage.gaussian_filter(np.array([[rnd.random() for _ in range(L.w)] for _ in range(L.h)]), 2.0)
    rr = (rr - rr.mean()) / rr.std()
    fango = sin_tinta(L, m) & (L.yy > 74 - rr * 6)
    f = np.clip((L.yy - 70) / 30, 0, 1)[fango][:, None] * 0.55 + 0.15
    L.img[fango, :3] = (L.img[fango, :3] * (1 - f) + np.array(rgb("#4e3a20")) * f).astype(np.uint8)
    nube = sin_tinta(L, m) & (rr > 0.9) & (L.yy > 40)
    L.img[nube, :3] = (L.img[nube, :3] * 0.8 + np.array(rgb("#6a5a30")) * 0.2).astype(np.uint8)
    # lo que se ha tragado la ciénaga, visto a través: dos ramitas con nudos, una hoja podrida y grumos de barro
    C = Comp(L.w, L.h); C.rgb = L.img[..., :3].copy(); C.dueno = np.where(L.img[..., 3] > 0, 0, -1)
    dentro = m & ~ndimage.binary_dilation(~m, iterations=2)
    RAM = tonos(["#a88458", "#7a5a34", "#56381e", "#3a2414"], 6)
    for pts, r in [([(30, 82), (42, 78), (54, 74), (62, 75)], 1.5), ([(76, 86), (86, 80), (96, 78)], 1.3), ([(42, 78), (46, 73), (45, 69)], 0.9)]:
        P = curva(pts, 5, cerrada=False)
        for a, b in zip(P, P[1:]):
            seg = C.capsula(a, b, r) & dentro
            pinta(C, seg, C.color(C.I_cil(a, b, r, spec=0.1) * 0.8, RAM, dither=0))
        C.px([pts[1]], RAM[0])
    hojita = C.poly(curva([(88, 60), (94, 56), (100, 57), (96, 62), (90, 63)], 4)) & dentro
    pinta(C, hojita, C.color(C.I_borde(hojita) * 0.7 + 0.1, tonos(["#c8a050", "#9a7430", "#6a4c20", "#40301a"], 5), dither=0.2))
    C.trazo([(89, 61.4), (99, 57.4)], "#4a3418", solo=hojita)
    for x, y, r in [(22, 88, 2.4), (66, 90, 3.0), (100, 88, 2.2), (48, 90, 1.8)]:
        g = C.elipse(x, y, r * 1.3, r) & dentro
        pinta(C, g, C.color(C.I_esfera(x - 0.6, y - 0.6, r * 1.3, r, spec=0.1) * 0.7, tonos(["#8a6a3e", "#5e4426", "#3a2814"], 4), dither=0.2))
    # burbujas de pantano: turbias, con el canto claro y un punto de luz
    for x, y, r in [(40, 52, 2.6), (90, 46, 2.0), (74, 84, 2.4), (58, 30, 1.6), (104, 70, 1.8), (28, 64, 1.4), (80, 38, 1.2)]:
        b = C.elipse(x, y, r, r) & dentro
        pinta(C, b, plano_color(C, gel[3]))
        C.rgb[b & ~ndimage.binary_erosion(b)] = rgb(gel[1]); C.px([(x - r / 2, y - r / 2)], "#f4f8d8")
    # la cara: El Escurridizo. Ojos de pillo, almendrados y de reojo, el párpado de arriba entornado y bajando
    # hacia fuera, el de abajo subido por la sonrisa; iris de agua de charca; boca de medio lado
    IRIS = ["#f4f8c0", "#d8e070", "#a8b83a", "#788a24", "#4a5a18", "#26300c"]
    for x0, s in ((48.0, 1), (80.0, -1)):
        C.oscurece(C.elipse(x0 + 0.8, 51.6, 11.2, 12.0) & dentro, 0.86)
        mo = ojo_dibujo(C, x0, 50.0, 9.6, 10.0, IRIS, s, ceno=0.44, inclina=-0.3, mejilla=0.3, almendra=0.45, giro=-0.15,
                        pupila="#141a06", pupila_t=0.75, mira=(-3.2, 0.6), linea="#1a200a", rasgado=False,
                        blanco=("#f8fae4", "#e4e8c4", "#b8bc90"), solo=dentro)
        linea_arriba(C, mo, "#1a200a")
        # ceja de gelatina espesa, levantada por fuera: pillería
        ce = C.poly(curva([(x0 + s * 7.6, 41.4), (x0 + s * 2, 40.6), (x0 - s * 4, 38.6), (x0 - s * 9.6, 34.6), (x0 - s * 5.0, 33.6),
                           (x0 + s * 1.6, 35.6), (x0 + s * 7.4, 38.2)], 4)) & dentro
        pinta(C, ce, C.color(np.clip(0.5 - (C.yy - 33.6) / 10, 0, 1), gel, dither=0))
        C.rgb[_borde_hacia(ce, 0, -1) & ce] = rgb(gel[2])
    bo = C.poly(curva([(54.0, 70.0), (60.0, 71.2), (66.0, 70.6), (72.0, 67.4), (73.2, 69.0), (70.0, 72.8), (63.0, 74.6), (57.0, 73.2)], 5)) & dentro
    pinta(C, bo, plano_color(C, "#1e2210"))
    C.rgb[bo & ~ndimage.binary_erosion(bo)] = rgb("#0e1206")
    C.px([(73.6, 66.8), (74.4, 66.0)], "#1a200a"); C.px([(52.6, 69.8)], "#1a200a")
    diente = C.poly([(66.0, 70.8), (68.6, 70.0), (68.0, 72.2), (66.6, 72.4)]) & bo
    pinta(C, diente, plano_color(C, "#f0f0d8"))
    L.img[..., :3] = C.rgb
    # brillos especulares nítidos, como en la gelatina (la baba brilla igual), algo más sucios
    L.trazo([(28, 42), (31, 37), (35, 33), (39, 30), (43, 27)], "#f4f8dc")
    L.trazo([(29, 44), (32, 39), (36, 35)], "#d0dc98")
    L.trazo([(60, 22), (66, 21)], "#f4f8dc")
    L.trazo([(98, 40), (104, 50), (108, 62)], "#b8c47c")
    # lentejas de agua por encima, como en la ciénaga: puntitos verdes vivos con su luz
    for x, y in [(52, 23), (58, 19.5), (63, 17.6), (70, 17.6), (76, 19.4), (82, 22), (47, 27), (88, 26)]:
        L.capa(L.volumen(L.elipse(x, y, 1.8, 1.2), tonos(["#d8f080", "#8ec040", "#4e8424"], 4), dither=0), contorno="#2a3a14")
    # goterón de baba que resbala y una hebra de alga que cuelga del lado
    gote = L.poly([(115, 76), (118, 76), (118.5, 84), (117, 87), (115.5, 84)])
    L.capa(L.volumen(gote, gel[1:], dither=0.1), contorno=None)
    charco = L.E(32, 50.5, 30, 1.6)
    L.capa(L.volumen(charco, tonos(["#7a7040", "#5a5230", "#3e3820"], 4), dither=0.2), contorno=None)
    for x, y in [(9, 48), (57, 47)]:
        L.capa(L.volumen(L.E(x, y, 1.5, 1.8), gel[1:], dither=0.1))
    return L


GUIONES3["V_LIMO"] = limo


# ---------------------------------------------------------------- 19 V_MURC_BRASAS murciélago de brasas (128x96), base T08
CARBON = tonos(["#c08060", "#8a5444", "#643836", "#48262a", "#341a20", "#241218", "#160a10"], 12)
BRASA = tonos(["#fff4b0", "#ffd860", "#ffa030", "#f06a1e", "#c43a18", "#7a1e12"], 8)


def grietas_juntas(C, corte, memb):
    """Las juntas entre placas de carbón, al rojo: núcleo amarillo, borde naranja y un halo que tiñe la placa."""
    br = corte & memb
    d = ndimage.distance_transform_edt(~br); halo = memb & (d < 3) & ~br
    f = np.clip(1 - d / 3, 0, 1)[halo] * 0.5
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb("#d8401a")) * f[:, None]).astype(np.uint8)
    C.rgb[br] = rgb("#ff8a2a")
    nuc = br & (np.roll(br, 1, 0) | np.roll(br, 1, 1)) & (np.roll(br, -1, 0) | np.roll(br, -1, 1))
    C.rgb[nuc] = rgb("#ffd060")


def gota_brasa(C, x, y, L, W, curv=0.0):
    """Gota de brasa que cuelga de la punta: costra oscura arriba, se enciende hacia la punta, que gotea luz."""
    r_fn = lambda t: W * (0.7 + 0.6 * math.sin(math.pi * min(1, t * 1.25))) * (1 - t) ** 0.4 + 0.3
    m, T, D = _espina(C, [(x, y), (x + curv * 0.3, y + L * 0.5), (x + curv, y + L)], r_fn)
    if not m.any(): return m
    I = np.clip(T * 0.85 - D * 0.35 - 0.05, 0, 1)
    C.pieza(m, C.color(I, BRASA[::-1], dither=0.2), perfil="#3a1410")
    costra = m & (T < 0.45) & (D > 0.35)
    C.rgb[costra] = (C.rgb[costra] * 0.5 + np.array(rgb(CARBON[5])) * 0.5).astype(np.uint8)
    C.px([(x + curv - 0.4, y + L - 1.6)], "#fff4b0")
    return m


def murc_brasas():
    """El Murciélago de escarcha de T08, la misma forma y el mismo pelaje, con alas de ascuas: las facetas de hielo
    son ahora placas de carbón con la costra oscura y las juntas al rojo, el calor sale de los huesos, de las puntas
    cuelgan gotas de brasa en vez de carámbanos y va soltando chispas. El pelo recibe la luz naranja por abajo y
    lleva tizne. Cara de la familia (los mismos ojos rasgados de burla), con el iris de brasa y la cara tiznada."""
    C = Comp(128, 96); rnd = random.Random(8); rs = np.random.RandomState(8); rnd2 = random.Random(19)
    huesos_todos = []
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        hombro = (X(10), 44); codo = (X(28), 25)
        puntas = [(X(62), 13), (X(61), 39), (X(49), 58), (X(32), 63)]
        # el ala entera es de hielo: borde de ataque por el brazo y festones cóncavos entre los dedos
        borde = [hombro, (X(19), 31), codo] + _bez(codo, (X(46), 14), puntas[0], 8)[1:]
        for a, b, tira in [(puntas[0], puntas[1], 0.32), (puntas[1], puntas[2], 0.34), (puntas[2], puntas[3], 0.36)]:
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            borde += _bez(a, (mx + (codo[0] - mx) * tira, my + (codo[1] - my) * tira), b, 8)[1:]
        borde += _bez(puntas[3], (X(22), 52), (X(9), 56), 8)[1:]
        memb = C.poly(borde)
        # facetas: cada trozo de hielo tiene su plano y su luz; el conjunto, más claro arriba a la izquierda
        sem = []
        while len(sem) < 11:
            px_, py_ = rnd.uniform(64 + min(d * 10, d * 63), 64 + max(d * 10, d * 63)), rnd.uniform(12, 62)
            if memb[int(py_), int(px_)]: sem.append((px_, py_))
        dist = np.stack([np.hypot(C.xx - sx_, (C.yy - sy_) * 1.25) for sx_, sy_ in sem])
        lab = np.argmin(dist, axis=0)
        I = np.zeros((96, 128))
        for k in range(len(sem)):
            nx, ny = rnd.uniform(-0.7, 0.5), rnd.uniform(-0.7, 0.5)
            I[lab == k] = C._I(np.array(nx), np.array(ny), np.array(1.0))
        G = C.I_esfera(64 + d * 30, 26, 40, 40)
        lejos = np.clip((C.yy - 20) / 44, 0, 1)
        I = np.clip(I * 0.45 + G * 0.35 + 0.18 - lejos * 0.12, 0, 1)
        calor = np.clip(1.0 - ndimage.distance_transform_edt(~(C.capsula(hombro, codo, 2) | np.any([C.capsula(codo, p_, 1) for p_ in puntas], axis=0))) / 9, 0, 1)
        C.pieza(memb, C.color(np.clip(I * 0.75 + 0.05, 0, 1), CARBON, dither=0.3), perfil=CARBON[10])
        cal = memb & (calor > 0.05)
        fc = (calor[cal] * 0.55)[:, None]
        C.rgb[cal] = (C.rgb[cal] * (1 - fc) + np.array(rgb('#e8501c')) * fc).astype(np.uint8)
        # aristas: la de arriba de cada faceta, encendida; debajo, una línea de sombra que le da canto
        corte = memb & ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, d, 1)))
        corte &= ndimage.binary_erosion(memb, iterations=1)
        bajo = np.roll(corte, 1, 0) & memb & ~corte
        C.rgb[bajo] = (C.rgb[bajo] * 0.72).astype(np.uint8)
        grietas_juntas(C, corte & (rs.rand(96, 128) < 0.92), memb)
        # la luz que atraviesa el hielo: rayas finas en diagonal dentro de algunas facetas
        for k in rnd.sample(range(len(sem)), 6):
            sx_, sy_ = sem[k]
            raya = (lab == k) & memb & (np.abs((C.xx - sx_) + (C.yy - sy_) * 1.1) < 0.6) & (np.hypot(C.xx - sx_, C.yy - sy_) < 5)
            C.rgb[raya] = rgb(CARBON[2])
        # canto del borde de salida: un hilo claro, el hielo es más fino ahí y deja pasar la luz
        filo = memb & ~ndimage.binary_erosion(memb) & ~ndimage.binary_dilation(C.capsula(hombro, codo, 3) | C.capsula(codo, puntas[0], 3))
        C.rgb[filo & (C.yy > 30)] = rgb('#ff9a3c')
        # huesos: brazo y dedos de piel violeta, y la escarcha creciendo desde ellos hacia la membrana
        huesos = [(hombro, codo, 2.8, 2.2)] + [(codo, p_, 1.9, 0.9) for p_ in puntas]
        cerca = np.zeros((96, 128), bool)
        for a, b, r0, r1 in huesos:
            cerca |= C.capsula(a, b, r0 + 2.6, r1 + 1.6)
        cerca &= memb
        ruido = rs.rand(96, 128)
        dd = ndimage.distance_transform_edt(~np.any([C.capsula(a, b, r0, r1) for a, b, r0, r1 in huesos], axis=0))
        esc = cerca & (ruido < np.clip(1.1 - dd / 3.2, 0, 1))
        C.rgb[esc] = (C.rgb[esc] * 0.45 + np.array(rgb('#ff8a2a')) * 0.55).astype(np.uint8)
        # helechos de escarcha: ramitas cortas que salen de los huesos en ángulo
        for a, b, r0, r1 in huesos[1:]:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            for t in (0.3, 0.52, 0.74):
                bx, by = a[0] + ux * L * t, a[1] + uy * L * t
                for lado in (-1, 1):
                    vx, vy = ux * 0.6 - uy * lado * 0.8, uy * 0.6 + ux * lado * 0.8
                    lr = 4.2 - t * 2.2
                    C.trazo([(bx, by), (bx + vx * lr, by + vy * lr)], '#ffc050', solo=memb & ~C.capsula(a, b, r0, r1))
        for a, b, r0, r1 in huesos:
            C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, max(r0, 1.2), spec=0.3), PIEL_M, dither=0), perfil=PIEL_M[8])
        for a, b, r0, r1 in huesos:                                             # escarcha que se agarra al hueso, arriba
            for t in np.linspace(0.15, 0.95, 7):
                x_, y_ = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - (r0 + (r1 - r0) * t) * 0.6
                if rnd.random() < 0.7: C.px([(x_, y_)], '#ffb048')
        # el pulgar con su uña, un gancho que sube del codo
        un = C.poly(curva([(codo[0] - d * 1.6, codo[1] + 0.5), (codo[0] - d * 1.2, codo[1] - 4), (codo[0] + d * 0.4, codo[1] - 7.5), (codo[0] + d * 1.4, codo[1] - 3), (codo[0] + d * 1.8, codo[1] + 0.5)], 5))
        C.pieza(un, C.color(C.I_esfera(codo[0] - 1, codo[1] - 4, 3, 5, spec=0.4), tonos(["#f4eee4", "#d0c4b4", "#9a8a7c", "#5e5048"], 6), dither=0), perfil="#3a2e30")
        # carámbanos: cuelgan de las puntas y de los festones
        for (x_, y_), L, W in [(puntas[1], 11, 2.2), (puntas[2], 13, 2.5), (puntas[3], 10, 2.1),
                               ((X(56), 42.5), 6, 1.5), ((X(41), 55.5), 7, 1.6), ((X(26), 58.5), 5, 1.3)]:
            gota_brasa(C, x_, y_ - 1, L * 0.5, W * 0.85, curv=-d * 0.6)
    # cuerpo de pelaje en mechones, patitas con garras
    cuerpo = C.elipse(64, 52, 12, 14)
    C.pieza(cuerpo, C.color(C.I_esfera(61, 48, 13, 15, spec=0.1), PELO_M), perfil=PELO_M[8])
    for k in range(44):
        x = 64 + rnd.uniform(-10, 10); y = 40 + rnd.uniform(0, 24)
        mechon(C, x, y, math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(3, 5), 1.4, PELO_M, PELO_M[7], solo=cuerpo)
    pecho = C.elipse(64, 54, 6, 7) & cuerpo                                         # pechera más clara
    C.tinte(pecho, CARA_M[2], 0.4)
    for d in (-1, 1):
        a, b = (64 + d * 5, 63), (64 + d * 6, 70)
        C.pieza(C.capsula(a, b, 1.7, 1.4), C.color(C.I_cil(a, b, 1.7), PIEL_M, dither=0), perfil=PIEL_M[8])
        for k in (-1, 0, 1):
            g = C.poly(curva([(b[0] + k * 1.3 - 0.6, 70.5), (b[0] + k * 1.6, 73.6), (b[0] + k * 1.3 + 0.7, 70.5)], 3))
            C.pieza(g, plano_color(C, "#e0d6c8"), perfil="#5e5048")
    # orejas grandes y puntiagudas, con el interior en sombra y una pizca de escarcha en la punta
    for d in (-1, 1):
        o = C.poly(curva([(64 + d * 3, 26), (64 + d * 9, 13), (64 + d * 16.5, 4), (64 + d * 16, 16), (64 + d * 13.5, 29)], 6))
        C.pieza(o, C.color(C.I_borde(o, spec=0.2) * 0.8 + C.I_esfera(64 + d * 10, 12, 10, 14) * 0.25, PIEL_M), perfil=PIEL_M[8])
        oi = C.poly(curva([(64 + d * 6.5, 25), (64 + d * 11, 14), (64 + d * 15, 8.5), (64 + d * 14.2, 17), (64 + d * 12, 26)], 5)) & o
        C.pieza(oi, C.color(C.I_borde(oi) * 0.6, tonos(["#8a6a9e", "#5e4474", "#3a2650", "#22142e"], 6)), perfil=PIEL_M[8])
        C.tinte(oi & (C.yy > 12), '#e8601c', 0.35)
        C.px([(64 + d * 16, 5), (64 + d * 15.6, 6), (64 + d * 16.2, 7.4)], '#ffb048')
    # cabeza redonda de pelaje, más grande que antes para que la cara se lea
    cab = C.elipse(64, 32, 13.6, 11.6)
    C.pieza(cab, C.color(C.I_esfera(60, 27, 14, 12.6, spec=0.15), PELO_M), perfil=PELO_M[8])
    for k in range(5):                                                               # tupé de mechones en la coronilla
        x = 59.4 + k * 2.3
        mechon(C, x, 22.0, -math.pi / 2 + (x - 64) * 0.12, 5.4 - abs(x - 64) * 0.35, 1.7, PELO_M, PELO_M[8])
    for d in (-1, 1):                                                                # mofletes peludos
        for k in range(3):
            mechon(C, 64 + d * (10.5 + k * 0.6), 33 + k * 2.4, math.pi / 2 + d * (0.9 + k * 0.2), 3.2, 1.3, PELO_M, PELO_M[8], solo=cab)
    # antifaz de pelo más claro alrededor de ojos y morro: la cara se lee sobre el pelaje oscuro
    mascara, mI = union_I(C, [(57.6, 29.6, 6.6, 6.0), (70.4, 29.6, 6.6, 6.0), (64, 38.0, 9.0, 6.4)], spec=0.1)
    mascara &= cab
    pinta(C, mascara, C.color(np.clip(mI * 0.8 + 0.12, 0, 1), CARA_M, dither=0.3))
    C.rgb[mascara & ~ndimage.binary_erosion(mascara) & (C.yy > 30)] = rgb(CARA_M[7])
    # la cara, de dibujo: un pillo que se ríe desde arriba. Ojos grandes rasgados con la punta de fuera
    # subida, el párpado de abajo empujado por la sonrisa y la mirada hacia abajo, hacia el mago.
    for x0, s_ in ((57.8, 1), (70.2, -1)):
        mo = ojo_dibujo(C, x0, 29.6, 6.0, 5.0, ["#fff8c8", "#ffd870", "#ffa030", "#e8641c", "#a8321a", "#5a1410"], s_,
                   ceno=0.1, inclina=0.28, mejilla=0.34, almendra=0.8, giro=0.6, mira=(s_ * 0.4, 0.9),
                   pupila="#2a0a06", pupila_t=0.8, blanco=("#ffffff", "#e8f2fc", "#b4c4dc"), linea="#120e1e", solo=cab)
        C.rgb[_borde_hacia(mo, 0, -1, 2) & ~_borde_hacia(mo, 0, 1, 1)] = rgb("#120e1e")    # línea de arriba, gruesa
        # ceja de pelo clara, gruesa por dentro y subida en punta por fuera: burla
        ce = C.poly(curva([(x0 + s_ * 3.6, 23.0), (x0 + s_ * 0.6, 21.4), (x0 - s_ * 3.4, 19.6), (x0 - s_ * 6.2, 16.8),
                           (x0 - s_ * 3.8, 18.0), (x0 + s_ * 0.4, 19.6), (x0 + s_ * 3.4, 21.2)], 4))
        pinta(C, ce, C.color(np.clip(1.0 - (C.yy - 18) / 8, 0, 1), CARA_M, dither=0))
        C.rgb[_borde_hacia(ce, 0, 1)] = rgb("#120e1e")
    # hocico de murciélago: morro corto y chato, del mismo pelaje, con dos orificios en coma
    hoc = C.elipse(64, 35.2, 4.4, 2.9)
    pinta(C, hoc, C.color(C.I_esfera(63, 34.2, 4.4, 2.9, spec=0.25), CARA_M))
    C.rgb[_borde_hacia(hoc, 0, 1) | _borde_hacia(hoc, 1, 0)] = rgb(CARA_M[6])
    for d in (-1, 1):
        C.px([(64 + d * 1.4, 35.0), (64 + d * 1.9, 35.6)], "#120e1e")
    C.px([(62.6, 33.6), (63.4, 33.6)], PIEL_M[0])
    # la boca, en la cara: risa ancha con las comisuras subidas, garganta oscura, lengüita y dos colmillos
    # grandes que montan sobre el labio de abajo
    boca = C.poly(curva([(56.6, 36.2), (60, 38.0), (64, 38.4), (68, 38.0), (71.4, 36.2), (69.6, 40.2), (64, 42.2), (58.4, 40.2)], 6)) & cab
    yb = np.clip((C.yy - 37.8) / 4.2, 0, 1)
    pinta(C, boca, C.color(0.75 - 0.6 * yb, tonos(["#c04a6e", "#80284a", "#4a1230", "#26081a"], 6), dither=0.2))
    C.rgb[boca & ~ndimage.binary_erosion(boca) & (C.yy > 38.5)] = rgb("#1a0e1e")
    leng = C.elipse(64.6, 41.2, 3.6, 1.8) & boca
    pinta(C, leng, C.color(C.I_esfera(63.6, 40.4, 3.6, 2.2, spec=0.3), tonos(["#f08aa4", "#d05a80", "#9a3460"], 5), dither=0))
    C.trazo([(57.2, 36.0), (60.4, 37.6), (64, 38.0), (67.6, 37.6), (70.8, 36.0)], "#120e1e")
    for d in (-1, 1):
        C.px([(64 + d * 7.6, 35.4), (64 + d * 8.2, 34.8)], "#120e1e")                    # hoyuelos de la risa
    for x0, d in ((60.6, -1), (67.4, 1)):
        f = C.poly(curva([(x0 - 1.5, 37.8), (x0 + 1.5, 37.9), (x0 + 0.2 + d * 0.4, 42.6)], 4))
        pinta(C, f, C.color(np.clip(1.0 - np.clip((C.xx - x0 + 1.2) / 3, 0, 1) * 0.6 - np.clip((C.yy - 38) / 5, 0, 1) * 0.25, 0, 1), COLM, dither=0))
        C.rgb[_borde_hacia(f, 1, 0) | _borde_hacia(f, 0, 1)] = rgb("#5e6688")
        C.px([(x0 - 0.7, 38.8), (x0 - 0.6, 39.8)], "#ffffff")
    # copos sueltos cayendo de las alas
    # luz de las alas en el pelo: el canto de abajo del cuerpo y de la cabeza se enciende de naranja; y tizne
    for m_ in (cuerpo, cab):
        bajo_ = m_ & ~np.roll(m_, -2, 0) & (C.yy > 40 if m_ is cuerpo else C.yy > 36)
        C.tinte(bajo_, '#ff7a2a', 0.45)
    lado_ = cuerpo & ((C.xx < 56) | (C.xx > 72))
    C.tinte(lado_, '#e8501c', 0.18)
    for x, y in [(60.4, 37.2), (61.4, 36.6), (68.8, 25.0), (69.8, 25.4), (70.6, 24.6), (57.0, 24.4)]:
        C.px([(x, y)], '#3a2a30')                                                       # tiznones en la cara
    C.oscurece(C.elipse(70.6, 37.2, 2.4, 1.4) & mascara & ~boca, 0.7)
    # chispas que suelta al volar: brasitas que caen, cada una con su estela
    for x, y, L in [(22, 80, 4), (104, 84, 5), (44, 90, 3), (84, 89, 4), (66, 84, 3), (30, 70, 2)]:
        C.px([(x - 1, y - 2), (x - 1.6, y - 4)], '#8a2a14'); C.px([(x - 0.6, y - 1)], '#e0601c')
        C.px([(x, y), (x + 1, y)], '#ffd060'); C.px([(x, y + 1), (x + 1, y + 1)], '#ff8a2a')
    return C


GUIONES3["V_MURC_BRASAS"] = murc_brasas


# ---------------------------------------------------------------- 21 B_OJO ojo volador (128x96)
CARNE = tonos(["#e8a0a0", "#c87074", "#a04c58", "#7a3444", "#542232", "#341420", "#1e0a14"], 11)
CUERO_O = tonos(["#b088a8", "#8c6488", "#6a466a", "#4c304e", "#321e36", "#1e1222"], 10)
ESCLERA = tonos(["#ffffff", "#fff4ec", "#f4dcd4", "#e4bcb4", "#c89090", "#9a6066"], 9)
IRIS_O = ["#fff8c0", "#ffe468", "#f8c030", "#e09018", "#a85c10", "#5a2a08"]


def ala_cuero(C, d, hombro, codo, puntas, festones):
    """Ala de murciélago de cuero: membrana entre los dedos con el borde de salida en festones, nervaduras, la luz
    que la atraviesa cerca del borde y los huesos por encima."""
    X = lambda v: 64 + d * v
    borde = [hombro, codo] + _bez(codo, (X(46), 6), puntas[0], 8)[1:]
    for a, b, tira in zip(puntas, puntas[1:], festones):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        borde += _bez(a, (mx + (codo[0] - mx) * tira, my + (codo[1] - my) * tira), b, 8)[1:]
    borde += _bez(puntas[-1], (X(24), 50), (X(14), 50), 8)[1:]
    memb = C.poly(borde)
    I = C.I_borde(memb, spec=0.1) * 0.55 + C.I_esfera(X(36), 20, 46, 40) * 0.4
    C.pieza(memb, C.color(np.clip(I, 0, 1), CUERO_O, dither=0.35), perfil=CUERO_O[9])
    trans = memb & (ndimage.distance_transform_edt(memb) < 3) & (C.yy > 24)            # luz a través del cuero fino
    C.tinte(trans, "#d87a8a", 0.35)
    huesos = [(hombro, codo, 2.6, 2.0)] + [(codo, p_, 1.6, 0.8) for p_ in puntas]
    for a, b, r0, r1 in huesos[1:]:                                                    # arrugas de la membrana junto al hueso
        ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
        C.trazo([(a[0] + ux * L * 0.3 - uy * 3, a[1] + uy * L * 0.3 + ux * 3), (a[0] + ux * L * 0.6 - uy * 3.4, a[1] + uy * L * 0.6 + ux * 3.4)], CUERO_O[6], solo=memb)
    for a, b, r0, r1 in huesos:
        C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, max(r0, 1.2), spec=0.3), CARNE, dither=0), perfil=CARNE[9])
    un = C.poly(curva([(codo[0] - d * 1.6, codo[1] + 0.5), (codo[0] - d * 1.2, codo[1] - 4), (codo[0] + d * 0.4, codo[1] - 7.5), (codo[0] + d * 1.4, codo[1] - 3), (codo[0] + d * 1.8, codo[1] + 0.5)], 5))
    C.pieza(un, C.color(C.I_esfera(codo[0] - 1, codo[1] - 4, 3, 5, spec=0.4), tonos(["#f4eee4", "#d0c4b4", "#9a8a7c", "#5e5048"], 6), dither=0), perfil="#3a2e30")


def ojo_volador():
    C = Comp(128, 96); rnd = random.Random(21)
    # tentáculos: nervios que cuelgan por debajo y se enroscan; nacen tapados por la bola de carne
    for x0, pts in [(54, [(54, 60), (52, 70), (55, 78), (52, 86)]), (61, [(61, 62), (61, 74), (64, 82), (62, 90)]),
                    (68, [(68, 62), (69, 72), (66, 80), (69, 88)]), (75, [(74, 60), (77, 69), (75, 77), (78, 84)])]:
        m, T, D = _espina(C, pts, lambda t: 2.6 * (1 - t) ** 0.7 + 0.5, paso=0.25)
        I = np.clip(0.75 - D * 0.45 - T * 0.25, 0, 1)
        C.pieza(m, C.color(I, CARNE, dither=0.2), perfil=CARNE[9])
        for t in (0.3, 0.5, 0.7):                                                       # anillos
            i = int(t * (len(pts) - 1)); x, y = curva(pts, 6, cerrada=False)[int(t * 6 * (len(pts) - 1))]
            C.trazo([(x - 2.2, y), (x + 2.2, y + 0.6)], CARNE[7], solo=m)
        C.px([curva(pts, 6, cerrada=False)[-1]], CARNE[2])
    # alas de cuero, a los dos lados
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        ala_cuero(C, d, (X(18), 40), (X(30), 18), [(X(62), 10), (X(60), 32), (X(48), 48), (X(32), 52)], (0.3, 0.32, 0.34))
    # la bola de carne que es el párpado: lo envuelve todo, con su luz y unas venillas
    bola = C.elipse(64, 40, 25, 24)
    C.pieza(bola, C.color(C.I_esfera(58, 32, 27, 26, spec=0.25), CARNE), perfil=CARNE[10])
    for pts in [[(44, 22), (48, 18), (54, 15)], [(84, 24), (80, 19)], [(44, 56), (48, 60)], [(84, 56), (80, 60), (76, 62)]]:
        C.trazo(curva(pts, 3, cerrada=False) if len(pts) > 2 else pts, CARNE[6], solo=bola)
    # el ojo, de dibujo y de insomne: abierto de par en par (no parpadea nunca), el párpado de arriba recogido en
    # pliegues, ojeras moradas abajo, el blanco con venitas rojas y un iris enorme de arena con la pupila en rendija
    ojeras = C.elipse(64, 49, 20, 9) & bola & ~C.elipse(64, 41, 19, 15)
    C.tinte(ojeras, "#5a2a66", 0.45)
    C.trazo(curva([(47, 50), (56, 55.6), (64, 56.8), (72, 55.6), (81, 50)], 4, cerrada=False), "#4a2050", solo=bola)
    ab = C.elipse(64, 41, 19, 15)
    Ie = np.clip(C.I_esfera(58, 36, 22, 18, spec=0.4) * 0.9 + 0.2, 0, 1)
    C.pieza(ab, C.color(Ie, ESCLERA, dither=0.3), perfil=CARNE[9])
    mo = ojo_dibujo(C, 64, 41.6, 18.4, 14.4, IRIS_O, 1, ceno=0.0, inclina=0.0, iris_t=0.78, rasgado=True, pupila_t=0.85,
                    mira=(-0.6, 2.2), blanco=("#ffffff", "#fff4ec", "#f0d4cc"), linea="#2a0a14", pupila="#1a0804", solo=ab)
    # rayos del iris: vetas de arena que van del centro al canto
    ix, iy = 64 - 0.6 + 18.4 * 0.08, 41.6 + 2.2 + 14.4 * 0.12
    for k in range(14):
        a = k * 2 * math.pi / 14 + 0.2
        C.trazo([(ix + math.cos(a) * 4.6, iy + math.sin(a) * 5), (ix + math.cos(a) * 8, iy + math.sin(a) * 8.6)], IRIS_O[3],
                solo=mo & C.elipse(ix, iy, 8.2, 9.0) & ~C.elipse(ix, iy, 2.6, 8.4))
    pinta(C, C.elipse(ix - 4.2, iy - 4.0, 2.8, 2.3) & mo, plano_color(C, "#ffffff"))          # brillos grandes
    pinta(C, C.elipse(ix + 4.4, iy + 4.2, 1.4, 1.2) & mo, plano_color(C, "#ffffff"))
    iris_m = C.elipse(ix, iy, 9.2, 9.9)
    for x0, y0, x1, y1, x2, y2 in [(46.4, 38, 50, 40, 53, 39), (47, 44, 50, 46, 53, 48), (81.4, 37, 78, 40, 75.6, 38), (81, 44, 78, 47, 75, 48),
                                   (55, 54.6, 55.6, 52, 54.6, 50)]:                        # venitas rojas de no dormir
        C.trazo([(x0, y0), (x1, y1), (x2, y2)], "#d04858", solo=mo & ~iris_m); C.px([(x1, y1 + 1)], "#e8909a")
    # el párpado de arriba, recogido: dos pliegues gruesos de carne por encima del ojo, como cejas levantadas
    for k, (y, f) in enumerate(((24.4, 1.0), (21.2, 0.85))):
        pl = C.poly(curva([(44 + k * 3, y + 6), (52, y + 1), (64, y - 0.6), (76, y + 1), (84 - k * 3, y + 6), (76, y + 3.4), (64, y + 2.4), (52, y + 3.4)], 5)) & bola
        C.pieza(pl, C.color(np.clip(C.I_esfera(58, y - 2, 26, 7, spec=0.3) * f, 0, 1), CARNE, dither=0.2), perfil=CARNE[9])
    return C


GUIONES3["B_OJO"] = ojo_volador


# ---------------------------------------------------------------- 24 B_GIGANTE gigante de piedra (144x168)
# roca con cambio de matiz: luces de arena cálida, sombras que se enfrían hacia el violeta
PIEDRA_G = tonos(["#ece2c8", "#cbbf9f", "#a89c80", "#877d68", "#686056", "#4c4650", "#33303e", "#1e1c28"], 11)
NUBE_G = tonos(["#ffffff", "#eeeaf8", "#d4cee6", "#b0a8cc", "#8a82aa", "#686088"], 9)
OJO_G = ["#fffce0", "#fff0a0", "#f4d860", "#d8b030", "#a07a18", "#5a400a"]


def rs_(C, rnd):
    return np.random.RandomState(rnd.randrange(10 ** 6)).rand(C.h, C.w)


def roca_g(C, pts, rnd, n=5, f=1.0, mordiscos=(), grietas=2, ramp=PIEDRA_G, perfil=True, R=7):
    """Un bloque de roca del gigante (como la Piedrecita): el canto irregular con esquinas comidas, facetas que
    reciben la luz cada una a su manera sobre el volumen del bloque, aristas con la luz a trozos, grietas con su
    lado en sombra y su labio con luz, desconchones y roca porosa. mordiscos: (x, y, r) que se come del contorno."""
    rs = np.random.RandomState(rnd.randrange(10 ** 6))
    m0 = C.poly(curva(pts, 6))
    sd = ndimage.distance_transform_edt(m0) - ndimage.distance_transform_edt(~m0)
    ruido = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.3); ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
    m = (sd + ruido * 1.1) > 0.3                                                    # canto mellado, nunca una regla
    by, bx = np.where(m0 & ~ndimage.binary_erosion(m0))
    extra = [(bx[k], by[k], rs.uniform(1.4, 2.6)) for k in rs.choice(len(bx), min(len(bx), 4), replace=False)] if len(bx) else []
    for (x, y, r) in list(mordiscos) + extra:                                        # esquinas comidas y desconchones del canto
        bocado = C.elipse(x, y, r * rs.uniform(0.9, 1.3), r * rs.uniform(0.7, 1.0), rot=rs.uniform(0, 3))
        m &= ~bocado
    m = ndimage.binary_opening(m) & m0 | (m & ~m0 & ndimage.binary_erosion(ndimage.binary_dilation(m0)))
    ys, xs = np.where(m)
    if not len(xs): return m
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    sem = [(rs.uniform(x0 + 2, x1 - 2), rs.uniform(y0 + 2, y1 - 2)) for _ in range(n)]
    S = np.array(sem); d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for k, (sx, sy) in enumerate(sem):                                              # cada faceta, inclinada según su sitio
        nx[cel == k] = (sx - cx) / w * 0.9 + rs.uniform(-0.3, 0.3)
        ny[cel == k] = (sy - cy) / h * 0.9 + rs.uniform(-0.35, 0.15)
    If = C._I(nx, ny, np.ones_like(nx), spec=0.06)
    Ib = C.I_borde(m, R=R)                                                          # el bloque es un volumen redondeado
    I = If * 0.5 + Ib * 0.6 + 0.04 - 0.14 * np.clip((C.yy - y0) / h, 0, 1) + 0.12 * (C.w / 2 - C.xx) / C.w   # la luz, de arriba a la izquierda
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.45), perfil=ramp[9] if perfil else None)
    interior = ndimage.binary_erosion(m, iterations=2)
    # aristas entre facetas: la faceta que mira a la luz se queda la arista clara; la otra, el filo oscuro
    arista = interior & ((ds[..., 1] - ds[..., 0]) < 1.0)
    i2 = np.argsort(d, axis=2)[..., 1]
    lum = np.array([C._I(np.array(nx[cel == k].mean() if (cel == k).any() else 0), np.array(ny[cel == k].mean() if (cel == k).any() else 0), np.array(1.0)) for k in range(n)])
    clara = lum[cel] >= lum[i2]
    trozos = rs.rand(C.h, C.w) < 0.75
    C.rgb[arista & clara & trozos] = rgb(ramp[1] if f > 0.8 else ramp[3])
    C.rgb[arista & ~clara & (rs.rand(C.h, C.w) < 0.55)] = rgb(ramp[7])
    # el canto de arriba a la izquierda recibe la luz a trozos; el de abajo a la derecha, un filo de sombra
    filo = m & (~np.roll(m, 1, 0) | ~np.roll(m, 1, 1))
    C.rgb[filo & (rs.rand(C.h, C.w) < 0.7)] = rgb(ramp[0] if f > 0.8 else ramp[2])
    filo2 = m & ~filo & (~np.roll(m, 2, 0) | ~np.roll(m, 2, 1))
    C.rgb[filo2 & (rs.rand(C.h, C.w) < 0.35)] = rgb(ramp[1] if f > 0.8 else ramp[3])
    bajo = m & (~np.roll(m, -1, 0) | ~np.roll(m, -1, 1)) & ~filo
    C.rgb[bajo & (rs.rand(C.h, C.w) < 0.8)] = rgb(ramp[8])
    # desconchones: lascas que faltan; la pared de arriba a la izquierda en sombra, el fondo algo más oscuro
    for _ in range(max(1, int(w * h / 500))):
        k = rs.randint(len(xs)); px_, py_ = xs[k], ys[k]
        if not interior[py_, px_]: continue
        lasca = C.elipse(px_, py_, rs.uniform(2.2, 3.6), rs.uniform(1.4, 2.4), rot=rs.uniform(0, 3)) & interior
        lasca &= ndimage.gaussian_filter(rs.rand(C.h, C.w), 0.7) < 0.55
        C.oscurece(lasca, 0.84)
        C.rgb[lasca & ~np.roll(lasca, 1, 0) | lasca & ~np.roll(lasca, 1, 1)] = rgb(ramp[8])
        C.rgb[lasca & ~np.roll(lasca, -1, 0) & (rs.rand(C.h, C.w) < 0.8)] = rgb(ramp[2])
    # grietas: del canto hacia dentro, quebradas; el surco oscuro, su lado en sombra y el labio con luz
    for _ in range(grietas):
        k = rs.randint(len(xs))
        bx_, by_ = xs[k], ys[k]
        a = math.atan2(cy - by_, cx - bx_) + rs.uniform(-0.7, 0.7); L = rs.uniform(0.25, 0.45) * min(w, h) + 3
        q = [(bx_, by_)]
        for j in range(1, 4):
            a += rs.uniform(-0.6, 0.6); q.append((q[-1][0] + math.cos(a) * L / 3, q[-1][1] + math.sin(a) * L / 3))
        dentro = m & ~filo
        C.trazo([(u - 1, v) for u, v in q[:-1]], ramp[7], solo=dentro)                   # el lado en sombra
        C.trazo(q, ramp[10], solo=dentro)                                               # el surco
        C.trazo([(u + 1, v + 1) for u, v in q[:-1]], ramp[1] if f > 0.8 else ramp[2], solo=dentro & (rs.rand(C.h, C.w) < 0.7))
    # roca porosa: hoyitos oscuros con el borde de abajo a la luz, y motas de mineral
    hoyos = interior & (rs.rand(C.h, C.w) < 0.022)
    C.rgb[hoyos] = rgb(ramp[8])
    C.rgb[np.roll(np.roll(hoyos, 1, 0), 1, 1) & interior & ~hoyos & (rs.rand(C.h, C.w) < 0.6)] = rgb(ramp[2])
    C.rgb[interior & (rs.rand(C.h, C.w) < 0.004)] = rgb("#c8c0d4")
    return m


def contacto(C, m, sobre, n=3, f=0.62):
    """Sombra de contacto a mano: oscurece lo que hay en 'sobre' justo junto a la máscara m (hueco donde nace)."""
    dt = ndimage.distance_transform_edt(~m)
    for k in range(1, n + 1):
        C.oscurece(sobre & ~m & (dt <= k) & (dt > k - 1), f + (1 - f) * (k - 1) / n)


def nube(C, bollos, rnd, perfil=True):
    """Una nube de bocanadas redondas que se solapan, con la luz arriba y la panza en sombra lila."""
    m, I = union_I(C, bollos, spec=0.15, mezcla=0.55)
    I = I * (1 - 0.25 * np.clip((C.yy - min(b[1] for b in bollos)) / 14, 0, 1))
    C.pieza(m, C.color(np.clip(I * 0.8 + 0.28, 0, 1), NUBE_G, dither=0.35), perfil=NUBE_G[7] if perfil else None)
    return m


def puno(C, d, X, rnd):
    """Un puño de roca cerrado, colgando: la masa de la mano, cuatro dedos doblados con sus nudillos y el pulgar
    cruzado por delante, del lado del cuerpo."""
    f = 0.84 if d > 0 else 1.0
    mano = roca_g(C, [(X(37), 111), (X(55), 108.6), (X(65), 113), (X(67.4), 124), (X(64), 131), (X(48), 132.4), (X(37.4), 128), (X(35.4), 119)],
                  rnd, 4, f, mordiscos=[(X(66), 111, 2.4)], grietas=1, R=5)
    # cuatro dedos doblados: rollos de piedra en fila bajo los nudillos, cada uno con su luz y su junta en sombra
    dedos_ = np.zeros((C.h, C.w), bool)
    for k in range(4):
        xc = X(63.2 - k * 6.4); top = 122.4 + k * 0.5; bot = top + 7.4 - abs(k - 1.5) * 0.6
        dd = C.capsula((xc, top), (xc + d * 0.4, bot), 3.3, 3.0)
        dedos_ |= dd
        Id = C.I_cil((xc, top), (xc, bot), 3.4, spec=0.12) * 0.78 + 0.12 - (C.yy - top) / 30
        C.pieza(dd, C.color(np.clip(Id * f, 0, 1), PIEDRA_G, dither=0.35), perfil=PIEDRA_G[9])
        # el nudillo: la falange de arriba asoma redonda y pilla la luz
        nud = C.elipse(xc - 0.8, top + 1.6, 2.0, 1.4) & dd
        C.rgb[nud] = rgb(PIEDRA_G[1] if f > 0.9 else PIEDRA_G[2])
        C.rgb[C.elipse(xc + 0.4, top + 4.6, 3.4, 0.6) & dd] = rgb(PIEDRA_G[7])        # el pliegue de la segunda falange
    # el pulgar: cruza por delante de los dedos desde el lado del cuerpo
    a, b = (X(37.8), 117), (X(47.6), 125.6)
    pul = C.capsula(a, b, 3.4, 3.0)
    C.pieza(pul, C.color(np.clip(C.I_cil(a, b, 3.4, spec=0.12) * 0.8 + 0.14, 0, 1) * f, PIEDRA_G, dither=0.35), perfil=PIEDRA_G[9])
    C.rgb[C.elipse(b[0] - d * 0.6, b[1] - 0.6, 1.6, 1.2) & pul] = rgb(PIEDRA_G[2])     # la yema, gastada
    return mano | dedos_ | pul


def gigante():
    C = Comp(144, 168); rnd = random.Random(24)
    # nubes por detrás de la cabeza: la cabeza vive entre ellas
    nube(C, [(30, 20, 10, 7), (42, 14, 11, 8.6), (56, 16, 9, 7), (22, 26, 7, 5), (48, 24, 10, 6)], rnd)
    nube(C, [(96, 14, 10, 7.6), (110, 18, 12, 8.4), (124, 24, 9, 6.4), (102, 25, 10, 6), (118, 29, 7, 4.6)], rnd)
    # brazos: cada uno, brazo y antebrazo de una pieza que se solapan (sin juntas de muñeco), y el puño; nacen bajo
    # los hombros y el pecho, que los tapan
    brazos = np.zeros((C.h, C.w), bool)
    for d in (-1, 1):
        X = lambda v, d=d: 72 + d * v
        f = 0.84 if d > 0 else 1.0
        brazos |= roca_g(C, [(X(36), 56), (X(52), 53), (X(61), 60), (X(63), 78), (X(61), 97), (X(50), 101), (X(40), 96), (X(37), 76)], rnd, 4, f,
                         mordiscos=[(X(62), 96, 2.4)], grietas=2)
        ante = roca_g(C, [(X(40), 88), (X(56), 86), (X(64.6), 93), (X(66), 108), (X(62.6), 117), (X(48), 119), (X(39.6), 112), (X(38.6), 98)], rnd, 4, f,
                      mordiscos=[(X(65), 92, 2.2), (X(39), 116, 2.0)], grietas=2)
        brazos |= ante
        contacto(C, ante, brazos & ~ante, 2, 0.7)
        brazos |= puno(C, d, X, rnd)
    # piernas: un pilar corto cada una y el pie ancho delante, con los dedos marcados
    piernas = np.zeros((C.h, C.w), bool)
    for x0 in (48, 82):
        piernas |= roca_g(C, [(x0 - 1, 116), (x0 + 17, 115), (x0 + 19, 130), (x0 + 18, 146), (x0, 147), (x0 - 2, 131)], rnd, 3, 0.8, grietas=2)
        pie = roca_g(C, [(x0 - 5, 144.6), (x0 + 10, 142), (x0 + 23, 144.6), (x0 + 24.4, 156), (x0 + 21.6, 165), (x0 + 2, 165.8), (x0 - 6, 162), (x0 - 7.2, 151)],
                     rnd, 4, 0.92, mordiscos=[(x0 - 7, 145, 2.4), (x0 + 24.6, 146, 2.0)], grietas=1, R=5)
        for xd in (x0 + 4.6, x0 + 10.6, x0 + 16.4):                                    # los dedos: tajos desde abajo
            C.trazo([(xd, 165.4), (xd + 0.3, 161.4), (xd - 0.2, 159.4)], PIEDRA_G[10], solo=pie)
            C.trazo([(xd - 1, 165.4), (xd - 0.7, 161.4)], PIEDRA_G[7], solo=pie)
            C.trazo([(xd + 1, 164.4), (xd + 1.3, 161.6)], PIEDRA_G[2], solo=pie)
        contacto(C, pie, piernas, 2, 0.7)
        piernas |= pie
    # el tronco: el vientre y, encima, el pecho, con la junta en sombra; tapan el nacimiento de brazos y piernas
    vientre = roca_g(C, [(40, 93), (72, 91), (104, 93), (107.4, 108), (102, 122.4), (72, 124.4), (42, 122.4), (36.6, 108)], rnd, 5, 0.88,
                     mordiscos=[(37, 121, 2.6), (107, 121, 2.4)], grietas=2)
    pecho = roca_g(C, [(33, 50), (46, 45), (60, 46), (72, 48), (84, 46), (98, 45), (111, 50), (113.4, 70), (107, 96), (72, 101), (37, 96), (30.6, 70)],
                   rnd, 7, 1.0, mordiscos=[(31, 96, 3.0), (110, 97, 3.0)], grietas=3, R=9)
    contacto(C, vientre | pecho, brazos | piernas, 3, 0.6)
    contacto(C, pecho, vientre, 2, 0.66)
    # la cabeza: más pequeña (está allá arriba), hundida entre los hombros; la barbilla echa sombra en el pecho
    cab = roca_g(C, [(49.6, 17), (56, 10.6), (66, 8.4), (74, 9.8), (84, 8.6), (92.6, 12.6), (96.6, 21), (96.2, 34), (93.6, 46), (80, 49.8), (64, 50.2),
                     (51, 46.6), (48, 36), (47.4, 25)], rnd, 4, 1.0, mordiscos=[(50.2, 10.8, 3.2), (96.4, 11.6, 2.6), (49, 48.6, 2.2)], grietas=1, R=8)
    bajo_barbilla = ndimage.shift(cab.astype(float), (2.6, 0.8), order=0) > 0
    C.oscurece(pecho & ~cab & bajo_barbilla, 0.58)
    C.oscurece(pecho & ~cab & (ndimage.shift(cab.astype(float), (4.4, 1.4), order=0) > 0) & ~bajo_barbilla, 0.8)
    # la cara, de dibujo y altiva: ojos de piedra que miran abajo, entornados de desdén, iris de luz amarilla
    for x0, s in ((62.6, 1), (81.4, -1)):
        C.oscurece(C.elipse(x0, 29.6, 8.6, 7.0) & cab, 0.75)
        mo = ojo_dibujo(C, x0, 29.8, 7.4, 6.2, OJO_G, s, ceno=0.48, inclina=-0.06, almendra=0.35, iris_t=1.0, pupila_t=0.7,
                        mira=(s * 0.4, 2.0), pupila="#2a1e04", blanco=("#fffcf0", "#f0e8d4", "#c8bca0"), linea="#1a1610", solo=cab)
        linea_arriba(C, mo, "#1a1610")
    # ceja: una sola losa recta y pesada, apenas arqueada (no se enfada: desprecia)
    ceja = C.poly(curva([(50.4, 23.6), (62, 19.6), (72, 20.6), (82, 19.6), (93.6, 23.6), (90, 26.2), (72, 24.8), (54, 26.2)], 5)) & cab
    C.pieza(ceja, C.color(np.clip(0.95 - (C.yy - 19.6) / 6, 0, 1), PIEDRA_G, dither=0.2), perfil=PIEDRA_G[9])
    C.rgb[ceja & ~np.roll(ceja, 1, 0) & (rs_(C, rnd) < 0.7)] = rgb(PIEDRA_G[0])
    C.oscurece(np.roll(ceja, 2, 0) & ~ceja & cab, 0.7)
    nariz = C.poly(curva([(70.4, 28), (74, 29), (75.6, 37), (72.4, 39.2), (68.8, 37.8)], 4)) & cab
    C.pieza(nariz, C.color(np.clip(C.I_esfera(70.6, 31, 6, 8, spec=0.1) * 0.8 + 0.22, 0, 1), PIEDRA_G, dither=0.2), perfil=PIEDRA_G[9])
    C.oscurece(ndimage.shift(nariz.astype(float), (1.6, 1.4), order=0).astype(bool) & ~nariz & cab, 0.7)
    # boca de dibujo, grande: una abertura oscura torcida en desdén (la comisura de la derecha subida), con dos
    # dientes de piedra arriba y un labio de roca grueso abajo, que pilla la luz
    boca = C.poly(curva([(57.4, 41.6), (64, 42.8), (72, 42.8), (80, 41.2), (86.6, 37.6), (86.4, 41.2), (82.4, 45.0), (74, 47.0), (65, 47.0), (59.4, 45.2)], 4)) & cab
    pinta(C, boca, C.color(np.clip(0.42 - (C.yy - 42) / 7, 0, 1), PIEDRA_G[6:], dither=0.2))
    C.rgb[boca & (C.yy > 45.0) & (C.xx > 63) & (C.xx < 76)] = rgb("#3a2c2a")           # algo de luz rebotada al fondo
    C.rgb[_borde_hacia(boca, 0, -1) & boca] = rgb("#16120e")                            # la roca de arriba echa sombra dentro
    for x0, x1 in ((63.0, 67.4), (68.6, 73.0)):
        di = C.poly([(x0, 42.6), (x1, 42.6), (x1 - 0.3, 45.2), (x0 + 0.5, 45.4)]) & boca
        pinta(C, di, C.color(np.clip(0.86 - (C.xx - x0) / (x1 - x0) * 0.35, 0, 1), PIEDRA_G, dither=0))
        C.rgb[di & ~np.roll(di, -1, 0)] = rgb(PIEDRA_G[5])
    labio = (ndimage.binary_dilation(boca, iterations=2) & ~boca & cab & (C.yy > 44.4)) | (C.poly(curva([(60, 46.6), (72, 48.6), (82, 46.0), (84, 47.6), (72, 50.4), (61, 48.6)], 4)) & cab & ~boca)
    pinta(C, labio, C.color(np.clip(0.95 - (C.yy - 45.6) / 4.6 * 0.7, 0, 1), PIEDRA_G, dither=0.25))
    C.rgb[labio & ~np.roll(labio | boca, 1, 0)] = rgb(PIEDRA_G[0])
    C.oscurece(np.roll(labio, 1, 0) & ~labio & ~boca & cab, 0.7)
    C.px([(56.8, 41.0), (87.4, 37.0)], "#16120e")
    # los hombros: dos peñas que suben a los lados de la cabeza y la tapan por abajo (la cabeza se hunde entre ellos)
    hombros = np.zeros((C.h, C.w), bool)
    for d in (-1, 1):
        X = lambda v, d=d: 72 + d * v
        hombros |= roca_g(C, [(X(62), 58), (X(57), 43), (X(45), 36), (X(30), 35), (X(22.6), 39), (X(20), 47), (X(23), 56), (X(33), 62), (X(48), 66), (X(60), 66)],
                          rnd, 5, 1.0 if d < 0 else 0.86, mordiscos=[(X(58), 42, 2.6), (X(21), 40, 2.0)], grietas=2, R=8)
    contacto(C, hombros, cab | pecho | brazos, 3, 0.58)
    # musgo en las juntas y en lo alto de los hombros: matas con hebras
    for x0, y0, w in [(14, 40, 14), (116, 39, 12), (49, 46, 6), (90, 46, 6), (64, 99, 10), (44, 121, 8), (90, 122, 6)]:
        for k in range(int(w * 1.4)):
            x = x0 + rnd.uniform(0, w); y = y0 + rnd.uniform(-1, 2)
            mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(1.6, 3.6), 1.4, MUSGO, MUSGO[6])
    # una bocanada que cruza por delante de la coronilla y se deshace en bolas cada vez más pequeñas
    nube(C, [(42, 18.0, 6.6, 4.4), (49.2, 16.2, 5.6, 3.8), (55.6, 15.2, 4.4, 3.1), (60.8, 14.8, 3.2, 2.4)], rnd)
    for x, y, r in ((65.6, 14.0, 2.4), (70.0, 14.8, 1.8), (73.8, 13.8, 1.3)):
        nube(C, [(x, y, r, r * 0.9)], rnd)
    return C


GUIONES3["B_GIGANTE"] = gigante
