#!/usr/bin/env python3
"""P17 · Components as a route (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The route is a row of arrows. Given «Componentes» with a line «Flujo: A → B → C», When the components open, Then
  A, B and C are drawn in a row with arrows in that order.
- External is told apart without colour alone. Given a component marked «Externo: sí», When the components open,
  Then it is drawn apart from the own ones by more than its colour.
- A connection to something unknown is said. Given a «Conecta con» that names a component the table does not have,
  When the components open, Then the rest is drawn and the tab names it.

Through F2's entry: the board generator on P05_readers.py's sample root, and what it writes in
desarrollo/ventas--portal.json: diseno.componentes[].externo and diseno.componentes_flujo (or null without a «Flujo:»
line). The drawing (the row, the arrows, how external is told apart beyond colour) is left for the verification:
RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P17_components_as_walk.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)

END_OF_COMPONENTS = "\n\n## Datos\n"   # what follows the «Componentes» table
DATA_FLOW = (DISENO, "\n\nDetalle: ventas/portal/entregables/datos-detalle.md",
             "\n\n**Flujo:** cliente → pedido → producto\n\nDetalle: ventas/portal/entregables/datos-detalle.md")
EXTERNAL = {"Tienda web": False, "API": False, "Motor de pagos": True, "Panel interno": False}


def with_flow(line):
    """The change that puts the «Flujo:» line in «Componentes», under the table."""
    return (DISENO, END_OF_COMPONENTS, "\n\n" + line + END_OF_COMPONENTS)


def with_external(panel_connects="API · Motor de pagos"):
    """The changes that add the «Externo» column to «Componentes»: «sí» in «Motor de pagos», empty in the others."""
    return [(DISENO, "| Componente | Qué hace | Dónde vive | Conecta con |\n|---|---|---|---|",
             "| Componente | Qué hace | Dónde vive | Externo | Conecta con |\n|---|---|---|---|---|"),
            (DISENO, "| muestra/portal:web | API |", "| muestra/portal:web | | API |"),
            (DISENO, "| muestra/portal:api | Motor de pagos |", "| muestra/portal:api | | Motor de pagos |"),
            (DISENO, "| muestra/portal:pagos | |", "| muestra/portal:pagos | sí | |"),
            (DISENO, "| muestra/portal:panel | API · Motor de pagos |", f"| muestra/portal:panel | | {panel_connects} |")]


def boxes(d, problems):
    """The four boxes of «Componentes», with what each connects to and whether it is external."""
    seen = por_clave(saca(d, "diseno", "componentes"), "nombre")
    igual(problems, "the components' boxes", sorted(seen), sorted(COMPONENTES))
    for name, connects in COMPONENTES.items():
        igual(problems, f"«Conecta con» of «{name}»", saca(seen, name, "conecta_con"), connects)
        igual(problems, f"«externo» of «{name}»", saca(seen, name, "externo"), EXTERNAL[name])


def route(d, problems, expected):
    des = saca(d, "diseno")
    if not isinstance(des, dict) or "componentes_flujo" not in des:
        problems.append("«diseno» does not carry «componentes_flujo»")
    else:
        igual(problems, "«componentes_flujo»", des["componentes_flujo"], expected)


def scenarios(rep):
    # 1 · The route is a row of arrows: «Flujo: Tienda web → API → Motor de pagos». «Datos» has its own «Flujo:»
    #     line, which is not the components' one
    problems = []
    d = pestana(*generar(with_external() + [with_flow("**Flujo:** Tienda web → API → Motor de pagos"), DATA_FLOW]), problems)
    if d is not None:
        route(d, problems, ["Tienda web", "API", "Motor de pagos"])
        boxes(d, problems)
    rep.escenario("The route is a row of arrows", problems)

    # 2 · External is told apart: «Motor de pagos» carries «sí» in «Externo»; the others, the cell empty. Without a
    #     «Flujo:» line in «Componentes», there is no route (null)
    problems = []
    d = pestana(*generar(with_external()), problems)
    if d is not None:
        boxes(d, problems)
        route(d, problems, None)
    rep.escenario("External is told apart, not only by colour", problems)

    # 3 · A connection to something unknown is said: with the new table («Externo» column and «Flujo:» line), «Panel
    #     interno» also connects with «Buzón», which is not there (the line, without bold and with «->»)
    problems = []
    d = pestana(*generar(with_external("API · Motor de pagos · Buzón")
                         + [with_flow("Flujo: Tienda web -> API -> Motor de pagos")]), problems)
    if d is not None:
        boxes(d, problems)
        route(d, problems, ["Tienda web", "API", "Motor de pagos"])
        if not any("Buzón" in t for t in avisos(d, "componentes")):
            problems.append(f"no warning of the «componentes» part names «Buzón»: "
                            f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("A connection to something unknown is said", problems)


flow.principal("P17", scenarios)
