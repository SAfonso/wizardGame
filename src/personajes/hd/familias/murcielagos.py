# Variantes del murciélago de escarcha (T08): Murciélago de brasas (V_MURC_BRASAS) y Murciélago de hojalata
# (V_MURC_HOJALATA). Lienzo de 128x96.
# No se copia el dibujo: se ejecuta villanos_hd.murcielago() tal cual, para que herede sus arreglos, con unos ganchos
# puestos solo mientras se dibuja:
#  - sus rampas (PIEL_M, MEMB_H) se cambian por las de la variante: mismo bicho, otro matiz en sombras y reflejos;
#  - cristal() y carambano() no pintan: apuntan dónde iba cada pieza de hielo, y ahí se pone el detalle del material
#    nuevo (lenguas de fuego, grietas y brasas que gotean; o remaches);
#  - la escarcha suelta (motas y velos claros sobre la membrana, el pelo y las orejas, y los copos) no se pinta;
#  - ojo() recibe el iris de la variante (ascuas, o latón).
import math, random
from contextlib import contextmanager
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp
import villanos_hd as VH
from villanos_hd import curva, lengua, grietas_ardientes

ESCARCHA_PX = {"#e8f8ff", "#d8f4ff", "#bfe6fb", "#9bdcff"}              # motas de escarcha y copos de la base
ESCARCHA_TINTE = {"#e8f8ff", "#d8f4ff"}                                  # velos de escarcha (membrana, canto de las orejas)
HUESO_BASE = tonos(["#d6cce8", "#a898c4", "#7c6c9c", "#574a74", "#3a3052", "#241c36"], 10)
UNA_BASE = tonos(["#f4ece0", "#c4b8aa", "#8e8478", "#5e5664", "#2e2834"], 7)


class CompMurc(Comp):
    """Comp que apunta el hielo en vez de pintarlo y se salta la escarcha suelta."""
    piel8 = memb8 = None

    def __init__(self, w, h):
        super().__init__(w, h)
        self.cristales, self.colgantes = [], []

    def px(self, pts, color):
        if color in ESCARCHA_PX: return
        if color == "#ffffff":                                              # blanco de escarcha: sobre pelo, membrana o en el aire
            quedan = []
            for x, y in pts:
                xi, yi = int(round(x)), int(round(y))
                if not (0 <= xi < self.w and 0 <= yi < self.h): continue
                i = self.dueno[yi, xi]
                if 0 <= i < len(self.piezas) and self.piezas[i][1] not in (self.piel8, self.memb8): quedan.append((x, y))
            pts = quedan
        super().px(pts, color)

    def tinte(self, m, color, f):
        if color in ESCARCHA_TINTE: return
        super().tinte(m, color, f)


def _cristal(C, x, y, ang, L, w):
    C.cristales.append((x, y, ang, L, w))


def _carambano(C, x, y, L, w, rnd):
    rnd.uniform(-0.25, 0.25); rnd.uniform(-0.3, 0.3)                        # gasta el azar igual que el carámbano de verdad
    C.colgantes.append((x, y, L, w))


@contextmanager
def parcheado(**cambios):
    viejos = {k: getattr(VH, k) for k in cambios}
    for k, v in cambios.items(): setattr(VH, k, v)
    try: yield
    finally:
        for k, v in viejos.items(): setattr(VH, k, v)


def base(piel, memb, iris, pupila):
    """Ejecuta el murciélago de la base con las rampas y el iris de la variante y sin hielo.
    Devuelve el lienzo y la máscara de la membrana; el hielo apartado queda en C.cristales y C.colgantes."""
    Cls = type("CompMurc", (CompMurc,), {"piel8": piel[8], "memb8": memb[8]})
    ojo0 = VH.ojo
    def ojo(C, x, y, rx, ry, _iris, **k):
        k["pupila"] = pupila
        return ojo0(C, x, y, rx, ry, iris, **k)
    with parcheado(Comp=Cls, PIEL_M=piel, MEMB_H=memb, cristal=_cristal, carambano=_carambano, ojo=ojo):
        C = VH.murcielago()
    return C, piezas_de(C, memb[8])


def piezas_de(C, perfil):
    """Lo que se ve de las piezas con ese perfil."""
    idx = [i for i, (_, p) in enumerate(C.piezas) if p == perfil]
    return np.isin(C.dueno, idx)


def recolorea(C, m, viejo, nuevo):
    """Cambia una rampa por otra en m, tono a tono (mismo sombreado, otro material)."""
    if not m.any(): return
    a = np.array([rgb(c) for c in viejo], float); b = np.array([rgb(c) for c in nuevo], np.uint8)
    c = C.rgb[m].astype(float)
    k = np.argmin(((c[:, None, :] - a[None]) ** 2).sum(2), axis=1)
    k = np.clip(np.round(k * (len(nuevo) - 1) / (len(viejo) - 1)).astype(int), 0, len(nuevo) - 1)
    C.rgb[m] = b[k]


# ================================================================ V_MURC_BRASAS
PIEL_B = tonos(["#bca2b4", "#90708a", "#684c64", "#4a3248", "#301e30", "#1c0e1a", "#0e060c"], 10)       # sombras hacia el rojo del fuego
# la membrana es fina en el borde y ahí deja ver la brasa: de ascua viva (borde) a piel chamuscada (dentro)
MEMB_B = tonos(["#ffc458", "#f27a22", "#c8401a", "#8a2a1e", "#5a2026", "#3e1a26", "#2c1420", "#1c0c14"], 10)
HUESO_B = tonos(["#c8aab0", "#9a7880", "#6e4e5a", "#4c3240", "#321e2a", "#1e1018"], 10)                # huesos tiznados
BRASA = ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#e04a1a", "#b8261a", "#7a1410"]
IRIS_B = ["#fff4b0", "#ffd860", "#ffad38", "#e04a1a", "#8a1a10"]


def _grieta(rnd, x, y, ang, L, paso=2.6):
    """Grieta que avanza quebrándose un poco a cada paso, como en una ascua que se abre."""
    pts = [(x, y)]
    for _ in range(int(L / paso)):
        ang += rnd.uniform(-0.55, 0.55)
        x += math.cos(ang) * paso; y += math.sin(ang) * paso; pts.append((x, y))
    return pts


def _brillo(C, x, y, r, f, color="#ff8a2a", solo=None):
    """El fuego ilumina lo que tiene cerca: tinte que se apaga con la distancia."""
    d = np.hypot(C.xx - x, C.yy - y); g = np.clip(1 - d / r, 0, 1) ** 1.5 * f
    m = (g > 0.02) & (C.dueno >= 0)
    if solo is not None: m &= solo
    cc = np.array(rgb(color), float)
    C.rgb[m] = np.clip(C.rgb[m] * (1 - g[m, None]) + cc * g[m, None] * 1.1, 0, 255).astype(np.uint8)


def chispa(C, x, y, r, ang=-1.2):
    """Chispa: una pavesa alargada en la dirección en que vuela, núcleo amarillo claro y cola que se enfría."""
    cola = (x - math.cos(ang) * r * 2.6, y - math.sin(ang) * r * 2.6)
    m = C.capsula((x, y), cola, r, r * 0.45)
    t = np.clip(np.hypot(C.xx - x, C.yy - y) / (r * 2.8), 0, 1)
    C.pieza(m, C.color(np.clip(1 - t * 0.9 - 0.1, 0, 1), BRASA, dither=0.2), perfil=BRASA[6])
    C.px([(x - 0.3, y - 0.3)], "#fff4b0")


def murcielago_brasas():
    C, mem = base(PIEL_B, MEMB_B, IRIS_B, "#1a0604")
    rnd = random.Random(19)
    recolorea(C, piezas_de(C, HUESO_BASE[8]), HUESO_BASE, HUESO_B)
    fuera = C.dueno < 0
    lejos = np.clip((np.abs(C.xx - 64) - 20) / 40, 0, 1)
    # ---- arde hacia fuera: junto al cuerpo la membrana se apaga (solo queda tizne), en la punta brilla entera
    cerca = mem & (lejos < 0.55)
    f = ((0.55 - lejos) / 0.55 * 0.55)[cerca][:, None]
    C.rgb[cerca] = (C.rgb[cerca] * (1 - f) + np.array(rgb("#2a1420"), float) * f).astype(np.uint8)
    # brasa viva en el borde de abajo (el festón entre los dedos): banda caliente que va de rojo a amarillo
    for k, f_, c in ((4, 0.3, "#7a1410"), (3, 0.45, "#b8261a"), (2, 0.6, "#e04a1a"), (1, 0.8, "#f27a22")):
        b = mem & np.roll(fuera, -k, axis=0)
        ff = (f_ * (0.2 + 0.8 * lejos))[b][:, None]
        C.rgb[b] = (C.rgb[b] * (1 - ff) + np.array(rgb(c), float) * ff).astype(np.uint8)
    C.rgb[mem & np.roll(fuera, -1, axis=0) & (lejos > 0.5)] = rgb("#ffad38")
    # grietas de brasa: nacen bajo el hueso del brazo (donde la escarcha tenía sus cristales) y bajan abriéndose
    for x, y, ang_, L, w in C.cristales:
        if L < 5: continue
        dd = 1 if x > 64 else -1
        a = math.pi / 2 + dd * rnd.uniform(-0.1, 0.5)
        g = _grieta(rnd, x, y + 3, a, rnd.uniform(7, 12))
        rama = _grieta(rnd, *g[len(g) // 2], a + rnd.choice((-0.9, 0.9)), rnd.uniform(3, 6))
        grietas_ardientes(C, mem, [g, rama], ancho=1.5 if lejos[int(y), int(x)] > 0.4 else 1.1, alcance=5)
    ys, xs = np.where(mem & np.roll(fuera, -2, axis=0) & (lejos > 0.35))                 # y otras suben desde el borde que arde
    for k in rnd.sample(range(len(xs)), min(len(xs), 6)):
        g = _grieta(rnd, xs[k], ys[k], -math.pi / 2 + rnd.uniform(-0.6, 0.6), rnd.uniform(5, 9))
        grietas_ardientes(C, mem, [g], ancho=1.1, alcance=4)
    # ---- lenguas de fuego donde estaban los cristales: salen del hueso, se tumban hacia fuera y alumbran alrededor
    for x, y, ang_, L, w in C.cristales: _brillo(C, x, y - 2, 8 + L, 0.35)
    sil0 = C.dueno >= 0; n0 = len(C.piezas)
    for x, y, ang_, L, w in C.cristales:
        dd = 1 if x > 64 else -1
        h = L * 1.05 + 3.5 + rnd.uniform(-0.6, 0.6)
        lean = math.cos(ang_) * L * 0.8
        if L >= 6: lengua(C, x + dd * w * 1.2, y + 1.8, max(1.8, w * 0.95), h * 0.6, lean=lean * 1.2, onda=dd * 0.5)
        lengua(C, x, y + 1.4, max(2.2, w * 1.4), h, lean=lean, onda=-dd * 0.9)
    # las puntas que se quedan en un hilo de un píxel, fuera del ala, se apagan (nada de trazos sueltos)
    fuego = (C.dueno >= n0) & ~sil0
    hilo = fuego & ~ndimage.binary_opening(fuego, structure=np.ones((2, 2), bool))
    C.dueno[hilo] = -1
    # ---- de las puntas de los dedos y del festón se descuelga una brasa a punto de caer
    for x, y, L, w in C.colgantes:
        l = min(5.5, L * 0.45 + 1.2); r = max(1.2, w * 0.8)
        gota = C.poly(curva([(x - r, y), (x + r, y), (x + r * 0.7, y + l * 0.6), (x, y + l), (x - r * 0.7, y + l * 0.6)], 6))
        C.pieza(gota, C.color(np.clip(1 - (C.yy - y) / (l + 1.5), 0, 1) * 0.75 + 0.15, BRASA, dither=0.2), perfil=BRASA[6])
        C.px([(x - 0.4, y + 0.8)], "#fff4b0")
    # ---- el cuerpo recibe la luz de las alas por los lados y desde abajo (no se recolorea: solo el rebote)
    cuerpo = (C.dueno >= 0) & ~mem & (np.abs(C.xx - 64) < 15) & (C.yy > 22)
    for d in (-1, 1): _brillo(C, 64 + d * 22, 46, 15, 0.42, "#f27a22", solo=cuerpo)
    _brillo(C, 64, 74, 13, 0.3, "#e04a1a", solo=cuerpo)
    # ---- chispas que suelta al volar: pocas, de tamaños distintos, que suben y se apartan de las alas
    for x, y, r, a in [(16, 72, 1.3, -1.9), (30, 82, 0.9, -1.6), (104, 76, 1.4, -1.2), (114, 64, 0.9, -1.0), (88, 88, 1.0, -1.4)]:
        chispa(C, x, y, r, a)
    return C


# ================================================================ V_MURC_HOJALATA
PIEL_H = tonos(["#f4f4fc", "#c0bed4", "#9894ae", "#74708c", "#55526c", "#3c3a50", "#29273a", "#191824"], 10)   # chapa gris, sombra fría
MEMB_HJ = tonos(["#f4f2ff", "#d0cce4", "#a49ec0", "#7a7498", "#565070", "#3c3854", "#2a2640", "#1c1a2c"], 10)
LATA = tonos(["#ffffff", "#d8d8ea", "#a8a8c0", "#7c7c96", "#56566e", "#3a3a4e", "#242432"], 10)
IRIS_H = ["#fff8d0", "#ffe070", "#e0aa30", "#a87018", "#5a3a0c"]
OXIDO = "#a0522a"


def tuerca(C, x, y, r, rot, ramp=LATA, detras=None):
    """Tuerca hexagonal vista de frente: cara plana, chaflán en seis facetas (cada una con la luz de su lado),
    esquinas gastadas y agujero con la sombra arriba a la izquierda y el labio claro abajo a la derecha.
    detras: lo que la tapa (no se pinta ahí)."""
    ok = np.ones((C.h, C.w), bool) if detras is None else ~detras
    ext, cara = [], []
    for k in range(6):
        a = rot + k * math.pi / 3
        for e in (-0.12, 0.12): ext.append((x + math.cos(a + e) * r, y + math.sin(a + e) * r))
        cara.append((x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72))
    m = C.poly(ext)
    ang = np.arctan2(C.yy - y, C.xx - x) - rot
    k = np.floor((ang + math.pi / 6) / (math.pi / 3)) * (math.pi / 3) + rot         # normal de la faceta de cada píxel
    I = C._I(np.cos(k) * 0.7, np.sin(k) * 0.7, np.ones_like(k), spec=0.5, brillo=8) * 0.85 + 0.12
    C.pieza(m & ok, C.color(I, ramp, dither=0.1), perfil=ramp[-1])
    mc = C.poly(cara)
    C.pieza(mc & ok, C.color(np.clip(C.I_esfera(x - r * 0.8, y - r * 0.8, r * 2.4, r * 2.4, spec=0.6) * 0.8 + 0.25, 0, 1), ramp, dither=0.2), perfil=ramp[4])
    ag = C.elipse(x, y, r * 0.36, r * 0.36)
    C.pieza(ag & ok, C.color(np.clip(0.75 - C.I_esfera(x + 0.5, y + 0.5, r * 0.4, r * 0.4) * 0.7, 0, 1), ramp[3:], dither=0), perfil=ramp[-1])
    return m


def remache(C, x, y, r=1.3):
    C.pieza(C.elipse(x, y, r, r), C.color(C.I_esfera(x - 0.4, y - 0.4, r, r, spec=0.9, brillo=14), LATA, dither=0), perfil=LATA[7])


def murcielago_hojalata():
    C, mem = base(PIEL_H, MEMB_HJ, IRIS_H, "#1a1006")
    rnd = random.Random(46)
    recolorea(C, piezas_de(C, HUESO_BASE[8]), HUESO_BASE, LATA)                    # los huesos son varillas de hojalata
    sil = C.dueno >= 0; fuera = ~sil
    # ---- chapa: la membrana brilla en bandas anchas en diagonal, como hojalata pulida (luz arriba a la izquierda)
    for d in (-1, 1):
        u = (C.xx - 64) * d * 0.8 + C.yy * 0.6
        banda = np.exp(-((u - (34 if d < 0 else 40)) / 5.5) ** 2) * (0.5 if d < 0 else 0.3) + np.exp(-((u - 58) / 3.5) ** 2) * 0.2
        m = mem & ((C.xx - 64) * d > 0)
        f = (banda * (0.75 + 0.5 * BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4]))[m][:, None]
        C.rgb[m] = np.clip(C.rgb[m] * (1 - f) + np.array(rgb("#f4f2ff")) * f, 0, 255).astype(np.uint8)
    # ---- borde enrollado: el festón de la chapa lleva un dobladillo redondo (claro encima, oscuro debajo)
    b1 = mem & np.roll(fuera, -1, axis=0); b2 = mem & np.roll(fuera, -2, axis=0) & ~b1
    C.rgb[b2] = (C.rgb[b2] * 0.4 + np.array(rgb("#e6e4f4")) * 0.6).astype(np.uint8)
    C.rgb[b1] = (C.rgb[b1] * 0.6).astype(np.uint8)
    # ---- abolladuras: hoyo con la sombra arriba a la izquierda y el labio claro abajo a la derecha
    for x0, y0, rx, ry in [(20, 42, 3.4, 2.6), (106, 30, 3.0, 2.3), (96, 46, 2.4, 1.9)]:
        ab = C.elipse(x0, y0, rx, ry) & mem
        if ab.any():
            I = 1 - C.I_esfera(x0, y0, rx, ry)
            f = np.clip((I - 0.45) * 0.9, -0.35, 0.45)[ab][:, None]
            C.rgb[ab] = np.clip(C.rgb[ab] * (1 + f), 0, 255).astype(np.uint8)
    # ---- remaches donde la escarcha tenía sus cristales, clavando la chapa al hueso; un velo de óxido bajo algunos
    for x, y, ang_, L, w in C.cristales:
        yr = y + 3.4                                                                     # en la chapa, justo bajo el hueso
        if rnd.random() < 0.5: C.tinte(C.elipse(x + 1.0, yr + 2.4, 2.2, 1.7) & mem, OXIDO, 0.4)
        C.oscurece(C.elipse(x + 0.9, yr + 0.9, 2.0, 2.0) & mem, 0.6)                      # sombra de contacto de la cabeza del remache
        remache(C, x, yr, 1.7)
    cuerpo = piezas_de(C, PIEL_H[8])
    # ---- la chapa del cuerpo es lisa: se suaviza el moteado del pelo (sin perder la forma de cada escama) y
    #      se vuelve a la rampa, así cada escama estampada lee como un solo plano de metal
    lisa = cuerpo & (np.abs(C.xx - 64) < 15) & (C.yy > 22) & (C.yy < 70)
    L_ = C.rgb.astype(float) @ np.array([0.3, 0.55, 0.15])
    k_ = ndimage.gaussian_filter(L_ * lisa, 0.9) / np.maximum(ndimage.gaussian_filter(lisa.astype(float), 0.9), 1e-6)
    Lm = (0.4 * L_ + 0.6 * k_)[lisa]
    R_ = np.array([rgb(c) for c in PIEL_H], float); LR = R_ @ np.array([0.3, 0.55, 0.15])
    C.rgb[lisa] = R_[np.argmin(np.abs(Lm[:, None] - LR[None]), axis=1)].astype(np.uint8)
    # ---- el cuerpo y la cabeza son de chapa: brillo especular arriba a la izquierda de cada volumen
    for zona in (cuerpo & (C.yy > 22) & (C.yy < 40) & (np.abs(C.xx - 64) < 12), cuerpo & (C.yy >= 40) & (C.yy < 70) & (np.abs(C.xx - 64) < 14)):
        ys_, xs_ = np.where(zona)
        if not len(ys_): continue
        cx, cy = xs_.mean(), ys_.mean(); rx, ry = (xs_.max() - xs_.min()) / 2 + 1, (ys_.max() - ys_.min()) / 2 + 1
        S = np.clip(C.I_esfera(cx, cy, rx, ry, spec=1.0, brillo=10) - C.I_esfera(cx, cy, rx, ry), 0, 1)
        S = np.where(S > 0.12, S, 0)[zona][:, None] * 0.85
        C.rgb[zona] = np.clip(C.rgb[zona] * (1 - S) + np.array(rgb("#f6f6ff")) * S, 0, 255).astype(np.uint8)
    # entre escama y escama el perfil es una junta de chapa (tono medio), no una raya negra
    for i, (m_, p_) in enumerate(C.piezas):
        if p_ == PIEL_H[8] and (C.dueno == i).any() and (m_ & lisa).any(): C.piezas[i] = (m_, PIEL_H[6])
    # ---- tuerca agarrada con las dos patas: va detrás de las garras, que se vuelven a poner encima
    garras = piezas_de(C, UNA_BASE[4])
    g_col = C.rgb.copy(); g_dueno = C.dueno.copy()
    tuerca(C, 64, 76.4, 7.0, 0.12, detras=sil & ~garras)
    for i in sorted(set(g_dueno[garras].tolist())):
        mm = g_dueno == i
        C.pieza(mm, g_col, perfil=UNA_BASE[4])
    # ---- tuercas que te tira desde arriba: caen girando, cada una en otro ángulo y a otra distancia
    for x, y, r, rot in [(26, 74, 4.4, 0.35), (102, 80, 4.0, 0.1), (42, 88, 3.4, 0.7)]:
        tuerca(C, x, y, r, rot)
    return C


GUIONES = {"V_MURC_BRASAS": murcielago_brasas, "V_MURC_HOJALATA": murcielago_hojalata}
