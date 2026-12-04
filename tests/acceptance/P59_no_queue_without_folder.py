#!/usr/bin/env python3
"""P59 · Without the folder, nothing goes to the board's queue (arreglo de la revisión de F13, aprobado por Juanjo
Jiménez-Alfaro el 3 de diciembre de 2026).

- Since P59 no opening reads the board's queue, and the sync sends every mark other than «hecho» and «fecha» to «fuera»
  and erases it. A session with no folder connected that saved a note in `cambios` would lose a decision in silence,
  against P59's scenario «No queue at opening». Without the folder, the session gives the person the text to paste in
  the next session that has the folder connected; nothing is written in the board's base.

Por el texto de session/no-folder.md y conventions/SKILL.md: ninguno manda nada a `cambios` ni a la cola del tablero,
ni cita session/queue.md, y no-folder.md dice que el texto se pega en la próxima sesión con la carpeta conectada.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P59_no_queue_without_folder.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flow  # noqa: E402  (solo Informe, Montaje y principal)

REPO = AQUI.parents[1]
SKILLS = REPO / "plugins" / "decisionbits-local" / "skills"
SIN_CARPETA = SKILLS / "session" / "no-folder.md"
CONVENCIONES = SKILLS / "conventions" / "SKILL.md"
# lo que manda algo a la cola del tablero: la colección, la forma de una nota y el anexo que P59 quitó
A_LA_COLA = [
    (re.compile(r"`cambios`"), "la colección `cambios`"),
    (re.compile(r"tipo:\s*\"nota\""), "una nota con tipo «nota»"),
    (re.compile(r"\b(en|a) la cola\b|\bcola (de|del) (su |ese |este )?(tablero|proyecto)", re.I), "la cola del tablero como destino"),
    (re.compile(r"session`?,?\s*anexo `?cola\.md|session/cola\.md"), "el anexo session/queue.md"),
]


def texto(p):
    if not p.is_file():
        raise flow.Montaje(f"no está {p.relative_to(REPO)}")
    return p.read_text(encoding="utf-8")


def escenarios(inf):
    problemas = []
    for p in (SIN_CARPETA, CONVENCIONES):
        t = texto(p)
        for rx, que in A_LA_COLA:
            for n, l in enumerate(t.splitlines(), 1):
                m = rx.search(l)
                if m:
                    problemas.append(f"{p.relative_to(REPO)}, línea {n}, nombra {que}: «…{l[max(0, m.start() - 80):m.end() + 60]}…»")
                    break
    t = texto(SIN_CARPETA)
    if not re.search(r"\bpeg(a|ue|ar)\b", t, re.I) or not re.search(r"carpeta conectada", t, re.I):
        problemas.append("session/no-folder.md no dice que el texto se da para pegarlo en la próxima sesión con la "
                         "carpeta conectada")
    inf.escenario("Fixes of F13's review: without the folder, nothing goes to the board's queue", problemas)


if __name__ == "__main__":
    flow.principal("P59", escenarios)
