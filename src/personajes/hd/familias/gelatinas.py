# Familia de la gota de gelatina (T06, en src/arte/hd.py). Las variantes parten del dibujo base,
# importado y no copiado, para que hereden cualquier arreglo futuro de la gelatina.
import numpy as np, math
from scipy import ndimage
from arte import rgb, INK, LIGHT
from hd import tonos, gelatina, HD
from hd2 import Comp
from villanos_hd import curva

BARRO = tonos(["#c8aa74", "#a08454", "#7c6238", "#5c4626", "#40301a", "#281c10", "#18100a"], 10)
CORTEZA = tonos(["#c4a274", "#9a7650", "#76563a", "#563c28", "#3a281a", "#22160e"], 9)
ASTILLA = tonos(["#f4e4b8", "#d8bc88", "#ae8e5c", "#7c6040"], 5)         # madera fresca de la punta rota
PIEDRA = tonos(["#ece4c8", "#bcb294", "#8c8468", "#5e5844", "#38342a", "#1e1c16"], 8)
LATON = tonos(["#fff4c4", "#e4cc78", "#b8983e", "#86692a", "#58441a", "#30240e"], 9)
HOJA = tonos(["#eef8a8", "#bcdc66", "#88b440", "#5c8a2c", "#3c621e", "#243e12"], 8)
# la gelatina de ciénaga: el mismo verde con las sombras hacia el pardo de agua estancada y la luz amarillenta
CIENAGA = tonos(["#f0f6b6", "#cfe282", "#aacc5c", "#8cb046", "#74963a", "#5f7c30", "#4c6428", "#3c4e20", "#2c3a18", "#1e2810"], 16)
VERDE_AGUA = np.array(rgb("#5a7230"), float)


def a_comp(L):
    """Pasa un dibujo hecho con Lienzo a Comp: todo lo de dentro es la pieza 0 y la tinta se rehace en final()."""
    a = L.img; h, w = a.shape[:2]
    C = Comp(w, h)
    lleno = a[..., 3] > 0
    tinta = lleno & np.all(a[..., :3] == np.array(INK), axis=2)
    fuera = ndimage.binary_dilation(~lleno, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    cuerpo = lleno & ~(tinta & fuera)                                  # la tinta interior se queda como color
    C.rgb[:] = a[..., :3]
    C.pieza(cuerpo, C.rgb.copy())
    return C


def relleno_gota():
    """Rehace el relleno liso de la gota base (sin sus objetos) para poder sombrearlo con más tonos y sin damero."""
    L = HD(128, 104)
    gel = tonos(["#e8ffb8", "#a8e868", "#78c844", "#50a030", "#347624", "#1a4414"], 9)
    m = L.P([(4, 50), (6, 34), (13, 20), (22, 11), (33, 8), (44, 12), (53, 22), (58, 36), (60, 50)])
    _, col = L.volumen(m, gel, dither=0.35)
    nucleo = L.E(32, 32, 16, 11) & m
    borde = m & ~ndimage.binary_erosion(m, iterations=3) & (L.yy < 90)
    col[nucleo] = (col[nucleo] * 0.85).astype(np.uint8)
    col[borde] = np.clip(col[borde] * 1.12 + 8, 0, 255).astype(np.uint8)
    # la misma luz, continua: así se puede volver a cuantizar con una rampa más larga
    dt = ndimage.distance_transform_edt(m); R = dt.max(); t = np.clip(dt / R, 0, 1)
    hgt = ndimage.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * R, 0.7); gy, gx = np.gradient(hgt)
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    I = np.clip(n @ LIGHT, 0, 1) * 0.88 + 0.12
    I[nucleo] *= 0.86
    I[borde] = I[borde] * 1.08 + 0.05
    return m, col, I


def suave(C, I, m, s):
    """Difumina un campo solo dentro de la máscara (sin traer lo de fuera)."""
    w = ndimage.gaussian_filter(m.astype(float), s)
    return np.where(m, ndimage.gaussian_filter(I * m, s) / (w + 1e-6), I)


def nubes(C, semilla, escala):
    """Campo suave 0..1 (manchas grandes, sin puntos sueltos) para la turbidez del agua."""
    rs = np.random.RandomState(semilla)
    f = ndimage.gaussian_filter(rs.rand(C.h, C.w), escala)
    return (f - f.min()) / (f.max() - f.min() + 1e-9)


def velo(C, m, color, a):
    """Mezcla un color con una opacidad que varía por píxel (a: campo 0..1)."""
    a = np.where(m & (C.dueno == 0), a, 0)[..., None]
    C.rgb[:] = (C.rgb * (1 - a) + np.array(rgb(color), float) * a).astype(np.uint8)


def sumergir(C, m, col, f, verde=0.3, s=0.55):
    """Lo que se ve a través de la gelatina: borroso, con el verde de delante mezclado y el borde blando."""
    if s:
        w = ndimage.gaussian_filter(m.astype(float), s)
        cb = np.stack([ndimage.gaussian_filter(col[..., k].astype(float) * m, s) for k in range(3)], -1) / (w[..., None] + 1e-6)
        a = np.clip(w * 1.25, 0, 1) * f
    else:
        cb = col.astype(float); a = m * f
    cb = cb * (1 - verde) + VERDE_AGUA * verde
    a = np.where(C.dueno == 0, a, 0)[..., None]
    C.rgb[:] = (C.rgb * (1 - a) + cb * a).astype(np.uint8)


def ramita(C, pts, r0, r1, nudos=(), astilla=True, semilla=0, rampa=None, vetas=True):
    """Rama que se afina: cilindro curvo con corteza (vetas oscuras con su labio claro), nudos y la punta gruesa
    rota en astillas de madera clara. Devuelve su máscara y su color, sin pintarla."""
    P = np.array(curva(pts, 6, cerrada=False))
    seg = np.diff(P, axis=0); Ls = np.hypot(seg[:, 0], seg[:, 1]); S = np.r_[0, np.cumsum(Ls)]; Lt = S[-1]
    best = np.full((C.h, C.w), 1e9); s = np.zeros_like(best); off = np.zeros_like(best)
    ux_ = np.zeros_like(best); uy_ = np.zeros_like(best)
    for i in range(len(seg)):
        if Ls[i] < 1e-6: continue
        ux, uy = seg[i] / Ls[i]; rx, ry = C.xx - P[i][0], C.yy - P[i][1]
        t = rx * ux + ry * uy
        tc = np.clip(t, -4 if i == 0 else 0, Ls[i] + (4 if i == len(seg) - 1 else 0))
        d2 = (rx - tc * ux) ** 2 + (ry - tc * uy) ** 2
        b = d2 < best
        best[b] = d2[b]; s[b] = S[i] + t[b]; off[b] = (rx * -uy + ry * ux)[b]; ux_[b] = ux; uy_[b] = uy
    r = r0 + (r1 - r0) * np.clip(s / Lt, 0, 1)
    q = np.clip(off / r, -1, 1)
    m = (np.abs(off) <= r) & (s <= Lt + r1 * np.sqrt(np.clip(1 - q * q, 0, 1)) * 1.6)
    if astilla:                                                          # rotura: dientes desiguales de astillas
        diente = 1.7 * np.abs(((q * 1.7 + 0.35 + semilla * 0.13) % 1) * 2 - 1) - 1.1
        m &= s >= diente
        cara = m & (s < diente + 1.6)
    else:
        m &= s >= -r0 * np.sqrt(np.clip(1 - q * q, 0, 1))
        cara = np.zeros_like(m)
    nz = np.sqrt(np.clip(1 - q * q, 0, 1))
    I = C._I(q * -uy_, q * ux_, nz, spec=0.12)
    # vetas de la corteza: surcos largos que siguen la rama, con el labio de luz del lado de arriba
    for k, o in enumerate((-0.55, 0.0, 0.5) if vetas else ()):
        qq = o + 0.12 * np.sin(s / 3.1 + k * 1.7 + semilla)
        tramo = np.sin(s * 0.55 + k * 2.3 + semilla) > -0.35
        surco = m & tramo & (np.abs(off - qq * r) < 0.5)
        labio = m & tramo & (np.abs(off - qq * r + 1.0) < 0.5) & ~surco
        I[surco] *= 0.42; I[labio] = np.minimum(1, I[labio] + 0.2)
    # nudos: bulto que sobresale de un lado, con anillo oscuro, luz arriba a la izquierda y el ojo hundido
    for fr, lado in nudos:
        sk = fr * Lt; j = int(np.searchsorted(S, sk)); j = min(max(j, 1), len(P) - 1)
        ux, uy = seg[j - 1] / Ls[j - 1]; rk = r0 + (r1 - r0) * fr
        cx, cy = P[j][0] + -uy * lado * rk * 0.45, P[j][1] + ux * lado * rk * 0.45
        e = C.elipse(cx, cy, rk * 1.15, rk * 1.0)
        m |= e
        Ie = C.I_esfera(cx - 0.4, cy - 0.4, rk * 1.15, rk * 1.0, spec=0.25)
        I[e] = Ie[e] * 0.9 + 0.05
        anillo = e & ~ndimage.binary_erosion(e)
        I[anillo & (C.xx + C.yy > cx + cy - 0.5)] *= 0.45
        I[C.elipse(cx + 0.3, cy + 0.3, rk * 0.45, rk * 0.4) & e] = 0.05
    col = C.color(np.clip(I, 0, 1), rampa or CORTEZA, dither=0.15)
    if cara.any():                                                       # madera clara de la rotura, con su fibra
        Ia = np.clip(I * 0.8 + 0.25, 0, 1); Ia[cara & (np.abs(off) < 0.6)] *= 0.7
        col[cara] = C.color(Ia, ASTILLA, dither=0.1)[cara]
    return m, col


def hojita(C, x, y, ang, L, W):
    """Hoja de brote doblada por el nervio: panza, punta afilada, cara de luz arriba a la izquierda,
    cara de sombra abajo a la derecha y el nervio claro entre las dos."""
    ca, sa = math.cos(ang), math.sin(ang)
    P = lambda u, v: (x + ca * u - sa * v, y + sa * u + ca * v)
    m = C.poly(curva([P(-0.3, 0), P(L * 0.25, W * 0.8), P(L * 0.6, W * 0.85), P(L * 1.05, 0.1), P(L * 0.6, -W * 0.8), P(L * 0.25, -W * 0.75)], 5))
    u = (C.xx - x) * ca + (C.yy - y) * sa; v = -(C.xx - x) * sa + (C.yy - y) * ca
    luz_v = 1 if (-sa) * -1 + ca * -1 > 0 else -1                        # qué mitad mira a la luz
    lado = np.sign(v + 1e-6) == luz_v
    a = np.clip(u / L, 0, 1)
    I = np.where(lado, 0.86 - 0.22 * np.abs(v) / W - 0.12 * a, 0.42 - 0.12 * np.abs(v) / W - 0.06 * a)
    I = np.where(u < 1.2, I - 0.12, I)                                   # la base, a la sombra de la otra hoja
    col = C.color(np.clip(I, 0, 1), HOJA, dither=0)
    nervio = m & (np.abs(v) < 0.55) & (u > 0.8) & (u < L * 0.78)
    col[nervio] = rgb(HOJA[1])
    C.pieza(m, col, perfil=HOJA[6])


def brote(C, x, y, ang, L=8.0, W=3.0):
    """Dos hojitas que salen del extremo del tallo, abiertas en V: la de atrás más corta y en sombra."""
    hojita(C, x, y, ang + 0.8, L * 0.8, W * 0.85)
    hojita(C, x, y, ang - 0.55, L, W)


def tallo_y_brote(C, gel, pts, r0, r1, ang, L=8.0, W=3.0, semilla=0):
    """Tallo verde tierno que sigue a la corteza: borroso dentro de la gelatina, nítido fuera, y su brote."""
    m, col = ramita(C, pts, r0, r1, astilla=False, semilla=semilla, rampa=HOJA, vetas=False)
    dentro = m & gel & (C.dueno == 0)
    sumergir(C, dentro, col, 0.85, verde=0.15, s=0.3)
    fuera = m & ~gel
    C.pieza(fuera, col, perfil=HOJA[6])
    brote(C, pts[-1][0], pts[-1][1], ang, L, W)
    return fuera


def llave(C, cx, cy):
    """La llave atrapada: anilla (toro), caña y paletón de dos dientes, de latón con brillo y perfil oscuro."""
    rho = np.hypot(C.xx - cx, C.yy - cy); Rt, rt = 2.75, 1.1
    anilla = np.abs(rho - Rt) <= rt
    qa = np.clip((rho - Rt) / rt, -1, 1); nz = np.sqrt(1 - qa * qa)
    I = C._I(qa * (C.xx - cx) / (rho + 1e-6), qa * (C.yy - cy) / (rho + 1e-6), nz, spec=0.55, brillo=18)
    a, b = (cx + 3.2, cy + 0.2), (cx + 12.5, cy + 0.2)
    cana = C.capsula(a, b, 1.35)
    Ic = C.I_cil(a, b, 1.35, spec=0.6, brillo=18)
    cuello = C.elipse(cx + 3.6, cy + 0.2, 1.1, 2.0)
    Iq = C.I_esfera(cx + 3.3, cy - 0.5, 1.2, 2.0, spec=0.4)
    dientes = C.capsula((cx + 9.0, cy + 1), (cx + 9.0, cy + 3.6), 0.95) | C.capsula((cx + 11.6, cy + 1), (cx + 11.6, cy + 3.0), 0.95)
    Id = np.clip(C.I_cil_v(cx + 10, 2.5) * 0.8, 0, 1)
    I = np.where(cana, Ic, I); I = np.where(dientes & ~cana, Id, I); I = np.where(cuello, Iq, I)
    m = anilla | cana | dientes | cuello
    col = C.color(np.clip(I, 0, 1), LATON, dither=0)
    borde = m & ~ndimage.binary_erosion(m)
    col[borde & (C.xx + C.yy > cx + cy + 0.5)] = rgb(LATON[8])                 # perfil oscuro del lado de la sombra
    col[borde & ~(C.xx + C.yy > cx + cy + 0.5)] = rgb(LATON[6])
    col[borde & cana & (C.yy < cy)] = rgb(LATON[5])
    # sombra que la llave echa en la gelatina de detrás
    sm = ndimage.shift(m.astype(float), (1.5, 1.2), order=0) > 0
    velo(C, sm & ~m, "#1e2810", np.full(m.shape, 0.4))
    sumergir(C, m, col, 0.86, verde=0.12, s=0)


def limo():
    """V_LIMO, limo de la ciénaga: la misma gota, turbia de agua estancada, con ramitas y barro dentro."""
    base = gelatina()
    C = a_comp(base)
    gel = C.dueno == 0
    gm, gcol, Ig = relleno_gota()
    liso = gm & gel & np.all(base.img[..., :3] == gcol, axis=2)               # el relleno, sin objetos
    liso |= gel & (C.elipse(24, 78, 4.2, 4.2) | ((C.xx > 25) & (C.xx < 37) & (C.yy > 76) & (C.yy < 81)))   # la llave vieja se rehace
    # 1. la gelatina, de ciénaga: más tonos y el tramado solo en el paso de uno a otro (sin damero)
    Is = suave(C, Ig, gm, 1.0)
    C.rgb[liso] = C.color(np.clip(Is, 0, 1), CIENAGA, dither=0.22)[liso]
    obj = gel & ~liso                                                         # objetos, ojos y brillos: el mismo viraje
    lum = C.rgb.astype(float).mean(axis=2) / 255
    sombra = np.clip((0.62 - lum) / 0.4, 0, 1) * 0.55
    velo(C, obj, "#4a4a1c", sombra)
    velo(C, obj, "#f0f0a8", np.clip((lum - 0.72) / 0.25, 0, 1) * 0.3)
    # 2. agua turbia: nubes de limo en suspensión, más densas abajo, en manchas de borde blando
    ojos = C.elipse(50, 56, 8.5, 9.5) | C.elipse(76, 56, 8.5, 9.5)
    dentro = gel & ndimage.binary_erosion(gel, iterations=3) & ~ojos
    nub = nubes(C, 23, 6) * np.clip((C.yy - 16) / 64, 0.3, 1)
    velo(C, dentro, "#5a5426", np.round(np.clip((nub - 0.35) * 1.3, 0, 0.42) / 0.14) * 0.14)
    # 3. ramitas dentro, borrosas y verdosas: una ahorquillada a la izquierda y otra cruzada a la derecha, más hundida
    m, col = ramita(C, [(13, 70), (20, 63), (28, 58), (36, 52), (45, 47.5)], 2.9, 1.0, nudos=[(0.38, 1)], semilla=1)
    m2, col2 = ramita(C, [(28.5, 57), (31.5, 50), (31.5, 44), (28.5, 38)], 1.8, 0.7, astilla=False, semilla=2)
    m2 &= ~m; col = np.where(m2[..., None], col2, col)
    sumergir(C, m | m2, col, 0.92, verde=0.18, s=0.35)
    m, col = ramita(C, [(86, 77), (93, 71), (100, 68), (105, 62), (108, 56)], 2.5, 0.9, nudos=[(0.45, -1)], semilla=3)
    sumergir(C, m, col, 0.8, verde=0.32, s=0.5)
    # 4. barro posado en el fondo: superficie con grumos, brillo húmedo, lodo que sube y guijarros medio enterrados
    gin = gel & ndimage.binary_erosion(gel, iterations=2)
    x = C.xx
    sup = 85 + 2.0 * np.sin(x / 9.0) + 1.3 * np.sin(x / 4.1 + 1.3) - 3.2 * np.exp(-((x - 40) / 13) ** 2) + 1.5 * np.exp(-((x - 72) / 8) ** 2)
    grumos = [(18, -0.4, 3.0, 2.0), (31, 0.2, 2.6, 1.8), (47, -0.2, 3.2, 2.1), (63, 0.3, 2.4, 1.6), (84, -0.1, 3.0, 2.0), (100, 0.2, 2.6, 1.8), (112, 0.4, 2.0, 1.4)]
    mg = np.zeros_like(gel); brillo = np.zeros_like(gel); Ib = np.clip(0.82 - 0.6 * np.clip((C.yy - sup) / 9, 0, 1) - 0.16 * (x - 64) / 64, 0, 1)
    for gx, dy, rx, ry in grumos:
        gy = 85 + 2.0 * math.sin(gx / 9.0) + 1.3 * math.sin(gx / 4.1 + 1.3) - 3.2 * math.exp(-((gx - 40) / 13) ** 2) + 1.5 * math.exp(-((gx - 72) / 8) ** 2) + dy
        e = C.elipse(gx, gy, rx, ry); mg |= e
        Ie = C.I_esfera(gx - rx * 0.3, gy - ry * 0.4, rx, ry, spec=0.25) * 0.85 + 0.08
        Ib = np.where(e, np.maximum(Ib, Ie), Ib)
        brillo |= e & (C.elipse(gx - rx * 0.4, gy - ry * 0.55, rx * 0.42, ry * 0.26))   # brillo húmedo, corto
        Ib[e & (C.yy > gy + ry * 0.4) & (C.xx > gx)] *= 0.8
    barro = gin & ((C.yy > sup) | mg) & (C.yy > 78)
    for gx, gy, rx, ry in [(26, 94, 2.6, 1.7), (54, 96, 3.0, 1.8), (76, 93, 2.2, 1.5), (95, 96, 2.8, 1.7), (40, 99, 2.2, 1.3)]:   # grumos dentro
        e = C.elipse(gx, gy, rx, ry) & barro
        Ib = np.where(e, np.clip(C.I_esfera(gx - rx * 0.4, gy - ry * 0.5, rx, ry, spec=0.1) * 0.55 + 0.12, 0, 1), Ib)
        sh = C.elipse(gx + 1.2, gy + 1.1, rx, ry) & barro & ~e
        Ib[sh] *= 0.72
    colb = C.color(np.clip(Ib, 0, 1), BARRO, dither=0.25)
    sumergir(C, barro, colb, 0.84, verde=0.12, s=0.4)
    velo(C, brillo & barro, "#f4ecc4", np.full(gel.shape, 0.8))           # brillo húmedo en lo alto de los grumos
    # el lodo que sube y enturbia la gelatina: velos que nacen de la superficie y se deshacen hacia arriba
    alto = np.clip(1 - (sup - C.yy) / 17, 0, 1) * (C.yy < sup + 1)
    pen = nubes(C, 7, 2.6) * (0.35 + 0.65 * np.sin(x / 10 + 0.7) ** 2)
    a = np.clip(alto ** 1.3 * pen * 1.9 - 0.2, 0, 0.55)
    velo(C, dentro & ~barro & ~ojos, "#6a5630", np.round(a / 0.12) * 0.12)
    # guijarros medio enterrados: cara de luz, cara de sombra y el barro apartado alrededor
    for k, (gx, gy, rx, ry) in enumerate([(30, 90.5, 4.2, 3.0), (60, 93, 3.4, 2.5), (91, 91.5, 3.8, 2.7), (108, 95, 2.8, 2.1)]):
        ang = np.linspace(0, 2 * math.pi, 7)[:-1] + k
        pts = [(gx + rx * math.cos(t) * (0.85 + 0.15 * ((j * 7 + k) % 3) / 2), gy + ry * math.sin(t) * (0.85 + 0.15 * ((j * 5 + k) % 3) / 2)) for j, t in enumerate(ang)]
        g = C.poly(curva(pts, 5)) & (C.yy < gy + ry * 0.45) & barro
        Ip = np.clip(C.I_esfera(gx - rx * 0.35, gy - ry * 0.45, rx, ry, spec=0.5, brillo=8) * 1.15 + 0.06, 0, 1)
        Ip[g & ((C.xx - gx) / rx + (C.yy - gy) / ry > 0.55)] *= 0.62                 # cara de sombra
        colp = C.color(Ip, PIEDRA, dither=0.1)
        pb = g & ~ndimage.binary_erosion(g)
        colp[pb & ((C.xx - gx) + (C.yy - gy) > 0)] = rgb(PIEDRA[7])
        lab = ndimage.binary_dilation(g, iterations=1) & ~g & barro & (C.yy >= gy + ry * 0.2)
        velo(C, lab & (C.xx < gx), "#a08454", np.full(g.shape, 0.6))           # labio de barro apartado, con luz
        velo(C, lab & (C.xx >= gx), "#18100a", np.full(g.shape, 0.5))
        sumergir(C, g, colp, 0.9, verde=0.1, s=0)
    # charco: agua de ciénaga parda bajo la gota, y el goterón turbio
    velo(C, gel & (C.yy > 99), "#3e3018", np.full(gel.shape, 0.5))
    velo(C, gel & (C.xx > 112) & (C.yy > 72), "#5a5226", np.full(gel.shape, 0.3))
    # 5. la llave de la izquierda, turbia pero legible
    llave(C, 23.5, 77.5)
    # 6. una ramita que atraviesa la piel y asoma por arriba: borrosa dentro, nítida fuera, con su menisco
    pts = [(57, 37), (62, 28), (67, 20), (71, 13.5), (75.5, 9.5)]
    m, col = ramita(C, pts, 2.9, 2.0, nudos=[(0.5, -1)], astilla=False, semilla=4)
    dentro_r = m & gel; fuera_r = m & ~gel
    sumergir(C, dentro_r, col, 0.82, verde=0.28, s=0.5)
    C.pieza(fuera_r, col, perfil=CORTEZA[8])
    sal = [(x0, y0) for x0, y0 in curva(pts, 6, cerrada=False) if not gel[int(y0), int(x0)]][0]
    men = (C.elipse(sal[0] - 0.6, sal[1] + 2.6, 5.4, 2.6) & gel) & ~m           # menisco: la gelatina sube por la rama
    velo(C, men & (C.xx < sal[0]), "#f0ffd0", np.full(m.shape, 0.45))
    velo(C, men & (C.xx >= sal[0]), "#2a3412", np.full(m.shape, 0.25))
    tallo_y_brote(C, gel, [(74.5, 10.5), (77.5, 8.2), (81, 7)], 1.5, 1.0, -0.25, L=8.5, W=3.1, semilla=5)
    # 7. tallos tiernos que salen del extremo de las ramitas, cruzan la piel y echan brotes fuera
    m, col = ramita(C, [(21.5, 62.5), (20.5, 59.5), (19.8, 57)], 1.2, 0.95, astilla=False, semilla=6)   # rama lateral
    sumergir(C, m & ~ojos, col, 0.88, verde=0.2, s=0.35)
    for tp, ang in [([(20, 58), (18.6, 54.5), (16.6, 51.6)], -2.25),
                    ([(28.6, 39.5), (27.6, 36.6), (25.8, 33.8)], -2.1),
                    ([(107.6, 56.5), (109.4, 53.4), (111.8, 50.6)], -0.95)]:
        tallo_y_brote(C, gel, tp, 1.15, 0.9, ang, L=8.0 if ang < -2 else 9.0, W=3.0 if ang < -2 else 3.3)
    return C


GUIONES = {"V_LIMO": limo}
