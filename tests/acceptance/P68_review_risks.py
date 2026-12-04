#!/usr/bin/env python3
"""P68 · Fixes of F13's review: the risks and improvements (fixes 4 to 8 of F13's review, approved by Juanjo
Jiménez-Alfaro on December 3, 2026, in taller/encargo-arreglos-revision-F13.md).

- An area is archived only with every project closed or moved. The maintenance lists an archived area with an open
  project as waiting, naming it, and does not move it; closing a session on a project inside an archived area does not
  break.
- A stray folder never shadows the archived one in silence. A stray `ventas/campana/` beside `ventas/_ARCHIVO/campana/`
  is said by the opening, the maintenance and verify.sh, with both paths.
- A pause has its review date. A stopped project «en pausa» is silent only until the date its Estatus gives; with no
  date, the notice says the pause has none.
- Archiving a grouped deliverable raises the minimum version.
- The same responsible decides in both places. A closed project is moved by its project's responsible, in the
  maintenance and in the close; a deliverable by its area's.

Through close.py, open.py, maintenance.py and verify.sh (plugins/decisionbits-local/), as subprocesses with «python3 -I»,
on small roots written here, with the parts of P68_close_moves.py. How each case is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_review_risks.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
from P68_close_moves import (CLOSE, OPEN, MAINTENANCE, VERIFY, ANA, ROSA, HEADER, SALES, PURCHASING,  # noqa: E402
                              EVENTS, today, guide, area_md, package, new_root, snapshot, differs, run, close, session_entry,
                              block, short, version, minimal)

TRACE = re.compile(r"Traceback|ValueError|Error:", re.I)


def maintenance(root, account=ANA, *extra):
    return run(MAINTENANCE, root, "--cuenta", account, "--hoy", today(), *extra)


def lines_with(text, *pieces):
    return [l for l in (text or "").splitlines() if all(t in l for t in pieces)]


# ---------- 4 · an area is archived only with everything closed ----------
def area_with_open():
    a = {"guia.md": guide((SALES, PURCHASING, EVENTS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", []), "compras/area.md": area_md("Compras", []),
         "eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025"), ("expo", "la expo de primavera")],
                                    status="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(package("eventos/feria2025", "Feria", status="2025-12-20 · **Proyecto terminado el 2025-12-20.**"))
    a.update(package("eventos/expo", "Expo"))
    return a


def area_waits(p):
    root = new_root(area_with_open(), MAINTENANCE)
    rc, out = maintenance(root)
    view = block(out, "IN_VIEW")
    if not view:
        p.append(f"maintenance.py does not print IN_VIEW (it exited with {rc}): {short(out)}")
    if lines_with(view, "archived area", "eventos ->", "you move it"):
        p.append("IN_VIEW gives eventos as movable with eventos/expo open: «%s»" % lines_with(view, "eventos ->")[0][:200])
    if not [l for l in view.splitlines() if "eventos" in l and "expo" in l and re.search(r"wait|open", l, re.I)]:
        p.append(f"IN_VIEW does not say that eventos waits for its open project, expo: «{view.strip()[:300]}»")
    before = snapshot(root)
    rc, out = maintenance(root, ANA, "--mover", "eventos")
    if rc == 0:
        p.append("--mover eventos, with eventos/expo open, exited with 0")
    if not re.search(r"^REJECTED eventos\b", out or "", re.M):
        p.append(f"--mover eventos does not print «REJECTED eventos»: {short(out)}")
    changes = [c for c in differs(before, snapshot(root)) if c.startswith(("eventos", "_ARCHIVO"))]
    if changes:
        p.append(f"--mover eventos with an open project moved something: {', '.join(changes[:4])}")


def close_in_archived_area(p):
    a = area_with_open()
    a = {(k.replace("eventos/", "_ARCHIVO/eventos/", 1) if k.startswith("eventos/") else k): v for k, v in a.items()}
    root = new_root(a, CLOSE)
    h = today()
    rc, out, j = close(root, "eventos/expo", {"sesion": session_entry(h, "la expo"),
                                               "proyecto": {"estatus": f"{h} · **En marcha.** Se sigue."}})
    if rc != 0 or TRACE.search(out or "") and not j:
        p.append(f"closing a session of eventos/expo, inside _ARCHIVO/eventos, exited with {rc}: {short(out)}")
    if j.get("error"):
        p.append(f"closing a session of eventos/expo carries «error»: {str(j['error'])[:200]}")
    s = root / "_ARCHIVO/eventos/expo/sesiones.md"
    if not s.is_file() or "Tema: la expo." not in s.read_text(encoding="utf-8"):
        p.append("the session's entry did not end up in _ARCHIVO/eventos/expo/sesiones.md")
    if j.get("movidos") or j.get("mover"):
        p.append(f"a session that does not close the project moved something: {j.get('movidos') or j.get('mover')!r}")


# ---------- 5 · a stray folder never shadows the archived one in silence ----------
def loose():
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/_ARCHIVO/campana", "Campaña", status="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    # the stray one: what a session returned after another one moved the project
    a["ventas/campana/sesiones.md"] = HEADER + "# Sesiones\n\n## 2026-11-25\nTema: tarde.\nAvances: nada.\nSesión de: Ana Pérez\n"
    return a


def says_both(text):
    return [l for l in (text or "").splitlines() if "ventas/_ARCHIVO/campana" in l
            and re.search(r"(?<![_A-Z/])ventas/campana(?!\w)", l.replace("ventas/_ARCHIVO/campana", ""))]


def loose_is_said(p):
    root = new_root(loose(), OPEN, MAINTENANCE, VERIFY)
    rc, out = run(OPEN, root, "ventas/campana", "--cuenta", ANA, "--sin-fechas")
    if not says_both(block(out, "WARNINGS")):
        p.append(f"WARNINGS of open.py ventas/campana does not name ventas/campana and ventas/_ARCHIVO/campana in one line "
                 f"(it exited with {rc}): «{block(out, 'WARNINGS').strip()[:300]}»")
    rc, out = maintenance(root)
    if not says_both(out):
        p.append(f"maintenance.py does not name ventas/campana and ventas/_ARCHIVO/campana in one line: {short(out)}")
    rc, out = run(VERIFY, root, program="bash")
    if not says_both(out):
        p.append(f"verify.sh does not point out campana in its place and in _ARCHIVO/ at once: {short(out)}")


# ---------- 6 · a pause has its review date ----------
STEPS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def pauses():
    ago = today(60)
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("vencida", "el catálogo"), ("sinfecha", "el folleto"), ("viva", "el cartel")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/vencida", "Catálogo", steps=STEPS, date=ago,
                     status=f"{ago} · **Proyecto en pausa** hasta el {today(5)}, fecha de revisión."))
    a.update(package("ventas/sinfecha", "Folleto", steps=STEPS, date=ago, status=f"{ago} · **Proyecto en pausa.**"))
    a.update(package("ventas/viva", "Cartel", steps=STEPS, date=ago,
                     status=f"{ago} · **Proyecto en pausa** hasta el 2099-01-01, fecha de revisión."))
    return a


def pause_with_date(p):
    root = new_root(pauses(), OPEN)
    for project, what, trial in (
            ("ventas/vencida", f"the review date ({today(5)}) already passed", lambda l: today(5) in l),
            ("ventas/sinfecha", "the pause has no review date",
             lambda l: re.search(r"sin fecha de revisi[oó]n|no tiene fecha de revisi[oó]n|no lleva fecha", l, re.I))):
        rc, out = run(OPEN, root, project, "--cuenta", ANA, "--sin-fechas")
        av = [l for l in block(out, "WARNINGS").splitlines() if "parado" in l.lower()]
        if not av:
            p.append(f"{project} ({what}): WARNINGS does not carry the stopped-project warning (it exited with {rc})")
        elif not any(trial(l) for l in av):
            p.append(f"{project}: the warning does not say that {what}: «{av[0][:220]}»")
    rc, out = run(OPEN, root, "ventas/viva", "--cuenta", ANA, "--sin-fechas")
    if any("parado" in l.lower() for l in block(out, "WARNINGS").splitlines()):
        p.append("ventas/viva, paused until 2099-01-01, gets the stopped-project warning")


# ---------- 7 · archiving a grouped deliverable raises the minimum ----------
def grouped_rises(p):
    old = "ventas/campana/entregables/planes/viejo.md"
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña")]), "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/campana", "Campaña"))
    a[old] = HEADER + "# El plan viejo\n\nTexto.\n"
    root = new_root(a, CLOSE)
    m = re.search(r'^ESTE_PLUGIN\s*=\s*"(\d+\.\d+\.\d+)"', CLOSE.read_text(encoding="utf-8"), re.M)
    if not m:
        raise flow.Montaje("close.py does not have the line ESTE_PLUGIN")
    expected = min((2, 0, 0), version(m.group(1)))
    rc, out, j = close(root, "ventas/campana", {
        "otros": [{"ruta": old,
                   "reemplazos": [{"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
        "sesion": session_entry(today(), "el plan nuevo")})
    target = root / "ventas/campana/entregables/_ARCHIVO/planes/viejo.md"
    if rc != 0 or not target.is_file():
        p.append(f"the replacement of entregables/planes/viejo.md did not move it to entregables/_ARCHIVO/planes/ (it exited with {rc}): {short(out)}")
    v = minimal(root)
    if v != expected:
        p.append(f"after archiving a grouped deliverable, guia.md does not say «Versión mínima del plugin» "
                 f"{'.'.join(map(str, expected))}: it says {'.'.join(map(str, v)) if v else 'nothing'}")


# ---------- 8 · the same responsible decides in both places ----------
def from_rosa():
    g = guide().replace("| ventas | Las ventas | Ana Pérez | — |", "| ventas | Las ventas | Ana Pérez | Rosa Díaz |")
    a = {"guia.md": g, "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("portal", "el portal"), ("campana", "la campaña")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/portal", "Portal", owner="Rosa Díaz",
                     status="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    a.update(package("ventas/campana", "Campaña", owner="Rosa Díaz"))
    a["ventas/campana/entregables/viejo.md"] = HEADER + "# El plan viejo\n\nTexto.\n"
    return a


def same_owner(p):
    root = new_root(from_rosa(), MAINTENANCE, CLOSE)
    if "Rosa Díaz |" not in (root / "guia.md").read_text(encoding="utf-8"):
        raise flow.Montaje("the row of ventas does not carry Rosa Díaz in Colabora")
    # the maintenance: Rosa's closed project is moved by Rosa, not Ana
    rc, out = maintenance(root)
    l = lines_with(block(out, "IN_VIEW"), "ventas/portal ->")
    if not l or "Rosa Díaz" not in l[0]:
        p.append(f"IN_VIEW (Ana's account) does not say that Rosa Díaz moves ventas/portal: «{l[0][:200] if l else 'no line'}»")
    rc, out = maintenance(root, ANA, "--mover", "ventas/portal")
    if (root / "ventas/_ARCHIVO/portal").exists() or not re.search(r"^REJECTED ventas/portal\b", out or "", re.M):
        p.append(f"Ana, responsible for the area and not for the project, moved ventas/portal or was not refused: {short(out)}")
    rc, out = maintenance(root, ROSA, "--mover", "ventas/portal")
    if not (root / "ventas/_ARCHIVO/portal").is_dir():
        p.append(f"Rosa, responsible for the project, did not move ventas/portal (it exited with {rc}): {short(out)}")
    # the close: the deliverable is moved by whoever answers for the area (Ana), not Rosa
    rc, out, j = close(root, "ventas/campana", {
        "otros": [{"ruta": "ventas/campana/entregables/viejo.md",
                   "reemplazos": [{"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
        "sesion": session_entry(today(), "el plan nuevo", "Rosa Díaz")}, ROSA)
    if rc != 0:
        p.append(f"Rosa's replacement exited with {rc}: {short(out)}")
    if (root / "ventas/campana/entregables/_ARCHIVO/viejo.md").exists() or j.get("movidos"):
        p.append("the replacement by Rosa, who does not answer for the area, moved viejo.md to _ARCHIVO")
    if "Ana Pérez" not in (out or ""):
        p.append("Rosa's close does not say that viejo.md stays in view until Ana Pérez moves it")
    # and the close of Rosa's project from Ana's account, who does not answer for it: it is written and not moved
    root = new_root(from_rosa(), CLOSE)
    h = today()
    rc, out, j = close(root, "ventas/campana", {"sesion": session_entry(h, "el cierre"),
                                                 "proyecto": {"estatus": f"{h} · **Proyecto terminado el {h}.**"}}, ANA)
    if rc != 0:
        p.append(f"Ana's close of ventas/campana exited with {rc}: {short(out)}")
    if (root / "ventas/_ARCHIVO/campana").exists():
        p.append("Ana closed ventas/campana, whose responsible is Rosa Díaz, and the project was moved to _ARCHIVO")
    elif "Rosa Díaz" not in (out or ""):
        p.append(f"Ana's close does not say that ventas/campana stays in view until Rosa Díaz moves it: {short(out)}")


def scenarios(inf):
    for title, f in (
            ("Fixes of F13's review: an area is archived only with every project closed or moved", (area_waits, close_in_archived_area)),
            ("Fixes of F13's review: a stray folder never shadows the archived one in silence", (loose_is_said,)),
            ("Fixes of F13's review: a pause has its review date", (pause_with_date,)),
            ("Fixes of F13's review: archiving a grouped deliverable raises the minimum version", (grouped_rises,)),
            ("Fixes of F13's review: the same responsible decides in both places", (same_owner,))):
        p = []
        for g in f:
            g(p)
        inf.escenario(title, p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
