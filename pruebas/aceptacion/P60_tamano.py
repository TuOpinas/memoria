#!/usr/bin/env python3
"""P60 · Size (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en la conversación: «Si», con su sí a tomar la
ruta de cada línea de permisos de su «de quién»: un cambio de un área copia «revisa los permisos de <área>», uno de la raíz
copia «revisa los permisos»).

- Size. vista.html and generar_vista.py stay under 256 KiB each.

Por el tamaño en bytes de los dos archivos: cada uno por debajo de 262144. Hoy ya pasa (lo dice RESUMEN.md): guarda que
lo que añade P60 no los lleve por encima.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P60_tamano.py (0 pasa, 1 falla, 2 no se montó).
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
    flujo.principal("P60", escenarios)
