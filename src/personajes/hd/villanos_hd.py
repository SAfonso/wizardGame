# Todos los personajes a doble resolución con el método del cíclope (ver "Cómo se dibuja un villano"
# en el documento de diseño): detalle parejo, piezas integradas, volumen por forma real.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER, LIGHT
from hd import tonos
from hd2 import Comp, union_I, mechon, dedos, HIERRO, PIELH, PELAJE, MADERA, CUERO
from villanos_det import R

PAL = {}


def guardar(nombre, C):
    C.png().save(rutas.sprite_hd(nombre))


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


def mago(baston=True):
    """El mago de espaldas. baston=False: la misma figura con la mano vacía (MAGO_SIN_BASTON, para el tutorial,
    antes de coger el bastón); todo lo demás sale idéntico píxel a píxel."""
    C = Comp(112, 144); rnd = random.Random(21)
    # la capa: tela pesada con pliegues, que se abre hacia abajo
    capa = C.poly([(28, 66), (84, 66), (92, 104), (98, 144), (12, 144), (18, 104)])
    base = C.I_borde(capa)
    C.pieza(capa, tela(C, capa, CAPA, 20, 13, amp=0.65, base=base), perfil=CAPA[9])
    for x in range(16, 96, 3): C.px([(x, 139 + (x // 3) % 2)], CAPA[2])                    # puntadas del dobladillo
    rem = C.poly([(55, 108), (68, 107), (69, 119), (56, 120)])                            # remiendo cosido
    C.pieza(rem, C.color(C.I_borde(rem, spec=0.05) * 0.95, tonos(["#7a6a8a", "#5a4c6a", "#3c324a", "#241c30"], 7)), perfil="#1c1626")
    for k in range(0, 14, 2):
        C.px([(55 + k, 107), (56 + k, 121)], "#c8b890"); C.px([(54, 108 + k), (69, 107 + k)], "#c8b890")
    # hombros de la túnica gris asomando por el cuello de la capa
    hom_m, hom_I = union_I(C, [(40, 70, 13, 8), (72, 70, 13, 8)], spec=0.1)
    C.pieza(hom_m, C.color(hom_I, GRIS), perfil=GRIS[9])
    # cordón de la capa: dos vueltas de cuerda trenzada sobre los hombros
    for x in range(30, 84):
        y = 68 + 0.0035 * (x - 56) ** 2
        C.px([(x, y)], CUERO[0] if (x // 2) % 2 else CUERO[2]); C.px([(x, y + 1)], CUERO[3])
    # el antebrazo sale por la abertura de la capa hacia el bastón: manga con pliegues y puño vuelto
    brazo_m, brazo_I = union_I(C, [(80, 84, 7, 6.5), (85, 90, 6, 5.6)], spec=0.1)
    C.pieza(brazo_m, C.color(brazo_I, GRIS), perfil=GRIS[9])
    for pts in [[(78, 84), (83, 88)], [(82, 82), (86, 85)]]: C.trazo(pts, GRIS[7], solo=brazo_m)
    puno = C.elipse(87, 91, 5, 3.6, rot=0.6)
    C.pieza(puno, C.color(C.I_esfera(86, 90, 5, 3.6, spec=0.15), GRIS), perfil=GRIS[9])
    if baston:
        # la mano en el bastón, vista desde atrás: dorso con nudillos y los dedos rodeando el palo por delante
        C.pieza(C.elipse(90, 96, 6, 6.4), C.color(C.I_esfera(89, 95, 6, 6.4), PIELM), perfil=PIELM[7])
        palo_I = lambda a, b: C.color(C.I_cil(a, b, 3, spec=0.3), MAD_M)
        C.pieza(C.capsula((92, 144), (92, 26), 3), palo_I((92, 144), (92, 26)), perfil=MAD_M[7])
        for y in range(30, 144, 4): C.px([(91 + (y // 4) % 2, y), (91 + (y // 4) % 2, y + 1)], MAD_M[5])   # veta
        for y in (56, 122):
            C.pieza(C.elipse(92, y, 4, 2), C.color(C.I_esfera(92, y - 0.6, 4, 2, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
        dorso = C.elipse(89, 96, 5.6, 6)
        C.pieza(dorso, C.color(C.I_esfera(88, 94, 5.6, 6, spec=0.15), PIELM), perfil=PIELM[7])
        for k, y in enumerate((92.5, 95.5, 98.5, 101.5)):                                     # los dedos rodean el palo
            a, b = (90, y), (96, y + 0.4)
            C.pieza(C.capsula(a, b, 1.6), C.color(C.I_cil(a, b, 1.6, spec=0.15), PIELM), perfil=PIELM[7])
            C.px([(95, round(y) - 1)], PIELM[1])
        C.trazo([(85, 93), (87, 98)], PIELM[5], solo=dorso)                                    # tendones del dorso
        C.trazo([(87, 92), (89, 97)], PIELM[5], solo=dorso)
        C.pieza(C.capsula((86, 92), (89, 90), 1.8), C.color(C.I_cil((86, 92), (89, 90), 1.8), PIELM), perfil=PIELM[7])   # pulgar por encima
        # pomo del bastón: madera retorcida con una piedra engastada
        pomo = C.poly([(84, 28), (98, 28), (100, 20), (96, 10), (90, 7), (84, 11), (86, 19)])
        C.pieza(pomo, C.color(C.I_borde(pomo, spec=0.3), MAD_M), perfil=MAD_M[7])
        for pts in [[(86, 12), (90, 18), (94, 24)], [(92, 9), (96, 16)], [(88, 22), (92, 27)]]: C.trazo(pts, MAD_M[6], solo=pomo)
        C.pieza(C.elipse(92, 16, 3, 3.4), C.color(C.I_esfera(91, 15, 3, 3.4, spec=0.8), tonos(["#e8f8ff", "#9bdcff", "#3a8ad0", "#1e4f8c"], 6), dither=0), perfil="#14284a")
    else:
        mano_relajada(C)
    # pelo largo y blanco: una melena con volumen y, encima, mechones que caen ondulados
    pts = [(34, 52), (78, 52), (80, 64)]
    for k in range(12):
        x = 80 - k * 4; pts.append((x - 2, 74 + 6 * math.sin(k * 1.3) + (k % 2) * 4))
    pts += [(32, 64)]
    melena = C.poly(pts)
    Im = C.I_borde(melena, spec=0.15) * 0.6 + C.I_esfera(56, 56, 26, 22, spec=0.1) * 0.45
    C.pieza(melena, C.color(np.clip(Im, 0, 1), PELO), perfil=PELO[7])
    for k in range(16):
        x = 36 + k * 2.7 + rnd.uniform(-0.6, 0.6)
        largo = 14 + 8 * abs(math.sin(k * 0.9)) + rnd.uniform(0, 6)
        mechon(C, x, 53, math.pi / 2 + (x - 56) * 0.006 + rnd.uniform(-0.08, 0.08), largo, 2.4, PELO, PELO[6], solo=melena)
    # sombrero: ala ancha vista desde atrás y algo de arriba, con grosor en el canto
    ala = C.elipse(56, 50, 45, 9)
    C.pieza(ala, C.color(C.I_esfera(52, 46, 47, 12, spec=0.15) * 0.95, GRIS), perfil=GRIS[9])
    canto = ala & ~C.elipse(56, 49, 44, 8)
    C.oscurece(canto & (C.yy > 50), 0.75)
    for x in range(14, 98, 3): C.px([(x, 51 + 7 * math.sqrt(max(0, 1 - ((x - 56) / 45) ** 2)) * 0.9)], GRIS[8])   # costura del ala
    # cono de tela con arrugas, la punta doblada hacia atrás
    cono = C.poly([(30, 47), (82, 47), (76, 30), (68, 16), (60, 8), (50, 2), (40, 3), (44, 12), (40, 26)])
    Icono = C.I_borde(cono, spec=0.1) * 0.55 + C.I_esfera(52, 30, 26, 24, spec=0.1) * 0.5
    C.pieza(cono, C.color(np.clip(Icono, 0, 1), GRIS), perfil=GRIS[9])
    for pts in [[(60, 30), (64, 36), (62, 42)], [(48, 20), (52, 28)], [(68, 38), (72, 44)], [(42, 32), (44, 40)], [(56, 14), (58, 20)]]:
        C.trazo(pts, GRIS[7], solo=cono); C.trazo([(x - 1, y) for x, y in pts], GRIS[1], solo=cono)
    # cinta del sombrero, con la costura y el nudo por detrás (la hebilla va delante y no se ve)
    cinta = cono & (C.yy >= 39) & (C.yy <= 46)
    yb = np.clip((C.yy - 42.5) / 4, -1, 1)
    C.pieza(cinta, C.color(C._I(np.zeros_like(yb) - 0.2, yb, np.sqrt(1 - yb * yb), spec=0.2), tonos(["#6c6c7c", "#42424f", "#22222c", "#121218"], 8)), perfil="#121218")
    for x in range(33, 80, 3): C.px([(x, 40)], "#7c7c8c")
    C.pieza(C.elipse(66, 43, 3, 2.6), C.color(C.I_esfera(65, 42, 3, 2.6, spec=0.2), tonos(["#6c6c7c", "#42424f", "#22222c"], 6), dither=0), perfil="#121218")   # nudo
    for a, b in [((66, 45), (64, 52)), ((67, 45), (70, 52))]:                                  # cabos del nudo
        C.pieza(C.capsula(a, b, 1.3, 1), C.color(C.I_cil(a, b, 1.3), tonos(["#6c6c7c", "#42424f", "#22222c"], 6), dither=0), perfil="#121218")
    C.trazo([(42, 12), (44, 8), (47, 5)], GRIS[0])                                             # luz en la arista del cono
    return C


def mano_relajada(C):
    """La mano del mago sin bastón, vista desde atrás: cae suelta junto a la capa, con el dorso hacia fuera y
    los dedos juntos y algo recogidos, sin agarrar nada. Una sola masa (dorso + dedos) con los dedos marcados
    por rayas, para que a tamaño real se lea como mano y no como un manojo de palitos."""
    pulgar = C.capsula((86.4, 95.5), (85.2, 101.2), 1.6, 1.3)                                # asoma por el lado del cuerpo
    C.pieza(pulgar, C.color(C.I_cil((86.4, 95.5), (85.2, 101.2), 1.6, spec=0.15), PIELM), perfil=PIELM[7])
    mano, I = union_I(C, [(89.6, 96.6, 4.6, 5.0), (89.4, 102.6, 4.0, 4.4), (89.0, 106.0, 3.2, 2.6)], spec=0.18)
    C.pieza(mano, C.color(np.clip(I * 0.7 + 0.34, 0, 1), PIELM), perfil=PIELM[7])     # luz suave: que las rayas de los dedos se vean también en el lado de sombra
    for x0 in (87.6, 89.6, 91.4):                                                           # separación de los dedos
        C.trazo([(x0, 101.6), (x0 + 0.2, 104), (x0 - 0.4, 108)], PIELM[6], solo=mano)
    for x0 in (86.8, 88.6, 90.6, 92.2): C.px([(x0, 100)], PIELM[1])                         # nudillos con luz
    C.trazo([(88.6, 93), (88.8, 97)], PIELM[4], solo=mano)                                    # tendón del dorso


def mago_sin_baston():
    return mago(baston=False)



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


def ojo_dibujo(C, x, y, rx, ry, iris, s, ceno=0.35, inclina=0.45, mejilla=0.0, blanco=("#fffaf0", "#efe4d0", "#c8b8a0"),
               linea="#17121f", pupila="#120a08", rasgado=False, mira=(0.0, 0.0), solo=None, almendra=0.0, giro=0.0,
               iris_t=1.0, pupila_t=1.0, brillos=True):
    """Ojo de dibujo (estilo anime): grande, con contorno claro, iris grande con degradado y dos brillos blancos.
    s: +1 si el lagrimal queda a la derecha (ojo izquierdo del dibujo), -1 si queda a la izquierda.
    ceno: cuánto corta el párpado de arriba; inclina: cuánto baja ese corte hacia el lagrimal (enfado).
    mejilla: cuánto sube el borde de abajo (ojos que sonríen, pícaros). almendra: 0 óvalo, 1 almendra de puntas
    afiladas; giro: radianes que baja el lagrimal. La forma se elige según el carácter: no todos el mismo círculo.
    iris_t: tamaño del iris (pequeño = susto, grande = ternura); pupila_t: tamaño de la pupila (0, sin pupila);
    brillos: False para ojos que no reflejan (fríos, sin vida propia). Pinta directamente, sin piezas nuevas."""
    xx, yy = C.xx, C.yy
    g = giro * s
    u = (xx - x) * math.cos(g) + (yy - y) * math.sin(g); w_ = -(xx - x) * math.sin(g) + (yy - y) * math.cos(g)
    q = np.clip(1 - (u / rx) ** 2, 0, 1)
    m = (np.abs(w_) < ry * (np.sqrt(q) * (1 - almendra) + q * almendra)) & (np.abs(u) < rx)
    corte = y - ry + ceno * ry + (xx - x) * s * inclina * ry / rx
    m &= yy > corte
    if mejilla: m &= yy < y + ry - mejilla * ry * np.clip(1 - ((xx - x) / rx) ** 2, 0, 1)
    if solo is not None: m &= solo
    if not m.any(): return m
    # el blanco: sombra del párpado arriba, claro abajo
    tb = np.clip((yy - corte) / (ry * 1.2), 0, 1)
    cb = np.array([rgb(c) for c in blanco])
    ib = np.clip((1 - tb) * 2.2 + (BAYER[yy.astype(int) % 4, xx.astype(int) % 4] - .5) * 0.5, 0, len(blanco) - 1).astype(int)
    C.rgb[m] = cb[ib][m]
    # iris grande: oscuro arriba (bajo el párpado) y claro abajo, con un aro más oscuro
    ix, iy = x + mira[0] + s * rx * 0.08, y + mira[1] + ry * 0.12
    irx, iry = rx * 0.62 * iris_t, ry * 0.86 * iris_t
    di = np.sqrt(((xx - ix) / irx) ** 2 + ((yy - iy) / iry) ** 2)
    ir = m & (di <= 1)
    v = np.clip((iy + iry - yy) / (2 * iry), 0, 1) * 0.75 + np.clip(di - 0.72, 0, 1) * 2.0
    ci = np.array([rgb(c) for c in iris])
    k = np.clip((v * (len(iris) - 1) + (BAYER[yy.astype(int) % 4, xx.astype(int) % 4] - .5) * 0.5).round(), 0, len(iris) - 1).astype(int)
    C.rgb[ir] = ci[k][ir]
    if pupila_t > 0:
        pr = C.elipse(ix, iy + iry * 0.05, irx * (0.26 if rasgado else 0.5) * pupila_t, iry * (0.78 if rasgado else 0.52) * pupila_t) & m
        C.rgb[pr] = rgb(pupila)
    # el contorno: línea gruesa arriba (con pestaña hacia fuera), fina y partida abajo
    borde = m & ~ndimage.binary_erosion(m)
    arriba = m & (yy < corte + 1.9) | (borde & (yy < y))
    arriba |= borde & (np.abs(xx - x) > rx * 0.8)
    C.rgb[arriba & m] = rgb(linea)
    abajo = borde & (yy >= y) & ~arriba & (np.abs(xx - x) < rx * 0.75)
    C.rgb[abajo] = (np.array(rgb(linea)) * 0.55 + np.array(rgb(blanco[2])) * 0.45).astype(np.uint8)
    # la sombra que echa el párpado sobre el iris, justo debajo de la línea
    sp = m & ~arriba & (yy < corte + 3.0) & ir
    C.rgb[sp] = (C.rgb[sp] * 0.7).astype(np.uint8)
    # dos brillos: uno grande arriba hacia la luz y uno pequeño abajo
    if brillos:
        b1 = C.elipse(ix - irx * 0.38, iy - iry * 0.3, max(1.1, irx * 0.36), max(1.1, iry * 0.3)) & m & ~arriba
        b2 = C.elipse(ix + irx * 0.4, iy + iry * 0.42, max(0.6, irx * 0.16), max(0.6, iry * 0.14)) & m & ~arriba
        C.rgb[b1 | b2] = rgb("#ffffff")
    # pestaña: la línea de arriba se alarga un poco hacia fuera
    xo = x - s * rx; yo = corte[int(np.clip(round(y), 0, C.h - 1)), int(np.clip(round(xo), 0, C.w - 1))]
    C.trazo([(xo + s * 1.0, yo + 1.0), (xo - s * 0.6, yo - 0.4), (xo - s * 1.6, yo - 1.4)], linea, solo=solo)
    return m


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
def piedrecita():
    C = Comp(128, 96); rnd = random.Random(5)
    # la roca: caras planas (facetas) que reciben la luz cada una a su manera
    # canto de abajo irregular: la roca no apoya en una regla, se hunde un poco en el suelo a trozos
    roca = C.poly([(9, 87.5), (10, 70), (20, 46), (38, 30), (60, 24), (84, 28), (104, 42), (116, 62), (120, 86.5),
                   (117, 89.5), (110, 90.2), (104, 88.6), (97, 91.4), (88, 92.4), (80, 90.4), (70, 92.6), (60, 92.2),
                   (52, 89.8), (45, 91.6), (36, 92.4), (28, 89.6), (19, 90.8), (13, 89.2)])
    caras = [(30, 50), (58, 36), (88, 42), (24, 76), (52, 64), (84, 66), (108, 78), (64, 86)]
    S = np.array(caras, float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    cel = np.argmin(d, axis=2); ds = np.sort(d, axis=2)
    normales = [(-0.6, -0.6), (-0.1, -0.9), (0.5, -0.6), (-0.8, 0.1), (-0.2, -0.3), (0.4, -0.1), (0.8, 0.2), (0.1, 0.6)]
    nx = np.zeros_like(C.xx); ny = np.zeros_like(C.xx)
    for k, (a, b) in enumerate(normales): nx[cel == k] = a; ny[cel == k] = b
    I = C._I(nx, ny, np.ones_like(nx) * 0.9, spec=0.1) * 0.75 + C.I_borde(roca) * 0.35
    C.pieza(roca, C.color(np.clip(I, 0, 1), ROCA, dither=0.4), perfil=ROCA[9])
    arista = roca & ((ds[..., 1] - ds[..., 0]) < 1.2)
    C.rgb[arista & (C.yy < 60)] = rgb(ROCA[1]); C.rgb[arista & (C.yy >= 60)] = rgb(ROCA[7])
    ys, xs = np.where(roca)                                                    # poros y motas de mineral
    for _ in range(160):
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([ROCA[7], ROCA[8], ROCA[2], "#b0a8c0"]))
    for pts in [[(26, 60), (32, 66), (30, 74)], [(96, 52), (92, 60), (97, 66)], [(70, 74), (76, 80)]]:   # grietas
        C.trazo(pts, ROCA[9], solo=roca); C.trazo([(x + 1, y) for x, y in pts], ROCA[1], solo=roca)
    # el pie de la roca, hundido: los últimos píxeles se apagan contra la tierra
    pie = roca & (C.yy > 85)
    C.oscurece(pie & (C.yy > 87.5), 0.78); C.oscurece(pie & (C.yy > 89.5), 0.7)
    # ---- la cara, dibujada y no retratada: ojos grandes de dibujo, cejas de roca en ceño y una boca gruñona
    # simple. Cuencas apenas insinuadas: la roca se hunde un poco alrededor de cada ojo.
    ojos = np.zeros_like(roca)
    for x0, s in ((46, 1), (82, -1)):
        C.oscurece(C.elipse(x0 + s * 0.6, 58.6, 11.6, 9.6) & roca, 0.8)
        C.oscurece(C.elipse(x0 + s * 0.6, 59.2, 10.4, 8.4) & roca, 0.85)
        # ojos de gruñón: anchos, con el párpado de arriba plano y caído que tapa medio iris
        ojos |= ojo_dibujo(C, x0, 58.5, 9.6, 8.4, ["#fff2a8", "#ffd250", "#f8a030", "#de6a1e", "#a83c14", "#5e1e0c"], s,
                           ceno=0.44, inclina=0.12, solo=roca, mira=(s * 0.8, 0.6))
    # cejas: dos losas gruesas de la propia roca, fruncidas hacia el centro y apoyadas sobre el párpado;
    # forma clara y gráfica: arista de arriba al sol, canto de abajo en sombra y sombra que cae sobre los ojos
    for d_ in (1, -1):
        X = lambda x: 64 + (x - 64) * d_
        sup = [(X(30.5), 50.0), (X(34), 45.4), (X(42), 43.2), (X(52), 45.4), (X(60), 49.4), (X(64.6), 53.4)]
        inf = [(X(63.4), 57.0), (X(57), 55.6), (X(48), 54.0), (X(40), 53.0), (X(33), 52.0)]
        ceja = C.poly(curva(sup + inf, n=6)) & roca
        caida = ndimage.shift(ceja.astype(float), (2.0, 0.8), order=0) > 0
        caida2 = ndimage.shift(ceja.astype(float), (3.4, 1.2), order=0) > 0
        C.oscurece(caida & ~ceja & roca, 0.55); C.oscurece(caida2 & ~caida & ~ceja & roca & ~ojos, 0.78)
        nyc = np.clip((C.yy - 49.0 - (C.xx - 46) * 0.25 * d_) / 4.0, -1, 1)              # losa inclinada: arriba luz, abajo sombra
        Ic = C._I(np.zeros_like(nyc) - 0.25 * d_, nyc, np.sqrt(1 - nyc * nyc) + 0.15, spec=0.12)
        C.pieza(ceja, C.color(np.clip((Ic - 0.35) * 1.5 + 0.45, 0, 1), ROCA, dither=0.35))
        borde = ceja & ~ndimage.binary_erosion(ceja)
        arriba = borde & (ndimage.shift(ceja.astype(float), (1, 0), order=0) == 0) & ~(ndimage.shift(ceja.astype(float), (-1, 0), order=0) == 0)
        arriba2 = ceja & ndimage.shift(arriba.astype(float), (1, 0), order=0).astype(bool) & (C.xx * d_ < X(52) * d_)
        C.rgb[arriba2] = rgb(ROCA[1])
        surco = roca & ~ceja & ndimage.shift(arriba.astype(float), (-1, 0), order=0).astype(bool)
        C.oscurece(surco, 0.72)                                                 # el surco donde la ceja sale de la frente
        C.rgb[arriba] = rgb(ROCA[0])                                            # arista clara, a trozos
        C.rgb[arriba & (((C.xx.astype(int) * 7) % 11) < 2)] = rgb(ROCA[2])
        abajo = borde & (ndimage.shift(ceja.astype(float), (-1, 0), order=0) == 0)
        C.rgb[abajo] = rgb(ROCA[9])                                             # canto de abajo, en sombra
        C.rgb[ndimage.shift(abajo.astype(float), (-1, 0), order=0).astype(bool) & ceja & ~arriba] = rgb(ROCA[7])
        for x, y in [(X(40), 45.6), (X(50), 46.4), (X(36), 47.4)]: C.px([(x, y)], ROCA[7])   # poros
    for pts in [[(62.6, 51), (63.4, 47.4), (62.8, 44.6)], [(65.6, 51.4), (65, 48.6)]]:            # arrugas del ceño, de grieta
        C.trazo(pts, ROCA[9], solo=roca); C.trazo([(x + 1, y) for x, y in pts], ROCA[2], solo=roca)
    # boca gruñona: un hueco ancho en arco (comisuras caídas) con los dientes de piedra apretados.
    # Sin labios: el borde es la propia roca, con la arista de abajo al sol.
    arco = lambda x, y0: y0 + 0.0135 * (x - 64) ** 2
    hueco = (C.yy > arco(C.xx, 70.6)) & (C.yy < arco(C.xx, 82.0)) & C.elipse(64, 76, 22.0, 30)
    hueco = ndimage.binary_opening(hueco, iterations=1) & roca
    C.pieza(hueco, plano_color(C, "#160e0c"))
    C.rgb[hueco & (C.yy > arco(C.xx, 75.6)) & (C.yy < arco(C.xx, 77.6))] = rgb("#2e1a14")   # algo de luz rebotada al fondo
    # dientes: bloques de piedra clara, cuadrados y gastados; cuatro arriba y tres abajo, apretados
    def muela(x0, x1, ya, yb, arriba_):
        cx = (x0 + x1) / 2
        pts = [(x0, ya), (x1, ya), (x1 + 0.2, (ya + yb) / 2), (x1 - 0.8, yb), (x0 + 0.8, yb), (x0 - 0.2, (ya + yb) / 2)]
        dm = C.poly(curva(pts, n=4)) & hueco
        t = np.clip((C.yy - ya) / max(1.0, yb - ya), 0, 1)
        Idn = np.clip(0.98 - (C.xx - x0) / (x1 - x0) * 0.28 - ((1 - t) if arriba_ else t) * 0.0 - (0.0 if arriba_ else 0.12)
                      - (t * 0.25 if arriba_ else (1 - t) * 0.3), 0, 1)
        C.rgb[dm] = C.color(Idn, ROCA, dither=0.25)[dm]
        C.rgb[dm & ~np.roll(dm, 1, axis=1)] = rgb(ROCA[0])                       # canto de la izquierda, a la luz
        C.rgb[dm & ~np.roll(dm, -1, axis=1)] = rgb(ROCA[6])                      # canto de la derecha, en sombra
        if arriba_: C.rgb[dm & ~np.roll(dm, 1, axis=0)] = rgb(ROCA[5])            # la raíz, bajo el borde
        C.px([(x0 + 1.2, ya + (1.6 if arriba_ else 1.0))], ROCA[0])
    for x0, x1 in [(46.4, 53.6), (54.8, 62.6), (63.8, 71.6), (72.8, 80.4)]:
        ya = arco((x0 + x1) / 2, 70.6) + 1.3
        muela(x0, x1, ya, ya + 4.6, True)
    for x0, x1 in [(50.4, 58.0), (59.2, 67.4), (68.6, 76.4)]:
        yb = arco((x0 + x1) / 2, 82.0) - 1.3
        muela(x0, x1, yb - 4.0, yb, False)
    # el borde de la boca: grueso y oscuro arriba (la roca echa sombra dentro), arista clara abajo
    C.oscurece(ndimage.binary_dilation(hueco, iterations=1) & ~hueco & roca & (C.yy < arco(C.xx, 76)), 0.5)
    C.oscurece(ndimage.binary_dilation(hueco, iterations=2) & ~ndimage.binary_dilation(hueco) & roca & (C.yy < arco(C.xx, 76)), 0.75)
    lab_ab = ndimage.binary_dilation(hueco, iterations=1) & ~hueco & roca & (C.yy >= arco(C.xx, 76))
    C.rgb[lab_ab & (C.xx < 72)] = rgb(ROCA[0]); C.rgb[lab_ab & (C.xx >= 72)] = rgb(ROCA[3])
    C.oscurece(ndimage.binary_dilation(lab_ab, iterations=2) & ~ndimage.binary_dilation(hueco) & roca & (C.yy > arco(C.xx, 83.8)), 0.8)
    for pts in [[(85.2, 82.8), (87.4, 85.6), (87.6, 88)], [(42.8, 82.6), (40.6, 85.4)]]:  # la grieta sigue por las comisuras
        C.trazo(pts, ROCA[9], solo=roca); C.trazo([(x - 1, y) for x, y in pts], ROCA[2], solo=roca)
    # musgo arriba: mata con hebras, y una ramita
    for k in range(30):
        x = 44 + rnd.uniform(0, 38); y = 28 + abs(x - 62) * 0.18 + rnd.uniform(-1, 2)
        mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(2, 4.5), 1.6, MUSGO, MUSGO[6], solo=None)
    for k in range(16):
        x = 46 + rnd.uniform(0, 34); y = 30 + abs(x - 62) * 0.2
        mechon(C, x, y, math.pi / 2 + rnd.uniform(-0.4, 0.4), rnd.uniform(3, 8), 1.4, MUSGO, MUSGO[6])
    C.trazo([(64, 24), (66, 16), (63, 12)], MADERA[4]); C.px([(66, 16), (68, 14)], MUSGO[1])
    # gravilla suelta, sin simetría: un guijarro medio enterrado contra el pie y dos chinitas apartadas
    for x, y, r in [(25, 91.6, 3.2), (101, 92.4, 2.0), (123, 92.6, 1.5)]:
        g = C.elipse(x, y, r * 1.35, r) & (C.yy < y + r * 0.45)
        C.pieza(g, C.color(C.I_esfera(x - 0.8, y - 0.8, r * 1.35, r, spec=0.25), ROCA, dither=0.1), perfil=ROCA[9])
    # sombra de contacto en el suelo: densa bajo la roca y deshecha hacia los lados
    fin = C.final

    def final(sombras=True):
        img = fin(sombras)
        bay = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        d = np.sqrt(((C.xx - 66) / 62) ** 2 + ((C.yy - 92) / 3.6) ** 2)
        dens = np.clip(1.25 - d * 1.1, 0, 1) ** 1.1
        for x, y, r in [(25, 91.6, 3.2), (101, 92.4, 2.0), (123, 92.6, 1.5)]:
            dd = np.sqrt(((C.xx - x - 1) / (r * 1.6)) ** 2 + ((C.yy - y - 1.2) / 1.2) ** 2)
            dens = np.maximum(dens, np.clip(1.15 - dd, 0, 1) * 0.85)
        on = bay < dens
        a = np.where(dens > 0.6, 170, np.where(dens > 0.3, 120, 80)) * on
        h = (img[..., 3] == 0) & (a > 0)
        img[h, :3] = INK; img[h, 3] = a[h].astype(np.uint8)
        return img
    C.final = final
    return C


# ---------------------------------------------------------------- T07 cazo con patas (128x116)
OXIDO = tonos(["#e08a48", "#c46a32", "#9a4a24", "#723018", "#4a1e10"], 8)
VAHO = tonos(["#f4f2fa", "#d8d4e6", "#b4aec8", "#8a84a2", "#625c7a"], 8)


def voluta(C, pts, r0, r1, sueltas, rnd):
    """Vapor que sube: bollos que se solapan a lo largo de una curva y engordan hacia arriba; al final se
    sueltan en bocanadas (x, y, r) separadas que se van deshaciendo."""
    lin = curva(pts, n=10, cerrada=False); n = len(lin); bollos = []
    for k in range(0, n, 3):
        x, y = lin[k]; r = (r0 + (r1 - r0) * k / n) * (0.85 + 0.3 * ((k // 3) % 2))   # borde abollonado
        bollos.append((x, y, r, r * 0.85))
    m, I = union_I(C, bollos, spec=0.1, mezcla=0.6)
    I = I * (1 - 0.3 * np.clip((C.yy - pts[-1][1]) / (pts[0][1] - pts[-1][1]), 0, 1))  # más denso y oscuro abajo
    C.pieza(m, C.color(np.clip(I * 0.85 + 0.2, 0, 1), VAHO, dither=0.35), perfil=VAHO[6])
    for x, y, r in sueltas:                                                     # bocanadas sueltas, cada vez más tenues
        b = C.elipse(x, y, r, r * 0.8)
        Ib = C.I_esfera(x - r * 0.3, y - r * 0.3, r * 1.2, r)
        C.pieza(b, C.color(np.clip(Ib * 0.7 + 0.3, 0, 1), VAHO, dither=0.35), perfil=VAHO[6])
    return m


def cazo():
    C = Comp(128, 116); rnd = random.Random(7)
    # vapor: sale de la rendija entre tapa y reborde, así que se pinta antes que lo que lo contiene
    voluta(C, [(18, 40), (13, 34), (11, 27), (14, 21), (12, 14)], 2.0, 5.6, [(9, 8, 3.6), (15, 4.5, 2.4), (10, 1.8, 1.3)], rnd)
    voluta(C, [(106, 32), (110, 27), (110, 21), (113, 15)], 1.8, 4.6, [(116, 9, 3.0), (111, 5, 1.8), (116, 2, 1.1)], rnd)
    # patas de hierro forjado: cilindros con anillo y pie de garra, que nacen bajo la panza
    for x0 in (36, 62, 88):
        a, b = (x0, 84), (x0 - 1, 104)
        C.pieza(C.capsula(a, b, 4.4, 3.4), C.color(C.I_cil(a, b, 4.4, spec=0.35), HIERRO), perfil=HIERRO[9])
        C.pieza(C.elipse(x0 - 0.5, 96, 5.2, 2.2), C.color(C.I_esfera(x0 - 1, 95.4, 5.2, 2.2, spec=0.5), HIERRO, dither=0), perfil=HIERRO[9])
        C.pieza(C.elipse(x0 - 1, 108, 6.4, 3.4), C.color(C.I_esfera(x0 - 2, 107, 6.4, 3.4, spec=0.3), HIERRO), perfil=HIERRO[9])
        for dx in (-5, -1, 3):
            dm = C.capsula((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, 1)
            C.pieza(dm, C.color(C.I_cil((x0 + dx, 109), (x0 + dx - 2, 112), 1.6, spec=0.4), HIERRO, dither=0), perfil=HIERRO[9])
    # el cuerpo: panza de hierro fundido, hombros bajo el reborde y fondo redondo
    cuerpo = C.poly(curva([(18, 46), (40, 47), (64, 47.5), (88, 47), (110, 46), (115.5, 54), (116.5, 64), (113, 75),
                           (104, 85), (86, 91.5), (64, 93), (42, 91.5), (24, 85), (15, 75), (11.5, 64), (12.5, 54)], n=8))
    nx = np.clip((C.xx - 64) / 54, -0.98, 0.98); ny = np.clip((C.yy - 60) / 40, -0.95, 0.95)
    nz = np.sqrt(np.clip(1 - nx * nx * 0.9 - ny * ny * 0.6, 0.04, 1))
    I = C._I(nx, ny * 0.8, nz, spec=0.45, brillo=14)
    I = I * (1 - 0.22 * np.clip((C.yy - 72) / 20, 0, 1))                        # hollín suave hacia el fondo
    dt = ndimage.distance_transform_edt(cuerpo)
    filo = np.clip(1 - dt / 3.5, 0, 1) * np.clip(nx * 0.6 + ny * 0.9 - 0.25, 0, 1)
    I = I + 0.22 * filo                                                         # luz rebotada abajo a la derecha
    C.pieza(cuerpo, C.color(np.clip(I, 0, 1), HIERRO, dither=0.1), perfil=HIERRO[9])
    # óxido en placas de borde comido, con chorretones que bajan
    ruido = ndimage.gaussian_filter(np.array([[rnd.random() for _ in range(128)] for _ in range(116)]), 1.1)
    ruido = (ruido - ruido.mean()) / ruido.std()
    for cx_, cy_, rx, ry, chorros in [(33, 70, 7, 4.5, [(30, 3), (35, 6)]), (89, 62, 6, 4, [(91, 7)]),
                                      (70, 82, 5, 3, [(68, 4)])]:
        d = np.sqrt(((C.xx - cx_) / rx) ** 2 + ((C.yy - cy_) / ry) ** 2)
        placa = cuerpo & (d + ruido * 0.28 < 1)
        nucleo = cuerpo & (d + ruido * 0.35 < 0.55)
        Io = np.clip(I * 0.9 + 0.05, 0, 1)
        col = C.color(Io, OXIDO, dither=0.35)
        C.rgb[placa] = (C.rgb[placa] * 0.35 + col[placa] * 0.65).astype(np.uint8)
        C.rgb[nucleo] = col[nucleo]
        hueco = nucleo & (ruido > 1.1)                                          # picaduras
        C.rgb[hueco] = rgb(OXIDO[7])
        for x, largo in chorros:                                                # chorretón: fino y se apaga al bajar
            y0 = int(np.max(np.where(placa[:, x])[0])) if placa[:, x].any() else int(cy_ + ry - 1)
            for k in range(largo):
                y = y0 + 1 + k
                if not cuerpo[y, x]: break
                f = 0.75 - 0.55 * k / largo
                C.rgb[y, x] = (C.rgb[y, x] * (1 - f) + np.array(rgb(OXIDO[4])) * f).astype(np.uint8)
                if k < largo // 2: C.rgb[y, x + 1] = (C.rgb[y, x + 1] * 0.8 + np.array(rgb(OXIDO[5])) * 0.2).astype(np.uint8)
    ab = C.elipse(60, 78, 4.4, 3.2)                                             # abolladura con su luz
    C.oscurece(ab & (C.xx > 59), 0.75); C.px([(57, 76), (58, 75)], HIERRO[1])
    # remaches de la costura
    for x in (24, 46, 82, 104):
        C.pieza(C.elipse(x, 54, 1.8, 1.8), C.color(C.I_esfera(x - 0.5, 53.5, 1.8, 1.8, spec=0.8), HIERRO, dither=0), perfil=HIERRO[8])
    # mango: entra en una abrazadera de hierro remachada al costado; sombra sobre la panza
    C.oscurece(C.elipse(110, 63, 5.5, 5) & cuerpo, 0.68)                       # sombra que el mango echa en la panza
    C.oscurece(C.elipse(109, 60.5, 3.5, 2.6) & cuerpo, 0.85)
    a_, b_ = (112, 57), (121.5, 53)
    mango = C.capsula(a_, b_, 3.6, 3.2)
    C.pieza(mango, C.color(C.I_cil(a_, b_, 3.6, spec=0.25), MADERA, dither=0.2), perfil=MADERA[6])
    C.trazo([(117, 53.2), (121, 51.6)], MADERA[5], solo=mango)                 # veta
    C.trazo([(118, 56.2), (121, 55)], MADERA[5], solo=mango)
    C.px([(119.5, 54.2)], MADERA[6]); C.px([(119, 53.6)], MADERA[2])          # nudo
    aro = C.elipse(124.6, 52.2, 2.2, 2.9) & ~C.elipse(124.6, 52.2, 0.9, 1.4)
    C.pieza(aro, C.color(C.I_esfera(124, 51.4, 2.2, 2.9, spec=0.5), HIERRO, dither=0), perfil=HIERRO[9])
    C.pieza(C.elipse(121.8, 52.9, 1.6, 3.1, rot=-0.4) & mango, C.color(C.I_esfera(121.4, 52.2, 2, 3.2, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
    placa = C.poly(curva([(107.5, 50.5), (111.5, 50.5), (113, 56), (112, 62), (108, 62.5), (106.5, 56.5)], n=6))
    C.pieza(placa, C.color(C.I_esfera(108, 54, 5.5, 7.5, spec=0.55), HIERRO, dither=0.2), perfil=HIERRO[9])
    collar = C.capsula((112.6, 56.8), (115.2, 55.8), 4.4, 4.2)
    C.pieza(collar, C.color(C.I_cil((112.6, 56.8), (115.2, 55.8), 4.4, spec=0.6), HIERRO, dither=0.1), perfil=HIERRO[9])
    for x, y in [(109.4, 52.6), (109.4, 60)]:
        C.pieza(C.elipse(x, y, 1.3, 1.3), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.3, 1.3, spec=0.9), HIERRO, dither=0), perfil=HIERRO[8])
    # reborde con labio
    borde = C.elipse(64, 44, 52, 7)
    C.pieza(borde, C.color(C.I_esfera(60, 40, 54, 10, spec=0.6), HIERRO), perfil=HIERRO[9])
    # la rendija: la tapa está levantada y deja ver el interior oscuro entre ella y el reborde
    boca = C.elipse(64, 43.5, 46, 4.6) | (C.elipse(63, 38.5, 44, 7) & (C.yy < 43.5))
    C.pieza(boca, plano_color(C, "#0e0c14"))
    resplandor = C.elipse(64, 44, 36, 4)
    C.tinte(resplandor & boca, "#cc6a1a", 0.32)
    # ojos de brasa grandes, de dibujo: asoman por la rendija, la tapa les corta el párpado de arriba y el
    # labio del reborde los tapa por abajo
    for x0, inc in ((48, 0.12), (78, -0.12)):
        y0 = 41.2; rx, ry = 7.0, 8.0
        globo = C.elipse(x0, y0, rx, ry, rot=inc) & boca
        C.pieza(globo, C.color(C.I_esfera(x0 - 2, y0 - 2, rx * 1.4, ry * 1.4, spec=0.1) * 0.5 + 0.5,
                               tonos(["#fff8e8", "#f0dcc0", "#c8a888"], 5), dither=0.2), perfil="#2a1a14")
        ix, iy = x0 + (1.2 if x0 < 64 else -1.2), y0 + 0.8                     # miran hacia el centro, un poco abajo
        iris = C.elipse(ix, iy, 4.8, 5.8) & globo
        t = 0.15 + 0.85 * (1 - np.clip((C.yy - (iy - 5)) / 9, 0, 1))                          # iris: rojo arriba, amarillo abajo
        C.pieza(iris, C.color(t, tonos(["#ffe27a", "#ffb43c", "#e86a1a", "#b8301a", "#6a1410"], 7), dither=0.3), perfil="#4a0e0a")
        C.pieza(C.elipse(ix, iy + 0.4, 2.2, 3.2) & globo, plano_color(C, "#1a0808"))
        C.pieza(C.elipse(ix - 1.8, iy - 2.0, 1.8, 1.7) & globo, plano_color(C, "#ffffff"))   # brillo grande
        C.px([(ix + 1.8, iy + 2.0), (ix + 2.6, iy + 2.0)], "#fff4d0")                               # brillo chico
    # tapa ladeada: disco con canto, ribete brillante y pomo de madera torneada
    tapa = C.elipse(62, 28.5, 48, 7.5, rot=-0.06)
    C.pieza(tapa, C.color(C.I_esfera(56, 22.5, 52, 14, spec=0.6), HIERRO), perfil=HIERRO[9])
    C.trazo([(18, 30.5), (60, 26.5), (106, 22.5)], HIERRO[0], solo=tapa)
    cup = C.elipse(62, 24.5, 22, 6)
    C.pieza(cup, C.color(C.I_esfera(58, 20.5, 24, 9, spec=0.6), HIERRO), perfil=HIERRO[9])
    pomo = C.capsula((62, 18.5), (62, 8.5), 3.2)
    C.pieza(pomo, C.color(C.I_cil((62, 18.5), (62, 8.5), 3.2, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 6.5, 5.4, 4), C.color(C.I_esfera(61, 5.5, 5.4, 4, spec=0.4), MADERA), perfil=MADERA[6])
    C.pieza(C.elipse(62, 14.5, 4.4, 1.6), C.color(C.I_esfera(61, 14, 4.4, 1.6, spec=0.4), MADERA, dither=0), perfil=MADERA[6])
    return C


# ---------------------------------------------------------------- T12 escarabajo de hojalata (128x96)
HOJA = tonos(["#ffffff", "#dce4f0", "#aab6c8", "#7c889e", "#566078", "#3a4256", "#22283a"], 10)


def escarabajo(var=None):
    """T12. var (para V_ESC_CRISTAL): dict con 'cap' (rampa del caparazón), 'encima' (función que pinta el material
    nuevo sobre el caparazón: recibe C y las máscaras) y 'cara' (función que pinta la cara en vez de la de hojalata)."""
    var = var or {}
    CAP = var.get("cap", HOJA)
    C = Comp(128, 96); rnd = random.Random(12)
    oro = tonos(R["oro"], 7)
    # llave de cuerda: pintada antes que el caparazón, así su vástago entra por la muesca de arriba
    C.pieza(C.capsula((64, 20), (64, 8), 1.7), C.color(C.I_cil((64, 20), (64, 8), 1.7, spec=0.5), oro), perfil="#5a3808")
    for d in (-1, 1):
        ala = C.elipse(64 + d * 6, 6, 5, 3.4) & ~C.elipse(64 + d * 6, 6, 2.2, 1.4)
        C.pieza(ala, C.color(C.I_esfera(64 + d * 6, 5, 5, 3.4, spec=0.6), oro), perfil="#5a3808")
    # patas articuladas: muslo, rodilla y tarso con uña; nacen por debajo del pronoto y del caparazón
    def pata(base, rod, pie, f):
        for a, b, r in [(base, rod, 3.4), (rod, pie, 2.6)]:
            C.pieza(C.capsula(a, b, r, r * 0.8), C.color(C.I_cil(a, b, r, spec=0.5) * f, HOJA), perfil=HOJA[9])
        C.pieza(C.elipse(rod[0], rod[1], 2.6, 2.6), C.color(C.I_esfera(rod[0] - 0.5, rod[1] - 0.5, 2.6, 2.6, spec=0.6) * f, HOJA, dither=0), perfil=HOJA[9])
        C.px([pie], HOJA[1])
    for d in (-1, 1):
        for (bx, by), (rx, ry), (px_, py) in [((50, 62), (30, 56), (20, 72)), ((54, 70), (34, 76), (26, 90)), ((60, 74), (48, 84), (44, 94))]:
            pata((64 + d * (64 - bx), by), (64 + d * (64 - rx), ry), (64 + d * (64 - px_), py), 0.8 if by < 66 else 1.0)
    # pronoto: placa abombada de hojalata entre el caparazón y la cabeza, de ella nacen la cabeza y las patas
    pro = C.poly(curva([(39, 70), (42, 62), (52, 57.5), (64, 56.6), (76, 57.5), (86, 62), (89, 70), (84, 77.4), (64, 80.6), (44, 77.4)], 6))
    C.pieza(pro, C.color(np.clip(C.I_esfera(54, 64, 32, 14, spec=0.85, brillo=14) * 0.85 + 0.2, 0, 1), HOJA), perfil=HOJA[9])
    C.trazo(curva([(41.6, 70.6), (45, 75), (52, 78), (64, 79.4), (76, 78), (83, 75), (86.4, 70.6)], 4, cerrada=False), HOJA[2], solo=pro)  # reborde
    C.trazo(curva([(41.4, 68.6), (44, 65.4), (48, 63.6)], 3, cerrada=False), HOJA[0], solo=pro)            # brillo de la chapa
    for x, y in ((45, 71.4), (83, 71.4)):
        C.pieza(C.elipse(x, y, 1.4, 1.4), C.color(C.I_esfera(x - 0.4, y - 0.4, 1.4, 1.4, spec=0.9), HOJA, dither=0), perfil=HOJA[7])
    # élitros: un solo caparazón ovalado, con el contorno de arriba casi continuo; solo una muesca donde sale la llave
    cap = C.poly(curva([(64, 18.6), (60.4, 16.4), (50, 15.6), (38, 19), (28.6, 27.4), (23.6, 39), (24.4, 50), (29.4, 58), (39, 63.2),
                        (52, 65.4), (64, 65.8), (76, 65.4), (89, 63.2), (98.6, 58), (103.6, 50), (104.4, 39), (99.4, 27.4),
                        (90, 19), (78, 15.6), (67.6, 16.4)], 6))
    I = np.clip(C.I_esfera(52, 30, 50, 40, spec=0.9, brillo=16) * 1.08 + 0.04, 0, 1)
    I = np.where(C.xx > 64, np.clip(I * 0.9 + C.I_esfera(80, 30, 30, 36, spec=0.6, brillo=14) * 0.14, 0, 1), I)
    C.pieza(cap, C.color(I, CAP), perfil=CAP[9])
    # el canto: un reborde de chapa doblada todo alrededor, con luz arriba y sombra abajo
    filo = cap & ~ndimage.binary_erosion(cap, iterations=2)
    C.rgb[filo & ndimage.binary_erosion(cap) & (C.yy < 40)] = rgb(CAP[2])
    C.oscurece(filo & (C.yy > 52) & ndimage.binary_erosion(cap), 0.82)
    # la costura central: una línea fina con su canto de luz y una fila de remaches; no corta la silueta
    C.trazo([(64, 20), (64, 65)], CAP[7], solo=cap); C.trazo([(65, 21), (65, 64)], CAP[2], solo=cap)
    for y in range(25, 64, 6):                                                          # remaches: cúpula clara y su sombra
        C.px([(62.4, y)], CAP[0]); C.px([(62.4, y + 1), (61.4, y + 1)], CAP[6]); C.px([(61.4, y)], CAP[3])
    # reflejos largos de la chapa, un pliegue y una abolladura
    C.trazo(curva([(37, 25), (30, 34), (28, 46)], 4, cerrada=False), CAP[0], solo=cap)
    C.trazo(curva([(45, 21), (38, 26)], 3, cerrada=False), CAP[1], solo=cap)
    C.trazo(curva([(85, 22), (94, 30), (99, 42)], 4, cerrada=False), CAP[2], solo=cap)
    C.trazo([(44, 57), (52, 61)], CAP[5], solo=cap); C.trazo([(80, 60), (88, 55)], CAP[5], solo=cap)
    ab = C.elipse(48, 46, 3.6, 2.6)
    C.oscurece(ab & (C.xx > 47), 0.76); C.px([(46, 44)], CAP[0])
    if "encima" in var: var["encima"](C, cap, pro)
    # cabeza: placa abombada de lata, con un cuerno soldado que sube sobre el pronoto
    for d in (-1, 1):                                                                  # mandíbulas: pinzas curvas a los lados de la boca
        mand = C.poly(curva([(64 + d * 10, 88), (64 + d * 12.4, 91.0), (64 + d * 10.6, 94.0), (64 + d * 7.6, 94.2), (64 + d * 9.0, 92.0), (64 + d * 8.4, 89.6)], 4))
        C.pieza(mand, C.color(C.I_esfera(64 + d * 9 - 1, 90.5, 4.4, 4, spec=0.7), HOJA, dither=0), perfil=HOJA[9])
    cab = C.poly(curva([(46.5, 82), (50, 74.4), (57, 71), (64, 70.4), (71, 71), (78, 74.4), (81.5, 82), (78.0, 90.0), (64, 95.0), (50.0, 90.0)], 6))
    C.pieza(cab, C.color(np.clip(C.I_esfera(58, 76, 22, 16, spec=0.75, brillo=16) * 0.8 + 0.2, 0, 1), HOJA), perfil=HOJA[9])
    C.trazo(curva([(50, 76.6), (56, 72.8), (62, 72)], 3, cerrada=False), HOJA[0], solo=cab)    # brillo de la chapa
    C.trazo([(48.5, 86), (51, 89), (56, 92)], HOJA[3], solo=cab)                                 # luz rebotada abajo
    cuerno, Tc, Dc = _espina(C, [(64, 74), (64.4, 67), (63.2, 60.6), (61.4, 57.4)], lambda t: 3.6 * (1 - t) ** 0.9 + 0.45)
    eje = 64 + (Tc * 0.6 - Tc ** 2 * 3.2)
    sx = np.clip((C.xx - eje) / np.maximum(0.8, 3.6 * (1 - Tc) ** 0.9 + 0.45), -1, 1)
    C.pieza(cuerno, C.color(np.clip(0.92 - (sx + 1) * 0.36 + Tc * 0.08, 0, 1), HOJA, dither=0.2), perfil=HOJA[9])
    C.trazo([(62.4, 72), (62.4, 65), (61.8, 61)], HOJA[0], solo=cuerno)
    C.pieza(C.elipse(64, 74.2, 5.0, 1.9), C.color(C.I_esfera(63, 73.6, 5.0, 1.9, spec=0.8), HOJA, dither=0), perfil=HOJA[9])   # soldadura
    if "cara" in var:
        var["cara"](C, cab)
    else:
        cara_escarabajo(C, cab)
    # antenas de alambre con bolita
    for d in (-1, 1):
        C.trazo([(64 + d * 6, 72), (64 + d * 12, 66), (64 + d * 18, 64)], HOJA[5])
        C.pieza(C.elipse(64 + d * 18, 64, 1.6, 1.6), C.color(C.I_esfera(64 + d * 18, 63.5, 1.6, 1.6, spec=0.8), HOJA, dither=0))
    return C


def cara_escarabajo(C, cab, iris=("#fff4c0", "#ffd870", "#f0b030", "#c07a18", "#7a4410", "#40200a"), ceja=None, ceja_ramp=None):
    """La cara de T12, de dibujo: un corretón nervioso y avergonzado (fue lata de sardinas). Ojos grandes, altos y
    ovalados, muy abiertos, con el párpado apenas cortando y subido hacia el centro (cejas de apuro), ámbar
    como los cristales de antes y la mirada de reojo, hacia un lado, como quien se quiere escabullir."""
    CR = ceja_ramp or HOJA
    for x0, s_ in ((56.4, 1), (71.6, -1)):
        mo = ojo_dibujo(C, x0, 81.6, 5.8, 6.6, list(iris), s_,
                        ceno=0.14, inclina=-0.3, almendra=0.1, iris_t=0.92, mira=(-1.3, 0.4), pupila="#1a0c04",
                        blanco=("#ffffff", "#eef2fa", "#b8c2d4"), linea="#17121f", solo=cab)
        C.rgb[_borde_hacia(mo, 0, -1, 2) & ~_borde_hacia(mo, 0, 1, 1)] = rgb("#17121f")
        # ceja de chapa: una tira remachada que sube hacia el centro (apuro), con su canto de luz
        if ceja is None:
            pc = [(x0 + s_ * 6.0, 74.6), (x0 + s_ * 1.0, 72.4), (x0 - s_ * 4.4, 72.4), (x0 - s_ * 6.4, 73.4),
                  (x0 - s_ * 4.4, 75.0), (x0 + s_ * 1.0, 75.4), (x0 + s_ * 5.4, 76.8)]
        else:
            pc = ceja(x0, s_)
        ce = C.poly(curva(pc, 4)) & cab
        pinta(C, ce, C.color(np.clip(0.95 - (C.yy - 72.2) / 5, 0, 1), CR, dither=0))
        C.rgb[_borde_hacia(ce, 0, 1) | _borde_hacia(ce, 0, -1)] = rgb(CR[8])
        C.px([(x0 - s_ * 3.4, 73.4)], CR[9])                                                   # remache de la ceja
    # boca de juguete: una sonrisa de apuro ancha y abierta, con dos dientes de chapa y la lengüita al fondo
    boca = C.poly(curva([(55.8, 87.8), (60, 89.0), (64, 89.2), (68.4, 88.8), (72.4, 87.0), (71.0, 90.6), (67.6, 93.2), (63.6, 94.0), (59.2, 93.0), (56.8, 90.6)], 5)) & cab
    pinta(C, boca, C.color(np.clip(0.8 - (C.yy - 89) / 5, 0, 1), tonos(["#d0607a", "#a03050", "#601530", "#30081a"], 5), dither=0))
    leng = C.elipse(64.6, 93.0, 4.2, 1.9) & boca
    pinta(C, leng, C.color(C.I_esfera(63.6, 92.0, 4.2, 2.4, spec=0.3), tonos(["#ffa8bc", "#e8708e", "#b04068"], 5), dither=0))
    C.rgb[boca & ~ndimage.binary_erosion(boca) & (C.yy > 89.6)] = rgb("#17121f")
    C.trazo(curva([(55.4, 87.4), (60, 88.6), (64, 88.8), (68.4, 88.4), (72.8, 86.6)], 3, cerrada=False), "#17121f")
    C.px([(54.8, 86.8), (73.4, 85.9)], "#17121f")                                                # comisuras subidas
    for x in (61.0, 64.8):                                                                       # dos dientes de chapa
        di = C.poly([(x - 0.4, 89.4), (x + 2.8, 89.3), (x + 2.6, 92.0), (x + 1.2, 92.4), (x - 0.2, 92.0)])
        pinta(C, di, plano_color(C, "#f4f8ff"))
        C.rgb[_borde_hacia(di, 1, 0) | _borde_hacia(di, 0, 1)] = rgb(HOJA[4])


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
def _espina(C, pts, r_fn, asim=0.0, paso=0.3):
    """Forma que crece a lo largo de una espina curva (llamas, cuernos, humo).
    Devuelve la máscara, t (0 en la base, 1 en la punta) y la distancia al eje relativa al grosor."""
    P = np.array(curva(pts, 14, cerrada=False))
    seg = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(seg)]
    n = max(2, int(L[-1] / paso)); s = np.linspace(0, L[-1], n)
    xs, ys = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])
    m = np.zeros((C.h, C.w), bool); T = np.zeros((C.h, C.w)); D = np.full((C.h, C.w), 9.0)
    for i in range(n):
        t = s[i] / L[-1]; r = r_fn(t)
        if r <= 0.05: continue
        j0, j1 = max(0, i - 1), min(n - 1, i + 1); tx, ty = xs[j1] - xs[j0], ys[j1] - ys[j0]; tl = math.hypot(tx, ty) + 1e-9
        cx, cy = xs[i] - ty / tl * asim * r, ys[i] + tx / tl * asim * r
        k_ = getattr(C, "s", 1.0)                                                  # lienzos a escala (villanos_tramo6.CompE)
        y0, y1 = max(0, int((cy - r - 1) * k_)), min(C.h, int((cy + r + 2) * k_)); x0, x1 = max(0, int((cx - r - 1) * k_)), min(C.w, int((cx + r + 2) * k_))
        if y0 >= y1 or x0 >= x1: continue
        d = np.hypot(C.xx[y0:y1, x0:x1] - cx, C.yy[y0:y1, x0:x1] - cy) / r
        upd = (d <= 1) & (d < D[y0:y1, x0:x1])
        T[y0:y1, x0:x1][upd] = t; D[y0:y1, x0:x1][upd] = d[upd]; m[y0:y1, x0:x1] |= d <= 1
    return m, T, D


def _borde_hacia(m, dx, dy, n=1):
    """Píxeles de la máscara cuyo vecino en la dirección (dx, dy) queda fuera: la cara que mira hacia allí."""
    out = np.zeros_like(m)
    for k in range(1, n + 1):
        out |= m & ~np.roll(m, (-dy * k, -dx * k), axis=(0, 1))
    return out


FUEGO = ["#5a0c0c", "#8a1810", "#b8261a", "#e04a1a", "#f27a22", "#ffad38", "#ffd860", "#fff4b0"]


def lengua_viva(C, pts, w, asim=0.0, calor0=1.0):
    """Lengua de fuego que se enrosca: ancha abajo, fina y curvada arriba; núcleo amarillo abajo y en el eje."""
    m, T, D = _espina(C, pts, lambda t: w * (1 - t) ** 0.8 * (0.9 + 0.35 * math.sin(t * math.pi)) + 0.25, asim)
    calor = np.clip(calor0 - T * 0.95 - D * 0.42 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.16, 0, 1)
    idx = np.clip((calor * (len(FUEGO) - 0.01)).astype(int), 0, len(FUEGO) - 1)
    C.pieza(m, np.array([rgb(c) for c in FUEGO])[idx].astype(np.uint8))
    return m


CUERNO = tonos(["#f0e2c4", "#c8b08a", "#9a7e5e", "#6a5240", "#45342a", "#281c16", "#140c0a"], 10)
HOLLIN_M = tonos(["#968a98", "#6e6274", "#4c4054", "#32283a", "#1e1826", "#100c14"], 9)
MORTERO = tonos(["#b4a494", "#968676", "#7a6a5c", "#5e5046", "#463a34", "#30282a"], 8)
LADR_HUECO = tonos(["#b05e44", "#8a4232", "#642a26", "#42181a", "#260c10"], 7)
DIENTE = tonos(["#fff4dc", "#e8d8b4", "#c4ae86", "#94785a", "#5e4434"], 7)


def diablillo():
    from hd2 import miembro
    C = Comp(128, 128); rnd = random.Random(1); rp = random.Random(101)
    ruido = np.random.RandomState(11).rand(128, 128)
    cab_top = lambda x: 36 - 14 * math.sqrt(max(0.0, 1 - ((x - 64) / 17) ** 2))        # borde de arriba del cráneo

    # el fuego de la cabeza: lenguas curvas y desiguales que nacen entre el pelo y la frente (se pintan antes que la cabeza)
    for x, ctrl, w, asim, c0 in [
            (50, [(-1, -5), (-5, -11), (-4, -16), (-8, -19)], 3.6, 0.15, 1.08),
            (56, [(0, -8), (-4, -15), (-1, -22), (-5, -26), (-7, -24)], 4.2, -0.1, 1.0),
            (63, [(2, -9), (-2, -18), (1, -26), (-1, -33), (3, -35)], 5.0, 0.12, 1.05),
            (70, [(1, -7), (5, -15), (2, -22), (6, -28), (9, -27)], 4.4, -0.15, 1.0),
            (77, [(2, -6), (6, -12), (5, -17), (9, -20)], 3.6, 0.1, 1.08),
            (60, [(-2, -5), (1, -10), (-1, -14), (2, -16)], 2.6, 0.0, 1.1),
            (73, [(0, -4), (-2, -9), (0, -12), (-3, -14)], 2.4, 0.0, 1.1)]:
        yb = cab_top(x) + 4
        lengua_viva(C, [(x, yb)] + [(x + dx, yb + dy) for dx, dy in ctrl], w, asim, c0)

    # cuernos: conos curvos con anillos y estrías, luz arriba a la izquierda y el reflejo de la llama por dentro
    for d in (-1, 1):
        bx = 64 + d * 11.5
        cm, cT, cD = _espina(C, [(bx, 31), (bx + d * 3, 24), (bx + d * 7.5, 18.5), (bx + d * 9, 13), (bx + d * 7.6, 9.6)],
                             lambda t: 3.7 * (1 - t) ** 0.85 + 0.35, asim=-d * 0.08)
        I = C.I_borde(cm, R=3.2, spec=0.35)
        anillo = np.mod(cT * 6.5 + 0.2, 1)
        I = I - 0.22 * ((anillo < 0.16) & (cT < 0.86)) + 0.08 * ((anillo > 0.16) & (anillo < 0.32) & (cT < 0.86))
        I = I - 0.08 * ((np.abs(cD - 0.45) < 0.1) & (cT < 0.7))                        # estrías a lo largo
        C.pieza(cm, C.color(np.clip(I * 0.95, 0, 1), CUERNO, dither=0.3), perfil=CUERNO[9])
        C.tinte(_borde_hacia(cm, -d, 0, 2) & (cT < 0.9), "#ff8a2a", 0.4)                # cara que mira a la llama
        C.tinte(_borde_hacia(cm, 0, -1, 1), "#ffc060", 0.3)
        C.px([(bx + d * 7.4, 10.8)], CUERNO[0])                                          # brillo en la punta

    # orejas: contorno curvo, punta algo caída y mellada, pabellón hundido con el borde que da grosor
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        o = C.poly(curva([(X(15), 29.6), (X(20), 25.8), (X(26), 24.2), (X(31), 24.6), (X(34), 27.4), (X(33.6), 30.2), (X(30.4), 31.0),
                          (X(26), 33.0), (X(21.4), 36.6), (X(18), 39.6), (X(14.6), 40)], 8))
        o &= ~C.elipse(X(33.2), 29.6, 1.2, 1.0)                                         # mordisco en la punta
        C.pieza(o, C.color(np.clip(C.I_borde(o, R=3, spec=0.2) * 0.95, 0, 1), CARB), perfil=CARB[8])
        hueco = C.poly(curva([(X(16), 31.6), (X(21), 28.4), (X(27), 27.0), (X(30), 28.0), (X(26.4), 30.8), (X(21), 34.6), (X(16.6), 37)], 8)) & o
        Ih = np.clip(0.42 - np.clip((C.yy - 29) / 10, 0, 1) * 0.1 - 0.25 * (np.abs(C.xx - 64) > 24), 0, 1)
        C.pieza(hueco, C.color(Ih, CARB, dither=0.4))
        C.tinte(hueco & C.elipse(X(18.5), 35, 4, 2.4), "#a8301a", 0.45)                 # brasa al fondo del pabellón
        C.oscurece(_borde_hacia(hueco, 0, -1, 1), 0.6)                                    # el borde de arriba echa sombra dentro
        C.trazo(curva([(X(16), 38.4), (X(21), 35.6), (X(27), 31.6)], 4, cerrada=False), CARB[2], solo=o & ~hueco)   # canto de abajo, a la luz
        C.tinte(_borde_hacia(o, 0, -1, 1) & ~hueco, "#ff9a40", 0.4)                       # el fuego ilumina el borde de arriba
        C.tinte(o & ~hueco & (np.abs(C.xx - 64) < 22), "#e0601a", 0.18)

    # ---- la chimenea en tres cuartos: un giro leve que enseña la cara de delante y un lateral estrecho a la derecha
    # que se va al fondo; la losa se ve un poco desde arriba, con la boca abierta detrás del diablillo.
    # La geometría se calcula aquí porque la boca va DETRÁS de él (se pinta antes) y el canto de delante, por encima.
    S = lambda pts: [(x - 4, y) for x, y in pts]                                     # la cara de delante, corrida a la izquierda para el lateral
    losa_f = C.poly(curva(S([(13, 66.8), (19, 65.4), (30, 66.0), (44, 65.2), (58, 65.9), (66, 65.4), (69, 66.9), (72.4, 66.8), (75, 65.3),
                             (88, 66.0), (100, 65.4), (108, 65.8), (112.6, 66.4), (115, 68.0), (116.6, 70.6), (115.8, 73.6),
                             (116.6, 77.0), (115.4, 80.2), (111, 80.6), (108.4, 79.0), (106.4, 80.8), (101, 81.2), (98.6, 80.2), (97.4, 77.6),
                             (94.6, 77.4), (92.8, 80.4), (86, 81.0), (80, 80.4), (78.6, 81.4), (72, 81.0), (68.6, 78.6), (65, 77.6),
                             (62.4, 78.0), (61, 80.6), (54, 81.2), (49, 80.4), (47.6, 78.2), (45.2, 78.4), (43.8, 80.8), (37, 81.2),
                             (33.4, 80.2), (31.6, 81.4), (24, 80.6), (20.6, 81.0), (18.4, 79.6), (15.2, 79.6), (13.2, 76.6), (11.6, 74.2),
                             (11.4, 71.6), (12.2, 69.0)]), 5))
    # canto lateral de la losa: se va hacia el fondo y arriba, con el borde de abajo mellado
    lado_l = C.poly(curva([(110.8, 71.0), (113.6, 68.2), (116.4, 64.8), (119.0, 61.6), (121.0, 58.6), (122.3, 59.8), (121.8, 62.6), (122.2, 65.0),
                           (121.2, 67.4), (119.6, 68.2), (118.4, 71.0), (116.8, 72.4), (115.6, 75.2), (113.4, 78.2), (111.0, 80.6), (110.6, 76)], 4))
    lado_l &= ~losa_f
    # la cara de arriba entera, que llega hasta el borde de atrás (gastado, con mordiscos)
    tapa = C.poly(curva([(9.2, 72.6), (7.6, 71.0), (8.0, 68.4), (8.6, 67.0), (9.4, 65.2), (10.6, 62.8), (12.4, 60.8), (13.8, 59.0), (16.4, 57.8), (22, 58.4),
                         (27, 57.6), (31, 58.2), (40, 57.6), (64, 57.2), (90, 57.6), (97, 58.2), (101, 57.4), (106, 57.8), (110.4, 58.4),
                         (114, 57.6), (118.4, 57.4), (121.0, 58.0), (122.4, 59.0), (120.0, 62.6), (117.8, 65.6), (115.8, 68.4), (113.8, 71.4),
                         (112.6, 73.0), (60, 73.4)], 5)) & ~lado_l
    # la boca: el hueco de dentro, con las esquinas de atrás redondeadas por el uso
    boca = C.poly(curva([(16.6, 68.0), (17.0, 65.6), (18.4, 63.6), (20.4, 62.0), (23.0, 61.0), (30, 61.4), (40, 60.8), (64, 61.0), (90, 60.8),
                         (100, 61.2), (106.6, 60.8), (109.8, 61.0), (110.8, 62.0), (110.0, 63.8), (108.6, 65.8), (107.4, 68.0)], 5)) & tapa
    ybf = 71.4 + 0.5 * np.sin((C.xx + 4) * 0.21) + 0.35 * np.sin((C.xx + 4) * 0.53 + 1.3)   # arista entre la cara de arriba y el canto
    MORD = [(20, 3.2), (53, 2.4), (95, 3.6)]                                                 # mordiscos en la arista de delante
    for cx_, rx_ in MORD:
        ybf = ybf - 1.6 * np.clip(1 - ((C.xx - cx_) / rx_) ** 2, 0, 1)
    arriba = losa_f & (C.yy < ybf)
    sup_l = (tapa | arriba) & ~boca                                                         # toda la piedra de arriba, para que se sombree de una pieza
    Isup = C.I_borde(sup_l, R=3.0, spec=0.25) * 0.45 + 0.5
    tras = tapa & ~losa_f & ~boca                                                           # lo que queda detrás del diablillo
    rb = random.Random(117)
    C.pieza(tras, C.color(np.clip(Isup, 0, 1), LOSA, dither=0.3), perfil=LOSA[8])
    for cx_, cy_, rx_ in [(19, 57.8, 2.4), (106, 57.6, 2.0), (118, 57.8, 1.6), (12.2, 61.4, 1.4)]:       # mordiscos en el borde de atrás
        h_ = C.elipse(cx_, cy_, rx_, 1.3) & tras
        C.rgb[h_] = rgb(LOSA[6]); C.rgb[h_ & ~np.roll(h_, -1, axis=0)] = rgb(LOSA[3])
    ys_, xs_ = np.where(tras & ~_borde_hacia(tras, 0, -1, 1))
    for _ in range(26):                                                                     # poros y motas de la piedra
        k = rb.randrange(len(xs_)); C.px([(xs_[k], ys_[k])], rb.choice([LOSA[6], LOSA[7], LOSA[2], "#9a8e8a"]))
    for xx_ in sorted(set(np.where(_borde_hacia(tras, 0, -1, 1))[1])):                      # el borde de atrás, con la luz a trozos
        if rb.random() < 0.55:
            yy_ = np.where(tras[:, xx_])[0].min(); C.px([(xx_, yy_)], LOSA[1] if rb.random() < 0.6 else LOSA[0])
    for pts in [[(14, 63), (16.4, 61.6), (15.6, 59.6)], [(113, 62), (115.6, 60.4)], [(117, 66.4), (114.6, 65.4)]]:    # grietas
        C.trazo(pts, LOSA[7], solo=tras); C.trazo([(x + 1, y + 0.6) for x, y in pts], LOSA[1], solo=tras)
    tizne = tras & (ndimage.distance_transform_edt(~boca) < 4.5)                            # el tizne de la boca mancha la piedra alrededor
    C.oscurece(tizne & (ruido < 0.75), 0.8); C.oscurece(tizne & (ndimage.distance_transform_edt(~boca) < 2.2), 0.82)
    C.tinte(tras & C.elipse(64, 60, 52, 6), "#e0601a", 0.1)                                # el fuego de la cabeza alumbra la piedra de atrás
    # dentro de la boca: la pared del fondo (ladrillo requemado que se hunde en negro) y una tira de la pared izquierda
    HUECO = tonos(["#8a4a36", "#5e2c24", "#3e1a1a", "#261014", "#16090e", "#0a0508"], 8)
    hondo = np.clip((C.yy - 61.2) / 4.6, 0, 1)
    izq_b = boca & (C.xx < 26.2 - (C.yy - 61) * 0.9)                                 # la pared izquierda por dentro, de cara a nosotros
    Ib = 0.4 * (1 - hondo) ** 1.8 + 0.14 * np.clip(1 - np.abs(C.xx - 64) / 46, 0, 1) * (1 - hondo) + (ruido - 0.5) * 0.08
    Ib = np.where(izq_b, Ib * 0.8 + 0.1, Ib)
    C.pieza(boca, C.color(np.clip(Ib, 0, 1), HUECO, dither=0.45), perfil="#0a0508")
    for x0_, x1_ in [(23, 31), (33, 42), (86, 95), (97, 106)]:                              # juntas de la pared de dentro, apenas
        C.trazo([(x0_, 62.6), (x1_, 62.6)], HUECO[6], solo=boca & ~izq_b)
        C.px([(x1_ + 0.8, 61.6)], HUECO[6]) if boca[61, int(x1_ + 0.8)] else None
    C.oscurece(_borde_hacia(boca, 0, -1, 1), 0.6)                                           # el labio de atrás echa sombra dentro
    C.tinte(boca & ~izq_b & (C.yy < 63.4) & (np.abs(C.xx - 64) < 40), "#d0501a", 0.12)     # y el fuego la alumbra
    C.tinte(izq_b & (C.yy < 65), "#c0461a", 0.18)
    for x, y in [(26, 62.2), (29, 63.4), (100, 62.0), (103, 63.2), (24.4, 64.6)]:           # hollín que se desprende
        C.px([(x, y)], "#3a2c34")

    # brazos: salen del hombro tapados por el torso, el codo asoma hacia fuera y el antebrazo baja hasta la mano
    for d in (-1, 1):
        bm, bcol = miembro(C, [((64 + d * 18, 57.5), (64 + d * 28.6, 61), 4.2, 3.7), ((64 + d * 28.6, 61), (64 + d * 26.6, 67), 3.7, 3.0)], CARB, spec=0.25)
        C.pieza(bm, bcol, perfil=CARB[8])
        ys_, xs_ = np.where(bm)
        for _ in range(16):
            k = rnd.randrange(len(xs_)); C.px([(xs_[k], ys_[k])], rnd.choice([CARB[1], CARB[2], CARB[7]]))
        C.trazo(curva([(64 + d * 25, 55.6), (64 + d * 29, 57.6), (64 + d * 31.6, 60.4)], 4, cerrada=False), CARB[1], solo=bm)   # luz en el codo
        C.trazo([(64 + d * 29.4, 62.8), (64 + d * 27.8, 63.8)], CARB[7], solo=bm)          # pliegue del codo
        C.oscurece(bm & (np.abs(C.xx - (64 + d * 21.6)) < 2.0), 0.72)                       # sombra de contacto bajo el torso

    # cuerpo encorvado de hollín: motas, manchas más claras, polvo que se suelta y grietas de brasa ramificadas
    cuerpo = C.poly(curva([(36, 76), (38, 61), (50, 51.5), (78, 51.5), (90, 61), (92, 76)], 10))
    C.pieza(cuerpo, C.color(C.I_esfera(58, 54, 32, 24, spec=0.15), CARB), perfil=CARB[8])
    for cx_, cy_, rx_, ry_ in [(50, 57, 6, 3), (77, 58, 5, 3), (44, 66, 3, 4)]:
        C.tinte(cuerpo & C.elipse(cx_, cy_, rx_, ry_) & (ruido < 0.6), "#8a7e8c", 0.2)    # manchas de ceniza más clara
    ys_, xs_ = np.where(cuerpo)
    for _ in range(80):
        k = rnd.randrange(len(xs_)); C.px([(xs_[k], ys_[k])], rnd.choice([CARB[1], CARB[2], CARB[6], CARB[7], CARB[7]]))
    polvo = _borde_hacia(cuerpo, 0, -1, 2) & (ruido < 0.3)                                  # polvo de hollín que se suelta del lomo
    C.rgb[polvo] = rgb(CARB[1])
    for pts, an in [([(47, 58.6), (50.4, 61.4), (49.6, 65), (52.6, 68.6), (51.2, 73.4)], 1.6), ([(49.8, 64.6), (46.4, 66.4), (45.2, 69.4)], 1.0),
                    ([(50.6, 61.6), (54, 60.2), (55.4, 57.6)], 0.9), ([(80.4, 56.4), (77.6, 59.8), (78.8, 63.2), (75.8, 66.6), (77.4, 71.6)], 1.6),
                    ([(78.6, 62.8), (82, 64.4), (83.6, 67.6)], 1.0), ([(76.4, 66.2), (72.8, 67.6), (71.4, 70.6)], 0.9), ([(63, 65), (64.8, 68.2), (63.6, 72)], 1.0)]:
        grietas_ardientes(C, cuerpo, [curva(pts, 6, cerrada=False)], ancho=an, alcance=3.5)
    for pts in [[(47, 59), (44, 56.4), (45.6, 54), (43.6, 52.4)], [(80.6, 56.6), (83.4, 54.6), (82, 52.6), (84, 51)]]:   # hilos de humo de las grietas
        hm2, hT2, hD2 = _espina(C, pts, lambda t: 1.1 * (1 - t) + 0.35)
        C.tinte(hm2 & cuerpo, "#b0a6b6", 0.55)

    # cabeza redonda y ancha: cráneo, carrillos y mandíbula; la coronilla, de hollín revuelto en mechones cortos
    cab_m, cab_I = union_I(C, [(64, 36, 17, 14), (55, 43, 9, 7), (73, 43, 9, 7), (64, 48.5, 13, 8.5)], spec=0.18, mezcla=0.35)
    mech_m = np.zeros_like(cab_m); mech_I = np.zeros(cab_m.shape)
    puntas = []
    for x in [49.6, 53.4, 57.6, 61.2, 65.4, 69.4, 73, 77.2]:
        ang = -math.pi / 2 + (x - 64) * 0.075 + rnd.uniform(-0.3, 0.3); L = rnd.uniform(8.0, 10.5)
        a_ = (x, cab_top(x) + 2.4); m_ = (x + math.cos(ang) * L * 0.55, a_[1] + math.sin(ang) * L * 0.55)
        b_ = (m_[0] + math.cos(ang + 0.5 * (1 if x > 64 else -1)) * L * 0.45, m_[1] + math.sin(ang + 0.5 * (1 if x > 64 else -1)) * L * 0.45)
        for p, q, r0, r1 in [(a_, m_, 2.4, 1.5), (m_, b_, 1.5, 0.45)]:                 # mechón curvado
            mm = C.capsula(p, q, r0, r1) & ~cab_m & ~mech_m
            mech_I[mm] = np.clip(C.I_cil(p, q, r0, spec=0.25)[mm] * 0.9 + 0.15, 0, 1); mech_m |= mm
        puntas.append(b_)
    cab_m = cab_m | mech_m; cab_I = np.where(mech_m, mech_I, cab_I)
    C.pieza(cab_m, C.color(cab_I, CARB), perfil="#3a1410")
    f_ = np.clip((30 - C.yy) / 9, 0, 1)[..., None] * 0.42 * (cab_m & ~mech_m)[..., None]     # el fuego ilumina la frente desde arriba
    C.rgb[:] = (C.rgb * (1 - f_) + np.array(rgb("#f08a30")) * f_).astype(np.uint8)
    C.tinte(_borde_hacia(mech_m, 0, -1, 1), "#ff9a3a", 0.5)                                   # contraluz en los mechones
    for bx_, by_ in puntas: C.tinte(C.elipse(bx_, by_ + 0.4, 1.0, 1.4) & cab_m, "#ffc060", 0.55)
    for d in (-1, 1):                                                              # y las mejillas, por arriba
        C.tinte(cab_m & C.elipse(64 + d * 12.6, 41.0, 3.6, 2.0), "#f28a32", 0.2 if d < 0 else 0.16)
    grietas_ardientes(C, cab_m, [curva([(77.4, 29.4), (78.6, 32), (78, 34.4)], 4, cerrada=False)], ancho=1.0, alcance=2.5)   # una brasa en la sien
    # ojos de dibujo, pero de dibujo malo: almendras afiladas que bajan hacia el centro, iris de brasa con la
    # pupila en rendija y el párpado de arriba cortado en diagonal, como un ceño. El fuego de dentro los alumbra.
    for d in (-1, 1):
        x0 = 64 + d * 7.4
        C.oscurece(C.elipse(x0, 38.6, 7.6, 5.4) & cab_m, 0.72)                     # la cuenca, apenas
        C.tinte(C.elipse(x0, 39.4, 8.4, 6.0) & cab_m, "#e0501a", 0.22)              # el resplandor de la brasa en la piel
        ojo_dibujo(C, x0, 38.6, 6.4, 4.8, ["#fff6a8", "#ffd848", "#ffa22e", "#f2641c", "#c03214", "#6e1408"], -d,
                   ceno=0.2, inclina=0.55, almendra=0.7, giro=0.22, rasgado=True, pupila="#2a0604",
                   blanco=("#fff8d0", "#ffdc90", "#e89a52"), linea="#120a10", mira=(-d * 0.6, 0.3), solo=cab_m)
        # el ceño: una cuña gruesa de hueso que baja hacia la nariz, con la luz del fuego en el canto de arriba
        ce = C.poly(curva([(64 + d * 1.6, 36.0), (64 + d * 6, 32.4), (64 + d * 11.6, 31.2), (64 + d * 14.4, 32.6),
                           (64 + d * 11, 33.6), (64 + d * 6.4, 35.0), (64 + d * 2.6, 38.2)], 4)) & cab_m
        C.rgb[ce] = rgb(CARB[7])
        C.rgb[_borde_hacia(ce, 0, -1, 1)] = rgb(CARB[1]); C.tinte(_borde_hacia(ce, 0, -1, 1), "#ff9a3a", 0.35)
    C.px([(62.6, 43.2), (65.4, 43.2)], "#1a0e10")                                       # las narices, dos agujeros

    # sonrisa de oreja a oreja, de dibujo: un hueco con la brasa dentro y pocos dientes grandes; colmillos largos
    # arriba en las esquinas y dos colmillitos abajo
    bo = C.poly(curva([(49, 44.6), (56.5, 47.8), (64, 48.4), (71.5, 47.8), (79, 44.6), (76, 52.2), (64, 56.4), (52, 52.2)], 8))
    fondo = np.clip(0.1 + 0.9 * np.clip((C.yy - 48.5) / 6.5, 0, 1) * np.clip(1 - np.abs(C.xx - 64) / 12, 0, 1), 0, 1)
    pal_b = ["#120306", "#260708", "#440c0c", "#741a10", "#b0361a", "#ee6c1e"]
    C.pieza(bo, np.array([rgb(c) for c in pal_b])[np.clip((fondo * 5.99 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - .5) * 0.5).astype(int), 0, 5)].astype(np.uint8))
    sup = lambda x: 48.4 - ((x - 64) / 15) ** 2 * 3.8                                  # borde de arriba de la boca
    inf = lambda x: 56.4 - ((x - 64) / 13.5) ** 2 * 4.4                                # borde de abajo
    def diente(x, y0, w, h, abajo, lean=0.0, zona=None):
        s_ = -1 if abajo else 1
        pts = [(x - w / 2, y0 - s_ * 1.2), (x + w / 2, y0 - s_ * 1.2), (x + w * 0.42 + lean * 0.4, y0 + s_ * h * 0.55),
               (x + lean, y0 + s_ * h), (x - w * 0.42 + lean * 0.4, y0 + s_ * h * 0.55)]
        if zona is not None:                                                           # colmillo: cuña curva que acaba en punta
            pts = [(x - w / 2, y0 - 1.2), (x + w / 2, y0 - 1.2), (x + w * 0.44 + lean * 0.2, y0 + h * 0.35), (x + w * 0.26 + lean * 0.6, y0 + h * 0.7),
                   (x + lean, y0 + h), (x - w * 0.2 + lean * 0.7, y0 + h * 0.72), (x - w * 0.42 + lean * 0.3, y0 + h * 0.38)]
        dd = C.poly(curva(pts, 4) if zona is None else pts) & (bo if zona is None else zona)
        Id = np.clip(1.0 - (C.xx - x + w * 0.3) / w * 0.4 - np.clip(s_ * (y0 - C.yy) + 1.6, 0, 2) * 0.12 - (0.12 if abajo else 0), 0, 1)
        C.rgb[dd] = C.color(Id, DIENTE, dither=0.15)[dd]
        C.rgb[dd & ~np.roll(dd, -1, axis=1) & (C.xx > x - 0.5) & np.roll(dd, 1, axis=1)] = rgb(DIENTE[-2])   # canto en sombra: el diente se lee solo
        C.px([(x - w * 0.22, y0 + s_ * h * 0.25)], DIENTE[0])                          # brillo
        return dd
    for x, w, h in [(60.8, 4.4, 2.8), (67.0, 4.4, 2.6)]:                                 # dos dientes delante, cortos
        diente(x, sup(x) + 1.0, w, h, False)
    for x, w, h, lean in [(57.8, 3.4, 3.8, 0.4), (70.4, 3.4, 4.2, -0.4)]:                # colmillitos de abajo
        diente(x, inf(x) - 0.8, w, h, True, lean)
    C.trazo(curva([(49.6, 44.2), (56.5, 47.2), (64, 47.7), (71.5, 47.2), (78.4, 44.2)], 4, cerrada=False), CARB[1], solo=cab_m & ~bo)   # labio de arriba
    lab = C.poly(curva([(52, 52.4), (58, 54.8), (64, 55.8), (70, 54.8), (76, 52.4), (74.6, 56.0), (69.6, 59.6), (64, 60.6), (58.4, 59.6), (53.4, 56.0)], 6)) & ~bo
    C.pieza(lab, C.color(np.clip(C.I_borde(lab, R=2.0, spec=0.35) * 0.45 + 0.42 - np.clip((C.yy - 57.5) * 0.12, 0, 0.3), 0, 1), CARB))
    C.rgb[_borde_hacia(lab, 0, 1, 1)] = rgb(CARB[8])                                       # el canto de abajo de la barbilla
    C.tinte(lab & (C.yy < 57.6), "#f2701f", 0.2)                                          # la brasa de la boca alumbra la barbilla
    for x, w, h, lean in [(54.2, 4.6, 9.6, 1.0), (73.8, 4.6, 10.0, -1.0)]:                 # colmillos largos: asoman por encima de la barbilla
        cm_ = diente(x, sup(x) + 1.0, w, h, False, lean, zona=bo | lab)
        C.oscurece(ndimage.shift(cm_.astype(float), (1, 1), order=0).astype(bool) & lab & ~cm_, 0.6)
    C.oscurece(C.elipse(64, 61.6, 7, 1.4) & ~lab & (C.dueno >= 0), 0.7)                   # sombra del labio sobre la barbilla

    # ---- la chimenea: ladrillos viejos de largo y alto desiguales, juntas de mortero hundidas, esquinas comidas
    ladrillos = []; y = 82.0; fila = 0; filas = []
    while y < 117:
        hf = rp.choice((6, 7, 7, 8)); xl = 17 + rp.choice((-2, -1, 0, 1, 2)); xr = 103 + rp.choice((-2, -1, 0, 1, 2)) * 0.4   # a la derecha, la esquina
        filas.append((y, hf))
        x = xl if fila % 2 == 0 else xl - rp.uniform(6, 10)
        while x < xr - 2:
            L = rp.uniform(12, 19); x0, x1 = max(xl, x), min(xr, x + L)
            if x1 - x0 >= 3:
                y0, y1 = y + rp.uniform(-0.3, 0.4), y + hf - 1.6 + rp.uniform(-0.5, 0.4)
                if y + hf >= 117: y1 = y + hf - 1.6 + rp.uniform(-1.6, 1.2)                 # la base, desigual
                if x0 <= xl: x0 += rp.choice((-1.6, -0.8, 0, 1.0, 1.8))                       # ladrillos de canto que salen o se hunden
                if x1 >= xr: x1 += rp.choice((-1.2, -0.6, 0, 0.4, 0.6))                       # en la esquina, casi a plomo
                c = [rp.uniform(0.5, 1.6) for _ in range(4)]
                j = lambda: rp.uniform(-0.35, 0.35)
                pts = [(x0 + c[0], y0 + j()), ((x0 + x1) / 2, y0 + j()), (x1 - c[1], y0 + j()), (x1 + j(), y0 + c[1]),
                       (x1 + j(), y1 - c[2]), (x1 - c[2], y1 + j()), ((x0 + x1) / 2, y1 + j()), (x0 + c[3], y1 + j()),
                       (x0 + j(), y1 - c[3]), (x0 + j(), y0 + c[0])]
                ladrillos.append([C.poly(curva(pts, 4)), x0, x1, y0, y1, None])
            x += L + 2
        y += hf; fila += 1
    falta = C.poly(curva(S([(14, 106), (24, 108.4), (27.6, 113), (31.6, 114.6), (33, 119), (36, 121.4), (36, 130), (14, 130)]), 5))   # esquina comida
    falta |= C.poly(curva(S([(100, 130), (101.4, 121.6), (105, 119.8), (108, 116), (114, 116), (114, 130)]), 5))                    # trozo saltado en la base

    # el lateral: una cara estrecha que se va al fondo, en sombra. Sus hiladas siguen a las de delante y convergen hacia atrás
    XL0, DXL, DYL, CONV = 103.0, 9.6, 11.0, 0.1
    def P(u, v):                                                                      # u: 0 en la esquina, 1 al fondo; v: altura en la esquina
        return (XL0 + DXL * u, 82 + (v - 82) * (1 - CONV * u) - DYL * u)
    rl = random.Random(107); lad_l = []
    for k, (y_, hf_) in enumerate(filas):
        cortes = [0.0, 0.56, 1.0] if k % 2 == 0 else [0.0, 0.22, 0.8, 1.0]
        for u0, u1 in zip(cortes, cortes[1:]):
            u0 += 0.07 if u0 > 0 else 0.0
            u1 = u1 + rl.uniform(-0.06, 0.07) if u1 >= 1 else u1                         # al fondo, los ladrillos asoman o se hunden
            v0, v1 = y_ + rl.uniform(-0.2, 0.3), y_ + hf_ - 1.5 + rl.uniform(-0.4, 0.3)
            if y_ + hf_ >= 117: v1 = y_ + hf_ - 1.5 + rl.uniform(-1.2, 0.6)
            ch = 0.09
            pts = [P(u0 + ch * 0.5, v0), P((u0 + u1) / 2, v0 + rl.uniform(-0.2, 0.2)), P(u1 - ch, v0), P(u1, v0 + 0.8),
                   P(u1, v1 - 0.8), P(u1 - ch, v1), P((u0 + u1) / 2, v1 + rl.uniform(-0.2, 0.2)), P(u0 + ch * 0.5, v1), P(u0, v1 - 0.6), P(u0, v0 + 0.6)]
            lad_l.append((C.poly(curva(pts, 3)), u0, u1, v0, v1))
    lado_u = np.zeros((C.h, C.w), bool)
    for m_, *_ in lad_l: lado_u |= m_
    lado_m = ndimage.binary_closing(lado_u, iterations=2) & ~falta
    lado_m &= ~(ndimage.binary_closing(lado_u, iterations=3) & ~lado_u & (ndimage.distance_transform_edt(ndimage.binary_closing(lado_u, iterations=3)) < 1.6))
    lado_m |= ndimage.binary_dilation(lado_m, iterations=3) & (C.xx > XL0 - 3) & (C.xx < XL0 + 1) & (C.yy > 80) & (C.yy < 112)
    lado_m &= (C.xx > XL0 - 3) & ~falta
    C.pieza(lado_m, C.color(np.clip(0.12 + (np.random.RandomState(8).rand(C.h, C.w) - 0.5) * 0.2, 0, 1), MORTERO, dither=0.4), perfil=MORTERO[7])
    for m_, u0, u1, v0, v1 in lad_l:
        m_ = m_ & lado_m
        if not m_.any(): continue
        I = C.I_borde(m_, R=1.6, spec=0.05) * 0.3 + 0.32 + (ruido - 0.5) * 0.06
        C.pieza(m_, C.color(np.clip(I * rl.uniform(0.85, 1.08), 0, 1), LADR, dither=0.35))
        C.oscurece(_borde_hacia(m_, 0, 1, 1), 0.78); C.oscurece(_borde_hacia(m_, 1, 0, 1), 0.85)   # cantos de abajo y del fondo en sombra
        ar_ = _borde_hacia(m_, 0, -1, 1)                                                # canto de arriba: un brillo frío, apagado
        ys_, xs_ = np.where(ar_)
        for xx_ in sorted(set(xs_)):
            if rl.random() < 0.55: C.px([(xx_, ys_[xs_ == xx_].min())], LADR[3])
        if rl.random() < 0.5:                                                           # algún poro
            px_, py_ = P((u0 + u1) / 2 + rl.uniform(-0.15, 0.15), (v0 + v1) / 2)
            if m_[int(py_), int(px_)]: C.px([(px_, py_)], LADR[7])
    C.tinte(lado_m, "#3a3c5a", 0.12)                                                    # luz fría del cielo en la cara en sombra
    C.oscurece(lado_m & (C.xx < XL0 + 1.4) & (ruido < 0.5), 0.88)                        # hollín pegado a la esquina
    C.oscurece(lado_m & (ruido < np.clip((92 - C.yy + (C.xx - XL0) * 1.3) / 18, 0, 0.7)), 0.8)

    for l in ladrillos: l[0] &= ~falta
    for px_, py_, esq in [(36, 92, 1), (82, 98, 3), (56, 106, 2), (26, 106, 0), (92, 86, 0)]:                     # desconchones grandes en las esquinas
        l = min(ladrillos, key=lambda l: (l[1] - 0.5 > px_ or l[2] + 0.5 < px_ or l[3] - 1 > py_ or l[4] + 1 < py_, abs((l[1] + l[2]) / 2 - px_)))
        x0, x1, y0, y1 = l[1:5]
        ex, ey = (x0, y0) if esq == 0 else (x1, y0) if esq == 1 else (x1, y1) if esq == 2 else (x0, y1)
        rx_, ry_ = rp.uniform(5.0, 5.8), rp.uniform(3.4, 3.9)
        l[5] = (ex, ey, rx_, ry_); l[0] &= ~C.elipse(ex, ey, rx_ * 0.55, ry_ * 0.55)        # la punta de la esquina se ha ido del todo
    union = np.zeros((C.h, C.w), bool)
    for l in ladrillos: union |= l[0]
    muro = ndimage.binary_closing(union, iterations=3) & ~falta
    casco = ndimage.binary_closing(union, iterations=4)
    hundido = muro & ~union & (ndimage.distance_transform_edt(casco) < 2.2)           # en el contorno el mortero queda hundido: la silueta se quiebra
    muro &= ~(hundido & (C.xx < XL0 - 4))                                             # en la esquina con el lateral no: ahí sigue la pared
    muro |= ~falta & (C.xx > XL0 - 4) & (C.xx < XL0 + 0.5) & (C.yy > 80) & (C.yy < 113)
    muro |= ~falta & (C.yy > 77) & (C.yy < 86) & (C.xx > 17) & (C.xx < XL0) & ndimage.binary_dilation(losa_f, iterations=4) & ~losa_f   # bajo la losa no se ve el fondo
    Im = np.clip(0.55 + (np.random.RandomState(7).rand(C.h, C.w) - 0.5) * 0.35, 0, 1)
    C.pieza(muro, C.color(Im, MORTERO, dither=0.4), perfil=MORTERO[7])
    C.oscurece(muro & ~union & np.roll(union, 1, axis=0), 0.72)                          # la junta queda hundida bajo el ladrillo de arriba
    for m, x0, x1, y0, y1, mella in ladrillos:
        if not m.any(): continue
        tono = rp.uniform(0.8, 1.06)
        I = C.I_borde(m, R=2.4, spec=0.12) * 0.62 + 0.3 * C._I(np.zeros_like(C.xx) - 0.1, np.zeros_like(C.xx) - 0.2, np.ones_like(C.xx))
        I = I + (ruido - 0.5) * 0.05
        C.pieza(m, C.color(np.clip(I * tono, 0, 1), LADR, dither=0.35))
        if rp.random() < 0.3: C.tinte(m & C.elipse(rp.uniform(x0, x1), rp.uniform(y0, y1), 4, 2.5) & (ruido < 0.7), "#4a2224", 0.35)   # ladrillo requemado
        arriba = _borde_hacia(m, 0, -1, 1)                                                # la arista de arriba, con la luz a trozos
        ys_, xs_ = np.where(arriba); on = rp.random() < 0.6
        for xx_ in sorted(set(xs_)):
            if rp.random() < 0.28: on = not on
            if on:
                yy_ = ys_[xs_ == xx_].min(); C.px([(xx_, yy_)], LADR[0] if rp.random() < 0.6 else LADR[1])
        C.oscurece(_borde_hacia(m, 0, 1, 1), 0.8)
        for _ in range(int((x1 - x0) / 6)):                                              # poros del barro cocido, con su labio de luz
            px_, py_ = rp.uniform(x0 + 1.5, x1 - 1.5), rp.uniform(y0 + 1.6, y1 - 1.4)
            if m[int(py_), int(px_)]:
                C.px([(px_, py_)], LADR[6]); C.px([(px_ + 1, py_ + 1)], LADR[1]) if rp.random() < 0.5 else None
        if mella is not None:                                                             # desconchón: mordisco que enseña el barro de dentro
            ex, ey, rx_, ry_ = mella
            hueco = C.elipse(ex, ey, rx_, ry_) & m
            if hueco.any():
                Ih = C._I((C.xx - ex) / rx_ * -1, (C.yy - ey) / ry_ * -1, np.ones_like(C.xx) * 0.8)   # cóncavo: se alumbra la pared de abajo a la derecha
                C.pieza(hueco, C.color(np.clip(Ih * 0.9, 0, 1), LADR_HUECO, dither=0.35))
                C.oscurece(_borde_hacia(hueco, 0, 1, 1) & ~_borde_hacia(m, 0, 1, 1), 1.0)
                lab_ = ndimage.binary_dilation(hueco) & m & ~hueco                        # el canto roto, con luz
                C.rgb[lab_ & (C.xx > ex - 0.5) & (C.yy > ey - 0.5)] = rgb(LADR[1])
    for m, x0, x1, y0, y1, mella in ladrillos:                                            # el borde roto de la esquina comida
        r_ = m & ndimage.binary_dilation(falta, iterations=2)
        C.oscurece(r_, 0.75)
    hollin = muro & (ruido < np.clip((96 - C.yy) / 20, 0, 0.75))                         # hollín que se aclara hacia abajo
    C.oscurece(hollin, 0.78)
    for x, y0, L in [(43, 82, 12), (58, 82, 18), (76, 82, 9)]:                           # churretes de hollín
        for k in range(L):
            if ruido[y0 + k, x] < 0.8 - k / L * 0.6: C.oscurece(C.elipse(x + math.sin(k * 0.7) * 0.6, y0 + k, 1.2, 0.8) & muro, 0.82)

    # ---- el remate: una losa vieja de piedra con el canto mellado, muescas y trozos saltados (geometría de arriba)
    losa = losa_f | lado_l
    # sombra irregular de la losa sobre la primera fila de ladrillos y sobre el lateral
    cols = np.where(losa_f.any(axis=0))[0]
    for x in cols:
        yb_ = np.where(losa_f[:, x])[0].max()
        prof = 2.2 + 1.3 * math.sin(x * 0.37) + 0.9 * math.sin(x * 0.11 + 2) + rp.uniform(-0.6, 0.6)
        if x > XL0: prof += 1.5                                                              # el lateral queda más metido bajo el vuelo
        for yy_ in range(yb_ + 1, min(128, yb_ + 1 + int(prof + 2.5))):
            if muro[yy_, x] or union[yy_, x] or lado_m[yy_, x]:
                C.rgb[yy_, x] = (C.rgb[yy_, x] * (0.55 if yy_ - yb_ <= prof else 0.78)).astype(np.uint8)
    yb = ybf
    canto = losa_f & ~arriba; lado = lado_l
    C.pieza(arriba, C.color(np.clip(Isup, 0, 1), LOSA, dither=0.3), perfil=LOSA[8])
    Ic = C.I_borde(canto, R=2.4, spec=0.1) * 0.4 + 0.08 - np.clip((C.yy - 74) / 40, 0, 0.1) + (ruido - 0.5) * 0.12
    C.pieza(canto, C.color(np.clip(Ic, 0, 1), LOSA, dither=0.3), perfil=LOSA[8])
    # el canto lateral: de cara a la derecha, lejos de la luz; más oscuro y más frío, con su textura de piedra
    Il = C.I_borde(lado, R=2.0, spec=0.0) * 0.16 - 0.02 + (ruido - 0.5) * 0.1 - np.clip((C.xx - 112) / 60, 0, 0.06)
    C.pieza(lado, C.color(np.clip(Il, 0, 1), LOSA, dither=0.3), perfil=LOSA[8])
    C.tinte(lado, "#30345a", 0.12)
    esq = lado & ~np.roll(lado, 1, axis=1) & (C.yy > 71.5)                                  # la esquina vertical entre canto y lateral, a trozos
    ys_, xs_ = np.where(esq)
    for k in range(len(xs_)):
        if rp.random() < 0.6: C.px([(xs_[k] - 1, ys_[k])], LOSA[4])
    ysl, xsl = np.where(lado & ~np.roll(lado, 1, axis=0))                                    # la arista de arriba del lateral: la luz de la cara de arriba, a trozos
    for k in range(len(xsl)):
        if rp.random() < 0.7: C.px([(xsl[k] - 1, ysl[k] - 1)], LOSA[1] if rp.random() < 0.6 else LOSA[2])
        if rp.random() < 0.5: C.px([(xsl[k], ysl[k])], LOSA[5])
    for cx_, cy_, rx_, ry_ in [(116.4, 70.2, 1.6, 1.4), (120.2, 64.4, 1.2, 1.2)]:            # desconchones del lateral
        h_ = C.elipse(cx_, cy_, rx_, ry_) & lado
        C.oscurece(h_ & (C.yy < cy_), 0.7); C.px([(cx_, cy_ + ry_ - 0.4)], LOSA[5])
    for _ in range(14):                                                                      # poros del lateral
        px_, py_ = rp.uniform(112, 122), rp.uniform(60, 80)
        if lado[int(py_), int(px_)]: C.px([(px_, py_)], LOSA[8]) if rp.random() < 0.6 else C.px([(px_, py_)], LOSA[5])
    C.trazo([(114.6, 74.6), (116.4, 72.0), (118.6, 71.0)], LOSA[8], solo=lado)               # grieta
    for x in np.arange(9, 112):                                                              # arista gastada: luz a trozos
        y = 71.4 + 0.5 * math.sin((x + 4.5) * 0.21) + 0.35 * math.sin((x + 4.5) * 0.53 + 1.3)
        mord = any(abs(x - cx_) < rx_ for cx_, rx_ in MORD)
        if not mord and rp.random() < 0.8: C.px([(x, y - 1)], LOSA[1] if rp.random() < 0.7 else LOSA[0])
        if rp.random() < 0.6: C.px([(x, y + 0.6)], LOSA[6])
    for cx_, rx_ in MORD:                                                                    # dentro del mordisco: piedra rota, luz abajo
        for x in range(int(cx_ - rx_) + 1, int(cx_ + rx_)):
            y = 71.4 - 1.6 * max(0, 1 - ((x + 0.5 - cx_) / rx_) ** 2)
            C.px([(x, y)], LOSA[6]); C.px([(x, y + 1.2)], LOSA[3])
    # el canto de abajo: cada muesca y cada trozo saltado enseña la piedra rota, con luz en su pared de abajo
    fondo_c = canto & ~np.roll(canto, -1, axis=0)
    C.rgb[fondo_c] = rgb(LOSA[7])
    for cx_, cy_, rx_, ry_ in [(92, 78.8, 2.6, 1.8), (62, 79.4, 4.0, 2.0), (42.4, 79.6, 2.0, 1.4), (103.4, 80.0, 1.6, 1.0), (28.6, 80.6, 1.6, 0.9)]:
        h_ = C.elipse(cx_, cy_ - 1.2, rx_ + 0.8, ry_ + 0.8) & canto
        C.oscurece(h_ & (C.yy < cy_ - 1.0), 0.7)
        C.trazo([(cx_ - rx_ + 0.6, cy_ - ry_ - 1.2), (cx_ + rx_ - 0.4, cy_ - ry_ - 1.0)], LOSA[7], solo=canto)
    for cx_, cy_, rx_, ry_ in [(32, 76.2, 2.6, 1.6), (79, 75.0, 2.0, 1.4), (104, 76.4, 2.4, 1.5), (16, 76.6, 1.8, 1.2)]:   # desconchones del canto
        h_ = C.elipse(cx_, cy_, rx_, ry_) & canto
        C.oscurece(h_ & (C.yy < cy_), 0.62); C.oscurece(h_ & (C.yy >= cy_), 0.86)
        C.trazo([(cx_ - rx_ + 1, cy_ + ry_ - 0.4), (cx_ + rx_ - 0.6, cy_ + ry_ - 0.6)], LOSA[2], solo=canto)
    for pts in [[(32, 75), (29, 73.4), (26, 74.6)], [(79, 74), (82, 72.6)], [(44, 66.6), (47, 68.6), (46, 70.4)], [(88, 67), (91, 69.4)],
                [(62, 77.4), (64, 75), (67, 74.4)], [(52, 73), (54.6, 75.6)]]:                                                     # grietas
        C.trazo(pts, LOSA[7], solo=losa_f); C.trazo([(x + 1, y + 0.6) for x, y in pts], LOSA[1], solo=losa_f)
    for _ in range(30):                                                                      # poros y aristas claras por todo el canto
        px_, py_ = rp.uniform(10, 111), rp.uniform(73, 79.5)
        if not canto[int(py_), int(px_)]: continue
        if rp.random() < 0.55:
            C.px([(px_, py_)], LOSA[7]); C.px([(px_ + 1, py_ + 1)], LOSA[2])                 # poro: hoyito con su labio de luz abajo
        else:
            C.px([(px_, py_), (px_ + 1, py_)], LOSA[2]); C.px([(px_, py_ + 1), (px_ + 1, py_ + 1)], LOSA[6])   # arista clara con su sombra
    ys, xs = np.where(arriba)
    for _ in range(30):
        k = rp.randrange(len(xs)); C.px([(xs[k], ys[k])], rp.choice([LOSA[6], LOSA[7], LOSA[2], "#9a8e8a"]))
    C.oscurece(arriba & (C.xx > 40) & (C.xx < 90) & (C.yy < 70), 0.85)                     # hollín
    C.oscurece(arriba & (C.xx > 46) & (C.xx < 84) & (C.yy < 68) & (ruido < 0.5), 0.85)
    C.oscurece(arriba & (ndimage.distance_transform_edt(~boca) < 2.6) & (ruido < 0.7), 0.85)   # el tizne del borde de la boca
    C.tinte(arriba & C.elipse(51, 67, 8, 3.2), "#f27a22", 0.3); C.tinte(arriba & C.elipse(77, 67, 8, 3.2), "#f27a22", 0.3)   # las grietas alumbran la losa
    C.tinte(arriba & C.elipse(64, 67, 20, 3.6), "#e0601a", 0.12)

    # ---- manos agarradas al borde: una sola pieza (dorso, nudillos, dedos cerrados sobre la arista y pulgar),
    # cada dedo un cilindro con su luz arriba a la izquierda; las uñas se curvan sobre el canto
    for d in (-1, 1):
        hx = 64 + d * 26
        mano = np.zeros((C.h, C.w), bool); Im = np.zeros((C.h, C.w)); quien = np.full((C.h, C.w), -1)
        def pon(m_, I_, q):
            mano[m_] = True; Im[m_] = I_[m_]; quien[m_] = q
        pon(C.elipse(hx + d * 0.6, 67.0, 6.4, 3.0), 0.3 + 0.75 * C.I_esfera(hx - 1.6, 65.6, 7.4, 3.6, spec=0.25), 0)
        ubs = []
        for k in range(4):
            fx = hx - 5.6 + k * 3.75; sesgo = (k - 1.5) * 0.7; largo = (4.4, 5.0, 5.0, 4.2)[k if d < 0 else 3 - k]
            a, b = (fx, 71.0), (fx + sesgo, 71.0 + largo)
            pon(C.capsula(a, b, 1.95, 1.5), (0.45 + 0.55 * C.I_cil(a, b, 1.95, spec=0.35)) * np.clip(1.1 - (C.yy - 70) * 0.08, 0.55, 1), k + 1)
            pon(C.elipse(fx - sesgo * 0.3, 69.8, 2.1, 1.8), 0.3 + 0.75 * C.I_esfera(fx - 0.9, 69.0, 2.2, 1.9, spec=0.5), k + 1)   # nudillo
            ubs.append((fx, b))
        pul = ((hx - d * 5.8, 65.6), (hx - d * 9.0, 68.4))                                    # pulgar por encima, hacia dentro
        pon(C.capsula(*pul, 1.9, 1.5), C.I_cil(*pul, 1.9, spec=0.3), 9)
        C.pieza(mano, C.color(np.clip(Im * 0.75 + 0.28, 0, 1), HOLLIN_M, dither=0.2), perfil=HOLLIN_M[7])
        izq = np.roll(quien, 1, axis=1)
        sep = mano & (quien > 0) & (quien < 9) & (izq > 0) & (izq < 9) & (izq != quien) & (C.yy > 70.4)
        C.rgb[sep] = rgb(HOLLIN_M[5])                                                       # el hueco entre dedo y dedo
        bajo = mano & (quien > 0) & (quien < 9) & (np.roll(quien, 1, axis=0) == 0) & (np.abs(C.xx - hx) < 4.5)
        C.tinte(bajo, "#1e1826", 0.4)                                                        # pliegue entre dorso y nudillos
        C.tinte(_borde_hacia(mano, 0, -1, 1), "#f28a32", 0.35)                               # la llama alumbra el dorso por arriba
        for k, (fx, (bx_, by_)) in enumerate(ubs):
            C.px([(fx - 1.0, 68.8), (fx, 68.6)], HOLLIN_M[0]); C.px([(fx - 1.2, 69.8)], HOLLIN_M[1])   # brillo del nudillo
            C.px([(fx - 0.9 + (bx_ - fx) * 0.5, 72.8)], HOLLIN_M[1])                          # luz de la falange
            una = C.poly(curva([(bx_ - 1.3, by_ - 0.6), (bx_ + 1.3, by_ - 0.6), (bx_ + 1.2, by_ + 1.4), (bx_ + 0.6, by_ + 3.0),
                                (bx_ - 0.2, by_ + 3.6), (bx_ - 0.1, by_ + 2.2), (bx_ - 1.1, by_ + 0.9)], 4))
            C.pieza(una, C.color(np.clip(1.0 - (C.xx - bx_ + 1.3) * 0.16 - (C.yy - by_) * 0.12, 0, 1), CUERNO, dither=0))
        C.trazo([(hx - 3.6, 65.4), (hx + 2.6, 65.0)], HOLLIN_M[1], solo=mano)                 # tendones del dorso
    # chispas
    for x, y, c in [(40, 12, "#ffb43c"), (90, 18, "#ffe27a"), (36, 24, "#f2701f"), (96, 6, "#ffb43c"), (72, 0, "#cc3a1a"), (46, 3, "#ffe27a")]:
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
    # la cara cosida, de dibujo y con susto (le dan miedo las chispas): dos parches de fieltro claro cosidos al
    # saco, desparejados (uno grande y redondo, otro más chico y caído), con un botón oscuro de iris que mira de
    # reojo y el corte de arriba subiendo hacia el centro, de preocupación. Boca cosida en zigzag, temblona.
    FIEL = ("#fff4dc", "#eadcb8", "#c4ac84")
    BOTON = ["#6a5a50", "#3e322c", "#261c18", "#16100c", "#0c0806"]
    HILO, HILO_C = "#2a1a0e", "#f0e2bc"
    for x0, y0, rx, ry, s in ((56.8, 35.0, 5.8, 5.2, 1), (71.8, 35.8, 4.6, 4.3, -1)):
        for a in (0.1, 0.95, 1.6, 2.25, 3.05):                                   # cinco puntadas que cosen el parche al saco
            c_, s_ = math.cos(a), math.sin(a)
            C.trazo([(x0 + c_ * (rx + 0.5), y0 + s_ * (ry + 0.5)), (x0 + c_ * (rx + 1.9), y0 + s_ * (ry + 1.9))], HILO, solo=saco)
        C.oscurece(C.elipse(x0 + 0.8, y0 + 1.0, rx + 0.9, ry + 0.9) & saco, 0.82)   # el parche abulta y echa sombra
        # iris pequeño en mucho blanco: el susto; mira de reojo hacia abajo, hacia el mago y sus chispas
        ojo_dibujo(C, x0, y0, rx, ry, BOTON, s, ceno=0.04, inclina=-0.3, blanco=FIEL, linea="#2a1a10",
                   pupila="#0c0604", mira=(-rx * 0.22, ry * 0.08), solo=saco, iris_t=0.66, pupila_t=0.0)
        # el botón: dos agujeros con la hebra clara, que es lo que lo hace botón y no ojo
        bx, by = x0 - rx * 0.22 + s * rx * 0.08, y0 + ry * 0.2
        C.px([(bx - 0.8, by + 0.6), (bx + 0.8, by + 0.6)], "#7a6450")
    # boca cosida: una hebra gruesa y oscura en zigzag que tiembla y cae por las puntas (miedo), con los
    # agujeros de la aguja hundidos y la luz en cada vuelta del hilo
    zz = [(55.2 + k * 3.0, (40.8 if k % 2 == 0 else 44.4) + 0.06 * (k - 3) ** 2) for k in range(7)]
    raja = curva([(56, 42.9), (60, 42.3), (64, 42.8), (68, 42.3), (72.6, 42.9)], 4, cerrada=False)
    C.trazo(raja, "#2a1a0e", solo=saco)                                          # la costura del saco, cerrada
    for x, y in zz: C.oscurece(C.elipse(x + 0.3, y + 0.4, 1.1, 0.9) & saco, 0.72)    # el saco se frunce en cada puntada
    for a, b in zip(zz, zz[1:]):
        C.trazo([(a[0] + 0.8, a[1] + 0.8), (b[0] + 0.8, b[1] + 0.8)], "#3a2614", solo=saco)   # sombra de la hebra
        C.trazo([a, b], "#e2cc98", solo=saco)
        C.px([(a[0] * 0.6 + b[0] * 0.4, a[1] * 0.6 + b[1] * 0.4)], "#fff2cc")     # brillo de la hebra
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
# Rampas de hoja seca con más fondo: las hojas que quedan dentro de los huecos o abajo a la derecha
# tienen que poder bajar hasta el marrón casi negro del interior del montón.
HOJA_SECA = [tonos(R["hoja_o"] + ["#43200e", "#24120a"], 11), tonos(R["hoja_r"] + ["#361410", "#1e0c0a"], 11),
             tonos(R["hoja_m"] + ["#30200f", "#1a1008"], 11)]
GARGANTA = tonos(["#7a3a16", "#4e220c", "#2c1206", "#160804", "#070302"], 9)
RAMA = tonos(["#f4d29a", "#d29c5e", "#a8703c", "#7e4e28", "#56321a", "#36200e", "#1c0f06"], 10)


def hoja_seca(C, x, y, ang, L, W, ramp, rnd, luz=1.0, forma="oval", rabillo=True, plano=1.0):
    """Hoja seca de verdad: contorno roto y rizado, abombada sobre el nervio, con nervios y rabillo.
    plano < 1 aplasta la hoja en vertical (hojas tumbadas en el suelo, vistas de lado)."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + (sa * u + ca * v) * plano)
    pico = rnd.uniform(0.35, 0.5); n = max(6, int(L))
    lados = []
    for lado in (1, -1):
        pts = []
        for k in range(1, n):
            t = k / n
            w = W * (math.sin(math.pi * min(1, t / (2 * pico))) if t < pico else math.sin(math.pi * (0.5 + (t - pico) / (2 * (1 - pico))))) ** 0.8
            if forma == "lobulada": w *= 0.7 + 0.3 * abs(math.cos(t * math.pi * 3.5))
            if rnd.random() < 0.22: w *= rnd.uniform(0.35, 0.7)                 # mordisco seco en el borde
            pts.append(P(-L / 2 + t * L, lado * w))
        lados.append(pts)
    pts = [P(-L / 2, 0)] + lados[0] + [P(L / 2, 0)] + lados[1][::-1]
    m = C.poly(pts)
    if not m.any(): return None
    dx, dy = C.xx - x, (C.yy - y) / plano
    u = dx * ca + dy * sa; v = -dx * sa + dy * ca
    # normal: plano inclinado + pliegue en el nervio + bordes que se rizan + punta que se levanta
    tx, ty = rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.3)
    pliegue = rnd.choice((-1, 1)) * rnd.uniform(0.3, 0.7)
    s = np.sign(v) * pliegue + 1.4 * np.clip(np.abs(v) / W, 0, 1) ** 3 * np.sign(v)
    tl = 0.5 * np.clip(u / L * 2, -1, 1) ** 3
    nx = tx + s * -sa + tl * ca; ny = ty + s * ca + tl * sa
    I = C._I(nx, ny, np.ones_like(nx), spec=0.12)
    I = np.clip(I * 0.55 + luz * 0.55 - 0.05, 0, 1)
    C.pieza(m, C.color(I, ramp, dither=0.3), perfil=ramp[8])
    # nervio central (un poco curvo) y nervios laterales; oscurecen el tono de debajo, así siguen la luz
    curv = rnd.uniform(-0.6, 0.6)
    rib = m & (np.abs(v - curv * (u / L * 2) ** 2) < 0.55) & (u < L * 0.45)
    C.oscurece(rib, 0.62)
    if L >= 9:
        for t in (-0.2, 0.05, 0.28):
            for lado in (1, -1):
                u0 = t * L
                vena = m & (np.abs((v * lado) - (u - u0) * 0.9) < 0.5) & (v * lado > 0.6) & (v * lado < W * 0.8)
                C.oscurece(vena, 0.8)
    # borde rizado: el canto que se levanta pilla luz por arriba a la izquierda
    borde = m & ~ndimage.binary_erosion(m) & ((C.xx - x) * LIGHT[0] + (C.yy - y) * LIGHT[1] > 0)
    if luz > 0.5: C.tinte(borde, ramp[1], 0.45)
    if rabillo:
        a = P(-L / 2, 0); b = P(-L / 2 - rnd.uniform(2, 3.5), rnd.uniform(-1.2, 1.2))
        C.trazo([a, b], ramp[8 if luz > 0.5 else 9]); C.px([b], ramp[5])
    return m


def ramita(C, pts, r0, r1, nudos=(), ramp=None, rnd=None):
    """Ramita seca de una pieza: cilindro que adelgaza con la cara iluminada a la izquierda y la de sombra a la
    derecha, vetas de corteza a lo largo, nudos oscuros con su brillo y la punta tronchada en astillas."""
    ramp = ramp or RAMA
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); n = len(pts) - 1
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        ra = r0 + (r1 - r0) * k / n; rb = r0 + (r1 - r0) * (k + 1) / n
        mk = C.capsula(a, b, ra, rb)
        dx, dy = b[0] - a[0], b[1] - a[1]; Lg = math.hypot(dx, dy) + 1e-6; px, py = -dy / Lg, dx / Lg
        if px * LIGHT[0] + py * LIGHT[1] < 0: px, py = -px, -py                    # (px, py) mira a la luz
        tt = np.clip(((C.xx - a[0]) * dx + (C.yy - a[1]) * dy) / (Lg * Lg), 0, 1); r = ra + (rb - ra) * tt
        s = np.clip(((C.xx - a[0]) * px + (C.yy - a[1]) * py) / r, -1, 1)          # 1 = canto de luz, -1 = sombra
        Ik = 0.42 + 0.4 * s - 0.2 * np.clip(-s - 0.4, 0, 1) + 0.25 * np.exp(-((s - 0.45) / 0.22) ** 2)
        I[mk & ~m] = Ik[mk & ~m]; m |= mk
    # punta tronchada: astillas de largo distinto, madera clara por dentro
    a, b = pts[-2], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; Lg = math.hypot(dx, dy); ux, uy = dx / Lg, dy / Lg
    px_, py_ = -uy, ux
    for off, largo in ((-0.8 * r1, 2.8), (0.05, 1.2), (0.8 * r1, 3.8)):
        base = (b[0] + px_ * off - ux, b[1] + py_ * off - uy); tip = (base[0] + ux * (largo + 1) + px_ * off * 0.4, base[1] + uy * (largo + 1) + py_ * off * 0.4)
        mk = C.capsula(base, tip, 0.7, 0.15); I[mk & ~m] = 0.62; m |= mk
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.25), perfil=ramp[-2])
    # vetas de corteza: rayas finas a lo largo del palo, más marcadas en la cara de sombra
    for (a, b) in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; Lg = math.hypot(dx, dy) + 1e-6; px, py = -dy / Lg, dx / Lg
        if px * LIGHT[0] + py * LIGHT[1] > 0: px, py = -px, -py                    # (px, py) apunta a la sombra
        for t0, off, l, c in ((0.05, 0.9, 0.35, 7), (0.55, 1.0, 0.3, 7), (0.3, -0.1, 0.22, 5), (0.7, -0.6, 0.2, 4)):
            p = (a[0] + dx * t0 + px * off, a[1] + dy * t0 + py * off)
            C.trazo([p, (p[0] + dx * l, p[1] + dy * l)], ramp[c], solo=m)
    for (nx_, ny_, rn) in nudos:                                                # nudo: bulto oscuro, ojo hundido y brillo
        kn = C.elipse(nx_, ny_, rn, rn * 0.8, rot=0.4)
        C.pieza(kn, C.color(np.clip(C.I_esfera(nx_ - 0.3, ny_ - 0.3, rn, rn * 0.8, spec=0.6) * 0.72 + 0.04, 0, 1), ramp, dither=0), perfil=ramp[-1])
        C.pieza(C.elipse(nx_ + 0.4, ny_ + 0.35, rn * 0.42, rn * 0.34), plano_color(C, ramp[-1]))
        C.px([(nx_ - rn * 0.45, ny_ - rn * 0.5)], ramp[0])
    return m


# rampas de hoja seca para el montón: las tres comparten el mismo valor en cada escalón (del amarillo pálido
# del canto encendido al granate casi negro de la base), así la luz se lee por valor y el color solo varía el matiz
MONTON_O = tonos(["#fff4c4", "#ffe08a", "#f6bc52", "#e49434", "#c46e26", "#9a4c1e", "#743218", "#522014", "#381410", "#240b0c", "#150609"], 12)
MONTON_R = tonos(["#fff0c4", "#ffd68e", "#f4aa68", "#dc7c48", "#bc5634", "#963a28", "#722820", "#521a1a", "#381214", "#240a10", "#150609"], 12)
MONTON_M = tonos(["#fff0c0", "#f4d68e", "#deb062", "#c28e48", "#a06c36", "#7c4e28", "#5c361e", "#422418", "#2e1614", "#1c0c0e", "#120609"], 12)
FONDO_M = tonos(["#6a3418", "#4a2010", "#32140c", "#200c0a", "#130608", "#0a0306"], 8)
GARG = tonos(["#6e2a16", "#521c10", "#38120c", "#240a08", "#140506", "#090203"], 9)


def _luz_cupula(C):
    """Valor del conjunto: cúpula encendida arriba a la izquierda, medios en el centro y granate casi negro
    hacia la derecha y la base. Es lo que manda; cada hoja solo añade un poco de su propia forma."""
    nx = (C.xx - 60) / 68; ny = (C.yy - 66) / 46
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.03, 1))
    n = np.sqrt(nx * nx + ny * ny + nz * nz)
    d = np.clip((nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]) / n, 0, 1)
    base = 1 - 0.5 * np.clip((C.yy - 68) / 22, 0, 1) ** 1.3
    return np.clip((0.08 + d * 0.85) * base, 0, 0.76)


def hoja_grande(C, G, x, y, ang, L, W, ramp, rnd, plano=1.0, mordisco=True, forma="oval", rabillo=True, extra=0.0):
    """Hoja seca grande y legible: contorno curvo con punta, nervio central claro, rabillo, algún borde mordido y
    el perfil oscuro allí donde monta sobre la de atrás. Su valor sale de la cúpula G más un poco de su pliegue."""
    ca, sa = math.cos(ang), math.sin(ang)
    bend = rnd.uniform(-0.12, 0.12) * L                                        # la hoja seca se arquea un poco
    P = lambda u, v: (x + ca * u - sa * (v + bend * (u / L * 2) ** 2), y + (sa * u + ca * (v + bend * (u / L * 2) ** 2)) * plano)
    pico = rnd.uniform(0.36, 0.46); ex = math.log(0.5) / math.log(pico)
    perfil_w = []
    for k in range(1, 9):
        t = k / 9
        w = math.sin(math.pi * t ** ex) ** 0.85
        if forma == "lobulada": w *= 0.72 + 0.28 * abs(math.cos(t * math.pi * 2.5))
        perfil_w.append((t, w * W))
    asim = rnd.uniform(0.85, 1.1)
    ctrl = [P(-L / 2, 0)] + [P(-L / 2 + t * L, w * asim) for t, w in perfil_w] + [P(L / 2, 0)] + \
           [P(-L / 2 + t * L, -w) for t, w in perfil_w[::-1]]
    m = C.poly(curva(ctrl, 4))
    if mordisco and rnd.random() < 0.6:                                        # bocado seco en el borde
        t = rnd.uniform(0.25, 0.75); lado = rnd.choice((-1, 1)); w = dict(perfil_w).get(t, W * 0.9)
        cx_, cy_ = P(-L / 2 + t * L, lado * W * 1.0)
        m &= ~C.elipse(cx_, cy_, rnd.uniform(1.6, 2.4), rnd.uniform(1.2, 1.8), rot=ang)
    if not m.any(): return None
    dx, dy = C.xx - x, (C.yy - y) / plano
    u = dx * ca + dy * sa; v = -dx * sa + dy * ca - bend * np.clip(u / L * 2, -1, 1) ** 2
    # cada mitad de la hoja se inclina a un lado del nervio; el borde se riza hacia arriba
    pl = rnd.choice((-1, 1)) * rnd.uniform(0.35, 0.6)
    s = np.sign(v) * pl + 1.2 * np.clip(np.abs(v) / W, 0, 1) ** 3 * np.sign(v)
    tx, ty = rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.2)
    local = C._I(tx + s * -sa, ty + s * ca, np.ones_like(s)) - 0.62
    I = np.clip(0.04 + G * 0.94 + local * 0.32 + extra, 0, 1)
    Gc = float(np.mean(G[m])) if np.ndim(G) else G
    oscuro = lambda k: ramp[int(min(len(ramp) - 1, round((1 - (0.04 + Gc * 0.94)) * (len(ramp) - 1)) + k))]
    C.pieza(m, C.color(I, ramp, dither=0.22), perfil=oscuro(4))
    # canto encendido: el borde de la hoja que mira a la luz
    borde = m & ~ndimage.binary_erosion(m) & ((dx * LIGHT[0] + dy * LIGHT[1]) > 0.5)
    C.rgb[borde] = C.color(np.clip(I + 0.16, 0, 1), ramp, dither=0)[borde]
    # nervio central, algo más claro que la lámina y un pelo curvo; dos pares de nervios laterales muy suaves
    rib = m & (np.abs(v) < 0.55) & (u < L * 0.47) & ~borde
    C.rgb[rib] = C.color(np.clip(I + 0.2, 0, 1), ramp, dither=0)[rib]
    if L >= 12:
        for t in (-0.15, 0.12):
            for lado in (1, -1):
                vena = m & (np.abs(v * lado - (u - t * L) * 0.8) < 0.45) & (v * lado > 0.9) & (v * lado < W * 0.7) & ~rib & ~borde
                C.rgb[vena] = C.color(np.clip(I - 0.09, 0, 1), ramp, dither=0)[vena]
    if rabillo:
        a = P(-L / 2 + 0.5, 0); lr = rnd.uniform(2.5, 3.5); e = rnd.uniform(-0.25, 0.25)
        b = (a[0] - (ca + sa * e) * lr, a[1] - (sa - ca * e) * lr * plano)
        C.trazo([a, b], oscuro(2)); C.px([b], oscuro(1))
    return m


def hoja_arco(C, G, linea, grueso, ramp, sombra_en=None, sombra=2, claro=0.0):
    """Hoja curvada vista de canto (párpados y labios): lámina que adelgaza a las puntas, canto encendido
    arriba, cara de abajo en sombra, y la sombra que echa debajo sobre lo que tapa (sombra_en)."""
    pts = curva(linea, 8, cerrada=False); N = len(pts)
    arr, aba = [], []
    for i, p in enumerate(pts):
        q0, q1 = pts[max(0, i - 1)], pts[min(N - 1, i + 1)]
        dx, dy = q1[0] - q0[0], q1[1] - q0[1]; Lg = math.hypot(dx, dy) + 1e-6
        nx, ny = dy / Lg, -dx / Lg                                             # normal hacia arriba
        if ny > 0: nx, ny = -nx, -ny
        g = grueso * (math.sin(math.pi * i / (N - 1)) ** 0.55) + 0.3
        arr.append((p[0] + nx * g * 0.5, p[1] + ny * g * 0.5)); aba.append((p[0] - nx * g * 0.5, p[1] - ny * g * 0.5))
    m = C.poly(arr + aba[::-1])
    # posición dentro del grosor: 0 arriba, 1 abajo
    dist_arr = ndimage.distance_transform_edt(~C.poly(arr + [(arr[-1][0], arr[-1][1] - 9), (arr[0][0], arr[0][1] - 9)]))
    s = np.clip(dist_arr / (grueso + 0.01), 0, 1)
    I = np.clip(G * 0.6 + 0.45 - s * 0.55 + claro, 0, 1)
    if sombra_en is not None:                                                  # sombra que echa sobre lo de debajo
        bajo = np.zeros_like(m)
        for k in range(1, sombra + 1): bajo |= np.roll(m, k, axis=0)
        C.oscurece(bajo & ~m & sombra_en, 0.5)
    C.pieza(m, C.color(I, ramp, dither=0.15), perfil=ramp[9])
    C.trazo(arr[2:-2], ramp[0] if claro >= 0 else ramp[2], solo=m)            # canto encendido
    C.trazo([(p[0], p[1] + 0.2) for p in pts[3:-3]], ramp[4], solo=m)          # nervio
    return m


def hojarasca():
    C = Comp(128, 96); rnd = random.Random(3); rv = random.Random(33)
    G = _luz_cupula(C)
    # el montón: contorno curvo con bultos y la base rota, con hojas que se aplastan contra el suelo
    borde_m = curva([(8, 87), (9, 78), (13, 68), (19, 60), (22, 50), (30, 44), (36, 36), (45, 31), (53, 24), (62, 25),
                           (70, 21), (80, 25), (88, 30), (96, 33), (103, 41), (108, 50), (115, 57), (119, 68), (121, 79),
                           (119, 87), (112, 91), (101, 87.5), (90, 91.5), (78, 87.8), (66, 92), (54, 88), (42, 91.5), (30, 88), (18, 92)], 8)
    monton = C.poly(borde_m)
    hueco_int = np.clip(G * 0.55 + 0.05, 0, 1)
    C.pieza(monton, C.color(hueco_int, FONDO_M, dither=0.5), perfil=FONDO_M[-1])
    # ramitas de la cresta: salen de dentro del montón (se pintan antes que las hojas que las tapan)
    ramita(C, [(34, 30), (28, 26.5), (21, 26.5)], 1.7, 1.1, rnd=rnd)
    ramita(C, [(42, 47), (37, 35), (31.5, 24), (25, 13.5)], 3.2, 1.8, nudos=[(31.2, 20.4, 2.3), (27.6, 15.2, 1.6)], rnd=rnd)
    ramita(C, [(96, 25), (102, 22), (108, 22.5)], 1.6, 1.1, rnd=rnd)
    ramita(C, [(86, 45), (91.5, 32), (96, 22), (101, 12)], 3.2, 1.8, nudos=[(94.4, 27.8, 2.5)], rnd=rnd)
    # zonas de la cara: ahí no se siembran hojas grandes, se enmarcan luego
    cara = [((50, 55.5), (12, 8)), ((78, 55.5), (12, 8)), ((64, 73.5), (21, 8.5))]
    en_cara = lambda x, y, f=1.0: any(((x - c[0]) / (r[0] * f)) ** 2 + ((y - c[1]) / (r[1] * f)) ** 2 < 1 for c, r in cara)
    rampas = [MONTON_O, MONTON_O, MONTON_R, MONTON_M]
    # las hojas: en filas de arriba abajo, como tejas; las de abajo montan sobre las de arriba
    dentro = ndimage.binary_erosion(monton, iterations=2)
    sitios = []
    fila = 0
    for y in np.arange(23, 86, 7.0):
        fila += 1
        for x in np.arange(7 + (fila % 2) * 6.5, 124, 13):
            x2, y2 = x + rnd.uniform(-3, 3), y + rnd.uniform(-2, 2)
            if not dentro[int(min(95, y2)), int(min(127, x2))] or en_cara(x2, y2, 0.8): continue
            sitios.append((y2 + rnd.uniform(-6, 6), x2, y2))
    # la cresta: hojas tendidas a lo largo del contorno, que dan el borde del montón
    acum, prev = 0.0, borde_m[0]
    for p in borde_m[1:]:
        acum += math.hypot(p[0] - prev[0], p[1] - prev[1]); prev = p
        if acum < 10 or p[1] > 78: continue
        acum = 0.0
        cx_, cy_ = 61, 62; dx, dy = cx_ - p[0], cy_ - p[1]; Lg = math.hypot(dx, dy)
        x2, y2 = p[0] + dx / Lg * 3.2, p[1] + dy / Lg * 3.2
        sitios.append((y2 - 20, x2, y2))
    for _, x2, y2 in sorted(sitios):
        L = rnd.uniform(14, 19); ang = math.atan2(-(x2 - 60) / 68, (y2 - 66) / 46) + rnd.uniform(-0.9, 0.9)
        if rnd.random() < 0.5: ang += math.pi
        hoja_grande(C, G, x2, y2, ang, L, L * rnd.uniform(0.25, 0.31), rnd.choice(rampas), rnd,
                    forma="lobulada" if rnd.random() < 0.2 else "oval")
    # alrededor de la cara: hojas que la enmarcan, con la punta hacia los huecos
    for x, y, a, L, k in [(36, 52, 0.2, 14, 0), (64, 46, 0.35, 13, 2), (92, 52, 2.9, 14, 1),
                          (39, 64, 0.5, 13, 1), (89, 64, 2.7, 13, 3), (42, 80, -0.5, 13, 2), (86, 80, 3.6, 13, 0),
                          (50, 44.5, 0.15, 14, 1), (78, 44.5, 3.0, 14, 0)]:
        hoja_grande(C, G, x, y, a, L, L * 0.3, rampas[k], rnd)
    entrecejo = C.elipse(64, 58, 4.5, 7) & monton
    C.pieza(entrecejo, C.color(np.clip(0.25 - np.abs(C.xx - 64) * 0.03, 0, 1), FONDO_M, dither=0.5))
    # los ojos: dos brasas grandes y entornadas en un hueco oscuro entre las hojas. Pereza malhumorada (le ha
    # costado toda la tarde amontonarse): el párpado es una hoja pesada y casi plana que tapa medio ojo, el de
    # abajo sube un poco y la mirada cae, de desgana. La brasa alumbra el hueco y el canto de las hojas.
    for x0, d in ((50, -1), (78, 1)):
        s_ = -d
        hueco = C.poly(curva([(x0 - 10.5, 55.5), (x0 - 7, 49.5), (x0, 48.5), (x0 + 7, 49.5), (x0 + 10.5, 55.5), (x0 + 6.5, 61.5), (x0 - 2, 62.2), (x0 - 8.5, 60.5)], 6))
        di = np.sqrt(((C.xx - x0) / 10) ** 2 + ((C.yy - 55) / 6.5) ** 2)
        C.pieza(hueco, C.color(np.clip(di * 0.75 - (C.yy - 54) * 0.03, 0, 1), GARGANTA, dither=0.3))
        C.tinte(C.elipse(x0, 56.5, 9.0, 5.5) & hueco, "#a0441a", 0.45)              # la brasa ilumina el hueco
        rx, ry, y0, ceno, inc = 8.0, 6.0, 56.0, 0.4, 0.1
        ojo_dibujo(C, x0, y0, rx, ry, ["#fff8c0", "#ffe070", "#ffb038", "#f47a22", "#cc4818", "#7a1e0a"], s_,
                   ceno=ceno, inclina=inc, mejilla=0.12, almendra=0.25, mira=(d * 0.6, 1.2), pupila="#3a0a04",
                   pupila_t=0.8, blanco=("#fff0b8", "#ffcf78", "#e08a3a"), linea="#1a0604", solo=hueco | ~monton)
        # párpado de arriba: hoja gruesa casi plana montada justo sobre el corte del ojo, caída por fuera
        cy = lambda x: y0 - ry + ceno * ry + (x - x0) * s_ * inc * ry / rx
        xs = [x0 - 10.5, x0 - 4, x0 + 4, x0 + 10.5]
        linea_p = [(x, cy(x) - 0.9 + (1.6 if (x - x0) * s_ < -8 else 0)) for x in xs]
        hoja_arco(C, G, linea_p, 3.6, MONTON_O if d < 0 else MONTON_M, sombra_en=hueco, sombra=2)
        # párpado de abajo, más pequeño, de canto claro: sube un poco y entorna el ojo
        hoja_arco(C, G, [(x0 - 9, 61.0), (x0 - 2, 62.6), (x0 + 4, 62.2), (x0 + 9.5, 60.2)], 2.4, MONTON_R, claro=-0.05)
    # la boca: garganta en degradado (rojiza en el borde, casi negra al fondo) y hojarasca de lengua abajo
    # boca de morros, de malhumor: las comisuras caen y el labio de arriba se arquea; dientes pocos y grandes,
    # de hoja seca rota
    boca = C.poly(curva([(44.5, 75.5), (48, 70.6), (55, 67.6), (64, 66.8), (73, 67.6), (80, 70.6), (83.5, 75.5), (79, 77.6), (71, 78.4), (64, 79.6), (57, 78.4), (49, 77.6)], 6))
    dt = ndimage.distance_transform_edt(boca)
    Ig = np.clip(1 - dt / 4.2, 0, 1) * 0.75 + np.clip((C.yy - 75) / 5, 0, 1) * 0.0
    C.pieza(boca, C.color(Ig, GARG, dither=0.4))
    lengua_m = boca & C.elipse(64, 79.0, 11, 3.6)                                 # hojarasca al fondo de la boca
    Il = np.clip(0.75 - np.sqrt(((C.xx - 62) / 12) ** 2 + ((C.yy - 78) / 4) ** 2) * 0.55, 0, 1)
    C.pieza(lengua_m, C.color(Il, MONTON_R[5:], dither=0.4), perfil=GARG[-3])
    C.trazo([(57, 77.6), (61, 76.6), (66, 76.8), (70, 77.6)], MONTON_R[7], solo=lengua_m)

    def diente(x, y, largo, ancho, inc, curv, abajo):
        """Espina o hoja seca rota: nace bajo el labio, se afila torcida; luz a la izquierda, sombra a la derecha."""
        s = -1 if abajo else 1
        eje = [(x, y), (x + inc * 0.45 + curv, y + s * largo * 0.5), (x + inc, y + s * largo)]
        izq, der = [], []
        for t in np.linspace(0, 1, 7):
            p0, p1, tt = (eje[0], eje[1], t * 2) if t <= 0.5 else (eje[1], eje[2], (t - 0.5) * 2)
            px_ = p0[0] + (p1[0] - p0[0]) * tt; py_ = p0[1] + (p1[1] - p0[1]) * tt
            w = ancho / 2 * (1 - t) ** 0.8 + 0.15
            izq.append((px_ - w, py_)); der.append((px_ + w, py_))
        m = C.poly(curva(izq + der[::-1], 3))
        if not m.any(): return
        I = C.I_cil(eje[0], eje[2], ancho / 2 + 0.3, spec=0.4) * (0.82 if abajo else 1.0)
        C.pieza(m, C.color(I, DIENTE, dither=0))
        C.trazo([(x - ancho * 0.25, y), (eje[1][0] - ancho * 0.15, eje[1][1])], DIENTE[1 if not abajo else 2], solo=m)
        C.trazo([(x + ancho * 0.3, y + s), (eje[1][0] + ancho * 0.25, eje[1][1])], DIENTE[6], solo=m)
    DIENTE = tonos(["#fff2c8", "#ecd096", "#c8a266", "#9a7444", "#6a4c2a", "#40280f", "#24140a"], 9)
    arriba_b = lambda x: 66.8 + ((x - 64) / 16) ** 2 * 3.6                     # borde de arriba de la boca
    for x, largo, ancho, inc, curv in [(55.0, 7.4, 6.4, 1.0, 0.5), (63.8, 8.8, 7.2, -0.4, 0.6), (72.6, 7.0, 6.2, -1.2, -0.4)]:
        diente(x, arriba_b(x) + 0.2, largo, ancho, inc, curv, False)
    for x, largo, ancho, inc, curv in [(59.0, 5.8, 6.0, 0.6, -0.3), (69.2, 6.4, 6.2, -0.8, 0.4)]:
        diente(x, 79.4 - abs(x - 64) * 0.14, largo, ancho, inc, curv, True)
    # labios: hojas curvadas hacia dentro que enmarcan la boca, tapan la raíz de los dientes y echan sombra
    garganta = boca.copy()
    hoja_arco(C, G, [(42.0, 77.0), (45.5, 70.6), (53, 66.4), (59, 65.6), (64.8, 65.4)], 3.6, MONTON_O, sombra_en=garganta, sombra=2)
    hoja_arco(C, G, [(62.6, 65.4), (68, 65.4), (75, 66.4), (82.5, 70.6), (86.0, 77.0)], 3.6, MONTON_R, sombra_en=garganta, sombra=2)
    hoja_arco(C, G, [(44.0, 76.5), (49, 79.0), (57, 80.4), (65, 81.4)], 3.8, MONTON_M, claro=0.1)
    hoja_arco(C, G, [(62.6, 81.4), (71, 80.4), (79, 79.0), (84.0, 76.5)], 3.8, MONTON_O, claro=0.0)
    # base: hojas tumbadas que asoman del borde a distintas alturas y se aplastan contra el suelo; miran
    # arriba, así que pillan algo de luz
    G_suelo = np.clip(0.5 - 0.36 * C.xx / 128, 0, 1)
    for k, (x, y, dang, L) in enumerate([(10, 86, 0.5, 15), (21, 90.5, 0.15, 16), (33, 87.5, 0.6, 13), (45, 91, 0.25, 17),
                                         (57, 88.5, 1.1, 13), (70, 91.5, 1.3, 15), (82, 88, 0.5, 14), (94, 91, 0.2, 16),
                                         (106, 87.2, 0.55, 14), (117, 89.5, 0.3, 15)]):
        ang = (math.pi - dang) if x < 64 else dang
        hoja_grande(C, G_suelo, x, y, ang, L, L * 0.33, rampas[k % 4], rnd, plano=rnd.uniform(0.55, 0.72))
    # todo sube 3 px para dejar sitio en el suelo a las hojas sueltas y a la sombra
    C.rgb = np.roll(C.rgb, -3, axis=0); C.dueno = np.roll(C.dueno, -3, axis=0)
    C.piezas = [(np.roll(m, -3, axis=0), p) for m, p in C.piezas]
    # hojas sueltas en el suelo, separadas del montón
    sueltas = [(4.5, 92.4, 2.7, 9, MONTON_O), (34, 93.6, 3.5, 9, MONTON_M), (101, 93.4, 0.25, 10, MONTON_R), (123.5, 91.6, 0.5, 8, MONTON_O)]
    for x, y, a, L, ramp in sueltas:
        hoja_grande(C, G_suelo, x, y, a, L, L * 0.36, ramp, rnd, plano=0.5, mordisco=False)
    # hojitas sueltas que se vuelan alrededor
    for x, y, a, L in [(5, 58, 0.6, 9), (121, 60, 2.3, 8), (16, 38, 2.0, 7), (114, 34, 0.9, 7)]:
        hoja_seca(C, x, y, a, L, L * 0.36, rv.choice(HOJA_SECA), rv, 0.9 if x < 64 else 0.6)
    # sombra de contacto elíptica: densa bajo el centro y deshecha en los extremos; cada hoja suelta, la suya
    fin = C.final

    def final(sombras=True):
        img = fin(sombras)
        bay = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        d = np.sqrt(((C.xx - 64) / 64) ** 2 + ((C.yy - 89.5) / 4.8) ** 2)
        dens = np.clip(1.2 - d * 1.1, 0, 1) ** 1.2
        for x, y, a, L, ramp in sueltas:
            dd = np.sqrt(((C.xx - x - 0.8) / (L * 0.55)) ** 2 + ((C.yy - y - 1.6) / 1.4) ** 2)
            dens = np.maximum(dens, np.clip(1.15 - dd, 0, 1) * 0.85)
        on = bay < dens
        a = np.where(dens > 0.6, 170, np.where(dens > 0.3, 120, 80)) * on
        hueco = (img[..., 3] == 0) & (a > 0)
        img[hueco, :3] = INK; img[hueco, 3] = a[hueco].astype(np.uint8)
        return img
    C.final = final
    return C


ROJO = tonos(["#ff9a88", "#e0584c", "#b8382e", "#862420", "#561418", "#300a10"], 9)
AZUL = tonos(["#9ab4e8", "#6e88c0", "#4a5f94", "#33426c", "#222c4a", "#141a30"], 8)
ORO = tonos(["#fff8c8", "#ffe066", "#f0b424", "#c48412", "#86520c", "#4a2a06"], 8)
NEGRO_B = tonos(["#8c8ca8", "#4c4c64", "#2a2a3a", "#16161e", "#0a0a10"], 8)
MADERA_P = tonos(["#ffe8c8", "#f0c8a0", "#d8a478", "#b07a54", "#7a4e34"], 7)


# ---------------------------------------------------------------- T04 soldadito de cuerda (112x128)


def soldadito():
    C = Comp(112, 128); rnd = random.Random(4)
    # llave de cuerda: sale de la espalda por el lado contrario al fusil; el vástago nace tapado por el
    # brazo y el torso, y las alas son chapa de latón con grosor (canto oscuro abajo a la derecha)
    va, vb = (44, 59), (17, 55.5)
    C.pieza(C.capsula(va, vb, 2.1), C.color(C.I_cil(va, vb, 2.1, spec=0.7), ORO), perfil=ORO[7])
    for x in (25, 33):                                                          # estrías de latón torneado
        C.trazo([(x, 54.6), (x + 0.4, 58.6)], ORO[5], solo=C.capsula(va, vb, 2.1))
    col = C.elipse(18.5, 55.7, 2.2, 3.4)                                       # collarín donde se unen las alas
    C.pieza(col, C.color(C.I_esfera(18, 54.8, 2.2, 3.4, spec=0.8), ORO), perfil=ORO[7])
    for dy, rot in ((-1, -0.25), (1, 0.25)):                                    # alas, un poco giradas: está dando vueltas
        cx, cy = 12.6 - dy * 0.8, 55.5 + dy * 6.4
        canto = C.elipse(cx + 1.2, cy + 1.1, 5.4, 4.6, rot) & ~C.elipse(cx + 1.2, cy + 1.1, 2, 1.7, rot)
        C.pieza(canto, C.color(C.I_esfera(cx + 1.2, cy + 1.1, 5.4, 4.6) * 0.45, ORO, dither=0.2), perfil=ORO[7])
        ala = C.elipse(cx, cy, 5.4, 4.6, rot) & ~C.elipse(cx, cy, 2, 1.7, rot)
        C.pieza(ala, C.color(np.clip(C.I_borde(ala, R=2.2, spec=0.9) * 0.7 + C.I_esfera(cx - 1, cy - 1, 6, 5.4, spec=0.6) * 0.4, 0, 1), ORO), perfil=ORO[7])
        C.px([(cx - 3, cy - 2.4), (cx - 2.2, cy - 3.2)], ORO[0])                # destello en el borde de la chapa
    C.tinte(C.capsula(va, vb, 2.1) & (C.xx > 27.5), ORO[6], 0.6)                         # sombra de contacto del cuerpo
    C.tinte(C.capsula(va, vb, 2.1) & (C.xx > 25) & (C.xx <= 27.5), ORO[5], 0.35)
    C.pieza(C.capsula((15.6, 52.6), (15.6, 58.6), 1.3), C.color(C.I_cil((15.6, 52.6), (15.6, 58.6), 1.3, spec=0.8), ORO, dither=0), perfil=ORO[7])
    # fusil al hombro: culata de madera, cañón de hierro y bayoneta
    culata = C.poly([(86, 102), (92, 100), (93, 112), (86, 114)])
    C.pieza(culata, C.color(C.I_borde(culata, spec=0.3), MADERA), perfil=MADERA[6])
    C.pieza(C.capsula((89, 100), (89, 34), 2.2), C.color(C.I_cil((89, 100), (89, 34), 2.2, spec=0.3), MADERA), perfil=MADERA[6])
    C.pieza(C.capsula((89, 40), (89, 14), 1.4), C.color(C.I_cil((89, 40), (89, 14), 1.4, spec=0.7), HIERRO), perfil=HIERRO[9])
    C.pieza(C.poly([(88, 14), (90.4, 14), (89.4, 2)]), C.color(C.I_cil((89, 14), (89, 2), 1.4, spec=0.9), HIERRO, dither=0), perfil=HIERRO[9])
    for y in (60, 84): C.pieza(C.capsula((86.5, y), (91.5, y), 1), C.color(C.I_cil((86.5, y), (91.5, y), 1, spec=0.6), ORO, dither=0))
    # piernas: pantalón azul con franja roja, botas negras brillantes
    for x in (46, 66):
        pm = C.capsula((x, 84), (x, 108), 7, 6.4)
        C.pieza(pm, C.color(C.I_cil((x, 84), (x, 108), 7, spec=0.15), AZUL), perfil=AZUL[7])
        C.trazo([(x + 4, 86), (x + 4, 106)], ROJO[2], solo=pm)
        bota = C.capsula((x, 106), (x, 118), 7.2, 7.4) | C.elipse(x - 2, 121, 9, 4.6)
        C.pieza(bota, C.color(np.maximum(C.I_cil((x, 106), (x, 118), 7.2, spec=0.9, brillo=24), C.I_esfera(x - 3, 119, 9, 4.6, spec=0.9, brillo=24) * (C.yy > 117)), NEGRO_B), perfil="#06060a")
        C.trazo([(x - 6, 109), (x + 6, 109)], NEGRO_B[1], solo=bota)
    # chaqueta roja: cuerpo con volumen, faldón, cinturón con hebilla
    chq = C.poly([(38, 44), (74, 44), (78, 88), (34, 88)])
    C.pieza(chq, C.color(np.clip(C.I_cil_v(56, 22, spec=0.2) * 0.75 + C.I_borde(chq) * 0.3, 0, 1), ROJO), perfil=ROJO[8])
    C.trazo([(56, 46), (56, 86)], ROJO[6], solo=chq)
    for y in (52, 60, 68):                                                      # botones dorados a dos filas
        for x in (51, 61):
            C.pieza(C.elipse(x, y, 1.7, 1.7), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.7, 1.7, spec=0.9), ORO, dither=0), perfil=ORO[7])
    cint = C.poly([(35, 74), (77, 74), (77, 79), (35, 79)])
    C.pieza(cint, C.color(C._I(np.zeros_like(C.xx), np.clip((C.yy - 76.5) / 2.5, -1, 1), np.ones_like(C.xx), spec=0.8), NEGRO_B), perfil="#06060a")
    heb = C.poly([(52, 73), (60, 73), (60, 80), (52, 80)]) & ~C.poly([(54, 75), (58, 75), (58, 78), (54, 78)])
    C.pieza(heb, C.color(C.I_borde(heb, spec=0.8), ORO, dither=0), perfil=ORO[7])
    # engranaje: asoma por una portezuela abierta en el faldón, con el canto de la tela haciéndole sombra
    hueco = C.elipse(68, 83.8, 6.6, 4.1)
    C.pieza(hueco, plano_color(C, "#1c0a10"), perfil=ROJO[8])
    gx, gy = 68.2, 84.2
    g = C.elipse(gx, gy, 3.3, 3.3)
    for k in range(8):
        a = k * math.pi / 4 + 0.3; g |= C.elipse(gx + math.cos(a) * 4.1, gy + math.sin(a) * 4.1, 1.15, 1.15)
    g = g & ~C.elipse(gx, gy, 1.1, 1.1) & C.elipse(68, 83.8, 6.0, 3.7)
    C.pieza(g, C.color(np.clip(C.I_esfera(gx - 1.2, gy - 1.2, 5.4, 5.4, spec=0.8) * 1.15, 0, 1), ORO))
    C.pieza(C.elipse(gx, gy, 1.1, 1.1), plano_color(C, ORO[7]))                 # eje
    C.oscurece(g & ~C.elipse(68.6, 84.6, 6.0, 3.6), 0.55)                       # sombra de contacto bajo el canto
    C.trazo([(61.8, 82.8), (64.5, 80.2), (68, 79.6), (71.5, 80.2), (74.2, 82.8)], ROJO[1], solo=~hueco & chq)  # canto con luz
    # bandolera blanca cruzada
    band = C.capsula((40, 46), (74, 76), 2.6) & chq
    C.pieza(band, C.color(C.I_cil((40, 46), (74, 76), 2.6, spec=0.3), tonos(["#ffffff", "#e4e0ec", "#b8b4c8", "#8a869e"], 6)), perfil="#5a566e")
    # charreteras con flecos
    for d in (-1, 1):
        x0 = 56 + d * 18
        ch = C.elipse(x0, 46, 7, 3.6)
        C.pieza(ch, C.color(C.I_esfera(x0 - 1, 45, 7, 3.6, spec=0.8), ORO), perfil=ORO[7])
        for k in range(-5, 6, 2): C.trazo([(x0 + k, 49), (x0 + k, 53)], ORO[3 if k % 4 else 2])
    # brazos: mangas rojas con vueltas doradas, articulación de clavija en el hombro, manos de madera pintada
    for d, (ax, ay), (bx, by) in [(-1, (36, 50), (32, 78)), (1, (76, 50), (84, 72))]:
        C.pieza(C.capsula((ax, ay), (bx, by), 5.6, 5), C.color(C.I_cil((ax, ay), (bx, by), 5.6, spec=0.2), ROJO), perfil=ROJO[8])
        C.pieza(C.elipse(ax, ay, 3, 3), C.color(C.I_esfera(ax - 0.5, ay - 0.5, 3, 3, spec=0.6), MADERA_P, dither=0), perfil=MADERA_P[6])
        C.pieza(C.capsula((bx - (bx - ax) * 0.12, by - (by - ay) * 0.12), (bx, by), 6, 5.6), C.color(C.I_cil((ax, ay), (bx, by), 6, spec=0.6), ORO), perfil=ORO[7])
    mano_i = C.elipse(32, 83, 4.6, 4.4)
    C.pieza(mano_i, C.color(C.I_esfera(31, 82, 4.6, 4.4, spec=0.4), MADERA_P), perfil=MADERA_P[6])
    C.trazo([(29, 85), (35, 85)], MADERA_P[5], solo=mano_i)
    C.pieza(C.elipse(87, 75, 4.6, 4.4), C.color(C.I_esfera(86, 74, 4.6, 4.4, spec=0.4), MADERA_P), perfil=MADERA_P[6])
    for y in (73, 75.5, 78): C.pieza(C.capsula((84, y), (91, y), 1.2), C.color(C.I_cil((84, y), (91, y), 1.2, spec=0.4), MADERA_P, dither=0), perfil=MADERA_P[6])
    # cabeza de madera pintada: veta suave, ojos pintados, bigote, carrillos y barboquejo dorado
    cab = C.capsula((56, 32), (56, 42), 9.6)
    C.pieza(cab, C.color(C.I_cil_v(54, 10, spec=0.5), MADERA_P), perfil=MADERA_P[6])
    for y in range(28, 44, 3): C.trazo([(48, y), (52, y + 1)], MADERA_P[3], solo=cab)
    # cara de muñeco pintado, marcial e ingenuo: ojos redondos muy abiertos y fijos (pintados, no parpadean), iris
    # azul grande, el corte de arriba recto; carrillos de colorete y un bigote grande de manillar. Sin cejas: la
    # visera del chacó hace de ceja.
    ojos = np.zeros_like(cab)
    for x0, s_ in ((51.5, 1), (60.5, -1)):
        C.oscurece(C.elipse(x0, 38.6, 4.4, 5.0) & cab, 0.86)                       # la cuenca tallada, apenas
        ojos |= ojo_dibujo(C, x0, 38.4, 3.9, 4.5, ["#7ab8f4", "#5294e0", "#3a72c8", "#2a52a4", "#1c3676", "#101e46"], s_,
                   ceno=0.04, inclina=0.0, iris_t=1.0, pupila_t=1.0, pupila="#0a0c1c", linea="#2a140c",
                   blanco=("#ffffff", "#f2eee6", "#d4ccc0"), mira=(0.0, 0.1), solo=cab, brillos=False)
        ix_ = x0 + s_ * 3.9 * 0.08                                                 # ojo tan pequeño: brillos de un píxel, nítidos
        C.px([(ix_ - 1.0, 37.4), (ix_ - 1.0, 38.4)], "#ffffff"); C.px([(ix_ + 1.0, 40.6)], "#e8f4ff")
        C.tinte(C.elipse(x0 + s_ * -1.4, 44.4, 2.6, 1.7) & cab, "#e8606a", 0.42)   # colorete
        C.px([(x0 + s_ * -1.4 - 1, 43.8)], "#ffc8c0")
    C.pieza(C.elipse(56, 48.4, 1.6, 1.1) & cab, plano_color(C, "#8a2a2a"))      # la boquita, pintada, asomando bajo el bigote
    C.px([(55.5, 48.0)], "#c85050")
    MOST = tonos(["#c8a070", "#946840", "#6a4628", "#462c16", "#28180a"], 7)
    lado = [(56, 43.6), (59.2, 42.8), (62.4, 43.2), (64.4, 44.0), (65.6, 42.6), (66.0, 40.8), (67.4, 40.4), (68.2, 41.8), (67.6, 44.6),
            (65.4, 46.6), (61.6, 47.2), (58.4, 46.6), (56, 45.8)]
    bigote = C.poly(curva(lado + [(112 - x, y) for x, y in lado[::-1]][1:-1], 5))
    C.pieza(bigote, C.color(np.clip(C.I_borde(bigote, R=2.4, spec=0.45) * 0.8 + C.I_esfera(54, 43, 10, 3.6) * 0.25, 0, 1), MOST, dither=0.2), perfil=MOST[6])
    for d in (-1, 1):                                                              # mechones pintados del bigote
        C.trazo([(56 + d * 2, 44.6), (56 + d * 6, 45.2), (56 + d * 9, 44.6)], MOST[4], solo=bigote)
        C.trazo([(56 + d * 3, 43.6), (56 + d * 7, 43.8)], MOST[1], solo=bigote)
    C.px([(56, 44.4), (56, 45.2)], MOST[5])                                        # la raya del centro
    C.trazo([(47, 36), (49, 46), (56, 49.5), (63, 46), (65, 36)], ORO[2], solo=cab & ~ndimage.binary_dilation(ojos))
    # chacó: cilindro negro brillante con visera, placa dorada y pompón rojo
    shako = C.poly([(45, 30), (67, 30), (69, 8), (43, 8)])
    C.pieza(shako, C.color(C.I_cil_v(54, 13, spec=0.8, brillo=20), NEGRO_B), perfil="#06060a")
    vis = C.elipse(56, 31, 13, 2.8) & (C.yy > 30)
    C.pieza(vis, C.color(C.I_esfera(54, 29, 13, 3.6, spec=0.9, brillo=22), NEGRO_B), perfil="#06060a")
    placa = C.poly([(56, 12), (61, 16), (59, 24), (53, 24), (51, 16)])
    C.pieza(placa, C.color(C.I_borde(placa, spec=0.9), ORO), perfil=ORO[7])
    C.pieza(C.elipse(56, 18, 1.8, 1.8), C.color(C.I_esfera(55.5, 17.5, 1.8, 1.8, spec=0.8), ROJO, dither=0))
    C.trazo([(43, 9), (69, 9)], ORO[2], solo=shako)
    pom = C.elipse(56, 5, 4.4, 4.2)
    C.pieza(pom, C.color(C.I_esfera(55, 4, 4.4, 4.2, spec=0.2), ROJO), perfil=ROJO[8])
    for k in range(10): C.px([(56 + rnd.uniform(-3, 3), 5 + rnd.uniform(-3, 3))], rnd.choice([ROJO[1], ROJO[4]]))
    return C


# ---------------------------------------------------------------- T08 murciélago de escarcha (128x96)
PIEL_M = tonos(["#a898c8", "#7a6a9e", "#544874", "#382e52", "#221c34", "#120e1e"], 9)
HIELO = tonos(["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc", "#1e4f8c"], 8)
HIELO_A = tonos(["#ffffff", "#e4f8ff", "#b4e8ff", "#80cef6", "#56aeea", "#3a88d4", "#2862ae", "#1c4280"], 12)
CARA_M = tonos(["#e0d6f0", "#c2b4de", "#9e8ec4", "#7a6aa0", "#56487a", "#3a2e56"], 9)
PELO_M = tonos(["#c0b0dc", "#9888bc", "#726296", "#524670", "#362c4e", "#201a30"], 9)
COLM = tonos(["#ffffff", "#f2f6ff", "#d0dcee", "#98a6c4", "#5e6688"], 6)


def _bez(a, c, b, n=8):
    """Curva cuadrática de a a b tirada hacia c (bordes festoneados del ala)."""
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
            for t in (k / n for k in range(n + 1))]


def carambano(C, x, y, L, W, curv=0.0):
    """Carámbano: cono que se afila hacia abajo, cara de la luz clara con su raya de brillo y la otra en sombra."""
    r_fn = lambda t: W * (1 - t) ** 0.9 + 0.15
    m, T, D = _espina(C, [(x, y), (x + curv * 0.3, y + L * 0.5), (x + curv, y + L)], r_fn)
    if not m.any(): return m
    eje = x + curv * T ** 1.6
    sx = np.clip((C.xx - eje) / np.maximum(0.7, W * (1 - T) ** 0.9 + 0.15), -1, 1)
    I = np.clip(0.86 - 0.42 * (sx + 1) * 0.5 - 0.3 * T + 0.12 * (1 - T), 0, 1)
    C.pieza(m, C.color(I, HIELO_A, dither=0.2), perfil=HIELO_A[10])
    brillo = m & (np.abs(sx + 0.4) < 0.3) & (T < 0.75) & (T > 0.08)
    C.rgb[brillo] = rgb("#ffffff")
    return m


def pinta(C, m, col):
    """Pinta sobre la pieza que hay debajo, sin pieza nueva (sin perfil ni sombra de contacto): rasgos de la cara."""
    C.rgb[m] = col[m] if col.ndim == 3 else col


def murcielago():
    C = Comp(128, 96); rnd = random.Random(8); rs = np.random.RandomState(8)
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
        C.pieza(memb, C.color(I, HIELO_A, dither=0.3), perfil=HIELO_A[10])
        # aristas: la de arriba de cada faceta, encendida; debajo, una línea de sombra que le da canto
        corte = memb & ((lab != np.roll(lab, 1, 0)) | (lab != np.roll(lab, d, 1)))
        corte &= ndimage.binary_erosion(memb, iterations=1)
        bajo = np.roll(corte, 1, 0) & memb & ~corte
        C.rgb[bajo] = (C.rgb[bajo] * 0.72).astype(np.uint8)
        luz_c = corte & (rs.rand(96, 128) < 0.85)
        C.rgb[luz_c] = (C.rgb[luz_c] * 0.35 + np.array(rgb(HIELO_A[0])) * 0.65).astype(np.uint8)
        # la luz que atraviesa el hielo: rayas finas en diagonal dentro de algunas facetas
        for k in rnd.sample(range(len(sem)), 6):
            sx_, sy_ = sem[k]
            raya = (lab == k) & memb & (np.abs((C.xx - sx_) + (C.yy - sy_) * 1.1) < 0.6) & (np.hypot(C.xx - sx_, C.yy - sy_) < 5)
            C.rgb[raya] = rgb("#f4fcff")
        # canto del borde de salida: un hilo claro, el hielo es más fino ahí y deja pasar la luz
        filo = memb & ~ndimage.binary_erosion(memb) & ~ndimage.binary_dilation(C.capsula(hombro, codo, 3) | C.capsula(codo, puntas[0], 3))
        C.rgb[filo & (C.yy > 30)] = rgb(HIELO_A[2])
        # huesos: brazo y dedos de piel violeta, y la escarcha creciendo desde ellos hacia la membrana
        huesos = [(hombro, codo, 2.8, 2.2)] + [(codo, p_, 1.9, 0.9) for p_ in puntas]
        cerca = np.zeros((96, 128), bool)
        for a, b, r0, r1 in huesos:
            cerca |= C.capsula(a, b, r0 + 2.6, r1 + 1.6)
        cerca &= memb
        ruido = rs.rand(96, 128)
        dd = ndimage.distance_transform_edt(~np.any([C.capsula(a, b, r0, r1) for a, b, r0, r1 in huesos], axis=0))
        esc = cerca & (ruido < np.clip(1.1 - dd / 3.2, 0, 1))
        C.rgb[esc] = (C.rgb[esc] * 0.4 + np.array(rgb("#f0fbff")) * 0.6).astype(np.uint8)
        # helechos de escarcha: ramitas cortas que salen de los huesos en ángulo
        for a, b, r0, r1 in huesos[1:]:
            L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            for t in (0.3, 0.52, 0.74):
                bx, by = a[0] + ux * L * t, a[1] + uy * L * t
                for lado in (-1, 1):
                    vx, vy = ux * 0.6 - uy * lado * 0.8, uy * 0.6 + ux * lado * 0.8
                    lr = 4.2 - t * 2.2
                    C.trazo([(bx, by), (bx + vx * lr, by + vy * lr)], "#e8f8ff", solo=memb & ~C.capsula(a, b, r0, r1))
        for a, b, r0, r1 in huesos:
            C.pieza(C.capsula(a, b, r0, r1), C.color(C.I_cil(a, b, max(r0, 1.2), spec=0.3), PIEL_M, dither=0), perfil=PIEL_M[8])
        for a, b, r0, r1 in huesos:                                             # escarcha que se agarra al hueso, arriba
            for t in np.linspace(0.15, 0.95, 7):
                x_, y_ = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - (r0 + (r1 - r0) * t) * 0.6
                if rnd.random() < 0.7: C.px([(x_, y_)], "#e8f8ff")
        # el pulgar con su uña, un gancho que sube del codo
        un = C.poly(curva([(codo[0] - d * 1.6, codo[1] + 0.5), (codo[0] - d * 1.2, codo[1] - 4), (codo[0] + d * 0.4, codo[1] - 7.5), (codo[0] + d * 1.4, codo[1] - 3), (codo[0] + d * 1.8, codo[1] + 0.5)], 5))
        C.pieza(un, C.color(C.I_esfera(codo[0] - 1, codo[1] - 4, 3, 5, spec=0.4), tonos(["#f4eee4", "#d0c4b4", "#9a8a7c", "#5e5048"], 6), dither=0), perfil="#3a2e30")
        # carámbanos: cuelgan de las puntas y de los festones
        for (x_, y_), L, W in [(puntas[1], 11, 2.2), (puntas[2], 13, 2.5), (puntas[3], 10, 2.1),
                               ((X(56), 42.5), 6, 1.5), ((X(41), 55.5), 7, 1.6), ((X(26), 58.5), 5, 1.3)]:
            carambano(C, x_, y_ - 1, L, W, curv=-d * 0.6)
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
        C.px([(64 + d * 16, 5), (64 + d * 15.6, 6), (64 + d * 16.2, 7.4)], "#e8f8ff")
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
        mo = ojo_dibujo(C, x0, 29.6, 6.0, 5.0, ["#f0fcff", "#b8ecff", "#6ccaf6", "#3496dc", "#1e62b0", "#10346e"], s_,
                   ceno=0.1, inclina=0.28, mejilla=0.34, almendra=0.8, giro=0.6, mira=(s_ * 0.4, 0.9),
                   pupila="#0a1430", pupila_t=0.8, blanco=("#ffffff", "#e8f2fc", "#b4c4dc"), linea="#120e1e", solo=cab)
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
    for x, y in [(22, 84), (104, 86), (44, 90), (84, 91)]:
        C.px([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#d8f4ff"); C.px([(x, y)], "#ffffff")
    return C


PLANTA = tonos(["#c8ec80", "#96cc50", "#68a43a", "#467c2e", "#2c5824", "#183618"], 9)
BOCA_R = tonos(["#ff8a7a", "#e04050", "#b02438", "#7a1428", "#4a0a1a"], 8)
TIERRA_H = tonos(["#b08a5a", "#8a6640", "#644828", "#40301a", "#24180c"], 8)
NIEBLA = tonos(["#ffffff", "#eae6f4", "#cfcade", "#aaa4c0", "#8680a0", "#625c7e", "#423e5c"], 10)
CAPA_V = tonos(["#8a82b0", "#625a8a", "#463e68", "#2e284a", "#1c1830", "#0e0c1a"], 9)


# ---------------------------------------------------------------- T10 raíz carnívora (128x112)
DIENTE_R = tonos(["#fffbe8", "#f4ecc8", "#dccfa0", "#b4a474", "#7e7048"], 7)
GARG_R = tonos(["#e85a5a", "#c02c40", "#8e1830", "#5a0c22", "#300614", "#16020a"], 9)
OJO_R = ["#fffbd0", "#fff27a", "#f0dc40", "#d0b820", "#9a8a14", "#5a5008"]


def hoja_planta(C, pts, W, rnd):
    """Hoja carnosa: contorno curvo que se ensancha y se afila en punta, nervio claro, venas y canto encendido."""
    r_fn = lambda t: W * math.sin(math.pi * min(1, t ** 0.75)) ** 0.8 + 0.4 * (1 - t)
    m, T, D = _espina(C, pts, r_fn, paso=0.25)
    G = C.I_borde(m, spec=0.25)
    I = np.clip(G * 0.7 + 0.28 - T * 0.06, 0, 1)
    C.pieza(m, C.color(I, PLANTA, dither=0.3), perfil=PLANTA[8])
    canto = m & ~ndimage.binary_erosion(m) & (_borde_hacia(m, 0, -1) | _borde_hacia(m, -1, 0))
    C.rgb[canto] = rgb(PLANTA[1])
    nervio = m & (D < 0.16) & (T < 0.9)
    C.rgb[nervio] = rgb(PLANTA[2])
    P = curva(pts, 14, cerrada=False)
    for t in (0.25, 0.42, 0.58, 0.74):                                     # venas que salen del nervio hacia la punta
        i = int(t * (len(P) - 1)); a = P[i]; b = P[min(len(P) - 1, i + 4)]
        ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) + 1e-6; ux, uy = ux / L, uy / L
        for lado in (-1, 1):
            w = r_fn(t) * 0.8
            C.trazo([a, (a[0] + ux * w * 0.8 - uy * lado * w, a[1] + uy * w * 0.8 + ux * lado * w)], PLANTA[5], solo=m & ~nervio)
    for k in range(3):                                                     # motas rojas
        t = rnd.uniform(0.3, 0.7); i = int(t * (len(P) - 1)); x, y = P[i]
        x += rnd.uniform(-2, 2); y += rnd.uniform(-1.5, 1.5)
        mo = C.elipse(x, y, 1.2, 1.0) & m
        pinta(C, mo, plano_color(C, "#b02438")); C.px([(x - 0.4, y - 0.4)], "#e8606a")
    return m


def diente_dibujo(C, x, y, L, W, hacia, curv=0.0):
    """Diente grande de dibujo: cono curvo de base ancha, cara de la luz clara y la punta un poco amarilla."""
    pts = [(x, y), (x + curv * 0.35, y + hacia * L * 0.55), (x + curv, y + hacia * L)]
    m, T, D = _espina(C, pts, lambda t: W * (1 - t) ** 0.8 + 0.2, paso=0.2)
    eje = x + curv * T ** 1.5
    sx = np.clip((C.xx - eje) / np.maximum(0.7, W * (1 - T) ** 0.8 + 0.2), -1, 1)
    I = np.clip(0.95 - (sx + 1) * 0.28 - T * 0.15, 0, 1)
    C.pieza(m, C.color(I, DIENTE_R, dither=0.15), perfil=DIENTE_R[6])
    return m


def raiz():
    C = Comp(128, 112); rnd = random.Random(10)
    # el montículo de tierra por detrás y el agujero del que sale la planta
    mont = C.elipse(64, 103, 48, 9.5) & (C.yy < 112)
    C.pieza(mont, C.color(np.clip(C.I_esfera(56, 98, 52, 14, spec=0.05) * 0.9, 0, 1), TIERRA_H, dither=0.45), perfil=TIERRA_H[7])
    for k in range(40):                                                        # grano de la tierra
        x, y = 64 + rnd.uniform(-44, 44), 103 + rnd.uniform(-8, 8)
        if mont[int(min(111, y)), int(x)]: C.px([(x, y)], rnd.choice([TIERRA_H[1], TIERRA_H[5]]))
    hoyo = C.elipse(64, 98.5, 11.5, 3.6)
    C.pieza(hoyo, C.color(np.clip((C.yy - 95) / 7, 0, 1) * 0.35, TIERRA_H, dither=0.2))
    C.oscurece(hoyo & C.elipse(64, 97.5, 9, 2.4), 0.55)
    # raíces que asoman a los lados, de dentro de la tierra
    for pts in [[(42, 101), (32, 104), (24, 102.5), (20, 104)], [(86, 102), (98, 106), (106, 103.5), (110, 105)]]:
        P = curva(pts, 5, cerrada=False)
        for a, b in zip(P, P[1:]):
            C.pieza(C.capsula(a, b, 1.7 - 0.5 * (a[0] - pts[0][0]) / (pts[-1][0] - pts[0][0]), 1.2), C.color(C.I_cil(a, b, 1.7), tonos(["#e0c49c", "#b08c64", "#7a5c40", "#4a3424"], 6), dither=0), perfil="#3a2a1a")
    # hojas: nacen del agujero, se abren hacia fuera y suben, afiladas en punta
    for d in (-1, 1):
        hoja_planta(C, [(64 + d * 5, 99), (64 + d * 22, 93), (64 + d * 40, 85), (64 + d * 52, 74), (64 + d * 53, 64)], 7.6, rnd)
    # tallo grueso que sale de dentro de la tierra, con nudos y un poco de tierra pegada abajo
    eje_t = [(64, 104), (65.5, 90), (63, 78), (64, 70)]
    tallo, Tt, Dt = _espina(C, eje_t, lambda t: 6.2 - 1.2 * t, paso=0.25)
    C.pieza(tallo, C.color(np.clip(C.I_cil_v(62.6, 6.4, spec=0.3) * 0.95, 0, 1), PLANTA), perfil=PLANTA[8])
    for y in (90, 81):
        x0 = 64.6 if y == 90 else 63.4
        C.trazo([(x0 - 5, y), (x0, y + 1.2), (x0 + 5, y)], PLANTA[6], solo=tallo); C.trazo([(x0 - 4, y - 1), (x0 + 1, y + 0.2)], PLANTA[2], solo=tallo)
    C.tinte(tallo & (C.yy > 94), "#5a3c1e", 0.45)
    # el borde del agujero por delante: tierra levantada en terrones que tapan el pie del tallo
    labio = C.poly(curva([(46, 99), (54, 100.5), (64, 101.2), (74, 100.5), (82, 99), (90, 102), (84, 107), (64, 109), (44, 107), (38, 102)], 6))
    C.pieza(labio, C.color(C.I_borde(labio, spec=0.1) * 0.8 + 0.12, TIERRA_H, dither=0.4), perfil=TIERRA_H[7])
    for x, y, rx, ry, rot in [(49, 98.4, 4.6, 3.4, -0.3), (58, 100.2, 4.2, 3.0, 0.1), (70, 100.0, 4.6, 3.2, -0.1), (79.5, 98.2, 4.4, 3.4, 0.35),
                              (42, 100.5, 3.2, 2.4, 0), (86.5, 100.8, 3.0, 2.2, 0), (64, 102.6, 3.0, 2.0, 0)]:
        t = C.poly(curva([(x - rx, y + ry * 0.4), (x - rx * 0.6, y - ry * 0.7), (x + rx * 0.1, y - ry), (x + rx * 0.8, y - ry * 0.5),
                          (x + rx, y + ry * 0.5), (x, y + ry * 0.9)], 4))
        C.pieza(t, C.color(C.I_esfera(x - 1.2, y - 1.2, rx * 1.1, ry * 1.1, spec=0.1), TIERRA_H, dither=0.3), perfil=TIERRA_H[7])
        C.px([(x - rx * 0.4, y - ry * 0.5)], TIERRA_H[0])
    for x, y in [(36, 96.5), (92, 96.0), (55, 95.5), (75, 95.2)]:                 # migas que han saltado al salir
        C.pieza(C.elipse(x, y, 1.4, 1.1), C.color(C.I_esfera(x - 0.5, y - 0.5, 1.4, 1.1), TIERRA_H, dither=0), perfil=TIERRA_H[7])

    # la trampa: una cabeza redonda y abombada, con su orla de pinchos alrededor
    cx, cy, rx, ry = 64, 45, 35, 29
    for k in range(30):
        a = -math.pi + k * 2 * math.pi / 30 + 0.05
        if math.sin(a) > 0.82: continue                                         # por debajo, donde nace el tallo, no
        ex, ey = cx + math.cos(a) * rx * 0.94, cy + math.sin(a) * ry * 0.94
        L = 6.5 + 1.5 * math.sin(k * 1.7)
        tip = (cx + math.cos(a) * (rx + L), cy + math.sin(a) * (ry + L * 0.85))
        p = C.capsula((ex, ey), tip, 1.7, 0.3)
        C.pieza(p, C.color(C.I_cil((ex, ey), tip, 1.7, spec=0.4) * 0.6 + 0.4, tonos(["#f4ffc0", "#d4f080", "#a8d050", "#78a83a", "#4a7a2a"], 7), dither=0), perfil=PLANTA[7])
    cab = C.elipse(cx, cy, rx, ry)
    Ic = C.I_esfera(cx - 4, cy - 5, rx + 2, ry + 2, spec=0.35)
    C.pieza(cab, C.color(Ic, PLANTA), perfil=PLANTA[8])
    for k in range(-4, 5):                                                    # gajos suaves de la trampa
        C.trazo(curva([(cx + k * 2.4, cy - ry + 2), (cx + k * 6.2, cy - ry * 0.55), (cx + k * 7.6, cy - 6)], 4, cerrada=False), PLANTA[4], solo=cab)
    for x, y, r in [(45, 21, 1.6), (59, 18.5, 1.3), (84, 22, 1.6), (93, 36, 1.4), (35, 37, 1.3), (70, 18, 1.1),
                    (40, 64, 1.4), (88, 64, 1.5), (54, 71, 1.2), (76, 70, 1.3)]:   # motas rojas
        mo = C.elipse(x, y, r * 1.2, r) & cab
        pinta(C, mo, C.color(C.I_esfera(x - 0.4, y - 0.4, r * 1.2, r, spec=0.3), tonos(["#f06070", "#c02c40", "#801428"], 4), dither=0))
    # la boca: sonrisa tramposa de lado a lado, las comisuras subidas; labios rojos y gruesos alrededor
    boca = C.poly(curva([(31, 43), (44, 47.6), (64, 48.6), (84, 47.6), (97, 43), (90, 55), (78, 62), (64, 64.4), (50, 62), (38, 55)], 8))
    labios = ndimage.binary_dilation(boca, iterations=3) & cab
    Il = np.clip(C.I_borde(labios, spec=0.5) * 0.8 + 0.25 - np.clip((C.yy - 46) / 30, 0, 1) * 0.2, 0, 1)
    C.pieza(labios, C.color(Il, BOCA_R, dither=0.2), perfil=BOCA_R[7])
    dg = np.sqrt(((C.xx - 64) / 24) ** 2 + ((C.yy - 57) / 7) ** 2)                 # garganta: oscura al fondo
    C.pieza(boca, C.color(np.clip(dg * 0.75 - 0.05, 0, 1), GARG_R, dither=0.35), perfil=BOCA_R[7])
    C.rgb[_borde_hacia(boca, 0, -1, 1) & (C.yy > 46)] = rgb(GARG_R[7])            # sombra del labio de arriba
    # dientes grandes, curvos, encajados: cinco arriba y cuatro abajo, entre los de arriba
    sup = lambda x: 43 + (48.6 - 43) * (1 - ((x - 64) / 33) ** 2) - 0.6
    inf = lambda x: 64.4 - (64.4 - 43) * ((x - 64) / 33) ** 2 * 0.95 + 0.8
    for x, L, W in [(41, 6.0, 2.6), (51.5, 8.0, 3.1), (64, 7.0, 3.0), (76.5, 8.0, 3.1), (87, 6.0, 2.6)]:
        diente_dibujo(C, x, sup(x), L, W, 1, curv=(64 - x) * 0.05)
    for x, L, W in [(46, 5.5, 2.5), (57.5, 7.0, 2.9), (70.5, 7.0, 2.9), (82, 5.5, 2.5)]:
        diente_dibujo(C, x, inf(x), L, W, -1, curv=(64 - x) * 0.05)
    C.trazo(curva([(59.5, 50), (60.4, 54), (59.8, 58.5)], 3, cerrada=False), "#b8d8a0"); C.pieza(C.elipse(59.8, 59.4, 1.1, 1.4), C.color(C.I_esfera(59.4, 59, 1.1, 1.4, spec=0.6), tonos(["#ffffff", "#d0ecc0", "#90b880"], 4), dither=0))   # una baba
    # la cara: ojos entornados de glotón tramposo, con la pupila en rendija y la mirada hacia abajo, al mago
    for x0, s_ in ((51, 1), (77, -1)):
        C.oscurece(C.elipse(x0, 31.6, 9.0, 7.0) & cab, 0.8)
        mo = ojo_dibujo(C, x0, 31.6, 7.8, 6.6, OJO_R, s_, ceno=0.36, inclina=-0.14, mejilla=0.26, almendra=0.4, giro=-0.12, iris_t=1.1,
                        rasgado=True, pupila_t=1.4, mira=(s_ * 0.5, 1.0), pupila="#0c0a02", blanco=("#fffff0", "#f0f0c8", "#c8c890"),
                        linea="#16200c", solo=cab)
        C.rgb[_borde_hacia(mo, 0, -1, 2) & ~_borde_hacia(mo, 0, 1, 1)] = rgb("#16200c")
        # párpado de hoja caído encima, con su canto claro
        pa = C.poly(curva([(x0 + s_ * 9.2, 29.6), (x0 + s_ * 3, 25.4), (x0 - s_ * 3, 24.8), (x0 - s_ * 9.4, 28.4), (x0 - s_ * 3, 27.2), (x0 + s_ * 3, 27.8)], 5)) & cab
        pa &= ~mo
        pinta(C, pa, C.color(np.clip(1 - (C.yy - 24.5) / 5, 0, 1) * 0.7 + 0.25, PLANTA, dither=0))
        C.rgb[_borde_hacia(pa, 0, -1)] = rgb(PLANTA[0]); C.rgb[_borde_hacia(pa, 0, 1) & ~mo] = rgb(PLANTA[7])
    return C


# ---------------------------------------------------------------- niebla: bocanadas, rizos y vaho
def espiral(cx, cy, R0, R1, a0, vueltas, sentido, n=24):
    """Puntos de una espiral que se cierra de R0 a R1 (el camino de un rizo de niebla)."""
    return [(cx + (R0 + (R1 - R0) * k / (n - 1)) * math.cos(a0 + sentido * vueltas * 2 * math.pi * k / (n - 1)),
             cy + (R0 + (R1 - R0) * k / (n - 1)) * math.sin(a0 + sentido * vueltas * 2 * math.pi * k / (n - 1))) for k in range(n)]


def tubo(C, pts, r0, r1, ramp, perfil, f=1.0, suma=0.0, trozos=1, bollo=0.3, paso=6, corte=None, radio=None):
    """Una voluta de niebla: un tubo blando que sigue el camino y adelgaza hasta la punta, sombreado como
    cilindro y con el borde abollonado (bollo, cada paso puntos), para que sea niebla y no un tentáculo. En trozos > 1, cada trozo es una pieza: donde la espiral se monta sobre sí misma, se ve el pliegue.
    radio(t), con t de 0 a 1, sustituye al grosor lineal de r0 a r1 (para que adelgace y se vuelva a abrir)."""
    n = len(pts); ms = []
    rad = radio or (lambda t: r0 + (r1 - r0) * t)
    cortes = [0] + [int(c * (n - 1)) for c in (corte or [j / trozos for j in range(1, trozos)])] + [n - 1]
    for j in range(len(cortes) - 1):
        a_, b_ = cortes[j], cortes[j + 1]
        m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
        for k in range(a_, b_):
            ab = lambda q: 1 + bollo * abs(math.sin(math.pi * q / paso))
            ra = rad(k / (n - 1)) * ab(k); rb = rad((k + 1) / (n - 1)) * ab(k + 1)
            mm = C.capsula(pts[k], pts[k + 1], ra, rb); Ii = C.I_cil(pts[k], pts[k + 1], max(ra, rb), spec=0.1)
            nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; I[mm & m] = np.maximum(I[mm & m], Ii[mm & m]); m |= mm
        C.pieza(m, C.color(np.clip((I * 0.7 + C.I_borde(m) * 0.35) * f + suma, 0, 1), ramp, dither=0.45), perfil=perfil)
        ms.append(m)
    return ms


def funde(C, bollos, ramp, sobre, luz=0.5):
    """Bocanadas que suben por encima de una tela y se mezclan con ella: sin pieza propia (ni perfil ni tinta),
    aclaran lo que hay debajo con su luz, más opacas en el centro y abajo, y se pierden hacia arriba y los lados.
    bollos: (x, y, rx, ry, opacidad 0..1); sobre: la máscara donde se mezclan."""
    for x, y, rx, ry, a in bollos:
        d = ((C.xx - x) / rx) ** 2 + ((C.yy - y) / ry) ** 2
        m = sobre & (d < 1) & (C.dueno >= 0)
        Ii = C.I_esfera(x, y, rx, ry, spec=0.05)
        col = C.color(np.clip(Ii * 0.45 + luz, 0, 1), ramp, dither=0.45).astype(float)
        al = (a * np.clip(1 - d, 0, 1) ** 0.6 * np.clip(0.55 + (C.yy - y + ry) / (2 * ry) * 0.6, 0, 1))[..., None]
        C.rgb[m] = (C.rgb * (1 - al) + col * al).astype(np.uint8)[m]


def con_vaho(C, nubes, ramp, sueltos=()):
    """Vaho sin tinta alrededor de la niebla: manchas blandas tramadas, más densas en el centro y que se apagan
    hacia fuera (la transparencia del pixel art). nubes: (x, y, rx, ry, densidad 0..1). Se pinta tras final().
    sueltos: (máscara, color): tramos donde la tinta de la silueta se corta y se vuelve un borde de niebla."""
    def png(sombras=True):
        img = C.final(sombras)
        for m, col in sueltos:
            t = (img[..., 3] > 0) & (img[..., :3] == np.array(INK)).all(-1) & m
            img[t, :3] = rgb(col)
        libre = img[..., 3] == 0
        B = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        cols = np.array([rgb(c) for c in ramp])
        for x, y, rx, ry, dens in nubes:
            d = ((C.xx - x) / rx) ** 2 + ((C.yy - y) / ry) ** 2
            on = libre & (B < dens * np.clip(1 - d, 0, 1))
            luz = np.clip(0.5 + ((C.xx - x) / rx + (C.yy - y) / ry) * 0.45, 0, 0.999)   # claro arriba a la izquierda
            img[on, :3] = cols[(luz * len(cols)).astype(int)][on]; img[on, 3] = 255; libre &= ~on
        return Image.fromarray(img, "RGBA")
    C.png = png


# ---------------------------------------------------------------- T11 bandido de niebla (120x132)
def bandido():
    C = Comp(120, 132); rnd = random.Random(11)
    # cuerpo de niebla: bajo el poncho no hay piernas, sino bocanadas que se amontonan y se deshacen.
    # Detrás, una fila de bocanadas más bajas, de tamaños distintos y a la sombra, que acaba en bocanadas sueltas
    # cada vez más pequeñas; delante, la masa que asoma bajo el poncho, a la sombra de su borde, y suelta a los
    # lados dos volutas cortas que se rizan hacia fuera; alrededor, vaho sin tinta. Nada alargado cuelga.
    C.pieza(C.poly([(36, 70), (84, 70), (88, 96), (32, 96)]), C.color(np.zeros((132, 120)) + 0.2, NIEBLA[2:], dither=0))
    bajo = [(40, 112, 6, 4.6), (52.5, 115, 7.5, 5.2), (66, 113.5, 6.2, 4.6), (77, 111, 4.6, 3.8), (59, 119.5, 3.6, 2.8)]
    m_b, I_b = union_I(C, bajo, spec=0.08, mezcla=0.6)
    I_b = I_b * (0.9 - 0.3 * np.clip((C.yy - 108) / 12, 0, 1))                   # más atrás y hacia el suelo, más apagada
    C.pieza(m_b, C.color(np.clip(I_b, 0, 1), NIEBLA[1:], dither=0.45), perfil=NIEBLA[8])
    sueltas = [(45, 122, 2.8, 0.75), (69.5, 120.5, 2.4, 0.7), (51, 125.5, 1.6, 0.65), (84, 115.5, 2.2, 0.75), (88.5, 119.5, 1.4, 0.7),
               (33.5, 117.5, 1.8, 0.7), (64, 126, 1.3, 0.6)]
    for x, y, r, f_ in sueltas:
        C.pieza(C.elipse(x, y, r, r * 0.85), C.color(np.clip(C.I_esfera(x, y, r, r * 0.85) * f_ + 0.1, 0, 1), NIEBLA[1:], dither=0.35), perfil=NIEBLA[8])
    izq = curva([(36, 104), (28, 109), (21, 110)], 5, cerrada=False) + espiral(20, 105, 5, 1.4, math.pi * 0.55, 0.85, 1)[1:]
    der = curva([(84, 104), (93, 106), (99, 104)], 5, cerrada=False) + espiral(98.5, 99.5, 4.4, 1.2, math.pi * 0.45, 0.8, -1)[1:]
    tubo(C, izq, 4.6, 1.2, NIEBLA[1:], NIEBLA[8], f=0.85, corte=[0.8])
    tubo(C, der, 4.0, 1.1, NIEBLA[1:], NIEBLA[8], f=0.85, corte=[0.8])
    alto = [(34, 99, 8, 6.5), (46, 101, 9, 7.5), (60, 102, 10, 8), (74, 100, 9, 7.5), (85, 98, 7, 6)]
    m_, I_ = union_I(C, alto, spec=0.1, mezcla=0.55)
    I_ = I_ * np.clip((C.yy - 91) / 12, 0.45, 1)                                 # a la sombra del poncho
    C.pieza(m_, C.color(np.clip(I_, 0, 1), NIEBLA[1:], dither=0.45), perfil=NIEBLA[8])
    corte = (C.yy > 117) & (((C.xx > 46) & (C.xx < 56)) | ((C.xx > 63) & (C.xx < 71)))   # abajo la tinta se pierde a trozos
    con_vaho(C, [(45, 127, 4.2, 3.0, 1.1), (39, 130, 2.4, 1.8, 1.0), (60, 128, 3.6, 2.6, 1.0), (56, 120, 12, 5, 0.45),
                 (88, 113, 7, 5, 0.45), (16, 113, 5, 4, 0.35), (104, 100, 4, 4.5, 0.3), (76, 118, 5, 3.5, 0.45)], NIEBLA[3:8],
             sueltos=[(corte, NIEBLA[4])])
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
    # ojos de bandido pillo y chulesco, que brillan en la sombra del ala: almendras entornadas que miran de
    # reojo; el izquierdo, más cerrado y con la ceja baja; el derecho, con la ceja levantada («¿tu bolsa?»)
    BLANCO_N = ("#f0fcff", "#c8ecfa", "#90c4e4")
    IRIS_N = ["#ffffff", "#e0f8ff", "#a8e6ff", "#6cc8f8", "#3a94e0", "#2060b0"]
    for x0, s_, ceno, inc in ((53.2, 1, 0.4, 0.2), (66.8, -1, 0.22, -0.06)):
        C.tinte(C.elipse(x0, 39.6, 7.4, 5) & cara, "#4a80b4", 0.32)               # el brillo de los ojos tiñe la sombra
        ojo_dibujo(C, x0, 40.2, 5.0, 3.6, IRIS_N, s_, ceno=ceno, inclina=inc, almendra=0.7, giro=0.12, iris_t=1.0,
                   blanco=BLANCO_N, linea="#0c0a18", pupila="#0e2a5a", mira=(-0.6, 0.2), solo=cara)
    C.trazo(curva([(48.2, 36.0), (51.4, 36.0), (54.6, 37.0), (57.8, 38.6)], 4, cerrada=False), "#d4d0ea", solo=cara)   # ceja baja, cae hacia el centro
    for dy in (0, 1):
        C.trazo(curva([(62.2, 36.4 + dy), (64.4, 34.8 + dy), (67.6, 34.4 + dy * 0.6), (71.0, 35.8)], 4, cerrada=False), "#d4d0ea" if dy == 0 else "#8a86ac", solo=cara)   # ceja levantada, en arco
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
    for k in range(14 * 3): rnd.uniform(0, 1)                                  # (mantiene la semilla del humo de la corona)
    # el bajo de la falda se funde en niebla: la tela se aclara y por ella suben bocanadas claras que se mezclan
    # con los pliegues; abajo, una masa de bocanadas de tamaños muy distintos con el borde de arriba irregular;
    # en las esquinas, a la izquierda una voluta que se abre hacia fuera y se pierde en bocanadas, a la derecha
    # un rizo pequeño; una voluta cuelga y se riza, y alrededor, bocanadas sueltas y vaho sin tinta
    C.dueno[ves & (C.yy > 151)] = -1
    t_ = np.clip((C.yy - 132) / 18, 0, 1)[..., None] * 0.45                     # la tela se va aclarando: se vuelve niebla
    C.rgb[ves] = (C.rgb * (1 - t_) + np.array(rgb(NIEBLA[1])) * t_).astype(np.uint8)[ves]
    funde(C, [(33, 143, 7, 5, 0.55), (52, 146.5, 10, 5.5, 0.6), (67, 141.5, 4, 3, 0.4), (79, 144, 3, 2.4, 0.35),
              (96, 145, 8, 5, 0.55), (112, 142.5, 4.5, 3.6, 0.45), (44, 139, 3, 2.4, 0.3), (104, 138.5, 2.6, 2, 0.3)], NIEBLA, ves)
    izq = curva([(28, 151.5), (21, 153), (14.5, 151.5)], 5, cerrada=False)
    der = curva([(116, 152), (122, 154.5), (127, 153)], 5, cerrada=False) + espiral(126.6, 150.4, 2.6, 0.9, math.pi * 0.45, 0.8, -1)[1:]
    cuelga = curva([(48, 156), (44, 161), (39, 163.5)], 5, cerrada=False) + espiral(38, 160.2, 3.2, 1.0, math.pi * 0.6, 0.8, 1)[1:]
    for cam, r0, r1 in ((izq, 4.4, 2.8), (der, 3.6, 0.9), (cuelga, 3.8, 0.9)):
        tubo(C, cam, r0, r1, NIEBLA, NIEBLA[7], f=0.8 - 0.25 * np.clip((C.yy - 148) / 16, 0, 1), suma=0.16, bollo=0.4, paso=5, corte=[0.8])
    for x, y, r in ((9.5, 149.5, 2.7), (5, 146, 1.9), (2.2, 142, 1.3), (7, 153.8, 1.4), (31, 165, 1.8), (132, 147, 1.6)):   # bocanadas sueltas que se deshacen
        C.pieza(C.elipse(x, y, r, r * 0.85), C.color(np.clip(C.I_esfera(x, y, r, r * 0.85) * 0.55 + 0.35, 0, 1), NIEBLA, dither=0.35), perfil=NIEBLA[6])
    bajo = [(84, 154, 13, 7.5), (60, 156, 6, 5), (45, 153.5, 9, 6), (26, 150, 5.5, 4.5), (35, 152, 4, 3.4), (70, 151.5, 4.5, 3.6),
            (100, 152.5, 6, 4.8), (112, 150.5, 4, 3.2), (119, 151.5, 3, 2.6), (54, 150.5, 3, 2.4), (93, 159, 3.6, 2.8), (66, 160, 3, 2.4),
            (105, 157, 3.4, 2.6), (114, 155, 2.4, 2)]
    prev = C.rgb.copy(); tela_ = C.dueno >= 0
    m_, I_ = union_I(C, bajo, spec=0.08, mezcla=0.62)
    I_ = I_ * (1 - 0.32 * np.clip((C.yy - 151) / 12, 0, 1))                      # se apaga hacia el suelo
    C.pieza(m_, C.color(np.clip(I_ * 0.74 + 0.22, 0, 1), NIEBLA, dither=0.45), perfil=None)
    arriba = np.argmax(m_, axis=0)[None, :]                                    # el borde de arriba se mezcla con la tela
    al = np.clip((C.yy - arriba) / 4.0, 0.2, 1)[..., None]
    mz = m_ & tela_
    C.rgb[mz] = (prev * (1 - al) + C.rgb * al).astype(np.uint8)[mz]
    con_vaho(C, [(70, 163.5, 4.2, 3.0, 1.1), (77, 166, 2.4, 1.8, 0.9), (76, 162, 14, 5, 0.45), (26, 160, 7, 4, 0.35),
                 (114, 159, 8, 4, 0.4), (5, 146, 5, 6, 0.35), (136, 150, 5, 5, 0.3)], NIEBLA[2:7])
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
    # la cara, de dibujo y no de retrato: una dama fría y misteriosa. Ojos rasgados, largos y afilados, con la
    # punta de fuera subida y el párpado pesado; sin pupila: todo el iris es un hielo pálido que brilla, y la
    # sombra violeta alrededor. Cejas finas y altas, de desdén; sin nariz; una boca pequeña con media sonrisa.
    ojos = np.zeros_like(cara_m)
    for x0, s_ in ((65.4, 1), (78.6, -1)):
        C.tinte(C.elipse(x0 - s_ * 0.6, 31.4, 7.4, 4.6) & cara_m, "#5a4a8a", 0.38)     # sombra de ojos, violeta
        ojos |= ojo_dibujo(C, x0, 32.0, 5.6, 3.8, ["#ffffff", "#e6faff", "#bfeaff", "#86ccf2", "#4e98d4", "#2a5c9c"], s_,
                           ceno=0.34, inclina=-0.08, almendra=0.85, giro=0.4, iris_t=1.15, pupila_t=0.0, brillos=False,
                           blanco=("#c8c4e0", "#a8a2c8", "#7c76a4"), linea="#1a1430", mira=(-s_ * 0.2, 0.1), solo=cara_m)
        # sin pupila: el centro del iris brilla pálido, como la luz dentro de la niebla
        C.tinte(C.elipse(x0 + s_ * 0.4, 32.6, 1.6, 1.4) & ojos, "#ffffff", 0.7)
        # rabillo largo: la línea de arriba sigue hacia fuera y hacia arriba, afilada
        xo = x0 - s_ * 5.6
        C.trazo([(xo + s_ * 0.6, 29.4), (xo - s_ * 1.2, 28.4), (xo - s_ * 2.6, 27.0)], "#1a1430", solo=cara_m)
        # ceja fina, alta y arqueada: nace cerca del centro y sube hacia fuera
        C.trazo(curva([(x0 + s_ * 3.0, 25.8), (x0 + s_ * 0.2, 24.2), (x0 - s_ * 3.2, 23.8), (x0 - s_ * 5.6, 24.8)], 4, cerrada=False), "#6a6296", solo=cara_m)
    # boca pequeña y cerrada, con la comisura derecha subida: media sonrisa fría. Un trazo con su sombra, sin labios
    bo = curva([(69.6, 42.4), (72.0, 42.5), (74.2, 42.2), (75.6, 41.0)], 4, cerrada=False)
    C.trazo(bo, "#3a2e5e", solo=cara_m)
    C.px([(76.2, 40.8)], "#5a5080")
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

GUIONES = {"T10": raiz, "T11": bandido, "J01": dama, "T03": hojarasca, "T04": soldadito, "T08": murcielago, "T01": diablillo, "T02": espantapajaros, "MAGO": mago, "MAGO_SIN_BASTON": mago_sin_baston, "T05": piedrecita, "T07": cazo, "T12": escarabajo}


def _tramo2(k):
    """Los villanos 13–18 están en villanos_tramo2.py (para no engordar este archivo); se cargan al pedirlos."""
    def f():
        import villanos_tramo2
        return villanos_tramo2.GUIONES2[k]()
    return f


GUIONES.update({k: _tramo2(k) for k in ("B_POLILLA", "B_SETA", "B_ANGUILA", "B_MEDUSA", "B_TOPO")})


def _tramo3(k):
    """Los villanos 19–25 están en villanos_tramo3.py; se cargan al pedirlos."""
    def f():
        import villanos_tramo3
        return villanos_tramo3.GUIONES3[k]()
    return f


GUIONES.update({k: _tramo3(k) for k in ("V_MURC_BRASAS", "V_CUBITO", "B_OJO", "V_ESC_CRISTAL", "V_LIMO", "B_GIGANTE", "V_CAZO_COBRE")})



def _tramo4(k):
    """Los villanos 26–33 están en villanos_tramo4.py; se cargan al pedirlos."""
    def f():
        import villanos_tramo4
        return villanos_tramo4.GUIONES4[k]()
    return f


GUIONES.update({k: _tramo4(k) for k in ("C26", "C27", "C29", "C30", "B_TORTUGA", "B_NUBE", "B_TORRE", "V_SAPO_GEL", "V_SAPO_BRASAS",
                                        "V_CARACOL_HOJ")})


def _tramo5(k):
    """Villanos 34–43 (en villanos_tramo5.py; los sapos y el caracol de hojalata, en villanos_tramo4.py con su base)."""
    def f():
        import villanos_tramo5
        return villanos_tramo5.GUIONES5[k]()
    return f


GUIONES.update({k: _tramo5(k) for k in ("V_AVISPAS", "V_MOSCAS", "V_VIGIA_GEL", "V_CANON_HIELO", "B_CANGREJO", "B_MIMO", "V_CICLOPE_HONDA")})


def _tramo6(k):
    """Villanos 44–55 (en villanos_tramo6.py)."""
    def f():
        import villanos_tramo6
        return villanos_tramo6.GUIONES6[k]()
    return f


GUIONES.update({k: _tramo6(k) for k in ("V_SETAS", "V_VIGIA_PIEDRA", "V_MURC_HOJALATA", "V_TROPA", "V_ANGUILA_R", "V_ESC_HIELO",
                                        "V_CANON_CRISTAL", "V_OJO_PRESUMIDO", "V_TOPOS", "B_HIDRA", "V_BANDIDO_ARENA", "V_MEDUSA_CH")})


if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(GUIONES)):
        guardar(k, GUIONES[k]())

