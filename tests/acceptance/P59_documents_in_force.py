#!/usr/bin/env python3
"""P59 · Documents in force first (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- Documents in force first. «Documentos» shows the documents in force first. A selector shows the drafts. Workshop
  notes appear as a number, never as a list.

Through paginaProyecto(D, id, ver) and paginaArea(D, slug) of the «paginas» block of view.html, run with node over the
«D» of P59_home_without_tabs.py: one deliverable in force and one draft with different titles, five workshop notes
counted in que_hay.taller and one workshop note with its title in que_hay.piezas, which must not show. That the selector
works when clicked is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P59_documents_in_force.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403

N_WORKSHOP = sum(WORKSHOP.values())


def scenarios(inf):
    problems = []
    D = sample()
    for name, view in (("sin ver", []), ("vigentes", [{"todo": False, "docs": "vigentes"}]),
                       ("borradores", [{"todo": False, "docs": "borradores"}])):
        p = html_of("paginaProyecto", [D, "ventas--cuentas"] + view, problems)
        if p is None:
            break
        what = f"the project's page ({name})"
        for value in ("vigentes", "borradores"):
            n = sum(1 for at, _ in elements(p, "data-docs") if at.get("data-docs") == value)
            if n != 1:
                problems.append(f"{what} has {n} controls data-docs=\"{value}\" (it must have one)")
        docs = text_of(section(p, "Documentos"))
        if name == "borradores":
            if DRAFT not in docs:
                problems.append(f"{what}: «Documentos» does not bring the draft «{DRAFT}»")
        else:
            if IN_FORCE not in docs:
                problems.append(f"{what}: «Documentos» does not bring the one in force «{IN_FORCE}»")
            if DRAFT in text_of(p):
                problems.append(f"{what} brings the draft «{DRAFT}» without asking for it with the selector")
        if f"{N_WORKSHOP} notas de trabajo" not in text_of(p):
            problems.append(f"{what} does not say «{N_WORKSHOP} notas de trabajo»")
        for forbidden in (WORKSHOP_TITLE, WORKSHOP_FILE):
            if forbidden in p:
                problems.append(f"{what} names a workshop note («{forbidden}»): the workshop goes as a number")
    a = html_of("paginaArea", [D, "ventas"], problems)
    if a is not None:
        docs = text_of(section(a, "Documentos"))
        if IN_FORCE not in docs:
            problems.append(f"the page of the area ventas: «Documentos» does not bring its project's document in force, «{IN_FORCE}»")
        if DRAFT in text_of(a):
            problems.append(f"the page of the area ventas brings the draft «{DRAFT}»")
    inf.escenario("Documents in force first", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
