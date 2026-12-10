# Cómo se dibuja un villano

La escena es de 320×288 y los villanos miden unos 128 px (el doble de la rejilla lógica de 160×144 en la que se mueve el juego). Hay dos referencias aprobadas por Sergio:

- **Cuerpos, materiales y luz:** el cíclope ([`img/referencia_ciclope.png`](img/referencia_ciclope.png)). Su cara es del estilo antiguo, más realista: no la copies.
- **Caras:** los diez primeros villanos ([`img/referencia_caras.png`](img/referencia_caras.png)), aprobados el 9 de diciembre de 2026. Cada uno lleva los ojos de su carácter.

**El criterio de Sergio:** encanto e integración antes que detalle pulido. Lo que importa es que nada parezca pegado, cuadrado o fuera de estilo, y que la cara tenga carácter. No hace falta pulir cada píxel: cuando Sergio dice que le gusta, no se rehace. A veces lo que falta no son más píxeles sino otro punto de vista (la chimenea del diablillo quedó perfecta al girarla un poco, en tres cuartos). La evolución del diablillo está en [`evolucion/diablillo/`](evolucion/diablillo/) como ejemplo.

## Las siete reglas

1. **Detalle parejo.** Boca, orejas, manos, pies, cinturón y accesorios se leen tan bien como el ojo. Nada se resuelve con una línea o un palo, pero tampoco se recarga: mejor pocas piezas claras que mucho ruido menudo (a tamaño real, el ruido se convierte en mancha).
2. **Piezas integradas, no capas.** La tinta (`#17121f`) solo rodea la silueta completa. Donde una pieza tapa a otra, la de atrás recibe sombra de contacto (abajo a la derecha) y la de delante un perfil en su tono más oscuro. Patas, brazos y cuellos nacen tapados por el cuerpo; un brazo o una pierna es una sola pieza, sin juntas de muñeco. Lo que sale de dentro (paja, pelo, humo) se pinta **antes** que lo que lo contiene, para que asome por la abertura.
3. **Volumen por forma real.** Cilindros para tubos, patas y palos; esferas para remaches, ojos y rodillas; masas redondeadas que se solapan para músculos, mejillas y mandíbula, insinuadas sobre el volumen del conjunto para que no parezcan globos. **Contornos curvos** (spline `curva`), nunca polígonos de lados rectos con sombreado plano, salvo en objetos que de verdad son rectos, y aun así con bordes gastados.
4. **Lo que se agarra, se agarra.** Primero la palma, luego el objeto por delante y los dedos cerrados por encima, con nudillos.
5. **Caras de dibujo, no de retrato.** Ojos grandes y expresivos, de anime o dibujo animado: contorno claro (más grueso arriba), iris grande con degradado, uno o dos brillos blancos grandes y el párpado de arriba cortando el ojo para darle gesto. **La forma del ojo se elige según el carácter del villano** (redondo, almendrado, rasgado, entornado, con pupila en rendija, sin pupila…): un gruñón lleva el párpado plano y caído bajo el ceño; un malo, almendras afiladas que bajan hacia el centro y pupila en rendija. Grandes, sí, pero cada villano distinto: nunca el mismo círculo repetido. Cejas, boca y dientes, también grandes y simplificados: pocas piezas que se lean de lejos. Nada de rasgos humanos realistas (ojos pequeños, arrugas, labios, narices o dentaduras detalladas) y tampoco el «ojito» de punto sin vida de las primeras versiones.
6. **Texturas propias de cada material.** Pelaje y pelo en mechones con luz y sombra; metal con brillo especular y luz rebotada; roca porosa con aristas claras; cuero con costuras; madera con veta y nudos; tela que cuelga con pliegues; fuego en lenguas curvas con el núcleo caliente abajo y que ilumina lo que tiene cerca.
7. **Siempre la misma luz.** Arriba a la izquierda, rampas de 6 a 10 tonos con cambio de matiz y un tramado suave. Cuerpos, materiales y volumen siguen con este trabajo aunque la cara sea de dibujo (regla 5).

**Variantes de familia:** el mismo dibujo con otro material conserva su forma y su material base; cambia el matiz de sombras y reflejos y se le añaden encima los detalles del nuevo material (escarcha, cristales, baba, grietas de brasa). Nunca se recolorea el sprite entero.

## Lista de comprobación del revisor

Se responde mirando la imagen ampliada, sin leer el código. Cada «no» es un fallo que hay que corregir.

- [ ] ¿Todas las partes visibles se leen tan bien como la mejor? (mira boca, orejas, manos, pies, accesorios, bordes de objetos)
- [ ] ¿Se lee bien a tamaño real, sin ruido que lo convierta en mancha?
- [ ] ¿Ninguna pieza parece pegada encima? (cabezas que son una bola sobre el cuello, mangas que son óvalos, paja o pelo puestos por encima en vez de salir de dentro)
- [ ] ¿No hay bordes rectos que deberían ser curvos o gastados? (llamas, telas, cabezas, rocas, ladrillos, losas)
- [ ] ¿Brazos, patas y cuellos nacen del cuerpo, tapados por él, con sombra de contacto?
- [ ] ¿Lo que se sujeta está agarrado de verdad?
- [ ] ¿La cara es de dibujo? (ojos grandes con contorno claro, iris grande y brillos blancos; cejas, boca y dientes grandes y simples; nada de ojos pequeños, labios, arrugas ni dentadura humana)
- [ ] ¿La forma de los ojos cuenta el carácter del villano y no es el mismo ojo redondo de otro?
- [ ] ¿Cada material tiene su textura y la luz viene siempre de arriba a la izquierda?
- [ ] ¿Se lee el material y la postura que piden su solución? (sus pistas visuales siguen ahí)
- [ ] ¿Es reconocible como el mismo villano que antes? (no se cambia el diseño sin que lo pida Sergio)

## Fallos que ya ha señalado Sergio

- Llamas hechas con triángulos de lados rectos (diablillo).
- Cara triangular donde antes era redonda; no cambiar rasgos que ya le gustaban.
- Chimenea, losa y bordillo demasiado cuadrados (diablillo). Vale para cualquier obra de piedra o ladrillo: esquinas comidas, desconchones, cantos con el borde irregular y la arista con la luz a trozos; ningún rectángulo limpio.
- Mangas que son óvalos con la paja encima; cabeza que es un círculo apoyado (espantapájaros).
- Cuerpos y mangas con polígonos rectos (Señora de la Niebla).
- Patas, cabeza y remaches superpuestos; boca del cañón como un círculo de Paint; ojos que no se entienden (primera versión del cañón y la tortuga).
- Cinturón que era un palo; boca, orejas, manos y pies con menos detalle que el ojo (primera versión del cíclope).
- Caras «Uncanny Valley»: ojos muy pequeñitos y facciones demasiado humanas (Piedrecita con labios de piedra, diablillo con dentadura humana). Sergio: «Hazle las caras más tirando al anime, no tanto al humano, hazle los ojos más grandes, facciones más grandes de las caras, más dibujo.»
- Los mismos ojos redondos para todos. Sergio: «el diablillo tendrá ojos de dibujo, pero de dibujo malo, ¿sabes? Que se note. No pongas siempre los mismos ojos circulares para todo.»
- El sombrero del mago de espaldas no lleva la hebilla a la vista: la hebilla va delante.
- Recolorear una variante entera (cañón violeta, cañón verde) queda feo.
- La niebla hecha con trazos verticales sueltos parece «hilos» (Bandido y Señora de la Niebla); y una voluta larga que cuelga parece «un rejo de pulpo». La niebla va en bocanadas redondas que se deshacen.
- Fondos oscuros, básicos y «vectoriales», «como una Game Boy de hace 20 años». Sergio quiere fondos coloridos, cargados de cosas (árboles, nubes…) y lustrosos: varias capas, textura pintada en pixel art y el mismo nivel de detalle que los sprites.
- Caminos de tierra de un solo color liso con borde limpio (portada). Sergio: «ese camino queda muy vectorial, muy básico». Un camino lleva rampa de 5–6 tonos con tramado, roderas, charcos, piedras de varios tamaños con luz y sombra, hierba que invade el borde y crece en el centro, y perspectiva (lejos estrecho, liso y azulado; cerca ancho y con detalle).
- Reinventar el villano al pasarlo a 2x: el sapo de roca pasó de sentado y achaparrado a de pie en jarras con barriga lisa. Sergio: «creo que el sapo roca estaba mejor antes». Al subir de resolución se conservan la silueta y la postura del diseño anterior.
- Prados vacíos: grandes zonas de hierba lisa sin nada; hay que poblar el paisaje a lo largo del camino (portada). Sergio: «A lo largo del camino añadiría otras cosas, más elementos, no solamente separado verde, porque queda muy vacío.»

## Herramientas

Todo está en `src/arte/` y en la cabecera de `src/personajes/hd/villanos_hd.py`:

- `Comp` (en `hd2.py`): lienzo por piezas. `pieza(máscara, color, perfil)` pinta encima de lo anterior; `final()` añade sombras de contacto, perfiles interiores y la tinta de la silueta.
- Máscaras: `elipse`, `poly`, `capsula`; `curva(puntos)` convierte unos pocos puntos de control en un contorno suave.
- Sombreado: `I_esfera`, `I_cil`, `I_cil_h`, `I_cil_v`, `I_borde`, `union_I` (masas que se solapan), `tela` (pliegues), y `color(I, rampa)` con tramado.
- Detalles: `mechon`, `dedos`, `ojo_dibujo` (ojo de dibujo: `ceno` y `inclina` para el párpado, `almendra` y `giro` para la forma, `rasgado` para la pupila en rendija, `mejilla` para ojos que sonríen, `iris_t` para el tamaño del iris (pequeño = susto), `pupila_t=0` para ojos sin pupila y `brillos=False` para ojos fríos o tan pequeños que los brillos se ponen a mano, de un píxel), `ojo` (el antiguo, solo para lentes y ojos que no son caras), `lengua` (fuego), `grietas_ardientes`, `hoja`.
