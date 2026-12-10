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
LACRE = tonos(TINTA_R, 7)
PATA = tonos(["#b4a494", "#867868", "#5e5250", "#3e3438", "#241e24"], 8)          # patas: quitina parda bajo la pelusa
OJO_P = ["#ffe6a0", "#e0a048", "#a86426", "#6a3814", "#2e160a"]                    # ojo compuesto, ámbar


def borde_roto(pts, rotos, rnd, n=10, prof=2.4, desgaste=0.8, muescas=()):
    """Contorno de una hoja: curva suave gastada por todo el borde (nunca un tramo limpio); en los tramos rotos,
    mordiscos irregulares hacia dentro; y muescas en V (desgarrones) en los sitios que se den (tramo, hondura, anchura)."""
    dens = curva(pts, n)
    cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    N = len(dens)
    suave = np.array([rnd.uniform(-1, 1) for _ in dens])
    suave = np.convolve(np.r_[suave[-3:], suave, suave[:3]], [0.1, 0.15, 0.2, 0.2, 0.2, 0.15, 0.1], "same")[3:-3] * 1.6
    ruido = np.array([rnd.uniform(0, 1) for _ in dens])
    ruido = np.convolve(np.r_[ruido[-1:], ruido, ruido[:1]], [0.3, 0.45, 0.3], "same")[1:-1] / 1.05
    out, tramo_roto = [], []
    for i, (x, y) in enumerate(dens):
        dx, dy = cx - x, cy - y; L = math.hypot(dx, dy) + 1e-9
        roto = (i // n) in rotos
        d = 0.35 + suave[i] * desgaste                                              # el borde gastado, siempre algo irregular
        if roto:
            d += ruido[i] * prof + (1.6 if rnd.random() < 0.14 else 0)             # papel roto: dientes y algún desgarrón más hondo
        for (seg, hond, anch) in muescas:                                           # desgarrones en V
            k = abs(i - seg * n)
            if k < anch:
                d += hond * (1 - k / anch) ** 1.3; roto = True
        out.append((x + dx / L * d, y + dy / L * d)); tramo_roto.append(roto)
    return out, tramo_roto


def hoja_papel(C, pts, rotos, raiz, punta, ancho, rnd, ang_texto, doblez=None, mancha=None, arrugas=(), paso=3.0, comba=0.0,
               luz_max=1.0, muescas=()):
    """Una página arrancada que hace de ala: curvada, con un pliegue a lo largo, texto impreso y bordes gastados."""
    contorno, roto = borde_roto(pts, rotos, rnd, muescas=muescas)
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
    I = np.clip(0.22 + (luz_max - 0.22) * I, 0, 1)                               # las alas de debajo nunca llegan al blanco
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
    # arrugas: cada una cambia el plano del papel (un lado mira más a la luz que el otro)
    cortes = []
    for (q0, q1) in arrugas:
        lx, ly = q1[0] - q0[0], q1[1] - q0[1]; ll = math.hypot(lx, ly); lx, ly = lx / ll, ly / ll
        dc = (C.xx - q0[0]) * (-ly) + (C.yy - q0[1]) * lx
        tc = ((C.xx - q0[0]) * lx + (C.yy - q0[1]) * ly) / ll
        en = (tc > -0.05) & (tc < 1.05)
        luz_lado = ((-ly) * -0.62 + lx * -0.78) > 0
        I = np.where(en, I + np.sign(dc) * (0.07 if luz_lado else -0.07) * np.clip(np.abs(dc) / 3, 0, 1), I)
        cortes.append((dc, en, luz_lado, q0, q1, (-ly, lx)))
    # el margen del papel se comba: donde el borde mira a la luz se aclara un poco; donde no, cae a la sombra
    sm0 = ndimage.gaussian_filter(m.astype(float), 1.6); gy0, gx0 = np.gradient(sm0)
    nn0 = np.hypot(gx0, gy0) + 1e-9; luz0 = (-gx0 / nn0) * -0.62 + (-gy0 / nn0) * -0.78
    cerca = np.clip(1 - ndimage.distance_transform_edt(m) / 5.0, 0, 1)
    I = I + cerca * np.where(luz0 < 0, 0.42 * luz0, 0.08 * luz0)
    I = np.clip(I, 0, luz_max)
    col = C.color(I, PAPEL, dither=0.3)
    C.pieza(m, col, perfil=PAPEL[8])
    vis = m.copy()
    # renglones impresos que siguen la superficie: se doblan en el lomo, se combean con la hoja y se cortan en las arrugas
    ca, sa = math.cos(ang_texto), math.sin(ang_texto)
    u = (C.xx - ax) * ca + (C.yy - ay) * sa; v = -(C.xx - ax) * sa + (C.yy - ay) * ca
    v = v + np.abs(s) * ancho * 0.22 + comba * (t - 0.5) ** 2 * L * 0.12          # el renglón sigue el lomo y la curva de la hoja
    hueco = np.abs(s * ancho) < 1.0                                               # en el pliegue no hay letra
    for (dc, en, _, _, _, _) in cortes:
        v = v + np.where(en & (dc > 0), 1.3, 0.0)                                 # al otro lado de la arruga el renglón no casa
        hueco |= en & (np.abs(dc) < 0.9)
    dentro = ndimage.binary_erosion(m, iterations=3) & ~hueco
    fila = np.floor(v / paso).astype(int)
    renglon = dentro & ((v - fila * paso) < 1.05)
    texto = np.zeros_like(renglon)
    ui = np.round(u).astype(int)
    semilla = int(ang_texto * 1000) + int(paso * 10)
    for f in np.unique(fila[renglon]):
        r2 = random.Random(int(f) * 7919 + semilla)
        on = np.zeros(400, bool); x = r2.randint(0, 3) if r2.random() < 0.85 else r2.randint(4, 7)   # sangría de párrafo
        largo = 400 if r2.random() > 0.15 else r2.randint(180, 215)               # alguna línea acaba antes: fin de párrafo
        while x < largo:
            w = r2.choice((1, 2, 2, 3, 3, 4, 5, 6, 7, 9)); on[x:x + w] = True; x += w + r2.choice((1, 1, 1, 2))
        sel = renglon & (fila == f)
        texto[sel] = on[np.clip(ui[sel] + 200, 0, 399)]
    texto &= (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < 0.9)          # trazo de letra irregular
    a_t = np.clip((I - 0.26) * 1.1, 0.03, 0.5)[texto][:, None]                     # en la sombra la letra casi se pierde
    base_t = C.rgb[texto].astype(float)
    letra = base_t * 0.38 + np.array(rgb("#3a2c20"), float) * 0.3                # tinta parda que se embebe en el papel
    C.rgb[texto] = (base_t * (1 - a_t / 0.5) + letra * (a_t / 0.5)).clip(0, 255).astype(np.uint8)
    for (dc, en, luz_lado, q0, q1, (nx_, ny_)) in cortes:                           # la arruga: arista clara y surco oscuro
        o = 1 if luz_lado else -1
        C.trazo([q0, q1], PAPEL[2], solo=m)
        C.trazo([(q0[0] - nx_ * o, q0[1] - ny_ * o), (q1[0] - nx_ * o, q1[1] - ny_ * o)], PAPEL[6], solo=m)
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
    # el canto: claro (con las fibras del papel roto) solo donde mira a la luz; abajo a la derecha, oscuro
    fibra = np.zeros_like(m)
    for (a, b, r) in zip(contorno, contorno[1:] + contorno[:1], roto):
        if r: fibra |= C.capsula(a, b, 1.3)
    sm = ndimage.gaussian_filter(m.astype(float), 1.3); gy, gx = np.gradient(sm)
    nn = np.hypot(gx, gy) + 1e-9; luz = ((-gx / nn) * -0.62 + (-gy / nn) * -0.78)
    borde = m & ~ndimage.binary_erosion(m)
    C.rgb[borde & fibra & (luz > 0.25)] = rgb(PAPEL[0])
    C.rgb[borde & ~fibra & (luz > 0.25)] = rgb(PAPEL[1])
    C.rgb[borde & fibra & (luz <= 0.25) & (luz > -0.2)] = rgb(PAPEL[4])
    C.rgb[borde & (luz <= -0.2)] = rgb(PAPEL[7])
    seg = m & ~borde & ndimage.binary_dilation(borde)
    C.rgb[fibra & seg & (luz > 0.25) & ((C.xx + C.yy) % 3 == 0)] = rgb("#fffdf6")
    C.oscurece(seg & (luz < -0.3), 0.88)                                           # el canto en sombra tiene grosor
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
        # una gota de lacre que se escurrió del sello: cuello fino, cuerpo gordo abajo, brillo
        gx0, gy0 = mx + mr * 0.5, my + mr * 0.75; gbx, gby = mx + mr * 0.75, my + mr * 1.95; gr = 2.1
        gm = C.poly(curva([(gx0 - 1.3, gy0 - 0.6), (gx0 - 0.4, gy0 + 1.6), (gbx - gr, gby - 0.2), (gbx - gr * 0.5, gby + gr * 0.9),
                           (gbx + gr * 0.6, gby + gr * 0.8), (gbx + gr, gby - 0.3), (gx0 + 1.0, gy0 + 1.0), (gx0 + 1.6, gy0 - 0.4)], 5))
        C.pieza(gm, C.color(C.I_esfera(gbx - 0.6, gby - 0.8, gr * 1.4, gr * 1.6, spec=0.55, brillo=10), LACRE, dither=0), perfil=LACRE[6])
        C.px([(gbx - 0.6, gby - 0.6)], "#ffd8cc"); C.px([(gx0 - 0.2, gy0 + 0.6)], LACRE[1])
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
    alas_sup = [(70, 40), (74, 30), (82, 19), (93, 10), (105, 5), (115, 4.6), (122, 8.6), (126, 16), (126.4, 24), (122.6, 32), (115, 39),
                (104, 46), (88, 51), (72, 51)]
    espejo = lambda pts: [(128 - x, y) for x, y in pts]
    n0 = len(C.piezas)
    hoja_papel(C, espejo(alas_inf), {3, 4, 5, 6}, (58, 50), (26, 84), 13, rnd, -0.14, paso=3.4, comba=1.6,
               arrugas=[((36, 58), (44, 86))], luz_max=0.7, muescas=[(4.4, 2.6, 4)])
    hoja_papel(C, alas_inf, {3, 4, 5, 6}, (70, 50), (102, 84), 13, rnd, 0.12, paso=3.0, comba=-1.8,
               arrugas=[((96, 52), (82, 80))], luz_max=0.7, muescas=[(5.5, 2.2, 3)])
    n1 = len(C.piezas)
    # alas de delante: una con la punta arrancada; la otra, con un desgarrón en el margen
    ala_si = hoja_papel(C, espejo(alas_sup), {9, 10, 11, 12}, (58, 44), (8, 12), 15, rnd, 0.13, mancha=(30, 26, 5.6),
                        paso=3.2, comba=2.0, arrugas=[((44, 22), (30, 46))], muescas=[(6.2, 3.4, 9), (8.3, 1.6, 3), (10.4, 3.0, 4)])
    ala_sd = hoja_papel(C, alas_sup, {9, 10, 11, 12}, (70, 44), (120, 12), 15, rnd, -0.11, mancha=(98, 26, 5.6), paso=3.0, comba=-1.6,
                        arrugas=[((86, 18), (106, 40))], muescas=[(8.6, 3.8, 5), (4.6, 1.4, 3), (11.6, 2.4, 4)])
    # sombra de contacto: las alas de arriba tapan la luz a las de abajo en una franja bajo su borde
    inf = (C.dueno >= n0) & (C.dueno < n1)
    sup = (C.dueno >= n1)
    hecho = np.zeros_like(inf)
    for k, f in enumerate(np.linspace(0.5, 0.97, 16) ** 0.9):
        sh = ndimage.shift(sup.astype(float), (k + 1, (k + 1) * 0.55), order=0) > 0
        sel = inf & sh & ~sup & ~hecho
        C.rgb[sel] = (C.rgb[sel] * f).astype(np.uint8); hecho |= sel
    # ---- patas colgando: fémur, rodilla, tibia con espolones y tarso en artejos con uñas; nacen bajo el tórax
    for d in (-1, 1):
        for raiz, rod, tob, punta, f in [((64 + d * 4, 41), (64 + d * 12.5, 40.5), (64 + d * 17, 45.5), (64 + d * 19.5, 50.5), 1.0),
                                         ((64 + d * 5, 46), (64 + d * 14, 50), (64 + d * 17.5, 57), (64 + d * 18.5, 63), 0.92),
                                         ((64 + d * 5, 51), (64 + d * 12, 59), (64 + d * 14.5, 67.5), (64 + d * 13.5, 74.5), 0.84)]:
            for p0, p1, r0, r1 in [(raiz, rod, 1.9, 1.4), (rod, tob, 1.25, 1.0)]:      # fémur y tibia: cilindros
                mm = C.capsula(p0, p1, r0, r1)
                C.pieza(mm, C.color(np.clip(C.I_cil(p0, p1, r0, spec=0.35) * f, 0, 1), PATA, dither=0.1), perfil=PATA[7])
            C.pieza(C.elipse(rod[0], rod[1], 1.6, 1.5), C.color(np.clip(C.I_esfera(rod[0] - 0.5, rod[1] - 0.6, 1.7, 1.6, spec=0.5) * f, 0, 1), PATA, dither=0),
                    perfil=PATA[7])                                                 # la rodilla, una bola con su brillo
            for k in (0.4, 0.7):                                                    # espolones de la tibia
                x = rod[0] + (tob[0] - rod[0]) * k; y = rod[1] + (tob[1] - rod[1]) * k
                C.px([(x + d * 1.6, y + 0.4)], PATA[5]); C.px([(x + d * 2.3, y + 1.2)], PATA[6])
            q = tob                                                                 # tarso: tres artejos que menguan, con su junta
            for k in range(3):
                q1 = (tob[0] + (punta[0] - tob[0]) * (k + 1) / 3, tob[1] + (punta[1] - tob[1]) * (k + 1) / 3)
                r = 0.85 - k * 0.12
                C.pieza(C.capsula(q, q1, r, r * 0.85), C.color(np.clip(C.I_cil(q, q1, r, spec=0.3) * f, 0, 1), PATA, dither=0), perfil=PATA[7])
                C.px([q1], PATA[7]); q = q1
            C.px([(punta[0] - 0.8, punta[1] + 0.8), (punta[0] + 0.8, punta[1] + 0.9)], PATA[7])   # uñas
            C.px([(rod[0] - 0.6, rod[1] - 0.7)], PATA[0])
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
