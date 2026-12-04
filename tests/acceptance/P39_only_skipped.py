#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- Scenarios that only skip are not green. Dado a scenarios pull request where one file fails and another file of the
  same piece only skips or expects a failure, Cuando the control runs with pytest, with Vitest or with a runner of its
  own, Entonces it fails and says that not every test ran.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30: with pytest, with a fake Vitest (a node
script in node_modules/.bin/vitest that writes a report shaped as Vitest's) and with a project's own runner of a few
lines. «Says that not every test ran» is looked for in the error lines with a few words: «salta», «sin correr» or
«corrieron», case-insensitive, and no line says «no se pudo cargar», which is the error of a file that does not load,
not that of one that is skipped. With the project's own runner only red is required: the runner gives NO_CORRIO for the
skipped file and the control cannot tell it from one that did not run. How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_only_skipped.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

TITLE = "Escenarios · P05"
WORDS = ("salta", "sin correr", "corrieron")
DOES_NOT_LOAD = "no se pudo cargar"
OWN_RUNNER = "scripts/corredor-aceptacion"
SUFFIX = "_test.go"

# what P05's second file does with pytest: it only skips or expects a failure
SKIPS = {
    "pytest.skip": ("import pytest\n\n\ndef test_por_hacer():\n    pytest.skip('por hacer')\n"),
    "pytest.importorskip": ("import pytest\n\npytest.importorskip('modulo_que_no_esta_p39')\n\n\n"
                            "def test_con_el_modulo():\n    assert False\n"),
    "xfail": ("import pytest\n\n\n@pytest.mark.xfail(reason='la pieza aún no existe')\n"
              "def test_esperada():\n    assert False\n"),
}


def fake_vitest(states):
    """A fake node_modules/.bin/vitest. states: {relative path: "passed" | "failed" | "skipped"}. It takes the files it
    is asked for (the arguments that are not options filter by path; with none, all) and writes in --outputFile.json a
    report shaped as Vitest's: a «skipped» file carries only one «skipped» test."""
    return ("#!/usr/bin/env node\n"
            "const fs = require('fs'), path = require('path');\n"
            f"const STATES = {json.dumps(states)};\n"
            "const args = process.argv.slice(2); let output = null; const filters = [];\n"
            "for (let i = 0; i < args.length; i++) {\n"
            "  const a = args[i];\n"
            "  if (a.startsWith('--outputFile.json=')) output = a.slice('--outputFile.json='.length);\n"
            "  else if (a === '--outputFile.json') output = args[++i];\n"
            "  else if (['--config', '-c', '--reporter', '--root', '-r', '--dir'].includes(a)) i++;\n"
            "  else if (a.startsWith('-')) {}\n"
            "  else if (a === 'run' && filters.length === 0 && i === 0) {}\n"
            "  else filters.push(a.replace(/^\\.\\//, ''));\n"
            "}\n"
            "if (!output) { console.error('fake vitest: --outputFile.json is missing'); process.exit(2); }\n"
            "const taken = Object.keys(STATES).filter(r => !filters.length || filters.some(f => r.includes(f) || "
            "path.resolve(r).includes(f)));\n"
            "const results = []; let failing = false;\n"
            "for (const r of taken) {\n"
            "  const e = STATES[r]; if (e === 'failed') failing = true;\n"
            "  results.push({name: path.resolve(r), status: e, assertionResults: [{status: e, fullName: r + ' case'}]});\n"
            "}\n"
            "fs.writeFileSync(output, JSON.stringify({testResults: results}));\n"
            "process.exit(failing ? 1 : 0);\n")


def fake_runner(states):
    """A project's own runner of a few lines. states: {file name without SUFFIX: "PASA" | "FALLA" | "NO_CORRIO"}.
    It writes one line per file it receives and exits with 0."""
    cases = "".join(f"    {n}) echo \"{e} $f\" ;;\n" for n, e in states.items())
    return ("#!/usr/bin/env bash\n"
            "for f in \"$@\"; do\n"
            f"  n=$(basename \"$f\"); n=${{n%\"{SUFFIX}\"}}\n"
            "  case \"$n\" in\n" + cases +
            "    *) echo \"FALLA $f\" ;;\n"
            "  esac\n"
            "done\n"
            "exit 0\n")


def judge(inf, title, rc, output, only_red=False):
    err = [l.lower() for l in flow.errores(output)]
    problems = []
    if rc == 0:
        problems.append("the control stayed green with a P05 file that only skips or expects a failure")
    if not only_red:
        if not any(any(c in l for c in WORDS) for l in err):
            problems.append("no error says that not every test ran («" + "», «".join(WORDS) + "»)")
        if any(DOES_NOT_LOAD in l for l in err):
            problems.append(f"the error is that of a file that «{DOES_NOT_LOAD}», not that of one that is skipped")
    inf.escenario(f"Scenarios that only skip are not green ({title})", problems, output if problems else "")


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    base_pytest = {active: "P01\n", f"{acc}/P01_alta.py": flow.sembrada("P01_alta", "pasa")}

    # pytest: P05_falla.py fails; P05_salta.py only skips or expects a failure, in three ways
    for how, text in SKIPS.items():
        extra, read = flow.marcas()
        head = {f"{acc}/P05_falla.py": flow.sembrada("P05_falla", "falla"), f"{acc}/P05_salta.py": text}
        rc, output = flow.comprobar(base_pytest, head, TITLE, extra, env_wf={"CORREDOR": "pytest"})
        if "P05_falla" not in {n for n, _ in read()}:
            raise flow.Montaje(f"pytest, {how}: P05_falla.py did not get to run, the case was not set up as the scenario says")
        judge(inf, f"pytest, {how}", rc, output)

    # Vitest: the report gives P05_falla as «failed» and P05_salta with its only test «skipped»
    config = f"{acc}/vitest.config.ts"
    bin_vitest = "node_modules/.bin/vitest"
    base = {active: "P01\n", config: "export default {}\n", f"{acc}/P01_alta.test.ts": "test('case', () => {})\n",
            bin_vitest: fake_vitest({f"{acc}/P01_alta.test.ts": "passed", f"{acc}/P05_falla.test.ts": "failed",
                                     f"{acc}/P05_salta.test.ts": "skipped"})}
    head = {f"{acc}/P05_falla.test.ts": "test('case', () => { throw new Error('fails') })\n",
            f"{acc}/P05_salta.test.ts": "test.skip('case', () => {})\n"}
    extra, _ = flow.marcas()
    rc, output = flow.comprobar(base, head, TITLE, extra, env_wf={"CORREDOR": "vitest", "CONFIG": config},
                                ejecutables=(bin_vitest,))
    judge(inf, "Vitest, a skipped test", rc, output)

    # a project's own runner: FALLA for P05_falla and NO_CORRIO for P05_salta, which was skipped
    base = {active: "P01\n", f"{acc}/P01_alta{SUFFIX}": "// run by the project's own runner\n",
            OWN_RUNNER: fake_runner({"P01_alta": "PASA", "P05_falla": "FALLA", "P05_salta": "NO_CORRIO"})}
    head = {f"{acc}/P05_falla{SUFFIX}": "// fails\n", f"{acc}/P05_salta{SUFFIX}": "// is skipped\n"}
    extra, _ = flow.marcas()
    rc, output = flow.comprobar(base, head, TITLE, extra,
                                env_wf={"CORREDOR": "./" + OWN_RUNNER, "SUFIJO": SUFFIX, "CONFIG": None},
                                ejecutables=(OWN_RUNNER,))
    judge(inf, "own runner, NO_CORRIO for the skipped file: only red", rc, output, only_red=True)


flow.principal("P39", scenarios)
