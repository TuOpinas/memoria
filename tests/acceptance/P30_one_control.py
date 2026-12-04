#!/usr/bin/env python3
"""P30 · One control, a runner per project (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- The same rules with either tool. Dado a repository whose configuration declares pytest, and another that declares
  Vitest, Cuando a pull request of code leaves a test of an active piece failing, Entonces in both the control fails and
  names the piece.
- A project's own runner. Dado a runner written by the project that answers by the contract, Cuando the control runs,
  Entonces it applies the same rules as with the kit's two.
- A file that was not run counts as not run. Dado a test file of an active piece that the tool does not run, Cuando the
  control runs, Entonces it fails and names the file.
- No runner, no control. Dado a repository with the control and no runner declared, or without the configuration its
  runner needs, Cuando the control runs, Entonces it fails and says what is missing.
- An identifier may end in a letter. Dado pieces H22, H22a and H22b, Cuando a pull request is titled «H22a · …»,
  Entonces the control takes H22a's tests and not the others'.
- A piece already built enters passing. Dado a scenarios pull request that adds its piece to the active list, Cuando
  the control runs, Entonces it is green only if those tests pass.
- A piece not built still has to fail. Dado a scenarios pull request that does not add its piece to the list, Cuando
  the control runs, Entonces it is green only if those tests fail as tests.
- A project's own runner is part of the kit. Dado a repository with a runner of its own, Cuando the version's pull
  request changes it together with code, Entonces the control counts it as kit and stays green (the light path,
  tecnologia/metodologia-desarrollo#2026-12-01, which retires the «Kit · » pull request apart).

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P01 to P03: the whole workflow on a temporary
repository with a pull request's base and head. The piece's contract: decision shared-memory/plugin-memoria#2026-11-25-5
and the amendments of F7's brief. How each scenario is set up is in RESUMEN.md. What another «CORREDOR» asks for
(vitest, a runner of its own, empty) is set up with flow.comprobar(env_wf=…, ejecutables=…), which flow.py's «Kit · »
pull request brings; without it, the test exits with 2 (could not be set up).
Usage, from the repository's root: python3 -I tests/acceptance/P30_one_control.py (0 passes, 1 fails, 2 not set up).
"""
import inspect, json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

CODE = {"app/main.py": "x = 2\n"}
OWN_RUNNER = "scripts/corredor-aceptacion"   # declared as «CORREDOR: ./scripts/corredor-aceptacion»
SUFFIX = "_test.go"   # the ending of the test files with the project's own runner: neither .py nor .test.ts


def set_up(top, base, head, title, extra, executables=()):
    """Runs the control with the top «env:» changed (top: {"CORREDOR": …, "CONFIG": …}; "" leaves it empty, None
    removes the key), as a project that set up the kit leaves it, and with those repository files executable."""
    if "env_wf" not in inspect.signature(flow.comprobar).parameters:
        raise flow.Montaje("the kit's change is missing: flow.comprobar() takes neither env_wf nor ejecutables, which "
                           "flow.py's «Kit · » pull request brings; without it CORREDOR cannot be changed nor the fake "
                           "Vitest or the project's own runner made executable")
    return flow.comprobar(base, head, title, extra, env_wf=top, ejecutables=executables)


# ---------- what the test writes: the fake Vitest and the project's own runner ----------
def fake_vitest(states):
    """The text of a fake node_modules/.bin/vitest. states: {relative path: "passed" | "failed" |
    "passed_with_skipped" | "no_result"}. It takes the files it is asked for (the arguments that are not options filter
    by path, as Vitest does; with none, all), leaves a mark for each in $MARCAS and writes in --outputFile.json a report
    shaped as Vitest's. «passed_with_skipped» is a «passed» file with one test that passes and another «skipped»; the
    «no_result» ones are not in the report."""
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
            "  fs.appendFileSync(process.env.MARCAS, path.basename(r).replace(/\\.test\\.ts$/, '') + ' ' + process.pid + '\\n');\n"
            "  const e = STATES[r]; if (e === 'no_result') continue; if (e === 'failed') failing = true;\n"
            "  const tests = e === 'passed_with_skipped'\n"
            "    ? [{status: 'passed', fullName: r + ' case'}, {status: 'skipped', fullName: r + ' skipped'}]\n"
            "    : [{status: e, fullName: r + ' case'}];\n"
            "  results.push({name: path.resolve(r), status: e === 'passed_with_skipped' ? 'passed' : e, "
            "assertionResults: tests});\n"
            "}\n"
            "fs.writeFileSync(output, JSON.stringify({testResults: results}));\n"
            "process.exit(failing ? 1 : 0);\n")


def fake_runner(states, exit_code=0):
    """The text of a project's own runner of a few lines. states: {file name without SUFFIX: "PASA" | "FALLA" |
    "NO_CORRIO" | "no_line"}. For each file it receives it leaves a mark and writes its line; it also writes lines that
    do not count, and exits with «exit_code»."""
    cases = "".join(f"    {n}) echo \"{e} $f\" ;;\n" if e != "no_line" else f"    {n}) : ;;\n" for n, e in states.items())
    return ("#!/usr/bin/env bash\n"
            "echo \"sample runner: $# files\"   # does not count\n"
            "for f in \"$@\"; do\n"
            f"  n=$(basename \"$f\"); n=${{n%\"{SUFFIX}\"}}\n"
            "  echo \"$n $$\" >> \"$MARCAS\"\n"
            "  case \"$n\" in\n" + cases +
            "    *) echo \"FALLA $f\" ;;\n"
            "  esac\n"
            "  echo \"  (detail of $n, which does not count)\"\n"
            "done\n"
            f"exit {exit_code}\n")


# ---------- common checks ----------
def red_and_names(problems, rc, output, ran, failing, passing, what="the control"):
    err = flow.errores(output)
    if rc == 0:
        problems.append(f"{what} passed with {failing}'s test failing")
    if failing not in {n.split("_")[0] for n in ran}:
        problems.append(f"{failing}'s test did not get to run: the control does not fail because it fails")
    if not flow.nombra(err, failing):
        problems.append(f"no error names {failing}")
    if passing and flow.nombra(err, passing):
        problems.append(f"an error names {passing}, whose tests pass")


def red_and_says(problems, rc, output, what, text, lowercase=False):
    """Red, and a «::error::» line contains text."""
    if rc == 0:
        problems.append(f"the control passed with {what}")
    err = flow.errores(output)
    if not any(text in (l.lower() if lowercase else l) for l in err):
        problems.append(f"no error of the control says «{text}»")


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    env_wf, _ = flow.plantilla()

    # 1 · The same rules with either tool (pytest): the template declares «CORREDOR: pytest», and a pull request of
    #     code with P05's test (active) failing gives red and names P05, not P06, which passes
    problems = []
    if env_wf.get("CORREDOR") != "pytest":
        problems.append(f"the template's top «env:» does not declare «CORREDOR: pytest» "
                        f"(CORREDOR = {json.dumps(env_wf.get('CORREDOR'))})")
    extra, read = flow.marcas()
    base = {active: "P05\nP06\n",
            f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "falla"),
            f"{acc}/P06_baja.py": flow.sembrada("P06_baja", "pasa")}
    rc, output = flow.comprobar(base, CODE, "P09 · something else", extra)
    red_and_names(problems, rc, output, {n for n, _ in read()}, "P05", "P06")
    inf.escenario("The same rules with either tool (pytest)", problems, output if problems else "")

    # 5 · An identifier may end in a letter: H22, H22a and H22b in the folder; only H22a active and its test passes;
    #     the others' would fail. «H22a · …» stays green and only H22a's runs
    extra, read = flow.marcas()
    base = {active: "H22a\n",
            f"{acc}/H22_x.py": flow.sembrada("H22_x", "falla"),
            f"{acc}/H22a_x.py": flow.sembrada("H22a_x", "pasa"),
            f"{acc}/H22b_x.py": flow.sembrada("H22b_x", "falla")}
    rc, output = flow.comprobar(base, CODE, "H22a · add", extra)
    ran = {n for n, _ in read()}
    problems = [] if "H22a_x" in ran else ["H22a_x.py did not run"]
    problems += [f"{n}.py ran: it is not H22a's" for n in ("H22_x", "H22b_x") if n in ran]
    problems += flow.verde(rc, output)
    inf.escenario("An identifier may end in a letter («H22a · …» takes only H22a's)", problems,
                  output if problems else "")

    #     Added: the other way round, H22 active and passing, H22a and H22b would fail: «H22 · …» takes only H22's
    extra, read = flow.marcas()
    base = {active: "H22\n",
            f"{acc}/H22_x.py": flow.sembrada("H22_x", "pasa"),
            f"{acc}/H22a_x.py": flow.sembrada("H22a_x", "falla"),
            f"{acc}/H22b_x.py": flow.sembrada("H22b_x", "falla")}
    rc, output = flow.comprobar(base, CODE, "H22 · add", extra)
    ran = {n for n, _ in read()}
    problems = [] if "H22_x" in ran else ["H22_x.py did not run"]
    problems += [f"{n}.py ran: it is not H22's" for n in ("H22a_x", "H22b_x") if n in ran]
    problems += flow.verde(rc, output)
    inf.escenario("An identifier may end in a letter («H22 · …» takes neither H22a's nor H22b's)", problems,
                  output if problems else "")

    #     «Escenarios · H22a» with a file of H22b fails: an error names H22b_x.py and none H22a_x.py, which is its own
    extra, _ = flow.marcas()
    head = {f"{acc}/H22a_x.py": flow.sembrada("H22a_x", "falla"),
            f"{acc}/H22b_x.py": flow.sembrada("H22b_x", "falla")}
    rc, output = flow.comprobar({}, head, "Escenarios · H22a", extra)
    problems = []
    if rc == 0:
        problems.append("the control passed with H22b_x.py in «Escenarios · H22a»")
    if not any("H22b_x.py" in l for l in flow.errores(output)):
        problems.append("no error names H22b_x.py")
    name_its_own = [l for l in flow.errores(output) if "H22a_x.py" in l]
    if name_its_own:
        problems.append(f"an error names H22a_x.py, which is H22a's: {name_its_own[0][:160]}")
    inf.escenario("An identifier may end in a letter («Escenarios · H22a» with a file of H22b)", problems,
                  output if problems else "")

    #     Added: control, «Escenarios · H22a» with only its file, which fails as it should, stays green
    extra, read = flow.marcas()
    head = {f"{acc}/H22a_x.py": flow.sembrada("H22a_x", "falla")}
    rc, output = flow.comprobar({}, head, "Escenarios · H22a", extra)
    problems = ([] if "H22a_x" in {n for n, _ in read()} else ["H22a_x.py did not run"]) + flow.verde(rc, output)
    inf.escenario("An identifier may end in a letter («Escenarios · H22a» with only its own)", problems,
                  output if problems else "")

    # 6 and 7 · «Escenarios · P05»: with P05 added to the list in the same change, green only if its tests pass;
    #     without adding it, green only if they fail as tests. P01 is already active and passes
    def p05_scenarios(adds, result):
        extra, read = flow.marcas()
        base = {active: "P01\n", f"{acc}/P01_alta.py": flow.sembrada("P01_alta", "pasa")}
        head = {f"{acc}/P05_alta.py": flow.sembrada("P05_alta", result)}
        if adds:
            head[active] = "P01\nP05\n"
        rc, output = flow.comprobar(base, head, "Escenarios · P05", extra)
        problems = [] if "P05_alta" in {n for n, _ in read()} else ["P05_alta.py did not run"]
        return rc, output, problems

    for adds, result, green in ((True, "pasa", True), (True, "falla", False),
                                (False, "falla", True), (False, "pasa", False)):
        rc, output, problems = p05_scenarios(adds, result)
        if green:
            problems += flow.verde(rc, output)
        elif rc == 0:
            problems.append(f"the control stayed green with P05's test that {'passes' if result == 'pasa' else 'fails'}"
                            + (" and P05 added to the list" if adds else " and P05 off the list"))
        title = ("A piece already built enters passing" if adds else "A piece not built still has to fail")
        case = (f"{'adds it' if adds else 'does not add it'} and its test {'passes' if result == 'pasa' else 'fails'}: "
                f"{'green' if green else 'red'}")
        inf.escenario(f"{title} ({case})", problems, output if problems else "")

    # What another CORREDOR asks for: with the harness of the «Kit · » pull request
    with_another_runner(inf, acc, active)


def with_another_runner(inf, acc, active):
    """The cases with vitest, with a runner of the project's own and with no runner."""
    config = f"{acc}/vitest.config.ts"
    vitest = {"CORREDOR": "vitest", "CONFIG": config}
    bin_vitest = "node_modules/.bin/vitest"

    def with_vitest(states, head=None, title="P09 · something else", top=vitest, no_config=False):
        base = {active: "P05\nP06\n", bin_vitest: fake_vitest({f"{acc}/{n}.test.ts": e for n, e in states.items()})}
        if not no_config:
            base[config] = "export default {}\n"
        for n in states:
            base[f"{acc}/{n}.test.ts"] = "import { test } from 'vitest'\ntest('case', () => {})\n"
        extra, read = flow.marcas()
        rc, output = set_up(top, base, head or CODE, title, extra, executables=(bin_vitest,))
        return rc, output, {n for n, _ in read()}

    own = {"CORREDOR": "./" + OWN_RUNNER, "SUFIJO": SUFFIX, "CONFIG": None}

    def with_own(states, exit_code=0, head=None, title="P09 · something else", active_="P05\nP06\n", top=own,
                 in_head=()):
        """states: those of fake_runner. The test files go in the base, except those of «in_head», which the pull
        request brings."""
        base = {active: active_, OWN_RUNNER: fake_runner(states, exit_code)}
        hd = dict(head if head is not None else CODE)
        for n in states:
            (hd if n in in_head else base)[f"{acc}/{n}{SUFFIX}"] = "// run by the project's own runner\n"
        extra, read = flow.marcas()
        rc, output = set_up(top, base, hd, title, extra, executables=(OWN_RUNNER,))
        return rc, output, {n for n, _ in read()}

    # 1 · The same rules with either tool (vitest): the same pull request of code, with P05 failing
    problems = []
    rc, output, ran = with_vitest({"P05_alta": "failed", "P06_baja": "passed"})
    red_and_names(problems, rc, output, ran, "P05", "P06")
    inf.escenario("The same rules with either tool (vitest)", problems, output if problems else "")

    #     With vitest, a «passed» file with a skipped test does not pass (as with pytest): P05 active gives red
    problems = []
    rc, output, ran = with_vitest({"P05_alta": "passed_with_skipped", "P06_baja": "passed"})
    red_and_names(problems, rc, output, ran, "P05", "P06")
    inf.escenario("The same rules with either tool (vitest, P05 «passed» with a skipped test)", problems,
                  output if problems else "")

    # 2 · A project's own runner: a P05 test that fails gives red and names P05; all at PASA, green
    problems = []
    rc, output, ran = with_own({"P05_alta": "FALLA", "P06_baja": "PASA"})
    red_and_names(problems, rc, output, ran, "P05", "P06")
    inf.escenario("A project's own runner (P05 fails)", problems, output if problems else "")

    rc, output, ran = with_own({"P05_alta": "PASA", "P06_baja": "PASA"})
    problems = [f"{n}{SUFFIX} did not run" for n in ("P05_alta", "P06_baja") if n not in ran] + flow.verde(rc, output)
    inf.escenario("A project's own runner (all pass)", problems, output if problems else "")

    #     The same rules in the scenarios pull request: «Escenarios · P05» that does not add P05 to the list, green if
    #     its test fails (FALLA) and red if it passes (PASA). P01 is already active and passes
    for result, green in (("FALLA", True), ("PASA", False)):
        rc, output, ran = with_own({"P01_alta": "PASA", "P05_alta": result}, head={},
                                   title="Escenarios · P05", active_="P01\n", in_head=("P05_alta",))
        problems = [] if "P05_alta" in ran else [f"P05_alta{SUFFIX} did not run"]
        if green:
            problems += flow.verde(rc, output)
        elif rc == 0:
            problems.append("the control stayed green with P05's test that passes and P05 off the list")
        inf.escenario(f"A project's own runner («Escenarios · P05» without adding it, its test says {result}: "
                      f"{'green' if green else 'red'})", problems, output if problems else "")

    #     Added: the runner exits with a code other than 0: the control fails and says they could not be run; and the
    #     runner was called, so that it does not pass because of something else that fails before
    rc, output, ran = with_own({"P05_alta": "PASA", "P06_baja": "PASA"}, exit_code=3)
    problems = [] if ran else ["the project's own runner was not called: there are no marks of it"]
    red_and_says(problems, rc, output, "the runner exiting with 3", "no se pudieron correr", lowercase=True)
    inf.escenario("A project's own runner (exits with 3)", problems, output if problems else "")

    #     With a runner of its own and no SUFIJO (not declared, or empty): red, and an error says «SUFIJO»
    problems = []
    for what, value in (("SUFIJO not declared", None), ("SUFIJO empty", "")):
        rc, output, _ = with_own({"P05_alta": "PASA", "P06_baja": "PASA"}, top={**own, "SUFIJO": value})
        p = []
        red_and_says(p, rc, output, what, "SUFIJO")
        problems += [f"{what}: {x}" for x in p]
    inf.escenario("A project's own runner (no SUFIJO)", problems, output if problems else "")

    # 3 · A file that was not run counts as not run: the project's own runner writes no line for P05_alta, and Vitest's
    #     report does not carry it. Added: the runner says «NO_CORRIO» of it
    for what, (rc, output, ran), file in (
            ("the project's own runner writes no line for it", with_own({"P05_alta": "no_line", "P06_baja": "PASA"}),
             f"P05_alta{SUFFIX}"),
            ("the project's own runner says NO_CORRIO", with_own({"P05_alta": "NO_CORRIO", "P06_baja": "PASA"}),
             f"P05_alta{SUFFIX}"),
            ("Vitest's report does not carry it", with_vitest({"P05_alta": "no_result", "P06_baja": "passed"}),
             "P05_alta.test.ts")):
        problems = []
        if rc == 0:
            problems.append(f"the control passed with no result for {file}")
        if not any(file in l for l in flow.errores(output)):
            problems.append(f"no error names {file}")
        inf.escenario(f"A file that was not run counts as not run ({what})", problems, output if problems else "")

    # 4 · No runner, no control: CORREDOR empty (and, added, with another word), and vitest without the CONFIG file
    for what, top, no_config, word in (("CORREDOR empty", {"CORREDOR": "", "CONFIG": None}, False, "CORREDOR"),
                                       ("CORREDOR with another word", {"CORREDOR": "jest", "CONFIG": None}, False,
                                        "CORREDOR"),
                                       ("vitest without the CONFIG file", vitest, True, "CONFIG")):
        rc, output, _ = with_vitest({"P05_alta": "passed", "P06_baja": "passed"}, top=top, no_config=no_config)
        problems = []
        red_and_says(problems, rc, output, what, word)
        inf.escenario(f"No runner, no control ({what})", problems, output if problems else "")

    # 8 · The project's own runner is part of the kit and, with the light path, changes with the code in the version's
    #     pull request: the control counts it as kit and stays green
    all_pass = {"P05_alta": "PASA", "P06_baja": "PASA"}
    change = {OWN_RUNNER: fake_runner(all_pass) + "# change\n", **CODE}
    rc, output, _ = with_own(all_pass, head=change)
    problems = flow.verde(rc, output)
    if "1 of the kit" not in output:
        problems.append("the control did not count the runner as kit («1 of the kit»)")
    inf.escenario("A project's own runner is part of the kit (it changes with the code in the version's pull request: green)",
                  problems, output if problems else "")

    rc, output, _ = with_own(all_pass, head={OWN_RUNNER: change[OWN_RUNNER]},
                             title="Kit · the acceptance runner")
    problems = flow.verde(rc, output)
    inf.escenario("A project's own runner is part of the kit (a «Kit · …» pull request changes it: green)", problems,
                  output if problems else "")


flow.principal("P30", scenarios)
