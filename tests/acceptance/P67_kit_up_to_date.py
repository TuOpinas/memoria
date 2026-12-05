#!/usr/bin/env python3
"""P67 · The kit brought to tecnologia/metodologia-desarrollo#2026-12-01-4, -5 and -6 (scenarios approved: Juanjo
Jiménez-Alfaro, 2026-12-02, in the coordinating session of plugin-memoria).

- «Administra» is an optional role again (#2026-12-01-6). Dado a «Desarrollo» section with «Administra: <person>»,
  Cuando the section is read, Entonces the person is read as the other roles are; without the line, or empty, nothing
  is missing. The section's template explains it: it keeps the configuration and the access to Prod, the yes stays
  with whoever accepts, and without the line whoever accepts holds it.
- The models go by family (#2026-12-01-5). Dado the kit's texts and its two subagents, Cuando they name the models
  the kit pins, Entonces they name the family (the latest Opus, Sonnet, Fable) and no version number, and each
  subagent pins its family's alias.
- The control's two gaps are named (#2026-12-01-4). Dado the kit's `CLAUDE.md` template and the control's template,
  Cuando they describe what the acceptance control does not close, Entonces both say that «red first» is checked only
  while the pull request is a draft, and that the «Review:» line is checked only for being there.

The reader is the public interface of context_core.development (plugins/decisionbits-local/lib); the templates, the skills and
the agents are read as text.
Usage, from the repository root: python3 -I tests/acceptance/P67_kit_up_to_date.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import flow  # noqa: E402

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
TEMPLATES = PLUGIN / "skills" / "development" / "templates"
SECTION = """# Portal

## Desarrollo
Repositorios: muestra/portal

Diseño: ventas/portal/entregables/diseno.md

Prototipos: no aplica

Acepta: Marta Ruiz (marta@muestra.mx)

Construye: Ana Pérez (ana@muestra.mx, @ana)
{administra}"""
# what names a pinned model by its version, in the kit's texts
VERSION = re.compile(r"\b(Opus|Sonnet|Fable|Haiku) \d+(\.\d+)?\b")
TEXTS = [PLUGIN / "skills" / "development" / "SKILL.md", TEMPLATES / "development-section.md",
          TEMPLATES / "claude-md.md", TEMPLATES / "build-brief.md", PLUGIN / "skills" / "review" / "SKILL.md"]
# an example of what a pull request says («Built with: Opus 5.5», «Review: Opus 5.5, …») is not a pin
EXAMPLE = re.compile(r"Built with: |Construyó: |^Review: |«Review: |^> ")
AGENTS = {"scenarios.md": "opus", "verifier.md": "sonnet"}


def read(p):
    return p.read_text(encoding="utf-8")


def scenarios(inf):
    problems = []
    sys.path.insert(0, str(PLUGIN / "lib"))
    try:
        from context_core.development import development_section, missing_pieces
    except Exception as e:   # noqa: BLE001
        problems.append(f"could not import context_core.development: {e}")
    else:
        with_line = development_section(SECTION.format(administra="\nAdministra: Luis Gómez (luis@muestra.mx, @luis)\n"),
                                  "ventas/portal")
        people = [p.email for p in (with_line.roles.get("Administra") or [])]
        if people != ["luis@muestra.mx"]:
            problems.append(f"«Administra» is not read as a role: roles = {sorted(with_line.roles)}, Administra = {people}")
        for name, text in (("without the line", SECTION.format(administra="")),
                        ("empty", SECTION.format(administra="\nAdministra: \n"))):
            missing = [m.key for m in missing_pieces(development_section(text, "ventas/portal"), lambda _p: True)]
            if "Administra" in missing:
                problems.append(f"with «Administra» {name}, the section says it is missing: {missing}")
    template = read(TEMPLATES / "development-section.md")
    if not re.search(r"^Administra: ", template, re.M):
        problems.append("the section's template does not carry the line «Administra:»")
    role = next((l for l in template.splitlines() if l.startswith("- **Administra:**")), "")
    for f in ("configuration", "Prod", "whoever accepts"):
        if f not in role:
            problems.append(f"the template does not explain the role «Administra» with «{f}»: {role[:300]!r}")
    if "ignored" in template and "«Administra»" in template.split("ignored")[0].rsplit("\n", 1)[-1]:
        problems.append("the template still says that «Administra» is ignored")
    inf.escenario("«Administra» is an optional role again", problems)

    problems = []
    for p in TEXTS:
        for n, line in enumerate(read(p).splitlines(), 1):
            if EXAMPLE.search(line):
                continue
            for m in VERSION.finditer(line):
                problems.append(f"{p.relative_to(REPO)}:{n} names «{m.group(0)}»: {line.strip()[:200]}")
    for agent, family in AGENTS.items():
        m = re.search(r"^model:\s*(\S+)", read(PLUGIN / "agents" / agent), re.M)
        if not m or m.group(1) != family:
            problems.append(f"agents/{agent} pins «{m.group(1) if m else '(nothing)'}», not the family «{family}»")
    inf.escenario("The models go by family", problems)

    problems = []
    for p in (TEMPLATES / "claude-md.md", TEMPLATES / "acceptance-tests.yml"):
        t = re.sub(r"\s+", " ", read(p).replace("#", " "))
        if not re.search(r"«red first» is checked only while the pull request is a draft", t):
            problems.append(f"{p.name} does not say that «red first» is checked only while it is a draft")
        if not re.search(r"«Review:» line is checked (only )?for being there", t):
            problems.append(f"{p.name} does not say that the «Review:» line is checked only for being there")
    inf.escenario("The control's two gaps are named", problems)


flow.principal("P67", scenarios)
