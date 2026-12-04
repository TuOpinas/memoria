#!/usr/bin/env python3
"""Applies to the root the dates marked on the board and says which «hecho» the update closes.

Since 2.0.0 (P59) the board marks only two things in its queue («cambios» in the page's base):
- fecha: the new date of a step of «Siguientes pasos». It is applied here, on the step's line.
- hecho: a step marked as done, with or without a note. It is not applied here: the update closes it (annex `queue.md`),
  which removes the step and records it in sesiones.md. It goes in "hechos". A «hecho» on a step that talks of deciding (decidir,
  decide, decida, decidan, elegir, definir, acordar or aprobar, as a whole word; the same rule as the page, which does not
  give it the button) is not closed: it goes to "fuera".
Anything else left in the queue from before (nota, corregir, prioridad, respuesta, propuesta or an unknown type) is a mark
of what left the board: it goes to "fuera", is never applied, and the update reports it once and deletes it.

Since 1.24.8 the page records in «por» the account (e-mail) of whoever marked; it is missing in what was marked before, and then it was
whoever set up the board. It passes as it is to "hechos".

Usage: apply_changes.py <raiz> <cambios.json | carpeta con un JSON por cambio> --cuenta <correo> [--dry-run]
It only touches the areas whose «Cuenta» column in guia.md's areas table carries that e-mail, as owner or after
«colabora:», and the projects whose «Colabora:» line of «Quién participa» carries it: the update runs with the
account of whoever launches it and nobody writes in someone else's area (contract, prohibition 4).
Without --cuenta nothing is applied. If guia.md declares a «Versión mínima del plugin» newer than this script's (or does not say
which), nothing is applied: it prints «SOLO LECTURA: <motivo>» and exits with 6 (1.26).
Output: JSON on stdout with "aplicados" (ids already in the folder, which can be deleted from the queue), "sin_match"
(dates whose step no longer exists as it was: they stay), "rechazados" (what does not have the right shape: deleted from the queue and
reported in the summary), "errores" (could not be written: they stay and are retried), "hechos" (the «hecho»s the
update closes, from the areas and projects where the account is owner or collaborates), "fuera" (what leaves: reported once
and deleted) and "para_su_dueno" (dates and «hecho»s of another account: they stay in the queue until their owner updates
their board; not touched).
An applied date does not touch the header's «actualizado» date: it is a mechanical change, not work
on the project, and moving it would hide on the board the overdue deadlines of the other steps.
Any contributor of the board writes the queue, so nothing in it is taken as good: the project's
id has to be «area--slug» with the contract's names (lowercase, digits and hyphens), the resolved
path has to stay inside that area, dates have to be YYYY-MM-DD, and a step or a note
with line breaks is not applied. What does not comply goes to "rechazados" and is deleted from the queue.
"""
import sys, os, re, json, pathlib, datetime

ESTE_PLUGIN = "1.32.5"   # this script's plugin version: release.sh sets it, and the root's minimum version is compared with it (1.26)

ROOT = pathlib.Path(sys.argv[1])
# 1.25.3: the folder hangs from $HOME/mnt with the last segment of its path as its name, or with «<parent>--<segment>» if another
# connected folder has the same name. If the path received is not the root, it is looked for there by exact name (like open.py, without
# guessing among several); if not found either, it stops: before, it gave «RAIZ ATRASADA» and an empty inventory with no error, and here everything would come out rejected and be deleted from the queue.
if not (ROOT / "guia.md").exists() and "--desde-inventario" not in sys.argv:
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _cand = [d for d in (sorted(_mnt.glob("*")) if _mnt.is_dir() else []) if (d.name == ROOT.name or d.name.endswith("--" + ROOT.name)) and (d / "guia.md").exists()]
    if len(_cand) == 1:
        ROOT = _cand[0]; sys.argv[1] = str(ROOT)
if not (ROOT / "guia.md").exists():
    print(f"ERROR: {ROOT} no es la raíz: no tiene guia.md en su primer nivel. " + ("Vuelve a traer guia.md a la copia con device_stage_files." if "--desde-inventario" in sys.argv else "Pasa la carpeta de `ls $HOME/mnt/` que lo tiene."), file=sys.stderr)
    sys.exit(2)
try:
    with open(ROOT / "guia.md", encoding="utf-8-sig") as _g:
        _g.read(1)
except OSError as _e:
    print(f"ERROR: guia.md de {ROOT} no se deja leer ({_e.strerror or _e}): si vive en Drive, puede no estar descargado todavía. No se sigue.", file=sys.stderr)
    sys.exit(2)
INPUT = pathlib.Path(sys.argv[2])
DRY = "--dry-run" in sys.argv
ACCOUNT = (sys.argv[sys.argv.index("--cuenta") + 1] if "--cuenta" in sys.argv and len(sys.argv) > sys.argv.index("--cuenta") + 1 else "").strip().lower()

# --- quién escribe: «Quién es quién» y la tabla de áreas de guia.md, y la línea «Colabora:» de un proyecto ---
# Since step 0 of the hosted version it lives in one place, the context_core package, and since P58 only once, as
# ordinary code, in the plugin's lib/context_core (or in context_core/ beside the script when prepare.py downloads it): the
# lines below, which packages/context-core/inline.py writes, find it. With it also come the rule for what is restricted
# (the «Quién la lee» cell and the whole row of the areas table, a single one for the session, the board, the permissions and the
# migration since 1.25.3), guia.md's first paragraph and the registers with their archives; only what this script uses
# is imported. context_core/compat.py returns the same as the copies of 1.25.1
# (packages/context-core/tests/test_compat.py and test_access.py).
# --- context_core: generated by packages/context-core/inline.py; finds the plugin's lib/context_core; do not edit by hand ---
# beside this script when prepare.py downloaded it, or the plugin's lib/ when it runs from the plugin; a context_core
# already loaded in this process (another of the plugin's scripts run in it) is the same copy, and is kept
import os as _cc_os, sys as _cc_sys
if "context_core" not in _cc_sys.modules:
    _cc_here = _cc_os.path.dirname(_cc_os.path.abspath(__file__))
    for _cc_dir in (_cc_here, _cc_os.path.join(_cc_here, "lib"), _cc_os.path.join(_cc_here, "..", "..", "lib")):
        if _cc_os.path.isfile(_cc_os.path.join(_cc_dir, "context_core", "__init__.py")):
            _cc_sys.path.insert(0, _cc_os.path.normpath(_cc_dir))
            break
    else:
        raise ImportError("context_core is neither beside " + _cc_here + " nor in the plugin's lib/: download it with prepare.py")
    del _cc_here, _cc_dir
del _cc_os, _cc_sys
# --- end of context_core ---
from context_core.compat import (registro_personas, fila_cuentas, colaboran_en, escriben_en)  # noqa: E402
from context_core.minimum import puerta_de_escritura  # noqa: E402
# --- fin de quién escribe ---

# the root's minimum plugin version (1.26): with an older plugin nothing is applied, not even with --dry-run. It exits with 6 and the
# reason, and the board's update stops there and says so (skill board-task)
try:
    _CAN, _MINIMUM, _REASON = puerta_de_escritura(ESTE_PLUGIN, (ROOT / "guia.md").read_text(encoding="utf-8-sig"))
except OSError as _e:
    print(f"ERROR: guia.md de {ROOT} no se deja leer ({_e.strerror or _e}). No se sigue.", file=sys.stderr)
    sys.exit(2)
if not _CAN:
    print(f"SOLO LECTURA: {_REASON}", file=sys.stderr)
    sys.exit(6)

def my_areas():
    """(areas the account owns, areas it collaborates in), according to the areas table and «Quién es quién» of guia.md."""
    try:
        guide = (ROOT / "guia.md").read_text(encoding="utf-8-sig")
    except OSError:
        return set(), set()
    m = re.search(r"^## Áreas\s*\n(.*?)(?=^## |\Z)", guide, re.S | re.M)
    if not m or not ACCOUNT:
        return set(), set()
    out, collab, header = set(), set(), None
    reg = registro_personas(guide)
    for l in m.group(1).split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if header is None:
            header = cells; continue
        # whole accounts, not substrings: «ana@» is not «diana@»; five columns, like open.py and the generator; and by the
        # header, not by position: since 1.25 the fourth column may be Colabora, with names
        if len(cells) >= 5:
            owners, collabs, _ = fila_cuentas(header, cells, reg)
            if ACCOUNT in owners:
                out.add(cells[0].strip("`").rstrip("/"))
            elif ACCOUNT in collabs:
                collab.add(cells[0].strip("`").rstrip("/"))
    return out, collab

MINE, COLLABORATES = my_areas()

def collaborates_on_project(area, slug):
    """The account appears in the «Colabora:» line of «Quién participa» of that project."""
    try:
        text = (ROOT / area / slug / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        return False
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    try:
        reg = registro_personas((ROOT / "guia.md").read_text(encoding="utf-8-sig"))
    except OSError:
        reg = None
    return ACCOUNT in escriben_en(m.group(1) if m else "", reg)

def may_write(t, c, area):
    """Whoever owns the area or collaborates in it or in the project writes it."""
    if not ACCOUNT or not area:
        return bool(ACCOUNT)
    if area in MINE:
        return True
    if area in COLLABORATES:
        return True
    a_, s_ = parts(c)
    return bool(a_) and collaborates_on_project(a_, s_)
NAME = re.compile(r"[a-z0-9][a-z0-9-]*", re.ASCII)     # area and project names, as in the contract (section 6)
DATE = re.compile(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", re.ASCII)

def name_ok(s):
    return isinstance(s, str) and NAME.fullmatch(s) is not None     # fullmatch: a trailing line break does not pass

def date_ok(s):
    if not (isinstance(s, str) and DATE.fullmatch(s)):
        return False
    try:
        datetime.date.fromisoformat(s); return True        # 2026-02-30 does not exist
    except ValueError:
        return False

def parts(c):
    """(area, slug) of a well-formed «area--slug» id; (None, None) if it is not."""
    area, sep, slug = (c.get("proyecto") or "").partition("--") if isinstance(c.get("proyecto"), str) else ("", "", "")
    if not sep or not name_ok(area) or not name_ok(slug):
        return None, None
    return area, slug

def single_line_text(s):
    return isinstance(s, str) and s.strip() != "" and "\n" not in s and "\r" not in s

def load():
    docs = []
    if INPUT.is_dir():
        for p in sorted(INPUT.rglob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            docs.append(d)
    else:
        d = json.loads(INPUT.read_text(encoding="utf-8"))
        docs = d if isinstance(d, list) else d.get("documents") or d.get("docs") or [d]
    out = []
    for d in docs:
        if "data" in d and isinstance(d["data"], dict):
            x = dict(d["data"]); x["id"] = d.get("id") or d.get("doc_id") or x.get("id")
        else:
            x = dict(d)
        if x.get("id"):
            out.append(x)
    return out

def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"^-\s*", "", s.strip()))

def apply_date(c):
    area, slug = parts(c)
    if not area:
        return "rechazados", f"id de proyecto mal formado: {c.get('proyecto')!r}"
    p = ROOT / area / slug / "proyecto.md"
    try:
        inside = p.resolve().is_relative_to((ROOT / area).resolve())
    except (OSError, ValueError):
        inside = False
    if not inside:
        return "rechazados", f"la ruta sale del área: {area}/{slug}"
    if not p.exists():
        return "sin_match", f"no existe {area}/{slug}/proyecto.md"
    if not single_line_text(c.get("paso")):
        return "rechazados", "el cambio no dice a qué paso se refiere, o el paso trae saltos de línea"
    for k in ("fecha_anterior", "fecha_nueva"):
        if c.get(k) not in (None, "") and not date_ok(c.get(k)):
            return "rechazados", f"{k} no es una fecha AAAA-MM-DD que exista: {c.get(k)!r}"
    with open(p, encoding="utf-8", newline="") as fh:   # newline="" keeps the file's line endings
        text = fh.read()
    m = re.search(r"(^## Siguientes pasos\s*\n)(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return "sin_match", "proyecto.md sin sección Siguientes pasos"
    block = m.group(2)
    lines = block.split("\n")
    old, new = c.get("fecha_anterior"), c.get("fecha_nueva")
    idx = next((i for i, l in enumerate(lines) if norm(l) == norm(c["paso"])), None)
    if idx is None:
        # an earlier run may have applied it and stopped before emptying the queue
        already = {norm(c["paso"]).replace(old, new, 1)} if old and new else set()
        if new and not old: already.add(norm(f"{new}: " + norm(c["paso"])))
        if any(norm(l) in already for l in lines):
            return "aplicados", "ya estaba aplicada"
        return "sin_match", "el paso ya no está escrito igual"
    line = lines[idx]
    if old and old in line:
        if new:
            new_line = line.replace(old, new, 1)
        else:
            new_line = re.sub(r"\s*(?:el|para el|antes del|hasta el)?\s*" + re.escape(old) + r":?\s*", " ", line, count=1)
            new_line = re.sub(r"\s{2,}", " ", new_line).rstrip()
    elif new:
        body = re.sub(r"^(\s*-\s*)", "", line)
        pref = re.match(r"^(\s*-\s*)", line)
        new_line = (pref.group(1) if pref else "- ") + f"{new}: " + body
    else:
        return "aplicados", "nada que cambiar"
    if new_line == line:
        return "aplicados", "ya estaba así"
    lines[idx] = new_line
    new_text = text[:m.start(2)] + "\n".join(lines) + text[m.end(2):]
    if not DRY:
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
    return "aplicados", f"{line.strip()}  →  {new_line.strip()}"

# a step that talks of deciding is not closed from the board: it is decided in a session (the same rule as the page, 2.0.0)
TALKS_OF_DECIDING = re.compile(r"(?<![^\W\d_])(decidir|decide|decida|decidan|elegir|definir|acordar|aprobar)(?![^\W\d_])", re.I)
LEFT_OUT = {"nota": "una nota", "corregir": "una corrección", "prioridad": "una prioridad del área", "respuesta": "una respuesta a una decisión",
         "propuesta": "una sugerencia"}

rep = {"aplicados": [], "sin_match": [], "rechazados": [], "errores": [], "hechos": [], "fuera": [], "para_su_dueno": [],
       "cuenta": ACCOUNT, "mis_areas": sorted(MINE), "colabora": sorted(COLLABORATES), "dry_run": DRY}
for c in load():
    t = c.get("tipo")
    area = parts(c)[0] or (c.get("area") if name_ok(c.get("area")) else "") or ""
    if t not in ("fecha", "hecho"):
        # what left the board in 2.0.0: never applied; reported once and deleted (without repeating its text)
        rep["fuera"].append({"id": c["id"], "tipo": t, "proyecto": c.get("proyecto") if parts(c)[0] else None,
                             "detalle": f"{LEFT_OUT.get(t, 'una marca de un tipo que el tablero no conoce')}: el tablero ya no la guarda"})
        continue
    if not parts(c)[0]:
        rep["rechazados"].append({"id": c["id"], "detalle": f"id de proyecto mal formado: {c.get('proyecto')!r}"})
        continue
    if t == "hecho" and single_line_text(c.get("paso")) and TALKS_OF_DECIDING.search(c["paso"]):
        rep["fuera"].append({"id": c["id"], "tipo": t, "proyecto": c.get("proyecto"),
                             "detalle": "un «hecho» de un paso que habla de decidir: se decide en sesión, no se cierra desde el tablero"})
        continue
    if not may_write(t, c, area):
        rep["para_su_dueno"].append({"id": c["id"], "tipo": t, "proyecto": c.get("proyecto"), "area": area,
                                     "detalle": "falta --cuenta" if not ACCOUNT else f"el área {area or '?'} no es de {ACCOUNT}"})
        continue
    if t == "fecha":
        try:
            status, detail = apply_date(c)
        except (OSError, UnicodeError) as e:   # no write permission, file not downloaded…
            status, detail = "errores", f"{type(e).__name__}: {e}"
        rep[status].append({"id": c["id"], "proyecto": c.get("proyecto"), "detalle": detail})
        continue
    if any(not single_line_text(c[k]) for k in ("paso", "nota", "por") if c.get(k) not in (None, "")) or not single_line_text(c.get("paso")):
        rep["rechazados"].append({"id": c["id"], "detalle": "un «hecho» sin paso, o con saltos de línea en el paso o la nota"})
        continue
    rep["hechos"].append({k: c.get(k) for k in ("id", "proyecto", "paso", "nota", "creado", "por")})
print(json.dumps(rep, ensure_ascii=False, indent=1))
