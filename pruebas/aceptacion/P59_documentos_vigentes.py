#!/usr/bin/env python3
"""P59 · Documents in force first (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- Documents in force first. «Documentos» shows the documents in force first. A selector shows the drafts. Workshop
  notes appear as a number, never as a list.

Por paginaProyecto(D, id, ver) y paginaArea(D, slug) del bloque «paginas» de vista.html, corridos con node sobre el «D»
de P59_inicio_sin_pestanas.py: un entregable vigente y un borrador con títulos distintos, cinco notas de taller contadas
en que_hay.taller y una nota de taller con su título en que_hay.piezas, que no puede salir. Que el selector funcione al
pulsarlo queda para la verificación.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_documentos_vigentes.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403

N_TALLER = sum(TALLER.values())


def escenarios(inf):
    problemas = []
    D = muestra()
    for nombre, ver in (("sin ver", []), ("vigentes", [{"todo": False, "docs": "vigentes"}]),
                        ("borradores", [{"todo": False, "docs": "borradores"}])):
        p = html_de("paginaProyecto", [D, "ventas--cuentas"] + ver, problemas)
        if p is None:
            break
        que = f"la página del proyecto ({nombre})"
        for valor in ("vigentes", "borradores"):
            n = sum(1 for at, _ in elementos(p, "data-docs") if at.get("data-docs") == valor)
            if n != 1:
                problemas.append(f"{que} trae {n} controles data-docs=\"{valor}\" (tiene que traer uno)")
        docs = texto(seccion(p, "Documentos"))
        if nombre == "borradores":
            if BORRADOR not in docs:
                problemas.append(f"{que}: «Documentos» no trae el borrador «{BORRADOR}»")
        else:
            if VIGENTE not in docs:
                problemas.append(f"{que}: «Documentos» no trae el vigente «{VIGENTE}»")
            if BORRADOR in texto(p):
                problemas.append(f"{que} trae el borrador «{BORRADOR}» sin pedirlo con el selector")
        if f"{N_TALLER} notas de trabajo" not in texto(p):
            problemas.append(f"{que} no dice «{N_TALLER} notas de trabajo»")
        for prohibido in (TALLER_TITULO, TALLER_ARCHIVO):
            if prohibido in p:
                problemas.append(f"{que} nombra una nota de taller («{prohibido}»): el taller va como número")
    a = html_de("paginaArea", [D, "ventas"], problemas)
    if a is not None:
        docs = texto(seccion(a, "Documentos"))
        if VIGENTE not in docs:
            problemas.append(f"la página del área ventas: «Documentos» no trae el vigente de su proyecto, «{VIGENTE}»")
        if BORRADOR in texto(a):
            problemas.append(f"la página del área ventas trae el borrador «{BORRADOR}»")
    inf.escenario("Documents in force first", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
