#!/usr/bin/env python3
"""P60 · Size (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in the conversation: «Si», with his yes to take
the path of each permissions line from its «de quién»: a change of an area copies «revisa los permisos de <área>», one
of the root copies «revisa los permisos»).

- Size. view.html and build_view.py stay under 256 KiB each.

Through the size in bytes of the two files: each under 262144. It already passes today (RESUMEN.md says so): it guards
that what P60 adds does not take them above it.
Usage, from the repository root: python3 -I tests/acceptance/P60_size.py (0 passes, 1 fails, 2 could not be set up).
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
    flow.principal("P60", scenarios)
