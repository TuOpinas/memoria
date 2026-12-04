#!/usr/bin/env python3
"""P62 · The rest in English · scenario 4: every cited name exists.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: every path cited by the skills, annexes, hooks, `prepare.py`,
`metodo.md` and the scheduled tasks' prompts resolves to a file of the plugin. A test walks them.

What is walked: every `.md` under `skills/` (skills, annexes, templates and the two task prompts), every file of `hooks/`,
`prepare.py` and `metodo.md`. What is cited: each name ending in .py, .sh, .md, .html or .json inside backticks or as the
target of a markdown link, and each `${CLAUDE_PLUGIN_ROOT}/…` path (that is how hooks.json names its scripts).

How a name resolves: a leading placeholder that means the plugin or a skill folder («<PLUGIN>/», «<directorio de la
skill>/», «<this skill>/»…), a «$HOME/<folder>/» and any «./» or «../» are taken away; then the name must be a file
relative to the citing file, or the end of the path of some file of the plugin («abrir.py», «board/datos.py»,
«skills/session/cerrar.py»). `${CLAUDE_PLUGIN_ROOT}/x` must be exactly the plugin's x.

IGNORED, the explicit list the review reads (names that are not the plugin's):
1. templated names: anything still with «<…>» or «{{…}}» after the plugin placeholder is taken away (`<area>/area.md`,
   `<trabajo>/cola.json`, `decisiones-<año>.md`, `<piece>_<name>.py`);
2. a root's: the reserved files of the ES pack (ROOT_FILES), anything under a reserved folder (ROOT_FOLDERS), the yearly
   registers (`decisiones-2026.md`), the base files `contexto.md`, `glosario.md`, `sistemas.md`, and the deliverables the
   templates become in a root (`diseno.md`, `plan.md`, `arquitectura.md`, `configuracion.md`, `seguimiento.md`, `brief.md`,
   `comparativo.md`, `seccion-desarrollo.md`), when cited bare or in a path with no folder of the plugin
   (`compras/area.md` is a root's; `plantillas/plan.md` and `development/plantillas/…` are checked);
3. a repository's: `.github/…`, `pruebas/…`, `tests/…`, and REPO_FILES (`CLAUDE.md`, `AGENTS.md`, `RESUMEN.md`,
   `SUMMARY.md`, `conftest.py`, `__init__.py`);
4. a run's data: every `.json` except `hooks.json` and `plugin.json` (the inputs and outputs of the scripts: `cambios.json`,
   `cola.json`, `drive.json`, `datos/…`);
5. an example document: a bare `.md` or `.html` name (no folder) that is not, and was not before P62, the name of a file of
   the plugin (`nom-035.md`, `ADR-004.md`, `index.html`). A bare name that was a plugin file before P62 (OLD_NAMES, the
   «plugin_files» of P62_reference.json) is never ignored: an annex renamed and still cited by its old name fails. A bare
   .py or .sh is never ignored either.

Usage, from the repository root: python3 -I tests/acceptance/P62_every_cited_name_exists.py (0 passes, 1 fails, 2 could
not be set up). `--write-reference` stores the names of the pre-P62 plugin's files; `--on-old-layout` walks the pre-P62
plugin instead, to see that the rules give no false alarm there.
"""
import json, os, pathlib, posixpath, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
LAYOUTS = {"new": ("plugins/decisionbits-local", "prepare.py"), "old": ("plugins/memoria", "preparar.py")}

ROOT_FILES = {"guia.md", "metodo.md", "area.md", "proyecto.md", "decisiones.md", "sesiones.md", "premisas.md",
              "contexto.md", "glosario.md", "sistemas.md",
              "diseno.md", "plan.md", "arquitectura.md", "configuracion.md", "seguimiento.md", "brief.md", "comparativo.md",
              "seccion-desarrollo.md"}
ROOT_FOLDERS = {"entregables", "taller", "fuentes", "restringido", "base", "_ARCHIVO"}
REGISTERS = re.compile(r"^(decisiones|sesiones)-\d{4}(-\d+)?\.md$")
REPO_FILES = {"CLAUDE.md", "AGENTS.md", "RESUMEN.md", "SUMMARY.md", "conftest.py", "__init__.py"}
REPO_FOLDERS = (".github/", "pruebas/", "tests/")
KEPT_JSON = {"hooks.json", "plugin.json"}

QUOTED = re.compile(r"`([^`\n]+)`|\]\(([^)\s]+)\)")
NAME = re.compile(r"(?:<[^<>\n]+>/)?(?:\$HOME/)?[\w./{}~\-<>$]*?[\w}>]\.(?:py|sh|md|html|json)\b")
PLUGIN_ROOT = re.compile(r"\$\{?CLAUDE_PLUGIN_ROOT\}?/([\w./-]+\.(?:py|sh|md|html|json))")
PLUGIN_PLACEHOLDER = re.compile(r"^<([^<>]+)>/")


class SetUp(Exception):
    pass


# The templates that land in a root are not walked: scenario 3 keeps their bytes (they become a root's files, and the
# roots that already have them cite the scripts by their names before P62). Juanjo Jiménez-Alfaro, 2026-12-04, when
# scenarios 3 and 4 met on three of them: scenario 3 rules.
ROOT_TEMPLATES = {"skills/new/templates/brief.md", "skills/new/templates/comparison.md",
                  "skills/development/templates/configuration.md", "skills/development/templates/design.md",
                  "skills/development/templates/plan.md", "skills/development/templates/architecture.md",
                  "skills/development/templates/development-section.md"}


def texts(plugin, prepare):
    files = sorted(f for f in plugin.glob("skills/**/*.md") if f.relative_to(plugin).as_posix() not in ROOT_TEMPLATES)
    files += sorted(f for f in (plugin / "hooks").glob("*") if f.is_file())
    files += [plugin / prepare, plugin / "metodo.md"]
    return files


def citations(f):
    t = f.read_text(encoding="utf-8", errors="replace")
    for m in QUOTED.finditer(t):
        for name in NAME.findall(m.group(1) or m.group(2)):
            yield "quoted", name
    for m in PLUGIN_ROOT.finditer(t):
        yield "plugin-root", m.group(1)


def strip_plugin(name):
    """Takes away a leading plugin or skill placeholder, «$HOME/<folder>/» and «./» or «../»; None for a templated name."""
    m = PLUGIN_PLACEHOLDER.match(name)
    if m:
        if not re.search(r"plugin|skill|directori|directory", m.group(1), re.I):
            return None
        name = name[m.end():]
    name = re.sub(r"^\$HOME/[^/]+/", "", name)
    if "<" in name or "{{" in name or "{" in name:
        return None
    return name


def ignored(name, old_names, plugin_dirs=frozenset()):
    """The reason a name is not the plugin's, or None (rules 1 to 5 of the docstring)."""
    clean = strip_plugin(name)
    if clean is None:
        return "templated"
    parts = [p for p in clean.split("/") if p not in ("", ".", "..")]
    base = parts[-1] if parts else clean
    if any(p in ROOT_FOLDERS for p in parts[:-1]) or REGISTERS.match(base):
        return "root"
    if clean.lstrip("/").startswith(REPO_FOLDERS) or base in REPO_FILES:
        return "repository"
    if base.endswith(".json") and base not in KEPT_JSON:
        return "data"
    if base in ROOT_FILES and not any(p in plugin_dirs for p in parts[:-1]):
        # a root's file cited bare or inside a root path («compras/area.md»), not inside a folder of the plugin
        # («plantillas/plan.md» is checked); metodo.md also exists in the plugin
        return "root"
    if len(parts) == 1 and base.endswith((".md", ".html")) and base not in old_names:
        return "example"
    return None


def resolves(name, citing, plugin, files):
    clean = strip_plugin(name)
    near = (citing.parent / clean).resolve() if not clean.startswith("/") else None
    if near is not None and near.is_file() and plugin.resolve() in near.parents:
        return True
    parts = [p for p in clean.split("/") if p not in ("", ".", "..")]
    tail = "/".join(parts)
    return any(f == tail or f.endswith("/" + tail) for f in files)


def walk(plugin, prepare, old_names):
    missing = [str(x.relative_to(REPO)) for x in (plugin, plugin / prepare, plugin / "metodo.md", plugin / "hooks")
               if not x.exists()]
    if missing:
        return None, missing
    files = [f.relative_to(plugin).as_posix() for f in plugin.rglob("*") if f.is_file()]
    plugin_dirs = frozenset(d.name for d in plugin.rglob("*") if d.is_dir()) | {"plantillas", "templates"}
    bad, seen = {}, 0
    for t in texts(plugin, prepare):
        for kind, name in citations(t):
            seen += 1
            where = t.relative_to(plugin).as_posix()
            if kind == "plugin-root":
                if not (plugin / name).is_file():
                    bad.setdefault(f"${{CLAUDE_PLUGIN_ROOT}}/{name}", set()).add(where)
                continue
            if ignored(name, old_names, plugin_dirs) or resolves(name, t, plugin, files):
                continue
            bad.setdefault(name, set()).add(where)
    return (bad, seen), []


def old_names():
    try:
        return set(json.loads(REFERENCE.read_text(encoding="utf-8"))["plugin_files"])
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «plugin_files»: {ex}")


def write_reference():
    plugin = REPO / LAYOUTS["old"][0]
    if not plugin.is_dir():
        raise SetUp(f"no {plugin}")
    names = sorted({f.name for f in plugin.rglob("*") if f.is_file() and f.suffix in (".py", ".sh", ".md", ".html", ".json")})
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data["plugin_files"] = names
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «plugin_files» in {REFERENCE.name}: {len(names)} names")


def every_cited_name_exists(problems, layout="new"):
    folder, prepare = LAYOUTS[layout]
    result, missing = walk(REPO / folder, prepare, old_names())
    if missing:
        problems.append("the new layout is not there yet: " + ", ".join(missing))
        return
    bad, seen = result
    print(f"      ({seen} citations walked in {folder})")
    for name in sorted(bad):
        problems.append(f"«{name}» resolves to no file of the plugin; cited in {', '.join(sorted(bad[name])[:4])}")


def main():
    if "--write-reference" in sys.argv[1:]:
        try:
            write_reference()
        except SetUp as ex:
            print(f"Could not write the reference: {ex}")
            return 2
        return 0
    layout = "old" if "--on-old-layout" in sys.argv[1:] else "new"
    failures = 0
    try:
        for title, case in [("Every cited name exists", every_cited_name_exists)]:
            problems = []
            case(problems, layout)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
