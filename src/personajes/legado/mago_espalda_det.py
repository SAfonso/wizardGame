# Mago de espaldas para la vista de combate, al mismo nivel de detalle que los villanos.
import rutas
import numpy as np, random
from arte import Lienzo, rgb, INK
from PIL import Image

R = {
    "gris": ["#d0d0dc", "#b2b2c0", "#8e8e9e", "#6c6c7c", "#4e4e5c", "#363642"],
    "capa": ["#7a7a8e", "#5e5e72", "#46465a", "#323244", "#222232"],
    "banda": ["#5c5c6b", "#42424f", "#2c2c38"],
    "pelo": ["#fffaf0", "#e4dcc8", "#b8ad96", "#8a806c"],
    "madera": ["#d8a464", "#b47c40", "#8e5c2c", "#6a421e", "#4a2c14"],
    "piel": ["#f3c49d", "#e0a982", "#c98b6c", "#a3564a"],
    "cuerda": ["#dcc8a2", "#b89f78", "#927a58", "#6e5a40"],
}
L = Lienzo(56, 72); rnd = random.Random(21)

# bastón a la derecha, con nudos y pomo retorcido
palo = L.rect(44, 14, 46, 71)
m, col = L.volumen(palo, R["madera"], plano=1, dither=0.2)
for y in (24, 41, 58): col[y, 44:47] = rgb(R["madera"][4]); col[y - 1, 46] = rgb(R["madera"][3])
L.capa((m, col))
pomo = L.poly([(41, 14), (49, 14), (50, 9), (47, 4), (44, 3), (41, 6), (42, 10)])
m, col = L.volumen(pomo, R["madera"], dither=0.05)
L.capa((m, col))
L.pon([(43, 6), (44, 8), (45, 10), (47, 7)], "#4a2c14")                     # vetas retorcidas
L.pon([(43, 5), (42, 7)], "#f0c890")

# capa: cubre la espalda, cae en pliegues y se ensancha
capa = L.poly([(14, 34), (38, 34), (43, 50), (46, 72), (6, 72), (9, 50)])
m, col = L.volumen(capa, R["capa"], ao=0.25, dither=0.35)
for x, y0 in ((15, 44), (21, 40), (27, 39), (33, 41), (39, 46)):            # pliegues
    for y in range(y0, 72):
        if m[y, x]:
            col[y, x] = (col[y, x] * 0.72).astype(np.uint8)
            if m[y, x - 1]: col[y, x - 1] = (col[y, x - 1] * 1.12).clip(0, 255).astype(np.uint8)
L.capa((m, col))
# hombros de la túnica gris asomando bajo la capa
for d in (-1, 1):
    hom = L.elipse(26 + d * 11, 37, 6, 4.5)
    L.capa(L.volumen(hom, R["gris"], dither=0.3))
# broche y cordón de la capa
L.pon([(x, 35) for x in range(17, 36)], "#927a58"); L.pon([(x, 36) for x in range(17, 36)], "#6e5a40")

# brazo derecho hacia el bastón
manga = L.poly([(33, 36), (41, 40), (44, 46), (40, 48), (34, 42)])
L.capa(L.volumen(manga, R["gris"], dither=0.3))
mano = L.elipse(44, 46, 3.4, 3)
L.capa(L.volumen(mano, R["piel"], dither=0.2))
L.pon([(43, 44), (44, 44)], "#f3c49d")

# pelo largo y blanco bajo el sombrero
pelo = L.poly([(16, 25), (36, 25), (37, 33), (35, 41), (33, 38), (31, 45), (28, 40), (26, 47), (24, 40), (21, 45), (19, 38), (17, 42), (15, 33)])
m, col = L.volumen(pelo, R["pelo"], dither=0.3)
for x in (18, 21, 24, 27, 30, 33):
    for y in range(28, 47):
        if m[y, x]: col[y, x] = (col[y, x] * 0.82).astype(np.uint8)         # mechones
L.capa((m, col))

# sombrero: ala ancha vista desde atrás y algo de arriba, cono con la punta doblada
ala = L.elipse(26, 24, 22, 4.5)
m, col = L.volumen(ala, R["gris"], plano=1.0, dither=0.3)
L.capa((m, col))
L.pon([(x, 27) for x in range(8, 45) if m[27, x]], R["gris"][5])              # canto en sombra
cono = L.poly([(15, 23), (37, 23), (34, 14), (30, 8), (26, 4), (21, 1), (17, 2), (19, 6), (19, 13)])
m, col = L.volumen(cono, R["gris"], dither=0.35)
L.capa((m, col))
for y in range(20, 24):                                                         # banda
    for x in range(15, 38):
        if m[y, x]: col_b = R["banda"][0 if x < 22 else 1 if x < 31 else 2]; L.pon([(x, y)], col_b)
L.pon([(x, 19) for x in range(16, 37)], "#2c2c38")
L.pon([(20, 8), (21, 6), (19, 11), (22, 4)], R["gris"][0])                    # luz en la arista
L.pon([(30, 14), (31, 16), (29, 12)], R["gris"][4])                            # arruga del cono
L.pon([(25, 21), (26, 21)], "#b89f78")                                         # hebilla

im = L.png(); im.save(rutas.sprite_1x("MAGO_ESPALDA"))
b = im.resize((im.width * 8, im.height * 8), Image.NEAREST)
bg = Image.new("RGBA", b.size, (40, 36, 52, 255)); bg.alpha_composite(b); bg.save("v_mago_esp.png")
