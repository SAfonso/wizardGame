# Hoja de revisión de la interfaz nueva: el mapa con los marcadores (plaza hecha, tramo 1 en curso, el resto
# bloqueado), la jaula con el hada dentro a tamaño de juego y ampliada, los trozos, los iconos y la página en 9-slice.
# Uso: herramientas/py src/arte/hoja_mapa.py  (sale en build/revision/mapa_ui.png)
import rutas
import json
from PIL import Image, ImageDraw, ImageFont
import jaula

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
UI = rutas.RAIZ / "assets" / "ui"
FONDO = (40, 36, 52, 255)


def ui(k): return Image.open(UI / f"{k}.png").convert("RGBA")
def sp(k): return Image.open(rutas.sprite_hd(k)).convert("RGBA")
def x(im, n): return im.resize((im.width * n, im.height * n), Image.NEAREST)


def mapa_estado(actual=1, fotograma="a"):
    """El mapa como lo pintaría el juego: base, tramos recorridos y un marcador en cada parada."""
    d = json.loads((UI / "mapa.json").read_text())
    im = ui("mapa_base")
    for t in d["tramos"]:
        if t["tramo"] <= actual: im.alpha_composite(ui(t["png"][:-4]))
    for p in d["paradas"]:
        if p["id"] < actual: k, m = "hecho", "mapa_hecho"
        elif p["id"] == actual: k, m = "actual", f"mapa_actual_{fotograma}"
        else: k, m = "bloqueado", "mapa_bloqueado"
        ax, ay = d["marcadores"][k]["ancla"]
        im.alpha_composite(ui(m), (p["xy"][0] - ax, p["xy"][1] - ay))
    return im


def nueve(im, w, h, m):
    """9-slice repitiendo los bordes y el centro (como border-image ... round), para ver que no se nota la junta."""
    l, r, t, b = m
    out = Image.new("RGBA", (w, h))
    cw, ch = im.width - l - r, im.height - t - b
    def trozo(x0, y0, x1, y1): return im.crop((x0, y0, x1, y1))
    for (sx0, sx1, dx0, dx1) in ((0, l, 0, l), (l, l + cw, l, w - r), (im.width - r, im.width, w - r, w)):
        for (sy0, sy1, dy0, dy1) in ((0, t, 0, t), (t, t + ch, t, h - b), (im.height - b, im.height, h - b, h)):
            p = trozo(sx0, sy0, sx1, sy1)
            for yy in range(dy0, dy1, p.height):
                for xx in range(dx0, dx1, p.width):
                    q = p.crop((0, 0, min(p.width, dx1 - xx), min(p.height, dy1 - yy)))
                    out.alpha_composite(q, (xx, yy))
    return out


def hada_en_jaula(fondo=(120, 150, 110, 255)):
    h = Image.new("RGBA", (128, 120))
    for k in ("HADA_ELEMENTOS_alaA", "HADA_ELEMENTOS"): h.alpha_composite(sp(k))
    h = h.resize((64, 60), Image.NEAREST)
    j = sp("JAULA")
    im = Image.new("RGBA", j.size, fondo)
    im.alpha_composite(sp("JAULA_fondo")); im.alpha_composite(h, jaula.HADA_EN); im.alpha_composite(j)
    return im


def hoja():
    f = ImageFont.truetype(FUENTE, 15); fp = ImageFont.truetype(FUENTE, 12)
    o = Image.new("RGBA", (1700, 1160), FONDO); g = ImageDraw.Draw(o)
    m1 = mapa_estado(1, "a")
    g.text((20, 10), "Mapa a tamaño de juego: plaza hecha,", font=fp, fill="white")
    g.text((20, 22), "tramo 1 en curso, el resto bloqueado", font=fp, fill="white")
    o.alpha_composite(m1, (20, 36))
    g.text((330, 10), "Ampliado x2 (fotograma b del sombrero)", font=f, fill="white")
    o.alpha_composite(x(mapa_estado(1, "b"), 2), (330, 36))
    g.text((20, 450), "Marcadores x3: hecho, actual a/b, bloqueado", font=fp, fill="white")
    xx = 20
    for k in ("mapa_hecho", "mapa_actual_a", "mapa_actual_b", "mapa_bloqueado"):
        im = x(ui(k), 3); o.alpha_composite(im, (xx, 470)); xx += im.width + 8
    g.text((20, 570), "Completo (mapa.png), a la mitad", font=fp, fill="white")
    o.alpha_composite(ui("mapa").resize((144, 200), Image.LANCZOS), (20, 590))
    g.text((20, 800), "Mapa base, sin camino, a la mitad", font=fp, fill="white")
    o.alpha_composite(ui("mapa_base").resize((144, 200), Image.LANCZOS), (20, 820))
    # jaula
    X0 = 930
    g.text((X0, 10), "Jaula con el hada (juego, sobre la plaza y sobre oscuro)", font=f, fill="white")
    F0 = Image.open(rutas.SPRITES_HD / "fondos" / "F0.png").convert("RGBA")
    esc = F0.crop((150, 60, 290, 190)); esc.alpha_composite(hada_en_jaula((0, 0, 0, 0)), (34, 20))
    o.alpha_composite(esc, (X0, 36))
    o.alpha_composite(hada_en_jaula(FONDO), (X0 + 150, 36))
    g.text((X0, 180), "x4: montada / JAULA_fondo / JAULA", font=fp, fill="white")
    o.alpha_composite(x(hada_en_jaula(), 4), (X0, 200))
    o.alpha_composite(x(sp("JAULA_fondo"), 2), (X0 + 300, 200))
    o.alpha_composite(x(sp("JAULA"), 2), (X0 + 450, 200))
    g.text((X0 + 300, 400), "Trozos x4", font=fp, fill="white")
    xx = X0 + 300
    for k in range(1, 5):
        im = x(sp(f"JAULA_trozo{k}"), 4); o.alpha_composite(im, (xx, 420)); xx += im.width + 6
    # iconos
    Y = 600
    g.text((X0, Y), "Iconos (juego y x3): jugar, tutorial, grimorio, libro, bestiario", font=fp, fill="white")
    xx = X0
    for k in ("ico_jugar", "ico_tutorial", "ico_grimorio", "ico_libro", "ico_bestiario"):
        o.alpha_composite(ui(k), (xx, Y + 24)); o.alpha_composite(x(ui(k), 3), (xx, Y + 64)); xx += 110
    # página
    Y = 780
    g.text((X0, Y), "Página 9-slice (96x96, márgenes 24): sola x2, a 300x480 (a la mitad) y a 240x330", font=fp, fill="white")
    o.alpha_composite(x(ui("pagina"), 2), (X0, Y + 24))
    pg = nueve(ui("pagina"), 300, 480, (24, 24, 24, 24))
    o.alpha_composite(pg.resize((150, 240), Image.LANCZOS), (X0 + 210, Y + 24))
    o.alpha_composite(nueve(ui("pagina"), 240, 330, (24, 24, 24, 24)), (X0 + 380, Y + 24))
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    o.save(rutas.REVISION / "mapa_ui.png"); print(rutas.REVISION / "mapa_ui.png")


if __name__ == "__main__":
    hoja()
