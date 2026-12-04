#!/usr/bin/env python3
"""P68 · Closed out of view (scenarios approved by Juanjo Jiménez-Alfaro on December 2, 2026).

- An archived area moves to `_ARCHIVO/` at the root and keeps its row in `guia.md`.

Two small roots written here in a temporary folder. In one the area `eventos` is already in `_ARCHIVO/eventos/` (its row
of guia.md starts «Archivada el 2026-11-01.» and its area.md has the Estatus «Área archivada el 2026-11-01.», with a closed
project, `feria2025`): verify.sh does not say that the area has no folder and open.py opens `eventos/feria2025`. In the other
`eventos/` is still in the root and `maintenance.py --mover eventos` moves it. How it is read is in RESUMEN.md, section P68.
Usage, from the repository root: python3 -I tests/acceptance/P68_archived_area.py (0 passes, 1 fails, 2 not set up).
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
def sample(where):
    """The root with the area eventos archived in guia.md; its folder in «where» («_ARCHIVO/eventos» or «eventos»)."""
    a = {"guia.md": guide((SALES, PURCHASING, EVENTS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", []),
         f"{where}/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                     status="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(package("ventas/campana", "Campaña"))
    a.update(package(f"{where}/feria2025", "Feria 2025", status="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    return a


def row(root):
    return [l for l in (root / "guia.md").read_text(encoding="utf-8").splitlines()
            if re.match(r"^\|\s*eventos\s*\|", l)]


def reads_archived(p):
    root = new_root(sample("_ARCHIVO/eventos"), VERIFY, OPEN)
    rc, out = run(VERIFY, root, program="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh exited with {rc}, not with 0 or 1: {short(out)}")
    lacking = [l.strip() for l in (out or "").splitlines() if re.search(r"\beventos\b", l) and NOT_THERE.search(l)]
    if lacking:
        p.append(f"verify.sh says that the area eventos has no folder: «{lacking[0][:200]}»")
    rc, out = run(OPEN, root, "eventos/feria2025", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py eventos/feria2025 exited with {rc}: {short(out)}")
    if not re.search(r"^=== PROJECT eventos/feria2025/proyecto\.md\s*$", out or "", re.M):
        p.append("open.py eventos/feria2025 does not print «=== PROJECT eventos/feria2025/proyecto.md»")
    missing = [l.strip() for l in (out or "").splitlines()
             if NOT_THERE.search(l) and re.search(r"eventos|feria2025|area\.md|proyecto\.md|el proyecto", l)]
    if missing:
        p.append(f"the opening says that eventos or its project is not there: «{missing[0][:200]}»")


def not_an_area(p):
    """Beyond the scenario (reading of 3 for verify.sh): verify.sh does not take _ARCHIVO for an area (without
    area.md) nor for a badly given folder name."""
    root = new_root(sample("_ARCHIVO/eventos"), VERIFY)
    rc, out = run(VERIFY, root, program="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh exited with {rc}, not with 0 or 1: {short(out)}")
    bad = [l.strip() for l in (out or "").splitlines()
             if re.search(r"(^|\s)_ARCHIVO(\s|/|$)", l) and re.search(r"área sin area\.md|nombre de carpeta|no es un proyecto", l)]
    if bad:
        p.append(f"verify.sh gives _ARCHIVO as an area or a badly named folder: «{bad[0][:200]}»")


def is_moved(p):
    root = new_root(sample("eventos"), MAINTENANCE)
    rc, out = run(MAINTENANCE, root, "--cuenta", ANA, "--hoy", today(), "--mover", "eventos")
    if rc != 0:
        p.append(f"maintenance.py --mover eventos exited with {rc}: {short(out)}")
    if not any(l.startswith("MOVED eventos -> _ARCHIVO/eventos") for l in (out or "").splitlines()):
        p.append(f"maintenance.py does not print a line «MOVED eventos -> _ARCHIVO/eventos»: {short(out)}")
    if not (root / "_ARCHIVO" / "eventos" / "area.md").is_file():
        p.append("after moving it, _ARCHIVO/eventos/area.md does not exist")
    if not (root / "_ARCHIVO" / "eventos" / "feria2025" / "proyecto.md").is_file():
        p.append("after moving it, _ARCHIVO/eventos/feria2025/proyecto.md does not exist")
    if (root / "eventos").exists():
        p.append("after moving it, eventos/ is still in the root")
    rows = row(root)
    if not rows or "Archivada el 2026-11-01." not in rows[0]:
        p.append(f"guia.md no longer has the row of eventos with «Archivada el 2026-11-01.»: {rows!r}")


def scenarios(inf):
    p = []
    reads_archived(p)
    is_moved(p)
    inf.escenario("An archived area", p)
    p = []
    not_an_area(p)
    inf.escenario("Beyond the scenario: verify.sh does not take _ARCHIVO for an area", p)


if __name__ == "__main__":
    flow.principal("P68", scenarios)
