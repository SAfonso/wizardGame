# Villanos 26–33 (tramo 3, el paso helado) a doble resolución, con el método de villanos_hd.py y las caras de dibujo
# (docs/estilo.md). Cada uno sale de su diseño a 1x y de su acertijo (docs/historias/acertijos.md). Desde el 26 la
# solución tiene tipo, y el comportamiento que lo delata tiene que verse: lejos sin atacar (vigía, torre), muchos
# juntos (enjambre), concha (caracol), presume de su forma (sapo), te lanza cosas (nube).
# C28 está aprobado (en hd2.py y su PNG): aquí no se toca. B_TORTUGA se rehízo aquí el 10-dic (la de hd2.py queda
# como historia y ya no se genera desde allí).
# Se registran en GUIONES de villanos_hd.py, así que se generan igual:
#   herramientas/py src/personajes/hd/villanos_hd.py C26
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I, mechon
from villanos_hd import (curva, ojo_dibujo, pinta, plano_color, _borde_hacia, _espina, MADERA, MUSGO, CARB, FUEGO,
                         lengua_viva, carambano, HIELO_A)
from villanos_tramo2 import linea_arriba, sube
from villanos_tramo3 import roca_g, contacto, NIEVE, HIELO_C

TINTA = "#17121f"
BRUMA = tonos(["#ffffff", "#eef2fa", "#d6deee", "#b8c4dc", "#96a2c2", "#7480a4"], 9)
ROCA_LEJOS = tonos(["#dfe4f0", "#b8bed4", "#949ab4", "#747a96", "#585d7a", "#3e4260", "#2a2c44"], 11)


def bruma(C, bollos, perfil=True):
    """Niebla baja en bocanadas redondas: lo que hay detrás queda lejos."""
    m, I = union_I(C, bollos, spec=0.1, mezcla=0.55)
    top = min(b[1] - b[3] for b in bollos)
    I = I * (1 - 0.2 * np.clip((C.yy - top) / 12, 0, 1))
    C.pieza(m, C.color(np.clip(I * 0.7 + 0.34, 0, 1), BRUMA, dither=0.35), perfil=BRUMA[7] if perfil else None)
    return m


def lejania(C, m, f=0.35, color="#a8b4d4"):
    """Perspectiva del aire: lo lejano pierde contraste y se va al azul."""
    C.tinte(m, color, f)


def chispas(C, lista, cols=("#fff4b0", "#ffad38", "#e04a1a")):
    """Chispas sueltas: un píxel caliente con su estela de uno o dos más fríos."""
    for x, y, L in lista:
        C.px([(x, y)], cols[0])
        for k in range(1, L + 1): C.px([(x + k * 0.4, y + k)], cols[min(k, len(cols) - 1)])


PENASCO = [(28, 94), (32, 78), (40, 66), (52, 59), (66, 57), (80, 60), (92, 68), (100, 80), (104, 94)]


def vigia_penasco(C, rnd, contorno=PENASCO, pie_poste=70):
    """El sitio del vigía, al fondo: el poste de la frontera con su banderín y el peñasco de roca azulada por la
    distancia, con su gorro de nieve. Lo comparten el Ascua vigía (26), la Gota vigía (39) y la Piedra vigía (45);
    esta última le da otro contorno (ladera de canto irregular) y clava el poste más abajo, en la roca."""
    # el poste de la frontera, detrás del peñasco, con su banderín
    poste = C.poly([(95.4, 22), (98.2, 21.4), (98.8, pie_poste), (95.6, pie_poste)])
    C.pieza(poste, C.color(np.clip(C.I_cil_v(97, 1.8, spec=0.1) * 0.9, 0, 1), MADERA, dither=0.2), perfil=MADERA[6])
    for y in (34, 52): C.trazo([(95.4, y), (98.6, y + 0.6)], MADERA[5], solo=poste)
    ban = C.poly(curva([(98.6, 23), (106, 24.6), (113, 26.2), (110, 28.6), (113.6, 31.6), (106, 31.4), (98.6, 31)], 4))
    rayas = (np.floor((C.xx - 98) / 4.2) % 2 == 0)
    colb = np.where(rayas[..., None], np.array(rgb("#d8443a"), np.uint8), np.array(rgb("#f2ece0"), np.uint8))
    sombra_b = np.clip(np.sin((C.xx - 98) / 3.0) * 0.5 + 0.5, 0, 1) < 0.3
    colb = np.where(sombra_b[..., None], (colb * 0.78).astype(np.uint8), colb)
    C.pieza(ban, colb.astype(np.uint8), perfil="#7a2a2a")
    C.pieza(C.elipse(97, 21.4, 2.0, 1.6), C.color(C.I_esfera(96.4, 20.8, 2, 1.6, spec=0.4), MADERA, dither=0), perfil=MADERA[6])
    # el peñasco de vigía: roca azulada por la distancia, con su gorro de nieve
    pen = roca_g(C, contorno, rnd, 6, 0.95,
                 mordiscos=[(41, 65, 2.4), (99, 78, 2.2)], grietas=2, ramp=ROCA_LEJOS, R=8)
    # el gorro de nieve: borde de abajo festoneado que cuelga, luz arriba, sombra azul en el canto
    nieve = pen & (C.yy < 67 + 2.4 * np.sin(C.xx / 3.2) + np.abs(C.xx - 66) * 0.22)
    In = C.I_borde(pen, R=6) * 0.35 + 0.75 - (C.yy - 56) / 26 + (66 - C.xx) / 160
    pinta(C, nieve, C.color(np.clip(In, 0, 1), NIEVE, dither=0.3))
    C.rgb[nieve & ~np.roll(nieve, -1, 0) & pen] = rgb(NIEVE[5])
    C.oscurece(np.roll(nieve, 1, 0) & ~nieve & pen, 0.75)
    return pen


def vigia_bruma(C):
    """La niebla baja del vigía, por delante: tapa el pie del peñasco (está lejos)."""
    bruma(C, [(12, 96, 9, 5.4), (24, 92, 10, 6.4), (38, 95, 11, 6), (54, 92, 12, 6.6), (70, 95, 11, 6.2), (86, 92, 11, 6.4),
              (100, 95, 10, 5.8), (114, 96, 9, 5.4), (44, 99, 14, 4.4), (84, 99, 14, 4.4)])
    for x, y, r in ((6, 91, 2.2), (120, 90.6, 2.0), (2, 95, 1.4)):
        bruma(C, [(x, y, r, r * 0.85)])


# ---------------------------------------------------------------- 26 C26 ascua vigía (128x104)
def ascua_vigia():
    """Una ascua grande con ojos, quieta al fondo, a lo lejos: pequeña, sobre su peñasco nevado de vigía, con el
    poste de la frontera al lado y la niebla baja por delante (el peñasco y el poste se azulan con la distancia).
    No ataca: vigila, muy seria, y chisporrotea."""
    C = Comp(128, 104); rnd = random.Random(26)
    pen = vigia_penasco(C, rnd)
    # el ascua: carbón redondo y gordo, encajado en la nieve, con grietas al rojo
    asc, I = union_I(C, [(64, 44, 20, 15), (56, 46, 13, 11), (74, 45, 12, 11), (64, 37, 14, 10)], spec=0.25, mezcla=0.5)
    C.pieza(asc, C.color(np.clip(I * 0.8, 0, 1), CARB, dither=0.35), perfil=CARB[8])
    # resplandor: la nieve del peñasco, cerca del ascua, se tiñe de naranja; la nieve se derrite en un charquito
    d = ndimage.distance_transform_edt(~asc)
    cerca = pen & (d < 7) & ~asc
    f = np.clip(1 - d / 7, 0, 1)[cerca] * 0.55
    C.rgb[cerca] = (C.rgb[cerca] * (1 - f[:, None]) + np.array(rgb("#ff9a4a")) * f[:, None]).astype(np.uint8)
    contacto(C, asc, pen, 2, 0.6)
    # grietas al rojo que cruzan el carbón
    from villanos_hd import grietas_ardientes
    grietas_ardientes(C, asc, [[(46, 40), (52, 44), (50, 50), (54, 56)], [(82, 38), (78, 45), (82, 52)], [(60, 30), (64, 34), (70, 31)],
                               [(54, 56), (64, 54.6), (74, 56.6)]], ancho=1.6, alcance=5)
    # lenguas de fuego arriba (como en el de antes, tres), con el núcleo abajo
    for pts, w in [([(56, 34), (53, 26), (56, 18), (52, 11)], 4.6), ([(65, 31), (66, 22), (63, 13), (67, 5)], 5.4), ([(74, 34), (77, 27), (75, 20), (79, 14)], 4.4)]:
        lengua_viva(C, pts, w, calor0=1.05)
    # la cara de vigía: ojos almendrados y entornados de guardia, que te miran sin pestañear; cejas de ceniza rectas
    for x0, s in ((56.8, 1), (71.6, -1)):
        brillo = C.elipse(x0, 46, 8.0, 6.6) & asc                                    # el calor de dentro asoma alrededor
        dd = np.sqrt(((C.xx - x0) / 8.0) ** 2 + ((C.yy - 46) / 6.6) ** 2)
        f = np.clip(1 - dd, 0, 1)[brillo] * 0.7
        C.rgb[brillo] = (C.rgb[brillo] * (1 - f[:, None]) + np.array(rgb("#e04a1a")) * f[:, None]).astype(np.uint8)
        mo = ojo_dibujo(C, x0, 45.6, 6.2, 5.4, ["#ffffff", "#fff4b0", "#ffd860", "#ffad38", "#e04a1a", "#8a1810"], s,
                        ceno=0.3, inclina=0.14, almendra=0.4, iris_t=0.92, pupila_t=0.75, mira=(-0.8, 0.3), pupila="#2a0a06",
                        blanco=("#fffbe8", "#ffeab0", "#f2c880"), linea="#2a0a06", solo=asc)
        linea_arriba(C, mo, "#2a0a06")
        ce = C.poly([(x0 - 6.8, 37.6 + s * 0.2), (x0 + 6.4, 37.6 - s * 0.8), (x0 + 6.4, 39.6 - s * 0.8), (x0 - 6.8, 39.6 + s * 0.2)]) & asc
        pinta(C, ce, C.color(np.clip(0.9 - (C.yy - 38.6) / 3, 0, 1), CARB, dither=0))
    # boca de guardia: una grieta de brasa de una pieza, seria, que se abre en el centro y se afila hacia las puntas;
    # el núcleo más caliente en el centro y se enfría hacia las puntas; el calor tiñe el carbón de alrededor
    camino = [(55.4, 53.4), (57.6, 54.4), (60.0, 53.2), (62.4, 54.5), (65.2, 53.3), (67.6, 54.4), (70.2, 53.3), (72.6, 54.0)]
    boca = np.zeros((C.h, C.w), bool)
    for (p, q) in zip(camino, camino[1:]):
        r = lambda x: 0.5 + 0.55 * max(0.0, 1 - abs(x - 64.0) / 8.4)
        boca |= C.capsula(p, q, r(p[0]), r(q[0]))
    boca &= asc
    dh = ndimage.distance_transform_edt(~boca)
    halo = asc & ~boca & (dh < 1.8)
    f = (np.clip(1 - dh / 1.8, 0, 1) * np.clip(1 - np.abs(C.xx - 64) / 11, 0.25, 1))[halo] * 0.45
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb("#c43a18")) * f[:, None]).astype(np.uint8)
    calor = 0.22 + 0.78 * np.clip(1 - np.abs(C.xx - 64.0) / 10.5, 0, 1)
    nucleo = boca & ndimage.binary_erosion(boca)
    calor = np.where(nucleo, calor * 0.75 + 0.3, calor * 0.7)
    pinta(C, boca, C.color(np.clip(calor, 0, 1), ["#fff4b0", "#ffd860", "#ffa030", "#f06a1e", "#c43a18", "#8a1810"], dither=0.2))
    # chisporrotea: chispas que saltan del ascua
    chispas(C, [(48, 22, 1), (84, 20, 1), (60, 2, 0), (90, 34, 1), (42, 32, 0), (72, 1, 0), (86, 11, 0)])
    vigia_bruma(C)
    return C


GUIONES4 = {"C26": ascua_vigia}


# ---------------------------------------------------------------- 27 C27 enjambre de luciérnagas de chispa (128x104)
CUERPO_L = tonos(["#9a88b4", "#6a5888", "#463862", "#2c2242", "#181226"], 8)
LUZ_E = ["#ffffff", "#e8fcff", "#a8f0ff", "#5cd4f8", "#2a9ae0", "#1a5aa8"]
ALA_L = tonos(["#ffffff", "#e8f2ff", "#c4d8f4", "#98b4e0"], 5)


def arco(C, a, b, rnd, quiebros=4, grosor=0.8):
    """Un arco eléctrico en zigzag de a a b: núcleo blanco y orla cian, sin gotas (no es agua: es chispa)."""
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0) + 1e-9; px_, py_ = -(y1 - y0) / L, (x1 - x0) / L
    pts = [a]
    for k in range(1, quiebros):
        t = k / quiebros; j = (1 if k % 2 else -1) * rnd.uniform(1.2, 2.4)
        pts.append((x0 + (x1 - x0) * t + px_ * j, y0 + (y1 - y0) * t + py_ * j))
    pts.append(b)
    m = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]): m |= C.capsula(p, q, grosor)
    C.pieza(m, plano_color(C, LUZ_E[3]))
    C.trazo(pts, LUZ_E[0])
    return m


def luciernaga(C, x, y, k, rnd, lejos=0.0):
    """Una luciérnaga de chispa mirando a la izquierda: alas de tul, cuerpo oscuro, cabeza redonda con ojos de
    dibujo y el abdomen encendido de luz eléctrica (blanco dentro, azul fuera, con sus anillos)."""
    rot = 0.35
    ala = lambda dx, dy, rx, ry, r: C.elipse(x + dx * k, y + dy * k, rx * k, ry * k, rot=r)
    # ala de atrás
    w = ala(9.4, -6.2, 6.0, 3.0, -0.75)
    C.pieza(w, C.color(np.clip(0.55 - (C.yy - y) / 24, 0, 1), ALA_L, dither=0.3), perfil=ALA_L[4])
    # abdomen: el farol
    ax, ay = x + 10.4 * k, y + 3.4 * k
    ab = C.elipse(ax, ay, 6.6 * k, 4.6 * k, rot=rot)
    dd = np.sqrt(((C.xx - ax - 0.8 * k) / (6.6 * k)) ** 2 + ((C.yy - ay + 0.6 * k) / (4.6 * k)) ** 2)
    idx = np.clip((dd * 4.2 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.6).astype(int), 0, 5)
    col = np.array([rgb(c) for c in LUZ_E])[idx].astype(np.uint8)
    C.pieza(ab, col, perfil=LUZ_E[5])
    u = (C.xx - ax) * math.cos(rot) + (C.yy - ay) * math.sin(rot)
    for j in (-2.6, 0.4, 3.2):                                                      # anillos del abdomen
        C.rgb[ab & (np.abs(u - j * k) < 0.45 * k)] = rgb(LUZ_E[3] if j < 3 else LUZ_E[4])
    # tórax y cabeza: oscuros, con la luz azul del farol rebotando por abajo a la derecha
    tor = C.elipse(x + 4.2 * k, y + 1.0 * k, 4.0 * k, 3.6 * k)
    C.pieza(tor, C.color(C.I_esfera(x + 3 * k, y - 0.6 * k, 4.4 * k, 4 * k, spec=0.3), CUERPO_L, dither=0.3), perfil=CUERPO_L[7])
    cab = C.elipse(x, y, 4.8 * k, 4.6 * k)
    C.pieza(cab, C.color(C.I_esfera(x - 1.2 * k, y - 1.6 * k, 5.2 * k, 5.2 * k, spec=0.35), CUERPO_L, dither=0.3), perfil=CUERPO_L[7])
    reb = (cab | tor) & (C.xx - x + C.yy - y > 3.4 * k) & ~ndimage.binary_erosion(cab | tor)
    C.rgb[reb] = rgb("#5cb0e8")
    # antenas: dos hilos curvos con la punta encendida
    for dx, a in ((-1.6, -2.3), (0.8, -1.9)):
        bx, by = x + dx * k, y - 4.0 * k
        q = [(bx, by), (bx + math.cos(a) * 3.4 * k, by + math.sin(a) * 3.4 * k), (bx + math.cos(a - 0.6) * 6 * k, by + math.sin(a - 0.6) * 5.4 * k)]
        C.trazo(q, CUERPO_L[4]); C.px([q[-1]], LUZ_E[1])
    # patitas recogidas
    for dx in (2.6, 5.0):
        C.trazo([(x + dx * k, y + 4.2 * k), (x + dx * k - 0.8, y + 6.4 * k)], CUERPO_L[6])
    # ala de delante, de tul: deja ver el cuerpo a través, con su vena
    w = ala(7.0, -5.6, 6.2, 3.2, -0.45)
    debajo = w & (C.dueno >= 0)
    colw = C.color(np.clip(0.62 - (C.yy - y + 8 * k) / (10 * k) * 0.3, 0, 1), ALA_L, dither=0.3).astype(float)
    colw[debajo] = C.rgb[debajo] * 0.55 + colw[debajo] * 0.45
    C.pieza(w, colw.astype(np.uint8), perfil=ALA_L[4])
    C.rgb[w & (~np.roll(w, 1, 0) | ~np.roll(w, 1, 1))] = rgb(ALA_L[0])                     # el canto de la luz
    C.trazo([(x + 2.6 * k, y - 3.2 * k), (x + 7.4 * k, y - 6.0 * k), (x + 12 * k, y - 7.6 * k)], ALA_L[0], solo=w)
    C.trazo([(x + 6 * k, y - 4.6 * k), (x + 9.4 * k, y - 4.2 * k)], ALA_L[1], solo=w)
    # ojos de dibujo, grandes para la cabecita: verbena, ganas de juerga (la mirada pícara, el párpado a medias)
    for ex, s_ in ((-2.7, 1), (2.1, -1)):
        if k >= 1.2:
            ojo_dibujo(C, x + ex * k, y - 0.6 * k, 2.4 * k, 2.9 * k, ["#fffbd0", "#fff070", "#ffd030", "#e8a018", "#a86010", "#5a2a08"], s_,
                       ceno=0.1, inclina=-0.1, mejilla=0.16, iris_t=0.85, pupila_t=0.7, mira=(-0.5, 0.2), pupila="#1a0a04",
                       blanco=("#ffffff", "#eef4ff", "#b8c4e0"), linea=TINTA, solo=cab, brillos=False)
            C.px([(x + ex * k - 0.8 * k, y - 0.9 * k), (x + ex * k - 0.1 * k, y - 0.9 * k)], "#ffffff")
        else:
            e = C.elipse(x + ex * k, y - 0.2 * k, 1.8 * k, 2.2 * k) & cab
            C.rgb[e] = rgb("#f0f4ff"); C.rgb[C.elipse(x + ex * k - 0.5 * k, y + 0.1 * k, 0.9 * k, 1.2 * k) & e] = rgb("#0a1430")
            C.rgb[e & ~np.roll(e, 1, 0)] = rgb(TINTA)
    bo = C.poly(curva([(x - 2.6 * k, y + 2.4 * k), (x - 0.4 * k, y + 2.8 * k), (x + 1.4 * k, y + 2.0 * k), (x - 0.4 * k, y + 3.8 * k)], 3)) & cab
    C.rgb[bo] = rgb("#ff7aa8"); C.rgb[bo & ~np.roll(bo, 1, 0)] = rgb(TINTA)
    if lejos:
        C.tinte(cab | tor, "#2a2a50", lejos)
    return (ax, ay)


def enjambre():
    """Una nube de bichitos que chisporrotean en azul y vuelan todos juntos: muchas, apiñadas, unidas por arcos
    en zigzag (nadie las apaga de una en una). Las de atrás, más pequeñas y apagadas."""
    C = Comp(128, 104); rnd = random.Random(27)
    atras = [(44, 16, 1.0), (86, 12, 1.0), (16, 38, 0.95), (104, 36, 0.95)]
    delante = [(28, 60, 1.4), (72, 42, 1.4), (54, 80, 1.45), (96, 72, 1.35)]
    far = [(x + 10.4 * k, y + 3.4 * k) for x, y, k in atras + delante]
    cabezas = [(x, y) for x, y, k in atras + delante]
    for x, y, k in atras:
        luciernaga(C, x, y, k, rnd, lejos=0.2)
    # arcos en zigzag: cada farol, con la cabeza de la vecina más cercana (por detrás de las de delante)
    hechos = set()
    for i, a in enumerate(far):
        ds = sorted((math.hypot(a[0] - b[0], a[1] - b[1]), j) for j, b in enumerate(cabezas) if j != i)
        for _, j in ds[:1]:
            if (j, i) in hechos: continue
            hechos.add((i, j)); arco(C, a, (cabezas[j][0] + 2, cabezas[j][1] + 4), rnd)
    for x, y, k in delante:
        luciernaga(C, x, y, k, rnd)
    # chispitas sueltas alrededor
    for x, y in ((6, 24), (122, 54), (78, 100), (8, 82), (122, 10), (30, 4), (64, 26)):
        C.px([(x, y)], LUZ_E[0]); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], LUZ_E[3])
    return C


GUIONES4["C27"] = enjambre


# ---------------------------------------------------------------- 29 C29 caracol de escarcha (128x96)
BABOSA = tonos(["#eef2fa", "#c8d0e6", "#a0aacb", "#7c84aa", "#5a6088", "#3c4064", "#262842"], 10)
HIELO_K = tonos(["#ffffff", "#e4f8ff", "#b4e8ff", "#80cef6", "#56aeea", "#3a88d4", "#2862ae", "#1c4280", "#122a56"], 12)


def concha_espiral(C, cx, cy, R, vueltas=2.6, b=0.21):
    """Concha en espiral logarítmica: cada vuelta es un tubo con su volumen (luz arriba a la izquierda) y la
    junta entre vueltas hundida. Devuelve la máscara, la posición a lo ancho del tubo (0..1) y la vuelta."""
    dx, dy = C.xx - cx, C.yy - cy; r = np.hypot(dx, dy) + 1e-6
    phi = (np.arctan2(dy, -dx)) % (2 * np.pi)                                        # gira como el de antes
    u = np.log(R / r) / b                                                            # radianes que faltan hasta el borde
    w = (u + phi) / (2 * np.pi)
    vuelta = np.floor(w); fr = w - vuelta
    m = (r <= R) & (w < vueltas + 1)
    s = fr * 2 - 1
    nx, ny = dx / r, dy / r
    nz = np.sqrt(np.clip(1 - s * s, 0, 1))
    I = C._I(-nx * s * 0.9 - 0.1, -ny * s * 0.9 - 0.15, nz + 0.2, spec=0.5, brillo=10)
    return m, fr, vuelta, I


def caracol(var=None):
    """Caracol de hielo con una concha gruesa y helada, pegado al suelo: la concha pesa más que él (su casa a
    cuestas), vidriada y con carámbanos; sale lo justo, con los ojos en los cuernos entornados de desconfianza y
    morritos de no abrir a nadie.
    var="hoj": el Caracol de hojalata (40), el mismo caracol con la concha de hojalata remachada (era una regadera
    vieja: lleva el asa encima y el pitorro con su alcachofa), sin hielo."""
    C = Comp(128, 96); rnd = random.Random(29); rs = np.random.RandomState(29)
    hoj = var == "hoj"
    # el pie: pegado al suelo, largo y bajo, con el canto ondulado de la baba
    pie = C.poly(curva([(6, 88), (10, 80), (22, 74), (44, 72), (70, 72), (96, 74), (116, 80), (122, 88), (100, 90.4), (60, 90.6), (20, 90.4)], 6))
    # el cuello y la cabeza, que se alzan a la izquierda
    cuello = C.poly(curva([(12, 84), (12, 70), (16, 58), (24, 52), (34, 52), (42, 58), (46, 70), (48, 82)], 6))
    cuerpo = pie | cuello
    I = C.I_borde(cuerpo, R=8) * 0.75 + 0.15 - np.clip((C.yy - 70) / 40, 0, 0.2)
    C.pieza(cuerpo, C.color(np.clip(I, 0, 1), BABOSA, dither=0.35), perfil=BABOSA[9])
    # piel: tubérculos con su luz, y el canto del pie con brillo de baba
    for _ in range(26):
        ys, xs = np.where(ndimage.binary_erosion(cuerpo, iterations=2))
        k = rs.randint(len(xs)); x, y = xs[k], ys[k]
        C.px([(x, y)], BABOSA[1]); C.px([(x + 1, y + 1)], BABOSA[6])
    canto = pie & ~np.roll(pie, -2, 0) & np.roll(pie, -1, 0)
    C.rgb[canto] = rgb(BABOSA[2])
    # rastro de baba helada detrás (a la derecha) y delante: brilla
    rastro = C.poly(curva([(112, 90), (122, 89.4), (127, 90.4), (122, 91.8), (112, 91.6)], 4))
    C.pieza(rastro, plano_color(C, "#d8ecff" if not hoj else "#d8d4e8"), perfil="#9ab4d8" if not hoj else "#8a86a4")
    # los cuernos con los ojos en la punta: tallos que salen de la cabeza
    for (bx, by), (tx, ty) in (((22, 55), (14, 30)), ((34, 55), (38, 28))):
        tallo = C.capsula((bx, by), (tx, ty + 4), 2.6, 1.8)
        C.pieza(tallo, C.color(C.I_cil((bx, by), (tx, ty), 2.6, spec=0.2) * 0.85 + 0.1, BABOSA, dither=0.3), perfil=BABOSA[9])
    # la concha: espiral de hielo gruesa, que pesa; vidriada, con su vuelta exterior más clara y gruesa
    cx, cy, R = 80, 44, 36
    m, fr, vuelta, Ic = concha_espiral(C, cx, cy, R)
    m &= ~(C.yy > 80)                                                                # se apoya en el pie
    Ies = C.I_esfera(cx - 4, cy - 6, R * 1.1, R * 1.1, spec=0.2)                     # el volumen de toda la concha
    CK = HIELO_K if not hoj else HOJALATA
    ice = C.color(np.clip(Ic * 0.62 + Ies * 0.5 - 0.12 - vuelta * 0.04, 0, 1), CK, dither=0.35)
    C.pieza(m, ice, perfil=CK[10])
    junta = m & ((fr < 0.08) | (fr > 0.94))
    C.rgb[junta] = rgb(CK[10])
    C.oscurece(m & (fr >= 0.08) & (fr < 0.16), 0.8)                                    # la vuelta de dentro, hundida bajo la de fuera
    C.rgb[m & (fr > 0.84) & (fr <= 0.94) & (rs.rand(C.h, C.w) < 0.8)] = rgb(CK[1])  # el filo de cada vuelta, al sol
    if hoj:
        concha_hojalata(C, m, fr, vuelta, cx, cy, R, rs, rnd)
    if not hoj:
        # hielo: burbujas dentro, grietas blancas con su sombra azul, y escarcha en plumitas
        for _ in range(26):
            ys, xs = np.where(m & (fr > 0.25) & (fr < 0.8)); k = rs.randint(len(xs))
            C.px([(xs[k], ys[k])], HIELO_K[0]); C.px([(xs[k] + 1, ys[k] + 1)], HIELO_K[4])
        for pts in ([(58, 30), (62, 34), (61, 39)], [(96, 22), (100, 27)], [(104, 54), (99, 58), (100, 63)], [(70, 66), (75, 68)]):
            C.trazo([(x + 1, y + 1) for x, y in pts], HIELO_K[7], solo=m); C.trazo(pts, HIELO_K[0], solo=m)
        borde = m & ~ndimage.binary_erosion(m, iterations=2) & (C.yy < cy)
        ys, xs = np.where(borde)
        for k in rs.choice(len(xs), 50, replace=False):
            a = rnd.uniform(-math.pi, 0); L = rnd.uniform(1.2, 2.6)
            C.trazo([(xs[k], ys[k]), (xs[k] + math.cos(a) * L, ys[k] + math.sin(a) * L)], "#f4fbff")
        # el brillo del hielo vidriado: un arco blanco arriba a la izquierda, partido
        for a0, a1, rr in ((2.3, 2.9, R - 4.5), (3.0, 3.25, R - 4.5), (2.5, 2.9, R * 0.55)):
            q = [(cx + math.cos(t) * rr, cy - math.sin(t) * rr) for t in np.linspace(a0, a1, 8)]
            C.trazo(q, "#ffffff", solo=m)
        # el gorro de nieve encima de la concha
        nv, In = union_I(C, [(70, 12, 9, 4.4), (82, 9.6, 10, 5.0), (94, 12.6, 8, 4.0), (62, 15.6, 5, 3.0)], spec=0.2)
        nv &= C.yy > 4
        C.pieza(nv, C.color(np.clip(In * 0.7 + 0.35, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[7])
        # la boca de la concha: un reborde de hielo grueso que tapa el nacimiento del cuello
        # carámbanos que cuelgan de la concha
        for x, y, L, W in ((60, 78, 7, 1.8), (66, 80, 5, 1.4), (100, 74, 8, 2.0), (108, 66, 6, 1.6), (93, 78, 4.4, 1.3)):
            carambano(C, x, y, L, W)
    # los ojos en la punta de los cuernos: dos bolitas con ojo de dibujo, entornados de desconfianza, de reojo
    for (tx, ty), s_ in (((14, 28), 1), ((38, 26), -1)):
        bola = C.elipse(tx, ty, 7.0, 6.6)
        C.pieza(bola, C.color(C.I_esfera(tx - 1.6, ty - 2, 7, 7, spec=0.3), BABOSA, dither=0.3), perfil=BABOSA[9])
        ojo_dibujo(C, tx, ty + 0.4, 5.8, 5.4, ["#ffffff", "#d8f4ff", "#8cd0f4", "#4a92d0", "#2a5a9e", "#142e5a"] if not hoj else
                   ["#fff8e0", "#ffe0a0", "#e8b060", "#b87a34", "#7a4a1c", "#40240c"], s_,
                   ceno=0.48, inclina=-0.12 * s_ * -1, almendra=0.2, iris_t=0.95, mira=(-1.4, 0.6), pupila="#0a1430",
                   blanco=("#ffffff", "#eef4ff", "#b4c4dc"), linea=TINTA, solo=bola)
        C.trazo([(tx - 5.2, ty - 2.4), (tx, ty - 4.0), (tx + 5.2, ty - 2.6)], BABOSA[7], solo=bola)   # el párpado gordo
    # morritos de no abrir: boca pequeña y apretada hacia un lado, con el labio de abajo salido
    boca = C.poly(curva([(18, 66), (24, 64.6), (30, 65.4), (29, 67.6), (24, 67.4), (19, 68)], 4))
    pinta(C, boca, plano_color(C, "#3c2a4a"))
    C.rgb[_borde_hacia(boca, 0, 1) & boca] = rgb(BABOSA[1])
    C.px([(17.4, 67.0)], TINTA)
    # moflete de frío
    C.tinte(C.elipse(36, 64, 3.6, 2.0) & cuello, "#c890b8", 0.35)
    return C


HOJALATA = tonos(["#ffffff", "#eef0f6", "#d0d4e0", "#acb2c4", "#888ea4", "#686c84", "#4c4e66", "#34344a", "#202032"], 12)
OXIDO_H = ["#e09a5a", "#b86a36", "#8a4624", "#5a2a18"]


def concha_hojalata(C, m, fr, vuelta, cx, cy, R, rs, rnd):
    """La concha de hojalata (una regadera vieja): remaches a lo largo de la junta de la espiral, costuras soldadas
    que cruzan la vuelta de fuera, abolladuras con su luz y su sombra, brillo especular partido, algo de óxido que
    escurre de los remaches, el asa remachada encima y el pitorro con su alcachofa."""
    # brillo especular de metal: un arco blanco, partido, arriba a la izquierda, y la luz rebotada cálida abajo
    for a0, a1, rr in ((2.25, 2.75, R - 5.0), (2.9, 3.2, R - 5.0), (2.4, 2.8, R * 0.56)):
        q = [(cx + math.cos(t) * rr, cy - math.sin(t) * rr) for t in np.linspace(a0, a1, 8)]
        C.trazo(q, "#ffffff", solo=m)
    reb = m & (np.hypot(C.xx - cx, C.yy - cy) > R - 4) & (C.yy > cy + 12) & (C.xx > cx - 10)
    C.tinte(reb, "#c8a070", 0.25)
    # costuras soldadas: tres cortes que cruzan la vuelta de fuera, con su cordón de estaño
    for a in (0.35, 1.6, 2.6):
        p0 = (cx + math.cos(a) * (R - 11), cy - math.sin(a) * (R - 11)); p1 = (cx + math.cos(a) * (R - 0.5), cy - math.sin(a) * (R - 0.5))
        C.trazo([p0, p1], HOJALATA[7], solo=m); C.trazo([(p0[0] - 1, p0[1]), (p1[0] - 1, p1[1])], HOJALATA[1], solo=m)
    # remaches a lo largo de la junta de cada vuelta: cúpulas con su brillo y su sombra
    ys, xs = np.where(m & (fr > 0.86) & (fr < 0.9) & (C.yy < 80))
    usados = []
    orden = rs.permutation(len(xs))
    for k in orden:
        x, y = xs[k] + 0.5, ys[k] + 0.5
        if any(abs(x - u) + abs(y - v) < 6.4 for u, v in usados): continue
        usados.append((x, y))
        C.pieza(C.elipse(x, y, 1.4, 1.4), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.5, 1.5, spec=0.8), HOJALATA, dither=0), perfil=HOJALATA[9])
        if rs.rand() < 0.3:                                                          # óxido que escurre del remache
            for j in range(rs.randint(2, 5)):
                if m[int(y + 2 + j), int(x)]: C.px([(x, y + 2 + j)], OXIDO_H[min(3, j)])
    # abolladuras: un hoyo con la sombra arriba a la izquierda y la luz abajo a la derecha
    for x, y, r in ((98, 30, 3.0), (66, 60, 2.6), (106, 56, 2.4)):
        h = C.elipse(x, y, r, r * 0.8) & m
        C.oscurece(h & (C.xx + C.yy < x + y), 0.72); C.tinte(h & (C.xx + C.yy > x + y + 1), "#ffffff", 0.35)
    # el asa de la regadera, remachada en lo alto de la concha: una cinta de chapa en arco
    asa = np.zeros((C.h, C.w), bool)
    pts = [(cx - 14, cy - R + 6), (cx - 10, cy - R - 4), (cx, cy - R - 7.4), (cx + 10, cy - R - 4.6), (cx + 15, cy - R + 5)]
    pts = curva(pts, 6, cerrada=False)
    for p, q in zip(pts, pts[1:]): asa |= C.capsula(p, q, 1.9)
    asa &= ~m | (np.hypot(C.xx - cx, C.yy - cy) > R - 3.0)
    I = np.clip(C.I_borde(asa, R=2, spec=0.7) * 0.8 + 0.15, 0, 1)
    C.pieza(asa, C.color(I, HOJALATA, dither=0.2), perfil=HOJALATA[9])
    C.trazo([(x - 0.6, y - 1.0) for x, y in pts], HOJALATA[0], solo=asa)
    # dónde se sujeta: en cada punta, una orejeta de chapa soldada a la concha (sigue su curva), con dos remaches; el
    # asa entra en ella y la orejeta echa su sombra sobre la concha
    for p0 in (pts[0], pts[-1]):
        a0 = math.atan2(cy - p0[1], p0[0] - cx)
        ore = m & (np.hypot(C.xx - cx, C.yy - cy) > R - 7.5) & (np.abs(np.arctan2(cy - C.yy, C.xx - cx) - a0) < 0.13)
        ore |= C.elipse(cx + math.cos(a0) * (R - 7.5), cy - math.sin(a0) * (R - 7.5), 3.6, 2.2, rot=-a0 + math.pi / 2) & m
        Io = np.clip(C.I_borde(ore, R=2.2, spec=0.6) * 0.75 + 0.2, 0, 1)
        C.pieza(ore, C.color(Io, HOJALATA, dither=0.15), perfil=HOJALATA[9])
        C.oscurece(np.roll(np.roll(ore, 2, 0), 1, 1) & m & ~ore, 0.7)                 # su sombra sobre la concha
        for t in (R - 2.4, R - 5.6):                                                  # los dos remaches
            x, y = cx + math.cos(a0) * t, cy - math.sin(a0) * t
            C.pieza(C.elipse(x, y, 1.3, 1.3), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.4, 1.4, spec=0.8), HOJALATA, dither=0), perfil=HOJALATA[9])
    # el pitorro: un tubo que sale de la concha hacia arriba y atrás, con la alcachofa agujereada en la punta
    a, b = (cx + 22, cy + 26), (cx + 35.0, cy + 4.0)
    tubo = C.capsula(a, b, 3.6, 2.2)
    C.pieza(tubo, C.color(np.clip(C.I_cil(a, b, 3.0, spec=0.7) * 0.9, 0, 1), HOJALATA, dither=0.2), perfil=HOJALATA[9])
    C.pieza(C.elipse(a[0], a[1], 5.0, 3.0, rot=0.6), C.color(np.clip(C.I_esfera(a[0] - 1.5, a[1] - 1.5, 5.4, 3.6, spec=0.6), 0, 1), HOJALATA, dither=0.2), perfil=HOJALATA[9])
    for t in (0.3, 0.62):                                                           # remaches del collar del pitorro
        C.px([(a[0] + (b[0] - a[0]) * 0.02 - 3 + t * 6, a[1] - 1 + t * 2)], HOJALATA[1])
    # la alcachofa: un embudo que se abre al final del pitorro y la tapa redonda agujereada, de cara (perpendicular
    # al tubo), para que se lea regadera y no un palo con punta
    ux, uy = (b[0] - a[0]), (b[1] - a[1]); n_ = math.hypot(ux, uy); ux, uy = ux / n_, uy / n_
    e0 = (b[0] - ux * 1.0, b[1] - uy * 1.0); e1 = (b[0] + ux * 4.6, b[1] + uy * 4.6)
    emb = C.capsula(e0, e1, 2.2, 5.8)
    C.pieza(emb, C.color(np.clip(C.I_cil(e0, e1, 4.0, spec=0.7) * 0.9, 0, 1), HOJALATA, dither=0.2), perfil=HOJALATA[9])
    rot = math.atan2(uy, ux)
    tapa = C.elipse(e1[0] + ux * 0.8, e1[1] + uy * 0.8, 3.2, 7.4, rot=rot)
    C.pieza(tapa, C.color(np.clip(C.I_esfera(e1[0] - 2.4, e1[1] - 2.4, 5.0, 7.0, spec=0.5) * 0.7 + 0.25, 0, 1), HOJALATA, dither=0.15), perfil=HOJALATA[9])
    vx, vy = -uy, ux
    for t, q in ((-4.6, 1.2), (-1.6, 1.2), (1.6, 1.2), (4.6, 1.2), (-3.1, -0.2), (0.0, -0.2), (3.1, -0.2)):   # los agujeros de la tapa
        C.px([(e1[0] + ux * (0.6 + q) + vx * t, e1[1] + uy * (0.6 + q) + vy * t)], HOJALATA[10])


GUIONES4["C29"] = caracol
GUIONES4["V_CARACOL_HOJ"] = lambda: caracol("hoj")


# ---------------------------------------------------------------- 30 C30 sapo de roca (128x112)
from villanos_tramo3 import PIEDRA_G, CARBON, BRASA
from hd2 import miembro
PANZA_S = tonos(["#fff6e0", "#eadcbc", "#cbbb98", "#a89a7c", "#857a64", "#625a4e"], 9)


def verrugas(C, m, n, rs, ramp, rmin=1.4, rmax=2.6):
    """Verrugas de piedra: bultitos con la luz arriba a la izquierda y su sombra abajo a la derecha."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=3))
    for _ in range(n):
        k = rs.randint(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5; r = rs.uniform(rmin, rmax)
        b = C.elipse(x, y, r, r * 0.9) & m
        C.oscurece(C.elipse(x + 0.8, y + 0.9, r, r * 0.9) & m & ~b, 0.84)
        pinta(C, b, C.color(np.clip(C.I_esfera(x - r * 0.3, y - r * 0.4, r * 1.2, r * 1.2, spec=0.2) * 0.75 + 0.3, 0, 1), ramp, dither=0.1))


def estrella(C, x, y, L, color="#ffffff"):
    """Destello de cuatro puntas (presume)."""
    C.px([(x, y)], color)
    for k in range(1, L + 1):
        c = color if k < L else "#fff0a0"
        C.px([(x + k, y), (x - k, y), (x, y + k), (x, y - k)], c)


# variantes del sapo: la misma forma y la misma piedra debajo, con otro matiz y el material nuevo encima
PIEDRA_V = tonos(["#e2e8c4", "#bcc69c", "#98a47e", "#7a8466", "#5e6656", "#464c4c", "#30343c", "#1c1e26"], 11)   # piedra de charca, verdosa
PANZA_V = tonos(["#f4f8dc", "#dde4b8", "#bcc894", "#98a676", "#76825e", "#56604a"], 9)
PIEDRA_C = tonos(["#a89098", "#7e6a74", "#5e4c58", "#463844", "#342834", "#241c26", "#18121a", "#0e0a10"], 11)  # carbón
PANZA_C = tonos(["#b8a0a4", "#94787e", "#725a62", "#56424c", "#3e2e38", "#2a1e26"], 9)
BABA = tonos(["#f4ffd0", "#d0f890", "#a4e860", "#78cc40", "#52a42c", "#367a20", "#1e4c14"], 9)
CHAPA = tonos(["#fffbd8", "#ffe890", "#f8c840", "#d89a20", "#a86c14", "#6e400c", "#3c2006"], 10)


def babas(C, chorros, rnd):
    """Chorros de baba de gelatina: gruesos arriba, se estiran en el medio y acaban en una gota gorda."""
    capa = np.zeros((C.h, C.w), bool)
    for x0, y0, L, W in chorros:
        x1 = x0 + rnd.uniform(-0.8, 0.8)
        r_fn = lambda t, W=W: W * (1.0 - 0.42 * math.sin(math.pi * min(1.0, t * 1.15))) + 0.3
        mm, T, D = _espina(C, [(x0, y0), (x0 + (x1 - x0) * 0.5, y0 + L * 0.55), (x1, y0 + L)], r_fn)
        capa |= mm | C.elipse(x1, y0 + L, W * 1.2, W * 1.3)
    return capa


def pinta_baba(C, capa):
    """Baba translúcida: deja ver lo de debajo, con el canto claro arriba a la izquierda y brillos blancos."""
    debajo = C.rgb.copy().astype(float)
    I = C.I_borde(capa, R=3, spec=0.7) * 0.75 + 0.3
    col = C.color(np.clip(I, 0, 1), BABA, dither=0.25).astype(float)
    col = col * 0.78 + debajo * 0.22
    C.pieza(capa, col.astype(np.uint8), perfil=BABA[6])
    C.rgb[capa & ~np.roll(capa, 1, 0) & ~np.roll(capa, 1, 1) & np.roll(capa, -1, 0)] = rgb(BABA[0])


SAPO_OJOS = ((42.0, 34.0), (86.0, 34.0))                                             # centros de las dos cúpulas
GUIJARRO = tonos(["#f2f0f6", "#cecbdc", "#a4a2b8", "#7c7a92", "#56546a"], 7)
BOCA_SAPO = "#2a1e1a"


def _contorno(cx, cy, rx, ry, rnd, n=12, jit=0.07, suelo=None):
    """Unos pocos puntos de control alrededor de un óvalo, algo mellados (canto de roca, nunca un círculo)."""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n; r = 1 + rnd.uniform(-jit, jit)
        x, y = cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r
        if suelo is not None: y = min(y, suelo + rnd.uniform(-0.5, 0.5))
        pts.append((x, y))
    return pts


def _dedo(C, a, b, r, ramp, f):
    """Un dedo romo de piedra: un rollo con la yema redonda, la luz arriba a la izquierda."""
    m = C.capsula(a, b, r, r * 0.9)
    I = np.maximum(C.I_cil(a, b, r, spec=0.15), np.where(C.elipse(b[0], b[1], r, r * 0.85), C.I_esfera(b[0] - 0.6, b[1] - 0.8, r * 1.15, r, spec=0.25), 0))
    m |= C.elipse(b[0], b[1], r, r * 0.85)
    C.pieza(m, C.color(np.clip(I * f * 0.9 + 0.06, 0, 1), ramp, dither=0.25), perfil=ramp[9])
    C.px([(b[0] - 0.6, b[1] - 1.0)], ramp[1] if f > 0.9 else ramp[2])
    return m


def _surco(C, pts, m, oscuro, claro, rnd_m=None, prob=0.75):
    """Grieta de roca: el surco oscuro, su lado en sombra arriba a la izquierda y el labio con luz abajo a la derecha."""
    C.trazo([(x - 1, y) for x, y in pts], oscuro[0], solo=m)
    C.trazo(pts, oscuro[1], solo=m)
    lab = np.zeros((C.h, C.w), bool)
    for x, y in pts[:-1]:
        xi, yi = int(round(x + 1)), int(round(y + 1))
        if 0 <= xi < C.w and 0 <= yi < C.h: lab[yi, xi] = True
    if rnd_m is not None: lab &= rnd_m < prob
    C.rgb[lab & m] = rgb(claro)


def sapo(var=None):
    """El Sapo de roca (30), sentado y achaparrado como un pedrusco, como en su diseño a 1x: el cuerpo de bloques de
    roca con musgo, las ancas recogidas a los lados, las patas delanteras apoyadas delante y los ojos en dos cúpulas de
    roca encima de la cabeza. Presume de lo redondo que es: saca el buche, liso y claro, con su brillo; párpados de
    piedra caídos de puro ufano y una sonrisa ancha de oreja a oreja. Cara de dibujo: ojos grandes de sapo, con la
    pupila en barra, y boca grande y simple.
    var="gel": el Rey sapo baboso (37), la misma roca, con el verde de charca solo en las sombras, chorreando baba de
    gelatina verde y con su corona de chapa. var="brasas": el Sapo de brasas (43), la misma roca chamuscada alrededor
    de grietas de brasa, con el buche al rojo."""
    C = Comp(128, 112); rnd = random.Random(30); rs = np.random.RandomState(30)
    PG, PZ = PIEDRA_G, PANZA_S
    if var == "gel":
        _charco_baba(C)
    rr = lambda: rs.rand(C.h, C.w)
    # ---- las ancas, recogidas a los lados: dos bloques de roca gordos, medio tapados por el cuerpo, con tres dedos
    # romos que asoman hacia fuera, apoyados en el suelo
    patas = np.zeros((C.h, C.w), bool); ancas = []
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 0.88 if d < 0 else 0.78
        anca = roca_g(C, [(X(31), 79), (X(40), 73.6), (X(50), 74.4), (X(57.4), 80), (X(61), 89), (X(59), 98.6), (X(51), 103.4),
                          (X(39), 104), (X(31), 99)], rnd, 3, f, mordiscos=[(X(56), 76, 2.2)], grietas=1, R=7)
        patas |= anca; ancas.append(anca)
        for u, v in ((48, 0.0), (53.4, 0.5), (58.0, 1.0)):
            patas |= _dedo(C, (X(u - 3), 101.6), (X(u + 0.6), 105.6 + v * 0.3), 2.6, PG, f)
    # ---- el cuerpo: un pedrusco ancho y bajo, de bloques (facetas con su arista), con la cabeza que es lo alto
    cuerpo = roca_g(C, [(19, 103), (15.4, 88), (16.4, 72), (22, 58), (32, 47.4), (46, 40.6), (64, 38.2), (82, 40.6), (96, 47.4),
                        (106, 58), (111.6, 72), (112.6, 88), (109, 103), (64, 104.6)], rnd, 8, 0.88,
                    mordiscos=[(17.6, 62, 2.6), (110.4, 67, 2.4), (30, 48, 1.8)], grietas=3, R=15)
    vol = C.I_esfera(52, 50, 74, 64, spec=0.0)                                          # el pedrusco entero es redondo
    C.rgb[cuerpo] = (C.rgb[cuerpo] * (0.74 + 0.3 * vol[cuerpo])[:, None]).clip(0, 255).astype(np.uint8)
    # la luz rebotada del suelo en el costado de la sombra: separa la roca del fondo
    dfuera = ndimage.distance_transform_edt(cuerpo)
    reb = cuerpo & (dfuera > 1.5) & (dfuera < 4.5) & (C.xx > 92) & (C.yy > 60)
    _mezcla(C, reb, PG[3], np.clip((C.xx - 92) / 20, 0, 1) * 0.45 * (rs.rand(C.h, C.w) < 0.8))
    _surco(C, [(103, 70), (99, 76), (101.4, 82), (98, 88)], ndimage.binary_erosion(cuerpo, iterations=3), (PG[7], PG[9]), PG[4], rr())
    # ---- las patas delanteras, apoyadas delante: bloques cortos que salen de debajo del buche, con tres dedos
    delante = np.zeros((C.h, C.w), bool)
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 1.0 if d < 0 else 0.84
        cx = X(26.5)
        pata = roca_g(C, [(cx - 7.6, 86), (cx - 1, 82.6), (cx + 6.4, 84.6), (cx + 8.4, 92), (cx + 8.6, 100.4), (cx + 2, 102.6),
                          (cx - 6.4, 102.4), (cx - 8.8, 95)], rnd, 3, f, grietas=0, R=5)
        delante |= pata
    # ---- el buche, que saca de puro orgullo: canto rodado claro, liso y abombado, de piedra (poros, una grieta)
    rp = np.random.RandomState(301)
    ruido = ndimage.gaussian_filter(rp.rand(C.h, C.w), 1.2); ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
    b0 = C.poly(curva([(35, 64), (46, 57.4), (64, 55.2), (82, 57.4), (93, 64), (97.4, 76), (94, 88.4), (83, 96.6), (64, 99.6),
                       (45, 96.6), (34, 88.4), (30.6, 76)], 8))
    sd = ndimage.distance_transform_edt(b0) - ndimage.distance_transform_edt(~b0)
    buche = cuerpo & ((sd + ruido * 0.7) > 0.2)
    Ib = C.I_esfera(57, 69, 37, 31, spec=0.4, brillo=7)
    semp = np.array([(48, 66), (70, 63), (86, 78), (50, 86), (72, 90), (62, 76)], float)
    dvp = np.sqrt((C.xx[..., None] - semp[:, 0]) ** 2 + (C.yy[..., None] - semp[:, 1]) ** 2 * 1.3) + ruido[..., None] * np.array([2, -2, 2, -2, 2, 1])
    celp = np.argmin(dvp, axis=2); dsp = np.sort(dvp, axis=2)
    incl = np.array([0.05, 0.02, -0.06, 0.0, -0.05, 0.04])
    Ip = np.clip(Ib * 1.05 - 0.02 + incl[celp] - 0.12 * np.clip((C.xx - 70) / 30, 0, 1), 0, 1)
    C.pieza(buche, C.color(Ip, PZ, dither=0.3))
    nb = ndimage.binary_erosion(buche, iterations=2)
    C.rgb[buche & ~np.roll(buche, 1, 0) & (C.xx < 70) & (rp.rand(C.h, C.w) < 0.8)] = rgb(PZ[0])     # el canto con luz
    C.rgb[buche & ~np.roll(buche, -1, 0) & (C.xx > 52) & ~delante] = rgb(PZ[6])                     # y el de abajo, en sombra
    junta = nb & ((dsp[..., 1] - dsp[..., 0]) < 1.0) & (ndimage.gaussian_filter(rp.rand(C.h, C.w), 1.6) > 0.5)
    C.rgb[junta] = rgb(PZ[3])
    # las arrugas del buche, que siguen lo abombado (como en el 1x), partidas
    for y0, a in ((72, 4.0), (80.6, 4.6), (89, 3.6)):
        pts = [(x, y0 + a * (1 - ((x - 64) / 30) ** 2)) for x in range(40, 90, 3)]
        corte = ndimage.gaussian_filter(rp.rand(C.h, C.w), 1.4) > 0.44
        C.trazo(pts, PZ[4], solo=nb & corte)
        C.trazo([(x, y + 1) for x, y in pts], PZ[1], solo=nb & corte & ~(C.yy < 0))
    _surco(C, [(80, 62), (83, 67), (82.4, 71), (86, 75)], nb, (PZ[3], PZ[5]), PZ[0], rp.rand(C.h, C.w))
    ys, xs = np.where(nb)
    for k in rs.choice(len(xs), 20, replace=False):                                     # poros
        C.px([(xs[k], ys[k])], PZ[4]); C.px([(xs[k] + 1, ys[k] + 1)], PZ[1])
    C.rgb[C.elipse(50.0, 65.4, 2.4, 1.4) & buche] = rgb("#ffffff")                          # el brillo de canto pulido
    # ---- los dedos de las patas delanteras, por delante del buche
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 1.0 if d < 0 else 0.84
        cx = X(26.5)
        for dx in (-5.6, 0.0, 5.6):
            delante |= _dedo(C, (cx + dx * 0.8, 99.4), (cx + dx * 1.18, 105.4), 2.9, PG, f)
    # ---- guijarros incrustados en la roca, como en el 1x
    for x, y, r in ((22, 76, 2.6), (103, 86, 2.6)):
        g = C.elipse(x, y, r * 1.15, r)
        C.pieza(g, C.color(C.I_esfera(x - 0.5, y - 0.6, r * 1.2, r, spec=0.4), GUIJARRO, dither=0), perfil=GUIJARRO[6])
    # ---- la boca: ancha de oreja a oreja, una sola línea gorda que sube en las comisuras (sonrisa de suficiencia;
    # la de la derecha, un poco más arriba), con el labio de abajo pillando la luz y un hoyuelo en cada punta
    boca = curva([(22.6, 54.4), (28, 58.6), (40, 62.8), (52, 64.8), (64, 65.4), (76, 64.6), (88, 62.2), (98.6, 57.6), (104.6, 51.8)],
                 6, cerrada=False)
    boca_m = np.zeros((C.h, C.w), bool)
    for x, y in boca: boca_m |= C.elipse(x, y, 1.5, 1.45)
    boca_m &= cuerpo
    C.rgb[boca_m] = rgb(BOCA_SAPO if var != "brasas" else "#1a0a08")
    C.trazo([(x + 0.3, y + 2.0) for x, y in boca[4:-4]], PZ[0], solo=cuerpo & ~boca_m)
    C.trazo([(x + 0.3, y - 2.0) for x, y in boca[6:-6]], PG[6], solo=cuerpo & ~boca_m & ~buche)
    for pts in ([(23.4, 54.6), (21.0, 51.4), (21.4, 48.6)], [(104.4, 52.2), (107.2, 49.6), (107.4, 46.4)]):
        C.trazo(pts, BOCA_SAPO, solo=cuerpo); C.trazo([(x + 1, y) for x, y in pts[1:]], PG[1], solo=cuerpo & ~boca_m)
    # ---- los mofletes, hinchados de orgullo: dos bultos de luz sobre las comisuras
    for x0, y0 in ((28, 50.0), (100, 47.6)):
        mm = C.elipse(x0, y0, 7.0, 4.4) & cuerpo & ~boca_m
        pinta(C, mm, C.color(np.clip(C.I_esfera(x0 - 1.4, y0 - 1.6, 7.6, 5.0, spec=0.2) * 0.55 + (0.36 if x0 < 64 else 0.26), 0, 1), PG, dither=0.3))
    # ---- las cúpulas de los ojos, encima de la cabeza: dos bloques de roca redondos que tapan la coronilla
    cupulas = np.zeros((C.h, C.w), bool)
    for (ex, ey), d in zip(SAPO_OJOS, (-1, 1)):
        f = 1.0 if d < 0 else 0.88
        cup = roca_g(C, _contorno(ex, ey - 0.6, 13.6, 11.6, rnd, 11, 0.06), rnd, 3, f, grietas=0, R=8)
        cupulas |= cup
    # ---- el musgo, en mechones: matas en lo alto y en las repisas, y barbas que cuelgan de los cantos
    if var != "brasas":
        for x0, y0, w, ang in ((57, 40.2, 11, -1.57), (21, 59, 6, 1.45), (103.4, 60, 5, 1.7), (9, 80, 6, -1.4), (28, 44.6, 5, -1.9),
                               (97, 43.6, 5, -1.2), (70, 103, 5, -1.57)):
            for k in range(int(w * 3.0)):
                a = ang + rnd.uniform(-0.5, 0.5)
                mechon(C, x0 + rnd.uniform(0, w), y0 + rnd.uniform(-0.8, 1.0), a, rnd.uniform(3.0, 5.6) * (1.4 if ang > 0 else 1), 0.95, MUSGO, MUSGO[6])
    # ---- los ojos: grandes, de sapo, con el iris de ámbar, la pupila en barra y el párpado de piedra caído de puro
    # ufano (te mira por encima del hombro); el de la derecha, un pelo más alzado, como quien se sabe guapo
    iris = {None: ["#fffbd0", "#ffe070", "#f0b030", "#c87818", "#8a4a10", "#4a2408"],
            "gel": ["#f8ffd0", "#e0f880", "#b4e040", "#7cb020", "#4a7414", "#24400a"],
            "brasas": ["#fff4b0", "#ffd860", "#ffa030", "#f06a1e", "#b8261a", "#5a0c0c"]}[var]
    ojos = np.zeros((C.h, C.w), bool)
    for (ex, ey), d, ceno in zip(SAPO_OJOS, (-1, 1), (0.5, 0.42)):
        s = -d; x, y, rx, ry = ex + d * 0.4, ey + 1.4, 9.2, 8.0
        inclina = 0.18; mira = (s * 1.2, 0.9)
        # el párpado de piedra: media cúpula lisa que baja sobre el ojo, con su canto de luz y su pliegue arriba
        corte = y - ry + ceno * ry + (C.xx - x) * s * inclina * ry / rx
        E = C.elipse(x, y + 0.2, rx + 1.4, ry + 1.2)
        par = E & (C.yy < corte + 1) & cupulas
        Ip = C.I_esfera(x - 2, y - 3, rx + 3, ry + 1, spec=0.3, brillo=8) * (1.0 if d < 0 else 0.86)
        pinta(C, par, C.color(np.clip(Ip * 0.9 + 0.1, 0, 1), PG, dither=0.25))
        C.rgb[par & ~np.roll(E, 1, 0)] = rgb(PG[8])                                    # el pliegue con la cúpula
        filo = par & ~np.roll(par, -1, 0) & (C.xx < x + rx * 0.5)
        m = ojo_dibujo(C, x, y, rx, ry, iris, s, ceno=ceno, inclina=inclina, mejilla=0.32, almendra=0.15, iris_t=0.98,
                       pupila_t=0, mira=mira, brillos=False, blanco=("#fffcf0", "#f2e8d4", "#c8b8a0"), linea=TINTA, solo=cupulas)
        ojos |= m
        ix, iy = x + mira[0] + s * rx * 0.08, y + mira[1] + ry * 0.12
        irx, iry = rx * 0.62 * 0.98, ry * 0.86 * 0.98
        sup = C.yy < corte + 1.9
        C.rgb[C.elipse(ix, iy + 0.6, irx * 0.62, iry * 0.26) & m & ~sup] = rgb("#1a0e04")   # pupila de sapo, en barra
        C.rgb[C.elipse(ix - irx * 0.42, iy - iry * 0.02, 1.5, 1.2) & m & ~sup] = rgb("#ffffff")
        C.rgb[C.elipse(ix + irx * 0.42, iy + iry * 0.5, 0.8, 0.7) & m & ~sup] = rgb("#ffffff")
        C.rgb[filo & (C.yy < corte + 1)] = rgb(PG[1])                                  # el canto del párpado, con luz
    C.cara = ojos | boca_m; C.ojos = ojos
    if var == "brasas":
        _brasas_sapo(C, cuerpo, ancas, cupulas, buche, delante)
    if var == "gel":
        _sombras_charca(C)
    # ---- presume: un destello en el buche y otro al aire
    estrella(C, 49, 65, 2)
    estrella(C, 116, 26, 3); estrella(C, 11, 36, 2)
    # ---- guijarros y polvillo a sus pies
    if var != "gel":
        for x, y, r in ((5.0, 107.6, 1.9), (122.4, 107.0, 1.8), (12.0, 109.0, 1.2), (116.0, 109.4, 1.3)):
            g = C.elipse(x, y, r * 1.3, r)
            C.pieza(g, C.color(C.I_esfera(x - 0.4, y - 0.5, r * 1.3, r, spec=0.4), GUIJARRO, dither=0), perfil=GUIJARRO[6])
    if var == "gel":
        _baba_rey(C, cuerpo | cupulas, rnd)
    if var == "brasas":
        chispas(C, [(20, 30, 1), (108, 40, 1), (8, 66, 0), (120, 58, 1), (100, 12, 0), (26, 12, 0)])
    return C


def _fuera_cara(C):
    """Lo que no se toca al pasar el material nuevo: los ojos y la boca."""
    return ~ndimage.binary_dilation(C.cara, iterations=1)


def _mezcla(C, m, color, f):
    """Mezcla el color con un factor por píxel (f: mapa 0..1)."""
    f = f[m][:, None]; C.rgb[m] = (C.rgb[m] * (1 - f) + np.array(rgb(color), float) * f).astype(np.uint8)


def grieta_viva(C, pts, wmax, rnd, ramas=2, desc=3, _rama=False):
    """Una grieta de roca que sigue la forma de la piedra: el trazo sale de unos pocos puntos de control (spline) con un
    temblor irregular, no de tramos rectos; es gruesa y caliente en el centro y se afila hasta un hilo en las puntas, se
    ramifica (ramas que nacen del tronco y se afilan) y lleva desconchones en los bordes. Devuelve (máscara, calor,
    desconchones): el calor es lo hondo que está cada píxel dentro de la grieta (el centro, más caliente)."""
    P = curva(pts, 10, cerrada=False)
    q = [P[0]]                                                                       # remuestreo cada ~0.4 px
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 0.4))
        q += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1)]
    q = np.array(q); N = len(q)
    tg = np.gradient(q, axis=0); tg /= np.maximum(np.hypot(tg[:, 0], tg[:, 1]), 1e-6)[:, None]
    nr = np.c_[-tg[:, 1], tg[:, 0]]
    s_ = np.linspace(0, 1, N); fases = [rnd.uniform(0, 6.3) for _ in range(4)]
    tiembla = (0.55 * np.sin(s_ * N * 0.11 + fases[0]) + 0.4 * np.sin(s_ * N * 0.29 + fases[1])
               + 0.3 * np.sign(np.sin(s_ * N * 0.47 + fases[2])) * np.abs(np.sin(s_ * N * 0.83 + fases[3]))) * (0.6 + 0.4 * np.sin(np.pi * s_))
    q = q + nr * tiembla[:, None]
    grosor = 0.8 + 0.4 * np.sin(s_ * N * 0.17 + fases[1]) * np.sin(s_ * N * 0.05 + fases[2])
    perfil = (1 - s_) ** 0.85 if _rama else np.sin(np.pi * np.clip(s_ * 1.04 - 0.02, 0, 1)) ** 0.75
    W = np.maximum(wmax * perfil * grosor, 0.3)
    m = np.zeros((C.h, C.w), bool); calor = np.zeros((C.h, C.w)); chip = np.zeros((C.h, C.w), bool)
    for (x, y), w in zip(q, W):
        x0, x1 = max(0, int(x - w - 2)), min(C.w, int(x + w + 3)); y0, y1 = max(0, int(y - w - 2)), min(C.h, int(y + w + 3))
        if x0 >= x1 or y0 >= y1: continue
        d = np.hypot(C.xx[y0:y1, x0:x1] - x, C.yy[y0:y1, x0:x1] - y)
        r = max(w, 0.5)
        m[y0:y1, x0:x1] |= d <= r
        calor[y0:y1, x0:x1] = np.maximum(calor[y0:y1, x0:x1], np.where(d <= r, w - d * 0.6, 0))
    for _ in range(ramas):                                                           # las ramas, que se afilan
        k = rnd.randint(int(N * 0.25), int(N * 0.75)); lado = rnd.choice((-1, 1))
        ang = math.atan2(tg[k, 1], tg[k, 0]) + lado * rnd.uniform(0.55, 1.0)
        L = rnd.uniform(0.28, 0.5) * N * 0.4
        x, y = q[k]; c1 = (x + math.cos(ang) * L * 0.5, y + math.sin(ang) * L * 0.5)
        ang2 = ang + lado * rnd.uniform(-0.4, 0.3)
        c2 = (c1[0] + math.cos(ang2) * L * 0.5, c1[1] + math.sin(ang2) * L * 0.5)
        mm, cc, ch = grieta_viva(C, [(x, y), c1, c2], W[k] * 0.62, rnd, ramas=1 if L > 7 else 0, desc=1, _rama=True)
        m |= mm; calor = np.maximum(calor, cc); chip |= ch
    for _ in range(desc):                                                            # desconchones en los bordes
        k = rnd.randint(int(N * 0.15), int(N * 0.85))
        if W[k] < 0.7: continue
        lado = rnd.choice((-1, 1)); r = rnd.uniform(0.9, 1.6)
        cx, cy = q[k] + nr[k] * lado * (W[k] + r * 0.5)
        chip |= C.elipse(cx, cy, r * 1.3, r * 0.9, rot=math.atan2(tg[k, 1], tg[k, 0]))
    return m, calor, chip & ~m


def _brasas_sapo(C, cuerpo, ancas, cupulas, buche, delante):
    """El Sapo de brasas: la misma roca de C30, también la panza clara con sus vetas; solo se oscurece y se chamusca
    junto a las grietas de brasa. Las grietas siguen la forma de cada roca (el costado, el anca, la cúpula, la panza):
    ramificadas, gruesas y al rojo blanco en el centro, finas en las puntas y con desconchones en los bordes; el
    resplandor sale de ellas y se apaga sobre la piedra. Reflejos naranjas en la roca cercana y un rebote en las patas
    delanteras."""
    sil = (C.dueno >= 0) & _fuera_cara(C)
    rnd = random.Random(433)
    ojos = ndimage.binary_dilation(C.ojos, iterations=2)
    zonas = {"buche": buche & ~delante, "cuerpo": cuerpo & ~buche & ~delante & ~cupulas,
             "anca_i": ancas[0] & ~cuerpo & ~delante, "anca_d": ancas[1] & ~cuerpo & ~delante, "cupulas": cupulas & ~ojos}
    # (zona, puntos de control que siguen la roca, grosor máximo, ramas, desconchones)
    trazos = [("buche", [(63, 100), (64.4, 92), (62.6, 84), (65.4, 76), (64, 69)], 2.2, 3, 4),          # la grande del centro
              ("buche", [(41, 70), (43.4, 77), (42.6, 84), (45.4, 90)], 1.3, 1, 1),
              ("buche", [(88.6, 69), (86.4, 76), (87.8, 82)], 1.1, 1, 0),
              ("cuerpo", [(28, 57), (24.4, 64), (23.2, 72), (25.4, 80), (24.4, 89)], 1.9, 2, 2),        # el costado izquierdo
              ("cuerpo", [(100.6, 59), (103.6, 66), (105, 75), (102.6, 84), (104, 92)], 1.7, 2, 2),     # y el derecho
              ("cuerpo", [(66, 40.4), (63.6, 45), (64.8, 49), (62.4, 52)], 1.4, 1, 1),                 # la coronilla
              ("cuerpo", [(30, 94), (27, 99), (28.6, 103)], 1.1, 1, 0),
              ("cuerpo", [(98.6, 94), (101.4, 99)], 1.0, 0, 0),
              ("anca_i", [(11.4, 79), (9.2, 85), (11, 92), (9.6, 99)], 1.7, 1, 1),                     # las ancas
              ("anca_d", [(116.4, 79), (119, 85), (117.2, 92), (118.6, 98)], 1.6, 1, 1),
              ("cupulas", [(33, 31), (35.6, 27), (40.4, 25.4)], 1.2, 1, 0),                           # las cúpulas
              ("cupulas", [(88.4, 25.2), (93.4, 26.6), (96, 30.6)], 1.1, 1, 0)]
    for x, y, r in ((22, 76, 2.6), (103, 86, 2.6)):                                    # los guijarros incrustados, enteros
        zonas["cuerpo"] &= ~C.elipse(x, y, r * 1.15 + 1.5, r + 1.5)
    br = np.zeros((C.h, C.w), bool); calor = np.zeros((C.h, C.w)); chips = np.zeros((C.h, C.w), bool)
    for zona, pts, w, ramas, desc in trazos:
        mm, cc, ch = grieta_viva(C, pts, w, rnd, ramas, desc)
        z = zonas[zona] & sil
        br |= mm & z; calor = np.maximum(calor, np.where(mm & z, cc, 0)); chips |= ch & z
    chips &= ~br
    d = ndimage.distance_transform_edt(~br)
    # chamuscado solo junto a la grieta: más cerca, más oscuro; en la panza, un pelo menos, para que siga clara
    alc = np.where(buche, 4.0, 5.0)
    f = np.clip(1 - d / alc, 0, 1) ** 1.3 * np.where(buche, 0.55, 0.7)
    _mezcla(C, sil & ~br, "#2a1a20", ndimage.gaussian_filter(f, 0.6))
    # los desconchones: la roca saltada, hundida (en sombra arriba a la izquierda y con el labio de luz abajo)
    C.rgb[chips] = (C.rgb[chips] * 0.62).astype(np.uint8)
    lab = chips & ~np.roll(np.roll(chips, -1, 0), -1, 1) & ~br
    _mezcla(C, lab, "#ffb070", np.full((C.h, C.w), 0.35))
    # el resplandor que sale de la grieta y se apaga sobre la piedra
    halo = sil & ~br & (d < 3.0)
    _mezcla(C, halo, "#e85a1e", np.clip(1 - d / 3.0, 0, 1) ** 1.7 * 0.5)
    # las paredes de la grieta: la de arriba a la izquierda, en sombra; el labio de abajo a la derecha, con el brillo
    pared = ndimage.binary_dilation(br, structure=np.ones((3, 3), bool)) & ~br & sil
    sombra = pared & (np.roll(np.roll(br, -1, 0), -1, 1) | np.roll(br, -1, 1) | np.roll(br, -1, 0))
    labio = pared & ~sombra & (np.roll(np.roll(br, 1, 0), 1, 1) | np.roll(br, 1, 0))
    C.rgb[sombra] = (C.rgb[sombra] * 0.45 + np.array(rgb("#2a1418")) * 0.55).astype(np.uint8)
    _mezcla(C, labio, "#ff9a48", np.full((C.h, C.w), 0.5))
    L = C.rgb.astype(float).mean(axis=2) / 255
    _mezcla(C, sil & (L > 0.62) & ~br & ~buche, "#ffc890", np.full((C.h, C.w), 0.12))
    reb = np.clip(1 - np.abs(C.xx - 64) / 40, 0, 1) * np.clip((C.yy - 84) / 14, 0, 1)        # rebote en las patas
    _mezcla(C, delante & sil & ~br, "#ff7a2a", np.clip(reb * 0.4 + 0.06, 0, 0.36))
    # la grieta: el borde rojo oscuro, el cuerpo naranja y el centro, donde es ancha, amarillo y casi blanco
    C.rgb[br] = rgb(BRASA[4])
    C.rgb[br & (calor > 0.55)] = rgb(BRASA[3])
    C.rgb[br & (calor > 1.05)] = rgb(BRASA[2])
    C.rgb[br & (calor > 1.55)] = rgb(BRASA[1])
    C.rgb[br & (calor > 2.1)] = rgb(BRASA[0])
    for x, y in ((38, 23), (46, 22), (88, 22), (82, 23), (64, 40)):                      # ceniza clara en los altos
        if not br[y, x]: C.px([(x, y)], "#d8ccc4")


def _sombras_charca(C):
    """Rey sapo: la roca de C30 se queda en la luz; el verde de charca entra solo en las sombras y en el rebote de
    abajo, que viene del charco de baba."""
    sil = (C.dueno >= 0) & _fuera_cara(C)
    L = C.rgb.astype(float).mean(axis=2) / 255
    _mezcla(C, sil, "#2c4e26", np.clip((0.46 - L) / 0.46, 0, 1) * 0.5)
    _mezcla(C, sil & (C.yy > 92), "#7ac040", np.clip((C.yy - 92) / 18, 0, 1) * 0.3)


def _charco_baba(C):
    """El charco de baba bajo el sapo: goterones redondos que se juntan (no una banda), con el canto claro, un
    brillo largo y gotas sueltas alrededor."""
    lob = [(10, 107.6, 6, 2.8), (22, 107.0, 7, 3.4), (36, 107.8, 6, 2.6), (50, 106.6, 7.4, 3.6), (64, 106.0, 9, 4.2),
           (78, 106.6, 7.4, 3.8), (92, 107.6, 6, 2.8), (106, 107.0, 7, 3.4), (118, 108.0, 5.4, 2.4)]
    charco, Ich = union_I(C, lob, spec=0.5, mezcla=0.7)
    I = np.clip(Ich * 0.65 + 0.12, 0, 1)
    C.pieza(charco, C.color(I, BABA, dither=0.3), perfil=BABA[7])
    for x, y, r in ((2.6, 109.4, 1.4), (125.0, 109.2, 1.3), (124.0, 104.6, 1.0)):     # gotas sueltas
        g = C.elipse(x, y, r * 1.2, r)
        C.pieza(g, C.color(np.clip(C.I_esfera(x - 0.4, y - 0.5, r * 1.3, r * 1.1, spec=0.6) * 0.8 + 0.2, 0, 1), BABA, dither=0), perfil=BABA[7])
    C.rgb[charco & ~np.roll(charco, 1, 0) & np.roll(charco, -1, 0)] = rgb(BABA[1])


def _baba_rey(C, roca, rnd):
    """Su Majestad: una capa gorda de baba de gelatina verde por la coronilla y las cúpulas, de la que cuelgan chorros
    que acaban en gota; le chorrea también de la boca. Y la corona, que es una chapa de refresco dorada, ladeada
    entre las dos cúpulas."""
    fuera_ojos = ~ndimage.binary_dilation(C.ojos, iterations=2)
    top = roca & (C.yy < 44.6 + 1.8 * np.sin(C.xx / 2.1 + 1.0)) & (np.abs(C.xx - 64) < 13) & fuera_ojos
    for (ex, ey) in SAPO_OJOS:                                                          # y por encima de las cúpulas
        top |= roca & C.elipse(ex, ey - 6, 15, 7) & (C.yy < ey - 7.4 + 1.6 * np.sin(C.xx / 1.7)) & fuera_ojos
    chorros = babas(C, [(58, 44, 6, 2.6), (66, 45, 9, 2.8), (72, 43.6, 5, 2.2),            # de la coronilla
                        (30.6, 29, 9, 2.4), (97.4, 29, 11, 2.6), (48, 26.4, 5, 2.0),       # de las cúpulas
                        (44, 63.6, 6, 2.2), (62, 65.6, 9, 2.6), (84, 63.4, 5, 2.0)], rnd)   # de la boca
    baba = (top | chorros) & ~(C.yy > 84) & fuera_ojos
    d = ndimage.distance_transform_edt(~baba); moj = (C.dueno >= 0) & ~baba & (d < 4.5) & _fuera_cara(C)
    _mezcla(C, moj, "#3e6a2c", np.clip(1 - d / 4.5, 0, 1) * 0.42)
    rw = np.random.RandomState(371)
    ys, xs = np.where(moj & (d > 1.5) & (d < 3) & (C.yy > 30))
    for k in rw.choice(len(xs), min(8, len(xs)), replace=False): C.px([(xs[k], ys[k])], "#e4f4c8")
    pinta_baba(C, baba)
    for x, y in ((38, 24), (60, 41), (90, 24), (64, 52), (97, 36), (61, 72)):
        if baba[y, x]: C.px([(x, y)], "#ffffff")
    for x, y, r in ((54, 41, 1.2), (36, 25, 1.0), (92, 25, 1.0)):
        C.rgb[C.elipse(x, y, r, r) & baba & ~C.elipse(x - 0.5, y - 0.5, r, r)] = rgb(BABA[0])
    for x, y in ((29.4, 46.0), (99.0, 48.0), (62.4, 80.4), (46.4, 74.4)):                  # gotas que caen
        g = C.elipse(x, y, 1.6, 2.0)
        C.pieza(g, C.color(np.clip(C.I_esfera(x - 0.4, y - 0.6, 1.7, 2.1, spec=0.6) * 0.8 + 0.25, 0, 1), BABA, dither=0), perfil=BABA[6])
        C.px([(x - 0.5, y - 0.7)], "#ffffff")
    # la corona: una chapa de refresco dorada, con el canto rizado en picos, ladeada sobre la coronilla
    cx, cy = 64.6, 33.4; rot = -0.16; k_ = 0.82
    pts = [(cx - 14.2 * k_, cy + 3.6)]
    for k in range(9):
        x = cx - 13 * k_ + k * 3.25 * k_
        pts += [(x - 1.0 * k_, cy - 2.0), (x, cy - 7.0 - (1.6 if k == 4 else 0)), (x + 1.0 * k_, cy - 2.0)]
    pts += [(cx + 14.2 * k_, cy + 3.6), (cx + 9 * k_, cy + 5.6), (cx, cy + 6.2), (cx - 9 * k_, cy + 5.6)]
    c_, s_ = math.cos(rot), math.sin(rot)
    rotar = lambda x, y: (cx + (x - cx) * c_ - (y - cy) * s_, cy + (x - cx) * s_ + (y - cy) * c_)
    cor = C.poly([rotar(x, y) for x, y in pts])
    t = np.clip((C.xx - cx) / (14 * k_), -1, 1)
    Ic = C._I(t * 0.9, np.zeros_like(t) - 0.2, np.sqrt(1 - t * t * 0.8), spec=0.7, brillo=14)
    C.pieza(cor, C.color(Ic, CHAPA, dither=0.2), perfil=CHAPA[8])
    for k in range(9):                                                               # los pliegues de la chapa
        x = cx - 13 * k_ + k * 3.25 * k_ + 1.3
        C.trazo([rotar(x, cy - 1.0), rotar(x, cy + 4.8)], CHAPA[6], solo=cor)
    C.trazo([rotar(cx - 11, cy + 2.4), rotar(cx + 11, cy + 2.4)], CHAPA[1], solo=cor)
    gx, gy = rotar(cx, cy + 1.6)
    C.pieza(C.elipse(gx, gy, 2.0, 1.8), C.color(C.I_esfera(gx - 0.6, gy - 0.6, 2.0, 1.8, spec=0.7), BOCA_GEMA, dither=0), perfil="#5a0a14")
    estrella(C, cx - 11, cy - 9, 2)



BOCA_GEMA = tonos(["#ffd0d0", "#ff6070", "#d0203a", "#8a0c20"], 5)


GUIONES4["C30"] = sapo
GUIONES4["V_SAPO_GEL"] = lambda: sapo("gel")
GUIONES4["V_SAPO_BRASAS"] = lambda: sapo("brasas")


# ---------------------------------------------------------------- 32 B_NUBE nube de tormenta (128x112)
NUBE_T = tonos(["#b4b0d0", "#8884aa", "#625e86", "#464268", "#302c4e", "#1e1b34", "#110f20"], 11)
RAYO = ["#ffffff", "#fffbe0", "#fff08a", "#ffd23e", "#f0a020"]


def relampago(C, pts, r=2.0):
    """Un relámpago en zigzag: quiebros secos, orla amarilla, núcleo blanco; lo bastante gordo para leerse."""
    m = np.zeros((C.h, C.w), bool); n = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]):
        m |= C.capsula(p, q, r); n |= C.capsula(p, q, r * 0.45)
    col = np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb(RAYO[2]), np.uint8)
    col[n] = rgb(RAYO[0])
    borde = m & ~ndimage.binary_erosion(m)
    col[borde] = rgb(RAYO[3])
    C.pieza(m, col, perfil=RAYO[4])
    return m


def nube_tormenta():
    """Nube negra con ojos de relámpago que lanza rayos desde arriba: un nubarrón de bocanadas que se solapan, con
    la luz de la luna en los bollos de arriba a la izquierda y la panza negra; ceño de nube, ojos de luz sin
    pupila y la boca abierta gritando «¡toma chispazo!». Los rayos salen de la panza hacia ti, en zigzag."""
    C = Comp(128, 112); rnd = random.Random(32); rs = np.random.RandomState(32)
    # los rayos, que salen de dentro de la nube (se pintan antes: asoman por la panza)
    relampago(C, [(38, 58), (31, 70), (38, 73), (26, 88), (32, 90), (17, 109)], 2.3)
    relampago(C, [(26, 88), (19, 92), (21, 97), (14, 101)], 1.4)
    relampago(C, [(84, 60), (78, 72), (85, 75), (72, 92), (77, 94), (66, 108)], 2.1)
    relampago(C, [(60, 64), (57, 72), (61, 74), (55, 82)], 1.5)
    # el nubarrón
    bollos = [(22, 44, 15, 12), (40, 30, 18, 15), (62, 22, 19, 16), (86, 28, 18, 15), (106, 42, 15, 12),
              (34, 54, 16, 9), (64, 52, 24, 12), (96, 54, 16, 9), (14, 54, 8, 6), (116, 54, 8, 6)]
    nb, I = union_I(C, bollos, spec=0.1, mezcla=0.6)
    I = I * (1 - 0.45 * np.clip((C.yy - 20) / 44, 0, 1))
    C.pieza(nb, C.color(np.clip(I * 0.95 - 0.05, 0, 1), NUBE_T, dither=0.4), perfil=NUBE_T[10])
    # el canto de cada bollo de arriba, con la luz de la luna, y los surcos entre bollos
    for (x, y, rx, ry) in bollos[:5]:
        e = C.elipse(x, y, rx, ry)
        filo = e & ~C.elipse(x + 1.6, y + 1.8, rx, ry) & nb & (C.yy < y)
        C.rgb[filo] = rgb(NUBE_T[1] if x < 70 else NUBE_T[3])
        surco = e & ~C.elipse(x, y, rx - 1.2, ry - 1.2) & (C.yy > y - ry * 0.3) & nb
        C.oscurece(surco & (C.xx > x), 0.82)
    # resplandores dentro de la nube: la tormenta se enciende por dentro
    for x, y, r in ((40, 54, 9), (84, 56, 8), (100, 30, 6)):
        dd = np.sqrt(((C.xx - x) / r) ** 2 + ((C.yy - y) / (r * 0.7)) ** 2); g = nb & (dd < 1)
        f = np.clip(1 - dd, 0, 1)[g] * 0.45
        C.rgb[g] = (C.rgb[g] * (1 - f[:, None]) + np.array(rgb("#c8b8ff")) * f[:, None]).astype(np.uint8)
    # el ceño: dos bollos oscuros fruncidos hacia el centro
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        ce = C.poly(curva([(X(30), 24), (X(20), 23), (X(9), 27), (X(2.6), 33), (X(9), 32.6), (X(20), 30.2), (X(30), 30)], 5))
        C.pieza(ce, C.color(np.clip(0.55 - (C.yy - 23) / 12, 0, 1), NUBE_T, dither=0.2), perfil=NUBE_T[10])
        C.rgb[ce & ~np.roll(ce, 1, 0)] = rgb(NUBE_T[2])
    # ojos de relámpago: almendras furiosas que bajan hacia el centro, de luz amarilla y sin pupila
    for x0, s in ((48, 1), (80, -1)):
        brillo = C.elipse(x0, 38, 12, 8) & nb
        dd = np.sqrt(((C.xx - x0) / 12) ** 2 + ((C.yy - 38) / 8) ** 2)
        f = np.clip(1 - dd, 0, 1)[brillo] * 0.5
        C.rgb[brillo] = (C.rgb[brillo] * (1 - f[:, None]) + np.array(rgb("#ffe680")) * f[:, None]).astype(np.uint8)
        ojo_dibujo(C, x0, 38.4, 8.4, 6.6, ["#ffffff", "#fffbe0", "#fff08a", "#ffd23e", "#f0a020", "#b06a10"], s,
                   ceno=0.36, inclina=0.5, almendra=0.6, iris_t=0.8, pupila_t=0.0, mira=(s * 0.6, 0.4),
                   blanco=("#ffffff", "#fffbe0", "#fff08a"), linea="#0e0c1c", solo=nb)
        C.px([(x0 - s * 2.4, 39.6), (x0 - s * 3.4, 39.6)], "#ffffff")
    # la boca: abierta de par en par, gritando; dentro, el fondo de la tormenta encendido
    boca = C.poly(curva([(52, 48.4), (58, 47.0), (64, 47.6), (71, 46.6), (77, 48.0), (75, 53.4), (70, 57.2), (64, 58.2), (57, 57.0), (53, 53.4)], 5))
    pinta(C, boca, C.color(np.clip((C.yy - 47) / 14, 0, 1) * 0.7, ["#fff08a", "#c89a40", "#6a3a5a", "#2a1430", "#120818"][::-1][::-1], dither=0.2))
    pinta(C, boca, C.color(np.clip(1 - (C.yy - 47) / 9, 0, 1), ["#ffe680", "#a8784a", "#4a2440", "#200c22", "#100614"], dither=0.3))
    C.rgb[_borde_hacia(boca, 0, -1) & boca] = rgb("#0e0c1c")
    lab = ndimage.binary_dilation(boca) & ~boca & nb & (C.yy > 52)
    C.rgb[lab] = rgb(NUBE_T[5])
    for x0 in (56.6, 61.6, 66.6, 71.2):                                              # dientes de nube, mellados
        di = C.poly([(x0, 47.6), (x0 + 3.6, 47.4), (x0 + 2.6, 50.4), (x0 + 0.8, 50.6)]) & boca
        pinta(C, di, plano_color(C, "#e4e0f4")); C.rgb[di & ~np.roll(di, -1, 1)] = rgb("#a8a4c4")
    # chispazos que saltan de la nube
    from villanos_tramo2 import chispa
    for (x, y, a, L) in [(8, 40, -2.6, 6), (120, 36, -0.5, 6)]:
        chispa(C, x, y, a, L, rnd)
    return C


GUIONES4["B_NUBE"] = nube_tormenta


# ---------------------------------------------------------------- 33 B_TORRE hechicero de humo en su torre (96x144)
from villanos_hd import VAHO
SILLAR = tonos(["#e2e0ec", "#bcbacc", "#9896ac", "#76758e", "#585872", "#3e3e58", "#282842", "#18182c"], 11)
HUMO_H = tonos(["#ffffff", "#ece8f6", "#d0c8e4", "#aea4cc", "#8a7eaa", "#665a88", "#463c66"], 10)


def _hiladas(y0, alto, n, rs):
    """Alturas de hilada desiguales: cada fila de piedras con su propio alto."""
    ys = [y0]
    for _ in range(n): ys.append(ys[-1] + alto * rs.uniform(0.72, 1.3))
    return np.array(ys)


def sillares(C, m, cx, R, y0, alto, ancho, rs, f=1.0):
    """Muro redondo de sillares: hiladas de alto desigual que se curvan con el cilindro (las piedras se estrechan
    hacia los lados) y ondulan un poco; cada piedra con su ancho y su tono, la arista de arriba con la luz a trozos,
    el canto de abajo en sombra, juntas de mortero hundidas, esquinas comidas y desconchones."""
    t = np.clip((C.xx - cx) / R, -0.999, 0.999)
    ang = np.arcsin(t)
    ys = _hiladas(y0 - alto * 2, alto, int(C.h / alto) + 6, rs)
    yy = C.yy + 0.55 * np.sin(C.xx / 5.3 + C.yy / 9.0)                               # las hiladas no son reglas
    fila = np.clip(np.searchsorted(ys, yy) - 1, 0, len(ys) - 2)
    fv = (yy - ys[fila]) / (ys[fila + 1] - ys[fila])
    off = (fila * 0.618) % 1.0                                                      # cada hilada, su propio arranque
    escala = 1.0 + 0.28 * np.sin(fila * 2.1 + 0.7)                                  # y su ancho de piedra
    u = ang * R / (ancho * escala) + off + np.sin(fila * 2.3 + ang * 3) * 0.12
    col_ = np.floor(u).astype(int)
    fu = u - col_
    semilla = (fila * 73 + col_ * 37) % 101
    var = (semilla / 101.0 - 0.5) * 0.34
    I = C._I(t, np.zeros_like(t) - 0.25, np.sqrt(1 - t * t), spec=0.05) + var
    I = I * (1 - 0.22 * np.clip(fv - 0.5, 0, 1)) + 0.08 * (fv < 0.25)               # cara de arriba de cada piedra, con luz
    ruido = ndimage.gaussian_filter(rs.rand(C.h, C.w), 0.8)
    junta = ((fu < 0.06 + ruido * 0.18) | (fu > 0.94 - ruido * 0.1) | (fv > 0.8 - ruido * 0.26)) & m
    esquina = (((fu < 0.28) | (fu > 0.74)) & ((fv < 0.32) | (fv > 0.64)) & (ruido > 0.54)) & m     # esquinas comidas
    desc = (ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.6) > 0.585) & m                           # desconchones
    I = np.where(desc, I * 0.8, I)
    col = C.color(np.clip(I * f, 0, 1), SILLAR, dither=0.35)
    return col, junta | esquina, fv, fu


def mella(C, m, rs, prob=0.5, hondo=1.6):
    """Rompe un contorno recto de obra: piedras que sobresalen un poco y esquinas que faltan, al azar."""
    borde = m & ~ndimage.binary_erosion(m)
    ys, xs = np.where(borde)
    out = m.copy()
    for k in rs.choice(len(xs), max(1, int(len(xs) * prob / 9)), replace=False):
        x, y = xs[k] + 0.5, ys[k] + 0.5; r = rs.uniform(1.0, hondo)
        if rs.rand() < 0.55: out &= ~C.elipse(x, y, r * 1.4, r)
        else: out |= C.elipse(x + rs.uniform(-0.5, 0.5), y, r * 1.5, r * 0.9) & ndimage.binary_dilation(m, iterations=2)
    return out


def arista_luz(C, m, rs, color, trozo=0.62):
    """La arista de arriba con la luz a trozos: tramos encendidos y tramos rotos, no una línea seguida."""
    filo = m & ~np.roll(m, 1, 0)
    trozos = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.4) > 0.5 - (trozo - 0.5)
    C.rgb[filo & trozos] = rgb(color)


def nieve_colgada(C, x0, x1, y, rs, sobre, gordo=2.0):
    """Nieve que se amontona encima de un canto (lomo abombado y desigual) y cuelga por delante en lenguas de largo
    distinto, con la luz arriba y la sombra azul debajo."""
    n = max(3, int((x1 - x0) / 2.4))
    xs = np.linspace(x0 - 0.8, x1 + 0.8, n)
    arriba = [(x, y - gordo * (1.0 + 0.5 * math.sin(math.pi * (x - x0) / max(1, x1 - x0))) - rs.uniform(0, 0.7)) for x in xs]
    abajo = []
    for k, x in enumerate(xs[::-1]):
        cuelga = rs.uniform(0.6, 1.4) if k % 2 else rs.uniform(1.6, 3.6) * gordo / 2
        abajo.append((x, y + cuelga))
    m = C.poly(curva(arriba + abajo, 5))
    In = np.clip(C.I_borde(m, R=2.4, spec=0.2) * 0.5 + 0.62 - np.clip((C.yy - (y - gordo)) / (gordo * 2.6 + 2), 0, 1) * 0.55, 0, 1)
    C.pieza(m, C.color(In, NIEVE, dither=0.25), perfil=NIEVE[6])
    return m


def humo_bollos(C, bollos, f=1.0, perfil=True):
    m, I = union_I(C, bollos, spec=0.15, mezcla=0.55)
    C.pieza(m, C.color(np.clip(I * 0.8 * f + 0.25, 0, 1), HUMO_H, dither=0.35), perfil=HUMO_H[8] if perfil else None)
    return m


def torre():
    """Un hechicero de humo asomado a lo alto de una torre lejana: la torre redonda de sillares se azula y se
    pierde en la niebla del pie (está lejos); arriba, en la almena, el ermitaño de humo, con su sombrero de
    pico que se deshace en bocanadas, se apoya de codos en el muro y te mira desde allí, aburrido y altivo.
    Obra vieja: hiladas desiguales, piedras que sobresalen o faltan en el contorno, almenas con las esquinas
    comidas, la luz a trozos en las aristas y la nieve que cuelga."""
    C = Comp(96, 144); rnd = random.Random(33); rs = np.random.RandomState(33)
    cx = 48
    # ---- el cuerpo de la torre, un cilindro que se ensancha un poco hacia el pie, con el contorno mellado
    cuerpo = C.poly(curva([(30, 64), (66, 64), (68, 100), (71, 136), (25, 136), (28, 100)], 6))
    cuerpo = mella(C, cuerpo, rs, prob=0.9, hondo=1.8) & (C.yy < 137) & (C.yy > 63)
    R = np.interp(C.yy, [64, 136], [18.5, 23.5])
    col, junta, fv, fu = sillares(C, cuerpo, cx, R, 64, 6.4, 8.6, rs)
    C.pieza(cuerpo, col, perfil=SILLAR[9])
    C.rgb[junta & cuerpo] = (C.rgb[junta & cuerpo] * 0.55).astype(np.uint8)
    arista = cuerpo & ~junta & np.roll(junta, 1, 0) & (ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.2) > 0.47) & (C.xx < cx + 10)
    C.rgb[arista] = rgb(SILLAR[1])
    # un sillar que sobresale del muro, con su cara de arriba con luz y su sombra en el muro, y uno que falta
    sal = C.poly(curva([(60.4, 96.6), (68.6, 96.0), (69.4, 101.0), (61.0, 101.6)], 3))
    C.pieza(sal, C.color(np.clip(C.I_borde(sal, R=2, spec=0.1) * 0.8 + 0.05, 0, 1), SILLAR, dither=0.3), perfil=SILLAR[9])
    C.rgb[sal & ~np.roll(sal, 1, 0)] = rgb(SILLAR[1])
    C.oscurece(ndimage.shift(sal.astype(float), (2, 1.4), order=0).astype(bool) & cuerpo & ~sal, 0.7)
    # musgo y hiedra en las juntas de abajo
    for x0, y0 in ((34, 118), (60, 106), (40, 92)):
        for k in range(8):
            mechon(C, x0 + rnd.uniform(-3, 3), y0 + rnd.uniform(-1, 1), math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(1.5, 3.4), 1.1, MUSGO, MUSGO[6])
    hueco = C.poly(curva([(56, 80), (62, 79.4), (63, 84.6), (57, 85.4)], 3)) & cuerpo
    pinta(C, hueco, plano_color(C, "#24223a")); C.rgb[_borde_hacia(hueco, 0, 1) & hueco] = rgb(SILLAR[4])
    C.rgb[hueco & ~np.roll(hueco, 1, 1)] = rgb(SILLAR[7])
    # la saetera: un derrame en el muro (el hueco se abre hacia fuera), con el lado izquierdo a la luz y el derecho
    # en sombra, y al fondo la rendija con la luz violeta, que tiñe el derrame
    der = C.poly(curva([(43.4, 82.2), (48.0, 80.4), (52.6, 82.2), (53.2, 97.6), (42.8, 97.6)], 4))
    pinta(C, der, C.color(np.clip(C.I_borde(der, R=3) * 0.0 + 0.62 - (C.xx - 43) / 14, 0, 1), SILLAR, dither=0.25))
    C.rgb[der & (C.xx > 49.6)] = (C.rgb[der & (C.xx > 49.6)] * 0.62).astype(np.uint8)
    C.rgb[der & ~np.roll(der, 1, 1)] = rgb(SILLAR[1]); C.rgb[der & ~np.roll(der, -1, 1)] = rgb(SILLAR[8])
    C.rgb[der & ~np.roll(der, -1, 0)] = rgb(SILLAR[2])                                 # el alféizar, con luz
    sae = C.poly(curva([(46.8, 84.6), (48.4, 83.6), (49.8, 84.6), (49.8, 95.2), (46.8, 95.2)], 3))
    resp = der & ~sae & (ndimage.distance_transform_edt(~sae) < 2.6)
    C.tinte(resp, "#a060e0", 0.35)
    I = np.clip(1 - np.abs(C.xx - 48.0) / 2.4, 0, 1) * 0.7 + 0.3
    pinta(C, sae, C.color(I, ["#fbe8ff", "#e0b0ff", "#b070f0", "#7a3cc0", "#4a2080"], dither=0.2))
    C.rgb[sae & (C.xx > 49)] = rgb("#5a2a90")                                           # la jamba de la derecha, en sombra
    # la puerta en arco con su dovela
    puerta = C.poly(curva([(41, 136), (41, 124), (44, 118.6), (48, 117.4), (52, 118.6), (55, 124), (55, 136)], 5))
    C.pieza(puerta, C.color(np.clip(0.4 - (C.yy - 118) / 40, 0, 1), MADERA, dither=0.3), perfil=MADERA[6])
    for x in (45, 48.6, 52): C.trazo([(x, 120), (x, 135)], MADERA[5], solo=puerta)
    C.rgb[C.elipse(51.6, 128, 0.9, 0.9) & puerta] = rgb("#e8c060")
    dov = C.poly(curva([(39, 136), (39, 123), (43, 116.4), (48, 115), (53, 116.4), (57, 123), (57, 136), (55, 136), (55, 124), (52, 118.6), (48, 117.4), (44, 118.6), (41, 124), (41, 136)], 3))
    dov = mella(C, dov, rs, prob=0.5, hondo=1.0)
    C.pieza(dov, C.color(np.clip(C.I_cil_v(48, 9) * 0.9 + 0.1, 0, 1), SILLAR, dither=0.2), perfil=SILLAR[9])
    for a_ in (-1.2, -0.5, 0.2, 0.9):                                                  # las juntas de las dovelas
        C.trazo([(48 + math.sin(a_) * 7.6, 124 - math.cos(a_) * 7.6), (48 + math.sin(a_) * 9.8, 124 - math.cos(a_) * 9.8)], SILLAR[8], solo=dov)
    # ---- la corona: el anillo de ménsulas y, encima, el parapeto con las almenas
    anillo = C.poly(curva([(24, 54), (72, 54), (71, 62), (66, 66), (30, 66), (25, 62)], 5))
    anillo = mella(C, anillo, rs, prob=0.8, hondo=1.5)
    Ra = 25.0
    col, junta, fv, fu = sillares(C, anillo, cx, Ra * np.ones_like(C.xx), 54, 6, 7, rs, f=1.05)
    C.pieza(anillo, col, perfil=SILLAR[9])
    C.rgb[junta & anillo] = (C.rgb[junta & anillo] * 0.7).astype(np.uint8)
    for k in range(-3, 4):                                                          # ménsulas: arquitos en sombra
        x = cx + 21 * math.sin(k * 0.36)
        arq = C.elipse(x, 66, 2.4, 3.0) & anillo & (C.yy > 61.4)
        C.rgb[arq] = rgb(SILLAR[8])
    arista_luz(C, anillo, rs, SILLAR[1])
    # almenas de atrás (se ven por el hueco), más oscuras
    for x0 in (30, 58):
        a = C.poly([(x0, 42.4), (x0 + 2.4, 41.6), (x0 + 5.6, 42.0), (x0 + 8, 41.4), (x0 + 8.4, 50), (x0 - 0.4, 50.4)])
        a &= ~C.elipse(x0 + 0.4, 42, 1.6, 1.4)
        C.pieza(a, C.color(np.clip(C.I_cil_v(x0 + 4, 6) * 0.6, 0, 1), SILLAR, dither=0.3), perfil=SILLAR[9])
    # ---- el hechicero de humo: el sombrero de pico que se dobla y se deshace en bocanadas
    humo_bollos(C, [(62, 6, 3.2, 2.8), (68, 3.2, 2.4, 2.0)], perfil=True)
    for x, y, r in ((73, 2, 1.5), (76.4, 4.6, 1.0)):
        humo_bollos(C, [(x, y, r, r * 0.9)])
    somb, _, D = _espina(C, [(48, 34), (49, 24), (53, 16), (58, 10), (61, 7)], lambda t: 13 * (1 - t) ** 1.1 + 1.4)
    Is = C.I_borde(somb, R=6) * 0.7 + 0.25 - np.clip((C.yy - 10) / 60, 0, 0.2)
    C.pieza(somb, C.color(np.clip(Is, 0, 1), HUMO_H, dither=0.35), perfil=HUMO_H[8])
    for y_ in (20, 27):                                                            # el sombrero es de humo: bollos en el canto
        for x_ in (cx - 7 + (y_ - 20) * -0.4, cx + 8 + (y_ - 20) * 0.5):
            humo_bollos(C, [(x_, y_, 2.6, 2.2)])
    ala = humo_bollos(C, [(36, 33, 6, 3.4), (46, 32, 8, 3.8), (57, 32.4, 7.4, 3.6), (64, 33.6, 4.6, 2.8)])
    # la cara: una bola de humo, más oscura que el sombrero, para que los ojos destaquen
    cara, Icara = union_I(C, [(48, 41, 10.4, 8.6), (42, 44, 6, 5), (54, 44, 6, 5)], spec=0.15)
    C.pieza(cara, C.color(np.clip(Icara * 0.62 + 0.1, 0, 1), HUMO_H, dither=0.3), perfil=HUMO_H[8])
    C.oscurece(ndimage.shift(ala.astype(float), (2, 0.8), order=0).astype(bool) & cara & ~ala, 0.66)
    # ojos de ermitaño: almendras violetas, entornadas y altivas, que miran abajo (te ve chiquitito); iris de violeta
    # intenso con el aro casi negro y brillos grandes, para que se lean a tamaño real
    for x0, s in ((43.4, 1), (53.4, -1)):
        mo = ojo_dibujo(C, x0, 39.4, 4.6, 4.0, ["#ffe8ff", "#f0a8ff", "#c860ff", "#9a2ef0", "#5a10a8", "#260644"], s,
                        ceno=0.42, inclina=-0.12, almendra=0.4, iris_t=1.0, pupila_t=0.6, mira=(-0.6, 1.0), pupila="#14041e",
                        blanco=("#ffffff", "#f6f2ff", "#d0c8e4"), linea="#1a1030", solo=cara, brillos=False)
        C.px([(x0 - 1.4, 39.2), (x0 - 0.6, 39.2)], "#ffffff"); C.px([(x0 + 1.2, 41.6)], "#ffffff")
    for x0, s in ((43.4, 1), (53.4, -1)):                                           # cejas de humo, pobladas
        humo_bollos(C, [(x0 - s * 2.6, 35.4, 2.4, 1.6), (x0 + s * 0.6, 35.0, 2.6, 1.7), (x0 + s * 3.4, 35.8, 2.0, 1.4)], f=1.05)
    # ---- el parapeto de delante y las almenas de los lados: tapan el cuerpo del hechicero. Obra vieja: el canto de
    # arriba mellado, las esquinas comidas y algún sillar que falta
    para = C.poly([(22, 50.4), (28, 50.0), (34, 50.8), (40, 50.2), (48, 51.0), (55, 50.4), (62, 50.9), (68, 50.2), (74, 50.6), (74, 56), (22, 56)])
    alm = []
    for x0, pts in ((20, [(20.4, 38.6), (22.6, 37.6), (25.4, 38.2), (27.6, 37.4), (30.4, 38.0), (32.4, 38.8), (32.6, 52), (19.8, 52)]),
                    (64, [(63.8, 38.8), (66.4, 37.8), (68.6, 38.4), (71.4, 37.2), (73.6, 38.0), (76.2, 38.6), (76.4, 52), (63.6, 52)])):
        a = C.poly(pts)
        a &= ~C.elipse(pts[0][0] + 0.6, pts[0][1] + 0.4, 2.2, 1.8)                     # esquina comida
        a &= ~C.elipse(pts[5][0] - 0.2, pts[5][1] + 5.0, 1.2, 2.2)                     # un sillar que falta en el canto
        alm.append(a); para |= a
    para = mella(C, para, rs, prob=0.5, hondo=1.2)
    col, junta, fv, fu = sillares(C, para, cx, 26.5 * np.ones_like(C.xx), 38, 6, 7, rs, f=1.1)
    C.pieza(para, col, perfil=SILLAR[9])
    C.rgb[junta & para] = (C.rgb[junta & para] * 0.6).astype(np.uint8)
    arista_luz(C, para, rs, SILLAR[0])
    for a in alm:                                                                   # la cara de la derecha de cada almena, en sombra
        lado = a & (C.xx > np.where(a.any(0))[0].max() - 2.2)
        C.oscurece(lado, 0.78)
    C.oscurece(ndimage.shift(para.astype(float), (1.6, 1.2), order=0).astype(bool) & anillo & ~para, 0.75)
    # nieve en lo alto de las almenas y del parapeto: montones desiguales que cuelgan por delante
    for (x0, x1, y, g) in ((21, 32.4, 38.4, 2.2), (64.4, 76, 38.4, 2.2), (22, 31, 50.8, 1.6), (40, 56, 51.2, 1.8), (66, 74, 50.8, 1.5)):
        nieve_colgada(C, x0, x1, y, rs, para, gordo=g)
    # los brazos de humo, de codos en el muro, y las manos que cuelgan por delante
    for d in (-1, 1):
        X = lambda v, d=d: cx + d * v
        humo_bollos(C, [(X(12), 50, 5, 3.6), (X(7.4), 52, 4.6, 3.4)])
        for k, (dx, dy) in enumerate(((-1.6, 0), (0.8, 0.6), (3.0, 0.2))):
            hx = X(8 + dx * 1.0); humo_bollos(C, [(hx, 55.4 + dy, 1.9, 2.4)], f=1.05)
    # la barba de humo, que cuelga por fuera del muro y se deshace en bolitas
    humo_bollos(C, [(48, 49, 6.4, 3.6), (45, 53, 4.4, 3.6), (51, 54, 4.6, 3.8), (48, 58, 3.6, 3.0), (49, 61.6, 2.4, 2.0)])
    for x, y, r in ((47.4, 65.2, 1.5), (49.6, 68, 1.0)):
        humo_bollos(C, [(x, y, r, r)])
    # el bigote y la boca: media sonrisa de suficiencia entre el humo
    humo_bollos(C, [(44.6, 46.4, 3.6, 1.8), (51.6, 46.2, 3.6, 1.8)], f=1.1)
    boca = C.poly(curva([(46.0, 48.4), (49, 48.6), (52, 47.6), (51.4, 49.6), (48.6, 50.2), (46.4, 49.6)], 3))
    pinta(C, boca, plano_color(C, "#2a1a48")); C.px([(52.4, 47.4)], "#2a1a48")
    # ---- lejos: el pie de la torre se azula y se pierde en la niebla
    lejos = C.dueno >= 0
    for y_ in (76, 92, 106, 120):
        C.tinte(lejos & (C.yy > y_) & ~C.elipse(48, 90, 4, 9) & ~C.elipse(48, 127, 8, 10), "#8a96c0", 0.1)
    bruma(C, [(8, 138, 8, 5), (20, 134, 10, 6.4), (34, 137, 10, 6), (50, 133, 11, 6.6), (64, 137, 10, 6), (78, 134, 10, 6.2),
              (90, 138, 7, 5), (30, 141, 14, 3.4), (66, 141, 14, 3.4)])
    for x, y, r in ((4, 131, 1.8), (93, 130.4, 1.6)):
        bruma(C, [(x, y, r, r * 0.85)])
    return C


GUIONES4["B_TORRE"] = torre


# ---------------------------------------------------------------- 31 B_TORTUGA tortuga de brasas (128x92)
# La misma tortuga de hd2.py (concha de placas de basalto con las juntas al rojo, a ras de suelo, mirando a la
# izquierda), subida al nivel de los demás: cabeza grande con cara de dibujo, cúpula de verdad, patas con escamas y uñas.
BAS_T = tonos(["#a89a9c", "#7c6e74", "#5a4e56", "#40363e", "#2c242c", "#1c161c", "#100c12"], 11)
PIEL_T = tonos(["#b4a492", "#8e7e6c", "#6c5e50", "#4e423a", "#342c28", "#201a18"], 10)
PICO_T = tonos(["#f0dcb4", "#d0b48a", "#a88a62", "#7c6244", "#4e3c2a"], 8)
UNA_T = tonos(["#fff4dc", "#e4cca4", "#b89a72", "#806446"], 6)
HUMO_T = tonos(["#e4dce0", "#bcb2b8", "#928890", "#6c626c", "#4c444e", "#342e38"], 9)
OJO_BRASA = ["#fff4b0", "#ffd860", "#ffa030", "#f06a1e", "#b8261a", "#5a0c0c"]


def escamas_t(C, m, ramp, paso, rs, f=1.0, base=None, spec=0.15):
    """Escamas de piel de tortuga en filas al tresbolillo: cada una abombada, con su luz arriba a la izquierda y la
    junta en sombra; sobre el volumen de la pieza (base)."""
    ys, xs = np.where(m)
    if not len(xs): return np.zeros((C.h, C.w, 3), np.uint8)
    S = []
    for j, y in enumerate(np.arange(ys.min() - paso, ys.max() + paso, paso * 0.82)):
        for x in np.arange(xs.min() - paso + (j % 2) * paso / 2, xs.max() + paso, paso):
            S.append((x + rs.uniform(-0.5, 0.5), y + rs.uniform(-0.4, 0.4)))
    S = np.array(S); d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + ((C.yy[..., None] - S[:, 1]) * 1.2) ** 2)
    k = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    gx = (C.xx - S[k, 0]) / paso; gy = (C.yy - S[k, 1]) / paso
    Ie = C._I(gx * 1.2, gy * 1.2, np.ones_like(gx), spec=spec)
    I = Ie * 0.55 + (base if base is not None else C.I_borde(m)) * 0.55
    I = np.where((ds[..., 1] - ds[..., 0]) < 0.9, I * 0.62, I)                       # la junta entre escamas
    return C.color(np.clip(I * f, 0, 1), ramp, dither=0.25)


def escamas_redondas(C, m, ramp, paso, rs, I_base, eje, f=1.0):
    """Escamas redondeadas sobre un cilindro: lentejas abombadas en filas que no casan (no en cuadrícula de ladrillo),
    más estrechas hacia los costados, donde el cilindro se aleja; cada una con su luz arriba a la izquierda y su
    canto en sombra abajo a la derecha, y entre ellas la piel más honda. eje: (centro x, medio ancho) por fila."""
    cxr, hwr = eje
    I = I_base * 0.6 + 0.1                                                            # la piel honda entre escamas
    ys = np.where(m.any(axis=1))[0]
    if not len(ys): return C.color(np.clip(I * f, 0, 1), ramp, dither=0.1)
    y = ys[0] - paso * 0.3; fila = 0
    while y < ys[-1] + paso * 0.5:
        yi = int(np.clip(round(y), 0, C.h - 1)); c0 = cxr[yi, 0]; hw = hwr[yi, 0]
        n = max(3, int(hw * 2 / paso + 0.5)); desf = (fila % 2) * 0.5 + rs.uniform(-0.2, 0.2)
        for k in range(-1, n + 1):
            sv = -1 + (k + desf) * 2 / n                                              # -1..1 alrededor del cilindro
            if abs(sv) > 1.05: continue
            a = sv * math.pi / 2 * 0.92
            x = c0 + hw * math.sin(a) + rs.uniform(-0.3, 0.3); cs = max(math.cos(a), 0.35)
            rx = paso * 0.56 * cs * rs.uniform(0.9, 1.12); ry = paso * 0.46 * rs.uniform(0.9, 1.1)
            yy = y + rs.uniform(-0.4, 0.4)
            e = C.elipse(x, yy, rx, ry) & m
            dome = C.I_esfera(x - rx * 0.35, yy - ry * 0.45, rx * 1.3, ry * 1.3, spec=0.1)
            Ie = I_base * 0.82 + 0.24 + (dome - 0.5) * 0.34
            I = np.where(e, Ie, I)
            lab = e & ~C.elipse(x - 0.8, yy - 0.8, rx, ry)                            # el canto de abajo, en sombra
            I = np.where(lab, Ie - 0.16, I)
            bri = e & ~C.elipse(x + 0.9, yy + 0.9, rx, ry)                            # y el de arriba, con luz
            I = np.where(bri & ~lab, Ie + 0.12, I)
        y += paso * 0.74; fila += 1
    return C.color(np.clip(I * f, 0, 1), ramp, dither=0.1)


def pata_tortuga(C, x, top, bot, f, rs, ancho=7.4, comba=0.8):
    """Una pata de tortuga gigante: una columna gruesa como la de un elefante, algo combada y más ancha abajo, de piel
    con escamas redondeadas, con volumen de cilindro (que sigue su forma fila a fila) y cuatro uñas romas y claras
    en el canto del pie. Nace tapada por la concha (se pinta antes que ella)."""
    a = ancho; ys = top + 10                                                          # (ys: donde asoma bajo la concha)
    yc = (ys + bot - 5) / 2                                                           # la comba, a media pata
    m = C.poly(curva([(x - a * 0.84, top), (x + a * 0.84, top), (x + a * 0.8, ys), (x + a * 0.72 + comba, yc),
                      (x + a * 0.8 + comba * 0.4, bot - 5.0), (x + a * 1.2, bot - 1.8), (x + a * 1.12, bot - 0.1), (x, bot + 0.3),
                      (x - a * 1.3, bot - 0.1), (x - a * 1.44, bot - 2.0), (x - a * 0.92 + comba * 0.4, bot - 5.4),
                      (x - a * 0.8 + comba, yc), (x - a * 0.84, ys)], 7))
    # el cilindro, fila a fila: el centro y el medio ancho de cada fila de la pata
    cxr = np.full((C.h, C.w), float(x)); hwr = np.full((C.h, C.w), float(a))
    for yy in range(C.h):
        fila = np.where(m[yy])[0]
        if len(fila): cxr[yy] = (fila[0] + fila[-1] + 1) / 2; hwr[yy] = (fila[-1] + 1 - fila[0]) / 2
    nx = np.clip((C.xx - cxr + hwr * 0.18) / np.maximum(hwr, 1), -1, 1)
    I_base = C._I(nx, np.zeros_like(nx) - 0.15, np.sqrt(np.clip(1 - nx * nx, 0, 1)), spec=0.12) * 0.9 + 0.1
    pie = np.clip((C.yy - (bot - 6)) / 6, 0, 1)                                      # el pie se abomba hacia el suelo
    I_base = np.clip(I_base + pie * 0.06 * (1 - np.abs(nx)) - np.clip((bot - 6 - C.yy) / 30, 0, 0.08), 0, 1)
    C.pieza(m, escamas_redondas(C, m, PIEL_T, 5.6, rs, I_base, (cxr, hwr), f), perfil=PIEL_T[8])
    # el tobillo: un pliegue de piel gruesa y blando que rodea la pata justo encima del pie
    yt = bot - 6.2
    pl = [(x - a * 1.12, yt + 0.6), (x - a * 0.4, yt - 0.4), (x + a * 0.4, yt - 0.3), (x + a * 1.02, yt + 0.6)]
    C.trazo(curva(pl, 4, cerrada=False), PIEL_T[7], solo=m)
    C.trazo([(px_ - 0.4, py_ + 1) for px_, py_ in curva(pl, 4, cerrada=False)][1:-2], PIEL_T[2] if f > 0.8 else PIEL_T[4], solo=m)
    # las uñas: cuatro medias lunas romas en el canto del pie, de elefante
    unas = np.zeros((C.h, C.w), bool)
    for dx in (-1.02, -0.38, 0.26, 0.86):
        ux, uy = x + dx * a - 0.3, bot - 1.1
        u = C.elipse(ux, uy, 1.9, 1.7) & (C.yy < bot + 0.6)
        C.pieza(u, C.color(np.clip(C.I_esfera(ux - 0.7, uy - 0.8, 2.0, 1.8, spec=0.5) * f * 0.95 + 0.05, 0, 1), UNA_T, dither=0), perfil=UNA_T[5])
        unas |= u
    return m | unas


def tortuga():
    """La Tortuga de brasas (31): la misma de antes, a ras de suelo y mirando a la izquierda, con la concha de roca
    negra de placas y las juntas al rojo ("la estufa encendida por dentro"). Ahora la concha es una cúpula de verdad,
    con las placas que se curvan con ella, sus anillos de crecimiento y el canto mellado; la brasa ilumina lo que
    tiene cerca (rebote naranja en la cabeza, el cuello y las patas, y el resplandor que se escapa por debajo del
    borde); el humo sale en bocanadas redondas. La cabeza, grande, con cara de dibujo: un ojo grande de brasa con el
    párpado pesado de tortuga vieja bajo una ceja de escama, de cabezota, y un pico grande y simple con la boca torcida."""
    C = Comp(128, 92); rnd = random.Random(31); rs = np.random.RandomState(31)
    # ---- el humo, que sube de las juntas de arriba: se pinta antes que la concha, para que salga de dentro
    for bollos in ([(69, 14.4, 4.0, 3.4), (65.6, 9.6, 4.6, 3.8)], [(71.6, 5.4, 3.4, 3.0)], [(66.6, 1.4, 2.2, 1.6)],
                   [(93.6, 18.4, 3.2, 2.8), (96.4, 13.8, 3.6, 3.0)], [(93.8, 8.6, 2.4, 2.0)]):
        m_h, I_h = union_I(C, bollos, spec=0.12, mezcla=0.55)                           # bocanadas que se deshacen
        C.pieza(m_h, C.color(np.clip(I_h * 0.85 + 0.12 - (20 - bollos[0][1]) * 0.008, 0, 1), HUMO_T, dither=0.3), perfil=HUMO_T[7])
    # ---- las patas del otro lado, más oscuras y algo más arriba (quedan detrás)
    patas = np.zeros((C.h, C.w), bool)
    for x in (60, 114):
        patas |= pata_tortuga(C, x, 60, 85.6, 0.62, rs, 6.8, comba=-1.6)
    # ---- la cola, corta y puntiaguda, asomando por detrás
    cola = C.poly(curva([(116, 66), (124, 69), (127, 73.4), (121, 72.6), (114, 71)], 5))
    C.pieza(cola, escamas_t(C, cola, PIEL_T, 2.6, rs, 0.75), perfil=PIEL_T[8])
    # ---- las patas de este lado
    for x in (44, 98):
        patas |= pata_tortuga(C, x, 60, 89.4, 0.98 if x < 70 else 0.86, rs, 8.2, comba=-2.0)
    # ---- el cuello: sale de la concha (la concha lo tapa), grueso, con pliegues de piel vieja
    cu_a, cu_b = (44, 63), (24, 56)
    cuello = C.capsula(cu_a, cu_b, 9.6, 8.0)
    Icu = C.I_cil(cu_a, cu_b, 9.6, spec=0.1)
    C.pieza(cuello, escamas_t(C, cuello, PIEL_T, 3.2, rs, 1.0, np.clip(Icu * 0.9 + 0.16, 0, 1)), perfil=PIEL_T[8])
    for k in range(4):                                                                  # pliegues en arco
        x0 = 28.6 + k * 4.2
        pts = curva([(x0 + 2.4, 49.6 + k * 0.8), (x0, 57.6 + k * 0.8), (x0 + 2.0, 65.2 + k * 0.4)], 4, cerrada=False)
        C.trazo(pts, PIEL_T[7], solo=cuello); C.trazo([(x + 1, y) for x, y in pts], PIEL_T[2], solo=cuello)
    # ---- la concha: una cúpula alta de placas de basalto que se curvan con ella
    cx, cy, rx, ry = 77, 66, 47, 52
    rp = np.random.RandomState(311)
    ruido = ndimage.gaussian_filter(rp.rand(C.h, C.w), 1.2); ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-9)
    e0 = C.elipse(cx, cy, rx, ry) & (C.yy < 70.5 + 1.4 * np.sin(C.xx / 3.1))
    sd = ndimage.distance_transform_edt(e0) - ndimage.distance_transform_edt(~e0)
    concha = (sd + ruido * 0.9) > 0.3                                                   # canto mellado
    for x, y, r in ((101, 22, 2.0), (118, 46, 2.4), (52, 22, 1.6)):                         # desconchones del canto
        concha &= ~C.elipse(x, y, r * 1.2, r, rot=rp.uniform(0, 3))
    nx = np.clip((C.xx - cx) / rx, -1, 1); ny = np.clip((C.yy - cy) / ry, -1, 1)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.02, 1))
    lon = np.arctan2(nx, nz); lat = np.arcsin(np.clip(-ny, -1, 1))
    # semillas de las placas en la superficie de la cúpula: una fila de vertebrales arriba, una de costales y el
    # borde de marginales pequeñas
    sem = [(-0.62, 1.02), (-0.04, 1.2), (0.52, 1.0)]                                    # (las placas grandes e irregulares
    sem += [(-1.12, 0.56), (-0.48, 0.6), (0.12, 0.66), (0.7, 0.5), (1.22, 0.4)]          #  de antes, ahora sobre la cúpula)
    sem += [(-1.36, 0.1), (-0.86, 0.14), (-0.3, 0.09), (0.24, 0.13), (0.74, 0.08), (1.2, 0.04)]
    S = np.array(sem)
    du = (lon[..., None] - S[:, 0]) * np.cos(lat[..., None]) * 1.0; dv = (lat[..., None] - S[:, 1]) * 1.25
    dd = np.sqrt(du * du + dv * dv) * 46 + ruido[..., None] * 0.5
    cel = np.argmin(dd, axis=2); ds = np.sort(dd, axis=2); gap = ds[..., 1] - ds[..., 0]
    junta = concha & (gap < 1.75 + 0.5 * ruido.clip(-1, 1))
    abomb = np.clip(gap / 10, 0, 1)
    # luz: la cúpula entera y cada placa algo abombada hacia su centro
    Sx = np.zeros(len(sem)); Sy = np.zeros(len(sem))
    for k in range(len(sem)):
        q = cel == k
        if q.any(): Sx[k] = C.xx[q].mean(); Sy[k] = C.yy[q].mean()
    tx = (C.xx - Sx[cel]) / 22; ty = (C.yy - Sy[cel]) / 22
    I = C._I(nx + tx * 0.9, ny + ty * 0.9 - 0.08, nz, spec=0.3, brillo=10)
    I = np.clip(I * (0.78 + 0.26 * abomb) + rp.uniform(-0.04, 0.04, len(sem))[cel], 0, 1)
    I = np.where(lat < 0.3, I * 0.86, I)                                                # el borde, más en sombra
    I = np.clip(I + (ruido * 0.035), 0, 1) * 0.88 + 0.1
    dcf = ndimage.distance_transform_edt(concha)                                        # luz rebotada en el costado de sombra
    I = np.where((dcf > 1) & (dcf < 4) & (C.xx > 96), I + 0.1 * np.clip((C.xx - 96) / 20, 0, 1), I)
    C.pieza(concha, C.color(I, BAS_T, dither=0.22), perfil=BAS_T[9])
    placas = concha & ~junta
    # los anillos de crecimiento de cada placa: una línea partida que sigue su forma
    anillo = placas & (np.abs(gap - 4.6) < 0.5) & (lat > 0.3) & (ndimage.gaussian_filter(rp.rand(C.h, C.w), 1.2) > 0.46)
    C.rgb[anillo] = rgb(BAS_T[6])
    C.rgb[np.roll(np.roll(anillo, 1, 0), 1, 1) & placas & ~anillo & (C.xx + C.yy < 150)] = rgb(BAS_T[2])
    # el canto de cada placa, en relieve: arriba a la izquierda con luz a trozos, abajo a la derecha en sombra
    lu = placas & (np.roll(np.roll(junta, 1, 0), 1, 1) | np.roll(junta, 1, 0)) & (rp.rand(C.h, C.w) < 0.8)
    so = placas & (np.roll(np.roll(junta, -1, 0), -1, 1) | np.roll(junta, -1, 0))
    C.rgb[so] = (C.rgb[so] * 0.7).astype(np.uint8)
    C.rgb[lu] = rgb(BAS_T[1])
    # roca volcánica: poros con su borde de luz y motas claras, y alguna grieta fina sin fuego
    hoy = ndimage.binary_erosion(placas, iterations=1) & (rp.rand(C.h, C.w) < 0.03)
    C.rgb[np.roll(np.roll(hoy, 1, 0), 1, 1) & placas & ~hoy] = rgb(BAS_T[3])
    C.rgb[hoy] = rgb(BAS_T[9])
    C.rgb[placas & (rp.rand(C.h, C.w) < 0.006)] = rgb("#c8bcc8")
    # las juntas, al rojo: núcleo amarillo, cuerpo naranja, borde rojo, y el resplandor que tiñe la placa
    br = junta & ndimage.binary_erosion(concha, iterations=1)
    d = ndimage.distance_transform_edt(~br)
    halo = placas & (d < 4.0)
    _mezcla(C, halo, "#d8481a", np.clip(1 - d / 4.0, 0, 1) ** 1.4 * 0.5)
    C.rgb[br] = rgb(BRASA[4])
    nuc = br & ndimage.binary_erosion(br | ~concha, iterations=1)
    C.rgb[nuc] = rgb(BRASA[2])
    C.rgb[nuc & (gap < 0.9)] = rgb(BRASA[1])
    # el borde de abajo: la estufa se ve por la rendija entre la concha y la piel, y alumbra lo de debajo
    rend = concha & ~np.roll(concha, -1, 0) & (C.xx > 34)
    rend = ndimage.binary_dilation(rend, structure=np.array([[0], [1], [0]])) & concha & (C.yy > 60)
    C.rgb[rend] = rgb(BRASA[3]); C.rgb[rend & np.roll(rend, 1, 0)] = rgb(BRASA[2])
    # ---- rebote de la brasa: naranja en las patas y el cuello, más fuerte junto a la concha
    dcon = ndimage.distance_transform_edt(~concha)
    cerca = (patas | cuello | cola) & ~concha & (dcon < 7) & (C.dueno >= 0)
    _mezcla(C, cerca, "#ff7a2a", np.clip(1 - dcon / 7, 0, 1) ** 1.6 * 0.32)
    contacto(C, concha, patas | cuello | cola, n=2, f=0.7)
    # la sombra que echa el borde de la concha sobre lo alto de las patas: así nacen tapadas, debajo de ella
    bajo = patas & ~concha & (C.dueno >= 0) & (dcon < 5)
    C.rgb[bajo] = (C.rgb[bajo] * (0.62 + 0.38 * np.clip(dcon[bajo] / 5, 0, 1))[:, None]).astype(np.uint8)
    # ---- la cabeza: grande, un cráneo redondo de tortuga vieja con dos escamas grandes encima, y la mandíbula
    cab, Ic = union_I(C, [(23, 50.0, 14.6, 12.6), (13, 55.6, 9.6, 8.6), (22.6, 59.6, 12, 6.6)], spec=0.18, mezcla=0.5)
    C.pieza(cab, C.color(np.clip(Ic * 0.86 + 0.14, 0, 1), PIEL_T, dither=0.3), perfil=PIEL_T[8])
    _mezcla(C, cab, "#ff7a2a", np.clip((C.xx - 22) / 16, 0, 1) * 0.32 * cab)              # la brasa, por detrás
    for (x, y, r, r2) in ((18.0, 40.8, 6.0, 3.2), (29.0, 41.6, 5.4, 3.0)):
        e = C.elipse(x, y, r, r2, rot=0.12) & cab
        pinta(C, e, C.color(np.clip(C.I_esfera(x - 1.4, y - 1.2, r * 1.15, r2 * 1.3, spec=0.25) * 0.7 + 0.3, 0, 1), PIEL_T, dither=0.15))
        C.rgb[e & ~np.roll(e, -1, 0)] = rgb(PIEL_T[6])
    for x, y in ((14, 46), (35, 48), (33, 55), (29, 61), (12, 45)):                      # escamitas sueltas
        C.px([(x, y)], PIEL_T[6]); C.px([(x - 1, y - 1)], PIEL_T[1])
    # el pico: grande y simple, de cuerno, con el gancho de arriba que cae sobre la boca
    pico = C.poly(curva([(1.6, 57.8), (3.0, 51.4), (8.6, 47.8), (15.6, 49.0), (18.6, 55.0), (17.0, 60.8), (8.0, 61.6), (3.0, 61.8)], 6))
    Ipi = C.I_esfera(7, 52, 12, 10, spec=0.5, brillo=10)
    C.pieza(pico, C.color(np.clip(Ipi * 0.85 + 0.12, 0, 1), PICO_T, dither=0.2), perfil=PICO_T[6])
    mand = C.poly(curva([(4.4, 62.0), (12, 61.8), (22, 62.6), (26.4, 65.4), (19, 68.4), (9, 67.2)], 5))
    C.pieza(mand, C.color(np.clip(C.I_esfera(13, 62, 12, 7, spec=0.3) * 0.75 + 0.1, 0, 1), PICO_T, dither=0.2), perfil=PICO_T[7])
    boca = curva([(3.4, 61.6), (10, 62.6), (18, 62.8), (24, 64.6), (27.6, 67.0)], 5, cerrada=False)   # torcida hacia abajo
    for x, y in boca: C.rgb[C.elipse(x, y, 0.95, 0.95) & (cab | pico | mand)] = rgb("#2a1610")
    C.trazo([(x + 0.4, y + 1.5) for x, y in boca[2:-5]], PICO_T[0], solo=mand)
    C.px([(6.0, 52.4), (7.0, 52.4)], "#3a2418")                                         # la narina
    C.trazo([(3.6, 55.6), (5.4, 51.0), (9.6, 49.0)], PICO_T[0], solo=pico)               # el brillo del cuerno
    # el ojo: grande, de brasa, con el párpado gordo de tortuga vieja que le cae casi hasta la mitad y baja hacia el
    # pico (cabezota), y la bolsa de debajo
    ex, ey, erx, ery, ceno, incl = 25.0, 50.4, 8.2, 7.4, 0.44, 0.26
    corte = lambda x: ey - ery + ceno * ery + (x - ex) * -1 * incl * ery / erx
    m_ojo = ojo_dibujo(C, ex, ey, erx, ery, OJO_BRASA, -1, ceno=ceno, inclina=incl, mejilla=0.1, almendra=0.2,
                       iris_t=0.96, pupila_t=0.78, mira=(-1.0, 0.5), pupila="#200806", blanco=("#fff6e4", "#f0e0c8", "#c8b098"), linea=TINTA)
    E = C.elipse(ex, ey, erx + 1.6, ery + 1.4)
    par = E & (C.yy < corte(C.xx) + 0.5) & cab
    pinta(C, par, C.color(np.clip(C.I_esfera(ex - 2, ey - 6, erx + 3, 6, spec=0.25) * 0.75 + 0.3, 0, 1), PIEL_T, dither=0.2))
    C.rgb[par & ~np.roll(E, 1, 0)] = rgb(PIEL_T[7])                                      # el pliegue de encima del párpado
    C.rgb[par & ~np.roll(par, -1, 0) & (C.xx < ex + 4)] = rgb(PIEL_T[1])                 # el canto del párpado, con luz
    for k in (1.8, 3.4):                                                                # y las arrugas de tortuga vieja
        C.trazo([(ex - 4, corte(ex - 4) - k + 0.6), (ex, corte(ex) - k), (ex + 4.6, corte(ex + 4.6) - k + 0.3)], PIEL_T[6], solo=par & ~np.roll(par, -1, 0))
    bolsa = curva([(18.6, 57.6), (23.4, 59.2), (29.0, 58.0), (31.6, 55.6)], 4, cerrada=False)
    C.trazo(bolsa, PIEL_T[7], solo=cab & ~m_ojo); C.trazo([(x + 0.3, y + 1) for x, y in bolsa[1:-1]], PIEL_T[1], solo=cab & ~m_ojo)
    # ---- ascuas que suben
    chispas(C, [(60, 16, 1), (82, 6, 0), (50, 10, 1), (106, 14, 0), (76, 1, 0), (88, 20, 1)])
    # ---- la sombra de contacto en el suelo, bajo cada pie (corrida a la derecha: la luz viene de arriba a la izq.)
    fin = C.final

    def final(sombras=True):
        img = fin(sombras)
        bay = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        dens = np.zeros((C.h, C.w))
        for x, y, r, k in ((43, 90.6, 13, 1.0), (97, 90.6, 12, 0.9), (60, 87.4, 9, 0.6), (114, 87.4, 9, 0.6)):
            d = np.sqrt(((C.xx - x - 1.5) / r) ** 2 + ((C.yy - y) / 1.6) ** 2)
            dens = np.maximum(dens, np.clip(1.2 - d, 0, 1) * k)
        on = bay < dens
        a = np.where(dens > 0.55, 170, 110) * on
        h = (img[..., 3] == 0) & (a > 0)
        img[h, :3] = rgb(TINTA); img[h, 3] = a[h].astype(np.uint8)
        return img
    C.final = final
    return C


GUIONES4["B_TORTUGA"] = tortuga
