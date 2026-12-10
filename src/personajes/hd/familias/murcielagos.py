# Variantes del murciélago de escarcha (T08): Murciélago de brasas (V_MURC_BRASAS) y Murciélago de hojalata
# (V_MURC_HOJALATA). Lienzo de 128x96.
# No se copia el dibujo: se ejecuta villanos_hd.murcielago() tal cual, para que herede su forma y sus arreglos, con
# unos ganchos puestos solo mientras se dibuja:
#  - sus rampas (PIEL_M, MEMB_H) se cambian por las de la variante: mismo bicho, otro matiz en sombras y reflejos;
#  - cristal() y carambano() no pintan: apuntan dónde iba cada pieza de hielo, y ahí va el detalle del material nuevo
#    (lenguas de fuego y brasas que gotean; o remaches);
#  - las venas de la membrana no se pintan: se apuntan, y por ellas se abren las grietas de brasa;
#  - la escarcha suelta (motas y velos claros sobre la membrana, el pelo y las orejas, y los copos) no se pinta;
#  - ojo() recibe el iris de la variante (ascuas, o latón).
# Encima, cada variante rehace en su material el cuerpo (mechones grandes en V, o placas de chapa), las garras y
# la membrana, sin tocar la silueta ni la postura de la base.
import math, random
from contextlib import contextmanager
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER, LIGHT
from hd import tonos
from hd2 import Comp
import villanos_hd as VH
from villanos_hd import curva, bezier

ESCARCHA_PX = {"#e8f8ff", "#d8f4ff", "#bfe6fb", "#9bdcff"}              # motas de escarcha y copos de la base
ESCARCHA_TINTE = {"#e8f8ff", "#d8f4ff"}                                  # velos de escarcha (membrana, canto de las orejas)
HUESO_BASE = tonos(["#d6cce8", "#a898c4", "#7c6c9c", "#574a74", "#3a3052", "#241c36"], 10)
UNA_BASE = tonos(["#f4ece0", "#c4b8aa", "#8e8478", "#5e5664", "#2e2834"], 7)
DIENTE = tonos(["#ffffff", "#f4f6fa", "#d8dce6", "#a4a8b8", "#6a6c80"], 6)


class CompMurc(Comp):
    """Comp que apunta el hielo y las venas en vez de pintarlos y se salta la escarcha suelta."""
    piel8 = memb8 = None
    venas_col = ()

    def __init__(self, w, h):
        super().__init__(w, h)
        self.cristales, self.colgantes, self.venas = [], [], []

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

    def trazo(self, pts, color, solo=None):
        if solo is not None and color in self.venas_col:                    # venas de la membrana: se apuntan
            if color != self.venas_col[-1]: self.venas.append(list(pts))
            return
        super().trazo(pts, color, solo)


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
    Cls = type("CompMurc", (CompMurc,), {"piel8": piel[8], "memb8": memb[8], "venas_col": (memb[7], memb[6], memb[1])})
    ojo0 = VH.ojo
    def ojo(C, x, y, rx, ry, _iris, **k):
        k["pupila"] = pupila
        n0 = len(C.piezas)
        r = ojo0(C, x, y, rx, ry, iris, **k)
        C.ojos = getattr(C, "ojos", []) + list(range(n0, len(C.piezas)))   # qué piezas son los ojos (cuenca, globo, párpado)
        return r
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


def mezcla(C, m, color, f):
    """Funde m hacia color con una fuerza f que puede variar por píxel."""
    if not m.any(): return
    f = np.broadcast_to(f, m.shape)[m][:, None] if np.ndim(f) else f
    C.rgb[m] = np.clip(C.rgb[m] * (1 - f) + np.array(rgb(color), float) * f, 0, 255).astype(np.uint8)


def geo_ala(d):
    """Los puntos del ala de la base (los mismos que calcula villanos_hd.ala), para poner encima el material."""
    X = lambda v: 64 + d * v
    S, E, W = (X(7), 49), (X(23), 40.5), (X(36), 23.5)
    tips = [(X(61), 13), (X(62.5), 36), (X(53), 54), (X(38), 60.5)]
    B = (X(8), 60)
    mids, qs = [], []
    for t_ in tips:
        mx, my = W[0] + (t_[0] - W[0]) * 0.52, W[1] + (t_[1] - W[1]) * 0.52
        L = math.hypot(t_[0] - W[0], t_[1] - W[1]); nx, ny = -(t_[1] - W[1]) / L, (t_[0] - W[0]) / L
        mids.append((mx + nx * 1.6 * d, my + ny * 1.6 * d))
    for m_, t_ in zip(mids, tips): qs.append((m_[0] + (t_[0] - m_[0]) * 0.55, m_[1] + (t_[1] - m_[1]) * 0.55))
    huesos = [(S, E), (E, W)] + [(W, m_) for m_ in mids] + list(zip(mids, qs)) + list(zip(qs, tips))
    return dict(S=S, E=E, W=W, tips=tips, mids=mids, qs=qs, B=B, huesos=huesos)


def panos(C, mem, d):
    """Volumen de cada paño de membrana entre dos dedos (se abomba como una vela)."""
    g = geo_ala(d); I = np.zeros((C.h, C.w)); hecho = np.zeros((C.h, C.w), bool)
    lado = mem & ((C.xx - 64) * d > 0)
    for k in range(3):
        p = C.poly([g["W"], g["mids"][k], g["tips"][k], g["tips"][k + 1], g["mids"][k + 1]]) & lado
        I[p] = C.I_borde(p, R=6, spec=0.1)[p]; hecho |= p
    resto = lado & ~hecho
    I[resto] = C.I_borde(resto, R=6, spec=0.1)[resto]
    return I


def normales(m, R=4.0, suave=0.8):
    """Normal de una pieza abombada a partir de la distancia a su borde."""
    dt = ndimage.distance_transform_edt(m); t = np.clip(dt / R, 0, 1)
    h = ndimage.gaussian_filter(np.sqrt(1 - (1 - t) ** 2) * R, suave)
    gy, gx = np.gradient(h); n = np.sqrt(gx * gx + gy * gy + 1)
    return -gx / n, -gy / n, 1 / n


# ---------------------------------------------------------------- cuerpo rehecho: mechones grandes o placas
def mechones(C, zona, rnd, w=(2.9, 3.4), L=(6.0, 7.0), paso=4.3, y0=64.5, y1=37.5, redondo=False):
    """Mechones (o escamas) en filas, pintados de abajo arriba: cada fila tapa la raíz de la de debajo.
    Devuelve el mapa de qué mechón es cada píxel y la lista de mechones."""
    ide = np.full((C.h, C.w), -1); lista = []
    ys_, xs_ = np.nonzero(zona)
    for fila, y in enumerate(np.arange(y0, y1, -paso)):
        fila_m = zona[int(min(C.h - 1, y + 2.5))]
        if not fila_m.any(): continue
        xa, xb = np.nonzero(fila_m)[0][[0, -1]]
        ww = (w[0] + w[1]) / 2
        n = max(2, int(round((xb - xa + 1) / (2 * ww * 0.92))))
        pasox = (xb - xa + 1) / n
        for k in range(n + (fila % 2)):
            x = xa + pasox * (k + (0.5 if fila % 2 == 0 else 0.0)) + rnd.uniform(-0.5, 0.5)
            wi, Li = rnd.uniform(*w), rnd.uniform(*L)
            inc = (x - 64) * 0.07 + rnd.uniform(-0.3, 0.3)
            tip = (x + inc, y + Li)
            if redondo:
                pts = [(x - wi, y), (x - wi * 1.02, y + Li * 0.5), (x - wi * 0.7 + inc * 0.5, y + Li * 0.88), (tip[0], tip[1]),
                       (x + wi * 0.7 + inc * 0.5, y + Li * 0.88), (x + wi * 1.02, y + Li * 0.5), (x + wi, y), (x, y - 1.2)]
            else:
                pts = [(x - wi, y), (x - wi * 0.85, y + Li * 0.5), tip, (x + wi * 0.9, y + Li * 0.45), (x + wi, y), (x, y - 1.2)]
            g = C.poly(curva(pts, 6)) & zona
            if not g.any(): continue
            ide[g] = len(lista); lista.append((x, y, wi, Li, tip))
    # los huecos que quedan entre mechones son del mechón más cercano (nada de juntas sueltas)
    hueco = zona & (ide < 0)
    if hueco.any() and (ide >= 0).any():
        _, (iy, ix) = ndimage.distance_transform_edt(ide < 0, return_indices=True)
        ide[hueco] = ide[iy[hueco], ix[hueco]]
    return ide, lista


def rehacer_cuerpo(C, piel, pinta, hasta=None, extra=None):
    """Repinta el pecho, la barriga y los hombros con pinta(zona) -> (máscara, color). La cabeza, las orejas y el
    collar se vuelven a poner encima (mismo color, mismo orden), así tapan el cuerpo con su sombra de contacto.
    hasta: las piezas desde esa en adelante (pies, garras) se quedan debajo del cuerpo. extra: zona que se añade
    (una barriga más redonda)."""
    cent = [i for i, (m, p) in enumerate(C.piezas) if p == piel[8] and m[58, 64]]
    i_pel = max(cent)
    cuerpo = np.isin(C.dueno, cent)
    cab = (C.dueno > i_pel) & ((C.dueno < hasta) if hasta is not None else True)
    hombros = (C.elipse(50.0, 46.4, 5.2, 4.8) | C.elipse(78.0, 46.4, 5.2, 4.8)) & ~cab
    zona = (cuerpo | hombros)
    zona |= ndimage.binary_dilation(zona) & (C.yy > 49) & ~cab                  # el pelo del borde sobresale un poco
    if extra is not None: zona |= extra & ~cab
    m, col = pinta(zona & ~cab)
    m &= ~cab
    guardado, dueno0 = C.rgb.copy(), C.dueno.copy()
    C.pieza(m, col, perfil=piel[8])
    i_cuerpo = len(C.piezas) - 1
    for i in range(i_pel + 1, i_cuerpo if hasta is None else hasta):
        vis = dueno0 == i
        if not vis.any(): continue
        perfil = C.piezas[i][1]
        if perfil == piel[8] and 21 < C.yy[vis].mean() < 46: perfil = piel[6]     # coronilla, cabeza y collar: junta suave, no tinta
        if perfil == DIENTE[5]: perfil = DIENTE[3]                                # colmillos: que no se queden en gris
        C.pieza(vis, guardado, perfil=perfil)
    return m


def garras(C, x, y, d, ramp, perfil, puntas, r0=1.25, punta=0.75, luz=1.0):
    """Tres garras curvas con volumen que salen del pie: luz arriba a la izquierda y la punta oscura y afilada.
    puntas: para cada garra, los cuatro puntos de su curva (de la raíz a la punta)."""
    for pts4 in puntas:
        pts = bezier(pts4, 8)
        gm = np.zeros((C.h, C.w), bool); gI = np.zeros((C.h, C.w)); gt = np.zeros((C.h, C.w))
        n = len(pts) - 1
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            ra = r0 * (1 - i / n) + 0.3 * i / n; rb = r0 * (1 - (i + 1) / n) + 0.3 * (i + 1) / n
            mm = C.capsula(a, b, ra, rb); nuevo = mm & ~gm
            gI[nuevo] = C.I_cil(a, b, ra + 0.35, spec=0.7, brillo=14)[nuevo]; gt[nuevo] = i / n; gm |= mm
        I = np.clip(gI * luz * (1 - punta * np.clip((gt - 0.4) / 0.5, 0, 1)), 0, 1)      # la punta, córnea y oscura
        C.pieza(gm, C.color(I, ramp, dither=0), perfil=perfil)
        C.px([(pts[2][0] - 0.5, pts[2][1] - 0.5)], ramp[0])


def quita(C, perfil):
    """Borra lo que se ve de las piezas con ese perfil (quedan como fondo)."""
    m = piezas_de(C, perfil); C.dueno[m] = -1
    return m


# ================================================================ V_MURC_BRASAS
# pelo tiznado: el lila frío de la escarcha pasa a un pardo de hollín con las sombras hacia el rojo
PIEL_B = tonos(["#b08a80", "#82605a", "#5c3e42", "#3e2632", "#281822", "#180c14", "#0a0408"], 10)
MEMB_B = tonos(["#ffc458", "#f27a22", "#c8401a", "#8a2a1e", "#5a2026", "#3e1a26", "#2c1420", "#1c0c14"], 10)
HUESO_B = tonos(["#d0aca6", "#a07a78", "#725058", "#4e3440", "#331f2a", "#1e1018"], 10)                # huesos tiznados
CARBON = tonos(["#7a6a6c", "#58484c", "#3c2e34", "#2a1e24", "#1c1218", "#120a0e"], 9)                 # costra carbonizada
BRASA = ["#fff4b0", "#ffd860", "#ffad38", "#f27a22", "#e04a1a", "#b8261a", "#7a1410"]
IRIS_B = ["#fff4b0", "#ffd860", "#ffad38", "#e04a1a", "#8a1a10"]
OREJA_B = tonos(["#d8a08c", "#a8645a", "#74403e", "#4a2428", "#2a1218"], 7)
UNA_B = tonos(["#f0dcc8", "#c0a490", "#86685e", "#4e3638", "#24141a"], 8)


def lengua_d(C, x, y, w, h, lean, onda, d):
    """Lengua de fuego (como villanos_hd.lengua) que se tumba hacia el lado d: en el ala izquierda se dibuja en espejo,
    para que tenga la misma forma y altura que en la derecha."""
    lean, onda = abs(lean), onda * d
    ctrl = [(-w, 1), (-w * 0.85 + lean * 0.15, -h * 0.28), (-w * 0.45 + lean * 0.5 + onda, -h * 0.62),
            (lean, -h), (w * 0.25 + lean * 0.65 - onda, -h * 0.5), (w * 0.8 + lean * 0.2, -h * 0.22), (w, 1)]
    m = C.poly([(x + d * px, y + py) for px, py in curva(ctrl, 10)])
    if not m.any(): return m
    t = np.clip((y - C.yy) / h, 0, 1)
    eje = x + d * (lean * t ** 1.3 + onda * np.sin(t * math.pi) * 0.7)
    lado = np.abs(C.xx - eje) / np.maximum(0.8, w * (1 - t) ** 0.8)
    calor = np.clip(1 - t * 0.85 - lado * 0.55 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.18, 0, 1)
    pal = BRASA[::-1]
    idx = np.clip((calor * (len(pal) - 0.01)).astype(int), 0, len(pal) - 1)
    C.pieza(m, np.array([rgb(c) for c in pal])[idx].astype(np.uint8))
    return m


def chispa(C, x, y, r, ang=-1.2):
    """Chispa: una pavesa alargada en la dirección en que vuela, núcleo amarillo claro y cola que se enfría."""
    cola = (x - math.cos(ang) * r * 2.6, y - math.sin(ang) * r * 2.6)
    m = C.capsula((x, y), cola, r, r * 0.45)
    t = np.clip(np.hypot(C.xx - x, C.yy - y) / (r * 2.8), 0, 1)
    C.pieza(m, C.color(np.clip(1 - t * 0.9 - 0.1, 0, 1), BRASA, dither=0.2), perfil=BRASA[6])
    C.px([(x - 0.3, y - 0.3)], "#fff4b0")


def pelo_hollin(C, rnd, hasta=None):
    """El cuerpo, de mechones en V que se solapan en filas (cada fila tapa la raíz de la de debajo): el lomo de cada
    mechón, a la izquierda, coge la luz y acaba en una punta clara; su lado derecho y la sombra que deja su punta en
    el de debajo, oscuros. La barriga es panzuda y redonda, y los mechones de abajo rompen el contorno con sus
    puntas. Entre mechón y mechón asoma alguna brasa y la ceniza se queda en alguna punta."""
    barriga = C.elipse(64, 59.5, 11.2, 8.6) | C.elipse(64, 63.2, 8.4, 5.6)
    def pinta(zona):
        ext = zona | (ndimage.binary_dilation(zona, iterations=2) & (C.yy > 60))   # las puntas de abajo sobresalen
        ide = np.full((C.h, C.w), -1); lista = []
        rr = random.Random(23)
        ys = []; y = 66.0
        while y > 36.5: ys.append(y); y -= rr.uniform(3.4, 4.9)
        for fila, y in enumerate(ys):
            fm = zona[int(min(C.h - 1, y + 2))]
            if not fm.any(): continue
            xa, xb = np.nonzero(fm)[0][[0, -1]]
            n = max(2, int(round((xb - xa + 1) / 7.0)))
            paso = (xb - xa + 1) / n
            centro = (xa + xb) / 2 + (0 if fila % 2 == 0 else paso / 2)    # la fila de abajo, con un mechón en el centro
            for k in range(-n, n + 1):
                x = centro + paso * k + (rr.uniform(-1.3, 1.3) if fila else rr.uniform(-0.4, 0.4))
                if x < xa - 1.5 or x > xb + 1.5: continue
                w, L = rr.uniform(3.0, 4.6), rr.uniform(5.0, 7.8) * (0.85 if y < 42 else 1.0)
                inc = (x - 64) * 0.08 + rr.uniform(-1.1, 1.1)
                tip = (x + inc, y + L)
                pts = [(x - w, y - 0.5), (x - w * 0.95, y + L * 0.45), (x - w * 0.35 + inc * 0.6, y + L * 0.82), tip,
                       (x + w * 0.5 + inc * 0.6, y + L * 0.7), (x + w, y + L * 0.3), (x + w * 0.9, y - 0.5), (x, y - 1.5)]
                g = C.poly(curva(pts, 6)) & ext
                if not g.any(): continue
                ide[g] = len(lista); lista.append((x, y, w, L, tip))
        hueco = zona & (ide < 0)
        if hueco.any():
            _, (iy, ix) = ndimage.distance_transform_edt(ide < 0, return_indices=True)
            ide[hueco] = ide[iy[hueco], ix[hueco]]
        m = ide >= 0
        Ig = C.I_esfera(57, 45, 19, 24, spec=0.1)                          # el volumen del conjunto, luz arriba a la izquierda
        Il = np.zeros((C.h, C.w)); T = np.zeros((C.h, C.w)); U = np.zeros((C.h, C.w))
        for i, (x, y, w, L, tip) in enumerate(lista):
            g = ide == i
            t = np.clip((C.yy - y) / L, 0, 1)
            eje = x + t * (tip[0] - x)
            u = (C.xx - eje) / np.maximum(0.8, w * (1 - t * 0.8))           # de través: -1 (lomo, a la izquierda) a 1
            T[g] = t[g]; U[g] = u[g]
            Il[g] = np.clip(0.62 - 0.42 * u - 0.12 * t, 0, 1)[g]
        I = np.clip(0.1 + Il * 0.52 + Ig * 0.5, 0, 1)
        col = C.color(I, PIEL_B, dither=0)
        C._dbg = (ide, lista)
        # sombra que deja la punta de cada mechón sobre el de debajo (abajo y algo a la derecha)
        sombra = np.zeros((C.h, C.w), bool)
        for dy, dx in ((1, 0), (1, 1), (2, 1)):
            arr = np.roll(np.roll(ide, dy, 0), dx, 1); Ta = np.roll(np.roll(T, dy, 0), dx, 1)
            sombra |= m & (arr > ide) & (arr >= 0) & (Ta > 0.35)
        col[sombra] = (col[sombra] * 0.55).astype(np.uint8)
        # lomo claro que acaba en la punta: hilo de luz en el borde izquierdo de cada mechón, solo donde da la luz
        lomo = m & ~sombra & (U < -0.45) & (T > 0.15) & (Ig > 0.25)
        col[lomo] = np.maximum(col[lomo], np.array(rgb(PIEL_B[2 if 1 else 3])))
        punta = m & ~sombra & (T > 0.7) & (U < 0.2) & (Ig > 0.45)
        col[punta] = np.maximum(col[punta], np.array(rgb(PIEL_B[1])))
        # el lado derecho de cada mechón, en sombra
        dcha = m & (U > 0.55) & (T < 0.9)
        col[dcha] = (col[dcha] * 0.8).astype(np.uint8)
        # brasas entre mechones (abajo, donde la sombra es honda) y ceniza clara en alguna punta
        cands = [(x, y, L, tip) for (x, y, w, L, tip) in lista if 50 < tip[1] < 68]
        rr.shuffle(cands)
        for (x, y, L, tip) in cands[:3]:
            bx, by = int(round(tip[0] + 1.2)), int(round(tip[1] + 0.6))
            if m[by, bx]:
                col[by, bx] = rgb("#e04a1a")
                if m[by, bx + 1]: col[by, bx + 1] = rgb("#7a1410")
                if m[by - 1, bx]: col[by - 1, bx] = rgb("#ffad38")
        for (x, y, L, tip) in cands[3:6]:
            cx_, cy_ = int(round(tip[0] - 0.8)), int(round(tip[1] - 1.2))
            if m[cy_, cx_]: col[cy_, cx_] = rgb("#a89894")
        return m, col
    return rehacer_cuerpo(C, PIEL_B, pinta, hasta=hasta, extra=barriga)


def pies_brasa(C, d):
    """Pata corta de piel desnuda (nace tapada por la barriga, que le deja su sombra), tobillo con luz arriba a la
    izquierda y tres garras en gancho, claras en la raíz y oscuras hacia la punta afilada, que se cierran hacia dentro."""
    X = lambda v: 64 + d * v
    xc = X(9)
    a, b = (X(9.8), 63.0), (X(9.1), 69.4)
    pm = C.capsula(a, b, 2.0, 1.5)
    C.pieza(pm, C.color(np.clip(C.I_cil(a, b, 2.2, spec=0.3) * 0.75, 0, 1), OREJA_B, dither=0), perfil=OREJA_B[6])
    pie_px(C, PIE_BRASA, xc, 70.0, d, {"A": OREJA_B[2], "a": OREJA_B[4], "b": OREJA_B[6]}, UNA_B, OREJA_B[6])


# pie izquierdo píxel a píxel (el derecho, en espejo): tobillo de piel (A, a, b) y tres garras en gancho (0 claro ... 7
# oscuro) que se curvan hacia dentro; cada una, clara en el lomo de la izquierda y oscura hacia la punta afilada, y la
# del medio, más larga. Entre una y otra queda la línea de tinta.
PIE_BRASA = ["...AAab...",
             "..AAaaabb.",
             ".13.13.24.",
             ".24.24.34.",
             ".24.24..45",
             "..35.35.56",
             "...46.46.7",
             "....7..7.."]


def pie_px(C, patron, xc, y0, d, piel, una, perfil):
    """Pinta un pie a mano centrado en xc (el izquierdo tal cual; d=1 en espejo), en una sola pieza."""
    w = len(patron[0]); x0 = int(round(xc - w / 2))
    m = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
    for j, fila in enumerate(patron):
        for i, ch in enumerate(fila):
            if ch == ".": continue
            x = x0 + (i if d < 0 else w - 1 - i); y = int(y0) + j
            m[y, x] = True; col[y, x] = rgb(piel[ch] if ch in piel else una[min(int(ch), len(una) - 1)])
    C.pieza(m, col, perfil=perfil)


def frente_brasa(C, frente):
    """La frente y la coronilla: mechones que bajan hacia el entrecejo desde los dos lados, simétricos, con la luz
    arriba a la izquierda; hacen de ceja sobre las dos cuencas."""
    Ih = C.I_esfera(61, 27, 11, 9, spec=0.1)
    ide = np.full((C.h, C.w), -1); Il = np.zeros((C.h, C.w)); T = np.zeros((C.h, C.w)); n = 0
    for y0, xs, L in [(18.5, (58.6, 64.0, 69.4), 5.6), (21.6, (56.0, 61.0, 67.0, 72.0), 6.4)]:
        for x in xs:
            tipx = x + (64 - x) * 0.32
            w = 2.7
            pts = [(x - w, y0), (x - w * 0.9, y0 + L * 0.5), (tipx, y0 + L), (x + w * 0.9, y0 + L * 0.5), (x + w, y0), (x, y0 - 1.2)]
            g = C.poly(curva(pts, 6)) & frente
            if not g.any(): continue
            t = np.clip((C.yy - y0) / L, 0, 1); eje = x + t * (tipx - x)
            u = (C.xx - eje) / (w * (1 - t * 0.7))
            ide[g] = n; T[g] = t[g]; Il[g] = np.clip(0.6 - 0.4 * u - 0.1 * t, 0, 1)[g]; n += 1
    hueco = frente & (ide < 0)
    if hueco.any() and (ide >= 0).any():
        _, (iy, ix) = ndimage.distance_transform_edt(ide < 0, return_indices=True)
        ide[hueco] = ide[iy[hueco], ix[hueco]]; Il[hueco] = Il[iy[hueco], ix[hueco]] * 0.8
    col = C.color(np.clip(0.04 + Il * 0.42 + Ih * 0.56, 0, 1), PIEL_B, dither=0)
    arr = np.roll(ide, 1, 0); sombra = frente & (arr > ide) & (np.roll(T, 1, 0) > 0.4)
    col[sombra] = (col[sombra] * 0.65).astype(np.uint8)
    C.pieza(frente, col)


# boca a mano, píxel a píxel (x de 57 a 70, y de 37 a 45): labio de arriba con grosor, encía, dos colmillos cónicos
# con brillo y sombra, garganta en sombra que se enrojece hacia abajo, lengua con rampa y labio de abajo con luz
BOCA_PX = ["..LLLLLlllll..",
           ".kslGgggggGlsk",
           ".kkWvkkkkkWvkk",
           "..kWvqkkkqWvk.",
           "..qwVqqqqqwVq.",
           "...vrrttTrvr..",
           "....rtTTuu....",
           "....ssssss....",
           "....bBBBbb...."]


def boca_brasa(C):
    tonos_ = {"L": OREJA_B[2], "l": OREJA_B[4], "s": OREJA_B[6], "B": OREJA_B[3], "b": OREJA_B[5],
              "G": "#e8a0b4", "g": "#a85070", "W": "#ffffff", "w": "#d8dce6", "v": "#a4a8b8", "V": "#6a6c80",
              "k": "#0c0610", "q": "#2e0c1c", "r": "#5a1830", "t": "#d07080", "T": "#a04862", "u": "#6a2440"}
    m = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
    for j, fila in enumerate(BOCA_PX):
        for i, ch in enumerate(fila):
            if ch == ".": continue
            m[37 + j, 57 + i] = True; col[37 + j, 57 + i] = rgb(tonos_[ch])
    C.pieza(m & (C.dueno >= 0), col)


def membrana_brasa(C, mem, venas, rnd):
    """Costra carbonizada (ceniza clara donde da la luz) que se enciende hacia el borde de abajo; por las venas se
    abren grietas de brasa, más vivas cuanto más cerca del borde que arde y de la punta del ala."""
    fuera = C.dueno < 0
    dist = ndimage.distance_transform_edt(~fuera)                                   # al borde festoneado
    lejos = np.clip((np.abs(C.xx - 64) - 18) / 38, 0, 1)
    Ip = np.zeros((C.h, C.w))
    for d in (-1, 1): Ip += panos(C, mem, d)
    ruido = ndimage.gaussian_filter(np.random.RandomState(19).rand(C.h, C.w), 1.6)
    ruido = (ruido - ruido.mean()) / (ruido.std() + 1e-6)
    C.rgb[mem] = C.color(np.clip(0.08 + Ip * 0.62 + ruido * 0.05, 0, 1), CARBON, dither=0.25)[mem]
    # el borde arde: de amarillo a rojo hacia dentro, con un frente irregular
    alcance = 2.4 + 2.6 * lejos + ruido * 0.9
    g = np.clip(1 - (dist - 1) / np.maximum(alcance, 0.8), 0, 1) * (0.55 + 0.45 * lejos)
    g = np.where(mem, g, 0)
    pal = np.array([rgb(c) for c in BRASA[::-1]], float)
    for m_, gg in [(mem & (g > 0.03), g)]:
        k = np.clip(gg[m_] * (len(pal) - 0.01) + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4][m_] - 0.5) * 0.5, 0, len(pal) - 1).astype(int)
        f = np.clip(gg[m_] * 1.8, 0, 1)[:, None]
        C.rgb[m_] = (C.rgb[m_] * (1 - f) + pal[k] * f).astype(np.uint8)
    # grietas de brasa por las venas: el núcleo claro, el labio rojo y un halo que calienta la costra
    viveza = np.clip(1.15 - dist / 15, 0.3, 1) * (0.6 + 0.4 * lejos)
    # y otras grietas que suben desde el borde que arde, quebrándose
    sube = []
    ys, xs = np.nonzero(mem & (dist > 1) & (dist < 2.5) & (lejos > 0.25))
    for k in rnd.sample(range(len(xs)), min(len(xs), 10)):
        x, y, a = float(xs[k]), float(ys[k]), -math.pi / 2 + rnd.uniform(-0.7, 0.7)
        pts = [(x, y)]
        for _ in range(rnd.randint(3, 5)):
            a += rnd.uniform(-0.5, 0.5); x += math.cos(a) * 2.2; y += math.sin(a) * 2.2; pts.append((x, y))
        sube.append(pts)
    br = np.zeros((C.h, C.w), bool)
    for pts in list(venas) + sube:
        if len(pts) < 2: continue
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            r = 0.8 if i < len(pts) * 0.6 else 0.62
            br |= C.capsula(a, b, r)
    br &= mem
    dd = ndimage.distance_transform_edt(~br)
    halo = mem & ~br & (dd < 3.2)
    mezcla(C, halo, "#b8261a", np.clip(1 - dd / 3.2, 0, 1) * 0.6 * viveza)
    nucleo = br & ndimage.binary_erosion(br)
    for m_, cols in [(br, ["#7a1410", "#b8261a", "#e04a1a", "#f27a22"]), (nucleo, ["#e04a1a", "#f27a22", "#ffad38", "#ffd860"])]:
        k = np.clip((viveza[m_] * 3.99).astype(int), 0, 3)
        C.rgb[m_] = np.array([rgb(c) for c in cols])[k]
    C.rgb[br & ~nucleo & (viveza > 0.8)] = rgb("#ffad38")


def luz_del_fuego(C, emisor, solo, fuerza=1.0, sigma=6.0, peso=1.0):
    """El fuego ilumina lo que tiene cerca: más donde la superficie mira hacia él, y sobre todo en el canto (contraluz).
    peso: cuánto le llega a cada píxel (para que se apague hacia abajo)."""
    E = ndimage.gaussian_filter(emisor.astype(float), sigma) * sigma * 2.2
    gy, gx = np.gradient(ndimage.gaussian_filter(emisor.astype(float), sigma * 1.4))
    gn = np.hypot(gx, gy) + 1e-9
    nx, ny, nz = normales(solo, R=3.0, suave=0.7)
    hacia = np.clip((nx * gx + ny * gy) / gn / np.maximum(np.hypot(nx, ny), 1e-3), 0, 1) * np.clip(np.hypot(nx, ny) * 2.2, 0, 1)
    dt = ndimage.distance_transform_edt(solo)
    canto = np.clip(1.6 - dt * 0.4, 0, 1)
    f = np.clip(E * (0.25 + 0.75 * hacia) * (0.35 + 0.65 * canto) * fuerza * peso, 0, 0.85)
    f = np.where(solo, f, 0)
    m1 = solo & (f > 0.02)
    mezcla(C, m1, "#ff8a2a", f)
    m2 = solo & (f > 0.55)
    mezcla(C, m2, "#ffc060", (f - 0.55) * 1.2)


def murcielago_brasas():
    C, mem = base(PIEL_B, MEMB_B, IRIS_B, "#1a0604")
    rnd = random.Random(19)
    hueso = piezas_de(C, HUESO_BASE[8])
    recolorea(C, hueso, HUESO_BASE, HUESO_B)
    for i, (m_, p_) in enumerate(C.piezas):                                  # los dedos finos son casi todo perfil: más claro
        if p_ == HUESO_BASE[8]: C.piezas[i] = (m_, HUESO_B[5])
    membrana_brasa(C, mem, C.venas, rnd)
    rosa = np.zeros((C.h, C.w), bool)                                          # pabellón y hoja nasal: piel caliente
    for c in VH.OREJA_IN: rosa |= (C.rgb == np.array(rgb(c), np.uint8)).all(2)
    recolorea(C, rosa & (C.dueno >= 0), VH.OREJA_IN, OREJA_B)
    # frente y coronilla (sin los ojos ni las orejas), para repintarla en mechones al final
    i_cab = min(i for i, (m_, p_) in enumerate(C.piezas) if p_ == PIEL_B[8] and m_[31, 64] and m_[36, 64])
    frente = (C.dueno >= i_cab) & ~np.isin(C.dueno, C.ojos) & (C.yy <= 28.5) & (np.abs(C.xx - 64) < 10.5)
    # ---- pies: tobillo y garras nuevas, debajo de la barriga
    quita(C, UNA_BASE[4])
    n_pies = len(C.piezas)
    for d in (-1, 1): pies_brasa(C, d)
    # ---- cuerpo de mechones y barriga panzuda que tapa el arranque de las patas
    pelo_hollin(C, rnd, hasta=n_pies)
    frente_brasa(C, frente)
    boca_brasa(C)
    # ---- lenguas de fuego en el borde de ataque, donde estaban los cristales; se tumban hacia fuera
    sil0 = C.dueno >= 0; n0 = len(C.piezas)
    for x, y, ang_, L, w in C.cristales:
        d = 1 if x > 64 else -1
        h = L * 1.05 + 3.5 + rnd.uniform(-0.6, 0.6)
        lean = abs(math.cos(ang_)) * L * 0.8
        if L >= 6: lengua_d(C, x + d * w * 1.2, y + 1.8, max(1.8, w * 0.95), h * 0.6, lean * 1.2, -0.5, d)
        lengua_d(C, x, y + 1.4, max(2.2, w * 1.4), h, lean, 0.9, d)
    fuego = (C.dueno >= n0) & ~sil0
    hilo = fuego & ~ndimage.binary_opening(fuego, structure=np.ones((2, 2), bool))   # nada de hilos de un píxel
    C.dueno[hilo] = -1
    # ---- de las puntas de los dedos y del festón se descuelga una brasa a punto de caer
    for x, y, L, w in C.colgantes:
        l = min(5.5, L * 0.45 + 1.2); r = max(1.2, w * 0.8)
        gota = C.poly(curva([(x - r, y), (x + r, y), (x + r * 0.7, y + l * 0.6), (x, y + l), (x - r * 0.7, y + l * 0.6)], 6))
        C.pieza(gota, C.color(np.clip(1 - (C.yy - y) / (l + 1.5), 0, 1) * 0.75 + 0.15, BRASA, dither=0.2), perfil=BRASA[6])
        C.px([(x - 0.4, y + 0.8)], "#fff4b0")
    # ---- la luz del fuego: cabeza, orejas y hombros la reciben por el lado de las alas; en el cuerpo se apaga hacia
    # abajo y hacia dentro, y no llega a los pies
    sil = C.dueno >= 0
    lum = C.rgb.astype(float)
    emisor = sil & (lum[..., 0] > 150) & (lum[..., 0] > lum[..., 2] * 1.6) & (mem | (C.dueno >= n0))   # alas y llamas (no los ojos)
    criatura = sil & ~mem & ~emisor & (np.abs(C.xx - 64) < 20) & (C.yy < 82)
    peso = np.clip(1 - (C.yy - 43) / 15, 0, 1) ** 1.5
    luz_del_fuego(C, emisor, criatura, fuerza=0.9, sigma=10.0, peso=peso)
    luz_del_fuego(C, emisor, criatura, fuerza=0.45, sigma=4.0, peso=peso)
    hueso = piezas_de(C, HUESO_BASE[8]) | piezas_de(C, HUESO_B[8])
    luz_del_fuego(C, emisor, hueso & sil, fuerza=0.8, sigma=4.0)
    # ---- chispas que suelta al volar: pocas, de tamaños distintos, que suben y se apartan de las alas
    for x, y, r, a in [(16, 72, 1.3, -1.9), (30, 82, 0.9, -1.6), (104, 76, 1.4, -1.2), (114, 64, 0.9, -1.0), (88, 88, 1.0, -1.4)]:
        chispa(C, x, y, r, a)
    return C


# ================================================================ V_MURC_HOJALATA
PIEL_H = tonos(["#f4f4fc", "#c0bed4", "#9894ae", "#74708c", "#55526c", "#3c3a50", "#29273a", "#191824"], 10)   # chapa gris, sombra fría
MEMB_HJ = tonos(["#f4f2ff", "#d0cce4", "#a49ec0", "#7a7498", "#565070", "#3c3854", "#2a2640", "#1c1a2c"], 10)
LATA = tonos(["#ffffff", "#e4e4f0", "#b8b8cc", "#8c8ca4", "#66667e", "#46465c", "#2c2c3c", "#1a1a26"], 12)
ROSA_L = tonos(["#fff0f4", "#f0b4c4", "#c87a92", "#94506a", "#5e3046", "#341a28"], 9)       # chapa pintada de rosa
IRIS_H = ["#fff8d0", "#ffe070", "#e0aa30", "#a87018", "#5a3a0c"]
OXIDO = tonos(["#d89460", "#b0622e", "#84401e", "#5a2814", "#38180c"], 6)


def I_metal(nx, ny, nz, spec=1.0, amb=0.0):
    """Luz de chapa: poca luz difusa, el reflejo del entorno (cielo claro arriba, una franja oscura justo bajo
    el horizonte y el suelo templado) y un brillo especular duro arriba a la izquierda."""
    L = LIGHT
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    Ry, Rx = 2 * nz * ny, 2 * nz * nx
    cielo = np.clip(-(Ry + Rx * 0.35) * 1.6 + 0.15, 0, 1)
    banda = np.exp(-((Ry + Rx * 0.2 - 0.32) / 0.16) ** 2)
    H = np.array([L[0], L[1], L[2] + 1]); H = H / np.linalg.norm(H)
    sp = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 40
    suelo = np.clip((Ry - 0.55) * 1.5, 0, 1)
    I = 0.2 + amb + 0.3 * dif + 0.32 * cielo - 0.3 * banda + 0.14 * suelo + spec * sp * 1.2
    return np.clip(I, 0, 1)


def I_chapa(nx, ny, nz):
    """Luz de chapa lisa sobre normales suaves: difusa, el cielo claro en lo que mira hacia arriba, un brillo duro y
    pequeño arriba a la izquierda, el reflejo oscuro abajo a la derecha y un hilo de luz rebotada en el canto de abajo."""
    L = LIGHT
    n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx, ny, nz = nx / n, ny / n, nz / n
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    H = np.array([L[0], L[1], L[2] + 1]); H = H / np.linalg.norm(H)
    sp = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** 36
    cielo = np.clip(-ny * 0.8 + 0.25, 0, 1)
    diag = nx * 0.6 + ny * 0.8
    oscuro = np.exp(-((diag - 0.5) / 0.2) ** 2)
    rebote = np.clip((diag - 0.8) * 2.5, 0, 1)
    return np.clip(0.24 + 0.42 * dif + 0.2 * cielo + 0.95 * sp - 0.22 * oscuro + 0.16 * rebote, 0, 1)


def chapa(C, m, ramp=None, R=4.0, spec=1.0, extra=0.0, nrm=None):
    """Color de una pieza de chapa abombada."""
    nx, ny, nz = nrm if nrm is not None else normales(m, R)
    return C.color(np.clip(I_metal(nx, ny, nz, spec) + extra, 0, 1), ramp or LATA, dither=0.12)


def tuerca(C, x, y, r, rot, incl=0.62, alto=None, ramp=LATA, detras=None):
    """Tuerca hexagonal vista de tres cuartos, en una sola pieza: la cara de arriba plana (más clara arriba a la
    izquierda) con su chaflán en seis facetas, las caras del canto que dan hacia nosotros (cada una con la luz de su
    lado y la arista de arriba viva), el agujero con la rosca y el labio claro abajo a la derecha, y un brillo duro.
    detras: lo que la tapa (no se pinta ahí)."""
    alto = r * 0.5 if alto is None else alto
    V = [(x + math.cos(rot + k * math.pi / 3) * r, y + math.sin(rot + k * math.pi / 3) * r * incl) for k in range(6)]
    tapa = C.poly(V)
    idx = np.full((C.h, C.w), -1.0)
    total = tapa.copy()
    for k in range(6):                                                       # caras del canto: solo las que miran hacia abajo
        a, b = V[k], V[(k + 1) % 6]
        am = rot + (k + 0.5) * math.pi / 3
        if math.sin(am) <= 0.05: continue
        q = C.poly([(a[0], a[1] - 0.3), (b[0], b[1] - 0.3), (b[0], b[1] + alto), (a[0], a[1] + alto)]) & ~tapa
        idx[q] = np.clip(7.5 + 2.6 * math.cos(am), 5, 10)
        arista = q & ~np.roll(q, 1, axis=0)
        idx[arista] = np.clip(idx[arista] - 3, 1, 11)
        total |= q
    # cara de arriba: plana con un degradado suave; el chaflán, más claro en las facetas que miran a la luz
    u = ((C.xx - x) + (C.yy - y) / incl) / (2 * r)
    idx[tapa] = np.clip(np.round(2.6 + u * 2.6), 1, 6)[tapa]
    ang = np.arctan2((C.yy - y) / incl, C.xx - x) - rot
    kf = np.floor(np.mod(ang, 2 * math.pi) / (math.pi / 3))
    nf = rot + (kf + 0.5) * math.pi / 3
    chafl = tapa & (np.hypot(C.xx - x, (C.yy - y) / incl) > r * 0.72)
    luz = np.cos(nf) * LIGHT[0] + np.sin(nf) * LIGHT[1]
    idx[chafl] = np.clip(np.round(4.5 - 4.0 * luz), 1, 9)[chafl]
    # agujero: hondo, con la pared de abajo a la derecha iluminada y una vuelta de rosca
    ra = r * 0.46
    dd = np.hypot((C.xx - x) / ra, (C.yy - y) / (ra * incl))
    ag = dd <= 1
    pared = ((C.xx - x) + (C.yy - y) / incl) / ra
    idx[ag] = 10
    idx[ag & (pared > 0.35)] = 6
    idx[ag & (pared > 0.35) & (np.abs(dd - 0.6) < 0.22)] = 8
    labio = tapa & ~ag & (dd <= 1.45) & (pared > 0.6)
    idx[labio] = 1
    m = total if detras is None else total & ~detras
    col = np.zeros((C.h, C.w, 3), np.uint8)
    cols = np.array([rgb(c) for c in ramp], np.uint8)
    col[total] = cols[np.clip(idx[total], 0, len(ramp) - 1).astype(int)]
    C.pieza(m, col, perfil=ramp[-1])
    hx, hy = x - r * 0.5, y - r * incl * 0.62
    if detras is None or not detras[int(hy), int(hx)]:
        C.px([(hx, hy), (hx + 1, hy)], "#ffffff")
    return total


def remache(C, x, y, r=1.4):
    """Remache: cabeza esférica de chapa con brillo duro arriba a la izquierda y su sombra de contacto abajo a la derecha."""
    C.oscurece(C.elipse(x + 0.8, y + 0.9, r + 0.5, r + 0.4) & ~C.elipse(x, y, r, r * 0.92), 0.5)
    C.pieza(C.elipse(x, y, r, r * 0.92), C.color(C.I_esfera(x - 0.35, y - 0.4, r, r, spec=1.0, brillo=16) * 0.9 + 0.05, LATA, dither=0))
    C.px([(x - r * 0.4, y - r * 0.45)], "#ffffff")


def oxido_en(C, m, f, rnd, semilla, umbral=0.55):
    """Óxido en manchas que siguen el borde: más intenso pegado a la arista, con su halo pardo."""
    rs = np.random.RandomState(semilla)
    nz = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.4); nz = (nz - nz.min()) / (np.ptp(nz) + 1e-6)
    k = np.clip((nz - umbral) / (1 - umbral) * 1.6, 0, 1) * f
    mm = m & (k > 0.05) & (C.dueno >= 0)
    if not mm.any(): return
    I = np.clip(0.75 - k * 0.55 + (C.rgb.astype(float).mean(2) / 255 - 0.5) * 0.6, 0, 1)
    col = C.color(I, OXIDO, dither=0.3)
    f_ = np.clip(k * 1.4, 0, 0.9)[mm][:, None]
    C.rgb[mm] = (C.rgb[mm] * (1 - f_) + col[mm] * f_).astype(np.uint8)


ACERO = tonos(["#eef2fc", "#b4bcd4", "#8890aa", "#5e6480", "#3e4258", "#25283a", "#141522"], 10)    # varillas pavonadas
GARRA_H = tonos(["#dce2f4", "#7c84a6", "#464c6a", "#2a2c44", "#141420"], 8)                   # garras de hierro pavonado


def chapa_ala(C, mem, rnd):
    """La membrana es chapa: cada paño entre dos dedos es una hoja casi plana, con su propio tono según lo que mira a
    la luz (más clara arriba a la izquierda, más oscura abajo a la derecha) y un degradado suave; a lo largo de cada
    hueso, del lado de la luz, una sola franja de brillo donde la chapa se dobla, y del otro, su sombra. El festón,
    con dobladillo: canto claro y la arista de abajo oscura. Sin tramado: chapa lisa."""
    sil = C.dueno >= 0; fuera = ~sil
    I = np.zeros((C.h, C.w))
    for d in (-1, 1):
        g = geo_ala(d)
        lado = mem & ((C.xx - 64) * d > 0)
        hecho = np.zeros((C.h, C.w), bool)
        partes = [C.poly([g["W"], g["mids"][k], g["tips"][k], g["tips"][k + 1], g["mids"][k + 1]]) & lado for k in range(3)]
        partes.append(lado & ~(partes[0] | partes[1] | partes[2]))
        base_ = [0.66, 0.54, 0.42, 0.5]
        for k, p in enumerate(partes):
            p = p & ~hecho; hecho |= p
            if not p.any(): continue
            ys, xs = np.nonzero(p); cx, cy = xs.mean(), ys.mean(); R = max(6.0, math.sqrt(p.sum()) * 0.6)
            gr = ((C.xx - cx) * 0.62 + (C.yy - cy) * 0.78) / R                  # más oscuro hacia abajo a la derecha
            hondo = ndimage.gaussian_filter(np.clip(ndimage.distance_transform_edt(p), 0, 6) / 6, 1.5)
            I[p] = (base_[k] - 0.05 * (d > 0) - 0.12 * gr - 0.06 * hondo)[p]     # la vela se hunde un poco en el centro
        # a lo largo de cada hueso: franja de brillo del lado de la luz y sombra del otro
        for a, b in g["huesos"]:
            L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-9; px_, py_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            if px_ * LIGHT[0] + py_ * LIGHT[1] > 0: px_, py_ = -px_, -py_          # (px_, py_) apunta al lado de la sombra
            t = ((C.xx - a[0]) * (b[0] - a[0]) + (C.yy - a[1]) * (b[1] - a[1])) / L ** 2
            s_ = (C.xx - a[0]) * px_ + (C.yy - a[1]) * py_
            enl = lado & (t > 0.08) & (t < 0.92)
            fuerza = np.sin(np.clip(t, 0, 1) * math.pi) ** 0.6
            luzb = enl & (s_ < -1.6) & (s_ > -2.7)
            I[luzb] += (0.34 * fuerza)[luzb]
            somb = enl & (s_ > 1.6) & (s_ < 3.2)
            I[somb] -= (0.16 * fuerza)[somb]
    C.rgb[mem] = C.color(np.clip(I, 0, 1), LATA, dither=0)[mem]
    # festón con dobladillo: canto claro y vivo arriba, arista oscura debajo
    b1 = mem & ndimage.binary_dilation(fuera) & (np.roll(fuera, -1, axis=0) | np.roll(fuera, -2, axis=0))
    b2 = mem & ndimage.binary_dilation(b1) & ~b1 & ~ndimage.binary_dilation(fuera)
    C.rgb[b2] = np.maximum(C.rgb[b2], np.array(rgb(LATA[3]), np.uint8)); C.rgb[b1] = rgb(LATA[8])
    # dos abolladuras: hoyo con la sombra arriba a la izquierda y el labio claro abajo a la derecha
    for x0, y0, rx, ry in [(20, 42, 3.0, 2.2), (104, 31, 2.6, 2.0)]:
        ab = C.elipse(x0, y0, rx, ry) & mem
        if ab.any():
            s_ = ((C.xx - x0) / rx + (C.yy - y0) / ry)
            C.rgb[ab & (s_ < -0.3)] = (C.rgb[ab & (s_ < -0.3)] * 0.78).astype(np.uint8)
            mezcla(C, ab & (s_ > 0.7), "#ffffff", 0.45)


def huesos_acero(C, hueso):
    """Los huesos son varillas de acero pavonado: cilindros más oscuros que la chapa, con su brillo arriba a la
    izquierda, y un nudillo en cada articulación (encima irá su remache)."""
    hI = np.zeros((C.h, C.w)); hm = np.zeros((C.h, C.w), bool)
    for d in (-1, 1):
        g = geo_ala(d); S, E, W = g["S"], g["E"], g["W"]
        segs = [(S, E, 3.0, 2.4), (E, W, 2.4, 1.9)]
        for k in range(4): segs += [(W, g["mids"][k], 1.65, 1.35), (g["mids"][k], g["qs"][k], 1.3, 1.05), (g["qs"][k], g["tips"][k], 1.0, 0.6)]
        for a, b, r0, r1 in segs:
            mm = C.capsula(a, b, r0, r1); Ii = C.I_cil(a, b, max(r0, r1) + 0.3, spec=0.9, brillo=14)
            nuevo = mm & ~hm; hI[nuevo] = Ii[nuevo]; hI[mm & hm] = np.maximum(hI[mm & hm], Ii[mm & hm]); hm |= mm
    m = hueso & (C.dueno >= 0)
    C.rgb[m] = C.color(np.clip(hI * 0.9 + 0.04, 0, 1), ACERO, dither=0)[m]


def oxido_mancha(C, m, f, semilla, umbral=0.5):
    """Óxido en manchas de borde desigual: un ruido suave cortado por un umbral, más intenso donde f es mayor."""
    rs = np.random.RandomState(semilla)
    nz = ndimage.gaussian_filter(rs.rand(C.h, C.w), 1.3); nz = (nz - nz.min()) / (np.ptp(nz) + 1e-6)
    k = np.clip((nz * 0.6 + f * 0.7 - umbral) * 2.2, 0, 1)
    mm = m & (k > 0.12) & (C.dueno >= 0)
    if not mm.any(): return
    lum = C.rgb.astype(float).mean(2) / 255
    I = np.clip(0.2 + lum * 0.7 - k * 0.25, 0, 1)
    col = C.color(I, OXIDO, dither=0)
    f_ = np.clip(k * 1.3, 0, 0.92)[mm][:, None]
    C.rgb[mm] = (C.rgb[mm] * (1 - f_) + col[mm] * f_).astype(np.uint8)


def oxido_ala(C, mem):
    """Óxido en los cantos festoneados (donde se queda el agua) y alrededor de los remaches, con algún chorreón que baja."""
    fuera = C.dueno < 0
    dist = ndimage.distance_transform_edt(~fuera)
    borde = mem & (dist < 4.0)
    oxido_mancha(C, borde, np.clip(1 - dist / 4.0, 0, 1) * (C.yy > 30), 46, umbral=0.62)
    for d in (-1, 1):
        g = geo_ala(d)
        for k, (x, y) in enumerate([g["E"], g["W"]] + g["mids"] + g["qs"][:3]):
            r = np.hypot(C.xx - x, C.yy - y)
            halo = mem & (r < 3.2)
            oxido_mancha(C, halo, np.clip(1 - r / 3.2, 0, 1), 60 + k + 7 * d, umbral=0.5)
            if k in (1, 3, 5):                                               # chorreón que baja desde el remache
                ch = mem & (np.abs(C.xx - x - 0.4 - (C.yy - y) * 0.08) < 0.9) & (C.yy > y + 1) & (C.yy < y + 6)
                oxido_mancha(C, ch, np.clip(1 - (C.yy - y) / 7, 0, 1), 80 + k + d, umbral=0.35)


def remaches_ala(C):
    for d in (-1, 1):
        g = geo_ala(d)
        for k, (x, y) in enumerate([g["E"], g["W"]] + g["mids"] + g["qs"]):
            remache(C, x, y, 1.75 if k < 2 else (1.4 if k < 6 else 1.1))


def murcielago_hojalata():
    C, mem = base(PIEL_H, MEMB_HJ, IRIS_H, "#1a1006")
    rnd = random.Random(46)
    hueso = piezas_de(C, HUESO_BASE[8])
    for i, (m_, p_) in enumerate(C.piezas):
        if p_ == HUESO_BASE[8]: C.piezas[i] = (m_, ACERO[8])
    chapa_ala(C, mem, rnd)
    huesos_acero(C, hueso)
    # ---- la tuerca que sujeta con los pies y las garras que la abrazan (debajo de la barriga, que les da sombra)
    quita(C, UNA_BASE[4])
    n_pies = len(C.piezas)
    tuerca(C, 64, 71.8, 6.8, 0.0, incl=0.5, alto=4.2, detras=None)
    for d in (-1, 1):                                                       # tres dedos que pasan por encima del canto y se clavan en la cara de delante
        X = lambda v: 64 + d * v
        puntas = [[(X(9.4), 69.2), (X(7.2), 68.8), (X(4.8), 69.8), (X(3.8), 72.4)],
                  [(X(9.6), 71.2), (X(7.4), 71.8), (X(5.4), 73.6), (X(4.8), 76.6)]]
        garras(C, X(9), 71, d, GARRA_H, GARRA_H[7], puntas, r0=1.35, punta=0.7, luz=1.15)
    # ---- cuerpo: una chapa abombada de una pieza (pecho y barriga), con la luz dura arriba a la izquierda y el reflejo
    # oscuro abajo a la derecha; la placa de la barriga se monta bajo la del pecho con su canto y sus remaches
    barriga = C.elipse(64, 59.0, 11.4, 9.0) | C.elipse(64, 62.8, 8.8, 6.2)
    costura_y = lambda x: 56.6 + 0.028 * (x - 64) ** 2
    def pinta(zona):
        zona = ndimage.binary_opening(zona, iterations=1) | barriga & zona
        nx = (C.xx - 63.0) / 15.0; ny = (C.yy - 51.0) / 15.0
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.03, 1))
        I = I_chapa(nx, ny, nz)
        abajo = zona & (C.yy >= costura_y(C.xx))                             # la placa de la barriga, algo más girada
        nx2 = (C.xx - 63.0) / 12.5; ny2 = (C.yy - 60.5) / 10.5
        nz2 = np.sqrt(np.clip(1 - nx2 * nx2 - ny2 * ny2, 0.03, 1))
        I[abajo] = (I_chapa(nx2, ny2, nz2) * 0.95)[abajo]
        borde = zona & ~ndimage.binary_erosion(zona)                         # el canto de la chapa, algo más oscuro
        I[borde] -= 0.08
        junta = zona & (np.abs(C.yy - costura_y(C.xx) - 0.5) < 0.6)
        labio = zona & (np.abs(C.yy - costura_y(C.xx) + 0.6) < 0.5)
        I[junta] = I[junta] * 0.45; I[labio] += 0.24
        return zona, C.color(np.clip(I, 0, 1), LATA, dither=0)
    cuerpo = rehacer_cuerpo(C, PIEL_H, pinta, hasta=n_pies, extra=barriga)
    i_c = int(np.bincount(C.dueno[cuerpo].clip(0)).argmax())
    # ---- cabeza, collar, orejas y patas: chapas lisas y abombadas, cada grupo con su brillo
    grupos = {}
    for i, (m_, p_) in enumerate(C.piezas):
        if p_ not in (PIEL_H[8], PIEL_H[6]) or i == i_c: continue
        vis = C.dueno == i
        if vis.sum() < 4: continue
        cy, cx = C.yy[vis].mean(), C.xx[vis].mean()
        if cy < 22 and abs(cx - 64) > 6: k = ("oreja", cx > 64)
        elif cy > 52: k = ("pata", i)
        elif cy > 38.5: k = ("collar",)
        else: k = ("cabeza",)
        grupos.setdefault(k, []).append(i)
    # casquete: sin el copete de pelo, la cabeza es una chapa redonda (lo que sobresalía vuelve a ser oreja o fondo)
    cab = np.isin(C.dueno, grupos.get(("cabeza",), []))
    craneo = C.elipse(64, 31, 10.6, 8.8) | C.elipse(64, 37.4, 6.4, 4.8) | C.elipse(57.6, 35.6, 4.8, 4.4) | C.elipse(70.4, 35.6, 4.8, 4.4)
    sobra = cab & ~craneo
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        o = C.poly(curva([(X(3.5), 28), (X(5.4), 20), (X(9), 12), (X(13.4), 6.4), (X(15.6), 11), (X(16.6), 19), (X(15.4), 26), (X(11), 31)], 8))
        idx = grupos.get(("oreja", d > 0), [])
        if idx: C.dueno[sobra & o] = idx[0]
        sobra &= ~o
    C.dueno[sobra] = -1
    for k, idxs in grupos.items():
        mm = np.isin(C.dueno, idxs)
        if k[0] == "cabeza":
            nx = (C.xx - 63.0) / 11.5; ny = (C.yy - 30.5) / 10.0
            nrm = (nx, ny, np.sqrt(np.clip(1 - nx * nx - ny * ny, 0.04, 1)))
        else:
            nrm = normales(mm, R={"oreja": 3.5, "pata": 2.6, "collar": 2.4}[k[0]], suave=1.0)
        C.rgb[mm] = C.color(I_chapa(*nrm) if k[0] in ("cabeza", "pata") else I_metal(*nrm), LATA, dither=0)[mm]
        for i in idxs: C.piezas[i] = (C.piezas[i][0], LATA[8] if k[0] in ("oreja", "pata") or i == idxs[0] else None)
        if k[0] in ("cabeza", "collar"): C.dueno[mm] = idxs[0]               # una sola chapa: sin sombras ni juntas por dentro
    # orejas: el pabellón es chapa pintada de rosa, hundida, con el brillo duro y un borde enrollado
    for d in (-1, 1):
        X = lambda v: 64 + d * v
        hu = C.poly(curva([(X(6.6), 26), (X(8.6), 18), (X(12.6), 10.4), (X(14), 17), (X(13.4), 24.4), (X(10.4), 28)], 8))
        hu &= (C.dueno >= 0) & ~C.elipse(64, 31, 10.6, 8.8)
        nx, ny, nz = normales(hu, R=3.0)
        Ir = I_metal(-nx * 0.9, -ny * 0.9, nz, spec=0.9)                    # hundido: la luz cae en la pared de abajo a la derecha
        C.pieza(hu, C.color(np.clip(Ir * 0.9 + 0.08, 0, 1), ROSA_L, dither=0), perfil=ROSA_L[8])
        rib = ndimage.binary_dilation(hu, iterations=1) & ~hu & (C.dueno >= 0) & (C.yy < 29) & ~C.elipse(64, 31, 10.6, 8.8)
        C.rgb[rib & ((C.xx - X(10)) * d < 0)] = rgb(LATA[0])
    # costuras soldadas: en el casquete, de la coronilla a la frente, y en el pecho hasta la placa de la barriga
    def cordon(pts, r=0.95, gotas=()):
        cs = np.zeros((C.h, C.w), bool); cI = np.zeros((C.h, C.w))
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            r0 = r + 0.12 * math.sin(k * 2.3); mm = C.capsula(a, b, r0, r * 0.95)
            cI[mm & ~cs] = C.I_cil(a, b, r0 + 0.2, spec=0.9, brillo=18)[mm & ~cs]; cs |= mm
        return cs, cI
    cs, cI = cordon([(64.1, 22.4), (63.9, 24.6), (64.1, 26.8)], r=0.8)
    cs &= C.elipse(64, 31, 10.6, 8.8) & (C.dueno >= 0)
    C.pieza(cs, C.color(np.clip(cI * 0.8 + 0.12, 0, 1), LATA, dither=0))
    C.px([(63.5, 23.2), (63.5, 25.6)], "#ffffff")
    cs, cI = cordon([(64.2, 44.5), (63.8, 48.5), (64.2, 52.5), (64.0, 56.4)])
    cs &= cuerpo
    C.pieza(cs, C.color(np.clip(cI * 0.8 + 0.15, 0, 1), LATA, dither=0))
    for y in (45.6, 48.4, 51.6, 54.4):                                     # gotas del cordón, cada una con su brillo y su sombra
        C.px([(63.4, y)], "#ffffff"); C.px([(64.6, y + 1.2)], LATA[8])
    # remaches: hombros, base de las orejas y a lo largo del canto de la placa de la barriga
    for (x, y, r) in [(51.2, 45.6, 1.4), (49.0, 48.8, 1.2), (76.8, 45.6, 1.4), (79.0, 48.8, 1.2), (57.2, 25.4, 1.2), (70.8, 25.4, 1.2)]:
        remache(C, x, y, r)
    for x in (56.0, 64.0, 72.0):
        remache(C, x, costura_y(x) + 1.6, 1.15)
    # ---- alas: remaches en cada articulación (codo, muñeca, nudillos) y óxido en el festón y alrededor de ellos
    oxido_ala(C, mem)
    remaches_ala(C)
    # ---- tuercas que te tira desde arriba: caen girando, cada una en otro ángulo y a otra distancia
    for x, y, r, rot, inc in [(23, 75, 5.8, 0.35, 0.66), (104, 79, 5.4, 0.12, 0.52), (43, 87, 4.8, 0.7, 0.8)]:
        tuerca(C, x, y, r, rot, incl=inc)
    return C


GUIONES = {"V_MURC_BRASAS": murcielago_brasas, "V_MURC_HOJALATA": murcielago_hojalata}
