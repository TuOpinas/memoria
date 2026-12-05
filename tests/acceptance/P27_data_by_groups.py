#!/usr/bin/env python3
"""P27 · The data model by groups (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- Groups are stacked. Dado a design with a «Grupos» table and a «Grupo» on each entity, Cuando the tab opens, Entonces
  there is one container per group, in the table's order, with its entities inside, each with its name and its «En
  corto».
- The centre, and what stands apart. Dado one group with «Papel» `centro` and another with `aparte`, Cuando the tab
  opens, Entonces the first has a thick border, and the second is dashed with no line to or from it.
- Lines between groups and inside one. Dado a group with «Se relaciona con» and two related entities of one group,
  Cuando the tab opens, Entonces there is one line between the two containers with its verb and one between the two
  entities; a relation between entities of different groups is not drawn and is listed in each one's window.
- Colour and legend come from the groups. Dado three groups, Cuando the tab opens, Entonces each has its own colour, and
  the legend has a line per group with its «En corto».
- All relations, on demand. Dado the drawing by groups, Cuando «Todas las relaciones» is pressed, Entonces the drawing
  by flow of 1.29.1 is shown, and pressing again brings the groups back.
- Without the table, as today. Dado a design with no «Grupos» table, Cuando the tab opens, Entonces the data are drawn
  as in 1.29.1, with a warning that says what to add.
- An entity with no group is said. Dado an entity whose group is not in the table, Cuando the tab opens, Entonces it is
  drawn last, apart, and the tab warns which one it is.

Through F5's two inputs: the board's generator on P05_readers.py's sample root (diseno.grupos and the warnings) and the
page's trazarDesarrollo(diseno, opciones), run with node as in P21_lines_that_follow.py (mode, containers, boxes, lines,
verbs, legend and band of «datos»); the «Todas las relaciones» button, in the page read as text. That pressing it
changes the drawing and back, the real colours and thickness, and that an entity's window lists its relations with other
groups are left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P27_data_by_groups.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lines_that_follow import *  # noqa: E402,F401,F403  (P05's sample, how the layout is extracted and run)

BUTTON = 'data-accion="todas-las-relaciones"'
DATA_TABLE = """| Entidad | Grupo | Qué es | Se relaciona con |
|---|---|---|---|
| cliente | Ventas | Quien compra en la tienda | pedido (1:N) |
| pedido | Ventas | Lo que un cliente pide de una vez | producto (N:M) |
| producto | Catálogo | Lo que la tienda vende | categoria (N:1) |
| categoria | Catálogo | Un grupo de productos | |
"""

# The four-group sample: Enlaces relates, Cosas is the centre, Registro (below) updates it and Acceso stands apart.
# cosa → carpeta, of the same group; enlace → cosa and acto → cosa, of different groups. Acceso has a relation inside
# (permiso → persona) and one with Cosas, to see that no line touches it
GROUP_ENTITIES = [   # name, en corto, group, relations
    ("enlace", "une dos cosas", "Enlaces", "cosa (une)"),
    ("cosa", "lo que se trabaja", "Cosas", "carpeta (vive en)"),
    ("carpeta", "dónde vive", "Cosas", ""),
    ("acto", "un cambio", "Registro", "cosa (deja)"),
    ("persona", "quién entra", "Acceso", ""),
    ("permiso", "qué puede", "Acceso", "persona (de)"),
]
GROUPS = [   # name, en corto, role, relates to
    ("Enlaces", "lo que relaciona", "", "Cosas (une)"),
    ("Cosas", "con lo que se trabaja", "centro", ""),
    ("Registro", "lo que pasó", "", "Cosas (actualiza)"),
    ("Acceso", "quién puede", "aparte", "Cosas (protege)"),
]
GROUPS_JSON = [
    {"nombre": "Enlaces", "en_corto": "lo que relaciona", "papel": "", "relaciones": [{"con": "Cosas", "verbo": "une"}]},
    {"nombre": "Cosas", "en_corto": "con lo que se trabaja", "papel": "centro", "relaciones": []},
    {"nombre": "Registro", "en_corto": "lo que pasó", "papel": "", "relaciones": [{"con": "Cosas", "verbo": "actualiza"}]},
    {"nombre": "Acceso", "en_corto": "quién puede", "papel": "aparte", "relaciones": [{"con": "Cosas", "verbo": "protege"}]},
]
LOOSE = ("suelta", "sin grupo", "Huérfanos", "")


def with_groups(entities=GROUP_ENTITIES, groups=GROUPS):
    """The change that puts in «Datos» the group sample's entity table and, after it, the «Grupos» table."""
    t = "| Entidad | En corto | Grupo | Qué es | Se relaciona con |\n|---|---|---|---|---|\n"
    t += "".join(f"| {n} | {c} | {g} | La entidad {n} | {r} |\n".replace("|  |", "| |") for n, c, g, r in entities)
    t += "\n| Grupo | En corto | Papel | Se relaciona con |\n|---|---|---|---|\n"
    t += "".join(f"| {n} | {c} | {p} | {r} |\n".replace("|  |", "| |").replace("|  |", "| |") for n, c, p, r in groups)
    # without the «Detalle:» line, which would name each new entity in a mismatch warning (P10)
    return (DISENO, DATA_TABLE + "\nDetalle: ventas/portal/entregables/datos-detalle.md\n", t)


THREE = ([e for e in GROUP_ENTITIES if e[2] != "Acceso"], GROUPS[:3])


def lay_out_with(design, problems, options=None):
    """trazarDesarrollo(diseno) or trazarDesarrollo(diseno, opciones), run with node, or None with the reason (also
    if it returns null or nothing)."""
    if not isinstance(design, dict):
        if not shutil.which("node"):
            raise flow.Montaje("there is no node in the PATH: the page's layout is run with it")
        problems.append(f"«diseno» is {json.dumps(design, ensure_ascii=False)[:80]}: nothing to lay out")
        return None
    before = len(problems)
    t = correr(INICIO, FIN, "trazarDesarrollo", [design] if options is None else [design, options], problems)
    if t is None and len(problems) == before:
        problems.append("trazarDesarrollo(diseno" + ("" if options is None else ", opciones") + ") returned null or nothing")
        return None
    if t is not None and not isinstance(t, dict):
        problems.append(f"trazarDesarrollo returned {json.dumps(t, ensure_ascii=False)[:120]}, not an object")
        return None
    return t


def data_of(changes, problems, options=None):
    """(tab, diseno, drawing of «datos») of the sample with those changes; whatever is missing, None."""
    d = pestana(*generar(changes), problems)
    if d is None:
        return None, None, None
    dis = saca(d, "diseno")
    t = lay_out_with(dis, problems, options)
    v = dibujo(t, "datos", problems) if t is not None else None
    return d, dis, v


def mode(problems, v, expected, what="«datos»"):
    if v is not None and v.get("modo") != expected:
        problems.append(f"«modo» of {what} is {json.dumps(v.get('modo'))}, not «{expected}»")
        return False
    return v is not None


def inside(r, c):
    return (r[0] >= c[0] - TOL and r[1] >= c[1] - TOL and r[0] + r[2] <= c[0] + c[2] + TOL
            and r[1] + r[3] <= c[1] + c[3] + TOL)


def containers_by_id(v):
    return {c.get("id"): c for c in v["contenedores"] if isinstance(c, dict)}


def boxes_by_title(v):
    return {c.get("titulo"): c for c in v["cajas"] if isinstance(c, dict)}


def text_of(x):
    return " ".join(x) if isinstance(x, list) and all(isinstance(s, str) for s in x) else x


def lines_between(v, between):
    return [l for l in v["lineas"] if isinstance(l, dict) and l.get("entre") == between]


def scenarios(inf):
    # 1 · Groups are stacked: diseno.grupos as the table; in the drawing, mode «grupos», one container per group in the
    #     table's order and top to bottom, and each entity inside its own with its name and its «En corto»
    problems = []
    d, dis, v = data_of([with_groups()], problems)
    if dis is not None:
        if "grupos" not in dis:
            problems.append("«diseno» has no «grupos»")
        else:
            igual(problems, "«diseno.grupos»", dis["grupos"], GROUPS_JSON)
        bad = [t for t in avisos(d) if "Grupos" in t]
        if bad:   # Added: with the table there, no warning asks for it
            problems.append(f"with the «Grupos» table, a warning asks for it: {json.dumps(bad, ensure_ascii=False)}")
    if mode(problems, v, "grupos"):
        cs = [c for c in v["contenedores"] if isinstance(c, dict)]
        igual(problems, "the containers' «id», in order", [c.get("id") for c in cs], [g[0] for g in GROUPS])
        ys = [c.get("y") for c in cs]
        if not num(*ys) or any(b <= a for a, b in zip(ys, ys[1:])):
            problems.append(f"the containers' «y» do not grow in the table's order: {json.dumps(ys)}")
        by_id, box = containers_by_id(v), boxes_by_title(v)
        for n, short, g, _ in GROUP_ENTITIES:
            c = box.get(n)
            if c is None:
                problems.append(f"there is no box titled «{n}»")
                continue
            igual(problems, f"«grupo» of box «{n}»", c.get("grupo"), g)
            if "nombre" not in c or "corto" not in c:
                problems.append(f"box «{n}» has no «nombre» and «corto»")
            else:
                igual(problems, f"«nombre» of box «{n}», joined", text_of(c["nombre"]), n)
                igual(problems, f"«corto» of box «{n}», joined", text_of(c["corto"]), short)
            rc, rk = rect(c), rect(by_id.get(g))
            if rc is None or rk is None or not inside(rc, rk):
                problems.append(f"box «{n}» is not inside container «{g}»: {rc} in {rk}")
    inf.escenario("Groups are stacked", problems)

    # 2 · The centre, and what stands apart: thick only the one with role centro, dashed only the one apart; no line
    #     touches the container apart nor its boxes, though Acceso has a relation with Cosas and another inside
    problems = []
    d, dis, v = data_of([with_groups()], problems)
    if mode(problems, v, "grupos"):
        for c in v["contenedores"]:
            if not isinstance(c, dict):
                continue
            for k, which in (("papel", None), ("grueso", "centro"), ("discontinuo", "aparte")):
                if k not in c:
                    problems.append(f"container «{c.get('id')}» has no «{k}»")
                elif which is not None:
                    igual(problems, f"«{k}» of container «{c.get('id')}»", c[k], c.get("papel") == which)
            igual(problems, f"«papel» of container «{c.get('id')}»", c.get("papel"),
                  {g[0]: g[2] for g in GROUPS}.get(c.get("id")))
        box = ids(v)
        apart = {"Acceso", box.get("persona"), box.get("permiso")} - {None}
        bad = [(l.get("a"), l.get("b")) for l in v["lineas"] if isinstance(l, dict) and {l.get("a"), l.get("b")} & apart]
        if bad:
            problems.append(f"lines that touch the group apart or its boxes: {json.dumps(bad, ensure_ascii=False)}")
    inf.escenario("The centre, and what stands apart", problems)

    # 3 · Lines between groups and inside one: one between Enlaces and Cosas with «une» and one between Registro and
    #     Cosas with «actualiza»; one between cosa and carpeta with «vive en»; none between boxes of different groups
    #     (enlace → cosa, acto → cosa). The relation between different groups stays in the entities (the window lists
    #     it: verification)
    problems = []
    d, dis, v = data_of([with_groups()], problems)
    if dis is not None:
        rels = por_clave(saca(dis, "entidades"), "nombre")
        for n, to in (("enlace", "cosa"), ("acto", "cosa")):
            if not any(isinstance(r, dict) and r.get("con") == to for r in saca(rels, n, "relaciones") or []):
                problems.append(f"the relation «{n}» → «{to}» is no longer in «diseno.entidades»")
    if mode(problems, v, "grupos"):
        box, group_of = ids(v), {c.get("id"): c.get("grupo") for c in v["cajas"] if isinstance(c, dict)}
        for l in v["lineas"]:
            if not isinstance(l, dict) or l.get("entre") not in ("grupos", "cajas"):
                problems.append(f"a line does not say «entre»: «grupos» or «cajas»: {json.dumps(l, ensure_ascii=False)[:120]}")
            elif l["entre"] == "cajas" and (group_of.get(l.get("a")) != group_of.get(l.get("b")) or l.get("a") not in group_of):
                problems.append(f"the line between boxes {l.get('a')} → {l.get('b')} joins boxes of different groups")
        for a, b, between, verb in (("Enlaces", "Cosas", "grupos", "une"), ("Registro", "Cosas", "grupos", "actualiza"),
                                    (box.get("cosa"), box.get("carpeta"), "cajas", "vive en")):
            n = [l for l in lines_between(v, between) if {l.get("a"), l.get("b")} == {a, b}]
            if len(n) != 1:
                problems.append(f"between {a} and {b} there are {len(n)} lines «entre: {between}», not one")
            if not any(isinstance(x, dict) and {x.get("a"), x.get("b")} == {a, b} and x.get("t") == verb for x in v["verbos"]):
                problems.append(f"the line between {a} and {b} does not have its verb «{verb}» in «verbos»")
        for a, b in (("enlace", "cosa"), ("acto", "cosa")):
            if box.get(a) and box.get(b) and hay_linea(v, box[a], box[b]):
                problems.append(f"«{a}» → «{b}», of different groups, has a line")
        if v.get("banda", "falta") is not None:
            problems.append(f"«banda» is {json.dumps(v.get('banda', 'falta'), ensure_ascii=False)[:80]}, not null")
    inf.escenario("Lines between groups and inside one", problems)

    # 4 · Colour and legend come from the groups: with three groups, each container with a different colour and the
    #     legend with one entry per group and its «En corto»
    def colours_and_legend(groups, problems, v):
        if not mode(problems, v, "grupos"):
            return
        colours = [c.get("color") for c in v["contenedores"] if isinstance(c, dict)]
        if len(colours) != len(groups) or None in colours or len(set(map(str, colours))) != len(colours):
            problems.append(f"the containers' «color» are {json.dumps(colours)}: not a different one per group")
        legend = sorted((str(x.get("grupo")), str(x.get("texto"))) for x in v["leyenda"] if isinstance(x, dict))
        if legend != sorted((g[0], g[1]) for g in groups) or len(v["leyenda"]) != len(groups):
            problems.append(f"the legend is {json.dumps(v['leyenda'], ensure_ascii=False)}, not one entry per group with "
                            "its «En corto»")
    problems = []
    d, dis, v = data_of([with_groups(*THREE)], problems)
    colours_and_legend(THREE[1], problems, v)
    inf.escenario("Colour and legend come from the groups", problems)

    # 5 · All relations, on demand: with no options, mode «grupos»; with {"datos": "todas"}, mode «flujo» and the same
    #     drawing of «datos» as that of the same design without groups (that of 1.29.1, with its band and its lines);
    #     the page has the button
    problems = []
    d, dis, v = data_of([with_groups()], problems)
    mode(problems, v, "grupos")
    if dis is not None:
        t = lay_out_with(dis, problems, {"datos": "todas"})
        everything = dibujo(t, "datos", problems) if t is not None else None
        without = dict(dis, grupos=[])
        t = lay_out_with(without, problems)
        base = dibujo(t, "datos", problems) if t is not None else None
        if mode(problems, everything, "flujo", "«datos» with {\"datos\": \"todas\"}") and mode(problems, base, "flujo",
                                                                                              "«datos» without groups"):
            if everything != base:
                diff = sorted(k for k in set(everything) | set(base) if everything.get(k) != base.get(k))
                problems.append(f"with {{\"datos\": \"todas\"}}, the drawing of «datos» is not that of the flow of 1.29.1 "
                                f"(the same design without groups): {json.dumps(diff)} change")
            box = ids(everything)
            if box.get("enlace") and box.get("cosa") and not hay_linea(everything, box["enlace"], box["cosa"]):
                problems.append("with {\"datos\": \"todas\"}, «enlace» → «cosa» (different groups) has no line")
    if BUTTON not in page_text():
        problems.append(f"the board's page has no «{BUTTON}»: there is no «Todas las relaciones» button")
    inf.escenario("All relations, on demand", problems)

    # 6 · Without the table, as today: P05's sample as it is; diseno.grupos is [], a warning (of any part) names
    #     «Grupos», and «datos» is drawn in mode «flujo» with one box per entity and one line per relation
    problems = []
    d, dis, v = data_of([], problems)
    if dis is not None:
        if "grupos" not in dis:
            problems.append("«diseno» has no «grupos» (it has to be [])")
        else:
            igual(problems, "«diseno.grupos»", dis["grupos"], [])
        if not any("Grupos" in t for t in avisos(d)):
            problems.append(f"no warning names «Grupos»: avisos = "
                            f"{json.dumps(saca(d, 'avisos'), ensure_ascii=False)[:300]}")
    if mode(problems, v, "flujo"):
        names, pairs = filas(dis, "datos")
        box = ids(v)
        missing = [n for n in names if n not in box]
        if missing:
            problems.append(f"there is no box titled {json.dumps(missing, ensure_ascii=False)}")
        for a, b in pairs:
            if a in box and b in box and not hay_linea(v, box[a], box[b]):
                problems.append(f"«{a}» → «{b}» has no line")
    inf.escenario("Without the table, as today", problems)

    # 7 · An entity with no group is said: «suelta», of the group «Huérfanos», which is not in the table. A warning names
    #     it; its box carries group "", is in no container and stays below the last one
    problems = []
    d, dis, v = data_of([with_groups(GROUP_ENTITIES + [LOOSE])], problems)
    if d is not None and not any("suelta" in t for t in avisos(d)):
        problems.append(f"no warning names «suelta»: avisos = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)[:300]}")
    if mode(problems, v, "grupos"):
        c = boxes_by_title(v).get("suelta")
        rs = [rect(k) for k in v["contenedores"] if isinstance(k, dict)]
        if c is None:
            problems.append("there is no box titled «suelta»")
        else:
            igual(problems, "«grupo» of box «suelta»", c.get("grupo"), "")
            r = rect(c)
            if r is None or None in rs or not rs:
                problems.append(f"box «suelta» or the containers do not carry x, y, w, h: {r}, {rs}")
            else:
                if any(inside(r, k) or solapan(r, k) for k in rs):
                    problems.append(f"box «suelta» is inside a container or overlaps it: {r}")
                bottom = max(k[1] + k[3] for k in rs)
                if not r[1] > bottom:
                    problems.append(f"the «y» of box «suelta» ({r[1]}) does not pass the bottom edge of the last container "
                                    f"({bottom})")
    inf.escenario("An entity with no group is said", problems)


def page_text():
    # 2.0.0 (P61): the button goes with the drawing, in the data model's page (drawing.html), not in the board
    if not DIBUJO.is_file():
        raise flow.Montaje(f"the drawings' page is not at {DIBUJO}")
    return DIBUJO.read_text(encoding="utf-8", errors="replace")


flow.principal("P27", scenarios)
