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
# oleadas por regiones: los tramos del mapa (fase 1, zonas, lección de tipos) y la economía de elementos (src/juego/zonas.json)
Z = json.loads((rutas.JUEGO / "zonas.json").read_text()); Z.pop("como", None)
ids = {r["id"] for r in reglas}; vistos = [x for T in Z["tramos"] for x in T["villanos"]]
if sorted(vistos) != sorted(ids): raise SystemExit(f"zonas.json: cada villano tiene que estar en un tramo, una sola vez (faltan {ids - set(vistos)}, sobran {set(vistos) - ids})")
for r in reglas:
    if not r.get("da"): raise SystemExit(f"Falta «da» (lo que suelta al vencerle) en el villano {r['id']} de datos/villanos_reglas.json")
# los nombres de las zonas y los textos de las oleadas son del cuentacuentos (datos/historia.json, «zonas» y «oleadas»):
# mandan sobre la copia de zonas.json, y sin ellos no se monta (ya no hay textos provisionales para las oleadas)
try: H0 = json.loads((rutas.DATOS / "historia.json").read_text())
except (FileNotFoundError, json.JSONDecodeError) as e: raise SystemExit(f"datos/historia.json hace falta para las oleadas ({e})")
OLEADAS = ["almacen_regalo", "consejo_almacen", "consejo_mezclas", "zonas_abren", "anillo2", "socorro", "sin", "falta", "repaso",
           "abandona", "bloqueada_anillo1", "bloqueada_paso", "bloqueada_anillo2"]
if faltan := [k for k in OLEADAS if not (H0.get("oleadas") or {}).get(k)]: raise SystemExit(f"datos/historia.json: faltan los textos de las oleadas {faltan}")
for T in Z["tramos"]:
    n = ((H0.get("zonas") or {}).get(T["id"]) or {}).get("nombre")
    if not n: raise SystemExit(f"datos/historia.json: falta el nombre de la zona «{T['id']}» (zonas.{T['id']}.nombre)")
    if n != T["nombre"]: print(f"AVISO: zonas.json dice «{T['nombre']}» para «{T['id']}»; se usa el de historia.json, «{n}»")
    T["nombre"] = n
s = s.replace("__ZONAS__", json.dumps(Z, ensure_ascii=False))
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
# la jaula del hada (72×94) y sus trozos: van a un píxel lógico por píxel, con el hada a su tamaño normal dentro (no son «hd»)
for k in ["JAULA", "JAULA_fondo"] + [f"JAULA_trozo{n}" for n in range(1, 5)]:
    if rutas.sprite_hd(k).exists(): d[k] = b64(rutas.sprite_hd(k))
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
for k in ["portada_vertical", "portada", "boton", "boton_pulsado", "cartel_papel", "cartel_rollo", "cartel_sello", "cartel_cintas", "cartel_chispas", "cartel_fase",
          "ico_jugar", "ico_tutorial", "ico_grimorio", "ico_libro", "ico_bestiario", "ico_mapa", "pagina",
          "mapa", "mapa_base", "mapa_hecho", "mapa_actual", "mapa_actual_a", "mapa_actual_b", "mapa_bloqueado"] + [f"mapa_tramo{n}" for n in range(1, 7)]:
    f = rutas.RAIZ / "assets" / "ui" / f"{k}.png"
    if f.exists(): UI[k] = b64(f)
# datos opcionales: historia, libro de cuentos y grimorio (del cuentacuentos), el mapa y la página (del artista)
def opcional(f):
    try: return json.loads(f.read_text()) if f.exists() else None
    except json.JSONDecodeError as e: print(f"AVISO: {f.name} no es JSON válido ({e}); se usan los provisionales"); return None
HIST, LIBRO, GRIM = (opcional(rutas.DATOS / f"{n}.json") for n in ("historia", "libro", "grimorio"))
MAPA = opcional(rutas.RAIZ / "assets" / "ui" / "mapa.json")
if MAPA: MAPA.pop("como", None)
META = {"pagina": opcional(rutas.RAIZ / "assets" / "ui" / "pagina.json")}
for k, x in [("__HISTORIA__", HIST), ("__LIBRO__", LIBRO), ("__GRIMORIO__", GRIM), ("__MAPA__", MAPA), ("__UI_META__", META)]:
    s = s.replace(k, json.dumps(x, ensure_ascii=False))
# textos del tutorial, del hada y del cartel de fase (los escribe el cuentacuentos); si no están, el juego usa sus marcadores
tut = rutas.DATOS / "tutorial.json"
s = s.replace("__TUTORIAL__", json.dumps(json.loads(tut.read_text()), ensure_ascii=False) if tut.exists() else "null")
rutas.BUILD.mkdir(exist_ok=True)
(rutas.BUILD / "index.html").write_text(s.replace("__UI__", json.dumps(UI)).replace("__IMGS__", json.dumps(d)).replace("__HDK__", json.dumps(hd)))
shutil.copy(rutas.FX_JS, rutas.BUILD / "pfx.js")
print(f"zonas: {', '.join(f'{T['id']} ({len(T['villanos'])})' for T in Z['tramos'])}")
print(f"build/index.html montado; a doble resolución: {len(hd)} imágenes; interfaz: {len(UI)} piezas; tutorial: {'datos/tutorial.json' if tut.exists() else 'marcadores'}; historia/libro/grimorio: {'/'.join('sí' if x else 'provisional' for x in (HIST, LIBRO, GRIM))}; mapa: {'sí' if MAPA else 'reserva'}; fondos animados: {len([k for k in FA['datos'] if k[0] in 'FV'])}; verticales: {len([k for k in hd if k[0] == 'V' and k[1:].isdigit()])}")
