# Familia del cazo con patas (T07, en villanos_hd.py) y su variante V_CAZO_COBRE, el cazo de cobre.
# V_CAZO_COBRE: el mismo cazo de T07 (se importa su función, así hereda sus arreglos) con el cuerpo, el reborde, la
# tapa, la placa y los remaches de cobre: rampa cálida con sombras granate y brillos rosados, chapa martillada a mano
# y verdín en las juntas (la costura remachada, los remaches, la placa del asa, el casquillo, la tapa y donde nacen
# las patas), con regueros que escurren. Las patas siguen siendo de hierro forjado, y la madera y el vapor, los mismos.
# Pistas que no se tocan: tapa entreabierta con ojos de brasa, vapor, a media altura sobre tres patas.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import HIERRO
from villanos_hd import cazo

COBRE = tonos(["#ffe8d0", "#f6b080", "#de824c", "#bc5e36", "#98432c", "#783024", "#58211c", "#3c1517", "#260b0f", "#150609"], 10)
VERDIN = tonos(["#d6f0cc", "#a0d8a8", "#6cba8e", "#479878", "#2f7562", "#20524a", "#14332f"], 9)       # cardenillo: verde azulado, no cian


def _lum(c):
    c = np.asarray(c, float); return c[..., 0] * 0.3 + c[..., 1] * 0.55 + c[..., 2] * 0.15


def piezas_de_metal(C):
    """Qué píxeles son metal del cazo y cuáles patas: las patas se pintan antes que el cuerpo (la primera pieza
    grande); el metal son las piezas con perfil de hierro y los remaches (piezas pequeñas, grises y sin perfil)."""
    areas = [m.sum() for m, _ in C.piezas]
    i_cuerpo = next(i for i, a in enumerate(areas) if a > 2000)
    perf = {HIERRO[8], HIERRO[9]}
    metal = np.zeros((C.h, C.w), bool)
    for i, (m, p) in enumerate(C.piezas):
        if i < i_cuerpo: continue
        vis = C.dueno == i
        if not vis.any(): continue
        col = C.rgb[vis].astype(float).mean(0)
        if p in perf or (p is None and areas[i] < 60 and col[2] >= col[0] and _lum(col) > 50):
            metal |= vis
    return metal, C.dueno == i_cuerpo


def a_cobre(C, metal, cuerpo):
    """El hierro pasa a cobre tono a tono: cada píxel toma el tono de cobre que ocupa su lugar en la rampa
    (se conservan el sombreado, el tramado, los brillos y el resplandor de los ojos en el canto).
    Las manchas de óxido del cuerpo se borran y se rellenan con el sombreado de alrededor."""
    Lh = _lum([rgb(c) for c in HIERRO]); Hc = np.array([rgb(c) for c in HIERRO], float)
    Cc = np.array([rgb(c) for c in COBRE], float)
    col = C.rgb.astype(float)
    k = np.interp(-_lum(col), -Lh, np.arange(len(HIERRO)))                       # posición en la rampa (0 = claro)
    gris = np.stack([np.interp(k, np.arange(len(HIERRO)), Hc[:, j]) for j in range(3)], -1)
    delta = col - gris                                                            # lo que no es hierro: brillos y tintes
    oxido = cuerpo & (C.yy > 55) & (col[..., 0] - col[..., 2] > 12)                   # el óxido es pardo; el hierro, azulado
    oxido = ndimage.binary_dilation(oxido, iterations=1) & cuerpo
    ok = (metal & ~oxido).astype(float)
    num = ndimage.gaussian_filter(k * ok, 3.2); den = ndimage.gaussian_filter(ok, 3.2)
    k = np.where(oxido, num / np.maximum(den, 1e-6), k)
    delta[oxido] = 0
    kq = np.clip(np.round(k + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.35 * oxido), 0, len(COBRE) - 1)
    k = np.where(oxido, kq, k)
    nuevo = np.stack([np.interp(k, np.arange(len(COBRE)), Cc[:, j]) for j in range(3)], -1) + delta * 0.6
    C.rgb[metal] = np.clip(nuevo[metal], 0, 255).astype(np.uint8)


def martillado(C, m, rnd, n, rmin=1.8, rmax=3.0, zona=None):
    """Golpes de martillo: hoyuelos poco hondos de tamaños distintos, sin rejilla; con la luz de arriba a la
    izquierda, su pared de arriba queda en sombra y la de abajo a la derecha coge un filo claro."""
    zona = m if zona is None else (zona & m)
    ys, xs = np.where(ndimage.binary_erosion(zona, iterations=2))
    puestos = []
    for _ in range(n * 12):
        if len(puestos) >= n or not len(xs): break
        j = rnd.randrange(len(xs)); x, y = xs[j] + 0.5, ys[j] + 0.5
        r = rnd.uniform(rmin, rmax)
        if any((x - a) ** 2 + (y - b) ** 2 < (r + c + 1.2) ** 2 for a, b, c in puestos): continue
        puestos.append((x, y, r))
        h = C.elipse(x, y, r * 1.3, r * 0.85) & m
        arriba = h & ~C.elipse(x + 0.7, y + 0.6, r * 1.3, r * 0.85)
        filo = h & ~C.elipse(x - 0.8, y - 0.7, r * 1.3, r * 0.85)
        luz = float(np.clip(_lum(C.rgb[h].astype(float)).mean() / 150, 0.25, 1))     # en la sombra apenas se ven
        C.oscurece(arriba, 1 - 0.16 * luz)
        C.tinte(filo, COBRE[0], 0.32 * luz)
    return puestos


def ruido(C, semilla, s=1.2):
    r = ndimage.gaussian_filter(np.random.RandomState(semilla).rand(C.h, C.w), s)
    return (r - r.mean()) / (r.std() + 1e-9)


def _idx(C, mask):
    return next(i for i, (m, p) in enumerate(C.piezas) if m.shape == mask.shape and np.array_equal(m, mask))


def _perfil(pts, x):
    return np.interp(x, [p[0] for p in pts], [p[1] for p in pts])


def cobre_pulido(C, vis, forma):
    """La panza de cobre pulido: los reflejos van en bandas que siguen la curva de la panza (meridianos que se
    cierran hacia el fondo); de izquierda a derecha, un filo de luz, la banda clara con el especular casi blanco
    rosado, el núcleo oscuro y la luz rebotada del lado de la sombra; abajo, el rebote cálido del suelo
    separado de la panza por una banda oscura; arriba, la sombra del reborde."""
    filas = np.where(forma.any(1))[0]; y0, y1 = filas.min(), filas.max()
    xl = np.full(C.h, 64.0); xr = np.full(C.h, 64.0)
    for y in filas:
        c = np.where(forma[y])[0]; xl[y], xr[y] = c.min(), c.max() + 1
    cxr = (xl + xr)[:, None] / 2; R_ = np.maximum((xr - xl)[:, None] / 2, 1)
    s = np.clip((C.xx - cxr) / R_, -1, 1)                                       # -1 a la izquierda, 1 a la derecha
    cols = np.where(forma.any(0))[0]
    ybot = np.full(C.w, float(y1))
    for x in cols: ybot[x] = np.where(forma[:, x])[0].max() + 1
    ybot = ndimage.gaussian_filter1d(ybot, 1.0)
    db = ybot[None, :] - C.yy                                                   # distancia al fondo, siguiendo la curva
    v = np.clip(1 - db / (y1 - 50), 0, 1)                                       # 0 bajo el reborde, 1 en el fondo
    I = _perfil([(-1, 0.42), (-0.9, 0.55), (-0.74, 0.82), (-0.6, 0.92), (-0.46, 0.74), (-0.25, 0.56), (0.0, 0.42), (0.2, 0.3),
                 (0.42, 0.17), (0.62, 0.15), (0.8, 0.3), (0.92, 0.42), (1.0, 0.3)], s)
    I = I * (1 - 0.42 * np.exp(-((v - 0.7) / 0.1) ** 2))                        # banda oscura antes del fondo
    reb = np.clip((v - 0.78) / 0.14, 0, 1) * (0.55 + 0.45 * np.clip(1 - np.abs(s + 0.1), 0, 1))
    I = I * (1 - reb) + reb * (0.5 - 0.15 * np.clip(s, 0, 1))                   # el rebote cálido del suelo
    I = I * (0.55 + 0.45 * np.clip(v / 0.14, 0, 1))                             # la sombra del reborde
    I = I - 0.12 * np.clip((np.abs(s) - 0.9) / 0.1, 0, 1)                       # el canto se oscurece al girar
    col = C.color(np.clip(I, 0, 1) * 0.98, COBRE, dither=0.06)
    col = np.where((reb > 0.2)[..., None], np.clip(col * 1.0 + np.array([10, 2, -6]), 0, 255), col)   # el rebote tira a naranja
    C.rgb[vis] = col[vis].astype(np.uint8)
    # especular nítido: una lengua estrecha y curva sobre la banda clara, con el núcleo casi blanco
    e = np.exp(-((s + 0.64 + 0.12 * (v - 0.3)) / 0.07) ** 2 - ((v - 0.3) / 0.24) ** 4)
    C.rgb[vis & (e > 0.25)] = rgb(COBRE[1]); C.rgb[vis & (e > 0.5)] = rgb(COBRE[0]); C.rgb[vis & (e > 0.78)] = rgb("#fff6f0")
    e4 = np.exp(-((s + 0.5) / 0.05) ** 2 - ((v - 0.2) / 0.06) ** 2)              # destello pequeño junto al grande
    C.rgb[vis & (e4 > 0.5)] = rgb(COBRE[0])
    e2 = np.exp(-((s - 0.86) / 0.05) ** 2 - ((v - 0.42) / 0.14) ** 2)           # el reflejo del otro lado, más apagado
    C.rgb[vis & (e2 > 0.5)] = rgb(COBRE[3])
    e3 = np.exp(-((s + 0.25) / 0.22) ** 2 - ((v - 0.93) / 0.045) ** 2)          # brillo del rebote abajo
    C.rgb[vis & (e3 > 0.5)] = rgb(COBRE[2])
    return s, v


def cardenillo(C, zona, semilla, dens=0.5, metal=None):
    """Costra de cardenillo metida en una junta: una masa continua e irregular que engorda y adelgaza a lo
    largo de la junta (sin trozos sueltos ni pastillas), con relieve (canto claro arriba a la izquierda,
    cuerpo verde en dos o tres tonos, canto oscuro abajo a la derecha), una sombra fina sobre el cobre y un
    velo verde translúcido alrededor que la funde con el metal; en la sombra del cazo se oscurece."""
    ru = ruido(C, semilla, 0.9); rl = ruido(C, semilla + 500, 2.4)
    if metal is not None: zona = zona & metal
    dt = ndimage.distance_transform_edt(zona)
    m = zona & (0.45 * ru + 0.8 * rl + dt * 0.7 > 1.25 - dens * 1.9)
    m = ndimage.binary_closing(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & zona
    lab, n = ndimage.label(m)                                                    # fuera los granos sueltos
    for j in range(1, n + 1):
        if (lab == j).sum() < 4: m[lab == j] = False
    if not m.any(): return m
    h = ndimage.gaussian_filter(m.astype(float), 0.8) + 0.25 * ru * m
    gy, gx = np.gradient(h)
    I = C._I(-gx * 2.8, -gy * 2.8, np.ones_like(gx), spec=0.15)
    luz = np.clip(_lum(C.rgb.astype(float)) / 170, 0, 1)
    col = C.color(np.clip(I * 0.55 + luz * 0.4 + 0.08 * ru - 0.08, 0, 1), VERDIN, dither=0.5)
    sh = lambda k, d: ndimage.shift(k.astype(float), d, order=0) > 0
    alrededor = ndimage.binary_dilation(m, iterations=1) & ~m & (C.dueno >= 0)
    if metal is not None: alrededor &= metal
    C.tinte(alrededor & (ru > -0.4), VERDIN[4], 0.3)                             # velo: el verde se come el cobre del borde
    C.oscurece(sh(m, (1, 1)) & ~m & (C.dueno >= 0), 0.7)
    C.rgb[m] = col[m]
    C.rgb[m & ~sh(m, (1, 1)) & (luz > 0.5)] = rgb(VERDIN[1])
    C.rgb[m & ~sh(m, (1, 1)) & (luz <= 0.5)] = rgb(VERDIN[2])                    # canto de arriba a la izquierda
    C.rgb[m & ~sh(m, (-1, -1))] = rgb(VERDIN[5])                                 # canto de abajo a la derecha
    return m


def ala_pulida(C, u, w, r, ang, cupula=False):
    """Intensidad de una chapa redonda pulida vista casi de canto (el ala de la tapa o su cazoleta): el
    reflejo va en bandas que siguen la elipse; claro arriba a la izquierda, núcleo oscuro hacia abajo a la
    derecha y, en el filo de la derecha, la luz rebotada cálida del cazo. Todo en tránsitos suaves."""
    rr = np.clip(r, 0, 1)
    luz = np.cos(ang - math.radians(-150))                                       # 1 arriba a la izquierda, -1 abajo a la derecha
    I = 0.46 + 0.2 * luz * rr ** 0.7
    I = I + 0.2 * np.exp(-((rr - 0.8) / 0.14) ** 2) * np.clip(luz, 0, 1) ** 1.5      # banda clara que sigue la curva
    I = I - 0.2 * np.exp(-((rr - 0.6) / 0.18) ** 2) * np.clip(-luz + 0.2, 0, 1)      # núcleo oscuro
    I = I - 0.14 * np.clip(u, 0, 1) ** 1.2                                       # la mitad derecha se apaga poco a poco
    reb = np.exp(-((rr - 0.95) / 0.07) ** 2) * np.clip(np.cos(ang - math.radians(25)), 0, 1)
    I = I + 0.24 * reb                                                           # rebote cálido en el filo de la derecha
    I = I - 0.1 * np.clip((rr - 0.9) / 0.1, 0, 1) * np.clip(np.sin(ang), 0, 1) * (not cupula)   # el filo de delante gira
    return I + 0.02 * ruido(C, 31 + cupula, 1.4)                                 # el pulido a mano, no de fábrica


def especular_arco(C, vis, r, ang, r0, dr, a0, a1, fuerza=1.0):
    """Especular alargado que sigue la curva de una chapa redonda: un arco de radio r0 entre los ángulos a0 y
    a1 (grados), más grueso y más blanco en el centro y que se afila hacia las puntas."""
    a0, a1 = math.radians(a0), math.radians(a1); am = (a0 + a1) / 2; ha = (a1 - a0) / 2
    da = np.angle(np.exp(1j * (ang - am)))
    t = np.clip(1 - (da / ha) ** 2, 0, 1)
    e = np.exp(-((r - r0) / (dr * (0.4 + 0.6 * t))) ** 2) * t * fuerza
    for lim, c in ((0.22, COBRE[2]), (0.4, COBRE[1]), (0.62, COBRE[0]), (0.85, "#fff6f0")):
        C.rgb[vis & (e > lim)] = rgb(c)


def casquillo(C, i, metal):
    """El casquillo del asa en cobre: un tubo que abraza el mango y está a la sombra del cazo, así que va en
    tonos medios y oscuros; un brillo fino solo en su canto de arriba, una boca más oscura donde entra la
    madera, un anillo de refuerzo y su perfil en el tono más oscuro del cobre."""
    ca_, cb_ = (104, 64.6), (111.8, 60.4)
    vis = (C.dueno == i)
    L = math.hypot(cb_[0] - ca_[0], cb_[1] - ca_[1]); ux, uy = (cb_[0] - ca_[0]) / L, (cb_[1] - ca_[1]) / L
    t = (C.xx - ca_[0]) * ux + (C.yy - ca_[1]) * uy                              # posición a lo largo del tubo
    q = np.clip(((C.xx - ca_[0]) * -uy + (C.yy - ca_[1]) * ux) / 3.8, -1, 1)     # de través: -1 arriba, 1 abajo
    k = _perfil([(-1, 4.0), (-0.65, 3.2), (-0.35, 3.6), (-0.05, 4.6), (0.35, 5.6), (0.7, 6.6), (0.88, 6.0), (1, 5.4)], q)   # índice en la rampa
    k = k + 0.5 * np.clip((t - 2) / (L - 2), 0, 1)                               # se aleja de la luz hacia el mango
    k = np.clip(np.round(k + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.35), 0, 9).astype(int)
    C.rgb[vis] = np.array([rgb(c) for c in COBRE])[k][vis]
    C.oscurece(vis & (np.abs(t - 3.2) < 0.6), 0.72)                               # anillo de refuerzo: ranura
    C.tinte(vis & (np.abs(t - 4.2) < 0.5), COBRE[3], 0.5)                         # y su filo de luz
    C.oscurece(vis & (t > L + 1.6), 0.7)                                          # la boca, a la sombra del mango
    filo = vis & ~(ndimage.shift(vis.astype(float), (1, 0), order=0) > 0)          # el filo lo pinta el perfil:
    arriba = vis & (ndimage.shift(filo.astype(float), (1, 0), order=0) > 0) & ~filo   # el brillo va justo debajo
    C.rgb[arriba & (t > -1) & (t < L - 0.5)] = rgb(COBRE[3])                      # el canto de arriba coge la luz
    C.rgb[arriba & (t > 0.5) & (t < 3.5)] = rgb(COBRE[2])
    C.piezas[i] = (C.piezas[i][0], COBRE[7])
    return vis


def chorrete(C, x0, y0, L, w, vis, forma, desvio=0.0):
    """Chorrete de cardenillo que ha escurrido: baja siguiendo la curva de la panza (se cierra hacia el
    fondo como un meridiano), se desvía un poco y se afina hasta desaparecer; mancha translúcida con el
    centro más oscuro."""
    filas = np.where(forma.any(1))[0]
    ancho = {y: np.where(forma[y])[0] for y in filas}
    def media(y):
        c = ancho[int(min(max(y, filas.min()), filas.max()))]; return (c.min() + c.max() + 1) / 2, (c.max() + 1 - c.min()) / 2
    cx0, R0 = media(y0); u = (x0 - cx0) / R0
    pts = []
    for t in np.linspace(0, 1, 9):
        y = y0 + t * L; cx, R = media(y)
        pts.append((cx + u * R + desvio * math.sin(t * 2.6) * t, y))
    m = np.zeros((C.h, C.w), bool); nuc = np.zeros_like(m)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r0 = w * (1 - i / 8) ** 0.8 + 0.25; r1 = w * (1 - (i + 1) / 8) ** 0.8 + 0.25
        m |= C.capsula(a, b, r0, r1); nuc |= C.capsula(a, b, r0 * 0.4, r1 * 0.4) if i < 6 else np.zeros_like(m)
    m &= vis; nuc &= m
    C.tinte(m, VERDIN[4], 0.3); C.tinte(nuc, VERDIN[5], 0.25)


def cazo_cobre():
    C = cazo(); rnd = random.Random(25)
    metal, cuerpo = piezas_de_metal(C)
    a_cobre(C, metal, cuerpo)
    remaches = [i for i, (m, p) in enumerate(C.piezas) if p is None and m.sum() <= 60 and ((C.dueno == i) & metal).any()]
    i_cuerpo = next(i for i, (m, p) in enumerate(C.piezas) if m.sum() > 2000)
    forma = C.piezas[i_cuerpo][0]
    # la panza, pulida de nuevo
    s, v = cobre_pulido(C, cuerpo, forma)
    C.trazo([(15, 53), (113, 53)], COBRE[7], solo=cuerpo); C.trazo([(15, 54), (113, 54)], COBRE[3], solo=cuerpo)   # costura
    C.trazo([(16, 54), (30, 54)], COBRE[1], solo=cuerpo)
    abo = C.elipse(54, 72, 4.4, 3.2) & cuerpo                                                     # la abolladura
    C.oscurece(abo & (C.xx + C.yy < 126.5), 0.78); C.tinte(abo & (C.xx + C.yy > 128), COBRE[1], 0.5)
    # el reborde: un labio enrollado, con el canto de arriba brillante y su sombra en la panza
    borde = C.elipse(64, 46, 52, 7); vb = (C.dueno == _idx(C, borde))
    Ib = C.I_borde(borde, R=3.0, spec=0.9, brillo=14) * 0.85 + C.I_esfera(60, 42, 54, 10, spec=0.0) * 0.25 - 0.08
    Ib = Ib - 0.25 * np.clip((C.xx - 70) / 45, 0, 1)
    C.rgb[vb] = C.color(np.clip(Ib, 0, 1), COBRE, dither=0.1)[vb]
    top_b = vb & ~(ndimage.shift(borde.astype(float), (1, 0), order=0) > 0)
    C.rgb[top_b & (C.xx < 40)] = rgb(COBRE[0]); C.rgb[top_b & (C.xx >= 40) & (C.xx < 90)] = rgb(COBRE[2])
    # los dos extremos del labio, que asoman bajo la tapa: chapa enrollada, con el canto de arriba brillante,
    # la panza del rollo más oscura y, debajo, su sombra sobre el cazo
    for lado, xs_ in ((-1, range(4, 19)), (1, range(110, 126))):
        k_luz = [0, 1, 3, 5, 7] if lado < 0 else [3, 4, 5, 6, 8]
        for x in xs_:
            col_ = np.where(cuerpo[:, x] & (np.arange(C.h) < 60))[0]
            if not len(col_): continue
            y0 = col_.min()
            if y0 > 52: continue
            for d, k in enumerate(k_luz):
                if y0 + d < C.h and cuerpo[y0 + d, x]: C.rgb[y0 + d, x] = rgb(COBRE[k])
        for y in range(44, 53):                                                       # la cara del rollo que mira afuera
            fila = np.where(cuerpo[y, min(xs_):max(xs_) + 1])[0]
            if not len(fila): continue
            x = min(xs_) + (fila.min() if lado < 0 else fila.max())
            C.rgb[y, x] = rgb(COBRE[2] if lado < 0 else COBRE[5])
    C.px([(8, 47), (9, 47)], "#fff6f0")                                            # especular en la curva del labio
    bajo = (ndimage.shift(borde.astype(float), (1.5, 0.5), order=0) > 0) & ~borde & cuerpo
    C.oscurece(bajo, 0.6)
    C.tinte(C.elipse(64, 50.5, 40, 1.6) & vb, "#e07030", 0.28)                     # el brillo de los ojos en el labio de abajo
    # la tapa: cúpula baja de cobre pulido; los reflejos son elipses que siguen su curva
    disco = C.elipse(62, 34, 48, 7, rot=-0.05)
    canto = C.elipse(62, 36.6, 48, 7, rot=-0.05) & ~disco
    vd = (C.dueno == _idx(C, disco | canto)) & disco
    u = (C.xx - 62) / 48; w_ = (C.yy - 34 + (C.xx - 62) * 0.05) / 7
    r = np.sqrt(u * u + w_ * w_); ang = np.arctan2(w_, u)
    It = ala_pulida(C, u, w_, r, ang)
    C.rgb[vd] = C.color(np.clip(It, 0, 1), COBRE, dither=0.55)[vd]
    reb_t = np.exp(-((r - 0.95) / 0.08) ** 2) * np.clip(np.cos(ang - math.radians(25)), 0, 1)
    C.tinte(vd & (reb_t > 0.35), "#e8743a", 0.22)                                 # el rebote tira a naranja
    especular_arco(C, vd, r, ang, 0.84, 0.08, -178, -108)                        # el especular largo del ala
    especular_arco(C, vd, r, ang, 0.93, 0.04, 18, 40, fuerza=0.45)                # su eco, apagado, al otro lado
    perfil_canto = disco & ~(ndimage.shift(disco.astype(float), (-1, 0), order=0) > 0) & (C.xx < 92)
    C.rgb[perfil_canto & (C.xx < 40)] = rgb(COBRE[1]); C.rgb[perfil_canto & (C.xx >= 40) & (C.xx < 66)] = rgb(COBRE[2])
    C.rgb[perfil_canto & (C.xx >= 66)] = rgb(COBRE[4])                            # el canto: claro a la luz y se apaga
    cup = C.elipse(62, 30, 22, 6); vc = C.dueno == _idx(C, cup)
    uc = (C.xx - 62) / 22; wc = (C.yy - 30) / 6; rc = np.sqrt(uc * uc + wc * wc); ac = np.arctan2(wc, uc)
    Ic = ala_pulida(C, uc, wc, rc, ac, cupula=True)
    C.rgb[vc] = C.color(np.clip(Ic, 0, 1), COBRE, dither=0.55)[vc]
    especular_arco(C, vc, rc, ac, 0.72, 0.1, -160, -112)                          # el de la cazoleta sigue su curva
    # el casquillo del asa, de cobre en tonos medios, y los perfiles interiores del cobre en su tono más oscuro
    i_casq = _idx(C, C.capsula((104, 64.6), (111.8, 60.4), 3.9, 3.6))
    vcasq = casquillo(C, i_casq, metal)
    for i, (m, p) in enumerate(C.piezas):
        if p in (HIERRO[8], HIERRO[9]) and ((C.dueno == i) & metal).any(): C.piezas[i] = (m, COBRE[7])
    # cardenillo: solo en las juntas (la costura y sus remaches, la placa del asa, el casquillo, el pie del
    # pomo y donde nacen las patas), en masas irregulares que siguen la junta; nada en la chapa lisa
    chapa = metal.copy()
    for i in remaches: chapa &= ~ndimage.binary_dilation(C.dueno == i)
    sombra_lado = np.clip((C.xx - 40) / 60, 0, 1)                                 # a la derecha, en la sombra, hay más
    for x, d in ((22, 0.35), (43, 0.6), (64, 0.45), (85, 0.8)):                   # media luna bajo cada remache, cada una distinta
        anillo = C.elipse(x + 0.6, 58.2, 4.2, 3.8) & ~C.elipse(x, 57, 2.7, 2.7) & (C.yy > 56.5) & (C.xx > x - 2 + (x % 3))
        cardenillo(C, anillo & cuerpo, 10 + x, d, chapa)
    gros = 0.6 + 0.9 * np.clip(ndimage.gaussian_filter1d(np.random.RandomState(9).rand(C.w), 3.5)[None, :] * 4 - 1.6, 0, 1) + 0.8 * sombra_lado
    seam = cuerpo & (C.yy > 54.6) & (C.yy - 54.6 < gros)                         # la costura: un reguero que engorda y adelgaza
    cardenillo(C, seam & (C.xx > 24), 1, 0.55, chapa)
    placa = C.dueno == next(i for i, (m, p) in enumerate(C.piezas) if p == COBRE[7] and 90 < m.sum() < 130 and C.xx[m].mean() < 103)
    for x, y in ((99.4, 60.6), (99.8, 66.4)):
        cardenillo(C, C.elipse(x + 0.5, y + 0.7, 2.6, 2.4) & ~C.elipse(x, y, 1.3, 1.3) & placa, 4 + int(y), 0.7, chapa)
    junta_casq = ndimage.binary_dilation(vcasq, iterations=3) & ~vcasq & (placa | cuerpo) & (C.yy > C.xx * -0.54 + 120.5)
    junta_casq &= C.elipse(104.5, 67.6, 5.5, 3.2) | C.elipse(110.5, 65.2, 3.2, 2.2)   # un grumo donde casquillo, placa y panza se juntan
    cardenillo(C, junta_casq, 5, 0.8, metal)
    cardenillo(C, vc & C.elipse(62, 24.8, 5.6, 2.4) & ~C.elipse(61, 23.4, 3.2, 1.6), 8, 0.6, chapa)                              # al pie del pomo
    for x, y, d in ((37, 86.5, 0.15), (64, 90.5, 0.0), (91, 86.5, 0.25)):         # donde las patas se meten bajo la panza
        cardenillo(C, cuerpo & C.elipse(x + 2.0, y + 0.8, 4.0, 2.0) & (C.yy > y - 0.5) & (C.xx > x - 1.5), 20 + int(x), d, chapa)
    # chorretes que bajan de la costura y de los remaches, siguiendo la panza
    for x, y, L, w, d in [(23.0, 60, 10, 1.8, -0.3), (86.2, 60.5, 14, 2.0, 0.3), (65, 60, 6, 1.3, 0.2), (101, 69.5, 8, 1.5, -0.2), (108.5, 56, 8, 1.4, 0.3)]:
        chorrete(C, x, y, L, w, cuerpo & ~bajo, forma, d)
    # remaches: bolitas de cobre con su brillo, sombreadas de nuevo como esferas (centro y radio, de su pieza)
    for i in remaches:
        m = C.piezas[i][0]; vis = (C.dueno == i) & metal
        ys, xs = np.where(m); cx, cy = xs.mean() + 0.5, ys.mean() + 0.5; r = math.sqrt(m.sum() / math.pi)
        C.rgb[vis] = C.color(np.clip(C.I_esfera(cx - r * 0.3, cy - r * 0.35, r * 1.4, r * 1.4, spec=0.6, brillo=8) * 0.62 + 0.3, 0, 1), COBRE, dither=0)[vis]
        sombra = (ndimage.shift(vis.astype(float), (1, 1), order=0) > 0) & ~vis & metal
        C.oscurece(sombra, 0.62)
        en_sombra = cx > 95                                                       # los de la placa, en el lado oscuro
        C.rgb[vis & C.elipse(cx - r * 0.35, cy - r * 0.4, r * 0.6, r * 0.55)] = rgb(COBRE[3 if en_sombra else 1])
        C.px([(cx - r * 0.4, cy - r * 0.45)], COBRE[2] if en_sombra else "#fff6f0"); C.px([(cx + r * 0.5, cy + r * 0.55)], COBRE[6])
    return C


GUIONES = {"V_CAZO_COBRE": cazo_cobre}
