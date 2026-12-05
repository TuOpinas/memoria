#!/usr/bin/env python3
"""F14B · The development section's order (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- The development section's order: 1 «Qué es», 2 «Alcance», 3 «Cómo funciona» and «Reglas», 4 «Prototipos», shown
  even when empty, with «Sin prototipos todavía», 5 «Dibujos del diseño técnico», 6 «Plan». «Alcance» falls back to
  the project's scope with its note when the design has none. There is a design line with «Abrir», and no link to the
  plan file.

Through paginaProyecto(D, "ventas--portal", {}) of the «paginas» block of view.html, run with node (as P59 and P61 do),
over P61's «D» with the development data written by hand here (P61's, with the drawings and the plan's fields F14B
reads) and with what the generator really leaves (P61's sample root with drawings.py run over it). «Lo que está
abierto» is not an <h3> and is not placed by these tests. This file keeps dv_full() and DRAWINGS_BY_HAND, which the
other F14B_* of the development page import.
Usage, from the repository root: python3 -I tests/acceptance/F14B_development_order.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares: P05, P59, root, drawings, the «D»)
from F14B_area_status import inner  # noqa: E402
import copy, json, re  # noqa: E402

H_DEV_F14B = ["Qué es", "Alcance", "Cómo funciona", "Reglas", "Prototipos", "Dibujos del diseño técnico", "Plan"]
H_DEV_NO_DRAWINGS = [x for x in H_DEV_F14B if x != "Dibujos del diseño técnico"]
DRAWING_NAMES = ["Modelo de datos", "Arquitectura"]
DRAWINGS_BY_HAND = [
    {"nombre": "Modelo de datos", "ruta": DATA_PAGE,
     "html": '<!DOCTYPE html><html><head><title>Modelo de datos</title></head><body><h1>Modelo "de" datos</h1>'
             '<p>cliente &amp; pedido</p></body></html>'},
    {"nombre": "Arquitectura", "ruta": ARCH_PAGE,
     "html": "<!DOCTYPE html><html><head><title>Arquitectura</title></head><body><h1>Arquitectura</h1>"
             "<p>Tienda web → API</p></body></html>"},
]
DESIGN_TEXT = ("## Objetivo\nQue los clientes hagan sus pedidos en línea.\n\n## Alcance\n- Pedir en línea\n- Pagar en línea\n\n"
               "No entra: **la facturación**.\n")
PROJECT_SCOPE_IN, PROJECT_SCOPE_OUT = "Pedidos de mayoreo en línea.", "La facturación del mes."
PROJECT_NOTE = "del proyecto; el diseño no tiene Alcance"


def dv_full():
    """P61's development data by hand, with the drawings embedded, the design's markdown, and the plan's fields of the
    cards: F3 (in progress) with objective, version, hours and pieces done; F4 with no objective in plain words."""
    dv = dev_by_hand()
    dv["dibujos"] = copy.deepcopy(DRAWINGS_BY_HAND)
    dv["diseno_texto"] = DESIGN_TEXT
    phases = {f["id"]: f for f in dv["plan"]["fases"]}
    phases["F3"].update({"en_llano": "El cliente arma su carrito y lo paga en línea.", "listo_cuando": "P03 y P04 pasan",
                         "que_podra": "El cliente pide y paga", "version": "2.0.0", "horas_total": 10, "horas_faltan": 6,
                         "piezas_total": 2, "piezas_hechas": 1})
    phases["F4"].update({"en_llano": "", "listo_cuando": "P05 pasa", "que_podra": "El cliente sabe cuándo llega",
                         "version": "2.1.0", "horas_total": 4, "horas_faltan": 4, "piezas_total": 1, "piezas_hechas": 0})
    for f in dv["plan"]["fases"]:
        f.setdefault("en_llano", ""), f.setdefault("listo_cuando", ""), f.setdefault("horas_total", None)
    pieces = {z["id"]: z for z in dv["plan"]["piezas"]}
    pieces["P03"].update({"entrega": "El carrito guarda lo que el cliente elige", "horas": 4, "para_antes": "",
                          "pr": "https://github.com/muestra/portal/pull/7"})
    pieces["P04"].update({"entrega": "El cliente paga con tarjeta", "horas": 6,
                          "para_antes": "Si el envío se cobra aparte", "pr": "https://example.test/pr/9"})
    pieces["P05"].update({"entrega": "El cliente recibe un correo cuando sale su pedido", "horas": 4, "para_antes": ""})
    for z in dv["plan"]["piezas"]:
        z.setdefault("entrega", ""), z.setdefault("horas", None), z.setdefault("para_antes", "")
    return dv


def page(dv, problems, alcance=None):
    D = d_with_development(dv)
    if alcance is not None:
        D["proyectos"][-1]["alcance"] = alcance
    return P59.html_of("paginaProyecto", [D, PORTAL_ID, {"tab": "desarrollo"}], problems)   # the tab «Desarrollo» (second round)


def real_data(problems, with_drawings=True, changes=()):
    """What the generator leaves for ventas--portal over P61's sample root (with drawings.py run over it first)."""
    r = root(list(DESIGN_CHANGES) + list(changes), DESIGN_FILES)
    if with_drawings and has_drawings(problems):
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"drawings.py over the sample exited with {rc}: {last_lines(out + err)}")
    return r, development_data(*generate_in(r), problems)


def no_drawings_as_prototypes(problems, h, what):
    for _, a, _ in with_tag(h, "data-proto"):
        if a.get("data-proto") in DRAWING_NAMES:
            problems.append(f"{what} lists the drawing «{a.get('data-proto')}» among the prototypes")


def scenarios(inf):
    problems = []
    h = page(dv_full(), problems)
    if h is not None:
        what = "the page of ventas--portal"
        P59.check_order(problems, what, h, H_DEV_F14B)
        # «Alcance» from the design: «Entra» and «No entra»
        al = [(a, t) for a, t in P59.elements(h, "data-alcance")]
        if len(al) != 1 or al[0][0].get("data-alcance") != "diseno":
            problems.append(f"the page has {[a.get('data-alcance') for a, _ in al]} as data-alcance, not one «diseno»")
        else:
            for t in ["Entra", "No entra", OUT_OF_SCOPE] + SCOPE:
                if t not in al[0][1]:
                    problems.append(f"«Alcance» (from the design) does not bring «{t}»")
        items = lis(P59.section(h, "Alcance"))
        for t in SCOPE:
            if not any(t in i for i in items):
                problems.append(f"«Alcance» does not bring the point «{t}» as an <li>")
        for t in P05.PASOS:
            if t not in P59.text_of(P59.section(h, "Cómo funciona")):
                problems.append(f"«Cómo funciona» does not bring «{t}»")
        for r in P05.REGLAS:
            if r["regla"] not in P59.text_of(P59.section(h, "Reglas")):
                problems.append(f"«Reglas» does not bring «{r['regla']}»")
        # the design line with «Abrir», no plan
        q = P59.section(h, "Qué es")
        ds = inner(q, "data-doc-dev", "diseno")
        if len(ds) != 1:
            problems.append(f"«Qué es» has {len(ds)} elements data-doc-dev=\"diseno\" (it must have one, the design's line)")
        elif "Abrir" not in P59.text_of(ds[0]) or not re.search(r"""<button\b[^>]*\bdata-abrir\s*=\s*["']diseno["']""", ds[0]):
            problems.append(f"the design's line has no button «Abrir» data-abrir=\"diseno\": «{P59.text_of(ds[0])[:120]}»")
        if inner(h, "data-doc-dev", "plan"):
            problems.append("the page still carries the plan's line (data-doc-dev=\"plan\")")
        for path in (P05.PLAN, "plan.md"):
            if path in h:
                problems.append(f"the page carries the plan's path «{path}»")
                break
    # «Alcance» falls back to the project's scope, with its note
    dv = dv_full()
    dv["diseno"]["alcance"], dv["diseno"]["no_entra"], dv["diseno"]["faltan"] = [], "", ["Alcance"]
    h = page(dv, problems, alcance=f"Entra: {PROJECT_SCOPE_IN}\nNo entra: {PROJECT_SCOPE_OUT}")
    if h is not None:
        al = P59.elements(h, "data-alcance")
        if len(al) != 1 or al[0][0].get("data-alcance") != "proyecto":
            problems.append(f"with a design without «Alcance», data-alcance is {[a.get('data-alcance') for a, _ in al]}, not one «proyecto»")
        else:
            for t in (PROJECT_NOTE, PROJECT_SCOPE_IN, PROJECT_SCOPE_OUT):
                if t not in al[0][1]:
                    problems.append(f"«Alcance» from the project does not bring «{t}»: «{al[0][1][:160]}»")
    # «Prototipos» even when empty
    dv = dv_full()
    dv["prototipos"] = []
    h = page(dv, problems)
    if h is not None:
        if "Prototipos" not in [t for t, _, _ in P59.headings(h)]:
            problems.append("with no prototypes, the page has no <h3> «Prototipos»")
        elif "Sin prototipos todavía" not in P59.text_of(P59.section(h, "Prototipos")):
            problems.append(f"with no prototypes, «Prototipos» does not say «Sin prototipos todavía»: «{P59.text_of(P59.section(h, 'Prototipos'))[:120]}»")
    # what the generator really leaves: the same order, and the drawings are not prototypes
    _, d = real_data(problems)
    if d is not None:
        h = page(d, problems)
        if h is not None:
            P59.check_order(problems, "the page of ventas--portal (from the generator)", h, H_DEV_F14B)
            no_drawings_as_prototypes(problems, h, "the page of ventas--portal (from the generator)")
            protos = [a.get("data-proto") for _, a, _ in with_tag(P59.section(h, "Prototipos"), "data-proto")]
            for p in (PROTO_URL, PROTO_PATH):
                if p["nombre"] not in protos:
                    problems.append(f"(from the generator) «Prototipos» does not list «{p['nombre']}»: {protos}")
    inf.escenario("The development section's order", problems)


if __name__ == "__main__":   # the other F14B_* of the development page import dv_full() from here
    flow.principal("F14B", scenarios)
