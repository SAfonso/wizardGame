# Diseño del juego (resumen)

El documento completo y vivo está en https://claude.ai/artifact/LjPKjN9aw5YANWNQCvrXyd. Este resumen es solo para orientarse; ante cualquier duda manda el documento.

- **Partida:** 250 villanos seguidos, con hadas que guardan el progreso en los villanos 10, 25, 55, 105, 165 y 225. Si pierdes, vuelves a la última hada.
- **Combate:** tres intentos por villano. Si fallas, el villano reacciona con una pista parcial y ataca; los dos primeros ataques se esquivan solos y el tercero termina la partida.
- **Hechizo:** altura + elemento + tipo. El tipo aparece en el villano 26 (lección de tipos del 26 al 30, uno por tipo).
- **Rueda:** al abrirla corre el haz de luz: 15, 13 y 11 segundos en el primer, segundo y tercer intento. Cuando hay alturas (villano 8 en adelante) se elige en orden altura → elemento → tipo: sin altura los elementos están apagados y no se eligen («Primero la altura»); cambiar de altura después mantiene el elemento.
- **Nombre del hechizo:** encima de las fichas se forma el nombre, y es el que sale al lanzar. Del 1 al 7, el elemento («Aire»); con alturas, un disparo («Disparo de hielo», «Disparo alto de hielo», «Disparo bajo de ventisca»; Medio no se nombra); con tipos, el tipo con su concordancia («Escudo alto de arena», «Explosión baja de rayo», «Golpe de fuego»; explosión y mutación, femeninos). Mientras falta el tipo se dice «Hechizo alto de arena».
- **Reglas de deducción:** el material del villano decide el elemento (hielo → fuego, piedra → lava, metal → rayo…), su postura decide la altura (vuela → alto, se arrastra → bajo) y su comportamiento decide el tipo (lejos → disparo, son muchos → explosión, caparazón → golpe, lanza proyectiles → escudo, presume de su forma → mutación).
- **Tramos:** Aprender (1–25), Combinar (26–75), Dominar (76–150), Maestría (151–250).
- **Hadas:** El Hada de los Elementos, El Hado del Amor, El Hada Helada, El Hado de los Sabores, El Hado Oscuro y El Hada Mantium. El nombre siempre lleva su artículo.
- **Pendiente para más adelante:** un contador arriba cuando falten 3 villanos para la siguiente hada.

Los datos de cada villano del prototipo (nombre, frase, pistas, solución, alternativas, épica) están en el array `V` de `src/juego/plantilla.html`.
