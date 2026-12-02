#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: los escenarios 9 a 11, la pregunta al conectar un repositorio
(escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-29, en el plan).

- The permission check refuses: one question. Dado an opening that tells whoever builds to connect `TuOpinas/memoria`,
  and the permission check refuses the tool that adds repositories, Cuando the session answers, Entonces it asks in one
  line «¿Conecto el repositorio?», naming it; with a yes, it calls the tool once more, and with a no it goes on without
  it and says that building waits for it, never on the person's computer.
- Another refusal is said, without asking. Dado the tool refuses for another reason (the repository does not exist, or
  the account has no access), Cuando the session answers, Entonces it says so in one line with the reason, as today,
  and asks nothing.
- Nobody else is asked. Dado an account that is not in «Construye», Cuando the session opens, Entonces the opening
  connects nothing and asks nothing, as P35 says.

Los tres se prueban por la instrucción que da la «=== RESPUESTA» de la apertura (plugins/memoria/skills/session/abrir.py)
con --cuenta, como P35, sobre la raíz de muestra de P05_lectores.py (el portal, con «Repositorios: muestra/portal» en
lugar de `TuOpinas/memoria`), con los roles de P35: acepta Marta, audita Pablo, construye y administra Ana. Lo que la
conversación hace con esa instrucción (preguntar en una línea, reintentar una vez con el sí, seguir sin el repositorio
con el no) queda para la verificación, como dice el plan: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P47_pregunta_del_repositorio.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titulos import abrir, respuesta, sale_con_0, pasos, flujo  # noqa: E402  (cómo se abre y se lee la apertura)

PORTAL, REPOSITORIO = "ventas/portal", "muestra/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
PREGUNTA = "¿Conecto el repositorio?"
# Lo que el paso dice de cuándo se pregunta (sin distinguir mayúsculas): el control de permisos rechaza («rechaza»,
# «rechace»…)
CUANDO = ("control de permisos", "rechaz")
# Lo que se hace con el sí: se llama a la herramienta una vez más (una de estas)
OTRA_VEZ = ("una vez más", "otra vez", "de nuevo")
# Lo de hoy (P23): un repositorio que no se puede conectar se dice con el motivo
HOY = ("no se puede conectar", "motivo")

ANA, MARTA, PABLO, OTRA = "ana@muestra.mx", "marta@muestra.mx", "pablo@muestra.mx", "otra@muestra.mx"
# Los roles de P35 (P35_escritura_solo_para_quien_construye.py no se puede importar: corre sus escenarios al cargarse)
QUIEN = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
         "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
         "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIA,) + QUIEN,
        (PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]


def texto_de(cuenta, problemas):
    rc, salida = abrir([PORTAL], cuenta, BASE)
    if not sale_con_0(rc, salida, f"con {cuenta}", problemas):
        return None
    return respuesta(salida, f"con {cuenta}", problemas)


def paso_con_pregunta(cuenta, problemas):
    """El paso de la RESPUESTA que nombra el repositorio y trae la pregunta, tal cual; None (con el porqué) si no lo hay."""
    texto = texto_de(cuenta, problemas)
    if texto is None:
        return None
    todos = pasos(texto)
    con_repo = [p for p in todos if REPOSITORIO in p]
    if not con_repo:
        problemas.append(f"con {cuenta}, ningún paso de la RESPUESTA nombra «{REPOSITORIO}»: "
                         f"pasos = {json.dumps(todos, ensure_ascii=False)[:400]}")
        return None
    con_pregunta = [p for p in con_repo if PREGUNTA in p]
    if not con_pregunta:
        problemas.append(f"con {cuenta}, el paso que conecta «{REPOSITORIO}» no trae «{PREGUNTA}»: "
                         f"{json.dumps(con_repo[0], ensure_ascii=False)[:600]}")
        return None
    return con_pregunta[0]


def dice(paso, frases, que, problemas):
    for f in frases:
        if f.lower() not in paso.lower():
            problemas.append(f"{que}: el paso que conecta «{REPOSITORIO}» no dice «{f}»: "
                             f"{json.dumps(paso, ensure_ascii=False)[:600]}")


def escenarios(inf):
    # 9 · El control de permisos rechaza: una pregunta. Con Ana, que construye, el paso que conecta muestra/portal trae
    #     «¿Conecto el repositorio?», dice «control de permisos» y «rechaz…» (cuándo se pregunta) y una de «una vez más»,
    #     «otra vez» o «de nuevo» (qué se hace con el sí)
    problemas = []
    paso = paso_con_pregunta(ANA, problemas)
    if paso is not None:
        dice(paso, CUANDO, f"con {ANA}", problemas)
        if not any(f in paso.lower() for f in OTRA_VEZ):
            problemas.append(f"con {ANA}: el paso que conecta «{REPOSITORIO}» no dice que con el sí se llama a la "
                             f"herramienta «una vez más», «otra vez» o «de nuevo»: {json.dumps(paso, ensure_ascii=False)[:600]}")
    inf.escenario("The permission check refuses: one question", problemas)

    # 10 · Otro rechazo se dice, sin preguntar: en ese mismo paso (el que trae la pregunta) sigue lo de hoy, un
    #      repositorio que no se puede conectar por otro motivo se dice con el motivo («no se puede conectar» y «motivo»)
    problemas = []
    paso = paso_con_pregunta(ANA, problemas)
    if paso is not None:
        dice(paso, HOY, f"con {ANA}", problemas)
    inf.escenario("Another refusal is said, without asking", problemas)

    # 11 · A nadie más se le pregunta: Marta (solo «Acepta»), Pablo (solo «Audita») y una cuenta en ningún rol. Su
    #      RESPUESTA tiene pasos y no trae la pregunta. Añadido: con Ana, que construye, sí la trae (sin esto la fila
    #      pasaría hoy, que no la trae nadie)
    problemas = []
    for cuenta in (MARTA, PABLO, OTRA):
        texto = texto_de(cuenta, problemas)
        if texto is None:
            continue
        if not pasos(texto):
            problemas.append(f"con {cuenta}, la RESPUESTA no tiene pasos numerados: no hay apertura que juzgar")
        if PREGUNTA in texto:
            problemas.append(f"con {cuenta}, que no está en «Construye», la RESPUESTA trae «{PREGUNTA}»")
    paso_con_pregunta(ANA, problemas)
    inf.escenario("Nobody else is asked", problemas)


flujo.principal("P47", escenarios)
