#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: scenarios 9 to 11, the question when connecting a repository
(scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-29, in the plan).

- The permission check refuses: one question. Dado an opening that tells whoever builds to connect `TuOpinas/memoria`,
  and the permission check refuses the tool that adds repositories, Cuando the session answers, Entonces it asks in one
  line «¿Conecto el repositorio?», naming it; with a yes, it calls the tool once more, and with a no it goes on without
  it and says that building waits for it, never on the person's computer.
- Another refusal is said, without asking. Dado the tool refuses for another reason (the repository does not exist, or
  the account has no access), Cuando the session answers, Entonces it says so in one line with the reason, as today,
  and asks nothing.
- Nobody else is asked. Dado an account that is not in «Construye», Cuando the session opens, Entonces the opening
  connects nothing and asks nothing, as P35 says.

The three are tested by the instruction the opening's «=== RESPONSE» gives (plugins/decisionbits-local/skills/session/open.py)
with --cuenta, as P35, on P05_readers.py's sample root (the portal, with «Repositorios: muestra/portal» in place of
`TuOpinas/memoria`), with P35's roles: Marta accepts, Pablo audits, Ana builds and administers. What the conversation
does with that instruction (ask in one line, retry once with the yes, go on without the repository with the no) is left
to the verification, as the plan says: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P47_repository_question.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import abrir, respuesta, sale_con_0, pasos, flow  # noqa: E402  (how the opening is run and read)

PORTAL, REPOSITORY = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
QUESTION = "¿Conecto el repositorio?"
# What the step says about when to ask (case-insensitive): the permission check refuses
WHEN = ("permission control", "reject")
# What is done with the yes: the tool is called once more (one of these)
AGAIN = ("once more", "again")
# Today's (P23): a repository that cannot be connected is said with the reason
TODAY = ("cannot be connected", "reason")

ANA, MARTA, PABLO, OTHER = "ana@muestra.mx", "marta@muestra.mx", "pablo@muestra.mx", "otra@muestra.mx"
# P35's roles (P35_write_only_for_the_builder.py cannot be imported: it runs its scenarios when loaded)
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
       "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
       "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + WHO,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]


def text_of(account, problems):
    rc, output = abrir([PORTAL], account, BASE)
    if not sale_con_0(rc, output, f"with {account}", problems):
        return None
    return respuesta(output, f"with {account}", problems)


def step_with_question(account, problems):
    """The RESPONSE's step that names the repository and carries the question, as it is; None (with the reason) if
    there is none."""
    text = text_of(account, problems)
    if text is None:
        return None
    all_steps = pasos(text)
    with_repo = [p for p in all_steps if REPOSITORY in p]
    if not with_repo:
        problems.append(f"with {account}, no step of the RESPONSE names «{REPOSITORY}»: "
                        f"steps = {json.dumps(all_steps, ensure_ascii=False)[:400]}")
        return None
    with_question = [p for p in with_repo if QUESTION in p]
    if not with_question:
        problems.append(f"with {account}, the step that connects «{REPOSITORY}» does not carry «{QUESTION}»: "
                        f"{json.dumps(with_repo[0], ensure_ascii=False)[:600]}")
        return None
    return with_question[0]


def says(step, phrases, what, problems):
    for f in phrases:
        if f.lower() not in step.lower():
            problems.append(f"{what}: the step that connects «{REPOSITORY}» does not say «{f}»: "
                            f"{json.dumps(step, ensure_ascii=False)[:600]}")


def scenarios(inf):
    # 9 · The permission check refuses: one question. With Ana, who builds, the step that connects muestra/portal
    #     carries «¿Conecto el repositorio?», says «permission control» and «reject» (when to ask) and one of «once more»
    #     or «again» (what is done with the yes)
    problems = []
    step = step_with_question(ANA, problems)
    if step is not None:
        says(step, WHEN, f"with {ANA}", problems)
        if not any(f in step.lower() for f in AGAIN):
            problems.append(f"with {ANA}: the step that connects «{REPOSITORY}» does not say that with the yes the tool "
                            f"is called «once more» or «again»: {json.dumps(step, ensure_ascii=False)[:600]}")
    inf.escenario("The permission check refuses: one question", problems)

    # 10 · Another refusal is said, without asking: in that same step (the one that carries the question) today's
    #      stays, a repository that cannot be connected for another reason is said with the reason («cannot be
    #      connected» and «reason»)
    problems = []
    step = step_with_question(ANA, problems)
    if step is not None:
        says(step, TODAY, f"with {ANA}", problems)
    inf.escenario("Another refusal is said, without asking", problems)

    # 11 · Nobody else is asked: Marta (only «Acepta»), Pablo (only «Audita») and an account in no role. Their RESPONSE
    #      has steps and does not carry the question. Added: with Ana, who builds, it does carry it (without this the
    #      row would pass today, when nobody carries it)
    problems = []
    for account in (MARTA, PABLO, OTHER):
        text = text_of(account, problems)
        if text is None:
            continue
        if not pasos(text):
            problems.append(f"with {account}, the RESPONSE has no numbered steps: there is no opening to judge")
        if QUESTION in text:
            problems.append(f"with {account}, who is not in «Construye», the RESPONSE carries «{QUESTION}»")
    step_with_question(ANA, problems)
    inf.escenario("Nobody else is asked", problems)


flow.principal("P47", scenarios)
