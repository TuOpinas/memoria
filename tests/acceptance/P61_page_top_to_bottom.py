#!/usr/bin/env python3
"""P61 · The page reads top to bottom (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) The page reads top to bottom. A development project's page shows «Qué es» from its design, its prototypes
  as links, and its phases and pieces with the state of the last follow-up and its date. There is no tab and no drawing
  inside the page. A project without the «Desarrollo» section shows none of this.

Juanjo's answer of the same day: a design from before 2.0.0 without «Alcance» or without «Lo que está abierto» shows
what it has, and one line names the parts it lacks; nothing is shown empty.

From two sides: the board's generator (build_view.py) over the sample root of P05_readers.py, with «Alcance»,
«Lo que está abierto» and «Prototipos» added to the design, and what it writes in desarrollo/ventas--portal.json; and the
pure function paginaProyecto(D, id, ver) of the «paginas» block of view.html, run with node (as in P59) over the «D» of
P59_home_without_tabs.py with a development project added here. This file keeps what P61's tests share (the sample root
in a folder, how drawings.py and the generator are run over it, and the «D» with development): the other P61_* import
it. That the page reads well top to bottom is left to the verification: RESUMEN.md says so.

Superseded by F14B (Juanjo's board comments, 2026-12-04): the development part is now «Qué es», «Alcance», «Cómo
funciona», «Reglas», «Prototipos» (and «Dibujos del diseño técnico» when there are drawings) and «Plan», which was «Fases
y piezas»; the scope, the steps and the rules are looked for in their own sections, and the open items anywhere in the
development part. A design from before 2.0.0 names what it lacks once, with no empty list; «Alcance» is no longer
counted in that line, since it is now a section of its own (F14B_development_order.py tests its fallback).
Usage, from the repository root: python3 -I tests/acceptance/P61_page_top_to_bottom.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (Informe, principal and Montaje)
import P05_readers as P05  # noqa: E402  (the sample root MUESTRA and what it says: one single copy)
import P59_home_without_tabs as P59  # noqa: E402  (the sample «D», how the «paginas» block is run and how the HTML is read)
import atexit, copy, json, os, re, shutil, subprocess, tempfile  # noqa: E402

REPO = P05.REPO
GENERATOR = P05.GENERADOR
DRAWINGS = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawings.py"
PORTAL_ID, PORTAL = "ventas--portal", "ventas/portal"
DELIVERABLES = "ventas/portal/entregables"
DATA_PAGE = DELIVERABLES + "/modelo-de-datos.html"
ARCH_PAGE = DELIVERABLES + "/arquitectura.html"
ARCHITECTURE = DELIVERABLES + "/arquitectura.md"
H_DEVELOPMENT = ["Qué es", "Alcance", "Cómo funciona", "Reglas", "Prototipos", "Plan"]   # F14B; before: Qué es, Prototipos, Fases y piezas
DRAWING_KEYS = ("entidades", "conceptos", "componentes", "infraestructura", "grupos", "datos_disposicion",
                "componentes_flujo", "infraestructura_contenedores", "sistema")

# ---------- what is added to the sample's design («Alcance», «Lo que está abierto», «Prototipos») ----------
SCOPE = ["Pedir y pagar en línea, sin llamar", "Seguir cada pedido hasta que llega"]
OUT_OF_SCOPE = "La facturación, que vive en el sistema contable."
OPEN_ITEMS = ["Si el envío se cobra aparte, lo decide Ana Pérez", "Qué pasa con un pedido sin pagar después de un día"]
PROTO_URL = {"nombre": "Tienda navegable", "url": "https://example.test/proto"}
PROTO_PATH = {"nombre": "Pantallas del pedido", "ruta": "ventas/portal/entregables/pantallas.pdf"}   # added
DESIGN_CHANGES = [
    (P05.DISENO, "## Cómo funciona\n",
     "## Alcance\nPara qué sirve, en pocos puntos.\n" + "".join(f"{i}. {t}\n" for i, t in enumerate(SCOPE, 1))
     + f"\nNo entra: {OUT_OF_SCOPE}\n\n## Cómo funciona\n"),
    (P05.DISENO, "## Componentes\n",
     "## Lo que está abierto\n" + "".join(f"- {t}\n" for t in OPEN_ITEMS) + "\n## Componentes\n"),
    (P05.DISENO, "## Prototipo\nSin prototipo.\n",
     "## Prototipos\n" + f"- {PROTO_URL['url']} · {PROTO_URL['nombre']} · 2026-11-01\n"
     + f"- {PROTO_PATH['ruta']} · {PROTO_PATH['nombre']} · 2026-11-02\n"),
]
DESIGN_FILES = {PROTO_PATH["ruta"]: "%PDF-1.4 de muestra\n"}

# ---------- the technical tables, to move them from the design to arquitectura.md ----------
TECHNICAL_SECTIONS = ("Componentes", "Datos", "Conceptos", "Infraestructura")


def md_section(text, title):
    """The section «## title» of a markdown, with its heading and up to the next «## » (or the end)."""
    m = re.search(r"^## " + re.escape(title) + r"\n.*?(?=^## |\Z)", text, re.S | re.M)
    return m.group(0) if m else ""


def technical_tables():
    """The four technical sections of the sample's design, as they are."""
    return "".join(md_section(P05.MUESTRA[P05.DISENO], s) for s in TECHNICAL_SECTIONS)


def without_technical_tables():
    """Changes that remove the four technical sections from the sample's design."""
    return [(P05.DISENO, md_section(P05.MUESTRA[P05.DISENO], s), "") for s in TECHNICAL_SECTIONS]


ARCH_HEADER = '''---
estado: vigente
actualizado: 2026-11-16
aportacion: "La arquitectura del portal de pedidos."
basado_en: [ventas/portal/entregables/diseno.md]
---

# Arquitectura

Generada por Claude desde el diseño.

'''


def architecture_md(tables=None):
    return ARCH_HEADER + (tables if tables is not None else technical_tables())


# ---------- a sample root in a folder, and what is run over it ----------
def root(changes=(), files=None, delete=()):
    """Writes MUESTRA (of P05_readers.py) in a temporary folder, with the changes (path, text that is there only once,
    new text), the files added and the ones deleted. Returns the root's folder."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p61-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = tmp / "raiz"
    for path, text in {**P05.MUESTRA, **(files or {})}.items():
        (r / path).parent.mkdir(parents=True, exist_ok=True)
        (r / path).write_text(text, encoding="utf-8")
    for path, old, new in changes:
        p = r / path
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old[:60]}» exactly once")
        p.write_text(text.replace(old, new), encoding="utf-8")
    for path in delete:
        (r / path).unlink()
    return r


def generate_in(r):
    """Runs the board's generator over the root r, like P05's generar(). Returns (code, what it said, output)."""
    if not GENERATOR.is_file():
        raise flow.Montaje(f"the board's generator is not at {GENERATOR}")
    sal = r.parent / ("salida-" + str(len(list(r.parent.iterdir()))))
    try:
        p = subprocess.run([sys.executable, "-I", str(GENERATOR), str(r), str(sal)], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "took more than 120 seconds", sal
    return p.returncode, p.stdout, sal


def development_data(rc, output, sal, problems):
    """The JSON of desarrollo/ventas--portal.json the generator left, or None with the reason."""
    return P05.pestana(rc, output, sal, problems, dibujos_tambien=False)   # the board's part only, without the drawing pages


def has_drawings(problems):
    """That drawings.py exists; if not, it says so once (the piece does not exist: the test fails, it does not crash)."""
    if not DRAWINGS.is_file():
        problems.append(f"{DRAWINGS.relative_to(REPO)} does not exist: nothing writes the pages of the data model "
                        "and of the architecture")
        return False
    return True


def drawings(r, project=PORTAL, *extra):
    """Runs drawings.py <root> <area/project> [extra], from the repository root. Returns (code, stdout, stderr)."""
    try:
        p = subprocess.run([sys.executable, "-I", str(DRAWINGS), str(r), project, *extra], cwd=str(REPO),
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=120)
    except subprocess.TimeoutExpired:
        return None, "", "took more than 120 seconds"
    return p.returncode, p.stdout, p.stderr


def snapshot(r):
    """{relative path: (bytes, mtime_ns)} of every file of the root."""
    out = {}
    for d, _, fs in os.walk(r):
        for f in fs:
            p = pathlib.Path(d) / f
            out[str(p.relative_to(r))] = (p.read_bytes(), p.stat().st_mtime_ns)
    return out


def last_lines(t, n=3):
    return " | ".join([l for l in (t or "").splitlines() if l.strip()][-n:])


# ---------- P59's «D» with a development project ----------
def dev_by_hand(missing=()):
    """The development data of ventas--portal written by hand, with the brief's shape: two closed phases (F1, F2),
    one in progress (F3: P03 merged and P04 in progress, from the follow-up of 2026-11-20) and one pending (F4: P05 with
    no state). With missing, the design is from before 2.0.0: without those parts."""
    design = {"objetivo": P05.OBJETIVO, "alcance": list(SCOPE), "no_entra": OUT_OF_SCOPE,
              "como_funciona": list(P05.PASOS), "reglas": copy.deepcopy(P05.REGLAS), "abierto": list(OPEN_ITEMS),
              "faltan": list(missing)}
    if "Alcance" in missing:
        design["alcance"], design["no_entra"] = [], ""
    if "Lo que está abierto" in missing:
        design["abierto"] = []
    phase = lambda i, n, e, ps: {"id": i, "nombre": n, "estado": e, "piezas": ps, "version": "1.0.0"}
    piece = lambda i, n, f, e, fe: {"id": i, "nombre": n, "fase": f, "estado": e, "fecha_estado": fe, "escenarios": []}
    return {
        "fuentes": {"diseno": {"ruta": P05.DISENO, "actualizado": "2026-11-15"},
                    "plan": {"ruta": P05.PLAN, "actualizado": "2026-11-18"},
                    "seguimiento": {"ruta": P05.SEGUIMIENTO, "fecha": FOLLOW_UP_DATE}},
        "diseno": design,
        "prototipos": [dict(PROTO_URL), dict(PROTO_PATH)],
        "plan": {"fases": [phase("F1", "Base", "cerrada", ["P01"]), phase("F2", "Catálogo", "cerrada", ["P02"]),
                           phase("F3", "Pedidos", "en curso", ["P03", "P04"]), phase("F4", "Envíos", "pendiente", ["P05"])],
                 "piezas": [piece("P01", "Raíz del proyecto", "F1", "unida", "2026-10-01"),
                            piece("P02", "Lista de productos", "F2", "unida", "2026-11-01"),
                            piece("P03", "Carrito", "F3", "unida", FOLLOW_UP_DATE),
                            piece("P04", "Pago en línea", "F3", "en curso", FOLLOW_UP_DATE),
                            piece("P05", "Aviso de envío", "F4", None, None)]},
        "avisos": []}


FOLLOW_UP_DATE = "2026-11-20"
STATES_BY_HAND = {"P03": "unida", "P04": "en curso", "P05": ""}


def d_with_development(dev=None, with_key=True):
    """P59's «D» with ventas--portal (desarrollo: true) in the area ventas; D.desarrollo = {ventas--portal: dev}.
    dev None: no entry for the project (the data have not arrived yet). with_key False: D without «desarrollo»."""
    D = P59.sample()
    D["areas"][0]["proyectos"].append(PORTAL_ID)
    D["proyectos"].append({
        "id": PORTAL_ID, "area": "ventas", "slug": "portal", "nombre": "Portal",
        "objetivo": "Que los clientes hagan sus pedidos en línea.", "dueno": "Ana Prueba",
        "pasos": [{"texto": "Revisar el pago en línea", "fecha": "2026-12-08"}],
        "en_corto": "2026-12-01 · Pedidos en curso.", "decisiones": [],
        "sesiones": [{"fecha": "2026-12-01", "titulo": "Pago en línea", "avances": "Se probó el cobro.", "quien": "Ana Prueba"}],
        "entregables": [], "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
        "escribe": True, "cerrado": False, "desarrollo": True, "ultima_sesion": "2026-12-01"})
    if with_key:
        D["desarrollo"] = {} if dev is None else {PORTAL_ID: dev}
    return D


# ---------- read the page's HTML ----------
def with_tag(h, attribute):
    """[(tag, attributes, text)] of the elements of h that carry that attribute."""
    p = P59._Elements(attribute)
    p.feed(h)
    p.close()
    return [(e["tag"], e["attrs"], P59.clean("".join(e["texto"]))) for e in p.found]


# F14B, second round of Juanjo's comments (2026-12-04, decisionbits-product/plugin#2026-12-04-3): a development project's page has
# two tabs, «Proyecto» and «Desarrollo», and the development part is the second; paginaProyecto draws it with ver.tab
DEV_TAB = {"tab": "desarrollo"}
TABS = ["Proyecto", "Desarrollo"]


def no_drawing_or_tabs(problems, what, h):
    """No drawing inside the page, and no tabs but the two of a development project («Proyecto» and «Desarrollo»)."""
    if re.search(r"<svg\b", h, re.I):
        problems.append(f"{what} has an <svg>: there is a drawing inside the page")
    tabs = [P59.text_of(m.group(1)) for m in re.finditer(r"""<[a-z]+\b[^>]*\brole\s*=\s*["']tab["'][^>]*>(.*?)</[a-z]+\s*>""", h, re.S | re.I)]
    if tabs and tabs != TABS:
        problems.append(f"{what} has the tabs {tabs}, not only {TABS}")


def lis(h):
    return [P59.text_of(m.group(1)) for m in re.finditer(r"<li\b[^>]*>(.*?)</li\s*>", h, re.S | re.I)]


def empty_lists(h):
    """The empty lists of h (<ul></ul>, <ol></ol>)."""
    return re.findall(r"<(ul|ol)\b[^>]*>\s*</\1\s*>", h, re.I)


def check_data(d, problems):
    """The generator's side: what is in «Qué es», the prototypes and the plan with the last follow-up."""
    dis = P05.saca(d, "diseno") or {}
    P05.igual(problems, "diseno.objetivo", dis.get("objetivo"), P05.OBJETIVO)
    P05.igual(problems, "diseno.alcance", dis.get("alcance"), SCOPE)
    if OUT_OF_SCOPE not in str(dis.get("no_entra")):
        problems.append(f"diseno.no_entra is {json.dumps(dis.get('no_entra'), ensure_ascii=False)}, it does not bring «{OUT_OF_SCOPE}»")
    P05.igual(problems, "diseno.como_funciona", dis.get("como_funciona"), P05.PASOS)
    P05.igual(problems, "diseno.reglas", dis.get("reglas"), P05.REGLAS)
    P05.igual(problems, "diseno.abierto", dis.get("abierto"), OPEN_ITEMS)
    missing = dis.get("faltan")
    if not isinstance(missing, list):
        problems.append(f"diseno.faltan is {json.dumps(missing, ensure_ascii=False)}, not a list")
    elif any(("Alcance" in str(x) or "abierto" in str(x)) for x in missing):
        problems.append(f"diseno.faltan names parts the design does have: {json.dumps(missing, ensure_ascii=False)}")
    protos = P05.saca(d, "prototipos")
    for expected in (PROTO_URL, PROTO_PATH):
        if not isinstance(protos, list) or expected not in protos:
            problems.append(f"prototipos is {json.dumps(protos, ensure_ascii=False)[:200]}, without "
                            f"{json.dumps(expected, ensure_ascii=False)}")
    P05.igual(problems, "fuentes.seguimiento.fecha", P05.saca(d, "fuentes", "seguimiento", "fecha"), P05.FECHA_ULTIMO)
    P05.igual(problems, "the phases and their state", [(P05.saca(f, "id"), P05.saca(f, "estado"))
                                                       for f in P05.saca(d, "plan", "fases") or []],
              [("F1", "en curso"), ("F2", "pendiente")])
    seen_pieces = P05.por_clave(P05.saca(d, "plan", "piezas"), "id")
    for pid, state in P05.ULTIMO.items():
        P05.igual(problems, f"the state of {pid}", seen_pieces.get(pid, {}).get("estado"), state)
        P05.igual(problems, f"the date of the state of {pid}", seen_pieces.get(pid, {}).get("fecha_estado"), P05.FECHA_ULTIMO)


def check_page(h, problems, what):
    """The page of a development project with the data of dev_by_hand()."""
    P59.check_order(problems, what, h, H_DEVELOPMENT)   # the tab «Desarrollo» (F14B: the seven, from the top)
    no_drawing_or_tabs(problems, what, h)
    if any(t not in [x for x, _, _ in P59.headings(h)] for t in H_DEVELOPMENT):
        return   # without its sections there is nothing to look at inside: check_order() already said it
    # «Qué es» and, since F14B, «Alcance», «Cómo funciona» and «Reglas» in their own sections
    dev = h[[s for x, s, _ in P59.headings(h) if x == "Qué es"][0]:]
    for title, texts in (("Qué es", [P05.OBJETIVO]), ("Cómo funciona", P05.PASOS), ("Reglas", [r["regla"] for r in P05.REGLAS])):
        tq = P59.text_of(P59.section(h, title))
        for t in texts:
            if t not in tq:
                problems.append(f"«{title}» does not bring «{t}»")
    for t in OPEN_ITEMS:
        if t not in P59.text_of(dev):
            problems.append(f"the development part does not bring the open item «{t}»")
    items = lis(P59.section(h, "Alcance"))
    for t in SCOPE:
        if not any(t in i for i in items):
            problems.append(f"«Alcance» does not bring the scope's point «{t}» as an <li>")
    # «Prototipos»: one per prototype; the one with a url, a link that opens outside
    protos = {a.get("data-proto"): (tag, a) for tag, a, _ in with_tag(P59.section(h, "Prototipos"), "data-proto")}
    for p in (PROTO_URL, PROTO_PATH):
        if p["nombre"] not in protos:
            problems.append(f"«Prototipos» has no element data-proto=\"{p['nombre']}\" (it has {sorted(protos)})")
    if PROTO_URL["nombre"] in protos:
        tag, a = protos[PROTO_URL["nombre"]]
        if tag != "a" or a.get("href") != PROTO_URL["url"] or a.get("target") != "_blank" or "noopener" not in (a.get("rel") or "").split():
            problems.append(f"the prototype «{PROTO_URL['nombre']}» is <{tag} {a}>, not an <a href=\"{PROTO_URL['url']}\" "
                            "target=\"_blank\" rel=\"noopener\">")
    # «Plan» («Fases y piezas» until F14B)
    f = P59.section(h, "Plan")
    first = f.find("data-fase")
    date = f.find(FOLLOW_UP_DATE)
    if date < 0 or (first >= 0 and date > first):
        problems.append(f"«Plan» does not say the follow-up's date ({FOLLOW_UP_DATE}) in its header, before the phases")
    phases = {a.get("data-fase"): t for _, a, t in with_tag(f, "data-fase")}
    if sorted(phases) != ["F3", "F4"]:
        problems.append(f"«Plan» brings data-fase {sorted(phases)}, not the two not closed [F3, F4]")
    if "F3" in phases and not re.search(r"(?<!\d)[0-2] de 2 entregadas", phases["F3"]):
        problems.append(f"the phase F3 does not say «<n> de 2 entregadas»: «{phases['F3'][:120]}»")
    if "F4" in phases and not re.search(r"(?<!\d)0 de 1 entregadas", phases["F4"]):
        problems.append(f"the phase F4 does not say «0 de 1 entregadas»: «{phases['F4'][:120]}»")
    closed = [a.get("data-fases-cerradas") for _, a, _ in with_tag(f, "data-fases-cerradas")]
    if closed != ["2"]:
        problems.append(f"the two closed phases are not gathered in one element data-fases-cerradas=\"2\" (there are {closed})")
    pieces = {a.get("data-pieza"): a.get("data-estado") for _, a, _ in with_tag(f, "data-pieza")}
    for pid, state in STATES_BY_HAND.items():
        if pid not in pieces:
            problems.append(f"«Plan» has no data-pieza=\"{pid}\"")
        elif pieces[pid] != state:
            problems.append(f"data-pieza=\"{pid}\" carries data-estado={json.dumps(pieces[pid])}, not {json.dumps(state)}")
    for pid in ("P01", "P02"):
        if pid in pieces:
            problems.append(f"«Plan» lists {pid}, from a closed phase")


def scenarios(inf):
    problems = []
    # the generator's side
    r = root(DESIGN_CHANGES, DESIGN_FILES)
    d = development_data(*generate_in(r), problems)
    if d is not None:
        check_data(d, problems)
    # a design from before 2.0.0 (the sample as it is: without «Alcance» or «Lo que está abierto»): «faltan» names them
    d0 = development_data(*generate_in(root()), problems)
    if d0 is not None:
        missing = P05.saca(d0, "diseno", "faltan")
        for part in ("Alcance", "Lo que está abierto"):
            if not isinstance(missing, list) or not any(part in str(x) for x in missing):
                problems.append(f"with a design without «{part}», diseno.faltan is {json.dumps(missing, ensure_ascii=False)}: it does not name it")
        P05.igual(problems, "diseno.objetivo (design from before)", P05.saca(d0, "diseno", "objetivo"), P05.OBJETIVO)
    # the page's side
    for view in ([DEV_TAB], [{"todo": False, "docs": "vigentes", **DEV_TAB}]):
        h = P59.html_of("paginaProyecto", [d_with_development(dev_by_hand()), PORTAL_ID] + view, problems)
        if h is None:
            break
        check_page(h, problems, "the page of ventas--portal" + (" (with ver)" if view else ""))
    # a design from before: what it has, one line that names what is missing, nothing empty
    h = P59.html_of("paginaProyecto", [d_with_development(dev_by_hand(("Alcance", "Lo que está abierto"))), PORTAL_ID, DEV_TAB],
                    problems)
    if h is not None:
        q = P59.section(h, "Qué es")
        tq = P59.text_of(q)
        if "Qué es" not in [t for t, _, _ in P59.headings(h)]:
            problems.append("with a design from before, the page of ventas--portal has no <h3> «Qué es»")
        else:
            if P05.OBJETIVO not in tq:
                problems.append("with a design from before, «Qué es» does not bring the objective")
            dev = h[[s for x, s, _ in P59.headings(h) if x == "Qué es"][0]:]   # F14B: the whole development part
            n = P59.text_of(dev).count("Lo que está abierto")
            if n != 1:
                problems.append(f"with a design without «Lo que está abierto», the development part says it {n} times: it "
                                "must name it once, in the line of what is missing, with no empty section")
            if empty_lists(dev):
                problems.append(f"with a design from before, the development part brings empty lists: {empty_lists(dev)}")
    # without the data yet (D.desarrollo without the project, or D without «desarrollo»): a loading line and no error
    for D, what in ((d_with_development(None), "without D.desarrollo[ventas--portal]"),
                    (d_with_development(None, with_key=False), "without D.desarrollo")):
        h = P59.html_of("paginaProyecto", [D, PORTAL_ID], problems)
        if h is not None:
            P59.check_order(problems, f"the page of ventas--portal {what}", h, P59.H_PROJECT)
            if with_tag(h, "data-fase") or with_tag(h, "data-pieza"):
                problems.append(f"the page of ventas--portal {what} brings phases or pieces it does not have")
    # the tab «Proyecto» of a development project: its follow-up, the two tabs, and none of the development part
    h = P59.html_of("paginaProyecto", [d_with_development(dev_by_hand()), PORTAL_ID], problems)
    if h is not None:
        P59.check_order(problems, "the tab «Proyecto» of ventas--portal", h, P59.H_PROJECT)
        ts = [t for t, _, _ in P59.headings(h)]
        if any(t in ts for t in H_DEVELOPMENT):
            problems.append(f"the tab «Proyecto» of ventas--portal brings the development part: {ts}")
        tabs = [P59.text_of(m.group(1)) for m in re.finditer(r"""role\s*=\s*["']tab["'][^>]*>(.*?)</""", h, re.S | re.I)]
        if tabs != TABS:
            problems.append(f"the page of ventas--portal has the tabs {tabs}, not {TABS}")
    # a project without «Desarrollo»: none of this
    h = P59.html_of("paginaProyecto", [d_with_development(dev_by_hand()), "ventas--cuentas"], problems)
    if h is not None:
        ts = [t for t, _, _ in P59.headings(h)]
        for t in H_DEVELOPMENT:
            if t in ts:
                problems.append(f"the page of ventas--cuentas, without «Desarrollo», brings the <h3> «{t}»")
        if with_tag(h, "data-fase") or with_tag(h, "data-proto"):
            problems.append("the page of ventas--cuentas, without «Desarrollo», brings phases or prototypes")
    inf.escenario("The page reads top to bottom (esencial)", problems)


if __name__ == "__main__":   # the other P61_* import what they share from here
    flow.principal("P61", scenarios)
