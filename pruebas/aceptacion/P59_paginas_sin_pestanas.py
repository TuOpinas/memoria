#!/usr/bin/env python3
"""P59 · Area and project pages without tabs (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) Area and project pages without tabs. An area's page reads: summary, projects, what was decided lately,
  documents. A project's page reads: status, what follows, what was decided, documents, last sessions. A link or address
  from before to Agenda, Decisiones, Entregables or a tab lands on the page of its level, with no error.

Por paginaArea(D, slug), paginaProyecto(D, id, ver), indice(D, "") y destino(hash, D) del bloque «paginas» de
vista.html, corridos con node sobre el «D» de P59_inicio_sin_pestanas.py. Que se lean bien de arriba abajo queda para la
verificación.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_paginas_sin_pestanas.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403  (el «D» de muestra y cómo se corre el bloque)

PESTANAS_PROYECTO = ("estatus", "pasos", "registro", "quehay", "desarrollo", "resumen", "entregables")
DIRECCIONES = (
    [("", "inicio", None), ("a-ventas", "area", "ventas"), ("p-ventas--cuentas", "proyecto", "ventas--cuentas")]
    # las de antes: Agenda, Decisiones, Entregables y la ayuda van al inicio
    + [(h, "inicio", None) for h in ("pendientes", "decisiones", "entregables", "ayuda", "ayuda-metodo")]
    # las pestañas de un proyecto, a su proyecto; la de un área, a su área
    + [(f"p-ventas--cuentas-t-{t}", "proyecto", "ventas--cuentas") for t in PESTANAS_PROYECTO]
    + [("a-ventas-t-proyectos", "area", "ventas")]
    # lo que no existe o no se entiende, al inicio (añadido: «p-» y «a-» vacíos)
    + [(h, "inicio", None) for h in ("p-noexiste", "p-noexiste-t-estatus", "a-noexiste", "%%%basura", "p-", "a-")])


def contiene(problemas, que, h, titulo, esperado):
    if esperado not in texto(seccion(h, titulo)):
        problemas.append(f"en {que}, la sección «{titulo}» no trae «{esperado}»")


def escenarios(inf):
    problemas = []
    D = muestra()
    a = html_de("paginaArea", [D, "ventas"], problemas)
    if a is not None:
        orden(problemas, "la página del área ventas", a, H_AREA)
        sin_pestanas(problemas, "la página del área ventas", a)
        contiene(problemas, "la página del área ventas", a, "Resumen", PANORAMAS["ventas"])
        contiene(problemas, "la página del área ventas", a, "Proyectos", "Cuentas")
        contiene(problemas, "la página del área ventas", a, "Lo decidido hace poco", DECISION)
    # con «ver» se abre la lista entera de «Lo que sigue»: sin él, la página enseña 7 tareas y «Ver las 10» (arreglos de la
    # lectura de F13), y el paso noveno, «Preparar el contrato…», queda tras el botón
    for ver in ([], [{"todo": False, "docs": "vigentes", "pasos": True}]):
        p = html_de("paginaProyecto", [D, "ventas--cuentas"] + ver, problemas)
        if p is None:
            break
        que = "la página del proyecto ventas--cuentas" + (" (con ver)" if ver else "")
        orden(problemas, que, p, H_PROYECTO)
        sin_pestanas(problemas, que, p)
        contiene(problemas, que, p, "Estatus", ESTATUS)
        contiene(problemas, que, p, "Lo que sigue", "Preparar el contrato de Cliente Uno" if ver else f"Ver las {len(PASOS_CUENTAS)}")
        contiene(problemas, que, p, "Lo decidido", DECISION)
        contiene(problemas, que, p, "Documentos", VIGENTE)
        contiene(problemas, que, p, "Últimas sesiones", SESION_TITULO)
    i = html_de("indice", [D, ""], problemas)
    if i is not None:
        sin_pestanas(problemas, "el índice", i)
    for h, nivel, ident in DIRECCIONES:
        antes = len(problemas)
        r = correr("destino", [h, D], problemas)
        if len(problemas) > antes:
            if "no trae un bloque" in problemas[-1]:
                break   # sin el bloque, una vez basta
            problemas[-1] = f"destino(«{h}») falló: {problemas[-1]}"
            continue
        if not isinstance(r, dict) or r.get("nivel") != nivel or (ident is not None and r.get("id") != ident):
            problemas.append(f"destino(«{h}») da {json.dumps(r, ensure_ascii=False)[:100]}, no "
                             f"{{nivel: {nivel!r}" + (f", id: {ident!r}" if ident else "") + "}")
    inf.escenario("Area and project pages without tabs (esencial)", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
