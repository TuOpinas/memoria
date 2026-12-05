#!/usr/bin/env python3
"""P68 · Closed out of view, over the copy (fixes of F13's review, approved by Juanjo Jiménez-Alfaro on December 3,
2026).

- A move on the computer never nests a folder or overwrites a file. Over the copy, the destination is checked against
  the folder's listing as well as the copy: one that exists on the computer and not in the copy is refused before
  planning, writing nothing. The recipe the close returns moves only if the destination does not exist, and never with a
  bare `mv`.
- Over the copy, the opening finds what is archived (P68's scenario 3, esencial). A copy built round by round, as the
  session builds it, without listing the area up front: the archived area comes out as archived, never as missing, and
  a closed project's decision warns the project it affects.

Reuses the sample root of P68_readers.py. Runs close.py --sin-fechas (with --listado and with the non-recursive listing of
<area>/_ARCHIVO noted by mirror.py listado, as the session does on the copy), mirror.py rutas by rounds and open.py, as subprocesses.
Usage, from the repository root: python3 -I tests/acceptance/P68_copy_and_computer.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, shutil, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P68_readers import *  # noqa: E402,F401,F403  (the sample root and how the scripts are run)
from P68_readers import flow  # noqa: E402

CAMPAIGN = "ventas/campana"
OLD = f"{CAMPAIGN}/entregables/viejo.md"
LOOSE_MV = re.compile(r"`mv`|(?<![\w-])mv (?!-n\b)")


def sample_campaign():
    """ventas/campana with viejo.md in view and nothing in any _ARCHIVO."""
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package(CAMPAIGN, "Campaña"))
    a[OLD] = ("---\nestado: vigente\nactualizado: 2026-11-20\naportacion: el plan, primera versión\nbasado_en: []\n---\n"
                "# Plan\n\nLa primera versión.\n")
    a[f"{CAMPAIGN}/entregables/nuevo.md"] = ("---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan, segunda "
                                            f"versión\nbasado_en: [{OLD}]\n---\n# Plan 2\n\nParte de la primera.\n")
    return a


def entries_of(names):
    """A recursive device_list_dir made by hand: the names (relative to the listed folder), their folders included."""
    out, dirs = [], set()
    for n in names:
        parts = n.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
        out.append({"name": n, "type": "file", "size": 10, "mtimeMs": 1764000000000, **({"depth": n.count("/")} if "/" in n else {})})
    out += [{"name": d, "type": "dir", **({"depth": d.count("/")} if "/" in d else {})} for d in sorted(dirs)]
    return out


def save_listing(root, name, names):
    f = root.parent / f"listado-{name}.json"
    f.write_text(json.dumps({"entries": entries_of(names)}), encoding="utf-8")
    return f


def close_copy(root, changes, *extra):
    f = root.parent / "cambios-copia.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, CAMPAIGN, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-rotar", "--sin-fechas", *extra)
    return rc, out, last_json(out)


def replacement_changes():
    return {"otros": [{"ruta": OLD, "reemplazos": [
        {"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
            "sesion": session_entry(today(), "el plan nuevo reemplaza al viejo")}


def closing_changes():
    return {"proyecto": {"estatus": f"{today()} · **Proyecto terminado el {today()}.** Se hizo la campaña."},
            "sesion": session_entry(today(), "cierre de la campaña")}


def project_in_the_copy():
    """The project's files in their place, as device_list_dir of ventas/campana (relative to it)."""
    return ["proyecto.md", "decisiones.md", "sesiones.md", "entregables/viejo.md", "entregables/nuevo.md"]


def target_on_the_computer(p):
    # 1. a deliverable: entregables/_ARCHIVO/viejo.md exists on the computer (the close's listing) and not in the copy
    root = new_root(sample_campaign(), CLOSE)
    lst = save_listing(root, "campana", project_in_the_copy() + ["entregables/_ARCHIVO/viejo.md"])
    before = snapshot(root)
    rc, out, j = close_copy(root, replacement_changes(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"with entregables/_ARCHIVO/viejo.md in the computer's listing and not in the copy, the replacement was not "
                 f"refused (it exited with {rc}): {short(out)}")
    elif "_ARCHIVO/viejo.md" not in str(j.get("error")):
        p.append(f"the refusal does not name the taken target: {short(out)}")
    if j.get("mover"):
        p.append(f"with the target taken, the close plans to move: {j.get('mover')!r}")
    if differs(before, snapshot(root)):
        p.append(f"with the target taken on the computer something was written: {differs(before, snapshot(root))[:6]}")
    # 2. a project: ventas/_ARCHIVO/campana exists according to the non-recursive listing of ventas/_ARCHIVO, the one the
    # session takes before the call that closes (close.md; fix 10 of F13's review)
    root = new_root(sample_campaign(), CLOSE, MIRROR)
    lv = root.parent / "listado-ventas-archivo.json"
    lv.write_text(json.dumps({"entries": [{"name": "campana", "type": "dir"}]}), encoding="utf-8")
    rc, out = run(MIRROR, "listado", root, "ventas/_ARCHIVO", lv)
    if rc != 0:
        raise flow.Montaje(f"mirror.py listado exited with {rc}: {short(out)}")
    lst = save_listing(root, "campana", project_in_the_copy())
    before = snapshot(root)
    rc, out, j = close_copy(root, closing_changes(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"with ventas/_ARCHIVO/campana on the computer and not in the copy, the close was not refused (it exited with {rc}): "
                 f"{short(out)}")
    if differs(before, snapshot(root)):
        p.append(f"with the project already in the computer's archive something was written: {differs(before, snapshot(root))[:6]}")


def recipe(p):
    root = new_root(sample_campaign(), CLOSE)
    lst = save_listing(root, "campana", project_in_the_copy())
    rc, out, j = close_copy(root, replacement_changes(), "--listado", lst)
    if rc != 0 or not j.get("mover"):
        p.append(f"the replacement on the copy exited with {rc} or without «mover»: {short(out)}")
        return
    text = json.dumps(j.get("respuesta"), ensure_ascii=False)
    loose_one = LOOSE_MV.search(text)
    if loose_one:
        p.append(f"the recipe to move carries a bare `mv`: «…{text[max(0, loose_one.start() - 120):loose_one.end() + 60]}…»")
    if "mv -n" not in text:
        p.append("the recipe to move does not use `mv -n`")
    if not re.search(r"test -e", text):
        p.append("the recipe does not check first with `test -e` whether the target exists")
    md = (SESSION / "close.md").read_text(encoding="utf-8")
    m = re.search(r"\*\*Out of view, after returning\*\*.*?(?=\n\n)", md, re.S)
    if not m:
        raise flow.Montaje("close.md does not have «Out of view, after returning»")
    loose_one = LOOSE_MV.search(m.group(0))
    if loose_one:
        p.append(f"close.md, «Out of view, after returning», carries a bare `mv`: «…{m.group(0)[max(0, loose_one.start() - 100):loose_one.end() + 40]}…»")
    if "test -e" not in m.group(0) or "mv -n" not in m.group(0):
        p.append("close.md, «Out of view, after returning», does not say `test -e` and `mv -n`")
    if not re.search(r"connector[^.]*already[^.]*(name|item)|already holds", m.group(0)):
        p.append("close.md does not say that, with the Drive connector, nothing is moved if _ARCHIVO already holds an item with that name")


def with_affects():
    """The root of P68_readers with a decision of feria, closed, that affects ventas/campana and is later than its session."""
    a = archived_root()
    a["ventas/_ARCHIVO/feria/decisiones.md"] += ("\n## 2026-11-26 · La campaña usa la lista de la feria\nDecidió: Ana Pérez\n"
                                                  "Por qué: ya está depurada.\nAfecta a: ventas/campana\n")
    return a


def copy_by_rounds(root, active, p):
    """The copy as the session builds it: the listing of the project's folder, and rounds of mirror.py rutas in which what
    exists is brought and what does not is noted with «falta». Without listing the area first."""
    copy = root.parent / "copia" / "Prueba"
    copy.mkdir(parents=True)
    file, _ = listing(root, active)
    rc, out = run(MIRROR, "listado", copy, active, file)
    if rc != 0:
        raise flow.Montaje(f"mirror.py listado exited with {rc}: {short(out)}")
    requested = []
    for _round in range(12):
        rc, out = run(MIRROR, "rutas", copy, active, "--listado", file)
        if rc != 0:
            p.append(f"mirror.py rutas exited with {rc}: {short(out)}")
            return copy, requested
        paths = [l.strip() for l in out.splitlines() if l.strip()]
        if paths == ["COMPLETE"]:
            break
        requested += paths
        for r in paths:
            if (root / r).is_file():
                (copy / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / r, copy / r)
            else:
                run(MIRROR, "falta", copy, r)
    else:
        p.append(f"mirror.py rutas did not reach COMPLETE in twelve rounds; the last it asked for: {paths[:5]}")
    return copy, requested


def opening_on_the_copy(p):
    root = new_root(with_affects(), OPEN, MIRROR)
    copy, requested = copy_by_rounds(root, CAMPAIGN, p)
    if "ventas/_ARCHIVO/feria/decisiones.md" not in requested:
        p.append(f"the rounds do not ask for ventas/_ARCHIVO/feria/decisiones.md when ventas/feria/decisiones.md is missing: they asked for {requested}")
    if "_ARCHIVO/eventos/area.md" not in requested:
        p.append(f"the rounds do not ask for _ARCHIVO/eventos/area.md when eventos/area.md is missing: they asked for {requested}")
    rc, out = run(OPEN, copy, CAMPAIGN, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py on the copy exited with {rc}: {short(out)}")
    if not re.search(r"Le afecta una decisión de ventas/feria", block(out, "WARNINGS")):
        p.append(f"the decision of ventas/feria, closed, does not warn ventas/campana: WARNINGS says «{block(out, 'WARNINGS')[:400]}»")
    # the archived area that did not reach the copy (the minimal one does not bring _ARCHIVO) comes out as archived, never as missing
    copy_b = root.parent / "copia2" / "Prueba"
    (copy_b / "ventas").mkdir(parents=True)
    (copy_b / "compras").mkdir(parents=True)
    for r in ("guia.md", "metodo.md", "ventas/area.md", "compras/area.md"):
        shutil.copy2(root / r, copy_b / r)
    run(MIRROR, "falta", copy_b, "eventos/area.md")
    rc, out = run(OPEN, copy_b, "--minima", "--cuenta", ANA, "--sin-fechas")
    lines = [l for l in (out or "").splitlines() if "eventos" in l]
    if rc != 0:
        p.append(f"open.py --minima on the copy exited with {rc}: {short(out)}")
    bad = [l for l in lines if re.search(r"aún no se creó|no está sincronizada|no se pudo leer", l)]
    if bad:
        p.append(f"the archived area eventos comes out as missing: «{bad[0].strip()[:200]}»")
    if not any(re.search(r"archivada", l, re.I) for l in lines):
        p.append(f"the archived area eventos does not come out as archived: {[l.strip()[:120] for l in lines]}")


def scenarios(inf):
    for f in (CLOSE, OPEN, MIRROR):
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(REPO)} is missing")
    p = []
    target_on_the_computer(p)
    recipe(p)
    inf.escenario("Fixes of F13's review: a move on the computer never nests a folder or overwrites a file", p)
    p = []
    opening_on_the_copy(p)
    inf.escenario("Fixes of F13's review: over the copy, the opening finds what is archived (esencial)", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
