# La primera partida de principio a fin, como un jugador nuevo: sin partida guardada y sin #dev. Intro de la historia →
# tutorial (el hada habla desde su jaula; bastón, rueda y los tres monstruos) → fin del tutorial (la jaula se rompe, el hada
# libre) → mapa (el camino avanza de la plaza a la pradera) → el hada explica el menú → Jugar → rótulo de la fase 1 →
# villanos 1–55, cada uno con su solución metida en la rueda como lo haría un jugador (altura, mezclas de elementos y tipo),
# con el apodo en el bocadillo y el nombre real revelado al vencer; al cerrar cada tramo (10, 25, 55): hada liberada, mapa y
# rótulo de la fase nueva. Tras la primera hada del juego (El Hado del Amor) recarga la página: tiene que salir el menú con
# la partida guardada y Jugar sigue desde el villano 11. Al final mira la partida guardada (bestiario, grimorio, cuentos) y
# abre el libro, el grimorio, el bestiario y el mapa desde el menú. Sin errores de consola.
# Saca la tira de los momentos clave en build/revision/primera_partida.png.
# Uso: herramientas/py pruebas/primera_partida.py
import rutas
import asyncio, io, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

W, H = 390, 844
URL = (rutas.BUILD / "index.html").as_uri()
malos, tira = [], []
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`); if (!t) return false;
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); return true; }"""
EST = "window.__estado()"

def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)
    return ok

async def espera(pg, cond, seg=15, que=""):
    for _ in range(int(seg * 10)):
        if await pg.evaluate(cond): return True
        await pg.wait_for_timeout(100)
    comprueba(False, "se queda esperando: " + (que or cond)); return False

async def foto(pg, nombre, pausa=250):
    await pg.wait_for_timeout(pausa)
    tira.append((nombre, Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")))

async def estado(pg): return await pg.evaluate(EST)

async def pasa_relatos(pg, hasta, fotos=(), seg=40):
    """toca «Continuar» en el panel de la historia hasta que se cumpla «hasta»; saca foto de los textos que se pidan"""
    vistos = []
    for _ in range(int(seg * 4)):
        if await pg.evaluate(hasta): return vistos
        e = await estado(pg)
        if e["cine"] is not None and (not vistos or vistos[-1] != e["cine"]):
            vistos.append(e["cine"])
            for f in fotos:
                if f[0](e["cine"], len(vistos)): await foto(pg, f[1], 400)
            await pg.wait_for_timeout(350); await pg.click("#cineBtn")
        await pg.wait_for_timeout(250)
    comprueba(False, "los textos no acaban en: " + hasta); return vistos

async def toca_hada(pg, id="hada"):
    await pg.wait_for_timeout(320); await pg.click("#" + id)

async def elige_el(pg, el, R, profundidad=0):
    """el elemento como lo haría un jugador: si está en la rueda, tocarlo; si no, mezclar sus dos ingredientes"""
    conocidos = await pg.evaluate("[...document.querySelectorAll('#wheel [data-el]')].map(e => e.dataset.el)")
    if el in conocidos: await pg.evaluate(TOCA, ["el", el]); return
    a, b = next(k.split("+") for k, x in R.items() if x == el)
    for x in (a, b):                                    # un ingrediente que aún no se conoce: se descubre antes y se suelta
        if x not in conocidos and profundidad < 4:
            await elige_el(pg, x, R, profundidad + 1); await pg.evaluate(TOCA, ["el", x])
    await pg.evaluate(TOCA, ["el", a]); await pg.evaluate(TOCA, ["el", b])

async def lanza_solucion(pg, x, R):
    await pg.click("#goBtn"); await espera(pg, "document.getElementById('wheelBox').classList.contains('on')", que="se abre la rueda")
    if x["i"] >= 7: await pg.evaluate(TOCA, ["dir", x["dir"] if x["dir"] != "—" else "Medio"])
    await elige_el(pg, x["el"], R)
    if x.get("tipo"): await pg.evaluate(TOCA, ["tipo", x["tipo"]])
    else: await pg.evaluate("document.getElementById('cast').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true}))")

async def tutorial(pg, P, M):
    await espera(pg, f"{EST}.hada === {json.dumps(P['hola'])}", que="el hada saluda desde la jaula")
    comprueba(await pg.evaluate("document.querySelector('#hada canvas').width") > 140, "el hada habla desde su jaula (retrato con jaula)")
    await foto(pg, "tutorial: el hada en su jaula"); await toca_hada(pg)
    await espera(pg, "document.getElementById('cogerBtn').classList.contains('on')", que="aparece Coger")
    await pg.click("#cogerBtn", force=True)
    await espera(pg, f"{EST}.hada === {json.dumps(P['baston_cogido'])}"); await toca_hada(pg)
    await espera(pg, f"{EST}.hada === {json.dumps(P['rueda'])}"); await toca_hada(pg)
    for k, m in enumerate(M):
        await espera(pg, f"window.__tut() && window.__tut().k === {k} && document.getElementById('vName').textContent !== ''", que=f"monstruo {k + 1}")
        if k == 0:
            await espera(pg, f"{EST}.hada === {json.dumps(P['lee'])}"); await toca_hada(pg)
        await espera(pg, f"{EST}.hada === {json.dumps(P['m' + str(k + 1)])}", que=f"pista m{k + 1}")
        await pg.click("#goBtn"); await espera(pg, "document.getElementById('wheelBox').classList.contains('on')")
        if k == 0:
            await espera(pg, "document.getElementById('wheelHada').classList.contains('on')", que="el hada explica el haz")
            await pg.wait_for_timeout(300); await pg.click("#wheelHada")
        await pg.evaluate(TOCA, ["dir", m["alt"]]); await pg.evaluate("document.getElementById('cast').dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true}))")
        await espera(pg, f"{EST}.hada === {json.dumps(P['acierto'][k])}", que=f"acierto {k + 1}")
        if k == 2: await foto(pg, "tercer monstruo vencido")
        await toca_hada(pg)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto(URL); await pg.wait_for_function("window.__estado().cargado")
        T = await pg.evaluate("window.__textos()"); P, M = T["pasos"], T["monstruos"]
        V = await pg.evaluate("window.__villanos.map((v, i) => ({i, id: v.id, n: v.n, apodo: v.apodo, el: v.el, dir: v.dir, tipo: v.tipo || null, num: v.num || i + 1}))")
        R = await pg.evaluate("window.__recetas")

        # 1. intro, sin menú
        await espera(pg, f"{EST}.intro", que="sin partida, empieza la historia")
        comprueba((await estado(pg))["pantalla"] == "juego", "la primera vez no pasa por el menú")
        await foto(pg, "intro: las hadas en la plaza", 900)
        await pasa_relatos(pg, f"!{EST}.intro", fotos=[(lambda t, n: n == 3, "intro: llega la sombra")])
        await espera(pg, f"{EST}.modo === 'tut'", que="tras la intro, el tutorial")

        # 2. tutorial y 3. su final
        await tutorial(pg, P, M)
        await espera(pg, f"{EST}.cine !== null", que="la celebración del final del tutorial")
        await foto(pg, "fin del tutorial: éxito", 500)
        n = 0
        for _ in range(200):
            e = await estado(pg)
            if e["pantalla"] == "enMapa": break
            if e["cine"] is not None:
                n += 1
                if n == 2: await foto(pg, "la jaula se rompe", 0)
                if n == 3: await foto(pg, "El Hada de los Elementos, libre", 300)
                await pg.wait_for_timeout(450); await pg.click("#cineBtn")
            await pg.wait_for_timeout(150)
        comprueba((await estado(pg))["pantalla"] == "enMapa", "tras el hada libre, el mapa")
        comprueba((await pg.evaluate("window.__mapa()"))["avanza"] == 0, "el camino avanza de la plaza a la pradera")
        await foto(pg, "mapa: el camino avanza", 700)
        await espera(pg, "window.__mapa().fin", que="el trazo llega a la pradera"); await foto(pg, "mapa: en la pradera")
        pt = await pg.evaluate("window.__partida()")
        comprueba(pt and pt["tut"] and pt["hadas"] == ["ELEMENTOS"], f"partida guardada al acabar el tutorial ({pt and pt['hadas']})")
        await pg.click("#mapaBtn")

        # 4. el hada explica el menú
        await espera(pg, f"{EST}.pantalla === 'enMenu' && {EST}.guia !== null", que="el hada explica el menú")
        señalados = []
        for _ in range(20):
            e = await estado(pg)
            foco = await pg.evaluate("document.querySelector('.portada .foco')?.id || null")
            if foco and foco not in señalados:
                señalados.append(foco)
                if foco in ("grimBtn", "libroBtn"): await foto(pg, f"menú guiado: {foco[:-3]}")
            if await pg.evaluate("document.getElementById('menuHada').classList.contains('espera')"): break
            await pg.wait_for_timeout(350); await pg.mouse.click(W * 0.5, H * 0.2)
            await pg.wait_for_timeout(200)
        comprueba(señalados[-1:] == ["jugarBtn"] and "grimBtn" in señalados and "libroBtn" in señalados, f"señala el grimorio, el libro… y termina en Jugar ({señalados})")
        await foto(pg, "menú guiado: ¡a jugar!")
        await pg.click("#jugarBtn")

        # 5. los 55 villanos
        recargado = False
        for x in V:
            num = x["num"]
            for _ in range(200):                         # rótulo de fase y consejos del hada, si salen
                e = await estado(pg)
                if e["rotulo"]:
                    if not await pg.evaluate("document.getElementById('cartel').classList.contains('cierra')"):
                        l1, l2 = await pg.inner_text("#cL1"), await pg.inner_text("#cL2")
                        f = {1: 1, 11: 2, 26: 3}.get(num)
                        comprueba(f is not None and str(f) in l1 and l2 == T["fases"][f - 1]["nombre"], f"rótulo al empezar la fase en el {num}: «{l1}» / «{l2}»")
                        if num in (1, 11): await foto(pg, f"rótulo: {l1} · {l2}", 1300)
                        await pg.wait_for_timeout(600); await pg.click("#cartel")
                elif e["hada"] is not None: await toca_hada(pg)
                elif await pg.evaluate("!document.getElementById('goBtn').disabled") and e["num"] == num: break
                await pg.wait_for_timeout(150)
            e = await estado(pg)
            if not comprueba(e["num"] == num, f"villano {num} en pantalla (es el {e['num']})"): break
            apodo = x["apodo"] or "¿?"
            if not comprueba(e["nombre"] == apodo, f"{num}: en el bocadillo, el apodo «{apodo}» (es «{e['nombre']}»)"): pass
            if num == 1: await foto(pg, "villano 1: el apodo, sin descripción")
            await lanza_solucion(pg, x, R)
            ok = await espera(pg, "document.getElementById('msg').textContent.includes('puntos') || /Te ha|esquivas|escudo de luz/.test(document.getElementById('msg').textContent)", seg=25, que=f"resultado del {num}")
            m = await pg.inner_text("#msg")
            if not comprueba(ok and "puntos" in m, f"{num} {x['id']} cae con {x['dir']} {x['el']} {x['tipo'] or ''} | {m[:60]}"): break
            e = await estado(pg)
            comprueba(e["revela"] and x["n"] in e["nombre"], f"{num}: se revela el nombre real («{e['nombre']}»)")
            if num == 1: await foto(pg, "villano 1 vencido: ¡Era…!", 600)
            await pg.click("#goBtn")
            if num in (10, 25, 55):                      # hada liberada → mapa → rótulo
                vistos = await pasa_relatos(pg, f"{EST}.pantalla === 'enMapa'", fotos=[(lambda t, n: n == 1 and num == 10, "hada liberada (tras el 10)")])
                comprueba(len(vistos) >= 1, f"tras el {num}, la cinemática del hada con su texto ({vistos[:1]})")
                await espera(pg, "window.__mapa() && window.__mapa().fin", que="el camino avanza")
                if num == 10: await foto(pg, "mapa tras El Hado del Amor")
                await pg.click("#mapaBtn")
                if num == 10 and not recargado:          # recargar a mitad: la partida sigue desde el hada
                    await espera(pg, f"{EST}.rotulo")
                    await pg.reload(); await pg.wait_for_function("window.__estado().cargado"); await pg.wait_for_timeout(500)
                    e = await estado(pg)
                    pt = await pg.evaluate("window.__partida()")
                    comprueba(e["pantalla"] == "enMenu" and not e["intro"], "al recargar, el menú (no la intro)")
                    comprueba(pt["hadas"] == ["ELEMENTOS", "AMOR"] and len(pt["bestiario"]) == 10, f"partida guardada: {pt['hadas']}, {len(pt['bestiario'])} en el bestiario")
                    comprueba(await pg.inner_text("#jugarTxt") == "Seguir partida", "Jugar dice «Seguir partida»")
                    await foto(pg, "recargado: menú con la partida")
                    await pg.click("#jugarBtn"); recargado = True
        e = await estado(pg)
        comprueba(await pg.inner_text("#goBtn") == "Volver al menú", "al acabar el 55, el final del prototipo")
        await foto(pg, "final del prototipo")
        pt = await pg.evaluate("window.__partida()")
        comprueba(pt["hadas"] == ["ELEMENTOS", "AMOR", "HELADA", "SABORES"], f"hadas liberadas: {pt['hadas']}")
        comprueba(len(pt["bestiario"]) == len(V), f"bestiario: {len(pt['bestiario'])} de {len(V)}")
        comprueba(len(pt["hechizos"]) > 10, f"grimorio: {len(pt['hechizos'])} hechizos lanzados")
        await pg.click("#goBtn"); await espera(pg, f"{EST}.pantalla === 'enMenu'")
        for btn, nombre in [("libroBtn", "libro de cuentos"), ("grimBtn", "grimorio"), ("bestBtn", "bestiario")]:
            await pg.click("#" + btn); await espera(pg, f"{EST}.pantalla === 'enHoja'")
            comprueba(await pg.evaluate("document.getElementById('hojaPapel').children.length > 1"), f"{nombre}: tiene contenido")
            await foto(pg, nombre)
            if btn == "libroBtn":
                await pg.click("#hojaPapel button.fila"); await pg.wait_for_timeout(200); await foto(pg, "un cuento")
                await pg.click(".volverIndice")
            await pg.click("#hojaVolver"); await espera(pg, f"{EST}.pantalla === 'enMenu'")
        await pg.click("#mapaBtnM"); await espera(pg, f"{EST}.pantalla === 'enMapa'"); await foto(pg, "mapa desde el menú", 500)
        await pg.click("#mapaBtn")
        print("errores:", errs[:10])
        comprueba(not errs, "sin errores de consola")
        await b.close()

    # tira: 6 por fila
    w, h, cols = 195, 422, 6
    filas = (len(tira) + cols - 1) // cols
    o = Image.new("RGB", (cols * (w + 8) + 8, filas * (h + 30) + 8), (23, 18, 31)); d = ImageDraw.Draw(o)
    for k, (n, im) in enumerate(tira):
        x, y = 8 + (k % cols) * (w + 8), 8 + (k // cols) * (h + 30)
        d.text((x, y), f"{k + 1}. {n}"[:34], fill=(236, 235, 245))
        o.paste(im.resize((w, h), Image.LANCZOS), (x, y + 16))
    rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "primera_partida.png")
    print("tira:", rutas.REVISION / "primera_partida.png")
    print("\n" + ("TODO BIEN" if not malos else f"{len(malos)} FALLOS:\n  " + "\n  ".join(malos)))
    raise SystemExit(1 if malos else 0)

asyncio.run(main())
