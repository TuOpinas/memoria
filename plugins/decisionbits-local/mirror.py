#!/usr/bin/env python3
"""The copy of the root in the container, to work without a console on the computer.

Without a console means that the root is connected but the computer's shell does not mount it (it happens to a Google
Drive for desktop drive on Windows, with a letter or hanging from a folder). The tools that bring and write files
(device_stage_files, device_commit_files) do reach it, so the work is done on a copy in the container: the plugin's
scripts run on the copy and what changes is returned to the computer. This script does not touch the computer: it says
what to bring, keeps count of what is going to be written and prepares what has to be returned. It keeps its state beside
the copy, in <copia>.estado.json.

Returning is the delicate part: a file of the copy may be old, half there or empty, and device_commit_files would write it
over the real one. So only what was registered when it was brought (with its date and its size on the computer) or what
was declared new is returned, and never a .md that is empty, loses its header or shrinks to less than half, except with
--forzar.

  mirror.py rutas <copia> [<area>/<proyecto>] [--listado <device_list_dir of the project's folder>]
      What to bring to open a session, in rounds: prints one path per line (relative to the root) of what is missing in the
      copy, or COMPLETE. First round: guia.md, metodo.md and base/contexto.md; second: the area.md of each area of the
      table of guia.md; third, only with a project: the decisiones.md of each project in its area's index (the only thing
      open.py reads of the others) and proyecto.md, decisiones.md and sesiones.md of the active project; fourth, the
      archived ones of this year and the previous one that the line «Archivado:» of those records names and, with
      --listado, all the archived ones of the active project that are on the computer (1.23), and in a development project
      the kit's files that its «Desarrollo» section names (1.27). What was not brought is asked
      for again, except what was noted with «falta». In the same conversation the copy is reused: opening another project
      asks only for its own, and guia.md, the area.md and the three files of the project being opened are asked for again
      if they arrived more than ten minutes ago. (The minimal opening does not go through here since 1.24.9: it brings its
      copy with what device_list_dir lists.)

  mirror.py permisos <copia>
      What to bring to review the permissions (skill session, annex permissions.md) on the copy: the proyecto.md of each
      project in the index of each area, in rounds like «rutas» (first guia.md and the area.md files if missing). What is
      not brought is noted with «falta»: permissions.py --plan says what was left unchecked.

  mirror.py falta <copia> <ruta>...
      Notes what does not exist on the computer (device_stage_files rejected the call for that file) so as not to ask for it again.

  mirror.py registrar <copia> <ruta> <mtimeMs> <bytes> [<ruta> <mtimeMs> <bytes>...]
      Before writing to a file of the copy: notes the date and the size device_stage_files gave when bringing it, and
      checks that the file has already arrived whole in the copy (same size). If not, exits with 3: wait a few seconds and
      repeat.

  mirror.py nuevo <copia> <ruta>...
      Declares a file this session creates and that does not exist on the computer (checked with device_list_dir of its folder).

  mirror.py devolver <copia> <path of the root on the computer> [--forzar <ruta>]... [--salidas <carpeta>]
      What was registered and changed and what is new and exists, ready for device_commit_files: copies each file to a new
      folder of outputs (never a path already used) and prints a JSON with «lotes» (of 50 at most, each entry with
      stagedPath, devicePath and, if it is not new, expectedMtimeMs; the new ones go first and in batches of their own, so
      that what depends on them is returned only if they arrived), «retenidos» (what does not pass the content check, with
      the reason) and «sin_registrar» (what changed in the copy without being registered: it is not returned). The outputs
      are /mnt/project-files/ if it exists and otherwise /mnt/user-data/outputs/.

  mirror.py instantanea <copia>
      Saves how the copy is, so that «devolver» warns about what changes without being registered. It is run as soon as
      the copy is complete.

  mirror.py hecho <copia> <ruta>...
      What device_commit_files wrote (its «written» list, in relative paths). It stops being registered: before writing to
      it again it has to be brought and registered again. When nothing is pending, deletes its output folders.
      Notes when and with what size each one was returned (2.0.0, P66): with that, close.py --listado does not take as
      someone else's what this session returned.

  mirror.py listado <copia> <folder relative to the root, or «.»> <device_list_dir of that folder, saved in a file>
      Notes what the folder has on the computer (2.0.0, P55). On a copy, whether a path exists is answered with this
      listing, never with what was copied: open.py, close.py and follow_up.py ask existe(), which looks at the noted
      listings, what was brought and registered, what was declared new and what was already returned. A path that no
      listing covers (or that falls in a truncated one or below its depth) is not known, and the scripts say so.

  mirror.py mover <copia> <de> <a>
      What the session has just moved on the computer (P68: a project that is closed or reopened, a deliverable that is
      replaced, what the maintenance moves), done also in the copy and in its state. It is run after moving it there.

  mirror.py carpetas <copia> <area>/<proyecto>
      Which folders to list with device_list_dir (recursive) so that existe() covers what the opening checks: the
      project's and, in a development project, that of each path of its «Desarrollo» section that falls outside it.

  mirror.py marcadores <copia> <file with one path per line>
      Creates empty, with their name, the files that are not brought but the board has to list (the deliverables that are
      not .md). It never touches one that is already there. It is run before the snapshot; since they are not registered,
      they are never returned.

  mirror.py subcopia <copia> <destino> <file with one path per line>
      Copies those paths of the copy to another folder, with their structure (the exact copy the board's generation asks for).

It never writes inside the computer's root nor asks for anything of fuentes/, taller/ or restringido/.
"""
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import time

OUTSIDE = ("fuentes", "taller", "restringido")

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
# what is closed, out of sight (2.0.0, P68): a path is looked for in its place and then in _ARCHIVO; the rule lives in context_core
from context_core.archive import physical_candidates as candidates, logical_path  # noqa: E402
from context_core.archive import area_row_archived, ARCHIVO  # noqa: E402
from context_core.compat import area_restringida  # noqa: E402
BATCH = 50


def organization_year(copy_dir):
    """Today's year in the organization's time zone («Zona horaria:» of guia.md; otherwise Mexico City), not the container's,
    which runs in UTC: on the night of 31 December it would already say the next year and bring the archived ones of
    another year (1.24.2)."""
    try:
        from zoneinfo import ZoneInfo
        import datetime
        m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})", read(pathlib.Path(copy_dir) / "guia.md") or "", re.M | re.I)
        try:
            zone = ZoneInfo(m.group(1)) if m else ZoneInfo("America/Mexico_City")
        except Exception:
            zone = ZoneInfo("America/Mexico_City")
        return datetime.datetime.now(zone).year
    except Exception:
        return time.localtime().tm_year


def read(p):
    try:
        return pathlib.Path(p).read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None


def section(text, name):
    m = re.search(r"^##\s+" + re.escape(name) + r"\s*$(.*?)(?=^##\s|\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def without_header(text):
    if text and text.startswith("---"):
        parts = text.split("\n---", 1)
        if len(parts) == 2:
            return parts[1]
    return text or ""


def areas_of(guide):
    """The slugs of the areas table of guia.md, as open.py and the board read it: the first column, without quotes or slash."""
    slugs, head = [], False
    for l in section(guide, "Áreas").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        if not head:
            head = True
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        s = c[0].strip("`").rstrip("/").strip() if c else ""
        if s and "/" not in s and s not in (".", ".."):
            slugs.append(s)
    return slugs


def projects_of(area_text):
    return [m.group(1) for m in re.finditer(r"^- `([^`/]+)/?`", section(without_header(area_text), "Proyectos"), re.M)]


def area_rows(guide):
    """{slug: (archived, restricted)} of the areas table of guia.md: whether its row says «Archivada el …» and whether it is
    restricted, with the context_core rules open.py and the board use."""
    out, head = {}, None
    for l in section(guide, "Áreas").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if head is None:
            head = c
            continue
        s = c[0].strip("`").rstrip("/").strip() if c else ""
        if s:
            try:
                r = area_restringida(c, head)
            except Exception:
                r = False
            out[s] = (area_row_archived(c[1] if len(c) > 1 else ""), bool(r))
    return out


def declared_restricted(area_text):
    """The projects that their area's index declares restricted (`- `slug/` — restringido: …`), like open.py."""
    return {m.group(1) for m in re.finditer(r"^- `([^`/]+)/?`\s*[—–:-]?\s*[\W_]*restringid[oa]\b",
                                            section(without_header(area_text), "Proyectos"), re.M | re.I)}


def clean(r):
    r = r.strip().replace("\\", "/").strip("/")
    if not r or any(p in ("", ".", "..") for p in r.split("/")):
        raise SystemExit(f"Invalid path: «{r}» (it goes relative to the root, without «..»).")
    return r


def state_path(copy_dir):
    return pathlib.Path(str(copy_dir).rstrip("/") + ".estado.json")


def estado(copy_dir):
    p = state_path(copy_dir)
    e = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    for k, v in (("faltan", []), ("registrados", {}), ("nuevos", []), ("pendientes", {}), ("salidas", []), ("listados", {}), ("devueltos", [])):
        e.setdefault(k, v)
    return e


def save(copy_dir, e):
    p = state_path(copy_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(e, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


def digest(p):
    return hashlib.sha1(pathlib.Path(p).read_bytes()).hexdigest()


FRESH = 10 * 60   # seconds: what belongs to the project being opened, brought longer ago, is brought again


def archived_in_listing(path):
    """The archived records (`sesiones-AAAA*.md`, `decisiones-AAAA*.md`) of the first level of the project's folder, of
    any year, by the result of device_list_dir saved in a file. Empty if it cannot be read."""
    try:
        d = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return []
    ents = (d.get("entries") if isinstance(d, dict) else d) or []
    return sorted(str(e.get("name")) for e in ents if isinstance(e, dict) and e.get("type") == "file"
                  and re.match(r"^(sesiones|decisiones)-20\d\d(?:-\d+)?\.md$", str(e.get("name") or "")))



KIT_KEYS = ("configuracion de plataforma", "configuracion de repositorios", "diseno", "plan", "seguimiento", "prototipos")


def kit_paths(project_text):
    """The paths of the «## Desarrollo» section of a proyecto.md (1.27), those that do not say «por crear». Reads like
    context_core/development.py, which is the true reading and the one open.py uses (tests/session/test_mirror.py
    compares them): heading and keys without accents or capitals, not counting what goes in a code block, the first time
    each key appears and the target of a link; otherwise open.py would take as nonexistent what was not brought."""
    import unicodedata
    key = lambda t: re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", "".join(
        c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn").replace("\u00a0", " ").lower())).strip()
    inside, fenced, seen, out = False, False, set(), []
    text = project_text.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ")
    for l in unicodedata.normalize("NFC", text).split("\n"):
        if re.match(r"^\s*(```|~~~)", l):
            fenced = not fenced
        if fenced:
            continue
        if l.startswith("## "):
            if inside:
                break
            inside = key(l[3:]) == "desarrollo"
            continue
        if re.match(r"^<!--.*-->$", l.strip()):
            continue
        mm = re.match(r"^[-*]?\s*\**\s*([^:*]+?)\s*\**\s*:\s*\**\s*(.*)$", l.strip()) if inside else None
        if not mm or key(mm.group(1)) not in KIT_KEYS or key(mm.group(1)) in seen:
            continue
        seen.add(key(mm.group(1)))
        r = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", lambda x: x.group(2) or x.group(1), mm.group(2).strip())
        r = r.replace("`", "").replace("**", "").strip()
        for r in (re.split(r"\s+·\s+", r) if key(mm.group(1)) == "prototipos" else [r]):   # several, and links (2.0.0)
            r = r.strip().lstrip("/")
            if r and key(r) != "por crear" and ".." not in r.split("/") and not r.startswith("~") \
                    and not re.match(r"^[a-z][a-z0-9+.-]*://", r, re.I):
                out.append(r)
    return out


def paths_to_bring(copy_dir, active, listing=None):
    copy_dir = pathlib.Path(copy_dir)
    missing = set(estado(copy_dir)["faltan"])
    # in the same conversation the copy is reused: only what is not there is asked for. What says how the project being
    # opened stands (guia.md, its area.md and its three files) is asked for again if it was brought more than ten minutes
    # ago: the date of a file of the copy is when it arrived
    fresh = {"guia.md"} | ({f"{active.split('/')[0]}/area.md"} | {f"{active}/{n}" for n in ("proyecto.md", "decisiones.md", "sesiones.md")} if active else set())
    stale = lambda r: r in fresh and (copy_dir / r).is_file() and time.time() - (copy_dir / r).stat().st_mtime > FRESH
    absent = lambda r: not (copy_dir / r).is_file() and r not in missing
    mark_missing = lambda r: (absent(r) or stale(r)) and r not in missing
    rows, declared = {}, {}
    active_area = active.split("/")[0] if active else None

    def F(r):
        """Its place or _ARCHIVO (P68). If its place is already missing, the next possible place in the next round (review of
        F13), except in what the opening does not read."""
        p = logical_path(r).split("/")
        archived, restricted = rows.get(p[0], (False, False))
        search_on = not (restricted and p[0] != active_area) and not (len(p) > 2 and p[1] in declared.get(p[0], set()))
        return physical(copy_dir, r, missing, search_on=search_on, area_archived=archived)
    round_ = [r for r in ("guia.md", "metodo.md", "base/contexto.md") if absent(r)]
    if not round_:
        guide = read(copy_dir / "guia.md")
        if guide is None:
            print("No guia.md in the copy: it is not the root, or the account does not read it.", file=sys.stderr)
            return 1
        areas = areas_of(guide)
        rows.update(area_rows(guide))
        for a in areas:
            declared[a] = declared_restricted(read(copy_dir / F(f"{a}/area.md")) or "")
        round_ = [F(f"{a}/area.md") for a in areas if absent(F(f"{a}/area.md"))]
        if not round_:
            round_ = sorted(r for r in fresh if stale(r) and not r.endswith(("proyecto.md", "decisiones.md", "sesiones.md")))
            # without a project, open.py reads only up to the area.md files; with a project, of the others it reads only
            # decisiones.md (the sweep of «Afecta a»), and of the active one its three files
            if active:
                for a in areas:
                    round_ += [F(f"{a}/{p}/decisiones.md") for p in projects_of(read(copy_dir / F(f"{a}/area.md")))]
                round_ += [F(f"{active}/{n}") for n in ("proyecto.md", "decisiones.md", "sesiones.md")]
            round_ = [r for r in dict.fromkeys(round_) if mark_missing(r) and not set(r.split("/")[:-1]) & set(OUTSIDE)]
            # fourth round, when the records are already there: their archived ones of this year and the previous one, which
            # open.py reads with the live one (1.23). The line «Archivado:» of the live record names them; those that do not
            # exist are noted with «falta»
            if active and not round_:
                year = organization_year(copy_dir)
                live = [F(f"{a}/{p}/decisiones.md") for a in areas for p in projects_of(read(copy_dir / F(f"{a}/area.md")))] + [F(f"{active}/sesiones.md"), F(f"{active}/decisiones.md")]
                for r in dict.fromkeys(live):
                    m = re.search(r"^Archivado:(.*)$", read(copy_dir / r) or "", re.M)
                    name = r.rsplit("/", 1)[1][:-3]
                    for n in re.findall(r"\b(" + name + r"-(20\d\d)(?:-\d+)?\.md)", m.group(1) if m else ""):
                        if int(n[1]) >= year - 1:
                            round_.append(r.rsplit("/", 1)[0] + "/" + n[0])
                # with the listing of the project's folder (device_list_dir), all its archived ones, of any year: also those
                # made by hand or on another computer, which «Archivado:» does not name, so that the rotation does not choose
                # a name that already exists (review of 1.23, second round)
                if listing:
                    _act_folder = F(f"{active}/proyecto.md").rsplit("/", 1)[0]
                    round_ += [f"{_act_folder}/{n}" for n in archived_in_listing(listing)]
                # in a development project (1.27), the kit's files its «Desarrollo» section names, which may live outside
                # the project: open.py checks that they exist to warn about the missing one
                # of the project itself, also its taller/ and fuentes/, which open.py checks; of others, neither those nor restringido/
                round_ += [F(r) for r in kit_paths(read(copy_dir / F(f"{active}/proyecto.md")) or "")
                          if not (set(r.split("/")[:-1]) & ({"restringido"} if r.startswith(active + "/") else set(OUTSIDE)))]
                round_ = [r for r in dict.fromkeys(round_) if absent(r)]
    print("\n".join(round_) if round_ else "COMPLETE")
    return 0


def permissions_to_bring(copy_dir):
    """What permissions.py needs besides the opening: the proyecto.md of each project in the index of each area."""
    copy_dir = pathlib.Path(copy_dir)
    missing = set(estado(copy_dir)["faltan"])
    absent = lambda r: not (copy_dir / r).is_file() and r not in missing
    round_ = [r for r in ("guia.md",) if absent(r)]
    if not round_:
        guide = read(copy_dir / "guia.md")
        if guide is None:
            print("No guia.md in the copy: it is not the root, or the account does not read it.", file=sys.stderr)
            return 1
        areas = areas_of(guide)
        F = lambda r: physical(copy_dir, r, missing, search_on=False)   # its place or _ARCHIVO (P68), what a listing already knows
        round_ = [F(f"{a}/area.md") for a in areas if absent(F(f"{a}/area.md"))]
        if not round_:
            for a in areas:
                round_ += [F(f"{a}/{p}/proyecto.md") for p in projects_of(read(copy_dir / F(f"{a}/area.md"))) if absent(F(f"{a}/{p}/proyecto.md"))]
    print("\n".join(round_) if round_ else "COMPLETE")
    return 0


def es_copia(root):
    """Whether the root is a copy made by mirror.py: it has its state beside it."""
    return state_path(root).is_file()


def note_listing(copy_dir, folder, file):
    """Notes the device_list_dir of a folder (relative to the root; «.» for the root) in the copy's state."""
    folder = "" if folder.strip() in (".", "", "/") else clean(folder)
    try:
        d = json.loads(pathlib.Path(file).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        print(f"The listing {file} cannot be read: {ex}", file=sys.stderr)
        return 2
    if isinstance(d, dict) and d.get("skeleton"):
        print("That listing has names only (the folder is not connected): it does not say which files there are.", file=sys.stderr)
        return 2
    ents = [x for x in ((d.get("entries") if isinstance(d, dict) else d) or []) if isinstance(x, dict) and x.get("name")]
    pre = folder + "/" if folder else ""
    name = lambda x: pre + str(x["name"]).replace("\\", "/").strip("/")
    e = estado(copy_dir)
    e["listados"][folder] = {
        "archivos": sorted(name(x) for x in ents if x.get("type") != "dir"),
        "dirs": sorted(name(x) for x in ents if x.get("type") == "dir"),
        "capados": sorted(name(x) for x in ents if x.get("type") == "dir" and (x.get("depthCapped") or x.get("protected"))),
        "recursivo": any("/" in str(x["name"]).replace("\\", "/") or x.get("depth") for x in ents),
        "completo": not (isinstance(d, dict) and d.get("truncated")),
        "cuando": time.time(),
    }
    save(copy_dir, e)
    print(f"{folder or '.'}: {len(e['listados'][folder]['archivos'])} files")
    return 0


def existe(copy_dir, rel):
    """True or False according to the computer, without looking at the copy: what was brought and registered, what was
    declared new or already returned, and the noted listings. None if none covers it: then it is not known. Since 2.0.0
    (P68) the path is logical: it exists if it is in its place or in _ARCHIVO (a closed project, an archived area, a
    replaced deliverable)."""
    vs = [_existe_fisica(copy_dir, c) for c in candidates(rel)]
    if True in vs:
        return True
    # a listing that covers one of the places and does not have it says so: what no listing covers is not known
    return False if False in vs else None


def physical(copy_dir, rel, missing=(), search_on=True, area_archived=False):
    """Where to ask the computer for a logical path (P68): the one already in the copy, the one a noted listing gives as
    existing or, if none knows, its place. What is in _ARCHIVO is found by the listing of its folder (that of the
    project being opened, or `<area>/_ARCHIVO` when needed): trying every possible place blindly would ask for rounds of
    paths that do not exist. But when the computer has already said it is missing in its place («faltan»), the next
    place in _ARCHIVO is asked for in the next round, one per round, until one arrives or all are missing (review of F13:
    a closed project or an archived area that no listing covers was taken as lost, and its decisions stopped warning
    whoever they name in «Afecta a»). With search_on=False it is not looked for beyond its place (what the opening does
    not read: a project declared restricted, a restricted area that is not the one of the project being opened); the
    root's _ARCHIVO only with area_archived, and then it first (fix 10) and last the `<area>/_ARCHIVO/…` inside the area,
    which is still the place of a closed project while the area has not moved, because its move may belong to another
    account (fix 12)."""
    copy_dir = pathlib.Path(copy_dir)
    cs = candidates(rel)
    for c in cs:
        if (copy_dir / c).is_file():
            return c
    for c in cs:
        if _existe_fisica(copy_dir, c):
            return c
    missing = set(missing)
    if cs[0] not in missing or not search_on:
        return cs[0]
    in_root_archive = [c for c in cs[1:] if c.split("/", 1)[0] == ARCHIVO]
    in_area = [c for c in cs[1:] if c not in in_root_archive]
    # only the possible places: with the area archived (its row in guia.md says so), first those of the root's _ARCHIVO
    # and last those inside the area (fix 12 of F13's review: the area may still be in its place with its closed
    # projects in <area>/_ARCHIVO/); otherwise only those inside the area (fix 10: one round less)
    for c in (in_root_archive + in_area) if area_archived else in_area:
        if c in missing:
            continue
        # a place a noted listing gives as nonexistent is not asked for
        if _existe_fisica(copy_dir, c) is False:
            continue
        return c
    return cs[0]


def _existe_fisica(copy_dir, rel):
    """existe() of a path as it is, without looking for it in _ARCHIVO."""
    try:
        rel = clean(rel)
    except SystemExit:
        return False
    e = estado(copy_dir)
    if rel in e["registrados"] or rel in e["nuevos"] or rel in e["devueltos"]:
        return True
    covering = [(c, l) for c, l in e["listados"].items() if not c or rel.startswith(c + "/")]
    if not covering:
        return None
    c, l = max(covering, key=lambda x: len(x[0]))
    if rel in l["archivos"] or rel in l["dirs"]:
        return True
    rest = rel[len(c) + 1:] if c else rel
    if not l["completo"] or any(rel.startswith(x + "/") for x in l["capados"]):
        return None
    if not l["recursivo"] and "/" in rest:
        # a listing without recursive only tells the first level: if the folder above is there, what is inside is not known
        return None if (c + "/" if c else "") + rest.split("/")[0] in l["dirs"] else False
    return False


def folders(copy_dir, active):
    """The folders to list so that existe() covers what open.py checks of the project."""
    active = clean(active)
    # the project's folder where it is: in its place or, closed, in <area>/_ARCHIVO/ (P68)
    pf = physical(copy_dir, f"{active}/proyecto.md", set(estado(copy_dir)["faltan"]), search_on=False)
    out = [pf.rsplit("/", 1)[0]]
    for r in kit_paths(read(pathlib.Path(copy_dir) / pf) or ""):
        d = r.rsplit("/", 1)[0] if "/" in r else ""
        if d and d != active and not d.startswith(active + "/") and d not in out:
            out.append(d)
    print("\n".join(out))
    return 0


def move_in_copy(copy_dir, old, a):
    """The same that was moved on the computer, in the copy and in its state (P68): the folder or the file is renamed, and
    what is registered, new, returned or missing under the old path passes to the new one. It never overwrites a destination that already
    exists."""
    copy_dir = pathlib.Path(copy_dir)
    old, a = clean(old), clean(a)
    src, dst = copy_dir / old, copy_dir / a
    if dst.exists():
        print(f"{a} already exists in the copy: it is not moved.", file=sys.stderr)
        return 1
    if src.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.rename(src, dst)
    moved = lambda r: a + r[len(old):] if r == old or r.startswith(old + "/") else r
    e = estado(copy_dir)
    for k in ("registrados", "pendientes"):
        if isinstance(e.get(k), dict):
            e[k] = {moved(r): v for r, v in e[k].items()}
    for k in ("nuevos", "devueltos", "faltan"):
        if isinstance(e.get(k), list):
            e[k] = [moved(r) if isinstance(r, str) else r for r in e[k]]
    save(copy_dir, e)
    print(f"{old} -> {a}")
    return 0


def mark_missing(copy_dir, rs):
    e = estado(copy_dir)
    e["faltan"] = sorted(set(e["faltan"]) | {clean(r) for r in rs})
    save(copy_dir, e)
    return 0


def register(copy_dir, args):
    if not args or len(args) % 3:
        print("registrar takes triples: <ruta> <mtimeMs> <bytes>", file=sys.stderr)
        return 2
    copy_dir, e, bad = pathlib.Path(copy_dir), estado(copy_dir), []
    for i in range(0, len(args), 3):
        r, mt, by = clean(args[i]), int(float(args[i + 1])), int(args[i + 2])
        p = copy_dir / r
        if not p.is_file() or p.stat().st_size != by:
            bad.append(f"{r} (in the copy: {p.stat().st_size if p.is_file() else 'missing'} bytes; on the computer: {by})")
            continue
        e["registrados"][r] = {"mtimeMs": mt, "bytes": by, "huella": digest(p),
                               "cabecera": p.read_bytes().lstrip(b"\xef\xbb\xbf").startswith(b"---")}
        if r in e["nuevos"]:
            e["nuevos"].remove(r)
    save(copy_dir, e)
    if bad:
        print("It has not arrived whole in the copy yet: wait a few seconds and register again " + "; ".join(bad), file=sys.stderr)
        return 3
    print(f"{len(args) // 3} registered")
    return 0


def declare_new(copy_dir, rs):
    e = estado(copy_dir)
    for r in map(clean, rs):
        if r in e["registrados"]:
            print(f"{r} already exists on the computer (it was staged and registered): it is not new.", file=sys.stderr)
            return 2
        if r not in e["nuevos"]:
            e["nuevos"].append(r)
    save(copy_dir, e)
    return 0


def hold_reason(before_bytes, path, had_header):
    t = path.read_bytes()
    if path.suffix.lower() != ".md":
        return None
    if not t.strip():
        return "is empty"
    if had_header and not t.lstrip(b"\xef\xbb\xbf").startswith(b"---"):
        return "lost its header"
    if before_bytes and len(t) < before_bytes / 2:
        return f"shrinks from {before_bytes} to {len(t)} bytes"
    return None


def give_back(copy_dir, device_root, force, outputs):
    copy_dir, e = pathlib.Path(copy_dir), estado(copy_dir)
    if outputs is None:
        outputs = "/mnt/project-files" if os.path.isdir("/mnt/project-files") else "/mnt/user-data/outputs"
    dest = pathlib.Path(outputs) / f"espejo-{time.strftime('%Y%m%d%H%M%S')}-{os.getpid()}"
    sep = "\\" if "\\" in device_root and "/" not in device_root else "/"
    base = device_root.rstrip("/\\")
    entries, held = [], []
    for r in sorted(e["nuevos"]):
        p = copy_dir / r
        if not p.is_file():
            continue
        reason = None if r in force else hold_reason(0, p, False)
        if reason:
            held.append({"rel": r, "motivo": reason})
            continue
        entries.append((r, None))
    n_new = len(entries)
    for r, reg in sorted(e["registrados"].items()):
        p = copy_dir / r
        if not p.is_file() or digest(p) == reg["huella"]:
            continue
        reason = None if r in force else hold_reason(reg["bytes"], p, reg.get("cabecera", False))
        if reason:
            held.append({"rel": r, "motivo": reason})
            continue
        entries.append((r, reg["mtimeMs"]))
    # what changed in the copy since the snapshot without being registered or declared new: it is not returned, it is warned about
    known = set(e["registrados"]) | set(e["nuevos"])
    unregistered = []
    if e.get("instantanea"):
        for d, ds, fs in os.walk(copy_dir):
            for f in fs:
                r = (pathlib.Path(d) / f).relative_to(copy_dir).as_posix()
                if f.endswith(".cerrar-tmp"):   # a temporary file of close.py left half done: never returned
                    continue
                if r not in known and e["instantanea"].get(r) != digest(pathlib.Path(d) / f):
                    unregistered.append(r)
    batches, batch = [], []
    for i, (r, mt) in enumerate(entries):
        if i == n_new and batch and n_new < len(entries):   # the new ones go alone in their batch(es), first
            batches.append(batch); batch = []
        dst = dest / r
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(copy_dir / r, dst)
        x = {"stagedPath": str(dst), "devicePath": base + sep + sep.join(r.split("/")), "rel": r}
        if mt is not None:
            x["expectedMtimeMs"] = mt
        e["pendientes"][r] = str(dst)
        batch.append(x)
        if len(batch) == BATCH:
            batches.append(batch); batch = []
    if batch:
        batches.append(batch)
    if entries:
        e["salidas"] = sorted(set(e["salidas"]) | {str(dest)})
    save(copy_dir, e)
    print(json.dumps({"lotes": batches, "retenidos": held, "sin_registrar": sorted(unregistered)}, ensure_ascii=False, indent=1))
    return 0


def snapshot(copy_dir):
    quiet_snapshot(pathlib.Path(copy_dir))
    print(f"{len(estado(copy_dir)['instantanea'])} files")
    return 0


def done(copy_dir, rs):
    e = estado(copy_dir)
    for r in map(clean, rs):
        e["registrados"].pop(r, None)
        e["pendientes"].pop(r, None)
        p = pathlib.Path(copy_dir) / r
        if e.get("instantanea") is not None and p.is_file():
            e["instantanea"][r] = digest(p)
        if r in e["nuevos"]:
            e["nuevos"].remove(r)
        if r not in e["devueltos"]:
            e["devueltos"].append(r)   # it is already on the computer: existe() takes it as existing
        # when and with what size this session returned it (P66): close.py --listado tells it this way from what another
        # person changed in the folder, by what the session wrote and not by guessing from the time
        if p.is_file():
            e.setdefault("devueltos_en", {})[r] = {"cuando": time.time(), "bytes": p.stat().st_size}
    if not e["pendientes"]:
        for s in e["salidas"]:
            shutil.rmtree(s, ignore_errors=True)
        e["salidas"] = []
    save(copy_dir, e)
    print(f"pending: {len(e['pendientes'])}")
    return 0


def placeholders(copy_dir, list_file):
    """Empty files with the name of those that are not brought (the deliverables that are not .md), so that the board lists
    them. It never touches one already in the copy. They are not returned: they are not registered."""
    copy_dir, n = pathlib.Path(copy_dir), 0
    for r in pathlib.Path(list_file).read_text(encoding="utf-8").split("\n"):
        if not r.strip():
            continue
        p = copy_dir / clean(r)
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.touch(); n += 1
    print(f"{n} markers")
    return 0


def subcopy(copy_dir, dest, list_file):
    copy_dir, dest = pathlib.Path(copy_dir), pathlib.Path(dest)
    for r in pathlib.Path(list_file).read_text(encoding="utf-8").split("\n"):
        if not r.strip():
            continue
        r = clean(r)
        (dest / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(copy_dir / r, dest / r)
    return 0


def quiet_snapshot(copy_dir):
    e = estado(copy_dir)
    e["instantanea"] = {(pathlib.Path(d) / f).relative_to(copy_dir).as_posix(): digest(pathlib.Path(d) / f)
                        for d, ds, fs in os.walk(copy_dir) for f in fs}
    save(copy_dir, e)


def main(argv):
    if len(argv) < 3:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    command, copy_dir, rest = argv[1], argv[2], argv[3:]
    if command == "rutas":
        listing = None
        if "--listado" in rest:
            i = rest.index("--listado"); listing = rest[i + 1] if i + 1 < len(rest) else None; del rest[i:i + 2]
        return paths_to_bring(copy_dir, rest[0].strip("/") if rest else None, listing)
    if command == "permisos":
        return permissions_to_bring(copy_dir)
    if command == "falta":
        return mark_missing(copy_dir, rest)
    if command == "registrar":
        return register(copy_dir, rest)
    if command == "nuevo":
        return declare_new(copy_dir, rest)
    if command == "instantanea":
        return snapshot(copy_dir)
    if command == "hecho":
        return done(copy_dir, rest)
    if command == "listado" and len(rest) == 2:
        return note_listing(copy_dir, rest[0], rest[1])
    if command == "mover" and len(rest) == 2:
        return move_in_copy(copy_dir, rest[0], rest[1])
    if command == "carpetas" and len(rest) == 1:
        return folders(copy_dir, rest[0].strip("/"))
    if command == "marcadores" and len(rest) == 1:
        return placeholders(copy_dir, rest[0])
    if command == "subcopia" and len(rest) == 2:
        return subcopy(copy_dir, rest[0], rest[1])
    if command == "devolver" and rest:
        root, force, outputs, i = rest[0], set(), None, 1
        while i < len(rest):
            if rest[i] == "--forzar" and i + 1 < len(rest):
                force.add(clean(rest[i + 1])); i += 2
            elif rest[i] == "--salidas" and i + 1 < len(rest):
                outputs = rest[i + 1]; i += 2
            else:
                print(f"I do not understand «{rest[i]}».", file=sys.stderr)
                return 2
        return give_back(copy_dir, root, force, outputs)
    print(__doc__.strip(), file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
