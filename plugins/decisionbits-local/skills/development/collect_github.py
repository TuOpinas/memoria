#!/usr/bin/env python3
"""Reads from GitHub what the audit needs of a repository, and writes it to stdout as JSON.

Since 2.0.0 (P52) only the audit uses it, on request (`--auditoria`): the short follow-up reads GitHub on its own
(`follow_up.py`). The options of the old follow-up (--unidas, --historial, --nombran, --sin-releases) and the reading of
releases left in P58.

It writes nothing to GitHub or to the folder. It reads with `gh`'s REST API (`gh api <path>`, GET only, each page with
`page=`): the `gh` commands that go through GraphQL (`gh pr list`, `gh repo view`) do not work in a Claude session in the
cloud. Python 3.9, no dependencies.

Use:  collect_github.py <owner/repo> --desde AAAA-MM-DD [--auditoria] [--paginas N]

  --auditoria     what the monthly audit asks for, without releases

It reads the default branch and its last commit; the acceptance tests' control; the pull requests merged to that branch
since --desde, with their files and the «Aprobó:» lines of their description (never
the whole description), who merged only those
that touch the acceptance folder, the control, the list of active pieces or the kit, or carry «Aprobó:», and who approved
only those that touch the tests; the open ones, apart and with no date cut; the rule of the
default branch (rulesets and classic protection); and the list of active pieces and the pieces with tests of the default
branch. With --auditoria, also who can bypass the rule, how merging works in the repository, «Cómo se prueba» of the
CLAUDE.md and, if it belongs to an organization, its two-step verification, its plan and its owners.

Shape: {"repo", "rama", "ultimo_commit", "desde", "acceso", "motivo", "control": {...} | null,
"prs": [{"number", "title", "state", "merged_at", "merge_commit_sha", "user", "aprobo", "files", "merged_by",
"revisiones", "quien_motivo", "activas_quitadas", "activas_puestas"}], "abiertos": [{"number", "title", "user"}],
"completo": {"prs", "abiertos"}, "completo_motivo": {...}, "reglas": [...] | null, "reglas_motivo", "clasica", "clasica_motivo",
"activas": [...] | null, "con_pruebas": [...] | null, "activas_motivo"}; with --auditoria, also "ajustes", "bypass",
"bypass_motivo", "como_se_prueba", "como_se_prueba_motivo", "organizacion" and "organizacion_motivo". A list that was not
read whole gives its «completo» false and in «completo_motivo» why: something may be missing. «quien_motivo» says why who
merged or who approved a pull
request could not be read. «clasica» is "leida", "no hay", "solo checks" or "sin leer": classic protection requires being
an administrator, and without being one GitHub answers the same whether there is none or it does not let you see it; then
`branches/<rama>` gives its required checks.

Exits with 0 if it wrote the JSON (even if it says there was no access) and with 2 if the arguments are not valid.
"""
import argparse, base64, json, re, shutil, subprocess, sys, urllib.parse

PER_PAGE = 100
ID = r"[A-Za-z]+\d+[A-Za-z]?"
CONTROL = ".github/workflows/pruebas-aceptacion.yml"
DEFAULTS = {"ACEPTACION": "tests/aceptacion", "ACTIVAS": ".github/piezas-activas.txt", "CORREDOR": "pytest"}
APPROVED_LINE = re.compile(r"^.*\bAprob[oó]\s*:.*$", re.M)
YES = re.compile(r"Aprob[oó]\s*:\s*\**\s*([^,\n*]+?)\s*,\s*(\d{4}-\d{2}-\d{2})(\s*,\s*en el plan)?")


class GHError(Exception):
    def __init__(self, http, message):
        super().__init__(message)
        self.http, self.message = http, message

    def reason(self):
        m = f"HTTP {self.http}: {self.message}" if self.http else self.message
        # P69 (#2026-12-02-3): the read connection of a cloud session does not reach GitHub's API
        if "not enabled for this session" in (self.message or "").lower():
            m += (" · el repositorio está conectado solo para leer, y la API de GitHub no responde así: conéctalo con "
                  "escritura (la auditoría solo lee) y vuelve a pedirla")
        return m


def gh(path, **q):
    """GET of the REST API with `gh api`; returns the JSON. A GitHub error gives GHError with its HTTP code."""
    if q:
        path += ("&" if "?" in path else "?") + "&".join(f"{k}={urllib.parse.quote(str(v), safe='')}" for k, v in q.items())
    try:
        r = subprocess.run(["gh", "api", "-X", "GET", "-H", "Accept: application/vnd.github+json", path],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=60)
    except FileNotFoundError:
        raise GHError(None, "no está `gh` en esta máquina")
    except subprocess.TimeoutExpired:
        raise GHError(None, f"`gh api {path}` no respondió en 60 segundos")
    if r.returncode != 0:
        m = re.search(r"\(HTTP (\d{3})\)", r.stderr or "")
        message = ""
        try:
            message = json.loads(r.stdout).get("message") or ""
        except (ValueError, AttributeError):
            pass
        lines = (r.stderr or "").strip().splitlines()
        message = message or (lines[-1] if lines else f"`gh api` salió con {r.returncode}")
        raise GHError(int(m.group(1)) if m else None, message)
    try:
        return json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        raise GHError(None, f"`gh api {path}` no devolvió JSON")


def pages(path, limit, go_on=lambda _batch: True, **q):
    """The pages of a list, while `go_on(batch)` is true. Returns (items, reason): reason is "" if it was read whole, or
    why something may be missing (the page limit)."""
    out = []
    for n in range(1, limit + 1):
        batch = gh(path, per_page=PER_PAGE, page=n, **q)
        batch = batch if isinstance(batch, list) else []
        out.extend(batch)
        if len(batch) < PER_PAGE or not go_on(batch):
            return out, ""
    return out, f"llegó al límite de {limit} páginas de {PER_PAGE}"


def login(u):
    return (u or {}).get("login") if isinstance(u, dict) else u


def day(iso):
    return (iso or "")[:10]


def piece(raw):
    """«p02A» → «P02a», as the control and the board read it."""
    m = re.match(r"^([A-Za-z]+)(\d+)([A-Za-z]?)$", raw or "")
    return m.group(1).upper() + m.group(2) + m.group(3).lower() if m else raw


def pieces_in_title(title):
    """The identifiers a title starts with («P01 + P02 · …»), or []."""
    m = re.match(r"^\s*(" + ID + r"(?:\s*\+\s*" + ID + r")*)\s*·", title or "")
    return [piece(x.strip()) for x in m.group(1).split("+")] if m else []


def reverted(title):
    """(how many times «Revert "…"», the title inside): a «Revert "Revert …"» brings the piece back."""
    n, t = 0, title or ""
    while True:
        r = re.match(r'^\s*Revert\s+"(.*)"\s*$', t)
        if not r:
            return n, t
        n, t = n + 1, r.group(1)


def approval_lines(text):
    """The «Aprobó: …» lines of a description: the only thing kept from it."""
    return [l.strip() for l in APPROVED_LINE.findall((text or "").replace("\r\n", "\n"))]


def yes_of(lines):
    """The yes of a pull request or a release: (name, date) of its first line «Aprobó: Nombre Apellido, AAAA-MM-DD», or
    None; the one that cites the plan («…, en el plan») is not a yes."""
    for l in lines or []:
        m = YES.search(l)
        if m and not m.group(3):
            return m.group(1).strip(), m.group(2)
    return None


# ---------- a repository's kit and acceptance tests (follow_up.py and audit.py use them too) ----------
def control(read):
    """The control's keys, with the template's where they are missing; «_leido» says whether the repository's could be read."""
    c = dict(DEFAULTS)
    c.update({k: v for k, v in (read or {}).items() if v})
    c["_leido"] = bool(read)
    return c


def own_runner(c):
    v = (c.get("CORREDOR") or "").strip()
    return v[2:] if v.startswith("./") else (v if "/" in v else None)


def is_kit(file, c):
    """The kit: the CLAUDE.md, the workflows, the own runner and the repository's configuration (R6)."""
    a = file or ""
    return (a == "CLAUDE.md" or a.startswith(".github/workflows/") or a in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS")
            or a in (".github/dependabot.yml", ".github/dependabot.yaml") or (own_runner(c) is not None and a == own_runner(c)))


def in_acceptance(file, c):
    folder = (c.get("ACEPTACION") or "").strip("/")
    return bool(folder) and (file == folder or (file or "").startswith(folder + "/"))


def harness(file, c):
    """A file of the acceptance folder that belongs to no piece (does not start with «P01_»): the harness that goes
    with the control in its «Kit · » (in this repository flow.py, test_control.py and the summary; in a repository of the kit, its own)."""
    return in_acceptance(file, c) and not re.match(r"^" + ID + r"_", file.rsplit("/", 1)[-1])


def touches_tests(file, c):
    """What counts in point 5: the acceptance tests, their workflow, their own runner or the list of active pieces."""
    return in_acceptance(file, c) or file in (CONTROL, c.get("ACTIVAS")) or file == own_runner(c)


def ids_in_list(text):
    """The pieces of the list of active pieces: one per line, without the comments."""
    out = []
    for l in (text or "").split("\n"):
        m = re.match(r"^\s*(" + ID + r")\s*(?:#.*)?$", l)
        if m and piece(m.group(1)) not in out:
            out.append(piece(m.group(1)))
    return out


def list_changes(patch):
    """(removed, added) of the list of active pieces, from the file's patch in the pull request; (None, None) without a patch."""
    if not isinstance(patch, str):
        return None, None
    removed, added = [], []
    for l in patch.split("\n"):
        if l.startswith(("---", "+++")):
            continue
        if l[:1] in ("-", "+"):
            ids = ids_in_list(l[1:])
            (removed if l[0] == "-" else added).extend(ids)
    return [i for i in removed if i not in added], [i for i in added if i not in removed]


# ---------- the readings ----------
def content(repo, path, branch):
    """The text of a file of the branch, or None if it is not there (404); another error comes out as GHError."""
    try:
        c = gh(f"repos/{repo}/contents/{path}", ref=branch) or {}
    except GHError as e:
        if e.http == 404:
            return None
        raise
    if not isinstance(c, dict):
        return None
    return base64.b64decode(c.get("content") or "").decode("utf-8", errors="replace")


ENV_CONTROL = re.compile(r"^\s{2}(ACEPTACION|ACTIVAS|CORREDOR|CONFIG|SUFIJO):\s*(\S*)", re.M)


def read_control(repo, branch):
    """The keys of the acceptance tests' control (`.github/workflows/pruebas-aceptacion.yml`), or None."""
    try:
        text = content(repo, CONTROL, branch)
    except (GHError, ValueError):
        return None
    out = {}
    for k, v in ENV_CONTROL.findall(text or ""):
        out[k] = v.strip("\"'")
    return out or None


def approvals(repo, n):
    """Who approved a pull request: the users whose last review is «APPROVED»."""
    rs, m = pages(f"repos/{repo}/pulls/{n}/reviews", 3)
    if m:
        raise GHError(None, f"la lista de revisiones {m}")
    last = {}
    for r in rs:
        if isinstance(r, dict) and r.get("state") in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED") and login(r.get("user")):
            last[login(r.get("user"))] = r.get("state")
    return sorted(u for u, s in last.items() if s == "APPROVED")


def read_pulls(repo, branch, since, limit, c):
    """The pull requests merged to the branch since the date, from the closed ones by update, going back. (list, reason)"""
    def go_on(batch):   # newest first: enough when a whole page is earlier
        return any(day(p.get("updated_at")) >= since for p in batch)
    every, cut = pages(f"repos/{repo}/pulls", limit, go_on, state="closed", base=branch, sort="updated",
                       direction="desc")
    # cut at the limit: what was merged since «since» is whole if the last page already reaches before «since»
    reason = cut if cut and all(day(p.get("updated_at")) >= since for p in every[-PER_PAGE:]) else ""
    out, seen = [], set()
    for p in every:
        n, merged = p.get("number"), p.get("merged_at")
        if n in seen or not merged:
            continue
        seen.add(n)
        if day(merged) < since:
            continue
        o = {"number": n, "title": p.get("title") or "", "state": p.get("state"), "merged_at": merged,
             "merge_commit_sha": p.get("merge_commit_sha"), "user": login(p.get("user")),
             "aprobo": approval_lines(p.get("body")), "files": [], "merged_by": None, "revisiones": None,
             "quien_motivo": "", "activas_quitadas": [], "activas_puestas": [], "updated_at": p.get("updated_at")}
        files, m = pages(f"repos/{repo}/pulls/{n}/files", 30)
        o["files"] = [a.get("filename") for a in files if isinstance(a, dict) and a.get("filename")]
        if m:
            reason = reason or f"los archivos de #{n} {m}"
        for a in files:
            if isinstance(a, dict) and a.get("filename") == c.get("ACTIVAS"):
                q, s = list_changes(a.get("patch"))
                o["activas_quitadas"], o["activas_puestas"] = q, s
        tests = any(touches_tests(f, c) for f in o["files"])
        if tests or any(is_kit(f, c) for f in o["files"]) or o["aprobo"]:
            try:
                o["merged_by"] = login((gh(f"repos/{repo}/pulls/{n}") or {}).get("merged_by"))
            except GHError as e:
                o["quien_motivo"] = f"no se pudo leer quién lo unió ({e.reason()})"
        if tests:
            try:
                o["revisiones"] = approvals(repo, n)
            except GHError as e:
                o["quien_motivo"] = f"no se pudo leer quién lo aprobó ({e.reason()})"
        out.append(o)
    return out, reason


def read_open(repo, branch, limit):
    """The pull requests open to the branch, all of them, with no date cut. (list, reason)"""
    every, reason = pages(f"repos/{repo}/pulls", limit, state="open", base=branch)
    return [{"number": p.get("number"), "title": p.get("title") or "", "user": login(p.get("user"))}
            for p in every if isinstance(p, dict) and p.get("state", "open") == "open" and not p.get("merged_at")], reason


def read_protection(repo, branch, admin):
    """The branch's classic protection, in the shape of `rules/branches/<rama>` (a repository may have both: the
    required checks in the classic one and the pull request in a ruleset). ([] if there is none, ""); if it could not
    be read (a 403, or a 404 without being an administrator, `permissions.admin` false, which GitHub gives the same
    whether there is none or it does not let you see it), its required checks from `branches/<rama>`, which whoever
    reads can see, and why not the rest ([...], reason), or (None, reason) if not those either."""
    try:
        p = gh(f"repos/{repo}/branches/{branch}/protection") or {}
    except GHError as e:
        if e.http == 404 and admin is not False:
            return [], ""
        reason = "HTTP 404 sin ser administrador del repositorio: GitHub responde igual si no hay protección que si no " \
                 "deja verla" if e.http == 404 else e.reason()
        try:
            summary = (gh(f"repos/{repo}/branches/{branch}") or {}).get("protection")
        except GHError:
            summary = None
        if not isinstance(summary, dict) or "enabled" not in summary:
            return None, reason
        if not summary["enabled"]:
            return [], ""
        p = {"required_status_checks": summary.get("required_status_checks") or {"contexts": []}}
        return protection_rules(p)[:1], reason
    return protection_rules(p), ""


def protection_rules(p):
    """The rules of a classic protection that was read: the checks first."""
    source = {"ruleset_source_type": "Protección clásica"}
    out = []
    rsc = p.get("required_status_checks")
    if isinstance(rsc, dict):
        cs = [c.get("context") for c in rsc.get("checks") or [] if isinstance(c, dict)] or list(rsc.get("contexts") or [])
        out.append(dict(source, type="required_status_checks",
                        parameters={"required_status_checks": [{"context": c} for c in cs if c]}))
    if isinstance(p.get("required_pull_request_reviews"), dict):
        out.append(dict(source, type="pull_request", parameters={}))
    if not (p.get("allow_deletions") or {}).get("enabled"):
        out.append(dict(source, type="deletion"))
    if not (p.get("allow_force_pushes") or {}).get("enabled"):
        out.append(dict(source, type="non_fast_forward"))
    if not (p.get("enforce_admins") or {}).get("enabled"):   # without «Do not allow bypassing», administrators bypass it
        out.append(dict(source, type="bypass_administradores"))
    return out


def how_it_is_tested(text):
    """The «Cómo se prueba» cell of the CLAUDE.md's table, or None."""
    for l in (text or "").split("\n"):
        c = [x.strip() for x in l.strip().strip("|").split("|")] if l.strip().startswith("|") else []
        if len(c) >= 2 and re.sub(r"\W+", " ", c[0]).strip().lower() in ("como se prueba", "cómo se prueba"):
            return c[1]
    return None


def collect(repo, since, audit, limit):
    d = {"repo": repo, "rama": None, "ultimo_commit": None, "desde": since, "acceso": False, "motivo": "",
         "control": None, "prs": [], "abiertos": [],
         "completo": {"prs": False, "abiertos": False}, "completo_motivo": {"prs": "sin leer", "abiertos": "sin leer"},
         "reglas": None, "reglas_motivo": "sin leer", "clasica": "sin leer", "clasica_motivo": "sin leer",
         "activas": None, "con_pruebas": None, "activas_motivo": "sin leer"}
    if audit:
        d.update({"ajustes": None, "bypass": None, "bypass_motivo": "sin leer", "como_se_prueba": None,
                  "como_se_prueba_motivo": "sin leer", "organizacion": None, "organizacion_motivo": "sin leer"})
    if shutil.which("gh") is None:
        d["motivo"] = "no está `gh` en esta máquina"
        return d
    try:
        info = gh(f"repos/{repo}") or {}
    except GHError as e:
        d["motivo"] = f"no se pudo leer el repositorio ({e.reason()})"
        return d
    d["acceso"] = True
    branch = d["rama"] = info.get("default_branch") or "main"
    admin = (info.get("permissions") or {}).get("admin") if isinstance(info.get("permissions"), dict) else None
    try:
        d["ultimo_commit"] = (gh(f"repos/{repo}/commits/{branch}") or {}).get("sha")
    except GHError:
        pass
    d["control"] = read_control(repo, branch)
    c = control(d["control"])
    def listing(k, f, *args):
        try:
            v, m = f(*args)
        except GHError as e:
            v, m = [], f"no se pudo leer ({e.reason()})"
            d["motivo"] = (d["motivo"] + "; " if d["motivo"] else "") + f"{k}: {m}"
        d["completo"][k], d["completo_motivo"][k] = not m, m
        return v
    d["prs"] = listing("prs", read_pulls, repo, branch, since, limit, c)
    d["abiertos"] = listing("abiertos", read_open, repo, branch, limit)
    try:
        rules = gh(f"repos/{repo}/rules/branches/{branch}")
        d["reglas"], d["reglas_motivo"] = (rules if isinstance(rules, list) else []), ""
        classic, m = read_protection(repo, branch, admin)
        if classic is None or m:
            d["clasica"] = "sin leer" if classic is None else "solo checks"
            d["clasica_motivo"] = f"la protección clásica de {branch} no se pudo leer ({m})" + \
                ("" if classic is None else "; sus checks obligatorios sí, en branches/" + branch)
        else:
            d["clasica"], d["clasica_motivo"] = ("leida" if classic else "no hay"), ""
        d["reglas"] += classic or []
    except GHError as e:
        d["reglas_motivo"] = f"no se pudo leer la regla de {branch} ({e.reason()})"
        d["clasica_motivo"] = d["reglas_motivo"]
    if not audit:
        try:
            text = content(repo, c["ACTIVAS"], branch)
            d["activas"] = ids_in_list(text) if text is not None else []
            try:
                folder = gh(f"repos/{repo}/contents/{c['ACEPTACION'].strip('/')}", ref=branch)
            except GHError as e:
                if e.http != 404:
                    raise
                folder = []
            names = [x.get("name") or "" for x in (folder if isinstance(folder, list) else []) if isinstance(x, dict)
                     and x.get("type", "file") == "file"]
            d["con_pruebas"] = sorted({piece(m.group(1)) for m in (re.match(r"^(" + ID + r")_", n) for n in names) if m})
            d["activas_motivo"] = ""
        except GHError as e:
            d["activas"], d["con_pruebas"] = None, None
            d["activas_motivo"] = f"no se pudo leer la lista de piezas activas ni la carpeta de aceptación de {branch} ({e.reason()})"
        return d
    d["ajustes"] = {k: info.get(k) for k in ("allow_squash_merge", "allow_merge_commit", "allow_rebase_merge")}
    try:
        t = content(repo, "CLAUDE.md", branch)
        d["como_se_prueba"] = how_it_is_tested(t)
        d["como_se_prueba_motivo"] = "" if t is not None else "el repositorio no tiene CLAUDE.md"
    except GHError as e:
        d["como_se_prueba_motivo"] = f"no se pudo leer el CLAUDE.md ({e.reason()})"
    if d["reglas"] is not None:
        bypass, reason = [], ""
        for rid in sorted({r.get("ruleset_id") for r in d["reglas"] if isinstance(r, dict) and r.get("ruleset_id")}):
            try:
                rs = gh(f"repos/{repo}/rulesets/{rid}") or {}
                if "bypass_actors" not in rs:   # GitHub gives it only to whoever can edit the ruleset
                    reason = f"el ruleset {rid} no dice quién se lo puede saltar: GitHub solo lo enseña a quien puede editarlo"
                bypass.extend(rs.get("bypass_actors") or [])
            except GHError as e:
                reason = f"no se pudo leer el ruleset {rid} ({e.reason()})"
        if any(r.get("type") == "bypass_administradores" for r in d["reglas"] if isinstance(r, dict)):
            bypass.append({"actor_type": "RepositoryRole", "actor_id": "admin", "bypass_mode": "protección clásica sin «enforce admins»"})
        d["bypass"], d["bypass_motivo"] = (None, reason) if reason else (bypass, "")
    else:
        d["bypass_motivo"] = d["reglas_motivo"]
    owner = info.get("owner") or {}
    if owner.get("type") != "Organization":
        d["organizacion_motivo"] = f"el repositorio es de una cuenta personal ({owner.get('login')}), no de una organización"
        return d
    try:
        org = gh(f"orgs/{owner.get('login')}") or {}
        admins, m = pages(f"orgs/{owner.get('login')}/members", 10, role="admin")
        d["organizacion"] = {"login": org.get("login"), "dos_pasos": org.get("two_factor_requirement_enabled"),
                             "plan": (org.get("plan") or {}).get("name") if isinstance(org.get("plan"), dict) else None,
                             "propietarios": [login(a) for a in admins], "propietarios_completo": not m}
        d["organizacion_motivo"] = ""
    except GHError as e:
        d["organizacion_motivo"] = f"no se pudo leer la organización {owner.get('login')} ({e.reason()})"
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description="Reads from GitHub what the audit asks for.")
    ap.add_argument("repo")
    ap.add_argument("--desde", required=True)
    ap.add_argument("--auditoria", action="store_true")
    ap.add_argument("--paginas", type=int, default=10, help="limit of pages of 100 per list (10)")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", a.repo) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", a.desde):
        sys.stderr.write("usage: collect_github.py <owner/repo> --desde YYYY-MM-DD [--auditoria] [--paginas N]\n")
        return 2
    d = collect(a.repo, a.desde, a.auditoria, max(1, a.paginas))
    sys.stdout.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
