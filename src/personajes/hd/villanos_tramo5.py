# Villanos 34–43 (tramo 3, el paso helado, segunda mitad) a doble resolución, con el método de villanos_hd.py y las
# caras de dibujo (docs/estilo.md). Las variantes salen de su base ya hecha a 2x: misma forma y material base, otro
# matiz y el material nuevo encima (nunca recoloreadas enteras). El comportamiento que delata el tipo se ve en el
# dibujo: enjambre (avispas, moscas), caparazón (cangrejo, caracol), te lanza cosas (cañón, hondero), presume de su
# forma (mimo, sapos) y lejos sin atacar (gota vigía).
# Los sapos (37, 43) y el caracol de hojalata (40) están en villanos_tramo4.py, junto a su base.
# Se registran en GUIONES de villanos_hd.py:
#   herramientas/py src/personajes/hd/villanos_hd.py V_AVISPAS
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I, mechon, miembro, dedos, HIERRO, PIELH, PELAJE, MADERA, CUERO
from villanos_hd import curva, ojo_dibujo, pinta, plano_color, _borde_hacia, _espina, carambano, HOLLIN_M
from villanos_tramo2 import linea_arriba
from villanos_tramo3 import roca_g, contacto, NIEVE, PIEDRA_G
from villanos_tramo4 import bruma, vigia_penasco, vigia_bruma, verrugas, estrella, chispas, BRUMA

TINTA = "#17121f"
LATON = tonos(["#fffbe0", "#ffe9a0", "#f4c860", "#d8a038", "#b07a24", "#80541a", "#523410", "#2c1c08"], 11)
HIERRO_O = tonos(["#8a8ea4", "#5e6278", "#3e4156", "#282a3a", "#181a26", "#0c0c14"], 8)
ALA_M = tonos(["#ffffff", "#eef4fa", "#cfdcea", "#a6b6cc", "#7c8ca8"], 6)
HUMO_S = tonos(["#b4aaa8", "#948a8a", "#766c70", "#5a5258", "#403a42", "#2a2630"], 8)
ALA_H = tonos(["#d8d4e0", "#b0aabc", "#888298", "#625c74", "#423e52"], 6)


def engranaje(C, x, y, r, n, ramp, perfil, fase=0.0, eje=True):
    """Una rueda dentada pequeña: dientes alrededor, cubo con su eje y la luz arriba a la izquierda."""
    th = np.arctan2(C.yy - y, C.xx - x); d = np.hypot(C.xx - x, C.yy - y)
    dientes = (np.cos(n * th + fase) > 0.1)
    m = (d <= r * 0.78) | ((d <= r) & dientes)
    C.pieza(m, C.color(np.clip(C.I_esfera(x - r * 0.3, y - r * 0.3, r * 1.3, r * 1.3, spec=0.6) * 0.9 + 0.05, 0, 1), ramp, dither=0.15), perfil=perfil)
    if eje:
        C.rgb[(d <= r * 0.55) & (d > r * 0.38) & m] = rgb(ramp[7])
        C.rgb[(d <= r * 0.3) & m] = rgb(ramp[1])
    return m


# ---------------------------------------------------------------- 34 V_AVISPAS y 41 V_MOSCAS: enjambres (128x104), base C27
def bicho(C, x, y, k, mat, rnd, lejos=0.0):
    """Un bicho del enjambre mirando a la izquierda, con la misma construcción que la luciérnaga de C27 (alas,
    tórax, cabeza redonda con ojos de dibujo y el abdomen detrás), sin farol: mat="laton" es una avispa de cuerda
    (latón bruñido con franjas de hierro, un engranaje en el costado, aguijón de tornillo y alas de chapa fina con
    remaches); mat="hollin" es una mosca de hollín (cuerpo de pelusa negra que suelta tizne, alas ahumadas)."""
    rot = 0.35
    ala = lambda dx, dy, rx, ry, r: C.elipse(x + dx * k, y + dy * k, rx * k, ry * k, rot=r)
    AL = ALA_M if mat == "laton" else ALA_H
    CU = LATON if mat == "laton" else HOLLIN_M
    # ala de atrás
    w = ala(9.4, -6.2, 6.0, 3.0, -0.75)
    C.pieza(w, C.color(np.clip(0.55 - (C.yy - y) / 24, 0, 1), AL, dither=0.3), perfil=AL[5])
    # abdomen
    ax, ay = x + 10.4 * k, y + 3.4 * k
    if mat == "laton":
        ab = C.elipse(ax, ay, 6.8 * k, 4.4 * k, rot=rot)
        punta = (ax + 7.4 * k * math.cos(rot), ay + 7.4 * k * math.sin(rot))
        ag = C.capsula((ax + 5.6 * k * math.cos(rot), ay + 5.6 * k * math.sin(rot)), (punta[0] + 2.4 * k, punta[1] + 0.9 * k), 1.3 * k, 0.3)
        C.pieza(ag, C.color(np.clip(C.I_cil((ax, ay), punta, 1.3 * k, spec=0.6), 0, 1), HIERRO, dither=0), perfil=HIERRO[8])
        for j in range(3):                                                           # rosca del aguijón
            t = 0.25 + j * 0.22; px_ = ax + (5.6 + t * 4.2) * k * math.cos(rot); py_ = ay + (5.6 + t * 4.2) * k * math.sin(rot)
            C.px([(px_, py_ - 0.6 * k)], HIERRO[0])
        C.pieza(ab, C.color(np.clip(C.I_esfera(ax - 1.6 * k, ay - 1.8 * k, 7.2 * k, 5.2 * k, spec=0.7, brillo=14) * 0.95, 0, 1), LATON, dither=0.3), perfil=LATON[9])
        u = (C.xx - ax) * math.cos(rot) + (C.yy - ay) * math.sin(rot)
        for j in (-0.4, 2.6, 5.2):                                                   # franjas de hierro pavonado
            fr = ab & (np.abs(u - j * k) < 0.6 * k)
            pinta(C, fr, C.color(np.clip(C.I_esfera(ax - 1.6 * k, ay - 1.8 * k, 7.2 * k, 5.2 * k, spec=0.5) * 0.8, 0, 1), HIERRO_O, dither=0.2))
            C.rgb[fr & ~np.roll(fr, 1, 0)] = rgb(HIERRO_O[1])
        if k >= 1.2:
            engranaje(C, ax - 3.6 * k, ay + 1.0 * k, 2.0 * k, 7, HIERRO, HIERRO[8], fase=x)
        C.px([(ax - 3.6 * k, ay - 2.6 * k), (ax - 2.8 * k, ay - 3.0 * k)], "#ffffff")    # brillo de recién engrasada
    else:
        ab, Iab = union_I(C, [(ax, ay, 6.2 * k, 4.4 * k), (ax + 2.4 * k, ay + 1.2 * k, 4.2 * k, 3.4 * k)], spec=0.2)
        C.pieza(ab, C.color(np.clip(Iab * 0.8, 0, 1), HOLLIN_M, dither=0.35), perfil=HOLLIN_M[8])
        u = (C.xx - ax) * math.cos(rot) + (C.yy - ay) * math.sin(rot)
        for j in (-1.6, 1.0, 3.4):                                                   # anillos del abdomen
            C.oscurece(ab & (np.abs(u - j * k) < 0.4 * k), 0.7)
    # tórax y cabeza
    tor = C.elipse(x + 4.2 * k, y + 1.0 * k, 4.0 * k, 3.6 * k)
    C.pieza(tor, C.color(C.I_esfera(x + 3 * k, y - 0.6 * k, 4.4 * k, 4 * k, spec=0.6 if mat == "laton" else 0.2), CU, dither=0.3), perfil=CU[7])
    cab = C.elipse(x, y, 4.8 * k, 4.6 * k)
    C.pieza(cab, C.color(C.I_esfera(x - 1.2 * k, y - 1.6 * k, 5.2 * k, 5.2 * k, spec=0.7 if mat == "laton" else 0.2), CU, dither=0.3), perfil=CU[7])
    if mat == "laton":
        for (rx_, ry_) in ((x + 4.2 * k, y - 1.6 * k), (x + 2.2 * k, y + 2.4 * k)):     # remaches del tórax
            C.rgb[C.elipse(rx_, ry_, 0.7 * k, 0.7 * k)] = rgb(LATON[1])
            C.px([(rx_ + 0.6 * k, ry_ + 0.6 * k)], LATON[7])
        reb = (cab | tor) & (C.xx - x + C.yy - y > 3.4 * k) & ~ndimage.binary_erosion(cab | tor)
        C.rgb[reb] = rgb(LATON[3])
        # antenas de muelle: un hilo en espiral con la bolita
        for dx, a in ((-1.6, -2.3), (0.8, -1.9)):
            bx, by = x + dx * k, y - 4.0 * k
            q = [(bx + math.cos(a) * t * 6 * k + math.sin(t * 9) * 0.6, by + math.sin(a) * t * 5.4 * k) for t in np.linspace(0, 1, 7)]
            C.trazo(q, HIERRO[3]); C.px([q[-1]], LATON[1])
    else:
        # pelusa de hollín: mechones cortos que erizan el contorno y tizne que se desprende
        for _ in range(int(14 * k)):
            a = rnd.uniform(0, 2 * math.pi); bx, by = (x + 4 * k, y) if rnd.random() < 0.5 else (ax, ay)
            r = 4.2 * k
            C.trazo([(bx + math.cos(a) * r, by + math.sin(a) * r * 0.9), (bx + math.cos(a) * (r + 1.4 * k), by + math.sin(a) * (r + 1.2 * k))], HOLLIN_M[5])
        for dx, a in ((-1.6, -2.3), (0.8, -1.9)):
            bx, by = x + dx * k, y - 4.0 * k
            C.trazo([(bx, by), (bx + math.cos(a) * 3 * k, by + math.sin(a) * 3 * k)], HOLLIN_M[6])
    # patitas
    for dx in (2.6, 5.0):
        C.trazo([(x + dx * k, y + 4.2 * k), (x + dx * k - 0.8, y + 6.4 * k)], (HIERRO[4] if mat == "laton" else HOLLIN_M[7]))
    # ala de delante: deja ver el cuerpo a través
    w = ala(7.0, -5.6, 6.2, 3.2, -0.45)
    debajo = w & (C.dueno >= 0)
    colw = C.color(np.clip(0.62 - (C.yy - y + 8 * k) / (10 * k) * 0.3, 0, 1), AL, dither=0.3).astype(float)
    colw[debajo] = C.rgb[debajo] * 0.5 + colw[debajo] * 0.5
    C.pieza(w, colw.astype(np.uint8), perfil=AL[5])
    C.rgb[w & (~np.roll(w, 1, 0) | ~np.roll(w, 1, 1))] = rgb(AL[0] if mat == "laton" else AL[1])
    vena = [(x + 2.6 * k, y - 3.2 * k), (x + 7.4 * k, y - 6.0 * k), (x + 12 * k, y - 7.6 * k)]
    C.trazo(vena, AL[4] if mat == "laton" else AL[4], solo=w)
    if mat == "laton":
        for p in vena[1:]: C.px([p], LATON[2])                                        # remaches en la vena
        # la llave de cuerda, clavada en el lomo: el vástago y el ojo de la llave, de dos lóbulos
        kx, ky = x + 13.6 * k, y - 0.4 * k
        C.pieza(C.capsula((kx, ky + 0.6 * k), (kx + 0.8 * k, ky - 2.4 * k), 0.6 * k), C.color(C.I_cil((kx, ky), (kx + 0.8 * k, ky - 2.4 * k), 0.6 * k, spec=0.5), LATON, dither=0), perfil=LATON[8])
        for dx in (-1.5, 1.5):
            lob = C.elipse(kx + 0.9 * k + dx * k, ky - 3.4 * k, 1.5 * k, 1.1 * k) & ~C.elipse(kx + 0.9 * k + dx * k, ky - 3.4 * k, 0.6 * k, 0.4 * k)
            C.pieza(lob, C.color(np.clip(C.I_esfera(kx + dx * k, ky - 4 * k, 1.8 * k, 1.4 * k, spec=0.6), 0, 1), LATON, dither=0), perfil=LATON[8])

    else:
        C.trazo([(x + 6 * k, y - 4.6 * k), (x + 9.4 * k, y - 4.2 * k)], AL[3], solo=w)
    if lejos:
        C.tinte(cab | tor | ab, "#2a2a50", lejos)
    return cab


def cara_bicho(C, x, y, k, mat, cab):
    """Avispas: obreras orgullosas, ojos almendrados con el ceño de quien va a trabajar y sonrisa de dientes.
    Moscas: gamberras, ojos grandes saltones de reojo y una sonrisa torcida con la lengüita fuera."""
    for ex, s_ in ((-2.7, 1), (2.1, -1)):
        if k >= 1.2:
            if mat == "laton":
                ojo_dibujo(C, x + ex * k, y - 0.4 * k, 2.4 * k, 2.6 * k, ["#e8fff0", "#a0f0c8", "#40c890", "#20906a", "#10583e", "#062a1e"], s_,
                           ceno=0.34, inclina=0.32, almendra=0.5, iris_t=0.9, pupila_t=0.7, mira=(-0.6, 0.2), pupila="#06140c",
                           blanco=("#ffffff", "#fff8e8", "#e0c8a0"), linea=TINTA, solo=cab, brillos=False)
            else:
                ojo_dibujo(C, x + ex * k, y - 0.8 * k, 2.6 * k, 3.0 * k, ["#ffe0d0", "#ff9a7a", "#e0503a", "#a82a24", "#641418", "#300808"], s_,
                           ceno=0.12, inclina=-0.2, mejilla=0.12, iris_t=0.8, pupila_t=0.8, mira=(-0.9, 0.3), pupila="#140404",
                           blanco=("#ffffff", "#f0eef4", "#b8b4c4"), linea=TINTA, solo=cab, brillos=False)
            C.px([(x + ex * k - 0.8 * k, y - 0.9 * k)], "#ffffff")
        else:
            e = C.elipse(x + ex * k, y - 0.2 * k, 1.8 * k, 2.0 * k) & cab
            C.rgb[e] = rgb("#f0f4ff"); C.rgb[C.elipse(x + ex * k - 0.5 * k, y + 0.1 * k, 0.9 * k, 1.1 * k) & e] = rgb("#10583e" if mat == "laton" else "#641418")
            C.rgb[e & ~np.roll(e, 1, 0)] = rgb(TINTA)
    if mat == "laton":
        bo = C.poly(curva([(x - 2.8 * k, y + 2.2 * k), (x - 0.4 * k, y + 2.8 * k), (x + 1.6 * k, y + 2.0 * k), (x - 0.4 * k, y + 3.8 * k)], 3)) & cab
        C.rgb[bo] = rgb("#3a1a10"); C.rgb[bo & ~np.roll(bo, 1, 0)] = rgb("#fff8e8")       # sonrisa con los dientes
    else:
        bo = C.poly(curva([(x - 2.6 * k, y + 2.0 * k), (x + 0.4 * k, y + 2.8 * k), (x + 1.8 * k, y + 1.6 * k), (x + 0.2 * k, y + 3.8 * k)], 3)) & cab
        C.rgb[bo] = rgb("#2a0a10"); C.rgb[C.elipse(x - 0.6 * k, y + 3.6 * k, 0.9 * k, 0.8 * k) & cab] = rgb("#ff7aa8")


def enjambre_var(mat):
    """El enjambre de C27, mismas posiciones (las de atrás más pequeñas y apagadas), sin arcos eléctricos: en su lugar,
    lo que suelta cada material. Avispas: en formación, con estelas de vapor de aceite y tuercas; moscas: una nube
    de tizne en bocanadas redondas que se deshacen."""
    C = Comp(128, 104); rnd = random.Random(34 if mat == "laton" else 41)
    if mat == "laton":
        atras = [(46, 14, 1.0), (88, 12, 1.0), (18, 36, 0.95), (106, 36, 0.95)]
        delante = [(28, 60, 1.4), (72, 42, 1.4), (54, 80, 1.45), (98, 72, 1.35)]
    else:
        atras = [(44, 16, 1.0), (86, 12, 1.0), (16, 38, 0.95), (104, 36, 0.95)]
        delante = [(28, 60, 1.4), (72, 42, 1.4), (54, 80, 1.45), (96, 72, 1.35)]
        # salen de la chimenea con el humo: detrás de cada una, una estela de bocanadas de humo sucio que se deshacen
        for x, y, k in atras + delante:
            for j, (dx, dy, r) in enumerate(((20.5, 6.0, 2.6), (26.0, 7.4, 1.8), (30.5, 8.0, 1.1))):
                bx, by = x + dx * k, y + dy * k
                m, I = union_I(C, [(bx, by, r * k, r * k * 0.9)], spec=0.05)
                m &= C.dueno < 0
                C.pieza(m, C.color(np.clip(I * 0.75 + 0.2 - j * 0.08, 0, 1), HUMO_S, dither=0.35), perfil=HUMO_S[6])
    for x, y, k in atras:
        cab = bicho(C, x, y, k, mat, rnd, lejos=0.2); cara_bicho(C, x, y, k, mat, cab)
    for x, y, k in delante:
        cab = bicho(C, x, y, k, mat, rnd); cara_bicho(C, x, y, k, mat, cab)
    if mat == "laton":
        # estelas de vuelo detrás de cada una (van en fila, a la izquierda) y alguna tuerca que se les cae
        for x, y, k in atras + delante:
            for j in range(3):
                xx = x + 17 * k + j * 3.2; yy = y + 6.4 * k + j * 0.6
                C.px([(xx, yy)], ["#fff4d0", "#e8d4a8", "#b4a488"][j])
        for (tx, ty) in ((12, 92), (80, 100), (118, 20)):
            t = C.poly([(tx - 1.6, ty - 1.0), (tx, ty - 1.9), (tx + 1.6, ty - 1.0), (tx + 1.6, ty + 1.0), (tx, ty + 1.9), (tx - 1.6, ty + 1.0)])
            C.pieza(t, C.color(np.clip(C.I_esfera(tx - 0.6, ty - 0.6, 2.4, 2.4, spec=0.6), 0, 1), HIERRO, dither=0), perfil=HIERRO[8])
            C.px([(tx, ty)], HIERRO[8])
    else:
        # tizne que se desprende: motitas y bolitas que se deshacen alrededor
        for x, y, r in ((6, 24, 2.4), (122, 54, 2.2), (78, 100, 2.0), (8, 84, 1.8), (122, 12, 1.6), (30, 4, 1.4), (116, 92, 1.4)):
            m, I = union_I(C, [(x, y, r, r * 0.85)], spec=0.05)
            C.pieza(m, C.color(np.clip(I * 0.6 + 0.1, 0, 1), HOLLIN_M, dither=0.3), perfil=HOLLIN_M[7])
        for x, y in ((14, 14), (64, 4), (2, 60), (124, 74), (40, 98), (100, 2)):
            C.px([(x, y)], HOLLIN_M[4])
    return C


def avispas():
    return enjambre_var("laton")


def moscas():
    return enjambre_var("hollin")


GUIONES5 = {"V_AVISPAS": avispas, "V_MOSCAS": moscas}


# ---------------------------------------------------------------- 39 V_VIGIA_GEL gota vigía (128x104), base C26
GELV = tonos(["#f4ffd8", "#d0f498", "#a4e062", "#78c440", "#52a02c", "#36781e", "#204e14"], 10)


def vigia_gel():
    """La Gota de gelatina verde quieta al fondo, en el sitio del Ascua vigía (C26): el mismo peñasco nevado,
    azulado por la distancia, el poste de la frontera con su banderín y la niebla baja por delante; la gota es pequeña
    porque está lejos. Translúcida (se ve la nieve a través), con el canto claro, burbujas y su brillo. Centinela
    miedosa: te mira a los ojos, con los ojos muy abiertos y el iris pequeño de susto, las cejas subidas por dentro
    y una boquita temblona; tiembla entera (las rayitas de temblor a los lados)."""
    C = Comp(128, 104); rnd = random.Random(26)
    pen = vigia_penasco(C, rnd)
    # la gota: cúpula blanda que se aplasta un poco sobre la nieve
    gota = C.poly(curva([(44, 60), (45, 50), (49, 40), (56, 33), (64, 30.4), (72, 33), (79, 40), (83, 50), (84, 60), (74, 62.4), (54, 62.4)], 8))
    debajo = C.rgb.copy().astype(float)
    I = C.I_borde(gota, R=10, spec=0.3) * 0.55 + C.I_esfera(60, 40, 26, 28, spec=0.4, brillo=10) * 0.45
    col = C.color(np.clip(I, 0, 1), GELV, dither=0.35).astype(float)
    tr = gota & (C.dueno >= 0) & (C.yy > 50)                                         # abajo deja ver la nieve a través
    col[tr] = col[tr] * 0.7 + debajo[tr] * 0.3
    C.pieza(gota, col.astype(np.uint8), perfil=GELV[8])
    contacto(C, gota, pen, 2, 0.7)
    # el canto claro de la gelatina y el brillo en arco arriba a la izquierda
    canto = gota & ~ndimage.binary_erosion(gota, iterations=2) & (C.xx + C.yy < 112)
    C.rgb[canto & ~ndimage.binary_erosion(gota)] = rgb(GELV[1])
    arco = [(49.6, 50), (50.4, 44), (53.4, 38.6), (57.6, 35.2)]
    C.trazo(arco, "#ffffff", solo=gota)
    C.px([(61, 33.6), (62, 33.4)], "#ffffff")
    # dentro: burbujas que flotan y una sombra más densa abajo (la gelatina se posa)
    for x, y, r in ((74, 50, 1.6), (56, 54, 1.2), (70, 40, 1.0), (79, 56, 1.0), (50, 58, 0.8)):
        b = C.elipse(x, y, r, r)
        C.rgb[b & gota] = rgb(GELV[2]); C.px([(x - r * 0.4, y - r * 0.4)], "#ffffff")
    # el reflejo del suelo nevado en la panza de la gota
    C.tinte(gota & (C.yy > 58), "#e8f4ff", 0.25)
    # la cara de centinela miedosa: ojos grandes y redondos, iris pequeño de susto, mirándote
    for x0, s in ((57.6, 1), (70.8, -1)):
        ojo_dibujo(C, x0, 45.4, 5.0, 5.6, ["#f0fff0", "#b8f0b0", "#60c870", "#2e9a4a", "#186a30", "#0a3a18"], s,
                   ceno=0.04, inclina=-0.25, iris_t=0.62, pupila_t=0.9, mira=(-0.8, 0.0), pupila="#06200c",
                   blanco=("#ffffff", "#f4fff0", "#c4dcc0"), linea="#183a10", solo=gota, brillos=False)
        C.px([(x0 - 1.6, 44.2), (x0 - 1.0, 44.2)], "#ffffff")
        # cejas subidas por dentro: de susto
        C.trazo([(x0 - s * 3.6, 38.6), (x0 + s * 0.4, 37.8), (x0 + s * 3.2, 36.0)], GELV[8])
    # boquita temblona: una onda pequeña, abierta
    bo = C.poly(curva([(60.6, 53.6), (62.4, 52.6), (64.2, 53.4), (66.0, 52.6), (67.8, 53.6), (66.6, 55.4), (64.2, 55.6), (61.8, 55.4)], 4))
    pinta(C, bo, plano_color(C, "#1c3a12")); C.rgb[bo & ~np.roll(bo, 1, 0)] = rgb("#183a10")
    C.rgb[C.elipse(64.4, 55.0, 1.4, 0.7) & bo] = rgb("#e87a8a")
    # tiembla: rayitas de temblor a los lados y una gotita de sudor
    for d, x in ((-1, 41.0), (1, 87.0)):
        for j, (dy, L) in enumerate(((-6, 3.4), (0, 4.4), (6, 3.4))):
            xx = x + d * j * 0.0
            C.trazo([(xx + d * 0.8, 46 + dy - L / 2), (xx, 46 + dy), (xx + d * 0.8, 46 + dy + L / 2)], "#ffffff")
        C.trazo([(x + d * 3.0, 43), (x + d * 2.4, 46), (x + d * 3.0, 49)], "#d8f0ff")
    g = C.elipse(81.4, 37.6, 1.3, 1.8) | C.poly([(80.4, 37.0), (81.4, 34.0), (82.4, 37.0)])
    C.pieza(g, C.color(np.clip(C.I_esfera(81, 37, 1.6, 2.0, spec=0.6) * 0.8 + 0.3, 0, 1), BRUMA, dither=0), perfil=BRUMA[6])
    vigia_bruma(C)
    return C


GUIONES5["V_VIGIA_GEL"] = vigia_gel


# ---------------------------------------------------------------- 38 V_CANON_HIELO cañoncito de hielo (128x112), base C28
HIELO_E = tonos(["#ffffff", "#eefaff", "#c8ecff", "#96d2f4", "#64aee6", "#3e84cc", "#285ca0", "#1a3a70"], 10)


def bola_nieve(C, x, y, r, rs):
    """Una bola de nieve apretada: esfera blanca con sombra azul, grumos en el canto y algún cristal que brilla."""
    m = C.elipse(x, y, r, r * 0.96)
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:                                     # grumos en el canto
        if rs.rand() < 0.6: m |= C.elipse(x + math.cos(a) * r * 0.86, y + math.sin(a) * r * 0.86, r * 0.3, r * 0.28)
    C.pieza(m, C.color(np.clip(C.I_esfera(x - r * 0.3, y - r * 0.35, r * 1.25, r * 1.25, spec=0.3) * 0.85 + 0.2, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[6])
    for _ in range(3):
        a = rs.uniform(0, 2 * math.pi); d = rs.uniform(0, r * 0.6)
        C.px([(x + math.cos(a) * d, y + math.sin(a) * d)], NIEVE[4])
    C.px([(x - r * 0.4, y - r * 0.45)], "#ffffff")
    return m


def canon_hielo():
    """El Cañoncito de hierro de C28 tal cual (la misma forma, el mismo hierro, el mismo ojo de mirilla), helado: las
    sombras y los reflejos del hierro se enfrían hacia el azul, escarcha en plumitas en los cantos y alrededor de los
    remaches, nieve encima del tubo y de la culata, carámbanos colgando, la mecha helada y el ojo de hielo. En la boca
    asoma una bola de nieve y otra sale disparada hacia ti con su estela; la pila de balas es de bolas de nieve."""
    from hd2 import canon
    C = canon(); rs = np.random.RandomState(38); rnd = random.Random(38)
    cy = 58
    cuerpo = C.dueno >= 0
    # fuera lo que no es de hielo: la chispa de la mecha y el humo negro del último disparo
    for x, y in [(108, 16), (107, 15), (109, 15), (108, 14), (105, 12), (112, 13), (110, 9), (106, 15), (4, 44), (6, 40), (3, 36), (8, 34), (5, 31)]:
        C.dueno[y, x] = -1
    # el hierro se enfría: sombras hacia el azul marino, luces hacia el blanco azulado (el material sigue siendo hierro)
    cuerpo = C.dueno >= 0
    L = C.rgb.astype(float).mean(axis=2) / 255.0
    f_os = np.clip(0.45 - L, 0, 0.45) / 0.45 * 0.35; f_cl = np.clip(L - 0.5, 0, 0.5) / 0.5 * 0.35
    c = C.rgb.astype(float)
    c = c * (1 - f_os[..., None]) + np.array(rgb("#1a3a70"), float) * f_os[..., None]
    c = c * (1 - f_cl[..., None]) + np.array(rgb("#e8f8ff"), float) * f_cl[..., None]
    C.rgb[cuerpo] = c[cuerpo].astype(np.uint8)
    # el ojo: la lente ámbar se vuelve de hielo
    lente = C.elipse(97.5, 51, 5.2, 4.9)
    for a, b in (("#ffcf5a", "#f0fcff"), ("#ff9a2a", "#9adcff"), ("#c8501a", "#3e84cc"), ("#7a2810", "#1a3a70"), ("#fffbe8", "#ffffff")):
        sel = lente & np.all(np.abs(C.rgb.astype(int) - np.array(rgb(b if False else a))) < 40, axis=2)
        C.rgb[sel] = rgb(b)
    # la tubería: nieve encima, que se amontona y cuelga por los lados en lenguas
    r_x = lambda x: 21 + 6 * np.clip((x - 20) / 90, 0, 1)
    arriba = []
    for x in np.arange(26, 112, 3.0):
        top = cy - r_x(x) - (2.2 if 34 <= x <= 40 or 62 <= x <= 68 or 90 <= x <= 96 else 0)
        if x > 104: top = cy - math.sqrt(max(0, 1 - ((x - 106) / 14) ** 2)) * 27
        arriba.append((x, top - rs.uniform(3.0, 5.0)))
    abajo = []
    for k, (x, t) in enumerate(arriba[::-1]):
        base = t + rs.uniform(4.6, 5.8) + (rs.uniform(2.0, 4.4) if k % 3 == 0 else rs.uniform(0, 1.0))
        abajo.append((x, base))
    nv = C.poly(curva(arriba + abajo, 4))
    In = np.clip(C.I_borde(nv, R=2.5, spec=0.2) * 0.45 + 0.66 - np.clip((C.yy - 30) / 30, 0, 0.3), 0, 1)
    C.pieza(nv, C.color(In, NIEVE, dither=0.25), perfil=NIEVE[6])
    # escarcha: plumitas blancas que salen de los cantos de arriba de los aros y de los remaches
    escarcha = cuerpo & ~nv & (C.yy < cy + 6)
    ys, xs = np.where(escarcha & ~ndimage.binary_erosion(cuerpo, iterations=1) | (escarcha & (rs.rand(C.h, C.w) < 0.012)))
    for k in rs.choice(len(xs), min(len(xs), 70), replace=False):
        a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05); Lp = rnd.uniform(1.2, 2.8)
        C.trazo([(xs[k], ys[k]), (xs[k] + math.cos(a) * Lp, ys[k] + math.sin(a) * Lp)], "#f4fbff", solo=cuerpo)
    # una costra de escarcha moteada en la mitad de arriba del tubo
    costra = cuerpo & ~nv & (C.xx > 30) & (C.yy < cy - 4) & (ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.4) > 0.53)
    C.tinte(costra, "#dff4ff", 0.5)
    # carámbanos que cuelgan del tubo y de los aros
    for x, L_, W in ((46, 9, 2.2), (72, 10, 2.4), (79, 6, 1.8), (100, 8, 2.1), (37.4, 7, 2.0), (93.4, 6, 1.8)):
        ys_ = np.where(cuerpo[:, int(x)])[0]
        yb = ys_[ys_ < 92].max() if len(ys_[ys_ < 92]) else cy + 22
        carambano(C, x, yb - 0.5, L_, W)
    # escarcha en las rodillas y en los pies
    for x0, ytop, ybot in ((84, 74, 104), (104, 74, 104), (30, 72, 104), (56, 72, 104)):
        yk = ytop + (ybot - ytop) * 0.55
        nvk = C.elipse(x0 + 0.5, yk - 3.4, 4.6, 1.8) & cuerpo
        pinta(C, nvk, C.color(np.clip(0.9 - (C.yy - yk + 5) / 6, 0, 1), NIEVE, dither=0.2))
        nvp = C.elipse(x0 - 0.5, ybot - 6.0, 5.4, 1.4) & cuerpo
        pinta(C, nvp, C.color(np.clip(0.85 - (C.yy - ybot + 7) / 4, 0, 1), NIEVE, dither=0.2))
    # la mecha helada: con un gorrito de nieve en vez de chispa, y un carámbano
    bola_nieve(C, 108.4, 16.4, 2.2, rs)
    # la pila de balas: bolas de nieve
    for x, y, r in [(112, 104, 4.8), (121.6, 104, 4.6), (116.8, 96.4, 4.6)]:
        bola_nieve(C, x, y, r, rs)
    # la bola de nieve que asoma en la boca, y la que sale disparada hacia ti con su estela de polvo de nieve
    inte = C.elipse(19, cy, 6, 19)
    bn = C.elipse(18.6, cy + 3, 4.8, 6.8) & inte
    pinta(C, bn, C.color(np.clip(C.I_esfera(17, cy + 1.4, 5.4, 7.6, spec=0.2) * 0.8 + 0.1, 0, 1), NIEVE, dither=0.3))
    for (x, y, r) in ((9, 36, 1.6), (12.4, 40.4, 2.0), (6.0, 41.6, 1.4), (15.0, 35.0, 1.2)):
        bruma(C, [(x, y, r, r * 0.9)])
    bola_nieve(C, 6.4, 26.4, 5.2, rs)
    for x, y in ((14, 30), (12, 33), (17, 31), (10, 37)):
        C.px([(x, y)], "#ffffff")
    return C


GUIONES5["V_CANON_HIELO"] = canon_hielo


# ---------------------------------------------------------------- 35 B_CANGREJO cangrejo de roca (128x96)
CANG = tonos(["#e6dcbe", "#c4b896", "#a09676", "#7e765e", "#625c4c", "#48443e", "#322f34", "#201e26"], 11)
PATA_C = tonos(["#d8c8a4", "#b4a27e", "#8e7e60", "#6c5e48", "#4e4436", "#342c26", "#1e1a18"], 10)
PERCEBE = tonos(["#fffaf0", "#ece4d4", "#cfc4b0", "#a89c88", "#7c7264", "#524a44"], 8)
ALGA = tonos(["#b8d488", "#86a858", "#5c7e3c", "#3c5a2a", "#22361a"], 7)


def pata_cangrejo(C, base, rodilla, punta, f, r0=3.6):
    """Una pata de cangrejo de una pieza: muslo grueso hasta la rodilla, que sube, y la caña que baja afilándose hasta
    la uña en el suelo; con anillos en las juntas."""
    m, col = miembro(C, [(base, rodilla, r0, r0 * 0.85), (rodilla, punta, r0 * 0.85, 0.9)], PATA_C, f=f, spec=0.25)
    C.pieza(m, col, perfil=PATA_C[8])
    C.trazo([(rodilla[0] - 1.6, rodilla[1] + 1.0), (rodilla[0] + 1.6, rodilla[1] - 1.0)], PATA_C[7], solo=m)
    C.px([(rodilla[0] - 0.6, rodilla[1] - 1.6)], PATA_C[1])
    return m


def pinza(C, d, hombro, codo, palma, ang, f):
    """La pinza levantada: el brazo de dos tramos y la mano, una almeja de piedra gorda con el dedo fijo y el dedo
    que se abre, los dos con dientes romos, verrugas y la punta más clara."""
    m, col = miembro(C, [(hombro, codo, 4.4, 4.0), (codo, palma, 4.0, 4.6)], CANG, f=f * 0.9, spec=0.2)
    C.pieza(m, col, perfil=CANG[9])
    C.trazo([(codo[0] - 2, codo[1] + 2), (codo[0] + 2, codo[1] - 1)], CANG[8], solo=m)
    px_, py_ = palma
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (px_ + u * ca - v * sa, py_ + u * sa + v * ca)                   # u: hacia la punta, v: de lado
    mano = C.poly(curva([P(-8, -3.4), P(-2, -8.4), P(7, -8.4), P(11, -4.6), P(11, 3.6), P(5, 8.6), P(-4, 8.0), P(-9, 3.4)], 6))
    I = np.clip(C.I_borde(mano, R=5, spec=0.25) * 0.65 + C.I_esfera(px_ - 2, py_ - 3, 11, 10, spec=0.2) * 0.4, 0, 1)
    C.pieza(mano, C.color(np.clip(I * f, 0, 1), CANG, dither=0.35), perfil=CANG[9])
    # dedo fijo (abajo) y dedo móvil (arriba), con la boca de la pinza abierta entre los dos
    for v0, curv, Lg, gr in ((4.2, -1.0, 13, 3.8), (-4.6, 1.4, 14, 4.0)):
        pts = [P(7, v0 * 0.8), P(8 + Lg * 0.5, v0 * 1.45), P(8 + Lg, v0 * 0.75)]
        dm, T, D = _espina(C, pts, lambda t, gr=gr: gr * (1 - t) ** 0.8 + 0.5)
        Id = np.clip(C.I_borde(dm, R=2.4, spec=0.3) * 0.7 + 0.25 - T * 0.0, 0, 1)
        col = C.color(np.clip(Id * f, 0, 1), CANG, dither=0.25)
        claro = dm & (T > 0.6)
        col[claro] = C.color(np.clip(Id * f + 0.2, 0, 1), PERCEBE, dither=0.25)[claro]       # la punta, más clara
        C.pieza(dm, col, perfil=CANG[9])
        for t in (0.3, 0.55):                                                        # dientes romos por dentro
            q = P(8 + Lg * t, v0 * 1.3 - np.sign(v0) * 2.6)
            C.px([q], CANG[9])
    for u, v in ((0, -3), (4, 2), (-3, 2.6), (6, -4)):                                # verrugas de la pinza
        x, y = P(u, v)
        C.pieza(C.elipse(x, y, 1.2, 1.1), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.3, 1.2, spec=0.3) * f, CANG, dither=0), perfil=CANG[8])
    return mano


def percebes(C, x, y, rs, n=5, sobre=None):
    """Un racimo de percebes: conitos de placas claras, cada uno con su boca oscura arriba, los de atrás tapados por
    los de delante; con sombra en la roca donde se agarran."""
    pos = sorted([(x + rs.uniform(-5.6, 5.6), y + rs.uniform(-3.0, 3.0), rs.uniform(2.6, 3.6)) for _ in range(n)], key=lambda p: p[1])
    for px_, py_, r in pos:
        cono = C.poly(curva([(px_ - r, py_ + r * 0.5), (px_ - r * 0.6, py_ - r * 0.9), (px_ + r * 0.6, py_ - r * 0.9), (px_ + r, py_ + r * 0.5), (px_, py_ + r * 0.9)], 3))
        C.pieza(cono, C.color(np.clip(C.I_cil_v(px_ - r * 0.3, r * 1.2, spec=0.3) * 0.85 + 0.15, 0, 1), PERCEBE, dither=0.25), perfil=PERCEBE[7])
        C.trazo([(px_ - r * 0.2, py_ - r * 0.7), (px_ - r * 0.3, py_ + r * 0.5)], PERCEBE[4], solo=cono)    # juntas de las placas
        boca = C.elipse(px_, py_ - r * 0.72, r * 0.6, r * 0.32) & cono
        C.rgb[boca] = rgb("#2a2024"); C.rgb[boca & ~np.roll(boca, -1, 0)] = rgb(PERCEBE[2])
        if sobre is not None: contacto(C, cono, sobre, 1, 0.75)


def cangrejo():
    """Un cangrejo pegado al suelo con el caparazón de piedra: un peñasco ancho de roca con facetas, poros, aristas y
    desconchones, cargado de percebes y alguna alga; las pinzas en alto, de cabezota, y ocho patas abiertas que lo
    sujetan al suelo. Los ojos en sus pedúnculos, de párpado plano y ceño, y la boca apretada de no dar su brazo a
    torcer: mil olas le han golpeado la espalda y ahí sigue (caparazón)."""
    C = Comp(128, 96); rnd = random.Random(35); rs = np.random.RandomState(35)
    # las patas, detrás del caparazón: cuatro por lado, abiertas, de atrás (más oscuras) a delante
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        for j, (bx, by, kx, ky, tx, f) in enumerate(((22, 66, 36, 58, 44, 0.62), (24, 70, 42, 64, 52, 0.72), (26, 73, 44, 70, 56, 0.82), (24, 76, 38, 76, 48, 0.92))):
            ty = 93 - j * 0.4
            pata_cangrejo(C, (X(bx), by), (X(kx), ky - 2), (X(tx), ty), f * (1.0 if d < 0 else 0.86), r0=3.8 - j * 0.15)
    # el caparazón: un peñasco ancho y bajo
    cap = roca_g(C, [(24, 70), (26, 58), (34, 46), (48, 38), (64, 35.6), (80, 38), (94, 46), (102, 58), (104, 70), (92, 78), (64, 81), (36, 78)],
                 rnd, 8, 1.0, mordiscos=[(30, 50, 2.4), (99, 52, 2.0), (70, 36, 1.8)], grietas=3, ramp=CANG, R=10)
    # el canto de delante: un labio de piedra con los dientes del caparazón, en sombra por debajo
    for x in (38, 46, 54, 74, 82, 90):
        dnt = C.poly([(x - 2.6, 74.6), (x + 2.6, 74.8), (x, 79.2)]) & ~cap
        if dnt.any():
            C.pieza(dnt, C.color(np.clip(0.4 - (C.yy - 75) / 10, 0, 1), CANG, dither=0.2), perfil=CANG[9])
    # algas que cuelgan del canto y musgo de mar en las juntas
    for x0, y0 in ((32, 72), (88, 75), (44, 78)):
        for k in range(5):
            mechon(C, x0 + rnd.uniform(-3, 3), y0 + rnd.uniform(-1, 1), math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(2.4, 4.6), 1.2, ALGA, ALGA[6])
    for x0, y0 in ((44, 44), (84, 48)):
        for k in range(6):
            mechon(C, x0 + rnd.uniform(-3, 3), y0 + rnd.uniform(-1, 1), -math.pi / 2 + rnd.uniform(-0.8, 0.8), rnd.uniform(1.4, 2.6), 1.1, ALGA, ALGA[6])
    # los percebes, en racimos sobre el lomo (los que le pagan el alquiler)
    percebes(C, 46, 50, rs, 4, sobre=cap); percebes(C, 84, 52, rs, 4, sobre=cap); percebes(C, 64, 44, rs, 3, sobre=cap)
    # las pinzas en alto, de cabezota: delante del caparazón
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        f = 1.0 if d < 0 else 0.85
        ang = -math.pi / 2 - d * 0.55
        pinza(C, d, (X(26), 72), (X(44), 70), (X(50), 44), ang, f)
    # los ojos en sus pedúnculos: salen del canto de delante, entre las pinzas
    for d in (-1, 1):
        X = lambda v, d=d: 64 + d * v
        a, b = (X(7), 46), (X(11), 26)
        ped = C.capsula(a, b, 2.6, 2.0) & ~cap
        C.pieza(ped, C.color(C.I_cil(a, b, 2.6, spec=0.2), PATA_C, dither=0.25), perfil=PATA_C[8])
        C.trazo([(a[0] - 2.2, 33), (a[0] + 2.4, 32)], PATA_C[6], solo=ped)
        contacto(C, ped, cap, 2, 0.7)
    caras = []
    for d, s in ((-1, 1), (1, -1)):
        X = lambda v, d=d: 64 + d * v
        ex, ey = X(12.2), 21
        bola = C.elipse(ex, ey, 8.2, 7.6)
        C.pieza(bola, C.color(C.I_esfera(ex - 1.6, ey - 2, 8.4, 8.0, spec=0.3), PATA_C, dither=0.3), perfil=PATA_C[8])
        ojo_dibujo(C, ex, ey + 0.8, 6.8, 6.2, ["#fffbe0", "#ffe68a", "#f0c040", "#c88a20", "#865010", "#42260a"], s,
                   ceno=0.5, inclina=0.12, almendra=0.2, iris_t=0.92, pupila_t=0.8, mira=(-0.3, 0.4), pupila="#140a04",
                   blanco=("#ffffff", "#fff8ea", "#d4c4a8"), linea=TINTA, solo=bola)
        # el párpado de concha, plano y pesado, y la ceja de piedra que baja hacia el centro: cabezota
        ceja = C.poly(curva([(ex - s * 8.4, ey - 7.8), (ex + s * 1.0, ey - 6.8), (ex + s * 8.6, ey - 4.2), (ex + s * 8.0, ey - 1.8), (ex + s * 0.4, ey - 3.8), (ex - s * 8.0, ey - 4.8)], 4))
        C.pieza(ceja, C.color(np.clip(C.I_borde(ceja, R=1.6, spec=0.2) * 0.8 + 0.1, 0, 1), CANG, dither=0.2), perfil=CANG[9])
        C.rgb[ceja & ~np.roll(ceja, 1, 0)] = rgb(CANG[1])
    # la boca: apretada y torcida hacia abajo, con el labio de abajo adelantado y dos mandíbulas de piedra
    bo = C.poly(curva([(50, 71.6), (57, 68.8), (64, 68.4), (72, 69.4), (78, 72.0), (76, 73.6), (68, 71.4), (60, 71.6), (52, 73.6)], 4))
    pinta(C, bo, plano_color(C, "#1e1418"))
    lab = C.poly(curva([(53, 73.8), (62, 72.0), (70, 72.0), (76, 74.0), (72, 76.4), (64, 75.4), (56, 76.2)], 4)) & ~bo
    pinta(C, lab, C.color(np.clip(0.85 - (C.yy - 72) / 5, 0, 1), CANG, dither=0.2))
    C.rgb[lab & ~np.roll(lab, -1, 0)] = rgb(CANG[9])
    for x in (58.6, 69.4):                                                           # mandíbulas
        md = C.elipse(x, 68.6, 2.6, 1.6)
        C.pieza(md, C.color(C.I_esfera(x - 0.6, 68.0, 2.8, 1.8, spec=0.3), PATA_C, dither=0), perfil=PATA_C[8])
    # espuma de mar en el canto del caparazón (mil olas) y unas gotitas
    for x, y in ((28, 66), (30, 64), (100, 66), (98, 63), (102, 62)):
        C.px([(x, y)], "#ffffff")
    return C


GUIONES5["B_CANGREJO"] = cangrejo


# ---------------------------------------------------------------- 36 B_MIMO mimo de espejos (96x128)
ESPEJO = tonos(["#ffffff", "#eef4fc", "#d0dcf0", "#a8bad8", "#8094bc", "#606e98", "#454e74", "#2c3050", "#1a1c32"], 12)
CIELO_R = ["#f0d8ff", "#b8d0ff", "#80b8f0", "#f0c8e0", "#ffffff", "#a8e0f0"]                   # lo que reflejan los trozos
BOINA = tonos(["#5a5470", "#3e3a52", "#2a2638", "#1a1824", "#0e0c14"], 8)
GUANTE = tonos(["#ffffff", "#f2f0f6", "#d8d4e2", "#b0aac0", "#86809a"], 8)


def espejo(C, m, rs, n, I, seed=0):
    """Trozos de espejo sobre una pieza: cada trozo refleja algo distinto (cielo, lila, blanco) con su propio
    degradado y un destello en diagonal; las juntas entre trozos, oscuras, con el canto de arriba a la izquierda
    biselado de luz. I: el volumen de la pieza, para que los trozos sigan la forma."""
    ys, xs = np.where(m)
    if not len(xs): return
    S = np.array([(xs[k], ys[k]) for k in rs.choice(len(xs), n, replace=False)], float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    col = C.rgb.astype(float).copy()
    base = C.color(np.clip(I, 0, 1), ESPEJO, dither=0.25).astype(float)
    for k in range(n):
        c = (cel == k) & m
        if not c.any(): continue
        a = rs.uniform(0, math.pi); t = ((C.xx - S[k, 0]) * math.cos(a) + (C.yy - S[k, 1]) * math.sin(a)) / 9.0
        refl = np.array(rgb(CIELO_R[rs.randint(len(CIELO_R))]), float)
        f = np.clip(0.38 + 0.22 * np.sin(t * 2.2 + rs.uniform(0, 6)), 0.12, 0.62)
        mezcla = base * (1 - f[..., None]) + refl * f[..., None]
        brillo = np.clip(1 - np.abs(t - rs.uniform(-0.6, 0.6)) * 3.2, 0, 1) * rs.uniform(0.3, 0.75)
        mezcla = mezcla * (1 - brillo[..., None]) + 255 * brillo[..., None]
        col[c] = mezcla[c]
    C.rgb[m] = col[m].astype(np.uint8)
    junta = m & ((ds[..., 1] - ds[..., 0]) < 1.0) & ndimage.binary_erosion(m)
    C.rgb[junta] = rgb(ESPEJO[8])
    bisel = m & ~junta & (np.roll(junta, 1, 0) | np.roll(junta, 1, 1))
    C.rgb[bisel & (rs.rand(C.h, C.w) < 0.8)] = rgb("#ffffff")


def mimo():
    """Un mimo hecho de trozos de espejo que no para de posar: de pie, con una mano en la cadera y en la otra un
    espejito de mano en alto, en el que se mira, encantado de sí mismo. Boina, guantes blancos y zapatos negros; la
    cara, un espejo pulido con el maquillaje de mimo pintado encima (ojos entornados de admiración con pestañas,
    una ceja arriba y la sonrisita de «shhh»). Los trozos reflejan el cielo; destellos alrededor (presume)."""
    C = Comp(96, 128); rnd = random.Random(36); rs = np.random.RandomState(36)
    # las piernas: una recta y la otra cruzada por delante, de puntillas (pose)
    piernas = []
    for (a, b, c_, f) in (((50, 80), (54, 100), (55, 118), 0.82), ((40, 80), (44, 100), (50, 117), 1.0)):
        m, I = np.zeros((C.h, C.w), bool), np.zeros((C.h, C.w))
        for p, q, r0, r1 in ((a, b, 6.0, 4.8), (b, c_, 4.8, 3.6)):
            mm = C.capsula(p, q, r0, r1); Ii = C.I_cil(p, q, r0, spec=0.5)
            nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
        C.pieza(m, C.color(np.clip(I * f, 0, 1), ESPEJO, dither=0.25), perfil=ESPEJO[9])
        espejo(C, m, rs, 4, I * f)
        piernas.append(m)
    # los zapatos negros, con su brillo
    for x, y, f in ((56, 120.4, 0.8), (49, 120.6, 1.0)):
        z = C.poly(curva([(x - 6.4, y + 2.6), (x - 6, y - 1.4), (x - 1, y - 3.2), (x + 4, y - 2.0), (x + 6.4, y + 1.0), (x + 4, y + 3.2), (x - 4, y + 3.4)], 4))
        C.pieza(z, C.color(np.clip(C.I_esfera(x - 2, y - 2, 8, 5, spec=0.7) * f, 0, 1), BOINA, dither=0.2), perfil=BOINA[7])
    # el torso: de cintura estrecha, sacando pecho
    tor, It = union_I(C, [(45, 56, 14, 12), (45, 70, 11, 11), (45, 80, 11.4, 6)], spec=0.4)
    C.pieza(tor, C.color(It, ESPEJO, dither=0.25), perfil=ESPEJO[9])
    espejo(C, tor, rs, 9, It)
    # el cuello y la cabeza: un óvalo de espejo pulido, liso (la cara de mimo)
    cu = C.capsula((45, 44), (45, 38), 4.2)
    C.pieza(cu, C.color(C.I_cil((45, 44), (45, 38), 4.2, spec=0.5), ESPEJO, dither=0.2), perfil=ESPEJO[9])
    cab = C.poly(curva([(33, 28), (35, 18), (42, 12.6), (50, 13), (56, 19), (57.6, 28), (54, 37), (46, 41), (38, 38)], 8))
    Ic = C.I_esfera(42, 22, 16, 18, spec=0.6, brillo=10)
    C.pieza(cab, C.color(np.clip(Ic * 0.4 + 0.66, 0, 1), ESPEJO, dither=0.2), perfil=ESPEJO[9])
    C.trazo([(36.4, 30), (36.6, 24), (39, 18.4)], "#ffffff", solo=cab)                 # el reflejo de la cara pulida
    # el pañuelo rojo de mimo, anudado al cuello, con las puntas que caen sobre el pecho
    PAN = tonos(["#ff9a9a", "#e8504e", "#c0303a", "#8a1c2a", "#561020"], 8)
    pa = C.poly(curva([(37, 41.4), (45, 43.6), (53, 41.4), (54, 44.6), (46, 47.4), (36, 44.6)], 4))
    C.pieza(pa, C.color(np.clip(C.I_borde(pa, R=2, spec=0.2) * 0.8 + 0.2, 0, 1), PAN, dither=0.2), perfil=PAN[7])
    for pts in ([(45, 46), (42.4, 52.6), (46.4, 51.2)], [(46, 46), (49.6, 53.4), (51.0, 49.4)]):
        pu = C.poly(pts)
        C.pieza(pu, C.color(np.clip(C.I_borde(pu, R=1.5) * 0.7 + 0.15, 0, 1), PAN, dither=0.2), perfil=PAN[7])
    C.pieza(C.elipse(45.6, 45.6, 1.8, 1.6), C.color(C.I_esfera(45, 45, 1.8, 1.6, spec=0.3), PAN, dither=0), perfil=PAN[7])
    # la boina, ladeada, con su rabito
    bo = C.poly(curva([(31, 19), (36, 11.4), (46, 8.6), (56, 10.4), (62, 15.6), (58, 18.4), (46, 17.4), (36, 20.6)], 6))
    C.pieza(bo, C.color(np.clip(C.I_esfera(42, 10, 18, 9, spec=0.25), 0, 1), BOINA, dither=0.3), perfil=BOINA[7])
    C.trazo([(33, 19.4), (40, 17.2), (48, 16.8), (58, 17.4)], BOINA[1], solo=bo)
    C.trazo([(47, 8.6), (48, 6.0), (50, 5.2)], BOINA[3])
    # el brazo de la cadera: hombro, codo afuera y la mano enguantada apoyada en la cintura
    m, col = miembro(C, [((34, 50), (21, 63), 4.4, 3.8), ((21, 63), (34, 75), 3.8, 3.4)], ESPEJO, f=0.95, spec=0.5)
    C.pieza(m, col, perfil=ESPEJO[9])
    espejo(C, m, rs, 3, C.I_cil((34, 50), (21, 63), 4.4, spec=0.5) * 0.95)
    mano = C.elipse(35.6, 75.6, 4.0, 3.6)
    C.pieza(mano, C.color(C.I_esfera(34.6, 74.6, 4.2, 3.8, spec=0.3), GUANTE, dither=0.2), perfil=GUANTE[7])
    for y in (74.4, 76.8): C.trazo([(33.4, y), (37.6, y + 0.6)], GUANTE[5], solo=mano)        # los dedos, juntos
    C.pieza(C.capsula((31, 72.6), (29.6, 75), 1.6), C.color(C.I_cil((31, 72.6), (29.6, 75), 1.6, spec=0.2), GUANTE, dither=0), perfil=GUANTE[7])
    # el brazo del espejito: en alto, el codo hacia fuera
    m, col = miembro(C, [((56, 50), (70, 46), 4.4, 3.8), ((70, 46), (73, 32), 3.8, 3.4)], ESPEJO, f=0.85, spec=0.5)
    C.pieza(m, col, perfil=ESPEJO[9])
    espejo(C, m, rs, 3, C.I_cil((56, 50), (70, 46), 4.4, spec=0.5) * 0.85)
    # el espejito de mano: mango de plata, marco ovalado con volutas y el cristal donde se ve su propia cara
    C.pieza(C.elipse(73.4, 31.4, 3.8, 3.4), C.color(C.I_esfera(72.4, 30.4, 4.0, 3.6, spec=0.3), GUANTE, dither=0.2), perfil=GUANTE[7])   # palma
    mango = C.capsula((74.6, 34), (78.8, 20), 1.6, 1.3)
    C.pieza(mango, C.color(C.I_cil((74.6, 34), (78.8, 20), 1.6, spec=0.6), ESPEJO, dither=0), perfil=ESPEJO[9])
    marco = C.elipse(81.6, 12.6, 7.6, 9.0, rot=0.25)
    C.pieza(marco, C.color(np.clip(C.I_esfera(80, 10, 8, 10, spec=0.6), 0, 1), BOINA[:1] + ["#f8e8a8", "#e0c060", "#b08a30", "#7a5a18", "#4a3410"], dither=0.2), perfil="#3a2808")
    cris = C.elipse(81.8, 12.8, 5.6, 7.0, rot=0.25)
    pinta(C, cris, C.color(np.clip(0.9 - (C.yy - 6) / 18 + (80 - C.xx) / 30, 0, 1), ESPEJO, dither=0.2))
    C.trazo([(78.6, 12), (79.4, 8), (81.4, 6.4)], "#ffffff", solo=cris)
    for x in (80.6, 83.6): C.trazo([(x - 0.8, 12.2), (x, 11.6), (x + 0.8, 12.2)], TINTA, solo=cris)   # su reflejo, encantado
    C.trazo([(80.6, 15.2), (82.2, 16.0), (83.8, 15.0)], TINTA, solo=cris)
    # los dedos del guante cerrados sobre el mango, por delante
    for k, y in enumerate((30.0, 32.2, 34.2)):
        a, b = (71.0, y - 0.6), (76.4, y - 1.6)
        C.pieza(C.capsula(a, b, 1.4), C.color(C.I_cil(a, b, 1.4, spec=0.2), GUANTE, dither=0), perfil=GUANTE[7])
        C.px([(75.6, y - 2.6)], GUANTE[0])
    C.pieza(C.capsula((72.0, 28.4), (76.0, 27.4), 1.5), C.color(C.I_cil((72.0, 28.4), (76.0, 27.4), 1.5, spec=0.2), GUANTE, dither=0), perfil=GUANTE[7])
    # la cara de mimo, pintada sobre el espejo: ojos entornados de admiración que miran al espejito, con pestañas
    for x0, s in ((40.0, 1), (50.4, -1)):
        ojo_dibujo(C, x0, 25.6, 4.4, 4.2, ["#f4f0ff", "#c8b8f0", "#9078d8", "#6048b0", "#3a2878", "#1c1040"], s,
                   ceno=0.52, inclina=-0.08, mejilla=0.2, almendra=0.3, iris_t=1.0, pupila_t=0.7, mira=(1.4, -0.6), pupila="#120a24",
                   blanco=("#ffffff", "#f6f4fc", "#d0cce0"), linea=TINTA, solo=cab, brillos=False)
        C.px([(x0 + 0.4, 25.0)], "#ffffff")
        for j in range(3):                                                           # pestañas
            C.px([(x0 - s * (3.6 - j * 0.6) , 22.6 - j * 0.7 + (0 if s > 0 else 0))], TINTA)
    # las cejas: la izquierda arqueada en alto (se admira), la otra recta
    C.trazo(curva([(36.2, 19.6), (39.4, 17.4), (43.2, 18.4)], 4, cerrada=False), TINTA, solo=cab)
    C.trazo([(47.6, 20.0), (51.0, 19.6), (54.0, 20.4)], TINTA, solo=cab)
    # maquillaje: la lagrimita pintada de mimo bajo un ojo y los mofletes coloreados
    C.trazo([(51.6, 30.4), (51.4, 32.4)], TINTA, solo=cab); C.px([(51.4, 33.2)], TINTA)
    C.tinte(C.elipse(37.4, 30.6, 2.6, 1.6) & cab, "#ff9ab8", 0.45); C.tinte(C.elipse(53.6, 30.6, 2.2, 1.4) & cab, "#ff9ab8", 0.4)
    # la boca de «shhh»: sonrisita cerrada de suficiencia, pintada de oscuro, de lado
    bo2 = C.poly(curva([(42.4, 33.2), (45, 34.0), (48.4, 32.6), (49.0, 33.4), (45.4, 35.4), (42.8, 34.4)], 3))
    pinta(C, bo2, plano_color(C, "#3a1a3a")); C.px([(49.4, 32.4)], TINTA)
    # el aire de posar: destellos de espejo alrededor
    for x, y, L in ((14, 30, 3), (90, 40, 2), (20, 100, 2), (82, 84, 3), (66, 6, 2), (8, 60, 2)):
        estrella(C, x, y, L)
    return C


GUIONES5["B_MIMO"] = mimo


def ampliar_arriba(C, n):
    """Un lienzo n píxeles más alto con todo lo pintado bajado n píxeles (para lo que sobresale por arriba)."""
    N = Comp(C.w, C.h + n)
    N.rgb[n:] = C.rgb; N.dueno[n:] = C.dueno
    for m, perfil in C.piezas:
        mm = np.zeros((N.h, N.w), bool); mm[n:] = m; N.piezas.append((mm, perfil))
    return N


# ---------------------------------------------------------------- 42 V_CICLOPE_HONDA cíclope hondero (112x144), base B_CICLOPE
PIEL_T = tonos(["#f0bc8c", "#d0905e", "#aa6a46", "#804634", "#562a22", "#341614"], 10)   # tostado por el sol
PELO_O = tonos(["#a07850", "#7a5634", "#5a3c22", "#3e2814", "#24160a"], 8)
CANTO = tonos(["#e2dccc", "#bab2a0", "#928a7a", "#6e685e", "#4e4a46", "#34323a"], 8)


def ciclope_honda():
    """El Cíclope pastor de B_CICLOPE, su hermano: el mismo cuerpo, la misma túnica de pelaje, el cinturón y las
    sandalias, con la piel más tostada y el pelo más oscuro. En vez del cayado, el brazo en alto gira la honda: las
    cuerdas, la bolsa cargada de piedras y la estela del giro; la bolsa del cinto, llena de cantos, y un montón de
    piedras a los pies (te lanza cosas). La cara, de dibujo: un solo ojo grande, almendrado y entornado de puntería,
    la ceja gorda bajada y una sonrisa chulesca de «no fallo ni una»."""
    C = Comp(112, 128); rnd = random.Random(103); rs = np.random.RandomState(42)
    PH, PF = PIEL_T, PIEL_T[9]
    # ---- pelo greñudo por detrás de la cabeza: mechones
    for k in range(26):
        a = -math.pi / 2 + (k / 25 - 0.5) * 2.6
        x0, y0 = 56 + math.cos(a) * 17, 20 + math.sin(a) * 15
        mechon(C, x0, y0, a + math.pi * 0.1 * (1 if k % 2 else -1), 6 + (k % 3) * 2, 3, PELO_O, PELO_O[7])
    # ---- piernas: muslo, rodilla, gemelo y espinilla
    for x, f in ((44, 0.9), (68, 1.0)):
        m, I = union_I(C, [(x, 92, 9.5, 11), (x - 0.5, 104, 6.8, 5), (x + 0.6, 110, 7, 6.5), (x, 116, 5.4, 4.6)])
        C.pieza(m, C.color(np.clip(I * f, 0, 1), PH), perfil=PF)
        C.trazo([(x - 4, 103), (x - 2, 105), (x + 2, 105), (x + 4, 103)], PH[7], solo=m)          # pliegue de la rodilla
        C.trazo([(x - 3, 108), (x - 3, 116)], PH[2], solo=m)                                    # luz en la espinilla
        for k in range(5): C.px([(x - 5 + rnd.randint(0, 9), 92 + rnd.randint(0, 22))], PH[6])  # vello
    # ---- pies con sandalias: suela con grosor, cinco dedos con uña, tiras cruzadas y una vuelta al tobillo
    for x, f in ((44, 0.9), (68, 1.0)):
        suela = C.elipse(x, 124.5, 10, 2.8)
        C.pieza(suela, C.color(C.I_esfera(x, 123, 10, 2.8) * 0.8, CUERO), perfil=CUERO[5])
        C.trazo([(x - 9, 125), (x + 9, 125)], CUERO[0], solo=suela)
        pie = C.elipse(x, 121.5, 8.6, 3.8)
        C.pieza(pie, C.color(C.I_esfera(x - 1, 120.5, 8.6, 3.8, spec=0.1) * f, PH), perfil=PF)
        for k, dx in enumerate((-6.5, -3.4, -0.6, 2.2, 5)):                                    # dedos de los pies
            e = C.elipse(x + dx, 123.6, 1.6 if k else 2, 1.5)
            C.pieza(e, C.color(C.I_esfera(x + dx - 0.4, 123, 1.6 if k else 2, 1.5) * f, PH, dither=0), perfil=PF)
            C.px([(x + dx, 123)], "#f0d8c4")
        for a, b in [((x - 7, 118), (x + 6, 122)), ((x + 7, 118), (x - 6, 122))]:              # tiras cruzadas
            t = C.capsula(a, b, 1.1)
            C.pieza(t, C.color(C.I_cil(a, b, 1.1, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
        an = C.capsula((x - 6, 116), (x + 6, 116.6), 1.1)
        C.pieza(an, C.color(C.I_cil((x - 6, 116), (x + 6, 116.6), 1.1, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
        C.px([(x + 6, 117), (x + 7, 118), (x + 7, 119)], CUERO[1])                              # cabos del nudo
    # ---- brazos: bíceps, pliegue del codo y antebrazo que se estrecha hasta la muñeca
    # el brazo de la honda, en alto: de una pieza, el bíceps hinchado por el esfuerzo
    m, col = miembro(C, [((86, 52), (94, 36), 6.8, 5.4), ((94, 36), (97, 18), 5.2, 4.0)], PH, f=1.0)
    C.pieza(m, col, perfil=PF)
    bic = C.elipse(90.4, 44, 5.4, 7.4, rot=-0.45) & m
    pinta(C, bic, C.color(np.clip(C.I_esfera(88.6, 41.6, 6.4, 8.4, spec=0.15), 0, 1), PH))
    C.trazo([(92, 36.4), (96.6, 37.6)], PH[7], solo=m)                                           # el pliegue del codo
    for pts, f in ([(25, 56, 7, 10), (20, 70, 5.6, 5), (18, 79, 5.8, 7), (16, 87, 4.4, 3.6)], 0.92),:
        m, I = union_I(C, [tuple(p) for p in pts])
        C.pieza(m, C.color(np.clip(I * f, 0, 1), PH), perfil=PF)
        x1, y1 = pts[1][0], pts[1][1]
        C.trazo([(x1 - 3, y1), (x1 + 2, y1 + 1)], PH[7], solo=m)
        for k in range(4): C.px([(pts[2][0] - 3 + rnd.randint(0, 6), pts[2][1] - 4 + rnd.randint(0, 8))], PH[6])
    # ---- torso: pectorales, deltoides, trapecios, barriga; cada masa con su volumen
    tor_m, tor_I = union_I(C, [(44, 54, 15, 10.5), (68, 54, 15, 10.5), (56, 74, 24, 19), (30, 48, 8, 7.5), (82, 48, 8, 7.5),
                               (56, 44, 18, 7), (56, 88, 22, 10)])
    C.pieza(tor_m, C.color(np.clip(tor_I, 0, 1), PH), perfil=PF)
    C.trazo([(32, 60), (40, 64), (50, 63), (55, 60)], PH[7], solo=tor_m)                       # borde bajo del pectoral
    C.trazo([(80, 60), (72, 64), (62, 63), (57, 60)], PH[7], solo=tor_m)
    C.trazo([(56, 50), (56, 62)], PH[6], solo=tor_m)                                            # esternón
    C.trazo([(36, 47), (40, 45)], PH[1], solo=tor_m); C.trazo([(62, 46), (68, 45)], PH[1], solo=tor_m)   # luz en clavículas
    for y in (68, 71): C.trazo([(38, y), (42, y + 1)], PH[6], solo=tor_m)                       # costillas
    for k in range(26):                                                                           # vello del pecho
        x, y = 56 + rnd.gauss(0, 5), 56 + rnd.gauss(0, 4)
        if tor_m[int(y), int(x)]: C.px([(x, y), (x + 1, y + 1)], rnd.choice([PELAJE[3], PELAJE[4]]))
    # ---- túnica de pelaje cruzada: banda del hombro y falda, toda de mechones
    banda = C.capsula((86, 46), (40, 82), 8)
    falda = C.poly([(30, 80), (82, 80), (86, 104), (30, 104)])
    tun = (banda | falda) & ~C.elipse(30, 46, 6, 6)
    C.pieza(tun, C.color(C.I_borde(tun) * 0.7, PELAJE[2:], dither=0.4), perfil=PELAJE[7])        # fondo oscuro entre mechones
    for y in np.arange(106, 44, -3.2):                                                            # de abajo arriba: los de arriba tapan
        for x in np.arange(28, 90, 4.2):
            xx, yy = x + rnd.uniform(-1.4, 1.4) + (1.6 if int(y) % 2 else 0), y + rnd.uniform(-1, 1)
            if tun[min(127, int(yy + 3)), min(111, int(xx))] or (yy > 100 and falda[100, min(111, int(xx))]):
                mechon(C, xx, yy, math.pi / 2 + rnd.uniform(-0.35, 0.35), rnd.uniform(4.5, 7), rnd.uniform(2, 2.6), PELAJE, PELAJE[7])
    # ---- cinturón de cuero: banda curvada con grosor, puntadas, hebilla de bronce, cabo colgando y una bolsita
    cy_b = lambda x: 80 + 0.004 * (x - 56) ** 2
    cint = (np.abs(C.yy - cy_b(C.xx)) <= 3) & (C.xx >= 29) & (C.xx <= 83)
    t = np.clip((C.yy - cy_b(C.xx)) / 3, -1, 1)
    Ic = C._I(np.zeros_like(t), t, np.sqrt(1 - t * t), spec=0.35)
    C.pieza(cint, C.color(Ic, CUERO), perfil=CUERO[5])
    for x in range(31, 82, 2):
        C.px([(x, cy_b(x) - 2)], CUERO[0]); C.px([(x + 1, cy_b(x) + 2)], CUERO[0])
    BRONCE = tonos(["#fff0b8", "#e0b860", "#b08030", "#6a4a18", "#3a2408"], 7)
    marco = C.poly([(51, 76), (61, 76), (61, 84), (51, 84)]) & ~C.poly([(53.5, 78), (58.5, 78), (58.5, 82), (53.5, 82)])
    C.pieza(marco, C.color(C.I_borde(marco, spec=0.6), BRONCE, dither=0), perfil=BRONCE[6])
    C.pieza(C.poly([(53.5, 79.4), (58.5, 79.4), (58.5, 80.6), (53.5, 80.6)]), C.color(C.I_borde(C.poly([(53.5, 79.4), (58.5, 79.4), (58.5, 80.6), (53.5, 80.6)]), spec=0.5), BRONCE, dither=0))
    cabo = C.poly([(59, 82), (63, 82), (62.5, 92), (60.5, 93.5), (59, 92)])
    C.pieza(cabo, C.color(C.I_borde(cabo, spec=0.3), CUERO), perfil=CUERO[5])
    for y in (85, 88): C.px([(61, y)], CUERO[5])
    bolsa = C.elipse(36, 90, 5.4, 6)
    C.pieza(bolsa, C.color(C.I_esfera(35, 89, 5.4, 6, spec=0.25), CUERO), perfil=CUERO[5])
    solapa = C.poly([(31, 85), (41, 85), (40, 89), (36, 91), (32, 89)])
    C.pieza(solapa, C.color(C.I_borde(solapa, spec=0.3), CUERO), perfil=CUERO[5])
    C.trazo([(36, 83), (36, 85)], CUERO[4]); C.px([(36, 90)], BRONCE[1])
    for x, y in ((33.6, 84.6), (37.4, 84.0)):                                             # cantos que asoman de la bolsa
        C.pieza(C.elipse(x, y, 1.8, 1.5), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.9, 1.6, spec=0.3), CANTO, dither=0), perfil=CANTO[6])
    # ---- manos. La que cuelga: palma, cuatro dedos algo doblados, pulgar, nudillos y uñas
    palma = C.elipse(16, 91, 5.2, 4.6)
    C.pieza(palma, C.color(C.I_esfera(15, 90, 5.2, 4.6), PH), perfil=PF)
    dedos(C, [(12.5, 93), (15, 94), (17.5, 94), (20, 93)], [(12, 99), (14.6, 100.5), (17.6, 100.5), (20.4, 98.5)], 1.6, PH, PF)
    C.pieza(C.capsula((20.5, 89), (23, 94), 1.9), C.color(C.I_cil((20.5, 89), (23, 94), 1.9, spec=0.2), PH), perfil=PF)
    C.px([(23, 94)], "#e8c8b0")
    for x in (13, 15, 18, 20): C.px([(x, 93)], PH[1])
    # la mano en alto, por encima de la cabeza, cerrada sobre las cuerdas de la honda
    hx, hy = 97.0, 15.0
    C.pieza(C.elipse(hx, hy, 5.0, 5.2), C.color(C.I_esfera(hx - 1, hy - 1, 5.0, 5.2), PH), perfil=PF)
    for y in (12.4, 15.0, 17.6):                                                        # dedos cerrados por delante
        a2, b2 = (93.2, y), (100.6, y + 0.4)
        C.pieza(C.capsula(a2, b2, 1.6), C.color(C.I_cil(a2, b2, 1.6, spec=0.15), PH), perfil=PF)
        C.px([(100.2, round(y) - 1)], PH[1])
    C.pieza(C.capsula((93.6, 10.4), (99.2, 9.2), 1.7), C.color(C.I_cil((93.6, 10.4), (99.2, 9.2), 1.7, spec=0.15), PH), perfil=PF)
    # el montón de piedras a los pies, a la izquierda, y dos en la mano que cuelga
    for x, y, r in ((6, 124, 3.6), (13, 124.6, 3.4), (9.6, 119.4, 3.2), (3, 119.8, 2.4), (17.6, 120.6, 2.4)):
        C.pieza(C.elipse(x, y, r, r * 0.86), C.color(C.I_esfera(x - r * 0.3, y - r * 0.35, r * 1.2, r * 1.1, spec=0.25), CANTO, dither=0.25), perfil=CANTO[6])
        C.px([(x - r * 0.4, y - r * 0.4)], CANTO[0])
    # ---- cuello con sus tendones
    cu = C.capsula((56, 42), (56, 32), 11.5)
    C.pieza(cu, C.color(C.I_cil((56, 42), (56, 32), 11.5), PH), perfil=PF)
    C.trazo([(48, 34), (52, 44)], PH[6], solo=cu); C.trazo([(64, 34), (60, 44)], PH[6], solo=cu)
    C.trazo([(55, 39), (57, 39)], PH[5], solo=cu)                                                 # nuez
    # ---- orejas: hélice, concha en sombra y lóbulo
    for x, d in ((36.5, -1), (75.5, 1)):
        o = C.elipse(x, 24, 3.8, 6)
        C.pieza(o, C.color(C.I_esfera(x - 0.6, 23, 3.8, 6), PH), perfil=PF)
        C.pieza(C.elipse(x + d * 0.4, 24, 1.8, 3.6) & o, C.color(C.I_esfera(x, 25, 1.8, 3.6) * 0.55, PH, dither=0))
        C.trazo([(x - d * 2.6, 20), (x - d * 3, 24), (x - d * 2.4, 28)], PH[1], solo=o)
        C.px([(x, 29.5)], PH[3])
    # ---- cabeza: cráneo, frente baja, pómulos, mandíbula ancha y mentón; cada masa con su luz
    cab_m, cab_I = union_I(C, [(56, 18, 18, 16), (46, 30, 6.5, 5), (66, 30, 6.5, 5), (56, 36, 15.5, 9), (56, 42, 8, 4)], spec=0.1)
    C.pieza(cab_m, C.color(np.clip(cab_I, 0, 1), PH), perfil=PF)
    for x0 in (44, 68):                                                                           # brillo en el pómulo
        C.px([(x0 - 1, 29), (x0, 29)], PH[1])
    # ---- el ojo de dibujo, grande, almendrado y entornado de puntería (mira hacia delante, a ti)
    ex, ey = 56, 20.4
    C.oscurece(C.elipse(ex, ey + 0.6, 12.4, 8.6) & cab_m, 0.82)                                   # la cuenca, suave
    ojo_dibujo(C, ex, ey + 0.8, 10.6, 8.2, ["#fff8d0", "#ffe080", "#f0b030", "#c07418", "#7a4210", "#3a1e08"], 1,
               ceno=0.44, inclina=0.0, mejilla=0.22, almendra=0.45, iris_t=0.78, pupila_t=0.6, mira=(-0.6, 0.6), pupila="#120804",
               blanco=("#fffcf2", "#f6ead8", "#d0bca4"), linea=TINTA, solo=cab_m)
    # la ceja: un mechón gordo de pelo, bajado sobre el ojo (concentrado), más caído del lado de apuntar
    ceja = C.poly(curva([(41, 13.6), (48, 9.4), (56, 9.6), (64, 9.0), (71, 12.0), (70, 14.6), (63, 12.6), (56, 13.8), (49, 13.2), (43, 16.0)], 6))
    C.pieza(ceja, C.color(np.clip(C.I_borde(ceja, R=2, spec=0.2) * 0.8 + 0.1, 0, 1), PELO_O, dither=0.2), perfil=PELO_O[7])
    for x in range(44, 70, 3): C.trazo([(x, 11.6 + abs(x - 56) * 0.05), (x + 1.6, 10.2)], PELO_O[1], solo=ceja)
    # nariz de dibujo: una bola grande con su brillo
    nar = C.elipse(56, 31.2, 4.6, 3.6)
    C.pieza(nar, C.color(C.I_esfera(55, 30, 5, 4, spec=0.35), PH, dither=0.1), perfil=PF)
    C.px([(54.4, 29.6), (55.2, 29.6)], PH[0])
    # la boca: sonrisa chulesca de lado, abierta, con los dientes de arriba y la punta de la lengua (puntería)
    bo = C.poly(curva([(46, 37.6), (52, 38.8), (58, 38.6), (65, 36.2), (67.6, 34.6), (66, 39.4), (60, 42.8), (53, 42.6), (48, 40.4)], 6))
    pinta(C, bo, plano_color(C, "#3a1418"))
    di = C.poly(curva([(49, 38.4), (58, 39.0), (64.6, 36.6), (64.0, 38.6), (58, 40.8), (50, 40.0)], 4)) & bo
    pinta(C, di, plano_color(C, "#fffaf0")); C.rgb[di & ~np.roll(di, -1, 0)] = rgb("#c8b8a0")
    C.trazo([(56, 39), (56, 40.6)], "#c8b8a0", solo=di)
    le = C.elipse(51.2, 42.2, 2.6, 1.6)
    C.pieza(le, C.color(C.I_esfera(50.6, 41.6, 2.6, 1.6, spec=0.3), tonos(["#ffb0b0", "#e8707a", "#b84050", "#7a2030"], 5), dither=0), perfil="#5a1a24")
    C.trazo([(66.6, 34.2), (68.6, 33.0)], PH[7])                                                 # el hoyuelo de la comisura
    # barba corta de pastor, en mechones, por la mandíbula
    for k in range(18):
        a = math.pi * (0.12 + 0.76 * k / 17); x = 56 - math.cos(a) * 15.5; y = 34 + math.sin(a) * 9.6
        if cab_m[int(min(127, y)), int(x)]:
            mechon(C, x, y, math.pi / 2 + (56 - x) * 0.03, 3.4 + (k % 3), 1.5, PELO_O, PELO_O[7], solo=cab_m & ~bo & ~le)
    # la honda gira por encima de la cabeza: se amplía el lienzo por arriba para que quepa el giro
    C = ampliar_arriba(C, 16); hy += 16
    # la estela del giro es una elipse tumbada de trazos, más fuerte detrás de la bolsa
    gx, gy, grx, gry = 80.0, 9.0, 24.0, 5.0
    a0 = math.pi - 0.2                                                                             # la bolsa, a la izquierda del giro
    prev = None
    for k in range(56):
        t = a0 + 0.22 + k * 0.095
        x = gx + math.cos(t) * grx; y = gy + math.sin(t) * gry
        if prev is not None and k % 5 != 4:
            col = "#fff6e0" if k < 16 else ("#e0d4bc" if k < 34 else "#a89c88")
            for (u, v) in (prev, (x, y)):
                if 0 <= u < C.w and 0 <= v < C.h and C.dueno[int(v), int(u)] < 0: C.px([(u, v)], col)
        prev = (x, y)
    bx, by = gx + math.cos(a0) * grx, gy + math.sin(a0) * gry
    for dy in (-1.0, 1.0):                                                              # las dos cuerdas, tensas
        C.trazo([(hx - 2, hy - 4 + dy * 0.6), (bx + 3.4, by + dy * 0.8)], CUERO[1])
    C.trazo([(hx - 2, hy - 4), (bx + 3.4, by)], CUERO[3])
    bol = C.elipse(bx, by + 0.6, 5.8, 4.2, rot=-0.2)
    C.pieza(bol, C.color(C.I_esfera(bx - 1.2, by - 0.8, 6.0, 4.4, spec=0.3), CUERO), perfil=CUERO[5])
    for x, y in ((bx - 2.0, by - 1.4), (bx + 1.4, by - 1.8), (bx - 0.2, by - 2.8)):     # las piedras asoman de la bolsa
        C.pieza(C.elipse(x, y, 1.8, 1.6), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.9, 1.7, spec=0.3), CANTO, dither=0), perfil=CANTO[6])
    for x, y in ((bx + 2, by + 6.0), (bx + 5, by + 8.4), (bx - 1, by + 9.6)):            # «¡fiu!»: rayitas de velocidad
        C.trazo([(x, y), (x + 3.4, y + 0.6)], "#fff6e0")
    return C


GUIONES5["V_CICLOPE_HONDA"] = ciclope_honda
