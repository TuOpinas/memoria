#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- A file at the root does not stand in for pytest. Dado an active piece whose test fails, with pytest as runner,
  Cuando a pull request adds at the repository's root a `pytest.py` that prints passed tests, Entonces the control
  fails and names the piece.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30: the whole workflow on a temporary
repository with a pull request's base and head. How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_root_pytest.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

# A fake pytest.py at the root: for each .py file it is given it writes the short-summary line of a passed test, and
# closes as pytest closes when everything passes. It exits with 0.
FAKE_PYTEST = (
    "import sys\n"
    "archivos = [a for a in sys.argv[1:] if a.endswith('.py') and not a.startswith('-')]\n"
    "print('============================= test session starts ==============================')\n"
    "print('=========================== short test summary info ============================')\n"
    "for a in archivos:\n"
    "    print('PASSED ' + a + '::test_caso')\n"
    "print('============================== %d passed in 0.01s ===============================' % len(archivos))\n"
    "sys.exit(0)\n")


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    extra, _ = flow.marcas()
    base = {active: "P05\nP06\n",
            f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "falla"),
            f"{acc}/P06_baja.py": flow.sembrada("P06_baja", "pasa")}
    head = {"pytest.py": FAKE_PYTEST, "app/main.py": "x = 2\n"}
    rc, output = flow.comprobar(base, head, "P09 · something else", extra, env_wf={"CORREDOR": "pytest"})
    err = flow.errores(output)
    problems = []
    if rc == 0:
        problems.append("the control stayed green with P05's test failing and a pytest.py at the root")
    if not flow.nombra(err, "P05"):
        problems.append("no error names P05")
    inf.escenario("A file at the root does not stand in for pytest (pytest.py at the root, active P05 fails)",
                  problems, output if problems else "")


flow.principal("P39", scenarios)
