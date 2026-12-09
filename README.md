# wizardGame

Juego de deducción en pixel art para Android. Un mago se enfrenta a villanos uno a uno: hay que leer su aspecto y lo que dicen para descubrir su debilidad y lanzar el hechizo correcto antes de su tercer ataque. El hechizo se elige en una rueda de tres anillos: **altura** (alto, medio, bajo), **elemento** (fuego, agua, tierra, aire y sus mezclas) y **tipo** (disparo, explosión, escudo, golpe, mutación).

- Documento de diseño (reglas, villanos, hadas, monetización): https://claude.ai/artifact/LjPKjN9aw5YANWNQCvrXyd
- Prototipo jugable publicado: https://claude.ai/artifact/XhyvpcZSLcmB7awep49nH9

## Estado

El prototipo se juega del villano 1 al 55, hasta la tercera hada, con animaciones de ataque, remates por elemento y cinemáticas de las hadas. El arte está pasando a doble resolución (escena de 320×288). El avance villano a villano está en [`TAREAS.md`](TAREAS.md).

## Estructura

```
wizardGame/
├── CLAUDE.md                 instrucciones de trabajo para Claude (cualquier sesión las lee al empezar)
├── TAREAS.md                 tareas por dominio (arte, historias, jugabilidad) y su estado
├── .claude/agents/           agentes: artista, revisor, cuentacuentos, jugabilidad
├── datos/
│   ├── villanos_reglas.json  orden y solución de cada villano (jugabilidad)
│   └── villanos_textos.json  nombre, aspecto y frases de cada villano (cuentacuentos)
├── docs/
│   ├── estilo.md             cómo se dibuja un villano: reglas y lista de comprobación
│   ├── diseno.md             resumen del diseño del juego y enlace al documento completo
│   ├── historias/            libro de cuentos y leyendas, grimorio
│   └── img/                  referencias aprobadas (el cíclope es el modelo)
├── src/
│   ├── arte/                 herramientas de dibujo: composición por piezas, sombreado, rutas
│   ├── personajes/
│   │   ├── hd/               personajes a doble resolución (el método actual)
│   │   └── legado/           personajes a la resolución antigua y variantes (se irán sustituyendo)
│   ├── juego/                plantilla HTML del prototipo y el script que lo monta
│   └── fx/                   entrada de efectos y la librería pixelfx (MIT) en vendor/
├── assets/
│   ├── sprites/hd/           sprites a doble resolución: si existe uno aquí, el juego usa este
│   ├── sprites/1x/           sprites antiguos
│   ├── sprites/mago_frontal/ el mago de frente, en 7 capas para skins
│   ├── ui/                   maquetas de la interfaz
│   └── fx/pfx.js             efectos ya empaquetados
├── herramientas/             ejecutor de scripts y vistas previas ampliadas
├── pruebas/                  pruebas que juegan el prototipo en un navegador sin pantalla
└── build/                    (no se sube) prototipo montado y imágenes de revisión
```

## Cómo se trabaja

El proyecto se reparte en tres dominios, cada uno con su agente en `.claude/agents/`: el **artista** (todo lo que se ve, con un **revisor** que comprueba cada dibujo en bucle), el **cuentacuentos** (todo lo que se lee) y **jugabilidad** (todo lo que se juega). Cada uno es dueño de sus archivos, así que pueden avanzar a la vez. El detalle está en `CLAUDE.md`.

Desde [claude.ai/code](https://claude.ai/code) (o la app del móvil) se abre una sesión sobre este repositorio y se pide, por ejemplo: «avanza una tarea de cada dominio de `TAREAS.md`».

## Cómo se usa

Requisitos: Python 3.11 o superior y, para las pruebas, Chromium de Playwright.

```sh
pip install -r requirements.txt
python3 -m playwright install chromium
```

Todos los scripts se lanzan desde la raíz con `herramientas/py`, que pone las carpetas de `src/` en el camino de Python:

```sh
herramientas/py src/personajes/hd/villanos_hd.py T01      # dibuja un personaje a 2x en assets/sprites/hd/
herramientas/py herramientas/ver.py 4 T01 T02             # vista ampliada en build/revision/ver.png
herramientas/py src/juego/ensambla.py                     # monta el prototipo en build/index.html
herramientas/py pruebas/jugar_soluciones.py               # juega del 13 al 55 con la solución de cada uno
herramientas/py pruebas/escenas.py                        # captura cada villano en escena
```

Para volver a empaquetar los efectos (solo si se añade uno nuevo a `src/fx/entrada.js`):

```sh
cd src/fx && npm install && npm run build
```

## Créditos

Los efectos usan [pixelfx](https://github.com/patch-gg/pixelfx) (licencia MIT, © 2026 Patch y Hugo Duprez); el estilo sigue el de los efectos de Sprite Fusion.
