#!/usr/bin/env python3
"""Lee de GitHub lo que la auditoría necesita de un repositorio, y lo escribe en stdout como JSON.

Desde la 2.0.0 (P52) solo lo usa la auditoría, a pedido (`--auditoria`): el seguimiento corto lee GitHub por su cuenta
(`seguimiento.py`). Las opciones del seguimiento de antes (--unidas, --historial, los releases) siguen sin uso.

No escribe nada en GitHub ni en la carpeta. Lee con la API REST de `gh` (`gh api <ruta>`, solo GET, cada página con
`page=`): los comandos de `gh` que van por GraphQL (`gh pr list`, `gh repo view`) no funcionan en una sesión de Claude en
la nube. Python 3.9, sin dependencias.

Uso:  recoger_github.py <owner/repo> --desde AAAA-MM-DD [--unidas N,N…] [--historial AAAA-MM-DD --nombran P01,P02…]
                        [--sin-releases] [--auditoria] [--paginas N]

  --unidas        los pull requests con que se unieron las piezas que la entrada anterior deja `unida`, aunque sean
                  anteriores a --desde: se comparan también con los releases (los da `seguimiento.py --recoger`)
  --historial     con --nombran, las piezas que la entrada anterior deja `unida` sin decir con qué pull request (las de
                  antes de la 1.32): la misma lista de unidos sigue hasta esa fecha, y de lo unido antes de --desde se
                  queda solo con los que nombran una de esas piezas en su título, sin sus archivos (los da
                  `seguimiento.py --recoger`, con la fecha del «Aprobó:» más antiguo del plan)
  --sin-releases  no lee los releases: «Paso a Prod» no es un release (lo dice `seguimiento.py --recoger`)
  --auditoria     lo que pide la auditoría mensual, sin releases

Lee la rama principal y su último commit; el control de pruebas de aceptación; los pull requests unidos a esa rama desde
--desde (con --historial, desde esa fecha, aparte), con sus archivos y las líneas «Aprobó:» de su descripción (nunca
la descripción entera), quién unió solo los
que tocan la carpeta de aceptación, el control, la lista de piezas activas o el kit, o traen «Aprobó:», y quién aprobó
solo los que tocan las pruebas; los abiertos, aparte y sin corte por fecha; los releases, con su sí («Aprobó: Nombre
Apellido, AAAA-MM-DD», la regla `si`, que usa también `seguimiento.py`) o sin él, publicados desde
la fecha más antigua que haga falta, cada uno con los commits de unión que contiene, por una sola lista de commits de su
etiqueta (nunca por fechas), que para cuando ya vio todos los que busca; la regla de la
rama principal (rulesets y protección clásica); y la lista de piezas activas y las piezas con pruebas de la rama
principal. Con --auditoria, además, quién se puede saltar la regla, cómo se une en el repositorio, «Cómo se prueba» del
CLAUDE.md y, si es de una organización, su verificación en dos pasos, su plan y sus propietarios.

Forma: {"repo", "rama", "ultimo_commit", "desde", "acceso", "motivo", "control": {...} | null,
"prs": [{"number", "title", "state", "merged_at", "merge_commit_sha", "user", "aprobo", "files", "merged_by",
"revisiones", "quien_motivo", "activas_quitadas", "activas_puestas"}], "abiertos": [{"number", "title", "user"}],
"unidas_antes": [{"number", "title", "merged_at", "merge_commit_sha", "merged_by"}], "historial_desde": fecha | null,
"historial_piezas": [...], "historial": [{"number", "title", "merged_at", "merge_commit_sha", "user"}],
"releases": [{"tag_name", "aprobo", "autor", "published_at", "contiene"}], "completo": {"prs", "abiertos", "unidas",
"historial", "releases"}, "completo_motivo": {...}, "reglas": [...] | null, "reglas_motivo", "clasica", "clasica_motivo",
"activas": [...] | null, "con_pruebas": [...] | null, "activas_motivo"}; con --auditoria, también "ajustes", "bypass",
"bypass_motivo", "como_se_prueba", "como_se_prueba_motivo", "organizacion" y "organizacion_motivo". Una lista que no
se leyó entera da su «completo» falso y en «completo_motivo» por qué: puede faltar algo; los releases que no se leyeron
(--sin-releases, --auditoria), también. «quien_motivo» dice por qué no se pudo leer quién unió o quién aprobó un pull
request. «clasica» es "leida", "no hay", "solo checks" o "sin leer": la protección clásica pide ser administrador, y sin
serlo GitHub responde igual si no la hay que si no deja verla; entonces `branches/<rama>` da sus checks obligatorios.

Sale con 0 si escribió el JSON (aunque diga que no hubo acceso) y con 2 si los argumentos no valen.
"""
import argparse, base64, json, re, shutil, subprocess, sys, urllib.parse

POR_PAGINA = 100
ID = r"[A-Za-z]+\d+[A-Za-z]?"
CONTROL = ".github/workflows/pruebas-aceptacion.yml"
POR_DEFECTO = {"ACEPTACION": "tests/aceptacion", "ACTIVAS": ".github/piezas-activas.txt", "CORREDOR": "pytest"}
APROBO = re.compile(r"^.*\bAprob[oó]\s*:.*$", re.M)
SI = re.compile(r"Aprob[oó]\s*:\s*\**\s*([^,\n*]+?)\s*,\s*(\d{4}-\d{2}-\d{2})(\s*,\s*en el plan)?")


class ErrorGH(Exception):
    def __init__(self, http, mensaje):
        super().__init__(mensaje)
        self.http, self.mensaje = http, mensaje

    def motivo(self):
        return f"HTTP {self.http}: {self.mensaje}" if self.http else self.mensaje


def gh(ruta, **q):
    """GET de la API REST con `gh api`; devuelve el JSON. Un error de GitHub da ErrorGH con su código HTTP."""
    if q:
        ruta += ("&" if "?" in ruta else "?") + "&".join(f"{k}={urllib.parse.quote(str(v), safe='')}" for k, v in q.items())
    try:
        r = subprocess.run(["gh", "api", "-X", "GET", "-H", "Accept: application/vnd.github+json", ruta],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=60)
    except FileNotFoundError:
        raise ErrorGH(None, "no está `gh` en esta máquina")
    except subprocess.TimeoutExpired:
        raise ErrorGH(None, f"`gh api {ruta}` no respondió en 60 segundos")
    if r.returncode != 0:
        m = re.search(r"\(HTTP (\d{3})\)", r.stderr or "")
        mensaje = ""
        try:
            mensaje = json.loads(r.stdout).get("message") or ""
        except (ValueError, AttributeError):
            pass
        lineas = (r.stderr or "").strip().splitlines()
        mensaje = mensaje or (lineas[-1] if lineas else f"`gh api` salió con {r.returncode}")
        raise ErrorGH(int(m.group(1)) if m else None, mensaje)
    try:
        return json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        raise ErrorGH(None, f"`gh api {ruta}` no devolvió JSON")


def paginas(ruta, limite, sigue=lambda pagina: True, **q):
    """Las páginas de una lista, mientras `sigue(pagina)` sea cierto. Devuelve (elementos, motivo): motivo es "" si se
    leyó entera, o por qué puede faltar algo (el límite de páginas)."""
    out = []
    for n in range(1, limite + 1):
        pag = gh(ruta, per_page=POR_PAGINA, page=n, **q)
        pag = pag if isinstance(pag, list) else []
        out.extend(pag)
        if len(pag) < POR_PAGINA or not sigue(pag):
            return out, ""
    return out, f"llegó al límite de {limite} páginas de {POR_PAGINA}"


def login(u):
    return (u or {}).get("login") if isinstance(u, dict) else u


def dia(iso):
    return (iso or "")[:10]


def pieza(raw):
    """«p02A» → «P02a», como lo leen el control y el tablero."""
    m = re.match(r"^([A-Za-z]+)(\d+)([A-Za-z]?)$", raw or "")
    return m.group(1).upper() + m.group(2) + m.group(3).lower() if m else raw


def piezas_del_titulo(titulo):
    """Los identificadores con que empieza un título («P01 + P02 · …»), o []."""
    m = re.match(r"^\s*(" + ID + r"(?:\s*\+\s*" + ID + r")*)\s*·", titulo or "")
    return [pieza(x.strip()) for x in m.group(1).split("+")] if m else []


def revertido(titulo):
    """(cuántas veces «Revert "…"», el título de dentro): un «Revert "Revert …"» devuelve la pieza."""
    n, t = 0, titulo or ""
    while True:
        r = re.match(r'^\s*Revert\s+"(.*)"\s*$', t)
        if not r:
            return n, t
        n, t = n + 1, r.group(1)


def lineas_aprobo(texto):
    """Las líneas «Aprobó: …» de una descripción: lo único que se guarda de ella."""
    return [l.strip() for l in APROBO.findall((texto or "").replace("\r\n", "\n"))]


def si(lineas):
    """El sí de un pull request o un release: (nombre, fecha) de su primera línea «Aprobó: Nombre Apellido, AAAA-MM-DD»,
    o None; la que cita el plan («…, en el plan») no es un sí."""
    for l in lineas or []:
        m = SI.search(l)
        if m and not m.group(3):
            return m.group(1).strip(), m.group(2)
    return None


# ---------- el kit y las pruebas de aceptación de un repositorio (también los usan seguimiento.py y auditoria.py) ----------
def control(leido):
    """Las claves del control con las de la plantilla donde falten; «_leido» dice si se pudo leer el del repositorio."""
    c = dict(POR_DEFECTO)
    c.update({k: v for k, v in (leido or {}).items() if v})
    c["_leido"] = bool(leido)
    return c


def corredor_propio(c):
    v = (c.get("CORREDOR") or "").strip()
    return v[2:] if v.startswith("./") else (v if "/" in v else None)


def es_del_kit(archivo, c):
    """El kit: el CLAUDE.md, los workflows, el corredor propio y la configuración del repositorio (R6)."""
    a = archivo or ""
    return (a == "CLAUDE.md" or a.startswith(".github/workflows/") or a in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS")
            or a in (".github/dependabot.yml", ".github/dependabot.yaml") or (corredor_propio(c) is not None and a == corredor_propio(c)))


def en_aceptacion(archivo, c):
    carpeta = (c.get("ACEPTACION") or "").strip("/")
    return bool(carpeta) and (archivo == carpeta or (archivo or "").startswith(carpeta + "/"))


def arnes(archivo, c):
    """Un archivo de la carpeta de aceptación que no es de ninguna pieza (no empieza por «P01_»): el arnés que va
    con el control en su «Kit · » (flujo.py, probar_control.py, el RESUMEN)."""
    return en_aceptacion(archivo, c) and not re.match(r"^" + ID + r"_", archivo.rsplit("/", 1)[-1])


def toca_pruebas(archivo, c):
    """Lo que cuenta en el punto 5: las pruebas de aceptación, su workflow, su corredor propio o la lista de activas."""
    return en_aceptacion(archivo, c) or archivo in (CONTROL, c.get("ACTIVAS")) or archivo == corredor_propio(c)


def ids_de_lista(texto):
    """Las piezas de la lista de activas: una por línea, sin los comentarios."""
    out = []
    for l in (texto or "").split("\n"):
        m = re.match(r"^\s*(" + ID + r")\s*(?:#.*)?$", l)
        if m and pieza(m.group(1)) not in out:
            out.append(pieza(m.group(1)))
    return out


def cambios_de_lista(patch):
    """(quitadas, puestas) de la lista de activas, por el parche del archivo en el pull request; (None, None) sin parche."""
    if not isinstance(patch, str):
        return None, None
    quitadas, puestas = [], []
    for l in patch.split("\n"):
        if l.startswith(("---", "+++")):
            continue
        if l[:1] in ("-", "+"):
            ids = ids_de_lista(l[1:])
            (quitadas if l[0] == "-" else puestas).extend(ids)
    return [i for i in quitadas if i not in puestas], [i for i in puestas if i not in quitadas]


# ---------- las lecturas ----------
def contenido(repo, ruta, rama):
    """El texto de un archivo de la rama, o None si no está (404); otro error sale como ErrorGH."""
    try:
        c = gh(f"repos/{repo}/contents/{ruta}", ref=rama) or {}
    except ErrorGH as e:
        if e.http == 404:
            return None
        raise
    if not isinstance(c, dict):
        return None
    return base64.b64decode(c.get("content") or "").decode("utf-8", errors="replace")


ENV_CONTROL = re.compile(r"^\s{2}(ACEPTACION|ACTIVAS|CORREDOR|CONFIG|SUFIJO):\s*(\S*)", re.M)


def leer_control(repo, rama):
    """Las claves del control de pruebas de aceptación (`.github/workflows/pruebas-aceptacion.yml`), o None."""
    try:
        texto = contenido(repo, CONTROL, rama)
    except (ErrorGH, ValueError):
        return None
    out = {}
    for k, v in ENV_CONTROL.findall(texto or ""):
        out[k] = v.strip("\"'")
    return out or None


def revisiones(repo, n):
    """Quién aprobó un pull request: los usuarios cuya última revisión es «APPROVED»."""
    rs, m = paginas(f"repos/{repo}/pulls/{n}/reviews", 3)
    if m:
        raise ErrorGH(None, f"la lista de revisiones {m}")
    ultimo = {}
    for r in rs:
        if isinstance(r, dict) and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED") and login(r.get("user")):
            ultimo[login(r.get("user"))] = r.get("state")
    return sorted(u for u, s in ultimo.items() if s == "APPROVED")


def leer_pulls(repo, rama, desde, limite, c, historial=None, nombran=()):
    """Los pull requests unidos a la rama desde la fecha, de los cerrados por actualización hacia atrás. Con historial,
    la misma lista sigue hasta esa fecha, y de lo unido entre ella y desde se queda solo con los que nombran en su título
    una pieza de nombran (también al revertirla), sin leer sus archivos ni pulls/<n>. (lista, motivo, historial, su
    motivo)"""
    hasta = min(desde, historial) if historial else desde
    def sigue(pag):   # del más reciente: basta cuando una página entera es anterior
        return any(dia(p.get("updated_at")) >= hasta for p in pag)
    todos, corte = paginas(f"repos/{repo}/pulls", limite, sigue, state="closed", base=rama, sort="updated",
                           direction="desc")
    # cortada en el límite: lo unido desde desde está entero si la última página ya llega a antes de desde
    motivo = corte if corte and all(dia(p.get("updated_at")) >= desde for p in todos[-POR_PAGINA:]) else ""
    out, vistos, hist = [], set(), []
    for p in todos:
        n, unido = p.get("number"), p.get("merged_at")
        if n in vistos or not unido:
            continue
        vistos.add(n)
        if dia(unido) < desde:
            if historial and dia(unido) >= historial and set(piezas_del_titulo(revertido(p.get("title"))[1])) & set(nombran):
                hist.append({"number": n, "title": p.get("title") or "", "merged_at": unido,
                             "merge_commit_sha": p.get("merge_commit_sha"), "user": login(p.get("user"))})
            continue
        o = {"number": n, "title": p.get("title") or "", "state": p.get("state"), "merged_at": unido,
             "merge_commit_sha": p.get("merge_commit_sha"), "user": login(p.get("user")),
             "aprobo": lineas_aprobo(p.get("body")), "files": [], "merged_by": None, "revisiones": None,
             "quien_motivo": "", "activas_quitadas": [], "activas_puestas": [], "updated_at": p.get("updated_at")}
        archivos, m = paginas(f"repos/{repo}/pulls/{n}/files", 30)
        o["files"] = [a.get("filename") for a in archivos if isinstance(a, dict) and a.get("filename")]
        if m:
            motivo = motivo or f"los archivos de #{n} {m}"
        for a in archivos:
            if isinstance(a, dict) and a.get("filename") == c.get("ACTIVAS"):
                q, s = cambios_de_lista(a.get("patch"))
                o["activas_quitadas"], o["activas_puestas"] = q, s
        pruebas = any(toca_pruebas(f, c) for f in o["files"])
        if pruebas or any(es_del_kit(f, c) for f in o["files"]) or o["aprobo"]:
            try:
                o["merged_by"] = login((gh(f"repos/{repo}/pulls/{n}") or {}).get("merged_by"))
            except ErrorGH as e:
                o["quien_motivo"] = f"no se pudo leer quién lo unió ({e.motivo()})"
        if pruebas:
            try:
                o["revisiones"] = revisiones(repo, n)
            except ErrorGH as e:
                o["quien_motivo"] = f"no se pudo leer quién lo aprobó ({e.motivo()})"
        out.append(o)
    return out, motivo, hist, corte


def leer_abiertos(repo, rama, limite):
    """Los pull requests abiertos a la rama, todos, sin corte por fecha. (lista, motivo)"""
    todos, motivo = paginas(f"repos/{repo}/pulls", limite, state="open", base=rama)
    return [{"number": p.get("number"), "title": p.get("title") or "", "user": login(p.get("user"))}
            for p in todos if isinstance(p, dict) and p.get("state", "open") == "open" and not p.get("merged_at")], motivo


def leer_unidas(repo, numeros):
    """Los pull requests de las piezas que la entrada anterior deja `unida`, por su número. (lista, motivo)"""
    out, motivo = [], ""
    for n in numeros:
        try:
            p = gh(f"repos/{repo}/pulls/{n}") or {}
        except ErrorGH as e:
            motivo = motivo or f"no se pudo leer #{n} ({e.motivo()})"
            continue
        out.append({"number": n, "title": p.get("title") or "", "merged_at": p.get("merged_at"),
                    "merge_commit_sha": p.get("merge_commit_sha") if p.get("merged_at") else None,
                    "merged_by": login(p.get("merged_by"))})
    return out, motivo


def leer_releases(repo, desde, prs, limite):
    """Los releases publicados desde la fecha más antigua que haga falta, con su sí (`si`) o sin él, del más reciente al
    más viejo, con los commits de unión que contiene cada uno: una sola lista de commits por etiqueta, paginada hasta ver
    todas las uniones que busca o pasar de la más antigua. Se miran del más viejo al más reciente, y una unión va solo con
    el primero con sí que la contiene, el que la entregó: no se busca en los siguientes. Uno sin sí lleva las que ningún
    release anterior entregó ni nombró ya otro sin sí (P43, #2026-11-29-4). Los borradores y los pre-releases no cuentan."""
    unidos = [(p["merged_at"], p["merge_commit_sha"]) for p in prs if p.get("merged_at") and p.get("merge_commit_sha")]
    desde = min([desde] + [dia(u) for u, _ in unidos])
    def sigue(pag):
        return any(dia(r.get("published_at") or r.get("created_at")) >= desde for r in pag)
    todos, motivo = paginas(f"repos/{repo}/releases", limite, sigue)
    out, ya, dichas = [], set(), set()   # ya: las que entregó uno con sí; dichas: las que ya nombró uno sin sí
    for r in sorted((r for r in todos if isinstance(r, dict)), key=lambda r: r.get("published_at") or r.get("created_at") or ""):
        publicado = r.get("published_at") or r.get("created_at")
        if r.get("draft") or r.get("prerelease") or dia(publicado) < desde:   # un pre-release no es Prod (#2026-11-29-4)
            continue
        con_si = bool(si(lineas_aprobo(r.get("body"))))
        etiqueta = r.get("tag_name")
        fuera = ya if con_si else ya | dichas   # una pieza sale solo en el primer release sin sí que la publicó
        candidatos = {s: u for u, s in unidos if u <= (publicado or "") and s not in fuera}
        contiene = []
        if candidatos:
            mas_vieja, vistos = dia(min(candidatos.values())), set()
            def basta(pag):   # sigue mientras falte alguna y la página no pase de la unión más vieja
                vistos.update(x.get("sha") for x in pag if isinstance(x, dict))
                fechas = [f for f in (dia(((x.get("commit") or {}).get("committer") or {}).get("date"))
                                      for x in pag if isinstance(x, dict)) if f]
                return not set(candidatos) <= vistos and (not fechas or min(fechas) >= mas_vieja)
            try:
                commits, m = paginas(f"repos/{repo}/commits", limite, basta, sha=etiqueta)
                vistos.update(x.get("sha") for x in commits if isinstance(x, dict))
                contiene = [s for s in candidatos if s in vistos]
                (ya if con_si else dichas).update(contiene)
                if m:
                    motivo = motivo or f"la lista de commits de {etiqueta} {m}"
            except ErrorGH as e:
                motivo = motivo or f"no se pudo leer la lista de commits de {etiqueta} ({e.motivo()})"
        out.append({"tag_name": etiqueta, "name": r.get("name"), "aprobo": lineas_aprobo(r.get("body")),
                    "autor": login(r.get("author")), "published_at": r.get("published_at"), "contiene": contiene})
    return out[::-1], motivo


def leer_proteccion(repo, rama, admin):
    """La protección clásica de la rama, con la forma de `rules/branches/<rama>` (un repositorio puede tener las dos:
    los checks obligatorios en la clásica y el pull request en un ruleset). ([] si no hay, ""); si no se pudo leer (un
    403, o un 404 sin ser administrador, `permissions.admin` falso, que GitHub da igual si no la hay que si no deja
    verla), sus checks obligatorios de `branches/<rama>`, que ve quien lee, y por qué no el resto ([...], motivo), o
    (None, motivo) si tampoco."""
    try:
        p = gh(f"repos/{repo}/branches/{rama}/protection") or {}
    except ErrorGH as e:
        if e.http == 404 and admin is not False:
            return [], ""
        motivo = "HTTP 404 sin ser administrador del repositorio: GitHub responde igual si no hay protección que si no " \
                 "deja verla" if e.http == 404 else e.motivo()
        try:
            resumen = (gh(f"repos/{repo}/branches/{rama}") or {}).get("protection")
        except ErrorGH:
            resumen = None
        if not isinstance(resumen, dict) or "enabled" not in resumen:
            return None, motivo
        if not resumen["enabled"]:
            return [], ""
        p = {"required_status_checks": resumen.get("required_status_checks") or {"contexts": []}}
        return leer_proteccion_de(p)[:1], motivo
    return leer_proteccion_de(p), ""


def leer_proteccion_de(p):
    """Las reglas de una protección clásica leída: los checks primero."""
    fuente = {"ruleset_source_type": "Protección clásica"}
    out = []
    rsc = p.get("required_status_checks")
    if isinstance(rsc, dict):
        cs = [c.get("context") for c in rsc.get("checks") or [] if isinstance(c, dict)] or list(rsc.get("contexts") or [])
        out.append(dict(fuente, type="required_status_checks",
                        parameters={"required_status_checks": [{"context": c} for c in cs if c]}))
    if isinstance(p.get("required_pull_request_reviews"), dict):
        out.append(dict(fuente, type="pull_request", parameters={}))
    if not (p.get("allow_deletions") or {}).get("enabled"):
        out.append(dict(fuente, type="deletion"))
    if not (p.get("allow_force_pushes") or {}).get("enabled"):
        out.append(dict(fuente, type="non_fast_forward"))
    if not (p.get("enforce_admins") or {}).get("enabled"):   # sin «Do not allow bypassing», los administradores se la saltan
        out.append(dict(fuente, type="bypass_administradores"))
    return out


def como_se_prueba(texto):
    """La celda «Cómo se prueba» de la tabla del CLAUDE.md, o None."""
    for l in (texto or "").split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if len(c) >= 2 and re.sub(r"\W+", " ", c[0]).strip().lower() in ("como se prueba", "cómo se prueba"):
            return c[1]
    return None


def recoger(repo, desde, auditoria, limite, unidas=(), releases=True, historial=None, nombran=()):
    d = {"repo": repo, "rama": None, "ultimo_commit": None, "desde": desde, "acceso": False, "motivo": "",
         "control": None, "prs": [], "abiertos": [], "unidas_antes": [], "historial_desde": historial,
         "historial_piezas": list(nombran) if historial else [], "historial": [], "releases": [],
         "completo": {"prs": False, "abiertos": False, "unidas": False, "historial": False, "releases": False},
         "completo_motivo": {"prs": "sin leer", "abiertos": "sin leer", "unidas": "sin leer",
                             "historial": "sin leer" if historial else "no se pidió", "releases": "sin leer"},
         "reglas": None, "reglas_motivo": "sin leer", "clasica": "sin leer", "clasica_motivo": "sin leer",
         "activas": None, "con_pruebas": None, "activas_motivo": "sin leer"}
    if auditoria:
        d.update({"ajustes": None, "bypass": None, "bypass_motivo": "sin leer", "como_se_prueba": None,
                  "como_se_prueba_motivo": "sin leer", "organizacion": None, "organizacion_motivo": "sin leer"})
    if shutil.which("gh") is None:
        d["motivo"] = "no está `gh` en esta máquina"
        return d
    try:
        info = gh(f"repos/{repo}") or {}
    except ErrorGH as e:
        d["motivo"] = f"no se pudo leer el repositorio ({e.motivo()})"
        return d
    d["acceso"] = True
    rama = d["rama"] = info.get("default_branch") or "main"
    admin = (info.get("permissions") or {}).get("admin") if isinstance(info.get("permissions"), dict) else None
    try:
        d["ultimo_commit"] = (gh(f"repos/{repo}/commits/{rama}") or {}).get("sha")
    except ErrorGH:
        pass
    d["control"] = leer_control(repo, rama)
    c = control(d["control"])
    def lista(k, f, *args):
        try:
            v, m = f(*args)
        except ErrorGH as e:
            v, m = [], f"no se pudo leer ({e.motivo()})"
            d["motivo"] = (d["motivo"] + "; " if d["motivo"] else "") + f"{k}: {m}"
        d["completo"][k], d["completo_motivo"][k] = not m, m
        return v
    def pulls():
        prs, m, d["historial"], mh = leer_pulls(repo, rama, desde, limite, c, historial, nombran)
        if historial:
            d["completo"]["historial"], d["completo_motivo"]["historial"] = not mh, mh
        return prs, m
    d["prs"] = lista("prs", pulls)
    if historial and not d["completo"]["prs"] and d["completo_motivo"]["historial"] == "sin leer":
        d["completo_motivo"]["historial"] = d["completo_motivo"]["prs"]
    d["abiertos"] = lista("abiertos", leer_abiertos, repo, rama, limite)
    d["unidas_antes"] = lista("unidas", leer_unidas, repo, [n for n in unidas if n not in {p["number"] for p in d["prs"]}])
    if releases and not auditoria:
        d["releases"] = lista("releases", leer_releases, repo, desde, d["prs"] + d["unidas_antes"] + d["historial"], limite)
    else:
        d["completo_motivo"]["releases"] = "no se leyeron: " + ("--auditoria" if auditoria else "--sin-releases")
    try:
        reglas = gh(f"repos/{repo}/rules/branches/{rama}")
        d["reglas"], d["reglas_motivo"] = (reglas if isinstance(reglas, list) else []), ""
        clasica, m = leer_proteccion(repo, rama, admin)
        if clasica is None or m:
            d["clasica"] = "sin leer" if clasica is None else "solo checks"
            d["clasica_motivo"] = f"la protección clásica de {rama} no se pudo leer ({m})" + \
                ("" if clasica is None else "; sus checks obligatorios sí, en branches/" + rama)
        else:
            d["clasica"], d["clasica_motivo"] = ("leida" if clasica else "no hay"), ""
        d["reglas"] += clasica or []
    except ErrorGH as e:
        d["reglas_motivo"] = f"no se pudo leer la regla de {rama} ({e.motivo()})"
        d["clasica_motivo"] = d["reglas_motivo"]
    if not auditoria:
        try:
            texto = contenido(repo, c["ACTIVAS"], rama)
            d["activas"] = ids_de_lista(texto) if texto is not None else []
            try:
                carpeta = gh(f"repos/{repo}/contents/{c['ACEPTACION'].strip('/')}", ref=rama)
            except ErrorGH as e:
                if e.http != 404:
                    raise
                carpeta = []
            nombres = [x.get("name") or "" for x in (carpeta if isinstance(carpeta, list) else []) if isinstance(x, dict)
                       and x.get("type", "file") == "file"]
            d["con_pruebas"] = sorted({pieza(m.group(1)) for m in (re.match(r"^(" + ID + r")_", n) for n in nombres) if m})
            d["activas_motivo"] = ""
        except ErrorGH as e:
            d["activas"], d["con_pruebas"] = None, None
            d["activas_motivo"] = f"no se pudo leer la lista de piezas activas ni la carpeta de aceptación de {rama} ({e.motivo()})"
        return d
    d["ajustes"] = {k: info.get(k) for k in ("allow_squash_merge", "allow_merge_commit", "allow_rebase_merge")}
    try:
        t = contenido(repo, "CLAUDE.md", rama)
        d["como_se_prueba"] = como_se_prueba(t)
        d["como_se_prueba_motivo"] = "" if t is not None else "el repositorio no tiene CLAUDE.md"
    except ErrorGH as e:
        d["como_se_prueba_motivo"] = f"no se pudo leer el CLAUDE.md ({e.motivo()})"
    if d["reglas"] is not None:
        bypass, motivo = [], ""
        for rid in sorted({r.get("ruleset_id") for r in d["reglas"] if isinstance(r, dict) and r.get("ruleset_id")}):
            try:
                rs = gh(f"repos/{repo}/rulesets/{rid}") or {}
                if "bypass_actors" not in rs:   # GitHub solo lo da a quien puede editar el ruleset
                    motivo = f"el ruleset {rid} no dice quién se lo puede saltar: GitHub solo lo enseña a quien puede editarlo"
                bypass.extend(rs.get("bypass_actors") or [])
            except ErrorGH as e:
                motivo = f"no se pudo leer el ruleset {rid} ({e.motivo()})"
        if any(r.get("type") == "bypass_administradores" for r in d["reglas"] if isinstance(r, dict)):
            bypass.append({"actor_type": "RepositoryRole", "actor_id": "admin", "bypass_mode": "protección clásica sin «enforce admins»"})
        d["bypass"], d["bypass_motivo"] = (None, motivo) if motivo else (bypass, "")
    else:
        d["bypass_motivo"] = d["reglas_motivo"]
    duenio = info.get("owner") or {}
    if duenio.get("type") != "Organization":
        d["organizacion_motivo"] = f"el repositorio es de una cuenta personal ({duenio.get('login')}), no de una organización"
        return d
    try:
        org = gh(f"orgs/{duenio.get('login')}") or {}
        admins, m = paginas(f"orgs/{duenio.get('login')}/members", 10, role="admin")
        d["organizacion"] = {"login": org.get("login"), "dos_pasos": org.get("two_factor_requirement_enabled"),
                             "plan": (org.get("plan") or {}).get("name") if isinstance(org.get("plan"), dict) else None,
                             "propietarios": [login(a) for a in admins], "propietarios_completo": not m}
        d["organizacion_motivo"] = ""
    except ErrorGH as e:
        d["organizacion_motivo"] = f"no se pudo leer la organización {duenio.get('login')} ({e.motivo()})"
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lee de GitHub lo que piden el seguimiento y la auditoría.")
    ap.add_argument("repo")
    ap.add_argument("--desde", required=True)
    ap.add_argument("--unidas", default="", help="números de pull request separados por comas")
    ap.add_argument("--historial", default=None, help="AAAA-MM-DD, con --nombran")
    ap.add_argument("--nombran", default="", help="piezas separadas por comas, con --historial")
    ap.add_argument("--sin-releases", action="store_true")
    ap.add_argument("--auditoria", action="store_true")
    ap.add_argument("--paginas", type=int, default=10, help="límite de páginas de 100 por lista (10)")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.desde) \
            or not re.fullmatch(r"(\d+(,\d+)*)?", a.unidas.replace(" ", "")) \
            or not re.fullmatch(r"((" + ID + r")(,(" + ID + r"))*)?", a.nombran.replace(" ", "")) \
            or (a.historial is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.historial)) \
            or (a.historial is None) != (not a.nombran.strip()):
        sys.stderr.write("uso: recoger_github.py <owner/repo> --desde AAAA-MM-DD [--unidas N,N…] "
                         "[--historial AAAA-MM-DD --nombran P01,P02…] [--sin-releases] [--auditoria]\n")
        return 2
    unidas = [int(n) for n in a.unidas.replace(" ", "").split(",") if n]
    nombran = [pieza(i) for i in a.nombran.replace(" ", "").split(",") if i]
    d = recoger(a.repo, a.desde, a.auditoria, max(1, a.paginas), unidas, not a.sin_releases, a.historial, nombran)
    sys.stdout.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
