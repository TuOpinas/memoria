#!/usr/bin/env python3
"""P61 · No state on the drawings (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- No state on the drawings. The boxes of those pages carry no state mark, and the pages load nothing from third parties.

Por las dos páginas que escribe dibujos.py sobre la raíz de muestra de P05_lectores.py, con las tablas técnicas en
arquitectura.md y su columna «Pieza» apuntando a piezas que el seguimiento de la muestra da como «unida» y «en curso»:
sus datos (el JSON de <script type="application/json" id="datos">) y el archivo como texto. Que el dibujo se vea sin
marcas queda para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P61_dibujos_sin_estado.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_pagina_de_arriba_abajo import *  # noqa: E402,F401,F403  (lo común de P61)
from P61_dibujos_como_paginas import datos_embebidos  # noqa: E402
import re  # noqa: E402

# Las tablas técnicas de la muestra con la columna «Pieza» de la plantilla de arquitectura.md: P01 está «unida» y P02
# «en curso» en el último seguimiento de la muestra
TABLAS_CON_PIEZA = '''## Componentes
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
CLASES_ESTADO = ("s-hecha", "s-en_curso", "s-pendiente")
PALABRAS_ESTADO = ("unida", "en curso")   # añadido: los estados del seguimiento de la muestra
DE_FUERA = [("src=\"http", r"""\bsrc\s*=\s*["']?\s*https?:"""), ("src=\"//", r"""\bsrc\s*=\s*["']?\s*//"""),
            ("<link href=\"http", r"""<link\b[^>]*\bhref\s*=\s*["']?\s*(https?:|//)"""), ("@import", r"@import\b"),
            ("url(http", r"""url\(\s*["']?\s*(https?:|//)"""), ("fetch(", r"\bfetch\s*\("),
            ("XMLHttpRequest", r"XMLHttpRequest"), ("import(", r"(?<![\w.$])import\s*\(")]


def claves_estado(x, camino="datos"):
    """Los caminos de las claves «estado» que haya en x."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            if k == "estado":
                out.append(f"{camino}.{k}")
            out += claves_estado(v, f"{camino}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            out += claves_estado(v, f"{camino}[{i}]")
    return out


def escenarios(inf):
    problemas = []
    if hay_dibujos(problemas):
        r = raiz(sin_tablas_tecnicas(), {ARQUITECTURA: arquitectura_md(TABLAS_CON_PIEZA)})
        rc, out, err = dibujos(r)
        if rc != 0:
            problemas.append(f"dibujos.py sobre ventas/portal salió con {rc}, no con 0: {ultimas(out + err)}")
        for ruta in (PAGINA_DATOS, PAGINA_ARQ):
            p = r / ruta
            if rc != 0:
                break
            if not p.is_file():
                problemas.append(f"dibujos.py no escribió {ruta}")
                continue
            t = p.read_text(encoding="utf-8", errors="replace")
            d = datos_embebidos(t)
            if d is None:
                problemas.append(f"{ruta} no lleva sus datos en un <script type=\"application/json\" id=\"datos\"> que se pueda leer")
            else:
                ce = claves_estado(d)
                if ce:
                    problemas.append(f"los datos de {ruta} llevan claves «estado»: {ce[:4]}")
                dump = json.dumps(d, ensure_ascii=False)
                for w in PALABRAS_ESTADO:
                    if re.search(r"\b" + re.escape(w) + r"\b", dump, re.I):
                        problemas.append(f"los datos de {ruta} dicen «{w}», un estado del seguimiento")
            for c in CLASES_ESTADO:
                if re.search(r"(?<![\w-])" + re.escape(c) + r"(?![\w-])", t):
                    problemas.append(f"{ruta} trae la clase de estado «{c}»")
            for que, patron in DE_FUERA:
                if re.search(patron, t, re.I):
                    problemas.append(f"{ruta} carga algo de fuera: trae «{que}»")
    inf.escenario("No state on the drawings", problemas)


if __name__ == "__main__":
    flujo.principal("P61", escenarios)
