#!/usr/bin/env python3
"""P01 · Exact piece selection (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-22, in the plan).

- Only the piece's own tests run. Given active pieces P1 and P10 with `P1_alta.py` and `P10_baja.py`, When the check
  runs P1, Then only `P1_alta.py` runs.
- A failure is named by its piece. Given P1's test failing and P10's passing, When the check runs, Then it fails and
  names P1.

Against the workflow template (pruebas-aceptacion.yml), with pytest: always the whole workflow on a code pull request.
How each scenario is set up, and what it asks beyond it, is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P01_exact_selection.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

CODE = {"app/main.py": "x = 2\n"}


def scenarios(rep):
    accept, active = flow.plantilla_activas()

    # 1 · Only P1 is active; P10 and AP1 have their test in the folder, which fails, and they do not count yet. P10's
    #     has «P1_» in its function's name: choosing by what the name contains, and not by how the file starts,
    #     would take it
    extra, read = flow.marcas()
    base = {active: "P1\n",
            f"{accept}/P1_alta.py": flow.sembrada("P1_alta", "pasa"),
            f"{accept}/P10_baja.py": flow.sembrada("P10_baja", "falla", funcion="test_P1_copia"),
            f"{accept}/AP1_otra.py": flow.sembrada("AP1_otra", "falla")}
    rc, output = flow.comprobar(base, CODE, "P9 · otra cosa", extra)
    ran = {n for n, _ in read()}
    problems = []
    if "P1_alta" not in ran:
        problems.append("P1_alta.py did not run")
    if "P10_baja" in ran:
        problems.append("P10_baja.py ran: P1's tests also took P10's")
    if "AP1_otra" in ran:
        problems.append("AP1_otra.py ran: P1's tests took those of another piece whose name contains «P1_»")
    problems += flow.verde(rc, output)
    rep.escenario("Only the piece's tests run", problems, output if problems else "")

    # 2 · The failure names its piece (and, the other way round, P10's names P10 and not P1)
    name = {"P1": "P1_alta", "P10": "P10_baja"}
    for failing, passing in (("P1", "P10"), ("P10", "P1")):
        extra, read = flow.marcas()
        base = {active: "P1\nP10\n",
                f"{accept}/{name[failing]}.py": flow.sembrada(name[failing], "falla"),
                f"{accept}/{name[passing]}.py": flow.sembrada(name[passing], "pasa")}
        rc, output = flow.comprobar(base, CODE, "P9 · otra cosa", extra)
        err = flow.errores(output)
        ran = {n for n, _ in read()}
        problems = []
        if rc == 0:
            problems.append(f"the check passed with {failing}'s test failing")
        if name[failing] not in ran:
            problems.append(f"{failing}'s test ({name[failing]}.py) never ran: the check does not fail because it fails")
        if not flow.nombra(err, failing):
            problems.append(f"no error names {failing}")
        if flow.nombra(err, passing):
            problems.append(f"an error names {passing}, whose tests pass: {[l for l in err if passing in l][:1]}")
        rep.escenario(f"The failure names its piece ({failing} fails, {passing} passes)", problems, output if problems else "")

    # 3 · Control: with both active and passing, the check stays green
    extra, read = flow.marcas()
    base = {active: "P1\nP10\n",
            f"{accept}/P1_alta.py": flow.sembrada("P1_alta", "pasa"),
            f"{accept}/P10_baja.py": flow.sembrada("P10_baja", "pasa")}
    rc, output = flow.comprobar(base, CODE, "P9 · otra cosa", extra)
    ran = {n for n, _ in read()}
    problems = [f"{n}.py did not run" for n in ("P1_alta", "P10_baja") if n not in ran] + flow.verde(rc, output)
    rep.escenario("With every test passing, the check stays green", problems, output if problems else "")


flow.principal("P01", scenarios)
