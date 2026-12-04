#!/usr/bin/env python3
"""F14B · Status shapes (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- Status shapes. Each of en curso, en riesgo, espera, parado and terminado has its own shape, as in the note's table
  (En curso filled green dot; En riesgo filled green dot with a red ring; Espera a alguien filled amber dot; Parado (30
  days or more) hollow grey ring; Terminado small grey check). The legend is in Ayuda.

Through estadoProyecto(p, hoy, D) of the «paginas» block of view.html (D, optional, brings the board's own date marks)
and indice(D, "") over the «D» of P59_home_without_tabs.py, run with node as P59 does, and view.html as text (one
.dot.<cls> rule per state). The legend is an element data-leyenda of the index; the help itself stays on
decisionbits.com (P59_help_on_decisionbits.py). Added beyond the scenario: 30 days exactly is already «parado», and two
overdue steps that the board moved to a new date with its marks no longer make it «en riesgo». How the shapes look is
left to the eye.
Usage, from the repository root: python3 -I tests/acceptance/F14B_status_shapes.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import P59_home_without_tabs as P59  # noqa: E402
from F14B_area_status import inner  # noqa: E402
import flow  # noqa: E402
import copy, html, json, re  # noqa: E402

STATES = ["en curso", "en riesgo", "espera", "parado", "terminado"]
TODAY = P59.TODAY   # 2026-12-03
OVERDUE = [{"texto": "Mandar la cotización", "fecha": "2026-11-28"}, {"texto": "Llamar al proveedor", "fecha": "2026-11-30"}]


def project(**over):
    """A project of the sample's shape: recent session, one step due tomorrow."""
    p = {"id": "operacion--prueba", "area": "operacion", "slug": "prueba", "nombre": "Prueba", "objetivo": "Probar.",
         "dueno": "Ana Prueba", "pasos": [{"texto": "Responder los tickets abiertos", "fecha": "2026-12-04"}],
         "en_corto": "2026-12-02 · Al día.", "decisiones": [], "sesiones": [], "entregables": [], "escribe": True,
         "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-02"}
    p.update(over)
    return p


CASES = [   # (what, p, D or None, expected)
    ("a recent session", project(), None, "en curso"),
    ("a recent session and two overdue steps", project(pasos=copy.deepcopy(OVERDUE)), None, "en riesgo"),
    ("its Estatus says «en pausa»", project(en_corto="2026-12-01 · En pausa hasta que el cliente responda."), None, "espera"),
    ("last session 40 days ago", project(ultima_sesion="2026-10-24"), None, "parado"),
    ("closed", project(cerrado=True), None, "terminado"),
    ("added: last session 30 days ago", project(ultima_sesion="2026-11-03"), None, "parado"),
    ("added: two overdue steps moved by the board's marks", project(pasos=copy.deepcopy(OVERDUE)),
     {"cambios": [{"tipo": "fecha", "proyecto": "operacion--prueba", "paso": s["texto"], "fecha_nueva": "2026-12-10"}
                  for s in OVERDUE], "hoy": TODAY}, "en curso"),
]


def classes(tag):
    m = re.search(r"""\bclass\s*=\s*["']([^"']*)["']""", tag)
    return m.group(1).split() if m else []


def scenarios(inf):
    problems = []
    cls_of = {}
    for what, p, D, expected in CASES:
        before = len(problems)
        r = P59.run_js("estadoProyecto", [p, TODAY] + ([D] if D is not None else []), problems)
        if len(problems) > before:
            break
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) for k in ("k", "cls", "tip")):
            problems.append(f"estadoProyecto({what}) returned {json.dumps(r, ensure_ascii=False)[:120]}, not {{k, cls, tip}}")
            continue
        if r["k"] != expected:
            problems.append(f"estadoProyecto({what}) gives «{r['k']}», not «{expected}»")
            continue
        if not r["tip"].lower().startswith(expected):
            problems.append(f"the tooltip of «{expected}» does not start with its word: «{r['tip']}»")
        cls_of.setdefault(expected, r["cls"])
    if len(cls_of) == len(STATES) and len(set(cls_of.values())) != len(STATES):
        problems.append(f"the five states do not have five distinct cls: {cls_of}")
    t = P59.page_text()
    for k, c in cls_of.items():
        if not re.search(r"\.dot\." + re.escape(c) + r"\s*\{", t):
            problems.append(f"view.html has no rule .dot.{c} of its own for «{k}»")
    # the sidebar: each project with its state and tooltip
    D = P59.sample()   # cuentas: recent session and eight overdue steps; precios: «En pausa»; soporte: recent
    D["proyectos"].append(project(id="operacion--archivo", slug="archivo", nombre="Archivo", pasos=[], ultima_sesion="2026-10-01"))
    D["proyectos"].append(project(id="ventas--viejo", area="ventas", slug="viejo", nombre="Viejo", pasos=[], cerrado=True,
                                  ultima_sesion="2026-09-01"))
    D["areas"][1]["proyectos"].append("operacion--archivo")
    D["areas"][0]["proyectos"].append("ventas--viejo")
    D["verArchivado"] = True
    i = P59.html_of("indice", [D, ""], problems)
    if i is not None:
        seen = {}
        for m in re.finditer(r"""data-go="p-([^"]+)"(.*?)</button>""", i, re.S):
            tag = re.search(r"<[^>]*\bdata-estado-proyecto=[^>]*>", m.group(2))
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag.group(0))) if tag else {}
            seen[m.group(1)] = (a.get("data-estado-proyecto"), html.unescape(a["data-tip"]) if "data-tip" in a else None)
        for pid, expected in (("ventas--cuentas", "en riesgo"), ("ventas--precios", "espera"), ("operacion--soporte", "en curso"),
                              ("operacion--archivo", "parado"), ("ventas--viejo", "terminado")):
            k, tp = seen.get(pid, (None, None))
            if k != expected or not tp:
                problems.append(f"in the index, {pid} carries data-estado-proyecto={k!r} with data-tip={tp!r}, not «{expected}» with its tooltip")
        # the legend
        legends = inner(i, "data-leyenda")
        if len(legends) != 1:
            problems.append(f"the index has {len(legends)} elements data-leyenda (it must have one, with the five states)")
        else:
            lg = legends[0]
            for k in STATES:
                if k not in P59.text_of(lg).lower():
                    problems.append(f"the legend does not name «{k}»: «{P59.text_of(lg)[:160]}»")
            for k, c in cls_of.items():
                if not any("dot" in classes(tg) and c in classes(tg) for tg in re.findall(r"<[a-zA-Z][^>]*>", lg)):
                    problems.append(f"the legend has no dot of class «dot {c}» for «{k}»")
    inf.escenario("Status shapes", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
