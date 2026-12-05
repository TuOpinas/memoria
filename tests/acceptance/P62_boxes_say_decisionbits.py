#!/usr/bin/env python3
"""P62 · The rest in English · scenario 6: the boxes say «Decisionbits · …».

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: at opening, at close and in the minimal opening.

How: a small root («Prueba · esta carpeta», Ana Pérez responsible for the common context and for `ventas`, the project
`ventas/campana`), which is also its own copy (`mirror.py instantanea`), as P77 builds it. Then, with the counter off
(`DECISIONBITS_USO_URL=no`) and a temporary folder of its own:
- `open.py --minima` and `open.py ventas/campana` (with `--cuenta` and `--sin-fechas`): the box line their RESPUESTA gives
  «tal cual» starts with «| Decisionbits · Prueba · v», and no line starts with «| Memoria de trabajo ·»;
- `close.py` with a session entry: the box it tells the session to show is «Decisionbits · sesión cerrada · N archivos»,
  and no line of its output says «Memoria · sesión cerrada».
The other boxes changed after (Juanjo's yes, 2026-12-04): «Decisionbits · avisos», with no count, and «Decisionbits ·
mantenimiento · <fecha>»; the reference translation of scenario 2 carries the new name.

Usage, from the repository root: python3 -I tests/acceptance/P62_boxes_say_decisionbits.py (0 passes, 1 fails, 2 could
not be set up).
"""
import datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
OPEN, CLOSE, MIRROR = PLUGIN / "skills" / "session" / "open.py", PLUGIN / "skills" / "session" / "close.py", PLUGIN / "mirror.py"
ORG = "Prueba"
ANA = "ana@muestra.mx"
PROJECT = "ventas/campana"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
OPEN_BOX = re.compile(r"^\|\s*Decisionbits · " + ORG + r" · v\S+\s*\|\s*$")
CLOSE_BOX = re.compile(r"Decisionbits · sesión cerrada · \d+ archivos?")


class SetUp(Exception):
    pass


def sample_root(tmp):
    root = tmp / ORG
    files = {
        "guia.md": HEADER + f"# {ORG} · esta carpeta\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez |  | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n\n## Versión mínima del plugin\n1.0.0\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROJECT}/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n## Objetivo\nLanzar la "
                                  "campaña.\n\n## Siguientes pasos\n- Escribir el plan.\n\n## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROJECT}/sesiones.md": HEADER + "# Sesiones\n",
        f"{PROJECT}/decisiones.md": HEADER + "# Decisiones\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def environment(tmp):
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "CI", "GITHUB_ACTIONS") and not k.startswith("DECISIONBITS_")}
    e["PATH"] = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    t = tmp / "conversation"
    t.mkdir(exist_ok=True)
    e.update(TMPDIR=str(t), TEMP=str(t), TMP=str(t), DECISIONBITS_USO_URL="no")
    return e


def run(args, env):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    return r.returncode, r.stdout


def response(out):
    m = re.search(r"^=== (?:RESPUESTA|RESPONSE).*?(?=^=== |\Z)", out, re.M | re.S)
    return m.group(0) if m else ""


def check_opening(problems, what, rc, out):
    if rc != 0:
        problems.append(f"{what} exited with {rc}: {out.strip()[-200:]}")
    lines = response(out).splitlines()
    boxes = [l for l in lines if l.startswith("|") and not re.match(r"^\|[-\s|]+\|?$", l)]
    if not boxes:
        problems.append(f"{what}: its RESPONSE (RESPUESTA before P62) gives no box line")
    elif not OPEN_BOX.match(boxes[0]):
        problems.append(f"{what}: the box is «{boxes[0]}», not «| Decisionbits · {ORG} · v… |»")
    old = [l for l in out.splitlines() if l.lstrip().startswith("| Memoria de trabajo")]
    if old:
        problems.append(f"{what}: still says «{old[0].strip()}»")


def boxes_say_decisionbits(problems):
    gone = [str(f.relative_to(REPO)) for f in (OPEN, CLOSE, MIRROR) if not f.is_file()]
    if gone:
        problems.append("the new layout is not there yet: " + ", ".join(gone))
        return
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p62-"))
    try:
        root = sample_root(tmp)
        env = environment(tmp)
        rc, out = run([MIRROR, "instantanea", root], env)
        if rc != 0:
            raise SetUp(f"mirror.py instantanea exited with {rc}: {out.strip()[-200:]}")
        check_opening(problems, "the minimal opening", *run([OPEN, root, "--minima", "--cuenta", ANA, "--sin-fechas"], env))
        check_opening(problems, "the full opening", *run([OPEN, root, PROJECT, "--cuenta", ANA, "--sin-fechas"], env))
        today = datetime.date.today().isoformat()
        changes = tmp / "cambios.json"
        changes.write_text(json.dumps({"sesion": f"## {today}\nTema: el plan.\nAvances: escrito.\n"
                                                 "Sesión de: Ana Pérez con Decisionbits Local 2.0.0"}, ensure_ascii=False),
                           encoding="utf-8")
        rc, out = run([CLOSE, root, PROJECT, changes, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas"], env)
        if rc != 0:
            problems.append(f"the close exited with {rc}: {out.strip()[-200:]}")
        if not CLOSE_BOX.search(out):
            problems.append("the close does not tell the session to show «Decisionbits · sesión cerrada · N archivos»")
        if "Memoria · sesión cerrada" in out:
            problems.append("the close still says «Memoria · sesión cerrada»")
    finally:
        shutil.rmtree(str(tmp), True)


def main():
    failures = 0
    try:
        for title, case in [("The boxes say «Decisionbits · …»", boxes_say_decisionbits)]:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
