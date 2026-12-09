# Dónde caen los ataques: para cada villano de prueba, elemento y altura, mide la caja de todos los efectos vivos
# (dibujados en un lienzo mucho mayor que la escena vertical de 160×320, para ver lo que se sale) durante el hechizo y el desenlace.
# Falla si algo queda fuera de la escena (salvo lo que entra volando desde fuera) o si el impacto no cae sobre el villano.
# Uso: herramientas/py pruebas/impactos.py [salida.png] [v=J01,T11] [el=Aire,Rayo] [alt=Alto]
#      (por defecto build/revision/impactos.png y todos; con filtros no se guarda la tira)
# «Se sale» = más del 4 % de lo que pinta un efecto (y más de 120 píxeles de efecto, 30 de la escena) cae fuera de la escena. Lo que vuela hacia
# el villano (proyectiles) y lo que viene del cielo (el rayo) pueden entrar desde fuera; el escudo del mago puede
# pasar del borde de abajo.
# La tira: filas = elemento y altura; columnas = el villano normal (T11) y la Señora de la Niebla (J01), en tres momentos.
import rutas
import asyncio, sys, tempfile, pathlib
TMP = pathlib.Path(tempfile.gettempdir()) / "impactos_captura.png"
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

args = [a for a in sys.argv[1:] if "=" not in a]; filtro = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
salida = args[0] if args else str(rutas.REVISION / "impactos.png")
VILLANOS = {"T08": 7, "J01": 8, "T10": 9, "T11": 10, "B_GIGANTE": 23}      # A, J, B, M y el otro jefe
ELEMENTOS = ["Fuego", "Agua", "Tierra", "Aire", "Rayo", "Vapor", "Lava", "Barro", "Hielo", "Arena"]
# los tipos (del 26 en adelante): uno normal, uno que vuela y un jefe
VILLANOS_TIPO = {"C26": 25, "C27": 26, "B_HIDRA": 52}
EL_TIPO = ["Fuego", "Aire", "Rayo"]
TIPOS = ["Explosión", "Golpe", "Escudo", "Mutación"]
TIRA_EL = ["Fuego", "Agua", "Tierra", "Aire", "Rayo"]
TIRA_V = ["T11", "J01"]
ALTURAS = ["Alto", "Medio", "Bajo"]
TW, TH = 160, 320                      # cada foto de la tira: la escena vertical entera, a 1x
MOMENTOS = [1050, 1500, 2400]          # ms tras lanzar: llegada, impacto pleno y desenlace
FIN = 5200
# caja (en píxeles de la escena vertical, 160x320) de todo lo que pintan los efectos vivos, más el villano
MIDE = """() => { const F = PFX, fr = window.__fxFr || (window.__fxFr = F.createFrame(960, 1920, -320, -640));
  const cajas = [];
  for (const e of window.__fx.vivos()){
    fr.color.fill(0); fr.light.fill(0); try { e.fx.draw(fr); } catch (err) { continue; }
    let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9, n = 0, fuera = 0;
    for (let i = 0; i < fr.color.length; i++) if ((fr.color[i] >>> 24) > 40){ n++; const x = i % 960 - 320, y = Math.floor(i / 960) - 640;
      if (x < 0 || x >= 320 || (y >= 640 && !e.mago) || (y < 0 && !e.cielo)) fuera++;
      if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    if (n > 6) cajas.push({fx: e.nombre || "?", vuela: !!e.mov, n, fuera, c: [x0 / 2, y0 / 2, x1 / 2, y1 / 2]}); }
  return {cajas, v: window.__fx.caja()}; }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 400, "height": 800})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.clock.install()
        await pg.goto((rutas.BUILD / "index.html").as_uri() + "#dev"); await pg.wait_for_timeout(500)
        await pg.clock.pause_at(await pg.evaluate("Date.now()") + 1000)
        fuera, lejos, fotos = [], [], {}
        sel = lambda k, L: [x for x in L if x in filtro[k].split(",")] if k in filtro else L
        casos = [(vid, i, el, d, None) for vid, i in VILLANOS.items() for el in ELEMENTOS for d in ALTURAS]
        casos += [(vid, i, el, d, tp) for vid, i in VILLANOS_TIPO.items() for el in EL_TIPO for d in ALTURAS for tp in TIPOS]
        casos = [c for c in casos if c[0] in sel("v", [c[0]]) and c[2] in sel("el", [c[2]]) and c[3] in sel("alt", [c[3]])
                 and (c[4] or "-") in sel("tipo", [c[4] or "-"])]
        for vid, i, el, d, tp in casos:
            await pg.evaluate("([i, el, d, tp]) => window.__prueba(i, el, d, tp)", [i, el, d, tp])
            T = await pg.evaluate("d => window.__fx.punto(d)", d); vb = await pg.evaluate("() => window.__fx.caja()")
            t, peor, cerca = 0, None, 1e9
            while t < FIN:
                await pg.clock.run_for(50); t += 50
                m = await pg.evaluate(MIDE)
                for c in m["cajas"]:
                    x0, y0, x1, y1 = c["c"]
                    sale = c["fuera"] / c["n"]
                    if not c["vuela"] and c["fuera"] > 120 and sale > .04 and (peor is None or sale > peor[0]): peor = (sale, c["fx"], t, c["c"])
                    if t < 2000:                 # el impacto: alguna caja tiene que tocar el punto elegido
                        dx = max(x0 - T["x"], 0, T["x"] - x1); dy = max(y0 - T["y"], 0, T["y"] - y1)
                        cerca = min(cerca, (dx * dx + dy * dy) ** .5)
                if not tp and el in TIRA_EL and vid in TIRA_V and t in MOMENTOS:
                    await pg.wait_for_timeout(30)
                    await pg.locator("#cv").screenshot(path=str(TMP))
                    fotos[(vid, el, d, t)] = Image.open(str(TMP)).convert("RGB").resize((TW, TH), Image.LANCZOS)
            if tp: d = d + " " + tp
            if peor: fuera.append(f"{vid} {el} {d}: {peor[1]} se sale un {peor[0]*100:.0f} % (t={peor[2]} ms, caja {peor[3]})")
            if cerca > 4: lejos.append(f"{vid} {el} {d}: ningún efecto toca el punto {T} (a {cerca:.0f} px)")
            await pg.clock.run_for(600)
        if filtro: print("con filtros: no se guarda la tira")
        filas = [] if filtro else [(el, d) for el in TIRA_EL for d in ALTURAS]
        W, H = TW + 4, TH + 4
        img = Image.new("RGB", (110 + W * len(TIRA_V) * len(MOMENTOS), 24 + H * len(filas)), (12, 10, 24)); g = ImageDraw.Draw(img)
        for c, vid in enumerate(TIRA_V):
            for k, t in enumerate(MOMENTOS): g.text((110 + (c * len(MOMENTOS) + k) * W + 4, 6), f"{vid} · {t} ms", fill=(255, 216, 74))
        for r, (el, d) in enumerate(filas):
            g.text((6, 24 + r * H + TH // 2), f"{el}\n{d}", fill=(236, 235, 245))
            for c, vid in enumerate(TIRA_V):
                for k, t in enumerate(MOMENTOS):
                    im = fotos.get((vid, el, d, t))
                    if im: img.paste(im, (110 + (c * len(MOMENTOS) + k) * W, 24 + r * H))
        if filas: rutas.REVISION.mkdir(parents=True, exist_ok=True); img.save(salida); print("guardado", salida)
        print("se salen de la escena:", len(fuera)); [print("  ", x) for x in fuera]
        print("no caen sobre el punto:", len(lejos)); [print("  ", x) for x in lejos]
        print("errores:", errs[:10])
        await b.close()
        if fuera or lejos or errs: sys.exit(1)
asyncio.run(main())
