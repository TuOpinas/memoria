#!/usr/bin/env python3
"""P44 · Verifications whatever the case of their name (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-28, en el plan).

- A name in lower case. Dado P07 `unida` and `taller/verificacion-p07-2026-11-28.md`, Cuando the follow-up runs,
  Entonces point 6 lists that verification.
- A report that covers several pieces counts for each. Dado `taller/verificacion-P06-P07-2026-11-28.md` and P06 and P07
  `unida`, Cuando the follow-up runs, Entonces that verification is listed once, for the merged pieces.
- A piece with a longer identifier does not count. Dado P07 `unida` and only `taller/verificacion-P070-2026-11-28.md`,
  Cuando the follow-up runs, Entonces point 6 lists no verification for P07.

Por el contrato del encargo (campo 3, decisión #2026-11-27-15): «el seguimiento corre» es recoger_github.py con el `gh`
falso de P06_seguimiento_por_script.py y, sobre su salida, seguimiento.py --json contra la raíz de muestra de P05, a cuyo
plan la prueba añade P06 y P07 (en F2) y en cuyo taller/ del proyecto escribe los informes de verificación. La prueba
mira «verificaciones» del JSON: los nombres de archivo de taller/ que el punto 6 cita como verificaciones de las piezas
unidas, sin repetir, en su orden. Y, con --guardar, que en la entrada guardada, entre la línea que empieza por «6. Pasos a
Prod» y la siguiente que empieza por «7.», sale el nombre de archivo de cada verificación, y no el de los que no cuentan: solo esos
identificadores (decisión de Juanjo Jiménez-Alfaro); cómo se lee la línea queda para la verificación. Cómo se lee cada
escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P44_verificaciones_sin_mayusculas.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P06_seguimiento_por_script import (flujo, PLAN, github, pr, raiz, recoger, seguir,  # noqa: E402
                                        estados_son, es)
from P43_release_sin_si import punto6, nombra  # noqa: E402  (el punto 6 de la entrada guardada)

TALLER = "ventas/portal/taller"

# P06 y P07 en el plan de la muestra, en F2, con un escenario aprobado cada una
CON_P06_P07 = [
    (PLAN, "| P03 | Pedir y pagar en línea |\n",
     "| P03 | Pedir y pagar en línea |\n| P06 | Ver el estado del pedido |\n| P07 | Cancelar un pedido |\n"),
    (PLAN, "| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |\n",
     "| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |\n"
     "| P06 · Estado del pedido | F2 | El cliente ve en qué estado está su pedido |\n"
     "| P07 · Cancelar un pedido | F2 | El cliente cancela un pedido aún no preparado |\n"),
    (PLAN, "  Entonces el pedido queda registrado como pagado\n",
     "  Entonces el pedido queda registrado como pagado\n\n"
     "### P06 · Estado del pedido\nAprobó: Ana Pérez, 2026-11-14\n\n"
     "- **Se ve el estado**\n  Dado un pedido pagado\n  Cuando el cliente lo abre\n  Entonces ve que está pagado\n\n"
     "### P07 · Cancelar un pedido\nAprobó: Ana Pérez, 2026-11-14\n\n"
     "- **Un pedido sin preparar se cancela**\n  Dado un pedido pagado y sin preparar\n  Cuando el cliente lo cancela\n"
     "  Entonces el pedido queda cancelado\n"),
]

VERIFICACION = "# Verificación\n\nInforme de verificación de muestra.\n"


# P01, unida en la muestra, también en la lista de GitHub: sin ella P01 queda «sin comprobar», la lista no está completa
# y el seguimiento no se guarda
P01_UNIDA = pr(21, "P01 · Lista de productos", "2026-11-17T10:00:00Z")


def pieza(n, ident, unido):
    return pr(n, f"{ident} · Pedido {ident}", unido, [f"src/{ident.lower()}.py"])


def verificaciones(problemas, archivos, unidas, estados, esperadas):
    """El seguimiento guardado con las piezas unidas que se piden (pull requests «Pxx · …») y estos informes en taller/:
    comprueba los estados, que el punto 6 de la entrada guardada nombra los archivos de «esperadas» y ninguno de los
    demás, y devuelve «verificaciones» del JSON, cada una por su nombre de archivo; None si no lo hay."""
    r = raiz(CON_P06_P07, {f"{TALLER}/{a}": VERIFICACION for a in archivos})
    datos, ruta = recoger(problemas, github([P01_UNIDA] + [pieza(60 + i, p, f"2026-11-2{i}T10:00:00Z")
                                                           for i, p in enumerate(unidas)]))
    if datos is None:
        return None
    rc, j = seguir(problemas, r, ruta, guardar=True)
    que = f"con {', '.join(unidas)} unida(s) y {', '.join(archivos)} en taller/"
    nombra(problemas, que, punto6(problemas, r, rc, que), si=esperadas, no=[a for a in archivos if a not in esperadas])
    if j is None:
        return None
    estados_son(problemas, "«piezas» del JSON", j.get("piezas"), estados)
    if "verificaciones" not in j:
        problemas.append("el JSON de seguimiento.py --json no trae «verificaciones»")
        return None
    v = j["verificaciones"]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        problemas.append(f"«verificaciones» del JSON es {json.dumps(v, ensure_ascii=False)[:200]}, no una lista de nombres")
        return None
    return [x.replace("\\", "/").rsplit("/", 1)[-1] for x in v]   # el nombre, con o sin «taller/» delante


def caso(problemas, que, archivos, unidas, estados, esperadas):
    """Un caso: «verificaciones» del JSON es esperadas (con es() de P06), y el punto 6 guardado las nombra."""
    v = verificaciones(problemas, archivos, unidas, estados, esperadas)
    if v is not None:
        es(problemas, f"«verificaciones» {que}", v, esperadas)


def escenarios(inf):
    # 1 · P07 unida y taller/verificacion-p07-2026-11-28.md, en minúsculas: «verificaciones» lo trae. Añadido: también
    #     está verificacion-P02-2026-11-28.md, y P02 no está unida (pendiente): no se cita. Añadido: el punto 6 de la
    #     entrada guardada nombra verificacion-p07-… y no verificacion-P02-…
    problemas = []
    caso(problemas, "con P07 unida y verificacion-p07-…",
         ["verificacion-p07-2026-11-28.md", "verificacion-P02-2026-11-28.md"], ["P07"],
         {"P07": "unida", "P02": "pendiente"}, ["verificacion-p07-2026-11-28.md"])
    inf.escenario("A name in lower case", problemas)

    # 2 · P06 y P07 unidas y taller/verificacion-P06-P07-2026-11-28.md: el informe, una sola vez. Añadido: con solo P07
    #     unida (P06 pendiente), el mismo informe cuenta para P07: no basta con mirar el primer identificador. Añadido:
    #     el punto 6 de la entrada guardada lo nombra
    problemas = []
    caso(problemas, "con P06 y P07 unidas y verificacion-P06-P07-…", ["verificacion-P06-P07-2026-11-28.md"],
         ["P06", "P07"], {"P06": "unida", "P07": "unida"}, ["verificacion-P06-P07-2026-11-28.md"])
    caso(problemas, "con solo P07 unida y verificacion-P06-P07-…", ["verificacion-P06-P07-2026-11-28.md"],
         ["P07"], {"P06": "pendiente", "P07": "unida"}, ["verificacion-P06-P07-2026-11-28.md"])
    inf.escenario("A report that covers several pieces counts for each", problemas)

    # 3 · P07 unida y solo taller/verificacion-P070-2026-11-28.md: ninguna verificación. Añadido: el punto 6 de la
    #     entrada guardada no lo nombra. Añadido: con solo taller/revision-de-calidad-p07-2026-11-28.md, que lleva p07
    #     entre guiones pero no empieza por «verificacion-», tampoco
    problemas = []
    caso(problemas, "con P07 unida y solo verificacion-P070-…", ["verificacion-P070-2026-11-28.md"],
         ["P07"], {"P07": "unida"}, [])
    caso(problemas, "con P07 unida y solo revision-de-calidad-p07-…", ["revision-de-calidad-p07-2026-11-28.md"],
         ["P07"], {"P07": "unida"}, [])
    inf.escenario("A piece with a longer identifier does not count", problemas)


if __name__ == "__main__":
    flujo.principal("P44", escenarios)
