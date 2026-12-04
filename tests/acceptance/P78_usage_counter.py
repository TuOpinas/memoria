#!/usr/bin/env python3
"""P78 · The usage counter (scenarios from Juanjo Jiménez-Alfaro's build brief for F14 of December 3,
taller/encargo-construccion-F14-P78.md, approved that day, and from decision decisionbits-product/plugin#2026-12-03-4).

Each opening downloads, once per conversation, two files of a public release of decisionbits/plugins (tag `uso`):
`r-<n>.txt`, with n the sha256 of the root's title (the first «# » line of guia.md) modulo 512, in three digits, and
`v-<version>-<surface>.txt`. GitHub counts the downloads; nothing else is sent. Here GitHub is played by a local server
in this process, which open.py reaches through DECISIONBITS_USO_URL (only the tests read it); the «already counted»
marker goes in the system's temporary folder, which each case isolates with TMPDIR.

- S1 (esencial) · An opening counts once. `open.py --minima` and then the full `open.py` in the same conversation: the
  server gets exactly two GETs, `r-<n>.txt` with the expected n and `v-<version>-<surface>.txt`, and what the opening
  prints is the same as without the server.
- S2 (esencial) · Nothing else leaves. Neither carries the title, the account, a path, a query or headers other than
  urllib's defaults, and the bucket is three digits.
- S3 (esencial) · Without network nothing changes. A server that does not answer, or that answers 404 or 500: the
  opening prints the same, exits with the same code and takes at most 3 seconds more.
- S4 · A root that says no. guia.md with «Contador de uso: no»: no request, and the opening says nothing about it.
- S5 · The surface. With the cloud variable, with a PATH that starts with /opt/cowork/, and with neither: the version
  file says `nube`, `escritorio` or `desconocida`, and the «Sesión de:» line close.py writes ends in that word.
- S6 · Size and dependencies. open.py imports nothing outside the standard library, context_core and mirror (the
  plugin's own), and still runs with Python 3.9.

Usage, from the repository root: python3 -I tests/acceptance/P78_usage_counter.py (0 passes, 1 fails, 2 not set up).
"""
import ast, atexit, datetime, hashlib, http.server, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile
import threading, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESSION = PLUGIN / "skills" / "session"
OPEN, CLOSE, MIRROR = SESSION / "open.py", SESSION / "close.py", PLUGIN / "mirror.py"
TITLE = "Prueba · esta carpeta"
ANA = "ana@muestra.mx"
PROJECT = "ventas/campana"
HEADER = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
ALLOWED = {"host", "user-agent", "accept-encoding", "connection"}   # what urllib sends by default


class SetupFailed(Exception):
    pass


def version():
    m = re.search(r'^ESTE_PLUGIN = "([0-9.]+)"', OPEN.read_text(encoding="utf-8"), re.M)
    if not m:
        raise SetupFailed("open.py does not have the line ESTE_PLUGIN")
    return m.group(1)


def bucket(title):
    return int(hashlib.sha256(title.encode("utf-8")).hexdigest(), 16) % 512


# ---- the fake GitHub ----

class Server:
    """A local HTTP server that notes each request (line, path and raw headers). mode: 200, 404, 500 or «silent»
    (accepts the connection and never answers)."""

    def __init__(self, mode=200):
        self.requests, self.mode = [], mode
        if mode == "silent":
            self.sock = socket.socket()
            self.sock.bind(("127.0.0.1", 0))
            self.sock.listen(16)
            self.port = self.sock.getsockname()[1]
            self.open_conns = []
            threading.Thread(target=self._accept_and_stay_silent, daemon=True).start()
            return
        me = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                me.requests.append({"linea": self.requestline, "ruta": self.path,
                                      "cabeceras": [(k, v) for k, v in self.headers.items()]})
                self.send_response(me.mode)
                self.send_header("Content-Length", "1")
                self.end_headers()
                self.wfile.write(b"x")

            def log_message(self, *a):
                pass

        self.http = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.http.server_address[1]
        threading.Thread(target=self.http.serve_forever, daemon=True).start()

    def _accept_and_stay_silent(self):
        while True:
            try:
                c, _ = self.sock.accept()
            except OSError:
                return
            self.open_conns.append(c)
            self.requests.append({"linea": "(connection without an answer)", "ruta": "", "cabeceras": []})

    @property
    def url(self):
        return f"http://127.0.0.1:{self.port}/releases/download/uso/"

    def close(self):
        if self.mode == "silent":
            for c in self.open_conns:
                c.close()
            self.sock.close()
        else:
            self.http.shutdown()
            self.http.server_close()


def dead_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return f"http://127.0.0.1:{p}/releases/download/uso/"


# ---- the root ----

def new_root(no_count=False):
    for f in (OPEN, CLOSE, MIRROR):
        if not f.is_file():
            raise SetupFailed(f"{f} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p78-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "Prueba"
    (tmp / "temporal").mkdir()
    guide = (HEADER + f"# {TITLE}\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Quién lee |\n|---|---|---|---|---|\n"
            "| ventas | Las ventas | Ana Pérez | — | todos |\n\n"
            "## Quién responde por qué\n- Contexto común: Ana Pérez (ana@muestra.mx).\n\n"
            "## Quién es quién\n- Ana Pérez · ana@muestra.mx\n\n"
            "## Versión mínima del plugin\n1.0.0\n" + ("Contador de uso: no\n" if no_count else ""))
    files = {
        "guia.md": guide,
        "metodo.md": "# Método de trabajo · versión 1.0.0\n",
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
    rc, out, _ = run([MIRROR, "instantanea", root], environment(root, "no"))
    if rc != 0:
        raise SetupFailed(f"mirror.py instantanea exited with {rc}: {out.strip()[-200:]}")
    return root


def environment(root, url, surface="desconocida"):
    """The process's environment: without the surface signals except the one asked for, with this root's temporary folder
    (the once-per-conversation marker) and the URL of the fake GitHub."""
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "DECISIONBITS_USO_URL", "CI", "GITHUB_ACTIONS")}
    path_var = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    e["PATH"] = path_var
    if surface == "nube":
        e["CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE"] = "cloud_default"
    elif surface == "escritorio":
        e["PATH"] = "/opt/cowork/claude-bin:" + path_var
    t = str(root.parent / "temporal")
    e.update(TMPDIR=t, TEMP=t, TMP=t, DECISIONBITS_USO_URL=url)
    return e


def run(args, env, py=None):
    t0 = time.monotonic()
    r = subprocess.run([py or sys.executable, "-I", *map(str, args)], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=120)
    return r.returncode, r.stdout, time.monotonic() - t0


def open_(root, env, minimal=False, py=None):
    args = [OPEN, root] + (["--minima"] if minimal else [PROJECT]) + ["--cuenta", ANA, "--sin-fechas"]
    return run(args, env, py)


def normalized(out):
    """What changes from one run to another with nothing to do with the counter: the time of «ahora» and the root's paths."""
    out = re.sub(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}", "<hora>", out)
    return re.sub(r"/[^\s`'\"«»]*aceptacion-p78-[^/\s]+", "<tmp>", out)


def twin(no_count=False):
    """Another identical root (another temporary folder, so another marker): the reference run."""
    return new_root(no_count)


# ---- the scenarios ----

def counts_once(p):
    root, ver = new_root(), version()
    s = Server()
    try:
        env = environment(root, s.url, "nube")
        rc1, out1, _ = open_(root, env, minimal=True)
        rc2, out2, _ = open_(root, env)
    finally:
        s.close()
    ref = twin()
    env_ref = environment(ref, dead_port(), "nube")
    rr1, ref1, _ = open_(ref, env_ref, minimal=True)
    rr2, ref2, _ = open_(ref, env_ref)
    paths = sorted(x["ruta"].rsplit("/", 1)[-1] for x in s.requests)
    expected = sorted([f"r-{bucket(TITLE):03d}.txt", f"v-{ver}-nube.txt"])
    if paths != expected:
        p.append(f"the minimal and the full ask for {paths}; exactly {expected} were expected")
    if (rc1, rc2) != (rr1, rr2):
        p.append(f"the exit codes change with the server: {(rc1, rc2)} against {(rr1, rr2)}")
    if rc2 != 0 or "=== PROJECT" not in out2:
        p.append(f"the full opening did not open the project (it exited with {rc2}): {out2.strip()[-300:]}")
    for what, a, b in (("the minimal", out1, ref1), ("the full", out2, ref2)):
        if normalized(a) != normalized(b):
            p.append(f"{what} does not print the same with the server as without it")


def nothing_else(p):
    root = new_root()
    s = Server()
    try:
        open_(root, environment(root, s.url, "nube"), minimal=True)
    finally:
        s.close()
    if len(s.requests) != 2:
        p.append(f"two requests were expected and {len(s.requests)} arrived")
    forbidden = [TITLE, TITLE.split(" · ")[0], ANA, "ana", str(root), root.name, "Prueba", "aceptacion-p78"]
    for x in s.requests:
        name = x["ruta"].rsplit("/", 1)[-1]
        if "?" in x["ruta"] or "#" in x["ruta"]:
            p.append(f"the request carries a query or a fragment: {x['ruta']}")
        if not x["ruta"].startswith("/releases/download/uso/"):
            p.append(f"the request does not go to the folder of the given URL: {x['ruta']}")
        if not (re.fullmatch(r"r-\d{3}\.txt", name) or re.fullmatch(r"v-\d+\.\d+\.\d+-(nube|escritorio|desconocida)\.txt", name)):
            p.append(f"the requested file is neither a three-digit bucket nor a version one: {name}")
        extra = [k for k, _ in x["cabeceras"] if k.lower() not in ALLOWED]
        if extra:
            p.append(f"the request carries headers other than urllib's: {extra}")
        ua = dict((k.lower(), v) for k, v in x["cabeceras"]).get("user-agent", "")
        if ua and not ua.startswith("Python-urllib/"):
            p.append(f"the User-Agent is not urllib's default: {ua}")
        raw = x["linea"] + "\n" + "\n".join(f"{k}: {v}" for k, v in x["cabeceras"])
        for f in forbidden:
            if f.lower() in raw.lower():
                p.append(f"the request carries «{f}»: {raw[:200]}")


def without_network(p):
    for mode in ("silent", 404, 500):
        root, ref = new_root(), twin()
        s = Server(mode)
        try:
            rc, out, t = open_(root, environment(root, s.url), minimal=True)
            rc_c, out_c, t_c = open_(root, environment(root, s.url))
        finally:
            s.close()
        env_ref = environment(ref, "no")   # without the counter: the reference for what it prints and how long it takes
        rr, ro, tr = open_(ref, env_ref, minimal=True)
        rr_c, ro_c, tr_c = open_(ref, env_ref)
        if not s.requests:
            p.append(f"{mode}: the server got no connection, so nothing was tested")
        if (rc, rc_c) != (rr, rr_c):
            p.append(f"{mode}: the exit codes change: {(rc, rc_c)} against {(rr, rr_c)}")
        if normalized(out) != normalized(ro) or normalized(out_c) != normalized(ro_c):
            p.append(f"{mode}: the opening does not print the same")
        if (t + t_c) - (tr + tr_c) > 3.5:
            p.append(f"{mode}: the opening takes {(t + t_c) - (tr + tr_c):.1f} s more (at most 3)")


def root_that_says_no(p):
    root = new_root(no_count=True)
    s = Server()
    try:
        env = environment(root, s.url, "nube")
        rc1, out1, _ = open_(root, env, minimal=True)
        rc2, out2, _ = open_(root, env)
    finally:
        s.close()
    if s.requests:
        p.append(f"with «Contador de uso: no» {len(s.requests)} requests were made: {[x['ruta'] for x in s.requests]}")
    if rc1 != 0 or rc2 != 0:
        p.append(f"the opening exited with {rc1}/{rc2}")
    for what, out in (("the minimal", out1), ("the full", out2)):
        if re.search(r"contador|uso de|usage|telemetr", out, re.I):
            p.append(f"{what} says something about the counter: «{[l for l in out.splitlines() if re.search(r'contador|usage|telemetr', l, re.I)][:2]}»")


def session_line(root, env):
    today = datetime.date.today().isoformat()
    changes = {"sesion": f"## {today}\nTema: el plan.\nAvances: escrito.\nSesión de: Ana Pérez con Decisionbits Local 2.0.0"}
    f = root.parent / "cambios.json"
    f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    rc, out, _ = run([CLOSE, root, PROJECT, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-fechas"], env)
    text = (root / PROJECT / "sesiones.md").read_text(encoding="utf-8")
    lines = [l for l in text.splitlines() if re.match(r"^Sesi[oó]n de\s*:", l)]
    return rc, out, (lines[-1] if lines else "")


def surface(p):
    ver = version()
    for surf in ("nube", "escritorio", "desconocida"):
        root = new_root()
        s = Server()
        try:
            env = environment(root, s.url, surf)
            open_(root, env, minimal=True)
        finally:
            s.close()
        paths = [x["ruta"].rsplit("/", 1)[-1] for x in s.requests]
        if f"v-{ver}-{surf}.txt" not in paths:
            p.append(f"{surf}: the version file is not v-{ver}-{surf}.txt: {paths}")
        rc, out, line = session_line(root, environment(root, "no", surf))
        if rc != 0:
            p.append(f"{surf}: close.py exited with {rc}: {out.strip()[-300:]}")
        elif not re.search(r"(^|\s)" + surf + r"\s*$", line):
            p.append(f"{surf}: the line «Sesión de:» does not end in «{surf}»: «{line}»")
        elif line.count(surf) != 1:
            p.append(f"{surf}: the line «Sesión de:» repeats the surface: «{line}»")


def _modules(tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                yield a.name.split(".")[0]
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            yield n.module.split(".")[0]


def size_and_dependencies(p):
    standard = getattr(sys, "stdlib_module_names", None)
    if not standard:
        raise SetupFailed("this Python does not give sys.stdlib_module_names (3.10 or later is needed to run this test)")
    own = {"context_core", "mirror"}
    for f in [OPEN] + sorted((PLUGIN / "lib" / "context_core").glob("*.py")):
        if f.parent.name == "context_core" and "usage" not in f.stem:
            continue
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"), feature_version=(3, 9))
        except SyntaxError as ex:
            p.append(f"{f.name} does not parse with Python 3.9's grammar: {ex}")
            continue
        outer = sorted({m for m in _modules(tree) if m not in standard and m not in own and not m.startswith("_")})
        if outer:
            p.append(f"{f.name} imports outside the standard library and context_core: {outer}")
    py39 = shutil.which("python3.9")
    if not py39:
        print("      (note: there is no python3.9 on this machine; only 3.9's grammar was checked)")
        return
    root = new_root()
    s = Server()
    try:
        rc, out, _ = open_(root, environment(root, s.url, "nube"), minimal=True, py=py39)
    finally:
        s.close()
    if rc != 0:
        p.append(f"with Python 3.9, open.py --minima exits with {rc}: {out.strip()[-300:]}")
    elif len(s.requests) != 2:
        p.append(f"with Python 3.9, the opening made {len(s.requests)} requests (two were expected)")


CASES = [
    ("An opening counts once", counts_once),
    ("Nothing else leaves", nothing_else),
    ("Without network nothing changes", without_network),
    ("A root that says no", root_that_says_no),
    ("The surface", surface),
    ("Size and dependencies", size_and_dependencies),
]


def main():
    failures = 0
    try:
        version()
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
