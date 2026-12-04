#!/usr/bin/env python3
"""P07 · The audit, on request (until 2.0.0, «Monthly audit with evidence») (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-27, in the plan).

- A failing rule is proposed with its evidence. Given a branch rule without the acceptance check required, When the
  audit runs, Then R2 is proposed as «no cumple» with its evidence, and nothing is written without the yes.
- No access is said, not guessed. Given no access to the repository's rules, When the audit runs, Then R1 and R2
  are «sin comprobar» with the reason.
- A merged pull request without a piece fails R6. Given a pull request merged since the last audit whose title names no
  piece and is not «Escenarios · », «Kit · », a revert or a bot's, When the audit runs, Then R6 is proposed as
  «no cumple», with that pull request's number as evidence.
- With the yes, one change; what the API cannot see stays. Given an audit that proposes R1 «cumple» and R2 «no cumple»,
  and the yes of whoever accepts, When the audit is written, Then `configuracion.md` changes in one write with both
  states and today's date, and PL3 to PL7, R4, R5 and R7 keep their state and are listed for whoever administers.

By the brief's contract (field 3): «the audit runs» is collect_github.py --auditoria with this file's fake `gh` and,
on its output, audit.py against the sample root with a configuracion.md from the
template; «with the yes» is audit.py --escribir. The test checks the JSON of audit.py --json (#2026-11-27-15), its
exit code and configuracion.md; the proposal's text, the verification. How each scenario is read is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P07_audit.py (0 passes, 1 fails, 2 not set up).
"""
# What it shared with P06 (the root, the fake `gh` and how the scripts are run) lives here since 2.0.0, which retires
# P06 with the old follow-up (P52).
import atexit, copy, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import flow  # noqa: E402  (Informe, principal and Montaje)
from P05_readers import MUESTRA, PROYECTO_MD, PLAN, SEGUIMIENTO, REPO  # noqa: E402  (the sample root: one single copy)

SCRIPTS = REPO / "plugins" / "decisionbits-local" / "skills" / "development"
COLLECT, AUDIT = SCRIPTS / "collect_github.py", SCRIPTS / "audit.py"
READER = REPO / "plugins" / "decisionbits-local" / "lib"   # context_core.dev_view.read_follow_up: what the board reads
REPOSITORY, PROJECT = "muestra/portal", "ventas/portal"
SINCE = "2026-11-16"
CONFIG = "ventas/portal/entregables/configuracion.md"
STATES = ("pendiente", "en curso", "unida", "revertida", "entregada")
MERGE_STEP = "Paso a Prod: unir el pull request de versión es el paso a Prod"

# The sample's older entry moves from 2026-11-20 to the 16th: so «2026-11-20» only shows in scenario 4's «Aprobó:».
# And the organization declares its zone in guia.md, «Zona horaria: UTC», so that the scripts' today (the one of the
# organization's zone) is the one the test compares, UTC, in CI and on any computer
GUIDE = "guia.md"
BASE = [(SEGUIMIENTO, "## 2026-11-20\n", f"## {SINCE}\n"),
        (GUIDE, "Una organización de muestra para las pruebas.\n", "Una organización de muestra para las pruebas.\n\n"
                                                                   "Zona horaria: UTC\n")]
CONFIGURATION = """---
estado: vigente
actualizado: 2026-10-28
aportacion: "La configuración de plataforma y repositorios del portal."
basado_en: []
---

# Configuración de plataforma y repositorios

## Plataforma

| # | Qué se cumple | Cómo se comprueba | Estado |
|---|---|---|---|
| PL1 | GitHub es de la empresa, pide verificación en dos pasos y su plan permite reglas en repositorios privados | En GitHub, la organización → Settings → Authentication security y Billing | |
| PL2 | Dos personas pueden administrar GitHub | En GitHub, la organización → People → filtro Owners | |
| PL3 | El dominio y la nube están a nombre de la empresa | El titular en el registrador y en la facturación de la nube | cumple · 2026-10-28 |
| PL4 | Hay un entorno de Release separado de Prod | Los entornos de la nube | no aplica |
| PL5 | Los secretos viven en un gestor de secretos, nunca en el código | El gestor tiene las claves | cumple · 2026-10-28 |
| PL6 | La base de datos se respalda sola y la restauración se ha probado | Los respaldos de la nube | excepción |
| PL7 | Si Prod se cae, avisa a una persona | El servicio de monitoreo y a quién avisa | no cumple · 2026-10-28 |

PL4: la verificación corre sobre una vista previa. PL6: decidió Ana Pérez, 2026-10-28.

## Repositorios

| # | Qué se cumple | Cómo se comprueba | muestra/portal |
|---|---|---|---|
| R1 | Nada llega a la rama principal sin pull request, se une con squash y nadie se salta la regla | La regla de la rama principal | no cumple · 2026-10-28 |
| R2 | Las pruebas pasan antes de unir, también las de aceptación de las piezas activas | La regla de la rama principal | cumple · 2026-10-28 |
| R3 | Ningún secreto entra en el código | El control de secretos es obligatorio | cumple · 2026-10-28 |
| R4 | La base de datos cambia solo con migraciones nuevas | Quien revisa el pull request | no aplica |
| R5 | A Prod solo despliega quien administra | Quién tiene permiso de desplegar en Prod | cumple · 2026-10-28 |
| R6 | Cada pull request empieza por el identificador de su pieza | El apartado «fuera del plan» del último seguimiento | cumple · 2026-10-28 |
| R7 | El `CLAUDE.md` existe y tiene las reglas de la plantilla del kit | El archivo | cumple · 2026-10-28 |

## Verificación

| | |
|---|---|
| Dónde corre | Una vista previa |
"""
WITH_CONFIG = [(PROYECTO_MD, "Configuración de plataforma: por crear\nConfiguración de repositorios: por crear",
               f"Configuración de plataforma: {CONFIG}\nConfiguración de repositorios: {CONFIG}")]


def today():
    """Today's date in the sample organization's zone («Zona horaria: UTC» in its guia.md)."""
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


# ---------- the sample root ----------
def make_root(changes=(), files=None):
    """P05's sample root in a temporary folder, with the older entry on the 16th, the scenario's changes
    ((path, text that is there exactly once, new text)) and extra files ({path: text})."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-f3-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = tmp / "raiz"
    all_files = dict(MUESTRA)
    all_files.update(files or {})
    for path, text in all_files.items():
        (r / path).parent.mkdir(parents=True, exist_ok=True)
        (r / path).write_text(text, encoding="utf-8")
    for path, old, new in list(BASE) + list(changes):
        p = r / path
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old[:60]}» exactly once")
        p.write_text(text.replace(old, new), encoding="utf-8")
    return r


# ---------- what the fake gh answers ----------
def pr(n, title, merged="2026-11-18T10:00:00Z", files=("src/catalogo.py",), author="ana", body="", sha=None):
    """A pull request to main, opened the same day it was merged; merged=None is closed without merging."""
    return {"number": n, "title": title, "state": "closed", "merged_at": merged, "body": body, "user": author,
            "merge_commit_sha": sha or (f"{n:040x}" if merged else None),
            "created_at": f"{merged[:10]}T08:00:00Z" if merged else "2026-11-17T09:00:00Z",
            "updated_at": merged or "2026-11-17T09:30:00Z", "closed_at": merged or "2026-11-17T09:30:00Z",
            "base": "main", "files": list(files)}


GOOD_RULES = [   # main's rule in a repository in order: pull request, squash only, no exceptions, required checks
    {"type": "deletion", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORY},
    {"type": "non_fast_forward", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORY},
    {"type": "pull_request", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORY,
     "parameters": {"allowed_merge_methods": ["squash"], "required_approving_review_count": 0,
                    "dismiss_stale_reviews_on_push": False, "require_code_owner_review": False,
                    "require_last_push_approval": False, "required_review_thread_resolution": False}},
    {"type": "required_status_checks", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORY,
     "parameters": {"strict_required_status_checks_policy": False, "do_not_enforce_on_create": False,
                    "required_status_checks": [{"context": "pruebas"}, {"context": "secretos"},
                                               {"context": "pruebas de aceptación"}]}},
]


def github(prs=(), **more):
    """What the fake gh knows of the sample's repository. more: releases, contiene ({tag: [sha]}), acceso,
    pulls_sin_fin, reglas (None: the API says 403 to the rule, the rulesets and the protection), org (None: 404).
    The rule is served the same with and without --auditoria: collect_github.py always reads it."""
    d = {"repo": REPOSITORY, "acceso": True, "rama": "main", "ultimo_commit": "c0ffee" * 6 + "abcd",
         "repo_ajustes": {"allow_squash_merge": True, "allow_merge_commit": False, "allow_rebase_merge": False},
         "pulls": [copy.deepcopy(p) for p in prs], "pulls_sin_fin": False, "releases": [], "contiene": {},
         "reglas": copy.deepcopy(GOOD_RULES), "bypass": [],
         "org": {"login": "muestra", "two_factor_requirement_enabled": True, "plan": {"name": "team"}},
         "admins": ["ana", "luis"]}
    d.update(copy.deepcopy(more))
    return d


FAKE_GH = r'''
"""Fake gh of P06's and P07's acceptance tests: only «gh auth status» and read-only «gh api <REST path>», with
-X GET, -f/-F, -H, --hostname and --cache; no --jq, no --paginate, no GraphQL. It answers from datos.json, next to it, and
logs each call in llamadas.txt. A path it does not know gives 404, like GitHub. The main branch's rule is served
only through rulesets (rules/branches/<branch>, rulesets and rulesets/<id>), whether the audit is asked or not; the classic
protection (branches/<branch>/protection) gives 404 «Branch not protected», as in a repository that only uses rulesets;
without «reglas», 403 to all three. Each list carries the fields GitHub gives: the pulls one, without «merged» or «merged_by»
(they go in pulls/<n>); the search, without loose «merged_at» or «merge_commit_sha» («merged_at» goes inside «pull_request»),
and it filters by the qualifiers merged:, updated:, created:, closed:, is:, state: and base:. commits?sha= gives the list of
that branch or tag: a tag's, its commit and the ones it contains («contiene» in the data), its history (404 if it does not know it). compare/ accepts both orders, and a tag with its own commit gives «identical»."""
import json, pathlib, re, sys, urllib.parse
HERE = pathlib.Path(__file__).resolve().parent
D = json.loads((HERE / "datos.json").read_text(encoding="utf-8"))
args = sys.argv[1:]
with open(HERE / "llamadas.txt", "a", encoding="utf-8") as f:
    f.write(json.dumps(args, ensure_ascii=False) + "\n")

def reply(code, body, http=None, message=None):
    sys.stdout.write(json.dumps(body, ensure_ascii=False) + "\n")
    if http:
        sys.stderr.write(f"gh: {message} (HTTP {http})\n")
    sys.exit(code)

def error(http, message):
    reply(1, {"message": message, "documentation_url": "https://docs.github.com/rest", "status": str(http)}, http, message)

if args[:2] == ["auth", "status"]:
    sys.stderr.write("github.com\n  Logged in to github.com account muestra (GH_TOKEN)\n"); sys.exit(0)
if not args or args[0] != "api":
    sys.stderr.write("the fake gh only answers «gh api» with REST paths\n"); sys.exit(1)
method, fields, path, i = None, {}, None, 1
while i < len(args):
    a = args[i]
    if a in ("-X", "--method"):
        method, i = args[i + 1].upper(), i + 2
    elif a in ("-f", "-F", "--raw-field", "--field"):
        k, _, v = args[i + 1].partition("="); fields[k] = v; i += 2
    elif a in ("-H", "--header", "--hostname", "--cache"):
        i += 2
    elif a.startswith("-"):
        sys.stderr.write(f"the fake gh does not accept {a}: read the JSON as it is and ask for each page with page=\n"); sys.exit(1)
    else:
        path, i = a, i + 1
if path is None or path == "graphql":
    sys.stderr.write("the fake gh only answers REST paths\n"); sys.exit(1)
method = method or ("POST" if fields else "GET")
if method != "GET":
    error(403, "the fake gh only reads (" + method + ")")
path, _, qs = path.lstrip("/").partition("?")
q = {k: v[-1] for k, v in urllib.parse.parse_qs(qs).items()}
q.update(fields)
pp, page = min(int(q.get("per_page", 30)), 100), int(q.get("page", 1))

def paged(lst):
    return lst[(page - 1) * pp: page * pp]

def endless(n0):
    return [{"number": n0 - ((page - 1) * pp + k), "title": f"Cambio de prueba {n0 - ((page - 1) * pp + k)}",
             "state": "closed", "merged_at": None, "merge_commit_sha": None, "body": "", "user": "luis",
             "created_at": "2026-11-27T09:00:00Z", "updated_at": "2026-11-27T10:00:00Z",
             "closed_at": "2026-11-27T10:00:00Z", "base": "main"} for k in range(pp)]

def full(p):
    """The pull request as GET pulls/<n> gives it."""
    o = {k: v for k, v in p.items() if k != "files"}
    o["user"] = {"login": p["user"], "type": "Bot" if p["user"].endswith("[bot]") else "User"}
    o["base"] = {"ref": p["base"]}
    o["merged"] = bool(p["merged_at"])
    o["merged_by"] = {"login": "ana"} if p["merged_at"] else None
    o["html_url"] = f"https://github.com/{D['repo']}/pull/{p['number']}"
    return o

def from_list(p):
    """The pull request as the pulls list gives it: without «merged» or «merged_by»."""
    o = full(p)
    del o["merged"], o["merged_by"]
    return o

def from_search(p):
    """The pull request as search/issues gives it: an issue, with «merged_at» inside «pull_request»."""
    o = {k: v for k, v in from_list(p).items() if k not in ("merged_at", "merge_commit_sha", "base")}
    o["pull_request"] = {"merged_at": p["merged_at"], "html_url": o["html_url"],
                         "url": f"https://api.github.com/repos/{D['repo']}/pulls/{p['number']}"}
    return o

def matches(p, qualifier):
    """Whether the pull request meets a search qualifier (one it does not know lets it through)."""
    k, _, v = qualifier.partition(":")
    k, v = k.lower(), v.strip('"')
    if k == "is":
        return {"merged": bool(p["merged_at"]), "unmerged": not p["merged_at"], "closed": p["state"] == "closed",
                "open": p["state"] == "open"}.get(v.lower(), True)
    if k == "state":
        return p["state"] == v.lower()
    if k == "base":
        return p["base"] == v
    field = {"merged": "merged_at", "updated": "updated_at", "created": "created_at", "closed": "closed_at"}.get(k)
    if field is None:
        return True
    f = p.get(field)
    if not f:
        return False
    def a(x):   # the pull request's date, cut to the qualifier's precision
        return f if "T" in x else f[:10]
    if ".." in v:
        start, end = v.split("..", 1)
        return (start == "*" or a(start) >= start) and (end == "*" or a(end) <= end)
    for op in (">=", "<=", ">", "<"):
        if v.startswith(op):
            x = v[len(op):]
            return {">=": a(x) >= x, "<=": a(x) <= x, ">": a(x) > x, "<": a(x) < x}[op]
    return a(v) == v

if path == "search/issues":
    if D["pulls_sin_fin"]:
        if page * pp > 1000:
            error(422, "Cannot access beyond the first 1000 results")
        reply(0, {"total_count": 5000, "incomplete_results": False, "items": [from_search(p) for p in endless(200000)]})
    if not D["acceso"]:
        error(422, "Validation Failed")
    parts = q.get("q", "").split()
    words = [w for w in parts if ":" not in w and w != "OR"]
    qualifiers = [w for w in parts if ":" in w]
    found = [p for p in D["pulls"] if (not words or any(w.lower() in p["title"].lower() for w in words))
           and all(matches(p, c) for c in qualifiers)]
    found.sort(key=lambda p: p["updated_at" if q.get("sort") == "updated" else "created_at"],
             reverse=q.get("order", "desc") == "desc")
    reply(0, {"total_count": len(found), "incomplete_results": False, "items": paged([from_search(p) for p in found])})
m = re.match(r"orgs/([^/]+)(/members)?$", path)
if m:
    if D["org"] is None or m.group(1) != D["repo"].split("/")[0]:
        error(404, "Not Found")
    if m.group(2):
        who = D["admins"] if q.get("role") == "admin" else D["admins"] + ["eva"]
        reply(0, paged([{"login": u, "type": "User"} for u in who]))
    reply(0, D["org"])
if re.match(r"users/[^/]+$", path):
    reply(0, {"login": path.split("/")[1], "type": "Organization" if D["org"] else "User"})
m = re.match(r"repos/([^/]+/[^/]+)(?:/(.*))?$", path)
if not m or m.group(1) != D["repo"]:
    error(404, "Not Found")
if not D["acceso"]:
    error(404, "Not Found")
rest, branch, sha = m.group(2) or "", D["rama"], D["ultimo_commit"]
tags = {r["tag_name"]: r.get("sha", "e" * 40) for r in D["releases"]}
if rest == "":
    o = {"full_name": D["repo"], "name": D["repo"].split("/")[1], "default_branch": branch, "private": True,
         "owner": {"login": D["repo"].split("/")[0], "type": "Organization" if D["org"] else "User"}}
    o.update(D["repo_ajustes"]); reply(0, o)
c = {"sha": sha, "commit": {"message": "Último commit", "committer": {"date": "2026-11-27T12:00:00Z"}}}
if rest == "commits":   # commits?sha=<branch, tag or sha>: the list from there
    start_from = q.get("sha", branch)
    if start_from in (branch, sha):
        reply(0, paged([c]))
    if start_from in tags or start_from in tags.values():
        s = tags.get(start_from, start_from)
        t = next(t for t, x in tags.items() if x == s)
        history = [{"sha": s, "commit": {"message": "Release", "committer": {"date": "2026-11-25T12:00:00Z"}}}]
        history += [{"sha": x, "commit": {"message": "Unido", "committer": {"date": "2026-11-25T11:00:00Z"}}}
                      for x in D["contiene"].get(t, []) if x != s]
        reply(0, paged(history))
    error(404, f"No commit found for SHA: {start_from}")
if rest in (f"branches/{branch}", f"commits/{branch}"):
    reply(0, c if rest.startswith("commits") else {"name": branch, "commit": c, "protected": True})
if rest.startswith("commits/") and rest[8:] in tags:
    reply(0, {"sha": tags[rest[8:]]})
if rest in (f"git/ref/heads/{branch}", f"git/refs/heads/{branch}"):
    reply(0, {"ref": f"refs/heads/{branch}", "object": {"sha": sha, "type": "commit"}})
m = re.match(r"git/refs?/tags/(.+)$", rest)
if m and m.group(1) in tags:
    reply(0, {"ref": f"refs/tags/{m.group(1)}", "object": {"sha": tags[m.group(1)], "type": "commit"}})
if rest == "tags":
    reply(0, paged([{"name": t, "commit": {"sha": s}} for t, s in tags.items()]))
if rest.startswith("rules/") or rest.startswith("rulesets") or rest.endswith("/protection"):
    if D["reglas"] is None:
        error(403, "Resource not accessible by integration")
    if rest == f"rules/branches/{branch}":
        reply(0, D["reglas"])
    if rest == "rulesets":
        reply(0, [{"id": 7, "name": "main", "target": "branch", "enforcement": "active", "source": D["repo"]}])
    if rest == "rulesets/7":
        reply(0, {"id": 7, "name": "main", "target": "branch", "enforcement": "active", "bypass_actors": D["bypass"],
                 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                 "rules": [{k: v for k, v in r.items() if not k.startswith("ruleset")} for r in D["reglas"]]})
    error(404, "Branch not protected" if rest.endswith("/protection") else "Not Found")
if rest == "pulls":
    if D["pulls_sin_fin"]:
        reply(0, [from_list(p) for p in endless(100000)])
    found = [p for p in D["pulls"] if q.get("state", "open") in ("all", p["state"]) and q.get("base", p["base"]) == p["base"]]
    found.sort(key=lambda p: p["updated_at" if q.get("sort") in ("updated", "long-running") else "created_at"],
             reverse=q.get("direction", "desc") == "desc")
    reply(0, paged([from_list(p) for p in found]))
m = re.match(r"pulls/(\d+)(/files|/reviews|/commits)?$", rest)
if m:
    p = next((p for p in D["pulls"] if p["number"] == int(m.group(1))), None)
    if p is None:
        error(404, "Not Found")
    if m.group(2) == "/files":
        reply(0, paged([{"filename": f, "status": "modified", "additions": 1, "deletions": 0, "changes": 1} for f in p["files"]]))
    if m.group(2):
        reply(0, [])
    reply(0, full(p))
if rest in ("releases", "releases/latest") or rest.startswith("releases/tags/"):
    rel = [dict({k: v for k, v in r.items() if k != "sha"}, draft=r.get("draft", False), prerelease=False)
           for r in D["releases"]]
    if rest == "releases":
        reply(0, paged(rel))
    t = rest[len("releases/tags/"):] if rest.startswith("releases/tags/") else None
    r = next((r for r in rel if not r["draft"] and (t is None or r["tag_name"] == t)), None)
    reply(0, r) if r else error(404, "Not Found")
m = re.match(r"compare/(.+?)\.\.\.(.+)$", rest)
by_sha = {s: t for t, s in tags.items()}
if m:   # compare/<tag>...<sha> and compare/<sha>...<tag> (the tag also by its sha)
    x, y = m.groups()
    ex, ey = (t if t in tags else by_sha.get(t) for t in (x, y))
    sx, sy = (tags.get(t, t) for t in (x, y))
    if (ex or ey) and sx == sy:   # a tag and its own commit
        reply(0, {"status": "identical", "ahead_by": 0, "behind_by": 0})
    for tag, other, relation in ((ex, sy, "behind"), (ey, sx, "ahead")):
        if tag and not (ex and ey):
            if other in D["contiene"].get(tag, []):
                reply(0, {"status": relation, "ahead_by": int(relation == "ahead"), "behind_by": int(relation == "behind")})
            reply(0, {"status": "diverged", "ahead_by": 1, "behind_by": 1})
error(404, "Not Found")
'''


def run(args, timeout=120, gh=None):
    """Runs a script of the piece with Python 3 -I from the repository root, with the fake gh first in the PATH and
    the network closed by a proxy that does not exist. Returns (code, stdout, stderr, calls to gh)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GH_") and not k.startswith("GITHUB_")
           and k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    calls = None
    if gh is not None:
        b = pathlib.Path(tempfile.mkdtemp(prefix="gh-falso-"))
        atexit.register(shutil.rmtree, b, True)
        (b / "datos.json").write_text(json.dumps(gh, ensure_ascii=False), encoding="utf-8")
        (b / "gh").write_text(f"#!{sys.executable} -I\n{FAKE_GH}", encoding="utf-8")
        (b / "gh").chmod(0o755)
        env["PATH"] = f"{b}{os.pathsep}{env.get('PATH', '')}"
        calls = b / "llamadas.txt"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[k] = "http://127.0.0.1:9"
    try:
        r = subprocess.run([sys.executable, "-I"] + [str(a) for a in args], cwd=str(REPO), env=env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=timeout)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        rc, out, err = None, "", f"took over {timeout} seconds"
    seen = []
    if calls is not None and calls.is_file():
        seen = [" ".join(json.loads(l)) for l in calls.read_text(encoding="utf-8").splitlines() if l.strip()]
    return rc, out, err, seen


def last_lines(text, n=4):
    return " | ".join([l.strip()[:160] for l in (text or "").splitlines() if l.strip()][-n:])


def collect(problems, gh, audit_mode=False, since=SINCE):
    """collect_github.py with the fake gh: the JSON it writes to stdout (and the path where the test saved it), or (None, None)."""
    if not COLLECT.is_file():
        problems.append(f"collect_github.py is not at {COLLECT.relative_to(REPO)}")
        return None, None
    rc, out, err, gh_saw = run([COLLECT, REPOSITORY, "--desde", since] + (["--auditoria"] if audit_mode else []), gh=gh)
    try:
        data = json.loads(out)
    except ValueError:
        problems.append(f"collect_github.py exited with {rc} without a JSON on stdout: {last_lines(err or out)}"
                         f"; it asked gh: {last_lines(chr(10).join(gh_saw), 3) or 'nothing'}")
        return None, None
    if not isinstance(data, dict):
        problems.append("collect_github.py's JSON is not an object")
        return None, None
    p = pathlib.Path(tempfile.mkdtemp(prefix="datos-")) / "github.json"
    atexit.register(shutil.rmtree, p.parent, True)
    p.write_text(out, encoding="utf-8")
    return data, p


def json_of(problems, script, rc, out, err, shape):
    """The JSON object a script printed with --json, with the keys of its contract and their types; None if there is none."""
    try:
        j = json.loads(out)
    except ValueError:
        problems.append(f"{script} --json exited with {rc} without a JSON on stdout: {last_lines(err or out)}")
        return None
    if not isinstance(j, dict):
        problems.append(f"the JSON of {script} --json is not an object: {out.strip()[:120]}")
        return None
    for k, types in shape.items():
        if k not in j:
            problems.append(f"the JSON of {script} --json does not carry «{k}»")
        elif not isinstance(j[k], types):
            problems.append(f"«{k}» of the JSON of {script} --json is {json.dumps(j[k], ensure_ascii=False)[:120]}, "
                             f"not {' or '.join('null' if t is type(None) else t.__name__ for t in types)}")
    return j


def same_file(problems, r, path, before, why):
    now = (r / path).read_text(encoding="utf-8") if (r / path).is_file() else None
    if now != before:
        problems.append(f"{path} changed, and {why}")


LAST_AUDIT = "2026-10-28"
ROWS = ("PL1", "PL2", "PL3", "PL4", "PL5", "PL6", "PL7", "R1", "R2", "R3", "R4", "R5", "R6", "R7")
API_CANNOT_SEE = ("PL3", "PL4", "PL5", "PL6", "PL7", "R4", "R5", "R7")


def without_acceptance():
    """main's rule well set, except the «pruebas de aceptación» check, which is not required."""
    rules = copy.deepcopy(GOOD_RULES)
    for r in rules:
        if r["type"] == "required_status_checks":
            r["parameters"]["required_status_checks"] = [{"context": "pruebas"}, {"context": "secretos"}]
    return rules


PRS_IN_ORDER = [pr(52, "P01 · Lista de productos", "2026-11-03T10:00:00Z"),
                pr(53, "Escenarios · P02", "2026-11-04T10:00:00Z", ["tests/acceptance/P02_precios.py"]),
                pr(54, "Kit · El control", "2026-11-06T10:00:00Z", [".github/workflows/pruebas-aceptacion.yml"]),
                pr(55, 'Revert "P01 · Lista de productos"', "2026-11-07T10:00:00Z"),
                pr(56, "Bump requests from 2.31 to 2.32", "2026-11-08T10:00:00Z", ["requirements.txt"],
                   author="dependabot[bot]")]


# The shape of audit.py's --json (the contract, field 3: #2026-11-27-15)
SHAPE = {"filas": (dict,), "sin_api": (list,), "escrita": (bool,)}


def audit(problems, gh, write=False):
    """collect_github.py --auditoria and audit.py --json on a root with configuracion.md. Returns (root, code,
    JSON); the JSON is None if there is none."""
    r = make_root(WITH_CONFIG, {CONFIG: CONFIGURATION})
    data, path = collect(problems, gh, audit_mode=True, since=LAST_AUDIT)
    if data is None:
        return r, None, None
    if not AUDIT.is_file():
        problems.append(f"audit.py is not at {AUDIT.relative_to(REPO)}")
        return r, None, None
    rc, out, err, _ = run([AUDIT, r, PROJECT, "--datos", path, "--json"] + (["--escribir"] if write else []))
    j = json_of(problems, "audit.py", rc, out, err, SHAPE)
    rows = j.get("filas") if j is not None and isinstance(j.get("filas"), dict) else {}
    unchecked = [f for f, v in rows.items() if isinstance(v, dict) and v.get("estado") == "sin comprobar"]
    # Exits with 0, or with 3 if some row stays «sin comprobar»; with one like that, 0 is also valid
    if rc not in (0, 3) or (rc == 3 and j is not None and not unchecked):
        problems.append(f"audit.py --json{' --escribir' if write else ''} exited with {rc}, not 0 (nor 3 with "
                         f"some row «sin comprobar»): {last_lines(err or out)}")
    if j is not None and j.get("escrita") is not write:
        problems.append(f"audit.py's JSON says escrita={json.dumps(j.get('escrita'))}"
                         f"{' with' if write else ' without'} --escribir")
    return r, rc, j


def row(problems, j, name, state, evidence=()):
    """The JSON's row has that state and its evidence names each item of evidence. Returns its evidence ("" if not)."""
    if j is None:
        return ""
    f = (j.get("filas") or {}).get(name) if isinstance(j.get("filas"), dict) else None
    if not isinstance(f, dict):
        problems.append(f"«filas» of audit.py's JSON does not carry {name}")
        return ""
    if f.get("estado") != state:
        problems.append(f"{name} is proposed as {json.dumps(f.get('estado'), ensure_ascii=False)}, not as «{state}»")
    ev = f.get("evidencia") if isinstance(f.get("evidencia"), str) else json.dumps(f.get("evidencia"), ensure_ascii=False)
    if not (ev or "").strip() or ev == "null":
        problems.append(f"{name} carries no evidence")
        return ""
    for e in evidence:
        if e.lower() not in ev.lower():
            problems.append(f"the evidence of {name} does not name «{e}»: {ev[:200]!r}")
    return ev


def cells(text):
    """{row: state} of configuracion.md's two tables (the last cell of each PL*/R* row)."""
    out = {}
    for l in text.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if c and c[0] in ROWS:
            out[c[0]] = c[-1]
    return out




def scenarios(rep):
    # 1 · A failing rule is proposed with its evidence, and without the yes nothing is written
    problems = []
    r, rc, j = audit(problems, github(PRS_IN_ORDER, reglas=without_acceptance()))
    if rc is not None:
        row(problems, j, "R2", "no cumple", ["pruebas de aceptación"])
        same_file(problems, r, CONFIG, CONFIGURATION, "without --escribir (without the yes) nothing is written")
    rep.escenario("A failing rule is proposed with its evidence", problems)

    # 2 · No access to the rules is said, not guessed
    problems = []
    r, rc, j = audit(problems, github(PRS_IN_ORDER, reglas=None))
    if rc is not None:
        for name in ("R1", "R2"):
            ev = row(problems, j, name, "sin comprobar")
            if ev and not re.search(r"403|acceso|permiso|accessible", ev, re.I):
                problems.append(f"the evidence of {name} does not give the reason (HTTP 403, no access to the rules): {ev[:200]!r}")
        same_file(problems, r, CONFIG, CONFIGURATION, "without --escribir (without the yes) nothing is written")
    rep.escenario("No access is said, not guessed", problems)

    # 3 · A merged pull request without a piece fails R6, with its number
    problems = []
    r, rc, j = audit(problems, github(PRS_IN_ORDER + [pr(51, "Arregla la portada", "2026-11-05T10:00:00Z",
                                                            ["src/portada.py"], author="luis"),
                                                         pr(50, "Ajusta el pie de página", "2026-10-20T10:00:00Z",
                                                            ["src/pie.py"], author="luis")]))
    if rc is not None:
        ev = row(problems, j, "R6", "no cumple")
        if ev and not re.search(r"(?<![0-9])51(?![0-9])", ev):
            problems.append(f"R6's evidence does not give #51's number: {ev[:200]!r}")
        for n in (52, 53, 54, 55, 56):   # Added: piece, scenarios, kit, revert and bot ones are not evidence
            if re.search(rf"(?<![0-9]){n}(?![0-9])", ev):
                problems.append(f"R6 gives as evidence #{n}, which is in order")
        if re.search(r"(?<![0-9])50(?![0-9])", ev):   # Added: the one merged before the last audit does not count
            problems.append(f"R6 gives as evidence #50, merged on 2026-10-20, before the last audit ({LAST_AUDIT})")
    rep.escenario("A merged pull request without a piece fails R6", problems)

    # 4 · With the yes, one single change; what the API cannot see stays and is listed
    problems = []
    before = today()
    r, rc, j = audit(problems, github(PRS_IN_ORDER, reglas=without_acceptance()), write=True)
    if rc is not None:
        row(problems, j, "R1", "cumple")
        row(problems, j, "R2", "no cumple")
        dates = {before, today()}
        text = (r / CONFIG).read_text(encoding="utf-8")
        seen, were = cells(text), cells(CONFIGURATION)
        for name, state in (("R1", "cumple"), ("R2", "no cumple")):
            if seen.get(name) not in {f"{state} · {f}" for f in dates}:
                problems.append(f"in configuracion.md, {name} says «{seen.get(name)}», not «{state} · {today()}»")
        no_api = set(x for x in (j or {}).get("sin_api") or [] if isinstance(x, str))
        for name in API_CANNOT_SEE:
            if seen.get(name) != were[name]:
                problems.append(f"in configuracion.md, {name} went from «{were[name]}» to «{seen.get(name)}»: the API does not see it")
            if j is not None and name not in no_api:
                problems.append(f"«sin_api» of the JSON does not list {name} for whoever administers: {json.dumps(j.get('sin_api'))}")
        def outside(t):   # everything but the rows the audit proposes and the «actualizado:» line
            return [l for l in t.splitlines() if not l.startswith("actualizado:")
                    and not re.match(r"\|\s*(R1|R2|R3|R6|PL1|PL2)\s*\|", l)]
        if outside(text) != outside(CONFIGURATION):
            problems.append("configuracion.md changed outside the rows the audit proposes")
    rep.escenario("With the yes, one change; what the API cannot see stays", problems)


if __name__ == "__main__":
    flow.principal("P07", scenarios)
