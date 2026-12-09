import rutas
import sys
from PIL import Image
ks = sys.argv[3:]; esc = 3
pares = [(Image.open(f"{sys.argv[2]}/{k}.png"), Image.open(rutas.sprite_hd(k))) for k in ks]
cw = 64 * esc + 10; ch = 66 * esc + 10; cols = 4
filas = (len(pares) + cols - 1) // cols
o = Image.new("RGBA", (cols * (2 * cw + 20), filas * ch), (40, 36, 52, 255))
for n, (a, b) in enumerate(pares):
    x0 = (n % cols) * (2 * cw + 20); y0 = (n // cols) * ch
    for j, im in enumerate((a, b)):
        r = im.resize((im.width * esc, im.height * esc), Image.NEAREST)
        o.alpha_composite(r, (x0 + j * cw + (cw - r.width) // 2, y0 + ch - r.height - 6))
o.save(sys.argv[1])
