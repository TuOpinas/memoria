#!/usr/bin/env python3
"""P35 · Repositories connected only for whoever builds (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-27, in the plan).

- Whoever builds gets write access. Dado a development project whose «Construye» names the account that opens it,
  Cuando the session opens, Entonces the opening asks to connect each repository with write access, as today.
- Anyone else gets nothing at opening. Dado an account named only in «Acepta» or «Audita», or in no role, Cuando the
  session opens, Entonces the opening connects no repository, and says that if what is asked needs the code it connects
  it read-only. Changed by P69: whoever accepts or audits is told to connect with write for a follow-up or an audit,
  only when asked and saying that it only reads; nothing is still connected at opening.
- Several builders. Dado «Construye» with two people, Cuando either of them opens the session, Entonces that account
  gets write access.
- A builder without an account is found by name. Dado «Construye» with a name and no account, and that name with its
  account in «Quién es quién» of `guia.md`, Cuando that account opens the session, Entonces it gets write access; if the
  name is not in «Quién es quién», no account gets it and the opening says why.

Through the session opening (plugins/decisionbits-local/skills/session/open.py) with --cuenta, on P05_readers.py's
sample root written in a temporary folder, as P23, and what it prints in its «=== RESPONSE» section. That the session
really connects the repositories, and with which permission, is left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P35_write_only_for_the_builder.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root, one copy; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
PORTAL = "ventas/portal"
PROYECTO_MD, GUIA = "ventas/portal/proyecto.md", "guia.md"
REPOSITORY = "muestra/portal"
WRITE, READ = "with write access", "only to read"
WORD = "write"   # for whoever does not build, the RESPONSE does not say it in any form
# P69: whoever accepts or audits in the sample root (Marta and Pablo); the follow-up and the audit connect with write
FOLLOW_UP_WITH_WRITE = {"marta@muestra.mx", "pablo@muestra.mx"}

ANA, MARTA, PABLO, LUIS = "ana@muestra.mx", "marta@muestra.mx", "pablo@muestra.mx", "luis@muestra.mx"
OTHER = "otra@muestra.mx"   # in nobody's «Quién es quién» and in no role

# «Quién es quién» with four people with an account (Luis, who has none in the sample, gets one)
WHO = ("- Ana Pérez · ana@muestra.mx\n- Luis Gómez · sin cuenta\n",
       "- Ana Pérez · ana@muestra.mx\n- Luis Gómez · luis@muestra.mx\n- Marta Ruiz · marta@muestra.mx\n"
       "- Pablo Díaz · pablo@muestra.mx\n")
# The roles: Marta accepts, Pablo audits, Ana builds and administers
ROLES = [(PROYECTO_MD, "Acepta: Ana Pérez (ana@muestra.mx)\n", "Acepta: Marta Ruiz (marta@muestra.mx)\n"),
         (PROYECTO_MD, "Audita: Ana Pérez (ana@muestra.mx)\n", "Audita: Pablo Díaz (pablo@muestra.mx)\n")]
BASE = [(GUIA,) + WHO] + ROLES
BUILDS = "Construye: Ana Pérez (ana@muestra.mx)\n"


def builds(line):
    """The change that puts another «Construye:» line."""
    return (PROYECTO_MD, BUILDS, f"Construye: {line}\n")


def open_session(account, changes=()):
    """Writes MUESTRA in a temporary folder, makes the changes (path, text that is there once, new text) and opens the
    portal's session with that account, from the repository's root. Returns (exit code, output)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p35-"))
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
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), PORTAL, "--cuenta", account], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    return r.returncode, r.stdout


def response(account, changes, problems):
    """The text of the opening's «=== RESPONSE…» section with that account; None (with the reason) if there is none."""
    rc, output = open_session(account, changes)
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"with {account}, the opening exited with {rc}, not with 0: {' | '.join(last)}")
        return None
    inside, out = False, []
    for l in output.splitlines():
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith("=== RESPONSE")
            continue
        if inside:
            out.append(l)
    if not inside:
        problems.append(f"with {account}, the opening printed no «=== RESPONSE» section")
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


def with_write(account, changes, problems):
    """The opening asks, in a step that names the repository, to connect it with write access before working, as today."""
    text = response(account, changes, problems)
    if text is None:
        return
    all_steps = steps(text)
    with_repo = [p for p in all_steps if REPOSITORY in p]
    if not with_repo:
        problems.append(f"with {account}, no step of the RESPONSE names «{REPOSITORY}»: "
                        f"steps = {json.dumps(all_steps, ensure_ascii=False)[:400]}")
    elif not any(WRITE in p.lower() and "before working" in p.lower() for p in with_repo):
        problems.append(f"with {account}, the step that names «{REPOSITORY}» does not ask to connect it «{WRITE}» «before "
                        f"working»: {json.dumps(with_repo[0], ensure_ascii=False)[:400]}")


def without_write(account, changes, problems):
    """The opening asks to connect nothing with write access: no line of the RESPONSE says «write», in any form («with
    write access», «write access», not even to say no). Returns the RESPONSE's text (or None)."""
    text = response(account, changes, problems)
    if text is None:
        return None
    if not steps(text):
        problems.append(f"with {account}, the RESPONSE has no numbered steps: there is no opening to judge")
    for l in text.splitlines():
        # P69 (the decision of 2026-12-02 that widens #2026-12-02-3): whoever accepts or audits connects with write for a
        # follow-up or an audit, only when asked and saying that it only reads. That one sentence is set aside; the
        # word anywhere else, and with an account in no role anywhere at all, still fails
        if account.lower() in FOLLOW_UP_WITH_WRITE:
            l = re.sub(r"If what is asked is the follow-up or the audit[^.]*?only reads:[^.]*\.", "", l)
        if WORD in l.lower():
            problems.append(f"with {account}, who does not build, the RESPONSE says «{WORD}»: {l.strip()[:300]}")
    return text


def read_only(account, text, problems):
    """A step of the RESPONSE says that, if the code is needed, it is connected «only to read»."""
    if text is not None and not any(READ in p.lower() for p in steps(text)):
        problems.append(f"with {account}, no step of the RESPONSE says «{READ}»: "
                        f"steps = {json.dumps(steps(text), ensure_ascii=False)[:400]}")


def scenarios(inf):
    # 1 · Whoever builds gets write access: Ana, in «Construye» with her e-mail, opens the session. Added: the same
    #     project opened by Marta, who only accepts, does not get it (without that the row would pass today, when
    #     everyone gets it)
    problems = []
    with_write(ANA, BASE, problems)
    without_write(MARTA, BASE, problems)
    inf.escenario("Whoever builds gets write access", problems)

    # 2 · Anyone else gets nothing at opening: Marta (only «Acepta»), Pablo (only «Audita») and an account in no role.
    #     No line of the RESPONSE says «write», and a step says that, if the code is needed, it is connected
    #     «only to read»
    for account, what in ((MARTA, "only in Acepta"), (PABLO, "only in Audita"), (OTHER, "in no role")):
        problems = []
        text = without_write(account, BASE, problems)
        read_only(account, text, problems)
        inf.escenario(f"Anyone else gets nothing at opening ({what})", problems)

    # 3 · Several builders: «Construye» with Ana and Marta, separated by « · ». Each gets write access
    problems = []
    two = BASE + [builds("Ana Pérez (ana@muestra.mx) · Marta Ruiz (marta@muestra.mx)")]
    for account in (ANA, MARTA):
        with_write(account, two, problems)
    inf.escenario("Several builders", problems)

    # 4 · A builder without an account is found by name: «Construye: Luis Gómez», and Luis with his account in
    #     «Quién es quién». Luis gets write access; Ana (who administers) does not
    problems = []
    by_name = BASE + [builds("Luis Gómez")]
    with_write(LUIS, by_name, problems)
    without_write(ANA, by_name, problems)
    inf.escenario("A builder without an account is found by name", problems)

    #     … and if the name is not in «Quién es quién» («Construye: Rosa Vidal»), no account gets write access and the
    #     opening says why: it names Rosa Vidal and «Quién es quién»
    problems = []
    outside = BASE + [builds("Rosa Vidal")]
    for account in (ANA, MARTA, LUIS, OTHER):
        text = without_write(account, outside, problems)
        if text is not None:
            for f in ("Rosa Vidal", "Quién es quién"):
                if f.lower() not in text.lower():
                    problems.append(f"with {account}, the RESPONSE does not say why nobody gets write access: it does not name «{f}»")
    inf.escenario("A builder without an account is found by name (the name is not in «Quién es quién»)", problems)


flow.principal("P35", scenarios)
