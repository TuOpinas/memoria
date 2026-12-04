#!/usr/bin/env python3
"""P02 · One run for all active pieces (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-22, in the plan).

- One run tests every active piece. Given three active pieces, When the check runs, Then one runner process tests
  all three and names any that failed.
- A skipped test does not count as passing. Given an active piece with a skipped test, When the check runs, Then it
  fails and names that piece.

Against the workflow template (pruebas-aceptacion.yml), with pytest, the whole workflow on a code pull request.
«One runner process»: every seeded test sees the same process id. How each scenario is set up, and what it asks
beyond it, is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P02_one_run.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

CODE = {"app/main.py": "x = 2\n"}
THREE = ("P1_alta", "P2_lista", "P3_baja")


def scenarios(rep):
    accept, active = flow.plantilla_activas()

    def three(results):
        """P1, P2 and P3 active with those results, and P4 with a failing test that is not active yet."""
        base = {active: "P1\nP2\nP3\n", f"{accept}/P4_nueva.py": flow.sembrada("P4_nueva", "falla")}
        for n, r in zip(THREE, results):
            base[f"{accept}/{n}.py"] = flow.sembrada(n, r)
        extra, read = flow.marcas()
        rc, output = flow.comprobar(base, CODE, "P9 · otra cosa", extra)
        seen = read()
        problems = []
        missing = sorted(set(THREE) - {n for n, _ in seen})
        if missing:
            problems.append(f"the tests of {', '.join(missing)} did not run")
        if len({pid for _, pid in seen}) > 1:
            problems.append(f"the tests ran in {len({pid for _, pid in seen})} runner processes, not in one")
        if "P4_nueva" in {n for n, _ in seen}:
            problems.append("P4's test ran, and P4 is not active")
        return rc, output, problems

    # 1 · One run tests every active piece: P1 and P3 fail, P2 passes
    rc, output, problems = three(("falla", "pasa", "falla"))
    err = flow.errores(output)
    if rc == 0:
        problems.append("the check passed with P1 and P3 failing")
    for p in ("P1", "P3"):
        if not flow.nombra(err, p):
            problems.append(f"no error names {p}, which failed")
    for p in ("P2", "P4"):
        if flow.nombra(err, p):
            problems.append(f"an error names {p}, which did not fail among the active ones")
    rep.escenario("One run tests every active piece", problems, output if problems else "")

    # 2 · A skipped test does not count as passing: the piece with a skipped test, next to another that passes whole
    for skipped, other in (("P1", "P2"), ("P2", "P1")):
        extra, read = flow.marcas()
        base = {active: "P1\nP2\n",
                f"{accept}/{skipped}_caso.py": flow.sembrada(f"{skipped}_pasa", "pasa")
                + "\n\n" + flow.otra(flow.sembrada(f"{skipped}_saltada", "saltada")),
                f"{accept}/{other}_caso.py": flow.sembrada(f"{other}_pasa", "pasa")}
        rc, output = flow.comprobar(base, CODE, "P9 · otra cosa", extra)
        ran = {n for n, _ in read()}
        err = flow.errores(output)
        problems = []
        if f"{skipped}_saltada" not in ran:
            problems.append(f"{skipped}'s skipped test was never loaded: the check does not fail because of it")
        if rc == 0:
            problems.append(f"the check passed with a test of {skipped} skipped")
        if not flow.nombra(err, skipped):
            problems.append(f"no error names {skipped}, the one with the skipped test")
        if flow.nombra(err, other):
            problems.append(f"an error names {other}, whose tests all pass")
        rep.escenario(f"A skipped test does not count as passing (the skipped one is {skipped}'s)", problems,
                      output if problems else "")

    # 3 · Control: with all three passing, one single run and the check green
    rc, output, problems = three(("pasa", "pasa", "pasa"))
    problems += flow.verde(rc, output)
    rep.escenario("With every test passing, one single run and the check green", problems, output if problems else "")


flow.principal("P02", scenarios)
