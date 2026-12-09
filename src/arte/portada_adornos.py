# Lo que puebla la pradera de la portada (Sergio, 9-dic: «Sigue siendo muy básico. A lo largo del camino añadiría otras
# cosas, más elementos, no solamente separado verde, porque queda muy vacío»).
# Piezas: poste indicador, valla rota, murete de piedra seca, pedruscos con musgo, arbustos con bayas, flores altas
# (dedaleras, lupinos, amapolas), tocón con setas, mojón con una runa que brilla, helechos, arroyo con puente de tablas,
# árboles medianos, casita y molino lejanos con humo, mariposas, luciérnagas y pájaros.
# Todas pintan sobre un `Fondo` de fondos.py (F.img, float RGB) de cualquier alto; la luz viene del sol bajo de la
# izquierda, así que las caras claras miran a la izquierda y las sombras caen a la derecha.
# `k` (1 = normal) aprieta los valores donde van los botones: detalle sí, contraste no.
import math
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from fondos import rampa, ondas

_REJ = {}


def _rej(F):
    h, w = F.img.shape[:2]
    if (h, w) not in _REJ:
        YY, XX = np.mgrid[0:h, 0:w].astype(float)
        _REJ[(h, w)] = (YY + .5, XX + .5, BAYER[YY.astype(int) % 4, XX.astype(int) % 4] - 0.5)
    return _REJ[(h, w)]


def _c(c): return np.array(rgb(c) if isinstance(c, str) else c, float)


def _rampa(*p, n): return np.array(rampa(*p, n=n), float)


def neblina(ramp, f, c="#c89098"):
    """La misma rampa, perdida en la bruma de la distancia."""
    return np.asarray(ramp, float) * (1 - f) + _c(c) * f


def _pinta(F, m, ramp, t, dither=0.7, k=1.0):
    YY, XX, BY = _rej(F)
    cols = np.asarray(ramp, float); n = len(cols)
    t = np.broadcast_to(np.asarray(t, float), m.shape)
    if k != 1.0: t = 0.5 + (t - 0.5) * k
    t = np.nan_to_num(t, nan=0.5)
    idx = np.clip(np.round(np.clip(t, 0, 1) * (n - 1) + BY * dither), 0, n - 1).astype(int)
    F.img[m] = cols[idx][m]


def _px(F, x, y, c, f=1.0):
    h, w = F.img.shape[:2]; x, y = int(round(x - .5)), int(round(y - .5))
    if 0 <= x < w and 0 <= y < h: F.img[y, x] = F.img[y, x] * (1 - f) + _c(c) * f


def _elipse(F, cx, cy, rx, ry):
    YY, XX, _ = _rej(F)
    return ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 <= 1


def _ruido(F, sem, s):
    h, w = F.img.shape[:2]
    r = np.random.RandomState(sem); n = ndimage.gaussian_filter(r.rand(h, w), s)
    return (n - n.min()) / (n.max() - n.min() + 1e-9)


def _perfil(F, m, c, f=1.0):
    """Perfil de color (no tinta) abajo y a la derecha: el lado de la sombra."""
    b = m & (~np.roll(m, -1, axis=0) | ~np.roll(m, -1, axis=1))
    F.img[b] = F.img[b] * (1 - f) + _c(c) * f


def _luz_borde(F, m, c, f=0.6):
    """Canto que mira al sol (arriba a la izquierda), más claro."""
    b = m & (~np.roll(m, 1, axis=1) | ~np.roll(m, 1, axis=0))
    F.img[b] = F.img[b] * (1 - f) + _c(c) * f


def sombra(F, x, y, rx, ry, f=0.6, c="#1e2a3a"):
    """Sombra de contacto en el suelo, tramada y que se apaga hacia fuera."""
    YY, XX, BY = _rej(F)
    d = np.hypot((XX - x) / rx, (YY - y) / ry)
    m = d < 1
    if not m.any(): return
    t = np.clip(1 - d, 0, 1) ** 0.6
    t = np.round(t * 3 + BY * 0.9) / 3
    a = np.clip(t, 0, 1)[m][:, None] * f
    F.img[m] = F.img[m] * (1 - a) + _c(c) * a


# ---------------------------------------------------------------- paletas
MADERA = _rampa("#241a26", "#3e2c34", "#5c4240", "#7c5a4a", "#9e7656", "#c09468", "#dcb682", n=7)
MADERA_GRIS = _rampa("#2a2232", "#463a44", "#665652", "#8a7462", "#ae9474", "#ceb68e", "#ead4ac", n=7)
PIEDRA = _rampa("#2e2a40", "#463f56", "#5e546a", "#7a6c7c", "#9a8688", "#bea294", "#dcc0a4", n=7)
MUSGO = _rampa("#233a30", "#355636", "#4c7238", "#6a8e3e", "#92aa4a", "#bcc05a", n=6)
HOJA = _rampa("#1a2c32", "#22403a", "#2e563c", "#427040", "#5c8a44", "#80a24a", "#aab656", "#d6c466", n=8)
HIERBA = _rampa("#1e3234", "#2c4c3c", "#3e663e", "#5a8644", "#80a24c", "#aebc5a", "#e2cc70", n=7)
AGUA = _rampa("#2a2a5e", "#3c3a78", "#584488", "#7c5090", "#a85c8e", "#d8728a", "#fa9e84", "#ffd0a0", "#fff0d0", n=9)
TIERRA = _rampa("#3a2630", "#523438", "#6c4840", "#8a5e4a", "#a87a58", "#c49668", n=6)


# ---------------------------------------------------------------- matas de hierba (para pisar el pie de las cosas)
def matojo(F, x, y, esc, sem, n=None, k=1.0, ramp=HIERBA, ancho=None):
    r = np.random.RandomState(sem)
    n = n or max(3, int(4 + 4 * esc))
    ancho = ancho if ancho is not None else 2.5 * esc
    for b in range(n):
        h = max(2, int(round(r.uniform(3, 8) * esc))); x0 = x + r.uniform(-1, 1) * ancho
        inc = r.uniform(-0.45, 0.45)
        for j in range(h):
            f = j / max(1, h - 1)
            ci = int(np.clip(round(1 + f * (len(ramp) - 2) * (0.55 + 0.45 * k) * (1 if inc < 0.1 else 0.8)), 0, len(ramp) - 1))
            _px(F, x0 + inc * j * (0.6 + 0.6 * f), y - j, ramp[ci])


# ---------------------------------------------------------------- poste indicador con flechas
def _tabla(F, x0, y0, ang, L, alto, lado, sem, ramp, punta=True, letras=True, k=1.0):
    """Tabla con forma de flecha que sale de (x0, y0) hacia `lado` (+1 derecha, -1 izquierda), inclinada `ang` grados."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    a = math.radians(ang)
    dx, dy = lado * math.cos(a), math.sin(a)
    nx_, ny_ = -lado * math.sin(a), math.cos(a)                              # normal hacia abajo
    s = (XX - x0) * dx + (YY - y0) * dy
    q = (XX - x0) * nx_ + (YY - y0) * ny_
    mitad = alto / 2
    lim = np.minimum(mitad, (L - s) * 0.95 + 0.4) if punta else np.full_like(s, mitad)
    m = (s >= 0) & (s <= L) & (np.abs(q) <= lim)
    if r.rand() < 0.7:                                                       # esquina de atrás comida
        m &= ~((s < 1.6) & (q < -mitad + 1.2))
    m &= ~((np.abs(s - r.uniform(0.3, 0.6) * L) < 0.8) & (q > mitad - 0.9))  # un mordisco en el canto de abajo
    veta = 0.14 * (np.sin(q * 2.3 + ondas(s, sem, [(1.6, 9), (0.7, 4)])) > 0.55)
    t = 0.6 - 0.32 * (q / mitad) - veta + 0.08 * (np.sin(s * 1.7 + sem) > 0.8) + 0.06 * (r.rand(*s.shape) - 0.5)
    _pinta(F, m, ramp, t, 0.6, k)
    arriba = m & (q < -mitad + 1.0)
    F.img[arriba] = F.img[arriba] * 0.45 + _c("#f0cc90") * 0.55 * k + F.img[arriba] * 0.55 * (1 - k)
    _perfil(F, m, ramp[0], 0.85 * k + 0.15)
    if letras and alto >= 4:                                                 # letras grabadas: rayitas oscuras
        for j in np.arange(L * 0.22, L * 0.72, 1.0):
            if r.rand() < 0.68:
                qq = r.choice([-0.6, 0.4]) if alto < 6 else r.choice([-1.0, 0.0, 1.0])
                _px(F, x0 + dx * j + nx_ * qq, y0 + dy * j + ny_ * qq, ramp[1], 0.85 * k + 0.1)
    return m


def poste_indicador(F, x, yb, esc, sem, brazos, k=1.0, ramp=MADERA_GRIS):
    """Viejo poste de madera: palo redondo con la punta gastada y tablas en flecha clavadas delante.
    brazos: lista de (lado, altura relativa, largo, ángulo)."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    h = 34 * esc; w = max(1.3, 2.0 * esc)
    sombra(F, x + 7 * esc, yb + 0.5, 11 * esc, 2.0 * esc, 0.55)
    cx = x + 0.035 * (yb - YY)
    u = (XX - cx) / w
    top = yb - h + (np.abs(u) ** 2) * w * 0.8
    m = (np.abs(u) <= 1) & (YY >= top) & (YY <= yb)
    veta = 0.13 * (np.sin(u * 3.4 + ondas(YY, sem, [(1.2, 17), (0.5, 6)])) > 0.6)
    t = 0.6 - 0.45 * u - veta + 0.05 * (np.abs(u) < 0.3)
    _pinta(F, m, ramp, t, 0.6, k)
    grieta = m & (np.abs(XX - (cx + 0.25 * w)) < 0.5) & (YY > yb - h * 0.75) & (YY < yb - h * 0.35)
    F.img[grieta] = F.img[grieta] * 0.3 + ramp[0] * 0.7
    _perfil(F, m, ramp[0], 0.9)
    capuchon = m & (YY < top + 1.2)                                           # la punta, gastada y clara
    F.img[capuchon] = F.img[capuchon] * 0.5 + ramp[5] * 0.5
    for i, (lado, hr, L, ang) in enumerate(brazos):
        y0 = yb - h * hr
        x0 = x - lado * w * 1.3
        mt = _tabla(F, x0, y0, ang, L * esc, 5.2 * esc, lado, sem + 3 * i + 1, MADERA, k=k)
        som = m & np.roll(np.roll(mt, 1, 0), 1, 1) & ~mt                      # la tabla da sombra al palo
        som |= m & np.roll(mt, 2, 0) & ~mt
        F.img[som] *= 0.62
        _px(F, x + 0.3, y0, "#1e1620"); _px(F, x - 0.7, y0 - 1, "#e6d0b0", 0.7)   # el clavo
    matojo(F, x - w, yb + 0.5, esc * 0.9, sem + 9, k=k)
    matojo(F, x + w + 1, yb + 1, esc * 0.8, sem + 10, k=k)
    return m


# ---------------------------------------------------------------- valla de madera rota
def _palo(F, x, yb, h, w, sem, ramp, inclina=0.0, k=1.0):
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    cx = x + inclina * (yb - YY)
    u = (XX - cx) / w
    corte = r.uniform(-0.6, 0.6)                                             # punta cortada en bisel
    top = yb - h + corte * u * w * 0.6 + (np.abs(u) ** 3) * 0.8
    m = (np.abs(u) <= 1) & (YY >= top) & (YY <= yb)
    veta = 0.13 * (np.sin(u * 3.0 + ondas(YY, sem, [(1.2, 13), (0.5, 5)])) > 0.6)
    t = 0.58 - 0.42 * u - veta
    _pinta(F, m, ramp, t, 0.6, k)
    F.img[m & (YY < top + 1.1)] = ramp[5] * 0.7 + F.img[m & (YY < top + 1.1)] * 0.3
    _perfil(F, m, ramp[0], 0.85)
    return m


def _travesano(F, ax, ay, bx, by_, grueso, sem, ramp, k=1.0, roto=None):
    """Tabla larga entre dos puntos; roto = fracción donde se parte (canto astillado)."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    L = math.hypot(bx - ax, by_ - ay); dx, dy = (bx - ax) / L, (by_ - ay) / L
    nx_, ny_ = -dy, dx
    if ny_ < 0: nx_, ny_ = -nx_, -ny_
    s = (XX - ax) * dx + (YY - ay) * dy; q = (XX - ax) * nx_ + (YY - ay) * ny_
    fin = L if roto is None else L * roto
    astillas = 1.4 * np.sin(q * 3.1 + sem) if roto is not None else 0
    m = (s >= -0.5) & (s <= fin + astillas) & (np.abs(q) <= grueso / 2)
    veta = 0.12 * (np.sin(q * 2.8 + ondas(s, sem, [(1.4, 11)])) > 0.6)
    t = 0.66 - 0.42 * q / (grueso / 2) - veta
    _pinta(F, m, ramp, t, 0.6, k)
    _perfil(F, m, ramp[0], 0.9)
    _luz_borde(F, m, "#f4d4a0", 0.5 * k)
    if roto is not None:                                                     # la madera clara del corte
        punta = m & (s > fin - 1.2)
        F.img[punta] = F.img[punta] * 0.4 + ramp[6] * 0.6
    return m


def valla_rota(F, postes, sem, k=1.0, ramp=MADERA_GRIS):
    """postes: lista de (x, y_base, escala, inclinación) de lejos a cerca. Entre cada dos, dos travesaños; algunos
    faltan, otros cuelgan o están partidos. Se pintan de lejos a cerca."""
    r = np.random.RandomState(sem)
    estados = ["bien", "bien", "bien", "partido", "bien", "cuelga", "bien", "falta"]
    for i, (x, yb, esc, inc) in enumerate(postes):
        h, w = 15 * esc, max(1.0, 1.9 * esc)
        sombra(F, x + 4 * esc, yb + 0.5, 6 * esc, 1.6 * esc, 0.5)
        mp = _palo(F, x, yb, h, w, sem + i, ramp, inc, k)
        if i + 1 < len(postes):
            x2, y2, e2, inc2 = postes[i + 1]
            h2 = 15 * e2
            for j, alt in enumerate((0.78, 0.38)):
                est = estados[(i * 2 + j + sem) % len(estados)]
                ax, ay = x + inc * h * alt, yb - h * alt
                bx, by_ = x2 + inc2 * h2 * alt, y2 - h2 * alt
                g = 3.0 * (esc + e2) / 2
                if est == "falta": continue
                if est == "cuelga":                                          # suelto por un lado: cae hasta la hierba
                    bx, by_ = ax + (bx - ax) * 0.8, y2 - 1 + (yb - y2) * 0.2
                    mt = _travesano(F, ax, ay, bx, by_, g, sem + 20 + i * 2 + j, ramp, k)
                    continue
                mt = _travesano(F, ax, ay, bx, by_, g, sem + 20 + i * 2 + j, ramp, k, roto=r.uniform(0.45, 0.7) if est == "partido" else None)
                som = mp & np.roll(np.roll(mt, 1, 0), 1, 1) & ~mt
                F.img[som] *= 0.65
        matojo(F, x, yb + 0.5, esc, sem + 40 + i, k=k)
    # un trozo de tabla caído en la hierba
    if len(postes) > 2:
        x, yb, esc, _ = postes[len(postes) // 2]
        _travesano(F, x + 3 * esc, yb + 2 * esc, x + 12 * esc, yb + 3.5 * esc, 2.4 * esc, sem + 77, ramp, k, roto=0.9)
        matojo(F, x + 8 * esc, yb + 4 * esc, esc * 0.8, sem + 78, k=k)


# ---------------------------------------------------------------- piedras: sueltas, con musgo, y el murete de piedra seca
def piedra(F, cx, cy, rx, ry, sem, ramp=PIEDRA, musgo=0.0, k=1.0, sombra_=True, perfil=True):
    """Piedra redondeada con caras talladas (luz arriba a la izquierda), sombra de contacto y, si se pide, un casquete de
    musgo que cuelga por el borde."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    nx, ny = (XX - cx) / rx, (YY - cy) / ry
    an = np.arctan2(ny, nx); ph = r.uniform(6)
    rr = np.hypot(nx, ny)
    m = (rr <= 1 + 0.12 * np.sin(an * 3 + ph) + 0.06 * np.sin(an * 5 + 2 * ph)) & (ny <= 0.55)
    if not m.any(): return m
    if sombra_:
        sm = (((XX - cx - rx * 0.35) / (rx * 1.15)) ** 2 + ((YY - cy - ry * 0.45) / (ry * 0.4)) ** 2 <= 1) & ~m
        F.img[sm] *= 1 - 0.38 * k
    cara = np.floor(an / 1.0 + 2.4 * rr + ph)
    t = 0.56 - 0.38 * nx - 0.42 * ny + 0.2 * (((np.sin(cara * 12.9 + ph) * 437.5) % 1) - 0.5)
    _pinta(F, m, ramp, t, 0.5, k)
    if musgo > 0:
        cap = m & (ny < -0.05 + musgo * 0.6 * np.sin(nx * 4 + ph) * 0.4 + (musgo - 0.5) * 0.6) & (_ruido(F, sem, 1.0) > 0.3)
        cap |= m & np.roll(cap, 1, 0) & (np.sin(XX * 1.7 + ph) > 0.4)       # flecos que cuelgan
        _pinta(F, cap, MUSGO, 0.62 - 0.45 * nx - 0.3 * ny + 0.15 * (BY > 0.2), 0.6, k)
        b = cap & ~np.roll(cap, -1, 0) & m
        F.img[b] = F.img[b] * 0.4 + MUSGO[0] * 0.6
    if perfil: _perfil(F, m, ramp[0], 0.9 * k + 0.1)
    _luz_borde(F, m & (nx < 0.1) & (ny < 0.2), "#f4c890", 0.45 * k)
    return m


def murete(F, a, b, sem, filas=3, k=1.0, piedras_sueltas=True):
    """Murete de piedra seca entre a=(x, y_base, escala) (lejos) y b (cerca): hiladas de piedras irregulares con juntas
    oscuras, musgo encima y alguna piedra caída al pie."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    (xa, ya, ea), (xb, yb, eb) = a, b
    L = math.hypot(xb - xa, yb - ya)
    n_pasos = int(L * 3)
    # el cuerpo (las juntas), del que asoman las piedras
    cuerpo = np.zeros(F.img.shape[:2], bool)
    for i in range(n_pasos + 1):
        f = i / n_pasos; x = xa + (xb - xa) * f; y = ya + (yb - ya) * f; e = ea + (eb - ea) * f
        hh = 9 * e * (1 + 0.12 * math.sin(f * 17 + sem))
        cuerpo |= (np.abs(XX - x) <= 0.8) & (YY <= y) & (YY >= y - hh)
    cuerpo = ndimage.binary_closing(cuerpo, iterations=1)
    sombra(F, (xa + xb) / 2 + 4, (ya + yb) / 2 + 1, L / 2 + 6, 3 * (ea + eb) / 2, 0.5)
    _pinta(F, cuerpo, _rampa("#1e1a2a", "#2c2638", "#3a3244", n=3), 0.3 + 0.4 * (BY > 0), 0.4, k)
    # las piedras, hilada a hilada, de lejos a cerca
    for fila in range(filas):
        f = r.uniform(0, 0.06)
        while f < 1:
            e = ea + (eb - ea) * f
            largo = e * r.uniform(5.0, 8.5); alto = 9 * e / filas
            df = largo / max(L, 1)
            fc = min(1, f + df / 2)
            x = xa + (xb - xa) * fc; y = ya + (yb - ya) * fc
            cy = y - alto * (fila + 0.5) - 0.3
            sx = (xb - xa) / max(L, 1); sy = (yb - ya) / max(L, 1)
            # piedra estirada a lo largo del muro (su eje sigue la dirección del muro)
            u = ((XX - x) * sx + (YY - cy) * sy) / (largo / 2 * 0.95)
            v = (-(XX - x) * sy + (YY - cy) * sx)
            v = (YY - cy) / (alto / 2 * 0.92)
            ph = r.uniform(6)
            m = (np.abs(u) ** 2.4 + np.abs(v) ** 2.2 <= 1 + 0.15 * np.sin(np.arctan2(v, u) * 3 + ph)) & cuerpo
            ton = r.uniform(-0.12, 0.12)
            t = 0.55 + ton - 0.35 * v - 0.2 * u * np.sign(sx) * 0 - 0.18 * ((XX - x) / largo) + 0.1 * (((np.sin(np.floor(u * 2 + v) * 7.1 + ph) * 91.3) % 1) - 0.5)
            _pinta(F, m, PIEDRA, t, 0.5, k)
            b_ = m & ~np.roll(m, 1, 0)
            F.img[b_] = F.img[b_] * (1 - 0.5 * k) + _c("#f0c898") * 0.5 * k
            _perfil(F, m, PIEDRA[1], 0.7)
            f += df
    # musgo y hierba encima, a trozos
    top = cuerpo & ~np.roll(cuerpo, 1, 0)
    mus = ndimage.binary_dilation(top, iterations=1) & cuerpo & (_ruido(F, sem + 1, 1.3) > 0.45)
    _pinta(F, mus, MUSGO, 0.55 - 0.3 * (BY > 0.25) + 0.25 * (np.roll(~cuerpo, 1, 0)), 0.6, k)
    ys, xs = np.nonzero(top)
    for i in r.choice(len(ys), size=min(len(ys), int(L / 4)), replace=False) if len(ys) else []:
        e = ea + (eb - ea) * np.clip((ys[i] - ya) / max(1, yb - ya), 0, 1)
        if r.rand() < 0.6: matojo(F, xs[i] + .5, ys[i] + .8, e * 0.6, sem + 100 + i, n=3, k=k)
    # piedras caídas al pie y hierba que pisa la base
    for i in range(int(L / 10) + 1):
        f = r.rand(); e = ea + (eb - ea) * f
        x = xa + (xb - xa) * f + r.uniform(-1, 3) * e; y = ya + (yb - ya) * f + r.uniform(1.5, 3.5) * e
        if piedras_sueltas and r.rand() < 0.55: piedra(F, x, y, 2.6 * e, 1.8 * e, sem + 200 + i, musgo=0.3 * r.rand(), k=k)
        matojo(F, xa + (xb - xa) * r.rand(), ya + (yb - ya) * f + 0.8, e * 0.8, sem + 300 + i, k=k)
    return cuerpo


# ---------------------------------------------------------------- plantas
def arbusto_bayas(F, fo, x, y, rx, ry, sem, baya="#d8344a", k=1.0, oscura=0.0):
    """Arbusto redondo de hojas pequeñas con racimos de bayas (luz a la izquierda, brillo de un píxel)."""
    b = fo.copa_bolas(x, y - ry * 0.6, rx, ry * 0.8, sem, (max(2.2, rx * 0.22), max(3.2, rx * 0.36)))
    sombra(F, x + rx * 0.45, y + 1, rx * 1.1, max(2, ry * 0.3), 0.5)
    hoja = _rampa("#18283a", "#1e3c44", "#285648", "#3a704a", "#52884c", "#74a252", "#a6bc5c", "#dccc70", n=8)
    m = fo.racimo(F, b, [tuple(c) for c in hoja], sem, L=(-0.85, -0.4), hojas=0.28, base=y,
                  borde_luz=("#ffd27a", 0.6 * k), oscura=oscura - 0.06, glob=0.4)
    _perfil(F, m, "#121e26", 0.9)
    r = np.random.RandomState(sem + 5)
    dentro = ndimage.binary_erosion(m, iterations=2)
    ys, xs = np.nonzero(dentro & ((dentro & ~ndimage.binary_erosion(dentro, iterations=2)) | (r.rand(*m.shape) < 0.05)))
    bc = _c(baya); osc = bc * 0.55; cla = bc + (255 - bc) * 0.55
    esc = max(0.8, rx / 14)
    for i in r.choice(len(ys), size=min(len(ys), int(3 + rx * 0.45)), replace=False) if len(ys) else []:
        cx, cy = xs[i] + .5, ys[i] + .5
        for (dx, dy) in [(0, 0), (1.6, 0.4), (0.6, 1.5)][: r.randint(1, 4)]:
            px, py = cx + dx * esc, cy + dy * esc
            if esc >= 1.3:
                for (ex, ey, c) in ((0, 0, cla), (1, 0, bc), (0, 1, bc), (1, 1, osc)):
                    _px(F, px + ex, py + ey, c, 0.6 + 0.4 * k)
            else:
                _px(F, px, py, bc, 0.6 + 0.4 * k); _px(F, px + 1, py, osc, 0.5)
    return m


def _tallo(F, x, yb, h, curva, c, ancho=1):
    pts = []
    for j in range(int(h) + 1):
        f = j / max(1, h)
        px = x + curva * f * f
        pts.append((px, yb - j))
        _px(F, px, yb - j, c)
        if ancho > 1: _px(F, px + 1, yb - j, c, 0.7)
    return pts


def _hojas_base(F, x, yb, esc, sem, n=4, k=1.0):
    r = np.random.RandomState(sem)
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2) * (110 / max(1, n - 1)) + r.uniform(-10, 10))
        L = esc * r.uniform(5, 8)
        for j in range(int(L)):
            f = j / L; w = math.sin(math.pi * min(1, f * 1.1)) * esc * 1.3
            px, py = x + math.cos(a) * j, yb + math.sin(a) * j * 0.6
            for q in np.arange(-w, w + 0.01, 0.7):
                lz = 0.5 + 0.3 * (q < 0) + 0.15 * (math.cos(a) < 0)
                ci = int(np.clip(round(lz * (len(HOJA) - 1) * (0.6 + 0.4 * k)), 1, len(HOJA) - 2))
                _px(F, px - q * math.sin(a), py + q * math.cos(a) * 0.6, HOJA[ci])
            _px(F, px, py, HOJA[1])


def dedalera(F, x, yb, esc, sem, color="#d65aa8", k=1.0):
    """Dedalera: vara alta con campanas colgando hacia un lado, más pequeñas hacia la punta, y capullos verdes arriba."""
    r = np.random.RandomState(sem)
    h = esc * r.uniform(24, 32); cur = r.uniform(-2, 2) * esc
    _hojas_base(F, x, yb, esc, sem, 5, k)
    pts = _tallo(F, x, yb, h, cur, HOJA[2], 1 + (esc > 1.2))
    pc = _c(color)
    flor = [pc * 0.42, pc * 0.6, pc * 0.8, pc, pc + (255 - pc) * 0.3, pc + (255 - pc) * 0.6]
    n = int(h * 0.55 / max(1.6, 2.4 * esc * 0.75))
    for i in range(n):
        f = i / max(1, n - 1)
        j = int(h * (0.3 + 0.55 * f)); px, py = pts[min(j, len(pts) - 1)]
        lado = 1 if (i % 3) else -1                                          # casi todas hacia el mismo lado
        s = esc * (1.0 - 0.55 * f)
        cx, cy = px + lado * 1.6 * s, py + 0.8 * s
        L, wv = 2.6 * s, 1.3 * s
        for dy_ in np.arange(0, L + 0.01, 0.6):
            for dx_ in np.arange(-wv, wv + 0.01, 0.6):
                if abs(dx_) > wv * (0.55 + 0.45 * dy_ / max(L, 1e-3)): continue
                lz = 0.65 - 0.45 * dx_ / max(wv, 0.5) * lado * 0 - 0.4 * dx_ / max(wv, .5) + 0.15 * (dy_ < L * 0.4)
                ci = int(np.clip(round(lz * 5 * (0.5 + 0.5 * k) + 2.5 * (1 - k) * 0.4), 0, 5))
                _px(F, cx + dx_, cy + dy_, flor[ci])
        _px(F, cx, cy + L, flor[0])                                          # la boca, oscura
        if s > 0.9: _px(F, cx - 0.5, cy + L - 0.8, "#f8e8f0", 0.6 * k)       # motas del interior
    for i in range(3):                                                       # capullos en la punta
        px, py = pts[-1 - i * 2] if len(pts) > i * 2 else pts[-1]
        _px(F, px + (1 if i % 2 else -1), py, HOJA[4 - (i > 0)])
    return pts


def lupino(F, x, yb, esc, sem, color="#6a7ae0", k=1.0):
    """Lupino: espiga cónica de florecillas en verticilos, más claras y verdes hacia la punta; hojas en abanico."""
    r = np.random.RandomState(sem)
    h = esc * r.uniform(18, 24); cur = r.uniform(-1.5, 1.5) * esc
    _hojas_base(F, x, yb, esc * 0.9, sem, 6, k)
    pts = _tallo(F, x, yb, h, cur, HOJA[2])
    pc = _c(color)
    flor = [pc * 0.45, pc * 0.65, pc * 0.85, pc, pc + (255 - pc) * 0.35, pc + (255 - pc) * 0.7]
    j0 = int(h * 0.42)
    for j in range(j0, len(pts)):
        f = (j - j0) / max(1, len(pts) - j0)
        px, py = pts[j]
        wv = esc * 2.3 * (1 - f) ** 0.8 + 0.5
        for dx_ in np.arange(-wv, wv + 0.01, 1.0):
            if (j + int(dx_ * 2)) % 2 and wv > 1.2: continue
            lz = 0.55 - 0.4 * dx_ / max(wv, 0.8) + 0.25 * f + 0.1 * ((j % 3) == 0)
            ci = int(np.clip(round(lz * 5 * (0.55 + 0.45 * k) + 2.2 * (1 - k)), 0, 5))
            c = flor[ci] if f < 0.82 else (HOJA[4] * 0.5 + flor[4] * 0.5)
            _px(F, px + dx_, py, c)
    return pts


def amapola(F, x, yb, esc, sem, k=1.0, color="#e8382c"):
    """Amapola: tallo fino y curvo, copa de cuatro pétalos rojos con el centro oscuro; a veces un capullo cerrado."""
    r = np.random.RandomState(sem)
    h = esc * r.uniform(9, 15); cur = r.uniform(-3, 3) * esc
    pts = _tallo(F, x, yb, h, cur, HOJA[3])
    px, py = pts[-1]
    pc = _c(color)
    flor = [pc * 0.45, pc * 0.68, pc * 0.85, pc, pc + (255 - pc) * 0.3, pc + (255 - pc) * 0.55]
    R = 2.0 * esc
    for dy_ in np.arange(-R, R * 0.7 + 0.01, 0.5):
        for dx_ in np.arange(-R * 1.15, R * 1.15 + 0.01, 0.5):
            d = math.hypot(dx_ / 1.15, dy_)
            if d > R: continue
            a = math.atan2(dy_, dx_); pliegue = math.cos(a * 2) > 0.85 and d > R * 0.4
            lz = 0.62 - 0.35 * dx_ / R - 0.3 * dy_ / R - 0.2 * pliegue
            ci = int(np.clip(round(lz * 5 * (0.55 + 0.45 * k) + 2.2 * (1 - k)), 0, 5))
            _px(F, px + dx_, py - R * 0.4 + dy_, flor[ci])
    _px(F, px, py - R * 0.4, "#241622"); _px(F, px + 0.6, py - R * 0.4 + 0.6, "#241622", 0.7)
    if esc >= 1: _px(F, px - R * 0.5, py - R * 0.9, flor[5], 0.8 * k)
    if r.rand() < 0.6:                                                       # capullo
        qx, qy = x + r.choice([-1, 1]) * esc * 2.2, yb - h * 0.6
        _tallo(F, qx, yb, h * 0.6, r.uniform(-1, 1), HOJA[3])
        _px(F, qx, qy - 1, HOJA[4]); _px(F, qx + 0.6, qy - 1, HOJA[2]); _px(F, qx, qy - 2, flor[2])


def mata_flores(F, tipo, x, yb, esc, sem, n=4, ancho=6, k=1.0, **kw):
    r = np.random.RandomState(sem)
    plantas = sorted([(x + r.uniform(-ancho, ancho) * esc, yb + r.uniform(-1.5, 1.5) * esc, esc * r.uniform(0.75, 1.1))
                      for _ in range(n)], key=lambda p: p[1])
    for i, (px, py, e) in enumerate(plantas):
        sombra(F, px + 2 * e, py + 0.5, 3 * e, 1.0 * e, 0.4)
        tipo(F, px, py, e, sem + 11 * i, k=k, **kw)
    for i in range(n):
        matojo(F, x + r.uniform(-ancho, ancho) * esc, yb + r.uniform(0, 1.5) * esc, esc * 0.8, sem + 50 + i, k=k)


def helecho(F, fo, x, y, esc, sem, k=1.0):
    ramp = [tuple(c) for c in _rampa("#1a2c32", "#244638", "#36603c", "#527e40", "#78a046", "#a8bc56", n=6)]
    fo.helecho(F, x, y, esc, ramp, sem, n=5 + int(esc > 0.9))


# ---------------------------------------------------------------- tocón con setas
def tocon(F, fo, x, yb, esc, sem, k=1.0):
    """Tocón cortado: corteza cilíndrica con raíces, cara del corte con anillos y una astilla que queda de pie; musgo
    a la sombra y setas al pie."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    w, h = 6 * esc, 8 * esc
    sombra(F, x + 4 * esc, yb + 0.5, w * 1.5, 2.2 * esc, 0.6)
    corteza = _rampa("#221a24", "#36282e", "#4e3838", "#6a4c42", "#8a644e", "#a87e5c", n=6)
    u = (XX - x) / w
    raiz = np.clip(1 - (yb - YY) / (2.6 * esc), 0, 1) ** 2 * 0.5 * (1 + 0.6 * np.sin(u * 7 + sem))
    cuerpo = (np.abs(u) <= 1 + raiz) & (YY <= yb) & (YY >= yb - h)
    t = 0.58 - 0.42 * np.clip(u, -1, 1) - 0.15 * (np.sin(u * 9 + ondas(YY, sem, [(1, 5)])) > 0.55)
    _pinta(F, cuerpo, corteza, t, 0.6, k)
    _perfil(F, cuerpo, corteza[0], 0.9)
    # la cara del corte (elipse vista desde arriba), con anillos y una grieta
    ry = 2.2 * esc
    cara = _elipse(F, x, yb - h, w, ry)
    d = np.hypot((XX - x) / w, (YY - (yb - h)) / ry)
    anillo = (np.sin(d * 9 + sem) > 0.5) * 0.12
    madera = _rampa("#6a4c3e", "#8e6a50", "#b48a62", "#d2a874", "#ead0a0", n=5)
    _pinta(F, cara, madera, 0.75 - 0.3 * (XX - x) / w - anillo - 0.2 * d ** 3, 0.5, k)
    _perfil(F, cara, madera[0], 0.6)
    grieta = cara & (np.abs((XX - x) * 0.4 + (YY - (yb - h)) * 1.0 - 0.2) < 0.45) & (d > 0.25)
    F.img[grieta] = madera[0]
    canto = cara & ~np.roll(cara, 1, 0)
    F.img[canto] = F.img[canto] * 0.5 + madera[4] * 0.5
    # astilla de pie detrás, a la derecha
    ax = x + w * 0.45
    ast = (YY >= yb - h - 4.5 * esc + np.abs(XX - ax) * 2.2) & (YY <= yb - h + 0.5) & (np.abs(XX - ax) <= 1.8 * esc) & ~cara
    ast |= (YY >= yb - h - 4.5 * esc + np.abs(XX - ax) * 2.2) & (np.abs(XX - ax) <= 1.8 * esc) & cara & (YY < yb - h - ry * 0.2)
    _pinta(F, ast, corteza, 0.6 - 0.4 * (XX - ax) / (1.8 * esc), 0.5, k)
    _perfil(F, ast, corteza[0], 0.9)
    # musgo en el lado de la sombra
    mus = cuerpo & (u > 0.2) & (_ruido(F, sem, 0.9) > 0.5) & (YY > yb - h * 0.85)
    _pinta(F, mus, MUSGO, 0.4 - 0.2 * u, 0.6, k)
    # setas: rojas con motas al pie, pardas en un corro
    rojo = [tuple(c) for c in _rampa("#4a1424", "#7a1e2a", "#b02c30", "#de4a3a", "#ff8a64", n=5)]
    pardo = [tuple(c) for c in _rampa("#3a2428", "#5e3a32", "#86563e", "#b07c52", "#d8a874", n=5)]
    pie = [tuple(c) for c in _rampa("#8a7a7c", "#c0b0a4", "#ece0cc", n=3)]
    setas = [(x - w * 1.05, yb + 1.2 * esc, 1.25 * esc, rojo, "#fff4e8"), (x - w * 1.55, yb + 0.4 * esc, 0.9 * esc, rojo, "#fff4e8"),
             (x + w * 1.1, yb + 1.6 * esc, 0.85 * esc, pardo, None), (x + w * 1.45, yb + 1.0 * esc, 0.65 * esc, pardo, None),
             (x - w * 0.4, yb + 1.8 * esc, 0.7 * esc, pardo, None)]
    for i, (sx, sy, se, so, mo) in enumerate(sorted(setas, key=lambda s: s[1])):
        fo.seta(F, sx, sy, se, so, pie, sem + i, motas=mo)
    matojo(F, x - w * 0.8, yb + 1, esc * 0.8, sem + 20, k=k); matojo(F, x + w * 0.7, yb + 1.5, esc * 0.8, sem + 21, k=k)
    return cuerpo


# ---------------------------------------------------------------- mojón con una runa que brilla
def mojon_runa(F, x, yb, esc, sem, k=1.0, brillo="#8ef0ff", halo_c="#4ac8ff"):
    """Mojón de piedra viejo, algo inclinado, con musgo, y una runa grabada que brilla tenue (toque mágico)."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    w, h = 4 * esc, 13 * esc
    sombra(F, x + 4 * esc, yb + 0.5, w * 1.8, 1.8 * esc, 0.55)
    cx = x + 0.08 * (yb - YY)
    u = (XX - cx) / (w * (1 - 0.12 * np.clip((yb - YY) / h, 0, 1.5)))
    top = yb - h + (np.abs(u) ** 2) * w * 0.9
    m = (np.abs(u) <= 1 + 0.06 * np.sin(YY * 1.3 + sem)) & (YY >= top) & (YY <= yb)
    cara = np.floor(u * 1.5 + (YY - yb) / (3.5 * esc))
    t = 0.6 - 0.42 * u - 0.15 * (YY - top < 1.5) * -1 + 0.14 * (((np.sin(cara * 9.7 + sem) * 437.5) % 1) - 0.5)
    _pinta(F, m, PIEDRA, t, 0.5, k)
    mus = m & (((YY > yb - h * 0.3) & (_ruido(F, sem, 0.8) > 0.45)) | ((YY < top + 2.2 * esc) & (u > -0.2) & (_ruido(F, sem + 1, 0.8) > 0.5)))
    _pinta(F, mus, MUSGO, 0.5 - 0.3 * u, 0.6, k)
    _perfil(F, m, PIEDRA[0], 0.9)
    _luz_borde(F, m & (u < 0), "#f4c890", 0.5 * k)
    # la runa (un trazo como de flecha con dos ramas): halo, surco oscuro y núcleo claro
    ry0 = yb - h * 0.72
    trazos = [(0, 0, 0, 1.0), (0, 0.15, -0.55, 0.45), (0, 0.15, 0.55, 0.45), (0, 0.55, 0.5, 0.85)]
    halo_m = _elipse(F, x, ry0 + h * 0.25, 9 * esc, 10 * esc)
    d = np.hypot((XX - x) / (9 * esc), (YY - ry0 - h * 0.25) / (10 * esc))
    f = np.clip(1 - d, 0, 1) ** 1.5 * 0.7
    f = np.round(f * 6 + BY * 0.9) / 6
    a = F.img[halo_m]; bc = _c(halo_c)
    F.img[halo_m] = a + (255 - a) * (bc / 255) * np.clip(f[halo_m], 0, 1)[:, None]
    for (x0, y0, x1, y1) in trazos:
        n = int(max(2, 6 * esc * math.hypot(x1 - x0, y1 - y0) + 2))
        for i in range(n + 1):
            ff = i / n
            px = x + 0.08 * h * 0.5 + (x0 + (x1 - x0) * ff) * 2.2 * esc
            py = ry0 + (y0 + (y1 - y0) * ff) * 6.5 * esc
            _px(F, px + 0.6, py + 0.6, "#1a2a44", 0.6)
            _px(F, px, py, brillo)
    _px(F, x + 0.08 * h * 0.5, ry0, "#ffffff")
    # motas de luz que suben
    for i in range(3):
        _px(F, x + r.uniform(-5, 5) * esc, ry0 - r.uniform(2, 9) * esc, brillo, 0.7)
    matojo(F, x - w, yb + 0.6, esc * 0.9, sem + 5, k=k); matojo(F, x + w, yb + 1, esc * 0.8, sem + 6, k=k)
    return m


# ---------------------------------------------------------------- árbol mediano
def arbol(F, fo, x, yb, alto, sem, k=1.0, bruma=0.0):
    corteza = neblina(_rampa("#2a2030", "#3e2c38", "#58403e", "#7a5848", "#a07656", "#c49468", n=6), bruma)
    copa = neblina(_rampa("#1c2e3a", "#24423c", "#305840", "#447044", "#5c8a46", "#7ca24a", "#a6b456", "#d8c264", n=8), bruma)
    w = max(1.2, alto * 0.05)
    sombra(F, x + alto * 0.22, yb + 0.5, alto * 0.32, max(1.5, alto * 0.06), 0.5)
    fo.tronco(F, x, yb - alto * 0.62, yb, w, w * 1.6, [tuple(c) for c in corteza], sem, 0.5, raices=w)
    fo.racimo(F, fo.copa_bolas(x, yb - alto * 0.66, alto * 0.34, alto * 0.3, sem, (max(2, alto * 0.07), max(3, alto * 0.13))),
              [tuple(c) for c in copa], sem + 3, hojas=0.22, borde_luz=("#ffc870", 0.55), glob=0.3, oscura=0.05)


# ---------------------------------------------------------------- lo lejano: casita y molino con humo
def casita(F, x, yb, esc, sem, bruma=0.3):
    """Casita de labranza lejana: pared encalada (cara izquierda al sol), tejado, chimenea con humo y una ventana
    encendida."""
    YY, XX, BY = _rej(F)
    pared = neblina(_rampa("#7a5a70", "#a8808a", "#d8aca0", "#f4d4b8", n=4), bruma)
    teja = neblina(_rampa("#3a2034", "#5a2c3a", "#844040", "#a85a4a", n=4), bruma)
    w, h = 7 * esc, 5 * esc
    frente = (XX >= x - w) & (XX <= x + w * 0.35) & (YY <= yb) & (YY >= yb - h)
    lado = (XX > x + w * 0.35) & (XX <= x + w) & (YY <= yb) & (YY >= yb - h + (XX - x - w * 0.35) * 0.25)
    _pinta(F, frente, pared, 0.75 + 0.1 * (BY > 0.3), 0.3)
    _pinta(F, lado, pared, 0.3, 0.3)
    # tejado a dos aguas: el hastial (triángulo) al frente y el faldón hacia la derecha
    pico = x - w * 0.32
    hast = (YY < yb - h + 0.5) & (YY >= yb - h - (w * 0.68 - np.abs(XX - pico)) * 0.7) & (np.abs(XX - pico) <= w * 0.68)
    _pinta(F, hast, pared, 0.62, 0.3)
    fald = (XX >= pico) & (XX <= x + w + 1) & (YY < yb - h + 1 + (XX - x - w * 0.35).clip(0) * 0.25) & \
           (YY >= yb - h - w * 0.68 * 0.7 + (XX - pico) * 0.12) & ~hast
    _pinta(F, fald, teja, 0.55 - 0.3 * (XX - pico) / w + 0.15 * (np.sin(XX * 1.6) > 0.6), 0.4)
    alero = hast & ~np.roll(hast, 1, 0) | (hast & ~np.roll(hast, -1, 1))
    F.img[alero] = teja[1]
    # ventana encendida y puerta
    _px(F, x - w * 0.6, yb - h * 0.55, "#ffd27a"); _px(F, x - w * 0.6 + 1, yb - h * 0.55, "#ffb04a")
    if esc > 0.8: _px(F, x - w * 0.6, yb - h * 0.55 + 1, "#ffb04a")
    for j in range(int(2.5 * esc) + 1): _px(F, x - w * 0.05, yb - j, teja[0])
    # chimenea
    chx = x + w * 0.55; chy = yb - h - w * 0.3
    for j in range(int(3 * esc) + 1):
        _px(F, chx, chy - j, teja[1]); _px(F, chx + 1, chy - j, teja[0])
    humo(F, chx + 0.5, chy - 3 * esc - 1, esc, sem)
    return frente | lado | hast | fald


def humo(F, x, y, esc, sem, n=9):
    """Humo en bocanadas redondas que suben, crecen, se van a la derecha con el aire y se deshacen."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    cols = _rampa("#8a6a8c", "#b48ea4", "#dcb8bc", "#f6dcd0", n=4)
    for i in range(n):
        f = i / (n - 1)
        cx = x + (f ** 1.6) * 14 * esc + math.sin(f * 5 + sem) * 1.2 * esc
        cy = y - f * 22 * esc
        rr = (0.9 + 2.6 * f) * esc
        m = _elipse(F, cx, cy, rr, rr * 0.85)
        if not m.any(): continue
        d = np.hypot(XX - cx + rr * 0.4, YY - cy + rr * 0.4) / (rr * 1.4)
        t = 0.85 - 0.6 * d
        alfa = (1 - f) ** 0.8 * 0.85
        keep = m & (BY + 0.5 < alfa * 1.15 + 0.05)                            # se deshace en trama al subir
        old = F.img.copy()
        _pinta(F, keep, cols, t, 0.5)
        F.img[keep] = old[keep] * (1 - alfa) + F.img[keep] * alfa


def molino(F, x, yb, esc, sem, bruma=0.3, ang=0.35):
    """Molino de viento lejano: torre troncocónica (luz a la izquierda), caperuza y cuatro aspas con su enrejado."""
    YY, XX, BY = _rej(F)
    pared = neblina(_rampa("#6a5070", "#987a8c", "#c8a4a4", "#ecccb8", n=4), bruma)
    teja = neblina(_rampa("#34203a", "#52303e", "#7a4446", n=3), bruma)
    madera = neblina(_rampa("#3a2a34", "#5a4446", "#8a6c5c", "#c0a07c", n=4), bruma)
    h = 16 * esc; w0, w1 = 4 * esc, 2.6 * esc
    t_ = np.clip((yb - YY) / h, 0, 1)
    wv = w0 + (w1 - w0) * t_
    u = (XX - x) / wv
    torre = (np.abs(u) <= 1) & (YY <= yb) & (YY >= yb - h)
    _pinta(F, torre, pared, 0.7 - 0.5 * u, 0.4)
    _px(F, x - 0.5, yb - h * 0.45, "#ffd27a"); _px(F, x - 0.5, yb, pared[0]); _px(F, x - 0.5, yb - 1, pared[0])
    cap = _elipse(F, x, yb - h, w1 * 1.25, 2.2 * esc) & (YY <= yb - h + 0.5)
    _pinta(F, cap, teja, 0.7 - 0.4 * (XX - x) / w1, 0.4)
    # aspas
    cx, cy = x + 0.3, yb - h + 0.5
    for i in range(4):
        a = ang + i * math.pi / 2
        L = 11 * esc
        for j in np.arange(0, L, 0.5):
            px, py = cx + math.cos(a) * j, cy + math.sin(a) * j
            _px(F, px, py, madera[1])
            if j > 2.5 * esc:                                                 # el bastidor de la vela, a un lado
                ox, oy = -math.sin(a) * 2.0 * esc, math.cos(a) * 2.0 * esc
                _px(F, px + ox, py + oy, madera[2 + ((int(j * 2) % 3) == 0)])
                if int(j * 2) % 3 == 0:
                    for q in np.arange(0.5, 2.0 * esc, 0.5): _px(F, px + ox * q / (2 * esc), py + oy * q / (2 * esc), madera[3], 0.7)
    _px(F, cx, cy, madera[0])


# ---------------------------------------------------------------- arroyo y puente de tablas
def arroyo(F, yc, ancho, sem, k=1.0, evita=None):
    """Arroyo que cruza la pradera: yc(x) y ancho(x) en px; agua con el cielo reflejado (claro arriba, con reflejos
    alargados), orilla de tierra al fondo, borde claro delante, piedras con espuma y juncos."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    xs = np.arange(F.img.shape[1]) + .5
    c = yc(xs); a = ancho(xs)
    ci, ai = c[XX.astype(int)], a[XX.astype(int)]
    irr = 0.6 * np.sin(XX * 0.7 + sem) + 0.5 * np.sin(XX * 0.31 + 2 * sem)
    agua = np.abs(YY - ci) <= ai / 2 + irr * 0.5
    v = (YY - ci) / (ai / 2)                                                  # -1 orilla de atrás, +1 de delante
    # orilla de atrás: la cara de tierra que se ve, con raíces de hierba
    talud = ~agua & (YY > ci - ai / 2 - 2.8 - 0.8 * np.sin(XX * 0.5 + sem)) & (YY < ci)
    _pinta(F, talud, TIERRA, 0.45 - 0.25 * (YY - (ci - ai / 2 - 3)) / 3 + 0.12 * (np.sin(XX * 1.3) > 0.7), 0.6, k)
    # el agua: reflejo del cielo (más violeta arriba, el resplandor del ocaso cerca de la orilla de delante)
    ondas_ = np.sin(XX * 0.22 + YY * 2.6 + 3 * np.sin(XX * 0.05 + sem)) > 0.72
    t = 0.3 + 0.4 * (v + 1) / 2 + 0.28 * ondas_ + 0.18 * (_ruido(F, sem, (0.6, 4)) - 0.5) - 0.22 * (v < -0.55)
    _pinta(F, agua, AGUA, t, 0.7, k)
    arr = agua & ~np.roll(agua, 1, 0)
    F.img[arr] = AGUA[0]
    aba = agua & ~np.roll(agua, -1, 0)
    F.img[aba] = F.img[aba] * (1 - 0.6 * k) + _c("#ffe0b0") * 0.6 * k
    # piedras en el agua con espuma
    for i in range(int(F.img.shape[1] / 18)):
        x = r.uniform(4, F.img.shape[1] - 4)
        if evita is not None and evita(x): continue
        y = yc(np.array([x]))[0] + r.uniform(-0.3, 0.3) * ancho(np.array([x]))[0]
        rx = r.uniform(1.5, 3.2)
        piedra(F, x, y, rx, rx * 0.65, sem + 30 + i, k=k, sombra_=False)
        for dx in (-rx - 1, rx + 1, rx + 2):
            _px(F, x + dx, y + 0.5, "#f8ecf0", 0.7 * k)
        _px(F, x + rx + 3, y + 0.5, "#f8ecf0", 0.4 * k)
    return agua, talud


def juncos(F, x, yb, esc, sem, n=7, k=1.0):
    r = np.random.RandomState(sem)
    verde = _rampa("#1e3234", "#2e4c3a", "#46683e", "#6a8a44", "#9aaa52", n=5)
    for i in range(n):
        h = esc * r.uniform(7, 14); x0 = x + r.uniform(-3, 3) * esc; inc = r.uniform(-0.15, 0.2)
        for j in range(int(h)):
            f = j / h
            _px(F, x0 + inc * j, yb - j, verde[int(np.clip(round(1 + f * 3 * (0.6 + 0.4 * k)), 0, 4))])
        if r.rand() < 0.45:                                                   # espadaña
            tx, ty = x0 + inc * h, yb - h
            for j in range(int(2.5 * esc) + 1):
                _px(F, tx, ty + j, "#5a3428"); _px(F, tx + 1, ty + j, "#3a2024")
            _px(F, tx, ty, "#8a5a3c")


def puente(F, x0, x1, ytop, ybot, sem, k=1.0, ramp=MADERA):
    """Puente de tablas sobre el arroyo, visto desde arriba: tablas atravesadas (cada una con su tono, veta, clavos y
    rendija), dos troncos de bordillo a lo largo de los lados, el canto delantero en sombra, un poste de amarre en cada
    esquina y su sombra sobre el agua."""
    YY, XX, BY = _rej(F)
    r = np.random.RandomState(sem)
    tablon = _rampa("#2a1e26", "#4a3434", "#6c4c40", "#906850", "#b48a62", "#d4aa78", "#ecc894", n=7)
    tronco_ = _rampa("#1e161c", "#33252a", "#4e3a36", "#6c5242", "#8e6e52", "#b08c64", n=6)
    # sombra en el agua, a la derecha y abajo
    som = (XX > x1) & (XX < x1 + 7) & (YY > ytop + 3) & (YY < ybot + 3)
    F.img[som] *= 0.55
    # tablas
    y = ytop; i = 0
    tablas = np.zeros(F.img.shape[:2], bool)
    rota = r.randint(2, 5)
    while y < ybot - 1:
        ph = r.choice([5, 5, 6]); ton = r.uniform(-0.1, 0.1)
        a0 = x0 + r.uniform(-1.5, 0.5); a1 = x1 + r.uniform(-0.5, 1.5)
        if i == rota: a1 = x1 - r.uniform(8, 12)                              # una tabla partida por la punta
        inc = r.uniform(-0.025, 0.025)
        yy0 = y + inc * (XX - x0)
        m = (XX >= a0) & (XX <= a1) & (YY >= yy0) & (YY < yy0 + ph - 1)
        veta = 0.12 * (np.sin(YY * 2.7 + ondas(XX, sem + i, [(1.5, 17), (0.6, 6)])) > 0.6)
        nudo = 0.18 * (np.hypot(XX - r.uniform(a0 + 8, a1 - 8), (YY - yy0 - ph / 2) * 1.6) < 1.1)
        t = 0.7 + ton - 0.22 * (YY - yy0) / ph - 0.1 * (XX - x0) / (x1 - x0) - veta - nudo
        _pinta(F, m, tablon, t, 0.6, k)
        arriba = m & ~np.roll(m, 1, 0)
        F.img[arriba] = F.img[arriba] * (1 - 0.45 * k) + _c("#f8dcaa") * 0.45 * k
        if i == rota:
            pu = m & (XX > a1 - 1.5)
            F.img[pu] = tablon[6] * 0.7 + F.img[pu] * 0.3
        for vx in (x0 + 7, x1 - 7):                                           # clavos sobre las vigas
            if a0 < vx < a1:
                _px(F, vx + .5, y + 2.5, "#2a1e22"); _px(F, vx - .5, y + 1.5, "#f8e4c0", 0.6 * k)
        tablas |= m
        y += ph; i += 1
    # rendijas: la línea de debajo de cada tabla, oscura, y algo de agua que se ve entre ellas
    rend = ndimage.binary_dilation(tablas, structure=[[0], [1], [1]]) & ~tablas & (YY < ybot) & (XX > x0) & (XX < x1)
    F.img[rend] = tablon[2]
    # canto delantero: el grueso de la última tabla, en sombra
    canto = (np.roll(tablas, 2, 0) | np.roll(tablas, 1, 0)) & ~tablas & (YY >= ybot - 2)
    _pinta(F, canto, tablon, 0.22 - 0.12 * (XX - x0) / (x1 - x0), 0.5, k)
    # bordillos: un tronco a cada lado, a lo largo del puente
    for bx in (x0 + 1.5, x1 - 1.5):
        m = (np.abs(XX - bx) <= 2.4) & (YY >= ytop + 0.5) & (YY <= ybot + 1)
        u = (XX - bx) / 2.4
        _pinta(F, m, tronco_, 0.62 - 0.45 * u - 0.12 * (np.sin(YY * 0.9 + bx) > 0.7), 0.5, k)
        cab = m & (YY >= ybot - 0.5)                                         # la testa del tronco, con sus anillos
        F.img[cab] = tronco_[4]
        _perfil(F, m, tronco_[0], 0.9)
        F.img[m & np.roll(~m, 1, 1)] = F.img[m & np.roll(~m, 1, 1)] * 0.5 + _c("#f0c898") * 0.5
        sm = np.roll(m, 1, 1) & ~m & tablas
        F.img[sm] *= 0.7
    # postes de amarre en las cuatro esquinas
    for (px, pyb, h) in ((x0 + 1.5, ybot + 2, 7), (x1 - 1.5, ybot + 2, 6)):
        _palo(F, px, pyb, h, 2.4, sem + int(px + pyb), MADERA_GRIS, 0, k)
    return tablas


# ---------------------------------------------------------------- vida: mariposas, luciérnagas, pájaros
def mariposa(F, x, y, sem, color="#ffd84a"):
    r = np.random.RandomState(sem)
    c = _c(color); osc = c * 0.6; cla = c + (255 - c) * 0.5
    abierta = r.rand() < 0.6
    _px(F, x, y, "#2a1e24"); _px(F, x, y + 1, "#2a1e24")
    if abierta:
        for (dx, dy, cc) in ((-1, 0, cla), (-2, -1, c), (-1, -1, c), (1, 0, c), (2, -1, osc), (1, -1, c), (-1, 1, osc), (1, 1, osc)):
            _px(F, x + dx, y + dy, cc)
    else:
        for (dx, dy, cc) in ((-1, -1, c), (-1, -2, cla), (0, -2, c), (1, -1, osc)):
            _px(F, x + dx, y + dy, cc)


def luciernagas(F, pts, nucleo="#f8ffb0", halo_c="#b8f060", r_halo=3.0, f_halo=0.5):
    YY, XX, BY = _rej(F)
    for (x, y) in pts:
        d = np.hypot(XX - x, YY - y) / r_halo
        m = d < 1
        f = np.round(np.clip(1 - d, 0, 1) ** 1.6 * 4 + BY * 0.8) / 4 * f_halo
        a = F.img[m]; b = _c(halo_c)
        F.img[m] = a + (255 - a) * (b / 255) * np.clip(f[m], 0, 1)[:, None]
        _px(F, x, y, nucleo)


def pajaro(F, x, y, esc, sem, c="#3a2a4a"):
    """Pájaro lejano: dos alas en arco (una «m» abierta), con las puntas más claras."""
    r = np.random.RandomState(sem)
    sube = r.rand() < 0.5
    L = max(2, int(round(3 * esc)))
    _px(F, x, y, c)
    for lado in (-1, 1):
        for j in range(1, L + 1):
            f = j / L
            dy = -(math.sin(f * math.pi * 0.9) * 1.4 * esc) if sube else (-1.2 * esc * f + 0.9 * esc * f * f)
            _px(F, x + lado * j, y + dy, c, 1.0 if j < L else 0.6)


# ================================================================ cómo se reparte todo en cada portada
# Lo grande y contrastado va a los lados y en la franja entre el horizonte y los botones; donde van los botones solo
# piezas bajas con los valores apretados (k < 1).
def _borde_cam(cam_c, cam_w, y, lado, extra=0.0):
    yi = int(np.clip(y, 0, len(cam_c) - 1))
    return cam_c[yi] + lado * (cam_w[yi] + extra)


def puebla_vertical(F, fo, cam_c, cam_w, contraste, zona_botones):
    """Portada 320x640: horizonte en y ≈ 296, botones en x 40–280, y 330–470."""
    kz = lambda x, y: float(contraste(np.array(y))) if zona_botones(x, y) else 1.0
    # --- lejos: molino y casita en las colinas de la derecha, con su humo
    molino(F, 230, 296, 0.8, 1, bruma=0.3, ang=0.3)
    casita(F, 256, 298, 0.9, 2, bruma=0.26)
    # --- franja entre el horizonte y los botones: un árbol, el murete que cruza el prado, una valla junto al camino
    arbol(F, fo, 272, 316, 38, 81, bruma=0.1)
    murete(F, (194, 314, 0.55), (326, 326, 0.85), 82)
    postes = []
    for y, e in ((302, 0.36), (309, 0.44), (317, 0.53), (326, 0.62)):
        postes.append((_borde_cam(cam_c, cam_w, y, -1, 5 + 9 * e), y, e, 0.0))
    valla_rota(F, postes, 83)
    arbusto_bayas(F, fo, 220, 328, 9, 7, 84)
    # --- izquierda, junto a los botones
    helecho(F, fo, 32, 342, 1.0, 86); helecho(F, fo, 4, 352, 0.8, 87)
    piedra(F, 16, 392, 15, 9, 180, musgo=0.7)
    matojo(F, 4, 393, 1.2, 181); matojo(F, 30, 394, 1.1, 182)
    mata_flores(F, dedalera, 22, 432, 1.55, 88, n=3, ancho=4)
    arbusto_bayas(F, fo, 12, 462, 18, 12, 89)
    # --- derecha, junto a los botones
    arbusto_bayas(F, fo, 306, 358, 19, 13, 91, baya="#7a4ad0")
    piedra(F, 312, 398, 11, 7, 183, musgo=0.6)
    mata_flores(F, lupino, 300, 432, 1.55, 92, n=4, ancho=4)
    helecho(F, fo, 312, 450, 1.1, 93)
    # --- donde van los botones: solo cosas bajas y de valores apretados
    for i, (x, y, rx) in enumerate([(70, 360, 3.6), (196, 404, 3.0), (236, 442, 3.8), (96, 452, 3.2), (186, 350, 2.4), (112, 404, 2.4),
                                     (250, 356, 2.8), (58, 412, 3.0)]):
        piedra(F, x, y, rx, rx * 0.62, 120 + i, musgo=0.4, k=0.45 * kz(x, y))
        matojo(F, x + rx, y + 1, 0.7, 140 + i, k=0.5 * kz(x, y))
    for i, (x, y) in enumerate([(232, 452), (84, 386), (210, 372)]):
        pardo = [tuple(c) for c in _rampa("#3a2c2e", "#58403a", "#7a5a46", "#94724e", n=4)]
        pie = [tuple(c) for c in _rampa("#6a6262", "#8a7e76", "#a69684", n=3)]
        fo.seta(F, x, y, 0.7, pardo, pie, 160 + i); fo.seta(F, x + 3, y + 1, 0.5, pardo, pie, 170 + i)
    # --- abajo, delante: valla rota junto al camino, poste indicador, arroyo con puente
    mojon_runa(F, 22, 486, 1.5, 90)
    mata_flores(F, dedalera, 22, 576, 1.7, 94, n=3, ancho=3)
    postes = [(68, 492, 1.3, 0.0), (52, 506, 1.42, 0.03), (35, 522, 1.56, -0.02), (17, 540, 1.72, 0.08), (-2, 560, 1.9, 0.0)]
    valla_rota(F, postes, 95)
    arbusto_bayas(F, fo, 272, 536, 22, 14, 96)
    piedra(F, 226, 494, 9, 6, 184, musgo=0.6)
    matojo(F, 218, 496, 1.2, 185)
    mata_flores(F, lupino, 244, 590, 1.7, 97, n=4, ancho=4, color="#8a6ae6")
    poste_indicador(F, _borde_cam(cam_c, cam_w, 566, 1, 24), 566, 1.9, 98,
                    [(-1, 0.86, 21, -5), (1, 0.66, 17, 7), (-1, 0.47, 14, 3)])
    yc = lambda x: 608 + 5 * np.sin(x / 38 + 1) + 0.03 * (x - 160)
    an = lambda x: 18 + 3 * np.sin(x / 25 + 2)
    xc = _borde_cam(cam_c, cam_w, 608, 0, 0)
    agua, talud = arroyo(F, yc, an, 99, evita=lambda x: abs(x - xc) < 50)
    juncos(F, 20, yc(np.array([20.]))[0] - 9, 1.5, 100, n=9); juncos(F, 296, yc(np.array([296.]))[0] - 9, 1.6, 101, n=9)
    juncos(F, 246, yc(np.array([246.]))[0] + 12, 1.4, 102, n=6)
    yt = yc(np.array([xc]))[0]; a_ = an(np.array([xc]))[0]
    puente(F, xc - 40, xc + 40, yt - a_ / 2 - 5, yt + a_ / 2 + 5, 103)
    tocon(F, fo, 62, 626, 1.9, 104)
    mata_flores(F, amapola, 236, 640, 1.8, 106, n=5, ancho=5)
    mata_flores(F, amapola, 302, 640, 1.7, 107, n=4, ancho=4)
    # --- vida
    for i, (x, y, c) in enumerate([(232, 310, "#ffd84a"), (122, 326, "#f8f4ee"), (296, 396, "#ff9ac0"), (226, 566, "#ffd84a"),
                                   (210, 630, "#8ab6ff"), (48, 540, "#f8f4ee")]):
        mariposa(F, x, y, 300 + i, c)
    luciernagas(F, [(30, 540), (240, 500), (296, 596), (120, 632), (200, 636), (46, 452), (304, 386), (12, 520), (186, 520)])
    for i, (x, y, e) in enumerate([(236, 196, 1.0), (249, 189, 0.9), (262, 198, 0.8), (224, 205, 0.7), (40, 236, 0.7), (52, 230, 0.6)]):
        pajaro(F, x, y, e, 400 + i)


def puebla_apaisada(F, fo, cam_c, cam_w, contraste, zona_botones):
    """Portada 320x288: horizonte en y ≈ 124, botones en x 40–280, y 200–280."""
    kz = lambda x, y: float(contraste(np.array(y))) if zona_botones(x, y) else 1.0
    molino(F, 236, 123, 0.62, 1, bruma=0.32, ang=0.3)
    casita(F, 256, 125, 0.7, 2, bruma=0.28)
    murete(F, (196, 142, 0.34), (278, 147, 0.46), 82)
    arbol(F, fo, 270, 170, 38, 81, bruma=0.08)
    postes = []
    for y, e in ((140, 0.26), (148, 0.32), (158, 0.4), (170, 0.5), (184, 0.6)):
        postes.append((_borde_cam(cam_c, cam_w, y, -1, 4 + 8 * e), y, e, 0.0))
    valla_rota(F, postes, 83)
    arbusto_bayas(F, fo, 228, 180, 11, 8, 84)
    poste_indicador(F, _borde_cam(cam_c, cam_w, 192, 1, 13), 192, 0.98, 98, [(-1, 0.86, 20, -5), (1, 0.64, 16, 7)])
    mojon_runa(F, 106, 196, 1.0, 90)
    helecho(F, fo, 36, 170, 0.9, 86)
    arbusto_bayas(F, fo, 68, 188, 12, 8, 89)
    tocon(F, fo, 28, 200, 1.1, 104)
    piedra(F, 16, 236, 13, 8, 180, musgo=0.7)
    matojo(F, 4, 237, 1.1, 181); matojo(F, 28, 238, 1.0, 182)
    mata_flores(F, dedalera, 20, 274, 1.4, 88, n=3, ancho=4)
    mata_flores(F, amapola, 36, 290, 1.4, 106, n=4, ancho=4)
    helecho(F, fo, 4, 290, 1.1, 87)
    arbusto_bayas(F, fo, 292, 200, 14, 9, 91, baya="#7a4ad0")
    mata_flores(F, lupino, 300, 288, 1.4, 92, n=4, ancho=4)
    helecho(F, fo, 316, 262, 1.0, 93)
    mata_flores(F, amapola, 284, 286, 1.2, 107, n=3, ancho=4)
    for i, (x, y, rx) in enumerate([(70, 222, 2.6), (226, 236, 2.4), (238, 266, 3.0), (100, 262, 2.4), (200, 214, 2.0)]):
        piedra(F, x, y, rx, rx * 0.62, 120 + i, musgo=0.4, k=0.45 * kz(x, y))
        matojo(F, x + rx, y + 1, 0.55, 140 + i, k=0.5 * kz(x, y))
    for i, (x, y, c) in enumerate([(212, 168, "#ffd84a"), (60, 200, "#f8f4ee"), (290, 196, "#ff9ac0")]):
        mariposa(F, x, y, 300 + i, c)
    luciernagas(F, [(20, 230), (302, 258), (52, 276), (274, 190), (8, 188)])
    for i, (x, y, e) in enumerate([(238, 76, 0.9), (250, 70, 0.8), (262, 79, 0.7)]):
        pajaro(F, x, y, e, 400 + i)
