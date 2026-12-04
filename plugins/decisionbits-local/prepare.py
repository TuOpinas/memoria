#!/usr/bin/env python3
"""Prepares, in the container, the call that brings the plugin's scripts to the computer.

The computer does not see the plugin and its $HOME starts empty in each session. This script
runs where the plugin is and prints four lines (since 1.25.1 the session skill runs it
when opening a project, not the start notice, which no longer carries them):

  VERSION <the plugin's version>
  METODO <first line of the plugin's metodo.md>
  DESCARGA <command for device_bash: brings each file of the repository at that version and checks it>
  REINTENTO <the same command with main instead of v<version>>

Of DESCARGA and REINTENTO, what goes after the label and its space is used.

A file that is already at the destination with the plugin's hash is not brought again. If a script imports context_core
(since P58 it lives only once, in the plugin's lib/context_core), the download also brings the package to context_core/
beside it, each file checked by its hash like the script. The command
ends in `sha256sum -c`, so ` && <what is run>` is appended after it and that only runs
if all the files match.

Use: python3 prepare.py <destination on the computer> <path inside the plugin>... [--trabajo <work folder>]
     python3 prepare.py '$HOME/tablero' skills/board/build_view.py skills/board/apply_changes.py --trabajo <trabajo>

With --trabajo it leaves the work folder ready for the board's update: it creates it, empties what is left from another
run or another board (`base`, `salida`, `cola`, `cierres`, `copia-tablero` and, with --copia, the copy of the root's
files), deletes what the previous run copied with Write (`retenidos.json`, `ajenos.json`, the base's .jsonl files, the inventory, the judgment, the focus and the prompt) and writes `inicio.json` with the instant it starts, from which
upload_plan.py takes the duration. It runs before anything else, also without a console.
"""
import hashlib
import json
import os
import re
import shlex
import sys

REPO = "https://raw.githubusercontent.com/decisionbits/plugins"
USES_PACKAGE = re.compile(rb"^\s*(?:from|import)\s+context_core\b", re.M)


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    work = copy_dir = None
    for name in ("--trabajo", "--copia"):
        if name in argv:
            i = argv.index(name)
            value = argv[i + 1] if len(argv) > i + 1 else None
            argv = argv[:i] + argv[i + 2:]
            if name == "--trabajo":
                work = value
            else:
                copy_dir = value
    dest, paths = argv[1], argv[2:]
    if work:
        import shutil, datetime
        os.makedirs(work, exist_ok=True)
        # what is left from another run or another board goes: the whole base (meta/estado is downloaded again in 1a), the
        # output, the queue, the closes and the copy of the root's files (if given with --copia)
        for sub in ("base", "salida", "cola", "cierres", "copia-tablero"):
            shutil.rmtree(os.path.join(work, sub), ignore_errors=True)
        if copy_dir:
            shutil.rmtree(copy_dir, ignore_errors=True)
        # what the run writes with the Write tool (1.25.4) is deleted, so that a copy this run did not make is not read
        # as its own; Write only creates new files or rewrites those this same session wrote.
        # missing retenidos.json and ajenos.json count as empty lists
        for name in ("retenidos.json", "ajenos.json", "cola.jsonl", "cierres.jsonl", "publicado.jsonl", "inventario.json",
                       "juicio.json", "enfoque.json", "prompt-tarea.txt", "huecos.json"):
            try:
                os.remove(os.path.join(work, name))
            except FileNotFoundError:
                pass
        with open(os.path.join(work, "inicio.json"), "w", encoding="utf-8") as f:
            json.dump({"inicio": datetime.datetime.now().astimezone().isoformat(timespec="seconds")}, f)
    plugin = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(plugin, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        version = json.load(f)["version"]
    with open(os.path.join(plugin, "metodo.md"), encoding="utf-8") as f:
        method_line = f.readline().rstrip("\n")
    digests = []
    package = False
    for r in paths:
        p = os.path.join(plugin, r)
        if os.path.isabs(r) or ".." in r.split("/") or not os.path.isfile(p):
            print(f"No está en el plugin: {r}", file=sys.stderr)
            return 1
        with open(p, "rb") as f:
            data = f.read()
        digests.append((os.path.basename(r), r, hashlib.sha256(data).hexdigest()))
        package = package or USES_PACKAGE.search(data) is not None
    if package:
        # P58: the script imports context_core, which lives only once in the plugin's lib/; it is brought whole to
        # context_core/ beside the script, each file with its hash, and the script finds it there (packages/context-core/inline.py)
        for n in sorted(os.listdir(os.path.join(plugin, "lib", "context_core"))):
            if n.endswith(".py"):
                with open(os.path.join(plugin, "lib", "context_core", n), "rb") as f:
                    digests.append((f"context_core/{n}", f"lib/context_core/{n}", hashlib.sha256(f.read()).hexdigest()))
    names = [n for n, _, _ in digests]
    if len(set(names)) != len(names):
        print("Dos rutas con el mismo nombre de archivo se pisarían en el destino", file=sys.stderr)
        return 1
    # the destination goes in double quotes so that $HOME expands on the computer
    if '"' in dest or "`" in dest:
        print("El destino no puede llevar comillas ni acentos graves", file=sys.stderr)
        return 1

    def command(ref):
        parts = [f'mkdir -p "{dest}"', f'cd "{dest}"'] + (["mkdir -p context_core"] if package else [])
        for name, path, h in digests:
            n = shlex.quote(name)
            url = shlex.quote(f"{REPO}/{ref}/plugins/decisionbits-local/{path}")
            parts.append(f"{{ echo '{h}  {name}' | sha256sum -c --status 2>/dev/null || curl -sfL --compressed -o {n} {url}; }}")
        listing = " ".join(f"{h} {shlex.quote(n)}" for n, _, h in digests)
        parts.append(f"printf '%s  %s\\n' {listing} | sha256sum -c --quiet")
        return " && ".join(parts)

    print(f"VERSION {version}")
    print(f"METODO {method_line}")
    print(f"DESCARGA {command('v' + version)}")
    print(f"REINTENTO {command('main')}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
