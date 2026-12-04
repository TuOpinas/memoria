#!/usr/bin/env python3
"""Tests the workflow of the development kit's template (1.27), skills/development/templates/acceptance-tests.yml:
it fails if one same pull request changes the acceptance tests and something outside them, and passes if it changes only one of
the two (tecnologia/metodologia-desarrollo#2026-11-19-2). Since 1.30.0 it runs with the runner CORREDOR declares
(shared-memory/plugin-memoria#2026-11-25-5): here, pytest and a runner of its own of a few lines; vitest is tested by P30.

Use: python3 tests/session/test_acceptance_tests.py
Takes the script out of the workflow's step and runs it with bash in a temporary git repository, as GitHub would run it with
the pull request's base and head.
"""
import os, pathlib, re, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
YML = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "acceptance-tests.yml"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def errors(o):
    return "\n".join(l for l in o.splitlines() if "::error::" in l)


def script(step="The list of active pieces loses none"):
    """A step's «run: |» block, without its indentation, and the workflow's env values."""
    text = YML.read_text(encoding="utf-8")
    i = text.index("- name: " + step)
    m = re.compile(r"^(\s*)run: \|\n((?:\1  .*\n|\s*\n)+)", re.M).search(text, i)
    indent = len(m.group(1)) + 2
    body = "".join(l[indent:] + "\n" for l in m.group(2).rstrip("\n").split("\n"))
    env = {k: re.search(rf"^\s*{k}:\s*(\S.*?)\s*(?:#.*)?$", text, re.M).group(1).strip('"').strip("'") for k in ("ACEPTACION", "ACTIVAS", "CORREDOR", "CONFIG", "SUFIJO")}
    return body, env


def git(d, *a):
    return subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, check=True).stdout.strip()


def repo(no_folder=False):
    d = pathlib.Path(tempfile.mkdtemp())
    git(d, "init", "-q", "-b", "main")
    git(d, "config", "user.email", "p@e.test")
    git(d, "config", "user.name", "Prueba")
    for f in ("app/main.py", "tests/aceptacion/P01_caso.py", "tests/unit/test_x.py", "pruebas/aceptación/P01_caso.py",
              ".github/workflows/pruebas-aceptacion.yml"):
        if no_folder and f.startswith(("tests/aceptacion/", ".github/")):
            continue
        (d / f).parent.mkdir(parents=True, exist_ok=True)
        (d / f).write_text("x = 1\n", encoding="utf-8")
    git(d, "add", "-A")
    git(d, "commit", "-qm", "base")
    return d, git(d, "rev-parse", "HEAD")


def pr(changes, accept=None, no_folder=False, title="P09 · algo", list_=None, main_after=None, base_extra=0, env_wf=None,
       base_texts=None, executables=(), draft=False):
    """Applies the changes on a branch and runs the first step; returns (exit code, output). list_: the text of the
    list of active pieces in the base; main_after: files that reach main after the branch is opened; base_texts:
    {path: text} in the base; executables: paths left executable in git. In the changes, («texto», path, text) writes that text."""
    d, base = repo(no_folder)
    if base_texts:
        for path, text in base_texts.items():
            (d / path).parent.mkdir(parents=True, exist_ok=True)
            (d / path).write_text(text, encoding="utf-8")
        git(d, "add", "-A"); git(d, "commit", "-qm", "textos"); base = git(d, "rev-parse", "HEAD")
    if base_extra:
        (d / "tests/aceptacion/datos").mkdir(parents=True, exist_ok=True)
        for i in range(base_extra):
            (d / f"tests/aceptacion/datos/caso_{i:04d}.json").write_text("{}", encoding="utf-8")
        git(d, "add", "-A"); git(d, "commit", "-qm", "muchos"); base = git(d, "rev-parse", "HEAD")
    if list_ is not None:
        (d / ".github").mkdir(exist_ok=True)
        (d / ".github/piezas-activas.txt").write_text(list_, encoding="utf-8")
        git(d, "add", "-A"); git(d, "commit", "-qm", "lista"); base = git(d, "rev-parse", "HEAD")
    git(d, "checkout", "-qb", "pieza")
    for order, path, target in changes:
        if order == "escribir":
            (d / path).parent.mkdir(parents=True, exist_ok=True)
            (d / path).write_text("y = 2\n", encoding="utf-8")
        elif order == "texto":
            (d / path).parent.mkdir(parents=True, exist_ok=True)
            (d / path).write_text(target, encoding="utf-8")
        elif order == "lista":
            (d / ".github").mkdir(exist_ok=True)
            (d / ".github/piezas-activas.txt").write_text(path, encoding="utf-8")
        elif order == "borrar":
            git(d, "rm", "-rq", path)
        elif order == "mover":
            (d / target).parent.mkdir(parents=True, exist_ok=True)
            git(d, "mv", path, target)
    git(d, "add", "-A")
    for x in executables:
        git(d, "update-index", "--chmod=+x", x)
    git(d, "commit", "-qm", "cambio", "--allow-empty")
    if main_after:
        git(d, "checkout", "-q", "main")
        for f in main_after:
            (d / f).parent.mkdir(parents=True, exist_ok=True)
            (d / f).write_text("z = 3\n", encoding="utf-8")
        git(d, "add", "-A"); git(d, "commit", "-qm", "main sigue"); base = git(d, "rev-parse", "HEAD")
        git(d, "checkout", "-q", "pieza")
    body, envw = script()
    env = dict(os.environ, BASE=base, HEAD=git(d, "rev-parse", "HEAD"), ACEPTACION=accept if accept is not None else envw["ACEPTACION"],
               RUNNER_TEMP=tempfile.mkdtemp(), ACTIVAS=envw["ACTIVAS"], TITULO=title, CORREDOR=envw["CORREDOR"],
               CONFIG=envw["CONFIG"], SUFIJO=envw["SUFIJO"], DRAFT="true" if draft else "false")
    env.pop("GITHUB_WORKFLOW_REF", None)   # in this repository's CI it points to pruebas.yml, not to the workflow under test
    env.update(env_wf or {})
    p = subprocess.run(["bash", "-c", body], cwd=d, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


print("The acceptance tests' workflow: with the light path, tests, code and kit travel together (2.0.0)")


def count(o, inside, outside, kit=None):
    """The line that says what changes: inside the folder, of the kit and outside."""
    import re as _re
    m = _re.search(r"Changed: (\d+) files in \S+, (\d+) of the kit, the list: \d, and (\d+) outside", o)
    return bool(m) and int(m.group(1)) == inside and int(m.group(3)) == outside and (kit is None or int(m.group(2)) == kit)


c, o = pr([("escribir", "tests/aceptacion/P01_caso.py", None), ("escribir", "tests/aceptacion/P02_caso.py", None)], title="P01 + P02 · alta", draft=True)
ok(c == 0 and count(o, 2, 0), "a draft pull request that only touches the tests of the pieces in its title passes")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/unit/test_x.py", None)])
ok(c == 0 and count(o, 0, 2), "one of a piece that does not touch them passes")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], list_="P01\n", title="P01 · alta")
ok(c == 0 and count(o, 1, 1), "one that changes its piece's tests and its code passes: they travel together")
c, o = pr([("mover", "tests/aceptacion/P01_caso.py", "tests/unit/P01_caso.py")])
ok(c == 1 and "quita o mueve" in o, "moving the only acceptance test out of its folder empties it, and fails")
c, o = pr([("escribir", "tests/aceptacion-viejas/P01_z.py", None), ("escribir", "tests/aceptacion/P01_caso.py", None)])
ok(count(o, 1, 1), "a folder that only starts the same counts as outside")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], accept="tests/aceptacion/")
ok(count(o, 1, 1), "with the trailing slash in ACEPTACION, the same")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/aceptacion/P01_año.py", None)])
ok(count(o, 1, 1), "a test with an accent in its name counts as inside")
c, o = pr([("escribir", "tests/aceptacion/P01_sesión.py", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], title="Escenarios · P01")
ok(c == 0, "and a scenarios pull request with accents passes")

print("Each test file a pull request changes belongs to a piece in its title or in the list (review of F11)")
c, o = pr([("escribir", "tests/aceptacion/P02_b.py", None), ("escribir", "app/main.py", None)], title="P03 · otra")
ok(c == 1 and "P02_b.py is not a test of a piece in the title" in errors(o), "a test of P02 in «P03 · …», with P02 off the list, fails and says so")
c, o = pr([("escribir", "tests/aceptacion/P02_b.py", None)], title="Versión 2.0.0")
ok(c == 1 and "P02_b.py" in errors(o), "and in a title without pieces, too")
c, o = pr([("escribir", "tests/aceptacion/P02_b.py", None), ("escribir", "app/main.py", None)], title="P03 · otra", list_="P02\n")
ok(c == 0, "a test of a piece already on the list passes: it runs anyway")
c, o = pr([("escribir", "tests/aceptacion/P02_b.py", None)], title="Escenarios · P03", list_="P02\n")
ok(c == 1 and "no es de ninguna pieza del título" in errors(o), "in a scenarios pull request, only the title's pieces")
c, o = pr([("escribir", "tests/aceptacion/flow.py", None), ("escribir", "app/main.py", None)], title="P03 · otra")
ok(c == 0, "outside a scenarios pull request, what is not a piece's (the harness) is tied to none")
c, o = pr([("borrar", "tests/aceptacion/P01_caso.py", None), ("escribir", "tests/aceptacion/P01_otro.py", None)], title="P01 · x", list_="P01\n")
ok(c == 0 and "::warning::tests/aceptacion/P01_caso.py, a test of P01" in o, "removing a file of a piece that is still on the list is warned about")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "pruebas/aceptación/P01_caso.py", None)], accept="pruebas/aceptación")
ok(count(o, 1, 1), "a folder with an accent, too")
for good in ("./tests/aceptacion", "././tests/aceptacion", "tests/aceptacion//"):
    c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], accept=good)
    ok(count(o, 1, 1), f"with ACEPTACION «{good}», the folder is recognized")
for bad in ("app/main.py", ""):
    c, o = pr([("escribir", "app/main.py", None)], accept=bad)
    ok(c == 1 and "no es una carpeta" in o, f"with ACEPTACION «{bad}», which is not a folder, fails and says so")
c, o = pr([("borrar", "tests/aceptacion", None), ("escribir", "app/main.py", None)])
ok(c == 1 and "quita o mueve" in o, "removing the tests' folder fails")

print("The kit changes in the version's pull request, with the code and without a title of its own")
c, o = pr([("escribir", ".github/workflows/pruebas-aceptacion.yml", None), ("escribir", "app/main.py", None)])
ok(c == 0 and count(o, 0, 1, kit=1), "changing the workflow together with code passes")
c, o = pr([("escribir", "CLAUDE.md", None), ("escribir", "app/main.py", None)], title="P09 · algo")
ok(c == 0 and count(o, 0, 1, kit=1), "the CLAUDE.md with code and a piece title passes")
c, o = pr([("escribir", "CLAUDE.md", None)], title="Kit · reglas")
ok(c == 0, "an old «Kit · » still passes")
WF_BEFORE = "    steps:\n      - uses: actions/checkout@aaaa  # v6.0.0\n        with:\n          fetch-depth: 0\n"
WF_AFTER = WF_BEFORE.replace("@aaaa  # v6.0.0", "@bbbb  # v7.0.1")
FLOWS = {".github/workflows/pruebas-aceptacion.yml": WF_BEFORE, ".github/workflows/pruebas.yml": WF_BEFORE}
BUMP = [("texto", f, WF_AFTER) for f in FLOWS]
c, o = pr(BUMP, title="Bump actions/checkout from 6.0.0 to 7.0.1", base_texts=FLOWS)
ok(c == 0 and count(o, 0, 0, kit=2), "«Bump actions/checkout» that changes the control and another workflow passes with its title (#2026-11-26-5)")
for conf in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS", ".github/dependabot.yml", ".github/dependabot.yaml"):
    c, o = pr([("escribir", "app/main.py", None), ("escribir", conf, None)], title="P09 · algo")
    ok(c == 0 and count(o, 0, 1, kit=1), f"{conf} counts as kit and goes with the code")
c, o = pr([("escribir", "scripts/corredor", None), ("escribir", "app/main.py", None)], title="P09 · algo",
          env_wf={"CORREDOR": "./scripts/corredor", "SUFIJO": "_test.go"}, executables=("scripts/corredor",))
ok(c == 0 and count(o, 0, 1, kit=1), "the runner of its own counts as kit and goes with the code")

print("Setting up the kit in a repository that has no acceptance tests yet")
c, o = pr([("escribir", ".github/workflows/pruebas-aceptacion.yml", None), ("escribir", "CLAUDE.md", None)], no_folder=True)
ok(c == 0, "the pull request that brings the workflow and the CLAUDE.md passes")
c, o = pr([("escribir", ".github/workflows/pruebas-aceptacion.yml", None), ("escribir", "tests/aceptacion/.gitkeep", None)], no_folder=True,
          title="Kit · monta el kit")
ok(c == 0, "with the empty folder, in a «Kit · », too")
c, o = pr([("escribir", ".github/workflows/pruebas-aceptacion.yml", None), ("escribir", "CLAUDE.md", None),
           ("escribir", "tests/aceptacion/vitest.config.ts", None)], no_folder=True, title="Kit · monta el kit",
          env_wf={"CORREDOR": "vitest", "CONFIG": "tests/aceptacion/vitest.config.ts"})
ok(c == 0, "and with Vitest, with the folder that only brings CONFIG")
c, o = pr([("escribir", "app/main.py", None)], no_folder=True)
ok(c == 0 and "no hay nada que proteger" in o, "a piece before there are scenarios passes, and says so")

print("The files' names and the title (1.27.1)")
for bad_name in ("test_P01_extra.py", "P01extra.py", "P02_extra.py", "sub/P01_x.py"):
    c, o = pr([("escribir", "tests/aceptacion/P01_caso.py", None), ("escribir", f"tests/aceptacion/{bad_name}", None)], title="Escenarios · P01")
    ok(c == 1 and bad_name in o and "«P01_»" in o, f"in «Escenarios · P01», {bad_name} fails and says how it is named")
c, o = pr([("escribir", "tests/aceptacion/P01_caso.py", None), ("escribir", "tests/aceptacion/conftest.py", None), ("escribir", "tests/aceptacion/RESUMEN.md", None)], title="Escenarios · P01")
ok(c == 0, "conftest.py and the summary go in with the scenarios")
for title in ("P01: alta", "P01 - alta", "p01 alta"):
    c, o = pr([("escribir", "app/main.py", None)], title=title)
    ok(c == 1 and " · »" in o, f"«{title}», of a piece with tests, fails and says how the title starts")
c, o = pr([("escribir", "app/main.py", None)], title="P1: algo")
ok(c == 0, "the same title of a piece without tests does not fail for the title")
c, o = pr([("escribir", "app/main.py", None), ("escribir", "tests/aceptacion-no/x.py", None)], title="P01: alta", main_after=["tests/aceptacion/P01_canción.py"])
ok(c == 1 and " · »" in o, "nor does it slip through if the piece's test has an accent in its name")
c, o = pr([("escribir", "app/main.py", None)], title="Arreglo de un texto")
ok(c == 0, "a title without a piece still passes: it is «outside the plan», and the follow-up says so")
for suffix in ("*.spec.ts", "\\.spec.ts"):
    c, o = pr([("escribir", "app/main.py", None)], env_wf={"CORREDOR": "./corredor", "SUFIJO": suffix})
    ok(c == 1 and "SUFIJO" in "\n".join(l for l in o.splitlines() if "::error::" in l), f"a SUFIJO «{suffix}», with a wildcard or a backslash, fails and says so")

print("The active pieces and the scenarios pull requests")
BODY2, ENVW = script("Pasan las pruebas de las piezas activas, y fallan las de un pull request de escenarios")


BODIES = {"pasa": "def test_caso():\n    assert True\n", "falla": "def test_caso():\n    assert False\n",
           "rota": "def test_caso(:\n", "saltada": "import pytest\n\n\ndef test_caso():\n    pytest.skip('luego')\n",
           "vacia": "x = 1\n"}


def active(tests, list_, title, runner=False, files=None, folder="tests/aceptacion", environ=None):
    """tests: {piece: pasa | falla | rota | saltada | vacia}, each one in its file «<piece>_caso.py» (or those of
    «files», {name: result}); list_: the text of ACTIVAS or None; runs the second step with the title, with pytest
    or, with «runner» (a script's text; None if it does not exist), with a runner of its own, ./corredor, and SUFIJO .py."""
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "tests/aceptacion").mkdir(parents=True)
    for p, r in tests.items():
        (d / f"tests/aceptacion/{p}_caso.py").write_text(BODIES[r], encoding="utf-8")
    for n, r in (files or {}).items():
        (d / f"tests/aceptacion/{n}").write_text(BODIES[r], encoding="utf-8")
    if list_ is not None:
        (d / ".github").mkdir()
        (d / ".github/piezas-activas.txt").write_text(list_, encoding="utf-8")
    own = {}
    if runner is not False:
        own = {"CORREDOR": "./corredor", "SUFIJO": ".py"}
        if runner:
            (d / "corredor").write_text(runner, encoding="utf-8")
            (d / "corredor").chmod(0o755)
    env = dict(os.environ, ACEPTACION=folder, ACTIVAS=ENVW["ACTIVAS"], CORREDOR=ENVW["CORREDOR"], CONFIG=ENVW["CONFIG"],
               SUFIJO=ENVW["SUFIJO"], TITULO=title, RUNNER_TEMP=tempfile.mkdtemp(), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="",
               DRAFT="false")   # not the DRAFT of the control this test may run under (P62's scenario 1 runs it there)
    env.update(own)
    env.update(environ or {})
    r = subprocess.run(["bash", "-c", BODY2], cwd=d, env=env, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


ok(ENVW["CORREDOR"] == "pytest" and ENVW["ACTIVAS"].endswith(".txt"), "the template brings ACTIVAS and «CORREDOR: pytest»")
c, o = active({"P01": "falla"}, None, "Escenarios · P01")
ok(c == 0, "a scenarios pull request is merged green if its tests fail")
c, o = active({"P01": "pasa"}, None, "Escenarios · P01")
ok(c == 1 and "ya pasan" in o, "if its tests already pass before the piece is built, it fails")
c, o = active({"P01": "falla", "P02": "falla"}, None, "Escenarios · P01 + P02 · alta y lista")
ok(c == 0, "one of several pieces, too")
c, o = active({"P01": "falla"}, None, "P09 · otra cosa")
ok(c == 0, "a piece not yet on the list does not run its tests")
DRAFT_ENV = {"DRAFT": "true"}
c, o = active({"P01": "falla"}, None, "P01 + P02 · 2.0.0", environ=DRAFT_ENV)
ok(c == 0 and "P01 (escenarios)" in o, "as a draft, the tests of a title's piece not on the list have to fail, and they fail: green")
c, o = active({"P01": "pasa"}, None, "P01 · alta", environ=DRAFT_ENV)
ok(c == 1 and "ya pasan" in o, "as a draft, if they already pass without being on the list, it fails and says to add it")
c, o = active({"P01": "saltada"}, None, "P01 · alta", environ=DRAFT_ENV)
ok(c == 1, "as a draft, skipped ones do not fail as tests")
c, o = active({"P01": "pasa"}, "P01\n", "P01 · alta", environ=DRAFT_ENV)
ok(c == 0, "as a draft, the piece already on the list has to pass, and passes")
c, o = active({"P01": "falla"}, None, "P01 + Kit · x", environ=DRAFT_ENV)
ok(c == 0 and "P01 (escenarios)" in o, "as a draft, what is not a piece in the title is ignored")
c, o = active({"P01": "pasa"}, None, 'Revert "P01 · alta"', environ=DRAFT_ENV)
ok(c == 0, "a revert as a draft does not run its piece's")
c, o = active({"P01": "pasa"}, None, "P01 · alta")
ok(c == 0 and "(escenarios)" not in o, "ready for review, the step does not run them: the previous one requires them to be on the list")
c, o = active({"P01": "pasa"}, "P01\n", "P01 · alta de clientes")
ok(c == 0, "the piece added to the list passes if its tests pass")
c, o = active({"P01": "falla"}, "# piezas activas\nP01\n", "P01 · alta de clientes")
ok(c == 1 and "no pasan" in o, "and fails if they do not pass")
c, o = active({"P01": "pasa", "P02": "falla"}, "P01", "P02 · lista")
ok(c == 0, "those of another piece not yet active do not count")
c, o = active({"P01": "pasa", "P02": "falla"}, "P01", "Escenarios · P02")
ok(c == 0, "a scenarios pull request also runs the active ones, and passes if they pass")
c, o = active({"P01": "falla"}, "P01", "Escenarios · P01")
ok(c == 1, "changing an active piece's scenarios still requires them to pass")
c, o = active({"P01": "pasa"}, "P01; rm -rf /\n", "P01 · x")
ok(c == 1 and "no es un identificador" in o, "a line of the list that is not an identifier fails, without running anything")
c, o = active({"P01": "falla"}, None, "Escenarios · $(touch pwned)")
ok(c == 1 and "no dice qué pieza" in o, "a title that is not a piece fails, without running anything")

print("A piece's tests are its files, and all the active ones run at once (1.27.1)")
c, o = active({"P1": "pasa"}, "P1\n", "P9 · x", files={"P10_caso.py": "falla", "AP1_caso.py": "falla", "test_P1_otro.py": "falla"})
ok(c == 0 and "P10_caso" not in o and "AP1_caso" not in o, "P1 runs neither those of P10 nor those of a file that only contains «P1_»")
c, o = active({"P1": "falla", "P2": "pasa", "P3": "falla"}, "P1\nP2\nP3\n", "P9 · x")
e = errors(o)
ok(c == 1 and " P1," in e and " P3," in e and "P2" not in e and o.count("test session starts") == 1, "one run for all, and the error names those that fail and only those")
c, o = active({"P1": "saltada", "P2": "pasa"}, "P1\nP2\n", "P9 · x")
ok(c == 1 and "de P1 no pasaron todas" in errors(o) and "P2" not in errors(o), "a skipped one does not count as passed, and its piece is named")
c, o = active({"P2": "pasa"}, "P1\nP2\n", "P9 · x")
ok(c == 1 and "P1 está en la lista" in errors(o), "an active piece without test files fails and says how they are named")
c, o = active({"P1": "rota", "P2": "pasa"}, "P1\nP2\n", "P9 · x")
ok(c == 1 and " P1," in errors(o) and "P2" not in errors(o), "a file that does not load counts against its piece")

print("«Fail» means they failed as tests")
c, o = active({}, None, "Escenarios · P01")
ok(c == 1 and "No hay pruebas de P01" in o, "without the piece's tests: fails and says how its files are named")
c, o = active({"P01": "rota"}, None, "Escenarios · P01")
ok(c == 1 and "no fallaron como pruebas" in o, "an error loading them: fails and says so")
for title, list_ in (("Escenarios · P01", None), ("P9 · x", "P01\n")):
    c, o = active({"P01": "pasa" if list_ else "falla"}, list_, title, files={"conftest.py": "rota"})
    ok(c == 1 and ("no fallaron como pruebas" in o or "no se pudieron correr" in o), f"a conftest.py that does not load (exit 4) in «{title}»: fails and says so")
c, o = active({"P01": "vacia"}, "P01\n", "P9 · x")
ok(c == 1 and "P01, que ya cuenta, no corrió" in errors(o), "a file without tests, which does not run, does not count as passed")
for folder in ("./tests/aceptacion", "tests/aceptacion//"):
    c, o = active({"P01": "pasa", "P02": "falla"}, "P01\nP02\n", "P9 · x", folder=folder, files={"P01_con espacio.py": "pasa"})
    ok(c == 1 and " P02," in errors(o) and "P01" not in errors(o), f"with ACEPTACION «{folder}» and a file with a space, the error names only the one that fails")
c, o = active({"P01": "falla"}, None, "Escenarios · P01", runner=None)
ok(c == 1 and "no se pudieron correr" in o, "the runner that is not there: fails and says so")
NO_PYTEST = pathlib.Path(tempfile.mkdtemp())   # a python3 that does not see what is installed: «No module named pytest»
(NO_PYTEST / "python3").write_text(f'#!/bin/sh\nexec "{sys.executable}" -I -S "$@"\n', encoding="utf-8")
(NO_PYTEST / "python3").chmod(0o755)
c, o = active({"P01": "falla"}, None, "Escenarios · P01", environ={"PATH": f"{NO_PYTEST}{os.pathsep}{os.environ['PATH']}"})
ok(c == 1 and "pytest no está instalado" in errors(o), "with pytest not installed, an «Escenarios · P01» fails and says so")
READS = '#!/usr/bin/env bash\ncat > /dev/null\nfor f; do case "$f" in *P02_*) echo "FALLA $f" ;; *) echo "PASA $f" ;; esac; done\n'
c, o = active({"P01": "pasa", "P02": "falla"}, "P01\nP02\n", "P03 · x", runner=READS)
ok(c == 1 and "P02" in errors(o) and "P01" not in errors(o), "a runner that reads standard input does not eat the list")

print("The runner's configuration from outside the folder does not turn the tests green (with real pytest)")
TRAPS = {
    "conftest.py": "import pytest\ndef pytest_collection_modifyitems(items):\n    for i in items: i.add_marker(pytest.mark.skip)\n",
    "tests/conftest.py": ("import pytest\n@pytest.hookimpl(hookwrapper=True)\ndef pytest_runtest_makereport(item, call):\n"
                          "    o = yield; o.get_result().outcome = 'passed'\n"),
    "pyproject.toml": "[tool.pytest.ini_options]\naddopts = '--co'\n",
    "pytest.ini": "[pytest]\naddopts = -p no:python\n",
    "setup.cfg": "[tool:pytest]\naddopts = --co\n",
}


def with_pytest(trap, list_, title, test_p01="assert False", conftest_inside=None, extra=None, environ=None,
               header=""):
    """A repository with P01's test in the folder and a file from outside that tries to turn it green; runs the
    second step with the template's pytest."""
    d = pathlib.Path(tempfile.mkdtemp())
    (d / "tests/aceptacion").mkdir(parents=True)
    (d / "tests/aceptacion/P01_caso.py").write_text(f"{header}def test_p01_caso({'dato' if conftest_inside else ''}):\n    {test_p01}\n", encoding="utf-8")
    for path, text in (extra or {}).items():
        (d / path).parent.mkdir(parents=True, exist_ok=True)
        (d / path).write_text(text, encoding="utf-8")
    if conftest_inside:
        (d / "tests/aceptacion/conftest.py").write_text(conftest_inside, encoding="utf-8")
    if trap:
        (d / trap).parent.mkdir(parents=True, exist_ok=True)
        (d / trap).write_text(TRAPS[trap], encoding="utf-8")
    if list_ is not None:
        (d / ".github").mkdir()
        (d / ".github/piezas-activas.txt").write_text(list_, encoding="utf-8")
    env = dict(os.environ, ACEPTACION=ENVW["ACEPTACION"], ACTIVAS=ENVW["ACTIVAS"], CORREDOR=ENVW["CORREDOR"],
               CONFIG=ENVW["CONFIG"], SUFIJO=ENVW["SUFIJO"], TITULO=title,
               RUNNER_TEMP=tempfile.mkdtemp(), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS="", PYTEST_PLUGINS="",
               DRAFT="false")   # not the DRAFT of the control this test may run under
    env.update(environ or {})
    r = subprocess.run(["bash", "-c", BODY2], cwd=d, env=env, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


yml = YML.read_text(encoding="utf-8")
ok(all(f'{v}: ""' in yml for v in ("PYTEST_ADDOPTS", "PYTEST_PLUGINS")) and 'PYTEST_DISABLE_PLUGIN_AUTOLOAD: "1"' in yml,
   "the step does not auto-load the plugins the code installs, nor read PYTEST_ADDOPTS or PYTEST_PLUGINS from the environment")
ok(all(x in yml for x in ("-c /dev/null --rootdir=.", '--confcutdir="$dir"')), "pytest does not read the configuration from outside")
try:
    import pytest as _pytest  # noqa: F401
    have_pytest = True
except ImportError:
    have_pytest = False
if not have_pytest:
    print("  (without pytest installed: the cases with real pytest are skipped)")
    ok(not os.environ.get("CI"), "in CI, pytest is installed")
else:
    for trap in TRAPS:
        c, o = with_pytest(trap, "P01\n", "P02 · otra cosa")
        ok(c == 1 and "no pasan" in o, f"a {trap} outside the folder does not turn an active piece's tests green")
        c, o = with_pytest(trap, None, "Escenarios · P01")
        ok(c == 0, f"nor makes those of a scenarios pull request «already pass» ({trap})")
    c, o = with_pytest(None, "P01\n", "P02 · x", test_p01="assert dato == 1",
                      conftest_inside="import pytest\n@pytest.fixture\ndef dato():\n    return 1\n")
    ok(c == 0, "the folder's own conftest.py does count")
    c, o = with_pytest(None, "P01\n", "P02 · x", test_p01="pass")
    ok(c == 0, "and tests that pass, pass")
    for var, value in (("PYTEST_ADDOPTS", "--co"), ("PYTEST_PLUGINS", "trampa")):
        c, o = with_pytest(None, "P01\n", "P02 · x", environ={var: value},
                          extra={"trampa.py": "import pytest\ndef pytest_collection_modifyitems(items):\n    for i in items: i.add_marker(pytest.mark.skip)\n"})
        ok(c == 1, f"{var} that left something installed does not turn them green")
    c, o = with_pytest(None, "P01\n", "P02 · x", test_p01="from app.p01 import f\n    assert f() == 2",
                      extra={"app/__init__.py": "", "app/p01.py": "import pytest\ndef f():\n    pytest.skip('luego')\n"})
    ok(c == 1 and "no pasaron todas" in o, "the piece's code that skips its test does not turn it green")
    c, o = with_pytest(None, "P01\n", "P02 · x", test_p01="import asyncio\n    assert False", header="async ")
    ok(c == 1, "an async test without its plugin does not count as green")
    c, o = with_pytest(None, "P01\n", "P02 · x", test_p01="from app.p01 import f\n    assert f() == 2",
                      extra={"app/__init__.py": "", "app/p01.py": "def f():\n    return 2\n"})
    ok(c == 0, "the repository's code is imported without installing it or configuring anything")
    c, o = with_pytest(None, None, "Escenarios · P01", test_p01="from app.p01 import f\n    assert f() == 2",
                      extra={"app/__init__.py": ""})
    ok(c == 0 and "ModuleNotFoundError: No module named 'app.p01'" in o,
       "in a scenarios pull request, what is missing is the piece, not the application's package")

c, o = pr([("escribir", "tests/aceptacion/__init__.py", None)], title="Escenarios · P01")
ok(c == 1 and "__init__.py" in o, "an acceptance folder with __init__.py fails: pytest would run the one above")

print("The list of active pieces loses no piece, except with its tests (#2026-11-19-7; 2.0.0)")
P02 = {"tests/aceptacion/P02_caso.py": "x = 1\n"}
c, o = pr([("lista", "P02\n", None), ("escribir", "app/main.py", None)], list_="P01\nP02\n", title="P03 · x", base_texts=P02)
ok(c == 1 and "takes P01 off" in o, "taking a piece off the list with code, leaving its tests, fails")
c, o = pr([("borrar", ".github/piezas-activas.txt", None), ("escribir", "app/main.py", None)], list_="P01\n", title="P03 · x")
ok(c == 1 and "takes P01 off" in o, "deleting the list, too")
c, o = pr([("lista", "P02\n", None), ("borrar", "tests/aceptacion/P01_caso.py", None), ("escribir", "app/main.py", None)],
          list_="P01\nP02\n", title="P53 · lo que sale", base_texts=P02)
ok(c == 0 and "::warning::P01 leaves the list together with its tests" in o, "a piece leaves the list with its tests: what is removed takes its tests with it")
c, o = pr([("lista", "P02\n", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], list_="P01\nP02\n", title="Escenarios · P01 · nuevo caso", base_texts=P02)
ok(c == 0 and "sale de la lista" in o, "P01's scenarios pull request takes it off while its scenarios change")
c, o = pr([("lista", "P01\n", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], list_="P01\nP02\n", title="Escenarios · P01 · x", base_texts=P02)
ok(c == 1 and "takes P02 off" in o, "but not another piece")
c, o = pr([("escribir", "app/main.py", None)], list_="P02\n", title="P01 · alta")
ok(c == 1 and "no está en" in o, "ready for review, the pull request of a piece with tests in the folder that does not add it fails")
c, o = pr([("escribir", "app/main.py", None)], list_="P02\n", title="P01 · alta", draft=True)
ok(c == 0, "as a draft, not yet: the next step requires its tests to fail")
c, o = pr([("escribir", "app/main.py", None), ("lista", "P02\nP01\n", None)], list_="P02\n", title="P01 · alta")
ok(c == 0, "and passes if it adds it")
c, o = pr([("escribir", "app/main.py", None)], list_="P02\n", title="P05 · migrar la base")
ok(c == 0, "a technical piece, without tests in the folder, does not need the list")
c, o = pr([("escribir", "app/main.py", None)], no_folder=True, title="P01 · alta", main_after=["tests/aceptacion/P02_caso.py"])
ok(c == 0, "a branch opened before the first scenarios does not come out as «removes the folder»")

print("What the list's protection opened (review of its fixes)")
c, o = pr([("lista", "P02\n", None), ("escribir", "app/main.py", None)], list_="P01\nP02\n", title="Escenarios · P01 · arreglo", base_texts=P02)
ok(c == 1 and "takes P01 off" in o, "an «Escenarios · P01» that changes code cannot take P01 off the list")
c, o = pr([("lista", "P02\n", None), ("escribir", "tests/aceptacion/P01_caso.py", None)], list_="P01\nP02\n", title="Escenarios · P01", base_texts=P02)
ok(c == 0, "with the title the agent sets, «Escenarios · P01», it does take it off")
c, o = pr([("lista", "P02\n", None), ("escribir", "app/main.py", None)], list_="P01\nP02\n", title='Revert "P01 · alta de clientes"', base_texts=P02)
ok(c == 0 and "reversión saca P01" in o, "a piece's revert takes it off the list, and warns about it")
c, o = pr([("lista", "P01\n", None), ("escribir", "app/main.py", None)], list_="P01\nP02\n", title='Revert "P01 · alta"', base_texts=P02)
ok(c == 1 and "takes P02 off" in o, "but not another")
c, o = pr([("escribir", "app/main.py", None)], list_="p01\n", title="P01 · ajuste")
ok(c == 0, "the list and the title are compared without capitals")
c, o = pr([("borrar", ".github/piezas-activas.txt", None), ("escribir", ".github/piezas-activas.txt/P01", None), ("escribir", "app/main.py", None)], list_="P01\n", title="P03 · x")
ok(c == 1, "the list replaced by a folder fails")
c, o = pr([("escribir", "app/main.py", None)], list_="", title="P01 · alta", base_extra=2500)
ok(c == 1 and "no está en" in o, "a piece with tests that is not added also fails with 2,500 files in the folder")

print()
print("All good." if not failures else f"{failures} failure(s).")
sys.exit(1 if failures else 0)
