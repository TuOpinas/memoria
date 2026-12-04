"""The board's «Desarrollo» tab (1.28.0, P05): reads the design, the plan and the newest follow-up entry of a development
project and says what it cannot read or what does not match, instead of failing. Pure functions: text in, data out.
The board's generator and the follow-up's `follow_up.py` (1.32.0) import it; the scripts that open a session do not
carry it.
"""
from __future__ import annotations

import re
from typing import Callable

from .development import (key, _sections, _nfc, _clean, SEPARATOR, DevSection, DESIGN, PLAN, FOLLOW_UP, TO_BUILD,
                          ARCHITECTURE, URL)

__all__ = ["read_design", "read_proposal", "drawing_pages", "DRAWING_PAGES", "read_plan", "read_follow_up", "design_detail_path", "development_view", "vista_desarrollo",
           "drawings_view", "follow_up_pulls", "datos_por_grupos", "el_sistema", "scenarios_to_verify", "escenarios_a_verificar", "essential_title", "read_outside_design", "point4_pending",
           "phase_notes"]


# ── the design, the plan and the follow-up, for the board's «Desarrollo» tab (1.28.0) ─────────────────────────────

def _header(text: str) -> dict:
    """The «key: value» lines of a front matter, by key (only what the view needs: «actualizado»)."""
    m = re.match(r"^---\n(.*?)\n---\n", _nfc(text), re.S)
    out = {}
    for line in (m.group(1).split("\n") if m else []):
        k, _, v = line.partition(":")
        if v:
            out[key(k)] = v.strip().strip('"')
    return out


def _cells(line: str) -> list:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _table(lines: list) -> tuple:
    """The first Markdown table in `lines`: (titles, rows as lists of cells), or ([], []) without one."""
    i = next((n for n, l in enumerate(lines) if l.strip().startswith("|")), None)
    if i is None or i + 1 >= len(lines) or not re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
        return [], []
    titles, rows = _cells(lines[i]), []
    for l in lines[i + 2:]:
        if not l.strip().startswith("|"):
            break
        rows.append(_cells(l))
    return titles, rows


def _columns(titles: list, wanted: list, what: str, warn) -> dict:
    """Where each wanted column is, by key; a missing one is named in a warning and maps to None."""
    at = {key(t): n for n, t in enumerate(titles)}
    out = {}
    for w in wanted:
        out[w] = at.get(key(w))
        if out[w] is None:
            warn(f"a la tabla de «{what}» le falta la columna «{w}»")
    return out


def _cell(row: list, n) -> str:
    return _clean(row[n]) if n is not None and n < len(row) else ""


def _optional(titles: list, name: str):
    """Where an optional column is, by key, or None without it: its absence is not warned."""
    return {key(t): n for n, t in enumerate(titles)}.get(key(name))


def _unique(items: list, what: str, warn) -> list:
    """The rows of a table with a name seen once (1.29.1): a repeated name is warned and only its first row is kept,
    because the drawing places one box per name."""
    seen, out = set(), []
    for i in items:
        if i["nombre"] in seen:
            warn(f"«{i['nombre']}» está dos veces en «{what}»: se dibuja la primera fila")
            continue
        seen.add(i["nombre"])
        out.append(i)
    return out


def _roles(names: list, edges: list, flow, outside=()) -> dict:
    """Each box's role in its drawing (1.29.1, P19): «flujo», «destino» or «resto». `edges` are the drawn lines (a, b);
    `flow` the names of the section's «Flujo:» line, or None without one; `outside` what always goes with the rest (what
    is external, the shared base)."""
    into, out_ = {}, {}
    for a, b in edges:
        out_[a] = out_.get(a, 0) + 1
        into[b] = into.get(b, 0) + 1
    roles = {}
    for n in names:
        if n in outside:
            roles[n] = "resto"
        elif flow is not None and n in flow:
            roles[n] = "flujo"
        elif into.get(n) and not out_.get(n):
            roles[n] = "destino"
        elif flow is None and (into.get(n) or out_.get(n)):
            roles[n] = "flujo"
        else:
            roles[n] = "resto"
    return roles


def _list(cell: str) -> list:
    return [x.strip() for x in SEPARATOR.split(cell) if x.strip()]


# The identifier of a piece or a phase: letters, digits and at most one letter at the end (P01, H22a), as the tests
# control reads it. The readers here and the board's generator use this one definition (review of 1.30.0, finding 3).
PIECE_ID = r"[A-Za-z]+\d+[A-Za-z]?"
BASE = "base"   # in a design's «Pieza» column: the box was built before the plan, and shows as delivered (P47)


def piece_key(raw: str) -> str:
    """«p02A» -> «P02a»: the leading letters in capitals and the final one in lower case, so plan and follow-up match."""
    m = re.match(r"^([A-Za-z]+)(\d+)([A-Za-z]?)$", raw)
    return m.group(1).upper() + m.group(2) + m.group(3).lower() if m else raw


def _piece_cell(cell: str):
    """The plan's piece a design row names in its «Pieza» column (1.32.0, P34): «P01» or «P01 · nombre» -> «P01»; None
    when empty or without the column; anything else as written, so it is named as a piece the plan does not have."""
    cell = _clean(cell or "")
    if not cell:
        return None
    if cell.strip().lower() == BASE:   # 1.32.3 (P47, #2026-11-29-7): built before the plan, whatever its case
        return BASE
    m = re.match(r"^\s*(" + PIECE_ID + r")\b", cell)
    return piece_key(m.group(1)) if m else cell


def _split_id(cell: str) -> tuple:
    """«P01 · Lista de productos» -> ("P01", "Lista de productos"); «F1» -> ("F1", ""); «P02a» -> ("P02a", "")."""
    m = re.match(r"^\s*(" + PIECE_ID + r")\s*(?:[·:—-]\s*(.*))?$", _clean(cell))
    return (piece_key(m.group(1)), (m.group(2) or "").strip()) if m else ("", _clean(cell))


def _paragraph(body: str) -> str:
    """The first paragraph of a section that is not a table, a list or a comment."""
    out = []
    for l in body.split("\n"):
        t = l.strip()
        if not t:
            if out:
                break
            continue
        if t.startswith(("|", "<!--", "#")) or re.match(r"^([-*]|\d+[.)])\s", t):
            if out:
                break
            continue
        out.append(t)
    return " ".join(out)


def design_detail_path(design_text: str) -> str:
    """The path of the line «Detalle: ruta» under «Datos», or "" without one."""
    sec = _sections(design_text).get(key("Datos"))
    m = re.search(r"^\s*\**\s*Detalle\s*\**\s*:\s*\**\s*(.+?)\s*$", sec[1], re.M) if sec else None
    return _clean(m.group(1)).lstrip("/") if m else ""


_HOW = (key("Cómo funciona"), key("How it works"))
_CARD = re.compile(r"^\s*(?:[0-9]+|[NnMm*])\s*(?::|\.\.)\s*(?:[0-9]+|[NnMm*])\s*$")


def _flow(body: str) -> list:
    """The names of a line «Flujo: A → B → C» of a section (1.29.0), in order, or None without one."""
    m = re.search(r"^[ \t]*(?:[-*][ \t]+)?\**[ \t]*Flujo[ \t]*\**[ \t]*:[ \t]*\**[ \t]*(.*?)[ \t]*$", body, re.M)
    if not m:
        return None
    text = _clean(m.group(1)).strip("* ")
    if not text or text.startswith("["):   # empty, or the template's blank left unfilled: as if it were not there
        return None
    return [x.strip() for x in re.split(r"\s*(?:→|->)\s*", text) if x.strip()]


def _known(flow, names: list, what: str, warn) -> list:
    """The flow's names that its table has, in order; the others are named in a warning."""
    by_key, out = {key(n): n for n in names}, []
    for n in flow:
        k = by_key.get(key(n))
        if k is None:
            warn(f"«Flujo:» de «{what}» nombra «{n}», que no está en la tabla")
        elif k in out:
            warn(f"«Flujo:» de «{what}» repite «{n}»: se dibuja una vez, donde sale primero")
        else:
            out.append(k)
    return out


_TECHNICAL = {key(x) for x in ("Datos", "Conceptos", "Componentes", "Infraestructura")}   # the architecture's, 2.0.0


# ── 2.0.0 (P61): what the board shows of a development project, and its two drawing pages ───────────────────────────
# The data model and the architecture are pages of their own, written beside the architecture by the development
# skill's `drawings.py` (decisionbits-product/plugin#2026-12-01-6); the board links them like a prototype when they exist.
DRAWING_PAGES = (("modelo-de-datos.html", "Modelo de datos"), ("arquitectura.html", "Arquitectura"))
# the sections «Qué es» reads, with the English names a design may carry (fixes of Juanjo's reading of F13)
_PROPOSAL_PARTS = (("Alcance", "alcance", ("Scope",)),
                   ("Lo que está abierto", "abierto", ("Open", "Open questions", "What is open")))
_OUT_OF_SCOPE = re.compile(r"^\s*\**\s*(?:No entra|Out of scope)\s*\**\s*:\s*\**\s*(.+?)\s*$", re.M)
_ITEM = re.compile(r"^\s*(?:\d+[.)]|[-*])\s+(.+)$", re.M)


def drawing_pages(architecture_path: str) -> list:
    """The two drawing pages of a project, [(path from the root, name)], beside its architecture."""
    folder = architecture_path.rsplit("/", 1)[0] if "/" in architecture_path else ""
    return [((folder + "/" if folder else "") + f, n) for f, n in DRAWING_PAGES]


def _prototype(item: str):
    """One bullet of «Prototipos»: a link or a path from the root, and what it shows («· fecha» dropped)."""
    t = _clean(item).strip()
    m = re.search(r"\[([^\]]+)\]\(([^)\s]+)\)", t) or re.search(r"`([^`]+)`", t)
    if m and m.lastindex == 2:
        target, rest = m.group(2), (t[:m.start()] + m.group(1) + t[m.end():])
    elif m:
        target, rest = m.group(1), t[:m.start()] + t[m.end():]
    else:
        first = t.split()[0] if t.split() else ""
        target, rest = first, t[len(first):]
    target = target.strip().rstrip(".,;")
    if not target or not (URL.match(target) or "/" in target or "." in target):
        return None
    parts = [x.strip(" ·—-:") for x in re.split(r"\s+·\s+", rest.strip(" ·—-:")) if x.strip(" ·—-:")]
    parts = [x for x in parts if not re.match(r"^\d{4}-\d{2}-\d{2}$", x)]
    name = parts[0] if parts else target.rstrip("/").rsplit("/", 1)[-1]
    return {"nombre": name, "url": target} if URL.match(target) else {"nombre": name, "ruta": target.lstrip("/")}


def prototypes_of(design_text: str, section_prototypes=()) -> list:
    """The prototypes of a project: those of the design's «Prototipos» (or «Prototipo») and those of the section's line,
    once each, in that order."""
    secs = _sections(design_text or "")
    body = next((secs[k][1] for k in (key("Prototipos"), key("Prototipo"), key("Prototypes")) if k in secs), "")
    out, seen = [], set()
    for x in [m.group(1) for m in _ITEM.finditer(body)] + list(section_prototypes or []):
        p = _prototype(x)
        if p and (p.get("url") or p.get("ruta")) not in seen:
            seen.add(p.get("url") or p.get("ruta"))
            out.append(p)
    return out


def read_proposal(text: str) -> tuple:
    """What the board shows of a design in «Qué es»: objective, scope as bullets and what does not enter, how it works,
    rules and what is open, and `faltan` with the parts a design from before 2.0.0 lacks (Alcance, Lo que está abierto).
    Warnings as [(part, text)]."""
    base, warnings = read_design(text, technical=False)
    warnings = [w for w in warnings if w[0] == "diseno"]   # the drawings' warnings go with their pages
    secs = _sections(text)
    out = {"objetivo": base["objetivo"], "alcance": [], "no_entra": "", "como_funciona": base["como_funciona"],
           "reglas": base["reglas"], "abierto": [], "faltan": []}
    for name, field, aliases in _PROPOSAL_PARTS:
        k = next((x for x in (key(n) for n in (name,) + aliases) if x in secs), None)
        if k is None:
            out["faltan"].append(name)
            continue
        body = secs[k][1]
        out[field] = [_clean(m.group(1)) for m in _ITEM.finditer(body) if not m.group(1).strip().startswith("[")]
        if field == "alcance":
            m = _OUT_OF_SCOPE.search(body)
            out["no_entra"] = _clean(m.group(1)) if m and not m.group(1).startswith("[") else ""
            if not out["no_entra"]:
                # «Out of scope» (or «No entra») as a section of its own, its bullets in one line
                o = next((secs[x][1] for x in (key("No entra"), key("Out of scope")) if x in secs), "")
                out["no_entra"] = " · ".join(_clean(m.group(1)) for m in _ITEM.finditer(o)) or _paragraph(o)
    return out, warnings


def read_design(text: str, detail_text=None, detail_path: str = "", technical: bool = True) -> tuple:
    """The design as the tab draws it, and its warnings as [(part, text)]. A missing section or column is named and the
    rest is returned; a «Conecta con» or a relation to something its table lacks is named and left out of the lines.
    Without `technical` (a design from 2.0.0 with no architecture generated yet), the architecture's sections are not asked
    for: «Datos», «Conceptos», «Componentes» and «Infraestructura»."""
    warnings = []
    warn = lambda part: (lambda t: warnings.append((part, t)))
    secs = _sections(text)

    def section(name, part, aliases=()):
        for k in (key(name),) + tuple(aliases):
            if k in secs:
                return secs[k][1]
        if technical or key(name) not in _TECHNICAL:
            warn(part)(f"al diseño le falta la sección «{name}»")
        return None

    out = {"objetivo": "", "como_funciona": [], "reglas": [], "entidades": [], "conceptos": [], "componentes": [],
           "infraestructura": [], "datos_disposicion": None, "componentes_flujo": None, "infraestructura_contenedores": None}
    body = section("Objetivo", "diseno", (key("Objective"), key("Goal")))
    if body is not None:
        out["objetivo"] = _paragraph(body)
    body = section("Cómo funciona", "diseno", _HOW)
    if body is not None:
        out["como_funciona"] = [m.group(1).strip() for m in re.finditer(r"^\s*(?:\d+[.)]|[-*])\s+(.+)$", body, re.M)]
        if not out["como_funciona"]:
            warn("diseno")("«Cómo funciona» no tiene pasos: van como lista numerada")
    body = section("Reglas", "diseno", (key("Rules"),))
    if body is not None:
        t, rows = _table(body.split("\n"))
        if key("Rule") in {key(x) for x in t}:   # a table in English: «Rule | Exception»
            t = ["Regla" if key(x) == key("Rule") else "Excepción" if key(x) == key("Exception") else x for x in t]
        c = _columns(t, ["Regla", "Excepción"], "Reglas", warn("diseno"))
        out["reglas"] = [{"regla": _cell(r, c["Regla"]), "excepcion": _cell(r, c["Excepción"])} for r in rows]
    for name, part, cols, fields in (
            ("Componentes", "componentes", ["Componente", "Qué hace", "Dónde vive", "Conecta con"], ["nombre", "que_hace", "donde"]),
            ("Infraestructura", "infraestructura", ["Pieza", "Para qué", "Dónde", "Conecta con"], ["nombre", "para_que", "donde"])):
        body = section(name, part)
        if body is None:
            continue
        t, rows = _table(body.split("\n"))
        keys = {key(x) for x in t}
        by_account = part == "infraestructura" and key("Proveedor") in keys
        if by_account:
            # 1.29.0 (P18): «Dónde» parted into Proveedor, Cuenta and Ambiente
            cols = ["Pieza", "Para qué", "Proveedor", "Cuenta", "Ambiente", "Conecta con"]
        # 1.32.0 (P34, #2026-11-27-13): with «Recurso», the box's name is «Recurso» and «Pieza» is the plan's piece that
        # builds it; a design written before, without «Recurso», keeps «Pieza» as the box's name
        resource = part == "infraestructura" and key("Recurso") in keys
        if resource:
            cols = ["Recurso"] + cols[1:]
        c = _columns(t, cols, name, warn(part))
        if by_account:
            items = [{"nombre": _cell(r, c[cols[0]]), "para_que": _cell(r, c["Para qué"]), "proveedor": _cell(r, c["Proveedor"]),
                      "cuenta": _cell(r, c["Cuenta"]), "ambiente": _cell(r, c["Ambiente"]),
                      # «donde» too, for a 1.28.0 page not yet republished that reads only that field
                      "donde": " · ".join(x for x in (_cell(r, c["Proveedor"]), _cell(r, c["Cuenta"]), _cell(r, c["Ambiente"])) if x),
                      "conecta_con": _list(_cell(r, c["Conecta con"]))} for r in rows]
        else:
            items = [dict(zip(fields, (_cell(r, c[x]) for x in cols[:3])), conecta_con=_list(_cell(r, c["Conecta con"]))) for r in rows]
        short = _optional(t, "En corto")
        built_by = _optional(t, "Pieza") if part == "componentes" or resource else None
        for i, r in zip(items, rows):
            i["en_corto"] = _cell(r, short)
            i["pieza"] = _piece_cell(_cell(r, built_by))
        if part == "componentes":
            # 1.29.0 (P17): an optional «Externo» column
            ext = _optional(t, "Externo")
            for i, r in zip(items, rows):
                i["externo"] = bool(re.match(r"^\s*(s[ií]|yes|x|✓|externo)\b", _cell(r, ext), re.I))
        items = _unique(items, name, warn(part))
        names = {i["nombre"] for i in items}
        for i in items:
            for o in [o for o in i["conecta_con"] if o not in names]:
                warn(part)(f"«{i['nombre']}» conecta con «{o}», que no está en «{name}»")
                i["conecta_con"].remove(o)
        out[part] = items
        if part == "componentes":
            f = _flow(body)
            if f is not None:
                out["componentes_flujo"] = _known(f, [i["nombre"] for i in items], name, warn(part))
            elif items:
                warn(part)("«Componentes» no tiene línea «Flujo:»: añade «Flujo: A → B → C» con el recorrido de la llamada "
                           "principal, y los componentes se dibujan como ese recorrido")
        elif by_account:
            boxes = {}
            for i in items:
                k = (key(i["proveedor"]), key(i["cuenta"]))
                if k not in boxes:
                    boxes[k] = {"proveedor": i["proveedor"], "cuenta": i["cuenta"], "ambiente": i["ambiente"], "piezas": []}
                boxes[k]["piezas"].append(i["nombre"])
                if i["ambiente"] and i["ambiente"] not in boxes[k]["ambiente"].split(" · "):
                    boxes[k]["ambiente"] = " · ".join(x for x in (boxes[k]["ambiente"], i["ambiente"]) if x)
            out["infraestructura_contenedores"] = list(boxes.values())
        elif items:
            warn(part)("«Infraestructura» lleva «Dónde» en una columna: pártela en «Proveedor», «Cuenta» y «Ambiente» "
                       "para que cada proveedor y cuenta se dibuje como un contenedor")
    comps, fl = out["componentes"], out["componentes_flujo"]
    edges = [(i["nombre"], o) for i in comps for o in i["conecta_con"]] + list(zip(fl or [], (fl or [])[1:]))
    roles = _roles([i["nombre"] for i in comps], edges, fl or None, {i["nombre"] for i in comps if i.get("externo")})
    for i in comps:
        i["rol"] = roles[i["nombre"]]
    infra = out["infraestructura"]
    roles = _roles([i["nombre"] for i in infra], [(i["nombre"], o) for i in infra for o in i["conecta_con"]], None)
    for i in infra:
        i["rol"] = roles[i["nombre"]]
    body = section("Datos", "datos")
    if body is not None:
        t, rows = _table(body.split("\n"))
        c = _columns(t, ["Entidad", "Grupo", "Qué es", "Se relaciona con"], "Datos", warn("datos"))
        short = _optional(t, "En corto")
        built_by = _optional(t, "Pieza")
        for r in rows:
            rel = []
            for x in (y for y in re.split(r"\s+·\s+|,\s*(?![^()]*\))", _cell(r, c["Se relaciona con"])) if y.strip()):
                m = re.match(r"^\s*([^()\s][^()]*?)\s*(?:\(([^)]*)\))?\s*$", x)
                if m:
                    # 1.29.0 (P16): a cardinality is the type; anything else between brackets is the relation's verb
                    inside = (m.group(2) or "").strip()
                    parts = [y.strip() for y in inside.split(",") if y.strip()]
                    card = [y for y in parts if _CARD.match(y)]
                    verb = [y for y in parts if not _CARD.match(y)]
                    r_ = {"con": m.group(1).strip(), "tipo": ", ".join(card)}
                    if verb:
                        r_["verbo"] = ", ".join(verb)
                    rel.append(r_)
                else:
                    warn("datos")(f"no se entiende la relación «{x.strip()}» de «{_cell(r, c['Entidad'])}»: va como «entidad (tipo)», separadas por « · »")
            out["entidades"].append({"nombre": _cell(r, c["Entidad"]), "grupo": _cell(r, c["Grupo"]) if c["Grupo"] is not None else None,
                                     "que_es": _cell(r, c["Qué es"]), "en_corto": _cell(r, short), "relaciones": rel,
                                     "pieza": _piece_cell(_cell(r, built_by)),
                                     "detalle": None, "conceptos": []})
        out["entidades"] = _unique(out["entidades"], "Datos", warn("datos"))
        names = {e["nombre"] for e in out["entidades"]}
        for e in out["entidades"]:
            if any(x["con"] == e["nombre"] for x in e["relaciones"]):
                warn("datos")(f"«{e['nombre']}» se relaciona consigo misma: esa relación no se dibuja y está en su ventana")
            for x in [x for x in e["relaciones"] if x["con"] not in names]:
                warn("datos")(f"«{e['nombre']}» se relaciona con «{x['con']}», que no está en «Datos»")
                e["relaciones"].remove(x)
        # 1.29.0 (P16): the flow's entities in one row; the one two or more of them point to, below; the rest, above
        f = _flow(body)
        if f is None:
            if out["entidades"]:
                warn("datos")("«Datos» no tiene línea «Flujo:»: añade «Flujo: A → B → C» con las entidades por las que pasa "
                              "un cambio, y el modelo se dibuja como un camino")
        else:
            flow = _known(f, [e["nombre"] for e in out["entidades"]], "Datos", warn("datos"))
            pointed = {}
            for e in out["entidades"]:
                if e["nombre"] in flow:
                    for x in {x["con"] for x in e["relaciones"]}:
                        pointed[x] = pointed.get(x, 0) + 1
            rest = [e["nombre"] for e in out["entidades"] if e["nombre"] not in flow]
            out["datos_disposicion"] = {"flujo": flow, "arriba": [n for n in rest if pointed.get(n, 0) < 2],
                                        "abajo": [n for n in rest if pointed.get(n, 0) >= 2]}
            # 1.29.1 (P20): what two or more of the flow point to is the shared base, a band with no lines
            base = set(out["datos_disposicion"]["abajo"])
            for e in out["entidades"]:
                for x in e["relaciones"]:
                    if x["con"] in base:
                        x["base"] = True
        dis = out["datos_disposicion"]
        base = set(dis["abajo"]) if dis else set()
        roles = _roles([e["nombre"] for e in out["entidades"]],
                       [(e["nombre"], x["con"]) for e in out["entidades"] for x in e["relaciones"]
                        if not x.get("base") and e["nombre"] not in base],
                       (dis["flujo"] or None) if dis else None, base)
        for e in out["entidades"]:
            e["rol"] = roles[e["nombre"]]
    body = section("Conceptos", "diseno")
    if body is not None:
        t, rows = _table(body.split("\n"))
        c = _columns(t, ["Concepto", "Significa", "No es", "Entidades"], "Conceptos", warn("diseno"))
        out["conceptos"] = [{"nombre": _cell(r, c["Concepto"]), "significa": _cell(r, c["Significa"]), "no_es": _cell(r, c["No es"]),
                             "entidades": [e for e in re.split(r"\s+·\s+|,\s*", _cell(r, c["Entidades"])) if e.strip()]} for r in rows]
    by_name = {key(e["nombre"]): e for e in out["entidades"]}
    for k_ in out["conceptos"]:
        for n in k_["entidades"]:
            if key(n) in by_name:
                by_name[key(n)]["conceptos"].append(k_["nombre"])
            else:
                warn("datos")(f"el concepto «{k_['nombre']}» nombra «{n}», que no está en «Datos»")
    if detail_path:
        if detail_text is None:
            warn("datos")(f"el detalle de los datos ({detail_path}) no se pudo leer")
        else:
            t, rows = _table(_nfc(detail_text).split("\n"))
            if not t:
                warn("datos")(f"el detalle de los datos ({detail_path}) no tiene una tabla")
            seen = set()
            for r in rows:
                k = key(_cell(r, 0))
                if k in by_name:
                    by_name[k]["detalle"] = {t[n]: _clean(r[n]) for n in range(1, min(len(t), len(r)))}
                    seen.add(k)
                elif k:
                    warn("datos")(f"«{_cell(r, 0)}» está en el detalle ({detail_path}) y no en «Datos» del diseño")
            for k, e in by_name.items():
                if k not in seen and t:
                    warn("datos")(f"«{e['nombre']}» no tiene fila en el detalle ({detail_path})")
    return out, warnings


def _hours(cell: str, pid: str, warn):
    """The hours of a piece (1.29.1, P22): «1», «0.5», «0,75», «1.5 h»; None if empty, and a warning if unreadable."""
    if not cell:
        return None
    m = re.match(r"^\s*~?\s*(\d+(?:[.,]\d+)?)\s*(?:h|horas?|hours?)?\s*$", cell, re.I)
    if not m:
        warn(f"no se leen las horas de {pid} («{cell}»): van como un número de horas, «1.5»")
        return None
    v = float(m.group(1).replace(",", "."))
    return int(v) if v == int(v) else v


_PLAIN = re.compile(r"^###\s+(" + PIECE_ID + r")\s*[·:—-]?\s*(?:en llano|in plain words)\s*$", re.I)


def _plain_blocks(phases_section: str) -> dict:
    """{phase: [lines]} of each «### F1 · en llano» block of the plan's «Fases» section."""
    plain, cur = {}, None
    for l in _nfc(phases_section).split("\n"):
        m = _PLAIN.match(l.strip())
        if m:
            cur = plain.setdefault(piece_key(m.group(1)), [])
        elif l.startswith("### "):
            cur = None
        elif cur is not None:
            cur.append(l)
    return plain


def phase_notes(text: str) -> dict:
    """What the follow-up reads of each phase and the board does not (1.32.0): {phase: {"estado": its «Estado» cell,
    "recibio": its «Recibió:» line, "bloque": its whole «en llano» block without that line}}."""
    sec = _sections(text).get(key("Fases"))
    t, rows = _table(sec[1].split("\n")) if sec else ([], [])
    cf, ce = _optional(t, "Fase"), _optional(t, "Estado")
    out = {}
    for r in rows:
        fid = _split_id(_cell(r, cf))[0]
        if fid and fid not in out:
            out[fid] = {"estado": _cell(r, ce), "recibio": "", "bloque": ""}
    for fid, ls in _plain_blocks(sec[1] if sec else "").items():
        rec = [re.match(r"^\s*\**\s*Recibi[oó]\s*\**\s*:\s*(.+)$", l) for l in ls]
        n = out.setdefault(fid, {"estado": "", "recibio": "", "bloque": ""})
        n["recibio"] = next((m.group(1).strip() for m in rec if m), "")
        n["bloque"] = "\n".join(l for l, m in zip(ls, rec) if not m).strip()
    return out


def read_plan(text: str) -> tuple:
    """The plan as the tab draws it: its phases in order with their pieces, and each piece with what it delivers, who
    approved its scenarios and the scenarios. Warnings as [(part, text)]."""
    warnings = []
    warn = lambda t: warnings.append(("plan", t))
    secs = _sections(text)
    phases, pieces = [], []
    sec = secs.get(key("Fases"))
    t, rows = _table(sec[1].split("\n")) if sec else ([], [])
    if not rows:
        warn("la tabla de fases del plan no se pudo leer")
    else:
        c = _columns(t, ["Fase", "Qué podrá hacer quién", "Versión", "Listo cuando"], "Fases", warn)
        for r in rows:
            fid, name = _split_id(_cell(r, c["Fase"]))
            if not fid:
                warn(f"no se lee el identificador de la fase «{_cell(r, c['Fase'])}»: va como «F1 · nombre»")
            phases.append({"id": fid, "nombre": name, "que_podra": _cell(r, c["Qué podrá hacer quién"]), "version": _cell(r, c["Versión"]),
                           "listo_cuando": _cell(r, c["Listo cuando"]), "en_llano": "", "arregla": [], "piezas": []})
        plain = _plain_blocks(sec[1])
        for f in phases:
            ls = plain.get(f["id"], [])
            f["en_llano"] = _paragraph("\n".join(ls))
            pt, pr = _table(ls)
            f["arregla"] = [{"pieza": _cell(r, 0), "que": _cell(r, 1)} for r in pr if len(r) > 1]
    sec = secs.get(key("Piezas"))
    t, rows = _table(sec[1].split("\n")) if sec else ([], [])
    if not rows:
        warn("la tabla de piezas del plan no se pudo leer")
    else:
        c = _columns(t, ["Pieza", "Fase", "Qué entrega"], "Piezas", warn)
        hours, stop = _optional(t, "Horas"), _optional(t, "Para antes")
        for r in rows:
            pid, name = _split_id(_cell(r, c["Pieza"]))
            if not pid:
                warn(f"no se lee el identificador de la pieza «{_cell(r, c['Pieza'])}»: va como «P01 · nombre»")
                continue
            pieces.append({"id": pid, "nombre": name, "fase": _split_id(_cell(r, c["Fase"]))[0], "entrega": _cell(r, c["Qué entrega"]),
                           "aprobo": "", "escenarios": [], "estado": None, "fecha_estado": None,
                           "horas": _hours(_cell(r, hours), pid, warn), "para_antes": _cell(r, stop)})
    by_id = {p["id"]: p for p in pieces}
    for f in phases:
        f["piezas"] = [p["id"] for p in pieces if p["fase"] == f["id"]]
        hs = [p["horas"] for p in pieces if p["fase"] == f["id"] and p["horas"] is not None]
        f["horas"] = round(sum(hs), 2) if hs else None
    ids = {f["id"] for f in phases}
    for p in pieces:
        if phases and p["fase"] not in ids:
            warn(f"{p['id']} es de la fase «{p['fase']}», que no está en «Fases»: no sale en el tablero")
    sec = secs.get(key("Hecha cuando"))
    cur, scen = None, None
    for l in (_nfc(sec[1]).split("\n") if sec else []):
        m = re.match(r"^###\s+(" + PIECE_ID + r")\b", l)
        if m:
            cur, scen = by_id.get(piece_key(m.group(1))), None
            continue
        if cur is None:
            continue
        a = re.match(r"^\s*\**\s*Aprob[oó]\s*\**\s*:\s*\**\s*(.*)$", l)
        b = re.match(r"^\s*[-*]\s+\*\*(.+?)\*\*\s*(.*)$", l)
        if a and not scen:
            # approved is a name and a date; «pending» or the template's blank approve nothing
            cur["aprobo"] = _clean(a.group(1)) if re.search(r"\d{4}-\d{2}-\d{2}", a.group(1)) else ""
        elif b:
            t_ = b.group(1).strip()
            # 1.32.0 (P36): whoever accepts marks a scenario essential by ending its title with «(esencial)»
            scen = {"titulo": t_, "texto": b.group(2).strip(), "esencial": bool(_ESSENTIAL.search(t_))}
            cur["escenarios"].append(scen)
        elif scen is not None and l.startswith((" ", "\t")) and l.strip():
            scen["texto"] = (scen["texto"] + "\n" + l.strip()).strip()
        elif not l.strip():
            continue
        else:
            scen = None
    return {"fases": phases, "piezas": pieces}, warnings


_ESSENTIAL = re.compile(r"\(\s*esencial\s*\)\s*$", re.I)


def essential_title(title: str) -> str:
    """A scenario's title without its «(esencial)» mark at the end."""
    return _ESSENTIAL.sub("", title or "").rstrip()


def scenarios_to_verify(plan: dict, phase: str) -> dict:
    """What the verification of a phase walks (1.32.0, P36): the titles of the phase's scenarios, and apart the essential
    scenarios of the phases before it in the plan, each with its piece. An essential scenario of the phase itself goes
    with the phase's. A phase the plan does not have gives nothing."""
    phases = [f.get("id") for f in (plan or {}).get("fases") or []]
    pieces = (plan or {}).get("piezas") or []
    out = {"fase": [], "esenciales": []}
    if phase not in phases:
        return out
    before = set(phases[:phases.index(phase)])
    for p in pieces:
        for s in p.get("escenarios") or []:
            if p.get("fase") == phase:
                out["fase"].append(s.get("titulo", ""))
            elif p.get("fase") in before and s.get("esencial"):
                out["esenciales"].append({"pieza": p.get("id"), "titulo": s.get("titulo", "")})
    return out


escenarios_a_verificar = scenarios_to_verify


def _newest_entry(text: str) -> tuple:
    """The newest dated entry of a follow-up: (its date, its body), or ("", "") without one."""
    entries = []
    for name, body in _sections(text).values():
        m = re.match(r"^(\d{4}-\d{2}-\d{2})\b", name)
        if m:
            entries.append((m.group(1), body))
    return max(entries, key=lambda e: e[0]) if entries else ("", "")


# Point 4 of an entry, in the fixed form of #2026-11-27-14: its label, then one line per thing, «- nada», or the
# «- pendiente de revisar» that `follow_up.py` leaves until the subagent fills it
_POINT4 = re.compile(r"^\s*4\s*[.)]\s*Lo que lo unido añade y el diseño no tiene\s*:?\s*$", re.I)
_NEXT_POINT = re.compile(r"^\s*\d+\s*[.)]\s+\S")
_NOTHING = re.compile(r"^(nada|ninguno|ninguna|pendiente de revisar)\.?$", re.I)
_PENDING = re.compile(r"^pendiente de revisar\.?$", re.I)


def _point4(text: str) -> list:
    """The list lines under point 4 of the newest entry of a follow-up, without the dash; [] without a point 4."""
    _, body = _newest_entry(text or "")
    out, inside = [], False
    for l in _nfc(body).split("\n"):
        if _POINT4.match(l):
            inside = True
            continue
        if not inside:
            continue
        if _NEXT_POINT.match(l) or l.startswith("#"):
            break
        m = re.match(r"^\s*[-*]\s+(.+?)\s*$", l)
        if m:
            out.append(m.group(1))
    return out


def read_outside_design(text: str) -> list:
    """What the newest entry of a follow-up says was merged and the design does not have (1.32.0, P34): the lines under
    its point 4, without the dash, or [] when it says «nada», is still «pendiente de revisar» or has no point 4."""
    return [l for l in _point4(text) if not _NOTHING.match(l)]


def point4_pending(text: str) -> bool:
    """Whether point 4 of the newest entry is still «pendiente de revisar»: nobody looked at what was merged against the
    design, which is not the same as «nada» (review of 1.32.0, finding 5)."""
    return any(_PENDING.match(l) for l in _point4(text))


def read_follow_up(text: str) -> tuple:
    """The newest entry of a follow-up: (its date, {piece: state}), or ("", {}) without one."""
    date, body = _newest_entry(text)
    if not date:
        return "", {}
    states = {}
    lines = body.split("\n")   # the entry without a «Pieza | Estado» table returns no states, and the view says so
    while lines:
        t, rows = _table(lines)
        if not t:
            break
        c = {key(x): n for n, x in enumerate(t)}
        if key("Pieza") in c and key("Estado") in c:
            for r in rows:
                pid = _split_id(_cell(r, c[key("Pieza")]))[0]
                if pid:
                    states[pid] = _cell(r, c[key("Estado")])
            break
        i = next(n for n, l in enumerate(lines) if l.strip().startswith("|"))
        lines = lines[i + 2 + len(rows):]
    return date, states


_PULL = re.compile(r"^(?:([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+))?#(\d+)$")
_PULL_URL = re.compile(r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/pull/\d+/?$", re.I)


def follow_up_pulls(text: str, repositories=()) -> dict:
    """{piece: address of its pull request} from the newest entry's «Pull request» (or «PR») column, when the follow-up
    recorded one (fixes of Juanjo's reading of F13). A cell is a GitHub link, «organización/repositorio#n», or «#n», which
    is read against the section's first repository; anything else is left out."""
    date, body = _newest_entry(text or "")
    if not date:
        return {}
    lines, out = body.split("\n"), {}
    while lines:
        t, rows = _table(lines)
        if not t:
            break
        c = {key(x): n for n, x in enumerate(t)}
        col = c.get(key("Pull request"), c.get(key("PR")))
        if key("Pieza") in c and key("Estado") in c:
            for r in rows if col is not None else []:
                pid, cell = _split_id(_cell(r, c[key("Pieza")]))[0], _clean(_cell(r, col)).strip("<> `")
                m = re.search(r"\(([^)\s]+)\)", cell) if cell.startswith("[") else None   # a Markdown link
                cell = m.group(1) if m else cell
                g = _PULL.match(cell)
                if _PULL_URL.match(cell):
                    out[pid] = cell.rstrip("/")
                elif g and (g.group(1) or repositories):
                    out[pid] = f"https://github.com/{g.group(1) or repositories[0]}/pull/{g.group(2)}"
            break
        i = next(n for n, l in enumerate(lines) if l.strip().startswith("|"))
        lines = lines[i + 2 + len(rows):]
    return {k: v for k, v in out.items() if k}


def development_view(section: DevSection, read: Callable[[str], object], drawings: bool = True) -> dict:
    """What the board shows of a project with the section: the sources with their dates, the design, the plan with each
    piece's state from the newest follow-up entry, and what could not be read or does not match. `read(path)` gives the
    text of a path from the root, or None. Without `drawings` (the board since 2.0.0, P61) the design is only what
    «Qué es» shows (`read_proposal`), with the project's `prototipos`, and no box of a drawing is read."""
    view = {"fuentes": {"diseno": None, "plan": None, "seguimiento": None}, "diseno": None, "plan": None, "avisos": []}
    if not drawings:
        view["prototipos"] = []
    say = lambda part, text: view["avisos"].append({"parte": part, "texto": text})

    def source(k, part):
        path = section.paths.get(k, "")
        if not path or path == TO_BUILD:
            say(part, f"«{k}» está por crear" if k in section.to_build else f"la sección no dice «{k}»")
            return "", None
        text = read(path)
        if text is None and (k in section.to_build or k in section.defaults):
            say(part, f"«{k}» está por crear" if k in section.to_build else f"aún no hay {k.lower()}: se genera del diseño")
        elif text is None:
            say(part, f"«{k}» ({path}) no se pudo leer")
        return path, text

    path, text = source(DESIGN, "diseno")
    if not drawings:
        if text is not None:
            view["diseno"], w = read_proposal(text)
            view["avisos"] += [{"parte": p, "texto": t} for p, t in w]
            view["fuentes"]["diseno"] = {"ruta": path, "actualizado": _header(text).get("actualizado")}
        view["prototipos"] = prototypes_of(text or "", section.prototypes)
    arch = read(section.paths[ARCHITECTURE]) if drawings and text is not None and section.paths.get(ARCHITECTURE) else None
    if arch is not None:
        # 2.0.0 (P52): the design keeps what it is for and the architecture, generated from it, the technical tables;
        # the drawings read both as one, until they become pages of their own (P61)
        text = text + "\n\n" + re.sub(r"^---\n.*?\n---\n", "", _nfc(arch), count=1, flags=re.S)
    if drawings and text is not None:
        dp = design_detail_path(text)
        view["diseno"], w = read_design(text, read(dp) if dp else None, dp, technical=arch is not None or not section.prototypes)
        view["avisos"] += [{"parte": p, "texto": t} for p, t in w]
        view["fuentes"]["diseno"] = {"ruta": path, "actualizado": _header(text).get("actualizado")}
    path, text = source(PLAN, "plan")
    if text is not None:
        view["plan"], w = read_plan(text)
        view["avisos"] += [{"parte": p, "texto": t} for p, t in w]
        view["fuentes"]["plan"] = {"ruta": path, "actualizado": _header(text).get("actualizado")}
    path = section.paths.get(FOLLOW_UP, "")
    states, outside, pending = {}, [], False
    text = read(path) if path and path != TO_BUILD else None
    if text is None and (not path or path == TO_BUILD or FOLLOW_UP in section.defaults):
        # no follow-up yet: the line is missing or «por crear», or the fixed path has nothing (2.0.0, P52)
        say("seguimiento", "aún no hay seguimiento: las piezas salen sin estado")
    else:
        date, states = read_follow_up(text) if text is not None else ("", {})
        if text is None:
            say("seguimiento", f"el seguimiento ({path}) no se pudo leer")
        elif not date:
            say("seguimiento", f"el seguimiento ({path}) no tiene ninguna entrada con fecha")
        elif not states:
            say("seguimiento", f"la entrada del {date} del seguimiento no tiene la tabla «Pieza | Estado»: las piezas salen sin estado")
        else:
            view["fuentes"]["seguimiento"] = {"ruta": path, "fecha": date}
            pulls = follow_up_pulls(text, section.repositories)
            for p in (view["plan"] or {}).get("piezas", []):
                if p["id"] in states:
                    p["estado"], p["fecha_estado"] = states[p["id"]], date
                if p["id"] in pulls:
                    p["pr"] = pulls[p["id"]]
        if text is not None and date:
            outside, pending = read_outside_design(text), point4_pending(text)
    if drawings:
        _built(view, states if view["fuentes"]["seguimiento"] else {}, outside, pending)
    return view


def _built(view: dict, states: dict, outside: list, pending: bool = False) -> None:
    """1.32.0 (P34): each box of the drawings with its piece and that piece's state in the newest follow-up, the pieces
    the design names and the plan does not have, and what the follow-up found merged outside the design; with point 4
    still «pendiente de revisar», `punto4_pendiente` (only then: the page reads its absence as reviewed). A box whose
    piece the plan does not have goes without state; one marked «base» (1.32.3, P47) is delivered."""
    design = view.get("diseno")
    if design is None:
        return
    known = {p["id"] for p in (view.get("plan") or {}).get("piezas", [])}
    unknown = []
    for part in ("entidades", "componentes", "infraestructura"):
        for box in design.get(part) or []:
            pid = box.setdefault("pieza", None)
            if pid == BASE:   # built before the plan: delivered, with or without a follow-up, and never unknown (P47)
                box["estado"] = "entregada"
                continue
            box["estado"] = states.get(pid) if pid and pid in known else None
            if pid and view.get("plan") is not None and pid not in known and pid not in unknown:
                unknown.append(pid)
    design["piezas_desconocidas"] = unknown   # these two, and each box's «pieza» and «estado», go even empty: P34 asks
    design["fuera_del_diseno"] = outside      # for them (as P36 asks for «esencial» on every scenario)
    if pending:
        design["punto4_pendiente"] = True



# ── the drawings' data (1.30.0, P27 and P28), moved from the board's generator in 2.0.0 (P61) ─────────────────────
def _tables(lines):
    """Every table of some lines, in order: [(headers, rows)]."""
    out = []
    while lines:
        t, rows = _table(lines)
        if not t:
            break
        out.append((t, rows))
        i = next(n for n, l in enumerate(lines) if l.strip().startswith("|"))
        lines = lines[i + 2 + len(rows):]
    return out


def data_by_groups(view, design_text):
    """«diseno.grupos»: the «Grupos» table of «Datos», in its order, or [] without it, with a warning that says what to
    add; one warning with the entities whose «Grupo» is not in the table, and one for each relation with a group that is
    not in it. Groups are compared ignoring case and accents, and keep the name they have in the table."""
    d = view.get("diseno")
    if d is None:
        return
    sec = _sections(design_text or "").get(key("Datos"))
    table = next(((t, f) for t, f in _tables(sec[1].split("\n") if sec else [])
                  if t and key(t[0]) == key("Grupo") and _optional(t, "Entidad") is None), None)
    add_warning = lambda x: view["avisos"].append({"parte": "datos", "texto": x})
    d["grupos"] = []
    if table is None:
        if d.get("entidades"):
            add_warning("«Datos» no tiene la tabla «Grupos»: añádela debajo de las entidades, una fila por grupo con su nombre, "
                        "una línea corta, su papel (centro, aparte o vacío) y los grupos con los que se relaciona, y los datos "
                        "se dibujan apilados por grupo")
        return
    t, rows = table
    c = {k: _optional(t, k) for k in ("Grupo", "En corto", "Papel", "Se relaciona con")}
    for r in rows:
        rel = []
        for x in (y for y in SEPARATOR.split(_cell(r, c["Se relaciona con"])) if y.strip()):
            m = re.match(r"^\s*([^()]*?)\s*(?:\(([^)]*)\))?\s*$", x)
            rel.append({"con": m.group(1).strip(), "verbo": (m.group(2) or "").strip()} if m else {"con": x.strip(), "verbo": ""})
        role = _cell(r, c["Papel"]).lower()
        d["grupos"].append({"nombre": _cell(r, c["Grupo"]), "en_corto": _cell(r, c["En corto"]),
                            "papel": role if role in ("centro", "aparte") else "", "relaciones": rel})
    names = {key(g["nombre"]): g["nombre"] for g in d["grupos"]}
    for g in d["grupos"]:
        for r in g["relaciones"]:
            if key(r["con"]) in names:
                r["con"] = names[key(r["con"])]
            else:
                add_warning(f"el grupo «{g['nombre']}» se relaciona con «{r['con']}», que no está en la tabla «Grupos»: no se dibuja esa línea")
    for e in d.get("entidades") or []:   # «ventas» is «Ventas»: the entity carries the group's name as in its table
        e["grupo"] = names.get(key(e.get("grupo") or ""), e.get("grupo"))
    outside = [e for e in d.get("entidades") or [] if key(e.get("grupo") or "") not in names]
    if outside:
        add_warning(", ".join(f"«{e['nombre']}» (grupo «{e.get('grupo') or ''}»)" for e in outside) + (" no tienen" if len(outside) > 1 else " no tiene")
                    + " un grupo de la tabla «Grupos»: se dibuja" + ("n" if len(outside) > 1 else "") + " al final, aparte")


SYSTEM_TYPES = ("corre", "guarda", "externo")


def read_system(view, design_text):
    """«diseno.sistema»: whether «Infraestructura» has the «Tipo» column. Each piece carries its type, the components
    that run on it and the verbs of its connections («Base de datos (lee)»: «conecta_con» keeps its shape); each
    component, its «Corre en». Without «Tipo», a warning that says what to add."""
    d = view.get("diseno")
    if d is None:
        return
    secs = _sections(design_text or "")
    def table(name):
        sec = secs.get(key(name))
        return _table(sec[1].split("\n")) if sec else ([], [])
    infra, comps = d.get("infraestructura") or [], d.get("componentes") or []
    t, rows = table("Componentes")
    c_name, c_runs = _optional(t, "Componente"), _optional(t, "Corre en")
    runs_on = {key(_cell(r, c_name)): _cell(r, c_runs) for r in rows}
    for x in comps:
        x["corre_en"] = runs_on.get(key(x["nombre"]), "")
    t, rows = table("Infraestructura")
    # 1.32.0 (P34, #2026-11-27-13): with «Recurso», that is the box's name and «Pieza» is the plan's piece
    c_resource = _optional(t, "Recurso")
    c_piece = c_resource if c_resource is not None else _optional(t, "Pieza")
    c_type, c_con = _optional(t, "Tipo"), _optional(t, "Conecta con")
    d["sistema"] = c_type is not None
    by_name = {_cell(r, c_piece): r for r in reversed(rows)}
    names = {x["nombre"] for x in infra}
    for x in infra:
        r = by_name.get(x["nombre"], [])
        # «Conecta con» again, now with the verb in parentheses; what context_core did not find because of the verb is
        # removed from its warnings
        con, verbs = [], {}
        for y in (z for z in SEPARATOR.split(_cell(r, c_con)) if z.strip()):
            m = re.match(r"^\s*(.*?)\s*\(([^()]*)\)\s*$", y)
            n, v = (m.group(1), m.group(2).strip()) if m and m.group(1) in names else (y.strip(), "")
            if n in names and n not in con:
                con.append(n)
            if v and n in names:   # «DB (lee) · DB (escribe)»: one line with both verbs
                verbs[n] = f"{verbs[n]}, {v}" if n in verbs else v
            if m and m.group(1) in names:   # also with the verb empty or repeated
                false_warning = f"«{x['nombre']}» conecta con «{y.strip()}», que no está en «Infraestructura»"
                view["avisos"] = [a for a in view["avisos"] if a.get("texto") != false_warning]
        if c_con is not None:
            x["conecta_con"] = con
        x["verbos"] = verbs
        if d["sistema"]:
            kind = _cell(r, c_type).lower()
            x["tipo"] = kind if kind in SYSTEM_TYPES else ""
            if kind and not x["tipo"]:
                view["avisos"].append({"parte": "infraestructura", "texto": f"«{x['nombre']}» tiene el tipo «{_cell(r, c_type)}»: "
                                       "va «corre», «guarda» o «externo»; sin él, se dibuja sin color"})
            x["componentes"] = [k["nombre"] for k in comps if key(k["corre_en"]) == key(x["nombre"])]
    if d["sistema"]:
        keys = {key(x["nombre"]) for x in infra}
        for k in comps:
            if key(k["corre_en"]) not in keys:
                view["avisos"].append({"parte": "componentes", "texto": f"«{k['nombre']}» " + (
                    f"corre en «{k['corre_en']}», que no está en «Infraestructura»" if k["corre_en"] else "no dice en qué pieza corre («Corre en»)")
                    + ": no sale en «Arquitectura técnica»"})
        # with «Arquitectura técnica» there is no drawing of components: their «Flujo:» is not needed
        view["avisos"] = [a for a in view["avisos"] if not (a.get("parte") == "componentes" and "«Flujo:»" in (a.get("texto") or ""))]
    roles = _roles([x["nombre"] for x in infra], [(x["nombre"], o) for x in infra for o in x["conecta_con"]], None)
    for x in infra:
        x["rol"] = roles[x["nombre"]]
    if infra and not d["sistema"]:
        view["avisos"].append({"parte": "infraestructura", "texto":
            "«Infraestructura» no tiene la columna «Tipo»: añádela con «corre», «guarda» o «externo» en cada pieza, y "
            "«Corre en» al final de «Componentes», y los dos dibujos pasan a ser uno, «Arquitectura técnica»"})


def drawings_view(section: DevSection, read: Callable[[str], object]) -> dict:
    """What the two drawing pages of a project draw (2.0.0, P61): the design read with the architecture (the technical
    tables may be in either), its groups and its system, and the warnings of the drawings; no piece's state. `fuentes`
    names the files read; `diseno` is None when neither has a technical table."""
    view = {"fuentes": [], "diseno": None, "avisos": [], "actualizado": None}
    path = section.paths.get(DESIGN, "")
    text = read(path) if path and path != TO_BUILD else None
    arch_path = section.paths.get(ARCHITECTURE, "")
    arch = read(arch_path) if arch_path else None
    if text is None and arch is None:
        return view
    whole = "\n\n".join(re.sub(r"^---\n.*?\n---\n", "", _nfc(t), count=1, flags=re.S) for t in (text, arch) if t is not None)
    if not _TECHNICAL & set(_sections(whole)):
        return view
    view["fuentes"] = [p for p, t in ((path, text), (arch_path, arch)) if t is not None]
    view["actualizado"] = _header(arch if arch is not None else text).get("actualizado")
    dp = design_detail_path(whole)
    design, w = read_design(whole, read(dp) if dp else None, dp, technical=True)
    view["diseno"] = design
    view["avisos"] = [{"parte": p, "texto": t} for p, t in w if p != "diseno"]
    data_by_groups(view, whole)
    read_system(view, whole)
    for part in ("entidades", "componentes", "infraestructura"):   # what builds each box is the plan's, not the drawing's
        for box in design.get(part) or []:
            box.pop("pieza", None)
            box.pop("estado", None)
    return view

vista_desarrollo = development_view
datos_por_grupos = data_by_groups
el_sistema = read_system
TIPOS_SISTEMA = SYSTEM_TYPES
