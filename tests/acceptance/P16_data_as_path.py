#!/usr/bin/env python3
"""P16 · The data model as a path (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The flow is one row, in its order. Given a design whose «Datos» has a line «Flujo: A → B → C», When the data model
  opens, Then A, B and C are drawn in one row, in that order.
- A relation carries its verb. Given a relation written with its verb, «Things (vive en)», When the data model opens,
  Then its line carries «vive en», not «N:1».
- Without a flow it is drawn as before. Given a design with no «Flujo:» line, When the data model opens, Then it is
  drawn as in 1.28.0 and the tab says what to add.
- An unknown entity in the flow is said. Given a «Flujo:» that names an entity «Datos» does not have, When the data
  model opens, Then the rest is drawn and the tab names it.

Through F2's entry: the board generator on P05_readers.py's sample root, and what it writes in
desarrollo/ventas--portal.json: diseno.entidades[].relaciones ({"con", "tipo"}, with «verbo» only if it carries one) and
diseno.datos_disposicion ({"flujo", "arriba", "abajo"}, or null without a «Flujo:» line). The drawing (the row, the lines,
the verb over the line) is left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P16_data_as_path.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)

DETAIL_LINE = "\n\nDetalle: ventas/portal/entregables/datos-detalle.md"
COMPONENTS_FLOW = (DISENO, "\n\n## Datos\n", "\n\n**Flujo:** Panel interno → Motor de pagos\n\n## Datos\n")


def with_flow(line):
    """The change that puts the «Flujo:» line in «Datos», under the table."""
    return (DISENO, DETAIL_LINE, "\n\n" + line + DETAIL_LINE)


def layout(d, problems):
    """diseno.datos_disposicion as a dict with its three lists, or None with the reason why."""
    lay = saca(d, "diseno", "datos_disposicion")
    if not isinstance(lay, dict) or any(not isinstance(lay.get(k), list) for k in ("flujo", "arriba", "abajo")):
        problems.append(f"«datos_disposicion» is {json.dumps(lay, ensure_ascii=False)}, not "
                        "{\"flujo\": [...], \"arriba\": [...], \"abajo\": [...]}")
        return None
    return lay


def split(problems, lay, expected):
    """Compares flujo, arriba and abajo, and that each entity of «Datos» is in exactly one of the three."""
    bad = [k for k in ("flujo", "arriba", "abajo") if not all(isinstance(x, str) for x in lay[k])]
    if bad:
        problems.append(f"{', '.join(bad)} of datos_disposicion are not lists of names: {json.dumps(lay, ensure_ascii=False)}")
        return
    for k in ("flujo", "arriba", "abajo"):
        igual(problems, f"«{k}» of datos_disposicion", lay.get(k) if k == "flujo" else sorted(lay.get(k)), expected[k])
    every = lay["flujo"] + lay["arriba"] + lay["abajo"]
    if sorted(every) != sorted(ENTIDADES):
        problems.append(f"flujo, arriba and abajo together are {json.dumps(sorted(every), ensure_ascii=False)}: each entity "
                        f"of «Datos» must be in exactly one ({json.dumps(sorted(ENTIDADES), ensure_ascii=False)})")


def no_flow_warning(d, problems):
    bad = [t for t in avisos(d, "datos") if "Flujo:" in t]
    if bad:
        problems.append(f"with the «Flujo:» line in place, a data warning asks to add it: {json.dumps(bad, ensure_ascii=False)}")


def entities_as_before(d, problems):
    """The four entities with their group, and each relation exactly as in 1.28.0 ({"con", "tipo"}, without «verbo»)."""
    seen = por_clave(saca(d, "diseno", "entidades"), "nombre")
    igual(problems, "the entities", sorted(seen), sorted(ENTIDADES))
    for name, (group, relations) in ENTIDADES.items():
        e = seen.get(name, {})
        igual(problems, f"the group of «{name}»", e.get("grupo"), group)
        igual(problems, f"the relations of «{name}»", e.get("relaciones"), relations)


def scenarios(rep):
    # 1 · The flow is one row, in its order: «Flujo: cliente → pedido → producto»; categoria, which only producto
    #     points to, goes above. «Componentes», earlier in the document, has its own «Flujo:» line, which is not the data one
    problems = []
    d = pestana(*generar([COMPONENTS_FLOW, with_flow("**Flujo:** cliente → pedido → producto")]), problems)
    if d is not None:
        lay = layout(d, problems)
        if lay is not None:
            split(problems, lay, {"flujo": ["cliente", "pedido", "producto"], "arriba": ["categoria"], "abajo": []})
        no_flow_warning(d, problems)
    rep.escenario("The flow is one row, in its order", problems)

    # 1b · Added: what is outside the flow and receives two arrows from the flow goes below. Flow «cliente → pedido»;
    #      cliente now relates to producto, so both cliente and pedido point to producto
    problems = []
    d = pestana(*generar([with_flow("**Flujo:** cliente → pedido"),
                          (DISENO, "| Quien compra en la tienda | pedido (1:N) |", "| Quien compra en la tienda | producto (N:M) |")]),
                problems)
    if d is not None:
        lay = layout(d, problems)
        if lay is not None:
            split(problems, lay, {"flujo": ["cliente", "pedido"], "arriba": ["categoria"], "abajo": ["producto"]})
    rep.escenario("The flow is one row, in its order (what receives two arrows goes below)", problems)

    # 2 · A relation carries its verb: «producto · categoria (vive en)»
    problems = []
    d = pestana(*generar([(DISENO, "| Lo que la tienda vende | categoria (N:1) |", "| Lo que la tienda vende | categoria (vive en) |")]),
                problems)
    if d is not None:
        seen = por_clave(saca(d, "diseno", "entidades"), "nombre")
        igual(problems, "the relations of «producto»", saca(seen, "producto", "relaciones"),
              [{"con": "categoria", "tipo": "", "verbo": "vive en"}])
        igual(problems, "the relations of «cliente», which only carries cardinality", saca(seen, "cliente", "relaciones"),
              [{"con": "pedido", "tipo": "1:N"}])
    rep.escenario("A relation carries its verb", problems)

    # 3 · Without a flow it is drawn as before: the sample as it is, without a «Flujo:» line
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        entities_as_before(d, problems)
        des = saca(d, "diseno")
        if not isinstance(des, dict) or "datos_disposicion" not in des:
            problems.append("«diseno» does not carry «datos_disposicion» (it must be null without a «Flujo:» line)")
        elif des["datos_disposicion"] is not None:
            problems.append(f"without a «Flujo:» line, «datos_disposicion» is "
                            f"{json.dumps(des['datos_disposicion'], ensure_ascii=False)}, not null")
        if not any("Flujo:" in t for t in avisos(d, "datos")):
            problems.append(f"no warning of the «datos» part says «Flujo:» is missing: "
                            f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("Without a flow it is drawn as before", problems)

    # 4 · An unknown entity in the flow is said: «envio» is not in «Datos» (the line, without bold and with «->»)
    problems = []
    d = pestana(*generar([with_flow("Flujo: cliente -> pedido -> envio -> producto")]), problems)
    if d is not None:
        entities_as_before(d, problems)
        lay = layout(d, problems)
        if lay is not None:
            split(problems, lay, {"flujo": ["cliente", "pedido", "producto"], "arriba": ["categoria"], "abajo": []})
        if not any("envio" in t for t in avisos(d, "datos")):
            problems.append(f"no warning of the «datos» part names «envio»: "
                            f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("An unknown entity in the flow is said", problems)


flow.principal("P16", scenarios)
