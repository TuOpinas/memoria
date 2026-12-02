#!/usr/bin/env python3
"""P07 · The audit, on request (until 2.0.0, «Monthly audit with evidence») (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-27, en el plan).

- A failing rule is proposed with its evidence. Dado a branch rule without the acceptance check required, Cuando the
  audit runs, Entonces R2 is proposed as «no cumple» with its evidence, and nothing is written without the yes.
- No access is said, not guessed. Dado no access to the repository's rules, Cuando the audit runs, Entonces R1 and R2
  are «sin comprobar» with the reason.
- A merged pull request without a piece fails R6. Dado a pull request merged since the last audit whose title names no
  piece and is not «Escenarios · », «Kit · », a revert or a bot's, Cuando the audit runs, Entonces R6 is proposed as
  «no cumple», with that pull request's number as evidence.
- With the yes, one change; what the API cannot see stays. Dado an audit that proposes R1 «cumple» and R2 «no cumple»,
  and the yes of whoever accepts, Cuando the audit is written, Entonces `configuracion.md` changes in one write with both
  states and today's date, and PL3 to PL7, R4, R5 and R7 keep their state and are listed for whoever administers.

Por el contrato del encargo (campo 3): «la auditoría corre» es recoger_github.py --auditoria con el `gh` falso de este
archivo y, sobre su salida, auditoria.py contra la raíz de muestra con un configuracion.md de la
plantilla; «con el sí» es auditoria.py --escribir. La prueba mira el JSON de auditoria.py --json (#2026-11-27-15), su
código de salida y configuracion.md; el texto de la propuesta, la verificación. Cómo se lee cada escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P07_auditoria.py (0 pasa, 1 falla, 2 no se montó).
"""
# Lo que compartía con P06 (la raíz, el `gh` falso y cómo se corren los scripts) vive aquí desde la 2.0.0, que retira
# P06 con el seguimiento de antes (P52).
import atexit, copy, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flujo  # noqa: E402  (Informe, principal y Montaje)
from P05_lectores import MUESTRA, PROYECTO_MD, PLAN, SEGUIMIENTO, REPO  # noqa: E402  (la raíz de muestra: una sola copia)

SCRIPTS = REPO / "plugins" / "memoria" / "skills" / "development"
RECOGER, AUDITAR = SCRIPTS / "recoger_github.py", SCRIPTS / "auditoria.py"
LECTOR = REPO / "plugins" / "memoria" / "lib"   # context_core.dev_view.read_follow_up: lo que lee el tablero
REPOSITORIO, PROYECTO = "muestra/portal", "ventas/portal"
DESDE = "2026-11-16"
CONFIG = "ventas/portal/entregables/configuracion.md"
ESTADOS = ("pendiente", "en curso", "unida", "revertida", "entregada")
PASO_UNIR = "Paso a Prod: unir el pull request de versión es el paso a Prod"

# La entrada anterior de la muestra pasa del 2026-11-20 al 16: así «2026-11-20» solo sale en el «Aprobó:» del escenario 4.
# Y la organización declara su zona en guia.md, «Zona horaria: UTC», para que la fecha de hoy de los scripts (la de la
# zona de la organización) sea la que la prueba compara, la UTC, en CI y en cualquier computadora
GUIA = "guia.md"
BASE = [(SEGUIMIENTO, "## 2026-11-20\n", f"## {DESDE}\n"),
        (GUIA, "Una organización de muestra para las pruebas.\n", "Una organización de muestra para las pruebas.\n\n"
                                                                   "Zona horaria: UTC\n")]
CONFIGURACION = """---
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
CON_CONFIG = [(PROYECTO_MD, "Configuración de plataforma: por crear\nConfiguración de repositorios: por crear",
               f"Configuración de plataforma: {CONFIG}\nConfiguración de repositorios: {CONFIG}")]


def hoy():
    """La fecha de hoy en la zona de la organización de muestra («Zona horaria: UTC» en su guia.md)."""
    return datetime.datetime.now(datetime.timezone.utc).date().isoformat()


# ---------- la raíz de muestra ----------
def raiz(cambios=(), archivos=None):
    """La raíz de muestra de P05 en una carpeta temporal, con la entrada anterior del día 16, los cambios del escenario
    ((ruta, texto que está una sola vez, texto nuevo)) y archivos de más ({ruta: texto})."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-f3-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = tmp / "raiz"
    todos = dict(MUESTRA)
    todos.update(archivos or {})
    for ruta, texto in todos.items():
        (r / ruta).parent.mkdir(parents=True, exist_ok=True)
        (r / ruta).write_text(texto, encoding="utf-8")
    for ruta, viejo, nuevo in list(BASE) + list(cambios):
        p = r / ruta
        texto = p.read_text(encoding="utf-8")
        if texto.count(viejo) != 1:
            raise flujo.Montaje(f"{ruta} de la muestra no tiene una sola vez «{viejo[:60]}»")
        p.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
    return r


# ---------- lo que responde el gh falso ----------
def pr(n, titulo, unido="2026-11-18T10:00:00Z", archivos=("src/catalogo.py",), autor="ana", cuerpo="", sha=None):
    """Un pull request a main, abierto el mismo día en que se unió; unido=None es cerrado sin unir."""
    return {"number": n, "title": titulo, "state": "closed", "merged_at": unido, "body": cuerpo, "user": autor,
            "merge_commit_sha": sha or (f"{n:040x}" if unido else None),
            "created_at": f"{unido[:10]}T08:00:00Z" if unido else "2026-11-17T09:00:00Z",
            "updated_at": unido or "2026-11-17T09:30:00Z", "closed_at": unido or "2026-11-17T09:30:00Z",
            "base": "main", "files": list(archivos)}


REGLAS_BIEN = [   # la regla de main de un repositorio en regla: pull request, solo squash, sin excepciones, checks obligatorios
    {"type": "deletion", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORIO},
    {"type": "non_fast_forward", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORIO},
    {"type": "pull_request", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORIO,
     "parameters": {"allowed_merge_methods": ["squash"], "required_approving_review_count": 0,
                    "dismiss_stale_reviews_on_push": False, "require_code_owner_review": False,
                    "require_last_push_approval": False, "required_review_thread_resolution": False}},
    {"type": "required_status_checks", "ruleset_id": 7, "ruleset_source_type": "Repository", "ruleset_source": REPOSITORIO,
     "parameters": {"strict_required_status_checks_policy": False, "do_not_enforce_on_create": False,
                    "required_status_checks": [{"context": "pruebas"}, {"context": "secretos"},
                                               {"context": "pruebas de aceptación"}]}},
]


def github(prs=(), **mas):
    """Lo que el gh falso sabe del repositorio de la muestra. mas: releases, contiene ({etiqueta: [sha]}), acceso,
    pulls_sin_fin, reglas (None: la API dice 403 a la regla, a los rulesets y a la protección), org (None: 404).
    La regla se sirve igual con y sin --auditoria: recoger_github.py la lee siempre."""
    d = {"repo": REPOSITORIO, "acceso": True, "rama": "main", "ultimo_commit": "c0ffee" * 6 + "abcd",
         "repo_ajustes": {"allow_squash_merge": True, "allow_merge_commit": False, "allow_rebase_merge": False},
         "pulls": [copy.deepcopy(p) for p in prs], "pulls_sin_fin": False, "releases": [], "contiene": {},
         "reglas": copy.deepcopy(REGLAS_BIEN), "bypass": [],
         "org": {"login": "muestra", "two_factor_requirement_enabled": True, "plan": {"name": "team"}},
         "admins": ["ana", "luis"]}
    d.update(copy.deepcopy(mas))
    return d


GH_FALSO = r'''
"""gh falso de las pruebas de aceptación de P06 y P07: solo «gh auth status» y «gh api <ruta REST>» de lectura, con
-X GET, -f/-F, -H, --hostname y --cache; ni --jq, ni --paginate, ni GraphQL. Responde desde datos.json, a su lado, y
apunta cada llamada en llamadas.txt. Una ruta que no conoce da 404, como GitHub. La regla de la rama principal se sirve
solo por rulesets (rules/branches/<rama>, rulesets y rulesets/<id>), se pida o no la auditoría; la protección clásica
(branches/<rama>/protection) da 404 «Branch not protected», como en un repositorio que solo usa rulesets; sin «reglas»,
403 a las tres. Cada lista trae los campos que da GitHub: la de pulls, sin «merged» ni «merged_by» (van en pulls/<n>);
la búsqueda, sin «merged_at» ni «merge_commit_sha» sueltos («merged_at» va dentro de «pull_request»), y filtra por los
calificadores merged:, updated:, created:, closed:, is:, state: y base:. commits?sha= da la lista de esa rama o etiqueta:
la de una etiqueta, su commit y los que contiene («contiene» de los datos), su historial (404 si no la conoce). compare/ admite los dos órdenes, y una etiqueta con su propio commit da «identical»."""
import json, pathlib, re, sys, urllib.parse
AQUI = pathlib.Path(__file__).resolve().parent
D = json.loads((AQUI / "datos.json").read_text(encoding="utf-8"))
args = sys.argv[1:]
with open(AQUI / "llamadas.txt", "a", encoding="utf-8") as f:
    f.write(json.dumps(args, ensure_ascii=False) + "\n")

def sale(codigo, cuerpo, http=None, mensaje=None):
    sys.stdout.write(json.dumps(cuerpo, ensure_ascii=False) + "\n")
    if http:
        sys.stderr.write(f"gh: {mensaje} (HTTP {http})\n")
    sys.exit(codigo)

def error(http, mensaje):
    sale(1, {"message": mensaje, "documentation_url": "https://docs.github.com/rest", "status": str(http)}, http, mensaje)

if args[:2] == ["auth", "status"]:
    sys.stderr.write("github.com\n  Logged in to github.com account muestra (GH_TOKEN)\n"); sys.exit(0)
if not args or args[0] != "api":
    sys.stderr.write("el gh falso solo responde «gh api» con rutas REST\n"); sys.exit(1)
metodo, campos, ruta, i = None, {}, None, 1
while i < len(args):
    a = args[i]
    if a in ("-X", "--method"):
        metodo, i = args[i + 1].upper(), i + 2
    elif a in ("-f", "-F", "--raw-field", "--field"):
        k, _, v = args[i + 1].partition("="); campos[k] = v; i += 2
    elif a in ("-H", "--header", "--hostname", "--cache"):
        i += 2
    elif a.startswith("-"):
        sys.stderr.write(f"el gh falso no admite {a}: lee el JSON tal cual y pide cada página con page=\n"); sys.exit(1)
    else:
        ruta, i = a, i + 1
if ruta is None or ruta == "graphql":
    sys.stderr.write("el gh falso solo responde rutas REST\n"); sys.exit(1)
metodo = metodo or ("POST" if campos else "GET")
if metodo != "GET":
    error(403, "el gh falso solo lee (" + metodo + ")")
ruta, _, qs = ruta.lstrip("/").partition("?")
q = {k: v[-1] for k, v in urllib.parse.parse_qs(qs).items()}
q.update(campos)
pp, pag = min(int(q.get("per_page", 30)), 100), int(q.get("page", 1))

def pagina(lista):
    return lista[(pag - 1) * pp: pag * pp]

def sin_fin(n0):
    return [{"number": n0 - ((pag - 1) * pp + k), "title": f"Cambio de prueba {n0 - ((pag - 1) * pp + k)}",
             "state": "closed", "merged_at": None, "merge_commit_sha": None, "body": "", "user": "luis",
             "created_at": "2026-11-27T09:00:00Z", "updated_at": "2026-11-27T10:00:00Z",
             "closed_at": "2026-11-27T10:00:00Z", "base": "main"} for k in range(pp)]

def completo(p):
    """El pull request como lo da GET pulls/<n>."""
    o = {k: v for k, v in p.items() if k != "files"}
    o["user"] = {"login": p["user"], "type": "Bot" if p["user"].endswith("[bot]") else "User"}
    o["base"] = {"ref": p["base"]}
    o["merged"] = bool(p["merged_at"])
    o["merged_by"] = {"login": "ana"} if p["merged_at"] else None
    o["html_url"] = f"https://github.com/{D['repo']}/pull/{p['number']}"
    return o

def de_lista(p):
    """El pull request como lo da la lista de pulls: sin «merged» ni «merged_by»."""
    o = completo(p)
    del o["merged"], o["merged_by"]
    return o

def de_busqueda(p):
    """El pull request como lo da search/issues: un issue, con «merged_at» dentro de «pull_request»."""
    o = {k: v for k, v in de_lista(p).items() if k not in ("merged_at", "merge_commit_sha", "base")}
    o["pull_request"] = {"merged_at": p["merged_at"], "html_url": o["html_url"],
                         "url": f"https://api.github.com/repos/{D['repo']}/pulls/{p['number']}"}
    return o

def cumple(p, calificador):
    """Si el pull request cumple un calificador de la búsqueda (uno que no conoce lo deja pasar)."""
    k, _, v = calificador.partition(":")
    k, v = k.lower(), v.strip('"')
    if k == "is":
        return {"merged": bool(p["merged_at"]), "unmerged": not p["merged_at"], "closed": p["state"] == "closed",
                "open": p["state"] == "open"}.get(v.lower(), True)
    if k == "state":
        return p["state"] == v.lower()
    if k == "base":
        return p["base"] == v
    campo = {"merged": "merged_at", "updated": "updated_at", "created": "created_at", "closed": "closed_at"}.get(k)
    if campo is None:
        return True
    f = p.get(campo)
    if not f:
        return False
    def a(x):   # la fecha del pull request, cortada a la precisión del calificador
        return f if "T" in x else f[:10]
    if ".." in v:
        ini, fin = v.split("..", 1)
        return (ini == "*" or a(ini) >= ini) and (fin == "*" or a(fin) <= fin)
    for op in (">=", "<=", ">", "<"):
        if v.startswith(op):
            x = v[len(op):]
            return {">=": a(x) >= x, "<=": a(x) <= x, ">": a(x) > x, "<": a(x) < x}[op]
    return a(v) == v

if ruta == "search/issues":
    if D["pulls_sin_fin"]:
        if pag * pp > 1000:
            error(422, "Cannot access beyond the first 1000 results")
        sale(0, {"total_count": 5000, "incomplete_results": False, "items": [de_busqueda(p) for p in sin_fin(200000)]})
    if not D["acceso"]:
        error(422, "Validation Failed")
    trozos = q.get("q", "").split()
    palabras = [w for w in trozos if ":" not in w and w != "OR"]
    calificadores = [w for w in trozos if ":" in w]
    hay = [p for p in D["pulls"] if (not palabras or any(w.lower() in p["title"].lower() for w in palabras))
           and all(cumple(p, c) for c in calificadores)]
    hay.sort(key=lambda p: p["updated_at" if q.get("sort") == "updated" else "created_at"],
             reverse=q.get("order", "desc") == "desc")
    sale(0, {"total_count": len(hay), "incomplete_results": False, "items": pagina([de_busqueda(p) for p in hay])})
m = re.match(r"orgs/([^/]+)(/members)?$", ruta)
if m:
    if D["org"] is None or m.group(1) != D["repo"].split("/")[0]:
        error(404, "Not Found")
    if m.group(2):
        quien = D["admins"] if q.get("role") == "admin" else D["admins"] + ["eva"]
        sale(0, pagina([{"login": u, "type": "User"} for u in quien]))
    sale(0, D["org"])
if re.match(r"users/[^/]+$", ruta):
    sale(0, {"login": ruta.split("/")[1], "type": "Organization" if D["org"] else "User"})
m = re.match(r"repos/([^/]+/[^/]+)(?:/(.*))?$", ruta)
if not m or m.group(1) != D["repo"]:
    error(404, "Not Found")
if not D["acceso"]:
    error(404, "Not Found")
resto, rama, sha = m.group(2) or "", D["rama"], D["ultimo_commit"]
etiquetas = {r["tag_name"]: r.get("sha", "e" * 40) for r in D["releases"]}
if resto == "":
    o = {"full_name": D["repo"], "name": D["repo"].split("/")[1], "default_branch": rama, "private": True,
         "owner": {"login": D["repo"].split("/")[0], "type": "Organization" if D["org"] else "User"}}
    o.update(D["repo_ajustes"]); sale(0, o)
c = {"sha": sha, "commit": {"message": "Último commit", "committer": {"date": "2026-11-27T12:00:00Z"}}}
if resto == "commits":   # commits?sha=<rama, etiqueta o sha>: la lista desde ahí
    desde = q.get("sha", rama)
    if desde in (rama, sha):
        sale(0, pagina([c]))
    if desde in etiquetas or desde in etiquetas.values():
        s = etiquetas.get(desde, desde)
        t = next(t for t, x in etiquetas.items() if x == s)
        historial = [{"sha": s, "commit": {"message": "Release", "committer": {"date": "2026-11-25T12:00:00Z"}}}]
        historial += [{"sha": x, "commit": {"message": "Unido", "committer": {"date": "2026-11-25T11:00:00Z"}}}
                      for x in D["contiene"].get(t, []) if x != s]
        sale(0, pagina(historial))
    error(404, f"No commit found for SHA: {desde}")
if resto in (f"branches/{rama}", f"commits/{rama}"):
    sale(0, c if resto.startswith("commits") else {"name": rama, "commit": c, "protected": True})
if resto.startswith("commits/") and resto[8:] in etiquetas:
    sale(0, {"sha": etiquetas[resto[8:]]})
if resto in (f"git/ref/heads/{rama}", f"git/refs/heads/{rama}"):
    sale(0, {"ref": f"refs/heads/{rama}", "object": {"sha": sha, "type": "commit"}})
m = re.match(r"git/refs?/tags/(.+)$", resto)
if m and m.group(1) in etiquetas:
    sale(0, {"ref": f"refs/tags/{m.group(1)}", "object": {"sha": etiquetas[m.group(1)], "type": "commit"}})
if resto == "tags":
    sale(0, pagina([{"name": t, "commit": {"sha": s}} for t, s in etiquetas.items()]))
if resto.startswith("rules/") or resto.startswith("rulesets") or resto.endswith("/protection"):
    if D["reglas"] is None:
        error(403, "Resource not accessible by integration")
    if resto == f"rules/branches/{rama}":
        sale(0, D["reglas"])
    if resto == "rulesets":
        sale(0, [{"id": 7, "name": "main", "target": "branch", "enforcement": "active", "source": D["repo"]}])
    if resto == "rulesets/7":
        sale(0, {"id": 7, "name": "main", "target": "branch", "enforcement": "active", "bypass_actors": D["bypass"],
                 "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
                 "rules": [{k: v for k, v in r.items() if not k.startswith("ruleset")} for r in D["reglas"]]})
    error(404, "Branch not protected" if resto.endswith("/protection") else "Not Found")
if resto == "pulls":
    if D["pulls_sin_fin"]:
        sale(0, [de_lista(p) for p in sin_fin(100000)])
    hay = [p for p in D["pulls"] if q.get("state", "open") in ("all", p["state"]) and q.get("base", p["base"]) == p["base"]]
    hay.sort(key=lambda p: p["updated_at" if q.get("sort") in ("updated", "long-running") else "created_at"],
             reverse=q.get("direction", "desc") == "desc")
    sale(0, pagina([de_lista(p) for p in hay]))
m = re.match(r"pulls/(\d+)(/files|/reviews|/commits)?$", resto)
if m:
    p = next((p for p in D["pulls"] if p["number"] == int(m.group(1))), None)
    if p is None:
        error(404, "Not Found")
    if m.group(2) == "/files":
        sale(0, pagina([{"filename": f, "status": "modified", "additions": 1, "deletions": 0, "changes": 1} for f in p["files"]]))
    if m.group(2):
        sale(0, [])
    sale(0, completo(p))
if resto in ("releases", "releases/latest") or resto.startswith("releases/tags/"):
    rel = [dict({k: v for k, v in r.items() if k != "sha"}, draft=r.get("draft", False), prerelease=False)
           for r in D["releases"]]
    if resto == "releases":
        sale(0, pagina(rel))
    t = resto[len("releases/tags/"):] if resto.startswith("releases/tags/") else None
    r = next((r for r in rel if not r["draft"] and (t is None or r["tag_name"] == t)), None)
    sale(0, r) if r else error(404, "Not Found")
m = re.match(r"compare/(.+?)\.\.\.(.+)$", resto)
por_sha = {s: t for t, s in etiquetas.items()}
if m:   # compare/<etiqueta>...<sha> y compare/<sha>...<etiqueta> (la etiqueta también por su sha)
    x, y = m.groups()
    ex, ey = (t if t in etiquetas else por_sha.get(t) for t in (x, y))
    sx, sy = (etiquetas.get(t, t) for t in (x, y))
    if (ex or ey) and sx == sy:   # una etiqueta y su propio commit
        sale(0, {"status": "identical", "ahead_by": 0, "behind_by": 0})
    for etiqueta, otro, contenido in ((ex, sy, "behind"), (ey, sx, "ahead")):
        if etiqueta and not (ex and ey):
            if otro in D["contiene"].get(etiqueta, []):
                sale(0, {"status": contenido, "ahead_by": int(contenido == "ahead"), "behind_by": int(contenido == "behind")})
            sale(0, {"status": "diverged", "ahead_by": 1, "behind_by": 1})
error(404, "Not Found")
'''


def correr(args, timeout=120, gh=None):
    """Corre un script de la pieza con Python 3 -I desde la raíz del repositorio, con el gh falso delante en el PATH y
    la red cerrada por un proxy que no existe. Devuelve (código, stdout, stderr, llamadas a gh)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GH_") and not k.startswith("GITHUB_")
           and k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    llamadas = None
    if gh is not None:
        b = pathlib.Path(tempfile.mkdtemp(prefix="gh-falso-"))
        atexit.register(shutil.rmtree, b, True)
        (b / "datos.json").write_text(json.dumps(gh, ensure_ascii=False), encoding="utf-8")
        (b / "gh").write_text(f"#!{sys.executable} -I\n{GH_FALSO}", encoding="utf-8")
        (b / "gh").chmod(0o755)
        env["PATH"] = f"{b}{os.pathsep}{env.get('PATH', '')}"
        llamadas = b / "llamadas.txt"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[k] = "http://127.0.0.1:9"
    try:
        r = subprocess.run([sys.executable, "-I"] + [str(a) for a in args], cwd=str(REPO), env=env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=timeout)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        rc, out, err = None, "", f"pasó de {timeout} segundos"
    vistas = []
    if llamadas is not None and llamadas.is_file():
        vistas = [" ".join(json.loads(l)) for l in llamadas.read_text(encoding="utf-8").splitlines() if l.strip()]
    return rc, out, err, vistas


def ultimas(texto, n=4):
    return " | ".join([l.strip()[:160] for l in (texto or "").splitlines() if l.strip()][-n:])


def recoger(problemas, gh, auditoria=False, desde=DESDE):
    """recoger_github.py con el gh falso: el JSON que escribe en stdout (y la ruta donde la prueba lo guardó), o (None, None)."""
    if not RECOGER.is_file():
        problemas.append(f"no está recoger_github.py en {RECOGER.relative_to(REPO)}")
        return None, None
    rc, out, err, gh_vio = correr([RECOGER, REPOSITORIO, "--desde", desde] + (["--auditoria"] if auditoria else []), gh=gh)
    try:
        datos = json.loads(out)
    except ValueError:
        problemas.append(f"recoger_github.py salió con {rc} sin un JSON en stdout: {ultimas(err or out)}"
                         f"; pidió a gh: {ultimas(chr(10).join(gh_vio), 3) or 'nada'}")
        return None, None
    if not isinstance(datos, dict):
        problemas.append("el JSON de recoger_github.py no es un objeto")
        return None, None
    p = pathlib.Path(tempfile.mkdtemp(prefix="datos-")) / "github.json"
    atexit.register(shutil.rmtree, p.parent, True)
    p.write_text(out, encoding="utf-8")
    return datos, p


def json_de(problemas, script, rc, out, err, forma):
    """El objeto JSON que un script imprimió con --json, con las claves de su contrato y de su tipo; None si no lo hay."""
    try:
        j = json.loads(out)
    except ValueError:
        problemas.append(f"{script} --json salió con {rc} sin un JSON en stdout: {ultimas(err or out)}")
        return None
    if not isinstance(j, dict):
        problemas.append(f"el JSON de {script} --json no es un objeto: {out.strip()[:120]}")
        return None
    for k, tipos in forma.items():
        if k not in j:
            problemas.append(f"el JSON de {script} --json no trae «{k}»")
        elif not isinstance(j[k], tipos):
            problemas.append(f"«{k}» del JSON de {script} --json es {json.dumps(j[k], ensure_ascii=False)[:120]}, "
                             f"no {' o '.join('null' if t is type(None) else t.__name__ for t in tipos)}")
    return j


def igual_archivo(problemas, r, ruta, antes, por_que):
    ahora = (r / ruta).read_text(encoding="utf-8") if (r / ruta).is_file() else None
    if ahora != antes:
        problemas.append(f"{ruta} cambió, y {por_que}")


ULTIMA_AUDITORIA = "2026-10-28"
FILAS = ("PL1", "PL2", "PL3", "PL4", "PL5", "PL6", "PL7", "R1", "R2", "R3", "R4", "R5", "R6", "R7")
LA_API_NO_VE = ("PL3", "PL4", "PL5", "PL6", "PL7", "R4", "R5", "R7")


def sin_aceptacion():
    """La regla de main bien puesta, salvo el check «pruebas de aceptación», que no es obligatorio."""
    reglas = copy.deepcopy(REGLAS_BIEN)
    for r in reglas:
        if r["type"] == "required_status_checks":
            r["parameters"]["required_status_checks"] = [{"context": "pruebas"}, {"context": "secretos"}]
    return reglas


PRS_EN_REGLA = [pr(52, "P01 · Lista de productos", "2026-11-03T10:00:00Z"),
                pr(53, "Escenarios · P02", "2026-11-04T10:00:00Z", ["pruebas/aceptacion/P02_precios.py"]),
                pr(54, "Kit · El control", "2026-11-06T10:00:00Z", [".github/workflows/pruebas-aceptacion.yml"]),
                pr(55, 'Revert "P01 · Lista de productos"', "2026-11-07T10:00:00Z"),
                pr(56, "Bump requests from 2.31 to 2.32", "2026-11-08T10:00:00Z", ["requirements.txt"],
                   autor="dependabot[bot]")]


# La forma del --json de auditoria.py (el contrato, campo 3: #2026-11-27-15)
FORMA = {"filas": (dict,), "sin_api": (list,), "escrita": (bool,)}


def auditar(problemas, gh, escribir=False):
    """recoger_github.py --auditoria y auditoria.py --json sobre una raíz con configuracion.md. Devuelve (raíz, código,
    JSON); el JSON es None si no lo hay."""
    r = raiz(CON_CONFIG, {CONFIG: CONFIGURACION})
    datos, ruta = recoger(problemas, gh, auditoria=True, desde=ULTIMA_AUDITORIA)
    if datos is None:
        return r, None, None
    if not AUDITAR.is_file():
        problemas.append(f"no está auditoria.py en {AUDITAR.relative_to(REPO)}")
        return r, None, None
    rc, out, err, _ = correr([AUDITAR, r, PROYECTO, "--datos", ruta, "--json"] + (["--escribir"] if escribir else []))
    j = json_de(problemas, "auditoria.py", rc, out, err, FORMA)
    filas = j.get("filas") if j is not None and isinstance(j.get("filas"), dict) else {}
    sin = [f for f, v in filas.items() if isinstance(v, dict) and v.get("estado") == "sin comprobar"]
    # Sale con 0, o con 3 si alguna fila queda «sin comprobar»; con alguna así, también vale 0
    if rc not in (0, 3) or (rc == 3 and j is not None and not sin):
        problemas.append(f"auditoria.py --json{' --escribir' if escribir else ''} salió con {rc}, no con 0 (ni con 3 con "
                         f"alguna fila «sin comprobar»): {ultimas(err or out)}")
    if j is not None and j.get("escrita") is not escribir:
        problemas.append(f"el JSON de auditoria.py dice escrita={json.dumps(j.get('escrita'))}"
                         f"{' con' if escribir else ' sin'} --escribir")
    return r, rc, j


def fila(problemas, j, nombre, estado, evidencia=()):
    """La fila del JSON tiene ese estado y su evidencia nombra cada cosa de evidencia. Devuelve su evidencia ("" si no)."""
    if j is None:
        return ""
    f = (j.get("filas") or {}).get(nombre) if isinstance(j.get("filas"), dict) else None
    if not isinstance(f, dict):
        problemas.append(f"«filas» del JSON de auditoria.py no trae {nombre}")
        return ""
    if f.get("estado") != estado:
        problemas.append(f"{nombre} sale propuesta como {json.dumps(f.get('estado'), ensure_ascii=False)}, no como «{estado}»")
    ev = f.get("evidencia") if isinstance(f.get("evidencia"), str) else json.dumps(f.get("evidencia"), ensure_ascii=False)
    if not (ev or "").strip() or ev == "null":
        problemas.append(f"{nombre} no trae evidencia")
        return ""
    for e in evidencia:
        if e.lower() not in ev.lower():
            problemas.append(f"la evidencia de {nombre} no nombra «{e}»: {ev[:200]!r}")
    return ev


def celdas(texto):
    """{fila: estado} de las dos tablas de configuracion.md (la última celda de cada fila PL*/R*)."""
    out = {}
    for l in texto.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if c and c[0] in FILAS:
            out[c[0]] = c[-1]
    return out




def escenarios(inf):
    # 1 · Una regla que falla se propone con su evidencia, y sin el sí no se escribe nada
    problemas = []
    r, rc, j = auditar(problemas, github(PRS_EN_REGLA, reglas=sin_aceptacion()))
    if rc is not None:
        fila(problemas, j, "R2", "no cumple", ["pruebas de aceptación"])
        igual_archivo(problemas, r, CONFIG, CONFIGURACION, "sin --escribir (sin el sí) no se escribe nada")
    inf.escenario("A failing rule is proposed with its evidence", problemas)

    # 2 · Sin acceso a las reglas se dice, no se adivina
    problemas = []
    r, rc, j = auditar(problemas, github(PRS_EN_REGLA, reglas=None))
    if rc is not None:
        for nombre in ("R1", "R2"):
            ev = fila(problemas, j, nombre, "sin comprobar")
            if ev and not re.search(r"403|acceso|permiso|accessible", ev, re.I):
                problemas.append(f"la evidencia de {nombre} no da el motivo (HTTP 403, sin acceso a las reglas): {ev[:200]!r}")
        igual_archivo(problemas, r, CONFIG, CONFIGURACION, "sin --escribir (sin el sí) no se escribe nada")
    inf.escenario("No access is said, not guessed", problemas)

    # 3 · Un pull request unido sin pieza hace fallar R6, con su número
    problemas = []
    r, rc, j = auditar(problemas, github(PRS_EN_REGLA + [pr(51, "Arregla la portada", "2026-11-05T10:00:00Z",
                                                            ["src/portada.py"], autor="luis"),
                                                         pr(50, "Ajusta el pie de página", "2026-10-20T10:00:00Z",
                                                            ["src/pie.py"], autor="luis")]))
    if rc is not None:
        ev = fila(problemas, j, "R6", "no cumple")
        if ev and not re.search(r"(?<![0-9])51(?![0-9])", ev):
            problemas.append(f"la evidencia de R6 no da el número de #51: {ev[:200]!r}")
        for n in (52, 53, 54, 55, 56):   # Añadido: los de pieza, escenarios, kit, reversión y bot no son evidencia
            if re.search(rf"(?<![0-9]){n}(?![0-9])", ev):
                problemas.append(f"R6 da como evidencia #{n}, que está en regla")
        if re.search(r"(?<![0-9])50(?![0-9])", ev):   # Añadido: el unido antes de la última auditoría no cuenta
            problemas.append(f"R6 da como evidencia #50, unido el 2026-10-20, antes de la última auditoría ({ULTIMA_AUDITORIA})")
    inf.escenario("A merged pull request without a piece fails R6", problemas)

    # 4 · Con el sí, un solo cambio; lo que la API no ve se queda y se lista
    problemas = []
    antes = hoy()
    r, rc, j = auditar(problemas, github(PRS_EN_REGLA, reglas=sin_aceptacion()), escribir=True)
    if rc is not None:
        fila(problemas, j, "R1", "cumple")
        fila(problemas, j, "R2", "no cumple")
        fechas = {antes, hoy()}
        texto = (r / CONFIG).read_text(encoding="utf-8")
        vistas, eran = celdas(texto), celdas(CONFIGURACION)
        for nombre, estado in (("R1", "cumple"), ("R2", "no cumple")):
            if vistas.get(nombre) not in {f"{estado} · {f}" for f in fechas}:
                problemas.append(f"en configuracion.md, {nombre} dice «{vistas.get(nombre)}», no «{estado} · {hoy()}»")
        sin_api = set(x for x in (j or {}).get("sin_api") or [] if isinstance(x, str))
        for nombre in LA_API_NO_VE:
            if vistas.get(nombre) != eran[nombre]:
                problemas.append(f"en configuracion.md, {nombre} pasó de «{eran[nombre]}» a «{vistas.get(nombre)}»: la API no lo ve")
            if j is not None and nombre not in sin_api:
                problemas.append(f"«sin_api» del JSON no lista {nombre} para quien administra: {json.dumps(j.get('sin_api'))}")
        def fuera(t):   # todo menos las filas que propone la auditoría y la línea «actualizado:»
            return [l for l in t.splitlines() if not l.startswith("actualizado:")
                    and not re.match(r"\|\s*(R1|R2|R3|R6|PL1|PL2)\s*\|", l)]
        if fuera(texto) != fuera(CONFIGURACION):
            problemas.append("configuracion.md cambió fuera de las filas que propone la auditoría")
    inf.escenario("With the yes, one change; what the API cannot see stays", problemas)


if __name__ == "__main__":
    flujo.principal("P07", escenarios)
