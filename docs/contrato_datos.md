# Contrato de datos entre dominios

Qué archivo escribe cada dominio y qué campos lee el juego. Si un dominio necesita un campo nuevo, se pide en `TAREAS.md`.

## `datos/villanos_textos.json` (cuentacuentos)

`{ "<ID>": { "n", "apodo", "look", "say", "tip"? } }`

- `n`: nombre real. Solo se ve al vencerlo y en el bestiario.
- `apodo`: lo que se ve mientras luchas. No nombra el material ni el elemento.
- `look`: descripción del dibujo. **No se enseña en combate** (la usa el artista y el bestiario).
- `say`: la frase-acertijo.
- `tip`: solo para mecánicas nuevas (anillo nuevo, mezclas…), nunca qué va con qué.

## `datos/historia.json` (cuentacuentos)

```json
{
  "raptor":  {"nombre": "...", "aspecto": "..."},
  "intro":   ["viñeta 1", "viñeta 2", "viñeta 3"],
  "fin_tutorial": {"titulo": "...", "texto": "..."},
  "menu": {"mapa": "...", "grimorio": "...", "libro": "...", "bestiario": "..."},
  "fases": [{"num": 1, "nombre": "...", "lema": "...", "terreno": "aldea", "desde": 1, "hasta": 10, "hada": 0}],
  "hadas": [{"nombre": "El Hada de los Elementos", "liberada": "..."}]
}
```

Siete fases, una por tramo entre hadas: 1–10 (aldea, tutorial), 11–25 (bosque), 26–55 (páramo), 56–105 (ciénaga), 106–165 (montaña helada), 166–225 (desierto), 226–250 (guarida del raptor). `hada` es el índice de la hada que se libera al acabar la fase (`null` en la última).

## `datos/cuentos.json` (cuentacuentos)

`[{"id", "titulo", "hada", "texto"}]` — `hada` es el índice de la hada que lo trae (0 = al terminar el tutorial).

## `datos/grimorio.json` (cuentacuentos)

`{"elementos": {"Fuego": "una línea", ...}, "nombres": [{"alt": "Medio", "el": "Tierra", "tipo": "Disparo", "nombre": "...", "texto": "..."}]}`

## `assets/ui/` (artista)

- `MAPA.png` (320×288) y `mapa.json`: `{"puntos": [{"x", "y"}, ...]}`, siete puntos en píxeles de la imagen, en el orden de las fases.
- Sprites a 2x en `assets/sprites/hd/<ID>.png`; `MAGO_FRENTE.png` para la historia y el menú.
