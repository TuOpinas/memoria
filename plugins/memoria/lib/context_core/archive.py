"""What is no longer in force, out of view: the reserved folder `_ARCHIVO` (2.0.0, P68; decisionbits-product/method#2026-12-02-7).

A closed project moves to `<area>/_ARCHIVO/<proyecto>/`, an archived area to `_ARCHIVO/<area>/` at the root, and a
replaced deliverable to `<area>/<proyecto>/entregables/_ARCHIVO/` (with its grouping folder, if it had one). The folder
counts in no path and no identifier: `area/proyecto`, the decisions' identifiers, «Afecta a» and `basado_en` stay as
written, and every reader looks for a path in its place first and then in `_ARCHIVO`. Reopening is moving the folder back.

Two halves. The pure one (`logical_path`, `physical_candidates`, `archive_destination`, `closure_kind`) takes and gives
relative paths in POSIX form and never touches a disk. The other (`resolve`, `conflicts`, `project_dirs`, `move`) takes a
root as a path on the local disk; the server reads through `load.py`, which looks in the same places.
Names compare with `path_key` (NFC, case-insensitive), because Drive and the disks of Mac and Windows do not tell case.
The Spanish names at the end are what the scripts use, as `compat` does.
"""
from __future__ import annotations

import os
import pathlib
import re
import unicodedata
from typing import Callable, Iterable, Optional

from .language import ES, Pack
from .minimum import minimum_plugin_version, version_tuple, seccion_minima

__all__ = ["logical_path", "physical_candidates", "is_archived_path", "archive_destination", "restore_destination",
           "closure_kind", "area_row_archived", "area_status_archived", "resolve", "conflicts", "project_dirs", "move",
           "MoveRefused",
           "ARCHIVO", "ruta_logica", "candidatas", "en_archivo", "destino_archivo", "destino_vuelta", "tipo_de_cierre",
           "fila_archivada", "estatus_archivada", "resolver", "conflictos", "carpetas_de_proyectos", "mover",
           "MovimientoRechazado", "ARCHIVE_SINCE", "minimum_for_archive", "with_minimum_at_least", "ARCHIVO_DESDE",
           "minima_para_archivo", "con_minima"]

ARCHIVO = ES.archive


def _key(s: str) -> str:
    return unicodedata.normalize("NFC", s or "").casefold()


def _parts(rel: str) -> list:
    return [p for p in (rel or "").replace("\\", "/").split("/") if p not in ("", ".")]


def _is_archive(seg: str, lang: Pack = ES) -> bool:
    return _key(seg) == _key(lang.archive)


# ── pure ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def logical_path(rel: str, lang: Pack = ES) -> str:
    """The path as the method names it: without any `_ARCHIVO` segment. «ventas/_ARCHIVO/feria/x.md» → «ventas/feria/x.md»."""
    return "/".join(p for p in _parts(rel) if not _is_archive(p, lang))


def is_archived_path(rel: str, lang: Pack = ES) -> bool:
    """Whether a physical path goes through an `_ARCHIVO` folder."""
    return any(_is_archive(p, lang) for p in _parts(rel))


def physical_candidates(rel: str, lang: Pack = ES) -> list:
    """Where a logical path can be, in the order a reader tries them: in its place first, then with `_ARCHIVO` before
    the project (a closed project), inside `entregables/` (a replaced deliverable), before the area (an archived area),
    and their combinations. A path that already names `_ARCHIVO` is read as its logical path. «base/…», «guia.md» and
    other first-level files have only their place."""
    p = _parts(logical_path(rel, lang))
    if not p or p[0] in (lang.base,) or p[0].startswith(".") or (len(p) == 1 and "." in p[0]):
        return ["/".join(p)]
    A = lang.archive
    if len(p) == 1:                  # an area: in its place, or archived at the root
        return [p[0], f"{A}/{p[0]}"]
    area_opts = [[p[0]], [A, p[0]]]
    # a file of the area itself (area.md, or anything with an extension at that level) has no project to archive
    file_of_area = len(p) == 2 and (p[1] == lang.area_file or "." in p[1])
    proj_opts = [[p[1]]] if file_of_area else [[p[1]], [A, p[1]]]
    rest = p[2:]
    rest_opts = [rest]
    if len(rest) >= 2 and _key(rest[0]) == _key(lang.deliverables):
        rest_opts.append([rest[0], A] + rest[1:])
    out = []
    # the order: fewest `_ARCHIVO` first; among equals, the project, then the deliverable, then the area
    combos = []
    for ai, a in enumerate(area_opts):
        for pi, pr in enumerate(proj_opts):
            for ri, r in enumerate(rest_opts):
                combos.append(((ai + pi + ri), (pi, ri, ai), a + pr + r))
    for _, _, c in sorted(combos, key=lambda x: (x[0], [-v for v in x[1]])):
        s = "/".join(c)
        if s not in out:
            out.append(s)
    return out


def archive_destination(rel: str, lang: Pack = ES) -> str:
    """Where a project, an area or a deliverable goes when it leaves view: «ventas/feria» → «ventas/_ARCHIVO/feria»,
    «eventos» → «_ARCHIVO/eventos», «ventas/campana/entregables/x.md» → «ventas/campana/entregables/_ARCHIVO/x.md».
    The input is the physical path where it is now (a project inside an archived area keeps that area's `_ARCHIVO`)."""
    p = _parts(rel)
    A = lang.archive
    if not p:
        raise ValueError("an empty path has no archive")
    # a deliverable: the segment after the last «entregables»
    idx = [i for i, s in enumerate(p) if _key(s) == _key(lang.deliverables)]
    if idx and idx[-1] < len(p) - 1:
        i = idx[-1]
        if _is_archive(p[i + 1], lang):
            raise ValueError(f"{rel} is already in its archive")
        return "/".join(p[:i + 1] + [A] + p[i + 1:])
    logical = [s for s in p if not _is_archive(s, lang)]
    if len(logical) == 1:            # an area
        if len(p) > 1:
            raise ValueError(f"{rel} is already in its archive")
        return "/".join([A] + p)
    if len(logical) == 2:            # a project: `_ARCHIVO` right before its folder
        if _is_archive(p[-2], lang):
            raise ValueError(f"{rel} is already in its archive")
        return "/".join(p[:-1] + [A, p[-1]])
    raise ValueError(f"{rel} is not an area, a project or a deliverable")


def restore_destination(rel: str, lang: Pack = ES) -> str:
    """Where an archived folder goes back when it is reopened: the `_ARCHIVO` right before its last segment leaves."""
    p = _parts(rel)
    if len(p) < 2 or not _is_archive(p[-2], lang):
        raise ValueError(f"{rel} is not in an archive")
    return "/".join(p[:-2] + [p[-1]])


def _status_block(body: str, lang: Pack = ES) -> str:
    for name in (lang.status,) + tuple(lang.status_legacy_project):
        m = re.search(r"^##\s+" + re.escape(name) + r"\s*$(.*?)(?=^## |\Z)", body or "", re.M | re.S)
        if m:
            return m.group(1)
    return ""


def closure_kind(body: str, lang: Pack = ES) -> Optional[str]:
    """How a project's Estatus says it ended: "finished" («Proyecto terminado el AAAA-MM-DD»), "archived" («Proyecto
    archivado sin terminar el AAAA-MM-DD», 2.0.0, P68) or None, open. Both are closed for every reader."""
    st = _status_block(body, lang)
    if lang.archived_marker and re.search(re.escape(lang.archived_marker) + r"\s*20\d\d-\d\d-\d\d", st):
        return "archived"
    if re.search(re.escape(lang.finished_marker) + r"\s*20\d\d-\d\d-\d\d", st):
        return "finished"
    return None


def area_row_archived(what: str, lang: Pack = ES) -> bool:
    """Whether the «Qué es» cell of an area's row in guia.md says it is archived («Archivada el AAAA-MM-DD.»): the one
    authority on an archived area, since guia.md is what everyone reads (area.md can be restricted)."""
    return bool(re.match(r"^[\s*_`«\"]*" + re.escape(lang.area_archived_row) + r"\s*20\d\d-\d\d-\d\d", what or "", re.I))


def area_status_archived(area_md: str, lang: Pack = ES) -> bool:
    """Whether an area.md's Estatus starts «Área archivada el AAAA-MM-DD»: the mirror of the guia.md row."""
    m = re.search(r"^##\s+" + re.escape(lang.status) + r"\s*$(.*?)(?=^## |\Z)", area_md or "", re.M | re.S)
    return bool(m and re.search(re.escape(lang.area_archived_status) + r"\s*20\d\d-\d\d-\d\d", m.group(1)))


# ── on a disk (or what `exists` says) ────────────────────────────────────────────────────────────────────────────

def resolve(root, rel: str, lang: Pack = ES) -> pathlib.Path:
    """The physical path of a logical path: the first candidate that exists; if none does, its place (so a writer that
    creates it creates it there). With a path that already names `_ARCHIVO`, the same. When more than one candidate
    exists (a stray folder beside the archived one), this still gives the first, and `conflicts` says both: the opening,
    the maintenance and verificar.sh report it (fix 5 of F13's review)."""
    root = pathlib.Path(root)
    cands = physical_candidates(rel, lang)
    for c in cands:
        if os.path.exists(root / c):
            return root / c
    return root / cands[0]


def conflicts(root, rel: str, lang: Pack = ES) -> list:
    """The candidates of a logical path that exist, when there is more than one, as relative POSIX paths in the order a
    reader tries them; [] when one or none does. A stray `ventas/feria/` beside `ventas/_ARCHIVO/feria/` would make one
    project read from two places: whoever finds it says it, with both paths, and its responsible decides which stays."""
    root = pathlib.Path(root)
    found = [c for c in physical_candidates(rel, lang) if os.path.exists(root / c)]
    return found if len(found) > 1 else []


def _subdirs(d: pathlib.Path) -> list:
    try:
        return sorted(x for x in d.iterdir() if x.is_dir() and not x.name.startswith("."))
    except OSError:
        return []


def project_dirs(area_dir, lang: Pack = ES) -> list:
    """(slug, folder, archived) of each folder of an area that can be a project, those in its `_ARCHIVO/` last."""
    area_dir = pathlib.Path(area_dir)
    out = []
    for d in _subdirs(area_dir):
        if _is_archive(d.name, lang):
            continue
        out.append((d.name, d, False))
    for d in _subdirs(area_dir / lang.archive):
        out.append((d.name, d, True))
    return out


class MoveRefused(Exception):
    """A move that would lose something: the destination exists, or the source does not."""


def move(root, src: str, dst: str) -> None:
    """Moves a folder or a file inside the root by renaming it, never by copying and deleting: in Drive, a rename keeps
    the item, its links, its history and its access (the check of 2 December 2026), a copy keeps none of them. Refuses
    a destination that exists (a name taken twice would capture the other's citations) and a source that does not."""
    root = pathlib.Path(root)
    a, b = root / src, root / dst
    if not os.path.lexists(a):
        raise MoveRefused(f"no está {src}")
    if os.path.lexists(b):
        raise MoveRefused(f"ya existe {dst}: dos con el mismo nombre se quedarían con las citas del otro")
    b.parent.mkdir(parents=True, exist_ok=True)
    os.rename(a, b)


# The version that brings `_ARCHIVO`: the first move raises the root's minimum plugin version to it, because an older
# plugin does not look there (decided by Juanjo Jiménez-Alfaro on 2 December 2026). Never above the plugin that runs:
# on the version's branch, before release.sh raises its number, the root does not become read-only for the plugin itself
ARCHIVE_SINCE = "2.0.0"


def minimum_for_archive(this_plugin: str) -> str:
    v = [x for x in (version_tuple(ARCHIVE_SINCE), version_tuple(this_plugin)) if x]
    return ".".join(map(str, min(v)))


def with_minimum_at_least(guia: str, version: str) -> str:
    """guia.md with «Versión mínima del plugin» at `version` or above: the section is added at the end when there is none
    and its version raised when it is lower; a higher one, or an unreadable one (which already closes writing), stays."""
    declared, current = minimum_plugin_version(guia)
    target = version_tuple(version)
    if declared and (current is None or current >= target):
        return guia
    if declared:
        old = ".".join(map(str, current))
        m = re.search(r"^#{1,6}[^\n]*m[ií]nima[^\n]*plugin[^\n]*$\n+(.*?)(?=^#{1,6} |\Z)", guia, re.M | re.S | re.I)
        if m:
            body = m.group(1)
            new = re.sub(r"(?<![\d.])" + re.escape(old) + r"(?:\.0)?(?![\d])", version, body, count=1)
            if new == body and old.endswith(".0"):
                new = re.sub(r"(?<![\d.])" + re.escape(old[:-2]) + r"(?![\d.])", version, body, count=1)
            if new != body:
                return guia[:m.start(1)] + new + guia[m.end(1):]
        return guia
    return guia.rstrip("\n") + "\n\n" + seccion_minima(version)


# ── the same with the scripts' names ─────────────────────────────────────────────────────────────────────────────

ruta_logica = logical_path
candidatas = physical_candidates
en_archivo = is_archived_path
destino_archivo = archive_destination
destino_vuelta = restore_destination
tipo_de_cierre = closure_kind
fila_archivada = area_row_archived
estatus_archivada = area_status_archived
resolver = resolve
conflictos = conflicts
carpetas_de_proyectos = project_dirs
mover = move
MovimientoRechazado = MoveRefused
ARCHIVO_DESDE = ARCHIVE_SINCE
minima_para_archivo = minimum_for_archive
con_minima = with_minimum_at_least
