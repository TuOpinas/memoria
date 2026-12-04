#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026; he decided the «Added:» case
the same day, in the session that ordered these tests).

- Replacing a deliverable moves it (esencial). The act that replaces a deliverable moves it to `entregables/_ARCHIVO/`.
  A citation to `entregables/x.md` resolves there. The board does not count it as in force.
- Added: a move whose destination already exists is refused.

Through close.py (the replacement goes in «otros»), verify.sh and the board's generator (build_view.py), as subprocesses,
on a small root written here in a temporary folder. How each case is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_replace_moves.py (0 passes, 1 fails, 2 not set up).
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
PROJECT = "ventas/campana"
OLD = f"{PROJECT}/entregables/viejo.md"
ARCHIVED = f"{PROJECT}/entregables/_ARCHIVO/viejo.md"


def sample():
    a = {"guia.md": guide(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(package(PROJECT, "Campaña"))
    a[OLD] = ("---\nestado: vigente\nactualizado: 2026-11-20\naportacion: el plan de la campaña, primera versión\n"
                "basado_en: []\n---\n# Plan de la campaña\n\nLa primera versión del plan.\n")
    a[f"{PROJECT}/entregables/nuevo.md"] = ("---\nestado: vigente\nactualizado: 2026-11-25\n"
                                             "aportacion: el plan de la campaña, segunda versión\n"
                                             f"basado_en: [{OLD}]\n---\n# Plan de la campaña, segunda versión\n\n"
                                             "Parte de la primera.\n")
    return a


def replacement_changes(h):
    return {"otros": [{"ruta": OLD, "reemplazos": [{"de": "estado: vigente",
                                                      "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
            "sesion": session_entry(h, "el plan nuevo reemplaza al viejo")}


def replace_moves(p):
    root = new_root(sample(), CLOSE, VERIFY, GENERATOR)
    rc, out, j = close(root, PROJECT, replacement_changes(today()))
    if rc != 0:
        p.append(f"the close that replaces exited with {rc}, not with 0: {short(out)}")
    a = root / ARCHIVED
    if not a.is_file():
        p.append(f"after replacing it, {ARCHIVED} does not exist")
    elif not re.search(r"^estado: reemplazado\s*$", a.read_text(encoding="utf-8"), re.M):
        p.append(f"{ARCHIVED} does not carry «estado: reemplazado»")
    if (root / OLD).exists():
        p.append(f"after replacing it, {OLD} is still in view")
    if not moved(j, OLD, ARCHIVED):
        p.append(f"the JSON does not carry «movidos» with {{de: {OLD}, a: {ARCHIVED}}}: {j.get('movidos')!r}")
    # the citation in nuevo.md (basado_en: …/entregables/viejo.md) is not taken as broken
    rc, out = run(VERIFY, root, program="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh exited with {rc}, not with 0 or 1: {short(out)}")
    broken = [l for l in (out or "").splitlines() if "viejo.md" in l and (NOT_THERE.search(l) or re.search(r"rot[ao]|inexistente", l, re.I))]
    if broken:
        p.append(f"verify.sh takes the citation to viejo.md as lost or broken: «{broken[0].strip()[:200]}»")
    # the board does not count it as in force
    out_dir = root.parent / "tablero"
    rc, out = run(GENERATOR, root, out_dir)
    if rc != 0:
        p.append(f"build_view.py exited with {rc}, not with 0: {short(out)}")
        return
    f = out_dir / "proyectos" / "ventas--campana.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        p.append(f"the board's proyectos/ventas--campana.json cannot be read: {ex}")
        return
    current = [e for e in d.get("entregables") or []
               if isinstance(e, dict) and "viejo" in (str(e.get("nombre")), str(e.get("archivo")).replace(".md", ""))
               and e.get("estado") == "vigente"]
    if current:
        p.append(f"the board counts viejo as in force: {current[0]}")
    if d.get("entregables_vigentes") != 1:
        p.append(f"the board gives entregables_vigentes {d.get('entregables_vigentes')!r}, not 1 (only nuevo)")


def target_taken(p):
    a = sample()
    a[ARCHIVED] = ("---\nestado: reemplazado\nreemplazado_por: entregables/otro.md\nactualizado: 2026-10-01\n"
                    "aportacion: un plan anterior\nbasado_en: []\n---\n# Un plan anterior\n")
    root = new_root(a, CLOSE)
    before = snapshot(root)
    rc, out, j = close(root, PROJECT, replacement_changes(today()))
    if rc == 0:
        p.append(f"with {ARCHIVED} already taken, the replacement exited with 0: it had to be refused")
    if not j.get("error"):
        p.append(f"the JSON does not carry «error»: {short(out)}")
    changes = differs(before, snapshot(root))
    if changes:
        p.append(f"with the target taken something was written or moved: {', '.join(changes[:6])}")


def scenarios(inf):
    p = []
    replace_moves(p)
    inf.escenario("Replacing a deliverable moves it (esencial)", p)
    p = []
    target_taken(p)
    inf.escenario("Added: a move whose destination already exists is refused", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
