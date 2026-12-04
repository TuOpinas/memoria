#!/usr/bin/env python3
"""P59 · The board marks only done and a new date (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02,
with his answer of the same day about «hecho»).

- (esencial) The board marks only done and a new date. The only marks are «hecho» and a new date on a step. There is no
  control for a note, a correction, a priority, an answer to a decision or a suggestion. The sync applies both marks as
  today.
- Juanjo's answer (2026-12-02): the sync closes every «hecho», with a note or without one. A step that speaks of
  deciding has no «Hecho» button on the page (it carries «Decidir con Claude» instead).

Through two entries: the functions of the «paginas» block of view.html (paginaInicio, paginaArea, paginaProyecto and
indice), run with node over the «D» of P59_home_without_tabs.py, and the sync's script, apply_changes.py, over a copy
of tests/board/root. The data-marca are looked at only in the HTML those functions return, not in view.html as text
(the development section, outside the block until P61, carries data-marca="tecnica" as a label). That a date chosen
on the board shows is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P59_only_done_and_date.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403

DECIDE = re.compile(r"\b(decidir|decide|decida|decidan|elegir|definir|acordar|aprobar)\b", re.I)
FORBIDDEN = ("Anotar", "Corregir", "Prioridad", "Aceptar", "Cuestionar", "Sugerencia")
ACCOUNTS_ID = "ventas--cuentas"
STEP_DATE = "Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta."
STEP_DONE = "Sostener la llamada semanal con cada cliente."
STEP_DONE_NOTE = "Preparar el contrato de Cliente Uno con la plantilla de propuesta."
STEP_DECIDE = "Decidir el precio de la fase 2 de Cliente Uno."
ACCOUNT = "ana@ejemplo.test"


# ---------- the sync over a copy of the sample root ----------
def root_copy():
    if not SAMPLE_ROOT.is_dir():
        raise flow.Montaje(f"the sample root {SAMPLE_ROOT} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-raiz-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    shutil.copytree(str(SAMPLE_ROOT), str(root))
    project = (root / "ventas" / "cuentas" / "proyecto.md").read_text(encoding="utf-8")
    for step in (STEP_DATE, STEP_DONE, STEP_DONE_NOTE, STEP_DECIDE):
        if "- " + step not in project:
            raise flow.Montaje(f"the sample root no longer has the step «{step}» in ventas/cuentas/proyecto.md")
    return root


def bytes_of(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def doc(id_, kind, step="", old_date="", new_date="", note=""):
    return {"id": id_, "tipo": kind, "proyecto": ACCOUNTS_ID, "paso": step, "fecha_anterior": old_date,
            "fecha_nueva": new_date, "nota": note}


def sync(root, queue, problems):
    """What apply_changes.py prints (a JSON object), or None with the reason."""
    if not APPLY.is_file():
        raise flow.Montaje(f"{APPLY} is missing")
    f = root.parent / "cola.json"
    f.write_text(json.dumps(queue, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(APPLY), str(root), str(f), "--cuenta", ACCOUNT], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       errors="replace", timeout=120)
    try:
        j = json.loads(r.stdout)
        if not isinstance(j, dict):
            raise ValueError
    except ValueError:
        problems.append(f"apply_changes.py exited with {r.returncode} without a JSON object: {(r.stdout + r.stderr).strip()[-300:]}")
        return None
    return j


def ids(j, key):
    v = j.get(key)
    return [x.get("id") for x in v if isinstance(x, dict)] if isinstance(v, list) else None


def id_list(problems, j, key):
    v = ids(j, key)
    if v is None:
        problems.append(f"the sync's output does not bring the list «{key}» (it brings {sorted(j)})")
        return []
    return v


def keys_that_left(problems, j):
    for k in ("para_sesion", "propuestas"):
        if k in j:
            problems.append(f"the sync's output still brings «{k}»")


def scenarios(inf):
    problems = []
    D = sample()
    # the page: only «hecho» and «fecha»
    pages = []
    for f, args in (("paginaInicio", [D]), ("paginaInicio", [D, {"todo": True, "docs": "vigentes"}]),
                    ("paginaArea", [D, "ventas"]), ("paginaArea", [D, "operacion"]),
                    ("paginaProyecto", [D, ACCOUNTS_ID, {"pasos": True}]), ("paginaProyecto", [D, ACCOUNTS_ID]),
                    ("paginaProyecto", [D, ACCOUNTS_ID, {"todo": False, "docs": "borradores"}]),
                    ("paginaProyecto", [D, "operacion--soporte"]), ("indice", [D, ""])):
        h = html_of(f, args, problems)
        if h is None:
            break
        pages.append((f, args, h))
    for f, args, h in pages:
        what = f"{f}({', '.join(json.dumps(a, ensure_ascii=False) for a in args[1:])})"
        others = sorted({at.get("data-marca") for at, _ in elements(h, "data-marca")} - {"hecho", "fecha"})
        if others:
            problems.append(f"{what} has data-marca with other values: {others}")
        if re.search(r"<textarea", h, re.I):
            problems.append(f"{what} has a <textarea")
        for word in FORBIDDEN:
            if re.search(r"\b" + word + r"\b", h):
                problems.append(f"{what} says «{word}»")
    # with the whole list in view («ver.pasos»: without it the page shows 7 tasks, fixes of the F13 reading)
    project = next((h for f, args, h in pages if f == "paginaProyecto" and args[1] == ACCOUNTS_ID), None)
    if project is not None:
        follows = section(project, "Lo que sigue")
        marks = [at.get("data-marca") for at, _ in elements(follows, "data-marca")]
        to_decide = [p["texto"] for p in ACCOUNT_STEPS if DECIDE.search(p["texto"])]
        if set(to_decide) != TO_DECIDE:
            raise flow.Montaje(f"the sample does not have the expected steps about deciding: {to_decide}")
        if marks.count("fecha") != len(ACCOUNT_STEPS):
            problems.append(f"«Lo que sigue» has {marks.count('fecha')} data-marca=\"fecha\", not one per step ({len(ACCOUNT_STEPS)})")
        if marks.count("hecho") != len(ACCOUNT_STEPS) - len(to_decide):
            problems.append(f"«Lo que sigue» has {marks.count('hecho')} data-marca=\"hecho\", not one per step that does not "
                            f"speak of deciding ({len(ACCOUNT_STEPS) - len(to_decide)})")
        copies = [t for _, t in elements(follows, "data-copia") if "Decidir con Claude" in t]
        if len(copies) != len(to_decide):
            problems.append(f"«Lo que sigue» has {len(copies)} data-copia controls «Decidir con Claude», not one per "
                            f"step that speaks of deciding ({len(to_decide)})")
    # the sync: the date is written, the two «hecho» are closed
    root = root_copy()
    j = sync(root, [doc("c-fecha", "fecha", STEP_DATE, "2026-10-06", "2026-12-15"),
                    doc("c-hecho", "hecho", STEP_DONE),
                    doc("c-hecho-nota", "hecho", STEP_DONE_NOTE, note="Ya se mandó a firma.")], problems)
    if j is not None:
        if "c-fecha" not in id_list(problems, j, "aplicados"):
            problems.append(f"the new date is not in «aplicados»: {json.dumps(j.get('aplicados'), ensure_ascii=False)[:200]}")
        md = (root / "ventas" / "cuentas" / "proyecto.md").read_text(encoding="utf-8")
        if "- Llamar a Cliente Uno antes del 2026-12-15 para cerrar la propuesta." not in md:
            problems.append("proyecto.md does not carry the new date (2026-12-15) in the call's step")
        done = id_list(problems, j, "hechos")
        for i in ("c-hecho", "c-hecho-nota"):
            if i not in done:
                problems.append(f"the «hecho» {i} is not in «hechos»")
        note = [x for x in (j.get("hechos") or []) if isinstance(x, dict) and x.get("id") == "c-hecho-nota"]
        if note and note[0].get("nota") != "Ya se mandó a firma.":
            problems.append(f"the «hecho» with a note does not carry its note in «hechos»: {json.dumps(note[0], ensure_ascii=False)[:160]}")
        if note and note[0].get("paso") != STEP_DONE_NOTE:
            problems.append(f"the «hecho» with a note does not carry its step in «hechos»: {json.dumps(note[0], ensure_ascii=False)[:160]}")
        left_out = ids(j, "fuera") or []
        if set(left_out) & {"c-fecha", "c-hecho", "c-hecho-nota"}:
            problems.append(f"«fuera» brings marks that are applied: {left_out}")
        keys_that_left(problems, j)
    inf.escenario("The board marks only done and a new date (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
