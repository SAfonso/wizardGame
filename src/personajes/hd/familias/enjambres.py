# Familia de los enjambres (128x104): una nube de bichos que vuelan todos juntos hacia la izquierda, alto, sin suelo.
# Que son muchos es la pista de su tipo (Explosión), así que hay siete bichos grandes delante y otros más
# pequeños detrás, todos con la misma anatomía de perfil: cabeza con ojo compuesto, antenas, piezas de la boca,
# escudo, coraza, abdomen por segmentos, dos alas de membrana con venas y seis patas de dos tramos con uña.
# Un solo dibujo (posiciones, tamaños, inclinaciones, anatomía) y, encima, el material de cada uno:
#   C27        Luciérnagas de chispa: quitina violeta oscura, escudo naranja, farolillo azul que alumbra y arcos entre ellas.
#   V_AVISPAS  Avispas mecánicas: chapas de latón remachadas, franjas de bronce, engranaje en el abdomen, aguijón y ojo de rubí.
#   V_MOSCAS   Moscas de hollín: hollín mate con pelillos, ojo compuesto de brasa apagada, alas ahumadas y grumos de hollín.
import numpy as np, random, math
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
from villanos_hd import curva, ojo, plano_color

W, H = 128, 104
# (x, y, escala, inclinación): el origen es la raíz de las alas; la inclinación positiva baja el morro
BICHOS = [(26, 27, 0.95, -0.08), (80, 21, 1.05, 0.06), (47, 53, 1.25, -0.04), (99, 55, 1.0, 0.1),
          (21, 81, 0.9, 0.04), (68, 83, 1.1, -0.1), (109, 89, 0.8, 0.0)]
LEJOS = [(56, 12, 0.5, 0.1), (113, 33, 0.48, -0.12), (13, 52, 0.5, 0.06), (40, 94, 0.44, -0.08),
         (86, 95, 0.4, 0.12), (108, 11, 0.4, 0.0), (10, 15, 0.4, -0.1)]
FONDO = "#2a2638"                                                         # hacia donde se apagan los de atrás

# ---------------------------------------------------------------- materiales
CHISPA = {
    "coraza": tonos(["#d4c8e4", "#9c8eb8", "#6e6290", "#4c4268", "#322a48", "#201a30", "#120e1c"], 10),
    "escudo": tonos(["#ffd0a0", "#f0a06a", "#d07444", "#a24e32", "#6e3026", "#401a1a"], 9),
    "cabeza": tonos(["#8a7c98", "#5e5270", "#40384e", "#2a2436", "#18141f"], 7),
    "patas": tonos(["#b4a8c4", "#857898", "#5e5274", "#40385a", "#28223a", "#18141f"], 8),
    "ala": tonos(["#f4f8ff", "#d4deee", "#aab8d0", "#8492b0", "#5e6a8a"], 7),
    "vena": "#465270",
    "ojo": ["#7a8cb8", "#4e5c88", "#2e365a", "#1a1e36", "#0e1020"],
    "pupila": "#06060e",
    "luz": tonos(["#ffffff", "#e4f8ff", "#a8e4ff", "#62bcf0", "#3486d0", "#1e528e", "#14304e"], 10),
}
LATON = {
    "coraza": tonos(["#fff6c8", "#f4d27a", "#d8a646", "#ae7a2a", "#7e521a", "#50320e", "#2c1a06"], 10),
    "bronce": tonos(["#8a6a48", "#5c3e24", "#3c2412", "#26160a", "#140a04"], 8),
    "acero": tonos(["#e8ecf4", "#b0b6c6", "#7c8296", "#545a6c", "#343846", "#1e2028"], 8),
    "patas": tonos(["#ffeeb0", "#e0b45a", "#b07e30", "#7a5018", "#46280a"], 7),
    "ala": tonos(["#fffae8", "#f4e8c6", "#dcc89a", "#b49c70", "#86704c"], 7),
    "vena": "#8a5e20",
    "ojo": ["#ffd8d0", "#ff8070", "#d83040", "#8e1426", "#4a0a16"],
    "pupila": "#2a040a",
}
HOLLIN = {
    "coraza": tonos(["#d4ccdc", "#a69cb4", "#7c7290", "#5a5270", "#3e3852", "#28243a", "#16131f"], 10),
    "patas": tonos(["#948aa4", "#6a6080", "#4a4258", "#2e2a3a", "#18151f"], 7),
    "ala": tonos(["#cec6c4", "#a69c9a", "#80767a", "#605860", "#423c48"], 7),
    "vena": "#2e2a3a",
    "ojo": ["#ffb48c", "#e8643e", "#b03224", "#701a1a", "#3e0c12"],
    "pupila": "#24080a",
    "grumo": tonos(["#8e8698", "#686076", "#4a4458", "#332e3e", "#211d2a"], 8),
}


class Lienzo(Comp):
    """Comp con efectos de luz que se pintan después de la tinta, solo sobre el vacío (por detrás de los bichos)."""
    def __init__(self, w, h):
        super().__init__(w, h); self.post = []

    def final(self, sombras=True):
        img = super().final(sombras)
        for f in self.post: f(img)
        return img


def translucido(C, m, col, f=0.4):
    """Membrana: deja ver lo que ya hay pintado detrás."""
    det = m & (C.dueno >= 0)
    col = col.copy(); col[det] = (col[det] * (1 - f) + C.rgb[det] * f).astype(np.uint8)
    return col


def engranaje(C, gx, gy, r, M):
    """Rueda dentada de latón: dientes, cara plana con bisel, radios con huecos y eje de acero."""
    ang = np.arctan2(C.yy - gy, C.xx - gx); dist = np.hypot(C.xx - gx, C.yy - gy)
    n = 8 if r > 4 else 6
    dientes = np.cos(ang * n + 0.4) > 0.0
    rueda = (dist < r * 0.76) | ((dist < r) & dientes)
    cara = np.clip(0.7 - ((C.xx - gx) + (C.yy - gy)) / (r * 3.0), 0, 1)                 # cara plana, más clara arriba a la izquierda
    canto = dist > r * 0.76                                                # los dientes, un tono más oscuros que la cara
    bisel = (dist > r * 0.76 - 1.0) & ~canto
    col = C.color(np.clip(np.where(canto, cara * 0.85 + 0.15, np.where(bisel, cara * 0.35 + 0.05, cara * 0.9)), 0, 1), M["coraza"], dither=0)
    huecos = rueda & (dist < r * 0.56) & (dist > max(1.0, r * 0.3)) & (np.cos(ang * 4 + 0.4) < -0.45)   # entre los radios
    col[huecos] = rgb("#2a1808")
    eje = dist < max(0.8, r * 0.26)
    col[eje] = C.color(C.I_esfera(gx - 0.4, gy - 0.4, max(1, r * 0.3), max(1, r * 0.3), spec=1), M["acero"], dither=0)[eje]
    C.pieza(rueda, col, perfil=M["bronce"][-1])
    return rueda


# ---------------------------------------------------------------- un bicho de perfil
def bicho(C, x, y, s, a, mat, rnd):
    M = {"chispa": CHISPA, "laton": LATON, "hollin": HOLLIN}[mat]
    ca, sa = math.cos(a), math.sin(a)
    def P(dx, dy): return (x + s * (dx * ca - dy * sa), y + s * (dx * sa + dy * ca))
    def E(dx, dy, rx, ry, rot=0.0):
        cx, cy = P(dx, dy); return C.elipse(cx, cy, max(0.7, rx * s), max(0.7, ry * s), rot + a)
    def R(r): return max(0.62, r * s)
    i0 = len(C.piezas)

    # alas: nacen de debajo de la coraza; la del otro lado, más atrás y en sombra
    def ala(raiz, ang, largo, ancho, f, rasgada=False):
        rx_, ry_ = P(*raiz)
        ux, uy = math.cos(ang + a), math.sin(ang + a); vx, vy = -uy, ux
        L_, A_ = largo * s, ancho * s
        def Q(t, w): return (rx_ + ux * L_ * t + vx * A_ * w, ry_ + uy * L_ * t + vy * A_ * w)
        pts = [Q(0, -0.25), Q(0.3, -0.62), Q(0.7, -0.6), Q(0.95, -0.32), Q(1.0, 0.05), Q(0.88, 0.42), Q(0.55, 0.58), Q(0.2, 0.4), Q(0, 0.25)]
        if rasgada: pts[5] = Q(0.84, 0.28); pts[6] = Q(0.6, 0.5)
        m = C.poly(curva(pts, 8))
        if not m.any(): return m
        t = ((C.xx - rx_) * ux + (C.yy - ry_) * uy) / L_; w = ((C.xx - rx_) * vx + (C.yy - ry_) * vy) / A_
        # membrana: más clara hacia el borde de ataque (mira a la luz) y hacia la punta, translúcida
        I = np.clip(0.62 - w * 0.28 + t * 0.12, 0, 1) * f
        col = translucido(C, m, C.color(I, M["ala"], dither=0.12), 0.32)
        C.pieza(m, col, perfil=M["ala"][-1])
        # venas: la costa por el borde de ataque, con su brillo por dentro, y dos que se abren hacia la punta
        C.trazo(curva([Q(0.02, -0.28), Q(0.3, -0.52), Q(0.68, -0.5), Q(0.9, -0.3)], 4, cerrada=False), M["vena"], solo=m)
        if s > 0.6: C.trazo(curva([Q(0.08, -0.12), Q(0.34, -0.34), Q(0.62, -0.36)], 4, cerrada=False), M["ala"][0], solo=m)
        C.trazo(curva([Q(0.06, 0.0), Q(0.45, -0.05), Q(0.86, 0.06)], 4, cerrada=False), M["vena"], solo=m)
        if s > 0.6: C.trazo(curva([Q(0.12, 0.12), Q(0.38, 0.28), Q(0.6, 0.48)], 4, cerrada=False), M["vena"], solo=m)
        return m

    rasg = mat == "hollin"
    ala((0.4, -2.2), -1.2, 17.0, 5.4, 0.62, rasg)                  # la de atrás
    if mat == "laton":                                                     # marco de latón de la de atrás
        pass
    alas_delante = []

    # patas del otro lado: en sombra, asoman por debajo del cuerpo
    def pata(raiz, rod, pie, f, r0):
        # muslo, tibia y tarso de una sola pieza; el tarso se dobla hacia delante y acaba en uña
        tarso = (pie[0] - 1.8, pie[1] + 0.5)
        segs = [(P(*raiz), P(*rod), R(r0), R(r0 * 0.85)), (P(*rod), P(*pie), R(r0 * 0.85), R(r0 * 0.6)), (P(*pie), P(*tarso), R(r0 * 0.55), R(r0 * 0.45))]
        m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
        for a_, b_, r_0, r_1 in segs:
            mm = C.capsula(a_, b_, r_0, r_1); Ii = C.I_cil(a_, b_, max(r_0, r_1, 1.0), spec=0.6 if mat == "laton" else 0.3)
            I[mm & ~m] = Ii[mm & ~m]; I[mm & m] = np.maximum(I[mm & m], Ii[mm & m]); m |= mm
        C.pieza(m, C.color(np.clip(I * f, 0, 1), M["patas"], dither=0.1), perfil=M["patas"][-1])
        px_, py_ = P(*pie); kx, ky = P(*rod)
        C.px([P(tarso[0] - 0.6, tarso[1] + 0.6)], M["patas"][-2])           # uña
        if s > 0.55: C.px([(kx - 0.4, ky - 0.6)], M["patas"][1])           # brillo de la rodilla
        if mat == "laton" and s > 0.6:                                     # rótula de bola
            C.pieza(C.elipse(kx, ky, R(1.1), R(1.1)), C.color(C.I_esfera(kx - 0.4, ky - 0.4, R(1.1), R(1.1), spec=0.8) * f, M["patas"], dither=0))
        if mat == "hollin" and s > 0.6:                                    # pelillos en la tibia
            for t in (0.35, 0.7):
                hx = kx + (px_ - kx) * t; hy = ky + (py_ - ky) * t
                C.px([(hx + 1, hy)], M["patas"][0 if t < 0.5 else 1])
    PATAS = [((-4, 2.6), (-7.4, 4.6), (-8.4, 7.6)), ((-1, 3.0), (-0.6, 6.6), (1.4, 9.0)), ((2, 2.8), (6.0, 5.2), (9.0, 7.4))]
    for raiz, rod, pie in PATAS[1:]:
        pata((raiz[0] + 2.2, raiz[1] - 0.6), (rod[0] + 2.4, rod[1] - 1.0), (pie[0] + 2.6, pie[1] - 1.4), 0.68, 0.8)

    # abdomen: segmentos que se estrechan hacia la punta, que cae un poco
    abd_c, abd_r, abd_rot = (8.2, 1.8), (7.6, 4.3), 0.16
    abd = E(*abd_c, *abd_r, abd_rot)
    ax, ay = P(*abd_c); ux, uy = math.cos(a + abd_rot), math.sin(a + abd_rot)
    u = ((C.xx - ax) * ux + (C.yy - ay) * uy) / (abd_r[0] * s)             # -1 junto al tórax, +1 en la punta
    v = ((C.xx - ax) * -uy + (C.yy - ay) * ux) / (abd_r[1] * s)
    seg = (u + 1) * 2.6                                                    # unos cinco segmentos
    fr = seg - np.floor(seg)
    Iab = C.I_esfera(ax - abd_r[0] * s * 0.2, ay - abd_r[1] * s * 0.3, abd_r[0] * s * 1.15, abd_r[1] * s * 1.15, spec=0.25)
    Iseg = np.clip(Iab * (0.78 + 0.3 * np.sin(fr * math.pi)), 0, 1)        # cada segmento abombado
    sutura = abd & (fr < 0.24) & (u > -0.75)
    linterna = None
    if mat == "chispa":
        # farolillo: los tres segmentos de la punta brillan por sí mismos, más en el centro
        linterna = abd & (u > -0.05)
        col = C.color(np.clip(Iseg * 0.9, 0, 1), M["coraza"], dither=0.3)
        g = np.clip(1.15 - np.sqrt(((u - 0.5) / 0.75) ** 2 + (v / 1.1) ** 2) * 0.75 + (Iab - 0.5) * 0.35, 0, 1)
        g = np.clip(g * (0.82 + 0.22 * np.sin(fr * math.pi)), 0, 1)
        col[linterna] = C.color(g, M["luz"], dither=0.35)[linterna]
        C.pieza(abd, col, perfil=M["coraza"][-1])
        C.rgb[sutura & linterna] = rgb(M["luz"][5])
        C.rgb[sutura & ~linterna] = rgb(M["coraza"][-2])
        bord = linterna & ~ndimage.binary_erosion(linterna) & (v > 0.2)
        C.rgb[bord] = rgb(M["luz"][4])
    elif mat == "laton":
        # franjas: latón y bronce oscuro alternos, cada anillo con su cilindro
        franja = (np.floor(seg).astype(int) % 2 == 1)
        col = C.color(np.clip(Iseg * 1.05, 0, 1), M["coraza"], dither=0.25)
        colb = C.color(np.clip(Iseg * 0.95, 0, 1), M["bronce"], dither=0.25)
        col[franja] = colb[franja]
        C.pieza(abd, col, perfil=M["coraza"][-1])
        C.rgb[sutura] = rgb(M["bronce"][-1])
        C.rgb[abd & (fr > 0.84) & (u > -0.75) & ~franja & (v < 0)] = rgb(M["coraza"][1])     # canto con luz de cada chapa
        if s > 0.6:                                                        # remaches en las franjas de latón
            for k in range(6):
                uk = -1 + (k + 0.55) / 2.6
                if k % 2 == 0 and -0.8 < uk < 0.85:
                    rx_ = ax + ux * uk * abd_r[0] * s - uy * -0.55 * abd_r[1] * s
                    ry_ = ay + uy * uk * abd_r[0] * s + ux * -0.55 * abd_r[1] * s
                    C.px([(rx_, ry_)], M["coraza"][0]); C.px([(rx_ + 0.7, ry_ + 0.9)], M["coraza"][7])
    else:
        col = C.color(np.clip(Iab * 0.9 + 0.08 * np.sin(fr * math.pi), 0, 1), M["coraza"], dither=0.45)
        C.pieza(abd, col, perfil=M["coraza"][-1])
        C.rgb[sutura & (fr < 0.12)] = rgb(M["coraza"][6])
        # brillo grasiento y apagado del hollín, y pelillos por el lomo
        C.rgb[abd & (np.abs(v + 0.55) < 0.1) & (u > -0.6) & (u < 0.5) & (fr > 0.3)] = rgb(M["coraza"][2])
    # aguijón de acero de la avispa, saliendo de la punta
    if mat == "laton":
        t0 = P(abd_c[0] + abd_r[0] * 0.86, abd_c[1] + 1.3); t1 = P(abd_c[0] + abd_r[0] + 4.2, abd_c[1] + 2.6)
        m = C.capsula(t0, t1, R(1.1), 0.45)
        C.pieza(m, C.color(C.I_cil(t0, t1, R(1.1), spec=0.9), M["acero"], dither=0), perfil=M["acero"][-1])
        C.px([t1], M["acero"][1])
    if mat == "hollin":
        for k in range(int(10 * s)):                                       # cerdas que asoman por el borde
            t = rnd.uniform(-0.6, 0.9); side = -1 if rnd.random() < 0.6 else 1
            bx = ax + ux * t * abd_r[0] * s - uy * side * abd_r[1] * s * 0.98
            by = ay + uy * t * abd_r[0] * s + ux * side * abd_r[1] * s * 0.98
            C.px([(bx, by)], M["coraza"][3 if side < 0 else 6])

    # patas de este lado: la raíz la tapa el tórax
    for raiz, rod, pie in PATAS:
        pata(raiz, rod, pie, 1.0, 1.25)

    # tórax por debajo de la coraza, que tapa la raíz de las patas
    tor = E(-1.5, 1.3, 5.2, 3.6)
    tx, ty = P(-1.5, 1.3)
    C.pieza(tor, C.color(C.I_esfera(tx - 1.5 * s, ty - 1.4 * s, 5.6 * s, 4.2 * s, spec=0.3) * 0.8, M["coraza"]), perfil=M["coraza"][-1])

    # el ala de este lado, también nace de debajo de la coraza
    ala((1.6, -2.4), -0.74, 18.0, 5.6, 0.95, rasg)

    # coraza: los élitros entreabiertos (luciérnaga), la chapa del lomo (avispa) o la joroba del tórax (mosca)
    el_c, el_r, el_rot = (2.6, -1.9), (9.2, 3.7), -0.2
    if mat == "hollin": el_c, el_r, el_rot = (0.4, -1.2), (6.6, 4.6), -0.1
    if mat == "laton": el_c, el_r, el_rot = (1.0, -1.5), (7.4, 3.7), -0.14
    if mat == "laton":                                                     # el engranaje sale de dentro del lomo: se pinta antes
        gx, gy = P(el_c[0] - 3.0, el_c[1] - 3.2)
        engranaje(C, gx, gy, max(2.0, 4.4 * s), M)
    el = E(*el_c, *el_r, el_rot)
    ex, ey = P(*el_c)
    eux, euy = math.cos(a + el_rot), math.sin(a + el_rot)
    eu = ((C.xx - ex) * eux + (C.yy - ey) * euy) / (el_r[0] * s); ev = ((C.xx - ex) * -euy + (C.yy - ey) * eux) / (el_r[1] * s)
    spec = {"chispa": 0.8, "laton": 1.0, "hollin": 0.3}[mat]
    Iel = C.I_esfera(ex - el_r[0] * s * 0.25, ey - el_r[1] * s * 0.35, el_r[0] * s * 1.1, el_r[1] * s * 1.25, spec=spec, brillo=16)
    if mat == "laton": Iel = np.clip(Iel + np.clip(ev - 0.45, 0, 1) * 0.35, 0, 1)                # luz rebotada en el canto de abajo
    C.pieza(el, C.color(Iel, M["coraza"], dither=0.3), perfil=M["coraza"][-1])
    if mat == "laton":                                                     # ranura por donde sale el engranaje
        C.rgb[el & ~ndimage.binary_erosion(el) & C.elipse(gx, gy, 4.4 * s + 1.5, 4.4 * s + 1.5)] = rgb(M["bronce"][5])
    if mat == "chispa":
        C.rgb[el & (ev > 0.55) & (ev < 0.85) & (eu > -0.75) & (eu < 0.9)] = rgb("#d8c89a")     # ribete pálido del élitro
        C.rgb[el & (ev >= 0.85) & (eu > -0.75) & (eu < 0.9)] = rgb("#8a7a5c")
        C.trazo([P(el_c[0] - 6, el_c[1] - 2.2), P(el_c[0] - 1, el_c[1] - 3.1), P(el_c[0] + 4, el_c[1] - 2.8)], M["coraza"][1], solo=el)   # brillo
        ys, xs = np.where(el & (ev > -0.4) & (ev < 0.45))
        for _ in range(int(8 * s * s)):                                    # punteado de la quitina
            k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], M["coraza"][7])
        C.trazo([P(el_c[0] - 8, el_c[1] - 0.6), P(el_c[0] + 2, el_c[1] - 1.0), P(el_c[0] + 8.6, el_c[1] - 0.2)], M["coraza"][6], solo=el)   # sutura
    elif mat == "laton":
        C.trazo([P(el_c[0] - 8, el_c[1] - 0.4), P(el_c[0] + 1, el_c[1] - 0.6), P(el_c[0] + 8.6, el_c[1] + 0.2)], M["coraza"][7], solo=el)  # junta de chapas
        C.trazo([P(el_c[0] - 8, el_c[1] + 0.4), P(el_c[0] + 1, el_c[1] + 0.3), P(el_c[0] + 8.6, el_c[1] + 1.1)], M["coraza"][2], solo=el)
        C.trazo([P(el_c[0] - 5, el_c[1] - 2.4), P(el_c[0] + 1, el_c[1] - 3.1), P(el_c[0] + 5, el_c[1] - 2.7)], "#fffbe6", solo=el)       # brillo especular
        if s > 0.6:
            for k in (-5.5, -1.5, 2.5, 6.5):                               # remaches a lo largo de la junta
                rx_, ry_ = P(el_c[0] + k, el_c[1] + 1.6 + k * 0.08)
                C.pieza(C.elipse(rx_, ry_, R(0.95), R(0.95)), C.color(C.I_esfera(rx_ - 0.4, ry_ - 0.4, R(0.95), R(0.95), spec=1.0), M["coraza"], dither=0))
    else:
        # joroba del tórax de la mosca: rayas oscuras a lo largo y pelillos de hollín
        for dv in (-0.35, 0.15):
            C.rgb[el & (np.abs(ev - dv) < 0.17) & (eu > -0.85) & (eu < 0.7)] = rgb(M["coraza"][7])
        ys, xs = np.where(el)
        for _ in range(int(26 * s * s)):
            k = rnd.randrange(len(xs)); xk, yk = xs[k], ys[k]
            C.px([(xk, yk)], M["coraza"][1] if (xk - ex) + (yk - ey) < -2 else M["coraza"][6])
        for k in range(int(9 * s)):                                        # cerdas del lomo, contra la luz
            t = rnd.uniform(-0.8, 0.8)
            bx = ex + eux * t * el_r[0] * s + euy * el_r[1] * s * 0.96 * math.sqrt(max(0, 1 - t * t))
            by = ey + euy * t * el_r[0] * s - eux * el_r[1] * s * 0.96 * math.sqrt(max(0, 1 - t * t))
            C.px([(bx, by - 0.6)], M["coraza"][2])

    # cabeza (detrás del escudo), ojo compuesto, boca y antenas
    hc = (-10.0, 1.4)
    for d, f in ((1.6, 0.6), (0.0, 1.0)):                                  # antenas: la de atrás primero
        base = (hc[0] - 0.8 + d, hc[1] - 2.2)
        if mat == "hollin":
            pts = [base, (base[0] - 2.2, base[1] - 1.8), (base[0] - 3.4, base[1] - 1.0)]       # antena corta con arista
        else:
            pts = [base, (base[0] - 2.6, base[1] - 3.0), (base[0] - 4.6, base[1] - 6.0), (base[0] - 5.6, base[1] - 9.0)]
        pts = [P(*p) for p in pts]
        ram = M["patas"]
        # una pieza de alambre o de quitina, con anillos que marcan los artejos
        pts = curva(pts, 6, cerrada=False)
        m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
        for k, (p0, p1) in enumerate(zip(pts, pts[1:])):
            r_ = R(0.75 - 0.25 * k / len(pts))
            mm = C.capsula(p0, p1, r_); Ii = C.I_cil(p0, p1, max(1.0, r_), spec=0.5)
            I[mm & ~m] = Ii[mm & ~m]; m |= mm
        C.pieza(m, C.color(np.clip(I * f * 0.8 + 0.2 * f, 0, 1), ram, dither=0), perfil=ram[-1])
        if s > 0.6:
            for p_ in pts[3::4]: C.px([p_], ram[1] if f > 0.8 else ram[4])
        tip = pts[-1]
        if mat == "laton":                                                 # bolita de latón en la punta del alambre
            C.pieza(C.elipse(tip[0], tip[1], R(1.2), R(1.2)), C.color(C.I_esfera(tip[0] - 0.4, tip[1] - 0.4, R(1.2), R(1.2), spec=1) * f, M["coraza"], dither=0), perfil=M["coraza"][-1])
        elif mat == "hollin":
            C.trazo([tip, (tip[0] - 2 * s, tip[1] - 1.5 * s)], M["patas"][2])
    # piezas de la boca: palpos (luciérnaga), pinzas de acero (avispa), trompa (mosca)
    if mat == "hollin":
        p0, p1 = P(hc[0] + 0.4, hc[1] + 2.4), P(hc[0] - 0.4, hc[1] + 6.4)
        C.pieza(C.capsula(p0, p1, R(0.95), R(0.8)), C.color(C.I_cil(p0, p1, R(1), spec=0.3), M["patas"], dither=0), perfil=M["patas"][-1])
        C.pieza(E(hc[0] - 0.8, hc[1] + 6.8, 1.7, 1.0), C.color(C.I_esfera(*P(hc[0] - 1.2, hc[1] + 6.4), R(1.7), R(1.1), spec=0.3), M["patas"], dither=0), perfil=M["patas"][-1])
    else:
        ram = M["acero"] if mat == "laton" else M["patas"]
        for d in (0.9, 0.0):
            p0, p1 = P(hc[0] - 1.4 + d, hc[1] + 1.8), P(hc[0] - 3.2 + d, hc[1] + 3.9)
            C.pieza(C.capsula(p0, p1, R(0.9), R(0.55)), C.color(C.I_cil(p0, p1, R(0.9), spec=0.6) * (0.65 if d else 1), ram, dither=0), perfil=ram[-1])
    hx, hy = P(*hc)
    ramc = M["cabeza"] if mat == "chispa" else M["coraza"]
    cab = E(*hc, 4.0, 3.6)
    C.pieza(cab, C.color(C.I_esfera(hx - 1.3 * s, hy - 1.3 * s, 4.4 * s, 4.0 * s, spec=0.5 if mat != "hollin" else 0.1), ramc), perfil=ramc[-1])
    # escudo sobre la nuca: el pronoto naranja de la luciérnaga, el collar remachado de la avispa
    if mat == "chispa":
        esc = E(-6.6, -1.4, 4.9, 3.5, -0.18)
        sx, sy = P(-6.6, -1.4)
        C.pieza(esc, C.color(C.I_esfera(sx - 1.6 * s, sy - 1.6 * s, 5.4 * s, 4.2 * s, spec=0.35), M["escudo"]), perfil=M["escudo"][-1])
        C.pieza(E(-6.0, -1.8, 1.9, 1.4, -0.18), C.color(C.I_esfera(sx - 0.4, sy - 1.0, 2.6 * s, 2.0 * s, spec=0.3), M["cabeza"], dither=0.2))   # mancha negra
        bx_, by_ = P(-10.4, -1.2); C.px([(bx_, by_)], M["escudo"][7])      # borde translúcido sobre la cabeza
        C.px([P(-8.8, -3.4)], M["escudo"][0])
    elif mat == "laton":
        esc = E(-7.0, -0.4, 2.4, 3.2)
        sx, sy = P(-7.0, -0.4)
        C.pieza(esc, C.color(C.I_esfera(sx - 1.4 * s, sy - 1.4 * s, 4.2 * s, 4.2 * s, spec=1.0, brillo=18), M["bronce"]), perfil=M["bronce"][-1])
        if s > 0.6:
            for dy in (-1.8, 0.6):
                rx_, ry_ = P(-7.0, -0.4 + dy)
                C.px([(rx_, ry_)], M["coraza"][0]); C.px([(rx_ + 0.8, ry_ + 0.8)], M["bronce"][6])
    # ojo compuesto
    ex_, ey_ = P(hc[0] - 0.6, hc[1] - 0.2)
    erx, ery = max(1.0, (2.8 if mat == "hollin" else 2.3) * s), max(1.0, (3.0 if mat == "hollin" else 2.5) * s)
    ojo(C, ex_, ey_, erx, ery, M["ojo"], pupila=M["pupila"], cuenca=ramc[-2])
    if s > 0.6:
        # facetas: una rejilla tenue sobre el globo, y el párpado (el reborde de la cuenca) con su luz arriba
        g = C.elipse(ex_, ey_, erx, ery) & (((C.xx.astype(int) + C.yy.astype(int) * 2) % 4) == 0) & ~C.elipse(ex_ + erx * 0.1, ey_ + ery * 0.1, erx * 0.4, ery * 0.42)
        C.tinte(g, M["ojo"][-1], 0.35)
        C.trazo(curva([(ex_ - erx - 0.6, ey_ - 0.4), (ex_ - erx * 0.4, ey_ - ery - 1.0), (ex_ + erx * 0.6, ey_ - ery - 0.8), (ex_ + erx + 0.6, ey_ - 0.6)], 4, cerrada=False), ramc[2])
        C.px([(ex_ - erx * 0.45 + 1, ey_ - ery * 0.4)], M["ojo"][0])
    return i0


# ---------------------------------------------------------------- el enjambre
def enjambre(mat, semilla):
    C = Lienzo(W, H); rnd = random.Random(semilla)
    todos = sorted([b + (True,) for b in LEJOS] + [b + (False,) for b in BICHOS], key=lambda b: b[2])
    if mat == "hollin": grumos(C, rnd, atras=True)
    for x, y, s, a, lejos in todos:
        i0 = bicho(C, x, y, s, a, mat, rnd)
        if lejos:                                                          # los de atrás, apagados por la distancia
            m = (C.dueno >= i0) & (C.dueno < len(C.piezas))
            C.tinte(m, FONDO, 0.28)
    if mat == "chispa": luz_chispa(C, rnd)
    if mat == "hollin": grumos(C, rnd, atras=False); estela(C, rnd)
    return C


def faroles():
    for x, y, s, a in BICHOS + LEJOS:
        ca, sa = math.cos(a), math.sin(a)
        dx, dy = 12.2, 2.6
        yield x + s * (dx * ca - dy * sa), y + s * (dx * sa + dy * ca), s


def luz_chispa(C, rnd):
    """El farolillo de cada luciérnaga alumbra en azul lo que tiene cerca (patas, alas, vecinas) y las une un arco."""
    luz = np.zeros((C.h, C.w))
    for fx, fy, s in faroles():
        d = np.hypot(C.xx - fx, C.yy - fy) / (11 * s)
        luz = np.maximum(luz, np.clip(1 - d, 0, 1) * (1.0 if s > 0.6 else 0.6))
    propio = np.all(C.rgb >= np.array(rgb("#3486d0")) - 1, axis=2) & (C.rgb[..., 2] > 200)
    m = (luz > 0.02) & (C.dueno >= 0) & ~propio
    f = (luz[m] ** 1.4) * 0.5
    C.rgb[m] = (C.rgb[m] * (1 - f[:, None]) + np.array(rgb("#58b4ec")) * f[:, None]).astype(np.uint8)

    F = list(faroles())
    pares = [(0, 2), (1, 3), (2, 3), (2, 5), (4, 5), (3, 6), (5, 6)]
    caminos = []
    for i, j in pares:
        (x0, y0, _), (x1, y1, _) = F[i], F[j]
        n = max(3, int(math.hypot(x1 - x0, y1 - y0) / 5))
        L_ = math.hypot(x1 - x0, y1 - y0) + 1e-9; nx_, ny_ = -(y1 - y0) / L_, (x1 - x0) / L_
        pts = [(x0, y0)]
        for k in range(1, n):
            t = k / n; o = rnd.uniform(-3, 3)
            pts.append((x0 + (x1 - x0) * t + nx_ * o, y0 + (y1 - y0) * t + ny_ * o))
        pts.append((x1, y1)); caminos.append(pts)
        if rnd.random() < 0.35:                                            # una rama que se suelta
            k = rnd.randrange(1, n); bx, by = pts[k]; o = rnd.choice((-1, 1))
            caminos.append([(bx, by), (bx + nx_ * o * 3 + rnd.uniform(-2, 2), by + ny_ * o * 3 + rnd.uniform(-2, 2)), (bx + nx_ * o * 5, by + ny_ * o * 5 + 1)])
    for fx, fy, s in F[:7]:                                                # chasquidos sueltos junto al farolillo
        a0 = rnd.uniform(-1.2, 1.2)
        p = [(fx + 6 * s * math.cos(a0), fy + 6 * s * math.sin(a0))]
        for k in range(3):
            a0 += rnd.uniform(-0.9, 0.9); p.append((p[-1][0] + 2.4 * math.cos(a0), p[-1][1] + 2.4 * math.sin(a0)))
        caminos.append(p)

    def pinta(img):
        nucleo = np.zeros((C.h, C.w), bool)
        for pts in caminos:
            for (a, b) in zip(pts, pts[1:]):
                n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]), 1))
                for k in range(n + 1):
                    xx = int(round(a[0] + (b[0] - a[0]) * k / n)); yy = int(round(a[1] + (b[1] - a[1]) * k / n))
                    if 0 <= xx < C.w and 0 <= yy < C.h: nucleo[yy, xx] = True
        d = ndimage.distance_transform_edt(~nucleo)
        vacio = img[..., 3] == 0
        chk = ((C.xx.astype(int) + C.yy.astype(int)) % 2 == 0)
        for cond, c in [((d > 1.0) & (d <= 1.5) & chk, "#1e528e"), ((d > 0) & (d <= 1.0), "#3486d0"), (d == 0, "#c8f0ff")]:
            mm = cond & vacio
            img[mm, :3] = rgb(c); img[mm, 3] = 255
        # destellos sueltos: crucecitas de luz alrededor
        for _ in range(16):
            xx, yy = rnd.randrange(3, C.w - 3), rnd.randrange(3, C.h - 3)
            if np.all(img[yy - 2:yy + 3, xx - 2:xx + 3, 3] == 0):
                img[yy, xx, :3] = rgb("#ffffff"); img[yy, xx, 3] = 255
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if rnd.random() < 0.7: img[yy + ddy, xx + ddx, :3] = rgb("#58b4ec"); img[yy + ddy, xx + ddx, 3] = 255
    C.post.append(pinta)


def grumos(C, rnd, atras):
    """Grumos de hollín que flotan entre las moscas: bolitas de pelusa negra que se unen, con luz arriba a la izquierda."""
    sitios = [(8, 38, 3.2), (62, 34, 2.6), (122, 66, 3.0), (36, 70, 2.4), (90, 74, 2.2), (54, 93, 2.3), (98, 8, 2.4), (30, 6, 2.0)]
    sitios = sitios[:4] if atras else sitios[4:]
    for x, y, r in sitios:
        partes = [(x, y, r, r * 0.9)] + [(x + rnd.uniform(-1.2, 1.2) * r, y + rnd.uniform(-0.8, 0.8) * r, r * rnd.uniform(0.55, 0.8), r * rnd.uniform(0.5, 0.7)) for _ in range(3)]
        m = np.zeros((C.h, C.w), bool)
        for cx, cy, rx, ry in partes: m |= C.poly(curva([(cx - rx, cy), (cx - rx * 0.4, cy - ry * 1.05), (cx + rx * 0.5, cy - ry * 0.9), (cx + rx, cy + ry * 0.1), (cx + rx * 0.3, cy + ry), (cx - rx * 0.6, cy + ry * 0.8)], 6))
        I = C.I_borde(m, R=r * 0.9, spec=0.05) * 0.75 + C.I_esfera(x - r * 0.4, y - r * 0.5, r * 2.2, r * 1.8) * 0.25
        col = C.color(np.clip(I, 0, 1), HOLLIN["grumo"], dither=0.6)
        C.pieza(m, col, perfil=HOLLIN["grumo"][-1])
        ys, xs = np.where(m)
        for _ in range(int(r * 3)):                                        # pelusa
            k = rnd.randrange(len(xs)); C.px([(xs[k], ys[k])], rnd.choice(HOLLIN["grumo"][5:9]))
        C.px([(x - r * 0.5, y - r * 0.5)], HOLLIN["grumo"][0])
        if not atras:
            for k in range(2):                                             # motas que se desprenden y caen
                C.px([(x + rnd.uniform(-r, r), y + r + 2 + k * 3)], HOLLIN["grumo"][3])


def estela(C, rnd):
    """Rastro de hollín que deja cada mosca grande al volar: humo ralo detrás del abdomen, que se deshace."""
    caminos = []
    for x, y, s, a in BICHOS:
        ca, sa = math.cos(a), math.sin(a)
        x0, y0 = x + s * (15.5 * ca - 2.2 * sa), y + s * (15.5 * sa + 2.2 * ca)
        pts = [(x0 + k * 1.6 * s, y0 + math.sin(k * 0.9 + x) * 1.4 * s - k * 0.25) for k in range(7)]
        caminos.append((pts, s))

    def pinta(img):
        vacio = img[..., 3] == 0
        for pts, s in caminos:
            for k, (px_, py_) in enumerate(pts):
                r = 0.8 + k * 0.35 * s
                m = C.elipse(px_, py_, r, r * 0.8) & vacio
                dens = (C.xx.astype(int) + C.yy.astype(int) * 2 + k) % (2 + k // 2) == 0      # más ralo cuanto más lejos
                mm = m & dens
                img[mm, :3] = rgb("#5c566e" if k < 3 else "#463f58"); img[mm, 3] = 255
    C.post.append(pinta)


def luciernagas(): return enjambre("chispa", 27)
def avispas(): return enjambre("laton", 34)
def moscas(): return enjambre("hollin", 41)


GUIONES = {"C27": luciernagas, "V_AVISPAS": avispas, "V_MOSCAS": moscas}
