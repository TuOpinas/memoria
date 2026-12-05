#!/usr/bin/env python3
"""P11 · Components and infrastructure on the tab (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- Each diagram shows what connects to what. Given «Componentes» and «Infraestructura» with «Conecta con» filled, When
  their diagrams open, Then every row is a box and every connection a line between its two boxes.
- A connection to something unknown is said. Given a «Conecta con» that names something its table does not have, When
  the diagram opens, Then the rest is painted and the tab names it.

Through the single entry of F2's four pieces: the board generator on P05_readers.py's sample root, and what it
writes in desarrollo/ventas--portal.json. The drawing is left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P11_components_and_infrastructure.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)


def scenarios(rep):
    # 1 · Each diagram shows what connects to what: each row is a box, each connection goes between two boxes
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        for part, rows in (("componentes", COMPONENTES), ("infraestructura", INFRAESTRUCTURA)):
            seen = por_clave(saca(d, "diseno", part), "nombre")
            igual(problems, f"the boxes of {part}", sorted(seen), sorted(rows))
            for name, connects in rows.items():
                igual(problems, f"«Conecta con» of «{name}» ({part})", saca(seen, name, "conecta_con"), connects)
            for name, f in seen.items():
                for other in f.get("conecta_con") or []:
                    if other not in seen:
                        problems.append(f"the connection of «{name}» with «{other}» does not end in a box of {part}")
    rep.escenario("Each diagram shows what connects to what", problems)

    # 2 · A connection to something unknown is said: «Panel interno» connects with «Buzón», which is not in
    #     «Componentes», and «Dominio» with «CDN», which is not in «Infraestructura»
    problems = []
    changes = [(DISENO, "| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos |",
                "| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos · Buzón |"),
               (DISENO, "| Dominio | La dirección de la tienda | Registrador · producción | Servidor web |",
                "| Dominio | La dirección de la tienda | Registrador · producción | Servidor web · CDN |")]
    d = pestana(*generar(changes), problems)
    if d is not None:
        for part, rows, unknown, row in (("componentes", COMPONENTES, "Buzón", "Panel interno"),
                                         ("infraestructura", INFRAESTRUCTURA, "CDN", "Dominio")):
            seen = por_clave(saca(d, "diseno", part), "nombre")
            igual(problems, f"the boxes of {part}", sorted(seen), sorted(rows))
            for other in rows[row]:
                if other not in (saca(seen, row, "conecta_con") or []):
                    problems.append(f"the connection of «{row}» with «{other}», which does exist, is no longer painted")
            if not any(unknown in t for t in avisos(d, part)):
                problems.append(f"no warning of the «{part}» part names «{unknown}»: "
                                f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("A connection to something unknown is said", problems)


flow.principal("P11", scenarios)
