# La historia

Copia legible de `datos/historia.json` (manda el JSON).

## El raptor

**Cerrojo**: un brujo medio urraca que colecciona todo lo que brilla y se ha llevado a las seis hadas a su Torre Gris. De niño nadie jugaba con él; una urraca le enseñó que, si guardas todo lo que brilla, tu cuarto nunca está a oscuras. Guarda a las hadas para no estar solo (cuento c11). Sus jaulas son de hierro y magia oscura; esa magia, revuelta, pone de mal humor a las criaturas del camino (por eso atacan).

## Intro (se pasa tocando)

1. Seis hadas cuidaban del reino: que el agua corriera, que el fuego calentara y que el pan supiera a pan.
2. En una torre gris vivía Cerrojo, un brujo medio urraca que coleccionaba todo lo que brilla.
3. Botones, llaves, cucharillas… Hasta que pensó que nada brilla tanto como un hada. Y salió de caza con sus jaulas.
4. En una sola noche se las llevó a las seis. Sin ellas, la magia se revolvió y las criaturas despertaron de muy mal humor.
5. A la mañana siguiente, en la plaza del pueblo, una jaula colgaba en el aire. Y desde dentro, alguien te llamaba…

## Fin del tutorial

- ¡Tres de tres! La magia oscura de la jaula se queda sin fuerza… ¿Oyes cómo cruje?
- ¡Crac! Los barrotes saltan por los aires y El Hada de los Elementos sale volando, libre por fin.

## Guía del menú (habla El Hada de los Elementos)

- **Jugar:** Jugar: primero cruzamos el prado. Después, el camino se abre y tú eliges por dónde seguir. *(antes: «seguimos el camino. Cada criatura que venzas nos acerca a la próxima jaula.»)*
- **Mapa:** El mapa: aquí eliges adónde ir. Cada camino acaba en una jaula, y al cruzarlo se abren otros nuevos. *(antes: «aquí ves dónde estamos y cuánto falta. Cada hada que liberes hará avanzar el camino.»)*
- **Grimorio:** El grimorio es tu libro de hechizos. Cada hechizo que lances se queda escrito aquí con su nombre, y los que aún no conoces esperan en sombra. Ábrelo para recordar tus mezclas y ver cuántos te faltan.
- **Libro:** Y este es el libro de cuentos, el más importante. Las criaturas no te dirán qué les hace daño, pero estos cuentos viejos sí, si los lees con atención. Léelos antes de seguir: cada hada que liberes traerá cuentos nuevos.
- **Bestiario:** El bestiario: aquí se queda cada criatura que vences, con su nombre de verdad y un poco de su historia.
- **Tutorial:** Y si un día quieres repasar lo básico, aquí puedes volver a practicar conmigo en la plaza.

## Las zonas (oleadas por regiones, 10-dic)

Ids en `src/juego/zonas.json`. Caben unos 22 caracteres en el cartel del mapa.

| Id | Nombre | Antes (provisional) | Qué abunda |
|----|--------|---------------------|------------|
| prado | El Prado de los Elementos (25 letras: el de la fase 1, sin cambiar) | — | la lección de los cuatro elementos |
| valle | El Valle de la Ceniza | El Valle de Fuego | lo que arde, cruje o reluce: brasas, piedra, lava, metal |
| verde | La Arboleda del Rocío | El Prado Verde | lo que crece, tiembla o se esfuma: plantas, babas, niebla, hielo |
| paso | El Paso de la Escarcha | (igual) | la lección de los tipos; la casa de El Hada Helada |
| cumbres | Las Cumbres del Espejo | Las Cumbres de Cristal | cristal, hielo, ojos y presumidos |
| taller | El Taller del Tictac | El Taller de Hojalata | cuerda, engranajes, hojalata y brasas |
| cienaga | La Ciénaga del Trueno | La Ciénaga de las Tormentas | charcas, gelatinas y tormenta |

## Hadas liberadas

El orden es fijo; la zona la elige el jugador. El Hado del Amor y El Hada Helada salen en El Valle o en La Arboleda (la primera y la segunda que se acaben); El Hado de los Sabores, El Hado Oscuro y El Hada Mantium, en cualquiera de las tres de arriba. Cada una tiene su texto por zona (`hadas[].zonas`) y uno general (`texto`) por si falta.

- **El Hada de los Elementos** (tutorial): «¡Libre! Gracias, joven mago. Cerrojo nos ha encerrado a las seis hadas, cada una en su jaula, camino de su Torre Gris.» «Sin nosotras, la magia se revuelve y las criaturas se vuelven gruñonas. ¡Hay que liberar a las demás!» «Toma, el libro de cuentos: diez cuentos viejos, y cada uno esconde cómo se vence a alguna criatura.» Luego el `fin` del tutorial y el regalo del almacén (ver Oleadas).
- **El Hado del Amor** (primera zona):
  - general: «¡Libre otra vez! Gracias, mago. Ese Cerrojo me tenía en una jaula con forma de corazón, el muy cursi.» «¿Sabes qué me contó? Que nos guarda para que su torre no esté nunca a oscuras… ni tan sola.» «Te traigo dos cuentos para tu libro. Uno es sobre él.»
  - en El Valle de la Ceniza: «¡Libre otra vez! Gracias, mago. Ese Cerrojo me colgó entre la ceniza, en una jaula con forma de corazón. ¡Qué cursi!» «Aquí todo humea y refunfuña. Pero hasta la ceniza guarda un poco de calor, ¿sabes? Como Cerrojo, aunque no lo parezca.» «Me contó que nos guarda para que su torre no esté nunca a oscuras… ni tan sola.» «Te traigo dos cuentos para tu libro. Uno es sobre él.»
  - en La Arboleda del Rocío: «¡Libre otra vez! Gracias, mago. Ese Cerrojo me colgó de una rama, en una jaula con forma de corazón. ¡Qué cursi!» «Con tanto rocío, cada mañana parecía que la arboleda entera lloraba. Yo también, un poquito.» «¿Sabes qué me contó Cerrojo? Que nos guarda para que su torre no esté nunca a oscuras… ni tan sola.» «Te traigo dos cuentos para tu libro. Uno es sobre él.»
- **El Hada Helada** (segunda zona; con ella se abre El Paso de la Escarcha):
  - general: «¡Brrr, qué gusto volver a moverme! Gracias, mago. Llevo tanto tiempo quieta que se me habían dormido las alas.» «Por fin se abre el paso helado, mi casa. Allí las criaturas no solo son de algo: también hacen algo.» «Te traigo cuentos nuevos. Léelos antes de seguir: los vas a necesitar.»
  - en El Valle de la Ceniza: «¡Uf, qué calor! Gracias, mago. Un día más entre tanta ceniza y me derrito hasta las alas.» «Por fin se abre El Paso de la Escarcha, mi casa. Allí las criaturas no solo son de algo: también hacen algo.» «Te traigo cuentos nuevos. Léelos antes de subir: los vas a necesitar.»
  - en La Arboleda del Rocío: «¡Brrr, qué gusto volver a moverme! Gracias, mago. Llevo tanto tiempo quieta entre estas ramas que me ha salido musgo en las botas.» y las dos mismas de después.
- **El Hado de los Sabores** (tercera zona). Siempre: «Cerrojo ya sabe que vienes. Dicen que ha enseñado a algunas criaturas a mentir… pero a los mentirosos se les nota en la boca.» «Te traigo cuentos nuevos para tu libro. ¡Hay uno sobre lenguas muy raras!» Y delante, según la zona:
  - general: «¡Por fin! Gracias, mago. ¿Sabes lo aburrido que es estar en una jaula sin probar ni una galleta?»
  - Las Cumbres del Espejo: «¡Por fin! Gracias, mago. Aquí arriba todo es cristal y hielo: ¡ni una miga que llevarse a la boca!»
  - El Taller del Tictac: «¡Por fin! Gracias, mago. En este taller todo sabe a tuerca y a aceite de engrasar. ¡Puaj!»
  - La Ciénaga del Trueno: «¡Por fin! Gracias, mago. ¿Sabes a qué sabe una ciénaga? A charco con truenos. No te lo recomiendo.»
- **El Hado Oscuro** (cuarta zona). Siempre: «Cerrojo me encerró con su magia más negra. Su torre ya no está lejos: detrás de la niebla.» *(antes empezaba «Bajo la luna roja…»; las ruinas ya no están en el mapa)* «Te dejo cuentos nuevos en el libro. Léelos con la luz encendida.» Y delante:
  - general: «Gracias, mago. No te asustes de mi capa: lo oscuro no es lo malo, y yo cuido de que todos duerman tranquilos.»
  - Las Cumbres del Espejo: «Gracias, mago. No te asustes de mi capa: lo oscuro no es lo malo. Aquí arriba, entre tanto brillo, una sombra se agradece.»
  - El Taller del Tictac: «Gracias, mago. No te asustes de mi capa. En este taller, con tanto tictac, nadie pegaba ojo, y yo cuido de que todos duerman.»
  - La Ciénaga del Trueno: «Gracias, mago. No te asustes de mi capa. Con tanto trueno, en la ciénaga nadie pegaba ojo, y yo cuido de que todos duerman.»
- **El Hada Mantium** (quinta zona, la última del prototipo). Siempre: «Ya solo queda él, solo en su Torre Gris, rodeado de cosas que brillan y de nadie que le hable.» «Te traigo los últimos cuentos. Quizá alguno te diga qué hacer con un brujo que solo quería compañía.» Y delante:
  - general: «¡Clinc! ¡Libre! Gracias, mago. Cerrojo me tenía entre sus llaves y sus cucharillas, como un cachivache más.»
  - Las Cumbres del Espejo: «¡Clinc! ¡Libre! Gracias, mago. Cerrojo me colgó entre sus cristales, como un adorno más.»
  - El Taller del Tictac: «¡Clinc! ¡Libre! Gracias, mago. Entre tantas tuercas, Cerrojo me tenía como un cachivache más.»
  - La Ciénaga del Trueno: «¡Clinc! ¡Libre! Gracias, mago. Un día más en esta ciénaga y me oxido entera.»

## Oleadas (clave `oleadas`; habla El Hada de los Elementos)

- `almacen_regalo` (al liberarla, tras el tutorial): «Y toma, para empezar: {n} cachitos de Fuego, de Agua, de Tierra y de Aire. Los llevas en tus barritas, junto al botón.» «Cada hechizo gasta un cachito, aciertes o falles. Así que piensa antes de lanzar.»
- `consejo_almacen` (la primera vez que caen cachitos): «¡Mira, cachitos! Cada criatura vencida suelta un poco de aquello de lo que está hecha, y vuela a tus barritas.»
- `consejo_mezclas` (primer villano con mezcla, tras la «Novedad» del juguete de cuerda): «Las mezclas también tienen barrita. Si la suya está vacía, gastan un cachito de cada ingrediente. ¡Y descubrir una nueva tiene premio!»
- `zonas_abren` (al cruzar el prado): «¡Prado cruzado! Desde aquí el camino se abre en dos, y tú eliges por dónde seguir.» «En El Valle de la Ceniza abunda lo que arde, cruje o reluce; en La Arboleda del Rocío, lo que crece, tiembla o se esfuma. Al final de cada uno, una jaula.» «¿Te faltan cachitos de algo? Búscalos donde abunda: cada criatura suelta lo que lleva dentro.» «Y Fuego, Agua, Tierra y Aire vuelven solos a tus barritas… pero muy, muy despacito.»
- `anillo2` (al cruzar el paso): «¡El paso es tuyo! Más allá se abren tres caminos: Las Cumbres del Espejo, El Taller del Tictac y La Ciénaga del Trueno.» «Allí las criaturas son de algo y también hacen algo. Que no se te olviden los cuentos de El Hada Helada.»
- `socorro`: «¡Uy, así no te alcanza para nadie! Toma, te relleno Fuego, Agua, Tierra y Aire. Que no se entere Cerrojo.»
- `sin`: «No te quedan cachitos de {el}» · `falta`: «Te faltan cachitos para {el}»
- `repaso`: «Esta zona ya es libre. Puedes volver cuando quieras, pero sus criaturas sueltan menos cachitos.»
- `abandona`: «Si dejas esta pelea a medias, la zona vuelve a empezar. Tus barritas se quedan como están.»
- `bloqueada_anillo1`: «Se abre al cruzar El Prado de los Elementos.» · `bloqueada_paso`: «Tapado por la escarcha: se abre al liberar a las hadas del Valle y de la Arboleda.» · `bloqueada_anillo2`: «Se abre al cruzar El Paso de la Escarcha.»

## Consejos de villano que hablaban de tramos (`datos/villanos_textos.json`, `tip`)

- B_POLILLA: antes «Desde aquí, el tramo «Aprender»: en el juego salen al azar; en el prototipo van en orden.» → «¿Se te atraganta una zona? Puedes volver al mapa y probar otra, aunque esta empezará de nuevo.»
- B_TORTUGA (jefe de El Taller del Tictac): antes «Desde aquí, el tramo «Combinar»: cuentan las tres piezas.» → «Jefe de zona: suelta más cachitos que nadie y, cuando cae, se abre una jaula.»
- En `look` (no sale en pantalla): J01, B_GIGANTE y B_HIDRA ya no dicen «Primer jefe», «Jefe del Hado del Amor» ni «Jefe del Hada Helada», sino el jefe de qué zona son.

## Mapa

«El camino de las hadas»: la plaza · El Prado de los Elementos · El Valle de la Ceniza · La Arboleda del Rocío · El Paso de la Escarcha · Las Cumbres del Espejo · El Taller del Tictac · La Ciénaga del Trueno · la Torre Gris. *(antes: la plaza · la pradera · el bosque viejo · el paso helado · las ruinas · ¿? · la Torre Gris)*

## Pantallas

- **Grimorio:** Tus hechizos. Cada uno que lanzas queda escrito aquí; los que aún no conoces esperan en sombra.
- **Libro de cuentos y leyendas:** Cuentos viejos del reino. Quien los lee con atención sabe cómo se vence a cada criatura.
- **Bestiario:** Las criaturas que has vencido, con su nombre de verdad. Vacío: «Aún no has vencido a ninguna criatura. ¡Ve a por la primera!»
- Al vencer: «¡Era {nombre}!»

## Tutorial (`datos/tutorial.json`, lo que cambia)

- `hola`: antes «¡Hola, joven mago! El Hada de los Elementos, a tu servicio. ¡Vienen monstruos y te voy a ayudar!» → «¡Psst! ¡Aquí arriba, en la jaula! Soy El Hada de los Elementos. Cerrojo me ha encerrado… ¡y vienen monstruos!»
- `baston`: antes «¡Rápido, coge el bastón! Pulsa Coger.» → «¡Toma, te lanzo un bastón entre los barrotes! Rápido, cógelo: pulsa Coger.»
- `lee`: antes «… cada monstruo se delata y te da una pista de cómo vencerle.» → «¡Ahí viene uno! Lee lo que dice y fíjate en dónde está: sin querer, se delata.»
- `acierto` 1 y 2: añaden que la jaula cruje («¿Has oído? Los barrotes han crujido», «La jaula se afloja»).
- `fin`: antes «¡Cada villano te dice qué le hace daño!» → «La luz mágica se apaga: ahora mandan Fuego, Agua, Tierra y Aire. Los monstruos no te dirán qué les hace daño… pero el libro de cuentos, sí.»
- `fases[0].villanos` (solo descripción): ahora dice los cinco de la fase 1. Las fases 2–4 (`El Bosque de los Suspiros`, `El Paso de la Escarcha`, `Las Ruinas de la Luna Roja`) ya no las usa el juego: las zonas llevan su nombre desde `historia.json`.
