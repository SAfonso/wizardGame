# Fondos por fase y rótulo de fase.
# - Cada villano sale con el fondo de su fase: 1–10 F1, 11–25 F2, 26–55 F3 (56+ F4).
# - Al vencer al 10 y al 25 ya no sale el cartel de «fase superada» (va fundido en la cinemática del hada): «Continuar» →
#   hada liberada (con «¡Fase N superada!» encima de su nombre) → mapa → rótulo de la fase nueva («Fase N» y su nombre), ya
#   con el fondo nuevo; al tocarlo se enrolla y aparece el primer villano. Con otro villano no sale nada de eso.
# Saca build/revision/fases.png: los fondos en juego (con villanos voladores y un efecto encima) y el cartel animándose.
import rutas
import asyncio, io, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

malos = []
def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)

TW, TH = 200, 410                                   # cada foto de la tira (la pantalla vertical de 420×860)
fase = lambda n: 1 if n <= 10 else 2 if n <= 25 else 3 if n <= 55 else 4

async def lienzo(pg):
    return Image.open(io.BytesIO(await pg.locator("#screen").screenshot())).convert("RGB").resize((TW, TH), Image.LANCZOS)

async def pantalla(pg):
    return Image.open(io.BytesIO(await pg.locator("#screen").screenshot())).convert("RGB").resize((TW, TH), Image.LANCZOS)

async def elige(pg, i):
    await pg.evaluate("i => { const o = document.getElementById('devSel'); o.value = i; document.getElementById('devGo').click(); }", i)
    await pg.wait_for_timeout(120)

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 420, "height": 860})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(700)
        V = await pg.evaluate("window.__villanos.map((x, k) => [x.num || k + 1, x.id, x.pos])")
        T = await pg.evaluate("window.__textos()")
        mal = []
        for i, (n, vid, pos) in enumerate(V):
            await elige(pg, i)
            f = await pg.evaluate("window.__estado().fondo")
            if f != fase(n): mal.append((n, vid, f))
        comprueba(not mal, f"fondo correcto en los {len(V)} villanos" + (f": fallan {mal}" if mal else ""))

        # fondos en juego: un villano volador de cada fase y un ataque encima
        fondos = []
        for i, f4 in [(7, False), (12, False), (26, False), (54, True)]:
            await elige(pg, i)
            if f4: await pg.evaluate("window.__fondo(4)")
            await pg.wait_for_timeout(200)
            n, vid, pos = V[i]
            fondos.append((f"F{4 if f4 else fase(n)} · {n} {vid} ({pos})", await lienzo(pg)))
        for i in (12, 26):                               # un hechizo en vuelo sobre el fondo, contra un volador
            sol = await pg.evaluate(f"(() => {{ const x = window.__villanos[{i}]; return [x.el, x.dir === '—' ? 'Medio' : x.dir, x.tipo || null]; }})()")
            await pg.evaluate(f"window.__prueba({i}, {json.dumps(sol[0])}, {json.dumps(sol[1])}, {json.dumps(sol[2])})")
            await pg.wait_for_timeout(800)
            fondos.append((f"{V[i][0]} {V[i][1]}: {sol[0]} {sol[1]} en vuelo", await lienzo(pg)))
            await pg.wait_for_timeout(6000)

        # el rótulo: sale al empezar cada fase, tras el hada y el mapa; con los demás villanos, nada
        cartel = []
        for i in (9, 24, 10):
            n = V[i][0]; fin = n in (10, 25)
            await elige(pg, i); await pg.evaluate("window.__probarSol()")
            for _ in range(80):
                await pg.wait_for_timeout(150)
                if "puntos" in await pg.inner_text("#msg"): break
            await pg.wait_for_timeout(150)
            comprueba(not await pg.evaluate("window.__estado().cartel"), f"sin cartel de «fase superada» al vencer al {n}")
            boton = await pg.inner_text("#goBtn")
            if not fin:
                comprueba(boton == "Siguiente villano", f"tras el {n}, «Siguiente villano» ({boton})"); continue
            k = {10: 1, 25: 2}[n]
            comprueba(boton == "Continuar", f"tras el {n}, «Continuar» hacia el hada ({boton})")
            await pg.click("#goBtn")
            await pg.wait_for_function("window.__estado().cine !== null", timeout=15000)
            uno = await pg.inner_text("#cine1")
            comprueba(uno == T["cartel"]["superada"].replace("{n}", str(k)), f"  la cinemática dice «{uno}»")
            if n == 10: cartel.append(("hada: fase superada", await pantalla(pg), 0))
            for _ in range(60):
                if (await pg.evaluate("window.__estado()"))["pantalla"] == "enMapa": break
                if await pg.evaluate("window.__estado().cine !== null"): await pg.wait_for_timeout(350); await pg.click("#cineBtn")
                await pg.wait_for_timeout(200)
            comprueba((await pg.evaluate("window.__estado()"))["pantalla"] == "enMapa", f"  tras el hada, el mapa ({n})")
            await pg.wait_for_function("window.__mapa().fin", timeout=8000); await pg.click("#mapaBtn")
            await pg.wait_for_function("window.__estado().rotulo", timeout=8000)
            e = await pg.evaluate("window.__estado()")
            l1, l2 = await pg.inner_text("#cL1"), await pg.inner_text("#cL2")
            comprueba(l1 == f"Fase {k + 1}" and l2 == T["fases"][k]["nombre"], f"  rótulo: «{l1}» / «{l2}»")
            comprueba(e["fondo"] == k + 1, f"  con el fondo nuevo F{k + 1} (es F{e['fondo']})")
            comprueba(await pg.evaluate("document.getElementById('goBtn').disabled"), f"  con el rótulo, el botón espera ({n})")
            caben = await pg.evaluate("['cL1','cL2'].every(id => { const e = document.getElementById(id); return e.scrollWidth <= e.clientWidth + 1; })")
            comprueba(caben, f"  el texto cabe en su caja ({n})")
            if n == 10:
                for t in (0, 350, 500, 900, 1250, 2000):
                    await pg.wait_for_timeout(t - (cartel[-1][2] if cartel else 0))
                    cartel.append((f"rótulo {t} ms", await pantalla(pg), t))
            else: await pg.wait_for_timeout(1700)
            await pg.click("#cartel")
            if n == 10:
                await pg.wait_for_timeout(250); cartel.append(("se enrolla", await pantalla(pg), 0))
            await pg.wait_for_timeout(1300)
            e = await pg.evaluate("window.__estado()")
            comprueba(not e["cartel"] and e["num"] == n + 1, f"  al tocar se cierra y sale el villano {n + 1} (es el {e['num']})")
            if n == 10: cartel.append(("villano 11 (F2)", await pantalla(pg), 0))
            comprueba(not await pg.evaluate("document.getElementById('goBtn').disabled"), f"  el botón sigue: «{await pg.inner_text('#goBtn')}»")
        print("errores:", errs[:10])
        if errs: malos.append("errores de consola")
        await b.close()

    ims = fondos + [(n, im) for n, im, _ in cartel]
    cols = 4; filas = (len(ims) + cols - 1) // cols
    cols = 6; filas = (len(ims) + cols - 1) // cols
    o = Image.new("RGB", (cols * (TW + 8) + 8, filas * (TH + 24) + 8), (23, 18, 31)); d = ImageDraw.Draw(o)
    for k, (n, im) in enumerate(ims):
        x, y = 8 + (k % cols) * (TW + 8), 8 + (k // cols) * (TH + 24)
        d.text((x, y), n, fill=(236, 235, 245)); o.paste(im, (x, y + 16))
    rutas.REVISION.mkdir(parents=True, exist_ok=True); o.save(rutas.REVISION / "fases.png")
    print("tira:", rutas.REVISION / "fases.png"); print("fallidos:", malos)
asyncio.run(main())
