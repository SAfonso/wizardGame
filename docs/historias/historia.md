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

- **Jugar:** Jugar: seguimos el camino. Cada criatura que venzas nos acerca a la próxima jaula.
- **Mapa:** El mapa: aquí ves dónde estamos y cuánto falta. Cada hada que liberes hará avanzar el camino.
- **Grimorio:** El grimorio es tu libro de hechizos. Cada hechizo que lances se queda escrito aquí con su nombre, y los que aún no conoces esperan en sombra. Ábrelo para recordar tus mezclas y ver cuántos te faltan.
- **Libro:** Y este es el libro de cuentos, el más importante. Las criaturas no te dirán qué les hace daño, pero estos cuentos viejos sí, si los lees con atención. Léelos antes de seguir: cada hada que liberes traerá cuentos nuevos.
- **Bestiario:** El bestiario: aquí se queda cada criatura que vences, con su nombre de verdad y un poco de su historia.
- **Tutorial:** Y si un día quieres repasar lo básico, aquí puedes volver a practicar conmigo en la plaza.

## Hadas liberadas

- **El Hada de los Elementos** (tutorial): «¡Libre! Gracias, joven mago. Cerrojo nos ha encerrado a las seis hadas, cada una en su jaula, camino de su Torre Gris.» «Sin nosotras, la magia se revuelve y las criaturas se vuelven gruñonas. ¡Hay que liberar a las demás!» «Toma, el libro de cuentos: diez cuentos viejos, y cada uno esconde cómo se vence a alguna criatura.»
- **El Hado del Amor** (10): «¡Libre otra vez! Gracias, mago. Ese Cerrojo me tenía en una jaula con forma de corazón, el muy cursi.» «¿Sabes qué me contó? Que nos guarda para que su torre no esté nunca a oscuras… ni tan sola.» «Te traigo dos cuentos para tu libro. Uno es sobre él.»
- **El Hada Helada** (25): «¡Brrr, qué gusto volver a moverme! Gracias, mago. Llevo tanto tiempo quieta que se me habían dormido las alas.» «Pasado el bosque empieza el paso helado, mi casa. Allí las criaturas no solo son de algo: también hacen algo.» «Te traigo cuentos nuevos. Léelos antes de seguir: los vas a necesitar.»
- **El Hado de los Sabores** (55): «¡Por fin! Gracias, mago. ¿Sabes lo aburrido que es estar en una jaula sin probar ni una galleta?» «Cerrojo ya sabe que vienes. Dicen que ha enseñado a algunas criaturas a mentir… pero a los mentirosos se les nota en la boca.» «Te traigo cuentos nuevos para tu libro. ¡Hay uno sobre lenguas muy raras!»
- **El Hado Oscuro** (105): «Gracias, mago. No te asustes de mi capa: lo oscuro no es lo malo, y yo cuido de que todos duerman tranquilos.» «Bajo la luna roja, Cerrojo me encerró con su magia más negra. Su torre ya no está lejos: detrás de la niebla.» «Te dejo cuentos nuevos en el libro. Léelos con la luz encendida.»
- **El Hada Mantium** (165): «¡Clinc! ¡Libre! Gracias, mago. Cerrojo me tenía entre sus llaves y sus cucharillas, como un cachivache más.» «Ya solo queda él, solo en su Torre Gris, rodeado de cosas que brillan y de nadie que le hable.» «Te traigo los últimos cuentos. Quizá alguno te diga qué hacer con un brujo que solo quería compañía.»

## Mapa

«El camino de las hadas»: la plaza · la pradera · el bosque viejo · el paso helado · las ruinas · ¿? · la Torre Gris.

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
