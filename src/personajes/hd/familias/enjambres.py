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
    (24, 75, 1.0, 40, 0.06, 0.4, 8, 0.85),          # abajo a la izquierda, viniendo de frente, alas abiertas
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
    "patas": tonos(["#f0d6a0", "#c09050", "#8e6234", "#644026", "#432818", "#26160c"], 9),   # bronce oscuro: el latón vivo, en las piezas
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
    "ribete": tonos(["#8e8678", "#6e685e", "#504c46", "#36332f", "#1e1c1b"], 7),
}
MAT = {"chispa": CHISPA, "laton": LATON, "hollin": HOLLIN}


class Lienzo(Comp):
    """Comp con efectos que se pintan después de la tinta, solo sobre el vacío (por detrás de los bichos),
    y con opacidad por píxel para la membrana de las alas: donde no hay nada detrás, deja ver el escenario."""
    def __init__(self, w, h):
        super().__init__(w, h); self.post = []; self.alfa = np.ones((h, w))

    def pieza(self, m, col, perfil=None):
        super().pieza(m, col, perfil); self.alfa[m] = 1.0

    def final(self, sombras=True):
        img = super().final(sombras)
        sil = self.dueno >= 0
        img[sil, 3] = np.round(np.clip(self.alfa[sil], 0, 1) * 255).astype(np.uint8)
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


def engranaje(C, gx, gy, r, M, giro=0.0, ejes=None, s=1.0):
    """Rueda dentada de latón: dientes, cara con bisel, radios con huecos y eje de acero, con su brillo nítido.
    ejes: los vectores en pantalla de los dos ejes del plano de la rueda (para verla en escorzo)."""
    dx, dy = C.xx - gx, C.yy - gy
    if ejes is not None:
        (ax, ay), (bx, by) = ejes; dt = ax * by - ay * bx
        if abs(dt) < 0.2 * (ax * ax + ay * ay + bx * bx + by * by) / 2: return None    # de canto: no se ve
        p = (dx * by - dy * bx) / dt; q = (dy * ax - dx * ay) / dt
    else:
        p, q = dx / s, dy / s
    ang = np.arctan2(q, p); dist = np.hypot(p, q)
    n = 8 if r * s > 4 else 6
    dientes = np.cos(ang * n + giro) > -0.25
    huecos = (dist < r * 0.5) & (dist > r * 0.24) & (np.cos(ang * 4 + giro) < -0.2) & (r * s >= 6)   # ventanas entre los radios
    rueda = ((dist < r * 0.68) | ((dist < r) & dientes)) & ~huecos
    if not rueda.any(): return None
    # cara de latón con luz de arriba a la izquierda, dientes con el canto encendido y un surco que separa el aro
    luzd = -(dx + dy) / (np.hypot(dx, dy) + 1e-9)                     # 1 mirando hacia la luz
    I = np.clip(0.42 - (dx + dy) / (r * s * 3.0), 0, 1)
    I = np.where(dist > r * 0.68, np.clip(0.45 + 0.5 * luzd, 0, 1), I)
    surco = (dist > r * 0.5) & (dist <= r * 0.62) & (r * s >= 4.5)
    I = np.where(surco, I * 0.5, I)
    spec = np.clip(1 - np.hypot(dx + r * s * 0.32, dy + r * s * 0.32) / (r * s * 0.3), 0, 1)
    I = np.clip(I + spec * 0.45, 0, 1)
    col = metal(C, I, dy / (r * s), M["laton"], dither=0, frio=0.45)
    C.pieza(rueda, col, perfil=None)
    # su contorno en el tono más oscuro del latón, por fuera, sobre lo que tapa (no es tinta: va dentro del bicho)
    aro = ndimage.binary_dilation(rueda) & ~rueda & (C.dueno >= 0)
    C.rgb[aro] = rgb(M["laton"][-1])
    if r * s > 1.8: remache(C, gx, gy, max(0.8, r * s * 0.2), M["acero"])
    return rueda


# ---------------------------------------------------------------- un bicho
ABD = ((-8.2, -1.8, 0), 7.6, 4.3, 4.2, 0.16)
TOR = ((1.5, -1.3, 0), 5.2, 3.6, 3.8, 0.0)
ELI = ((-2.6, 1.9, 0), 9.2, 3.7, 4.7, -0.2)
CAB = ((10.4, -1.9, 0), 3.8, 3.3, 3.3, 0.0)
ESC = ((7.4, 1.6, 0), 5.8, 2.2, 4.8, -0.2)                                # escudo plano montado sobre el tórax
# patas: raíz bajo el tórax, rodilla, tobillo y uña (adelante, arriba, lado)
PATAS = [((3.2, -2.8, 1.4), (6.8, -3.8, 3.4), (8.8, -7.2, 3.9), (9.8, -9.4, 4.0)),       # delante, hacia delante
         ((1.2, -3.4, 1.6), (2.8, -5.8, 4.2), (1.2, -9.4, 4.7), (-0.2, -11.0, 4.8)),     # en medio, colgando
         ((-0.8, -3.2, 1.6), (-3.8, -5.0, 4.0), (-7.6, -7.6, 4.5), (-9.8, -8.2, 4.6))]   # detrás, hacia atrás


def bicho(C, B, mat, rnd, luces, farol, polvo=None):
    x, y, s, giro, alabeo, picado, aleteo, plegado = B
    V = Vista(x, y, s, giro, alabeo, picado)
    M = MAT[mat]; det = s >= 0.55; grande = s >= 0.8
    polvo = [] if polvo is None else polvo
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
            # los últimos segmentos son el farol: cada uno con su anillo, núcleo blanco y sutura azul oscuro;
            # el segmento de antes recibe la luz por su borde trasero
            k = np.floor(seg)
            lit = m & (seg >= (3.0 if s >= 0.55 else 2.4))
            nuc = np.clip(1 - np.abs(fr - 0.55) * 2.2, 0, 1) * np.clip(0.5 + 0.5 * e.n[2], 0, 1)
            g = np.clip(0.38 + 0.12 * (k - 3) + 0.42 * nuc + 0.25 * I, 0, 1)
            col[lit] = C.color(g, M["luz"], dither=0.25)[lit]
            col[lit & (fr < 0.16)] = rgb(M["luz"][7])
            bor = m & (seg >= 2.2) & (seg < 3.0)
            tb = np.clip((seg - 2.2) / 0.8, 0, 1) * 0.7
            luzc = np.array(rgb(M["luz"][4]), float)
            col[bor] = (col[bor] * (1 - tb[bor, None]) + luzc * tb[bor, None]).astype(np.uint8)
            col[sut & ~lit] = rgb(M["coraza"][8])
            farol[lit] = True
            C.pieza(m, col, perfil=M["coraza"][-1])
        elif mat == "laton":
            # anillos de chapa de latón, cada uno con su canto claro delante y la junta en sombra violeta;
            # el último segmento es el farolillo de vidrio ámbar en una jaula de tres costillas
            Im = e.I(spec=1.0, brillo=26)
            Ib = np.clip(Im * (0.72 + 0.3 * np.sin(np.clip(fr / 0.85, 0, 1) * math.pi)), 0, 1)
            met = metal(C, Ib, e.n[1], M["laton"], dither=0, frio=0.4)
            col = C.color(np.clip(Iseg * 0.9, 0, 1), M["coraza"], dither=0.2)   # quitina violeta entre los anillos
            anillo = m & (fr < 0.4) & (seg > 0.6)
            col[anillo] = met[anillo]
            sombra = anillo & (Ib < 0.22)                                  # lo más hondo del latón vira al violeta
            col[sombra] = C.color(Ib * 1.6, M["coraza"], dither=0)[sombra]
            junta = m & (fr > 0.88) & (seg < 4.2)
            col[junta] = rgb(M["coraza"][8])
            labio = m & (fr < 0.1) & (seg > 0.9) & (seg < 4.2)
            col[labio] = metal(C, np.clip(Ib + 0.3, 0, 1), e.n[1], M["laton"], dither=0)[labio]
            vid = m & (seg >= 4.2)
            phi = np.arctan2(w2, w1)
            g = np.clip(0.95 - 0.9 * np.sqrt(((w0 + 0.75) / 0.4) ** 2 + (w1 / 1.0) ** 2), 0, 1)
            cv = C.color(np.clip(g * 0.6 + e.I(spec=1.2, brillo=30) * 0.5, 0, 1), M["vidrio"], dither=0)
            col[vid] = cv[vid]
            costilla = vid & (np.abs(((phi / (2 * math.pi) * 3) % 1) - 0.5) > 0.42) & (w0 > -0.93)
            col[costilla] = met[costilla]
            farol[vid & ~costilla] = True
            C.pieza(m, col, perfil=M["laton"][-1])
            if det:                                                        # remaches en el canto de cada anillo
                for k in ((1, 2, 3) if grande else (2,)):
                    wk = 1 - (k + 0.1) / 2.6
                    for a in np.linspace(-1.1, 1.1, 4 if grande else 3) + rnd.uniform(-0.15, 0.15):
                        r_ = math.sqrt(max(0, 1 - wk * wk))
                        px_, py_, cz = e.punto((wk, r_ * math.cos(a), r_ * math.sin(a)))
                        if cz > 0.3: remache(C, px_, py_, 0.75, M["laton"])
        else:
            # farolillo apagado y cegado de hollín: la mitad de atrás es una costra mate casi negra, sin brillo,
            # con el borde roto en grumos que se deshacen en polvillo
            n_ = ruido(rnd, 1.0); n2 = ruido(rnd, 0.7)
            holl = m & (seg >= 2.3 - (n_ - 0.5) * 1.4)
            borde_h = ndimage.binary_dilation(holl, iterations=2) & ~m & (n2 > 0.55)
            borde_h = ndimage.binary_opening(borde_h, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) | (borde_h & (n2 > 0.72))
            mm = m | borde_h
            hz = holl | borde_h
            col[sut & ~hz] = rgb(M["coraza"][8])
            Ib = C.I_borde(hz, R=1.6, spec=0.0)
            Ih = np.clip(Ib * 0.62 + (n2 - 0.5) * 0.4 + 0.05, 0, 0.8)
            col[hz] = C.color(Ih, M["hollin"], dither=0.5)[hz]
            grumo = hz & ~np.roll(np.roll(hz, 1, 0), 1, 1)                 # el canto de arriba a la izquierda de cada grumo, mate
            col[grumo] = rgb(M["hollin"][1])
            C.pieza(mm, col, perfil=M["hollin"][-1])
            costra(C, m & ~hz & (w0 > -0.4), e, rnd, 0.35)
            polvo.append(hz.copy())
    add(zc["abd"], abdomen)

    if mat == "laton":                                                     # aguijón cónico de acero en la punta
        t0 = cab_ - ax_ * ABD[1] * 0.86 + np.array([0, -0.9, 0]); t1 = cab_ - ax_ * (ABD[1] + 6.0) + np.array([0, -2.2, 0])
        p0, p1 = V.xy(*t0), V.xy(*t1); z1 = V.p(*t1)[2]
        def aguijon():
            m = C.capsula(p0, p1, max(1.1, 1.6 * s), 0.45)
            I = C.I_cil(p0, p1, max(1.1, 1.6 * s), spec=1.0, brillo=10)
            I = I * np.clip(1.15 - np.hypot(C.xx - p0[0], C.yy - p0[1]) / (6 * s + 1) * 0.3, 0, 1)
            C.pieza(m, metal(C, I, np.zeros_like(I) + 0.5, M["acero"], dither=0), perfil=M["acero"][-1])
            if det: remache(C, p0[0], p0[1], max(0.8, 1.2 * s), M["laton"])       # collar del aguijón
        add(zc["abd"] + (0.02 if z1 > zc["abd"] - 0.5 * s else -0.02), aguijon)

    # ---------- alas
    def ala(lado, f_):
        raiz = np.array([0.0, 2.8, 1.5 * lado])
        th = math.radians(aleteo + rnd.uniform(-4, 4)); be = 0.36
        span = np.array([-math.sin(be), math.sin(th) * math.cos(be), lado * math.cos(th) * math.cos(be)])
        ch = np.array([-1.0, 0, 0]); ch = ch - (ch @ span) * span; ch /= np.linalg.norm(ch)
        L_, A_ = 17.0, 5.6
        def Q(t, w): return V.xy(*(raiz + span * L_ * t + ch * A_ * w))
        def dib():
            # contorno de ala de insecto: estrecha en la raíz, se ensancha y acaba en punta redonda
            pts = [Q(0, -0.1), Q(0.22, -0.42), Q(0.55, -0.6), Q(0.86, -0.5), Q(1.0, -0.16), Q(0.97, 0.2),
                   Q(0.8, 0.46), Q(0.5, 0.56), Q(0.2, 0.36), Q(0, 0.12)]
            m = C.poly(curva(pts, 8))
            if m.sum() < 3: return
            r0 = np.array(Q(0, 0)); a = np.array(Q(1, 0)) - r0; b = np.array(Q(0, 1)) - r0
            dt = a[0] * b[1] - a[1] * b[0]
            if abs(dt) > 0.5:
                t = ((C.xx - r0[0]) * b[1] - (C.yy - r0[1]) * b[0]) / dt; w = ((C.yy - r0[1]) * a[0] - (C.xx - r0[0]) * a[1]) / dt
            else:
                t = np.hypot(C.xx - r0[0], C.yy - r0[1]) / (np.hypot(*a) + 1e-9); w = np.zeros_like(t)
            bd = ndimage.distance_transform_edt(m)
            # membrana: tinte claro con un reflejo en diagonal, y se ve lo que hay detrás
            refl = np.exp(-((t * 0.9 - w * 0.6 - 0.45) / 0.16) ** 2) * 0.35
            I = np.clip(0.22 - w * 0.12 + t * 0.06 + refl, 0, 1) * f_
            col = C.color(I, M["ala"], dither=0).astype(float)
            detras = m & (C.dueno >= 0); vacio = m & (C.dueno < 0)
            ver = 0.62                                                     # cuánto se ve el cuerpo de detrás
            col[detras] = col[detras] * (1 - ver) + C.rgb[detras] * ver
            a_prev = C.alfa.copy()
            opaco = np.zeros((C.h, C.w), bool)
            # nervios: costa gruesa por el borde de ataque y radios que salen de la raíz, con su lado de luz
            vena, somv = M["ala"][2], M["vena"]                            # nervio claro y su lado en sombra
            if mat == "laton": vena, somv = M["laton"][2], M["laton"][5]
            if mat == "hollin": vena, somv = M["ala"][1], M["hollin"][2]
            nerv = np.zeros((C.h, C.w), bool)
            radios = [[(0.02, -0.06), (0.4, -0.34), (0.8, -0.38), (0.98, -0.18)],
                      [(0.04, 0.02), (0.45, 0.04), (0.8, 0.12), (0.96, 0.2)],
                      [(0.05, 0.08), (0.35, 0.3), (0.62, 0.5)]]
            cruces = [[(0.56, -0.38), (0.6, 0.07)]]
            if s < 0.8: radios, cruces = radios[:2], []
            if s < 0.55: radios = radios[1:2]
            if f_ < 0.8: radios, cruces = radios[:1], []                  # la de detrás: solo el nervio principal
            estrecha = bd.max() < 3.3                                      # vista de canto: solo el canto y la membrana
            if estrecha: radios, cruces = [], []
            for v in radios + cruces:
                ps = curva([Q(*q) for q in v], 4, cerrada=False)
                for k_, (p_, q_) in enumerate(zip(ps, ps[1:])):
                    nerv |= C.capsula(p_, q_, 0.5)
            nerv &= m & (bd > 1.0)
            costa = m & (bd <= 1.0) & (w < -0.08) & ((t < 0.62) | ~estrecha)
            luzn = m & ~nerv & ~costa & np.roll(np.roll(nerv, 1, 0), 1, 1) & (bd > 1.0)    # sombra del nervio, abajo a la derecha
            col[nerv] = np.array(rgb(vena), float) * (f_ * 0.45 + 0.55)
            col[luzn] = col[luzn] * 0.4 + np.array(rgb(somv), float) * 0.6
            # costa: tubo de dos píxeles, canto claro fuera y su sombra dentro
            fuera = costa & (bd <= 1.0); dentro = costa & (bd > 1.0)
            if mat == "laton":
                col[fuera] = rgb(M["laton"][1 if f_ > 0.8 else 3]); col[dentro] = rgb(M["laton"][4])
            else:
                col[fuera] = rgb(M["ala"][0] if f_ > 0.8 else M["ala"][2]); col[dentro] = rgb(M["ala"][2] if f_ > 0.8 else M["ala"][3])
            # borde de fuga: fino y algo más oscuro
            fuga = m & (bd <= 1.0) & (w >= -0.08)
            col[fuga] = col[fuga] * 0.5 + np.array(rgb(M["ala"][3]), float) * 0.5
            opaco |= nerv | costa
            semi = m & (bd <= 1.0) & ~costa                                # borde de fuga, medio opaco
            if mat == "hollin":                                            # tiznones de hollín en el borde y la punta
                n_ = ruido(rnd, 1.3); zona = m & (((bd < 3.0) & (w > 0.05)) | (t > 0.78))
                tiz = zona & (n_ > np.quantile(n_[zona], 0.45)) if zona.any() else zona
                Iz = np.clip(0.35 + (n_ - 0.5) * 1.2, 0, 1)
                col[tiz] = C.color(Iz, M["hollin"], dither=0.4)[tiz]
                opaco |= tiz
            C.pieza(m, col.astype(np.uint8), perfil=M["ala"][-1])
            am = 0.32 if f_ > 0.8 else 0.24                                  # opacidad de la membrana sola
            C.alfa[vacio] = am
            C.alfa[detras] = np.clip(a_prev[detras] + (1 - a_prev[detras]) * am, 0, 1)
            C.alfa[m & (luzn | semi) & vacio] = am + 0.25
            C.alfa[m & opaco] = 1.0
            if mat == "laton" and det:                                     # remaches del armazón
                remache(C, *Q(0.04, -0.02), 0.9 * max(1, s), M["laton"])
                if s >= 0.8:
                    for q in ((0.45, -0.33), (0.5, 0.05)): remache(C, *Q(*q), 0.7, M["laton"])
        zr = V.p(*raiz)[2]
        return zr, dib
    cerca = 1 if V.cara(0, 0, 1) >= 0 else -1                             # la del otro lado, detrás y en sombra
    for rank, l in enumerate((-cerca, cerca)):
        zr, dib = ala(l, (0.68, 0.97)[rank])
        add(min(zr, zc["eli"] + 0.5) - 0.001 * (2 - rank), dib)

    # ---------- patas
    def pata(raiz, rod, tob, una, f_):
        p = [V.xy(*q) for q in (raiz, rod, tob, una)]
        rf, rt, ra = max(0.8, 1.2 * s), max(0.62, 0.85 * s), max(0.5, 0.6 * s)
        # de la punta a la raíz: cada tramo tapa el arranque del siguiente y le deja su sombra de contacto
        segs = [(p[2], p[3], ra, ra * 0.8), (p[1], p[2], rt, rt * 0.85), (p[0], p[1], rf, rf * 0.9)]
        def dib():
            for k, (a_, b_, r1, r2) in enumerate(segs):
                mm = C.capsula(a_, b_, r1, r2)
                if not mm.any(): continue
                I = C.I_cil(a_, b_, max(r1, 0.9), spec=0.9 if mat == "laton" else 0.4, brillo=14)
                I = I * (0.82 + 0.18 * (k / 2))                            # el tramo de la punta, algo más oscuro
                if mat == "laton": col = metal(C, np.clip(I * f_ + 0.04, 0, 1), np.zeros_like(I) + 0.4, M["patas"], dither=0)
                else: col = C.color(np.clip(I * f_ * 1.05 + 0.12 * f_, 0, 1), M["patas"], dither=0.1)
                C.pieza(mm, col, perfil=M["patas"][-2])
            if det:
                if mat == "laton":                                         # pernos de acero en las juntas
                    remache(C, p[1][0], p[1][1], max(0.75, 0.85 * s), M["acero"])
                    if s >= 0.8: remache(C, p[2][0], p[2][1], 0.7, M["acero"])
                else:
                    kx, ky = p[1]; C.px([(kx - 0.5, ky - 0.6)], M["patas"][1 if f_ > 0.8 else 3])   # brillo de la rodilla
                # uña: un gancho de dos píxeles en la punta
                (x2, y2), (x3, y3) = p[2], p[3]; L_ = math.hypot(x3 - x2, y3 - y2) + 1e-9
                C.px([(x3 + (x3 - x2) / L_ * 0.9, y3 + (y3 - y2) / L_ * 0.9)], M["patas"][-1])
            if mat == "hollin" and det:                                     # cerdas de la tibia, hacia atrás
                (ax0, ay0), (bx0, by0) = p[1], p[2]
                L_ = math.hypot(bx0 - ax0, by0 - ay0) + 1e-9; nx_, ny_ = (by0 - ay0) / L_, -(bx0 - ax0) / L_
                for t in (0.35, 0.7):
                    hx, hy = ax0 + (bx0 - ax0) * t + nx_ * 1.2 * s, ay0 + (by0 - ay0) * t + ny_ * 1.2 * s
                    C.px([(hx, hy)], M["patas"][-3])
        z = (V.p(*raiz)[2] + V.p(*rod)[2]) / 2
        return min(z, zc["tor"] + 0.29), dib
    if s >= 0.6:
        cerca_ = 1 if V.cara(0, 0, 1) >= 0 else -1
        for lado in (-cerca_, cerca_):
            lejos = lado != cerca_
            if lejos and s < 0.8: continue
            for k, (r_, k_, t_, u_) in enumerate(PATAS):
                if lejos and k == 1: continue                              # del otro lado asoman la de delante y la de atrás
                def mv(q, base, fac):
                    j = np.array([rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4), 0])
                    return np.array(base) + (np.array(q) - np.array(base)) * fac + j
                rr = np.array([r_[0], r_[1], r_[2] * lado])
                kk = mv([k_[0], k_[1], k_[2] * lado], rr, plegado); tt = mv([t_[0], t_[1], t_[2] * lado], rr, plegado)
                uu = mv([u_[0], u_[1], u_[2] * lado], rr, plegado)
                z, dib = pata(rr, kk, tt, uu, 0.55 if lejos else 1.0)
                add(z, dib)

    # ---------- tórax
    def torax():
        e = E["tor"]
        C.pieza(e.m, C.color(e.I(spec=0.3) * 0.82, M["coraza"]), perfil=M["coraza"][-1])
    add(zc["tor"] + 0.3, torax)
    if mat == "laton" and s >= 0.42:
        # engranajes montados por fuera: uno grande en el costado del tórax y otro que engrana con él en la cintura;
        # si el bicho se ve de frente o de espaldas, van en el lomo
        lado_ = 1 if V.cara(0, 0, 1) >= 0 else -1
        Lf, Lu, Ll = V.L[:2, 0] / s, V.L[:2, 1] / s, V.L[:2, 2] / s
        a_lado = abs(Lf[0] * Lu[1] - Lf[1] * Lu[0]); a_lomo = abs(Lf[0] * Ll[1] - Lf[1] * Ll[0])
        if a_lado >= 0.45 or a_lado >= a_lomo:
            ejes = (tuple(V.L[:2, 0]), tuple(V.L[:2, 1]))
            centros = [((0.4, -0.9, lado_ * 4.0), 4.2), ((-5.8, -2.0, lado_ * 4.2), 2.8)]
        else:
            ejes = (tuple(V.L[:2, 0]), tuple(V.L[:2, 2]))
            centros = [((-0.6, 5.9, 0.0), 3.8), ((-6.8, 4.0, lado_ * 0.8), 2.8)]
        if not grande: centros = centros[:1]
        g0 = rnd.uniform(0, 3)
        def engr():
            for k, (c3, r_) in enumerate(centros):
                gx, gy = V.xy(*c3); r_ = max(r_, (2.6 - 0.8 * k) / s)
                engranaje(C, gx, gy, r_, M, giro=g0 + k * 0.6, ejes=None, s=s)   # de cara: así se leen los dientes
        add(max(zc["tor"] + 0.3, zc["eli"] + 0.6, zc["abd"]) + 0.05, engr)

    # ---------- élitros
    def elitros():
        e = E["eli"]; w0, w1, w2 = e.w; m = e.m
        phi = np.arctan2(w2, w1)
        I = e.I(spec={"chispa": 0.55, "laton": 0.8, "hollin": 0.4}[mat], brillo=20) * (0.92 if mat != "hollin" else 1.05)
        if det: I = I * np.where(np.abs(((phi / math.pi * 6) % 1) - 0.5) > 0.42, 0.86, 1.0)   # estrías a lo largo
        col = C.color(I, M["coraza"], dither=0.3)
        rib = m & (w1 < -0.3) & (w1 > -0.64) & (w0 > -0.88) & (w0 < 0.92)
        if mat == "laton":
            # tres chapas de latón solapadas a lo largo del lomo: canto claro delante, junta en sombra detrás
            Im = e.I(spec=1.0, brillo=26)
            if det: Im = Im * np.where(np.abs(((phi / math.pi * 6) % 1) - 0.5) > 0.44, 0.88, 1.0)
            met = metal(C, np.clip(Im * 0.95 + 0.03, 0, 1), e.n[1], M["laton"], dither=0, frio=0.4)
            col = C.color(np.clip(I * 1.02, 0, 1), M["coraza"], dither=0.25)   # quitina de reflejos dorados
            cortes = (0.38, -0.3)
            placa = m & ((w0 >= cortes[0]) | (w0 < cortes[1]))            # chapas de latón delante y en la punta
            col[placa] = met[placa]
            sombra = placa & (Im < 0.2)
            col[sombra] = C.color(Im * 1.8, M["coraza"], dither=0)[sombra]
            for c_ in cortes:
                junta = m & (w0 < c_) & (w0 > c_ - 0.09)
                col[junta] = rgb(M["laton"][8])
                labio = m & (w0 >= c_) & (w0 < c_ + 0.08)
                col[labio] = metal(C, np.clip(Im + 0.35, 0, 1), e.n[1], M["laton"], dither=0)[labio]
            rib = m & (w1 < -0.3) & (w1 > -0.62) & (w0 > -0.9) & (w0 < 0.92)   # ribete: tira de bronce oscuro
            col[rib] = C.color(np.clip(I * 0.6 + 0.15, 0, 1), M["coraza"], dither=0)[rib]
            C.pieza(m, col, perfil=M["laton"][-1])
            if det:
                for c_ in cortes:                                          # remaches a lo largo de cada junta
                    for a in ((-0.8, 0.0, 0.8) if grande else (0.0,)):
                        wk = c_ + 0.06; r_ = math.sqrt(max(0, 1 - wk * wk))
                        px_, py_, cz = e.punto((wk, r_ * math.cos(a), r_ * math.sin(a)))
                        if cz > 0.25: remache(C, px_, py_, 0.75, M["laton"])
        else:
            col[rib] = C.color(np.clip(I * 0.8 + 0.2, 0, 1), M["ribete"], dither=0.2)[rib]
            C.pieza(m, col, perfil=M["coraza"][-1])
            if mat == "hollin": costra(C, m, e, rnd, 0.2)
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
        # ojos compuestos en semiesfera que asoman por debajo del escudo: solo se pinta lo que no tapan cabeza ni escudo
        e, es = E["cab"], E["esc"]
        for lado in (-1, 1):
            o = Elip(C, V, (11.6, -2.0, 2.3 * lado), 2.5, 2.6, 2.0)
            vis = o.m & ~(e.m & (e.z > o.z)) & ~(es.m & (es.z > o.z))
            if vis.sum() < 2: continue
            I = np.clip(o.I(spec=0.9, brillo=16) * 0.8 + 0.12, 0, 1)
            col = C.color(I, M["ojo"], dither=0.25)
            pp = vis & (o.n[2] > 0.985)                                    # pseudopupila: donde las facetas nos miran
            col[pp] = (col[pp] * 0.6 + np.array(rgb(M["pupila"])) * 0.4).astype(np.uint8)
            C.pieza(vis, col, perfil=M["ojo"][-1])
            if det:
                ys, xs = np.where(vis)
                k = np.argmax(I[ys, xs] - 0.03 * (xs + ys)); hx, hy = xs[k], ys[k]
                C.px([(hx, hy)], "#ffffff")                                 # brillo, y su reflejo más suave al lado
                if s >= 0.8 and vis[min(hy + 1, C.h - 1), hx]: C.px([(hx, hy + 1)], M["ojo"][1])
                # cuenca: el reborde de la cabeza alrededor del ojo, claro por arriba y en sombra por abajo
                cy_ = ys.mean()
                anillo = ndimage.binary_dilation(vis) & ~vis & e.m & (C.dueno >= 0) & (C.dueno < len(C.piezas) - 1)
                C.rgb[anillo & (C.yy < cy_)] = rgb(M["cabeza"][1])
                C.rgb[anillo & (C.yy >= cy_)] = rgb(M["cabeza"][-2])

    # ---------- escudo (pronoto)
    def escudo():
        # escudo plano: margen claro y algo translúcido, la mancha oscura en medio y el canto grueso por debajo
        e = E["esc"]; w0, w1, w2 = e.w; m = e.m
        I = e.I(spec=0.45 if mat != "hollin" else 0.1, brillo=14)
        col = C.color(I, M["escudo"], dither=0.3)
        rr = np.sqrt(w0 ** 2 + w2 ** 2)
        margen = m & (rr > 0.8) & (w1 > -0.1)
        col[margen] = C.color(np.clip(I * 0.75 + 0.3, 0, 1), M["escudo"], dither=0.2)[margen]
        surco = m & (rr > 0.7) & (rr <= 0.8) & (w1 > 0)
        col[surco] = C.color(np.clip(I * 0.6, 0, 1), M["escudo"], dither=0)[surco]
        canto = m & (w1 < -0.35)
        col[canto] = C.color(np.clip(I * 0.55, 0, 1), M["escudo"], dither=0.2)[canto]
        mancha = m & (w1 > 0.3) & (np.abs(w0 + 0.2) < 0.32) & (np.abs(w2) < 0.18 + 0.1 * (w0 < -0.2))
        col[mancha] = C.color(np.clip(I * 0.8, 0, 1), M["cabeza"], dither=0.2)[mancha]
        ven = margen & (w0 > 0.7) & (C.dueno >= 0)                         # el margen deja ver la cabeza de debajo
        col[ven] = (col[ven] * 0.65 + C.rgb[ven] * 0.35).astype(np.uint8)
        if mat == "laton":
            cuello = m & (w0 < -0.72)                                      # collar de latón por detrás
            met = metal(C, np.clip(e.I(spec=1.0, brillo=24) * 0.8 + 0.15, 0, 1), e.n[1], M["laton"], dither=0)
            col[cuello] = met[cuello]
        C.pieza(m, col, perfil=M["escudo"][-1])
        if mat == "laton" and det:
            for a in (-0.7, 0.0, 0.7):
                r_ = math.sqrt(1 - 0.82 ** 2)
                px_, py_, cz = e.punto((-0.82, r_ * math.cos(a), r_ * math.sin(a)))
                if cz > 0.25: remache(C, px_, py_, 0.75, M["laton"])
        if mat == "hollin": costra(C, m & ~mancha & (w0 < 0.2), e, rnd, 0.2)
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
    I = np.clip(C.I_borde(m, R=1.4, spec=0.0) * 0.55 + e.I() * 0.45, 0, 1) * 0.8
    C.pieza(m, C.color(I, HOLLIN["hollin"], dither=0.6), perfil=HOLLIN["hollin"][-1])
    lab = m & ~ndimage.binary_erosion(m) & (np.roll(~m, 1, 0) | np.roll(~m, 1, 1))    # labio claro arriba a la izquierda
    C.rgb[lab] = rgb(HOLLIN["hollin"][0])


# ---------------------------------------------------------------- el enjambre
def enjambre(mat, semilla):
    C = Lienzo(W, H); rnd = random.Random(semilla)
    luces = []; farol = np.zeros((H, W), bool)
    for B in sorted(BICHOS, key=lambda b: b[2]):
        i0 = bicho(C, B, mat, rnd, luces, farol)
        s = B[2]
        if s < 0.65:                                                       # los de atrás, apagados por la distancia
            m = (C.dueno >= i0) & (C.dueno < len(C.piezas)) & ~farol
            C.tinte(m, "#5e5874", min(0.26, (0.65 - s) * 0.9))           # bruma clara: se apagan pero se siguen leyendo
    if mat == "chispa": luz(C, luces, farol, "#62c4f4", 0.62); halo(C, luces, farol); arcos(C, rnd, luces)
    if mat == "laton": luz(C, luces, farol, "#ffc860", 0.16)
    fondo(C, rnd, mat)
    if mat == "hollin": humo(C, rnd); copos(C, rnd)
    return C


def luz(C, luces, farol, color, fuerza):
    """El farolillo de cada bicho tiñe lo que tiene cerca: su vientre, el canto de las alas, las patas y las vecinas."""
    L = np.zeros((C.h, C.w))
    for fx, fy, s, _ in luces:
        d = np.hypot(C.xx - fx, C.yy - fy) / (14 * s + 3)
        L = np.maximum(L, np.clip(1 - d, 0, 1) ** 1.3 * min(1.0, s + 0.2))
    m = (L > 0.02) & (C.dueno >= 0) & ~farol
    f = L * fuerza * np.where(C.alfa < 1, 0.35, 1.0)                       # la membrana apenas: la luz se queda en el canto
    f = f[m]
    C.rgb[m] = (C.rgb[m] * (1 - f[:, None]) + np.array(rgb(color)) * f[:, None]).astype(np.uint8)


def halo(C, luces, farol):
    """Resplandor del farol en el aire de alrededor: tramado azul que se apaga con la distancia."""
    from hd2 import BAYER
    def pinta(img):
        vacio = img[..., 3] == 0
        L = np.zeros((C.h, C.w))
        for fx, fy, s, _ in luces:
            if s < 0.5: continue
            d = np.hypot(C.xx - fx, C.yy - fy) / (7 * s + 2)
            L = np.maximum(L, np.clip(1 - d, 0, 1) * min(1.0, s))
        b = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        m1 = vacio & (L > 0.05) & (L * 0.9 > b)
        img[m1, :3] = rgb("#203c66"); img[m1, 3] = 255
        m2 = m1 & (L > 0.45); img[m2, :3] = rgb("#2e5c98")
    C.post.insert(0, pinta)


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
        a = rnd.uniform(0, 2 * math.pi); r = rnd.random() ** 0.9 if mat == "chispa" else math.sqrt(rnd.random())
        pts.append((cx + math.cos(a) * rx * r * 1.25, cy + math.sin(a) * ry * r * 1.4, r))

    def pinta(img):
        ocup = ndimage.binary_dilation(img[..., 3] > 0, iterations=2)
        for x, y, r in pts:
            xx, yy = int(x), int(y)
            if not (2 <= xx < C.w - 3 and 2 <= yy < C.h - 3) or ocup[yy, xx]: continue
            ocup[yy - 2:yy + 3, xx - 2:xx + 3] = True
            cerca = r < 0.55
            if mat == "chispa":
                # chispas lejanas de tamaños y brillos distintos, con su halo; más grandes cuanto más al centro
                tam = rnd.random() * (1.2 - r)
                if tam > 0.55:                                             # grande: 2x2 con halo tramado
                    for dx, dy, c in ((0, 0, "#ffffff"), (1, 0, "#a8e4ff"), (0, 1, "#a8e4ff"), (1, 1, "#62bcf0")):
                        img[yy + dy, xx + dx, :3] = rgb(c); img[yy + dy, xx + dx, 3] = 255
                    for dx, dy in ((-1, 0), (0, -1), (2, 1), (1, 2), (-1, 1), (2, 0)):
                        if img[yy + dy, xx + dx, 3] == 0 and (dx + dy) % 2 == 0:
                            img[yy + dy, xx + dx, :3] = rgb("#244a7a"); img[yy + dy, xx + dx, 3] = 255
                elif tam > 0.25:                                           # media: núcleo y dos píxeles de halo
                    img[yy, xx, :3] = rgb("#e4f8ff"); img[yy, xx, 3] = 255
                    for dx, dy in ((1, 0), (0, 1)):
                        img[yy + dy, xx + dx, :3] = rgb("#2e6aa8"); img[yy + dy, xx + dx, 3] = 255
                else:                                                      # pequeña y apagada
                    img[yy, xx, :3] = rgb("#62bcf0" if tam > 0.12 else "#3486d0"); img[yy, xx, 3] = 255
            elif cerca:
                # un bichito lejano: cuerpo de dos píxeles y el ala que brilla encima
                cu, al = ("#5e4630", "#c8a860") if mat == "laton" else ("#2a2630", "#6a6476")
                if not cerca: cu, al = ("#4a3c34", "#8a7450") if mat == "laton" else ("#2e2a36", "#4e4a5a")
                img[yy, xx, :3] = rgb(cu); img[yy, xx + 1, :3] = rgb(cu); img[yy, xx, 3] = img[yy, xx + 1, 3] = 255
                img[yy - 1, xx + 1, :3] = rgb(al); img[yy - 1, xx + 1, 3] = 255
    C.post.append(pinta)


def humo(C, rnd):
    """Humo que dejan las moscas: una voluta que nace densa y oscura en la punta del abdomen, se enrosca,
    se abre, se aclara y se deshace en tramado al alejarse."""
    from hd2 import BAYER
    D = np.zeros((H, W)); U = np.ones((H, W))                               # densidad y lo lejos que está (0..1)
    for x, y, s, giro, alabeo, picado, aleteo, _ in BICHOS:
        if s < 0.55: continue
        V = Vista(x, y, s, giro, alabeo, picado)
        ax_ = np.array([math.cos(ABD[4]), math.sin(ABD[4]), 0])
        t0 = V.xy(*(np.array(ABD[0]) - ax_ * ABD[1] * 0.92))
        t1 = V.xy(*(np.array(ABD[0]) - ax_ * ABD[1] * 2.0))
        dx, dy = t1[0] - t0[0], t1[1] - t0[1]; L_ = math.hypot(dx, dy)
        if L_ < 0.3 * s * ABD[1]: dx, dy, L_ = 1.0, -0.3, 1.04           # de frente o de espaldas: el humo sube
        dx, dy = dx / L_, dy / L_ - 0.25; L_ = math.hypot(dx, dy); dx, dy = dx / L_, dy / L_
        fase = rnd.uniform(0, 6); gira = rnd.choice((-1, 1)); largo = 27 * s
        n = 40
        for k in range(n):
            u = k / (n - 1); d = u * largo
            o = gira * math.sin(u * 5.0 + fase) * (0.5 + u * 3.2) * s     # se enrosca y se abre
            cx_ = t0[0] + dx * d - dy * o; cy_ = t0[1] + dy * d + dx * o - u * 3 * s
            r = (1.9 + u * 4.6) * s
            g = np.exp(-((C.xx - cx_) ** 2 + ((C.yy - cy_) * 1.15) ** 2) / (r * r)) * (1 - u) ** 0.9
            mej = g > D
            D = np.where(mej, g, D); U = np.where(mej, u, U)
    n_ = ruido(rnd, 1.4)
    D = D * (0.55 + 0.9 * n_)                                               # jirones: el humo no es liso
    RAMPA = ["#423e4c", "#4a4655", "#534f5f", "#5d5969", "#696576", "#767283", "#858191"]
    grano = ruido(rnd, 0.45)                                                # umbral con grano, para que el tramado no sea un damero

    def pinta(img):
        vacio = img[..., 3] == 0
        b = BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]
        m = vacio & (D > 0.07) & (D * 1.5 > (b * 0.5 + grano * 0.5) * 0.9 + 0.06)   # cuanto menos denso, más tramado
        # oscuro y denso junto al abdomen, más claro al alejarse; la parte de arriba de cada jirón coge algo de luz
        lit = np.roll(D, 1, 0) < D * 0.92
        idx = np.clip(U * 4.5 + (1 - np.clip(D, 0, 1)) * 1.5 + lit * 1.0, 0, len(RAMPA) - 1).astype(int)
        cols = np.array([rgb(c) for c in RAMPA])[idx]
        img[m, :3] = cols[m]; img[m, 3] = 255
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
        bx, by = V.xy(-13.5, -4.2, 0); caida = []; xx, yy = bx, by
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
