#!/usr/bin/env python3
# Not part of the plugin since 2.0.0 (P53): every root is up to date. It stays here only to build the tests' roots
# from the invented root of tests/board/root, which keeps the forms before 1.22.
"""Migrates a root of the method to the 1.22 structure, in what the account writes (skill session).

Usage: migrate_structure.py <root> --cuenta <e-mail> [--plan] [--plugin X.Y.Z] [--nombre "Name Surname"] [--sin-consola]
                           [--personas [--nombres "e-mail=Name Surname,e-mail=?"] [--listado <file>]]

With --personas (1.26) it also moves the people to «Quién es quién» (section «the people», below in the code, and
migracion.md, «Las personas»): the context owner, guia.md with every area they read; each owner, their area.md files,
when guia.md already has the register. Nobody loses writing: if somebody would lose it, guia.md is not migrated and
«personas.no_se_migra» says what and where; an account without a known name goes in «personas.faltan_nombres» and it is
repeated with --nombres («correo=?» leaves it «? · correo»). «personas.atrasados» says who closed a session in 60 days
with an older plugin. A migrated guia.md carries the «Versión mínima del plugin» section with the structure's (today
1.26.8), and if guia.md already had the register without it, it is added. Without a console, --listado is the file with
the paths of every proyecto.md of the root (from device_list_dir): without all of them in the copy, guia.md is not
migrated. Like close.py, below the root's minimum version it writes nothing and exits with 6.

The opening offers it when open.py says «STRUCTURE: OLD»; with the person's yes it runs once, without --plan. With --plan
it writes nothing and says what it would do. It touches the areas the account is owner of (guia.md's Cuenta cell, before
«colabora:»); if it is the context owner's, also guia.md and every other area with a folder, restricted ones included
(since 1.22.1: they administer the folder and own it on Drive, and so a root is not left half-done by an owner who does
not open a session), with the log entry of those projects saying by whom. What does not migrate (an area without a
folder) goes to «pendientes» with its reason. Any other account leaves the others' areas for their owner, and a mixed
root works because scripts and skills read both names during 1.22.
Without a console (the folder is not mounted on the computer) it runs in the container on the copy «mirror.py migracion»
builds, with --sin-consola (the log entry carries the mark), and what changes is returned with mirror.py; the file
renames are done afterwards by the Drive connector (skill session, migracion.md).

What it renames (contract, writing.md, sections 2, 3, 4 and 5), without losing anything:
  guia.md       in the first table of «## Áreas», the «Dueño» column becomes «Responsable» and «Acceso» is added
                («Restringida» or «Abierta», from what «Quién la lee» says). The «Quién la lee» cell is left as it is,
                also if it starts with «Restringida:», so that a 1.21 plugin still sees the area restricted while 1.22
                lasts; the 1.22 readers already clean it. «enlaces.md» becomes «inventario.md».
  area.md       «Panorama» and «Prioridades ahora» are joined into «Estatus» (the Panorama's date and first sentence in
                bold, the rest after, the priorities under «Siguiente» and one line per active project with the sentence
                of its Estatus); if there already was an «Estatus» beside it, the most recent by date stays, the missing
                priorities are added to «Siguiente» and the other block goes to taller/estatus-anterior.md; «Dueño:»
                becomes «Responsable:» in «Quién participa»; a current deliverable's line is taken from its aportacion if
                it has one; the sections go in 1.22's order (Estatus, Qué es, Proyectos, Quién participa).
  proyecto.md   «En corto» becomes «Estatus»; with an «Estatus» already beside it, the most recent stays and the other
                goes to the workshop; without «En corto», the Estatus is born with the date of `actualizado` and the first
                sentence of «Estado actual» in bold; a closed project carries in its Estatus «Proyecto terminado el …» and
                how it ended. «Terminado significa» is added to «Objetivo»; Alcance's «Sí:» and «No:» become «Entra:» and
                «No entra:»; «Dueño:» becomes «Responsable:» and «Consumen esto:» goes, in «Quién participa»; «Estado
                actual» goes whole to taller/estado-anterior.md (in a closed project it stays summarized in the Estatus
                and no file is created); the sections go in 1.22's order (Estatus, Objetivo, Alcance, Siguientes pasos,
                Quién participa).
  headers       «afirma:» becomes «aportacion:» in entregables/ and taller/, and in basado_en «fuentes/enlaces.md»
                becomes «fuentes/inventario.md»; `actualizado` does not move, because the content does not change.
  files         fuentes/enlaces.md and restringido/enlaces.md become inventario.md (if one already exists, it is not
                overwritten: it is said).
  sesiones.md   an entry «## AAAA-MM-DD (migracion)» on top in each migrated project, of one sentence.

How it writes: first the new workshop files and, only if each one was written, their proyecto.md; the log entry only if
its proyecto.md was written, and area.md at the end, only if every proyecto.md of the area was written (the opening
takes an area as migrated by its area.md: a failure leaves the question standing, and repeating the script completes
it); each file is reread and transformed again at the moment of writing it, under a per-file lock, like close.py, so as
not to overwrite a close that arrives in between. It does not touch decisiones.md, the already written entries of
sesiones.md, base/ or what is inside fuentes/ and restringido/ except their inventory. The date is the day's in guia.md's
time zone. Repeating it does nothing. It prints a compact JSON with, first, what must be looked at: «conflictos» (an
inventario.md or an estado-anterior.md that already existed), «fallidos», «entradas» (the sesiones.md where it left its
entry, or would leave it with --plan), «resumen» (how many files per kind of change), «areas», «ajenas» (those of other
owners the context owner migrates), «guia», «pendientes» (the areas of other accounts it does not migrate, with their
reason), «nuevos» (the workshop files it creates), «renombrados» and, at the end, «archivos» (path: changes).
"""
import datetime, hashlib, json, os, pathlib, re, sys, tempfile, time

THIS_PLUGIN = "1.32.5"   # the plugin version of this script: release.sh sets it, and the root's minimum version is compared with it (1.26)
IN_USE_MIN = 120   # someone else's project touched less than this ago is left: it may be in a session on another computer

# --- the old structure's markers: the same function is in open.py; probar_migrar.py checks that they match ---
def old_markers(text, kind):
    """Which markers of the 1.21 structure an area.md («area») or a proyecto.md («proyecto») has: the old sections, and
    «Dueño:» or «Consumen esto:» only inside «Quién participa», which is where the migration renames them."""
    secs = set(re.findall(r"^## (.+?)\s*$", text or "", re.M))
    old_ones = {"area": ("Panorama", "Prioridades ahora"), "proyecto": ("En corto", "Estado actual", "Terminado significa")}[kind]
    out = [x for x in old_ones if x in secs]
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", text or "", re.M | re.S)
    q = m.group(1) if m else ""
    if re.search(r"^\s*[-*]?\s*\**\s*Due[ñn][oa]\s*\**\s*:", q, re.M):
        out.append("Dueño")
    if kind == "proyecto" and re.search(r"^\s*[-*]?\s*\**\s*Consumen esto\s*\**\s*:", q, re.M):
        out.append("Consumen esto")
    return out
OLD_FILES = ("fuentes/enlaces.md", "restringido/enlaces.md")

# --- who writes: «Quién es quién» and guia.md's areas table, and a project's «Colabora:» line ---
# Since step 0 of the hosted version it lives in a single place, the context_core package (the repository's
# packages/context-core), which packages/context-core/inline.py puts here, already in the repository and checked with
# --check, so that the script still runs downloaded loose: the same copy in the eight scripts that use it. With it also
# come the restricted rule (the «Quién la lee» cell and the whole row of the areas table, a single one for the session,
# the board, the permissions and the migration since 1.25.3), guia.md's first paragraph and the records with their
# archives; only what this script uses is imported. context_core/compat.py returns the same as the 1.25.1 copies
# (packages/context-core/tests/test_compat.py and test_access.py).
# --- context_core: generated by packages/context-core/inline.py from packages/context-core/context_core; do not edit by hand ---
def _context_core():
    import sys as _s, types as _t
    _fp = {
    'language': '9e900919e12e7a17d2eef48ac8da0f72ea4a20ed11a31f1268ea2dfcfaecad64',
    'records': '074bd7a0994a2cdf904cfa82827c7f26b226caff14317513a01d1a2af6a34def',
    'rules': '11b5a591b02632ccf7f2fd2df551f16305ee58245e86f15e847f357e241ade45',
    'compat': '2d7b357ba25bef9e78c5ab08b995b5bbe0f86c6a504bbb84bf1739e16c4a8dab',
    'minimum': '6f201e7a41557d8fa840f17df7d3d239dbd1c9b926b179488ac6cce399246630',
    }
    _pkg, _todo = _s.modules.get("context_core"), list(_fp)
    if _pkg is not None:
        # already loaded (another script's region, or the installed package): only if it is this same code
        import hashlib as _h, importlib as _i
        _todo = []
        for _n in _fp:
            _m = _s.modules.get("context_core." + _n)
            if _m is None and getattr(_pkg, "__path__", None):
                _m = _i.import_module("context_core." + _n)
            if _m is None:
                _todo.append(_n); continue
            _got = getattr(_m, "__fingerprint__", None)
            if _got is None and getattr(_m, "__file__", None):
                with open(_m.__file__, encoding="utf-8") as _f:
                    _got = _h.sha256(_f.read().encode("utf-8")).hexdigest()
            if _got != _fp[_n]:
                raise ImportError("context_core." + _n + " is already loaded in this process from another version of the package"
                                  " than the one inlined in " + str(globals().get("__file__") or _s.argv[0]) + ": run each in its own process")
        if not _todo:
            return
    else:
        _pkg = _t.ModuleType("context_core"); _pkg.__path__ = []; _s.modules["context_core"] = _pkg
    _src = {
    'language': (
        '"""Language packs: how one language spells the method in the files.\n'
        '\n'
        'The record model has no language; a pack says how a root in that language names its reserved folders and files, its\n'
        'sections, the fields of its registers and the keys of its headers. A root has one language, chosen when it is set up and\n'
        "by default its owner's (decision of 2026-11-05: reserved names follow the root's language and existing roots keep their\n"
        'Spanish names). Spanish is the first and only complete pack; English comes with the language packs after area types.\n'
        '\n'
        'The words that decide what is restricted are here (review of 1.25.2, finding 9): the column names of the area table, the\n'
        'words of \xabAcceso\xbb and \xabQui\xe9n la lee\xbb, and the word that marks a project line, so a root in another language with its\n'
        'restricted area reads restricted. Not here yet, and still spelled inside `rules.py`: the fields of \xabQui\xe9n es qui\xe9n\xbb and\n'
        'the markers of the first paragraph of guia.md.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'from dataclasses import dataclass, field\n'
        'from typing import Optional\n'
        '\n'
        '__all__ = ["Pack", "ES", "PACKS", "pack"]\n'
        '\n'
        '\n'
        '@dataclass(frozen=True)\n'
        'class Pack:\n'
        '    code: str\n'
        '    # reserved folders and files\n'
        '    guide: str\n'
        '    method: str\n'
        '    area_file: str\n'
        '    project_file: str\n'
        '    decisions_file: str\n'
        '    sessions_file: str\n'
        '    base: str\n'
        '    premises_file: str\n'
        '    deliverables: str\n'
        '    workshop: str\n'
        '    sources: str\n'
        '    restricted: str\n'
        '    # sections, as their \xab## \xbb heading\n'
        '    status: str\n'
        '    status_legacy_project: tuple\n'
        '    status_legacy_area: tuple\n'
        '    priorities_legacy: str\n'
        '    steps: str\n'
        '    who: str\n'
        '    objective: str\n'
        '    done_means: str\n'
        '    scope: str\n'
        '    what: str\n'
        '    projects: str\n'
        '    areas: str\n'
        '    # the lines of \xabQui\xe9n participa\xbb and of guia.md\n'
        '    responsible_labels: tuple\n'
        '    consumers_label: str\n'
        '    context_owner_label: str\n'
        '    administrator_label: str\n'
        '    # what decides restricted (rules.area_is_restricted, rules.is_restricted_cell, rules.starts_restricted), as regular\n'
        '    # expressions matched case-insensitively. Area table columns: lowercase header text without \xab*_`\xbb, as written\n'
        '    area_columns: dict            # responsible, account, readers, access, what -> tuple of header names\n'
        '    people_columns: dict          # responsible, account, collaborates -> tuple of header names, as heading_key() leaves them\n'
        '    restricted_lead: str          # the word at the start of \xabAcceso\xbb or \xabQui\xe9n la lee\xbb that makes the area restricted\n'
        '    open_lead: str                # the word at the start of \xabAcceso\xbb that makes it open\n'
        '    restricted_inline: str        # the same word on its own elsewhere in \xabQui\xe9n la lee\xbb (\xabDirecci\xf3n (restringida)\xbb)\n'
        '    restricted_stem: str          # what a negation must precede to cancel restricted_inline\n'
        '    restricted_negations: tuple   # \xabnunca restringida\xbb, \xabantes restringida\xbb\n'
        "    restricted_line: str          # the word at the start of a project's index line (after its name) that makes it restricted\n"
        '    # Estatus bullets, as heading_key() leaves them\n'
        '    status_fields: dict = field(default_factory=dict)\n'
        '    finished_marker: str = ""\n'
        '    # decisiones.md: (lowercase prefix, record field)\n'
        '    decision_fields: tuple = ()\n'
        '    pending_confirmation: str = ""\n'
        '    challenge_title: str = ""\n'
        '    # sesiones.md\n'
        '    session_wrote: tuple = ()\n'
        '    session_published: tuple = ()\n'
        '    session_topic: tuple = ()\n'
        '    session_progress: tuple = ()\n'
        '    session_pending: tuple = ()\n'
        '    session_by: tuple = ()\n'
        '    # header keys\n'
        '    key_state: str = ""\n'
        '    key_updated: str = ""\n'
        '    key_based_on: str = ""\n'
        '    key_replaced_by: str = ""\n'
        '    key_contribution: tuple = ()\n'
        '    # how a writer spells what it writes (context_core.write): one canonical form per field, where reading accepts several\n'
        '    write_session: dict = field(default_factory=dict)     # topic, progress, wrote, published, by\n'
        '    write_decision: dict = field(default_factory=dict)    # decided_by, raised_by, why, discarded, challenges, responds_to, replaces, affects\n'
        '    write_status: dict = field(default_factory=dict)      # completed, next, to_decide, concern\n'
        '    writers: dict = field(default_factory=dict)           # plugin, server: the word before the version in \xabSesi\xf3n de\xbb\n'
        '    # guia.md: the section that declares the oldest plugin that may write in the root (1.26)\n'
        '    minimum_plugin: str = ""\n'
        '    # sesiones.md entries that are not sessions: \xab## AAAA-MM-DD (tarea)\xbb and the like. They tell what happened, and no\n'
        '    # reader counts them as a session (writing.md, section 8). The last one is the maintenance trace (1.26.8), whose\n'
        '    # entry names what it fixed, the instant of the last real close and its own\n'
        '    non_session_tags: tuple = ()\n'
        '    maintenance_tag: str = ""\n'
        '    session_fixed: tuple = ()\n'
        '    session_last_close: tuple = ()                       # \xab\xdaltimo cierre:\xbb, the instant of the last real close\n'
        '    session_written: tuple = ()                          # \xabEscrita:\xbb, the instant the maintenance entry was written\n'
        '\n'
        '\n'
        'ES = Pack(\n'
        '    code="es",\n'
        '    guide="guia.md", method="metodo.md", area_file="area.md", project_file="proyecto.md",\n'
        '    decisions_file="decisiones.md", sessions_file="sesiones.md", base="base", premises_file="premisas.md",\n'
        '    deliverables="entregables", workshop="taller", sources="fuentes", restricted="restringido",\n'
        '    status="Estatus", status_legacy_project=("Estado actual", "En corto"), status_legacy_area=("Panorama",),\n'
        '    priorities_legacy="Prioridades ahora", steps="Siguientes pasos", who="Qui\xe9n participa", objective="Objetivo",\n'
        '    done_means="Terminado significa", scope="Alcance", what="Qu\xe9 es", projects="Proyectos", areas="\xc1reas",\n'
        '    responsible_labels=("responsable", "due\xf1o", "dueno", "due\xf1a"), consumers_label="consumen esto",\n'
        '    context_owner_label="Contexto com\xfan", administrator_label=r"Administra la carpeta(?: compartida)?(?: y pone o quita los accesos)?",\n'
        '    area_columns={"responsible": ("responsable", "due\xf1o", "dueno"), "account": ("cuenta", "colabora"),\n'
        '                  "readers": ("qui\xe9n la lee", "quien la lee"), "access": ("acceso",), "what": ("qu\xe9 es", "que es")},\n'
        '    people_columns={"responsible": ("responsable", "dueno", "duena"), "account": ("cuenta", "cuentas"),\n'
        '                    "collaborates": ("colabora", "colaboran", "colaboradores", "colaboradoras")},\n'
        '    restricted_lead=r"restringid[oa]s?", open_lead=r"abiert[oa]s?", restricted_inline=r"restringidas?",\n'
        '    restricted_stem="restringid", restricted_negations=("nada", "no", "nunca", "sin", "antes"),\n'
        '    restricted_line=r"restringid[oa]",\n'
        '    status_fields={"se completo": "completed", "siguiente": "next", "falta decidir": "to_decide", "preocupa": "concern"},\n'
        '    finished_marker="Proyecto terminado el",\n'
        '    decision_fields=(("decidi\xf3:", "decided_by"), ("decidio:", "decided_by"), ("por qu\xe9:", "why"), ("por que:", "why"),\n'
        '                     ("descartamos:", "discarded"), ("descartado:", "discarded"), ("afecta a:", "affects"),\n'
        '                     ("plante\xf3:", "raised_by"), ("planteo:", "raised_by"), ("cuestiona a:", "challenges"),\n'
        '                     ("responde a:", "responds_to"), ("reemplaza:", "replaces"), ("reemplaza a:", "replaces")),\n'
        '    pending_confirmation=r"\\(pendiente de confirma(r|ci\xf3n)\\)", challenge_title="cuestionamiento",\n'
        '    session_wrote=("escribi\xf3", "escribio"), session_published=("public\xf3", "publico"),\n'
        '    session_topic=("trabajamos en:", "tema:"), session_progress=("avances:",), session_pending=("pendiente:",),\n'
        '    session_by=("sesi\xf3n de:", "sesion de:"),\n'
        '    key_state="estado", key_updated="actualizado", key_based_on="basado_en", key_replaced_by="reemplazado_por",\n'
        '    key_contribution=("aportacion", "afirma"),\n'
        '    write_session={"topic": "Tema", "progress": "Avances", "wrote": "Escribi\xf3", "published": "Public\xf3", "by": "Sesi\xf3n de",\n'
        '                   "fixed": "Arregl\xf3", "last_close": "\xdaltimo cierre", "written": "Escrita"},\n'
        '    write_decision={"decided_by": "Decidi\xf3", "raised_by": "Plante\xf3", "why": "Por qu\xe9", "discarded": "Descartado",\n'
        '                    "challenges": "Cuestiona a", "responds_to": "Responde a", "replaces": "Reemplaza", "affects": "Afecta a"},\n'
        '    write_status={"completed": "Se complet\xf3", "next": "Siguiente", "to_decide": "Falta decidir", "concern": "Preocupa"},\n'
        '    writers={"plugin": "plugin", "server": "servidor"},\n'
        '    minimum_plugin="Versi\xf3n m\xednima del plugin",\n'
        '    non_session_tags=("tarea", "tablero", "migracion", "mantenimiento"), maintenance_tag="mantenimiento",\n'
        '    session_fixed=("arregl\xf3:", "arreglo:"), session_last_close=("\xfaltimo cierre:", "ultimo cierre:"), session_written=("escrita:",),\n'
        ')\n'
        '\n'
        'PACKS = {"es": ES}\n'
        '\n'
        '\n'
        'def pack(code: Optional[str]) -> Pack:\n'
        '    """The pack for a language code; Spanish when no code is given. A code with no pack is an error, not Spanish:\n'
        '    reading an English root with Spanish names would find nothing and look empty."""\n'
        '    c = (code or "es").lower()\n'
        '    if c not in PACKS:\n'
        '        raise ValueError(f"no language pack for {code!r} (have: {\', \'.join(sorted(PACKS))})")\n'
        '    return PACKS[c]\n'
    ),
    'records': (
        '"""The record model: what a Memoria root is made of, as types.\n'
        '\n'
        'Written down from what `build_view.py`, `open.py` and `close.py` read today (hosted-stack.md, \xabTwo constraints to\n'
        'design in step 0\xbb). Every field says which file and which key or section it comes from, so a caller never needs the\n'
        'file to know what a record means. A record is what the method knows, not how a file spells it: the legacy spellings\n'
        '(1.21 \xabDue\xf1o\xbb, \xabEstado actual\xbb, \xabPrioridades ahora\xbb; 1.22 \xabCuenta\xbb column) land in the same fields as the current ones.\n'
        '\n'
        'Nothing here reads or writes: `parse` builds records from text and `load` from a root.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'from dataclasses import dataclass, field\n'
        'from typing import Optional\n'
        '\n'
        '__all__ = [\n'
        '    "Person", "PeopleRegistry", "AreaRow", "Premise", "Status", "DecisionRef", "Decision", "SessionEntry", "Step",\n'
        '    "Deliverable", "WorkshopFile", "IndexEntry", "Project", "Area", "Root",\n'
        ']\n'
        '\n'
        '\n'
        '# \u2500\u2500 people \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '@dataclass\n'
        'class Person:\n'
        '    """One line of \xabQui\xe9n es qui\xe9n\xbb in guia.md (1.25): \xab- Name \xb7 account \xb7 field \xb7 field\xbb."""\n'
        '    name: str                                   # "?" for an account that has no name yet\n'
        '    accounts: set[str] = field(default_factory=set)        # Claude accounts (a bare email, or \xabcuentas: a@, b@\xbb)\n'
        '    drive_accounts: set[str] = field(default_factory=set)  # \xaben Drive: x@\xbb\n'
        '    no_account: bool = False                    # \xabsin cuenta\xbb\n'
        '    unconfirmed: bool = False                   # \xabsin confirmar\xbb\n'
        '    aliases: list[str] = field(default_factory=list)       # \xabtambi\xe9n: Other Spelling\xbb\n'
        '    organization: str = ""                      # \xabde: Organization\xbb\n'
        '    left_on: str = ""                           # \xabbaja AAAA-MM-DD\xbb ("s\xed" when the date is missing); a person who left does not write\n'
        '    shared_with: str = ""                       # \xabcompartida con: Name\xbb\n'
        '    registered_by: str = ""                     # \xabregistra: Name\xbb\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class PeopleRegistry:\n'
        '    """\xabQui\xe9n es qui\xe9n\xbb. A name or an account on two lines belongs to nobody: it is dropped from the lookups."""\n'
        '    declared: bool = False                      # the section exists (roots before 1.25 have accounts in the area table)\n'
        '    people: list[Person] = field(default_factory=list)\n'
        '    by_name: dict[str, Person] = field(default_factory=dict)     # key: parse.name_key(name)\n'
        '    by_account: dict[str, Person] = field(default_factory=dict)  # key: lowercased email\n'
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class AreaRow:\n'
        '    """One row of the \xab\xc1reas\xbb table of guia.md: who answers for the area and who reads it."""\n'
        '    slug: str                                   # folder name, without the slash\n'
        '    what: str                                   # \xabQu\xe9 es\xbb\n'
        '    responsible: str                            # \xabResponsable\xbb (1.22+) or \xabDue\xf1o\xbb (1.21), as written\n'
        '    responsible_accounts: set[str] = field(default_factory=set)   # 1.21/1.22: the email before \xabcolabora:\xbb; 1.25: from the registry\n'
        '    collaborators: list[str] = field(default_factory=list)        # 1.25 \xabColabora\xbb names; earlier, emails after \xabcolabora:\xbb\n'
        '    collaborator_accounts: set[str] = field(default_factory=set)\n'
        '    readers: str = ""                           # \xabQui\xe9n la lee\xbb, as written\n'
        '    access: str = ""                            # \xabAcceso\xbb (1.22+): \xabAbierta\xbb / \xabRestringida\xbb; empty before 1.22\n'
        "    restricted: bool = False                    # decided by the method's rule, fail closed (parse.area_is_restricted)\n"
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Premise:\n'
        '    """One line of base/premisas.md: \xab- P1 \xb7 text \xb7 Confirm\xf3: Name \xb7 AAAA-MM-DD \xb7 Reemplaza P0\xbb."""\n'
        '    id: str                                     # "P1"\n'
        '    text: str\n'
        '    line: str                                   # the whole line, as the opening prints it\n'
        '    confirmed_by: str = ""\n'
        '    date: str = ""\n'
        '    replaces: Optional[str] = None\n'
        '\n'
        '\n'
        '# \u2500\u2500 project parts \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '@dataclass\n'
        'class Status:\n'
        '    """The \xabEstatus\xbb section of proyecto.md or area.md (1.22+), or what stands for it in older roots.\n'
        '\n'
        '    Current form:  \xabAAAA-MM-DD \xb7 **headline**\xbb then bullets \xabSe complet\xf3:\xbb, \xabSiguiente:\xbb, \xabFalta decidir:\xbb, \xabPreocupa:\xbb.\n'
        '    Legacy forms keep the whole text in `text` and leave the bullets empty: \xabEstado actual\xbb / \xabEn corto\xbb (projects,\n'
        '    1.21), \xabPanorama\xbb (areas, 1.21)."""\n'
        '    source: str                                 # the section it came from: "Estatus", "Estado actual", "En corto", "Panorama"\n'
        '    text: str                                   # the section as written\n'
        '    date: str = ""\n'
        '    headline: str = ""\n'
        '    completed: str = ""                         # \xabSe complet\xf3\xbb\n'
        '    next: list[str] = field(default_factory=list)   # \xabSiguiente\xbb, with its sub-bullets; for an area these are its priorities\n'
        '    to_decide: str = ""                         # \xabFalta decidir\xbb\n'
        '    concern: str = ""                           # \xabPreocupa\xbb\n'
        '    finished_on: str = ""                       # \xabProyecto terminado el AAAA-MM-DD\xbb: the project is closed\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class DecisionRef:\n'
        '    """A pointer to a decision or a premise, as \xabResponde a\xbb, \xabCuestiona a\xbb and \xabReemplaza\xbb write it."""\n'
        '    project: Optional[str]                      # "area--project", "premisa", or None when the text names no identifier\n'
        '    id: Optional[str]                           # "2026-10-15-2", "P3"\n'
        '    text: str                                   # as written\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Decision:\n'
        '    """One entry of decisiones.md: \xab## AAAA-MM-DD \xb7 title\xbb and its fields. Entries are never edited once written."""\n'
        '    id: str                                     # the date, plus -2, -3\u2026 counting from the oldest entry of that day; "" without a valid date\n'
        '    date: str\n'
        '    title: str\n'
        '    decided_by: str = ""                        # \xabDecidi\xf3\xbb\n'
        '    why: str = ""                               # \xabPor qu\xe9\xbb\n'
        '    discarded: str = ""                         # \xabDescartado\xbb / \xabDescartamos\xbb\n'
        '    affects: str = ""                           # \xabAfecta a\xbb, as written (paths and projects separated by \xab\xb7\xbb)\n'
        '    raised_by: str = ""                         # \xabPlante\xf3\xbb (challenges)\n'
        '    challenges: Optional[DecisionRef] = None    # \xabCuestiona a\xbb\n'
        '    responds_to: Optional[DecisionRef] = None   # \xabResponde a\xbb\n'
        '    replaces: Optional[DecisionRef] = None      # \xabReemplaza\xbb\n'
        '    pending_confirmation: bool = False          # \xabDecidi\xf3: Name (pendiente de confirmar)\xbb\n'
        '    kind: str = "decision"                      # "decision" or "challenge" (a \xabCuestiona a\xbb or a title \xabCuestionamiento: \u2026\xbb)\n'
        '    archived: bool = False                      # it comes from decisiones-AAAA.md, not the live file\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class SessionEntry:\n'
        '    """One entry of sesiones.md: \xab## AAAA-MM-DD\xbb and its fields."""\n'
        '    n: int                                      # position counting from the oldest entry: stable when entries are added on top\n'
        '    date: str\n'
        '    title: str                                  # the heading as written (sessions of the same day share it)\n'
        '    topic: str = ""                             # \xabTema\xbb / \xabTrabajamos en\xbb\n'
        '    progress: str = ""                          # \xabAvances\xbb\n'
        '    pending: str = ""                           # \xabPendiente\xbb (older roots)\n'
        '    by: str = ""                                # \xabSesi\xf3n de\xbb, without the plugin version\n'
        '    plugin_version: str = ""                    # \xab\xb7 plugin 1.25.1\xbb\n'
        '    server_version: str = ""                    # \xab\xb7 servidor 0.0.2\xbb: the entry was written by the hosted server\n'
        '    wrote: list[str] = field(default_factory=list)       # \xabEscribi\xf3\xbb, paths inside the project (restricted ones dropped)\n'
        '    published: list[str] = field(default_factory=list)   # \xabPublic\xf3\xbb\n'
        '    archived: bool = False\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Step:\n'
        '    """One bullet of \xabSiguientes pasos\xbb. The method writes owner and size in the text; the record keeps the text whole\n'
        '    and the dates it names, which is what the board and the close read."""\n'
        '    text: str\n'
        '    dates: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Deliverable:\n'
        '    """A file in the project\'s entregables/. Its header for .md files; for other formats only the name and the area index."""\n'
        '    file: str                                   # "hosted-path.md"\n'
        '    name: str                                   # stem\n'
        '    format: str                                 # extension without the dot\n'
        '    title: Optional[str] = None                 # the H1\n'
        '    state: Optional[str] = None                 # \xabestado\xbb: borrador, vigente, reemplazado\u2026\n'
        '    updated: Optional[str] = None               # \xabactualizado\xbb, else the date of its line in the area index\n'
        '    based_on: list[str] = field(default_factory=list)     # \xabbasado_en\xbb, paths from the root\n'
        '    replaced_by: Optional[str] = None           # \xabreemplazado_por\xbb\n'
        '    contribution: Optional[str] = None          # \xabaportacion\xbb (1.22+; \xabafirma\xbb before): one line on what it holds\n'
        '    description: str = ""                       # its line in the area\'s \xabProyectos\xbb index\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class WorkshopFile:\n'
        '    """A file in taller/. Workshop is never shown as current; the record holds only what the board lists."""\n'
        '    path: str                                   # relative to taller/\n'
        '    title: Optional[str] = None\n'
        '    updated: Optional[str] = None\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class IndexEntry:\n'
        '    """A project line of the \xabProyectos\xbb block of area.md, with its deliverable sub-lines."""\n'
        '    slug: str\n'
        '    description: str\n'
        '    restricted: bool = False                    # the description starts with \xabrestringido\xbb\n'
        '    deliverables: dict[str, dict] = field(default_factory=dict)   # stem -> {"description", "updated"}\n'
        '    notes: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Project:\n'
        '    """A project folder: proyecto.md, decisiones.md, sesiones.md, entregables/, taller/, fuentes/, restringido/."""\n'
        '    area: str\n'
        '    slug: str\n'
        '    restricted: bool = False                    # restricted projects keep only their index line: nothing inside is read\n'
        '    state: Optional[str] = None                 # proyecto.md \xabestado\xbb\n'
        '    updated: Optional[str] = None               # proyecto.md \xabactualizado\xbb\n'
        '    title: str = ""\n'
        '    objective: str = ""                         # \xabObjetivo\xbb\n'
        '    done_means: str = ""                        # \xabTerminado significa\xbb (older roots)\n'
        '    scope: str = ""                             # \xabAlcance\xbb\n'
        '    status: Optional[Status] = None\n'
        '    steps: list[Step] = field(default_factory=list)       # \xabSiguientes pasos\xbb\n'
        '    responsible: str = ""                       # \xabQui\xe9n participa\xbb: \xabResponsable:\xbb (1.22+) or \xabDue\xf1o:\xbb (1.21)\n'
        '    collaborators: list[str] = field(default_factory=list)   # \xabColabora:\xbb names (1.25) or \xabName (email)\xbb (1.22)\n'
        '    consumers: str = ""                         # \xabConsumen esto:\xbb (older roots)\n'
        '    decisions: list[Decision] = field(default_factory=list)  # newest first\n'
        '    sessions: list[SessionEntry] = field(default_factory=list)  # newest first\n'
        '    deliverables: list[Deliverable] = field(default_factory=list)\n'
        '    workshop: list[WorkshopFile] = field(default_factory=list)\n'
        '    index: Optional[IndexEntry] = None          # its line in area.md, if any\n'
        '    old_responses: list[DecisionRef] = field(default_factory=list)  # \xabResponde a\xbb of decision archives older than last year, not read whole\n'
        '    loaded: frozenset = frozenset()             # which parts load_project read (load.PARTS); empty: only its index line\n'
        '\n'
        '    @property\n'
        '    def key(self) -> str:\n'
        '        """The identifier the board and the queue use: "area--project"."""\n'
        '        return f"{self.area}--{self.slug}"\n'
        '\n'
        '    @property\n'
        '    def closed(self) -> bool:\n'
        '        return bool(self.status and self.status.finished_on)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Area:\n'
        '    """An area folder: area.md and its projects."""\n'
        '    slug: str\n'
        '    row: Optional[AreaRow] = None               # its row in guia.md; None for a folder the table does not name\n'
        '    restricted: bool = False\n'
        '    state: Optional[str] = None\n'
        '    updated: Optional[str] = None\n'
        '    title: str = ""\n'
        '    what: str = ""                              # \xabQu\xe9 es\xbb\n'
        '    status: Optional[Status] = None             # \xabEstatus\xbb (1.22+) or \xabPanorama\xbb\n'
        '    priorities: list[str] = field(default_factory=list)   # \xabSiguiente\xbb of the Estatus, or \xabPrioridades ahora\xbb (1.21)\n'
        '    responsible: str = ""                       # \xabQui\xe9n participa\xbb of area.md\n'
        '    index: dict[str, IndexEntry] = field(default_factory=dict)\n'
        '    projects: list[Project] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Root:\n'
        '    """A whole root: the folder with guia.md and metodo.md at its first level."""\n'
        '    name: str\n'
        '    organization: str = ""                      # what goes before \xab\xb7\xbb in the H1 of guia.md\n'
        '    method_line: str = ""                       # first line of metodo.md: version and fingerprint\n'
        '    method_version: Optional[tuple[int, ...]] = None\n'
        '    method_fingerprint: Optional[str] = None\n'
        '    language: str = "es"                        # the root\'s language pack (language.py)\n'
        '    timezone: str = "America/Mexico_City"       # \xabZona horaria:\xbb of guia.md\n'
        '    context_owner: str = ""                     # \xabContexto com\xfan:\xbb (who answers for guia.md and base/)\n'
        '    administrator: str = ""                     # \xabAdministra la carpeta:\xbb\n'
        '    people: PeopleRegistry = field(default_factory=PeopleRegistry)\n'
        '    area_rows: list[AreaRow] = field(default_factory=list)\n'
        '    areas: list[Area] = field(default_factory=list)\n'
        '    premises: list[Premise] = field(default_factory=list)\n'
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '    def area(self, slug: str) -> Optional[Area]:\n'
        '        return next((a for a in self.areas if a.slug == slug), None)\n'
        '\n'
        '    def project(self, key: str) -> Optional[Project]:\n'
        '        """By "area/project" or "area--project"."""\n'
        '        a, _, p = key.replace("--", "/").partition("/")\n'
        '        ar = self.area(a)\n'
        '        return next((x for x in ar.projects if x.slug == p), None) if ar else None\n'
        '\n'
        '    @property\n'
        '    def current_premises(self) -> list[Premise]:\n'
        '        replaced = {p.replaces for p in self.premises if p.replaces}\n'
        '        return [p for p in self.premises if p.id not in replaced]\n'
    ),
    'rules': (
        '"""The rules the plugin scripts share: who writes (the people registry, the area table\'s accounts, \xabColabora:\xbb), what is\n'
        "restricted, guia.md's first paragraph and the archived registers. Pure functions: no I/O, no globals, no clock.\n"
        '\n'
        'This is what `compat` reaches, and so what `inline.py` puts inside the scripts; the parsers of the other method files are\n'
        'in `parse`, which imports these and re-exports them. The words that decide restricted come from the language pack\n'
        '(review of 1.25.2, finding 9). `tests/test_compat.py` and `tests/test_access.py` compare these with the 1.25.1 rules\n'
        'frozen in `tests/reference/`.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import datetime\n'
        'import re\n'
        'import unicodedata\n'
        'from typing import Optional\n'
        '\n'
        'from .language import ES, Pack\n'
        'from .records import PeopleRegistry, Person\n'
        '\n'
        'EMAIL = re.compile(r"[\\w.+\'-]+@[\\w-]+(?:\\.[\\w-]+)*")\n'
        '_WORD_COLLABORATES = re.compile(r"\\bco-?labor\\w*\\s*:?", re.I)\n'
        '_LINE_COLLABORATES = re.compile(r"^\\s*[-*]?\\s*\\**\\s*colabora[n]?\\s*\\**\\s*:", re.I)\n'
        '\n'
        '\n'
        '# \u2500\u2500 names \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def name_key(n: str) -> str:\n'
        '    """How two names compare: NFC, lowercase, without bold, quotes or parentheses, spaces joined. An accent counts."""\n'
        '    n = unicodedata.normalize("NFC", n or "").replace("\xa0", " ")\n'
        '    n = re.sub(r"\\s*\\([^)]*\\)", "", re.sub(r"[*_`\xab\xbb\\"]", "", n))\n'
        '    return re.sub(r"\\s+", " ", n).strip(" .,;:").lower()\n'
        '\n'
        '\n'
        'def heading_key(t: str) -> str:\n'
        '    """A heading to compare: without accents (NFC or NFD), case or punctuation."""\n'
        '    t = "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")\n'
        '    return re.sub(r"\\s+", " ", re.sub(r"[^a-z ]", "", t.lower())).strip()\n'
        '\n'
        '\n'
        '# \u2500\u2500 restricted \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def is_restricted_cell(cell: str, lang: Pack = ES) -> bool:\n'
        '    """\xabQui\xe9n la lee\xbb declares the area restricted: the word at the start (\xabRestringida: \u2026\xbb), or \xabrestringida\xbb on its\n'
        '    own elsewhere (\xabDirecci\xf3n (restringida)\xbb) and not negated (\xabnunca restringida\xbb, \xabantes restringida\xbb)."""\n'
        '    c = cell or ""\n'
        '    if re.match(r"^[\\W_]*" + lang.restricted_lead + r"\\b", c, re.I):\n'
        '        return True\n'
        '    return bool(re.search(r"\\b" + lang.restricted_inline + r"\\b", c, re.I)) and not re.search(\n'
        '        r"\\b(?:" + "|".join(lang.restricted_negations) + r")\\s+(?:[^\\s]+\\s+)?" + lang.restricted_stem, c, re.I)\n'
        '\n'
        '\n'
        'def starts_restricted(line: str, lang: Pack = ES) -> bool:\n'
        '    """An index line \xab- `x/` \u2014 restringido: \u2026\xbb marks the project restricted."""\n'
        '    return bool(re.match(r"^[\\W_]*" + lang.restricted_line + r"\\b", line or "", re.I))\n'
        '\n'
        '\n'
        'def access_word(cell: str, lang: Pack = ES) -> Optional[bool]:\n'
        '    """What an \xabAcceso\xbb cell says: True for \xabRestringida\xbb, False for \xabAbierta\xbb, None for anything else (empty, unclear)."""\n'
        '    if re.match(r"^[\\W_]*" + lang.restricted_lead + r"\\b", cell or "", re.I):\n'
        '        return True\n'
        '    if re.match(r"^[\\W_]*" + lang.open_lead + r"\\b", cell or "", re.I):\n'
        '        return False\n'
        '    return None\n'
        '\n'
        '\n'
        'def _area_columns(header: list[str], lang: Pack = ES) -> dict:\n'
        '    n = [re.sub(r"[*_`]", "", x).strip().lower() for x in header]\n'
        '    default = {"responsible": 2, "account": 3, "readers": 4, "access": None, "what": 1}\n'
        '    return {k: next((i for i, x in enumerate(n) if x in names), default[k]) for k, names in lang.area_columns.items()}\n'
        '\n'
        '\n'
        'def area_is_restricted(cells: list[str], header: list[str], lang: Pack = ES) -> bool:\n'
        '    """Whether an area row of guia.md is restricted: the one rule that the opening, the board, the permissions check and the\n'
        '    migration use (verify.sh reads only the \xabAcceso\xbb word, with access_word) (review of 1.25.2, finding 10). With an \xabAcceso\xbb column (1.22+), its word; otherwise,\n'
        '    or when it is empty or unclear, restricted if the table has a \xabColabora\xbb column (1.25: \xabQui\xe9n la lee\xbb no longer\n'
        '    carries \xabRestringida:\xbb, so it fails closed), and else the \xabQui\xe9n la lee\xbb rule. Same as area_restringida() in the\n'
        '    1.25.1 open.py, frozen in tests/reference/acceso_1_25_1.py."""\n'
        '    col = _area_columns(header, lang)\n'
        '    if col["access"] is not None and col["access"] < len(cells):\n'
        '        word = access_word(cells[col["access"]], lang)\n'
        '        if word is not None:\n'
        '            return word\n'
        '    if _people_columns(header, lang)["collaborates"] is not None:\n'
        '        return True\n'
        '    return is_restricted_cell(cells[col["readers"]] if col["readers"] < len(cells) else "", lang)\n'
        '\n'
        '\n'
        '# \u2500\u2500 people \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def people_registry(guia: str) -> PeopleRegistry:\n'
        '    """\xabQui\xe9n es qui\xe9n\xbb of guia.md. Same rules as registro_personas() in the scripts."""\n'
        '    lines, inside, declared = [], False, False\n'
        '    for l in unicodedata.normalize("NFC", guia or "").split("\\n"):\n'
        '        m = re.match(r"^\\s*#{2,3}\\s+(.*?)\\s*$", l)\n'
        '        if m:\n'
        '            inside = heading_key(m.group(1)) == "quien es quien"\n'
        '            declared = declared or inside\n'
        '        elif inside:\n'
        '            lines.append(l)\n'
        '    reg = PeopleRegistry(declared=declared)\n'
        '    two_names, two_accounts = set(), set()\n'
        '    for l in lines:\n'
        '        if not re.match(r"^\\s*[-*]\\s+\\S", l):\n'
        '            continue\n'
        '        fields = [c.strip() for c in re.split(r"\\s+\xb7\\s+", l.strip()[1:].strip()) if c.strip()]\n'
        '        if not fields:\n'
        '            continue\n'
        '        p = Person(name=re.sub(r"\\s*\\([^)]*\\)", "", re.sub(r"[*_`]", "", fields[0])).strip())\n'
        '        if EMAIL.fullmatch(p.name.lower()):\n'
        '            p.accounts.add(p.name.lower()); p.name = "?"\n'
        '        elif EMAIL.search(p.name):\n'
        '            reg.warnings.append(f"\xab{fields[0]}\xbb: el nombre y la cuenta van separados por \xab \xb7 \xbb")\n'
        '        for c in fields[1:]:\n'
        '            cl = c.lower()\n'
        '            if EMAIL.fullmatch(cl):\n'
        '                p.accounts.add(cl)\n'
        '            elif re.search(r"\\bbaja\\b", cl):\n'
        '                p.left_on = (re.search(r"20\\d\\d-\\d\\d-\\d\\d", c) or [""])[0] or "s\xed"\n'
        '            elif re.match(r"^cuentas?\\s*:", cl):\n'
        '                p.accounts |= set(EMAIL.findall(cl))\n'
        '            elif re.match(r"^(en\\s+)?(google\\s+)?drive\\s*:", cl):\n'
        '                p.drive_accounts |= set(EMAIL.findall(cl))\n'
        '            elif re.match(r"^sin\\s+cuenta\\b", cl):\n'
        '                p.no_account = True\n'
        '            elif re.match(r"^sin\\s+confirmar\\b", cl):\n'
        '                p.unconfirmed = True\n'
        '            elif re.match(r"^tambi[e\xe9]n\\s*:", cl):\n'
        '                p.aliases += [a.strip() for a in re.split(r"[,;]", c.split(":", 1)[1]) if a.strip()]\n'
        '            elif re.match(r"^de\\s*:", cl):\n'
        '                p.organization = c.split(":", 1)[1].strip()\n'
        '            elif re.match(r"^compartida\\s+con\\s*:", cl):\n'
        '                p.shared_with = c.split(":", 1)[1].strip()\n'
        '            elif re.match(r"^registra\\s*:", cl):\n'
        '                p.registered_by = c.split(":", 1)[1].strip()\n'
        '            else:\n'
        '                reg.warnings.append(f"\xab{p.name}\xbb: no se entiende \xab{c}\xbb (van un correo, \xabsin cuenta\xbb, \xaben Drive: correo\xbb, \xabtambi\xe9n: nombre\xbb, \xabde: organizaci\xf3n\xbb o \xabbaja AAAA-MM-DD\xbb)")\n'
        '        if p.no_account and p.accounts:\n'
        '            reg.warnings.append(f"\xab{p.name}\xbb dice \xabsin cuenta\xbb y lleva una cuenta: se queda la cuenta")\n'
        '            p.no_account = False\n'
        '        if not p.accounts and not p.no_account and not p.left_on:\n'
        '            reg.warnings.append(f"\xab{p.name}\xbb no lleva ni su cuenta ni \xabsin cuenta\xbb")\n'
        '        reg.people.append(p)\n'
        '        for n in ([p.name] if p.name != "?" else []) + p.aliases:\n'
        '            k = name_key(n)\n'
        '            if k in reg.by_name and reg.by_name[k] is not p:\n'
        '                two_names.add(k)\n'
        '                reg.warnings.append(f"\xab{n}\xbb est\xe1 dos veces: dos personas con el mismo nombre se distinguen con el segundo apellido o una inicial (mientras, ese nombre no es de nadie)")\n'
        '            reg.by_name.setdefault(k, p)\n'
        '        for c in p.accounts:\n'
        '            if c in reg.by_account and reg.by_account[c] is not p:\n'
        '                two_accounts.add(c)\n'
        '                reg.warnings.append(f"la cuenta {c} est\xe1 en dos l\xedneas (\xab{reg.by_account[c].name}\xbb y \xab{p.name}\xbb; mientras, no es de nadie)")\n'
        '            reg.by_account.setdefault(c, p)\n'
        '    for k in two_names:\n'
        '        reg.by_name.pop(k, None)\n'
        '    for c in two_accounts:\n'
        '        reg.by_account.pop(c, None)\n'
        '    return reg\n'
        '\n'
        '\n'
        'def find_person(name_or_account: str, reg: PeopleRegistry) -> Optional[Person]:\n'
        '    t = (name_or_account or "").strip()\n'
        '    if EMAIL.fullmatch(t.lower()):\n'
        '        return reg.by_account.get(t.lower())\n'
        '    return reg.by_name.get(name_key(t))\n'
        '\n'
        '\n'
        'def names_in(text: str, reg: Optional[PeopleRegistry] = None) -> list[str]:\n'
        '    """The names of a cell or line (\xabColabora: Ana Ruiz, Luis Mej\xeda\xbb), split by \xab,\xbb or \xab;\xbb, and by \xab y \xbb / \xab e \xbb only\n'
        '    when the whole piece is not a registered name."""\n'
        '    reg = reg or PeopleRegistry()\n'
        '    t = re.sub(r"^\\s*[-*]?\\s*\\**\\s*(?:colabora[n]?|lo leen?|responsable)\\s*\\**\\s*:\\s*\\**", "", text or "", flags=re.I)\n'
        '    t = re.sub(r"\\s*\\([^)]*\\)", "", t)\n'
        '    out: list[str] = []\n'
        '    for piece in re.split(r"[,;]", t):\n'
        '        piece = piece.strip(" .*")\n'
        '        if not piece or piece.lower() in ("\u2014", "-", "nadie", "ninguno", "ninguna"):\n'
        '            continue\n'
        '        if find_person(piece, reg) is not None or not re.search(r"\\s(?:y|e)\\s", piece):\n'
        '            out.append(piece)\n'
        '        else:\n'
        '            out += [x.strip(" .*") for x in re.split(r"\\s+(?:y|e)\\s+", piece) if x.strip(" .*")]\n'
        '    return out\n'
        '\n'
        '\n'
        'def accounts_of_names(text: str, reg: PeopleRegistry) -> tuple[set[str], list[str]]:\n'
        '    out, missing = set(), []\n'
        '    for n in names_in(text, reg):\n'
        '        p = find_person(n, reg)\n'
        '        if p is None:\n'
        '            missing.append(n)\n'
        '        elif not p.left_on:\n'
        '            out |= p.accounts\n'
        '    return out, missing\n'
        '\n'
        '\n'
        'def account_cell(cell: str) -> tuple[set[str], set[str], Optional[str]]:\n'
        '    """(responsible, collaborators, warning) of a \xabCuenta\xbb cell \xabresp@x \xb7 colabora: a@x, b@x\xbb (up to 1.24). Fails closed."""\n'
        '    text = (cell or "").lower()\n'
        '    parts = _WORD_COLLABORATES.split(text, maxsplit=1)\n'
        '    before = set(EMAIL.findall(parts[0]))\n'
        '    after = set(EMAIL.findall(parts[1])) if len(parts) > 1 else set()\n'
        '    warning = None\n'
        '    if len(before) > 1:\n'
        '        warning = "m\xe1s de un correo antes de \xabcolabora:\xbb; nadie es responsable hasta que se corrija"\n'
        '        before = set()\n'
        '    elif not before:\n'
        '        warning = "sin el correo del responsable"\n'
        '    elif len(parts) > 1 and not re.search(r"\\bcolabora\\s*:", text):\n'
        '        warning = "la palabra para quien colabora va escrita \xabcolabora:\xbb"\n'
        '    return before, after, warning\n'
        '\n'
        '\n'
        'def _people_columns(header: list[str], lang: Pack = ES) -> dict:\n'
        '    n = [heading_key(x) for x in header]\n'
        '    return {k: next((i for i, x in enumerate(n) if x in names), None) for k, names in lang.people_columns.items()}\n'
        '\n'
        '\n'
        'def row_accounts(header: list[str], cells: list[str], reg: PeopleRegistry) -> tuple[set[str], set[str], Optional[str]]:\n'
        '    """(responsible, collaborators, warning) of an area row: from the \xabCuenta\xbb emails up to 1.24, from the \xabColabora\xbb\n'
        '    names and the registry in 1.25. Same as fila_cuentas()."""\n'
        '    col = _people_columns(header)\n'
        '    cell = lambda i: cells[i] if i is not None and i < len(cells) else ""\n'
        '    if col["account"] is not None or col["collaborates"] is None:\n'
        '        return account_cell(cell(col["account"] if col["account"] is not None else 3))\n'
        '    if not reg.declared:\n'
        '        return set(), set(), "la tabla nombra a quien colabora por su nombre y guia.md no tiene \xabQui\xe9n es qui\xe9n\xbb"\n'
        '    resp = re.sub(r"\\s*\\((?=[a-z\xe1\xe9\xed\xf3\xfa\xf1`])[^)]*\\)", "", cell(col["responsible"] if col["responsible"] is not None else 2))\n'
        '    rn = names_in(resp, reg)\n'
        '    warnings, of = [], set()\n'
        '    if len(rn) > 1 and find_person(rn[0], reg) is not None:\n'
        '        warnings.append(f"en Responsable, lo que sigue a \xab{rn[0]}\xbb va en \xabQu\xe9 es\xbb")\n'
        '        rn = rn[:1]\n'
        '    if len(rn) != 1:\n'
        '        warnings.append("el responsable es una sola persona del registro" if rn else "sin responsable")\n'
        '    else:\n'
        '        p = find_person(rn[0], reg)\n'
        '        if p is None:\n'
        '            warnings.append(f"\xab{rn[0]}\xbb no est\xe1 en \xabQui\xe9n es qui\xe9n\xbb")\n'
        '        elif p.left_on:\n'
        '            warnings.append(f"\xab{p.name}\xbb est\xe1 de baja")\n'
        '        elif p.accounts:\n'
        '            of = set(p.accounts)\n'
        '        elif p.registered_by and find_person(p.registered_by, reg) and find_person(p.registered_by, reg).accounts:\n'
        '            of = set(find_person(p.registered_by, reg).accounts)\n'
        '        else:\n'
        '            warnings.append(f"\xab{p.name}\xbb no tiene cuenta: o la tiene, o su l\xednea dice \xabregistra: Nombre\xbb de quien escribe por ella")\n'
        '    co, missing = accounts_of_names(cell(col["collaborates"]), reg)\n'
        '    warnings += [f"\xab{n}\xbb (Colabora) no est\xe1 en \xabQui\xe9n es qui\xe9n\xbb" for n in missing]\n'
        '    return of, co - of, "; ".join(warnings) or None\n'
        '\n'
        '\n'
        'def provisional_people(who: str, reg: PeopleRegistry) -> list[tuple[str, str]]:\n'
        '    """[(name, email)] of \xabColabora: Name (email)\xbb for someone not in the registry: the provisional entry (1.25)."""\n'
        '    out: list[tuple[str, str]] = []\n'
        '    if not reg.declared:\n'
        '        return out\n'
        '    for l in (who or "").split("\\n"):\n'
        '        if _LINE_COLLABORATES.match(l):\n'
        '            for n, c in re.findall(r"([^,;(:]+?)\\s*\\(\\s*(" + EMAIL.pattern + r")\\s*\\)", l):\n'
        '                n = n.strip(" .*")\n'
        '                if find_person(n, reg) is None and c.lower() not in reg.by_account:\n'
        '                    out.append((n, c.lower()))\n'
        '    return out\n'
        '\n'
        '\n'
        'def collaborator_accounts(who: str, reg: Optional[PeopleRegistry] = None) -> set[str]:\n'
        '    """The accounts of the \xabColabora:\xbb lines of a project\'s \xabQui\xe9n participa\xbb. Same as colaboran_en()."""\n'
        '    reg = reg or PeopleRegistry()\n'
        '    out: set[str] = set()\n'
        '    for l in (who or "").split("\\n"):\n'
        '        if _LINE_COLLABORATES.match(l):\n'
        '            if reg.declared:\n'
        '                out |= accounts_of_names(l, reg)[0] | {c for _, c in provisional_people(l, reg)}\n'
        '            else:\n'
        '                out |= set(EMAIL.findall(l.lower()))\n'
        '    return out\n'
        '\n'
        '\n'
        '# \u2500\u2500 \xabContexto com\xfan\xbb \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def context_owner_name(line: str) -> str:\n'
        '    """The name of \xabContexto com\xfan: Name\xbb, without the account in parentheses or what follows a comma, stop or dash."""\n'
        '    t = re.sub(r"\\s*\\([^)]*\\)", "", (line or "").split(":", 1)[-1])\n'
        '    return re.split(r",|\\.\\s|\\.$|\\s[\u2014\u2013-]\\s|;", t.strip())[0].strip()\n'
        '\n'
        '\n'
        'def context_owner_accounts(line: str, reg: PeopleRegistry) -> set[str]:\n'
        '    """The account in parentheses (up to 1.24) or the registry\'s for that name (1.25)."""\n'
        '    c = set(EMAIL.findall((line or "").split(":", 1)[-1].lower()))\n'
        '    if c:\n'
        '        return c\n'
        '    p = find_person(context_owner_name(line), reg)\n'
        '    return set(p.accounts) if p and not p.left_on else set()\n'
        '\n'
        '\n'
        'def name_of_account(account: str, reg: PeopleRegistry) -> str:\n'
        '    p = reg.by_account.get((account or "").lower())\n'
        '    return p.name if p and p.name != "?" else ""\n'
        '\n'
        '\n'
        "# \u2500\u2500 guia.md's first paragraph, and archived registers \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        '\n'
        'ABOUT_THE_FOLDER = r"`(?:metodo|guia)\\.md`|plugin `memoria`|Aqu\xed solo est\xe1 lo nuestro"\n'
        '\n'
        '\n'
        'def drop_folder_talk(sentences: list[str], rx: str = ABOUT_THE_FOLDER) -> list[str]:\n'
        '    """The sentences of guia.md\'s first paragraph without what talks about the folder or the method. Of a sentence joined\n'
        '    by \xab;\xbb to one that does not, the other stays (not split by a \xab;\xbb in parentheses); within each part, what comes before\n'
        '    the comma, colon or dash that opens the folder talk stays if it has three words or more. Same as sin_carpeta()."""\n'
        '    out = []\n'
        '    for f in sentences:\n'
        '        if not re.search(rx, f):\n'
        '            out.append(f); continue\n'
        '        keep = []\n'
        '        for c in [c.strip() for c in re.split(r";(?![^()]*\\))", f)]:\n'
        '            m = re.search(rx, c) if c else None\n'
        '            if c and not m:\n'
        '                keep.append(c); continue\n'
        '            cuts = [s.start() for s in re.finditer(r"[,:\u2014](?![^()]*\\))", c[:m.start()] if m else "")]\n'
        '            t = c[:cuts[-1]].strip() if cuts else ""\n'
        '            if len(t.split()) >= 3 and not re.search(rx, t):\n'
        '                keep.append(t)\n'
        '        if keep:\n'
        '            t = "; ".join(keep); t = t[0].upper() + t[1:]\n'
        '            out.append(t if t[-1] in ".!?" else t + ".")\n'
        '    return out\n'
        '\n'
        '\n'
        'ARCHIVED = re.compile(r"^(sesiones|decisiones)-(20\\d\\d)(?:-(\\d+))?\\.md$")\n'
        '\n'
        '\n'
        'def archived_names(names: list[str], register: str, year) -> list[str]:\n'
        '    """Of the names in a project folder, the archives of a register (\xabsesiones\xbb or \xabdecisiones\xbb) from `year` - 1 on,\n'
        '    newest first. Older ones are not read whole (writing.md, section 8)."""\n'
        '    seen = []\n'
        '    for n in names:\n'
        '        m = ARCHIVED.match(n)\n'
        '        if m and m.group(1) == register and int(m.group(2)) >= int(year) - 1:\n'
        '            seen.append((int(m.group(2)), int(m.group(3) or 1), n))\n'
        '    return [n for _, _, n in sorted(seen, reverse=True)]\n'
        '\n'
        '\n'
        'def with_archives(live: Optional[str], archives: list[Optional[str]]) -> tuple[str, int]:\n'
        '    """(text, entries of the live register): the live register followed by the entries of its archives, as if they had\n'
        '    not been archived, so every decision keeps its identifier. Same as con_archivados()."""\n'
        '    parts = [live or ""]\n'
        '    for t in archives:\n'
        '        m = re.search(r"^## ", t or "", re.M)\n'
        '        if m:\n'
        '            parts.append((t or "")[m.start():])\n'
        '    return "\\n\\n".join(p.strip("\\n") for p in parts if p.strip()) + "\\n", len(re.findall(r"^## ", live or "", re.M))\n'
        '\n'
        '\n'
        '\n'
        '# \u2500\u2500 entries of sesiones.md that are not sessions (1.26.8) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '_PATTERNS: dict = {}\n'
        '\n'
        '\n'
        'def _patterns(lang: Pack) -> tuple:\n'
        '    """(any tag, the maintenance tag) compiled once per pack: is_session runs once per entry of every log read."""\n'
        '    k = id(lang)\n'
        '    if k not in _PATTERNS:\n'
        '        tags = "|".join(re.escape(x) for x in lang.non_session_tags)\n'
        '        _PATTERNS[k] = (re.compile(r"\\((?:" + tags + r")\\)", re.I), re.compile(r"\\(" + re.escape(lang.maintenance_tag) + r"\\)", re.I))\n'
        '    return _PATTERNS[k]\n'
        '\n'
        '\n'
        'def is_session(heading: str, lang: Pack = ES) -> bool:\n'
        '    """Whether a heading of sesiones.md (\xab## 2026-11-17 (tarea)\xbb, with or without \xab## \xbb) is a work session. The entries\n'
        '    of a scheduled task, the board, a migration and the maintenance trace tell what they did, but are not sessions: no\n'
        '    reader takes them as the last session, nor counts them, nor shows them among the recent ones."""\n'
        '    return not _patterns(lang)[0].search(heading or "")\n'
        '\n'
        '\n'
        'def is_maintenance(heading: str, lang: Pack = ES) -> bool:\n'
        '    return bool(_patterns(lang)[1].search(heading or ""))\n'
        '\n'
        '\n'
        'def _field(text: str, names: tuple) -> Optional[str]:\n'
        '    for l in (text or "").split("\\n"):\n'
        '        low = l.strip().lower()\n'
        '        for n in names:\n'
        '            if low.startswith(n):\n'
        '                return l.strip()[len(n):].strip()\n'
        '    return None\n'
        '\n'
        '\n'
        'def path_key(path: str) -> str:\n'
        '    """How two spellings of a path inside a project compare: \xab/\xbb separators, NFC (macOS and Drive may give NFD) and case\n'
        '    folded (disks that do not tell case apart)."""\n'
        '    return unicodedata.normalize("NFC", (path or "").replace("\\\\", "/").strip().strip("/")).casefold()\n'
        '\n'
        '\n'
        'def maintenance_files(entry: str, lang: Pack = ES) -> list[str]:\n'
        '    """The paths a maintenance entry says it fixed, inside the project: \xabArregl\xf3: taller/a.md (cabecera),\n'
        '    entregables/b.md (antes b.md)\xbb. What follows a path in parentheses is not a path."""\n'
        '    v = _field(entry, lang.session_fixed) or ""\n'
        '    out = []\n'
        '    for part in re.split(r",\\s*(?![^()]*\\))", v):\n'
        '        r = re.sub(r"\\s*\\(.*\\)\\s*$", "", part.strip()).strip().strip("`").strip().replace("\\\\", "/")\n'
        '        if r and r not in out:\n'
        '            out.append(r)\n'
        '    return out\n'
        '\n'
        '\n'
        'def _instant(value: Optional[str]) -> tuple:\n'
        '    """(readable, epoch seconds or None) of an ISO 8601 instant with its offset. \xabninguno\xbb reads as no instant; a value\n'
        '    without an offset does not read, because each reader would take it in its own zone."""\n'
        '    v = (value or "").split()[0] if (value or "").strip() else ""\n'
        '    if not v:\n'
        '        return False, None\n'
        '    if v.strip(".").lower() in ("ninguno", "ninguna"):\n'
        '        return True, None\n'
        '    try:\n'
        '        d = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))\n'
        '    except ValueError:\n'
        '        return False, None\n'
        '    return (True, d.timestamp()) if d.tzinfo is not None else (False, None)\n'
        '\n'
        '\n'
        'def maintenance_trace(entries: list[tuple[str, str]], log_mtime: Optional[float], lang: Pack = ES) -> tuple:\n'
        '    """(reference, discounted) for whoever compares file dates with the last close of a project (1.26.8).\n'
        '\n'
        '    `entries` are (heading, text) of sesiones.md newest first; `log_mtime` its modification time (epoch seconds). The\n'
        '    entries above the last real session that are not sessions ((tarea), (tablero), (migracion), (mantenimiento)) are\n'
        '    walked together. If a maintenance entry is among them, `reference` is the \xab\xdaltimo cierre\xbb of the newest one (the\n'
        '    instant of the last real close, carried from entry to entry) and `discounted` maps each file the maintenance entries\n'
        "    name (by path_key) to the instant until which it is discounted: its own entry's \xabEscrita\xbb plus a minute. A file that\n"
        "    changed after that is someone's work and keeps showing, whatever else writes the log later. Without a maintenance\n"
        '    entry above the last session, `reference` is `log_mtime` and nothing is discounted, as before 1.26.8. \xab\xdaltimo\n'
        '    cierre: ninguno\xbb gives None: there was no close. A value that does not read gives `log_mtime`, and an \xabEscrita\xbb that\n'
        '    does not read bounds its files by `log_mtime`."""\n'
        '    ref_set, ref = False, log_mtime\n'
        '    discounted: dict = {}\n'
        '    for head, text in entries:\n'
        '        if is_session(head, lang):\n'
        '            break\n'
        '        if not is_maintenance(head, lang):\n'
        '            continue\n'
        '        if not ref_set:\n'
        '            ok, ts = _instant(_field(text, lang.session_last_close))\n'
        '            ref, ref_set = (ts if ok else log_mtime), True\n'
        '        ok, written = _instant(_field(text, lang.session_written))\n'
        '        bound = (written if ok and written is not None else log_mtime)\n'
        '        for r in maintenance_files(text, lang):\n'
        '            k = path_key(r)\n'
        '            if bound is not None:\n'
        '                discounted[k] = max(discounted.get(k, 0), bound + 60)\n'
        '    return ref, discounted\n'
        '\n'
        '\n'
        'def discounted_file(path: str, seconds: Optional[float], discounted: dict) -> bool:\n'
        '    """Whether a file (path inside the project, its modification time) is a maintenance fix nobody changed since."""\n'
        '    b = discounted.get(path_key(path)) if discounted else None\n'
        '    return b is not None and seconds is not None and seconds <= b\n'
        '\n'
        '\n'
        'def project_finished(body: str, lang: Pack = ES) -> bool:\n'
        '    """\xabProyecto terminado el AAAA-MM-DD\xbb in the status section, under its 1.22 name or the older ones."""\n'
        '    for name in (lang.status,) + tuple(lang.status_legacy_project):\n'
        '        m = re.search(r"^##\\s+" + re.escape(name) + r"\\s*$(.*?)(?=^## |\\Z)", body or "", re.M | re.S)\n'
        '        if m and re.search(re.escape(lang.finished_marker) + r"\\s*20\\d\\d-\\d\\d-\\d\\d", m.group(1)):\n'
        '            return True\n'
        '    return False\n'
        '\n'
        '\n'
        '# \u2500\u2500 the people lines of \xabQui\xe9n participa\xbb (1.26) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'PEOPLE_LINE = re.compile(r"^\\s*[-*]?\\s*\\**\\s*(?:colabora[n]?|responsable|due[\xf1n][oa])\\s*\\**\\s*:", re.I)\n'
        '\n'
        '\n'
        'def people_lines(section: str) -> list[str]:\n'
        '    """The \xabResponsable:\xbb, \xabDue\xf1o:\xbb or \xabColabora:\xbb lines of a \xabQui\xe9n participa\xbb section. From 1.26 an area.md does not\n'
        '    carry them: who answers for an area and who collaborates in it is said only by guia.md."""\n'
        '    return [l for l in (section or "").split("\\n") if PEOPLE_LINE.match(l)]\n'
    ),
    'compat': (
        '"""The scripts\' Spanish names over the package, with the shapes they use today (dicts and tuples).\n'
        '\n'
        'The plugin scripts keep their Spanish until the language packs (decision of 2026-11-04). While each one moves onto the\n'
        'package, it imports these names in place of its own copy of the code, and nothing else in the script changes. A script\n'
        'that has moved no longer carries the copy; `packages/context-core/tests/test_compat.py` checks these return exactly what the copies do.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import pathlib\n'
        'import re\n'
        'from typing import Optional\n'
        '\n'
        'from . import rules\n'
        'from .records import PeopleRegistry, Person\n'
        '\n'
        '__all__ = ["SOBRE_LA_CARPETA", "sin_carpeta", "ARCHIVADO", "archivados_de", "con_archivados", "respuestas_viejas",\n'
        '           "restringida_celda", "area_restringida", "acceso_de", "CORREO", "PALABRA_COLABORA", "LINEA_COLABORA", "cuentas",\n'
        '           "clave_nombre", "registro_personas",\n'
        '           "persona", "nombres_de", "cuentas_de_nombres", "altas_provisionales", "columnas_personas", "fila_cuentas",\n'
        '           "nombre_contexto", "cuentas_contexto", "nombre_de", "colaboran_en", "personas_en_area",\n'
        '           "es_sesion", "es_mantenimiento", "arreglados", "rastro_mantenimiento", "descontado", "clave_ruta",\n'
        '           "proyecto_terminado"]\n'
        '\n'
        'CORREO = rules.EMAIL\n'
        'PALABRA_COLABORA = rules._WORD_COLLABORATES\n'
        'LINEA_COLABORA = rules._LINE_COLLABORATES\n'
        '\n'
        'cuentas = rules.account_cell\n'
        'clave_nombre = rules.name_key\n'
        'nombre_contexto = rules.context_owner_name\n'
        'es_sesion = rules.is_session\n'
        'es_mantenimiento = rules.is_maintenance\n'
        'arreglados = rules.maintenance_files\n'
        'rastro_mantenimiento = rules.maintenance_trace\n'
        'descontado = rules.discounted_file\n'
        'clave_ruta = rules.path_key\n'
        'proyecto_terminado = rules.project_finished\n'
        '\n'
        '\n'
        'def _persona(p: Person) -> dict:\n'
        '    return {"nombre": p.name, "cuentas": p.accounts, "drive": p.drive_accounts, "sin_cuenta": p.no_account,\n'
        '            "sin_confirmar": p.unconfirmed, "alias": p.aliases, "de": p.organization, "baja": p.left_on,\n'
        '            "compartida": p.shared_with, "registra": p.registered_by}\n'
        '\n'
        '\n'
        'class _Registro(dict):\n'
        '    """registro_personas()\'s dict, carrying the PeopleRegistry it was made from."""\n'
        '    registry: PeopleRegistry\n'
        '\n'
        '\n'
        'def _registro(reg: PeopleRegistry) -> _Registro:\n'
        '    dicts = {id(p): _persona(p) for p in reg.people}\n'
        '    r = _Registro(hay=reg.declared, personas=[dicts[id(p)] for p in reg.people],\n'
        '                  nombre={k: dicts[id(p)] for k, p in reg.by_name.items()},\n'
        '                  cuenta={k: dicts[id(p)] for k, p in reg.by_account.items()}, avisos=reg.warnings)\n'
        '    r.registry = reg\n'
        '    return r\n'
        '\n'
        '\n'
        'def _reg(reg) -> PeopleRegistry:\n'
        '    """Accepts what the scripts pass: the dict from registro_personas(), None or {}."""\n'
        '    return getattr(reg, "registry", None) or PeopleRegistry()\n'
        '\n'
        '\n'
        'def registro_personas(guia: str) -> dict:\n'
        '    return _registro(rules.people_registry(guia))\n'
        '\n'
        '\n'
        'def persona(nombre: str, reg) -> Optional[dict]:\n'
        '    """The person with that name, alias or account; None if missing or ambiguous."""\n'
        '    t = (nombre or "").strip()\n'
        '    if CORREO.fullmatch(t.lower()):\n'
        '        return (reg or {}).get("cuenta", {}).get(t.lower())\n'
        '    return (reg or {}).get("nombre", {}).get(clave_nombre(t))\n'
        '\n'
        '\n'
        'def nombres_de(texto: str, reg=None) -> list[str]:\n'
        '    return rules.names_in(texto, _reg(reg))\n'
        '\n'
        '\n'
        'def cuentas_de_nombres(texto: str, reg) -> tuple[set, list]:\n'
        '    return rules.accounts_of_names(texto, _reg(reg))\n'
        '\n'
        '\n'
        'def altas_provisionales(quien: str, reg) -> list:\n'
        '    return rules.provisional_people(quien, _reg(reg))\n'
        '\n'
        '\n'
        'def columnas_personas(cab: list) -> dict:\n'
        '    c = rules._people_columns(cab)\n'
        '    return {"responsable": c["responsible"], "cuenta": c["account"], "colabora": c["collaborates"]}\n'
        '\n'
        '\n'
        'def fila_cuentas(cab: list, celdas: list, reg) -> tuple:\n'
        '    return rules.row_accounts(cab, celdas, _reg(reg))\n'
        '\n'
        '\n'
        'def cuentas_contexto(linea: str, reg) -> set:\n'
        '    return rules.context_owner_accounts(linea, _reg(reg))\n'
        '\n'
        '\n'
        'def nombre_de(cuenta: str, reg) -> str:\n'
        '    return rules.name_of_account(cuenta, _reg(reg))\n'
        '\n'
        '\n'
        'def colaboran_en(quien: str, reg=None) -> set:\n'
        '    return rules.collaborator_accounts(quien, _reg(reg) if reg else None)\n'
        '\n'
        '\n'
        '# \u2500\u2500 el primer p\xe1rrafo de guia.md, los registros con sus archivados y la regla de lo restringido \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'SOBRE_LA_CARPETA = rules.ABOUT_THE_FOLDER\n'
        'sin_carpeta = rules.drop_folder_talk\n'
        'ARCHIVADO = rules.ARCHIVED\n'
        'restringida_celda = rules.is_restricted_cell\n'
        '\n'
        '\n'
        'def area_restringida(celdas: list, cab: list) -> bool:\n'
        '    """Whether a row of the area table is restricted, from the row and the table\'s header: the one rule (finding 10 of\n'
        '    the review of 1.25.2), the 1.25.1 open.py\'s area_restringida()."""\n'
        '    return rules.area_is_restricted(celdas, cab)\n'
        '\n'
        '\n'
        'def acceso_de(celda: str) -> Optional[bool]:\n'
        '    """\xabAcceso\xbb: True \xabRestringida\xbb, False \xabAbierta\xbb, None anything else."""\n'
        '    return rules.access_word(celda)\n'
        '\n'
        '\n'
        'def _nombres(carpeta) -> list:\n'
        '    try:\n'
        '        return [x.name for x in pathlib.Path(carpeta).iterdir()]\n'
        '    except OSError:\n'
        '        return []\n'
        '\n'
        '\n'
        'def archivados_de(carpeta, nombre, anio) -> list:\n'
        '    return rules.archived_names(_nombres(carpeta), nombre, anio)\n'
        '\n'
        '\n'
        'def con_archivados(carpeta, nombre, vivo, anio, leer_) -> tuple:\n'
        '    return rules.with_archives(vivo, [leer_(pathlib.Path(carpeta) / n) for n in archivados_de(carpeta, nombre, anio)])\n'
        '\n'
        '\n'
        'def respuestas_viejas(carpeta, anio, leer_) -> list:\n'
        '    """The \xabResponde a:\xbb lines of decision archives older than last year, which are not read whole."""\n'
        '    recientes = set(archivados_de(carpeta, "decisiones", anio))\n'
        '    out = []\n'
        '    for n in archivados_de(carpeta, "decisiones", 0):\n'
        '        if n not in recientes:\n'
        '            out += re.findall(r"^Responde a:[ \\t]*(.+)$", leer_(pathlib.Path(carpeta) / n) or "", re.M)\n'
        '    return out\n'
        '\n'
        '\n'
        '\n'
        'def personas_en_area(texto_area: str) -> list:\n'
        '    """Las l\xedneas \xabResponsable:\xbb, \xabDue\xf1o:\xbb o \xabColabora:\xbb de \xabQui\xe9n participa\xbb de un area.md, que la 1.26 quita."""\n'
        '    m = re.search(r"^## Qui\xe9n participa\\s*\\n(.*?)(?=^## |\\Z)", texto_area or "", re.M | re.S)\n'
        '    return rules.people_lines(m.group(1) if m else "")\n'
    ),
    'minimum': (
        '"""The minimum plugin version a root declares in guia.md (1.26): below it, a plugin reads but does not write.\n'
        '\n'
        'Its own module, so only the scripts that gate writing carry it (open.py, close.py, migrate_structure.py,\n'
        'apply_changes.py, build_view.py; review of 1.26, finding on size). The English functions are the rule; the Spanish\n'
        'names at the end are what the scripts use, as `compat` does.\n'
        '\n'
        'The section is found tolerantly and read strictly, so that an error never opens the gate (review of 1.26): any heading\n'
        'level, case, accents, bold or a colon after the title still declare it; its version is the first thing in the title\n'
        'after the name or in its first paragraph, and anything else reads as unreadable, which closes writing. Two sections give\n'
        'the highest version, and an unreadable one closes.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import re\n'
        'import unicodedata\n'
        'from typing import Optional\n'
        '\n'
        'from .language import ES, Pack\n'
        '\n'
        '__all__ = ["version_tuple", "minimum_plugin_version", "plugin_may_write", "STRUCTURE_MINIMUM",\n'
        '           "VERSION_MINIMA_ESTRUCTURA", "RECETA_ACTUALIZAR", "puerta_de_escritura", "seccion_minima"]\n'
        '\n'
        '# the minimum the current structure needs: what the migration writes, and what an opening calls \xabbehind\xbb (1.26: \xabQui\xe9n es\n'
        '# qui\xe9n\xbb; 1.26.8: the maintenance entries of sesiones.md, which an older plugin would count as sessions). Every structure\n'
        '# change raises it with its migration\n'
        'STRUCTURE_MINIMUM = "1.26.8"\n'
        '\n'
        '_VERSION = re.compile(r"(?<![\\d.])(\\d+)\\.(\\d+)(?:\\.(\\d+))?(?!\\.?\\d)")\n'
        '_LEADING = re.compile(r"^[\\s*_`\xab\\"(]*(?:v(?:ersi[o\xf3]n)?\\s*)?(\\d+)\\.(\\d+)(?:\\.(\\d+))?(?!\\.?\\d)", re.I)\n'
        '\n'
        '\n'
        'def version_tuple(text: str) -> Optional[tuple]:\n'
        '    """\xab1.26\xbb or \xab1.26.0\xbb (the first version in `text`) as (1, 26, 0); None without one."""\n'
        '    m = _VERSION.search(text or "")\n'
        '    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None\n'
        '\n'
        '\n'
        'def _key(t: str) -> str:\n'
        '    t = "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")\n'
        '    return re.sub(r"\\s+", " ", re.sub(r"[^a-z0-9. ]", " ", t.lower())).strip()\n'
        '\n'
        '\n'
        'def _leading(text: str) -> Optional[tuple]:\n'
        '    m = _LEADING.match(text or "")\n'
        '    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None\n'
        '\n'
        '\n'
        'def minimum_plugin_version(guia: str, lang: Pack = ES) -> tuple[bool, Optional[tuple]]:\n'
        '    """(declared, version) from the section \xabVersi\xf3n m\xednima del plugin\xbb of guia.md. (False, None): no such section,\n'
        '    anyone may write. (True, None): a section whose version cannot be read, which nobody may write under until it is\n'
        '    fixed. A heading counts as the section when it says \xabm\xednima\xbb and \xabplugin\xbb (any case, accents, level or bold)."""\n'
        '    text = unicodedata.normalize("NFC", (guia or "").replace("\\r\\n", "\\n").replace("\\r", "\\n"))\n'
        '    name = _key(lang.minimum_plugin)\n'
        '    words = [w for w in name.split() if len(w) > 3]\n'
        '    heads = list(re.finditer(r"^[ \\t]*#{1,6}[ \\t]*(.*?)[ \\t#]*$", text, re.M))\n'
        '    found, versions = False, []\n'
        '    for i, h in enumerate(heads):\n'
        '        k = _key(h.group(1))\n'
        '        if not (k.startswith(name) or all(w in k for w in words[-2:])):\n'
        '            continue\n'
        '        found = True\n'
        '        body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]\n'
        '        rest = k[len(name):] if k.startswith(name) else ""\n'
        '        v = _leading(rest) if rest.strip() else None\n'
        '        if v is None:\n'
        '            first = next((b for b in re.split(r"\\n\\s*\\n", body.strip()) if b.strip()), "")\n'
        '            v = _leading(first)\n'
        '        if v is None:\n'
        '            return True, None\n'
        '        versions.append(v)\n'
        '    return (True, max(versions)) if found else (False, None)\n'
        '\n'
        '\n'
        'def plugin_may_write(plugin_version: str, guia: str, lang: Pack = ES) -> tuple[str, Optional[tuple]]:\n'
        '    """Whether a plugin may write in the root of this guia.md: ("ok", minimum or None), ("below", minimum),\n'
        '    ("unreadable", None) for a section with no readable version, or ("unknown", minimum) for a plugin version that does\n'
        '    not parse. Reading is never gated; only writing (decision of 2026-11-08)."""\n'
        '    declared, minimum = minimum_plugin_version(guia, lang)\n'
        '    if not declared:\n'
        '        return "ok", None\n'
        '    if minimum is None:\n'
        '        return "unreadable", None\n'
        '    mine = version_tuple(plugin_version)\n'
        '    if mine is None:\n'
        '        return "unknown", minimum\n'
        '    return ("ok" if mine >= minimum else "below"), minimum\n'
        '\n'
        '\n'
        '# \u2500\u2500 las mismas reglas con los nombres de los scripts \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'VERSION_MINIMA_ESTRUCTURA = STRUCTURE_MINIMUM\n'
        'RECETA_ACTUALIZAR = ("en la app de Claude, Customize \u2192 Plugins, el bot\xf3n Update del marketplace memoria-marketplace "\n'
        '                     "(en Claude Code, /plugin marketplace update memoria-marketplace), o pide ayuda a quien administra la carpeta")\n'
        '\n'
        '\n'
        'def seccion_minima(version: str = STRUCTURE_MINIMUM) -> str:\n'
        '    """La secci\xf3n que escribe la migraci\xf3n. Dice qu\xe9 no hacer, porque un plugin anterior a la 1.26 solo la lee como regla."""\n'
        '    return ("## Versi\xf3n m\xednima del plugin\\n"\n'
        '            f"{version}. Con un plugin anterior, esta carpeta se lee y se consulta, pero no se escribe nada: no se cierra sesi\xf3n, ni se "\n'
        '            "registran decisiones, ni se crean o cambian documentos, ni se pone al d\xeda el tablero; primero se actualiza el plugin. "\n'
        '            f"Para actualizar: {RECETA_ACTUALIZAR}.\\n")\n'
        '\n'
        '\n'
        'def puerta_de_escritura(version_plugin: str, guia: str) -> tuple:\n'
        '    """(puede escribir, versi\xf3n m\xednima como texto o None, motivo en llano o ""): la secci\xf3n \xabVersi\xf3n m\xednima del plugin\xbb\n'
        '    de guia.md frente a la versi\xf3n del plugin que corre. El motivo es lo que se le dice a la persona."""\n'
        '    estado, minima = plugin_may_write(version_plugin, guia)\n'
        '    txt = ".".join(map(str, minima)) if minima else None\n'
        '    if estado == "ok":\n'
        '        return True, txt, ""\n'
        '    if estado == "unreadable":\n'
        '        return False, None, ("La secci\xf3n \xabVersi\xf3n m\xednima del plugin\xbb de guia.md no dice qu\xe9 versi\xf3n: no se escribe nada en esta "\n'
        '                             "carpeta hasta que su primer p\xe1rrafo empiece por la versi\xf3n (por ejemplo \xab1.26.8.\xbb). La corrige el "\n'
        '                             "responsable de contexto, en su sesi\xf3n o a mano. Leer y consultar siguen funcionando.")\n'
        '    if estado == "unknown":\n'
        '        return False, txt, (f"No s\xe9 qu\xe9 versi\xf3n del plugin corre aqu\xed (\xab{version_plugin}\xbb) y esta carpeta pide la {txt} o una m\xe1s "\n'
        '                            "nueva para escribir: no se escribe nada. Leer y consultar siguen funcionando.")\n'
        '    return False, txt, (f"Tu plugin memoria es la {version_plugin} y esta carpeta pide la {txt} o una m\xe1s nueva para escribir: "\n'
        '                        "puedes leer y consultar, pero no se escribe nada (ni sesiones, ni decisiones, ni documentos, ni el tablero) "\n'
        '                        f"hasta que lo actualices: {RECETA_ACTUALIZAR}.")\n'
    ),
    }
    for _n in _todo:
        _m = _t.ModuleType("context_core." + _n); _m.__package__ = "context_core"; _m.__fingerprint__ = _fp[_n]
        _s.modules[_m.__name__] = _m
        exec(compile(_src[_n], "<context_core/" + _n + ".py>", "exec"), _m.__dict__)
        setattr(_pkg, _n, _m)
_context_core()
# --- end of context_core ---
from context_core.compat import (registro_personas, fila_cuentas, cuentas_contexto, nombre_de,  # noqa: E402
                                 restringida_celda, area_restringida, colaboran_en, cuentas, clave_nombre,
                                 nombre_contexto, CORREO, PALABRA_COLABORA, nombres_de, persona, personas_en_area, es_sesion)
from context_core.minimum import (minimum_plugin_version, puerta_de_escritura, seccion_minima,  # noqa: E402
                                  VERSION_MINIMA_ESTRUCTURA)
# --- end of who writes ---




def readers_of(cell):
    """«Restringida: dirección» → «Dirección»; «Dirección (restringida)» → «Dirección»; anything else, as it is."""
    t = cell or ""
    if not restringida_celda(t):
        return t.strip()
    if re.match(r"^[\W_]*restringid[oa]s?\b", t, re.I):
        t = re.sub(r"^[\W_]*restringid[oa]s?\b[*_»\"”'’\s]*", "", t, flags=re.I)
    else:
        t = re.sub(r"\s*[(\[—–,-]?\s*\brestringidas?\b\s*[)\]]?", "", t, flags=re.I)
    t = re.sub(r"^[:—–,-]\s*", "", t.strip())
    t = re.sub(r"^(?:la|lo)\s+leen\s+", "", t, flags=re.I)
    t = re.sub(r"^(?:a|al|para|solo|sólo|únicamente)\s+", "", t, flags=re.I).strip()
    m = re.fullmatch(r"\((.*)\)", t)
    t = (m.group(1) if m else t).strip()
    return (t[:1].upper() + t[1:]) if t else ""


def time_zone(root, default="America/Mexico_City"):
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


# ---------- read and write ----------
def read_file(p):
    b = p.read_bytes()
    t = b.decode("utf-8-sig")
    return t.replace("\r\n", "\n"), "\r\n" in t


def write_file(p, text, crlf):
    if crlf:
        text = text.replace("\n", "\r\n")
    fd, tmp = tempfile.mkstemp(prefix="." + p.name + ".", suffix=".migrar-tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def split_sections(text):
    """(header with its «---», prologue up to the first «## » (the title), [(name, body)…])."""
    m = re.match(r"^---\n.*?\n---\n", text, re.S)
    head = m.group(0) if m else ""
    rest = text[len(head):]
    chunks = re.split(r"^(?=## )", rest, flags=re.M)
    prologue = chunks[0] if chunks and not chunks[0].startswith("## ") else ""
    sections = []
    for t in chunks:
        if not t.startswith("## "):
            continue
        headl, _, body = t.partition("\n")
        sections.append((headl[3:].strip(), body))
    return head, prologue, sections


def join_parts(head, prologue, sections):
    out = head + prologue
    if sections and not out.endswith("\n\n"):
        out = out.rstrip("\n") + "\n\n"
    for i, (n, c) in enumerate(sections):
        c = c.strip("\n")
        out += f"## {n}\n" + (c + "\n" if c else "") + ("\n" if i < len(sections) - 1 else "")
    return out


def sort_sections(sections, order):
    """The known sections in 1.22's order; the others, after, in their usual order."""
    known = [s for n in order for s in sections if s[0] == n]
    others = [s for s in sections if s[0] not in order]
    return known + others


def sect(sections, person_name):
    return next((c for n, c in sections if n == person_name), None)


def without(sections, *names):
    return [s for s in sections if s[0] not in names]


def put(sections, person_name, body):
    if any(n == person_name for n, _ in sections):
        return [(n, body if n == person_name else c) for n, c in sections]
    return sections + [(person_name, body)]


def header_key(text, key):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    v = re.search(r"^" + re.escape(key) + r":[ \t]*(.*)$", m.group(1), re.M)
    if not v:
        return None
    v = v.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v or None


# ---------- the transformations ----------
SENTENCE = re.compile(r"^(.+?[.!?])(\s+|$)(.*)$", re.S)
BLOCK_DATE = re.compile(r"^\s*(20\d\d-\d\d-\d\d)\s*[·:—-]")


def block_date(body):
    m = BLOCK_DATE.match((body or "").strip())
    return m.group(1) if m else ""


def template(t):
    """An unfilled template text («[Tres a cinco líneas…]»), which is not content."""
    return (t or "").strip().startswith("[")


def first_sentence(text):
    """The first sentence of a text, skipping the tables, headings and bullets in front; without prose, empty."""
    paragraphs = [x.strip() for x in re.split(r"\n\s*\n", (text or "").strip()) if x.strip()]
    prose = next((x for x in paragraphs if not re.match(r"^(\||#|[-*]\s|\d+[.)]\s|```)", x)), "")
    if not prose:
        return "", ""
    t = re.sub(r"\s*\n\s*", " ", prose)
    mf = SENTENCE.match(t)
    return (mf.group(1), mf.group(3).strip()) if mf else (t, "")


def bullets(body):
    """The bullets of a block, each on one line (the continuations are joined to the previous one)."""
    out = []
    for l in (body or "").split("\n"):
        t = l.strip()
        if not t:
            continue
        if re.match(r"^([-*]|\d+[.)])\s+", t):
            out.append(re.sub(r"^([-*]|\d+[.)])\s+", "", t))
        elif out:
            out[-1] += " " + t
        else:
            out.append(t)
    return out


def next_of(status_block):
    """The priorities hanging from «Siguiente» in an area's Estatus (indented below, or on the same line)."""
    out, inside = [], False
    for l in (status_block or "").split("\n"):
        m = re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?\s*(.*)$", l, re.I)
        if m:
            inside = True
            if m.group(1).strip():
                out.append(m.group(1).strip())
            continue
        if inside and re.match(r"^\s{2,}[-*]\s+", l):
            out.append(re.sub(r"^\s+[-*]\s+", "", l).strip()); continue
        if inside and l.strip():
            inside = False
    return out


def with_next(status_block, new_items):
    """Adds under «Siguiente» the priorities the Estatus does not have (by their text); creates the line if it is not there."""
    missing_list = [x for x in new_items if x and x not in (status_block or "")]
    if not missing_list:
        return status_block
    lines = (status_block or "").rstrip("\n").split("\n")
    idx = next((k for k, l in enumerate(lines) if re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?", l, re.I)), None)
    if idx is None:
        # after «Se completó» if it is there, otherwise after the first line
        idx = next((k for k, l in enumerate(lines) if re.match(r"^\s*[-*]\s*\**\s*Se completó", l, re.I)), 0)
        lines[idx + 1:idx + 1] = ["- **Siguiente:**"]
        idx += 1
    end_ = idx + 1
    while end_ < len(lines) and re.match(r"^\s{2,}[-*]\s+", lines[end_]):
        end_ += 1
    lines[end_:end_] = [f"  - {x}" for x in missing_list]
    return "\n".join(lines) + "\n"


def area_status(panorama, priorities, projects=()):
    """The area's Estatus from 1.21's Panorama and Prioridades ahora, plus one line per active project, without
    inventing anything: an unfilled template does not count."""
    lines = []
    p = (panorama or "").strip()
    if p and not template(p):
        m = re.match(r"^(20\d\d-\d\d-\d\d)\s*·\s*(.+)$", p, re.S)
        date_, text = (m.group(1), m.group(2).strip()) if m else (None, p)
        sentence, rest = first_sentence(text)
        lines.append((f"{date_} · " if date_ else "") + f"**{sentence}**" + (f" {rest}" if rest else ""))
    prios = [x for x in bullets(priorities) if not template(x)]
    if prios:
        lines.append("- **Siguiente:**")
        lines += [f"  - {x}" for x in prios]
    lines += [f"- `{slug}/`: {sentence}" for slug, sentence in projects if sentence]
    return "\n".join(lines)


def project_sentence(project_text):
    """A project's status sentence for the area's line: its Estatus's or «En corto»'s; without them, the first of «Estado
    actual». Empty if there is none or it is a template."""
    _, _, ss = split_sections(project_text or "")
    for n in ("Estatus", "En corto"):
        c = (sect(ss, n) or "").strip()
        if c and not template(c):
            l0 = c.split("\n")[0]
            l0 = re.sub(r"^20\d\d-\d\d-\d\d\s*[·:—-]\s*", "", l0).strip()
            return re.sub(r"\*\*(.+?)\*\*", r"\1", l0).strip()
    c = (sect(ss, "Estado actual") or "").strip()
    return "" if not c or template(c) else first_sentence(c)[0]


def most_recent(a, b):
    """Of two status blocks, the one with the newest date on its first line; on a tie or without dates, the first."""
    return b if block_date(b) > block_date(a) else a


def migrate_area(text, folder, changes, projects=()):
    """(new text, old block that goes to the workshop or None)."""
    head, prologue, ss = split_sections(text)
    pan, first_, st = sect(ss, "Panorama"), sect(ss, "Prioridades ahora"), sect(ss, "Estatus")
    apart = None
    if pan is not None or first_ is not None:
        new_st = area_status(pan, first_, projects)
        if st is None:
            ss = without(ss, "Panorama", "Prioridades ahora")
            if new_st:
                ss = put(ss, "Estatus", new_st + "\n")
            changes.append("Panorama y Prioridades ahora → Estatus")
        else:
            # there already was an Estatus (a 1.22 close on the unmigrated area, or a Panorama written later with 1.21):
            # the most recent stays, the missing priorities go into «Siguiente» and the other goes to the workshop
            wins = most_recent(st, new_st) if pan is not None and not template(pan) else st
            loses = new_st if wins is st else st
            wins = with_next(wins, [x for x in bullets(first_) if not template(x)] + next_of(loses))
            ss = without(ss, "Panorama", "Prioridades ahora")
            ss = put(ss, "Estatus", wins.rstrip("\n") + "\n")
            if loses and loses.strip() and loses.strip() != wins.strip():
                apart = loses
            changes.append("Panorama y Prioridades ahora fundidos en el Estatus" + (" (el bloque que no ganó, al taller)" if apart else ""))
    q = sect(ss, "Quién participa")
    if q is not None and re.search(r"^\s*[-*]?\s*\**\s*Due[ñn][oa]\s*\**\s*:", q, re.M):
        ss = put(ss, "Quién participa", re.sub(r"^(\s*[-*]?\s*\**\s*)Due[ñn][oa](\s*\**\s*:)", r"\1Responsable\2", q, flags=re.M))
        changes.append("Dueño → Responsable")
    pr = sect(ss, "Proyectos")
    if pr is not None:
        new = re.sub(r"(restringid[oa]\s*:\s*)due[ñn][oa](\s+)", r"\1responsable\2", pr, flags=re.I)
        current, out = None, []
        for l in new.split("\n"):
            m = re.match(r"^- `([^`/]+)/?`", l)
            if m:
                current = m.group(1)
            me = re.match(r"^(\s+- )([\w.-]+)( — )(.*?)(\s·\s*actualizado\s+20\d\d-\d\d-\d\d.*)?$", l)
            if current and me:
                f = folder / current / "entregables" / (me.group(2) + ".md")
                try:
                    t_ = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n") if f.is_file() else ""
                except OSError:
                    t_ = ""
                ap = header_key(t_, "aportacion") or header_key(t_, "afirma")
                if ap and ap != me.group(4).strip():
                    l = f"{me.group(1)}{me.group(2)}{me.group(3)}{ap}{me.group(5) or ''}"
            out.append(l)
        new = "\n".join(out)
        if new != pr:
            ss = put(ss, "Proyectos", new)
            changes.append("bloque Proyectos: «responsable» en los restringidos y la línea de los entregables desde su aportacion")
    ss2 = sort_sections(ss, ["Estatus", "Qué es", "Proyectos", "Quién participa"])
    if [n for n, _ in ss2] != [n for n, _ in ss]:
        changes.append("secciones en el orden de la 1.22")
    new = join_parts(head, prologue, ss2)
    return (new if changes else text), apart


def migrate_project(text, changes, move_status=True):
    """(new text, what goes to taller/estado-anterior.md or None). With move_status=False, «Estado actual» stays."""
    head, prologue, ss = split_sections(text)
    status = sect(ss, "Estado actual")
    short = sect(ss, "En corto")
    st = sect(ss, "Estatus")
    apart = []
    if short is not None:
        if st is None:
            ss = [("Estatus" if n == "En corto" else n, c) for n, c in ss]
            changes.append("En corto → Estatus")
        else:
            wins = most_recent(st, short)
            loses = short if wins is st else st
            ss = without(ss, "En corto")
            ss = put(ss, "Estatus", wins)
            if loses.strip():
                apart.append(("## Estatus que no ganó al fundir", loses))
            changes.append("En corto y Estatus fundidos (el más reciente se queda; el otro, al taller)")
    closed = re.search(r"Proyecto terminado el\s*(20\d\d-\d\d-\d\d)", status or "")
    st_txt = (sect(ss, "Estatus") or "").strip()
    act = header_key(text, "actualizado") or ""
    if closed and "Proyecto terminado el" not in st_txt:
        # a closed project said so in «Estado actual»: the Estatus says it finished and how it ended, and keeps what it
        # already had below; no workshop file is created
        f = closed.group(1)
        lines = st_txt.split("\n") if st_txt else []
        l0 = lines[0] if lines else ""
        date_ = block_date(l0) or f
        l0 = re.sub(r"^20\d\d-\d\d-\d\d\s*[·:—-]\s*", "", l0).strip()
        l0 = re.sub(r"\*\*(.+?)\*\*", r"\1", l0).strip()
        rest_status = re.sub(r"\s*\n\s*", " ", re.sub(r".*?Proyecto terminado el\s*20\d\d-\d\d-\d\d\.?\s*", "", (status or "").strip(), count=1, flags=re.S)).strip()
        how = l0 or first_sentence(rest_status)[0]
        first = f"{date_} · **Proyecto terminado el {f}.**" + (f" {how}" if how else "")
        ss = put(ss, "Estatus", "\n".join([first] + lines[1:]) + "\n")
        changes.append("«Proyecto terminado» pasa al Estatus")
        if move_status and status is not None:
            ss = without(ss, "Estado actual")
            changes.append("Estado actual resumido en el Estatus")
        status = None   # nothing goes to the workshop
    elif not st_txt and status is not None and status.strip() and not template(status):
        # without «En corto»: a minimal Estatus with the header's date and the status's first sentence, which was already public
        sentence, _ = first_sentence(status)
        ss = put(ss, "Estatus", (f"{act} · " if act else "") + f"**{sentence}**\n")
        changes.append("Estatus mínimo desde la primera frase de Estado actual")
    term = sect(ss, "Terminado significa")
    if term is not None:
        t = re.sub(r"\s*\n\s*", " ", term.strip())
        obj = (sect(ss, "Objetivo") or "").strip()
        if t and not template(t):
            obj = (obj + (" " if obj else "") + t).strip()
        ss = without(ss, "Terminado significa")
        ss = put(ss, "Objetivo", obj + "\n")
        changes.append("Terminado significa → segunda frase de Objetivo")
    al = sect(ss, "Alcance")
    if al is not None:
        n = re.sub(r"^(\s*[-*]?\s*\**\s*)S[íi](\s*\**\s*:)", r"\1Entra\2", al, flags=re.M)
        n = re.sub(r"(^|[.;]\s+|\s{2,})(\s*[-*]?\s*\**\s*)No(\s*\**\s*:)", r"\1\2No entra\3", n, flags=re.M)
        if n != al:
            ss = put(ss, "Alcance", n)
            changes.append("Alcance: Sí/No → Entra/No entra")
    q = sect(ss, "Quién participa")
    if q is not None:
        n = re.sub(r"^(\s*[-*]?\s*\**\s*)Due[ñn][oa](\s*\**\s*:)", r"\1Responsable\2", q, flags=re.M)
        n = re.sub(r"^\s*[-*]?\s*\**\s*Consumen esto\s*\**\s*:.*\n?", "", n, flags=re.M)
        if n != q:
            ss = put(ss, "Quién participa", n)
            changes.append("Quién participa: Responsable, sin Consumen esto")
    if status is not None and move_status:
        ss = without(ss, "Estado actual")
        changes.append("Estado actual → taller/estado-anterior.md")
        if status.strip():
            apart.insert(0, ("## Estado actual", status))
    ss2 = sort_sections(ss, ["Estatus", "Objetivo", "Alcance", "Siguientes pasos", "Quién participa"])
    if [n for n, _ in ss2] != [n for n, _ in ss]:
        changes.append("secciones en el orden de la 1.22")
    new = join_parts(head, prologue, ss2)
    new = rename_inventory(new)
    return (new if changes or new != text else text), (apart or None)


def rename_inventory(t):
    return re.sub(r"\b(fuentes|restringido)/enlaces\.md\b", r"\1/inventario.md", t)


def migrate_header(text):
    """«afirma:» → «aportacion:» and basado_en to fuentes/inventario.md, only inside the header."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return text
    c = m.group(1)
    n = re.sub(r"^afirma:", "aportacion:", c, flags=re.M) if not re.search(r"^aportacion:", c, re.M) else re.sub(r"^afirma:.*\n?", "", c, flags=re.M)
    n = rename_inventory(n)
    return text if n == c else f"---\n{n}\n---\n" + text[m.end():]


def columnas(header):
    n_ = [re.sub(r"[*_`]", "", x).strip().lower() for x in header]
    pos = lambda *ns: next((i for i, x in enumerate(n_) if x in ns), None)
    return {"resp": pos("responsable", "dueño", "dueno"), "dueno": pos("dueño", "dueno"), "cuenta": pos("cuenta"),
            "lee": pos("quién la lee", "quien la lee"), "acc": pos("acceso")}


def migrate_guide(text, changes):
    """Only the first table of «## Áreas»: «Dueño» → «Responsable» in the header and the «Acceso» column after «Quién la
    lee», which is left as it is (with «Restringida:» if it has it, for the 1.21 plugins)."""
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if not m:
        return text
    lines, col, out, in_table, table_done = m.group(1).split("\n"), None, [], False, False
    for l in lines:
        if not l.startswith("|") or table_done:
            if in_table and not l.startswith("|"):
                table_done = True
            out.append(l); continue
        in_table = True
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if re.match(r"^\|[\s:|-]+\|?\s*$", l):
            out.append(l if col is None or col["ok"] else "|" + "|".join(["---"] * col["n"]) + "|"); continue
        if col is None:
            cc = columnas(c)
            col = {"lee": cc["lee"], "ok": cc["acc"] is not None or cc["lee"] is None, "n": len(c) + (1 if cc["acc"] is None and cc["lee"] is not None else 0)}
            if cc["dueno"] is not None:
                c[cc["dueno"]] = "Responsable"; changes.append("guia.md: columna Dueño → Responsable")
            if cc["acc"] is None and cc["lee"] is not None:
                c.insert(cc["lee"] + 1, "Acceso"); changes.append("guia.md: columna Acceso")
            out.append("| " + " | ".join(c) + " |"); continue
        if not col["ok"] and col["lee"] is not None and len(c) > col["lee"]:
            c.insert(col["lee"] + 1, "Restringida" if restringida_celda(c[col["lee"]]) else "Abierta")
        out.append("| " + " | ".join(c) + " |")
    new = text[:m.start(1)] + "\n".join(out) + text[m.end(1):]
    n2 = rename_inventory(new)
    if n2 != new:
        changes.append("guia.md: enlaces.md → inventario.md")
    return n2


def with_entry_on_top(t, entry):
    entry = entry.strip() + "\n"
    if entry.strip() in t:
        return t
    m = re.search(r"^# .*\n", t, re.M)
    if m:
        i = m.end()
        rest = t[i:]
        j = re.search(r"^## ", rest, re.M)
        if j:
            prefacio = rest[:j.start()]
            prefacio = "\n" if not prefacio.strip() else prefacio.rstrip("\n") + "\n\n"
            return t[:i] + prefacio + entry + "\n" + rest[j.start():]
        return t[:i] + "\n" + entry + ("\n" + rest.lstrip("\n") if rest.strip() else "")
    return t.rstrip("\n") + "\n\n" + entry


def header_today(t, today):
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m:
        return t
    head = re.sub(r"^actualizado:.*$", f"actualizado: {today}", m.group(1), count=1, flags=re.M)
    return f"---\n{head}\n---\n" + t[m.end():]


def yaml_linea(t):
    """A line for a header key in double quotes: without line breaks and with the quotes escaped."""
    return re.sub(r"\s*\n\s*", " ", (t or "")).replace("\\", "\\\\").replace('"', '\\"')


def workshop_file(rel_p, title, act, blocks, person_name):
    """The workshop file that receives what leaves a live file: header, title and each block with its heading."""
    body = "\n\n".join(f"{enc}\n\n{txt.strip()}" for enc, txt in blocks)
    return (f"---\nestado: borrador\nactualizado: {act}\n"
            f"aportacion: \"{yaml_linea(f'Lo que {person_name} decía antes de la 1.22 y salió de él al migrar; lo que siga valiendo va al Estatus o a Alcance.')}\"\n"
            f"basado_en:\n  - {rel_p}/{person_name}\n---\n\n# {title}: lo anterior a la 1.22\n\n{body}\n")


class FileLock:
    """A per-file lock between processes of the same computer, the same one close.py uses."""
    def __init__(self, p):
        h = hashlib.sha1(str(pathlib.Path(p).resolve()).encode()).hexdigest()[:16]
        self.fpath = os.path.join(tempfile.gettempdir(), f"memoria-cerrar-{h}.lock")
        self.f = None
    def __enter__(self):
        try:
            import fcntl
            self.f = open(self.fpath, "a+")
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


def date_of(p):
    """When p changed on the computer (seconds). With a console, its file date; without a console (--sin-consola, on the
    copy), the one mirror.py recorded with device_list_dir, because the copy's is the fetch's; without a record, None."""
    if NO_CONSOLE:
        try:
            e = json.loads(pathlib.Path(str(ROOT_COPY).rstrip("/") + ".estado.json").read_text(encoding="utf-8"))
            r = e.get("registrados", {}).get(pathlib.Path(p).relative_to(ROOT_COPY).as_posix())
            return r["mtimeMs"] / 1000 if r else None
        except (OSError, ValueError, KeyError):
            return None
    try:
        return pathlib.Path(p).stat().st_mtime
    except OSError:
        return None
NO_CONSOLE, ROOT_COPY = False, None


# ---------- main ----------
def root_in_console(fpath):
    """The root in this console (1.25.3): the path as it is if it has guia.md; otherwise the folder of $HOME/mnt named like
    its last segment or «<parent>--<segment>», with guia.md, if there is exactly one. Like open.py and the board."""
    p = pathlib.Path(fpath)
    if (p / "guia.md").exists():
        return p
    mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    c = [d for d in (sorted(mnt.glob("*")) if mnt.is_dir() else []) if (d.name == p.name or d.name.endswith("--" + p.name)) and (d / "guia.md").exists()]
    return c[0] if len(c) == 1 else p



# ---------- the people: «Quién es quién» (1.26) ----------
# 1.25 reads both forms; 1.26 moves a root to the new one (shared-memory/plugin-memoria/entregables/registro-de-personas.md,
# 3.5 and 3.6). The rule that rules: nobody loses writing or reading. Before writing, who writes in each area, in guia.md
# and in each project is computed with the old form and with the new one, with the same functions as the session
# (context_core), and if somebody loses it guia.md is not migrated and it says what and where. «Quién la lee» is not
# touched until 1.27: a 1.19–1.21 plugin reads what is restricted there (1.26's review). An account without a known name
# does not let guia.md be migrated until it is given with --nombres (or «correo=?» to leave it «? · correo», which keeps
# its writing).

NAME_EMAIL = re.compile(r"([^,;(:|\n`*—–]+?)\s*\(\s*(" + CORREO.pattern + r")\s*\)")
PERSON_LINE = re.compile(r"^\s*[-*]?\s*\**\s*(?:colabora[n]?|responsable|due[ñn][oa])\s*\**\s*:", re.I)


def _areas_table(guide):
    """(header, [(line index in the section, cells)], the section's match) of the first table of «## Áreas»."""
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", guide, re.M | re.S)
    head, rows, started = None, [], False
    for i, l in enumerate((m.group(1) if m else "").split("\n")):
        if not l.startswith("|"):
            if started:
                break
            continue
        started = True
        if re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if head is None:
            head = c
        else:
            rows.append((i, c))
    return head, rows, m


def _who_answers(guide):
    m = re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", guide, re.M | re.S)
    return m.group(1) if m else ""


def _who_takes_part(text):
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", text or "", re.M | re.S)
    return m.group(1) if m else ""


def migrated_people(guide):
    """The guide already has «Quién es quién» and its table, «Colabora»: the people are in the 1.25 form."""
    head = _areas_table(guide)[0] or []
    return registro_personas(guide)["hay"] and not any(re.sub(r"[*_`]", "", x).strip().lower() == "cuenta" for x in head)


def writers(guide, projects):
    """Who writes, as the session and the board read it: per area (owner, collaborators, restricted), the common context
    and each project ({rel: accounts of its «Colabora:»})."""
    reg = registro_personas(guide)
    head, rows, _ = _areas_table(guide)
    areas = {}
    for _, c in rows:
        r, co, _ = fila_cuentas(head, c, reg)
        areas[c[0].strip("`").rstrip("/")] = (frozenset(r), frozenset(co), area_restringida(c, head))
    ctx = next((l for l in _who_answers(guide).split("\n") if l.strip().lower().lstrip("-* ").startswith("contexto común")), "")
    ctx_c = set(cuentas_contexto(ctx, reg))
    if not ctx_c and not reg["hay"]:
        # like open.py in the old form: without an account in parentheses, that of the areas whose owner has the same name
        n_ = clave_nombre(nombre_contexto(ctx))
        cc = columnas(head or [])
        for _, c in rows:
            if n_ and cc["resp"] is not None and cc["resp"] < len(c) and clave_nombre(c[cc["resp"]]) == n_:
                ctx_c |= set(fila_cuentas(head, c, reg)[0])
    return {"areas": areas, "contexto": frozenset(ctx_c),
            "proyectos": {rel: frozenset(colaboran_en(_who_takes_part(tp), reg if reg["hay"] else None)) for rel, tp in projects.items()}}


def _nuance(cell):
    """The parentheses of a Responsable cell that are not an account: «(de forma interina…)», «(Interino)», «(colabora X)»."""
    return [x for x in re.findall(r"\(([^)]*)\)", cell or "") if not CORREO.fullmatch(x.strip().lower())]


def register_from(guide, projects, names):
    """The register that comes from the old form: [[name or «?», [accounts], Drive account or "", [aliases], without
    account]], in the order they appear, and the warnings. An account's name comes from its row's owner (if the row
    carries a single name and a single account before «colabora:»), from that cell's «(colabora Name, Name)» paired in
    order with the accounts after «colabora:», from «Name (e-mail)» in «Quién responde por qué» and in the projects'
    «Colabora:», or from --nombres. A loose e-mail in a «Colabora:» also comes in, so that its name is asked. Two
    spellings for one account give «?» and are asked; with --nombres, the one not chosen stays as «también:»."""
    from_, order, warnings = {}, [], []
    def ver(c):
        c = c.lower()
        if c not in order:
            order.append(c)
        return c
    def par(n, c, where):
        n = re.sub(r"[*_`]", "", n).strip(" :-—–")
        n = n if re.search(r"(?:^|\s)[A-ZÁÉÍÓÚÑ]\.$", n) else n.rstrip(" .")   # «Dani P.» keeps its period
        if n and not CORREO.search(n) and not re.search(r"\s(?:y|e)\s|,", n):
            from_.setdefault(ver(c), {}).setdefault(clave_nombre(n), (n, where))
    head, rows, _ = _areas_table(guide)
    cc = columnas(head or [])
    without_account = []
    for _, c in rows:
        if cc["cuenta"] is None or cc["cuenta"] >= len(c):
            continue
        before, after, _ = cuentas(c[cc["cuenta"]])
        parts_ = PALABRA_COLABORA.split(c[cc["cuenta"]], maxsplit=1)
        order_d = list(dict.fromkeys(x.lower() for x in CORREO.findall(parts_[1]))) if len(parts_) > 1 else []
        for x in sorted(before) + order_d:
            ver(x)
        owner = c[cc["resp"]] if cc["resp"] is not None and cc["resp"] < len(c) else ""
        cleaned = re.sub(r"\s*\([^)]*\)", "", owner).strip()
        if len(before) == 1:
            par(cleaned, next(iter(before)), f"responsable de {c[0]}")
        elif not before and cleaned and not CORREO.search(cleaned) and not re.search(r"\s(?:y|e)\s|,", cleaned):
            without_account.append(cleaned)
        for mz in _nuance(owner):
            mm = re.match(r"^\s*colabora[n]?\s*:?\s*(.+)$", mz, re.I)
            if mm:
                ns = [x.strip(" .") for x in re.split(r",|\s+y\s+|\s+e\s+", mm.group(1)) if x.strip(" .")]
                if len(ns) == len(order_d):
                    for n_, c_ in zip(ns, order_d):
                        par(n_, c_, f"«(colabora …)» de {c[0]}")
    drive = {}
    for l in _who_answers(guide).split("\n"):
        s = l.strip().lstrip("-* ")
        if re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
            for stretch in re.split(r"[,;·]|\s+y\s+", s.split(":", 1)[1].lower()):
                cs = CORREO.findall(stretch)
                if len(cs) == 2:
                    drive[ver(cs[0])] = cs[1]
                elif stretch.strip():
                    warnings.append(f"«En Drive:» no se entiende en «{stretch.strip()[:60]}»: esa cuenta de Drive no pasa al registro")
            continue
        if re.match(r"^\**\s*servidor\s*\**\s*:", s, re.I):
            continue   # the server's account (1.26.1) is not a person: it does not go to «Quién es quién»
        cs = CORREO.findall(s.lower())
        if len(cs) == 1 and ":" in s:
            par(nombre_contexto(s), ver(cs[0]), "Quién responde por qué")
    for rel, tp in sorted(projects.items()):
        for l in _who_takes_part(tp).split("\n"):
            if PERSON_LINE.match(l):
                rest = l.split(":", 1)[1]
                for n, c in NAME_EMAIL.findall(rest):
                    par(n, c, rel)
                for c in CORREO.findall(NAME_EMAIL.sub("", rest)):
                    ver(c)
    chosen = {c: n for c, n in (names or {}).items()}
    people, by_name = [], {}
    for c in order:
        ns = from_.get(c, {})
        if c in chosen:
            n = chosen[c]
            alias = [v[0] for k, v in ns.items() if n != "?" and k != clave_nombre(n)]
        else:
            if len(ns) > 1:
                warnings.append(f"{c} sale con dos nombres ({', '.join(f'«{n}» en {d}' for n, d in ns.values())}): queda «?» hasta que digas cuál; el otro quedará como «también:»")
            n = next(iter(ns.values()))[0] if len(ns) == 1 else "?"
            alias = []
        k = clave_nombre(n) if n != "?" else None
        if k and k in by_name:
            by_name[k][1].append(c)   # the same person with two accounts
            by_name[k][3] += [a for a in alias if a not in by_name[k][3]]
        else:
            p_ = [n, [c], "", alias, False]
            people.append(p_)
            if k:
                by_name[k] = p_
    for p_ in people:
        p_[2] = next((drive[c] for c in p_[1] if c in drive and drive[c] not in p_[1]), "")
    for n in without_account:
        if clave_nombre(n) not in by_name:
            people.append([n, [], "", [], True]); by_name[clave_nombre(n)] = people[-1]
            warnings.append(f"«{n}» es responsable de un área sin cuenta: entra como «sin cuenta» y no escribe, como hasta ahora; si escribe alguien por ella, su línea lleva «registra: Nombre»")
    return people, warnings


def missing_names(people, names):
    return [c for n, cs, *_ in people if n == "?" for c in cs if (names or {}).get(c) != "?"]


def register_lines(people):
    out = []
    for n, cs, d, alias, without in people:
        fields = [n] + cs + (["sin cuenta"] if without else []) + ([f"en Drive: {d}"] if d else []) + ([f"también: {', '.join(alias)}"] if alias else [])
        out.append("- " + " · ".join(fields) + "\n")
    return "".join(out)


AREAS_PARAGRAPH = ("Responsable y Colabora llevan nombres de «Quién es quién», donde está la cuenta con la que cada persona trabaja con la IA: "
                 "es lo que permite comprobar quién escribe en cada área.")


def guide_with_people(guide, people):
    """guia.md in the 1.25 form, or None if it has no areas table: «Quién es quién» before «Cómo conectarte», the
    «Cuenta» column becomes «Colabora» with names, the owner's nuance goes to «Qué es» (and if there is no «Qué es», the
    owner stays as it was), the paragraph below the table that explained «Cuenta» says where it is now, and the e-mails
    of «Quién responde por qué» and the «En Drive:» line go. «Quién la lee» is not touched. At the end, «Versión mínima
    del plugin»."""
    nombre_de_ = {c: n for n, cs, *_ in people for c in cs if n != "?"}
    head, rows, m = _areas_table(guide)
    if m is None or head is None:
        return None
    cc = columnas(head)
    lines = m.group(1).split("\n")
    i_que = next((i for i, x in enumerate(head) if re.sub(r"[*_`]", "", x).strip().lower() in ("qué es", "que es")), None)
    if cc["cuenta"] is not None:
        hdr = next(i for i, l in enumerate(lines) if l.startswith("|"))
        head2 = list(head); head2[cc["cuenta"]] = "Colabora"
        lines[hdr] = "| " + " | ".join(head2) + " |"
        for i, c in rows:
            c = list(c)
            new_files = []
            if cc["cuenta"] < len(c):
                parts_ = PALABRA_COLABORA.split(c[cc["cuenta"]], maxsplit=1)
                order_ = list(dict.fromkeys(x.lower() for x in CORREO.findall(parts_[1]))) if len(parts_) > 1 else []
                new_files = [nombre_de_.get(x, x) for x in order_]
                c[cc["cuenta"]] = ", ".join(new_files)
            if cc["resp"] is not None and cc["resp"] < len(c):
                mz = _nuance(c[cc["resp"]])
                cleaned = re.sub(r"\s*\([^)]*\)", "", c[cc["resp"]]).strip()
                # «(colabora X)» is already in Colabora if its names are the same; the rest goes to «Qué es»
                rest = [x for x in mz if not (re.match(r"^\s*colabora", x, re.I) and all(
                    any(clave_nombre(y) == clave_nombre(n_) for y in new_files) for n_ in re.split(r",|\s+y\s+|\s+e\s+", re.sub(r"^\s*colabora[n]?\s*:?", "", x, flags=re.I)) if n_.strip()))]
                if not rest:
                    c[cc["resp"]] = cleaned
                elif i_que is not None and i_que < len(c):
                    c[i_que] = c[i_que].rstrip(" .") + " (" + "; ".join(rest) + ")"
                    c[cc["resp"]] = cleaned
            lines[i] = "| " + " | ".join(c) + " |"
    # the paragraph that explained the «Cuenta» column (in the 1.22–1.24 templates, split over several lines): whole
    out, skip = [], False
    for l in lines:
        if skip:
            if not l.strip() or l.startswith(("|", "#")):
                skip = False
                out.append(l)
            continue
        if re.match(r"^\s*(?:La cuenta es\b|La columna «?Cuenta»?)", l):
            out.append(AREAS_PARAGRAPH); skip = True; continue
        out.append(l)
    t = guide[:m.start(1)] + "\n".join(out) + guide[m.end(1):]
    mq = re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", t, re.M | re.S)
    if mq:
        out = []
        for l in mq.group(1).split("\n"):
            s = l.strip().lstrip("-* ")
            if re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
                continue
            l = NAME_EMAIL.sub(lambda x: x.group(1) if clave_nombre(nombre_de_.get(x.group(2).lower(), "")) == clave_nombre(x.group(1)) else x.group(0), l)
            out.append(l)
        t = t[:mq.start(1)] + "\n".join(out) + t[mq.end(1):]
    if not registro_personas(t)["hay"]:
        sect_ = "## Quién es quién\n" + register_lines(people) + "\n"
        mc = re.search(r"^##\s+(Cómo conectarte|Versión del método)\s*$", t, re.M)
        t = (t[:mc.start()] + sect_ + t[mc.start():]) if mc else (t.rstrip("\n") + "\n\n" + sect_)
    return with_minimum_version(t)


def with_minimum_version(t):
    """guia.md with this structure's «Versión mínima del plugin»: if it already asks for that one or a newer one, as it is;
    if it asks for an older one or cannot be read, the section is rewritten; if there is none, at the end. It reads like
    the gate (context_core.minimum)."""
    declared, v = minimum_plugin_version(t)
    if declared and v is not None and v >= tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split(".")):
        return t
    if declared:
        heads = list(re.finditer(r"^[ \t]*#{1,6}[ \t]*(.*?)[ \t#]*$", t, re.M))
        for i, h in enumerate(heads):
            if minimum_plugin_version(h.group(0) + "\n1.0.0\n")[0]:
                end_ = heads[i + 1].start() if i + 1 < len(heads) else len(t)
                return t[:h.start()] + seccion_minima() + ("\n" if t[end_:].strip() else "") + t[end_:]
    return t.rstrip("\n") + "\n\n" + seccion_minima()


def project_with_people(tp, reg):
    """In a proyecto.md's «Quién participa», «Name (e-mail)» becomes «Name» when the register gives that e-mail to that
    name or to one of its «también:» (then with the register's name), and a loose e-mail becomes its name; a provisional
    entry (somebody not in the register) stays."""
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", tp or "", re.M | re.S)
    if not m or not reg["hay"]:
        return tp
    def is_theirs(p_, n):
        return p_ and p_["nombre"] != "?" and clave_nombre(n) in {clave_nombre(x) for x in [p_["nombre"]] + list(p_.get("alias") or [])}
    def clean(l):
        if not PERSON_LINE.match(l):
            return l
        et, rest = l.split(":", 1)
        def nc(x):
            p_ = reg["cuenta"].get(x.group(2).lower())
            if not is_theirs(p_, x.group(1)):
                return x.group(0)
            pre = re.match(r"^\s*", x.group(1)).group(0)
            return pre + p_["nombre"]
        rest = NAME_EMAIL.sub(nc, rest)
        def loose(x):
            p_ = reg["cuenta"].get(x.group(0).lower())
            return p_["nombre"] if p_ and p_["nombre"] != "?" else x.group(0)
        rest = re.sub(r"(?<![(\w.+'-])" + CORREO.pattern + r"(?!\s*\))", loose, rest)
        return et + ":" + rest
    body = "\n".join(clean(l) for l in m.group(1).split("\n"))
    return tp[:m.start(1)] + body + tp[m.end(1):]


def area_with_people(ta, reg):
    """(area.md, warnings): «Quién participa» without the «Responsable:», «Dueño:» or «Colabora:» lines that only say
    names of the register, with a line that says where they are; what follows the name after a period («Consumen esta
    área…») stays as its own line. A line with something more (a parenthesis, an outside person, an attached sentence)
    stays whole and is warned of: nothing is lost."""
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", ta or "", re.M | re.S)
    if not m or not personas_en_area(ta):
        return ta, []
    rest, warnings, removed = [], [], 0
    for l in m.group(1).split("\n"):
        if not PERSON_LINE.match(l):
            rest.append(l); continue
        tail = re.split(r"(?<=[^\s.]{2})\.\s+(?=[A-ZÁÉÍÓÚÑ¿«`])", l.split(":", 1)[1].strip(), maxsplit=1)
        names_ = [x.strip(" .*") for x in re.split(r"[,;]", tail[0]) if x.strip(" .*")]
        if names_ and all(persona(n_, reg) is not None for n_ in names_) and "(" not in tail[0]:
            removed += 1
            if len(tail) > 1 and tail[1].strip():
                rest.append(tail[1].strip())
        else:
            rest.append(l)
            warnings.append(f"«{l.strip()[:80]}» lleva algo más que nombres de «Quién es quién»: se queda como está")
    if not removed:
        return ta, warnings
    body = "Responsable y colaboradores: en la tabla de áreas de guia.md.\n" + "\n".join(rest).strip("\n")
    end_ = ta[m.end(1):]
    return (ta[:m.start(1)] + body.rstrip("\n") + "\n" + ("\n" + end_.lstrip("\n") if end_.strip() else "")), warnings


def differences(before, after):
    """(loses, wins): what would change about who writes. An account that wins writing in a project because its
    «Colabora:» named it without an e-mail and now the register recognizes it goes in «wins»: it is what the line meant,
    and it is said. Losing, never."""
    loses, wins = [], []
    for s, (r, co, rs) in before["areas"].items():
        r2, co2, rs2 = after["areas"].get(s, (frozenset(), frozenset(), True))
        if r != r2 or co != co2:
            loses.append(f"{s}: escribe {', '.join(sorted(r | co)) or 'nadie'} y pasaría a {', '.join(sorted(r2 | co2)) or 'nadie'} (su fila de la tabla de áreas)")
        if rs != rs2:
            loses.append(f"{s}: pasaría de {'restringida' if rs else 'abierta'} a {'restringida' if rs2 else 'abierta'}")
    if before["contexto"] != after["contexto"]:
        loses.append(f"contexto común: {', '.join(sorted(before['contexto'])) or 'nadie'} pasaría a {', '.join(sorted(after['contexto'])) or 'nadie'} («Contexto común» de guia.md)")
    for rel, a in before["proyectos"].items():
        d = after["proyectos"].get(rel, frozenset())
        if a - d:
            loses.append(f"{rel}: dejarían de colaborar {', '.join(sorted(a - d))} (su línea «Colabora:» de proyecto.md)")
        if d - a:
            wins.append(f"{rel}: «Colabora:» nombraba sin su correo a quien ahora el registro reconoce ({', '.join(sorted(d - a))}): pasa a colaborar")
    return loses, wins


def lagging(root, today, n_days, exclude):
    """[(name, version)] of those who closed a session in some project in the last `n_days` days with a plugin older than
    the current structure, by their last «Sesión de: Nombre · plugin X.Y.Z». The entries that are not sessions
    («(migracion)», «(tarea)», «(tablero)», «(mantenimiento)») do not count, nor the server's (it has no plugin), and the
    name is cut at the first comma. Only the start of each sesiones.md is looked at, where the recent entries are. It also
    returns whether any was missing (without a console, the copy)."""
    since = (datetime.date.fromisoformat(today) - datetime.timedelta(days=n_days)).isoformat()
    minimum_v = tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split("."))
    last, missing_list = {}, 0
    for pm in sorted(root.glob("*/*/proyecto.md")):
        try:
            with open(pm.parent / "sesiones.md", encoding="utf-8-sig", errors="replace") as f_:
                txt = f_.read(16384)
        except OSError:
            missing_list += 1; continue
        for m in re.finditer(r"^## (20\d\d-\d\d-\d\d)([^\n]*)\n(.*?)(?=^## |\Z)", txt, re.M | re.S):
            if m.group(1) < since:
                break
            if not es_sesion(m.group(2)):   # neither migrations, nor tasks, nor the board, nor the maintenance (1.26.8)
                continue
            s = re.search(r"^Sesi[oó]n de:\s*(.+?)\s+·\s+plugin\s+(\d+(?:\.\d+)+)", m.group(3), re.M)
            if s:
                n = s.group(1).split(",")[0].strip()
                if n not in last or m.group(1) > last[n][0]:
                    last[n] = (m.group(1), s.group(2))
    return sorted((n, v) for n, (f, v) in last.items() if n not in exclude and tuple(int(x) for x in v.split(".")) < minimum_v), missing_list



def main(argv):
    if len(argv) < 2 or "--cuenta" not in argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    root = pathlib.Path(argv[1]) if "--sin-consola" in argv else root_in_console(argv[1])
    global NO_CONSOLE, ROOT_COPY
    NO_CONSOLE, ROOT_COPY = "--sin-consola" in argv, root
    if not (root / "guia.md").is_file():
        print("La raíz es la carpeta con guia.md y metodo.md.", file=sys.stderr)
        return 2
    op = lambda k, d=None: argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    account = (op("--cuenta") or "").strip().lower()
    plan = "--plan" in argv
    version = op("--plugin", "1.22")
    tz = time_zone(root)
    today = datetime.datetime.now(tz).date().isoformat()

    guide, _ = read_file(root / "guia.md")
    # the root's minimum plugin version (1.26): below it, not even the migration writes (1.26's review)
    _can, _minimum, _reason = puerta_de_escritura(THIS_PLUGIN, guide)
    if not _can:
        print(json.dumps({"error": _reason, "solo_lectura": True, "version_minima": _minimum, "plugin": THIS_PLUGIN}, ensure_ascii=False))
        return 6
    reg_ = registro_personas(guide)
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", guide, re.M | re.S)
    areas, col = [], None
    for l in (m.group(1) if m else "").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            if col is not None and not l.startswith("|"):
                break   # only the section's first table
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if col is None:
            cc = columnas(c); head_ = c
            col = {"resp": cc["resp"] if cc["resp"] is not None else 2, "cuenta": cc["cuenta"] if cc["cuenta"] is not None else 3}
            continue
        if len(c) > max(col.values()):
            # restricted with open.py's rule, from context_core (above): «Acceso» if there is one; otherwise, or if it says neither
            # Abierta nor Restringida, restricted with «Colabora» (1.25) and otherwise «Quién la lee». Until 1.25.2 the «Colabora» part was missing here
            restr = area_restringida(c, head_)
            _fc = fila_cuentas(head_, c, reg_)
            areas.append({"slug": c[0].strip("`").rstrip("/"), "nombre": re.sub(r"\s*\([^)]*\)", "", c[col["resp"]]).strip(),
                          "responsables": _fc[0], "colaboran": _fc[1], "restringida": restr})
    ctx = ""
    for l in (re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", guide, re.M | re.S) or [None, ""])[1].split("\n"):
        if l.strip().lower().lstrip("-* ").startswith("contexto común"):
            ctx = l
    # like open.py: the account in parentheses in «Contexto común»; without it, that of the areas whose owner has the same name
    context_account = cuentas_contexto(ctx, reg_)
    nombre_ctx = re.sub(r"\s*\([^)]*\)", "", ctx.split(":", 1)[-1]).strip().rstrip(".").strip().lower()
    is_owner = account in context_account or (not context_account and bool(nombre_ctx) and any(account in a["responsables"] and a["nombre"].lower() == nombre_ctx for a in areas))
    own = [a for a in areas if account in a["responsables"]]
    person_name = op("--nombre") or nombre_de(account, reg_) or (own[0]["nombre"] if own else account)
    # the context owner migrates every area with a folder, also other owners' and the restricted ones (1.22.1): they
    # administer the folder and own it on Drive, and the worst that can happen is that something stays unmigrated
    def foreign_reason(a):
        return "sin carpeta en esta computadora" if not (root / a["slug"]).is_dir() else None
    mine = [a for a in areas if (account in a["responsables"] and (root / a["slug"]).is_dir()) or (is_owner and account not in a["responsables"] and not foreign_reason(a))]
    output = {"plan": plan, "hoy": today, "conflictos": [], "fallidos": [], "entradas": [], "resumen": {},
              "areas": [a["slug"] for a in mine], "ajenas": [a["slug"] for a in mine if account not in a["responsables"]],
              "guia": False, "pendientes": [{"area": a["slug"], "motivo": foreign_reason(a) if is_owner else "de otra cuenta: la migra su responsable"}
                                           for a in areas if a not in mine and account not in a["responsables"]],
              "nuevos": [], "renombrados": [], "archivos": {}}
    # what will be written: each entry is (relative path, function text→new text, or whole text if it is new)
    # the order matters: workshop before proyecto.md, and the log entry at the end
    tasks = []

    def note(rel, changes):
        if changes:
            output["archivos"][rel] = changes

    if is_owner:
        changes = []
        new = migrate_guide(guide, changes)
        if new != guide:
            output["guia"] = True; note("guia.md", changes)
            tasks.append(("guia.md", lambda t: migrate_guide(t, [])))

    for a in mine:
        folder = root / a["slug"]
        if not folder.is_dir():
            continue
        try:
            projects = sorted(d for d in folder.iterdir() if d.is_dir() and not d.name.startswith(".") and (d / "proyecto.md").is_file())
        except OSError as ex:
            output["fallidos"].append({"ruta": a["slug"], "motivo": str(ex)}); continue
        # the projects declared restricted in the area's index carry no line in its Estatus (contract, section 2)
        try:
            ta0, _ = read_file(folder / "area.md")
        except (OSError, UnicodeDecodeError):
            ta0 = ""
        restricted = set(re.findall(r"^- `([^`/]+)/?`\s*[—–:-]?\s*[\W_]*restringid[oa]\b", sect(split_sections(ta0)[2], "Proyectos") or "", re.M | re.I))
        sentences, project_area = [], []
        foreign = account not in a["responsables"]
        in_use = []
        for d in projects:
            rel_p = d.relative_to(root).as_posix()
            done = []
            try:
                tp, _ = read_file(d / "proyecto.md")
            except (OSError, UnicodeDecodeError) as ex:
                output["fallidos"].append({"ruta": rel_p + "/proyecto.md", "motivo": str(ex)}); continue
            # the lock only works on this computer: in another owner's area, a project somebody touched less than IN_USE_MIN
            # minutes ago may be open on another machine, and it is left for the next opening (1.22.2).
            # Only if it still has something to migrate: what is already migrated (also by this same migration a moment
            # ago) is not touched and does not hold back; and the date must be past: a future one is a clock off, said apart
            if foreign and (old_markers(tp[len(split_sections(tp)[0]):], "proyecto") or any((d / f).is_file() for f in OLD_FILES)):
                recent, future = [], []
                for n in ("proyecto.md", "sesiones.md"):
                    t = date_of(d / n)
                    if t is None:
                        continue
                    if t > time.time() + 60:
                        future.append(n)
                    elif time.time() - t < IN_USE_MIN * 60:
                        recent.append(n)
                if recent or future:
                    in_use.append(f"{d.name} ({', '.join(recent)}: cambió hace menos de {IN_USE_MIN} minutos)" if recent
                                  else f"{d.name} ({', '.join(future)}: su fecha está en el futuro, un reloj desfasado)")
                    continue
            dest = d / "taller" / "estado-anterior.md"
            move = not dest.exists()
            changes = []
            new, apart = migrate_project(tp, changes, move_status=move)
            if not move and sect(split_sections(tp)[2], "Estado actual") is not None:
                output["conflictos"].append({"ruta": rel_p + "/taller/estado-anterior.md", "motivo": "ya existía: «Estado actual» se queda en proyecto.md; lo demás se migró"})
            if new != tp:
                note(rel_p + "/proyecto.md", changes); done += changes
                workshop_rel = None
                if apart:
                    act = header_key(tp, "actualizado") or today
                    title = (re.search(r"^# (.+)$", tp, re.M) or [None, d.name])[1]
                    workshop_rel = rel_p + "/taller/estado-anterior.md"
                    tasks.append((workshop_rel, workshop_file(rel_p, title, act, apart, "proyecto.md"))); output["nuevos"].append(workshop_rel)
                tasks.append((rel_p + "/proyecto.md", (lambda mv: (lambda t: migrate_project(t, [], move_status=mv)[0]))(move), workshop_rel))
                project_area.append(rel_p + "/proyecto.md")
            if not closed_on(tp) and d.name not in restricted:
                fr = project_sentence(new)
                if fr:
                    sentences.append((d.name, fr))
            for sub in ("fuentes", "restringido"):
                v, n_ = d / sub / "enlaces.md", d / sub / "inventario.md"
                if v.is_file():
                    if n_.exists():
                        output["conflictos"].append({"ruta": f"{rel_p}/{sub}/enlaces.md", "motivo": "ya hay un inventario.md al lado: no se pisa; juntarlos a mano"})
                    else:
                        output["renombrados"].append([f"{rel_p}/{sub}/enlaces.md", f"{rel_p}/{sub}/inventario.md"]); done.append("inventario")
            for sub in ("entregables", "taller"):
                for dp, dn, fn in os.walk(d / sub):
                    dn[:] = [x for x in dn if not x.startswith(".")]
                    for f in fn:
                        if not f.endswith(".md") or f.startswith("."):
                            continue
                        p = pathlib.Path(dp) / f
                        rel = p.relative_to(root).as_posix()
                        try:
                            t, _ = read_file(p)
                        except (OSError, UnicodeDecodeError) as ex:
                            output["fallidos"].append({"ruta": rel, "motivo": str(ex)}); continue
                        if migrate_header(t) != t:
                            note(rel, ["cabecera: afirma → aportacion, basado_en a inventario.md"]); done.append("cabecera")
                            tasks.append((rel, migrate_header))
            if done:
                entry = (f"## {today} (migracion)\nTema: la estructura del método pasa a la de la 1.22.\n"
                           f"Avances: secciones, claves y archivos renombrados por el plugin, sin cambiar contenido"
                           + ("; lo que salió de proyecto.md quedó en taller/estado-anterior.md" if any(k == rel_p + "/taller/estado-anterior.md" for k, *_ in tasks) else "")
                           + f".\nSesión de: {person_name}" + ("" if account in a["responsables"] else f", responsable de contexto, por {a['nombre'] or 'el responsable del área'}")
                           + f" · plugin {version}" + (" · sin consola" if "--sin-consola" in argv else ""))
                # the entry says it was migrated: only if proyecto.md was written (otherwise it was not migrated and is not recorded)
                tasks.append((rel_p + "/sesiones.md#entrada", entry, [rel_p + "/proyecto.md"] if rel_p + "/proyecto.md" in output["archivos"] else None))
        pa = folder / "area.md"
        if in_use:
            # without all its projects, area.md is not migrated: the question comes back and the next opening completes what is missing
            output["pendientes"].append({"area": a["slug"], "motivo": f"en uso: {'; '.join(in_use)}; puede estar en sesión en otra computadora y se completa en la siguiente apertura"})
            output["areas"].remove(a["slug"]); output["ajenas"].remove(a["slug"])
        if pa.is_file() and not in_use:
            try:
                ta, _ = read_file(pa)
            except (OSError, UnicodeDecodeError) as ex:
                output["fallidos"].append({"ruta": a["slug"] + "/area.md", "motivo": str(ex)}); continue
            changes = []
            new, apart = migrate_area(ta, folder, changes, sentences)
            if new != ta:
                note(a["slug"] + "/area.md", changes)
                workshop_rel = None
                if apart:
                    # the block that did not win goes to the workshop of the area's first project: the area has no workshop of its own
                    if projects:
                        dp0 = projects[0]
                        workshop_rel = dp0.relative_to(root).as_posix() + "/taller/estatus-anterior-del-area.md"
                        if (root / workshop_rel).exists():
                            output["conflictos"].append({"ruta": workshop_rel, "motivo": "ya existía: el bloque de estatus que no ganó no se guardó"}); workshop_rel = None
                        else:
                            tasks.append((workshop_rel, workshop_file(a["slug"], a["slug"], header_key(ta, "actualizado") or today, [("## Estatus del área que no ganó al fundir", apart)], "area.md"))); output["nuevos"].append(workshop_rel)
                    else:
                        output["conflictos"].append({"ruta": a["slug"] + "/area.md", "motivo": "había dos bloques de estatus y el área no tiene proyectos donde guardar el que no ganó"})
                # area.md, which the opening uses to take the area as migrated, goes at the end and only if all its projects
                # were written: a project that failed leaves the area in the old structure and the question comes back
                tasks.append((a["slug"] + "/area.md", (lambda cp, fr: (lambda t: migrate_area(t, cp, [], fr)[0]))(folder, sentences), ([workshop_rel] if workshop_rel else []) + project_area))

    # --- the people (1.26): «Quién es quién» ---
    names = {}
    for par_ in (op("--nombres") or "").split(","):
        if "=" in par_:
            c_, n_ = par_.split("=", 1)
            if CORREO.fullmatch(c_.strip().lower()) and n_.strip():
                names[c_.strip().lower()] = n_.strip()
    sp = {"migrada": migrated_people(guide)}
    new_reg = None
    all_projects = {}
    mine_slugs = {a["slug"] for a in mine}

    def foreign_in_use(rel_p):
        """A project of another owner touched less than IN_USE_MIN minutes ago: it may be in a session on another computer."""
        d = root / rel_p
        for n in ("proyecto.md", "sesiones.md"):
            t_ = date_of(d / n)
            if t_ is not None and (t_ > time.time() + 60 or time.time() - t_ < IN_USE_MIN * 60):
                return True
        return False

    if "--personas" in argv:
        for a in areas:
            try:
                ds = sorted(d for d in (root / a["slug"]).iterdir() if d.is_dir() and not d.name.startswith(".") and (d / "proyecto.md").is_file())
            except OSError:
                continue
            for d in ds:
                try:
                    all_projects[d.relative_to(root).as_posix()] = read_file(d / "proyecto.md")[0]
                except (OSError, UnicodeDecodeError):
                    pass
    if "--personas" not in argv:
        pass   # the 1.22 structure alone: the people are migrated with their own question (migracion.md, «Las personas»)
    elif is_owner and not sp["migrada"]:
        output["personas"] = sp
        incomplete = []
        if NO_CONSOLE:
            # without a console, the «nobody loses writing» rule only holds if the copy has all the projects (1.26's review)
            try:
                listed = [l.strip().strip("/") for l in pathlib.Path(op("--listado") or "").read_text(encoding="utf-8").split("\n") if l.strip().endswith("proyecto.md")]
            except OSError:
                listed = None
            incomplete = ["falta --listado con los proyecto.md de toda la raíz"] if listed is None else [x for x in listed if x[:-len("/proyecto.md")] not in all_projects]
        g1 = migrate_guide(guide, [])
        people_, warnings_ = register_from(g1, all_projects, names)
        _me = {person_name} | {a["nombre"] for a in areas if account in a["responsables"]}
        behind, no_session = lagging(root, today, 60, _me)
        sp.update({"registro": register_lines(people_), "faltan_nombres": missing_names(people_, names), "avisos": warnings_,
                   "atrasados": [f"{n} ({v})" for n, v in behind], **({"atrasados_incompleto": no_session} if no_session else {})})
        g2 = guide_with_people(g1, people_)
        if incomplete:
            sp["no_se_migra"] = ["sin consola, la copia no tiene todos los proyectos que hay que comprobar: " + ", ".join(incomplete[:8]) + ("…" if len(incomplete) > 8 else "")]
        elif g2 is None:
            sp["no_se_migra"] = ["guia.md no tiene la tabla de áreas: no hay de dónde sacar quién escribe"]
        elif sp["faltan_nombres"]:
            sp["no_se_migra"] = ["faltan los nombres de " + ", ".join(sp["faltan_nombres"]) + ": repite con --nombres correo=Nombre,correo=Nombre (o correo=? para dejarla «? · correo»)"]
        else:
            reg2 = registro_personas(g2)
            loses, wins = differences(writers(g1, all_projects), writers(g2, {r: project_with_people(x, reg2) for r, x in all_projects.items()}))
            if loses:
                sp["no_se_migra"] = ["cambiaría quién escribe: " + "; ".join(loses)]
            else:
                sp["gana"] = wins
                new_reg = reg2
                note("guia.md", output["archivos"].get("guia.md", []) + ["guia.md: «Quién es quién», «Colabora» con nombres y la versión mínima del plugin " + VERSION_MINIMA_ESTRUCTURA])
                output["guia"] = True
                tasks.append(("guia.md#personas", (lambda ps: (lambda x: guide_with_people(x, ps) or x))(people_)))
    elif sp["migrada"]:
        output["personas"] = sp
        new_reg = reg_
        if is_owner and with_minimum_version(guide) != guide:
            # set up already with «Quién es quién», or migrated by hand: it still has to ask for the plugin that reads it
            note("guia.md", output["archivos"].get("guia.md", []) + ["guia.md: la versión mínima del plugin " + VERSION_MINIMA_ESTRUCTURA])
            output["guia"] = True
            tasks.append(("guia.md#minima", with_minimum_version))
            # who is left without writing until they update, to warn them before the yes (1.26.8: raising the minimum warns the same)
            _me = {person_name} | {a["nombre"] for a in areas if account in a["responsables"]}
            behind, no_session = lagging(root, today, 60, _me)
            sp.update({"atrasados": [f"{n} ({v})" for n, v in behind], **({"atrasados_incompleto": no_session} if no_session else {})})
    else:
        output["personas"] = {**sp, "no_se_migra": ["guia.md la migra el responsable de contexto; hasta entonces, nada de las personas"]}
    if new_reg is not None:
        guide_dep = ["guia.md#personas"] if not sp["migrada"] else None
        sp.setdefault("avisos", [])
        for a in areas:
            if a["slug"] not in mine_slugs:
                continue
            foreign = account not in a["responsables"]
            area_in_use = False
            for rel_p, tp in sorted(all_projects.items()):
                if not rel_p.startswith(a["slug"] + "/"):
                    continue
                new = project_with_people(tp, new_reg)
                if new == tp:
                    continue
                if foreign and foreign_in_use(rel_p):
                    area_in_use = True
                    output["pendientes"].append({"area": a["slug"], "motivo": f"{rel_p}: en uso (cambió hace menos de {IN_USE_MIN} minutos); sus personas se migran en una apertura más tarde"})
                    continue
                before_ = colaboran_en(_who_takes_part(tp), new_reg if sp["migrada"] else None)
                if before_ - colaboran_en(_who_takes_part(new), new_reg):
                    output["pendientes"].append({"area": a["slug"], "motivo": f"{rel_p}: quitar los correos de «Colabora:» cambiaría quién escribe; se deja como está"})
                    continue
                note(rel_p + "/proyecto.md", output["archivos"].get(rel_p + "/proyecto.md", []) + ["Quién participa: nombres de «Quién es quién», sin correos"])
                tasks.append((rel_p + "/proyecto.md#personas", (lambda rg: (lambda x: project_with_people(x, rg)))(new_reg), guide_dep))
                entry = (f"## {today} (migracion)\nTema: las personas pasan a «Quién es quién» de guia.md (1.26).\n"
                           f"Avances: los nombres de «Quién participa» sin sus correos, que viven en el registro; nadie pierde escritura.\n"
                           f"Sesión de: {person_name}" + ("" if not foreign else f", responsable de contexto, por {a['nombre'] or 'el responsable del área'}")
                           + f" · plugin {version}" + (" · sin consola" if NO_CONSOLE else ""))
                tasks.append((rel_p + "/sesiones.md#entrada", entry, [rel_p + "/proyecto.md#personas"]))
            pa_ = root / a["slug"] / "area.md"
            try:
                ta_ = read_file(pa_)[0]
            except (OSError, UnicodeDecodeError):
                continue
            new_a, av_a = area_with_people(ta_, new_reg)
            sp["avisos"] += [f"{a['slug']}/area.md: {x}" for x in av_a]
            if new_a != ta_ and not area_in_use:
                note(a["slug"] + "/area.md", output["archivos"].get(a["slug"] + "/area.md", []) + ["Quién participa: responsable y colaboradores solo en guia.md"])
                tasks.append((a["slug"] + "/area.md#personas", (lambda rg: (lambda x: area_with_people(x, rg)[0]))(new_reg), guide_dep))

    summary = {}
    for changes in output["archivos"].values():
        for c in changes:
            summary[c] = summary.get(c, 0) + 1
    output["resumen"] = summary

    if plan:
        output["entradas"] = [task[0][:-len("#entrada")] for task in tasks if task[0].endswith("#entrada")]
    else:
        written_ok = set()
        for task in tasks:
            rel, what = task[0], task[1]
            depends = task[2] if len(task) > 2 else None
            depends = [depends] if isinstance(depends, str) else (depends or [])
            missing = [x for x in depends if x not in written_ok]
            if missing:
                output["fallidos"].append({"ruta": rel.split("#")[0], "motivo": f"no se escribió porque falló {', '.join(missing)}; nada se perdió, y repetir la migración lo completa"})
                output["archivos"].pop(rel, None)
                continue
            try:
                if rel.endswith("#entrada"):
                    p = root / rel[:-len("#entrada")]
                    with FileLock(p):
                        t, c2 = read_file(p)
                        write_file(p, header_today(with_entry_on_top(t, what), today), c2)
                    output["entradas"].append(rel[:-len("#entrada")])
                elif isinstance(what, str):
                    p = root / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    write_file(p, what, False)
                    written_ok.add(rel)
                else:
                    p = root / rel.split("#")[0]   # «guia.md#personas»: the same file, another task with its own dependency
                    with FileLock(p):
                        t, crlf = read_file(p)   # it is reread and transformed again: what someone else wrote in between is respected
                        n = what(t)
                        if n != t:
                            write_file(p, n, crlf)
                    written_ok.add(rel)
            except (OSError, UnicodeDecodeError) as ex:
                output["fallidos"].append({"ruta": rel.split("#")[0], "motivo": str(ex)})
        output["nuevos"] = [r for r in output["nuevos"] if r in written_ok]
        for old, new in output["renombrados"]:
            try:
                os.rename(root / old, root / new)
            except OSError as ex:
                output["fallidos"].append({"ruta": old, "motivo": str(ex)})
    print(json.dumps(output, ensure_ascii=False))
    return 1 if output["fallidos"] else 0


def closed_on(project_text):
    _, _, ss = split_sections(project_text or "")
    return any(re.search(r"Proyecto terminado el\s*20\d\d-\d\d-\d\d", sect(ss, n) or "") for n in ("Estatus", "Estado actual", "En corto"))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
