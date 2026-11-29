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
unidas, sin repetir, en su orden. Cómo se lee el punto 6 en el texto queda para la verificación. Cómo se lee cada
escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P44_verificaciones_sin_mayusculas.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P06_seguimiento_por_script import (flujo, PLAN, github, pr, raiz, recoger, seguir,  # noqa: E402
                                        estados_son)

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


def pieza(n, ident, unido):
    return pr(n, f"{ident} · Pedido {ident}", unido, [f"src/{ident.lower()}.py"])


def verificaciones(problemas, archivos, unidas, estados):
    """El seguimiento con las piezas unidas que se piden (pull requests «Pxx · …») y estos informes en taller/: comprueba
    los estados y devuelve «verificaciones» del JSON, cada una por su nombre de archivo; None si no lo hay."""
    r = raiz(CON_P06_P07, {f"{TALLER}/{a}": VERIFICACION for a in archivos})
    datos, ruta = recoger(problemas, github([pieza(60 + i, p, f"2026-11-2{i}T10:00:00Z") for i, p in enumerate(unidas)]))
    if datos is None:
        return None
    _, j = seguir(problemas, r, ruta)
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


def es(problemas, que, visto, esperado):
    if visto is not None and visto != esperado:
        problemas.append(f"{que} es {json.dumps(visto, ensure_ascii=False)}, no {json.dumps(esperado, ensure_ascii=False)}")


def escenarios(inf):
    # 1 · P07 unida y taller/verificacion-p07-2026-11-28.md, en minúsculas: «verificaciones» lo trae. Añadido: también
    #     está verificacion-P02-2026-11-28.md, y P02 no está unida (pendiente): no se cita
    problemas = []
    v = verificaciones(problemas, ["verificacion-p07-2026-11-28.md", "verificacion-P02-2026-11-28.md"], ["P07"],
                       {"P07": "unida", "P02": "pendiente"})
    es(problemas, "«verificaciones» con P07 unida y verificacion-p07-…", v, ["verificacion-p07-2026-11-28.md"])
    inf.escenario("A name in lower case", problemas)

    # 2 · P06 y P07 unidas y taller/verificacion-P06-P07-2026-11-28.md: el informe, una sola vez
    problemas = []
    v = verificaciones(problemas, ["verificacion-P06-P07-2026-11-28.md"], ["P06", "P07"], {"P06": "unida", "P07": "unida"})
    es(problemas, "«verificaciones» con P06 y P07 unidas y verificacion-P06-P07-…", v, ["verificacion-P06-P07-2026-11-28.md"])
    inf.escenario("A report that covers several pieces counts for each", problemas)

    # 3 · P07 unida y solo taller/verificacion-P070-2026-11-28.md: ninguna verificación
    problemas = []
    v = verificaciones(problemas, ["verificacion-P070-2026-11-28.md"], ["P07"], {"P07": "unida"})
    es(problemas, "«verificaciones» con P07 unida y solo verificacion-P070-…", v, [])
    inf.escenario("A piece with a longer identifier does not count", problemas)


if __name__ == "__main__":
    flujo.principal("P44", escenarios)
