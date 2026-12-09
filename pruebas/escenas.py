import rutas
import asyncio, io
from playwright.async_api import async_playwright
from PIL import Image
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(600)
        ims = []
        for i in range(12, 55):
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", i)
            await pg.wait_for_timeout(120)
            ims.append(Image.open(io.BytesIO(await pg.locator("#screen").screenshot())).convert("RGB").resize((160, 320), Image.LANCZOS))
        cols = 11; o = Image.new("RGB", (cols * 164, ((len(ims) + cols - 1) // cols) * 324))
        for k, im in enumerate(ims): o.paste(im, ((k % cols) * 164, (k // cols) * 324))
        rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "escenas.png"); await b.close()
asyncio.run(main())
