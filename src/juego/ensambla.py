# Monta el prototipo jugable en build/index.html: la plantilla del juego con todos los sprites incrustados.
# Si un sprite tiene versión a doble resolución en assets/sprites/hd/, se usa esa; si no, la antigua (se ve al doble).
import base64, json, re, shutil
import rutas

s = (rutas.JUEGO / "plantilla.html").read_text()
b64 = lambda f: "data:image/png;base64," + base64.b64encode(open(f, "rb").read()).decode()
ks = ["T01", "T02", "T03", "T04", "T05", "T06", "T07", "T08", "J01", "T10", "T11", "T12", "C26", "C27", "C28", "C29", "C30"]
ks += sorted(set(re.findall(r'id": ?"((?:B|V)_[A-Z_]+)"', s)))
fuentes = {k: k for k in ks}; fuentes["MAGO"] = "MAGO_ESPALDA"; fuentes["BOLA"] = "BOLA_BARRO"
for h in ["ELEMENTOS", "AMOR", "HELADA", "SABORES", "SOMBRAS", "MANTIUM"]:
    for suf in ["", "_alaA", "_alaB"]: fuentes["HADA_" + h + suf] = "HADA_" + h + suf
d, hd = {}, []
for k, f in fuentes.items():
    if rutas.sprite_hd(k).exists(): d[k] = b64(rutas.sprite_hd(k)); hd.append(k)
    else: d[k] = b64(rutas.sprite_1x(f))
rutas.BUILD.mkdir(exist_ok=True)
(rutas.BUILD / "index.html").write_text(s.replace("__IMGS__", json.dumps(d)).replace("__HDK__", json.dumps(hd)))
shutil.copy(rutas.FX_JS, rutas.BUILD / "pfx.js")
print(f"build/index.html montado; a doble resolución: {len(hd)} de {len(fuentes)} sprites")
