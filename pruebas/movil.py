# El juego en el móvil (vertical) a pantalla completa: portada, tutorial (hada hablando, rueda abierta) y villanos con su
# bocadillo en 360×640, 390×844, 430×932 y una tableta (768×1024). En cada tamaño comprueba:
#  - que no hay scroll ni en la portada ni en el juego (ni la página ni la columna);
#  - que la escena ocupa TODA la pantalla de juego (la columna entera, de arriba abajo) y que la barra, el hada, los
#    bocadillos y el botón grande están DENTRO de la escena (Sergio, 9-dic: «debería estar todo en la pantalla de juego»);
#  - que el bocadillo del villano no le tapa la cara (como mucho pisa un poco lo alto de la cabeza) ni se mete bajo la barra;
#  - que tocar en cualquier parte de la pantalla (no solo en el bocadillo) cierra el bocadillo del hada y que, al
#    cerrarse, el villano queda a la vista (nada encima de él);
#  - que la rueda abierta (con el hada del haz en el tutorial y con los tres anillos en el juego) cabe entera;
#  - botones de al menos 44 px de alto y textos de al menos 14 px (salvo el enlace discreto de desarrollador).
# También la intro (sin partida guardada), el rótulo de fase, el mapa y las hojas del menú (libro, grimorio, bestiario).
# Además, con imágenes lentas (cada imagen tarda 1,5–2,5 s en llegar), que la pantalla de carga tapa todo, que no se
# puede empezar hasta tenerlas, y que el tutorial arranca con el mago SIN bastón y el fondo dibujado (la plaza), nunca
# el de reserva por código. Saca la tira en build/revision/movil.png. Sin errores de consola.
import rutas
import asyncio, io, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

URL = (rutas.BUILD / "index.html").as_uri()
TAMANOS = [(360, 640, 3), (390, 844, 3), (430, 932, 3), (768, 1024, 2)]
malos = []
filas = []

def comprueba(ok, que):
    print("OK " if ok else "MAL", que)
    if not ok: malos.append(que)

async def espera(pg, cond, seg=15, que=""):
    for _ in range(int(seg * 10)):
        if await pg.evaluate(cond): return True
        await pg.wait_for_timeout(100)
    comprueba(False, "se queda esperando: " + (que or cond)); return False

SIN_SCROLL = """() => { const d = document.scrollingElement, c = document.getElementById('caseEl');
  return d.scrollHeight <= innerHeight + 1 && c.scrollHeight <= c.clientHeight + 1 && d.scrollWidth <= innerWidth + 1; }"""
DENTRO = """ids => ids.map(id => { const e = document.getElementById(id); if (!e) return id + ': no existe';
  const r = e.getBoundingClientRect(); if (!r.width || !r.height) return id + ': no se ve';
  return r.top >= -1 && r.bottom <= innerHeight + 1 && r.left >= -1 && r.right <= innerWidth + 1 ? null : `${id}: fuera (${Math.round(r.top)}–${Math.round(r.bottom)} de ${innerHeight})`; }).filter(Boolean)"""
# textos visibles de menos de 14 px y botones de menos de 44 px de alto (lo de desarrollador y el SVG de la rueda, aparte)
PEQUENOS = """() => { const mal = [];
  const visible = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && r.bottom > 0 && r.top < innerHeight; };
  for (const e of document.querySelectorAll('body *')){
    if (e.closest('svg,.dev,.legend,.devLink,.carga,script,style') || !visible(e)) continue;
    const propio = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (propio && parseFloat(getComputedStyle(e).fontSize) < 14) mal.push('texto ' + (e.id || e.className || e.tagName) + ' ' + getComputedStyle(e).fontSize);
    if ((e.tagName === 'BUTTON' || e.getAttribute('role') === 'button') && e.getBoundingClientRect().height < 44 - 0.5)
      mal.push('botón ' + (e.id || e.className) + ' ' + Math.round(e.getBoundingClientRect().height) + 'px');
  } return [...new Set(mal)]; }"""
# la escena cubre la pantalla de juego entera, y el lienzo cubre la escena
ESCENA = """() => { const c = document.getElementById('caseEl').getBoundingClientRect(), s = document.getElementById('screen').getBoundingClientRect(),
  v = document.getElementById('cv').getBoundingClientRect();
  return {cubre: Math.abs(s.top) <= 1 && Math.abs(s.bottom - innerHeight) <= 1 && Math.abs(s.left - c.left) <= 1 && Math.abs(s.right - c.right) <= 1,
          // el lienzo llega abajo y a los lados; si el móvil es más alargado, por arriba sigue el color del cielo del fondo
          lienzo: v.bottom >= s.bottom - 1 && Math.abs(v.width - s.width) <= 1 && (v.top <= s.top + 1 || getComputedStyle(document.getElementById('screen')).getPropertyValue('--cielo').trim() !== ''),
          ancho: c.width / innerWidth}; }"""
# los elementos van dentro de la escena (rectángulo de #screen)
EN_ESCENA = """ids => { const s = document.getElementById('screen').getBoundingClientRect();
  return ids.map(id => { const r = document.getElementById(id).getBoundingClientRect(); if (!r.width) return id + ': no se ve';
    return r.top >= s.top - 1 && r.bottom <= s.bottom + 1 && r.left >= s.left - 1 && r.right <= s.right + 1 ? null : id + ': fuera de la escena'; }).filter(Boolean); }"""
# el bocadillo del villano: bajo la barra, y sin taparle la cara (pisa como mucho el 12 % de arriba de su caja)
BOCA = """() => { const b = document.getElementById('vBoca').getBoundingClientRect(), c = window.__cajaV(), barra = document.getElementById('barra').getBoundingClientRect();
  if (!c || !b.width) return 'no se ve';
  if (b.top < barra.bottom - 1) return 'se mete bajo la barra';
  const x = Math.min(b.right, c.right) - Math.max(b.left, c.left), y = Math.min(b.bottom, c.bottom) - Math.max(b.top, c.top);
  if (x > 4 && y > Math.max(4, (c.bottom - c.top) * 0.12)) return `tapa al villano ${Math.round(y)} px`;
  return null; }"""
# en el centro del villano no hay nada encima (se ve el lienzo)
VILLANO_VISTO = """() => { const c = window.__cajaV(); if (!c) return false; const e = document.elementFromPoint((c.left + c.right) / 2, c.top + (c.bottom - c.top) * 0.45);
  return !!e && e.id === 'cv'; }"""

async def foto(pg):
    return Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")

async def revisa(pg, cuando, ids, w, h, escena=None, boca=False):
    comprueba(await pg.evaluate(SIN_SCROLL), f"{w}×{h} {cuando}: sin scroll")
    fuera = await pg.evaluate(DENTRO, ids)
    comprueba(not fuera, f"{w}×{h} {cuando}: se ven {', '.join(ids)}" + (f" ({'; '.join(fuera)})" if fuera else ""))
    peq = await pg.evaluate(PEQUENOS)
    comprueba(not peq, f"{w}×{h} {cuando}: botones ≥ 44 px y textos ≥ 14 px" + (f" ({'; '.join(peq[:6])})" if peq else ""))
    if escena:
        e = await pg.evaluate(ESCENA)
        comprueba(e["cubre"] and e["lienzo"], f"{w}×{h} {cuando}: la escena ocupa toda la pantalla de juego ({e})")
        comprueba(e["ancho"] >= (0.99 if w < 700 else 0.7), f"{w}×{h} {cuando}: la pantalla de juego ocupa el {e['ancho']:.0%} del ancho")
        f2 = await pg.evaluate(EN_ESCENA, escena)
        comprueba(not f2, f"{w}×{h} {cuando}: {', '.join(escena)} dentro de la escena" + (f" ({'; '.join(f2)})" if f2 else ""))
    if boca:
        m = await pg.evaluate(BOCA)
        comprueba(m is None, f"{w}×{h} {cuando}: el bocadillo del villano no le tapa la cara" + (f" ({m})" if m else ""))

async def toca_fuera(pg, w, h, que, x=None, y=None):
    """toca en cualquier parte de la pantalla (no en el bocadillo del hada) y comprueba que el hada calla"""
    await pg.wait_for_timeout(320)
    antes = await pg.evaluate("window.__estado().hada")
    await pg.mouse.click(x if x is not None else w * 0.8, y if y is not None else h * 0.62)
    cerrado = await espera(pg, f"window.__estado().hada !== {json.dumps(antes)}", seg=3, que=f"{w}×{h} tocar fuera cierra el hada ({que})")
    comprueba(cerrado, f"{w}×{h}: tocar en cualquier parte cierra el bocadillo del hada ({que})")

async def toca_hada(pg, id="hada"):
    await pg.wait_for_timeout(320); await pg.click("#" + id)

async def hada_dice(pg, clave, P):
    await espera(pg, f"window.__estado().hada === {json.dumps(P[clave])}", que="el hada dice " + clave)

async def un_tamano(b, w, h, dpr, P):
    fotos = []
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, is_mobile=w < 700, has_touch=True)
    pg = await ctx.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    await pg.goto(URL); await espera(pg, "window.__estado().cargado", que="carga")
    await espera(pg, "window.__estado().intro", que="sin partida, la intro")
    await pg.wait_for_timeout(700)
    await revisa(pg, "intro", ["screen", "cineTexto", "cineBtn", "saltarBtn"], w, h, escena=["cineBtn", "saltarBtn"])
    fotos.append(("intro", await foto(pg)))
    await pg.evaluate("localStorage.setItem('mago-tutorial-visto', '1')")      # con partida guardada: la portada y el menú
    await pg.goto(URL + "?p"); await espera(pg, "window.__estado().cargado", que="carga")
    await pg.wait_for_timeout(300)
    P = await pg.evaluate("window.__textos().pasos")
    comprueba(await pg.evaluate("window.__estado().modo") == "menu", f"{w}×{h}: con partida, arranca en la portada")
    await revisa(pg, "portada", ["portada", "jugarBtn", "mapaBtnM", "bestBtn", "grimBtn", "libroBtn", "tutBtn", "porBest", "borrarBtn"], w, h)
    # el mapa y las hojas del menú caben sin scroll de la página
    for btn, que, ids in [("mapaBtnM", "mapa", ["mapaCv", "mapaBtn", "mapaTit"]), ("libroBtn", "libro de cuentos", ["hojaPapel", "hojaVolver"]),
                          ("grimBtn", "grimorio", ["hojaPapel", "hojaVolver"]), ("bestBtn", "bestiario", ["hojaPapel", "hojaVolver"])]:
        await pg.click("#" + btn); await pg.wait_for_timeout(500)
        await revisa(pg, que, ids, w, h)
        if que in ("mapa", "bestiario"): fotos.append((que, await foto(pg)))
        await pg.click("#mapaBtn" if que == "mapa" else "#hojaVolver"); await pg.wait_for_timeout(200)
    pr = await pg.evaluate("[document.getElementById('portada').getBoundingClientRect().height, innerHeight]")
    comprueba(abs(pr[0] - pr[1]) <= 1, f"{w}×{h}: la portada ocupa toda la pantalla ({pr[0]:.0f} de {pr[1]})")
    fotos.append(("portada", await foto(pg)))

    # tutorial: hola, el bastón, «lee» con el primer monstruo, y la rueda con el hada explicando el haz
    await pg.click("#tutBtn")
    await hada_dice(pg, "hola", P); await pg.wait_for_timeout(300)
    d = await pg.evaluate("window.__dib()")
    comprueba(d["mago"] == "MAGO_SIN_BASTON" and d["fondo"] in ("F0", "V0"), f"{w}×{h}: el tutorial empieza en la plaza con el mago sin bastón ({d['mago']}, {d['fondo']})")
    await revisa(pg, "tutorial (hola)", ["screen", "hada"], w, h, escena=["barra", "hada"])
    fotos.append(("tutorial: hola", await foto(pg)))
    await toca_fuera(pg, w, h, "hola, tocando el suelo")
    await espera(pg, "document.getElementById('cogerBtn').classList.contains('on')", que="aparece Coger")
    await revisa(pg, "tutorial (Coger)", ["screen", "hada", "cogerBtn"], w, h, escena=["hada", "cogerBtn"])
    await pg.click("#cogerBtn", force=True)
    await hada_dice(pg, "baston_cogido", P); await toca_hada(pg)
    await hada_dice(pg, "rueda", P); await toca_hada(pg)
    await hada_dice(pg, "lee", P); await pg.wait_for_timeout(400)
    await revisa(pg, "tutorial (lee: hada + monstruo + botón)", ["screen", "hada", "vName", "vSay", "goBtn"], w, h,
                 escena=["hada", "vBoca", "goBtn", "barra"], boca=True)
    fotos.append(("tutorial: lee", await foto(pg)))
    c = await pg.evaluate("window.__cajaV()")
    await toca_fuera(pg, w, h, "lee, tocando al monstruo", (c["left"] + c["right"]) / 2, c["top"] + (c["bottom"] - c["top"]) * 0.6)
    comprueba(await pg.evaluate(VILLANO_VISTO), f"{w}×{h}: al cerrar el hada, el monstruo queda a la vista")
    await espera(pg, "!document.getElementById('goBtn').disabled", que="el botón se activa")
    await pg.click("#goBtn")
    await espera(pg, "document.getElementById('wheelHada').classList.contains('on')", que="el hada explica el haz")
    await pg.wait_for_timeout(400)
    await revisa(pg, "tutorial (rueda abierta con el hada)", ["wheelHada", "wheel", "cancelBtn"], w, h)
    fotos.append(("tutorial: rueda", await foto(pg)))

    # el juego: villano 1 con el consejo del hada; el villano con más texto; la rueda con los tres anillos
    await pg.evaluate("localStorage.setItem('mago-tutorial-visto', '1'); localStorage.removeItem('mago-consejos')")
    await pg.goto(URL + "?j"); await espera(pg, "window.__estado().cargado", que="carga")
    await pg.click("#jugarBtn")
    await espera(pg, "window.__estado().rotulo", que="rótulo de la fase 1")
    await revisa(pg, "rótulo de la fase 1", ["cartel", "cL1", "cL2"], w, h)
    await pg.wait_for_timeout(700); await pg.click("#cartel")
    await espera(pg, "window.__estado().hada !== null", que="consejo del villano 1")
    await pg.wait_for_timeout(400)
    await revisa(pg, "villano 1 con el consejo del hada", ["screen", "hada", "vName", "vSay", "goBtn"], w, h,
                 escena=["hada", "vBoca", "goBtn", "barra"], boca=True)
    fotos.append(("villano 1 + hada", await foto(pg)))
    await toca_fuera(pg, w, h, "consejo, tocando el botón de abajo", w / 2, h - 40); await pg.wait_for_timeout(300)
    comprueba(await pg.evaluate("!document.getElementById('wheelBox').classList.contains('on')"), f"{w}×{h}: el toque que cierra el hada no abre la rueda")
    comprueba(await pg.evaluate(VILLANO_VISTO), f"{w}×{h}: al cerrar el consejo, el villano 1 queda a la vista")
    fotos.append(("villano 1 despejado", await foto(pg)))
    V = await pg.evaluate("window.__villanos.map(v => v.id)")
    await pg.evaluate(f"window.__ve({V.index('B_GIGANTE')})"); await pg.wait_for_timeout(400)
    for vid in ("B_GIGANTE", "J01", "V_SAPO_GEL", "T08"):        # el más grande, la más alta, la frase más larga y uno que vuela
        await pg.evaluate(f"window.__ve({V.index(vid)})"); await pg.wait_for_timeout(400)
        if await pg.evaluate("window.__estado().hada") is not None: await toca_fuera(pg, w, h, f"consejo con {vid}")   # el 8 trae el de las alturas
        await revisa(pg, f"villano {vid}", ["screen", "vName", "vSay", "goBtn"], w, h, escena=["vBoca", "goBtn", "barra"], boca=True)
        comprueba(await pg.evaluate(VILLANO_VISTO), f"{w}×{h}: {vid} a la vista")
        if vid == "B_GIGANTE": fotos.append(("villano grande", await foto(pg)))
    # tocar al villano no enseña nada: la descripción ya no está (el dibujo es la pista); en la pestaña, el apodo
    c = await pg.evaluate("window.__cajaV()")
    antes = await pg.inner_text("#vBoca")
    await pg.mouse.click((c["left"] + c["right"]) / 2, c["top"] + (c["bottom"] - c["top"]) * 0.5); await pg.wait_for_timeout(200)
    comprueba(await pg.inner_text("#vBoca") == antes and not await pg.query_selector("#vLook"), f"{w}×{h}: sin descripción del villano en pantalla")
    ap = await pg.evaluate("window.__villanos[window.__villanos.findIndex(v => v.id === 'T08')].apodo || '¿?'")
    comprueba(await pg.inner_text("#vName") == ap, f"{w}×{h}: el bocadillo lleva el apodo («{ap}»)")
    await pg.evaluate(f"window.__ve({V.index('C28')})"); await pg.wait_for_timeout(300)
    await pg.click("#goBtn"); await espera(pg, "document.getElementById('wheelBox').classList.contains('on')")
    await pg.wait_for_timeout(400)
    await revisa(pg, "rueda con los tres anillos", ["wheel", "hzTxt", "selTxt", "cancelBtn"], w, h)
    fotos.append(("rueda 3 anillos", await foto(pg)))
    await pg.click("#cancelBtn")
    comprueba(not errs, f"{w}×{h}: sin errores de consola" + (f" ({errs[:3]})" if errs else ""))
    await ctx.close()
    filas.append((f"{w}×{h}", fotos))

LENTO = """(() => {
  try { localStorage.setItem('mago-tutorial-visto', '1'); } catch(e){}
  const d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src'); let k = 0;
  Object.defineProperty(HTMLImageElement.prototype, 'src', {configurable: true, get(){ return d.get.call(this); },
    set(v){ const im = this; setTimeout(() => d.set.call(im, v), 1500 + (k++ % 10) * 100); }});
})()"""

async def lento(b, P):
    ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    await ctx.add_init_script(LENTO)
    pg = await ctx.new_page()
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    await pg.goto(URL); await pg.wait_for_timeout(700)
    tapa = await pg.evaluate("""() => { const b = document.getElementById('tutBtn').getBoundingClientRect();
      const e = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2); return !!e && !!e.closest('#carga'); }""")
    comprueba(not await pg.evaluate("window.__estado().cargado") and tapa, "imágenes lentas: la pantalla de carga tapa la portada mientras llegan")
    vis = await pg.evaluate("getComputedStyle(document.querySelector('#carga p')).opacity")
    comprueba(float(vis) > 0.9, "imágenes lentas: si tarda, se ve «Cargando…»")
    carga = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
    try: await pg.click("#tutBtn", timeout=600)
    except Exception: pass
    comprueba(await pg.evaluate("window.__estado().modo") == "menu", "imágenes lentas: no se puede empezar el tutorial antes de tenerlas")
    await espera(pg, "window.__estado().cargado", seg=20, que="carga lenta")
    P = await pg.evaluate("window.__textos().pasos")
    await pg.click("#tutBtn")
    await espera(pg, "window.__estado().modo === 'tut'")
    for _ in range(12):
        d = await pg.evaluate("window.__dib()")
        if d["mago"] != "MAGO_SIN_BASTON" or d["fondo"] not in ("F0", "V0"): break
        await pg.wait_for_timeout(100)
    comprueba(d["mago"] == "MAGO_SIN_BASTON", f"imágenes lentas: el tutorial arranca con el mago sin bastón ({d['mago']})")
    comprueba(d["fondo"] in ("F0", "V0") and d["reservaVista"] == 0, f"imágenes lentas: con la plaza dibujada, nunca el fondo de reserva ({d['fondo']}, {d['reservaVista']})")
    comprueba(d["conBastonAntes"] == 0, "imágenes lentas: nunca el mago con bastón antes de Coger")
    await hada_dice(pg, "hola", P)
    tut = Image.open(io.BytesIO(await pg.screenshot())).convert("RGB")
    comprueba(not errs, "imágenes lentas: sin errores de consola" + (f" ({errs[:3]})" if errs else ""))
    await ctx.close()
    filas.append(("imágenes lentas (390×844)", [("cargando…", carga), ("tutorial al cargar", tut)]))

def tira():
    H = 520
    def esc(im): return im.resize((round(im.width * H / im.height), H), Image.LANCZOS)
    hechas = [(t, [(n, esc(im)) for n, im in f]) for t, f in filas]
    W = max(sum(im.width + 10 for _, im in f) for _, f in hechas) + 10
    out = Image.new("RGB", (W, len(hechas) * (H + 50) + 10), "#26223a"); d = ImageDraw.Draw(out); y = 10
    for t, f in hechas:
        d.text((10, y), t, fill="#ffd84a"); x = 10
        for n, im in f:
            d.text((x, y + 16), n, fill="#ecebf5"); out.paste(im, (x, y + 34)); x += im.width + 10
        y += H + 50
    p = rutas.BUILD / "revision" / "movil.png"; p.parent.mkdir(parents=True, exist_ok=True); out.save(p); print("tira:", p)

async def main():
    P = None
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h, dpr in TAMANOS: await un_tamano(b, w, h, dpr, P)
        await lento(b, P)
        await b.close()
    tira()
    print("\n" + ("TODO BIEN" if not malos else f"{len(malos)} FALLOS:\n  " + "\n  ".join(malos)))
    raise SystemExit(1 if malos else 0)

asyncio.run(main())
