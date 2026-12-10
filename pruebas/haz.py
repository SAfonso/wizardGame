# El haz del tiempo de la rueda: un aro de luz sobre el borde exterior que se CONSUME (Sergio, 9-dic: «un círculo que,
# en vez de irse haciendo, va marcha atrás»), y desde el 9-dic en el sentido de las agujas del reloj («al revés, de
# derecha a izquierda»). Villano 26 (los tres anillos), con «Alto» y «Arena» elegidos.
# Uso: herramientas/py pruebas/haz.py
#   -> build/revision/haz_cuenta.png (lleno · 2/3 · 1/3 · casi agotado), haz_tira.png y haz_tira.gif (12 fotogramas cada
#      50 ms en el último tercio), haz_quieto.png (con prefers-reduced-motion) y haz_tutorial.png (la rueda reducida).
# Comprueba:
#  - que el arco empieza lleno, que su punta retrocede con el tiempo (nunca crece) y que llega a 0 al agotarse, justo
#    cuando la rueda se cierra por tiempo;
#  - que la banda irregular ondula alrededor del radio del aro (la media del desvío, < 1 px);
#  - que en el último tercio cambia de color (hacia naranja-rojo) y suelta chispas en la punta;
#  - que los tiempos siguen siendo 15 s (y el límite de la altura, en el mismo instante que antes);
#  - con movimiento reducido: arco liso que se acorta, sin parpadeo, chispas ni ceniza;
#  - en el tutorial, el mismo aro en la rueda reducida.
# El reloj de la página va parado: el haz avanza solo cuando lo pedimos.
import rutas
import asyncio, math
from playwright.async_api import async_playwright
from PIL import Image

VILLANO = 25           # índice del villano 26, el primero con anillo de tipos
TOCA = """([a, x]) => { const t = document.querySelector(`#wheel [data-${a}="${x}"]`);
  t.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); }"""
# lo que queda de arco (0–1), medido en el dibujo: el ángulo de la punta de la banda (o 1 si está cerrada)
ARCO = """() => { const p = document.getElementById('beamArc'); if (!p) return null; const d = p.getAttribute('d') || '';
  if (/Z$/.test(d) || /A[^A]*A/.test(d)) return 1; const n = (d.match(/-?[\\d.]+/g) || []).map(Number); if (n.length < 4) return 0;
  const x = n[n.length - 2], y = n[n.length - 1]; let a = Math.atan2(x, -y); if (a < 0) a += 2 * Math.PI; return a / (2 * Math.PI); }"""
# dónde se ve la punta que se consume, en la pantalla (el aro va reflejado en espejo si window.__haz().horario)
PUNTA = """() => { const p = document.getElementById('beamArc'), d = p.getAttribute('d') || ''; const n = (d.match(/-?[\\d.]+/g) || []).map(Number);
  if (n.length < 4) return null; const s = window.__haz().horario ? -1 : 1; return [s * n[n.length - 2], n[n.length - 1]]; }"""
MEDIA = """() => { const r = window.__haz().r, n = document.getElementById('beamArc').getAttribute('d').match(/-?[\\d.]+/g).map(Number);
  let s = 0; for (let k = 0; k < n.length; k += 2) s += Math.hypot(n[k], n[k+1]) - r; return s / (n.length / 2); }"""
ESTADO = """() => ({q: window.__haz().q, color: document.getElementById('beamArc').getAttribute('stroke'),
  chispas: (document.getElementById('beamChispas').getAttribute('d') || '').length, ceniza: (document.getElementById('beamCeniza').getAttribute('d') || '').length,
  op: document.getElementById('haz').getAttribute('opacity') || '1', abierta: document.getElementById('wheelBox').classList.contains('on')})"""
DUR = 15000
malos = []

def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)

async def abre(pg, villano=VILLANO):
    await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", villano)
    await pg.clock.run_for(50); await pg.click("#goBtn"); await pg.clock.run_for(20)

def junta(ims, nombre, cols=None):
    cols = cols or len(ims); filas = (len(ims) + cols - 1) // cols
    w, h = ims[0].size; o = Image.new("RGB", (cols * w + 8 * (cols - 1), filas * h + 8 * (filas - 1)), (12, 10, 24))
    for k, im in enumerate(ims): o.paste(im, ((k % cols) * (w + 8), (k // cols) * (h + 8)))
    o.save(rutas.REVISION / nombre); return o

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 460, "height": 760}, device_scale_factor=2)
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(800)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        rutas.REVISION.mkdir(parents=True, exist_ok=True)
        rueda = pg.locator(".wheelIn")

        async def foto(nombre=None):
            await pg.wait_for_timeout(60)
            f = rutas.REVISION / (nombre or "haz_f.png"); await rueda.screenshot(path=str(f)); im = Image.open(f).convert("RGB")
            if not nombre: f.unlink()
            return im

        # 1) sin elegir altura: se acaba en el mismo instante que antes (cuando el haz que crecía pasaba el anillo de alturas)
        await abre(pg)
        lim = await pg.evaluate("(80 - 40) / (196 - 40)") * DUR
        await pg.clock.run_for(int(lim) - 300)
        comprueba(await pg.evaluate("document.getElementById('wheelBox').classList.contains('on')"), "sin altura: la rueda sigue abierta justo antes del límite")
        await pg.clock.run_for(600)
        comprueba(not await pg.evaluate("document.getElementById('wheelBox').classList.contains('on')"), f"sin altura: se acaba a los {lim/1000:.1f} s, como antes")

        # 2) con altura y elemento: el arco se consume hasta 0
        await pg.reload(); await pg.wait_for_timeout(300)
        await abre(pg)
        comprueba(await pg.evaluate(ARCO) >= 0.995, "al abrir la rueda, el aro está lleno")
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        cuenta, medidas, t = [], [], 20
        for objetivo, nombre in [(0.0, "lleno"), (1/3, "2/3"), (2/3, "1/3"), (0.965, "casi agotado")]:
            await pg.clock.run_for(max(1, int(objetivo * DUR) - t)); t = max(t, int(objetivo * DUR))
            cuenta.append(await foto())
            print(f"  {nombre}: queda {await pg.evaluate('window.__haz().q'):.3f}, arco dibujado {await pg.evaluate(ARCO):.3f}")
        junta(cuenta, "haz_cuenta.png")
        # sentido (Sergio, 9-dic: «al revés, de derecha a izquierda»): la punta que se consume va en el sentido de las
        # agujas del reloj: a 3/4 está a la derecha y, cruzando por abajo, va de derecha a izquierda
        await pg.click("#cancelBtn"); await pg.click("#goBtn"); await pg.clock.run_for(20)
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        puntas = {}
        for q in (0.9, 0.75, 0.55, 0.45, 0.25, 0.1):
            await pg.clock.run_for(int((1 - q) * DUR)); puntas[q] = await pg.evaluate(PUNTA)
            await pg.click("#cancelBtn"); await pg.click("#goBtn"); await pg.clock.run_for(20)
            await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        print("  punta (x, y) según lo que queda:", {q: [round(c) for c in p] for q, p in puntas.items()})
        comprueba(puntas[0.75][0] > 0 and puntas[0.25][0] < 0, "la punta baja por la derecha y sube por la izquierda (sentido de las agujas)")
        comprueba(puntas[0.55][0] > puntas[0.45][0] and puntas[0.55][1] > 0, "por abajo, la punta va de derecha a izquierda")
        comprueba(puntas[0.9][1] < 0 and puntas[0.9][0] > 0 and puntas[0.1][0] < 0, "arriba: empieza a gastarse por la derecha y lo último que queda está a la izquierda")
        # el arco nunca crece y sigue al tiempo, a lo largo de todo el recorrido (de nuevo, abriendo otra vez)
        await pg.click("#cancelBtn"); await pg.click("#goBtn"); await pg.clock.run_for(20)
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        prev, sube, desfase, peor, tercio = 2, 0, 0, 0, None
        for k in range(150):
            a = await pg.evaluate(ARCO); e = await pg.evaluate(ESTADO)
            if not e["abierta"]: break
            if a > prev + 0.002: sube += 1
            desfase = max(desfase, abs(a - e["q"])) if e["q"] < 0.999 else desfase
            if 0.05 < e["q"] < 0.95: peor = max(peor, abs(await pg.evaluate(MEDIA)))
            if e["q"] < 0.2 and tercio is None: tercio = e
            prev = a; await pg.clock.run_for(100)
        comprueba(sube == 0, "la punta del arco solo retrocede (nunca crece)")
        comprueba(desfase < 0.03, f"el arco dibujado sigue al tiempo que queda (desfase máximo {desfase:.3f})")
        comprueba(peor < 1, f"la banda ondula alrededor del radio del aro (desvío medio máximo {peor:.2f} px)")
        comprueba(tercio and tercio["color"] != "#ffd84a" and tercio["chispas"] > 0, f"en el último tercio cambia de color y suelta chispas ({tercio and tercio['color']})")
        for _ in range(40):
            if not await pg.evaluate("document.getElementById('wheelBox').classList.contains('on')"): break
            await pg.clock.run_for(50)
        q = await pg.evaluate("window.__haz().q")
        comprueba(q == 0 and not await pg.evaluate("document.getElementById('wheelBox').classList.contains('on')"), f"al agotarse el tiempo el arco llega a 0 y la rueda se cierra (queda {q})")
        comprueba(await pg.evaluate(ARCO) == 0, "el arco dibujado queda en 0")

        # 3) tira del último tercio (parpadeo, temblor y chispas)
        for _ in range(200):
            if await pg.evaluate("!document.getElementById('goBtn').disabled"): break
            await pg.clock.run_for(100)
        await pg.click("#goBtn"); await pg.clock.run_for(20)
        await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        await pg.clock.run_for(int(DUR * 0.8))
        fots = []
        for _ in range(12):
            im = await foto(); fots.append(im.resize((im.width // 2, im.height // 2), Image.LANCZOS)); await pg.clock.run_for(50)
        junta(fots, "haz_tira.png", cols=6)
        fots[0].save(rutas.REVISION / "haz_tira.gif", save_all=True, append_images=fots[1:], duration=50, loop=0)
        await pg.click("#cancelBtn")

        # 4) movimiento reducido: arco liso que se acorta, sin parpadeo, chispas ni ceniza
        await pg.emulate_media(reduced_motion="reduce"); await pg.reload(); await pg.wait_for_timeout(300)
        await abre(pg); await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        n, prev, sube = 0, 2, 0
        for _ in range(100):
            await pg.clock.run_for(100); e = await pg.evaluate(ESTADO); a = await pg.evaluate(ARCO)
            if not e["abierta"]: break
            n += (e["chispas"] > 0) + (e["ceniza"] > 0) + (e["op"] != "1"); sube += a > prev + 0.002; prev = a
        comprueba(n == 0 and sube == 0, f"con movimiento reducido el arco se acorta sin parpadeo, chispas ni ceniza ({n})")
        await pg.click("#cancelBtn") if await pg.evaluate("document.getElementById('wheelBox').classList.contains('on')") else None
        await pg.click("#goBtn"); await pg.clock.run_for(20); await pg.evaluate(TOCA, ["dir", "Alto"]); await pg.evaluate(TOCA, ["el", "Arena"])
        await pg.clock.run_for(9000); await foto("haz_quieto.png")
        comprueba(not errs, f"sin errores de consola {errs[:3]}")
        await b.close()

    # 5) el tutorial, sin reloj parado: (intro saltada) → … → la rueda reducida; el aro se consume igual
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto((rutas.BUILD / "index.html").as_uri()); await pg.wait_for_function("window.__estado().cargado")
        P = await pg.evaluate("window.__textos().pasos")
        async def dice(c): await pg.wait_for_function(f"window.__estado().hada === {repr(P[c])}", timeout=15000)
        async def toca(): await pg.wait_for_timeout(320); await pg.click("#hada")
        await pg.wait_for_function("window.__estado().intro"); await pg.click("#saltarBtn")   # sin partida: la intro, que se salta
        await dice("hola"); await toca()
        await pg.wait_for_function("document.getElementById('cogerBtn').classList.contains('on')", timeout=15000)
        await pg.click("#cogerBtn", force=True); await dice("baston_cogido"); await toca(); await dice("rueda"); await toca()
        await dice("lee"); await toca()
        await pg.wait_for_function("!document.getElementById('goBtn').disabled"); await pg.click("#goBtn")
        await pg.wait_for_function("document.getElementById('wheelHada').classList.contains('on')")
        await pg.wait_for_timeout(350); await pg.click("#wheelHada")
        await pg.wait_for_timeout(2500)
        a1 = await pg.evaluate(ARCO); await pg.wait_for_timeout(2500); a2 = await pg.evaluate(ARCO)
        comprueba(0 < a2 < a1 < 1, f"tutorial: el aro de la rueda reducida se consume ({a1:.2f} → {a2:.2f})")
        await pg.locator(".wheelIn").screenshot(path=str(rutas.REVISION / "haz_tutorial.png"))
        comprueba(not errs, f"tutorial: sin errores de consola {errs[:3]}")
        await b.close()
    print("\n" + ("TODO BIEN" if not malos else f"{len(malos)} FALLOS:\n  " + "\n  ".join(malos)))
    raise SystemExit(1 if malos else 0)

asyncio.run(main())
