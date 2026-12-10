# El mago de frente, de cuerpo entero y de pie (112x160): para la historia y el menú, encima del cielo de noche.
# Parte del diseño de assets/sprites/mago_frontal/ y comparte colores con el mago de espaldas (mago() en villanos_hd.py):
# sombrero y túnica grises, capa oscura, pelo y barba blancos, cinturón de cuerda y bastón con la piedra azul.
import math, random
import numpy as np
from hd import tonos
from hd2 import Comp, union_I, mechon, dedos
from villanos_hd import tela, curva, GRIS, CAPA, PELO, PIELM, MAD_M

CUERDA = tonos(["#f0e4c4", "#dcc8a2", "#b89f78", "#927a58", "#6e5a40", "#4a3a28"], 8)
ZAPATO = tonos(["#9a6a50", "#6a4030", "#4f2e22", "#3a2018", "#2a1610"], 7)
FORRO = tonos(["#7a6e92", "#5a4e72", "#423a58", "#2c263e", "#1c1828"], 8)       # forro de la capa, algo más violeta
LATON = tonos(["#fff0c0", "#e0bc68", "#b08436", "#7a5418", "#46300c"], 7)       # hebilla del sombrero
GEMA = tonos(["#e8f8ff", "#9bdcff", "#3a8ad0", "#1e4f8c"], 6)
BARBA = tonos(["#ffffff", "#f6f2e8", "#e4dccc", "#c8bea8", "#a49a86", "#7a7062", "#544c44"], 10)   # barba y pelo blancos
CINTA = tonos(["#6c6c7c", "#42424f", "#22222c", "#121218"], 8)


def mecha(C, pts, r0, r1, ramp, perfil, solo=None, f=1.0):
    """Mecha de pelo ondulada: tubo que sigue una curva y se afila; luz arriba a la izquierda y una hebra clara dentro."""
    camino = curva(pts, 6, cerrada=False); n = len(camino) - 1
    m = np.zeros((C.h, C.w), bool)
    for i, (a, b) in enumerate(zip(camino, camino[1:])):
        m |= C.capsula(a, b, r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n)
    if solo is not None: m &= solo
    if not m.any(): return m
    I = C.I_borde(m, R=r0 + 0.5, spec=0.25) * 0.6 + 0.4
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.2), perfil=perfil)
    C.trazo([(x - 0.6, y) for x, y in camino[1:int(n * 0.6)]], ramp[1] if f > 0.9 else ramp[3], solo=m)
    return m


def mago_frente():
    C = Comp(112, 160); rnd = random.Random(31)
    cx = 52                                                      # eje del cuerpo; el bastón va a la derecha

    # ---- zapatos de cuero: asoman bajo el dobladillo con la puntera hacia fuera y algo levantada, suela con grosor
    for d in (-1, 1):
        x = cx + d * 8
        suela = C.poly(curva([(x - d * 5, 156), (x + d * 6, 156), (x + d * 10, 155.4), (x + d * 10.5, 157.6), (x + d * 4, 158.6), (x - d * 5, 158.6)], 6))
        C.pieza(suela, C.color(C.I_borde(suela) * 0.5, ZAPATO), perfil=ZAPATO[6])
        pie = C.poly(curva([(x - d * 5, 157), (x - d * 5.5, 150), (x, 147.5), (x + d * 5, 149.5), (x + d * 9, 152.5), (x + d * 11.5, 153), (x + d * 10.5, 156.2), (x + d * 4, 157)], 6))
        C.pieza(pie, C.color(C.I_esfera(x + d * 1.5 - 2, 150.5, 10, 7, spec=0.45), ZAPATO), perfil=ZAPATO[6])
        C.trazo([(x - 2, 150), (x + d * 3, 150.4), (x + d * 7, 152.4)], ZAPATO[0], solo=pie)      # brillo del cuero
        C.trazo([(x - d * 4, 156.4), (x + d * 9, 156.4)], ZAPATO[5], solo=pie)                  # pliegue sobre la suela
        for k in range(3): C.px([(x + d * (2 + k * 2.6), 155.2)], ZAPATO[2])                    # costura de la pala

    # ---- túnica gris: cae hasta el suelo y se abre abajo, con pliegues verticales y dobladillo cosido
    tun = C.poly(curva([(cx - 9, 64), (cx - 17, 69), (cx - 19, 84), (cx - 18, 102), (cx - 21, 122), (cx - 25, 140), (cx - 27, 150),
                        (cx - 14, 150), (cx - 1, 147), (cx + 11, 150), (cx + 26, 150), (cx + 24, 140), (cx + 21, 122),
                        (cx + 18, 102), (cx + 19, 84), (cx + 17, 69), (cx + 9, 64)], 8))
    base = C.I_borde(tun) * 0.6 + C.I_cil_v(cx - 3, 26, spec=0.08) * 0.45
    C.pieza(tun, tela(C, tun, GRIS, cx - 6, 11, amp=0.5, base=base), perfil=GRIS[9])
    for x in range(cx - 25, cx + 26, 3):                                                    # puntadas del dobladillo
        y = 147.5 + 1.0 * math.sin((x - cx) / 6)
        C.px([(x, y)], GRIS[6] if (x // 3) % 2 else GRIS[7])
    C.trazo([(cx - 22, 145.5), (cx - 12, 148), (cx, 146.8), (cx + 12, 148), (cx + 22, 145.8)], GRIS[2], solo=tun)

    for x0, x1 in [(cx - 13, cx - 17), (cx - 5, cx - 7), (cx + 4, cx + 5), (cx + 12, cx + 16)]:     # pliegues hondos bajo el cinturón
        C.trazo(curva([(x0, 108), (x0 + (x1 - x0) * 0.4 + 0.6, 124), (x1, 145)], 6, cerrada=False), GRIS[7], solo=tun)
        C.trazo(curva([(x0 - 1, 110), (x0 + (x1 - x0) * 0.4 - 0.4, 124), (x1 - 1, 144)], 6, cerrada=False), GRIS[2], solo=tun)
    # ---- cinturón de cuerda trenzada: hebras que se cruzan, nudo a un lado y dos cabos con borla deshilachada
    cy_b = lambda x: 104 + 0.006 * (x - cx) ** 2
    for x in np.arange(cx - 20, cx + 20.5, 2.0):
        y = cy_b(x)
        h = C.elipse(x, y, 1.9, 1.5, rot=-0.7)
        C.pieza(h, C.color(C.I_esfera(x - 0.5, y - 0.6, 1.9, 1.5, spec=0.25), CUERDA, dither=0), perfil=CUERDA[6])
    nudo = C.elipse(cx - 7, 105, 3.2, 2.8)
    C.pieza(nudo, C.color(C.I_esfera(cx - 8, 104, 3.2, 2.8, spec=0.3), CUERDA, dither=0), perfil=CUERDA[6])
    C.trazo([(cx - 9, 104), (cx - 6, 106.5)], CUERDA[5], solo=nudo)
    for k, (a, b) in enumerate([((cx - 8, 107), (cx - 11, 122)), ((cx - 6, 107), (cx - 5, 119))]):
        tramo = C.capsula(a, b, 1.4, 1.2)
        C.pieza(tramo, C.color(C.I_cil(a, b, 1.4, spec=0.25), CUERDA, dither=0), perfil=CUERDA[6])
        for t in (0.3, 0.6): C.px([(a[0] + (b[0] - a[0]) * t + 0.6, a[1] + (b[1] - a[1]) * t)], CUERDA[4])   # vueltas del cabo
        bx, by = b
        bor = C.poly(curva([(bx - 2, by - 1), (bx + 2, by - 1), (bx + 2.6, by + 4), (bx - 2.6, by + 4)], 4))
        C.pieza(bor, C.color(C.I_borde(bor, spec=0.2), CUERDA, dither=0), perfil=CUERDA[6])
        for dx in (-2, -1, 0, 1, 2): C.px([(bx + dx, by + 4.6 + (dx % 2))], CUERDA[3 if dx % 2 else 2])   # flecos
        C.trazo([(bx - 2, by), (bx + 2, by)], CUERDA[5], solo=bor)                         # atadura de la borla

    # ---- capa oscura: dos paños que caen de los hombros hasta el suelo, el borde vuelto enseña el forro
    for d in (-1, 1):
        pts = [(cx + d * 12, 66), (cx + d * 21, 70), (cx + d * 25, 90), (cx + d * 29, 118), (cx + d * 33, 140), (cx + d * 36, 155),
               (cx + d * 29, 157), (cx + d * 22, 156), (cx + d * 20, 132), (cx + d * 17, 108), (cx + d * 16, 86)]
        panel = C.poly(curva(pts, 8))
        C.pieza(panel, tela(C, panel, CAPA, cx + d * 25, 9, amp=0.6, base=C.I_borde(panel)), perfil=CAPA[9])
        # el forro asoma en el borde de dentro, como una franja que sigue la caída
        borde_in = panel & (np.abs(C.xx - (cx + d * (16 + (C.yy - 86) * 0.09))) < 2.2) & (C.yy > 84)
        C.pieza(borde_in, C.color(C.I_cil_v(cx + d * 18, 3, spec=0.1) * 0.85, FORRO, dither=0.2), perfil=FORRO[7])
        for y in range(90, 154, 4):                                                       # puntadas del borde
            C.px([(cx + d * (19 + (y - 86) * 0.09), y)], CAPA[2])
        for x in range(int(cx + d * 22), int(cx + d * 36), d * 3): C.px([(x, 154.5 + abs(x - cx) * 0.04)], CAPA[3])

    # ---- brazo izquierdo (a la izquierda del dibujo): cuelga junto al cuerpo, manga de campana y mano relajada
    man_i = C.poly(curva([(cx - 16, 70), (cx - 23, 76), (cx - 27, 94), (cx - 32, 109), (cx - 33, 116), (cx - 25, 117.5), (cx - 18, 116), (cx - 17, 106), (cx - 16, 88)], 8))
    C.pieza(man_i, tela(C, man_i, GRIS, cx - 22, 6, amp=0.55, base=C.I_borde(man_i)), perfil=GRIS[9])
    C.trazo([(cx - 22, 84), (cx - 24, 96), (cx - 27, 106)], GRIS[7], solo=man_i)           # pliegue largo de la manga
    C.trazo([(cx - 23, 85), (cx - 25, 97)], GRIS[2], solo=man_i)
    C.trazo(curva([(cx - 32, 114), (cx - 25, 115.4), (cx - 19, 114)], 4, cerrada=False), GRIS[2], solo=man_i)   # canto de la bocamanga
    boca_i = C.elipse(cx - 25.5, 116, 6, 1.8, rot=-0.04)                                 # la abertura de la manga, en sombra
    C.pieza(boca_i, C.color(C.I_esfera(cx - 25, 116, 4.6, 1.8) * 0.3, GRIS, dither=0), perfil=GRIS[9])
    C.pieza(C.capsula((cx - 25, 114), (cx - 25.4, 118), 2.6), C.color(C.I_cil((cx - 25, 114), (cx - 25.4, 118), 2.6, spec=0.15), PIELM), perfil=PIELM[7])   # muñeca
    palma = C.elipse(cx - 25.5, 120.5, 4.8, 4.2)
    C.pieza(palma, C.color(C.I_esfera(cx - 26.5, 119.5, 4.8, 4.2, spec=0.15), PIELM), perfil=PIELM[7])
    dedos(C, [(cx - 29, 122.5), (cx - 26.8, 123.6), (cx - 24.4, 123.6), (cx - 22.2, 122.6)],
          [(cx - 29.6, 127.4), (cx - 27.2, 129), (cx - 24.2, 129), (cx - 21.6, 127.4)], 1.3, PIELM, PIELM[7], una="#f6dcc4")
    C.pieza(C.capsula((cx - 21.2, 118.6), (cx - 19.6, 123.4), 1.5), C.color(C.I_cil((cx - 21.2, 118.6), (cx - 19.6, 123.4), 1.5, spec=0.2), PIELM), perfil=PIELM[7])   # pulgar
    C.px([(cx - 19.6, 123.4)], "#f6dcc4")
    for x in (cx - 29, cx - 26.8, cx - 24.4, cx - 22.2): C.px([(x, 122)], PIELM[1])          # nudillos
    C.trazo([(cx - 28, 118), (cx - 25, 117.4)], PIELM[2], solo=palma)                         # luz en el dorso

    # ---- brazo derecho: el antebrazo sale hacia el bastón y la mano lo agarra
    man_d = C.poly(curva([(cx + 15, 70), (cx + 22, 74), (cx + 30, 88), (cx + 38, 94), (cx + 41, 100), (cx + 37, 105), (cx + 28, 102), (cx + 18, 94), (cx + 16, 84)], 8))
    C.pieza(man_d, tela(C, man_d, GRIS, cx + 24, 6, amp=0.5, base=C.I_borde(man_d)), perfil=GRIS[9])
    for pts in [[(cx + 22, 82), (cx + 28, 92)], [(cx + 27, 96), (cx + 34, 100)]]:            # arrugas del codo
        C.trazo(pts, GRIS[7], solo=man_d); C.trazo([(x - 1, y - 1) for x, y in pts], GRIS[2], solo=man_d)
    boca_d = C.elipse(cx + 39.5, 101.5, 2, 4.4, rot=-0.5)
    C.pieza(boca_d, C.color(C.I_esfera(cx + 39, 101, 2, 4.4) * 0.3, GRIS, dither=0), perfil=GRIS[9])
    sx = cx + 46                                                                              # el bastón
    C.pieza(C.elipse(sx - 1.6, 101, 4.4, 5.6), C.color(C.I_esfera(sx - 2.4, 100, 4.4, 5.6, spec=0.12), PIELM), perfil=PIELM[7])   # palma, por detrás del palo
    palo = C.capsula((sx, 159), (sx, 26), 2.8)
    C.pieza(palo, C.color(C.I_cil((sx, 159), (sx, 26), 2.8, spec=0.3), MAD_M), perfil=MAD_M[7])
    for y in range(30, 158, 4): C.px([(sx - 1 + (y // 4) % 2, y), (sx - 1 + (y // 4) % 2, y + 1)], MAD_M[5])   # veta
    for y in (62, 132):                                                                        # nudos de la madera
        C.pieza(C.elipse(sx, y, 3.6, 1.8), C.color(C.I_esfera(sx - 0.6, y - 0.6, 3.6, 1.8, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])
    C.px([(sx + 1, 116), (sx + 1, 117)], MAD_M[6]); C.px([(sx + 1, 118)], MAD_M[3])         # un nudo pequeño
    for k, y in enumerate((97.5, 100.4, 103.3, 106.2)):                                        # los dedos rodean el palo por delante
        a, b = (sx - 4.4, y), (sx + 3.2, y + 0.5)
        C.pieza(C.capsula(a, b, 1.5), C.color(C.I_cil(a, b, 1.5, spec=0.15), PIELM), perfil=PIELM[7])
        C.px([(sx + 2, round(y) - 1)], PIELM[1])                                               # nudillo
        C.px([(sx + 3, round(y + 0.5))], PIELM[6])
    C.pieza(C.capsula((sx - 5, 96), (sx + 0.5, 94.6), 1.7), C.color(C.I_cil((sx - 5, 96), (sx + 0.5, 94.6), 1.7, spec=0.15), PIELM), perfil=PIELM[7])   # pulgar por encima
    C.px([(sx + 0.5, 94.6)], "#f6dcc4")
    # pomo: el palo se abre en raíces retorcidas que abrazan la piedra azul y se juntan encima
    C.pieza(C.elipse(sx, 18, 3.6, 4.2), C.color(C.I_esfera(sx - 1, 17, 3.6, 4.2, spec=0.8), GEMA, dither=0), perfil="#14284a")
    C.px([(sx - 1.4, 15.6), (sx - 0.6, 15)], "#ffffff")
    for pts, r in [([(sx - 1, 31), (sx - 5, 26), (sx - 6, 18), (sx - 4, 11), (sx + 1, 8)], 2.2),
                   ([(sx + 1, 31), (sx + 5, 25), (sx + 6, 17), (sx + 4, 11), (sx, 8)], 2.0),
                   ([(sx + 2, 9), (sx + 4, 5), (sx + 2, 2)], 1.4)]:
        rama = mecha(C, pts, r, r * 0.65, MAD_M, MAD_M[7], f=0.9)
    nudo_p = C.elipse(sx, 31, 4, 3.4)
    C.pieza(nudo_p, C.color(C.I_esfera(sx - 1, 30, 4, 3.4, spec=0.3), MAD_M), perfil=MAD_M[7])
    C.trazo([(sx - 2, 30), (sx + 1, 32)], MAD_M[6], solo=nudo_p)
    C.pieza(C.elipse(sx, 34.5, 3.4, 1.6), C.color(C.I_esfera(sx - 0.6, 34, 3.4, 1.6, spec=0.3), MAD_M, dither=0), perfil=MAD_M[7])   # anillo bajo el pomo

    # ---- la capa sobre los hombros: el borde de la esclavina tapa el nacimiento de las mangas
    for d in (-1, 1):
        hom = C.poly(curva([(cx + d * 9, 64), (cx + d * 18, 66), (cx + d * 25, 72), (cx + d * 26, 80), (cx + d * 21, 82), (cx + d * 15, 78), (cx + d * 10, 72)], 8))
        C.pieza(hom, C.color(np.clip(C.I_borde(hom, spec=0.12) * 0.5 + C.I_esfera(cx + d * 16, 66, 14, 12, spec=0.1) * 0.55, 0, 1), CAPA), perfil=CAPA[9])
        C.trazo([(cx + d * 15, 78.5), (cx + d * 21, 81.4), (cx + d * 25, 79.6)], CAPA[2], solo=hom)   # canto del borde
    # cordón que cierra la capa: cuerda con un broche de latón a cada lado
    for x in np.arange(cx - 14, cx + 14.5, 1):
        y = 70 + 0.012 * (x - cx) ** 2
        C.px([(x, y)], CUERDA[1] if int(x) % 2 else CUERDA[3]); C.px([(x, y + 1)], CUERDA[5])
    for d in (-1, 1):
        C.pieza(C.elipse(cx + d * 14, 72, 2.2, 2.2), C.color(C.I_esfera(cx + d * 14 - 0.6, 71.4, 2.2, 2.2, spec=0.7), LATON, dither=0), perfil=LATON[6])

    # ---- pelo blanco: cae en mechas por los lados de la cara desde debajo del ala, por delante de los hombros
    for d in (-1, 1):
        mel = C.poly(curva([(cx + d * 8, 50), (cx + d * 15, 49), (cx + d * 19, 58), (cx + d * 20, 70), (cx + d * 22, 82), (cx + d * 17, 86), (cx + d * 12, 80), (cx + d * 10, 66), (cx + d * 8, 56)], 8))
        C.pieza(mel, C.color(np.clip(C.I_borde(mel) * 0.5 + 0.15, 0, 1), BARBA), perfil=BARBA[8])
        for k in range(4):                                                                     # de fuera adentro: las de dentro tapan
            x0 = cx + d * (17 - k * 2.4)
            fin = (cx + d * (20.5 - k * 1.8 + rnd.uniform(-1, 1)), 82 + k * 0.8 + rnd.uniform(0, 3))
            mecha(C, [(x0, 50), (x0 + d * 1.8, 60), (x0 + d * 0.4 + d * k * 0.3, 71), fin], 2.9, 0.8, BARBA, BARBA[6], f=0.74 - k * 0.02)

    # ---- cara: frente, pómulos y nariz grande; la frente queda en la sombra del ala
    fy = 59                                                                                    # altura de los ojos
    cara_m, cara_I = union_I(C, [(cx, fy - 1, 11, 10.5), (cx - 6.5, fy + 4, 5, 4.4), (cx + 6.5, fy + 4, 5, 4.4), (cx, fy + 7, 8, 5)], spec=0.1)
    C.pieza(cara_m, C.color(cara_I, PIELM), perfil=PIELM[7])
    for d in (-1, 1): C.tinte(C.elipse(cx + d * 6.5, fy + 4, 3.2, 2.2) & cara_m, "#d8786a", 0.32)   # mejillas coloradas
    C.oscurece(cara_m & (C.yy < fy - 2), 0.74); C.oscurece(cara_m & (C.yy < fy - 4.5), 0.8)       # sombra del ala
    for d in (-1, 1):
        ex, ey = cx + d * 5, fy
        C.oscurece(C.elipse(ex, ey, 3.8, 2.6) & cara_m, 0.72)                                    # cuenca
        globo = C.elipse(ex, ey + 0.2, 2.5, 1.6)
        C.pieza(globo, C.color(C.I_esfera(ex - 0.8, ey - 0.4, 2.5, 1.6, spec=0.3), tonos(["#f0e8e4", "#d0c2bc", "#9a8a88", "#6a5a5a"], 5), dither=0))
        iris = C.elipse(ex + d * 0.3, ey + 0.3, 1.3, 1.4) & globo
        C.pieza(iris, C.color(C.I_esfera(ex + d * 0.3 - 0.5, ey, 1.3, 1.4, spec=0.2), tonos(["#a8dcf8", "#4a8ac0", "#2a5288", "#142a50"], 4), dither=0))
        C.px([(ex + d * 0.3, ey + 0.5)], "#0c0a12")                                             # pupila
        C.px([(ex + d * 0.3 - 1, ey - 0.3)], "#ffffff")                                        # brillo
        C.trazo([(ex - 2.7, ey - 0.8), (ex - 1, ey - 1.7), (ex + 1, ey - 1.7), (ex + 2.7, ey - 0.8)], PIELM[7])   # borde del párpado de arriba
        C.trazo([(ex - 2.2, ey - 2.6), (ex + 2.2, ey - 2.6)], PIELM[3], solo=cara_m)            # grosor del párpado
        C.trazo([(ex - 1.8, ey + 1.8), (ex + 1.8, ey + 1.8)], PIELM[4], solo=cara_m)            # párpado de abajo
        C.px([(ex + d * 3.4, ey + 0.8), (ex + d * 3.8, ey + 1.8)], PIELM[5])                     # patas de gallo
    C.trazo([(cx - 2, fy - 4), (cx - 1, fy - 2)], PIELM[6], solo=cara_m); C.trazo([(cx + 2, fy - 4), (cx + 1, fy - 2)], PIELM[6], solo=cara_m)   # ceño
    # cejas blancas y pobladas: nacen sobre el ojo y se escapan hacia fuera y hacia abajo
    for d in (-1, 1):
        for k in range(3):
            x0 = cx + d * (2 + k * 1.8)
            mecha(C, [(x0, fy - 3.4), (x0 + d * 2.2, fy - 4.1 + k * 0.2), (x0 + d * (3.6 + k * 0.4), fy - 3 + k * 0.5)], 1.05, 0.45, BARBA, BARBA[5], f=1.0)
    # ---- barba larga hasta el cinturón: una masa en sombra y, encima, mechas onduladas que van a la punta
    bar = C.poly(curva([(cx - 11, 62), (cx - 13, 72), (cx - 13, 84), (cx - 10, 96), (cx - 5, 104), (cx, 110), (cx + 4, 104), (cx + 9, 96),
                        (cx + 12, 84), (cx + 12, 72), (cx + 10, 62), (cx + 5, 68), (cx, 69), (cx - 5, 68)], 8))
    C.pieza(bar, C.color(np.clip(C.I_borde(bar) * 0.5 + 0.25, 0, 1), BARBA), perfil=BARBA[7])
    lados = sorted(range(7), key=lambda i: -abs(i - 3))                                        # de los lados al centro
    for i in lados:
        f = i / 6; x0 = cx - 10 + 20 * f; e = abs(f - 0.5) * 2
        y0 = 64 + e * 2
        fin = (cx + (x0 - cx) * 0.3, 109 - e * 22 + rnd.uniform(-1, 1))
        ond = 1.8 * (1 if i % 2 else -1)
        mid = ((x0 + fin[0]) / 2 + ond, (y0 + fin[1]) / 2)
        mecha(C, [(x0, y0), ((x0 * 2 + mid[0]) / 3, (y0 * 2 + mid[1]) / 3 + 1), mid, fin], 3.6 - e * 0.6, 0.8, BARBA, BARBA[5], f=1.0 - e * 0.14)
    for i in range(3):                                                                         # bajo el bigote, mechas cortas que salen de la boca
        x0 = cx - 3 + i * 3
        mecha(C, [(x0, 70), (x0 + (x0 - cx) * 0.2 + (1 if i % 2 else -1), 78), (x0 + (x0 - cx) * 0.1, 86 + i % 2 * 3)], 1.8, 0.6, BARBA, BARBA[5], f=0.95)
    for x, y, a in [(cx - 1, 108, 0.15), (cx + 2, 105, -0.35), (cx - 4, 102, 0.45), (cx + 5, 99, -0.4)]:  # la punta se deshace en hebras
        mechon(C, x, y, math.pi / 2 + a, 3.6, 0.9, BARBA, BARBA[7])
    # boca: asoma el labio de abajo entre el bigote y la barba
    lab = C.elipse(cx, fy + 10.2, 3, 1.2)
    C.pieza(lab, C.color(C.I_esfera(cx - 0.6, fy + 9.8, 3, 1.2, spec=0.4), tonos(["#e8a090", "#c07466", "#8a4a40", "#5a2a28"], 5), dither=0), perfil=BARBA[8])
    C.trazo([(cx - 3, fy + 9), (cx + 3, fy + 9)], "#3a1818")
    # bigote: dos masas que salen de debajo de la nariz y caen por los lados de la boca
    for d in (-1, 1):
        for k in range(3):
            y0 = fy + 7.2 + k * 0.5
            mecha(C, [(cx + d * (0.6 + k), y0), (cx + d * (5 + k), y0 + 0.6 + k * 0.5), (cx + d * (8.5 + k * 0.8), y0 + 3.4 + k * 0.6), (cx + d * (9.5 + k * 0.6), y0 + 7.4 + k)], 2.1 - k * 0.35, 0.7, BARBA, BARBA[5], f=1.06 - k * 0.04)

    # nariz: puente, bola con su brillo, aletas y fosas
    C.pieza(C.capsula((cx, fy - 0.5), (cx, fy + 3.5), 1.6), C.color(C.I_cil((cx, fy - 0.5), (cx, fy + 3.5), 1.6, spec=0.3), PIELM), perfil=PIELM[7])
    for (x, y, rx, ry) in [(cx - 2.6, fy + 6, 1.8, 1.5), (cx + 2.6, fy + 6, 1.8, 1.5), (cx, fy + 5, 2.8, 2.5)]:
        C.pieza(C.elipse(x, y, rx, ry), C.color(C.I_esfera(x - 0.5, y - 0.6, rx, ry, spec=0.35), PIELM, dither=0.1), perfil=PIELM[7])
    C.px([(cx - 2, fy + 7), (cx + 2, fy + 7)], PIELM[7]); C.px([(cx - 1, fy + 4)], PIELM[0])

    # ---- sombrero: ala ancha con grosor en el canto, cono de tela con arrugas, cinta y hebilla delante
    ala = C.elipse(cx, 48, 39, 6.5)
    C.pieza(ala, C.color(C.I_esfera(cx - 5, 44, 41, 10, spec=0.15) * 0.95, GRIS), perfil=GRIS[9])
    canto = ala & ~C.elipse(cx, 47, 38, 5.5)
    C.oscurece(canto & (C.yy > 48), 0.72)
    C.oscurece(ala & (C.yy > 51.5) & (np.abs(C.xx - cx) < 22), 0.85)                         # el ala se dobla un poco hacia la cara
    for x in range(cx - 36, cx + 37, 3): C.px([(x, 48.6 + 5.6 * math.sqrt(max(0, 1 - ((x - cx) / 39) ** 2)) * 0.9)], GRIS[8])   # costura del ala
    cono = C.poly(curva([(cx - 19, 47), (cx - 17, 36), (cx - 12, 24), (cx - 7, 15), (cx - 5, 9), (cx - 8, 4), (cx - 10, 2), (cx - 5, 1.5), (cx + 1, 5), (cx + 4, 12),
                         (cx + 10, 23), (cx + 14, 34), (cx + 18, 47)], 8))
    Ic = C.I_borde(cono, spec=0.1) * 0.5 + C.I_cil_v(cx - 2, 18, spec=0.12) * 0.55
    C.pieza(cono, C.color(np.clip(Ic, 0, 1), GRIS), perfil=GRIS[9])
    for pts in [[(cx - 6, 20), (cx - 3, 26), (cx - 4, 31)], [(cx + 4, 16), (cx + 6, 23)], [(cx + 8, 28), (cx + 11, 34)], [(cx - 12, 30), (cx - 10, 36)], [(cx - 3, 12), (cx - 1, 16)]]:
        C.trazo(pts, GRIS[7], solo=cono); C.trazo([(x - 1, y) for x, y in pts], GRIS[1], solo=cono)
    C.trazo([(cx - 9, 3), (cx - 6, 2.6), (cx - 3, 4)], GRIS[0], solo=cono)                    # luz en la punta
    C.trazo([(cx - 6, 7), (cx - 3, 7.5), (cx, 9)], GRIS[6], solo=cono)                         # la punta se dobla
    cinta = cono & (C.yy >= 39) & (C.yy <= 46)
    yb = np.clip((C.yy - 42.5) / 4, -1, 1)
    C.pieza(cinta, C.color(C._I(np.zeros_like(yb) - 0.2, yb, np.sqrt(1 - yb * yb), spec=0.2), CINTA), perfil=CINTA[7])
    for x in range(cx - 17, cx + 18, 3): C.px([(x, 40)], "#7c7c8c")
    # hebilla de latón: marco con los cantos gastados, pasador y la cinta que entra por ella
    hx, hy = cx + 1, 42.5
    marco = C.poly(curva([(hx - 4.4, hy - 3.6), (hx + 4.4, hy - 3.6), (hx + 4.6, hy + 3.6), (hx - 4.6, hy + 3.6)], 3)) & ~C.poly(curva([(hx - 2.4, hy - 1.8), (hx + 2.4, hy - 1.8), (hx + 2.4, hy + 1.8), (hx - 2.4, hy + 1.8)], 3))
    C.pieza(marco, C.color(np.clip(C.I_esfera(hx - 1.5, hy - 1.5, 6, 5, spec=0.7), 0, 1), LATON, dither=0), perfil=LATON[6])
    C.pieza(C.capsula((hx, hy - 1.6), (hx, hy + 1.6), 0.7), C.color(C.I_cil((hx, hy - 1.6), (hx, hy + 1.6), 0.7, spec=0.6), LATON, dither=0))   # pasador
    C.px([(hx - 3, hy - 3)], LATON[0]); C.px([(hx + 3, hy + 3)], LATON[4])
    return C


GUIONES = {"MAGO_FRENTE": mago_frente}
