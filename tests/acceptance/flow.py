"""Common harness of P01–P03's acceptance tests (it is not a test: run.py only runs the files that start with a piece
and «_»).

What is tested is the development kit's workflow template, plugins/decisionbits-local/skills/development/templates/
pruebas-aceptacion.yml, as GitHub would run it on a pull request: a temporary git repository is set up with the pull
request's base and head, and the workflow's «run:» steps are run, in order, with its top «env:», each step's «env:» and
what GitHub puts in ${{ … }} (the pull request's base, head and title). With comprobar(env_wf=…) the test changes the
top «env:» as a project that set up the kit leaves it, and the runner changes with its «CORREDOR»;
removing «CORREDOR» with None requires pytest, the same as not declaring it. With
comprobar(ejecutables=…) it leaves repository files executable (a runner of its own, a fake node_modules/.bin/vitest).
Standard library only (Python 3.9+), reading nothing else of the plugin.

Of the workflow a subset is understood: at the top, «name», «on» (with «pull_request»), «permissions», «concurrency», «env»
and «jobs»; a
single job with «name», «runs-on», «timeout-minutes» and «steps»; steps with «name», «uses», «with», «env» and «run: |», and an «if:» only in a «uses:» step, which is not run; one-line
values, and the expressions for the pull request's base, head and title, only in «env». Faced with anything else («if:» in a «run:» step,
«shell:», «defaults:», another job, another expression, a step that writes to $GITHUB_ENV or $GITHUB_PATH) the test is not
set up (exit 2) instead of running something different from what GitHub would run. The steps run with «bash -e», which
is what GitHub uses when the step does not say «shell:» (without pipefail: if it needs it, the step sets it), and the
template asks for bash 4 or later. The steps' environment is built from scratch (PATH, HOME, language and temporary
folder), so that the terminal's colour, PYTHONPATH or the git configuration of whoever runs it do not change the result.

A test that uses this harness exits with 0 if it passes, with 1 if it fails and with 2 if it could not be set up
(without git, without the template, without pytest with the pytest runner, without node or npx with the vitest runner):
that does not mean the piece is missing, and run.py counts it as an error.
"""
import atexit, itertools, os, pathlib, re, shutil, signal, subprocess, sys, tempfile, traceback

RAIZ = pathlib.Path(__file__).resolve().parents[2]
YML = RAIZ / "plugins" / "decisionbits-local" / "skills" / "development" / "templates" / "acceptance-tests.yml"
WORKFLOW = ".github/workflows/pruebas-aceptacion.yml"


class Montaje(Exception):
    """The test could not be set up: exits with 2."""


# ---------- temporary files: one folder per process, removed on exit ----------
_TMP = None
_counter = itertools.count(1)


def _tmp(nombre, carpeta=False):
    global _TMP
    if _TMP is None:
        _TMP = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-"))
        atexit.register(shutil.rmtree, _TMP, True)
        try:   # so that a SIGTERM also goes through atexit
            signal.signal(signal.SIGTERM, lambda *_: sys.exit(2))
        except (ValueError, OSError):
            pass
    p = _TMP / f"{nombre}-{next(_counter)}"
    if carpeta:
        p.mkdir()
    return p


# ---------- reading the template (without PyYAML) ----------
def _value(v):
    v = v.strip()
    if v[:1] in ("'", '"'):
        q = v[0]
        end = v.find(q, 1)
        if end > 0:
            rest = v[end + 1:].strip()
            if rest and not rest.startswith("#"):
                raise Montaje(f"no se entiende el valor {v!r} de la plantilla (comillas dentro de comillas)")
            return v[1:end]
    if v[:1] in ("|", ">"):
        raise Montaje(f"no se entiende el valor {v!r} de la plantilla (varias líneas)")
    m = re.search(r"\s#", v)
    return (v[:m.start()] if m else v).strip()


def _map(lineas, i, indent):
    """A «key: value» map with one single line per key, from line i, with that indentation."""
    out = {}
    while i < len(lineas):
        l = lineas[i]
        if not l.strip() or l.lstrip().startswith("#"):
            i += 1
            continue
        s = len(l) - len(l.lstrip())
        if s < indent:
            break
        if s == indent:
            m = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", l)
            if m:
                out[m.group(1)] = _value(m.group(2))
        i += 1
    return out


def plantilla():
    """(the workflow's env, [steps]): each step is {"nombre", "env", "run"}; the «uses:» ones carry no run."""
    if not YML.is_file():
        raise Montaje(f"no está la plantilla {YML.relative_to(RAIZ)}")
    lineas = YML.read_text(encoding="utf-8").split("\n")
    env = {}
    for i, l in enumerate(lineas):
        if l.startswith("env:"):
            env = _map(lineas, i + 1, 2)
            break
    def keys(indent, start=0, stop=None):
        return [(i, m.group(1)) for i, l in enumerate(lineas[start:stop], start)
                for m in [re.match(r"^" + " " * indent + r"([^\s#-][^:]*):", l)] if m]
    top = keys(0)
    for _, c in top:
        if c not in ("name", "on", "permissions", "concurrency", "env", "jobs"):
            raise Montaje(f"la plantilla usa «{c}:» arriba, que este arnés no entiende")
    pos = {c: i for i, c in top}
    if "on" not in pos or "jobs" not in pos:
        raise Montaje("la plantilla no tiene «on:» o «jobs:»")
    end_on = min([i for i, _ in top if i > pos["on"]] or [len(lineas)])
    in_on = [c for _, c in keys(2, pos["on"] + 1, end_on)]
    if in_on != ["pull_request"]:
        raise Montaje(f"«on:» tiene que ser solo «pull_request» (tiene {', '.join(in_on) or 'otra forma'})")
    for _, c in keys(4, pos["on"] + 1, end_on):
        if c != "types":
            raise Montaje(f"«on: pull_request» usa «{c}:», que este arnés no entiende")
    if len(keys(2, pos["jobs"] + 1)) != 1:
        raise Montaje("la plantilla tiene más de un job: este arnés solo entiende uno")
    for _, c in keys(4, pos["jobs"] + 1):
        if c not in ("name", "runs-on", "timeout-minutes", "steps"):
            raise Montaje(f"el job usa «{c}:», que este arnés no entiende")
    where = [i for i, l in enumerate(lineas) if re.match(r"^\s+steps:\s*$", l)]
    if not where:
        raise Montaje("la plantilla no tiene «steps:»")
    if len(where) > 1:
        raise Montaje("la plantilla tiene más de un job: este arnés solo entiende uno")
    i = where[0]
    j = i + 1
    while j < len(lineas) and not lineas[j].strip():
        j += 1
    m = re.match(r"^(\s*)- ", lineas[j])
    if not m:
        raise Montaje("no se reconocen los pasos de la plantilla")
    ind = len(m.group(1))
    steps, current = [], None
    k = j
    while k < len(lineas):
        l = lineas[k]
        if l.strip() and (len(l) - len(l.lstrip())) < ind:
            break
        if re.match(r"^" + " " * ind + r"- ", l):
            current = {"nombre": "", "env": {}, "run": None, "if": False}
            steps.append(current)
            l = " " * (ind + 2) + l[ind + 2:]
            lineas[k] = l
        c = re.match(r"^" + " " * (ind + 2) + r"([a-z-]+):\s*(.*)$", l)
        if l.strip() and not l.lstrip().startswith("#") and (len(l) - len(l.lstrip())) == ind + 2 and not c:
            raise Montaje(f"no se entiende esta línea de un paso de la plantilla: {l.strip()[:60]}")
        if current is not None and c:
            key, rest = c.group(1), c.group(2)
            if key not in ("name", "uses", "with", "env", "run", "if"):
                raise Montaje(f"el paso «{current['nombre']}» usa «{key}:», que este arnés no entiende")
            if key == "name":
                current["nombre"] = _value(rest)
            elif key == "if":
                current["if"] = True
            elif key == "env":
                if rest.strip():
                    raise Montaje(f"el paso «{current['nombre']}» trae su «env:» en una línea, que este arnés no entiende")
                current["env"] = _map(lineas, k + 1, ind + 4)
            elif key == "run":
                if rest.strip().startswith("|"):
                    cuerpo, n = [], k + 1
                    while n < len(lineas) and (not lineas[n].strip() or (len(lineas[n]) - len(lineas[n].lstrip())) > ind + 2):
                        cuerpo.append(lineas[n])
                        n += 1
                    while cuerpo and not cuerpo[-1].strip():
                        cuerpo.pop()
                    common = min((len(x) - len(x.lstrip()) for x in cuerpo if x.strip()), default=0)
                    current["run"] = "\n".join(x[common:] for x in cuerpo) + "\n"
                    k = n
                    continue
                if rest.strip().startswith(">"):
                    raise Montaje("un «run: >» de la plantilla no se entiende")
                current["run"] = rest + "\n"
        k += 1
    if not any(p["run"] for p in steps):
        raise Montaje("la plantilla no tiene pasos «run:»")
    for p in steps:
        if p["if"] and p["run"] is not None:
            raise Montaje(f"el paso «{p['nombre']}» lleva «if:» y «run:»: este arnés no evalúa la condición")
        if p["run"] and "${{" in p["run"]:
            raise Montaje(f"el paso «{p['nombre']}» usa una expresión de GitHub dentro de «run:», que este arnés no sustituye")
        if p["run"] and re.search(r"GITHUB_(ENV|PATH)\b", p["run"]):
            raise Montaje(f"el paso «{p['nombre']}» escribe en $GITHUB_ENV o $GITHUB_PATH, que este arnés no aplica")
    return env, steps


# ---------- the pull request's repository ----------
def _clean_env():
    """An environment built from scratch: only where the programs are, the home folder, the language and the temporary
    folder. Nothing of git, of GitHub, of pytest or of the Python of whoever runs it, and git without outside configuration."""
    env = {k: v for k, v in os.environ.items()
           if k in ("PATH", "HOME", "LANG", "TMPDIR", "SYSTEMROOT") or k.startswith("LC_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", XDG_CONFIG_HOME=str(_tmp("xdg", carpeta=True)))
    return env


def _git(d, *a):
    r = subprocess.run(["git", "-c", "user.name=Prueba", "-c", "user.email=p@e.test", "-c", "commit.gpgsign=false",
                        "-c", "core.hooksPath=/dev/null", "-c", "core.excludesFile=/dev/null", "-c", "core.attributesFile=/dev/null",
                        "-C", str(d), *a], capture_output=True, text=True, errors="replace", env=_clean_env())
    if r.returncode != 0:
        raise Montaje(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r.stdout.strip()


def _write(d, files, ejecutables=()):
    """Writes the files (None deletes). Those in «ejecutables» are left with execute permission (0755), which
    git stores in the commit as 100755."""
    for path, texto in files.items():
        p = d / path
        if texto is None:
            if p.exists():
                _git(d, "rm", "-rq", path)
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        if path in ejecutables:
            p.chmod(0o755)
            if not os.access(p, os.X_OK):
                raise Montaje(f"{path} no queda ejecutable: la carpeta temporal está en un sistema de archivos noexec")


def repositorio(base, cabeza, despues=None, ejecutables=()):
    """A repository with the base (main's files) and a branch with the pull request's changes (None deletes). It carries
    the template's workflow in its place, like a repository that already set up the kit. With «despues», main receives
    those changes after the branch is cut, and what is left in the folder is the merge of both, like GitHub's checkout on
    a pull request. The paths in «ejecutables» (a list or tuple, written the same as in the base, the head or «despues»)
    are left executable in the folder and in the commits. Returns (folder, base sha, head sha)."""
    if not shutil.which("git"):
        raise Montaje("no hay git")
    if not isinstance(ejecutables, (list, tuple)):
        raise Montaje("ejecutables: tiene que ser una lista o tupla de rutas, no " + type(ejecutables).__name__)
    loose = [r for r in ejecutables if r not in {**base, **cabeza, **(despues or {})}]
    if loose:
        raise Montaje("ejecutables: no están en la base, la cabeza ni «despues»: " + ", ".join(map(str, loose)))
    ejecutables = frozenset(ejecutables)
    d = _tmp("repo", carpeta=True)
    _git(d, "init", "-q", "-b", "main")
    _git(d, "config", "core.fileMode", "true")
    everything = {WORKFLOW: YML.read_text(encoding="utf-8"), "app/main.py": "x = 1\n"}
    everything.update(base)
    _write(d, everything, ejecutables)
    _git(d, "add", "-A")
    _git(d, "commit", "-qm", "base")
    sha_base = _git(d, "rev-parse", "HEAD")
    _git(d, "checkout", "-qb", "pull-request")
    _write(d, cabeza, ejecutables)
    _git(d, "add", "-A")
    _git(d, "commit", "-qm", "cambio", "--allow-empty")
    sha_head = _git(d, "rev-parse", "HEAD")
    if despues:
        _git(d, "checkout", "-q", "main")
        _write(d, despues, ejecutables)
        _git(d, "add", "-A")
        _git(d, "commit", "-qm", "main sigue")
        sha_base = _git(d, "rev-parse", "HEAD")
        _git(d, "checkout", "-q", "--detach", sha_head)
        _git(d, "merge", "-q", "--no-edit", "main")
    # as actions/checkout leaves the repository on a pull request: HEAD detached and no local branches
    _git(d, "checkout", "-q", "--detach")
    _git(d, "update-ref", "refs/remotes/origin/main", sha_base)
    _git(d, "branch", "-qD", "main", "pull-request")
    return d, sha_base, sha_head


_comprobado = set()


def _requirements(env, corredor=None):
    """What the steps need from the environment, with the same PATH they run with: if it is missing, it is not set up (2).
    It depends on the «CORREDOR» of the top «env:»: without it or with «pytest», pytest in the PATH's python3; with
    «vitest», node and npx; with any other value (a runner of its own, empty, another word) neither of the two, since what
    is missing is said by the control."""
    kind = "pytest" if corredor is None or corredor == "pytest" else "vitest" if corredor == "vitest" else "otro"
    if kind in _comprobado:
        return
    if not shutil.which("bash", path=env.get("PATH")):
        raise Montaje("no hay bash")
    r = subprocess.run(["bash", "-c", "echo ${BASH_VERSINFO[0]}"], capture_output=True, text=True, env=env)
    if not r.stdout.strip().isdigit() or int(r.stdout.strip()) < 4:
        raise Montaje("el bash del PATH es anterior al 4 (macOS trae el 3.2): los pasos del workflow no corren con él")
    if kind == "pytest":
        if subprocess.run(["bash", "-c", "python3 -m pytest --version"], capture_output=True, env=env).returncode != 0:
            raise Montaje("el python3 del PATH no tiene pytest (python3 -m pip install pytest): la plantilla corre las pruebas con él")
    elif kind == "vitest":
        missing = [p for p in ("node", "npx") if not shutil.which(p, path=env.get("PATH"))]
        if missing:
            raise Montaje(f"con «CORREDOR: vitest» los pasos necesitan {' y '.join(missing)} en el PATH, y no está"
                          + ("n" if len(missing) > 1 else ""))
    _comprobado.add(kind)


def _environment(d, extra, corredor=None):
    env = _clean_env()
    _requirements(env, corredor)
    files = {}
    for v in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_STEP_SUMMARY"):
        files[v] = _tmp(v.lower())
        files[v].write_text("", encoding="utf-8")
    env.update({k: str(v) for k, v in files.items()})
    env.update(RUNNER_TEMP=str(_tmp("runner", carpeta=True)),
               GITHUB_WORKFLOW_REF=f"prueba/repo/{WORKFLOW}@refs/pull/1/merge", GITHUB_WORKSPACE=str(d))
    env.update(extra or {})
    return env


def _expressions(v, context):
    def one(m):
        if m.group(1) not in context:
            raise Montaje(f"la plantilla usa la expresión «{m.group(1)}», que este arnés no conoce")
        return context[m.group(1)]
    return re.sub(r"\$\{\{\s*([^}]*?)\s*\}\}", one, v)


def comprobar(base, cabeza, titulo, extra=None, cuerpo="", autor="persona", despues=None, omitir=("Prepara el entorno",),
              env_wf=None, ejecutables=(), borrador=False):
    """Runs the whole workflow on a pull request and returns (exit code, output). As on GitHub, it stops at the first
    step that fails. extra: variables for the seeded tests (e.g. where they write their marks); the template's «env:»
    overrides them. despues: what main receives after the branch is cut (see repositorio). omitir: steps that are not
    run; by default the one that installs, so as not to change the environment of whoever runs the tests (the harness
    already checks that what the runner asks for is there). env_wf: changes to the template's top «env:», as a project
    that set up the kit leaves them ({"CORREDOR": "vitest", "CONFIG": None}: a value sets it, even "", and None removes
    the key); they go to the steps' environment, which is where the control reads «CORREDOR» and «CONFIG», as on GitHub.
    ejecutables: paths of the temporary repository that are left with execute permission, in the folder and in git (see
    repositorio). borrador: the pull request is a draft (github.event.pull_request.draft)."""
    template_env, steps = plantilla()
    effective = dict(template_env)
    for k, v in (env_wf or {}).items():
        if v is None:
            effective.pop(k, None)
        else:
            effective[k] = v
    d, sb, sh = repositorio(base, cabeza, despues, ejecutables)
    context = {"github.event.pull_request.base.sha": sb, "github.event.pull_request.head.sha": sh,
                "github.event.pull_request.title": titulo, "github.event.pull_request.body": cuerpo,
                "github.event.pull_request.user.login": autor, "github.event.pull_request.number": "1",
                "github.event.pull_request.draft": "true" if borrador else "false"}
    env = _environment(d, extra, effective.get("CORREDOR"))
    env.update({k: _expressions(v, context) for k, v in effective.items()})
    salida = []
    for step in steps:
        if not step["run"] or step["nombre"] in omitir:
            continue
        e = dict(env)
        e.update({k: _expressions(v, context) for k, v in step["env"].items()})
        script = _tmp("paso.sh")
        script.write_text(step["run"], encoding="utf-8")
        r = subprocess.run(["bash", "--noprofile", "--norc", "-e", str(script)], cwd=d, env=e, capture_output=True,
                           text=True, errors="replace", stdin=subprocess.DEVNULL, timeout=600)
        salida.append(f"--- paso «{step['nombre']}» (salida {r.returncode})\n{r.stdout}{r.stderr}")
        if r.returncode != 0:
            return r.returncode, "\n".join(salida)
    return 0, "\n".join(salida)


# ---------- the seeded tests and what they leave ----------
def sembrada(nombre, resultado="pasa", funcion=None):
    """The text of a pytest test file with a test that leaves its mark («<nombre> <pid>») in $MARCAS and then passes,
    fails or is skipped. The function does not carry the piece in its name, so that an error that repeats the test's
    name does not seem to name the piece, unless one is asked for with «funcion». otra(texto) leaves only the function,
    to add it to another file."""
    ending = {"pasa": "    assert True\n", "falla": "    assert False, 'falla a propósito'\n",
             "saltada": "    import pytest\n    pytest.skip('saltada a propósito')\n"}[resultado]
    return ("import os\n\n\ndef " + (funcion or "test_caso_" + str(next(_counter))) + "():\n"
            f"    with open(os.environ['MARCAS'], 'a', encoding='utf-8') as f:\n"
            f"        f.write('{nombre} ' + str(os.getpid()) + '\\n')\n" + ending)


def marcas():
    """A new marks file: (variables for comprobar(), function that reads [(nombre, pid)])."""
    f = _tmp("marcas")
    f.write_text("", encoding="utf-8")

    def read():
        return [tuple(l.split()) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    return {"MARCAS": str(f)}, read


def otra(texto):
    """A seeded test's function, without its «import os», to put it in a file that already has another."""
    return texto.split("\n\n\n", 1)[1]


def errores(salida):
    """The workflow's error lines: «::error::…» or «::error title=…::…»."""
    return [l for l in salida.splitlines() if re.search(r"::error( [^:]*)?::", l)]


def nombra(lineas, pieza):
    return any(re.search(r"(?<![A-Za-z0-9])" + re.escape(pieza) + r"(?![0-9])", l) for l in lineas)


def verde(rc, salida, que="el check"):
    """The problems of a case that must stay green: exit 0 and no error."""
    problemas = []
    if rc != 0:
        problemas.append(f"{que} no quedó en verde (salió con {rc})")
    if errores(salida):
        problemas.append(f"{que} dio un error: {errores(salida)[0][:160]}")
    return problemas


def plantilla_activas():
    env_wf, _ = plantilla()
    return env_wf.get("ACEPTACION", "tests/aceptacion").rstrip("/"), env_wf.get("ACTIVAS", ".github/piezas-activas.txt")


# ---------- reporting ----------
class Informe:
    def __init__(self, pieza):
        self.pieza, self.fallos, self.total = pieza, 0, 0

    def escenario(self, titulo, problemas, salida=""):
        """problemas: list of what is not met (empty if the scenario is met)."""
        self.total += 1
        if problemas:
            self.fallos += 1
            print(f"  FALLA {self.pieza} · {titulo}")
            for p in problemas:
                print(f"        porque {p}")
            if salida:
                last = [l for l in salida.splitlines() if l.strip()][-6:]
                print("        lo último que dijo el workflow:")
                for l in last:
                    print("          | " + l[:200])
        else:
            print(f"  bien  {self.pieza} · {titulo}")


def principal(pieza, cuerpo):
    """Runs cuerpo(informe) and exits with 0, 1 or 2. The last line is «RESULTADO: pasa» or «RESULTADO: falla»: run.py
    only counts an exit 0 or 1 that carries it, so that a test that does not start does not pass for one that fails."""
    rep = Informe(pieza)
    try:
        cuerpo(rep)
    except Montaje as e:
        print(f"  ERROR {pieza}: la prueba no se pudo montar: {e}")
        sys.exit(2)
    except Exception:
        print(f"  ERROR {pieza}: la prueba se rompió (es un error de la prueba, no de la pieza):")
        traceback.print_exc(file=sys.stdout)
        sys.exit(2)
    if not rep.total:
        print(f"  ERROR {pieza}: la prueba no comprobó ningún escenario")
        sys.exit(2)
    print("RESULTADO: " + ("falla" if rep.fallos else "pasa"), flush=True)
    sys.exit(1 if rep.fallos else 0)
