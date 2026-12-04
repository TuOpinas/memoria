#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026).

- Moving what exists (esencial). One pass of the maintenance lists what is closed, archived or replaced and still in
  view, and moves each one only with its responsible's yes. It moves nothing of an area whose responsible is another
  account.

Through maintenance.py (the block `=== IN_VIEW` and `--mover`, which is the yes), as a subprocess, on a small root written
here in a temporary folder with four things still in view: the closed project `ventas/feria`, the replaced deliverable
`ventas/campana/entregables/viejo.md`, the archived area `eventos/` (Ana Pérez's) and the closed project
`compras/licitacion` (of Pedro Gil's area). Runs with Ana Pérez's account. How it is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_maintenance_moves.py (0 passes, 1 fails, 2 not set up).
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
# what is in view and where it goes
IN_VIEW = [("ventas/feria", "ventas/_ARCHIVO/feria"),
           ("ventas/campana/entregables/viejo.md", "ventas/campana/entregables/_ARCHIVO/viejo.md"),
           ("eventos", "_ARCHIVO/eventos"),
           ("compras/licitacion", "compras/_ARCHIVO/licitacion")]


def sample():
    a = {"guia.md": guide((SALES, PURCHASING, EVENTS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año"), ("feria", "la feria de octubre")]),
         "compras/area.md": area_md("Compras", [("licitacion", "la licitación de papelería")]),
         "eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                    status="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(package("ventas/campana", "Campaña"))
    a.update(package("ventas/feria", "Feria", status="2026-10-01 · **Proyecto terminado el 2026-10-01.** Se hizo la feria."))
    a.update(package("eventos/feria2025", "Feria 2025", status="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    a.update(package("compras/licitacion", "Licitación", owner="Pedro Gil",
                     status="2026-10-20 · **Proyecto terminado el 2026-10-20.** Se adjudicó."))
    a["ventas/campana/entregables/viejo.md"] = (
        "---\nestado: reemplazado\nreemplazado_por: entregables/nuevo.md\nactualizado: 2026-11-25\n"
        "aportacion: el plan de la campaña, primera versión\nbasado_en: []\n---\n# Plan de la campaña\n\nLa primera versión.\n")
    a["ventas/campana/entregables/nuevo.md"] = (
        "---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan de la campaña, segunda versión\n"
        "basado_en: [ventas/campana/entregables/viejo.md]\n---\n# Plan de la campaña, segunda versión\n\nParte de la primera.\n")
    return a


def mant(root, *move):
    args = [MAINTENANCE, root, "--cuenta", ANA, "--hoy", today()]
    for m in move:
        args += ["--mover", m]
    return run(*args)


def the_list(p):
    root = new_root(sample(), MAINTENANCE)
    before = snapshot(root)
    rc, out = mant(root)
    if rc != 0:
        p.append(f"maintenance.py exited with {rc}: {short(out)}")
    b = block(out, "IN_VIEW")
    if not b:
        p.append("maintenance.py does not print the block «=== IN_VIEW»")
    else:
        lines = b.splitlines()[1:]
        for src, a in IN_VIEW:
            theirs = [l for l in lines if re.search(r"(^|[\s`(])" + re.escape(src) + r"(?![\w.-])", l) and a in l]
            if not theirs:
                p.append(f"IN_VIEW does not list {src} with its target {a}")
            elif src == "compras/licitacion" and "Pedro Gil" not in theirs[0]:
                p.append(f"IN_VIEW does not say that compras/licitacion is Pedro Gil's (it is not moved from this account): "
                         f"«{theirs[0].strip()[:200]}»")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"without --mover something was moved or written: {', '.join(changes[:6])}")


def moves_with_the_yes(p):
    root = new_root(sample(), MAINTENANCE)
    rc, out = mant(root, "ventas/feria", "ventas/campana/entregables/viejo.md")
    if rc != 0:
        p.append(f"--mover ventas/feria --mover …/viejo.md exited with {rc}: {short(out)}")
    lines = (out or "").splitlines()
    for src, a in IN_VIEW[:2]:
        if f"MOVED {src} -> {a}" not in lines and not any(l.startswith(f"MOVED {src} -> {a}") for l in lines):
            p.append(f"it does not print «MOVED {src} -> {a}»")
        if (root / src).exists() or not (root / a).exists():
            p.append(f"{src} did not end up in {a}")
    for src, a in IN_VIEW[2:]:
        if not (root / src).exists() or (root / a).exists():
            p.append(f"{src} was moved, which nobody asked to move")


def refuses(p):
    root = new_root(sample(), MAINTENANCE)
    before = snapshot(root)
    rc, out = mant(root, "compras/licitacion")
    if not any(l.startswith("REJECTED compras/licitacion") for l in (out or "").splitlines()):
        p.append(f"--mover compras/licitacion from Ana's account does not print «REJECTED compras/licitacion»: {short(out)}")
    if rc == 0:
        p.append("--mover compras/licitacion from Ana's account exited with 0")
    if not (root / "compras" / "licitacion" / "proyecto.md").is_file():
        p.append("compras/licitacion, of Pedro Gil's area, is no longer in its place")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"--mover compras/licitacion moved or wrote something: {', '.join(changes[:6])}")
    root = new_root(sample(), MAINTENANCE)
    before = snapshot(root)
    rc, out = mant(root, "ventas/campana")
    if not any(l.startswith("REJECTED ventas/campana") for l in (out or "").splitlines()):
        p.append(f"--mover ventas/campana (open) does not print «REJECTED ventas/campana»: {short(out)}")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"--mover ventas/campana (open) moved or wrote something: {', '.join(changes[:6])}")


def scenarios(inf):
    p = []
    the_list(p)
    moves_with_the_yes(p)
    refuses(p)
    inf.escenario("Moving what exists (esencial)", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
