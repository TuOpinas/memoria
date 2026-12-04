#!/usr/bin/env python3
"""P59 · What F13 leaves out of the board (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- What F13 leaves out of the board: «Aplicar con Claude» no longer copies «aplica los permisos»; the page no longer
  cites «close.md, paso 11»; the board's data no longer reads premises or challenges; no text names «Cuestionar», the
  director or the premises; the board no longer sends anyone to the «Cómo conectarte» recipe of `guia.md`.

Through view.html read as text and through the generator (build_view.py) over a copy of tests/board/root, which has
base/premisas.md: its meta/estado.json brings neither «premisas» nor «cuestionamientos».
Usage, from the repository root: python3 -I tests/acceptance/P59_what_f13_leaves.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_only_done_and_date import *  # noqa: E402,F401,F403  (the copy of the sample root)

TEXTS = [("aplica los permisos", None), ("close.md, paso 11", None), ("Cuestionar", None),
         ("director", r"\bdirector(a|es)?\b"), ("premisa", r"premisa"), ("Cómo conectarte", None)]


def scenarios(inf):
    problems = []
    t = page_text()
    for what, pattern in TEXTS:
        m = re.search(pattern, t, re.I) if pattern else (re.search(re.escape(what), t))
        if m:
            problems.append(f"view.html still says «{what}» («{t[max(0, m.start() - 30):m.end() + 30]}»)")
    if not GENERATOR.is_file():
        raise flow.Montaje(f"{GENERATOR} is missing")
    root = root_copy()
    if not (root / "base" / "premisas.md").is_file():
        raise flow.Montaje("the sample root no longer has base/premisas.md")
    output = root.parent / "salida"
    r = subprocess.run([sys.executable, "-I", str(GENERATOR), str(root), str(output), "--version", "prueba"],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace", timeout=300)
    state = output / "meta" / "estado.json"
    if r.returncode != 0 or not state.is_file():
        problems.append(f"the generator exited with {r.returncode} without meta/estado.json: {r.stdout.strip()[-300:]}")
    else:
        e = json.loads(state.read_text(encoding="utf-8"))
        for key in ("premisas", "cuestionamientos"):
            if key in e:
                problems.append(f"meta/estado.json still brings «{key}»")
    inf.escenario("What F13 leaves out of the board", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
