#!/usr/bin/env python3
"""P31 · The kit set up, or said (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- The opening asks to check the repository. Dado a development project with «Repositorios: org/repo», Cuando its
  session opens, Entonces the opening's answer tells the session to check, in each repository it connects, the kit's
  rules, the control and its runner, and to say in one line what is missing.
- Nothing is said in other projects. Dado a project without the «Desarrollo» section, Cuando its session opens, Entonces
  the opening says nothing about it.

As P23: the session opening (plugins/decisionbits-local/skills/session/open.py) on P05_readers.py's sample root
(MUESTRA), written in a temporary folder, and what it prints in its «=== RESPONSE» section. That the session really
checks the repository is left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P31_kit_set_up.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
ACCOUNT = "ana@muestra.mx"
PORTAL, CAMPAIGN = "ventas/portal", "ventas/campana"   # with the «## Desarrollo» section and without it
REPOSITORY = "muestra/portal"                          # the portal's «Repositorios:» one in the sample
ASKS = ("check", "CLAUDE.md", "control", "runner", "one line", "missing")
EXACT = ("CLAUDE.md",)                                 # looked for with their capitals; the others, case-insensitive
DOES_NOT_SAY = ("runner", "tests control")


def open_session(project):
    """Writes MUESTRA in a temporary folder and opens the project's session with the plugin's opening, from the
    repository's root. Returns (exit code, output)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p31-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in MUESTRA.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    # no limit of its own: run.py sets it, which cuts the whole run and counts it as not run (2), not as failed
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), project, "--cuenta", ACCOUNT], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    return r.returncode, r.stdout


def response(rc, output, problems):
    """The text of the «=== RESPONSE…» section, up to the next «=== » or the end; None (with the reason) if there is none."""
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"the opening exited with {rc}, not with 0: {' | '.join(last)}")
        return None
    inside, seen, out = False, False, []
    for l in output.splitlines():
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith("=== RESPONSE")
            seen = seen or inside
            continue
        if inside:
            out.append(l)
    if not seen:
        problems.append("the opening printed no «=== RESPONSE» section")
        return None
    return "\n".join(out)


def steps(text):
    """The RESPONSE's numbered steps: each from its «N. » line up to the next or the end."""
    out = []
    for l in text.splitlines():
        if re.match(r"^\s*\d+\.\s", l):
            out.append(l.strip())
        elif out and l.strip():
            out[-1] += "\n" + l.strip()
    return out


def missing_in(step):
    return [f for f in ASKS if (f not in step if f in EXACT else f.lower() not in step.lower())]


def scenarios(inf):
    # 1 · The opening asks to check the repository: the step that names the repositories, or one next to it, asks to
    #     check the kit's rules (CLAUDE.md), the control and its runner, and to say in one line what is missing
    problems = []
    text = response(*open_session(PORTAL), problems)
    if text is not None:
        all_steps = steps(text)
        where = [i for i, p in enumerate(all_steps) if REPOSITORY in p]
        if not where:
            problems.append(f"no step of the RESPONSE names «{REPOSITORY}»: steps = {json.dumps(all_steps, ensure_ascii=False)}")
        else:
            i = where[0]
            near = [all_steps[k] for k in (i, i - 1, i + 1) if 0 <= k < len(all_steps)]
            if not any(not missing_in(p) for p in near):
                problems.append(f"neither the step that names «{REPOSITORY}» nor one next to it says all it asks to check; "
                                f"the step that names it lacks {', '.join('«' + f + '»' for f in missing_in(all_steps[i]))}: "
                                f"{json.dumps(all_steps[i], ensure_ascii=False)[:300]}")
    inf.escenario("The opening asks to check the repository", problems)

    # 2 · Nothing is said in other projects: the campaign, without «## Desarrollo». That there is a RESPONSE with steps,
    #     so that it does not pass by saying nothing at all
    problems = []
    text = response(*open_session(CAMPAIGN), problems)
    if text is not None:
        if not steps(text):
            problems.append("the campaign's RESPONSE has no numbered steps: there is no opening to judge")
        for f in DOES_NOT_SAY:
            for l in text.splitlines():
                if f in l.lower():
                    problems.append(f"the RESPONSE of the campaign, which has no «Desarrollo», says «{f}»: {l.strip()[:200]}")
    inf.escenario("Nothing is said in other projects", problems)


flow.principal("P31", scenarios)
