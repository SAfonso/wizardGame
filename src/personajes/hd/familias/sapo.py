# Familia del sapo (C30 sapo de roca y sus variantes V_SAPO_GEL, rey sapo baboso, y V_SAPO_BRASAS, sapo de brasas).
# Un sapo de piedra sentado de frente, muy hinchado y redondo, con los ojos en dos torretas, la boca ancha y
# satisfecha y el buche inflado de orgullo. La pista de la lección de tipos es SU FORMA: presume de ser redondo y
# perfecto, así que la silueta tiene que ser una bola enorme y lisa por fuera.
# V_SAPO_GEL: la misma piedra con matiz verde en sombras y reflejos, baba verde translúcida que chorrea y una corona.
# V_SAPO_BRASAS: la misma piedra parda, requemada, con grietas de brasa que se ramifican desde el buche al rojo.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, plano_color, mechon, MUSGO, grieta as grieta_v

ROCA = tonos(["#ddd4c0", "#bab09a", "#968c78", "#766c5c", "#585042", "#3e382e", "#28241e"], 11)
ROCA_C = tonos(["#f0e8d4", "#dad0b8", "#beb29a", "#a0947c", "#80755f", "#5e5544", "#403a2e"], 10)   # buche, piedra más clara
LIQ = tonos(["#e8eaa8", "#c2c874", "#959c4c", "#6a7034", "#444822"], 6)                                # liquen gris verdoso
GEL = tonos(["#f0ffc8", "#c8f080", "#98d852", "#6cb436", "#468a26", "#2a5e1a", "#163a10"], 9)
ORO = tonos(["#fff8c8", "#ffe066", "#f0b424", "#c48412", "#86520c", "#4a2a06"], 9)
RUBI = ["#ffd0c8", "#ff6a5a", "#cc2a2a", "#7a1020", "#3a0610"]
IRIS = ["#fff0a0", "#f2c840", "#c88a1c", "#7a4a0c"]
FUEGO = ["#fffbe0", "#ffe27a", "#ffb43c", "#f27a22", "#d84a18", "#a82a14", "#6e1810"]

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


def relieve(C, semilla, sigma=3.2, k=1.3):
    """Factor de luz de una superficie de piedra abollada (bultos suaves y caras): >1 donde mira a la luz."""
    rs = np.random.RandomState(semilla)
    h = ndimage.gaussian_filter(rs.rand(C.h, C.w), sigma)
    h = (h - h.mean()) / (h.std() + 1e-9)
    gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.7))
    I = C._I(-gx * k, -gy * k, np.ones_like(gx))
    I0 = C._I(np.zeros_like(gx), np.zeros_like(gx), np.ones_like(gx))
    return I / I0


def con_relieve(I, F, f=0.55):
    return np.clip(I * (1 + (F - 1) * f), 0, 1)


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
        labio = C.elipse(x - 0.7, y - 0.9, r * 1.25, r) & m & ~h                         # labio claro arriba a la izquierda
        C.tinte(labio, ramp[1], 0.55)
        fondo = C.elipse(x + 0.3, y + 0.3, r * 0.8, r * 0.65) & h
        C.oscurece(h, 0.7); C.oscurece(fondo, 0.72)
        pared = h & ~C.elipse(x - 0.8, y - 0.8, r * 1.25, r)                               # la pared de abajo a la derecha coge luz
        C.tinte(pared, ramp[3], 0.6)
    return puestos


def verrugas(C, m, rnd, n, ramp, rmin=1.4, rmax=3.0, evita=None):
    """Verrugas: bultos de la propia roca, esferas con brillo arriba a la izquierda, sombra abajo a la derecha
    y sombra de contacto sobre la piel."""
    ys, xs = np.where(ndimage.binary_erosion(m, iterations=5))
    puestos = []
    for _ in range(n * 12):
        if len(puestos) >= n: break
        k = rnd.randrange(len(xs)); x, y = xs[k] + 0.5, ys[k] + 0.5
        if evita is not None and evita[int(y), int(x)]: continue
        r = rmin + (rmax - rmin) * rnd.random() ** 1.4
        if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 2.6) ** 2 for a, b, c in puestos): continue
        puestos.append((x, y, r))
    for (x, y, r) in puestos:
        loc = C.rgb[int(y), int(x)].mean() / 255                                         # la verruga sigue la luz del sitio
        v = C.elipse(x, y, r * 1.15, r)
        I = C.I_esfera(x - r * 0.45, y - r * 0.5, r * 1.35, r * 1.25, spec=0.3, brillo=8)
        I = np.clip(I * (0.55 + 0.8 * loc) + 0.08, 0, 1)
        C.pieza(v & m, C.color(I, ramp, dither=0.1))
        C.oscurece(v & m & ~C.elipse(x - 0.8, y - 0.8, r * 1.15, r), 0.85)
        C.px([(x - r * 0.45, y - r * 0.5)], ramp[0] if loc > 0.45 else ramp[2])
    return puestos


def liquen(C, m, x, y, r, rnd):
    """Mancha de liquen: costra lobulada pegada a la piedra (la tiñe, no la tapa), con el canto de abajo a la
    derecha en sombra, el de arriba claro y unas copitas con su labio."""
    lob = [(x + rnd.uniform(-r, r) * 0.8, y + rnd.uniform(-r, r) * 0.55, rnd.uniform(1.0, 1.8)) for _ in range(int(4 + r * 1.8))]
    lob.append((x, y, r * 0.5))
    mm = np.zeros((C.h, C.w), bool)
    for a, b, rr in lob: mm |= C.elipse(a, b, rr * 1.25, rr)
    mm &= m
    if not mm.any(): return
    C.tinte(mm, LIQ[2], 0.5)
    C.tinte(mm & ~ndimage.shift(mm, (1, 1), order=0), LIQ[1], 0.35)
    C.oscurece(ndimage.shift(mm, (1, 1), order=0) & ~mm & m, 0.8)
    for a, b, rr in lob[:4]:
        if mm[int(b), int(a)]:
            C.px([(a, b)], LIQ[4]); C.px([(a - 1, b - 1)], LIQ[2])


def dedo(C, a, b, r0, r1, ramp, perfil, F, f=1.0):
    """Dedo de sapo con grosor: una pieza cilíndrica con el nudillo marcado y la yema gorda y redonda apoyada."""
    m = C.capsula(a, b, r0, r1)
    I = np.clip(C.I_cil(a, b, r0, spec=0.2) * f, 0, 1)
    kx, ky = a[0] + (b[0] - a[0]) * 0.4, a[1] + (b[1] - a[1]) * 0.4                     # nudillo: bulto dentro del dedo
    nud = C.elipse(kx, ky, r0 * 1.1, r0 * 1.0)
    I = np.where(nud, np.maximum(I, C.I_esfera(kx - 0.5, ky - 0.6, r0 * 1.3, r0 * 1.2, spec=0.25) * f), I)
    pr = r1 * 1.25
    yema = C.elipse(b[0], b[1], pr * 1.05, pr * 0.92)
    I = np.where(yema, C.I_esfera(b[0] - 0.6, b[1] - 0.9, pr * 1.25, pr * 1.05, spec=0.3) * f, I)
    C.pieza(m | yema, C.color(con_relieve(I, F, 0.2), ramp, dither=0.1), perfil=perfil)
    # el pliegue entre el dedo y la yema
    C.oscurece(yema & ~C.elipse(b[0] - 0.3, b[1] + 0.5, pr * 1.05, pr * 0.92) & m, 0.82)
    C.px([(b[0] - pr * 0.45, b[1] - pr * 0.3)], ramp[1])
    return m | yema


def sapo(material, suelo=None):
    C = Comp(128, 112); rnd = random.Random({"roca": 30, "gel": 37, "brasas": 43}[material])
    P, PC = ROCA, ROCA_C
    PF = P[-1]
    F = relieve(C, {"roca": 3, "gel": 4, "brasas": 5}[material])
    C.suelo = (CX, 107, 64, 5.5)
    if suelo: suelo(C)
    C.n_suelo = len(C.piezas)
    C.patas = []
    # ---- patas traseras dobladas a los lados: muslo de roca y pie largo en el suelo con cuatro dedos abiertos
    for d in (-1, 1):
        x0 = CX + d * 42
        mm, I = union_I(C, [(x0, 86, 13, 15), (x0 + d * 3, 97, 12, 7.5)], spec=0.2, mezcla=0.4)
        I = con_relieve(np.clip(I * 0.85, 0, 1), F, 0.7)
        C.pieza(mm, C.color(I, P, dither=0.2), perfil=PF)
        hoyos(C, mm & (C.yy < 98), rnd, 3, P, 0.8, 1.6)
        C.patas.append(mm)
        pie = C.poly(curva([(x0 - d * 2, 101), (x0 + d * 4, 99.5), (x0 + d * 10, 100.5), (x0 + d * 12, 103.5), (x0 + d * 5, 106), (x0 - d * 2, 105.4)], 5))
        C.pieza(pie, C.color(con_relieve(np.clip(C.I_esfera(x0 + d * 2 - 1.5, 101, 10, 4.5, spec=0.2) * 0.85, 0, 1), F, 0.5), P, dither=0.15), perfil=PF)
        C.patas.append(pie)
        ox, oy = x0 + d * 7, 103
        for (dx, dy, r0) in [(8.6, -4.4, 2.2), (9.4, 0.6, 2.4), (6.2, 5.4, 2.3)]:     # tres dedos largos bien separados
            C.patas.append(dedo(C, (ox, oy + dy * 0.2), (ox + d * dx, oy + dy), r0, r0 * 0.82, P, PF, F, 0.9))
    # ---- el cuerpo: una bola enorme, lisa, redonda; la cabeza es la parte de arriba de la misma bola y
    #      las torretas de los ojos salen de ella (no van pegadas encima)
    masas = [(CX, 68, 46, 36), (CX, 44, 34, 18), (CX - 26, 54, 14, 12), (CX + 26, 54, 14, 12)]
    masas += [(x, y, 11.5, 10) for x, y in OJOS]
    cu_m, cu_I = union_I(C, masas, spec=0.25, mezcla=0.42)
    cu_m &= C.yy < 104 - 1.2 * np.cos((C.xx - CX) / 14)
    cu_m = ndimage.gaussian_filter(cu_m.astype(float), 1.2) > 0.5
    cu_I = np.clip((cu_I * 0.45 + C.I_esfera(CX - 4, 64, 50, 42, spec=0.3, brillo=10) * 0.6) * 0.86, 0, 1)
    cu_I = con_relieve(cu_I, F, 0.6)
    C.pieza(cu_m, C.color(cu_I, P, dither=0.25), perfil=PF)
    C.cuerpo_m = cu_m
    # ---- el buche: piedra más clara y tensa que se funde con la del cuerpo; sigue siendo roca abollada
    bx, by, brx, bry = CX, 82, 31, 20
    dn = np.sqrt(((C.xx - bx) / brx) ** 2 + ((C.yy - by) / bry) ** 2)
    bu = (dn < 1) & cu_m
    bI = np.clip(C.I_esfera(bx - 5, by - 7, brx + 2, bry + 5, spec=0.3, brillo=10) * 0.95, 0, 1)
    bI = con_relieve(bI, F, 0.5)
    bcol = C.color(bI, PC, dither=0.2).astype(float)
    f = np.clip((1 - dn) / 0.18, 0, 1)[..., None] * bu[..., None]
    C.rgb[:] = (C.rgb * (1 - f) + bcol * f).astype(np.uint8)
    C.buche = (bu, bx, by, brx, bry)
    # ---- textura de la piedra: poros con labio claro, grietas que se afinan, verrugas en cabeza y hombros
    zona_ojos = np.zeros((C.h, C.w), bool)
    for x, y in OJOS: zona_ojos |= C.elipse(x, y + 1, 10, 8.5)
    zona_boca = (np.abs(C.yy - 58) < 6) & (np.abs(C.xx - CX) < 46)
    piel = cu_m & ~C.elipse(bx, by, brx + 1, bry + 1)
    hoyos(C, piel & ~zona_ojos & ~zona_boca, rnd, 10, P, 1.1, 2.0)
    hoyos(C, bu & (dn < 0.88), rnd, 10, PC, 1.2, 2.3)
    C.piel = piel & ~zona_ojos
    C.zona_ojos = zona_ojos
    for pts, w0 in [([(15, 64), (19, 70), (17, 77)], 0.9), ([(105, 46), (109, 52), (107, 58)], 0.9),
                    ([(42, 85), (46.5, 89), (45, 94.5), (49, 99.5)], 1.0)]:
        grieta_v(C, cu_m, curva(pts, 4, cerrada=False), w0, 0.4, P)
    verrugas(C, piel, rnd, 14, P, 1.8, 3.3, evita=zona_ojos | zona_boca | C.elipse(bx, by, brx + 4, bry + 4) | (C.yy > 80))
    # ---- boca ancha y satisfecha: comisuras hacia arriba, labio de abajo cogiendo la luz
    pts = curva([(21, 53), (30, 58.5), (46, 61.5), (64, 62.4), (82, 61.5), (98, 58.5), (107, 53)], 6, cerrada=False)
    surco = np.zeros((C.h, C.w), bool); lab = np.zeros((C.h, C.w), bool); som = np.zeros((C.h, C.w), bool)
    for p, q in zip(pts, pts[1:]):
        surco |= C.capsula(p, q, 0.9)
        lab |= C.capsula((p[0], p[1] + 1.8), (q[0], q[1] + 1.8), 0.8)
        som |= C.capsula((p[0], p[1] - 1.8), (q[0], q[1] - 1.8), 1.0)
    C.oscurece(som & cu_m & ~surco, 0.86)
    C.tinte(lab & cu_m & ~surco, PC[1], 0.55)
    C.rgb[surco & cu_m] = rgb(P[-1])
    C.boca = surco & cu_m; C.boca_pts = pts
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
        I = con_relieve(C.I_esfera(x - 2, y - 6, 11, 8, spec=0.3), F, 0.4)
        C.pieza(sup, C.color(np.clip(I * 0.9, 0, 1), P, dither=0.2), perfil=P[-2])
        canto = sup & ~ndimage.shift(sup, (-1.5, 0), order=0)
        C.tinte(canto & (C.xx < x + 6), P[1], 0.6)
        C.oscurece(glo & ~sup & ndimage.shift(sup, (2, 0), order=0), 0.6)
        inf = C.poly(curva([(x - 7, gy + 2.6), (x, gy + 5.6), (x + 7.4, gy + 2.6), (x + 6, gy + 6.4), (x, gy + 8), (x - 6, gy + 6)], 6))
        C.pieza(inf & ~glo | (inf & glo & (C.yy > gy + 4.2)), C.color(C.I_esfera(x - 1, gy + 4, 9, 4, spec=0.2) * 0.85, P, dither=0.2), perfil=P[-2])
    # ---- musgo en la coronilla, entre las torretas: mechones que nacen de una grieta y le hacen sombra
    if material == "roca":
        gpts = curva([(54, 31.5), (59, 29.6), (64, 31), (69, 29.4), (74, 31.2)], 4, cerrada=False)
        grieta_v(C, cu_m, gpts, 1.0, 0.6, P)
        raices = [gpts[i] for i in range(1, len(gpts) - 1, 1)]
        som = np.zeros((C.h, C.w), bool)
        for (x, y) in raices: som |= C.elipse(x + 1.6, y + 2.4, 2.6, 1.6)
        C.oscurece(som & cu_m, 0.7)
        rr = random.Random(31)
        for (cx_, n) in [(56, 6), (65, 8), (72.8, 4)]:                      # tres matas, con la grieta a la vista entre ellas
            base = [p for p in gpts if abs(p[0] - cx_) < 2.6]
            for k in range(n):
                x, y = base[k % len(base)]
                ang = -math.pi / 2 + (k / max(1, n - 1) - 0.5) * 2.0 + rr.uniform(-0.2, 0.2)
                mechon(C, x + rr.uniform(-0.5, 0.5), y + 0.5, ang, rr.uniform(3.0, 5.0) * (1 - 0.3 * abs(math.cos(ang))), rr.uniform(1.3, 1.7), MUSGO, MUSGO[6])
            C.px([(cx_ - 1, base[0][1] - 4)], MUSGO[0])
        liquen(C, cu_m, 24, 74, 4.6, rr); liquen(C, cu_m, 90, 92, 4.0, rr)
    # ---- patas delanteras: antebrazo cilíndrico que nace tapado por la papada, con sombra de contacto
    foto = C.rgb.copy()
    C.brazos = []
    for d in (-1, 1):
        # pata en curva suave: sale de debajo de la papada, el codo empuja hacia fuera y la muñeca se estrecha
        ctrl = [(CX + d * 29, 67), (CX + d * 36, 80), (CX + d * 34.5, 95)]
        pts = curva(ctrl, 8, cerrada=False)
        mb = np.zeros((C.h, C.w), bool); Ib = np.zeros((C.h, C.w))
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            t = k / (len(pts) - 2)
            rr = 6.2 + 0.9 * math.sin(t * math.pi * 1.2) - 2.2 * t
            mm = C.capsula(p, q, rr); Ii = C.I_cil(p, q, rr, spec=0.25)
            nuevo = mm & ~mb; Ib[nuevo] = Ii[nuevo]; mb |= mm
        codo = C.elipse(CX + d * 37.5, 79, 4.6, 6.2)                         # el codo abomba hacia fuera
        Ib = np.where(codo & ~mb, C.I_esfera(CX + d * 37.5 - 1.5, 77.5, 5.4, 7, spec=0.2), Ib); mb |= codo
        lob = C.elipse(CX + d * 30.5, 65.5, 11, 8.4)                              # la papada/carrillo que cae por encima
        mb &= ~(lob & cu_m)
        oc = ndimage.distance_transform_edt(~mb)
        C.oscurece(cu_m & (oc < 2.5) & (oc > 0) & ~lob, 0.72); C.oscurece(cu_m & (oc >= 2.5) & (oc < 5) & ~lob, 0.86)
        I = con_relieve(np.clip(Ib * 0.95, 0, 1), F, 0.55)
        C.pieza(mb, C.color(I, P, dither=0.2), perfil=PF)
        hoyos(C, mb & (C.yy > 82), random.Random(60 + d), 2, P, 0.7, 1.2)
        C.brazos.append(mb)
        # sombra de contacto de la papada sobre el nacimiento del brazo
        dl = ndimage.distance_transform_edt(~lob)
        C.oscurece(mb & (dl < 2.2), 0.62); C.oscurece(mb & (dl >= 2.2) & (dl < 4.5), 0.82)
        canto = lob & cu_m & ndimage.binary_dilation(mb, iterations=2) & (C.yy > 70)
        C.tinte(canto & (ndimage.distance_transform_edt(lob) < 1.6), P[2], 0.35)   # el canto de la papada coge algo de luz
    C.foto = foto
    # ---- manos apoyadas delante: palma y cuatro dedos con grosor, nudillos y yemas gordas
    C.manos = []
    for d in (-1, 1):
        hx, hy = CX + d * 36, 97.5
        pal = C.elipse(hx, hy, 7.6, 4.4)
        C.pieza(pal, C.color(con_relieve(C.I_esfera(hx - 1.5, hy - 2, 8.2, 4.8, spec=0.25), F, 0.4), P, dither=0.15), perfil=PF)
        C.manos.append(pal)
        dd = [(-11, 3.4), (-5.6, 7.6), (0.4, 8.4), (6.2, 6.0)]
        for k in [0, 3, 1, 2]:
            dx, dy = dd[k]
            a = (hx + dx * 0.5 * -d, hy + dy * 0.35); b = (hx + dx * -d, hy + dy)
            C.manos.append(dedo(C, a, b, 2.6, 2.1, P, PF, F))
    return C


# ------------------------------------------------------------------------------------------- rey sapo baboso
def translucido(C, m, I, ramp, alfa, perfil, dither=0.2):
    """Pieza de baba: color de la baba mezclado con lo que hay debajo, que se sigue viendo."""
    gel = C.color(np.clip(I, 0, 1), ramp, dither=dither).astype(float)
    a = alfa[..., None] if np.ndim(alfa) else alfa
    col = (C.rgb.astype(float) * (1 - a) + gel * a).astype(np.uint8)
    C.pieza(m, col, perfil=perfil)


def goterones(C, gotas):
    """Contornos de chorreones: bajan pegados, se estrechan y acaban en una lágrima gorda."""
    m = np.zeros((C.h, C.w), bool); bulbos = []
    for (x, y0, L, w) in gotas:
        cuello = 0.38
        pts = [(x - w, y0 - 1.5), (x - w * 0.85, y0 + L * 0.3), (x - w * cuello, y0 + L * 0.72), (x - w * cuello * 0.9, y0 + L * 0.8),
               (x + w * cuello * 0.9, y0 + L * 0.8), (x + w * cuello, y0 + L * 0.72), (x + w * 0.85, y0 + L * 0.3), (x + w, y0 - 1.5)]
        m |= C.poly(curva(pts, 5))
        r = max(1.3, w * 0.72); gy = y0 + L - r * 0.3
        m |= C.elipse(x, gy, r, r * 1.12)
        bulbos.append((x, gy, r))
    return m, bulbos


def brillo_baba(C, m, bulbos, rs):
    """Brillos de la baba: lágrimas con su punto blanco y su reflejo curvo, y alguna burbuja."""
    for (x, y, r) in bulbos:
        C.px([(x - r * 0.45, y - r * 0.5)], "#ffffff")
        if r > 1.6: C.px([(x - r * 0.45, y - r * 0.5 + 1)], GEL[0]); C.px([(x + r * 0.5, y + r * 0.55)], GEL[2])


def charco(C):
    """Charco de baba bajo el sapo: borde de delante lobulado e irregular, reflejo oscuro del sapo, brillos
    y alguna gota que cae y hace onda."""
    rr = random.Random(9)
    xs = np.linspace(124, 4, 22)
    abajo = [(x, 109.0 + 1.6 * math.sin(x * 0.19 + 2) + 0.9 * math.sin(x * 0.53) + rr.uniform(-0.5, 0.5)) for x in xs]
    m = C.poly(curva([(1.5, 104.5), (10, 102.8), (40, 102), (88, 102), (118, 102.6), (126.5, 104.2)] + abajo, 6))
    for (x, y, rx, ry) in [(15, 109.8, 5, 1.6), (58, 110.4, 6, 1.3), (101, 110.2, 5.5, 1.5)]:     # lenguas que se escapan
        m |= C.elipse(x, y, rx, ry)
    I = C._I(np.zeros_like(C.xx) - 0.15, np.zeros_like(C.xx) - 0.85, np.ones_like(C.xx), spec=0.6, brillo=8) * 0.5
    I = I + 0.32 * np.clip((C.yy - 103.5) / 6, 0, 1)                                # el borde de delante recoge la luz
    C.pieza(m, C.color(np.clip(I, 0, 1), GEL, dither=0.3), perfil=GEL[7])
    C.oscurece(m & (C.yy < 106) & (np.abs(C.xx - CX) < 40), 0.8)                   # el reflejo del sapo, oscuro
    canto = m & ~ndimage.shift(m, (-1, 0), order=0)
    C.tinte(canto & (C.yy > 106), GEL[0], 0.55)                                    # menisco de delante
    for (x, y, L) in [(9, 106.2, 4), (34, 108.2, 5), (72, 108.6, 3), (90, 107.6, 5), (116, 106.4, 3)]:   # reflejos
        for k in range(L):
            C.px([(x + k, y + (0.6 if k in (0, L - 1) else 0))], "#ffffff" if 0 < k < L - 1 else GEL[1])
    for (x, y, r) in [(124.5, 109.2, 1.4), (3, 110.6, 1.1), (46, 111, 1.0)]:          # gotas sueltas
        g = C.elipse(x, y, r * 1.1, r)
        C.pieza(g, C.color(C.I_esfera(x - 0.4, y - 0.4, r * 1.2, r * 1.1, spec=1.0), GEL, dither=0), perfil=GEL[8])
        C.px([(x - 0.4, y - 0.4)], "#ffffff")
    onda = m & C.elipse(66, 107.6, 7, 2.0) & ~C.elipse(66, 107.8, 5, 1.1)       # onda donde cae una gota
    C.tinte(onda & (C.yy < 107.6), GEL[1], 0.6); C.oscurece(onda & (C.yy >= 107.6), 0.75)


def corona(C, x, y, ancho, cu):
    """Corona de oro algo ladeada: banda cilíndrica con dos cordones, cinco puntas con su bola y tres rubíes
    en engastes. Deja su sombra sobre la cabeza."""
    def borde(t, arriba):
        return (y - 0.5 if arriba else y + 5.6) + 1.8 * (1 - t * t) - 0.06 * t * ancho
    ts = np.linspace(-1, 1, 9)
    pts = [(x + t * ancho, borde(t, True)) for t in ts] + [(x + ancho + 0.8, (borde(1, True) + borde(1, False)) / 2)]
    pts += [(x + t * ancho, borde(t, False)) for t in ts[::-1]] + [(x - ancho - 0.8, (borde(-1, True) + borde(-1, False)) / 2)]
    aro = C.poly(curva(pts, 4))
    puntas = np.zeros((C.h, C.w), bool); bolas = []
    for k, t in enumerate(np.linspace(-0.78, 0.78, 5)):
        px_ = x + t * ancho; base = borde(t, True) + 0.8; alto = 9 if k == 2 else (7.4 if k in (1, 3) else 6)
        pu = C.poly(curva([(px_ - 3.6, base + 1), (px_ - 1.7, base - alto * 0.45), (px_, base - alto), (px_ + 1.7, base - alto * 0.45), (px_ + 3.6, base + 1)], 5))
        puntas |= pu; bolas.append((px_, base - alto - 0.6))
    # sombra de la corona sobre la cabeza
    todo = aro | puntas
    s1 = ndimage.shift(todo.astype(float), (2.2, 1.4), order=0) > 0
    s2 = ndimage.shift(todo.astype(float), (3.8, 2.6), order=0) > 0
    C.oscurece(s1 & cu & ~todo, 0.45); C.oscurece(s2 & ~s1 & cu & ~todo, 0.72)
    C.pieza(puntas, C.color(np.clip(C.I_borde(puntas, spec=0.6) * 0.7 + C.I_esfera(x - 4, y - 8, ancho + 4, 12, spec=0.5) * 0.4, 0, 1), ORO, dither=0.15), perfil=ORO[8])
    # banda: cilindro alrededor de la cabeza (luz a la izquierda) con un cordón arriba y otro abajo
    tt = np.clip((C.xx - x) / ancho, -1, 1)
    yt = y - 0.5 + 1.8 * (1 - tt * tt) - 0.06 * tt * ancho; yb_ = yt + 6.1
    s = np.clip((C.yy - yt) / (yb_ - yt), 0, 1)
    prof = np.where(s < 0.28, 1 - np.abs(s - 0.12) * 3.2, np.where(s > 0.74, 1 - np.abs(s - 0.86) * 3.6 - 0.15 * (s > 0.86), 0.55 - 0.25 * (s - 0.5)))
    I = C._I(tt * 0.9 - 0.1, (prof - 0.6) * -0.8, np.sqrt(np.clip(1 - tt * tt * 0.8, 0.05, 1)), spec=0.9, brillo=14) * 0.65 + prof * 0.35
    C.pieza(aro, C.color(np.clip(I, 0, 1), ORO, dither=0.1), perfil=ORO[8])
    for (bx, by) in bolas:
        C.pieza(C.elipse(bx, by, 1.8, 1.7), C.color(C.I_esfera(bx - 0.5, by - 0.5, 1.8, 1.7, spec=0.9), ORO, dither=0), perfil=ORO[8])
        C.px([(bx - 0.6, by - 0.6)], "#ffffff")
    for k, t in enumerate((-0.55, 0, 0.55)):
        gx, gy = x + t * ancho, borde(t, True) + 3.0
        r = 1.8 if k == 1 else 1.4
        eng = C.elipse(gx, gy, r * 1.1 + 1.3, r + 1.2)                                   # engaste: aro de oro con su canto
        Ie = C.I_esfera(gx - 0.8, gy - 0.8, r * 1.1 + 1.6, r + 1.5, spec=0.8)
        C.pieza(eng, C.color(Ie, ORO, dither=0), perfil=ORO[8])
        e = C.elipse(gx, gy, r * 1.1, r)
        C.pieza(e, C.color(C.I_esfera(gx - 0.5, gy - 0.5, r * 1.1, r, spec=0.9), RUBI, dither=0), perfil=RUBI[4])
        C.px([(gx - r * 0.4, gy - r * 0.4)], "#ffffff")
        C.px([(gx + r * 0.5, gy + r * 0.5)], RUBI[1])
    return aro | puntas


def baba_rey(C, rnd):
    cu = C.cuerpo_m
    ojos = np.zeros((C.h, C.w), bool)
    for x, y in OJOS: ojos |= C.elipse(x, y + 1.6, 7.4, 6.2)
    cor = corona(C, CX, 24.5, 15, cu)
    # manto: baba que cubre lo alto de la cabeza y las torretas y se descuelga en lágrimas por los carrillos
    xs = np.arange(C.w)
    y_borde = 37 + 2.4 * np.sin(xs * 0.23 + 0.6) + 1.2 * np.sin(xs * 0.61) + 6 * np.clip((np.abs(xs - CX) - 30) / 14, 0, 1)
    manto = cu & (C.yy < y_borde[None, :]) & ~ojos & ~cor
    gotas = [(23.5, 41, 13, 3.2), (31, 42, 7, 2.6), (53, 36.5, 9, 2.8), (75, 37, 6, 2.4),
             (99, 41, 10, 3.0), (106, 43, 15, 3.0)]
    gm, bulbos = goterones(C, gotas)
    manto |= gm & cu & ~ojos
    # gotas que caen de la boca por la papada y el pecho
    gm2, b2 = goterones(C, [(25, 55, 8, 2.4), (43, 61.6, 11, 2.8), (62, 62.6, 6, 2.2), (85, 61.4, 14, 3.0), (103.5, 56, 7, 2.3)])
    manto |= gm2 & cu; bulbos += b2
    dt = ndimage.distance_transform_edt(manto)
    abajo = manto & ~ndimage.shift(manto, (-1, 0), order=0)                     # borde de abajo de la baba
    da = ndimage.distance_transform_edt(~abajo)
    cordon = np.clip(1 - da / 3.0, 0, 1)                                        # la baba se acumula en el borde: más gruesa
    I = C.I_esfera(CX - 12, 40, 52, 34, spec=0.5, brillo=10) * 0.55 + 0.35 + cordon * 0.2 * (da > 1.2)
    alfa = np.clip(0.58 + 0.32 * cordon + 0.08 * np.clip(1 - dt / 2, 0, 1), 0, 0.92)
    for (x, y, r) in bulbos:                                                    # las lágrimas, gordas y casi opacas
        e = C.elipse(x, y, r, r * 1.12)
        I = np.where(e, C.I_esfera(x - r * 0.5, y - r * 0.5, r * 1.3, r * 1.35, spec=0.8, brillo=10) * 0.8 + 0.2, I)
        alfa = np.where(e, 0.88, alfa)
    translucido(C, manto, I, GEL, alfa, GEL[6])
    # brillo especular de la capa: una lámina curva en lo alto, arriba a la izquierda, y el canto del cordón
    esp = manto & (C._I((C.xx - CX + 14) / 40, (C.yy - 30) / 22, np.ones_like(C.xx) * 0.9, spec=1.0, brillo=40) > 0.985)
    C.tinte(esp, GEL[0], 0.6)
    luz_c = manto & (da > 1.2) & (da < 2.4) & (C.xx < 100)
    C.tinte(luz_c & ((C.xx + C.yy) % 3 != 0), GEL[0], 0.5)
    brillo_baba(C, manto, bulbos, rnd)
    for (x, y, r) in [(33, 31, 1.3), (64, 34, 1.0), (96, 30, 1.2), (47, 24, 0.9)]:            # burbujas atrapadas
        if not manto[int(y), int(x)]: continue
        C.tinte(C.elipse(x, y, r + 0.6, r + 0.5) & ~C.elipse(x + 0.3, y + 0.3, r, r * 0.9) & manto, GEL[0], 0.6)
        C.px([(x - r * 0.5, y - r * 0.5)], "#ffffff")
    # la baba también lame la corona: un cordón en la base de la banda y una gota que cuelga de ella
    fondo_c = cor & ~ndimage.shift(cor, (-1, 0), order=0) & (C.xx > CX - 15.5) & (C.xx < CX + 4)
    base_c = (ndimage.shift(fondo_c, (1, 0), order=0) | ndimage.shift(fondo_c, (2, 0), order=0)) & cu & ~cor & ~ojos
    gm3, b3 = goterones(C, [(58.5, 31.4, 6, 2.0)])
    base_c |= gm3 & ~ojos
    I3 = C.I_esfera(CX - 6, 28, 18, 6, spec=0.9) * 0.5 + 0.4
    translucido(C, base_c, I3, GEL, 0.75, GEL[6])
    brillo_baba(C, base_c, b3, rnd)


# ------------------------------------------------------------------------------------------ sapo de brasas
def ramas(rnd, origenes):
    """Grietas que se ramifican: caminos que se tuercen, se abren en dos y se afinan hasta desaparecer."""
    segs = []
    pila = list(origenes)
    while pila:
        x, y, ang, w, n = pila.pop()
        for i in range(n):
            ang += rnd.gauss(0, 0.24)
            paso = rnd.uniform(1.6, 2.4)
            nx, ny = x + math.cos(ang) * paso, y + math.sin(ang) * paso
            segs.append(((x, y), (nx, ny), w))
            x, y = nx, ny
            w *= rnd.uniform(0.9, 0.96)
            if w < 0.42: break
            if rnd.random() < 0.13 and w > 0.6:
                pila.append((x, y, ang + rnd.choice((-1, 1)) * rnd.uniform(0.6, 1.2), w * 0.72, int((n - i) * 0.6)))
    return segs


def luz_de(C, m, fx, fy, color, fuerza, alcance=3.0):
    """Reflejo de una fuente de luz en los cantos de una pieza que miran hacia ella."""
    dt = ndimage.distance_transform_edt(m)
    gy, gx = np.gradient(ndimage.gaussian_filter(dt, 1.0))
    nn = np.hypot(gx, gy) + 1e-6; nx, ny = -gx / nn, -gy / nn                   # normal hacia fuera
    lx, ly = fx - C.xx, fy - C.yy; ll = np.hypot(lx, ly) + 1e-6
    cara = np.clip((nx * lx + ny * ly) / ll, 0, 1)
    f = m & (dt < alcance)
    w = (cara * np.clip(1 - dt / alcance, 0, 1) * fuerza * np.clip(30 / ll, 0, 1))[f][:, None]
    C.rgb[f] = (C.rgb[f] * (1 - w) + np.array(rgb(color)) * w).astype(np.uint8)


def brasas(C, rnd):
    cu = C.cuerpo_m
    bu, bx, by, brx, bry = C.buche
    delante = np.zeros((C.h, C.w), bool)
    for m in C.brazos + C.manos: delante |= m
    bu = bu & ~delante                                                            # los brazos tapan el buche
    viva = (C.dueno >= 0) & (C.dueno < 10 ** 6)
    # la misma roca parda, requemada: sombras que tiran a rojo oscuro, reflejos cálidos
    matiz(C, viva, "#3e140c", "#f2cfa8", 0.42, 0.12)
    C.oscurece(viva, 0.86)                                                      # requemada: la piedra se tizna
    # el buche al rojo: la piedra se calienta desde el centro, sin perder sus poros
    dn = np.sqrt(((C.xx - bx) / brx) ** 2 + ((C.yy - by) / bry) ** 2)
    calor = np.clip(1 - dn, 0, 1) ** 0.8 * bu
    for col, w in (("#8a2010", calor * 0.55), ("#f0701e", np.clip(calor - 0.35, 0, 1) * 0.9), ("#ffb040", np.clip(calor - 0.62, 0, 1) * 1.5)):
        w = w[..., None]
        C.rgb[:] = (C.rgb * (1 - w) + np.array(rgb(col)) * w).astype(np.uint8)
    # grietas de brasa: nacen apretadas en el centro del buche y se escapan, más finas, hacia patas y cabeza
    org = []
    for k in range(6):                                                           # en corro alrededor del centro, hacia fuera
        a = k / 6 * 2 * math.pi + rnd.uniform(-0.25, 0.25)
        org.append((bx + math.cos(a) * 3.5, by + math.sin(a) * 2.5, a, 1.9, 20))
    org += [(bx - 5, by - 9, -math.pi / 2 - 0.45, 1.3, 24), (bx + 6, by - 9, -math.pi / 2 + 0.35, 1.25, 24),
            (bx - 20, by + 2, math.pi * 0.9, 1.15, 16), (bx + 21, by + 1, math.pi * 0.1, 1.15, 16),
            (bx - 9, by + 11, math.pi * 0.6, 1.0, 7), (bx + 10, by + 10, math.pi * 0.4, 1.0, 7)]
    for k in range(7):                                                           # más grietas, cortas, en el centro
        org.append((bx + rnd.uniform(-9, 9), by + rnd.uniform(-6, 6), rnd.uniform(0, 2 * math.pi), 1.1, 5))
    segs = ramas(rnd, org)
    dejar = viva & ~C.zona_ojos & ~C.elipse(CX, 48, 10, 4)
    ancho = np.zeros((C.h, C.w))
    for (p, q, w) in segs:
        mm = C.capsula(p, q, w * 0.85 + 0.2)
        ancho = np.where(mm, np.maximum(ancho, w), ancho)
    br = (ancho > 0) & dejar
    # la piedra junto a la grieta se pone al rojo y, más lejos, se tizna de carbón
    d = ndimage.distance_transform_edt(~br)
    tizne = dejar & ~br & (d < 6) & ~bu
    C.oscurece(tizne & (d > 2.5), 0.82)
    halo = dejar & ~br & (d < 3.5)
    f = (np.clip(1 - d / 3.5, 0, 1) * 0.6)[halo][:, None]
    C.rgb[halo] = (C.rgb[halo] * (1 - f) + np.array(rgb("#b83416")) * f).astype(np.uint8)
    # dentro de la grieta: borde rojo, luego naranja y el núcleo amarillo donde es más ancha y está más honda
    nucleo = br.copy()
    capas = [br]
    for k in range(3): capas.append(ndimage.binary_erosion(capas[-1]))
    lejos = np.clip(dn - 1, 0, 1)                                               # fuera del buche, la brasa es más roja
    for k, cap in enumerate(capas):
        idx = np.clip(np.round(4.4 - k * 1.2 + lejos * 2.2 - (ancho > 1.4) * 0.5), 0, 6).astype(int)
        C.rgb[cap] = np.array([rgb(c) for c in FUEGO])[idx[cap]]
    # el labio de abajo de cada grieta coge su propio resplandor; el de arriba queda en sombra
    lab = (ndimage.shift(br.astype(float), (1, 0.5), order=0) > 0) & dejar & ~br
    C.tinte(lab, FUEGO[3], 0.35)
    # el fuego del buche alumbra los cantos de los brazos, las manos, los muslos y lo de debajo de la papada
    for m in C.brazos + C.manos + C.patas:
        luz_de(C, m & viva, bx, by, "#ff8a2a", 0.75, 3.2)
    papada = cu & ~bu & (C.yy > 58) & (C.yy < by) & ndimage.binary_dilation(bu, iterations=7)
    dpb = ndimage.distance_transform_edt(~bu)
    w = (np.clip(1 - dpb / 7, 0, 1) * 0.45)[papada][:, None]
    C.rgb[papada] = (C.rgb[papada] * (1 - w) + np.array(rgb("#e0601c")) * w).astype(np.uint8)
    # la boca: labio de roca; por las comisuras asoma la brasa, en degradado hacia dentro
    for (cx_, cy_, largo, fuerza) in [(21.5, 53.2, 13, 1.0), (106.5, 53.2, 9, 0.75)]:
        ab = C.elipse(cx_ + (2.2 if cx_ < CX else -2.2), cy_ + 1.4, 2.6, 1.5, rot=0.55 if cx_ < CX else -0.55) & cu
        zona = (C.boca | ab) & (np.hypot(C.xx - cx_, C.yy - cy_) < largo)
        dist = np.hypot(C.xx - cx_ - (2.5 if cx_ < CX else -2.5), C.yy - cy_ - 1.5) / largo
        idx = np.clip(np.round(1 + dist * 6 / fuerza), 1, 6).astype(int)
        C.rgb[zona] = np.array([rgb(c) for c in FUEGO])[idx[zona]]
        g = cu & ~zona & (np.hypot(C.xx - cx_ - (2 if cx_ < CX else -2), C.yy - cy_ - 2) < 5)
        C.tinte(g, "#e0601c", 0.35 * fuerza)
    # ascuas que suben: chispas de dos píxeles, la cabeza más caliente
    for (x, y, c) in [(30, 16, 1), (40, 8, 2), (86, 12, 2), (98, 20, 1), (60, 5, 3), (74, 11, 1)]:
        C.px([(x, y)], FUEGO[c]); C.px([(x, y + 1)], FUEGO[c + 2])


def base_sapo(material):
    C = sapo(material, suelo=charco if material == "gel" else None)
    rnd = random.Random(7)
    if material == "gel":
        cuerpo = (C.dueno >= C.n_suelo) & (C.dueno < 10 ** 6)
        matiz(C, cuerpo, "#22401a", "#eeffbc", 0.62, 0.4)
        baba_rey(C, rnd)
        C.suelo = None
    elif material == "brasas":
        brasas(C, rnd)
    return C


GUIONES = {"C30": lambda: base_sapo("roca"), "V_SAPO_GEL": lambda: base_sapo("gel"), "V_SAPO_BRASAS": lambda: base_sapo("brasas")}
