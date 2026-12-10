# wizardGame: instrucciones de trabajo

Juego de deducción en pixel art para Android (ver `README.md` y `docs/diseno.md`). El dueño es Sergio; habla en español y todo el proyecto (código, comentarios, documentos) va en español.

## Antes de tocar nada

- Mira `TAREAS.md`: está dividido en tres dominios (Arte, Historias, Jugabilidad) con el estado de cada tarea.
- Todos los scripts se lanzan desde la raíz con `herramientas/py <script>` (pone `src/*` en el camino de Python).

## Tres dominios, tres agentes

La sesión principal coordina y reparte; no dibuja, no escribe historias y no toca reglas ella misma. Cada agente es dueño de sus archivos y solo edita los suyos, así que pueden trabajar a la vez.

| Agente | Dominio | Es dueño de |
|--------|---------|-------------|
| `artista` | Todo lo que se ve: mago, villanos, variantes, hadas, fondos, interfaz | `src/arte/`, `src/personajes/`, `assets/sprites/`, `assets/ui/`, `docs/estilo.md`, `docs/img/` |
| `cuentacuentos` | Todo lo que se lee: frases y pistas de los villanos, libro de cuentos y leyendas, grimorio, textos de hadas | `datos/villanos_textos.json`, `datos/historia.json`, `datos/cuentos.json`, `datos/grimorio.json`, `docs/historias/` |
| `jugabilidad` | Todo lo que se juega: reglas y soluciones, rueda, combate, dificultad, animaciones y efectos, uso de la app | `datos/villanos_reglas.json`, `src/juego/`, `src/fx/`, `assets/fx/`, `pruebas/`, `docs/diseno.md` |

Más el `revisor`, que no tiene dominio propio: es el segundo par de ojos del artista y no edita nada.

- **En paralelo:** si Sergio pide avanzar en varias cosas, lanza a la vez un agente por dominio, cada uno con su tarea de `TAREAS.md`. Dos tareas del mismo dominio, una detrás de otra (se pisarían los archivos).
- **Peticiones entre dominios:** si un agente necesita algo de otro (un texto, un dibujo, una regla), no lo hace él: lo apunta en la sección del otro dominio con «(pide: …)». Al acabar la tanda, la sesión principal lanza esas peticiones.
- Cada agente actualiza solo su sección de `TAREAS.md`.
- **Mucho arte a la vez:** se puede repartir entre varios artistas en paralelo, cada uno en su propia copia del repo (`git worktree`, una rama `arte-N`) y con sus familias nuevas en `src/personajes/hd/familias/`. Cada carril es dueño de archivos distintos (`villanos_hd.py`, `hd2.py` o sus familias). Los artistas de carril no tocan `TAREAS.md`: la sesión principal apunta los estados y junta las ramas.

## Bucle de arte (artista + revisor)

1. Marca la tarea como `en curso`.
2. Lanza al **artista** con el identificador y, si los hay, los comentarios de Sergio o del revisor. Dibuja, genera el PNG en `assets/sprites/hd/` y una vista ampliada en `build/revision/`.
3. Lanza al **revisor** con el identificador y la ruta de la imagen, sin pasarle nada del razonamiento del artista. Devuelve `APROBADO` o fallos concretos.
4. Si hay fallos, vuelve al paso 2 con esa lista. Máximo 3 vueltas; si a la tercera no está aprobado, marca `necesita a Sergio` con los fallos pendientes.
5. Con el visto bueno del revisor, marca `en revisión de Sergio`. Solo Sergio pasa una tarea a `aprobado`.

## Al terminar una tanda

- `herramientas/py src/juego/ensambla.py` y las pruebas de `pruebas/` (sin errores y cada villano cae con su solución).
- Para Sergio: una hoja con el antes y el después de lo que haya cambiado y un resumen por dominio.
- Commit con un mensaje que diga qué cambia en cada dominio. Si hay herramienta de artefactos, publica `build/index.html` y `assets/fx/pfx.js` en el prototipo (enlace en `README.md`).

## Reglas que no se negocian

- No cambies qué es un villano, sus pistas ni su solución sin que lo pida Sergio. Redibujar o reescribir es subir la calidad, no reinventar.
- No marques nada como aprobado por Sergio.
- Si Sergio devuelve algo, copia su comentario a la tarea; si es un fallo de arte que puede repetirse, añádelo a «Fallos que ya ha señalado Sergio» en `docs/estilo.md`.
- Las propuestas y lo aparcado no se hacen sin que Sergio lo confirme. Nada parecido a Darth Vader, sables de luz ni martillos de Thor, ni nada con derechos de otros.
