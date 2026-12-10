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
VERDIN = tonos(["#dcf8e6", "#a6e6c8", "#6ecaa8", "#44a28a", "#2c7a6c", "#1c544e", "#10322f"], 9)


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


def verdin(C, banda, rnd, semilla, densidad=0.5, metal=None):
    """Costra de verdín: grumos que se agarran a la junta, con su relieve (luz arriba a la izquierda), algo de
    sombra sobre el cobre por debajo y, en las zonas en sombra del cazo, más oscuros."""
    rs = np.random.RandomState(semilla)
    ru = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.0); ru = (ru - ru.mean()) / (ru.std() + 1e-9)
    dt = ndimage.distance_transform_edt(banda)
    m = banda & (ru + dt * 0.55 > 1.1 - densidad * 1.6)
    m = ndimage.binary_opening(m) | (m & ndimage.binary_erosion(banda))
    if metal is not None: m &= metal
    if not m.any(): return m
    h = ndimage.gaussian_filter(m.astype(float) + 0.35 * ru * m, 0.9)
    gy, gx = np.gradient(h)
    I = C._I(-gx * 2.4, -gy * 2.4, np.ones_like(gx), spec=0.1)
    base = np.clip(_lum(C.rgb.astype(float)) / 200, 0, 1)                        # sigue la luz que ya tenía el metal
    Iv = np.clip((I * 0.55 + 0.5) * (base * 0.9 + 0.25) - 0.05, 0, 1)
    sombra = ndimage.shift(m.astype(float), (1, 1), order=0) > 0
    C.oscurece(sombra & ~m & (C.dueno >= 0), 0.72)
    C.rgb[m] = C.color(Iv, VERDIN, dither=0.4)[m]
    ys, xs = np.where(ndimage.binary_erosion(m))                                  # granos sueltos de la costra, con su luz
    for _ in range(len(xs) // 14):
        j = rnd.randrange(len(xs)); x, y = xs[j], ys[j]
        C.px([(x, y)], VERDIN[1]); C.px([(x + 1, y + 1)], VERDIN[6])
    return m


def reguero(C, x, y, L, w, metal, ondula=0.0):
    """Reguero de verdín que ha escurrido con el agua: mancha que se afina hacia abajo, más clara en el centro."""
    pts = [(x + ondula * math.sin(t * 2.2), y + t * L) for t in np.linspace(0, 1, 6)]
    m = np.zeros((C.h, C.w), bool); nucleo = np.zeros_like(m)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        r0 = w * (1 - i / 5 * 0.75); r1 = w * (1 - (i + 1) / 5 * 0.75)
        m |= C.capsula(a, b, r0, r1); nucleo |= C.capsula(a, b, r0 * 0.45, r1 * 0.45)
    m &= metal; nucleo &= m
    C.tinte(m, VERDIN[5], 0.3); C.tinte(nucleo, VERDIN[3], 0.25)


def cazo_cobre():
    C = cazo(); rnd = random.Random(25)
    metal, cuerpo = piezas_de_metal(C)
    a_cobre(C, metal, cuerpo)
    remaches = [i for i, (m, p) in enumerate(C.piezas) if p is None and m.sum() <= 60 and ((C.dueno == i) & metal).any()]
    chapa = metal.copy()                                                                  # el verdín se agarra alrededor, no encima
    for i in remaches: chapa &= ~ndimage.binary_dilation(C.dueno == i)
    # el cobre pulido: un brillo ancho y rosado en la panza, arriba a la izquierda, con su núcleo nítido,
    # y la luz rebotada, cálida, en el borde de abajo a la derecha
    tb = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
    g = np.exp(-(((C.xx - 36) / 13) ** 2 + ((C.yy - 65) / 5.5) ** 2 + 0.5 * (C.xx - 36) * (C.yy - 65) / 60))
    for lim, c, f in ((0.35, COBRE[2], 0.4), (0.6, COBRE[1], 0.5), (0.85, COBRE[0], 0.55)):
        C.tinte(cuerpo & (g + (tb - 0.5) * 0.12 > lim), c, f)
    reb = cuerpo & ~ndimage.binary_erosion(cuerpo, iterations=3) & (C.xx > 70) & (C.yy > 74)
    C.tinte(reb, COBRE[4], 0.4)
    # chapa martillada: el cuerpo entero y el disco de la tapa
    martillado(C, cuerpo, rnd, 14, zona=cuerpo & (C.yy > 60) & (C.yy < 84) & (C.xx < 96))
    tapa = metal & (C.yy < 44) & (C.yy > 26)
    martillado(C, tapa, rnd, 5, 1.6, 2.4, zona=tapa & (C.yy < 38) & (C.xx < 80))
    # verdín en las juntas
    seam = cuerpo & (np.abs(C.yy - 54.2) < 1.9 + 0.8 * np.sin(C.xx * 0.7))                 # costura remachada
    verdin(C, seam, rnd, 1, 0.42, chapa)
    for x in (22, 43, 64, 85):                                                            # alrededor de los remaches, más abajo
        anillo = C.elipse(x + 0.6, 58.4, 4.0, 3.6) & ~C.elipse(x, 57, 2.6, 2.6) & (C.yy > 57.5)   # media luna por debajo
        verdin(C, anillo & cuerpo, rnd, 10 + x, 0.45 if x in (22, 85) else 0.3, chapa)
    bajo_borde = cuerpo & (C.yy < 53) & (C.yy > 49)                                       # pliegue bajo el reborde
    verdin(C, bajo_borde & ((C.xx < 30) | (C.xx > 96)), rnd, 2, 0.5, chapa)
    placa = C.dueno == next(i for i, (m, p) in enumerate(C.piezas) if p == HIERRO[9] and 90 < m.sum() < 130 and C.xx[m].mean() < 103)
    marco = ndimage.binary_dilation(placa, iterations=3) & ~placa & cuerpo                 # cerco de la placa del asa
    verdin(C, marco & (C.xx < 102), rnd, 3, 0.55, chapa)
    for x, y in ((99.4, 60.6), (99.8, 66.4)):
        verdin(C, C.elipse(x + 0.5, y + 0.6, 2.6, 2.4) & ~C.elipse(x, y, 1.2, 1.2) & placa, rnd, 4 + int(y), 0.6, chapa)
    casq = metal & (C.xx > 108) & (C.yy < 66) & (C.yy > 56)                               # boca del casquillo, junto a la madera
    verdin(C, casq & (C.xx > 110), rnd, 5, 0.6, chapa)
    # tapa: donde el disco asienta en el reborde, a los lados, y donde se le suelda la cazoleta del pomo
    canto_lados = metal & (C.yy > 37) & (C.yy < 43) & ((C.xx < 26) | (C.xx > 98))
    verdin(C, canto_lados, rnd, 6, 0.45, chapa)
    cup = C.elipse(62, 30, 22, 6)
    verdin(C, metal & ndimage.binary_dilation(cup, iterations=2) & ~C.elipse(62, 29.4, 21, 5) & (C.yy > 30) & (C.xx > 66), rnd, 7, 0.45, chapa)
    verdin(C, metal & C.elipse(62, 24.5, 5.4, 2.6) & ~C.elipse(61, 23, 3, 1.6), rnd, 8, 0.6, chapa)
    # donde las patas se meten bajo la panza
    for x, y in ((37, 86.5), (64, 90.5), (91, 86.5)):
        verdin(C, cuerpo & C.elipse(x, y + 0.6, 6, 2.6) & (C.yy > y - 1.6), rnd, 20 + x, 0.3, chapa)
    # regueros que bajan de la costura y de los remaches
    for x, y, L, w, o in [(23.5, 60.5, 8, 1.6, 0.4), (86.5, 60.5, 10, 1.6, 0.5), (44.5, 60.5, 5, 1.2, -0.3), (100.5, 69, 6, 1.4, 0.2)]:
        reguero(C, x, y, L, w, cuerpo, o)
    # remaches: bolitas de cobre con su brillo, sombreadas de nuevo como esferas (centro y radio, de su pieza)
    for i in remaches:
        m = C.piezas[i][0]; vis = (C.dueno == i) & metal
        ys, xs = np.where(m); cx, cy = xs.mean() + 0.5, ys.mean() + 0.5; r = math.sqrt(m.sum() / math.pi)
        C.rgb[vis] = C.color(np.clip(C.I_esfera(cx - r * 0.3, cy - r * 0.35, r * 1.4, r * 1.4, spec=0.6, brillo=8) * 0.62 + 0.3, 0, 1), COBRE, dither=0)[vis]
        sombra = (ndimage.shift(vis.astype(float), (1, 1), order=0) > 0) & ~vis & metal          # sombra arrojada en la chapa
        C.oscurece(sombra, 0.62)
        C.rgb[vis & C.elipse(cx - r * 0.35, cy - r * 0.4, r * 0.6, r * 0.55)] = rgb(COBRE[1])
        C.px([(cx - r * 0.4, cy - r * 0.45)], COBRE[0]); C.px([(cx + r * 0.5, cy + r * 0.55)], COBRE[6])
    return C


GUIONES = {"V_CAZO_COBRE": cazo_cobre}
