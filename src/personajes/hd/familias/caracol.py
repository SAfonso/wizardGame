# Familia del caracol (C29 caracol de escarcha y su variante V_CARACOL_HOJ, caracol de hojalata).
# Un caracol largo pegado al suelo, con la cabeza alzada a la izquierda, los ojos en lo alto de los cuernos
# y una concha enorme y GRUESA: es la pista de la lección de tipos, así que la concha se lee como una casa
# pesada de paredes gordas (labio grueso en la boca, vueltas abultadas como tubos).
# C29: concha de hielo macizo con nieve encima y carámbanos; cuerpo de babosa helada y rastro de escarcha.
# V_CARACOL_HOJ: la misma concha, con la misma forma, hecha de chapas de hojalata remachadas.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, LIGHT, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, plano_color

PIEL = tonos(["#eef4fa", "#c8d6e6", "#9cb0c8", "#768aa2", "#56687e", "#3c4a60", "#262f42"], 10)     # babosa helada
PIEL_L = tonos(["#eeeef2", "#ccccd6", "#a4a6b4", "#7e8092", "#5c5e70", "#40404f", "#282834"], 10)   # babosa de la de hojalata
HIELO = tonos(["#ffffff", "#e2f6ff", "#b4e2fa", "#84c4ee", "#5a9cd8", "#3c74ba", "#284f90", "#183264"], 11)
NIEVE = tonos(["#ffffff", "#eef8ff", "#d2eafa", "#a8cdec", "#7ea6d4", "#5678ac"], 8)
LATA = tonos(["#ffffff", "#e6ecf4", "#b8c2d2", "#8c98ac", "#667088", "#485068", "#2e3448", "#1a1e2c"], 11)
OXIDO = tonos(["#e0a070", "#b86a38", "#8a4622", "#5a2a14"], 5)
OJO_C = ["#b8cce6", "#7c96c0", "#4a6292", "#22305a"]                                            # iris de hielo oscuro

AX, AY = 73, 43          # ápice de la espiral
R0, G = 44.0, 1.7        # radio de la vuelta de fuera junto a la boca, y cuánto crece la concha por vuelta
PHI0 = math.radians(128)  # dónde acaba la última vuelta: la boca, abajo a la izquierda, junto a la cabeza
SUELO = 90


def relieve(C, h, k=1.0):
    """Factor de luz de un relieve pequeño (altura h) sobre una superficie: >1 donde mira a la luz."""
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.6))
    I = C._I(-gx * k, -gy * k, np.ones_like(gx))
    I0 = C._I(np.zeros_like(gx), np.zeros_like(gx), np.ones_like(gx))
    return I / I0


def espiral(C):
    """Coordenadas de la concha: T crece hacia fuera vuelta a vuelta; u es la posición dentro de la vuelta
    (0 junto a la sutura de dentro, 1 en la de fuera); a es el ángulo desde la boca."""
    dx, dy = C.xx - AX, C.yy - AY
    r = np.hypot(dx, dy) + 1e-6
    phi = np.arctan2(dy, dx)
    a = ((PHI0 - phi) % (2 * math.pi)) / (2 * math.pi)                     # la última vuelta acaba en la boca, mirando a la cabeza
    T = np.log(r / R0) / math.log(G) + a                                    # T < 0: dentro de la concha
    u = 1 - ((-T) % 1.0)                                                    # 1 en el borde de fuera de cada vuelta
    rx, ry = dx / r, dy / r
    return T, u, a, rx, ry, r


def concha_I(C, T, u, rx, ry, spec=0.4, brillo=14, tubo=0.95):
    """Cada vuelta es un tubo gordo: la normal se inclina hacia el ápice en su borde de dentro y hacia fuera
    en el de fuera; encima, la cúpula de toda la concha."""
    w = (u * 2 - 1)
    w = np.sign(w) * np.abs(w) ** 0.8
    gx, gy = (C.xx - AX + 4) / 46, (C.yy - AY + 6) / 44                     # cúpula de la concha entera
    nx = rx * w * tubo + gx * 0.55
    ny = ry * w * tubo + gy * 0.55
    nz = np.sqrt(np.clip(1 - (w * tubo) ** 2, 0.05, 1)) + 0.2
    return C._I(nx, ny, nz, spec=spec, brillo=brillo)


def cuerpo(C, rnd, ramp, helado=True):
    """Babosa: cabeza alzada a la izquierda, cuernos con ojos, pie largo pegado al suelo."""
    # cuernos de abajo (cortos) y de arriba (largos, con el ojo en la punta). Nacen tapados por la cabeza
    tent = []
    for base, tip, r0, r1, f in [((10, 74), (1, 76), 2.4, 1.6, 0.85), ((12, 78), (4, 83), 2.2, 1.5, 0.95),
                                 ((24, 62), (28, 30), 3.4, 2.2, 0.8), ((16, 64), (8, 33), 3.6, 2.3, 1.0)]:
        mid = ((base[0] + tip[0]) / 2 + (1.5 if tip[1] < 50 else 0), (base[1] + tip[1]) / 2)
        pts = curva([base, mid, tip], 8, cerrada=False)
        m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            t = k / (len(pts) - 1); rr = r0 + (r1 - r0) * t
            mm = C.capsula(p, q, rr); Ii = C.I_cil(p, q, rr, spec=0.35)
            nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
        C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp), perfil=ramp[8])
        # la piel del cuerno se arruga al estirarse: bandas suaves que se aclaran y se oscurecen
        for t in (0.3, 0.52, 0.7):
            p = pts[int(t * (len(pts) - 1))]
            C.oscurece(C.elipse(p[0] + 0.3, p[1] + 1.2, r0 + 1, 0.9) & m, 0.86)
        tent.append((tip, r1, f))
    # cuerpo de una pieza: cabeza, cuello y pie largo hasta la cola
    partes = [(19, 69, 11, 10), (11, 77, 8, 7), (27, 74, 11, 9.5), (40, 80, 14, 8.5), (37, 74, 8, 7.5), (46, 70.5, 6.5, 6), (76, 84, 34, 7), (110, 86, 14, 5), (121, 88, 6, 3)]
    m, I = union_I(C, partes, spec=0.35, mezcla=0.28)
    base = curva([(2, 90), (60, 91.5), (118, 90.5), (126, 90)], 8, cerrada=False)
    yb = np.interp(C.xx[0], [p[0] for p in base], [p[1] for p in base])
    m = ndimage.gaussian_filter(m.astype(float), 1.6) > 0.5                  # contorno suave, sin muescas entre masas
    m &= C.yy < yb[None, :]
    # la piel: tubérculos alargados separados por surcos (celdas irregulares, no una red)
    sem = []
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=2))
    for _ in range(900):
        k = rnd.randrange(len(xs)); x, y = xs[k] + rnd.random(), ys[k] + rnd.random()
        rr = rnd.uniform(2.2, 3.4)
        if all((x - a) ** 2 / 3.0 + (y - b) ** 2 > rr * rr for a, b in sem): sem.append((x, y))
    S = np.array(sem)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 / 3.0 + (C.yy[..., None] - S[:, 1]) ** 2)
    ds = np.sort(d, axis=2)
    h = np.clip((ds[..., 1] - ds[..., 0]) / 1.8, 0, 1) ** 0.6
    cab = np.clip((C.xx - 52) / 14, 0, 1) * np.clip((C.yy - 76) / 4, 0, 1)   # tubérculos solo en el pie; cabeza y cuello lisos
    I = np.clip(I * (1 + (relieve(C, h * 1.3, 1.0) - 1) * (0.3 + 0.5 * cab)), 0, 1)
    I = np.where(((ds[..., 1] - ds[..., 0]) < 0.5) & (cab > 0.3), I * 0.9, I)
    C.piel_cuerpo = (m.copy(), C.color(I, ramp, dither=0.3))
    C.pieza(m, C.color(I, ramp, dither=0.3), perfil=ramp[8])
    # orla del pie: banda clara con pliegues que ondulan, pegada al suelo
    orla = m & (C.yy > yb[None, :] - 3.2) & (C.xx > 10)
    C.tinte(orla, ramp[3], 0.45)
    x = 14.0
    while x < 122:
        C.trazo([(x, yb[int(x)] - 3), (x - 0.6, yb[int(x)] - 0.5)], ramp[6], solo=orla)
        x += rnd.uniform(3.2, 5.6)
    # brillos de baba húmeda: manchas alargadas casi blancas sobre la cabeza y el lomo del pie
    for (x, y, L) in [(12, 62, 3), (17, 58.5, 2), (38, 75, 3), (58, 78.6, 4), (84, 79.6, 3), (104, 82, 3)]:
        C.trazo([(x, y), (x + L, y - 0.4)], ramp[0], solo=m)
        C.px([(x - 1, y + 1)], ramp[2])
    # boca: labios orales debajo de la cabeza, con la rendija en sombra
    lab = C.elipse(8, 83.4, 5, 2.8)
    C.pieza(lab & m, C.color(C.I_esfera(7, 82.4, 5, 2.8, spec=0.3), ramp, dither=0.1), perfil=ramp[8])
    rend = C.capsula((4, 84), (11, 85), 0.8) & m
    C.pieza(rend, plano_color(C, ramp[9]))
    C.oscurece(C.capsula((5, 85.4), (11, 86.4), 0.7) & m & ~rend, 0.8)
    C.tinte(C.capsula((5, 82.2), (10, 82.4), 0.6) & m & ~rend, ramp[0], 0.5)
    # ojos en la punta de los cuernos: bulbo de piel, globo con iris, pupila y brillo, y un párpado pesado
    for (tx, ty), r1, f in tent[2:]:
        bul = C.elipse(tx, ty, 5, 4.7)
        C.pieza(bul, C.color(np.clip(C.I_esfera(tx - 0.6, ty - 0.6, 5, 4.7, spec=0.4) * f, 0, 1), ramp), perfil=ramp[8])
        gx, gy = tx - 0.6, ty + 0.5
        glo = C.elipse(gx, gy, 3.6, 3.3)
        di = np.sqrt(((C.xx - gx) / 3.6) ** 2 + ((C.yy - gy) / 3.3) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for k, c in enumerate(OJO_C): col[di >= k / len(OJO_C)] = rgb(c)
        C.pieza(glo, col)
        C.pieza(C.elipse(gx + 0.2, gy + 0.6, 1.7, 1.2), plano_color(C, "#06080e"))
        C.px([(gx - 1.6, gy - 0.2), (gx - 0.8, gy - 0.2)], "#ffffff")
        lid = bul & (C.yy < ty - 0.8 + 0.22 * (C.xx - tx))
        C.pieza(lid, C.color(np.clip(C.I_esfera(tx - 1, ty - 2.5, 5.4, 4, spec=0.35) * f, 0, 1), ramp), perfil=ramp[8])
        canto = lid & ~ndimage.shift(lid, (-1, 0), order=0)
        C.rgb[canto] = rgb(ramp[7])
        low = glo & ~C.elipse(gx, gy - 0.5, 3.6, 3.3)
        C.rgb[low] = rgb(ramp[4])
    return m, yb


def suelo(C, ramp, x0, x1, rnd):
    """El rastro que deja en el suelo: una lámina baja y brillante, de bordes irregulares, hundida en el suelo."""
    arriba = [(x, SUELO - 1.6 - rnd.uniform(0, 1.6)) for x in np.linspace(x0, x1, 10)]
    abajo = [(x, SUELO + 3 + rnd.uniform(0, 1.8)) for x in np.linspace(x1 - 3, x0 + 4, 9)]
    m = C.poly(curva([(x0 - 3, SUELO + 1)] + arriba + [(x1 + 3, SUELO + 1.4)] + abajo, 6))
    I = C._I(np.zeros_like(C.xx) - 0.25, np.zeros_like(C.xx) - 0.9, np.ones_like(C.xx), spec=0.5, brillo=8)
    I = I * (1 - 0.4 * np.clip((C.yy - SUELO + 1) / 5, 0, 1)) * (0.8 + 0.2 * np.clip((C.xx - x0) / (x1 - x0), 0, 1))
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.4), perfil=ramp[-1])
    return m


def concha(C, material, rnd):
    T, u, a, rx, ry, r = espiral(C)
    vuelta = np.floor(T)
    m = (T < 0) & (C.yy < SUELO - 6.5 + 1.2 * np.sin(C.xx * 0.4))
    hielo = material == "hielo"
    if hielo:
        ramp, perfil = HIELO, HIELO[10]
        I = concha_I(C, T, u, rx, ry, spec=0.55, brillo=18)
        # hielo macizo: el fondo de cada vuelta se hunde en azul profundo, el lomo se ilumina casi blanco
        prof = np.clip(1 - np.abs(u * 2 - 1) ** 1.6, 0, 1)
        I = np.clip(I * (0.6 + 0.5 * prof), 0, 1)
        col = C.color(I, ramp, dither=0.35)
    else:
        ramp, perfil = LATA, LATA[10]
        I = concha_I(C, T, u, rx, ry, spec=0.9, brillo=26, tubo=0.85)
        col = C.color(I, ramp, dither=0.15)
    C.pieza(m, col, perfil=perfil)
    # sutura entre vueltas: surco hundido; la arista de la vuelta de fuera coge la luz
    ancho = r * (1 - 1 / G)                                                  # ancho de la vuelta en píxeles
    dpx = np.minimum(u, 1 - u) * ancho
    sut = m & (dpx < 1.1) & (r > 8)
    C.oscurece(sut, 0.55)
    C.tinte(m & (u < 0.5) & (dpx >= 1.1) & (dpx < 2.3) & (ry < 0.3) & (r > 6), ramp[1], 0.45)
    # ápice: el botón de la primera vuelta, liso
    ap = C.elipse(AX, AY, 4.6, 4.3)
    C.pieza(ap, C.color(C.I_esfera(AX - 1.5, AY - 1.5, 4.6, 4.3, spec=0.6), ramp, dither=0.1), perfil=ramp[8])
    return m, T, u, a, rx, ry, r


def borde_fuera(a):
    """Radio del borde de fuera de la concha a la altura a (0 en la boca, 1 al dar la vuelta)."""
    return R0 * G ** (-a)


def punto(a, rr):
    phi = PHI0 - a * 2 * math.pi
    return AX + math.cos(phi) * rr, AY + math.sin(phi) * rr


def labio_boca(C, ramp, perfil, spec=0.5):
    """La boca de la concha, vista de lado: un aro gordo (el grosor de la pared) por el que se mete el cuello.
    Dentro, la sombra honda de la concha arriba y el cuello saliendo abajo."""
    p0, p1 = punto(0.0, R0 / G - 0.5), punto(0.0, R0 + 0.5)
    ux, uy = math.cos(PHI0), math.sin(PHI0)                                   # a lo largo de la boca
    tx, ty = -math.sin(PHI0), math.cos(PHI0)                                  # hacia fuera de la concha (hacia la cabeza)
    tx, ty = -tx, -ty
    cx, cy = (p0[0] + p1[0]) / 2 + tx * 2.2, (p0[1] + p1[1]) / 2 + ty * 2.2
    A = (R0 - R0 / G) / 2 + 3.0; B = 7.6
    rot = math.atan2(uy, ux)
    fuera = C.elipse(cx, cy, A, B, rot)
    dentro = C.elipse(cx + tx * 0.8, cy + ty * 0.8, A - 3.4, B - 3.0, rot)
    # el hueco: oscuro, más hondo arriba (la concha le hace sombra)
    du = (C.xx - cx) * ux + (C.yy - cy) * uy
    hueco_col = np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb(ramp[10]), np.uint8)
    hueco_col[du < -A * 0.2] = rgb("#0a1020")
    C.pieza(dentro, hueco_col)
    # el cuello sale por la parte de abajo del hueco
    mc, colc = C.piel_cuerpo
    cue = dentro & mc & (du > -A * 0.5)
    C.pieza(cue, (colc.astype(float) * 0.9).astype(np.uint8))
    # el aro: tubo redondeado; la luz le da arriba a la izquierda, el canto de dentro en sombra
    aro = fuera & ~dentro
    dv = ((C.xx - cx) * tx + (C.yy - cy) * ty) / B
    du_n = du / A
    nn = np.sqrt(du_n ** 2 + dv ** 2) + 1e-6
    t = np.clip((nn - 0.62) / 0.38, 0, 1) * 2 - 1                              # de dentro (-1) a fuera (+1) del aro
    nx = (du_n * ux + dv * tx) / nn * t; ny = (du_n * uy + dv * ty) / nn * t
    I = C._I(nx * 0.9, ny * 0.9, np.sqrt(np.clip(1 - t * t * 0.8, 0, 1)), spec=spec, brillo=14)
    m = aro & (C.yy < SUELO - 3)
    C.pieza(m, C.color(np.clip(I, 0, 1), ramp, dither=0.2), perfil=perfil)
    pts = [(cx + ux * A * k, cy + uy * A * k) for k in np.linspace(-1, 1, 9)]
    return m, pts


def carambano(C, x, y, largo, ancho, curva_x=0.0):
    pts = curva([(x - ancho, y - 1), (x - ancho * 0.6, y + largo * 0.4), (x + curva_x - 0.5, y + largo), (x + curva_x + 0.5, y + largo),
                 (x + ancho * 0.7, y + largo * 0.35), (x + ancho, y - 1)], 5)
    m = C.poly(pts)
    I = C.I_cil_v(x - 0.3, ancho + 0.2, spec=0.9, brillo=10) * 0.8 + 0.25
    I = I * (1 - 0.3 * np.clip((C.yy - y) / largo, 0, 1))
    C.pieza(m, C.color(np.clip(I, 0, 1), HIELO, dither=0.1), perfil=HIELO[8])
    return m


def nieve_encima(C, rnd, a0, a1):
    """Costra de nieve en lo alto de la concha: una sola masa que asoma por encima del borde, gruesa donde la
    concha es plana y fina en los lados, con el borde de abajo irregular y algún goterón."""
    fuera, dentro = [], []
    N = 26
    for k in range(N + 1):
        t = k / N; aa = a0 + (a1 - a0) * t
        ro = borde_fuera(aa)
        grosor = 1.2 + 5.2 * math.sin(math.pi * t) ** 0.7 + 0.8 * math.sin(k * 1.3) * math.sin(math.pi * t)
        fuera.append(punto(aa, ro + 0.8 + 1.6 * math.sin(math.pi * t) + 0.6 * math.sin(k * 1.9)))
        goteo = 2.8 * math.exp(-((k - 8) / 1.1) ** 2) + 2.2 * math.exp(-((k - 17) / 1.0) ** 2)
        dentro.append(punto(aa, ro - grosor - goteo))
    m = C.poly(curva(fuera + dentro[::-1], 8))
    _, _, _, rx, ry, _ = espiral(C)
    I = C._I(rx * 0.6 - 0.1, ry * 0.6 - 0.5, np.ones_like(rx), spec=0.3) * 0.55 + C.I_borde(m, R=3, spec=0.2) * 0.5
    C.pieza(m, C.color(np.clip(I, 0, 1), NIEVE, dither=0.3), perfil=NIEVE[7])
    # grumos y cristalitos que brillan arriba, sombra azul en el labio de abajo
    for k in (4, 10, 13, 19, 22):
        x, y = fuera[k]; x, y = x + rx[int(y), int(x)] * -2.2, y + ry[int(y), int(x)] * -2.2
        C.px([(x, y)], "#ffffff"); C.px([(x + 1, y + 1)], NIEVE[2])
    return m


def detalles_hielo(C, m, T, u, a, r, rnd):
    vuelta = np.floor(T)
    # nieve asentada en las suturas de arriba (donde cae), con su sombra debajo
    _, _, _, rx, ry, _ = espiral(C)
    surco = m & ((u > 0.93) | (u < 0.08)) & (ry < -0.45) & (r > 8)
    C.tinte(surco, NIEVE[1], 0.85)
    C.tinte(m & (u >= 0.08) & (u < 0.13) & (ry < -0.45) & (r > 8), HIELO[6], 0.35)
    # burbujas atrapadas en el hielo: esferitas claras con brillo, en grupitos
    for (aa, uu, rr) in [(0.16, 0.42, 2.2), (0.2, 0.62, 1.5), (0.36, 0.45, 1.9), (0.39, 0.64, 1.3)]:
        ro = borde_fuera(aa); x, y = punto(aa, ro / G + (ro - ro / G) * uu)
        b = C.elipse(x, y, rr * 1.15, rr) & m
        if not b.any(): continue
        C.pieza(b, C.color(C.I_esfera(x - rr * 0.3, y - rr * 0.3, rr * 1.4, rr * 1.3, spec=0.6) * 0.75 + 0.2, HIELO, dither=0), perfil=HIELO[7])
        C.px([(x - rr * 0.4, y - rr * 0.4)], "#ffffff")
    # vetas de fractura dentro del hielo: plano claro con su cara en sombra
    for (aa, u0, u1, da) in []:
        ro = borde_fuera(aa)
        pts = [punto(aa + da * t, ro / G + (ro - ro / G) * (u0 + (u1 - u0) * t)) for t in (0, 0.5, 1)]
        pl = np.zeros((C.h, C.w), bool); so = np.zeros((C.h, C.w), bool)
        for p, q in zip(pts, pts[1:]):
            pl |= C.capsula(p, q, 0.9); so |= C.capsula((p[0] + 1, p[1] + 1.2), (q[0] + 1, q[1] + 1.2), 0.9)
        C.oscurece(so & ~pl & m, 0.7); C.tinte(pl & m, HIELO[0], 0.75)
    # luz que atraviesa el hielo: la cara en sombra se enciende por dentro en cian
    _, _, _, rx, ry, _ = espiral(C)
    trans = m & (u > 0.25) & (u < 0.8) & (rx * 0.7 + ry * 0.7 > 0.35)
    C.tinte(trans, "#8adcff", 0.22)
    # reflejos de cristal: una lámina de luz curvada sobre el lomo de cada vuelta, arriba a la izquierda
    for (v, a0, a1, uu, w) in [(0, 0.84, 0.97, 0.6, 1.3), (1, 0.74, 0.9, 0.6, 1.0)]:
        pts = []
        for t in np.linspace(0, 1, 7):
            aa = a0 + (a1 - a0) * t; ro = borde_fuera(aa) / G ** v
            pts.append(punto(aa, ro / G + (ro - ro / G) * uu))
        ref = np.zeros((C.h, C.w), bool)
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            ref |= C.capsula(p, q, w * math.sin((k + 0.5) / 6 * math.pi) + 0.3)
        C.tinte(ref & m, "#ffffff", 0.7)
    # destellos de escarcha en lo más claro
    for (x, y) in [(52, 40), (66, 22)]:
        if m[int(y), int(x)]:
            C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], HIELO[1])


def detalles_lata(C, m, T, u, a, r, rnd):
    """Chapas de hojalata: costuras que cruzan las vueltas (una chapa monta sobre otra), remaches con su
    brillo en cada costura, abolladuras y óxido que escurre de algún remache."""
    remaches = []
    for (a0, vueltas) in [(0.22, 2), (0.49, 2), (0.76, 2)]:
        for v in range(vueltas):
            ro = borde_fuera(a0) / G ** v; ri = ro / G
            pts = [punto(a0 + 0.012 * t, ri + 1 + (ro - ri - 2) * t) for t in np.linspace(0, 1, 6)]
            borde = np.zeros((C.h, C.w), bool); sombra = np.zeros((C.h, C.w), bool)
            for p, q in zip(pts, pts[1:]):
                borde |= C.capsula(p, q, 0.9)
                sombra |= C.capsula((p[0] + 1.3, p[1] + 1.3), (q[0] + 1.3, q[1] + 1.3), 1.1)
            C.oscurece(sombra & ~borde & m, 0.6); C.tinte(borde & m, LATA[0], 0.6)
            n = 3 if v == 0 else 2
            for k in range(n):
                t = (k + 0.5) / n
                q = punto(a0 + 0.012 * t, ri + 1 + (ro - ri - 2) * t)
                remaches.append((q[0] - 2.6, q[1] - 0.4, 2.2 if v == 0 else 1.7))
    for (x, y, rr) in remaches:
        if not m[int(y), int(x)]: continue
        rm = C.elipse(x, y, rr, rr * 0.95)
        C.pieza(rm, C.color(C.I_esfera(x - rr * 0.1, y - rr * 0.1, rr * 1.05, rr, spec=1.0, brillo=8) * 0.85, LATA, dither=0), perfil=LATA[8])
        C.px([(x - rr * 0.4, y - rr * 0.45)], "#ffffff")
    # abolladuras: hueco con la sombra arriba a la izquierda y la luz abajo a la derecha
    for (x, y, rx_, ry_) in [(56, 44, 4.4, 3.2), (100, 60, 3.6, 2.8)]:
        ab = C.elipse(x, y, rx_, ry_) & m
        C.oscurece(ab & ((C.xx - x) / rx_ + (C.yy - y) / ry_ < -0.2), 0.72)
        C.tinte(ab & ((C.xx - x) / rx_ + (C.yy - y) / ry_ > 0.5), LATA[0], 0.5)
    # óxido que escurre de algunos remaches hacia abajo
    for (x, y, rr) in [remaches[1], remaches[6], remaches[-2]]:
        L = rnd.randint(5, 8); y += rr - 1
        for k in range(L):
            yy = int(y + 2 + k); xx = int(x + (k > 3))
            if 0 <= yy < C.h and m[yy, xx]:
                C.rgb[yy, xx] = rgb(OXIDO[min(4, 1 + k * 4 // L)])
                if k < L // 2 and m[yy, xx + 1]: C.rgb[yy, xx + 1] = rgb(OXIDO[min(4, 2 + k * 4 // L)])


def caracol(material):
    C = Comp(128, 96); rnd = random.Random(29 if material == "hielo" else 40)
    hielo = material == "hielo"
    piel = PIEL if hielo else PIEL_L
    suelo(C, NIEVE[1:] if hielo else tonos(["#e8eef6", "#b8c4d4", "#8a98ae", "#5e6a82", "#3e4860"], 7), 30, 124, rnd)
    mc, yb = cuerpo(C, rnd, piel)
    if hielo:
        # escarcha en el lomo: la piel helada blanquea por arriba, más en la cola y en la cabeza, lejos del calor
        arriba = mc & ~ndimage.shift(mc, (2.5, 0), order=0)
        C.tinte(arriba & ((C.xx > 92) | (C.xx < 30)), NIEVE[0], 0.55)
        C.tinte(arriba & (C.xx >= 30) & (C.xx <= 92), NIEVE[1], 0.3)
    m, T, u, a, rx, ry, r = concha(C, material, rnd)
    ramp = HIELO if hielo else LATA
    if hielo:
        detalles_hielo(C, m, T, u, a, r, rnd)
        nieve_encima(C, rnd, 0.42, 0.82)
        for (aa, L, w, cx) in [(0.14, 8, 2.8, -0.6), (0.21, 5, 2.3, 0.4), (0.29, 7, 2.6, 0.6)]:
            x, y = punto(aa, borde_fuera(aa) - 1.5)
            carambano(C, x, y, L, w, cx)
    else:
        detalles_lata(C, m, T, u, a, r, rnd)
    lm, lpts = labio_boca(C, ramp, ramp[10], spec=0.6 if hielo else 0.9)
    if hielo:
        for x, y in [(4, 14), (44, 8), (120, 20)]:                                 # copos que caen
            C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], NIEVE[3])
    else:
        # el labio de la boca, de chapa enrollada como el borde de una lata, con su soldadura
        for p in lpts[2:-2:3]: C.px([(p[0] - 1.6, p[1] - 1)], LATA[0])
    return C


GUIONES = {"C29": lambda: caracol("hielo"), "V_CARACOL_HOJ": lambda: caracol("lata")}
