# Diseño del juego (resumen)

El documento completo y vivo está en https://claude.ai/artifact/LjPKjN9aw5YANWNQCvrXyd. Este resumen es solo para orientarse; ante cualquier duda manda el documento.

- **Partida:** 250 villanos seguidos, con hadas que guardan el progreso en los villanos 10, 25, 55, 105, 165 y 225. Si pierdes, vuelves a la última hada.
- **Combate:** tres intentos por villano. Si fallas, el villano reacciona con una pista parcial y ataca; los dos primeros ataques se esquivan solos y el tercero termina la partida.
- **Hechizo:** altura + elemento + tipo. El tipo aparece en el villano 26 (lección de tipos del 26 al 30, uno por tipo).
- **Reglas de deducción:** el material del villano decide el elemento (hielo → fuego, piedra → lava, metal → rayo…), su postura decide la altura (vuela → alto, se arrastra → bajo) y su comportamiento decide el tipo (lejos → disparo, son muchos → explosión, caparazón → golpe, lanza proyectiles → escudo, presume de su forma → mutación).
- **Tramos:** Aprender (1–25), Combinar (26–75), Dominar (76–150), Maestría (151–250).
- **Hadas:** El Hada de los Elementos, El Hado del Amor, El Hada Helada, El Hado de los Sabores, El Hado Oscuro y El Hada Mantium. El nombre siempre lleva su artículo.
- **Fases:** siete, una por tramo entre hadas (1–10 aldea y tutorial, 11–25, 26–55, 56–105, 106–165, 166–225, 226–250). Nombres y lemas en `datos/historia.json`.
- **Acertijos:** en combate se ve el apodo del villano, su frase y, si hay mecánica nueva, el consejo; nunca la descripción. Al vencerlo se descubre el nombre real («¡Era el Murciélago de brasas!») y pasa al bestiario.
- **Pendiente para más adelante:** un contador arriba cuando falten 3 villanos para la siguiente hada.

## Flujo de la app

1. **Primera vez** (sin partida guardada): viñetas de la historia → rótulo de la fase 1 → tutorial (villanos 1–10), sin menú. En la viñeta que nombra a Grisaldo, él sale de la oscuridad entre humo gris (noche sin luna) y se apaga al pasar de viñeta; en el resto, el mago.
2. **Fin del tutorial:** fuegos y chispas con el mago celebrando → El Hada de los Elementos «¡Liberada!» → texto del final del tutorial → explicación guiada del menú, botón a botón → mapa.
3. **Al volver a abrir:** menú principal con Continuar (→ mapa), Grimorio, Libro de cuentos y Bestiario.
4. **Mapa:** un punto por fase; las terminadas marcadas, la actual destacada, las que no están en el prototipo como «Próximamente». Grisaldo, en pequeño, espera junto a la última (La Torre de los Farolillos) hasta que se termine. Al elegir una: rótulo animado (Fase N, nombre, lema) y su primer villano.
5. **Fin de fase:** su hada se libera, la partida se guarda y se vuelve al mapa. Si pierdes, vuelves al inicio de la fase.
6. **Partida guardada:** hadas liberadas y fase alcanzada (se guardan en el hada); elementos descubiertos, hechizos acertados y bestiario (se apuntan al momento).
7. **Grimorio:** los elementos conocidos con su línea y la silueta de los que faltan; los hechizos con nombre que ya has lanzado con éxito, el resto «???». **Libro:** los cuentos de las hadas liberadas. **Bestiario:** villanos vencidos con su dibujo, nombre real, apodo y descripción.
8. **Modo desarrollador** (abajo, para pruebas): empezar en cualquier villano directo al combate, ver las hadas y borrar la partida.

En los sprites, solo lo opaco es cuerpo: lo semitransparente (sombra de contacto, vapor) no destella al golpear, no se convierte con la mutación y no entra en la silueta ni en el borde de los efectos.

Los datos de cada villano: reglas en `datos/villanos_reglas.json` (jugabilidad) y textos en `datos/villanos_textos.json` (cuentacuentos); `src/juego/ensambla.py` los junta con la historia, los cuentos y el grimorio en `build/index.html`.
