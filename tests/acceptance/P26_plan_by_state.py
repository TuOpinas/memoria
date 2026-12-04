#!/usr/bin/env python3
"""P26 · The plan by state (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- States are told apart. Dado a follow-up that gives one piece as finished, one as under way and one with no state,
  Cuando the plan opens, Entonces the finished one is dimmed with a check and folded at the end of its column, the one
  under way goes first and highlighted, and the other is drawn as today.
- The phase says what is left. Dado a phase with hours in its pieces and some finished, Cuando the plan opens, Entonces
  its header says the hours left of the total and the pieces finished of the total, and a closed phase is folded.
- A pending decision reads as one. Dado a piece with text in «Para antes», Cuando the plan opens, Entonces its mark says
  «decisión pendiente» and its window «Decisión pendiente antes de construirla: …».
- The phase's close is seen. Dado a phase with hours for its close in the plan, Cuando the plan opens, Entonces its
  column ends with a «Cierre de fase» line with those hours, and the phase's total counts them.
- A technical piece is marked. Dado a piece whose «Hecha cuando» says it is technical, with no scenarios, Cuando the
  plan opens, Entonces its card carries «técnica».
- Without a follow-up, as today. Dado a project with no follow-up, Cuando the plan opens, Entonces every piece is drawn
  as in 1.29.1, with the warning it already gives.

Through F5's two inputs: the board's generator on P05_readers.py's sample root (plan.piezas[].grupo and tecnica;
plan.fases[].horas_cierre, horas_total, piezas_total, piezas_hechas and horas_faltan), and the board's page (view.html)
read as text, for the «técnica» mark (data-marca="tecnica"), the pending decision's texts and «Cierre de fase». The
dimming, the check, the folding, the order in the column, what the phase's header says and that the «Cierre de fase»
line comes at the foot of the column with its hours are left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P26_plan_by_state.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one copy)

VIEW = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "view.html"
TECHNICAL_MARK = 'data-marca="tecnica"'
PENDING, PENDING_WINDOW = "decisión pendiente", "Decisión pendiente antes de construirla:"
CLOSE = "Cierre de fase"

# «Horas» and «Para antes» in «Piezas», as in P22
PIECES_HEADER = ("| Pieza | Fase | Qué entrega |\n|---|---|---|",
                 "| Pieza | Fase | Qué entrega | Horas | Para antes |\n|---|---|---|---|---|")
ROW = {"P01": "| P01 · Lista de productos | F1 | La tienda muestra todos los productos con su categoría |",
       "P02": "| P02 · Precios | F1 | Cada producto muestra su precio vigente |",
       "P03": "| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |"}
STOP = "Que Ana Pérez apruebe la lista de precios"

# «Horas de cierre» at the end of «Fases»; and each phase's state
PHASES_HEADER = ("| Fase | Qué podrá hacer quién | Versión | Listo cuando | Estado |\n|---|---|---|---|---|",
                 "| Fase | Qué podrá hacer quién | Versión | Listo cuando | Estado | Horas de cierre |\n|---|---|---|---|---|---|")
PHASE = {"F1": "| F1 · Catálogo | El cliente ve los productos y sus precios | 1.0.0 | P01 y P02 pasan | en curso |",
         "F2": "| F2 · Pedidos | El cliente pide y paga en línea | 1.1.0 | P03 pasa | pendiente |"}

# The last entry of P05's sample: P01 «unida» (finished: its pull request was merged), P02 «en curso», P03 absent
LAST = "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n| P01 | unida |\n| P02 | en curso |\n"
# That entry with P01 reverted: under way, not finished
REVERTED = (SEGUIMIENTO, LAST, LAST.replace("| P01 | unida |", "| P01 | Revertida |"))
NO_FOLLOW_UP = ([(PROYECTO_MD, f"Seguimiento: {SEGUIMIENTO}", "Seguimiento: por crear")], [SEGUIMIENTO])
P03_SCENARIO = ("- **Un pedido pagado queda registrado**\n  Dado un cliente con dos productos elegidos\n"
                "  Cuando paga su pedido\n  Entonces el pedido queda registrado como pagado\n")


def pieces_with(cells):
    """«Horas» and «Para antes» after «Qué entrega»: cells = {piece: (hours, para antes)}."""
    return [(PLAN,) + PIECES_HEADER] + [(PLAN, ROW[p], f"{ROW[p]} {h} | {pa} |") for p, (h, pa) in cells.items()]


def phases_with(close=None, states=None):
    """The «Fases» table with the «Horas de cierre» column (close = {phase: cell}) and/or another state (states = {phase: state})."""
    changes = [(PLAN,) + PHASES_HEADER] if close is not None else []
    for f, row in PHASE.items():
        new = row
        if states and f in states:
            new = new.rsplit("|", 2)[0] + f"| {states[f]} |"
        if close is not None:
            new += f" {close[f]} |"
        if new != row:
            changes.append((PLAN, row, new))
    return changes


def page():
    if not VIEW.is_file():
        raise flow.Montaje(f"the board's page is not at {VIEW}")
    return VIEW.read_text(encoding="utf-8", errors="replace")


def same_number(problems, what, seen, expected):
    ok = seen is None if expected is None else (
        isinstance(seen, (int, float)) and not isinstance(seen, bool) and abs(seen - expected) < 1e-9)
    if not ok:
        problems.append(f"{what} is {json.dumps(seen)}, and the sample says {json.dumps(expected)}")


def key(problems, what, row, k, expected, number=False):
    """row[k] has to be there (null too) and equal expected."""
    if not isinstance(row, dict):
        problems.append(f"{what} is missing")
    elif k not in row:
        problems.append(f"{what} has no «{k}» (it has to be {json.dumps(expected, ensure_ascii=False)})")
    elif number:
        same_number(problems, f"«{k}» of {what}", row[k], expected)
    else:
        igual(problems, f"«{k}» of {what}", row[k], expected)


def groups(d, problems, expected):
    seen = por_clave(saca(d, "plan", "piezas"), "id")
    for pid, g in expected.items():
        key(problems, f"piece {pid}", seen.get(pid), "grupo", g)


def phases(d, problems, expected):
    """expected = {phase: {key: value}}; the hours ones are compared as numbers."""
    seen = por_clave(saca(d, "plan", "fases"), "id")
    for fid, keys in expected.items():
        for k, v in keys.items():
            key(problems, f"phase {fid}", seen.get(fid), k, v, number=k.startswith("horas"))


def no_close_warning(d, problems):
    bad = [t for t in avisos(d, "plan") if "Horas de cierre" in t]
    if bad:
        problems.append(f"without the column, a warning of the plan mentions «Horas de cierre»: {json.dumps(bad, ensure_ascii=False)}")


def scenarios(inf):
    # 1 · States are told apart: the sample as it is, P01 «unida» (finished), P02 «en curso» and P03 with no state in
    #     the last entry (pending)
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        groups(d, problems, {"P01": "hecha", "P02": "en_curso", "P03": "pendiente"})
    inf.escenario("States are told apart", problems)

    # 1b · Added: case-insensitive, «UNIDA» is finished and «revertida» under way; a state that is none of those
    #      («pendiente») is pending. And «ENTREGADA (1.0.0)» is finished too
    problems = []
    other = "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n| P01 | UNIDA |\n| P02 | revertida |\n| P03 | pendiente |\n"
    d = pestana(*generar([(SEGUIMIENTO, LAST, other)]), problems)
    if d is not None:
        groups(d, problems, {"P01": "hecha", "P02": "en_curso", "P03": "pendiente"})
    other = LAST.replace("| P01 | unida |", "| P01 | ENTREGADA (1.0.0) |")
    d = pestana(*generar([(SEGUIMIENTO, LAST, other)]), problems)
    if d is not None:
        groups(d, problems, {"P01": "hecha"})
    inf.escenario("States are told apart (merged, reverted, another state and delivered in capitals)", problems)

    # 2 · The phase says what is left: P01 0.5 h (merged: finished), P02 0.75 h (under way), P03 1.5 h. No «Horas de
    #     cierre». F1: 1.25 in total, 0.75 left, 1 of 2 pieces finished; F2: 1.5, 1.5 left, 0 of 1. With F1 closed,
    #     0 left. Added: with P01 «Revertida» it is not finished: F1 0 of 2 and 1.25 left
    problems = []
    hours = pieces_with({"P01": ("0.5", ""), "P02": ("0.75", ""), "P03": ("1.5", "")})
    d = pestana(*generar(hours), problems)
    if d is not None:
        phases(d, problems, {
            "F1": {"horas": 1.25, "horas_cierre": None, "horas_total": 1.25, "horas_faltan": 0.75, "piezas_total": 2,
                   "piezas_hechas": 1},
            "F2": {"horas": 1.5, "horas_cierre": None, "horas_total": 1.5, "horas_faltan": 1.5, "piezas_total": 1,
                   "piezas_hechas": 0}})
        no_close_warning(d, problems)
    d = pestana(*generar(hours + phases_with(states={"F1": "cerrada", "F2": "en curso"})), problems)
    if d is not None:
        phases(d, problems, {"F1": {"horas_total": 1.25, "horas_faltan": 0}, "F2": {"horas_faltan": 1.5}})
    d = pestana(*generar(hours + [REVERTED]), problems)
    if d is not None:
        phases(d, problems, {"F1": {"horas_faltan": 1.25, "piezas_hechas": 0}})
    inf.escenario("The phase says what is left", problems)

    # 2b · Added: with no hours anywhere, the total and what is left are null, and the pieces are counted the same
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        phases(d, problems, {
            "F1": {"horas_total": None, "horas_faltan": None, "piezas_total": 2, "piezas_hechas": 1},
            "F2": {"horas_total": None, "horas_faltan": None, "piezas_total": 1, "piezas_hechas": 0}})
        no_close_warning(d, problems)
    inf.escenario("The phase says what is left (no hours)", problems)

    # 3 · A pending decision reads as one: P02 carries text in «Para antes» and it keeps arriving; the page carries the
    #     «decisión pendiente» label and the window's text
    problems = []
    d = pestana(*generar(pieces_with({"P01": ("", ""), "P02": ("", STOP), "P03": ("", "")})), problems)
    if d is not None:
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        for pid, pa in (("P01", ""), ("P02", STOP), ("P03", "")):
            key(problems, f"piece {pid}", seen.get(pid), "para_antes", pa)
    # 2.0.0 (P61, decisionbits-product/plugin#2026-12-01-6): the board's page no longer has columns nor a piece window,
    # only each piece with its state; «Para antes» is still read and the verification asks for it, not the page
    inf.escenario("A pending decision reads as one", problems)

    # 4 · The phase's close is seen: «Horas de cierre» F1 «0,5» and F2 «1.5 h», with the pieces' hours of 2 and P01
    #     merged. F1: 1.25 + 0.5 = 1.75, left 0.75 + 0.5 = 1.25; F2: 1.5 + 1.5 = 3, left 3. The page carries
    #     «Cierre de fase»
    problems = []
    d = pestana(*generar(hours + phases_with(close={"F1": "0,5", "F2": "1.5 h"})), problems)
    if d is not None:
        phases(d, problems, {
            "F1": {"horas": 1.25, "horas_cierre": 0.5, "horas_total": 1.75, "horas_faltan": 1.25},
            "F2": {"horas": 1.5, "horas_cierre": 1.5, "horas_total": 3, "horas_faltan": 3}})
    # 2.0.0 (P61): with no columns on the page, the close's hours are looked at in the data, not in «Cierre de fase»
    inf.escenario("The phase's close is seen", problems)

    # 4b · Added: with no hours in the pieces, the empty cell is null and «1» counts alone: F1 all null; F2 close 1,
    #      total 1, left 1
    problems = []
    d = pestana(*generar(phases_with(close={"F1": "", "F2": "1"})), problems)
    if d is not None:
        phases(d, problems, {
            "F1": {"horas": None, "horas_cierre": None, "horas_total": None, "horas_faltan": None},
            "F2": {"horas": None, "horas_cierre": 1, "horas_total": 1, "horas_faltan": 1}})
    inf.escenario("The phase's close is seen (empty cell, and no hours in the pieces)", problems)

    # 5 · A technical piece is marked: P03's block in «Hecha cuando» says «Pieza técnica, sin escenarios» (with a
    #     capital) instead of its scenario; P01 and P02 do not. The page carries the card's mark
    problems = []
    d = pestana(*generar([(PLAN, P03_SCENARIO, "Pieza técnica, sin escenarios.\n")]), problems)
    if d is not None:
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        for pid, t in (("P01", False), ("P02", False), ("P03", True)):
            key(problems, f"piece {pid}", seen.get(pid), "tecnica", t)
    # 2.0.0 (P61): with no cards on the page, «técnica» is looked at in the data, not in the card's mark
    inf.escenario("A technical piece is marked", problems)

    # 6 · Without a follow-up, as today: «Seguimiento: por crear» and no file. The pieces with no state and a null
    #     group, the phases with their pieces, piezas_hechas and horas_faltan null, and the follow-up's warning that
    #     already comes out
    problems = []
    d = pestana(*generar(*NO_FOLLOW_UP), problems)
    if d is not None:
        igual(problems, "the phases and their pieces", [(saca(f, "id"), saca(f, "piezas")) for f in saca(d, "plan", "fases") or []],
              [(f[0], f[6]) for f in FASES])
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        igual(problems, "the plan's pieces", sorted(seen), sorted(PIEZAS))
        for pid, p in seen.items():
            if p.get("estado") is not None or p.get("fecha_estado") is not None:
                problems.append(f"{pid} carries a state with no follow-up: {p.get('estado')!r}, {p.get('fecha_estado')!r}")
        groups(d, problems, {p: None for p in PIEZAS})
        phases(d, problems, {"F1": {"piezas_total": 2, "piezas_hechas": None, "horas_faltan": None},
                             "F2": {"piezas_total": 1, "piezas_hechas": None, "horas_faltan": None}})
        if not avisos(d, "seguimiento"):
            problems.append("no warning of the «seguimiento» part says there is no follow-up yet")
        no_close_warning(d, problems)
    # Added: with no follow-up but with hours, what is left is still null (the total is not)
    d = pestana(*generar(hours + NO_FOLLOW_UP[0], NO_FOLLOW_UP[1]), problems)
    if d is not None:
        phases(d, problems, {"F1": {"horas_total": 1.25, "horas_faltan": None}})
    inf.escenario("Without a follow-up, as today", problems)


flow.principal("P26", scenarios)
