#!/usr/bin/env python3
"""P59 · Size (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- Size. `view.html` and `build_view.py` are each under 256 KiB. If the drawings of the development tab, which leave
  in P61, keep `view.html` above it, the pull request says by how much and P61 closes it.

Through the size in bytes of the two files: each under 262144. If the development drawings leave view.html above it,
this test fails until P61 and the pull request says by how much: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P59_size.py (0 passes, 1 fails, 2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403

LIMIT = 256 * 1024


def scenarios(inf):
    problems = []
    for f in (VIEW, GENERATOR):
        if not f.is_file():
            raise flow.Montaje(f"{f} is missing")
        n = f.stat().st_size
        if n >= LIMIT:
            problems.append(f"{f.relative_to(REPO)} weighs {n} bytes, {n - LIMIT} more than 256 KiB ({LIMIT}): it must stay under it")
    inf.escenario("Size", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
