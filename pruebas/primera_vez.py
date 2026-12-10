# La primera vez que se abre el juego, de principio a fin, con capturas de cada pantalla en build/revision/flujo_*.png:
# sin partida → historia → rótulo de la fase 1 → villano 1 con su apodo (sin el nombre real) → vencer a los 10 →
# celebración, hada liberada, fin del tutorial y explicación del menú → mapa (el camino avanza hasta la fase 2) → recargar → menú principal,
# grimorio, libro y bestiario → fase 2 desde el mapa → perder y volver al inicio de la fase.
import rutas
import asyncio, json, sys
from playwright.async_api import async_playwright

R = rutas.REVISION
fallos = []
def comprueba(cond, que):
    print(("OK  " if cond else "MAL ") + que)
    if not cond: fallos.append(que)

# qué parte de cada tramo de mapa.json tiene un paso dorado (#ffd84a) a menos de 5 px en el canvas
TRAMOS_EN_ORO = """tr => { const d = document.getElementById('cv').getContext('2d').getImageData(0, 0, 320, 288).data;
  const oro = (x, y) => { for (let j = -5; j <= 5; j++) for (let i = -5; i <= 5; i++){ const k = ((y + j) * 320 + x + i) * 4;
    if (d[k] === 0xff && d[k + 1] === 0xd8 && d[k + 2] === 0x4a) return true; } return false; };
  return tr.map(t => { const m = t.slice(2, -2); return m.filter(([x, y]) => oro(x, y)).length / m.length; }); }"""

async def main():
    R.mkdir(parents=True, exist_ok=True)
    textos = json.loads((rutas.DATOS / "villanos_textos.json").read_text())
    reglas = json.loads((rutas.DATOS / "villanos_reglas.json").read_text())
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 420, "height": 860}); pg = await ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        modo = lambda: pg.evaluate("document.getElementById('caja').dataset.modo")
        foto = lambda n: pg.screenshot(path=str(R / f"flujo_{n}.png"), full_page=True)
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_timeout(700)
        comprueba(await pg.evaluate("localStorage.getItem('mago-partida')") is None, "empieza sin partida guardada")

        # historia
        comprueba(await modo() == "historia", "sin partida, empieza con la historia")
        # una captura por viñeta; en la de Grisaldo, también cuando sale del humo y cuando se apaga al pasar
        intro = json.loads((rutas.DATOS / "historia.json").read_text()).get("intro", [])
        hay_raptor = (rutas.SPRITES_HD / "RAPTOR.png").exists()
        n = 0
        while await modo() == "historia":
            texto = await pg.inner_text("#pCab")
            if hay_raptor and "Grisaldo" in texto:
                await pg.wait_for_timeout(400); await foto(f"01_historia_{n + 1}a_grisaldo_entra")
                comprueba(await pg.evaluate("window.__raptor()"), "Grisaldo sale en su viñeta")
                await pg.wait_for_timeout(1200); await foto(f"01_historia_{n + 1}")
                await pg.click("#pBtns button"); await pg.wait_for_timeout(350); await foto(f"01_historia_{n + 1}b_grisaldo_sale")
                await pg.wait_for_timeout(700)
                comprueba(not await pg.evaluate("window.__raptor()"), "y se va al pasar de viñeta")
            else:
                await pg.wait_for_timeout(300); await foto(f"01_historia_{n + 1}")
                await pg.click("#pBtns button"); await pg.wait_for_timeout(250)
            n += 1
        comprueba(n == len(intro), f"viñetas de la intro: {n}")

        # rótulo de la fase 1
        comprueba(await modo() == "rotulo", "rótulo antes del villano 1")
        await pg.wait_for_timeout(900); await foto("02_rotulo_fase1")
        comprueba("Fase 1" in await pg.inner_text("#rotNum"), "el rótulo dice «Fase 1»")
        await pg.wait_for_timeout(2000)

        # villano 1: apodo y sin nombre real ni descripción
        comprueba(await modo() == "combate", "tras el rótulo, el combate")
        t1 = textos[reglas[0]["id"]]
        nombre = await pg.inner_text("#vName")
        comprueba(nombre == t1.get("apodo", t1["n"]), f"el villano 1 se ve con su apodo: «{nombre}»")
        if t1.get("apodo"): comprueba(t1["n"] not in await pg.inner_text("#combate"), "el nombre real no se ve mientras luchas")
        else: print("    (aviso: el villano 1 aún no tiene apodo en villanos_textos.json)")
        comprueba(await pg.locator("#vLook").count() == 0, "sin línea de descripción en combate")
        comprueba(await pg.is_hidden("#menuBtn"), "sin botón de menú en el tutorial")
        await foto("03_villano1")

        # vencer a los 10
        for k in range(10):
            await pg.evaluate("window.__resuelve()")
            for _ in range(60):
                await pg.wait_for_timeout(200)
                m = await pg.inner_text("#msg")
                if "puntos" in m or "Te ha" in m: break
            t = textos[reglas[k]["id"]]
            comprueba("puntos" in m and f"{t['n']}!" in m and "¡Era" in m, f"villano {k + 1} vencido y descubierto: {m[:60]}")
            comprueba(await pg.inner_text("#vName") == t["n"], f"  al vencerlo se ve su nombre real")
            if k == 0: await foto("04_vencido")
            if k < 9: await pg.click("#goBtn"); await pg.wait_for_timeout(300)

        # celebración, hada, fin del tutorial y guía del menú
        await pg.wait_for_timeout(1700)
        comprueba(await modo() == "celebra", "animación de éxito al vencer al 10")
        for k in "abc":                                # tres momentos de la celebración
            await pg.wait_for_timeout(900); await foto("05_celebracion_" + k)
        await pg.wait_for_selector("#cine.on", timeout=15000); await pg.wait_for_timeout(600)
        comprueba(await pg.inner_text("#cineEtq") == "¡Liberada!", "el hada sale «¡Liberada!»")
        comprueba(await pg.inner_text("#cineNombre") == "El Hada de los Elementos", "es El Hada de los Elementos")
        await foto("06_hada_liberada")
        comprueba(await pg.evaluate("JSON.parse(localStorage.getItem('mago-partida')).hadas.includes(0)"), "la partida se guarda en el hada")
        await pg.click("#cineBtn"); await pg.wait_for_timeout(400)
        await foto("07_fin_tutorial")
        await pg.click("#pBtns button"); await pg.wait_for_timeout(300)
        for k, clave in enumerate(["mapa", "grimorio", "libro", "bestiario"]):
            comprueba(await pg.locator(f'button.foco[data-m="{clave}"]').count() == 1, f"guía del menú: resalta {clave}")
            await foto(f"08_guia_{k + 1}_{clave}")
            await pg.click("#guiaSig"); await pg.wait_for_timeout(250)
        comprueba(await modo() == "mapa", "la guía termina en el mapa")
        await pg.wait_for_timeout(1300); await foto("09a_mapa_avanza")      # el camino avanza por el tramo hasta la fase 2
        await pg.wait_for_timeout(2600); await foto("09_mapa")
        if (rutas.SPRITES_HD / "RAPTOR.png").exists(): comprueba(await pg.evaluate("window.__raptorMapa()"), "Grisaldo, en pequeño junto a la última fase del mapa")
        oro = await pg.evaluate(TRAMOS_EN_ORO, json.loads((rutas.RAIZ / "assets/ui/mapa.json").read_text())["tramos"])
        print("    pasos dorados junto a cada tramo:", oro)
        comprueba(oro[0] >= 0.75 and all(x == 0 for x in oro[1:]), "el camino dorado sigue el tramo 1 → 2 y solo ese")
        comprueba(await pg.is_disabled("#fase3") and "próximamente" in (await pg.inner_text("#fase3")).lower(), "la fase 4 sale «Próximamente»")
        comprueba(not await pg.is_disabled("#fase1"), "la fase 2 se puede jugar")

        # recargar: menú principal
        await pg.reload(); await pg.wait_for_timeout(700)
        comprueba(await modo() == "menu", "al volver a abrir, el menú principal")
        await foto("10_menu")
        for clave, n_ in [("grimorio", "11_grimorio"), ("libro", "12_libro"), ("bestiario", "13_bestiario")]:
            await pg.click(f'button[data-m="{clave}"]'); await pg.wait_for_timeout(300)
            comprueba(await modo() == clave, f"se abre el {clave}")
            await foto(n_)
            if clave == "bestiario": comprueba(await pg.locator(".lista li").count() == 10, "el bestiario tiene los 10 vencidos")
            if clave == "libro" and await pg.locator("#pBtns button").count() > 1:
                await pg.click("#pBtns button"); await pg.wait_for_timeout(250); await foto("12b_cuento")
                await pg.click("#pBtns button"); await pg.wait_for_timeout(250)
            await pg.click("#pBtns button >> text=Volver al menú"); await pg.wait_for_timeout(250)

        # fase 2 desde el mapa, perder y volver al inicio de la fase
        await pg.click('button[data-m="mapa"]'); await pg.wait_for_timeout(300)
        await pg.click("#fase1"); await pg.wait_for_timeout(900)
        comprueba(await modo() == "rotulo" and "Fase 2" in await pg.inner_text("#rotNum"), "al elegir la fase 2, su rótulo")
        await foto("14_rotulo_fase2")
        await pg.wait_for_timeout(2000)
        comprueba(await pg.inner_text("#nVill") == "11", "la fase 2 empieza en el villano 11")
        await pg.evaluate("window.__resuelve()"); await pg.wait_for_timeout(6000); await pg.click("#goBtn"); await pg.wait_for_timeout(300)
        for _ in range(3):
            await pg.evaluate("window.__fallo('Luz')")
            await pg.wait_for_timeout(500)
            await pg.wait_for_function("!document.getElementById('goBtn').disabled", timeout=15000)
        comprueba(await pg.inner_text("#goBtn") == "Volver al inicio de la fase", "al perder: volver al inicio de la fase")
        await foto("15_derrota")
        await pg.click("#goBtn"); await pg.wait_for_timeout(300)
        comprueba(await pg.inner_text("#nVill") == "11", "y vuelves al villano 11")

        print("errores de consola:", errs)
        if errs: fallos.append("errores de consola")
        await b.close()
    print("capturas en", R)
    print("RESULTADO:", "todo bien" if not fallos else f"{len(fallos)} fallos: {fallos}")
    sys.exit(1 if fallos else 0)
asyncio.run(main())
