# Comprueba las reacciones al fallar: si el villano tiene su frase en «fallos» se usa; si no, la genérica.
# Mete frases de prueba solo en memoria (no toca datos/villanos_textos.json) y, además, enseña las reales que haya.
import rutas
import asyncio, json
from playwright.async_api import async_playwright

# sustituyen en memoria a las que tenga el villano; None = el villano se queda sin campo «fallos»
PRUEBA = {0: {"cura": "«PRUEBA cura»", "nada": "«PRUEBA nada»", "tiempo": "«PRUEBA tiempo»"},     # T01: sin altura, se cura con Fuego
          7: {"roce": "«PRUEBA roce»", "lleno": "«PRUEBA lleno»"},                                  # T08: Fuego alto, se cura con Hielo
          2: None}                                                                                  # T03: sin frases propias
CASOS = [  # (índice, elemento, altura, lo que tiene que salir)
    (0, "Fuego", "Medio", "«PRUEBA cura»"),
    (0, "Tierra", "Medio", "«PRUEBA nada»"),
    (7, "Fuego", "Bajo", "«PRUEBA roce»"),
    (7, "Tierra", "Alto", "«PRUEBA lleno»"),
    (7, "Tierra", "Bajo", "«¡Ja! Ni lo he notado.»"),          # T08 no tiene «nada»: genérica
    (2, "Tierra", "Medio", "«¡Ja! Ni lo he notado.»"),          # T03 sin campo «fallos»: genérica
    (1, "Tierra", "Medio", None),                               # T02 tal cual: su frase real de «nada», si ya la tiene
]

async def espera(pg):
    for _ in range(80):
        await pg.wait_for_timeout(150)
        if not await pg.evaluate("document.getElementById('goBtn').disabled"): return
    raise SystemExit("el combate no termina")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(600)
        reales = await pg.evaluate("window.__villanos.slice(0, 10).map(x => [x.id, x.fallos || null])")
        print("villanos 1-10 con frases propias:", [i for i, f in reales if f] or "ninguno todavía")
        await pg.evaluate("p => { for (const i in p){ if (p[i]) window.__villanos[i].fallos = p[i]; else delete window.__villanos[i].fallos; } }", {str(k): x for k, x in PRUEBA.items()})
        malos = []
        for i, el, d, quiero in CASOS:
            if quiero is None: quiero = (reales[i][1] or {}).get("nada", "«¡Ja! Ni lo he notado.»")
            await pg.evaluate(f"window.__prueba({i}, {json.dumps(el)}, {json.dumps(d)}, null)")
            await espera(pg); m = await pg.inner_text("#msg")
            ok = quiero in m; print("OK " if ok else "MAL", i + 1, el, d, "|", m[:90])
            if not ok: malos.append((i, el, d))
        # se acaba el tiempo: abre la rueda del villano 1 y adelanta el reloj más allá del haz
        await pg.evaluate("() => { const o = document.getElementById('devSel'); o.value = 0; document.getElementById('devGo').click(); }")
        await pg.click("#goBtn"); await pg.clock.run_for(16000); await espera(pg)
        m = await pg.inner_text("#msg"); ok = "«PRUEBA tiempo»" in m
        print("OK " if ok else "MAL", "1 tiempo |", m[:90])
        if not ok: malos.append("tiempo")
        print("fallidos:", malos); print("errores:", errs[:10]); await b.close()
asyncio.run(main())
