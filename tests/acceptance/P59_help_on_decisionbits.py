#!/usr/bin/env python3
"""P59 · Help on decisionbits.com (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- Help on decisionbits.com. The index carries one link to `https://decisionbits.com/docs/method`. There is no «?» and
  no help inside the page. The page loads no font, script or file from a third party.

Through indice(D, "") of the «paginas» block of view.html, run with node over the «D» of P59_home_without_tabs.py, and
through view.html read as text.
Usage, from the repository root: python3 -I tests/acceptance/P59_help_on_decisionbits.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403

FROM_OUTSIDE = [(r"fonts\.googleapis", "fonts.googleapis"), (r"fonts\.gstatic", "fonts.gstatic"),
                (r"<link\b[^>]*\bhref\s*=\s*[\"']?\s*https?:", "a <link> to http"),
                (r"<script\b[^>]*\bsrc\s*=\s*[\"']?\s*https?:", "a <script src> to http"),
                (r"<img\b[^>]*\bsrc\s*=\s*[\"']?\s*https?:", "an <img src> to http"),
                (r"url\(\s*[\"']?\s*https?:", "a url( to http")]
HELP_INSIDE = [(r"data-help\b", "data-help"), (r"class\s*=\s*[\"']hq[\"']", "class=\"hq\""), (r"\brenderAyuda\b", "renderAyuda")]


def scenarios(inf):
    problems = []
    D = sample()
    i = html_of("indice", [D, ""], problems)
    if i is not None:
        n = len(re.findall(r"""href\s*=\s*["']?""" + re.escape(DOCS) + r"""["'\s>]""", i))
        if n != 1:
            problems.append(f"the index has {n} links href=\"{DOCS}\" (it must have one)")
    t = page_text()
    for pattern, what in FROM_OUTSIDE:
        m = re.search(pattern, t, re.I)
        if m:
            problems.append(f"view.html loads something from outside: {what} («{t[m.start():m.start() + 80]}»)")
    for pattern, what in HELP_INSIDE:
        if re.search(pattern, t):
            problems.append(f"view.html still has the help inside the page: {what}")
    inf.escenario("Help on decisionbits.com", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
