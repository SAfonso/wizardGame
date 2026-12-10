# Fondos por tramo y rótulo (con las oleadas por regiones, 10-dic).
# - Los nombres de las zonas salen de datos/historia.json («zonas»), como en el juego.
# - Cada villano sale con el fondo de su tramo (src/juego/zonas.json, «fondo»).
# - Al vencer al jefe de una zona (modo desarrollador): «Continuar» → hada liberada (con el nombre de la zona encima del suyo)
#   → mapa → rótulo del tramo siguiente (su nombre y «Villano 1 de N»), ya con su fondo; al tocarlo se enrolla y aparece su
#   primer villano. Con otro villano no sale nada de eso. Nunca sale el cartel de «fase superada».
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
        Z = (await pg.evaluate("window.__zonas"))["tramos"]
        # los nombres de las zonas, de la misma fuente que el juego: datos/historia.json («zonas», del cuentacuentos)
        NOMBRE = {k: z["nombre"] for k, z in json.loads((rutas.DATOS / "historia.json").read_text())["zonas"].items()}
        comprueba(all(t["nombre"] == NOMBRE[t["id"]] for t in Z), "el juego nombra cada zona como datos/historia.json")
        FONDO = {vid: t["fondo"] for t in Z for vid in t["villanos"]}
        TR = {vid: (t, k) for t in Z for k, vid in enumerate(t["villanos"])}
        fase = lambda n: FONDO[V[[x[0] for x in V].index(n)][1]]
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

        # el rótulo: sale al empezar cada tramo, tras el hada y el mapa; con los demás villanos, nada
        cartel = []
        idx = {x[1]: i for i, x in enumerate(V)}
        for i in (idx["B_GIGANTE"], idx["J01"], idx["T10"]):
            n = V[i][0]; t, kk = TR[V[i][1]]; fin = kk == len(t["villanos"]) - 1
            sig = Z[Z.index(t) + 1] if fin else None
            await elige(pg, i); await pg.evaluate("window.__probarSol()")
            for _ in range(80):
                await pg.wait_for_timeout(150)
                if "puntos" in await pg.inner_text("#msg"): break
            await pg.wait_for_timeout(150)
            comprueba(not await pg.evaluate("window.__estado().cartel"), f"sin cartel de «fase superada» al vencer al {n}")
            boton = await pg.inner_text("#goBtn")
            if not fin:
                comprueba(boton == "Siguiente villano", f"tras el {n}, «Siguiente villano» ({boton})"); continue
            comprueba(boton == "Continuar", f"tras el {n}, «Continuar» hacia el hada ({boton})")
            await pg.click("#goBtn")
            await pg.wait_for_function("window.__estado().cine !== null", timeout=15000)
            uno = await pg.inner_text("#cine1")
            comprueba(uno == NOMBRE[t["id"]], f"  la cinemática dice «{uno}» (el nombre de la zona)")
            primero = cartel == []
            if primero: cartel.append((f"hada: {t['nombre']}", await pantalla(pg), 0))
            for _ in range(60):
                if (await pg.evaluate("window.__estado()"))["pantalla"] == "enMapa": break
                if await pg.evaluate("window.__estado().cine !== null"): await pg.wait_for_timeout(350); await pg.click("#cineBtn")
                await pg.wait_for_timeout(200)
            comprueba((await pg.evaluate("window.__estado()"))["pantalla"] == "enMapa", f"  tras el hada, el mapa ({n})")
            await pg.wait_for_function("window.__mapa().fin", timeout=8000); await pg.click("#mapaBtn")
            await pg.wait_for_function("window.__estado().rotulo", timeout=8000)
            e = await pg.evaluate("window.__estado()")
            l1, l2 = await pg.inner_text("#cL1"), await pg.inner_text("#cL2")
            comprueba(l1 == NOMBRE[sig["id"]] and l2 == f"Villano 1 de {len(sig['villanos'])}", f"  rótulo: «{l1}» / «{l2}»")
            comprueba(e["fondo"] == sig["fondo"], f"  con el fondo de {sig['nombre']}: {sig['fondo']} (es {e['fondo']})")
            comprueba(await pg.evaluate("document.getElementById('goBtn').disabled"), f"  con el rótulo, el botón espera ({n})")
            caben = await pg.evaluate("['cL1','cL2'].every(id => { const e = document.getElementById(id); return e.scrollWidth <= e.clientWidth + 1; })")
            comprueba(caben, f"  el texto cabe en su caja ({n})")
            if primero:
                for ms in (0, 350, 500, 900, 1250, 2000):
                    await pg.wait_for_timeout(ms - (cartel[-1][2] if cartel else 0))
                    cartel.append((f"rótulo {ms} ms", await pantalla(pg), ms))
            else: await pg.wait_for_timeout(1700)
            await pg.click("#cartel")
            if primero:
                await pg.wait_for_timeout(250); cartel.append(("se enrolla", await pantalla(pg), 0))
            await pg.wait_for_timeout(1300)
            e = await pg.evaluate("window.__estado()")
            n1 = V[idx[sig["villanos"][0]]][0]
            comprueba(not e["cartel"] and e["num"] == n1, f"  al tocar se cierra y sale el villano {n1} (es el {e['num']})")
            if primero: cartel.append((f"villano {n1} ({sig['nombre']})", await pantalla(pg), 0))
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
