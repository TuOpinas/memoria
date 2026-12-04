#!/usr/bin/env python3
"""P57 · A close from an account outside the project is refused (the piece's scenarios, decision
shared-memory/plugin-memoria#2026-12-01, point 7 of the scope, and row S5 of the simplification review).

- Who answers for the area writes. Given the responsible of the project's area in guia.md's table, When they close a
  session, Then the entry is written, as today.
- Who collaborates in the area writes. Given an account in the area's «Colabora» column, When it closes, Then the
  entry is written.
- Who collaborates in the project writes. Given an account named only in the project's «Colabora:» line, When it
  closes, Then the entry is written.
- Someone from another area is refused. Given the responsible of another area, When they close in this project,
  Then `close.py` writes nothing, exits with 1, and its error says who writes there (the area's responsible, by
  name) and what to do (be added to «Colabora:» or pass today's work to that person).
- Someone outside the root is refused. Given an account that is in no row of guia.md, When it closes, Then the same.
- A decision is refused too. Given that outside account, When it registers a decision mid-session (only «decisiones»),
  Then `decisiones.md` does not change and the error is the same.
- The check is refused too. Given that outside account, When it calls `--comprobar`, Then it exits with 1 and the
  same error, so the close is not prepared in vain.
- Reading stays open. Given that outside account, When it opens the session (`open.py`), Then the opening runs and
  prints the project.

Through close.py and open.py (plugins/decisionbits-local/skills/session/) over a small root written here in a temporary
folder.
Usage, from the repository root: python3 -I tests/acceptance/P57_close_from_outside.py (0 passes, 1 fails, 2 could not
be set up).
"""
import atexit, json, pathlib, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
SESSION = REPO / "plugins" / "decisionbits-local" / "skills" / "session"
CLOSE, OPEN = SESSION / "close.py", SESSION / "open.py"
PROJECT = "ventas/campana"

ANA, ROSA, MARTA, PEDRO, OTHER = ("ana@muestra.mx", "rosa@muestra.mx", "marta@muestra.mx", "pedro@muestra.mx",
                                  "otra@muestra.mx")
LUIS, FAIR = "luis@muestra.mx", "ventas/feria"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
ROOT = {
    "guia.md": HEADER + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
               "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
               "| ventas | Las ventas | Ana Pérez | Rosa Díaz | todos |\n"
               "| compras | Las compras | Pedro Gil | — | todos |\n\n"
               "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n- Rosa Díaz · rosa@muestra.mx\n"
               "- Marta Ruiz · marta@muestra.mx\n- Pedro Gil · pedro@muestra.mx\n- Luis Romero · luis@muestra.mx\n",
    "metodo.md": "# Método de trabajo · versión 1.0.0\n",
    "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
    "compras/area.md": HEADER + "# Compras\n\n## Proyectos\n",
    "ventas/campana/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                  "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                  "## Quién participa\nResponsable: Ana Pérez\nColabora: Marta Ruiz\n",
    "ventas/campana/sesiones.md": HEADER + "# Sesiones\n",
    # the responsible of a project who is not in their area's row (review of F12, #2026-12-02)
    "ventas/feria/proyecto.md": HEADER + "# Feria\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                "## Objetivo\nIr a la feria.\n\n## Siguientes pasos\n- Reservar.\n\n"
                                "## Quién participa\nResponsable: Luis Romero (ventas)\n",
    "ventas/feria/sesiones.md": HEADER + "# Sesiones\n",
    "ventas/feria/decisiones.md": HEADER + "# Decisiones\n",
    "ventas/campana/decisiones.md": HEADER + "# Decisiones\n",
}
TODAYS_SESSION = {"sesion": "## 2026-12-01\nTema: el plan de la campaña.\nAvances: escrito el plan.\nSesión de: Prueba · plugin 2.0.0"}
DECISION = {"decisiones": ["## 2026-12-01 · La campaña sale en diciembre\nDecidió: Prueba\nPor qué: porque sí."]}


class SetupError(Exception):
    pass


def new_root():
    if not CLOSE.is_file() or not OPEN.is_file():
        raise SetupError(f"close.py and open.py are not in {SESSION}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p57-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in ROOT.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    return root


def close(account, changes, *extra, project=PROJECT):
    """Runs close.py with that account in a new root. Returns (code, JSON or None, output, root)."""
    root = new_root()
    f = root.parent / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(CLOSE), str(root), project, str(f), "--cuenta", account,
                        "--cualquier-fecha", "--sin-rotar", *extra], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    try:
        j = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else None
    except ValueError:
        j = None
    return r.returncode, j, r.stdout, root


def writes(account, who, problems, project=PROJECT):
    rc, j, out, root = close(account, TODAYS_SESSION, project=project)
    text = (root / project / "sesiones.md").read_text(encoding="utf-8")
    if rc != 0 or "## 2026-12-01" not in text:
        problems.append(f"{who} ({account}) could not close: code {rc}, output {out.strip()[-300:]}")


def refused(account, who, changes, file, problems, *extra):
    rc, j, out, root = close(account, changes, *extra)
    before = ROOT[f"{PROJECT}/{file}"]
    after = (root / PROJECT / file).read_text(encoding="utf-8")
    if after != before:
        problems.append(f"{who} ({account}) wrote {file}: it had to stay the same")
    if rc != 1:
        problems.append(f"{who} ({account}): close.py exited with {rc}, not with 1")
    error = (j or {}).get("error") or ""
    if not error:
        problems.append(f"{who} ({account}): the output has no «error»: {out.strip()[-300:]}")
        return
    if "Ana Pérez" not in error:
        problems.append(f"{who} ({account}): the error does not say that Ana Pérez, the area's responsible, writes: «{error}»")
    if "Colabora" not in error:
        problems.append(f"{who} ({account}): the error does not say what to do (be added to «Colabora:»): «{error}»")
    if account not in error:
        problems.append(f"{who} ({account}): the error does not name the refused account: «{error}»")


def opening_agrees(account, project, problems):
    """The opening says the same as the close: the project's responsible writes here (review of F12)."""
    root = new_root()
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), project, "--cuenta", account], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    account_sec = r.stdout.split("=== ACCOUNT IN THE PROJECT", 1)[-1].split("===", 1)[0] if "=== ACCOUNT IN THE PROJECT" in r.stdout else ""
    if r.returncode != 0 or "does not write here" in account_sec or not account_sec.strip():
        problems.append(f"the opening does not say that {account} writes in {project}: code {r.returncode}, «{account_sec.strip()[:200]}»")


def reads(account, problems):
    root = new_root()
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), PROJECT, "--cuenta", account], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    if r.returncode != 0 or "Lanzar la campaña" not in r.stdout:
        problems.append(f"{account} could not open the session to read: code {r.returncode}, {r.stdout.strip()[-200:]}")


CASES = [
    ("The area's responsible closes", lambda p: writes(ANA, "The responsible", p)),
    ("Who collaborates in the area closes", lambda p: writes(ROSA, "Who collaborates in the area", p)),
    ("Who collaborates in the project closes", lambda p: writes(MARTA, "Who collaborates in the project", p)),
    ("The project's responsible closes even when not in the area's row",
     lambda p: writes(LUIS, "The project's responsible", p, FAIR)),
    ("The opening tells the project's responsible that they write",
     lambda p: opening_agrees(LUIS, FAIR, p)),
    ("The responsible of another area does not close here",
     lambda p: refused(PEDRO, "The one from another area", TODAYS_SESSION, "sesiones.md", p)),
    ("An account that is not in the root does not close",
     lambda p: refused(OTHER, "The outside one", TODAYS_SESSION, "sesiones.md", p)),
    ("A decision from an outside account is not registered",
     lambda p: refused(OTHER, "The outside one", DECISION, "decisiones.md", p)),
    ("The check from an outside account is refused",
     lambda p: refused(OTHER, "The outside one", TODAYS_SESSION, "sesiones.md", p, "--comprobar")),
    ("An outside account can still read", lambda p: reads(OTHER, p)),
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
