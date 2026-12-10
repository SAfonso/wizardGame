# Recorre el tutorial entero como un jugador nuevo (sin partida guardada: empieza con la intro, que se salta) → hola desde
# la jaula → cae el bastón → Coger → rueda → los tres monstruos (con un fallo en el primero y con el haz explicado la
# primera vez) → la jaula se rompe → mapa → el hada explica el menú → Jugar → rótulo de la fase 1 → villano 1 con el
# consejo de los elementos. Después comprueba que, con la partida guardada, se abre el menú, Jugar va directo al villano 1
# y el consejo no se repite.
# Comprueba también que el tutorial va en la plaza (F0) y que el Trasgo del molinillo vuela y mueve la hélice.
# Saca la tira de los pasos en build/revision/tutorial.png.
import rutas
import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

malos, tira = [], []

def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)

async def espera(pg, cond, seg=12, que=""):
    for _ in range(int(seg * 10)):
        if await pg.evaluate(cond): return True
        await pg.wait_for_timeout(100)
    comprueba(False, "se queda esperando: " + (que or cond)); return False

async def foto(pg, nombre):
    await pg.wait_for_timeout(250)
    tira.append((nombre, Image.open(__import__("io").BytesIO(await pg.screenshot())).convert("RGB")))

HADA = "window.__estado().hada"
async def hada_dice(pg, clave, P):
    txt = P.get(clave, clave)
    await espera(pg, f"{HADA} === {json.dumps(txt)}", que="el hada dice " + str(clave)[:40])

async def toca_hada(pg):
    await pg.wait_for_timeout(300); await pg.click("#hada")

async def ataca(pg, alt, primera=False):
    await pg.click("#goBtn"); await espera(pg, "document.getElementById('wheelBox').classList.contains('on')")
    if primera:
        await espera(pg, "document.getElementById('wheelHada').classList.contains('on')", que="el hada explica el haz")
        await foto(pg, "la primera vez, el hada explica el haz")
        await pg.wait_for_timeout(300); await pg.click("#wheelHada")
    await pg.click(f"#wheel [data-dir={alt}]")
    if primera: await foto(pg, f"rueda reducida: {alt} elegido")
    await pg.click("#cast")

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_timeout(800)
        P = json.loads((rutas.DATOS / "tutorial.json").read_text())["pasos"] if (rutas.DATOS / "tutorial.json").exists() else None
        if P is None: P = await pg.evaluate("window.__textos().pasos")
        M = await pg.evaluate("window.__textos().monstruos")
        await espera(pg, "window.__estado().intro", que="sin partida, arranca la intro")
        await foto(pg, "intro")
        await pg.click("#saltarBtn")
        await espera(pg, "window.__estado().modo === 'tut'", que="Saltar lleva al tutorial")
        await hada_dice(pg, "hola", P); await foto(pg, "hola"); await toca_hada(pg)
        await espera(pg, "document.getElementById('cogerBtn').classList.contains('on')", que="aparece el botón Coger")
        comprueba(await pg.evaluate(HADA) == P["baston"], "el hada pide coger el bastón")
        await foto(pg, "cae el bastón: botón Coger")
        await pg.click("#cogerBtn", force=True)
        await hada_dice(pg, "baston_cogido", P)
        comprueba(await pg.evaluate("window.__tut().baston"), "el mago tiene el bastón")
        await foto(pg, "bastón cogido"); await toca_hada(pg)
        await hada_dice(pg, "rueda", P); await foto(pg, "la rueda"); await toca_hada(pg)
        for k, m in enumerate(M):
            await espera(pg, f"window.__tut() && window.__tut().k === {k} && document.getElementById('vName').textContent !== ''", que=f"aparece el monstruo {k + 1}")
            comprueba(await pg.evaluate("window.__tut().alt") == m["alt"], f"monstruo {k + 1} ({m.get('apodo') or m['n']}) se vence {m['alt']}")
            if k == 0:
                comprueba(await pg.evaluate("window.__estado().fondo") == 0, "el tutorial va en la plaza (F0)")
                comprueba(await pg.evaluate("window.__tut().pos") == "A", f"{m['n']} vuela (pos A)")
                vistos = set()
                for _ in range(12):
                    vistos.add(await pg.evaluate("window.__tut().img")); await pg.wait_for_timeout(60)
                comprueba(vistos == {"a", "b"}, f"{m['n']}: alterna TUT1 y TUT1_b (hélice) ({sorted(vistos)})")
            if k == 0:
                await hada_dice(pg, "lee", P); await foto(pg, "lee: la pista del monstruo"); await toca_hada(pg)
            await hada_dice(pg, f"m{k + 1}", P)
            if k == 0:
                await foto(pg, "pista del hada (m1)")
                mal = "Bajo" if m["alt"] != "Bajo" else "Alto"
                await ataca(pg, mal, primera=True)
                await hada_dice(pg, "fallo", P)
                comprueba(await pg.evaluate("window.__estado().modo") == "tut" and await pg.evaluate("window.__tut().k") == 0, "al fallar no se pierde: sigue el mismo monstruo")
                comprueba("«" in await pg.inner_text("#msg"), "el monstruo reacciona al fallo")
                await foto(pg, "fallo: reacción y ánimo del hada")
            await ataca(pg, m["alt"])
            await hada_dice(pg, P["acierto"][k], P)
            if k == 0: await foto(pg, "acierto (luz mágica)")
            await toca_hada(pg)
        for _ in range(120):                              # éxito, la jaula se rompe, el hada libre: hasta el mapa
            e = await pg.evaluate("window.__estado()")
            if e["pantalla"] == "enMapa": break
            if e["cine"] is not None: await pg.wait_for_timeout(400); await pg.click("#cineBtn")
            await pg.wait_for_timeout(200)
        await foto(pg, "mapa"); await pg.click("#mapaBtn")
        await espera(pg, "window.__estado().guia !== null", que="el hada explica el menú")
        await foto(pg, "el hada explica el menú")
        for _ in range(12):
            if await pg.evaluate("document.getElementById('menuHada').classList.contains('espera')"): break
            await pg.wait_for_timeout(350); await pg.mouse.click(200, 150)
        await pg.click("#jugarBtn")
        await espera(pg, "window.__estado().rotulo", que="rótulo de la fase 1"); await pg.wait_for_timeout(700); await pg.click("#cartel")
        await espera(pg, "window.__estado().modo === 'juego' && window.__estado().num === 1", que="tras el tutorial empieza el villano 1")
        await hada_dice(pg, "consejo_elementos", P)
        comprueba(await pg.evaluate("document.getElementById('goBtn').disabled"), "con el consejo abierto no se ataca")
        comprueba(await pg.inner_text("#score") == "0", "el tutorial no suma puntos")
        comprueba(await pg.evaluate("window.__estado().fondo") == 1, "villano 1 en la pradera (F1)")
        await foto(pg, "villano 1 con el consejo de los elementos"); await toca_hada(pg)
        await espera(pg, "!document.getElementById('goBtn').disabled && window.__estado().hada === null", que="el consejo se cierra tocando")
        comprueba((await pg.evaluate("JSON.parse(localStorage.getItem('mago-partida'))"))["tut"], "queda guardada la partida con el tutorial hecho")

        # con el tutorial visto: Jugar va directo a la partida, y el consejo ya no sale
        await pg.reload(); await pg.wait_for_timeout(600)
        comprueba(await pg.evaluate("window.__estado().modo") == "menu", "con partida guardada, se abre el menú")
        await pg.click("#jugarBtn"); await espera(pg, "window.__estado().rotulo"); await pg.wait_for_timeout(600); await pg.click("#cartel"); await pg.wait_for_timeout(700)
        e = await pg.evaluate("window.__estado()")
        comprueba(e["modo"] == "juego" and e["num"] == 1, "con la partida guardada, Jugar va directo al villano 1")
        comprueba(e["hada"] is None, "el consejo de los elementos no se repite")
        # el botón Tutorial lo vuelve a empezar
        await pg.click("#menuBtn"); await pg.click("#tutBtn")
        await hada_dice(pg, "hola", P)
        comprueba(True, "Tutorial lo repite desde el principio")
        await pg.click("#menuBtn")
        comprueba(await pg.evaluate("window.__estado().modo") == "menu", "Menú vuelve a la portada")
        print("errores:", errs[:10])
        if errs: malos.append("errores de consola")
        await b.close()

    # tira: 4 por fila, a la mitad
    w, h = 210, 430
    filas = (len(tira) + 3) // 4
    o = Image.new("RGB", (4 * (w + 8) + 8, filas * (h + 30) + 8), (23, 18, 31)); d = ImageDraw.Draw(o)
    for k, (n, im) in enumerate(tira):
        x, y = 8 + (k % 4) * (w + 8), 8 + (k // 4) * (h + 30)
        d.text((x, y), f"{k + 1}. {n}", fill=(236, 235, 245))
        o.paste(im.resize((w, h), Image.LANCZOS), (x, y + 16))
    rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "tutorial.png")
    print("tira:", rutas.REVISION / "tutorial.png")
    print("fallidos:", malos)
asyncio.run(main())
