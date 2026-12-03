#!/usr/bin/env python3
"""P61 · No link if no page (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- No link if no page. A project whose architecture has not been regenerated since this piece shows no link to those
  pages, and nothing is broken.

Por el generador del tablero sobre la raíz de muestra de P05_lectores.py con un arquitectura.md (cabecera y tablas
técnicas) y sin las dos páginas HTML, y por paginaProyecto(D, "ventas--portal") del bloque «paginas» de vista.html,
corrida con node sobre el «D» de P59 con los datos de desarrollo que dejó ese generador.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P61_sin_enlace_sin_pagina.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_pagina_de_arriba_abajo import *  # noqa: E402,F401,F403  (lo común de P61)

DE_DIBUJO = ("Modelo de datos", "Arquitectura")


def escenarios(inf):
    problemas = []
    r = raiz(archivos={ARQUITECTURA: arquitectura_md()})
    d = datos_de_desarrollo(*generar_en(r), problemas)
    if d is not None:
        protos = P05.saca(d, "prototipos")
        if not isinstance(protos, list):
            problemas.append(f"prototipos es {json.dumps(protos, ensure_ascii=False)[:120]}, no una lista")
        else:
            for p in protos:
                if isinstance(p, dict) and (p.get("nombre") in DE_DIBUJO
                                            or str(p.get("ruta", "")).endswith(("modelo-de-datos.html", "arquitectura.html"))):
                    problemas.append(f"sin las páginas, prototipos trae {json.dumps(p, ensure_ascii=False)}")
        for ruta in (PAGINA_DATOS, PAGINA_ARQ):
            if (r / ruta).exists():
                problemas.append(f"el generador escribió {ruta}: las páginas solo las escribe la skill development")
        h = P59.html_de("paginaProyecto", [d_con_desarrollo(d), PORTAL_ID], problemas)
        if h is not None:
            if "Prototipos" not in [t for t, _, _ in P59.titulos(h)]:
                problemas.append("la página de ventas--portal no tiene el <h3> «Prototipos»: no es la página de un proyecto de desarrollo")
            for _, a, _ in con_etiqueta(h, "data-proto"):
                if a.get("data-proto") in DE_DIBUJO:
                    problemas.append(f"la página de ventas--portal enlaza «{a.get('data-proto')}», que no existe")
            if re.search(r"""href\s*=\s*["'][^"']*(modelo-de-datos|arquitectura)\.html""", h):
                problemas.append("la página de ventas--portal lleva un enlace a modelo-de-datos.html o arquitectura.html")
    inf.escenario("No link if no page", problemas)


if __name__ == "__main__":
    flujo.principal("P61", escenarios)
