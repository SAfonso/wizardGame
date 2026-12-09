# Orden de la rueda y nombre del hechizo.
# 1) Con alturas (villano 8 en adelante), tocar un elemento sin altura no lo elige y la línea de fichas dice «Primero la altura»;
#    al cambiar de altura se mantiene el elemento; con tipos, el tipo antes de altura y elemento tampoco se elige.
# 2) El nombre que se forma (encima de las fichas y en el mensaje al lanzar), con la concordancia del tipo.
# 3) Los segundos del haz por intento.
# Uso: herramientas/py pruebas/orden_y_nombres.py
import rutas
import asyncio, sys
from playwright.async_api import async_playwright

TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""
NOMBRES = [   # (selección, con alturas, con tipos, nombre esperado)
    ({"el": "Aire"}, False, False, "Aire"),
    ({"el": "Arenas movedizas"}, False, False, "Arenas movedizas"),
    ({"dir": "Medio", "el": "Hielo"}, True, False, "Disparo de hielo"),
    ({"dir": "Alto", "el": "Hielo"}, True, False, "Disparo alto de hielo"),
    ({"dir": "Bajo", "el": "Hielo"}, True, False, "Disparo bajo de hielo"),
    ({"dir": "Alto", "el": "Ventisca"}, True, False, "Disparo alto de ventisca"),
    ({"dir": "Alto"}, True, False, "Disparo alto de…"),
    ({"dir": "Medio"}, True, False, "Disparo de…"),
    ({}, True, False, "Disparo…"),
    ({"dir": "Alto", "el": "Arena", "tipo": "Escudo"}, True, True, "Escudo alto de arena"),
    ({"dir": "Bajo", "el": "Rayo", "tipo": "Explosión"}, True, True, "Explosión baja de rayo"),
    ({"dir": "Alto", "el": "Lava", "tipo": "Mutación"}, True, True, "Mutación alta de lava"),
    ({"dir": "Bajo", "el": "Agua", "tipo": "Golpe"}, True, True, "Golpe bajo de agua"),
    ({"dir": "Medio", "el": "Fuego", "tipo": "Golpe"}, True, True, "Golpe de fuego"),
    ({"dir": "Medio", "el": "Imán", "tipo": "Disparo"}, True, True, "Disparo de imán"),
    ({"dir": "Alto", "el": "Arena"}, True, True, "Hechizo alto de arena"),
]

async def main():
    malos = []
    def mira(ok, txt):
        print(("OK " if ok else "MAL"), txt)
        if not ok: malos.append(txt)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 460, "height": 900})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(600)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        for s, d, t, esperado in NOMBRES:
            n = await pg.evaluate("([s, d, t]) => window.__nombre(s, d, t)", [s, d, t])
            mira(n == esperado, f"nombre {s}: «{n}» (esperado «{esperado}»)")

        async def abre(i):
            await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", i)
            await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(50)
        toca = lambda a, x: pg.evaluate(TOCA, [a, x])
        sel = lambda: pg.evaluate("() => window.__sel()")
        hz = lambda: pg.inner_text("#hzTxt")
        fichas = lambda: pg.inner_text("#selTxt")

        # villano 1: solo elementos, sin orden
        await abre(0); await toca("el", "Aire")
        mira((await sel())["el"] == "Aire" and await hz() == "Aire", f"villano 1: Aire se elige y se nombra «{await hz()}»")
        await pg.click("#cancelBtn"); await pg.clock.run_for(50)

        # villano 8: primero la altura
        await abre(7); await toca("el", "Hielo")
        mira((await sel())["el"] is None, "villano 8: el elemento antes de la altura no se elige")
        mira("Primero la altura" in await fichas(), f"villano 8: la línea de fichas dice «{await fichas()}»")
        await toca("dir", "Alto"); await toca("el", "Hielo")
        mira((await sel())["el"] == "Hielo" and await hz() == "Disparo alto de hielo", f"villano 8: tras la altura sí: «{await hz()}»")
        await toca("dir", "Medio")
        mira((await sel())["el"] == "Hielo" and await hz() == "Disparo de hielo", f"villano 8: al cambiar de altura se mantiene el elemento: «{await hz()}»")
        await toca("dir", "Bajo"); await toca("el", "Agua")   # Hielo + Agua = Granizo
        mira(await hz() == "Disparo bajo de granizo", f"villano 8: la mezcla también: «{await hz()}»")
        await pg.click("#cancelBtn"); await pg.clock.run_for(50)

        # villano 26: altura → elemento → tipo, y el nombre en el mensaje al lanzar
        await abre(25); await toca("el", "Arena"); await toca("tipo", "Escudo")
        s_ = await sel(); mira(s_["el"] is None and s_["tipo"] is None, "villano 26: ni elemento ni tipo antes de la altura")
        await toca("dir", "Alto"); await toca("tipo", "Escudo")
        mira((await sel())["tipo"] is None and "Primero el elemento" in await fichas(), f"villano 26: el tipo antes del elemento no se elige («{await fichas()}»)")
        await toca("el", "Arena")
        mira(await hz() == "Hechizo alto de arena", f"villano 26: sin tipo aún: «{await hz()}»")
        await toca("tipo", "Escudo"); await pg.clock.run_for(20)
        mira(await hz() == "Escudo alto de arena", f"villano 26: «{await hz()}»")
        await pg.clock.run_for(200)
        m = await pg.inner_text("#msg")
        mira(m.startswith("¡Escudo alto de arena!"), f"villano 26: mensaje al lanzar «{m}»")
        await pg.clock.run_for(8000)

        # el haz: segundos por intento
        tiempos = await pg.evaluate("() => { const s = document.querySelector('script:not([src])').textContent; return s.match(/const TIMES = \\[([^\\]]*)\\]/)[1]; }")
        print("   segundos del haz por intento:", tiempos)
        mira(tiempos.replace(" ", "") == "15,13,11", "el haz: 15, 13 y 11 segundos")
        print("errores:", errs[:10]); await b.close()
    if malos or errs: print("fallidos:", len(malos)); sys.exit(1)
asyncio.run(main())
