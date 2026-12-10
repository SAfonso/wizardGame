# Familia de la anguila de tormenta: B_ANGUILA y su variante V_ANGUILA_R (anguila relámpago).
# Anguila de piel azul oscura y babosa, vientre más pálido, que flota a media altura con el cuerpo en S.
# Cabeza a la izquierda con la boca abierta y dientes de aguja, aleta dorsal y anal de radios que se juntan
# en la cola, y una raya luminosa por el costado que chisporrotea y suelta chispas.
# La relámpago es la misma anguila hecha de luz: más larga y estirada, presumida, de azul y blanco.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, plano_color, ojo


class CompL(Comp):
    """Comp con luces encima de todo y sin tinta: chispas y destellos que brillan también fuera de la silueta."""
    def __init__(self, w, h):
        super().__init__(w, h); self.luces = []

    def luz(self, pts, color):
        for x, y in pts: self.luces.append((int(round(x)), int(round(y)), color))

    def final(self, sombras=True):
        img = super().final(sombras)
        for x, y, c in self.luces:
            if 0 <= x < self.w and 0 <= y < self.h:
                img[y, x, :3] = rgb(c); img[y, x, 3] = 255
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


def chispa(C, x, y, ang, largo, rnd, nucleo="#ffffff", medio="#9bdcff", halo="#3a8ad0", ramas=True):
    """Chispa eléctrica: un zigzag que se quiebra en ángulos vivos, núcleo blanco, borde de color y algún halo suelto."""
    pts = [(x, y)]; n = max(2, int(largo / 3))
    for k in range(1, n + 1):
        t = k / n; lado = (1 if k % 2 else -1) * rnd.uniform(1.2, 2.2) * (1 - t * 0.4)
        px_, py_ = -math.sin(ang), math.cos(ang)
        pts.append((x + math.cos(ang) * largo * t + px_ * lado, y + math.sin(ang) * largo * t + py_ * lado))
    pix = raster(pts)
    for i, (a, b) in enumerate(pix):
        ext = i == 0 or i >= len(pix) - 2
        C.luz([(a, b)], medio if ext else nucleo)
        if not ext and i % 3 == 1: C.luz([(a + 1, b + 1)], medio)
    for i in range(2, len(pix) - 1, 4): C.luz([(pix[i][0] - 1, pix[i][1] + 1)], halo)
    C.luz([(pix[-1][0] + round(math.cos(ang)), pix[-1][1] + round(math.sin(ang)))], halo)
    if ramas and len(pix) > 8:                                               # una ramita que se escapa del zigzag
        a, b = pix[len(pix) // 2]
        ang2 = ang + rnd.choice((-1, 1)) * 0.9
        for k in range(1, 4): C.luz([(a + math.cos(ang2) * k, b + math.sin(ang2) * k)], medio if k < 3 else halo)
    return pix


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


# ---------------------------------------------------------------- paletas
BASE = dict(
    piel=tonos(["#8eaade", "#6280c0", "#4664a2", "#324c84", "#243864", "#182646", "#0e142c"], 11),
    vientre="#8496bc",
    aleta=tonos(["#9cbcec", "#6a8ac4", "#4a64a0", "#34487e", "#243258", "#16203c"], 8),
    raya=["#ffffff", "#c8f2ff", "#7cd0ff", "#3a8ad0"],                     # núcleo, borde, poros, halo
    resplandor="#4aa8f0", fuerza=0.42, mota="#1c284e",
    iris=["#f0fcff", "#b4ecff", "#5ab8f0", "#2a70b8", "#163e70"],
    boca=tonos(["#a43448", "#7a1e30", "#561222", "#360814", "#1e040a"], 7),
)
RELAMPAGO = dict(
    piel=tonos(["#ffffff", "#d4f2ff", "#9cd8fc", "#6cb4f0", "#4a8ee0", "#3468c4", "#22449a"], 11),
    vientre="#e8f8ff",
    aleta=tonos(["#ffffff", "#d0f0ff", "#9cd4f8", "#6aaae8", "#4680cc", "#2c58a4"], 8),
    raya=["#ffffff", "#ffffff", "#fff4b0", "#9bdcff"],
    resplandor="#e4f8ff", fuerza=0.6, mota="#3468c4",
    iris=["#ffffff", "#fff8c8", "#ffd860", "#e0a030", "#8a5a14"],
    boca=tonos(["#a43a5a", "#7a2240", "#56142c", "#360a1a", "#1e040c"], 7),
)


def anguila_en(C, ctrl, pal, rnd, rmax=11.5, dy_cab=0.0, presumida=False):
    """Dibuja la anguila: ctrl es el eje de la cola a la cuello; la cabeza va siempre a la izquierda arriba."""
    piel, aleta = pal["piel"], pal["aleta"]
    eje = curva(ctrl, 14, cerrada=False)
    # remuestreo a paso fijo: medio píxel entre muestras, para que el borde salga liso
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(eje), axis=0).T))]
    Ltot = seg[-1]; ss = np.arange(0, Ltot, 0.5)
    eje = list(zip(np.interp(ss, seg, [p[0] for p in eje]), np.interp(ss, seg, [p[1] for p in eje])))
    S = ss / Ltot                                                            # 0 en la cola, 1 en el cuello
    radios = rmax * (0.14 + 0.86 * S ** 0.55)
    m, I, k, t, P, T, N, R = tubo(C, eje, radios)
    s_px = S[k]
    # ---- aletas: dorsal (lomo) y anal (vientre), de radios inclinados hacia la cola; se juntan en la cola
    fin = np.zeros((C.h, C.w), bool); u_fin = np.zeros((C.h, C.w)); rayos = []
    for i in range(0, len(eje), 1):
        s = S[i]
        hd = 4.6 * np.clip((0.7 - s) / 0.25, 0, 1) * (0.8 + 0.2 * np.clip((0.5 - s) / 0.5, 0, 1))
        hv = 3.6 * np.clip((0.42 - s) / 0.2, 0, 1)
        for lado, h in ((1, hd), (-1, hv)):
            if h < 0.6: continue
            ondula = 0.86 + 0.14 * abs(math.cos(math.pi * ss[i] / 6.5))      # el borde festonea entre radio y radio
            h2 = h * ondula
            bx, by = P[i] + N[i] * lado * (R[i] - 1.5)
            tx, ty = P[i] + N[i] * lado * (R[i] + h2) - T[i] * h2 * 0.55
            fin |= C.capsula((bx, by), (tx, ty), 0.75)
            if i % 13 == 0: rayos.append(((bx, by), (tx, ty)))
    # la cola: una pala que sigue el eje más allá de la punta, con radios en abanico
    pc, tc = P[0], T[0]
    cola_pts = []
    for a in np.linspace(-1.25, 1.25, 13):
        ca, sa = math.cos(a), math.sin(a)
        dx_, dy_ = -(tc[0] * ca - tc[1] * sa), -(tc[0] * sa + tc[1] * ca)
        L = 4.0 + 13.0 * max(0.0, 1 - abs(a) / 1.25) ** 1.4
        cola_pts.append((pc[0] + dx_ * L, pc[1] + dy_ * L)); rayos.append(((pc[0] + dx_ * 1.5, pc[1] + dy_ * 1.5), (pc[0] + dx_ * (L - 0.5), pc[1] + dy_ * (L - 0.5))))
    cola = C.poly(curva([(pc[0] + N[0][0] * 6 + tc[0] * 6, pc[1] + N[0][1] * 6 + tc[1] * 6)] + cola_pts +
                        [(pc[0] - N[0][0] * 5 + tc[0] * 6, pc[1] - N[0][1] * 5 + tc[1] * 6)], 6))
    fin |= cola
    fin = ndimage.binary_closing(fin, iterations=1)
    dfin = ndimage.distance_transform_edt(~m)
    hloc = np.maximum(2.0, np.where(cola & ~m, 9.0, 4.0))
    u_fin = np.clip(dfin / hloc, 0, 1)
    fase = np.cos(2 * math.pi * ss[k] / 6.5) * 0.6                                 # la membrana se pliega entre radios
    lado_lomo = t > 0
    If = np.clip(0.22 + 0.16 * fase + 0.4 * u_fin ** 1.5 + np.where(lado_lomo, 0.14, -0.04), 0, 1)
    C.pieza(fin, C.color(If, aleta, dither=0.35), perfil=aleta[7])
    for a, b in rayos:                                                       # radios: espina clara con su sombra
        C.trazo([a, b], aleta[1], solo=fin & ~m)
        C.trazo([(a[0] + 0.7, a[1] + 0.7), (b[0] + 0.7, b[1] + 0.7)], aleta[6], solo=fin & ~m)
    borde_fin = fin & ~ndimage.binary_erosion(fin) & ~m
    C.rgb[borde_fin] = rgb(aleta[2])                                         # el filo fino de la membrana, translúcido
    C.rgb[borde_fin & ((C.xx.astype(int) * 3 + C.yy.astype(int)) % 7 == 0)] = rgb(pal["raya"][2])   # y alguna chispita en el filo
    # ---- la cabeza: hocico romo, frente, mejilla y quijada en una sola masa con el cuello
    oy = dy_cab
    cab_pts = [(5, 31 + oy), (11, 22 + oy), (21, 16 + oy), (33, 14.5 + oy), (44, 19 + oy), (51, 29 + oy), (53, 41 + oy),
               (49, 51 + oy), (40, 56 + oy), (28, 56 + oy), (16, 53 + oy), (8, 49.5 + oy), (4, 45 + oy), (3.5, 38 + oy)]
    cab = C.poly(curva(cab_pts, 8))
    I_cab = np.clip(C.I_esfera(26, 30 + oy, 28, 26, spec=0.5, brillo=14) * 0.6 + C.I_borde(cab, spec=0.3) * 0.45, 0, 1)
    union_I = I_cab * 0 + I
    w = np.clip(ndimage.gaussian_filter(cab.astype(float), 3.0) * 1.6 - 0.3, 0, 1)
    union_I = I * (1 - w) + I_cab * w
    cuerpo = m | cab
    col = C.color(union_I, piel, dither=0.4)
    C.pieza(cuerpo, col, perfil=piel[10])
    # vientre más pálido (contrasombra de pez) y lomo más oscuro
    vtr = cuerpo & ~cab & (t < -0.3)
    f = np.clip((-t - 0.3) / 0.7, 0, 1) * 0.42
    C.rgb[vtr] = (C.rgb[vtr] * (1 - f[vtr][:, None]) + np.array(rgb(pal["vientre"])) * f[vtr][:, None]).astype(np.uint8)
    quij = cab & (C.yy > 46 + oy)
    fq = np.clip((C.yy - 46 - oy) / 10, 0, 1) * 0.35
    C.rgb[quij] = (C.rgb[quij] * (1 - fq[quij][:, None]) + np.array(rgb(pal["vientre"])) * fq[quij][:, None]).astype(np.uint8)
    # piel jaspeada: manchitas oscuras por el lomo y la frente
    ys, xs = np.where(ndimage.binary_erosion(cuerpo, iterations=2) & ((t > 0.05) | (cab & (C.yy < 34 + oy))))
    for _ in range(int(len(xs) / 55)):
        j = rnd.randrange(len(xs)); x, y = xs[j], ys[j]
        e = C.elipse(x, y, rnd.uniform(0.9, 2.0), rnd.uniform(0.7, 1.3), rot=rnd.uniform(0, 3)) & cuerpo
        C.tinte(e, pal["mota"], 0.32)
    # arrugas de la piel en el lado de dentro de las curvas, donde el cuerpo se dobla
    curv = T[:-1, 0] * T[1:, 1] - T[:-1, 1] * T[1:, 0]
    for i in range(40, len(eje) - 30, 9):
        if abs(curv[i]) < 0.008: continue
        lado = 1 if curv[i] > 0 else -1                                      # el lado cóncavo
        a = P[i] + N[i] * lado * R[i] * 0.35; b = P[i] + N[i] * lado * R[i] * 0.9
        C.trazo([tuple(a), tuple(b)], piel[8], solo=m & ~cab)
        C.trazo([tuple(a - T[i] * 1), tuple(b - T[i] * 1)], piel[3], solo=m & ~cab)
    # ---- la raya del costado: trazos de luz en zigzag que se cortan y vuelven, con poros eléctricos debajo
    raya = np.zeros((C.h, C.w), bool); raya2 = np.zeros_like(raya)
    for i in range(6, len(eje) - 26):
        if (ss[i] % 7.0) > 5.0: continue                                     # trazos de luz que se cortan y vuelven
        tt = 0.04 + 0.09 * math.sin(2 * math.pi * ss[i] / 13.0)
        x, y = P[i] + N[i] * tt * R[i]
        if 0 <= int(y) < C.h and 0 <= int(x) < C.w: raya[int(y), int(x)] = True
        x, y = P[i] + N[i] * (tt * R[i] - 1.0)
        if 0 <= int(y) < C.h and 0 <= int(x) < C.w: raya2[int(y), int(x)] = True
    raya2 &= ~raya & m & ~cab
    raya &= m & ~cab
    poros = np.zeros_like(raya)
    for i in range(10, len(eje) - 30, 9):
        x, y = P[i] - N[i] * 0.5 * R[i]
        poros[int(y), int(x)] = True
    for x, y in [(12, 35), (17, 36.5), (22, 37.5), (31, 34), (36, 30), (13, 50), (19, 52), (25, 53), (31, 53)]:   # poros de la cara
        poros[int(y + oy), int(x)] = True
    poros &= cuerpo
    lum = raya | raya2 | poros
    d = ndimage.distance_transform_edt(~lum)
    halo = cuerpo & (d < 5) & ~lum
    fh = (np.clip(1 - d / 5, 0, 1) ** 1.5 * pal["fuerza"])[halo]
    C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(pal["resplandor"])) * fh[:, None]).astype(np.uint8)
    halo_f = fin & ~cuerpo & (d < 4)
    C.tinte(halo_f, pal["resplandor"], 0.25)
    C.rgb[raya2] = rgb(pal["raya"][2])
    C.rgb[raya] = rgb(pal["raya"][1])
    nucleo = raya & (ndimage.convolve(raya.astype(int), np.ones((3, 3), int), mode="constant") >= 3)
    C.rgb[nucleo] = rgb(pal["raya"][0])
    C.rgb[poros] = rgb(pal["raya"][2])
    C.rgb[ndimage.binary_dilation(poros) & ~poros & cuerpo & (C.xx.astype(int) % 2 == 0)] = rgb(pal["raya"][3])
    # ---- branquia: la abertura de la agalla, con su borde que coge la luz
    ag = [(45, 30 + oy), (48.5, 37 + oy), (48, 44 + oy), (45, 49 + oy)]
    C.trazo(curva(ag, 4, cerrada=False), piel[10], solo=cuerpo)
    C.trazo([(x + 1, y) for x, y in curva(ag, 4, cerrada=False)], piel[8], solo=cuerpo)
    C.trazo([(x - 1, y) for x, y in curva(ag, 4, cerrada=False)][2:-2], piel[2], solo=cuerpo)
    # aleta pectoral: un abanico pequeño que nace detrás de la agalla
    pec = C.poly(curva([(47, 41 + oy), (52, 40 + oy), (57, 42.5 + oy), (59, 47 + oy), (55, 48.5 + oy), (49, 46 + oy)], 6))
    ang = np.arctan2(C.yy - 42 - oy, C.xx - 47.5)
    Ip = np.clip(0.42 + 0.2 * np.cos(ang * 12) - 0.15 * np.clip((C.xx - 48) / 11, 0, 1) + 0.15 * (C.yy < 43 + oy), 0, 1)
    C.pieza(pec, C.color(Ip, aleta[1:], dither=0.2), perfil=aleta[7])
    for a in (0.2, 0.5, 0.8):
        C.trazo([(48, 42 + oy), (48 + 11 * math.cos(a), 42 + oy + 7 * math.sin(a))], aleta[6], solo=pec)
    C.trazo([(49, 41 + oy), (55, 41.5 + oy)], aleta[1], solo=pec)
    # ---- la boca abierta: hueco hondo, encías, lengua y dientes de aguja arriba y abajo
    sup = lambda x: 36.2 + oy + (x - 3) * 0.17                                # labio de arriba
    inf = lambda x: 48.5 + oy - (x - 3) * 0.19                                # labio de abajo
    gape = C.poly([(0, sup(0)), (36, sup(36)), (39, 42.6 + oy), (36, inf(36)), (0, inf(0))]) & cuerpo
    prof = np.clip(C.xx / 38, 0, 1)
    Ib = np.clip(0.75 - prof * 0.6 + 0.15 * C.I_borde(gape), 0, 1)
    C.pieza(gape, C.color(Ib, pal["boca"], dither=0.3), perfil=pal["boca"][6])
    lengua = C.elipse(19, inf(19) - 1.6, 9, 2.4, rot=-0.17) & gape
    C.pieza(lengua, C.color(C.I_esfera(17, inf(17) - 2.6, 9, 2.4, spec=0.3), pal["boca"][:5], dither=0.2), perfil=pal["boca"][5])
    C.trazo([(4, sup(4) + 0.8), (34, sup(34) + 0.8)], pal["boca"][2], solo=gape)   # encía
    DIENTE = ["#ffffff", "#e6e4f2", "#b8b4cc", "#7c7894"]
    for j, x in enumerate(np.arange(6.0, 33, 3.6)):
        L = 4.8 - j * 0.3
        if L < 2.0: break
        y0 = sup(x)
        dm = C.poly([(x - 1.5, y0 - 0.2), (x + 1.4, y0 - 0.2), (x + 0.7, y0 + L * 0.7), (x + 1.0, y0 + L)])   # curvo hacia atrás
        C.pieza(dm, C.color(np.clip(0.95 - (C.xx - x + 1) * 0.25, 0, 1), DIENTE, dither=0), perfil=DIENTE[3])
        y1 = inf(x + 1.4)
        dm = C.poly([(x - 0.1, y1 + 0.4), (x + 2.8, y1 + 0.4), (x + 2.1, y1 - L * 0.6), (x + 2.4, y1 - L * 0.9)])
        C.pieza(dm, C.color(np.clip(0.9 - (C.xx - x) * 0.25, 0, 1), DIENTE, dither=0), perfil=DIENTE[3])
    # la punta de la boca abierta: entre los dos labios se ve el aire
    hueco = C.poly([(-1, sup(-1) + 0.6), (5.2, sup(5) + 1.4), (6.2, 42.5 + oy), (5.2, inf(5) - 1.4), (-1, inf(-1) - 0.6)])
    C.dueno[hueco & cuerpo] = -1
    # pliegue de la comisura y la línea de la quijada
    C.trazo(curva([(38, 43 + oy), (42, 47 + oy), (42, 52 + oy)], 4, cerrada=False), piel[9], solo=cuerpo)
    C.trazo(curva([(39, 42 + oy), (43, 46 + oy), (43.2, 51 + oy)], 4, cerrada=False), piel[3], solo=cuerpo)
    # labio de arriba con grosor: arista clara encima de la boca
    C.trazo([(5, sup(5) - 1), (34, sup(34) - 1)], piel[2], solo=cuerpo & ~gape)
    # ---- narina en tubo sobre el hocico
    a, b = (13, 28.5 + oy), (9, 24 + oy)
    C.pieza(C.capsula(a, b, 2.2, 1.7), C.color(C.I_cil(a, b, 2.2, spec=0.5), piel, dither=0), perfil=piel[10])
    C.pieza(C.elipse(b[0], b[1], 1.7, 1.3, rot=0.8), C.color(C.I_esfera(b[0] - 0.5, b[1] - 0.5, 1.8, 1.4, spec=0.3), piel[:6], dither=0), perfil=piel[10])
    C.px([b, (b[0] + 0.6, b[1] + 0.4)], "#0a0c1a"); C.px([(b[0] - 1.2, b[1] - 0.6)], piel[1])
    # ---- el ojo: cuenca honda, globo con iris eléctrico, y el arco de la ceja; la presumida lo entorna
    ex, ey = 27, 27.5 + oy
    C.oscurece(C.elipse(ex + 0.6, ey + 0.4, 6.4, 5.6) & cuerpo, 0.72)
    ojo(C, ex, ey, 4.2, 3.9, pal["iris"], pupila="#081020", cuenca="#0c1226")
    C.px([(ex - 2, ey - 1.6), (ex - 1, ey - 2.2)], "#ffffff")
    if presumida:                                                            # párpado caído: mira por encima del hombro
        lid = C.elipse(ex, ey, 5.0, 4.7) & (C.yy < ey + 0.4 - 0.2 * (C.xx - ex))
        C.pieza(lid, C.color(np.clip(0.35 + 0.6 * C.I_esfera(ex - 1, ey - 2.5, 5.4, 5.2, spec=0.5), 0, 1), piel), perfil=piel[8])
        borde = [(ex - 4.8, ey + 1.2), (ex, ey + 0.4), (ex + 4.8, ey - 0.6)]
        C.trazo(borde, piel[10]); C.trazo([(x, y - 1) for x, y in borde][1:], piel[6])
        C.trazo([(ex + 4.4, ey - 0.6), (ex + 6.2, ey - 2.2)], piel[10])         # rabillo alargado, como pintado
        C.px([(ex - 2, ey - 2.6), (ex - 1, ey - 3)], piel[0])
    else:
        ceja = C.poly(curva([(ex - 6.4, ey - 2.4), (ex - 2, ey - 6.6), (ex + 4.4, ey - 6.2), (ex + 6.6, ey - 3.4), (ex + 2.4, ey - 3.8), (ex - 3, ey - 2.4)], 6))
        C.pieza(ceja, C.color(C.I_borde(ceja, spec=0.4), piel), perfil=piel[10])   # ceño de hueso: mira de mala uva
    return m, cuerpo, eje, P, N, R


def anguila():
    C = CompL(128, 96); rnd = random.Random(108)
    ctrl = [(113, 80), (106, 70), (96, 65), (85, 69), (74, 78), (62, 83), (52, 78), (46, 66), (42, 52), (39, 40)]
    m, cuerpo, eje, P, N, R = anguila_en(C, ctrl, BASE, rnd)
    # chispas que saltan de la raya hacia fuera (las rayas chisporrotean)
    for (x, y, a, L) in [(64, 66, -1.9, 12), (95, 59, -1.4, 10), (110, 62, -0.9, 9), (74, 90, 1.8, 7), (20, 14, -2.2, 9), (56, 92, 2.6, 6)]:
        chispa(C, x, y, a, L, rnd)
    return C


def anguila_relampago():
    C = CompL(152, 96); rnd = random.Random(148)
    # la misma anguila, estirada: más larga y casi recta, con la cabeza alta y el lomo arqueado de presumida
    ctrl = [(138, 62), (128, 56), (116, 57), (104, 64), (91, 70), (78, 72), (65, 67), (55, 60), (47, 50), (41, 38)]
    m, cuerpo, eje, P, N, R = anguila_en(C, ctrl, RELAMPAGO, rnd, rmax=10.2, dy_cab=-2.0, presumida=True)
    # luz que la recorre por dentro: una veta blanca a lo largo del lomo
    for i in range(20, len(eje) - 40, 2):
        x, y = P[i] + N[i] * 0.42 * R[i]
        if (i // 6) % 3: C.px([(x, y)], "#ffffff")
    # rayos amarillos y chispas azules por todo el cuerpo
    for (x, y, a, L) in [(70, 54, -1.7, 13), (104, 52, -1.3, 12), (134, 48, -1.0, 10), (90, 84, 1.7, 8), (60, 86, 2.0, 7)]:
        chispa(C, x, y, a, L, rnd, nucleo="#fffbe0", medio="#ffe27a", halo="#e0a030")
    for (x, y, a, L) in [(18, 12, -2.3, 9), (120, 76, 1.3, 7), (146, 74, 1.0, 6)]:
        chispa(C, x, y, a, L, rnd)
    # destellos de presumida: estrellitas de cuatro puntas junto a la cabeza y la cola
    for (x, y, r) in [(58, 12, 3), (8, 58, 2), (150, 48, 2)]:
        for k in range(1, r + 1):
            c = "#ffffff" if k < r else "#9bdcff"
            C.luz([(x + k, y), (x - k, y), (x, y + k), (x, y - k)], c)
        C.luz([(x, y)], "#ffffff")
    return C


GUIONES = {"B_ANGUILA": anguila, "V_ANGUILA_R": anguila_relampago}
