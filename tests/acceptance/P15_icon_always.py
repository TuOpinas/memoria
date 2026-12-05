#!/usr/bin/env python3
"""P15 · The icon, always seen and explained, F5 (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The icon survives a long name. Given a development project whose name does not fit the side menu, When the menu
  lists it, Then the name is cut and the icon is still shown after it.
- The icon explains itself at once. Given the icon in the side menu, in its area or beside the title, When it is
  hovered, focused or tapped, Then the board's own tooltip shows «Proyecto de desarrollo».

F4's four scenarios stay in P15_window_and_icon.py, unchanged. It is a screen piece: the test reads the board's
page (plugins/decisionbits-local/skills/board/view.html) as text, without opening it, and checks only what can be seen
that way: the side menu's name in an element class="side-nombre" with a CSS rule for .side-nombre that cuts with
text-overflow:ellipsis, and the board's own tooltip, data-tip="Proyecto de desarrollo", without title="Proyecto de
desarrollo". That the icon shows after the cut name and that the tooltip appears on hover, focus or tap are left for
the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P15_icon_always.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (REPO, flow: one single copy)

VIEW = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "view.html"
CLASS = 'class="side-nombre"'
RULE = re.compile(r"\.side-nombre(?![\w-])[^{}]*\{[^}]*text-overflow\s*:\s*ellipsis")
TIP, TITLE = 'data-tip="Proyecto de desarrollo"', 'title="Proyecto de desarrollo"'


def page():
    """The board page's text, as it is in the repository."""
    if not VIEW.is_file():
        raise flow.Montaje(f"the board's page is not at {VIEW}")
    return VIEW.read_text(encoding="utf-8", errors="replace")


def scenarios(rep):
    # 1 · The icon survives a long name: the name goes in its own element, which is cut with «…», and the icon outside
    problems = []
    text = page()
    if CLASS not in text:
        problems.append(f"the board's page does not have «{CLASS}»: the side menu's name is not in its own element")
    if not RULE.search(text):
        problems.append("the board's page has no CSS rule for «.side-nombre» with «text-overflow:ellipsis»: "
                        "a long name is not cut")
    rep.escenario("The icon survives a long name", problems)

    # 2 · The icon explains itself at once: the board's own tooltip (data-tip), not the browser's (title)
    problems = []
    text = page()
    if TIP not in text:
        problems.append(f"the board's page does not have «{TIP}»: the icon does not carry the board's own tooltip")
    if TITLE in text:
        problems.append(f"the board's page still has «{TITLE}»: the browser's tooltip is slow and does not show on tap")
    rep.escenario("The icon explains itself at once", problems)


flow.principal("P15", scenarios)
