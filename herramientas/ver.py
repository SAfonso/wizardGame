import rutas
import sys
from PIL import Image
ks = sys.argv[2:]; esc = int(sys.argv[1])
ims = [Image.open(rutas.sprite_hd(k)) for k in ks]; ims = [i.resize((i.width*esc, i.height*esc), Image.NEAREST) for i in ims]
W = sum(i.width + 16 for i in ims) + 10; H = max(i.height for i in ims) + 20
o = Image.new("RGBA", (W, H), (40, 36, 52, 255)); x = 10
for i in ims: o.alpha_composite(i, (x, H - i.height - 10)); x += i.width + 16
rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "ver.png"); print(rutas.REVISION / "ver.png")
