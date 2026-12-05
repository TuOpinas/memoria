#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-30, in the plan).

- The maintenance fixes it with the yes. Dado that finding in the maintenance of whoever answers for the context; Cuando
  the maintenance lists what it fixes one by one; Entonces `maintenance.md` names it: the old address is replaced by
  the plugin's in the lines of «Cómo conectarte», with an exact replacement and nothing else of `guia.md`; for any other
  account, it is said as the context owner's

By the brief's contract (field 3): in plugins/decisionbits-local/skills/session/maintenance.md, the table that follows
«**One by one, with its question**» has a row whose first cell contains «Cómo conectarte» and whose second cell
contains «exact replacement» and «The context owner's». That the conversation does it so is left to the verification
on screen. How the scenario is read is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P49_maintenance.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (only Informe, Montaje and principal)

ROOT = pathlib.Path(__file__).resolve().parents[2]
MAINTENANCE = ROOT / "plugins" / "decisionbits-local" / "skills" / "session" / "maintenance.md"
ANCHOR = "**One by one, with its question**"


def table():
    """The rows (lists of cells) of the first table after the anchor, without header or separator; None if there is
    none."""
    if not MAINTENANCE.is_file():
        raise flow.Montaje(f"{MAINTENANCE.relative_to(ROOT)} is not there")
    lines = MAINTENANCE.read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if ANCHOR in l), None)
    if start is None:
        return None
    rows, inside = [], False
    for l in lines[start + 1:]:
        if l.strip().startswith("|"):
            inside = True
            rows.append([c.strip() for c in l.strip().strip("|").split("|")])
        elif inside:
            break
        elif l.strip():
            return None   # after the anchor comes something else before a table
    if len(rows) < 2:
        return None
    return rows[2:] if set(rows[1][0]) <= set("-: ") else rows[1:]


def scenarios(inf):
    # 5 · A row of the «One by one» table with «Cómo conectarte» in the first cell and «reemplazo exacto» and «Del
    #     responsable de contexto» in the second (in English since P62: «exact replacement» and «The context owner's»)
    problems = []
    rows = table()
    if rows is None:
        problems.append(f"maintenance.md has no table right after «{ANCHOR}»")
    else:
        its_rows = [f for f in rows if f and "Cómo conectarte" in f[0]]
        if not its_rows:
            problems.append("no row of the «One by one» table has «Cómo conectarte» in its first cell")
        elif not any(len(f) > 1 and "exact replacement" in f[1] and "The context owner's" in f[1] for f in its_rows):
            problems.append("the «Cómo conectarte» row does not say in its second cell «exact replacement» and «The "
                            "context owner's»: " + " | ".join(" | ".join(f)[:200] for f in its_rows))
    inf.escenario("The maintenance fixes it with the yes", problems)


if __name__ == "__main__":
    flow.principal("P49", scenarios)
