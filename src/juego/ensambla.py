# Monta el prototipo jugable en build/index.html: la plantilla del juego con todos los sprites incrustados.
# Si un sprite tiene versión a doble resolución en assets/sprites/hd/, se usa esa; si no, la antigua (se ve al doble).
import base64, json, shutil
import rutas

s = (rutas.JUEGO / "plantilla.html").read_text()
b64 = lambda f: "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()
# los villanos: el orden y la solución son de jugabilidad; nombre, aspecto y frases, del cuentacuentos
reglas = json.loads((rutas.DATOS / "villanos_reglas.json").read_text())
textos = json.loads((rutas.DATOS / "villanos_textos.json").read_text())
V = []
for r in reglas:
    t = textos.get(r["id"])
    if t is None: raise SystemExit(f"Falta el texto del villano {r['id']} en datos/villanos_textos.json")
    v = {k: x for k, x in r.items() if x is not None}; v.update(t); V.append(v)
s = s.replace("__VILLANOS__", json.dumps(V, ensure_ascii=False))
ks = [v["id"] for v in V]
fuentes = {k: k for k in ks}; fuentes["MAGO"] = "MAGO_ESPALDA"; fuentes["BOLA"] = "BOLA_BARRO"
for h in ["ELEMENTOS", "AMOR", "HELADA", "SABORES", "SOMBRAS", "MANTIUM"]:
    for suf in ["", "_alaA", "_alaB"]: fuentes["HADA_" + h + suf] = "HADA_" + h + suf
d, hd = {}, []
for k, f in fuentes.items():
    if rutas.sprite_hd(k).exists(): d[k] = b64(rutas.sprite_hd(k)); hd.append(k)
    else: d[k] = b64(rutas.sprite_1x(f))
# tutorial, fondos e interfaz: todo opcional; si falta un dibujo, el juego pone un marcador
for k in ["BASTON", "TUT1", "TUT1_b", "TUT2", "TUT3", "MAGO_SIN_BASTON"]:
    if rutas.sprite_hd(k).exists(): d[k] = b64(rutas.sprite_hd(k)); hd.append(k)
for n in range(0, 5):                                    # F0 la plaza (solo el tutorial), F1–F4 las fases
    for pre in "FV":                                     # V: los verticales (320×640); si están, mandan sobre los F
        f = rutas.SPRITES_HD / "fondos" / f"{pre}{n}.png"
        if f.exists(): d[f"{pre}{n}"] = b64(f); hd.append(f"{pre}{n}")
# animación de los fondos (assets/sprites/hd/fondos/anim.json, del artista): el JSON sin «como» y las imágenes que usa
FONDOS = rutas.SPRITES_HD / "fondos"
FA = {"datos": {}, "imgs": {}}
if (FONDOS / "anim.json").exists():
    FA["datos"] = {k: x for k, x in json.loads((FONDOS / "anim.json").read_text()).items() if k != "como"}
    for k, x in FA["datos"].items():
        if not k.startswith("F"): continue
        for parte in x.values():
            for e in parte:
                r = e.get("archivo") or e.get("sprite")
                if r and r not in FA["imgs"] and (FONDOS / r).exists(): FA["imgs"][r] = b64(FONDOS / r)
# la de los verticales (anim_v.json, mismo formato en coordenadas de 320×640, claves V0–V4)
if (FONDOS / "anim_v.json").exists():
    AV = {k: x for k, x in json.loads((FONDOS / "anim_v.json").read_text()).items() if k != "como"}
    FA["evitaV"] = AV.get("evita_villano")
    for k, x in AV.items():
        if not k.startswith("V"): continue
        FA["datos"][k] = x
        for parte in x.values():
            for e in parte:
                r = e.get("archivo") or e.get("sprite")
                if r and r not in FA["imgs"] and (FONDOS / r).exists(): FA["imgs"][r] = b64(FONDOS / r)
s = s.replace("__FONDOS_ANIM__", json.dumps(FA))
UI = {}
for k in ["portada_vertical", "portada", "boton", "boton_pulsado", "cartel_papel", "cartel_rollo", "cartel_sello", "cartel_cintas", "cartel_chispas", "cartel_fase", "ico_jugar", "ico_tutorial"]:
    f = rutas.RAIZ / "assets" / "ui" / f"{k}.png"
    if f.exists(): UI[k] = b64(f)
# textos del tutorial, del hada y del cartel de fase (los escribe el cuentacuentos); si no están, el juego usa sus marcadores
tut = rutas.DATOS / "tutorial.json"
s = s.replace("__TUTORIAL__", json.dumps(json.loads(tut.read_text()), ensure_ascii=False) if tut.exists() else "null")
rutas.BUILD.mkdir(exist_ok=True)
(rutas.BUILD / "index.html").write_text(s.replace("__UI__", json.dumps(UI)).replace("__IMGS__", json.dumps(d)).replace("__HDK__", json.dumps(hd)))
shutil.copy(rutas.FX_JS, rutas.BUILD / "pfx.js")
print(f"build/index.html montado; a doble resolución: {len(hd)} imágenes; interfaz: {len(UI)} piezas; tutorial: {'datos/tutorial.json' if tut.exists() else 'marcadores'}; fondos animados: {len([k for k in FA['datos'] if k[0] in 'FV'])}; verticales: {len([k for k in hd if k[0] == 'V' and k[1:].isdigit()])}")
