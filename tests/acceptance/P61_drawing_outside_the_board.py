#!/usr/bin/env python3
"""P61 · The drawing code leaves the board (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) The drawing code leaves the board. No SVG drawing code and no drawing data remain in `view.html` or
  `build_view.py`. Both stay under 256 KiB, and the pull request writes their sizes.

Through view.html and build_view.py as text (and their size in bytes, which this test prints for the pull request), and
through what the generator writes in desarrollo/ventas--portal.json over the sample root of P05_readers.py.
Usage, from the repository root: python3 -I tests/acceptance/P61_drawing_outside_the_board.py (0 passes, 1 fails, 2
could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares)

LIMIT = 256 * 1024
FORBIDDEN = (">>> trazado", "trazarDesarrollo", "dev-svg", "datos_disposicion", "datos_por_grupos", "el_sistema(", "data_by_groups", "read_system(",
             "componentes_flujo", "infraestructura_contenedores")
MAX_SVG = 2          # the two icons of the project's kind
WINDOW = 400         # characters within which an icon closes its </svg>


def extra_svgs(t):
    """The <svg> of view.html that are not an icon: more than MAX_SVG, or without </svg> within WINDOW characters, or
    with something inside that is not <path>."""
    bad = []
    ps = [m.start() for m in re.finditer(r"<svg\b", t, re.I)]
    if len(ps) > MAX_SVG:
        bad.append(f"there are {len(ps)} «<svg», more than {MAX_SVG} (the icons of the project's kind)")
    for i in ps:
        chunk = t[i:i + WINDOW]
        end = re.search(r"</svg\s*>", chunk, re.I)
        if not end:
            bad.append(f"the <svg> of line {t.count(chr(10), 0, i) + 1} does not close within {WINDOW} characters")
            continue
        opening = chunk.find(">")
        inside = chunk[opening + 1:end.start()]
        others = [m.group(1) for m in re.finditer(r"</?\s*([A-Za-z][\w-]*)", inside) if m.group(1).lower() != "path"]
        if others:
            bad.append(f"the <svg> of line {t.count(chr(10), 0, i) + 1} has inside {sorted(set(others))}, not only <path>")
    return bad


def keys_in(x, wanted, trail="desarrollo"):
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k in wanted:
                out.append(f"{trail}.{k}")
            out += keys_in(v, wanted, f"{trail}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += keys_in(v, wanted, f"{trail}[{i}]")
    return out


def scenarios(inf):
    problems = []
    view = P59.VIEW
    for f in (view, GENERATOR):
        if not f.is_file():
            raise flow.Montaje(f"{f} is missing")
        n = f.stat().st_size
        print(f"  size: {f.relative_to(REPO)} weighs {n} bytes ({n / 1024:.1f} KiB; the limit is {LIMIT})")
        if n >= LIMIT:
            problems.append(f"{f.relative_to(REPO)} weighs {n} bytes, {n - LIMIT} more than 256 KiB ({LIMIT})")
        t = f.read_text(encoding="utf-8", errors="replace")
        for p in FORBIDDEN:
            if p in t:
                problems.append(f"{f.relative_to(REPO)} still has «{p}» ({t.count(p)} times)")
        if f == view:
            problems += [f"view.html: {m}" for m in extra_svgs(t)]
    # added: the data the generator writes carry no drawing data
    d = development_data(*generate_in(root()), problems)
    if d is not None:
        hits = keys_in(d, DRAWING_KEYS)
        if hits:
            problems.append(f"desarrollo/ventas--portal.json still carries drawing data: {hits[:6]}"
                            + (f" and {len(hits) - 6} more" if len(hits) > 6 else ""))
    inf.escenario("The drawing code leaves the board (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P61", scenarios)
