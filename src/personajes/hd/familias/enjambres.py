# Familia de los enjambres (128x104): una nube de bichos que vuelan juntos hacia la izquierda, alto, sin suelo.
# Que son muchos es la pista de su tipo (Explosión): bichos de muchos tamaños, cada uno en su postura (de perfil,
# de tres cuartos, de frente, de espaldas, girando), con el aleteo en fases distintas, solapados, y una nube de
# bichitos lejanos al fondo para que se lean muchos más.
# Cada bicho se monta en 3D (elipsoides, patas y alas con su profundidad) y se proyecta con su giro, alabeo y
# picado; así la misma anatomía sirve para todas las posturas. La anatomía es la de la luciérnaga de la familia:
# cabeza con ojos compuestos bajo el escudo naranja, antenas, palpos, tórax, élitros con su ribete, abdomen por
# segmentos con el farolillo en la punta, dos alas de membrana con nervios y seis patas de tres tramos.
#   C27        Luciérnagas de chispa: quitina violeta, escudo naranja, farolillo azul que alumbra y arcos entre ellas.
#   V_AVISPAS  La misma luciérnaga hecha mecanismo: reflejos dorados y sombras de bronce, placas de latón
#              remachadas, engranajes en el costado, farolillo de vidrio ámbar enjaulado, alas de lámina con
#              armazón remachado, patas de cilindros con pernos, antenas de alambre y aguijón de acero.
#   V_MOSCAS   La misma luciérnaga tiznada: sombras que viran a negro hollín, costras de hollín en el lomo,
#              farolillo apagado y lleno de ceniza, tiznones en las alas, humo que dejan detrás y copos de hollín.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb
from hd import tonos
from hd2 import Comp
from villanos_hd import curva

W, H = 128, 104
FONDO = "#2a2638"                                                         # hacia donde se apagan los de atrás

# (x, y, escala, giro°, alabeo, picado, aleteo°, patas)
# giro: 0 de perfil hacia la izquierda, 90 de frente, -90 de espaldas, 180 de perfil hacia la derecha.
# aleteo: ángulo de las alas sobre la horizontal (90 arriba, 0 extendidas, negativo bajando).
BICHOS = [
    (50, 52, 1.3, 14, -0.06, 0.1, 82, 1.0),         # el grande del centro, de tres cuartos, alas arriba
    (97, 33, 1.05, -30, 0.14, 0.2, -55, 0.9),       # arriba a la derecha, enseñando el lomo, alas abajo
    (24, 75, 1.0, 62, 0.06, 0.95, 8, 0.85),         # abajo a la izquierda, viniendo de frente, alas abiertas
    (99, 79, 0.9, -118, -0.1, 0.95, 10, 0.95),      # de espaldas, con el farolillo hacia nosotros
    (23, 32, 0.8, -4, 0.34, 0.1, 62, 1.1),          # bajando en picado
    (63, 91, 0.75, 165, -0.18, 0.12, 88, 1.0),      # dándose la vuelta, hacia la derecha
    (67, 15, 0.72, 34, -0.3, 0.15, -45, 0.9),       # subiendo
    (113, 52, 0.6, -48, 0.12, 0.25, 70, 1.0),
    (53, 20, 0.5, 20, 0.1, 0.15, -40, 1.0),
    (7, 52, 0.48, -20, -0.2, 0.2, 80, 1.0),
    (116, 11, 0.44, 40, 0.2, 0.55, 10, 1.0),
    (45, 90, 0.44, -60, 0.05, 0.55, 5, 1.0),
    (76, 48, 0.4, 175, 0.1, 0.15, 75, 1.0),
    (119, 96, 0.38, 10, -0.25, 0.15, -50, 1.0),
    (8, 93, 0.34, 30, 0.15, 0.15, 80, 1.0),
    (82, 6, 0.32, -10, 0.1, 0.15, 75, 1.0),
    (34, 40, 0.3, 50, -0.1, 0.5, 10, 1.0),
    (101, 101, 0.3, -30, 0.2, 0.15, -45, 1.0),
]
NUBE = (62, 52, 44, 30)                                                   # centro y radios de la nube del fondo

# ---------------------------------------------------------------- materiales
CHISPA = {
    "coraza": tonos(["#d4c8e4", "#9c8eb8", "#6e6290", "#4c4268", "#322a48", "#201a30", "#120e1c"], 10),
    "escudo": tonos(["#ffd0a0", "#f0a06a", "#d07444", "#a24e32", "#6e3026", "#401a1a"], 9),
    "cabeza": tonos(["#a898b8", "#76688c", "#524866", "#362e48", "#1e1828"], 8),
    "patas": tonos(["#b4a8c4", "#857898", "#5e5274", "#40385a", "#28223a", "#18141f"], 8),
    "ala": tonos(["#f4f8ff", "#d4deee", "#aab8d0", "#8492b0", "#5e6a8a"], 7),
    "vena": "#7a88a8",
    "ojo": tonos(["#ffffff", "#a8bce8", "#6e84c0", "#46588e", "#2a3462", "#161a36"], 9),
    "pupila": "#06060e",
    "luz": tonos(["#ffffff", "#e4f8ff", "#a8e4ff", "#62bcf0", "#3486d0", "#1e528e", "#14304e"], 10),
    "ribete": tonos(["#f4e8c0", "#d8c89a", "#b4a478", "#8a7a5c", "#5e5242"], 7),
}
LATON = {
    "coraza": tonos(["#f2dca0", "#b49cb0", "#7c6690", "#56446a", "#3e2c46", "#2a1a26", "#160c10"], 10),
    "escudo": tonos(["#ffe4ac", "#f0a868", "#d07444", "#a24e32", "#6a3020", "#3a1a10"], 9),
    "cabeza": tonos(["#a8928a", "#6e5a6a", "#48384e", "#2e2232", "#1a1018"], 7),
    "laton": tonos(["#fffbe6", "#f4d27a", "#d8a646", "#ae7a2a", "#7e521a", "#50320e", "#2c1a06"], 10),
    "acero": tonos(["#ffffff", "#c8ceda", "#8e94a8", "#5e6478", "#3a3e4e", "#20222c"], 8),
    "patas": tonos(["#fffbe6", "#f4d27a", "#d8a646", "#ae7a2a", "#7e521a", "#50320e", "#2c1a06"], 9),
    "ala": tonos(["#fffaf0", "#f4ead0", "#dccca8", "#b8a684", "#8a7a60"], 7),
    "vena": "#9a6a24",
    "ojo": tonos(["#ffe0d8", "#ff8070", "#d83040", "#8e1426", "#4a0a16", "#24040a"], 8),
    "pupila": "#24040a",
    "vidrio": tonos(["#fffbe0", "#ffe8a0", "#ffc860", "#e89a34", "#b0641c", "#6e3810"], 9),
    "ribete": tonos(["#fffbe6", "#f4d27a", "#d8a646", "#ae7a2a", "#7e521a", "#50320e"], 8),
}
HOLLIN = {
    "coraza": tonos(["#ac9fba", "#7c7094", "#564c6c", "#363044", "#201d26", "#121114", "#09080a"], 10),
    "escudo": tonos(["#e8b490", "#cc8458", "#9a5a36", "#5e3828", "#30201c", "#16100f"], 9),
    "cabeza": tonos(["#7a7084", "#4e4658", "#302c38", "#1c1a20", "#0e0d10"], 7),
    "patas": tonos(["#a69cb2", "#7a7088", "#544c60", "#363040", "#1c1a20"], 8),
    "ala": tonos(["#e4e0e4", "#bcb6c0", "#948e9c", "#6c6678", "#4a4656"], 7),
    "vena": "#3e3848",
    "ojo": tonos(["#f0b090", "#b05238", "#7a2a22", "#481818", "#260c0e", "#120608"], 8),
    "pupila": "#120608",
    "ceniza": tonos(["#e6e2de", "#c2bcba", "#9a9496", "#706a72", "#4a4650", "#2c2a32"], 8),
    "hollin": tonos(["#5a5660", "#3c393f", "#29272c", "#1a191c", "#0e0d10"], 6),
    "ribete": tonos(["#c8bca4", "#a89c84", "#7e7464", "#544c44", "#2e2a28"], 7),
}
MAT = {"chispa": CHISPA, "laton": LATON, "hollin": HOLLIN}


class Lienzo(Comp):
    """Comp con efectos que se pintan después de la tinta, solo sobre el vacío (por detrás de los bichos)."""
    def __init__(self, w, h):
        super().__init__(w, h); self.post = []

    def final(self, sombras=True):
        img = super().final(sombras)
        for f in self.post: f(img)
        return img


# ---------------------------------------------------------------- proyección
class Vista:
    """Pasa coordenadas del bicho (adelante, arriba, lado) a la pantalla (x, y, profundidad hacia nosotros)."""
    def __init__(self, x, y, esc, giro, alabeo, picado):
        g = math.radians(giro); cg, sg = math.cos(g), math.sin(g)
        ce, se = math.cos(picado), math.sin(picado); ca, sa = math.cos(alabeo), math.sin(alabeo)
        M1 = np.array([[-cg, 0, sg], [0, -1, 0], [sg, 0, cg]])
        M2 = np.array([[1, 0, 0], [0, ce, se], [0, -se, ce]])             # visto un poco desde arriba
        M3 = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]])
        self.L = esc * (M3 @ M2 @ M1); self.o = np.array([x, y, 0.0]); self.s = esc

    def p(self, f, u, l): return self.o + self.L @ np.array([f, u, l], float)
    def xy(self, f, u, l): return tuple(self.p(f, u, l)[:2])
    def cara(self, f, u, l):                                               # cuánto mira hacia nosotros una dirección
        v = self.L @ np.array([f, u, l], float); return v[2] / (np.linalg.norm(v) + 1e-9)


class Elip:
    """Elipsoide proyectado: máscara, coordenadas sobre la superficie (w), normales y profundidad por píxel."""
    def __init__(self, C, V, c, rx, ry, rw, rot=0.0):
        cr, sr = math.cos(rot), math.sin(rot)
        A = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1.0]]) * np.array([rx, ry, rw])
        As = V.L @ A; cs = V.p(*c)
        B = As[:2]; D = As[2]
        n = np.cross(B[0], B[1]); n /= np.linalg.norm(n)
        if D @ n < 0: n = -n
        Bp = B.T @ np.linalg.inv(B @ B.T)
        dx, dy = C.xx - cs[0], C.yy - cs[1]
        w = Bp[:, 0, None, None] * dx + Bp[:, 1, None, None] * dy
        q = (w ** 2).sum(0); self.m = q <= 1
        w = w + np.sqrt(np.clip(1 - q, 0, 1)) * n[:, None, None]
        self.w = w
        N = np.einsum("ij,jhw->ihw", np.linalg.inv(As).T, w); N /= np.linalg.norm(N, axis=0) + 1e-9
        self.n = N; self.z = cs[2] + np.einsum("j,jhw->hw", D, w)
        self.c, self.As, self.C = cs, As, C

    def I(self, **k): return self.C._I(self.n[0], self.n[1], self.n[2], **k)

    def punto(self, w):
        """Punto de la superficie (en coordenadas w) en pantalla y cuánto mira hacia nosotros."""
        w = np.array(w, float); w /= np.linalg.norm(w)
        nn = np.linalg.inv(self.As).T @ w; nn /= np.linalg.norm(nn)
        p = self.c + self.As @ w
        return p[0], p[1], nn[2]


def ruido(rnd, sigma):
    r = np.random.RandomState(rnd.randrange(10 ** 6)).random_sample((H, W))
    r = ndimage.gaussian_filter(r, sigma); return (r - r.min()) / (r.max() - r.min() + 1e-9)


def metal(C, I, ny, ramp, dither=0.15, frio=0.28):
    """Metal: rampa con especular ya en I y luz fría rebotada en las sombras de abajo."""
    col = C.color(np.clip(I, 0, 1), ramp, dither=dither).astype(float)
    reb = np.clip(ny - 0.25, 0, 1) * np.clip(0.75 - I, 0, 1) * frio * 2
    col = col * (1 - reb[..., None]) + np.array(rgb("#7c8cb0"), float) * reb[..., None]
    return col.astype(np.uint8)


def remache(C, x, y, r, ramp, perfil=None):
    m = C.elipse(x, y, r, r)
    if not m.any(): return
    I = C.I_esfera(x - r * 0.35, y - r * 0.35, r * 1.1, r * 1.1, spec=1.0, brillo=10)
    C.pieza(m, metal(C, I, (C.yy - y) / r, ramp, dither=0), perfil=perfil or ramp[-2])


def engranaje(C, gx, gy, r, M, giro=0.0, ejes=None):
    """Rueda dentada de latón: dientes, cara con bisel, radios con huecos y eje de acero.
    ejes: los vectores en pantalla de los dos ejes del plano de la rueda (para verla de canto o en escorzo)."""
    dx, dy = C.xx - gx, C.yy - gy
    if ejes is not None:
        (ax, ay), (bx, by) = ejes; dt = ax * by - ay * bx
        if abs(dt) < 0.25 * (ax * ax + ay * ay + bx * bx + by * by) / 2: return None    # de canto: no se ve
        p = (dx * by - dy * bx) / dt; q = (dy * ax - dx * ay) / dt
    else:
        p, q = dx, dy
    ang = np.arctan2(q, p); dist = np.hypot(p, q)
    n = 10 if r > 3.5 else 8
    dientes = np.cos(ang * n + giro) > 0.05
    rueda = (dist < r * 0.72) | ((dist < r) & dientes)
    if not rueda.any(): return None
    I = np.clip(0.8 - (dx + dy) / (r * 2.6), 0, 1)
    I = np.where(dist > r * 0.72, I * 0.75 + 0.12, np.where(dist > r * 0.72 - 0.9, I * 0.45, I))
    col = metal(C, I, dy / r, M["laton"], dither=0)
    huecos = rueda & (dist < r * 0.55) & (dist > max(1.0, r * 0.3)) & (np.cos(ang * 4 + giro) < -0.4)
    col[huecos] = rgb("#2a1808")
    C.pieza(rueda, col, perfil=M["laton"][-1])
    if r > 2.2: remache(C, gx, gy, max(0.8, r * 0.22), M["acero"])
    return rueda


# ---------------------------------------------------------------- un bicho
ABD = ((-8.2, -1.8, 0), 7.6, 4.3, 4.2, 0.16)
TOR = ((1.5, -1.3, 0), 5.2, 3.6, 3.8, 0.0)
ELI = ((-2.6, 1.9, 0), 9.2, 3.7, 4.7, -0.2)
CAB = ((10.8, -1.6, 0), 4.2, 3.8, 3.6, 0.0)
ESC = ((6.8, 1.6, 0), 4.8, 3.3, 3.9, -0.18)
# patas: raíz bajo el tórax, rodilla, tobillo y uña (adelante, arriba, lado)
PATAS = [((3.0, -3.0, 1.2), (6.4, -4.4, 2.6), (8.4, -7.6, 2.9), (8.0, -9.8, 2.9)),
         ((1.2, -3.6, 1.4), (2.8, -6.6, 2.8), (2.0, -10.0, 3.0), (0.4, -11.2, 3.0)),
         ((-0.6, -3.4, 1.5), (-3.0, -6.2, 2.6), (-7.0, -7.4, 2.8), (-9.6, -7.0, 2.8))]


def bicho(C, B, mat, rnd, luces, farol):
    x, y, s, giro, alabeo, picado, aleteo, plegado = B
    V = Vista(x, y, s, giro, alabeo, picado)
    M = MAT[mat]; det = s >= 0.55; grande = s >= 0.8
    E = {k: Elip(C, V, *g) for k, g in (("abd", ABD), ("tor", TOR), ("eli", ELI), ("cab", CAB), ("esc", ESC))}
    zc = {k: e.c[2] for k, e in E.items()}
    partes = []
    def add(z, fn): partes.append((z, len(partes), fn))
    ax_ = np.array([math.cos(ABD[4]), math.sin(ABD[4]), 0])                # eje del abdomen hacia delante
    cab_ = np.array(ABD[0])
    fx, fy, fz = V.p(*(cab_ - ax_ * ABD[1] * 0.5 + np.array([0, -0.6, 0])))
    luces.append((fx, fy, s, fz))

    # ---------- abdomen
    def abdomen():
        e = E["abd"]; w0, w1, w2 = e.w; m = e.m
        seg = (1 - w0) * 2.6; fr = seg - np.floor(seg)
        I = e.I(spec=0.3 if mat != "hollin" else 0.08)
        Iseg = np.clip(I * (0.8 + 0.28 * np.sin(fr * math.pi)), 0, 1)
        sut = m & (fr < 0.2) & (w0 < 0.8)
        lint = m & (w0 < -0.02)
        col = C.color(Iseg * 0.92, M["coraza"], dither=0.3)
        if mat == "chispa":
            g = np.clip(1.15 - 0.95 * np.sqrt(((w0 + 0.52) / 0.55) ** 2 + ((w1 + 0.2) / 0.95) ** 2), 0, 1)
            g = np.clip(g * (0.78 + 0.3 * np.sin(fr * math.pi)) + 0.12 + 0.12 * e.n[2], 0, 1)
            col[lint] = C.color(g, M["luz"], dither=0.3)[lint]
            col[sut & lint] = rgb(M["luz"][6]); col[sut & ~lint] = rgb(M["coraza"][8])
            farol[lint] = True
            C.pieza(m, col, perfil=M["coraza"][-1])
        elif mat == "laton":
            # farolillo de vidrio ámbar en una jaula de costillas de latón; anillos de latón remachados
            phi = np.arctan2(w2, w1)
            g = np.clip(0.95 - 0.8 * np.sqrt(((w0 + 0.5) / 0.6) ** 2 + ((w1 + 0.1) / 1.0) ** 2), 0, 1)
            vid = C.color(np.clip(g * 0.7 + e.I(spec=1.0, brillo=24) * 0.45, 0, 1), M["vidrio"], dither=0.25)
            col[lint] = vid[lint]
            costilla = lint & (np.abs(((phi / (2 * math.pi) * 6) % 1) - 0.5) > 0.4) & (w0 > -0.92)
            anillo = m & (fr < 0.26) & (w0 < 0.8)
            Ib = np.clip(I * 0.75 + np.sin(fr / 0.26 * math.pi) * 0.25 + 0.05, 0, 1)
            met = metal(C, Ib, e.n[1], M["laton"])
            col[costilla | anillo] = met[costilla | anillo]
            farol[lint & ~costilla & ~anillo] = True
            C.pieza(m, col, perfil=M["coraza"][-1])
            if grande:                                                     # remaches en el anillo de la cintura
                for k in (1, 2):
                    wk = 1 - (k + 0.13) / 2.6
                    for a in np.linspace(-1.2, 1.2, 4) + rnd.uniform(-0.2, 0.2):
                        r_ = math.sqrt(max(0, 1 - wk * wk))
                        px_, py_, cz = e.punto((wk, r_ * math.cos(a), r_ * math.sin(a)))
                        if cz > 0.3: remache(C, px_, py_, 0.75, M["laton"])
        else:
            # farolillo apagado: segmentos llenos de ceniza clara, con sus juntas negras de hollín
            gc = np.clip(Iseg * 0.85 + 0.12, 0, 1)
            col[lint] = C.color(gc, M["ceniza"], dither=0.4)[lint]
            col[sut] = rgb(M["hollin"][4])
            C.pieza(m, col, perfil=M["coraza"][-1])
            costra(C, m & (w0 > -0.6), e, rnd, 0.3)
    add(zc["abd"], abdomen)

    if mat == "laton":                                                     # aguijón cónico de acero en la punta
        t0 = cab_ - ax_ * ABD[1] * 0.86 + np.array([0, -0.9, 0]); t1 = cab_ - ax_ * (ABD[1] + 5.2) + np.array([0, -2.0, 0])
        p0, p1 = V.xy(*t0), V.xy(*t1); z1 = V.p(*t1)[2]
        def aguijon():
            m = C.capsula(p0, p1, max(0.9, 1.5 * s), 0.35)
            I = C.I_cil(p0, p1, max(1.0, 1.5 * s), spec=1.0, brillo=10)
            I = I * np.clip(1.15 - np.hypot(C.xx - p0[0], C.yy - p0[1]) / (6 * s + 1) * 0.3, 0, 1)
            C.pieza(m, metal(C, I, np.zeros_like(I) + 0.5, M["acero"], dither=0), perfil=M["acero"][-1])
            if det: remache(C, p0[0], p0[1], max(0.8, 1.2 * s), M["laton"])       # collar del aguijón
        add(zc["abd"] + (0.02 if z1 > zc["abd"] else -0.02), aguijon)

    # ---------- alas
    def ala(lado, f_):
        raiz = np.array([0.0, 2.8, 1.5 * lado])
        th = math.radians(aleteo + rnd.uniform(-4, 4)); be = 0.36
        span = np.array([-math.sin(be), math.sin(th) * math.cos(be), lado * math.cos(th) * math.cos(be)])
        ch = np.array([-1.0, 0, 0]); ch = ch - (ch @ span) * span; ch /= np.linalg.norm(ch)
        L_, A_ = 17.0, 5.6
        def Q(t, w): return V.xy(*(raiz + span * L_ * t + ch * A_ * w))
        def dib():
            pts = [Q(0, -0.25), Q(0.3, -0.62), Q(0.7, -0.6), Q(0.95, -0.32), Q(1.0, 0.05), Q(0.88, 0.42), Q(0.55, 0.58), Q(0.2, 0.4), Q(0, 0.25)]
            m = C.poly(curva(pts, 8))
            if m.sum() < 3: return
            r0 = np.array(Q(0, 0)); a = np.array(Q(1, 0)) - r0; b = np.array(Q(0, 1)) - r0
            dt = a[0] * b[1] - a[1] * b[0]
            if abs(dt) > 0.5:
                t = ((C.xx - r0[0]) * b[1] - (C.yy - r0[1]) * b[0]) / dt; w = ((C.yy - r0[1]) * a[0] - (C.xx - r0[0]) * a[1]) / dt
            else:
                t = np.hypot(C.xx - r0[0], C.yy - r0[1]) / (np.hypot(*a) + 1e-9); w = np.zeros_like(t)
            I = np.clip(0.6 - w * 0.3 + t * 0.12, 0, 1) * f_
            col = C.color(I, M["ala"], dither=0)
            det_ = m & (C.dueno >= 0)                                      # membrana: se ve lo que hay detrás
            tr = 0.3 if mat == "laton" else 0.36
            col[det_] = (col[det_] * (1 - tr) + C.rgb[det_] * tr).astype(np.uint8)
            if mat == "hollin":                                            # tiznones de hollín en el borde y la punta
                n_ = ruido(rnd, 1.1); bd = ndimage.distance_transform_edt(m)
                n_ = ruido(rnd, 1.4); zona = m & (((bd < 2.4) & (w > 0.1)) | (t > 0.8))
                tiz = zona & (n_ > np.quantile(n_[zona], 0.5)) if zona.any() else zona
                Iz = np.clip(0.5 + (n_ - 0.5) * 1.5, 0, 1)
                col[tiz] = C.color(Iz * 0.5 + 0.3, M["hollin"], dither=0.3)[tiz]
            C.pieza(m, col, perfil=M["ala"][-1])
            borde = m & ~ndimage.binary_erosion(m)
            if mat == "laton":
                # armazón de latón: el canto de la lámina, claro arriba y oscuro abajo, y nervios remachados
                arr = borde & (w < 0.1)
                C.rgb[arr] = rgb(M["laton"][2 if f_ > 0.8 else 4]); C.rgb[borde & ~arr] = rgb(M["laton"][5])
                for v in ([(0.02, -0.1), (0.5, -0.24), (0.94, -0.2)], [(0.04, 0.05), (0.45, 0.16), (0.84, 0.36)]):
                    pv = [Q(*q) for q in v]
                    C.trazo(curva(pv, 4, cerrada=False), M["laton"][4], solo=m)
                    if det: remache(C, *Q(*v[1]), 0.7, M["laton"])
                if det: remache(C, *Q(0.05, -0.05), 0.9 * max(1, s), M["laton"])
            else:
                # canto claro por el borde de ataque y nervios que salen de la raíz
                C.rgb[borde & (w < -0.15)] = rgb(M["ala"][0] if f_ > 0.8 else M["ala"][2])
                if det:
                    for v in ([(0.03, -0.14), (0.5, -0.3), (0.94, -0.2)], [(0.05, 0.06), (0.5, 0.16), (0.84, 0.36)]):
                        C.trazo(curva([Q(*q) for q in v], 4, cerrada=False), M["vena"], solo=m & ~borde)
        zr = V.p(*raiz)[2]
        return zr, dib
    cerca = 1 if V.cara(0, 0, 1) >= 0 else -1                             # la del otro lado, detrás y en sombra
    for rank, l in enumerate((-cerca, cerca)):
        zr, dib = ala(l, (0.68, 0.97)[rank])
        add(min(zr, zc["eli"] + 0.5) - 0.001 * (2 - rank), dib)

    # ---------- patas
    def pata(raiz, rod, tob, una, f_):
        p = [V.xy(*q) for q in (raiz, rod, tob, una)]
        r0 = 1.0
        segs = [(p[0], p[1], r0, r0 * 0.85), (p[1], p[2], r0 * 0.78, r0 * 0.6), (p[2], p[3], r0 * 0.55, r0 * 0.4)]
        def dib():
            m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
            for a_, b_, ra, rb in segs:
                ra, rb = max(0.62, ra * s), max(0.55, rb * s)
                mm = C.capsula(a_, b_, ra, rb); Ii = C.I_cil(a_, b_, max(ra, 1.0), spec=0.9 if mat == "laton" else 0.35)
                I[mm & ~m] = Ii[mm & ~m]; I[mm & m] = np.maximum(I[mm & m], Ii[mm & m]); m |= mm
            if not m.any(): return
            if mat == "laton": col = metal(C, I * f_ + 0.04, np.zeros_like(I) + 0.4, M["patas"])
            else: col = C.color(np.clip(I * f_, 0, 1), M["patas"], dither=0.1)
            C.pieza(m, col, perfil=M["patas"][-1])
            if mat == "laton" and det:                                      # pernos de acero en las juntas
                remache(C, p[1][0], p[1][1], max(0.7, 0.8 * s), M["acero"])
            elif det:
                C.px([(p[1][0] - 0.4, p[1][1] - 0.7)], M["patas"][1 if f_ > 0.8 else 3])           # brillo de la rodilla
                C.px([p[3]], M["patas"][-2])                                                       # uña
            if mat == "hollin" and det:                                     # cerdas de la tibia, hacia atrás
                (ax0, ay0), (bx0, by0) = p[1], p[2]
                L_ = math.hypot(bx0 - ax0, by0 - ay0) + 1e-9; nx_, ny_ = (by0 - ay0) / L_, -(bx0 - ax0) / L_
                for t in (0.3, 0.55, 0.8):
                    hx, hy = ax0 + (bx0 - ax0) * t + nx_ * 1.1 * s, ay0 + (by0 - ay0) * t + ny_ * 1.1 * s
                    C.trazo([(hx, hy), (hx + nx_ * 1.3 + (bx0 - ax0) / L_ * 0.8, hy + ny_ * 1.3 + (by0 - ay0) / L_ * 0.8)], M["patas"][-3])
        z = (V.p(*raiz)[2] + V.p(*rod)[2]) / 2
        return min(z, zc["tor"] + 0.29), dib
    if s >= 0.42:
        for lado in (-1, 1):
            for k, (r_, k_, t_, u_) in enumerate(PATAS):
                if s < 0.6 and lado < 0 and k != 1: continue
                def mv(q, base, fac):
                    j = np.array([rnd.uniform(-0.7, 0.7), rnd.uniform(-0.6, 0.6), 0])
                    return np.array(base) + (np.array(q) - np.array(base)) * fac + j
                rr = np.array([r_[0], r_[1], r_[2] * lado])
                kk = mv([k_[0], k_[1], k_[2] * lado], rr, plegado); tt = mv([t_[0], t_[1], t_[2] * lado], rr, plegado)
                uu = mv([u_[0], u_[1], u_[2] * lado], rr, plegado)
                z, dib = pata(rr, kk, tt, uu, 1.0 if V.cara(0, 0, lado) > -0.2 else 0.58)
                add(z, dib)

    # ---------- tórax
    def torax():
        e = E["tor"]
        C.pieza(e.m, C.color(e.I(spec=0.3) * 0.82, M["coraza"]), perfil=M["coraza"][-1])
    add(zc["tor"] + 0.3, torax)
    if mat == "laton" and det:
        # engranajes que asoman por la junta del lomo, entre el escudo y los élitros (de pie, en el plano del cuerpo)
        ejes = (tuple(V.L[:2, 0]), tuple(-V.L[:2, 1]))
        g1 = V.xy(2.6, 4.6, 0); g2 = V.xy(-0.9, 5.2, 0)
        def engr():
            if grande: engranaje(C, g2[0], g2[1], 2.4, M, giro=rnd.uniform(0, 3), ejes=ejes)
            engranaje(C, g1[0], g1[1], 3.4, M, giro=rnd.uniform(0, 3), ejes=ejes)
        add(zc["eli"] + 0.55, engr)

    # ---------- élitros
    def elitros():
        e = E["eli"]; w0, w1, w2 = e.w; m = e.m
        phi = np.arctan2(w2, w1)
        I = e.I(spec={"chispa": 0.55, "laton": 0.8, "hollin": 0.12}[mat], brillo=20) * 0.92
        if det: I = I * np.where(np.abs(((phi / math.pi * 6) % 1) - 0.5) > 0.42, 0.86, 1.0)   # estrías a lo largo
        col = C.color(I, M["coraza"], dither=0.3)
        rib = m & (w1 < -0.3) & (w1 > -0.64) & (w0 > -0.88) & (w0 < 0.92)
        if mat == "laton":
            Ib = np.clip(I * 0.7 + 0.25, 0, 1)
            met = metal(C, Ib, e.n[1], M["laton"])
            rib = m & (w1 < -0.22) & (w1 > -0.7) & (w0 > -0.9) & (w0 < 0.92)
            placa = m & (w0 < -0.5)                                        # chapa de latón que remata la punta
            col[rib | placa] = met[rib | placa]
            junta = m & (w0 >= -0.5) & (w0 < -0.42) & ~rib
            col[junta] = rgb(M["laton"][8])
            C.pieza(m, col, perfil=M["coraza"][-1])
            C.rgb[m & (w0 < -0.5) & (w0 > -0.58) & ~rib] = rgb(M["laton"][1])                  # labio de la chapa
            C.rgb[m & (w1 >= -0.22) & (w1 < -0.16) & (w0 > -0.5)] = rgb(M["laton"][1])         # canto de la tira, con luz
            if det:
                for wk in np.linspace(-0.4, 0.7, 4 if grande else 2):
                    for sg in (-1, 1):
                        r_ = math.sqrt(max(0, 1 - wk * wk))
                        ww = (wk, -0.46 * r_, sg * 0.89 * r_)
                        px_, py_, cz = e.punto(ww)
                        if cz > 0.25: remache(C, px_, py_, 0.75, M["laton"])
                for a in (-1.0, -0.35, 0.35, 1.0):
                    r_ = math.sqrt(1 - 0.66 ** 2)
                    px_, py_, cz = e.punto((-0.66, r_ * math.cos(a), r_ * math.sin(a)))
                    if cz > 0.25: remache(C, px_, py_, 0.75, M["laton"])
        else:
            col[rib] = C.color(np.clip(I * 0.8 + 0.2, 0, 1), M["ribete"], dither=0.2)[rib]
            C.pieza(m, col, perfil=M["coraza"][-1])
            if mat == "hollin": costra(C, m, e, rnd, 0.3)
    add(zc["eli"] + 0.6, elitros)

    # ---------- cabeza: palpos, antenas, ojos
    def apendice(pts, r0, r1, ramp, f_, artejos):
        def dib():
            ps = [V.xy(*q) for q in pts]
            ps = curva(ps, 5, cerrada=False)
            m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
            for k, (a_, b_) in enumerate(zip(ps, ps[1:])):
                r_ = max(0.6, (r0 + (r1 - r0) * k / len(ps)) * s)
                mm = C.capsula(a_, b_, r_) & ~m
                Ii = C.I_cil(a_, b_, max(1.0, r_), spec=0.9 if mat == "laton" else 0.4)
                if artejos and k % 3 == 2: Ii = Ii * 0.6                   # la junta entre artejos
                I[mm] = Ii[mm]; m |= mm
            if not m.any(): return
            if mat == "laton": col = metal(C, I * f_ + 0.05, np.zeros_like(I) + 0.4, ramp, dither=0)
            else: col = C.color(np.clip(I * f_, 0, 1), ramp, dither=0)
            C.pieza(m, col, perfil=ramp[-1])
        return dib
    ram_ant = M["laton"] if mat == "laton" else M["patas"]
    for lado in (-1, 1):
        f_ = 1.0 if V.cara(0, 0, lado) > -0.2 else 0.66
        zb = V.p(11.4, 1.6, 1.2 * lado)[2]
        zz = zc["cab"] + (0.72 if zb > zc["cab"] else -0.01)
        if s >= 0.42 or lado > 0:
            pts = [(11.4, 1.6, 1.2 * lado), (13.4, 3.8, 1.8 * lado), (15.0, 6.2, 2.4 * lado), (15.8, 8.6, 2.8 * lado)]
            add(zz, apendice(pts, 0.95, 0.6, ram_ant, f_, det))
        if s >= 0.42:
            zp = V.p(14.0, -4.0, 1.1 * lado)[2]
            pts = [(13.4, -3.4, 1.0 * lado), (15.0, -5.2, 1.2 * lado), (14.4, -6.8, 1.3 * lado)]
            add(zc["cab"] + (0.71 if zp > zc["cab"] else -0.02), apendice(pts, 0.85, 0.7, M["acero"] if mat == "laton" else M["patas"], f_, False))

    def cabeza():
        e = E["cab"]
        C.pieza(e.m, C.color(np.clip(e.I(spec=0.5 if mat != "hollin" else 0.12) * 0.85 + 0.15, 0, 1), M["cabeza"]), perfil=M["cabeza"][-1])
    add(zc["cab"] + 0.7, cabeza)

    def ojos():
        # los ojos asoman por debajo del escudo: solo se pinta lo que no tapan la cabeza ni el escudo
        e, es = E["cab"], E["esc"]
        for lado in (-1, 1):
            o = Elip(C, V, (12.3, -1.5, 2.0 * lado), 2.7, 2.9, 1.9)
            vis = o.m & ~(e.m & (e.z > o.z)) & ~(es.m & (es.z > o.z))
            if vis.sum() < 2: continue
            I = o.I(spec=1.0, brillo=18)
            col = C.color(I, M["ojo"], dither=0.2)
            pp = vis & (o.n[2] > 0.93)                                     # pseudopupila: donde las facetas miran hacia nosotros
            col[pp] = (col[pp] * 0.4 + np.array(rgb(M["pupila"])) * 0.6).astype(np.uint8)
            if det:                                                        # facetas en la mitad en sombra
                fac = vis & (I < 0.5) & (((C.xx.astype(int) + 2 * C.yy.astype(int)) % 4) == 0)
                col[fac] = (col[fac] * 0.75).astype(np.uint8)
            C.pieza(vis, col, perfil=M["ojo"][-1])
            if det:
                ys, xs = np.where(vis)
                k = np.argmax(I[ys, xs] - 0.02 * (xs + ys)); C.px([(xs[k], ys[k])], "#ffffff")
                # párpado: el reborde de la cuenca, con grosor, claro por arriba
                cy_ = ys.mean()
                anillo = ndimage.binary_dilation(vis) & ~vis & e.m & (C.dueno >= 0)
                C.rgb[anillo & (C.yy < cy_)] = rgb(M["cabeza"][1])
                C.rgb[anillo & (C.yy >= cy_)] = rgb(M["cabeza"][-2])

    # ---------- escudo (pronoto)
    def escudo():
        e = E["esc"]; w0, w1, w2 = e.w; m = e.m
        I = e.I(spec=0.4 if mat != "hollin" else 0.1)
        col = C.color(I, M["escudo"], dither=0.3)
        mancha = m & (w1 > 0.28) & (np.abs(w0 - 0.05) < 0.42) & (np.abs(w2) < 0.5)
        col[mancha] = C.color(np.clip(I * 0.8, 0, 1), M["cabeza"], dither=0.2)[mancha]
        ven = m & (w0 > 0.78) & (C.dueno >= 0)                             # ventanita translúcida sobre la cabeza
        col[ven] = (col[ven] * 0.6 + C.rgb[ven] * 0.4).astype(np.uint8)
        if mat == "laton":
            cuello = m & (w0 < -0.72)                                      # collar de latón por detrás
            met = metal(C, np.clip(I * 0.75 + 0.2, 0, 1), e.n[1], M["laton"])
            col[cuello] = met[cuello]
        C.pieza(m, col, perfil=M["escudo"][-1])
        if mat == "laton" and det:
            for a in (-0.7, 0.0, 0.7):
                r_ = math.sqrt(1 - 0.82 ** 2)
                px_, py_, cz = e.punto((-0.82, r_ * math.cos(a), r_ * math.sin(a)))
                if cz > 0.25: remache(C, px_, py_, 0.75, M["laton"])
        if mat == "hollin": costra(C, m & ~mancha, e, rnd, 0.3)
    add(zc["esc"] + 0.8, escudo)
    add(max(zc["cab"] + 0.7, zc["esc"] + 0.8) + 0.01, ojos)

    i0 = len(C.piezas)
    for z, _, fn in sorted(partes, key=lambda q: (q[0], q[1])): fn()
    return i0


def costra(C, zona, e, rnd, umbral):
    """Costras de hollín mate pegadas a la coraza: manchas de borde irregular, más en el lomo, con labio claro y su sombra."""
    if zona.sum() < 6: return
    n_ = ruido(rnd, 1.6) + np.clip(e.w[1], -1, 1) * 0.35 + ruido(rnd, 0.6) * 0.25     # más arriba, borde roto
    m = zona & (n_ > np.quantile(n_[zona], 1 - umbral))
    m = ndimage.binary_opening(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    if m.sum() < 3: return
    I = np.clip(C.I_borde(m, R=1.4, spec=0.0) * 0.55 + e.I() * 0.45, 0, 1) * 0.62
    C.pieza(m, C.color(I, HOLLIN["hollin"], dither=0.6), perfil=None)
    lab = m & ~ndimage.binary_erosion(m) & (np.roll(~m, 1, 0) | np.roll(~m, 1, 1))    # labio claro arriba a la izquierda
    C.rgb[lab] = rgb(HOLLIN["hollin"][1])


# ---------------------------------------------------------------- el enjambre
def enjambre(mat, semilla):
    C = Lienzo(W, H); rnd = random.Random(semilla)
    luces = []; farol = np.zeros((H, W), bool)
    for B in sorted(BICHOS, key=lambda b: b[2]):
        i0 = bicho(C, B, mat, rnd, luces, farol)
        s = B[2]
        if s < 0.65:                                                       # los de atrás, apagados por la distancia
            m = (C.dueno >= i0) & (C.dueno < len(C.piezas)) & ~farol
            C.tinte(m, FONDO, min(0.4, (0.65 - s) * 1.1))
    if mat == "chispa": luz(C, luces, farol, "#62c4f4", 0.5); arcos(C, rnd, luces)
    if mat == "laton": luz(C, luces, farol, "#ffc860", 0.3)
    fondo(C, rnd, mat)
    if mat == "hollin": humo(C, rnd); copos(C, rnd)
    return C


def luz(C, luces, farol, color, fuerza):
    """El farolillo de cada bicho tiñe lo que tiene cerca: su vientre, el canto de las alas, las patas y las vecinas."""
    L = np.zeros((C.h, C.w))
    for fx, fy, s, _ in luces:
        d = np.hypot(C.xx - fx, C.yy - fy) / (12 * s + 2)
        L = np.maximum(L, np.clip(1 - d, 0, 1) ** 1.3 * min(1.0, s + 0.2))
    m = (L > 0.02) & (C.dueno >= 0) & ~farol
    f = L[m] * fuerza
    C.rgb[m] = (C.rgb[m] * (1 - f[:, None]) + np.array(rgb(color)) * f[:, None]).astype(np.uint8)


def rayo(p0, p1, rnd, prof=4):
    """Camino quebrado de un arco: desplaza el punto medio al azar, cada vez menos."""
    pts = [p0, p1]
    amp = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 0.22
    for _ in range(prof):
        nuevo = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            L_ = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-9
            nx_, ny_ = -(b[1] - a[1]) / L_, (b[0] - a[0]) / L_; o = rnd.uniform(-amp, amp)
            nuevo += [((a[0] + b[0]) / 2 + nx_ * o, (a[1] + b[1]) / 2 + ny_ * o), b]
        pts = nuevo; amp *= 0.55
    return pts


def arcos(C, rnd, luces):
    """Arcos eléctricos de farol a farol: zigzag irregular, núcleo blanco con borde azul, que se apagan en las puntas."""
    F = [l for l in luces if l[2] >= 0.55]
    caminos = []
    usados = set()
    for i, (x0, y0, s0, _) in enumerate(F):
        d = sorted(((math.hypot(x1 - x0, y1 - y0), j) for j, (x1, y1, s1, _) in enumerate(F) if j != i))
        for dist, j in d[:2]:
            if (j, i) in usados or dist > 42: continue
            usados.add((i, j))
            pts = rayo((x0, y0), F[j][:2], rnd)
            caminos.append(pts)
            if rnd.random() < 0.5:                                          # rama que se suelta y se apaga
                k = rnd.randrange(3, len(pts) - 3); bx, by = pts[k]; a0 = rnd.uniform(0, 2 * math.pi)
                caminos.append(rayo((bx, by), (bx + 7 * math.cos(a0), by + 7 * math.sin(a0)), rnd, 3))

    def pinta(img):
        vacio = img[..., 3] == 0
        for pts in caminos:
            n = len(pts)
            for k, (a, b) in enumerate(zip(pts, pts[1:])):
                t = min(k, n - 2 - k) / max(1, n / 2)                       # 0 en las puntas, 1 en medio
                m_ = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
                for q in range(m_ + 1):
                    xx = int(round(a[0] + (b[0] - a[0]) * q / m_)); yy = int(round(a[1] + (b[1] - a[1]) * q / m_))
                    if not (1 <= xx < C.w - 1 and 1 <= yy < C.h - 1) or not vacio[yy, xx]: continue
                    if t > 0.25:
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            if vacio[yy + dy, xx + dx] and img[yy + dy, xx + dx, 3] == 0:
                                img[yy + dy, xx + dx, :3] = rgb("#2e74c0"); img[yy + dy, xx + dx, 3] = 255
                    c = "#ffffff" if t > 0.45 else ("#a8e4ff" if t > 0.2 else "#3486d0")
                    img[yy, xx, :3] = rgb(c); img[yy, xx, 3] = 255
    C.post.append(pinta)


def fondo(C, rnd, mat):
    """Nube de bichitos lejanos detrás del enjambre: puntitos de luz (luciérnagas), destellos de latón o motas de hollín."""
    cx, cy, rx, ry = NUBE
    pts = []
    for _ in range(46):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.random())
        pts.append((cx + math.cos(a) * rx * r * 1.25, cy + math.sin(a) * ry * r * 1.4, r))

    def pinta(img):
        ocup = ndimage.binary_dilation(img[..., 3] > 0, iterations=2)
        for x, y, r in pts:
            xx, yy = int(x), int(y)
            if not (2 <= xx < C.w - 3 and 2 <= yy < C.h - 3) or ocup[yy, xx]: continue
            ocup[yy - 2:yy + 3, xx - 2:xx + 3] = True
            cerca = r < 0.55
            if mat == "chispa":
                img[yy, xx, :3] = rgb("#e4f8ff" if cerca else "#a8e4ff"); img[yy, xx, 3] = 255
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if cerca or (dx + dy) > 0:
                        img[yy + dy, xx + dx, :3] = rgb("#2e6aa8" if cerca else "#244a7a"); img[yy + dy, xx + dx, 3] = 255
            elif cerca:
                # un bichito lejano: cuerpo de dos píxeles y el ala que brilla encima
                cu, al = ("#5e4630", "#c8a860") if mat == "laton" else ("#2a2630", "#6a6476")
                if not cerca: cu, al = ("#4a3c34", "#8a7450") if mat == "laton" else ("#2e2a36", "#4e4a5a")
                img[yy, xx, :3] = rgb(cu); img[yy, xx + 1, :3] = rgb(cu); img[yy, xx, 3] = img[yy, xx + 1, 3] = 255
                img[yy - 1, xx + 1, :3] = rgb(al); img[yy - 1, xx + 1, 3] = 255
    C.post.append(pinta)


def humo(C, rnd):
    """Volutas de humo que dejan las moscas: densas junto al abdomen, se ensanchan, se aclaran y se deshacen."""
    volutas = []
    for x, y, s, giro, alabeo, picado, aleteo, _ in BICHOS:
        if s < 0.55: continue
        V = Vista(x, y, s, giro, alabeo, picado)
        ax_ = np.array([math.cos(ABD[4]), math.sin(ABD[4]), 0])
        t0 = V.xy(*(np.array(ABD[0]) - ax_ * ABD[1] * 0.95))
        t1 = V.xy(*(np.array(ABD[0]) - ax_ * ABD[1] * 2.0))
        dx, dy = t1[0] - t0[0], t1[1] - t0[1]; L_ = math.hypot(dx, dy)
        if L_ < 0.3 * s * ABD[1]: dx, dy, L_ = 1.0, -0.3, 1.04           # de frente o de espaldas: el humo sube
        dx, dy = dx / L_, dy / L_ - 0.3; L_ = math.hypot(dx, dy); dx, dy = dx / L_, dy / L_
        fase = rnd.uniform(0, 6); gira = rnd.choice((-1, 1))
        puff = []
        for k in range(6):
            d = (2.0 + k * 2.2) * s
            o = gira * math.sin(k * 0.8 + fase) * (0.4 + k * 0.45) * s             # la voluta se enrosca y se abre
            puff.append((t0[0] + dx * d - dy * o, t0[1] + dy * d + dx * o - k * 0.3 * s, (1.3 + k * 0.45) * s, k))
        # la punta se deshace en jirones redondos cada vez más pequeños
        x5, y5, r5, _ = puff[-1]
        for j, (a_, dd) in enumerate(((-0.6, 1.5), (0.7, 1.8), (0.0, 2.6))):
            ca_, sa_ = math.cos(a_), math.sin(a_); ex, ey = dx * ca_ - dy * sa_, dx * sa_ + dy * ca_
            puff.append((x5 + ex * r5 * dd, y5 + ey * r5 * dd - 0.5 * s, r5 * (0.5 - 0.1 * j), 6 + j))
        volutas.append(puff)
    RAMPA = ["#98a0b4", "#7c7c94", "#625e78", "#4a4660", "#38344a"]

    def pinta(img):
        vacio = img[..., 3] == 0
        for puff in volutas:
            for px_, py_, r, k in reversed(puff):
                m = (np.hypot(C.xx - px_, (C.yy - py_) * 1.12) <= max(0.7, r)) & vacio
                if not m.any(): continue
                lit = np.hypot(C.xx - (px_ - r * 0.45), C.yy - (py_ - r * 0.5)) < r * 0.8
                tono = min(4, k // 2)                                      # se aclara al alejarse
                oscuro = RAMPA[4 - min(3, tono)]; claro = RAMPA[max(0, 3 - tono)]
                img[m & ~lit, :3] = rgb(oscuro); img[m & lit, :3] = rgb(claro); img[m, 3] = 255
                rim = m & ~ndimage.binary_erosion(m) & ((C.xx - px_) + (C.yy - py_) > r * 0.3)   # canto en sombra
                if r > 1.4: img[rim, :3] = rgb(RAMPA[4])
    C.post.append(pinta)


def copos(C, rnd):
    """Copos de hollín flotando: mates, de borde deshilachado; alguno se deshace en polvo que cae."""
    sitios = [(8, 13, 3.4, True), (61, 33, 2.4, False), (121, 69, 3.0, True), (40, 64, 2.2, False), (84, 98, 2.8, True), (112, 30, 2.0, False)]
    copos_ = []
    for x, y, r, polvo in sitios:
        lob = [rnd.uniform(0.55, 1.1) for _ in range(7)]
        ang = np.arctan2(C.yy - y, C.xx - x); d = np.hypot(C.xx - x, (C.yy - y) * 1.2)
        k = (ang + math.pi) / (2 * math.pi) * 7; i0 = np.floor(k).astype(int) % 7; fr = k - np.floor(k)
        lob_ = np.array(lob); rad = r * (lob_[i0] * (1 - fr) + lob_[(i0 + 1) % 7] * fr)
        m = d < rad
        fleco = (d >= rad) & (d < rad + 1.2) & (((C.xx.astype(int) * 7 + C.yy.astype(int) * 3) % 5) < 2)    # hilachas del borde
        caida = []
        if polvo:
            yy = y + r + 1.0; xx = x + 0.5
            for j in range(5):
                xx += rnd.uniform(-0.6, 1.0); yy += 1.4 + j * 1.0
                caida.append((xx, yy, j))
        copos_.append((x, y, r, m, fleco, caida))
    for x, y, s, giro, alabeo, picado, aleteo, _ in BICHOS:                # polvillo que se suelta del vientre
        if s < 0.7: continue
        V = Vista(x, y, s, giro, alabeo, picado)
        bx, by = V.xy(-8.2, -6.4, 0); caida = []; xx, yy = bx, by
        for j in range(5):
            xx += rnd.uniform(-0.7, 0.9); yy += 1.6 + j * 1.2
            caida.append((xx, yy, j))
        copos_.append((bx, by, 0, np.zeros((H, W), bool), np.zeros((H, W), bool), caida))

    def pinta(img):
        vacio = img[..., 3] == 0
        for x, y, r, m, fleco, caida in copos_:
            mm = m & vacio
            if mm.any():
                pinta_copo(img, x, y, r, m, mm, fleco, vacio)
            for xx, yy, j in caida:                                                              # polvo que cae
                xi, yi = int(xx), int(yy)
                if 0 <= xi < C.w - 1 and 0 <= yi < C.h - 1 and vacio[yi, xi]:
                    img[yi, xi, :3] = rgb(HOLLIN["hollin"][1 if j < 2 else 2]); img[yi, xi, 3] = 255
                    if j < 2 and vacio[yi, xi + 1]: img[yi, xi + 1, :3] = rgb(HOLLIN["hollin"][2]); img[yi, xi + 1, 3] = 255

    def pinta_copo(img, x, y, r, m, mm, fleco, vacio):
            bd = ndimage.distance_transform_edt(m)
            lit = (C.xx - x) + (C.yy - y) < -r * 0.2
            img[mm, :3] = rgb(HOLLIN["hollin"][3]); img[mm, 3] = 255
            img[mm & (bd > 1.0), :3] = rgb(HOLLIN["hollin"][2])
            img[mm & lit & (bd <= 1.0), :3] = rgb(HOLLIN["hollin"][1])                           # canto con luz, mate
            img[mm & ~lit & (bd <= 1.0), :3] = rgb(HOLLIN["hollin"][4])
            f = fleco & vacio
            img[f, :3] = rgb(HOLLIN["hollin"][3]); img[f, 3] = 255
    C.post.append(pinta)


def luciernagas(): return enjambre("chispa", 27)
def avispas(): return enjambre("laton", 34)
def moscas(): return enjambre("hollin", 41)


GUIONES = {"C27": luciernagas, "V_AVISPAS": avispas, "V_MOSCAS": moscas}
