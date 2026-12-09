# Los tres monstruos del tutorial y el bastón caído, a doble resolución, con las mismas herramientas que los
# villanos (ver docs/estilo.md). Son bichos sencillos y simpáticos, más pequeños que cualquier villano, y cada uno
# cuenta su altura de un vistazo (datos/tutorial.json):
#   TUT1 Trasgo del molinillo (Alto): trasgo gris y pillo que vuela con un gorro de molinillo de hojas;
#        TUT1_b es el mismo con las palas giradas (para animar el molinillo alternando los dos).
#   TUT2 Tocón gruñón (Medio): tocón de árbol con patitas y brazos de rama, plantado delante.
#   TUT3 Topito dormilón (Bajo): topito con gorro de dormir que asoma la cabeza de un agujero.
#   BASTON: el bastón del mago tirado en el suelo, con un brillo leve en la piedra.
#   HADA_ELEMENTOS: el hada que guía el tutorial, con sus dos posiciones de alas (_alaA abiertas, _alaB cerradas).
# Uso: herramientas/py src/personajes/hd/tutorial_hd.py [TUT1 TUT1_b TUT2 TUT3 BASTON HADA_ELEMENTOS]
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, union_I, mechon, miembro
from villanos_hd import ojo_dibujo, curva, guardar, MAD_M

PELU = tonos(["#ffeaf4", "#ffbcd8", "#f490bc", "#d86898", "#ac4678", "#782a58", "#4a1838"], 11)
ALA = tonos(["#f4fdff", "#b4ecfa", "#74c4f0", "#6c8ae4", "#6c56c0", "#46307e"], 10)
CORTEZA = tonos(["#d0b090", "#a8845e", "#806042", "#5c4430", "#3e2e22", "#261c16"], 10)
ANILLOS = tonos(["#f8e0ae", "#e4bc84", "#c4925e", "#96683e", "#64442a"], 8)
HOJA_V = tonos(["#d4f08c", "#9ccc54", "#68a03a", "#427026", "#264416"], 7)
MUSGO = tonos(["#c4e47c", "#8cb84a", "#5e8a34", "#3a5c24", "#223816"], 7)
TIERRA = tonos(["#b4926e", "#8a6a4c", "#644a36", "#443226", "#2a1e18", "#1a120e"], 9)
TOPO = tonos(["#a898aa", "#7c6e82", "#5a4e62", "#3e3446", "#28202e", "#18121c"], 10)
NARIZ = tonos(["#ffe0e8", "#ff9cb8", "#e06a8c", "#a8466a", "#6a2840"], 7)
GORRO_A = tonos(["#c8dcff", "#88a8f0", "#5a78cc", "#3c5494", "#24345e"], 8)
GORRO_B = tonos(["#ffffff", "#ece8f4", "#ccc4dc", "#9e94b2", "#6e6484"], 8)
PIEL_ROSA = tonos(["#ffe4ec", "#f8b8c8", "#dc8ca4", "#a85e78", "#6e3a4e"], 7)
UNA = tonos(["#fffaf0", "#e8dcc8", "#b8a890", "#7a6a58"], 5)


def pinta_en(C, m, col):
    C.rgb[m] = col[m] if col.ndim == 3 else col


# ---------------------------------------------------------------- TUT1 Trasgo del molinillo (80x64)
GRIS = tonos(["#eef0ea", "#c8ccc6", "#a2a8a6", "#7e8688", "#5e6670", "#434a56", "#2c303c"], 11)
OREJA_IN = tonos(["#f0d4d4", "#c8a0a6", "#9a7680", "#6c5260"], 6)
TUNICA = tonos(["#f0d08a", "#cc9e58", "#a0723a", "#784e28", "#52341c", "#32200f"], 10)
CUERO = tonos(["#d8a878", "#a87648", "#7c5030", "#56341e", "#341e10"], 8)
GORRO_R = tonos(["#ffd0a0", "#ff9a5a", "#e8623a", "#b83c2a", "#7c2420"], 8)
GORRO_Y = tonos(["#fff8d0", "#ffe27a", "#f4bc3a", "#c88a1e", "#8a5a14"], 8)
HOJA_M = tonos(["#e4f6a0", "#a8d860", "#6eaa3a", "#467a26", "#2a4c16"], 8)
OJO_T = ["#fff6c0", "#ffd860", "#f0a830", "#b8701c", "#7a420e", "#40200a"]


def helice(C, fase):
    """El molinillo: un palito con dos hojas de pala. fase 0, palas a los lados (de canto, largas); fase 1, giradas
    en diagonal (una por delante, abajo, y otra por detrás, arriba, más cortas)."""
    hx, hy = 40, 4
    if fase == 0: palas = [((-1, 0.10), 16, 1.0), ((1, -0.10), 16, 0.82)]
    else: palas = [((-0.62, 0.55), 10.5, 0.78), ((0.62, -0.48), 10.5, 1.0)]
    orden = sorted(palas, key=lambda p: -p[0][1])               # la de atrás (más arriba) primero
    for (dx, dy), L, luz in orden[::-1]:
        n = math.hypot(dx, dy); ux, uy = dx / n, dy / n; vx, vy = -uy, ux
        P = []
        for t in np.linspace(0, 1, 9):                         # hoja: estrecha en el palo, ancha y redonda en la punta
            w = 3.4 * math.sin(math.pi * min(1, 0.12 + t * 0.95)) ** 0.8 * (0.45 + 0.55 * t)
            P.append((hx + ux * (2 + t * L) + vx * w, hy + uy * (2 + t * L) + vy * w))
        for t in np.linspace(1, 0, 9)[1:]:
            w = 3.4 * math.sin(math.pi * min(1, 0.12 + t * 0.95)) ** 0.8 * (0.45 + 0.55 * t) * 0.8
            P.append((hx + ux * (2 + t * L) - vx * w, hy + uy * (2 + t * L) - vy * w))
        hj = C.poly(curva(P[::2], 4))
        I = np.clip(C.I_borde(hj, spec=0.25) * 0.75 * luz + 0.2, 0, 1)
        C.pieza(hj, C.color(I, HOJA_M, dither=0.3), perfil=HOJA_M[7])
        C.trazo([(hx + ux * 3, hy + uy * 3), (hx + ux * (L + 0.5), hy + uy * (L + 0.5) - 0.4)], HOJA_M[5], solo=hj)   # nervio
        C.trazo([(hx + ux * 4 + vx * 1.2, hy + uy * 4 + vy * 1.2 - 0.6), (hx + ux * (L - 2) + vx * 1.8, hy + uy * (L - 2) + vy * 1.8 - 0.6)], HOJA_M[1], solo=hj)
    # el palito y el botón del centro
    C.pieza(C.capsula((40, 11), (40, 5), 1.2), C.color(C.I_cil((40, 11), (40, 5), 1.2, spec=0.4), CUERO), perfil=CUERO[7])
    C.pieza(C.elipse(hx, hy, 2.2, 1.9), C.color(C.I_esfera(hx - 0.6, hy - 0.6, 2.2, 1.9, spec=0.7), GORRO_R, dither=0), perfil=GORRO_R[7])


def trasgo(fase=0):
    C = Comp(80, 64); cx = 40
    # piernas que cuelgan, flacas y algo sueltas, con zapatos de punta: nacen tapadas por la túnica
    for d, (rod, tob) in ((-1, ((35.6, 53.4), (35.2, 57.6))), (1, ((45.6, 52.6), (47.4, 56.8)))):
        m, col = miembro(C, [((cx + d * 3.4, 46), rod, 2.3, 1.9), (rod, tob, 1.9, 1.5)], GRIS, spec=0.12)
        C.pieza(m, col, perfil=GRIS[9])
        x, y = tob
        zap = C.poly(curva([(x - 2.4 * 1, y - 1.2), (x + 1.8, y - 1.4), (x + d * 4.4 + 0.6, y + 0.6), (x + d * 7.2, y - 1.6), (x + d * 6.4, y + 2.2),
                            (x + d * 1, y + 3.2), (x - d * 2.6, y + 2.0)], 4))
        C.pieza(zap, C.color(C.I_esfera(x - 1, y - 0.5, 6, 3.6, spec=0.35), CUERO, dither=0.2), perfil=CUERO[7])
        C.px([(x + d * 7.4, y - 2.2)], CUERO[2])
        C.trazo([(x - 1.6, y - 0.6), (x + 1.6, y - 0.8)], CUERO[6], solo=zap)                     # la boca del zapato
    # túnica de arpillera con el bajo en picos y un cinturón de cuerda
    tun = C.poly(curva([(cx - 4.6, 36.5), (cx + 4.6, 36.5), (cx + 8.2, 42), (cx + 10.6, 48.6), (cx + 8, 47.2), (cx + 6.4, 50.4), (cx + 3.4, 48.2),
                        (cx + 0.4, 50.8), (cx - 2.8, 48.2), (cx - 6, 50.4), (cx - 7.8, 47.2), (cx - 10.4, 48.6), (cx - 8.2, 42)], 5))
    It = np.clip(C.I_cil_v(cx - 1.5, 10, spec=0.08) * 0.8 + C.I_borde(tun) * 0.3, 0, 1)
    pl = np.sin((C.xx - cx) * 1.1) * 0.08 * np.clip((C.yy - 43) / 6, 0, 1)
    C.pieza(tun, C.color(np.clip(It + pl, 0, 1), TUNICA, dither=0.45), perfil=TUNICA[8])
    C.trazo([(cx - 5, 47.2), (cx - 4, 44.6)], TUNICA[6], solo=tun); C.trazo([(cx + 3.6, 47.6), (cx + 4.4, 44.4)], TUNICA[6], solo=tun)
    # un remiendo cosido
    rem = C.poly([(cx + 2.6, 39.6), (cx + 6.2, 39.2), (cx + 6.8, 42.8), (cx + 3.0, 43.2)])
    C.pieza(rem, C.color(np.clip(C.I_borde(rem) * 0.5 + 0.25, 0, 1), HOJA_M), perfil=HOJA_M[6])
    C.px([(cx + 2.8, 40.6), (cx + 2.8, 42.2), (cx + 4.4, 43.0), (cx + 6.4, 40.4)], "#f4ecd0")
    cin = tun & (np.abs(C.yy - (44.2 + 0.03 * (C.xx - cx) ** 2 * 0)) < 1.1)
    C.pieza(cin, C.color(C.I_cil_h(44.2, 1.1, spec=0.3), CUERO, dither=0), perfil=CUERO[7])
    for x in range(int(cx - 8), int(cx + 9), 2): C.px([(x, 43.6 + (x % 4 == 0))], CUERO[5])    # trenzado de la cuerda
    C.pieza(C.capsula((cx - 3.2, 45), (cx - 4.2, 49.4), 0.8), np.zeros((64, 80, 3), np.uint8) + np.array(rgb(CUERO[2]), np.uint8), perfil=CUERO[6])
    # brazos abiertos para equilibrarse: nacen tapados por los hombros de la túnica; manos de tres dedos
    for d in (-1, 1):
        hom, codo, mano = (cx + d * 5, 39.2), (cx + d * 11.4, 42.6), (cx + d * 16.6, 38.6)
        m, col = miembro(C, [(hom, codo, 2.1, 1.8), (codo, mano, 1.8, 1.6)], GRIS, spec=0.12)
        C.pieza(m, col, perfil=GRIS[9])
        C.pieza(C.elipse(mano[0], mano[1], 3.0, 2.7), C.color(C.I_esfera(mano[0] - 0.8, mano[1] - 0.8, 3.0, 2.7, spec=0.2), GRIS), perfil=GRIS[9])
        for a in (0.25, 0.85, 1.45):                                         # dedos abiertos hacia fuera y arriba
            p0 = (mano[0] + d * 1.2 * math.cos(a), mano[1] - 1.2 * math.sin(a)); p1 = (mano[0] + d * 4.4 * math.cos(a), mano[1] - 4.4 * math.sin(a))
            C.pieza(C.capsula(p0, p1, 1.05, 0.8), C.color(C.I_cil(p0, p1, 1.05, spec=0.2), GRIS), perfil=GRIS[9])
        manga = C.elipse(cx + d * 6.4, 39.6, 3.4, 3.0, rot=d * 0.5) & ~C.elipse(cx + d * 9.4, 41.6, 1.6, 1.6)
        C.pieza(manga, C.color(C.I_esfera(cx + d * 6.4 - 1, 38.8, 3.4, 3.0, spec=0.1), TUNICA, dither=0.3), perfil=TUNICA[8])
    # orejas largas en punta, hacia los lados y un poco arriba, detrás de la cabeza
    for d in (-1, 1):
        o = C.poly(curva([(cx + d * 9, 21.6), (cx + d * 17, 19.2), (cx + d * 26.6, 14.6), (cx + d * 22.6, 22.6), (cx + d * 15, 28.4), (cx + d * 9.4, 29.4)], 5))
        C.pieza(o, C.color(np.clip(C.I_borde(o, spec=0.1) * 0.7 + 0.2 - (0.08 if d > 0 else 0), 0, 1), GRIS, dither=0.3), perfil=GRIS[9])
        oi = C.poly(curva([(cx + d * 12, 23.4), (cx + d * 18, 21.2), (cx + d * 23.4, 17.4), (cx + d * 20.4, 22.4), (cx + d * 14.4, 26.4)], 4))
        C.pieza(oi, C.color(np.clip(C.I_borde(oi) * 0.5 + 0.15, 0, 1), OREJA_IN, dither=0.2), perfil=GRIS[8])
        C.px([(cx + d * 25.6, 15.4)], GRIS[0] if d < 0 else GRIS[3])
    # la cabeza: cráneo ancho, mofletes y mentón, en una sola forma; el cuello lo tapa el cuello de la túnica
    C.pieza(C.capsula((cx, 37), (cx, 32), 3.4), C.color(C.I_cil_v(cx, 3.4) * 0.75, GRIS), perfil=GRIS[9])
    cab, Ic = union_I(C, [(cx, 25, 12.6, 11.0), (cx - 6.4, 30.4, 6.4, 5.4), (cx + 6.4, 30.4, 6.4, 5.4), (cx, 33.4, 7.0, 4.8)], spec=0.12)
    C.pieza(cab, C.color(np.clip(Ic * 0.9 + 0.08, 0, 1), GRIS, dither=0.35), perfil=GRIS[9])
    cue = C.poly(curva([(cx - 5.4, 36.4), (cx, 35.0), (cx + 5.4, 36.4), (cx + 4.4, 38.6), (cx, 37.6), (cx - 4.4, 38.6)], 4))   # cuello vuelto
    C.pieza(cue, C.color(np.clip(C.I_borde(cue) * 0.6 + 0.3, 0, 1), TUNICA, dither=0.2), perfil=TUNICA[8])
    # el gorro: casquete de gajos rojo y amarillo, con el borde vuelto; encima, el molinillo
    gor = C.poly(curva([(cx - 12.8, 20.2), (cx - 11.8, 13.8), (cx - 6.6, 9.4), (cx, 8.2), (cx + 6.6, 9.4), (cx + 11.8, 13.8), (cx + 12.8, 20.2), (cx, 18.4)], 5))
    Ig = np.clip(C.I_esfera(cx - 2.4, 13, 14, 11, spec=0.25) * 0.85 + 0.1, 0, 1)
    gajo = (np.floor((C.xx - cx + 13.8 - 0.0) / 5.4 + 0 * C.yy) % 2) == 0
    C.pieza(gor, np.where(gajo[..., None], C.color(Ig, GORRO_R, dither=0.2), C.color(Ig, GORRO_Y, dither=0.2)), perfil=GORRO_R[7])
    vu = C.poly(curva([(cx - 13.4, 18.4), (cx - 6, 16.6), (cx, 16.4), (cx + 6, 16.6), (cx + 13.4, 18.4), (cx + 13, 21.6), (cx, 20.0), (cx - 13, 21.6)], 5))
    yb = np.clip((C.yy - 19.0) / 2.0, -1, 1)
    C.pieza(vu, C.color(C._I(np.zeros_like(yb) - 0.25 + (C.xx - cx) / 36, yb, np.sqrt(1 - yb * yb), spec=0.2), GORRO_Y), perfil=GORRO_Y[7])
    for x in range(int(cx - 11), int(cx + 12), 3): C.px([(x, 19.2 + 0.004 * (x - cx) ** 2)], GORRO_Y[4])     # punto del borde
    helice(C, fase)
    # la cara de pillo: un ojo de almendra que se ríe y mira de reojo, el otro guiñado; cejas gordas desparejas
    # (la del ojo abierto, levantada), narizota de punta, mofletes y una sonrisa torcida con un colmillito.
    ojo_dibujo(C, cx - 5.8, 27.4, 5.2, 5.4, OJO_T, 1, ceno=0.16, inclina=-0.2, almendra=0.4, giro=-0.1, mejilla=0.32,
               iris_t=1.1, mira=(1.2, 0.1), linea="#1e1a24", solo=cab)
    guino = np.zeros_like(cab)                                               # el guiño: arco grueso hacia arriba con pestaña
    for dy in (0, 0.9):
        guino |= C.capsula((cx + 2.4, 29.2 + dy), (cx + 5.2, 26.6 + dy), 0.75) | C.capsula((cx + 5.2, 26.6 + dy), (cx + 8.4, 26.8 + dy), 0.75) \
            | C.capsula((cx + 8.4, 26.8 + dy), (cx + 10.6, 29.0 + dy), 0.75)
    guino |= C.capsula((cx + 10.4, 28.6), (cx + 12.4, 27.4), 0.6)
    C.rgb[guino & cab] = rgb("#1e1a24")
    C.trazo([(cx + 4.0, 30.6), (cx + 9.2, 30.6)], GRIS[1], solo=cab)                     # el moflete subido, con luz
    CEJA = tonos(["#8a909a", "#5e6670", "#3c424e", "#262a34"], 6)
    for pts in ([(cx - 11.2, 22.4), (cx - 8.4, 19.6), (cx - 4.4, 19.2), (cx - 1.6, 21.0), (cx - 4.0, 21.4), (cx - 8.0, 21.4), (cx - 10.4, 23.4)],
                [(cx + 2.2, 23.8), (cx + 5.6, 22.4), (cx + 10.0, 22.8), (cx + 11.8, 24.2), (cx + 9.6, 24.6), (cx + 5.4, 24.4), (cx + 2.8, 25.2)]):
        cj = C.poly(curva(pts, 4)) & cab
        C.pieza(cj, C.color(np.clip(C.I_borde(cj, spec=0.2) * 0.6 + 0.2, 0, 1), CEJA, dither=0), perfil=CEJA[5])
    for x0 in (cx - 10.2, cx + 10.2):
        C.tinte(C.elipse(x0, 33.0, 3.0, 1.8) & cab, "#e0788a", 0.4)
    # la nariz: larga, que cae hacia un lado, con la punta redonda
    nz = C.capsula((cx + 0.2, 27.8), (cx + 2.4, 31.8), 1.9, 2.5)
    C.pieza(nz, C.color(np.clip(C.I_esfera(cx + 0.4, 29.8, 3.4, 4.2, spec=0.35) * 0.9 + 0.08, 0, 1), GRIS), perfil=GRIS[8])
    C.px([(cx + 1.2, 31.2)], GRIS[0])
    # la sonrisa torcida: sube más por el lado del guiño
    boca = C.poly(curva([(cx - 6.6, 33.8), (cx - 2, 34.6), (cx + 3, 34.2), (cx + 8.4, 31.4), (cx + 6.6, 36.0), (cx + 1.6, 38.0), (cx - 3.6, 37.2)], 5)) & cab
    C.rgb[boca] = rgb("#3a1426")
    C.rgb[boca & C.elipse(cx + 0.6, 37.8, 4.2, 2.0)] = rgb("#e06a86")
    dien = C.poly(curva([(cx - 4.6, 34.0), (cx - 1.6, 34.8), (cx - 3.0, 37.0)], 2)) | C.poly(curva([(cx + 4.2, 33.8), (cx + 7.0, 32.4), (cx + 6.0, 35.6)], 2))
    C.rgb[dien & boca] = rgb("#fffaf0"); C.rgb[dien & boca & (C.xx > cx + 5.6)] = rgb("#d8ccb4")
    C.trazo([(cx - 7.4, 33.2), (cx - 6.2, 34.2)], "#2c1a28", solo=cab); C.trazo([(cx + 8.6, 30.8), (cx + 9.4, 29.8)], "#2c1a28", solo=cab)
    return C


# ---------------------------------------------------------------- TUT2 Tocón gruñón (80x100)
def tocon():
    C = Comp(80, 100); rnd = random.Random(102)
    cx = 40
    # patitas de raíz, cortas y gordas, con tres dedos de raicilla
    for d in (-1, 1):
        a, b = (cx + d * 9, 80), (cx + d * 11, 92)
        C.pieza(C.capsula(a, b, 5.4, 4.6), C.color(C.I_cil(a, b, 5.4, spec=0.12) * 0.92, CORTEZA), perfil=CORTEZA[8])
        for k, ang in enumerate((-0.5, 0.0, 0.5)):
            p0 = (b[0] + d * 1 + ang * 4, b[1] + 1.5); p1 = (p0[0] + d * 3 + ang * 6, p0[1] + 4.5 - abs(ang) * 3)
            C.pieza(C.capsula(p0, p1, 2.4, 1.3), C.color(C.I_cil(p0, p1, 2.4, spec=0.15), CORTEZA), perfil=CORTEZA[8])
    # brazos de rama en jarras: nacen tapados por el tronco, codo afuera, la mano de nudo en la cadera
    for d in (-1, 1):
        hombro, codo, mano = (cx + d * 16, 52), (cx + d * 29, 58), (cx + d * 21, 70)
        m, col = miembro(C, [(hombro, codo, 3.6, 3.0), (codo, mano, 3.0, 2.6)], CORTEZA, spec=0.15)
        C.pieza(m, col, perfil=CORTEZA[8])
        C.trazo([(hombro[0] + d * 3, hombro[1] + 0.4), (codo[0] - d * 2, codo[1] - 1.6)], CORTEZA[2], solo=m)   # luz en la rama
        C.trazo([(codo[0] - d * 1, codo[1] + 2), (mano[0] + d * 2, mano[1] - 1)], CORTEZA[7], solo=m)
        # ramita que sale del codo con una hoja
        r0, r1 = (codo[0] + d * 1, codo[1] - 2), (codo[0] + d * 5, codo[1] - 8)
        C.pieza(C.capsula(r0, r1, 1.3, 0.8), C.color(C.I_cil(r0, r1, 1.3), CORTEZA), perfil=CORTEZA[8])
        if d == 1:
            hj = C.poly(curva([(r1[0], r1[1]), (r1[0] + 3, r1[1] - 4), (r1[0] + 7, r1[1] - 5), (r1[0] + 5, r1[1] - 1)], 5))
            C.pieza(hj, C.color(C.I_borde(hj, spec=0.2), HOJA_V, dither=0), perfil=HOJA_V[6])
            C.trazo([(r1[0] + 1, r1[1] - 1), (r1[0] + 6, r1[1] - 4)], HOJA_V[4], solo=hj)
        # la mano: un nudo redondo apoyado en la cadera, con tres deditos de raicilla
        C.pieza(C.elipse(mano[0], mano[1], 4.4, 4.0), C.color(C.I_esfera(mano[0] - 1, mano[1] - 1, 4.4, 4.0, spec=0.2), CORTEZA), perfil=CORTEZA[8])
    # el tronco: cilindro que se ensancha abajo, con la corteza en surcos verticales
    perfil = [(cx - 19, 28), (cx - 20, 50), (cx - 21, 70), (cx - 24, 82), (cx - 16, 85), (cx - 6, 83), (cx + 4, 86), (cx + 14, 84), (cx + 24, 83), (cx + 21, 70), (cx + 20, 50), (cx + 19, 28)]
    tronco = C.poly(curva(perfil, 6)) | C.elipse(cx, 28, 19, 6)
    I = C.I_cil_v(cx, 21, spec=0.1)
    ang = (C.xx - cx) / 21
    surco = np.sin(ang * 9 + 0.35 * np.sin(C.yy / 7.0) + 0.6) ** 2
    I = np.clip(I * 0.9 - (surco > 0.85) * 0.22 + (surco < 0.1) * 0.06, 0, 1)
    C.pieza(tronco, C.color(I, CORTEZA, dither=0.4), perfil=CORTEZA[9])
    # grietas cortas en la corteza y algo de musgo en la cara de sombra
    for _ in range(14):
        x = rnd.uniform(cx - 16, cx + 16); y = rnd.uniform(36, 80)
        C.trazo([(x, y), (x + rnd.uniform(-0.6, 0.6), y + rnd.uniform(3, 6))], CORTEZA[8], solo=tronco)
    for (x, y) in [(cx + 13, 82), (cx + 17, 81), (cx + 20, 80), (cx - 19, 81), (cx - 15, 83)]:   # musgo a ras del suelo
        mm = C.elipse(x, y, 2.6, 1.8) & tronco
        pinta_en(C, mm, C.color(C.I_esfera(x - 0.6, y - 0.8, 2.6, 1.8), MUSGO, dither=0))
    # la tapa cortada: anillos vistos desde un poco arriba, con la corteza de canto
    tapa = C.elipse(cx, 28, 17.4, 5.2)
    rr = np.hypot((C.xx - cx) / 17.4, (C.yy - 28.4) / 5.2)
    It = 0.75 - 0.15 * (C.xx - cx) / 17 + 0.12 * np.sin(rr * 18) - 0.2 * rr ** 4
    C.pieza(tapa, C.color(np.clip(It, 0, 1), ANILLOS, dither=0.3), perfil=ANILLOS[7])
    C.px([(cx - 1, 28), (cx, 28)], ANILLOS[6])
    for k in range(-6, 7, 3): C.px([(cx + k * 2.4, 28 + (k % 2) * 0.5)], ANILLOS[5])
    # un brote en lo alto, con dos hojitas: el pelo del tocón
    C.pieza(C.capsula((cx + 4, 28), (cx + 5, 19), 1.2, 1), C.color(C.I_cil((cx + 4, 28), (cx + 5, 19), 1.2), HOJA_V), perfil=HOJA_V[6])
    for dd, pts in ((-1, [(cx + 5, 20), (cx + 1, 15), (cx - 5, 14), (cx - 1, 19)]), (1, [(cx + 5, 19), (cx + 9, 13), (cx + 14, 13), (cx + 11, 18)])):
        hj = C.poly(curva(pts, 5))
        C.pieza(hj, C.color(C.I_borde(hj, spec=0.2) * (1.0 if dd < 0 else 0.85), HOJA_V, dither=0), perfil=HOJA_V[6])
        C.trazo([pts[0], ((pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2)], HOJA_V[4], solo=hj)
    # la cara de gruñón: cejas de corteza gordas que bajan al centro, ojos entornados bajo ellas y boca de nudo
    # torcida hacia abajo. Ojos verdes de hoja, párpado plano y caído: enfurruñado, no malvado.
    ojos = np.zeros_like(tronco)
    for x0, s in ((32.5, 1), (47.5, -1)):
        C.oscurece(C.elipse(x0, 48.5, 7.6, 6.6) & tronco, 0.78)                  # el ojo se hunde en la corteza
        ojos |= ojo_dibujo(C, x0, 49, 6.0, 6.0, ["#eeffc0", "#b4e070", "#74a83e", "#467424", "#264414", "#14260a"], s,
                           ceno=0.42, inclina=0.32, almendra=0.25, mejilla=0.12, iris_t=0.95, mira=(s * 0.4, 0.4), linea="#1e120c")
        ceja = C.poly(curva([(x0 + s * 6.4, 44.4), (x0 + s * 1, 40.4), (x0 - s * 5, 38.6), (x0 - s * 8.6, 40.6), (x0 - s * 6.6, 42.6), (x0 - s * 1, 42.8), (x0 + s * 4.6, 46.6)], 5))
        C.pieza(ceja, C.color(C.I_borde(ceja, spec=0.15) * 0.9 + 0.05, CORTEZA, dither=0.2), perfil=CORTEZA[8])
        C.pieza(ceja & (C.yy < 41.2 + (C.xx - x0) * s * 0.4), C.color(C.I_borde(ceja, spec=0.1), MUSGO, dither=0.3))   # musgo encima
    boca_ext = C.poly(curva([(28.4, 69), (32, 62.4), (40, 60.4), (48, 62.4), (51.6, 69), (47, 66.8), (40, 66.0), (33, 66.8)], 6))
    C.pieza(boca_ext, C.color(C.I_borde(boca_ext) * 0.5 + 0.15, ANILLOS), perfil=ANILLOS[7])   # labio de madera del nudo
    boca = C.poly(curva([(31, 67.4), (34, 63.6), (40, 62.4), (46, 63.6), (49, 67.4), (44.6, 66.2), (40, 66.0), (35.4, 66.2)], 6))
    C.rgb[boca] = rgb("#1c100a")
    for x0, x1 in ((33.8, 37.8), (42.2, 46.2)):                               # dos dientes de abajo, torcidos
        dt = C.poly([(x0, 66.6), (x1, 66.4), (x1 - 0.6, 62.8), (x0 + 1.0, 63.4)])
        C.pieza(dt, C.color(C.I_borde(dt, spec=0.3) * 0.6 + 0.4, tonos(["#fffaf0", "#eadcc0", "#b8a280", "#7a6448"], 5), dither=0))
    C.trazo([(27.6, 69.4), (29.4, 71.2)], CORTEZA[8]); C.trazo([(52.4, 69.4), (50.6, 71.2)], CORTEZA[8])
    # un nudito de nariz, redondo y simple
    C.pieza(C.elipse(40, 56, 2.6, 2.2), C.color(C.I_esfera(39.4, 55.4, 2.6, 2.2, spec=0.3), CORTEZA, dither=0), perfil=CORTEZA[8])
    return C


PIEDRA_A = tonos(["#f0e2c8", "#ccb898", "#a49078", "#7c6a5a", "#56483e", "#382e28"], 9)


def adoquin(C, x, y, w, h, inc=0.0):
    """Un adoquín visto un poco desde arriba: la cara de arriba clara, con las esquinas comidas, y el canto de delante
    en sombra. inc ladea la piedra (radianes): la cara se inclina y el canto se ve más por un lado."""
    ca, sa = math.cos(inc), math.sin(inc)
    T = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    cara = [T(-w, -h * 0.6), T(-w * 0.6, -h), T(w * 0.55, -h * 0.95), T(w, -h * 0.5), T(w * 0.95, h * 0.55), T(w * 0.5, h), T(-w * 0.6, h * 0.95), T(-w * 0.98, h * 0.5)]
    canto = [T(-w * 0.98, h * 0.3), T(w * 0.95, h * 0.3), T(w * 0.92, h + 2.4), T(w * 0.45, h + 3.0), T(-w * 0.55, h + 2.9), T(-w * 0.94, h + 2.2)]
    mc = C.poly(curva(canto, 3))
    C.pieza(mc, C.color(np.clip(0.38 - 0.12 * (C.xx - x) / w, 0, 1) + np.zeros_like(C.xx), PIEDRA_A, dither=0.4), perfil=PIEDRA_A[8])
    mt = C.poly(curva(cara, 3))
    It = np.clip(C.I_borde(mt, R=2.2, spec=0.15) * 0.45 + 0.42 - 0.1 * (C.xx - x) / w + 0.06 * np.sin(C.xx * 2.3 + C.yy * 1.7), 0, 1)
    C.pieza(mt, C.color(It, PIEDRA_A, dither=0.4), perfil=PIEDRA_A[7])
    C.px([T(-w * 0.5, -h * 0.5), T(-w * 0.2, -h * 0.7)], PIEDRA_A[0])                     # la arista con luz, a trozos
    C.px([T(w * 0.3, h * 0.2)], PIEDRA_A[5])                                              # un desconchón


# ---------------------------------------------------------------- TUT3 Topito dormilón (80x56)
def topito():
    C = Comp(80, 56); rnd = random.Random(103)
    cx = 40; hy = 43                                                         # centro del agujero
    # asoma entre los adoquines de la plaza: ha levantado unos cuantos al salir y hay tierra suelta alrededor
    mon = C.poly(curva([(5, 53), (11, 47.4), (20, 43.4), (30, 41.4), (40, 40.8), (50, 41.4), (60, 43.4), (69, 47.4), (75, 53), (60, 54.6), (40, 55), (20, 54.6)], 6))
    C.pieza(mon, C.color(np.clip(C.I_borde(mon, R=8, spec=0.05) * 0.8 + 0.1, 0, 1), TIERRA, dither=0.45), perfil=TIERRA[8])
    for _ in range(14):
        x, y = rnd.uniform(10, 70), rnd.uniform(46, 53)
        if not mon[int(y), int(x)]: continue
        r_ = rnd.uniform(1.0, 1.8)
        C.pieza(C.elipse(x, y, r_, r_ * 0.8) & mon, C.color(C.I_esfera(x - 0.4, y - 0.4, r_, r_ * 0.8, spec=0.1), TIERRA, dither=0), perfil=TIERRA[8])
    # adoquines de atrás, levantados contra el borde del agujero
    for (x, y, w, h, inc) in [(20.6, 41.6, 5.2, 2.2, -0.4), (59.4, 41.6, 5.2, 2.2, 0.4)]:
        adoquin(C, x, y, w, h, inc)
    # el agujero: oscuro y hondo
    hueco = C.elipse(cx, hy, 17, 5)
    th = np.clip((C.yy - (hy - 5)) / 10, 0, 1)
    C.pieza(hueco, C.color(0.35 - 0.3 * th, TIERRA, dither=0.3))
    # el cuerpo-cabeza: una bola de terciopelo que sale del agujero; el cuello se estrecha al entrar
    cuerpo = (C.elipse(cx, 31, 15.4, 13.6) | C.capsula((cx, hy + 2), (cx, 34), 12.2, 13.4)) & (C.yy < hy + 1.5)
    I = C.I_esfera(cx - 2, 29, 17, 15, spec=0.15) * 0.8 + C.I_borde(cuerpo) * 0.25
    I = I - np.clip((C.yy - hy + 7) / 8, 0, 1) * 0.35                         # se apaga al entrar en el agujero
    C.pieza(cuerpo, C.color(np.clip(I, 0, 1), TOPO, dither=0.4), perfil=TOPO[9])
    for k in range(36):                                                     # pelo corto de terciopelo, en el contorno
        a = rnd.uniform(math.pi * 0.9, math.pi * 2.1); x, y = cx + 14.6 * math.cos(a), 31 + 12.8 * math.sin(a)
        if cuerpo[int(y), int(x)]: C.px([(x, y)], TOPO[2] if x < cx else TOPO[6])
    # el labio de delante del agujero tapa la base del cuerpo
    labio = C.elipse(cx, hy + 3.4, 21, 5.4) & ~C.elipse(cx, hy, 17, 5) & (C.yy > hy - 1)
    C.pieza(labio, C.color(np.clip(C.I_borde(labio, R=3, spec=0.05) * 0.6 + 0.25 - (C.xx - cx) / 80, 0, 1), TIERRA, dither=0.5), perfil=TIERRA[3])
    # adoquines de delante: dos ladeados que ha empujado al salir y los de los lados todavía en su sitio
    for (x, y, w, h, inc) in [(8.4, 51.6, 5.6, 2.2, 0.0), (71.6, 51.6, 5.6, 2.2, 0.0), (20.4, 50.0, 5.4, 2.4, 0.32), (59.6, 50.0, 5.4, 2.4, -0.32),
                              (40, 52.6, 5.0, 1.8, 0.08)]:
        adoquin(C, x, y, w, h, inc)
    # las manitas rosas agarradas al borde: palma ancha y tres uñas que se clavan por encima del labio
    for d in (-1, 1):
        px_, py_ = cx + d * 13.5, hy + 0.6
        palma = C.elipse(px_, py_, 5.6, 3.4, rot=d * 0.2)
        C.pieza(palma, C.color(C.I_esfera(px_ - 1, py_ - 1, 5.6, 3.4, spec=0.2), PIEL_ROSA), perfil=PIEL_ROSA[6])
        for k in (-3.0, 0, 3.0):
            a = (px_ + k, py_ + 1.6); b = (px_ + k * 1.15 + d * 0.3, py_ + 4.6)
            C.pieza(C.capsula(a, b, 1.25, 0.5), C.color(C.I_cil(a, b, 1.25, spec=0.5), UNA, dither=0), perfil=UNA[4])
        for k in (-1.5, 1.5): C.px([(px_ + k, py_ - 1.4), (px_ + k, py_ - 0.4)], PIEL_ROSA[4])  # entre dedos
    # la cara: dormilón. Ojos grandes a medio cerrar, con el párpado pesado que cae hacia fuera; morro claro con una
    # nariz rosa redonda y una boquita de bostezo.
    for x0, s_ in ((cx - 6.6, 1), (cx + 6.6, -1)):
        ojo_dibujo(C, x0, 28.6, 5.2, 5.0, ["#fff0d8", "#e0b07c", "#a06a3e", "#683e22", "#3a2012", "#1c0e08"], s_,
                   ceno=0.56, inclina=-0.28, almendra=0.05, iris_t=1.1, mira=(0.0, 0.6), linea="#120c16", solo=cuerpo)
        C.trazo([(x0 - 4.0, 25.4), (x0 + 3.6, 25.6)], TOPO[1], solo=cuerpo)          # el párpado gordo, con luz
    MORRO = tonos(["#f0dce4", "#d0b4c0", "#a88a9c", "#7a6070", "#4e3a48"], 7)
    hocico = C.elipse(cx, 37.4, 7.6, 4.8)
    C.pieza(hocico, C.color(C.I_esfera(cx - 1.5, 36, 7.6, 4.8, spec=0.15), MORRO), perfil=MORRO[6])
    for x0 in (cx - 11, cx + 11):
        C.tinte(C.elipse(x0, 35.4, 2.8, 1.6) & cuerpo, "#ff8aac", 0.5)
    nariz = C.elipse(cx, 34.4, 3.4, 2.6)
    C.pieza(nariz, C.color(C.I_esfera(cx - 1, 33.6, 3.4, 2.6, spec=0.7, brillo=8), NARIZ, dither=0), perfil=NARIZ[6])
    boca = C.elipse(cx, 39.6, 1.7, 1.9)
    C.rgb[boca] = rgb("#3a1424"); C.rgb[boca & (C.yy > 40.2)] = rgb("#d86a8a")
    for d in (-1, 1):                                                       # bigotes
        for dy, dd in ((-0.6, -1.2), (1.2, 0.8)):
            C.trazo([(cx + d * 6.4, 37 + dy), (cx + d * 11.6, 37 + dy + dd)], "#e8d8e8", solo=cuerpo)
    # el gorro de dormir: tela de rayas que cae hacia un lado, con el borde vuelto y una borla
    cono = C.poly(curva([(cx - 12, 21.4), (cx - 9, 13), (cx - 1, 7.0), (cx + 10, 4.4), (cx + 20, 5.0), (cx + 27, 9.4), (cx + 24, 11.2),
                         (cx + 17, 9.6), (cx + 10, 11.6), (cx + 13, 18.0), (cx + 12.6, 21.4)], 5))
    Ic = np.clip(C.I_borde(cono, spec=0.1) * 0.5 + C.I_esfera(cx - 2, 10, 18, 14, spec=0.1) * 0.55, 0, 1)
    raya = (np.floor((C.xx * 0.8 + C.yy * 0.55) / 4.2) % 2) == 0
    col = np.where(raya[..., None], C.color(Ic, GORRO_A), C.color(Ic, GORRO_B))
    C.pieza(cono, col, perfil=GORRO_A[7])
    for pts in [[(cx - 4, 18), (cx - 1, 12)], [(cx + 5, 17), (cx + 7, 11)]]: C.trazo(pts, GORRO_A[5], solo=cono)   # arrugas
    vuelta = C.poly(curva([(cx - 14.4, 22.8), (cx - 8, 19.6), (cx, 19.0), (cx + 8, 19.6), (cx + 14.4, 22.8), (cx + 13.6, 25.6), (cx, 23.6), (cx - 13.6, 25.6)], 5))
    yb = np.clip((C.yy - 22.2) / 3.4, -1, 1)
    C.pieza(vuelta, C.color(C._I(np.zeros_like(yb) - 0.2 + (C.xx - cx) / 40, yb, np.sqrt(1 - yb * yb), spec=0.15), GORRO_B), perfil=GORRO_B[7])
    for x in range(int(cx - 12), int(cx + 13), 3): C.px([(x, 23.6 - 0.02 * (x - cx) ** 2 * -0.4)], GORRO_B[4])
    bx, by = cx + 28, 11
    borla = np.zeros_like(cono)
    for k in range(10):
        a = 2 * math.pi * k / 10; borla |= C.elipse(bx + 3.4 * math.cos(a), by + 3.2 * math.sin(a), 1.8, 1.8)
    borla |= C.elipse(bx, by, 3.6, 3.4)
    C.pieza(borla, C.color(C.I_esfera(bx - 1, by - 1, 5, 4.8, spec=0.1), GORRO_B), perfil=GORRO_B[7])
    for k in range(6): C.px([(bx + rnd.uniform(-3, 3), by + rnd.uniform(-3, 3))], GORRO_B[rnd.choice([0, 4])])
    return C


# ---------------------------------------------------------------- BASTON: el bastón del mago, caído (80x24)
def baston():
    C = Comp(80, 24)
    y0, y1 = 13.0, 12.4                      # el palo tumbado, casi recto: el pomo lo levanta un pelo
    a, b = (4, y0), (58, y1 + 0.6)
    palo = C.capsula(a, b, 2.6)
    C.pieza(palo, C.color(C.I_cil(a, b, 2.6, spec=0.3), MAD_M), perfil=MAD_M[7])
    yl = lambda x: y0 + (y1 + 0.6 - y0) * (x - 4) / 54
    rv = random.Random(104)
    for _ in range(9):                                                          # veta: rayas cortas a lo largo
        x = rv.uniform(8, 56); L = rv.uniform(3, 7); dy = rv.choice([-1.2, 0.2, 1.2])
        C.trazo([(x, yl(x) + dy), (x + L, yl(x + L) + dy)], MAD_M[5] if dy > -1 else MAD_M[2], solo=palo)
    for x in (20, 44):                                                          # los dos anillos del palo, como en MAGO
        C.pieza(C.elipse(x, yl(x), 1.8, 3.6), C.color(C.I_esfera(x - 0.4, yl(x) - 0.8, 1.8, 3.6, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
    # el pomo: el mismo de MAGO (madera retorcida con la piedra azul engastada), girado y tumbado
    T = lambda x, y: (56 + (28 - y), 12.4 + (x - 92))
    pomo = C.poly(curva([T(*p) for p in [(84, 28), (86, 19), (84, 11), (90, 7), (96, 10), (100, 20), (98, 28)]], 5))
    C.pieza(pomo, C.color(C.I_borde(pomo, spec=0.3), MAD_M), perfil=MAD_M[7])
    for pts in [[(86, 12), (90, 18), (94, 24)], [(92, 9), (96, 16)], [(88, 22), (92, 27)]]:
        C.trazo([T(*p) for p in pts], MAD_M[6], solo=pomo); C.trazo([T(p[0] - 1, p[1]) for p in pts], MAD_M[1], solo=pomo)
    gx, gy = T(92, 16)
    piedra = C.elipse(gx, gy, 3.6, 3.2)
    C.pieza(piedra, C.color(C.I_esfera(gx - 0.9, gy - 0.9, 3.6, 3.2, spec=0.8), tonos(["#f0fbff", "#9bdcff", "#3a8ad0", "#1e4f8c"], 6), dither=0), perfil="#14284a")
    C.px([(gx - 1.2, gy - 1.2)], "#ffffff")
    return C


def baston_png():
    """El bastón con su brillo: un halo azul suave alrededor de la piedra, a lo largo del palo, y tres destellos."""
    img = np.array(baston().png()).astype(float)
    h, w = img.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] + 0.5
    sil = img[..., 3] > 0
    d = ndimage.distance_transform_edt(~sil)
    gx, gy = 68, 12.4
    halo = np.clip(1 - np.hypot((xx - gx) / 1.25, yy - gy) / 13, 0, 1) * np.clip(1 - (d - 1) / 3.5, 0, 1)
    out = img.copy()
    tablero = ((xx.astype(int) + yy.astype(int)) % 2) == 0
    for umbral, color, alfa, trama in ((0.12, "#9bdcff", 130, True), (0.5, "#cfefff", 150, False)):   # luz tramada fuera, lisa dentro
        zona = ~sil & (halo > umbral) & (tablero | (not trama))
        out[zona, :3] = np.array(rgb(color)); out[zona, 3] = alfa
    # destellos en cruz alrededor de la piedra
    for (x, y, r) in [(75, 2, 2), (59, 2, 1), (78, 21, 1)]:
        for k in range(-r, r + 1):
            for (px_, py_) in ((x + k, y), (x, y + k)):
                if 0 <= px_ < w and 0 <= py_ < h and not sil[py_, px_]:
                    out[py_, px_, :3] = rgb("#ffffff" if k == 0 else "#bfeaff"); out[py_, px_, 3] = 255 if k == 0 else 200
    return Image.fromarray(out.astype(np.uint8), "RGBA")


# ---------------------------------------------------------------- HADA_ELEMENTOS, la que guía el tutorial (128x120)
# El mismo diseño que a 1x (assets/sprites/1x/HADA_ELEMENTOS*.png): melena blanca, diadema de oro con las cuatro
# gemas, vestido blanco con el bajo en los cuatro colores de elemento, cinturón de oro, un brazo abajo y el otro
# subiendo la varita con su estrella, pies descalzos que cuelgan y alas de libélula azul pálido (dos posiciones).
PIEL_H = tonos(["#fff0e0", "#fbd8bc", "#f0bc98", "#d89876", "#b06e58", "#7a4438"], 10)
PELO_H = tonos(["#ffffff", "#f0eef8", "#d4d0e6", "#aca6c8", "#837ca4", "#5a5478"], 10)
VEST = tonos(["#ffffff", "#eef2fa", "#d0daec", "#a8b6d4", "#7c8ab0", "#566088"], 10)
ALA_H = tonos(["#ffffff", "#e8f8ff", "#c4e8fa", "#96d0f0", "#68aee0", "#4280c0"], 9)
ORO_H = tonos(["#fffbd0", "#ffe680", "#f4bc30", "#c88a18", "#8a5410"], 7)
ELEM_H = [tonos(["#ffd08a", "#ff9a40", "#e8601e", "#a83a14"], 6), tonos(["#c4ecff", "#6cc0f0", "#2e88d0", "#1a5296"], 6),
          tonos(["#e8c890", "#b88a54", "#8a5e32", "#5a3a1c"], 6), tonos(["#f4fffa", "#c8f4e4", "#90d8c0", "#5aa890"], 6)]
HX, HY = 64, 46                                     # donde nacen las alas (la espalda)


def hada_alas(abiertas):
    C = Comp(128, 120)
    for d in (-1, 1):
        for sup in (False, True):                    # primero la de abajo, encima la grande
            if abiertas: ang = math.radians(-60 if sup else 26)
            else: ang = math.radians(-30 if sup else 44)
            L = (46 if sup else 31) * (1 if abiertas else 0.9); A = 15 if sup else 10.5
            ca, sa = math.cos(ang) * d, math.sin(ang)
            base = (HX + d * 4, HY)
            pts = []
            for k in range(13):                      # lágrima: estrecha en la base y redonda en la punta
                t = k / 12; w = A * math.sin(math.pi * t) ** 0.6 * (0.5 + 0.5 * t)
                pts.append((t * L, w))
            pts += [(L * t, -A * math.sin(math.pi * t) ** 0.6 * (0.5 + 0.5 * t)) for t in np.linspace(1, 0, 13)][1:]
            P = [(base[0] + u * ca - v * sa * d, base[1] + u * sa + v * ca * 1.0) for u, v in pts]
            m = C.poly(curva(P[::2], 4))
            u = (C.xx - base[0]) * ca + (C.yy - base[1]) * sa
            I = np.clip(0.95 - 0.35 * np.clip(u / L, 0, 1) + (C.I_borde(m) - 0.5) * 0.3 - (0.08 if not sup else 0), 0, 1)
            C.pieza(m, C.color(I, ALA_H, dither=0.35), perfil=ALA_H[8])
            orla = m & ~ndimage.binary_erosion(m, iterations=2)
            C.rgb[orla] = (C.rgb[orla] * 0.6 + np.array(rgb(ALA_H[5])) * 0.4).astype(np.uint8)
            for desv in (-0.22, 0.0, 0.22):          # nervios desde la base
                fin = (base[0] + L * 0.88 * math.cos(ang + desv) * d, base[1] + L * 0.88 * math.sin(ang + desv))
                mid = ((base[0] + fin[0]) / 2, (base[1] + fin[1]) / 2 + 1)
                C.trazo(curva([base, mid, fin], 4, cerrada=False), ALA_H[5], solo=m)
            tip = (base[0] + L * 0.66 * ca, base[1] + L * 0.66 * sa - 2)
            C.px([tip, (tip[0] + d, tip[1] - 1), (tip[0] - d, tip[1] + 1)], "#ffffff")
    return C


def hada():
    C = Comp(128, 120); rnd = random.Random(105)
    cx = 64
    # melena larga por detrás, que cae hasta la cintura en mechones
    pelo = C.poly(curva([(cx - 12, 15), (cx, 9), (cx + 12, 15), (cx + 17, 34), (cx + 18, 58), (cx + 13, 54), (cx + 9, 64), (cx + 5, 48),
                         (cx - 5, 48), (cx - 9, 64), (cx - 13, 54), (cx - 18, 58), (cx - 17, 34)], 5))
    C.pieza(pelo, C.color(np.clip(C.I_borde(pelo, spec=0.15) * 0.5 + C.I_esfera(cx - 3, 30, 20, 30, spec=0.1) * 0.5, 0, 1), PELO_H), perfil=PELO_H[8])
    for k in range(12):
        x = cx - 16 + k * 2.9; L = 18 + 10 * abs(math.sin(k * 1.3))
        mechon(C, x, 36, math.pi / 2 + (x - cx) * 0.012, L, 2.0, PELO_H, PELO_H[7], solo=pelo)
    # pies descalzos que cuelgan bajo el vestido (los tapa el bajo)
    for d in (-1, 1):
        a, b = (cx + d * 6, 88), (cx + d * 6.6, 98)
        C.pieza(C.capsula(a, b, 3.4, 3.0), C.color(C.I_cil(a, b, 3.4, spec=0.15), PIEL_H), perfil=PIEL_H[8])
        pie = C.elipse(cx + d * 6.8, 100, 3.6, 3.0)
        C.pieza(pie, C.color(C.I_esfera(cx + d * 6.8 - 1, 99, 3.6, 3.0, spec=0.2), PIEL_H), perfil=PIEL_H[8])
        C.px([(cx + d * 6.8 + k, 102.4) for k in (-1.6, 0, 1.6)], PIEL_H[6])
    # el brazo de abajo (a la izquierda del dibujo): nace del hombro tapado por el vestido, mano abierta
    m, col = miembro(C, [((cx - 9, 48), (cx - 17, 58), 3.4, 3.0), ((cx - 17, 58), (cx - 23, 64), 3.0, 2.6)], PIEL_H, spec=0.15)
    C.pieza(m, col, perfil=PIEL_H[8])
    mano = C.elipse(cx - 24.6, 65.6, 3.4, 3.0, rot=0.6)
    C.pieza(mano, C.color(C.I_esfera(cx - 25.6, 64.6, 3.4, 3.0, spec=0.2), PIEL_H), perfil=PIEL_H[8])
    for k, (dx, dy) in enumerate(((-2.4, 3.4), (-0.6, 4.0), (1.0, 3.6))):
        a = (cx - 24.6 + dx * 0.5, 66.6); b = (cx - 24.6 + dx, 66.6 + dy)
        C.pieza(C.capsula(a, b, 1.1, 0.9), C.color(C.I_cil(a, b, 1.1), PIEL_H), perfil=PIEL_H[8])
    # el vestido: corpiño y falda larga acampanada con pliegues
    falda = C.poly(curva([(cx - 7, 50), (cx + 7, 50), (cx + 12, 58), (cx + 18, 70), (cx + 22.6, 84), (cx + 23.4, 92.4), (cx + 12, 94.4), (cx, 93), (cx - 12, 94.4), (cx - 23.4, 92.4), (cx - 22.6, 84), (cx - 18, 70), (cx - 12, 58)], 5))
    base = C.I_borde(falda) * 0.5 + C.I_cil_v(cx - 2, 22) * 0.5
    ang = 2 * math.pi * (C.xx - cx) / (9 + (C.yy - 46) * 0.08)
    I = np.clip(base * 0.6 + 0.35 + np.sin(ang) * 0.12 * np.clip((C.yy - 58) / 20, 0, 1) - 0.1 * (C.yy - 46) / 46, 0, 1)
    C.pieza(falda, C.color(I, VEST, dither=0.3), perfil=VEST[8])
    corp = C.poly(curva([(cx - 10, 35), (cx - 4, 33.4), (cx + 4, 33.4), (cx + 10, 35), (cx + 8.4, 44), (cx + 6.4, 54), (cx - 6.4, 54), (cx - 8.4, 44)], 4))
    C.pieza(corp, C.color(np.clip(C.I_cil_v(cx - 2, 11, spec=0.1) * 0.8 + 0.18, 0, 1), VEST, dither=0.25), perfil=VEST[8])
    # el bajo en cuatro paños de color, uno por elemento, con una orla de oro encima
    bajo = falda & (C.yy > 81 + 1.2 * np.sin((C.xx - cx) / 3.2))
    for k, ramp in enumerate(ELEM_H):
        x0 = cx - 23 + k * 11.5
        paño = bajo & (C.xx >= x0) & (C.xx < x0 + 11.5)
        Ip = np.clip(I[paño] * 0.8 + 0.12, 0, 1)
        tmp = C.color(np.clip(I * 0.8 + 0.12, 0, 1), ramp, dither=0.3)
        C.rgb[paño] = tmp[paño]
        C.px([(x0 + 0.5, y) for y in range(82, 93)], ramp[5] if k else ramp[4])   # costura entre paños
    orla = falda & ~bajo & np.roll(bajo, -1, axis=0)
    C.rgb[orla] = rgb(ORO_H[2]); C.rgb[np.roll(orla, -1, axis=0) & falda & ~bajo] = rgb(ORO_H[1])
    # el cinturón de oro con una gema
    cint = corp & (np.abs(C.yy - (53 - 0.0 * (C.xx - cx))) < 1.6) | (falda & (np.abs(C.yy - 53) < 1.6) & (np.abs(C.xx - cx) < 8))
    C.pieza(cint, C.color(C.I_cil_h(53, 1.6, spec=0.6), ORO_H, dither=0), perfil=ORO_H[6])
    C.pieza(C.elipse(cx, 53, 2.4, 2.2), C.color(C.I_esfera(cx - 0.6, 52.4, 2.4, 2.2, spec=0.8), tonos(["#fff0f8", "#ff9ac8", "#d04a8a", "#7a2050"], 5), dither=0), perfil="#5a1438")
    # el brazo que sube la varita: nace del hombro, mano cerrada alrededor del palo
    m, col = miembro(C, [((cx + 9, 40), (cx + 18, 32), 3.4, 3.0), ((cx + 18, 32), (cx + 23, 22), 3.0, 2.6)], PIEL_H, spec=0.15)
    C.pieza(m, col, perfil=PIEL_H[8])
    for (x, y) in [(cx + 4, 37), (cx + 8, 35)]: pass
    # manguita abullonada en los hombros
    for d in (-1, 1):
        mg = C.elipse(cx + d * 10, 37, 5.2, 4.2, rot=d * 0.4)
        C.pieza(mg, C.color(C.I_esfera(cx + d * 10 - 1, 36, 5.2, 4.2, spec=0.15), VEST), perfil=VEST[8])
        C.trazo([(cx + d * 8, 35), (cx + d * 11, 39)], VEST[5], solo=mg)
    # la varita: palo de oro con la estrella, agarrado
    hx, hy = cx + 24, 19
    C.pieza(C.elipse(hx, hy, 3.2, 3.2), C.color(C.I_esfera(hx - 1, hy - 1, 3.2, 3.2, spec=0.2), PIEL_H), perfil=PIEL_H[8])   # palma
    a, b = (hx - 3, hy + 6), (hx + 7, hy - 14)
    C.pieza(C.capsula(a, b, 1.3), C.color(C.I_cil(a, b, 1.3, spec=0.6), ORO_H, dither=0), perfil=ORO_H[6])
    for k, t in enumerate((0.0, 1.0, 2.0)):                                   # dedos cerrados por delante del palo
        y = hy - 1.6 + t * 1.6; p0, p1 = (hx - 2.4, y), (hx + 1.6, y + 0.4)
        C.pieza(C.capsula(p0, p1, 1.1), C.color(C.I_cil(p0, p1, 1.1, spec=0.2), PIEL_H), perfil=PIEL_H[8])
    sx, sy = hx + 8, hy - 17
    pts = [(sx + (6.4 if k % 2 == 0 else 2.8) * math.sin(k * math.pi / 5), sy - (6.4 if k % 2 == 0 else 2.8) * math.cos(k * math.pi / 5)) for k in range(10)]
    e = C.poly(curva(pts, 3))
    C.pieza(e, C.color(np.clip(C.I_borde(e, R=3, spec=0.5) * 0.6 + 0.35, 0, 1), ORO_H, dither=0), perfil=ORO_H[6])
    C.px([(sx - 1, sy - 1), (sx, sy - 1)], "#ffffff")
    # la cabeza, redonda, con orejitas en punta de hada asomando del pelo
    for d in (-1, 1):
        o = C.poly(curva([(cx + d * 9.6, 20), (cx + d * 15.4, 15.6), (cx + d * 12.6, 24)], 3))
        C.pieza(o, C.color(C.I_esfera(cx + d * 12, 19, 4, 4), PIEL_H), perfil=PIEL_H[8])
    C.pieza(C.capsula((cx, 36), (cx, 28), 3.6), C.color(C.I_cil_v(cx, 3.6) * 0.8, PIEL_H), perfil=PIEL_H[8])   # el cuello
    cara_m, cara_I = union_I(C, [(cx, 21, 11, 11.6), (cx - 5.4, 25, 5, 4.4), (cx + 5.4, 25, 5, 4.4)], spec=0.12)
    C.pieza(cara_m, C.color(np.clip(cara_I * 0.4 + 0.62, 0, 1), PIEL_H), perfil=PIEL_H[8])
    # flequillo en mechones redondos sobre la frente
    flq = C.poly(curva([(cx - 12, 21), (cx - 11, 12), (cx - 4, 7.6), (cx + 5, 7.8), (cx + 11, 12), (cx + 12, 21), (cx + 8, 16), (cx + 4, 18),
                        (cx + 1, 14.6), (cx - 2, 17), (cx - 6, 15.6), (cx - 9, 18)], 5))
    C.pieza(flq, C.color(np.clip(C.I_esfera(cx - 3, 10, 14, 10, spec=0.2) * 0.85 + 0.1, 0, 1), PELO_H), perfil=PELO_H[7])
    for pts_ in [[(cx - 6, 10), (cx - 8, 15)], [(cx + 1, 9), (cx + 1, 14)], [(cx + 7, 11), (cx + 8, 15)]]: C.trazo(pts_, PELO_H[4], solo=flq)
    # diadema de oro con las cuatro gemas de los elementos
    dia = C.poly(curva([(cx - 11, 11.6), (cx, 6.6), (cx + 11, 11.6), (cx + 11, 13.4), (cx, 8.6), (cx - 11, 13.4)], 4))
    C.pieza(dia, C.color(C.I_borde(dia, R=1.5, spec=0.6) * 0.5 + 0.45, ORO_H, dither=0), perfil=ORO_H[6])
    for k, ramp in enumerate(ELEM_H):
        x = cx - 6.6 + k * 4.4; y = 8.6 + abs(x - cx) * 0.38
        g = C.elipse(x, y, 1.9, 2.1)
        C.pieza(g, C.color(C.I_esfera(x - 0.5, y - 0.6, 1.9, 2.1, spec=0.9), ramp, dither=0), perfil=ramp[5])
    # la cara: ojos grandes, redondos y dulces, que sonríen; mofletes rosas y boca abierta de alegría
    for x0, s_ in ((cx - 5, -4), (cx + 5, -1)):
        ojo_dibujo(C, x0, 22.4, 3.9, 4.6, ["#f4e8ff", "#c4a8f4", "#8a6ce0", "#5a44b0", "#342678", "#1c1444"], s_,
                   ceno=0.12, inclina=-0.25, mejilla=0.22, iris_t=1.1, mira=(s_ * 0.2, 0.0), linea="#2a1838", solo=cara_m)
        C.tinte(C.elipse(x0 - s_ * 1.6, 27.6, 2.6, 1.4) & cara_m, "#ff7a9a", 0.45)
        pass
    boca = C.poly(curva([(cx - 2.4, 28.2), (cx, 28.6), (cx + 2.4, 28.2), (cx + 1.2, 30.6), (cx - 1.2, 30.6)], 4))
    C.rgb[boca] = rgb("#7a2a3a"); C.rgb[boca & (C.yy > 29.8)] = rgb("#f08aa0")
    # unas chispas de los cuatro colores alrededor de la varita
    for (x, y), c in zip([(hx + 16, hy - 20), (hx + 1, hy - 24), (hx + 17, hy - 8)], ["#ffb040", "#7ad0ff", "#c8f4e8"]):
        C.px([(x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)], c); C.px([(x, y)], "#ffffff")
    return C


def guardar_hada():
    cuerpo = hada().png(); A = hada_alas(True).png(); B = hada_alas(False).png()
    cuerpo.save(rutas.sprite_hd("HADA_ELEMENTOS")); A.save(rutas.sprite_hd("HADA_ELEMENTOS_alaA")); B.save(rutas.sprite_hd("HADA_ELEMENTOS_alaB"))


GUIONES = {"TUT1": trasgo, "TUT1_b": lambda: trasgo(1), "TUT2": tocon, "TUT3": topito, "BASTON": baston, "HADA_ELEMENTOS": hada}

if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(GUIONES)):
        if k == "BASTON": baston_png().save(rutas.sprite_hd(k))
        elif k == "HADA_ELEMENTOS": guardar_hada()
        else: guardar(k, GUIONES[k]())
        print(rutas.sprite_hd(k))
