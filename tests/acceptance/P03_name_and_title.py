#!/usr/bin/env python3
"""P03 · «Has tests» by file name (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-22, in the plan).

- A test file must start with its piece. Given a scenarios pull request with a test file that does not start with its
  piece and «_», When the check runs, Then it fails and says how to name the file.
- A badly written title does not slip through. Given P01 has tests in the folder, When a code pull request titled
  «P01: alta» runs the check, Then it fails and says the title must start «P01 · ».

Against the workflow template (pruebas-aceptacion.yml), with pytest, the whole workflow on the pull request. How each
scenario is set up, and what it asks beyond it, is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P03_name_and_title.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

CODE = {"app/main.py": "x = 2\n"}


def scenarios(rep):
    accept, active = flow.plantilla_activas()

    # 1 · A test's file starts with its piece: «Escenarios · P1» brings a well-named file, which fails as it should,
    #     and a badly named one
    for bad in ("test_P1_extra.py", "P1extra.py", "extra_P1.py", "P2_extra.py"):
        extra, _ = flow.marcas()
        head = {f"{accept}/P1_alta.py": flow.sembrada("P1_alta", "falla"),
                f"{accept}/{bad}": flow.sembrada("extra", "falla")}
        rc, output = flow.comprobar({}, head, "Escenarios · P1", extra)
        err = flow.errores(output)
        problems = []
        if rc == 0:
            problems.append(f"the check passed with {bad}, which does not start with «P1_»")
        if not any(bad in l and "P1_" in l.replace(bad, "") for l in err):
            problems.append(f"no error names {bad} and says it must start with «P1_»")
        rep.escenario(f"A test's file starts with its piece ({bad})", problems, output if problems else "")

    # 1 bis · Control: «Escenarios · P1» with its well-named file, which fails because the piece does not exist, and
    #         the folder's conftest.py, which belongs to no piece, stays green
    extra, read = flow.marcas()
    head = {f"{accept}/P1_alta.py": flow.sembrada("P1_alta", "falla"), f"{accept}/conftest.py": "# lo que las pruebas comparten\n"}
    rc, output = flow.comprobar({}, head, "Escenarios · P1", extra)
    problems = ([] if "P1_alta" in {n for n, _ in read()} else ["P1_alta.py did not run"]) + flow.verde(rc, output)
    rep.escenario("A well-named scenarios pull request stays green", problems, output if problems else "")

    # 2 · A badly written title does not slip through: the piece has tests and the title does not start «<piece> · »
    for piece, title in (("P01", "P01: alta"), ("P07", "P07: alta"), ("P01", "P01 - alta")):
        extra, _ = flow.marcas()
        base = {f"{accept}/{piece}_alta.py": flow.sembrada(f"{piece}_alta", "falla")}
        rc, output = flow.comprobar(base, CODE, title, extra)
        err = flow.errores(output)
        problems = []
        if rc == 0:
            problems.append(f"the check passed with the title «{title}»")
        if not any(f"{piece} · " in l for l in err):
            problems.append(f"no error says the title must start «{piece} · »")
        rep.escenario(f"A badly written title does not slip through («{title}»)", problems, output if problems else "")

    # 2 bis · Control: the same badly written title, of a piece with no tests, does not fail for the title. P1 has
    #         no «P1_…» file; there are P10's and one of P01's that has «P1» in its name
    extra, _ = flow.marcas()
    base = {f"{accept}/P10_baja.py": flow.sembrada("P10_baja", "falla"),
            f"{accept}/P01_usa_P1.py": flow.sembrada("P01_usa_P1", "falla")}
    rc, output = flow.comprobar(base, CODE, "P1: algo", extra)
    rep.escenario("Such a title, of a piece with no tests, does not fail for the title", flow.verde(rc, output),
                  output if rc else "")

    # 2 ter · Control: the piece's pull request, well titled, which adds it to the list and whose tests pass
    extra, read = flow.marcas()
    base = {f"{accept}/P01_alta.py": flow.sembrada("P01_alta", "pasa")}
    head = dict(CODE)
    head[active] = "P01\n"
    rc, output = flow.comprobar(base, head, "P01 · alta", extra)
    problems = ([] if "P01_alta" in {n for n, _ in read()} else ["P01_alta.py did not run"]) + flow.verde(rc, output)
    rep.escenario("The piece's pull request, well titled, stays green", problems, output if problems else "")


flow.principal("P03", scenarios)
