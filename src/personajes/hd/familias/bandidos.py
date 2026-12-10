# Familia del bandido de niebla (T11, en villanos_hd.py). Las variantes parten del dibujo base,
# importado y no copiado, para que hereden cualquier arreglo futuro del bandido.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from villanos_hd import bandido, curva, NIEBLA, CAPA_V

ARENA = tonos(["#fbf0d0", "#e8d2a0", "#ccae78", "#aa8a58", "#866a44", "#624c38", "#42322e", "#282024"], 10)


def piezas_de(C, ramp, minimo=0.7):
    """Índices de las piezas que están pintadas sobre todo con una rampa (así no dependo del orden del dibujo base)."""
    cols = {tuple(rgb(c)) for c in ramp}
    out = []
    for i in range(len(C.piezas)):
        vis = C.dueno == i
        if vis.sum() < 6: continue
        px = C.rgb[vis]
        if np.mean([tuple(p) in cols for p in px]) >= minimo: out.append(i)
    return out


def a_rampa(C, m, de, a, aclara=0):
    """Cambia el material: cada tono de la rampa vieja pasa al tono de la misma luz en la nueva."""
    viejo = np.array([rgb(c) for c in de], int); nuevo = np.array([rgb(c) for c in a])
    px = C.rgb[m].astype(int)
    d = ((px[:, None, :] - viejo[None, :, :]) ** 2).sum(axis=2); k = d.argmin(axis=1)
    k = np.clip(np.round(k * (len(a) - 1) / (len(de) - 1)).astype(int) - aclara, 0, len(a) - 1)
    C.rgb[m] = nuevo[k]


def hoyos(C, m, pts, ramp=ARENA):
    """Poros de la arena apelmazada: hueco en sombra con el labio claro abajo a la derecha."""
    for x, y, r in pts:
        h = C.elipse(x, y, r, r * 0.75) & m
        C.tinte(h, ramp[8], 0.6)
        C.tinte(C.elipse(x + 0.7, y + 0.8, r, r * 0.75) & ~h & m, ramp[1], 0.5)


def bola(C, x, y, rx, ry, ramp=ARENA, spec=0.25):
    m = C.elipse(x, y, rx, ry)
    C.pieza(m, C.color(C.I_esfera(x - rx * 0.3, y - ry * 0.3, rx, ry, spec=spec), ramp, dither=0.2), perfil=ramp[8])
    return m


def chorro(C, pts, r0, r1, ramp=ARENA):
    """Chorrito de arena que cae: tubo curvo que se adelgaza, con luz a la izquierda."""
    P = curva(pts, 5, cerrada=False)
    for k, (a, b) in enumerate(zip(P, P[1:])):
        t0 = k / (len(P) - 1); r = r0 + (r1 - r0) * t0
        m = C.capsula(a, b, r, r * 0.95)
        C.pieza(m, C.color(C.I_cil(a, b, r, spec=0.2), ramp, dither=0.15), perfil=None if k else ramp[8])


def bandido_arena():
    """V_BANDIDO_ARENA: el mismo bandido, con cuerpo de arena apelmazada que se desmorona y un puñado listo para tirar."""
    C = bandido(); rnd = random.Random(54)
    cuerpo_i = min(i for i, (m, _) in enumerate(C.piezas) if m[110, 60])      # el cuerpo es lo primero que se pinta
    niebla = [i for i in piezas_de(C, NIEBLA) if i != cuerpo_i]                  # cara y mano
    capa = piezas_de(C, CAPA_V, 0.4)                                            # poncho, ala y copa
    # 1. la parte de abajo deja de deshacerse en jirones: es arena que cuelga en tres goterones pesados
    jirones = np.zeros_like(C.dueno, bool)
    for c in (NIEBLA[3], NIEBLA[4], NIEBLA[5], "#2a2640"):
        jirones |= np.all(C.rgb == np.array(rgb(c)), axis=2)
    abajo = C.yy >= 92.5
    borrar = abajo & ((C.dueno == cuerpo_i) | ((C.dueno == 10 ** 6) & jirones))
    C.dueno[borrar] = -1
    forma = C.poly(curva([(32, 88), (88, 88), (89, 96), (84, 104), (76, 110), (70, 115), (66, 121), (63.5, 126),
                          (60, 124), (57.5, 119), (52, 114), (44, 108), (36, 100), (31, 94)], 7))   # embudo que se retuerce
    for x, y, r in [(35.5, 99, 2.6), (45, 108.5, 2.2), (83.5, 104, 2.4), (72, 113.5, 2.0), (56.5, 118, 1.6)]:
        forma |= C.elipse(x, y, r * 1.1, r)                                     # terrones en el borde: se desmorona
    I = np.clip(C.I_borde(forma, spec=0.1) * 0.6 + C.I_esfera(54, 90, 34, 30) * 0.5 - np.clip((C.yy - 100) / 60, 0, 0.25), 0, 1)
    col = C.color(I, ARENA, dither=0.4)
    libre = forma & ((C.dueno == -1) | (C.dueno == cuerpo_i))
    C.rgb[libre] = col[libre]; C.dueno[libre] = cuerpo_i
    m0, perf0 = C.piezas[cuerpo_i]; C.piezas[cuerpo_i] = (m0 | forma, perf0)
    vis = C.dueno == cuerpo_i
    for j, y0 in enumerate([97, 104, 111, 118]):                                 # vetas de arena que dan la vuelta al embudo
        yb = y0 + 0.010 * (C.xx - 60) ** 2 + 0.12 * (C.xx - 60) + 0.6 * np.sin(C.xx / 7 + j)
        C.tinte(vis & abajo & (C.yy - yb >= 0) & (C.yy - yb < 1.4), ARENA[7], 0.38)
        C.tinte(vis & abajo & (yb - C.yy > 0) & (yb - C.yy <= 1.2), ARENA[1], 0.35)
    hoyos(C, vis & abajo, [(42, 99, 1.4), (72, 101, 1.5), (56, 106, 1.2), (66, 112, 1.1), (50, 108, 1.0)])
    # 2. cara y mano: la niebla pasa a arena con la misma luz; las volutas sueltas de niebla se quitan
    for i in niebla:
        a_rampa(C, C.dueno == i, NIEBLA, ARENA, aclara=2)
    sueltas = (C.dueno == 10 ** 6) & jirones & (C.yy < 50)
    cara_i = [i for i in niebla if C.piezas[i][0][38, 60]]
    if cara_i:
        cara = C.dueno == cara_i[0]
        C.rgb[sueltas & ndimage.binary_dilation(cara, iterations=1)] = rgb(ARENA[6])
        C.dueno[sueltas & ~cara] = -1
        hoyos(C, cara, [(51, 42, 1.0), (69, 41, 1.0)])
    # 3. la mano de la navaja: dedos de arena cerrados sobre el mango, con nudillos
    for k, (a, b) in enumerate([((22.5, 75.6), (18.6, 76.6)), ((23.0, 78.2), (18.4, 79.0)), ((23.0, 80.8), (18.8, 81.2))]):
        C.pieza(C.capsula(a, b, 1.35, 1.15), C.color(C.I_cil(a, b, 1.35, spec=0.15), ARENA, dither=0.1), perfil=ARENA[8])
        C.px([(b[0] + 0.4, b[1] - 0.8)], ARENA[1])                                   # nudillo con luz
    C.pieza(C.capsula((24.5, 74.6), (20.6, 74.4), 1.2, 1.0), C.color(C.I_cil((24.5, 74.6), (20.6, 74.4), 1.2, spec=0.2), ARENA, dither=0), perfil=ARENA[8])   # pulgar por encima
    chorro(C, [(21, 83), (21.4, 86), (21, 88.5)], 1.4, 1.0)
    # 4. la otra mano asoma del poncho cerrada en un puño lleno de arena, que se le escapa por arriba y por abajo
    nudos = [((97.5, 73.6), (103.4, 74.2), 1.45), ((97.5, 76.4), (104.0, 76.8), 1.5),
             ((97.5, 79.2), (103.6, 79.6), 1.45), ((97.5, 81.8), (102.4, 82.0), 1.3)]   # dedos doblados, de índice a meñique
    palma = C.poly(curva([(93, 72.5), (99, 71.5), (101, 78), (99, 84), (93.5, 84), (92, 78)], 6))
    C.pieza(palma, C.color(np.clip(C.I_borde(palma, spec=0.1) * 0.6 + C.I_esfera(95, 75, 7, 8) * 0.45, 0, 1), ARENA, dither=0.2), perfil=ARENA[8])
    asoma = C.poly(curva([(99.5, 73), (101, 69.8), (104, 69.2), (106, 71), (104.5, 73.4)], 5))      # arena que rebosa del puño
    C.pieza(asoma, C.color(np.clip(C.I_esfera(102, 70, 4, 3, spec=0.2) * 0.8 + 0.15, 0, 1), ARENA, dither=0.3), perfil=ARENA[7])
    for a, b, r in nudos:
        C.pieza(C.capsula(a, b, r, r * 0.95), C.color(C.I_cil(a, b, r, spec=0.2), ARENA, dither=0.1), perfil=ARENA[8])
        C.px([(b[0] - 0.6, b[1] - r * 0.6)], ARENA[1])                            # nudillo con luz
    pulgar = C.capsula((95.5, 79.5), (101.2, 72.6), 1.35, 1.15)
    C.pieza(pulgar, C.color(C.I_cil((95.5, 79.5), (101.2, 72.6), 1.35, spec=0.2), ARENA, dither=0), perfil=ARENA[8])
    chorro(C, [(100.5, 84), (100.9, 87), (100.6, 90)], 1.5, 1.0)                    # se escapa por debajo del meñique
    bola(C, 100.6, 93.5, 1.4, 1.2)
    # 5. la punta del embudo se escurre en un chorrito y del borde se desprenden grumos
    chorro(C, [(61.6, 123), (61.3, 126), (61.6, 128.5)], 1.6, 1.1)
    for x, y, r in [(40.5, 113.5, 1.6), (76.5, 118.5, 1.4)]:                     # terrones que caen
        bola(C, x, y, r * 1.15, r)
    # 6. matiz del desierto en el poncho y el sombrero: sombras más cálidas, brillos de polvo, sin recolorear
    tela = np.isin(C.dueno, capa)
    lum = C.rgb.astype(float).mean(axis=2) / 255
    C.tinte(tela & (lum < 0.22), "#4a2a2a", 0.3)
    C.tinte(tela & (lum > 0.34), "#d8b07a", 0.12)
    rebote = tela & (C.yy > 80)                                                  # la arena de abajo rebota luz cálida
    C.tinte(rebote, "#9c6a3a", 0.18)
    # 7. polvo posado en lo alto del poncho, en manchas suaves (no un filo), y montoncitos de arena en el ala
    rs = np.random.RandomState(54)
    nub = ndimage.gaussian_filter(rs.rand(C.h, C.w), 3); nub = (nub - nub.min()) / (nub.max() - nub.min())
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16
    poncho = np.isin(C.dueno, [i for i in capa if C.piezas[i][0][80, 60]])
    alto = np.clip((70 - C.yy) / 20, 0, 1)
    polvo = poncho & (nub * alto * 1.6 > 0.35 + bay[C.yy.astype(int) % 4, C.xx.astype(int) % 4] * 0.5)
    C.tinte(polvo, ARENA[2], 0.35)
    for x, y, rx in [(36, 25.2, 5.8), (84, 25.2, 4.8)]:                         # montoncitos en el ala, junto a la copa
        m = C.elipse(x, y + 1.8, rx, 3.0) & (C.yy < y + 1.9)
        Im = np.clip(C.I_esfera(x - 1.8, y - 0.2, rx, 3.0, spec=0.3) * 0.55 + 0.45, 0, 1)
        C.pieza(m, C.color(Im, ARENA, dither=0.3), perfil=ARENA[6])
        hoyos(C, m, [(x + 1.5, y + 0.6, 0.7)])
    return C


GUIONES = {"V_BANDIDO_ARENA": bandido_arena}
