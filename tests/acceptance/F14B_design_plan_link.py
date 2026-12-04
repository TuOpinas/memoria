#!/usr/bin/env python3
"""F14B · The design, the plan and the architecture link to the Desarrollo tab (Juanjo's comment, approved by Juanjo
Jiménez-Alfaro on 2026-12-04; the architecture added the same day, its drawings being in that tab).

- In a development project, the design, the plan and the architecture stay in «Documentos», on the project's page and on its area's, but
  each row links to the project's Desarrollo tab (data-go="p-<id>-t-desarrollo") instead of standing as a document of
  its own; every other document keeps its plain row. A project that does not build software has no such link.
- The generator says which deliverables those are: «docs_desarrollo» in the project's data maps each file of
  entregables/ to «diseno», «plan» or «arquitectura», taken from the section «Desarrollo» of proyecto.md.

Through paginaProyecto and paginaArea of the «paginas» block of view.html, run with node (as P59, P61 and the other
F14B_* do), over P61's «D» with three deliverables written by hand, and over what the generator really leaves for P61's
sample root. Usage, from the repository root: python3 -I tests/acceptance/F14B_design_plan_link.py (0 passes, 1 fails,
2 could not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (P59, P05, root, generate_in, d_with_development, PORTAL_ID)
import json, re  # noqa: E402

TAB = f"p-{PORTAL_ID}-t-desarrollo"
DOCS = [{"archivo": "diseno.md", "nombre": "diseno", "titulo": "Diseño del portal", "estado": "vigente", "actualizado": "2026-11-20"},
        {"archivo": "plan.md", "nombre": "plan", "titulo": "Plan del portal", "estado": "vigente", "actualizado": "2026-11-21"},
        {"archivo": "arquitectura.md", "nombre": "arquitectura", "titulo": "Arquitectura del portal", "estado": "vigente", "actualizado": "2026-11-21"},
        {"archivo": "manual.md", "nombre": "manual", "titulo": "Manual de uso", "estado": "vigente", "actualizado": "2026-11-22"}]
LINKED = {"diseno.md": "diseno", "plan.md": "plan", "arquitectura.md": "arquitectura"}


def d_with_docs(linked=True, dev=True):
    D = d_with_development(None)
    p = D["proyectos"][-1]
    p["entregables"] = [dict(x) for x in DOCS]
    p["desarrollo"] = dev
    if linked:
        p["docs_desarrollo"] = dict(LINKED)
    return D


def rows(h):
    """Each element with data-doc, with its inner HTML: {archivo: html}."""
    out = {}
    for m in re.finditer(r'<(\w+)\b([^>]*)\bdata-doc="([^"]*)"([^>]*)>', h):
        tag, end = m.group(1), h.find(f"</{m.group(1)}>", m.end())
        out[m.group(3)] = m.group(0) + h[m.end():end if end > 0 else m.end()]
    return out


def check_rows(problems, what, h, linked):
    r = rows(h)
    for d in DOCS:
        x = r.get(d["archivo"])
        if x is None:
            problems.append(f"{what}: «Documentos» does not list {d['archivo']}")
            continue
        has = f'data-go="{TAB}"' in x
        if d["archivo"] in linked and not has:
            problems.append(f"{what}: the row of {d['archivo']} does not link to the Desarrollo tab ({TAB}): «{P59.text_of(x)[:100]}»")
        if d["archivo"] not in linked and has:
            problems.append(f"{what}: the row of {d['archivo']} links to the Desarrollo tab, and it is not the design, the plan or the architecture")


def scenarios(inf):
    problems = []
    for linked, dev, what in ((LINKED, True, "development project"), ({}, False, "project that builds no software")):
        D = d_with_docs(linked=bool(linked), dev=dev)
        h = P59.html_of("paginaProyecto", [D, PORTAL_ID, {}], problems)
        if h is not None:
            check_rows(problems, f"{what}, project page", h, linked)
        h = P59.html_of("paginaArea", [D, "ventas", {}], problems)
        if h is not None:
            check_rows(problems, f"{what}, area page", h, linked)
    inf.escenario("The design, the plan and the architecture link to the Desarrollo tab", problems)

    problems = []
    r = root(list(DESIGN_CHANGES), DESIGN_FILES)
    rc, out, sal = generate_in(r)
    f = sal / "proyectos" / f"{PORTAL_ID}.json"
    if rc != 0 or not f.is_file():
        problems.append(f"the generator over P61's sample exited with {rc} and left no {f.name}: {last_lines(out or '')}")
    else:
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("docs_desarrollo") != LINKED:
            problems.append(f"docs_desarrollo of {PORTAL_ID} is {json.dumps(p.get('docs_desarrollo'), ensure_ascii=False)}, not {LINKED}")
    inf.escenario("The generator says which deliverables are the design, the plan and the architecture", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
