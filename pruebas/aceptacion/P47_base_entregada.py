#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: los tres primeros escenarios, «base» en los dibujos (escenarios
aprobados: Juanjo Jiménez-Alfaro, 2026-11-29, en el plan).

- A box built before the plan is drawn as delivered. Dado a design whose «Datos», «Componentes» or «Infraestructura»
  has a row with «base» in its «Pieza» column (in «Infraestructura», beside «Recurso»), Cuando the Desarrollo tab shows
  the drawings, Entonces that box is drawn as delivered, its detail says it was built before the plan, and «base» is not
  named under the drawing as a piece the plan does not have.
- «base» needs no follow-up. Dado the same design and no follow-up entry yet, Cuando the drawings show, Entonces the
  «base» boxes are drawn as delivered and the boxes that name a plan's piece have no state, as today.
- «base» is read whatever its case. Dado a row whose «Pieza» says «Base» or « base », Cuando the drawings show,
  Entonces it is read as «base».

Por el generador del tablero sobre la raíz de muestra de P05_lectores.py, con la columna «Pieza» de P34 al final de
«Datos», «Componentes» e «Infraestructura» (en esta, la primera columna se llama «Recurso») y «base» en una fila de cada
tabla, y lo que escribe en desarrollo/ventas--portal.json: diseno.entidades[], diseno.componentes[] y
diseno.infraestructura[] con «pieza» y «estado», y diseno.piezas_desconocidas. Y la página del tablero (vista.html)
leída como texto: la frase del detalle «Se construyó antes del plan». Que la caja se dibuje como entregada (su borde y su
intensidad) y que el detalle lo diga en pantalla quedan para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P47_base_entregada.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_lectores import *  # noqa: E402,F401,F403  (la muestra, cómo se corre el generador y lo que dice la muestra: una sola copia)

VISTA = REPO / "plugins" / "memoria" / "skills" / "tablero" / "vista.html"
FRASE = "Se construyó antes del plan"
BASE, ENTREGADA = "base", "entregada"

# ---------- la columna «Pieza» de P34 al final de las tres tablas del diseño de la muestra ----------
# (P34_lo_construido_en_los_dibujos.py no se puede importar: corre sus escenarios al cargarse; esto es su tabla, tal cual)
# (parte del JSON, cabecera de la tabla, {nombre de la caja: (fila tal cual en la muestra, pieza)})
TABLAS = (
    ("entidades", "| Entidad | Grupo | Qué es | Se relaciona con |\n|---|---|---|---|", {
        "cliente": ("| cliente | Ventas | Quien compra en la tienda | pedido (1:N) |", "P01"),
        "pedido": ("| pedido | Ventas | Lo que un cliente pide de una vez | producto (N:M) |", "P03"),
        "producto": ("| producto | Catálogo | Lo que la tienda vende | categoria (N:1) |", "P02"),
        "categoria": ("| categoria | Catálogo | Un grupo de productos | |", ""),
    }),
    ("componentes", "| Componente | Qué hace | Dónde vive | Conecta con |\n|---|---|---|---|", {
        "Tienda web": ("| Tienda web | La página donde el cliente pide | muestra/portal:web | API |", "P01"),
        "API": ("| API | Guarda y entrega los pedidos | muestra/portal:api | Motor de pagos |", "P02"),
        "Motor de pagos": ("| Motor de pagos | Cobra los pedidos | muestra/portal:pagos | |", "P03"),
        "Panel interno": ("| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos |", ""),
    }),
    ("infraestructura", "| Pieza | Para qué | Dónde | Conecta con |\n|---|---|---|---|", {
        "Servidor web": ("| Servidor web | Sirve la tienda y la API | Nube · producción | Base de datos |", "P02"),
        "Base de datos": ("| Base de datos | Guarda clientes, pedidos y productos | Nube · producción | |", "P01"),
        "Dominio": ("| Dominio | La dirección de la tienda | Registrador · producción | Servidor web |", ""),
    }),
)
RECURSO = "| Recurso |"   # la primera columna de «Infraestructura» en un diseño con la columna del plan
# Las tres filas que en P34 van sin pieza llevan aquí «base», una por tabla
SIN_PIEZA = ("categoria", "Panel interno", "Dominio")


def con_pieza(otras):
    """Los cambios que ponen la columna «Pieza» al final de las tres tablas, y en «Infraestructura» llaman «Recurso» a
    la primera. otras = {nombre: celda} cambia la de una caja (la celda, tal cual, con sus espacios)."""
    cambios = []
    for parte, cabecera, filas in TABLAS:
        cab, sep = cabecera.split("\n")
        if parte == "infraestructura":
            cab = cab.replace("| Pieza |", RECURSO, 1)
        cambios.append((DISENO, cabecera, f"{cab} Pieza |\n{sep}---|"))
        for nombre, (fila, pieza) in filas.items():
            celda = otras.get(nombre, f" {pieza} ")
            cambios.append((DISENO, fila, f"{fila}{celda}|"))
    return cambios


# ---------- el seguimiento de la muestra ----------
ULTIMA = "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n| P01 | unida |\n| P02 | en curso |\n"
ANTERIOR = "## 2026-11-10\n| Pieza | Estado |\n|---|---|\n| P01 | en curso |\n| P02 | pendiente |\n| P03 | en curso |\n"
TRES = {"P01": "entregada", "P02": "en curso", "P03": "pendiente"}


def ultima(estados):
    """La última entrada de la muestra con estos estados ({pieza: estado})."""
    filas = "".join(f"| {p} | {e} |\n" for p, e in estados.items())
    return (SEGUIMIENTO, ULTIMA, "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n" + filas)


SIN_ENTRADAS = [(SEGUIMIENTO, ULTIMA, ""), (SEGUIMIENTO, ANTERIOR, "")]   # el archivo, con su cabecera y sin entradas


def caja(d, parte, nombre, problemas):
    dis = saca(d, "diseno")
    if not isinstance(dis, dict):
        problemas.append(f"«diseno» es {json.dumps(dis)}, no lo leído del diseño")
        return None
    c = por_clave(dis.get(parte), "nombre").get(nombre)
    if c is None:
        problemas.append(f"falta «{nombre}» en {parte}")
    return c


def cajas_base(d, problemas, celdas):
    """Cada caja cuya celda «Pieza» es una forma de «base» trae «pieza»: «base» y «estado»: «entregada»."""
    for parte, _, filas in TABLAS:
        for nombre in filas:
            if nombre not in celdas:
                continue
            c = caja(d, parte, nombre, problemas)
            if c is None:
                continue
            que = f"«{nombre}» ({parte}, «Pieza» {json.dumps(celdas[nombre], ensure_ascii=False)})"
            for k, v in (("pieza", BASE), ("estado", ENTREGADA)):
                if k not in c:
                    problemas.append(f"{que} no trae «{k}» (tiene que ser {json.dumps(v)})")
                else:
                    igual(problemas, f"«{k}» de {que}", c[k], v)


def cajas_del_plan(d, problemas, estados):
    """Las cajas que nombran una pieza del plan traen su pieza y el estado de esa pieza en la última entrada (null si no
    está en ella, o si no hay entrada)."""
    for parte, _, filas in TABLAS:
        for nombre, (_, pieza) in filas.items():
            if not pieza:
                continue
            c = caja(d, parte, nombre, problemas)
            if c is None:
                continue
            for k, v in (("pieza", pieza), ("estado", estados.get(pieza))):
                if k not in c:
                    problemas.append(f"«{nombre}» ({parte}) no trae «{k}» (tiene que ser {json.dumps(v, ensure_ascii=False)})")
                else:
                    igual(problemas, f"«{k}» de «{nombre}» ({parte})", c[k], v)


def base_no_desconocida(d, problemas):
    """«base», en ninguna forma, no está en diseno.piezas_desconocidas, que tiene que estar."""
    dis = saca(d, "diseno")
    if not isinstance(dis, dict) or "piezas_desconocidas" not in dis:
        problemas.append("«diseno» no trae «piezas_desconocidas»")
        return
    malas = [p for p in (dis["piezas_desconocidas"] or []) if isinstance(p, str) and p.strip().lower() == BASE]
    if malas:
        problemas.append(f"«piezas_desconocidas» nombra «base» como pieza que el plan no tiene: "
                         f"{json.dumps(dis['piezas_desconocidas'], ensure_ascii=False)}")


def en_pagina(problemas, frase):
    if not VISTA.is_file():
        raise flujo.Montaje(f"no está la página del tablero en {VISTA}")
    if frase not in VISTA.read_text(encoding="utf-8", errors="replace"):
        problemas.append(f"la página del tablero no tiene «{frase}», lo que dice el detalle de una caja «base»")


def escenarios(inf):
    base = {n: " base " for n in SIN_PIEZA}

    # 1 · Una caja construida antes del plan se dibuja como entregada: «base» en una fila de cada tabla, con la última
    #     entrada de P34 (P01 entregada, P02 en curso, P03 pendiente). Cada caja «base» trae «pieza»: «base» y «estado»:
    #     «entregada»; «base» no está en piezas_desconocidas; la página trae la frase del detalle. Añadido: las cajas que
    #     nombran una pieza del plan siguen con el estado de su pieza, como en P34
    problemas = []
    d = pestana(*generar(con_pieza(base) + [ultima(TRES)]), problemas)
    if d is not None:
        cajas_base(d, problemas, base)
        base_no_desconocida(d, problemas)
        cajas_del_plan(d, problemas, TRES)
    en_pagina(problemas, FRASE)
    inf.escenario("A box built before the plan is drawn as delivered", problemas)

    # 2 · «base» no necesita seguimiento: el mismo diseño, con el seguimiento sin entradas y sin el archivo. Las cajas
    #     «base», entregadas; las que nombran una pieza del plan, sin estado (null), como hoy
    for que, cambios, borrar in (("the follow-up has no entry", SIN_ENTRADAS, ()),
                                 ("no follow-up file", [], (SEGUIMIENTO,))):
        problemas = []
        d = pestana(*generar(con_pieza(base) + list(cambios), borrar), problemas)
        if d is not None:
            cajas_base(d, problemas, base)
            cajas_del_plan(d, problemas, {})
            base_no_desconocida(d, problemas)
        inf.escenario(f"«base» needs no follow-up ({que})", problemas)

    # 3 · «base» se lee en cualquier caja: «Base» en «Datos», « base » (con espacios de más) en «Componentes» y
    #     «BASE» en «Infraestructura». Cada una se lee como «base»: «pieza»: «base», «estado»: «entregada», y no está
    #     en piezas_desconocidas
    problemas = []
    formas = {"categoria": " Base ", "Panel interno": "    base   ", "Dominio": " BASE "}
    d = pestana(*generar(con_pieza(formas) + [ultima(TRES)]), problemas)
    if d is not None:
        cajas_base(d, problemas, formas)
        base_no_desconocida(d, problemas)
    inf.escenario("«base» is read whatever its case", problemas)


flujo.principal("P47", escenarios)
