#!/usr/bin/env python3
"""P15 · The detail in a window, and the icon (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- A piece opens in a window. Given a development project with a plan, When a piece of the plan is clicked, Then its
  detail opens in a window with the focus inside it.
- The window closes and gives the focus back. Given an open window, When Esc is pressed or the click falls outside it,
  Then it closes and the focus returns to what was clicked.
- Nothing to show is said. Given an element with no detail, When it is clicked, Then the window says «Sin detalle»
  instead of opening empty.
- The mark is an icon. Given a development project in the index, When the board lists it, Then it carries an icon
  with the text «Proyecto de desarrollo» for screen readers and as its tooltip, not the word.

It is a screen piece. The test reads the board's page (plugins/decisionbits-local/skills/board/view.html) as text,
without opening it, and checks only what can be seen that way: that it has a <dialog element, the attribute
aria-label="Proyecto de desarrollo" (the mark's) and the text «Sin detalle». The click, the focus going in and back,
Esc, the click outside and the icon being seen are left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P15_window_and_icon.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (REPO, flow: one single copy)

VIEW = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "view.html"
# 2.0.0 (P61, decisionbits-product/plugin#2026-12-01-6): on the board a piece no longer opens a window (it is a mark with
# its state); the detail window stays in the data model and architecture pages, for their boxes, and scenarios 1 to 3
# look for it there. The icon (4) stays on the board.
DRAWING = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawing.html"
WINDOW, MARK, NOTHING = "<dialog", 'aria-label="Proyecto de desarrollo"', "Sin detalle"


def page(path=VIEW):
    """The text of the board's page (or of the drawings' page), as it is in the repository."""
    if not path.is_file():
        raise flow.Montaje(f"the page is not at {path}")
    return path.read_text(encoding="utf-8", errors="replace")


def has(text, what, because, problems):
    if what not in text:
        problems.append(f"the page does not have «{what}»: {because}")


def scenarios(rep):
    # 1 · A piece opens in a window: the page has a <dialog> element where the detail opens
    problems = []
    has(page(DRAWING), WINDOW, "there is no window to open a box's detail in", problems)
    rep.escenario("A piece opens in a window", problems)

    # 2 · The window closes and gives the focus back: without opening the page, only that the window exists is seen
    problems = []
    has(page(DRAWING), WINDOW, "there is no window to close", problems)
    rep.escenario("The window closes and gives the focus back", problems)

    # 3 · Nothing to show is said: the window exists and the page has «Sin detalle»
    problems = []
    text = page(DRAWING)
    has(text, WINDOW, "there is no window to say «Sin detalle»", problems)
    has(text, NOTHING, "an element without detail would open the window empty", problems)
    rep.escenario("Nothing to show is said", problems)

    # 4 · The mark is an icon with the text «Proyecto de desarrollo» for screen readers: the literal attribute
    problems = []
    has(page(), MARK, "the icon does not carry its text for screen readers", problems)
    rep.escenario("The mark is an icon", problems)


flow.principal("P15", scenarios)
