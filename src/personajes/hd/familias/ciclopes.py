# Familia del cíclope (base aprobada: B_CICLOPE en hd2.py). El hondero es el mismo pastor: misma cara,
# mismo cuerpo, misma túnica y la misma mano cerrada; en vez del cayado empuña un fustíbalo (la honda de
# palo de los pastores, como en su sprite antiguo): una vara con horquilla de la que salen las dos cuerdas
# trenzadas hasta la bolsa de cuero con la piedra, que va girando por encima de su cabeza. A sus pies,
# un montón de piedras para tirar.
import numpy as np, random, math
from PIL import Image
from arte import rgb
from hd import tonos
from hd2 import ciclope, CUERO, MADERA
from villanos_hd import curva

CUERDA = tonos(["#e8cc98", "#c09a64", "#8e6a3e", "#5e4224", "#342210"], 6)
PIEDRA = tonos(["#d2cbc2", "#aaa298", "#857d76", "#645d58", "#47423f", "#302c2b", "#1c1919"], 9)

MANO = (97, 77)                                  # el puño que sujeta la vara
PUNTAS = [(92.6, 22.6), (104.2, 21.4)]           # las dos puntas de la horquilla
BOLSA, ANG_B = (90, 10), -0.5                # la bolsa con la piedra y la inclinación de su eje


def piedra(C, x, y, r, rnd, perfil=None, alarg=1.0, rot=0.0, caras=6):
    """Piedra partida: contorno irregular de aristas algo romas, caras planas que reciben la luz según hacia
    dónde miran (la de arriba a la izquierda, clara), aristas claras entre caras de luz y poros."""
    pts = []
    for k in range(caras):
        a = k / caras * 2 * math.pi + rnd.uniform(-0.3, 0.3); f = rnd.uniform(0.8, 1.12)
        u, v = math.cos(a) * r * f * alarg, math.sin(a) * r * f
        pts.append((x + u * math.cos(rot) - v * math.sin(rot), y + u * math.sin(rot) + v * math.cos(rot)))
    m = C.poly(curva(pts, 3))
    if not m.any(): return m
    ax, ay = x - r * 0.25, y - r * 0.3                                          # el vértice alto de la piedra
    ang = np.arctan2(C.yy - ay, C.xx - ax)
    angs = [math.atan2(py - ay, px - ax) for px, py in pts]
    I = C.I_esfera(x - r * 0.2, y - r * 0.25, r * 1.15 * alarg, r * 1.1, spec=0.15) * 0.55
    for k in range(caras):
        a0, a1 = angs[k], angs[(k + 1) % caras]
        dentro = ((ang - a0) % (2 * math.pi)) <= ((a1 - a0) % (2 * math.pi))
        mx, my = (pts[k][0] + pts[(k + 1) % caras][0]) / 2 - ax, (pts[k][1] + pts[(k + 1) % caras][1]) / 2 - ay
        L = math.hypot(mx, my) + 1e-6
        Ic = C._I(np.full(m.shape, mx / L * 0.7), np.full(m.shape, my / L * 0.7), np.full(m.shape, 0.75), spec=0.1)
        I[dentro] += Ic[dentro] * 0.5
    cara_alta = np.hypot(C.xx - ax, C.yy - ay) < r * 0.45                       # la cara de arriba, plana y clara
    I = np.where(cara_alta, np.maximum(I, 0.68), I) * 0.92
    C.pieza(m, C.color(np.clip(I, 0, 1), PIEDRA, dither=0.3), perfil=perfil)
    for px, py in pts:                                                          # aristas: claras hacia la luz, oscuras hacia la sombra
        luz = (px - ax) * 0.7 + (py - ay) < 0
        e = (ax + (px - ax) * 0.45, ay + (py - ay) * 0.45)
        C.trazo([e, (ax + (px - ax) * 0.9, ay + (py - ay) * 0.9)], PIEDRA[0] if luz else PIEDRA[5], solo=m)
    ys, xs = np.where(m & ~cara_alta)
    for _ in range(max(1, len(xs) // 22)):                                      # poros: hoyo oscuro con su labio claro abajo
        k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], PIEDRA[6])
        if m[min(C.h - 1, ys[k] + 1), xs[k]]: C.px([(xs[k], ys[k] + 1)], PIEDRA[2])
    return m


def cuerda(C, pts, r=1.15):
    """Cuerda trenzada: un cilindro fino con las vueltas del trenzado (claro arriba, oscuro abajo, en diagonal)."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r + 0.3, spec=0.3)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    C.pieza(m, C.color(I, CUERDA, dither=0), perfil=CUERDA[5])
    s = 0.0
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        while s < L:
            p = (a[0] + ux * s, a[1] + uy * s)
            C.px([(p[0] - uy * 0.9 + ux * 0.5, p[1] + ux * 0.9 + uy * 0.5)], CUERDA[4])   # vuelta del trenzado: sombra abajo,
            C.px([(p[0] + uy * 0.6 - ux * 0.5, p[1] - ux * 0.6 - uy * 0.5)], CUERDA[0])   # luz en el canto de arriba
            s += 2.2
        s -= L
    return m


def fustibalo(C):
    """Lo que sujeta la mano en vez del cayado: la vara (del grosor del puño, cilíndrica, con veta y nudos), la
    horquilla atada con cuero, las dos cuerdas y la bolsa con la piedra. Los dedos se cierran después por encima."""
    rnd = random.Random(421)
    # la vara: una rama recta pero no de torno, que se afina un poco hacia arriba
    eje = [(96.6, 112), (96.9, 96), (97.4, 74), (98.0, 52), (98.4, 35)]
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for (a, b), r in zip(zip(eje, eje[1:]), (3.4, 3.3, 3.1, 2.9)):
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r, spec=0.3)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    # la horquilla: dos brazos de la misma rama, con su volumen, que se abren para las cuerdas
    for pt in PUNTAS:
        a, b = (98.2 + (pt[0] - 98.2) * 0.1, 38), pt
        mm = C.capsula(a, b, 2.4, 1.7); Ii = C.I_cil(a, b, 2.4, spec=0.3)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    C.pieza(m, C.color(I, MADERA, dither=0.3), perfil=MADERA[6])
    # veta: hebras oscuras que siguen la vara, una luz larga a la izquierda; las hebras rodean los nudos
    nudos = [(97.6, 62, 1.5), (97.0, 100, 1.3), (98.3, 44, 1.1)]
    for off, col, paso in ((-1.6, MADERA[0], 1), (0.4, MADERA[4], 3), (1.6, MADERA[5], 2), (-0.4, MADERA[3], 4)):
        for y in range(36, 111):
            x = np.interp(y, [p[1] for p in eje[::-1]], [p[0] for p in eje[::-1]]) + off + 0.35 * math.sin(y * 0.4 + off * 3)
            for nx, ny, nr in nudos:
                if abs(y - ny) < nr + 2.5 and abs(x - nx) < nr + 1.5: x += (1 if x > nx else -1) * (nr + 2.5 - abs(y - ny)) * 0.5
            if (y // paso) % 3 != 2 or col == MADERA[0]: C.px([(x, y)], col)
    for nx, ny, nr in nudos:                                                    # nudos: ojo oscuro con su anillo claro
        e = C.elipse(nx, ny, nr + 0.9, nr + 1.3) & m
        C.pieza(e, C.color(C.I_esfera(nx - 0.4, ny - 0.4, nr + 0.9, nr + 1.3, spec=0.3) * 0.85, MADERA, dither=0), perfil=MADERA[5])
        C.pieza(C.elipse(nx + 0.2, ny + 0.2, nr * 0.55, nr * 0.75), np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb(MADERA[5]), np.uint8))
    for pt in PUNTAS:                                                           # veta en los brazos
        C.trazo([(98.2 + (pt[0] - 98.2) * 0.3 - 0.6, 33), (pt[0] - 0.6, pt[1] + 2)], MADERA[0], solo=m)
    C.trazo([(96.4, 112), (97.4, 112.6), (98.6, 112)], MADERA[5], solo=m)       # el corte de abajo, gastado
    # la atadura de cuero bajo la horquilla: vueltas de tira con grosor y un cabo que cuelga
    for k in range(5):
        y = 37.5 + k * 1.7
        C.pieza(C.elipse(98.3, y, 3.6, 1.25, rot=-0.25), C.color(C.I_esfera(97.6, y - 0.5, 3.6, 1.25, spec=0.35), CUERO, dither=0), perfil=CUERO[5])
    cabo = C.capsula((100.6, 44), (102.2, 50.5), 0.9, 0.7)
    C.pieza(cabo, C.color(C.I_cil((100.6, 44), (102.2, 50.5), 0.9, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
    # la bolsa: eje inclinado, la piedra dentro, y las cuerdas desde sus dos puntas hasta la horquilla
    bx, by = BOLSA; ca, sa = math.cos(ANG_B), math.sin(ANG_B)
    P = lambda u, v: (bx + ca * u - sa * v, by + sa * u + ca * v)
    extremos = [P(-7.4, 0.8), P(7.4, 0.8)]
    for pt, ex, comba in ((PUNTAS[0], extremos[0], -0.8), (PUNTAS[1], extremos[1], 0.6)):
        mid = ((pt[0] + ex[0]) / 2 + comba, (pt[1] + ex[1]) / 2 + 0.8)          # tensas, con una comba leve por el giro
        cuerda(C, curva([pt, mid, ex], 4, cerrada=False))
        C.pieza(C.elipse(pt[0], pt[1] + 0.6, 2.2, 1.3, rot=0.3), C.color(C.I_esfera(pt[0] - 0.5, pt[1], 2.2, 1.3, spec=0.3), CUERDA, dither=0), perfil=CUERDA[5])  # vueltas del nudo en la punta
    u, v = (C.xx - bx) * ca + (C.yy - by) * sa, -(C.xx - bx) * sa + (C.yy - by) * ca
    fondo = C.poly(curva([P(-7.8, 0.8), P(-4, -5.2), P(4, -5.2), P(7.8, 0.8), P(4, 5.6), P(-4, 5.6)], 6))
    C.pieza(fondo, C.color(C.I_esfera(bx - 1, by - 1, 7.5, 5.2, spec=0.15) * 0.62, CUERO, dither=0.2), perfil=CUERO[5])   # el cuero por dentro, en sombra
    sx, sy = P(0.2, 0.2)
    piedra_bolsa(C, sx, sy, 4.6, rnd)
    # la cara de delante de la bolsa: tapa la mitad de abajo de la piedra, con costura y pliegues hacia las puntas
    labio_v = lambda uu: 2.2 - 2.8 * (uu / 7.8) ** 2
    frente = fondo & (v > labio_v(u))
    t = np.clip((v - 1.0) / 4.6, 0, 1)
    If = C._I(np.clip(u / 7.4, -1, 1) * 0.6 + 0.0, -0.9 + 1.6 * t, np.full(u.shape, 0.7), spec=0.3)
    C.pieza(frente, C.color(If, CUERO, dither=0.2), perfil=CUERO[5])
    for uu in np.arange(-4.5, 5, 1.8):                                          # costura del borde: puntadas claras
        C.px([P(uu, labio_v(uu) + 1.0)], CUERO[0])
    for s_ in (-1, 1):                                                          # pliegues que tiran hacia las cuerdas
        for dv in (2.0, 3.4):
            C.trazo([P(s_ * 6.6, 1.0), P(s_ * 3.8, dv + 0.6), P(s_ * 2.0, dv + 1.4)], CUERO[4], solo=frente)
            C.trazo([P(s_ * 6.4, 0.4), P(s_ * 3.8, dv - 0.4)], CUERO[1], solo=frente)
    for ex in extremos:                                                         # ojales de las puntas
        C.px([ex], CUERO[5])


def piedra_bolsa(C, x, y, r, rnd):
    """La piedra de la honda: canto rodado redondo, luz arriba a la izquierda, sombra propia abajo, poros."""
    m = C.elipse(x, y, r, r * 0.94)
    C.pieza(m, C.color(C.I_esfera(x - 0.3, y - 0.3, r, r * 0.94, spec=0.35, brillo=10), PIEDRA, dither=0.15), perfil=PIEDRA[6])
    C.px([(x - r * 0.45, y - r * 0.5), (x - r * 0.25, y - r * 0.6)], PIEDRA[0])
    for dx, dy in ((0.9, -1.4), (1.8, 0.4), (-1.6, 0.6)):
        C.px([(x + dx, y + dy)], PIEDRA[5]); C.px([(x + dx + 1, y + dy + 1)], PIEDRA[2])


class ConChinitas:
    """Pinta después de la tinta, solo sobre el fondo, unas chinitas y polvo que se sueltan de la bolsa al girar."""
    def __init__(self, C, puntos): self.C, self.puntos = C, puntos
    def png(self, sombras=True):
        img = self.C.final(sombras)
        for x, y, col in self.puntos:
            if 0 <= x < img.shape[1] and 0 <= y < img.shape[0] and img[y, x, 3] == 0:
                img[y, x, :3] = rgb(col); img[y, x, 3] = 255
        return Image.fromarray(img, "RGBA")


def ciclope_hondero():
    C = ciclope(agarre=fustibalo); rnd = random.Random(42)
    # el montón de piedras a sus pies: primero las de atrás, luego la de arriba, y delante las del suelo;
    # sin contorno propio: se separan por su sombra de contacto y solo el montón entero lleva tinta
    for x, y, r, al, rot, n in [(17, 119, 3.6, 1.2, 0.0, 6), (12, 117.5, 3.4, 1.1, 0.2, 6), (22.5, 117.8, 3.6, 1.0, -0.3, 6), (17, 113.6, 3.9, 1.1, 0.1, 7),
                                (7.5, 123, 3.6, 1.2, 0.1, 6), (17.2, 122.4, 4.8, 1.15, -0.15, 7), (26.6, 123.6, 3.3, 1.1, 0.4, 6),
                                (12, 125.2, 2.2, 1.3, 0.0, 5), (22, 125.6, 2.0, 1.3, 0.3, 5)]:
        piedra(C, x, y, r, rnd, alarg=al, rot=rot, caras=n)
    # chinitas y polvo que se sueltan de la bolsa, quedándose atrás en el giro
    puntos = [(97, 4, PIEDRA[2]), (98, 4, PIEDRA[4]), (101, 6, PIEDRA[1]), (102, 7, PIEDRA[4]), (104, 9, PIEDRA[3]),
              (100, 3, "#8a8478"), (103, 4, "#6e695f"), (106, 6, "#6e695f")]
    return ConChinitas(C, puntos)


GUIONES = {"V_CICLOPE_HONDA": ciclope_hondero}
