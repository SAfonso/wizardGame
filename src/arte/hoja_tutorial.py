# Hoja para Sergio con el arte del tutorial y del menú: los tres monstruos en la plaza (F0) con el mago (cada uno a
# la altura que el juego le da), el hada y el bastón caído, la portada con y sin título, el menú montado con los
# botones y los iconos, y todo ampliado. Además, una vista ampliada por sprite en build/revision/<ID>.png.
# Uso: herramientas/py src/arte/hoja_tutorial.py  (sale en build/revision/tutorial_arte2.png)
import rutas
from PIL import Image, ImageDraw, ImageFont

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
UI = rutas.RAIZ / "assets" / "ui"
FONDO = (40, 36, 52, 255)


def sp(k): return Image.open(rutas.sprite_hd(k)).convert("RGBA")
def ui(k): return Image.open(UI / f"{k}.png").convert("RGBA")
def x(im, n): return im.resize((im.width * n, im.height * n), Image.NEAREST)


def escena(monstruo=None, alto="M", extra=None):
    """Escena de combate a 2x (320x288): la plaza del tutorial (F0), el monstruo en el sitio del villano y el mago delante."""
    im = Image.open(rutas.SPRITES_HD / "fondos" / "F0.png").convert("RGBA")
    if extra: extra(im)
    if monstruo:
        s = sp(monstruo)
        # como vBox() de la plantilla: centrado en x = 116 lógicos; de pie sobre la plataforma (abajo en y = 88) o, si
        # vuela (Alto), arriba en y = 14
        y = 28 if alto == "A" else 176 - s.height
        im.alpha_composite(s, (232 - s.width // 2, y))
    im.alpha_composite(sp("MAGO"), (24, 164))
    return im


def nueve(im, w, izq=14, der=14):
    o = Image.new("RGBA", (w, im.height))
    o.paste(im.crop((0, 0, izq, im.height)), (0, 0)); o.paste(im.crop((im.width - der, 0, im.width, im.height)), (w - der, 0))
    o.paste(im.crop((izq, 0, im.width - der, im.height)).resize((w - izq - der, im.height), Image.NEAREST), (izq, 0))
    return o


def menu():
    """La portada con cuatro botones en el tercio de abajo (2x2), con icono y texto: una maqueta, no el juego."""
    im = ui("portada")
    f = ImageFont.truetype(FUENTE, 13)
    for k, (ico, texto) in enumerate([("jugar", "Jugar"), ("tutorial", "Tutorial"), ("grimorio", "Grimorio"), ("libro", "Cuentos")]):
        bx, by = 10 + (k % 2) * 154, 200 + (k // 2) * 42
        b = nueve(ui("boton_pulsado" if k == 1 else "boton"), 146)
        im.alpha_composite(b, (bx, by))
        dy = 3 if k == 1 else 0
        im.alpha_composite(ui("ico_" + ico), (bx + 10, by - 2 + dy))
        ImageDraw.Draw(im).text((bx + 46, by + 7 + dy), texto, font=f, fill="#4a2e18")
    return im


def hada_con_alas(ala="A"):
    im = sp(f"HADA_ELEMENTOS_ala{ala}"); im.alpha_composite(sp("HADA_ELEMENTOS")); return im


def main():
    f = ImageFont.truetype(FUENTE, 22); fp = ImageFont.truetype(FUENTE, 16)
    W = 1340
    filas = []
    # 1. los tres monstruos en la escena, cada uno a su altura
    def con_baston(im): im.alpha_composite(sp("BASTON"), (150, 214))
    def con_hada(im): im.alpha_composite(hada_con_alas(), (150, 20)); con_baston(im)
    esc = [(escena("TUT1", "A"), "TUT1 Trasgo del molinillo · Alto"), (escena("TUT2", "M"), "TUT2 Tocón gruñón · Medio"),
           (escena("TUT3", "B"), "TUT3 Topito dormilón · Bajo"), (escena(extra=con_hada), "Hada de los Elementos y bastón caído")]
    filas.append(("Los monstruos del tutorial en la plaza (F0, a tamaño real del juego a 2x)", esc))
    plaza = Image.open(rutas.SPRITES_HD / "fondos" / "F0.png").convert("RGBA")
    filas.append(("La plaza del pueblo (F0), solo para el tutorial: ampliada y a tamaño real", [(x(plaza, 2), "F0.png ampliado"), (plaza, "F0.png")]))
    filas.append(("Portada (320x288): con título provisional, sin título, y maqueta del menú con los botones",
                  [(ui("portada"), "portada.png"), (ui("portada_sin_titulo"), "portada_sin_titulo.png"), (menu(), "maqueta del menú")]))
    amp = [(x(sp("TUT1"), 3), "TUT1 (80x64)"), (x(sp("TUT1_b"), 3), "TUT1_b (molinillo girado)"), (x(sp("TUT2"), 3), "TUT2 (80x100)"), (x(sp("TUT3"), 3), "TUT3 (80x56)"),
           (x(hada_con_alas("A"), 2), "HADA_ELEMENTOS (128x120) alas A"), (x(hada_con_alas("B"), 2), "alas B")]
    filas.append(("Ampliados", amp))
    ui_amp = [(x(sp("BASTON"), 4), "BASTON (80x24)"), (x(ui("boton"), 4), "boton.png (64x36)"), (x(ui("boton_pulsado"), 4), "boton_pulsado.png"),
              (x(nueve(ui("boton"), 160), 2), "estirado a 160 (9-slice 14/14/10/12)")] + \
             [(x(ui("ico_" + k), 4), k) for k in ("jugar", "tutorial", "grimorio", "libro")]
    filas.append(("Bastón, botones e iconos, ampliados", ui_amp))
    # montaje: cada fila con su título; si no cabe, salta de línea
    bloques = []
    for titulo, items in filas:
        lineas, cur, cw = [], [], 0
        for im, et in items:
            if cur and cw + im.width + 20 > W - 20: lineas.append(cur); cur, cw = [], 0
            cur.append((im, et)); cw += im.width + 20
        lineas.append(cur); bloques.append((titulo, lineas))
    H = 20 + sum(40 + sum(max(im.height for im, _ in l) + 34 for l in ls) for _, ls in bloques)
    hoja = Image.new("RGBA", (W, H), FONDO); d = ImageDraw.Draw(hoja); y = 16
    for titulo, lineas in bloques:
        d.text((20, y), titulo, font=f, fill="#e8e4f0"); y += 40
        for l in lineas:
            xx = 20; h = max(im.height for im, _ in l)
            for im, et in l:
                hoja.alpha_composite(im, (xx, y + h - im.height)); d.text((xx, y + h + 6), et, font=fp, fill="#bcb6cc"); xx += im.width + 20
            y += h + 34
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    hoja.save(rutas.REVISION / "tutorial_arte2.png"); print(rutas.REVISION / "tutorial_arte2.png")
    # una vista ampliada por sprite, para la revisión
    for k, n in (("TUT1", 6), ("TUT2", 5), ("TUT3", 6), ("BASTON", 6)):
        s = x(sp(k), n)
        if k == "TUT1":                                                      # con el otro fotograma del molinillo al lado
            b = x(sp("TUT1_b"), n); t = Image.new("RGBA", (s.width * 2 + 20, s.height)); t.paste(s, (0, 0)); t.paste(b, (s.width + 20, 0)); s = t; v = Image.new("RGBA", (s.width + 20, s.height + 20), FONDO); v.alpha_composite(s, (10, 10))
        v.save(rutas.REVISION / f"{k}.png")
    v = Image.new("RGBA", (128 * 8 + 30, 120 * 4 + 20), FONDO)
    v.alpha_composite(x(hada_con_alas("A"), 4), (10, 10)); v.alpha_composite(x(hada_con_alas("B"), 4), (20 + 512, 10))
    v.save(rutas.REVISION / "HADA_ELEMENTOS.png")


if __name__ == "__main__":
    main()
