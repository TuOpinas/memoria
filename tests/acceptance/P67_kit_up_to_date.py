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
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P67_kit_up_to_date.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from P05_readers import flow  # noqa: E402

REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
PLANTILLAS = PLUGIN / "skills" / "development" / "templates"
SECCION = """# Portal

## Desarrollo
Repositorios: muestra/portal

Diseño: ventas/portal/entregables/diseno.md

Prototipos: no aplica

Acepta: Marta Ruiz (marta@muestra.mx)

Construye: Ana Pérez (ana@muestra.mx, @ana)
{administra}"""
# what names a pinned model by its version, in the kit's texts
VERSION = re.compile(r"\b(Opus|Sonnet|Fable|Haiku) \d+(\.\d+)?\b")
TEXTOS = [PLUGIN / "skills" / "development" / "SKILL.md", PLANTILLAS / "development-section.md",
          PLANTILLAS / "claude-md.md", PLANTILLAS / "build-brief.md", PLUGIN / "skills" / "review" / "SKILL.md"]
# an example of what a pull request says («Built with: Opus 5.5», «Review: Opus 5.5, …») is not a pin
EJEMPLO = re.compile(r"Built with: |Construyó: |^Review: |«Review: |^> ")
AGENTES = {"scenarios.md": "opus", "verifier.md": "sonnet"}


def leer(p):
    return p.read_text(encoding="utf-8")


def escenarios(inf):
    problemas = []
    sys.path.insert(0, str(PLUGIN / "lib"))
    try:
        from context_core.development import development_section, missing_pieces
    except Exception as e:   # noqa: BLE001
        problemas.append(f"no se pudo importar context_core.development: {e}")
    else:
        con = development_section(SECCION.format(administra="\nAdministra: Luis Gómez (luis@muestra.mx, @luis)\n"),
                                  "ventas/portal")
        gente = [p.email for p in (con.roles.get("Administra") or [])]
        if gente != ["luis@muestra.mx"]:
            problemas.append(f"«Administra» no se lee como rol: roles = {sorted(con.roles)}, Administra = {gente}")
        for nombre, texto in (("sin la línea", SECCION.format(administra="")),
                              ("vacía", SECCION.format(administra="\nAdministra: \n"))):
            falta = [m.key for m in missing_pieces(development_section(texto, "ventas/portal"), lambda _p: True)]
            if "Administra" in falta:
                problemas.append(f"con «Administra» {nombre}, la sección dice que falta: {falta}")
    plantilla = leer(PLANTILLAS / "development-section.md")
    if not re.search(r"^Administra: ", plantilla, re.M):
        problemas.append("la plantilla de la sección no trae la línea «Administra:»")
    rol = next((l for l in plantilla.splitlines() if l.startswith("- **Administra:**")), "")
    for f in ("configuration", "Prod", "whoever accepts"):
        if f not in rol:
            problemas.append(f"la plantilla no explica el rol «Administra» con «{f}»: {rol[:300]!r}")
    if "ignored" in plantilla and "«Administra»" in plantilla.split("ignored")[0].rsplit("\n", 1)[-1]:
        problemas.append("la plantilla todavía dice que «Administra» se ignora")
    inf.escenario("«Administra» is an optional role again", problemas)

    problemas = []
    for p in TEXTOS:
        for n, linea in enumerate(leer(p).splitlines(), 1):
            if EJEMPLO.search(linea):
                continue
            for m in VERSION.finditer(linea):
                problemas.append(f"{p.relative_to(REPO)}:{n} nombra «{m.group(0)}»: {linea.strip()[:200]}")
    for agente, familia in AGENTES.items():
        m = re.search(r"^model:\s*(\S+)", leer(PLUGIN / "agents" / agente), re.M)
        if not m or m.group(1) != familia:
            problemas.append(f"agents/{agente} fija «{m.group(1) if m else '(nada)'}», no la familia «{familia}»")
    inf.escenario("The models go by family", problemas)

    problemas = []
    for p in (PLANTILLAS / "claude-md.md", PLANTILLAS / "acceptance-tests.yml"):
        t = re.sub(r"\s+", " ", leer(p).replace("#", " "))
        if not re.search(r"«red first» is checked only while the pull request is a draft", t):
            problemas.append(f"{p.name} no dice que «red first» solo se comprueba mientras es borrador")
        if not re.search(r"«Review:» line is checked (only )?for being there", t):
            problemas.append(f"{p.name} no dice que la línea «Review:» solo se comprueba por estar")
    inf.escenario("The control's two gaps are named", problemas)


flow.principal("P67", escenarios)
