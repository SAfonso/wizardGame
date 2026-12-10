# Familia de la polilla de papel: B_POLILLA.
# Alas de páginas arrancadas de un libro (renglones impresos, pliegues, bordes rotos y amarillentos),
# cuerpo peludo de polilla, antenas plumosas. Vuela alto: patas colgando y polvillo que cae.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I, mechon
from villanos_hd import curva, plano_color

PAPEL = tonos(["#fffaee", "#f2e8cc", "#dccca4", "#bca67e", "#94805e", "#685640", "#40342a"], 11)
REVES = tonos(["#e4d2aa", "#c4ae84", "#9c8662", "#705c42", "#46382a"], 8)        # el reverso del papel, sin tinta
PELUSA = tonos(["#e8dccb", "#cbbca6", "#a89886", "#84766a", "#62564e", "#443a38", "#2a2226"], 10)
TINTA_R = ["#c8786a", "#a8463e", "#86302e", "#5e1c20", "#3e1018"]                 # tinta roja de los sellos
OJO_P = ["#ffe6a0", "#e0a048", "#a86426", "#6a3814", "#2e160a"]                    # ojo compuesto, ámbar


def borde_roto(pts, rotos, rnd, n=10, prof=2.4):
    """Contorno de una hoja: curva suave, y en los tramos rotos, mordiscos irregulares hacia dentro."""
    dens = curva(pts, n)
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    ruido = np.array([rnd.uniform(0, 1) for _ in dens])
    ruido = np.convolve(np.r_[ruido[-2:], ruido, ruido[:2]], [0.2, 0.25, 0.3, 0.25, 0.2], "same")[2:-2] / 1.2
    out, tramo_roto = [], []
    for i, (x, y) in enumerate(dens):
        roto = (i // n) in rotos
        if roto:
            dx, dy = cx - x, cy - y; L = math.hypot(dx, dy) + 1e-9
            d = ruido[i] * prof + (1.4 if rnd.random() < 0.12 else 0)          # algún desgarrón más hondo
            x, y = x + dx / L * d, y + dy / L * d
        out.append((x, y)); tramo_roto.append(roto)
    return out, tramo_roto


def hoja_papel(C, pts, rotos, raiz, punta, ancho, rnd, ang_texto, doblez=None, mancha=None):
    """Una página arrancada que hace de ala: curvada, con un pliegue a lo largo, texto impreso y bordes gastados."""
    contorno, roto = borde_roto(pts, rotos, rnd)
    m = C.poly(contorno)
    ax, ay = raiz; bx, by = punta; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L; px_, py_ = -uy, ux
    s = ((C.xx - ax) * px_ + (C.yy - ay) * py_) / ancho                          # de un lado al otro del pliegue
    t = ((C.xx - ax) * ux + (C.yy - ay) * uy) / L                                # de la raíz a la punta
    k = np.clip(s, -1, 1)
    lado = np.sign(s) * 0.38                                                      # pliegue en lomo: cada mitad mira a un lado
    nx = px_ * (k * 0.45 + lado) + ux * (t - 0.4) * 0.35                          # y la punta se curva un poco hacia arriba
    ny = py_ * (k * 0.45 + lado) + uy * (t - 0.4) * 0.35
    I = C._I(nx, ny, np.ones_like(nx), spec=0.06) * 0.8 + C.I_borde(m) * 0.25
    I = np.clip(0.22 + 0.78 * I, 0, 1)
    # la esquina doblada: la parte que queda más allá de la línea del doblez se dobla encima
    esquina = None
    if doblez:
        (qx, qy), (rx_, ry_) = doblez
        lx, ly = rx_ - qx, ry_ - qy; ll = math.hypot(lx, ly); lx, ly = lx / ll, ly / ll
        lado_d = (C.xx - qx) * (-ly) + (C.yy - qy) * lx
        cxm, cym = C.xx[m].mean(), C.yy[m].mean()                                # la esquina es el lado sin el centro de la hoja
        sg = -1 if ((cxm - qx) * (-ly) + (cym - qy) * lx) > 0 else 1
        esquina = m & (lado_d * sg > 0)
        m = m & ~esquina
    col = C.color(I, PAPEL, dither=0.3)
    C.pieza(m, col, perfil=PAPEL[8])
    vis = m.copy()
    # renglones impresos, en el sentido de la página, con márgenes; las letras siguen la luz del papel
    ca, sa = math.cos(ang_texto), math.sin(ang_texto)
    u = (C.xx - ax) * ca + (C.yy - ay) * sa; v = -(C.xx - ax) * sa + (C.yy - ay) * ca
    dentro = ndimage.binary_erosion(m, iterations=3)
    fila = np.floor(v / 3).astype(int)
    renglon = dentro & ((v - fila * 3) < 1.05)
    texto = np.zeros_like(renglon)
    ui = np.round(u).astype(int)
    for f in np.unique(fila[renglon]):
        r2 = random.Random(int(f) * 7919 + int(ang_texto * 100))
        on = np.zeros(400, bool); x = r2.randint(0, 3) if r2.random() < 0.85 else r2.randint(4, 7)   # sangría de párrafo
        while x < 400:
            w = r2.randint(2, 7); on[x:x + w] = True; x += w + r2.choice((1, 1, 2))
        sel = renglon & (fila == f)
        texto[sel] = on[np.clip(ui[sel] + 200, 0, 399)]
    texto &= (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < 0.9)          # trazo de letra irregular
    C.rgb[texto] = (C.rgb[texto].astype(float) * 0.5 + np.array(rgb("#2e2620")) * 0.22).astype(np.uint8)
    # el papel viejo amarillea y se mancha desde los bordes
    d = ndimage.distance_transform_edt(m)
    amar = m & (d < 4.5)
    f_ = (np.clip(1 - d / 4.5, 0, 1) * 0.4)[amar]
    C.rgb[amar] = (C.rgb[amar] * (1 - f_[:, None]) + np.array(rgb("#a87a3c")) * f_[:, None]).astype(np.uint8)
    ys, xs = np.where(m & (d > 3))
    for _ in range(int(len(xs) / 90)):                                           # manchas de humedad (moho del papel)
        j = rnd.randrange(len(xs)); x, y = xs[j], ys[j]
        e = C.elipse(x, y, rnd.uniform(1, 2.2), rnd.uniform(0.8, 1.6)) & m
        C.tinte(e, "#b08850", 0.35)
    # en los bordes rotos asoman las fibras claras del papel
    fibra = np.zeros_like(m)
    for (a, b, r) in zip(contorno, contorno[1:] + contorno[:1], roto):
        if r: fibra |= C.capsula(a, b, 1.3)
    borde = m & ~ndimage.binary_erosion(m)
    C.rgb[fibra & borde] = rgb(PAPEL[0])
    C.rgb[fibra & m & ~borde & ndimage.binary_dilation(borde) & ((C.xx + C.yy) % 3 == 0)] = rgb("#fffdf6")
    # el pliegue: arista clara del lado de la luz y surco oscuro del otro
    pl = [(ax + ux * L * 0.08, ay + uy * L * 0.08), (ax + ux * L * 0.95, ay + uy * L * 0.95)]
    luz_arriba = (px_ * -0.55 + py_ * -0.65) > 0                                 # qué lado del pliegue mira a la luz
    off = 1 if luz_arriba else -1
    C.trazo(pl, PAPEL[1], solo=m)
    C.trazo([(x - px_ * off, y - py_ * off) for x, y in pl], PAPEL[6], solo=m)
    # sello de tinta roja: el «ojo» del ala, con la tinta corrida en el papel
    if mancha:
        mx, my, mr = mancha
        dd = np.sqrt((C.xx - mx) ** 2 + (C.yy - my) ** 2) / mr
        corr = dd + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.22
        sello = m & (corr < 1.0)
        tono = np.where(corr < 0.28, 3, np.where(corr < 0.5, 1, np.where(corr < 0.8, 2, 3)))
        tono = np.where((corr > 0.9), 4, tono)
        base = C.rgb.astype(float) / 255
        for k, c in enumerate(TINTA_R):
            sel = sello & (tono == k)
            C.rgb[sel] = (np.array(rgb(c)) * (0.55 + 0.45 * base[sel].mean(axis=1, keepdims=True))).astype(np.uint8)
        C.px([(mx - mr * 0.35, my - mr * 0.35)], "#e0a090")                    # la tinta brilla un poco: aún está fresca
        C.trazo([(mx + mr * 0.6, my + mr * 0.9), (mx + mr * 0.8, my + mr * 1.5)], TINTA_R[2], solo=m)   # un chorrito corrido
    # la esquina doblada encima, por su reverso, sin texto y con su sombra
    if esquina is not None and esquina.any():
        ref = np.zeros_like(esquina)
        ys, xs = np.where(esquina)
        for x, y in zip(xs, ys):                                                 # refleja cada píxel sobre la línea del doblez
            vx, vy = x + 0.5 - qx, y + 0.5 - qy; dproj = vx * lx + vy * ly
            fx = qx + (2 * dproj * lx - vx); fy = qy + (2 * dproj * ly - vy)
            fx, fy = int(fx), int(fy)
            if 0 <= fx < C.w and 0 <= fy < C.h: ref[fy, fx] = True
        ref = ndimage.binary_closing(ref) & m
        dpl = np.abs((C.xx - qx) * (-ly) + (C.yy - qy) * lx)                      # más claro junto al doblez, donde se abomba
        Ir = C.I_borde(ref, spec=0.1) * 0.45 + np.clip(1 - dpl / 9, 0, 1) * 0.45 + 0.1
        C.pieza(ref, C.color(np.clip(Ir, 0, 1), REVES, dither=0.25), perfil=REVES[7])
        tras = ref & ((np.round(-(C.xx - qx) * ly + (C.yy - qy) * lx) % 3) == 0) & (dpl > 2) & ((C.xx.astype(int) * 3 + C.yy.astype(int)) % 5 < 3)
        C.tinte(tras, "#7a6a52", 0.3)                                            # la letra se transparenta del otro lado
        C.trazo([doblez[0], doblez[1]], PAPEL[0], solo=ref)
    return vis


def polilla():
    C = Comp(128, 104); rnd = random.Random(113)
    # ---- alas: las de atrás primero; las de delante las tapan en la raíz
    alas_inf = [(70, 44), (86, 46), (102, 52), (113, 62), (115, 73), (109, 84), (97, 91), (85, 90), (77, 80), (71, 64)]
    alas_sup = [(70, 40), (76, 26), (88, 13), (104, 5), (117, 7), (124, 15), (122, 28), (115, 37), (103, 46), (87, 51), (72, 51)]
    espejo = lambda pts: [(128 - x, y) for x, y in pts]
    hoja_papel(C, espejo(alas_inf), {3, 4, 5, 6}, (58, 50), (26, 84), 13, rnd, -0.85)
    hoja_papel(C, alas_inf, {3, 4, 5, 6}, (70, 50), (102, 84), 13, rnd, 0.62)
    hoja_papel(C, espejo(alas_sup), {5, 6, 7}, (58, 44), (8, 12), 15, rnd, 0.42, mancha=(30, 26, 5.6),
               doblez=((3, 25), (23, 5)))
    hoja_papel(C, alas_sup, {5, 6, 7}, (70, 44), (120, 12), 15, rnd, -0.5, mancha=(98, 26, 5.6))
    # ---- patas colgando: fémur, tibia peluda y tarso con uñas; nacen tapadas por el tórax
    for d in (-1, 1):
        for (a, b, c, e_), f in [(((64 + d * 4, 47), (64 + d * 9, 54), (64 + d * 10, 62), (64 + d * 9, 67)), 0.78),
                                 (((64 + d * 5, 45), (64 + d * 11, 50), (64 + d * 13, 57), (64 + d * 13, 62)), 0.88),
                                 (((64 + d * 6, 43), (64 + d * 11, 45), (64 + d * 14, 51), (64 + d * 15, 55)), 1.0)]:
            for p, q, r0, r1 in [(a, b, 1.9, 1.6), (b, c, 1.8, 1.3), (c, e_, 1.0, 0.8)]:
                mm = C.capsula(p, q, r0, r1)
                C.pieza(mm, C.color(np.clip(C.I_cil(p, q, r0, spec=0.25) * f * 1.1, 0, 1), PELUSA, dither=0.1), perfil=PELUSA[8])
            for k in range(3):                                                    # pelillos de la tibia
                t = 0.25 + k * 0.25; x = b[0] + (c[0] - b[0]) * t; y = b[1] + (c[1] - b[1]) * t
                C.px([(x + d * 1.6, y - 0.6)], PELUSA[3 if f < 1 else 2])
            C.px([(e_[0] - 1, e_[1] + 1), (e_[0] + 1, e_[1] + 1)], PELUSA[8])     # uñas del tarso
    # ---- abdomen: anillos que se estrechan, cada uno con su volumen y un fleco de pelusa
    seg = [(64, 52, 7.4, 4.8), (64, 58, 7.2, 4.6), (64, 64, 6.6, 4.4), (64, 70, 5.8, 4.2), (64, 75.5, 4.8, 3.8), (64, 80.5, 3.4, 3.2)]
    abd_m, abd_I = union_I(C, seg, spec=0.15, mezcla=0.55)
    C.pieza(abd_m, C.color(abd_I, PELUSA, dither=0.45), perfil=PELUSA[9])
    for (x, y, rx, ry) in seg[1:]:                                                # juntas entre anillos y el fleco que cuelga de cada uno
        C.trazo([(x - rx + 1, y - ry + 0.6), (x, y - ry + 1.6), (x + rx - 1, y - ry + 0.6)], PELUSA[8], solo=abd_m)
        for k in range(int(rx * 1.4)):
            xx = x - rx + 1.5 + k * (2 * rx - 3) / max(1, int(rx * 1.4) - 1)
            C.px([(xx, y - ry + 2.6)], PELUSA[1] if xx < x else PELUSA[4])
    for k in range(40):                                                           # vello suelto por el abdomen
        x, y = 64 + rnd.gauss(0, 3.4), rnd.uniform(48, 82)
        if abd_m[int(y), int(x)]: C.px([(x, y)], rnd.choice([PELUSA[2], PELUSA[5], PELUSA[6]]))
    C.px([(64, 84), (63, 85), (65, 85)], PELUSA[6])                               # pincel de la cola
    # ---- tórax: una masa cubierta de mechones de pelusa, con el collar más claro
    tor = C.elipse(64, 41, 9, 9.6)
    C.pieza(tor, C.color(C.I_esfera(62, 38, 9.4, 10, spec=0.1), PELUSA), perfil=PELUSA[9])
    for y in np.arange(33, 49, 2.6):                                             # en filas, de arriba abajo: cada fila tapa la anterior
        for x in np.arange(57, 72, 2.6):
            xx, yy = x + rnd.uniform(-0.8, 0.8) + (1.3 if int(y) % 2 else 0), y + rnd.uniform(-0.6, 0.6)
            mechon(C, xx, yy, math.pi / 2 + (xx - 64) * 0.07 + rnd.uniform(-0.2, 0.2), rnd.uniform(3.4, 5), 1.7, PELUSA[:8], None, solo=tor)
    for k in range(9):                                                            # collar (patagio): mechones claros bajo la cabeza
        x = 57.5 + k * 1.6
        mechon(C, x, 31.5 + abs(x - 64) * 0.18, math.pi / 2 + (x - 64) * 0.09, 4.4, 1.6, PELUSA[:6], PELUSA[6])
    # ---- antenas plumosas: un eje que se curva hacia fuera, con barbas a los lados que menguan hacia la punta
    for d in (-1, 1):
        eje = curva([(64 + d * 2.5, 22), (64 + d * 6, 14), (64 + d * 12, 8), (64 + d * 20, 4.5)], 8, cerrada=False)
        for i in range(1, len(eje) - 1, 3):
            (x0, y0), (x1, y1) = eje[i], eje[min(len(eje) - 1, i + 2)]
            dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) + 1e-9; ux, uy = dx / L, dy / L
            t = i / len(eje); lb = 3.0 * (1 - t) + 1.0
            for sgn, c in ((1, PELUSA[5]), (-1, PELUSA[3])):
                nx, ny = -uy * sgn, ux * sgn
                tip = (x0 + nx * lb + ux * lb * 0.6, y0 + ny * lb + uy * lb * 0.6)
                C.pieza(C.capsula((x0, y0), tip, 0.62, 0.45), plano_color(C, c if ny > 0 else PELUSA[2]))
        for a, b in zip(eje, eje[1:]):
            C.pieza(C.capsula(a, b, 0.9, 0.8), plano_color(C, PELUSA[6]))
        C.px([eje[-1]], PELUSA[1])
    # ---- cabeza: bola de pelusa con dos grandes ojos compuestos a los lados
    cab = C.elipse(64, 27, 7.4, 6.2)
    C.pieza(cab, C.color(C.I_esfera(62.5, 25, 7.6, 6.6, spec=0.1), PELUSA), perfil=PELUSA[9])
    for k in range(16):                                                           # el pelo de la frente cae hacia delante
        x = 60 + rnd.uniform(0, 8); y = 21.5 + rnd.uniform(0, 4)
        mechon(C, x, y, math.pi / 2 + (x - 64) * 0.12, rnd.uniform(2.5, 4), 1.2, PELUSA[:8], PELUSA[7], solo=cab)
    for d in (-1, 1):
        ex, ey = 64 + d * 5.2, 27.4
        C.pieza(C.elipse(ex, ey, 3.9, 4.1), plano_color(C, "#1a1210"))           # cuenca entre el pelo
        dg = np.sqrt(((C.xx - ex) / 3.3) ** 2 + ((C.yy - ey) / 3.5) ** 2)
        Ig = C.I_esfera(ex - 0.6, ey - 0.8, 3.6, 3.8, spec=0.55, brillo=14)
        globo = C.elipse(ex, ey, 3.3, 3.5)
        C.pieza(globo, C.color(np.clip(Ig * (1.05 - dg * 0.35), 0, 1), OJO_P, dither=0.15))
        faceta = globo & ((C.xx.astype(int) + C.yy.astype(int) * 2) % 3 == 0) & (dg < 0.85)
        C.tinte(faceta, "#ffe6a0", 0.18)                                          # facetas del ojo compuesto
        C.pieza(C.elipse(ex + d * 0.3, ey + 0.4, 1.3, 1.6) & globo, plano_color(C, "#120806"))   # pseudopupila
        C.px([(ex - 1.4, ey - 1.6)], "#fffbe8"); C.px([(ex - 0.6, ey - 1.6)], "#ffe6a0")
        ceja = C.poly(curva([(ex - d * 4.2, ey - 2.4), (ex - d * 1, ey - 5.2), (ex + d * 3.2, ey - 4), (ex + d * 4.2, ey - 2.2), (ex + d * 0.6, ey - 3), (ex - d * 2.6, ey - 1.4)], 6))
        C.pieza(ceja, C.color(C.I_borde(ceja, spec=0.15), PELUSA), perfil=PELUSA[9])   # mechón que hace de párpado
    # ---- palpos peludos y la espiritrompa enroscada entre ellos
    for d in (-1, 1):
        a, b = (64 + d * 2.2, 31), (64 + d * 3.2, 36)
        C.pieza(C.capsula(a, b, 1.7, 1.2), C.color(C.I_cil(a, b, 1.7, spec=0.2), PELUSA, dither=0.1), perfil=PELUSA[9])
        C.px([(b[0] - 0.5, b[1])], PELUSA[2])
    esp = [(64 + 1.8 * math.cos(a) * (1 - a / 14), 34.5 + 1.8 * math.sin(a) * (1 - a / 14)) for a in np.linspace(0, 10, 18)]
    C.trazo(esp, "#8a5a2e"); C.px([esp[3], esp[4]], "#c89058")
    # ---- polvillo de escamas y trocitos de papel que caen al revolotear
    for x, y in [(10, 52), (118, 46), (20, 96), (106, 98), (52, 100), (78, 94), (40, 88)]:
        C.px([(x, y)], "#e8dcc0"); C.px([(x + 1, y)], "#a08a68")
    return C


GUIONES = {"B_POLILLA": polilla}
