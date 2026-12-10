# Familia del juguete de cuerda (T04): su variante, la Tropa de soldaditos de cuerda (V_TROPA). Lienzo de 128x112.
# Tres soldaditos marchando juntos. Cada uno es el soldadito de villanos_hd.soldadito() dibujado de verdad a
# menor escala (no un sprite encogido): la función base se ejecuta sobre un lienzo cuya rejilla está escalada,
# así que hereda cualquier arreglo que se le haga al soldadito y conserva el sombreado y los bordes nítidos.
# Dos ayudas de la base (correa y veta) miran las máscaras por coordenada; mientras se dibuja a escala se cambian
# por sus equivalentes de abajo, que hacen lo mismo pero buscan el píxel que toca en la rejilla escalada.
# Lo que a esa escala se queda en dos o tres píxeles (ojos, boca, engranaje, mano que cuelga, bocamanga, botas y
# charreteras) se vuelve a pintar a mano en la rejilla de verdad, píxel a píxel, con las mismas rampas de la base.
import math
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER, LIGHT
from hd import tonos
from hd2 import Comp, HIERRO
import villanos_hd as VH
from villanos_hd import ORO, ROJO, MADERA_P, NEGRO_B


class CompEscala(Comp):
    """Lienzo cuyas coordenadas son las del dibujo original (112x128) pero con menos píxeles.
    deform(x, y) -> (x, y) permite doblar una zona (la pierna que se levanta al marchar)."""
    escala = 1.0
    deform = None

    def __init__(self, w, h):
        s = self.escala
        W, H = int(math.ceil(w * s)), int(math.ceil(h * s)) + 2
        super().__init__(W, H)
        self.iy, self.ix = np.mgrid[0:H, 0:W]
        self.xx = (self.ix + 0.5) / s
        self.yy = (self.iy + 0.5) / s - 2 / s
        if self.deform: self.xx, self.yy = type(self).deform(self.xx, self.yy)

    def color(self, I, ramp, dither=0.35):                                  # el tramado va por píxel de verdad
        k = len(ramp); v = I * (k - 1) + (BAYER[self.iy % 4, self.ix % 4] - .5) * dither
        idx = np.clip(np.round(v), 0, k - 1).astype(int)
        return np.array([rgb(c) for c in ramp[::-1]])[idx]

    def px(self, pts, color):                                               # el píxel más cercano al punto original
        c = rgb(color)
        for x, y in pts:
            d = (self.xx - x) ** 2 + (self.yy - y) ** 2
            k = np.unravel_index(np.argmin(d), d.shape)
            if d[k] > (1.0 / self.escala) ** 2: continue
            self.rgb[k] = c
            if self.dueno[k] < 0: self.dueno[k] = 10 ** 6

    def I_borde(self, m, R=None, **k):                                      # el radio viene en unidades del dibujo original
        return super().I_borde(m, R=None if R is None else max(1.0, R * self.escala), **k)

    def en(self, m, x, y):
        """¿Está el punto (x, y) del dibujo original dentro de la máscara m de la rejilla escalada?"""
        i, j = int(round((y + 2 / self.escala) * self.escala - 0.5)), int(round(x * self.escala - 0.5))
        return 0 <= i < self.h and 0 <= j < self.w and bool(m[i, j])

    def trazo(self, pts, color, solo=None):                                 # línea de un píxel que sigue la deformación
        m = np.zeros((self.h, self.w), bool)
        for a, b in zip(pts, pts[1:]): m |= self.capsula(a, b, 0.56 / self.escala)
        if solo is not None: m &= solo
        self.rgb[m] = rgb(color); self.dueno[m & (self.dueno < 0)] = 10 ** 6


def correa_esc(C, pts, r, ramp, base_I, rnd, perfil):
    """villanos_hd.correa para el lienzo escalado: misma correa, costuras y cantos gastados."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b in zip(pts, pts[1:]):
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r * 1.8, spec=0.15)
        I[mm & ~m] = Ii[mm & ~m]; m |= mm
    C.pieza(m, C.color(np.clip(I * 0.45 + base_I * 0.6, 0, 1), ramp, dither=0.25), perfil=perfil)
    for a, b in zip(pts, pts[1:]):                                          # costuras: una puntada cada 2/escala px
        L = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        paso = 2 / C.escala
        for k in range(int(L / paso)):
            t = (k * paso + paso / 2) / L; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            q = (x + nx * (r - 1.1 / C.escala * 0.8), y + ny * (r - 1.1 / C.escala * 0.8))
            if C.en(m, *q): C.px([q], ramp[-3])
    borde = m & ~ndimage.binary_erosion(m)
    ys, xs = np.nonzero(borde)
    for i in rnd.sample(range(len(xs)), len(xs) // 6):                      # cantos gastados
        C.rgb[ys[i], xs[i]] = rgb(ramp[1] if ys[i] < np.mean(ys) else ramp[-2])
    return m


def veta_esc(C, m, x0, ramp, rnd, n=3, amp=0.8):
    """villanos_hd.veta para el lienzo escalado: las vetas recorren la pieza en coordenadas del dibujo original."""
    H0 = int(C.h / C.escala)
    for k in range(n):
        xb = x0 + (k - (n - 1) / 2) * 1.6 + rnd.uniform(-0.3, 0.3); f = rnd.uniform(0.15, 0.3); ph = rnd.uniform(0, 6)
        for y in range(H0):
            x = xb + amp * math.sin(y * f + ph)
            if C.en(m, x, y) and (y + k) % 9 != 0:
                C.px([(x, y)], ramp[-3])
                if C.en(m, x - 1 / C.escala, y) and y % 3 == 0: C.px([(x - 1 / C.escala, y)], ramp[1])


def _paso(levanta, alto):
    """Deformación para marchar: la pierna `levanta` (-1 izquierda, 1 derecha) sube `alto` px con la rodilla."""
    def f(xx, yy):
        lado = np.clip((56 - xx) * levanta * -1 / 3 + 0.5, 0, 1)            # 1 en la pierna que sube, 0 en la otra
        t = np.clip((yy - 86) / 14, 0, 1); t = t * t * (3 - 2 * t)        # empieza bajo la chaqueta
        return xx, yy + alto * t * lado
    return f


def soldadito_a(escala, levanta, alto):
    """Ejecuta el soldadito de villanos_hd en un lienzo escalado y con la pierna levantada."""
    Cls = type("CompSold", (CompEscala,), {"escala": escala, "deform": staticmethod(_paso(levanta, alto))})
    Cls.deform = staticmethod(_paso(levanta, alto))
    viejos = VH.Comp, VH.correa, VH.veta
    VH.Comp, VH.correa, VH.veta = Cls, correa_esc, veta_esc
    try:
        return VH.soldadito()
    finally:
        VH.Comp, VH.correa, VH.veta = viejos


# ---------------------------------------------------------------- retoques en la rejilla de verdad
# Piezas del soldadito de la base, por su orden de dibujo (siempre el mismo, a cualquier escala)
LLAVE, COLLARIN, ENGRANAJE = (0, 2, 3, 4), 1, (5, 6, 7, 8)
BOTAS = ((13, 14), (15, 16))
CHAQUETA, CHARRETERAS, MANGA_I, CLAVIJA_I, BOCAMANGA_I, MANO_I = 17, (28, 29), 30, 31, 32, 36
CABEZA, OJOS, BIGOTE, BARBOQUEJO, VISERA = 55, tuple(range(56, 64)), tuple(range(64, 70)), 70, 74
PIELP = [rgb(c) for c in MADERA_P]


def nat(S):
    """Coordenadas de píxel de verdad (centros) del lienzo escalado."""
    return S.ix + 0.5, S.iy + 0.5


def filas(S, idx):
    m = np.isin(S.dueno, idx); ys, xs = np.nonzero(m)
    return (ys.min(), ys.max(), xs.min(), xs.max()) if len(ys) else None


def pon(S, m, color, dueno=None):
    S.rgb[m] = color if np.ndim(color) == 1 or (hasattr(color, "shape") and color.shape == (3,)) else color[m]
    if dueno is not None: S.dueno[m] = dueno


def cara(S, canta):
    """Ojos, carrillos, nariz y boca píxel a píxel: cuenca en sombra bajo la visera, párpado pintado, iris azul con su
    pupila y su brillo; boca bajo el bigote (abierta, cantando el paso, en el de delante)."""
    s = S.escala
    v0, v1, *_ = filas(S, (VISERA,))
    b0, b1, *_ = filas(S, BIGOTE)
    piel = np.isin(S.dueno, (CABEZA,) + OJOS + BIGOTE)
    X, Y = nat(S)
    I = np.clip(S.I_cil_v(54, 10, spec=0.5), 0, 1)
    skin = S.color(I, MADERA_P, dither=0)
    zona = piel & (S.iy > v1)
    S.rgb[zona] = skin[zona]; S.dueno[zona] = CABEZA
    r_lid = v1 + 1
    cuenca = zona & (S.iy == r_lid)
    S.rgb[cuenca] = (S.rgb[cuenca] * 0.72).astype(np.uint8)                 # la visera deja la frente y las cuencas en sombra
    cl, cr = int(52 * s), int(60 * s)
    ancho = 4 if s >= 0.6 else 3
    LID = [rgb("#8a5a3a"), rgb("#5a3420"), rgb("#3a2012")]
    BL, BL2 = rgb("#f4f2fa"), rgb("#c8c4d4")
    IR, IR2, PUP, BRI = rgb("#7ab8f0"), rgb("#3a76c4"), rgb("#0a0a16"), rgb("#c4e6ff")
    for c in (cl, cr):
        cols = list(range(c - 2, c + 2)) if ancho == 4 else list(range(c - 1, c + 2))
        lid = [LID[0]] + [LID[1]] * (ancho - 2) + [LID[2]]                   # párpado pintado, con su luz a la izquierda
        # el globo con el iris (mira hacia donde marchan): brillo y pupila arriba, iris claro y oscuro abajo
        f1 = [BL, BRI, PUP, BL] if ancho == 4 else [BRI, PUP, BL]
        f2 = [BL2, IR2, IR, BL2] if ancho == 4 else [IR2, IR, BL2]
        for k, x in enumerate(cols):
            S.rgb[r_lid, x], S.rgb[r_lid + 1, x], S.rgb[r_lid + 2, x] = lid[k], f1[k], f2[k]
            S.dueno[r_lid:r_lid + 3, x] = CABEZA
    # carrillos con colorete y nariz de madera, si hay sitio entre los ojos y el bigote
    r_c = r_lid + 3
    if r_c < b0:
        for c, d in ((cl, -1), (cr, 1)):
            for x in (c + d, c + d * 2 if ancho == 4 else c + d):
                if piel[r_c, x]: S.rgb[r_c, x] = (np.array(S.rgb[r_c, x], float) * 0.6 + np.array(rgb("#e07070")) * 0.4).astype(np.uint8)
        cm = (cl + cr) // 2
        S.rgb[r_c, cm] = PIELP[0]; S.rgb[r_c, cm + 1] = PIELP[3]
        if r_c + 1 < b0: S.rgb[r_c + 1, cm + 1] = PIELP[4]
    # bigote de dos mechones que se curvan hacia fuera (el de la izquierda, más a la luz) y la boca debajo
    BIG = [rgb(c) for c in ["#d8aa78", "#a8784a", "#7a5030", "#4e3018", "#2e1a0a"]]
    centro = (cl + cr) / 2
    impar = abs(centro - round(centro)) < 0.01
    medio = int(round(centro)) if impar else int(centro)
    mitad = max(2, int(round((b1 - b0 + 1) * 0 + (cr - cl) / 2 + 0.6)))
    f0 = [2, 0, 1, 2]; f1 = [3, 2, 1, 1]
    for lado in (-1, 1):
        luz = 0 if lado < 0 else 1
        for k in range(mitad):
            x = (medio - 1 - k if lado < 0 else medio + 1 + k) if impar else (medio - k if lado < 0 else medio + 1 + k)
            for j, fila in enumerate((f0, f1)):
                if k == 0 and j == 1: continue
                if k == mitad - 1 and j == 0: continue                         # la punta se curva hacia abajo
                y = b0 + j
                if piel[y, x]: S.rgb[y, x] = BIG[min(4, fila[min(k, 3)] + luz)]; S.dueno[y, x] = CABEZA
    if impar and piel[b0, medio]: S.rgb[b0, medio] = BIG[3]                     # la raya del bigote bajo la nariz
    r_b = b0 + 2
    xs_b = [medio] if impar and s < 0.55 else ([medio, medio + 1] if not impar else [medio - 1, medio])
    if canta:                                                                 # «¡Un, dos!»: boca abierta, sin dientes
        for x in xs_b: S.rgb[r_b, x] = rgb("#3a1418"); S.rgb[r_b + 1, x] = rgb("#c87868")
        S.rgb[r_b, xs_b[-1]] = rgb("#6a2028")
    else:
        for x in xs_b: S.rgb[r_b, x] = rgb("#9a4a3c")
        S.rgb[r_b, xs_b[-1]] = rgb("#7a3428")
    S.dueno[r_b, xs_b] = CABEZA


def engranaje(S):
    """La rueda dentada del mecanismo, repintada a su tamaño: dientes iguales alrededor de un disco, llanta, alma
    rebajada con su cubo y el eje de hierro en medio; latón con el brillo arriba a la izquierda. Asoma entera por
    encima del hombro (tapa la casaca, que recibe su sombra de contacto); la cabeza, el brazo y el fusil la tapan a
    ella, y la charretera, que se pinta después, solo le come los dientes de abajo. En los soldaditos pequeños se
    dibuja algo más grande y más arriba para que no se quede en una corona de dientes."""
    s = S.escala
    viejo = np.isin(S.dueno, ENGRANAJE)
    X, Y = nat(S)
    peque = s < 0.6
    cx, cy = 73.4 * s + (1.4 if peque else 0), 38.6 * s + 2 - (1.6 if peque else 0)
    R1 = max(8.0 * s + 0.5, 6.0); R0 = R1 - 1.8
    r = np.hypot(X - cx, Y - cy); ang = np.arctan2(Y - cy, X - cx)
    diente = np.cos((6 if peque else 7) * (ang - 0.2)) > -0.05             # pequeño: menos dientes, para que se lean
    G = r <= np.where(diente, R1, R0)
    libre = viejo | (S.dueno < 0) | np.isin(S.dueno, (CHAQUETA,) + CHARRETERAS + LLAVE + (COLLARIN, 33))
    luz = math.atan2(LIGHT[1], LIGHT[0])
    u = ((X - cx) + (Y - cy)) / (R1 * 1.4)
    I = 0.62 - 0.42 * u                                                     # la cara del disco: clara arriba a la izquierda
    rc = max(1.6, 2.6 * s)
    llanta = (r > R0 - 1.0) & (r <= R0)
    alma = (r <= R0 - 1.0) & (r > rc)
    I = np.where(alma, I - 0.2, I)                                          # alma rebajada
    canto_alma = alma & (r > R0 - 1.9)
    I = np.where(canto_alma & (np.cos(ang - luz) > 0.2), I - 0.12, I)       # la llanta da sombra dentro, arriba a la izquierda
    I = np.where(llanta, I + 0.1, I)
    I = np.where(r > R0, 0.5 + 0.42 * np.cos(ang - luz), I)                 # flancos de los dientes: claros los que miran a la luz
    cubo = r <= rc
    Ic = S._I((X - cx + 0.3) / rc, (Y - cy + 0.3) / rc, np.sqrt(np.clip(1 - ((X - cx + 0.3) ** 2 + (Y - cy + 0.3) ** 2) / rc ** 2, 0, 1)) + 0.2, spec=0.8)
    I = np.where(cubo, Ic, I)
    col = S.color(np.clip(I, 0, 1), ORO, dither=0)
    S.dueno[viejo] = -1
    if peque:                                                               # a este tamaño, la rueda píxel a píxel
        G, col = rueda_px(S, int(cx), int(cy))
    pinta = G & libre
    S.pieza(pinta, col, perfil=ORO[7]); S.i_engranaje = len(S.piezas) - 1
    ex, ey = int(cx), int(cy)                                               # el eje: un píxel de hierro con su brillo
    eje = np.zeros_like(pinta); eje[ey, ex] = True
    eje &= pinta
    S.rgb[eje] = rgb(HIERRO[6])
    if pinta[ey - 1, ex - 1]: S.rgb[ey - 1, ex - 1] = rgb("#fffbe8")      # brillo del cubo, arriba a la izquierda
    bx, by = int(cx - (R0 - 0.5) * 0.72), int(cy - (R0 - 0.5) * 0.72)
    if pinta[by, bx]: S.rgb[by, bx] = rgb("#fffbe8")                        # brillo del latón en la llanta


# rueda pequeña de 13x13 con ocho dientes: «#» disco, «t» diente
RUEDA = [".....ttt.....",
         "..tt.ttt.tt..",
         "..ttt###ttt..",
         "...#######...",
         ".tt#######tt.",
         ".tt#######tt.",
         ".tt#######tt.",
         ".tt#######tt.",
         "...#######...",
         "..ttt###ttt..",
         "..tt.ttt.tt..",
         ".....ttt.....",
         "............."]


def rueda_px(S, ex, ey):
    """Rueda dentada píxel a píxel: los dientes que miran a la luz, claros, y los de abajo a la derecha, oscuros; la
    llanta con su canto; el alma rebajada (sombra dentro, arriba a la izquierda, y la pared de abajo iluminada);
    el cubo abombado con su brillo y el eje de hierro en medio."""
    G = np.zeros((S.h, S.w), bool); col = np.zeros((S.h, S.w, 3), np.uint8)
    oro = [rgb(c) for c in ORO]
    for j, fila in enumerate(RUEDA):
        for i, ch in enumerate(fila):
            if ch == ".": continue
            dx, dy = i - 6, j - 5.5
            y, x = ey + j - 6, ex + i - 6
            if not (0 <= y < S.h and 0 <= x < S.w): continue
            r = math.hypot(dx, dy); u = (dx + dy) / max(r, 1)              # -1.4 arriba a la izquierda, 1.4 abajo a la derecha
            if ch == "t": t = 2.4 + 2.2 * u
            elif r > 2.7: t = 1.8 + 1.0 * u                                 # llanta
            elif r > 1.6: t = 4.9 - 0.5 * u                                 # alma rebajada
            else: t = 1.6 + 1.0 * u                                         # cubo
            col[y, x] = oro[int(np.clip(round(t), 0, 7))]; G[y, x] = True
    col[ey - 1, ex - 1] = rgb("#fffbe8")                                     # brillo del cubo
    col[ey, ex] = rgb(HIERRO[6])                                            # eje
    col[ey - 4, ex - 2] = rgb("#fffbe8")                                     # brillo de la llanta, arriba a la izquierda
    return G, col


def acorta_llave(S, dx):
    """La llave de los de atrás, vista algo más de punta: las anillas y el vástago se acercan dx (en el dibujo
    original) a la espalda siguiendo su eje, para que asomen por detrás del chacó del que va delante."""
    s = S.escala
    px, py = int(round(dx * s)), int(round(0.188 * dx * s))
    if px == 0: return
    m = np.isin(S.dueno, LLAVE)
    col, due = S.rgb.copy(), S.dueno.copy()
    S.dueno[m] = -1
    m2 = np.roll(np.roll(m, py, 0), px, 1)
    c2 = np.roll(np.roll(col, py, 0), px, 1); d2 = np.roll(np.roll(due, py, 0), px, 1)
    ok = m2 & (S.dueno < 0)
    S.rgb[ok] = c2[ok]; S.dueno[ok] = d2[ok]


def mano_colgando(S):
    """La mano que cuelga junto al muslo: dorso con luz arriba a la izquierda, dedos de distinto largo con su
    sombra entre uno y otro y el pulgar por delante; y la bocamanga con grosor: borde de abajo vivo, galón y brillo."""
    s = S.escala
    X, Y = nat(S)
    # bocamanga: cilindro de latón a lo largo de la manga, con el canto de abajo claro y la junta de arriba en sombra
    bm = S.dueno == BOCAMANGA_I
    if bm.any():
        I = np.clip(S.I_cil((36, 50), (32, 77), 6, spec=0.9, brillo=16), 0, 1)
        col = S.color(I, ORO, dither=0)
        ys = np.nonzero(bm)[0]; y0, y1 = ys.min(), ys.max()
        S.rgb[bm] = col[bm]
        arriba = bm & ~np.roll(bm, 1, axis=0)
        S.rgb[arriba] = (S.rgb[arriba] * 0.6).astype(np.uint8)
        abajo = bm & ~np.roll(bm, -1, axis=0)
        S.rgb[abajo & (X < X[bm].mean() + 1.5)] = rgb(ORO[1])
        galon = bm & (S.iy == (y0 + y1) // 2 + 1) & ~abajo & ~arriba
        S.rgb[galon] = (S.rgb[galon] * 0.72).astype(np.uint8)
    # la mano, píxel a píxel (a este tamaño los dedos son columnas): dorso con luz arriba a la izquierda, nudillos,
    # dedos de distinto largo con la sombra entre uno y otro, y el pulgar por delante, del lado del cuerpo
    vieja = S.dueno == MANO_I
    if not vieja.any(): return
    grande = s >= 0.6
    patron = MANO_G if grande else MANO_P
    y0 = filas(S, (BOCAMANGA_I,))[1] + 1
    x0 = np.nonzero(vieja)[1].min()
    if grande:
        tono = {"h": PIELP[0], "a": PIELP[1], "b": PIELP[2], "c": PIELP[4], "d": PIELP[5], "e": PIELP[6], "n": rgb("#fff4ea")}
        x0 -= 1                                                              # que el pulgar asome por delante del faldón
    else: tono = {"a": PIELP[0], "b": PIELP[1], "c": PIELP[2], "d": PIELP[3], "e": PIELP[4], "n": rgb("#fff4ea")}
    m = np.zeros((S.h, S.w), bool); col = np.zeros((S.h, S.w, 3), np.uint8)
    for j, fila in enumerate(patron):
        for i, ch in enumerate(fila):
            if ch == "." or not (0 <= y0 + j < S.h and 0 <= x0 + i < S.w): continue
            m[y0 + j, x0 + i] = True; col[y0 + j, x0 + i] = tono[ch]
    tapa = np.isin(S.dueno, (BOCAMANGA_I, MANGA_I))
    S.dueno[vieja & ~m] = -1
    S.pieza(m & ~tapa, col, perfil=MADERA_P[6])


# mano que cuelga: (h) a = luz ... e (f) = sombra, n = uña del pulgar; «.» = nada. La grande: dorso con luz arriba a la
# izquierda, nudillos, dedos de largo distinto algo doblados hacia el muslo y el pulgar por delante, con su uña.
MANO_G = ["cddddc.",
          "bbaabcd",
          "ahaabcd",
          "hahabdc",
          "abacbad",
          "bcacbnd",
          ".dbdcd.",
          "..cd..."]
MANO_P = ["dccd.",
          "cbabd",
          "babnd",
          "bdbc.",
          "c.c.."]


def botas(S):
    """Botas de charol repintadas fila a fila: rampa de cilindro, brillo especular vertical arriba a la izquierda,
    la vuelta de la caña con su canto y la puntera con su brillo; los cantos de abajo, redondeados."""
    X, Y = nat(S)
    for (b, v) in BOTAS:
        m = np.isin(S.dueno, (b, v))
        if not m.any(): continue
        ys = np.nonzero(m)[0]; y0, y1 = ys.min(), ys.max()
        vm = S.dueno == v
        yv1 = np.nonzero(vm)[0].max() if vm.any() else y0
        I = np.zeros((S.h, S.w))
        for y in range(y0, y1 + 1):
            xs = np.nonzero(m[y])[0]
            if not len(xs): continue
            xa, xb = xs.min(), xs.max(); w = max(1, xb - xa)
            t = ((np.arange(S.w) + 0.5) - (xa + 0.5)) / (w + 1) * 2 - 1
            baja = np.clip(1 - (y - yv1) / max(1, y1 - yv1), 0, 1) * 0.5 + 0.5      # el brillo se apaga hacia el pie
            Ii = (0.2 + 0.42 * np.clip(-t * 0.7 + 0.4, 0, 1) + 0.14 * np.clip((t - 0.6) / 0.4, 0, 1)
                  + 0.85 * np.exp(-((t + 0.48) / 0.2) ** 2) * (y > yv1) * (y < y1 - 1) * baja)
            I[y] = Ii
        I[vm] += 0.18
        I[vm & ~np.roll(vm, 1, axis=0)] += 0.3                                # canto de la vuelta
        col = S.color(np.clip(I, 0, 1), NEGRO_B, dither=0)
        S.rgb[m] = col[m]
        bajo_v = m & ~vm & np.roll(vm, 1, axis=0)
        S.rgb[bajo_v] = (S.rgb[bajo_v] * 0.5).astype(np.uint8)                # sombra bajo la vuelta
        # puntera: el pie es la parte más ancha de abajo; brillo corto arriba a la izquierda y suela parda
        fila_p = y1 - 2
        xs = np.nonzero(m[fila_p])[0]
        if len(xs) > 3: S.rgb[fila_p, xs[1]:xs[1] + 2] = rgb("#d8d8ec")
        xs = np.nonzero(m[y1])[0]
        S.rgb[y1, xs] = rgb("#2e221e")
        if len(xs) > 2:                                                       # suela con las puntas redondeadas
            S.dueno[y1, xs[0]] = -1; S.dueno[y1, xs[-1]] = -1


def charreteras(S):
    """Charreteras: almohadilla de latón con volumen y canto sobre el hombro, y los flecos que caen sobre la manga
    (de largos distintos, cada uno con su luz)."""
    s = S.escala
    X, Y = nat(S)
    S.dueno[np.isin(S.dueno, CHARRETERAS)] = CHAQUETA
    delante = np.zeros((S.h, S.w), bool)
    for i in range(BOCAMANGA_I + 4, len(S.piezas)):                                 # mano, fusil, cabeza...: no se tapan
        if i != getattr(S, "i_engranaje", -1): delante |= S.dueno == i              # (el engranaje sí: va detrás del hombro)
    for d in (-1, 1):
        x0, y0 = (56 + d * 18.6) * s, 46.6 * s + 2
        peque = s < 0.6
        rx, ry = (3.6, 2.3) if peque else (max(3.0, 7.0 * s), max(1.6, 3.2 * s))   # pequeña: almohadilla más alta
        pad = ((X - x0) / rx) ** 2 + ((Y - y0) / ry) ** 2 <= 1
        # flecos: cuelgan bajo la mitad de afuera de la almohadilla
        fl = np.zeros((S.h, S.w), bool); fI = np.zeros((S.h, S.w))
        largos = [2, 3, 2, 3, 3, 2, 3]
        xs = np.arange(int(x0 - rx + 1), int(x0 + rx))
        for j, x in enumerate(xs):
            yb = int(y0 + ry * np.sqrt(max(0, 1 - ((x + 0.5 - x0) / rx) ** 2)) - 0.5)
            L = largos[(j * 3 + (d > 0)) % len(largos)]
            if peque:                                                        # flecos sueltos, uno sí y otro no, bajo la mitad de fuera
                if (x - xs[0]) % 2 == 1 or (x + 0.5 - x0) * d < -rx * 0.35: continue
                L = 3 if (x // 2) % 2 == 0 else 2
            for k in range(L):
                yy = yb + 1 + k
                if 0 <= yy < S.h:
                    fl[yy, x] = True
                    fI[yy, x] = ((0.85 - 0.22 * k) if peque else (0.8 if j % 2 == 0 else 0.5) - 0.18 * k) - 0.15 * (x - x0) / rx
        Ip = S._I((X - x0 + 0.8) / (rx * 1.2), (Y - y0 + 0.6) / (ry * 1.4), np.sqrt(np.clip(1 - ((X - x0) / rx) ** 2 - ((Y - y0) / ry) ** 2, 0, 1)) + 0.25, spec=0.8, brillo=14)
        canto = pad & ~ndimage.binary_erosion(pad)
        Ip = np.where(canto & (Y < y0), Ip + 0.15, Ip)
        Ip = np.where(canto & (Y > y0), Ip - 0.2, Ip)
        ok = ~delante
        S.pieza(fl & ~pad & ok, S.color(np.clip(fI, 0, 1), ORO, dither=0), perfil=ORO[6])
        S.pieza(pad & ok, S.color(np.clip(Ip, 0, 1), ORO, dither=0), perfil=ORO[7])
        bx, by = int(x0 - rx * 0.45), int(y0 - ry * 0.45)
        if pad[by, bx] and ok[by, bx]: S.rgb[by, bx] = rgb("#fffbe8")


def tropa():
    C = Comp(128, 112)
    # de atrás (más pequeño, arriba a la derecha) a delante (más grande, abajo a la izquierda): van en columna, a paso;
    # la llave de cada uno queda detrás del que le sigue y el fusil del de delante pasa por delante del de atrás.
    # (escala, x, y, pierna que levanta, alto del paso, canta, cuánto se ve de punta la llave)
    filas_ = [(0.50, 72, 0, -1, 14, False, 7.0), (0.57, 37, 11, -1, 14, False, 10.5), (0.66, 0, 24, -1, 14, True, 0.0)]
    previas = np.zeros((C.h, C.w), bool)
    for s, ox, oy, lev, alto, grita, dx in filas_:
        S = soldadito_a(s, lev, alto)
        acorta_llave(S, dx)
        engranaje(S)
        botas(S)
        cara(S, grita)
        mano_colgando(S)
        charreteras(S)
        img = S.final(sombras=True)                                         # sombras y perfiles internos del soldadito
        sil = S.dueno >= 0
        m = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
        h, w = sil.shape
        y1, x1 = min(C.h, oy + h), min(C.w, ox + w)
        m[oy:y1, ox:x1] = sil[:y1 - oy, :x1 - ox]
        col[oy:y1, ox:x1] = img[:y1 - oy, :x1 - ox, :3]
        C.pieza(m, col)
        # donde tapa a uno de atrás, su borde se oscurece en su propio tono (perfil), sin tinta dentro
        borde = m & ndimage.binary_dilation(previas & ~m)
        C.rgb[borde] = (C.rgb[borde] * 0.5).astype(np.uint8)
        previas |= m
    return C


GUIONES = {"V_TROPA": tropa}
