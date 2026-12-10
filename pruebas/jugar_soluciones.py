import rutas
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_timeout(600)
        n = await pg.evaluate("document.getElementById('devSel').options.length")
        print("villanos en el selector:", n)
        malos = []
        for i in range(0, n):   # los 55, por el modo desarrollador
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", i)
            await pg.wait_for_timeout(150)
            d = await pg.evaluate("i => { const tag = document.getElementById('devSel').options[i].text; return tag; }", i)
            sol = await pg.evaluate("""() => { const t = document.getElementById('vName').textContent; return t; }""")
            await pg.evaluate(f"window.__probarSol && window.__probarSol()")
            await pg.wait_for_timeout(100)
            for _ in range(45):
                await pg.wait_for_timeout(200)
                m = await pg.inner_text("#msg")
                if "puntos" in m or "Te ha" in m or "esquivas" in m: break
            ok = "puntos" in m and "¡Era" in m  # «¡Era…» o «¡Eran…»   # vencido y con su nombre real descubierto
            print(("OK " if ok else "MAL"), d, "|", m[:70])
            if not ok: malos.append(d)
            await pg.wait_for_timeout(300)
        print("fallidos:", malos); print("errores:", errs[:10]); await b.close()
asyncio.run(main())
