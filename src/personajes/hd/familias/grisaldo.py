# Grisaldo el Apagaluces (RAPTOR), el que encerró a las seis hadas en sus farolillos. Lienzo de 128x176.
# Hechicero alto y flaco: capucha de pico caído (el mago lleva sombrero de ala ancha), capa gris ceniza
# remendada, barba como ceniza. De su cayado de madera quemada cuelgan seis farolillos apagados con un
# hada presa en cada uno. Con la otra mano pellizca el aire, como quien apaga una vela: le sale un hilo de humo.
# Colores fríos y apagados, para que no se confunda con el mago (gris lavanda, madera cálida, gema azul).
import math, random
import numpy as np
from scipy import ndimage
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, ojo, tela, mechon, plano_color

CAPA_G = tonos(["#b6bab2", "#8e948e", "#6c7270", "#505656", "#383e40", "#24292c", "#14171a"], 10)   # gris ceniza, tirando a verde frío
FORRO = tonos(["#4a5052", "#363b3e", "#25292c", "#17191c", "#0d0e10"], 7)
TUNICA = tonos(["#646878", "#474b5a", "#31343f", "#20222b", "#121319"], 8)
PIEL_G = tonos(["#e6ded2", "#c4b8aa", "#9a8e84", "#6e625e", "#483e3e", "#2c2426"], 9)     # piel pálida y cetrina
BARBA = tonos(["#c4c1b8", "#a4a19a", "#86837e", "#6a6763", "#52504d", "#3c3a38", "#282625"], 9)   # gris ceniza, más sucio que la barba blanca del mago
TIZNE = "#2e2926"                                                                          # hollín pegado en los mechones
MAD_Q = tonos(["#958c84", "#6e6660", "#4e4744", "#34302f", "#201d1e"], 8)                  # madera quemada
HIERRO_V = tonos(["#a8aab4", "#767884", "#52545f", "#373843", "#22232b", "#121218"], 9)     # hierro viejo y negro
BOTA = tonos(["#8a8080", "#625a5a", "#423c3e", "#28242a", "#141116"], 7)
CUERDA = tonos(["#b4ac9c", "#8a8272", "#625c50", "#403c34", "#26231e"], 6)
HILO = "#bdb6a4"
REMIENDOS = [tonos(["#a49a86", "#7e7462", "#5c5446", "#3e382f", "#26221c"], 7),            # arpillera parda
             tonos(["#8a96a2", "#66727e", "#4a545e", "#323a42", "#1e2328"], 7),            # paño azul gastado
             tonos(["#9a9c84", "#76785f", "#565844", "#3a3c2e", "#24251c"], 7)]            # lona verdosa
# las seis hadas presas, de izquierda a derecha: su luz casi apagada
HADAS = [["#ffd890", "#f2a040", "#c8601c", "#6a2a10"],    # Elementos
         ["#ffd0dc", "#ff9ab4", "#e8607c", "#6a1c34"],    # Amor
         ["#f4fcff", "#9bdcff", "#4a90d0", "#1a4480"],    # Helada
         ["#e4fff0", "#7cd8a8", "#48ac7c", "#22503c"],    # Sabores
         ["#d8ccff", "#9a88c8", "#6a5a96", "#2a2046"],    # Oscuro
         ["#ffffff", "#d6dee8", "#a4b0c0", "#46506a"]]    # Mantium


class CompG(Comp):
    """Lienzo de Grisaldo: igual que Comp, pero el humo (C.velo) se pone al final, encima de la tinta y sin ella,
    para que se deshaga en el aire en vez de quedar recortado como una pieza."""
    velo = None

    def final(self, sombras=True):
        img = super().final(sombras)
        if self.velo is not None:
            m, col = self.velo; img[m, :3] = col[m]; img[m, 3] = 255
        return img


def humo(C):
    """Voluta de humo que nace como un hilo en las yemas, se ensancha al subir, se dobla y se deshace en jirones
    que se separan y se oscurecen (se vuelven transparentes) hacia arriba. Devuelve (máscara, color)."""
    HUMO = tonos(["#dcdee2", "#b6b9c0", "#91949e", "#70737e", "#575a66", "#45475a"], 8)
    m = np.zeros((C.h, C.w), bool); col = np.zeros((C.h, C.w, 3), np.uint8)
    tramos = [  # (puntos, radio abajo, radio arriba, cuánto se apaga 0..1 abajo y arriba)
        ([(116.0, 69.6), (115.4, 66.0), (114.8, 62.6), (115.8, 59.4), (117.2, 56.6)], 0.45, 1.1, 0.0, 0.05),
        ([(117.2, 56.8), (118.0, 53.4), (117.4, 50.0), (115.6, 47.2)], 1.1, 2.3, 0.05, 0.2),
        ([(115.4, 46.6), (113.6, 44.4), (112.8, 41.6)], 1.7, 0.7, 0.3, 0.55),
        ([(114.0, 39.4), (113.4, 37.0), (114.4, 34.6)], 1.0, 0.45, 0.6, 0.8),
        ([(118.0, 46.0), (119.4, 43.4), (119.2, 40.6)], 1.0, 0.4, 0.4, 0.7),
        ([(116.2, 36.4), (117.4, 35.2)], 0.7, 0.5, 0.85, 0.9)]
    for pts, r0, r1, f0, f1 in tramos:
        P = curva(pts, 6, cerrada=False); N = len(P) - 1
        for k, (a, b) in enumerate(zip(P, P[1:])):
            t = k / max(1, N - 1); r = r0 + (r1 - r0) * t; f = f0 + (f1 - f0) * t
            mm = C.capsula(a, b, r) & ~m
            I = C.I_cil(a, b, r + 0.6, spec=0.0) * (1 - 0.75 * f)
            col[mm] = C.color(np.clip(I, 0, 1), HUMO, dither=0.35)[mm]; m |= mm
    # el humo deja ver a través: dentro de los tramos anchos se abren huecos y el canto es más oscuro que el centro
    hueco = C.elipse(117.4, 50.6, 0.7, 1.5, rot=0.3)
    m &= ~hueco
    canto = m & ~ndimage.binary_erosion(m)
    col[canto & (C.yy < 56)] = (col[canto & (C.yy < 56)] * 0.8).astype(np.uint8)
    return m, col


def _tubo(C, pts, r0, r1, ramp, perfil, spec=0.25, f=1.0, n=8, dither=0.25, bulto=0.0):
    """Tubo de una sola pieza (sin juntas) a lo largo de una curva: ramas, cayado, mangas, dedos.
    bulto: engrosamientos irregulares a lo largo (madera nudosa)."""
    P = curva(pts, n, cerrada=False)
    m = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w)); N = len(P) - 1
    rr = lambda k: (r0 + (r1 - r0) * k / N) * (1 + bulto * (math.sin(k * 0.61 + 1.0) * 0.6 + math.sin(k * 1.7) * 0.4))
    for k, (a, b) in enumerate(zip(P, P[1:])):
        ra = rr(k); rb = rr(k + 1)
        mm = C.capsula(a, b, ra, rb); Ii = C.I_cil(a, b, max(ra, rb) + 0.01, spec=spec)
        nuevo = mm & ~m; I[nuevo] = Ii[nuevo]; m |= mm
    C.pieza(m, C.color(np.clip(I * f, 0, 1), ramp, dither=dither), perfil=perfil)
    return m, P


def _mezcla(a, b, t):
    a = np.array(rgb(a) if isinstance(a, str) else a, float); b = np.array(rgb(b) if isinstance(b, str) else b, float)
    return tuple(int(round(v)) for v in a * (1 - t) + b * t)


def cadena(C, a, b):
    """Cadena de eslabones: uno de frente (anillo con hueco) y otro de canto, alternos."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(2, int(L / 2.6))
    for k in range(n):
        t = (k + 0.5) / n; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if k % 2 == 0:
            e = C.elipse(x, y, 1.3, 1.7)
            C.pieza(e, C.color(C.I_esfera(x - 0.4, y - 0.4, 1.4, 1.8, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
            C.px([(x, y)], HIERRO_V[7])
        else:
            e = C.elipse(x, y, 0.7, 1.8)
            C.pieza(e, C.color(C.I_cil_v(x, 0.8, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])


def gancho(C, x, y, d=1):
    """Gancho de hierro forjado clavado en la madera, con la punta doblada hacia arriba."""
    _tubo(C, [(x - d * 1.5, y - 2.5), (x, y), (x + d * 1.4, y + 1.2), (x + d * 2, y - 0.6)], 1.1, 0.8, HIERRO_V, HIERRO_V[8], spec=0.6, n=5, dither=0)


def hada_presa(C, hx, hy, hada, vid):
    """El hada presa, píxel a píxel y de frente: cabecita redonda con pelo, cuello, cuerpo con los bracitos y
    vestido de campana; detrás, dos pares de alas de libélula translúcidas (canto claro, membrana que deja ver el
    cristal) separadas de la cabeza por un hueco. Lo vivo es la cara y el cuerpo: es lo que da luz."""
    FIG = ["W..,H,..W",
           "WW.HHH.WW",
           ".Wv,H,vW.",
           "..WvnvW..",
           "...aBa...",
           "..vWBWv..",
           ".vW.D.Wv.",
           ".W.DDD.W.",
           "...DdD...",
           "..DDdDD..",
           "...f.f..."]
    ala = _mezcla("#ffffff", hada[0], 0.45)
    tono = {"W": (ala, 0.62), "v": ("#ffffff", 0.3), ",": (_mezcla("#ffffff", hada[0], 0.55), 0.7),
            "H": ("#ffffff", 0.95), "h": (_mezcla("#ffffff", hada[0], 0.4), 0.9), "n": (hada[0], 0.7), "B": (_mezcla("#ffffff", hada[0], 0.6), 0.92),
            "a": (hada[0], 0.7), "D": (hada[1], 0.9), "d": (hada[2], 0.9), "f": (hada[1], 0.55)}
    x0, y0 = int(hx) - 4, int(hy) - 5
    for fy, fila in enumerate(FIG):
        for fx, c in enumerate(fila):
            X, Y = x0 + fx, y0 + fy
            if c == "." or not vid[Y, X]: continue
            col, f = tono[c]
            if c == "D" and fx < 4: col = _mezcla(hada[0], hada[1], 0.4)                # la luz de su cara le da al vestido por arriba
            if c == "W" and fy <= 1: f = 0.7                                              # punta del ala, más viva
            C.rgb[Y, X] = _mezcla(C.rgb[Y, X], col, f)


def farolillo(C, cx, top, hada, s=1.0, tipo=0, ancho=1.0, alto=1.0):
    """Farolillo de hierro y cristal ahumado: argolla, sombrerete, cristal con el hada presa y su luz tenue, base.
    tipo: 0 cúpula, 1 pico, 2 cebolla con pomo alto, 3 tejadillo chato. Devuelve (máscara del cristal, centro del hada, fondo)."""
    s = s * 1.2                                                                    # más grandes que antes: que el hada quepa entera
    w = 4.7 * s * ancho; hc = 4.2 * s; hv = 10 * s * alto
    panza = {0: 0.5, 1: 0.2, 2: 0.9, 3: 1.4}[tipo]                                 # cuánto se abomba el cristal
    y0 = top + 2.2 + (1.4 if tipo == 2 else 0); yv = y0 + hc; yb = yv + hv
    # argolla de colgar
    arg = C.elipse(cx, top + 0.4, 2.0, 1.9) & ~C.elipse(cx, top + 0.4, 0.9, 0.8)
    C.pieza(arg, C.color(C.I_esfera(cx - 0.5, top, 2.2, 2.1, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    if tipo == 2:                                                                  # vástago del pomo alto
        _tubo(C, [(cx, top + 1.6), (cx, y0 + 0.6)], 0.9, 1.1, HIERRO_V, HIERRO_V[8], spec=0.6, n=3, dither=0)
    # cristal: fondo ahumado, el resplandor del hada y la propia hada, que se pinta dentro sin perfil
    vid = C.poly(curva([(cx - w + 0.4, yv - 0.5), (cx, yv - 1), (cx + w - 0.4, yv - 0.5), (cx + w + panza, yv + hv * 0.5),
                        (cx + w - 0.4, yb + 0.5), (cx, yb + 0.8), (cx - w + 0.4, yb + 0.5), (cx - w - panza, yv + hv * 0.5)], 6))
    hx, hy = int(round(cx)) + 0.5, int(round(yv + hv * 0.5)) + 0.5
    d = np.sqrt(((C.xx - hx) / (w * 0.95)) ** 2 + ((C.yy - hy) / (hv * 0.55)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 1.6 * 0.5 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.08
    base = np.array(rgb("#121419"), float); luz = np.array(rgb(hada[2]), float)
    col = np.clip(base * (1 - glow[..., None]) + luz * glow[..., None], 0, 255).astype(np.uint8)
    C.pieza(vid, col)
    hollin = vid & (C.yy < yv + 1.6) & (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < 0.75)
    C.rgb[hollin] = rgb("#0e0f13")                                                # hollín en lo alto del cristal: está apagado
    hada_presa(C, hx, hy, hada, vid)
    # reflejo del cristal arriba a la izquierda (luz de fuera, fría)
    C.px([(cx - w + 1.4, yv + 2), (cx - w + 1.4, yv + 3)], "#8a92a4")
    # montantes de las esquinas: cilindros de hierro que siguen la panza del cristal
    for dx in (-1, 1):
        _tubo(C, [(cx + dx * w * 1.02, yv - 0.6), (cx + dx * (w + panza + 0.4), yv + hv * 0.5), (cx + dx * w * 1.02, yb + 0.4)], 1.05, 1.05, HIERRO_V, HIERRO_V[8], spec=0.6, n=4, dither=0)
    # sombrerete con canto saliente
    if tipo == 0:
        som = C.poly(curva([(cx - w - 1.6, yv + 0.4), (cx - w + 0.2, y0 + 1.2), (cx, y0 - 0.4), (cx + w - 0.2, y0 + 1.2), (cx + w + 1.6, yv + 0.4), (cx, yv + 1.2)], 6))
    elif tipo == 1:
        som = C.poly(curva([(cx - w - 1.6, yv + 0.4), (cx - w * 0.5, y0 + 1.4), (cx, y0 - 1.6), (cx + w * 0.5, y0 + 1.4), (cx + w + 1.6, yv + 0.4), (cx, yv + 1.2)], 6))
    elif tipo == 2:
        som = C.poly(curva([(cx - w - 1.2, yv + 0.4), (cx - w - 0.6, y0 + 1.6), (cx - 1.4, y0 - 0.4), (cx, y0 - 1.8), (cx + 1.4, y0 - 0.4), (cx + w + 0.6, y0 + 1.6), (cx + w + 1.2, yv + 0.4), (cx, yv + 1.4)], 6))
    else:
        som = C.poly(curva([(cx - w - 2.2, yv + 0.6), (cx - w * 0.6, y0 + 2.2), (cx, y0 + 1.6), (cx + w * 0.6, y0 + 2.2), (cx + w + 2.2, yv + 0.6), (cx, yv + 1.2)], 6))
    C.pieza(som, C.color(C.I_esfera(cx - 1.5, y0 + 1, w + 3, hc + 1.5, spec=0.55, brillo=16), HIERRO_V, dither=0.2), perfil=HIERRO_V[8])
    C.trazo([(cx - w - 0.8, yv + 0.2), (cx + w + 0.8, yv + 0.2)], HIERRO_V[6], solo=som)        # canto en sombra
    C.oscurece(som & (C.yy < y0 + 1.6), 0.8)                                               # hollín de la chimenea
    if tipo == 2:
        po = C.elipse(cx, y0 - 2.2, 1.3, 1.2)
        C.pieza(po, C.color(C.I_esfera(cx - 0.4, y0 - 2.6, 1.3, 1.2, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    # base: aro con grosor y su remate (gota, pincho o nada)
    bas = C.elipse(cx, yb + 1.2, w + (1.4 if tipo != 3 else 2.0), 1.7 if tipo != 1 else 1.3)
    C.pieza(bas, C.color(C.I_cil_h(yb + 1.2, 1.7, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    if tipo in (0, 2):
        rem = C.elipse(cx, yb + 3.4, 1.3, 1.2)
        C.pieza(rem, C.color(C.I_esfera(cx - 0.4, yb + 3, 1.3, 1.2, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    elif tipo == 1:
        rem = C.poly(curva([(cx - 1.3, yb + 2.2), (cx + 1.3, yb + 2.2), (cx + 0.3, yb + 5), (cx, yb + 5.6), (cx - 0.3, yb + 5)], 4))
        C.pieza(rem, C.color(C.I_cil_v(cx - 0.3, 1.4, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    return vid, (hx, hy - 1), hada[1]


def resplandor(C, focos, cristales, r=13.0, f=1.0, canto=1.0):
    """La luz de cada hada alumbra lo que tiene cerca (el hierro de su farolillo, la madera, la manga, la mano):
    una mancha de su color, en trama de pantalla (aclara lo oscuro sin quemar lo claro), más fuerte cuanto más
    cerca, y más todavía en el canto de cada pieza que mira hacia el farolillo. No toca los cristales."""
    fuera = (C.dueno >= 0) & ~cristales
    L = np.zeros((C.h, C.w, 3)); yi, xi = C.yy.astype(int), C.xx.astype(int)
    for (x, y), col in focos:
        dx, dy = x - C.xx, y - C.yy; d = np.sqrt(dx * dx + dy * dy) + 1e-6
        a = np.clip(1 - d / r, 0, 1) ** 1.25 * f
        # canto que mira a la luz: el vecino hacia el farolillo es de otra pieza (o aire)
        vx = np.clip(xi + np.round(dx / d).astype(int), 0, C.w - 1); vy = np.clip(yi + np.round(dy / d).astype(int), 0, C.h - 1)
        mira = (C.dueno[vy, vx] != C.dueno) & ~cristales[vy, vx]
        a = np.clip(a * (1 + canto * mira), 0, 1)
        c = np.array(col, float); c = np.clip(c.mean() + (c - c.mean()) * 1.7, 0, 255)       # la luz, más saturada que el hada
        L = 255 - (255 - L) * (1 - a[..., None] * c / 255)
    out = 255 - (255 - C.rgb.astype(float)) * (255 - L) / 255
    C.rgb[fuera] = np.clip(out, 0, 255).astype(np.uint8)[fuera]


def veta(C, m, P, fase=0.0, k=2.3):
    """Veta de la madera: líneas que corren a lo largo del palo y se ondulan, más marcadas en la sombra."""
    P = np.array(P); ys, xs = np.nonzero(m)
    if not len(xs): return
    px_, py_ = xs + 0.5, ys + 0.5
    d2 = (px_[:, None] - P[None, :, 0]) ** 2 + (py_[:, None] - P[None, :, 1]) ** 2
    j = d2.argmin(1); jn = np.clip(j + 1, 0, len(P) - 1); jp = np.clip(j - 1, 0, len(P) - 1)
    tx, ty = P[jn, 0] - P[jp, 0], P[jn, 1] - P[jp, 1]; L = np.hypot(tx, ty) + 1e-6
    sgn = ((px_ - P[j, 0]) * (-ty) + (py_ - P[j, 1]) * tx) / L
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = seg[j]
    g = np.sin(sgn * k + 1.4 * np.sin(t * 0.08 + fase) + 0.7 * np.sin(t * 0.21 + fase * 2))
    osc = g > 0.72; cla = (g < -0.88) & (sgn < 0.3)
    C.rgb[ys[osc], xs[osc]] = (C.rgb[ys[osc], xs[osc]] * 0.78).astype(np.uint8)
    C.rgb[ys[cla], xs[cla]] = np.clip(C.rgb[ys[cla], xs[cla]] * 1.14 + 6, 0, 255).astype(np.uint8)


def pinta(C, m, col):
    """Pinta dentro de lo ya puesto sin crear pieza (sin perfil ni sombra de contacto): mechones, vetas."""
    m = m & (C.dueno >= 0)
    C.rgb[m] = col[m] if col.ndim == 3 else col


def _ang_pliegue(C, m, xc, periodo, abre=0.5, semilla=0.0):
    """Fase del pliegue en cada píxel de una tela que cuelga (la usan la tela y los remiendos cosidos encima)."""
    ys = C.yy[m]; y0, y1 = (ys.min(), ys.max()) if ys.size else (0, 1)
    t = np.clip((C.yy - y0) / max(1, y1 - y0), 0, 1)
    u = (C.xx - xc) / (1 - abre + abre * t)
    return 2 * math.pi * u / periodo + 1.2 * np.sin(u * 0.21 + semilla) + 0.5 * np.sin(C.yy * 0.045 + semilla * 2), t


def tela_g(C, m, ramp, xc, periodo, amp=0.6, base=None, abre=0.5, semilla=0.0, spec=0.06, dither=0.3):
    """Tela que cuelga: pliegues de anchura irregular que se abren en abanico hacia abajo y se marcan más abajo."""
    ang, t = _ang_pliegue(C, m, xc, periodo, abre, semilla)
    nx = np.sin(ang) * amp * (0.45 + 0.55 * t) - 0.2
    I = C._I(nx, np.zeros_like(nx) - 0.1, np.ones_like(nx), spec=spec)
    if base is not None: I = I * 0.6 + base * 0.45
    return C.color(np.clip(I, 0, 1), ramp, dither=dither)


def corteza(C, m, P, n, rnd, ramp):
    """Grietas de la madera quemada: surcos que siguen el palo, cada uno con su labio claro arriba a la izquierda."""
    for _ in range(n):
        k = rnd.randrange(1, len(P) - 4); (ax, ay), (bx, by) = P[k], P[k + 3]
        L = math.hypot(bx - ax, by - ay) + 1e-6; px, py = -(by - ay) / L, (bx - ax) / L
        off = rnd.uniform(-1.2, 1.2)
        a = (ax + px * off, ay + py * off); b = (bx + px * off, by + py * off)
        C.trazo([a, b], ramp[6], solo=m)
        C.px([(a[0] - 0.7, a[1] - 0.7)], ramp[1]) if m[int(a[1] - 0.7), int(a[0] - 0.7)] else None


def remiendo(C, cx, cy, w, h, ang, ramp, solo, pliegue, hilachas=(), hilo=HILO):
    """Remiendo cosido: un trozo de otra tela, casi rectangular y de canto definido, que se dobla con los pliegues
    de la capa (sus cantos de arriba y abajo suben y bajan con cada pliegue y su luz es la de la capa debajo).
    Está montado encima: canto de arriba a la izquierda con luz, canto de abajo a la derecha con grosor y sombra
    sobre la capa, una costura de puntadas largas a un píxel del borde y hebras sueltas en un canto deshilachado.
    pliegue: (xc, periodo, abre, semilla) de la tela que tapa."""
    xc, periodo, abre, sem = pliegue
    fase, _ = _ang_pliegue(C, solo, xc, periodo, abre, sem)
    ca, sa = math.cos(ang), math.sin(ang)
    u = (C.xx - cx) * ca + (C.yy - cy) * sa; v = -(C.xx - cx) * sa + (C.yy - cy) * ca
    v = v + 0.55 * np.cos(fase)                                                    # el pliegue empuja la tela arriba y abajo
    u = u * (1 + 0.03 * np.sin(fase))                                              # y la estrecha donde se esconde
    wb = w * (1 + 0.04 * np.sin(v * 0.5 + cx)); hb = h * (1 + 0.04 * np.sin(u * 0.45 + cy))   # cantos algo torcidos, cortados a tijera
    pm = ((np.abs(u) / wb) ** 6 + (np.abs(v) / hb) ** 6 <= 1) & solo
    lum = C.rgb.astype(float).mean(-1); l0, l1 = np.mean(rgb(CAPA_G[-1])), np.mean(rgb(CAPA_G[0]))
    I = np.clip((lum - l0) / (l1 - l0) * 1.1 - 0.02, 0, 1)
    C.pieza(pm, C.color(I, ramp, dither=0.12))                                     # sin perfil: la sombra de contacto la pone la capa
    er = ndimage.binary_erosion(pm)
    filo = pm & ~np.roll(np.roll(pm, 1, 0), 1, 1)                                  # canto de arriba a la izquierda, levantado y con luz
    pinta(C, filo, plano_color(C, ramp[1]))
    canto = pm & ~np.roll(np.roll(pm, -1, 0), -1, 1)                               # grosor del canto de abajo a la derecha
    pinta(C, canto & ~filo, plano_color(C, ramp[5]))
    # costura: puntadas de dos píxeles y un hueco, a un píxel del borde; el hilo toma la luz de la tela
    anillo = er & ~ndimage.binary_erosion(er)
    ys, xs = np.nonzero(anillo); orden = np.argsort(np.arctan2(ys + 0.5 - cy, xs + 0.5 - cx))
    hilo = np.array(rgb(hilo), float)
    for n, k in enumerate(orden):
        if n % 3 == 2: continue
        y, x = ys[k], xs[k]; f = 0.55 + 0.45 * I[y, x]
        C.rgb[y, x] = np.clip(hilo * f if hilo.mean() > 100 else hilo, 0, 255).astype(np.uint8)
    for (x, y, L) in hilachas:                                                     # hebras que cuelgan del canto deshilachado
        C.pieza(C.capsula((x, y), (x + 0.3, y + L), 0.55, 0.4) & solo, plano_color(C, ramp[3]))


def ojo_g(C, ex, ey, d, cara_m, lum=1.0):
    """Ojo hundido y frío: cuenca en sombra, globo, iris gris helado con pupila y brillo, párpado de arriba pesado y con grosor."""
    C.oscurece(C.elipse(ex, ey - 0.4, 3.8, 2.9) & cara_m, 0.78)
    C.oscurece(C.elipse(ex, ey, 3.0, 2.0) & cara_m, 0.8)
    scl = C.elipse(ex, ey + 0.1, 2.7, 1.7)
    C.pieza(scl, C.color(np.clip(C.I_esfera(ex - 0.9, ey - 0.6, 2.8, 1.9, spec=0.3) * lum, 0, 1), tonos(["#d8d6cc", "#b2b0a6", "#88867d", "#5a5852"], 6), dither=0))
    ix, iy = ex - 0.5, ey + 0.3
    di = np.sqrt((C.xx - ix) ** 2 + (C.yy - iy) ** 2) / 1.45
    col = np.zeros((C.h, C.w, 3), np.uint8); col[...] = rgb("#a6c6c0"); col[di > 0.4] = rgb("#6a8c88"); col[di > 0.8] = rgb("#3a5250")
    col = (col * lum).astype(np.uint8)
    C.pieza(C.elipse(ix, iy, 1.45, 1.45) & scl, col)
    C.px([(ix, iy + 0.3)], "#0a0d0e")
    # párpado de arriba: tapa la parte alta del globo, con su pestaña oscura y el pliegue con luz encima
    lid = C.elipse(ex, ey - 1.0, 3.1, 1.6) & (C.yy < ey - 0.1)
    pinta(C, lid, C.color(np.clip(C.I_esfera(ex - 1, ey - 2, 3.2, 1.8, spec=0.2) * 0.8 * lum, 0, 1), PIEL_G))
    pest = lid & ~C.elipse(ex, ey - 1.7, 3.1, 1.6)
    pinta(C, pest, plano_color(C, "#241c1e"))
    C.px([(ix - 0.9, iy - 0.4)], "#ffffff" if lum > 0.9 else "#c8d4d4")         # brillo
    C.trazo([(ex - 2.4, ey + 1.9), (ex + 2.2, ey + 1.9)], PIEL_G[3 if lum > 0.9 else 5], solo=cara_m)   # párpado de abajo
    C.trazo([(ex - 1.8, ey + 2.9), (ex + 1.6, ey + 3.0)], PIEL_G[6], solo=cara_m)       # ojera


def grisaldo():
    C = CompG(128, 176); rnd = random.Random(176)
    SX = 31                                                                        # eje del cayado
    # ================= el cayado: ramas que sostienen los farolillos, palo de madera quemada y gancho en espiral
    rama_i, Pi = _tubo(C, [(SX, 31), (25, 27), (18, 25.5), (11.6, 26), (8.4, 28.5), (8, 32)], 2.4, 1.3, MAD_Q, MAD_Q[7], bulto=0.12)
    rama_d, Pd = _tubo(C, [(SX, 28), (37, 24), (45, 22.5), (52, 24), (55.5, 27.5), (55.5, 31)], 2.4, 1.3, MAD_Q, MAD_Q[7], bulto=0.12)
    clavija_i, Pci = _tubo(C, [(SX, 75), (25, 73), (21, 73.5)], 2.0, 1.3, MAD_Q, MAD_Q[7], n=5)
    clavija_d, Pcd = _tubo(C, [(SX, 113), (37, 111), (41, 111.5)], 2.0, 1.3, MAD_Q, MAD_Q[7], n=5)
    palo, P = _tubo(C, [(SX - 0.5, 172), (SX + 0.6, 140), (SX - 0.6, 100), (SX + 0.4, 60), (SX, 24), (SX + 1, 15), (SX + 5, 9), (SX + 10, 9), (SX + 12, 13), (SX + 10, 17), (SX + 7, 16)],
                    2.8, 1.6, MAD_Q, MAD_Q[7], n=10, bulto=0.1)
    corteza(C, palo, P, 34, rnd, MAD_Q)
    for m_, P_ in ((rama_i, Pi), (rama_d, Pd)): corteza(C, m_, P_, 6, rnd, MAD_Q)
    for y in (46, 132):                                                            # nudos con labio claro
        C.pieza(C.elipse(SX + 0.3, y, 2, 1.4), C.color(C.I_esfera(SX - 0.3, y - 0.5, 2, 1.4, spec=0.2), MAD_Q, dither=0), perfil=MAD_Q[7])
        C.px([(SX + 0.5, y + 0.2)], MAD_Q[7])
    for y0 in (31, 36):                                                            # abrazadera de hierro donde nacen las ramas
        ab = C.elipse(SX, y0, 3.7, 1.5)
        C.pieza(ab, C.color(C.I_cil_h(y0, 1.5, spec=0.7), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    con = C.poly(curva([(SX - 2.7, 162), (SX + 2.7, 162), (SX + 2.2, 171), (SX, 174), (SX - 2.2, 171)], 5))   # contera de hierro
    C.pieza(con, C.color(C.I_cil_v(SX, 2.8, spec=0.6), HIERRO_V, dither=0.15), perfil=HIERRO_V[8])
    # ganchos y cadenas; luego los seis farolillos, cada uno con su caída y su forma
    veta(C, palo, P, 0.3)
    veta(C, rama_i, Pi, 1.7, 2.8); veta(C, rama_d, Pd, 2.9, 2.8)
    for x, y, rx, ry in ((SX - 2.2, 70, 1.8, 1.4), (SX + 2.4, 152, 1.6, 1.3), (14, 25.6, 1.4, 1.6), (48, 22.8, 1.4, 1.6)):   # nudos que asoman de canto
        C.pieza(C.elipse(x, y, rx, ry), C.color(C.I_esfera(x - 0.5, y - 0.5, rx, ry, spec=0.2), MAD_Q, dither=0), perfil=MAD_Q[7])
        C.px([(x + 0.2, y + 0.3)], MAD_Q[7])
    # ganchos y cadenas; luego los seis farolillos, cada uno de su forma, tamaño y caída
    puntos = [((8, 32), 38, 1.0, 0, 1.0, 1.1, -1), ((19, 26.6), 30, 0.98, 1, 0.98, 1.3, -1), ((44, 23.6), 29, 0.98, 2, 1.04, 1.1, 1),
              ((55.5, 31), 40, 1.08, 3, 1.04, 1.02, 1), ((21, 74.6), 80, 1.0, 2, 0.98, 1.18, -1), ((41, 112.6), 118, 0.98, 1, 1.02, 1.1, 1)]
    focos = []; cristales = np.zeros((C.h, C.w), bool)
    for k, ((hx, hy), top, s, tipo, an, al, d) in enumerate(puntos):
        gancho(C, hx, hy + 1, d)
        cadena(C, (hx, hy + 2.6), (hx, top - 1.6))
        vid, foco, col = farolillo(C, hx, top, HADAS[k], s, tipo, an, al)
        cristales |= vid; focos.append((foco, _mezcla(HADAS[k][1], HADAS[k][2], 0.5)))

    # ================= la capa por detrás (forro oscuro) y las botas
    hem = [(45, 166), (48, 172), (52, 169), (56, 173), (60, 170)] + [(100, 170), (105, 173), (109, 169), (113, 172), (116, 166)]
    lado_i = curva([(68, 52), (60, 57), (55, 66), (53, 84), (51, 110), (48, 140)], 6, cerrada=False)
    lado_d = curva([(116, 166), (111, 140), (108, 110), (106, 84), (104, 66), (99, 57), (92, 52)], 6, cerrada=False)
    trasera = C.poly(lado_i + hem + lado_d)
    C.pieza(trasera, C.color(C.I_borde(trasera) * 0.7, FORRO), perfil=FORRO[6])
    for x, d in ((75, -1), (86, 1)):                                               # botas de punta, asomando bajo la túnica
        b = C.poly(curva([(x - 5, 165), (x + 5, 164.6), (x + 6.4, 169.6), (x + 3 + d * 3, 174), (x + d * 9, 174.4), (x + d * 10, 172.2), (x + d * 5, 169.6), (x - 5.4, 170.4)], 6))
        C.pieza(b, C.color(C.I_esfera(x - 2, 167, 10, 6.5, spec=0.5), BOTA, dither=0.2), perfil=BOTA[6])
        C.trazo([(x - 3, 168), (x + 3, 167.4)], BOTA[1], solo=b)
        C.trazo([(x + d * 5, 171), (x + d * 8.6, 171.6)], BOTA[0], solo=b)            # brillo en la puntera
    # ================= túnica de pizarra, con su caída
    tun = C.poly(curva([(73, 54), (87, 54), (90, 90), (94, 130), (97, 166), (91, 168.4), (80, 167), (69, 168.6), (63, 166), (66, 130), (70, 90)], 6))
    C.pieza(tun, tela_g(C, tun, TUNICA, 80, 8, amp=0.6, base=C.I_borde(tun), abre=0.6, semilla=2.0), perfil=TUNICA[7])
    # ================= brazo del cayado: manga larga que sale de debajo de la capa y cae en campana
    manga_i, _ = _tubo(C, [(58, 64), (54, 74), (46, 84), (39, 90)], 5.4, 4.2, TUNICA, TUNICA[7], spec=0.1)
    for pts in [[(52, 72), (55, 78)], [(46, 80), (50, 86)]]:
        C.trazo(pts, TUNICA[7], solo=manga_i); C.trazo([(x - 1, y) for x, y in pts], TUNICA[1], solo=manga_i)
    campana = C.poly(curva([(44, 82), (46, 90), (47, 100), (43, 104), (37, 101), (33, 95), (35, 89), (39, 85)], 6))
    C.pieza(campana, tela_g(C, campana, TUNICA, 40, 6, amp=0.6, base=C.I_borde(campana), semilla=1.0), perfil=TUNICA[7])
    C.pieza(C.elipse(36.6, 92.4, 3.4, 2.4, rot=-0.5) & campana, plano_color(C, TUNICA[7]))   # boca de la manga, en sombra
    # la mano en el cayado: dorso, el palo por delante, dedos largos y huesudos cerrados alrededor
    dorso = C.elipse(36, 95.5, 4.4, 4.8, rot=0.3)
    C.pieza(dorso, C.color(C.I_esfera(35, 94.5, 4.4, 4.8, spec=0.15), PIEL_G), perfil=PIEL_G[8])
    C.trazo([(35, 92), (37, 97)], PIEL_G[4], solo=dorso); C.trazo([(37.5, 92), (39, 96)], PIEL_G[4], solo=dorso)   # tendones
    palo2 = C.capsula((SX + 0.1, 104), (SX - 0.3, 86), 2.7)                       # el palo vuelve a pasar por delante de la palma
    C.pieza(palo2 & ~dorso, C.color(C.I_cil((SX + 0.1, 104), (SX - 0.3, 86), 2.7, spec=0.25), MAD_Q, dither=0.25), perfil=MAD_Q[7])
    # dedos de largo y grosor distintos (el corazón el más largo, el meñique corto y fino), cerrados sobre el palo:
    # nacen en el nudillo, se doblan por delante de la madera y las yemas se meten por detrás. Son una sola pieza
    # (la mano), cada dedo con su cilindro de luz y un pliegue suave contra el de arriba
    dedos_m = np.zeros((C.h, C.w), bool); Idd = np.zeros((C.h, C.w)); cual = np.full((C.h, C.w), -1)
    DED = [(100.6, 35.4, 28.9, 1.25, 1.3), (97.9, 37.0, 28.0, 1.5, 0.9), (94.9, 37.8, 27.3, 1.62, 0.4), (91.8, 37.4, 27.8, 1.52, -0.4)]
    for j, (y, xk, xt, r, cai) in enumerate(DED):                                  # de abajo arriba: el de arriba tapa al de abajo
        P = curva([(xk, y - 0.3), (34.4, y - 0.2), (31.8, y + 0.3), (29.6, y + cai), (xt, y + cai - 0.3)], 5, cerrada=False); N = len(P) - 1
        for k, (p0, p1) in enumerate(zip(P, P[1:])):
            rr = r * (1.1 - 0.25 * k / N); mm = C.capsula(p0, p1, rr)
            Ii = C.I_cil(p0, p1, rr + 0.05, spec=0.15); Idd[mm] = Ii[mm]; cual[mm] = j; dedos_m |= mm
    Idd = np.clip(Idd * 0.85 + 0.12, 0, 1)
    C.pieza(dedos_m, C.color(Idd, PIEL_G, dither=0.08), perfil=PIEL_G[7])
    for j in range(len(DED) - 1):                                                  # pliegue: el borde de abajo de cada dedo sobre el de debajo
        abajo = (cual == j) & np.roll(cual == j + 1, 1, 0)
        C.oscurece(abajo & (C.xx > 29.4) & (C.xx < 37.4 - j * 0.6), 0.72)
    for (y, xk, xt, r, cai), lum in zip(DED, (2, 2, 1, 1)):
        C.px([(xk - 0.6, y - r * 0.7), (xk - 1.4, y - r * 0.7)], PIEL_G[lum])     # luz en el nudillo, más viva arriba
    C.oscurece(dedos_m & (C.xx < 29.4), 0.85)                                       # las yemas, que doblan la esquina del palo
    pulgar = C.capsula((38.6, 92.4), (31.4, 89.8), 1.75, 1.3)                       # el pulgar, por delante, encima del índice
    C.pieza(pulgar, C.color(C.I_cil((38.6, 92.4), (31.4, 89.8), 1.75, spec=0.2), PIEL_G, dither=0.08), perfil=PIEL_G[7])
    C.pieza(C.elipse(31.9, 89.4, 1.2, 0.8, rot=0.35), C.color(C.I_esfera(31.6, 89.1, 1.2, 0.8, spec=0.5), tonos(["#e8dcd0", "#c0b0a4", "#8c7c74"], 4), dither=0), perfil=PIEL_G[6])   # uña
    # ================= brazo que pellizca el aire: la manga ancha ha resbalado hasta el codo y cuelga en campana; sale de debajo de la capa
    X = lambda pts: [(x + 3, y) for x, y in pts]                                   # el brazo entero, algo apartado de la capa
    caida = C.poly(curva(X([(100.4, 106.4), (102.4, 103.8), (107, 102.6), (113.0, 102.8), (117.6, 103.6), (121.2, 108), (122.0, 115.6), (121.2, 122.4),
                            (119.8, 126.6), (117.8, 124.2), (115.8, 128.6), (113.4, 125.4), (111.0, 127.8), (108.6, 124.4), (106.0, 126.4),
                            (103.6, 122), (101.8, 116.6), (100.4, 110)]), 6))
    Ic = np.clip(C.I_esfera(108, 104, 16, 19, spec=0.06) * 0.8 + 0.2, 0, 1)
    C.pieza(caida, tela_g(C, caida, TUNICA, 114, 9, amp=0.7, base=Ic, abre=0.8, semilla=1.9, dither=0.2), perfil=TUNICA[7])
    for (x, y, rx, ry, rot, f) in [(108.8, 116.4, 0.9, 7.5, 0.08, 0.8), (115.6, 118, 1.1, 8.6, -0.04, 0.82), (120.0, 114, 0.8, 6, -0.12, 0.86)]:
        C.oscurece(C.elipse(x, y, rx, ry, rot) & caida, f)                          # hondo de los pliegues, de largos distintos
        C.tinte(C.elipse(x - 1.7, y - 0.6, 0.9, ry * 0.8, rot) & caida, TUNICA[0], 0.3)   # y el lomo con luz a su izquierda
    for (a_, b_) in [((112.6, 127), (112.2, 130.4)), ((118.4, 127.4), (119.0, 130.2))]:   # hebras sueltas del bajo, deshilachado
        C.pieza(C.capsula(a_, b_, 0.75, 0.5), plano_color(C, TUNICA[3]), perfil=TUNICA[7])
    borde_t = C.elipse(113.4, 100.8, 4.8, 1.9, rot=-0.06)                          # el canto de atrás de la boca de la manga, con luz
    C.pieza(borde_t, C.color(C.I_cil_h(100.4, 1.9, spec=0.1) * 0.9 + 0.1, TUNICA, dither=0.1), perfil=TUNICA[7])
    C.pieza(C.elipse(113.6, 101.8, 3.8, 1.3, rot=-0.06), plano_color(C, TUNICA[7]))   # y el hueco oscuro por donde sale el brazo
    # antebrazo flaco y huesudo: un solo cilindro que se estrecha hacia la muñeca, con el bulto del músculo junto al codo
    ante, Pa = _tubo(C, X([(109.6, 104), (110.2, 96), (111.8, 88.4)]), 3.3, 2.4, PIEL_G, PIEL_G[7], spec=0.2, n=5, dither=0.2)
    pinta(C, C.elipse(111.6, 98.4, 1.7, 4.6, rot=0.08) & ante, C.color(C.I_esfera(111.1, 97, 1.9, 4.8, spec=0.15) * 0.9 + 0.08, PIEL_G, dither=0.15))
    C.oscurece(C.elipse(115.6, 95, 1.2, 6, rot=0.12) & ante, 0.86)                  # el lado en sombra, con el hueso marcado
    C.pieza(C.elipse(117.0, 88.6, 1.5, 1.4), C.color(C.I_esfera(116.6, 88.2, 1.5, 1.4, spec=0.3), PIEL_G, dither=0), perfil=PIEL_G[7])   # hueso de la muñeca
    # la manga arrugada por delante: rollos de tela de distinto tamaño que rodean el arranque del brazo
    rollo, Ir = union_I(C, [(107.4, 103.0, 3.2, 2.6), (111.8, 104.0, 3.8, 2.6), (116.6, 102.6, 3.4, 2.5), (120.2, 104.0, 2.4, 2.6)], spec=0.15, mezcla=0.7)
    C.pieza(rollo, C.color(np.clip(Ir * 1.1 + 0.1, 0, 1), TUNICA, dither=0.15), perfil=TUNICA[7])
    for pts in ([(109.4, 103.4), (109.6, 106.2)], [(114.4, 103.6), (114.2, 106.4)], [(118.6, 103.6), (118.8, 106.2)]):   # pliegues entre rollo y rollo
        C.trazo(pts, TUNICA[6], solo=rollo)
    # la mano, de tres cuartos por el lado del pulgar: el puño con los tres dedos de abajo recogidos y el índice y el pulgar
    # en alto, juntos por las yemas, apagando la llama; entre los dos queda un ojal por donde se ve el fondo
    # el puño es una sola masa: el dorso, el arranque del pulgar y los tres dedos doblados (corazón, anular y meñique,
    # cada uno más pequeño) que asoman por la izquierda como bultos redondos, con su pliegue entre uno y otro
    dorso, Id = union_I(C, [(115.8, 83.4, 3.6, 4.4), (118.4, 82.0, 2.3, 3.0), (114.6, 79.8, 2.4, 2.1),
                            (112.2, 79.9, 2.6, 1.8), (112.3, 82.8, 2.4, 1.6), (113.0, 85.5, 2.0, 1.4)], spec=0.2, mezcla=0.6)
    C.pieza(dorso, C.color(np.clip(Id * 1.05, 0, 1), PIEL_G, dither=0.12), perfil=PIEL_G[7])
    for pts in ([(110.2, 81.4), (111.6, 81.2), (112.8, 81.6)], [(110.8, 84.2), (112.0, 84.1), (113.2, 84.4)]):   # pliegues entre los dedos doblados
        C.trazo(pts, PIEL_G[5], solo=dorso)
    C.px([(110.6, 79.0), (111.0, 82.0)], PIEL_G[1])                                # luz en los nudillos de en medio
    # el índice sube del puño, se dobla y baja la yema hasta la del pulgar; el pulgar, más grueso, por delante
    indice, _ = _tubo(C, X([(111.0, 79.4), (109.6, 76.4), (109.9, 73.6), (111.4, 72.0), (112.8, 71.6)]), 1.8, 1.3, PIEL_G, PIEL_G[7], spec=0.25, n=6, dither=0.1)
    C.px([(112.0, 75.2), (112.2, 74.4)], PIEL_G[1])                                # nudillo del índice, con luz
    pulg, _ = _tubo(C, X([(115.4, 84.6), (116.7, 79.6), (116.1, 75.6), (114.8, 72.8), (113.6, 71.8)]), 2.2, 1.4, PIEL_G, PIEL_G[7], spec=0.25, n=6, dither=0.1)
    C.px([(119.4, 76.4)], PIEL_G[6])                                               # pliegue de la articulación del pulgar
    C.pieza(C.elipse(117.8, 72.9, 1.2, 0.9, rot=0.7), C.color(C.I_esfera(117.4, 72.5, 1.2, 0.9, spec=0.6), tonos(["#f0e6dc", "#cdbfb2", "#9a8a80"], 4), dither=0))   # uña del pulgar
    C.px([(116.0, 70.4)], "#e8903c"); C.px([(116.8, 70.4)], "#a04c22")              # la última brasa de la llama, entre las yemas
    # el humo de la llama apagada: se pinta al final, sin tinta (ver CompG)
    C.velo = humo(C)

    # ================= faldones de la capa: tela pesada con pliegues, remiendos y el bajo roto
    pan_i = C.poly(lado_i + hem[:5] + curva([(66, 170), (68, 130), (71, 92), (73, 64), (76, 55)], 6, cerrada=False))
    pan_d = C.poly(curva([(84, 55), (87, 64), (89, 92), (92, 130), (95, 171)], 6, cerrada=False) + hem[5:] + lado_d)
    TELAS = {}
    for pan, xc, sem in ((pan_i, 66, 0.4), (pan_d, 92, 3.1)):
        base = np.clip(C.I_borde(pan) * 0.7 + C.I_cil_v(xc - 6 if xc < 80 else xc + 2, 34) * 0.4, 0, 1)
        C.pieza(pan, tela_g(C, pan, CAPA_G, xc, 12, amp=0.8, base=base, abre=0.55, semilla=sem, dither=0.15), perfil=CAPA_G[9])
        TELAS[xc] = sem
    # canto del faldón: el dobladillo vuelto muestra el grosor de la tela
    for pts, d in (([(75.5, 56), (72.5, 66), (70.5, 92), (67.5, 130), (65.6, 168)], -1), ([(84.6, 56), (87.4, 66), (89.4, 92), (92.4, 130), (94.6, 169)], 1)):
        P_ = curva(pts, 8, cerrada=False)
        C.trazo([(x + d, y) for x, y in P_], CAPA_G[1], solo=pan_i | pan_d)
        C.trazo([(x + 2 * d, y) for x, y in P_], CAPA_G[5], solo=pan_i | pan_d)
    remiendo(C, 59, 131, 5.0, 6.4, 0.12, REMIENDOS[0], pan_i, (66, 12, 0.55, 0.4), hilachas=[(56.4, 137.4, 1.8), (60.2, 138.2, 2.4)], hilo="#3a3129")
    remiendo(C, 61.5, 91, 3.8, 4.2, -0.2, REMIENDOS[1], pan_i, (66, 12, 0.55, 0.4))
    remiendo(C, 99.5, 120, 4.4, 5.6, -0.1, REMIENDOS[2], pan_d, (92, 12, 0.55, 3.1), hilachas=[(102.2, 125.4, 2.0)], hilo="#34352a")
    remiendo(C, 104, 152, 5.8, 4.6, 0.18, REMIENDOS[1], pan_d, (92, 12, 0.55, 3.1), hilachas=[(100.6, 156.2, 1.8), (105.4, 157.4, 2.2)])
    for x, y, L in [(53, 169, 5), (59, 170, 4), (104, 171, 5), (111, 170, 4)]:     # hilachas del bajo, con su sombra
        C.trazo([(x, y), (x + 0.5, y + L * 0.5), (x - 0.5, y + L)], CAPA_G[4]); C.trazo([(x + 1, y), (x + 1.5, y + L * 0.5)], CAPA_G[7])
    # ================= cordón de la túnica y el apagavelas de hierro colgado
    yc = lambda x: 104 + 0.02 * (x - 80) ** 2
    cord = (np.abs(C.yy - yc(C.xx)) <= 1.7) & (C.xx > 68) & (C.xx < 92) & ~pan_i & ~pan_d
    t = np.clip((C.yy - yc(C.xx)) / 1.7, -1, 1)
    C.pieza(cord, C.color(C._I(np.zeros_like(t) - 0.2, t, np.sqrt(1 - t * t), spec=0.3), CUERDA, dither=0.1), perfil=CUERDA[5])
    for x in range(70, 92, 2): C.px([(x, yc(x) - 1), (x + 1, yc(x) + 1)], CUERDA[4])     # trenzado
    for a, b in [((75, 105), (73.6, 119)), ((76.5, 105), (77.4, 117))]:            # cabos del nudo, deshilachados
        _tubo(C, [a, ((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2), b], 1.3, 1.0, CUERDA, CUERDA[5], spec=0.2, n=5, dither=0)
        C.px([(b[0] - 0.6, b[1] + 1.4), (b[0] + 0.7, b[1] + 1.6)], CUERDA[2])
    C.pieza(C.elipse(75.6, 104.6, 2.4, 2), C.color(C.I_esfera(75, 104, 2.4, 2, spec=0.3), CUERDA, dither=0), perfil=CUERDA[5])
    _tubo(C, [(86, 106), (86.6, 113), (86.4, 121)], 0.9, 0.9, HIERRO_V, HIERRO_V[8], spec=0.6, n=4, dither=0)
    C.pieza(C.elipse(86, 105.6, 1.6, 1.4) & ~C.elipse(86, 105.6, 0.6, 0.5), C.color(C.I_esfera(85.6, 105, 1.6, 1.4, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    camp = C.poly(curva([(86.4, 120), (89, 121.5), (90.6, 126), (86.4, 127.4), (82.2, 126), (83.8, 121.5)], 6))
    C.pieza(camp, C.color(C.I_esfera(85, 121.5, 5, 5, spec=0.7, brillo=16), HIERRO_V, dither=0.1), perfil=HIERRO_V[8])
    C.pieza(C.elipse(86.4, 126.6, 3.4, 0.9) & camp, plano_color(C, HIERRO_V[8]))   # la boca del apagavelas, hueca

    # ================= la capucha: pico largo que se dobla hacia atrás; hueco en sombra; cara enjuta
    cap = C.poly(curva([(64, 58), (63, 44), (65, 31), (70, 23), (78, 18.6), (87, 16.4), (95, 12.4), (101, 9), (106, 7.6), (110, 9.6), (111.4, 14.6), (109.6, 17.6), (107.6, 14.4), (103.6, 14.4), (99, 19), (95, 28), (96, 42), (96, 56), (90, 61), (80, 62.5), (70, 61.5)], 6))
    Icap = C.I_borde(cap) * 0.55 + C.I_esfera(76, 30, 26, 30, spec=0.1) * 0.5
    C.pieza(cap, tela(C, cap, CAPA_G, 66, 11, amp=0.45, base=np.clip(Icap, 0, 1)), perfil=CAPA_G[9])
    for pts in [[(86, 21), (92, 18.6), (99, 13)], [(90, 25), (94, 21)], [(104, 10), (108, 11), (109.6, 14)], [(66, 52), (70, 58)], [(92, 52), (88, 58)]]:   # arrugas del pico y del cuello
        C.trazo(pts, CAPA_G[7], solo=cap); C.trazo([(x - 1, y - 1) for x, y in pts], CAPA_G[2], solo=cap)
    hueco = C.elipse(79.5, 41.5, 10.6, 15.6) & cap
    C.pieza(hueco, C.color(C.I_esfera(84, 48, 12, 16) * 0.35, FORRO, dither=0.3))
    # mechones de pelo ceniza que caen por los lados de la cara
    for k in range(8):
        d = -1 if k % 2 == 0 else 1; j = k // 2
        x0 = 79.5 + d * (6.4 + j * 0.7); y0 = 31 + j * 3
        m_, _ = _tubo(C, [(x0, y0), (x0 + d * 1.2, y0 + 8), (x0 + d * 0.6, y0 + 16 + j * 2)], 1.6, 0.9, BARBA, BARBA[6], spec=0.2, n=5, dither=0.15)
    # cabeza: cráneo largo, pómulos altos, mejillas hundidas, mandíbula estrecha
    cara_m, cara_I = union_I(C, [(79.5, 37.4, 8.0, 9.8), (74.4, 42.6, 3.3, 2.4), (84.6, 42.6, 3.3, 2.4), (79.5, 47.5, 6.0, 6), (79.5, 53, 3.4, 2.8)], spec=0.1)
    C.pieza(cara_m, C.color(cara_I, PIEL_G), perfil=PIEL_G[6])
    for x in (74.2, 84.8):                                                         # mejillas hundidas bajo el pómulo
        C.oscurece(C.elipse(x, 47.6, 2.2, 3.2) & cara_m, 0.8)
    C.px([(73.4, 43), (74.4, 42.6)], PIEL_G[1])                                    # luz en el pómulo
    # nariz larga y huesuda, algo ganchuda: puente con luz a la izquierda, ala y sombra a la derecha
    nar = C.capsula((79.6, 38.6), (80.4, 45.6), 1.5, 1.8)
    pinta(C, nar, C.color(np.clip(C.I_cil((79.6, 38.6), (80.4, 45.6), 1.9, spec=0.35) * 0.95 + 0.05, 0, 1), PIEL_G, dither=0.1))
    punta = C.elipse(80.6, 46.6, 2.2, 1.7)
    pinta(C, punta, C.color(C.I_esfera(79.9, 46, 2.2, 1.7, spec=0.4), PIEL_G, dither=0))
    C.trazo([(82, 40), (82.4, 45.4)], PIEL_G[6], solo=cara_m)                      # sombra del lado de la nariz
    C.trazo([(79, 48.4), (82.4, 48.4)], PIEL_G[7], solo=cara_m)                    # sombra bajo la punta
    C.px([(79.2, 47.6), (82.2, 47.8)], PIEL_G[8]); C.px([(78.9, 40), (79.0, 41.6), (79.4, 45.4)], PIEL_G[1])
    # boca fina y torcida, medio tapada por el bigote
    C.trazo([(78.2, 52.6), (79.4, 52), (81, 52.2), (82, 52.8)], "#4a3436", solo=cara_m); C.trazo([(79, 53.4), (81, 53.4)], PIEL_G[2], solo=cara_m)
    # la capucha echa sombra: la frente y las cuencas oscuras, y la mitad derecha de la cara en penumbra
    sh = np.clip((C.yy - 28.5) / 16, 0, 1) ** 0.8
    f = (0.5 + 0.5 * sh) * (1 - 0.24 * np.clip((C.xx - 79.5) / 2.5, 0, 1))
    C.rgb[cara_m] = (C.rgb[cara_m] * f[cara_m][:, None]).astype(np.uint8)
    for ex, d in ((75.6, -1), (83.6, 1)):
        ojo_g(C, ex, 40.4, d, cara_m, 1.0 if d < 0 else 0.8)
    # cejas de ceniza, pobladas y en mechones, alzadas por fuera
    for d in (-1, 1):
        x = 79.5; lum = 1.0 if d < 0 else 0.8
        C.trazo([(x + d * 1.6, 38.2), (x + d * 4.4, 37.4), (x + d * 7, 37.2)], "#1c1618", solo=cara_m)   # sombra bajo la ceja
        for (a, b2, r) in [((x + d * 1.2, 37.4), (x + d * 4.6, 36.2), 1.15), ((x + d * 3.2, 36.6), (x + d * 7.6, 34.6), 1.0), ((x + d * 2.2, 35.8), (x + d * 6.4, 34.0), 0.8)]:
            mm = C.capsula(a, b2, r, r * 0.6)
            pinta(C, mm, C.color(np.clip((C.I_cil(a, b2, r + 0.01, spec=0.3) * 0.5 + 0.55) * lum, 0, 1), BARBA, dither=0.1))
        C.px([(x + d * 8.2, 33.8), (x + d * 7.2, 33.4)], BARBA[1 if d < 0 else 3])      # pelos sueltos del extremo
        C.px([(x + d * 1.4, 36.4)], BARBA[6])                                     # entrecejo fruncido
    # borde de la capucha: un labio grueso de tela que tapa la frente y enmarca la cara
    labio = C.elipse(79.5, 41, 11.8, 16.4) & ~C.elipse(79.5, 43.4, 9.6, 15.6) & cap
    C.pieza(labio, C.color(C.I_esfera(78, 35, 13, 18, spec=0.15), CAPA_G), perfil=CAPA_G[9])
    # barba larga de ceniza que se abre en mechones de puntas desiguales, con hollín pegado
    PUNTAS = [(73.4, 88), (75, 96), (77.2, 101.2), (79.4, 97.4), (81.6, 103), (83.8, 98.6), (85.8, 92.4)]
    borde = [(71.5, 48), (75, 53.5), (80, 55), (85, 53.5), (88.4, 48), (89, 58), (87.6, 72), (86.8, 84)]
    for k in range(len(PUNTAS) - 1, -1, -1):
        borde.append(PUNTAS[k])
        if k: borde.append(((PUNTAS[k][0] + PUNTAS[k - 1][0]) / 2, min(PUNTAS[k][1], PUNTAS[k - 1][1]) - 4.5))
    borde += [(72.4, 76), (70.4, 58)]
    bar = C.poly(curva(borde, 5))
    Ib = np.clip(C.I_borde(bar, spec=0.1) * 0.5 + C.I_esfera(75, 62, 15, 34, spec=0.1) * 0.55, 0, 1)
    C.pieza(bar, C.color(Ib, BARBA), perfil=BARBA[8])
    for k in range(40):
        xt = 71 + 18 * k / 39 + rnd.uniform(-0.5, 0.5)
        yt = 49 + abs(xt - 80) * 0.25 + rnd.uniform(0, 4)
        tx, ty = min(PUNTAS, key=lambda p: abs(p[0] - (80 + (xt - 80) * 0.75)))
        xb = tx + rnd.uniform(-0.6, 0.6); yb = ty - rnd.uniform(0, 9)
        w1, w2 = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        Pb = curva([(xt, yt), (xt + (xb - xt) * 0.3 + w1, yt + (yb - yt) * 0.33), (xt + (xb - xt) * 0.66 + w2, yt + (yb - yt) * 0.66), (xb, yb)], 5, cerrada=False)
        r = rnd.uniform(0.9, 1.4)
        for a_, b_ in zip(Pb, Pb[1:]):
            mm = C.capsula(a_, b_, r) & bar
            pinta(C, mm, C.color(np.clip(C.I_cil(a_, b_, r + 0.01, spec=0.3) * 0.5 + Ib * 0.6, 0, 1), BARBA, dither=0.15))
    for k in range(len(PUNTAS) - 1):                                               # surcos entre mechones hasta la raíz de cada punta
        (x1, y1), (x2, y2) = PUNTAS[k], PUNTAS[k + 1]
        xm, ym = (x1 + x2) / 2, min(y1, y2) - 4.5
        C.trazo([(xm, ym), (xm + (80 - xm) * 0.12, ym - 9), (xm + (80 - xm) * 0.3, ym - 20)], BARBA[7], solo=bar)
        C.trazo([(xm - 1, ym - 1), (xm - 1 + (80 - xm) * 0.12, ym - 9)], BARBA[2], solo=bar)
    for k in range(7):                                                             # mechones tiznados de hollín
        x = 73.5 + k * 2.1 + rnd.uniform(-0.5, 0.5); y = 60 + rnd.uniform(0, 18); L = rnd.uniform(6, 12)
        mm = C.capsula((x, y), (x + rnd.uniform(-0.8, 0.8), y + L), 0.9, 0.6) & bar
        C.tinte(mm, TIZNE, 0.45)
    for k in range(5):                                                             # hebras claras donde da la luz
        x = 73 + k * 1.5; y = 54 + rnd.uniform(0, 6)
        C.trazo([(x, y), (x + 0.4, y + rnd.uniform(4, 8))], BARBA[1], solo=bar)
    # bigote caído que tapa las comisuras y se mete en la barba
    for d in (-1, 1):
        _tubo(C, [(80 + d * 0.4, 49.2), (80 + d * 3.4, 50.6), (80 + d * 5.4, 54), (80 + d * 6, 58)], 1.7, 0.9, BARBA, BARBA[6], spec=0.25, n=5, dither=0.1)
    resplandor(C, focos, cristales, r=21.0, f=0.85, canto=1.2)
    return C


GUIONES = {"RAPTOR": grisaldo}
