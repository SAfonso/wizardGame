# Cartel de «fase superada»: un pergamino entre dos rollos con pomos de madera, con hueco para dos líneas de texto
# que pone el juego. Y piezas sueltas para animarlo: el papel solo y un rollo (para desenrollarlo), el sello de lacre
# (para estamparlo), las cintas (para que ondeen) y cuatro fotogramas de chispa. Todo a 2x, como los sprites hd.
# Uso: herramientas/py src/arte/cartel.py
import rutas
import numpy as np, math
from PIL import Image
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, MADERA
from villanos_hd import curva

UI = rutas.RAIZ / "assets" / "ui"
W, H = 248, 92                     # lienzo del cartel completo
PAPEL = tonos(["#f2e4bf", "#e0ca9a", "#c9ad7a", "#ac8e5e", "#8a6c42", "#64492a", "#3e2a18"], 12)
LACRE = tonos(["#f07a6a", "#c8403a", "#9a2a2c", "#6e1a22", "#420e16"], 9)
CINTA = tonos(["#e46a5e", "#b83a3a", "#8a2630", "#5e1822", "#380c14"], 8)
ORO = tonos(["#fff6c4", "#ffd84a", "#e0a42a", "#a86a18"], 4)
TINTA_PAPEL = "#7a5a36"
# hueco para el texto, en píxeles del lienzo 248x92 (para jugabilidad)
LINEA1 = (44, 24, 204, 44)          # x0, y0, x1, y1: «¡Fase 1 superada!»
LINEA2 = (52, 50, 196, 66)          # el nombre de la siguiente fase


def papel(C, x0=24, x1=224, y0=12, y1=80):
    """Hoja con los bordes de arriba y abajo algo ondulados y gastados; se curva al entrar en los rollos."""
    arriba = [(x0 + (x1 - x0) * k / 8, y0 + (1.2 if k % 2 else -0.4) + (0.8 if k in (3, 6) else 0)) for k in range(9)]
    abajo = [(x1 - (x1 - x0) * k / 8, y1 + (1.0 if k % 2 == 0 else -0.6) - (0.8 if k in (2, 5) else 0)) for k in range(9)]
    m = C.poly(curva(arriba + abajo, 8))
    cx = (x0 + x1) / 2; u = (C.xx - cx) / ((x1 - x0) / 2)
    I = 0.86 - 0.55 * np.abs(u) ** 6 - 0.10 * (C.yy - y0) / (y1 - y0) - 0.06 * u
    r = np.random.RandomState(3); manchas = ndimage.gaussian_filter(r.rand(C.h, C.w), 6.0)
    manchas = (manchas - manchas.min()) / (manchas.max() - manchas.min())
    I = I - 0.22 * np.clip(manchas - 0.62, 0, 1) * 2.6
    C.pieza(m, C.color(np.clip(I, 0, 1), PAPEL, 0.3))
    # borde del papel oscurecido, como quemado por el tiempo
    borde = m & ~ndimage.binary_erosion(m, iterations=2)
    C.tinte(borde, "#8a6c42", 0.45)
    # orla fina de tinta parda con rombos en las esquinas, dejando limpio el hueco del texto
    ix0, ix1, iy0, iy1 = x0 + 8, x1 - 8, y0 + 6, y1 - 6
    pts = [(ix0 + 3, iy0), (ix1 - 3, iy0), (ix1, iy0 + 3), (ix1, iy1 - 3), (ix1 - 3, iy1), (ix0 + 3, iy1), (ix0, iy1 - 3), (ix0, iy0 + 3), (ix0 + 3, iy0)]
    C.trazo(pts, TINTA_PAPEL)
    for (x, y) in [(ix0, iy0), (ix1, iy0), (ix0, iy1), (ix1, iy1)]:
        C.px([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], TINTA_PAPEL)
    # florituras a media altura de los lados
    for x, d in ((ix0, 1), (ix1, -1)):
        ym = (iy0 + iy1) / 2
        C.px([(x + d * k, ym + round(1.5 * math.sin(k * 1.2))) for k in range(1, 6)], TINTA_PAPEL)
    return m


def rollo(C, cx, y0, y1, r=8, izq=True):
    """Rollo de pergamino de pie: cilindro con la espiral a la vista arriba y pomos de madera torneada."""
    cuerpo = (np.abs(C.xx - cx) <= r) & (C.yy >= y0) & (C.yy <= y1)
    cuerpo |= C.elipse(cx, y1, r, 2.6)
    I = C.I_cil_v(cx, r, spec=0.12)
    C.pieza(cuerpo, C.color(I * 0.95, PAPEL, 0.45), PAPEL[-3])
    # vueltas del papel: líneas casi verticales donde una capa tapa a la otra
    for dx in ((-4, 3) if izq else (-3, 4)):
        C.trazo([(cx + dx, y0 + 2), (cx + dx + 0.5, y1 - 1)], PAPEL[6])
    cara = C.elipse(cx, y0, r, 2.6)
    I2 = 0.7 - 0.25 * (C.xx - cx) / r
    C.pieza(cara, C.color(np.clip(I2, 0, 1), PAPEL, 0.3), PAPEL[-3])
    ang = np.arctan2((C.yy - y0) / 2.6, (C.xx - cx) / r); rr = np.hypot((C.xx - cx) / r, (C.yy - y0) / 2.6)
    espiral = cara & (np.abs(((rr * 3 - ang / (2 * math.pi)) % 1) - 0.5) < 0.16) & (rr > 0.15)
    C.rgb[espiral] = rgb(PAPEL[7])
    # pomos: un cuello corto y una bola, de madera
    for y, d in ((y0 - 1, -1), (y1 + 2, 1)):
        cuello = (np.abs(C.xx - cx) <= 2.2) & (C.yy >= min(y, y + d * 4)) & (C.yy <= max(y, y + d * 4))
        C.pieza(cuello, C.color(C.I_cil_v(cx, 2.2, spec=0.2), MADERA), MADERA[-2])
        by = y + d * 6.5
        bola = C.elipse(cx, by, 4.6, 4.0)
        C.pieza(bola, C.color(C.I_esfera(cx, by, 4.6, 4.0, spec=0.35, brillo=18), MADERA), MADERA[-2])
        anillo = (np.abs(C.xx - cx) <= 3.4) & (np.abs(C.yy - (y + d * 2.2)) <= 0.9)
        C.pieza(anillo, C.color(C.I_cil_v(cx, 3.4, spec=0.3), MADERA), MADERA[-2])
    return cuerpo


def cartel():
    C = Comp(W, H)
    papel(C)
    rollo(C, 20, 10, 82, izq=True)
    rollo(C, 228, 10, 82, izq=False)
    return C


def solo_papel():
    C = Comp(W, H); papel(C); return C


def solo_rollo():
    C = Comp(28, H); rollo(C, 14, 10, 82); return C


def sello():
    """Sello de lacre con una estrella de cinco puntas en relieve."""
    C = Comp(30, 30); cx, cy = 15, 15
    pts = [(cx + (11 + (1.4 if k % 3 == 0 else 0) - (0.8 if k % 4 == 1 else 0)) * math.cos(k * math.pi / 7),
            cy + (11 + (1.4 if k % 3 == 0 else 0) - (0.8 if k % 4 == 1 else 0)) * math.sin(k * math.pi / 7)) for k in range(14)]
    m = C.poly(curva(pts, 6))
    C.pieza(m, C.color(C.I_esfera(cx, cy, 12, 12, spec=0.35, brillo=14) * 0.9 + 0.05, LACRE))
    hundido = C.elipse(cx, cy, 7.5, 7.5)
    C.pieza(hundido, C.color(np.clip(0.55 + 0.35 * ((C.xx - cx) + (C.yy - cy)) / 8, 0, 1), LACRE, 0.2), LACRE[-3])
    estrella = [(cx + (5.8 if k % 2 == 0 else 2.4) * math.sin(k * math.pi / 5), cy - (5.8 if k % 2 == 0 else 2.4) * math.cos(k * math.pi / 5)) for k in range(10)]
    e = C.poly(estrella)
    C.pieza(e, C.color(np.clip(0.95 - 0.35 * ((C.xx - cx) + (C.yy - cy)) / 6, 0, 1), LACRE, 0.2), LACRE[-1])
    return C


def cintas():
    """Dos colas de cinta que cuelgan en V, con cola de golondrina y un pliegue cada una."""
    C = Comp(44, 36)
    for d in (-1, 1):
        x0 = 22; pts = [(x0 - 3 * d, 2), (x0 + 3 * d, 2), (x0 + 15 * d, 28), (x0 + 12 * d, 33), (x0 + 11 * d, 29), (x0 + 6 * d, 33), (x0 + 4 * d, 8)]
        m = C.poly(pts)
        u = (C.xx - x0) * d; plieg = np.sin(C.yy * 0.35 + d) * 0.25
        I = 0.75 - 0.25 * (C.yy / 34) + plieg - 0.25 * (d > 0)
        C.pieza(m, C.color(np.clip(I, 0, 1), CINTA, 0.4), CINTA[-2])
    return C


def chispas():
    """Cuatro fotogramas de un destello dorado que nace, se abre en cruz y se apaga (16x16 cada uno)."""
    tira = Image.new("RGBA", (64, 16), (0, 0, 0, 0)); px = tira.load()
    for f, L in enumerate((2, 5, 7, 3)):
        cx = f * 16 + 8; cy = 8
        for k in range(-L, L + 1):
            c = ORO[0] if abs(k) <= 1 else ORO[1] if abs(k) <= L // 2 + 1 else ORO[2]
            for (x, y) in ((cx + k, cy), (cx, cy + k)): px[x, y] = rgb(c) + (255,)
        if L >= 5:
            for s in (-2, 2):
                for (x, y) in ((cx + s, cy + s), (cx + s, cy - s)): px[x, y] = rgb(ORO[2]) + (255,)
            for (x, y) in ((cx + 1, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1)): px[x, y] = rgb(ORO[1]) + (255,)
        px[cx, cy] = (255, 255, 255, 255)
    return tira


def montaje():
    """El cartel con las cintas y el sello abajo en el centro, como quedaría al final de la animación."""
    im = Image.new("RGBA", (W, H + 24), (0, 0, 0, 0))
    ci = cintas().png(); im.alpha_composite(ci, (W // 2 - ci.width // 2, H - 14))
    im.alpha_composite(cartel().png(), (0, 0))
    se = sello().png(); im.alpha_composite(se, (W // 2 - 15, H - 24))
    return im


if __name__ == "__main__":
    UI.mkdir(parents=True, exist_ok=True)
    piezas = {"cartel_fase": cartel().png(), "cartel_papel": solo_papel().png(), "cartel_rollo": solo_rollo().png(),
              "cartel_sello": sello().png(), "cartel_cintas": cintas().png(), "cartel_chispas": chispas(),
              "cartel_montado": montaje()}
    for k, im in piezas.items():
        im.save(UI / f"{k}.png"); print(UI / f"{k}.png")
