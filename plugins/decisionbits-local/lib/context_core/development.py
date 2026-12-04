"""The development kit: how the plugin recognises a project that builds software. Pure functions: text in, data out; no
I/O, no network, no clock.

A project is a development project when its proyecto.md has a «## Desarrollo» section
(tecnologia/metodologia-desarrollo#2026-11-18-4). Since 2.0.0 (P52, tecnologia/metodologia-desarrollo#2026-12-01-2) the
section has five keys, «Repositorios», «Diseño», «Prototipos», «Acepta» and «Construye», and three optional ones, «Audita»
(which may say «nadie»), «Recibe» and «Administra» (P67, tecnologia/metodologia-desarrollo#2026-12-01-6: it keeps the
configuration and the access to Prod; without the line, whoever accepts holds it). The plan, the architecture and the follow-up live at fixed paths inside the project
(`entregables/plan.md`, `entregables/arquitectura.md`, `entregables/seguimiento.md`); a section that still has its old
line «Plan:» or «Seguimiento:» keeps that path, and so do the old «Configuración de …» lines for the audit's
configuration (default `entregables/configuracion.md`). Every other key («Paso a Prod», «Modelos»…) is
ignored without error: whoever accepts merges, and the kit pins the models by family.

The keys of the method's files are Spanish and are compared as the decisions say: NFC, without accents or case. The code
names things in English; `seccion_desarrollo` and `piezas_faltantes` are aliases of the same functions, at the end.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Callable

__all__ = [
    "SECTION", "REPOSITORIES", "DESIGN", "PROTOTYPES", "PLAN", "ARCHITECTURE", "FOLLOW_UP", "PLATFORM",
    "REPOSITORY_CONFIG", "PATH_KEYS", "LEGACY_KEYS", "ROLE_KEYS", "OPTIONAL_KEYS", "REQUIRED_KEYS", "ALL_KEYS",
    "FIXED_PATHS", "TO_BUILD", "NOBODY", "NOT_APPLICABLE", "DevPerson", "DevSection", "Missing",
    "key", "development_section", "missing_pieces", "seccion_desarrollo", "piezas_faltantes",
]

SECTION = "Desarrollo"
TO_BUILD = "por crear"
NOBODY = "nadie"                                # what «Audita» says when the project has no audit
NOT_APPLICABLE = "no aplica"                    # what «Prototipos» says in a project with no screens (an API, a CLI)

# the section's keys, as written in the template (templates/development-section.md), in their order
REPOSITORIES = "Repositorios"
DESIGN = "Diseño"
PROTOTYPES = "Prototipos"
ACCEPTS, BUILDS, AUDIT, RECEIVES, ADMINISTERS = "Acepta", "Construye", "Audita", "Recibe", "Administra"
PATH_KEYS = (DESIGN, PROTOTYPES)                # what has a template in the plugin when it is missing
ROLE_KEYS = (ACCEPTS, BUILDS, AUDIT, RECEIVES, ADMINISTERS)
OPTIONAL_KEYS = (AUDIT, RECEIVES, ADMINISTERS)               # without their line, or empty, nothing is missing
MAY_BE_NOBODY = (AUDIT,)                        # «nadie» is a value, not a person
REQUIRED_KEYS = (REPOSITORIES, DESIGN, PROTOTYPES, ACCEPTS, BUILDS)
ALL_KEYS = (REPOSITORIES, DESIGN, PROTOTYPES, ACCEPTS, BUILDS, AUDIT, RECEIVES, ADMINISTERS)

# what lives at a fixed path inside the project; an old line keeps its own path (Juanjo on pull request #130)
PLAN = "Plan"
ARCHITECTURE = "Arquitectura"
FOLLOW_UP = "Seguimiento"
PLATFORM = "Configuración de plataforma"
REPOSITORY_CONFIG = "Configuración de repositorios"
FIXED_PATHS = {PLAN: "entregables/plan.md", ARCHITECTURE: "entregables/arquitectura.md",
               FOLLOW_UP: "entregables/seguimiento.md", PLATFORM: "entregables/configuracion.md",
               REPOSITORY_CONFIG: "entregables/configuracion.md"}
LEGACY_KEYS = (PLAN, FOLLOW_UP, PLATFORM, REPOSITORY_CONFIG)   # read if present, never missing

SEPARATOR = re.compile(r"\s+·\s+")          # « · » between values; a bare «·» inside a name is not a separator
REPO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
EMAIL = re.compile(r"^[\w.+'-]+@[\w-]+(?:\.[\w-]+)+$")
GITHUB_USER = re.compile(r"^@?([A-Za-z0-9](?:[A-Za-z0-9-]{0,38}))$")
URL = re.compile(r"^[a-z][a-z0-9+.-]*://", re.I)


# ── comparing ──────────────────────────────────────────────────────────────────────────────────────────────────────

def key(text: str) -> str:
    """How a key, a heading or a column title compares: NFC or NFD alike, without accents, case, markup or punctuation."""
    t = unicodedata.normalize("NFD", text or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("\u00a0", " ").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", t)).strip()


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", (text or "").replace("\r\n", "\n").replace("\r", "\n")).replace("\u00a0", " ")


def _clean(value: str) -> str:
    """A value as written, without the Markdown around it: backticks, bold, a link's brackets (its target is kept)."""
    v = value.strip()
    v = re.sub(r"\[([^\]]*)\]\(([^)]*)\)", lambda m: m.group(2) or m.group(1), v)
    return v.replace("`", "").replace("**", "").strip()


def _is_to_build(value: str) -> bool:
    return key(value) == key(TO_BUILD)


def _sections(body: str) -> dict:
    """Every «## » section of a text by its key, cut at the next «## » (the same cut open.py, close.py and
    verify.sh make). The first of two with the same key wins. Fenced code blocks are skipped, so a «## » inside an
    example does not open a section."""
    out: dict = {}
    name, lines, fence = None, [], False
    for line in _nfc(body).split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
        if not fence and line.startswith("## "):
            if name is not None and key(name) not in out:
                out[key(name)] = (name, "\n".join(lines))
            name, lines = line[3:].strip(), []
        elif name is not None:
            lines.append(line)
    if name is not None and key(name) not in out:
        out[key(name)] = (name, "\n".join(lines))
    return out


# ── the «Desarrollo» section ───────────────────────────────────────────────────────────────────────────────────────

@dataclass
class DevPerson:
    """One person of a role: «Nombre Apellido (correo, @usuario)»; the GitHub user is left out without an account."""
    name: str
    email: str = ""
    user: str = ""                              # GitHub login, without «@»
    raw: str = ""


@dataclass
class DevSection:
    """The «## Desarrollo» section of a proyecto.md. `found` False means the project is not a development project.
    `paths` has «Diseño» as written and, when the project's folder is known, the fixed paths (or an old line's)."""
    found: bool = False
    repositories: list = field(default_factory=list)       # «organización/repositorio»
    prototypes: list = field(default_factory=list)         # paths from the root, or links
    paths: dict = field(default_factory=dict)              # DESIGN and the FIXED_PATHS keys -> path from the root
    defaults: list = field(default_factory=list)           # the keys of `paths` that took the fixed path
    roles: dict = field(default_factory=dict)              # ROLE_KEYS -> [DevPerson]
    present: list = field(default_factory=list)            # the keys that have a line, in ALL_KEYS spelling
    to_build: list = field(default_factory=list)           # the keys whose value is «por crear»
    nobody: list = field(default_factory=list)             # the roles that say «nadie» (only MAY_BE_NOBODY)
    unknown: list = field(default_factory=list)            # lines it does not read; ignored, never a warning
    warnings: list = field(default_factory=list)


_BY_KEY = {key(k): k for k in ALL_KEYS + LEGACY_KEYS}


def _person(text: str) -> tuple:
    t = text.strip()
    warnings = []
    m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*$", t)
    name, inside = (m.group(1), m.group(2)) if m else (t, "")
    p = DevPerson(name=_clean(name), raw=t)
    for item in (x.strip() for x in inside.split(",")):
        if not item:
            continue
        if EMAIL.match(item):
            if p.email:
                warnings.append(f"«{t}»: dos correos; se toma el primero")
            else:
                p.email = item.lower()
        elif item.startswith("@") and GITHUB_USER.match(item):
            p.user = GITHUB_USER.match(item).group(1)
        else:
            warnings.append(f"«{t}»: «{item}» no es un correo ni un usuario de GitHub (@usuario)")
    if not p.name:
        warnings.append(f"«{t}»: falta el nombre")
    return p, warnings


def _repository(r: str, out: DevSection) -> None:
    r = r.strip("<>")
    g = re.match(r"^(?:https?://(?:www\.)?|git@)?github\.com[/:]([^/\s]+)/([^/\s#?]+)", r, re.I)
    if g:   # pasted as a GitHub link: keep organisation/repository
        r = g.group(1) + "/" + (g.group(2)[:-4] if g.group(2).lower().endswith(".git") else g.group(2))
    if not REPO.match(r):
        out.warnings.append(f"«{r}» en Repositorios no es organización/repositorio")
    elif r.lower() not in (x.lower() for x in out.repositories):
        out.repositories.append(r)


def development_section(project_text: str, project: str = "") -> DevSection:
    """The «## Desarrollo» section of a proyecto.md: repositories, design, prototypes and the roles with their people.
    Keys compared without accents or case (NFC or NFD alike); values separated by « · » and each person's data by commas.
    With `project` («area/proyecto», from the root), `paths` also gets the plan, the architecture, the follow-up and the
    configuration: the old line's path if the section has one, the fixed path inside the project otherwise."""
    sec = _sections(project_text).get(key(SECTION))
    out = DevSection()
    if sec is None:
        return out
    out.found = True
    for raw in sec[1].split("\n"):
        line = raw.strip()
        if not line or re.match(r"^<!--.*-->$", line):
            continue
        m = re.match(r"^[-*]?\s*\**\s*([^:*]+?)\s*\**\s*:\s*\**\s*(.*)$", line)
        k = _BY_KEY.get(key(m.group(1))) if m else None
        if k is None:
            out.unknown.append(line)
            continue
        if k in out.present:
            out.warnings.append(f"«{k}» aparece dos veces; vale la primera")
            continue
        out.present.append(k)
        value = _clean(m.group(2))
        if _is_to_build(value):
            out.to_build.append(k)
            if k in ROLE_KEYS:
                out.roles[k] = []
            continue
        if k in MAY_BE_NOBODY and key(value) == NOBODY:
            out.nobody.append(k)
            out.roles[k] = []
        elif k == REPOSITORIES:
            for r in (x.strip() for x in SEPARATOR.split(value) if x.strip()):
                _repository(r, out)
        elif k == PROTOTYPES and key(value) == NOT_APPLICABLE:
            out.nobody.append(k)
            out.prototypes = []
        elif k == PROTOTYPES:
            out.prototypes = [x.strip() if URL.match(x.strip()) else x.strip().lstrip("/")
                              for x in SEPARATOR.split(value) if x.strip()]
        elif k == DESIGN or k in LEGACY_KEYS:
            if value:
                out.paths[k] = value.strip().lstrip("/")
        else:
            people = []
            for t in (x for x in SEPARATOR.split(value) if x.strip()):
                p, w = _person(t)
                people.append(p)
                out.warnings += w
            out.roles[k] = people
    project = (project or "").strip().strip("/")
    if project:
        for k, rel in FIXED_PATHS.items():
            if not out.paths.get(k):
                out.paths[k] = f"{project}/{rel}"
                out.defaults.append(k)
    return out


@dataclass
class Missing:
    """A piece of the kit that is missing: its line, or the file its line points to."""
    key: str                                    # in ALL_KEYS spelling
    reason: str                                 # "sin línea" | "por crear" | "no existe" | "vacía"
    path: str = ""


def missing_pieces(section: DevSection, exists: Callable[[str], bool]) -> list:
    """The required lines of the section that are missing or point to a file that is not there, with `exists(path)`
    saying whether a path from the root exists. A section from before 2.0.0 has all of them but «Prototipos», so that
    is the only one it is told about; the optional roles and the old lines never count. Empty without the section."""
    if not section.found:
        return []
    out = []
    for k in REQUIRED_KEYS:
        if k not in section.present:
            out.append(Missing(k, "sin línea"))
        elif k in section.to_build:
            out.append(Missing(k, "por crear"))
        elif k == REPOSITORIES and not section.repositories:
            out.append(Missing(k, "vacía"))
        elif k in ROLE_KEYS and not section.roles.get(k):
            out.append(Missing(k, "vacía"))
        elif k == DESIGN:
            v = section.paths.get(k, "")
            if not v:
                out.append(Missing(k, "vacía"))
            elif not exists(v):
                out.append(Missing(k, "no existe", v))
        elif k == PROTOTYPES and k in section.nobody:
            continue
        elif k == PROTOTYPES:
            if not section.prototypes:
                out.append(Missing(k, "vacía"))
            for v in section.prototypes:
                if not URL.match(v) and not exists(v):
                    out.append(Missing(k, "no existe", v))
    return out


# the Spanish names the plugin's scripts use
seccion_desarrollo = development_section
piezas_faltantes = missing_pieces
