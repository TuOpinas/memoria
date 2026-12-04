#!/usr/bin/env python3
"""P59 · Without the folder, nothing goes to the board's queue (fix from the review of F13, approved by Juanjo
Jiménez-Alfaro on 3 December 2026).

- Since P59 no opening reads the board's queue, and the sync sends every mark other than «hecho» and «fecha» to «fuera»
  and erases it. A session with no folder connected that saved a note in `cambios` would lose a decision in silence,
  against P59's scenario «No queue at opening». Without the folder, the session gives the person the text to paste in
  the next session that has the folder connected; nothing is written in the board's base.

Through the text of session/no-folder.md and conventions/SKILL.md: neither sends anything to `cambios` or to the board's
queue, nor cites session/queue.md, and no-folder.md says that the text is pasted in the next session with the folder
connected.
Usage, from the repository root: python3 -I tests/acceptance/P59_no_queue_without_folder.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402  (only Informe, Montaje and principal)

REPO = HERE.parents[1]
SKILLS = REPO / "plugins" / "decisionbits-local" / "skills"
NO_FOLDER = SKILLS / "session" / "no-folder.md"
CONVENTIONS = SKILLS / "conventions" / "SKILL.md"
# what sends something to the board's queue: the collection, the shape of a note and the annex P59 removed
TO_THE_QUEUE = [
    (re.compile(r"`cambios`"), "the collection `cambios`"),
    (re.compile(r"tipo:\s*\"nota\""), "a note with tipo «nota»"),
    (re.compile(r"\b(en|a) la cola\b|\bcola (de|del) (su |ese |este )?(tablero|proyecto)", re.I), "the board's queue as a destination"),
    (re.compile(r"session`?,?\s*anexo `?cola\.md|session/cola\.md"), "the annex session/queue.md"),
]


def text_of(p):
    if not p.is_file():
        raise flow.Montaje(f"{p.relative_to(REPO)} is missing")
    return p.read_text(encoding="utf-8")


def scenarios(inf):
    problems = []
    for p in (NO_FOLDER, CONVENTIONS):
        t = text_of(p)
        for rx, what in TO_THE_QUEUE:
            for n, l in enumerate(t.splitlines(), 1):
                m = rx.search(l)
                if m:
                    problems.append(f"{p.relative_to(REPO)}, line {n}, names {what}: «…{l[max(0, m.start() - 80):m.end() + 60]}…»")
                    break
    t = text_of(NO_FOLDER)
    if not re.search(r"\bpeg(a|ue|ar)\b", t, re.I) or not re.search(r"carpeta conectada", t, re.I):
        problems.append("session/no-folder.md does not say that the text is given to paste it in the next session with the "
                        "folder connected")
    inf.escenario("Fixes of F13's review: without the folder, nothing goes to the board's queue", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
