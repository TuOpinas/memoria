#!/usr/bin/env python3
"""Writes what a session close leaves (skill session, annex close.md), file by file and without overwriting anyone.

The skill prepares the texts; this script writes them. For each file it does read → change → write under a lock per
file, and checks right before writing that the file is still as it read it (same time, size and content); if it changed
in between, it reads it again and applies the change on the new text (compare-and-swap). So two closes on the same
project at once lose neither an entry nor a step: each entry goes on top of whatever is there, and each replacement is
applied on the version that is on disk. What another person wrote since the session was opened is reported (--abierto).

Usage:
  close.py <root> <area>/<project> <cambios.json> [--cuenta <email>] [--abierto <ISO time of open.py's «ahora» line>]
            [--sin-fechas [--listado <recursive device_list_dir of the project's folder>]] [--forzar <path>]... [--fuera-del-area <path>]... [--cualquier-fecha] [--sin-rotar] [--comprobar]

cambios.json, all optional:
  {"sesion": "## AAAA-MM-DD\\nTema: …\\nAvances: …\\nSesión de: Nombre · plugin X.Y.Z",
   "decisiones": ["## AAAA-MM-DD · Título\\nDecidió: …\\nPor qué: …\\nDescartado: …", …],
   "escribio": ["entregables/x.md", "taller/y.md"], "publico": ["entregables/z.md"],
   "proyecto": {"estatus": "whole text of the Estatus block, without the heading: «AAAA-MM-DD · **frase**» and its bullets",
                "reemplazos": [{"de": "exact old text", "a": "new text"}, …]},
   "area": {"linea": "- `slug/` — descripción",
            "entregables": [{"archivo": "x.md"}, "  - nombre — línea ya escrita · actualizado AAAA-MM-DD", …]},
   "estatus_area": "whole text of area.md's Estatus block, without the heading, with the priorities under «Siguiente»",
   "otros": [{"ruta": "<relative to the root, inside the project's area>", "reemplazos": [{"de": "…", "a": "…"}]}, …]}

Only the names of 1.22 are written, also in a root not migrated: the Estatus block goes under the title and removes an
«En corto» or a «Panorama» there may be; in an area, it also removes «Prioridades ahora», and the priorities not already in
the new Estatus are added under «Siguiente» (they come back in «fundidas»), so none is lost; with none of the
old ones, the Estatus is created under the title. Each Estatus has to start with «AAAA-MM-DD · **…**». A new entry with
«Trabajamos en:», «Pendiente:» or «Descartamos:» is rejected: old logs stay as they are, but what is new is
written with «Tema:» and «Descartado:». A deliverable given as {"archivo": "x.md"} is written in area.md as
«  - x — <its aportacion> · actualizado <its date>», read from its header in entregables/ (or «afirma», if the header was
not migrated yet); with neither of the two, the line that deliverable already had in the block is kept and goes in «sin_match». If
«entregables» does not come, the lines that were under the project are kept: the index never loses a deliverable through a
close. «otros» is written before area.md, so that the line of a deliverable published in the same call carries
the new date.

«escribio» and «publico» are the documents the session wrote (created or changed in their content) and the ones it published (moved to
vigente with «pásalo a vigente», skill conventions, annex publish.md), with their path inside the project. They go to the session's entry as «Escribió: …» and
«Publicó: …», right before «Sesión de:», each only if it brings something; so the board attributes each document to whoever
wrote it and to whoever published it (writing.md, format of sesiones.md). Each path has to be in the project's entregables/ or taller/
and exist; what is published, in entregables/ and vigente. With --abierto, the output brings in «sin_nombrar» the
documents of entregables/ and taller/ that changed since it was opened and are in neither of the two lists, so that the
session says whether they are its own: they are not attributed on their own, because another person may have written them. With --comprobar nothing is written:
the form and the authorship are validated (not the replacements nor the permissions) and «entrada» (the entry as it would end up, with its lines) and «sin_nombrar» are returned, to show what is due
complete before asking for the yes. Since 1.26.3 it also returns, writing nothing: «parecidas», for each new decision
that has any, up to five decisions of the project (with their archives of this year and the previous one) whose title shares
two meaningful words or more with its own, with their identifier, so that the session reads each one and judges whether the
new one replaces it (close.md, step 3; since 1.26.7 the list is not shown; those another one already replaced do not come out). Since
2.0.0 (P55) it does not return «sin_citar»: the close no longer asks about the workshop's loose notes. An «Escribió:» or «Publicó:» typed in «sesion» is rejected, and with «escribio» or «publico»
the entry has to carry «Sesión de: Nombre».

A decision is written as soon as it is confirmed (1.26.4): a call with «decisiones» and without «sesion» writes them mid-
session, without the board's mark, and returns in «registradas» their identifiers (which are also noted in this session's /tmp
state, by root and --abierto). A decision whose «## fecha · título» header is already in the log or in its
archives of this year and the previous one is not written again: it goes in «ya_estaban» or, if its text is different, in «distintas»
(it is not written either; the log is not edited). --comprobar also returns «registradas_hoy»: today's and
yesterday's decisions that are already there, with «esta_sesion» if this session wrote them, so that the close does not depend on what the conversation
remembers. Decisions are written before the log's entry: after a close, sesiones.md is the more recent of
the two, and open.py warns when decisiones.md is newer (a decision written in a session that was not closed).

Before writing an entry in sesiones.md or in decisiones.md, if the log goes over 1,500 lines or 100 KB, or its
newest entry is from a previous year, it is archived whole as «<log>-<year>.md» (if it already exists, «-2», «-3»…) and the live one
keeps its header, its title and the «Archivado:» line; today's entry goes in the new one. It comes back in «rotados» (de, a,
motivo, entradas). A call without «sesion» only looks at decisiones.md (1.26.4). --sin-rotar avoids it. open.py and the board read the archives of this year and the previous one along with the live one.

«Siguientes pasos» holds ten tasks at most (2.0.0, P54), but the limit never blocks a close
(shared-memory/plugin-memoria#2026-12-02): a close that leaves more is written all the same, with the entry and the decisions, and
comes back with «pasos_de_mas» (how many it leaves), which the answer says in one line, without asking or moving anything; --comprobar
says it without writing. Weighing a new step against the ten is the session's, before the close (close.md; the limit as a
writing rule, decisionbits-product/plugin#2026-12-02-8). It is counted like the opening: each bullet or number at the start of
the line. A mid-session decision does not look at it.

Before writing anything everything is checked: «sesion» starts with «## AAAA-MM-DD» and each decision with «## AAAA-MM-DD · », and that
date is today or yesterday in guia.md's time zone (open.py's HOY line), never that of the console's or the
container's clock, which run in UTC and in the afternoon already say tomorrow; a date different on purpose passes only with --cualquier-fecha;
each path of «otros» is inside the project's area (outside, only with --fuera-del-area and never guia.md, base/ or
restringido/). With --cuenta, the area's Estatus is written only by its responsible (guia.md's Cuenta cell) and the project's line
in area.md, by the responsible or whoever collaborates in the area; what it does not get to write goes in «rechazados». Each log entry goes
at the very top, under the title; one identical to one already there is not repeated. A replacement whose old text does not appear
exactly once, crosses a «## » heading or goes over twelve lines is not applied and comes back in «sin_match». A file that
would shrink to less than half is not written except with --forzar <path>. The header's `actualizado` is set to today (except when the only thing that changes is the header, such as adding `aportacion`) (in
guia.md's time zone) in each file written; line endings are kept as they were.

The maintenance trail (1.26.8) goes only in its own call, with {"mantenimiento": {"arreglos": [{"ruta": …, "que":
"cabecera|movido|renombrado|cita", "de": …}]}} and --cuenta, first with --comprobar and then without it: it writes an entry
«## AAAA-MM-DD (mantenimiento)» with «Arregló:», «Último cierre:» and «Escrita:», which is not a session (no rotation, no
board mark, no close box). What it checks and why is in maintenance_trail(), below. A «sesion» with one of the
labels of entries that are not sessions in its header is rejected, and so is a key that is not one of those above: a
misspelled name is not lost in silence.

The invitation to register (2.0.0, P77): a close with «sesion» and --cuenta, when an opening of this conversation (the
marker of the temporary folder, less than 12 hours old, as in open.py) showed the invitation to that account, which is that of whoever answers for the context, and
guia.md does not record it yet, writes in guia.md the line «Invitación a registrarse: AAAA-MM-DD» with today's date in the
organization's zone, at the end of the «Versión mínima del plugin» section (without it, at the end of guia.md), and nothing else.
guia.md then goes in «escritos», and it is registered before this call like the project's files.

First of all, before everything else (1.26): if guia.md has the «Versión mínima del plugin» section and this script is from a
plugin older than that version (ESTE_PLUGIN, which release.sh sets), or the section does not say which version, it writes nothing, not even with
--comprobar: it prints the JSON with «error» (the reason in plain words, with how to update), «solo_lectura», «version_minima» and
«plugin», and exits with 6.

It always prints a JSON: «escritos», «sin_match», «rechazados», «fallidos» (a file that could not be read or written, with
the reason), «ajenos» (files someone changed since --abierto, with the time; also those that changed while this
close was writing; never those this same close wrote), «reintentos», «hora» (now, ISO 8601 in UTC minutes, for the
board's mark), «documento» (that mark's id) and «escrito_en» (the time of this write; a call that is repeated carries the
--abierto of the opening, like all the session's calls); and, if any of «publico» did not end up vigente after the replacements of «otros», «no_publicado» with
those paths and an «error»: neither the entry nor the rest is written (only «otros» and, if due, the logs' rotation), and the
call is repeated fixed, without the replacements of «otros» that already came out in «escritos» (1.24.2). With --sin-fechas (on the container's copy, the session's path since 2.0.0: the copy carries the date of when it was brought) «ajenos» is empty,
except with --listado (2.0.0, P66): the recursive device_list_dir of the project's folder taken right before this call,
saved as is in a file. With it and --abierto, what changed on the computer since it was opened goes in «ajenos» if
this session did not return it, and in «sin_nombrar» (only of entregables/ and taller/, only on closing) if it returned it and the entry
does not name it. What was returned is said by what the session wrote, not by the time: «mirror.py hecho» notes when and with what size
it returned each file, and a file is this session's if the listing gives it that size and a time no more than two minutes
after that return. A listing that cannot be read, comes truncated or is not that of the project's folder does not count."""
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
import time

ESTE_PLUGIN = "1.32.5"   # this script's plugin version: release.sh sets it, and the root's minimum version is compared with it (1.26)
ATTEMPTS = 5
MAX_REPLACEMENT_LINES = 12

# --- quién escribe: «Quién es quién» y la tabla de áreas de guia.md, y la línea «Colabora:» de un proyecto ---
# Since step 0 of the hosted version it lives in one place, the context_core package, and since P58 only once, as
# ordinary code, in the plugin's lib/context_core (or in context_core/ beside the script when prepare.py downloads it): the
# lines below, which packages/context-core/inline.py writes, find it. With it also come the rule of what is restricted
# (the «Quién la lee» cell and the whole row of the areas table, one for the session, the board, the permissions and the
# migration since 1.25.3), guia.md's first paragraph and the logs with their archives; only what this script uses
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
from context_core.compat import (registro_personas, fila_cuentas, con_archivados, archivados_de,  # noqa: E402
                                 colaboran_en, escriben_en, nombre_de, es_sesion, es_mantenimiento, rastro_mantenimiento,
                                 descontado, clave_ruta, proyecto_terminado)
from context_core.minimum import puerta_de_escritura, VERSION_MINIMA_ESTRUCTURA  # noqa: E402
# the invitation to register (2.0.0, P77): the close of the session that showed it records it in guia.md
from context_core.minimum import invitada, con_invitacion, invitacion_mostrada_a  # noqa: E402
# what is closed out of view (2.0.0, P68): a closed project goes to <area>/_ARCHIVO/, a replaced deliverable to
# entregables/_ARCHIVO/, and none of that changes its logical path or its identifiers
from context_core.archive import (resolver, conflictos, destino_archivo, destino_vuelta, tipo_de_cierre, en_archivo,  # noqa: E402
                                  mover, MovimientoRechazado, ARCHIVO, con_minima, minima_para_archivo)
from context_core.compat import cuentas_de_nombres  # noqa: E402
from context_core.rules import with_archives  # noqa: E402
from context_core import usage as _usage  # noqa: E402   # the surface of «Sesión de:» (2.0.0, P78)
# the changes to the text live in context_core.write since 1.25.5: the server writes with the same functions
from context_core.write import (with_header_today, only_header_changed, with_entry_on_top, without_block,  # noqa: E402
                                with_block, ROTATE_LINES, ROTATE_BYTES, rotation_reason, plan_rotation)
# the logs' rotation (writing.md, section 8) lives in context_core.write since 1.26, as in the server;
# here remain the lock, creating the archive without overwriting anything, and writing the live log
ROTATION_REASONS = {"lines": f"pasa de {ROTATE_LINES} líneas", "bytes": f"pasa de {ROTATE_BYTES // 1000} KB", "year": "cambió el año"}


def with_section(t, name, body, before=None, aliases=()):
    return with_block(t, name, body, before=before, aliases=aliases)
# --- fin de quién escribe ---


def time_zone(root, default="America/Mexico_City"):
    """The organization's zone, as open.py reads it: guia.md's «Zona horaria:» line; otherwise, Mexico City."""
    try:
        m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})",
                      (root / "guia.md").read_text(encoding="utf-8-sig"), re.M | re.I)
    except OSError:
        m = None
    try:
        from zoneinfo import ZoneInfo
    except Exception:
        return None
    for z in ([m.group(1)] if m and not m.group(1).startswith("[") else []) + [default]:
        try:
            return ZoneInfo(z)
        except Exception:
            continue
    return None


def writes_in_project(root, area, pd, guide, account):
    """(writes, responsibles, text of proyecto.md): whether the account answers for the project or collaborates in it, by
    guia.md's areas table (the area's responsible or «Colabora») and the «Responsable:» and «Colabora:» lines of its «Quién
    participa» (P57, and the review of F12)."""
    reg = registro_personas(guide)
    owners, collab = celda_cuenta(root, area)
    try:
        tp = (pd / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        tp = ""
    who = re.search(r"^## Qui[eé]n participa\s*$(.*?)(?=^## |\Z)", tp, re.M | re.S)
    # the project's «Responsable:» line also writes (review of F12): whoever answers for a project may not be
    # in its area's row; the rule is one, in context_core (escriben_en), and the opening, the close and the board use it
    writes = account in owners | collab | escriben_en(who.group(1) if who else "", reg if reg.get("hay") else None)
    return writes, owners, tp


def outside_project(root, active, guide, account):
    """The plain-words reason why this account does not write in the project, or None if it writes (P57). Reading stays open:
    this is only for what close.py would write. Without an account it is not known who writes, and it is not rejected."""
    if not account:
        return None
    area = active.split("/", 1)[0]
    writes, owners, _ = writes_in_project(root, area, resolver(root, active), guide, account)
    if writes:
        return None
    reg = registro_personas(guide)
    names = sorted({nombre_de(d, reg) or d for d in owners})
    whom = (" y ".join(names) + f", que responde{'n' if len(names) > 1 else ''} por {area}") if names \
        else f"quien responde por {area} en la tabla de áreas de guia.md"
    return (f"{account} no responde por {active} ni colabora en él, así que no escribe aquí: escribe {whom}, y quien "
            f"colabora en el área o en el proyecto. Para trabajar aquí, pide a {names[0] if names else 'su responsable'} "
            "que te añada en «Colabora:» del proyecto; o pásale lo de hoy para que lo registre. Leer sí puedes. "
            "No se escribió nada")


def celda_cuenta(root, area):
    """(responsibles, collaborators) of the area according to guia.md's table: the Cuenta cell up to 1.24, Responsable and
    Colabora through «Quién es quién» since 1.25."""
    try:
        guide = (root / "guia.md").read_text(encoding="utf-8-sig")
    except OSError:
        return set(), set()
    m = re.search(r"^##\s+Áreas\s*$(.*?)(?=^##\s|\Z)", guide, re.M | re.S)
    head, reg = None, registro_personas(guide)
    for l in (m.group(1) if m else "").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if head is None:   # the columns by their header; without one, the fourth as Cuenta, as always
            head = c; continue
        if c[0].strip("`").rstrip("/") == area:
            from_, co, _ = fila_cuentas(head, c, reg)
            return from_, co
    return set(), set()


# ---------- read and write ----------
def read(p):
    with open(p, "rb") as f:
        b = f.read()
    st = os.stat(p)
    t = b.decode("utf-8-sig", errors="replace")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), (st.st_mtime_ns, st.st_size, hashlib.sha1(b).hexdigest()), crlf


def unchanged(p, signature):
    try:
        st = os.stat(p)
    except OSError:
        return False
    if (st.st_mtime_ns, st.st_size) != signature[:2]:
        return False
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest() == signature[2]


def write_file(p, text, crlf):
    """Writes to a unique temporary file beside it and puts it in place: nobody reads a half-written file."""
    if crlf:
        text = text.replace("\n", "\r\n")
    fd, tmp = tempfile.mkstemp(prefix="." + p.name + ".", suffix=".cerrar-tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return os.stat(p).st_mtime_ns


class FileLock:
    """A lock per file between processes of the same computer (in the /tmp the conversations share)."""
    def __init__(self, p):
        h = hashlib.sha1(str(pathlib.Path(p).resolve()).encode()).hexdigest()[:16]
        self.path = os.path.join(tempfile.gettempdir(), f"memoria-cerrar-{h}.lock")
        self.f = None
    def __enter__(self):
        try:
            import fcntl
            self.f = open(self.path, "a+")
            fcntl.flock(self.f, fcntl.LOCK_EX)
        except Exception:
            self.f = None
        return self
    def __exit__(self, *a):
        if self.f:
            try:
                import fcntl
                fcntl.flock(self.f, fcntl.LOCK_UN)
            except Exception:
                pass
            self.f.close()


# ---------- the changes to the text ----------
MAX_TASKS = 10   # «Siguientes pasos» holds ten at most (P54, shared-memory/plugin-memoria#2026-12-01-4)


def tasks(t):
    """The tasks of «Siguientes pasos»: each top-level line that starts with a bullet or a number, as
    the opening counts them (open.py, con_pasos_recortados)."""
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", t or "", re.M | re.S)
    return len(re.findall(r"^(?:[-*+]|\d+[.)])\s", m.group(1), re.M)) if m else 0


def with_replacements(t, replacements, no_match, path):
    for r in replacements or []:
        from_, a = r.get("de", ""), r.get("a", "")
        n = t.count(from_) if from_ else 0
        if n != 1:
            no_match.append({"ruta": path, "de": from_[:120], "veces": n, "motivo": "no aparece exactamente una vez"}); continue
        if re.search(r"^## ", from_, re.M) or from_.count("\n") >= MAX_REPLACEMENT_LINES:
            no_match.append({"ruta": path, "de": from_[:120], "veces": n, "motivo": "cruza un encabezado o pasa de doce líneas: parte el reemplazo"}); continue
        t = t.replace(from_, a)
    return t


def header_value(text, key):
    """The value of a YAML header key, without quotes; None if it is not there."""
    m = re.match(r"^---\n(.*?)\n---\n", text.replace("\r\n", "\n"), re.S)
    if not m:
        return None
    v = re.search(r"^" + re.escape(key) + r":[ \t]*(.*)$", m.group(1), re.M)
    if not v:
        return None
    v = v.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1].replace('\\"', '"')
    return v or None


def sublines_of(t, slug):
    """{name: line} of the deliverables the Proyectos block already lists under a project."""
    m = re.search(r"^## Proyectos\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    out, inside = {}, False
    for l in (m.group(1) if m else "").split("\n"):
        if re.match(r"^- `" + re.escape(slug) + r"/?`", l):
            inside = True; continue
        if inside and l.startswith("  "):
            mm = re.match(r"^\s+-\s+([\w.-]+)", l)
            if mm:
                out[mm.group(1)] = l.rstrip()
            continue
        inside = False
    return out


def deliverable_lines(pd, deliverables, no_match, rel, existing):
    """The deliverables' lines for area.md: a text is left as is; {"archivo": "x.md"} is built with the
    aportacion and the date of its header (section 2 of writing.md: the line is its aportacion). If it cannot be built,
    the line that deliverable already had is kept: the index never loses one through a close."""
    result = []
    for e in deliverables or []:
        if isinstance(e, str):
            result.append(e); continue
        name = str((e or {}).get("archivo", "")).replace("\\", "/").strip("/")
        name = name[len("entregables/"):] if name.startswith("entregables/") else name
        stem = pathlib.PurePosixPath(name).stem if name else ""
        p = pd / "entregables" / name
        if not name or ".." in name.split("/") or not p.is_file():
            no_match.append({"ruta": rel, "de": f"(entregable {name or '?'})", "veces": 0, "motivo": "no existe en entregables/" + ("; se conservó su línea de antes" if stem in existing else "")})
            if stem in existing:
                result.append(existing[stem])
            continue
        try:
            text = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            text = ""
        contribution = header_value(text, "aportacion") or header_value(text, "afirma")
        date = header_value(text, "actualizado")
        if not contribution:
            no_match.append({"ruta": rel, "de": f"(entregable {name})", "veces": 0, "motivo": "no tiene aportacion en la cabecera" + ("; se conservó su línea de antes" if stem in existing else ": pásale la línea escrita")})
            if stem in existing:
                result.append(existing[stem])
            continue
        result.append(f"  - {stem} — {contribution}" + (f" · actualizado {date}" if date else ""))
    return result


def old_priorities(t):
    """The bullets of «Prioridades ahora» (up to 1.21), so none is lost when writing the area's Estatus."""
    m = re.search(r"^## Prioridades ahora\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    out = []
    for l in (m.group(1) if m else "").split("\n"):
        x = l.strip()
        if re.match(r"^([-*]|\d+[.)])\s+", x):
            out.append(re.sub(r"^([-*]|\d+[.)])\s+", "", x))
        elif x and out:
            out[-1] += " " + x
    return [x for x in out if not x.startswith("[")]


def with_next(status, new):
    """Adds under «Siguiente» the priorities the Estatus does not bring (by their text). Returns (text, added)."""
    missing = [x for x in new if x and x not in status]
    if not missing:
        return status, []
    lines = status.rstrip("\n").split("\n")
    idx = next((k for k, l in enumerate(lines) if re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?", l, re.I)), None)
    if idx is None:
        idx = next((k for k, l in enumerate(lines) if re.match(r"^\s*[-*]\s*\**\s*Se completó", l, re.I)), 0)
        lines[idx + 1:idx + 1] = ["- **Siguiente:**"]; idx += 1
    end = idx + 1
    while end < len(lines) and re.match(r"^\s{2,}[-*]\s+", lines[end]):
        end += 1
    lines[end:end] = [f"  - {x}" for x in missing]
    return "\n".join(lines) + "\n", missing


def with_project_line(t, slug, line, deliverables):
    """In area.md's Proyectos block: the project's line and those of its deliverables, without touching the others."""
    m = re.search(r"^## Proyectos\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not m:
        return t, False
    block = m.group(1).split("\n")
    new_text = [line.rstrip()] + [e.rstrip() for e in deliverables or []]
    i = next((k for k, l in enumerate(block) if re.match(r"^- `" + re.escape(slug) + r"/?`", l)), None)
    if i is None:
        last_i = max((k for k, l in enumerate(block) if l.startswith("- `") or l.startswith("  - ")), default=-1)
        block[last_i + 1:last_i + 1] = new_text
    else:
        j = i + 1
        while j < len(block) and block[j].startswith("  "):
            j += 1
        block[i:j] = new_text
    return t[:m.start(1)] + "\n".join(block) + t[m.end(1):], True


def _mirror():
    """The plugin's mirror.py (two folders above the skill's); None if it is not there, as when the script was downloaded alone."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        import mirror
        return mirror
    except Exception:
        return None
    finally:
        sys.path.pop(0)


def exists_in_folder(pd, r):
    """On a mirror.py copy, whether the project's path r exists on the computer (True/False), or None if it is not known;
    outside a copy, None (the disk rules)."""
    root = pd.parent.parent
    mir = _mirror()
    if mir is None or not mir.es_copia(root):
        return None
    return mir.existe(root, f"{pd.parent.name}/{pd.name}/{r}")


def document_paths(lst, pd, what, bad, publish=False, others_of=None):
    """Normalizes the paths of «escribio» or «publico»: relative to the project, inside entregables/ or taller/, existing.
    What is published, in entregables/ and with `estado: vigente`, looked at on the text the replacements of «otros» of
    this same call will leave (publishing and closing in one single call). What does not comply goes to «malos» and nothing is written."""
    if lst is None:
        return []
    if not isinstance(lst, list):
        bad.append(f"«{what}» goes as a list of paths"); return []
    result = []
    for r in lst:
        r = str(r or "").replace("\\", "/").strip().strip("/")
        parts = r.split("/")
        if not r or ".." in parts or parts[0] not in ("entregables", "taller") or len(parts) < 2:
            bad.append(f"«{what}» carries «{r or '(empty)'}»: it takes the path inside the project, in entregables/ or taller/"); continue
        if publish and parts[0] != "entregables":
            bad.append(f"«{what}» carries «{r}»: only what is in entregables/ is published"); continue
        p = pd / r
        # on a copy (2.0.0, P55) the computer says it: what was registered, what is new, what was returned and the folder's
        # listing, never what was copied; with nothing covering it, the copy (the session wrote it there)
        v = exists_in_folder(pd, r)
        if v is False or (v is None and not p.is_file()):
            bad.append(f"«{what}» carries «{r}», which does not exist in the project" + (" (according to the folder's listing on the computer)" if v is False else "")); continue
        if publish and not p.is_file():
            bad.append(f"«{what}» carries «{r}», which exists in the folder but not in the copy: bring it with device_stage_files and repeat"); continue
        if publish and r.endswith(".md"):
            try:
                text_ = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
                text_ = with_replacements(text_, (others_of or {}).get(r), [], r)
                state = header_value(text_, "estado")
            except (OSError, UnicodeDecodeError):
                state = None
            if state != "vigente":
                bad.append(f"«{what}» carries «{r}», which is not vigente: it is published before closing («pásalo a vigente», skill conventions)"); continue
        if r not in result:
            result.append(r)
    return result


def with_surface(entry):
    """The surface where the session ran (cloud, desktop or unknown) at the end of its «Sesión de:» line (2.0.0, P78):
    so the root knows where its sessions ran without asking GitHub."""
    return _usage.with_surface(entry)


def with_authorship(entry, wrote, published):
    """Puts «Escribió:» and «Publicó:» in the entry, right before «Sesión de:» (at the end if it does not have it)."""
    extra = ([f"Escribió: {', '.join(wrote)}"] if wrote else []) + ([f"Publicó: {', '.join(published)}"] if published else [])
    if not extra:
        return entry
    lines = entry.strip("\n").split("\n")
    i = next((k for k, l in enumerate(lines) if re.match(r"^Sesi[oó]n de\s*:", l)), len(lines))
    lines[i:i] = extra
    return "\n".join(lines)


def unnamed(pd, opened, named):
    """Documents of entregables/ and taller/ changed since the session was opened and that are not in the lists."""
    out = []
    for sub in ("entregables", "taller"):
        base = pd / sub
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(pd).as_posix()
            if not p.is_file() or any(x.startswith(".") for x in rel.split("/")) or rel in named:
                continue
            try:
                if p.stat().st_mtime > opened:
                    out.append(rel)
            except OSError:
                pass
    return out


RETURNED_MARGIN = 120   # seconds: the computer's clock and the container's may not quite agree


def from_listing(path):
    """[(path inside the project, seconds, bytes)] of the files of the recursive device_list_dir of the project's
    folder, or None if it is no good: it cannot be read, comes truncated or is not that of the project's folder (without proyecto.md or
    sesiones.md in its first level), with the same rule as open.py."""
    try:
        d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(d, dict) and (d.get("truncated") or d.get("skeleton")):
        return None
    ents = [e for e in ((d.get("entries") if isinstance(d, dict) else d) or []) if isinstance(e, dict)]
    name = lambda e: str(e.get("name") or "").replace("\\", "/").strip("/")
    if not any(name(e) in ("proyecto.md", "sesiones.md") for e in ents):
        return None
    out = []
    for e in ents:
        n, ms = name(e), e.get("mtimeMs")
        if not n or e.get("type") == "dir" or not isinstance(ms, (int, float)) or any(x.startswith(".") for x in n.split("/")):
            continue
        out.append((n, ms / 1000, e.get("size") if isinstance(e.get("size"), int) else None))
    return out


def returned_in(root):
    """{path from the root: {cuando, bytes}} of what this session returned to the folder (mirror.py hecho); {} outside a copy."""
    mir = _mirror()
    if mir is None or not mir.es_copia(root):
        return {}
    try:
        return dict(mir.estado(root).get("devueltos_en") or {})
    except Exception:
        return {}


def changes_from_listing(root, active, listing, opened, tz):
    """(foreign, own) from the listing: what changed on the computer after --abierto. It is this session's if
    it returned it and the listing gives it the size it returned and a time no more than RETURNED_MARGIN after that of the
    return; the rest is another person's, with its time."""
    returned, foreign, own_files = returned_in(root), [], set()
    for n, secs, size in listing:
        if secs <= opened:
            continue
        rel = f"{active}/{n}"
        d = returned.get(rel)
        if isinstance(d, dict) and (size is None or size == d.get("bytes")) and secs <= (d.get("cuando") or 0) + RETURNED_MARGIN:
            own_files.add(n)
        else:
            foreign.append({"ruta": rel, "hora": datetime.datetime.fromtimestamp(secs, tz).isoformat(timespec="minutes")})
    return sorted(foreign, key=lambda a: a["ruta"]), own_files


def unnamed_from_listing(own_files, named):
    """What of entregables/ and taller/ this session returned and the entry does not name."""
    return sorted(r for r in own_files if r.split("/")[0] in ("entregables", "taller") and r not in named)


# ---------- what --comprobar also shows (1.26.3): similar decisions and untied workshop notes ----------
# Read only: the session judges it (the similar ones) or shows it (the notes) and the person decides. None of this changes what is written.
STOPWORDS = set("""
para como pero cada sino desde hasta entre sobre tras solo toda todo todas todos este esta estos estas otro otra otros
otras mismo misma cuando donde porque sigue siguen queda quedan puede pueden debe deben hace hacen tiene tienen sera
estan antes despues ahora nunca siempre tambien menos mucho cual cuales quien nada algo segun aunque mientras dentro
fuera bajo luego cuyo cuya sean esta eso esos esas aqui alli ellos ellas nuestro nuestra unos unas desde
with from that this these those into only when where which what have does each every stays goes before after until
than then there their them they will would also more less over under about once still both like same just must""".split())


def words(text):
    """The meaningful words of a title: lowercase, without accents, of four letters or more, without the stopwords, without
    the final «s» and in their first six letters, so that «decisión» and «decisiones» or «change» and «changes» meet.
    It is enough to propose candidates: whoever decides is the person."""
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFKD", (text or "").lower()) if not unicodedata.combining(c))
    out = set()
    for w in re.findall(r"[a-z0-9]+", t):
        if len(w) < 4 or w.isdigit() or w in STOPWORDS:
            continue
        if w.endswith("s") and len(w) > 4:
            w = w[:-1]
        out.add(w[:6])   # «decisión» and «decisiones», «change» and «changes»: the stem is enough to find candidates
    return out


def text_of(p):
    try:
        return p.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def entries_with_id(text):
    """A log's entries with their identifier, as open.py: the date and -2, -3… counting from the oldest
    of the same day; without a valid date, without identifier."""
    items = []
    for part in re.split(r"^(?=## )", text or "", flags=re.M):
        if not part.startswith("## "):
            continue
        head = part.split("\n", 1)[0][3:].strip()
        f = re.search(r"\b(20\d\d-\d\d-\d\d)\b", head)
        date = ""
        if f:
            try:
                datetime.date.fromisoformat(f.group(1)); date = f.group(1)
            except ValueError:
                pass
        items.append({"fecha": date, "titulo": re.sub(r"^20\d\d-\d\d-\d\d\s*·\s*", "", head), "texto": part.strip()})
    count = {}
    for e in reversed(items):
        if not e["fecha"]:
            e["id"] = ""
            continue
        n = count[e["fecha"]] = count.get(e["fecha"], 0) + 1
        e["id"] = e["fecha"] + ("" if n == 1 else f"-{n}")
    return items


def heading(entry):
    """«## AAAA-MM-DD · Título» of an entry, with the spaces joined: what says whether two entries are the same decision."""
    return re.sub(r"\s+", " ", (entry or "").strip().split("\n", 1)[0]).strip()


def title_of(entry):
    """A decision's title without its date, lowercase and with the spaces joined."""
    return re.sub(r"\s+", " ", re.sub(r"^##\s*20\d\d-\d\d-\d\d\s*·\s*", "", heading(entry))).strip().lower()


def already_recorded(entries, new, active, own_decisions):
    """(pending, already_there, different) of the new decisions against the log's entries with its archives
    (1.26.4). Since a decision is written as soon as it is confirmed, the close may send it again (after a
    compaction, or because the conversation does not remember it already went out):
    - one with the same «## fecha · título» header and the same text as one in the log goes in «ya_estaban»;
    - with the same header and another text, in «distintas»: it is not written (the log is not edited) and the close asks about it;
    - with the same title as one this same session wrote (in «own», with its project), even if it carries another date
      (a session open for several days that redates it), in «ya_estaban» with «misma_sesion».
    It is compared with all the entries of that header, not only the first."""
    by_heading, by_title = {}, {}
    for e in entries:
        by_heading.setdefault(heading(e["texto"]), []).append(e)
        if e["id"] and f"{active}#{e['id']}" in own_decisions:
            by_title.setdefault(title_of(e["texto"]), e)
    norm = lambda x: re.sub(r"\s+", " ", x or "").strip()
    pend, already, dist = [], [], []
    for d in new or []:
        if not isinstance(d, str):
            pend.append(d); continue
        same_heading = by_heading.get(heading(d)) or []
        same_ = next((e for e in same_heading if norm(e["texto"]) == norm(d)), None)
        if same_:
            already.append({"id": f"{active}#{same_['id']}", "titulo": same_["titulo"],
                       **({"esta_sesion": True} if f"{active}#{same_['id']}" in own_decisions else {})})
        elif same_heading:
            dist.append({"id": f"{active}#{same_heading[0]['id']}", "titulo": same_heading[0]["titulo"]})
        elif title_of(d) in by_title:
            e = by_title[title_of(d)]
            already.append({"id": f"{active}#{e['id']}", "titulo": e["titulo"], "esta_sesion": True, "misma_sesion": True})
        else:
            pend.append(d)
    return pend, already, dist


def of_today(active, entries, dates, own_decisions):
    """The log's decisions (with its archives) of today and yesterday in the organization's zone, and those this
    same session wrote whatever their date (a session open for several days), with their identifier; «esta_sesion» on those of
    this session (the /tmp state, by root and opening time, with the project in the identifier). It is what the close
    knows of what is already written without depending on what the conversation remembers (1.26.4)."""
    out = []
    for e in entries:
        if not e["id"]:
            continue
        ident = f"{active}#{e['id']}"
        if e["fecha"] in dates or ident in own_decisions:
            out.append({"id": ident, "titulo": e["titulo"], **({"esta_sesion": True} if ident in own_decisions else {})})
    return out


def references(line):
    """(project or None, identifier) of what a «Reemplaza:» line names in its first stretch: «area/proyecto#AAAA-MM-DD»,
    «#AAAA-MM-DD» or, in old logs, «AAAA-MM-DD»; without a project it is this same one."""
    first = (line or "").split(" · ")[0]
    return [(m.group(1), m.group(2)) for m in re.finditer(r"(?:([a-z0-9][\w.-]*/[a-z0-9][\w.-]*)#|#)?(20\d\d-\d\d-\d\d(?:-\d+)?)", first)]


def similar(active, text, new):
    """For each new decision, up to five of the project (the log with its archives of this year and the previous one) whose
    title shares with its own two meaningful words or more, from the one that shares most to the one that shares least, weighing more the
    words that are rare in the log. Words of too many titles do not count (of more than one in five with twenty
    decisions or more; of more than half with four to nineteen), nor do those another decision already replaced or those its
    own «Reemplaza:» names come out. To ask whether the new one replaces any."""
    import math
    items = [e for e in entries_with_id(text) if e["id"]]
    already = set()   # identifiers of this project that some decision already replaced
    for e in items:
        for line in re.findall(r"^Reemplaza\s*:\s*(.+)$", e["texto"], re.M | re.I):
            already |= {i for p, i in references(line) if p in (None, active)}
    words_of = {e["id"]: words(e["titulo"]) for e in items}
    df = {}
    for ws in words_of.values():
        for w in ws:
            df[w] = df.get(w, 0) + 1
    n = len(items)
    def distinguishes(w):
        return n < 4 or (df[w] * 2 <= n if n < 20 else df[w] * 5 <= n)
    out = []
    for d in new or []:
        if not isinstance(d, str):
            continue
        title_d = re.sub(r"^## 20\d\d-\d\d-\d\d\s*·\s*", "", d.strip().split("\n", 1)[0]).strip()
        mine = words(title_d)
        named_here = {i for line in re.findall(r"^Reemplaza\s*:\s*(.+)$", d, re.M | re.I) for p, i in references(line) if p in (None, active)}
        cands = []
        for e in items:
            if e["texto"] == d.strip() or e["id"] in already or e["id"] in named_here:
                continue
            shared = {w for w in mine & words_of[e["id"]] if distinguishes(w)}
            if len(shared) >= 2:
                cands.append((sum(math.log(1 + n / df[w]) for w in shared), e["fecha"], e))
        cands.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if cands:
            out.append({"decision": title_d, "parecidas": [{"id": f"{active}#{e['id']}", "titulo": e["titulo"]} for _, _, e in cands[:5]]})
    return out


def names_in(folder):
    """The names of a folder's files, for the package's rotation functions, which do not read the disk."""
    try:
        return [x.name for x in folder.iterdir()]
    except OSError:
        return []


# ---------- one file ----------
class Close:
    def __init__(self, root, tz, opened, no_dates, force):
        self.root, self.tz, self.opened, self.no_dates, self.force = root, tz, opened, no_dates, force
        self.today = datetime.datetime.now(tz).date().isoformat()
        self.output = {"escritos": [], "sin_match": [], "rechazados": [], "fallidos": [], "ajenos": [], "reintentos": 0}
        self.seen = set()
        # what this same close (or another call of it in this session) wrote, so it is not taken as someone else's: the state goes
        # by root and by session (the opening time), so another session on the same computer does not inherit it
        h = hashlib.sha1(f"{root.resolve()}|{opened}".encode()).hexdigest()[:16]
        self.state = pathlib.Path(tempfile.gettempdir()) / f"memoria-cerrar-{h}.json"
        try:
            self.own_files = json.loads(self.state.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.own_files = {}

    def rel(self, p):
        return p.relative_to(self.root).as_posix()

    def fmt_time(self, ns):
        return datetime.datetime.fromtimestamp(ns / 1e9, self.tz).isoformat(timespec="minutes")

    def note_foreign(self, rel, signature, during=False):
        if self.no_dates or any(a["ruta"] == rel for a in self.output["ajenos"]):
            return
        own = self.own_files.get(rel) == signature[0]
        if during or (self.opened and signature[0] / 1e9 > self.opened and not own):
            self.output["ajenos"].append({"ruta": rel, "hora": self.fmt_time(signature[0]), **({"durante": True} if during else {})})

    def change(self, p, f):
        """Reads, changes with f and writes only if the file is still the same as when it was read; if not, it repeats on the new text."""
        rel = self.rel(p)
        try:
            with FileLock(p):
                for attempt in range(ATTEMPTS):
                    t, signature, crlf = read(p)
                    if rel not in self.seen:
                        self.note_foreign(rel, signature)
                    elif attempt:
                        self.note_foreign(rel, signature, during=True)
                    self.seen.add(rel)
                    no_match = []
                    new_text, changed = f(t, no_match)
                    if not changed or new_text == t:
                        self.output["sin_match"] += no_match
                        return False
                    # a change that stays inside the header (adding or fixing `aportacion`, for example) does not move
                    # `actualizado`: the date says when what the document holds changed, not its header (writing.md, section 5)
                    if not only_header_changed(t, new_text):
                        new_text = with_header_today(new_text, self.today)
                    if len(new_text) < len(t) / 2 and rel not in self.force:
                        self.output["rechazados"].append({"ruta": rel, "motivo": f"encogería de {len(t)} a {len(new_text)} caracteres; si es a propósito, --forzar {rel}"})
                        return False
                    if unchanged(p, signature):
                        ns = write_file(p, new_text, crlf)
                        self.own_files[rel] = ns
                        self.output["sin_match"] += no_match
                        self.output["reintentos"] += attempt
                        self.output["escritos"].append(rel)
                        return True
                    time.sleep(0.05 * (attempt + 1))
            self.output["fallidos"].append({"ruta": rel, "motivo": "el archivo cambió cinco veces seguidas mientras se escribía"})
        except (OSError, UnicodeDecodeError) as ex:
            self.output["fallidos"].append({"ruta": rel, "motivo": f"{type(ex).__name__}: {ex}"})
        return False

    def rotate(self, p, name, by_year=True):
        """Archives the log before writing in it if due (writing.md, section 8): what is archived and how the
        live one ends up is said by context_core.write.plan_rotation (1.26, the same as the server); here, under the same lock as the
        writes, the archive is created without overwriting any and the live one is shrunk only if it did not change. If there already is an
        identical archive (a rotation that did not get to shrink the live one), it is not duplicated. If the live one changes in between or cannot be
        written, the archive just created is deleted and nothing is left half done."""
        rel = self.rel(p)
        try:
            # a quick look, without the lock: by the size, and if it is small, its text (which then fits in 100 KB)
            if os.stat(p).st_size <= ROTATE_BYTES:
                with open(p, "rb") as f_:
                    if not rotation_reason(f_.read().decode("utf-8-sig", errors="replace"), self.today, by_year):
                        return
            with FileLock(p):
                t, signature, crlf = read(p)
                read_archive = lambda n: (p.parent / n).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
                plan = plan_rotation(t, name, self.today, names_in(p.parent), read_archive, by_year)
                if not plan:
                    return
                if rel not in self.seen:
                    self.note_foreign(rel, signature); self.seen.add(rel)
                created = None
                if plan.archive_text is not None:
                    created = p.parent / plan.archive
                    fd = os.open(created, os.O_WRONLY | os.O_CREAT | os.O_EXCL)   # never over an archive that already exists
                    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                        f.write(plan.archive_text.replace("\n", "\r\n") if crlf else plan.archive_text)
                try:
                    if not unchanged(p, signature):
                        raise OSError("el registro cambió mientras se archivaba; se archiva en el próximo cierre")
                    self.own_files[rel] = write_file(p, plan.live, crlf)
                except OSError:
                    if created:
                        created.unlink(missing_ok=True)
                    raise
                if created:
                    self.own_files[self.rel(created)] = os.stat(created).st_mtime_ns
                    self.output["escritos"].append(self.rel(created))
                self.output["escritos"].append(rel)
                self.output.setdefault("rotados", []).append({"de": rel, "a": self.rel(p.parent / plan.archive), "motivo": ROTATION_REASONS[plan.reason],
                                                             "entradas": plan.entries, **({"ya_estaba": True} if plan.archive_text is None else {})})
        except (OSError, UnicodeDecodeError) as ex:
            self.output["fallidos"].append({"ruta": rel, "motivo": f"al archivar: {ex}"})

    def save_state(self):
        """Merges with what another call of the same session saved meanwhile, under the lock of the state itself: two
        calls at once do not erase each other's (review of 1.26.4)."""
        try:
            with FileLock(self.state):
                try:
                    current = json.loads(self.state.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    current = {}
                dec = sorted(set(current.get("#decisiones") or []) | set(self.own_files.get("#decisiones") or []))
                current.update(self.own_files)
                if dec:
                    current["#decisiones"] = dec
                self.state.write_text(json.dumps(current), encoding="utf-8")
        except OSError:
            pass


def clean_temporaries(pd, pa):
    for d in (pd, pa):
        try:
            for x in d.iterdir():
                if x.name.endswith(".cerrar-tmp") and time.time() - x.stat().st_mtime > 60:
                    x.unlink()
        except OSError:
            pass


# ---------- main ----------
def main(argv):
    if len(argv) < 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    root, active = pathlib.Path(argv[1]), argv[2].strip("/")
    options, args = {"--cuenta": None, "--abierto": None, "--listado": None}, argv[4:]
    no_dates, force, outside = "--sin-fechas" in args, set(), set()
    any_date = "--cualquier-fecha" in args
    no_rotate = "--sin-rotar" in args
    check = "--comprobar" in args
    i = 0
    while i < len(args):
        a = args[i]
        if a in options and i + 1 < len(args):
            options[a] = args[i + 1]; i += 2
        elif a == "--forzar" and i + 1 < len(args):
            force.add(args[i + 1].strip("/")); i += 2
        elif a == "--fuera-del-area" and i + 1 < len(args):
            outside.add(args[i + 1].strip("/")); i += 2
        elif a in ("--sin-fechas", "--cualquier-fecha", "--sin-rotar", "--comprobar"):
            i += 1
        else:
            print(f"I do not understand «{a}».", file=sys.stderr); return 2
    if "/" not in active or not (root / "guia.md").is_file() or not resolver(root, active).is_dir():
        print("Usage: close.py <root> <area>/<project> <cambios.json>", file=sys.stderr); return 2
    try:
        changes = json.loads(pathlib.Path(argv[3]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        print(f"Could not read cambios.json: {ex}", file=sys.stderr); return 2
    tz = time_zone(root)
    opened = None
    if options["--abierto"]:
        v = options["--abierto"].strip().replace("Z", "+00:00")
        try:
            dt = datetime.datetime.fromisoformat(v)
        except ValueError:
            print("--abierto takes the time of the line «ahora» of REGISTROS of open.py (ISO 8601)", file=sys.stderr); return 2
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=tz)
        opened = dt.timestamp()
    area, slug = active.split("/", 1)
    pd, pa = resolver(root, active), resolver(root, f"{area}/area.md")
    c = Close(root, tz, opened, no_dates, force)
    s = c.output
    # on a copy, what changed in the folder is said by its listing (P66); without it, or if it is no good, nothing is guessed
    listing = from_listing(options["--listado"]) if options["--listado"] and no_dates else None
    foreign_l, own_l = changes_from_listing(root, active, listing, opened, tz) if listing is not None and opened else ([], set())

    # --- everything is checked before writing anything ---
    # the root's minimum plugin version (1.26): with an older plugin nothing is written, not even --comprobar passes it
    try:
        _guide = (root / "guia.md").read_text(encoding="utf-8-sig")
    except OSError as ex:
        print(json.dumps({"error": f"guia.md cannot be read ({ex.strerror or ex}): nothing is written", **s}, ensure_ascii=False)); return 1
    _can, _minimum, _reason = puerta_de_escritura(ESTE_PLUGIN, _guide)
    if not _can:
        print(json.dumps({"error": _reason, "solo_lectura": True, "version_minima": _minimum, "plugin": ESTE_PLUGIN, **s}, ensure_ascii=False)); return 6
    _keys = {"sesion", "decisiones", "escribio", "publico", "proyecto", "area", "estatus_area", "otros", "mantenimiento"}
    if not isinstance(changes, dict):
        print(json.dumps({"error": "cambios.json is an object with its keys; nothing was written", **s}, ensure_ascii=False)); return 1
    if set(changes) - _keys:
        print(json.dumps({"error": "cambios.json carries keys I do not know: " + ", ".join(f"«{k}»" for k in sorted(set(changes) - _keys))
                          + " (the keys are " + ", ".join(sorted(_keys)) + "). Nothing was written", **s}, ensure_ascii=False)); return 1
    _outside = outside_project(root, active, _guide, (options["--cuenta"] or "").strip().lower()) \
        if "mantenimiento" not in changes else None
    if _outside:
        print(json.dumps({"error": _outside, "fuera_del_proyecto": True, **s}, ensure_ascii=False)); return 1
    # a project in its place and in _ARCHIVO at once (a stray folder): the opening reads one and this script would write in
    # the other; nothing is written until its responsible decides which one stays (fix 11 of the review of F13)
    _both = conflictos(root, active)
    if _both:
        _with_p = next((root / d for d in _both if (root / d / "proyecto.md").is_file()), root / _both[0])
        _reg = registro_personas(_guide) or {}
        _by = ", ".join(((_reg.get("cuenta") or {}).get(x) or {}).get("nombre") or x
                        for x in sorted(project_owners_of(root, area, _with_p, _guide))) or "su responsable"
        print(json.dumps({"error": f"{active} está en dos sitios, {' y '.join(_both)}: la apertura lee uno y el cierre "
                                   f"escribiría en el otro, así que no se escribió nada. Lo resuelve {_by}, que responde "
                                   "por él: decide cuál se queda, y el otro se junta o se renombra; después se cierra",
                          "en_dos_sitios": _both, **s}, ensure_ascii=False)); return 1
    if "mantenimiento" in changes:
        return maintenance_trail(root, active, changes, c, tz, _guide, _minimum, (options["--cuenta"] or "").strip().lower(), check, no_dates)
    bad = []
    ses = changes.get("sesion")
    if ses and not es_sesion(ses.strip().split("\n", 1)[0]):
        bad.append("«sesion» carries in its heading a label of the entries that are not sessions («(tarea)», «(tablero)», «(migracion)», «(mantenimiento)»): "
                     "the maintenance one is written by this script with «mantenimiento»; a session goes without a label")
    if ses and not re.match(r"^## \d{4}-\d{2}-\d{2}", ses.strip()):
        bad.append("«sesion» has to start with «## AAAA-MM-DD»")
    for d in changes.get("decisiones") or []:
        if not isinstance(d, str) or not re.match(r"^## \d{4}-\d{2}-\d{2} · \S", d.strip()):
            bad.append("each decision has to start with «## AAAA-MM-DD · Título»")
        elif re.search(r"^## ", d.strip().split("\n", 1)[1] if "\n" in d.strip() else "", re.M):
            bad.append("a decision carries no other «## » line in its body: the log would split it into two entries")
    _heads = [heading(d) for d in changes.get("decisiones") or [] if isinstance(d, str)]
    if len(_heads) != len(set(_heads)):
        bad.append("two decisions of the batch carry the same heading «## fecha · título»: if they are two decisions, each with its own title")
    # those already in the log come out before looking at dates (1.26.4): a decision of this session registered days ago
    # does not knock down the close because of its date. The log with its archives is read once, only if needed: there are decisions or
    # it is --comprobar
    _today = datetime.datetime.now(tz).date()
    session_state = opened is not None   # without an opening time it is not known what is this session's: nothing is marked as its own
    own_decisions = {x for x in (c.own_files.get("#decisiones") or []) if "#" in x} if session_state else set()
    _archives = []
    dec_text, dec_entries = "", []
    decisions, already_there, different = [], [], []
    if not bad and (changes.get("decisiones") or check):
        _archives = [text_of(pd / n) or None for n in archivados_de(pd, "decisiones", _today.year)]
        dec_text = with_archives(text_of(pd / "decisiones.md"), _archives)[0]
        dec_entries = entries_with_id(dec_text)
        decisions, already_there, different = already_recorded(dec_entries, changes.get("decisiones") or [], active, own_decisions)
    # each entry's date is the day's in the organization's zone: today, or yesterday if the session crossed midnight
    if not bad and not any_date:
        today = datetime.datetime.now(tz).date()
        valid = {today.isoformat(), (today - datetime.timedelta(days=1)).isoformat()}
        for what, e in [("«sesion»", ses)] + [("a decision", d) for d in decisions]:
            if not e:
                continue
            f = e.strip()[3:13]
            if f not in valid:
                bad.append(f"{what} carries the date {f} and today is {today.isoformat()} in {getattr(tz, 'key', tz)} (open.py's line TODAY): "
                             "the folder's dates go in the organization's zone, not in that of the console's or the container's clock; "
                             "if the date is on purpose, --cualquier-fecha")
    # what is new is written with the names of 1.22; old logs are not touched
    if ses and re.search(r"^(Trabajamos en|Pendiente)\s*:", ses, re.M):
        bad.append("«sesion» goes with «Tema:» and without «Pendiente:» (what follows goes in «Siguiente» of the Estatus)")
    for d in changes.get("decisiones") or []:
        if re.search(r"^Descartamos\s*:", d, re.M):
            bad.append("a decision carries «Descartado:», not «Descartamos:»")
    for what, e in (("«estatus»", (changes.get("proyecto") or {}).get("estatus")), ("«estatus_area»", changes.get("estatus_area"))):
        if e and not re.match(r"^\s*20\d\d-\d\d-\d\d\s*·\s*\*\*.+?\*\*", e.strip(), re.S):
            bad.append(f"{what} starts with «AAAA-MM-DD · **frase**», as writing.md says")
    # the replacements of «otros» on documents of this project, by their path inside it: publishing (estado: vigente) and
    # closing can go in the same call
    others_of = {}
    for o in changes.get("otros") or []:
        r_ = str((o or {}).get("ruta", "")).replace("\\", "/").strip("/")
        if r_.startswith(active + "/"):
            others_of.setdefault(r_[len(active) + 1:], []).extend(o.get("reemplazos") or [])
    wrote = document_paths(changes.get("escribio"), pd, "escribio", bad)
    published = document_paths(changes.get("publico"), pd, "publico", bad, publish=True, others_of=others_of)
    if (wrote or published) and not ses:
        bad.append("«escribio» and «publico» go in the session's entry: «sesion» is needed")
    # who wrote and who published only the script sets: a typed line is not accepted, whether or not the list comes
    if ses and re.search(r"^(Escribi[oó]|Public[oó])\s*:", ses, re.M):
        bad.append("«sesion» brings «Escribió:» or «Publicó:» typed by hand: they go only in «escribio» and «publico», and the script writes them")
    if ses and (wrote or published) and not re.search(r"^Sesi[oó]n de\s*:\s*[^\s·]", ses, re.M):
        bad.append("with «escribio» or «publico», the entry carries «Sesión de: Nombre Apellido»: without a name there is no one to attribute them to")
    others = []
    for o in changes.get("otros") or []:
        r = str(o.get("ruta", "")).replace("\\", "/").strip("/")
        parts = r.split("/")
        inside = r.startswith(area + "/")
        if not r or ".." in parts or r.startswith("/") or r in ("guia.md", "metodo.md") or parts[0] == "base" or "restringido" in parts:
            bad.append(f"«otros» cannot touch {r or '(no path)'}")
        elif not inside and r not in outside:
            s["rechazados"].append({"ruta": r, "motivo": "fuera del área del proyecto; solo con --fuera-del-area cuando una regla del área lo pide"})
        else:
            others.append((r, o))
    # «Siguientes pasos» holds ten at most (P54), and the limit never blocks (#2026-12-02): the close is written and
    # comes back with «pasos_de_mas», which the answer says in one line without asking; a mid-session decision does not look at it
    _pr = changes.get("proyecto") or {}
    if not bad and (_pr.get("estatus") or _pr.get("reemplazos")):
        _rs = [r for r in _pr.get("reemplazos") or [] if isinstance(r, dict)] if isinstance(_pr.get("reemplazos"), list) else []
        _tp = with_replacements(text_of(pd / "proyecto.md"), _rs, [], "")
        _n = tasks(_tp)
        if _n > MAX_TASKS:
            s["pasos_de_mas"] = _n
    # what is closed out of view (P68): what moves on writing, checked before writing anything
    _account = (options["--cuenta"] or "").strip().lower()
    _unmoved = []
    moves = [] if bad else plan_moves(root, active, pd, changes, others, _guide, _account, bad, listing, _unmoved)
    if _unmoved:
        s["sin_mover"] = _unmoved
    if bad:
        print(json.dumps({"error": "; ".join(bad), **s}, ensure_ascii=False)); return 1
    if already_there:
        s["ya_estaban"] = already_there
    if different:
        s["distintas"] = different
    if check:
        # before showing the entry: what would be written and what changed since the opening without being named, writing nothing
        out = {"comprobado": True, **({"entrada": with_surface(with_authorship(ses, wrote, published))} if ses else {})}
        if decisions:
            out["parecidas"] = similar(active, dec_text, decisions)
        out.update({k: s[k] for k in ("ya_estaban", "distintas", "pasos_de_mas") if s.get(k)})
        # what follows is the close's: a mid-session check (without «sesion») does not bring it (1.26.4)
        if ses:
            # what is already registered today or yesterday, and this session's of any date: the close does not send it again (1.26.4)
            out["registradas_hoy"] = of_today(active, dec_entries, {_today.isoformat(), (_today - datetime.timedelta(days=1)).isoformat()}, own_decisions)
            if opened and not no_dates:
                out["sin_nombrar"] = unnamed(pd, opened, set(wrote) | set(published))
            elif listing is not None and opened:
                out["sin_nombrar"] = unnamed_from_listing(own_l, set(wrote) | set(published))
        if foreign_l:
            out["ajenos"] = foreign_l
        print(json.dumps(out, ensure_ascii=False)); return 0
    account = (options["--cuenta"] or "").strip().lower()
    owners, collaborators = celda_cuenta(root, area) if account else (set(), set())
    can_area = not account or account in owners | collaborators
    can_area_status = not account or account in owners
    clean_temporaries(pd, pa)

    # 9. the rotation, before writing: a log over 1,500 lines or 100 KB, or from another year, is archived and
    # today's entry opens the new one (1.23: before, the session did it by hand)
    # Both logs are looked at in every close that writes in one of them: a large decisiones.md is archived even if today
    # there is no decision (review of 1.23, finding 4)
    # By year, only the log being written in: archiving by year the only decisions of an idle project in a
    # close without a decision would take them out of what is read the following year (review of 1.23, second round)
    # A mid-session call, which only brings decisions (1.26.4), does not archive sesiones.md: it does not write in it
    if not no_rotate and (ses or decisions):
        for name_, writes in (("sesiones", bool(ses)), ("decisiones", bool(decisions))):
            if name_ == "sesiones" and not ses:
                continue
            if (pd / f"{name_}.md").is_file():
                c.rotate(pd / f"{name_}.md", name_, by_year=writes)
    # other files of the area, by exact replacements. They go before the sesiones.md entry (1.24.2): when publishing and closing
    # in one call, the document's «estado: vigente» is written first, and if it could not be, the entry does not say «Publicó:»
    # of a draft (review of 1.23.0, second round)
    for r, o in others:
        p = resolver(root, r)
        if not p.is_file():
            s["fallidos"].append({"ruta": r, "motivo": "no existe"}); continue
        def f_other(t, sm, o=o, r=r):
            n = with_replacements(t, o.get("reemplazos"), sm, r)
            return n, n != t
        c.change(p, f_other)
    def _already_current(r):
        if not r.endswith(".md"):
            return True
        try:
            return header_value((pd / r).read_text(encoding="utf-8-sig").replace("\r\n", "\n"), "estado") == "vigente"
        except (OSError, UnicodeDecodeError):
            return False
    # if something of «publico» did not end up vigente, nothing else is written (neither the entry nor the deliverable's line in area.md):
    # it is said, what is in «otros» is fixed and the same call is repeated, which writes the whole entry only once (1.24.2)
    _left_draft = [x for x in published if not _already_current(x)]
    if _left_draft:
        s["no_publicado"] = _left_draft
        print(json.dumps({"error": "what is published did not end up vigente: " + ", ".join(_left_draft) + ". Neither the entry nor the rest was written; "
                          "fix the replacement of «otros» (look at «sin_match» and «rechazados») and repeat the call without the replacements of «otros» "
                          "already written (the files of «escritos»)", **s}, ensure_ascii=False))
        return 1
    # 3. decisiones.md, before the entry (1.26.4): so, after a close, sesiones.md is the more recent of the two, and a
    # decision written mid-session in a session that was never closed leaves decisiones.md newer, which is what
    # open.py warns about. From the oldest to the newest, so the last one ends up on top
    if decisions:
        # the check of what is already registered is repeated here, under the lock and on what is on disk: two calls at
        # once (two people, or two conversations) do not write the same decision twice. If this call archived the
        # log, the archives are read again
        if any(r["de"].endswith("/decisiones.md") for r in s.get("rotados") or []):
            _archives = [text_of(pd / n) or None for n in archivados_de(pd, "decisiones", _today.year)]
        done = {}
        def f_dec(t, sm):
            pend, already2, dist2 = already_recorded(entries_with_id(with_archives(t, _archives)[0]), decisions, active, own_decisions)
            done.update(ya=already2, dist=dist2, pend=pend)
            changed = False
            for d in pend:
                t, h = with_entry_on_top(t, d); changed = changed or h
            done["texto"] = t
            return t, changed
        if c.change(pd / "decisiones.md", f_dec):
            norm_ = lambda x: re.sub(r"\s+", " ", x or "").strip()
            placed = {norm_(d) for d in done.get("pend") or [] if isinstance(d, str)}
            s["registradas"] = [{"id": f"{active}#{e['id']}", "titulo": e["titulo"],
                                 **{k_: m_.group(1).strip() for k_, m_ in (("afecta", re.search(r"^Afecta a\s*:\s*(.+)$", e["texto"], re.M)),) if m_}}
                                for e in entries_with_id(with_archives(done["texto"], _archives)[0])
                                if e["id"] and norm_(e["texto"]) in placed]
            if session_state:
                c.own_files["#decisiones"] = sorted(own_decisions | {r["id"] for r in s["registradas"]})
        # what another call wrote meanwhile is reported like what was there before
        for k_, v_ in (("ya_estaban", done.get("ya")), ("distintas", done.get("dist"))):
            new_ = [x for x in v_ or [] if x["id"] not in {y["id"] for y in s.get(k_) or []}]
            if new_:
                s[k_] = (s.get(k_) or []) + new_
    # 2. sesiones.md
    if ses:
        entry = with_surface(with_authorship(ses, wrote, published))
        c.change(pd / "sesiones.md", lambda t, sm: with_entry_on_top(t, entry))
    # 4. proyecto.md: the whole Estatus (replaces «En corto» if the root was not migrated) and exact replacements in the rest
    pr = changes.get("proyecto") or {}
    status = pr.get("estatus")
    if status or pr.get("reemplazos"):
        def f_project(t, sm):
            t0 = t
            t = with_replacements(t, pr.get("reemplazos"), sm, c.rel(pd / "proyecto.md"))
            if status:
                t = with_section(t, "Estatus", status, aliases=("En corto",))
            return t, t != t0
        c.change(pd / "proyecto.md", f_project)
    # 5 and 10. area.md: the project's line (with those of its deliverables) and the area's Estatus
    area_ch = changes.get("area") or {}
    if area_ch.get("linea") and not can_area:
        s["rechazados"].append({"ruta": c.rel(pa), "motivo": f"la línea del proyecto en area.md la escribe el responsable del área o quien colabora en ella; {account} no está en su fila de la tabla de áreas de guia.md: pásasela al responsable"})
        area_ch = {}
    area_status = changes.get("estatus_area")
    if area_status and not can_area_status:
        s["rechazados"].append({"ruta": c.rel(pa), "motivo": f"el Estatus del área lo escribe solo su responsable; {account} no lo es"})
        area_status = None
    if area_ch.get("linea") or area_status:
        def f_area(t, sm):
            t0 = t
            if area_ch.get("linea"):
                existing = sublines_of(t, slug)
                lines = deliverable_lines(pd, area_ch.get("entregables"), sm, c.rel(pa), existing) if "entregables" in area_ch else list(existing.values())
                t, ok = with_project_line(t, slug, area_ch["linea"], lines)
                if not ok:
                    sm.append({"ruta": c.rel(pa), "de": "(bloque Proyectos)", "veces": 0, "motivo": "area.md no tiene bloque «## Proyectos»: la línea no se escribió"})
            if area_status:
                # the priorities of a «Prioridades ahora» that the new Estatus does not bring go into «Siguiente»; then
                # «Panorama» and «Prioridades ahora» are removed: since 1.22 the Estatus is the only status section
                status_, merged = with_next(area_status.strip() + "\n", old_priorities(t))
                if merged:
                    s["fundidas"] = s.get("fundidas", []) + merged
                t = with_section(t, "Estatus", status_, aliases=("Panorama", "Prioridades ahora"))
            return t, t != t0
        c.change(pa, f_area)
    # the invitation to register (2.0.0, P77): if an opening of this conversation showed it to this account, which is that of
    # whoever answers for the context (the opening only shows it to that one), the close records it in guia.md, under «Versión
    # mínima del plugin», with today's date in the organization's zone; only that line, and only on closing
    if ses and account and invitacion_mostrada_a(root, 12 * 3600) == account and not invitada(_guide):
        c.change(root / "guia.md", lambda t, sm: (lambda n: (n, n != t))(con_invitacion(t, c.today)))
    c.save_state()
    s["escritos"] = list(dict.fromkeys(s["escritos"]))   # one file, once, even if the rotation and the entry write it
    if opened and not no_dates and ses:   # not mid-session: what the session wrote is only named on closing (1.26.4)
        own_files = {e[len(active) + 1:] for e in s["escritos"] if e.startswith(active + "/")}
        s["sin_nombrar"] = unnamed(pd, opened, set(wrote) | set(published) | own_files)
    elif listing is not None and opened and ses:
        s["sin_nombrar"] = unnamed_from_listing(own_l, set(wrote) | set(published))
    for a in foreign_l:
        if not any(x["ruta"] == a["ruta"] for x in s["ajenos"]):
            s["ajenos"].append(a)
    if moves:
        do_moves(root, moves, s, no_dates, c)
    now = datetime.datetime.now(datetime.timezone.utc)
    s["hora"] = now.strftime("%Y-%m-%dT%H:%MZ")
    s["documento"] = f"{area}--{slug}--{now.strftime('%Y%m%d%H%M')}"
    s["escrito_en"] = datetime.datetime.now(tz).isoformat(timespec="seconds")
    # «respuesta» goes first (1.25.1): what the conversation does with this output, at the moment it reads it, with the board's
    # mark already built; until 1.25.0 that step lived at the end of close.md and one close left it undone
    print(json.dumps({"respuesta": answer(s, root, pd, area, slug, account, bool(ses), no_dates, listing is not None), **s}, ensure_ascii=False))
    return 0


# ---------- what is closed out of view (2.0.0, P68) ----------
def project_owners_of(root, area, pd, guide):
    """The accounts that answer for the project: those of its «Responsable:» line of «Quién participa», and if it has none, those
    of its area's responsible in guia.md. Archiving unfinished is only theirs (P68)."""
    try:
        tp = (pd / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        tp = ""
    who = re.search(r"^## Qui[eé]n participa\s*$(.*?)(?=^## |\Z)", tp, re.M | re.S)
    m = re.search(r"^\s*[-*]?\s*\**\s*(?:responsable|due[ñn][oa])\s*\**\s*:\s*(.+)$", who.group(1) if who else "", re.I | re.M)
    if m:
        accounts_, _ = cuentas_de_nombres(m.group(1), registro_personas(guide))
        if accounts_:
            return set(accounts_)
    return celda_cuenta(root, area)[0]


def destination_taken(root, rel_pd, dest, listing=None):
    """Whether the destination of a move already exists: in the root given and, on a copy (which rarely brings _ARCHIVO), on
    the computer, according to the listing of the project's folder (--listado) and the listings noted in the copy
    (mirror.py listado). Review of F13: looking only at the copy let the computer's `mv` nest the folder
    (`_ARCHIVO/<p>/<p>/`) or overwrite the deliverable archived before."""
    if (root / dest).exists():
        return True
    if listing and dest.startswith(rel_pd + "/"):
        inside = dest[len(rel_pd) + 1:]
        if any(n == inside or n.startswith(inside + "/") for n, _, _ in listing):
            return True
    mir = _mirror()
    if mir is not None and mir.es_copia(root):
        try:
            return mir._existe_fisica(root, dest) is True
        except Exception:
            return False
    return False


def destination_unknown(root, dest):
    """On a copy, the folder to list without recursive to know whether a project's destination exists on the
    computer, if no noted listing says it; None if it is known or it is not a copy. A project's destination falls
    outside its folder, so --listado does not cover it (fix 10 of the review of F13: without this, the close was written
    and only the recipe's `test -e` rejected the move, and the project was left closed but in view)."""
    if (root / dest).exists():
        return None
    mir = _mirror()
    if mir is None or not mir.es_copia(root):
        return None
    try:
        if mir._existe_fisica(root, dest) is not None:
            return None
    except Exception:
        return None
    return dest.rsplit("/", 1)[0]


def plan_moves(root, active, pd, changes, others, guide, account, bad, listing=None, unmoved=None):
    """The moves this call will leave, checked before writing: [(from, to, what)] in physical paths relative to
    the root, the deliverables before the project. A destination that already exists, in the copy or on the computer, is an error
    (two with the same name would keep each other's citations); archiving unfinished asks for its responsible's account
    and a decision in the call. A project is moved by whoever answers for it and a deliverable by whoever answers for its area,
    as in the maintenance (fix 8 of the review of F13): with another account, what is written is written and the move goes to
    «sin_mover», and the maintenance proposes it to its responsible. Reopening is the exception: it only brings something into view, and
    the project comes back with any account that writes in it (fix 11)."""
    out = []
    unmoved = unmoved if unmoved is not None else []
    area = active.split("/", 1)[0]
    reg = registro_personas(guide)

    def names_of(accounts_):
        ns = [((reg or {}).get("cuenta", {}).get(c) or {}).get("nombre") or c for c in sorted(accounts_)]
        return ", ".join(ns) or "su responsable"
    rel_pd = pd.relative_to(root).as_posix()
    taken = lambda d: destination_taken(root, rel_pd, d, listing)
    # a deliverable that this call leaves «reemplazado» goes to its entregables/_ARCHIVO/
    for r, o in others:
        p = resolver(root, r)
        rel = p.relative_to(root).as_posix()
        parts = rel.split("/")
        if "entregables" not in parts[:-1] or en_archivo(rel):
            continue
        a_ = "\n".join(str((x or {}).get("a", "")) for x in o.get("reemplazos") or [] if isinstance(x, dict))
        if not re.search(r"^estado:\s*reemplazado\s*$", a_, re.M):
            continue
        dest = destino_archivo(rel)
        if taken(dest):
            bad.append(f"{r} is replaced and its place in the archive, {dest}, is already taken: two with the same name would keep "
                         "each other's citations; one is renamed first (its responsible decides)")
            continue
        area_owners = celda_cuenta(root, area)[0]
        if not account or account not in area_owners:
            unmoved.append({"ruta": rel, "de_quien": names_of(area_owners)})
            continue
        out.append((rel, dest, "entregable"))
    status = (changes.get("proyecto") or {}).get("estatus")
    if not status:
        return out
    kind = tipo_de_cierre("## Estatus\n" + status.strip() + "\n")
    # archived is the project with its own _ARCHIVO in front, as in destino_archivo: one open inside an archived
    # area (_ARCHIVO/<área>/<p>) is not reopened when closing a session (fix 4 of the review of F13)
    archived = rel_pd.split("/")[-2:-1] == [ARCHIVO]
    project_owners = project_owners_of(root, area, pd, guide)
    if kind == "archived":
        if not account or account not in project_owners:
            bad.append("archiving an unfinished project is its responsible's: --cuenta with theirs is needed")
        if not [d for d in changes.get("decisiones") or [] if isinstance(d, str) and d.strip()]:
            bad.append("archiving an unfinished project goes with its responsible's decision in the same call, which says "
                         "which steps are dropped and which pass to another project")
    if kind and not archived:
        dest = destino_archivo(rel_pd)
        # with an account that will not move the project, the move goes to «sin_mover» and the destination need not be known: it is
        # not rejected for not having its listing (fix 12 of the review of F13)
        moves_it = bool(account) and account in project_owners
        lst = destination_unknown(root, dest) if moves_it else None
        if lst:
            bad.append(f"{active} is closed and it is not known whether {dest} already exists on the computer: before the call, "
                         f"device_list_dir without recursive of {lst} (if it does not exist, of {lst.rsplit('/', 1)[0]}) and "
                         "mirror.py listado; nothing was written")
        elif taken(dest):
            bad.append(f"{active} is closed and its place in the archive, {dest}, is already taken: two projects with the same name "
                         "in an area would keep each other's citations and identifiers; nothing was written")
        elif not moves_it:
            unmoved.append({"ruta": rel_pd, "de_quien": names_of(project_owners)})
        else:
            out.append((rel_pd, dest, "proyecto"))
    elif not kind and archived:
        dest = destino_vuelta(rel_pd)
        lst = destination_unknown(root, dest) if account else None
        if lst:
            bad.append(f"{active} is reopened and it is not known whether {dest} already exists on the computer: before the call, "
                         f"device_list_dir without recursive of {lst} (if it does not exist, of {lst.rsplit('/', 1)[0]}) and "
                         "mirror.py listado; nothing was written")
        elif taken(dest):
            bad.append(f"{active} is reopened and its place, {dest}, is already taken: nothing was written")
        elif not account:
            # without an account it is not known who reopens: the move is left for whoever writes in the project, as on closing
            # (review of #158)
            unmoved.append({"ruta": rel_pd, "de_quien": names_of(project_owners)})
        else:
            # reopening only brings something into view: it comes back with any account that writes in the project, because a project
            # open in _ARCHIVO is not proposed by the maintenance (fix 11 of the review of F13)
            out.append((rel_pd, dest, "proyecto"))
    return out


def do_moves(root, moves, s, no_dates, c):
    """The moves, at the end, when everything is already written in its place: if one fails, what was written stays in view and the
    maintenance finds it (never the other way round). On the copy (--sin-fechas) nothing is moved: they go in «mover», and the
    session does them on the computer after returning what was written, and in the copy with mirror.py mover. The first one raises
    the root's minimum version (Juanjo Jiménez-Alfaro, 2026-12-02)."""
    moved, pending = [], []
    for from_, a, _ in moves:
        if no_dates:
            pending.append({"de": from_, "a": a}); continue
        try:
            mover(root, from_, a)
            moved.append({"de": from_, "a": a})
        except (MovimientoRechazado, OSError) as ex:
            s["fallidos"].append({"ruta": from_, "motivo": f"no se movió a {a}: {ex}; queda a la vista, y el mantenimiento lo propone"})
    if moved:
        s["movidos"] = moved
    if pending:
        s["mover"] = pending
    # any move to an _ARCHIVO, also that of a grouped deliverable (entregables/_ARCHIVO/<grupo>/x.md)
    if (moved or pending) and any(en_archivo(a) for a in [x["a"] for x in moved + pending]):
        def f_guide(t, sm):
            n = con_minima(t, minima_para_archivo(ESTE_PLUGIN))
            return n, n != t
        c.change(root / "guia.md", f_guide)


# ---------- the maintenance trail (1.26.8) ----------
FIXES = ("cabecera", "movido", "renombrado", "cita")
MAX_FIXES = 100


def maintenance_trail(root, active, changes, c, tz, guide, minimum, account, check, no_dates):
    """A project's «## AAAA-MM-DD (mantenimiento)» entry: what the folder's maintenance moved, renamed,
    gave a header to or updated in its citations inside it (sesion, annex maintenance.md). It is not a session: it does not rotate, does not ask for
    the board's mark, carries no close box and goes with nothing else. This script writes it, never the conversation,
    in two calls per project:

        {"mantenimiento": {"nombre": "Nombre de la apertura", "arreglos": [{"ruta": "taller/a.md", "que": "cabecera"},
                           {"ruta": "entregables/b.md", "que": "movido", "de": "b.md"}]}}

    «ruta» is where the file ends up, inside the project's entregables/ or taller/; «de», only with «movido» or
    «renombrado», where it was, anywhere in the project outside restringido/; «cita» is a file in which only
    a citation was updated after a rename. «nombre» only counts if «Quién es quién» does not give the account's.

    1. With --comprobar, before fixing: returns «con_trabajo_sin_sesion», the files of the list that already changed
       after the last real close (someone's work that nobody registered, which is not fixed until it is registered), and
       saves the date of each one in this computer's state.
    2. Without --comprobar, after fixing: writes the entry with «Arregló:», «Último cierre:» (the instant of the last
       real close: sesiones.md's date if the top is a session; the «Último cierre» of the newest maintenance
       entry if there is one above the last session; if the top is a task, the start of the
       day after the last session, as the opening compares) and «Escrita:» (this instant). Each file has to
       exist and have gone through step 1 without being work without a session.

    It is rejected (code 1, nothing written) without --cuenta or with an account that does not write in the project, in a finished
    project, with other keys in the same call, without a console (--sin-fechas: the copy does not have the real dates) and
    in a root whose minimum version is older than that of this structure: an old plugin would count it as a session."""
    s = c.output
    area, slug = active.split("/", 1)
    pd = root / active
    bad = []
    other_keys = [k for k in changes if k != "mantenimiento"]
    if other_keys:
        bad.append("«mantenimiento» goes alone in its call: without " + ", ".join(f"«{k}»" for k in other_keys))
    if no_dates:
        bad.append("the maintenance trail needs the computer's console: without it the dates are the copy's "
                     "and it is not known what changed after the last close. It is fixed all the same, without an entry, and said")
    m = changes.get("mantenimiento")
    fixes = (m or {}).get("arreglos") if isinstance(m, dict) else None
    if not isinstance(fixes, list) or not fixes:
        bad.append("«mantenimiento» carries «arreglos»: a list with {\"ruta\", \"que\"} and «de» if it was moved or renamed")
        fixes = []
    if len(fixes) > MAX_FIXES:
        bad.append(f"more than {MAX_FIXES} fixes in one project: they are split into several calls")
    parts = []

    def clean(x):
        return str(x or "").replace("\\", "/").strip().strip("/")
    for a in fixes:
        if not isinstance(a, dict):
            bad.append("each fix is an object with «ruta» and «que»"); continue
        r, what, from_ = clean(a.get("ruta")), a.get("que"), clean(a.get("de"))
        if what not in FIXES:
            bad.append(f"«que» of {r or '(no path)'} is «cabecera», «movido», «renombrado» or «cita»"); continue
        if what in ("movido", "renombrado") and not from_:
            bad.append(f"{r or '(no path)'}: «{what}» carries «de», the path before"); continue
        tr = r.split("/")
        if not r or ".." in tr or tr[0] not in ("entregables", "taller") or "restringido" in tr or len(tr) < 2:
            bad.append(f"{r or '(no path)'}: «ruta» goes inside the project's entregables/ or taller/, outside restringido/ "
                         "(the rest is fixed all the same, without an entry)"); continue
        if from_ and (".." in from_.split("/") or "restringido" in from_.split("/")):
            bad.append(f"{from_}: «de» goes inside the project, outside restringido/"); continue
        if re.search(r"[,()\n]", r + from_):
            bad.append(f"{r}: a path with a comma, a parenthesis or a line break cannot be named in the entry"); continue
        parts.append((r, what, from_ if what in ("movido", "renombrado") else ""))
    if not account:
        bad.append("the maintenance trail goes with --cuenta: only whoever writes in the project writes it")
    else:
        writes, _, tp = writes_in_project(root, area, pd, guide, account)
        if not writes:
            bad.append(f"{account} is neither responsible for nor collaborates in {area} or this project: the trail is written by whoever fixes their own")
        if proyecto_terminado(tp):
            bad.append("the project is finished: it is not touched, nor is its log")
    v = tuple(int(x) for x in minimum.split(".")) if minimum else ()
    if v < tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split(".")):
        bad.append(f"the root asks for plugin {minimum or '(none)'} at least and the trail needs it to ask for {VERSION_MINIMA_ESTRUCTURA}: "
                     "with an older plugin the entry would count as a session. The context's responsible raises it (in their opening or in "
                     "their maintenance); until then the fix is made without an entry and said")
    if not (pd / "sesiones.md").is_file():
        bad.append("the project has no sesiones.md: there is no log to leave the trail in")
    if bad:
        print(json.dumps({"error": "; ".join(bad), **s}, ensure_ascii=False)); return 1
    zone = tz or datetime.timezone.utc   # without a zone database, in UTC and with its offset: every reader understands it the same way
    today = datetime.datetime.now(zone).date().isoformat()
    name = nombre_de(account, registro_personas(guide)) or re.sub(r"[\n·]", " ", str((m or {}).get("nombre") or "")).strip()[:80] or account

    def iso(ts):
        return datetime.datetime.fromtimestamp(ts, zone).isoformat(timespec="seconds")

    def entries_of(t):
        return [(x.split("\n", 1)[0][3:].strip(), x) for x in re.split(r"^(?=## )", t or "", flags=re.M) if x.startswith("## ")]

    def reference(t):
        """(text of «Último cierre», seconds or None, discounted): the last real close, as the readers read it."""
        items = entries_of(t)
        try:
            log = os.stat(pd / "sesiones.md").st_mtime
        except OSError:
            log = None
        ref, desc = rastro_mantenimiento(items, log)
        if any(es_mantenimiento(h) for h, _ in items[:next((i for i, (h, _) in enumerate(items) if es_sesion(h)), len(items))]):
            mm = next(re.search(r"^[ÚU]ltimo cierre\s*:\s*(\S+)", x, re.M | re.I) for h, x in items if es_mantenimiento(h))
            return (mm.group(1) if mm else (iso(ref) if ref else "ninguno")), ref, desc
        if not items or es_sesion(items[0][0]):
            return (iso(log) if log is not None else "ninguno"), log, desc
        # the top is a task, the board or a migration: the time of the last real close is no longer in the file's
        # date; the start of the day after the last session counts, which is how the opening compares
        last = next((x for h, x in items if es_sesion(h) and re.match(r"\d{4}-\d{2}-\d{2}", h)), None)
        if not last:
            return "ninguno", None, desc
        d = datetime.date.fromisoformat(last[3:13]) + datetime.timedelta(days=1)
        ts = datetime.datetime.combine(d, datetime.time(0), zone).timestamp()
        return iso(ts), ts, desc

    def before(r, q, d):
        return d if q in ("movido", "renombrado") else r

    current = text_of(pd / "sesiones.md")
    txt_ref, ref, desc = reference(current)
    seen = c.own_files.setdefault("#mantenimiento", {}).setdefault(active, {})
    if check:
        no_session, not_there = [], []
        for r, q, d in parts:
            x = before(r, q, d)
            try:
                mt = os.stat(pd / x).st_mtime
            except OSError:
                not_there.append(x); continue
            if not descontado(x, mt, desc) and (ref is None or mt > ref + 60):
                no_session.append(x)
            seen[clave_ruta(x)] = mt
        c.save_state()
        print(json.dumps({"comprobado": True, "con_trabajo_sin_sesion": no_session, **({"no_existen": not_there} if not_there else {}),
                          "ultimo_cierre": txt_ref, "arreglos": len(parts)}, ensure_ascii=False)); return 0
    missing, foreign, not_there = [], [], []
    for r, q, d in parts:
        if not (pd / r).is_file():
            not_there.append(r); continue
        x = before(r, q, d)
        mt = seen.get(clave_ruta(x))
        if mt is None:
            missing.append(x)
        elif not descontado(x, mt, desc) and (ref is None or mt > ref + 60):
            foreign.append(x)
    if missing or foreign or not_there:
        print(json.dumps({"error": "; ".join(y for y in (
            ("do not exist: " + ", ".join(not_there) + " (the entry names the file where it ends up)") if not_there else "",
            ("did not go through --comprobar first: " + ", ".join(missing)) if missing else "",
            ("were already someone's work without a session when checked, they are not named: " + ", ".join(foreign)) if foreign else "") if y)
            + ". The entry was not written; repeat without those or after --comprobar", **s}, ensure_ascii=False)); return 1
    lst = ", ".join(f"{r} ({'antes ' + d if d else q})" for r, q, d in parts)

    def entry(t):
        txt, _, _ = reference(t)
        return (f"## {today} (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: {lst}\n"
                f"Último cierre: {txt}\nEscrita: {iso(time.time())}\nSesión de: mantenimiento de {name} · plugin {ESTE_PLUGIN} · {_usage.surface()}")

    c.change(pd / "sesiones.md", lambda t, sm: with_entry_on_top(t, entry(t)))
    s["escritos"] = list(dict.fromkeys(s["escritos"]))
    if s["escritos"]:
        for r, q, d in parts:
            seen.pop(clave_ruta(before(r, q, d)), None)
        c.save_state()
    s["escrito_en"] = datetime.datetime.now(zone).isoformat(timespec="seconds")
    if s["escritos"]:
        print(json.dumps({"respuesta": ["Trail written: it is not a session and nothing is closed (maintenance.md, step 3)."], **s}, ensure_ascii=False))
        return 0
    print(json.dumps({"respuesta": ["The entry was not written (look at «fallidos»): say it in one line; the fix is done and its next opening will show it as work without a session."], **s}, ensure_ascii=False))
    return 1


def answer(s, root, pd, area, slug, account, closing, no_dates, with_listing=False):
    """What the conversation does with this output, in order. It is a close only if this call wrote the
    log's entry: then come the return (without a console), what is pending (sin_match, rechazados, fallidos), the board's mark
    and the close box with its row for the board. A mid-session call (only replacements) is not a close: it leaves no
    mark nor says «sesión cerrada»: a mid-session call with only replacements or with only decisions (1.26.4). The warnings
    of «ajenos» and «sin_nombrar» go in plain words in both cases, and «distintas» is a pending item that is asked. The folder's
    texts do not rule here: only the project's title is cited, for the mark."""
    def title(p, default):
        try:
            text = read(p)[0]
        except OSError:
            return default
        m = re.search(r"^#\s+(.+)$", text, re.M)
        return (m.group(1).split("·")[0].strip() if m else default) or default
    steps = []
    plain = []
    if s.get("pasos_de_mas"):
        # the limit is a writing rule of the session (decisionbits-product/plugin#2026-12-02-8): the close says it and
        # neither asks nor moves anything; it is sorted out once with the person, whenever they want
        plain.append(f"Siguientes pasos queda con {s['pasos_de_mas']} tareas y lleva diez como mucho; se ordena una vez con la persona, cuando quiera")
    for m in s.get("movidos") or []:
        if en_archivo(m["a"]):
            plain.append(f"{m['de']} pasó a {m['a']}, fuera de la vista; su ruta y sus identificadores no cambian")
        else:
            plain.append(f"{m['de']} vuelve a la vista, en {m['a']}: se reabrió; su ruta y sus identificadores no cambian")
    for m in s.get("sin_mover") or []:
        plain.append(f"{m['ruta']} queda a la vista: lo mueve {m['de_quien']}, que responde por él, y el mantenimiento se lo propone")
    if s.get("mover"):
        # on the copy (P68): first what was written is returned, in its place; then it is moved on the computer and in the copy
        steps.append("After returning what was written (with everything in «written»), move on the computer, in this order: "
                     + "; ".join(f"«{m['de']}» to «{m['a']}»" for m in s["mover"])
                     + ". Each one only if its destination does not exist on the computer: with its console, "
                     "`test -e \"<a>\"` first and, if it exists, it is not moved and that is said; if not, `mkdir -p` of the "
                     "destination folder and `mv -n \"<de>\" \"<a>\"` (never copy and delete: the limited access, the links "
                     "and the history are lost). Without a console, with the Google Drive connector: if the folder «_ARCHIVO» already "
                     "holds an item with that name, it is not moved and that is said; if not, the item is moved into «_ARCHIVO» (created "
                     "if it does not exist). If a move fails or its destination is taken, it is not retried another way: it stays in view "
                     "and that is said. Then `mirror.py mover <copia> <de> <a>` only for each one that moved.")
    for a in s.get("ajenos") or []:
        h = (a.get("hora") or "")[11:16]
        plain.append(f"alguien más escribió {a['ruta']} {'mientras cerrábamos' if a.get('durante') else 'a las ' + h}; sumé lo de hoy encima"
                     if a.get("durante") or not with_listing else f"alguien más escribió {a['ruta']} a las {h}, mientras trabajábamos")
    for r in s.get("sin_nombrar") or []:
        plain.append(f"{r} lo devolvió esta sesión y la entrada no lo nombra en «Escribió:»" if with_listing
                     else f"{r} cambió desde que abrimos y no lo escribió esta sesión")
    for d in s.get("ya_estaban") or []:
        if not d.get("esta_sesion"):   # what this same session wrote is the normal case: it is not said
            plain.append(f"la decisión «{d['titulo']}» ya estaba registrada ({d['id']}); no la escribí otra vez")
    pending = [(k, txt) for k, txt in (("distintas", "a decision with the same heading as one already registered and another text, which was not written: ask whether it is the same one (and then nothing is done), another decision (it goes with another title) or a correction (it goes with its «Reemplaza:»)"),
                                          ("sin_match", "a replacement that did not match"),
                                          ("rechazados", "what this account cannot write"), ("fallidos", "a file that could not be written")) if s.get(k)]
    if not closing:
        if no_dates and s.get("escritos"):
            # without a console what was written is only in the copy: until it is returned it is not registered (review of 1.26.4)
            steps.append("First return the files to the computer, as «Back to the folder» of close.md says: `mirror.py devolver` and device_commit_files (with the rotation, if there were «rotados»). Until all of them come out in «written» it is not written: do not say it was registered.")
        if s.get("escritos"):
            steps.append("This call does not close the session (it did not write the log's entry): say in one line what was written, with the computer:// link of each file of «escritos», and the session stays open. No board mark and no closing box.")
        else:
            steps.append("This call wrote nothing new and does not close the session: say it in half a line if needed, and the session stays open.")
        if s.get("registradas"):
            steps.append("Registered: " + ", ".join(r["id"] for r in s["registradas"]) + ": they are not sent again on closing (the close sees them in «registradas_hoy» of --comprobar, even if the conversation no longer remembers them). The next calls of this session carry the same --abierto of the opening, not «escrito_en».")
            if any(r.get("afecta") for r in s["registradas"]):
                steps.append("In the same answer, whom to tell (close.md, step 3): for each «afecta» that names a project of another area, its responsible according to guia.md. Once, now; the close does not repeat it. If the responsible is who decides, it is not said.")
        for k, txt in pending:
            steps.append(f"There is «{k}» ({txt}): resolve it as close.md says.")
        if plain:
            steps.append("Also, in one line each: " + " · ".join(f"«{x}»" for x in plain) + ".")
        return steps
    n = 1
    if no_dates:
        steps.append(f"{n}. First return the files to the computer, as «Back to the folder» of close.md says: `mirror.py devolver` and device_commit_files; if one comes back for mtime-drift, another person changed it: stage it, register it and take a new listing; with sesiones.md or decisiones.md, which only grow, repeat close.py with what touches that file (an entry already there is not repeated); with proyecto.md or area.md, never with the old status: say in one line what changed (its Estatus, its steps), rewrite the Estatus over the new text and show it before writing it. Only with all of them in «written» does what follows go on."); n += 1
    for k, txt in pending:
        steps.append(f"{n}. There is «{k}» ({txt}): resolve it as close.md says, repeating the call with only that and with the opening's --abierto (like all of the session's calls; another value would show this session's writing as someone else's). That call does not ask for the mark again (it does not carry the entry): the mark below is written once, after resolving it."); n += 1
    name = title(pd / "proyecto.md", slug)
    org = title(root / "guia.md", "<organización>")
    mark = {"op": "set", "path": f"cierres/{s['documento']}",
             "data": {"proyecto": f"{area}--{slug}", "nombre": name, "hora": s["hora"], "cuenta": account or ""}}
    steps.append(
        f"{n}. The board's mark, before answering: the person asked to close the session and telling the board is part of the close, so it is written without asking. db_write of the claude-artifacts connector (ToolSearch of mcp__claude-artifacts__db_write if it is not loaded) "
        f"on this account's board looked for at the opening, «Tablero {org}» (or «Tablero {org} completo», the name before 1.18; if it was not looked for, list_artifacts now), with ops: "
        f"{json.dumps([mark], ensure_ascii=False)} (a new document: no ifVersion). With two boards of the root, on both. Without the connector in this conversation, or without a board, nothing is written. The mark is internal: say neither that it was written nor that it failed (2.0.0, P55); the board catches up anyway with its button."); n += 1
    steps.append(
        f"{n}. The box «Decisionbits · sesión cerrada · {len(s['escritos'])} archivo{'s' if len(s['escritos']) != 1 else ''}» (one more if a copy in conflict was merged): one row per file of «escritos» with its computer:// link and what changed, "
        "and none for the board: its mark is internal."); n += 1
    if plain:
        steps.append(f"{n}. Under the box, in plain text and in one line each: " + " · ".join(f"«{x}»" for x in plain) + "."); n += 1
    steps.append(f"{n}. Also under it, only if there is something, what «What I answer at the end» of close.md says: what is left for next time in one line, whom to tell in another area because of an «Afecta a:» and what stayed in fuentes/ pending whether it is confidential. Nothing more: the long summary is already in the files.")
    return steps


if __name__ == "__main__":
    sys.exit(main(sys.argv))
