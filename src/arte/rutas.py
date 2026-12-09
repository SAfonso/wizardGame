# Rutas del proyecto, para que ningún script dependa de dónde se ejecuta.
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SPRITES_1X = RAIZ / "assets" / "sprites" / "1x"     # sprites a la resolución antigua (160x144)
SPRITES_HD = RAIZ / "assets" / "sprites" / "hd"     # sprites a doble resolución (320x288): estos mandan
FX_JS = RAIZ / "assets" / "fx" / "pfx.js"           # efectos de pixelfx ya empaquetados
JUEGO = RAIZ / "src" / "juego"
DATOS = RAIZ / "datos"                              # datos del juego: villanos (reglas y textos)
BUILD = RAIZ / "build"                              # prototipo montado (no se sube al repo)
REVISION = RAIZ / "build" / "revision"              # imágenes ampliadas para revisar


def sprite_1x(k): return SPRITES_1X / f"{k}.png"
def sprite_hd(k): return SPRITES_HD / f"{k}.png"
