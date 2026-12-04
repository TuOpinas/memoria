#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026; he decided the «Added:» case
the same day, in the session that ordered these tests).

- A dormant project is offered three ways out: resume, pause with a review date, or archive without finishing. It is
  closed only with its responsible's decision, which says which steps are dropped and which pass to another project.
- Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el AAAA-MM-DD.»

Through open.py and close.py, as subprocesses, on a small root written here in a temporary folder: `ventas/portal`,
with its last session 60 days ago, two open steps and «Colabora: Rosa Díaz», and `ventas/pausado`, the same but «en pausa».
How it is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_stalled_project.py (0 passes, 1 fails, 2 not set up).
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
PORTAL, ARCHIVED = "ventas/portal", "ventas/_ARCHIVO/portal"
STEPS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def sample():
    ago = today(60)
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("portal", "el portal de clientes"), ("pausado", "el catálogo impreso")]),
         "compras/area.md": area_md("Compras", [("proveedores", "los proveedores")])}
    a.update(package(PORTAL, "Portal", status=f"{ago} · **En marcha.** Falta diseñar y elegir proveedor.", steps=STEPS,
                     collaborates="Rosa Díaz", date=ago))
    a.update(package("ventas/pausado", "Catálogo", steps=STEPS, date=ago,
                     status=f"{ago} · **Proyecto en pausa** hasta el 2027-02-01, fecha de revisión."))
    a.update(package("compras/proveedores", "Proveedores", owner="Pedro Gil"))
    return a


def warnings(root, project):
    rc, out = run(OPEN, root, project, "--cuenta", ANA, "--sin-fechas")
    return rc, out, block(out, "WARNINGS")


def three_exits(line):
    l = line.lower()
    return ("retomar" in l and "pausa" in l and "fecha de revisión" in l and "archivar sin terminar" in l)


def offered(p):
    root = new_root(sample(), OPEN)
    rc, out, av = warnings(root, PORTAL)
    if rc != 0:
        p.append(f"open.py {PORTAL} exited with {rc}: {short(out)}")
    if not av:
        p.append(f"open.py {PORTAL} does not print the block WARNINGS")
    lines = [l for l in av.splitlines() if three_exits(l)]
    if not lines:
        p.append("no line of WARNINGS of a project stopped for 60 days offers the three ways out: «retomar», «pausa» with "
                 "«fecha de revisión» and «archivar sin terminar»")
    elif not any("Ana Pérez" in l for l in lines):
        p.append(f"the line of the three ways out does not name the owner, Ana Pérez: «{lines[0][:200]}»")
    rc, out, av = warnings(root, "ventas/pausado")
    if rc != 0:
        p.append(f"open.py ventas/pausado exited with {rc}: {short(out)}")
    if any("archivar sin terminar" in l.lower() for l in av.splitlines()):
        p.append("a project «en pausa» gets the line of the three ways out")


def archive(h, decisions=None):
    c = {"sesion": session_entry(h, "se archiva el portal sin terminar"),
         "proyecto": {"estatus": f"{h} · **Proyecto archivado sin terminar el {h}.** No hay presupuesto este año."}}
    if decisions is not None:
        c["decisiones"] = decisions
    return c


def decision(h, who="Ana Pérez"):
    return [f"## {h} · Se archiva portal sin terminar\nDecidió: {who}\n"
            "Por qué: se deja el paso A; el paso B pasa a compras/proveedores."]


def refused(p, what, account, changes):
    root = new_root(sample(), CLOSE)
    before = snapshot(root)
    rc, out, j = close(root, PORTAL, changes, account)
    if rc == 0:
        p.append(f"{what}: close.py exited with 0; it had to be refused")
    if not j.get("error"):
        p.append(f"{what}: the JSON does not carry «error»: {short(out)}")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"{what}: something was written or moved: {', '.join(changes[:6])}")


def with_its_decision(p):
    h = today()
    refused(p, "archiving without finishing without a decision", ANA, archive(h))
    refused(p, "archiving without finishing from the account of who collaborates (rosa@prueba.mx), with a decision", ROSA,
            archive(h, decision(h, "Rosa Díaz")))
    root = new_root(sample(), CLOSE)
    rc, out, j = close(root, PORTAL, archive(h, decision(h)), ANA)
    if rc != 0:
        p.append(f"with the owner's decision, close.py exited with {rc}: {short(out)}")
    if not (root / ARCHIVED / "proyecto.md").is_file() or (root / PORTAL).exists():
        p.append(f"with the owner's decision, the project did not end up in {ARCHIVED}/")
    dec = root / ARCHIVED / "decisiones.md"
    if dec.is_file() and f"## {h} · Se archiva portal sin terminar" not in dec.read_text(encoding="utf-8"):
        p.append(f"the decision that archives it is not in {ARCHIVED}/decisiones.md")


def its_mark(p):
    root = new_root(sample(), CLOSE)
    h = today()
    rc, out, j = close(root, PORTAL, archive(h, decision(h)), ANA)
    pm = root / ARCHIVED / "proyecto.md"
    if rc != 0 or not pm.is_file():
        p.append(f"«Proyecto archivado sin terminar el {h}.» is not taken as a close: it exited with {rc} and "
                 f"{ARCHIVED}/proyecto.md is not there ({short(out)})")
        return
    if not moved(j, PORTAL, ARCHIVED):
        p.append(f"the JSON does not carry «movidos» with {{de: {PORTAL}, a: {ARCHIVED}}}: {j.get('movidos')!r}")
    if f"## Estatus\n{h} · **Proyecto archivado sin terminar el {h}.**" not in pm.read_text(encoding="utf-8"):
        p.append(f"the Estatus of the archived project does not carry its mark «Proyecto archivado sin terminar el {h}.»")


def scenarios(inf):
    p = []
    offered(p)
    with_its_decision(p)
    inf.escenario("A dormant project", p)
    p = []
    its_mark(p)
    inf.escenario("Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el "
                  "AAAA-MM-DD.»", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
