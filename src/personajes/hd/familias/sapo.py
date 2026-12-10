# Familia del sapo (C30 sapo de roca y sus variantes V_SAPO_GEL, rey sapo baboso, y V_SAPO_BRASAS, sapo de brasas).
# Un sapo de piedra sentado de frente, muy hinchado y redondo, con los ojos en dos torretas, la boca ancha y
# satisfecha y el buche inflado de orgullo. La pista de la lección de tipos es SU FORMA: presume de ser redondo y
# perfecto, así que la silueta tiene que ser una bola enorme y lisa por fuera.
# V_SAPO_GEL: la misma piedra con matiz verde en sombras y reflejos, baba verde que chorrea y una corona.
# V_SAPO_BRASAS: la misma forma hecha de carbón, con grietas de fuego y el buche al rojo vivo.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, plano_color, mechon, MUSGO

ROCA = tonos(["#ddd4c0", "#bab09a", "#968c78", "#766c5c", "#585042", "#3e382e", "#28241e"], 11)
ROCA_C = tonos(["#f0e8d4", "#dad0b8", "#beb29a", "#a0947c", "#80755f", "#5e5544", "#403a2e"], 10)   # buche, piedra más clara
CARB = tonos(["#8a7e8e", "#5e5266", "#40364a", "#2a2232", "#1a1420", "#0e0a12"], 10)
CARB_C = tonos(["#6e6270", "#4c4252", "#342c3a", "#221c28", "#120e16"], 9)
GEL = tonos(["#f0ffc8", "#c8f080", "#98d852", "#6cb436", "#468a26", "#2a5e1a", "#163a10"], 9)
ORO = tonos(["#fff8c8", "#ffe066", "#f0b424", "#c48412", "#86520c", "#4a2a06"], 9)
RUBI = ["#ffd0c8", "#ff6a5a", "#cc2a2a", "#7a1020", "#3a0610"]
IRIS = ["#fff0a0", "#f2c840", "#c88a1c", "#7a4a0c"]
FUEGO = ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#e04a1a", "#b8261a", "#7a1410"]

CX = 64
OJOS = [(41, 33), (87, 33)]


def matiz(C, m, sombra, luz, f_s=0.6, f_l=0.5):
    """Cambia el matiz de sombras y reflejos conservando la luminosidad: la misma piedra con otra luz."""
    c = C.rgb.astype(float); L = (c[..., 0] * 0.3 + c[..., 1] * 0.55 + c[..., 2] * 0.15) / 255
    for col, w in ((sombra, np.clip((0.5 - L) / 0.4, 0, 1) * f_s), (luz, np.clip((L - 0.5) / 0.4, 0, 1) * f_l)):
        t = np.array(rgb(col), float); tl = (t[0] * 0.3 + t[1] * 0.55 + t[2] * 0.15) / 255
        dest = np.clip(t[None, None] * (L / max(tl, 1e-3))[..., None], 0, 255)
        w = (w * m)[..., None]
        c = c * (1 - w) + dest * w
    C.rgb[:] = c.astype(np.uint8)


def hoyos(C, m, rnd, n, ramp, rmin=0.7, rmax=2.0):
    """Poros de la piedra: hoyos de varios tamaños con fondo oscuro, pared de abajo al sol y labio claro arriba."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=2))
    if not len(xs): return []
    puestos = []
    for _ in range(n * 8):
        if len(puestos) >= n: break
        k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
        r = rmin + (rmax - rmin) * rnd.random() ** 2.0
        if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 2.5) ** 2 for a, b, c in puestos): continue
        puestos.append((x, y, r))
        h = C.elipse(x, y, r * 1.25, r) & m
        if not h.any(): continue
        labio = C.elipse(x - 0.6, y - 0.8, r * 1.25, r) & m & ~h                         # labio claro arriba a la izquierda
        C.tinte(labio, ramp[1], 0.6)
        fondo = C.elipse(x + 0.3, y + 0.3, r * 0.8, r * 0.65) & h
        C.oscurece(h, 0.72); C.oscurece(fondo, 0.7)
        pared = h & ~C.elipse(x - 0.7, y - 0.7, r * 1.25, r)                               # la pared de abajo a la derecha coge luz
        C.tinte(pared, ramp[len(ramp) // 2 - 1], 0.5)
    return puestos


def grieta(C, pts, m, ramp, ancho=0.8):
    """Grieta con volumen: el surco oscuro y el labio de abajo cogiendo la luz."""
    g = np.zeros((C.h, C.w), bool); lab = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]):
        g |= C.capsula(p, q, ancho)
        lab |= C.capsula((p[0] + 0.7, p[1] + 1.2), (q[0] + 0.7, q[1] + 1.2), ancho)
    C.rgb[lab & m & ~g] = rgb(ramp[2])
    C.rgb[g & m] = rgb(ramp[-1])


def verrugas(C, m, rnd, n, ramp, rmin=1.4, rmax=3.0, evita=None):
    """Verrugas del sapo: bultitos redondos de la propia piedra, con su luz, su sombra y sombra de contacto."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=6))
    puestos = []
    for _ in range(n * 10):
        if len(puestos) >= n: break
        k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
        if evita is not None and evita[int(y), int(x)]: continue
        r = rmin + (rmax - rmin) * rnd.random() ** 1.6
        if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 2.2) ** 2 for a, b, c in puestos): continue
        puestos.append((x, y, r))
    for (x, y, r) in puestos:
        v = C.elipse(x, y, r * 1.15, r)
        C.oscurece(C.elipse(x + 1, y + 1.2, r * 1.2, r) & ~v & m, 0.78)
        I = C.I_esfera(x - r * 0.2, y - r * 0.2, r * 1.3, r * 1.2, spec=0.15) * 0.55 + C.rgb[int(y), int(x)].mean() / 255 * 0.5
        C.pieza(v & m, C.color(np.clip(I, 0, 1), ramp, dither=0.15))
    return puestos


def dedo(C, a, b, r, ramp, perfil, f=1.0):
    """Dedo de sapo: cilindro que se afina y acaba en una almohadilla redonda."""
    C.pieza(C.capsula(a, b, r, r * 0.8), C.color(np.clip(C.I_cil(a, b, r, spec=0.2) * f, 0, 1), ramp), perfil=perfil)
    C.pieza(C.elipse(b[0], b[1], r * 1.05, r * 0.85), C.color(np.clip(C.I_esfera(b[0] - 0.4, b[1] - 0.5, r * 1.05, r * 0.85, spec=0.3) * f, 0, 1), ramp, dither=0), perfil=perfil)


def sapo(material):
    C = Comp(128, 112); rnd = random.Random({"roca": 30, "gel": 37, "brasas": 43}[material])
    brasas = material == "brasas"
    P, PC = (CARB, CARB_C) if brasas else (ROCA, ROCA_C)
    PF = P[-1]
    # ---- patas traseras dobladas a los lados: muslo gordo y pie largo en el suelo, con los dedos hacia fuera
    for d in (-1, 1):
        x0 = CX + d * 46
        mm, I = union_I(C, [(x0, 86, 13, 15), (x0 + d * 3, 98, 12, 7)], spec=0.2, mezcla=0.4)
        C.pieza(mm, C.color(np.clip(I * 0.85, 0, 1), P), perfil=PF)
        pie = C.elipse(x0 + d * 4, 103, 8.5, 3.6)
        C.pieza(pie, C.color(np.clip(C.I_esfera(x0 + d * 4 - 1, 102, 8.5, 3.6, spec=0.2) * 0.85, 0, 1), P), perfil=PF)
        for k, (dx, dy) in enumerate([(7, 3.2), (11, 1.4), (13, -1.4)]):
            a = (x0 + d * 6, 103); b = (x0 + d * (6 + dx), 103 + dy)
            dedo(C, a, b, 1.8, P, PF, 0.9)
    # ---- brazos: el de arriba nace tapado por el cuerpo
    for d in (-1, 1):
        a, b = (CX + d * 36, 70), (CX + d * 37, 100)
        C.pieza(C.capsula(a, b, 6.4, 5), C.color(np.clip(C.I_cil(a, b, 6.4, spec=0.25) * 0.95, 0, 1), P), perfil=PF)
    # ---- el cuerpo: una bola enorme, lisa, redonda; la cabeza es la parte de arriba de la misma bola y
    #      las torretas de los ojos salen de ella (no van pegadas encima)
    masas = [(CX, 68, 46, 36), (CX, 44, 34, 18), (CX - 26, 54, 14, 12), (CX + 26, 54, 14, 12)]
    masas += [(x, y, 11.5, 10) for x, y in OJOS]
    cu_m, cu_I = union_I(C, masas, spec=0.25, mezcla=0.42)
    cu_m &= C.yy < 104 - 1.2 * np.cos((C.xx - CX) / 14)
    cu_m = ndimage.gaussian_filter(cu_m.astype(float), 1.2) > 0.5
    cu_I = np.clip((cu_I * 0.45 + C.I_esfera(CX - 4, 64, 50, 42, spec=0.3, brillo=10) * 0.6) * 0.86, 0, 1)
    C.pieza(cu_m, C.color(cu_I, P, dither=0.35), perfil=PF)
    C.cuerpo_m = cu_m
    # ---- el buche: la papada inflada, de piedra más clara que se funde con la del cuerpo, con pliegues
    bx, by, brx, bry = CX, 82, 31, 20
    dn = np.sqrt(((C.xx - bx) / brx) ** 2 + ((C.yy - by) / bry) ** 2)
    bu = (dn < 1) & cu_m
    bI = np.clip(C.I_esfera(bx - 5, by - 7, brx + 2, bry + 5, spec=0.3, brillo=10) * 0.95, 0, 1)
    bcol = C.color(bI, PC, dither=0.3).astype(float)
    f = np.clip((1 - dn) / 0.18, 0, 1)[..., None] * bu[..., None]
    C.rgb[:] = (C.rgb * (1 - f) + bcol * f).astype(np.uint8)
    C.buche = (bu, bx, by, brx, bry)
    for k, (yy, x0, x1) in enumerate([(66, -0.55, 0.5), (71.5, -0.8, 0.72), (78.5, -0.9, 0.95), (87, -0.85, 0.8), (94, -0.5, 0.62)]):
        pts = []
        for t in np.linspace(x0, x1, 8):
            pts.append((bx + t * brx, yy + 3.2 * (1 - t * t) + 0.7 * math.sin(t * 4 + k * 1.7)))
        som = np.zeros((C.h, C.w), bool); luz = np.zeros((C.h, C.w), bool)
        n = len(pts) - 1
        for kk, (p, q) in enumerate(zip(pts, pts[1:])):
            w = 0.35 + 0.6 * math.sin((kk + 0.5) / n * math.pi)
            som |= C.capsula(p, q, w); luz |= C.capsula((p[0], p[1] + 1.5), (q[0], q[1] + 1.5), w * 0.8)
        C.oscurece(som & bu, 0.74); C.tinte(luz & bu & ~som, PC[0], 0.4)
    # ---- textura de la piedra: poros, verrugas, grietas (no en el buche, que está tenso y liso)
    piel = cu_m & ~C.elipse(bx, by, brx + 1, bry + 1)
    zona_ojos = np.zeros((C.h, C.w), bool)
    for x, y in OJOS: zona_ojos |= C.elipse(x, y + 1, 10, 8.5)
    zona_boca = (np.abs(C.yy - 60) < 5) & (np.abs(C.xx - CX) < 44)
    if not brasas: hoyos(C, piel & ~zona_ojos & ~zona_boca, rnd, 16, P, 1.0, 2.2)
    C.piel = piel & ~zona_ojos
    verrugas(C, piel, rnd, 16, P, 1.8, 3.2, evita=zona_ojos | zona_boca | C.elipse(bx, by, brx + 4, bry + 4))
    for pts in [[(16, 66), (20, 72), (18, 79)], [(104, 46), (108, 52), (106, 58)], [(56, 24), (60, 28), (59, 31)]]:
        grieta(C, curva(pts, 4, cerrada=False), piel, P)
    # ---- boca ancha y satisfecha: comisuras hacia arriba, labio de abajo cogiendo la luz
    pts = curva([(21, 53), (30, 58.5), (46, 61.5), (64, 62.4), (82, 61.5), (98, 58.5), (107, 53)], 6, cerrada=False)
    surco = np.zeros((C.h, C.w), bool); lab = np.zeros((C.h, C.w), bool); som = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]):
        surco |= C.capsula(p, q, 0.9)
        lab |= C.capsula((p[0], p[1] + 1.8), (q[0], q[1] + 1.8), 0.8)
        som |= C.capsula((p[0], p[1] - 1.8), (q[0], q[1] - 1.8), 1.0)
    C.oscurece(som & cu_m & ~surco, 0.86)
    C.tinte(lab & cu_m & ~surco, PC[1] if not brasas else P[2], 0.55)
    C.rgb[surco & cu_m] = rgb(P[-1])
    C.boca = surco & cu_m
    for d in (-1, 1):                                                         # hoyuelo de la comisura, de satisfecho
        hx = CX + d * 44
        pl = C.poly(curva([(hx - 2.2 * d, 49), (hx + 1.2 * d, 52), (hx + 0.6 * d, 56), (hx - 1.2 * d, 54)], 5))
        C.oscurece(pl & cu_m, 0.72)
        C.tinte(C.elipse(hx + 2.4 * d, 52, 1.4, 2.4) & cu_m, P[1], 0.45)
    # ---- orificios de la nariz
    for d in (-1, 1):
        x = CX + d * 7
        h = C.elipse(x, 48, 2.0, 1.3, rot=-0.35 * d)
        C.oscurece(h, 0.55); C.oscurece(C.elipse(x - 0.3, 47.6, 1.2, 0.8, rot=-0.35 * d), 0.6)
        C.tinte(C.elipse(x + 0.4, 49.4, 2.0, 1.0, rot=-0.35 * d) & ~h, P[1], 0.5)
    # ---- los ojos en sus torretas: cuenca honda, globo dorado con la pupila tumbada, brillo y párpado pesado
    for k, (x, y) in enumerate(OJOS):
        C.oscurece(C.elipse(x + 0.5, y + 1.5, 8.6, 7) & cu_m, 0.6)
        gx, gy = x, y + 1.6
        glo = C.elipse(gx, gy, 6.6, 5.4)
        di = np.sqrt(((C.xx - gx + 0.6) / 6.6) ** 2 + ((C.yy - gy + 0.4) / 5.4) ** 2)
        col = np.zeros((C.h, C.w, 3), np.uint8)
        for kk, c in enumerate(IRIS): col[di >= kk / len(IRIS)] = rgb(c)
        C.pieza(glo, col)
        for a in range(0, 360, 40):                                          # vetas del iris, de sapo
            ca, sa = math.cos(math.radians(a + k * 20)), math.sin(math.radians(a + k * 20))
            C.trazo([(gx + ca * 3.4, gy + sa * 2.8), (gx + ca * 5.4, gy + sa * 4.4)], IRIS[3], solo=glo)
        C.pieza(C.elipse(gx, gy + 0.6, 3.8, 1.5), plano_color(C, "#100a04"))
        C.px([(gx - 3, gy - 1), (gx - 2, gy - 1)], "#fffbe8")
        # párpado de arriba: losa gruesa y caída (está a gusto consigo mismo); su canto en luz y debajo, sombra
        sup = C.poly(curva([(x - 9, y + 1), (x - 6, y - 6), (x + 2, y - 8), (x + 9, y - 4), (x + 9, y + 1.2), (x + 2, y - 0.6), (x - 5, y + 0.4)], 6))
        I = C.I_esfera(x - 2, y - 6, 11, 8, spec=0.3)
        C.pieza(sup, C.color(np.clip(I * 0.9, 0, 1), P, dither=0.2), perfil=P[-2])
        canto = sup & ~ndimage.shift(sup, (-1.5, 0), order=0)
        C.tinte(canto & (C.xx < x + 6), P[1], 0.6)
        C.oscurece(glo & ~sup & ndimage.shift(sup, (2, 0), order=0), 0.6)
        inf = C.poly(curva([(x - 7, gy + 2.6), (x, gy + 5.6), (x + 7.4, gy + 2.6), (x + 6, gy + 6.4), (x, gy + 8), (x - 6, gy + 6)], 6))
        C.pieza(inf & ~glo | (inf & glo & (C.yy > gy + 4.2)), C.color(C.I_esfera(x - 1, gy + 4, 9, 4, spec=0.2) * 0.85, P, dither=0.2), perfil=P[-2])
    # ---- musgo en la coronilla, entre las torretas, y algo en un hombro
    if material == "roca":
        for (mx, my, n, sx) in [(CX, 29, 24, 8)]:
            for k in range(n):
                x = mx + rnd.uniform(-sx, sx); y = my + abs(x - mx) * 0.12 + rnd.uniform(-1, 1.5)
                mechon(C, x, y, -math.pi / 2 + rnd.uniform(-0.8, 0.8), rnd.uniform(2.6, 4.6), 1.9, MUSGO, MUSGO[6])
    # ---- manos apoyadas delante: palma y cuatro dedos cortos que vienen hacia ti, con almohadillas
    for d in (-1, 1):
        hx, hy = CX + d * 36, 99.5
        C.pieza(C.elipse(hx, hy, 7, 4.2), C.color(C.I_esfera(hx - 1, hy - 1.6, 7, 4.2, spec=0.25), P), perfil=PF)
        for k, dx in enumerate((-7.2, -2.6, 2.2, 6.8)):
            a = (hx + dx * 0.45, hy + 0.5); b = (hx + dx, hy + 6.2 - abs(dx) * 0.2)
            dedo(C, a, b, 1.75, P, PF)
            C.px([(b[0] - 0.6, b[1] - 0.6)], P[1])
    # ---- guijarros y polvo a sus pies
    for x, y, r in [(5, 106, 2.6), (122, 105, 3), (12, 109, 1.8), (116, 109, 2)]:
        C.pieza(C.elipse(x, y, r * 1.3, r), C.color(C.I_esfera(x - 0.8, y - 0.8, r * 1.3, r, spec=0.3), P, dither=0.1), perfil=PF)
    return C


def baba(C, x, y, largo, ancho, rnd, gota=True):
    """Un chorreón de baba: lengua brillante que baja pegada a la superficie y acaba en una gota gorda."""
    pts = [(x - ancho, y - 1), (x - ancho * 0.8, y + largo * 0.5), (x - ancho * 0.5, y + largo), (x + ancho * 0.5, y + largo),
           (x + ancho * 0.7, y + largo * 0.45), (x + ancho, y - 1)]
    m = C.poly(curva(pts, 5))
    if gota:
        gy = y + largo + ancho * 0.4
        m |= C.elipse(x, gy, ancho * 1.25, ancho * 1.15)
    I = C.I_cil_v(x - 0.4, ancho * 1.3, spec=0.9, brillo=12) * 0.7 + 0.2
    if gota: I = np.where(C.elipse(x, gy, ancho * 1.25, ancho * 1.15), C.I_esfera(x - 0.5, gy - 0.6, ancho * 1.3, ancho * 1.2, spec=1.0, brillo=12), I)
    C.pieza(m, C.color(np.clip(I, 0, 1), GEL, dither=0.15), perfil=GEL[8])
    C.px([(x - ancho * 0.4, y + 1)], "#ffffff")
    if gota: C.px([(x - ancho * 0.45, gy - ancho * 0.4)], "#ffffff")
    return m


def manto_baba(C, m, rnd, goteos, evita):
    """Baba que cubre lo alto del sapo y resbala: una lámina pegada a la piedra con el borde de abajo ondulado
    y chorreones de distinto largo, cada uno acabado en gota. Brilla mucho arriba a la izquierda."""
    cols = m.any(0); top = np.where(cols, m.argmax(0), C.h)
    x = np.arange(C.w)
    d = 5 + 1.6 * np.sin(x * 0.33) + 1.0 * np.sin(x * 0.71 + 1)
    for (gx, L, w) in goteos: d = d + L * np.exp(-((x - gx) / w) ** 2)
    hoja = m & (C.yy < (top + d)[None, :]) & (C.yy >= top[None, :]) & ~evita
    # gotas en la punta de los chorreones largos
    for (gx, L, w) in goteos:
        if L > 6:
            gy = top[int(gx)] + 5 + L + 0.5
            hoja |= C.elipse(gx, gy, w * 0.9 + 0.6, w * 0.9) & ~evita
    cy = C.yy - np.where(cols, top, 0)[None, :]
    I = C.I_esfera(CX - 10, 52, 54, 50, spec=1.0, brillo=16) * 0.8 + 0.12
    C.pieza(hoja, C.color(np.clip(I, 0, 1), GEL, dither=0.25), perfil=GEL[8])
    # reflejos largos de la baba
    for (x0, x1) in [(26, 36), (44, 52), (74, 80)]:
        for xx_ in range(x0, x1):
            y = top[xx_] + 2
            if hoja[y, xx_]: C.px([(xx_, y)], "#ffffff" if (xx_ - x0) % 5 else GEL[1])
    return hoja


def babeo(C, x, y, L, w):
    """Babas que cuelgan de las comisuras: hilo gordo que se estira y gota abajo."""
    m = C.capsula((x, y), (x + 0.6, y + L), w, w * 0.6) | C.elipse(x + 0.6, y + L + w * 0.6, w * 1.3, w * 1.2)
    I = np.where(C.elipse(x + 0.6, y + L + w * 0.6, w * 1.3, w * 1.2), C.I_esfera(x, y + L, w * 1.4, w * 1.3, spec=1.0, brillo=12),
                 C.I_cil((x, y), (x + 0.6, y + L), w, spec=0.9) * 0.8 + 0.15)
    C.pieza(m, C.color(np.clip(I, 0, 1), GEL, dither=0.1), perfil=GEL[8])
    C.px([(x - w * 0.4, y + L + w * 0.1)], "#ffffff")


def corona(C, x, y, ancho, rnd):
    """Corona de oro algo ladeada: aro con grosor, cinco puntas curvas rematadas en bolitas y rubíes engastados."""
    inc = -0.06
    aro = C.poly(curva([(x - ancho, y + 4 + ancho * inc), (x - ancho * 0.5, y + 5.4), (x + ancho * 0.5, y + 5.4 - ancho * inc), (x + ancho, y + 4 - ancho * inc),
                        (x + ancho, y - 1 - ancho * inc), (x, y - 0.6), (x - ancho, y - 1 + ancho * inc)], 6))
    puntas = np.zeros((C.h, C.w), bool); bolas = []
    for k, t in enumerate(np.linspace(-0.8, 0.8, 5)):
        px_ = x + t * ancho; base = y - 0.5 - t * ancho * inc; alto = 9 if k == 2 else (7.4 if k in (1, 3) else 6)
        pu = C.poly(curva([(px_ - 3.8, base + 1), (px_ - 1.8, base - alto * 0.45), (px_, base - alto), (px_ + 1.8, base - alto * 0.45), (px_ + 3.8, base + 1)], 5))
        puntas |= pu; bolas.append((px_, base - alto - 0.6))
    C.pieza(puntas, C.color(np.clip(C.I_borde(puntas, spec=0.6) * 0.7 + C.I_esfera(x - 4, y - 8, ancho + 4, 12, spec=0.5) * 0.4, 0, 1), ORO, dither=0.15), perfil=ORO[8])
    C.pieza(aro, C.color(C.I_cil_h(y + 2.2, 4.2, spec=0.9, brillo=14), ORO, dither=0.1), perfil=ORO[8])
    for (bx, by) in bolas:
        C.pieza(C.elipse(bx, by, 1.7, 1.6), C.color(C.I_esfera(bx - 0.5, by - 0.5, 1.7, 1.6, spec=0.9), ORO, dither=0), perfil=ORO[8])
    for k, t in enumerate((-0.55, 0, 0.55)):
        gx, gy = x + t * ancho, y + 2.3 - t * ancho * inc
        r = 1.9 if k == 1 else 1.5
        e = C.elipse(gx, gy, r * 1.1, r)
        C.pieza(e, C.color(C.I_esfera(gx - 0.5, gy - 0.5, r * 1.1, r, spec=0.9), RUBI, dither=0), perfil=RUBI[4])
        C.px([(gx - r * 0.4, gy - r * 0.4)], "#ffffff")
    # puntitos del aro: el borde de abajo en sombra con su canto
    C.trazo([(x - ancho + 1, y + 4.6), (x, y + 5.2), (x + ancho - 1, y + 4.6)], ORO[6], solo=aro)
    return aro | puntas


def base_sapo(material):
    C = sapo(material)
    rnd = random.Random(7)
    if material == "gel":
        cuerpo = (C.dueno >= 0) & (C.dueno < 10 ** 6)
        matiz(C, cuerpo, "#22401a", "#eeffbc", 0.6, 0.42)
        ojos = np.zeros((C.h, C.w), bool)
        for x, y in OJOS: ojos |= C.elipse(x, y + 1.6, 7.6, 6.4)
        cu = C.cuerpo_m
        manto_baba(C, cu, rnd, [(22, 10, 2.2), (31, 6, 1.8), (56, 4, 2), (64, 8, 2.2), (98, 12, 2.4), (106, 5, 1.8), (76, 3, 2)], ojos)
        for (x, y, L, w) in [(23, 55, 9, 1.6), (105, 55, 6, 1.4), (60, 63.5, 4, 1.2), (42, 62, 7, 1.4), (85, 62, 10, 1.6)]:
            babeo(C, x, y, L, w)
        charco = C.poly(curva([(24, 106), (36, 104.6), (50, 105.4), (66, 104.2), (82, 105), (96, 104.4), (104, 106.4), (98, 109.4), (80, 110.2), (62, 109.4), (44, 110.6), (30, 109.4)], 6))
        I = C._I(np.zeros_like(C.xx) - 0.2, np.zeros_like(C.xx) - 0.6, np.ones_like(C.xx), spec=0.6, brillo=8) * 0.6
        I = I * (1 - 0.3 * np.clip((C.yy - 104) / 6, 0, 1))
        C.pieza(charco & (C.dueno < 0), C.color(np.clip(I, 0, 1), GEL, dither=0.3), perfil=GEL[8])
        for x in (40, 41, 84): C.px([(x, 106)], GEL[0])
        corona(C, CX, 25, 17, rnd)
    elif material == "brasas":
        cu = C.cuerpo_m
        bu, bx, by, brx, bry = C.buche
        # carbón: caras planas que cogen la luz cada una a su manera, con la arista de arriba brillante
        sem = []
        ys, xs = np.where(cu)
        for _ in range(600):
            k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
            if all((x - a) ** 2 + (y - b) ** 2 > 7.5 ** 2 for a, b in sem): sem.append((x, y))
        S = np.array(sem)
        dd = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
        cel = np.argmin(dd, axis=2); ds = np.sort(dd, axis=2)
        fac = np.array([rnd.uniform(0.78, 1.22) for _ in sem])
        zona = C.piel & ~bu
        C.rgb[zona] = np.clip(C.rgb[zona] * fac[cel[zona]][:, None], 0, 255).astype(np.uint8)
        arista = zona & ((ds[..., 1] - ds[..., 0]) < 1.1)
        luz_arr = C.I_esfera(CX - 6, 60, 54, 46) > 0.55
        C.tinte(arista & luz_arr, CARB[0], 0.5); C.oscurece(arista & ~luz_arr, 0.8)
        for k, (x, y) in enumerate(sem):                                         # destellos en las caras que miran a la luz
            if fac[k] > 1.1 and zona[int(y), int(x)] and luz_arr[int(y), int(x)]:
                C.px([(x - 2, y - 1), (x - 1, y - 1)], CARB[0])
        # el buche al rojo: brasa viva por dentro, cubierta de placas de costra que se agrietan
        dn = np.sqrt(((C.xx - bx) / brx) ** 2 + ((C.yy - by) / bry) ** 2)
        calor = np.clip(C.I_esfera(bx - 3, by - 3, brx + 2, bry + 4) * 0.7 + (1 - dn) * 0.5, 0, 1)
        idx = np.clip(((1 - calor) * (len(FUEGO) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.7).astype(int), 0, len(FUEGO) - 1)
        brasa = np.array([rgb(c) for c in FUEGO])[idx]
        sem2 = []
        ys, xs = np.where(bu)
        for _ in range(400):
            k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
            if all((x - a) ** 2 / 1.8 + (y - b) ** 2 > 6.4 ** 2 for a, b in sem2): sem2.append((x, y))
        S2 = np.array(sem2)
        d2 = np.sqrt((C.xx[..., None] - S2[:, 0]) ** 2 / 1.8 + (C.yy[..., None] - S2[:, 1]) ** 2)
        s2 = np.sort(d2, axis=2); gap = s2[..., 1] - s2[..., 0]
        hueco = bu & ((gap < 0.9 + 1.1 * (1 - dn)) | (dn < 0.3))                # en el centro, más brasa al aire
        costra = bu & ~hueco
        base = C.rgb.astype(float)
        C.rgb[hueco] = brasa[hueco]
        # la costra: carbón calentado, más rojo cuanto más cerca de la brasa, con el canto encendido
        cerca = np.clip(1 - (gap - 1.5) / 3.5, 0, 1)
        rojo = np.array(rgb("#8a2412"), float)
        mix = (0.35 + 0.45 * cerca)[..., None]
        cel2 = np.argmin(d2, axis=2)
        Ip = np.zeros((C.h, C.w))
        for k, (x, y) in enumerate(sem2):                                        # cada placa abombada, con su luz
            e = costra & (cel2 == k)
            Ip[e] = C.I_esfera(x - 1, y - 1.5, 7, 5.5)[e]
        sh = (0.55 + 0.6 * Ip)[..., None]
        C.rgb[costra] = np.clip((base[costra] * 0.8 * (1 - mix[costra]) + rojo * mix[costra]) * sh[costra], 0, 255).astype(np.uint8)
        canto = costra & ndimage.binary_dilation(hueco) & ~ndimage.shift(hueco, (1, 1), order=0)
        C.rgb[canto] = rgb(FUEGO[3])
        # resplandor: la brasa del buche tiñe la piedra de alrededor, los brazos y las manos
        dist = ndimage.distance_transform_edt(~bu)
        halo = (C.dueno >= 0) & (C.dueno < 10 ** 6) & ~bu & (dist < 9)
        f = (np.clip(1 - dist / 9, 0, 1) * 0.5)[halo][:, None]
        C.rgb[halo] = (C.rgb[halo] * (1 - f) + np.array(rgb("#d8501a")) * f).astype(np.uint8)
        # grietas de fuego por el cuerpo: núcleo amarillo, borde naranja y la piedra enrojecida alrededor
        trazos = [[(20, 62), (24, 68), (22, 74), (27, 80)], [(24, 68), (31, 70)], [(104, 44), (100, 50), (103, 57), (99, 64)],
                  [(100, 50), (93, 51)], [(50, 20), (55, 25), (54, 30)], [(30, 30), (27, 35), (29, 40)],
                  [(14, 84), (19, 90)], [(108, 76), (112, 82)], [(36, 44), (31, 48)]]
        br = np.zeros((C.h, C.w), bool)
        for pts in trazos:
            pp = curva(pts, 4, cerrada=False)
            n = len(pp) - 1
            for k, (a, b) in enumerate(zip(pp, pp[1:])):
                br |= C.capsula(a, b, 0.55 + 0.5 * math.sin((k + 0.5) / n * math.pi))
        br &= cu & ~bu
        dd = ndimage.distance_transform_edt(~br); halo = cu & (dd < 5) & ~br & ~bu
        f = (np.clip(1 - dd / 5, 0, 1) * 0.55)[halo][:, None]
        C.rgb[halo] = (C.rgb[halo] * (1 - f) + np.array(rgb("#c8401a")) * f).astype(np.uint8)
        C.rgb[br] = rgb(FUEGO[3]); C.rgb[br & ndimage.binary_erosion(br)] = rgb(FUEGO[1])
        # la boca brilla por dentro
        C.rgb[C.boca] = rgb(FUEGO[5]); C.rgb[C.boca & (np.abs(C.xx - CX) < 26)] = rgb(FUEGO[3])
        # ascuas que suben
        for (x, y, c) in [(30, 16, 1), (40, 8, 3), (86, 12, 2), (98, 20, 0), (60, 4, 4), (74, 10, 1)]:
            C.px([(x, y)], FUEGO[c]); C.px([(x + 1, y + 1)], FUEGO[min(6, c + 2)])
    return C


GUIONES = {"C30": lambda: base_sapo("roca"), "V_SAPO_GEL": lambda: base_sapo("gel"), "V_SAPO_BRASAS": lambda: base_sapo("brasas")}
