# Prueba a doble resolución, segunda tanda: piezas integradas.
# - Todas las piezas se componen en una sola capa; la tinta solo rodea la silueta completa.
# - Donde una pieza tapa a otra no hay tinta: la de atrás recibe sombra de contacto (abajo a la derecha,
#   porque la luz viene de arriba a la izquierda) y la de delante, un perfil en su tono más oscuro.
# - Sombreado por forma real: cilindros, esferas, toros, en vez de un volumen genérico.
import rutas
import numpy as np, random, math
from PIL import Image
from scipy import ndimage
from arte import rgb, INK, BAYER, LIGHT
from hd import tonos

LUZ = LIGHT


class Comp:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(float) + 0.5
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.dueno = np.full((h, w), -1, int)
        self.piezas = []                                                    # (máscara, color de perfil o None)

    # máscaras
    def elipse(self, cx, cy, rx, ry, rot=0.0):
        dx, dy = self.xx - cx, self.yy - cy
        c, s = math.cos(rot), math.sin(rot)
        u, v = dx * c + dy * s, -dx * s + dy * c
        return (u / rx) ** 2 + (v / ry) ** 2 <= 1

    def poly(self, pts):
        from matplotlib.path import Path
        p = Path(pts); inside = p.contains_points(np.c_[self.xx.ravel(), self.yy.ravel()])
        return inside.reshape(self.h, self.w)

    def capsula(self, a, b, r0, r1=None):
        r1 = r0 if r1 is None else r1
        ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay
        t = np.clip(((self.xx - ax) * dx + (self.yy - ay) * dy) / max(1e-6, dx * dx + dy * dy), 0, 1)
        r = r0 + (r1 - r0) * t
        return (self.xx - ax - t * dx) ** 2 + (self.yy - ay - t * dy) ** 2 <= r ** 2

    # sombreado: devuelve la intensidad 0..1 a partir de una normal
    @staticmethod
    def _I(nx, ny, nz, amb=0.14, spec=0.0, brillo=12):
        n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx, ny, nz = nx / n, ny / n, nz / n
        d = np.clip(nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2], 0, 1)
        I = amb + (1 - amb) * d
        if spec:
            hx, hy, hz = LUZ[0], LUZ[1], LUZ[2] + 1; hn = math.sqrt(hx * hx + hy * hy + hz * hz)
            sp = np.clip((nx * hx + ny * hy + nz * hz) / hn, 0, 1) ** brillo
            I = I + spec * sp
        # luz rebotada desde abajo, fría y débil: separa las formas del fondo
        I = I + 0.10 * np.clip(ny, 0, 1) * (1 - d)
        return np.clip(I, 0, 1)

    def I_esfera(self, cx, cy, rx, ry, **k):
        nx = (self.xx - cx) / rx; ny = (self.yy - cy) / ry
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        return self._I(nx, ny, nz, **k)

    def I_cil_h(self, cy, r, **k):                                          # cilindro tumbado (eje horizontal)
        t = np.clip((self.yy - cy) / r, -1, 1)
        return self._I(np.zeros_like(t) - 0.15, t, np.sqrt(1 - t * t), **k)

    def I_cil_v(self, cx, r, **k):                                          # cilindro de pie (patas, cuellos)
        t = np.clip((self.xx - cx) / r, -1, 1)
        return self._I(t, np.zeros_like(t) - 0.2, np.sqrt(1 - t * t), **k)

    def I_cil(self, a, b, r, **k):                                          # cilindro entre dos puntos
        ax, ay = a; bx, by = b; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy) + 1e-9
        px, py = -dy / L, dx / L
        t = np.clip(((self.xx - ax) * px + (self.yy - ay) * py) / r, -1, 1)
        return self._I(t * px, t * py, np.sqrt(1 - t * t), **k)

    def I_borde(self, m, R=None, **k):                                      # volumen genérico por distancia al borde
        dt = ndimage.distance_transform_edt(m); R = R or max(1.0, dt.max())
        t = np.clip(dt / R, 0, 1); hgt = ndimage.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * R, 0.8)
        gy, gx = np.gradient(hgt)
        return self._I(-gx, -gy, np.ones_like(gx) * 1.0, **k)

    def color(self, I, ramp, dither=0.35):                                  # rampa de claro a oscuro
        k = len(ramp); v = I * (k - 1) + (BAYER[self.yy.astype(int) % 4, self.xx.astype(int) % 4] - .5) * dither
        idx = np.clip(np.round(v), 0, k - 1).astype(int)
        cols = np.array([rgb(c) for c in ramp[::-1]]); return cols[idx]

    def pieza(self, m, col, perfil=None):
        """Pinta una pieza encima de lo anterior. perfil: color de su borde donde tapa a otra pieza."""
        i = len(self.piezas); self.piezas.append((m.copy(), perfil))
        self.rgb[m] = col[m] if col.ndim == 3 else col; self.dueno[m] = i

    def oscurece(self, m, f):
        m = m & (self.dueno >= 0); self.rgb[m] = (self.rgb[m] * f).astype(np.uint8)

    def tinte(self, m, color, f):
        m = m & (self.dueno >= 0); c = np.array(rgb(color), float)
        self.rgb[m] = (self.rgb[m] * (1 - f) + c * f).astype(np.uint8)

    def px(self, pts, color):
        c = rgb(color)
        for x, y in pts:
            x, y = int(round(x)), int(round(y))
            if 0 <= x < self.w and 0 <= y < self.h:
                self.rgb[y, x] = c
                if self.dueno[y, x] < 0: self.dueno[y, x] = 10 ** 6

    def trazo(self, pts, color, solo=None):
        for (a, b) in zip(pts, pts[1:]):
            n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
            for k in range(n + 1):
                x = round(a[0] + (b[0] - a[0]) * k / n); y = round(a[1] + (b[1] - a[1]) * k / n)
                if solo is None or (0 <= x < self.w and 0 <= y < self.h and solo[y, x]): self.px([(x, y)], color)

    def final(self, sombras=True):
        """Sombras de contacto entre piezas, perfiles interiores y la tinta de la silueta."""
        out = self.rgb.copy()
        sil = self.dueno >= 0
        if sombras:
            for i, (m, perfil) in enumerate(self.piezas):
                vis = self.dueno == i
                if not vis.any(): continue
                detras = sil & (self.dueno < i) & (self.dueno >= 0)
                d1 = ndimage.shift(vis.astype(float), (1.5, 1.2), order=0) > 0
                d2 = ndimage.shift(vis.astype(float), (3, 2.4), order=0) > 0
                out[d1 & detras & ~vis] = (out[d1 & detras & ~vis] * 0.66).astype(np.uint8)
                out[d2 & detras & ~vis & ~d1] = (out[d2 & detras & ~vis & ~d1] * 0.84).astype(np.uint8)
                if perfil:
                    borde = vis & ndimage.binary_dilation(detras & ~vis)
                    out[borde] = rgb(perfil)
        tinta = ndimage.binary_dilation(sil, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~sil
        img = np.zeros((self.h, self.w, 4), np.uint8)
        img[sil, :3] = out[sil]; img[sil, 3] = 255
        img[tinta, :3] = INK; img[tinta, 3] = 255
        return img

    def png(self, sombras=True):
        return Image.fromarray(self.final(sombras), "RGBA")


HIERRO = tonos(["#c8ccda", "#8a8ea2", "#62667a", "#45485c", "#2e3042", "#1c1d2c", "#0f0f18"], 10)
OXIDO = ["#d0885a", "#a85a30", "#7e3c22", "#552416"]


# ---------------------------------------------------------------- cañoncito de hierro (128x112)
def canon():
    C = Comp(128, 112); rnd = random.Random(28)
    # patas traseras, más oscuras porque quedan detrás; nacen por debajo del cuerpo
    def pata(x0, ytop, ybot, f=1.0):
        a, b = (x0, ytop), (x0 + 1, ybot - 6)
        m = C.capsula(a, b, 5.2, 4.4)
        col = C.color(C.I_cil(a, b, 5.2, spec=0.25) * f, HIERRO)
        C.pieza(m, col, perfil=HIERRO[8])
        rod = C.elipse(x0 + 0.5, ytop + (ybot - ytop) * 0.55, 5.6, 4.2)     # rodilla, pieza aparte para que se lea
        C.pieza(rod, C.color(C.I_esfera(x0 + 0.5, ytop + (ybot - ytop) * 0.55, 5.6, 4.2, spec=0.35) * f, HIERRO), perfil=HIERRO[8])
        pie = C.elipse(x0 + 0.5, ybot - 3, 6, 3.4)                         # pie con tres dedos cortos hacia delante
        C.pieza(pie, C.color(C.I_esfera(x0 + 0.5, ybot - 4, 6, 3.4, spec=0.3) * f, HIERRO), perfil=HIERRO[8])
        for dx in (-6, -2, 2):
            dm = C.capsula((x0 + dx + 2, ybot - 2), (x0 + dx - 1, ybot), 1.8, 1.2)
            C.pieza(dm, C.color(C.I_cil((x0 + dx + 2, ybot - 2), (x0 + dx - 1, ybot), 1.8, spec=0.4) * f, HIERRO), perfil=HIERRO[8])
            C.px([(x0 + dx - 1, ybot)], "#a9aec0")
    for x0 in (84, 104): pata(x0, 74, 104, 0.7)                             # las del otro lado
    for x0 in (30, 56): pata(x0, 72, 104, 0.95)                             # las de este lado, también bajo el tubo
    # el tubo: cilindro que se estrecha hacia la boca, culata redondeada a la derecha
    cy = 58
    r_x = lambda x: 21 + 6 * np.clip((x - 20) / 90, 0, 1)
    tubo = (np.abs(C.yy - cy) <= r_x(C.xx)) & (C.xx >= 20) & (C.xx <= 106)
    culata = C.elipse(106, cy, 14, 27)
    m = tubo | culata
    I = np.where(culata & (C.xx > 106), C.I_esfera(104, cy, 16, 27, spec=0.5, brillo=18), C.I_cil_h(cy, r_x(C.xx), spec=0.55, brillo=18))
    C.pieza(m, C.color(I, HIERRO), perfil=HIERRO[9])
    # boton de la culata (cascabel)
    bot = C.elipse(121, cy, 4.5, 5.5)
    C.pieza(bot, C.color(C.I_esfera(121, cy, 4.5, 5.5, spec=0.5), HIERRO), perfil=HIERRO[9])
    # aros de refuerzo: cilindros algo más gruesos, cada uno con sus remaches
    for xb in (34, 62, 90):
        r = r_x(xb) + 2.2
        aro = (np.abs(C.yy - cy) <= r) & (C.xx >= xb) & (C.xx <= xb + 6)
        C.pieza(aro, C.color(C.I_cil_h(cy, r, spec=0.7, brillo=22), HIERRO), perfil=HIERRO[9])
        for y in (cy - r * 0.62, cy - r * 0.05, cy + r * 0.55):            # remaches: cúpulas con luz y sombra propias
            rm = C.elipse(xb + 3, y, 2.1, 2.1)
            C.pieza(rm, C.color(C.I_esfera(xb + 3, y, 2.1, 2.1, spec=0.8), HIERRO, dither=0), perfil=HIERRO[8])
    # óxido: manchas que nacen en las juntas y escurren hacia abajo
    vis_tubo = (C.dueno >= 0)
    for xb in (40, 68, 96):
        for _ in range(3):
            x = xb + rnd.randint(0, 3); y0 = cy + rnd.randint(-6, 10); L = rnd.randint(6, 16)
            for k in range(L):
                y = y0 + k
                if 0 <= y < C.h and m[y, x] and not (C.dueno[y, x] >= 1 and False):
                    C.rgb[y, x] = rgb(OXIDO[min(3, k * 4 // L)])
                    if k < L // 2 and m[y, x + 1]: C.rgb[y, x + 1] = rgb(OXIDO[min(3, 1 + k * 4 // L)])
    # arañazos claros en la parte alta
    for x0, y0, x1, y1 in [(46, 44, 54, 42), (72, 47, 80, 46), (50, 66, 55, 69)]:
        C.trazo([(x0, y0), (x1, y1)], HIERRO[1], solo=m)
    # hollín en la boca
    holl = m & (C.xx < 34)
    C.oscurece(holl & ((C.xx + C.yy) % 2 == 0), 0.82); C.oscurece(holl & (C.xx < 27), 0.85)
    # la boca: el tubo gira un poco hacia ti. Reborde grueso con forma de rosco y el ánima negra
    bx, by = 20, cy
    ext = C.elipse(bx, by, 10, 26); inte = C.elipse(bx - 1, by, 6, 19)
    ang = np.arctan2((C.yy - by) / 26, (C.xx - bx) / 10)
    nx, ny = np.cos(ang), np.sin(ang)                                      # normal del rosco: hacia fuera del anillo
    dist = np.sqrt(((C.xx - bx) / 10) ** 2 + ((C.yy - by) / 26) ** 2)
    curv = np.clip((dist - 0.62) / 0.38, 0, 1) * 2 - 1                     # de dentro (-1) a fuera (+1) del reborde
    Iros = C._I(nx * curv * 0.9 - 0.25, ny * curv * 0.9, np.sqrt(np.clip(1 - curv * curv * 0.8, 0, 1)), spec=0.7, brillo=16)
    C.pieza(ext, C.color(Iros, HIERRO), perfil=HIERRO[9])
    # ánima: oscuridad que se hace más profunda hacia dentro, con estrías
    d_in = np.sqrt(((C.xx - (bx - 1)) / 6) ** 2 + ((C.yy - by) / 19) ** 2)
    anima = np.where(d_in < 0.55, "#07060c", np.where(d_in < 0.8, "#0f0e18", "#1c1b28"))
    col = np.zeros((C.h, C.w, 3), np.uint8)
    for c in ("#07060c", "#0f0e18", "#1c1b28"): col[anima == c] = rgb(c)
    C.pieza(inte, col)
    for y in range(by - 15, by + 16, 5): C.px([(bx + 2, y), (bx + 3, y + 1)], "#2a2938")
    C.trazo([(bx + 4, by + 6), (bx + 3, by + 13), (bx + 1, by + 17)], "#4a4c62")   # luz rebotada en el borde interior
    # la bala asomando dentro
    bala = C.elipse(bx - 1, by + 5, 4.6, 6.5) & inte
    C.pieza(bala, C.color(C.I_esfera(bx - 2, by + 4, 4.6, 6.5, spec=0.6), tonos(["#8a88a8", "#4a4866", "#24223a", "#0c0a18"], 6), dither=0.1))
    # el ojo: una cuenca remachada en la culata, con lente ámbar, pupila y un párpado de chapa caído
    ex, ey = 98, 50
    cuenca = C.elipse(ex, ey, 9, 8.4)
    C.pieza(cuenca, C.color(C.I_esfera(ex, ey, 9, 8.4, spec=0.6) * 0.95, HIERRO), perfil=HIERRO[9])
    hueco = C.elipse(ex, ey + 0.5, 6.4, 6)
    C.pieza(hueco, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#120a08"), np.uint8))
    lente = C.elipse(ex - 0.5, ey + 1, 5.2, 4.9)
    dl = np.sqrt(((C.xx - ex + 0.5) / 5.2) ** 2 + ((C.yy - ey - 1) / 4.9) ** 2)
    col = np.zeros((C.h, C.w, 3), np.uint8)
    col[...] = rgb("#ffcf5a"); col[dl > 0.35] = rgb("#ff9a2a"); col[dl > 0.7] = rgb("#c8501a"); col[dl > 0.9] = rgb("#7a2810")
    C.pieza(lente, col)
    pupila = C.elipse(ex - 1, ey + 1.5, 1.3, 3.4)
    C.pieza(pupila, np.zeros((C.h, C.w, 3), np.uint8) + np.array(rgb("#1a0806"), np.uint8))
    C.px([(ex - 3, ey - 1), (ex - 2, ey - 2)], "#fffbe8")                  # brillo de la lente
    parpado = C.poly([(ex - 10, ey - 3), (ex + 9, ey - 8), (ex + 10, ey - 4), (ex - 9, ey + 1)])
    C.pieza(parpado, C.color(C._I(np.zeros_like(C.xx) - 0.2, np.zeros_like(C.xx) - 0.5, np.ones_like(C.xx), spec=0.6) * np.ones_like(C.xx), HIERRO), perfil=HIERRO[9])
    C.trazo([(ex - 9, ey), (ex + 9, ey - 5)], HIERRO[0], solo=parpado)
    for x, y in ((ex - 6, ey - 2), (ex + 6, ey - 6)):
        C.pieza(C.elipse(x, y, 1.4, 1.4), C.color(C.I_esfera(x, y, 1.4, 1.4, spec=0.8), HIERRO, dither=0))
    # oído de la mecha con su pieza, y la mecha trenzada con chispa
    C.pieza(C.elipse(104, 32, 4, 2.4), C.color(C.I_esfera(104, 32, 4, 2.4, spec=0.5), HIERRO), perfil=HIERRO[9])
    for k, (x, y) in enumerate([(104, 30), (105, 27), (107, 24), (109, 21), (108, 18)]):
        C.px([(x, y)], "#6a4222" if k % 2 else "#a07040"); C.px([(x + 1, y)], "#4a2c16")
    for x, y, c in [(108, 16, "#fffbe0"), (107, 15, "#ffe27a"), (109, 15, "#ffe27a"), (108, 14, "#ffb43c"), (105, 12, "#f2701f"), (112, 13, "#ffb43c"), (110, 9, "#cc3a1a"), (106, 15, "#ffb43c")]:
        C.px([(x, y)], c)
    # pila de balas
    for x, y, r in [(112, 104, 4.4), (121, 104, 4.4), (116.5, 97, 4.4)]:
        C.pieza(C.elipse(x, y, r, r), C.color(C.I_esfera(x, y, r, r, spec=0.6), tonos(["#8a88a8", "#4a4866", "#24223a", "#0c0a18"], 6), dither=0.1), perfil="#0c0a18")
    # humo del último disparo
    for x, y, c in [(4, 44, "#6c6684"), (6, 40, "#8a84a0"), (3, 36, "#6c6684"), (8, 34, "#4c4766"), (5, 31, "#6c6684")]: C.px([(x, y)], c)
    return C


# ---------------------------------------------------------------- tortuga de brasas (128x92)
BAS = tonos(["#9a8a8a", "#6a5a5e", "#4a3e44", "#30282e", "#1c161c", "#0e0a10"], 9)
PIEL = tonos(["#8a7a6e", "#66584e", "#4a3e38", "#322a26", "#1e1816"], 8)
PICO = tonos(["#d8c4a0", "#b09870", "#86704e", "#5a4a34", "#36281c"], 6)


def escamas(C, m, cx, cy, paso, ramp, rnd, f=1.0):
    """Escamas redondeadas en filas, cada una con su luz y su sombra."""
    col = np.zeros((C.h, C.w, 3), np.uint8)
    I = np.zeros((C.h, C.w))
    for j, y in enumerate(np.arange(cy - 40, cy + 40, paso * 0.8)):
        off = (j % 2) * paso / 2
        for x in np.arange(cx - 40 + off, cx + 40, paso):
            e = C.elipse(x, y, paso * 0.62, paso * 0.5) & m
            if e.any(): I[e] = C.I_esfera(x, y, paso * 0.62, paso * 0.5)[e]
    I = I * 0.45 + C.I_borde(m) * 0.65
    return C.color(np.clip(I * f, 0, 1), ramp, dither=0.25)


def tortuga():
    C = Comp(128, 92); rnd = random.Random(109)
    # patas traseras, asomando por detrás de la concha
    for (x, f) in ((96, 0.72), (78, 0.8)):
        pm = C.capsula((x, 66), (x + 2, 82), 7, 6.2)
        C.pieza(pm, escamas(C, pm, x, 74, 4.2, PIEL, rnd, f), perfil=PIEL[7])
        for dx in (-4, 0, 4): C.px([(x + 2 + dx, 87), (x + 2 + dx, 88)], PICO[2])
    # patas delanteras: columnas de escamas grandes que salen de debajo del borde, con uñas
    for x in (34, 56):
        pm = C.capsula((x, 62), (x - 1, 84), 7.4, 6.8)
        C.pieza(pm, escamas(C, pm, x, 77, 4.4, PIEL, rnd), perfil=PIEL[7])
        for dx in (-5, 0, 5):
            u = C.capsula((x - 1 + dx, 86), (x - 2 + dx * 1.2, 89), 1.6, 1)
            C.pieza(u, C.color(C.I_borde(u, spec=0.4), PICO, dither=0), perfil=PICO[5])
    # cuello saliendo de la concha, con pliegues de piel
    cuello = C.capsula((40, 58), (22, 52), 9, 7)
    I = C.I_cil((40, 58), (22, 52), 9)
    col = C.color(I, PIEL)
    C.pieza(cuello, col, perfil=PIEL[7])
    for k in range(4):                                                     # pliegues en arco
        x0 = 26 + k * 4
        pts = [(x0 + 2, 45 + k), (x0, 52), (x0 + 2, 59 - k)]
        C.trazo(pts, PIEL[6], solo=cuello); C.trazo([(x + 1, y) for x, y in pts], PIEL[1], solo=cuello)
    # cabeza: cráneo redondeado, pico de cuerno y ojo bajo una escama gruesa
    cab = C.elipse(16, 48, 12, 9.5, rot=-0.15)
    C.pieza(cab, C.color(C.I_esfera(14, 46, 12, 9.5, spec=0.15), PIEL), perfil=PIEL[7])
    for (x, y, r) in [(14, 41, 2.4), (19, 40, 2.2), (10, 44, 2), (22, 45, 2)]:   # escamas grandes del cráneo
        e = C.elipse(x, y, r * 1.3, r) & cab
        C.pieza(e, C.color(C.I_esfera(x, y, r * 1.3, r), PIEL, dither=0.1), perfil=PIEL[6])
    pico = C.poly([(2, 50), (6, 45), (12, 47), (13, 53), (8, 58), (3, 56)])
    C.pieza(pico, C.color(C.I_borde(pico, spec=0.3), PICO), perfil=PICO[5])
    C.trazo([(4, 53), (8, 53), (12, 52)], PICO[5]); C.px([(5, 48)], "#1e1816")
    # ojo: cuenca oscura, iris de brasa con pupila redonda, brillo, y párpados de escama
    ex, ey = 17, 46
    C.pieza(C.elipse(ex, ey, 4.4, 3.8), np.zeros((92, 128, 3), np.uint8) + np.array(rgb("#120a08"), np.uint8))
    di = np.sqrt(((C.xx - ex) / 3.3) ** 2 + ((C.yy - ey - 0.3) / 3) ** 2)
    col = np.zeros((92, 128, 3), np.uint8); col[...] = rgb("#ffd25a"); col[di > 0.45] = rgb("#ff9a2a"); col[di > 0.8] = rgb("#b84010")
    C.pieza(C.elipse(ex, ey + 0.3, 3.3, 3), col)
    C.pieza(C.elipse(ex - 0.3, ey + 0.5, 1.3, 1.5), np.zeros((92, 128, 3), np.uint8) + np.array(rgb("#140604"), np.uint8))
    C.px([(ex - 2, ey - 1)], "#fffbe8")
    sup = C.poly([(ex - 6, ey - 2), (ex - 1, ey - 5.5), (ex + 5, ey - 4), (ex + 5, ey - 2), (ex - 1, ey - 3), (ex - 5, ey)])
    C.pieza(sup, C.color(C.I_borde(sup, spec=0.3), PIEL), perfil=PIEL[7])
    C.trazo([(ex - 3, ey + 4), (ex + 3, ey + 4)], PIEL[6])
    # la concha: domo de placas de basalto separadas por grietas de brasa
    cx, cy_, rx, ry = 66, 52, 46, 36
    concha = C.elipse(cx, cy_, rx, ry) & (C.yy < 74)
    I = C.I_esfera(cx - 4, cy_ + 6, rx + 2, ry + 6, spec=0.25)
    # placas: celdas de Voronoi sobre el domo; cada placa algo abombada
    semillas = [(44, 40), (62, 30), (82, 34), (98, 46), (52, 56), (72, 52), (90, 62), (34, 60), (66, 70), (108, 64)]
    S = np.array(semillas, float)
    d = np.sqrt((C.xx[..., None] - S[:, 0]) ** 2 + (C.yy[..., None] - S[:, 1]) ** 2)
    ds = np.sort(d, axis=2); cel = np.argmin(d, axis=2)
    junta = (ds[..., 1] - ds[..., 0]) < 1.6
    abomb = np.clip((ds[..., 1] - ds[..., 0]) / 9, 0, 1)
    I = np.clip(I * (0.72 + 0.32 * abomb), 0, 1)
    col = C.color(I, BAS, dither=0.4)
    C.pieza(concha, col, perfil=BAS[8])
    # textura de roca volcánica: poros oscuros y motas claras, solo dentro de las placas
    placas = concha & ~junta
    ys, xs = np.where(placas)
    for _ in range(160):
        k = rnd.randrange(len(xs)); x, y = xs[k], ys[k]
        C.rgb[y, x] = rgb(rnd.choice([BAS[7], BAS[8], BAS[6], BAS[1]]))
    # el borde superior de cada placa, más claro: se leen como piezas en relieve
    arista = placas & ndimage.binary_dilation(junta & concha) & (np.roll(junta, 2, 0))
    C.rgb[arista] = rgb(BAS[1])
    # grietas: brasa con núcleo amarillo y resplandor en la roca de alrededor
    br = junta & concha & ~C.elipse(cx, cy_, rx - 1, ry - 1).__invert__()
    glow = ndimage.distance_transform_edt(~br)
    halo = concha & (glow < 5) & ~br
    f = np.clip(1 - glow / 5, 0, 1)[halo] * 0.5
    C.rgb[halo] = (C.rgb[halo] * (1 - f[:, None]) + np.array(rgb("#c8401a")) * f[:, None]).astype(np.uint8)
    C.rgb[br] = rgb("#f2701f")
    nuc = br & ndimage.binary_erosion(br | ~concha)
    C.rgb[ndimage.binary_erosion(br, iterations=1) | (br & (((C.xx + C.yy) % 3) == 0))] = rgb("#ffb43c")
    # borde de la concha: una banda algo más oscura con las juntas de las placas marginales
    banda = concha & (C.yy > 67)
    C.oscurece(banda, 0.8)
    for x in range(26, 112, 9):
        C.trazo([(x, 68), (x - 1, 73)], BAS[8], solo=concha)
    # ascuas y humo que suben de las grietas
    for x, y, c in [(60, 14, "#ffb43c"), (76, 8, "#f2701f"), (52, 6, "#cc3a1a"), (88, 14, "#ffe27a"), (70, 3, "#ffb43c")]:
        C.px([(x, y)], c)
    for x, y in [(66, 18), (67, 15), (66, 12), (82, 18), (83, 15)]: C.px([(x, y)], "#4a3e44")
    return C


# ---------------------------------------------------------------- cíclope pastor (112x128)
PIELH = tonos(["#f4c8a0", "#d89c76", "#b47458", "#8a5040", "#5a3028", "#36181a"], 10)
PELAJE = tonos(["#d8b080", "#a8804e", "#7c5a34", "#563c22", "#342414"], 8)
MADERA = tonos(["#e4b474", "#b47c40", "#8e5c2c", "#6a421e", "#3a2410"], 7)
CUERO = tonos(["#a0704a", "#7a5034", "#56361e", "#341e10"], 6)


def miembro(C, segs, ramp, f=1.0, spec=0.15):
    """Un brazo o una pierna de una pieza: varios tramos unidos, sin costuras entre ellos."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    for a, b, r0, r1 in segs:
        mm = C.capsula(a, b, r0, r1); Ii = C.I_cil(a, b, max(r0, r1), spec=spec)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; I[mm & m] = np.maximum(I[mm & m], Ii[mm & m]); m |= mm
    return m, C.color(np.clip(I * f, 0, 1), ramp)


def union_I(C, partes, spec=0.12, mezcla=0.4):
    """Varias masas redondas (músculos, mejillas…) unidas en una sola forma: cada píxel toma la luz de la masa que más sobresale."""
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); best = np.full((C.h, C.w), -9.0)
    for (cx, cy, rx, ry) in partes:
        e = C.elipse(cx, cy, rx, ry)
        z = 1 - ((C.xx - cx) / rx) ** 2 - ((C.yy - cy) / ry) ** 2                # cuánto sobresale
        Ii = C.I_esfera(cx, cy, rx, ry, spec=spec)
        upd = e & (z > best); I[upd] = Ii[upd]; best[upd] = z[upd]; m |= e
    # las masas se insinúan sobre el volumen del conjunto, sin parecer globos
    return m, np.clip(I * mezcla + C.I_borde(m, spec=spec) * (1 - mezcla) * 1.05, 0, 1)


def mechon(C, x, y, ang, largo, ancho, ramp, perfil, solo=None):
    """Un mechón de pelaje: gota alargada con su luz arriba y su sombra abajo, y una hebra clara dentro."""
    tip = (x + math.cos(ang) * largo, y + math.sin(ang) * largo)
    m = C.capsula((x, y), tip, ancho, 0.6)
    if solo is not None: m &= solo
    if not m.any(): return
    C.pieza(m, C.color(C.I_cil((x, y), tip, ancho, spec=0.25), ramp, dither=0.2), perfil=perfil)
    C.trazo([(x - 0.5, y), (x + math.cos(ang) * largo * 0.6 - 0.5, y + math.sin(ang) * largo * 0.6)], ramp[1], solo=m)


def dedos(C, base, puntas, r, ramp, perfil, una="#e8c8b0"):
    for (a, b) in zip(base, puntas):
        C.pieza(C.capsula(a, b, r, r * 0.85), C.color(C.I_cil(a, b, r, spec=0.2), ramp), perfil=perfil)
        C.px([b], una)


def ciclope(agarre=None):
    """agarre: función que dibuja lo que sujeta la mano derecha en vez del cayado (variantes); se llama
    después de la palma y antes de los dedos, para que los dedos se cierren por encima."""
    C = Comp(112, 128); rnd = random.Random(103)
    PH, PF = PIELH, PIELH[9]
    # ---- pelo greñudo por detrás de la cabeza: mechones
    for k in range(26):
        a = -math.pi / 2 + (k / 25 - 0.5) * 2.6
        x0, y0 = 56 + math.cos(a) * 17, 20 + math.sin(a) * 15
        mechon(C, x0, y0, a + math.pi * 0.1 * (1 if k % 2 else -1), 6 + (k % 3) * 2, 3, PELAJE[2:], PELAJE[7])
    # ---- piernas: muslo, rodilla, gemelo y espinilla
    for x, f in ((44, 0.9), (68, 1.0)):
        m, I = union_I(C, [(x, 92, 9.5, 11), (x - 0.5, 104, 6.8, 5), (x + 0.6, 110, 7, 6.5), (x, 116, 5.4, 4.6)])
        C.pieza(m, C.color(np.clip(I * f, 0, 1), PH), perfil=PF)
        C.trazo([(x - 4, 103), (x - 2, 105), (x + 2, 105), (x + 4, 103)], PH[7], solo=m)          # pliegue de la rodilla
        C.trazo([(x - 3, 108), (x - 3, 116)], PH[2], solo=m)                                    # luz en la espinilla
        for k in range(5): C.px([(x - 5 + rnd.randint(0, 9), 92 + rnd.randint(0, 22))], PH[6])  # vello
    # ---- pies con sandalias: suela con grosor, cinco dedos con uña, tiras cruzadas y una vuelta al tobillo
    for x, f in ((44, 0.9), (68, 1.0)):
        suela = C.elipse(x, 124.5, 10, 2.8)
        C.pieza(suela, C.color(C.I_esfera(x, 123, 10, 2.8) * 0.8, CUERO), perfil=CUERO[5])
        C.trazo([(x - 9, 125), (x + 9, 125)], CUERO[0], solo=suela)
        pie = C.elipse(x, 121.5, 8.6, 3.8)
        C.pieza(pie, C.color(C.I_esfera(x - 1, 120.5, 8.6, 3.8, spec=0.1) * f, PH), perfil=PF)
        for k, dx in enumerate((-6.5, -3.4, -0.6, 2.2, 5)):                                    # dedos de los pies
            e = C.elipse(x + dx, 123.6, 1.6 if k else 2, 1.5)
            C.pieza(e, C.color(C.I_esfera(x + dx - 0.4, 123, 1.6 if k else 2, 1.5) * f, PH, dither=0), perfil=PF)
            C.px([(x + dx, 123)], "#f0d8c4")
        for a, b in [((x - 7, 118), (x + 6, 122)), ((x + 7, 118), (x - 6, 122))]:              # tiras cruzadas
            t = C.capsula(a, b, 1.1)
            C.pieza(t, C.color(C.I_cil(a, b, 1.1, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
        an = C.capsula((x - 6, 116), (x + 6, 116.6), 1.1)
        C.pieza(an, C.color(C.I_cil((x - 6, 116), (x + 6, 116.6), 1.1, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
        C.px([(x + 6, 117), (x + 7, 118), (x + 7, 119)], CUERO[1])                              # cabos del nudo
    # ---- brazos: bíceps, pliegue del codo y antebrazo que se estrecha hasta la muñeca
    for pts, f in ([(25, 56, 7, 10), (20, 70, 5.6, 5), (18, 79, 5.8, 7), (16, 87, 4.4, 3.6)], 0.92), ([(87, 55, 7, 9), (91, 65, 5.4, 4.6), (93, 70, 5.4, 5), (95, 75, 4.2, 3.4)], 1.0):
        m, I = union_I(C, [tuple(p) for p in pts])
        C.pieza(m, C.color(np.clip(I * f, 0, 1), PH), perfil=PF)
        x1, y1 = pts[1][0], pts[1][1]
        C.trazo([(x1 - 3, y1), (x1 + 2, y1 + 1)], PH[7], solo=m)
        for k in range(4): C.px([(pts[2][0] - 3 + rnd.randint(0, 6), pts[2][1] - 4 + rnd.randint(0, 8))], PH[6])
    # ---- torso: pectorales, deltoides, trapecios, barriga; cada masa con su volumen
    tor_m, tor_I = union_I(C, [(44, 54, 15, 10.5), (68, 54, 15, 10.5), (56, 74, 24, 19), (30, 48, 8, 7.5), (82, 48, 8, 7.5),
                               (56, 44, 18, 7), (56, 88, 22, 10)])
    C.pieza(tor_m, C.color(np.clip(tor_I, 0, 1), PH), perfil=PF)
    C.trazo([(32, 60), (40, 64), (50, 63), (55, 60)], PH[7], solo=tor_m)                       # borde bajo del pectoral
    C.trazo([(80, 60), (72, 64), (62, 63), (57, 60)], PH[7], solo=tor_m)
    C.trazo([(56, 50), (56, 62)], PH[6], solo=tor_m)                                            # esternón
    C.trazo([(36, 47), (40, 45)], PH[1], solo=tor_m); C.trazo([(62, 46), (68, 45)], PH[1], solo=tor_m)   # luz en clavículas
    for y in (68, 71): C.trazo([(38, y), (42, y + 1)], PH[6], solo=tor_m)                       # costillas
    for k in range(26):                                                                           # vello del pecho
        x, y = 56 + rnd.gauss(0, 5), 56 + rnd.gauss(0, 4)
        if tor_m[int(y), int(x)]: C.px([(x, y), (x + 1, y + 1)], rnd.choice([PELAJE[3], PELAJE[4]]))
    # ---- túnica de pelaje cruzada: banda del hombro y falda, toda de mechones
    banda = C.capsula((86, 46), (40, 82), 8)
    falda = C.poly([(30, 80), (82, 80), (86, 104), (30, 104)])
    tun = (banda | falda) & ~C.elipse(30, 46, 6, 6)
    C.pieza(tun, C.color(C.I_borde(tun) * 0.7, PELAJE[2:], dither=0.4), perfil=PELAJE[7])        # fondo oscuro entre mechones
    for y in np.arange(106, 44, -3.2):                                                            # de abajo arriba: los de arriba tapan
        for x in np.arange(28, 90, 4.2):
            xx, yy = x + rnd.uniform(-1.4, 1.4) + (1.6 if int(y) % 2 else 0), y + rnd.uniform(-1, 1)
            if tun[min(127, int(yy + 3)), min(111, int(xx))] or (yy > 100 and falda[100, min(111, int(xx))]):
                mechon(C, xx, yy, math.pi / 2 + rnd.uniform(-0.35, 0.35), rnd.uniform(4.5, 7), rnd.uniform(2, 2.6), PELAJE, PELAJE[7])
    # ---- cinturón de cuero: banda curvada con grosor, puntadas, hebilla de bronce, cabo colgando y una bolsita
    cy_b = lambda x: 80 + 0.004 * (x - 56) ** 2
    cint = (np.abs(C.yy - cy_b(C.xx)) <= 3) & (C.xx >= 29) & (C.xx <= 83)
    t = np.clip((C.yy - cy_b(C.xx)) / 3, -1, 1)
    Ic = C._I(np.zeros_like(t), t, np.sqrt(1 - t * t), spec=0.35)
    C.pieza(cint, C.color(Ic, CUERO), perfil=CUERO[5])
    for x in range(31, 82, 2):
        C.px([(x, cy_b(x) - 2)], CUERO[0]); C.px([(x + 1, cy_b(x) + 2)], CUERO[0])
    BRONCE = tonos(["#fff0b8", "#e0b860", "#b08030", "#6a4a18", "#3a2408"], 7)
    marco = C.poly([(51, 76), (61, 76), (61, 84), (51, 84)]) & ~C.poly([(53.5, 78), (58.5, 78), (58.5, 82), (53.5, 82)])
    C.pieza(marco, C.color(C.I_borde(marco, spec=0.6), BRONCE, dither=0), perfil=BRONCE[6])
    C.pieza(C.poly([(53.5, 79.4), (58.5, 79.4), (58.5, 80.6), (53.5, 80.6)]), C.color(C.I_borde(C.poly([(53.5, 79.4), (58.5, 79.4), (58.5, 80.6), (53.5, 80.6)]), spec=0.5), BRONCE, dither=0))
    cabo = C.poly([(59, 82), (63, 82), (62.5, 92), (60.5, 93.5), (59, 92)])
    C.pieza(cabo, C.color(C.I_borde(cabo, spec=0.3), CUERO), perfil=CUERO[5])
    for y in (85, 88): C.px([(61, y)], CUERO[5])
    bolsa = C.elipse(36, 90, 5.4, 6)
    C.pieza(bolsa, C.color(C.I_esfera(35, 89, 5.4, 6, spec=0.25), CUERO), perfil=CUERO[5])
    solapa = C.poly([(31, 85), (41, 85), (40, 89), (36, 91), (32, 89)])
    C.pieza(solapa, C.color(C.I_borde(solapa, spec=0.3), CUERO), perfil=CUERO[5])
    C.trazo([(36, 83), (36, 85)], CUERO[4]); C.px([(36, 90)], BRONCE[1])
    # ---- manos. La que cuelga: palma, cuatro dedos algo doblados, pulgar, nudillos y uñas
    palma = C.elipse(16, 91, 5.2, 4.6)
    C.pieza(palma, C.color(C.I_esfera(15, 90, 5.2, 4.6), PH), perfil=PF)
    dedos(C, [(12.5, 93), (15, 94), (17.5, 94), (20, 93)], [(12, 99), (14.6, 100.5), (17.6, 100.5), (20.4, 98.5)], 1.6, PH, PF)
    C.pieza(C.capsula((20.5, 89), (23, 94), 1.9), C.color(C.I_cil((20.5, 89), (23, 94), 1.9, spec=0.2), PH), perfil=PF)
    C.px([(23, 94)], "#e8c8b0")
    for x in (13, 15, 18, 20): C.px([(x, 93)], PH[1])
    # la otra agarra el cayado: palma, el palo por delante, los dedos cerrados por encima
    C.pieza(C.elipse(95, 78, 6, 6.4), C.color(C.I_esfera(94, 77, 6, 6.4), PH), perfil=PF)
    if agarre is not None: agarre(C)
    else:
        for a, b in [((97, 126), (97, 26)), ((97, 26), (100, 14)), ((100, 14), (106, 10)), ((106, 10), (110, 15))]:
            C.pieza(C.capsula(a, b, 2.4), C.color(C.I_cil(a, b, 2.4, spec=0.3), MADERA), perfil=MADERA[6])
        for y in range(30, 124, 5): C.px([(96 + (y // 5) % 2, y), (96 + (y // 5) % 2, y + 1)], MADERA[4])   # veta
        for y in (50, 104):
            C.pieza(C.elipse(97, y, 3.2, 1.6), C.color(C.I_esfera(97, y - 0.5, 3.2, 1.6, spec=0.3), MADERA, dither=0), perfil=MADERA[6])
        for a, b in [((97, 24), (99.5, 17)), ((99.5, 17), (104, 12))]:                                 # tira de cuero en el gancho
            for k in range(4):
                t0 = k / 4; p = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
                C.pieza(C.elipse(p[0], p[1], 2.8, 1.2, rot=0.4), C.color(C.I_esfera(p[0], p[1] - 0.4, 2.8, 1.2, spec=0.3), CUERO, dither=0), perfil=CUERO[5])
    for y in (73.5, 76.5, 79.5, 82.5):
        a, b = (91.5, y), (100.5, y + 0.6)
        C.pieza(C.capsula(a, b, 1.7), C.color(C.I_cil(a, b, 1.7, spec=0.15), PH), perfil=PF)
        C.px([(100, round(y) - 1)], PH[1])                                                       # nudillo
    C.pieza(C.capsula((92, 72), (99, 71), 1.9), C.color(C.I_cil((92, 72), (99, 71), 1.9, spec=0.15), PH), perfil=PF)
    C.px([(99, 71)], "#e8c8b0")
    # ---- cuello con sus tendones
    cu = C.capsula((56, 42), (56, 32), 11.5)
    C.pieza(cu, C.color(C.I_cil((56, 42), (56, 32), 11.5), PH), perfil=PF)
    C.trazo([(48, 34), (52, 44)], PH[6], solo=cu); C.trazo([(64, 34), (60, 44)], PH[6], solo=cu)
    C.trazo([(55, 39), (57, 39)], PH[5], solo=cu)                                                 # nuez
    # ---- orejas: hélice, concha en sombra y lóbulo
    for x, d in ((36.5, -1), (75.5, 1)):
        o = C.elipse(x, 24, 3.8, 6)
        C.pieza(o, C.color(C.I_esfera(x - 0.6, 23, 3.8, 6), PH), perfil=PF)
        C.pieza(C.elipse(x + d * 0.4, 24, 1.8, 3.6) & o, C.color(C.I_esfera(x, 25, 1.8, 3.6) * 0.55, PH, dither=0))
        C.trazo([(x - d * 2.6, 20), (x - d * 3, 24), (x - d * 2.4, 28)], PH[1], solo=o)
        C.px([(x, 29.5)], PH[3])
    # ---- cabeza: cráneo, frente baja, pómulos, mandíbula ancha y mentón; cada masa con su luz
    cab_m, cab_I = union_I(C, [(56, 18, 18, 16), (46, 30, 6.5, 5), (66, 30, 6.5, 5), (56, 36, 15.5, 9), (56, 42, 8, 4)], spec=0.1)
    C.pieza(cab_m, C.color(np.clip(cab_I, 0, 1), PH), perfil=PF)
    for x0 in (44, 68):                                                                           # brillo en el pómulo
        C.px([(x0 - 1, 27), (x0, 27)], PH[1])
    C.trazo([(47, 33), (50, 37), (51, 40)], PH[6], solo=cab_m); C.trazo([(65, 33), (62, 37), (61, 40)], PH[6], solo=cab_m)   # surcos de la cara
    C.px([(56, 45)], PH[6])                                                                       # hoyuelo del mentón
    # ---- el ojo, hundido bajo una ceja de hueso
    ex, ey = 56, 20
    C.oscurece(C.elipse(ex, ey + 1, 11, 7.5) & cab_m, 0.72)
    globo = C.elipse(ex, ey + 1, 8, 5.4)
    C.pieza(globo, C.color(C.I_esfera(ex - 1, ey, 8, 5.4, spec=0.5, brillo=20), tonos(["#fff4e8", "#e4d2c4", "#c0a49a", "#8a6a66"], 6), dither=0.15))
    for pts in [[(49, 20), (51, 21)], [(62, 22), (60, 21)]]: C.trazo(pts, "#b85060", solo=globo)
    di = np.sqrt(((C.xx - ex - 0.5) / 3.8) ** 2 + ((C.yy - ey - 1.4) / 3.8) ** 2)
    col = np.zeros((128, 112, 3), np.uint8)
    col[...] = rgb("#d8b050"); col[di > 0.4] = rgb("#b07a24"); col[di > 0.78] = rgb("#6a4010")
    C.pieza(C.elipse(ex + 0.5, ey + 1.4, 3.8, 3.8) & globo, col)
    C.pieza(C.elipse(ex + 0.5, ey + 1.6, 1.5, 1.8) & globo, np.zeros((128, 112, 3), np.uint8) + np.array(rgb("#0c0806"), np.uint8))
    C.px([(ex - 1, ey), (ex - 2, ey)], "#ffffff")
    psup = C.poly([(47, 19), (52, 14.5), (60, 14.5), (65, 19), (60, 17.5), (52, 17.5)])
    C.pieza(psup, C.color(C.I_borde(psup), PH), perfil=PF)
    pinf = C.poly([(48, 23), (53, 26), (59, 26), (64, 23), (59, 24.6), (53, 24.6)])
    C.pieza(pinf, C.color(C.I_borde(pinf), PH), perfil=PH[8])
    ceja = C.poly([(41, 14), (49, 8.5), (56, 10), (63, 8.5), (71, 14), (69, 16), (62, 12.5), (56, 13), (50, 12.5), (43, 16)])
    C.pieza(ceja, C.color(C.I_borde(ceja, spec=0.15), PH), perfil=PF)
    for x in range(43, 70):                                                                       # pelo de la ceja, a mechones
        if (x * 7) % 3: C.px([(x, 11 + abs(x - 56) // 6 + (x % 2))], PELAJE[3 + x % 2])
    C.trazo([(51, 6), (56, 5.4), (61, 6)], PH[6], solo=cab_m)                                     # una arruga en la frente
    C.trazo([(51, 5), (61, 5)], PH[2], solo=cab_m)
    # ---- nariz: puente, bola, aletas y fosas
    puente = C.capsula((56, 27), (56, 31), 2.2)
    C.pieza(puente, C.color(C.I_cil((56, 27), (56, 31), 2.2, spec=0.3), PH), perfil=PF)
    for (x, y, rx, ry) in [(52, 33.4, 2.4, 2), (60, 33.4, 2.4, 2), (56, 32.6, 4.2, 3)]:
        e = C.elipse(x, y, rx, ry)
        C.pieza(e, C.color(C.I_esfera(x - 0.5, y - 0.6, rx, ry, spec=0.35), PH, dither=0.1), perfil=PF)
    C.px([(53, 34), (54, 34.6), (58, 34.6), (59, 34)], PH[9])
    # ---- boca: labio de arriba en sombra, labio de abajo con brillo, comisuras, dos dientes de abajo asomando
    C.trazo([(47, 38.5), (50, 38), (53, 38.4), (56, 38), (59, 38.4), (62, 38), (65, 38.5)], PH[6])
    C.trazo([(48, 39.5), (64, 39.5)], "#3a1414")
    lab = C.elipse(56, 41, 7, 1.8)
    C.pieza(lab, C.color(C.I_esfera(55, 40.4, 7, 1.8, spec=0.4), tonos(["#e0a088", "#b87060", "#8a4a40", "#5a2a28"], 6), dither=0), perfil=PH[9])
    C.px([(46.5, 39), (65.5, 39)], PH[7])
    for x in (51, 61):
        d = C.poly([(x - 1, 40), (x + 1, 40), (x + 0.6, 37.4), (x - 0.4, 37.4)])
        C.pieza(d, C.color(C.I_borde(d, spec=0.5), tonos(["#fffaf0", "#e8dcc8", "#b8a890"], 4), dither=0), perfil="#5a4a3a")
    # ---- barba de varios días: más densa en la mandíbula, se aclara hacia los pómulos
    zona = cab_m & (C.yy > 31) & ~lab & ~C.elipse(56, 33, 6, 3.4)
    dens = np.clip((C.yy - 31) / 12, 0, 1) * 0.55
    ys, xs = np.where(zona)
    for x, y in zip(xs, ys):
        if rnd.random() < dens[y, x] and BAYER[y % 4, x % 4] < 0.7: C.px([(x, y)], rnd.choice([PELAJE[3], PELAJE[4], PH[6]]))
    return C


class CompLuz(Comp):
    """Comp con una capa que se pinta después de la tinta: rayos, lluvia, chispas o hilos de humo sueltos.
    No son piezas, así que no llevan contorno. Solo caen sobre el fondo y, si se pide, también sobre la tinta
    (para que un rayo nazca de la silueta sin una raya negra en medio)."""
    def __init__(self, w, h):
        super().__init__(w, h); self.luces = []

    def luz(self, pts, color, tinta=False):
        for x, y in pts: self.luces.append((int(round(x)), int(round(y)), color, tinta))

    def final(self, sombras=True):
        img = super().final(sombras)
        es_tinta = (img[..., 3] == 255) & np.all(img[..., :3] == np.array(INK, np.uint8), axis=2)
        libre = img[..., 3] == 0
        for x, y, col, t in self.luces:
            if 0 <= x < self.w and 0 <= y < self.h and (libre[y, x] or (t and es_tinta[y, x])):
                img[y, x, :3] = rgb(col); img[y, x, 3] = 255
        return img


HD2 = {"C28": canon, "B_TORTUGA": tortuga, "B_CICLOPE": ciclope}

if __name__ == "__main__":
    import sys
    for k in (sys.argv[1:] or list(HD2)):
        HD2[k]().png().save(rutas.sprite_hd(k))
