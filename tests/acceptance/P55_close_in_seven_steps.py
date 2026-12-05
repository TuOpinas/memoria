#!/usr/bin/env python3
"""P55 · The close in seven steps, run in the container (the piece's scenarios, row S7 of the simplification
review, decisions shared-memory/plugin-memoria#2026-12-01-4 and #2026-12-01-14, from the brief of P54 and P55).

- The close has seven steps. Given `session/close.md`, Then «Close the session» numbers seven steps: what exists
  only in the conversation, the log entry, the decisions, the project's status and next steps, the project's line in
  area.md, the headers, and rotation; none of them is the board's queue, the loose notes, transfers between roots or the
  area's status, which is rewritten only when its responsible asks.
- No question about loose notes. Given a close whose «escribio» names a taller note nothing cites, When it is checked
  with --comprobar, Then the output has no «sin_citar».
- One rule for complex questions. Given `session/SKILL.md`, Then it says that on a complex question the session
  considers other areas and projects and says what it did not read.
- One path, in the container. Given the plugin, Then `session/sin-consola-sesion.md` is gone and nothing names it;
  `session/SKILL.md` and `session/close.md` open and close with device_stage_files and device_commit_files and tell
  nothing to download or run on the computer.
- open.py does not send work to the computer. Given a root the console does not see, Then open.py does not name the
  annex that is gone; Given a full opening over a copy with the root behind the plugin, Then its RESPONSE brings the
  method up to date from the container, never by running anything on the computer.
- The opening offers no review of permissions. Given the administrator of a root in Google Drive, When the opening
  runs, Then it prints no «PERMISOS» line and asks nothing about permissions.
- The close goes back with device_commit_files. Given a copy with proyecto.md registered with mirror.py, When close.py
  writes over it, Then its «respuesta» puts the return first and `mirror.py devolver` lists the files with their
  expectedMtimeMs.
- On a copy, whether a path exists is answered by the folder's listing, never by what was copied (Juanjo,
  2026-12-02). Given a development project whose «Prototipos» was not copied, When its folder's listing (noted with
  `mirror.py listado`) has it, Then the opening does not say it is missing; When the listing lacks it, Then it
  says so; When no listing covers it, Then it says it could not be checked, never that it is missing. Given a
  document in the copy that the listing lacks and the session did not create, When the close names it in «escribio»,
  Then it is refused, and one declared new with `mirror.py nuevo` is accepted. Given the follow-up file in the
  listing and not in the copy, When `follow_up.py` runs, Then it stops and asks to stage it.
- The board's mark is internal. Given a close, When close.py writes, Then its «respuesta» still asks to write the
  mark in the board's «cierres», and the closing box has no row about the board (Juanjo, 2026-12-02).

Usage, from the repository root: python3 -I tests/acceptance/P55_close_in_seven_steps.py (0 passes, 1 fails, 2 could not
be set up).
"""
import atexit, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SKILLS = PLUGIN / "skills"
SESSION = SKILLS / "session"
CLOSE, OPEN, MIRROR = SESSION / "close.py", SESSION / "open.py", PLUGIN / "mirror.py"
PROJECT = "ventas/campana"
ANA = "ana@muestra.mx"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
DRIVE = "/Users/ana/Library/CloudStorage/GoogleDrive-ana@muestra.mx/Shared drives/Muestra"


class SetupError(Exception):
    pass


def new_root(method="# Método de trabajo · versión 1.0.0\n"):
    for f in (CLOSE, OPEN, MIRROR):
        if not f.is_file():
            raise SetupError(f"{f} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p55-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "Muestra"
    files = {
        "guia.md": HEADER + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": method,
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROJECT}/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                  "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                  "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROJECT}/sesiones.md": HEADER + "# Sesiones\n",
        f"{PROJECT}/decisiones.md": HEADER + "# Decisiones\n",
        f"{PROJECT}/taller/notas-sueltas.md": HEADER + "# Notas sueltas\n\nAlgo que nadie cita.\n",
    }
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    return root


def run(*args, env=None):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", env=env)
    return r.returncode, r.stdout


def last_json(out):
    try:
        return json.loads(out.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {}


def text(path):
    try:
        return (SKILLS / path).read_text(encoding="utf-8")
    except OSError as ex:
        raise SetupError(f"{path} cannot be read: {ex}")


def close_part(t):
    """The part «Close the session» of close.md (or «Cerrar sesión», the old one), up to the next one of its level."""
    m = re.search(r"^## (Close the session|Cerrar sesi[oó]n)\b.*?(?=^## |\Z)", t, re.M | re.S)
    return m.group(0) if m else ""


SEVEN = [r"conversation|conversación", r"log|sesiones\.md", r"decision", r"status|Estatus", r"area\.md", r"header|cabecera", r"rotat"]
OUT_OF_IT = [r"queue|cola", r"loose|sueltas|sin_citar", r"transfer|traspaso", r"area's status|Estatus.{0,5}del área"]


def seven_steps(p):
    c = close_part(text("session/close.md"))
    if not c:
        raise SetupError("close.md has no part «Close the session»")
    steps = re.findall(r"^\*\*(\d+)\. ([^*]+)\*\*", c, re.M)
    numbers = [int(n) for n, _ in steps]
    if numbers != list(range(1, 8)):
        p.append(f"the close's steps are {numbers}, not 1 to 7")
        return
    for i, (pattern, (_, title)) in enumerate(zip(SEVEN, steps), 1):
        if not re.search(pattern, title, re.I):
            p.append(f"step {i} is «{title}», not the expected one ({pattern})")
    for _, title in steps:
        for pattern in OUT_OF_IT:
            if re.search(pattern, title, re.I):
                p.append(f"a step of the close is still «{title}»")
    if not re.search(r"only when its responsible asks", text("session/close.md") + text("session/SKILL.md"), re.I):
        p.append("neither close.md nor SKILL.md says that the area's Estatus is rewritten only when its responsible asks")


def no_loose_notes(p):
    root = new_root()
    f = root.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: notas.\nAvances: una nota.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "escribio": ["taller/notas-sueltas.md"]}, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", "--comprobar")
    j = last_json(out)
    if rc != 0 or not j.get("comprobado"):
        p.append(f"--comprobar exited with {rc}: {out.strip()[-300:]}")
    if "sin_citar" in j:
        p.append("--comprobar still returns «sin_citar»: the question about loose notes remains")


def complex_rule(p):
    if not re.search(r"complex question.{0,200}other areas and projects.{0,200}did not read", text("session/SKILL.md"), re.I | re.S):
        p.append("session/SKILL.md lacks the rule: on a complex question, look at other areas and projects and say what was not read")


def one_path(p):
    if (SESSION / "sin-consola-sesion.md").exists():
        p.append("session/sin-consola-sesion.md still exists")
    for f in PLUGIN.rglob("*"):
        if f.is_file() and f.suffix in (".md", ".py", ".sh", ".json", ".html") and "sin-consola-sesion" in f.read_text(encoding="utf-8", errors="replace"):
            p.append(f"{f.relative_to(PLUGIN)} still names sin-consola-sesion.md")
    skill, close_md = text("session/SKILL.md"), text("session/close.md")
    for name, t in (("SKILL.md", skill), ("close.md", close_md)):
        if "device_bash" in t or "DESCARGA" in t or "DOWNLOAD" in t or "$HOME/memoria" in t:
            p.append(f"session/{name} still tells to download or run something on the computer (device_bash, DESCARGA or $HOME/memoria)")
    if "device_stage_files" not in skill:
        p.append("session/SKILL.md does not open by bringing the copy with device_stage_files")
    if "device_commit_files" not in close_md or "mirror.py devolver" not in close_md:
        p.append("session/close.md does not return what was written with mirror.py devolver and device_commit_files")


def open_without_computer(p):
    root = new_root()
    rc, out = run(OPEN, "/no/existe/Muestra", PROJECT, "--cuenta", ANA)
    if "sin-consola-sesion" in out:
        p.append("with a root the console does not see, open.py still names sin-consola-sesion.md")
    outputs = root.parent / "salidas"
    outputs.mkdir()
    env = dict(os.environ, MEMORIA_SALIDAS=str(outputs))
    line = (PLUGIN / "metodo.md").read_text(encoding="utf-8").split("\n", 1)[0]
    rc, out = run(OPEN, root, PROJECT, "--cuenta", ANA, "--plugin", line, "--sin-fechas", "--origen", DRIVE, env=env)
    resp = out.split("RESPONSE", 1)[-1]
    if rc != 0:
        p.append(f"the full opening over a copy exited with {rc}: {out.strip()[-300:]}")
    if "device_commit_files" not in resp:
        p.append("with the root behind, the RESPONSE of the full opening does not bring the method up to date with device_commit_files")
    if re.search(r"device_bash|\$HOME/memoria|DESCARGA|DOWNLOAD", resp):
        p.append("the RESPONSE of the full opening sends something to the computer")


def no_permissions(p):
    root = new_root()
    rc, out = run(OPEN, root, PROJECT, "--cuenta", ANA, "--origen", DRIVE)
    if rc != 0:
        p.append(f"open.py exited with {rc}: {out.strip()[-300:]}")
    if "PERMISOS:" in out or "PERMISSIONS:" in out:
        p.append("the opening still prints the PERMISSIONS (PERMISOS) line to the administrator of a root in Drive")
    if re.search(r"Reviso ahora los permisos|Permisos de Drive", out):
        p.append("the opening still offers to review the permissions")


def goes_back(p):
    root = new_root()
    copy = root.parent / "copia" / "Muestra"
    shutil.copytree(root, copy)
    outputs = root.parent / "salidas"
    outputs.mkdir()
    rels = [f"{PROJECT}/{n}" for n in ("proyecto.md", "sesiones.md")]
    args = []
    for r_ in rels:
        args += [r_, "1764000000000", str((copy / r_).stat().st_size)]
    rc, out = run(MIRROR, "registrar", copy, *args)
    if rc != 0:
        raise SetupError(f"mirror.py registrar exited with {rc}: {out.strip()[-200:]}")
    f = root.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "proyecto": {"estatus": "2026-12-01 · **El plan está escrito.**"}}, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, copy, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--abierto", "2026-12-01T09:00:00-06:00")
    j = last_json(out)
    if rc != 0:
        p.append(f"close.py over the copy exited with {rc}: {out.strip()[-300:]}")
        return
    resp = j.get("respuesta") or []
    first = resp[0] if isinstance(resp, list) and resp else str(resp)
    if "devolver" not in str(first) or "device_commit_files" not in str(first):
        p.append(f"close.py's «respuesta» does not put the return with device_commit_files first: «{str(first)[:200]}»")
    # review of F12: a retry after mtime-drift never repeats the old Estatus over a live file
    if "never with the old status" not in str(first):
        p.append(f"the return does not say that a retry after mtime-drift never repeats the old Estatus: «{str(first)[:300]}»")
    rc, out = run(MIRROR, "devolver", copy, DRIVE, "--salidas", outputs)
    try:
        d = json.loads(out)
    except ValueError:
        p.append(f"mirror.py devolver did not give JSON: {out.strip()[-200:]}")
        return
    entries = [e for batch in d.get("lotes") or [] for e in batch]
    returned = {e.get("devicePath", "").replace(DRIVE + "/", ""): e for e in entries}
    for r_ in rels:
        e = returned.get(r_)
        if not e:
            p.append(f"mirror.py devolver does not return {r_}")
        elif "expectedMtimeMs" not in e:
            p.append(f"{r_} is returned without expectedMtimeMs: it would overwrite what someone else wrote")


FOLLOW_UP = PLUGIN / "skills" / "development" / "follow_up.py"
DEVELOPMENT = ("\n## Desarrollo\nRepositorios: muestra/campana\n\nDiseño: ventas/campana/entregables/diseno.md\n\n"
               "Prototipos: ventas/campana/entregables/proto.html\n\nPlan: ventas/campana/entregables/plan.md\n\n"
               "Seguimiento: ventas/campana/entregables/seguimiento.md\n\n"
               "Acepta: Ana Pérez (ana@muestra.mx)\n\nConstruye: Ana Pérez (ana@muestra.mx)\n")


def development_copy():
    """A root with a development project and its copy, without proto.html or seguimiento.md, as an opening leaves it."""
    root = new_root()
    pm = root / PROJECT / "proyecto.md"
    pm.write_text(pm.read_text(encoding="utf-8") + DEVELOPMENT, encoding="utf-8")
    for n, txt in (("diseno.md", "# Diseño\n"), ("proto.html", "<html></html>\n"), ("seguimiento.md", "# Seguimiento\n"),
                   ("plan.md", "# Plan\n\n## Piezas\n\n| Pieza | Qué entrega |\n|---|---|\n| P1 · Algo | algo |\n")):
        (root / PROJECT / "entregables" / n).parent.mkdir(parents=True, exist_ok=True)
        (root / PROJECT / "entregables" / n).write_text(HEADER + txt, encoding="utf-8")
    copy = root.parent / "copia" / "Muestra"
    shutil.copytree(root, copy)
    for n in ("proto.html", "seguimiento.md"):
        (copy / PROJECT / "entregables" / n).unlink()
    return root, copy


def list_folder(root, copy, folder, remove=()):
    """The recursive device_list_dir of a folder of the root, without the paths in «remove», noted in the copy."""
    entries = [{"name": f.relative_to(root / folder).as_posix(), "type": "file", "mtimeMs": 1764000000000}
               for f in sorted((root / folder).rglob("*")) if f.is_file()
               and f.relative_to(root).as_posix() not in remove]
    listing = copy.parent / f"listado-{folder.replace('/', '-')}.json"
    listing.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    rc, out = run(MIRROR, "listado", copy, folder, listing)
    if rc != 0:
        raise SetupError(f"mirror.py listado exited with {rc}: {out.strip()[-200:]}")


def open_copy(copy):
    rc, out = run(OPEN, copy, PROJECT, "--cuenta", ANA, "--sin-fechas")
    warnings = [l for l in out.split("\n") if "Desarrollo:" in l]
    return rc, out, " ".join(warnings)


def exists_by_the_listing(p):
    root, copy = development_copy()
    rc, out, w = open_copy(copy)
    if "proto.html" in w and "no existe" in w:
        p.append(f"without a listing, the opening takes what was not copied as missing: «{w[:200]}»")
    elif "proto.html" not in w:
        p.append(f"without a listing, the opening does not say it could not check the prototype: «{w[:200]}»")
    list_folder(root, copy, PROJECT)
    rc, out, w = open_copy(copy)
    if rc != 0:
        p.append(f"open.py exited with {rc}: {out.strip()[-200:]}")
    if "proto.html" in w:
        p.append(f"with the listing that has it, the opening still warns about the prototype: «{w[:200]}»")
    list_folder(root, copy, PROJECT, remove={f"{PROJECT}/entregables/proto.html"})
    rc, out, w = open_copy(copy)
    if not ("proto.html" in w and "no existe" in w):
        p.append(f"with a listing without the prototype, the opening does not say it is missing: «{w[:200]}»")
    # the close: a document that is in the copy and not in the folder is not taken as written; a new one is
    (copy / PROJECT / "taller").mkdir(parents=True, exist_ok=True)
    (copy / PROJECT / "taller" / "solo-en-la-copia.md").write_text(HEADER + "# x\n", encoding="utf-8")
    f = copy.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: x.\nAvances: y.\nSesión de: Ana Pérez · plugin 2.0.0",
                             "escribio": ["taller/solo-en-la-copia.md"]}, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, copy, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--comprobar")
    if rc != 1 or "solo-en-la-copia.md" not in (last_json(out).get("error") or ""):
        p.append(f"the close takes as existing a document that is only in the copy: code {rc}, {out.strip()[-200:]}")
    run(MIRROR, "nuevo", copy, f"{PROJECT}/taller/solo-en-la-copia.md")
    rc, out = run(CLOSE, copy, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas", "--comprobar")
    if rc != 0:
        p.append(f"the close refuses a document declared new: code {rc}, {out.strip()[-200:]}")
    # the follow-up: the file exists in the folder and not in the copy
    rc, out = run(FOLLOW_UP, copy, PROJECT, "--json")
    if rc != 2 or "seguimiento.md" not in out or "device_stage_files" not in out:
        p.append(f"the follow-up does not ask to bring the file that exists in the folder and not in the copy: code {rc}, {out.strip()[-200:]}")


def internal_mark(p):
    root = new_root()
    f = root.parent / "cambios.json"
    f.write_text(json.dumps({"sesion": "## 2026-12-01\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0"},
                            ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha")
    resp = " ".join(last_json(out).get("respuesta") or [])
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
    if "cierres/" not in resp or "db_write" not in resp:
        p.append("the «respuesta» no longer asks to write the mark in the board's «cierres»")
    if "Tablero:" in resp:
        p.append("the closing box still has a row «Tablero: …»")
    if not re.search(r"Tablero: avisado", text("session/close.md")) is None:
        p.append("close.md still shows the row «Tablero: avisado»")


CASES = [
    ("The close has seven steps", seven_steps),
    ("No question about loose notes", no_loose_notes),
    ("One rule for complex questions", complex_rule),
    ("One path, in the container", one_path),
    ("open.py does not send work to the computer", open_without_computer),
    ("The opening offers no review of permissions", no_permissions),
    ("The close goes back with device_commit_files", goes_back),
    ("The board's mark is internal", internal_mark),
    ("On a copy, what exists is what the listing says", exists_by_the_listing),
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
