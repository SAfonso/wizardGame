# Grisaldo el Apagaluces (RAPTOR), el que encerró a las seis hadas en sus farolillos. Lienzo de 128x176.
# Hechicero alto y flaco: capucha de pico caído (el mago lleva sombrero de ala ancha), capa gris ceniza
# remendada, barba como ceniza. De su cayado de madera quemada cuelgan seis farolillos apagados con un
# hada presa en cada uno. Con la otra mano pellizca el aire, como quien apaga una vela: le sale un hilo de humo.
# Colores fríos y apagados, para que no se confunda con el mago (gris lavanda, madera cálida, gema azul).
import math, random
import numpy as np
from arte import rgb, BAYER
from hd import tonos
from hd2 import Comp, union_I
from villanos_hd import curva, ojo, tela, mechon, plano_color

CAPA_G = tonos(["#b6bab2", "#8e948e", "#6c7270", "#505656", "#383e40", "#24292c", "#14171a"], 10)   # gris ceniza, tirando a verde frío
FORRO = tonos(["#4a5052", "#363b3e", "#25292c", "#17191c", "#0d0e10"], 7)
TUNICA = tonos(["#646878", "#474b5a", "#31343f", "#20222b", "#121319"], 8)
PIEL_G = tonos(["#e6ded2", "#c4b8aa", "#9a8e84", "#6e625e", "#483e3e", "#2c2426"], 9)     # piel pálida y cetrina
BARBA = tonos(["#f2f0ea", "#d0cec8", "#a8a6a0", "#807e7a", "#5a5854", "#3a3836"], 8)       # ceniza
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
    a, b = np.array(rgb(a), float), np.array(rgb(b), float)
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


def farolillo(C, cx, top, hada, s=1.0, tipo=0, rnd=None):
    """Farolillo de hierro y cristal ahumado: argolla, sombrerete, cristal con el hada presa y su luz tenue, base."""
    w = 4.4 * s; hc = 4.2 * s; hv = 10 * s
    y0 = top + 2.2; yv = y0 + hc; yb = yv + hv
    # argolla de colgar
    arg = C.elipse(cx, top + 0.4, 2.0, 1.9) & ~C.elipse(cx, top + 0.4, 0.9, 0.8)
    C.pieza(arg, C.color(C.I_esfera(cx - 0.5, top, 2.2, 2.1, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    # cristal: fondo ahumado, el resplandor del hada y la propia hada, que se pinta dentro sin perfil
    vid = C.poly(curva([(cx - w + 0.4, yv - 0.5), (cx, yv - 1), (cx + w - 0.4, yv - 0.5), (cx + w + 0.5, yv + hv * 0.5),
                        (cx + w - 0.4, yb + 0.5), (cx, yb + 0.8), (cx - w + 0.4, yb + 0.5), (cx - w - 0.5, yv + hv * 0.5)], 6))
    hx, hy = cx + 0.3, yv + hv * 0.52
    d = np.sqrt(((C.xx - hx) / (w * 1.1)) ** 2 + ((C.yy - hy) / (hv * 0.55)) ** 2)
    glow = np.clip(1 - d, 0, 1) ** 1.6 * 0.5 + (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] - 0.5) * 0.12
    base = np.array(rgb("#15171d"), float); luz = np.array(rgb(hada[2]), float)
    col = (base * (1 - glow[..., None]) + luz * glow[..., None])
    col = np.clip(col, 0, 255).astype(np.uint8)
    C.pieza(vid, col)
    hollin = vid & (C.yy < yv + 2.2) & (BAYER[C.yy.astype(int) % 4, C.xx.astype(int) % 4] < 0.75)
    C.rgb[hollin] = rgb("#0e0f13")                                                # hollín en lo alto del cristal: está apagado
    # el hada, píxel a píxel (es diminuta): cabeza de luz, alas levantadas a los lados, vestido de campana
    FIG = ["WW.H.WW",
           "WW.H.WW",
           ".w.B.w.",
           "..BBB..",
           "..DdD..",
           ".DDddD.",
           ".DDddD."]
    tono = {"W": (hada[0], 0.62), "w": (hada[1], 0.5), "H": (hada[0], 0.97), "B": (hada[1], 0.85), "D": (hada[1], 0.78), "d": (hada[2], 0.8)}
    x0, y0_ = int(round(hx)) - 3, int(round(hy)) - 4
    for fy, fila in enumerate(FIG):
        for fx, c in enumerate(fila):
            X, Y = x0 + fx, y0_ + fy
            if c != "." and vid[Y, X]:
                col, f = tono[c]
                if c == "D" and fx < 3: col, f = hada[0], 0.7                     # la luz le da por la izquierda
                C.rgb[Y, X] = _mezcla("#15171d", col, f)
    # reflejo del cristal arriba a la izquierda (luz de fuera, fría)
    C.px([(cx - w + 1.4, yv + 2), (cx - w + 1.4, yv + 3), (cx - w + 2.4, yv + 1.5)], "#8a92a4")
    # montantes de las esquinas: cilindros de hierro, y una costilla en medio del cristal de atrás
    for dx in (-w, w):
        _tubo(C, [(cx + dx * 1.02, yv - 0.6), (cx + dx * 1.12, yv + hv * 0.5), (cx + dx * 1.02, yb + 0.4)], 1.05, 1.05, HIERRO_V, HIERRO_V[8], spec=0.6, n=4, dither=0)
    # sombrerete: cúpula o pico, con canto saliente y el pomo
    if tipo == 0:
        som = C.poly(curva([(cx - w - 1.6, yv + 0.4), (cx - w + 0.2, y0 + 1.2), (cx, y0 - 0.4), (cx + w - 0.2, y0 + 1.2), (cx + w + 1.6, yv + 0.4), (cx, yv + 1.2)], 6))
    else:
        som = C.poly(curva([(cx - w - 1.6, yv + 0.4), (cx - w * 0.5, y0 + 1.4), (cx, y0 - 1.2), (cx + w * 0.5, y0 + 1.4), (cx + w + 1.6, yv + 0.4), (cx, yv + 1.2)], 6))
    C.pieza(som, C.color(C.I_esfera(cx - 1.5, y0 + 1, w + 3, hc + 1.5, spec=0.55, brillo=16), HIERRO_V, dither=0.2), perfil=HIERRO_V[8])
    C.trazo([(cx - w - 0.8, yv + 0.2), (cx + w + 0.8, yv + 0.2)], HIERRO_V[6], solo=som)        # canto en sombra
    C.oscurece(som & (C.yy < y0 + 1.6), 0.8)                                               # hollín de la chimenea
    # base: aro con grosor y una gota de remate
    bas = C.elipse(cx, yb + 1.2, w + 1.4, 1.7)
    C.pieza(bas, C.color(C.I_cil_h(yb + 1.2, 1.7, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    rem = C.elipse(cx, yb + 3.4, 1.3, 1.2)
    C.pieza(rem, C.color(C.I_esfera(cx - 0.4, yb + 3, 1.3, 1.2, spec=0.6), HIERRO_V, dither=0), perfil=HIERRO_V[8])
    return yb + 4.6


def pinta(C, m, col):
    """Pinta dentro de lo ya puesto sin crear pieza (sin perfil ni sombra de contacto): mechones, vetas."""
    m = m & (C.dueno >= 0)
    C.rgb[m] = col[m] if col.ndim == 3 else col


def tela_g(C, m, ramp, xc, periodo, amp=0.6, base=None, abre=0.5, semilla=0.0, spec=0.06, dither=0.3):
    """Tela que cuelga: pliegues de anchura irregular que se abren en abanico hacia abajo y se marcan más abajo."""
    ys = C.yy[m]; y0, y1 = (ys.min(), ys.max()) if ys.size else (0, 1)
    t = np.clip((C.yy - y0) / max(1, y1 - y0), 0, 1)
    u = (C.xx - xc) / (1 - abre + abre * t)
    ang = 2 * math.pi * u / periodo + 1.2 * np.sin(u * 0.21 + semilla) + 0.5 * np.sin(C.yy * 0.045 + semilla * 2)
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


def remiendo(C, cx, cy, w, h, ang, ramp, rnd, solo, xc, periodo, semilla=0.0):
    """Remiendo cosido: un trozo de otra tela, de bordes desiguales, que sigue los pliegues de la capa,
    con el canto algo levantado y un pespunte que lo recorre por dentro."""
    ca, sa = math.cos(ang), math.sin(ang)
    esq = [(-w, -h), (0, -h), (w, -h), (w, 0), (w, h), (0, h), (-w, h), (-w, 0)]
    pts = []
    for k, (x, y) in enumerate(esq):
        j = 0.9 if k % 2 == 0 else 0.6
        x += rnd.uniform(-j, j); y += rnd.uniform(-j, j)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    pm = C.poly(curva(pts, 4)) & solo
    base = np.clip(C.I_borde(pm, R=2.2, spec=0.05) * 0.8 + 0.1, 0, 1)
    C.pieza(pm, tela_g(C, pm, ramp, xc, periodo, amp=0.55, base=base, semilla=semilla), perfil=ramp[-1])
    P = curva([(cx + (x - cx) * 0.72, cy + (y - cy) * 0.72) for x, y in pts], 6)
    for k in range(0, len(P) - 1):                                                 # pespunte: puntada, hueco, puntada
        if (k // 2) % 2 == 0: C.trazo([P[k], P[k + 1]], HILO, solo=pm)


def ojo_g(C, ex, ey, d, cara_m):
    """Ojo hundido y frío: cuenca en sombra, globo apagado, iris gris helado, pupila, brillo y párpado pesado."""
    C.oscurece(C.elipse(ex, ey - 0.3, 3.8, 2.8) & cara_m, 0.8)
    C.oscurece(C.elipse(ex, ey, 2.9, 1.9) & cara_m, 0.82)
    scl = C.elipse(ex, ey, 2.4, 1.3)
    C.pieza(scl, C.color(C.I_esfera(ex - 0.8, ey - 0.5, 2.6, 1.6, spec=0.3), tonos(["#dedcd4", "#b6b4ac", "#8a887f", "#5c5a54"], 6), dither=0))
    ix, iy = ex - d * 0.35, ey + 0.15
    di = np.sqrt((C.xx - ix) ** 2 + (C.yy - iy) ** 2) / 1.25
    col = np.zeros((C.h, C.w, 3), np.uint8); col[...] = rgb("#bcd2ce"); col[di > 0.45] = rgb("#86a29e"); col[di > 0.8] = rgb("#4e6866")
    C.pieza(C.elipse(ix, iy, 1.25, 1.25) & scl, col)
    C.px([(ix, iy + 0.2)], "#0c1012")
    C.px([(ix - 0.9, iy - 0.6)], "#ffffff")
    lid = C.poly(curva([(ex - 3, ey + 0.2), (ex - 1.2, ey - 1.9), (ex + 1.4, ey - 1.8), (ex + 3, ey - 0.1), (ex + 1.4, ey - 0.7), (ex - 1.2, ey - 0.8)], 5))
    pinta(C, lid, C.color(C.I_borde(lid, spec=0.2) * 0.75, PIEL_G))
    C.trazo([(ex - 1.6, ey - 2.2), (ex + 1.4, ey - 2.1)], PIEL_G[6], solo=cara_m)      # pliegue del párpado
    C.trazo([(ex - 1.8, ey + 1.5), (ex + 1.8, ey + 1.5)], PIEL_G[3], solo=cara_m)       # párpado de abajo
    C.trazo([(ex - 1.6, ey + 2.6), (ex + 1.4, ey + 2.8)], PIEL_G[5], solo=cara_m)       # ojera


def grisaldo():
    C = Comp(128, 176); rnd = random.Random(176)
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
    puntos = [((8, 32), 38, 1.0, 0, -1), ((19, 26.6), 31, 0.92, 1, -1), ((44, 23.6), 30, 0.96, 1, 1),
              ((55.5, 31), 39, 1.04, 0, 1), ((21, 74.6), 80, 0.98, 0, -1), ((41, 112.6), 118, 0.94, 1, 1)]
    for k, ((hx, hy), top, s, tipo, d) in enumerate(puntos):
        gancho(C, hx, hy + 1, d)
        cadena(C, (hx, hy + 2.6), (hx, top - 1.6))
        farolillo(C, hx, top, HADAS[k], s, tipo, rnd)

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
    for k, y in enumerate((92, 94.6, 97.2, 99.6)):
        a, b = (36.5 - k * 0.3, y - 0.6), (27.6, y + 0.4)
        C.pieza(C.capsula(a, b, 1.35, 1.2), C.color(C.I_cil(a, b, 1.35, spec=0.2), PIEL_G, dither=0.1), perfil=PIEL_G[8])
        C.px([(28.4, round(y)), (29, round(y) - 1)], PIEL_G[0])                    # nudillo con luz
        C.px([(27.8, round(y) + 1)], PIEL_G[5])
    pulgar = C.capsula((38, 92), (31, 89.4), 1.6, 1.3)
    C.pieza(pulgar, C.color(C.I_cil((38, 92), (31, 89.4), 1.6, spec=0.2), PIEL_G, dither=0.1), perfil=PIEL_G[8])
    C.px([(31.2, 89), (32, 88.6)], "#d8ccc0")                                      # uña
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
    remiendo(C, 59, 131, 5.0, 6.4, 0.12, REMIENDOS[0], rnd, pan_i, 66, 10, 0.4)
    remiendo(C, 61.5, 91, 3.6, 4.0, -0.2, REMIENDOS[1], rnd, pan_i, 66, 10, 0.4)
    remiendo(C, 100.5, 112, 4.2, 5.4, -0.1, REMIENDOS[2], rnd, pan_d, 92, 10, 3.1)
    remiendo(C, 104, 152, 5.6, 4.4, 0.18, REMIENDOS[1], rnd, pan_d, 92, 10, 3.1)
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

    # ================= brazo que pellizca el aire: la manga ha resbalado hasta el codo y deja el antebrazo desnudo
    caida = C.poly(curva([(101, 104), (106, 101), (112, 104), (116, 112), (116, 121), (112, 126), (107, 122), (103, 114)], 6))
    C.pieza(caida, tela_g(C, caida, TUNICA, 108, 5, amp=0.6, base=C.I_borde(caida), semilla=0.7), perfil=TUNICA[7])
    C.trazo([(107, 122), (110, 124.6), (112.6, 125)], TUNICA[1], solo=caida)       # canto del bajo de la manga
    boca = C.elipse(107.6, 103.6, 5.4, 2.6, rot=-0.15)                             # la boca de la manga, arrugada alrededor del codo
    C.pieza(boca, C.color(C.I_esfera(106, 102.6, 5.6, 2.8, spec=0.1), TUNICA), perfil=TUNICA[7])
    C.pieza(C.elipse(108, 103.4, 3.4, 1.3, rot=-0.15) & boca, plano_color(C, TUNICA[7]))
    ante, _ = _tubo(C, [(107.8, 104), (108.2, 95), (109.6, 86)], 2.9, 2.2, PIEL_G, PIEL_G[6], spec=0.15, n=4)   # antebrazo flaco que sale de la manga
    C.trazo([(109.2, 100), (109.6, 89)], PIEL_G[4], solo=ante); C.trazo([(107, 101), (107.8, 91)], PIEL_G[1], solo=ante)   # tendón y luz del hueso
    C.pieza(C.elipse(110.6, 87.6, 1.4, 1.3), C.color(C.I_esfera(110.2, 87.2, 1.4, 1.3, spec=0.3), PIEL_G, dither=0), perfil=PIEL_G[6])   # hueso de la muñeca
    # mano vista por el dorso: pulgar e índice juntos arriba, los otros tres dedos recogidos
    pulg, _ = _tubo(C, [(113.6, 81), (114.2, 76.4), (112.6, 71.6), (110.2, 69.2)], 1.8, 1.3, PIEL_G, PIEL_G[6], spec=0.2, n=5, dither=0.1)
    dorso_d = C.elipse(110, 80.2, 4.6, 5.2, rot=-0.1)
    C.pieza(dorso_d, C.color(C.I_esfera(108.8, 79, 4.6, 5.2, spec=0.15), PIEL_G), perfil=PIEL_G[6])
    for x0 in (109, 111.2):
        C.trazo([(x0, 77.6), (x0 - 0.5, 83)], PIEL_G[4], solo=dorso_d)            # tendones
    for (x, y, r) in [(109.6, 75.6, 1.55), (112, 76.0, 1.5), (114, 77.4, 1.3)]:     # dedos recogidos: nudillos
        a, b = (x, y + 2.4), (x + 0.1, y)
        C.pieza(C.capsula(a, b, r, r), C.color(C.I_cil(a, b, r, spec=0.25), PIEL_G, dither=0.1), perfil=PIEL_G[6])
        C.px([(x - 0.5, y - 0.4)], PIEL_G[1])
    indice, _ = _tubo(C, [(107, 78.4), (106.2, 73.4), (106.6, 69.6), (109, 68.4)], 1.7, 1.25, PIEL_G, PIEL_G[6], spec=0.2, n=5, dither=0.1)
    C.px([(105.6, 74)], PIEL_G[1]); C.px([(106, 73)], PIEL_G[1])                    # nudillo del índice
    C.px([(109.6, 67.8)], "#c87a3a"); C.px([(110.4, 67.8)], "#7a3e22")              # la última brasa de la luz apagada
    # el hilo de humo: una cinta que sube ondulando y se adelgaza
    humo = np.zeros((C.h, C.w), bool); I = np.zeros((C.h, C.w))
    Ph = curva([(109.8, 66.4), (108.4, 62), (110.4, 57), (112.8, 52.6), (111.2, 48), (108.6, 44.6), (109.4, 40.6)], 8, cerrada=False)
    for k, (a, b) in enumerate(zip(Ph, Ph[1:])):
        r = 1.7 - 1.0 * k / len(Ph)
        mm = C.capsula(a, b, r); Ii = C.I_cil(a, b, r + 0.01, spec=0.1); nuevo = mm & ~humo; I[nuevo] = Ii[nuevo]; humo |= mm
    HUMO = tonos(["#d6d8dc", "#a8acb4", "#80848e", "#5c606a"], 6)
    C.pieza(humo, C.color(np.clip(I * 0.85 + np.clip((C.yy - 40) / 60, 0, 0.25), 0, 1), HUMO, dither=0.4), perfil=HUMO[5])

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
    cara_m, cara_I = union_I(C, [(79.5, 37, 7.6, 9.6), (74.6, 42.6, 3.2, 2.4), (84.4, 42.6, 3.2, 2.4), (79.5, 47.5, 5.8, 6), (79.5, 53, 3.4, 2.8)], spec=0.1)
    C.pieza(cara_m, C.color(cara_I, PIEL_G), perfil=PIEL_G[6])
    for x in (74.2, 84.8):                                                         # mejillas hundidas bajo el pómulo
        C.oscurece(C.elipse(x, 47.6, 2.2, 3.2) & cara_m, 0.8)
    C.px([(73.6, 42), (74.6, 41.6)], PIEL_G[1])                                    # luz en el pómulo
    C.trazo([(76, 31.5), (79.5, 30.8), (83, 31.5)], PIEL_G[5], solo=cara_m)        # arrugas de la frente
    C.trazo([(76.6, 32.6), (82.4, 32.4)], PIEL_G[2], solo=cara_m)
    for ex, d in ((75.6, -1), (83.4, 1)):
        ojo_g(C, ex, 40, d, cara_m)
    for d in (-1, 1):                                                              # cejas de ceniza, pobladas, en cuña hacia la nariz
        x = 79.5
        C.trazo([(x + d * 1.6, 39), (x + d * 4.4, 37.8), (x + d * 7, 37.2)], PIEL_G[7], solo=cara_m)   # sombra bajo la ceja
        for k, (a, b, r) in enumerate([((x + d * 1.4, 37.6), (x + d * 7.4, 35.4), 1.25), ((x + d * 2.4, 36.4), (x + d * 6.6, 34.8), 0.9)]):
            mm = C.capsula(a, b, r, r * 0.7)
            pinta(C, mm, C.color(np.clip(C.I_cil(a, b, r + 0.01, spec=0.3) * 0.8 + 0.15, 0, 1), BARBA, dither=0.1))
        C.px([(x + d * 7.8, 36.4)], BARBA[2])                                     # pelo suelto del extremo
    # nariz larga y huesuda, algo ganchuda
    nar = C.capsula((79.7, 38.4), (80.5, 45.6), 1.4, 1.7)
    pinta(C, nar, C.color(np.clip(C.I_cil((79.7, 38.4), (80.5, 45.6), 1.8, spec=0.35) * 0.9 + 0.05, 0, 1), PIEL_G, dither=0.1))
    punta = C.elipse(80.6, 46.8, 2.1, 1.6)
    pinta(C, punta, C.color(C.I_esfera(80, 46.2, 2.1, 1.6, spec=0.4), PIEL_G, dither=0))
    C.trazo([(81.8, 40), (82.2, 45)], PIEL_G[6], solo=cara_m)                      # sombra del lado de la nariz
    C.trazo([(79.2, 48.4), (82.2, 48.4)], PIEL_G[7], solo=cara_m)                  # sombra bajo la punta
    C.px([(79.4, 47.8), (81.8, 47.8)], PIEL_G[8]); C.px([(78.9, 39.6), (79.0, 41)], PIEL_G[1])
    # sombra de la capucha sobre la frente
    C.oscurece(cara_m & (C.yy < 34), 0.8); C.oscurece(cara_m & (C.yy < 31.5), 0.85)
    # boca fina
    C.trazo([(78.6, 51.8), (81.2, 51.8)], "#5a4444"); C.trazo([(78.6, 52.8), (81.2, 52.8)], PIEL_G[2])
    # borde de la capucha: un labio grueso de tela que tapa la frente y enmarca la cara
    labio = C.elipse(79.5, 41, 11.8, 16.4) & ~C.elipse(79.5, 43.4, 9.6, 15.6) & cap
    C.pieza(labio, C.color(C.I_esfera(78, 35, 13, 18, spec=0.15), CAPA_G), perfil=CAPA_G[9])
    # barba larga de ceniza que acaba en dos puntas: masa clara y mechones pintados dentro, sin juntas
    bar = C.poly(curva([(71.5, 48), (75, 53.5), (80, 55), (85, 53.5), (88.4, 48), (89, 58), (87, 72), (85, 86), (83, 96), (81.6, 102), (79.6, 94), (77.6, 100.6), (75.6, 94), (74, 84), (72, 70), (70.4, 58)], 6))
    Ib = np.clip(C.I_borde(bar, spec=0.1) * 0.5 + C.I_esfera(76, 62, 15, 34, spec=0.1) * 0.6, 0, 1)
    C.pieza(bar, C.color(Ib, BARBA), perfil=BARBA[7])
    for k in range(34):
        xt = 71 + 18 * k / 33 + rnd.uniform(-0.5, 0.5)
        yt = 49 + abs(xt - 80) * 0.25 + rnd.uniform(0, 4)
        tip = 77.6 if (xt < 79.6) else 81.6
        xb = tip + (xt - 80) * 0.25; yb = (100 if tip < 80 else 101.5) - rnd.uniform(0, 12)
        w1, w2 = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        Pb = curva([(xt, yt), (xt + (xb - xt) * 0.3 + w1, yt + (yb - yt) * 0.33), (xt + (xb - xt) * 0.66 + w2, yt + (yb - yt) * 0.66), (xb, yb)], 5, cerrada=False)
        r = rnd.uniform(0.9, 1.4)
        for a, b in zip(Pb, Pb[1:]):
            mm = C.capsula(a, b, r) & bar
            pinta(C, mm, C.color(np.clip(C.I_cil(a, b, r + 0.01, spec=0.3) * 0.5 + Ib * 0.6, 0, 1), BARBA, dither=0.15))
    for k in range(8):                                                             # hebras oscuras de ceniza entre los mechones
        x = 73.5 + k * 1.8 + rnd.uniform(-0.5, 0.5); y = 57 + rnd.uniform(0, 16)
        C.trazo([(x, y), (x + rnd.uniform(-0.8, 0.8), y + rnd.uniform(5, 11))], BARBA[5], solo=bar)
    for k in range(5):                                                             # hebras claras donde da la luz
        x = 73 + k * 1.5; y = 54 + rnd.uniform(0, 6)
        C.trazo([(x, y), (x + 0.4, y + rnd.uniform(4, 8))], BARBA[0], solo=bar)
    # bigote caído que tapa las comisuras y se mete en la barba
    for d in (-1, 1):
        _tubo(C, [(80 + d * 0.4, 49.2), (80 + d * 3.4, 50.6), (80 + d * 5.4, 54), (80 + d * 6, 58)], 1.7, 0.9, BARBA, BARBA[6], spec=0.25, n=5, dither=0.1)
    return C


GUIONES = {"RAPTOR": grisaldo}
