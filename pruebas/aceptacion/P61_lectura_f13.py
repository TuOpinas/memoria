#!/usr/bin/env python3
"""P61 · Fixes of Juanjo's reading of F13's candidate, a development project's page (aprobados por Juanjo
Jiménez-Alfaro el 2026-12-03, «Sí y opción A»; encargo decisionbits-product/plugin/taller/encargo-arreglos-lectura-F13.md).

- The development page shows its design. «Qué es» links the design document and the plan, from the paths of the
  «Desarrollo» section, like the board's other local documents (their path in the folder). A design written with English
  headings («Objective», «Scope» with its «Out of scope:» line, «Open», «Rules», «How it works») is read like the
  Spanish one, and nothing says «El diseño no tiene …» for a section that is there under its English name.
- Pieces link to their pull requests. When the follow-up recorded a piece's pull request (a «Pull request» column with
  «#n», «organización/repositorio#n» or the link), the generator carries its address and the piece's chip in «Fases y
  piezas» is a link to it, with today's tooltip (name, state and date); a piece without one stays a plain chip.

Corriendo el generador del tablero sobre la raíz de muestra de P61 (de P05_lectores.py) con el diseño y el seguimiento
cambiados aquí, y paginaProyecto del bloque «paginas» de vista.html con node sobre el «D» de P61.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P61_lectura_f13.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_pagina_de_arriba_abajo import *  # noqa: E402,F401,F403  (lo común de P61)

# el diseño de la muestra con los encabezados en inglés, y «Scope» y «Open» añadidos
EN_INGLES = [
    (P05.DISENO, "## Objetivo\n", "## Objective\n"),
    (P05.DISENO, "## Cómo funciona\n",
     "## Scope\n" + "".join(f"- {t}\n" for t in ALCANCE) + f"\nOut of scope: {NO_ENTRA}\n\n## How it works\n"),
    (P05.DISENO, "## Reglas\n", "## Rules\n"),
    (P05.DISENO, "## Componentes\n", "## Open\n" + "".join(f"- {t}\n" for t in ABIERTO) + "\n## Componentes\n"),
]
REPO_MUESTRA = "muestra/portal"
PR_P01 = f"https://github.com/{REPO_MUESTRA}/pull/12"
PR_P02 = "https://github.com/otra/cosa/pull/14"
CON_PR = [(P05.SEGUIMIENTO, "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n| P01 | unida |\n| P02 | en curso |\n",
           "## 2026-11-20\n| Pieza | Estado | Pull request |\n|---|---|---|\n| P01 | unida | #12 |\n"
           f"| P02 | en curso | otra/cosa#14 |\n")]


def diseno_en_ingles(problemas):
    d = datos_de_desarrollo(*generar_en(raiz(EN_INGLES)), problemas)
    if d is None:
        return
    P05.igual(problemas, "diseno.objetivo («Objective»)", P05.saca(d, "diseno", "objetivo"), P05.OBJETIVO)
    P05.igual(problemas, "diseno.alcance («Scope»)", P05.saca(d, "diseno", "alcance"), ALCANCE)
    P05.igual(problemas, "diseno.no_entra («Out of scope:»)", P05.saca(d, "diseno", "no_entra"), NO_ENTRA)
    P05.igual(problemas, "diseno.abierto («Open»)", P05.saca(d, "diseno", "abierto"), ABIERTO)
    P05.igual(problemas, "diseno.como_funciona («How it works»)", P05.saca(d, "diseno", "como_funciona"), P05.PASOS)
    reglas = P05.saca(d, "diseno", "reglas")
    if not isinstance(reglas, list) or [r.get("regla") for r in reglas] != [r["regla"] for r in P05.REGLAS]:
        problemas.append(f"diseno.reglas («Rules») es {json.dumps(reglas, ensure_ascii=False)[:160]}")
    P05.igual(problemas, "diseno.faltan (todo está, en inglés)", P05.saca(d, "diseno", "faltan"), [])
    # la página: nada de «El diseño no tiene»
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(d), PORTAL_ID], problemas)
    if h is not None and "El diseño no tiene" in P59.texto(P59.seccion(h, "Qué es")):
        problemas.append("con las secciones en inglés, «Qué es» aún dice «El diseño no tiene …»")


def documentos_del_diseno(problemas):
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev_a_mano()), PORTAL_ID], problemas)
    if h is None:
        return
    q = P59.seccion(h, "Qué es")
    docs = {a.get("data-doc-dev"): t for _, a, t in con_etiqueta(q, "data-doc-dev")}
    for k, ruta in (("diseno", P05.DISENO), ("plan", P05.PLAN)):
        if k not in docs:
            problemas.append(f"«Qué es» no enlaza el documento «{k}» (data-doc-dev=\"{k}\"): trae {sorted(x for x in docs if x)}")
        elif ruta not in docs[k]:
            problemas.append(f"el enlace al documento «{k}» no dice su ruta en la carpeta ({ruta}): «{docs[k]}»")
    # sin plan en las fuentes, solo el diseño
    dev = dev_a_mano()
    dev["fuentes"]["plan"] = None
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev), PORTAL_ID], problemas)
    if h is not None:
        ks = [a.get("data-doc-dev") for _, a, _ in con_etiqueta(P59.seccion(h, "Qué es"), "data-doc-dev")]
        if ks != ["diseno"]:
            problemas.append(f"sin plan, «Qué es» enlaza {ks}, no solo el diseño")


def piezas_con_pull_request(problemas):
    # el generador: la columna «Pull request» del seguimiento llega como «pr» de cada pieza
    d = datos_de_desarrollo(*generar_en(raiz(CON_PR)), problemas)
    if d is not None:
        piezas = {z.get("id"): z for z in (P05.saca(d, "plan", "piezas") or []) if isinstance(z, dict)}
        P05.igual(problemas, "P01.pr («#12» con el repositorio de la sección)", (piezas.get("P01") or {}).get("pr"), PR_P01)
        P05.igual(problemas, "P02.pr («otra/cosa#14»)", (piezas.get("P02") or {}).get("pr"), PR_P02)
        if (piezas.get("P03") or {}).get("pr"):
            problemas.append("P03, sin pull request en el seguimiento, trae «pr»")
    d0 = datos_de_desarrollo(*generar_en(raiz()), problemas)   # sin la columna: ninguna pieza lleva «pr»
    if d0 is not None and any(isinstance(z, dict) and z.get("pr") for z in (P05.saca(d0, "plan", "piezas") or [])):
        problemas.append("sin la columna «Pull request», alguna pieza trae «pr»")
    # la página: el chip de una pieza con «pr» es un enlace que abre fuera, con su tooltip; sin «pr», no
    dev = dev_a_mano()
    pr = "https://github.com/muestra/portal/pull/7"
    for z in dev["plan"]["piezas"]:
        if z["id"] == "P03":
            z["pr"] = pr
    h = P59.html_de("paginaProyecto", [d_con_desarrollo(dev), PORTAL_ID], problemas)
    if h is None:
        return
    chips = {a.get("data-pieza"): (tag, a) for tag, a, _ in con_etiqueta(P59.seccion(h, "Fases y piezas"), "data-pieza")}
    tag, a = chips.get("P03", (None, {}))
    if tag != "a" or a.get("href") != pr or a.get("target") != "_blank" or "noopener" not in (a.get("rel") or ""):
        problemas.append(f"el chip de P03, con pull request, no es un enlace a {pr} que abre fuera: <{tag} {a}>")
    elif not all(x in (a.get("data-tip") or "") for x in ("P03", "Carrito", "unida")):
        problemas.append(f"el chip de P03 perdió su tooltip (nombre, estado y fecha): «{a.get('data-tip')}»")
    tag, a = chips.get("P04", (None, {}))
    if tag == "a" or a.get("href"):
        problemas.append("el chip de P04, sin pull request, es un enlace")


def escenarios(inf):
    p = []
    diseno_en_ingles(p)
    documentos_del_diseno(p)
    inf.escenario("The development page shows its design", p)
    p = []
    piezas_con_pull_request(p)
    inf.escenario("Pieces link to their pull requests", p)


if __name__ == "__main__":
    flujo.principal("P61", escenarios)
