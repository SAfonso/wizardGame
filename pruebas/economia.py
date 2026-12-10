# Economía de elementos (oleadas por regiones, Sergio 10-dic): simula miles de partidas con elecciones al azar y dice si
# alguien puede quedarse atascado.
#
# Las reglas son las mismas que en src/juego/plantilla.html, con los mismos datos: src/juego/zonas.json (tramos, cantidades),
# datos/villanos_reglas.json (solución y lo que da cada villano, campo «da») y las recetas de la plantilla.
#  - Cada hechizo lanzado gasta 1 de su elemento, aciertes o falles (si se acaba el tiempo, no sale y no gasta).
#  - Una mezcla gasta de su barrita si queda; si no, 1 de cada ingrediente (y así hacia abajo).
#  - Vencer a un villano da «premio» de lo que da (el jefe de zona, «premio_jefe»; repasando una zona hecha, «premio_repaso»).
#  - Descubrir una mezcla da «regalo_mezcla» de ella; estrenar un tipo, «regalo_tipo» de cada básico.
#  - Los cuatro básicos se recargan solos: 1 cada «recarga_seg» segundos, hasta «recarga_tope».
#  - Al perder (tercer ataque), la zona vuelve a empezar y el almacén se queda como está.
#  - Socorro: si no te alcanza para ningún villano de ninguna zona abierta ni de las hechas, El Hada de los Elementos te
#    rellena los básicos hasta «socorro» (gratis). Así nunca hay que esperar a la recarga.
# El jugador simulado elige zona al azar entre las abiertas, falla al azar (con elementos al azar de los que puede pagar) y,
# si no le alcanza para el villano que toca, se va a otra zona (o repasa una hecha); si no le alcanza para ninguno, pide
# socorro. Se cuenta como ATASCO que ni con el socorro le alcance para nada (no debe pasar nunca); se cuentan también las
# veces que hace falta el socorro (un jugador normal no debería necesitarlo casi nunca) y lo que habría tenido que esperar
# a la recarga sin él.
# Uso: herramientas/py pruebas/economia.py [partidas por perfil]
import rutas
import json, random, re, sys

Z = json.loads((rutas.JUEGO / "zonas.json").read_text())
E = Z["economia"]
R = {r["id"]: r for r in json.loads((rutas.DATOS / "villanos_reglas.json").read_text())}
src = (rutas.JUEGO / "plantilla.html").read_text()
RECIPES = json.loads(re.search(r"const RECIPES = (\{.*?\});", src, re.S).group(1))
RECETA = {mix: k.split("+") for k, mix in RECIPES.items()}
BASE = ["Fuego", "Agua", "Tierra", "Aire"]
TRAMOS = Z["tramos"]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000

# perfiles: probabilidad de 0, 1, 2 o 3 fallos (3 = pierde) por villano
PERFILES = {
    "bueno":  [0.70, 0.20, 0.08, 0.02],
    "normal": [0.50, 0.28, 0.15, 0.07],
    "torpe":  [0.30, 0.30, 0.28, 0.12],
}
SEG_VILLANO, SEG_HECHIZO = 40, 15

def coste(alm, el):
    """lo que gasta lanzar «el» con este almacén (dict elemento → n), o None si no alcanza"""
    usa = {}
    def pide(x, prof=0):
        if alm.get(x, 0) - usa.get(x, 0) >= 1:
            usa[x] = usa.get(x, 0) + 1; return True
        if x in RECETA and prof < 4:
            a, b = RECETA[x]; return pide(a, prof + 1) and pide(b, prof + 1)
        return False
    return usa if pide(el) else None

class Partida:
    def __init__(self, perfil, rnd):
        self.p, self.rnd = PERFILES[perfil], rnd
        self.alm = dict(E["inicial"]); self.t = 0.0; self.tRec = 0.0
        self.hechos, self.prog, self.hadas = set(), {}, 0
        self.conocidos = set(BASE); self.tipos = set()
        self.esperas, self.perdidas, self.atasco, self.repasos, self.retiradas, self.socorros = [], 0, None, 0, 0, 0
        self.minimo = 99

    def pasa(self, seg):
        self.t += seg
        while self.t - self.tRec >= E["recarga_seg"]:
            self.tRec += E["recarga_seg"]
            for b in BASE:
                if self.alm.get(b, 0) < E["recarga_tope"]: self.alm[b] = self.alm.get(b, 0) + 1

    def abierto(self, T):
        return all(a in self.hechos for a in T["abre"])

    def gasta(self, el, tipo):
        if el in RECETA and el not in self.conocidos:          # descubrir una mezcla: regalo
            self.conocidos.add(el); self.suma(el, E["regalo_mezcla"])
        if tipo and tipo not in self.tipos:
            self.tipos.add(tipo)
            for b in BASE: self.suma(b, E["regalo_tipo"])
        c = coste(self.alm, el)
        for x, n in c.items(): self.alm[x] -= n
        self.minimo = min(self.minimo, min(self.alm.get(b, 0) for b in BASE))
        self.pasa(SEG_HECHIZO)

    def suma(self, el, n): self.alm[el] = min(E["tope"], self.alm.get(el, 0) + n)

    def gana_con(self, v):
        """el elemento con el que vencería (la solución o una alternativa) que puede pagar, o None"""
        for el in [v["el"]] + v["alt"]:
            if coste(self.alm, el) is not None: return el
        return None

    def siguiente(self, T):
        return R[T["villanos"][self.prog.get(T["id"], 0) % len(T["villanos"])]]

    def lucha(self, T):
        v = self.siguiente(T); repaso = T["id"] in self.hechos
        fallos = self.rnd.choices(range(4), self.p)[0]
        for k in range(min(fallos, 3)):
            if k == 0 and self.gana_con(v) is None: break
            pagables = [e for e in self.conocidos | set(RECETA) if coste(self.alm, e) is not None and e not in [v["el"]] + v["alt"]]
            if pagables and self.rnd.random() < 0.85: self.gasta(self.rnd.choice(pagables), v["tipo"])
            else: self.pasa(SEG_HECHIZO)                       # se le acaba el tiempo: no gasta
        if fallos >= 3:
            self.perdidas += 1; self.prog[T["id"]] = 0; self.pasa(SEG_VILLANO); return
        el = self.gana_con(v)
        if el is None:                                        # ha gastado en fallos lo que necesitaba: pierde
            self.perdidas += 1; self.prog[T["id"]] = 0; self.pasa(SEG_VILLANO); return
        self.gasta(el, v["tipo"])
        i = self.prog.get(T["id"], 0); ultimo = i == len(T["villanos"]) - 1
        premio = E["premio_repaso"] if repaso else E["premio_jefe"] if ultimo and not T.get("leccion") else E["premio"]
        self.suma(v["da"], premio); self.pasa(SEG_VILLANO)
        if ultimo:
            self.prog[T["id"]] = 0
            if not repaso:
                self.hechos.add(T["id"])
                if not T.get("leccion"): self.hadas += 1
        else: self.prog[T["id"]] = i + 1
        if repaso: self.repasos += 1

    def juega(self):
        actual = None
        for _ in range(5000):
            if len(self.hechos) == len(TRAMOS): return True
            pend = [T for T in TRAMOS if T["id"] not in self.hechos and self.abierto(T)]
            if actual is None or actual["id"] in self.hechos:
                actual = self.rnd.choice(pend)
            if self.gana_con(self.siguiente(actual)) is not None:
                self.lucha(actual); continue
            # no le alcanza para el que toca: a otra zona abierta, o a repasar una hecha
            otras = [T for T in pend if self.gana_con(self.siguiente(T)) is not None]
            if otras: actual = self.rnd.choice(otras); self.retiradas += 1; continue
            hechas = [T for T in TRAMOS if T["id"] in self.hechos and self.gana_con(self.siguiente(T)) is not None]
            if hechas:
                self.lucha(self.rnd.choice(hechas)); continue
            # nada: lo que habría que esperar a la recarga (sin pasar el tiempo) y el socorro del hada
            copia = dict(self.alm); antes = self.t; t = 0
            while t < 24 * 3600 and not any(self.gana_con(self.siguiente(T)) is not None for T in pend):
                t += E["recarga_seg"]
                for b in BASE:
                    if self.alm.get(b, 0) < E["recarga_tope"]: self.alm[b] = self.alm.get(b, 0) + 1
            self.esperas.append(t); self.alm = copia
            self.socorros += 1
            for b in BASE: self.alm[b] = max(self.alm.get(b, 0), E["socorro"])
            if not any(self.gana_con(self.siguiente(T)) is not None for T in pend): self.atasco = (actual["id"], dict(self.alm)); return False
        self.atasco = ("sin terminar", dict(self.alm)); return False

def main():
    print(f"Economía: inicial {E['inicial']}, premio {E['premio']} (jefe {E['premio_jefe']}, repaso {E['premio_repaso']}), "
          f"regalo mezcla {E['regalo_mezcla']}, tipo +{E['regalo_tipo']} de cada básico, recarga 1 cada {E['recarga_seg']} s hasta {E['recarga_tope']}, tope {E['tope']}")
    print(f"Tramos: " + ", ".join(f"{T['nombre']} ({len(T['villanos'])})" for T in TRAMOS) + f" = {sum(len(T['villanos']) for T in TRAMOS)} villanos")
    malos = []
    for perfil in PERFILES:
        rnd = random.Random(1234)
        res = [Partida(perfil, rnd) for _ in range(N)]
        fin = [p.juega() for p in res]
        atascos = [p.atasco for p in res if p.atasco]
        conEspera = [p for p in res if p.socorros]
        esperaUna = max([max(p.esperas) for p in res if p.esperas] or [0]) / 60
        rep = sum(p.repasos for p in res) / N
        print(f"\n{perfil}: {N} partidas · terminadas {sum(fin)} · atascos {len(atascos)}")
        print(f"  necesitan el socorro del hada: {100 * len(conEspera) / N:.1f} % de las partidas"
              f" ({sum(p.socorros for p in res) / N:.2f} veces por partida; sin él, la espera más larga a la recarga: {esperaUna:.0f} min)")
        print(f"  derrotas por partida: {sum(p.perdidas for p in res) / N:.1f} · cambios de zona por falta de existencias: {sum(p.retiradas for p in res) / N:.1f}"
              f" · villanos repasados para conseguir elementos: {rep:.1f}")
        print(f"  el básico más escaso llega a (mediana): {sorted(p.minimo for p in res)[N // 2]}"
              f" · tiempo de partida (mediana): {sorted(p.t for p in res)[N // 2] / 60:.0f} min")
        if atascos: malos.append(f"{perfil}: {len(atascos)} atascos, p. ej. {atascos[0]}")
        if perfil == "bueno" and len(conEspera) > 0.01 * N: malos.append(f"bueno: necesitan socorro demasiados ({len(conEspera)})")
        if perfil == "normal" and len(conEspera) > 0.05 * N: malos.append(f"normal: necesitan socorro demasiados ({len(conEspera)})")
    # sin bloqueo posible: con lo que da la recarga sola se puede pagar cualquier solución
    lleno = {b: min(E["recarga_tope"], E["socorro"]) for b in BASE}
    caros = [(i, r["el"]) for i, r in R.items() if coste(lleno, r["el"]) is None]
    print(f"\nCon solo la recarga o el socorro ({min(E['recarga_tope'], E['socorro'])} de cada básico) se paga la solución de {len(R) - len(caros)} de {len(R)} villanos"
          + (f"; no: {caros}" if caros else ""))
    if caros: malos.append(f"soluciones que no se pagan con la recarga: {caros}")
    print("\n" + ("TODO BIEN: nadie se queda atascado" if not malos else f"{len(malos)} FALLOS:\n  " + "\n  ".join(malos)))
    raise SystemExit(1 if malos else 0)

main()
