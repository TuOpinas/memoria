#!/usr/bin/env python3
"""P61 · No state on the drawings (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- No state on the drawings. The boxes of those pages carry no state mark, and the pages load nothing from third parties.

Through the two pages drawings.py writes over the sample root of P05_readers.py, with the technical tables in
arquitectura.md and their column «Pieza» pointing to pieces that the sample's follow-up gives as «unida» and «en curso»:
their data (the JSON of <script type="application/json" id="datos">) and the file as text. That the drawing looks
without marks is left to the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P61_drawings_without_state.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares)
from P61_drawings_as_pages import embedded_data  # noqa: E402
import re  # noqa: E402

# The sample's technical tables with the column «Pieza» of the arquitectura.md template: P01 is «unida» and P02
# «en curso» in the sample's last follow-up
TABLES_WITH_PIECE = '''## Componentes
| Componente | Qué hace | Dónde vive | Conecta con | Pieza |
|---|---|---|---|---|
| Tienda web | La página donde el cliente pide | muestra/portal:web | API | P01 |
| API | Guarda y entrega los pedidos | muestra/portal:api | Motor de pagos | P02 |
| Motor de pagos | Cobra los pedidos | muestra/portal:pagos | | P03 |
| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos | base |

## Datos
| Entidad | Grupo | Qué es | Se relaciona con | Pieza |
|---|---|---|---|---|
| cliente | Ventas | Quien compra en la tienda | pedido (1:N) | P01 |
| pedido | Ventas | Lo que un cliente pide de una vez | producto (N:M) | P03 |
| producto | Catálogo | Lo que la tienda vende | categoria (N:1) | P01 |
| categoria | Catálogo | Un grupo de productos | | P02 |

## Conceptos
| Concepto | Significa | No es | Entidades |
|---|---|---|---|
| Pedido | Lo que un cliente compra de una vez | orden, carrito | pedido · cliente |
| Catálogo | Todo lo que la tienda vende | inventario | producto · categoria |

## Infraestructura
| Recurso | Tipo | Para qué | Proveedor | Cuenta | Ambiente | Conecta con | Pieza |
|---|---|---|---|---|---|---|---|
| Servidor web | corre | Sirve la tienda y la API | Nube | muestra | Prod | Base de datos | P01 |
| Base de datos | guarda | Guarda clientes, pedidos y productos | Nube | muestra | Prod | | P02 |
| Dominio | externo | La dirección de la tienda | Registrador | muestra | Prod | Servidor web | base |
'''
STATE_CLASSES = ("s-hecha", "s-en_curso", "s-pendiente")
STATE_WORDS = ("unida", "en curso")   # added: the states of the sample's follow-up
FROM_OUTSIDE = [("src=\"http", r"""\bsrc\s*=\s*["']?\s*https?:"""), ("src=\"//", r"""\bsrc\s*=\s*["']?\s*//"""),
                ("<link href=\"http", r"""<link\b[^>]*\bhref\s*=\s*["']?\s*(https?:|//)"""), ("@import", r"@import\b"),
                ("url(http", r"""url\(\s*["']?\s*(https?:|//)"""), ("fetch(", r"\bfetch\s*\("),
                ("XMLHttpRequest", r"XMLHttpRequest"), ("import(", r"(?<![\w.$])import\s*\(")]


def state_keys(x, trail="datos"):
    """The paths of the keys «estado» there are in x."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "estado":
                out.append(f"{trail}.{k}")
            out += state_keys(v, f"{trail}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += state_keys(v, f"{trail}[{i}]")
    return out


def scenarios(inf):
    problems = []
    if has_drawings(problems):
        r = root(without_technical_tables(), {ARCHITECTURE: architecture_md(TABLES_WITH_PIECE)})
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"drawings.py over ventas/portal exited with {rc}, not with 0: {last_lines(out + err)}")
        for path in (DATA_PAGE, ARCH_PAGE):
            p = r / path
            if rc != 0:
                break
            if not p.is_file():
                problems.append(f"drawings.py did not write {path}")
                continue
            t = p.read_text(encoding="utf-8", errors="replace")
            d = embedded_data(t)
            if d is None:
                problems.append(f"{path} does not carry its data in a <script type=\"application/json\" id=\"datos\"> that can be read")
            else:
                ce = state_keys(d)
                if ce:
                    problems.append(f"the data of {path} carry keys «estado»: {ce[:4]}")
                dump = json.dumps(d, ensure_ascii=False)
                for w in STATE_WORDS:
                    if re.search(r"\b" + re.escape(w) + r"\b", dump, re.I):
                        problems.append(f"the data of {path} say «{w}», a state of the follow-up")
            for c in STATE_CLASSES:
                if re.search(r"(?<![\w-])" + re.escape(c) + r"(?![\w-])", t):
                    problems.append(f"{path} has the state class «{c}»")
            for what, pattern in FROM_OUTSIDE:
                if re.search(pattern, t, re.I):
                    problems.append(f"{path} loads something from outside: it has «{what}»")
    inf.escenario("No state on the drawings", problems)


if __name__ == "__main__":
    flow.principal("P61", scenarios)
