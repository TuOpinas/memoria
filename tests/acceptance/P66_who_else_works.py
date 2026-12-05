#!/usr/bin/env python3
"""P66 · Who else is working (the piece's scenarios, from Juanjo Jiménez-Alfaro's build brief for F12 of December 2,
taller/encargo-construccion-F12-P66.md, and from decision shared-memory/plugin-memoria#2026-12-01-14).

Since P55 the opening (open.py --sin-fechas) and the close (close.py --sin-fechas) run on a copy whose file dates are the
copy's: close.py leaves «ajenos» and «sin_nombrar» empty and RECORDS gives only sizes. P66 brings them back from the
folder's listing (a recursive device_list_dir of the project's folder, saved as JSON, names relative to the project's
folder); what this session returned is known through `mirror.py hecho`.

- S1 · The opening says who is writing now. Dado a listing where sesiones.md has an mtimeMs of 19 minutes ago, Cuando
  `open.py <copy> <area>/<project> --sin-fechas --listado <file>`, Entonces RECORDS gives sesiones.md its last write
  (date and time in the organization's zone) and «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en
  el proyecto».
- S2 · An old write is only dated. proyecto.md with an mtimeMs of three days ago: its date and time, without «hace …
  minutos».
- S3 (error) · Without a usable listing nothing is invented. Without --listado, and with a «truncated» listing: only
  sizes, no line says «hace … minutos» nor takes a time from the copy.
- S4 · The close names what someone else changed. proyecto.md with an mtimeMs after --abierto and not returned: «ajenos»
  carries it with its time (ISO in minutes, the organization's zone) and «respuesta» says another person wrote it, with
  HH:MM.
- S5 · What this session returned is not someone else's. decisiones.md returned (mirror.py hecho) and in the listing with
  the mtimeMs of the moment it was returned and the copy's size: it is not in «ajenos».
- S6 · Someone else writing after this session returned it is someone else's. Ten minutes after it was returned, or
  with another size: it is in «ajenos».
- S7 · A document this session returned and the entry does not name. taller/nota.md returned, changed after T and
  outside «escribio»: in «sin_nombrar» (relative to the project), not in «ajenos»; named in «escribio», in neither.
- S8 · A document someone else changed is someone else's. taller/otra.md changed after T and not returned: in
  «ajenos», not in «sin_nombrar».
- S9 · The check before the yes says it too. S7 with --comprobar: «sin_nombrar» from the listing.
- S10 (error) · Without a listing the close guesses nothing. Without --listado: «ajenos» empty and no «sin_nombrar».
- S11 · The skill says when. session/SKILL.md says that RECORDS comes from the listing; session/close.md says that
  right before close.py a recursive device_list_dir of the project is taken and passed as --listado, asking nothing.

Usage, from the repository root: python3 -I tests/acceptance/P66_who_else_works.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, datetime, json, pathlib, re, shutil, subprocess, sys, tempfile, time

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
MIN = 60 * 1000
DAY = 24 * 60 * MIN


class SetupFailed(Exception):
    pass


def zone():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo("America/Mexico_City")
    except Exception as ex:   # without zoneinfo or tzdata what is expected cannot be computed
        raise SetupFailed(f"the zone America/Mexico_City does not load: {ex}")


def local(ms):
    """The date and time of an mtimeMs in the organization's zone."""
    return datetime.datetime.fromtimestamp(ms / 1000, zone())


def new_root():
    """A sample root, which is also the container's copy, with its <copy>.estado.json beside it."""
    for f in (CLOSE, OPEN, MIRROR):
        if not f.is_file():
            raise SetupFailed(f"{f} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p66-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "Muestra"
    files = {
        "guia.md": HEADER + "# Muestra\n\n## Qué es\nUna organización de muestra.\n\n## Áreas\n"
                   "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
                   "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
                   "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
                   "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n",
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROJECT}/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                  "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                  "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROJECT}/sesiones.md": HEADER + "# Sesiones\n",
        f"{PROJECT}/decisiones.md": HEADER + "# Decisiones\n",
        f"{PROJECT}/taller/nota.md": HEADER + "# Nota\n\nUna nota de esta sesión.\n",
        f"{PROJECT}/taller/otra.md": HEADER + "# Otra\n\nUna nota de otra persona.\n",
    }
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    rc, out = run(MIRROR, "instantanea", root)
    if rc != 0:
        raise SetupFailed(f"mirror.py instantanea exited with {rc}: {out.strip()[-200:]}")
    return root


def run(*args):
    r = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    return r.returncode, r.stdout


def last_json(out):
    try:
        j = json.loads(out.strip().splitlines()[-1])
        return j if isinstance(j, dict) else {}
    except (ValueError, IndexError):
        return {}


def returned(root, rel):
    """What the session does after device_commit_files: mirror.py hecho. Returns the instant (ms) it was returned."""
    rc, out = run(MIRROR, "hecho", root, f"{PROJECT}/{rel}")
    if rc != 0:
        raise SetupFailed(f"mirror.py hecho exited with {rc}: {out.strip()[-200:]}")
    return time.time() * 1000


def listing(root, changes=None, truncated=False):
    """The recursive device_list_dir of the project's folder, saved in a file. Everything carries a time of two hours
    ago (before --abierto) and the copy's size, except what «changes» says: {rel: {"mtimeMs": …, "size": …}}."""
    base = root / PROJECT
    old = time.time() * 1000 - 2 * 60 * MIN
    entries = []
    for f in sorted(base.rglob("*")):
        rel = f.relative_to(base).as_posix()
        e = {"name": rel, "type": "dir" if f.is_dir() else "file"}
        if f.is_file():
            e.update(size=f.stat().st_size, mtimeMs=int(old))
            e.update((changes or {}).get(rel, {}))
            e["mtimeMs"] = int(e["mtimeMs"])
        if "/" in rel:
            e["depth"] = rel.count("/")
        entries.append(e)
    d = {"entries": entries}
    if truncated:
        d["truncated"] = True
    file = root.parent / f"listado-{len(list(root.parent.glob('listado-*.json')))}.json"
    file.write_text(json.dumps(d), encoding="utf-8")
    return file


def opened():
    """--abierto: the «ahora» line of an opening 30 minutes ago, in the organization's zone."""
    t = datetime.datetime.now(zone()).replace(microsecond=0) - datetime.timedelta(minutes=30)
    return t.isoformat(), t.timestamp() * 1000


def changes_json(root, wrote=None):
    today = datetime.datetime.now(zone()).strftime("%Y-%m-%d")
    c = {"sesion": f"## {today}\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez · plugin 2.0.0"}
    if wrote:
        c["escribio"] = wrote
    f = root.parent / f"cambios-{len(list(root.parent.glob('cambios-*.json')))}.json"
    f.write_text(json.dumps(c, ensure_ascii=False), encoding="utf-8")
    return f


def close(root, t, the_listing=None, wrote=None, check=False):
    args = [CLOSE, root, PROJECT, changes_json(root, wrote), "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas",
            "--abierto", t]
    if the_listing is not None:
        args += ["--listado", the_listing]
    if check:
        args.append("--comprobar")
    rc, out = run(*args)
    return rc, out, last_json(out)


def records(root, the_listing=None):
    args = [OPEN, root, PROJECT, "--cuenta", ANA, "--sin-fechas"]
    if the_listing is not None:
        args += ["--listado", the_listing]
    rc, out = run(*args)
    m = re.search(r"^=== RECORDS.*?(?=^=== |\Z)", out, re.M | re.S)
    return rc, out, (m.group(0) if m else "")


def line(section, name):
    """The lines of RECORDS that name that file (without the «ahora» one)."""
    return " ".join(l for l in section.splitlines() if re.search(r"(^|[\s/`])" + re.escape(name), l))


def within(items, text):
    """Whether some element of «ajenos» or «sin_nombrar» (a string or an object) contains that text."""
    return [x for x in (items or []) if text in (x if isinstance(x, str) else json.dumps(x, ensure_ascii=False))]


def is_rel(items, rel):
    """Whether «sin_nombrar» carries that path as it is, relative to the project (as a string or a value of an object)."""
    for x in items or []:
        if x == rel or (isinstance(x, dict) and rel in x.values()):
            return True
    return False


# ---- the opening ----

def who_writes_now(p):
    root = new_root()
    ms = time.time() * 1000 - 19 * MIN - 20 * 1000
    rc, out, rec = records(root, listing(root, {"sesiones.md": {"mtimeMs": ms}, "proyecto.md": {"mtimeMs": time.time() * 1000 - 3 * DAY}}))
    if rc != 0 or not rec:
        p.append(f"open.py exited with {rc} or without RECORDS: {out.strip()[-300:]}")
        return
    l, t = line(rec, "sesiones.md"), local(ms)
    if t.strftime("%Y-%m-%d") not in l or t.strftime("%H:%M") not in l:
        p.append(f"RECORDS does not give sesiones.md its last write {t.strftime('%Y-%m-%d %H:%M')} (the organization's zone): «{l[:200]}»")
    if not re.search(r"hace 19 minutos.{0,10}si no fue esta cuenta, otra persona trabaja ahora en el proyecto", rec, re.S):
        p.append(f"RECORDS does not say «hace 19 minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto»: «{rec.strip()[-300:]}»")


def old_only_date(p):
    root = new_root()
    now = time.time() * 1000
    ms = now - 3 * DAY
    rc, out, rec = records(root, listing(root, {"proyecto.md": {"mtimeMs": ms}, "sesiones.md": {"mtimeMs": now - 2 * DAY},
                                                "decisiones.md": {"mtimeMs": now - 2 * DAY}}))
    if rc != 0 or not rec:
        p.append(f"open.py exited with {rc} or without RECORDS: {out.strip()[-300:]}")
        return
    l, t = line(rec, "proyecto.md"), local(ms)
    if t.strftime("%Y-%m-%d") not in l or t.strftime("%H:%M") not in l:
        p.append(f"RECORDS does not give proyecto.md its date and time {t.strftime('%Y-%m-%d %H:%M')}: «{l[:200]}»")
    if re.search(r"hace \d+ minutos?", rec):
        p.append("with writes of days ago, RECORDS says «hace … minutos»")


def no_usable_listing(p):
    today = datetime.datetime.now(zone()).strftime("%Y-%m-%d")
    for case in ("without --listado", "with a truncated listing"):
        root = new_root()
        the_listing = None
        if case != "without --listado":
            now = time.time() * 1000
            the_listing = listing(root, {"sesiones.md": {"mtimeMs": now - 19 * MIN}, "proyecto.md": {"mtimeMs": now - 3 * DAY}}, truncated=True)
        rc, out, rec = records(root, the_listing)
        if rc != 0 or not rec:
            p.append(f"{case}: open.py exited with {rc} or without RECORDS: {out.strip()[-300:]}")
            continue
        if re.search(r"hace \d+ minutos?", rec):
            p.append(f"{case}: RECORDS says «hace … minutos»")
        for name in ("proyecto.md", "sesiones.md", "decisiones.md"):
            l = line(rec, name)
            if not re.search(r"\d+(\.\d+)? ?(bytes|B|KB|kB)\b", l):
                p.append(f"{case}: RECORDS does not give the size of {name}: «{l[:200]}»")
            if re.search(r"\b\d{1,2}:\d{2}\b", l) or today in l:
                p.append(f"{case}: RECORDS gives {name} a time that does not come from the listing (the copy's): «{l[:200]}»")


# ---- the close ----

def names_someone_elses(p):
    root = new_root()
    t, _ = opened()
    ms = time.time() * 1000 - 5 * MIN
    rc, out, j = close(root, t, listing(root, {"proyecto.md": {"mtimeMs": ms}}))
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
        return
    h = local(ms)
    iso, hhmm = h.strftime("%Y-%m-%dT%H:%M"), h.strftime("%H:%M")
    a = within(j.get("ajenos"), f"{PROJECT}/proyecto.md")
    if not a:
        p.append(f"«ajenos» does not carry {PROJECT}/proyecto.md: {j.get('ajenos')}")
    elif not re.search(re.escape(iso) + r"(?!:\d)", json.dumps(a, ensure_ascii=False)):
        p.append(f"«ajenos» does not give proyecto.md its time {iso} (ISO in minutes, the organization's zone): {a}")
    resp = " ".join(map(str, j.get("respuesta") or []))
    if not re.search(r"proyecto\.md.{0,300}" + re.escape(hhmm) + r"|" + re.escape(hhmm) + r".{0,300}proyecto\.md", resp, re.S) \
            or not re.search(r"otra persona|alguien m[aá]s|otra cuenta|someone else", resp, re.I):
        p.append(f"the «respuesta» does not say plainly that another person wrote proyecto.md at {hhmm}")


def returned_is_not_someone_elses(p):
    root = new_root()
    t, _ = opened()
    back = returned(root, "decisiones.md")
    size = (root / PROJECT / "decisiones.md").stat().st_size
    rc, out, j = close(root, t, listing(root, {"decisiones.md": {"mtimeMs": back - 2000, "size": size},
                                               "proyecto.md": {"mtimeMs": time.time() * 1000 - 5 * MIN}}))
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
        return
    if not within(j.get("ajenos"), f"{PROJECT}/proyecto.md"):
        p.append(f"«ajenos» does not carry what another person did change (proyecto.md), so it cannot be judged: {j.get('ajenos')}")
    if within(j.get("ajenos"), "decisiones.md"):
        p.append(f"«ajenos» carries decisiones.md, which this session returned: {j.get('ajenos')}")


def written_after_is_someone_elses(p):
    for case in ("ten minutes after it was returned", "with another size"):
        root = new_root()
        t, _ = opened()
        back = returned(root, "decisiones.md")
        size = (root / PROJECT / "decisiones.md").stat().st_size
        change = ({"mtimeMs": back + 10 * MIN, "size": size} if case.startswith("ten")
                  else {"mtimeMs": back - 2000, "size": size + 37})
        rc, out, j = close(root, t, listing(root, {"decisiones.md": change}))
        if rc != 0:
            p.append(f"{case}: close.py exited with {rc}: {out.strip()[-300:]}")
            continue
        if not within(j.get("ajenos"), f"{PROJECT}/decisiones.md"):
            p.append(f"{case}: «ajenos» does not carry decisiones.md: {j.get('ajenos')}")


def returned_unnamed(root, check=False, wrote=None):
    t, _ = opened()
    back = returned(root, "taller/nota.md")
    size = (root / PROJECT / "taller" / "nota.md").stat().st_size
    return close(root, t, listing(root, {"taller/nota.md": {"mtimeMs": back - 2000, "size": size}}),
                 wrote=wrote, check=check)


def unnamed(p):
    rc, out, j = returned_unnamed(new_root())
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
    else:
        if not is_rel(j.get("sin_nombrar"), "taller/nota.md"):
            p.append(f"«sin_nombrar» does not carry taller/nota.md (relative to the project): {j.get('sin_nombrar')}")
        if within(j.get("ajenos"), "nota.md"):
            p.append(f"«ajenos» carries taller/nota.md, which this session returned: {j.get('ajenos')}")
    rc, out, j = returned_unnamed(new_root(), wrote=["taller/nota.md"])
    if rc != 0:
        p.append(f"named in «escribio»: close.py exited with {rc}: {out.strip()[-300:]}")
    elif within(j.get("sin_nombrar"), "nota.md") or within(j.get("ajenos"), "nota.md"):
        p.append(f"named in «escribio», taller/nota.md is still in «sin_nombrar» or in «ajenos»: {j.get('sin_nombrar')} · {j.get('ajenos')}")


def someone_elses_is_someone_elses(p):
    root = new_root()
    t, _ = opened()
    rc, out, j = close(root, t, listing(root, {"taller/otra.md": {"mtimeMs": time.time() * 1000 - 5 * MIN}}))
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
        return
    if not within(j.get("ajenos"), f"{PROJECT}/taller/otra.md"):
        p.append(f"«ajenos» does not carry {PROJECT}/taller/otra.md: {j.get('ajenos')}")
    if within(j.get("sin_nombrar"), "otra.md"):
        p.append(f"«sin_nombrar» carries taller/otra.md, which this session did not return: {j.get('sin_nombrar')}")


def check_too(p):
    rc, out, j = returned_unnamed(new_root(), check=True)
    if rc != 0 or not j.get("comprobado"):
        p.append(f"close.py --comprobar exited with {rc}: {out.strip()[-300:]}")
        return
    if not is_rel(j.get("sin_nombrar"), "taller/nota.md"):
        p.append(f"--comprobar does not carry taller/nota.md in «sin_nombrar»: {j.get('sin_nombrar')}")


def no_listing_no_guess(p):
    root = new_root()
    t, _ = opened()
    returned(root, "taller/nota.md")
    for rel in ("proyecto.md", "taller/otra.md", "taller/nota.md"):   # the copy says everything changed after T
        (root / PROJECT / rel).touch()
    rc, out, j = close(root, t)
    if rc != 0:
        p.append(f"close.py exited with {rc}: {out.strip()[-300:]}")
        return
    if j.get("ajenos"):
        p.append(f"without a listing, «ajenos» is not empty: {j.get('ajenos')}")
    if j.get("sin_nombrar"):
        p.append(f"without a listing, the close carries «sin_nombrar»: {j.get('sin_nombrar')}")


# ---- the skill ----

def read(path):
    try:
        return (SKILLS / path).read_text(encoding="utf-8")
    except OSError as ex:
        raise SetupFailed(f"{path} cannot be read: {ex}")


def skill_says_when(p):
    skill, close_md = read("session/SKILL.md"), read("session/close.md")
    if not re.search(r"RECORDS.{0,300}(listado|listing|device_list_dir)|(listado|listing|device_list_dir).{0,300}RECORDS", skill, re.S | re.I):
        p.append("session/SKILL.md does not say that the opening's RECORDS comes from the listing")
    windows = [close_md[max(0, m.start() - 600): m.end() + 600] for m in re.finditer(r"--listado", close_md)]
    ok = [v for v in windows
          if "device_list_dir" in v and re.search(r"recursiv", v, re.I) and "close.py" in v
          and re.search(r"\b(before|antes)\b", v, re.I)]
    if not ok:
        p.append("session/close.md does not say that right before close.py a recursive device_list_dir of the project is taken and passed as --listado")
    elif not any(re.search(r"without asking|sin preguntar|asks? (the person )?nothing|no (le )?pregunta|nada a la persona|"
                           r"do(es)? not ask|don't ask|never ask|no se pregunta", v, re.I) for v in ok):
        p.append("session/close.md does not say that this listing is taken without asking the person anything")


CASES = [
    ("The opening says who is writing now", who_writes_now),
    ("An old write carries only its date", old_only_date),
    ("Without a usable listing, the opening invents no times", no_usable_listing),
    ("The close names what another person changed", names_someone_elses),
    ("What this session returned is not someone else's", returned_is_not_someone_elses),
    ("What someone else writes after it was returned is someone else's", written_after_is_someone_elses),
    ("What was returned and the entry does not name goes in sin_nombrar", unnamed),
    ("What another person changed is someone else's, not sin_nombrar", someone_elses_is_someone_elses),
    ("The check before the yes says it too", check_too),
    ("Without a listing, the close does not guess", no_listing_no_guess),
    ("The skill says when the listing is taken", skill_says_when),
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
    except SetupFailed as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
