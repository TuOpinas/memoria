#!/usr/bin/env python3
"""P65 · What only reads connects to read (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-01, in the coordinating
session of plugin-memoria, after the follow-up was stopped twice by the permission check).

- Whoever builds connects to read when the request only reads. Dado an opening for the account in «Construye», Cuando
  the request is a follow-up, a status question or a consultation, Entonces the step that connects the repository says
  to connect it «solo para leer», and «con escritura» only to build, merge or change the code.
- A refusal leaves the follow-up honest. Dado the permission check refuses connecting and the person says no, Cuando
  the session goes on, Entonces it says what it could not read and does not give what the folder says as the current
  state of the pieces.
- The follow-up asks to read. Dado the skill `development`, Cuando it runs the follow-up, Entonces its text connects a
  missing repository to read, never with write, and with the refusal says what it could not read. Changed by P69
  (#2026-12-02-3): the follow-up connects with write, saying that it only reads; the refusal's part is kept.

The first two are tested by the instruction of the opening's «=== RESPONSE» (plugins/decisionbits-local/skills/session/open.py),
on P47's sample root and roles (Ana builds); the third by the text of plugins/decisionbits-local/skills/development/SKILL.md. What
the conversation does with the instruction is left to the verification, as for P47.
Usage, from the repository's root: python3 -I tests/acceptance/P65_read_without_write.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import abrir, respuesta, sale_con_0, pasos, flow  # noqa: E402

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
PORTAL, REPOSITORY = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
ANA = "ana@muestra.mx"
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
       "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
       "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + WHO,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
READ = "only to read"
ONLY_READS = ("follow-up", "status")         # what only reads, named in the step
WRITE = ("with write access", "build")       # write is for building
COULD_NOT = "could not be read"              # what the refusal leaves said
NOT_CURRENT = "current state"                # the folder is not given as the current state


def repo_step(problems):
    rc, output = abrir([PORTAL], ANA, BASE)
    if not sale_con_0(rc, output, f"with {ANA}", problems):
        return None
    text = respuesta(output, f"with {ANA}", problems)
    if text is None:
        return None
    found = [p for p in pasos(text) if REPOSITORY in p]
    if not found:
        problems.append(f"with {ANA}, no step of the RESPONSE names «{REPOSITORY}»")
        return None
    return found[0]


def says(text, phrases, what, problems):
    for f in phrases:
        if f.lower() not in text.lower():
            problems.append(f"{what} does not say «{f}»: {json.dumps(text, ensure_ascii=False)[:500]}")


def scenarios(inf):
    problems = []
    step = repo_step(problems)
    if step is not None:
        says(step, (READ,) + ONLY_READS + WRITE, "the step that connects the repository", problems)
    inf.escenario("Whoever builds connects to read when the request only reads", problems)

    problems = []
    step = repo_step(problems)
    if step is not None:
        says(step, (COULD_NOT, NOT_CURRENT), "the step that connects the repository", problems)
    inf.escenario("A refusal leaves the follow-up honest", problems)

    problems = []
    skill = (REPO_ROOT / "plugins/decisionbits-local/skills/development/SKILL.md").read_text(encoding="utf-8")
    paragraph = next((l for l in skill.splitlines() if "follow_up.py" in l and "On request only" in l), "")
    if not paragraph:
        problems.append("development/SKILL.md does not have the follow-up's paragraph («On request only» … follow_up.py)")
    else:
        # P69 (#2026-12-02-3) changed this one: the follow-up reads GitHub's API, which the read connection does not
        # reach, so it connects with write saying that it only reads; what is kept from P65 is the refusal's honesty
        says(paragraph, ("with write", "only reads", "could not read"), "the follow-up's paragraph", problems)
    inf.escenario("The follow-up asks to read", problems)


flow.principal("P65", scenarios)
