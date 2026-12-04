#!/usr/bin/env python3
"""P68 · Fix 10 of F13's review: what the review of the first three fixes (#154) left (fixes approved by Juanjo
Jiménez-Alfaro on December 3, 2026).

- A project's destination is checked before planning. Over the copy, a close or a reopening whose destination no noted
  listing covers is refused, writing nothing, and the refusal names the folder to list; with the non-recursive listing
  of `<area>/_ARCHIVO` (or of `<area>`, when it has no `_ARCHIVO`) noted, the close plans the move or refuses it as the
  listing says. `close.md` says to take that listing before the call.
- A truly missing archived area keeps the old wording: on a real disk, an archived row whose folder is in neither place
  is not said to be out of view in `_ARCHIVO`.
- One round less for an archived area's projects: the rounds never ask `<area>/_ARCHIVO/<p>/` when the area itself is
  archived.
- `session/SKILL.md` gives no number of rounds.

From the review of fix 10 (#157), fix 12 (fixes approved by Juanjo Jiménez-Alfaro on December 3, 2026):
- An archived area's closed projects can still be in `<area>/_ARCHIVO/`: with the row archived and the area still in
  place, the rounds ask the root's `_ARCHIVO` first and `<area>/_ARCHIVO/<p>/` last, and the closed project's decision
  warns the project it affects.
- A collaborator who would move nothing is not refused: a close by an account that does not answer for the project,
  with no listing of the destination's parent folder, writes and leaves the move in `sin_mover`.
- A reopening whose destination no listing covers is refused, writing nothing, and names the folder to list.
- `close.md` names the destination's parent folder, not only `<area>/_ARCHIVO` or `<area>`.

Reuses the sample root of P68_readers.py and what P68_copy_and_computer.py has. Runs close.py, open.py and
mirror.py as subprocesses.
Usage, from the repository root: python3 -I tests/acceptance/P68_review_154.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, shutil, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P68_readers import *  # noqa: E402,F401,F403
from P68_readers import flow  # noqa: E402
from P68_copy_and_computer import (CAMPAIGN, sample_campaign, save_listing, close_copy, closing_changes,  # noqa: E402
                                     project_in_the_copy, copy_by_rounds, with_affects)


def flat_list(root, name, entries):
    """A non-recursive device_list_dir made by hand: [(name, type)]."""
    f = root.parent / f"plano-{name}.json"
    f.write_text(json.dumps({"entries": [{"name": n, "type": t} for n, t in entries]}), encoding="utf-8")
    return f


def points(root, folder, file):
    rc, out = run(MIRROR, "listado", root, folder, file)
    if rc != 0:
        raise flow.Montaje(f"mirror.py listado {folder} exited with {rc}: {short(out)}")


def copy_with_state(root):
    """The sample root as a copy of mirror.py: with its state beside it, the listing of the project's folder noted."""
    lst = save_listing(root, "campana", project_in_the_copy())
    points(root, CAMPAIGN, lst)
    return lst


def target_before_planning(p):
    # 1. with no listing that covers ventas/_ARCHIVO: refused without writing, and it says which folder to list
    root = new_root(sample_campaign(), CLOSE, MIRROR)
    lst = copy_with_state(root)
    before = snapshot(root)
    rc, out, j = close_copy(root, closing_changes(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"on the copy, without a listing of ventas/_ARCHIVO, the close was not refused (it exited with {rc}, mover "
                 f"{j.get('mover')!r}): {short(out)}")
    elif "ventas/_ARCHIVO" not in str(j.get("error")):
        p.append(f"the refusal does not say that ventas/_ARCHIVO must be listed: {str(j.get('error'))[:300]}")
    if differs(before, snapshot(root)):
        p.append(f"without knowing whether the target exists something was written: {differs(before, snapshot(root))[:6]}")
    # 2. with the non-recursive listing of ventas/_ARCHIVO, which has campana: refused (case 2 of the review)
    root = new_root(sample_campaign(), CLOSE, MIRROR)
    lst = copy_with_state(root)
    points(root, "ventas/_ARCHIVO", flat_list(root, "archivo-ventas", [("campana", "dir"), ("feria", "dir")]))
    before = snapshot(root)
    rc, out, j = close_copy(root, closing_changes(), "--listado", lst)
    if rc == 0 or not j.get("error") or "ventas/_ARCHIVO/campana" not in str(j.get("error")):
        p.append(f"with ventas/_ARCHIVO/campana in the non-recursive listing of ventas/_ARCHIVO, the close was not refused for "
                 f"the target (it exited with {rc}): {short(out)}")
    if differs(before, snapshot(root)):
        p.append(f"with the target taken something was written: {differs(before, snapshot(root))[:6]}")
    # 3. with the non-recursive listing of ventas/_ARCHIVO without campana: the close plans the move
    root = new_root(sample_campaign(), CLOSE, MIRROR)
    lst = copy_with_state(root)
    points(root, "ventas/_ARCHIVO", flat_list(root, "archivo-ventas", [("feria", "dir")]))
    rc, out, j = close_copy(root, closing_changes(), "--listado", lst)
    if rc != 0 or not any("ventas/_ARCHIVO/campana" in json.dumps(m, ensure_ascii=False) for m in j.get("mover") or []):
        p.append(f"with ventas/_ARCHIVO free of campana, the close does not plan the move (it exited with {rc}): {short(out)}")
    # 4. ventas has no _ARCHIVO: the non-recursive listing of ventas is enough to know the target is free
    root = new_root(sample_campaign(), CLOSE, MIRROR)
    lst = copy_with_state(root)
    points(root, "ventas", flat_list(root, "ventas", [("area.md", "file"), ("campana", "dir")]))
    rc, out, j = close_copy(root, closing_changes(), "--listado", lst)
    if rc != 0 or not j.get("mover"):
        p.append(f"with ventas without _ARCHIVO according to its listing, the close does not plan the move (it exited with {rc}): {short(out)}")
    # close.md says to take that listing before the call that closes or reopens
    md = (SESSION / "close.md").read_text(encoding="utf-8")
    if not re.search(r"<area>/_ARCHIVO`?[^.\n]*(not recursive|non-recursive|without recursive)|"
                     r"(not recursive|non-recursive|without recursive)[^.\n]*<area>/_ARCHIVO", md):
        p.append("close.md does not say that, before closing or reopening on the copy, <area>/_ARCHIVO is listed without recursive")


def missing_area(p):
    # on a real disk, an area archived in guia.md that is neither in its place nor in _ARCHIVO does not come out «fuera de la vista»
    a = archived_root()
    for k in [k for k in a if k.startswith("_ARCHIVO/eventos/")]:
        del a[k]
    root = new_root(a, OPEN)
    rc, out = run(OPEN, root, "--minima", "--cuenta", ANA)
    lines = [l.strip() for l in (out or "").splitlines() if "eventos" in l]
    if rc != 0:
        p.append(f"open.py --minima exited with {rc}: {short(out)}")
    bad = [l for l in lines if "fuera de la vista" in l]
    if bad:
        p.append(f"an archived area that is nowhere comes out as «fuera de la vista en _ARCHIVO»: «{bad[0][:200]}»")
    # and on a disk where it is in _ARCHIVO, it does
    root = new_root(archived_root(), OPEN)
    shutil.rmtree(root / "_ARCHIVO" / "eventos" / "feria2025")
    (root / "_ARCHIVO" / "eventos" / "area.md").unlink()
    rc, out = run(OPEN, root, "--minima", "--cuenta", ANA)
    lines = [l.strip() for l in (out or "").splitlines() if "eventos" in l]
    if not any("_ARCHIVO" in l or re.search(r"archivada", l, re.I) for l in lines):
        p.append(f"an archived area whose folder is in _ARCHIVO does not come out as archived: {lines[:3]}")


def one_round_less(p):
    root = new_root(with_affects(), OPEN, MIRROR)
    _copy, requested = copy_by_rounds(root, CAMPAIGN, p)
    extra_ones = [r for r in requested if r.startswith("eventos/_ARCHIVO/")]
    if extra_ones:
        p.append(f"with eventos archived, the rounds ask for {extra_ones[0]} before _ARCHIVO/eventos/")
    if not any(r.startswith("_ARCHIVO/eventos/feria2025/") for r in requested):
        p.append(f"the rounds do not ask for _ARCHIVO/eventos/feria2025/: they asked for {requested}")


def without_round_count(p):
    md = (SESSION / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"(three|four|two|five) rounds", md)
    if m:
        p.append(f"session/SKILL.md gives a number of rounds: «{md[max(0, m.start() - 60):m.end() + 40]}»")


def area_still_in_place():
    """eventos archived in guia.md but still in the root, and its closed project already in eventos/_ARCHIVO/feria2025, with a
    decision that affects ventas/campana later than its session: a normal state when the area's move belongs to another
    account."""
    a = archived_root()
    for k in [k for k in a if k.startswith("_ARCHIVO/eventos/")]:
        a[k.replace("_ARCHIVO/eventos/feria2025/", "eventos/_ARCHIVO/feria2025/").replace("_ARCHIVO/eventos/area.md",
                                                                                            "eventos/area.md")] = a.pop(k)
    a["eventos/_ARCHIVO/feria2025/decisiones.md"] += ("\n## 2026-11-26 · La campaña usa la lista de la feria de 2025\n"
                                                       "Decidió: Ana Pérez\nPor qué: ya está depurada.\nAfecta a: ventas/campana\n")
    return a


def archived_in_the_area(p):
    root = new_root(area_still_in_place(), OPEN, MIRROR)
    if not (root / "eventos/_ARCHIVO/feria2025/decisiones.md").is_file() or (root / "_ARCHIVO").exists():
        raise flow.Montaje("the sample root does not have eventos in its place with feria2025 in eventos/_ARCHIVO")
    copy, requested = copy_by_rounds(root, CAMPAIGN, p)
    if "eventos/_ARCHIVO/feria2025/decisiones.md" not in requested:
        p.append(f"with eventos archived and still in its place, the rounds do not ask for eventos/_ARCHIVO/feria2025/decisiones.md: "
                 f"they asked for {requested}")
    else:
        i = requested.index("eventos/_ARCHIVO/feria2025/decisiones.md")
        before = [r for r in requested[:i] if r.startswith("_ARCHIVO/eventos/feria2025/")]
        if not before:
            p.append(f"the rounds ask for eventos/_ARCHIVO/feria2025/ before the root's _ARCHIVO: they asked for {requested}")
    rc, out = run(OPEN, copy, CAMPAIGN, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py on the copy exited with {rc}: {short(out)}")
    if not re.search(r"Le afecta una decisión de eventos/feria2025", block(out, "WARNINGS")):
        p.append(f"the decision of eventos/feria2025, closed in eventos/_ARCHIVO, does not warn ventas/campana: WARNINGS says "
                 f"«{block(out, 'WARNINGS')[:400]}»")


def with_rosa(a):
    a["guia.md"] = a["guia.md"].replace("| ventas | Las ventas | Ana Pérez | — |", "| ventas | Las ventas | Ana Pérez | Rosa Díaz |")
    if "| Ana Pérez | Rosa Díaz |" not in a["guia.md"]:
        raise flow.Montaje("the row of ventas does not carry Rosa Díaz in Colabora")
    return a


def collaborator_does_not_move(p):
    # Rosa collaborates in ventas and does not answer for campana: her close does not wait for the listing of ventas/_ARCHIVO
    root = new_root(with_rosa(sample_campaign()), CLOSE, MIRROR)
    lst = copy_with_state(root)
    f = root.parent / "cambios-rosa.json"
    f.write_text(json.dumps({"proyecto": {"estatus": f"{today()} · **Proyecto terminado el {today()}.** Se hizo la campaña."},
                             "sesion": session_entry(today(), "cierre de la campaña", "Rosa Díaz")}, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, CAMPAIGN, f, "--cuenta", ROSA, "--cualquier-fecha", "--sin-rotar", "--sin-fechas",
                    "--listado", lst)
    j = last_json(out)
    if rc != 0 or j.get("error"):
        p.append(f"the close by Rosa, who does not answer for campana, was refused without a listing of ventas/_ARCHIVO (it exited with {rc}): "
                 f"{short(out)}")
        return
    if not any(isinstance(x, dict) and x.get("ruta") == CAMPAIGN for x in j.get("sin_mover") or []):
        p.append(f"the close by Rosa does not leave ventas/campana in «sin_mover»: {j.get('sin_mover')!r}")
    if j.get("mover"):
        p.append(f"the close by Rosa plans to move: {j.get('mover')!r}")
    if "Proyecto terminado el" not in (root / CAMPAIGN / "proyecto.md").read_text(encoding="utf-8"):
        p.append("the close by Rosa did not write the Estatus that closes the project")


def reopen_without_listing(p):
    a = sample_campaign()
    for k in [k for k in a if k.startswith(CAMPAIGN + "/")]:
        a[k.replace(CAMPAIGN + "/", "ventas/_ARCHIVO/campana/")] = a.pop(k)
    a["ventas/_ARCHIVO/campana/proyecto.md"] = a["ventas/_ARCHIVO/campana/proyecto.md"].replace(
        "**Empezado.**", "**Proyecto terminado el 2026-11-20.**")
    reopens = {"proyecto": {"estatus": f"{today()} · **En marcha.** Se retoma."}, "sesion": session_entry(today(), "la reapertura")}
    # 1. with no listing that covers ventas/campana: refused, without writing, and it says to list ventas
    root = new_root(a, CLOSE, MIRROR)
    lst = save_listing(root, "archivada", project_in_the_copy())
    points(root, "ventas/_ARCHIVO/campana", lst)
    before = snapshot(root)
    rc, out, j = close_copy(root, reopens, "--listado", lst)
    err = str(j.get("error") or "")
    if rc == 0 or not err:
        p.append(f"on the copy, without a listing of ventas, the reopening was not refused (it exited with {rc}, mover "
                 f"{j.get('mover')!r}): {short(out)}")
    elif not re.search(r"(?<![_/\w])ventas(?![/\w])", err):
        p.append(f"the reopening's refusal does not say that ventas must be listed: {err[:300]}")
    if differs(before, snapshot(root)):
        p.append(f"the reopening, without knowing whether its place exists, wrote something: {differs(before, snapshot(root))[:6]}")
    # 2. with the non-recursive listing of ventas, without campana: the reopening plans to bring it into view
    root = new_root(a, CLOSE, MIRROR)
    lst = save_listing(root, "archivada", project_in_the_copy())
    points(root, "ventas/_ARCHIVO/campana", lst)
    points(root, "ventas", flat_list(root, "ventas", [("area.md", "file"), ("_ARCHIVO", "dir")]))
    rc, out, j = close_copy(root, reopens, "--listado", lst)
    if rc != 0 or not any(CAMPAIGN + '"' in json.dumps(m, ensure_ascii=False) for m in j.get("mover") or []):
        p.append(f"with ventas free of campana, the reopening does not plan to bring it into view (it exited with {rc}): {short(out)}")


def folder_above(p):
    md = (SESSION / "close.md").read_text(encoding="utf-8")
    if not re.search(r"destination'?s parent folder", md):
        p.append("close.md does not say that the folder above the target is listed («the destination's parent folder»)")


def scenarios(inf):
    for f in (CLOSE, OPEN, MIRROR):
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(REPO)} is missing")
    p = []
    target_before_planning(p)
    inf.escenario("Fix 10 of F13's review: over the copy, a project's destination is checked before planning", p)
    p = []
    missing_area(p)
    inf.escenario("Fix 10 of F13's review: a truly missing archived area keeps the old wording", p)
    p = []
    one_round_less(p)
    without_round_count(p)
    inf.escenario("Fix 10 of F13's review: one round less for an archived area's projects", p)
    p = []
    archived_in_the_area(p)
    inf.escenario("Fix 12 of F13's review: an archived area's closed projects can still be in <area>/_ARCHIVO", p)
    p = []
    collaborator_does_not_move(p)
    inf.escenario("Fix 12 of F13's review: a collaborator who would move nothing is not refused", p)
    p = []
    reopen_without_listing(p)
    folder_above(p)
    inf.escenario("Fix 12 of F13's review: a reopening's destination is checked, and close.md names its parent folder", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
