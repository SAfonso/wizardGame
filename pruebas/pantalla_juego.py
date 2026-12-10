# La pantalla de juego a pantalla completa, en un móvil de 390×844, de un vistazo (Sergio, 9-dic: «debería estar todo
# integrado dentro de la misma pantalla de videojuego»): portada, tutorial con el hada, villano con su bocadillo, rueda
# abierta, acierto (con el nombre real revelado) y rótulo de fase. Saca build/revision/pantalla_juego.png. Sin errores de consola.
# Uso: herramientas/py pruebas/pantalla_juego.py
import rutas
import asyncio, io, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

W, H = 390, 844
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""

async def main():
    fotos = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        foto = lambda: pg.screenshot()
        async def guarda(nombre): fotos.append((nombre, Image.open(io.BytesIO(await foto())).convert("RGB")))
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_function("window.__estado().cargado")
        await pg.wait_for_timeout(900); await guarda("intro (sin partida)")
        await pg.evaluate("localStorage.setItem('mago-tutorial-visto', '1')")   # con partida: la portada
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "?p"); await pg.wait_for_function("window.__estado().cargado")
        await pg.wait_for_timeout(300); await guarda("portada")
        P = await pg.evaluate("window.__textos().pasos")
        await pg.click("#tutBtn"); await pg.wait_for_function(f"window.__estado().hada === {json.dumps(P['hola'])}")
        await pg.wait_for_timeout(400); await guarda("tutorial: el hada habla")
        # el juego: villano 1 (el consejo del hada se cierra tocando en cualquier parte)
        await pg.evaluate("localStorage.setItem('mago-tutorial-visto', '1')")
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "?j"); await pg.wait_for_function("window.__estado().cargado")
        await pg.click("#jugarBtn"); await pg.wait_for_function("window.__estado().rotulo"); await pg.wait_for_timeout(700); await pg.click("#cartel"); await pg.wait_for_timeout(900)
        while await pg.evaluate("window.__estado().hada") is not None:   # puede haber dos consejos seguidos (alturas y tipos)
            await pg.mouse.click(W * 0.75, H * 0.6); await pg.wait_for_timeout(400)
        await guarda("villano con su bocadillo")
        # rueda abierta con los tres anillos (villano 26), algo elegido
        await pg.evaluate("window.__ve(25)"); await pg.wait_for_timeout(300)
        while await pg.evaluate("window.__estado().hada") is not None:   # puede haber dos consejos seguidos (alturas y tipos)
            await pg.mouse.click(W * 0.75, H * 0.6); await pg.wait_for_timeout(400)
        await pg.click("#goBtn"); await pg.wait_for_timeout(200)
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Fuego"]); await pg.wait_for_timeout(2500)
        await guarda("rueda abierta"); await pg.click("#cancelBtn")
        # acierto (villano 8, con su solución) y cartel de fase (al vencer al 10)
        await pg.evaluate("window.__ve(7)"); await pg.wait_for_timeout(300)
        while await pg.evaluate("window.__estado().hada") is not None:   # puede haber dos consejos seguidos (alturas y tipos)
            await pg.mouse.click(W * 0.75, H * 0.6); await pg.wait_for_timeout(400)
        await pg.evaluate("() => { window.__probarSol(); }")
        await pg.wait_for_function("document.getElementById('msg').textContent.includes('puntos')", timeout=15000)
        await pg.wait_for_timeout(300); await guarda("acierto")
        await pg.evaluate("window.__ve(10)"); await pg.wait_for_timeout(300)
        await pg.evaluate("() => { window.__cartel(2); }")
        await pg.wait_for_function("window.__estado().cartel", timeout=15000); await pg.wait_for_timeout(2000)
        await guarda("rótulo de fase")
        await b.close()
    w, h = W // 1, H // 1
    o = Image.new("RGB", (len(fotos) * (w + 10) + 10, h + 40), (23, 18, 31)); d = ImageDraw.Draw(o)
    for k, (n, im) in enumerate(fotos):
        x = 10 + k * (w + 10); d.text((x, 10), n, fill=(236, 235, 245)); o.paste(im.resize((w, h), Image.LANCZOS), (x, 30))
    rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "pantalla_juego.png")
    print("tira:", rutas.REVISION / "pantalla_juego.png"); print("errores:", errs[:5])
    raise SystemExit(1 if errs else 0)

asyncio.run(main())
