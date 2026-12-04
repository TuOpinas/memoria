#!/usr/bin/env python3
"""P39 · A control without holes (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-26, in the plan).

- An async test pytest cannot run. Dado a scenarios pull request with an `async def` test and no async plugin, or with
  the plugin and without its mark, Cuando the control runs with pytest, Entonces it fails and says that the plugin or
  the mark is missing, not the piece.

Against the workflow's template (pruebas-aceptacion.yml), with flow.py, as P30. The async plugin is not installed: in CI
there is only pytest (8.3.5), so the «plugin» is one of a few lines in the folder's conftest.py, which runs with asyncio
the async tests that carry its mark («asincrona») and lets the others through, as pytest-asyncio and anyio do. What the
error says is looked for with a few words, case-insensitive, in one same error line: «async» and «plugin» or «marca»;
in the case with the plugin and without its mark, «async» and «marca». And no error line blames the piece («pieza aún
no», «se importa dentro»). How it is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P39_async_without_plugin.py (0 passes, 1 fails, 2 not
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402

BLAMES_THE_PIECE = ("pieza aún no", "se importa dentro")

# the fake async plugin: runs with asyncio the async tests marked «asincrona»; it does not touch the others
PLUGIN = ("import asyncio, inspect\n\nimport pytest\n\n\n"
          "def pytest_configure(config):\n"
          "    config.addinivalue_line('markers', 'asincrona: corre la prueba async con asyncio')\n\n\n"
          "@pytest.hookimpl(tryfirst=True)\n"
          "def pytest_pyfunc_call(pyfuncitem):\n"
          "    if inspect.iscoroutinefunction(pyfuncitem.obj) and pyfuncitem.get_closest_marker('asincrona'):\n"
          "        args = {a: pyfuncitem.funcargs[a] for a in pyfuncitem._fixtureinfo.argnames}\n"
          "        asyncio.run(pyfuncitem.obj(**args))\n"
          "        return True\n")

# without the plugin: the test carries pytest-asyncio's mark, which is not there
NO_PLUGIN = ("import pytest\n\n\n"
             "@pytest.mark.asyncio\n"
             "async def test_hace_lo_nuevo():\n"
             "    from app.pieza_que_aun_no_existe import lo_nuevo\n"
             "    assert await lo_nuevo() == 1\n")

# with the plugin and without its mark
NO_MARK = ("async def test_hace_lo_nuevo():\n"
           "    from app.pieza_que_aun_no_existe import lo_nuevo\n"
           "    assert await lo_nuevo() == 1\n")


def scenarios(inf):
    acc, active = flow.plantilla_activas()
    base = {active: "P01\n", f"{acc}/P01_alta.py": flow.sembrada("P01_alta", "pasa")}
    for what, head, words in (("no async plugin", {f"{acc}/P05_alta.py": NO_PLUGIN}, ("plugin", "marca")),
                              ("with the plugin and without its mark", {f"{acc}/conftest.py": PLUGIN,
                                                                         f"{acc}/P05_alta.py": NO_MARK}, ("marca",))):
        extra, _ = flow.marcas()
        rc, output = flow.comprobar(base, head, "Escenarios · P05", extra, env_wf={"CORREDOR": "pytest"})
        err = [l.lower() for l in flow.errores(output)]
        problems = []
        if rc == 0:
            problems.append(f"the control stayed green with an async test, {what}")
        if not any("async" in l and any(c in l for c in words) for l in err):
            problems.append("no error line says «async» and " + " or ".join(f"«{c}»" for c in words))
        blaming = [l for l in err if any(c in l for c in BLAMES_THE_PIECE)]
        if blaming:
            problems.append(f"an error blames the piece: {blaming[0][:160]}")
        inf.escenario(f"An async test pytest cannot run ({what})", problems, output if problems else "")


flow.principal("P39", scenarios)
