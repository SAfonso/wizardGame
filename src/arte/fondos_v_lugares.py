# Lo propio de cada fondo vertical (V0-V4): el cielo que sigue por arriba y lo nuevo del primer plano.
# Ver la cabecera de fondos_v.py. Coordenadas: en arriba_virtual, las de la vista de F* (y < 0 es el cielo nuevo);
# en arriba/encima, las de 320x640; en delante/fin, las de la vista (320x508, la de F* bajada 132 px).
import math
import numpy as np
from scipy import ndimage
from fondos_v import Vertical, pinta_ext, potencia, OFF, HV, HVISTA, W
import portada
import portada_adornos as ad

# en la vista (320x508): dónde quedan las cosas
VX, VY = 224, 330 - OFF                      # plataforma del villano (198 en la vista)
MX, MY = 84, 548 - OFF                       # plataforma del mago (416 en la vista); el mago, x 20-132, y 278-428
BOTON_V = 570 - OFF                          # de aquí abajo, el botón (438 en la vista)


def calma(y, desde=BOTON_V - 20, largo=40, f=0.5):
    """1 normal; menos contraste hacia la zona del botón."""
    return 1 - f * float(np.clip((y - desde) / largo, 0, 1))


def _arriba(fo):                     # máscara de lo que queda por encima de la vista (en arriba_virtual)
    return fo.YY < 0


TRONCOS_F2 = [(126, 3.5, 5.5, 2), (196, 4, 6, 3), (70, 7, 11, 1), (268, 7, 11, 4), (312, 9, 13, 5), (8, 8, 12, 6)]


def tronco_arriba(F, fo, x0, w0, ramp, sem, t0, musgo, m_arriba):
    """fondos.tronco por encima de su y0 = 0 (en coordenadas de la vista): mismo eje torcido, mismo ancho de arriba."""
    YY, XX = fo.YY, fo.XX
    cx = x0 + fo.ondas(YY, sem, [(1.2, 300), (0.4, 70)]); w = w0
    m = (np.abs(XX + .5 - cx) <= w) & m_arriba
    u = np.clip((XX + .5 - cx) / w, -1, 1)
    estr = 0.16 * (np.sin(u * (3 + w0) + fo.ondas(YY, sem + 1, [(1.4, 30), (0.6, 9)])) > 0.55)
    nud = 0.15 * (fo.ruido2(sem + 2, (2.5, 0.8)) > 0.7)
    F.pinta(m, ramp, t0 - 0.42 * u - estr - nud + 0.06, 0.6)
    F.pinta(m & (fo.ruido2(sem + 5, (3, 1.2)) > 0.72) & (u > -0.2), musgo, 0.6 - 0.5 * u, 0.6)


def raiz(F, fo, x, y, sentido, L, esc, sem):
    """Raíz que sale de la hierba y cruza el sendero: un cordón que se estrecha, con luz arriba y sombra debajo."""
    r = np.random.RandomState(sem)
    corteza = fo.rampa("#20182a", "#34283a", "#4c3a40", "#665048", "#80604e", n=5)
    a = r.uniform(-0.25, 0.25); px_, py_ = x, y
    for k in range(int(L)):
        g = max(0.6, 2.0 * esc * (1 - k / L))
        a += r.uniform(-0.12, 0.12)
        px_ += sentido * math.cos(a); py_ += math.sin(a) * 0.5
        for j in range(-int(g) - 1, int(g) + 2):
            if abs(j) > g + 0.3: continue
            c = corteza[4] if j < -g * 0.4 else (corteza[2] if j < g * 0.4 else corteza[1])
            F.px(px_, py_ + j, c)
        F.px(px_ + 1, py_ + g + 1, "#20182a", 0.45)


def tronco_caido(F, fo, x0, y0, x1, y1, R, sem):
    """Tronco caído en diagonal: cilindro de corteza con estrías a lo largo, el corte con anillos en el extremo cercano
    (a la izquierda), musgo por encima y la sombra de contacto debajo."""
    YY, XX = fo.YY, fo.XX
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s_ = (XX + .5 - x0) * ux + (YY + .5 - y0) * uy; q_ = -(XX + .5 - x0) * uy + (YY + .5 - y0) * ux
    rr = R * (1 + 0.05 * np.sin(s_ * 0.7 + sem))
    m = (s_ >= 0) & (s_ <= L) & (np.abs(q_) <= rr)
    m &= ~((s_ > L - 8 + 5 * fo.ruido2(sem, 1.2)) & (s_ > L - 12))                # el extremo de atrás, roto
    fo.sombra_suelo(F, (x0 + x1) / 2, (y0 + y1) / 2 + R * 0.8, L / 2, R * 0.5, 0.6, "#14182a")
    corteza = fo.rampa("#1e1626", "#2e2232", "#46323a", "#604640", "#7c5c4a", "#9a7656", n=6)
    estr = 0.18 * (np.sin(q_ / R * 8 + fo.ondas(s_, sem, [(1.2, 13)])) > 0.5)
    F.pinta(m, corteza, 0.55 + 0.42 * q_ / R - estr + 0.08 * (fo.ruido2(sem + 1, 0.8) - 0.5), 0.5)
    mus = m & (q_ < -R * 0.15) & (fo.ruido2(sem + 2, (1.2, 3)) > 0.4)
    F.pinta(mus, fo.rampa("#2a4a3e", "#36603e", "#4c7a44", "#6c9450", "#94b056", n=5), 0.75 + 0.3 * q_ / R, 0.6)
    cara = fo.elipse(x0, y0, R * 0.55, R) & ~m | (fo.elipse(x0, y0, R * 0.55, R) & (s_ < 1.5))
    d = np.hypot((XX + .5 - x0) / (R * 0.55), (YY + .5 - y0) / R)
    F.pinta(cara, fo.rampa("#6a4c3e", "#8e6a50", "#b48a62", "#d2a874", "#ead0a0", n=5), 0.7 - 0.25 * (np.sin(d * 9) > 0.5) - 0.3 * d ** 3, 0.5)
    fo.contorno_color(F, m | cara, "#1a1424", "todo")
    return m | cara


def columna_rota(F, fo, x, yb, R, h, ramp, sem):
    """Fuste de columna que queda de pie: cilindro de piedra con estrías, roto arriba en sesgo con la cara del corte al
    aire (con luz), hiedra que sube por la sombra, sombra de contacto y cascotes al pie."""
    YY, XX = fo.YY, fo.XX
    fo.sombra_suelo(F, x + R * 0.5, yb, R * 1.4, R * 0.35, 0.55, "#140a22")
    u = (XX + .5 - x) / R
    rot = yb - h + 3 * fo.ondas(XX, sem, [(1, 11), (0.6, 5)]) + 10 * np.clip((XX - x) / R + 0.3, 0, 1.3)
    m = (np.abs(u) <= 1) & (YY <= yb + 2 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (YY >= rot)
    estr = 0.22 * (np.abs(np.sin(np.arcsin(np.clip(u, -1, 1)) * 4.5)) < 0.22)
    F.pinta(m, ramp, 0.5 - 0.38 * u - estr + 0.1 * (fo.ruido2(sem, 0.8) - 0.5) - 0.1 * (fo.ruido2(sem + 3, 2) > 0.7), 0.5)
    corte = m & (YY < rot + 3)
    F.pinta(corte, ramp, 0.78 - 0.3 * u + 0.1 * (fo.ruido2(sem + 2, 0.7) - 0.5), 0.4)
    F.plano(m & (YY >= rot + 3) & (YY < rot + 4), ramp[1])
    fo.hiedra(F, m & (u > -0.2), sem + 1, fo.rampa("#18302e", "#22443a", "#305a40", "#467248", n=4), 0.45)
    fo.tinta(F, m, "#1a0e26")
    # el plinto: un dado de piedra con las esquinas comidas
    bm = (np.abs(XX + .5 - x) <= R + 4 - (np.abs(YY + .5 - yb - 3) > 2.2) * 0.8) & (YY >= yb - 1) & (YY < yb + 7)
    bm &= ~(((np.abs(XX + .5 - x) > R + 2.5) & ((YY < yb) | (YY > yb + 5))) & (fo.ruido2(sem + 4, 0.8) > 0.4))
    F.pinta(bm, ramp, 0.62 - 0.35 * (XX + .5 - x) / (R + 4) - 0.25 * (YY > yb + 3) + 0.08 * (fo.ruido2(sem + 5, 0.7) - 0.5), 0.5)
    F.plano(bm & (YY.astype(int) == int(yb + 3)), ramp[0])
    fo.tinta(F, bm & ~m, "#1a0e26")
    for i, (dx, dy, rr) in enumerate([(-R * 1.6, 7, 3.5), (R * 1.7, 9, 4.5), (R * 2.6, 6, 2.5)]):
        fo.roca(F, x + dx, yb + dy, rr, rr * 0.6, ramp, sem + 10 + i, contorno="#1e1030")
    return m


def barril(F, fo, x, yb, esc, sem, madera, hierro):
    """Barril de duelas: cilindro panzudo con la luz a la izquierda, juntas de las duelas, dos aros de hierro y la tapa."""
    YY, XX = fo.YY, fo.XX
    R, h = 7 * esc, 16 * esc
    fo.sombra_suelo(F, x + R * 0.5, yb, R * 1.2, R * 0.35, 0.6, "#3a3040")
    v = np.clip((yb - YY) / h, 0, 1)
    rr = R * (0.88 + 0.12 * np.sin(math.pi * v))
    u = (XX + .5 - x) / rr
    m = (np.abs(u) <= 1) & (YY <= yb) & (YY >= yb - h)
    duela = (np.abs(((np.arcsin(np.clip(u, -1, 1)) * 5 / math.pi + 0.5) % 1) - 0.5) < 0.1)
    F.pinta(m, madera, 0.6 - 0.45 * u - 0.3 * duela + 0.08 * (fo.ruido2(sem, (2, 0.6)) - 0.5), 0.5)
    for va in (0.2, 0.78):
        aro = m & (np.abs(v - va) < 1.2 / h)
        F.pinta(aro, hierro, 0.7 - 0.5 * u, 0.3)
    tapa = fo.elipse(x, yb - h, R * 0.88, 2.2 * esc)
    F.pinta(tapa, madera, 0.75 - 0.3 * (XX - x) / R - 0.25 * (np.abs(((XX - x) / (R * 0.4)) % 1 - 0.5) < 0.08), 0.4)
    fo.contorno_color(F, tapa, madera[1], "todo")
    fo.tinta(F, m | tapa, "#2a2030")


def farola(F, fo, x, yb, esc, sem, hierro):
    """Farola de hierro del pueblo (apagada, es de día): pie con moldura, fuste con un anillo, brazo y farol de cristal
    con su sombrerete."""
    YY, XX = fo.YY, fo.XX
    h = 52 * esc
    fo.sombra_suelo(F, x + 8 * esc, yb, 10 * esc, 2.5 * esc, 0.6, "#3a3040")
    u = lambda w: (XX + .5 - x) / w
    pie = (np.abs(XX + .5 - x) <= 3.6 * esc - np.clip((yb - YY) / (5 * esc), 0, 1) * 1.8 * esc) & (YY <= yb) & (YY >= yb - 6 * esc)
    fuste = (np.abs(XX + .5 - x) <= 1.1 * esc) & (YY <= yb) & (YY >= yb - h)
    anillo = (np.abs(XX + .5 - x) <= 2.0 * esc) & (np.abs(YY + .5 - (yb - h * 0.62)) <= 1.0 * esc)
    todo = pie | fuste | anillo
    F.pinta(todo, hierro, 0.62 - 0.5 * np.clip(u(2.6 * esc), -1, 1), 0.3)
    # el farol: caja de cristal que se estrecha hacia abajo, con marco y sombrerete
    fy = yb - h - 2 * esc
    vid = (YY >= fy - 7 * esc) & (YY <= fy) & (np.abs(XX + .5 - x) <= 3.2 * esc - (YY - fy + 7 * esc) / (7 * esc) * 1.2 * esc)
    F.pinta(vid, fo.rampa("#4a5a7a", "#7a9ab8", "#b8d4e8", "#eef8ff", n=4), 0.6 - 0.5 * u(3 * esc) - 0.3 * (YY - fy + 7 * esc) / (7 * esc), 0.4)
    marco = vid & ((np.abs(XX + .5 - x) < 0.6) | ~np.roll(vid, 1, 1) | ~np.roll(vid, -1, 1) | (YY.astype(int) == int(fy)))
    F.plano(marco, hierro[1])
    som = (YY < fy - 7 * esc) & (YY >= fy - 10 * esc) & (np.abs(XX + .5 - x) <= 4.2 * esc * (1 - (fy - 7 * esc - YY) / (3.4 * esc)))
    F.pinta(som, hierro, 0.6 - 0.5 * u(4 * esc), 0.3)
    F.plano(fo.elipse(x, fy - 10.6 * esc, 0.9 * esc, 0.9 * esc), hierro[2])
    fo.tinta(F, todo | vid | som, "#2a2030")


def caja(F, fo, x, yb, esc, sem, madera):
    """Caja de tablas vista en tres cuartos: cara de delante (sombra), lado izquierdo (luz) y tapa, con las tablas y los
    cantos gastados."""
    YY, XX = fo.YY, fo.XX
    w, h, p = 10 * esc, 9 * esc, 4 * esc
    fo.sombra_suelo(F, x + w * 0.4, yb, w * 1.1, 3 * esc, 0.6, "#3a3040")
    frente = (XX + .5 >= x - w / 2) & (XX + .5 <= x + w / 2) & (YY <= yb) & (YY >= yb - h)
    lado = (XX + .5 >= x - w / 2 - p) & (XX + .5 < x - w / 2) & (YY <= yb - (x - w / 2 - XX) * 0.5) & (YY >= yb - h - (x - w / 2 - XX) * 0.5)
    tapa = (YY < yb - h) & (YY >= yb - h - p * 0.5) & (XX + .5 >= x - w / 2 - p + (yb - h - YY) * 2) & (XX + .5 <= x + w / 2 - p * 0 + (YY - yb + h) * 0)
    tapa &= (XX + .5 >= x - w / 2 - p + (yb - h - YY) * 2 * 0) & (XX + .5 <= x + w / 2)
    tabla = ((YY - yb).astype(int) % max(2, int(3 * esc))) == 0
    F.pinta(frente, madera, 0.45 - 0.3 * tabla + 0.1 * (fo.ruido2(sem, 0.7) - 0.5), 0.5)
    F.pinta(lado, madera, 0.72 - 0.3 * tabla, 0.5)
    F.pinta(tapa, madera, 0.85, 0.4)
    todo = frente | lado | tapa
    fo.tinta(F, todo, "#2a2030")


def macetero(F, fo, x, yb, esc, sem, barro, hojas, flores_):
    """Macetón de barro con su planta: boca con borde, panza con luz a la izquierda, mata de hojas y flores encima."""
    YY, XX = fo.YY, fo.XX
    R, h = 6 * esc, 7 * esc
    fo.sombra_suelo(F, x + R * 0.4, yb, R * 1.2, R * 0.3, 0.6, "#3a3040")
    v = np.clip((yb - YY) / h, 0, 1)
    u = (XX + .5 - x) / (R * (0.7 + 0.3 * v))
    m = (np.abs(u) <= 1) & (YY <= yb) & (YY >= yb - h)
    F.pinta(m, barro, 0.6 - 0.45 * u + 0.05 * (fo.ruido2(sem, 0.8) - 0.5), 0.4)
    boca = (np.abs(XX + .5 - x) <= R * 1.08) & (YY >= yb - h - 1.6 * esc) & (YY < yb - h + 0.6)
    F.pinta(boca, barro, 0.75 - 0.4 * (XX + .5 - x) / R, 0.3)
    fo.tinta(F, m | boca, "#3a2026")
    fo.racimo(F, fo.copa_bolas(x, yb - h - 3.5 * esc, R * 1.05, 3.6 * esc, sem, (1.6 * esc, 2.6 * esc)), hojas, sem, hojas=0.22, ruido=0.05,
              borde_luz=("#fff0a0", 0.4))
    r = np.random.RandomState(sem + 1)
    for k in range(int(5 * esc)):
        fx, fy = x + r.uniform(-1, 1) * R, yb - h - 3.5 * esc + r.uniform(-1, 0.6) * 3 * esc
        c = flores_[k % len(flores_)]
        F.px(fx, fy, c); F.px(fx + 1, fy, c, 0.8); F.px(fx, fy + 1, c, 0.6); F.px(fx, fy - 1, "#fff4c0", 0.5)


# ----------------------------------------------------------------------- V0: la plaza por la mañana
class V0(Vertical):
    k = "V0"

    def arriba_virtual(self, F, fo, fase):
        YY, XX = fo.YY, fo.XX; m = _arriba(fo)
        SOL = (52, 34)
        d_sol = np.hypot((XX - SOL[0]) / 1.4, YY - SOL[1])
        ramp = fo.rampa("#3462b4", "#3e78c4", "#5492d0", "#74aad8", "#9cc0dc", "#c4d2d4", "#e8d6b8", "#ffd8a0", "#ffe6b4", n=13)
        t = 0.12 + 0.78 * potencia(YY / 120, 1.4) + 0.3 * np.exp(-(d_sol / 70) ** 2) + 0.06 * XX / W
        pinta_ext(F, m, ramp, fo.rampa("#1c3c8a", "#24489a", "#2c56aa", n=3), np.clip(t, -1, 1))
        fo.halo(F, SOL[0], SOL[1], 130, "#ffd890", 0.4, 1.6, m=m)
        fo.halo(F, SOL[0], SOL[1], 30, "#fffbe8", 0.6, 2.0, m=m)

    def arriba(self, F, fo, fase):
        """Más cielo de mañana: cúmulos blancos, más pequeños y azulados cuanto más arriba."""
        nub = fo.rampa("#4a5c9c", "#6a7ab0", "#9a9cc4", "#c0b4c8", "#e4cec4", "#fae4c8", "#fff6e0", n=7)
        for (x0, x1, yb, alto, s, o) in [(170, 330, 66, 16, 601, 0.12), (-14, 96, 106, 13, 602, 0.04), (120, 200, 124, 7, 603, 0.0),
                                         (-10, 80, 30, 10, 604, 0.2), (250, 330, 118, 8, 605, 0.06)]:
            fo.racimo(F, fo.cumulo(x0, x1, yb, alto, s), nub, s + 10, L=(-0.7, -0.6), base=yb, oscura=o, glob=0.25,
                      borde_luz=("#ffffff", 0.4), ruido=0.05)

    def delante(self, F, fo, loc):
        YY, XX = fo.YY, fo.XX
        madera = fo.rampa("#2e1e1e", "#4a3026", "#6a4630", "#8a603e", "#ac7c4e", "#cc9c66", n=6)
        hierro = fo.rampa("#1e1a24", "#3a3440", "#5a5260", "#8a8290", n=4)
        barro = fo.rampa("#5a2a22", "#8a3e2a", "#b45a36", "#d87a48", "#f09a62", n=5)
        hojas = fo.rampa("#1e3a2e", "#2e5a3a", "#4a7a42", "#76a04a", "#b4c05c", "#e0dc7a", n=6)
        # a la derecha, entre el villano y el mago: barriles y una caja junto a una casa que no se ve, macetones con flores
        for (x, yb, e, s) in [(300, 282, 1.7, 611), (276, 290, 1.5, 612), (314, 304, 1.9, 613)]:
            barril(F, fo, x, yb, e, s, madera, hierro)
        caja(F, fo, 252, 296, 1.6, 614, madera)
        farola(F, fo, 300, 396, 1.7, 615, hierro)
        for (x, yb, e, s, fl) in [(206, 360, 2.2, 621, ["#ff6a8a", "#ffd84a"]), (262, 436, 3.0, 622, ["#f8f4ee", "#c88aff"]),
                                  (36, 254, 1.5, 623, ["#ff9a4a", "#ffd84a"]), (196, 438, 2.2, 624, ["#ff6a8a", "#f8f4ee"])]:
            macetero(F, fo, x, yb, e, s, barro, hojas, fl)
        # hierbajos entre los adoquines y alguna hoja del árbol caída
        r = np.random.RandomState(630)
        for _ in range(60):
            x, y = r.uniform(140, 320), r.uniform(240, HVISTA - 6)
            e = 0.6 + 1.4 * (y - 240) / (HVISTA - 240)
            if r.rand() < 0.5:
                ad.matojo(F, x, y, 0.7 * e, 631 + _, ramp=[tuple(c) for c in hojas], k=calma(y))
            else:
                F.px(x, y, ["#a4c656", "#d0d866", "#7cb24c"][r.randint(3)], 0.8 * calma(y)); F.px(x + 1, y + 1, "#3a2830", 0.5 * calma(y))


# ----------------------------------------------------------------------- V1: la pradera al atardecer
class V1(Vertical):
    k = "V1"

    def arriba_virtual(self, F, fo, fase):
        YY, XX = fo.YY, fo.XX; m = _arriba(fo)
        SOL = (84, 90)
        d_sol = np.hypot((XX - SOL[0]) / 1.6, YY - SOL[1])
        ramp = fo.rampa("#2c2c66", "#47367c", "#73448c", "#a4508e", "#d4628a", "#f07e76", "#fba066", "#ffc472", "#ffe09a", n=14)
        t = 0.05 + 0.82 * potencia(YY / fo.HZ, 1.15) + 0.28 * np.exp(-(d_sol / 90) ** 2) - 0.08 * XX / W
        pinta_ext(F, m, ramp, fo.rampa("#141436", "#1a1a46", "#20204e", "#26265a", n=4), np.clip(t, -1, 1))
        fo.halo(F, SOL[0], SOL[1], 120, "#ff9a5a", 0.35, 1.6, m=m)
        fo.halo(F, SOL[0], SOL[1], 40, "#fff0b0", 0.55, 2.0, m=m)


    def camino(self, F, fo, loc):
        """El camino de F1, que aquí llega hasta abajo: borde irregular sin dientes y sin ensancharse tanto."""
        YY, XX = fo.YY, fo.XX
        yv = np.arange(HVISTA, dtype=float)
        self.cam_c = 186 - 0.5 * (yv - 130) + 10 * np.sin(yv / 30)
        self.cam_w = 1 + 0.22 * (yv - 128) - 0.0005 * np.clip(yv - 250, 0, None) ** 2
        Yi = YY.astype(int); w = self.cam_w[Yi]
        irr = w * 0.06 * fo.ondas(YY, 5, [(1, 23), (0.6, 11)]) + np.clip(w / 30, 0, 1.5) * (fo.ruido2(28, 1.2) - 0.5) * 3
        self.cam = loc["suelo"] & (np.abs(XX + .5 - self.cam_c[Yi]) < w + irr) & (YY > 134)
        return self.cam

    def delante(self, F, fo, loc):
        # el camino pintado como en la portada (roderas, charcos, piedras, orillas con hierba)
        cont = lambda y: 1 - 0.45 * np.clip((np.asarray(y, float) - (BOTON_V - 30)) / 50, 0, 1)
        geo = portada.camino_suelo(F, fo, self.cam, self.cam_c, self.cam_w, 124, HVISTA, cont, n_piedras=220)
        portada.camino_orillas(F, fo, self.cam, self.cam_c, self.cam_w, 124, HVISTA, cont, geo["lomo"], n=520)
        bc = lambda x, y, lado, extra=0: ad._borde_cam(self.cam_c, self.cam_w, y, lado, extra)
        # a la izquierda, bajo el árbol y por encima del sombrero del mago: cosas bajas
        ad.arbusto_bayas(F, fo, 52, 196, 13, 9, 313)
        ad.piedra(F, 26, 240, 12, 7, 314, musgo=0.5); ad.matojo(F, 14, 243, 1.0, 315); ad.matojo(F, 38, 244, 0.9, 316)
        ad.helecho(F, fo, 64, 254, 1.0, 317)
        # entre el villano y el mago, a la derecha del camino (más grande cuanto más cerca)
        ad.arbusto_bayas(F, fo, 304, 248, 18, 12, 301)
        ad.piedra(F, 266, 258, 9, 6, 302, musgo=0.6); ad.matojo(F, 274, 261, 1.0, 303)
        postes = [(bc(0, y, 1, 6 + 12 * e), y, e, d) for (y, e, d) in ((244, 0.8, 0.0), (262, 0.94, 0.05), (284, 1.1, -0.03), (310, 1.26, 0.06), (340, 1.42, 0.0))]
        ad.valla_rota(F, postes, 312)
        ad.mata_flores(F, ad.dedalera, 300, 318, 1.6, 304, n=3, ancho=5)
        ad.helecho(F, fo, 318, 296, 1.3, 306)
        ad.tocon(F, fo, 226, 304, 1.7, 305)
        ad.piedra(F, 262, 356, 17, 10, 307, musgo=0.7); ad.matojo(F, 246, 360, 1.4, 308); ad.matojo(F, 280, 362, 1.3, 309)
        ad.mata_flores(F, ad.amapola, 188, 372, 1.7, 311, n=5, ancho=6)
        ad.mata_flores(F, ad.lupino, 316, 372, 1.8, 310, n=3, ancho=4)
        # delante a la derecha del mago, y la franja del botón con cosas bajas y apagadas
        ad.arbusto_bayas(F, fo, 290, 428, 32, 20, 318, baya="#7a4ad0")
        ad.mata_flores(F, ad.lupino, 214, 424, 2.1, 321, n=4, ancho=6, color="#8a6ae6")
        ad.piedra(F, 172, 418, 12, 7, 319, musgo=0.6); ad.matojo(F, 164, 421, 1.5, 320); ad.matojo(F, 182, 422, 1.3, 322)
        for i, (x, y, rx) in enumerate([(196, 468, 5.0), (262, 490, 4.0), (306, 474, 3.6), (164, 500, 3.8)]):
            ad.piedra(F, x, y, rx, rx * 0.62, 330 + i, musgo=0.4, k=0.45)
            ad.matojo(F, x + rx, y + 1, 1.0, 340 + i, k=0.5)

    def arriba(self, F, fo, fase):
        """El cielo nuevo de arriba: estrellas, cirros y cúmulos altos, más oscuros cuanto más arriba."""
        YY, XX = fo.YY, fo.XX
        fo.estrellas(F, 70, 511, ["#a090c8", "#c8b8e8", "#e8e0ff"], OFF, cruz=0.08)
        for (cx, cy, rx, ry) in [(70, 112, 60, 1.6), (250, 98, 70, 1.8), (150, 70, 50, 1.4), (40, 36, 50, 1.3), (270, 22, 60, 1.4)]:
            m = fo.elipse(cx + fo.ondas(YY, int(cx), [(4, 7)]), cy, rx, ry) & (fo.ruido2(int(cx) + 500, (0.6, 5)) > 0.35)
            F.pinta(m, fo.rampa("#3a2c6a", "#5a3c84", "#8a4c90", "#c0608e", "#f08a86", n=5),
                    0.15 + 0.5 * (YY - cy + ry) / (2 * ry) + 0.4 * cy / OFF, 0.8)
        nub = fo.rampa("#2c2452", "#3e2c66", "#5c3a7a", "#7e4686", "#a6548a", "#d06a88", "#f08e84", "#ffb88a", n=8)
        for (x0, x1, yb, alto, s, o) in [(196, 340, 76, 15, 521, 0.1), (-20, 70, 102, 11, 522, 0.05), (110, 190, 124, 7, 523, 0.0)]:
            fo.racimo(F, fo.cumulo(x0, x1, yb, alto, s), nub, s + 10, L=(-0.75, 0.25), base=yb, oscura=o, glob=0.25,
                      borde_luz=("#ffc8b0", 0.35), ruido=0.06)

    def encima(self, F, fo, fase, capas):
        """La copa del árbol de la izquierda, que en F1 se sale por arriba: aquí se ve entera."""
        corteza = fo.rampa("#2a2030", "#3e2c38", "#58403e", "#7a5848", "#a07656", "#c49468", n=6)
        for (x0_, y0_, dx_, dy_, w_, n_) in [(14, OFF + 8, 0.9, -1.0, 2.2, 18), (22, OFF - 2, -0.6, -1.0, 1.8, 16)]:
            for k in range(n_):
                F.plano(fo.elipse(x0_ + dx_ * k, y0_ + dy_ * k, w_ * (1 - k / (n_ + 8)), w_ * (1 - k / (n_ + 8))), corteza[2 if k % 5 else 3])
        m = fo.racimo(F, fo.copa_bolas(28, OFF - 14, 48, 38, 561, (4, 8), 1.7),
                      fo.rampa("#1e3040", "#26443e", "#325a40", "#447244", "#5c8a46", "#7ca24a", "#a6b456", "#d8c264", "#ffd878", n=9),
                      562, hojas=0.22, borde_luz=("#ffc870", 0.6), glob=0.3, oscura=0.1)
        capas["copas"] = capas.get("copas", np.zeros_like(m)) | m


# ----------------------------------------------------------------------- V2: el bosque viejo al anochecer
class V2(Vertical):
    k = "V2"

    def arriba_virtual(self, F, fo, fase):
        YY, XX = fo.YY, fo.XX; m = _arriba(fo)
        ramp = fo.rampa("#24306a", "#3a3e7e", "#5c4a8a", "#8c5a8e", "#c4708a", "#f0967a", "#ffc47e", "#ffe2a4", n=12)
        t = 0.08 + 0.85 * potencia(YY / 132, 1.3) + 0.25 * np.exp(-(((XX - 70) / 90) ** 2 + ((YY - 110) / 50) ** 2)) - 0.1 * XX / W
        pinta_ext(F, m, ramp, fo.rampa("#141a40", "#1a2250", "#1e285c", n=3), np.clip(t, -1, 1))
        fo.halo(F, 92, 30, 30, "#c8c0f0", 0.35, m=m)
        fo.rayos(F, 20, -30, [(58, 4.5), (66, 3), (74, 5), (83, 2.5)], "#ffd890", 0.32, 330, m=m)
        fo.estrellas  # (las estrellas van en arriba: F.px necesita coordenadas reales)
        # los troncos de F2 siguen hacia arriba (las mismas fórmulas de fondos.tronco, con t = 0 por encima de la vista)
        corteza = fo.rampa("#2a2236", "#3a2c3c", "#4e3a40", "#664c48", "#806050", "#9c785c", n=6)
        musgo_t = fo.rampa("#2a4a3e", "#36603e", "#4c7a44", "#6c9450", n=4)
        for (x, w0, w1, s) in TRONCOS_F2:
            tronco_arriba(F, fo, x, w0, corteza, s + 200, 0.5, musgo_t, m)

    def arriba(self, F, fo, fase):
        fo.estrellas(F, 26, 531, ["#b0a8e0", "#d8d0f0"], OFF, cruz=0.05)

    def encima(self, F, fo, fase, capas):
        """El techo del bosque: copas que cierran el cielo por arriba, más oscuras cuanto más arriba, con huecos de cielo
        y el borde de abajo encendido por el claro de la izquierda."""
        hoja = fo.rampa("#0e1628", "#121e32", "#16243a", "#1a343e", "#224640", "#2c5a42", "#3a7044", "#4e8646", "#6c9c4c", "#94b456", "#c4c866", n=11)
        copas = np.zeros((HV, W), bool)
        # (cx, cy, rx, ry, sem, oscura): de atrás (arriba, oscuras) a delante (las que tapan la costura con la vista)
        masas = [(160, 20, 210, 40, 1, 0.36), (40, 50, 80, 34, 2, 0.3), (250, 56, 100, 36, 3, 0.28), (150, 70, 60, 22, 4, 0.24),
                 (-6, 96, 40, 44, 5, 0.18), (318, 96, 40, 40, 6, 0.16), (230, 108, 60, 22, 7, 0.12), (110, 104, 40, 16, 8, 0.14),
                 (48, 110, 34, 14, 9, 0.12)]
        r = np.random.RandomState(720)
        for k, x in enumerate(range(-10, 340, 44)):
            masas.append((x + r.uniform(-8, 8), OFF + r.uniform(-4, 2), 30, 11, 20 + k, 0.04))
        for (cx, cy, rx, ry, s, o) in masas:
            m_ = fo.racimo(F, fo.copa_bolas(cx, cy, rx, ry, s + 700, (4, 8), 1.7), hoja, s + 710, hojas=0.25,
                           borde_luz=("#ffc878", max(0.0, 0.45 * (1 - o * 2.5))), glob=0.3, oscura=o)
            copas |= m_
        capas["copas"] = capas.get("copas", np.zeros((HV, W), bool)) | copas

    def camino(self, F, fo, loc):
        """El sendero de F2 hasta abajo: borde irregular sin dientes y que no se ensancha tanto."""
        YY, XX = fo.YY, fo.XX
        yv = np.arange(HVISTA, dtype=float)
        self.cam_c = 150 - 0.3 * (yv - 136) + 14 * np.sin(yv / 26)
        self.cam_w = 1 + 0.16 * (yv - 134) - 0.0003 * np.clip(yv - 250, 0, None) ** 2
        Yi = YY.astype(int); w = self.cam_w[Yi]
        irr = w * 0.08 * fo.ondas(YY, 5, [(1, 23), (0.6, 11)]) + np.clip(w / 25, 0, 1.5) * (fo.ruido2(29, 1.2) - 0.5) * 3
        self.cam = loc["suelo"] & (np.abs(XX + .5 - self.cam_c[Yi]) < w + irr) & (YY > 138)
        return self.cam

    def delante(self, F, fo, loc):
        YY, XX = fo.YY, fo.XX
        cam, suelo = self.cam, loc["suelo"]
        hoja, musgo, helecho_r = loc["hoja"], loc["musgo"], loc["helecho_r"]
        roca_r = fo.rampa("#2a2a44", "#3c3c56", "#545868", "#707a74", "#94987c", n=5)
        seta_s = fo.rampa("#1e6a72", "#2a90a0", "#4ac0c8", "#8ae8e0", "#d4fff4", n=5)
        seta_p = fo.rampa("#9a9cae", "#c8ccd4", "#eef0f0", n=3)
        r = np.random.RandomState(901)
        # el sendero: la hierba muerde el borde, raíces que lo cruzan, piedras y hojas caídas
        borde = cam & ~ndimage.binary_erosion(cam, iterations=2) & (fo.ruido2(902, 1.5) > 0.45) & (YY > 200)
        F.pinta(borde, fo.rampa("#1e2e3a", "#2a4a3e", "#3e6a44", "#5e8c4a", n=4), 0.5 + 0.3 * (fo.ruido2(903, 0.7) - 0.5), 0.8)
        for (y, lado, L) in [(262, 1, 26), (318, -1, 30), (376, 1, 40), (430, -1, 44)]:
            raiz(F, fo, self.cam_c[y] + lado * (self.cam_w[y] + 6), y, -lado, L, 1.0 + (y - 250) / 160, 904 + y)
        for _ in range(90):
            y = r.uniform(170, HVISTA - 4); x = self.cam_c[int(y)] + r.uniform(-0.9, 0.9) * self.cam_w[int(y)]
            if not cam[int(y), int(np.clip(x, 0, W - 1))]: continue
            e = 0.5 + 1.6 * (y - 170) / (HVISTA - 170)
            if r.rand() < 0.45:
                fo.roca(F, x, y, 2.4 * e, 1.6 * e, roca_r, 905 + _, sombra=0.75)
            else:
                c = ["#b85e34", "#dc8a40", "#8a3e30", "#f0b860"][r.randint(4)]
                F.px(x, y, c); F.px(x + 1, y, c, 0.7); F.px(x + 1, y + 1, "#3a2c3a", 0.5)
        # entre el villano y el mago: tronco caído con musgo y setas, helechos grandes, rocas y setas que brillan
        tronco_caido(F, fo, 204, 306, 290, 282, 10, 911)
        for (x, y, e, s) in [(200, 304, 1.0, 912), (210, 306, 0.7, 913), (296, 284, 0.8, 914)]:
            fo.seta(F, x, y, e, seta_s, seta_p, s, brilla=("#7af0e0", 8 * e), motas="#e8fff8")
        fo.roca(F, 288, 350, 18, 11, roca_r, 915, musgo=musgo)
        for (x, y, e, s) in [(316, 312, 1.8, 921), (180, 352, 1.9, 922), (250, 372, 1.6, 923), (304, 400, 2.3, 924), (40, 256, 1.2, 925),
                             (8, 240, 1.3, 926), (210, 420, 2.4, 927)]:
            fo.helecho(F, x, y, e, helecho_r, s)
        for (x, y, e, s) in [(244, 396, 1.7, 931), (254, 398, 1.2, 932), (236, 400, 1.0, 933), (22, 262, 1.1, 934), (30, 264, 0.8, 935)]:
            fo.seta(F, x, y, e, seta_s, seta_p, s, brilla=("#7af0e0", 9 * e), motas="#e8fff8")
        fo.roca(F, 160, 408, 12, 7, roca_r, 936, musgo=musgo)
        fo.racimo(F, fo.copa_bolas(300, 436 - 9, 26, 12, 937, (4, 7)), hoja, 937, hojas=0.25, base=436, borde_luz=("#ffc878", 0.35), oscura=0.08)
        # la franja del botón: hojarasca y helechos bajos, apagados
        for (x, y, e, s) in [(176, 470, 1.6, 941), (250, 486, 1.5, 942), (314, 470, 1.4, 943)]:
            fo.helecho(F, x, y, e, [tuple(np.array(c) * 0.8) for c in helecho_r], s)



# ----------------------------------------------------------------------- V3: el paso helado de noche
class V3(Vertical):
    k = "V3"

    def arriba_virtual(self, F, fo, fase):
        YY, XX = fo.YY, fo.XX; m = _arriba(fo)
        ramp = fo.rampa("#0c1440", "#14205a", "#1c3070", "#244684", "#2e6090", "#3c7c9a", "#58989e", "#80b4a6", n=12)
        t = 0.04 + 0.85 * potencia(YY / 130, 1.25) - 0.06 * XX / W
        pinta_ext(F, m, ramp, fo.rampa("#060a26", "#0a1034", n=2), np.clip(t, -1, 1))
        via = np.exp(-(((YY - 10 - 0.42 * XX) * 0.9) / 16) ** 2) * (0.6 + 0.6 * fo.ruido2(60, 3))
        F.luz(m & (via > 0.03), "#7a8ad0", via * 0.35)
        F.luz(m & (via > 0.03), "#d0a0e0", via * fo.ruido2(61, 1.5) * 0.18)
        fo.halo(F, 40, 26, 34, "#a0c0ff", 0.3, m=m)

    def arriba(self, F, fo, fase):
        """Más cielo de noche: estrellas (apretadas en la vía láctea, que sigue en diagonal) y dos jirones de nube fría."""
        YY, XX = fo.YY, fo.XX
        via = np.exp(-(((YY - OFF - 10 - 0.42 * XX) * 0.9) / 16) ** 2) * (0.6 + 0.6 * fo.ruido2(60, 3))
        arriba = YY < OFF
        fo.estrellas(F, 300, 562, ["#ffffff", "#c8d8ff", "#ffe8c8", "#a0b8f0"], OFF, zona=(via > 0.35) & arriba, cruz=0.03)
        fo.estrellas(F, 120, 563, ["#ffffff", "#c8d8ff", "#a0b8f0", "#7a90d0"], OFF, cruz=0.06)
        for (cx, cy, rx, ry) in [(230, 30, 70, 1.6), (90, 84, 60, 1.4)]:
            m = fo.elipse(cx + fo.ondas(YY, int(cx), [(4, 7)]), cy, rx, ry) & (fo.ruido2(int(cx) + 560, (0.6, 5)) > 0.4)
            F.pinta(m, fo.rampa("#141c4a", "#1e2a5e", "#2a3c72", "#3a5086", n=4), 0.3 + 0.5 * (YY - cy + ry) / (2 * ry), 0.8)

    def delante(self, F, fo, loc):
        YY, XX = fo.YY, fo.XX
        suelo, lago = loc["suelo"], loc["lago"]
        pino_r, pino_n = loc["pino_r"], loc["pino_n"]
        roca_r = fo.rampa("#1c2048", "#2a3060", "#3c4676", "#566290", "#7a86aa", n=5)
        cris = fo.rampa("#1e3c8a", "#2a64b0", "#40a0d8", "#7ad8f0", "#d0fcff", n=5)
        # las huellas del bicho siguen hacia abajo, hacia el primer plano
        for k in range(1, 9):
            x, y = 196 + k * 8 + 2 * (k % 2), 286 + k * 9
            e = 1 + k * 0.08
            F.plano(fo.elipse(x, y, 1.6 * e, 1 * e), "#3c4c8a"); F.px(x - 1, y - 1, "#2c3070")
        # a la derecha, entre el villano y el mago: pinos pequeños nevados, rocas con nieve y cristales
        for (x, yb, h, w, s) in [(318, 338, 96, 24, 961), (296, 330, 52, 14, 962), (280, 336, 30, 10, 963), (8, 258, 40, 12, 960)]:
            fo.pino(F, x, yb, h, w, pino_r, pino_n, s)
        for (x, y, rx_, ry_, s) in [(250, 336, 20, 11, 964), (190, 360, 10, 6, 965), (44, 256, 16, 9, 966), (296, 424, 24, 13, 967), (166, 420, 12, 7, 968)]:
            fo.roca(F, x, y, rx_, ry_, roca_r, s, nieve=pino_n, contorno="#161a40")
        for (x, y, e, s) in [(276, 384, 2.6, 971), (290, 390, 1.6, 972), (214, 316, 1.2, 973)]:
            fo.cristales(F, x, y, e, cris, s, brillo="#60c8ff")
        # escarcha que brilla en la nieve de delante
        r = np.random.RandomState(974)
        for _ in range(160):
            x, y = r.uniform(0, W), r.uniform(290, HVISTA)
            if not suelo[int(y), int(x)] or lago[int(y), int(x)]: continue
            F.px(x, y, "#ffffff" if r.rand() < 0.5 else "#bfe8ff", 1.0 if y < BOTON_V - 10 else 0.5)
        # la franja del botón: dos piedras bajas con nieve, apagadas
        for (x, y, rx_, ry_, s) in [(204, 474, 9, 5, 975), (282, 492, 12, 6, 976)]:
            fo.roca(F, x, y, rx_, ry_, roca_r, s, nieve=pino_n, contorno="#161a40", sombra=0.8)


# ----------------------------------------------------------------------- V4: las ruinas a medianoche
class V4(Vertical):
    k = "V4"

    def arriba_virtual(self, F, fo, fase):
        YY, XX = fo.YY, fo.XX; m = _arriba(fo)
        LUNA = (60, 44)
        d_l = np.hypot(XX - LUNA[0], (YY - LUNA[1]) * 1.2)
        ramp = fo.rampa("#160a34", "#22104a", "#34145a", "#4c1866", "#6a1e6c", "#8c286c", "#b03a68", "#d45a64", "#f08a6a", n=13)
        t = 0.06 + 0.7 * potencia(YY / 132, 1.3) + 0.38 * np.exp(-(d_l / 80) ** 2) - 0.1 * XX / W
        pinta_ext(F, m, ramp, fo.rampa("#0a0420", "#10062a", n=2), np.clip(t, -1, 1))
        fo.halo(F, *LUNA, 110, "#ff6070", 0.35, 1.8, m=m)
        fo.halo(F, *LUNA, 40, "#ffb0a0", 0.4, 2.0, m=m)

    def arriba(self, F, fo, fase):
        """Más cielo de medianoche: estrellas y nubarrones morados, más oscuros arriba (donde va la barra)."""
        LUNA = (60, 44 + OFF)
        fo.estrellas(F, 90, 584, ["#f0d0ff", "#ffc8d8", "#c8a8f0"], OFF, evita=lambda x, y: math.hypot(x - LUNA[0], y - LUNA[1]) < 40, cruz=0.06)
        nub = fo.rampa("#14082a", "#1c0c36", "#24103e", "#30144c", "#42185a", "#581e64", "#7a2866", "#a43a64", "#d45c60", n=9)
        for (x0, x1, yb, alto, sb, o) in [(160, 340, 40, 14, 41, 0.16), (-20, 90, 74, 12, 42, 0.12), (200, 300, 110, 9, 43, 0.1)]:
            fo.racimo(F, fo.cumulo(x0, x1, yb, alto, sb + 20), nub, sb + 30, L=(-0.6, 0.6), base=yb, oscura=o + 0.08, glob=0.2,
                      borde_luz=("#ff8a70", 0.3), ruido=0.06, aplasta=0.55)

    def delante(self, F, fo, loc):
        YY, XX = fo.YY, fo.XX
        suelo = loc["suelo"]; piedra = loc["piedra"]
        drum = fo.rampa("#2a1838", "#40284c", "#5a3c5e", "#7a566e", "#a2747c", n=5)
        musg = fo.rampa("#1e3a3a", "#2a5040", "#3e6a48", n=3)
        cris = fo.rampa("#3a1a7a", "#6a2ab0", "#a050e0", "#e090ff", "#ffe0ff", n=5)
        # grietas con un hilo de magia, también delante
        r = np.random.RandomState(981)
        for (x, y) in [(236, 334), (176, 384), (288, 410), (40, 248)]:
            pts = []
            for k in range(r.randint(18, 30)):
                x += r.choice([-1, 0, 1]) * 1.3; y += r.choice([-1, 0, 0, 1]) * 0.8; pts.append((x, y))
            for (px_, py_) in pts: fo.halo(F, px_, py_, 5, "#a040ff", 0.12)
            for (px_, py_) in pts: F.px(px_, py_, "#e8b0ff"); F.px(px_ + 1, py_ + 1, "#3a1850")
        # un trozo de columna aún de pie, a la derecha, y tambores caídos
        columna_rota(F, fo, 298, 352, 13, 46, drum, 982)
        for (x, y, rx_, ry_, s) in [(232, 372, 17, 9, 983), (36, 256, 12, 7, 984), (170, 420, 13, 7, 985)]:
            fo.roca(F, x, y, rx_, ry_, drum, s, musgo=musg, contorno="#1e1030")
        for (x, y, e, s0) in [(262, 404, 2.4, 986), (196, 330, 1.4, 987), (318, 430, 1.6, 988)]:
            fo.cristales(F, x, y, e, cris, s0, 4, brillo="#c060ff")
        # un charco delante, con el cielo y la luna reflejados
        ch = suelo & (((XX + .5 - 236) / 30) ** 2 + ((YY + .5 - 424) / 5.5) ** 2 <= 1 + 0.2 * fo.ondas(XX, 990, [(1, 13), (0.5, 5)]))
        F.pinta(ch, fo.rampa("#24103e", "#34145a", "#4c1866", "#6a1e6c", "#a83a68", "#e07a70", n=6),
                0.25 + 0.25 * (np.sin(YY * 2.2 + fo.ondas(XX, 991, [(2, 9)])) > 0.5) + 0.35 * np.exp(-((XX - 226) / 5) ** 2), 0.7)
        F.plano(ch & ~np.roll(ch, 1, axis=0), "#1e1030"); F.plano(ch & ~np.roll(ch, -1, axis=0), "#b07070")
        # la franja del botón: un tambor bajo y apagado
        fo.roca(F, 230, 488, 14, 6, [tuple(np.array(c) * 0.85) for c in drum], 989, contorno="#1e1030", sombra=0.8)


LUGARES = {"V0": V0, "V1": V1, "V2": V2, "V3": V3, "V4": V4}
