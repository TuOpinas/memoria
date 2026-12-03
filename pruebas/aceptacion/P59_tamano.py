#!/usr/bin/env python3
"""P59 · Size (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- Size. `vista.html` and `generar_vista.py` are each under 256 KiB. If the drawings of the development tab, which leave
  in P61, keep `vista.html` above it, the pull request says by how much and P61 closes it.

Por el tamaño en bytes de los dos archivos: cada uno por debajo de 262144. Si los dibujos de desarrollo dejan vista.html
por encima, esta prueba falla hasta P61 y el pull request dice por cuánto: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_tamano.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403

LIMITE = 256 * 1024


def escenarios(inf):
    problemas = []
    for f in (VISTA, GENERADOR):
        if not f.is_file():
            raise flujo.Montaje(f"no está {f}")
        n = f.stat().st_size
        if n >= LIMITE:
            problemas.append(f"{f.relative_to(REPO)} pesa {n} bytes, {n - LIMITE} más que 256 KiB ({LIMITE}): tiene que quedar por debajo")
    inf.escenario("Size", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
