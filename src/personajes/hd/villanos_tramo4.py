# Villanos 26–33 (tramo 3, el paso helado) a doble resolución, con el método de villanos_hd.py y las caras de dibujo
# (docs/estilo.md). Cada uno sale de su diseño a 1x y de su acertijo (docs/historias/acertijos.md). Desde el 26 la
# solución tiene tipo, y el comportamiento que lo delata tiene que verse: lejos sin atacar (vigía, torre), muchos
# juntos (enjambre), concha (caracol), presume de su forma (sapo), te lanza cosas (nube).
# C28 y B_TORTUGA ya están aprobados (en hd2.py y sus PNG): aquí no se tocan.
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


# ---------------------------------------------------------------- 26 C26 ascua vigía (128x104)
def ascua_vigia():
    """Una ascua grande con ojos, quieta al fondo, a lo lejos: pequeña, sobre su peñasco nevado de vigía, con el
    poste de la frontera al lado y la niebla baja por delante (el peñasco y el poste se azulan con la distancia).
    No ataca: vigila, muy seria, y chisporrotea."""
    C = Comp(128, 104); rnd = random.Random(26)
    # el poste de la frontera, detrás del peñasco, con su banderín
    poste = C.poly([(95.4, 22), (98.2, 21.4), (98.8, 70), (95.6, 70)])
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
    pen = roca_g(C, [(28, 94), (32, 78), (40, 66), (52, 59), (66, 57), (80, 60), (92, 68), (100, 80), (104, 94)], rnd, 6, 0.95,
                 mordiscos=[(41, 65, 2.4), (99, 78, 2.2)], grietas=2, ramp=ROCA_LEJOS, R=8)
    # el gorro de nieve: borde de abajo festoneado que cuelga, luz arriba, sombra azul en el canto
    nieve = pen & (C.yy < 67 + 2.4 * np.sin(C.xx / 3.2) + np.abs(C.xx - 66) * 0.22)
    In = C.I_borde(pen, R=6) * 0.35 + 0.75 - (C.yy - 56) / 26 + (66 - C.xx) / 160
    pinta(C, nieve, C.color(np.clip(In, 0, 1), NIEVE, dither=0.3))
    C.rgb[nieve & ~np.roll(nieve, -1, 0) & pen] = rgb(NIEVE[5])
    C.oscurece(np.roll(nieve, 1, 0) & ~nieve & pen, 0.75)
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
    # boca de guardia: una raja al rojo, recta y seria, apenas caída por las puntas
    boca = C.poly(curva([(56.6, 53.2), (64, 52.4), (71.6, 53.2), (70.4, 55.0), (64, 54.6), (57.8, 55.0)], 4)) & asc
    pinta(C, boca, plano_color(C, "#ffd860"))
    C.rgb[_borde_hacia(boca, 0, -1) & boca] = rgb("#f27a22")
    C.rgb[_borde_hacia(boca, 0, 1) & boca] = rgb("#b8261a")
    # chisporrotea: chispas que saltan del ascua
    chispas(C, [(48, 22, 1), (84, 20, 1), (60, 2, 0), (90, 34, 1), (42, 32, 0), (72, 1, 0), (86, 11, 0)])
    # la niebla baja, por delante: tapa el pie del peñasco (está lejos)
    bruma(C, [(12, 96, 9, 5.4), (24, 92, 10, 6.4), (38, 95, 11, 6), (54, 92, 12, 6.6), (70, 95, 11, 6.2), (86, 92, 11, 6.4),
              (100, 95, 10, 5.8), (114, 96, 9, 5.4), (44, 99, 14, 4.4), (84, 99, 14, 4.4)])
    for x, y, r in ((6, 91, 2.2), (120, 90.6, 2.0), (2, 95, 1.4)):
        bruma(C, [(x, y, r, r * 0.85)])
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


def caracol():
    """Caracol de hielo con una concha gruesa y helada, pegado al suelo: la concha pesa más que él (su casa a
    cuestas), vidriada y con carámbanos; sale lo justo, con los ojos en los cuernos entornados de desconfianza y
    morritos de no abrir a nadie."""
    C = Comp(128, 96); rnd = random.Random(29); rs = np.random.RandomState(29)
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
    C.pieza(rastro, plano_color(C, "#d8ecff"), perfil="#9ab4d8")
    # los cuernos con los ojos en la punta: tallos que salen de la cabeza
    for (bx, by), (tx, ty) in (((22, 55), (14, 30)), ((34, 55), (38, 28))):
        tallo = C.capsula((bx, by), (tx, ty + 4), 2.6, 1.8)
        C.pieza(tallo, C.color(C.I_cil((bx, by), (tx, ty), 2.6, spec=0.2) * 0.85 + 0.1, BABOSA, dither=0.3), perfil=BABOSA[9])
    # la concha: espiral de hielo gruesa, que pesa; vidriada, con su vuelta exterior más clara y gruesa
    cx, cy, R = 80, 44, 36
    m, fr, vuelta, Ic = concha_espiral(C, cx, cy, R)
    m &= ~(C.yy > 80)                                                                # se apoya en el pie
    Ies = C.I_esfera(cx - 4, cy - 6, R * 1.1, R * 1.1, spec=0.2)                     # el volumen de toda la concha
    ice = C.color(np.clip(Ic * 0.62 + Ies * 0.5 - 0.12 - vuelta * 0.04, 0, 1), HIELO_K, dither=0.35)
    C.pieza(m, ice, perfil=HIELO_K[10])
    junta = m & ((fr < 0.08) | (fr > 0.94))
    C.rgb[junta] = rgb(HIELO_K[10])
    C.oscurece(m & (fr >= 0.08) & (fr < 0.16), 0.8)                                    # la vuelta de dentro, hundida bajo la de fuera
    C.rgb[m & (fr > 0.84) & (fr <= 0.94) & (rs.rand(C.h, C.w) < 0.8)] = rgb(HIELO_K[1])  # el filo de cada vuelta, al sol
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
        ojo_dibujo(C, tx, ty + 0.4, 5.8, 5.4, ["#ffffff", "#d8f4ff", "#8cd0f4", "#4a92d0", "#2a5a9e", "#142e5a"], s_,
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


GUIONES4["C29"] = caracol


# ---------------------------------------------------------------- 30 C30 sapo de roca (128x112)
from villanos_tramo3 import PIEDRA_G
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


def sapo():
    """Un sapo de piedra muy hinchado, de pie, que no para de presumir: redondo como una bola, en jarras, con
    la papada hinchada, un guiño y media sonrisa de galán, y la panza pulida que brilla."""
    C = Comp(128, 112); rnd = random.Random(30); rs = np.random.RandomState(30)
    # las patas de atrás: gordas y dobladas, con los pies de tres dedos bien abiertos en el suelo
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 1.0 if d < 0 else 0.82
        m, col = miembro(C, [((X(30), 84), (X(44), 94), 10, 8), ((X(44), 94), (X(38), 104), 8, 6)], PIEDRA_G, f=f * 0.85)
        C.pieza(m, col, perfil=PIEDRA_G[9])
        for a in (-0.35, 0.15, 0.6):                                                    # dedos del pie
            ang = (math.pi if d < 0 else 0) + d * a * -1 + (0.15 if d > 0 else -0.15)
            bx, by = X(40), 105
            tip = (bx + math.cos(ang) * 10 * (1 if d > 0 else 1), by + abs(math.sin(a)) * 2.4 + 2)
            tip = (X(40 + 9.5 * math.cos(a)), 106 + 3.4 * math.sin(a + 0.4))
            dd = C.capsula((bx, by), tip, 2.6, 2.2)
            C.pieza(dd, C.color(C.I_cil((bx, by), tip, 2.6, spec=0.2) * f * 0.9, PIEDRA_G, dither=0.3), perfil=PIEDRA_G[9])
            C.pieza(C.elipse(tip[0], tip[1], 2.4, 1.9), C.color(C.I_esfera(tip[0] - 0.6, tip[1] - 0.8, 2.6, 2.2, spec=0.3) * f, PIEDRA_G, dither=0.2), perfil=PIEDRA_G[9])
    # el cuerpo: una bola casi perfecta (lo más redondo de la charca), con la cabeza y los ojos en lo alto
    cuerpo, I = union_I(C, [(64, 62, 41, 38), (64, 50, 36, 30), (44, 27, 12.6, 11), (84, 27, 12.6, 11)], spec=0.3, mezcla=0.55)
    Ib = C.I_esfera(56, 46, 46, 44, spec=0.35, brillo=8)
    # facetas de piedra sobre la bola: cada cara recibe la luz a su manera
    sem = np.array([(rs.uniform(26, 102), rs.uniform(18, 100)) for _ in range(11)])
    dv = np.sqrt((C.xx[..., None] - sem[:, 0]) ** 2 + (C.yy[..., None] - sem[:, 1]) ** 2)
    cel = np.argmin(dv, axis=2); dsv = np.sort(dv, axis=2)
    nx = ((sem[:, 0] - 64) / 40 + rs.uniform(-0.3, 0.3, len(sem)))[cel]; ny = ((sem[:, 1] - 58) / 40 + rs.uniform(-0.3, 0.2, len(sem)))[cel]
    If = C._I(nx, ny, np.ones_like(nx), spec=0.05)
    Icu = np.clip(I * 0.28 + Ib * 0.42 + If * 0.4 - 0.17, 0, 1)
    colc = C.color(Icu, PIEDRA_G, dither=0.35)
    # la panza y la papada, más claras: piedra pulida de tanto presumir
    panza = cuerpo & C.elipse(64, 76, 28, 22)
    Ip = np.clip(C.I_esfera(58, 70, 32, 26, spec=0.6, brillo=10) * 0.85, 0, 1)
    colc[panza] = C.color(Ip, PANZA_S, dither=0.3)[panza]
    C.pieza(cuerpo, colc, perfil=PIEDRA_G[9])
    cuerpo_rgb = C.rgb.copy(); i_cuerpo = len(C.piezas) - 1
    C.rgb[panza & ~ndimage.binary_erosion(panza) & ~(~np.roll(cuerpo, -1, 0))] = rgb(PANZA_S[5])
    arista = cuerpo & ~panza & ((dsv[..., 1] - dsv[..., 0]) < 1.0) & ndimage.binary_erosion(cuerpo, iterations=2)
    C.rgb[arista & (C.xx + C.yy < 140) & (rs.rand(C.h, C.w) < 0.75)] = rgb(PIEDRA_G[1])
    C.rgb[arista & (C.xx + C.yy >= 140) & (rs.rand(C.h, C.w) < 0.6)] = rgb(PIEDRA_G[7])
    # roca: verrugas, poros, desconchones pequeños y musgo
    verrugas(C, cuerpo & ~panza & ~C.elipse(64, 52, 32, 8) & ~C.elipse(44, 28, 10, 9) & ~C.elipse(84, 28, 10, 9), 12, rs, PIEDRA_G, 1.6, 2.8)
    por = ndimage.binary_erosion(cuerpo, iterations=2) & ~panza & (rs.rand(C.h, C.w) < 0.018)
    C.rgb[np.roll(np.roll(por, 1, 0), 1, 1) & cuerpo & ~por] = rgb(PIEDRA_G[2])
    C.rgb[por] = rgb(PIEDRA_G[8])
    for pts in ([(102, 58), (98, 64), (101, 70)], [(26, 72), (30, 78)], [(70, 14 + 6), (74, 24)]):
        C.trazo([(x - 1, y) for x, y in pts], PIEDRA_G[7], solo=cuerpo & ~panza); C.trazo(pts, PIEDRA_G[10], solo=cuerpo & ~panza)
        C.trazo([(x + 1, y + 1) for x, y in pts[:-1]], PIEDRA_G[2], solo=cuerpo & ~panza)
    for x0, y0, w in ((52, 17.6, 6), (90, 18.4, 5), (100, 44, 4)):
        for k in range(int(w * 1.6)):
            mechon(C, x0 + rnd.uniform(0, w), y0 + rnd.uniform(-1, 1.5), -math.pi / 2 + rnd.uniform(-0.7, 0.7), rnd.uniform(1.4, 3.0), 1.2, MUSGO, MUSGO[6])
    # los brazos, en jarras: del hombro al codo, que sale por fuera, y la mano apoyada en la cadera
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 1.0 if d < 0 else 0.84
        m, col = miembro(C, [((X(32), 58), (X(46), 70), 6.4, 5.6), ((X(46), 70), (X(33), 80), 5.6, 5.0)], PIEDRA_G, f=f * 0.88)
        C.pieza(m, col, perfil=PIEDRA_G[9])
        # el hombro nace de la bola: se repinta el cuerpo por encima del arranque, sin junta
        hombro = C.elipse(X(30), 57, 6, 7) & cuerpo
        C.rgb[hombro] = cuerpo_rgb[hombro]; C.dueno[hombro] = i_cuerpo
        # la mano en la cadera: palma de tres dedos gordos apretados contra la panza
        for j, (dx, dy) in enumerate(((0, -2.6), (-0.6, 0.4), (-0.2, 3.2))):
            hx, hy = X(30.6 + dx), 81 + dy
            dd = C.capsula((X(33.6), hy - 0.4), (hx, hy), 2.4, 2.1)
            C.pieza(dd, C.color(C.I_cil((X(33.6), hy), (hx, hy), 2.4, spec=0.2) * f, PIEDRA_G, dither=0.25), perfil=PIEDRA_G[9])
            C.pieza(C.elipse(hx, hy, 2.2, 2.0), C.color(C.I_esfera(hx - 0.5, hy - 0.7, 2.4, 2.2, spec=0.3) * f, PIEDRA_G, dither=0.2), perfil=PIEDRA_G[9])
    # la boca de galán: ancha de sapo, con la comisura de la derecha subida en media sonrisa
    boca_l = curva([(30, 50), (40, 54.4), (54, 56.6), (68, 56.4), (82, 53.6), (92, 48.4), (95, 45.2)], 6, cerrada=False)
    for (x, y) in boca_l:
        C.rgb[C.elipse(x, y, 1.5, 1.4)] = rgb("#2a1e1a")
    C.trazo([(x + 0.4, y + 1.6) for x, y in boca_l[3:-6]], PIEDRA_G[1], solo=cuerpo)              # el labio de abajo, con luz
    C.trazo([(93.6, 48.2), (96.4, 50.0)], "#2a1e1a")                                             # hoyuelo de la comisura
    # la papada, hinchada de orgullo, con un brillo
    pap = C.elipse(64, 64, 17, 6) & cuerpo
    C.oscurece(C.elipse(64, 69.6, 17, 2.2) & cuerpo & ~pap, 0.88)
    C.trazo(curva([(54, 61), (60, 59.6), (66, 59.8)], 4, cerrada=False), PANZA_S[0], solo=cuerpo)
    # los ojos en sus cúpulas de piedra: uno entornado de galán, el otro guiñado
    ojo_dibujo(C, 44, 28.2, 8.0, 7.0, ["#fffbd0", "#ffe070", "#f0b030", "#c87818", "#8a4a10", "#4a2408"], 1,
               ceno=0.44, inclina=-0.16, mejilla=0.18, almendra=0.25, iris_t=0.95, pupila_t=0.85, mira=(0.8, 0.6), pupila="#1a0e04",
               blanco=("#fffcf0", "#f2e8d4", "#c8b8a0"), linea=TINTA, solo=cuerpo)
    C.trazo(curva([(34.6, 24.6), (40, 21.6), (47, 21.0), (53, 23.0)], 4, cerrada=False), PIEDRA_G[9], solo=cuerpo)  # el párpado de piedra
    gui = curva([(76.4, 28.4), (80, 31.0), (84, 31.8), (88, 31.0), (91.6, 28.2)], 4, cerrada=False)   # guiño: un arco feliz
    for x, y in gui: C.rgb[C.elipse(x, y, 0.9, 0.9)] = rgb(TINTA)
    C.trazo([(91.4, 28.4), (93.4, 26.8)], TINTA); C.trazo([(90.6, 27.2), (92.0, 25.2)], TINTA)    # pestañita del guiño
    C.trazo(curva([(75, 22.4), (82, 20.0), (90, 21.4)], 4, cerrada=False), PIEDRA_G[8], solo=cuerpo)
    # mofletes de orgullo
    C.tinte(C.elipse(32, 46, 4.6, 2.6) & cuerpo, "#d88a70", 0.3); C.tinte(C.elipse(97, 42, 4.6, 2.6) & cuerpo, "#d88a70", 0.3)
    # la panza pulida brilla, y él lo sabe
    C.rgb[C.elipse(52, 72, 3.0, 2.0) & panza] = rgb("#ffffff")
    estrella(C, 49, 69, 3)
    estrella(C, 112, 22, 3); estrella(C, 16, 30, 2)
    return C


GUIONES4["C30"] = sapo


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


def sillares(C, m, cx, R, y0, alto, ancho, rs, f=1.0):
    """Muro redondo de sillares: hiladas que se curvan con el cilindro (las piedras se estrechan hacia los lados),
    cada piedra con su tono, la arista de arriba con la luz a trozos, el canto de abajo en sombra, juntas de
    mortero hundidas y esquinas comidas."""
    t = np.clip((C.xx - cx) / R, -0.999, 0.999)
    ang = np.arcsin(t)
    fila = np.floor((C.yy - y0) / alto).astype(int)
    off = (fila * 0.618) % 1.0                                                      # cada hilada, su propio arranque
    u = ang * R / ancho + off + np.sin(fila * 2.3 + ang * 3) * 0.12
    col_ = np.floor(u).astype(int)
    fu = u - col_; fv = (C.yy - y0) / alto - fila
    semilla = (fila * 73 + col_ * 37) % 101
    var = (semilla / 101.0 - 0.5) * 0.3
    I = C._I(t, np.zeros_like(t) - 0.25, np.sqrt(1 - t * t), spec=0.05) + var
    I = I * (1 - 0.2 * np.clip(fv - 0.5, 0, 1)) + 0.08 * (fv < 0.25)               # cara de arriba de cada piedra, con luz
    ruido = ndimage.gaussian_filter(rs.rand(C.h, C.w), 0.8)
    junta = ((fu < 0.06 + ruido * 0.16) | (fu > 0.94 - ruido * 0.08) | (fv > 0.8 - ruido * 0.22)) & m
    esquina = (((fu < 0.26) | (fu > 0.76)) & ((fv < 0.3) | (fv > 0.66)) & (ruido > 0.56)) & m     # esquinas comidas
    desc = (ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.6) > 0.585) & m                           # desconchones
    I = np.where(desc, I * 0.8, I)
    col = C.color(np.clip(I * f, 0, 1), SILLAR, dither=0.35)
    return col, junta | esquina, fv, fu


def humo_bollos(C, bollos, f=1.0, perfil=True):
    m, I = union_I(C, bollos, spec=0.15, mezcla=0.55)
    C.pieza(m, C.color(np.clip(I * 0.8 * f + 0.25, 0, 1), HUMO_H, dither=0.35), perfil=HUMO_H[8] if perfil else None)
    return m


def torre():
    """Un hechicero de humo asomado a lo alto de una torre lejana: la torre redonda de sillares se azula y se
    pierde en la niebla del pie (está lejos); arriba, en la almena, el ermitaño de humo, con su sombrero de
    pico que se deshace en bocanadas, se apoya de codos en el muro y te mira desde allí, aburrido y altivo."""
    C = Comp(96, 144); rnd = random.Random(33); rs = np.random.RandomState(33)
    cx = 48
    # ---- el cuerpo de la torre, un cilindro que se ensancha un poco hacia el pie
    cuerpo = C.poly(curva([(30, 64), (66, 64), (68, 100), (71, 136), (25, 136), (28, 100)], 6))
    R = np.interp(C.yy, [64, 136], [18.5, 23.5])
    col, junta, fv, fu = sillares(C, cuerpo, cx, R, 64, 6.4, 8.6, rs)
    C.pieza(cuerpo, col, perfil=SILLAR[9])
    C.rgb[junta & cuerpo] = (C.rgb[junta & cuerpo] * 0.55).astype(np.uint8)
    arista = cuerpo & ~junta & np.roll(junta, 1, 0) & (rs.rand(C.h, C.w) < 0.7) & (C.xx < cx + 10)
    C.rgb[arista] = rgb(SILLAR[1])
    # musgo y hiedra en las juntas de abajo, y algún sillar que falta
    for x0, y0 in ((34, 118), (60, 106), (40, 92)):
        for k in range(8):
            mechon(C, x0 + rnd.uniform(-3, 3), y0 + rnd.uniform(-1, 1), math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(1.5, 3.4), 1.1, MUSGO, MUSGO[6])
    hueco = C.poly(curva([(56, 80), (62, 79.4), (63, 84.6), (57, 85.4)], 3)) & cuerpo
    pinta(C, hueco, plano_color(C, "#24223a")); C.rgb[_borde_hacia(hueco, 0, 1) & hueco] = rgb(SILLAR[4])
    # la saetera, con luz violeta, y la puerta en arco con su luz
    sae = C.poly(curva([(46.6, 84), (49.4, 84), (49.6, 96), (46.4, 96)], 3))
    pinta(C, sae, plano_color(C, "#b070f0")); C.rgb[_borde_hacia(sae, 0, -1, 2) & sae] = rgb("#3a2058")
    puerta = C.poly(curva([(41, 136), (41, 124), (44, 118.6), (48, 117.4), (52, 118.6), (55, 124), (55, 136)], 5))
    C.pieza(puerta, C.color(np.clip(0.4 - (C.yy - 118) / 40, 0, 1), MADERA, dither=0.3), perfil=MADERA[6])
    for x in (45, 48.6, 52): C.trazo([(x, 120), (x, 135)], MADERA[5], solo=puerta)
    C.rgb[C.elipse(51.6, 128, 0.9, 0.9) & puerta] = rgb("#e8c060")
    dov = C.poly(curva([(39, 136), (39, 123), (43, 116.4), (48, 115), (53, 116.4), (57, 123), (57, 136), (55, 136), (55, 124), (52, 118.6), (48, 117.4), (44, 118.6), (41, 124), (41, 136)], 3))
    C.pieza(dov, C.color(np.clip(C.I_cil_v(48, 9) * 0.9 + 0.1, 0, 1), SILLAR, dither=0.2), perfil=SILLAR[9])
    # ---- la corona: el anillo de ménsulas y, encima, el parapeto con las almenas
    anillo = C.poly(curva([(24, 54), (72, 54), (71, 62), (66, 66), (30, 66), (25, 62)], 5))
    Ra = 25.0
    col, junta, fv, fu = sillares(C, anillo, cx, Ra * np.ones_like(C.xx), 54, 6, 7, rs, f=1.05)
    C.pieza(anillo, col, perfil=SILLAR[9])
    for k in range(-3, 4):                                                          # ménsulas: arquitos en sombra
        x = cx + 21 * math.sin(k * 0.36)
        arq = C.elipse(x, 66, 2.4, 3.0) & anillo & (C.yy > 61.4)
        C.rgb[arq] = rgb(SILLAR[8])
    C.rgb[anillo & ~np.roll(anillo, 1, 0)] = rgb(SILLAR[1])
    # almenas de atrás (se ven por el hueco), más oscuras
    for x0 in (30, 58):
        a = C.poly(curva([(x0, 42), (x0 + 8, 41.6), (x0 + 8.4, 50), (x0 - 0.4, 50.4)], 3))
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
    # la cara: una bola de humo, más oscura que el sombrero
    cara, Icara = union_I(C, [(48, 41, 10.4, 8.6), (42, 44, 6, 5), (54, 44, 6, 5)], spec=0.15)
    C.pieza(cara, C.color(np.clip(Icara * 0.75 + 0.12, 0, 1), HUMO_H, dither=0.3), perfil=HUMO_H[8])
    C.oscurece(ndimage.shift(ala.astype(float), (2, 0.8), order=0).astype(bool) & cara & ~ala, 0.7)
    # ojos de ermitaño: almendras violetas, entornadas y altivas, que miran abajo (te ve chiquitito)
    for x0, s in ((43.4, 1), (53.4, -1)):
        ojo_dibujo(C, x0, 39.6, 4.4, 3.8, ["#fbeaff", "#e8b8ff", "#c080f8", "#9050d8", "#5a2496", "#2e1050"], s,
                   ceno=0.48, inclina=-0.12, almendra=0.4, iris_t=1.0, pupila_t=0.7, mira=(-0.6, 1.0), pupila="#1a0830",
                   blanco=("#ffffff", "#f2eefa", "#c4bcd8"), linea="#2a2040", solo=cara)
    for x0, s in ((43.4, 1), (53.4, -1)):                                           # cejas de humo, pobladas
        humo_bollos(C, [(x0 - s * 2.6, 35.4, 2.4, 1.6), (x0 + s * 0.6, 35.0, 2.6, 1.7), (x0 + s * 3.4, 35.8, 2.0, 1.4)], f=1.05)
    # ---- el parapeto de delante y las almenas de los lados: tapan el cuerpo del hechicero
    para = C.poly(curva([(22, 50), (34, 50.6), (48, 51), (62, 50.6), (74, 50), (74, 56), (22, 56)], 4))
    for x0 in (20, 64):
        para |= C.poly(curva([(x0, 38), (x0 + 6, 37.4), (x0 + 12, 38.4), (x0 + 12.4, 52), (x0 - 0.4, 52)], 4))
    col, junta, fv, fu = sillares(C, para, cx, 26.5 * np.ones_like(C.xx), 38, 6, 7, rs, f=1.1)
    C.pieza(para, col, perfil=SILLAR[9])
    C.rgb[junta & para] = (C.rgb[junta & para] * 0.6).astype(np.uint8)
    C.rgb[para & ~np.roll(para, 1, 0) & (rs.rand(C.h, C.w) < 0.8)] = rgb(SILLAR[0])
    C.oscurece(ndimage.shift(para.astype(float), (1.6, 1.2), order=0).astype(bool) & anillo & ~para, 0.75)
    # nieve en lo alto de las almenas y del parapeto
    for (x, y, w) in ((26, 37.6, 6.6), (70, 37.6, 6.6), (48, 50.4, 10), (33, 50.2, 4), (63, 50.2, 4)):
        nv, In = union_I(C, [(x - w * 0.4, y, w * 0.6, 1.8), (x + w * 0.3, y - 0.3, w * 0.6, 2.0)], spec=0.2)
        C.pieza(nv, C.color(np.clip(In * 0.6 + 0.45, 0, 1), NIEVE, dither=0.2), perfil=NIEVE[6])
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
    pinta(C, boca, plano_color(C, "#3a2a58")); C.px([(52.4, 47.4)], "#3a2a58")
    # ---- lejos: el pie de la torre se azula y se pierde en la niebla
    lejos = C.dueno >= 0
    for y_ in (76, 92, 106, 120):
        C.tinte(lejos & (C.yy > y_) & ~C.elipse(48, 90, 3, 7) & ~C.elipse(48, 127, 8, 10), "#8a96c0", 0.1)
    bruma(C, [(8, 138, 8, 5), (20, 134, 10, 6.4), (34, 137, 10, 6), (50, 133, 11, 6.6), (64, 137, 10, 6), (78, 134, 10, 6.2),
              (90, 138, 7, 5), (30, 141, 14, 3.4), (66, 141, 14, 3.4)])
    for x, y, r in ((4, 131, 1.8), (93, 130.4, 1.6)):
        bruma(C, [(x, y, r, r * 0.85)])
    return C


GUIONES4["B_TORRE"] = torre
