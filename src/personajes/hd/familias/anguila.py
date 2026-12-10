# Familia de la anguila de tormenta: B_ANGUILA y su variante V_ANGUILA_R (anguila relámpago).
# Anguila de piel azul pizarra, babosa, con el vientre más pálido, que flota a media altura con el cuerpo en S.
# Cabeza a la izquierda con la boca abierta y dientes de aguja; aleta dorsal y anal de membrana con radios que
# se juntan en una aleta caudal en horquilla; por el costado, la línea lateral luminosa con sus poros, que
# chisporrotea y suelta chispas que nacen de la piel y de las aletas.
# La relámpago es la misma anguila, más larga y estirada, presumida (párpado entornado): conserva la piel
# azul de la base; solo sus luces y reflejos viran al amarillo eléctrico, y lleva encima su material:
# venas de descarga por la piel, poros incandescentes con la piel chamuscada alrededor y rayos que saltan de ella.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color, ojo


class CompL(Comp):
    """Comp con una capa de luz encima de todo (también de la tinta): chispas que brillan fuera de la silueta."""
    def __init__(self, w, h):
        super().__init__(w, h)
        self.luz_rgb = np.zeros((h, w, 3), np.uint8); self.luz_a = np.zeros((h, w), bool)

    def luz(self, pts, color):
        for x, y in pts:
            x, y = int(round(x)), int(round(y))
            if 0 <= x < self.w and 0 <= y < self.h: self.luz_rgb[y, x] = rgb(color); self.luz_a[y, x] = True

    def luz_m(self, m, color):
        self.luz_rgb[m] = rgb(color); self.luz_a |= m

    def final(self, sombras=True):
        img = super().final(sombras)
        img[self.luz_a, :3] = self.luz_rgb[self.luz_a]; img[self.luz_a, 3] = 255
        return img


def raster(pts):
    """Los píxeles de una línea quebrada, en orden y sin repetir."""
    out = []
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
        for k in range(n + 1):
            p = (round(a[0] + (b[0] - a[0]) * k / n), round(a[1] + (b[1] - a[1]) * k / n))
            if not out or out[-1] != p: out.append(p)
    return out


def mezcla(c1, c2, f):
    a, b = np.array(rgb(c1), float), np.array(rgb(c2), float)
    return "#%02x%02x%02x" % tuple(int(round(v)) for v in a * (1 - f) + b * f)


def zigzag(x, y, ang, largo, rnd, quiebro=(1.0, 2.2), paso=3.2):
    """Los puntos de un relámpago: avanza en la dirección ang quebrándose a un lado y a otro, sin regla fija."""
    pts = [(x, y)]; n = max(2, int(round(largo / paso))); a = ang; px, py = x, y
    for k in range(1, n + 1):
        a = ang + rnd.uniform(-0.25, 0.25)
        px += math.cos(a) * largo / n; py += math.sin(a) * largo / n
        lado = (1 if k % 2 else -1) * rnd.uniform(*quiebro) * (1 - 0.5 * k / n) * (k < n)
        pts.append((px - math.sin(ang) * lado, py + math.cos(ang) * lado))
    return pts


def tira(C, pts, g, fino=0.5):
    """Máscaras (borde, núcleo) de un rayo que va de g + fino de radio en el primer punto a fino en el último."""
    fuera = np.zeros((C.h, C.w), bool); dentro = np.zeros_like(fuera)
    L = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r0 = fino + g * (1 - i / L); r1 = fino + g * (1 - (i + 1) / L)
        fuera |= C.capsula(a, b, r0 + 0.25, r1 + 0.25)
        if r0 > 0.95: dentro |= C.capsula(a, b, r0 - 0.7, max(0.2, r1 - 0.7))
    pix = raster(pts)
    for i, p in enumerate(pix):                                              # el núcleo sigue el rayo en sus 2/3
        if i < len(pix) * 0.66 and 0 <= p[1] < C.h and 0 <= p[0] < C.w: dentro[p[1], p[0]] = True
    return fuera, dentro


def descarga(C, x, y, ang, largo, rnd, cols, grosor=1.3, rama=True, piel=None, reflejo=0.45, alcance=6):
    """Rayo que salta de la piel: grueso en la base y fino en la punta, núcleo blanco y borde de color.
    cols = (núcleo, borde, halo). piel: máscara donde se refleja su luz alrededor de la base."""
    nuc, bor, hal = cols
    pts = zigzag(x, y, ang, largo, rnd)
    fuera, dentro = tira(C, pts, grosor)
    if rama and len(pts) > 3:                                                # una rama que se escapa de un quiebro
        a0 = pts[len(pts) // 2]; s = rnd.choice((-1, 1))
        p2 = zigzag(a0[0], a0[1], ang + s * rnd.uniform(0.6, 0.9), largo * 0.4, rnd, quiebro=(0.6, 1.2), paso=2.5)
        f2, d2 = tira(C, p2, grosor * 0.35); fuera |= f2; dentro |= d2
    if piel is not None:                                                     # su luz tiñe la piel de alrededor
        d = ndimage.distance_transform_edt(~fuera)
        zona = piel & (d < alcance)
        f = (np.clip(1 - d / alcance, 0, 1) ** 1.4 * reflejo)[zona]
        C.rgb[zona] = (C.rgb[zona] * (1 - f[:, None]) + np.array(rgb(hal)) * f[:, None]).astype(np.uint8)
    base = C.elipse(x, y, grosor + 1.4, grosor + 1.4) & fuera
    C.luz_m(fuera & ~dentro, bor)
    C.luz_m(dentro, nuc)
    C.luz_m(base & ~dentro & ~ndimage.binary_erosion(fuera), hal)
    return fuera


def tubo(C, eje, radios):
    """Cuerpo de tubo a lo largo de un eje curvo. Devuelve la máscara, la luz de cilindro curvado, el índice
    de la muestra del eje más cercana y el lado t (-1 vientre, +1 lomo) de cada píxel."""
    P = np.array(eje, float); R = np.array(radios, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N = np.stack([-T[:, 1], T[:, 0]], 1)                                     # el lomo: a la derecha de la marcha hacia la cabeza
    dx = C.xx[..., None] - P[:, 0]; dy = C.yy[..., None] - P[:, 1]
    d = np.sqrt(dx * dx + dy * dy)
    k = np.argmin(d - R, axis=2)
    sel = lambda a: np.take_along_axis(a, k[..., None], axis=2)[..., 0]
    dd = sel(d); r = R[k]; m = dd <= r
    t = np.clip((sel(dx) * N[k, 0] + sel(dy) * N[k, 1]) / r, -1, 1)
    I = C._I(t * N[k, 0], t * N[k, 1], np.sqrt(1 - t * t), spec=0.55, brillo=14)
    return m, I, k, t, P, T, N, R


def rayo_aleta(C, o, d, fin, ramp, hasta=1.0):
    """Radio de aleta: espina clara con su sombra al lado, que se afina y se pierde antes del borde."""
    pts = []; x, y = o; dentro = False
    for _ in range(60):
        x += d[0] * 0.5; y += d[1] * 0.5
        en = 0 <= int(y) < C.h and 0 <= int(x) < C.w and fin[int(y), int(x)]
        if en: dentro = True; pts.append((x, y))
        elif dentro: break
    n = int(len(pts) * hasta) - 1
    if n < 2: return
    C.trazo(pts[:n], ramp[1], solo=fin)
    C.trazo([(px + 0.9, py + 0.9) for px, py in pts[:int(n * 0.8)]], ramp[5], solo=fin)


# ---------------------------------------------------------------- paletas
PIEL = tonos(["#8eaade", "#6280c0", "#4664a2", "#324c84", "#243864", "#182646", "#0e142c"], 11)
ALETA = tonos(["#d8ecfa", "#aac8ec", "#86a8d8", "#6a88bc", "#506a9c", "#384c78"], 8)
BOCA = tonos(["#c45a6a", "#a43448", "#7a1e30", "#561222", "#360814", "#1e040a"], 8)
BASE = dict(
    piel=PIEL, aleta=ALETA, boca=BOCA, vientre="#8496bc", mota="#1c284e",
    raya=["#ffffff", "#c8f2ff", "#7cd0ff", "#3a8ad0"],                     # núcleo, borde, poro, halo
    resplandor="#4aa8f0", fuerza=0.42, alcance=5.5,
    iris=["#f0fcff", "#b4ecff", "#5ab8f0", "#2a70b8", "#163e70"],
)
AMARILLO = "#ffe066"
# la relámpago: la misma piel; solo las luces y las sombras más hondas viran hacia el amarillo eléctrico
RELAMPAGO = dict(BASE,
    piel=[mezcla(c, "#fff2b0", f) for c, f in zip(PIEL[:2], (0.22, 0.08))] + PIEL[2:8] +
         [mezcla(c, "#2e3014", f) for c, f in zip(PIEL[8:], (0.12, 0.2, 0.25))],
    aleta=[mezcla(c, "#fff2b0", f) for c, f in zip(ALETA[:2], (0.35, 0.15))] + ALETA[2:],
    raya=["#ffffff", "#fff6c8", "#ffe066", "#e0a030"],
    resplandor="#ffd84a", fuerza=0.3, alcance=3.0,
    iris=["#fffbe0", "#ffe88a", "#f4c040", "#c08420", "#6a4410"],
)


def anguila_en(C, ctrl, pal, rnd, rmax=11.5, dy_cab=0.0, presumida=False):
    """Dibuja la anguila: ctrl es el eje de la cola al cuello; la cabeza va siempre a la izquierda arriba."""
    piel, aleta = pal["piel"], pal["aleta"]
    eje = curva(ctrl, 14, cerrada=False)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(eje), axis=0).T))]  # remuestreo a medio píxel
    Ltot = seg[-1]; ss = np.arange(0, Ltot, 0.5)
    eje = list(zip(np.interp(ss, seg, [p[0] for p in eje]), np.interp(ss, seg, [p[1] for p in eje])))
    S = ss / Ltot                                                            # 0 en la cola, 1 en el cuello
    radios = rmax * (0.16 + 0.84 * S ** 0.55)
    m, I, k, t, P, T, N, R = tubo(C, eje, radios)
    n_ = len(eje)
    # ---- aletas impares: dorsal (lomo) y anal (vientre), más altas en el centro, que se pierden hacia la
    # cabeza y se juntan con la caudal en la cola; borde libre ondulado entre radio y radio
    radios_fin = {1: [], -1: []}
    def perfil_aleta(lado):
        hs = np.zeros(n_)
        for i in range(n_):
            s = S[i]
            if lado > 0: h = 7.0 * math.sin(math.pi * np.clip((s + 0.04) / 0.74, 0, 1)) ** 0.8
            else: h = 6.6 * math.sin(math.pi * np.clip((s + 0.06) / 0.5, 0, 1)) ** 0.9
            hs[i] = h
        # radios a distancias desiguales; el borde se apoya en cada punta y se hunde un poco entre ellas
        pos = []; a = rnd.uniform(1, 3)
        while a < ss[-1]: pos.append(a); a += rnd.uniform(3.2, 5.4)
        pos = np.array(pos)
        dmin = np.min(np.abs(ss[:, None] - pos[None, :]), axis=1)
        hs *= 0.8 + 0.2 * np.cos(np.clip(dmin / 2.6, 0, 1) * math.pi / 2) ** 0.5 * (1 + 0.15 * np.sin(ss / 5.3))
        radios_fin[lado] = [int(np.argmin(np.abs(ss - p))) for p in pos]
        return hs
    fin = np.zeros((C.h, C.w), bool); dirs = {}
    for lado in (1, -1):
        hs = perfil_aleta(lado)
        idx = [i for i in range(n_) if hs[i] > 0.4]
        base = [tuple(P[i] + N[i] * lado * (R[i] - 1.5)) for i in idx]
        punta = [tuple(P[i] + N[i] * lado * (R[i] + hs[i]) - T[i] * hs[i] * 0.55) for i in idx]
        fin |= C.poly(base + punta[::-1])
        for i in radios_fin[lado]:
            if hs[i] > 1.2:
                d = N[i] * lado - T[i] * 0.55; d = d / np.linalg.norm(d)
                dirs.setdefault(lado, []).append((tuple(P[i] + N[i] * lado * (R[i] - 1.0)), tuple(d)))
    # la caudal: horquilla de dos lóbulos que sigue el eje más allá de la punta
    pc, b, nn = P[0], -T[0], N[0]
    rot = lambda a, L: tuple(pc + (b * math.cos(a) + nn * math.sin(a)) * L)
    cola_ctrl = [tuple(pc + nn * 5.5 + T[0] * 7), rot(0.95, 8), rot(0.62, 17), rot(0.38, 14.5), rot(0.12, 8.5),
                 rot(-0.12, 8.0), rot(-0.34, 14), rot(-0.55, 15), rot(-0.9, 7), tuple(pc - nn * 4.5 + T[0] * 7)]
    cola = C.poly(curva(cola_ctrl, 6))
    fin |= cola
    fin = ndimage.binary_closing(fin, iterations=1) & ~m
    # membrana: más fina (más clara) hacia el borde, se hunde entre radio y radio
    d_cuerpo = ndimage.distance_transform_edt(~m); d_borde = ndimage.distance_transform_edt(fin)
    u = d_cuerpo / (d_cuerpo + d_borde + 1e-6)
    If = np.clip(0.34 + 0.46 * u ** 1.2 + np.where(t > 0, 0.08, -0.06) - 0.004 * (C.xx - 60), 0, 1)
    rayos_m = np.zeros_like(fin)
    for lado, lst in dirs.items():
        for o, d in lst:
            for q in range(0, 40):
                x, y = o[0] + d[0] * q * 0.5, o[1] + d[1] * q * 0.5
                if 0 <= int(y) < C.h and 0 <= int(x) < C.w and fin[int(y), int(x)]: rayos_m[int(y), int(x)] = True
    for a in np.linspace(-0.62, 0.66, 8):                                     # radios de la caudal, en abanico
        d = b * math.cos(a) + nn * math.sin(a)
        for q in range(2, 34):
            x, y = pc + d * q * 0.5
            if 0 <= int(y) < C.h and 0 <= int(x) < C.w and fin[int(y), int(x)]: rayos_m[int(y), int(x)] = True
    d_ray = ndimage.distance_transform_edt(~rayos_m)
    If = np.clip(If - 0.2 * np.clip(d_ray / 2.0, 0, 1) * (0.4 + u), 0, 1)
    C.pieza(fin, C.color(If, aleta, dither=0.3), perfil=aleta[6])
    for lado, lst in dirs.items():
        for o, d in lst: rayo_aleta(C, o, d, fin, aleta, hasta=0.92)
    for a in np.linspace(-0.62, 0.66, 8):
        d = b * math.cos(a) + nn * math.sin(a); rayo_aleta(C, tuple(pc + d * 1.0), tuple(d), fin, aleta, hasta=0.9)
    # canto de la membrana: claro donde mira a la luz, oscuro abajo a la derecha
    filo = fin & ~ndimage.binary_erosion(fin)
    gy, gx = np.gradient(ndimage.gaussian_filter(fin.astype(float), 1.0))
    C.rgb[filo & (gx + gy > 0.02)] = rgb(aleta[0])
    C.rgb[filo & (gx + gy < -0.02)] = rgb(aleta[5])
    # ---- la cabeza: hocico romo, frente, mejilla y quijada en una sola masa con el cuello
    oy = dy_cab
    cab_pts = [(5, 31 + oy), (11, 22 + oy), (21, 16 + oy), (33, 14.5 + oy), (44, 19 + oy), (51, 29 + oy), (53, 41 + oy),
               (49, 51 + oy), (40, 56 + oy), (28, 56 + oy), (16, 53 + oy), (8, 50.5 + oy), (4, 46 + oy), (3.5, 38 + oy)]
    cab = C.poly(curva(cab_pts, 8))
    I_cab = np.clip(C.I_esfera(26, 30 + oy, 28, 26, spec=0.5, brillo=14) * 0.6 + C.I_borde(cab, spec=0.3) * 0.45, 0, 1)
    w = np.clip(ndimage.gaussian_filter(cab.astype(float), 3.0) * 1.6 - 0.3, 0, 1)
    union_I = np.where(m, I * (1 - w) + I_cab * w, I_cab)
    cuerpo = m | cab
    C.pieza(cuerpo, C.color(union_I, piel, dither=0.4), perfil=piel[10])
    # vientre más pálido (contrasombra de pez)
    vtr = cuerpo & ~cab & (t < -0.3)
    f = np.clip((-t - 0.3) / 0.7, 0, 1) * 0.4
    C.rgb[vtr] = (C.rgb[vtr] * (1 - f[vtr][:, None]) + np.array(rgb(pal["vientre"])) * f[vtr][:, None]).astype(np.uint8)
    quij = cab & (C.yy > 47 + oy)
    fq = np.clip((C.yy - 47 - oy) / 9, 0, 1) * 0.35
    C.rgb[quij] = (C.rgb[quij] * (1 - fq[quij][:, None]) + np.array(rgb(pal["vientre"])) * fq[quij][:, None]).astype(np.uint8)
    # piel jaspeada: manchas blandas por el lomo y la frente
    ys, xs = np.where(ndimage.binary_erosion(cuerpo, iterations=2) & ((t > 0.2) & ~cab | (cab & (C.yy < 24 + oy) & (C.xx > 16))))
    for _ in range(int(len(xs) / 70)):
        j = rnd.randrange(len(xs)); x, y = xs[j], ys[j]
        e = C.elipse(x, y, rnd.uniform(1.2, 2.4), rnd.uniform(0.8, 1.4), rot=rnd.uniform(0, 3)) & cuerpo
        C.tinte(e, pal["mota"], 0.26)
    # pliegues de la piel en el lado de dentro de las curvas: siguen la vuelta del cuerpo, anchos en la
    # sombra del vientre y que se pierden hacia la luz
    curv = ndimage.uniform_filter1d(np.r_[T[:-1, 0] * T[1:, 1] - T[:-1, 1] * T[1:, 0], 0], 9)
    tramos = []; i = 20
    while i < n_ - 24:
        if abs(curv[i]) > 0.012:
            j = i; sg = np.sign(curv[i])
            while j < n_ - 24 and np.sign(curv[j]) == sg and abs(curv[j]) > 0.008: j += 1
            if j - i > 14:
                c0 = i + int(np.argmax(np.abs(curv[i:j])))
                if abs(curv[c0]) > 0.02: tramos.append((max(i, c0 - 12), min(j, c0 + 12), 1 if sg > 0 else -1))
            i = j
        else: i += 1
    for i0, i1, lado in tramos:
        for q, w0, ex in ((0.78, 1.0, 0), (0.56, 0.7, 4)):
            idx = list(range(i0 + ex, i1 - ex, 2))
            if len(idx) < 4: continue
            pts = [tuple(P[i] + N[i] * lado * R[i] * q) for i in idx]
            for j, (a_, c_) in enumerate(zip(pts, pts[1:])):
                g = w0 * math.sin(math.pi * (j + 0.5) / len(pts)) * (1.25 if lado < 0 else 0.8)   # más ancho en la sombra
                if g < 0.35: continue
                C.oscurece(C.capsula(a_, c_, g) & m & ~cab, 0.74)
            C.trazo([(x - N[idx[k]][0] * lado * 1.2, y - N[idx[k]][1] * lado * 1.2) for k, (x, y) in enumerate(pts)][1:-1], piel[3], solo=m & ~cab)
    # ---- la línea lateral: tramos de luz de largo y grosor desiguales, con poros de distintos tamaños
    lum = np.zeros((C.h, C.w), bool); nucleo = np.zeros_like(lum); poros = []
    i = 8; tramo = True
    while i < n_ - 36:
        L = rnd.randint(10, 22) if tramo else rnd.randint(4, 8)
        if tramo:
            for j in range(i, min(i + L, n_ - 36) - 1):
                q = (j - i) / L; g = 0.35 + 0.75 * math.sin(math.pi * q) * (0.5 + 0.5 * S[j])
                off = 0.06 + 0.05 * math.sin(ss[j] / 4.1)
                a = tuple(P[j] - N[j] * off * R[j]); c = tuple(P[j + 1] - N[j + 1] * off * R[j + 1])
                lum |= C.capsula(a, c, g)
                if g > 0.85: nucleo |= C.capsula(a, c, g - 0.75)
        i += L; tramo = not tramo
    i = 12
    while i < n_ - 34:
        off = 0.06 + 0.05 * math.sin(ss[i] / 4.1)
        poros.append((tuple(P[i] - N[i] * off * R[i]), rnd.choice((0.7, 0.9, 1.2, 1.5)) * (0.6 + 0.5 * S[i])))
        i += rnd.randint(11, 19)
    lum &= m & ~cab; nucleo &= lum
    por = np.zeros_like(lum); por_c = np.zeros_like(lum)
    for (x, y), r in poros:
        por |= C.elipse(x, y, r + 0.6, r + 0.5)
        por_c |= C.elipse(x, y, max(0.5, r - 0.3), max(0.5, r - 0.4))
    por &= m & ~cab; por_c &= por
    luz_tot = lum | por
    d = ndimage.distance_transform_edt(~luz_tot)
    al = pal["alcance"]
    halo = cuerpo & (d < al) & ~luz_tot
    fh = (np.clip(1 - d / al, 0, 1) ** 1.5 * pal["fuerza"])[halo]
    C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(pal["resplandor"])) * fh[:, None]).astype(np.uint8)
    C.tinte(fin & (d < 4), pal["resplandor"], 0.22)
    C.rgb[lum] = rgb(pal["raya"][2]); C.rgb[nucleo] = rgb(pal["raya"][1])
    # cada poro: hoyo con el labio claro arriba a la izquierda y el fondo encendido
    C.rgb[por] = rgb(pal["raya"][3])
    for (x, y), r in poros:
        lab = C.elipse(x - 0.6, y - 0.6, r + 0.6, r + 0.5) & por & ~C.elipse(x + 0.3, y + 0.3, r + 0.4, r + 0.4)
        C.rgb[lab & m & ~cab] = rgb(piel[1])
    C.rgb[por_c] = rgb(pal["raya"][1])
    for (x, y), r in poros:
        if r > 1.0: C.px([(x + 0.2, y + 0.2)], pal["raya"][0])
    # ---- la boca abierta: labios con grosor, encías, dientes cónicos desiguales y la garganta en sombra
    X0, XC = 3.0, 30.0                                                       # punta y comisura
    sup = lambda x: 36.6 + oy + 7.2 * np.clip((x - X0) / (XC - X0), 0, 1) ** 1.4
    inf = lambda x: 51.6 + oy - 7.6 * np.clip((x - X0) / (XC - X0), 0, 1) ** 1.2
    xs_ = np.linspace(X0 - 1, XC, 24)
    gape = C.poly([(x, sup(x)) for x in xs_] + [(XC + 1.4, 43.9 + oy)] + [(x, inf(x)) for x in xs_[::-1]])
    prof = np.clip((C.xx - 5) / (XC - 5), 0, 1)
    Ib = np.clip(0.7 - prof * 0.62 + 0.12 * np.clip((C.yy - sup(C.xx)) / 4, 0, 1) * (1 - prof), 0, 1)
    C.pieza(gape, C.color(Ib, BOCA[1:], dither=0.3), perfil=BOCA[7])
    lengua = C.elipse(16, inf(16) - 1.3, 8.0, 2.0, rot=-0.2) & gape
    C.pieza(lengua, C.color(C.I_esfera(13, inf(13) - 2.6, 9, 2.6, spec=0.3), BOCA[:6], dither=0.2), perfil=BOCA[6])
    # encías: un rodete carnoso fino a lo largo de cada labio
    for fn, sg in ((sup, 1), (inf, -1)):
        enc = np.zeros_like(gape)
        for x in np.arange(X0 + 1.5, XC - 2, 0.5): enc |= C.elipse(x, fn(x) + sg * 0.5, 0.9, 1.0)
        enc &= gape
        C.pieza(enc, C.color(np.clip(0.8 - 0.45 * prof + (0.08 if sg > 0 else -0.08), 0, 1), BOCA, dither=0.3), perfil=BOCA[5])
    # dientes de aguja: cónicos, de tamaños distintos, curvos hacia la garganta, con su brillo
    DIENTE = ["#ffffff", "#f0ecf4", "#d2cce0", "#a8a2bc", "#78728e"]
    def diente(x, g, L, sg):
        w = 1.2 + L * 0.2
        pts = [(x - w, g - sg * 0.4), (x - w * 0.2, g + sg * L * 0.55), (x + 0.6, g + sg * L), (x + w * 0.7, g + sg * L * 0.45), (x + w, g - sg * 0.4)]
        dm = C.poly(curva(pts, 5)) & (gape | C.elipse(x, g, 2.6, 1.6))
        Id = np.clip(1.0 - np.clip((C.xx - (x - w)) / (2 * w), 0, 1) * 0.7 - 0.2 * prof - 0.12 * np.abs(C.yy - g) / max(L, 1), 0, 1)
        C.pieza(dm, C.color(Id, DIENTE, dither=0))
        C.px([(x - w * 0.45, g + sg * 1.0)], DIENTE[0])                      # el brillo del esmalte
    for x, L in [(6.0, 4.0), (9.6, 6.2), (13.8, 4.4), (17.4, 3.4), (21.4, 3.8), (25.0, 2.4)]:
        diente(x + rnd.uniform(-0.3, 0.3), sup(x) + 0.8, L * rnd.uniform(0.9, 1.08), 1)
    for x, L in [(7.8, 4.6), (12.0, 3.2), (16.0, 4.0), (20.0, 2.8), (23.6, 2.4)]:
        diente(x + rnd.uniform(-0.3, 0.3), inf(x) - 0.8, L * rnd.uniform(0.9, 1.08), -1)
    # labios: rodetes con canto claro arriba y su sombra debajo, que se afinan hacia la comisura
    def labio(fn, desde, hasta, r0, r1, dy):
        e = [(x, fn(x) + dy) for x in np.linspace(hasta, desde, 30)]
        lm, Il, _, _, _, _, _, _ = tubo(C, e, np.linspace(r1, r0, 30))
        C.pieza(lm, C.color(np.clip(Il * 0.9 + 0.06, 0, 1), piel, dither=0.3), perfil=piel[9])
        return lm
    lab_i = labio(inf, X0 + 1.2, XC + 0.5, 1.9, 0.8, 1.1)
    lab_s = labio(sup, X0 + 0.6, XC + 0.8, 1.8, 0.8, -0.9)
    # la punta de la boca abierta: entre los dos labios se ve el aire
    hueco = C.poly(curva([(-2, sup(-2) + 0.6), (4.6, sup(4.6) + 1.2), (7.0, 44.2 + oy), (4.6, inf(4.6) - 1.3), (-2, inf(-2) - 0.6)], 4))
    C.dueno[hueco & ~lab_s & ~lab_i] = -1
    # comisura: corta, se curva hacia abajo y se cierra en un pliegue
    com = curva([(XC + 1.0, 43.9 + oy), (XC + 2.8, 45.0 + oy), (XC + 3.6, 47.2 + oy)], 4, cerrada=False)
    for j, (a, c) in enumerate(zip(com, com[1:])):
        C.oscurece(C.capsula(a, c, 0.9 - j * 0.07) & cuerpo, 0.62 + j * 0.03)
    C.trazo([(x - 0.8, y - 0.9) for x, y in com[2:]], piel[3], solo=cuerpo)
    # ---- narina hundida: hoyo en sombra con el labio claro arriba a la izquierda
    nx, ny = 11.0, 30.5 + oy
    C.tinte(C.elipse(nx + 0.6, ny + 0.6, 2.6, 2.0, rot=0.5) & cuerpo, piel[7], 0.4)
    C.rgb[C.elipse(nx - 0.6, ny - 0.7, 2.4, 1.8, rot=0.5) & cuerpo & ~C.elipse(nx, ny, 1.7, 1.2, rot=0.5)] = rgb(piel[1])
    hoyo = C.elipse(nx, ny, 1.7, 1.2, rot=0.5) & cuerpo
    C.rgb[hoyo] = rgb(piel[10])
    C.rgb[hoyo & ~C.elipse(nx - 0.6, ny - 0.5, 1.5, 1.0, rot=0.5)] = rgb(piel[6])   # pared de dentro que coge luz
    # ---- aleta pectoral: abanico de radios con el borde festoneado que nace bajo el opérculo
    ag = curva([(44, 29 + oy), (48, 36.5 + oy), (48.2, 44 + oy), (45, 50 + oy)], 6, cerrada=False)
    agx = lambda y: np.interp(y, [p[1] for p in ag], [p[0] for p in ag], left=99, right=99)
    ox, oy2 = 46.5, 42.0 + oy
    angs = [-0.62, -0.3, 0.0, 0.3, 0.6]; Ls = [10.0, 12.6, 13.4, 12.2, 9.6]
    borde = []
    for a in np.linspace(angs[0] - 0.08, angs[-1] + 0.06, 40):
        Lr = np.interp(a, angs, Ls)
        dmin = min(abs(a - q) for q in angs)
        borde.append((ox + math.cos(a) * Lr * (0.84 + 0.16 * math.cos(min(1, dmin / 0.13) * math.pi / 2)),
                      oy2 + math.sin(a) * Lr * (0.84 + 0.16 * math.cos(min(1, dmin / 0.13) * math.pi / 2)) * 0.82))
    pec = C.poly([(ox - 1, oy2 - 2.5)] + borde + [(ox - 1, oy2 + 2.5)]) & (C.xx > agx(C.yy) - 0.5)
    rp = np.hypot(C.xx - ox, C.yy - oy2); ap = np.arctan2(C.yy - oy2, C.xx - ox)
    dmin = np.min(np.abs(ap[..., None] - np.array(angs)), axis=2)
    Ip = np.clip(0.5 + 0.3 * np.clip(rp / 12, 0, 1) - 0.22 * np.clip((ap + 0.6) / 1.2, 0, 1) - 0.12 * np.clip(dmin / 0.12, 0, 1), 0, 1)
    C.pieza(pec, C.color(Ip, aleta, dither=0.25), perfil=aleta[6])
    for a, Lr in zip(angs, Ls): rayo_aleta(C, (ox, oy2), (math.cos(a), math.sin(a) * 0.82), pec, aleta, hasta=0.9)
    fp = pec & ~ndimage.binary_erosion(pec) & (C.xx > agx(C.yy) + 1.5)
    gy, gx = np.gradient(ndimage.gaussian_filter(pec.astype(float), 1.0))
    C.rgb[fp & (gx + gy > 0.02)] = rgb(aleta[0])
    # ---- opérculo: el canto de la tapa de la agalla tiene grosor y echa sombra sobre lo de detrás
    tapa = (C.xx < agx(C.yy)) & (C.xx > agx(C.yy) - 3.2) & (C.yy > 29 + oy) & (C.yy < 50 + oy) & cuerpo
    sombra1 = (C.xx >= agx(C.yy)) & (C.xx < agx(C.yy) + 1.6) & (C.yy > 30 + oy) & (C.yy < 50 + oy) & (C.dueno >= 0)
    sombra2 = (C.xx >= agx(C.yy) + 1.6) & (C.xx < agx(C.yy) + 3.0) & (C.yy > 31 + oy) & (C.yy < 49 + oy) & (C.dueno >= 0)
    C.oscurece(sombra1, 0.6); C.oscurece(sombra2, 0.8)
    canto = tapa & (C.xx > agx(C.yy) - 1.6)
    C.rgb[canto & (C.yy < 40 + oy)] = rgb(piel[2]); C.rgb[canto & (C.yy >= 40 + oy)] = rgb(piel[4])
    C.tinte(tapa & ~canto, piel[1], 0.18)
    # ---- el ojo: cuenca honda, globo con iris eléctrico
    ex, ey = 27, 27.5 + oy
    C.oscurece(C.elipse(ex + 0.6, ey + 0.4, 6.4, 5.6) & cuerpo, 0.72)
    if not presumida:
        ojo(C, ex, ey, 4.2, 3.9, pal["iris"], pupila="#081020", cuenca="#0c1226")
        C.px([(ex - 2, ey - 1.6), (ex - 1, ey - 2.2)], "#ffffff")
        ceja = C.poly(curva([(ex - 6.4, ey - 2.4), (ex - 2, ey - 6.6), (ex + 4.4, ey - 6.2), (ex + 6.6, ey - 3.4), (ex + 2.4, ey - 3.8), (ex - 3, ey - 2.4)], 6))
        C.pieza(ceja, C.color(C.I_borde(ceja, spec=0.4), piel), perfil=piel[10])   # ceño de hueso: mira de mala uva
    else:
        # párpado entornado, de presumida: mira por encima del hombro
        C.pieza(C.elipse(ex, ey, 5.6, 5.2), plano_color(C, "#0c1226"))
        gl = C.elipse(ex, ey, 4.3, 4.0)
        dI = np.hypot((C.xx - ex - 0.4) / 4.3, (C.yy - ey - 0.8) / 4.0)
        col = C.color(np.clip(1.05 - dI * 0.9, 0, 1), pal["iris"], dither=0)
        C.pieza(gl, col)
        C.pieza(C.elipse(ex + 0.7, ey + 1.3, 1.5, 1.7), plano_color(C, "#100a04"))
        lid = C.elipse(ex - 0.2, ey - 0.3, 5.2, 4.9) & (C.yy < ey + 0.2 - 0.25 * (C.xx - ex))
        Il = np.clip(C.I_esfera(ex - 1.5, ey - 3, 6, 5.5, spec=0.5) * 0.95, 0, 1)
        C.pieza(lid, C.color(Il, piel, dither=0.2))
        rim = lid & ~ndimage.binary_erosion(lid, structure=[[0, 0, 0], [0, 1, 0], [0, 1, 0]]) & gl
        C.rgb[rim] = rgb(piel[1]); C.rgb[ndimage.shift(rim.astype(float), (-1, 0), order=0) > 0] = rgb(piel[4])   # canto del párpado
        bajo = ndimage.shift(rim.astype(float), (1, 0), order=0) > 0
        C.oscurece(bajo & gl & ~lid, 0.55)                                   # su sombra sobre el globo
        C.px([(ex - 1.3, ey + 1.6)], "#ffffff"); C.px([(ex + 2.2, ey + 2.4)], pal["iris"][1])
    return dict(m=m, cuerpo=cuerpo, fin=fin, pec=pec, P=P, N=N, T=T, R=R, S=S, poros=poros, cab=cab)


CH_AZUL = ("#ffffff", "#9bdcff", "#3a8ad0")
CH_AMAR = ("#ffffff", "#ffe066", "#e0a030")


def punto_borde(A, i, lado, mas=0.0):
    """Un punto en el filo del lomo (lado 1) o del vientre (-1), donde acaba la aleta si la hay."""
    P, N, R, fin = A["P"], A["N"], A["R"], A["fin"]
    x, y = P[i] + N[i] * lado * R[i]
    while 0 <= int(y + N[i][1] * lado) < fin.shape[0] and fin[int(y + N[i][1] * lado), int(x + N[i][0] * lado)]:
        x += N[i][0] * lado * 0.5; y += N[i][1] * lado * 0.5
    return x + N[i][0] * lado * mas, y + N[i][1] * lado * mas, math.atan2(N[i][1] * lado, N[i][0] * lado)


def anguila():
    C = CompL(128, 96); rnd = random.Random(108)
    ctrl = [(113, 80), (106, 70), (96, 65), (85, 69), (74, 78), (62, 83), (52, 78), (46, 66), (42, 52), (39, 40)]
    A = anguila_en(C, ctrl, BASE, rnd)
    piel = A["cuerpo"] | A["fin"]; n = len(A["P"])
    # chispas que nacen del filo de la dorsal y de la línea lateral y saltan hacia fuera
    for frac, lado, L, g in [(0.33, 1, 11, 1.2), (0.55, 1, 9, 1.0), (0.18, -1, 7, 0.8)]:
        x, y, a = punto_borde(A, int(n * frac), lado)
        descarga(C, x, y, a - 0.35 * lado, L, rnd, CH_AZUL, grosor=g, piel=piel, reflejo=0.35)
    (x, y), r = A["poros"][len(A["poros"]) // 2]
    descarga(C, x, y, -2.0, 6, rnd, CH_AZUL, grosor=0.7, rama=False, piel=piel, reflejo=0.3)
    return C


def anguila_relampago():
    C = CompL(152, 96); rnd = random.Random(148)
    # la misma anguila, estirada: más larga y casi recta, con la cabeza alta y el lomo arqueado de presumida
    ctrl = [(138, 62), (128, 56), (116, 57), (104, 64), (91, 70), (78, 72), (65, 67), (55, 60), (47, 50), (41, 38)]
    A = anguila_en(C, ctrl, RELAMPAGO, rnd, rmax=10.2, dy_cab=-2.0, presumida=True)
    m, cuerpo, P, N, T, R, S = A["m"], A["cuerpo"], A["P"], A["N"], A["T"], A["R"], A["S"]
    n = len(P); piel = cuerpo | A["fin"]
    # reflejo amarillo en el filo del vientre, que recoge la luz de sus propios rayos
    gy, gx = np.gradient(ndimage.gaussian_filter(cuerpo.astype(float), 1.2))
    filo = cuerpo & ~ndimage.binary_erosion(cuerpo, iterations=2) & (gy < -0.03) & ~A["cab"]
    C.tinte(filo, AMARILLO, 0.22)
    # piel chamuscada junto a los poros: manchas de ceniza irregulares, más oscuras en el centro
    sel = A["poros"][::2]
    for (x, y), r in sel:
        for _ in range(3):
            e = C.elipse(x + rnd.uniform(-2.5, 2.5), y + rnd.uniform(-2, 2), rnd.uniform(1.8, 3.2), rnd.uniform(1.2, 2.2), rot=rnd.uniform(0, 3))
            C.tinte(e & m & ~A["cab"], "#1c1a14", 0.3)
    # venas de descarga: salen de los poros y recorren la piel hacia el lomo y el vientre, ramificándose
    venas = np.zeros((C.h, C.w), bool); nuc = np.zeros_like(venas)
    for j, ((x, y), r) in enumerate(A["poros"]):
        i = int(np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y)))
        if j % 2: continue
        for lado in ((1,) if j % 4 else (-1,)):
            a = math.atan2(N[i][1] * lado, N[i][0] * lado) - 0.6 * lado
            pts = zigzag(x, y, a, R[i] * rnd.uniform(0.55, 0.8), rnd, quiebro=(0.5, 1.1), paso=2.2)
            for q, (p0, p1) in enumerate(zip(pts, pts[1:])):
                g = 0.8 - q * 0.2
                venas |= C.capsula(p0, p1, max(0.4, g), max(0.35, g - 0.2))
                if g > 0.55: nuc |= C.capsula(p0, p1, 0.4)
    venas &= m & ~A["cab"]; nuc &= venas
    d = ndimage.distance_transform_edt(~venas)
    halo = m & (d < 3) & ~venas
    fh = (np.clip(1 - d / 3, 0, 1) * 0.28)[halo]
    C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(AMARILLO)) * fh[:, None]).astype(np.uint8)
    C.rgb[venas] = rgb("#ffd24a"); C.rgb[nuc] = rgb("#fff6c8")
    # los poros, incandescentes
    for (x, y), r in A["poros"]:
        C.rgb[C.elipse(x, y, r + 0.2, r + 0.2) & m] = rgb("#ffe066")
        C.px([(x, y)], "#ffffff")
    # descargas que saltan de la dorsal, de la anal y de la pectoral, con reflejo amarillo en la piel
    for frac, lado, L, g, giro in [(0.30, 1, 13, 1.4, -0.3), (0.52, 1, 10, 1.1, -0.45), (0.14, 1, 8, 0.9, 0.2), (0.22, -1, 8, 0.9, 0.35)]:
        x, y, a = punto_borde(A, int(n * frac), lado)
        descarga(C, x, y, a + giro * lado, L, rnd, CH_AMAR, grosor=g, piel=piel, reflejo=0.45)
    descarga(C, 60, 40.5, -0.25, 10, rnd, CH_AMAR, grosor=0.9, piel=piel, reflejo=0.4)   # de la punta de la pectoral
    return C


GUIONES = {"B_ANGUILA": anguila, "V_ANGUILA_R": anguila_relampago}
