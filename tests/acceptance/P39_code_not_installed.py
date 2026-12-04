#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- Code that is not installed is still found. Dado an active piece whose test imports a package at the repository's
  root that is not installed, Cuando the control runs, on Python 3.9 and on the current one, Entonces the test passes.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30. The harness runs the steps with the
python3 of the PATH: that is «the current one». For Python 3.9 the test looks for «python3.9» in the PATH, with pytest,
and puts in front of the PATH a python3 that calls it; if it does not find it, it says so in a «not checked» line and
does not count it. How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_code_not_installed.py (0 passes, 1 fails, 2 not
set up).
"""
import os, pathlib, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

# The active piece's test imports the root's package inside the test, and leaves its mark before and after
TEST = ("import os, sys\n\n\n"
        "def test_usa_el_paquete():\n"
        "    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
        "        f.write('P05_alta %d.%d\\n' % sys.version_info[:2])\n"
        "    from app import VALOR\n"
        "    assert VALOR == 41\n"
        "    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
        "        f.write('importado ' + str(os.getpid()) + '\\n')\n")


def case(inf, name, version):
    acc, active = flow.plantilla_activas()
    extra, read = flow.marcas()
    base = {active: "P05\n",
            "app/__init__.py": "VALOR = 41\n",
            f"{acc}/P05_alta.py": TEST}
    rc, output = flow.comprobar(base, {"app/main.py": "x = 2\n"}, "P09 · something else", extra, env_wf={"CORREDOR": "pytest"})
    marks = {n for n, _ in read()}
    versions = {v for n, v in read() if n == "P05_alta"}
    problems = []
    if "P05_alta" not in marks:
        problems.append("P05's test did not get to run")
    elif versions != {version}:
        problems.append(f"P05's test ran with Python {', '.join(sorted(versions))}, not with {version}")
    elif "importado" not in marks:
        problems.append("P05's test ran and could not import the root's app package")
    problems += flow.verde(rc, output)
    inf.escenario(f"Code that is not installed is still found ({name})", problems, output if problems else "")


def python39():
    """The path of a python3.9 of the PATH that has pytest, or None."""
    p = shutil.which("python3.9")
    if not p:
        return None
    r = subprocess.run([p, "-m", "pytest", "--version"], capture_output=True)
    return p if r.returncode == 0 else None


def scenarios(inf):
    current = subprocess.run(["python3", "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                             capture_output=True, text=True).stdout.strip()
    case(inf, f"current Python, {current}", current)
    p39 = python39()
    if not p39:
        print("  not checked P39 · Code that is not installed is still found (Python 3.9): there is no python3.9 with "
              "pytest in the PATH")
        return
    # a python3 that calls python3.9, in front of the PATH: the control's steps take it as the machine's python3
    d = pathlib.Path(tempfile.mkdtemp(prefix="p39-py39-"))
    try:
        (d / "python3").write_text(f"#!/usr/bin/env bash\nexec {p39!r} \"$@\"\n".replace("'", '"'), encoding="utf-8")
        (d / "python3").chmod(0o755)
        before = os.environ.get("PATH", "")
        os.environ["PATH"] = f"{d}{os.pathsep}{before}"
        flow._comprobado.discard("pytest")   # so that the harness looks at pytest again with this python3
        try:
            case(inf, "Python 3.9", "3.9")
        finally:
            os.environ["PATH"] = before
            flow._comprobado.discard("pytest")
    finally:
        shutil.rmtree(d, True)


flow.principal("P39", scenarios)
