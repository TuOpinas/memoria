#!/usr/bin/env python3
"""P19 · Boxes that say what they are (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- A box carries its short line. Given a row of «Datos», «Componentes» or «Infraestructura» with «En corto», When its
  drawing opens, Then the box shows the name and, under it, that line.
- Without the column nothing changes. Given a design with no «En corto» column, When its drawings open, Then each
  box carries only its name and the tab does not warn.
- Colour tells the role. Given a drawing with boxes on the flow, a box that lines reach and none leave, and others,
  When it opens, Then the three kinds have different colours, and what is external goes with the others.
- The legend names the roles. Given a drawing with more than one colour, When it opens, Then a legend under it
  names each colour, and a box's window says its role in words.

Through F5's two entries: the first three, through the board generator on P05_readers.py's sample root (en_corto and
rol of each element of diseno.entidades, componentes and infraestructura); the fourth, through the page's
trazarDesarrollo(diseno), run with node as in P21_lines_that_follow.py (the legend). The colours and a box's window
saying its role are left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P19_boxes_that_speak.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lines_that_follow import *  # noqa: E402,F401,F403  (P05's sample, how the drawing is taken out and run, and P20's base)

PARTS = ("entidades", "componentes", "infraestructura")

# «En corto» in another position in each section: second in «Datos», last in «Componentes», third in «Infraestructura»
SHORT = {
    "entidades": {"cliente": "Quien compra", "pedido": "Una compra", "producto": "Lo que se vende", "categoria": ""},
    "componentes": {"Tienda web": "Donde se pide", "API": "Guarda pedidos", "Motor de pagos": "Cobra",
                    "Panel interno": ""},
    "infraestructura": {"Servidor web": "Sirve todo", "Base de datos": "", "Dominio": "La dirección"},
}
WITH_SHORT = (
    [(DISENO, "| Entidad | Grupo | Qué es | Se relaciona con |\n|---|---|---|---|",
      "| Entidad | En corto | Grupo | Qué es | Se relaciona con |\n|---|---|---|---|---|")]
    + [(DISENO, f"| {n} | {g} |", f"| {n} | {SHORT['entidades'][n]} | {g} |") for n, (g, _) in ENTIDADES.items()]
    + [(DISENO, "| Componente | Qué hace | Dónde vive | Conecta con |\n|---|---|---|---|",
        "| Componente | Qué hace | Dónde vive | Conecta con | En corto |\n|---|---|---|---|---|")]
    + [(DISENO, f"| muestra/portal:{d} | {c} |".replace("|  |", "| |"),
        f"| muestra/portal:{d} | {c} | {SHORT['componentes'][n]} |".replace("|  |", "| |"))
       for n, d, c in (("Tienda web", "web", "API"), ("API", "api", "Motor de pagos"), ("Motor de pagos", "pagos", ""),
                       ("Panel interno", "panel", "API · Motor de pagos"))]
    + [(DISENO, "| Pieza | Para qué | Dónde | Conecta con |\n|---|---|---|---|",
        "| Pieza | Para qué | En corto | Dónde | Conecta con |\n|---|---|---|---|---|")]
    + [(DISENO, f"| {n} | {p} |", f"| {n} | {p} | {SHORT['infraestructura'][n]} |")
       for n, p in (("Servidor web", "Sirve la tienda y la API"), ("Base de datos", "Guarda clientes, pedidos y productos"),
                    ("Dominio", "La dirección de la tienda"))])

# The three roles: «Componentes» with «Externo» and «Flujo: Tienda web → API»; Motor de pagos is external; Buzón receives
# and sends nothing; Panel interno sends lines without being on the flow. «Datos» with P20's base. The infrastructure, without «Flujo:»
WITH_ROLES = CON_BASE + [
    (DISENO, "| Componente | Qué hace | Dónde vive | Conecta con |\n|---|---|---|---|",
     "| Componente | Qué hace | Dónde vive | Externo | Conecta con |\n|---|---|---|---|---|"),
    (DISENO, "| muestra/portal:web | API |", "| muestra/portal:web | | API |"),
    (DISENO, "| muestra/portal:api | Motor de pagos |", "| muestra/portal:api | | Motor de pagos |"),
    (DISENO, "| muestra/portal:pagos | |", "| muestra/portal:pagos | sí | |"),
    (DISENO, "| muestra/portal:panel | API · Motor de pagos |\n",
     "| muestra/portal:panel | | API · Motor de pagos · Buzón |\n| Buzón | Recibe los avisos | muestra/portal:buzon | | |\n"),
    (DISENO, "\n\n## Datos\n", "\n\n**Flujo:** Tienda web → API\n\n## Datos\n")]
ROLES = {
    "componentes": {"Tienda web": "flujo", "API": "flujo", "Motor de pagos": "resto", "Panel interno": "resto",
                    "Buzón": "destino"},
    "entidades": {"cliente": "flujo", "pedido": "flujo", "producto": "flujo", "categoria": "resto"},
    "infraestructura": {"Servidor web": "flujo", "Base de datos": "destino", "Dominio": "flujo"},
}
# For the legend: the same, with the infrastructure without connections (all «resto»: one single colour)
WITH_ONE_COLOUR = WITH_ROLES + [(DISENO, "| Nube · producción | Base de datos |", "| Nube · producción | |"),
                            (DISENO, "| Registrador · producción | Servidor web |", "| Registrador · producción | |")]


def elements(d, part):
    return por_clave(saca(d, "diseno", part), "nombre")


def no_short_warning(d, problems):
    bad = [t for t in avisos(d) if "En corto" in t]
    if bad:
        problems.append(f"a warning mentions «En corto»: {json.dumps(bad, ensure_ascii=False)}")


def scenarios(rep):
    # 1 · A box carries its short line: each row of the three sections carries its «En corto» (empty where the cell is)
    problems = []
    d = pestana(*generar(WITH_SHORT), problems)
    if d is not None:
        for part, shorts in SHORT.items():
            seen = elements(d, part)
            for name, short in shorts.items():
                if name not in seen:
                    problems.append(f"«{name}» is missing in {part}")
                else:
                    igual(problems, f"«en_corto» of «{name}» ({part})", seen[name].get("en_corto"), short)
    rep.escenario("A box carries its short line", problems)

    # 2 · Without the column nothing changes: the sample as it is; each element with en_corto "" and no «En corto» warning
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        for part in PARTS:
            seen = elements(d, part)
            if not seen:
                problems.append(f"there are no elements in {part}")
            for name, e in seen.items():
                if "en_corto" not in e:
                    problems.append(f"«{name}» ({part}) does not carry «en_corto» (it must be \"\")")
                else:
                    igual(problems, f"«en_corto» of «{name}» ({part})", e["en_corto"], "")
        no_short_warning(d, problems)
    rep.escenario("Without the column nothing changes", problems)

    # 3 · Colour tells the role: in «Componentes» there are all three (flujo, destino and resto) and the external one
    #     goes with the rest. Added: the same in «Datos» (the base is resto) and in the infrastructure, which has no «Flujo:»
    problems = []
    d = pestana(*generar(WITH_ROLES), problems)
    if d is not None:
        for part, roles in ROLES.items():
            seen = elements(d, part)
            for name, role in roles.items():
                igual(problems, f"«rol» of «{name}» ({part})", saca(seen, name, "rol"), role)
        distinct = {saca(elements(d, "componentes"), n, "rol") for n in ROLES["componentes"]}
        if distinct != {"flujo", "destino", "resto"}:
            problems.append(f"the components' roles are {json.dumps(sorted(map(str, distinct)))}, not all three")
    rep.escenario("Colour tells the role", problems)

    # 4 · The legend names the roles: in each drawing with more than one role, one entry per role with text; with only
    #     one (the infrastructure without connections, all «resto»), empty
    problems = []
    d = pestana(*generar(WITH_ONE_COLOUR), problems)
    if d is not None:
        t = trazar(saca(d, "diseno"), problems)
        if t is not None:
            for view, how_many in (("componentes", 3), ("datos", 2), ("infraestructura", 1)):
                v = dibujo(t, view, problems)
                if v is None:
                    continue
                roles = {c.get("rol") for c in v["cajas"] if isinstance(c, dict)}
                if len(roles) != how_many:
                    problems.append(f"the boxes of «{view}» have {len(roles)} roles ({json.dumps(sorted(map(str, roles)))}), "
                                    f"and the sample asks for {how_many}")
                legend = [x for x in v["leyenda"] if isinstance(x, dict)]
                if len(roles) <= 1:
                    if v["leyenda"]:
                        problems.append(f"«{view}» has one single colour and its legend is not empty: "
                                        f"{json.dumps(v['leyenda'], ensure_ascii=False)}")
                    continue
                if sorted(str(x.get("rol")) for x in legend) != sorted(map(str, roles)) or len(legend) != len(v["leyenda"]):
                    problems.append(f"the legend of «{view}» is {json.dumps(v['leyenda'], ensure_ascii=False)}, and it does not "
                                    f"carry one entry per role of the drawing ({json.dumps(sorted(map(str, roles)))})")
                empty = [x.get("rol") for x in legend if not isinstance(x.get("texto"), str) or not x["texto"].strip()]
                if empty:
                    problems.append(f"in the legend of «{view}», the roles {json.dumps(empty)} have no text")
    rep.escenario("The legend names the roles", problems)


flow.principal("P19", scenarios)
