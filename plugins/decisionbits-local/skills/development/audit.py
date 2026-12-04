#!/usr/bin/env python3
"""The configuration audit, on request: it proposes, with its evidence, the state of what GitHub lets one see.

With what `collect_github.py --auditoria` read from each repository, it proposes the state of R1 (without a pull request
nothing reaches the default branch, squash only and nobody bypasses the rule), R2 (the check «pruebas de aceptación» is
required), R3 (the secrets control is required), R6 (each pull request merged since the last audit starts with its piece,
«Escenarios · », «Kit · », is a revert or a bot's), PL1 (the organization requires two-step verification and has a
paid plan) and PL2 (two people administer it), next to the state each row has now, and lists what the API does not see,
for whoever administers. What it cannot read it says as «sin comprobar», with the reason: it never guesses it; nor what
depends on the branch's classic protection when that could not be read, unless the rulesets or its required checks,
which are read apart, already prove it. It writes
nothing without --escribir, which is the yes of whoever accepts: then it changes those rows in the file of «Configuración de
plataforma» and of «Configuración de repositorios» with today's date, in a single write per file, without touching the
others nor those that say «excepción» or «no aplica», and names what it could not write. Without those files it proposes
anyway; only --escribir needs them. Python 3.9, no dependencies.

Use:  audit.py <raíz> <área/proyecto> --datos <json> [--datos <json> …] [--json] [--escribir]

  --json      instead of the text, {"filas": {"R1": {"estado", "evidencia", "actual"}, …}, "sin_api": ["PL3", …],
              "escrita", "sin_tocar", "no_escritas"} (#2026-11-27-15); with several repositories, the repository rows
              go as «R1 · owner/repo»

Exits with 0, with 3 if some row stays «sin comprobar» and with 2 if it cannot read the root or the data, or if with
--escribir there is no configuration to write in.
"""
import argparse, json, pathlib, re, sys

sys.path.append(str(pathlib.Path(__file__).resolve().parent))   # follow_up.py and collect_github.py, beside it
import follow_up as S  # noqa: E402  (the same reading of the memory)
from collect_github import (control, is_kit, in_acceptance, harness, pieces_in_title, piece, reverted,  # noqa: E402
                            ID)

MEETS, FAILS, UNCHECKED = "cumple", "no cumple", "sin comprobar"
PLATFORM_ROWS, REPOSITORY_ROWS = ("PL1", "PL2"), ("R1", "R2", "R3", "R6")
NO_API = ("PL3", "PL4", "PL5", "PL6", "PL7", "R4", "R5", "R7")   # the template's, with no file to read
ROW = re.compile(r"^\s*\|\s*((?:PL|R)\d+)\s*\|")
SECRETS = re.compile(r"\w*(?:secret|gitleaks|trufflehog)\w*", re.I)
UNTOUCHABLE = ("excepcion", "no aplica")


# ---------- the pull requests (from follow_up.py until 1.32.5: the short follow-up of 2.0.0 does not use them) ----------
def is_bot(pr):
    return str(pr.get("user") or "").endswith("[bot]")


def control_of(data):
    return control(data.get("control"))


def classify(pr, plan_ids, c):
    """What a merged pull request is: ("pieza", [ids]), ("reversion", [ids]), ("escenarios", [ids]), ("kit", []),
    ("bot", []) or ("fuera", [reason])."""
    title, files = pr.get("title") or "", pr.get("files") or []
    only_workflows = bool(files) and all(a.startswith(".github/workflows/") for a in files)
    n, inner = reverted(title)
    if n:
        ids = pieces_in_title(inner)
        outside = [i for i in ids if i not in plan_ids]
        if outside:
            return ("fuera", [f"{'revierte' if n % 2 else 'devuelve'} {', '.join(outside)}, que el plan no tiene"])
        return ("reversion", ids) if n % 2 else ("pieza", ids)
    m = re.match(r"^\s*Escenarios\s*·\s*(.*)$", title)
    if m:
        ids = [piece(x) for x in re.findall(ID, m.group(1).split("·")[0])]
        foreign = [a for a in files if not in_acceptance(a, c) and a != c.get("ACTIVAS")]
        if foreign:
            return ("fuera", [f"«Escenarios · » que toca fuera de las pruebas de aceptación ({', '.join(foreign[:3])})"])
        return ("escenarios", ids)
    if re.match(r"^\s*Kit\s*·", title):
        foreign = [a for a in files if not is_kit(a, c) and a not in (c.get("ACTIVAS"), c.get("CONFIG"))
                  and not harness(a, c)]
        if foreign:
            return ("fuera", [f"«Kit · » que cambia código ({', '.join(foreign[:3])})"])
        return ("kit", [])
    if only_workflows:
        return ("kit", [])
    ids = pieces_in_title(title)
    if ids:
        foreign = [i for i in ids if i not in plan_ids]
        return ("fuera", [f"nombra {', '.join(foreign)}, que el plan no tiene"]) if foreign else ("pieza", ids)
    if is_bot(pr):
        return ("bot", [])
    return ("fuera", ["sin pieza"])


def load_data(paths):
    out = []
    for r in paths:
        try:
            d = json.loads(pathlib.Path(r).read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise S.Failure(f"no se pueden leer los datos de {r}: {e}")
        for x in (d if isinstance(d, list) else [d]):
            if not isinstance(x, dict) or not x.get("repo"):
                raise S.Failure(f"{r} no es la salida de collect_github.py")
            out.append(x)
    return out


def rule(rules, kind):
    return next((r for r in rules or [] if isinstance(r, dict) and r.get("type") == kind), None)


def checks(rules):
    r = [x for x in rules or [] if isinstance(x, dict) and x.get("type") == "required_status_checks"]
    return [c.get("context") if isinstance(c, dict) else c for x in r
            for c in (x.get("parameters") or {}).get("required_status_checks") or []]


def without_classic(d, what, checks=False):
    """If the classic protection could not be read, what the rulesets do not prove stays «sin comprobar»: it may be the one
    that meets it. None if it was read (or there is none), and with checks, also if its required checks were read."""
    if d.get("clasica") not in ("sin leer", "solo checks") or (checks and d.get("clasica") == "solo checks"):
        return None
    return UNCHECKED, f"{what}; {d.get('clasica_motivo') or 'la protección clásica no se pudo leer'}, y puede que ella lo exija"


def r1(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    branch = d.get("rama") or "la rama principal"
    pr = rule(d["reglas"], "pull_request")
    if pr is None:
        return without_classic(d, f"los rulesets de {branch} no exigen pull request") or \
            (FAILS, f"la regla de {branch} no exige pull request")
    methods = (pr.get("parameters") or {}).get("allowed_merge_methods")
    aj = d.get("ajustes") or {}
    if methods != ["squash"] and any(aj.get(k) is None for k in ("allow_merge_commit", "allow_squash_merge", "allow_rebase_merge")):
        return UNCHECKED, ("no se leyeron los métodos de unión del repositorio: GitHub los da solo con permiso de escritura en el "
                     "contenido")
    only_squash = methods == ["squash"] or (aj.get("allow_squash_merge") and aj.get("allow_merge_commit") is False
                                            and aj.get("allow_rebase_merge") is False)
    if not only_squash:   # the classic protection does not choose the merge method: no need to read it
        return FAILS, (f"la regla de {branch} exige pull request pero deja unir con "
                           f"{', '.join(methods or ['cualquier método'])} y el repositorio no admite solo squash")
    if d.get("bypass") is None:
        return UNCHECKED, f"la regla de {branch} exige pull request y solo squash; quién se la puede saltar: {d.get('bypass_motivo') or 'sin leer'}"
    if d["bypass"]:
        who = ", ".join(str(b.get("actor_type") or "") + (f" {b.get('actor_id')}" if b.get("actor_id") else "")
                          for b in d["bypass"] if isinstance(b, dict))
        return without_classic(d, f"los rulesets de {branch} se los pueden saltar: {who}") or \
            (FAILS, f"la regla de {branch} exige pull request y solo squash, pero se la pueden saltar: {who}")
    return MEETS, f"la regla de {branch} exige pull request, solo squash, y nadie se la puede saltar"


ONLY_THE_CHECK = "se mira solo que el check sea obligatorio en la regla; que las pruebas pasen lo ven el check y quien une"


def r2(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    branch = d.get("rama") or "la rama principal"
    cs = checks(d["reglas"])
    if any(S.fold(c) == S.fold(S.CHECK) for c in cs):
        return MEETS, f"la regla de {branch} exige los checks: {', '.join(cs)} ({ONLY_THE_CHECK})"
    missing = f"la regla de {branch} exige {('los checks: ' + ', '.join(cs)) if cs else 'ningún check'}; falta «{S.CHECK}»"
    return without_classic(d, missing, checks=True) or (FAILS, f"{missing} ({ONLY_THE_CHECK})")


def r3(d):
    if d.get("reglas") is None:
        return UNCHECKED, d.get("reglas_motivo") or "no se pudo leer la regla de la rama principal"
    cs = checks(d["reglas"])
    s = [c for c in cs if SECRETS.search(S.fold(c))]
    if s:
        return MEETS, f"el control de secretos es obligatorio: {', '.join(s)}"
    missing = f"ningún check obligatorio es de secretos ({', '.join(cs) or 'no hay checks obligatorios'})"
    m = SECRETS.search(S.fold(d.get("como_se_prueba") or ""))
    if cs and m:   # «Cómo se prueba» names the secrets, and no check carries that name: they may run inside another
        return UNCHECKED, f"{missing}; «Cómo se prueba» del CLAUDE.md dice «{m.group(0)}», y puede que corra dentro de otro check"
    no_claude = d.get("como_se_prueba_motivo") or ""
    if cs and d.get("como_se_prueba") is None and no_claude and no_claude != "el repositorio no tiene CLAUDE.md":
        return UNCHECKED, f"{missing}; {no_claude}, que diría si corren dentro de otro check"
    return without_classic(d, missing, checks=True) or (FAILS, missing)


def r6(d, ids):
    since = d.get("desde") or "la última auditoría"
    if not (d.get("completo") or {}).get("prs"):
        m = (d.get("completo_motivo") or {}).get("prs") or "no se leyó entera"
        return UNCHECKED, f"la lista de pull requests desde {since} {m}: puede faltar alguno"
    c = control_of(d)
    bad = []
    for p in d.get("prs") or []:
        if not p.get("merged_at"):
            continue
        kind, what = classify(p, ids, c)
        if kind == "fuera" and (what[0] == "sin pieza" or what[0].startswith("«Kit · »")):
            bad.append(f"#{p['number']} «{p.get('title')}» ({what[0]})")
    if bad:
        return FAILS, f"unidos desde {since} sin el identificador de su pieza: {'; '.join(bad)}"
    return MEETS, f"todos los pull requests unidos desde {since} empiezan por su pieza, «Escenarios · » o «Kit · », son reversiones o de bots"


def pl1(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (FAILS if "cuenta personal" in m else UNCHECKED), m
    if o.get("dos_pasos") is None:
        return UNCHECKED, (f"la organización {o.get('login')} no deja ver si pide verificación en dos pasos: hace falta "
                     "el token de quien la administra")
    if o.get("dos_pasos") is False:
        return FAILS, f"la organización {o.get('login')} no pide verificación en dos pasos"
    plan = o.get("plan")
    if not plan:
        return UNCHECKED, f"la organización {o.get('login')} pide verificación en dos pasos; su plan no se deja ver"
    if S.fold(plan) == "free":
        return FAILS, f"la organización {o.get('login')} pide verificación en dos pasos, pero su plan (free) no permite reglas en repositorios privados"
    return MEETS, f"la organización {o.get('login')} pide verificación en dos pasos y su plan es {plan}"


def pl2(d):
    o = d.get("organizacion")
    if o is None:
        m = d.get("organizacion_motivo") or "no se pudo leer la organización"
        return (FAILS if "cuenta personal" in m else UNCHECKED), m
    ps = [p for p in o.get("propietarios") or [] if p]
    if len(ps) >= 2:
        return MEETS, f"administran la organización {o.get('login')}: {', '.join(ps)}"
    if not o.get("propietarios_completo", True):
        return UNCHECKED, f"la lista de propietarios de {o.get('login')} llegó al límite"
    if o.get("dos_pasos") is None:   # without the owner's data, GitHub may not show the hidden owners
        return UNCHECKED, (f"se ven como propietarios de {o.get('login')} solo {', '.join(ps) or 'nadie'}, y puede haber ocultos: "
                     "hace falta el token de quien la administra")
    return FAILS, f"administra la organización {o.get('login')} solo {', '.join(ps) or 'nadie que se vea'}"


# ---------- the configuration ----------
def tables(text):
    """[(header line, [line number of each PL*/R* row])] of the file's tables."""
    out, lines = [], text.split("\n")
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            rows = [n for n in range(i + 2, j) if ROW.match(lines[n])]
            if rows:
                out.append((i, rows))
            i = j
        else:
            i += 1
    return out


def cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]


def column(headers, repo, n_repos):
    """A repository's column in the repositories table: the one that names it; with only one, the last."""
    c = [S.fold(t.strip("`[] ")) for t in headers]
    if S.fold(repo) in c:
        return c.index(S.fold(repo))
    return len(headers) - 1 if n_repos == 1 and len(headers) > 3 else None


def propose(root, project, data):
    sec = S.section(root, project)
    try:
        plan, _ = S.load_plan(root, sec)
        ids = [p["id"] for p in plan["piezas"]]
    except S.Failure:
        ids = []
    repos = sec.repositories or [d.get("repo") for d in data]
    by_repo = {str(d.get("repo") or "").lower(): d for d in data}
    several = len(repos) > 1
    rows = {}   # name in the JSON: (row, repo or None, state, evidence)
    for repo in repos:
        d = by_repo.get(str(repo).lower())
        for f, fn in (("R1", r1), ("R2", r2), ("R3", r3), ("R6", lambda x: r6(x, ids))):
            if d is None:
                e = (UNCHECKED, "no se recogió con collect_github.py --auditoria")
            elif not d.get("acceso"):
                e = (UNCHECKED, d.get("motivo") or "sin acceso al repositorio")
            else:
                e = fn(d)
            rows[f"{f} · {repo}" if several else f] = (f, repo, e[0], e[1])
    org = next((d for d in data if d.get("acceso") and (d.get("organizacion") or "cuenta personal" in (d.get("organizacion_motivo") or ""))), None) \
        or next((d for d in data if d.get("acceso")), None)
    for f, fn in (("PL1", pl1), ("PL2", pl2)):
        if org is None:
            e = (UNCHECKED, "no se pudo leer ningún repositorio")
        elif "organizacion" not in org:
            e = (UNCHECKED, "los datos no son de collect_github.py --auditoria")
        else:
            e = fn(org)
        rows[f] = (f, None, e[0], e[1])
    return sec, rows, repos


def config_files(sec):
    """[(what, path)] of the section's lines that have one, and [key] of those that do not."""
    out, missing_keys = [], []
    for k, what in ((S.PLATFORM, "plataforma"), (S.REPOSITORY_CONFIG, "repositorios")):
        r = S.section_path(sec, k)
        (out.append((what, r)) if r else missing_keys.append(k))
    return out, missing_keys


def read_config(root, sec):
    """{path: text} of the configuration files that can be read, and [(path, why)] of those that cannot."""
    texts, bad = {}, []
    for _, rel in config_files(sec)[0]:
        if rel in texts:
            continue
        try:
            t = S.read(S.in_root(root, rel))
        except S.Failure as e:
            t, why = None, str(e)
        else:
            why = "no se puede leer"
        if t is None:
            bad.append((rel, why))
        else:
            texts[rel] = t
    return texts, bad


def locate(sec, texts, rows, repos):
    """Where each proposed row goes: {name: (path, line number, column, current cell)}, and {name: why not}."""
    whats = {}
    for what, rel in config_files(sec)[0]:
        whats.setdefault(rel, set()).add(what)
    where, reason = {}, {}
    for rel, text in texts.items():
        lines = text.split("\n")
        for i_head, ns in tables(text):
            headers = cells(lines[i_head])
            for n in ns:
                c = cells(lines[n])
                for k, (row, repo, _, _) in rows.items():
                    if c[0] != row or k in where:
                        continue
                    if row.startswith("PL") and "plataforma" in whats[rel]:
                        where[k] = (rel, n, len(c) - 1, c[-1])
                    elif row.startswith("R") and "repositorios" in whats[rel]:
                        col = column(headers, repo, len(repos))
                        if col is not None and col < len(c):
                            where[k] = (rel, n, col, c[col])
                        else:
                            reason[k] = f"la tabla de {rel} no tiene la columna de {repo}"
    for k, (row, _, _, _) in rows.items():
        if k not in where and k not in reason:
            reason[k] = (f"{', '.join(texts)} no {'tienen' if len(texts) > 1 else 'tiene'} la fila {row}" if texts
                         else "no hay archivo de configuración que leer")
    return where, reason


def without_api(texts, proposed):
    seen, out = set(), []
    for text in texts.values():
        for l in text.split("\n"):
            m = ROW.match(l)
            if m and m.group(1) not in proposed and m.group(1) not in seen:
                seen.add(m.group(1))
                out.append(m.group(1))
    return out if texts else list(NO_API)


def untouchable(cell):
    return any(S.fold(cell).startswith(x) for x in UNTOUCHABLE)


def write(root, rows, where, today_):
    """Puts «<estado> · today» in the proposed rows that can be written (not the «sin comprobar» ones nor those that say
    «excepción» or «no aplica») and «actualizado:» to today, one write per file. Returns the rows written."""
    written, by_file = [], {}
    for k, (row, repo, state, _) in rows.items():
        if k not in where or state == UNCHECKED or untouchable(where[k][3]):
            continue
        rel, n, col, _ = where[k]
        by_file.setdefault(rel, []).append((n, col, f"{state} · {today_}", k))
    for rel, changes in by_file.items():
        p = S.in_root(root, rel)
        text = S.read(p)
        lines = text.split("\n")
        for n, col, value, k in changes:
            c = cells(lines[n])
            c[col] = value
            lines[n] = "| " + " | ".join(c) + " |"
            written.append(k)
        out = "\n".join(lines)
        if out.startswith("---"):
            out = re.sub(r"^(actualizado:\s*).*$", lambda m: m.group(1) + today_, out, count=1, flags=re.M)
        if out != text:
            tmp = p.with_name(p.name + ".tmp")
            tmp.write_text(out, encoding="utf-8")
            tmp.replace(p)
    return written


def proposal_text(rows, where, reason, missing_keys, written, write_, warnings):
    L = ["Auditoría de la configuración: lo que GitHub deja ver, con su evidencia y el estado que tiene ahora cada fila.", ""]
    for k, (_, _, state, ev) in rows.items():
        now = f"ahora «{where[k][3] or 'vacía'}»" if k in where else "sin fila donde escribirla"
        touched = "; sin tocar: " + where[k][3].split("·")[0].strip() if k in where and untouchable(where[k][3]) else ""
        L.append(f"- {k}: {state} ({now}{touched}). {ev[:1].upper() + ev[1:]}.")
    L += ["", "La API no ve, y lo comprueba quien administra: " + (", ".join(missing_keys) if missing_keys else "nada más") + "."]
    L += warnings
    not_written = [f"{k} ({reason[k]})" for k in rows if k not in where]
    if write_:
        L.append(f"Escrito con la fecha de hoy: {', '.join(written) or 'nada'}; lo «sin comprobar» y lo que dice «excepción» "
                 "o «no aplica» se queda como estaba.")
        if not_written:
            L.append(f"No se escribió, porque no hay dónde: {'; '.join(not_written)}.")
    else:
        L.append("No se escribió nada: con el sí de quien acepta, se escribe con --escribir.")
        if not_written:
            L.append(f"Con --escribir no se podría escribir: {'; '.join(not_written)}.")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Propone el estado de la configuración con lo que GitHub deja ver.")
    ap.add_argument("raiz")
    ap.add_argument("proyecto")
    ap.add_argument("--datos", action="append", default=[], required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--escribir", action="store_true")
    a = ap.parse_args(argv)
    root = pathlib.Path(a.raiz)
    try:
        data = load_data(a.datos)
        sec, rows, repos = propose(root, a.proyecto.strip("/"), data)
        _, missing_lines = config_files(sec)
        texts, bad = read_config(root, sec)
        warnings = [f"La sección dice «{k}: {sec.paths.get(k) or 'nada'}»: la propuesta no enseña el estado de ahora de esas filas."
                  for k in missing_lines] + [f"{rel}: {why}." for rel, why in bad]
        if a.escribir and (missing_lines or bad):
            raise S.Failure("con --escribir hace falta la configuración: " + " ".join(warnings))
        where, reason = locate(sec, texts, rows, repos)
        written = write(root, rows, where, S.today(root)) if a.escribir else []
        missing_keys = without_api(texts, PLATFORM_ROWS + REPOSITORY_ROWS)
    except S.Failure as e:
        sys.stderr.write(f"audit.py: {e}\n")
        return 2
    if a.json:
        sys.stdout.write(json.dumps({"filas": {k: {"estado": v[2], "evidencia": v[3], "actual": where[k][3] if k in where else None}
                                               for k, v in rows.items()},
                                     "sin_api": missing_keys, "escrita": bool(written),
                                     "sin_tocar": [k for k in rows if k in where and untouchable(where[k][3])],
                                     "no_escritas": {k: reason[k] for k in rows if k not in where}}, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write(proposal_text(rows, where, reason, missing_keys, written, a.escribir, warnings))
    return 3 if any(v[2] == UNCHECKED for v in rows.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
