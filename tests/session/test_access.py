#!/usr/bin/env python3
"""Whether an area is restricted is decided by one rule only, context_core's (open.py's reading in 1.25.1), in the
opening, the board, permissions.py and the migration; verify.sh only reads the word of «Acceso» (review of 1.25.2, finding 10). With «Acceso:
Restringidas» the board of 1.25.2 gave the area open and open.py closed: now all of them read it restricted.

Use: python3 tests/session/test_access.py
"""
import json, pathlib, re, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import raiz_migrada, raiz_125
PL = pathlib.Path(__file__).resolve().parents[2] / "plugins" / "decisionbits-local"
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1
def run(*a):
    return subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True).stdout
def with_access(root, area, value):
    g = root / "guia.md"
    t = re.sub(r"(?m)^(\| `" + area + r"/` \|.*\| )(?:Restringida|Abierta)( \|)$", lambda m: m.group(1) + value + m.group(2), g.read_text(encoding="utf-8"))
    g.write_text(t, encoding="utf-8")
def board_areas(out_dir):
    out = {}
    def visit(x):
        if isinstance(x, dict):
            if isinstance(x.get("slug"), str) and "restringido" in x and "lectores" in x:
                out[x["slug"]] = x["restringido"]
            for v in x.values():
                visit(v)
        elif isinstance(x, list):
            for v in x:
                visit(v)
    for f in out_dir.rglob("*.json"):
        visit(json.loads(f.read_text(encoding="utf-8")))
    return out

print("One single rule of access to an area")
for form, (root, _) in (("1.22", raiz_migrada()), ("1.25", raiz_125())):
    with_access(root, "personas", "Restringidas")
    with_access(root, "operacion", "Abiertas")
    o = run(PL / "skills/session/open.py", root, "--cuenta", "carla@ejemplo.test", "--sin-fechas")
    ok(re.search(r"^- personas/ · restringida", o, re.M) and not re.search(r"^- operacion/ · restringida", o, re.M), f"{form}: the opening reads «Restringidas» closed and «Abiertas» open")
    s = pathlib.Path(tempfile.mkdtemp())
    run(PL / "skills/board/build_view.py", root, s, "--sin-fechas")
    a = board_areas(s)
    ok(a.get("personas") is True and a.get("operacion") is False, f"{form}: the board too (up to 1.25.2 it gave «Restringidas» open)")
    o = run(PL / "skills/session/permissions.py", root, "--plan")
    ok("area personas/ (declared restricted)" in o and "area operacion/ (declared" not in o, f"{form}: permissions.py too")
# 1.25, an «Acceso» that says neither Abierta nor Restringida: fails closed in the opening and the board; verify.sh asks to fix
# the cell and does not take «Todo el equipo» for a name
root, _ = raiz_125()
with_access(root, "operacion", "Restr.")
o = run(PL / "skills/session/open.py", root, "--cuenta", "carla@ejemplo.test", "--sin-fechas")
ok(re.search(r"^- operacion/ · restringida", o, re.M), "1.25: an «Acceso» that is not understood reads the area restricted in the opening")
s = pathlib.Path(tempfile.mkdtemp()); run(PL / "skills/board/build_view.py", root, s, "--sin-fechas")
ok(board_areas(s).get("operacion") is True, "and in the board")
v = subprocess.run(["bash", str(PL / "verify.sh"), str(root)], capture_output=True, text=True).stdout
ok(re.search(r"columna Acceso sin «Abierta» ni «Restringida»\s+operacion", v) and "«Todo el equipo», en «Quién la lee»" not in v,
   "verify.sh says «Acceso» is not understood, without taking «Todo el equipo» for a name")
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
