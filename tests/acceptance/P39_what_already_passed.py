#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- What already passed still passes. Dado an active piece whose tests pass, with each of the three runners, Cuando a pull
  request of code runs the control, Entonces it is green.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30: with pytest, with a fake Vitest (a node
script in node_modules/.bin/vitest that writes a report shaped as Vitest's) and with a project's own runner of a few
lines. With pytest, besides the simple case, one with what a real project puts in tests that pass: a fixture of the
conftest.py, an async test with its plugin and its mark, and a parametrized one. It is a safeguard: what P39 fixes
cannot turn tests that pass red. How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_what_already_passed.py (0 passes, 1 fails, 2 not
set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

CODE = {"app/main.py": "x = 2\n"}
OWN_RUNNER = "scripts/corredor-aceptacion"
SUFFIX = "_test.go"

# with pytest: a conftest.py with a fixture and an async plugin of a few lines (runs with asyncio the async tests marked
# «asincrona»), and tests that use it
CONFTEST = ("import asyncio, inspect\n\nimport pytest\n\n\n"
            "def pytest_configure(config):\n"
            "    config.addinivalue_line('markers', 'asincrona: corre la prueba async con asyncio')\n\n\n"
            "@pytest.hookimpl(tryfirst=True)\n"
            "def pytest_pyfunc_call(pyfuncitem):\n"
            "    if inspect.iscoroutinefunction(pyfuncitem.obj) and pyfuncitem.get_closest_marker('asincrona'):\n"
            "        args = {a: pyfuncitem.funcargs[a] for a in pyfuncitem._fixtureinfo.argnames}\n"
            "        asyncio.run(pyfuncitem.obj(**args))\n"
            "        return True\n\n\n"
            "@pytest.fixture\n"
            "def muestra():\n"
            "    return {'uno': 1}\n")
WITH_FIXTURE = ("import os\n\nimport pytest\n\n\n"
                "def _marca(n):\n"
                "    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
                "        f.write(n + ' ' + str(os.getpid()) + '\\n')\n\n\n"
                "def test_con_fixture(muestra):\n"
                "    _marca('fixture')\n"
                "    assert muestra['uno'] == 1\n\n\n"
                "@pytest.mark.asincrona\n"
                "async def test_async_con_su_marca(muestra):\n"
                "    _marca('async')\n"
                "    assert muestra['uno'] == 1\n\n\n"
                "@pytest.mark.parametrize('n', [1, 2])\n"
                "def test_parametrizada(n):\n"
                "    _marca('param' + str(n))\n"
                "    assert n > 0\n")


def fake_vitest(states):
    """A fake node_modules/.bin/vitest. states: {relative path: "passed" | "failed"}. It takes the files it is asked
    for, leaves a mark for each in $MARCAS and writes in --outputFile.json a report shaped as Vitest's."""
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
            "  const e = STATES[r]; if (e === 'failed') failing = true;\n"
            "  results.push({name: path.resolve(r), status: e, assertionResults: [{status: e, fullName: r + ' case'}]});\n"
            "}\n"
            "fs.writeFileSync(output, JSON.stringify({testResults: results}));\n"
            "process.exit(failing ? 1 : 0);\n")


def fake_runner(states):
    """A project's own runner of a few lines: for each file it leaves a mark and writes its line; it exits with 0."""
    cases = "".join(f"    {n}) echo \"{e} $f\" ;;\n" for n, e in states.items())
    return ("#!/usr/bin/env bash\n"
            "for f in \"$@\"; do\n"
            f"  n=$(basename \"$f\"); n=${{n%\"{SUFFIX}\"}}\n"
            "  echo \"$n $$\" >> \"$MARCAS\"\n"
            "  case \"$n\" in\n" + cases +
            "    *) echo \"FALLA $f\" ;;\n"
            "  esac\n"
            "done\n"
            "exit 0\n")


def judge(inf, title, rc, output, ran, expected):
    problems = [f"{n} did not run" for n in expected if n not in ran] + flow.verde(rc, output, "the control")
    inf.escenario(f"What already passed still passes ({title})", problems, output if problems else "")


def scenarios(inf):
    acc, active = flow.plantilla_activas()

    # pytest, simple: P05 and P06 active, their tests pass
    extra, read = flow.marcas()
    base = {active: "P05\nP06\n",
            f"{acc}/P05_alta.py": flow.sembrada("P05_alta", "pasa"),
            f"{acc}/P06_baja.py": flow.sembrada("P06_baja", "pasa")}
    rc, output = flow.comprobar(base, CODE, "P09 · something else", extra, env_wf={"CORREDOR": "pytest"})
    judge(inf, "pytest", rc, output, {n for n, _ in read()}, ("P05_alta", "P06_baja"))

    # Added · pytest with a fixture of the conftest.py, async with its plugin and its mark, and parametrized
    extra, read = flow.marcas()
    base = {active: "P05\n", f"{acc}/conftest.py": CONFTEST, f"{acc}/P05_alta.py": WITH_FIXTURE}
    rc, output = flow.comprobar(base, CODE, "P09 · something else", extra, env_wf={"CORREDOR": "pytest"})
    judge(inf, "pytest, with a fixture, async with its plugin and its mark, and parametrized", rc, output,
          {n for n, _ in read()}, ("fixture", "async", "param1", "param2"))

    # Vitest
    config = f"{acc}/vitest.config.ts"
    bin_vitest = "node_modules/.bin/vitest"
    base = {active: "P05\nP06\n", config: "export default {}\n",
            bin_vitest: fake_vitest({f"{acc}/P05_alta.test.ts": "passed", f"{acc}/P06_baja.test.ts": "passed"})}
    for n in ("P05_alta", "P06_baja"):
        base[f"{acc}/{n}.test.ts"] = "import { test } from 'vitest'\ntest('case', () => {})\n"
    extra, read = flow.marcas()
    rc, output = flow.comprobar(base, CODE, "P09 · something else", extra, env_wf={"CORREDOR": "vitest", "CONFIG": config},
                                ejecutables=(bin_vitest,))
    judge(inf, "Vitest", rc, output, {n for n, _ in read()}, ("P05_alta", "P06_baja"))

    # a project's own runner
    base = {active: "P05\nP06\n", OWN_RUNNER: fake_runner({"P05_alta": "PASA", "P06_baja": "PASA"})}
    for n in ("P05_alta", "P06_baja"):
        base[f"{acc}/{n}{SUFFIX}"] = "// run by the project's own runner\n"
    extra, read = flow.marcas()
    rc, output = flow.comprobar(base, CODE, "P09 · something else", extra,
                                env_wf={"CORREDOR": "./" + OWN_RUNNER, "SUFIJO": SUFFIX, "CONFIG": None},
                                ejecutables=(OWN_RUNNER,))
    judge(inf, "own runner", rc, output, {n for n, _ in read()}, ("P05_alta", "P06_baja"))


flow.principal("P39", scenarios)
