# Interfaz del menú inicial, a 2x como los sprites hd, con el mismo estilo que el cartel de fase (pergamino, madera
# con luz arriba a la izquierda, tinta #17121f y remaches de latón):
#   boton.png / boton_pulsado.png: botón en 9-slice (64x36). Márgenes de las esquinas: izquierda 14, derecha 14,
#     arriba 10, abajo 12 px (del PNG). Las columnas del centro (14..49) son iguales entre sí: se estira en horizontal
#     sin que se note. Los dos tienen el mismo tamaño: al pulsarlo, la cara baja 3 px y desaparece el canto.
#   ico_jugar, ico_tutorial, ico_grimorio, ico_libro: iconos de 32x32 (16x16 lógicos).
# Uso: herramientas/py src/arte/interfaz.py
import rutas
import numpy as np, math
from PIL import Image
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp, MADERA
from villanos_hd import curva
from cartel import PAPEL, ORO

UI = rutas.RAIZ / "assets" / "ui"
BW, BH = 64, 36
MARGEN = {"izquierda": 14, "derecha": 14, "arriba": 10, "abajo": 12}
LATON = tonos(["#fff6c4", "#f0cc6a", "#c89234", "#8a5a1c", "#4e3010"], 6)
CANTO = tonos(["#8e5c2c", "#6a421e", "#4a2c14", "#2e1a0c"], 5)


def redondo(C, x0, y0, x1, y1, r):
    """Rectángulo de esquinas redondas (con las esquinas algo gastadas: no es un rectángulo limpio)."""
    m = (C.xx >= x0) & (C.xx <= x1) & (C.yy >= y0) & (C.yy <= y1)
    for (cx, cy) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        esq = ((C.xx < x0 + r) if cx < (x0 + x1) / 2 else (C.xx > x1 - r)) & ((C.yy < y0 + r) if cy < (y0 + y1) / 2 else (C.yy > y1 - r))
        m &= ~esq | (np.hypot(C.xx - cx, C.yy - cy) <= r)
    return m


def boton(pulsado=False):
    C = Comp(BW, BH)
    dy = 3 if pulsado else 0
    # el canto: la madera de debajo, que da grosor al botón (al pulsarlo casi no se ve)
    canto = redondo(C, 0, 4, BW - 1, BH - 1 - (0 if not pulsado else 0), 7)
    C.pieza(canto, C.color(np.clip(0.6 - (C.yy - 28) / 14, 0, 1), CANTO, 0.3))
    # el marco de madera, con la luz arriba a la izquierda y un bisel en el canto
    y1 = BH - 5 + dy
    marco = redondo(C, 0, dy, BW - 1, y1, 7)
    I = C.I_borde(marco, R=4, spec=0.2) * 0.55 + 0.42 - 0.25 * (C.yy - dy) / (y1 - dy)
    C.pieza(marco, C.color(np.clip(I * (0.86 if pulsado else 1.0), 0, 1), MADERA, 0.12), MADERA[-2])
    for (xa, xb, y) in ((8, 56, dy + 1.6), (10, 54, y1 - 1.2)):              # veta del marco, arriba y abajo
        C.trazo([(xa, y), (xb, y)], MADERA[1] if y < 10 else MADERA[5], solo=marco)
    # la placa de pergamino, hundida en el marco
    placa = redondo(C, 4, dy + 4, BW - 5, y1 - 4, 4)
    t = (C.yy - (dy + 4)) / max(1, (y1 - 4) - (dy + 4))
    Ip = 0.86 - 0.32 * t - (0.14 if pulsado else 0)
    C.pieza(placa, C.color(np.clip(Ip, 0, 1), PAPEL, 0.0), PAPEL[-2])
    # la placa queda por debajo del marco: sombra arriba (más honda si está pulsado) y luz en el borde de abajo
    sup = placa & ~np.roll(placa, 1, axis=0)
    C.rgb[sup] = rgb(PAPEL[5]); C.rgb[np.roll(sup, 1, axis=0) & placa] = rgb(PAPEL[4 if pulsado else 2])
    if pulsado: C.rgb[np.roll(sup, 2, axis=0) & placa] = rgb(PAPEL[3])
    inf = placa & ~np.roll(placa, -1, axis=0)
    C.rgb[inf] = rgb(PAPEL[0])
    # remaches de latón en las cuatro esquinas del marco
    for (x, y) in ((4.6, dy + 4.6), (BW - 5.6, dy + 4.6), (4.6, y1 - 4.4), (BW - 5.6, y1 - 4.4)):
        r = C.elipse(x, y, 2.4, 2.4)
        C.pieza(r, C.color(C.I_esfera(x - 0.5, y - 0.5, 2.4, 2.4, spec=0.8), LATON, 0), LATON[-1])
    img = C.final()
    # 9-slice: todas las columnas del centro, iguales a la del medio
    xm = BW // 2
    img[:, MARGEN["izquierda"]:BW - MARGEN["derecha"]] = img[:, xm:xm + 1]
    return Image.fromarray(img, "RGBA")


# ---------------------------------------------------------------- iconos 32x32
def ico_jugar():
    """Una punta de flecha de oro redondeada (el «play» de siempre), con un destello."""
    C = Comp(32, 32)
    m = C.poly(curva([(9, 5.4), (12, 5.6), (25.6, 13.6), (26.6, 16), (25.6, 18.4), (12, 26.4), (9, 26.6), (7.4, 24), (7.4, 8)], 4))
    C.pieza(m, C.color(np.clip(C.I_borde(m, R=5, spec=0.5) * 0.7 + 0.25 - 0.2 * (C.yy - 6) / 20, 0, 1), ORO + ["#8a4214"], 0.3), "#8a4214")
    C.trazo([(10, 9), (10, 22)], "#fffbe0", solo=m)
    C.px([(11, 8.6), (12.6, 9.6)], "#fffbe0")
    return C


def ico_tutorial():
    """La varita del hada: un palito blanco con una estrella dorada y dos chispas."""
    C = Comp(32, 32)
    a, b = (6, 27), (17, 16)
    C.pieza(C.capsula(a, b, 1.8), C.color(C.I_cil(a, b, 1.8, spec=0.4), tonos(["#ffffff", "#e4e0f0", "#a8a0c0", "#6a6088"], 6), 0), "#6a6088")
    for t in (0.3, 0.6):
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        C.pieza(C.elipse(x, y, 2.2, 2.2) & C.capsula(a, b, 2.4), C.color(C.I_esfera(x - 0.5, y - 0.5, 2.2, 2.2, spec=0.5), LATON, 0), LATON[-1])
    cx, cy = 20, 12
    pts = [(cx + (9.4 if k % 2 == 0 else 4.0) * math.sin(k * math.pi / 5 + 0.25), cy - (9.4 if k % 2 == 0 else 4.0) * math.cos(k * math.pi / 5 + 0.25)) for k in range(10)]
    e = C.poly(curva(pts, 3))
    C.pieza(e, C.color(np.clip(C.I_borde(e, R=3.5, spec=0.5) * 0.6 + 0.35 - 0.2 * (C.yy - 4) / 16, 0, 1), ORO + ["#8a4214"], 0.25), "#8a4214")
    C.px([(cx - 1, cy - 2), (cx, cy - 2), (cx - 1, cy - 1)], "#ffffff")
    for (x, y, r) in ((28, 25, 2), (6, 8, 1)):
        for k in range(-r, r + 1): C.px([(x + k, y), (x, y + k)], "#ffffff" if k == 0 else "#bfeaff")
    return C


def ico_grimorio():
    """Libro de hechizos cerrado y gordo: tapas de cuero violeta, cantoneras de latón, una runa y el broche."""
    C = Comp(32, 32)
    CUERO_V = tonos(["#c8a0e8", "#9a6cc8", "#6e46a0", "#4a2c74", "#2c1a48"], 8)
    hojas = C.poly([(7, 25.4), (25, 25.4), (26.6, 27.6), (8.6, 28.6)])                       # el canto de las hojas
    C.pieza(hojas, C.color(np.clip(0.8 - (C.yy - 25) / 6, 0, 1), PAPEL, 0.2), PAPEL[-2])
    for y in (26.4, 27.6): C.trazo([(9, y), (25, y - 0.6)], PAPEL[3], solo=hojas)
    tapa = C.poly(curva([(6, 5), (24.4, 4.2), (26.4, 5.4), (26.6, 25.4), (24.4, 26.6), (6.2, 26.4), (4.6, 25), (4.6, 6.4)], 3))
    C.pieza(tapa, C.color(np.clip(C.I_borde(tapa, R=5, spec=0.2) * 0.6 + 0.3 - 0.15 * (C.yy - 4) / 22, 0, 1), CUERO_V, 0.35), CUERO_V[-1])
    C.pieza(C.poly([(4.6, 6), (8, 5), (8, 26.4), (4.6, 25)]), C.color(C.I_cil_v(6.3, 2.2, spec=0.3), CUERO_V, 0.2), CUERO_V[-1])   # lomo
    for y in (9, 22): C.trazo([(5, y), (8, y)], LATON[2])
    for (x, y, sx, sy) in ((26, 5, -1, 1), (26, 26, -1, -1)):                                # cantoneras
        esq = C.poly([(x, y), (x + sx * 5, y), (x, y + sy * 5)])
        C.pieza(esq, C.color(C.I_borde(esq, R=2, spec=0.6) * 0.7 + 0.3, LATON, 0), LATON[-1])
    for k in range(-3, 4): C.trazo([(17 + k * 0.3, 10 + abs(k) * 0.0), (17 + k * 0.3, 10)], "#ffe08a")
    runa = [(17, 9), (17, 20)], [(13.4, 12), (17, 15), (20.6, 12)], [(14.4, 19.4), (17, 17), (19.6, 19.4)]
    for pts in runa: C.trazo(pts, "#ffe08a"); C.trazo([(x + 0.6, y + 0.8) for x, y in pts], CUERO_V[6])
    broche = C.poly([(25.4, 13), (29, 13), (29.6, 15.4), (29, 18), (25.4, 18)])
    C.pieza(broche, C.color(C.I_borde(broche, R=2, spec=0.6) * 0.7 + 0.3, LATON, 0), LATON[-1])
    C.px([(28, 15)], "#4e3010")
    return C


def ico_libro():
    """Libro de cuentos abierto: dos páginas que se curvan, unas líneas de texto y una cinta roja de marcapáginas."""
    C = Comp(32, 32)
    TAPA_R = tonos(["#f08a6a", "#c84a3a", "#8a2a2c", "#5a1820"], 6)
    tapas = C.poly(curva([(2, 11), (9, 8.4), (16, 10.6), (23, 8.4), (30, 11), (30, 26), (23, 24.6), (16, 27.4), (9, 24.6), (2, 26)], 4))
    C.pieza(tapas, C.color(np.clip(0.6 - (C.yy - 10) / 30, 0, 1), TAPA_R, 0.2), TAPA_R[-1])
    for d in (-1, 1):
        X = lambda v: 16 + d * v
        pag = C.poly(curva([(X(0.6), 9.2), (X(5), 6.6), (X(11), 6.6), (X(13.4), 8), (X(13.4), 22.4), (X(11), 21.4), (X(5), 21.6), (X(0.6), 24.6)], 4))
        u = np.abs(C.xx - 16) / 13
        Ip = 0.92 - 0.45 * np.clip(1 - u * 4, 0, 1) - (0.08 if d > 0 else 0)
        C.pieza(pag, C.color(np.clip(Ip, 0, 1), PAPEL, 0.2), PAPEL[-2])
        for k, y in enumerate((10.6, 13.2, 15.8, 18.4)):                      # renglones
            if d < 0 and k == 0:
                C.pieza(C.elipse(X(10.6), 11.4, 2.0, 2.0) & pag, C.color(C.I_esfera(X(10.6) - 0.4, 11, 2, 2, spec=0.3), TAPA_R, 0))   # letra capital
                C.trazo([(X(8.2), y), (X(3.2), y + 0.8)], PAPEL[5], solo=pag); continue
            C.trazo([(X(11.6), y), (X(3.2), y + 0.8)], PAPEL[5], solo=pag)
    C.trazo([(16, 9.6), (16, 24.4)], PAPEL[6])                               # el lomo, en el pliegue
    cinta = C.poly([(19.6, 21.6), (21.6, 21.4), (21.8, 29.6), (20.7, 28.2), (19.6, 29.8)])
    C.pieza(cinta, C.color(np.clip(0.7 - (C.yy - 21) / 14, 0, 1), TAPA_R, 0), TAPA_R[-1])
    return C


ICONOS = {"ico_jugar": ico_jugar, "ico_tutorial": ico_tutorial, "ico_grimorio": ico_grimorio, "ico_libro": ico_libro}

if __name__ == "__main__":
    UI.mkdir(parents=True, exist_ok=True)
    boton(False).save(UI / "boton.png"); boton(True).save(UI / "boton_pulsado.png")
    print(UI / "boton.png", UI / "boton_pulsado.png")
    for k, f in ICONOS.items():
        f().png().save(UI / f"{k}.png"); print(UI / f"{k}.png")
