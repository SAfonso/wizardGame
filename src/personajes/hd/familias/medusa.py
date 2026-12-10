# Familia de la medusa flotante: B_MEDUSA y su variante V_MEDUSA_CH (medusa de chispas).
# Campana de gelatina violeta, brillante y translúcida: a través se ven el estómago, las cuatro gónadas en
# herradura y el nacimiento de los brazos. El margen ondula en lóbulos y se curva hacia abajo en los lados;
# entre lóbulo y lóbulo nacen los tentáculos, finos, cada uno con su largo y su vaivén, con nematocistos.
# Del centro cuelgan los brazos orales, cortinas con el borde fruncido en volantes. Flota alta.
# La de chispas es la misma medusa con su misma gelatina lila; solo las sombras y los reflejos viran al cian
# eléctrico, y lleva puesto su material: una descarga que nace de las gónadas y se ve a través de la campana,
# arcos que saltan de un tentáculo a otro y chispas que salen del borde (no las tira: las lleva puestas).
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from villanos_hd import curva, plano_color
from anguila import CompL, tubo, raster, zigzag, tira, mezcla, descarga

GEL = tonos(["#fff2ff", "#f2c8f6", "#d89ae6", "#b66ccc", "#9048ae", "#6a2e8a", "#44195e"], 11)
BRAZO = tonos(["#ffe8f6", "#f6b8de", "#de88c6", "#bc5aaa", "#8e3a88", "#5e2262"], 9)
TENT = tonos(["#fbe2fb", "#e6b8f0", "#c890dc", "#a468c0", "#7a4698", "#52286e"], 8)
VIOLETA = dict(gel=GEL, brazo=BRAZO, tent=TENT, gonada=["#ffd6f2", "#f4a0dc", "#d670c0", "#a8469c", "#722a70", "#4a1a4c"],
               luz="#ffffff", sat="#a43cc4")
CIAN = "#7ce8ff"


def _vira(r, nl, no, fl=(0.45, 0.25, 0.1), fo=(0.15, 0.25, 0.35)):
    """La misma rampa; solo las luces (nl primeras) y las sombras hondas (no últimas) viran al cian."""
    return [mezcla(c, "#d8fcff", f) for c, f in zip(r[:nl], fl)] + r[nl:len(r) - no] + \
           [mezcla(c, "#123c5e", f) for c, f in zip(r[len(r) - no:], fo)]


CHISPAS = dict(VIOLETA, gel=_vira(GEL, 3, 3), brazo=_vira(BRAZO, 2, 2, fl=(0.25, 0.1), fo=(0.2, 0.3)), tent=_vira(TENT, 2, 2, fo=(0.2, 0.3)))
CH = ("#ffffff", CIAN, "#2f9fd8")                                            # núcleo, borde, halo


def tentaculo(C, x0, y0, largo, fase, amp, r0, ramp, rnd, f=1.0, deriva=0.0):
    """Filamento que cuelga y se afina hacia la punta, con su propio vaivén y nematocistos irregulares."""
    n = 60; pts = []; fr = rnd.uniform(3.6, 5.0)
    for j in range(n + 1):
        t = j / n
        x = x0 + amp * math.sin(fase + t * fr) * t ** 0.7 + deriva * t ** 1.5
        pts.append((x, y0 + largo * t))
    eje = curva(pts[::6], 6, cerrada=False)[::-1]                            # tubo() quiere el eje de la punta a la raíz
    S = np.linspace(0, 1, len(eje))
    rad = 0.56 + (r0 - 0.56) * S ** 1.1
    nem = []
    for _ in range(rnd.randint(3, 5)):                                       # engrosamientos: nematocistos
        c = rnd.uniform(0.22, 0.8); a = rnd.uniform(0.35, 0.75); w = rnd.uniform(0.02, 0.045)
        rad = rad + a * np.exp(-((S - c) / w) ** 2); nem.append(int(c * (len(eje) - 1)))
    m, I, k, t, P, T, N, R = tubo(C, eje, rad)
    I = np.clip(0.28 + 0.62 * I, 0, 1) * f                                   # translúcido: poco contraste
    C.pieza(m, C.color(I, ramp, dither=0.2), perfil=ramp[6])
    for i in nem:                                                            # cada nematocisto, con su brillo
        x, y = P[i] - N[i] * R[i] * 0.3 + np.array([-0.3, -0.3])
        if 0 <= int(y) < C.h and 0 <= int(x) < C.w and m[int(y), int(x)]: C.px([(x, y)], ramp[0] if f >= 1 else ramp[1])
    return m, P, R


def brazo_oral(C, x0, y0, largo, fase, w0, ramp, rnd, f=1.0, deriva=0.0):
    """Brazo oral: cortina que se pliega y ondula, oscura y saturada arriba (en la sombra de la campana), que se
    aclara hacia abajo solo por el canto izquierdo y acaba deshilachada en volantes de largos distintos."""
    pts = [(x0 + 3.2 * math.sin(fase + t * 3.6) * t + deriva * t, y0 + largo * t) for t in np.linspace(0, 1, 9)]
    eje = curva(pts, 10, cerrada=False)[::-1]
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(eje), axis=0).T))]  # longitud desde la punta
    S = seg / seg[-1]                                                        # 0 en la punta, 1 arriba
    ph1, ph2 = rnd.uniform(0, 6), rnd.uniform(0, 6)
    base_w = w0 * (0.5 + 0.5 * S ** 0.6) * (0.82 + 0.22 * np.sin(seg / 5.5 + ph1)) * (0.45 + 0.55 * np.clip((1 - S) / 0.14, 0, 1))
    base_w = base_w * (1 + 0.25 * np.clip(1 - seg / 12, 0, 1))                # se abre un poco donde se deshilacha
    el = base_w + 0.6 * np.sin(seg / 1.6 + ph2) + 0.25 * np.sin(seg / 0.85 + ph1)   # volantes de cada lado, desacompasados
    er = base_w + 0.6 * np.sin(seg / 1.5 + ph1 + 1.7) + 0.25 * np.sin(seg / 0.9 + ph2)
    el = np.maximum(el, 0.6); er = np.maximum(er, 0.6)
    Rm = np.maximum(el, er) + 0.5
    m0, I0, k, t, P, T, N, R = tubo(C, eje, Rm)
    lat = t * R[k]                                                           # distancia con signo al eje (- izquierda)
    m = m0 & (((lat >= 0) & (lat <= er[k])) | ((lat < 0) & (-lat <= el[k])))
    u = np.where(lat >= 0, lat / er[k], lat / el[k])
    along = (C.xx - P[k, 0]) * T[k, 0] + (C.yy - P[k, 1]) * T[k, 1]
    sp = seg[k] + along                                                      # largo desde la punta, también en el remate
    # el remate: lenguas de volante de anchos y largos distintos, con su punta redonda
    n_l = rnd.choice((3, 4)); cs = np.linspace(-0.72, 0.72, n_l) + np.array([rnd.uniform(-0.1, 0.1) for _ in range(n_l)])
    es = rnd.sample([0.0, 2.4, 4.6, 6.8][:n_l + 1], n_l); Lz = 9.0
    corte = np.full(m.shape, Lz)
    for c_, e_ in zip(cs, es):
        w_ = rnd.uniform(0.26, 0.38)
        prof_ = np.clip(1 - ((u - c_) / w_) ** 2, 0, 1) ** 0.5
        corte = np.minimum(corte, Lz - (Lz - e_) * prof_)
    m &= sp >= corte
    lab, nl = ndimage.label(m)                                               # ninguna lengua suelta: solo la pieza principal
    if nl > 1: m = lab == (1 + int(np.argmax(ndimage.sum(m, lab, range(1, nl + 1)))))
    lengua_m = m & (sp < Lz + 1)
    phi = 2 * math.pi * (u * 0.85 + 0.22 * np.sin(seg[k] / 6.0 + ph1) + ph2 / 6)   # pliegues a lo largo, que serpentean
    nx = 0.55 * np.sin(phi) + 0.45 * u
    I = C._I(nx, np.zeros_like(nx) - 0.15, np.ones_like(nx), spec=0.15, brillo=8)
    abajo = np.clip(1 - sp / seg[-1], 0, 1)                                  # 0 arriba, 1 en la punta
    I = I * (0.5 + 0.22 * abajo)                                             # arriba, en la sombra de la campana
    izq = np.clip((-u - 0.35) / 0.65, 0, 1)                                  # el canto izquierdo coge la luz al bajar
    I = I + 0.3 * izq * abajo ** 0.8
    vol = np.abs(u) > 0.72                                                   # el volante: más fino
    I = np.where(vol & (u < 0), I + 0.06, np.where(vol, I - 0.04, I))
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.2), perfil=ramp[7])
    yo = C.dueno == len(C.piezas) - 1
    filo = m & ~ndimage.binary_erosion(m) & yo
    gy, gx = np.gradient(ndimage.gaussian_filter(m.astype(float), 0.9))
    C.tinte(filo & (gx > 0.05) & (abajo > 0.25), ramp[1], 0.6 * f)          # canto claro solo a la izquierda, ya abajo
    C.rgb[filo & (gx + gy < -0.05) & yo] = rgb(ramp[7])
    # entre lengua y lengua, el pliegue se hunde en sombra
    hueco = ndimage.binary_dilation(lengua_m, iterations=1) & ~lengua_m
    sh = (ndimage.shift(hueco.astype(float), (0, 1), order=0) > 0) & lengua_m & yo
    C.oscurece(sh, 0.8)
    return m


def medusa_en(C, pal, rnd, electrica=False):
    gel, br, te = pal["gel"], pal["brazo"], pal["tent"]
    cx, ax = 52.0, 41.0
    y_rim = lambda x: 45.0 + 8.0 * ((x - cx) / ax) ** 2                      # el margen se curva hacia abajo en los lados
    # ---- lóbulos del margen, de anchos desiguales; entre ellos, las muescas de donde nacen los tentáculos
    muescas = [cx - ax]
    while muescas[-1] < cx + ax - 6:
        muescas.append(muescas[-1] + rnd.uniform(6.5, 13.0))
    muescas[-1] = cx + ax
    # lóbulos redondos de ancho y hondo distintos; al suavizar, las muescas entre ellos quedan redondeadas
    xs_b = np.arange(cx - ax, cx + ax + 0.01, 0.25); ys_b = np.zeros_like(xs_b)
    for n0, n1 in zip(muescas, muescas[1:]):
        h = rnd.uniform(2.8, 5.0) * (0.7 + 0.3 * min(1, (n1 - n0) / 10))
        sel = (xs_b >= n0) & (xs_b <= n1); q = (xs_b[sel] - n0) / (n1 - n0)
        ys_b[sel] = y_rim(xs_b[sel]) - 0.6 + h * np.sin(np.pi * q) ** 0.55
    ys_b = ndimage.gaussian_filter1d(ys_b, 4.0, mode="nearest")
    borde = list(zip(xs_b, ys_b))
    arriba = [(cx - ax, y_rim(cx - ax) - 0.6), (cx - ax - 0.8, 40), (cx - 39, 27), (cx - 31, 15), (cx - 19, 7.5), (cx - 6, 5),
              (cx + 6, 5), (cx + 19, 7.5), (cx + 31, 15), (cx + 39, 27), (cx + ax + 0.8, 40), (cx + ax, y_rim(cx + ax) - 0.6)]
    camp = C.poly(curva(arriba, 10, cerrada=False) + borde[::-1])
    # ---- tentáculos de atrás: nacen del margen de atrás, más oscuros, detrás de todo
    for x0 in (cx - 30, cx - 14, cx + 3, cx + 19, cx + 33):
        x0 += rnd.uniform(-2, 2)
        tentaculo(C, x0, y_rim(x0) - 4, rnd.uniform(40, 58), rnd.uniform(0, 6), rnd.uniform(2, 3.5), 1.2, te, rnd,
                  f=0.62, deriva=rnd.uniform(-3, 3))
    # ---- lo que se ve a través de la campana: la pared de atrás, el estómago y las gónadas
    Iback = np.clip(0.62 - 0.4 * np.clip((C.yy - 14) / 34, 0, 1) - 0.15 * np.abs(C.xx - cx) / ax, 0, 1)
    C.pieza(camp, C.color(Iback, gel[2:], dither=0.4), perfil=None)
    gon = [(cx - 7.5, 20.5, 4.6, 2.9, 0.8), (cx + 7.5, 20.5, 4.6, 2.9, 0.8), (cx - 11.5, 28.0, 6.2, 3.9, 1.05), (cx + 11.5, 28.0, 6.2, 3.9, 1.05)]
    for gx, gy, rx, ry, f in gon:                                            # herraduras: anillos abiertos hacia el centro
        ani = C.elipse(gx, gy, rx, ry) & ~C.elipse(gx + 0.2, gy + 0.1, rx * 0.5, ry * 0.42)
        lado = 1 if gx > cx else -1
        ani &= ~(C.elipse(gx - lado * rx * 0.55, gy + ry * 0.15, rx * 0.4, ry * 0.32))
        Ig = np.clip(C.I_esfera(gx - rx * 0.35, gy - ry * 0.4, rx * 1.1, ry * 1.2, spec=0.5) * f, 0, 1)
        C.pieza(ani & camp, C.color(Ig, pal["gonada"], dither=0.15), perfil=pal["gonada"][5])
        C.px([(gx - rx * 0.55, gy - ry * 0.55)], "#ffffff" if f >= 1 else pal["gonada"][0])
        if electrica and f >= 1:                                             # cargada: el hueco de la herradura se enciende
            hueco_g = C.elipse(gx + 0.2, gy + 0.1, rx * 0.5, ry * 0.42) & camp & ~ani
            fg = np.clip(1 - np.hypot((C.xx - gx) / (rx * 0.5), (C.yy - gy) / (ry * 0.42)), 0, 1) * 0.5 + 0.25
            C.rgb[hueco_g] = (C.rgb[hueco_g] * (1 - fg[hueco_g][:, None]) + np.array(rgb(CIAN)) * fg[hueco_g][:, None]).astype(np.uint8)
        gon_m = ani if gx == gon[0][0] else gon_m | ani
    # el estómago: cruz de brazos redondos entre las gónadas, translúcida, con su luz arriba a la izquierda,
    # que baja ensanchándose hasta donde nacen los brazos orales
    cruz = (C.elipse(cx, 25.5, 4.0, 3.8) | C.capsula((cx, 25.5), (cx, 16.5), 2.4, 2.0) | C.capsula((cx, 25), (cx - 9.5, 23.8), 2.2, 1.6) |
            C.capsula((cx, 25), (cx + 9.5, 23.8), 2.2, 1.6) | C.capsula((cx, 27), (cx, 43), 2.6, 5.2))
    est = (ndimage.gaussian_filter(cruz.astype(float), 1.0) > 0.45) & camp
    Ie = np.clip(C.I_esfera(cx - 2.5, 21.5, 8, 11, spec=0.3) * 0.85 - 0.28 * np.clip((C.yy - 29) / 14, 0, 1), 0, 1)
    col_e = C.color(np.clip(Ie * 1.1, 0, 1), br, dither=0.3).astype(float)
    col_e = (col_e * 0.8 + C.rgb.astype(float) * 0.2).astype(np.uint8)       # se ve la pared de atrás a través
    C.pieza(est, col_e, perfil=br[6])
    C.px([(cx - 2, 23), (cx - 1.5, 17.5)], br[0])                             # su brillo
    venas = np.zeros((C.h, C.w), bool)
    if electrica:                                                            # la descarga nace de las gónadas, por dentro
        nucv = np.zeros_like(venas)
        for (gx, gy, rx, ry, _), angs in zip(gon[2:], ((-2.75, 2.75), (-0.4, 0.4))):
            for a in angs:
                L = rnd.uniform(12, 16)
                p = zigzag(gx + math.cos(a) * (rx + 0.3), gy + math.sin(a) * (ry + 0.3), a, L, rnd, quiebro=(0.8, 1.8), paso=2.8)
                fu, de = tira(C, p, 0.75, fino=0.3); venas |= fu; nucv |= de
                q = p[len(p) // 2]; s = rnd.choice((-1, 1))
                p2 = zigzag(q[0], q[1], a + s * 0.8, L * 0.4, rnd, quiebro=(0.5, 1.0), paso=2.2)
                fu, de = tira(C, p2, 0.3, fino=0.35); venas |= fu
        venas &= camp; nucv &= venas
        # su luz se funde en la gelatina: se degrada con la distancia y es más intensa junto a las gónadas
        d = ndimage.distance_transform_edt(~venas)
        cerca_g = np.clip(1 - ndimage.distance_transform_edt(~gon_m) / 14, 0.25, 1)
        halo = camp & (d < 6) & ~venas & ~gon_m
        fh = ndimage.gaussian_filter(np.clip(1 - d / 6, 0, 1) ** 2 * 0.45 * cerca_g, 0.8)[halo]
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb(CIAN)) * fh[:, None]).astype(np.uint8)
        C.rgb[venas] = rgb(CIAN); C.rgb[nucv] = rgb("#ffffff")
    # ---- brazos orales: dos detrás, dos grandes delante; nacen bajo el estómago, dentro de la campana
    brazo_oral(C, cx - 12, 41, 42, 1.9, 4.2, br, rnd, f=0.72, deriva=-5)
    brazo_oral(C, cx + 13, 41, 44, 0.6, 4.2, br, rnd, f=0.72, deriva=6)
    brazo_oral(C, cx - 6, 40, 56, 3.4, 6.6, br, rnd, deriva=-4)
    brazo_oral(C, cx + 7, 40, 58, 0.2, 6.6, br, rnd, deriva=5)
    # ---- tentáculos de delante: nacen en las muescas del margen
    tents = []
    for x0 in muescas:
        if abs(x0 - cx) < 9: continue                                        # las del centro quedan detrás de los brazos
        y0 = y_rim(x0) - 1.2
        if abs(x0 - cx) > ax - 1: x0 += 1.5 if x0 < cx else -1.5
        tents.append(tentaculo(C, x0, y0, rnd.uniform(42, 66), rnd.uniform(0, 6), rnd.uniform(2.2, 4.0), 1.55, te, rnd,
                               deriva=rnd.uniform(-4, 4) + (x0 - cx) * 0.08))
    # los huequitos que quedan entre brazos y tentáculos, en la sombra de dentro (no dejan pasar el fondo)
    sil = C.dueno >= 0
    lab, nlab = ndimage.label(ndimage.binary_fill_holes(sil) & ~sil)
    for j in range(1, nlab + 1):
        h_ = lab == j
        if h_.sum() <= 8: C.rgb[h_] = rgb(br[8]); C.dueno[h_] = len(C.piezas) - 1
    # ---- la campana de delante: gelatina translúcida, más saturada y opaca en el borde, clara por dentro
    detras = C.rgb.astype(float)
    de = ndimage.distance_transform_edt(camp)
    I = np.clip(C.I_esfera(cx - 7, 30, ax + 5, 44, spec=0.35, brillo=10) * 0.7 + C.I_borde(camp, spec=0.1) * 0.3, 0, 1)
    frente = C.color(I, gel, dither=0.35).astype(float)
    sat = np.clip(1 - de / 4.5, 0, 1)
    frente = frente * (1 - sat[..., None] * 0.4) + np.array(rgb(pal["sat"]), float) * sat[..., None] * 0.4 * (1 - I[..., None])
    # el margen: una franja fina más translúcida que el resto, que deja ver lo que cuelga detrás
    margen = camp & ~ndimage.binary_erosion(camp, structure=[[0, 0, 0], [0, 1, 0], [0, 1, 0]], iterations=2) & (C.yy > 40)
    alfa = np.clip(0.42 + 0.55 * np.clip(1 - de / 7, 0, 1) ** 1.2 + 0.2 * np.clip((22 - C.yy) / 16, 0, 1), 0, 0.97)
    alfa = np.where(margen, 0.5, alfa)
    frente = np.where(margen[..., None], np.array(rgb(gel[2]), float), frente)
    col = (frente * alfa[..., None] + detras * (1 - alfa[..., None])).astype(np.uint8)
    C.pieza(camp, col, perfil=gel[9])
    # encima del margen, el canto de la campana gruesa: más oscuro, y el filo del margen claro solo a la izquierda
    canto_c = (ndimage.shift(margen.astype(float), (-1, 0), order=0) > 0) & camp & ~margen
    C.oscurece(canto_c, 0.84)
    fondo_m = margen & ~(ndimage.shift(camp.astype(float), (-1, 0), order=0) > 0)
    C.tinte(fondo_m & (C.xx < cx + 10), gel[1], 0.35)
    # el estómago se sigue leyendo a través de la gelatina: su contorno algo más hondo y su luz arriba a la izquierda
    est_r = est & ~ndimage.binary_erosion(est)
    C.tinte(est_r & (C.yy < 38), br[5], 0.3)
    C.tinte(ndimage.binary_erosion(est) & (Ie > 0.62), br[0], 0.25)
    # especular nítido arriba a la izquierda (la gelatina mojada) y un segundo reflejo pequeño
    arco = curva([(cx - 29, 25), (cx - 26, 17), (cx - 20, 11.5), (cx - 13, 9)], 6, cerrada=False)
    esp = np.zeros_like(camp)
    for j, (a, b) in enumerate(zip(arco, arco[1:])):
        esp |= C.capsula(a, b, 1.1 if 4 < j < 14 else 0.6)
    esp &= camp
    C.tinte(ndimage.binary_dilation(esp, iterations=2) & camp & ~esp, gel[0], 0.35)
    C.rgb[esp] = rgb(gel[0]); C.rgb[ndimage.binary_erosion(esp)] = rgb(pal["luz"])
    C.px([(cx - 32, 31), (cx - 32, 32), (cx - 31, 33)], gel[0])
    if electrica:
        C.tinte(venas & camp, "#ffffff", 0.4)                               # la descarga se ve a través de la gelatina
        dv = ndimage.distance_transform_edt(~venas)
        zona = camp & (dv < 4) & ~venas
        fz = ndimage.gaussian_filter(np.clip(1 - dv / 4, 0, 1) ** 2 * 0.22 * cerca_g, 0.7)[zona]
        C.rgb[zona] = (C.rgb[zona] * (1 - fz[:, None]) + np.array(rgb(CIAN)) * fz[:, None]).astype(np.uint8)
    # ningún píxel suelto flotando: las migas que se quedan separadas de la medusa se quitan
    lab, nl = ndimage.label(C.dueno >= 0)
    if nl > 1:
        tam = ndimage.sum(C.dueno >= 0, lab, range(1, nl + 1))
        for j, z in enumerate(tam):
            if z < 12: C.dueno[lab == j + 1] = -1
    return camp, tents, muescas, y_rim


def medusa():
    C = CompL(104, 122); rnd = random.Random(106)
    medusa_en(C, VIOLETA, rnd)
    return C


def medusa_chispas():
    C = CompL(104, 122); rnd = random.Random(155)
    camp, tents, muescas, y_rim = medusa_en(C, CHISPAS, rnd, electrica=True)
    tent_m = np.zeros_like(camp)
    for m, P, R in tents: tent_m |= m
    # arcos que saltan de un tentáculo al de al lado: zigzag continuo, con reflejo en los dos que tocan
    for a, b, fa, fb in [(0, 1, 0.45, 0.5), (len(tents) - 2, len(tents) - 1, 0.6, 0.55), (1, 2, 0.75, 0.72)]:
        Pa, Pb = tents[a][1], tents[b][1]
        pa = Pa[int(len(Pa) * (1 - fa))]; pb = Pb[int(len(Pb) * (1 - fb))]
        L = math.hypot(pb[0] - pa[0], pb[1] - pa[1]); ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
        pts = zigzag(pa[0], pa[1], ang, L, rnd, quiebro=(0.8, 1.8), paso=2.6)
        pts[-1] = tuple(pb)
        fu, de = tira(C, pts, 0.35, fino=0.6)
        d = ndimage.distance_transform_edt(~fu)
        for q in (a, b):
            zona = tents[q][0] & (d < 6)
            fh = (np.clip(1 - d / 6, 0, 1) * 0.6)[zona]
            C.rgb[zona] = (C.rgb[zona] * (1 - fh[:, None]) + np.array(rgb(CIAN)) * fh[:, None]).astype(np.uint8)
        C.luz_m(fu & ~de, CIAN); C.luz_m(de, "#ffffff")
    # nematocistos cargados: algunos brillan con su halo cian a lo largo de los tentáculos
    for m, P, R in tents:
        for i in range(8, len(P) - 8, 23):
            x, y = P[i]
            C.tinte(C.elipse(x, y, 2.2, 2.2) & m, CIAN, 0.45)
            if m[int(y), int(x)]: C.px([(x, y)], "#ffffff")
    # chispas cortas que salen del borde, entre lóbulo y lóbulo
    piel = camp | tent_m
    for x0, ang, L in [(muescas[0] + 0.5, 2.6, 7), (muescas[-1] - 0.5, 0.55, 7), (muescas[2], 1.9, 5)]:
        descarga(C, x0, y_rim(x0) + 0.5, ang, L, rnd, CH, grosor=0.8, rama=False, piel=piel, reflejo=0.4, alcance=5)
    return C


GUIONES = {"B_MEDUSA": medusa, "V_MEDUSA_CH": medusa_chispas}
