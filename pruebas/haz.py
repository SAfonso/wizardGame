# Capturas del haz de la rueda a medio recorrido (villano 26, los tres anillos: «Alto» y «Arena» elegidos, y en el segundo
# momento también «Escudo»; con el reloj parado el tipo elegido no llega a lanzarse).
# Uso: herramientas/py pruebas/haz.py antes    ->  build/revision/haz_antes.png (una captura)
#      herramientas/py pruebas/haz.py despues  ->  build/revision/haz_despues.png (un momento | otro con pico grande y tipo elegido),
#                                                  build/revision/haz_tira.png y haz_tira.gif (12 fotogramas cada 50 ms),
#                                                  build/revision/haz_quieto.png (con prefers-reduced-motion)
# Comprueba además que la banda ondula alrededor del radio exacto y que con movimiento reducido no se mueve.
# El reloj de la página va parado: el haz avanza solo cuando lo pedimos.
import rutas
import asyncio, sys
from playwright.async_api import async_playwright
from PIL import Image

modo = sys.argv[1] if len(sys.argv) > 1 else "despues"
MITAD = 7500           # ms: medio recorrido con 15 s de haz
VILLANO = 25           # índice del villano 26, el primero con anillo de tipos
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""
MUEVE = "() => !!(document.getElementById('beamArc') || document.getElementById('beamCeniza'))"
# mayor desvío de la banda respecto al radio en este fotograma
PICO = """() => { const p = document.getElementById('beamArc'); if (!p) return 0; const beamR = +document.getElementById('beamGlow').getAttribute('r');
  const n = p.getAttribute('d').match(/-?[\\d.]+/g).map(Number); let m = 0;
  for (let k = 0; k < n.length; k += 2) m = Math.max(m, Math.abs(Math.hypot(n[k], n[k+1]) - beamR)); return m; }"""
# desvío medio (con signo) de la banda y del núcleo respecto al radio
MEDIA = """() => { const beamR = +document.getElementById('beamGlow').getAttribute('r'); return ['beamArc', 'beam'].map(id => { const n = document.getElementById(id).getAttribute('d').match(/-?[\\d.]+/g).map(Number);
  let s = 0; for (let k = 0; k < n.length; k += 2) s += Math.hypot(n[k], n[k+1]) - beamR; return s / (n.length / 2); }); }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 460, "height": 640}, device_scale_factor=2)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(800)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", VILLANO)
        await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(50)
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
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
            m1 = await foto("haz_despues_1.png")           # primer momento: altura y elemento elegidos
            # el radio se sigue leyendo: el desvío medio de la banda y del núcleo respecto al radio, a lo largo de 3 s
            medias = []
            for _ in range(60):
                medias.append(await pg.evaluate(MEDIA)); await pg.clock.run_for(50)
            peor = max(max(abs(a), abs(b)) for a, b in medias)
            print("desvío medio máximo respecto al radio (px): %.2f" % peor)
            if peor > 1: errs.append("la banda del haz se aparta del radio exacto")
            # tira: 12 fotogramas cada 50 ms
            fots = []
            for _ in range(12):
                im = await foto("haz_f.png"); fots.append(im.resize((im.width // 2, im.height // 2), Image.LANCZOS))
                await pg.clock.run_for(50)
            (rutas.REVISION / "haz_f.png").unlink()
            junta(fots, "haz_tira.png", cols=6)
            fots[0].save(rutas.REVISION / "haz_tira.gif", save_all=True, append_images=fots[1:], duration=50, loop=0)
            # segundo momento: un pico grande y el tipo elegido (con el reloj parado no se lanza)
            for _ in range(200):
                await pg.clock.run_for(20)
                if await pg.evaluate(PICO) > 6: break
            await pg.evaluate(TOCA, ["tipo", "Escudo"])
            m2 = await foto("haz_despues_2.png")
            junta([m1, m2], "haz_despues.png")
            # con prefers-reduced-motion: aro quieto, sin ondular ni ceniza
            await pg.emulate_media(reduced_motion="reduce"); await pg.reload(); await pg.wait_for_timeout(300)
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", VILLANO)
            await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(50)
            await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
            n = 0
            for _ in range(200):
                await pg.clock.run_for(20); n += await pg.evaluate(MUEVE)
            print("fotogramas con ondas o ceniza con movimiento reducido:", n)
            if n: errs.append("el haz se mueve con prefers-reduced-motion")
            await pg.clock.run_for(3000)
            await foto("haz_quieto.png")
        print("modo", modo, "| errores:", errs)
        await b.close()
asyncio.run(main())
