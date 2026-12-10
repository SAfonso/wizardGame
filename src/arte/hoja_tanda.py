# Vistas de revisión de una tanda de villanos: cada uno a tamaño real sobre el fondo vertical de su fase, colocado
# como lo coloca el juego (centro en x 224; los que vuelan, en el aire; los demás, con los pies en el suelo y ≈ 334),
# y ampliado x4. Y una hoja de la tanda con el antes (1x ampliado) y el después (2x).
# Uso: herramientas/py src/arte/hoja_tanda.py V2 tanda_12_18 T12 B_POLILLA ...
import rutas
import json
import sys
from PIL import Image, ImageDraw, ImageFont

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONDO = (40, 36, 52, 255)
SUELO, VX = 334, 224                       # en la escena de 320x640 (el juego: SUELO 167, VX 112 en su rejilla)


def reglas():
    d = json.loads((rutas.DATOS / "villanos_reglas.json").read_text())
    lista = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
    return {x["id"]: x for x in lista}


def textos():
    d = json.loads((rutas.DATOS / "villanos_textos.json").read_text())
    return d


def en_escena(k, fondo):
    v = reglas().get(k, {}); im = Image.open(rutas.sprite_hd(k)).convert("RGBA")
    esc = Image.open(rutas.SPRITES_HD / "fondos" / f"{fondo}.png").convert("RGBA")
    y = SUELO - 148 if v.get("pos") == "A" else SUELO - im.height
    esc.alpha_composite(im, (VX - im.width // 2, max(0, y)))
    return esc.crop((64, 120, 320, 380))


def x(im, n): return im.resize((im.width * n, im.height * n), Image.NEAREST)


def vista(k, fondo):
    f = ImageFont.truetype(FUENTE, 14)
    t = textos().get(k, {}); sp = Image.open(rutas.sprite_hd(k)).convert("RGBA")
    e = en_escena(k, fondo); g4 = x(sp, 4)
    W = e.width * 3 + g4.width + 70; H = max(e.height * 2, g4.height) + 70
    o = Image.new("RGBA", (W, H), FONDO); d = ImageDraw.Draw(o)
    d.text((20, 10), f"{k} · {t.get('n', '')} — a tamaño real sobre {fondo} (izq.), x2 y el sprite x4", font=f, fill="white")
    o.alpha_composite(e, (20, 40)); o.alpha_composite(x(e, 2), (30 + e.width, 40))
    o.alpha_composite(g4, (50 + e.width * 3, 40))
    return o


def hoja(nombre, ks, fondo):
    f = ImageFont.truetype(FUENTE, 14)
    filas = []
    for k in ks:
        a = Image.open(rutas.sprite_1x(k)).convert("RGBA"); d_ = Image.open(rutas.sprite_hd(k)).convert("RGBA")
        filas.append((k, x(a, 6), x(d_, 3), en_escena(k, fondo)))
    W = 20 + max(a.width for _, a, _, _ in filas) + 30 + max(b.width for _, _, b, _ in filas) + 30 + 256 + 20
    H = 40 + sum(max(a.height, b.height, 260) + 40 for _, a, b, _ in filas)
    o = Image.new("RGBA", (W, H), FONDO); d = ImageDraw.Draw(o)
    xa = 20; xb = xa + max(a.width for _, a, _, _ in filas) + 30; xc = xb + max(b.width for _, _, b, _ in filas) + 30
    d.text((xa, 10), "Antes (1x, x6)", font=f, fill="white"); d.text((xb, 10), "Después (2x, x3)", font=f, fill="white")
    d.text((xc, 10), f"Tamaño real en {fondo}", font=f, fill="white")
    y = 40; tx = textos()
    for k, a, b, e in filas:
        d.text((xa, y), f"{k} · {tx.get(k, {}).get('n', '')}", font=f, fill=(230, 220, 180))
        hh = max(a.height, b.height, 260)
        o.alpha_composite(a, (xa, y + 22)); o.alpha_composite(b, (xb, y + 22)); o.alpha_composite(e, (xc, y + 22))
        y += hh + 40
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    o.save(rutas.REVISION / f"{nombre}.png"); print(rutas.REVISION / f"{nombre}.png")


if __name__ == "__main__":
    fondo, nombre, *ks = sys.argv[1:]
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    for k in ks:
        vista(k, fondo).save(rutas.REVISION / f"{k}.png"); print(rutas.REVISION / f"{k}.png")
    if nombre != "-": hoja(nombre, ks, fondo)
