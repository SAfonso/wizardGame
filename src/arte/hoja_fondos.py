# Hoja para Sergio: los cuatro fondos con el mago y un villano de su fase encima, y el cartel de «fase superada»
# sobre la escena con un texto de ejemplo. Sale en build/revision/fondos.png.
# También la hoja del antes y el después de cada fondo, en build/revision/fondos2.png (el «antes» es la versión del
# commit ANTES, guardada en build/revision/fondos_antes/).
# Uso: herramientas/py src/arte/hoja_fondos.py
import rutas
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
NEGRITA = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
UI = rutas.RAIZ / "assets" / "ui"
Z = 2                                                   # ampliación de cada escena en la hoja
FASES = [("F1", "T01", "Fase 1 · villanos 1–10 · hasta El Hada de los Elementos", "La pradera al atardecer"),
         ("F2", "B_CICLOPE", "Fase 2 · villanos 11–25 · hasta El Hado del Amor", "El bosque viejo al anochecer"),
         ("F3", "C28", "Fase 3 · villanos 26–55 · hasta El Hada Helada", "El paso helado, de noche"),
         ("F4", "B_TORTUGA", "Fase 4 · villanos 56–105 · hasta El Hado de los Sabores · villano de muestra", "Las ruinas encantadas, a medianoche")]


ANTES = "ede6cd9"                                       # commit con la primera versión de los fondos
DIR_ANTES = rutas.REVISION / "fondos_antes"


def antes(fondo):
    p = DIR_ANTES / f"{fondo}.png"
    if not p.exists():
        DIR_ANTES.mkdir(parents=True, exist_ok=True)
        p.write_bytes(subprocess.run(["git", "show", f"{ANTES}:assets/sprites/hd/fondos/{fondo}.png"], cwd=rutas.RAIZ,
                                     capture_output=True, check=True).stdout)
    return p


def escena(fondo, villano=None, ruta=None):
    im = Image.open(ruta or rutas.SPRITES_HD / "fondos" / f"{fondo}.png").convert("RGBA")
    if villano:
        v = Image.open(rutas.sprite_hd(villano)); im.alpha_composite(v, (232 - v.width // 2, 176 - v.height))
    m = Image.open(rutas.sprite_hd("MAGO")); im.alpha_composite(m, (24, 164))
    return im


def con_cartel(fondo, l1, l2):
    """La escena con el villano ya vencido, un velo oscuro y el cartel centrado; el texto lo pondría el juego."""
    im = escena(fondo); im = ImageEnhance.Brightness(im.convert("RGB")).enhance(0.7).convert("RGBA")
    c = Image.open(UI / "cartel_montado.png"); x0, y0 = (320 - c.width) // 2, 70
    im.alpha_composite(c, (x0, y0))
    im = im.resize((320 * Z, 288 * Z), Image.NEAREST); d = ImageDraw.Draw(im)
    for txt, (bx0, by0, bx1, by1), f in ((l1, (44, 24, 204, 44), ImageFont.truetype(NEGRITA, 30)),
                                         (l2, (52, 50, 196, 66), ImageFont.truetype(FUENTE, 20))):
        w = d.textlength(txt, font=f); cx = (x0 + (bx0 + bx1) / 2) * Z; cy = (y0 + (by0 + by1) / 2) * Z
        d.text((cx - w / 2, cy), txt, font=f, fill=(74, 46, 24), anchor="lm")
    return im


def main():
    t = ImageFont.truetype(NEGRITA, 22); s = ImageFont.truetype(FUENTE, 18)
    cw, ch = 320 * Z, 288 * Z; pad, cab = 24, 64
    W = pad + 2 * (cw + pad); Hh = 70 + 2 * (ch + cab + pad) + ch + cab + 2 * pad
    hoja = Image.new("RGBA", (W, Hh), (28, 25, 38, 255)); d = ImageDraw.Draw(hoja)
    d.text((pad, 20), "Fondos por fase y cartel de «fase superada»: cada fase, más tarde, más lejos y más mágica", font=t, fill=(232, 228, 248))
    for k, (f, v, rango, lugar) in enumerate(FASES):
        x = pad + (k % 2) * (cw + pad); y = 70 + (k // 2) * (ch + cab + pad)
        d.text((x, y), lugar, font=t, fill=(232, 228, 248)); d.text((x, y + 30), rango, font=s, fill=(170, 164, 196))
        hoja.alpha_composite(escena(f, v).resize((cw, ch), Image.NEAREST), (x, y + cab))
    y = 70 + 2 * (ch + cab + pad)
    d.text((pad, y), "El cartel al vencer al último villano de la fase", font=t, fill=(232, 228, 248))
    d.text((pad, y + 30), "Texto de ejemplo: lo pondrá el juego. Piezas para animarlo a la derecha (papel, rollo, sello, cintas, chispas).", font=s, fill=(170, 164, 196))
    hoja.alpha_composite(con_cartel("F1", "¡Fase 1 superada!", "Siguiente: el bosque viejo"), (pad, y + cab))
    # piezas sueltas, ampliadas
    px, py = pad + cw + pad, y + cab
    for nombre, esc in (("cartel_papel", 2), ("cartel_rollo", 2), ("cartel_sello", 4), ("cartel_cintas", 4), ("cartel_chispas", 4)):
        im = Image.open(UI / f"{nombre}.png"); im = im.resize((im.width * esc, im.height * esc), Image.NEAREST)
        if px + im.width > W - pad: px = pad + cw + pad; py += 200
        hoja.alpha_composite(im, (px, py)); d.text((px, py + im.height + 4), nombre, font=s, fill=(170, 164, 196))
        px += im.width + 24
    rutas.REVISION.mkdir(parents=True, exist_ok=True)
    hoja.save(rutas.REVISION / "fondos.png"); print(rutas.REVISION / "fondos.png")


def antes_despues():
    t = ImageFont.truetype(NEGRITA, 22); s = ImageFont.truetype(FUENTE, 18)
    cw, ch = 320 * Z, 288 * Z; pad, cab = 24, 90
    W = pad + 2 * (cw + pad); Hh = 80 + 4 * (ch + cab + pad)
    hoja = Image.new("RGBA", (W, Hh), (28, 25, 38, 255)); d = ImageDraw.Draw(hoja)
    d.text((pad, 20), "Fondos por fase, segunda vuelta: antes (izquierda) y después (derecha)", font=t, fill=(232, 228, 248))
    d.text((pad, 48), "Más luz y color, tres planos de profundidad, textura pintada; detrás del villano, menos contraste y algo de bruma.",
           font=s, fill=(170, 164, 196))
    for k, (f, v, rango, lugar) in enumerate(FASES):
        y = 80 + k * (ch + cab + pad)
        d.text((pad, y), lugar, font=t, fill=(232, 228, 248)); d.text((pad, y + 30), rango, font=s, fill=(170, 164, 196))
        for j, (txt, ruta) in enumerate((("antes", antes(f)), ("después", None))):
            x = pad + j * (cw + pad)
            d.text((x, y + 60), txt, font=t, fill=(232, 228, 248) if j else (170, 164, 196))
            hoja.alpha_composite(escena(f, v, ruta).resize((cw, ch), Image.NEAREST), (x, y + cab))
    hoja.save(rutas.REVISION / "fondos2.png"); print(rutas.REVISION / "fondos2.png")


if __name__ == "__main__":
    main()
    antes_despues()
