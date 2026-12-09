# Animación de los fondos (assets/sprites/hd/fondos/anim.json).
# - Con #dev (lo que usan las demás pruebas) el fondo va quieto: dos capturas separadas son iguales.
# - Con la animación encendida, en F0–F4 el fondo cambia entre dos instantes y no hay errores de consola.
# - Con la rueda abierta, el fondo se para.
# - Con prefers-reduced-motion, quieto aunque se pida encenderla, y el Trasgo del molinillo no alterna.
# Dice cuánto cuesta pintar un fotograma del fondo (ms) y saca build/revision/fondos_anim_juego.png (dos instantes por fondo).
import rutas
import asyncio, io
from playwright.async_api import async_playwright
from PIL import Image, ImageChops, ImageDraw

malos = []
def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)

async def lienzo(pg):
    return Image.open(io.BytesIO(await pg.locator("#cv").screenshot())).convert("RGB").resize((320, 640), Image.NEAREST)

def distintos(a, b):
    return ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 8 else 0).histogram()[255]

async def main():
    tira = []
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(700)
        await pg.evaluate("window.__fondo(1)"); await pg.wait_for_timeout(300)
        a = await lienzo(pg); await pg.wait_for_timeout(700); b2 = await lienzo(pg)
        comprueba(distintos(a, b2) == 0, "con #dev el fondo va quieto (capturas deterministas)")

        comprueba(await pg.evaluate("window.__animFondo(true)"), "se enciende con window.__animFondo(true)")
        for n in range(5):
            await pg.evaluate(f"window.__fondo({n})"); await pg.wait_for_timeout(400)
            a = await lienzo(pg); await pg.wait_for_timeout(700); b2 = await lienzo(pg)
            d = distintos(a, b2)
            comprueba(d > 30, f"F{n}: el fondo cambia entre dos instantes ({d} px distintos)")
            tira.append((f"F{n}", a, b2))

        # la rueda abierta lo para
        await pg.evaluate("window.__fondo(1)"); await pg.wait_for_timeout(300)
        await pg.click("#goBtn"); await pg.wait_for_timeout(200)
        n0 = await pg.evaluate("window.__fondoCoste().n"); await pg.wait_for_timeout(600)
        n1 = await pg.evaluate("window.__fondoCoste().n")
        comprueba(n1 == n0, f"con la rueda abierta el fondo no se repinta ({n1 - n0} repintados en 0,6 s)")
        await pg.evaluate("closeWheel()")

        # coste: repintar el fondo durante 3 s y medir
        await pg.evaluate("window.__fondo(3)"); await pg.wait_for_timeout(300)
        c0 = await pg.evaluate("window.__fondoCoste()"); await pg.wait_for_timeout(3000)
        c1 = await pg.evaluate("window.__fondoCoste()")
        ms = (c1["ms"] * c1["n"] - c0["ms"] * c0["n"]) / max(1, c1["n"] - c0["n"])
        print(f"coste: {ms:.3f} ms por repintado del fondo, {(c1['n'] - c0['n']) / 3:.1f} repintados/s")
        comprueba(ms < 4, "el fondo cuesta menos de 4 ms por repintado")
        print("errores:", errs[:10])
        comprueba(not errs, "sin errores de consola")
        await b.close()

        # prefers-reduced-motion: quieto
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 420, "height": 860}, reduced_motion="reduce"); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(700)
        comprueba(not await pg.evaluate("window.__animFondo(true)"), "con prefers-reduced-motion no se enciende")
        await pg.evaluate("window.__fondo(0)"); await pg.wait_for_timeout(300)
        a = await lienzo(pg); await pg.wait_for_timeout(700); b2 = await lienzo(pg)
        comprueba(distintos(a, b2) == 0, "con prefers-reduced-motion el fondo va quieto")
        comprueba(not errs, "sin errores de consola (reduced-motion)")
        await b.close()

    w, h = 320, 640
    o = Image.new("RGB", (2 * (w + 8) + 8, len(tira) * (h + 22) + 8), (23, 18, 31)); dr = ImageDraw.Draw(o)
    for k, (n, a, b2) in enumerate(tira):
        y = 8 + k * (h + 22)
        dr.text((8, y), f"{n} · instante 1", fill=(236, 235, 245)); dr.text((16 + w, y), f"{n} · 0,7 s después", fill=(236, 235, 245))
        o.paste(a, (8, y + 16)); o.paste(b2, (16 + w, y + 16))
    rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "fondos_anim_juego.png")
    print(rutas.REVISION / "fondos_anim_juego.png")
    print("TODO BIEN" if not malos else f"FALLAN {len(malos)}: {malos}")

asyncio.run(main())
