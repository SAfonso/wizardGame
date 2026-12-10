# Familias

Cada archivo `<familia>.py` de esta carpeta dibuja una familia de villanos (el dibujo base y sus variantes) y termina con su propio diccionario `GUIONES = {"ID": funcion, ...}`. `villanos_hd.py` los recoge todos al ejecutarse, así que se generan igual:

    herramientas/py src/personajes/hd/villanos_hd.py <ID>

Para usar las herramientas comunes: `from villanos_hd import guardar, tela, ojo, curva, lengua, hoja, ...` y `from hd2 import Comp, union_I, ...`.
