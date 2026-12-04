#!/usr/bin/env python3
"""P62 · The rest in English · scenario 7: Python 3.9.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: everything still runs with Python 3.9, and nothing new is imported.

How:
- every .py of the plugin (`plugins/decisionbits-local/`), of `tests/` and of `scripts/` is read with the Python 3.9
  grammar (`ast.parse(..., feature_version=(3, 9))`); with a `python3.9` on the PATH, each is also compiled by it, and if
  there is none the test says so and does not fail for it;
- the top-level modules the plugin's .py files import, other than the plugin's own (a module that is a .py of the plugin,
  and `context_core`), are a subset of the ones the plugin imported before P62 (the «imports» of P62_reference.json, the
  union over `plugins/memoria/` at 9fa7fca). A plugin module renamed by the pass (`espejo` -> `mirror`) is the plugin's
  own, so it is not new.

Usage, from the repository root: python3 -I pruebas/aceptacion/P62_python_39.py (0 passes, 1 fails, 2 could not be set
up). `--write-reference` stores the imports of the pre-P62 plugin.
"""
import ast, json, pathlib, shutil, subprocess, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
OLD = REPO / "plugins" / "memoria"
NEW = REPO / "plugins" / "decisionbits-local"
COMPILE = ("import sys\nbad = 0\nfor f in sys.argv[1:]:\n    try:\n        compile(open(f, encoding='utf-8').read(), f, 'exec')\n"
           "    except SyntaxError as e:\n        bad += 1\n        print(f'{f}: {e}')\nsys.exit(1 if bad else 0)\n")


class SetUp(Exception):
    pass


def modules(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            yield n.module.split(".")[0]


def external_imports(plugin):
    own = {f.stem for f in plugin.rglob("*.py")} | {"context_core"}
    found = {}
    for f in sorted(plugin.rglob("*.py")):
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for m in modules(tree):
            if m not in own:
                found.setdefault(m, set()).add(f.relative_to(plugin).as_posix())
    return found


def write_reference():
    if not OLD.is_dir():
        raise SetUp(f"no {OLD}")
    names = sorted(external_imports(OLD))
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data["imports"] = names
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «imports» in {REFERENCE.name}: {len(names)} modules")


def python_39(problems):
    try:
        before = set(json.loads(REFERENCE.read_text(encoding="utf-8"))["imports"])
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «imports»: {ex}")
    gone = [str(d.relative_to(REPO)) for d in (NEW, REPO / "tests", REPO / "scripts") if not d.is_dir()]
    if gone:
        problems.append("the new layout is not there yet: " + ", ".join(gone))
        return
    files = sorted(set(NEW.rglob("*.py")) | set((REPO / "tests").rglob("*.py")) | set((REPO / "scripts").rglob("*.py")))
    for f in files:
        try:
            ast.parse(f.read_text(encoding="utf-8"), filename=str(f), feature_version=(3, 9))
        except SyntaxError as ex:
            problems.append(f"{f.relative_to(REPO)} is not Python 3.9: {ex}")
    py39 = shutil.which("python3.9")
    if py39:
        r = subprocess.run([py39, "-I", "-c", COMPILE, *map(str, files)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, errors="replace")
        if r.returncode != 0:
            problems.append("python3.9 does not compile: " + r.stdout.strip()[-600:])
        else:
            print(f"      ({len(files)} files compiled with {py39})")
    else:
        print(f"      (no python3.9 on this machine: the {len(files)} files were read with the 3.9 grammar only)")
    for m, where in sorted(external_imports(NEW).items()):
        if m not in before:
            problems.append(f"«{m}» is imported now and was not before P62: {', '.join(sorted(where)[:4])}")


def main():
    if "--write-reference" in sys.argv[1:]:
        try:
            write_reference()
        except SetUp as ex:
            print(f"Could not write the reference: {ex}")
            return 2
        return 0
    failures = 0
    try:
        for title, case in [("Python 3.9", python_39)]:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
