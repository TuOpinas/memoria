#!/usr/bin/env python3
"""P21 · Lines that can be followed (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- No line passes over a box. Given the designs of product-design and plugin-memoria as samples, When their three
  drawings open, Then every line runs in right angles and crosses no box but the two it joins.
- A verb sits on a free stretch. Given a relation with its verb, When the drawing opens, Then the verb overlaps no
  box and no other verb.
- Text keeps its size. Given a drawing wider than the page, When it opens, Then it scrolls sideways and its text is
  not drawn smaller than 13 px.
- A long label wraps. Given a box or a container whose label does not fit one line, When the drawing opens, Then
  the label takes a second line; if it still does not fit it is cut and the whole text is in its tooltip.

Through F5's two entries: the board generator on P05_readers.py's sample root, with the «Componentes», «Datos» and
«Infraestructura» sections of the two samples below, and the function trazarDesarrollo(diseno) of the board's page
(the block between «// >>> trazado» and «// <<< trazado» of view.html), which is taken out as text and run with node
on the «diseno» the generator left. Sideways scrolling on screen is left for the verification: RESUMEN.md says so.
P19 and P20 import from here how the drawing is taken out and run, and the two samples; P25, how a block of the page
is taken out and run.
Usage, from the repository root: python3 -I tests/acceptance/P21_lines_that_follow.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)
import atexit, json, re, shutil, subprocess, tempfile  # noqa: E402

VISTA = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "view.html"
# 2.0.0 (P61, decisionbits-product/plugin#2026-12-01-6): the drawing left the board for the development skill's drawings
# page (drawing.html), and these tests read it there; the other blocks stay in the board's page
DIBUJO = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "drawing.html"
INICIO, FIN = "// >>> trazado", "// <<< trazado"
VISTAS = ("datos", "componentes", "infraestructura")
TOL = 0.5   # px: what is forgiven when touching an edge

# ---------- the brief's two samples, as they are (the sections the generator reads) ----------
MUESTRA_PLUGIN = '''## Componentes
| Componente | Qué hace | Dónde vive | Externo | Conecta con |
|---|---|---|---|---|
| Claude | Runs the skills, reads and writes through the person's tools | Anthropic | sí | Start notice and controls · Skills |
| Start notice and controls | The minimum opening on every conversation; asks to open the memory and keeps outputs out of it | TuOpinas/memoria:plugins/decisionbits-local/hooks/ | | Session scripts |
| Skills | The method: session, contract, style, deliverable, review, quality, director, board, development and the rest | TuOpinas/memoria:plugins/decisionbits-local/skills/ | | Session scripts · Board scripts · Subagents |
| Session scripts | Open, close, permissions, maintenance and migration of a project | TuOpinas/memoria:plugins/decisionbits-local/skills/session/*.py | | context_core · The folder |
| Board scripts | Generate the board's data, apply its queue, plan the upload and sweep for what sessions forgot | TuOpinas/memoria:plugins/decisionbits-local/skills/board/*.py | | context_core · The folder · The board |
| context_core | The rules the scripts share, inlined in each one | TuOpinas/memoria:packages/context-core/ | | |
| Subagents | Scenarios, verification in each model, follow-up | TuOpinas/memoria:plugins/decisionbits-local/agents/ | | GitHub |
| The folder | The organization's memory in Drive | Google Drive of each organization | sí | |
| The board | The page and its base, per person | Claude artifacts | sí | |
| GitHub | The repository, its checks and the published versions | GitHub | sí | |

**Flujo:** Claude → Skills → Session scripts → The folder

## Datos
| Entidad | Grupo | Qué es | Se relaciona con |
|---|---|---|---|
| Guide | Root | `guia.md`: areas, who is who, house rules; `metodo.md` beside it | |
| Area | Root | `area.md`: its status, priorities and the list of its projects | Guide (vive en) |
| Project | Project | `proyecto.md`: status, objective, scope, next steps, who takes part, development section | Area (vive en) |
| Decision | Project | An entry of `decisiones.md`, with its identifier; never edited | Project (cambia) · Session (en) |
| Session | Project | An entry of `sesiones.md`: what was done, by whom and with which version | Project (cuenta) |
| Deliverable | Project | A document of `entregables/` with its header: state, date, contribution, sources | Project (vive en) |
| Workshop note | Project | A document of `taller/`: work in progress, private to the area | Project (vive en) |
| Source | Project | Material from outside in `fuentes/`, with its inventory | Project (vive en) |
| Board data | Board | The files the board publishes: areas, projects, detail, development, suggestions | Project (lee) · Area (lee) |
| Board queue | Board | What was marked on the board and the marks of closed sessions | Project (cambia) |

**Flujo:** Session → Decision

## Infraestructura
| Pieza | Para qué | Proveedor | Cuenta | Ambiente | Conecta con |
|---|---|---|---|---|---|
| Repository and marketplace | The code, its checks and the published versions | GitHub | TuOpinas | Prod | |
| Acceptance and test checks | The suite and the acceptance tests on every pull request | GitHub | TuOpinas | CI | Repository and marketplace |
| Organization folder | Each organization's memory | Google Drive | of each organization | Prod | |
| Board page and base | One page per person, with its base | Claude | of each person | Prod | Organization folder |
| Board task | The scheduled task that brings the board up to date | Claude | of each person | Prod | Board page and base · Organization folder |
| Test root | Where a candidate is checked before the yes | Google Drive | TuOpinas | Release | |
'''

MUESTRA_PRODUCTO = '''## Componentes
| Componente | En corto | Qué hace | Dónde vive | Externo | Conecta con |
|---|---|---|---|---|---|
| Agent client | an agent of the person | Any agent that speaks the protocol; it calls the handlers on a person's behalf | The person's computer, phone or cloud session | sí | The handlers |
| Access gate | fails closed | Sign-in; who may read and write, fail closed | example/service:app/gate.py, rules.py | | |
| The handlers | open, find, save, close | The four calls the clients make | example/service:app/main.py | | Access gate · File store · The ledger |
| File store | file adapter and locks | The file adapter and the lock per path | example/service:app/files.py, locks.py | | Customer files |
| The ledger | the database | The tables, functions and policies, and the pool | example/service:schema/, app/ledger.py | | |
| Admin site | pages and forms | Pages and forms to set an account up | example/service:app/site.py | | Access gate · The ledger |
| The release | applies with a yes | Summary, release with approval, adopt | example/service:release/ | | The ledger |
| Customer files | its documents | The account's own file storage, where its documents stay | The customer's workspace | sí | |

**Flujo:** Agent client → The handlers → Access gate → The ledger

## Datos
| Entidad | En corto | Grupo | Qué es | Se relaciona con |
|---|---|---|---|---|
| Members | who belongs | People | Who belongs, and which login is which person | |
| Map | the map, and who reads | Map | The map of the account and who reads each place | Members (N:1) |
| Items | the state of each item | Items | Current state of each item | Map (vive en) · Members (N:1) |
| Links | links and context | Items | How items relate, and their context | Items (une) · Map (vive en) |
| Visits | what was read and shown | Ledger | Who worked, what they were shown and what they read | Map (en) · Members (de) |
| Requests | waits for a yes | Ledger | What an agent asked for and waits for a person's yes | Acts (se vuelve) · Items (sobre) · Map (vive en) · Members (espera a) |
| Acts | only added, never edited | Ledger | Every change and its order, never edited | Items (deja) · Map (vive en) · Members (firma) · Visits (en) |
| Labels | per language | Labels | The product's text per language | |

**Flujo:** Requests → Acts → Items

## Infraestructura
| Pieza | En corto | Para qué | Proveedor | Cuenta | Ambiente | Conecta con |
|---|---|---|---|---|---|---|
| app-server | containers | The service and the admin site, one instance | Cloud One | example-prod | Prod | app-db · Files |
| app-db | managed Postgres | PostgreSQL with point-in-time restore, and a daily export kept 90 days | Cloud One | example-prod | Prod | |
| Release, secrets, alerts | build and secret store | Build triggers, secret store, mail alerts | Cloud One | example-prod | Prod | app-server · app-db |
| api.example.com, admin.example.com | DNS | The connector and the admin site | Edge Two | example.com | Prod | app-server |
| CI | throwaway Postgres | A throwaway PostgreSQL that stands in for staging | Code Three | example | CI | |
| Files | the customer's documents | The account's documents, in its own shared storage | Workspace Four | the customer's | Prod | |
'''

MUESTRAS = (("plugin-memoria", MUESTRA_PLUGIN), ("product-design", MUESTRA_PRODUCTO))

# For the long label: one more box in «Componentes» of P05's sample, with a 70-letter name
LARGO = "Servicio que concilia cada noche los pagos de la tienda con el banco XY"
CON_LARGO = (DISENO, "| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos |\n",
             "| Panel interno | Donde la tienda prepara los pedidos | muestra/portal:panel | API · Motor de pagos |\n"
             f"| {LARGO} | Cuadra lo cobrado | muestra/portal:conciliacion | Motor de pagos |\n")


# For P19 and P20, P20's base in P05's sample. Flow cliente → pedido → producto; pedido and producto point to categoria, which is outside: categoria is the base.
# categoria points to nothing, so no line leaves it. pedido → producto, with its verb, is the other relation
CON_BASE = [(DISENO, "| Lo que un cliente pide de una vez | producto (N:M) |",
             "| Lo que un cliente pide de una vez | producto (lleva) · categoria (de) |"),
            (DISENO, "| Lo que la tienda vende | categoria (N:1) |", "| Lo que la tienda vende | categoria (vive en) |"),
            (DISENO, "\n\nDetalle: ventas/portal/entregables/datos-detalle.md",
             "\n\n**Flujo:** cliente → pedido → producto\n\nDetalle: ventas/portal/entregables/datos-detalle.md")]

def con_muestra(texto):
    """The change that puts in the design of P05's sample the «Componentes», «Datos» and «Infraestructura» sections of
    one of the two samples, in their places (the whole document is the «text that is there exactly once»)."""
    old = MUESTRA[DISENO]
    top, infra = texto.split("## Infraestructura\n", 1)
    i, j = old.index("## Componentes\n"), old.index("## Conceptos\n")
    new = old[:i] + top.rstrip("\n") + "\n\n" + old[j:]
    k, m = new.index("## Infraestructura\n"), new.index("## Prototipo\n")
    new = new[:k] + "## Infraestructura\n" + infra.rstrip("\n") + "\n\n" + new[m:]
    return (DISENO, old, new)


# ---------- take the block out of the page and run it with node ----------
_JS = r'''
const fs = require("fs");
const [blockF, name, argsF] = process.argv.slice(2);
const done = (o) => { process.stdout.write(JSON.stringify(o)); };
let f;
try {
  f = new Function(fs.readFileSync(blockF, "utf8") + "\n; return " + name + ";")();
} catch (e) { done({ _error: "the block could not be loaded: " + e }); process.exit(0); }
if (typeof f !== "function") { done({ _error: "the block does not define the function " + name }); process.exit(0); }
let r;
try { r = f(...JSON.parse(fs.readFileSync(argsF, "utf8"))); }
catch (e) { done({ _error: name + "(...) threw: " + e }); process.exit(0); }
done({ _r: r === undefined ? null : r });
'''


def bloque(problemas, inicio=INICIO, fin=FIN, funcion="trazarDesarrollo"):
    """The text between the line that starts with «inicio» and the one that starts with «fin» of view.html (the
    drawing's, of drawing.html), or None with the reason why."""
    page = DIBUJO if inicio == INICIO else VISTA
    if not page.is_file():
        raise flow.Montaje(f"the page is not at {page}")
    lines = page.read_text(encoding="utf-8", errors="replace").split("\n")
    starts = [i for i, l in enumerate(lines) if l.lstrip().startswith(inicio)]
    ends = [i for i, l in enumerate(lines) if l.lstrip().startswith(fin)]
    if len(starts) != 1 or len(ends) != 1 or ends[0] <= starts[0]:
        problemas.append(f"the board's page does not carry a block between a line «{inicio}» and another «{fin}» "
                         f"(there are {len(starts)} starts and {len(ends)} ends): there is no {funcion} to run")
        return None
    return "\n".join(lines[starts[0] + 1:ends[0]])


def correr(inicio, fin, funcion, args, problemas):
    """Takes from the page the block between «inicio» and «fin», runs it with node and returns what funcion(*args)
    gives, or None with the reason in problemas. Without node in the PATH, the test is not set up."""
    node = shutil.which("node")
    if not node:
        raise flow.Montaje(f"there is no node in the PATH: the page's {funcion} runs with it")
    b = bloque(problemas, inicio, fin, funcion)
    if b is None:
        return None
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-bloque-"))
    atexit.register(shutil.rmtree, tmp, True)
    (tmp / "bloque.js").write_text(b, encoding="utf-8")
    (tmp / "args.json").write_text(json.dumps(list(args), ensure_ascii=False), encoding="utf-8")
    (tmp / "correr.js").write_text(_JS, encoding="utf-8")
    try:
        r = subprocess.run([node, str(tmp / "correr.js"), str(tmp / "bloque.js"), funcion, str(tmp / "args.json")],
                           cwd=str(tmp), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           text=True, errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        problemas.append(f"{funcion}(...) took over 60 seconds")
        return None
    try:
        o = json.loads(([l for l in r.stdout.splitlines() if l.strip()] or [""])[-1])
        if not isinstance(o, dict):
            raise ValueError
    except ValueError:
        problemas.append(f"node did not return what {funcion} gives (exited with {r.returncode}): {r.stderr.strip()[-200:]}")
        return None
    if "_error" in o:
        problemas.append(o["_error"])
        return None
    return o.get("_r")


def trazar(diseno, problemas):
    """What trazarDesarrollo(diseno) of the page's block returns, run with node, or None with the reason why."""
    if not isinstance(diseno, dict):
        if not shutil.which("node"):
            raise flow.Montaje("there is no node in the PATH: the page's drawing runs with it")
        problemas.append(f"«diseno» is {json.dumps(diseno, ensure_ascii=False)[:80]}: there is nothing to draw")
        return None
    t = correr(INICIO, FIN, "trazarDesarrollo", [diseno], problemas)
    if t is None:
        return None
    if not isinstance(t, dict) or any(k not in t for k in VISTAS):
        problemas.append(f"trazarDesarrollo(diseno) returned {json.dumps(t, ensure_ascii=False)[:120]}, not "
                         "{\"datos\", \"componentes\", \"infraestructura\"}")
        return None
    return t


def dibujo(t, vista, problemas):
    """The drawing's view (datos, componentes or infraestructura) as a dict, or None with the reason why."""
    v = t.get(vista)
    if not isinstance(v, dict):
        problemas.append(f"the drawing of «{vista}» is {json.dumps(v, ensure_ascii=False)[:80]}, and the section has rows")
        return None
    for k, kind in (("cajas", list), ("contenedores", list), ("lineas", list), ("verbos", list), ("leyenda", list)):
        if not isinstance(v.get(k), kind):
            problemas.append(f"«{k}» of the drawing of «{vista}» is {json.dumps(v.get(k), ensure_ascii=False)[:80]}, not a list")
            return None
    return v


def num(*xs):
    return all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in xs)


def rect(o):
    """(x, y, w, h) of a drawing object, or None if they are not numbers."""
    if not isinstance(o, dict) or not num(o.get("x"), o.get("y"), o.get("w"), o.get("h")):
        return None
    return float(o["x"]), float(o["y"]), float(o["w"]), float(o["h"])


def solapan(r1, r2):
    """Whether two rectangles share area (touching at the edge does not count)."""
    ax, ay, aw, ah = r1
    bx, by, bw, bh = r2
    return min(ax + aw, bx + bw) - max(ax, bx) > TOL and min(ay + ah, by + bh) - max(ay, by) > TOL


def cruza(p, q, r):
    """Whether the straight stretch p-q (horizontal or vertical) passes through the inside of r."""
    x, y, w, h = r
    (x1, y1), (x2, y2) = p, q
    if abs(y1 - y2) <= TOL:   # horizontal
        return y + TOL < y1 < y + h - TOL and min(max(x1, x2), x + w - TOL) - max(min(x1, x2), x + TOL) > 0
    if abs(x1 - x2) <= TOL:   # vertical
        return x + TOL < x1 < x + w - TOL and min(max(y1, y2), y + h - TOL) - max(min(y1, y2), y + TOL) > 0
    return False


def en(p, r):
    """Whether the point p falls in the rectangle r or 12 px from it at most (the arrowhead's place)."""
    x, y, w, h = r
    return x - 12 <= p[0] <= x + w + 12 and y - 12 <= p[1] <= y + h + 12


def ids(v):
    """{title: id} of a drawing's boxes."""
    return {c.get("titulo"): c.get("id") for c in v["cajas"] if isinstance(c, dict)}


def filas(dis, vista):
    """The names of the rows of a view's section, and the pairs (from, to) drawn with a line (in «Datos», without
    those going to the base or leaving it)."""
    part = {"datos": "entidades", "componentes": "componentes", "infraestructura": "infraestructura"}[vista]
    rows = [f for f in (saca(dis, part) or []) if isinstance(f, dict) and isinstance(f.get("nombre"), str)]
    names = [f["nombre"] for f in rows]
    pairs = []
    base = saca(dis, "datos_disposicion", "abajo") or [] if vista == "datos" else []
    for f in rows:
        if vista == "datos" and f["nombre"] in base:
            continue   # what leaves the base is not drawn (P20: no line reaches it or leaves it)
        if vista == "datos":
            targets = [r.get("con") for r in (f.get("relaciones") or []) if isinstance(r, dict) and r.get("base") is not True]
        else:
            targets = list(f.get("conecta_con") or [])
        pairs += [(f["nombre"], c) for c in targets if c in names]
    return names, pairs


def hay_linea(v, a, b):
    """Whether some line of the drawing joins boxes a and b (either way)."""
    return any(isinstance(l, dict) and {l.get("a"), l.get("b")} == {a, b} for l in v["lineas"])


def rotulo(problemas, que, lineas, titulo, largo=False):
    """A label of 1 or 2 lines: whole on one; if not, on two whose text together is the title; if not that either, cut
    with «…» at the end of the second. largo: it must go on two lines."""
    if not isinstance(titulo, str) or not titulo.strip():
        problemas.append(f"{que} carries no «titulo» (the tooltip's whole text)")
        return
    if not isinstance(lineas, list) or not 1 <= len(lineas) <= 2 or not all(isinstance(l, str) for l in lineas):
        problemas.append(f"the label of {que} is {json.dumps(lineas, ensure_ascii=False)}, not a list of 1 or 2 lines")
        return
    joined = " ".join(lineas)
    if largo and len(lineas) != 2:
        problemas.append(f"{que} has a {len(titulo)}-letter name and its label goes on one line: "
                         f"{json.dumps(lineas, ensure_ascii=False)}")
    if len(lineas) == 1:
        if lineas[0] != titulo:
            problemas.append(f"the label of {que} is «{lineas[0]}» on one single line, and its title is «{titulo}»: "
                             "if it does not fit, it goes on to a second line before being cut")
        return
    if lineas[0].endswith("…"):
        problemas.append(f"the label of {que} is cut on the first line: {json.dumps(lineas, ensure_ascii=False)}")
        return
    norm = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
    if lineas[1].endswith("…"):
        shown = lineas[1][:-1].rstrip()
        if not (norm(titulo).startswith(norm(lineas[0] + " " + shown)) or norm(titulo).startswith(norm(lineas[0] + shown))):
            problemas.append(f"the cut label of {que} ({json.dumps(lineas, ensure_ascii=False)}) is not the start of its "
                             f"title «{titulo}»")
    elif norm(joined) != norm(titulo) and "".join(lineas) != titulo:
        problemas.append(f"the two lines of the label of {que} ({json.dumps(lineas, ensure_ascii=False)}) are not, together, its "
                         f"title «{titulo}»")


def trazados(problemas_por, cuales=None):
    """Generates each design's sample and draws it: {name: (diseno, drawing)}. What fails goes to problemas_por[name]."""
    out = {}
    for name, text in MUESTRAS if cuales is None else cuales:
        ps = problemas_por.setdefault(name, [])
        d = pestana(*generar([con_muestra(text)] if text else [CON_LARGO]), ps)
        des = saca(d, "diseno") if d is not None else None
        t = trazar(des, ps) if d is not None else None
        out[name] = (des, t)
    return out


def escenarios(rep):
    earlier = {}
    made = trazados(earlier)   # the two samples, generated and drawn once for the four scenarios

    def each_view(problems, check):
        for name, (des, t) in made.items():
            problems += [f"{name}: {p}" for p in earlier[name]]
            if t is None:
                continue
            for view in VISTAS:
                v = dibujo(t, view, problems)
                if v is not None:
                    check(f"{view} of {name}", des, view, v, problems)

    # 1 · No line passes over a box: in right angles, and crossing no box but the two it joins.
    #     Added: each row is a box and each relation or connection that is drawn has its line, so that it does not pass empty
    def lines(what, des, view, v, problems):
        names, pairs = filas(des, view)
        box = ids(v)
        missing = [n for n in names if n not in box]
        if missing:
            problems.append(f"in {what}, there is no box titled {json.dumps(missing, ensure_ascii=False)}")
        for a, b in pairs:
            if a in box and b in box and not hay_linea(v, box[a], box[b]):
                problems.append(f"in {what}, «{a}» → «{b}» has no line")
        rects = {c.get("id"): rect(c) for c in v["cajas"] if isinstance(c, dict)}
        for l in v["lineas"]:
            pts = l.get("puntos") if isinstance(l, dict) else None
            if not isinstance(pts, list) or len(pts) < 2 or not all(isinstance(p, list) and len(p) == 2 and num(*p) for p in pts):
                problems.append(f"in {what}, a line does not carry at least two points [x, y]: {json.dumps(l, ensure_ascii=False)[:120]}")
                continue
            a, b = l.get("a"), l.get("b")
            if rects.get(a) is None or rects.get(b) is None:
                problems.append(f"in {what}, the line {a} → {b} does not join two boxes of the drawing")
                continue
            if not en(pts[0], rects[a]) or not en(pts[-1], rects[b]):
                problems.append(f"in {what}, the line {a} → {b} does not leave its box or does not reach the other")
            for p, q in zip(pts, pts[1:]):
                if abs(p[0] - q[0]) > TOL and abs(p[1] - q[1]) > TOL:
                    problems.append(f"in {what}, the line {a} → {b} has a diagonal stretch: {p} → {q}")
                    continue
                for cid, r in rects.items():
                    if cid not in (a, b) and r is not None and cruza(p, q, r):
                        problems.append(f"in {what}, the line {a} → {b} passes over the box {cid} ({p} → {q})")
    problems = []
    each_view(problems, lines)
    rep.escenario("No line passes over a box", problems)

    # 2 · A verb sits on a free stretch: it overlaps no box and no other verb. Each relation with a verb that is
    #     drawn (neither towards the base nor from it) has its own (both samples carry them in «Datos»)
    def verbs(what, des, view, v, problems):
        boxes = [(c.get("id"), rect(c)) for c in v["cajas"] if isinstance(c, dict)]
        vs = [(x, rect(x)) for x in v["verbos"] if isinstance(x, dict)]
        if view == "datos":
            box = ids(v)
            base = saca(des, "datos_disposicion", "abajo") or []
            for e in saca(des, "entidades") or []:
                if not isinstance(e, dict) or e.get("nombre") in base:
                    continue   # what leaves the base is neither drawn nor carries a verb
                for r in e.get("relaciones") or []:
                    if isinstance(r, dict) and r.get("verbo") and r.get("base") is not True:
                        a, b = box.get(e.get("nombre")), box.get(r.get("con"))
                        if not any({x.get("a"), x.get("b")} == {a, b} and x.get("t") == r["verbo"] for x, _ in vs):
                            problems.append(f"in {what}, «{e.get('nombre')}» → «{r.get('con')}» ({r['verbo']}) does not have its verb in «verbos»")
        for i, (x, r) in enumerate(vs):
            if r is None:
                problems.append(f"in {what}, the verb {json.dumps(x, ensure_ascii=False)[:80]} does not carry x, y, w, h")
                continue
            for cid, rc in boxes:
                if rc is not None and solapan(r, rc):
                    problems.append(f"in {what}, the verb «{x.get('t')}» ({x.get('a')} → {x.get('b')}) overlaps the box {cid}")
            for y, r2 in vs[i + 1:]:
                if r2 is not None and solapan(r, r2):
                    problems.append(f"in {what}, the verb «{x.get('t')}» overlaps the verb «{y.get('t')}»")
    problems = []
    each_view(problems, verbs)
    rep.escenario("A verb sits on a free stretch", problems)

    # 3 · Text keeps its size: the smallest font size of each drawing is 13 px or more
    def size(what, des, view, v, problems):
        if not num(v.get("px_min")) or v["px_min"] < 13:
            problems.append(f"in {what}, «px_min» is {json.dumps(v.get('px_min'))}, not 13 or more")
    problems = []
    each_view(problems, size)
    rep.escenario("Text keeps its size", problems)

    # 4 · A long label goes on to two lines, and if it still does not fit it is cut with the whole text in its title:
    #     every box and every container of the two samples, and a box with a 70-letter name in P05's sample
    def labels(what, des, view, v, problems):
        for c in v["cajas"]:
            if isinstance(c, dict):
                rotulo(problems, f"the box «{c.get('titulo')}» ({what})", c.get("nombre"), c.get("titulo"))
        for c in v["contenedores"]:
            if isinstance(c, dict):
                rotulo(problems, f"the container «{c.get('titulo')}» ({what})", c.get("rotulo"), c.get("titulo"))
    problems = []
    each_view(problems, labels)
    long_one = {}
    key = "P05's sample with a long name"
    des, t = trazados(long_one, [(key, None)])[key]
    problems += long_one[key]
    if t is not None:
        v = dibujo(t, "componentes", problems)
        if v is not None:
            c = [c for c in v["cajas"] if isinstance(c, dict) and c.get("titulo") == LARGO]
            if not c:
                problems.append(f"in componentes, there is no box titled «{LARGO}»")
            else:
                rotulo(problems, f"the {len(LARGO)}-letter box", c[0].get("nombre"), c[0].get("titulo"), largo=True)
    rep.escenario("A long label goes on to two lines", problems)


if __name__ == "__main__":   # P19 and P20 import what is shared from here
    flow.principal("P21", escenarios)
