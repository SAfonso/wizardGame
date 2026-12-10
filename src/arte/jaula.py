# La jaula del hada para el tutorial: una jaulita colgante de hierro ennegrecido y magia oscura, con los barrotes
# curvos que se juntan arriba en una corona con gancho, una base de plato y un brillo violeta enfermizo.
# Pensada para HADA_ELEMENTOS dibujada a la mitad (64x60) dentro. Dos capas del mismo tamaño (72x88):
#   JAULA_fondo.png  lo de detrás del hada: los barrotes de atrás, el suelo del plato y la neblina violeta
#   JAULA.png        lo de delante: los barrotes de delante, la corona con el gancho y el borde del plato
# Orden de dibujo: JAULA_fondo, el hada (a la mitad, con la esquina en HADA_EN), JAULA.
# Y cuatro trozos sueltos para cuando se rompe: JAULA_trozo1..4.png.
# Uso: herramientas/py src/arte/jaula.py
import rutas
import math
import numpy as np
from PIL import Image
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva

W, H = 72, 94
CX = 36
HADA_EN = (4, 31)                      # esquina del hada a la mitad (64x60) dentro de la jaula: los pies en el plato
HIERRO_O = tonos(["#a8a2c4", "#77708f", "#544d6c", "#3a344e", "#262236", "#16131f"], 10)   # hierro ennegrecido, frío
VIOLETA = tonos(["#f4dcff", "#d29af0", "#a65ad8", "#7430a8", "#481c6e"], 7)
NIEBLA = "#a050e0"

# perfil de la jaula: radio de los barrotes según la altura (se juntan arriba, panza abajo)
_P = curva([(17, 3.0), (22, 13), (30, 23.5), (46, 31), (64, 33.4), (78, 31.6), (85, 29.6)], 10, cerrada=False)
_PY = np.array([p[0] for p in _P]); _PR = np.array([p[1] for p in _P])
Y_ARRIBA, Y_BASE = 17, 85
DELANTE = [math.radians(a) for a in (-67.5, -22.5, 22.5, 67.5)]       # la cara del hada queda en el hueco del centro
DETRAS = [math.radians(a) for a in (135, 225)]                      # los de atrás asoman entre los de delante (sin el central:
                                                                    # quedaba tapado por el hada y parecía una varilla que acababa en su cabeza)


def radio(y): return float(np.interp(y, _PY, _PR))


def barrote(C, theta, ramp, r=0.95, pinchos=False):
    """Un barrote curvo: una sola pieza con su sombreado de cilindro a lo largo de la curva."""
    ys = np.linspace(Y_ARRIBA + 1, Y_BASE, 24)
    pts = [(CX + radio(y) * math.sin(theta), y + 2.2 * (1 - math.cos(theta)) * (y - Y_ARRIBA) / (Y_BASE - Y_ARRIBA)) for y in ys]
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        s = C.capsula(a, b, r); nuevo = s & ~m
        I[nuevo] = C.I_cil(a, b, r + 0.4, spec=0.6, brillo=10)[nuevo]; m |= s
    luz = 0.55 + 0.45 * math.cos(theta + 0.5)            # los de delante a la izquierda, más claros
    C.pieza(m, C.color(np.clip(I * (0.55 + 0.45 * luz), 0, 1), ramp, 0.2), ramp[-2])
    if pinchos:                                           # dos espinas cortas hacia fuera, de hierro
        for t in (0.42, 0.7):
            y = Y_ARRIBA + t * (Y_BASE - Y_ARRIBA); x = CX + radio(y) * math.sin(theta)
            d = 1 if math.sin(theta) >= 0 else -1
            e = C.poly([(x, y - 1.6), (x + d * 3.2, y - 2.6), (x, y + 0.6)])
            C.pieza(e, C.color(np.clip(C.I_borde(e, R=1, spec=0.4) * 0.6 + 0.2, 0, 1), ramp, 0), ramp[-2])
    return m, pts


def anillo(C, y, rx, ry, grueso, ramp, mitad):
    """Media argolla horizontal (mitad 'delante' o 'detras') como un toro aplanado."""
    m = C.elipse(CX, y, rx + grueso / 2, ry + grueso / 2) & ~C.elipse(CX, y - 0.6, rx - grueso / 2, max(0.5, ry - grueso / 2))
    m &= (C.yy >= y) if mitad == "delante" else (C.yy < y + 0.5)
    t = np.clip((C.yy - (y - ry)) / (2 * ry + grueso), 0, 1)
    I = C._I(-(C.xx - CX) / (rx + 2), (t - 0.5) * 1.6 - 0.2, np.ones_like(t), spec=0.4)
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, 0.25), ramp[-2])
    return m


def capa_fondo():
    C = Comp(W, H)
    # el suelo: el plato visto desde arriba, oscuro, con un círculo de runas violetas casi apagadas
    suelo = C.elipse(CX, Y_BASE, 29.6, 5.6)
    I = np.clip(0.42 - 0.25 * (C.xx - CX) / 30 - 0.15 * (C.yy - Y_BASE) / 6, 0, 1)
    C.pieza(suelo, C.color(I, HIERRO_O, 0.3))
    runa = suelo & (np.abs(np.hypot((C.xx - CX) / 22, (C.yy - Y_BASE) / 3.8) - 1) < 0.1) & ((C.xx.astype(int) // 3) % 3 != 0)
    C.rgb[runa] = rgb(VIOLETA[4])
    # los barrotes de atrás, más oscuros
    for th in DETRAS:
        m, _ = barrote(C, th, HIERRO_O[2:] + [HIERRO_O[-1]] * 2, r=0.8)
        C.tinte(m & (C.yy > Y_ARRIBA + 14), VIOLETA[3], 0.35)
    anillo(C, Y_BASE - 0.5, 29.6, 5.6, 2.2, HIERRO_O, "detras")
    img = C.final()
    img[C.dueno < 0] = 0                    # sin tinta: es el interior de la jaula, el contorno lo pone la capa de delante
    # la neblina violeta dentro de la jaula: luz enfermiza que sube del plato, en tramado (sin medias tintas raras)
    yy, xx = C.yy, C.xx
    dentro = np.zeros((H, W), bool)
    for y in range(Y_ARRIBA + 4, Y_BASE + 1):
        r = radio(y) - 1.5; dentro[y, max(0, int(CX - r)):int(CX + r) + 1] = True
    f = 0.9 * np.clip((yy - 26) / (Y_BASE - 26), 0, 1) ** 1.2 * np.clip(1 - np.abs(xx - CX) / 34, 0, 1) ** 0.6
    f = f + 0.35 * np.exp(-((xx - CX) ** 2 + (yy - 50) ** 2) / 300)
    niv = np.clip(np.round(f * 3 + (BAYER[yy.astype(int) % 4, xx.astype(int) % 4] - 0.5) * 0.9), 0, 3)
    alfa = np.array([0, 90, 145, 190])[niv.astype(int)]
    halo = dentro & (alfa > 0) & (img[..., 3] == 0)
    img[halo, :3] = rgb(NIEBLA); img[halo, 3] = alfa[halo]
    # sobre el suelo, el brillo tiñe el hierro
    s = suelo & (img[..., 3] == 255)
    img[s, :3] = (img[s, :3] * 0.7 + np.array(rgb(VIOLETA[3])) * 0.3).astype(np.uint8)
    return img


def corona(C, y0=Y_ARRIBA, x=CX, gema=True):
    """La corona donde se juntan los barrotes: un capuchón de hierro con remaches, la gema violeta y la argolla."""
    cap = C.poly(curva([(x - 9, y0 + 3.4), (x - 7, y0 - 1.4), (x - 3.4, y0 - 4.6), (x, y0 - 5.6), (x + 3.4, y0 - 4.6), (x + 7, y0 - 1.4), (x + 9, y0 + 3.4), (x, y0 + 5.4)], 5))
    C.pieza(cap, C.color(C.I_esfera(x - 2.4, y0 - 2.4, 10, 8, spec=0.7, brillo=14), HIERRO_O, 0.2), HIERRO_O[-2])
    for dx in (-6, 6):
        C.pieza(C.elipse(x + dx, y0 + 1.6, 1.3, 1.3), C.color(C.I_esfera(x + dx - 0.4, y0 + 1.2, 1.3, 1.3, spec=0.8), HIERRO_O, 0), HIERRO_O[-1])
    if gema:
        g = C.poly([(x, y0 - 2.6), (x + 2.6, y0 + 0.6), (x, y0 + 4), (x - 2.6, y0 + 0.6)])
        C.pieza(g, C.color(np.clip(C.I_borde(g, R=1.6, spec=0.8) * 0.8 + 0.15, 0, 1), VIOLETA, 0), VIOLETA[-1])
        C.px([(x - 1, y0 - 0.6)], "#ffffff")
    # la argolla de colgar y el cuello que la une
    cu = (np.abs(C.xx - x) <= 1.6) & (C.yy >= y0 - 9) & (C.yy <= y0 - 4.6)
    C.pieza(cu, C.color(C.I_cil_v(x, 1.6, spec=0.5), HIERRO_O), HIERRO_O[-2])
    ar = C.elipse(x, y0 - 12.4, 4.4, 4.2) & ~C.elipse(x, y0 - 12.4, 2.2, 2.0)
    I = C._I(-(C.xx - x) / 4.4, -(C.yy - (y0 - 12.4)) / 4.2, np.ones_like(C.xx) * 0.5, spec=0.6)
    C.pieza(ar, C.color(np.clip(I, 0, 1), HIERRO_O, 0.2), HIERRO_O[-2])
    return cap


def capa_delante():
    C = Comp(W, H)
    # el plato de la base: canto con grosor y una perilla debajo
    canto = (C.elipse(CX, Y_BASE + 3, 31.2, 6.2) | (C.elipse(CX, Y_BASE, 31.2, 6.2) & (C.yy >= Y_BASE))) & (C.yy >= Y_BASE)
    I = np.clip(0.55 - 0.35 * (C.xx - CX) / 31 - 0.2 * (C.yy - Y_BASE) / 9, 0, 1)
    C.pieza(canto, C.color(I, HIERRO_O, 0.3), HIERRO_O[-2])
    for k, x in enumerate(range(CX - 24, CX + 25, 8)):                    # runas violetas en el canto
        y = Y_BASE + 4.6 + 1.4 * math.sqrt(max(0, 1 - ((x - CX) / 31) ** 2)) - 0.4
        C.px([(x, y), (x + 1, y - 1), (x + 2, y)] if k % 2 else [(x, y - 1), (x + 1, y), (x + 1, y - 1)], VIOLETA[2])
    pe = C.poly(curva([(CX - 5, Y_BASE + 7.6), (CX + 5, Y_BASE + 7.6), (CX + 2.4, Y_BASE + 10.4), (CX, Y_BASE + 11), (CX - 2.4, Y_BASE + 10.4)], 4))
    C.pieza(pe, C.color(C.I_esfera(CX - 1.4, Y_BASE + 7.6, 5, 3.4, spec=0.5), HIERRO_O), HIERRO_O[-2])
    anillo(C, Y_BASE - 0.5, 29.6, 5.6, 2.2, HIERRO_O, "delante")
    # los barrotes de delante, con espinas en los de los lados
    for th in DELANTE:
        barrote(C, th, HIERRO_O, pinchos=abs(math.sin(th)) > 0.7)
    corona(C)
    img = C.final()
    # reflejo violeta enfermizo en el lado de dentro de los barrotes (lo que mira a la neblina)
    sil = img[..., 3] == 255
    yy, xx = C.yy, C.xx
    interior = sil & (yy > Y_ARRIBA + 8) & (yy < Y_BASE - 1)
    lado = interior & ~np.roll(sil, 1, axis=1) & (xx > CX + 2) | interior & ~np.roll(sil, -1, axis=1) & (xx < CX - 2)
    tinta = np.all(img[..., :3] == np.array([0x17, 0x12, 0x1f]), axis=2)
    cerca = lado & ~tinta
    img[cerca, :3] = rgb(VIOLETA[2])
    return img


# ---------------------------------------------------------------- trozos sueltos para cuando se rompe
def trozo_barrote():
    """Un trozo de barrote doblado con una espina (16x20)."""
    C = Comp(16, 20)
    pts = curva([(4, 2), (6, 8), (7, 13), (11, 18)], 6, cerrada=False)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        s = C.capsula(a, b, 1.0); n = s & ~m; I[n] = C.I_cil(a, b, 1.4, spec=0.6)[n]; m |= s
    C.pieza(m, C.color(I, HIERRO_O, 0.2), HIERRO_O[-2])
    e = C.poly([(7.4, 9), (11.4, 7.6), (7.6, 11.4)])
    C.pieza(e, C.color(np.clip(C.I_borde(e, R=1, spec=0.4) * 0.6 + 0.2, 0, 1), HIERRO_O, 0), HIERRO_O[-2])
    C.px([(4, 2), (11, 18)], VIOLETA[1])                                     # las puntas rotas aún brillan
    return C


def trozo_corona():
    """La corona con la argolla, arrancada (22x22)."""
    C = Comp(22, 22); corona(C, y0=15, x=11, gema=False)
    C.px([(6, 20), (16, 20), (11, 20.6)], VIOLETA[2])
    return C


def trozo_plato():
    """Un pedazo del borde del plato, con dos runas (22x12)."""
    C = Comp(22, 12)
    m = C.poly(curva([(2, 3), (10, 5.6), (20, 3.4), (20.4, 7.4), (11, 10), (2.6, 7.4)], 4))
    I = np.clip(0.6 - 0.3 * (C.xx - 11) / 10 - 0.25 * (C.yy - 3) / 7, 0, 1)
    C.pieza(m, C.color(I, HIERRO_O, 0.3), HIERRO_O[-2])
    C.trazo([(3, 4), (10, 6.4), (19, 4.4)], HIERRO_O[1], solo=m)
    C.px([(7, 7), (8, 6.6), (9, 7), (14, 7), (15, 7.6), (15, 6.6)], VIOLETA[2])
    return C


def trozo_gema():
    """La gema violeta de la corona, suelta y aún encendida (12x14)."""
    C = Comp(12, 14); x, y = 6, 7
    g = C.poly([(x, 1.4), (x + 4.4, y - 0.6), (x + 0.6, 12.6), (x - 4.2, y)])
    C.pieza(g, C.color(np.clip(C.I_borde(g, R=2.4, spec=0.8) * 0.8 + 0.15, 0, 1), VIOLETA, 0), VIOLETA[-1])
    C.trazo([(x, 2.6), (x - 0.4, 11)], VIOLETA[1], solo=g)
    C.px([(x - 2, y - 1), (x - 1, y - 2)], "#ffffff")
    return C


TROZOS = {"JAULA_trozo1": trozo_barrote, "JAULA_trozo2": trozo_corona, "JAULA_trozo3": trozo_plato, "JAULA_trozo4": trozo_gema}

if __name__ == "__main__":
    Image.fromarray(capa_delante(), "RGBA").save(rutas.sprite_hd("JAULA"))
    Image.fromarray(capa_fondo(), "RGBA").save(rutas.sprite_hd("JAULA_fondo"))
    for k, f in TROZOS.items(): f().png().save(rutas.sprite_hd(k))
    print(rutas.sprite_hd("JAULA"), rutas.sprite_hd("JAULA_fondo"), *[rutas.sprite_hd(k) for k in TROZOS])
