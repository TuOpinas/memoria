#!/usr/bin/env python3
"""P59 · Home without tabs (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in the conversation:
«Sí, los ocho»).

- (esencial) Home without tabs. Home reads top to bottom with three blocks: «Cómo va cada área»: one line per area, from
  its status; «Te toca»: one list of what waits for the person, seven in view and the rest behind one link; «Por dónde
  empezar». There are no tabs and no Consulta group.

Through the pure functions of the board's page: the block between «// >>> paginas» and «// <<< paginas» of view.html,
taken out as text and run with node (no DOM), over a «D» written here by hand. This file keeps what P59's tests share
(the sample «D», how the block is run and how the HTML it returns is read): the other P59_* files import it. That the
page reads well top to bottom and that the link «Ver las N» works when clicked are left to the verification: RESUMEN.md
says so.
Usage, from the repository root: python3 -I tests/acceptance/P59_home_without_tabs.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje: the «RESULTADO:» line and exit 2 when it cannot be set up)
import atexit, html, json, re, shutil, subprocess, tempfile  # noqa: E402
from html.parser import HTMLParser  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
BOARD = PLUGIN / "skills" / "board"
SESSION = PLUGIN / "skills" / "session"
VIEW = BOARD / "view.html"
GENERATOR = BOARD / "build_view.py"
APPLY = BOARD / "apply_changes.py"
OPEN = SESSION / "open.py"
SAMPLE_ROOT = REPO / "tests" / "board" / "root"
BLOCK_START, BLOCK_END = "// >>> paginas", "// <<< paginas"

H_HOME = ["Cómo va cada área", "Te toca", "Por dónde empezar"]
H_AREA = ["Estatus", "Proyectos", "Lo decidido hace poco", "Documentos"]   # «Resumen» until F14B (2026-12-04)
H_PROJECT = ["Estatus", "Lo que sigue", "Lo decidido", "Documentos", "Últimas sesiones"]
TURN_KINDS = ("vence", "decidir", "espera")
DOCS = "https://decisionbits.com/docs/method"
TODAY = "2026-12-03"

# ---------- the sample «D» ----------
# ventas--cuentas: eight overdue steps, one due soon and one without a date; two of them speak of deciding
# («Decidir…», «Aprobar…») and one names what was decided without being a decision («Revisar lo decidido…», added)
OVERDUE = ["Llamar a Cliente Uno para cerrar la propuesta", "Enviar el anexo firmado a Cliente Uno",
           "Mandar la factura de noviembre", "Revisar lo decidido con Soporte", "Programar la visita a la planta",
           "Decidir el precio de la fase 2", "Actualizar el kit de cuentas", "Aprobar el presupuesto de viajes"]
ACCOUNT_STEPS = ([{"texto": t, "fecha": f} for t, f in zip(OVERDUE, ["2026-11-24", "2026-11-26", "2026-11-27",
                                                                     "2026-11-28", "2026-11-29", "2026-11-30",
                                                                     "2026-12-01", "2026-12-02"])]
                 + [{"texto": "Preparar el contrato de Cliente Uno", "fecha": "2026-12-05"},
                    {"texto": "Sostener la llamada semanal", "fecha": None}])
TO_DECIDE = {"Decidir el precio de la fase 2", "Aprobar el presupuesto de viajes"}
STILL_TO_DECIDE = "si la fase 2 lleva descuento"
IN_FORCE, DRAFT, REPLACED = "Kit para preparar una cuenta", "Oferta preliminar sin revisar", "Propuesta de la temporada pasada"
WORKSHOP = {"borrador": 2, "vigente": 1, "reemplazado": 1, "otros": 1}   # 5 workshop notes
WORKSHOP_TITLE, WORKSHOP_FILE = "Cálculo reservado del margen", "nota-reservada"
DECISION, SESSION_TITLE = "La fase 2 se cotiza aparte", "Revisión de la propuesta"
STATUS = "Propuesta enviada, falta la respuesta"
OVERVIEWS = {"ventas": "Una sola cuenta grande abierta, con la llamada vencida.",
             "operacion": "Soporte al día, sin pendientes graves.",
             "personas": "Nómina cerrada del mes."}
# ventas--precios: the viewer does not write there; its overdue step and its «Falta decidir» are not theirs
PRICES_STEP, PRICES_TO_DECIDE = "Fijar la tarifa de mayoreo", "la tarifa de mayoreo nueva"
FOCUS = "Cerrar Cliente Uno esta semana"


def sample():
    """A new D (each test can change its own)."""
    areas = [
        {"slug": "ventas", "nombre": "Ventas", "que": "Clientes, propuestas y precios", "dueno": "Ana Prueba",
         "proyectos": ["ventas--cuentas", "ventas--precios"], "panorama": {"fecha": "2026-12-01", "texto": OVERVIEWS["ventas"]},
         "prioridades": ["Cerrar la propuesta de Cliente Uno."], "legible": True},
        {"slug": "operacion", "nombre": "Operación", "que": "Soporte y entregas", "dueno": "Ana Prueba",
         "proyectos": ["operacion--soporte"], "panorama": {"fecha": "2026-12-02", "texto": OVERVIEWS["operacion"]},
         "prioridades": [], "legible": True},
        {"slug": "personas", "nombre": "Personas", "que": "Nómina del equipo", "dueno": "Beto Prueba",
         "proyectos": [], "panorama": {"fecha": "2026-11-30", "texto": OVERVIEWS["personas"]},
         "prioridades": [], "legible": True},
    ]
    accounts = {
        "id": "ventas--cuentas", "area": "ventas", "slug": "cuentas", "nombre": "Cuentas",
        "objetivo": "Llevar las cuentas grandes de la propuesta a la firma.", "dueno": "Ana Prueba",
        "pasos": [dict(p) for p in ACCOUNT_STEPS],
        "en_corto": f"2026-12-01 · {STATUS}.\n- **Falta decidir:** {STILL_TO_DECIDE}.\n- **Riesgo:** la llamada venció.",
        "decisiones": [{"fecha": "2026-11-30", "titulo": DECISION, "decidio": "Ana Prueba"},
                       {"fecha": "2026-11-20", "titulo": "Cliente Uno entra por la propuesta base", "decidio": "Ana Prueba"}],
        "sesiones": [{"fecha": "2026-12-01", "titulo": SESSION_TITLE, "avances": "Se mandó la propuesta.", "quien": "Ana Prueba"}],
        "entregables": [
            {"archivo": "kit-cuentas.md", "titulo": IN_FORCE, "estado": "vigente", "actualizado": "2026-09-10",
             "descripcion": "guía para preparar una cuenta"},
            {"archivo": "oferta-preliminar.md", "titulo": DRAFT, "estado": "borrador", "actualizado": "2026-11-28",
             "descripcion": "la oferta antes de revisarla"},
            {"archivo": "propuesta-vieja.md", "titulo": REPLACED, "estado": "reemplazado", "actualizado": "2026-05-01",
             "descripcion": "la de antes"}],
        # «taller» holds counts; «piezas» also brings a workshop note with its title, as the generator leaves it
        "que_hay": {"taller": dict(WORKSHOP),
                    "piezas": [{"archivo": WORKSHOP_FILE + ".md", "nombre": WORKSHOP_FILE, "titulo": WORKSHOP_TITLE,
                                "estado": "borrador", "actualizado": "2026-11-29", "tipo": "taller"}]},
        "escribe": True, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-01"}
    prices = {
        "id": "ventas--precios", "area": "ventas", "slug": "precios", "nombre": "Precios",
        "objetivo": "Ordenar los precios.", "dueno": "Beto Prueba",
        "pasos": [{"texto": PRICES_STEP, "fecha": "2026-11-20"}],
        "en_corto": f"2026-11-25 · En pausa.\n- **Falta decidir:** {PRICES_TO_DECIDE}.",
        "decisiones": [], "sesiones": [], "entregables": [],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": False, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-11-25"}
    support = {
        "id": "operacion--soporte", "area": "operacion", "slug": "soporte", "nombre": "Soporte",
        "objetivo": "Responder a los clientes.", "dueno": "Ana Prueba",
        "pasos": [{"texto": "Responder los tickets abiertos", "fecha": "2026-12-04"}],
        "en_corto": "2026-12-02 · Al día.", "decisiones": [], "sesiones": [],
        "entregables": [{"archivo": "guion-soporte.md", "titulo": "Guion de soporte", "estado": "vigente",
                         "actualizado": "2026-10-01", "descripcion": "cómo se atiende"}],
        "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": True, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-02"}
    return {"meta": {"organizacion": "Organización de prueba", "snapshot": TODAY, "tablero_de": "ana@ejemplo.test"},
            "areas": areas, "proyectos": [accounts, prices, support],
            "enfoque": {"grupos": [{"titulo": FOCUS, "razon": "La llamada venció.",
                                    "sesion": "abre sesión de ventas/cuentas"}]},
            "cambios": [], "hoy": TODAY}


# ---------- take the block out of the page and run it with node ----------
_JS = r'''
const fs = require("fs");
const [blockF, name, argsF] = process.argv.slice(2);
const done = (o) => { process.stdout.write(JSON.stringify(o)); };
let f;
try {
  f = new Function(fs.readFileSync(blockF, "utf8") + "\n; return " + name + ";")();
} catch (e) { done({ _error: "the block could not be loaded or does not define " + name + ": " + e }); process.exit(0); }
if (typeof f !== "function") { done({ _error: "the block does not define the function " + name }); process.exit(0); }
let r;
try { r = f(...JSON.parse(fs.readFileSync(argsF, "utf8"))); }
catch (e) { done({ _error: name + "(...) threw: " + e }); process.exit(0); }
done({ _r: r === undefined ? null : r });
'''


def page_text():
    if not VIEW.is_file():
        raise flow.Montaje(f"the board's page is not at {VIEW}")
    return VIEW.read_text(encoding="utf-8", errors="replace")


def block(problems, function):
    lines = page_text().split("\n")
    begin = [i for i, l in enumerate(lines) if l.lstrip().startswith(BLOCK_START)]
    ends = [i for i, l in enumerate(lines) if l.lstrip().startswith(BLOCK_END)]
    if len(begin) != 1 or len(ends) != 1 or ends[0] <= begin[0]:
        problems.append(f"the board's page has no block between a line «{BLOCK_START}» and another «{BLOCK_END}» "
                        f"(there are {len(begin)} starts and {len(ends)} ends): there is no {function} to run")
        return None
    return "\n".join(lines[begin[0] + 1:ends[0]])


def run_js(function, args, problems):
    """What function(*args) of the «paginas» block gives, run with node, or None with the reason in problems."""
    node = shutil.which("node")
    if not node:
        raise flow.Montaje(f"there is no node in the PATH: the page's {function} runs with it")
    b = block(problems, function)
    if b is None:
        return None
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-"))
    atexit.register(shutil.rmtree, tmp, True)
    (tmp / "bloque.js").write_text(b, encoding="utf-8")
    (tmp / "args.json").write_text(json.dumps(list(args), ensure_ascii=False), encoding="utf-8")
    (tmp / "correr.js").write_text(_JS, encoding="utf-8")
    try:
        r = subprocess.run([node, str(tmp / "correr.js"), str(tmp / "bloque.js"), function, str(tmp / "args.json")],
                           cwd=str(tmp), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True, errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        problems.append(f"{function}(...) took more than 60 seconds")
        return None
    try:
        o = json.loads(([l for l in r.stdout.splitlines() if l.strip()] or [""])[-1])
        if not isinstance(o, dict):
            raise ValueError
    except ValueError:
        problems.append(f"node did not return what {function} gives (it exited with {r.returncode}): {r.stderr.strip()[-200:]}")
        return None
    if "_error" in o:
        problems.append(o["_error"])
        return None
    return o.get("_r")


def html_of(function, args, problems):
    """The HTML (a string) one of the page functions returns, or None with the reason."""
    before = len(problems)
    r = run_js(function, args, problems)
    if len(problems) > before:
        return None
    if not isinstance(r, str):
        problems.append(f"{function}(...) returned {json.dumps(r, ensure_ascii=False)[:120]}, not a string of HTML")
        return None
    return r


def your_turn(D, problems):
    before = len(problems)
    r = run_js("teToca", [D], problems)
    if len(problems) > before:
        return None
    if not isinstance(r, list) or any(not isinstance(x, dict) for x in r):
        problems.append(f"teToca(D) returned {json.dumps(r, ensure_ascii=False)[:120]}, not a list of objects")
        return None
    return r


# ---------- read the HTML ----------
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class _Elements(HTMLParser):
    """The elements that carry an attribute, with their attributes and their text."""

    def __init__(self, attribute):
        super().__init__(convert_charrefs=True)
        self.attribute, self.open_ones, self.found = attribute, [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for e in self.open_ones:
            if tag not in VOID_TAGS:
                e["prof"] += 1
        if self.attribute in a:
            e = {"tag": tag, "attrs": a, "texto": [], "prof": 0 if tag not in VOID_TAGS else -1}
            self.found.append(e)
            if tag not in VOID_TAGS:
                self.open_ones.append(e)

    def handle_startendtag(self, tag, attrs):
        a = dict(attrs)
        if self.attribute in a:
            self.found.append({"tag": tag, "attrs": a, "texto": [], "prof": -1})

    def handle_endtag(self, tag):
        if tag in VOID_TAGS:
            return
        remaining = []
        for e in self.open_ones:
            if e["prof"] == 0:
                continue   # it closes
            e["prof"] -= 1
            remaining.append(e)
        self.open_ones = remaining

    def handle_data(self, data):
        for e in self.open_ones:
            e["texto"].append(data)


def elements(h, attribute):
    """[(attributes, text)] of the elements of h that carry that attribute, in order."""
    p = _Elements(attribute)
    p.feed(h)
    p.close()
    return [(e["attrs"], clean("".join(e["texto"]))) for e in p.found]


def clean(t):
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def text_of(h):
    """The text of a piece of HTML, without tags."""
    return clean(re.sub(r"<[^>]*>", " ", h or ""))


def headings(h):
    """[(text, start, end)] of the <h3> of h."""
    return [(text_of(m.group(1)), m.start(), m.end()) for m in re.finditer(r"<h3\b[^>]*>(.*?)</h3\s*>", h, re.S | re.I)]


def check_order(problems, what, h, expected_all):
    """That each expected heading is there once as an <h3>, in that order."""
    ts = [t for t, _, _ in headings(h)]
    for e in expected_all:
        n = ts.count(e)
        if n != 1:
            problems.append(f"{what} has {n} <h3> «{e}» (it must have one); its <h3>: {ts}")
    seen = [t for t in ts if t in expected_all]
    if seen != expected_all and all(ts.count(e) == 1 for e in expected_all):
        problems.append(f"{what} has its sections in the order {seen}, not {expected_all}")


def section(h, title):
    """The HTML between the <h3> «title» and the next <h3> (or the end); '' if it is not there."""
    ts = headings(h)
    for i, (t, _, end) in enumerate(ts):
        if t == title:
            return h[end:ts[i + 1][1]] if i + 1 < len(ts) else h[end:]
    return ""


def no_tabs(problems, what, h):
    if re.search(r"""role\s*=\s*["']?tab(list)?\b""", h):
        problems.append(f"{what} has role=\"tab\" or role=\"tablist\": tabs remain")
    for word in ("Consulta", "Agenda"):
        if re.search(r"\b" + word + r"\b", h):
            problems.append(f"{what} says «{word}»")


def scenarios(inf):
    # (esencial) Home without tabs
    problems = []
    D = sample()
    h = html_of("paginaInicio", [D], problems)               # without «ver»: the default
    turn = your_turn(D, problems)
    if turn is not None:
        bad = [x for x in turn if x.get("tipo") not in TURN_KINDS]
        if bad:
            problems.append(f"teToca(D) brings kinds outside {TURN_KINDS}: {json.dumps(bad[:2], ensure_ascii=False)}")
        texts = [str(x.get("texto", "")) for x in turn]
        for step in OVERDUE:
            if not any(step in t for t in texts):
                problems.append(f"«Te toca» does not bring the overdue step «{step}»")
        if not any(STILL_TO_DECIDE in t for t, x in zip(texts, turn) if x.get("tipo") == "decidir"):
            problems.append(f"«Te toca» does not bring, as «decidir», the status's «Falta decidir» («{STILL_TO_DECIDE}»)")
        if any(x.get("proyecto") in ("ventas--precios", "Precios") or PRICES_STEP in t or PRICES_TO_DECIDE in t
               for t, x in zip(texts, turn)):
            problems.append("«Te toca» brings something from ventas--precios, a project where the viewer does not write")
    if h is not None:
        check_order(problems, "home", h, H_HOME)
        no_tabs(problems, "home", h)
        # «Cómo va cada área»: one line per area, from its status
        lines = elements(section(h, "Cómo va cada área"), "data-area")
        for a in D["areas"]:
            its_own = [t for at, t in lines if at.get("data-area") == a["slug"]]
            if len(its_own) != 1:
                problems.append(f"«Cómo va cada área» has {len(its_own)} elements data-area=\"{a['slug']}\" (it must have one)")
            elif OVERVIEWS[a["slug"]] not in its_own[0]:
                problems.append(f"the line of «{a['slug']}» does not bring its status («{OVERVIEWS[a['slug']]}»): «{its_own[0][:160]}»")
        # «Te toca»: seven in view and a link with the total
        rows = elements(h, "data-toca")
        all_link = elements(h, "data-todo")
        if turn is not None:
            if len(turn) <= 7:
                problems.append(f"teToca(D) brings {len(turn)} items, and the sample leaves more than seven")
            else:
                if len(rows) != 7:
                    problems.append(f"home shows {len(rows)} rows data-toca, not seven (there are {len(turn)})")
                else:
                    for i, ((_, t), x) in enumerate(zip(rows, turn)):
                        if str(x.get("texto", ""))[:25] not in t:
                            problems.append(f"row {i + 1} of «Te toca» is not item {i + 1} of teToca(D) "
                                            f"(«{str(x.get('texto'))[:40]}»): «{t[:80]}»")
                            break
                if len(all_link) != 1:
                    problems.append(f"home has {len(all_link)} elements data-todo (it must have one)")
                elif not re.search(r"(?<!\d)" + str(len(turn)) + r"(?!\d)", all_link[0][1]):
                    problems.append(f"the data-todo link does not say the total, {len(turn)}: «{all_link[0][1]}»")
        for _, t in rows:
            if PRICES_STEP in t or PRICES_TO_DECIDE in t:
                problems.append("a row of «Te toca» is from ventas--precios, where the viewer does not write")
        # «Por dónde empezar»
        if FOCUS not in text_of(section(h, "Por dónde empezar")):
            problems.append(f"«Por dónde empezar» does not bring the focus group («{FOCUS}»)")
    # with ver.todo, every row and no link
    h2 = html_of("paginaInicio", [D, {"todo": True, "docs": "vigentes"}], problems)
    if h2 is not None and turn is not None:
        n = len(elements(h2, "data-toca"))
        if n != len(turn):
            problems.append(f"with ver.todo home shows {n} rows data-toca, not the {len(turn)}")
        if elements(h2, "data-todo"):
            problems.append("with ver.todo home still has the data-todo link")
        if PRICES_STEP in h2 or PRICES_TO_DECIDE in h2:
            problems.append("with ver.todo home brings what is from ventas--precios, where the viewer does not write")
    # the index has no tabs or Consulta group either
    i = html_of("indice", [D, ""], problems)
    if i is not None:
        no_tabs(problems, "the index", i)
    inf.escenario("Home without tabs (esencial)", problems)


if __name__ == "__main__":   # the other P59_* import what they share from here
    flow.principal("P59", scenarios)
