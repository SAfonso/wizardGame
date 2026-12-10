# Familia de la medusa flotante: B_MEDUSA y su variante V_MEDUSA_CH (medusa de chispas).
# Campana de gelatina violeta, brillante y translúcida, con verruguitas en la piel; por dentro se ven la
# campana interior, los cuatro lóbulos en trébol y los canales. Vista un poco desde abajo: el borde es un
# óvalo festoneado con la boca de la campana en sombra, de la que salen los brazos orales con volantes;
# los tentáculos finos cuelgan del borde. Flota alta.
# La de chispas es la misma medusa cargada de electricidad: la gelatina se enfría hacia el lavanda, los
# lóbulos son núcleos de luz, los canales son venas de relámpago y por los tentáculos corren chispas.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from villanos_hd import curva, plano_color
from anguila import CompL, tubo, chispa, raster

VIOLETA = dict(
    gel=tonos(["#fff2ff", "#f2c8f6", "#d89ae6", "#b66ccc", "#9048ae", "#6a2e8a", "#44195e"], 11),
    brazo=tonos(["#ffe8f6", "#f6b8de", "#de88c6", "#bc5aaa", "#8e3a88", "#5e2262"], 9),
    tent=tonos(["#f6d2f8", "#d8a0e8", "#b070cc", "#864aa6", "#5c2c7a", "#381852"], 8),
    gonada=["#f8b4e8", "#dc74ca", "#ac46a6", "#7a2a7e", "#4c1a52"],
    cav=tonos(["#9a5ab8", "#76389a", "#562476", "#3a1652", "#220c34"], 7),
    luz="#fff6ff", verruga="#fce0ff", canal="#fbe4ff",
)
CHISPAS = dict(
    gel=tonos(["#ffffff", "#e4f0ff", "#d0b8f2", "#a884d6", "#7a58b6", "#46328e", "#221a5a"], 11),
    brazo=tonos(["#f4f8ff", "#e0c4f4", "#c48ade", "#9a5cbe", "#663e96", "#36266a"], 9),
    tent=tonos(["#e8f4ff", "#c8b8f0", "#a080d6", "#7650ae", "#4a3086", "#281a58"], 8),
    gonada=["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc"],
    cav=tonos(["#6a66c0", "#4a449c", "#322c78", "#201c54", "#120e34"], 7),
    luz="#ffffff", verruga="#e4f6ff", canal="#9bdcff",
)
CHISPA = ["#ffffff", "#d8f4ff", "#9bdcff", "#58b4ec", "#2f7fcc"]


def tentaculo(C, x0, y0, largo, fase, r0, f, ramp, rnd, deriva=0.0, rizo=1, cuentas="#ffffff", sombra=None):
    """Tentáculo fino que cuelga y ondula, cada vez más delgado, con anillos de cápsulas urticantes y la punta rizada."""
    pts = []
    for j in range(13):
        t = j / 12
        pts.append((x0 + 3.2 * math.sin(fase + t * 5.0) * t ** 0.6 + deriva * t, y0 + largo * t))
    ex, ey = pts[-1]
    pts += [(ex + rizo * 2.4, ey + 2.2), (ex + rizo * 4.0, ey + 0.4), (ex + rizo * 3.0, ey - 1.4)]   # la punta se enrosca
    eje = curva(pts, 8, cerrada=False)
    eje = eje[::-1]                                                          # tubo() quiere el eje de la punta a la raíz
    S = np.linspace(0, 1, len(eje))
    m, I, k, t, P, T, N, R = tubo(C, eje, 0.55 + (r0 - 0.55) * S ** 0.8)
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=0.15), perfil=sombra or ramp[7])
    for i in range(len(eje) - 6, 4, -7):                                     # anillos: cuenta clara a la luz, sombra debajo
        x, y = P[i] + N[i] * 0.3
        C.px([(x - 0.5, y)], cuentas)
        C.px([(x + 0.8, y + 0.8)], ramp[6] if f >= 1 else ramp[7])
    return m, P


def brazo_oral(C, x0, y0, largo, fase, w0, f, ramp, rnd, deriva=0.0, filo="#ffffff", tapa=None):
    """Brazo oral: una cinta gruesa que cuelga con los bordes fruncidos en volantes, y sus pliegues de luz y sombra.
    tapa: lo que queda por delante (la campana), para que el brazo salga de dentro de la boca."""
    pts = [(x0 + 3.0 * math.sin(fase + t * 4.2) * t + deriva * t, y0 + largo * t) for t in np.linspace(0, 1, 9)]
    eje = curva(pts, 10, cerrada=False)[::-1]
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(eje), axis=0).T))]
    S = np.linspace(0, 1, len(eje))                                          # 0 en la punta, 1 arriba
    radios = w0 * (0.3 + 0.7 * S ** 0.7)
    m, I, k, t, P, T, N, R = tubo(C, eje, radios)
    pl = np.cos(seg[k] / 2.0) * np.abs(t) ** 1.5                              # la cinta se tuerce: pliegues de luz y sombra
    I = np.clip(I * 0.72 + 0.25 * pl + 0.08, 0, 1)
    # los volantes: lóbulos fruncidos a los dos lados, alternados, cada uno con su volumen
    vol = np.zeros_like(m); Iv = np.zeros_like(I); best = np.full(I.shape, -9.0)
    paso = 2.4
    for j, i in enumerate(range(len(eje) - 1, 0, -max(1, int(paso / (seg[1] - seg[0] + 1e-9))))):
        if S[i] > 0.97: continue
        for lado in (-1, 1):
            if (j + (lado > 0)) % 2: continue
            r = R[i] * 0.42 + 0.8
            x, y = P[i] + N[i] * lado * (R[i] + r * 0.2)
            ang = math.atan2(T[i][1], T[i][0]) + lado * 0.35
            e = C.elipse(x, y, r * 1.7, r * 0.75, rot=ang)
            u = ((C.xx - x) * math.cos(ang) + (C.yy - y) * math.sin(ang)) / (r * 1.7)
            v = (-(C.xx - x) * math.sin(ang) + (C.yy - y) * math.cos(ang)) / (r * 0.75)
            z = 1 - u * u - v * v
            Ie = C._I(u * math.cos(ang) - v * math.sin(ang) * 0.6, u * math.sin(ang) + v * math.cos(ang) * 0.6, np.sqrt(np.clip(z, 0, 1)) + 0.3, spec=0.25)
            upd = e & ~m & (z > best); Iv[upd] = Ie[upd]; best[upd] = z[upd]; vol |= e
    vol &= ~m
    m_t = m | vol; I = np.where(vol, Iv * 0.85, I)
    if tapa is not None: m_t &= ~tapa
    C.pieza(m_t, C.color(np.clip(I * f, 0, 1), ramp, dither=0.25), perfil=ramp[8])
    yo = C.dueno == len(C.piezas) - 1
    plieg = vol & ndimage.binary_dilation(m) & yo                            # donde el volante se pliega sobre la cinta
    C.rgb[plieg] = rgb(ramp[6] if f >= 1 else ramp[7])
    borde = m_t & ~ndimage.binary_erosion(m_t) & yo
    C.rgb[borde & (C.xx < P[:, 0].mean()) & ((C.yy.astype(int)) % 3 != 0)] = rgb(ramp[1])   # el filo del volante, translúcido
    C.rgb[borde & ((C.yy.astype(int) * 5 + C.xx.astype(int)) % 9 == 0)] = rgb(filo)
    for i in range(10, len(eje) - 4, 6):                                     # el surco central del brazo
        x, y = P[i]
        if yo[int(y), int(x)]: C.px([(x + 0.5, y)], ramp[6])
    return m_t


def medusa_en(C, pal, rnd, electrica=False):
    gel = pal["gel"]
    cx, cy, ax, ay = 52, 49, 42, 8                                           # el borde de la campana: un óvalo visto de abajo
    # ---- tentáculos de atrás: más oscuros, nacen dentro de la boca de la campana
    for x0, fase, L, d in [(22, 0.4, 60, -4), (38, 2.1, 66, 2), (66, 1.2, 64, -2), (84, 2.8, 58, 4)]:
        tentaculo(C, x0, 49, L, fase, 1.6, 0.72, pal["tent"], rnd, deriva=d, rizo=1 if d > 0 else -1,
                  cuentas=CHISPA[2] if electrica else pal["tent"][2])
    # ---- la campana: cúpula de gelatina con el borde festoneado en ocho lóbulos
    arriba = [(cx - ax, cy), (cx - ax + 1, cy - 12), (cx - ax + 6, cy - 26), (cx - 24, cy - 38), (cx - 8, cy - 44),
              (cx + 8, cy - 44), (cx + 24, cy - 38), (cx + ax - 6, cy - 26), (cx + ax - 1, cy - 12), (cx + ax, cy)]
    lob = []
    for th in np.linspace(0, math.pi, 97):                                   # el festón de abajo, de derecha a izquierda
        b = 3.0 * abs(math.sin(th * 8)) ** 0.6
        lob.append((cx + ax * math.cos(th), cy + (ay + b) * math.sin(th) + b * 0.3))
    camp = C.poly(curva(arriba, 10, cerrada=False) + lob[1:-1])
    camp |= C.elipse(cx, cy, ax, ay)
    I = C.I_esfera(cx - 4, cy - 14, ax + 2, 42, spec=0.55, brillo=9) * 0.62 + C.I_borde(camp, spec=0.2) * 0.38
    trans = np.clip(1 - np.abs(C.yy - (cy - 6)) / 10, 0, 1) * 0.12           # la luz atraviesa la gelatina fina del margen
    C.pieza(camp, C.color(np.clip(I + trans, 0, 1), gel, dither=0.4), perfil=gel[10])
    # campana interior que se transparenta: un poco más oscura, con su borde claro
    inner = C.elipse(cx, cy - 2, 34, 32) & camp
    C.oscurece(inner, 0.86)
    C.tinte(inner, gel[6], 0.12)
    contorno_in = inner & ~ndimage.binary_erosion(inner) & (C.yy < cy - 4)
    C.tinte(contorno_in, pal["canal"], 0.35)
    # canales radiales por la cara de delante: meridianos de la cúpula
    meridianos = []
    for phi in np.linspace(0.2, math.pi - 0.2, 8):
        pts = [(cx + ax * math.sin(th) * math.cos(phi), cy - 44 * math.cos(th) + ay * math.sin(th) * math.sin(phi))
               for th in np.linspace(0.18, math.pi / 2 - 0.05, 14)]
        meridianos.append(pts)
        if not electrica:
            for x, y in raster(pts)[::1]:
                if camp[int(y), int(x)] and (int(x) + int(y)) % 3: C.tinte(C.elipse(x + 0.5, y + 0.5, 0.6, 0.6), pal["canal"], 0.22)
    # los cuatro lóbulos en trébol, vistos a través de la gelatina
    lobs = []
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        gx, gy = cx + math.cos(a) * 7.5, cy - 21 + math.sin(a) * 4.2
        e = C.elipse(gx, gy, 5.4, 3.2, rot=math.atan2(math.sin(a) * 0.56, math.cos(a)))
        lobs.append((gx, gy, e))
    for gx, gy, e in sorted(lobs, key=lambda z: z[1]):                       # los de atrás primero
        Ig = np.clip(C.I_esfera(gx - 1, gy - 1, 5.6, 3.6, spec=0.3) * 0.8 + 0.15 - (gy < cy - 21) * 0.15, 0, 1)
        col = C.color(Ig, pal["gonada"], dither=0.2).astype(float)
        sel = e & camp
        mezcla = 0.6 if not electrica else 0.9
        C.rgb[sel] = (col[sel] * mezcla + C.rgb[sel] * (1 - mezcla)).astype(np.uint8)
        hueco = C.elipse(gx + (cx - gx) * 0.25, gy + (cy - 21 - gy) * 0.25, 2.2, 1.1) & sel                # el hueco de la herradura
        C.rgb[hueco] = (C.rgb[hueco] * (0.6 if not electrica else 0.85)).astype(np.uint8)
    if electrica:
        # núcleos de luz: los lóbulos alumbran la gelatina de alrededor
        nuc = np.zeros_like(camp)
        for gx, gy, e in lobs: nuc |= C.elipse(gx, gy, 2.2, 1.3)
        d = ndimage.distance_transform_edt(~nuc)
        halo = camp & (d < 9) & ~nuc
        fh = (np.clip(1 - d / 9, 0, 1) ** 1.6 * 0.55)[halo]
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb("#9bdcff")) * fh[:, None]).astype(np.uint8)
        C.rgb[nuc] = rgb("#ffffff")
        # venas de relámpago: del centro al borde, quebradas y con ramitas, núcleo blanco y borde celeste
        venas = np.zeros_like(camp); nucleo_v = np.zeros_like(camp)
        def pon(pix, nucleo=True):
            for i, (x, y) in enumerate(pix):
                if 0 <= y < C.h and 0 <= x < C.w:
                    venas[y, x] = True
                    if nucleo and 1 < i < len(pix) - 3: nucleo_v[y, x] = True
        for phi in (-0.25, 0.35, 1.0, 1.6, 2.2, 2.8, 3.4):
            ox, oy = cx + math.cos(phi) * 9, cy - 21 + math.sin(phi) * 5
            tx, ty = cx + (ax - 3) * math.cos(phi), cy + (ay - 1) * math.sin(phi) - (5 if math.sin(phi) < 0 else 0)
            n = 6; p = [(ox, oy)]
            for j in range(1, n + 1):
                t = j / n; L = math.hypot(tx - ox, ty - oy); px_, py_ = -(ty - oy) / L, (tx - ox) / L
                o = (1 if j % 2 else -1) * rnd.uniform(1.4, 2.6) * (0 if j == n else 1)
                p.append((ox + (tx - ox) * t + px_ * o, oy + (ty - oy) * t + py_ * o))
            pix = raster(p); pon(pix)
            if rnd.random() < 0.75:                                          # una ramita que se escapa del quiebro
                x, y = p[3]; s_ = rnd.choice((-1, 1))
                pon(raster([(x, y), (x + s_ * 3, y + 2.5), (x + s_ * 4.5, y + 5.5)]), nucleo=False)
        venas &= camp; nucleo_v &= camp
        d = ndimage.distance_transform_edt(~venas)
        halo = camp & (d < 4) & ~venas
        fh = (np.clip(1 - d / 4, 0, 1) * 0.4)[halo]
        C.rgb[halo] = (C.rgb[halo] * (1 - fh[:, None]) + np.array(rgb("#58b4ec")) * fh[:, None]).astype(np.uint8)
        C.rgb[venas] = rgb("#9bdcff"); C.rgb[nucleo_v] = rgb("#ffffff")
    # verruguitas de la piel: un puntito claro con su sombra abajo a la derecha
    ys, xs = np.where(ndimage.binary_erosion(camp, iterations=3) & (C.yy < cy - 3))
    for _ in range(46):
        j = rnd.randrange(len(xs)); x, y = xs[j], ys[j]
        C.px([(x, y)], pal["verruga"]); C.px([(x + 1, y + 1)], gel[7])
        if rnd.random() < 0.4: C.px([(x + 1, y)], gel[2])
    # brillo húmedo de la gelatina: un arco grande arriba a la izquierda y dos destellos
    arco = curva([(cx - 33, cy - 16), (cx - 29, cy - 28), (cx - 20, cy - 37), (cx - 8, cy - 41)], 6, cerrada=False)
    C.trazo(arco, pal["luz"], solo=camp)
    C.trazo([(x + 1, y + 1) for x, y in arco][3:-4], gel[1], solo=camp)
    C.px([(cx - 2, cy - 41), (cx - 1, cy - 41), (cx - 34, cy - 10), (cx - 34, cy - 9)], pal["luz"])
    # ---- la boca de la campana: el hueco en sombra, con los músculos en anillo
    cav = C.elipse(cx, cy + 0.6, ax - 3.5, ay - 1.6)
    Ic = np.clip(0.55 - (C.yy - cy) / 8 + 0.2 * np.abs(C.xx - cx) / ax, 0, 1)
    C.pieza(cav, C.color(Ic, pal["cav"], dither=0.35), perfil=pal["cav"][6])
    for r in (0.55, 0.8):                                                    # anillos de músculo
        pts = [(cx + (ax - 3.5) * r * math.cos(th), cy + 0.6 + (ay - 1.6) * r * math.sin(th)) for th in np.linspace(math.pi, 2 * math.pi, 30)]
        C.trazo(pts, pal["cav"][2], solo=cav)
    if electrica:
        C.tinte(C.elipse(cx, cy + 1, 10, 3) & cav, "#9bdcff", 0.35)          # la luz de dentro se escapa por la boca
    tapa = camp & ~cav & (C.yy < cy + 1)                                     # la campana por encima de la boca
    # ---- brazos orales: dos detrás, dos grandes delante; salen del centro de la boca
    filo = "#d8f4ff" if electrica else pal["brazo"][0]
    brazo_oral(C, cx - 13, cy + 2, 40, 1.9, 4.0, 0.72, pal["brazo"], rnd, deriva=-6, filo=filo, tapa=tapa)
    brazo_oral(C, cx + 13, cy + 2, 42, 0.6, 4.0, 0.72, pal["brazo"], rnd, deriva=6, filo=filo, tapa=tapa)
    # tentáculos de delante, que cuelgan del festón
    tents = []
    for x0, fase, L, d in [(14, 1.5, 54, -2), (30, 3.0, 62, 3), (74, 0.2, 60, -3), (90, 2.2, 52, 2)]:
        y0 = cy + (ay - 1) * math.sqrt(max(0, 1 - ((x0 - cx) / ax) ** 2))
        m_, P_ = tentaculo(C, x0, y0, L, fase, 1.9, 1.0, pal["tent"], rnd, deriva=d, rizo=1 if d > 0 else -1,
                           cuentas=CHISPA[1] if electrica else pal["tent"][0])
        tents.append(P_)
    brazo_oral(C, cx - 7, cy + 3, 50, 3.4, 5.4, 1.0, pal["brazo"], rnd, deriva=-4, filo=filo, tapa=tapa)
    brazo_oral(C, cx + 7, cy + 3, 52, 0.2, 5.4, 1.0, pal["brazo"], rnd, deriva=5, filo=filo, tapa=tapa)
    # ---- el labio de delante de la campana tapa la raíz de brazos y tentáculos
    labio = camp & (C.yy > cy - 0.5) & ~cav
    Il = np.clip(I + trans + 0.1, 0, 1)
    C.pieza(labio, C.color(Il, gel, dither=0.4), perfil=gel[9])
    for th in np.linspace(math.pi / 16, math.pi - math.pi / 16, 8):           # entre lóbulo y lóbulo, un órgano del borde
        x, y = cx + ax * math.cos(th), cy + (ay + 0.6) * math.sin(th)
        if electrica:
            C.px([(x, y)], "#ffffff"); C.px([(x - 1, y), (x + 1, y), (x, y + 1)], "#9bdcff")
        else:
            C.px([(x, y)], gel[0]); C.px([(x + 0.8, y + 0.8)], gel[6])
    for th in np.linspace(0.1, math.pi - 0.1, 40):                            # el canal del anillo corre por el borde
        x, y = cx + (ax - 1.5) * math.cos(th), cy + (ay - 0.4) * math.sin(th) + 1.2
        if int(th * 40) % 3: C.px([(x, y)], pal["canal"] if not electrica else "#58b4ec")
    return camp, tents


def medusa():
    C = CompL(104, 122); rnd = random.Random(106)
    medusa_en(C, VIOLETA, rnd)
    return C


def medusa_chispas():
    C = CompL(104, 122); rnd = random.Random(155)
    camp, tents = medusa_en(C, CHISPAS, rnd, electrica=True)
    # chispas que corren por los tentáculos y saltan de punta a punta (las lleva puestas, no las tira)
    for P_ in tents:
        for i in range(12, len(P_) - 12, 17):
            x, y = P_[i]
            C.luz([(x, y)], "#ffffff"); C.luz([(x - 1, y), (x + 1, y)], "#9bdcff")
    for (a, b) in [(0, 1), (2, 3)]:
        pa, pb = tents[a][len(tents[a]) // 3], tents[b][len(tents[b]) // 3]
        pix = raster([(pa[0], pa[1]), ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2 - 3), (pb[0], pb[1])])
        for i, (x, y) in enumerate(pix):
            yy = y + (1 if (i // 2) % 2 else -1)
            C.luz([(x, yy)], "#ffffff" if 1 < i < len(pix) - 2 else "#9bdcff")
    # un halo de chispitas alrededor de la campana
    for (x, y, a, L) in [(6, 22, -2.6, 8), (99, 18, -0.5, 8), (52, 1, -1.57, 0), (3, 46, 2.9, 6), (101, 42, 0.2, 6)]:
        if L: chispa(C, x, y, a, L, rnd, ramas=False)
    for (x, y) in [(52, 2), (20, 6), (86, 8)]:
        C.luz([(x, y)], "#ffffff"); C.luz([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], "#9bdcff")
    return C


GUIONES = {"B_MEDUSA": medusa, "V_MEDUSA_CH": medusa_chispas}
