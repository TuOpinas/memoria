#!/usr/bin/env python3
"""The two copies of the restricted rule say the same: context_core (the session and the board, since step 0 of the
hosted version) and view.html (the page). It runs them with the same «Quién la lee» cells and compares.
Usage: parity.py <plugin root>. Exits with 1 if something differs or does not give what is expected."""
import json, pathlib, re, subprocess, sys
P = pathlib.Path(sys.argv[1])
# since step 0 of the hosted version, the restricted rule, the first paragraph and the archived records live in context_core
sys.path.insert(0, str(P.resolve().parent.parent / "plugins" / "decisionbits-local" / "lib"))
from context_core import compat as _cc  # noqa: E402
def functions(path, names):
    src = (P / path).read_text(encoding="utf-8"); ns = {"re": re}
    for n in names:
        m = re.search(rf"^def {n}\(.*?(?=^\S)", src, re.M | re.S); exec(m.group(0), ns)
    return ns
A = functions("skills/session/open.py", ["lectores_de", "solo_nombre"]); A["restringida_celda"] = _cc.restringida_celda
CELLS = {  # cell: (restricted, to whom)
    "Restringida: Ana Prueba y Beto Prueba": (True, "a Ana Prueba y Beto Prueba"),
    "Restringida a dirección": (True, "a dirección"),
    "Restringidas a dirección": (True, "a dirección"),
    "Restringido al equipo directivo": (True, "al equipo directivo"),
    "Restringida para dirección": (True, "para dirección"),
    "Restringida (dirección)": (True, "a dirección"),
    "**Restringida**: dirección": (True, "a dirección"),
    "«Restringida» — dirección": (True, "a dirección"),
    "Restringida: la leen Ana y Beto": (True, "a Ana y Beto"),
    "Dirección (restringida)": (True, "a Dirección"),
    "Ana (restringida), Beto (restringida)": (True, "a Ana, Beto"),
    "Restringida": (True, ""),
    "Todo el equipo": (False, None),
    "Todo el equipo, nada restringido": (False, None),
    "Todo el equipo; los proyectos restringidos aparte": (False, None),
    "Irrestringida": (False, None),
    "Abierta (antes restringida)": (False, None),
    "nunca restringida": (False, None),
    "no (aún) restringida": (False, None),
}
h = (P / "skills/board/view.html").read_text(encoding="utf-8")
js = h[h.index("const restringidaCelda"):h.index("\nfunction noLeido")] + "\n" + h[h.index("const soloNombre"):h.index("\n", h.index("const soloNombre"))]
js += "\nconst c = " + json.dumps(list(CELLS)) + ";\nconsole.log(JSON.stringify(c.map(x => [restringidaCelda(x), lectoresDe(x)])));"
J = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True).stdout)
failures = 0
print("The restricted rule, the same in the session and the board (context_core) and in the page")
for (cell, (r, readers)), (rj, lj) in zip(CELLS.items(), J):
    ra = A["restringida_celda"](cell)
    la = A["lectores_de"](cell) if r else None
    good = ra == rj == r and (not r or la == lj == readers)
    print(("  bien  " if good else "  FALLA ") + f"«{cell}»" + ("" if good else f": session and board {ra}/{la!r}, page {rj}/{lj!r}"))
    failures += not good
for d in ("Agustín Torres (escribe también Patricio Torres, dueño de `ronda-semilla/`)", "Dirección (Ana, Beto)"):
    j_ = subprocess.run(["node", "-e", js.split("\nconst c = ")[0] + f"\nconsole.log(soloNombre({json.dumps(d)}))"], capture_output=True, text=True).stdout.strip()
    good = A["solo_nombre"](d) == j_
    print(("  bien  " if good else "  FALLA ") + f"the owner «{d}» comes out the same"); failures += not good
# accounts (1.24.2): since step 0 of the hosted version the Cuenta cell is read in a single place, context_core; the eight
# scripts carry it inlined the same (tests/session/test_accounts.py) and test_compat.py compares it with the 1.25.1 copy
# guia.md's «Zona horaria:» line is recognized the same in open.py and in mirror.py (1.24.2)
def _zone_rx(path):
    src = (P / path).read_text(encoding="utf-8")
    m = re.search(r'r"(\^\\s\*\[-\*\]\?\\s\*\\\*\*\\s\*zona horaria[^"]*)"', src)
    return m.group(1) if m else None
_za, _ze = _zone_rx("skills/session/open.py"), _zone_rx("mirror.py")
good = bool(_za) and _za == _ze
print(("  bien  " if good else "  FALLA ") + "the «Zona horaria:» line is read the same in open.py and in mirror.py"); failures += not good
# sin_carpeta (1.23): guia.md's first paragraph; the session and the board take it from context_core
ns = {"sin_carpeta": _cc.sin_carpeta}
cases = [(["Acme fabrica muebles.", "Cómo se trabaja está en `metodo.md`."], ["Acme fabrica muebles."]),
         (["Acme fabrica muebles; lo demás está en `guia.md`."], ["Acme fabrica muebles."]),
         (["Acme (ver `guia.md`; abajo) fabrica muebles."], []),
         # 1.24.8 (d5): without «;», what says what the organization is stays, before what is about the folder
         (["Acme fabrica muebles para oficinas, como explica `guia.md`."], ["Acme fabrica muebles para oficinas."]),
         (["Acme fabrica muebles: el mapa está en `guia.md`; lo aplica el plugin `memoria`."], ["Acme fabrica muebles."]),
         (["Sigue el método del plugin `memoria`, porque la ventaja es la misma."], []),
         (["Acme, ver `guia.md`."], [])]
for given, expected in cases:
    good = ns["sin_carpeta"](given) == expected
    print(("  bien  " if good else "  FALLA ") + f"sin_carpeta({given!r})"); failures += not good
# ID_VALIDO (1.24.8): build_view.py goes loose to the computer and carries its copy; upload_plan.py also uses data.py's
_idv = lambda path: (re.search(r'^ID_VALIDO = re\.compile\((r"[^"]*")\)', (P / path).read_text(encoding="utf-8"), re.M) or [None, None])[1]
good = bool(_idv("skills/board/data.py")) and _idv("skills/board/data.py") == _idv("skills/board/build_view.py") and "ID_VALIDO = " not in (P / "skills/board/upload_plan.py").read_text(encoding="utf-8")
print(("  bien  " if good else "  FALLA ") + "ID_VALIDO is the same in data.py and build_view.py, and upload_plan.py uses data.py's"); failures += not good
# con_archivados (1.23): the session, the board and the sweep take it from context_core; test_compat.py compares it with 1.25.1
sys.exit(1 if failures else 0)
