# Evolución del Diablillo de la chimenea (T01)

El primer villano del tutorial. Guardamos aquí todas sus versiones como ejemplo de cómo trabajamos el arte: se dibuja, lo mira el revisor, lo mira Sergio, y se vuelve a dibujar hasta que queda.

![Evolución completa](evolucion.png)

La pista del villano no ha cambiado en ninguna versión: un diablillo de hollín y llamas que asoma por una chimenea (se le vence con agua).

---

## 0 · Original, a resolución antigua (64 × 64)

![Original](0_original.png)

El prototipo. Se entiende qué es, pero es un bloque: llamas en corona, boca de rejilla y chimenea de ladrillos en rejilla perfecta.

## 1 · Doble resolución (128 × 128)

![Doble resolución](1_doble_resolucion.png)

Primer paso a 2x: aparecen ojos con iris, orejas, cuernos y grietas de brasa en el cuerpo.

**Lo que dijo Sergio:** «la chimenea, la losa y el bordillo son demasiado cuadrados». Quería bordes gastados, desconchones y la losa con el canto irregular. Antes ya había señalado que las llamas no podían ser triángulos de lados rectos. Los dos fallos pasaron a la lista de «Fallos que ya ha señalado Sergio» en `docs/estilo.md`, para que no se repitan en ningún otro villano.

## 2 · Primera vuelta: losa gastada (9 de diciembre de 2026)

![Losa gastada](2_vuelta1_losa_gastada.png)

El artista redibuja solo lo que pidió Sergio. La losa tiene ahora el borde ondulado, esquinas rotas y mellas. El bordillo tiene mordiscos y la luz le da a trozos. Los ladrillos tienen esquinas gastadas y algunos desconchones.

**Lo que dijo el revisor (11 fallos):** las puntas de la losa estaban resueltas, pero la chimenea seguía leyéndose como un rectángulo. Además pedía manos con dedos, antebrazos, llamas como lenguas curvas, cuernos con volumen, textura de hollín y dientes con forma propia.

## 3 · Segunda vuelta: tras el revisor

![Tras el revisor](3_vuelta2_revisor.png)

Este es el gran salto:
- **Chimenea:** la silueta se quiebra, los ladrillos tienen tamaños distintos y desconchones grandes, y el mortero es pardo y hundido.
- **Losa:** el canto de abajo tiene muescas.
- **Cabeza:** las llamas son lenguas curvas que salen de la coronilla y los cuernos tienen anillos.
- **Manos y boca:** las manos se agarran a la losa con garras de cuerno y los dientes son desiguales, con colmillos.

**Lo que dijo el revisor:** todavía pedía más detalle en manos, orejas, cuernos y humo.

**Lo que dijo Sergio:** «lo de los dedos, las orejas y los cuernos no me parece tan relevante. De hecho, me gusta bastante así». Se paró la tercera vuelta del revisor. De aquí salió una regla de trabajo: el revisor no debe ser quisquilloso y la sesión principal filtra sus fallos con el criterio de Sergio (ver `CLAUDE.md`).

En su lugar, Sergio pidió una sola cosa: «que en vez de ser recto se vea un poco la chimenea como en ángulo, con un poco de fondo, como si estuviese un poquito en diagonal y se viese un poquito el fondo de la chimenea».

## 4 · Final: chimenea en ángulo

![Final](4_final_chimenea_en_angulo.png)

La chimenea gira un poco, en tres cuartos suaves:
- se ve un lateral de ladrillo más en sombra que se va hacia el fondo;
- la losa enseña su canto lateral;
- por detrás del diablillo asoma la boca de la chimenea, oscura y tiznada, iluminada por sus propias llamas;
- el diablillo sale del hueco con sombra de contacto.

Todo lo demás se queda como en la versión 3.

**Lo que dijo Sergio:** «El diablo me parece que ha quedado perfecto».

---

## Qué enseña este ejemplo

- **Mejorar no es reinventar.** En las cinco versiones es el mismo villano con la misma pista. Solo sube la calidad.
- **Los comentarios de Sergio se convierten en reglas de estilo.** «Demasiado cuadrado» acabó en la lista de fallos que vale para cualquier obra de piedra o ladrillo.
- **El revisor ayuda, pero el gusto lo pone Sergio.** El revisor sacó a la chimenea de la rejilla perfecta, pero a partir de cierto punto pedía detalle que no añadía encanto. Lo que hizo falta al final fue un cambio de punto de vista (el ángulo), no más píxeles.
