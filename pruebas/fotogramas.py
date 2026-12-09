import rutas
import asyncio, sys, json
from playwright.async_api import async_playwright
from PIL import Image
casos = json.loads(sys.argv[1]); salida = sys.argv[2]
TIEMPOS = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "250,650,900,1300,1800").split(",")]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 480, "height": 900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(400)
        filas = []
        for caso in casos:
            i, el, d = caso[:3]; tp = caso[3] if len(caso) > 3 else None
            await pg.evaluate(f"window.__prueba({i}, {json.dumps(el)}, {json.dumps(d)}, {json.dumps(tp)})")
            t0 = 0; fila = []
            for t in TIEMPOS:
                await pg.wait_for_timeout(t - t0); t0 = t
                await pg.locator("#cv").screenshot(path="/tmp/f.png")
                fila.append(Image.open("/tmp/f.png").convert("RGB").resize((320, 288), Image.NEAREST))
            filas.append(fila)
            await pg.wait_for_timeout(5500)   # deja que termine el desenlace
        W = 320 * len(TIEMPOS) + 4 * len(TIEMPOS); H = 292 * len(filas)
        s = Image.new("RGB", (W, H), (0, 0, 0))
        for r, fila in enumerate(filas):
            for c, im in enumerate(fila): s.paste(im, (c * 324, r * 292))
        s.save(salida); print("errores:", errs)
        await b.close()
asyncio.run(main())
