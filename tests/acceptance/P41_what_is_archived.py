#!/usr/bin/env python3
"""P41 · What is archived, out of the way and marked (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-27, in the plan).

- Hidden by default. Dado an active area with a closed project, and an archived area, Cuando the board opens with the
  button off, Entonces neither shows in the side menu, and the button at its foot reads «Mostrar lo archivado (2)».
- Shown, each one says what it is. Dado the same folder, Cuando the button is turned on, Entonces the archived area goes
  to the end of the menu under the heading «Archivado», with a grey card, a grey title and «Archivada» where the count
  goes; the closed project goes to the end of its area's list, in grey and with the label «cerrado» on the right; and
  the active area keeps its place, card, title and count.
- The choice stays. Dado the button turned on, Cuando the board is opened again in the same browser, Entonces what is
  archived still shows, and the button reads «Ocultar lo archivado».
- Nothing archived, no button. Dado a folder with no closed project and no archived area, Cuando the board opens,
  Entonces the menu has no button for the archived.

Through a function of the page: menuArchivado(areas, proyectos, ver), of the block between «// >>> archivado» and
«// <<< archivado» of view.html, which is extracted as text and run with node as pestanaAlCambiar in P25, on lists of
areas and projects written here. It returns {"boton", "grupos": [{"slug", "archivada", "proyectos": [{"id",
"cerrado"}]}]}. And the page read as text: without today's button («Mostrar áreas archivadas» / «Ocultar áreas
archivadas»), with the label «Archivado», «data-archivado» or «dataset.archivado», and the name menuArchivado outside
its block. The grey, the places on screen, that the page keeps the button's choice and that it survives closing and
opening the page are left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P41_what_is_archived.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lines_that_follow import *  # noqa: E402,F401,F403  (how a block of the page is extracted and run)

START_A, END_A = "// >>> archivado", "// <<< archivado"
SHOW, HIDE = "Mostrar lo archivado", "Ocultar lo archivado"
TODAYS_BUTTON = ("Mostrar áreas archivadas", "Ocultar áreas archivadas")   # the button the piece replaces

# The brief's folder. In the guide's order, the archived area goes first, to see that it moves to the end; and in
# ventas, the closed project goes first, to see that it moves behind the open one
# The archived area is so by its row in guia.md, which the generator gives in «archivada» (fix 9 of F13's review):
# the page no longer infers it from all its projects being closed
AREAS = [{"slug": "archivo", "nombre": "Archivo", "proyectos": ["archivo--feria"], "archivada": True},
         {"slug": "ventas", "nombre": "Ventas", "proyectos": ["ventas--campana", "ventas--portal"]}]
PROJECTS = [{"id": "archivo--feria", "area": "archivo", "nombre": "Feria 2025", "cerrado": True},
            {"id": "ventas--campana", "area": "ventas", "nombre": "Campaña", "cerrado": True},
            {"id": "ventas--portal", "area": "ventas", "nombre": "Portal", "cerrado": False}]
HIDDEN = [{"slug": "ventas", "archivada": False, "proyectos": [{"id": "ventas--portal", "cerrado": False}]}]
SHOWN = [{"slug": "ventas", "archivada": False,
          "proyectos": [{"id": "ventas--portal", "cerrado": False}, {"id": "ventas--campana", "cerrado": True}]},
         {"slug": "archivo", "archivada": True}]

# With nothing archived: two areas with open projects and (added) one with no projects, which is not archived
CLEAN_AREAS = [{"slug": "ventas", "nombre": "Ventas", "proyectos": ["ventas--portal", "ventas--campana"]},
               {"slug": "compras", "nombre": "Compras", "proyectos": ["compras--proveedores"]},
               {"slug": "nueva", "nombre": "Nueva", "proyectos": []}]
CLEAN_PROJECTS = [{"id": "ventas--portal", "area": "ventas", "nombre": "Portal", "cerrado": False},
                  {"id": "ventas--campana", "area": "ventas", "nombre": "Campaña", "cerrado": False},
                  {"id": "compras--proveedores", "area": "compras", "nombre": "Proveedores", "cerrado": False}]
CLEAN = [{"slug": "ventas", "archivada": False, "proyectos": [{"id": "ventas--portal", "cerrado": False},
                                                              {"id": "ventas--campana", "cerrado": False}]},
         {"slug": "compras", "archivada": False, "proyectos": [{"id": "compras--proveedores", "cerrado": False}]},
         {"slug": "nueva", "archivada": False, "proyectos": []}]


def menu(areas, projects, show, problems):
    before = len(problems)
    r = correr(START_A, END_A, "menuArchivado", [areas, projects, show], problems)
    if len(problems) > before:   # correr already said why it did not run
        return None
    if not isinstance(r, dict) or "boton" not in r or not isinstance(r.get("grupos"), list):
        problems.append(f"menuArchivado(...) returned {json.dumps(r, ensure_ascii=False)[:120]}, not {{\"boton\", \"grupos\"}}")
        return None
    return r


def shape(groups, expected):
    """Of each group, what the expected one looks at: slug and archivada; and the projects (id and cerrado) if the
    expected one carries them."""
    out = []
    for g, e in zip(groups, expected + [{}] * len(groups)):
        if not isinstance(g, dict):
            out.append(g)
            continue
        f = {"slug": g.get("slug"), "archivada": g.get("archivada")}
        if "proyectos" in e:
            ps = g.get("proyectos")
            f["proyectos"] = ([{"id": saca(p, "id"), "cerrado": saca(p, "cerrado")} for p in ps]
                              if isinstance(ps, list) else ps)
        out.append(f)
    return out


def same_groups(problems, what, r, expected):
    igual(problems, what, shape(r["grupos"], expected), expected)


def page():
    if not VISTA.is_file():
        raise flow.Montaje(f"the board's page is not at {VISTA}")
    return VISTA.read_text(encoding="utf-8", errors="replace")


def outside_the_block(text):
    """The page without the lines of the «archivado» block (with its two marks), if it carries it once; if not, whole."""
    lines = text.split("\n")
    starts = [i for i, l in enumerate(lines) if l.lstrip().startswith(START_A)]
    ends = [i for i, l in enumerate(lines) if l.lstrip().startswith(END_A)]
    if len(starts) == 1 and len(ends) == 1 and ends[0] > starts[0]:
        lines = lines[:starts[0]] + lines[ends[0] + 1:]
    return "\n".join(lines)


def scenarios(inf):
    # 1 · Hidden by default: with the button off, neither the archived area nor the closed project; the button says
    #     «Mostrar lo archivado (2)» (one archived area + one closed project of an active area). And the page no longer
    #     carries today's button, which this one replaces
    problems = []
    text = page()
    for old in TODAYS_BUTTON:
        if old in text:
            problems.append(f"the board's page still carries «{old}», today's button: the new one replaces it")
    r = menu(AREAS, PROJECTS, False, problems)
    if r is not None:
        igual(problems, "the button with what is archived hidden", r["boton"], f"{SHOW} (2)")
        same_groups(problems, "the menu with what is archived hidden", r, HIDDEN)
    # Added: the closed projects of the archived area do not count apart: with two, the button stays at (2)
    r = menu([dict(AREAS[0], proyectos=["archivo--feria", "archivo--expo"])] + AREAS[1:],
             PROJECTS + [{"id": "archivo--expo", "area": "archivo", "nombre": "Expo", "cerrado": True}], False, problems)
    if r is not None:
        igual(problems, "the button with an archived area of two projects", r["boton"], f"{SHOW} (2)")
    inf.escenario("Hidden by default", problems)

    # 2 · Shown, each one says what it is: the active area in its place, with the open one and then the closed one
    #     marked; the archived area at the end and marked. And the page carries the label «Archivado», the attribute
    #     data-archivado and the name menuArchivado outside its block. («Archivada» and «cerrado» are already in the page
    #     today: looking for them proves nothing)
    problems = []
    r = menu(AREAS, PROJECTS, True, problems)
    if r is not None:
        same_groups(problems, "the menu with what is archived shown", r, SHOWN)
    text = page()
    if "Archivado" not in text:
        problems.append("the board's page has no «Archivado» (the label of the group at the end)")
    if "data-archivado" not in text and "dataset.archivado" not in text:
        problems.append("the board's page has neither «data-archivado» nor «dataset.archivado» (the mark of what is archived)")
    if not re.search(r"\bmenuArchivado\b", outside_the_block(text)):
        problems.append("the board's page does not name menuArchivado outside its block: the menu does not use it")
    inf.escenario("Shown, each one says what it is", problems)

    # 3 · The choice stays: with show true, the button says «Ocultar lo archivado». That the page keeps the choice (the
    #     key «ver-archivadas», which it already uses today) and gets it back on opening is left to the verification
    problems = []
    r = menu(AREAS, PROJECTS, True, problems)
    if r is not None:
        igual(problems, "the button with what is archived shown", r["boton"], HIDE)
    inf.escenario("The choice stays", problems)

    # 4 · Nothing archived, no button: with the button off and on, boton is null and the menu carries everything as it
    #     is. Added: an area with no projects is not archived
    problems = []
    for show in (False, True):
        r = menu(CLEAN_AREAS, CLEAN_PROJECTS, show, problems)
        if r is not None:
            igual(problems, f"the button with nothing archived (ver {str(show).lower()})", r["boton"], None)
            same_groups(problems, f"the menu with nothing archived (ver {str(show).lower()})", r, CLEAN)
    # Added (fix 9 of F13's review): an area with all its projects closed that guia.md does not give as archived stays
    # in its place, active; its closed projects count as closed, not as an archived area
    closed_areas = [{"slug": "ventas", "nombre": "Ventas", "proyectos": ["ventas--campana"]}]
    closed_projects = [{"id": "ventas--campana", "area": "ventas", "nombre": "Campaña", "cerrado": True}]
    r = menu(closed_areas, closed_projects, False, problems)
    if r is not None:
        igual(problems, "the button with an active area of closed projects", r["boton"], f"{SHOW} (1)")
        same_groups(problems, "the menu with an active area of closed projects", r,
                    [{"slug": "ventas", "archivada": False, "proyectos": []}])
    inf.escenario("Nothing archived, no button", problems)


flow.principal("P41", scenarios)
