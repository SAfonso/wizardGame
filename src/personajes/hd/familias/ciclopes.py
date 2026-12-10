# Familia del cíclope (base aprobada: B_CICLOPE en hd2.py). El hondero es el mismo pastor: misma cara,
# mismo cuerpo, misma túnica y la misma mano cerrada; en vez del cayado sujeta una honda que gira por
# encima de su hombro, y a sus pies tiene un montón de piedras para tirar.
import numpy as np, random, math
from PIL import Image
from arte import rgb
from hd import tonos
from hd2 import ciclope, CUERO
from villanos_hd import curva

CUERDA = tonos(["#e8cc98", "#c09a64", "#8e6a3e", "#5e4224", "#342210"], 6)
PIEDRA = tonos(["#d4d0cc", "#a8a29e", "#7c7672", "#56504e", "#36302e", "#1e1a1a"], 8)

MANO = (97, 72)                                  # el puño que sujeta (centro del giro)
RADIO, ANG = 50, math.radians(5)                # largo de la honda y dónde va ahora la piedra (desde arriba, horario)


def en_giro(th, r=RADIO):
    return (MANO[0] + r * math.sin(th), MANO[1] - r * math.cos(th))


def piedra(C, x, y, rx, ry, rnd, rot=0.0):
    """Canto rodado: contorno algo irregular, volumen de esfera aplastada, poros oscuros y una arista clara."""
    pts = []
    for k in range(7):
        a = k / 7 * 2 * math.pi + rnd.uniform(-0.2, 0.2); f = rnd.uniform(0.86, 1.08)
        u, v = math.cos(a) * rx * f, math.sin(a) * ry * f
        pts.append((x + u * math.cos(rot) - v * math.sin(rot), y + u * math.sin(rot) + v * math.cos(rot)))
    m = C.poly(curva(pts, 6))
    if not m.any(): return m
    C.pieza(m, C.color(C.I_esfera(x - rx * 0.15, y - ry * 0.2, rx * 1.1, ry * 1.1, spec=0.25), PIEDRA, dither=0.3), perfil=PIEDRA[7])
    ys, xs = np.where(m)
    for _ in range(max(1, len(xs) // 9)):                                     # poros y motas
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice([PIEDRA[5], PIEDRA[6], PIEDRA[2]]))
    C.trazo([(x - rx * 0.55, y - ry * 0.35), (x - rx * 0.1, y - ry * 0.65)], PIEDRA[0], solo=m)
    return m


def honda(C):
    """Lo que sujeta la mano en vez del cayado: las dos cuerdas trenzadas salen del puño hacia arriba,
    tensas por el giro, y abren al llegar a la cazoleta de cuero que lleva la piedra. El cabo suelto
    asoma por debajo del puño con su nudo. Los dedos del dibujo base se cierran después por encima."""
    rnd = random.Random(421)
    px, py = en_giro(ANG)
    dx, dy = px - MANO[0], py - MANO[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    nx, ny = -uy, ux                                                           # perpendicular a la cuerda
    # cabo suelto por debajo del puño, con un nudo al final
    for a, b in [((97, 84), (97.8, 88)), ((97.8, 88), (99.2, 90.5))]:
        C.pieza(C.capsula(a, b, 0.9), C.color(C.I_cil(a, b, 0.9, spec=0.2), CUERDA, dither=0), perfil=CUERDA[5])
    C.pieza(C.elipse(99.6, 91.5, 1.7, 1.5), C.color(C.I_esfera(99.2, 91, 1.7, 1.5, spec=0.3), CUERDA, dither=0), perfil=CUERDA[5])
    # la piedra, apretada hacia fuera por el giro, y la cazoleta de cuero que la abraza por el lado de fuera
    cx, cy = px, py
    ang = math.atan2(ny, nx)
    caz = C.elipse(cx + ux * 3.2, cy + uy * 3.2, 6.4, 3.2, rot=ang) & ~C.elipse(cx - ux * 0.2, cy - uy * 0.2, 4.6, 4.0, rot=ang)
    # las dos cuerdas: juntas desde el puño, tensas, y solo abren en el último tramo hacia las puntas de la cazoleta
    abre = (MANO[0] + dx * 0.72, MANO[1] + dy * 0.72)
    for s in (-1, 1):
        punta = (cx + nx * 5.6 * s + ux * 0.6, cy + ny * 5.6 * s + uy * 0.6)
        tramos = [((MANO[0] + s * 0.5, MANO[1] - 1), (abre[0] + nx * 0.7 * s, abre[1] + ny * 0.7 * s)),
                  ((abre[0] + nx * 0.7 * s, abre[1] + ny * 0.7 * s), punta)]
        for a, b in tramos:
            C.pieza(C.capsula(a, b, 0.8), C.color(C.I_cil(a, b, 0.9, spec=0.25), CUERDA, dither=0), perfil=CUERDA[5])
            n = int(math.hypot(b[0] - a[0], b[1] - a[1]))
            for k in range(2, n, 3):                                           # trenzado: una vuelta oscura cada pocos píxeles
                C.px([(a[0] + (b[0] - a[0]) * k / n + (s > 0), a[1] + (b[1] - a[1]) * k / n)], CUERDA[4])
    piedra(C, cx, cy, 4.4, 3.8, rnd, rot=ang)
    C.pieza(caz, C.color(C.I_esfera(cx + ux * 1.5 - 1, cy + uy * 1.5 - 1, 6.4, 3.8, spec=0.3), CUERO, dither=0.2), perfil=CUERO[5])
    for k in (-4, -2, 0, 2, 4):                                                # puntadas de la costura
        C.px([(cx + nx * k + ux * 3.4, cy + ny * k + uy * 3.4)], CUERO[0])
    for s in (-1, 1):                                                          # ojales donde se atan las cuerdas
        C.px([(cx + nx * 5.2 * s + ux * 0.8, cy + ny * 5.2 * s + uy * 0.8)], CUERO[5])


class ConEstela:
    """Pinta el rastro del giro después de la tinta, solo sobre el fondo: son trazos de movimiento,
    no una pieza, así que no llevan contorno."""
    def __init__(self, C, trazos): self.C, self.trazos = C, trazos
    def png(self, sombras=True):
        img = self.C.final(sombras)
        for x, y, col in self.trazos:
            x, y = int(round(x)), int(round(y))
            if 0 <= x < img.shape[1] and 0 <= y < img.shape[0] and img[y, x, 3] == 0:
                img[y, x, :3] = rgb(col); img[y, x, 3] = 255
        return Image.fromarray(img, "RGBA")


def ciclope_hondero():
    C = ciclope(agarre=honda); rnd = random.Random(42)
    # un montón de piedras de río a sus pies, junto a la mano libre: su munición
    for x, y, rx, ry, r in [(9, 124.5, 3.4, 2.6, 0.1), (25, 124.8, 3.2, 2.5, -0.2), (16, 123.5, 4.6, 3.5, 0.15),
                            (12, 118.6, 3.6, 3, -0.3), (21, 119, 3.8, 3.1, 0.25), (16.5, 114.2, 3.4, 2.8, 0.0)]:
        piedra(C, x, y, rx, ry, rnd, rot=r)
    # rastro del giro: arcos del mismo círculo que la piedra, que se apagan hacia atrás
    trazos = []
    for r, desde, col_claro, col_osc in ((RADIO + 3.5, -20, "#d8d2e6", "#8c86a0"), (RADIO - 0.5, -26, "#b4aec8", "#6c6684"), (RADIO + 7, -8, "#8c86a0", "#5a5470")):
        hasta = math.degrees(ANG) - 9
        n = int(abs(hasta - desde) * r * math.pi / 180)
        for k in range(n):
            th = math.radians(desde + (hasta - desde) * k / n)
            t = k / n
            if t < 0.45 and (k % 3 == 0): continue                              # discontinuo donde se apaga
            x, y = en_giro(th, r)
            trazos.append((x, y, col_claro if t > 0.6 else col_osc))
    return ConEstela(C, trazos)


GUIONES = {"V_CICLOPE_HONDA": ciclope_hondero}
