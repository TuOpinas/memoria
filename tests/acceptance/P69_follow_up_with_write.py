#!/usr/bin/env python3
"""P69 · The follow-up connects with write (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, decision
decisionbits-product/plugin#2026-12-02-3, which changes P65).

1. (esencial) At the opening of a development project, whoever builds and asks for a follow-up or an audit gets the
   instruction to connect the repository with write and to say in one line that it only reads; a status question or a
   consultation of the code stays on read.
2. When the API refuses because the repository is on read, the follow-up saves nothing (exit 3) and its message says to
   connect the repository with write.
3. With the connection refused and a no from the person, the answer says what it could not read and does not give the
   folder as the pieces' current state (kept from P65).
4. At the opening of a development project, whoever accepts or whoever audits and is not in «Construye» gets the
   instruction to connect the repository with write for a follow-up or an audit, saying in one line that it only reads
   and changing nothing; anything else stays on read, and nothing is connected at opening.

Context: follow_up.py and collect_github.py read only through GitHub's REST API (`gh api`); a cloud session reaches
that API only with the repository connected with credentials, and the connection to read gives only anonymous git: `gh api`
answers «GitHub access to this repository is not enabled for this session».

1, 3 and 4 are tested, as P65 does, through the step of the opening's «=== RESPONSE» (plugins/decisionbits-local/skills/
session/open.py) that names the repository, on P47's sample root with Ana building (4 opening with Marta, who accepts,
with Pablo, who audits, and with Luis, who has no role); 2 by running
plugins/decisionbits-local/skills/development/follow_up.py --save on a sample root (the one of tests/session/
test_follow_up.py, copied) with a fake `gh` first in the PATH that refuses every call as that session does. What goes
beyond the scenarios is marked «Added». What the conversation does with the instruction is left to the verification,
as in P47 and P65. How each scenario is read is in RESUMEN.md.
Usage, from the repository root: python3 -I tests/acceptance/P69_follow_up_with_write.py (0 passes, 1 fails,
2 not set up).
"""
import atexit, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P47_titles import abrir, respuesta, sale_con_0, pasos, flow  # noqa: E402  (the test's helpers, not the piece)

REPO = pathlib.Path(__file__).resolve().parents[2]
DEVELOPMENT = REPO / "plugins" / "decisionbits-local" / "skills" / "development"
FOLLOW_UP = DEVELOPMENT / "follow_up.py"
COLLECT = DEVELOPMENT / "collect_github.py"
SKILL = DEVELOPMENT / "SKILL.md"

# ---------- the opening: P65's sample and roles (Ana builds; Marta accepts, Pablo audits) ----------
PORTAL, REPOSITORY = "ventas/portal", "muestra/portal"
PROJECT_MD, GUIDE = "ventas/portal/proyecto.md", "guia.md"
ANA = "ana@muestra.mx"
MARTA, PABLO, LUIS = "marta@muestra.mx", "pablo@muestra.mx", "luis@muestra.mx"   # accepts, audits, no role
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
         "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
         "- Pablo Díaz · pablo@muestra.mx\n")
BASE = [(GUIDE,) + WHO,
        (PROJECT_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
        (PROJECT_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
WRITE = ("follow-up", "audit", "with write access", "only reads")   # the follow-up and the audit, with write
READ = "only to read"
ONLY_READ = ("status question", "look at the code")                          # what stays on read
COULD_NOT, NOT_CURRENT = "could not be read", "current state"                    # what the no leaves said (from P65)
NOTHING_AT_OPENING = "Do not connect any repository when opening"               # whoever does not build connects nothing at opening
CHANGES_NOTHING = "change nothing"                                           # and what they connect they do not change

# ---------- the follow-up: the fake gh that refuses as a session with the repository on read does ----------
REFUSAL = "gh: GitHub access to this repository is not enabled for this session (HTTP 403)"
GH_REFUSES = f"import sys\nsys.stderr.write({REFUSAL + chr(10)!r})\nsys.exit(1)\n"
ASKS = "con escritura"
FOLLOW_UP_PATH = "ventas/portal/entregables/seguimiento.md"
PREVIOUS = ("---\nestado: vigente\nactualizado: 2026-11-30\n---\n\n# Seguimiento\n\n## 2026-11-30\nPidió: Ana Pérez\n\n"
            "| Pieza | Estado |\n|---|---|\n| P01 | entregada |\n")

# The sample root of tests/session/test_follow_up.py, copied (not imported)
FOLLOW_UP_PROJECT = """---
estado: vigente
actualizado: 2026-11-20
---

# Portal

## Quién participa
Responsable: Ana Pérez

## Desarrollo
Repositorios: muestra/portal

Diseño: ventas/portal/entregables/diseno.md

Prototipos: https://ejemplo.test/prototipo

Acepta: Ana Pérez (ana@muestra.test, @ana)

Construye: Luis Gómez (luis@muestra.test, @luis)
"""

FOLLOW_UP_PLAN = """---
estado: vigente
actualizado: 2026-11-20
---

# Plan

## Fases
| Fase | Qué podrá hacer quién | Versión | Listo cuando |
|---|---|---|---|
| F1 · Catálogo | ver productos | 1.0.0 | se ven |
| F2 · Pedidos | pedir | 1.1.0 | se pide |

## Piezas
| Pieza | Fase | Qué entrega |
|---|---|---|
| P01 · Lista | F1 | la lista |
| P02 · Precios | F1 | los precios |
| P03 · Pedido | F2 | el pedido |
| P04 · Pago | F2 | el pago |

## Hecha cuando
### P01 · Lista
Aprobó: Ana Pérez, 2026-11-10
- **Se ve la lista (esencial)**
  Dado x Cuando y Entonces z

### P03 · Pedido
Aprobó: Ana Pérez, 2026-11-10
- **Se pide**
  Dado x Cuando y Entonces z
"""


def _tmp(prefix):
    d = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
    atexit.register(shutil.rmtree, d, True)
    return d


def follow_up_root(previous=None):
    r = _tmp("aceptacion-p69-") / "raiz"
    (r / "ventas/portal/entregables").mkdir(parents=True)
    (r / "guia.md").write_text("# Muestra\n\nZona horaria: UTC\n", encoding="utf-8")
    (r / "ventas/portal/proyecto.md").write_text(FOLLOW_UP_PROJECT, encoding="utf-8")
    (r / "ventas/portal/entregables/plan.md").write_text(FOLLOW_UP_PLAN, encoding="utf-8")
    (r / "ventas/portal/entregables/diseno.md").write_text("# Diseño\n", encoding="utf-8")
    if previous is not None:
        (r / FOLLOW_UP_PATH).write_text(previous, encoding="utf-8")
    return r


def run(args):
    """Runs a script of the plugin with Python 3 -I from the repository root, with the refusing gh first in the PATH
    and the network closed by a proxy that does not exist (as P07). Returns (code, stdout, stderr)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GH_") and not k.startswith("GITHUB_")
           and k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    b = _tmp("gh-rechaza-")
    (b / "gh").write_text(f"#!{sys.executable} -I\n{GH_REFUSES}", encoding="utf-8")
    (b / "gh").chmod(0o755)
    env["PATH"] = f"{b}{os.pathsep}{env.get('PATH', '')}"
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[k] = "http://127.0.0.1:9"
    try:
        r = subprocess.run([sys.executable, "-I"] + [str(a) for a in args], cwd=str(REPO), env=env,
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                           errors="replace", timeout=120)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return None, "", "took more than 120 seconds"


def short(text, n=500):
    return json.dumps(text or "", ensure_ascii=False)[:n]


# ---------- the opening ----------
def repo_step(problems, account=ANA):
    """The step of the opening's RESPONSE (Ana builds) that names muestra/portal, opened with that account, or None
    with the reason."""
    rc, output = abrir([PORTAL], account, BASE)
    if not sale_con_0(rc, output, f"with {account}", problems):
        return None
    text = respuesta(output, f"with {account}", problems)
    if text is None:
        return None
    hits = [p for p in pasos(text) if REPOSITORY in p]
    if not hits:
        problems.append(f"with {account}, no step of the RESPONSE names «{REPOSITORY}»")
        return None
    return hits[0]


def says(text, phrases, what, problems):
    for f in phrases:
        if f.lower() not in text.lower():
            problems.append(f"{what} does not say «{f}»: {short(text)}")


def clauses(text):
    """The sentences and clauses of the text: cut at «;», at a period followed by a space or the end, and at each line
    break. Colons and commas do not cut."""
    return [c.strip() for c in re.split(r";|\.(?=\s|$)|\n", text) if c.strip()]


def scenarios(inf):
    # 1 · (esencial) The follow-up and the audit, with write; what only asks, on read
    problems = []
    step = repo_step(problems)
    if step is not None:
        says(step, WRITE, "the step that connects the repository", problems)
        says(step, (READ,) + ONLY_READ, "the step that connects the repository", problems)
        to_read = [c for c in clauses(step) if READ in c.lower()]
        with_follow_up = [c for c in to_read if "follow-up" in c.lower()]
        if with_follow_up:
            problems.append(f"the step that connects the repository still puts the follow-up among what it connects "
                             f"«{READ}»: {short(with_follow_up[0], 300)}")
    # Added (beyond the scenarios): the text of the development skill says the same
    skill = SKILL.read_text(encoding="utf-8") if SKILL.is_file() else ""
    paragraph = next((l for l in skill.splitlines() if "follow_up.py" in l and "On request only" in l), "")
    if not paragraph:
        problems.append("(added) development/SKILL.md does not have the follow-up's paragraph («On request only» … "
                         "follow_up.py)")
    else:
        says(paragraph, ("with write", "only reads"), "(added) the follow-up's paragraph of development/SKILL.md",
             problems)
        # «never with write» (what P65 left) also contains «with write»: it must no longer be there
        if "never with write" in paragraph.lower():
            problems.append(f"(added) the follow-up's paragraph of development/SKILL.md still says «never with "
                             f"write»: {short(paragraph, 300)}")
    lines = skill.splitlines()
    i = next((n for n, l in enumerate(lines) if l.strip() == "## The audit"), None)
    if i is None:
        problems.append("(added) development/SKILL.md does not have the section «## The audit»")
    else:
        body = []
        for l in lines[i + 1:]:
            if l.startswith("## "):
                break
            if l.strip():
                body.append(l)
            elif body:
                break
        says("\n".join(body), ("with write",), "(added) the paragraph of «## The audit» of development/SKILL.md",
             problems)
    inf.escenario("A follow-up or an audit connects with write; a status question stays on read (esencial)", problems)

    # 2 · The API refuses because the repository is on read: exits with 3, saves nothing and asks to connect with write
    problems = []
    if not FOLLOW_UP.is_file():
        problems.append(f"follow_up.py is not at {FOLLOW_UP.relative_to(REPO)}")
    else:
        for previous, what in ((None, "without a previous follow-up"), (PREVIOUS, "with a previous follow-up")):
            r = follow_up_root(previous)
            rc, out, err = run([FOLLOW_UP, r, PORTAL, "--asked-by", "Ana Pérez", "--save"])
            f = r / FOLLOW_UP_PATH
            if rc != 3:
                problems.append(f"{what}: follow_up.py exited with {rc}, not with 3: {short((out + err)[-400:], 400)}")
            if previous is None and f.exists():
                problems.append(f"{what}: follow_up.py saved {FOLLOW_UP_PATH}")
            if previous is not None and (not f.is_file() or f.read_text(encoding="utf-8") != previous):
                problems.append(f"{what}: follow_up.py changed {FOLLOW_UP_PATH}")
            if ASKS not in (out + err).lower():
                problems.append(f"{what}: the message of follow_up.py does not say «{ASKS}»: "
                                 f"{short((out + err).strip()[-400:], 400)}")
    # Added (beyond the scenarios): the audit reads the same way, and its reason also asks to connect with write
    if not COLLECT.is_file():
        problems.append(f"(added) collect_github.py is not at {COLLECT.relative_to(REPO)}")
    else:
        rc, out, err = run([COLLECT, REPOSITORY, "--desde", "2026-12-01", "--auditoria"])
        try:
            data = json.loads(out)
        except ValueError:
            data = None
        if rc != 0 or not isinstance(data, dict):
            problems.append(f"(added) collect_github.py --auditoria exited with {rc} without a JSON object: "
                             f"{short((err or out).strip()[-300:], 300)}")
        elif ASKS not in str(data.get("motivo") or "").lower():
            problems.append(f"(added) the «motivo» of collect_github.py --auditoria does not say «{ASKS}»: "
                             f"{short(data.get('motivo'), 300)}")
    inf.escenario("A refused API saves nothing and asks to connect with write", problems)

    # 3 · With the no, what it could not read, and the folder not as the current state (from P65)
    problems = []
    step = repo_step(problems)
    if step is not None:
        says(step, (COULD_NOT, NOT_CURRENT), "the step that connects the repository", problems)
    inf.escenario("A refusal and a no leave the answer honest", problems)

    # 4 · Whoever accepts or audits and does not build: nothing at opening; the follow-up and the audit, with write, changing
    #     nothing; the rest, on read. Whoever has no role does not get the write
    problems = []
    for account, role in ((MARTA, "accepts"), (PABLO, "audits")):
        step = repo_step(problems, account)
        if step is not None:
            says(step, (NOTHING_AT_OPENING,) + WRITE + (CHANGES_NOTHING, READ),
                 f"with {account} ({role}), the step that names the repository", problems)
    step = repo_step(problems, LUIS)
    if step is not None and "with write access" in step.lower():
        problems.append(f"with {LUIS} (no role), the step that names the repository says «with write access»: "
                         f"{short(step)}")
    inf.escenario("Whoever accepts or audits connects with write for a follow-up or an audit", problems)


flow.principal("P69", scenarios)
