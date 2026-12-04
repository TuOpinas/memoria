#!/usr/bin/env python3
"""Prepara, en el contenedor, la llamada que trae scripts del plugin a la computadora.

La computadora no ve el plugin y su $HOME empieza vacío en cada sesión. Este script
corre donde sí está el plugin y imprime cuatro líneas (desde la 1.25.1 lo corre la skill
sesion al abrir un proyecto, no el aviso de arranque, que ya no las lleva):

  VERSION <versión del plugin>
  METODO <primera línea del metodo.md del plugin>
  DESCARGA <comando para device_bash: trae cada archivo del repositorio en esa versión y lo comprueba>
  REINTENTO <el mismo comando con main en lugar de v<versión>>

De DESCARGA y REINTENTO se usa lo que va detrás de la etiqueta y su espacio.

Un archivo que ya está en el destino con la huella del plugin no se vuelve a traer. Si un script importa context_core
(desde P58 vive una sola vez en lib/context_core del plugin), la descarga trae también el paquete a context_core/ junto
a él, cada archivo comprobado por su huella como el script. El comando
termina en `sha256sum -c`, así que detrás se le añade ` && <lo que se corre>` y eso solo corre
si todos los archivos cuadran.

Uso: python3 prepare.py <destino en la computadora> <ruta dentro del plugin>... [--trabajo <carpeta de trabajo>]
     python3 prepare.py '$HOME/tablero' skills/board/build_view.py skills/board/apply_changes.py --trabajo <trabajo>

Con --trabajo deja la carpeta de trabajo lista para la puesta al día del tablero: la crea, vacía lo que haya de otra
corrida o de otro tablero (`base`, `salida`, `cola`, `cierres`, `copia-tablero` y, con --copia, la copia de los archivos de
la raíz), borra lo que la corrida anterior copió con Write (`retenidos.json`, `ajenos.json`, los .jsonl de la base, el inventario, el juicio, el enfoque y el prompt) y escribe `inicio.json` con el instante en que empieza, del que
upload_plan.py saca la duración. Corre antes que nada, también sin consola.
"""
import hashlib
import json
import os
import re
import shlex
import sys

REPO = "https://raw.githubusercontent.com/decisionbits/plugins"
USA_PAQUETE = re.compile(rb"^\s*(?:from|import)\s+context_core\b", re.M)


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    trabajo = copia = None
    for nombre in ("--trabajo", "--copia"):
        if nombre in argv:
            i = argv.index(nombre)
            valor = argv[i + 1] if len(argv) > i + 1 else None
            argv = argv[:i] + argv[i + 2:]
            if nombre == "--trabajo":
                trabajo = valor
            else:
                copia = valor
    destino, rutas = argv[1], argv[2:]
    if trabajo:
        import shutil, datetime
        os.makedirs(trabajo, exist_ok=True)
        # lo de otra corrida o de otro tablero se va: la base entera (meta/estado se vuelve a bajar en 1a), la salida,
        # la cola, los cierres y la copia de los archivos de la raíz (si se dio con --copia)
        for sub in ("base", "salida", "cola", "cierres", "copia-tablero"):
            shutil.rmtree(os.path.join(trabajo, sub), ignore_errors=True)
        if copia:
            shutil.rmtree(copia, ignore_errors=True)
        # lo que la corrida escribe con la herramienta Write (1.25.4) se borra, para que una copia que esta corrida no
        # hizo no se lea como suya; Write solo crea archivos nuevos o reescribe los que esta misma sesión escribió.
        # retenidos.json y ajenos.json que falten cuentan como listas vacías
        for nombre in ("retenidos.json", "ajenos.json", "cola.jsonl", "cierres.jsonl", "publicado.jsonl", "inventario.json",
                       "juicio.json", "enfoque.json", "prompt-tarea.txt", "huecos.json"):
            try:
                os.remove(os.path.join(trabajo, nombre))
            except FileNotFoundError:
                pass
        with open(os.path.join(trabajo, "inicio.json"), "w", encoding="utf-8") as f:
            json.dump({"inicio": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}, f)
    plugin = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(plugin, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    with open(os.path.join(plugin, "metodo.md"), encoding="utf-8") as f:
        metodo = f.readline().rstrip("\n")
    huellas = []
    paquete = False
    for r in rutas:
        p = os.path.join(plugin, r)
        if os.path.isabs(r) or ".." in r.split("/") or not os.path.isfile(p):
            print(f"No está en el plugin: {r}", file=sys.stderr)
            return 1
        with open(p, "rb") as f:
            datos = f.read()
        huellas.append((os.path.basename(r), r, hashlib.sha256(datos).hexdigest()))
        paquete = paquete or USA_PAQUETE.search(datos) is not None
    if paquete:
        # P58: el script importa context_core, que vive una sola vez en lib/ del plugin; se trae entero a context_core/
        # junto al script, cada archivo con su huella, y el script lo encuentra ahí (packages/context-core/inline.py)
        for n in sorted(os.listdir(os.path.join(plugin, "lib", "context_core"))):
            if n.endswith(".py"):
                with open(os.path.join(plugin, "lib", "context_core", n), "rb") as f:
                    huellas.append((f"context_core/{n}", f"lib/context_core/{n}", hashlib.sha256(f.read()).hexdigest()))
    nombres = [n for n, _, _ in huellas]
    if len(set(nombres)) != len(nombres):
        print("Dos rutas con el mismo nombre de archivo se pisarían en el destino", file=sys.stderr)
        return 1
    # el destino va entre comillas dobles para que $HOME se expanda en la computadora
    if '"' in destino or "`" in destino:
        print("El destino no puede llevar comillas ni acentos graves", file=sys.stderr)
        return 1

    def comando(ref):
        partes = [f'mkdir -p "{destino}"', f'cd "{destino}"'] + (["mkdir -p context_core"] if paquete else [])
        for nombre, ruta, h in huellas:
            n = shlex.quote(nombre)
            url = shlex.quote(f"{REPO}/{ref}/plugins/decisionbits-local/{ruta}")
            partes.append(f"{{ echo '{h}  {nombre}' | sha256sum -c --status 2>/dev/null || curl -sfL --compressed -o {n} {url}; }}")
        lista = " ".join(f"{h} {shlex.quote(n)}" for n, _, h in huellas)
        partes.append(f"printf '%s  %s\\n' {lista} | sha256sum -c --quiet")
        return " && ".join(partes)

    print(f"VERSION {version}")
    print(f"METODO {metodo}")
    print(f"DESCARGA {comando('v' + version)}")
    print(f"REINTENTO {comando('main')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
