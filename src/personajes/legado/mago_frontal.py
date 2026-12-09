# Mago base en el estilo de los efectos de Sprite Fusion / pixelfx:
# tinta morada casi negra, luz desde arriba a la izquierda, 3-4 tonos planos por material,
# rampas con sombras que tiran a frío. Lienzo 32x48, pies abajo, mirando a la derecha.
import json, os
from PIL import Image

W, H = 32, 48
INK = "#17121f"

# rampas (claro -> oscuro), sacadas de las paletas PAL de pixelfx
R = {
    "tunica":   ["#b6b6c4", "#8a8a9a", "#666676", "#4a4a58"],
    "sombrero": ["#b6b6c4", "#8a8a9a", "#666676", "#4a4a58"],
    "banda":    ["#5c5c6b", "#42424f", "#2c2c38", "#2c2c38"],
    "capa":     ["#6e6e80", "#525264", "#3a3a4a", "#26263a"],
    "piel":     ["#f3c49d", "#e0a982", "#c98b6c", "#a3564a"],
    "barba":    ["#fffaf0", "#e4dcc8", "#b8ad96", "#8a806c"],
    "madera":   ["#d8a464", "#b47c40", "#8e5c2c", "#6a421e"],
    "cuerda":   ["#dcc8a2", "#b89f78", "#927a58", "#6e5a40"],
    "zapato":   ["#6a4030", "#4f2e22", "#3a2018", "#2a1610"],
}

def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def spans_mask(spans):
    """spans: {y: [(x0,x1), ...]} -> set de pixeles"""
    m = set()
    for y, ss in spans.items():
        for x0, x1 in ss:
            for x in range(x0, x1 + 1):
                m.add((x, y))
    return m

def shade_cyl(mask, ramp, cuts=(0.22, 0.55, 0.82), top_lit=0):
    """Sombreado de cilindro con la luz a la izquierda: tono segun la posicion en la fila."""
    rows = {}
    for x, y in mask:
        rows.setdefault(y, []).append(x)
    col = {}
    for (x, y) in mask:
        xs = rows[y]
        l, r = min(xs), max(xs)
        u = 0.5 if r == l else (x - l) / (r - l)
        t = 0 if u < cuts[0] else 1 if u < cuts[1] else 2 if u < cuts[2] else 3
        col[(x, y)] = ramp[t]
    return col

def outline(mask):
    o = set()
    for (x, y) in mask:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if p not in mask and 0 <= p[0] < W and 0 <= p[1] < H:
                o.add(p)
    return o

def layer_img(colors, ink=True, skip_ink=()):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mask = set(colors)
    if ink:
        for p in outline(mask):
            if p not in skip_ink:
                im.putpixel(p, hx(INK))
    for p, c in colors.items():
        im.putpixel(p, hx(c))
    return im

# ---------------------------------------------------------------- capa (detras)
capa_sp = {}
for y in range(19, 46):
    t = (y - 19) / 26
    capa_sp[y] = [(round(12 - 3 * t), 17)]
capa_m = spans_mask(capa_sp)
capa = shade_cyl(capa_m, R["capa"], cuts=(0.2, 0.45, 0.75))

# ---------------------------------------------------------------- cuerpo: cabeza y pies (cara en sombra bajo el ala)
cab_m = spans_mask({y: [(13, 18)] for y in range(12, 19)})
cuerpo = {}
for (x, y) in cab_m:
    if x <= 14:
        cuerpo[(x, y)] = R["barba"][2] if x == 13 else R["barba"][1]   # pelo por detras
    elif y <= 13:
        cuerpo[(x, y)] = R["piel"][3]                                   # sombra del ala
    else:
        cuerpo[(x, y)] = R["piel"][1] if x < 17 else R["piel"][2]
cuerpo[(17, 14)] = R["piel"][3]                                         # cuenca del ojo, sin dibujar ojo
for x in range(13, 16): cuerpo[(x, 46)] = R["zapato"][2]
for x in range(17, 21): cuerpo[(x, 46)] = R["zapato"][1]

# ---------------------------------------------------------------- tunica
tun_sp = {}
for y in range(19, 46):
    t = (y - 19) / 26
    tun_sp[y] = [(round(13 - 2 * t), round(19 + 2 * t))]
tun_sp[19] = [(14, 18)]
tun_m = spans_mask(tun_sp)
tunica = shade_cyl(tun_m, R["tunica"], cuts=(0.18, 0.5, 0.8))
for y in range(31, 46):
    tunica[(16, y)] = R["tunica"][2]                                    # un pliegue
for (x, y) in list(tunica):
    if y == 45: tunica[(x, y)] = R["tunica"][2] if x < 16 else R["tunica"][3]
    if y == 29: tunica[(x, y)] = R["cuerda"][1] if x < 16 else R["cuerda"][2]
# brazo cercano: manga recta que baja hasta el baston
for y in range(20, 29):
    tunica[(21, y)] = R["tunica"][1]
    tunica[(22, y)] = R["tunica"][2] if y > 21 else R["tunica"][1]
    tunica[(20, y)] = R["tunica"][3] if y > 21 else R["tunica"][2]   # costura entre brazo y cuerpo
for x in (21, 22): tunica[(x, 28)] = R["tunica"][3]      # boca de la manga

# ---------------------------------------------------------------- barba
bar_sp = {16: [(16, 18)], 17: [(15, 18)], 18: [(15, 19)], 19: [(15, 19)], 20: [(15, 19)],
          21: [(16, 18)], 22: [(16, 18)], 23: [(16, 17)], 24: [(17, 17)]}
barba = shade_cyl(spans_mask(bar_sp), R["barba"], cuts=(0.35, 0.7, 0.95))

# ---------------------------------------------------------------- sombrero: cono recto, apenas inclinado
som = {}
for x in range(9, 23): som[(x, 11)] = R["sombrero"][1] if x > 12 else R["sombrero"][0]
cono = {10: (12, 19), 9: (12, 19), 8: (13, 18), 7: (13, 18), 6: (13, 17), 5: (14, 17),
        4: (14, 16), 3: (14, 16), 2: (14, 15), 1: (14, 14)}
som.update(shade_cyl(spans_mask({y: [s] for y, s in cono.items()}), R["sombrero"], cuts=(0.3, 0.6, 0.85)))
for x in range(12, 20):
    som[(x, 10)] = R["banda"][0] if x < 14 else R["banda"][1] if x < 18 else R["banda"][2]

# ---------------------------------------------------------------- baston
bas = {}
for y in range(8, 47):
    bas[(24, y)] = R["madera"][1]
    bas[(25, y)] = R["madera"][2]
for y in (15, 36):
    bas[(25, y)] = R["madera"][3]
bas[(24, 7)] = R["madera"][0]; bas[(25, 7)] = R["madera"][1]; bas[(24, 8)] = R["madera"][0]

# ---------------------------------------------------------------- mano (encima del baston)
mano = {(22, 29): R["piel"][1], (23, 29): R["piel"][1], (24, 29): R["piel"][1], (25, 29): R["piel"][2],
        (23, 30): R["piel"][2], (24, 30): R["piel"][2], (25, 30): R["piel"][3]}

CAPAS = [
    ("1_capa", capa),
    ("2_cuerpo", cuerpo),
    ("3_tunica", tunica),
    ("4_barba", barba),
    ("5_sombrero", som),
    ("6_baston", bas),
    ("7_mano", mano),
]

def build(out="."):
    os.makedirs(f"{out}/mago_capas", exist_ok=True)
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    imgs = []
    for name, cols in CAPAS:
        im = layer_img(cols, skip_ink=cab_m if name == "4_barba" else ())
        im.save(f"{out}/mago_capas/{name}.png")
        imgs.append((name, im))
        full.alpha_composite(im)
    full.save(f"{out}/mago_capas/mago_completo.png")
    json.dump({"tam": [W, H], "pies": [16, 47], "orden": [n for n, _ in CAPAS],
               "tinta": INK, "rampas": R}, open(f"{out}/mago_capas/capas.json", "w"), indent=1)
    return full, imgs

if __name__ == "__main__":
    full, imgs = build()
    big = full.resize((W * 10, H * 10), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (40, 36, 52, 255)); bg.alpha_composite(big)
    bg.save("vista.png")
