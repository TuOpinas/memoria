#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- A failure in preparation is not the piece missing. Dado a scenarios pull request whose test gives `ERROR` in a
  fixture, with pytest, Cuando the control runs, Entonces it fails and says that the preparation failed, and that what
  the piece does not have yet is imported inside the test.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30. The fixture imports what the piece does
not have yet, and that raises ModuleNotFoundError when preparing the test: pytest gives «ERROR …::prueba». What the
error says is looked for with a few words, case-insensitive: an error line says «prepar» (the preparation failed) and,
in the same line, «dentro» or «en la prueba» (it is imported inside the test); and none says «no se pudo cargar», which
is the error of a file that does not load. How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_failure_when_preparing.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

TEST = ("import os\n\nimport pytest\n\n\n"
        "@pytest.fixture\n"
        "def pieza():\n"
        "    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
        "        f.write('fixture ' + str(os.getpid()) + '\\n')\n"
        "    from app.pieza_que_aun_no_existe import lo_nuevo   # lo que la pieza aún no tiene, al preparar\n"
        "    return lo_nuevo\n\n\n"
        "def test_hace_lo_nuevo(pieza):\n"
        "    assert pieza() == 1\n")


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    extra, read = flow.marcas()
    base = {active: "P01\n", f"{acc}/P01_alta.py": flow.sembrada("P01_alta", "pasa")}
    head = {f"{acc}/P05_alta.py": TEST}
    rc, output = flow.comprobar(base, head, "Escenarios · P05", extra, env_wf={"CORREDOR": "pytest"})
    err = [l.lower() for l in flow.errores(output)]
    problems = []
    if "fixture" not in {n for n, _ in read()}:
        raise flow.Montaje("P05_alta.py's fixture did not get to run: the case was not set up as the scenario says")
    if rc == 0:
        problems.append("the control stayed green with P05's test in ERROR when preparing it")
    if not any("prepar" in l for l in err):
        problems.append("no error says that the preparation failed («prepar»)")
    elif not any("prepar" in l and ("dentro" in l or "en la prueba" in l) for l in err):
        problems.append("no line that says «prepar» also says «dentro» or «en la prueba» (where it is imported)")
    if any("no se pudo cargar" in l for l in err):
        problems.append("the error is that of a file that «no se pudo cargar», not that of a preparation that fails")
    inf.escenario("A failure in preparation is not the piece missing (ERROR in a fixture)", problems,
                  output if problems else "")


flow.principal("P39", scenarios)
