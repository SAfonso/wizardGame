# Diseño del juego (resumen)

El documento completo y vivo está en https://claude.ai/artifact/LjPKjN9aw5YANWNQCvrXyd. Este resumen es solo para orientarse; ante cualquier duda manda el documento.

- **Partida:** 250 villanos seguidos, con hadas que guardan el progreso en los villanos 10, 25, 55, 105, 165 y 225. Si pierdes, vuelves a la última hada.
- **Combate:** tres intentos por villano. Si fallas, el villano reacciona con una pista parcial y ataca; los dos primeros ataques se esquivan solos y el tercero termina la partida.
- **Hechizo:** altura + elemento + tipo. El tipo aparece en el villano 26 (lección de tipos del 26 al 30, uno por tipo).
- **Reglas de deducción:** el material del villano decide el elemento (hielo → fuego, piedra → lava, metal → rayo…), su postura decide la altura (vuela → alto, se arrastra → bajo) y su comportamiento decide el tipo (lejos → disparo, son muchos → explosión, caparazón → golpe, lanza proyectiles → escudo, presume de su forma → mutación).
- **Tramos:** Aprender (1–25), Combinar (26–75), Dominar (76–150), Maestría (151–250).
- **Hadas:** El Hada de los Elementos, El Hado del Amor, El Hada Helada, El Hado de los Sabores, El Hado Oscuro y El Hada Mantium. El nombre siempre lleva su artículo.
- **Pendiente para más adelante:** un contador arriba cuando falten 3 villanos para la siguiente hada.

Los datos de cada villano del prototipo (nombre, frase, pistas, solución, alternativas, épica) están en el array `V` de `src/juego/plantilla.html`.
