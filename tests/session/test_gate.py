#!/usr/bin/env python3
"""Tests the gate of the plugin's minimum version (1.26): a root whose guia.md declares «Versión mínima del plugin» is read
with any plugin, but only a plugin of that version or newer writes. On the made-up root of tests/board/root.

Use: python3 tests/session/test_gate.py

Checks that open.py opens read-only (the box's row, the RESPONSE's step, without the board's queue or the migration),
that close.py, apply_changes.py and build_view.py's verdict refuse with code 6 without writing anything, that with the
exact version everything goes on as before, that a section without a version closes (does not open) the gate, and that the
version the four scripts carry in ESTE_PLUGIN is plugin.json's (release.sh sets it).
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
PL = HERE.parent.parent / "plugins" / "decisionbits-local"
OPEN, CLOSE = PL / "skills/session/open.py", PL / "skills/session/close.py"
APPLY, BUILD = PL / "skills/board/apply_changes.py", PL / "skills/board/build_view.py"
VERSION = json.loads((PL / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


def higher(v):
    a, b, c = (int(x) for x in v.split("."))
    return f"{a}.{b + 1}.0"


def root(section=None):
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    shutil.copytree(HERE.parent / "board" / "root", r)
    old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
    for d, _, fs in os.walk(r):
        for n in fs:
            os.utime(os.path.join(d, n), (old, old))
    if section is not None:
        g = r / "guia.md"
        g.write_text(g.read_text(encoding="utf-8").rstrip("\n") + "\n\n## Versión mínima del plugin\n" + section + "\n", encoding="utf-8")
        os.utime(g, (old, old))
    return r


def snapshot(r):
    return {p: p.read_bytes() for p in r.rglob("*") if p.is_file()}


def run(*a):
    p = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def close(r):
    f = r.parent / "cambios.json"
    today = subprocess.run([sys.executable, "-c", "import datetime, zoneinfo; print(datetime.datetime.now(zoneinfo.ZoneInfo('America/Mexico_City')).date())"],
                           capture_output=True, text=True).stdout.strip()
    f.write_text(json.dumps({"sesion": f"## {today}\nTema: prueba de la puerta.\nAvances: nada.\nSesión de: Ana Prueba · plugin {VERSION}"}, ensure_ascii=False), encoding="utf-8")
    return run(CLOSE, r, "ventas/cuentas", f, "--cuenta", "ana@ejemplo.test", "--cualquier-fecha")


def apply(r):
    queue = r.parent / "cola.json"
    queue.write_text(json.dumps([{"id": "f1", "tipo": "fecha", "proyecto": "ventas--cuentas",
                                  "paso": "Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta.",
                                  "fecha_anterior": "2026-10-06", "fecha_nueva": "2026-10-09"}]), encoding="utf-8")
    return run(APPLY, r, queue, "--cuenta", "ana@ejemplo.test")


print("The scripts' version")
for s in (OPEN, CLOSE, APPLY, BUILD):
    m = re.search(r'^ESTE_PLUGIN = "([0-9.]+)"', s.read_text(encoding="utf-8"), re.M)
    ok(m and m.group(1) == VERSION, f"{s.name} carries ESTE_PLUGIN = {VERSION}, plugin.json's")

print("A root with a minimum version newer than the plugin")
R = root(f"{higher(VERSION)}. Con un plugin anterior, esta carpeta se lee pero no se escribe.")
before = snapshot(R)
c, o = run(OPEN, R, "ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "=== PROJECT" in o, "open.py reads the same: the project comes out whole")
ok(f"WRITING: READ ONLY (plugin {VERSION}, the root's minimum {higher(VERSION)})" in o, "open.py says WRITING: READ ONLY with both versions")
ok("| **Solo lectura:** Tu plugin memoria es la " in o and "Customize → Plugins" in o, "the box carries the «Solo lectura» row with how to update")
ok("This conversation is read-only in the folder" in o, "the RESPONSE says nothing is written")
ok("la cola del tablero" not in o, "without the board's queue: resolving it is writing")
ok("ana@ejemplo.test: writes in nothing: READ ONLY" in o, "ACCOUNT says the account writes in nothing")
ok("## Versión mínima del plugin" not in o.split("=== GUIDE", 1)[1].split("===", 1)[0], "the section is not repeated in GUIDE: it goes in WRITING")
c, o = run(OPEN, R, "--minima", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "| **Solo lectura:**" in o, "the minimal opening also carries the «Solo lectura» row")
c, o = close(R)
ok(c == 6 and json.loads(o.strip().splitlines()[-1]).get("solo_lectura") is True, "close.py refuses with 6 and «solo_lectura»")
c, o = apply(R)
ok(c == 6 and "READ ONLY:" in o, "apply_changes.py refuses with 6")
c, o = run(BUILD, R, "--veredicto-metodo", (PL / "metodo.md").read_text(encoding="utf-8").splitlines()[0])
ok(c == 6 and o.startswith("READ ONLY:"), "the board's verdict stops with 6: the update does not go on")
ok(snapshot(R) == before, "nothing in the root changed")

print("A root whose minimum version is the plugin's")
R = root(f"{VERSION}. Con un plugin anterior, esta carpeta se lee pero no se escribe.")
c, o = run(OPEN, R, "ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and f"WRITING: open (plugin {VERSION}, the root's minimum {VERSION})" in o and "Solo lectura" not in o, "open.py opens for writing")
ok("la cola del tablero" not in o, "without the board's queue: since 2.0.0 the opening does not read it (P59)")
c, o = close(R)
ok(c == 0 and "Sesión de: Ana Prueba" in (R / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "close.py writes")
c, o = apply(R)
ok(c == 0 and json.loads(o)["aplicados"], "apply_changes.py applies")
c, o = run(BUILD, R, "--veredicto-metodo", (PL / "metodo.md").read_text(encoding="utf-8").splitlines()[0])
ok(c == 0 and not o.startswith("READ ONLY"), "the board's verdict comes out as always")

print("A section that does not say which version")
R = root("La que diga el administrador.")
before = snapshot(R)
c, o = run(OPEN, R, "ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("WRITING: READ ONLY" in o and "no dice qué versión" in o, "open.py takes it as closed and says why")
c, o = close(R)
ok(c == 6, "close.py refuses")
ok(snapshot(R) == before, "nothing in the root changed")

print("A root without the section")
R = root()
c, o = run(OPEN, R, "ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "WRITING:" not in o and "Solo lectura" not in o, "open.py says nothing about the gate")
c, o = close(R)
ok(c == 0, "close.py writes as always")

print("All good." if not failures else f"{failures} failure(s).")
sys.exit(1 if failures else 0)
