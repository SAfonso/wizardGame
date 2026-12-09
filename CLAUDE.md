# wizardGame: instrucciones de trabajo

Juego de deducción en pixel art para Android (ver `README.md` y `docs/diseno.md`). El dueño es Sergio; habla en español y todo el proyecto (código, comentarios, documentos) va en español.

## Antes de tocar nada

- Lee `docs/estilo.md` entero antes de dibujar o revisar un personaje. Es la norma; el cíclope (`docs/img/referencia_ciclope.png`) es el modelo de calidad.
- Mira `TAREAS.md` para saber qué toca y en qué estado está cada sprite.
- Todos los scripts se lanzan desde la raíz con `herramientas/py <script>` (pone `src/*` en el camino de Python).

## Flujo de un sprite: diseño por bucles

Cada sprite es una tarea de `TAREAS.md`. La sesión principal hace de coordinadora y no dibuja ella misma:

1. Marca la tarea como `en curso`.
2. Lanza el agente **disenador** (`.claude/agents/disenador.md`) con el identificador del sprite y, si los hay, los comentarios de Sergio o del revisor. El diseñador dibuja en `src/personajes/hd/villanos_hd.py`, genera el PNG en `assets/sprites/hd/` y una vista ampliada en `build/revision/`.
3. Lanza el agente **revisor** (`.claude/agents/revisor.md`) con el identificador y la ruta de la imagen ampliada, sin pasarle nada del razonamiento del diseñador. Devuelve `APROBADO` o una lista de fallos concretos.
4. Si hay fallos, vuelve al paso 2 con esa lista. Máximo 3 vueltas: si a la tercera no está aprobado, marca la tarea `necesita a Sergio` con los fallos pendientes y sigue con la siguiente.
5. Con el visto bueno del revisor, marca `en revisión de Sergio`. Solo Sergio pasa una tarea a `aprobado`.

Al terminar una tanda:

- `herramientas/py src/juego/ensambla.py` y las pruebas de `pruebas/` (que no haya errores y que cada villano caiga con su solución).
- Una hoja con el antes y el después de la tanda para Sergio.
- Commit con un mensaje que diga qué sprites cambian. Si hay herramienta de artefactos, publica `build/index.html` y `assets/fx/pfx.js` en el prototipo (enlace en `README.md`).

## Reglas que no se negocian

- No cambies el diseño de un villano (qué es, sus pistas, su solución) sin que lo pida Sergio. Redibujar es subir la calidad, no reinventar.
- No marques nada como aprobado por Sergio. No des por terminado un sprite que el revisor no ha aprobado.
- Si Sergio devuelve un sprite, copia su comentario a la tarea y añádelo a «Fallos que ya ha señalado Sergio» en `docs/estilo.md` si es un fallo que puede repetirse.
- Cosas aparcadas a propósito (no hacer sin que lo pida): contador de 3 villanos antes de cada hada; nada parecido a Darth Vader, sables de luz ni martillos de Thor.
