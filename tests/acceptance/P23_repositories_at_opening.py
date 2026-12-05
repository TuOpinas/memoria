#!/usr/bin/env python3
"""P23 · Opening connects the repositories (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

- The opening names the repositories to connect. Given a development project with «Repositorios: org/repo», When its
  session opens, Then the opening's answer tells the session to connect each one with write access before working.
- A repository that cannot be connected is said. Given a repository the session cannot connect, When the session opens,
  Then the answer says so in one line with the reason, and the session goes on.
- Nothing is said in other projects. Given a project without the «Desarrollo» section, When its session opens, Then
  the opening says nothing about repositories.

Through the session opening (plugins/decisionbits-local/skills/session/open.py) on P05_readers.py's sample root
(MUESTRA), written in a temporary folder, and what it prints in its «=== RESPONSE» section. That the session really
connects the repositories is left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P23_repositories_at_opening.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root, one single copy; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
ACCOUNT = "ana@muestra.mx"
PORTAL, CAMPAIGN = "ventas/portal", "ventas/campana"   # with the «## Desarrollo» section and without it
PROJECT_MD = "ventas/portal/proyecto.md"
ONE_REPO = "Repositorios: muestra/portal\n"
TWO_REPOS = "Repositorios: muestra/portal · muestra/api\n"


def open_session(project, changes=()):
    """Writes MUESTRA in a temporary folder, makes the changes to it (path, text that is there exactly once, new text)
    and opens the project's session with the plugin's opening, from the repository root. Returns (exit code, output)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p23-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in MUESTRA.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    for path, old, new in changes:
        p = root / path
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old.strip()[:60]}» exactly once")
        p.write_text(text.replace(old, new), encoding="utf-8")
    # no limit of its own: run.py sets it, which cuts the whole run and counts it as not run (2), not as failed
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), project, "--cuenta", ACCOUNT], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    return r.returncode, r.stdout


def response(rc, output, problems):
    """The text of the «=== RESPONSE…» section, up to the next «=== » or the end; None (with the reason) if there is none."""
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"the opening exited with {rc}, not 0: {' | '.join(last)}")
        return None
    lines, inside, out = output.splitlines(), False, []
    for l in lines:
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith("=== RESPONSE")
            continue
        if inside:
            out.append(l)
    if not inside:
        problems.append("the opening printed no «=== RESPONSE» section")
        return None
    return "\n".join(out)


def steps(text):
    """The RESPONSE's numbered steps: each from its «N. » line up to the next one or the end."""
    out = []
    for l in text.splitlines():
        if re.match(r"^\s*\d+\.\s", l):
            out.append(l.strip())
        elif out and l.strip():
            out[-1] += "\n" + l.strip()
    return out


def step_naming(text, repos, problems):
    """The RESPONSE's step that names every repository, as it is; None (with the reason) if there is none."""
    every = steps(text)
    if not every:
        problems.append("the RESPONSE has no numbered steps («1. …»)")
        return None
    with_all = [p for p in every if all(r in p for r in repos)]
    if not with_all:
        problems.append(f"no step of the RESPONSE names {' and '.join('«' + r + '»' for r in repos)}"
                        + (" in the same step" if len(repos) > 1 else "")
                        + f": steps = {json.dumps(every, ensure_ascii=False)}")
        return None
    return with_all[0]


def contains(problems, step, *phrases):
    for f in phrases:
        if f.lower() not in step.lower():
            problems.append(f"the step that names the repositories does not say «{f}»: {json.dumps(step, ensure_ascii=False)}")


def scenarios(rep):
    # 1 · The opening names the repositories to connect: the portal, with «Repositorios: muestra/portal»
    problems = []
    text = response(*open_session(PORTAL), problems)
    if text is not None:
        step = step_naming(text, ["muestra/portal"], problems)
        if step is not None:
            contains(problems, step, "with write access", "before working")
    rep.escenario("The opening names the repositories to connect", problems)

    #     … and each one: with two repositories, both in the same step
    problems = []
    text = response(*open_session(PORTAL, [(PROJECT_MD, ONE_REPO, TWO_REPOS)]), problems)
    if text is not None:
        step = step_naming(text, ["muestra/portal", "muestra/api"], problems)
        if step is not None:
            contains(problems, step, "with write access", "before working")
    rep.escenario("The opening names the repositories to connect (two repositories)", problems)

    # 2 · A repository that cannot be connected is said: the same step asks to say so in one line with the reason, and go on
    problems = []
    text = response(*open_session(PORTAL), problems)
    if text is not None:
        step = step_naming(text, ["muestra/portal"], problems)
        if step is not None:
            contains(problems, step, "one line", "reason", "go on")
    rep.escenario("A repository that cannot be connected is said", problems)

    # 3 · Nothing is said in other projects: the campaign, without «## Desarrollo». That there is a RESPONSE with steps,
    #     so that it does not pass by saying nothing at all
    problems = []
    rc, output = open_session(CAMPAIGN)
    text = response(rc, output, problems)
    if text is not None:
        if not steps(text):
            problems.append("the campaign's RESPONSE has no numbered steps: there is no opening to judge")
        # the whole opening, not only the RESPONSE: the scenario says it says nothing
        for l in output.splitlines():
            for f in ("repositor", "with write access"):
                if f in l.lower():
                    problems.append(f"the opening of the campaign, which has no «Desarrollo», says «{f}»: {l.strip()[:200]}")
    rep.escenario("Nothing is said in other projects", problems)


flow.principal("P23", scenarios)
