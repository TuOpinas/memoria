#!/usr/bin/env python3
"""P59 · No queue at opening (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, with his two answers
of the same day).

- (esencial) No queue at opening. The opening of a project reads no queue: `session/queue.md` leaves, along with step 4
  of «Open the session» and step 1 of `open.py`'s RESPONSE. Marks of the kinds that leave, already in a board's queue,
  are said once in the sync's final message and removed. They are never applied, and never silently lost.
- Juanjo's answers (2026-12-02): a «hecho» on a step that speaks of deciding is said once and removed, like the
  kinds that leave; `barrido.py` is removed in P59, so no sync puts suggestions back in the queue.

Through the files of the skill session and of the skill board, through open.py over a copy of tests/board/root
(section «=== RESPONSE») and through apply_changes.py over another copy with a queue of marks of the kinds that leave
(list «fuera», and the root's bytes the same before and after). That the sync's final message names them once is
written by the model following board/queue.md and is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P59_no_queue_at_opening.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_only_done_and_date import *  # noqa: E402,F401,F403  (the copy of the root and how it is synced)

KINDS_THAT_LEAVE = ("nota", "corregir", "prioridad", "respuesta", "propuesta", "inventada")


def opening_response(problems):
    if not OPEN.is_file():
        raise flow.Montaje(f"{OPEN} is missing")
    method = PLUGIN / "metodo.md"
    if not method.is_file():
        raise flow.Montaje(f"{method} is missing")
    first = method.read_text(encoding="utf-8").split("\n", 1)[0]
    root = root_copy()
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), "ventas/cuentas", "--cuenta", ACCOUNT,
                        "--plugin", first, "--sin-fechas"], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", timeout=120)
    m = re.search(r"^=== RESPONSE.*?(?=^=== |\Z)", r.stdout, re.M | re.S)
    if r.returncode != 0 or not m:
        problems.append(f"open.py exited with {r.returncode} or without «=== RESPONSE»: {(r.stdout + r.stderr).strip()[-300:]}")
        return None
    return m.group(0)


def scenarios(inf):
    problems = []
    # the session no longer reads the queue
    if (SESSION / "queue.md").exists():
        problems.append("plugins/decisionbits-local/skills/session/queue.md still exists")
    skill = SESSION / "SKILL.md"
    if not skill.is_file():
        raise flow.Montaje(f"{skill} is missing")
    st = skill.read_text(encoding="utf-8")
    for phrase in ("queue.md", "board's queue"):
        if phrase in st:
            problems.append(f"session/SKILL.md still says «{phrase}»")
    resp = opening_response(problems)
    if resp is not None:
        for word in ("queue", "cola", "list_artifacts", "db_query"):
            if word in resp:
                line = next((l for l in resp.splitlines() if word in l), "")
                problems.append(f"open.py's RESPONSE says «{word}»: «{line.strip()[:160]}»")
    if (BOARD / "barrido.py").exists():
        problems.append("plugins/decisionbits-local/skills/board/barrido.py still exists")
    # the sync: the kinds that leave and a «hecho» on a step about deciding go to «fuera», without touching the root
    root = root_copy()
    before = bytes_of(root)
    queue = [doc(f"c-{t}", t, STEP_DONE, note=f"marca de la clase {t}") for t in KINDS_THAT_LEAVE]
    queue.append(doc("c-hecho-decidir", "hecho", STEP_DECIDE))
    j = sync(root, queue, problems)
    if j is not None:
        left_out = id_list(problems, j, "fuera")
        for d in queue:
            if d["id"] not in left_out:
                problems.append(f"the mark {d['id']} (kind «{d['tipo']}») is not in «fuera»")
            elif left_out.count(d["id"]) != 1:
                problems.append(f"the mark {d['id']} is {left_out.count(d['id'])} times in «fuera» (once is right)")
        for key in ("aplicados", "hechos"):
            v = ids(j, key) or []
            if set(v) & {d["id"] for d in queue}:
                problems.append(f"«{key}» brings marks that leave: {v}")
        keys_that_left(problems, j)
    after = bytes_of(root)
    changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    if changed:
        problems.append(f"the sync of marks that leave changed the root: {changed[:5]}")
    inf.escenario("No queue at opening (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P59", scenarios)
