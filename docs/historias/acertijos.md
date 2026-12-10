# Acertijos de los villanos 1–55

Encargo de Sergio (10-dic): «Dicen que el juego aburre porque los acertijos son demasiado fáciles.» Solo el primero es obvio; hasta el 12, metáforas sencillas que no nombran el elemento; del 13 al 25, un acertijo de una idea que hay que cruzar con el dibujo; del 26 al 55, cada pieza (elemento, altura, tipo) sale de un sitio distinto.

Durante el combate se ve el **apodo** y la **frase**, y el dibujo. El nombre real (`n`) y la nota del bestiario (`nota`) salen al vencerlo. Textos en `datos/villanos_textos.json`; soluciones en `datos/villanos_reglas.json` (no se han tocado).

Reglas que el jugador tiene que conocer (las enseñarán los cuentos del libro):
- **Material → elemento:** fuego/brasas → Agua; paja, hojas, plantas, setas, hielo → Fuego; niebla, humo, papel, hollín → Aire; mecanismos de cuerda o latón → Barro (también valen Agua o Arena); piedra → Lava; gelatina → Hielo; metal (hierro, hojalata, cobre) → Rayo; lo eléctrico → Tierra; un ojo → Arena; cristal y espejo → Vapor; arena → Aguacero (vale Agua).
- **Postura → altura:** vuela o tiene la cabeza en las nubes → Alto; de frente → Medio; a ras de suelo → Bajo (desde el 8).
- **Comportamiento → tipo:** lejos y sin atacar → Disparo; muchos juntos → Explosión; caparazón o concha → Golpe; te lanza cosas → Escudo; presume de su forma → Mutación (desde el 26).

Abreviaturas: **D** dibujo, **F** frase, **A** apodo.

## Tutorial (1–12): metáforas sencillas

| N.º | Apodo | Frase | Cómo se deduce |
|----|-------|-------|----------------|
| 1 | El de la chimenea | ¡Qué calentito se está aquí! Mientras no caiga ni una gota por la chimenea… | D diablillo de llamas + F «ni una gota» → **Agua**. Obvio a propósito |
| 2 | El Guardián del trigal | Me rellenaron de verano. Lo único que me quita el sueño es la noche de las hogueras. | D paja + F «relleno de verano» (paja seca) y «noche de las hogueras» → **Fuego** (frase de Sergio) |
| 3 | El Perezoso del jardín | Cric, crac… Todo el otoño amontonándome. Como alguien deje la puerta abierta, ¡me desperdigo! | D hojas secas + F «puerta abierta → me desperdigo» (corriente) → **Aire** |
| 4 | El Cabo Tictac | ¡Tic, tac, un, dos! Desfilo por el camino seco. Si se pone pegajoso, se me atascan los engranajes. | D juguete de cuerda + F «camino pegajoso atasca engranajes» + consejo de mezclas → **Barro** (valen Agua, Arena) |
| 5 | La Gruñona | Grrr. Soy más dura que el pan de ayer. Solo me derrite lo que escupen las montañas enfadadas. | D roca + F «lo que escupen las montañas enfadadas» (volcán) → **Lava** |
| 6 | La Temblona | ¡Bloing! Blandita y temblona. Solo dejo de temblar las noches de enero, al raso. | D gelatina + F «noches de enero al raso» (helada) → **Hielo** |
| 7 | El Andarín de la cocina | ¡Clonc! No hay golpe que me abolle. Pero cuando el cielo ruge y se ilumina, tiemblo hasta la tapa. | D cazo de hierro + F «el cielo ruge y se ilumina» (tormenta) → **Rayo** |
| 8 | El Trasnochador | ¡Ji, ji, ji! Aquí arriba no me alcanzas. Y lejos de las chimeneas, que me derriten las alas. | D alas de hielo + F «chimeneas que derriten» → **Fuego**; D vuela + F «aquí arriba» → **Alto** |
| 9 | La Dama Gris | Aquí nadie se orienta, pequeño mago. Mi corona solo teme lo que hace girar los molinos. | D dama de niebla + F «lo que hace girar los molinos» → **Aire**; F «mi corona» + D gigante → **Alto** |
| 10 | La Tragona | Ñam, ñam… Te espero aquí abajo, en mi agujerito. A mí solo me espanta el humo de los rastrojos. | D planta + F «humo de los rastrojos» (quema) → **Fuego**; F «aquí abajo» + D asoma del suelo → **Bajo** |
| 11 | El Salteador | ¡Tu bolsa o tu vida! Cara a cara y rapidito, antes de que gire la veleta y me deshaga. | D cuerpo de niebla + F «gire la veleta y me deshaga» → **Aire**; F «cara a cara» → **Medio** |
| 12 | El Corretón | Clic, clac, a ras de suelo y reluciente. ¡Que no me pille el cielo cuando se enciende! | D hojalata + F «el cielo cuando se enciende» (relámpago) → **Rayo**; F «a ras de suelo» → **Bajo** |

## Aprender (13–25): una idea que se cruza con el dibujo

| N.º | Apodo | Frase | Cómo se deduce |
|----|-------|-------|----------------|
| 13 | La Lectora | Allá arriba repaso mis páginas. Solo hay uno que las pasa sin dedos, y le tengo pánico. | Acertijo «quién pasa páginas sin dedos» = el viento + D papel → **Aire**; D vuela + F «allá arriba» → **Alto** |
| 14 | El Sombrerito | Crezco a la sombrita, a ras de suelo. Mi pesadilla: un excursionista frotando dos palitos. | D seta + F «frotar dos palitos» (encender) → **Fuego**; F «a ras de suelo» → **Bajo** |
| 15 | El Pastor del valle | Te vigilo de frente con mi único ojo. Solo temo lo que corre dentro de los relojes que se voltean. | D un ojo + F «lo que corre en los relojes que se voltean» (reloj de arena) → **Arena**; F «de frente» → **Medio** |
| 16 | La Nadadora del aire | ¡Bzzt! Aquí delante, cargadita hasta la cola. Lo que tú pisas se bebe mis chispas: ¡ni me lo acerques! | D rayas que chisporrotean + F «lo que tú pisas se bebe mis chispas» (el suelo) → **Tierra**; F «aquí delante» → **Medio** |
| 17 | La Farolilla | Floto por encima de tu sombrero. Solo temo el día en que el mar se pueda pisar. | D medusa de gelatina + F «el mar se pueda pisar» (helado) → **Hielo**; F «por encima de tu sombrero» → **Alto** |
| 18 | El Minero | Cavo y cavo sin parar. Pero hay una tierra que no se cava: se pega, y me atasca los dientes. | D topo de latón y engranajes + F «tierra que se pega» → **Barro**; D asoma del montón de tierra → **Bajo** |
| 19 | El Tiznón | ¡Desde aquí arriba lo dejo todo tiznado! Solo me apago cuando las nubes lloran. | D alas de ascuas + F «las nubes lloran» (lluvia) → **Agua**; F «aquí arriba» + D vuela → **Alto** |
| 20 | El Primo gruñón | Grrr. Aquí abajo, a la sombra, no me molesta nadie. Lo que no aguanto es el mediodía de agosto. | D piedrecita cubierta de hielo + F «mediodía de agosto» (calor) → **Fuego** (vale Lava, por la piedra); F «aquí abajo» → **Bajo** |
| 21 | El Desvelado | Te vigilo desde arriba y nunca parpadeo. Lo que temo es que me tiren un puñado de playa. | D ojo + F «un puñado de playa» → **Arena**; F «desde arriba» + D alas → **Alto** |
| 22 | El Relumbrón | Correteo por el suelo, limpio como un espejo. Mi pesadilla: el espejo del baño después de la ducha. | D cristales + F «espejo del baño tras la ducha» (empañado) → **Vapor**; F «por el suelo» → **Bajo** |
| 23 | El Escurridizo | Blop. Me escurro por el suelo y no hay quien me pare… salvo las mañanas en que la ciénaga cruje. | D gelatina del pantano + F «la ciénaga cruje» (helada) → **Hielo**; F «por el suelo» → **Bajo** |
| 24 | El Coloso | ¿Quién anda por ahí abajo? Mi cabeza vive entre nubes y nada la raya… salvo lo que lloran los volcanes. | D gigante de piedra + F «lo que lloran los volcanes» → **Lava**; F «mi cabeza vive entre nubes» → **Alto** |
| 25 | El Señorito de la cocina | Mírame de frente: ¡qué bien brillo! Pero cuando el cielo hace fotos con flash, me meto bajo la mesa. | D cazo de cobre + F «el cielo hace fotos con flash» (relámpago) → **Rayo**; F «de frente» → **Medio** |

## Combinar (26–55): cada pieza de un sitio

| N.º | Apodo | Frase | Cómo se deduce |
|----|-------|-------|----------------|
| 26 | El Vigía | Me quedo aquí al fondo, a la altura de tus ojos. Yo no tiro nada: solo vigilo y chisporroteo. | Elemento: D ascua (+ F «chisporroteo») → **Agua**. Altura: F «a la altura de tus ojos» → **Medio**. Tipo: A «Vigía» + F «al fondo, no tiro nada» → **Disparo** |
| 27 | La Verbena | ¡Bzzt! Cada una es una chispita de nada… pero a nosotras nadie nos apaga de una en una. | Elemento: D bichitos que chisporrotean + F «chispita» (eléctrico) → **Tierra**. Altura: D vuelan → **Alto**. Tipo: A «Verbena» (mucha gente, muchas luces) + F «nadie nos apaga de una en una» → **Explosión** |
| 28 | El Bocazas | ¡Pum, pum! Cara a cara y con balas para rato. Lo que sale de mi boca no vuelve nunca… ¿verdad? | Elemento: D hierro → **Rayo**. Altura: F «cara a cara» → **Medio**. Tipo: A «Bocazas» (boca de cañón) + F «balas… no vuelve nunca, ¿verdad?» → **Escudo** |
| 29 | El de la casa a cuestas | Voy a ras de suelo, sin prisa. Por mucho que llames a mi puerta, no abro… salvo que la eches abajo. | Elemento: D hielo + doble sentido «llames» (llamas) → **Fuego**. Altura: F «a ras de suelo» → **Bajo**. Tipo: A «casa a cuestas» (concha) + F «échala abajo» → **Golpe** |
| 30 | El Guapo de la charca | ¡Croac! Mírame de frente: ¿a que nunca has visto nada tan redondo? No me cambiaría por nada. | Elemento: D sapo de piedra → **Lava**. Altura: F «de frente» → **Medio**. Tipo: A «Guapo» + F «no me cambiaría por nada» (doble sentido) → **Mutación** |
| 31 | La Acorazada | Me arrastro sin prisa, con la estufa encendida por dentro. Cien años y nadie me ha apagado. | Elemento: D grietas de brasas + F «estufa encendida… nadie me ha apagado» → **Agua**. Altura: F «me arrastro» + D a ras de suelo → **Bajo**. Tipo: A «Acorazada» + D concha → **Golpe** |
| 32 | La Malhumorada | ¡Toma chispazo, y toma, y toma! Reparto a manos llenas… y nadie me devuelve ni uno. | Elemento: F «chispazo» + D relámpagos (eléctrico) → **Tierra**. Altura: D nube en el cielo → **Alto**. Tipo: F «reparto… nadie me devuelve ni uno» + D lanza rayos → **Escudo** |
| 33 | El Ermitaño | Desde la almena más alta te veo chiquitito. Eso sí: un portazo y me deshago. | Elemento: D hechicero de humo + F «un portazo y me deshago» → **Aire**. Altura: F «la almena más alta» → **Alto**. Tipo: A «Ermitaño» (vive apartado) + F «te veo chiquitito» + D torre lejana → **Disparo** |
| 34 | La Colmena | ¡Bzzz! Recién engrasadas, relucientes y en fila. ¡Como alguien nos ponga perdidas, se para la fábrica! | Elemento: D avispas de latón con engranajes + F «ponernos perdidas» (ensuciar) → **Barro**. Altura: D vuelan → **Alto**. Tipo: A «Colmena» + D en grupo → **Explosión** |
| 35 | El Cabezota | Clac, clac. Camino de lado, pegadito al suelo. Mil olas me han golpeado la espalda y aquí sigo. | Elemento: D caparazón de piedra (+ A «Cabezota», duro de cabeza) → **Lava**. Altura: F «pegadito al suelo» → **Bajo**. Tipo: F «mil olas me han golpeado» (hace falta un golpe más fuerte) + D caparazón → **Golpe** |
| 36 | El Silencioso | Shhh… (Posa delante de ti, se admira de arriba abajo y luego te imita, idéntico.) | Elemento: D trozos de espejo → **Vapor** (como el 22). Altura: F «posa delante de ti» → **Medio**. Tipo: F «se admira… te imita» (presume de su figura) → **Mutación** |
| 37 | Su Majestad | ¡Croac! Rey del pantano, el más gordo y el más guapo. Que no me cambie nadie… ni el invierno. | Elemento: D baba de gelatina + F «ni el invierno» → **Hielo**. Altura: D de pie, hinchado → **Medio**. Tipo: F «el más guapo… que no me cambie nadie» → **Mutación** |
| 38 | El Artillero | ¡Pum! Bolas redondas y blancas, directas a tu nariz. Mientras dure el invierno, no me quedo sin. | Elemento: D escarcha + F «mientras dure el invierno» → **Fuego**. Altura: F «directas a tu nariz» → **Medio**. Tipo: A «Artillero» + F «¡Pum!» → **Escudo** |
| 39 | La Centinela | Te miro a los ojos desde mi loma. ¿Acercarme yo? Tiemblo solo de pensarlo. | Elemento: D gelatina + F «tiemblo» → **Hielo**. Altura: F «te miro a los ojos» → **Medio**. Tipo: A «Centinela» + D al fondo en su loma + F «¿acercarme yo?» → **Disparo** |
| 40 | El Hogareño | Voy pegado al suelo, sin prisas. Si el cielo se raja en zigzag, me encierro en casa y no salgo. | Elemento: D concha de hojalata + F «el cielo se raja en zigzag» → **Rayo**. Altura: F «pegado al suelo» → **Bajo**. Tipo: A «Hogareño» + F «me encierro en casa» → **Golpe** |
| 41 | La Pandilla | Bzzz… Salimos de la chimenea con el humo y, como el humo, nos espanta un abanico. | Elemento: D hollín + F «como el humo, nos espanta un abanico» → **Aire**. Altura: D vuelan → **Alto**. Tipo: A «Pandilla» + F «salimos» + D nube de moscas → **Explosión** |
| 42 | El Puntería | ¡Fiu, fiu! Cara a cara no fallo ni una. Eso sí, que nada me vuelva al ojo, que solo tengo este. | Elemento: D un ojo + F «que nada me vuelva al ojo» → **Arena**. Altura: F «cara a cara» → **Medio**. Tipo: D honda con piedras + A «Puntería» + F «que nada me vuelva» → **Escudo** |
| 43 | El Coqueto | ¡Croac! ¿Has visto buche más rojo y más redondo? Que nadie me cambie: soy el galán de la fragua. | Elemento: D carbón con grietas de fuego + F «la fragua» → **Agua**. Altura: D sapo de pie → **Medio**. Tipo: A «Coqueto» + F «que nadie me cambie» → **Mutación** |
| 44 | Las Hermanas | Asomamos del suelo todas a una, como buenas hermanas. Al campo, sí; a la parrilla, ni hablar. | Elemento: D setas + doble sentido «setas a la parrilla» → **Fuego**. Altura: F «asomamos del suelo» → **Bajo**. Tipo: A «Hermanas» + F «todas a una» → **Explosión** |
| 45 | El Abuelo de la loma | Mil años aquí al fondo, mirando al frente. ¿Moverme yo? Ni para tirarte una china. | Elemento: D roca → **Lava**. Altura: F «mirando al frente» → **Medio**. Tipo: A «de la loma» + F «al fondo… ni para tirarte» → **Disparo** |
| 46 | El Desprendido | ¡Clinc, clinc! Desde el techo te regalo tuercas, a puñados. Y no, no las quiero de vuelta. | Elemento: D hojalata → **Rayo**. Altura: F «desde el techo» + D vuela → **Alto**. Tipo: A «Desprendido» (generoso / se le caen piezas) + F «no las quiero de vuelta» → **Escudo** |
| 47 | El Pelotón | ¡Un, dos! Hombro con hombro, ninguno se queda atrás. Y botas siempre limpias, ¡lo manda el sargento! | Elemento: D soldaditos de cuerda + F «botas siempre limpias» → **Barro**. Altura: F «hombro con hombro» + D de pie → **Medio**. Tipo: A «Pelotón» + D tres juntos → **Explosión** |
| 48 | La Estirada | ¡Bzzt! Mírame de frente y dime si no soy perfecta. No me cambiaría ni una chispa. | Elemento: D anguila de luz eléctrica + F «chispa» → **Tierra**. Altura: F «de frente» → **Medio**. Tipo: A «Estirada» (larga / creída) + F «no me cambiaría» → **Mutación** |
| 49 | El Blindado | Clic, clic, a ras de suelo. Yo nunca tengo prisa por que llegue el verano. | Elemento: D escarcha + F «nunca tengo prisa por el verano» → **Fuego**. Altura: F «a ras de suelo» → **Bajo**. Tipo: A «Blindado» + D caparazón → **Golpe** |
| 50 | El Primoroso | ¡Pum! Esquirlas a la cara, una tras otra. Y mis cristales, como los de la abuela: ni una nube. | Elemento: D cristales + F «ni una nube» (cristal sin empañar) → **Vapor**. Altura: F «a la cara» → **Medio**. Tipo: F «¡Pum! esquirlas una tras otra» + D cañón → **Escudo** |
| 51 | El Guapo de las alturas | ¡Qué pestañas, qué mirada! No hay nadie tan bonito. ¿Cambiar yo? ¡Ni un pelo! | Elemento: D ojo → **Arena**. Altura: A «de las alturas» + D vuela → **Alto**. Tipo: F «nadie tan bonito… ¿cambiar yo?» → **Mutación** |
| 52 | La Cuadrilla | ¡Clanc, clanc! Los tres asomamos a la vez. Tierra seca, por favor: la otra se nos pega. | Elemento: D topos de latón + F «la otra tierra se nos pega» → **Barro**. Altura: F «asomamos» + D salen de la tierra → **Bajo**. Tipo: A «Cuadrilla» + F «los tres a la vez» → **Explosión** |
| 53 | La de las mil caras | ¿Cortarme una cabeza? Saldrían dos. Mejor ni lo intentes: todas te miran desde muy arriba. | Elemento: D cristal (+ A «mil caras», facetas) → **Vapor**. Altura: F «desde muy arriba» + D gigante → **Alto**. Tipo: F «cortar una cabeza, saldrían dos» (hay que darles a todas) → **Explosión** |
| 54 | El Forastero | ¡Puñado va, puñado viene, todos a tus ojos! Por aquí no pasa una nube desde hace cien años. | Elemento: D cuerpo de arena + F «no pasa una nube» (no llueve) → **Aguacero** (vale Agua). Altura: D de pie, F «a tus ojos» → **Medio**. Tipo: F «puñado va, puñado viene» + D tira puñados → **Escudo** |
| 55 | La Lejana | Floto allá arriba, tranquilita. No tiro nada, pero quien me roza se queda con los pelos de punta. | Elemento: D medusa eléctrica + F «pelos de punta» → **Tierra**. Altura: F «allá arriba» → **Alto**. Tipo: A «Lejana» + F «no tiro nada» → **Disparo** |

## Dudas y dependencias del dibujo

- **33 (Torre):** a 1x solo se ve la torre; si no se distingue el hechicero de humo asomado arriba, falta el elemento (pedido a Arte).
- **32 (Nube):** a 1x, debajo salen rayitas azules que parecen lluvia; la frase dice «chispazo», pero si el dibujo sugiere agua, confunde (pedido a Arte).
- **55 (Medusa de chispas):** a 1x se parece mucho a la Medusa flotante (17, hielo); necesita chispas visibles (pedido a Arte).
- **26, 39, 45 (vigías):** «lejos» no se ve en el dibujo (sale en la misma plataforma); lo dan la frase y el apodo. Si jugabilidad lo pinta más pequeño o al fondo, mejor.
- **29:** el doble sentido «llames / llamas» roza nombrar el elemento; es un juego de palabras, no el nombre. Que Sergio diga si le vale.
- **2:** se usa tal cual la frase de ejemplo de Sergio, aunque «hogueras» queda cerca del elemento.
