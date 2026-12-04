#!/usr/bin/env python3
"""P77 · The invitation to register (decision decisionbits-product/plugin#2026-12-03-3; scenarios 1, 4 and 5 approved by
Juanjo Jiménez-Alfaro on 2026-12-03, and 2, 3 and 6 on 2026-12-04).

Whoever answers for the common context sees, only once, a two-line invitation to register at
https://decisionbits.com/register: when setting up the root (skill new) or at their first opening with 2.0.0. The close of
that session notes it in guia.md («Invitación a registrarse: AAAA-MM-DD», under «Versión mínima del plugin») and it does
not come back. «Already shown in this conversation» goes in a marker in the system's temporary folder, per root, like
P78's counter: each «conversation» of these tests is a temporary folder (TMPDIR) of its own.

- S1 (esencial) · A new root invites once. The guia.md template of skills/new/SKILL.md carries, under «## Versión mínima
  del plugin», «Invitación a registrarse: AAAA-MM-DD»; «What I answer when done» carries the invitation, for whoever
  answers for the context, with the link, in two lines at most and with the same text as the opening. Nothing leaves the
  container: skills/new/ has no scripts, and an opening that invites asks for no more than P78's two downloads.
- S2 (esencial) · The responsible's first opening with 2.0.0 invites once. Ana's minimal and full openings (common
  context), each in its own conversation, carry in RESPONSE a step with the invitation; in the same conversation, only
  the first.
- S3 · Another account does not see it. Beto (collaborates in ventas) does not see it, and his close writes nothing of it.
- S4 · It never suggests migrating. The invitation names security fixes, new versions and the hosted version, without
  prices or «pásate»; no text of the plugin puts the hosted version together with moving to it.
- S5 · Nothing else changes. An opening without the invitation prints the same as that of a twin root that does carry
  it, except that step, with the same code and the same two requests of the counter; open.py imports nothing new and runs
  with 3.9.
- S6 (esencial) · The root remembers it. The close of the session that showed it writes the line with today's date in the
  organization's zone; the next opening does not show it; without a close, it comes back; only the context's account
  writes it.

Usage, from the repository root: python3 -I tests/acceptance/P77_invitation_to_register.py (0 passes, 1 fails, 2 not
set up).
"""
import ast, atexit, datetime, http.server, json, os, pathlib, re, shutil, subprocess, sys, tempfile, threading
import unicodedata

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESSION = PLUGIN / "skills" / "session"
NEW = PLUGIN / "skills" / "new"
OPEN, CLOSE, MIRROR = SESSION / "open.py", SESSION / "close.py", PLUGIN / "mirror.py"
ORG = "Prueba"
TITLE = f"{ORG} · esta carpeta"
ANA, BETO, CARLA = "ana@muestra.mx", "beto@muestra.mx", "carla@fuera.mx"
PROJECT = "ventas/campana"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
URL = "https://decisionbits.com/register"
LINE = re.compile(r"^\s*(?:[-*]\s+)?(?:\*\*)?invitaci[oó]n a registrarse:(?:\*\*)?\s*(.*)$", re.I | re.M)
TERMS = ("arreglos de seguridad", "versiones nuevas", "versión alojada")


class SetupFailed(Exception):
    pass


# ---- the fake GitHub (P78's, only with 200) ----

class Server:
    def __init__(self):
        self.requests = []
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                me.requests.append(self.path)
                self.send_response(200)
                self.send_header("Content-Length", "1")
                self.end_headers()
                self.wfile.write(b"x")

            def log_message(self, *a):
                pass

        self.http = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.http.server_address[1]}/releases/download/uso/"

    def names(self):
        return sorted(p.rsplit("/", 1)[-1] for p in self.requests)

    def close(self):
        self.http.shutdown()
        self.http.server_close()


# ---- the root ----

def new_root(minimal="1.0.0", extra="", zone=None, method="1.0.0"):
    """Ana answers for the common context and for ventas; Beto collaborates in ventas. `extra` goes in the section «Versión
    mínima del plugin», after its version (another line such as «Contador de uso: no» or an invitation already noted)."""
    for f in (OPEN, CLOSE, MIRROR):
        if not f.is_file():
            raise SetupFailed(f"{f} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p77-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "Prueba"
    guide = (HEADER + f"# {TITLE}\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
            "| ventas | Las ventas | Ana Pérez | Beto Ruiz | todos |\n\n"
            "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n"
            + (f"Zona horaria: {zone}\n" if zone else "") +
            "\n## Quién es quién\n- Ana Pérez · ana@muestra.mx\n- Beto Ruiz · beto@muestra.mx\n\n"
            f"## Versión mínima del plugin\n{minimal}\n{extra}")
    files = {
        "guia.md": guide,
        "metodo.md": f"# Método de trabajo · versión {method}\n",
        "ventas/area.md": HEADER + "# Ventas\n\n## Proyectos\n- `campana/` — la campaña de fin de año\n",
        f"{PROJECT}/proyecto.md": HEADER + "# Campaña\n\n## Estatus\n2026-11-20 · **Empezada.**\n\n"
                                   "## Objetivo\nLanzar la campaña de fin de año.\n\n## Siguientes pasos\n- Escribir el plan.\n\n"
                                   "## Quién participa\nResponsable: Ana Pérez\n",
        f"{PROJECT}/sesiones.md": HEADER + "# Sesiones\n",
        f"{PROJECT}/decisiones.md": HEADER + "# Decisiones\n",
    }
    for path, text in files.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    rc, out = run([MIRROR, "instantanea", root], environment(root, "montaje"))
    if rc != 0:
        raise SetupFailed(f"mirror.py instantanea exited with {rc}: {out.strip()[-200:]}")
    return root


def environment(root, conversation, url="no"):
    """Each conversation, its own temporary folder (where the invitation's marker and the counter's go); without surface
    signals, and the counter off unless the URL of the fake GitHub is given."""
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "DECISIONBITS_USO_URL", "CI", "GITHUB_ACTIONS")}
    e["PATH"] = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    t = root.parent / f"temporal-{conversation}"
    t.mkdir(exist_ok=True)
    e.update(TMPDIR=str(t), TEMP=str(t), TMP=str(t), DECISIONBITS_USO_URL=url)
    return e


def run(args, env, py=None):
    r = subprocess.run([py or sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    return r.returncode, r.stdout


def open_(root, env, account=ANA, minimal=False, py=None):
    return run([OPEN, root] + (["--minima"] if minimal else [PROJECT]) + ["--cuenta", account, "--sin-fechas"], env, py)


def close_(root, env, account=ANA, session=True, check=False):
    today = datetime.date.today().isoformat()
    name = "Ana Pérez" if account == ANA else "Beto Ruiz"
    changes = ({"sesion": f"## {today}\nTema: el plan.\nAvances: escrito.\nSesión de: {name} con Decisionbits Local 2.0.0"}
               if session else
               {"decisiones": [f"## {today} · Usar el plan\nDecidió: usar el plan.\nPor qué: sirve.\nDescartado: nada."]})
    f = root.parent / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    rc, out = run([CLOSE, root, PROJECT, f, "--cuenta", account, "--cualquier-fecha", "--sin-fechas"]
                    + (["--comprobar"] if check else []), env)
    try:
        js = json.loads(out)
    except ValueError:
        js = {}
    return rc, out, js


def guide(root):
    return (root / "guia.md").read_text(encoding="utf-8")


def today_in(zone):
    from zoneinfo import ZoneInfo
    return datetime.datetime.now(ZoneInfo(zone)).date().isoformat()


# ---- what is read from the output ----

def section(out, name):
    m = re.search(r"^=== " + re.escape(name) + r".*?(?=^=== |\Z)", out, re.M | re.S)
    return m.group(0) if m else ""


def steps_that_invite(out):
    return [l for l in section(out, "RESPONSE").splitlines() if re.match(r"^\d+\. ", l) and "decisionbits.com/register" in l]


def mentions(out):
    """The lines that speak of registering, outside what the opening copies from guia.md (=== GUIDE) and the heading
    «=== RECORDS», which is something else."""
    without_guide = out.replace(section(out, "GUIDE"), "")
    return [l for l in without_guide.splitlines() if not l.startswith("=== RECORDS")
            and ("decisionbits.com/register" in l or re.search(r"registr|register|invitaci[oó]n|invitation", l, re.I))]


def quoted(text):
    """The texts between «» of the outer level (there may be other «» inside)."""
    outer, level, current = [], 0, ""
    for c in text:
        if c == "«":
            if level:
                current += c
            level += 1
        elif c == "»" and level:
            level -= 1
            if level:
                current += c
            else:
                outer.append(current)
                current = ""
        elif level:
            current += c
    return outer


def invitation_in(text):
    return [t for t in quoted(text) if "decisionbits.com/register" in t]


def fits(t):
    return t.count("\n") <= 1 and len(t) <= 300


def check_step(out, p, what):
    """The invitation's step as the brief asks for it: one, with the link, «Invitación», after answering, only once, and
    the text between «» with the link, in two lines. Returns the invitation's text (or None)."""
    steps = steps_that_invite(out)
    if len(steps) != 1:
        p.append(f"{what}: RESPONSE carries {len(steps)} steps with {URL} (one was expected)")
        return None
    step = steps[0]
    for missing, ok in (("«Invitación»", re.search(r"invitaci[oó]n|invitation", step, re.I)), (URL, URL in step),
                      ("«after answering»", "after answering" in step), ("«only once»", "only once" in step)):
        if not ok:
            p.append(f"{what}: the invitation's step does not say {missing}: «{step[:200]}»")
    texts = invitation_in(step)
    if len(texts) != 1:
        p.append(f"{what}: the step does not carry between «» a single text with the link ({len(texts)})")
        return None
    if not fits(texts[0]):
        p.append(f"{what}: the invitation does not fit in two lines ({len(texts[0])} characters, {texts[0].count(chr(10)) + 1} lines)")
    return texts[0]


def does_not_mention(out, p, what):
    m = mentions(out)
    if m:
        p.append(f"{what}: the opening speaks of registering: «{m[0][:160]}»")


# ---- what is read from skills/new/SKILL.md ----

def skill_new():
    f = NEW / "SKILL.md"
    if not f.is_file():
        raise SetupFailed(f"{f} is missing")
    return f.read_text(encoding="utf-8")


def guide_template(text):
    m = re.search(r"\*\*1\. `guia\.md`\.\*\*.*?```markdown\n(.*?)\n```", text, re.S)
    return m.group(1) if m else None


def when_done_root(text):
    """«What I answer when done» of level 1 (the root): the first one, up to the rule that opens level 2."""
    m = re.search(r"^## What I answer when done\n(.*?)(?=^---\s*$|^# Level 2)", text, re.M | re.S)
    return m.group(1) if m else None


def block(text, encabezado):
    m = re.search(r"^## " + re.escape(encabezado) + r"[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


# ---- the scenarios ----

def new_root_invites(p):
    text = skill_new()
    template = guide_template(text)
    if template is None:
        raise SetupFailed("skills/new/SKILL.md does not have the guia.md template (the ```markdown block of «**1. `guia.md`.**»)")
    vmin = block(template, "Versión mínima del plugin")
    if vmin is None:
        p.append("the guia.md template does not have the section «## Versión mínima del plugin»")
    elif not re.search(r"^Invitación a registrarse: AAAA-MM-DD\s*$", vmin, re.M):
        p.append("the template's section «Versión mínima del plugin» does not carry «Invitación a registrarse: AAAA-MM-DD»")
    answer = when_done_root(text)
    if answer is None:
        raise SetupFailed("skills/new/SKILL.md does not have «## What I answer when done» of level 1")
    texts = invitation_in(answer)
    from_skill = None
    if len(texts) != 1:
        p.append(f"«What I answer when done» does not carry between «» an invitation with {URL} ({len(texts)})")
    else:
        from_skill = texts[0]
        if not fits(from_skill):
            p.append(f"the invitation of new does not fit in two lines ({len(from_skill)} characters)")
        paragraph = next((x for x in answer.split("\n\n") if from_skill in x), "")
        if not re.search(r"context", paragraph, re.I):
            p.append("the invitation's paragraph in new does not say that it goes to whoever answers for the context")
    # the opening that invites: the same text, and it asks for no more than the counter's two downloads (P78)
    root = new_root()
    s = Server()
    try:
        rc, out = open_(root, environment(root, "1", s.url), minimal=True)
    finally:
        s.close()
    if rc != 0:
        p.append(f"the minimal opening exited with {rc}: {out.strip()[-200:]}")
    from_opening = check_step(out, p, "Ana's opening")
    if from_opening is None:
        p.append("the opening does not invite, so its text could not be compared with new's nor what goes out counted")
    else:
        if len(s.requests) != 2 or not all(re.fullmatch(r"[rv]-.*\.txt", n) for n in s.names()):
            p.append(f"an opening that invites makes other requests than the counter's two: {s.names()}")
        if from_skill is not None:
            a = " ".join(from_opening.replace(ORG, "[Organización]").split())
            b = " ".join(from_skill.split())
            if a != b:
                p.append(f"the invitation of new is not the opening's: «{b}» against «{a}»")
    scripts = sorted(str(f.relative_to(NEW)) for f in NEW.rglob("*") if f.suffix in (".py", ".sh", ".js"))
    if scripts:
        p.append(f"skills/new/ has scripts (something could leave the container when setting up): {scripts}")


def first_opening_invites(p):
    for what, method, minimal in (("the minimal", "1.0.0", True), ("the full", "1.0.0", False),
                                ("the minimal with metodo.md already at 2.0.0", "2.0.0", True)):
        root = new_root(method=method)
        rc, out = open_(root, environment(root, "1"), minimal=minimal)
        if rc != 0 or "WRITING: open" not in out:
            p.append(f"{what}: the opening exited with {rc} or without «WRITING: open»: {out.strip()[-200:]}")
        check_step(out, p, what)
    # only once per conversation: the minimal one invites and the full one of the same conversation no longer does
    root = new_root()
    env = environment(root, "1")
    _, out1 = open_(root, env, minimal=True)
    _, out2 = open_(root, env)
    if len(steps_that_invite(out1)) != 1:
        p.append("same conversation: the minimal one does not invite")
    if steps_that_invite(out2) or mentions(out2):
        p.append("same conversation: the full one invites again after the minimal one")


def other_account(p):
    root = new_root()
    before = guide(root)
    # control: in this root the invitation is due (Ana sees it); otherwise, Beto not seeing it proves nothing
    _, ctl = open_(root, environment(root, "ana"), minimal=True)
    if len(steps_that_invite(ctl)) != 1:
        p.append("control: in this root Ana does not see the invitation, so Beto's case proves nothing")
    rc1, out1 = open_(root, environment(root, "beto-1"), account=BETO, minimal=True)
    env = environment(root, "beto-2")
    rc2, out2 = open_(root, env, account=BETO)
    if rc1 != 0 or rc2 != 0 or "=== PROJECT" not in out2:
        p.append(f"Beto's openings exited with {rc1}/{rc2}: {out2.strip()[-200:]}")
    does_not_mention(out1, p, "Beto's minimal")
    does_not_mention(out2, p, "Beto's full")
    rc, out, js = close_(root, env, account=BETO)
    if rc != 0 or f"{PROJECT}/sesiones.md" not in js.get("escritos", []):
        p.append(f"Beto's close did not write his session (it exited with {rc}): {out.strip()[-300:]}")
    if "guia.md" in js.get("escritos", []) or guide(root) != before:
        p.append("Beto's close touched guia.md")
    # added: an account that is not in the root, and Ana in a read-only root
    rc3, out3 = open_(root, environment(root, "carla"), account=CARLA, minimal=True)
    does_not_mention(out3, p, "the minimal of an account that is not in «Quién es quién»")
    ro = new_root(minimal="99.0.0")
    rc4, out4 = open_(ro, environment(ro, "1"), minimal=True)
    if "WRITING: open" in out4:
        p.append("the root with «Versión mínima del plugin» 99.0.0 comes out with writing open: the case proves nothing")
    does_not_mention(out4, p, "Ana in a read-only root")


def _norm(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


PRICE = re.compile(r"\$\s?\d|\d\s?\$|\bmxn\b|\busd\b|precio|\bprice|gratis|\bfree\b")
MOVING = re.compile(r"pasate|cambiate|migra|move to|switch|upgrade")
HOSTED = re.compile(r"version alojada|hosted")
TO_IT = re.compile(r"pasate|migra a|move to|switch to|upgrade to|cambiate")


def never_migrate(p):
    root = new_root()
    _, out = open_(root, environment(root, "1"), minimal=True)
    steps = steps_that_invite(out)
    from_opening = invitation_in(steps[0]) if len(steps) == 1 else []
    answer = when_done_root(skill_new()) or ""
    from_skill = invitation_in(answer)
    if not from_opening:
        p.append("the opening does not carry the invitation: there is no text to look at")
    if not from_skill:
        p.append("«What I answer when done» of new does not carry the invitation: there is no text to look at")
    for what, texts in (("the opening's", from_opening), ("new's", from_skill)):
        for t in texts:
            for term in TERMS:
                if term not in t.lower():
                    p.append(f"{what} does not name «{term}»: «{t}»")
            n = _norm(t)
            if PRICE.search(n):
                p.append(f"{what} speaks of price: «{PRICE.search(n).group(0)}» in «{t}»")
            if MOVING.search(n):
                p.append(f"{what} invites to switch: «{MOVING.search(n).group(0)}» in «{t}»")
    for f in sorted(PLUGIN.rglob("*")):
        if not f.is_file() or f.suffix not in (".md", ".py", ".html", ".sh", ".json"):
            continue
        try:
            text = _norm(f.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, OSError):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+|\n\s*\n", text):
            if HOSTED.search(sentence) and TO_IT.search(sentence):
                p.append(f"{f.relative_to(REPO)} puts the hosted version together with moving to it: «{' '.join(sentence.split())[:200]}»")


def normalized(out):
    """Without the time of «ahora», without the temporary paths, without the invitation's step and without the steps' numbering."""
    out = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", "<hora>", out)
    out = re.sub(r"/[^\s`'\"«»]*aceptacion-p77-[^/\s]+", "<tmp>", out)
    lines = [l for l in out.splitlines() if not (re.match(r"^\d+\. ", l) and "decisionbits.com/register" in l)]
    return "\n".join(re.sub(r"^\d+\. ", "N. ", l) for l in lines)


def _modules(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            yield n.module.split(".")[0]


def nothing_else_changes(p):
    for noted in ("Invitación a registrarse: 2026-11-30\n", "- **invitación a registrarse:** 2026-11-30\n"):
        with_line, without_line = new_root(extra=noted), new_root()
        runs = {}
        for name, root in (("con", with_line), ("sin", without_line)):
            s = Server()
            try:
                env = environment(root, "1", s.url)
                runs[name] = (open_(root, env, minimal=True), open_(root, env), s.names())
            finally:
                s.close()
        (rc_wm, wm), (rc_wc, wc), req_with = runs["con"]
        (rc_om, om), (rc_oc, oc), req_without = runs["sin"]
        what = f"with «{noted.strip()}»"
        if not steps_that_invite(om):
            p.append(f"{what}: the twin without the line does not invite, so the comparison proves nothing")
        does_not_mention(wm, p, f"{what}, the minimal")
        does_not_mention(wc, p, f"{what}, the full")
        if (rc_wm, rc_wc) != (rc_om, rc_oc) or rc_wm != 0 or rc_wc != 0:
            p.append(f"{what}: the exit codes change: {(rc_wm, rc_wc)} against {(rc_om, rc_oc)}")
        for which, a, b in (("the minimal", wm, om), ("the full", wc, oc)):
            if normalized(a) != normalized(b):
                diff = next(((x, y) for x, y in zip(normalized(a).splitlines(), normalized(b).splitlines()) if x != y), ("", ""))
                p.append(f"{what}: {which} does not print the same as the twin without the invitation: «{diff[0][:120]}» against «{diff[1][:120]}»")
        if req_with != req_without or len(req_with) != 2:
            p.append(f"{what}: the counter does not ask for the same: {req_with} against {req_without}")
    # dependencies: open.py (and a context_core module that belongs to the invitation) with 3.9's grammar
    standard = getattr(sys, "stdlib_module_names", None)
    if not standard:
        raise SetupFailed("this Python does not give sys.stdlib_module_names (3.10 or later is needed to run this test)")
    for f in [OPEN] + sorted(f for f in (PLUGIN / "lib" / "context_core").glob("*.py") if re.search(r"invit|registr", f.stem)):
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"), feature_version=(3, 9))
        except SyntaxError as ex:
            p.append(f"{f.name} does not parse with Python 3.9's grammar: {ex}")
            continue
        outer = sorted({m for m in _modules(tree) if m not in standard and m not in ("context_core", "mirror") and not m.startswith("_")})
        if outer:
            p.append(f"{f.name} imports outside the standard library, context_core and mirror: {outer}")
    py39 = shutil.which("python3.9")
    if not py39:
        print("      (note: there is no python3.9 on this machine; only 3.9's grammar was checked)")
        return
    root = new_root()
    rc, out = open_(root, environment(root, "1"), minimal=True, py=py39)
    if rc != 0 or len(steps_that_invite(out)) != 1:
        p.append(f"with Python 3.9, open.py --minima exits with {rc} and {len(steps_that_invite(out))} invitation steps")


def the_root_remembers(p):
    # a and b: the session that showed it closes; the line, one, with the zone's date, below the version
    for what, extra, zone in (("root with «1.0.0»", "", None),
                             ("root with «1.0.0» and «Contador de uso: no», in Pacific/Kiritimati", "Contador de uso: no\n", "Pacific/Kiritimati")):
        root = new_root(extra=extra, zone=zone)
        env = environment(root, "1")
        _, out = open_(root, env, minimal=True)
        if len(steps_that_invite(out)) != 1:
            p.append(f"{what}: the opening did not show the invitation")
        rc, output, js = close_(root, env)
        if rc != 0:
            p.append(f"{what}: close.py exited with {rc}: {output.strip()[-300:]}")
        text = guide(root)
        today = today_in(zone or "America/Mexico_City")
        lines = LINE.findall(text)
        vmin = block(text, "Versión mínima del plugin") or ""
        body = [l for l in vmin.splitlines() if l.strip()]
        if len(lines) != 1:
            p.append(f"{what}: guia.md carries {len(lines)} lines «Invitación a registrarse:» after the close (one was expected)")
        elif f"Invitación a registrarse: {today}" not in body:
            p.append(f"{what}: the section «Versión mínima del plugin» does not carry «Invitación a registrarse: {today}» (the zone's date): {body}")
        if not body or body[0].strip() != "1.0.0":
            p.append(f"{what}: the section «Versión mínima del plugin» no longer starts with its version: {body}")
        if extra and "Contador de uso: no" not in body:
            p.append(f"{what}: «Contador de uso: no» was lost: {body}")
        if "guia.md" not in js.get("escritos", []):
            p.append(f"{what}: «guia.md» is not in «escritos»: {js.get('escritos')}")
        _, next_one = open_(root, environment(root, "2"), minimal=True)
        if "WRITING: open" not in next_one:
            p.append(f"{what}: after the close the opening no longer says «WRITING: open»")
        does_not_mention(next_one, p, f"{what}, Ana's next opening")
    # c, d, e, g: what does not write the line
    for what, how in (("with --comprobar", "comprobar"), ("a decision in the middle of a session (without «sesion»)", "decision"),
                      ("in a conversation that did not show it", "sin_apertura"), ("Beto's close", "beto")):
        root = new_root()
        before = guide(root)
        env = environment(root, "1")
        if how != "sin_apertura":
            _, out = open_(root, env, minimal=True)
            if len(steps_that_invite(out)) != 1:
                p.append(f"{what}: Ana's opening did not show the invitation, so the case proves nothing")
        rc, output, js = close_(root, env, account=BETO if how == "beto" else ANA,
                             session=how != "decision", check=how == "comprobar")
        if rc != 0:
            p.append(f"{what}: close.py exited with {rc}: {output.strip()[-300:]}")
        if guide(root) != before or "guia.md" in js.get("escritos", []):
            p.append(f"{what}: guia.md was touched")
    # f: it showed it and did not close: the next conversation shows it again
    root = new_root()
    _, first = open_(root, environment(root, "1"), minimal=True)
    _, second = open_(root, environment(root, "2"), minimal=True)
    if len(steps_that_invite(first)) != 1 or len(steps_that_invite(second)) != 1:
        p.append(f"without a close: the first conversation shows it {len(steps_that_invite(first))} times and the next one "
                 f"{len(steps_that_invite(second))} (one and one were expected)")


CASES = [
    ("A new root invites once (esencial)", new_root_invites),
    ("The first opening of whoever answers for the context invites once (esencial)", first_opening_invites),
    ("Another account does not see it", other_account),
    ("It never suggests migrating", never_migrate),
    ("Nothing else changes", nothing_else_changes),
    ("The root remembers it (esencial)", the_root_remembers),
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
