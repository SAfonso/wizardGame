# Tareas

Tres dominios que pueden avanzar a la vez, cada uno con su agente: **Arte** (`artista`, con el `revisor`), **Historias** (`cuentacuentos`) y **Jugabilidad** (`jugabilidad`). Cada agente solo edita su sección.

Estados: `pendiente` → `en curso` → `en revisión de Sergio` → `aprobado` (solo lo cambia Sergio). En arte, si el revisor no aprueba en 3 vueltas: `necesita a Sergio`. Las devoluciones de Sergio se copian tal cual. Las **propuestas** no se hacen hasta que Sergio las confirme.

Peticiones entre dominios: se apuntan en la sección del dominio que tiene que hacerlas, con «(pide: artista / cuentacuentos / jugabilidad)».

## Arte

### Prioridad

Tanda del 10-dic: los 55 villanos, el mago (de espaldas y de frente), Grisaldo y el mapa tienen ya versión a 2x y han pasado el bucle artista + revisor (hasta 3 vueltas). Los veredictos del revisor de cada uno están en `docs/revisiones/<ID>.md`.

1. Sergio decide los que han quedado en «necesita a Sergio», empezando por los de fallos visibles: T01, T03, T04, T08, T12, V_AVISPAS, V_TOPOS y RAPTOR.
2. Las variantes heredan su base: si se arregla T04, T08 o T12, hay que regenerar y revisar V_TROPA, V_MURC_*, V_ESC_*.
3. Hadas a 2x (no se pidieron en esta tanda).

### Personajes

| # | ID | Personaje | Estado |
|---|----|-----------|--------|
| — | MAGO | El mago (de espaldas) | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/MAGO.md`) |
| 1 | T01 | Diablillo de la chimenea | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/T01.md`) |
| 2 | T02 | Espantapájaros de paja | en revisión de Sergio (rehecho) |
| 3 | T03 | Monstruo de hojarasca | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/T03.md`) |
| 4 | T04 | Juguete de cuerda | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/T04.md`) |
| 5 | T05 | Piedrecita gruñona | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/T05.md`) |
| 6 | T06 | Gota de gelatina | aprobado |
| 7 | T07 | Cazo con patas | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/T07.md`) |
| 8 | T08 | Murciélago de escarcha | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/T08.md`) |
| 9 | J01 | Señora de la Niebla | en revisión de Sergio (rehecho) |
| 10 | T10 | Raíz carnívora | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 11 | T11 | Bandido de niebla | en revisión de Sergio (rehecho) |
| 12 | T12 | Escarabajo de hojalata | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/T12.md`) |
| 13 | B_POLILLA | Polilla de papel | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 14 | B_SETA | Seta del bosque | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_SETA.md`) |
| 15 | B_CICLOPE | Cíclope pastor | aprobado |
| 16 | B_ANGUILA | Anguila de tormenta | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 17 | B_MEDUSA | Medusa flotante | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_MEDUSA.md`) |
| 18 | B_TOPO | Topo autómata | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_TOPO.md`) |
| 19 | V_MURC_BRASAS | Murciélago de brasas | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 20 | V_CUBITO | Piedrecita helada | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 21 | B_OJO | Ojo volador | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 22 | V_ESC_CRISTAL | Escarabajo de cristal | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 23 | V_LIMO | Limo de la ciénaga | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 24 | B_GIGANTE | Gigante de piedra | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_GIGANTE.md`) |
| 25 | V_CAZO_COBRE | Cazo de cobre | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_CAZO_COBRE.md`) |
| 26 | C26 | Ascua vigía | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/C26.md`) |
| 27 | C27 | Enjambre de luciérnagas de chispa | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/C27.md`) |
| 28 | C28 | Cañoncito de hierro | aprobado |
| 29 | C29 | Caracol de escarcha | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/C29.md`) |
| 30 | C30 | Sapo de roca | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/C30.md`) |
| 31 | B_TORTUGA | Tortuga de brasas | aprobado |
| 32 | B_NUBE | Nube de tormenta | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 33 | B_TORRE | Hechicero de humo en su torre | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_TORRE.md`) |
| 34 | V_AVISPAS | Enjambre de avispas mecánicas | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/V_AVISPAS.md`) |
| 35 | B_CANGREJO | Cangrejo de roca | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_CANGREJO.md`) |
| 36 | B_MIMO | Mimo de espejos | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/B_MIMO.md`) |
| 37 | V_SAPO_GEL | Rey sapo baboso | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 38 | V_CANON_HIELO | Cañoncito de hielo | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_CANON_HIELO.md`) |
| 39 | V_VIGIA_GEL | Gota vigía | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_VIGIA_GEL.md`) |
| 40 | V_CARACOL_HOJ | Caracol de hojalata | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_CARACOL_HOJ.md`) |
| 41 | V_MOSCAS | Enjambre de moscas de hollín | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_MOSCAS.md`) |
| 42 | V_CICLOPE_HONDA | Cíclope hondero | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 43 | V_SAPO_BRASAS | Sapo de brasas | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 44 | V_SETAS | Corro de setas | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_SETAS.md`) |
| 45 | V_VIGIA_PIEDRA | Piedra vigía | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 46 | V_MURC_HOJALATA | Murciélago de hojalata | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_MURC_HOJALATA.md`) |
| 47 | V_TROPA | Tropa de soldaditos de cuerda | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 48 | V_ANGUILA_R | Anguila relámpago | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_ANGUILA_R.md`) |
| 49 | V_ESC_HIELO | Escarabajo de escarcha | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_ESC_HIELO.md`) |
| 50 | V_CANON_CRISTAL | Cañoncito de cristal | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 51 | V_OJO_PRESUMIDO | Ojo presumido | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_OJO_PRESUMIDO.md`) |
| 52 | V_TOPOS | Topos autómatas | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/V_TOPOS.md`) |
| 53 | B_HIDRA | Hidra de cristal | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 54 | V_BANDIDO_ARENA | Bandido de arena | en revisión de Sergio (aprobado por el revisor el 10-dic) |
| 55 | V_MEDUSA_CH | Medusa de chispas | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/V_MEDUSA_CH.md`) |

### Interfaz y mago (Sergio, 10-dic)

| ID | Qué | Estado |
|----|-----|--------|
| MAGO_FRENTE | El mago de frente a 2x (para la historia y el menú), a partir de `assets/sprites/mago_frontal/` | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/MAGO_FRENTE.md`) |
| RAPTOR | Grisaldo el Apagaluces, el que rapta a las hadas (pide: cuentacuentos) | necesita a Sergio: 3 vueltas, quedan fallos visibles (`docs/revisiones/RAPTOR.md`) |
| MAPA | Mapa de las siete fases (`assets/ui/MAPA.png`, 320×288) con sus puntos en `assets/ui/mapa.json` | necesita a Sergio: 3 vueltas, quedan fallos menores (`docs/revisiones/MAPA.md`) |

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

- Fondo de la escena y bola de barro siguen a la resolución antigua: rediseñarlos a 2x (el fondo lo dibuja el código del juego: pedir a jugabilidad que lo conecte).
- Interfaz: rueda de hechizos, botones y carteles con el mismo estilo (maquetas en `assets/ui/`).
- Dibujar al raptor, Grisaldo el Apagaluces (aspecto en `datos/historia.json`: capa gris remendada, seis farolillos colgando del cayado), para la intro y la última fase (pide: cuentacuentos).
- Variantes de familia (`V_*`): rehacerlas a 2x a partir de su dibujo base, con matiz y detalles encima (ver `docs/estilo.md`).

## Historias

| Tarea | Estado |
|-------|--------|
| **Acertijos** (Sergio, 10-dic): reescribir las frases de los 55 villanos como escalera de dificultad (solo el 1 obvio) y darle a cada uno un **apodo** que no delate, que es lo que se ve hasta vencerlo | en revisión de Sergio |
| Consejos (`tip`) solo de mecánica: avisan de lo nuevo, nunca de qué tipo o elemento va con qué (quitados los de C27–C30; el de C26 ya no dice qué es el disparo) | en revisión de Sergio |
| **Historia** (Sergio, 10-dic): un enemigo rapta a las hadas. Intro, fin del tutorial, explicación del menú, nombres y rótulos de las fases, textos al liberar cada hada → `datos/historia.json` (raptor: Grisaldo el Apagaluces) | en revisión de Sergio |
| Escribir los 10 primeros cuentos y leyendas del libro, más los que trae cada hada → `datos/cuentos.json` (el libro del menú los enseña). Hechos 18: 10 de El Hada de los Elementos (materiales, alturas, mezclas), 5 de El Hado del Amor (uno por tipo) y 3 de El Hada Helada (mentirosos y lengua partida) | en revisión de Sergio |
| Grimorio: nombres propios de los hechizos destacados y una línea por elemento → `datos/grimorio.json` (el grimorio del menú los enseña). Las 26 líneas de elemento y 20 hechizos con nombre (los 2 del diseño y 18 que son solución entre el 26 y el 53) | en revisión de Sergio |
| Cuentos de El Hado de los Sabores (hada 3, en el 105) y siguientes, cuando estén las reglas de los villanos 56–105 | pendiente |
| Consejo (`tip`) del villano 1 que explique cómo se juega (mirar, leer y pulsar «Preparar ataque»): el juego ya no pone uno por defecto (pide: jugabilidad). Hecho: «Mira al villano y lee lo que dice. Cuando sepas su debilidad, pulsa «Preparar ataque».» | en revisión de Sergio |
| Campo opcional `art` (el, la, los, las) en `villanos_textos.json` para «¡Era el Murciélago de brasas!»; mientras falte, el juego lo deduce del nombre (pide: jugabilidad). Hecho en los 55; ojo: «el Ascua vigía» (como «el agua») | en revisión de Sergio |
| **Propuesta:** reacciones al fallar propias de cada villano (ahora son genéricas) | propuesta |

## Jugabilidad

| Tarea | Estado |
|-------|--------|
| **Acertijos** (Sergio, 10-dic): quitar de la pantalla la línea de descripción; mientras luchas se ve el apodo y el nombre real se descubre al vencer («¡Era el…!»). El consejo solo enseña `tip` | en revisión de Sergio |
| **Primera vez** (Sergio, 10-dic): sin partida guardada, empieza directamente con la historia (viñetas de la intro) y el rótulo de la fase 1. El modo desarrollador sigue como está, salta al combate y tiene «Borrar partida» | en revisión de Sergio |
| **Fin del tutorial:** al vencer al 10, fuegos, chispas y el mago saltando; El Hada de los Elementos «¡Liberada!» con su texto; fin_tutorial y explicación guiada de los cuatro botones del menú; termina en el mapa | en revisión de Sergio |
| **Menú principal** (Continuar → mapa, Grimorio, Libro de cuentos, Bestiario); la partida se guarda en el hada (localStorage, con respaldo en memoria); bestiario, hechizos y mezclas se apuntan al momento | en revisión de Sergio |
| **Mapa de fases:** siete puntos, terminadas marcadas, la actual destacada, del 56 en adelante «Próximamente»; rótulo animado al empezar; al liberar el hada, vuelta al mapa; si pierdes, al inicio de la fase. Mapa provisional dibujado en el canvas hasta que esté `assets/ui/MAPA.png` | en revisión de Sergio |
| Conectar el mago de frente (`MAGO_FRENTE`) y el mapa dibujado (`MAPA.png` + `mapa.json`): el progreso se pinta a pasos dorados sobre los `tramos` del sendero dibujado (ya no en línea recta) y, al liberar un hada, el camino avanza por su tramo con una chispa hasta la fase siguiente, que se enciende al llegar. Capturas `build/revision/flujo_09a_mapa_avanza.png` y `flujo_09_mapa.png` | en revisión de Sergio |
| «¡Era …!» con el `art` del cuentacuentos (fuera la deducción del artículo); `ensambla.py` se para si a un villano le falta | en revisión de Sergio |
| Repaso de pantallas con el mapa y el mago de verdad: bestiario con la columna de dibujos alineada; libro con el hada debajo del título (antes se partía en dos líneas a la derecha); grimorio sin la pared de «???» (lo que falta, en casillas con «?» y la cuenta) | en revisión de Sergio |
| **Grisaldo (RAPTOR) en la intro y en el mapa:** en la viñeta que lo nombra sale de la oscuridad entre humo gris, sin luna, y se apaga al pasar de viñeta; en pequeño (a un cuarto, con borde de tinta) junto a La Torre de los Farolillos hasta terminarla. Opcional en `ensambla.py`: sin el dibujo, todo sigue como antes. Capturas `build/revision/flujo_01_historia_*.png` y `flujo_09_mapa.png` | en revisión de Sergio |
| **Sprites con semitransparencia** (sombra de contacto de T05, vapor de T07 en los carriles de arte): solo lo opaco es cuerpo; la sombra y el vapor ya no destellan en blanco, no se convierten con la mutación ni salen en la silueta y el borde de los efectos (antes el contorno del rayo seguía el vapor y la sombra se rompía como hielo macizo) | en revisión de Sergio |
| Efectos que no admiten tamaño (chispas de impacto, salpicaduras, carga del bastón) se ven pequeños a 2x: ajustarlos uno a uno | pendiente |
| Orden al azar por tramo, como dice el diseño (cada tramo es una bolsa); el modo desarrollador mantiene el orden fijo | pendiente |
| **Propuesta:** que cada villano contraataque a su manera (ahora todos lanzan el mismo proyectil morado) | propuesta |
| **Propuesta:** tres variantes de animación (alto, medio, bajo) para los elementos raros | propuesta |
| **Aparcado:** contador arriba cuando falten 3 villanos para la siguiente hada | aparcado |
| **Aparcado:** modo tranquilo sin el haz de luz | aparcado |
