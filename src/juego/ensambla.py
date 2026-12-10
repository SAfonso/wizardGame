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
    if t.get("art") not in ("el", "la", "los", "las"): raise SystemExit(f"Falta el artículo («art»: el, la, los, las) del villano {r['id']} en datos/villanos_textos.json")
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
# opcionales: si aún no existen, el juego usa lo provisional (el mago de espaldas, el mapa dibujado en el canvas)
for k in ["MAGO_FRENTE", "RAPTOR"]:   # RAPTOR: Grisaldo, en la intro y junto a la última fase del mapa
    if rutas.sprite_hd(k).exists(): d[k] = b64(rutas.sprite_hd(k)); hd.append(k)
UI = rutas.RAIZ / "assets" / "ui"
if (UI / "MAPA.png").exists(): d["MAPA"] = b64(UI / "MAPA.png"); hd.append("MAPA")   # 320x288: a doble resolución

def opcional(f):            # los JSON del cuentacuentos y del artista: null si faltan o están a medias
    try: return json.loads(f.read_text())
    except (OSError, ValueError) as e:
        if f.exists(): print(f"aviso: {f.name} no se puede leer ({e}); se usan los textos provisionales")
        return None
extra = {"__HISTORIA__": opcional(rutas.DATOS / "historia.json"), "__CUENTOS__": opcional(rutas.DATOS / "cuentos.json"),
         "__GRIMORIO__": opcional(rutas.DATOS / "grimorio.json"), "__MAPA__": opcional(UI / "mapa.json")}
for k, x in extra.items(): s = s.replace(k, json.dumps(x, ensure_ascii=False))
rutas.BUILD.mkdir(exist_ok=True)
(rutas.BUILD / "index.html").write_text(s.replace("__IMGS__", json.dumps(d)).replace("__HDK__", json.dumps(hd)))
shutil.copy(rutas.FX_JS, rutas.BUILD / "pfx.js")
print(f"build/index.html montado; a doble resolución: {len(hd)} de {len(d)} imágenes")
print("datos opcionales:", ", ".join(f"{k.strip('_').lower()} {'sí' if x is not None else 'no (provisional)'}" for k, x in extra.items()))
