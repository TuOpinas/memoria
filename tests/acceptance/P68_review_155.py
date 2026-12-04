#!/usr/bin/env python3
"""P68 · Fix 11 of F13's review: what the review of fixes 4 to 9 (#155) left (fixes approved by Juanjo
Jiménez-Alfaro on December 3, 2026, in taller/encargo-arreglos-revision-F13.md).

- Reopening from another account. A reopening («En marcha» over `ventas/_ARCHIVO/campana`) brings the project back into
  view whatever the account, because it only brings something into view; its line says it is back in view, never that
  it «queda a la vista» for the maintenance to propose, nor that it went out of view. Tried with two accounts: Ana, who
  answers for the area and not for the project, and Rosa, who answers for the project.
- The writer and a stray folder. With a stray `ventas/campana/` beside `ventas/_ARCHIVO/campana/`, the close refuses and
  writes nothing, naming both paths and whose it is to resolve.
- The pause's date. The review date is the one after «revis…» or «hasta» when there is one, else the latest date in the
  sentence: «En pausa desde el <hace 60 días>; se revisa el 2099-01-01» stays silent.
- The archived area's old wording. A `guia.md` row in the old form («Archivada: …») or an area archived only through its
  `area.md` Estatus: the maintenance proposes rewriting the row as «Archivada el AAAA-MM-DD. …», with the yes of whoever
  answers for the common context.

Through close.py, open.py and maintenance.py (plugins/decisionbits-local/skills/session/), as subprocesses with «python3 -I»,
on small roots written here, with the parts of P68_close_moves.py. How each case is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_review_155.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402
from P68_close_moves import (CLOSE, OPEN, MAINTENANCE, ANA, ROSA, HEADER, SALES, PURCHASING,  # noqa: E402
                              today, guide, area_md, package, new_root, snapshot, differs, run, close, session_entry, block,
                              short, last_json)


# ---------- reopening from another account ----------
def rosas_archived():
    g = guide().replace("| ventas | Las ventas | Ana Pérez | — |", "| ventas | Las ventas | Ana Pérez | Rosa Díaz |")
    a = {"guia.md": g, "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/_ARCHIVO/campana", "Campaña", owner="Rosa Díaz",
                     status="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    return a


def reopens(p, account, who):
    root = new_root(rosas_archived(), CLOSE)
    if "Rosa Díaz |" not in (root / "guia.md").read_text(encoding="utf-8"):
        raise flow.Montaje("the row of ventas does not carry Rosa Díaz in Colabora")
    h = today()
    rc, out, j = close(root, "ventas/campana", {"sesion": session_entry(h, "la reapertura", who),
                                                 "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, account)
    if rc != 0:
        p.append(f"the reopening by {who} exited with {rc}: {short(out)}")
        return
    if not (root / "ventas/campana/proyecto.md").is_file() or (root / "ventas/_ARCHIVO/campana").exists():
        p.append(f"the reopening by {who} left the project open in ventas/_ARCHIVO/campana")
    if j.get("sin_mover"):
        p.append(f"the reopening by {who} leaves the move in «sin_mover»: {j['sin_mover']!r}")
    # only what the response says about this project: the general recipe speaks of «queda a la vista» for other cases
    text = " ".join(f for x in (j.get("respuesta") or []) for f in re.split(r"(?<=[.;])\s+", str(x)) if "campana" in f and "vista" in f)
    if re.search(r"queda a la vista|el mantenimiento se lo propone", text):
        p.append(f"the response of the reopening by {who} says that the project stays in view for the maintenance: «{text[:300]}»")
    if re.search(r"campana[^.;]*fuera de la vista", text):
        p.append(f"the response of the reopening by {who} says that the project went out of view: «{text[:300]}»")
    if not re.search(r"campana[^.;]*(vuelve|volvió|de vuelta)[^.;]*a la vista", text):
        p.append(f"the response of the reopening by {who} does not say that ventas/campana comes back into view: «{text[:300]}»")


def reopen_other_account(p):
    reopens(p, ANA, "Ana Pérez")    # answers for the area, not for the project
    reopens(p, ROSA, "Rosa Díaz")   # answers for the project


def reopen_without_account_or_from_outside(p):
    """Review of #158: without --cuenta the reopening writes but leaves the move in «sin_mover»; from an account that
    does not write in the project it is refused, with nothing moved or written."""
    root = new_root(rosas_archived(), CLOSE)
    h = today()
    f = root.parent / "cambios-sin-cuenta.json"
    f.write_text(json.dumps({"sesion": session_entry(h, "la reapertura", "Ana Pérez"),
                             "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, "ventas/campana", f, "--cualquier-fecha", "--sin-rotar")
    j = last_json(out)
    if rc != 0:
        p.append(f"the reopening without --cuenta exited with {rc}: {short(out)}")
    if not (root / "ventas/_ARCHIVO/campana/proyecto.md").is_file() or (root / "ventas/campana").exists():
        p.append("the reopening without --cuenta moved the project out of ventas/_ARCHIVO")
    if rc == 0 and not j.get("sin_mover"):
        p.append(f"the reopening without --cuenta does not leave the move in «sin_mover»: {short(out)}")
    root = new_root(rosas_archived(), CLOSE)
    before = snapshot(root)
    rc, out, j = close(root, "ventas/campana", {"sesion": session_entry(h, "la reapertura", "Fuera"),
                                                 "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, "fuera@ejemplo.com")
    if rc == 0:
        p.append("the reopening from an account that does not write in the project exited with 0")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"the reopening from an account that does not write in the project wrote or moved something: {', '.join(changes[:4])}")


# ---------- the close and a stray folder ----------
def loose():
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/_ARCHIVO/campana", "Campaña", status="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    a["ventas/campana/sesiones.md"] = HEADER + "# Sesiones\n\n## 2026-11-25\nTema: tarde.\nAvances: nada.\nSesión de: Ana Pérez\n"
    return a


def close_with_loose(p):
    root = new_root(loose(), CLOSE)
    before = snapshot(root)
    h = today()
    rc, out, j = close(root, "ventas/campana", {"sesion": session_entry(h, "tarde")})
    if rc == 0:
        p.append("closing ventas/campana with a stray folder beside the archived one exited with 0")
    err = str(j.get("error") or out or "")
    if "ventas/_ARCHIVO/campana" not in err or not re.search(r"(?<![_A-Z/])ventas/campana(?!\w)", err.replace("ventas/_ARCHIVO/campana", "")):
        p.append(f"the refusal does not name ventas/campana and ventas/_ARCHIVO/campana: {err[:300]}")
    if "Ana Pérez" not in err:
        p.append(f"the refusal does not say whose it is to resolve (Ana Pérez): {err[:300]}")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"with the stray folder, the close wrote or moved something: {', '.join(changes[:4])}")
    # review of #158: the maintenance's trail entry is refused too, writing nothing
    rc, out, j = close(root, "ventas/campana", {"mantenimiento": {"nombre": "Ana Pérez",
                                                                   "arreglos": [{"ruta": "taller/a.md", "que": "cabecera"}]}})
    if rc == 0:
        p.append("the maintenance's trail with a stray folder beside the archived one exited with 0")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"with the stray folder, the maintenance's trail wrote or moved something: {', '.join(changes[:4])}")


# ---------- the pause's date ----------
STEPS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def pauses():
    ago = today(60)
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("revisa", "el catálogo"), ("tramo", "el folleto"), ("vencida", "el cartel"),
                                              ("abrev", "el volante"), ("sigue", "la lona"),
                                              ("lineas", "el póster"), ("otra", "la manta")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package("ventas/revisa", "Catálogo", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** desde el {ago}; se revisa el 2099-01-15."))
    a.update(package("ventas/tramo", "Folleto", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** del {ago} al 2099-01-15."))
    a.update(package("ventas/abrev", "Volante", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** p. ej. por vacaciones del equipo; se revisa el 2099-01-15."))
    a.update(package("ventas/sigue", "Lona", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** desde el {ago}. Se revisa el 2099-01-15."))
    a.update(package("ventas/lineas", "Póster", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** desde el {ago}.\nSe revisa el 2099-01-15."))
    a.update(package("ventas/otra", "Manta", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** desde el {ago}. La revisión del contrato vence el 2099-06-30."))
    a.update(package("ventas/vencida", "Cartel", steps=STEPS, date=ago,
                     status=f"{ago} · **En pausa** desde el {ago}; se revisa el {today(5)}."))
    return a


def pause_date(p):
    root = new_root(pauses(), OPEN)
    for project, what in (("ventas/revisa", "is reviewed on 2099-01-15"), ("ventas/tramo", "runs from 60 days ago to 2099-01-15"),
                          ("ventas/abrev", "carries «p. ej.» and is reviewed on 2099-01-15"),
                          ("ventas/sigue", "says in the next sentence that it is reviewed on 2099-01-15"),
                          ("ventas/lineas", "says in the line below that it is reviewed on 2099-01-15")):
        rc, out = run(OPEN, root, project, "--cuenta", ANA, "--sin-fechas")
        if not block(out, "WARNINGS") and rc != 0:
            p.append(f"open.py {project} exited with {rc}: {short(out)}")
        if any("parado" in l.lower() for l in block(out, "WARNINGS").splitlines()):
            p.append(f"{project}, a pause that {what}, gets the stopped-project warning")
    # a next sentence that speaks of something else does not give the pause's date (review of #160)
    rc, out = run(OPEN, root, "ventas/otra", "--cuenta", ANA, "--sin-fechas")
    if not [l for l in block(out, "WARNINGS").splitlines() if "parado" in l.lower()]:
        p.append("ventas/otra, paused without a review date (the next sentence speaks of the contract), does not get the stopped-project warning")
    rc, out = run(OPEN, root, "ventas/vencida", "--cuenta", ANA, "--sin-fechas")
    av = [l for l in block(out, "WARNINGS").splitlines() if "parado" in l.lower()]
    if not av:
        p.append(f"ventas/vencida, whose review ({today(5)}) already passed, does not get the stopped-project warning (it exited with {rc})")
    elif today(5) not in av[0]:
        p.append(f"the warning of ventas/vencida does not give its review date, {today(5)}: «{av[0][:220]}»")


# ---------- the old form of an archived area ----------
def old_forms():
    areas = (SALES, PURCHASING, ("eventos", "Archivada: 2026-10-01. Los eventos de la casa", "Ana Pérez"),
             ("ferias", "Las ferias del año", "Ana Pérez"))
    a = {"guia.md": guide(areas), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", []), "compras/area.md": area_md("Compras", []),
         "eventos/area.md": area_md("Eventos", []),
         "ferias/area.md": area_md("Ferias", [], status="Área archivada el 2026-11-01. Ya no se va a ferias.")}
    return a


def old_form(p):
    root = new_root(old_forms(), MAINTENANCE)
    before = snapshot(root)
    rc, out = run(MAINTENANCE, root, "--cuenta", ANA, "--hoy", today())
    for area, date in (("eventos", "2026-10-01"), ("ferias", "2026-11-01")):
        l = [x for x in (out or "").splitlines() if area in x and "guia.md" in x and f"Archivada el {date}" in x]
        if not l:
            p.append(f"maintenance.py does not propose rewriting the row of {area} in guia.md as «Archivada el {date}. …» "
                     f"(it exited with {rc}): {short(out)}")
        elif "Ana Pérez" not in l[0]:
            p.append(f"the proposal for {area} does not say that it goes with the yes of Ana Pérez, who answers for the context: «{l[0][:250]}»")
    if [x for x in (out or "").splitlines() if "ventas" in x and "guia.md" in x and "Archivada el" in x]:
        p.append("maintenance.py proposes archiving the row of ventas, which is not archived")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"the maintenance without --mover wrote something: {', '.join(changes[:4])}")


def scenarios(inf):
    for title, f in (
            ("Fix 11 of F13's review: a reopening moves back whatever the account", (reopen_other_account,)),
            ("Review of #158: a reopening without an account or from outside the project does not move it",
             (reopen_without_account_or_from_outside,)),
            ("Fix 11 of F13's review: the close refuses beside a stray folder", (close_with_loose,)),
            ("Fix 11 of F13's review: the pause's review date", (pause_date,)),
            ("Fix 11 of F13's review: the maintenance proposes the new form of an archived area's row", (old_form,))):
        p = []
        for g in f:
            g(p)
        inf.escenario(title, p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
