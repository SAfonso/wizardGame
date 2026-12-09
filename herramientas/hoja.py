import rutas
import sys
from PIL import Image
ks = sys.argv[2:]; out = sys.argv[1]; esc = 4
ims = [Image.open(rutas.sprite_1x(k)) for k in ks]
cols = 5; filas = (len(ims) + cols - 1) // cols
cw = max(i.width for i in ims) * esc + 12; ch = max(i.height for i in ims) * esc + 12
o = Image.new("RGBA", (cw * cols, ch * filas), (40, 36, 52, 255))
for n, im in enumerate(ims):
    b = im.resize((im.width * esc, im.height * esc), Image.NEAREST)
    o.alpha_composite(b, ((n % cols) * cw + (cw - b.width) // 2, (n // cols) * ch + ch - b.height - 6))
o.save(out)
