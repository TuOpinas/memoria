#!/usr/bin/env python3
"""P10 · Data model on the tab (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The entities are drawn with their relations. Given a design whose «Datos» has entities in two groups with relations
  between them, When the tab's data model opens, Then every entity shows inside its group and every relation as a
  line between its two entities.
- An entity shows its detail and its concepts. Given a `Detalle:` line that points to a document with a row for that
  entity, and two concepts that name it, When the entity is clicked, Then that row's detail and the two concepts show.
- A mismatch is said, not hidden. Given an entity of the design with no row in the detail document, and a row there that
  the design lacks, When the data model opens, Then everything is painted and the tab names both.

Through the single entry of F2's four pieces: the board generator on P05_readers.py's sample root, and what it
writes in desarrollo/ventas--portal.json. The drawing and the click are left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P10_data_model.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)


def scenarios(rep):
    # 1 · The entities are drawn with their relations: each in its group (two groups), each relation between two
    #     entities that exist
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        seen = por_clave(saca(d, "diseno", "entidades"), "nombre")
        igual(problems, "the entities", sorted(seen), sorted(ENTIDADES))
        for name, (group, relations) in ENTIDADES.items():
            e = seen.get(name, {})
            igual(problems, f"the group of «{name}»", e.get("grupo"), group)
            igual(problems, f"the relations of «{name}»", e.get("relaciones"), relations)
        for name, e in seen.items():
            for r in e.get("relaciones") or []:
                if saca(r, "con") not in seen:
                    problems.append(f"the relation of «{name}» with {saca(r, 'con')!r} does not end in an entity")
    rep.escenario("The entities are drawn with their relations", problems)

    # 2 · An entity shows its detail and its concepts: «cliente» has a row in the «Detalle:» document and two
    #     concepts name it (Pedido and Cliente frecuente)
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        client = por_clave(saca(d, "diseno", "entidades"), "nombre").get("cliente")
        if client is None:
            problems.append("the entity «cliente» is missing")
        else:
            detail = client.get("detalle")
            expected = {"Campos": "nombre, correo, teléfono", "Dónde se guarda": "tabla clientes"}
            if not isinstance(detail, dict) or any(detail.get(k) != v for k, v in expected.items()):
                problems.append(f"the detail of «cliente» is {json.dumps(detail, ensure_ascii=False)}, and its row in "
                                f"{DETALLE} says {json.dumps(expected, ensure_ascii=False)}")
            igual(problems, "the concepts of «cliente»", sorted(c for c in client.get("conceptos") or [] if isinstance(c, str)),
                  sorted(["Pedido", "Cliente frecuente"]))
    rep.escenario("An entity shows its detail and its concepts", problems)

    # 3 · A mismatch is said, not hidden: «factura» is in the design and not in the detail; «envio», the other way round
    problems = []
    changes = [(DISENO, "| categoria | Catálogo | Un grupo de productos | |\n",
                "| categoria | Catálogo | Un grupo de productos | |\n"
                "| factura | Ventas | El comprobante de un pedido | pedido (1:1) |\n"),
               (DETALLE, "| categoria | nombre | tabla categorias |\n",
                "| categoria | nombre | tabla categorias |\n| envio | dirección, fecha | tabla envios |\n")]
    d = pestana(*generar(changes), problems)
    if d is not None:
        igual(problems, "the entities", sorted(por_clave(saca(d, "diseno", "entidades"), "nombre")),
              sorted(list(ENTIDADES) + ["factura"]))
        data_warnings = avisos(d, "datos")
        of_invoice = [i for i, t in enumerate(data_warnings) if "factura" in t]
        of_shipping = [i for i, t in enumerate(data_warnings) if "envio" in t]
        if not of_invoice:
            problems.append("no warning of the «datos» part names «factura», the entity without detail")
        if not of_shipping:
            problems.append("no warning of the «datos» part names «envio», the row the design does not have")
        if of_invoice and of_shipping and set(of_invoice) == set(of_shipping) and len(of_invoice) == 1:
            problems.append("the two mismatches go in one single warning, not in two")
        if problems:
            problems.append(f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("A mismatch is said, not hidden", problems)


flow.principal("P10", scenarios)
