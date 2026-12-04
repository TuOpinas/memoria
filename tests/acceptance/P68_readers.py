#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026).

- Every reader finds what is archived (esencial): the opening, the copy, `ask`, the permissions check and the board.
  None of them reports a path in `_ARCHIVO` as missing.

On a root already archived that the test writes in a temporary folder: the closed project `ventas/_ARCHIVO/feria/`
(with `restringido/` and «Colabora: Rosa Díaz»), the replaced deliverable `ventas/campana/entregables/_ARCHIVO/viejo.md`
that the `basado_en` of `nuevo.md` cites, and the archived area `_ARCHIVO/eventos/`. Runs open.py, mirror.py (listado and
rutas, on a copy like the container's), permissions.py --plan and build_view.py, and reads ask/SKILL.md. How each
reader is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_readers.py (0 passes, 1 fails, 2 not set up).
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
ASK = PLUGIN / "skills" / "ask" / "SKILL.md"


def archived_root():
    """The root with what is closed already out of view."""
    a = {"guia.md": guide((SALES, PURCHASING, EVENTS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año"), ("feria", "la feria de octubre")]),
         "compras/area.md": area_md("Compras", []),
         "_ARCHIVO/eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                             status="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(package("ventas/campana", "Campaña"))
    a.update(package("ventas/_ARCHIVO/feria", "Feria", collaborates="Rosa Díaz",
                     status="2026-10-01 · **Proyecto terminado el 2026-10-01.** Se hizo la feria."))
    a["ventas/_ARCHIVO/feria/restringido/contratos.md"] = HEADER + "# Contratos\n\nLo de los proveedores.\n"
    a.update(package("_ARCHIVO/eventos/feria2025", "Feria 2025",
                     status="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    a["ventas/campana/entregables/_ARCHIVO/viejo.md"] = (
        "---\nestado: reemplazado\nreemplazado_por: entregables/nuevo.md\nactualizado: 2026-11-25\n"
        "aportacion: el plan de la campaña, primera versión\nbasado_en: []\n---\n# Plan de la campaña\n\nLa primera versión.\n")
    a["ventas/campana/entregables/nuevo.md"] = (
        "---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan de la campaña, segunda versión\n"
        "basado_en: [ventas/campana/entregables/viejo.md]\n---\n# Plan de la campaña, segunda versión\n\nParte de la primera.\n")
    return a


def says_missing(out, *names):
    """The lines that say that something of those names is not there."""
    return [l.strip() for l in (out or "").splitlines() if NOT_THERE.search(l) and any(n in l for n in names)]


def the_opening(root, p):
    rc, out = run(OPEN, root, "ventas/feria", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"the opening: open.py ventas/feria exited with {rc}: {short(out)}")
    if not re.search(r"^=== PROJECT ventas/feria/proyecto\.md\s*$", out or "", re.M):
        p.append("the opening: open.py ventas/feria does not print «=== PROJECT ventas/feria/proyecto.md»")
    missing = says_missing(out, "feria", "proyecto.md", "el proyecto")
    if missing:
        p.append(f"the opening says that ventas/feria is not there: «{missing[0][:200]}»")
    rc, out = run(OPEN, root, "ventas/campana", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"the opening: open.py ventas/campana exited with {rc}: {short(out)}")
    missing = says_missing(block(out, "WARNINGS"), "viejo.md")
    if missing:
        p.append(f"the opening of ventas/campana takes viejo.md as lost: «{missing[0][:200]}»")


def listing(root, folder):
    """The recursive device_list_dir of a folder of the root, with names relative to it, saved in a file."""
    base = root / folder
    entries = []
    for f in sorted(base.rglob("*")):
        rel = f.relative_to(base).as_posix()
        e = {"name": rel, "type": "dir" if f.is_dir() else "file"}
        if f.is_file():
            e.update(size=f.stat().st_size, mtimeMs=1764000000000)
        if "/" in rel:
            e["depth"] = rel.count("/")
        entries.append(e)
    file = root.parent / f"listado-{folder.replace('/', '-')}.json"
    file.write_text(json.dumps({"entries": entries}), encoding="utf-8")
    return file, {e["name"] for e in entries}


def the_copy(root, p):
    copy = root.parent / "copia" / "Prueba"
    (copy / "ventas").mkdir(parents=True)
    shutil.copy2(root / "guia.md", copy / "guia.md")
    shutil.copy2(root / "ventas" / "area.md", copy / "ventas" / "area.md")
    file, names = listing(root, "ventas")
    for n in ("_ARCHIVO/feria/proyecto.md", "_ARCHIVO/feria/decisiones.md", "_ARCHIVO/feria/sesiones.md",
              "campana/proyecto.md", "campana/decisiones.md", "campana/sesiones.md"):
        if n not in names:
            raise flow.Montaje(f"the sample's listing of ventas/ does not carry {n}")
    rc, out = run(MIRROR, "listado", copy, "ventas", file)
    if rc != 0:
        p.append(f"the copy: mirror.py listado exited with {rc}: {short(out)}")
        return
    requested = []
    for _round in range(8):   # by rounds, as the session does: what exists is brought, what does not is noted with «falta»
        rc, out = run(MIRROR, "rutas", copy, "ventas/feria")
        if rc != 0:
            p.append(f"the copy: mirror.py rutas exited with {rc}: {short(out)}")
            return
        paths = [l.strip() for l in out.splitlines() if l.strip()]
        if paths == ["COMPLETE"]:
            break
        requested += paths
        for r in paths:
            if (root / r).is_file():
                (copy / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(root / r, copy / r)
            else:
                run(MIRROR, "falta", copy, r)
    else:
        p.append(f"the copy: mirror.py rutas did not reach COMPLETE in eight rounds; the last it asked for: {paths[:5]}")
    if not any(r.startswith("ventas/_ARCHIVO/feria/") for r in requested):
        p.append(f"the copy: mirror.py rutas asks for nothing of ventas/_ARCHIVO/feria/: it asked for {requested[:12]}")
    old_ones = [r for r in requested if r.startswith("ventas/feria/")]
    if old_ones:
        p.append(f"the copy: mirror.py rutas asks for {old_ones[0]}, which is not there (the project lives in ventas/_ARCHIVO/feria/)")


def ask(p):
    if not ASK.is_file():
        raise flow.Montaje(f"{ASK.relative_to(REPO)} is missing")
    if "_ARCHIVO" not in ASK.read_text(encoding="utf-8"):
        p.append("ask: skills/ask/SKILL.md does not name _ARCHIVO, so the query does not know where what is closed is")


def the_permissions(root, p):
    rc, out = run(PERMISSIONS, root, "--plan")
    if rc != 0:
        p.append(f"the permissions: permissions.py --plan exited with {rc}: {short(out)}")
    lines = [l.strip() for l in (out or "").splitlines()]
    if not any(l.startswith("- project ventas/feria/") for l in lines):
        p.append("the permissions: --plan does not list the archived project as «project ventas/feria/»")
    if not any(l.startswith("- restricted folder ventas/feria/restringido/") for l in lines):
        p.append("the permissions: --plan does not list «restricted folder ventas/feria/restringido/»")
    hits = [l for l in lines if "_ARCHIVO" in l]
    if hits:
        p.append(f"the permissions: a line of --plan names _ARCHIVO (as a project or an undeclared folder): «{hits[0][:200]}»")
    missing = says_missing(out, "feria", "eventos")
    if missing:
        p.append(f"the permissions: --plan takes what is archived as lost: «{missing[0][:200]}»")


def the_board(root, p):
    out_dir = root.parent / "tablero"
    rc, out = run(GENERATOR, root, out_dir)
    if rc != 0:
        p.append(f"the board: build_view.py exited with {rc}: {short(out)}")
        return
    for rel, what in (("proyectos/ventas--feria.json", "the archived project"), ("areas/eventos.json", "the archived area")):
        f = out_dir / rel
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as ex:
            p.append(f"the board does not write {rel} ({what}): {ex}")
            continue
        if d.get("motivo") == "sin-carpeta":
            p.append(f"the board gives {what} as «sin-carpeta» in {rel}")
        if rel.startswith("proyectos/") and d.get("cerrado") is not True:
            p.append(f"the board does not mark ventas/feria as closed (\"cerrado\": {d.get('cerrado')!r}) in {rel}")


def scenarios(inf):
    for f in (OPEN, MIRROR, PERMISSIONS, GENERATOR):
        if not f.is_file():
            raise flow.Montaje(f"{f.relative_to(REPO)} is missing")
    p = []
    the_opening(new_root(archived_root()), p)
    the_copy(new_root(archived_root()), p)
    ask(p)
    the_permissions(new_root(archived_root()), p)
    the_board(new_root(archived_root()), p)
    inf.escenario("Every reader finds what is archived (esencial)", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
