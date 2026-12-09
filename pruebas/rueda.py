# Capturas de la rueda de hechizos en sus tres configuraciones, con algo elegido en cada anillo.
# Uso: herramientas/py pruebas/rueda.py <prefijo>   ->  build/revision/<prefijo>_1.png, _2.png, _3.png y <prefijo>.png (las tres juntas)
#      herramientas/py pruebas/rueda.py nombres   ->  el nombre del hechizo (cinco capturas)
# El reloj de la página va parado: el haz avanza solo cuando lo pedimos y el tipo elegido no llega a lanzarse.
import rutas
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image

pref = sys.argv[1] if len(sys.argv) > 1 else "rueda"
# (índice del villano, [(atributo, valor) que se tocan en orden], milisegundos de haz antes del último toque)
CASOS = [
    (0,  [("el", "Aire")], 4000),                                   # villano 1: solo elementos
    (7,  [("dir", "Medio"), ("el", "Hielo")], 4000),                # villano 8: con alturas
    (25, [("dir", "Alto"), ("el", "Arena"), ("tipo", "Escudo")], 4000),   # villano 26: con tipos
]
# con el prefijo «nombres»: el nombre del hechizo en las tres configuraciones, uno a medio formar y el aviso de la altura
if pref == "nombres":
    CASOS = [
        (0,  [("el", "Aire")], 4000),                                   # «Aire»
        (7,  [("dir", "Bajo"), ("el", "Hielo")], 4000),                 # «Disparo bajo de hielo»
        (25, [("dir", "Bajo"), ("el", "Rayo")], 3000),                  # a medio formar: «Hechizo bajo de rayo», falta el tipo
        (7,  [("el", "Fuego")], 1500),                                  # elemento antes que altura: no se elige
        (25, [("dir", "Alto"), ("el", "Arena"), ("tipo", "Escudo")], 4000),   # «Escudo alto de arena» (el último: el tipo lanza)
    ]
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 460, "height": 640}, device_scale_factor=2)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(800)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        ims = []
        for k, (i, toques, ms) in enumerate(CASOS, 1):
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", i)
            await pg.clock.run_for(50)
            await pg.click("#goBtn"); await pg.clock.run_for(50)
            for t in toques[:-1]: await pg.evaluate(TOCA, list(t))
            await pg.clock.run_for(ms)
            await pg.evaluate(TOCA, list(toques[-1])); await pg.clock.run_for(20); await pg.wait_for_timeout(150)
            f = rutas.REVISION / f"{pref}_{k}.png"
            rutas.REVISION.mkdir(parents=True, exist_ok=True)
            await pg.locator(".wheelIn").screenshot(path=str(f)); ims.append(Image.open(f).convert("RGB"))
            await pg.click("#cancelBtn"); await pg.clock.run_for(50)
        w = sum(im.width for im in ims) + 8 * (len(ims) - 1); h = max(im.height for im in ims)
        o = Image.new("RGB", (w, h), (12, 10, 24)); x = 0
        for im in ims: o.paste(im, (x, 0)); x += im.width + 8
        o.save(rutas.REVISION / f"{pref}.png"); print("guardado", rutas.REVISION / f"{pref}.png", "| errores:", errs)
        await b.close()
asyncio.run(main())
