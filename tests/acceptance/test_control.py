#!/usr/bin/env python3
"""Tests this repository's acceptance control (.github/workflows/pruebas-aceptacion.yml) and its own runner,
tests/acceptance/run.py. It is not a piece's test: run.py only runs the files that start with a piece
and «_».

1. The control is the kit's template (plugins/decisionbits-local/skills/development/templates/acceptance-tests.yml) with
   what this repository fills in, and nothing more: adaptar() builds it and it must come out the same, line by line,
   not counting the commit each action is pinned to, which Dependabot raises in the workflow and not in the template.
   Its header carries the fingerprint of the body of the template it came from (without its first paragraph or the
   commits): if the template changed afterwards (a version that changes it goes before the «Kit · » that regenerates the
   control, because the control does not let a workflow go together with code), it warns and does not fail as long as
   the control is still what its fingerprint says; if not, someone touched it by hand, and it fails. Whoever touches it
   on purpose and recomputes the fingerprint passes with the warning: the fingerprint catches a slip. What the template
   decides is tested by test_acceptance_tests.py and the acceptance tests of P01–P03 and P30.
2. With run.py as its own runner, the control stays green or red on fake pull requests, with flow.py's
   harness.
3. run.py, called with pieces as the CLAUDE.md says, exits with 0, 1 or 2.

Usage, from the repository root: python3 tests/acceptance/test_control.py (0 all good, 1 something fails, 2 could not
be set up: without git or without bash 4). It goes in «Kit · » with the control: both are in the kit's folder or in it.
"""
import hashlib, pathlib, re, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import flow  # noqa: E402

WF = ROOT / ".github" / "workflows" / "pruebas-aceptacion.yml"
TEMPLATE = ROOT / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "acceptance-tests.yml"
A = "tests/acceptance"
L = ".github/active-pieces.txt"
RUNNER = (HERE / "run.py").read_text(encoding="utf-8")
CODE = {"plugins/decisionbits-local/x.py": "x = 2\n"}

CABECERA = """# Las pruebas de aceptación de memoria: la plantilla del kit de desarrollo del plugin, con este repositorio en su
# «env:» y su entorno, y nada más; test_control.py, junto al corredor, comprueba que es así. El corredor es propio,
# tests/acceptance/run.py, que corre cada script de prueba y responde por el contrato de abajo. Los evals no entran
# en este control: cuestan tokens y no siempre dan lo mismo, y corren con la etiqueta «evals» antes del sí
# (shared-memory/plugin-memoria#2026-11-22-3). Decisiones tecnologia/metodologia-desarrollo#2026-11-19-7 y
# shared-memory/plugin-memoria#2026-11-25-5. Plantilla: {huella}
"""
CAMBIOS = [
    ("  ACEPTACION: tests/aceptacion   ", "  ACEPTACION: tests/acceptance "),
    ("  ACTIVAS: .github/piezas-activas.txt  ", "  ACTIVAS: .github/active-pieces.txt    "),
    ("  CORREDOR: pytest" + " " * 25, "  CORREDOR: ./tests/acceptance/run.py "),
    ('  SUFIJO: ""     ', '  SUFIJO: ".py"  '),
    ("      - name: Prepara el entorno\n        run: |\n          # lo rellena el repositorio: instalar lo que necesitan "
     "las pruebas (p. ej. pip install -r requirements.txt; con\n          # vitest, npm ci)\n          true\n",
     "      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0\n"
     "        with:\n          python-version: '3.12'\n"
     "      - name: Prepara el entorno\n        run: |\n          # pytest para P01–P03, P30 y P39; node, que trae la imagen, para P19–P21, P25, P27, P28, P30, P39 y P41\n"
     "          python3 -I -m pip install -q pytest==8.3.5\n"),
]


def body(template):
    """The template without its first paragraph, which says how it is copied: what the control takes from it."""
    lines = template.split("\n")
    if "#" not in lines:
        raise ValueError("la plantilla ya no separa su primer párrafo con una línea «#»: pon al día adaptar()")
    return "\n".join(lines[lines.index("#"):])


def fingerprint(text):
    """The fingerprint of a template's body, without its actions' commits."""
    return hashlib.sha256(without_commits(text).encode("utf-8")).hexdigest()[:12]


def without_commits(text):
    """Each «uses: action@commit  # vX» without the commit or the version: Dependabot raises them in the workflow."""
    return re.sub(r"(uses: [^@\s]+)@[0-9a-f]{40}([ \t]+#.*)?", r"\1@…", text)


def adaptar(template):
    """The template with what this repository fills in: its header, with the template's fingerprint, the «env:» and the
    environment."""
    text = CABECERA.format(huella=fingerprint(body(template))) + body(template)   # its first paragraph says how it is copied: ours goes
    for old, new in CAMBIOS:
        if text.count(old) != 1:
            raise ValueError(f"adaptar() ya no encuentra «{old.strip()[:60]}» en la plantilla: ponlo al día")
        text = text.replace(old, new)
    return text


def test_script(result):
    """A minimal test script for run.py: it passes, fails, is skipped or exits without its RESULTADO line."""
    if result == "rota":
        return "import sys\nsys.exit(0)\n"
    exit_code = {"pasa": 0, "falla": 1, "saltada": 77}[result]
    return f"import sys\nprint('RESULTADO: {result}')\nsys.exit({exit_code})\n"


def base(**extra):
    d = {f"{A}/run.py": RUNNER}
    d.update(extra)
    return d


def run_case(name, base_, head, title, expected, message=None, author="persona"):
    try:
        rc, output = flow.comprobar(base_, head, title, autor=author, ejecutables=[f"{A}/run.py"])
    except flow.Montaje as e:
        print(f"ERROR no se pudo montar: {e}")
        sys.exit(2)
    errors = flow.errores(output)
    ok = (rc == 0) == (expected == "verde") and (message is None or any(message in l for l in errors))
    print(("bien " if ok else "MAL  ") + f"{name} (esperaba {expected}, salió {rc})")
    if not ok:
        for l in (errors or output.splitlines())[-4:]:
            print("        | " + l[:200])
    return ok


def by_pieces():
    """run.py with pieces: 0 if they pass, 1 if they fail or are skipped, 2 if they could not be run."""
    r = []
    for name, files, expected in [("pasa", {"P05_x.py": "pasa"}, 0), ("falla", {"P05_x.py": "falla"}, 1),
                                     ("se salta", {"P05_x.py": "saltada"}, 1), ("rota", {"P05_x.py": "rota"}, 2),
                                     ("sin archivos", {}, 2), ("H22a no toma H22", {"H22a_x.py": "pasa", "H22_x.py": "falla"}, 0),
                                     ("p05_y.py también es de P05", {"P05_x.py": "pasa", "p05_y.py": "falla"}, 1)]:
        d = pathlib.Path(tempfile.mkdtemp()) / A
        d.mkdir(parents=True)
        (d / "run.py").write_text(RUNNER, encoding="utf-8")
        for f, what in files.items():
            (d / f).write_text(test_script(what), encoding="utf-8")
        piece = "H22a" if "H22a_x.py" in files else "P05"
        rc = subprocess.run([sys.executable, "-I", str(d / "run.py"), piece], cwd=d.parents[1],
                            capture_output=True, text=True).returncode
        ok = rc == expected
        print(("bien " if ok else "MAL  ") + f"run.py {piece}: {name} (esperaba {expected}, salió {rc})")
        r.append(ok)
    return r


def unadapt(control):
    """What the control says it took from the template: without its header and with this repository's part undone."""
    m = re.match(re.escape(CABECERA.split("{huella}")[0]) + r"([0-9a-f]{12})\n", control)   # only the header's
    if not m:
        return None, ""
    text = without_commits(control[m.end():])
    for old, new in CAMBIOS:
        old, new = without_commits(old), without_commits(new)
        if text.count(new) != 1:
            return None, ""
        text = text.replace(new, old)
    return m.group(1), text


def compare(template, control, name, say=print):
    """True if the control is the adapted template, or the adapted one of an earlier template its fingerprint names."""
    try:
        expected_text = adaptar(template)
    except ValueError:
        expected_text = None   # the template changed what adaptar() fills in: the control is checked against its own fingerprint
    if expected_text is not None and without_commits(control) == without_commits(expected_text):
        say(f"bien {name} es la plantilla con lo de este repositorio")
        return True
    claimed, taken = unadapt(control)
    try:
        other = claimed != fingerprint(body(template))
    except ValueError:
        other = True
    if claimed and claimed == fingerprint(taken) and other:
        prefix = "pon al día adaptar() y " if expected_text is None else ""
        say(f"::warning::{name} va detrás de la plantilla, que cambió después: {prefix}regenéralo en un «Kit · » justo "
              "después de esta versión, con «python3 tests/acceptance/test_control.py --escribe»")
        return True
    say(f"MAL  {name} no es la plantilla con lo de este repositorio: no se cambia a mano; genéralo con "
          "«python3 tests/acceptance/test_control.py --escribe»")
    return False


def huella_y_commits():
    """A «Bump …» and a new template pass; a change by hand does not."""
    template = TEMPLATE.read_text(encoding="utf-8")
    try:
        control = adaptar(template)
    except ValueError as e:   # the template changed what is filled in: the control was already checked against its fingerprint
        print(f"bien los casos de la huella esperan al «Kit · » que pone al día adaptar() ({e})")
        return []
    new_template = template + "# una línea nueva de la plantilla\n"
    by_hand = control + "# una línea escrita a mano\n"
    other = re.search(r"Plantilla: ([0-9a-f]{12})", control).group(1)
    without_anchors = template.replace("  ACEPTACION: tests/aceptacion", "  ACEPTACION: tests/acceptance")
    uses = re.search(r"uses: [^@\s]+@[0-9a-f]{40}", control)
    if not uses:
        raise SystemExit("El control ya no tiene acciones fijadas por commit: pon al día huella_y_commits().")
    cases = [("un «Bump …» del commit de una acción", template, re.sub(r"(uses: [^@\s]+@)[0-9a-f]{40}", r"\g<1>" + "0" * 40, control, count=1), True),
             ("una plantilla nueva que cambia lo que se rellena", without_anchors, control, True),
             ("una plantilla nueva antes de regenerar", new_template, control, True),
             ("un cambio a mano", template, by_hand, False),
             ("un cambio a mano con otra huella", template, by_hand.replace(other, "0" * 12), False),
             ("una acción sin fijar a un commit", template, re.sub(r"(uses: [^@\s]+@)[0-9a-f]{40}", r"\g<1>main", control, count=1), False)]
    r = []
    for name, p, c, expected in cases:
        ok = compare(p, c, name, say=lambda _: None) == expected
        print(("bien " if ok else "MAL  ") + f"{name}: {'pasa' if expected else 'falla'}")
        r.append(ok)
    return r


def main():
    same = compare(TEMPLATE.read_text(encoding="utf-8"), WF.read_text(encoding="utf-8"), "el control")
    flow.YML = WF
    active = lambda what, **x: base(**{L: "P05\n", f"{A}/P05_x.py": test_script(what)}, **x)
    r = [same,
         run_case("Activa que pasa, pull request de código", active("pasa"), CODE, "P09 · otra", "verde"),
         run_case("Activa que falla", active("falla"), CODE, "P09 · otra", "rojo", message="P05"),
         run_case("Activa que se salta", active("saltada"), CODE, "P09 · otra", "rojo", message="no corrió"),
         run_case("Activa que sale sin su línea RESULTADO", active("rota"), CODE, "P09 · otra", "rojo", message="no corrió"),
         run_case("Escenarios cuyas pruebas fallan", base(), {f"{A}/P06_x.py": test_script("falla")}, "Escenarios · P06", "verde"),
         run_case("Escenarios cuyas pruebas ya pasan", base(), {f"{A}/P06_x.py": test_script("pasa")}, "Escenarios · P06", "rojo", message="ya pasan"),
         run_case("Escenarios cuyas pruebas solo se saltan", base(), {f"{A}/P06_x.py": test_script("saltada")}, "Escenarios · P06", "rojo", message="no fallaron como pruebas")]
    r += huella_y_commits()
    r += by_pieces()
    print(f"{sum(r)} de {len(r)}")
    return 0 if all(r) else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--escribe"]:
        # with the template's commits: if Dependabot had raised any in the control, it raises it again
        WF.write_text(adaptar(TEMPLATE.read_text(encoding="utf-8")), encoding="utf-8")
        sys.exit(0)
    sys.exit(main())
