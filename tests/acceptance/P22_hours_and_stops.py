#!/usr/bin/env python3
"""P22 · Hours and stops in the plan (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- A piece shows its hours. Given a plan whose «Piezas» table has «Horas», When the plan opens on the tab, Then each
  card shows its hours and each phase the sum of its pieces.
- A stop is marked. Given a piece with text in «Para antes», When the plan opens, Then its card carries a mark, and
  its window says what is asked before building it.
- Without the columns the plan is drawn as today. Given a plan with neither column, When it opens, Then it is drawn
  as in 1.29.0 and the tab does not warn.

Through F2's entry: the board generator on P05_readers.py's sample root, and what it writes in
desarrollo/ventas--portal.json: plan.piezas[].horas (number or null) and para_antes (text, "" without it), and
plan.fases[].horas (the sum of its pieces', or null). That the card shows the hours and the mark, the sum in the phase
and what the window says are left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P22_hours_and_stops.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)

HEADER = ("| Pieza | Fase | Qué entrega |\n|---|---|---|",
            "| Pieza | Fase | Qué entrega | Horas | Para antes |\n|---|---|---|---|---|")
ROW = {"P01": "| P01 · Lista de productos | F1 | La tienda muestra todos los productos con su categoría |",
        "P02": "| P02 · Precios | F1 | Cada producto muestra su precio vigente |",
        "P03": "| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |"}
STOP = "Que Ana Pérez apruebe la lista de precios"


def columns(cells):
    """The changes that put «Horas» and «Para antes» after «Qué entrega»: cells = {piece: (hours, para antes)}."""
    return [(PLAN,) + HEADER] + [(PLAN, ROW[p], f"{ROW[p]} {h} | {pa} |") for p, (h, pa) in cells.items()]


def same_hours(problems, what, seen, expected):
    ok = seen is None if expected is None else (
        isinstance(seen, (int, float)) and not isinstance(seen, bool) and abs(seen - expected) < 1e-9)
    if not ok:
        problems.append(f"{what} is {json.dumps(seen)}, and the sample says {json.dumps(expected)}")


def check(d, problems, pieces, phases):
    """pieces: {id: (hours, para antes)}; phases: {id: hours}. The keys must be there, also with null or ""."""
    seen = por_clave(saca(d, "plan", "piezas"), "id")
    for pid, (h, pa) in pieces.items():
        p = seen.get(pid)
        if p is None:
            problems.append(f"piece {pid} is missing in the plan")
            continue
        if "horas" not in p:
            problems.append(f"piece {pid} does not carry «horas» (it must be {json.dumps(h)})")
        else:
            same_hours(problems, f"«horas» of {pid}", p["horas"], h)
        if "para_antes" not in p:
            problems.append(f"piece {pid} does not carry «para_antes» (it must be {json.dumps(pa, ensure_ascii=False)})")
        else:
            igual(problems, f"«para_antes» of {pid}", p["para_antes"], pa)
    seen = por_clave(saca(d, "plan", "fases"), "id")
    for fid, h in phases.items():
        f = seen.get(fid)
        if f is None:
            problems.append(f"phase {fid} is missing in the plan")
        elif "horas" not in f:
            problems.append(f"phase {fid} does not carry «horas» (it must be {json.dumps(h)})")
        else:
            same_hours(problems, f"«horas» of phase {fid}", f["horas"], h)


def no_warning(d, problems):
    bad = [t for t in avisos(d, "plan") if "Horas" in t or "Para antes" in t]
    if bad:
        problems.append(f"a warning of the plan mentions «Horas» or «Para antes»: {json.dumps(bad, ensure_ascii=False)}")


def scenarios(rep):
    # 1 · A piece shows its hours: «0.5», «0,75» and «1.5 h»; F1 adds up to 1.25 and F2, 1.5
    problems = []
    d = pestana(*generar(columns({"P01": ("0.5", ""), "P02": ("0,75", ""), "P03": ("1.5 h", "")})), problems)
    if d is not None:
        check(d, problems, {"P01": (0.5, ""), "P02": (0.75, ""), "P03": (1.5, "")}, {"F1": 1.25, "F2": 1.5})
        no_warning(d, problems)
    rep.escenario("A piece shows its hours", problems)

    # 1b · Added: the empty cell is null and does not count in the sum; a phase with no piece with hours, null. «1» whole
    problems = []
    d = pestana(*generar(columns({"P01": ("1", ""), "P02": ("", ""), "P03": ("", "")})), problems)
    if d is not None:
        check(d, problems, {"P01": (1, ""), "P02": (None, ""), "P03": (None, "")}, {"F1": 1, "F2": None})
    rep.escenario("A piece shows its hours (the empty cell does not count)", problems)

    # 2 · A stop is marked: P02 carries text in «Para antes»; the others, the cell empty. Without hours: 1 and 1b check them
    problems = []
    d = pestana(*generar(columns({"P01": ("", ""), "P02": ("", STOP), "P03": ("", "")})), problems)
    if d is not None:
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        for pid, pa in (("P01", ""), ("P02", STOP), ("P03", "")):
            if pid not in seen:
                problems.append(f"piece {pid} is missing in the plan")
            elif "para_antes" not in seen[pid]:
                problems.append(f"piece {pid} does not carry «para_antes» (it must be {json.dumps(pa, ensure_ascii=False)})")
            else:
                igual(problems, f"«para_antes» of {pid}", seen[pid]["para_antes"], pa)
    rep.escenario("A stop is marked", problems)

    # 3 · Without the columns the plan is drawn as today: the sample as it is; the phases and pieces of 1.29.0, hours
    #     null, para_antes "", and no warning of the plan asks for them
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        igual(problems, "the phases and their pieces", [(saca(f, "id"), saca(f, "piezas")) for f in saca(d, "plan", "fases") or []],
              [(f[0], f[6]) for f in FASES])
        check(d, problems, {p: (None, "") for p in PIEZAS}, {"F1": None, "F2": None})
        no_warning(d, problems)
    rep.escenario("Without the columns the plan is drawn as today", problems)


flow.principal("P22", scenarios)
