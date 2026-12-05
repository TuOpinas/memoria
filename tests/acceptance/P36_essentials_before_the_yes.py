#!/usr/bin/env python3
"""P36 · The essential scenarios, walked before each yes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-27, in the plan).

- An essential scenario is marked. Dado a scenario whose title ends with «(esencial)», Cuando the plan shows on the
  board, Entonces the piece's window marks it as essential.
- The verification gets the essential ones of earlier phases, apart. Dado a plan with F1 delivered and two essential
  scenarios in it, and F2 under way, Cuando the reader lists what F2's verification walks, Entonces it gives F2's
  scenarios and, apart, F1's two essential ones.
- No essential ones, only the phase's. Dado earlier phases with no essential scenario, Cuando the reader lists what the
  verification walks, Entonces it gives only the phase's scenarios.
- A failing essential one stops the yes. Dado a verification report where an essential scenario of an earlier phase
  fails, Cuando the session would ask for the yes, Entonces it does not ask for it and says which one failed; this is
  checked by the verification, not by a test.

Through packages/context-core's public interface, imported inside each test and not at the top of the file:
context_core.dev_view.read_plan(text) on the plan of P05_readers.py's sample, changed in the test (each piece carries
escenarios: [{"titulo", "esencial"}]), and the new function escenarios_a_verificar(plan, fase), which returns
{"fase": [titles], "esenciales": [{"pieza", "titulo"}]}. And the board's page (view.html) read as text, which marks the
essential scenario with «data-esencial». The mark on screen and the fourth scenario are left to the verification:
RESUMEN.md says so, and this test prints it.
Usage, from the repository's root: python3 -I tests/acceptance/P36_essentials_before_the_yes.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder nor in the plugin's lib/
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, PLAN, flow  # noqa: E402  (the sample; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
CONTEXT_CORE = REPO / "plugins" / "decisionbits-local" / "lib"   # P58: the package lives in the plugin
VIEW = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "view.html"
MARK = "data-esencial"
SUFFIX = "(esencial)"

# The sample's titles, by piece and phase
T01 = ("Se ven todos los productos", "Un catálogo vacío se dice")   # P01, F1
T02 = ("Cada producto muestra su precio",)                         # P02, F1
T03 = ("Un pedido pagado queda registrado",)                       # P03, F2

# F1 delivered (closed) and F2 under way
PHASES = [("| P01 y P02 pasan | en curso |", "| P01 y P02 pasan | cerrada |"),
          ("| P03 pasa | pendiente |", "| P03 pasa | en curso |")]


# «esencial» in the middle of the title does not make it essential: only «(esencial)» at the end
IN_THE_MIDDLE = "Cada producto (esencial) muestra su precio"
MIDDLE = (f"- **{T02[0]}**\n", f"- **{IN_THE_MIDDLE}**\n")


def essential(title):
    """The change that puts « (esencial)» at the end of a scenario's title."""
    return (f"- **{title}**\n", f"- **{title} {SUFFIX}**\n")


def plan_with(changes):
    text = MUESTRA[PLAN]
    for old, new in changes:
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's plan does not have «{old.strip()[:60]}» exactly once")
        text = text.replace(old, new)
    return text


def dev_view():
    """The context_core.dev_view module, imported here and not at the top of the file."""
    if not (CONTEXT_CORE / "context_core").is_dir():
        raise flow.Montaje(f"the context_core package is not at {CONTEXT_CORE}")
    if str(CONTEXT_CORE) not in sys.path:
        sys.path.insert(0, str(CONTEXT_CORE))
    import context_core.dev_view as m
    return m


def read(text, problems):
    """The plan read by read_plan (the first of what it returns), or None with the reason."""
    r = dev_view().read_plan(text)
    plan = r[0] if isinstance(r, tuple) else r
    if not isinstance(plan, dict):
        problems.append(f"read_plan does not return a plan (an object): {json.dumps(plan, ensure_ascii=False, default=str)[:200]}")
        return None
    return plan


def clean(t):
    """The title without « (esencial)» at the end: the test accepts that the reader keeps it or removes it."""
    t = t.strip() if isinstance(t, str) else t
    return t[:-len(SUFFIX)].rstrip() if isinstance(t, str) and t.endswith(SUFFIX) else t


def marks(plan, problems, expected):
    """expected = {piece: [(title, essential)]}: each piece's scenarios carry their title and «esencial» (bool)."""
    pieces = {p.get("id"): p for p in plan.get("piezas") or [] if isinstance(p, dict)}
    for pid, scs in expected.items():
        seen = (pieces.get(pid) or {}).get("escenarios")
        if not isinstance(seen, list):
            problems.append(f"piece {pid} does not carry its list of scenarios")
            continue
        titles = [clean(e.get("titulo")) if isinstance(e, dict) else None for e in seen]
        if titles != [t for t, _ in scs]:
            problems.append(f"the titles of {pid}'s scenarios are {json.dumps(titles, ensure_ascii=False)}, and the "
                            f"sample says {json.dumps([t for t, _ in scs], ensure_ascii=False)}")
            continue
        for e, (t, es) in zip(seen, scs):
            if "esencial" not in e:
                problems.append(f"scenario «{t}» of {pid} does not carry «esencial» (it has to be {json.dumps(es)})")
            elif e["esencial"] is not es:
                problems.append(f"«esencial» of scenario «{t}» of {pid} is {json.dumps(e['esencial'])}, and it has to be {json.dumps(es)}")


def to_verify(plan, phase, problems, expected_phase, expected_essentials):
    """escenarios_a_verificar(plan, fase) gives the phase's titles and, apart, the essential ones of the earlier ones.
    They are compared without order and without « (esencial)» at the end."""
    m = dev_view()
    f = getattr(m, "escenarios_a_verificar", None)
    if not callable(f):
        problems.append("context_core.dev_view has no function escenarios_a_verificar")
        return
    r = f(plan, phase)
    if not isinstance(r, dict) or "fase" not in r or "esenciales" not in r:
        problems.append(f"escenarios_a_verificar(plan, {phase!r}) does not give {{\"fase\", \"esenciales\"}}: "
                        f"{json.dumps(r, ensure_ascii=False, default=str)[:300]}")
        return
    seen_phase = sorted(clean(t) for t in r["fase"] or [] if isinstance(t, str))
    if seen_phase != sorted(expected_phase) or len(r["fase"] or []) != len(expected_phase):
        problems.append(f"for {phase}, «fase» is {json.dumps(r['fase'], ensure_ascii=False)}, and it has to be "
                        f"{json.dumps(sorted(expected_phase), ensure_ascii=False)}")
    seen = sorted((e.get("pieza"), clean(e.get("titulo"))) for e in r["esenciales"] or [] if isinstance(e, dict))
    if seen != sorted(expected_essentials) or len(r["esenciales"] or []) != len(expected_essentials):
        problems.append(f"for {phase}, «esenciales» is {json.dumps(r['esenciales'], ensure_ascii=False)}, and it has to be "
                        f"{json.dumps([{'pieza': p, 'titulo': t} for p, t in sorted(expected_essentials)], ensure_ascii=False)}")


def page():
    if not VIEW.is_file():
        raise flow.Montaje(f"the board's page is not at {VIEW}")
    return VIEW.read_text(encoding="utf-8", errors="replace")


def scenarios(inf):
    # 1 · An essential scenario is marked: P01's first ends with «(esencial)». read_plan gives it as essential and the
    #     others not; the page marks the scenario with «data-esencial». Added: P02's carries «(esencial)» in the middle
    #     of the title («Cada producto (esencial) muestra su precio»), and is not essential
    problems = []
    plan = read(plan_with([essential(T01[0]), MIDDLE]), problems)
    if plan is not None:
        marks(plan, problems, {"P01": [(T01[0], True), (T01[1], False)], "P02": [(IN_THE_MIDDLE, False)],
                               "P03": [(T03[0], False)]})
    # 2.0.0 (P61, decisionbits-product/plugin#2026-12-01-6): the board no longer opens a piece's window with its
    # scenarios; the essential one is marked in the plan (here, read_plan) and in the tests' RESUMEN.md, where the
    # verification of the following phases looks for it
    inf.escenario("An essential scenario is marked", problems)

    # 2 · The verification gets the essential ones of earlier phases, apart: F1 closed with P01's two scenarios
    #     essential (P02 not), F2 under way. For F2: its scenario and, apart, P01's two
    problems = []
    plan = read(plan_with(PHASES + [essential(T01[0]), essential(T01[1])]), problems)
    if plan is not None:
        to_verify(plan, "F2", problems, list(T03), [("P01", T01[0]), ("P01", T01[1])])
    inf.escenario("The verification gets the essential ones of earlier phases, apart", problems)

    # 2b · Added: an essential one of the phase itself (P03's) goes with the phase's, not apart
    problems = []
    plan = read(plan_with(PHASES + [essential(T01[0]), essential(T01[1]), essential(T03[0])]), problems)
    if plan is not None:
        to_verify(plan, "F2", problems, list(T03), [("P01", T01[0]), ("P01", T01[1])])
    inf.escenario("The verification gets the essential ones of earlier phases, apart (one of the phase's own)", problems)

    # 3 · No essential ones, only the phase's: F1 closed with none marked. For F2, its scenario and no essential one.
    #     Added: for F1, which has no phases before, its three scenarios and no essential one, even if P03's, of F2, a
    #     later phase, is essential
    problems = []
    plan = read(plan_with(PHASES), problems)
    if plan is not None:
        to_verify(plan, "F2", problems, list(T03), [])
    plan = read(plan_with(PHASES + [essential(T03[0])]), problems)
    if plan is not None:
        to_verify(plan, "F1", problems, list(T01 + T02), [])
    inf.escenario("No essential ones, only the phase's", problems)

    # 4 · A failing essential one stops the yes: not this test's
    print(f"  left to the verification: P36 · A failing essential one stops the yes (checked by the verification, "
          f"not by a test: see RESUMEN.md)")


flow.principal("P36", scenarios)
