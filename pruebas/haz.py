# Capturas del haz de la rueda a medio recorrido (villano 8, con alturas, «Medio» elegido para que no se acabe el tiempo).
# Uso: herramientas/py pruebas/haz.py antes    ->  build/revision/haz_antes.png (una captura)
#      herramientas/py pruebas/haz.py despues  ->  build/revision/haz_despues.png (estable | con sacudida),
#                                                  build/revision/haz_tira.png y haz_tira.gif (fotogramas seguidos)
# El reloj de la página va parado: el haz avanza solo cuando lo pedimos.
import rutas
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image

modo = sys.argv[1] if len(sys.argv) > 1 else "despues"
MITAD = 7500           # ms: medio recorrido con 15 s de haz
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""
SACUDE = "() => { const p = document.getElementById('beamArc'); return !!(p && p.getAttribute('d')); }"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 460, "height": 640}, device_scale_factor=2)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_timeout(800)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", 7)
        await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(50)
        await pg.evaluate(TOCA, ["dir", "Medio"])
        await pg.clock.run_for(MITAD)
        rutas.REVISION.mkdir(parents=True, exist_ok=True)
        rueda = pg.locator(".wheelIn")

        async def foto(nombre):
            await pg.wait_for_timeout(60)
            f = rutas.REVISION / nombre; await rueda.screenshot(path=str(f)); return Image.open(f).convert("RGB")

        def junta(ims, nombre, cols=None):
            cols = cols or len(ims); filas = (len(ims) + cols - 1) // cols
            w, h = ims[0].size; o = Image.new("RGB", (cols * w + 8 * (cols - 1), filas * h + 8 * (filas - 1)), (12, 10, 24))
            for k, im in enumerate(ims): o.paste(im, ((k % cols) * (w + 8), (k // cols) * (h + 8)))
            o.save(rutas.REVISION / nombre); return o

        if modo == "antes":
            await foto("haz_antes.png")
        else:
            for _ in range(200):                           # un momento estable
                if not await pg.evaluate(SACUDE): break
                await pg.clock.run_for(20)
            estable = await foto("haz_despues_estable.png")
            for _ in range(400):                           # y la siguiente sacudida
                if await pg.evaluate(SACUDE): break
                await pg.clock.run_for(20)
            await pg.clock.run_for(40)
            sacudida = await foto("haz_despues_sacudida.png")
            junta([estable, sacudida], "haz_despues.png")
            # tira: 12 fotogramas cada 50 ms; se guardan los 3 de antes de la sacudida para que se vea el cambio
            for _ in range(200):
                if not await pg.evaluate(SACUDE): break
                await pg.clock.run_for(20)
            previos, fots = [], []
            for _ in range(200):
                im = await foto("haz_f.png"); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
                if fots or await pg.evaluate(SACUDE): fots.append(im)
                else: previos = (previos + [im])[-3:]
                if len(fots) == 9: break
                await pg.clock.run_for(50)
            fots = previos + fots
            (rutas.REVISION / "haz_f.png").unlink()
            junta(fots, "haz_tira.png", cols=6)
            fots[0].save(rutas.REVISION / "haz_tira.gif", save_all=True, append_images=fots[1:], duration=50, loop=0)
            # con prefers-reduced-motion no debe haber ni una sacudida en 4 s de haz
            await pg.emulate_media(reduced_motion="reduce"); await pg.reload(); await pg.wait_for_timeout(300)
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", 7)
            await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(50); await pg.evaluate(TOCA, ["dir", "Medio"])
            n = 0
            for _ in range(200):
                await pg.clock.run_for(20); n += await pg.evaluate(SACUDE)
            print("sacudidas con movimiento reducido:", n)
            if n: errs.append("hay sacudidas con prefers-reduced-motion")
        print("modo", modo, "| errores:", errs)
        await b.close()
asyncio.run(main())
