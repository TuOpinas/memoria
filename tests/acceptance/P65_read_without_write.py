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
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P65_read_without_write.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import abrir, respuesta, sale_con_0, pasos, flow  # noqa: E402

RAIZ_REPO = pathlib.Path(__file__).resolve().parents[2]
PORTAL, REPOSITORIO = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
ANA = "ana@muestra.mx"
QUIEN = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
         "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
         "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + QUIEN,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
LEER = "only to read"
SOLO_LEE = ("follow-up", "status")          # what only reads, named in the step
ESCRIBIR = ("with write access", "build")     # write is for building
NO_PUDO = "could not be read"                       # what the refusal leaves said
NO_ACTUAL = "current state"                    # the folder is not given as the current state


def paso_del_repo(problemas):
    rc, salida = abrir([PORTAL], ANA, BASE)
    if not sale_con_0(rc, salida, f"con {ANA}", problemas):
        return None
    texto = respuesta(salida, f"con {ANA}", problemas)
    if texto is None:
        return None
    con = [p for p in pasos(texto) if REPOSITORIO in p]
    if not con:
        problemas.append(f"con {ANA}, ningún paso de la RESPUESTA nombra «{REPOSITORIO}»")
        return None
    return con[0]


def dice(texto, frases, que, problemas):
    for f in frases:
        if f.lower() not in texto.lower():
            problemas.append(f"{que} no dice «{f}»: {json.dumps(texto, ensure_ascii=False)[:500]}")


def escenarios(inf):
    problemas = []
    paso = paso_del_repo(problemas)
    if paso is not None:
        dice(paso, (LEER,) + SOLO_LEE + ESCRIBIR, "el paso que conecta el repositorio", problemas)
    inf.escenario("Whoever builds connects to read when the request only reads", problemas)

    problemas = []
    paso = paso_del_repo(problemas)
    if paso is not None:
        dice(paso, (NO_PUDO, NO_ACTUAL), "el paso que conecta el repositorio", problemas)
    inf.escenario("A refusal leaves the follow-up honest", problemas)

    problemas = []
    skill = (RAIZ_REPO / "plugins/decisionbits-local/skills/development/SKILL.md").read_text(encoding="utf-8")
    parrafo = next((l for l in skill.splitlines() if "follow_up.py" in l and "On request only" in l), "")
    if not parrafo:
        problemas.append("development/SKILL.md no tiene el párrafo del seguimiento («On request only» … follow_up.py)")
    else:
        # P69 (#2026-12-02-3) changed this one: the follow-up reads GitHub's API, which the read connection does not
        # reach, so it connects with write saying that it only reads; what is kept from P65 is the refusal's honesty
        dice(parrafo, ("with write", "only reads", "could not read"), "el párrafo del seguimiento", problemas)
    inf.escenario("The follow-up asks to read", problemas)


flow.principal("P65", escenarios)
