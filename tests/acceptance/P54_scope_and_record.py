#!/usr/bin/env python3
"""P54 · A short fixed scope, and what is registered (the piece's scenarios, decision
shared-memory/plugin-memoria#2026-12-01-4, from the brief of P54 and P55).

- Ten steps are written. Given a close that leaves «Siguientes pasos» with ten tasks, When close.py writes, Then
  proyecto.md and the log entry are written, as today.
- Eleven are written, and said in one line (shared-memory/plugin-memoria#2026-12-02; changed by
  decisionbits-product/plugin's decision of 2026-12-02 that makes the cap a writing rule the session applies). Given a
  close whose replacements leave eleven tasks, When close.py runs, Then it exits with 0, writes the log entry,
  the decisions and proyecto.md, returns «pasos_de_mas» with eleven, and its answer says in one line that the limit is
  ten and how many it leaves, without asking which leave: weighing a new step is the session's, before the close. A
  numbered list counts as the opening counts it.
- The check counts them without writing. Given the same close, When it is called with --comprobar, Then it exits
  with 0, writes nothing and returns «pasos_de_mas» with eleven.
- A project that already has more is written and said. Given a project with twelve tasks, When a close rewrites only
  its Estatus, Then it is written and returns «pasos_de_mas» with twelve, said in one line and not asked; When the
  close removes two, Then it is written with none.
- A decision mid-session is not stopped by the limit. Given that project with twelve tasks, When a decision is registered
  alone, Then it is written.
- The opening proposes no focus. Given the full opening, Then neither its RESPONSE nor the skill «session» asks for a
  proposal of focuses or «¿por cuál empezamos?».
- What is registered as a decision. Given the contract (`conventions/writing.md`, section 4) and the close
  (`session/close.md`), Then both say a decision is registered only when it changes the scope, is hard to reverse,
  affects another project or person, or replaces an earlier one, and that the rest goes in «Avances».
- The scope is short and fixed. Given the structure of proyecto.md (`writing.md`, section 3), Then «Alcance» changes
  only by a decision that says it extends it, and «Siguientes pasos» holds at most ten.
- A review hands in only what blocks (`review/SKILL.md`).

Usage, from the repository root: python3 -I tests/acceptance/P54_scope_and_record.py (0 passes, 1 fails, 2 could not be
set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
SKILLS = REPO / "plugins" / "decisionbits-local" / "skills"
SESSION = SKILLS / "session"
CLOSE, OPEN = SESSION / "close.py", SESSION / "open.py"
PROJECT = "ventas/campana"
ANA = "ana@muestra.mx"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"


def steps(n):
    return "".join(f"- Paso {i}.\n" for i in range(1, n + 1))


def new_root(n_steps):
    if not CLOSE.is_file() or not OPEN.is_file():
        raise SetupError(f"close.py and open.py are not in {SESSION}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p54-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    files = {
        "guia.md": HEADER + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROJECT}/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                  "## Objetivo\nLanzar la campaña de fin de año.\n\n## Alcance\nEntra: la campaña.\n\n"
                                  f"## Siguientes pasos\n{steps(n_steps)}\n## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROJECT}/sesiones.md": HEADER + "# Sesiones\n",
        f"{PROJECT}/decisiones.md": HEADER + "# Decisiones\n",
    }
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    return root


class SetupError(Exception):
    pass


TODAYS_SESSION = "## 2026-12-01\nTema: el plan.\nAvances: escrito el plan.\nSesión de: Ana Pérez · plugin 2.0.0"
STATUS = "2026-12-01 · **El plan está escrito.**\n- **Siguiente:** lanzarla."
DECISION = {"decisiones": ["## 2026-12-01 · La campaña sale en diciembre\nDecidió: Ana Pérez\nPor qué: porque llega la temporada."]}


def close(n_steps, changes, *extra):
    root = new_root(n_steps)
    before = {p: (root / PROJECT / p).read_text(encoding="utf-8") for p in ("proyecto.md", "sesiones.md", "decisiones.md")}
    f = root.parent / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CLOSE), str(root), PROJECT, str(f), "--cuenta", ANA,
                        "--cualquier-fecha", "--sin-rotar", *extra], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else None
    except ValueError:
        j = None
    after = {p: (root / PROJECT / p).read_text(encoding="utf-8") for p in before}
    return r.returncode, j or {}, r.stdout, before, after


def changes_with(status=True, replacements=None):
    pr = {}
    if status:
        pr["estatus"] = STATUS
    if replacements:
        pr["reemplazos"] = replacements
    return {"sesion": TODAYS_SESSION, "proyecto": pr}


def writes(n_steps, changes, p, what):
    rc, j, out, before, after = close(n_steps, changes)
    if rc != 0 or j.get("error"):
        p.append(f"{what}: close.py exited with {rc}: {out.strip()[-300:]}")
    elif after["sesiones.md"] == before["sesiones.md"] or after["proyecto.md"] == before["proyecto.md"]:
        p.append(f"{what}: it did not write the entry or proyecto.md")


def over_the_cap(n_steps, changes, p, what, left, *extra):
    """The cap never blocks (#2026-12-02): the close writes (nothing with --comprobar), counts in «pasos_de_mas» and
    says it in one line without asking (the cap as a writing rule, decisionbits-product/plugin#2026-12-02-8)."""
    changes = dict(changes, **DECISION)
    rc, j, out, before, after = close(n_steps, changes, *extra)
    if rc != 0 or j.get("error"):
        p.append(f"{what}: close.py exited with {rc}; the limit no longer blocks: {out.strip()[-300:]}")
    if "--comprobar" in extra:
        if after != before:
            p.append(f"{what}: --comprobar wrote something")
    elif any(after[f] == before[f] for f in ("sesiones.md", "decisiones.md", "proyecto.md")):
        p.append(f"{what}: it did not write the entry, the decision or proyecto.md")
    if j.get("pasos_de_mas") != left:
        p.append(f"{what}: «pasos_de_mas» is {j.get('pasos_de_mas')!r}, not {left}")
    resp = " ".join(j.get("respuesta") or []) if isinstance(j.get("respuesta"), list) else str(j.get("respuesta") or "")
    if "--comprobar" not in extra and not (re.search(r"\bten\b|\bdiez\b|\b10\b", resp, re.I) and str(left) in resp):
        p.append(f"{what}: the answer does not say the limit of ten and how many it leaves ({left}): «{resp[:300]}»")
    for line in (j.get("respuesta") or []) if isinstance(j.get("respuesta"), list) else [str(j.get("respuesta") or "")]:
        if "Siguientes pasos" in line and re.search(r"pregunt|cu[aá]les|¿|\bwhich\b|\bask", line, re.I):
            p.append(f"{what}: the answer asks about the steps, and the close only says it: «{line[:300]}»")


def ten_are_written(p):
    writes(9, changes_with(replacements=[{"de": "- Paso 9.\n", "a": "- Paso 9.\n- Paso 10.\n"}]), p, "With ten")


def eleven_are_written_and_said(p):
    over_the_cap(10, changes_with(replacements=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]), p,
                 "With eleven", 11)


def check_counts_them(p):
    over_the_cap(10, changes_with(replacements=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n- Paso 11.\n"}]), p,
                 "With eleven and --comprobar", 11, "--comprobar")


def twelve_are_written_and_said(p):
    over_the_cap(12, changes_with(), p, "Twelve and only the Estatus", 12)
    rc, j, out, before, after = close(10, changes_with(replacements=[{"de": "- Paso 10.\n", "a": "- Paso 10.\n1. Paso 11.\n"}]))
    if j.get("pasos_de_mas") != 11:
        p.append(f"A numbered list does not count as the opening counts it: pasos_de_mas = {j.get('pasos_de_mas')!r}, not 11")
    writes(12, changes_with(replacements=[{"de": "- Paso 11.\n- Paso 12.\n", "a": ""}]), p, "Twelve cut down to ten")


def decision_with_twelve(p):
    rc, j, out, before, after = close(12, DECISION)
    if rc != 0 or "La campaña sale en diciembre" not in after["decisiones.md"]:
        p.append(f"a decision mid-session with twelve tasks was not written: code {rc}, {out.strip()[-300:]}")


def text(path):
    try:
        return (SKILLS / path).read_text(encoding="utf-8")
    except OSError as ex:
        raise SetupError(f"{path} cannot be read: {ex}")


def section(t, number):
    m = re.search(rf"^## {number}\. .*?(?=^## \d+\. |\Z)", t, re.M | re.S)
    return m.group(0) if m else ""


def no_focus(p):
    root = new_root(3)
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), PROJECT, "--cuenta", ANA], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    if r.returncode != 0:
        p.append(f"open.py exited with {r.returncode}: {r.stdout.strip()[-200:]}")
    resp = r.stdout.split("RESPONSE", 1)[-1]
    if re.search(r"propuesta de trabajo|focos|por cuál empezamos|work proposal|focus|which one we start with", resp, re.I):
        p.append("the RESPONSE of the full opening still asks to propose focuses")
    skill = text("session/SKILL.md")
    if re.search(r"Propuesta de trabajo|focos|por cuál empezamos", skill, re.I):
        p.append("session/SKILL.md still proposes focuses at the opening")
    if not re.search(r"proposes no focus|no propone (ningún )?foco", skill, re.I):
        p.append("session/SKILL.md does not say that the opening proposes no focus")


FOUR = [r"changes the scope", r"hard to reverse", r"affects another project or person", r"replaces an earlier one"]


def what_is_registered(p):
    s4 = section(text("conventions/writing.md"), 4)
    if not s4:
        raise SetupError("writing.md has no section 4")
    for pattern in FOUR + [r"Avances"]:
        if not re.search(pattern, s4, re.I):
            p.append(f"writing.md, section 4, does not say «{pattern}»")
    close_md = text("session/close.md")
    for pattern in FOUR:
        if not re.search(pattern, close_md, re.I):
            p.append(f"close.md does not say «{pattern}» when it says what is registered")


def fixed_scope(p):
    s3 = section(text("conventions/writing.md"), 3)
    if not re.search(r"changes only by a decision that says it extends it", s3, re.I):
        p.append("writing.md, section 3, does not say that «Alcance» changes only by a decision that says it extends it")
    if not re.search(r"at most ten", s3, re.I):
        p.append("writing.md, section 3, does not say that «Siguientes pasos» holds at most ten")


def review_blocks(p):
    if not re.search(r"hands in only what blocks", text("review/SKILL.md"), re.I):
        p.append("review/SKILL.md does not say that a review hands in only what blocks")


CASES = [
    ("Ten tasks are written", ten_are_written),
    ("Eleven tasks are written and said without asking", eleven_are_written_and_said),
    ("The check counts them without writing", check_counts_them),
    ("A project with twelve is written and said", twelve_are_written_and_said),
    ("A decision mid-session is not stopped by the limit", decision_with_twelve),
    ("The opening proposes no focus", no_focus),
    ("What is registered as a decision", what_is_registered),
    ("The scope is short and fixed", fixed_scope),
    ("A review hands in only what blocks", review_blocks),
]


def main():
    failures = 0
    try:
        for title, case in CASES:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetupError as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
