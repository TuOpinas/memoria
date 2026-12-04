#!/usr/bin/env python3
"""P59 · Area and project pages without tabs (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) Area and project pages without tabs. An area's page reads: summary, projects, what was decided lately,
  documents. A project's page reads: status, what follows, what was decided, documents, last sessions. A link or address
  from before to Agenda, Decisiones, Entregables or a tab lands on the page of its level, with no error.

Through paginaArea(D, slug), paginaProyecto(D, id, ver), indice(D, "") and destino(hash, D) of the «paginas» block of
view.html, run with node over the «D» of P59_home_without_tabs.py. That they read well top to bottom is left to the
verification.
Usage, from the repository root: python3 -I tests/acceptance/P59_pages_without_tabs.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403  (the sample «D» and how the block is run)

PROJECT_TABS = ("estatus", "pasos", "registro", "quehay", "desarrollo", "resumen", "entregables")
ADDRESSES = (
    [("", "inicio", None), ("a-ventas", "area", "ventas"), ("p-ventas--cuentas", "proyecto", "ventas--cuentas")]
    # the old ones: Agenda, Decisiones, Entregables and the help go to home
    + [(h, "inicio", None) for h in ("pendientes", "decisiones", "entregables", "ayuda", "ayuda-metodo")]
    # a project's tabs, to its project; an area's, to its area
    + [(f"p-ventas--cuentas-t-{t}", "proyecto", "ventas--cuentas") for t in PROJECT_TABS]
    + [("a-ventas-t-proyectos", "area", "ventas")]
    # what does not exist or is not understood, to home (added: empty «p-» and «a-»)
    + [(h, "inicio", None) for h in ("p-noexiste", "p-noexiste-t-estatus", "a-noexiste", "%%%basura", "p-", "a-")])


def contains(problems, what, h, title, expected):
    if expected not in text_of(section(h, title)):
        problems.append(f"in {what}, the section «{title}» does not bring «{expected}»")


def scenarios(inf):
    problems = []
    D = sample()
    a = html_of("paginaArea", [D, "ventas"], problems)
    if a is not None:
        check_order(problems, "the page of the area ventas", a, H_AREA)
        no_tabs(problems, "the page of the area ventas", a)
        contains(problems, "the page of the area ventas", a, "Estatus", OVERVIEWS["ventas"])   # «Resumen» until F14B
        contains(problems, "the page of the area ventas", a, "Proyectos", "Cuentas")
        contains(problems, "the page of the area ventas", a, "Lo decidido hace poco", DECISION)
    # with «ver» the whole list of «Lo que sigue» opens: without it, the page shows 7 tasks and «Ver las 10» (fixes of
    # the F13 reading), and the ninth step, «Preparar el contrato…», stays behind the button
    for view in ([], [{"todo": False, "docs": "vigentes", "pasos": True}]):
        p = html_of("paginaProyecto", [D, "ventas--cuentas"] + view, problems)
        if p is None:
            break
        what = "the page of the project ventas--cuentas" + (" (with ver)" if view else "")
        check_order(problems, what, p, H_PROJECT)
        no_tabs(problems, what, p)
        contains(problems, what, p, "Estatus", STATUS)
        contains(problems, what, p, "Lo que sigue", "Preparar el contrato de Cliente Uno" if view else f"Ver las {len(ACCOUNT_STEPS)}")
        contains(problems, what, p, "Lo decidido", DECISION)
        contains(problems, what, p, "Documentos", IN_FORCE)
        contains(problems, what, p, "Últimas sesiones", SESSION_TITLE)
    i = html_of("indice", [D, ""], problems)
    if i is not None:
        no_tabs(problems, "the index", i)
    for h, level, ident in ADDRESSES:
        before = len(problems)
        r = run_js("destino", [h, D], problems)
        if len(problems) > before:
            if "has no block" in problems[-1]:
                break   # without the block, once is enough
            problems[-1] = f"destino(«{h}») failed: {problems[-1]}"
            continue
        if not isinstance(r, dict) or r.get("nivel") != level or (ident is not None and r.get("id") != ident):
            problems.append(f"destino(«{h}») gives {json.dumps(r, ensure_ascii=False)[:100]}, not "
                            f"{{nivel: {level!r}" + (f", id: {ident!r}" if ident else "") + "}")
    inf.escenario("Area and project pages without tabs (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
