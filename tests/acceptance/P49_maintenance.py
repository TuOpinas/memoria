#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-30, en el plan).

- The maintenance fixes it with the yes. Dado that finding in the maintenance of whoever answers for the context; Cuando
  the maintenance lists what it fixes one by one; Entonces `maintenance.md` names it: the old address is replaced by
  the plugin's in the lines of «Cómo conectarte», with an exact replacement and nothing else of `guia.md`; for any other
  account, it is said as the context owner's

Por el contrato del encargo (campo 3): en plugins/decisionbits-local/skills/session/maintenance.md, la tabla que sigue a
«**One by one, with its question**» tiene una fila cuya primera celda contiene «Cómo conectarte» y cuya segunda celda
contiene «exact replacement» y «The context owner's». Que la conversación lo haga así queda para la verificación
en pantalla. Cómo se lee el escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P49_maintenance.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (solo Informe, Montaje y principal)

RAIZ = pathlib.Path(__file__).resolve().parents[2]
MANTENIMIENTO = RAIZ / "plugins" / "decisionbits-local" / "skills" / "session" / "maintenance.md"
ANCLA = "**One by one, with its question**"


def tabla():
    """Las filas (listas de celdas) de la primera tabla tras el ancla, sin cabecera ni separador; None si no la hay."""
    if not MANTENIMIENTO.is_file():
        raise flow.Montaje(f"no está {MANTENIMIENTO.relative_to(RAIZ)}")
    lineas = MANTENIMIENTO.read_text(encoding="utf-8").splitlines()
    desde = next((i for i, l in enumerate(lineas) if ANCLA in l), None)
    if desde is None:
        return None
    filas, dentro = [], False
    for l in lineas[desde + 1:]:
        if l.strip().startswith("|"):
            dentro = True
            filas.append([c.strip() for c in l.strip().strip("|").split("|")])
        elif dentro:
            break
        elif l.strip():
            return None   # tras el ancla viene otra cosa antes que una tabla
    if len(filas) < 2:
        return None
    return filas[2:] if set(filas[1][0]) <= set("-: ") else filas[1:]


def escenarios(inf):
    # 5 · Una fila de la tabla «Uno a uno» con «Cómo conectarte» en la primera celda y «reemplazo exacto» y «Del
    #     responsable de contexto» en la segunda (en inglés desde P62: «exact replacement» y «The context owner's»)
    problemas = []
    filas = tabla()
    if filas is None:
        problemas.append(f"maintenance.md no tiene una tabla justo después de «{ANCLA}»")
    else:
        suyas = [f for f in filas if f and "Cómo conectarte" in f[0]]
        if not suyas:
            problemas.append("ninguna fila de la tabla «Uno a uno» tiene «Cómo conectarte» en su primera celda")
        elif not any(len(f) > 1 and "exact replacement" in f[1] and "The context owner's" in f[1] for f in suyas):
            problemas.append("la fila de «Cómo conectarte» no dice en su segunda celda «exact replacement» y «The "
                             "context owner's»: " + " | ".join(" | ".join(f)[:200] for f in suyas))
    inf.escenario("The maintenance fixes it with the yes", problemas)


if __name__ == "__main__":
    flow.principal("P49", escenarios)
