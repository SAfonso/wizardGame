# Historias

Dominio del cuentacuentos (`.claude/agents/cuentacuentos.md`): todo lo que el jugador lee o escucha. Los campos de cada archivo están en `docs/contrato_datos.md`.

## Qué hay y dónde

- **Frases, apodos, nombres y aspecto de cada villano:** `datos/villanos_textos.json`. Las soluciones están en `datos/villanos_reglas.json` (de jugabilidad; aquí solo se leen).
- **Historia:** `datos/historia.json`. El raptor (Grisaldo el Apagaluces, que encierra a las seis hadas en farolillos), la intro, el fin del tutorial, la explicación del menú, las siete fases con su nombre y su lema, y lo que dice cada hada al liberarla.
- **Libro de cuentos y leyendas:** `datos/cuentos.json`. 18 cuentos (ver «El libro de cuentos» más abajo).
- **Grimorio:** `datos/grimorio.json`. Una línea por cada uno de los 26 elementos y 20 hechizos con nombre propio.

## El libro de cuentos (10-dic)

Como los consejos ya no dicen qué va con qué, el libro es donde se aprenden las reglas. Cada cuento enseña una con una metáfora de la vida diaria (cocina, huerto, campanario) y la deja en boca de un personaje, nunca como regla en seco. Cortos: unas 110–160 palabras. Personajes que se repiten para dar sabor de aldea: el abuelo Ramiro, Villacandil, la ciénaga.

| Hada | Cuentos | Qué enseñan | Preparan |
|------|---------|-------------|----------|
| 0, El Hada de los Elementos (en el 10) | c01–c10 | Que hay mezclas (y que el vapor empaña el cristal); las tres alturas y que a los gigantes se les apunta a la cara; metal → rayo; piedra → fuego de la tierra; hielo → calor y lo que tiembla → frío; plantas → hoguera; lo ligero → viento; engranajes → barro; ojos → viento con tierra; chispas → tierra | 11–25 |
| 1, El Hado del Amor (en el 25) | c11–c15 | Un tipo por cuento, todos de amor: lejos y quieto → se le manda algo (disparo); muchos a la vez → algo que reviente en medio (explosión; es el cuento de Juanito); concha → llamar a la puerta (golpe); te tira cosas → la tapa de la olla (escudo); presume de su forma → cambiársela (mutación) | 26–55 |
| 2, El Hada Helada (en el 55) | c16–c18 | Por qué los mentirosos llevan la lengua partida (leyenda de Grisaldo); si la ves, fíate del dibujo y no de la frase; pueden mentir sobre el material, la altura o cuántos son; quien tiene la lengua entera dice la verdad | 56–105 |

## El grimorio (10-dic)

- Una línea por elemento: evocadora y, en las mezclas, con sus dos ingredientes (solo se ve cuando ya lo has descubierto, así que no destripa nada).
- 20 hechizos con nombre: los dos del diseño (pedrusco gigante y lluvia de granizo) y 18 que son solución de algún villano del 26 al 53, con los cinco tipos y diez elementos. El juego solo los descubre cuando aciertas esa altura, elemento y tipo, así que el nombre no se ve antes. «La bola de Juanito» (medio, barro, explosión) enlaza con su cuento.

## Acertijos: la escalera (Sergio, 10-dic)

Mientras luchas se ven el dibujo, el **apodo** y la frase; el nombre real solo sale al vencer. El apodo es un mote de personaje y nunca nombra el material ni el elemento.

- **1 (diablillo):** obvio, enseña a jugar.
- **2–12:** metáfora sencilla, sin decir con su palabra el elemento que lo vence ni el material.
- **13–25:** un acertijo de una sola idea que hay que cruzar con el dibujo.
- **26–55:** cada pieza (elemento, altura, tipo) sale de un sitio distinto (dibujo, frase, apodo), y alguna frase tiene doble lectura.
- **Desde el 76:** mentirosos, siempre con la lengua bífida a la vista. Antes del 76 no miente nadie.
- Ninguna frase empuja hacia el elemento que lo cura (`cura`).
- `tip` solo avisa de mecánicas nuevas (mezclas, anillo de alturas, anillo de tipos, cambio de tramo), nunca de qué va con qué.

## Lo que ya está decidido (del documento de diseño)

- **Libro de cuentos y leyendas.** Fábulas cortas que cuentan con metáforas cómo se vence a cada tipo de monstruo. Ejemplo: el cuento de Juanito, que con barro logró recoger todos los pétalos de una flor, enseña que el barro sirve contra lo que son muchos (enjambres).
- Al terminar el tutorial, el juego explica el menú (frases en `datos/historia.json`) y presenta el libro, que ya trae los **10 primeros cuentos y leyendas**.
- Al llegar a cada hada se desbloquean sus cuentos, marcados con el color de esa hada, y preparan para el tramo siguiente. Como los consejos ya no enseñan qué tipo va con qué comportamiento, los cuentos son los que lo enseñan.
- **Grimorio.** Unos 150 hechizos (3 alturas × 10 elementos × 5 tipos), con la silueta de los que faltan. Solo algunos tienen nombre propio (por ejemplo, tierra + disparo + medio = pedrusco gigante; agua + disparo + alto = lluvia de granizo); el resto toma un nombre compuesto.
- **Especiales.** Cada especial tiene dibujo, frases y cuento propios, y su pista está en su frase y en su cuento.
