#!/usr/bin/env python3
"""P20 · The shared base without lines (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The base is a band with no lines. Given a data model with a «Flujo:» where two or more entities point to one outside
  the flow, When it opens, Then that entity is drawn in a band under the flow and no line reaches it.
- The relations to the base are still told. Given an entity with a relation to the base, When its window opens,
  Then the window lists that relation with its verb, and a note under the drawing says where they are.
- Any other relation keeps its line. Given a relation between two entities that are not the base, When the data model
  opens, Then its line is drawn with its verb.

Through F5's two entries: the board generator on P05_readers.py's sample root (the relations towards the base carry
"base": true) and the page's trazarDesarrollo(diseno), run with node as in P21_lines_that_follow.py (the band, the
lines, the verbs and the note). That the window lists the relation is left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P20_base_without_lines.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P21_lines_that_follow import *  # noqa: E402,F401,F403  (P05's sample, how the drawing is taken out and run, and P20's base)

RELATIONS = {
    "cliente": [{"con": "pedido", "tipo": "1:N"}],
    "pedido": [{"con": "producto", "tipo": "", "verbo": "lleva"}, {"con": "categoria", "tipo": "", "verbo": "de", "base": True}],
    "producto": [{"con": "categoria", "tipo": "", "verbo": "vive en", "base": True}],
    "categoria": [],
}


def relations(d, problems, expected):
    seen = por_clave(saca(d, "diseno", "entidades"), "nombre")
    for name, rels in expected.items():
        igual(problems, f"the relations of «{name}»", saca(seen, name, "relaciones"), rels)


def data_drawing(d, problems):
    """The tab's «Datos» drawing, with {title: id} of its boxes, or (None, {})."""
    t = trazar(saca(d, "diseno"), problems)
    v = dibujo(t, "datos", problems) if t is not None else None
    return v, (ids(v) if v is not None else {})


def scenarios(rep):
    # 1 · The base is a band with no lines: the relations towards categoria carry "base": true and the others do not
    #     carry the key; in the drawing, categoria is in the band and no line reaches it or leaves it
    problems = []
    d = pestana(*generar(CON_BASE), problems)
    if d is not None:
        relations(d, problems, RELATIONS)
        v, box = data_drawing(d, problems)
        if v is not None:
            base = box.get("categoria")
            band = v.get("banda")
            if base is None:
                problems.append("the «Datos» drawing has no box titled «categoria»")
            elif not isinstance(band, dict) or base not in (band.get("ids") or []):
                problems.append(f"«banda» is {json.dumps(band, ensure_ascii=False)[:120]}: categoria ({base}) is not in it")
            if base is not None:
                bad = [l for l in v["lineas"] if isinstance(l, dict) and base in (l.get("a"), l.get("b"))]
                if bad:
                    problems.append(f"{len(bad)} lines reach the base or leave it: "
                                    f"{json.dumps([(l.get('a'), l.get('b')) for l in bad], ensure_ascii=False)}")
        # and in P21's plugin-memoria sample, where the base, Project, points to Area: no line leaves it either
        d = pestana(*generar([con_muestra(MUESTRA_PLUGIN)]), problems)
        v, box = data_drawing(d, problems) if d is not None else (None, {})
        if v is not None:
            leaving = [l.get("b") for l in v["lineas"] if isinstance(l, dict) and box.get("Project") in (l.get("a"), l.get("b"))]
            if box.get("Project") is None or leaving:
                problems.append(f"plugin-memoria: the base, Project, has no box or has lines: {json.dumps(leaving)}")
    rep.escenario("The base is a band with no lines", problems)

    # 1b · Added: without a «Flujo:» line there is no base: no relation carries the «base» key and there is no band
    problems = []
    d = pestana(*generar(CON_BASE[:2]), problems)
    if d is not None:
        with_key = [e.get("nombre") for e in saca(d, "diseno", "entidades") or [] if isinstance(e, dict)
                    and any(isinstance(r, dict) and "base" in r for r in e.get("relaciones") or [])]
        if with_key:
            problems.append(f"without a «Flujo:» line, relations of {json.dumps(with_key, ensure_ascii=False)} carry the «base» key")
        v, _ = data_drawing(d, problems)
        if v is not None and v.get("banda") is not None:
            problems.append(f"without a «Flujo:» line, «banda» is {json.dumps(v.get('banda'), ensure_ascii=False)[:120]}, not null")
    rep.escenario("The base is a band with no lines (without «Flujo:» there is no base)", problems)

    # 2 · The relations to the base are still told: producto's carries its verb and "base": true, and the drawing
    #     carries a note that says where they are
    problems = []
    d = pestana(*generar(CON_BASE), problems)
    if d is not None:
        relations(d, problems, {"producto": RELATIONS["producto"]})
        v, _ = data_drawing(d, problems)
        if v is not None and (not isinstance(v.get("nota"), str) or not v["nota"].strip()):
            problems.append(f"the «nota» of the «Datos» drawing is {json.dumps(v.get('nota'), ensure_ascii=False)}: it does not "
                            "say where the relations to the base are")
    rep.escenario("The relations to the base are still told", problems)

    # 3 · Any other relation keeps its line: pedido → producto (lleva) has its line and its verb
    problems = []
    d = pestana(*generar(CON_BASE), problems)
    if d is not None:
        v, box = data_drawing(d, problems)
        if v is not None:
            a, b = box.get("pedido"), box.get("producto")
            if a is None or b is None:
                problems.append("the «Datos» drawing has no box titled «pedido» or «producto»")
            else:
                if not hay_linea(v, a, b):
                    problems.append("pedido → producto has no line in the drawing")
                if not any(isinstance(x, dict) and {x.get("a"), x.get("b")} == {a, b} and x.get("t") == "lleva"
                           for x in v["verbos"]):
                    problems.append(f"pedido → producto does not have its verb «lleva» in «verbos»: "
                                    f"{json.dumps(v['verbos'], ensure_ascii=False)[:160]}")
    rep.escenario("Any other relation keeps its line", problems)


flow.principal("P20", scenarios)
