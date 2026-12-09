import rutas
import asyncio, sys, json, io
from playwright.async_api import async_playwright
from PIL import Image
W, H = 200, 400                       # la escena vertical (160×320 lógicos), a 1,25x
casos = json.loads(sys.argv[1]); salida = sys.argv[2]
TIEMPOS = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "250,650,900,1300,1800").split(",")]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 400, "height": 800})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(400)
        filas = []
        for caso in casos:
            i, el, d = caso[:3]; tp = caso[3] if len(caso) > 3 else None
            await pg.evaluate(f"window.__prueba({i}, {json.dumps(el)}, {json.dumps(d)}, {json.dumps(tp)})")
            t0 = 0; fila = []
            for t in TIEMPOS:
                await pg.wait_for_timeout(t - t0); t0 = t
                fila.append(Image.open(io.BytesIO(await pg.locator("#screen").screenshot())).convert("RGB").resize((W, H), Image.LANCZOS))
            filas.append(fila)
            await pg.wait_for_timeout(5500)   # deja que termine el desenlace
        s = Image.new("RGB", ((W + 4) * len(TIEMPOS), (H + 4) * len(filas)), (0, 0, 0))
        for r, fila in enumerate(filas):
            for c, im in enumerate(fila): s.paste(im, (c * (W + 4), r * (H + 4)))
        s.save(salida); print("errores:", errs)
        await b.close()
asyncio.run(main())
