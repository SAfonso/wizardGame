# Villanos del tramo 2 (13–18) a doble resolución, con el método de villanos_hd.py y las caras de dibujo
# (docs/estilo.md). Cada uno sale de su diseño a 1x y de su acertijo (docs/historias/acertijos.md): el material
# y la postura que el acertijo da por vistos tienen que leerse en el dibujo.
# Se registran en GUIONES de villanos_hd.py (lo hace villanos_hd al final), así que se generan igual:
#   herramientas/py src/personajes/hd/villanos_hd.py B_SETA
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I, mechon
from villanos_hd import (curva, ojo_dibujo, pinta, plano_color, _borde_hacia, _espina, diente_dibujo, TIERRA_H, MUSGO,
                         HIERRO)

TINTA = "#17121f"


def linea_arriba(C, mo, color=TINTA):
    """Engorda la línea de arriba del ojo de dibujo (como en los villanos 1–10)."""
    C.rgb[_borde_hacia(mo, 0, -1, 2) & ~_borde_hacia(mo, 0, 1, 1)] = rgb(color)


def sube(C, n):
    """Sube todo el dibujo n píxeles dentro del lienzo (deja hueco debajo: el juego apoya el sprite en el suelo por
    abajo, y así el villano queda en el aire). Lo de las n filas de arriba no puede existir."""
    assert not (C.dueno[:n] >= 0).any(), "hay dibujo en las filas que se saldrían por arriba"
    C.rgb = np.roll(C.rgb, -n, 0); C.dueno = np.roll(C.dueno, -n, 0); C.dueno[-n:] = -1; C.rgb[-n:] = 0
    C.piezas = [(np.roll(m, -n, 0) & (np.arange(C.h)[:, None] < C.h - n), p) for m, p in C.piezas]


def hierba(C, x, y, h, ang, rnd, ramp=MUSGO, solo=None):
    """Una brizna de hierba curva que nace en (x, y): base ancha, punta fina, luz por la izquierda."""
    pts = [(x, y), (x + math.sin(ang) * h * 0.45, y - h * 0.55), (x + math.sin(ang) * h * 1.1, y - h)]
    m, T, D = _espina(C, pts, lambda t: 1.1 * (1 - t) + 0.25, paso=0.25)
    if solo is not None: m &= solo
    if not m.any(): return
    C.pieza(m, C.color(np.clip(0.85 - T * 0.2 - (C.xx - x) * 0.08, 0, 1), ramp, dither=0), perfil=ramp[-1])


def terrones(C, lista, ramp, rnd):
    """Terrones de tierra redondeados, cada uno con su luz arriba a la izquierda y un grano claro."""
    for x, y, rx, ry in lista:
        t = C.poly(curva([(x - rx, y + ry * 0.4), (x - rx * 0.6, y - ry * 0.7), (x + rx * 0.1, y - ry), (x + rx * 0.8, y - ry * 0.5),
                          (x + rx, y + ry * 0.5), (x, y + ry * 0.9)], 4))
        C.pieza(t, C.color(C.I_esfera(x - 1.2, y - 1.2, rx * 1.1, ry * 1.1, spec=0.1), ramp, dither=0.3), perfil=ramp[-1])
        C.px([(x - rx * 0.4, y - ry * 0.5)], ramp[0])


# ---------------------------------------------------------------- 14 B_SETA seta del bosque (96x100)
SOMB = tonos(["#f4cc90", "#d8a060", "#b47a40", "#8e5a2c", "#6a3e1e", "#46280e", "#2a1808"], 10)
PIE = tonos(["#fffaf0", "#f4ead4", "#e0d0b0", "#c4ae8a", "#9a8264", "#6a5644"], 9)
LAMINA = tonos(["#d8c0a0", "#b09474", "#86684e", "#5a4232", "#36261c"], 7)
TIERRA_S = tonos(["#b89064", "#8e6a44", "#6a4c2e", "#4a321e", "#2c1c10"], 8)
OJO_SETA = ["#e8f8c0", "#b8e080", "#80b850", "#4e8a34", "#2e5a22", "#16300e"]


def seta():
    C = Comp(96, 100); rnd = random.Random(14)
    # el suelo: un montoncito de tierra con musgo del que asoma la seta
    mont = C.poly(curva([(6, 96), (16, 90), (32, 87), (48, 86.4), (66, 87), (82, 90), (91, 96), (80, 99), (48, 99.6), (16, 99)], 6))
    C.pieza(mont, C.color(np.clip(C.I_esfera(40, 86, 50, 14, spec=0.05) * 0.95, 0, 1), TIERRA_S, dither=0.45), perfil=TIERRA_S[7])
    for k in range(40):
        x, y = rnd.uniform(8, 88), rnd.uniform(88, 99)
        if mont[int(y), int(x)]: C.px([(x, y)], rnd.choice([TIERRA_S[1], TIERRA_S[6]]))
    # el pie: blanco, gordito, más ancho abajo (bulbo), con fibras a lo largo y tierra pegada en la base
    pie = C.poly(curva([(36.0, 54), (48, 52.6), (60.0, 54), (60.4, 63), (60.8, 72), (63.2, 81), (66.4, 88), (62, 92.8), (48, 93.8), (34, 92.8),
                        (29.6, 88), (32.8, 81), (35.2, 72), (35.6, 63)], 6))
    Ip = C.I_cil_v(46, 18, spec=0.15) * 0.7 + C.I_borde(pie) * 0.25 + C.I_esfera(44, 84, 22, 12) * 0.1
    C.pieza(pie, C.color(np.clip(Ip, 0, 1), PIE, dither=0.3), perfil=PIE[8])
    for k in range(16):                                                           # fibras finas a lo largo del pie
        x = 34 + k * 1.8 + rnd.uniform(-0.4, 0.4); y0 = rnd.uniform(70, 80); L = rnd.uniform(5, 10)
        C.trazo([(x, y0), (x + (x - 48) * 0.04, y0 + L)], PIE[4] if x > 47 else PIE[3], solo=pie)
    C.tinte(pie & (C.yy > 86), "#6a4c2e", 0.4)                                     # tierra pegada en el bulbo
    for k in range(10):
        x, y = rnd.uniform(32, 64), rnd.uniform(87, 92)
        if pie[int(y), int(x)]: C.px([(x, y)], rnd.choice([TIERRA_S[2], TIERRA_S[4]]))
    # la sombra que echa el sombrero sobre la parte alta del pie, donde está la cara
    sombra = pie & (C.yy < 66)
    C.oscurece(sombra & (C.yy < 58), 0.72); C.oscurece(sombra & (C.yy >= 58), 0.88)
    # la cara, de dibujo: tímido, asomado a la sombrita de su sombrero. Ojos grandes y redondos, muy juntos,
    # el ala del sombrero cortándolos por arriba, las cejas subidas de apuro y la mirada hacia arriba, de reojo.
    for x0, s_ in ((41.8, 1), (54.2, -1)):
        mo = ojo_dibujo(C, x0, 64.8, 5.3, 6.8, OJO_SETA, s_, ceno=0.18, inclina=-0.32, almendra=0.0, iris_t=0.86,
                        mira=(s_ * -0.2 - 0.6, -1.0), pupila="#0c1406", blanco=("#ffffff", "#f6f0e2", "#cfc4ac"), solo=pie)
        linea_arriba(C, mo)
    # mofletes rosados y la boca: pequeña, ondulada, de apuro
    for x0 in (38.0, 58.0):
        mf = C.elipse(x0, 70.8, 2.4, 1.3) & pie
        C.tinte(mf, "#e88a7a", 0.45)
    boca = C.poly(curva([(44.4, 72.0), (46.6, 71.2), (48.4, 72.0), (50.2, 71.2), (52.0, 72.0), (51.2, 74.0), (48.2, 74.8), (45.2, 74.0)], 4))
    pinta(C, boca, C.color(np.clip(0.6 - (C.yy - 71.6) / 4, 0, 1), tonos(["#c0586a", "#7a2a3a", "#3a1018", "#1a0a0c"], 5), dither=0))
    C.trazo(curva([(44, 71.8), (46.6, 70.8), (48.4, 71.6), (50.2, 70.8), (52.6, 71.6)], 3, cerrada=False), TINTA)
    # el anillo: una faldita de membrana que cuelga del pie, con pliegues y el borde roto
    an_y = lambda x: 77.4 + 0.012 * (x - 48) ** 2
    anillo = C.poly(curva([(33.4, 76.0), (40, 77.2), (48, 77.6), (56, 77.2), (62.6, 76.0), (64.0, 78.8), (61, 81.6), (56, 80.6), (52, 82.4), (48, 81.0), (44, 82.6), (40, 80.8), (35, 81.8), (32.2, 79.0)], 6))
    Ia = C._I(np.sin((C.xx - 30) / 3.2) * 0.5 - 0.2 + (C.xx - 48) / 30, np.zeros_like(C.xx) + 0.2, np.ones_like(C.xx), spec=0.1)
    C.pieza(anillo, C.color(np.clip(Ia * 0.8 + 0.2, 0, 1), PIE, dither=0.2), perfil=PIE[7])
    C.trazo(curva([(34, 77.0), (40, 78.0), (48, 78.4), (56, 78.0), (62.4, 77.0)], 4, cerrada=False), PIE[0], solo=anillo)
    # el sombrero: cúpula de terciopelo pardo con el ala algo ondulada, más oscuro hacia el borde
    # laminillas por debajo: una franja oscura con rayas que salen del centro, entre el ala y el pie
    lam = C.poly(curva([(9, 50), (30, 55.4), (48, 57.0), (66, 55.4), (87, 50), (76, 56.6), (60, 59.4), (48, 59.8), (36, 59.4), (20, 56.6)], 6))
    C.pieza(lam, C.color(np.clip(0.7 - (C.yy - 51) / 10 - np.abs(C.xx - 48) * -0.004, 0, 1), LAMINA, dither=0.3), perfil=LAMINA[6])
    for k in range(-14, 15):                                                        # cada laminilla, una raya hacia el pie
        x0 = 48 + k * 2.8
        C.trazo([(x0, 53 + abs(k) * 0.02), (48 + k * 1.1, 59.4)], LAMINA[5] if k % 2 else LAMINA[2], solo=lam)
    som = C.poly(curva([(6, 49.6), (9, 38), (17, 26), (29, 17.4), (42, 13.4), (54, 13.2), (67, 16.6), (79, 25), (87, 37), (90, 49.6),
                         (82, 52.6), (72, 52.0), (60, 54.4), (48, 54.0), (36, 54.6), (24, 52.0), (14, 53.0)], 8))
    Is = C.I_esfera(42, 30, 50, 34, spec=0.3, brillo=10)
    Is = Is * (1 - 0.22 * np.clip((C.yy - 40) / 14, 0, 1))
    C.pieza(som, C.color(np.clip(Is, 0, 1), SOMB, dither=0.4), perfil=SOMB[9])
    canto = som & ~ndimage.binary_erosion(som) & (C.yy > 46)                         # el canto del ala, gastado y claro
    C.rgb[canto & ((C.xx.astype(int) % 5) != 0)] = rgb(SOMB[3])
    # escamas claras de la cutícula, más grandes en lo alto (son pistas de seta: ni piedra ni hoja)
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.random())
        x, y = 48 + math.cos(a) * r * 34, 31 + math.sin(a) * r * 17
        if not som[int(y), int(x)] or y > 47: continue
        g = 1.6 - r * 0.7
        e = C.elipse(x, y, g * 1.3, g) & som
        I = C.I_esfera(x - 0.4, y - 0.4, g * 1.3, g, spec=0.2)
        pinta(C, e, C.color(np.clip(I * 0.6 + 0.45, 0, 1), PIE, dither=0))
        C.px([(x + g * 0.6, y + g * 0.8)], SOMB[7])                                 # su sombrita
    # luz de terciopelo: un halo suave, sin brillo de plástico
    C.trazo(curva([(18, 34), (24, 25), (33, 19), (41, 16.6)], 4, cerrada=False), SOMB[1], solo=som)
    # musgo y hierba que tapan el pie de la seta por delante
    for k in range(18):
        x = 10 + k * 4.4 + rnd.uniform(-1, 1)
        if 31 < x < 66 and rnd.random() < 0.55: continue
        hierba(C, x, 97 + rnd.uniform(-1, 1.5), rnd.uniform(5, 10), rnd.uniform(-0.5, 0.5), rnd)
    for x, y, r in [(29, 92.6, 3.0), (67, 92.2, 2.8), (19, 95.0, 2.4), (77, 95.2, 2.6), (37, 96.4, 2.2), (59, 96.6, 2.2)]:   # matas de musgo
        mm, Im = union_I(C, [(x - r * 0.7, y + 0.6, r * 0.8, r * 0.8), (x, y - 0.4, r, r), (x + r * 0.7, y + 0.6, r * 0.8, r * 0.8)], spec=0.1, mezcla=0.7)
        C.pieza(mm, C.color(Im, MUSGO, dither=0.4), perfil=MUSGO[6])
        for k in range(5): C.px([(x + rnd.uniform(-r, r) * 0.8, y + rnd.uniform(-r, 0) * 0.8)], rnd.choice([MUSGO[0], MUSGO[4]]))
    terrones(C, [(42, 95.4, 2.6, 1.8), (55, 96.0, 2.4, 1.6)], TIERRA_S, rnd)
    # esporas que flotan alrededor, como en el de antes: motas doradas
    for x, y in [(6, 30), (90, 22), (4, 62), (92, 66), (80, 8), (14, 10)]:
        C.px([(x, y)], "#ffe27a"); C.px([(x + 1, y)], "#c8a040")
    return C


# ---------------------------------------------------------------- 13 B_POLILLA polilla de papel (128x104)
PAPEL = tonos(["#fffcf2", "#f6ecd2", "#e8d8b2", "#d2bc90", "#b09a72", "#857256", "#5a4a38"], 10)
PAPEL_V = tonos(["#fbf2d8", "#eedcb2", "#dcc496", "#c4a676", "#a08458", "#76603e", "#4e3e28"], 10)    # páginas más viejas
TINTA_P = "#5e4c3e"
PELUSA = tonos(["#f4ece0", "#d6cab8", "#b2a48e", "#8a7c66", "#625646", "#3c3228"], 9)
OCELO = tonos(["#ff9a80", "#d84a3a", "#a82a24", "#741818", "#480c10"], 6)
OJO_POL = ["#f4e0ff", "#c8a0e8", "#9a6cc8", "#6e44a0", "#4a2a74", "#281444"]


def _roto(pts, rnd, amp=0.9, n=10):
    """Contorno de papel arrancado: la spline con un temblor irregular en el borde."""
    P = curva(pts, n)
    out = []
    for i, (x, y) in enumerate(P):
        j = amp * (rnd.random() - 0.5) * 2 if i % 2 else amp * (rnd.random() - 0.5)
        out.append((x + j, y + j * 0.7))
    return out


def _hoja(esquinas, rotos, rnd):
    """Contorno de una hoja: entre cada par de esquinas, un canto cortado (casi recto, apenas gastado) o arrancado
    (rotos[i] False: jirones de diente irregular). Las esquinas se redondean un poco."""
    out = []
    n = len(esquinas)
    for i in range(n):
        a, b = esquinas[i], esquinas[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        pasos = max(3, int(L / 1.6))
        for k in range(pasos):
            t = k / pasos
            if t < 0.06 or t > 0.94: t = 0.06 if t < 0.5 else 0.94                 # esquina roma
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            j = rnd.uniform(-0.25, 0.25) if rotos[i] else (rnd.uniform(-1.6, 1.0) if k % 2 else rnd.uniform(-0.4, 0.6))
            out.append((x + nx * j, y + ny * j))
    return out


def pagina(C, m, ang, ramp, rnd, base, renglon=3.0, margen=3, titulo=False):
    """Una página: papel con una curva suave (se dobla hacia abajo por fuera), renglones de texto que siguen
    el ángulo de la página, en párrafos, y el canto del borde claro."""
    c, s_ = math.cos(ang), math.sin(ang)
    u = C.xx * c + C.yy * s_; v = -C.xx * s_ + C.yy * c
    dentro = ndimage.binary_erosion(m, iterations=margen)
    fila = np.floor(v / renglon).astype(int)
    texto = np.zeros(m.shape, bool)
    filas = np.unique(fila[dentro])
    for f in filas:
        if rnd.random() < 0.16: continue                                          # punto y aparte
        en = dentro & (fila == f) & ((v - f * renglon) < 1.0)
        if not en.any(): continue
        us = u[en]; u0, u1 = us.min(), us.max()
        if rnd.random() < 0.3: u1 = u0 + (u1 - u0) * rnd.uniform(0.4, 0.8)        # última línea del párrafo, más corta
        # palabras: tramos de 2 a 6 px con un hueco de 1 o 2
        pal = np.zeros(int(u1 - u0) + 8, bool); x = 0
        while x < len(pal):
            L = rnd.randint(2, 6); pal[x:x + L] = True; x += L + rnd.randint(1, 2)
        k = np.clip((u - u0).astype(int), 0, len(pal) - 1)
        texto |= en & pal[k] & (u <= u1)
    C.pieza(m, C.color(base, ramp, dither=0.25), perfil=ramp[8])
    C.rgb[texto] = (C.rgb[texto] * 0.3 + np.array(rgb(TINTA_P)) * 0.7).astype(np.uint8)
    canto = m & ~ndimage.binary_erosion(m) & (_borde_hacia(m, 0, -1) | _borde_hacia(m, -1, 0))
    C.rgb[canto] = rgb(ramp[0])
    return texto


def polilla():
    C = Comp(128, 104); rnd = random.Random(13)
    # ---- alas: cuatro páginas arrancadas de un libro, abiertas a los lados y por detrás del cuerpo. Cada una es
    # una hoja de verdad: cantos de papel cortado casi rectos (gastados, con las esquinas romas) y el lado de la
    # encuadernación, el que da al cuerpo, arrancado a jirones.
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        # la de atrás (abajo): página más vieja y amarillenta
        tras = C.poly(_hoja([(X(2), 50), (X(30), 52.4), (X(46), 78), (X(30), 97), (X(4), 84)], [False, True, True, True, False], rnd))
        bend = np.clip(1 - np.abs(C.xx - X(24)) / 40, 0, 1) * 0.3 + C.I_esfera(X(18), 60, 44, 44) * 0.5
        pagina(C, tras, d * 0.09, PAPEL_V, rnd, np.clip(bend + 0.18, 0, 1))
        C.trazo(curva([(X(6), 56), (X(20), 72), (X(30), 90)], 4, cerrada=False), PAPEL_V[6], solo=tras)     # pliegue
        C.trazo(curva([(X(7), 55), (X(21), 71), (X(31), 89)], 4, cerrada=False), PAPEL_V[0], solo=tras)
        # la de delante (arriba): página grande con la esquina de abajo doblada
        dela = C.poly(_hoja([(X(2), 36), (X(36), 9), (X(61), 19), (X(50), 50), (X(6), 52)], [False, True, True, True, False], rnd))
        bend = C.I_esfera(X(26), 22, 56, 46, spec=0.08)
        pagina(C, dela, d * 0.38, PAPEL, rnd, np.clip(bend * 0.55 + 0.42, 0, 1))
        for off, col in ((0, PAPEL[7]), (-1, PAPEL[0])):                               # pliegue de la raíz a la punta
            C.trazo(curva([(X(6), 44 + off), (X(26), 36 + off), (X(46), 26 + off), (X(58), 21 + off)], 4, cerrada=False), col, solo=dela)
        # la esquina de abajo doblada (oreja de perro): el revés del papel, con su sombra encima de la hoja
        ox, oy = X(50), 50
        oreja = C.poly([(ox - d * 9.6, oy + 1.0), (ox + d * 1.6, oy - 9.0), (ox - d * 3.4, oy - 5.0)])
        C.pieza(oreja, C.color(np.clip(0.7 - (C.yy - oy + 8) / 26, 0, 1), PAPEL_V, dither=0), perfil=PAPEL_V[7])
        # la mancha de la polilla: un ocelo rojo grande, como el de antes, impreso en tinta sobre la página
        cx_, cy_ = X(30), 29
        C.pieza(C.elipse(cx_, cy_, 7.2, 6.6) & dela, C.color(np.clip(C.I_esfera(cx_ - 1.4, cy_ - 1.4, 7.4, 6.8, spec=0.2) * 0.8 + 0.1, 0, 1), OCELO, dither=0.2), perfil=OCELO[5])
        C.pieza(C.elipse(cx_ + 0.4, cy_ + 0.4, 3.0, 2.8), C.color(np.clip(C.I_esfera(cx_, cy_, 3, 2.8) * 0.5 + 0.1, 0, 1), tonos(["#5a1418", "#300a0e"], 3), dither=0))
        C.px([(cx_ - 1.4, cy_ - 1.2), (cx_ - 0.4, cy_ - 1.6)], "#ffd8c8")
        an = C.elipse(cx_, cy_, 8.6, 8.0) & ~C.elipse(cx_, cy_, 7.6, 7.0) & dela                          # anillo de tinta clara alrededor
        C.rgb[an & ((C.xx.astype(int) + C.yy.astype(int)) % 2 == 0)] = rgb(PAPEL[5])
        # número de página en la esquina de fuera
        nx_, ny_ = X(52), 19
        for dx, dy in ((0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)):
            C.px([(nx_ + d * dx - (2 if d < 0 else 0), ny_ + dy)], TINTA_P)
    # ---- abdomen: pelusa en anillos que se estrechan hacia la punta
    for k, (y, rx, ry) in enumerate([(70, 4.2, 3.6), (65.4, 5.4, 3.8), (60.4, 6.2, 4.0), (55.2, 6.6, 4.2), (50.0, 6.8, 4.4)]):
        a = C.elipse(64, y, rx, ry)
        C.pieza(a, C.color(C.I_esfera(62.6, y - 1.4, rx + 0.6, ry + 0.4, spec=0.1), PELUSA, dither=0.35), perfil=PELUSA[8])
        C.trazo(curva([(64 - rx * 0.7, y - ry * 0.3), (64 - rx * 0.2, y - ry * 0.6), (64 + rx * 0.3, y - ry * 0.55)], 3, cerrada=False), PELUSA[1], solo=a)
    mechon(C, 64, 73, math.pi / 2, 4, 1.8, PELUSA, PELUSA[8])                           # la puntita
    # ---- tórax: una bola de pelusa con mechones y el cuello de pelo largo
    tor = C.elipse(64, 40, 9.6, 9)
    C.pieza(tor, C.color(C.I_esfera(61.6, 37, 10, 9.4, spec=0.1), PELUSA, dither=0.35), perfil=PELUSA[8])
    for k in range(14):
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(2, 7)
        x, y = 64 + math.cos(a) * r, 40 + math.sin(a) * r * 0.9
        mechon(C, x, y, math.atan2(y - 37, x - 64) * 0.4 + math.pi / 2 * 0.6, rnd.uniform(2.4, 4), 1.2, PELUSA, PELUSA[7], solo=tor)
    # ---- antenas de pluma: un tallo curvo y barbas cortas a los dos lados
    for d in (-1, 1):
        P = curva([(64 + d * 3.6, 18), (64 + d * 7, 9), (64 + d * 13, 3.4), (64 + d * 20, 2.2)], 6, cerrada=False)
        for i, (a, b) in enumerate(zip(P, P[1:])):
            if i % 3 == 0 and 2 < i < len(P) - 2:
                tx, ty = b[0] - a[0], b[1] - a[1]; L = math.hypot(tx, ty) + 1e-6; nx, ny = -ty / L, tx / L
                w = 2.6 * (1 - i / len(P)) + 0.9
                for sg in (-1, 1):
                    C.trazo([a, (a[0] + sg * nx * w + tx * 0.8, a[1] + sg * ny * w + ty * 0.8)], PELUSA[4])
        for a, b in zip(P, P[1:]):
            C.pieza(C.capsula(a, b, 0.7), C.color(C.I_cil(a, b, 0.9, spec=0.3), PELUSA, dither=0), perfil=PELUSA[8])
    # ---- cabeza: redonda y peluda, con la cara grande
    cab = C.elipse(64, 25.0, 13.4, 11.0)
    C.pieza(cab, C.color(C.I_esfera(61, 21, 14, 12, spec=0.12), PELUSA, dither=0.3), perfil=PELUSA[8])
    for x, a in ((60, -1.9), (64, -1.6), (68, -1.25)):                               # tupé de pelusa
        mechon(C, x, 16.0, a, 3.6, 1.8, PELUSA, PELUSA[8])
    mascara, mI = union_I(C, [(58.0, 25.2, 7.2, 6.8), (70.0, 25.2, 7.2, 6.8), (64, 31.0, 7.6, 4.8)], spec=0.1)
    mascara &= cab
    pinta(C, mascara, C.color(np.clip(mI * 0.6 + 0.4, 0, 1), PELUSA, dither=0.3))
    # la cara, de dibujo: una lectora sabihonda que te mira por encima del libro. Ojos grandes en almendra,
    # con el párpado de arriba caído y recto (aburrimiento de quien ya se lo sabe todo), pestañas largas
    # hacia fuera e iris violeta; la mirada hacia abajo, al mago.
    for x0, s_ in ((58.0, 1), (70.0, -1)):
        mo = ojo_dibujo(C, x0, 25.0, 5.8, 6.0, OJO_POL, s_, ceno=0.36, inclina=-0.08, almendra=0.5, giro=-0.15, iris_t=1.05,
                        mira=(0.0, 1.0), pupila="#140a20", blanco=("#ffffff", "#f2eef6", "#c8c0d0"), solo=cab)
        linea_arriba(C, mo)
        yo = 25.0 - 6.0 + 0.36 * 6.0
        for k in range(3):                                                           # pestañas
            C.px([(x0 - s_ * (3.6 + k * 1.1), yo - 0.6 - k * 0.9)], TINTA)
    # boca: media sonrisa de suficiencia, de lado, con una esquinita de página en la comisura (se come los libros)
    C.trazo(curva([(60.2, 32.0), (63.6, 33.0), (67.0, 32.4), (69.0, 30.8)], 3, cerrada=False), TINTA)
    C.px([(69.6, 30.2), (60.0, 32.6)], TINTA)
    pap = C.poly([(57.0, 31.4), (61.4, 32.4), (60.0, 37.0), (55.4, 35.4)])
    C.pieza(pap, C.color(np.clip(0.95 - (C.yy - 31) / 8, 0, 1), PAPEL, dither=0), perfil=PAPEL[7])
    C.trazo([(56.6, 33.6), (59.6, 34.4)], TINTA_P); C.px([(57.0, 35.4), (58.4, 35.8)], TINTA_P)
    # motas de polvo de papel que caen al revolotear
    for x, y in [(6, 70), (120, 66), (22, 100), (104, 100), (64, 92), (12, 88), (116, 84)]:
        C.px([(x, y)], "#e8d8b0")
    return C


# ---------------------------------------------------------------- 16 B_ANGUILA anguila de tormenta (128x96)
ANG = tonos(["#a8d8ff", "#6aa2e8", "#4678cc", "#30569e", "#223c78", "#182854", "#0e1834"], 11)
VIENTRE = tonos(["#eef8ff", "#bcd8f4", "#8eb0dc", "#6684b8", "#44588a"], 8)
ALETA = tonos(["#c8ecff", "#8cc4f0", "#5c94d8", "#3c68b0", "#284684"], 7)
CHISPA = ["#ffffff", "#e0fcff", "#8ef0ff", "#3ec8f8", "#1c88d8"]
OJO_ANG = ["#ffffe0", "#fff27a", "#ffd23a", "#f0a018", "#b06010", "#5a2a08"]
GARG_A = tonos(["#d8506a", "#a02848", "#681430", "#38081c", "#18040c"], 7)


def _tubo_espina(C, P, r_fn):
    """Un tubo a lo largo de una espina: máscara, t (0 cabeza, 1 cola), lado con signo (-1 lomo, +1 vientre) y luz de cilindro."""
    P = np.array(P); seg = np.hypot(*np.diff(P, axis=0).T); L = np.r_[0, np.cumsum(seg)]
    n = max(2, int(L[-1] / 0.4)); sx = np.linspace(0, L[-1], n)
    xs, ys = np.interp(sx, L, P[:, 0]), np.interp(sx, L, P[:, 1])
    tx, ty = np.gradient(xs), np.gradient(ys); tl = np.hypot(tx, ty) + 1e-9; tx, ty = tx / tl, ty / tl
    nx, ny = -ty, tx                                                               # normal (hacia abajo si va a la derecha)
    flip = np.where(ny < 0, -1, 1); nx, ny = nx * flip, ny * flip                   # que la normal apunte siempre al vientre (abajo)
    d2 = (C.xx[..., None] - xs) ** 2 + (C.yy[..., None] - ys) ** 2
    i = np.argmin(d2, axis=2); d = np.sqrt(np.take_along_axis(d2, i[..., None], 2)[..., 0])
    t = sx[i] / L[-1]; r = np.vectorize(r_fn)(t)
    m = d <= r
    lado = ((C.xx - xs[i]) * nx[i] + (C.yy - ys[i]) * ny[i]) / np.maximum(r, 0.5)
    lado = np.clip(lado, -1, 1)
    I = C._I(nx[i] * lado, ny[i] * lado, np.sqrt(np.clip(1 - lado ** 2, 0, 1)), spec=0.55, brillo=14)
    return m, t, lado, I, (xs, ys, nx, ny, sx / L[-1])


def chispa(C, x, y, ang, L, rnd):
    """Un rayito en zigzag que salta: tres o cuatro quiebros, núcleo blanco y orla cian."""
    pts = [(x, y)]; ux, uy = math.cos(ang), math.sin(ang)
    for k in range(1, 4):
        j = (1 if k % 2 else -1) * rnd.uniform(1.2, 2.0)
        pts.append((x + ux * L * k / 3 - uy * j, y + uy * L * k / 3 + ux * j))
    for a, b in zip(pts, pts[1:]):
        C.pieza(C.capsula(a, b, 0.9), plano_color(C, CHISPA[2]))
    C.trazo(pts, CHISPA[0])


COLMILLO = tonos(["#ffffff", "#f4f8ff", "#dce6f4", "#b0c0d8", "#7c8cac"], 7)


def colmillo(C, x, y, L, W, hacia, curv=0.0):
    """Colmillo de dibujo: triángulo curvo de base ancha que se afila en punta; blanco, con la cara de la sombra fría."""
    tip = (x + curv, y + hacia * L)
    m = C.poly(curva([(x - W, y - hacia * 0.6), (x - W * 0.7 + curv * 0.3, y + hacia * L * 0.5), tip, (x + W * 0.6 + curv * 0.5, y + hacia * L * 0.45),
                      (x + W, y - hacia * 0.6)], 5, cerrada=True))
    t = np.clip((C.yy - y) * hacia / L, 0, 1); eje = x + curv * t
    col = np.where((C.xx > eje + 0.3)[..., None], np.array(rgb(COLMILLO[3]), np.uint8), np.array(rgb(COLMILLO[0]), np.uint8))
    C.pieza(m, col.astype(np.uint8), perfil="#3e4c6c")
    return m


def anguila():
    C = Comp(128, 96); rnd = random.Random(16)
    espina = curva([(30, 34), (46, 40), (56, 56), (64, 72), (80, 80), (98, 76), (112, 66), (121, 58)], 10, cerrada=False)
    r_fn = lambda t: 10.6 - 6.4 * t ** 0.9
    # ---- aleta de la cola: un abanico vertical con radios
    # (abanico con el borde de salida curvo, en dos lóbulos blandos)
    cola = C.poly(curva([(113, 62), (116, 51), (120, 43.4), (123.0, 40.6), (125.4, 42.6), (125.4, 50), (123.4, 56.4), (124.8, 63),
                         (125.6, 70), (123.2, 76.4), (119.4, 74.6), (115.6, 68)], 6))
    rad = np.abs(np.sin(np.arctan2(C.yy - 59, C.xx - 108) * 9))
    C.pieza(cola, C.color(np.clip(0.82 - (C.xx - 114) / 12 * 0.3 - rad * 0.22, 0, 1), ALETA, dither=0.3), perfil=ALETA[6])
    C.rgb[cola & ~ndimage.binary_erosion(cola) & (C.xx > 121)] = rgb(ALETA[1])                    # canto fino y claro
    # ---- el cuerpo: un tubo que se estrecha; lomo azul oscuro, vientre claro, brillo húmedo
    m, t, lado, I, (sx_, sy_, snx, sny, st) = _tubo_espina(C, espina, r_fn)
    # junto a la cabeza el lomo sigue en el azul marino de la cabeza y se aclara poco a poco hacia el cuerpo
    g = np.clip((t - 0.04) / 0.26, 0, 1) ** 0.8
    col = C.color(np.clip(I * (0.4 + 0.26 * g), 0, 1), ANG, dither=0.3)
    vient = m & (lado > 0.35)
    cv = C.color(np.clip(I * 0.8 + 0.25 - 0.18 * (1 - g), 0, 1), VIENTRE, dither=0.3)
    col[vient] = cv[vient]
    # la cresta dorsal: una aleta fina y ondulada que crece del propio lomo (sin tinta entre los dos: es un solo tubo)
    xs_, ys_ = sx_, sy_
    d2 = (C.xx[..., None] - xs_) ** 2 + (C.yy[..., None] - ys_) ** 2
    ii = np.argmin(d2, axis=2); dd_ = np.sqrt(np.take_along_axis(d2, ii[..., None], 2)[..., 0]); tt = st[ii]
    rr = np.vectorize(r_fn)(tt)
    hacia = (C.xx - xs_[ii]) * snx[ii] + (C.yy - ys_[ii]) * sny[ii]                          # < 0: del lado del lomo
    fase = np.abs(np.cos(tt * 30))                                                       # 1 en cada radio, 0 entre radios
    alto = (2.2 + 3.6 * fase ** 1.6) * np.clip((tt - 0.14) / 0.1, 0, 1) * np.clip((0.97 - tt) / 0.12, 0, 1)
    cresta = ~m & (hacia < 0) & (dd_ <= rr + alto) & (dd_ > rr - 0.5) & (tt > 0.14) & (tt < 0.95)
    cresta = ndimage.binary_opening(cresta | m) & ~m
    Icr = np.clip(0.5 + (dd_ - rr) / 6 * 0.25 - tt * 0.12, 0, 1)
    colcr = C.color(Icr, ALETA, dither=0.2)
    col[cresta] = colcr[cresta]
    radios = cresta & (fase > 0.93) & (dd_ > rr + 0.4)                                    # radios claros, de la base a la punta
    col[radios] = rgb(ALETA[0])
    filo = cresta & ~ndimage.binary_erosion(cresta | m) & (dd_ > rr + 1.2)
    col[filo] = rgb(ALETA[1])
    m = m | cresta
    C.pieza(m, col, perfil=ANG[10])
    C.rgb[m & (np.abs(lado - 0.35) < 0.08)] = rgb(VIENTRE[4])                          # la raya entre lomo y vientre
    # brillo húmedo: una raya de luz por el lomo, partida
    brillo = m & (np.abs(lado + 0.55) < 0.1) & (t < 0.9) & (np.sin(t * 60) > -0.4)
    C.rgb[brillo] = rgb(ANG[0])
    # ---- las rayas que chisporrotean: bandas de luz eléctrica que cruzan el lomo, con su halo en la piel
    rayas = np.zeros((C.h, C.w), bool); fuerza = np.zeros((C.h, C.w))
    for tc in (0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.88):
        k = int(tc * (len(sx_) - 1))
        x0, y0, nx0, ny0 = sx_[k], sy_[k], snx[k], sny[k]
        tx0, ty0 = ny0, -nx0                                                       # tangente
        # galón en V: dos trazos que bajan del lomo hacia la cola, como un rayo dibujado
        r0 = r_fn(tc)
        a = (x0 - nx0 * r0 * 1.1, y0 - ny0 * r0 * 1.1); mid = (x0 + tx0 * r0 * 0.45 - nx0 * r0 * 0.2, y0 + ty0 * r0 * 0.45 - ny0 * r0 * 0.2)
        b = (x0 - tx0 * 0.2 + nx0 * r0 * 0.3, y0 - ty0 * 0.2 + ny0 * r0 * 0.3)
        r1 = (C.capsula(a, mid, 1.0) | C.capsula(mid, b, 1.0)) & m & (lado < 0.4)
        rayas |= r1; fuerza[r1] = np.clip((tc - 0.08) / 0.3, 0, 1)                  # las primeras chispas, apenas encendidas
    dd, (iy, ix) = ndimage.distance_transform_edt(~rayas, return_indices=True)
    fz = fuerza[iy, ix]
    halo = m & (dd < 3.4) & ~rayas
    f = (np.clip(1 - dd / 3.4, 0, 1) * 0.6 * fz)[halo]
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb(CHISPA[3])) * f[:, None]).astype(np.uint8)
    fr = fuerza[rayas][:, None]
    C.rgb[rayas] = (C.rgb[rayas] * (1 - fr) + np.array(rgb(CHISPA[2])) * fr).astype(np.uint8)
    C.rgb[rayas & ndimage.binary_erosion(rayas | ~m) & (fuerza > 0.75)] = rgb(CHISPA[0])
    cuerpo_rgb = C.rgb.copy(); i_cuerpo = len(C.piezas) - 1
    # ---- aleta del pecho, detrás de la cabeza
    pec = C.poly(curva([(44, 46), (50, 47), (54, 54), (50, 58), (44, 54)], 5))
    C.pieza(pec, C.color(np.clip(0.8 - np.abs(np.sin((C.xx - C.yy) / 1.8)) * 0.3, 0, 1), ALETA, dither=0.2), perfil=ALETA[6])
    # ---- la cabeza: de perfil, hacia ti y a la izquierda, con la boca abierta en una sonrisa de pilla
    cab = C.poly(curva([(4, 34), (8, 25), (18, 19), (31, 18), (42, 24), (46, 34), (42, 44), (30, 48), (16, 47), (8, 44)], 8))
    Ic = C.I_esfera(24, 26, 26, 20, spec=0.55, brillo=14)
    colc = C.color(Ic, ANG, dither=0.3)
    gar = cab & (C.yy > 37 + (C.xx - 30) * 0.12)
    colc[gar] = C.color(np.clip(Ic * 0.8 + 0.25, 0, 1), VIENTRE, dither=0.3)[gar]
    C.pieza(cab, colc, perfil=ANG[10])
    # la nuca se funde con el cuerpo: sin perfil ni sombra de contacto entre los dos, y el color pasa de uno a otro
    # a lo largo de unos píxeles (la cabeza y el cuerpo son la misma pieza)
    solo_cuerpo = m & ~cab
    db = ndimage.distance_transform_edt(~solo_cuerpo)
    junta = cab & m & (C.xx > 30) & (db < 8)
    C.dueno[cab] = i_cuerpo
    w = (np.clip(1 - db / 8, 0, 1) ** 0.8 * 0.75)[junta][:, None]
    C.rgb[junta] = (C.rgb[junta] * (1 - w) + cuerpo_rgb[junta] * w).astype(np.uint8)
    # boca: un tajo ancho en cuña que se abre hacia el morro, garganta oscura y lengua
    boca = C.poly(curva([(3, 33), (14, 34.6), (26, 36.4), (31, 37.6), (25, 40.8), (14, 43.4), (5, 42.6)], 6))
    yb = np.clip((C.xx - 3) / 28, 0, 1)
    pinta(C, boca, C.color(np.clip(0.75 - yb * 0.6, 0, 1), GARG_A, dither=0.2))
    leng = C.elipse(11, 41.6, 6.4, 2.0) & boca
    pinta(C, leng, C.color(C.I_esfera(9, 40.6, 6.4, 2.4, spec=0.3), tonos(["#ff9ab4", "#e05a84", "#a03060"], 5), dither=0))
    C.rgb[_borde_hacia(boca, 0, 1)] = rgb(ANG[9]); C.trazo(curva([(3, 32.6), (14, 34.2), (26, 36.0), (31.4, 37.4)], 4, cerrada=False), TINTA)
    C.px([(32.2, 37.0), (32.8, 36.2)], TINTA)                                       # comisura subida: sonrisa
    # colmillos: pocos y grandes, blancos y afilados; dos arriba y uno abajo, entre ellos
    for x, L, W in ((8.8, 7.6, 3.1), (21.0, 6.2, 2.7)):
        colmillo(C, x, 33.4 + (x - 3) * 0.13, L, W, 1, curv=1.0)
    colmillo(C, 15.0, 43.0 - (15.0 - 5) * 0.06, 5.6, 2.6, -1, curv=0.8)
    # ---- la cara, de dibujo: una pilla con la batería a tope. Un ojo grande y redondo, muy abierto, la pupila
    # pequeña (está cargadita), iris amarillo de chispa, y una ceja de aleta levantada con descaro.
    mo = ojo_dibujo(C, 27.6, 27.6, 6.4, 6.8, OJO_ANG, -1, ceno=0.08, inclina=0.2, almendra=0.15, giro=0.1, iris_t=0.88,
                    pupila_t=0.62, mira=(-1.4, 0.6), pupila="#1a0e04", blanco=("#ffffff", "#eaf4ff", "#b4c8e4"), solo=cab)
    linea_arriba(C, mo)
    ce = C.poly(curva([(19.4, 19.8), (25, 16.6), (31, 16.2), (36, 18.4), (31, 18.6), (25, 19.4)], 4))
    C.pieza(ce, C.color(np.clip(1.0 - (C.yy - 16) / 4, 0, 1), ALETA, dither=0), perfil=ALETA[6])
    C.px([(36.8, 17.6), (37.6, 16.8)], ALETA[2])
    for x, y in ((38.6, 34.4), (40.6, 36.0), (39.0, 38.0)):                          # agallas
        C.trazo(curva([(x, y - 2), (x + 1.2, y), (x, y + 2)], 3, cerrada=False), ANG[9], solo=cab)
    C.px([(6, 29.2), (7, 28.8)], ANG[9])                                              # orificio de la nariz
    # ---- chispas que saltan del lomo y de la cola: rayitos en zigzag por fuera del cuerpo
    for (x, y, a, L) in [(46, 20, -1.2, 6), (64, 44, -0.9, 8), (90, 60, -1.4, 7), (108, 46, -1.1, 6), (76, 92, 1.6, 4.5), (52, 76, 2.2, 5)]:
        chispa(C, x, y, a, L, rnd)
    sube(C, 10)                                                                    # flota a tu altura: hueco debajo
    return C


# ---------------------------------------------------------------- 17 B_MEDUSA medusa flotante (104x120)
GEL_V = tonos(["#fff4ff", "#f6d4fc", "#e4aef4", "#cc88e8", "#ac64d4", "#8646b4", "#62308e", "#402060"], 12)
TENT = tonos(["#fff0ff", "#f6c4f4", "#e298ea", "#c070d4", "#9650b4", "#6a3488", "#44205c"], 10)
INTERIOR = tonos(["#c88ae0", "#9a5cc0", "#723c9a", "#4e2472", "#30144a"], 8)
OJO_MED = ["#ffe8fa", "#ffb4e8", "#f070c8", "#c040a0", "#861e78", "#4a0c48"]


def tentaculo(C, pts, r0, r1, ramp, cuentas=0.0, volante=0.0, fase=0.0):
    """Un tentáculo blando de gelatina: tubo que se afina, ondulado, con luz de canto (translúcido: el centro es
    algo más oscuro que los bordes, que dejan pasar la luz). cuentas: nudos; volante: bordes rizados."""
    m, T, D = _espina(C, pts, lambda t: (r0 + (r1 - r0) * t) * (1 + volante * math.sin(t * 40 + fase) * 0.45 + cuentas * max(0, math.sin(t * 34 + fase)) * 0.5), paso=0.25)
    if not m.any(): return m
    I = np.clip(0.95 - np.abs(D - 0.55) * 0.9 - T * 0.25 + (C.I_borde(m) - 0.5) * 0.3, 0, 1)
    C.pieza(m, C.color(I, ramp, dither=0.3), perfil=ramp[-1])
    return m


def medusa():
    C = Comp(104, 120); rnd = random.Random(17)
    cx, ry0 = 52, 48                                                                 # boca de la campana
    # ---- la campana, por detrás: la cúpula entera
    pts = [(9, 47), (8, 34), (14, 19), (27, 8), (42, 3), (52, 2.4), (62, 3), (77, 8), (90, 19), (96, 34), (95, 47), (80, 50), (52, 51.6), (24, 50)]
    camp = C.poly(curva(pts, 10))
    Ic = C.I_esfera(42, 18, 50, 40, spec=0.7, brillo=14)
    canto = np.clip(1 - ndimage.distance_transform_edt(camp) / 6, 0, 1)                # el borde, más fino, deja pasar la luz
    C.pieza(camp, C.color(np.clip(Ic * 0.8 + 0.12 + canto * 0.18, 0, 1), GEL_V, dither=0.35), perfil=GEL_V[11])
    # ---- la boca de la campana vista un poco desde abajo: el hueco de dentro, más oscuro
    hueco = C.elipse(cx, ry0, 40, 6.4)
    C.pieza(hueco, C.color(np.clip(0.75 - (C.yy - (ry0 - 6)) / 14, 0, 1), INTERIOR, dither=0.3), perfil=INTERIOR[7])
    # ---- lo que sale de dentro: tentáculos finos con nudos y cuatro brazos con volantes, que asoman por la boca
    for k, x0 in enumerate([18, 28, 38, 66, 76, 86]):
        sw = 1 if k % 2 else -1
        P = [(x0, ry0), (x0 + sw * 3, 64), (x0 - sw * 3, 80), (x0 + sw * 3.6, 96), (x0 - sw * 1.4 + (x0 - cx) * 0.06, 114)]
        tentaculo(C, P, 1.7, 0.7, TENT, cuentas=0.6, fase=k)
    for k, (x0, dx) in enumerate([(34, -6), (44, -2), (60, 3), (70, 7)]):          # brazos de la boca, gruesos y rizados
        sw = -1 if k % 2 else 1
        P = [(x0, ry0 - 1), (x0 + dx * 0.4 + sw * 3, 62), (x0 + dx * 0.8 - sw * 3.4, 76), (x0 + dx + sw * 2, 88)]
        tentaculo(C, P, 4.6, 1.6, TENT, volante=0.9, fase=k * 1.7)
    # ---- el labio de delante de la campana: una franja blanda con el borde de abajo en festones suaves, que tapa
    # el arranque de los tentáculos
    fest = ry0 + 4.2 * np.sqrt(np.clip(1 - ((C.xx - cx) / 43) ** 2, 0, 1)) + 1.3 * np.abs(np.sin((C.xx - cx) * math.pi / 7.0))
    labio = (C.yy >= ry0 - 0.5) & (C.yy <= fest) & (np.abs(C.xx - cx) <= 43) & ~hueco
    labio |= (C.yy >= ry0) & (C.yy <= fest) & (C.yy > ry0 + 6.4 * np.sqrt(np.clip(1 - ((C.xx - cx) / 40) ** 2, 0, 1)) - 0.5) & (np.abs(C.xx - cx) <= 43)
    Il = np.clip(0.5 - (C.yy - ry0) / 14 + C.I_esfera(cx - 10, ry0 - 4, 48, 14) * 0.2, 0, 1)
    C.pieza(labio, C.color(Il, GEL_V, dither=0.3), perfil=GEL_V[11])
    C.rgb[_borde_hacia(labio, 0, -1) & labio] = rgb(GEL_V[2])
    # ---- dentro de la gelatina: los cuatro lóbulos rosados en lo alto (se ven a través) y burbujitas
    for a in (0.6, 2.0, 3.6, 5.0):
        lx, ly = cx + math.cos(a) * 6.4, 13 + math.sin(a) * 3.2
        lo = C.elipse(lx, ly, 4.2, 2.6, rot=a) & ~C.elipse(lx, ly, 2.2, 1.2, rot=a) & camp
        C.tinte(lo, "#ff8ad8", 0.4)
    for x, y, r in [(22, 30, 1.6), (84, 26, 1.3), (30, 16, 1.0), (78, 40, 1.1), (16, 40, 0.9)]:
        b = C.elipse(x, y, r, r) & camp
        C.tinte(b, GEL_V[0], 0.5); C.px([(x - r * 0.4, y - r * 0.4)], "#ffffff")
    # brillo grande de gelatina, arriba a la izquierda, en arco, y un reflejo pequeño
    C.trazo(curva([(17, 26), (22, 15), (31, 9), (40, 6)], 4, cerrada=False), "#ffffff", solo=camp)
    C.trazo(curva([(18.4, 27), (23.4, 16.4), (32, 10.4)], 4, cerrada=False), GEL_V[1], solo=camp)
    C.px([(46, 6), (48, 5.6)], "#ffffff")
    # ---- la cara, de dibujo: una tía cariñosa que te va a achuchar. Ojos grandes y redondos que sonríen (el borde
    # de abajo sube con los mofletes), pestañas, iris magenta con muchos brillos y la mirada abajo, al mago.
    for x0, s_ in ((38.4, 1), (65.6, -1)):
        mo = ojo_dibujo(C, x0, 25.6, 7.2, 7.4, OJO_MED, s_, ceno=0.12, inclina=-0.12, mejilla=0.36, almendra=0.0, iris_t=1.06,
                        mira=(s_ * 0.6, 1.2), pupila="#2a0628", blanco=("#ffffff", "#fbeefc", "#dcc0e4"), linea="#2a1038", solo=camp)
        linea_arriba(C, mo, "#2a1038")
        for k in range(3):                                                           # pestañas hacia fuera
            C.px([(x0 - s_ * (6.6 + k * 0.9), 19.8 - k * 1.1 + k * k * 0.1)], "#2a1038")
        C.px([(x0 - s_ * 1.6, 27.4)], "#ffffff")                                    # un brillo más: ojos que brillan de cariño
        mf = C.elipse(x0 - s_ * 1.4, 35.0, 4.2, 2.0) & camp                          # mofletes
        C.tinte(mf, "#ff70b8", 0.45); C.px([(x0 - s_ * 2.6, 34.4)], "#ffd0ec")
        # cejas finas, altas y redondas: dulzura
        C.trazo(curva([(x0 + s_ * 4.6, 16.6), (x0, 14.6), (x0 - s_ * 5.2, 15.6)], 3, cerrada=False), GEL_V[8], solo=camp)
    # la boca: sonrisa grande y abierta, con lengüita
    boca = C.poly(curva([(44.6, 34.0), (52, 35.2), (59.4, 34.0), (57.6, 38.8), (52, 40.6), (46.4, 38.8)], 6))
    pinta(C, boca, C.color(np.clip(0.55 - (C.yy - 34) / 8, 0, 1), tonos(["#c03a84", "#7a1a58", "#3e0a30", "#1e0418"], 6), dither=0.2))
    leng = C.elipse(52.6, 39.4, 3.4, 1.6) & boca
    pinta(C, leng, C.color(C.I_esfera(52, 38.6, 3.4, 2, spec=0.3), tonos(["#ffb0d8", "#f070b0", "#c04888"], 5), dither=0))
    C.trazo(curva([(44.2, 33.8), (52, 35.0), (59.8, 33.8)], 4, cerrada=False), "#2a1038")
    C.px([(43.6, 33.2), (60.4, 33.2)], "#2a1038")
    return C


# ---------------------------------------------------------------- 18 B_TOPO topo autómata (128x100)
LATON = tonos(["#fff6c8", "#f8da7a", "#e2b448", "#c08a2a", "#94621c", "#683e12", "#40240a"], 12)
ACERO = tonos(["#eef0f8", "#b8bccc", "#868a9e", "#5e6276", "#3e4052", "#24242f"], 10)
VAPOR = tonos(["#ffffff", "#e8e6f0", "#c4c0d4", "#9a96ae", "#726e88"], 8)
TIERRA_T = tonos(["#c09468", "#9a7048", "#76522e", "#56381e", "#3a2412", "#221408"], 9)
OJO_TOPO = ["#fff2c8", "#ffc870", "#f08a30", "#c05418", "#7a2c0c", "#3e1406"]


def remache(C, x, y, r, ramp):
    C.pieza(C.elipse(x, y, r, r), C.color(C.I_esfera(x - r * 0.3, y - r * 0.3, r, r, spec=0.9), ramp, dither=0), perfil=ramp[-1])


def engranaje(C, cx, cy, R, dientes, ramp, rnd):
    """Rueda dentada: dientes de canto redondeado, llanta, radios con agujeros y el cubo con su eje."""
    a = np.arctan2(C.yy - cy, C.xx - cx); r = np.hypot(C.xx - cx, C.yy - cy)
    diente = (np.cos(a * dientes) > -0.1)
    m = (r <= R - 2.2) | ((r <= R) & diente)
    I = C.I_esfera(cx - 2, cy - 2, R + 3, R + 3, spec=0.5) * 0.7 + 0.2
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.25), perfil=ramp[-1])
    for k in range(5):                                                             # huecos entre los radios
        ang = k * 2 * math.pi / 5 + 0.3
        h = C.elipse(cx + math.cos(ang) * R * 0.5, cy + math.sin(ang) * R * 0.5, R * 0.2, R * 0.2) & m
        C.rgb[h] = rgb(ramp[-2]); C.rgb[h & _borde_hacia(h, 0, -1)] = rgb(ramp[-1])
    llanta = m & (np.abs(r - (R - 3.4)) < 0.6)
    C.rgb[llanta & (C.yy < cy)] = rgb(ramp[1]); C.rgb[llanta & (C.yy >= cy)] = rgb(ramp[-3])
    C.pieza(C.elipse(cx, cy, R * 0.26, R * 0.26), C.color(C.I_esfera(cx - 1, cy - 1, R * 0.26, R * 0.26, spec=0.8), LATON, dither=0), perfil=LATON[11])
    C.px([(cx, cy)], LATON[10])


def bocanada(C, x, y, r, rnd):
    """Una bocanada de vapor redonda que se deshace: dos o tres bollos unidos con su luz."""
    mm, I = union_I(C, [(x, y, r, r * 0.9), (x + r * 0.7, y + r * 0.3, r * 0.7, r * 0.6), (x - r * 0.6, y + r * 0.4, r * 0.6, r * 0.5)], spec=0.05, mezcla=0.6)
    C.pieza(mm, C.color(np.clip(I * 0.8 + 0.25, 0, 1), VAPOR, dither=0.35), perfil=VAPOR[7])


def topo():
    C = Comp(128, 100); rnd = random.Random(18)
    # ---- vapor de la chimenea: bocanadas redondas que suben y se deshacen
    for x, y, r in [(95, 17, 4.6), (99, 8, 3.4), (104, 2.6, 2.2)]:
        bocanada(C, x, y, r, rnd)
    # ---- el cuerpo: una panza de latón abombada, a medias dentro de la tierra
    cuerpo = C.poly(curva([(42, 80), (44, 52), (56, 34), (74, 26), (94, 27.4), (109, 38), (118, 56), (120, 72), (116, 84)], 8))
    Ib = C.I_esfera(70, 40, 50, 44, spec=0.75, brillo=16)
    C.pieza(cuerpo, C.color(Ib, LATON, dither=0.3), perfil=LATON[11])
    # paneles: costuras curvas que siguen la panza, con su lado de luz, y remaches en fila
    for pts in ([(58, 36), (68, 52), (70, 80)], [(84, 27), (90, 48), (92, 80)], [(46, 58), (76, 56), (112, 54)]):
        P = curva(pts, 6, cerrada=False)
        C.trazo(P, LATON[9], solo=cuerpo); C.trazo([(x - 1, y) for x, y in P], LATON[1], solo=cuerpo)
        for x, y in P[2::4]:
            if cuerpo[int(y), int(x)]: remache(C, x + 2.4, y - 0.4, 1.2, LATON)
    C.trazo(curva([(56, 34), (70, 28), (86, 27)], 4, cerrada=False), LATON[0], solo=cuerpo)      # brillo del lomo
    # ---- la chimenea de vapor, un tubito de latón con su boca
    ch = C.capsula((94, 30), (95, 20), 3)
    C.pieza(ch, C.color(C.I_cil((94, 30), (95, 20), 3, spec=0.6), LATON), perfil=LATON[11])
    C.pieza(C.elipse(95, 20, 4.2, 1.8), C.color(C.I_esfera(94, 19.4, 4.2, 1.8, spec=0.6), LATON, dither=0), perfil=LATON[11])
    C.pieza(C.elipse(95, 19.8, 2.6, 0.9), plano_color(C, "#2a1808"))
    # ---- el engranaje del costado, de hierro, que asoma por una ventana del latón
    ven = C.elipse(98, 60, 13.4, 13.4) & cuerpo
    C.pieza(ven, C.color(np.clip(0.35 - (C.yy - 50) / 40, 0, 1), LATON[5:], dither=0.2), perfil=LATON[11])
    engranaje(C, 98, 60, 11.6, 10, ACERO, rnd)
    # ---- la cabeza: un casco de latón redondo, de tres cuartos hacia la izquierda, con su cuello de anillas
    for k, (x, y, r) in enumerate([(54, 56, 9.6), (50.4, 54, 9.2)]):
        an = C.elipse(x, y, r * 0.7, r)
        C.pieza(an, C.color(C.I_esfera(x - 1, y - 2, r * 0.7, r, spec=0.6), ACERO, dither=0.2), perfil=ACERO[9])
    cab = C.poly(curva([(26, 52), (28, 40), (36, 32), (48, 30), (58, 36), (62, 48), (58, 60), (46, 66), (32, 64)], 8))
    Ih = C.I_esfera(40, 40, 26, 24, spec=0.75, brillo=16)
    C.pieza(cab, C.color(Ih, LATON, dither=0.3), perfil=LATON[11])
    C.trazo(curva([(31, 40), (37, 34), (45, 32)], 4, cerrada=False), LATON[0], solo=cab)
    # orejitas: dos rodelas de latón
    C.pieza(C.elipse(56, 34, 4, 3.4), C.color(C.I_esfera(55, 33, 4, 3.4, spec=0.7), LATON, dither=0), perfil=LATON[11])
    C.pieza(C.elipse(56, 34, 1.8, 1.4), plano_color(C, LATON[8]))
    # ---- la cara, de dibujo: un minero tozudo. Los ojos van dentro de unas gafas de latón (un aro con remaches);
    # grandes, con el párpado de arriba caído y en cuña hacia el centro (ceño de trabajar sin parar), iris
    # naranja de farol y la mirada al frente, al mago.
    for x0, y0, rx, s_ in ((35.6, 44.4, 5.6, 1), (49.6, 43.4, 6.4, -1)):
        aro = C.elipse(x0, y0, rx + 2.6, rx + 2.4) & ~C.elipse(x0, y0, rx + 0.6, rx + 0.4)
        C.pieza(aro, C.color(C.I_esfera(x0 - 1.4, y0 - 1.6, rx + 2.6, rx + 2.4, spec=0.9), LATON, dither=0), perfil=LATON[11])
        fondo = C.elipse(x0, y0, rx + 0.6, rx + 0.4)
        C.pieza(fondo, plano_color(C, "#2a1c10"))
        mo = ojo_dibujo(C, x0, y0 + 0.4, rx * 0.95, rx * 0.95, OJO_TOPO, s_, ceno=0.34, inclina=0.42, almendra=0.15, iris_t=1.0,
                        mira=(-0.8, 0.4), pupila="#1a0a02", blanco=("#fffaf0", "#f4e8d4", "#cbb898"), solo=fondo)
        linea_arriba(C, mo)
        C.px([(x0 - rx * 0.7, y0 - rx * 0.75)], "#ffffff")                             # el cristal de la gafa
        for a in (0.7, 2.4, 4.0, 5.6):
            C.px([(x0 + math.cos(a) * (rx + 1.6), y0 + math.sin(a) * (rx + 1.5))], LATON[9])
    C.trazo([(41.4, 44.0), (43.4, 43.6)], LATON[10])                                  # el puente de las gafas
    # ceño de chapa: una visera remachada encima de las gafas, en cuña
    vis = C.poly(curva([(28, 37.6), (36, 35.6), (43, 38.6), (50, 34.6), (58, 36.8), (57, 38.4), (50, 37.0), (43, 40.6), (36, 37.8), (29, 39.6)], 4)) & cab
    pinta(C, vis, C.color(np.clip(0.95 - (C.yy - 35) / 6, 0, 1), LATON, dither=0))
    C.rgb[_borde_hacia(vis, 0, 1)] = rgb(LATON[10])
    # ---- el morro: un taladro de acero en cono con la rosca en espiral y el collar de latón donde nace
    tip, base_ = (3, 57), (27, 55)
    L = math.hypot(base_[0] - tip[0], base_[1] - tip[1])
    tal, T, D = _espina(C, [base_, ((base_[0] + tip[0]) / 2, (base_[1] + tip[1]) / 2 + 0.6), tip], lambda t: 6.0 * (1 - t) + 0.5, paso=0.2)
    It = np.clip(C.I_cil(base_, tip, 6, spec=0.7) * 0.9 + 0.08, 0, 1)
    C.pieza(tal, C.color(It, ACERO, dither=0.2), perfil=ACERO[9])
    fase = (C.xx + (C.yy - 56) * 0.7) % 6.0                                         # la rosca: filetes en diagonal
    filete = tal & (fase < 1.6) & (C.xx < 25) & (C.xx > 5)
    C.oscurece(filete, 0.55)
    luz = tal & (fase >= 1.6) & (fase < 2.8) & (C.xx < 25) & (C.xx > 5)
    C.rgb[luz] = np.clip(C.rgb[luz].astype(int) + 40, 0, 255).astype(np.uint8)
    col = C.elipse(28, 55, 3.4, 7.2)
    C.pieza(col, C.color(C.I_esfera(27, 53, 3.4, 7.2, spec=0.8), LATON, dither=0), perfil=LATON[11])
    for y in (50.4, 55, 59.6): remache(C, 28.4, y, 0.9, LATON)
    # la boca: bajo el taladro, gruñona y apretada, con los dos dientes de pala del topo, de acero
    boca = C.poly(curva([(31, 61.4), (37, 60.0), (44, 61.0), (42, 63.6), (36, 64.0), (32, 63.4)], 4)) & cab
    pinta(C, boca, plano_color(C, "#2a1206"))
    C.trazo(curva([(30.6, 61.2), (37, 59.6), (44.4, 60.8)], 3, cerrada=False), TINTA)
    MARFIL = tonos(["#fffaf0", "#efe2c6", "#c8b48e", "#8a7656", "#4e4030"], 6)
    for x in (34.8, 38.8):
        dm = C.poly(curva([(x - 1.7, 60.2), (x + 1.7, 60.0), (x + 1.6, 65.0), (x, 65.8), (x - 1.6, 65.0)], 3))
        C.pieza(dm, C.color(np.clip(1.0 - (C.xx - x + 1.7) / 5 - (C.yy - 60) / 14, 0, 1), MARFIL, dither=0), perfil=MARFIL[5])
    # ---- el montón de tierra por delante: tapa la panza, con terrones, grano y piedrecitas
    mont = C.poly(curva([(0, 99), (8, 90), (22, 82), (40, 76), (60, 74.6), (82, 76), (104, 80), (118, 86), (127, 96), (127, 99.6), (64, 99.8)], 8))
    C.pieza(mont, C.color(np.clip(C.I_esfera(50, 76, 72, 26, spec=0.05) * 0.95, 0, 1), TIERRA_T, dither=0.45), perfil=TIERRA_T[8])
    for k in range(70):
        x, y = rnd.uniform(2, 126), rnd.uniform(76, 99)
        if mont[int(y), int(x)]: C.px([(x, y)], rnd.choice([TIERRA_T[1], TIERRA_T[6], TIERRA_T[2]]))
    terrones(C, [(24, 84, 4.4, 3.0), (70, 77.4, 4.8, 3.0), (100, 83, 4.4, 3.0), (48, 80, 3.4, 2.4), (114, 90, 3.6, 2.6), (10, 93, 3.2, 2.2), (86, 92, 3.4, 2.4)], TIERRA_T, rnd)
    for x, y, r in [(36, 92, 2.0), (60, 95, 1.6), (96, 96, 1.8)]:                       # piedrecitas
        C.pieza(C.elipse(x, y, r * 1.2, r), C.color(C.I_esfera(x - 0.6, y - 0.6, r * 1.2, r, spec=0.3), ACERO, dither=0), perfil=ACERO[9])
    # ---- las garras: manos de pala con tres uñas de hierro, apoyadas en la tierra, cavando
    for x0, y0, f in ((50, 76, 0.9), (76, 78, 1.0)):
        mano = C.poly(curva([(x0 - 7, y0 - 3), (x0 - 2, y0 - 7), (x0 + 6, y0 - 6), (x0 + 8, y0 - 1), (x0 + 3, y0 + 2), (x0 - 5, y0 + 2)], 5))
        C.pieza(mano, C.color(np.clip(C.I_esfera(x0 - 2, y0 - 5, 10, 7, spec=0.7) * f, 0, 1), LATON, dither=0.2), perfil=LATON[11])
        for k in range(3):
            a = (x0 - 6 + k * 4.4, y0 + 0.4); b = (a[0] - 2.6, a[1] + 5.0)
            u = C.capsula(a, b, 1.6, 0.5)
            C.pieza(u, C.color(C.I_cil(a, b, 1.6, spec=0.7), ACERO, dither=0), perfil=ACERO[9])
        remache(C, x0 + 1, y0 - 3, 1.1, LATON)
    # ---- terrones que salen volando de lo que cava
    terrones(C, [(118, 30, 2.6, 2.0), (123, 40, 2.0, 1.6), (112, 22, 1.8, 1.4), (6, 44, 1.8, 1.4), (10, 36, 1.4, 1.2)], TIERRA_T, rnd)
    return C


GUIONES2 = {"B_SETA": seta, "B_POLILLA": polilla, "B_ANGUILA": anguila, "B_MEDUSA": medusa, "B_TOPO": topo}
