# Las hadas liberadas al cerrar un tramo (modo desarrollador): tras el 25, El Hada Helada; tras el 55, El Hado de los Sabores.
# Imprime lo que se ve en cada paso (cinemática con su texto, mapa, rótulo y lo que sigue).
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
            await pg.click("#goBtn"); await pg.wait_for_function("window.__estado().cine !== null", timeout=15000)
            print("  hada:", await pg.inner_text("#cine1"), "/", await pg.inner_text("#cineNombre"))
            while (await pg.evaluate("window.__estado()"))["pantalla"] != "enMapa":
                if await pg.evaluate("window.__estado().cine !== null"):
                    print("   ", await pg.inner_text("#cineTexto")); await pg.wait_for_timeout(350); await pg.click("#cineBtn")
                await pg.wait_for_timeout(250)
            print("  mapa:", await pg.evaluate("window.__mapa()"))
            await pg.wait_for_function("window.__mapa().fin"); await pg.click("#mapaBtn"); await pg.wait_for_timeout(500)
            if await pg.evaluate("window.__estado().rotulo"):
                print("  rótulo:", await pg.inner_text("#cL1"), "/", await pg.inner_text("#cL2")); await pg.click("#cartel"); await pg.wait_for_timeout(900)
            print("  ->", await pg.inner_text("#nVill"), await pg.inner_text("#vName"), "|", await pg.inner_text("#tip"), "| botón:", await pg.inner_text("#goBtn"))
        print("errores:", errs); await b.close()
asyncio.run(main())
