# Tareas

Tres dominios que pueden avanzar a la vez, cada uno con su agente: **Arte** (`artista`, con el `revisor`), **Historias** (`cuentacuentos`) y **Jugabilidad** (`jugabilidad`). Cada agente solo edita su sección.

Estados: `pendiente` → `en curso` → `en revisión de Sergio` → `aprobado` (solo lo cambia Sergio). En arte, si el revisor no aprueba en 3 vueltas: `necesita a Sergio`. Las devoluciones de Sergio se copian tal cual. Las **propuestas** no se hacen hasta que Sergio las confirme.

Peticiones entre dominios: se apuntan en la sección del dominio que tiene que hacerlas, con «(pide: artista / cuentacuentos / jugabilidad)».

## Arte

### Prioridad

1. ~~**T01 Diablillo**~~: aprobado por Sergio (9-dic).
2. **Caras menos humanas (nuevo criterio de Sergio, 9-dic):** «Es un poco Uncanny Valley esto. Estás haciendo los ojos muy pequeñitos, estás haciendo muy facciones humanas. […] Hazle las caras más tirando al anime, no tanto al humano, hazle los ojos más grandes, facciones más grandes de las caras, más dibujo.» El diablillo también lo tiene. Primero se prueba en T05 y T01 y se enseña a Sergio; si le gusta, se pasa a todos los villanos con cara y se apunta en `docs/estilo.md`. Sergio, al ver T07: «Sí, mucho mejor así. Intenta hacer eso con todo, por favor. Al menos con todo lo que estamos haciendo de momento.» → caras de los villanos 1–10 (T01–T08, J01, T10). Aclaración: «que no sean siempre los mismos ojos. Porque sean ojos de anime, no siempre tienen que ser ojos buenos. El diablillo tendrá ojos de dibujo, pero de dibujo malo. No pongas siempre los mismos ojos circulares para todo.»
2. ~~Villanos 1–10~~: todos aprobados por Sergio (9-dic), con las caras de dibujo. Queda T12 de la primera tanda por pasar por el nuevo criterio.
3. Seguir por la lección de tipos (26–30) y luego del 13 al 55.

### Personajes

| # | ID | Personaje | Estado |
|---|----|-----------|--------|
| — | MAGO | El mago (de espaldas) | en revisión de Sergio (2x, sin hebilla a la vista) |
| 1 | T01 | Diablillo de la chimenea | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (cara nueva de dibujo: ojos de malo almendrados con rendija, ceño, sonrisa con colmillos; resto como lo aprobó) — antes aprobado: Sergio (9-dic): «El diablo me parece que ha quedado perfecto». Evolución guardada en `docs/evolucion/diablillo/` |
| 2 | T02 | Espantapájaros de paja | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (cara nueva de dibujo: ojos de fieltro desparejados y asustados, boca cosida en zigzag) |
| 3 | T03 | Monstruo de hojarasca | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (le gustaba el montón; cara nueva de dibujo: ojos de brasa entornados de pereza malhumorada, morros con cinco dientes de hoja) |
| 4 | T04 | Juguete de cuerda | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (llave a la espalda, engranaje en abertura; cara nueva de dibujo: ojos de muñeco fijos, bigote de manillar) |
| 5 | T05 | Piedrecita gruñona | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (cara nueva de dibujo: ojos de gruñón con párpado caído, dientes de piedra; cejas de roca en ceño, boca gruñona con labios, base irregular hundida) |
| 6 | T06 | Gota de gelatina | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (estaba aprobada; solo cambia la cara: ojos enormes presumidos, mofletes, boquita pícara. Ojo: la espina de pez junto al moflete puede parecer bigote de gato) |
| 7 | T07 | Cazo con patas | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (panza curva de hierro fundido, óxido en placas, vapor en volutas, mango con abrazadera; ojos grandes de dibujo, ya con el criterio nuevo) |
| 8 | T08 | Murciélago de escarcha | aprobado — Sergio (9-dic): «Me encantan. Dalos por buenos» — antes en revisión (alas enteras de hielo en facetas con escarcha desde los huesos, carámbanos cónicos, boca en la cara; cara de dibujo burlona con ojos rasgados) |
| 9 | J01 | Señora de la Niebla | aprobado — Sergio (9-dic): «Dalos todos por buenos» — antes en revisión (cara nueva de dibujo: ojos rasgados sin pupila, fríos y elegantes; sigue pendiente su fallo antiguo de mangas con polígonos rectos) |
| 10 | T10 | Raíz carnívora | aprobado (con ojos) — Sergio (9-dic): «Me encantan. Dalos por buenos» — antes en revisión (cabeza redonda con orla de pinchos, boca con dientes grandes curvos, hojas en punta, tallo saliendo de la tierra; ojos de glotón tramposo — Sergio decide si los quiere) |
| 11 | T11 | Bandido de niebla | en curso — Sergio (9-dic), al jugar la demo: «el villano de niebla encapuchado, más que niebla, lo que tienen debajo de la ropa parecen hilos». Rehacer la niebla (vale también para la falda de J01) y pasarle la cara de dibujo |
| 12 | T12 | Escarabajo de hojalata | en revisión de Sergio (2x, primera tanda: repasar con el revisor) |
| 13 | B_POLILLA | Polilla de papel | pendiente |
| 14 | B_SETA | Seta del bosque | pendiente |
| 15 | B_CICLOPE | Cíclope pastor | aprobado |
| 16 | B_ANGUILA | Anguila de tormenta | pendiente |
| 17 | B_MEDUSA | Medusa flotante | pendiente |
| 18 | B_TOPO | Topo autómata | pendiente |
| 19 | V_MURC_BRASAS | Murciélago de brasas | pendiente |
| 20 | V_CUBITO | Piedrecita helada | pendiente |
| 21 | B_OJO | Ojo volador | pendiente |
| 22 | V_ESC_CRISTAL | Escarabajo de cristal | pendiente |
| 23 | V_LIMO | Limo de la ciénaga | pendiente |
| 24 | B_GIGANTE | Gigante de piedra | pendiente |
| 25 | V_CAZO_COBRE | Cazo de cobre | pendiente |
| 26 | C26 | Ascua vigía | pendiente |
| 27 | C27 | Enjambre de luciérnagas de chispa | pendiente |
| 28 | C28 | Cañoncito de hierro | aprobado |
| 29 | C29 | Caracol de escarcha | pendiente |
| 30 | C30 | Sapo de roca | pendiente |
| 31 | B_TORTUGA | Tortuga de brasas | aprobado |
| 32 | B_NUBE | Nube de tormenta | pendiente |
| 33 | B_TORRE | Hechicero de humo en su torre | pendiente |
| 34 | V_AVISPAS | Enjambre de avispas mecánicas | pendiente |
| 35 | B_CANGREJO | Cangrejo de roca | pendiente |
| 36 | B_MIMO | Mimo de espejos | pendiente |
| 37 | V_SAPO_GEL | Rey sapo baboso | pendiente |
| 38 | V_CANON_HIELO | Cañoncito de hielo | pendiente |
| 39 | V_VIGIA_GEL | Gota vigía | pendiente |
| 40 | V_CARACOL_HOJ | Caracol de hojalata | pendiente |
| 41 | V_MOSCAS | Enjambre de moscas de hollín | pendiente |
| 42 | V_CICLOPE_HONDA | Cíclope hondero | pendiente |
| 43 | V_SAPO_BRASAS | Sapo de brasas | pendiente |
| 44 | V_SETAS | Corro de setas | pendiente |
| 45 | V_VIGIA_PIEDRA | Piedra vigía | pendiente |
| 46 | V_MURC_HOJALATA | Murciélago de hojalata | pendiente |
| 47 | V_TROPA | Tropa de soldaditos de cuerda | pendiente |
| 48 | V_ANGUILA_R | Anguila relámpago | pendiente |
| 49 | V_ESC_HIELO | Escarabajo de escarcha | pendiente |
| 50 | V_CANON_CRISTAL | Cañoncito de cristal | pendiente |
| 51 | V_OJO_PRESUMIDO | Ojo presumido | pendiente |
| 52 | V_TOPOS | Topos autómatas | pendiente |
| 53 | B_HIDRA | Hidra de cristal | pendiente |
| 54 | V_BANDIDO_ARENA | Bandido de arena | pendiente |
| 55 | V_MEDUSA_CH | Medusa de chispas | pendiente |

### Hadas (cinemáticas)

| ID | Hada | Estado |
|----|------|--------|
| HADA_ELEMENTOS | El Hada de los Elementos | pendiente (sigue a la resolución antigua) |
| HADA_AMOR | El Hado del Amor | pendiente (sigue a la resolución antigua) |
| HADA_HELADA | El Hada Helada | pendiente (sigue a la resolución antigua) |
| HADA_SABORES | El Hado de los Sabores | pendiente (sigue a la resolución antigua) |
| HADA_SOMBRAS | El Hado Oscuro | pendiente (sigue a la resolución antigua) |
| HADA_MANTIUM | El Hada Mantium | pendiente (sigue a la resolución antigua) |

### Otras de arte

- **En planificación (pide: jugabilidad):** para la introducción: el hada inicial, tres monstruos, el bastón cayendo, el ataque de luz mágica y la gema de congelación (también su aspecto «descongelándose»).

- Fondo de la escena y bola de barro siguen a la resolución antigua: rediseñarlos a 2x (el fondo lo dibuja el código del juego: pedir a jugabilidad que lo conecte).
- Interfaz: rueda de hechizos, botones y carteles con el mismo estilo (maquetas en `assets/ui/`).
- Al regenerar todos los sprites desde el código, MAGO, T11 y T12 no salen iguales a los PNG guardados (ya pasaba antes de esta tanda). Averiguar por qué antes de tocarlos.
- Variantes de familia (`V_*`): rehacerlas a 2x a partir de su dibujo base, con matiz y detalles encima (ver `docs/estilo.md`).

## Historias

| Tarea | Estado |
|-------|--------|
| Escribir los 10 primeros cuentos y leyendas del libro (`docs/historias/cuentos.md`), uno por lección de los tramos 1–25 | pendiente |
| Repasar las frases de los villanos 1–10 (T01–T08, J01, T10): que ninguna regale la solución y suenen a cada personaje. Sergio (9-dic): «prefiero que repase las frases de los villanos del 1 al 10 de momento» | en revisión de Sergio |
| Repasar las frases de los villanos 13–55: que la dificultad suba por tramos y ninguna regale la solución | pendiente |
| **En planificación (pide: jugabilidad):** frases del hada de la introducción, pistas de los tres monstruos de la introducción y del bastón, y textos de la gema de congelación | en planificación |
| Anguila de tormenta (B_ANGUILA, 16): Sergio (9-dic): «La anguila no la entiendo. No entiendo cómo le tengo que atacar». Hacer deducible su pista (eléctrica → tierra, a media altura) sin cambiar la solución | en curso |
| Grimorio: nombres propios de los hechizos destacados (`docs/historias/grimorio.md`) | pendiente |
| Reacciones al fallar propias de cada villano, de momento del 1 al 10 (confirmado por Sergio el 9-dic: «que cada uno de esos villanos reaccione a su manera, también me gusta»). Hechas del 1 al 10 (campo `fallos` en `datos/villanos_textos.json`) | en revisión de Sergio |

## Jugabilidad

| Tarea | Estado |
|-------|--------|
| Rueda de hechizos: que no sea plana y que se vea claramente lo seleccionado. Sergio (9-dic): «La rueda me parece muy plana, me parece muy fea. […] cuando tengo seleccionado uno de los elementos, ataque o dirección, debería haberse como seleccionado de alguna manera, o sea, el reborde en amarillo o alguna cosa de esa, porque no se distingue bien y hay muchas veces que no sé cuál tengo seleccionado.» Hecho (9-dic): segmentos con bisel y luz arriba a la izquierda, aro de metal con runas, separadores entre anillos y gema en el centro; lo elegido sale hacia fuera con reborde dorado y contorno de tinta, y los demás de su anillo se apagan; debajo, fichas con lo elegido. Antes y después: `build/revision/rueda_antes.png` y `build/revision/rueda_despues.png`. Sergio, al ver el haz amarillo (9-dic): «si se confunde con el reborde, quizás mejor cambiar el reborde, poner otra forma de identificarlo». Cambiado (9-dic): lo elegido ya no lleva nada dorado; sale hacia fuera, se aclara, lleva contorno blanco grueso entre tinta (con un hilo de su propio color que late suave) y una gema-rombo blanca en su borde exterior; las fichas de debajo, borde blanco y la misma gema-rombo. Con `prefers-reduced-motion`, sin latido. Capturas: `build/revision/rueda_marca.png` (los tres anillos) | aprobado — Sergio (9-dic): «Me gusta» |
| Usar las reacciones al fallar propias de cada villano cuando las tenga (las escribe el cuentacuentos en `datos/villanos_textos.json`, campo `fallos`) y las genéricas si no. Hecho (9-dic): `cura`, `roce`, `lleno` y `nada` sustituyen a las genéricas; `tiempo` va tras «Se acaba el tiempo y el hechizo no sale.»; desde el 26 sigue la cuenta de piezas genérica. Prueba: `pruebas/fallos.py` | en revisión de Sergio |
| **En planificación (no implementar aún):** rediseño del orden de la rueda. Sergio (9-dic): las runas desaparecen en el modo con tipos y le gusta que estén; en vez de solo las fichas («Medio · Hielo»), mostrar el nombre del hechizo («Disparo de hielo», «Escudo alto de arena»); y que la altura no entre por dentro empujando los elementos, porque «rompe la línea del avance del juego». Idea en estudio: cada anillo nuevo por fuera (elementos → altura → tipo), la altura como media vuelta vertical (Alto arriba, Medio, Bajo abajo) y la otra media vuelta de aro con runas. Sergio avisó de que poner Medio a los dos lados daría a entender ataques de frente y por la espalda. «Déjalo de momento como tarea a seguir planificando y pensando antes de implementarla.» | en planificación |
| **En planificación (no implementar aún):** introducción medio vídeo, medio jugable. Sergio (9-dic): en una sola pantalla aparecen tres monstruos uno detrás de otro; un hada inicial («ya veremos qué tipo de hada será») dice «atácale a ese por arriba, a ese directo, a ese por debajo», y los monstruos también dan alguna pista. Se ataca con una luz mágica estándar, sin elemento. Así la rueda empieza con el círculo de direcciones y el orden de aprendizaje es direcciones → elementos → mezclas → tipos, con cada anillo nuevo por fuera (resuelve el problema del orden de la rueda). Decidido por Sergio (9-dic): los villanos 1–7 siguen igual, les vale cualquier altura; en la introducción cada uno de los tres monstruos tiene la altura que marque el hada («este por arriba, este por abajo, este directo»), sencillo; la luz mágica desaparece después de la introducción. | en planificación |
| **En planificación (no implementar aún):** acción «Coger». Sergio: al empezar la partida cae el bastón delante y el hada dice «¡rápido, coge el bastón!»; al cogerlo ya puedes atacar. Coger solo sirve para ciertas cosas. Es un botón que aparece cuando cae algo, no un anillo de la rueda. | en planificación |
| **En planificación (no implementar aún):** gemas de congelación. Sergio: algunos villanos sueltan al azar una gema (nunca los primeros de la progresión; por ejemplo el 10.º o el 14.º de 20). Se llevan como máximo 3; con 3, dejan de salir. Usar una permite salir al menú y leer el grimorio o el libro de cuentos durante un tiempo limitado (40–60 s) sin perder el tramo (hoy salir obliga a empezar el tramo desde el primero). Se ve como algo congelado que se va descongelando, para leer rápido y no quedarse fuera. «Si no, se puede hacer muy abrumador el juego.» | en planificación |
| Haz de luz de la rueda: Sergio (9-dic): «el haz de luz que se va haciendo grande, yo lo haría como si fuera eléctrico, con más cuerpo y un poco irregular a veces». Hecho (9-dic): anillo eléctrico azul-blanco (azul y no dorado para no confundirlo con el reborde de lo elegido) con resplandor ancho, sombra fina, cuerpo cian que respira y un núcleo blanco que va siempre en el radio exacto, así que el límite de cada anillo se lee igual que antes. Casi siempre estable; unas 2 de cada 3 veces cada 1,5 s, una sacudida de 0,2–0,35 s con zigzags en 2–4 tramos que cambian cada 60 ms y a veces un chispazo que salta. Solo un `path` recalculado en `tick()`, sin filtros; con `prefers-reduced-motion`, anillo con cuerpo sin sacudidas. Antes y después: `build/revision/haz_antes.png`, `build/revision/haz_despues.png` (estable · sacudida) y `build/revision/haz_tira.png` / `haz_tira.gif`. Prueba: `pruebas/haz.py`. Sergio, al verlo: «Casi mejor que todo el aro irregular. Y me gustaba más en amarillo con puntitos (como partículas) negras». Y después: «si se confunde con el reborde, quizás mejor cambiar el reborde, poner otra forma de identificarlo» → la selección deja de marcarse con reborde dorado. Segunda vuelta (9-dic): todo el aro irregular siempre, en amarillo dorado (el de antes: banda `#ffd84a`, núcleo `#fff6c4`, resplandor dorado y sombra de tinta) con ceniza negra. Cada 65 ms cambia de forma: quiebros a distancia irregular, tramos tranquilos (±1 px) y tramos bravos (hasta ±7 px) que saltan de sitio, y unas 1 de cada 3 veces un pico de 7–10 px. El desvío se centra en cada fotograma, así que la media de la banda es el radio exacto (la prueba lo mide: menos de 0,2 px), y el resplandor y la sombra son círculos en el radio. Ceniza: 12 puntitos de tinta de 1,3–3 px que nacen sobre el aro, se apartan un poco y se apagan. Tres `path` recalculados en `tick()`, sin filtros; con `prefers-reduced-motion`, aro amarillo con cuerpo, quieto y sin ceniza (`build/revision/haz_quieto.png`). Para no confundirlo con lo elegido, ha cambiado la marca de selección (ver la fila de la rueda). Capturas con los tres anillos elegidos: `build/revision/haz_despues.png` (dos momentos), `build/revision/haz_tira.png` / `haz_tira.gif` | aprobado — Sergio (9-dic): «Me gusta» |
| Arreglos tras jugar la demo. Sergio (9-dic): «los efectos de los ataques no están bien centrados al enemigo: el rayo va para un lado; el aire, cuando le das a la corona de la mujer de niebla, le queda como fuera de la pantalla»; «la tercera vez que intentas atacar va muy rápido»; «cuando hay alturas puedo pinchar antes el elemento que la altura. No debería dejarte: primero alto, bajo o medio y después el elemento»; «se eliminó lo de que te pusiese el nombre del ataque que estabas haciendo» (estaba en la planificación de la rueda; se adelanta) | en curso |
| Efectos que no admiten tamaño (chispas de impacto, salpicaduras, carga del bastón) se ven pequeños a 2x: ajustarlos uno a uno | pendiente |
| Orden al azar por tramo, como dice el diseño (cada tramo es una bolsa); el modo desarrollador mantiene el orden fijo | pendiente |
| **Propuesta:** que cada villano contraataque a su manera (ahora todos lanzan el mismo proyectil morado) | propuesta |
| **Propuesta:** tres variantes de animación (alto, medio, bajo) para los elementos raros | propuesta |
| **Aparcado:** contador arriba cuando falten 3 villanos para la siguiente hada | aparcado |
| **Aparcado:** modo tranquilo sin el haz de luz | aparcado |
