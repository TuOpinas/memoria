#!/usr/bin/env python3
"""P28 · The system (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- One drawing instead of two. Dado a design whose «Infraestructura» has «Tipo», Cuando the tab opens, Entonces it shows
  «Arquitectura técnica» and no drawing of components.
- Frames and order. Dado pieces of two providers, Cuando the tab opens, Entonces each is inside the frame of its
  provider, account and environment, those that only call are on top and those that only receive at the bottom.
- Colour tells the type. Dado pieces of «Tipo» `corre`, `guarda` and `externo`, Cuando the tab opens, Entonces each type
  has its colour and the legend names the three.
- Components go inside their piece. Dado components with «Corre en» naming a piece, Cuando the tab opens, Entonces that
  piece's box lists their names, and its window shows their rows of the table.
- A verb on a line is optional. Dado a connection with a verb and one without, Cuando the tab opens, Entonces the first
  line carries it and the second is drawn bare.
- Without «Tipo», as today. Dado a design with no «Tipo» column, Cuando the tab opens, Entonces components and
  infrastructure are drawn as in 1.29.1, with a warning that says what to add.

Through F5's two inputs: the board's generator on P05_readers.py's sample root (diseno.sistema; tipo, componentes and
verbos of each infrastructure piece; corre_en of each component; the warnings) and the page's trazarDesarrollo(diseno),
run with node as in P21_lines_that_follow.py (the «sistema» drawing); the title «Arquitectura técnica», in the call that
titles the drawing's section, in the page read as text. That the view comes out with that title, the real colours and
what a piece's window shows are left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P28_the_system.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lines_that_follow import *  # noqa: E402,F401,F403  (P05's sample, how the layout is extracted and run)

TITLE = "Arquitectura técnica"
OLD_TABLE = """| Pieza | Para qué | Dónde | Conecta con |
|---|---|---|---|
| Servidor web | Sirve la tienda y la API | Nube · producción | Base de datos |
| Base de datos | Guarda clientes, pedidos y productos | Nube · producción | |
| Dominio | La dirección de la tienda | Registrador · producción | Servidor web |
"""
# Two providers (Nube and Banco), three containers, the three types; Dominio only calls, Base de datos and Pasarela only
# receive; Servidor web → Base de datos carries a verb and Servidor web → Pasarela does not
SYSTEM_PIECES = [   # name, type, provider, account, environment, connects with
    ("Dominio", "externo", "Nube", "cuenta-dominios", "producción", "Servidor web"),
    ("Servidor web", "corre", "Nube", "tienda-prod", "producción", "Base de datos (lee) · Pasarela"),
    ("Base de datos", "guarda", "Nube", "tienda-prod", "producción", ""),
    ("Pasarela", "externo", "Banco", "cuenta-tienda", "producción", ""),
]
CONNECTS = {"Dominio": ["Servidor web"], "Servidor web": ["Base de datos", "Pasarela"], "Base de datos": [], "Pasarela": []}
VERBS = {"Dominio": {}, "Servidor web": {"Base de datos": "lee"}, "Base de datos": {}, "Pasarela": {}}
COMPONENTS_IN = {"Servidor web": ["Tienda web", "API"], "Dominio": [], "Base de datos": [], "Pasarela": []}
RUNS_ON = {"Tienda web": "Servidor web", "API": "Servidor web", "Motor de pagos": "", "Panel interno": ""}
COMPONENT_ROWS = {"Tienda web": "| muestra/portal:web | API |", "API": "| muestra/portal:api | Motor de pagos |",
                  "Motor de pagos": "| muestra/portal:pagos | |", "Panel interno": "| muestra/portal:panel | API · Motor de pagos |"}


def with_type(types=None, runs_on=True):
    """The changes that put «Infraestructura» with «En corto» and «Tipo» (types = {piece: cell}, by default those of
    SYSTEM_PIECES) and, with runs_on, the «Corre en» column at the end of «Componentes»."""
    t = "| Pieza | En corto | Tipo | Para qué | Proveedor | Cuenta | Ambiente | Conecta con |\n" + "|---|" * 8
    t = t.replace("||", "|") + "\n"
    for n, kind, prov, account, env, to in SYSTEM_PIECES:
        cell = (types or {}).get(n, kind)
        t += f"| {n} | la pieza {n} | {cell} | Para {n} | {prov} | {account} | {env} | {to} |\n".replace("|  |", "| |")
    changes = [(DISENO, OLD_TABLE, t)]
    if runs_on:
        changes.append((DISENO, "| Componente | Qué hace | Dónde vive | Conecta con |\n|---|---|---|---|",
                        "| Componente | Qué hace | Dónde vive | Conecta con | Corre en |\n|---|---|---|---|---|"))
        changes += [(DISENO, row, f"{row} {RUNS_ON[n]} |".replace("|  |", "| |")) for n, row in COMPONENT_ROWS.items()]
    return changes


def system_of(changes, problems):
    """(tab, diseno, layout) of the sample with those changes; whatever is missing, None with the reason (also if
    trazarDesarrollo returns null or nothing)."""
    d = pestana(*generar(changes), problems)
    if d is None:
        return None, None, None
    dis = saca(d, "diseno")
    if not isinstance(dis, dict):
        problems.append(f"«diseno» is {json.dumps(dis, ensure_ascii=False)[:80]}")
        return d, None, None
    before = len(problems)
    t = correr(INICIO, FIN, "trazarDesarrollo", [dis], problems)
    if t is None and len(problems) == before:
        problems.append("trazarDesarrollo(diseno) returned null or nothing")
    if t is not None and not isinstance(t, dict):
        problems.append(f"trazarDesarrollo(diseno) returned {json.dumps(t, ensure_ascii=False)[:120]}, not an object")
        t = None
    return d, dis, t


def the_system(t, problems):
    """The layout's «sistema» drawing, with the shape of F5's, or None with the reason."""
    if t is None:
        return None
    if "sistema" not in t:
        problems.append("trazarDesarrollo(diseno) has no «sistema»")
        return None
    return dibujo(t, "sistema", problems)


def field(problems, what, row, k, expected):
    if not isinstance(row, dict):
        problems.append(f"{what} is missing")
    elif k not in row:
        problems.append(f"{what} has no «{k}» (it has to be {json.dumps(expected, ensure_ascii=False)})")
    else:
        igual(problems, f"«{k}» of {what}", row[k], expected)


def no_type_warning(d, problems):
    bad = [t for t in avisos(d) if "Tipo" in t]
    if bad:
        problems.append(f"with the «Tipo» column, a warning asks for it: {json.dumps(bad, ensure_ascii=False)}")


def scenarios(inf):
    # 1 · One drawing instead of two: diseno.sistema is true; the layout carries «sistema» and leaves componentes and
    #     infraestructura null; the page titles the drawing «Arquitectura técnica». Added: no warning asks for «Tipo»
    problems = []
    d, dis, t = system_of(with_type(), problems)
    if dis is not None:
        field(problems, "«diseno»", dis, "sistema", True)
        no_type_warning(d, problems)
    if the_system(t, problems) is not None:
        for k in ("componentes", "infraestructura"):
            if t.get(k, "falta") is not None:
                problems.append(f"with «Tipo», the layout's «{k}» is {json.dumps(t.get(k, 'falta'), ensure_ascii=False)[:80]}, "
                                "not null")
    # 2.0.0 (P61): the drawing and its title are in the architecture's page (drawing.html), not in the board
    if not DIBUJO.is_file():
        raise flow.Montaje(f"the drawings' page is not at {DIBUJO}")
    # the title in the call that titles the section, not in the help or a comment, which also name it
    if not any("seccion(" in l and f'"{TITLE}"' in l for l in DIBUJO.read_text(encoding="utf-8", errors="replace").splitlines()):
        problems.append(f"the architecture's page does not title its section «{TITLE}»: the view is not titled so")
    inf.escenario("One drawing instead of two", problems)

    # 2 · Frames and order: one container per provider, account and environment (three), each box inside only one,
    #     Servidor web and Base de datos in the same; Dominio, which only calls, higher than Base de datos and Pasarela,
    #     which only receive
    problems = []
    d, dis, t = system_of(with_type(), problems)
    v = the_system(t, problems)
    if v is not None:
        box = {c.get("titulo"): rect(c) for c in v["cajas"] if isinstance(c, dict)}
        frames = [rect(c) for c in v["contenedores"] if isinstance(c, dict)]
        if len(frames) != 3 or None in frames:
            problems.append(f"there are {len(frames)} containers (or without x, y, w, h), and the sample asks for three: "
                            "Nube · tienda-prod, Nube · cuenta-dominios and Banco · cuenta-tienda")
        else:
            where = {}
            for n, *_ in SYSTEM_PIECES:
                r = box.get(n)
                within = [i for i, m in enumerate(frames) if r is not None and r[0] >= m[0] - TOL and r[1] >= m[1] - TOL
                          and r[0] + r[2] <= m[0] + m[2] + TOL and r[1] + r[3] <= m[1] + m[3] + TOL]
                if len(within) != 1:
                    problems.append(f"box «{n}» is inside {len(within)} containers, not one")
                else:
                    where[n] = within[0]
            if len(where) == 4:
                if where["Servidor web"] != where["Base de datos"]:
                    problems.append("Servidor web and Base de datos, of Nube · tienda-prod · producción, go in different containers")
                if len({where["Servidor web"], where["Dominio"], where["Pasarela"]}) != 3:
                    problems.append("Dominio, Pasarela and Servidor web, of different accounts or providers, share a container")
        if all(box.get(n) is not None for n in ("Dominio", "Base de datos", "Pasarela")):
            for n in ("Base de datos", "Pasarela"):
                if not box["Dominio"][1] < box[n][1]:
                    problems.append(f"Dominio, which only calls, is not higher than «{n}», which only receives "
                                    f"(y {box['Dominio'][1]} and {box[n][1]})")
        else:
            problems.append(f"boxes are missing in «sistema»: there are {json.dumps(sorted(map(str, box)), ensure_ascii=False)}")
    inf.escenario("Frames and order", problems)

    # 3 · Colour tells the type: each piece with its type, in the generator and in the box; the legend, one entry per
    #     type of the drawing (the three), with text
    problems = []
    d, dis, t = system_of(with_type(), problems)
    if dis is not None:
        seen = por_clave(saca(dis, "infraestructura"), "nombre")
        for n, kind, *_ in SYSTEM_PIECES:
            field(problems, f"piece «{n}»", seen.get(n), "tipo", kind)
    v = the_system(t, problems)
    if v is not None:
        boxes = {c.get("titulo"): c for c in v["cajas"] if isinstance(c, dict)}
        for n, kind, *_ in SYSTEM_PIECES:
            field(problems, f"box «{n}» of «sistema»", boxes.get(n), "tipo", kind)
        legend = [x for x in v["leyenda"] if isinstance(x, dict)]
        if sorted(str(x.get("tipo")) for x in legend) != ["corre", "externo", "guarda"] or len(legend) != len(v["leyenda"]):
            problems.append(f"the legend of «sistema» is {json.dumps(v['leyenda'], ensure_ascii=False)}, not one entry per "
                            "type (corre, guarda, externo)")
        empty = [x.get("tipo") for x in legend if not isinstance(x.get("texto"), str) or not x["texto"].strip()]
        if empty:
            problems.append(f"in the legend of «sistema», types {json.dumps(empty)} have no text")
    inf.escenario("Colour tells the type", problems)

    # 3b · Added: an empty «Tipo» cell gives type ""
    problems = []
    d = pestana(*generar(with_type({"Base de datos": ""})), problems)
    if d is not None:
        seen = por_clave(saca(d, "diseno", "infraestructura"), "nombre")
        field(problems, "piece «Base de datos»", seen.get("Base de datos"), "tipo", "")
        field(problems, "piece «Servidor web»", seen.get("Servidor web"), "tipo", "corre")
    inf.escenario("Colour tells the type (empty cell)", problems)

    # 4 · Components go inside their piece: Tienda web and API run on Servidor web; the piece lists them in the order of
    #     «Componentes», in the generator and in its box
    problems = []
    d, dis, t = system_of(with_type(), problems)
    if dis is not None:
        seen = por_clave(saca(dis, "infraestructura"), "nombre")
        for n, comps in COMPONENTS_IN.items():
            field(problems, f"piece «{n}»", seen.get(n), "componentes", comps)
        seen = por_clave(saca(dis, "componentes"), "nombre")
        for n, on in RUNS_ON.items():
            field(problems, f"component «{n}»", seen.get(n), "corre_en", on)
    v = the_system(t, problems)
    if v is not None:
        boxes = {c.get("titulo"): c for c in v["cajas"] if isinstance(c, dict)}
        for n, comps in COMPONENTS_IN.items():
            field(problems, f"box «{n}» of «sistema»", boxes.get(n), "componentes", comps)
    inf.escenario("Components go inside their piece", problems)

    # 4b · Added: with «Tipo» and without the «Corre en» column, each component carries corre_en "" and no piece lists
    #      components
    problems = []
    d = pestana(*generar(with_type(runs_on=False)), problems)
    if d is not None:
        for n in RUNS_ON:
            field(problems, f"component «{n}»", por_clave(saca(d, "diseno", "componentes"), "nombre").get(n), "corre_en", "")
        for n in COMPONENTS_IN:
            field(problems, f"piece «{n}»", por_clave(saca(d, "diseno", "infraestructura"), "nombre").get(n), "componentes", [])
    inf.escenario("Components go inside their piece (without «Corre en»)", problems)

    # 5 · A verb on a line is optional: «Base de datos (lee)» carries a verb and «Pasarela» does not. conecta_con does
    #     not change shape and the verbs go in «verbos»; in the drawing, one line per connection (three) and a single
    #     verb, «lee»
    problems = []
    d, dis, t = system_of(with_type(), problems)
    if dis is not None:
        seen = por_clave(saca(dis, "infraestructura"), "nombre")
        for n in CONNECTS:
            field(problems, f"piece «{n}»", seen.get(n), "conecta_con", CONNECTS[n])
            field(problems, f"piece «{n}»", seen.get(n), "verbos", VERBS[n])
    v = the_system(t, problems)
    if v is not None:
        box = ids(v)
        pairs = [(a, b) for a, bs in CONNECTS.items() for b in bs]
        for a, b in pairs:
            if box.get(a) is None or box.get(b) is None or not hay_linea(v, box[a], box[b]):
                problems.append(f"«{a}» → «{b}» has no line in «sistema»")
        if len(v["lineas"]) != len(pairs):
            problems.append(f"«sistema» has {len(v['lineas'])} lines, and the sample has {len(pairs)} connections")
        vs = [(x.get("a"), x.get("b"), x.get("t")) for x in v["verbos"] if isinstance(x, dict)]
        if len(v["verbos"]) != 1 or not vs or {vs[0][0], vs[0][1]} != {box.get("Servidor web"), box.get("Base de datos")} \
                or vs[0][2] != "lee":
            problems.append(f"the verbs of «sistema» are {json.dumps(vs, ensure_ascii=False)}: there has to be only one, "
                            "«lee», on Servidor web → Base de datos")
    inf.escenario("A verb on a line is optional", problems)

    # 6 · Without «Tipo», as today: P05's sample as it is. diseno.sistema is false, the layout carries «sistema» null and
    #     the drawings of components and infrastructure of 1.29.1 (one box per row), and a warning (of any part) asks
    #     for «Tipo»
    problems = []
    d, dis, t = system_of([], problems)
    if dis is not None:
        field(problems, "«diseno»", dis, "sistema", False)
        if not any("Tipo" in x for x in avisos(d)):
            problems.append(f"no warning names «Tipo»: avisos = "
                            f"{json.dumps(saca(d, 'avisos'), ensure_ascii=False)[:300]}")
    if t is not None:
        if "sistema" not in t:
            problems.append("trazarDesarrollo(diseno) has no «sistema» (it has to be null without «Tipo»)")
        elif t["sistema"] is not None:
            problems.append(f"without «Tipo», «sistema» is {json.dumps(t['sistema'], ensure_ascii=False)[:80]}, not null")
        for view, rows in (("componentes", COMPONENTES), ("infraestructura", INFRAESTRUCTURA)):
            v = dibujo(t, view, problems)
            if v is not None:
                igual(problems, f"the boxes of «{view}»", sorted(ids(v)), sorted(rows))
    inf.escenario("Without «Tipo», as today", problems)


flow.principal("P28", scenarios)
