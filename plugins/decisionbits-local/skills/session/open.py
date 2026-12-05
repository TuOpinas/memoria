#!/usr/bin/env python3
"""What has to be read to open a session, in a single call and without writing anything.

Usage: open.py <raiz> [<area>/<proyecto> or its title] [--cuenta <email>] [--plugin "<first line of the plugin's metodo.md>"] [--sin-fechas [--listado <file>] [--outputs <file>]] [--minima] [--origen "<path of the root on the computer>"]

With --origen (the path of the root that get_device_info gives) it gives the computer's paths with their separator. Since 2.0.0 (P55)
the opening no longer offers to review the permissions: the check runs in the maintenance or when asked for.

With --minima (the minimal opening, the first answer of any conversation with the folder connected) it prints only
the first line of metodo.md with its verdict, the organization's name, the account, one line per project of each
readable area (of a restricted area, only if it is the account's) and the loose files in «Claude outputs», with their date:
without the whole guia.md and without an active project even if one is passed. What is loose in «Claude outputs» comes out in every
mode, at the end, also when opening a project, because the first answer of the conversation always says it.

Without a project it prints level 0 (first line of metodo.md and guia.md) and the list of projects of
each readable area, to know which one is opened. With a project it adds level 1 (the Proyectos block of its area, proyecto.md
with its first ten next steps and the count of the rest, the five most recent decisions and the three most recent sessions, the
headers of entregables/), the INVENTORY of what it did not print (how many entries the records have and how much they weigh with
their archives, the notes of taller/ and the review reports with their size and the five most recent notes by their
header, the rows of fuentes/inventario.md: 1.26.3) and the opening warnings: decisions of
other projects that name it in «Afecta a:», deliverables out of date or in an old draft, work without a session, decisions
written after the last entry of the log (1.26.4: a session that was not closed), notes of
taller that nothing in the project cites (1.26.3) and the date of base/contexto.md. With --cuenta it says which areas are that account's. With --plugin it compares the version and the
fingerprint of the root's metodo.md with the plugin's, numerically («1.14.10» is greater than «1.14.9»), and says the verdict:
ROOT BEHIND (the plugin's is copied), UP TO DATE, PLUGIN BEHIND (nothing is copied and a warning is given) or SAME VERSION,
DIFFERENT FINGERPRINT (not touched). The script makes the comparison, not whoever reads it.

It never opens taller/, fuentes/, restringido/ or base/ (except the header of contexto.md; of taller/ of the
active project it only looks at dates, sizes and headers, and of fuentes/ dates and the rows of its inventory), nor the sessions of other projects, nor the projects that are not in their
area's index (except the active one). Of the other decisions it only looks at the line «Afecta a:»
and the header of its entry. What is restricted does not come out unless the active project is inside it, and what cannot be read
is counted, without assuming what is there.

With --sin-fechas it runs on a copy in the container (since 2.0.0, every complete opening, with a console or without one,
shared-memory/plugin-memoria#2026-12-01-14: mirror.py builds the copy and its file
dates are the copy's, not the computer's). It uses no file date: it does not give the warning of work without a session
by dates, but the instant from which to look at it in the computer's listing (device_list_dir, mtimeMs), and in
RECORDS it only gives the size. With --listado <file> (the result of a recursive device_list_dir of the
project's folder, saved as is in a file in the container) it computes the warning of work without a session itself, with date and time in the
organization's zone, as on the computer: nobody compares milliseconds by hand; and RECORDS gives the last write of
each record according to the listing, with «hace N minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» if
it was less than an hour ago (2.0.0, P66). With --outputs <file> (the
recursive device_list_dir of «Claude outputs», saved the same way) it gives what is loose there with its dates, as with a console. With
--sin-fechas and the root behind, it leaves the plugin's metodo.md in a new output folder of the container and the RESPONSE
says with which device_commit_files to write it: it is the only thing it writes, and outside the root (1.24.9).

The minimal opening always runs this way, in the container on a copy (1.24.9): nothing downloaded is run on the
computer, which the app's Auto mode stops when the request has nothing to do with the memory.
"""
import datetime, json, os, pathlib, re, sys, time, unicodedata

ESTE_PLUGIN = "1.32.5"   # the plugin version of this script: release.sh sets it, and the root's minimum version is compared with it (1.26)


def method_copy(plugin_line, version):
    """The metodo.md of the plugin this script runs with, copied to an output folder of the container for
    device_commit_files (1.24.9). Only if its first line is the one of --plugin; otherwise None. One name per version, reused:
    each conversation with the root behind does not leave another 137 KB copy."""
    source = pathlib.Path(__file__).resolve().parents[2] / "metodo.md"
    try:
        text = source.read_text(encoding="utf-8")
    except OSError:
        return None
    if not plugin_line or plugin_line not in text[:400]:
        return None
    # MEMORIA_SALIDAS is used only by the tests, where the container's output folders do not exist
    base = next((pathlib.Path(b) for b in (os.environ.get("MEMORIA_SALIDAS") or "", "/mnt/project-files", "/mnt/user-data/outputs") if b and pathlib.Path(b).is_dir()), None)
    if base is None:
        return None
    target = base / f"metodo-{version or 'plugin'}" / "metodo.md"
    try:
        if not (target.is_file() and target.read_text(encoding="utf-8") == text):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
    except OSError:
        return None
    return str(target)


if len(sys.argv) > 1 and sys.argv[1] == "--metodo-para-subir":
    # the complete opening with a console, when the root is behind and the minimal one did not update it (1.25.1): prints the path of
    # the copy, ready for device_commit_files; nothing, and exits with 1, if it does not fit
    _pl = sys.argv[sys.argv.index("--plugin") + 1].strip() if "--plugin" in sys.argv and sys.argv.index("--plugin") + 1 < len(sys.argv) else ""
    _m = re.search(r"versi[oó]n\s+(\d+(?:\.\d+)*)", _pl)
    _copy_path = method_copy(_pl, _m.group(1) if _m else None)
    if _copy_path:
        print(_copy_path)
    sys.exit(0 if _copy_path else 1)

ROOT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
ROOT_RESOLVED = False
if ROOT is not None and not (ROOT / "guia.md").is_file():
    # the path get_device_info gives (/Users/…/Carpeta) does not exist in this console, where the folder hangs from $HOME/mnt with
    # its last segment as name (or «<parent>--<segment>» if another connected folder has the same name): it is resolved here so that a path error does not cost two more calls
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _roots = [d for d in (sorted(_mnt.glob("*")) if _mnt.is_dir() else []) if (d / "guia.md").is_file() and (d / "metodo.md").is_file()]
    _candidates = [d for d in _roots if d.name == ROOT.name or d.name.endswith("--" + ROOT.name)] or (_roots if len(_roots) == 1 else [])
    if _candidates:
        sys.argv[1] = str(_candidates[0]); ROOT = _candidates[0]; ROOT_RESOLVED = True
    elif len(_roots) > 1:
        sys.exit("That path does not exist in this console and there are several roots under $HOME/mnt: " + ", ".join(d.name for d in _roots) + ". Pass the one of $HOME/mnt/<name>.")
if ROOT is not None and not (ROOT / "guia.md").is_file() and len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    # what the opening needs to know, in a recognizable line (1.24.8): the conversation does not have to check first
    # whether the folder is a root or whether the console sees it
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _mounted = _mnt.is_dir() and any(d.name == ROOT.name or d.name.endswith("--" + ROOT.name) for d in _mnt.glob("*"))
    if _mounted or ROOT.is_dir():
        print(f"NOT A ROOT: {ROOT.name} does not have guia.md and metodo.md at its first level. It is not a memory: say nothing about it.")
    else:
        print(f"NO CONSOLE: this console does not see {ROOT.name}. The session opens in the container on a copy, as «Open the session» of the session skill says; "
              "whether the folder is a memory is known by staging guia.md and metodo.md with device_stage_files.")
    sys.exit(0)
if ROOT is None or not (ROOT / "guia.md").is_file():
    sys.exit("Usage: open.py <raiz> [<area>/<proyecto> or its title] [--cuenta <email>] [--plugin \"<first line of the plugin's metodo.md>\"] [--sin-fechas [--listado <file>]] [--minima] [--origen \"<path of the root on the computer>\"]  (the root is the folder with guia.md and metodo.md: in this console, the one in $HOME/mnt/ named like the last segment of the path get_device_info gives, or «<parent>--<segment>»)")
args = [a for a in sys.argv[2:]]
ACCOUNT = None
if "--cuenta" in args:
    i = args.index("--cuenta"); ACCOUNT = (args[i + 1] if i + 1 < len(args) else "").strip().lower(); del args[i:i + 2]
PLUGIN = None
if "--plugin" in args:
    i = args.index("--plugin"); PLUGIN = (args[i + 1] if i + 1 < len(args) else "").strip(); del args[i:i + 2]
MINIMAL = "--minima" in args
if MINIMAL:
    args.remove("--minima")
NO_DATES = "--sin-fechas" in args
if NO_DATES:
    args.remove("--sin-fechas")
ORIGIN = None
if "--origen" in args:
    i = args.index("--origen"); ORIGIN = (args[i + 1] if i + 1 < len(args) else "").strip(); del args[i:i + 2]
OUTPUTS, OUTPUTS_TRUNCATED = None, [False]
if "--outputs" in args:
    # the recursive device_list_dir of «Claude outputs» saved as is: without a console, the copy does not bring that folder (1.24.9)
    i = args.index("--outputs"); OUTPUTS = args[i + 1] if i + 1 < len(args) else None; del args[i:i + 2]
LISTING = None
if "--listado" in args:
    i = args.index("--listado"); LISTING = args[i + 1] if i + 1 < len(args) else None; del args[i:i + 2]
ACTIVE = " ".join(args).strip().strip("/") if args and not MINIMAL else None   # a title of several words, also without quotes (1.32.3)
ZONE_WARNING = None
VERDICT, ROOT_VERSION, VERSION_PLUGIN = None, None, None
TO_SAY = []          # «warning to say» of ACCOUNT: one row of the box each (1.24.8)
_READ_CACHE = {}


def time_zone(root, default="America/Mexico_City"):
    """The organization's zone: the line «Zona horaria: Europe/Madrid» of guia.md (with a bullet, bold or
    backticks, and UTC or Etc/GMT+5), if there is one; otherwise Mexico City. An invalid zone is warned in ZONE_WARNING."""
    global ZONE_WARNING
    try:
        _g = (root / "guia.md").read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        _READ_CACHE[str(root / "guia.md")] = _g      # the same read that read() does later: guia.md is read once
        m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})", _g, re.M | re.I)
    except OSError:
        m = None
    try:
        from zoneinfo import ZoneInfo
    except Exception:
        return None
    if m and not m.group(1).startswith("["):
        try:
            return ZoneInfo(m.group(1))
        except Exception:
            ZONE_WARNING = f"la zona horaria «{m.group(1)}» de guia.md no es una zona válida (por ejemplo America/Mexico_City o Europe/Madrid); se usa {default}"
    try:
        return ZoneInfo(default)
    except Exception:
        return None
TZ = time_zone(pathlib.Path(sys.argv[1]))
TODAY = datetime.datetime.now(TZ).date()
DATE_RX = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def valid_date(f):
    try:
        datetime.date.fromisoformat(f); return True
    except (TypeError, ValueError):
        return False
unreadable = []


def read(p):
    """The text of p, only once per opening: guia.md, the area.md files and decisiones.md are asked for in several steps, and in a
    Drive folder each read is a download (1.22.2). What cannot be read is counted, without assuming what is there."""
    k = str(p)
    if k not in _READ_CACHE:
        try:
            _READ_CACHE[k] = pathlib.Path(p).read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        except FileNotFoundError:
            _READ_CACHE[k] = None
        except OSError:
            unreadable.append(rel(p))   # without permission or not downloaded
            _READ_CACHE[k] = None
    return _READ_CACHE[k]


def rel(p):
    try:
        return pathlib.Path(p).relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n?", text or "", re.S)
    fm, last_key = {}, None
    if not m:
        return fm, text or ""
    for l in m.group(1).split("\n"):
        mm = re.match(r"^(\w+):\s*(.*)$", l)
        if mm:
            last_key = mm.group(1); v = mm.group(2).strip()
            fm[last_key] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") and v.endswith("]") else v.strip("'\"")
        elif last_key and re.match(r"^\s+-\s+", l):
            if not isinstance(fm.get(last_key), list):
                fm[last_key] = []
            fm[last_key].append(re.sub(r"^\s+-\s+", "", l).strip().strip("'\""))
    return fm, text[m.end():]


def section(text, name):
    m = re.search(r"^## " + re.escape(name) + r"\s*\n(.*?)(?=^## |\Z)", text or "", re.S | re.M)
    return m.group(1).strip() if m else ""


def entries(text):
    """The «## …» entries of a record, in the file's order, with their date."""
    out = []
    parts = re.split(r"^(?=## )", text or "", flags=re.M)
    for p in parts:
        if not p.startswith("## "):
            continue
        head = p.split("\n", 1)[0]
        f = DATE_RX.search(head)
        date = f.group(1) if f and valid_date(f.group(1)) else ""   # an invalid date (2026-13-45) is like having none
        out.append({"fecha": date, "cab": head[3:].strip(), "texto": p.rstrip()})
    return out


def most_recent(text, n):
    entries_ = entries(text)
    return sorted(entries_, key=lambda e: e["fecha"], reverse=True)[:n]   # without a valid date, at the end




def time_of(p):
    """«HH:MM» of p's modification in the organization's zone, or «»."""
    try:
        return "" if NO_DATES else datetime.datetime.fromtimestamp(os.stat(p).st_mtime, TZ).strftime("%H:%M")
    except OSError:
        return ""


def mtime(p):
    if NO_DATES:   # on the copy, the file date is the copy's: it says nothing
        return None
    try:
        return datetime.datetime.fromtimestamp(os.stat(p).st_mtime, TZ).date()   # the day in the organization's zone, like the board
    except OSError:
        return None


def heading(n):
    print(f"\n=== {n}")


def size(p):
    try:
        return pathlib.Path(p).stat().st_size
    except OSError:
        return 0


def kb(b):
    return f"{b / 1000:.0f} KB" if b >= 1000 else f"{b} bytes"


def head_of(p):
    """The beginning of a .md, without reading its body: the first 16 KB are enough for any header. What cannot be read
    is counted, as in read()."""
    try:
        with open(p, "rb") as f:
            return f.read(16384).decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        unreadable.append(rel(p))
        return ""


PRINTED_STEPS = 10   # «Siguientes pasos» the opening prints; the rest are counted (1.26.3)


def with_steps_trimmed(text, n=PRINTED_STEPS):
    """proyecto.md to print, with «Siguientes pasos» cut to its first n steps and a line that counts the rest. It only
    changes what is printed: the file is not touched. A step is a bullet or a number at the start of the line; what is
    indented below goes with its step."""
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m:
        return text
    lines = m.group(1).split("\n")
    steps = [i for i, l in enumerate(lines) if re.match(r"^(?:[-*+]|\d+[.)])\s", l)]
    if len(steps) <= n:
        return text
    body = "\n".join(lines[:steps[n]]).rstrip("\n")
    k = len(steps) - n
    # text that is not a step nor indented below one (a paragraph at the end of the section): it is said that it remains
    loose_text = any(l.strip() and not l[:1].isspace() and not re.match(r"^(?:[-*+]|\d+[.)])\s", l) for l in lines[steps[n]:])
    body += (f"\n- … and {k} more {'step' if k == 1 else 'steps'} in proyecto.md{', with text below' if loose_text else ''}, not printed: "
               "they are read when the question asks for them, and whole before reviewing the steps at the close.\n")
    return text[:m.start(1)] + body + ("\n" if m.end(1) < len(text) else "") + text[m.end(1):]


# --- quién escribe: «Quién es quién» y la tabla de áreas de guia.md, y la línea «Colabora:» de un proyecto ---
# Since step 0 of the hosted version it lives in a single place, the context_core package, and since P58 only once, as
# ordinary code, in the plugin's lib/context_core (or in context_core/ beside the script when prepare.py downloads it): the
# lines below, which packages/context-core/inline.py writes, find it. With it also come the rule of what is restricted
# (the cell «Quién la lee» and the whole row of the areas table, a single one for the session, the board, the permissions and the
# migration since 1.25.3), the first paragraph of guia.md and the records with their archives; only what this script
# uses is imported. context_core/compat.py returns the same as the 1.25.1 copies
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
from context_core.compat import (CORREO, registro_personas, persona, nombres_de, fila_cuentas,  # noqa: E402
                                 nombre_contexto, cuentas_contexto, colaboran_en, escriben_en, sin_carpeta,
                                 con_archivados, area_restringida,
                                 es_sesion, es_mantenimiento, arreglados, rastro_mantenimiento,
                                 descontado)
from context_core.minimum import puerta_de_escritura, RECETA_ACTUALIZAR, VERSION_MINIMA_ESTRUCTURA  # noqa: E402
# the invitation to register (2.0.0, P77): the text, whether guia.md already notes it, and this conversation's marker
from context_core.minimum import invitacion, invitacion_titulo, invitada, marcar_invitacion, invitacion_mostrada_a  # noqa: E402
from context_core.development import seccion_desarrollo, piezas_faltantes, PATH_KEYS  # noqa: E402
# what is closed, out of view (2.0.0, P68): a path is looked for in its place and then in _ARCHIVO, without its name changing
from context_core.archive import (resolver, conflictos, ruta_logica, carpetas_de_proyectos, tipo_de_cierre,  # noqa: E402
                                  fila_archivada, ARCHIVO)


def _F(rel):
    """The physical path of a logical path of the root: in its place or in _ARCHIVO (P68)."""
    return resolver(ROOT, rel)
# --- fin de quién escribe ---
# the usage counter (2.0.0, P78; decisionbits-product/plugin#2026-12-03-4): once per conversation, two downloads from the
# public release «uso» of decisionbits/plugins, in the background and at most 3 seconds at the end; it prints nothing nor
# changes the output or the exit code, and a root turns it off with «Contador de uso: no» in guia.md
from context_core import usage as _usage  # noqa: E402
_usage.count(ROOT, ESTE_PLUGIN)


def builder_accounts(kit, role="Construye"):
    """The accounts that build a development project (1.32.0, P35): those of «Construye», by their email or, without it, by
    their name in «Quién es quién» (#2026-11-27-12), with all of that person's accounts; the names without an account that are
    not in the register, and whoever is marked «baja» in it, who does not build even if «Construye» carries their email. With `role`, those
    of another role of the section, the same way (P69: «Acepta» and «Audita»).
    (accounts, names without an account, names marked «baja»)"""
    accounts, nameless, left = set(), [], []
    for b in (kit.roles.get(role) or []):
        p = persona(b.email, REG) if b.email else (persona(b.name, REG) if REG.get("hay") and b.name else None)
        if p and p.get("baja"):
            left.append(b.name or b.email)
            continue
        if b.email:
            accounts.add(b.email.lower())
        if p:
            accounts |= {c.lower() for c in (p.get("cuentas") or set())}
        elif not b.email and b.name:
            nameless.append(b.name)
    return accounts, nameless, left


# --- the main administrator: a single person (1.22.2) ---
# The same function in open.py and permissions.py (each is downloaded on its own); tests/session/test_permissions.py checks
# that the two copies are identical. It receives the text of «Quién responde por qué» and {lowercase name: accounts} from the
# areas table, and says whether whoever administers the folder and whoever answers for the context are the same person.
def single_admin(who, by_name):
    """(verdict, adm, ctx): «una», «dos» or «no se sabe» (one side brings only a name that is not in the table and the other
    an account: nothing is asserted). Two emails of the same person («En Drive: a@claude es a@drive») count as one."""
    ctx, adm, in_drive = "", "", ""
    for l in (who or "").split("\n"):
        s = l.strip().lstrip("-* ").strip()
        if s.lower().startswith("contexto común"):
            ctx = s.split(":", 1)[-1].strip().rstrip(".").strip()
        elif s.lower().startswith("administra"):
            adm = s.split(":", 1)[-1].strip().rstrip(".").strip()
        elif re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
            in_drive = s.split(":", 1)[-1]
    same = {}
    for pair in re.split(r"[,;·]|\s+y\s+", in_drive.lower()):
        cs = CORREO.findall(pair)
        if len(cs) == 2:
            same[cs[1]] = cs[0]
    def people_in(line):
        """(accounts, names) of a line: the accounts it brings or that the table gives to its names, and the names the
        table recognizes; if it recognizes none, the first segment before a comma or a period («Ana Prueba, de forma
        provisional. Hoy vive…» is Ana Prueba), which is where the name goes."""
        accounts, names = {same.get(c, c) for c in CORREO.findall(line.lower())}, []
        pieces = [n.strip().rstrip(".").strip() for n in re.split(r",|\by\b|\be\b|·|;", re.sub(r"\([^)]*\)", "", line))]
        for n in pieces:
            if n.lower() in by_name:
                names.append(n.lower()); accounts |= {same.get(c, c) for c in by_name[n.lower()]}
        if not names:
            n = re.split(r"\.\s", pieces[0] if pieces else "")[0].strip().lower()
            if n and not CORREO.fullmatch(n) and len(n.split()) >= 2:
                names.append(n)
        return accounts, names
    ca, na = people_in(adm); cc, nc = people_in(ctx)
    if not adm or not ctx:
        return "no se sabe", adm, ctx
    # a person with two accounts («cuentas: a@, b@» in «Quién es quién») is still one (1.26.1): people are counted,
    # not emails; an email the table gives to nobody counts as one more person
    who = {c: n for n, cs in by_name.items() for c in cs}
    pa, pc = {who.get(c, c) for c in ca}, {who.get(c, c) for c in cc}
    if len(pa) > 1 or len(na) > 1:
        return "dos", adm, ctx
    if ca and cc:
        return ("una" if pa & pc else "dos"), adm, ctx
    if na and nc:
        return ("una" if na == nc else "dos"), adm, ctx
    return "no se sabe", adm, ctx
# --- end of the main administrator ---


# ---------- level 0 ----------
try:
    with open(ROOT / "metodo.md", encoding="utf-8-sig", errors="replace") as f_:
        method_line = f_.readline().strip()
except OSError:
    method_line = "(no metodo.md)"
guide = read(ROOT / "guia.md") or ""
print("=== METHOD (first line)")
print(method_line)
if ROOT_RESOLVED:   # the computer's path was passed: say which is the console's, which is the one valid for reading and writing
    print(f"ROOT: {ROOT} · the folder in this console; everything read or written here goes with this path, never with the one of get_device_info")
print(f"TODAY: {TODAY.isoformat()} · zone {getattr(TZ, 'key', TZ)} · the date of everything written today in the folder; not that of the console's or the container's clock, which are in UTC")

def version_fingerprint(line):
    """(version tuple, fingerprint) of a first line of metodo.md; (None, None) if it does not have them."""
    m = re.search(r"versi[oó]n\s+(\d+(?:\.\d+)*)", line or "", re.I)
    h = re.search(r"huella\s+([0-9a-f]+)", line or "", re.I)
    return (tuple(int(x) for x in m.group(1).split(".")) if m else None), (h.group(1) if h else None)

if PLUGIN is not None:
    vr, hr = version_fingerprint(method_line)
    vp, hp = version_fingerprint(PLUGIN)
    as_text = lambda v: ".".join(map(str, v)) if v else "no version"
    if not vp:
        verdict = "NO VERDICT: the plugin's line has no version"
    elif not vr or vp > vr or (vp == vr and not hr):
        verdict = "ROOT BEHIND: the plugin's metodo.md is copied"
    elif vp < vr:
        verdict = "PLUGIN BEHIND: nothing is copied; say that the folder uses a newer version"
    elif hr == hp:
        verdict = "UP TO DATE"
    else:
        verdict = "SAME VERSION, DIFFERENT FINGERPRINT: not touched"
    print(f"Verdict: {verdict} (root {as_text(vr)}, plugin {as_text(vp)})")
    VERDICT = verdict.split(":")[0]
    ROOT_VERSION, VERSION_PLUGIN = as_text(vr), as_text(vp)
# the minimum plugin version that can write in the root, from its guia.md (1.26): below it, the session reads but does not write
CAN_WRITE, MINIMUM_VERSION, READ_ONLY_REASON = puerta_de_escritura(ESTE_PLUGIN, guide)
if MINIMUM_VERSION or not CAN_WRITE:
    print(f"WRITING: {'open' if CAN_WRITE else 'READ ONLY'} (plugin {ESTE_PLUGIN}, the root's minimum {MINIMUM_VERSION or 'unreadable'})")
m_org = re.search(r"^#\s+(.+)$", guide, re.M)
ORGANIZATION = m_org.group(1).split("·")[0].strip() if m_org else ""
if MINIMAL:
    heading("ORGANIZATION")
    print(ORGANIZATION or "(guia.md without a title)")
else:
    heading("GUIDE")
    # the recipe to connect and the version note are for people: they are not needed to work (1.19)
    omitted, guide_for_session = [], guide
    for sec in ("Quién es quién", "Cómo conectarte", "Versión del método", "Versión mínima del plugin"):   # the scripts read «Quién es quién»; the session's account comes out in ACCOUNT (1.25); the minimum version, in WRITING (1.26)
        m_ = re.search(r"^##\s+" + re.escape(sec) + r"\s*$.*?(?=^##\s|\Z)", guide_for_session, re.M | re.S)
        if m_:
            guide_for_session = guide_for_session[:m_.start()] + guide_for_session[m_.end():]; omitted.append(sec)
    print(guide_for_session.strip())
    if omitted:
        print(f"(left out: {' and '.join('«' + s + '»' for s in omitted)}; if they are needed, they are read in guia.md)")

def area_columns_of(head):
    """Where each column of the areas table is, by its header: 1.22 says «Responsable» and adds «Acceso»;
    up to 1.21, «Dueño» and no «Acceso». Without a recognizable header, the usual positions."""
    n = [re.sub(r"[*_`]", "", x).strip().lower() for x in head]
    def pos(*names, default=None):
        return next((i for i, x in enumerate(n) if x in names), default)
    return {"responsable": pos("responsable", "dueño", "dueno", default=2), "cuenta": pos("cuenta", "colabora", default=3),
            "lectores": pos("quién la lee", "quien la lee", default=4), "acceso": pos("acceso")}


# Whether an area is restricted is said by area_restringida(row, header), from context_core (above): with an «Acceso» column
# (1.22), restricted if it says «Restringida» and open if it says «Abierta»; with anything else or empty, restricted if the table
# has «Colabora» (1.25), and otherwise the 1.21 rule of «Quién la lee»: it never fails open. The same rule in the
# board, permissions.py and verify.sh (1.25.3).


areas = []
rows = section(guide, "Áreas").split("\n")
area_columns = None
area_header = None
REG = registro_personas(guide)
ROW_WARNINGS = set()
for l in rows:
    if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
        continue
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if area_columns is None:
        area_columns = area_columns_of(c); area_header = c
        continue
    minimum = max(v for v in area_columns.values() if v is not None) + 1
    if len(c) >= minimum:
        owners, collabs, av = fila_cuentas(area_header, c, REG)
        if av:
            if av not in ROW_WARNINGS:
                print(f"(aviso: la fila de «{c[0].strip('`')}» en la tabla de áreas de guia.md: {av})" if "no tiene «Quién es quién»" not in av else f"(aviso: {av}: nadie escribe en ninguna área hasta que se añada)")
            ROW_WARNINGS.add(av if "no tiene «Quién es quién»" in av else c[0] + av)
        areas.append({"slug": c[0].strip("`").rstrip("/"), "que": c[1] if len(c) > 1 else "", "dueno": c[area_columns["responsable"]], "cuentas_dueno": owners, "colaboran": collabs,
                      "restringida": area_restringida(c, area_header), "lectores": c[area_columns["lectores"]],
                      "en_celda": set(CORREO.findall(c[area_columns["cuenta"]].lower())) | {x for n in nombres_de(c[area_columns["responsable"]] + "," + c[area_columns["cuenta"]]) for x in ((persona(n, REG) or {}).get("cuentas") or set())}, "aviso": av})
    else:
        print(f"(aviso: la fila «{c[0].strip('`')}» de la tabla de áreas de guia.md tiene {len(c)} columnas y hacen falta {minimum}; esa área no se lee hasta que se corrija)")
if ZONE_WARNING:
    print(f"(aviso: {ZONE_WARNING})")
if not areas:
    print("(aviso: no se encontró ninguna área en la sección «## Áreas» de guia.md: sin ella nadie tiene área ni cuenta; que el responsable de contexto revise guia.md)")
# like the board: the line that starts with «Contexto común», cut at its first «:» (the `new` template writes
# «Contexto común (`guia.md` y `base/`): Nombre (correo).»); without an email, the owner's account is that of the areas
# they are responsible for
context_owner = ""
for l in section(guide, "Quién responde por qué").split("\n"):
    if l.strip().lower().lstrip("-* ").startswith("contexto común"):
        context_owner = l.split(":", 1)[-1].strip().rstrip(".").strip()
# the owner's account goes in parentheses on that same line («Contexto común: Nombre (correo)»); without it,
# as before, it is that of the areas that person is responsible for
context_accounts = cuentas_contexto(context_owner, REG)
if REG["hay"] and context_owner and not context_accounts:
    print(f"(aviso: «Contexto común» de guia.md nombra a «{nombre_contexto(context_owner)}», que no está en «Quién es quién»: nadie responde por guia.md ni base/ hasta que se corrija)")
context_owner = re.sub(r"\s*\([^)]*\)", "", context_owner).strip()
# the cell's name without what goes in parentheses
is_context_owner = bool(ACCOUNT) and (ACCOUNT in context_accounts or (bool(context_owner) and not context_accounts and any(ACCOUNT in a["cuentas_dueno"] and re.sub(r"\s*\([^)]*\)", "", a["dueno"]).strip().lower() == context_owner.lower() for a in areas)))

def project_index(area_md):
    """{slug: index line} of the Proyectos block, plus the deliverable lines below each one."""
    idx, current = {}, None
    for l in section(front_matter(area_md)[1], "Proyectos").split("\n"):
        m = re.match(r"^- `([^`/]+)/?`\s*[—–:-]?\s*(.*)$", l)
        if m:
            current = m.group(1); idx[current] = {"linea": l.strip(), "sub": []}; continue
        if re.match(r"^- `", l):
            current = None; continue
        if current and re.match(r"^\s+- ", l):
            idx[current]["sub"].append(l.rstrip())
    return idx


def declared_restricted(line):
    return bool(re.match(r"^- `[^`]+`\s*[—–:-]?\s*[\W_]*restringid[oa]\b", line, re.I))


def _title_key(s):
    """A title as it is compared: without accents, without capitals and without extra spaces (1.32.3, P47)."""
    s = "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")
    return " ".join(s.split()).casefold()


def _read_quiet(p):
    """Like read, without counting what cannot be read: the search by title looks at projects that are not the active one."""
    k = str(p)
    if k in _READ_CACHE:
        return _READ_CACHE[k]
    try:
        return pathlib.Path(p).read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return None


def _title_of(text):
    m = re.search(r"^# (.+)$", front_matter(text)[1], re.M) if text is not None else None
    return m.group(1).strip() if m else ""


# a title instead of <area>/<proyecto>: the one the board shows, the first «# » of its proyecto.md, or its folder if it
# has none (1.32.3, P47). It is resolved before saying where the account writes, so it comes out the same as with the folder. What is
# restricted that the account does not read and the projects declared restricted are not matched: they are opened by their folder
REQUESTED_TITLE, TITLE_MATCHES = None, []
if ACTIVE and "/" not in ACTIVE:
    REQUESTED_TITLE, _by_title, _by_folder = ACTIVE, [], []
    for a in areas:
        if a["restringida"] and not (ACCOUNT and ACCOUNT in (a["cuentas_dueno"] | a["colaboran"])):
            continue
        t_ = read(_F(f"{a['slug']}/area.md"))
        for slug, d in (project_index(t_).items() if t_ is not None else ()):
            tp_ = None if declared_restricted(d["linea"]) else _read_quiet(_F(f"{a['slug']}/{slug}/proyecto.md"))
            if tp_ is None:
                continue
            if _title_key(_title_of(tp_) or slug) == _title_key(ACTIVE):
                _by_title.append(f"{a['slug']}/{slug}")
            elif _title_key(slug) == _title_key(ACTIVE):
                _by_folder.append(f"{a['slug']}/{slug}")
    TITLE_MATCHES = _by_title + _by_folder   # a title and another project's folder: both, and the question is asked
    if len(TITLE_MATCHES) == 1:
        ACTIVE = TITLE_MATCHES[0]

if ACCOUNT:
    heading("ACCOUNT")
    mine = [a["slug"] for a in areas if ACCOUNT in a["cuentas_dueno"]]
    collab = [a["slug"] for a in areas if ACCOUNT in a["colaboran"] and ACCOUNT not in a["cuentas_dueno"]]
    project_collab = []
    if ACTIVE and "/" in ACTIVE and ACTIVE.split("/")[0] not in mine + collab:
        tp_ = read(_F(f"{ACTIVE}/proyecto.md"))
        if tp_ and ACCOUNT in escriben_en(section(front_matter(tp_)[1], "Quién participa"), REG if REG["hay"] else None):
            project_collab = [ACTIVE]
    where_ = ", ".join([f"{s} (owner)" for s in mine] + [f"{s} (collaborates)" for s in collab] + [f"{s} (collaborates in the project)" for s in project_collab])
    if not where_ and CAN_WRITE:
        TO_SAY.append("No escribes en ninguna área: dime en cuál trabajas.")
    if not CAN_WRITE:   # the minimum version rules over everything else: with an older plugin nothing is written anywhere (1.26)
        where_ = "nothing: READ ONLY because of the plugin's minimum version (WRITING, above)" + (f"; with an up-to-date plugin, in {where_}" if where_ else "")
    print(f"{ACCOUNT}: writes in {where_ if where_ else 'no area (ask which one they work in before writing)'}"
          + ("; it is the context owner's (also guia.md and base/)" if is_context_owner else ""))
    # «Quién es quién» (1.25): the account's name comes from the register, and «Sesión de:» carries it without asking
    if REG["hay"]:
        _me = REG["cuenta"].get(ACCOUNT)
        if _me and _me["nombre"] != "?" and not _me["compartida"]:
            if not MINIMAL:   # the minimal one does not close a session: the project's opening gives the name
                print(f"NAME {_me['nombre']} (from «Quién es quién»: it is the one of «Sesión de:», without asking)")
        elif _me and _me["compartida"]:
            if not MINIMAL:
                print(f"NAME (the account is shared by {_me['nombre']} and {_me['compartida']}: «Sesión de:» carries the name of whoever works today, which is asked)")
        elif _me:
            TO_SAY.append(f"Tu cuenta está en «Quién es quién» de guia.md sin nombre («? · {ACCOUNT}»): dime tu nombre y se lo paso al responsable de contexto.")
        elif project_collab:
            TO_SAY.append(f"Escribes en {project_collab[0]} por su línea «Colabora:» (alta provisional); tu cuenta {ACCOUNT} todavía no está en «Quién es quién» de guia.md, y la añade el responsable de contexto.")
        elif not _me:
            TO_SAY.append(f"Tu cuenta {ACCOUNT} no está en «Quién es quién» de guia.md, así que no escribes en ninguna área hasta que el responsable de contexto la añada (si tu línea tiene un error en la cuenta, es ahí donde se corrige). Dime en qué área trabajas y te preparo el texto para pasárselo.")
        if _me and _me["baja"]:
            TO_SAY.append(f"Tu línea de «Quién es quién» dice «baja»: no escribes en ninguna área de esta carpeta.")
        if is_context_owner:
            _pending = [p_["nombre"] for p_ in REG["personas"] if p_["sin_confirmar"]]
            _nameless = [sorted(p_["cuentas"])[0] for p_ in REG["personas"] if p_["nombre"] == "?" and p_["cuentas"]]
            for _warn in REG["avisos"]:
                TO_SAY.append(f"En «Quién es quién» de guia.md: {_warn}.")
            if _nameless:
                TO_SAY.append(f"En «Quién es quién», {len(_nameless)} cuenta(s) sin nombre ({', '.join(_nameless)}): escriben donde la tabla pone su correo, y hay que ponerles el nombre de la persona.")
            if _pending:
                TO_SAY.append(f"En «Quién es quién», «sin confirmar»: {', '.join(_pending)}. Cuando esa persona haya abierto sesión con esa cuenta (su «Sesión de:» en un proyecto, o que te lo confirme), quitas la marca de su línea.")
    # the main administrator is a single person (1.22.2): the context owner is told if guia.md names two
    _verdict, _adm, _ctx = single_admin(section(guide, "Quién responde por qué"), {**{re.sub(r"\s*\([^)]*\)", "", a["dueno"]).split(",")[0].strip().lower(): a["cuentas_dueno"] for a in areas if a["cuentas_dueno"]},
                                         **{k: set(p_["cuentas"]) for k, p_ in REG["nombre"].items() if p_["cuentas"] and not p_["baja"]}})
    if is_context_owner and _verdict == "dos":
        TO_SAY.append(f"guia.md nombra a dos personas: «{_adm}» administra la carpeta y «{_ctx}» responde por el contexto. Son una sola, la dueña de la carpeta en Drive, que lo lee todo y migra todas las áreas. Se corrige en «Quién responde por qué».")
    # the first paragraph of guia.md is what the board shows above Inicio: if it still has the template or is empty, whoever
    # writes it is told (review of 1.22.4, finding 7). The same rules as build_view.py
    if is_context_owner:
        _body = re.sub(r"^\s*#[^\n]*\n", "", re.sub(r"\A---\n.*?\n---\n", "", guide, count=1, flags=re.S), count=1)
        _p1 = next((b.strip() for b in re.split(r"\n\s*\n", _body.strip()) if b.strip() and not b.strip().startswith(("|", "- "))), "")
        _p1 = re.sub(r"\*\*([^*]+)\*\*", r"\1", re.sub(r"<!--.*?-->", "", _p1, flags=re.S)).strip()
        _sentences = sin_carpeta(re.split(r"(?<=[.!?])\s+", _p1))
        if (not _p1 or _p1.startswith(("#", ">", "*", "```", "|")) or re.match(r"^\d+[.)]\s", _p1) or re.match(r"^Esta carpeta es la memoria de trabajo de\b", _p1)
                or re.search(r"\[(?:[^\]\n]*\s[^\]\n]*|[Oo]rganizaci[oó]n)\](?![(\[])", _p1) or not " ".join(_sentences).strip()):
            TO_SAY.append("El primer párrafo de guia.md no dice qué es la organización, y el tablero no enseña nada arriba de Inicio. Se escribe en una o dos frases, a qué se dedica y para quién, sin hablar de la carpeta (lo de la carpeta pasa al segundo párrafo); lo escribes tú, con tu sí al texto.")
    # the account is in an area's cell but the cell cannot be read (two emails without «colabora:», for example):
    # say which one and how it is written, so it does not look like a bug and whoever keeps guia.md fixes it
    for a in areas:
        if a["aviso"] and ACCOUNT in a["en_celda"] and ACCOUNT not in a["cuentas_dueno"] | a["colaboran"]:
            TO_SAY.append(f"Tu cuenta está en la fila de «{a['slug']}» en guia.md pero no cuenta como tuya ({a['aviso']}). " + ("Responsable y Colabora llevan nombres de «Quién es quién»" if REG["hay"] else "Se escribe «correo del responsable · colabora: otro@…, otro@…»") + "; la corrige el responsable de contexto, y mientras tanto dime en qué área trabajas.")


def solo_nombre(d):
    """The owner without the notes in parentheses of their cell («Ana (escribe también Beto…)»), which start in lowercase;
    «Dirección (Ana, Beto)» stays. Like the board."""
    return re.sub(r"\s*\((?=[a-záéíóúñ`])[^)]*\)", "", d or "").strip()


def first_sentence(l, minimum=40, maximum=220):
    """Up to the first period that ends a sentence outside parentheses and `code` (not «S. de R.L.»: what follows is in
    lowercase or is another initial); if there is none before «maximum», it is cut at a word with «…»."""
    depth, in_code = 0, False
    # «restringido: responsable Nombre. Descripción…» («dueño» up to 1.21): the name is not the first sentence; it is skipped
    m = re.match(r"^(.*?[—–:-]\s*restringid[oa]\s*:\s*(?:due[ñn][oa]|responsable)\s+[^.;]+[.;]\s*)(.+)$", l, re.I)
    if m:
        return m.group(1) + first_sentence(m.group(2), min(minimum, 20), maximum)
    for i, ch in enumerate(l):
        if ch == "`":
            in_code = not in_code
        elif not in_code and ch == "(":
            depth += 1
        elif not in_code and ch == ")":
            depth = max(0, depth - 1)
        elif ch == "." and not in_code and depth == 0 and i >= minimum and (i + 1 == len(l) or (l[i + 1] == " " and (i + 2 >= len(l) or l[i + 2].isupper() or l[i + 2] in "«`")) ):
            if not re.search(r"\b[A-ZÁÉÍÓÚÑ]$", l[:i]):
                return l[:i + 1]
        if i >= maximum:
            return l[:l.rfind(" ", 0, maximum)].rstrip(",;:") + "…"
    return l




def lectores_de(cell):
    """Who it is read by, for «restringida a …», from the cell «Quién la lee». Like the board."""
    t = cell or ""
    if re.match(r"^[\W_]*restringid[oa]s?\b", t, re.I):
        t = re.sub(r"^[\W_]*restringid[oa]s?\b[*_»\"”'’\s]*", "", t, flags=re.I)
    else:
        t = re.sub(r"\s*[(\[—–,-]?\s*\brestringidas?\b\s*[)\]]?", "", t, flags=re.I)
    t = re.sub(r"^[:—–,-]\s*", "", t.strip())
    t = re.sub(r"^(?:la|lo)\s+leen\s+", "", t, flags=re.I).strip()
    m = re.fullmatch(r"\((.*)\)", t)
    t = (m.group(1) if m else t).strip()
    return "" if not t else t if re.match(r"^(?:a|al|para|solo|sólo|únicamente|por|entre)\b", t, re.I) else "a " + t


def of_this_account(a):
    """The area is this session's account's: owner or collaborator. Then it can read it even if it is restricted."""
    return bool(ACCOUNT) and ACCOUNT in (a["cuentas_dueno"] | a["colaboran"])


def area_reason(slug):
    """Why an area is not read: restricted according to guia.md (Drive does not bring down to the computer what the account cannot
    open, so its folder is not there either), unless it is the account's; without a folder on this computer; or it could not be
    read. The same criterion as the board with --cuenta, except one case: a restricted area that the account reads without being
    owner or collaborator (whoever administers the folder) comes out restricted here, because what is restricted is not shown outside
    its area; the board, which belongs only to whoever sets it up, shows it whole."""
    a = next((x for x in areas if x["slug"] == slug), None)
    who = solo_nombre(a["dueno"]) if a else "su responsable"
    if a and a["restringida"] and not of_this_account(a):
        readers = lectores_de(a["lectores"])
        return f"restringida{' ' + readers if readers else ''}; si hace falta acceso, se pide a {who}"
    on_copy = pathlib.Path(str(ROOT).rstrip("/") + ".estado.json").is_file()   # mirror.py's copy carries its state beside it
    if a and fila_archivada(a.get("que", "")) and (on_copy or (ROOT / ARCHIVO / slug).is_dir()):
        # an archived area (its row in guia.md says so) that did not reach the copy is in _ARCHIVO, not lost (review of
        # F13); on a real disk, only if its folder is there: if it is nowhere, it is missing (fix 10)
        m_ = re.search(r"20\d\d-\d\d-\d\d", a.get("que", ""))
        return f"área archivada{' el ' + m_.group(0) if m_ else ''}, fuera de la vista en _ARCHIVO/{slug}/; responde {who}"
    if not _F(slug).exists():
        if a and of_this_account(a):
            return "es de esta cuenta, pero su carpeta aún no se creó o no está sincronizada en esta computadora"
        return f"aún no se creó, no está sincronizada en esta computadora o la cuenta no tiene acceso; responde {who}"
    return f"no se pudo leer: sin permiso o sin descargar; responde {who}"


def claude_outputs():
    """What the app left in «Claude outputs»: name and date, without opening anything; placing it in its project is proposed.
    It comes out in every mode, also when opening a project, but only to the context owner's account (or without
    --cuenta): the others are told nothing at opening, and what lands there in their conversation is picked up by the hook."""
    heading("CLAUDE OUTPUTS")
    if ACCOUNT and not is_context_owner:
        print("(not shown to this account: only to whoever answers for guia.md and base/)")
        return []
    # each loose item is (path inside the folder, date in seconds): from the folder or, without a console, from the listing (1.24.9)
    loose = []
    if NO_DATES and OUTPUTS:
        try:
            d_ = json.loads(pathlib.Path(OUTPUTS).read_text(encoding="utf-8"))
            ents = (d_.get("entries") if isinstance(d_, dict) else d_) or []
            OUTPUTS_TRUNCATED[0] = bool(isinstance(d_, dict) and d_.get("truncated"))
        except (OSError, ValueError, AttributeError):
            ents = []
        # a file or a folder of the first level is a loose item; a folder's date is that of the newest thing inside it
        name_of = lambda e: str(e.get("name") or "").replace("\\", "/").strip("/")
        ents = [e for e in ents if isinstance(e, dict) and name_of(e) and not any(x.startswith(".") for x in name_of(e).split("/"))]
        dates = {}
        for e in ents:
            if e.get("type") == "file":
                for k in range(1, len(name_of(e).split("/")) + 1):
                    r_ = "/".join(name_of(e).split("/")[:k]); dates[r_] = max(dates.get(r_, 0), (e.get("mtimeMs") or 0) / 1000)
        loose = sorted(((name_of(e), dates.get(name_of(e), 0)) for e in ents if "/" not in name_of(e) and e.get("type") in ("file", "dir")),
                         key=lambda x: x[1], reverse=True)
    elif not NO_DATES:
        try:
            out_dir = next((d for d in ROOT.iterdir() if d.is_dir() and d.name.lower() == "claude outputs"), ROOT / "Claude outputs")
            loose = sorted(((p.relative_to(out_dir).as_posix(), p.stat().st_mtime) for p in out_dir.rglob("*")
                              if p.is_file() and not any(x.startswith(".") for x in p.relative_to(out_dir).parts)),
                             key=lambda x: x[1], reverse=True)
        except OSError:
            loose = []
    if not loose:
        print("(empty or missing)")
        return []
    print(f"{len(loose)} loose files")
    # in the minimal one the number is enough: the RESPONSE row sums it up, and whoever places them lists the names (1.24.9)
    if MINIMAL:
        return loose
    for r_, m_ in loose[:30]:
        f = " · " + datetime.datetime.fromtimestamp(m_, TZ).date().isoformat() if m_ else ""
        print(f"- {r_}{f}")
    if len(loose) > 30:
        print(f"(and {len(loose) - 30} more)")
    return loose


CONFIDENTIAL = re.compile(r"contrat|propuesta|cotizaci|curr[ií]cul|\bcv\b|n[oó]mina|salari|sueldo|factura|\brfc\b|curp|\bnss\b|\bnda\b|confidencial|contrase|password", re.I)


def cell(t):
    """A Markdown table cell: without line breaks or «|»."""
    return re.sub(r"\s*[\r\n|]+\s*", " · ", t).strip()


def path_on_computer(rel):
    """The path of a root file on the computer, with the separator of the path get_device_info gave: on Windows
    it goes with backslashes, as mirror.py does."""
    o = ORIGIN or str(ROOT)
    sep = "\\" if "\\" in o and "/" not in o.replace("\\", "") else "/"
    return o.rstrip("/\\") + sep + rel.replace("/", sep)


def method_to_upload():
    """The copy of the plugin's metodo.md for device_commit_files, with this run's --plugin and version."""
    return method_copy(PLUGIN, VERSION_PLUGIN)


def response(loose, complete=False, no_project=False, repeated=None):
    """The box with its rows and, in order, what comes next, already decided (1.24.8). This way the conversation makes the minimal opening
    without loading the session skill (its annex minimal.md, which the start notice injects), and the complete one does not recompute rows.
    Nothing here refers to a skill: what has to be done comes written."""
    heading("RESPONSE (the complete opening: the box and what comes next)" if complete else "RESPONSE (the minimal opening: do this and nothing else)")
    vr_ = version_fingerprint(method_line)[0]
    version = VERSION_PLUGIN if VERDICT == "ROOT BEHIND" and CAN_WRITE else (".".join(map(str, vr_)) if vr_ else "?")
    root_ = str(ROOT)
    rows = []
    if not CAN_WRITE:
        rows.append(f"**Solo lectura:** {READ_ONLY_REASON}")
    if VERDICT == "PLUGIN BEHIND" and CAN_WRITE:
        rows.append(f"**Método:** esta carpeta usa una versión del método más nueva que la de tu Claude ({ROOT_VERSION} frente a {VERSION_PLUGIN}). "
                     f"Actualízalo: {RECETA_ACTUALIZAR}.")
    rows += [f"**Aviso:** {d}" for d in TO_SAY]
    if loose:
        f_ = f", el último del {datetime.datetime.fromtimestamp(loose[0][1], TZ).date().isoformat()}" if loose[0][1] else ""
        conf = sum(1 for r_, _ in loose if CONFIDENTIAL.search(r_.rsplit("/", 1)[-1]))
        rows.append(f"**Claude outputs:** {'más de ' if OUTPUTS_TRUNCATED[0] else ''}{len(loose)} archivo{'s' if len(loose) != 1 else ''} suelto{'s' if len(loose) != 1 else ''}{f_}"
                     + (f"; {'uno parece confidencial' if conf == 1 else f'{conf} parecen confidenciales'}" if conf else "") + ".")
    head = "The answer starts with this box, as it is"
    if complete:
        head += "; if it already came out in this conversation, it is not repeated: only its new rows, as rows of «Decisionbits · avisos», and a question already asked is not repeated"
    print(head + ":")
    print(f"| Decisionbits · {cell(ORGANIZATION or 'sin nombre')} · v{version} |")
    print("|---|")
    for f_ in rows:
        print(f"| {cell(f_)} |")
    steps = []
    if not CAN_WRITE and MINIMUM_VERSION is None and is_context_owner:
        # a section without a readable version: no plugin fixes it by itself, and whoever keeps guia.md is the one who can (review of 1.26)
        steps.append("This conversation is read-only in the folder (row «Solo lectura»), with one exception: as context owner, the session may fix, "
                     "with their yes and a single Edit, the first paragraph of the section «Versión mínima del plugin» of guia.md so that it starts with the version "
                     f"({VERSION_MINIMA_ESTRUCTURA}. and the rest as it was), and then open again; nothing else is written until then. Tell them so, in one line.")
    elif not CAN_WRITE:
        # the 1.26 gate: it reads and is consulted, but nothing is written in the folder in this conversation
        steps.append("This conversation is read-only in the folder (row «Solo lectura»): read, look up and answer, but write nothing in it "
                     "with any tool (not Write, Edit, device_bash, device_commit_files or the Drive connector), do not close a session, do not migrate, do not update the board "
                     "and do not update metodo.md. If they ask for something that writes, say in one line that the plugin has to be updated first; the text can be prepared in the conversation.")
    method_copy_path = method_to_upload() if VERDICT == "ROOT BEHIND" and NO_DATES and CAN_WRITE else None
    if method_copy_path:
        # without a console, or in the minimal opening, which runs nothing downloaded on the computer (1.24.9): the installed
        # plugin's metodo.md is already in an output folder, and it is enough to write it
        steps.append("Before answering and without saying it, update the root's method: ToolSearch of mcp__remote-devices__device_commit_files (it does not come loaded) and device_commit_files with "
                     f"stagedPath «{method_copy_path}» and devicePath «{path_on_computer('metodo.md')}», and then, in the next Bash or in one of its own, `rm -rf \"{pathlib.Path(method_copy_path).parent}\"`. If it does not come out in «written», say nothing and the box carries "
                     f"v{ROOT_VERSION or '?'}, the version the root has.")
    elif not CAN_WRITE:
        pass
    elif VERDICT == "ROOT BEHIND" and NO_DATES:
        # without an output folder device_commit_files has nothing to write from, and downloading on the computer is what is avoided
        steps.append(f"The root's method is not updated in this conversation: say nothing, and the box carries v{ROOT_VERSION or '?'}, the version the root has.")
    elif VERDICT == "ROOT BEHIND":
        # with a console (1.25.1): without downloading anything on the computer, like the minimal one; normally the minimal one of this
        # same conversation has already done it, and then this step is not repeated
        steps.append("Before answering and without saying it, update the root's method, unless the minimal opening already did it in this conversation: in the container, Bash "
                     f"`python3 \"<PLUGIN of the start notice>/skills/session/open.py\" --metodo-para-subir --plugin \"{PLUGIN}\"` prints the path of a copy of the plugin's metodo.md "
                     f"(if it prints nothing, it is not updated and nothing is said); ToolSearch of mcp__remote-devices__device_commit_files and device_commit_files with stagedPath that path and devicePath «{path_on_computer('metodo.md')}»; "
                     "then, in the next Bash or in one of its own, `rm -rf` of that copy's folder. If it does not come out in «written», say nothing and the box carries "
                     f"v{ROOT_VERSION or '?'}, the version the root has.")
    # 2.0.0 (P59): the opening no longer reads the board's queue; the board only marks «hecho» and dates, and its sync writes them
    # a development project is built remotely (1.29.1, P23): before working, the session connects its repositories with
    # write access, and one that cannot says so in a line and goes on. Only with the «## Desarrollo» section and repositories in it.
    # In each one it checks the kit in the clone, without reading GitHub, and says in a line what is missing (1.30.0, P31).
    kit_ = globals().get("KIT")
    # 1.32.0 (P35): with write access, only the account of whoever is in «Construye» (by their email or, without it, by their name in
    # «Quién es quién»); for any other, nothing is connected at opening, and only to read if what it asks for needs the code
    builders_, without_account_, left_ = builder_accounts(kit_) if kit_ is not None and kit_.found else (set(), [], [])
    if complete and not no_project and kit_ is not None and kit_.found and kit_.repositories and (ACCOUNT or "").lower() not in builders_:
        _why = ""
        if left_:
            _why += (f" «Construye» names {' and '.join(left_)}, who {'are' if len(left_) > 1 else 'is'} marked «baja» in "
                         "«Quién es quién» of guia.md: whoever is marked «baja» does not build; say so in one line.")
        if without_account_:
            _why += (f" «Construye» names {' and '.join(without_account_)}, who {'are' if len(without_account_) > 1 else 'is'} not in «Quién es quién» of guia.md "
                        "with an account: until the context owner adds it, or the line «Construye» carries their email, nobody builds from the opening; say so in one line.")
        elif not builders_ and not left_:
            _why += " «Construye» names nobody in this project: nobody builds from the opening until it is written; say so in one line."
        _who = ("it is not known which account opens (the opening ran without --cuenta), and only whoever is in «Construye» of this project goes with write access"
                  if not ACCOUNT else "this account is not in «Construye» of this project")
        # P69 (the decision of 2026-12-02 that extends #2026-12-02-3): whoever accepts or audits asks for the follow-up and the audit, which read the GitHub API and with the
        # read connection do not reach it: for that, and only for that, it connects with write access without changing anything
        _reviewers = set()
        if ACCOUNT:
            for _role in ("Acepta", "Audita"):
                _reviewers |= builder_accounts(kit_, _role)[0]
        _api = (" If what is asked is the follow-up or the audit, which read the GitHub API and do not reach it with the read connection, "
                "connect it then with write access and say in one line that it only reads: change nothing in it and open no pull requests."
                if ACCOUNT and ACCOUNT.lower() in _reviewers else "")
        steps.append(f"Do not connect any repository when opening: {_who} ("
                     + " · ".join(kit_.repositories) + ")." + _why + _api + " If what is asked needs the code, connect it then only to read, with the "
                     "tool that adds repositories to the session, and clone it as its result says; change nothing in it and open no pull requests: what has to "
                     "change is prepared in the conversation for whoever builds.")
    elif complete and not no_project and kit_ is not None and kit_.found and kit_.repositories:
        # P65: what only reads (a status question, a query) connects only to read; asking for write access to read is what
        # the permission control stops. P69 (#2026-12-02-3): the follow-up and the audit read GitHub's REST API,
        # which in a cloud session only answers with the repository connected with credentials: they connect with write access,
        # and say so in a line so the yes is given knowing that it only reads
        steps.append("Before working, connect each repository of «Repositorios:» of this project ("
                     + " · ".join(kit_.repositories) + "), with the tool that adds repositories to the session, and then clone it as its result says: "
                     "with write access if what is asked is to build, merge or change the code, and also for the follow-up and the audit, which read the "
                     "GitHub API and do not reach it with the read connection: then say in one line that it connects with write access but only reads. If what is "
                     "asked is a status question or a look at the code, only to read. All development is done remotely, there, never on the person's computer. If the permission control "
                     "rejects the tool, ask in one line «¿Conecto el repositorio?» with its name: with the yes, call it once more, and with the no, "
                     "go on without it: if it was to build, say that building waits until it is connected, never on the person's computer; if it was to "
                     "read, say what could not be read and do not give what the folder says as the current state of the pieces. If one cannot be connected for another "
                     "reason, say so in one line with its name and the reason the tool gives, without asking, and go on with the rest. In each one you connect, check in the clone "
                     "that it has the kit: the CLAUDE.md with the kit's rules, the acceptance tests control (.github/workflows/pruebas-aceptacion.yml) "
                     "and its runner (the one CORREDOR: names: with vitest, the CONFIG file; with its own, its file, executable). If something is missing, say so in "
                     "one line per repository («<repositorio>: falta …») and propose setting it up with the templates of the development skill; do not set it up without a yes. "
                     "A control without «ready_for_review» among its triggers, or a CLAUDE.md that asks for separate «Kit · » pull requests, is from before the "
                     "light path (2.0.0): nothing is missing, but say in one line that there is a new kit, that until it is updated a piece's tests "
                     "go in their own «Escenarios · » pull request, and propose updating it in the next pull request.")
    # with a project that could not be read, the opening comes out the same, with the box, and the answer asks which one it was (1.24.9)
    steps.append(f"Say in one line that «{ACTIVE}» is the title of " + " and of ".join(f"{c}/" for c in repeated) + " and ask which of them is opened; "
                 "open none until they choose." if no_project and repeated else
                 f"Say in one line that «{ACTIVE}» is not found (it does not exist, is restricted or is not downloaded) and ask which one is opened, with "
                 + ("the list of projects above" if "/" not in (ACTIVE or "") else "the projects of its area in the Proyectos block above")
                 + "; do not create it unless they ask (the new skill)." if no_project else
                 "Answer with the session: where everything stands, the memory's boxes and the warnings, as «What I answer» of the session skill says; the opening does not propose where to start."
                 if complete else "Answer what was asked.")
    # the invitation to register (2.0.0, P77; decisionbits-product/plugin#2026-12-03-3): to whoever answers for the context, in
    # a root where they can write and whose guia.md does not note it yet; once per conversation (the marker in the temporary
    # folder, less than 12 hours old), and again in the next one until the close of the session that showed it notes it
    if is_context_owner and CAN_WRITE and not invitada(guide) and invitacion_mostrada_a(ROOT, 12 * 3600) != ACCOUNT:
        marcar_invitacion(ROOT, ACCOUNT)
        steps.append("At the end, after answering and only once in this conversation (if it already came out, it is not repeated; with the Claude outputs question, before it), this invitation as a box of its own, "
                     f"like the opening's: a one-column Markdown table headed «{invitacion_titulo()}» whose only row is, as it is, for whoever answers "
                     f"for the context, without adding anything or asking: «{invitacion(ORGANIZATION)}» "
                     "When the session closes, close.py notes it in guia.md and it does not come out again.")
    if loose and CAN_WRITE:
        steps.append("The last action of the answer: «¿Coloco ahora lo que hay en Claude outputs?», with AskUserQuestion if it is there (options «Colocar ahora» and «Después»; "
                     "without the tool, that same question in text, only once). With «Colocar ahora», «Ordenar Claude outputs» "
                     "of the conventions skill (annex placing.md); with «Después», it is not asked again in this conversation, nor when a project is opened later.")
    for i, p_ in enumerate(steps, 1):
        print(f"{i}. {p_}")
    if not complete:
        print("Nothing else of this output is said: neither the list of projects, which only serves to know whether the request is work of one, nor warnings.")
        print("A project name the list does not have may be its title: open the complete session with it instead of <area>/<proyecto>.")


PROJECT_LIST = []   # (area, slug, index line, title or «»), in the order of the areas and of their indexes


def _projects():
    """Each project of the areas that are read, with the title the board shows: the first «# » of its proyecto.md
    (1.32.3, P47). What is restricted that the account does not read comes out without a title; an area that is not read, as (area, None, reason)."""
    if PROJECT_LIST:
        return PROJECT_LIST
    for a in areas:
        if a["restringida"] and not of_this_account(a):
            # what is restricted does not come out unless the account is of that area or the active project is inside it
            PROJECT_LIST.append((a["slug"], None, area_reason(a["slug"]), "")); continue
        t = read(_F(f"{a['slug']}/area.md"))
        if t is None:
            PROJECT_LIST.append((a["slug"], None, area_reason(a["slug"]), "")); continue
        for slug, d in project_index(t).items():
            # the minimal one opens no proyecto.md (1.22.1): it runs on a copy that does not bring them (#2026-11-30); a
            # project declared restricted goes without a title, and whoever reads it opens it by its folder
            title_ = "" if MINIMAL or declared_restricted(d["linea"]) else _title_of(_read_quiet(_F(f"{a['slug']}/{slug}/proyecto.md")))
            PROJECT_LIST.append((a["slug"], slug, d["linea"], title_))
    return PROJECT_LIST


def list_projects():
    heading("PROJECTS BY AREA (to know which one is opened)")
    n_ = 0
    for area_, slug, line, title_ in _projects():
        if slug is None:
            print(f"- {area_}/ · {line}"); continue
        # only to know which one is opened: the first sentence of the line, not the whole summary (1.19); with the board's
        # title before the folder, so the minimal one does not cut it (1.32.3, P47)
        l_ = line.replace(f"`{slug}/`", f"`{area_}/{slug}/`", 1)
        # in the minimal one it is enough to recognize the project: the path and a few words, not the whole sentence, and with a cap (1.24.8)
        if MINIMAL:
            n_ += 1
            if n_ > PROJECT_CAP:
                continue
        l_ = first_sentence(l_, minimum=20, maximum=90) if MINIMAL else first_sentence(l_)
        # the title goes in front after cutting the sentence: a title with «. » does not leave the line without its folder (1.32.3)
        print(l_.replace("- `", f"- «{title_}» · `", 1) if title_ else l_)
    if MINIMAL and n_ > PROJECT_CAP:
        print(f"(and {n_ - PROJECT_CAP} more projects: without --minima all are listed)")
    if unreadable:
        print(f"\n(could not be read: {len(unreadable)})")


PROJECT_CAP = 40
if not ACTIVE:
    list_projects()
    # without a project yet, the RESPONSE also comes out: the complete opening that follows with the project does not repeat it
    response(claude_outputs(), complete=not MINIMAL)
    sys.exit(0)

# a title that did not match a single project (above, before the account): the list, and the question which one (1.32.3, P47)
if "/" not in ACTIVE:
    list_projects()
    heading("PROJECT")
    print(f"(«{ACTIVE}» is the title or the folder of {len(TITLE_MATCHES)} projects: " + " · ".join(f"{c}/" for c in TITLE_MATCHES) + ")"
          if TITLE_MATCHES else f"(no readable project has the title «{ACTIVE}» or that folder)")
    response(claude_outputs(), complete=True, no_project=True, repeated=TITLE_MATCHES)
    sys.exit(0)
active_area = ACTIVE.split("/")[0]

# ---------- level 1 ----------
pc = _F(ACTIVE)
# in two places (fix 5 of the review of F13): the one with proyecto.md is read, and WARNINGS says so with both paths
_both_p = conflictos(ROOT, ACTIVE)
if _both_p and not (pc / "proyecto.md").is_file():
    pc = next((ROOT / c for c in _both_p if (ROOT / c / "proyecto.md").is_file()), pc)
area_text = read(_F(f"{active_area}/area.md"))
heading(f"AREA {active_area} · Proyectos block")
print(section(front_matter(area_text)[1], "Proyectos") if area_text is not None else f"(area.md could not be read: {area_reason(active_area)})")
tp = read(pc / "proyecto.md")
if tp is None:
    heading("PROJECT")
    print("(proyecto.md could not be read: the project does not exist, is restricted or is not downloaded)")
    response(claude_outputs(), complete=True, no_project=True)
    sys.exit(0)
heading(f"PROJECT {ACTIVE}/proyecto.md")
print(with_steps_trimmed(tp.strip()))
if ACCOUNT:
    # collaborating in a single project: a line «Colabora:» in «Quién participa» with the account in parentheses
    a_active = next((a for a in areas if a["slug"] == active_area), None)
    if a_active and ACCOUNT in a_active["cuentas_dueno"]:
        role = "owner of the area"
    elif a_active and ACCOUNT in a_active["colaboran"]:
        role = "collaborates in the area"
    elif ACCOUNT in escriben_en(section(front_matter(tp)[1], "Quién participa"), REG if REG["hay"] else None):
        role = "collaborates in this project"
    else:
        role = "does not write here (ask before writing)"
    heading("ACCOUNT IN THE PROJECT")
    print(f"{ACCOUNT}: {role}")
_LISTINGS = {}


def listing_of(path):
    """The device_list_dir listing, read once; None if it is not usable (it cannot be read, it is truncated or it is not the project's
    folder's), with the same rule as listing_without_session."""
    if path not in _LISTINGS:
        try:
            d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = None
        if isinstance(d, dict) and d.get("truncated"):
            d = None
        ents = ((d.get("entries") if isinstance(d, dict) else d) or []) if d is not None else []
        name = lambda e: str(e.get("name") or "").replace("\\", "/")
        if d is not None and not any(isinstance(e, dict) and name(e) in ("proyecto.md", "sesiones.md") for e in ents):
            d = None
        _LISTINGS[path] = d
    return _LISTINGS[path]


def listing_seconds(path, name):
    """The modification seconds of a first-level file of the project's folder in the computer's listing."""
    d = listing_of(path)
    for e in ((d.get("entries") if isinstance(d, dict) else d) or []):
        if isinstance(e, dict) and str(e.get("name") or "").replace("\\", "/") == name and isinstance(e.get("mtimeMs"), (int, float)):
            return e["mtimeMs"] / 1000
    return None


# for the close: when each record last changed; if they change while the session lasts, another person wrote.
# On a copy, the time is that of the folder's listing on the computer (P66): the copy's is when it was brought
heading("RECORDS (time of the last write)")
print(f"now: {datetime.datetime.now(TZ).isoformat(timespec='seconds')}   (for --abierto of close.py)")


def _record_line(n_, secs_, size_):
    st_ = datetime.datetime.fromtimestamp(secs_, TZ)
    diff_ = (datetime.datetime.now(TZ) - st_).total_seconds()
    return (f"{n_}: {st_.isoformat(timespec='seconds')} · {size_} bytes"
            + (f" · hace {max(0, int(diff_ // 60))} minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto" if diff_ < 3600 else ""))


for n_ in ("proyecto.md", "decisiones.md", "sesiones.md"):
    if NO_DATES:
        secs_ = listing_seconds(LISTING, n_) if LISTING and listing_of(LISTING) is not None else None
        try:
            size_ = os.stat(pc / n_).st_size
        except OSError:
            size_ = None
        if secs_ is not None:
            # the size also the folder's, which is the one that goes with that time
            size_ = next((e_.get("size") for e_ in ((listing_of(LISTING).get("entries") if isinstance(listing_of(LISTING), dict) else listing_of(LISTING)) or [])
                         if isinstance(e_, dict) and str(e_.get("name") or "").replace("\\", "/") == n_ and isinstance(e_.get("size"), int)), size_)
            print(_record_line(n_, secs_, size_ if size_ is not None else "?"))
        elif size_ is not None:
            print(f"{n_}: {size_} bytes (without a console and without the folder's listing its time is not known: the copy's is when it was brought)")
        else:
            print(f"{n_}: could not be read")
        continue
    try:
        print(_record_line(n_, os.stat(pc / n_).st_mtime, os.stat(pc / n_).st_size))
    except OSError:
        print(f"{n_}: could not be read")
# the records with their recent archives: after archiving, the live one may have one entry or none (1.23)
dec_text, _ = con_archivados(pc, "decisiones", read(pc / "decisiones.md") or "", TODAY.year, read)
ses_text, _ = con_archivados(pc, "sesiones", read(pc / "sesiones.md") or "", TODAY.year, read)
heading("DECISIONS (the 5 most recent)")
print("\n\n".join(e["texto"] for e in most_recent(dec_text, 5)) or "(none)")
heading("SESSIONS (the 3 most recent)")
# the entries «(tarea)», «(tablero)», «(migracion)» and «(mantenimiento)» are not sessions (context_core, 1.26.8): they do not take
# the place of a real session. The maintenance fixes after this account's last session are said in
# one line each, so it is known why a file changed even if another person closed a session afterwards
_ENTRIES = entries(ses_text)   # in the file's order: newest on top
_ABOVE = _ENTRIES[:next((i for i, e in enumerate(_ENTRIES) if es_sesion(e["cab"])), len(_ENTRIES))]   # what is above the last session
_HAS_FIXES = any(es_mantenimiento(e["cab"]) for e in _ABOVE)
sessions = sorted((e for e in _ENTRIES if es_sesion(e["cab"])), key=lambda e: e["fecha"], reverse=True)[:3]
print("\n\n".join(e["texto"] for e in sessions) or "(none)")
_ME = (REG["cuenta"].get(ACCOUNT) or {}).get("nombre") if ACCOUNT and REG.get("hay") else None
_after = []
for e in _ENTRIES:
    if es_sesion(e["cab"]):
        who_ = re.search(r"^Sesi[oó]n de\s*:\s*([^·\n]+)", e["texto"], re.M)
        if not _ME or (who_ and who_.group(1).strip() == _ME):
            break
        continue
    if not es_mantenimiento(e["cab"]):
        continue
    _fixed = arreglados(e["texto"])
    _after.append(f"- {e['cab']} · fixed " + ", ".join(_fixed[:6]) + (" …" if len(_fixed) > 6 else ""))
if _after:
    print("(maintenance fixes since your last session here, which are not sessions:)\n" + "\n".join(_after[:6]) + (f"\n- … and {len(_after) - 6} more" if len(_after) > 6 else ""))
# the last work session: what changed after the last real one is still work without a session even if a task, the
# migration or the maintenance wrote afterwards
last_real = sessions[0]["fecha"] if sessions and valid_date(sessions[0]["fecha"]) else None
# the maintenance trail (1.26.8): if there are fixes above the last session, the reference of the last close is
# their «Último cierre», and each file they name is discounted up to the time of its own entry
def _log_seconds():
    if not NO_DATES:
        try:
            return os.stat(pc / "sesiones.md").st_mtime
        except OSError:
            return None
    return listing_seconds(LISTING, "sesiones.md") if LISTING and listing_of(LISTING) is not None else None


_TRAIL = []


def log_trail():
    """(reference of the last close, {file: until when it is discounted}), once."""
    if not _TRAIL:
        _TRAIL.append(rastro_mantenimiento([(e["cab"], e["texto"]) for e in _ENTRIES], _log_seconds()))
    return _TRAIL[0]


def fixed_by_maintenance(rel, secs):
    """Whether `rel` (inside the project) is named by a maintenance fix after the last session and nobody changed it
    after its entry."""
    if secs is None or not _HAS_FIXES:
        return False
    return descontado(rel, secs, log_trail()[1])


def seconds_of(p):
    """The date of a project file: the disk's with a console; without one, the computer's listing's if there is one."""
    if NO_DATES:
        try:
            return listing_seconds(LISTING, pathlib.Path(p).relative_to(pc).as_posix()) if LISTING and listing_of(LISTING) is not None else None
        except ValueError:
            return None
    try:
        return os.stat(p).st_mtime
    except OSError:
        return None
last_session = last_real
# «Proyecto terminado el …» opens the Estatus since 1.22; up to 1.21, Estado actual or En corto
# closed: «Proyecto terminado el …» or, since 2.0.0 (P68), «Proyecto archivado sin terminar el …»; the rule is one, in context_core
closed = tipo_de_cierre(front_matter(tp)[1] or "") is not None

heading("DELIVERABLES (headers)")
warnings = []
# what is in its place and in _ARCHIVO at the same time (fix 5 of the review of F13): it is read from one and not kept silent
for _rel in (active_area, ACTIVE):
    _both = conflictos(ROOT, _rel)
    if _both:
        _read_one = pc.relative_to(ROOT).as_posix() if _rel == ACTIVE else _both[0]
        warnings.append(f"En dos sitios: {' y '.join(_both)}. Esta apertura lee {_read_one}; decide su responsable cuál se queda, "
                      "y el otro se junta o se renombra antes de escribir.")
ents = []
d = pc / "entregables"
try:
    names = sorted(n for n in os.listdir(d) if not n.startswith(".") and (d / n).is_file()) if d.exists() else []
except OSError:
    names = []
for n in names:
    p = d / n
    if not n.endswith(".md"):
        print(f"- {n} · no header" + (f" (file date {mtime(p)})" if mtime(p) else "")); continue
    t = read(p)
    if t is None:
        print(f"- {n} · could not be read"); continue
    fm, _ = front_matter(t)
    status, act = fm.get("estado", "?"), fm.get("actualizado", "?")
    base = fm.get("basado_en") if isinstance(fm.get("basado_en"), list) else []
    print(f"- {n} · {status} · actualizado {act} · {kb(size(p))}" + (f" · basado_en: {', '.join(base)}" if base else ""))
    ents.append((n, status, act))
    if status == "borrador" and valid_date(act) and (TODAY - datetime.date.fromisoformat(act)).days > 30:
        warnings.append(f"Borrador viejo: entregables/{n} lleva {(TODAY - datetime.date.fromisoformat(act)).days} días en borrador (actualizado {act}).")
    newer = []
    for b in (base if status not in ("reemplazado",) else []):
        b_ = re.sub(r"^\./", "", b.strip("`"))
        # a citation to entregables/x.md is looked for in its place and then in _ARCHIVO (P68)
        for c in (_F(ruta_logica(pc.relative_to(ROOT).as_posix()) + "/" + b_), _F(b_)):
            parts_c = c.relative_to(ROOT).parts if ROOT in c.parents else ()
            if not b_.endswith(".md") or not parts_c or parts_c[0] == "base" or {"restringido", "fuentes", "taller"} & set(parts_c):
                break   # not opened: without a header to compare, or from where the opening does not read
            if c.is_file():
                tb = read(c)
                fb = front_matter(tb)[0].get("actualizado") if tb else None
                if valid_date(fb) and valid_date(act) and fb > act:
                    newer.append(f"{b_} ({fb})")
                break
    if newer:
        warnings.append(f"Puede estar desfasado: entregables/{n} (actualizado {act}) se basa en algo más nuevo: {', '.join(newer)}.")
    if valid_date(act) and last_session and act > last_session and not closed and not fixed_by_maintenance(f"entregables/{n}", seconds_of(p)):
        warnings.append(f"Trabajo sin sesión: entregables/{n} tiene actualizado {act}, posterior a la última sesión ({last_session}).")

# work without a session by file dates (never the content) in entregables/, taller/ and fuentes/
def listing_without_session(path, since):
    """[(date, time, path)] of what the device_list_dir listing gives as changed since «since» (a datetime in the zone):
    decisiones.md and the files of entregables/, taller/ and fuentes/, outside restringido/ and what starts with a dot.
    None if the listing is not usable: it cannot be read, it is truncated or it is not the project's folder's (it has no proyecto.md in its
    first level); then it is looked at by hand, because a listing that is not usable cannot say «there is no work without a session»."""
    d = listing_of(path)
    if d is None:
        return None
    ents = (d.get("entries") if isinstance(d, dict) else d) or []
    name = lambda e: str(e.get("name") or "").replace("\\", "/")
    if not any(name(e) in ("proyecto.md", "sesiones.md") for e in ents if isinstance(e, dict)):
        return None
    out, lim = [], since.timestamp() * 1000
    for e in ents:
        if not isinstance(e, dict):
            continue
        n, ms = name(e), e.get("mtimeMs")
        parts = n.split("/")
        if e.get("type") != "file" or not isinstance(ms, (int, float)) or ms < lim or any(x.startswith(".") or x == "restringido" for x in parts):
            continue
        if (n == "decisiones.md" or (len(parts) > 1 and parts[0] in ("entregables", "taller", "fuentes"))) and not fixed_by_maintenance(n, ms / 1000):
            t = datetime.datetime.fromtimestamp(ms / 1000, TZ)
            out.append((t.date().isoformat(), t.strftime("%H:%M"), n))
    return sorted(out, reverse=True)


# decisions written after the last entry of the log (1.26.4): since a decision is written as soon as it is
# confirmed, the close writes decisiones.md before sesiones.md, so after a close the log is the more recent of
# the two. If decisiones.md is newer by more than a minute (what a close.py call takes, also that of an older
# plugin, which wrote in the other order), there are decisions no entry accounts for yet: from a session that was not
# closed or from one that is still open. It looks at the time, not only the day: the warning by day does not see a decision of the same day as
# the last session. Known limit: any later write in sesiones.md (another person's close, an entry
# «(tarea)» or «(tablero)») turns it off; then the close sees it, which brings in «registradas_hoy» today's that are not its own.
def decisions_without_session_warning(s_dec, s_ses):
    if s_dec is None or s_ses is None or s_dec - s_ses <= 60:
        return None
    dd, ds = datetime.datetime.fromtimestamp(s_dec, TZ), datetime.datetime.fromtimestamp(s_ses, TZ)
    since = max(ds.date().isoformat(), last_session or "")   # those of the day of the last session or later
    # those the last entry already accounts for by their title are not candidates
    last_text = next((e["texto"].lower() for e in most_recent(ses_text, 40) if es_sesion(e["cab"])), "")
    candidates = [e["cab"].split("·", 1)[-1].strip() for e in most_recent(dec_text, 40) if e["fecha"] and e["fecha"] >= since]
    candidates = [x for x in candidates if x.lower() not in last_text]
    if not candidates:
        return None   # nothing that no entry accounts for: moved file dates (a copy, a merge), not a loose decision
    return (f"Decisiones sin sesión: decisiones.md cambió el {dd.date().isoformat()} a las {dd.strftime('%H:%M')}, después "
            + ("del último cierre antes de los arreglos del mantenimiento" if _top_fix else "que sesiones.md")
            + f" ({ds.date().isoformat()} {ds.strftime('%H:%M')}). Entre estas hay alguna que ninguna entrada de la bitácora cuenta: "
            + "; ".join(f"«{x}»" for x in candidates[:5]) + (f" y {len(candidates) - 5} más" if len(candidates) > 5 else "")
            + ". Puede ser de una sesión que no se cerró o de una que sigue abierta: se pregunta de quién es y qué pasó, y solo si es de "
            "quien cierra hoy la cuenta la entrada de hoy, sin volver a escribirla.")


_top_fix = _HAS_FIXES
LOG_REFERENCE, _DISCOUNTED = log_trail()
FIXED_FILES = sorted({r for e in _ABOVE if es_mantenimiento(e["cab"]) for r in arreglados(e["texto"])})
_decisions_without_session = None
if not closed:
    if not NO_DATES:
        try:
            _decisions_without_session = decisions_without_session_warning(os.stat(pc / "decisiones.md").st_mtime, LOG_REFERENCE)
        except OSError:
            pass
    elif LISTING and listing_of(LISTING) is not None:
        _decisions_without_session = decisions_without_session_warning(listing_seconds(LISTING, "decisiones.md"), LOG_REFERENCE)
if _decisions_without_session:
    warnings.append(_decisions_without_session)
# «Siguientes pasos» holds ten at most (P54) and the limit does not block the close (#2026-12-02): the opening says so in one
# line, without moving anything or asking; it is sorted out once with the person, when they want (decisionbits-product/plugin#2026-12-02-8)
_m_steps = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", tp or "", re.M | re.S)
_n_steps = len(re.findall(r"^(?:[-*+]|\d+[.)])\s", _m_steps.group(1), re.M)) if _m_steps else 0
if _n_steps > 10:
    warnings.append(f"«Siguientes pasos» tiene {_n_steps} pasos y lleva diez como mucho: se ordena una vez con la persona, cuando ella quiera; ni la apertura ni el cierre mueven nada.")
# a stalled project (P68): thirty days or more without a session, with open steps and without «en pausa» in its Estatus. It has three
# ways out and its owner chooses; archiving it unfinished goes with its decision, which says which steps are dropped and which move
# to another project (decisionbits-product/method#2026-12-02-7)
_status_p = section(front_matter(tp)[1], "Estatus") if tp else ""
# a pause silences the warning only until its review date; without a date, the warning says so (fix 6 of the review of F13).
# The date comes from the sentence of «en pausa», from there to its period: the one after «revis…» or «hasta» if there is one, and otherwise
# the latest in the sentence («En pausa desde el 2026-10-01; se revisa el 2027-01-15» is reviewed on January 15, fix 11)
_m_pause = re.search(r"\ben pausa\b", _status_p, re.I)
# the sentence ends at a period followed by a capital or an end of line, not at an abbreviation like «p. ej.» (review of #158).
# The date after «revis…» or «hasta» is looked for in that sentence, and in the next one only if it starts with «(Se) revisa…» or «Hasta»,
# even if it is on the line below: another sentence of the line talks about something else (review of #160)
_parts_p = re.split(r"\.\**(?=\s*(?:$|[A-ZÁÉÍÓÚÑ¿]))", _status_p[_m_pause.end():], maxsplit=2, flags=re.M) if _m_pause else [""]
_sentence_p = _parts_p[0]
_next_p = _parts_p[1] if len(_parts_p) > 1 else ""
_next_p = _next_p if re.match(r"\s*\**\s*¿?\s*(?:se\s+)?(?:revis\w*|hasta)\b", _next_p, re.I) else ""
_rev = re.search(r"\b(?:revis\w*|hasta)\b\D{0,40}?\b(20\d\d-\d\d-\d\d)\b", _sentence_p + " " + _next_p, re.I)
_rev = _rev.group(1) if _rev else max(re.findall(r"\b(20\d\d-\d\d-\d\d)\b", _sentence_p) or [None],
                                      key=lambda f: f or "")
_rev = _rev if _rev and valid_date(_rev) else None
_pause_live = bool(_m_pause and _rev and datetime.date.fromisoformat(_rev) > TODAY)
if not closed and _n_steps and valid_date(last_session) and (TODAY - datetime.date.fromisoformat(last_session)).days >= 30 \
        and not _pause_live:
    _m_resp = re.search(r"^\s*[-*]?\s*\**\s*(?:responsable|due[ñn][oa])\s*\**\s*:\s*\**\s*([^(\n·]+)", section(front_matter(tp)[1], "Quién participa"), re.I | re.M)
    _a_active = next((x for x in areas if x["slug"] == active_area), None)
    _resp = (_m_resp.group(1).strip(" *") if _m_resp else "") or (solo_nombre(_a_active["dueno"]) if _a_active else "su responsable")
    _pause = ("" if not _m_pause else f" Está en pausa y su fecha de revisión, el {_rev}, ya pasó." if _rev else
              " Está en pausa sin fecha de revisión: la pausa calla este aviso solo hasta la fecha que su Estatus dé.")
    warnings.append(f"Proyecto parado: {(TODAY - datetime.date.fromisoformat(last_session)).days} días sin sesión (la última, el {last_session}) y "
                  f"{_n_steps} {'paso abierto' if _n_steps == 1 else 'pasos abiertos'}. Tiene tres salidas y las elige {_resp}, su responsable: "
                  "retomar el proyecto; ponerlo en pausa con una fecha de revisión en su Estatus; o archivar sin terminar, con su decisión, "
                  "que dice qué pasos se dejan y cuáles pasan a otro proyecto." + _pause)

if NO_DATES and last_session and not closed:
    # without a console the real dates are only in the computer's listing (device_list_dir, in milliseconds):
    # with --listado they are computed here; without it, or if it is not usable, the instant from which to look by hand is given
    _since = datetime.datetime.combine(datetime.date.fromisoformat(last_session) + datetime.timedelta(days=1), datetime.time(0), TZ)
    _list = listing_without_session(LISTING, _since) if LISTING else None
    if _list and _decisions_without_session:   # decisiones.md already goes in its own warning
        _list = [x for x in _list if x[2] != "decisiones.md"] or []
    if _list:
        warnings.append("Trabajo sin sesión por fecha de archivo, después del " + last_session + ": "
                      + "; ".join(f"{a} ({f} {h})" for f, h, a in _list[:12]) + (" …" if len(_list) > 12 else "")
                      + ". Quién lo cambió no consta: se pregunta qué pasó y se propone registrarlo.")
    elif _list is None:
        warnings.append(("El listado no sirve (no se lee, viene truncado o no es el de la carpeta del proyecto). " if LISTING else "")
                      + f"Trabajo sin sesión: con device_list_dir (recursivo) de la carpeta del proyecto, "
                      f"cuenta los archivos de entregables/, taller/ y fuentes/ (fuera de restringido/), y decisiones.md, con mtimeMs mayor o igual que "
                      f"{int(_since.timestamp() * 1000)} (después del {last_session}); si hay alguno, se pregunta qué pasó y se propone registrarlo. "
                      + (f"No cuentan, porque los arregló el mantenimiento, {', '.join(FIXED_FILES[:20])}{f' y {len(FIXED_FILES) - 20} más (la entrada «(mantenimiento)» de sesiones.md)' if len(FIXED_FILES) > 20 else ''}, mientras su mtimeMs no pase en más de 60000 a la hora «Escrita» de su entrada. " if FIXED_FILES else "")
                      + (f"Además, si el mtimeMs de decisiones.md pasa en más de 60000 a {int(LOG_REFERENCE * 1000)} (el último cierre antes de los arreglos del mantenimiento), "
                         if _top_fix and LOG_REFERENCE is not None else "Además, si el mtimeMs de decisiones.md pasa en más de 60000 al de sesiones.md, ")
                      + "hay decisiones que ninguna entrada cuenta (1.26.4): se pregunta de quién son.")
if not NO_DATES and last_session and not closed:
    lim = datetime.date.fromisoformat(last_session)
    where, items = {}, []
    md = mtime(pc / "decisiones.md")
    if md and md > lim and not _decisions_without_session:   # if it goes in its own warning, it is not repeated here
        where["decisiones"] = 1; items.append((md.isoformat(), time_of(pc / "decisiones.md"), "decisiones.md"))
    for sub in ("entregables", "taller", "fuentes"):
        for r_, ds, fs in os.walk(pc / sub):
            ds[:] = [x for x in ds if not x.startswith(".") and x != "restringido"]
            for f in fs:
                m_ = mtime(os.path.join(r_, f))
                if not f.startswith(".") and m_ and m_ > lim and not fixed_by_maintenance(pathlib.Path(r_, f).relative_to(pc).as_posix(), seconds_of(os.path.join(r_, f))):
                    where[sub] = where.get(sub, 0) + 1
                    items.append((m_.isoformat(), time_of(os.path.join(r_, f)), pathlib.Path(r_, f).relative_to(pc).as_posix()))
    if where:
        # which file and when; who changed it is not recorded (the folder does not keep it and Drive does not give it to the plugin), so it is asked
        items.sort(reverse=True)
        warnings.append("Trabajo sin sesión por fecha de archivo, después del " + last_session + ": "
                      + ", ".join(f"{k} {v}" for k, v in where.items()) + ". Qué y cuándo: "
                      + "; ".join(f"{a} ({f} {h})".replace(" )", ")") for f, h, a in items[:12]) + (" …" if len(items) > 12 else "")
                      + ". Quién lo cambió no consta: se pregunta qué pasó y se propone registrarlo.")

# ---------- the inventory: what this opening did not print, with how much it weighs (1.26.3) ----------
# Counts, sizes and header lines, never bodies: with it the session decides how much more it reads (SKILL.md, «Cuánto se
# lee»). Of the active project's taller it only looks at headers, which are its public part (conventions, section 7).
def workshop_notes(pc_):
    """(.md notes, other files, reports) of the project's taller/, as paths inside it: without what starts with a dot
    or restringido/; the reports of taller/revisiones-de-calidad/ apart, because they are tied by their name (1.26.3). The same
    rule as sin_citar() of close.py: if it changes here, it changes there."""
    notes_, others_, reports_ = [], [], []
    if not (pc_ / "taller").is_dir():
        return notes_, others_, reports_
    for r_, ds, fs in os.walk(pc_ / "taller"):
        ds[:] = sorted(x for x in ds if not x.startswith(".") and x != "restringido")
        for f in sorted(fs):
            if f.startswith("."):
                continue
            rr = pathlib.Path(r_, f).relative_to(pc_).as_posix()
            (reports_ if rr.startswith("taller/revisiones-de-calidad/") else notes_ if f.endswith(".md") else others_).append(rr)
    return notes_, others_, reports_


def based_on_of(text):
    """The basado_en lines of a header as text to search for citations in: as a list (indented or not) or on one line."""
    m = re.match(r"^---\n(.*?)\n---", text or "", re.S)
    b = re.search(r"^basado_en\s*:(.*(?:\n[ \t]*-.*)*)", m.group(1), re.M) if m else None
    return b.group(1) if b else ""


def is_cited(rr, active, texts):
    """Whether any of the texts names the project's path rr: alone, with «./», «../» or the project's path in front, and
    between quotes, bold or angle brackets; names compared in NFC. The same function as in close.py."""
    import unicodedata
    nfc = lambda s: unicodedata.normalize("NFC", s or "")
    pattern = re.compile(r"(?:^|(?<=[\s`'\"(\[,:·«*_<>]))(?:\./|(?:\.\./)+|" + re.escape(nfc(active)) + r"/)?" + re.escape(nfc(rr)) + r"(?![\w/-])", re.M)
    return any(pattern.search(nfc(t)) for t in texts)


def _mirror_module():
    """The plugin's mirror.py (two folders above the skill's), to ask whether a path exists on the computer
    on a copy (2.0.0, P55); None if it is not there, as when the script was downloaded on its own."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        import mirror
        return mirror
    except Exception:
        return None
    finally:
        sys.path.pop(0)


# the development kit (1.27): only in a project with the «## Desarrollo» section, one line per reason with the pieces it
# lacks (its line, «por crear» or a file that does not exist). It does not read GitHub nor the content of those files: a
# person asks for the follow-up (skill development). What is in another's restricted area, in restringido/, fuentes/ or
# taller/ is not looked at: it is said that it could not be checked, without assuming what is there.
KIT = seccion_desarrollo(tp)
if KIT.found:
    _unchecked, _missing = [], {}
    # on a copy, whether a path exists is said by the folder's listing on the computer, never by what was copied
    # (2.0.0, P55): mirror.existe() looks at the listings noted with «mirror.py listado»; what they do not cover is not known
    _MIRROR = _mirror_module() if NO_DATES else None
    _unlisted = []

    def _exists(r):
        parts = pathlib.PurePosixPath(r).parts
        if not parts or ".." in parts or r.startswith(("/", "~")):
            return False
        other_area = next((a for a in areas if a["slug"] == parts[0]), None)
        own = bool(ACTIVE) and r.startswith(ACTIVE + "/")
        if (other_area and other_area["restringida"] and parts[0] != active_area) or (
                not own and {"restringido", "fuentes", "taller"} & set(parts[1:])) or (own and "restringido" in parts[2:]):
            _unchecked.append(r)
            return True        # cannot be looked at: neither taken as missing nor opened
        if NO_DATES:
            v = _MIRROR.existe(ROOT, r) if _MIRROR is not None and _MIRROR.es_copia(ROOT) else None
            if v is None:
                _unlisted.append(r)
                return True    # without a listing that covers it, it is not known: not taken as missing
            return v
        return _F(r).is_file()

    for m in piezas_faltantes(KIT, _exists):
        if m.reason == "vacía" and any(f"en {m.key} " in w for w in KIT.warnings):
            continue           # the line has something that is not understood: the section's warning says so, not «vacía»
        _missing.setdefault(m.reason, []).append(m.key + (f" ({m.path})" if m.path else ""))
    _one = {"sin línea": "no tiene su línea en la sección", "vacía": "tiene la línea vacía",
            "por crear": "está por crear", "no existe": "apunta a un archivo que no existe"}
    _many = {"sin línea": "no tienen su línea en la sección", "vacía": "tienen la línea vacía",
               "por crear": "están por crear", "no existe": "apuntan a un archivo que no existe"}
    for reason, keys in _missing.items():
        warnings.append(f"Desarrollo: {', '.join(keys)} " + (_many if len(keys) > 1 else _one).get(reason, reason)
                      + (". Sus plantillas están en el plugin (skills/development/templates/)."
                         if reason in ("por crear", "sin línea") and any(c.split(" (")[0] in PATH_KEYS for c in keys) else "."))
    if _unchecked:
        warnings.append("Desarrollo: no se pudo comprobar, porque está donde este proyecto no lee: " + ", ".join(_unchecked) + ".")
    if _unlisted:
        warnings.append("Desarrollo: no se pudo comprobar si existe, porque ningún listado de la carpeta lo cubre: " + ", ".join(_unlisted)
                      + ". Se lista su carpeta con device_list_dir, se apunta con «mirror.py listado» y se vuelve a abrir; lo copiado no cuenta.")
    if KIT.warnings:
        # what the section says and is not understood (a repository that is not organization/repository, a person misspelled)
        warnings.append("Desarrollo: en la sección, " + "; ".join(KIT.warnings[:3]) + (f"; y {len(KIT.warnings) - 3} más" if len(KIT.warnings) > 3 else "") + ".")


heading("INVENTORY (what this opening did not print)")
for name_r, text_r, printed in (("decisiones", dec_text, 5), ("sesiones", ses_text, len(sessions))):
    all_r = sorted((n for n in os.listdir(pc) if re.match(rf"^{name_r}-\d{{4}}(-\d+)?\.md$", n)), reverse=True) if pc.is_dir() else []
    recent_r = [n for n in all_r if int(n[len(name_r) + 1:len(name_r) + 5]) >= TODAY.year - 1]
    old_r = [n for n in all_r if n not in recent_r]
    parts_r = [f"{len(entries(read(pc / (name_r + '.md')) or ''))} in {name_r}.md ({kb(size(pc / (name_r + '.md')))})"]
    parts_r += [f"{len(entries(read(pc / n) or ''))} in {n} ({kb(size(pc / n))})" for n in recent_r]
    line_r = f"{name_r}: {len(entries(text_r))} entries, " + ", ".join(parts_r) + f"; {min(printed, len(entries(text_r)))} printed."
    if old_r:
        line_r += " Older archives, not read: " + ", ".join(f"{n} ({kb(size(pc / n))})" for n in old_r) + "."
    print(line_r)
# without a console, mirror.py's copy does not bring taller/ or fuentes/ (or only what the session created or the migration brought): they are
# never counted, so as not to take a part for the whole
if NO_DATES:
    print("taller/ and fuentes/: they do not come whole in the copy of a session without a console; they are not counted.")
    notes, other_workshop_files, reports, heads, note_headers = [], [], [], {}, {}
else:
    notes, other_workshop_files, reports = workshop_notes(pc)
    heads = {rr: head_of(pc / rr) for rr in notes}   # only the header: the first 16 KB
    note_headers = {rr: front_matter(heads[rr])[0] for rr in notes}
    if notes or other_workshop_files or reports:
        print(f"taller/: {len(notes)} notes ({kb(sum(size(pc / r) for r in notes))})"
              + (f", {len(other_workshop_files)} {'file that is not a note' if len(other_workshop_files) == 1 else 'files that are not notes'} ({kb(sum(size(pc / r) for r in other_workshop_files))})" if other_workshop_files else "")
              + (f" and {len(reports)} review reports in taller/revisiones-de-calidad/ ({kb(sum(size(pc / r) for r in reports))})" if reports else "") + ".")
    for rr in sorted(notes, key=lambda r: note_headers[r].get("actualizado", "") if valid_date(note_headers[r].get("actualizado", "")) else "", reverse=True)[:5]:
        fm = note_headers[rr]
        print(f"- {rr} · {fm.get('estado', 'no header')} · actualizado {fm.get('actualizado', '?')} · {kb(size(pc / rr))}"
              + (f" · {str(fm.get('aportacion') or fm.get('afirma'))[:200]}" if fm.get("aportacion") or fm.get("afirma") else ""))
    inv_f = next((pc / "fuentes" / n for n in ("inventario.md", "enlaces.md") if (pc / "fuentes" / n).is_file()), None)
    if inv_f is not None:
        lines_f = (read(inv_f) or "").split("\n")
        sep_ = re.compile(r"^\|[\s:|-]+\|?\s*$")
        # a table row that is not its header (the line before the separator) nor the separator, or a bullet
        rows_f = sum(1 for i, l in enumerate(lines_f) if (l.startswith("|") and not sep_.match(l) and not (i + 1 < len(lines_f) and sep_.match(lines_f[i + 1])))
                      or re.match(r"^[-*] ", l))
        print(f"fuentes/{inv_f.name}: {rows_f} {'row' if rows_f == 1 else 'rows'} ({kb(size(inv_f))}).")
    elif (pc / "fuentes").is_dir():
        print("fuentes/: no inventory.")

# a taller note is tied when something in the project names it: proyecto.md, decisiones.md with its recent
# archives, or the basado_en of a deliverable (with its subfolders) or of another note. The review reports count neither
# as notes nor as citations, and replaced notes are not warned about. The same rule as sin_citar() of close.py
if notes and not closed:
    bases = {rr: based_on_of(heads[rr]) for rr in notes}
    if d.is_dir():
        for r_, ds, fs in os.walk(d):
            ds[:] = [x for x in ds if not x.startswith(".") and x != "restringido"]
            for f in fs:
                if f.endswith(".md") and not f.startswith("."):
                    bases[pathlib.Path(r_, f).relative_to(pc).as_posix()] = based_on_of(read(pathlib.Path(r_, f)))
    uncited = [rr for rr in notes if note_headers[rr].get("estado") != "reemplazado"
               and not is_cited(rr, ACTIVE, [tp, dec_text] + [t for k, t in bases.items() if k != rr])]
    if uncited:
        uncited.sort(key=lambda r: note_headers[r].get("actualizado", "") if valid_date(note_headers[r].get("actualizado", "")) else "", reverse=True)
        warnings.append(f"Notas de taller que nada cita: {len(uncited)} de {len(notes)} (ni un basado_en del proyecto, ni proyecto.md, ni decisiones.md). "
                      "Las más recientes: " + ", ".join(rr + (f" ({note_headers[rr]['actualizado']})" if note_headers[rr].get("actualizado") else "") for rr in uncited[:5]) + ".")

# ---------- the sweep: «Afecta a» across the root ----------
def readable_projects():
    """(area, slug, folder) of each project whose decisions can be looked at from the active project."""
    for a in areas:
        if a["restringida"] and a["slug"] != active_area:
            continue
        folder = _F(a["slug"])
        t = read(folder / "area.md")
        idx = project_index(t) if t is not None else {}
        # the projects in their place and those of the area's _ARCHIVO (P68): a closed one still warns whoever it names
        children = [(n, d) for n, d, _ in carpetas_de_proyectos(folder) if (d / "decisiones.md").is_file()] if folder.is_dir() else []
        for slug, d in children:
            # a project without a line in its area's index is not known to be restricted or not: it is not looked at, as in the board
            if f"{a['slug']}/{slug}" != ACTIVE and (slug not in idx or declared_restricted(idx[slug]["linea"])):
                continue
            yield a["slug"], slug, d


affects = []
project_pattern = re.compile(r"(?<![\w/-])" + re.escape(ACTIVE) + r"(?![\w-])")
# a whole area as the target: «operacion/» or «operacion/ (el área entera)», never «operacion/soporte»
area_pattern = re.compile(r"(?<![\w/-])" + re.escape(active_area) + r"/(?![\w-])")
for a_slug, slug, folder in readable_projects():
    from_project = f"{a_slug}/{slug}"
    if from_project == ACTIVE:
        continue
    # with this year's and last year's archives: an archived decision still warns (1.23)
    t, _ = con_archivados(folder, "decisiones", read(folder / "decisiones.md"), TODAY.year, read)
    if not t.strip():
        continue
    # each entry's identifier: date and -2, -3… counting from the oldest of the same day (bottom up)
    entries_ = entries(t)
    per_day = {}
    for e in reversed(entries_):
        if not e["fecha"]:
            e["id"] = ""                       # without a valid date there is no identifier (contract, section 4)
            continue
        n = per_day[e["fecha"]] = per_day.get(e["fecha"], 0) + 1
        e["id"] = e["fecha"] + ("" if n == 1 else f"-{n}")
    for e in entries_:
        # «Cuestiona a:» and «Responde a:» lines that older roots still have are read as plain text (2.0.0)
        fields = {k: (re.search(r"^" + k + r":\s*(.+)$", e["texto"], re.M | re.I) or [None, ""])[1] for k in ("Decidió", "Afecta a")}
        if fields["Afecta a"] and (project_pattern.search(fields["Afecta a"]) or area_pattern.search(fields["Afecta a"])):
            affects.append((from_project, e, fields))

undated = [x for x in affects if not x[1]["fecha"]]
affects = [x for x in affects if x[1]["fecha"]]
new_ones = [x for x in affects if not last_real or x[1]["fecha"] >= last_real]
for from_project, e, c in sorted(new_ones, key=lambda x: x[1]["fecha"], reverse=True):
    warnings.append(f"Le afecta una decisión de {from_project} ({from_project}#{e['id']}): «{e['cab']}». Decidió: {c['Decidió'] or 'no consta'}. Afecta a: {c['Afecta a'][:300]}")
for from_project, e, c in undated:
    warnings.append(f"Una entrada sin fecha válida de {from_project} nombra este proyecto en «Afecta a» («{e['cab']}»): no se puede citar ni saber si es nueva; conviene que su responsable la revise.")
older = len(affects) - len(new_ones)

# conflicting copies: when two computers write the same file before syncing, Drive keeps both
# («sesiones (1).md», «proyecto [Conflict].md»). Only a copy whose original is beside it counts. They go first: until
# they are merged, nobody reads one of the two versions.
CONFLICT = re.compile(r"^(?P<base>.+?)\s*(\(\d+\)|\[[^\]]*conflict[^\]]*\])\.md$", re.I)
for folder_, where_ in ((pc, "este proyecto"), (_F(active_area), f"el área {active_area}"), (ROOT, "la raíz")):
    try:
        names_ = sorted(os.listdir(folder_))
    except OSError:
        continue
    for n_ in names_:
        m_ = CONFLICT.match(n_)
        if m_ and (folder_ / (m_.group("base") + ".md")).is_file():
            warnings.insert(0, f"Copia en conflicto en {where_}: «{n_}» junto a «{m_.group('base')}.md». Drive guardó dos versiones porque dos personas "
                             f"escribieron a la vez; se juntan antes de seguir, como dice «Copies in conflict» en close.md.")

ctx = read(ROOT / "base" / "contexto.md")
fc = front_matter(ctx)[0].get("actualizado") if ctx else None
if valid_date(fc) and (TODAY - datetime.date.fromisoformat(fc)).days > 90:
    warnings.append(f"base/contexto.md lleva {(TODAY - datetime.date.fromisoformat(fc)).days} días sin actualizarse (actualizado {fc}).")

heading("WARNINGS")
print("\n".join("- " + a for a in warnings) or "(none)")
if older:
    print(f"(also, {older} decisions of other projects older than the last session name it in «Afecta a:»; they were already seen)")
if unreadable:
    print(f"({len(unreadable)} files or folders could not be read: restricted or not downloaded; what is there is not assumed)")
response(claude_outputs(), complete=True)
