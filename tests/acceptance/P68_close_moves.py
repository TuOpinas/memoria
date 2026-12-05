#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026; he decided the «Added:»
cases the same day, in the session that ordered these tests).

- Closing a project moves it (esencial). It goes to `<area>/_ARCHIVO/<proyecto>/`, and its `area/proyecto` and the
  identifiers of its decisions do not change. Opening a session on it finds it, and reopening moves it back.
- Added: the first move into `_ARCHIVO` raises the root's «Versión mínima del plugin».
- Added: a move whose destination already exists is refused.

Through close.py and open.py (plugins/decisionbits-local/skills/session/), as subprocesses with «python3 -I», on a small root written
here in a temporary folder. How each case is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_close_moves.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, datetime, itertools, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402  (only Informe, Montaje and principal)

REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESSION = PLUGIN / "skills" / "session"
CLOSE, OPEN, MAINTENANCE, PERMISSIONS = (SESSION / n for n in ("close.py", "open.py", "maintenance.py", "permissions.py"))
MIRROR, VERIFY = PLUGIN / "mirror.py", PLUGIN / "verify.sh"
GENERATOR = PLUGIN / "skills" / "board" / "build_view.py"
ANA, PEDRO, ROSA = "ana@prueba.mx", "pedro@prueba.mx", "rosa@prueba.mx"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
# what a reader says when it does not find something
NOT_THERE = re.compile(r"no existe|no se encuentra|no se pudo leer|sin carpeta|no está|no hay carpeta|does not exist|is not found|could not be read", re.I)
_n = itertools.count(1)

SALES = ("ventas", "Las ventas", "Ana Pérez")
PURCHASING = ("compras", "Las compras", "Pedro Gil")
EVENTS = ("eventos", "Archivada el 2026-11-01. Los eventos de la casa", "Ana Pérez")


# ---------- the sample root (P57's and P66's, with today's table of areas: column «Acceso») ----------
def today(minus=0):
    """Today (or «minus» days ago) in the organization's zone, as close.py computes it."""
    try:
        from zoneinfo import ZoneInfo
        d = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date()
    except Exception as ex:   # without zoneinfo or tzdata the close's date cannot be computed
        raise flow.Montaje(f"the zone America/Mexico_City does not load: {ex}")
    return (d - datetime.timedelta(days=minus)).isoformat()


def guide(areas=(SALES, PURCHASING), extra=""):
    rows = "".join(f"| {a} | {q} | {r} | — | abierta |\n" for a, q, r in areas)
    return (HEADER + "# Prueba · esta carpeta\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Acceso |\n|---|---|---|---|---|\n" + rows +
            "\n## Quién responde por qué\n- Contexto común: Ana Pérez (ana@prueba.mx).\n\n"
            "## Quién es quién\n- Ana Pérez · ana@prueba.mx\n- Pedro Gil · pedro@prueba.mx\n- Rosa Díaz · rosa@prueba.mx\n"
            + extra)


def area_md(title, projects, status="2026-11-20 · **En marcha.**"):
    lines = "".join(f"- `{p}/` — {d}\n" for p, d in projects)
    return HEADER + f"# {title}\n\n## Estatus\n{status}\n\n## Proyectos\n{lines}"


def package(path, title, status="2026-11-20 · **Empezado.**", steps="- Escribir el plan.\n", owner="Ana Pérez",
            collaborates=None, date="2026-11-20"):
    """A whole project: proyecto.md, decisiones.md, sesiones.md and its folders (the keys that end in «/»)."""
    hdr = HEADER.replace("2026-11-20", date)
    who = f"Responsable: {owner}\n" + (f"Colabora: {collaborates}\n" if collaborates else "")
    return {
        f"{path}/proyecto.md": hdr + f"# {title}\n\n## Estatus\n{status}\n\n## Objetivo\nHacer {title.lower()}.\n\n"
                               f"## Siguientes pasos\n{steps}\n## Quién participa\n{who}",
        f"{path}/decisiones.md": hdr + f"# Decisiones\n\n## {date} · Se hace {title.lower()}\nDecidió: {owner}\n"
                                 "Por qué: hace falta.\n",
        f"{path}/sesiones.md": hdr + f"# Sesiones\n\n## {date}\nTema: arranque.\nAvances: empezado.\n"
                               f"Sesión de: {owner} · plugin 2.0.0\n",
        f"{path}/entregables/": None, f"{path}/taller/": None, f"{path}/fuentes/": None,
    }


def new_root(files, *scripts):
    """Writes the root in a new temporary folder. «scripts»: the ones the case runs, which must be there."""
    for f in scripts:
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(REPO)} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p68-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    root.mkdir()
    for path, text in files.items():
        p = root / path
        if path.endswith("/"):
            p.mkdir(parents=True, exist_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    return root


def snapshot(root):
    """Each file and folder of the root with its content: to see that nothing was written or moved."""
    return {p.relative_to(root).as_posix() + ("/" if p.is_dir() else ""): (None if p.is_dir() else p.read_bytes())
            for p in sorted(root.rglob("*"))}


def differs(before, after):
    """The paths that appeared, disappeared or changed content between two snapshots."""
    return sorted(k for k in set(before) | set(after) if k not in before or k not in after or before[k] != after[k])


# ---------- running the scripts ----------
def run(*args, program=None):
    """Runs a script of the plugin with «python3 -I» (or with «bash» if program="bash") from the repository root."""
    cmd = ["bash", *map(str, args)] if program == "bash" else [sys.executable, "-I", *map(str, args)]
    try:
        r = subprocess.run(cmd, cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, errors="replace", timeout=180)
    except subprocess.TimeoutExpired:
        return None, "took more than 180 seconds"
    return r.returncode, r.stdout


def last_json(out):
    try:
        j = json.loads((out or "").strip().splitlines()[-1])
        return j if isinstance(j, dict) else {}
    except (ValueError, IndexError):
        return {}


def close(root, project, changes, account=ANA):
    f = root.parent / f"cambios-{next(_n)}.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    rc, out = run(CLOSE, root, project, f, "--cuenta", account, "--cualquier-fecha", "--sin-rotar")
    return rc, out, last_json(out)


def session_entry(h, topic="el cierre", who="Ana Pérez"):
    return f"## {h}\nTema: {topic}.\nAvances: hecho.\nSesión de: {who} · plugin 2.0.0"


def moved(j, src, a):
    return any(isinstance(m, dict) and m.get("de") == src and m.get("a") == a for m in (j.get("movidos") or []))


def headings(p):
    return re.findall(r"^## \d{4}-\d{2}-\d{2} · .*$", p.read_text(encoding="utf-8"), re.M) if p.is_file() else None


def block(out, name):
    """The block «=== NAME …» of an output, up to the next «=== »."""
    m = re.search(r"^=== " + re.escape(name) + r".*?(?=^=== |\Z)", out or "", re.M | re.S)
    return m.group(0) if m else ""


def short(out):
    """The last thing a script said: from close.py's JSON, its «error» or what it wrote and moved."""
    j = last_json(out or "")
    if j:
        return (f"error «{str(j['error'])[:300]}»" if j.get("error")
                else f"written {j.get('escritos')!r}, moved {j.get('movidos')!r}")
    return " | ".join(l for l in (out or "").strip().splitlines()[-3:])[:400]


# ---------- the cases ----------
PROJECT, ARCHIVED = "ventas/campana", "ventas/_ARCHIVO/campana"


def sample(guide_extra=""):
    a = {"guia.md": guide(extra=guide_extra), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package(PROJECT, "Campaña"))
    a[f"{PROJECT}/decisiones.md"] = (HEADER + "# Decisiones\n\n## 2026-11-25 · El plan va por correo\nDecidió: Ana Pérez\n"
                                      "Por qué: llega a más gente.\n\n## 2026-11-20 · Se hace la campaña\nDecidió: Ana Pérez\n"
                                      "Por qué: hace falta.\n")
    return a


def closing_changes(h):
    return {"sesion": session_entry(h, "el cierre de la campaña"),
            "proyecto": {"estatus": f"{h} · **Proyecto terminado el {h}.** Cumplió su objetivo."}}


def close_moves(p):
    h = today()
    root = new_root(sample(), CLOSE, OPEN)
    before = headings(root / PROJECT / "decisiones.md")
    rc, out, j = close(root, PROJECT, closing_changes(h))
    if rc != 0:
        p.append(f"the close exited with {rc}, not with 0: {short(out)}")
    pm = root / ARCHIVED / "proyecto.md"
    if not pm.is_file():
        p.append(f"after closing, {ARCHIVED}/proyecto.md does not exist")
    elif f"**Proyecto terminado el {h}.**" not in pm.read_text(encoding="utf-8"):
        p.append(f"{ARCHIVED}/proyecto.md does not carry the new Estatus («Proyecto terminado el {h}.»)")
    if (root / PROJECT).exists():
        p.append(f"after closing, {PROJECT} is still in view")
    if not moved(j, PROJECT, ARCHIVED):
        p.append(f"the JSON does not carry «movidos» with {{de: {PROJECT}, a: {ARCHIVED}}}: {j.get('movidos')!r}")
    after = headings(root / ARCHIVED / "decisiones.md")
    if after != before:
        p.append(f"the headings «## fecha · título» of decisiones.md changed or are not in {ARCHIVED}: {after!r}")
    # the opening finds it by its usual area/project
    rc, out = run(OPEN, root, PROJECT, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py {PROJECT} exited with {rc}: {short(out)}")
    if not re.search(r"^=== PROJECT ventas/campana/proyecto\.md\s*$", out or "", re.M):
        p.append("the opening does not print «=== PROJECT ventas/campana/proyecto.md» (the logical path, without _ARCHIVO)")
    missing = [l for l in (out or "").splitlines() if NOT_THERE.search(l) and re.search(r"campana|proyecto", l)]
    if missing:
        p.append(f"the opening says that the project is not there: «{missing[0][:200]}»")
    # reopening brings it back into view: an Estatus that does not start with a closing mark
    rc, out, j = close(root, PROJECT, {"sesion": session_entry(h, "se retoma la campaña"),
                                         "proyecto": {"estatus": f"{h} · **Se retoma el proyecto.** Hay una segunda campaña."}})
    if rc != 0:
        p.append(f"reopening exited with {rc}, not with 0: {short(out)}")
    if not (root / PROJECT / "proyecto.md").is_file():
        p.append(f"after reopening, {PROJECT}/proyecto.md does not exist")
    if (root / ARCHIVED).exists():
        p.append(f"after reopening, {ARCHIVED} still exists")
    if not moved(j, ARCHIVED, PROJECT):
        p.append(f"reopening does not carry «movidos» with {{de: {ARCHIVED}, a: {PROJECT}}}: {j.get('movidos')!r}")


def version(text):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in m.groups()) if m else None


def minimal(root):
    """The version the first paragraph of the section «Versión mínima del plugin» of guia.md starts with, or None."""
    m = re.search(r"^## Versión mínima del plugin[ \t]*\n+[ \t]*(\d+\.\d+\.\d+)",
                  (root / "guia.md").read_text(encoding="utf-8"), re.M)
    return version(m.group(1)) if m else None


def raises_the_minimum(p):
    if not CLOSE.is_file():
        raise flow.Montaje(f"{CLOSE.relative_to(REPO)} is missing")
    m = re.search(r'^ESTE_PLUGIN\s*=\s*"(\d+\.\d+\.\d+)"', CLOSE.read_text(encoding="utf-8"), re.M)
    if not m:
        raise flow.Montaje("close.py does not have the line ESTE_PLUGIN = \"x.y.z\" that release.sh sets")
    expected = min((2, 0, 0), version(m.group(1)))
    text = ".".join(map(str, expected))
    h = today()
    for case, extra in (("without the section", ""),
                        ("with a lower one (1.26.0)",
                         "\n## Versión mínima del plugin\n1.26.0. Con un plugin anterior, esta carpeta se lee y se consulta, "
                         "pero no se escribe nada.\n")):
        root = new_root(sample(extra), CLOSE)
        rc, out, j = close(root, PROJECT, closing_changes(h))
        if rc != 0 or not (root / ARCHIVED).is_dir():
            p.append(f"{case}: the close did not move the project to {ARCHIVED} (it exited with {rc}): {short(out)}")
        v = minimal(root)
        if v != expected:
            p.append(f"{case}: after the first move into _ARCHIVO, guia.md does not say «Versión mínima del plugin» {text} "
                     f"(the lower of 2.0.0 and close.py's ESTE_PLUGIN): it says {'.'.join(map(str, v)) if v else 'nothing'}")


def target_taken(p):
    a = sample()
    a[f"{ARCHIVED}/proyecto.md"] = (HEADER + "# Campaña de 2025\n\n## Estatus\n"
                                     "2025-12-20 · **Proyecto terminado el 2025-12-20.**\n")
    root = new_root(a, CLOSE)
    before = snapshot(root)
    rc, out, j = close(root, PROJECT, closing_changes(today()))
    if rc == 0:
        p.append(f"with {ARCHIVED}/ already taken, the close exited with 0: it had to be refused")
    if not j.get("error"):
        p.append(f"the JSON does not carry «error»: {short(out)}")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"with the target taken something was written or moved: {', '.join(changes[:6])}")


def scenarios(inf):
    p = []
    close_moves(p)
    inf.escenario("Closing a project moves it (esencial)", p)
    p = []
    raises_the_minimum(p)
    inf.escenario("Added: the first move into _ARCHIVO raises the root's «Versión mínima del plugin»", p)
    p = []
    target_taken(p)
    inf.escenario("Added: a move whose destination already exists is refused", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
