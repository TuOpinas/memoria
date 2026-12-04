#!/usr/bin/env python3
"""P29 · Roles that fit any project (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-25, in the plan).

- «Audita: nadie» is not something missing. Dado a «Desarrollo» section with «Audita: nadie», Cuando its session opens,
  Entonces the opening gives no warning about it.
- «Recibe» is optional. Dado a section with no «Recibe» line, and another with one, Cuando each opens, Entonces neither
  warns, and the second reads the person as it reads the other roles.
- The other two still count (2.0.0, P52: «Administra» leaves and «Audita» is optional). Dado a section with «Acepta»
  or «Construye» empty, Cuando its session opens, Entonces the opening warns as today; an empty «Audita» or
  «Administra» does not warn.
- The templates carry the roles. Dado the kit's templates, Cuando a project is set up from them, Entonces the section
  explains the four role lines, and the repository's rules say to stop and ask whoever accepts.

Through two inputs. The session opening (plugins/decisionbits-local/skills/session/open.py) on P05_readers.py's sample
root (MUESTRA), written in a temporary folder with the scenario's changes, and its «Desarrollo:» lines of the
«=== WARNINGS» section. And the section's reader, through packages/context-core's public interface
(context_core.development: development_section and missing_pieces), imported inside each test. The kit's templates
(seccion-desarrollo.md and claude-md.md) are read as text. How each scenario is set up is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P29_roles.py (0 passes, 1 fails, 2 not set up).
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder nor in the plugin's lib/
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
CONTEXT_CORE = REPO / "plugins" / "decisionbits-local" / "lib"   # P58: the package lives in the plugin
TEMPLATES = REPO / "plugins" / "decisionbits-local" / "skills" / "development" / "templates"
ACCOUNT = "ana@muestra.mx"
PORTAL = "ventas/portal"
PROYECTO_MD = "ventas/portal/proyecto.md"
ROLES = ("Acepta", "Audita", "Construye", "Administra")
LINE = {r: f"{r}: Ana Pérez (ana@muestra.mx)\n" for r in ROLES}   # how the sample states each role
RECEIVES = "Recibe: Ana Pérez (ana@muestra.mx)\n"
FOUR = ("Acepta", "Audita", "Construye", "Recibe")   # the four roles since 2.0.0


def change(text, changes, where):
    for old, new in changes:
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {where} does not have «{old.strip()[:60]}» exactly once")
        text = text.replace(old, new)
    return text


def open_session(changes=()):
    """Writes MUESTRA in a temporary folder, changes its ventas/portal/proyecto.md ((text that is there once, new
    text)) and opens the portal's session with the plugin's opening, from the repository's root. Returns (code, output)."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p29-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in MUESTRA.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(change(text, changes, path) if path == PROYECTO_MD else text, encoding="utf-8")
    # no limit of its own: run.py sets it, which cuts the whole run and counts it as not run (2), not as failed
    r = subprocess.run([sys.executable, "-I", str(OPEN), str(root), PORTAL, "--cuenta", ACCOUNT], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace")
    return r.returncode, r.stdout


def development_warnings(rc, output, problems):
    """The «=== WARNINGS» lines that start with «Desarrollo:» (without the bullet); None (with the reason) if there is no section."""
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"the opening exited with {rc}, not with 0: {' | '.join(last)}")
        return None
    inside, seen, out = False, False, []
    for l in output.splitlines():
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith("=== WARNINGS")
            seen = seen or inside
            continue
        if inside:
            t = re.sub(r"^\s*[-*]\s+", "", l).strip()
            if t.startswith("Desarrollo:"):
                out.append(t)
    if not seen:
        problems.append("the opening printed no «=== WARNINGS» section")
        return None
    return out


def reader(text):
    """The section read through context_core's public interface, imported here and not at the top of the file:
    (section, missing pieces). exists(path) is always True: the sample's paths are not judged here."""
    if not (CONTEXT_CORE / "context_core").is_dir():
        raise flow.Montaje(f"the context_core package is not at {CONTEXT_CORE}")
    if str(CONTEXT_CORE) not in sys.path:
        sys.path.insert(0, str(CONTEXT_CORE))
    from context_core.development import development_section, missing_pieces
    s = development_section(text)
    return s, list(missing_pieces(s, lambda path: True))


def section(changes=()):
    return reader(change(MUESTRA[PROYECTO_MD], changes, PROYECTO_MD))


def keys(missing):
    return [getattr(m, "key", None) for m in missing]


def people(items):
    return [(getattr(p, "name", None), getattr(p, "email", None)) for p in (items or [])]


def no_warning(problems, role, missing, warnings):
    if role in keys(missing):
        m = [m for m in missing if getattr(m, "key", None) == role][0]
        problems.append(f"the reader gives «{role}» as a missing piece (reason = {getattr(m, 'reason', None)!r})")
    if warnings is not None:
        for a in warnings:
            if role in a:
                problems.append(f"a warning of the opening names «{role}»: {a[:200]}")


def with_warning(problems, role, missing, warnings):
    if role not in keys(missing):
        problems.append(f"the reader does not give «{role}» as a missing piece: keys = {json.dumps(keys(missing), ensure_ascii=False)}")
    if warnings is not None and not any(role in a for a in warnings):
        problems.append(f"no «Desarrollo:» line of the warnings names «{role}»: {json.dumps(warnings, ensure_ascii=False)}")


def template(name):
    p = TEMPLATES / name
    if not p.is_file():
        raise flow.Montaje(f"the template {p.relative_to(REPO)} is not there")
    return p.read_text(encoding="utf-8")


def example_block(text):
    """The lines of the section template's first code block («```»)."""
    m = re.search(r"^```[^\n]*\n(.*?)^```", text, re.S | re.M)
    return m.group(1).splitlines() if m else []


def role_bullets(text):
    """{role: text of its bullet «- **Role:** …»} of the bullets that follow the «Qué hace cada rol» line."""
    lines = text.splitlines()
    i = next((k for k, l in enumerate(lines) if "Qué hace cada rol" in l or "What each role does" in l), None)
    if i is None:
        return None
    out, started = {}, False
    for l in lines[i + 1:]:
        if not l.strip():
            if started:
                break
            continue
        m = re.match(r"^\s*-\s+\*\*([^*:]+):\*\*(.*)$", l)
        if m:
            started = True
            out[m.group(1).strip()] = m.group(2).strip()
        elif l.lstrip().startswith("-") or not started:
            if started:
                break
        else:   # continuation of the previous bullet
            last = list(out)[-1]
            out[last] += " " + l.strip()
    return out


def scenarios(inf):
    # 1 · «Audita: nadie» is not something missing: neither in the reader (its list of people is [] and it is not
    #     missing) nor in the opening. Any capitals do: «Nadie» and «NADIE» are added rows
    for nobody in ("nadie", "Nadie", "NADIE"):
        changes = [(LINE["Audita"], f"Audita: {nobody}\n")]
        problems = []
        s, missing = section(changes)
        roles = getattr(s, "roles", None)
        if not isinstance(roles, dict) or "Audita" not in roles:
            problems.append(f"the reader does not carry the role «Audita» in s.roles: {roles!r}")
        elif roles["Audita"] != []:
            problems.append(f"with «Audita: {nobody}», s.roles['Audita'] is not [] but "
                            f"{json.dumps(people(roles['Audita']), ensure_ascii=False)}")
        no_warning(problems, "Audita", missing, development_warnings(*open_session(changes), problems))
        inf.escenario(f"«Audita: nadie» is not something missing («Audita: {nobody}»)", problems)

    # 2 · «Recibe» is optional: without the line (the sample as it is) it does not warn; with it neither, and the person
    #     is read as that of the other roles (same name and e-mail as the same person written in «Acepta:», who in the
    #     sample is her)
    problems = []
    s, missing = section()
    no_warning(problems, "Recibe", missing, development_warnings(*open_session(), problems))
    changes = [(LINE["Administra"], LINE["Administra"] + RECEIVES)]
    s, missing = section(changes)
    no_warning(problems, "Recibe", missing, development_warnings(*open_session(changes), problems))
    roles = getattr(s, "roles", None)
    if not isinstance(roles, dict) or "Recibe" not in roles:
        problems.append(f"with «{RECEIVES.strip()}», the reader does not carry «Recibe» in s.roles: keys = "
                        f"{json.dumps(sorted(roles) if isinstance(roles, dict) else roles, ensure_ascii=False)}")
    else:
        expected = people((roles.get("Acepta") or [])[:1])
        if not expected or expected[0][0] != "Ana Pérez":
            raise flow.Montaje(f"the sample does not read «Acepta» as Ana Pérez: {expected!r}")
        if people(roles["Recibe"]) != expected:
            problems.append(f"s.roles['Recibe'] is {json.dumps(people(roles['Recibe']), ensure_ascii=False)}, and the "
                            f"same person in «Acepta» reads {json.dumps(expected, ensure_ascii=False)}")
    inf.escenario("«Recibe» is optional", problems)

    # 3 · The other two still count: each with its line empty warns, in the reader and in the opening. Since 2.0.0
    #     (P52) an empty «Audita» does not warn (it is optional) nor «Administra» (it leaves the section)
    for role in ("Acepta", "Construye"):
        changes = [(LINE[role], f"{role}:\n")]
        problems = []
        s, missing = section(changes)
        with_warning(problems, role, missing, development_warnings(*open_session(changes), problems))
        inf.escenario(f"The other two still count («{role}» empty)", problems)
    for role in ("Audita", "Administra"):
        changes = [(LINE[role], f"{role}:\n")]
        problems = []
        s, missing = section(changes)
        no_warning(problems, role, missing, development_warnings(*open_session(changes), problems))
        inf.escenario(f"An empty «{role}» does not warn", problems)

    # 4 · The templates carry the roles: the section explains the four role lines and the repository's rules say to
    #     stop and ask whoever accepts (since 2.0.0, the template is in English)
    problems = []
    sec = template("development-section.md")
    example = example_block(sec)
    if not example:
        problems.append("seccion-desarrollo.md has no example block («```»)")
    for role in FOUR:
        if example and not any(l.startswith(role + ":") for l in example):
            problems.append(f"seccion-desarrollo.md's example block has no «{role}:» line")
    bullets = role_bullets(sec)
    if bullets is None:
        problems.append("seccion-desarrollo.md has no «What each role does»")
        bullets = {}
    for role in FOUR:
        if role not in bullets:
            problems.append(f"under «What each role does» there is no «- **{role}:**» bullet (there are: {', '.join(bullets) or 'none'})")
        elif not bullets[role].strip():
            problems.append(f"the «- **{role}:**» bullet of «What each role does» has no text after the name")
    if "Audita" in bullets:
        a = bullets["Audita"].lower()
        if "nadie" not in a:
            problems.append(f"Audita's bullet does not say «nadie»: {bullets['Audita'][:200]}")
        for f in ("da el sí", "decide en los puntos de control", "merges", "decides at the checkpoints"):
            if f in a:
                problems.append(f"Audita's bullet still says «{f}»")
    if "Acepta" in bullets:
        for f in ("checkpoints", "merging is the yes"):
            if f not in bullets["Acepta"].lower():
                problems.append(f"Acepta's bullet does not say «{f}»: {bullets['Acepta'][:200]}")
    cmd = template("claude-md.md").lower()
    # 2.0.0: the template is rewritten in English (shared-memory/plugin-memoria#2026-12-01-8); the role is the same
    if "ask whoever accepts" not in cmd:
        problems.append("claude-md.md does not say «ask whoever accepts»")
    if "ask whoever audits" in cmd or "pregunta a quien audita" in cmd:
        problems.append("claude-md.md still says «ask whoever audits»")
    inf.escenario("The templates carry the roles", problems)


flow.principal("P29", scenarios)
