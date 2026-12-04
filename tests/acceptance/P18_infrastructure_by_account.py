#!/usr/bin/env python3
"""P18 · Infrastructure by provider and account (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- One container per provider and account. Given two rows of «Infraestructura» with the same Proveedor and Cuenta, When
  the infrastructure opens, Then both are drawn inside one container labelled with the provider, the account and the
  environment.
- The old column still draws. Given a design with the old «Dónde» column, When the infrastructure opens, Then it is
  drawn one box per row and the tab says how to split it.
- An external service has its own container. Given a row whose provider is the customer's, such as its Drive, When the
  infrastructure opens, Then it is drawn in a container of its own.

Through F2's entry: the board generator on P05_readers.py's sample root, and what it writes in
desarrollo/ventas--portal.json: diseno.infraestructura[] with proveedor, cuenta and ambiente, and
diseno.infraestructura_contenedores (or null with the «Dónde» column). The drawing of the containers and their label is
left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P18_infrastructure_by_account.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)

OLD_TABLE = """| Pieza | Para qué | Dónde | Conecta con |
|---|---|---|---|
| Servidor web | Sirve la tienda y la API | Nube · producción | Base de datos |
| Base de datos | Guarda clientes, pedidos y productos | Nube · producción | |
| Dominio | La dirección de la tienda | Registrador · producción | Servidor web |
"""
HEADER = "| Pieza | Para qué | Proveedor | Cuenta | Ambiente | Conecta con |\n|---|---|---|---|---|---|\n"
ROWS = {   # name: (row, provider, account, environment)
    "Servidor web": ("| Servidor web | Sirve la tienda y la API | Nube | tienda-prod | producción | Base de datos |\n",
                     "Nube", "tienda-prod", "producción"),
    "Base de datos": ("| Base de datos | Guarda clientes, pedidos y productos | Nube | tienda-prod | producción | |\n",
                      "Nube", "tienda-prod", "producción"),
    "Dominio": ("| Dominio | La dirección de la tienda | Nube | cuenta-dominios | producción | Servidor web |\n",
                "Nube", "cuenta-dominios", "producción"),   # the same provider, another account: another container
    "Carpeta de comprobantes": ("| Carpeta de comprobantes | Guarda los comprobantes de pago | Google Drive | Drive de la tienda "
                                "(del cliente) | producción | |\n", "Google Drive", "Drive de la tienda (del cliente)",
                                "producción"),
}


def new_table(order):
    """The change that puts the «Infraestructura» table with Proveedor, Cuenta and Ambiente, with those rows in that order."""
    return (DISENO, OLD_TABLE, HEADER + "".join(ROWS[n][0] for n in order))


def containers(d, problems):
    """diseno.infraestructura_contenedores, with only the contract's four keys, or None with the reason why."""
    cs = saca(d, "diseno", "infraestructura_contenedores")
    if not isinstance(cs, list) or not all(isinstance(c, dict) for c in cs):
        problems.append(f"«infraestructura_contenedores» is {json.dumps(cs, ensure_ascii=False)}, not a list of containers")
        return None
    return [{k: c.get(k) for k in ("proveedor", "cuenta", "ambiente", "piezas")} for c in cs]


def pieces(d, problems, order, connects):
    """Each row is a piece with its provider, account, environment and what it connects to."""
    seen = por_clave(saca(d, "diseno", "infraestructura"), "nombre")
    igual(problems, "the infrastructure pieces", sorted(seen), sorted(order))
    for n in order:
        _, prov, account, env = ROWS[n]
        for field, expected in (("proveedor", prov), ("cuenta", account), ("ambiente", env), ("conecta_con", connects[n])):
            igual(problems, f"«{field}» of «{n}»", saca(seen, n, field), expected)


def scenarios(rep):
    # 1 · One container per provider and account: «Servidor web» and «Base de datos» share Nube and tienda-prod;
    #     «Dominio» is in Nube with another account, so it goes in another container
    problems = []
    order = ["Servidor web", "Base de datos", "Dominio"]
    d = pestana(*generar([new_table(order)]), problems)
    if d is not None:
        pieces(d, problems, order, INFRAESTRUCTURA)
        cs = containers(d, problems)
        if cs is not None:
            igual(problems, "the containers", cs,
                  [{"proveedor": "Nube", "cuenta": "tienda-prod", "ambiente": "producción", "piezas": ["Servidor web", "Base de datos"]},
                   {"proveedor": "Nube", "cuenta": "cuenta-dominios", "ambiente": "producción", "piezas": ["Dominio"]}])
        bad = [t for t in avisos(d, "infraestructura") if "Proveedor" in t]
        if bad:
            problems.append(f"with the new table, a warning asks to split by provider: {json.dumps(bad, ensure_ascii=False)}")
    rep.escenario("One container per provider and account", problems)

    # 2 · The old column still draws: the sample as it is, with «Dónde»
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        seen = por_clave(saca(d, "diseno", "infraestructura"), "nombre")
        igual(problems, "the infrastructure boxes", sorted(seen), sorted(INFRAESTRUCTURA))
        for name, connects in INFRAESTRUCTURA.items():
            igual(problems, f"«Conecta con» of «{name}»", saca(seen, name, "conecta_con"), connects)
        des = saca(d, "diseno")
        if not isinstance(des, dict) or "infraestructura_contenedores" not in des:
            problems.append("«diseno» does not carry «infraestructura_contenedores» (it must be null with the «Dónde» column)")
        elif des["infraestructura_contenedores"] is not None:
            problems.append(f"with the «Dónde» column, «infraestructura_contenedores» is "
                            f"{json.dumps(des['infraestructura_contenedores'], ensure_ascii=False)}, not null")
        if not any("Proveedor" in t for t in avisos(d, "infraestructura")):
            problems.append(f"no warning of the «infraestructura» part says how to split it («Proveedor»): "
                            f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
    rep.escenario("The old column still draws", problems)

    # 3 · An external service has its own container: «Carpeta de comprobantes» in the customer's Drive, put
    #     between the two Nube rows
    problems = []
    order = ["Servidor web", "Carpeta de comprobantes", "Base de datos", "Dominio"]
    connects = dict(INFRAESTRUCTURA, **{"Carpeta de comprobantes": []})
    d = pestana(*generar([new_table(order)]), problems)
    if d is not None:
        pieces(d, problems, order, connects)
        cs = containers(d, problems)
        if cs is not None:
            igual(problems, "the containers", cs,
                  [{"proveedor": "Nube", "cuenta": "tienda-prod", "ambiente": "producción", "piezas": ["Servidor web", "Base de datos"]},
                   {"proveedor": "Google Drive", "cuenta": "Drive de la tienda (del cliente)", "ambiente": "producción",
                    "piezas": ["Carpeta de comprobantes"]},
                   {"proveedor": "Nube", "cuenta": "cuenta-dominios", "ambiente": "producción", "piezas": ["Dominio"]}])
    rep.escenario("An external service has its own container", problems)


flow.principal("P18", scenarios)
