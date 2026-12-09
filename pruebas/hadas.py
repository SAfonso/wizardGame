import rutas
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(600)
        for idx in (24, 54):
            await pg.select_option("#devSel", str(idx)); await pg.click("#devGo"); await pg.wait_for_timeout(200)
            await pg.evaluate("window.__probarSol()"); await pg.wait_for_timeout(7000)
            print(await pg.inner_text("#nVill"), await pg.inner_text("#msg"), "| botón:", await pg.inner_text("#goBtn"))
            print("  cartel:", await pg.inner_text("#cL1"), "/", await pg.inner_text("#cL2"))
            await pg.click("#cartel"); await pg.wait_for_timeout(900)   # el cartel de fase superada va antes del hada
            await pg.click("#goBtn"); await pg.wait_for_timeout(3500)
            print("  hada:", await pg.inner_text("#cineNombre"))
            await pg.click("#cineBtn"); await pg.wait_for_timeout(400)
            print("  ->", await pg.inner_text("#nVill"), await pg.inner_text("#vName"), "|", await pg.inner_text("#tip"), "| botón:", await pg.inner_text("#goBtn"))
        print("errores:", errs); await b.close()
asyncio.run(main())
