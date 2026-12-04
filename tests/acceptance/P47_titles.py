#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: scenarios 4 to 8, the titles at opening (scenarios approved:
Juanjo Jiménez-Alfaro, 2026-11-29, in the plan).

- The list carries the board's title (approved again: shared-memory/plugin-memoria#2026-11-30, Juanjo
  Jiménez-Alfaro, 2026-11-30). Dado a root whose `shared-memory/product-design/proyecto.md` is titled «Platform» and
  `shared-memory/plugin-memoria/proyecto.md` «Plugin», Cuando the complete opening runs without a project, Entonces each
  project's line carries its title as the board shows it beside its folder: «Platform» (`shared-memory/product-design/`);
  the minimal opening opens no proyecto.md, and its answer says that a name the request uses and its list does not have
  is tried as a title with the complete opening.
- The opening finds a project by its title. Dado that root, Cuando the opening runs with «Platform», or «plugin» in
  another case, in place of `area/proyecto`, Entonces it opens `shared-memory/product-design`, or
  `shared-memory/plugin-memoria`, as if given its folder; `area/proyecto` still works as today.
- A title two projects share opens neither. Dado two projects titled «Website» in different areas, Cuando the opening
  runs with «Website», Entonces it opens neither, says the title is in both and names their folders, and asks which one.
- A title no project has. Dado no project titled «Ventas», Cuando the opening runs with «Ventas», Entonces it says
  «Ventas» is not found and asks which project opens, with the list, as it does today with a folder that does not exist.
- A restricted project the account cannot read is not found by its title. Dado a restricted project this account cannot
  read, Cuando the opening lists projects or is given that project's title, Entonces its title is neither shown nor
  matched; its line stays as today, with only its name and its responsible.

Through the session opening (plugins/decisionbits-local/skills/session/open.py) with --cuenta, as P23 and P35, on
P05_readers.py's sample root written in a temporary folder, with an added «shared-memory» area (TITLES, below), and what
it prints: the «=== PROJECTS BY AREA» section, the «=== PROJECT <path>» section and the «=== RESPONSE». That the
conversation says it so is left to the verification: RESUMEN.md says so.
Usage, from the repository's root: python3 -I tests/acceptance/P47_titles.py (0 passes, 1 fails, 2 not set up).
P47_repository_question.py, P65_read_without_write.py and P69_follow_up_with_write.py import from here how the opening
is run and read: abrir, respuesta, sale_con_0 and pasos keep their names because P69 imports them.
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from P05_readers import MUESTRA, flow  # noqa: E402  (the sample root, one copy; flow: Informe, principal and Montaje)

REPO = HERE.parents[1]
OPEN = REPO / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
ANA, LUIS = "ana@muestra.mx", "luis@muestra.mx"   # Ana answers for both areas; Luis collaborates only in shared-memory


# Counts the proyecto.md files the opening opens, as tests/session/test_open.py in «En una raíz migrada, la apertura
# mínima no baja a los proyectos (1.22.1)»: an audit hook on «open» in the same process, which runs open.py with runpy.
# On exit (atexit) it prints the count on a line of its own (READ_MARK), which abrir() separates from the rest; the
# opening's output, its exceptions and its exit code go their way: the code is the subprocess's
READ_MARK = "@@P47-LEIDOS@@ "
COUNT = (
    "import atexit, os, sys, runpy\n"
    "n = [0]\n"
    "def h(ev, args):\n"
    "    if ev == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):\n"
    "        if os.path.basename(os.fsdecode(args[0])) == 'proyecto.md': n[0] += 1\n"
    "sys.addaudithook(h)\n"
    f"atexit.register(lambda: (sys.stdout.write('\\n' + {READ_MARK!r} + str(n[0]) + '\\n'), sys.stdout.flush()))\n"
    "sys.argv = sys.argv[1:]\n"
    "runpy.run_path(sys.argv[0], run_name='__main__')\n")


def abrir(arguments, account, changes=(), sample=None, count=False):
    """Writes the sample (MUESTRA if no other is given) in a temporary folder, makes the changes (path, text that is
    there once, new text) and runs the plugin's opening with those arguments after the root and «--cuenta», from the
    repository's root. Returns (exit code, output); with count=True, (exit code, output, proyecto.md files opened), with
    None in place of the count if the opening did not get to print it."""
    if not OPEN.is_file():
        raise flow.Montaje(f"the session opening is not at {OPEN}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p47-"))
    atexit.register(shutil.rmtree, tmp, True)
    root = tmp / "raiz"
    for path, text in (sample or MUESTRA).items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text, encoding="utf-8")
    for path, old, new in changes:
        p = root / path
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise flow.Montaje(f"the sample's {path} does not have «{old.strip()[:60]}» exactly once")
        p.write_text(text.replace(old, new), encoding="utf-8")
    # no limit of its own: run.py sets it, which cuts the whole run and counts it as not run (2), not as failed
    prefix = [sys.executable, "-I", "-c", COUNT] if count else [sys.executable, "-I"]
    r = subprocess.run(prefix + [str(OPEN), str(root)] + list(arguments) + ["--cuenta", account],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace")
    if not count:
        return r.returncode, r.stdout
    lines, read = [], None
    for l in r.stdout.splitlines():
        if l.startswith(READ_MARK) and l[len(READ_MARK):].isdigit():
            read = int(l[len(READ_MARK):])
        else:
            lines.append(l)
    return r.returncode, "\n".join(lines), read


def section(output, starts):
    """The text of the first section whose «=== …» line starts so, up to the next «=== » or the end; None if there is
    none."""
    inside, out = False, []
    for l in (output or "").splitlines():
        if l.startswith("=== "):
            if inside:
                break
            inside = l.startswith(starts)
            continue
        if inside:
            out.append(l)
    return "\n".join(out) if inside else None


def headers(output):
    return [l for l in (output or "").splitlines() if l.startswith("=== ")]


def sale_con_0(rc, output, what, problems):
    """Whether the opening exited with 0; if not, a problem with its last lines."""
    if rc != 0:
        last = [l for l in (output or "").splitlines() if l.strip()][-3:]
        problems.append(f"{what}: the opening exited with {rc}, not with 0: {' | '.join(last)}")
        return False
    return True


def respuesta(output, what, problems):
    """The text of the «=== RESPONSE» section, or None with the reason."""
    text = section(output, "=== RESPONSE")
    if text is None:
        problems.append(f"{what}: the opening printed no «=== RESPONSE» section")
    return text


def pasos(text):
    """The RESPONSE's numbered steps: each from its «N. » line up to the next or the end."""
    out = []
    for l in (text or "").splitlines():
        if re.match(r"^\s*\d+\.\s", l):
            out.append(l.strip())
        elif out and l.strip():
            out[-1] += "\n" + l.strip()
    return out


# ---------- the titles' sample: MUESTRA with a shared-memory area and five more projects ----------
GUIA, AREA_VENTAS, AREA_SM = "guia.md", "ventas/area.md", "shared-memory/area.md"
PORTAL_MD = MUESTRA["ventas/portal/proyecto.md"]
# (folder, title: the first «# » of its proyecto.md, line of the «Proyectos» block of its area.md). The descriptions
# do not contain the title, so that the line carries it only if the opening puts it
TITLES = (
    ("ventas/portal", "Portal", "- `portal/` — Los pedidos en línea"),
    ("ventas/campana", "Campaña", "- `campana/` — La campaña de fin de año"),
    ("ventas/sitio", "Website", "- `sitio/` — Las páginas de la tienda"),
    ("shared-memory/product-design", "Platform", "- `product-design/` — El diseño de producto"),
    ("shared-memory/plugin-memoria", "Plugin", "- `plugin-memoria/` — La memoria del método"),
    ("shared-memory/website", "Website", "- `website/` — Las páginas de la organización"),
)
# The restricted one: «# Ronda», in a folder not named as its title, responsible Ana; Luis cannot read it
RONDA, RONDA_FOLDER = "Ronda", "shared-memory/interno"
RONDA_LINE = "- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización"


MIGRATED = "Responsable y colaboradores: en la tabla de áreas de guia.md."


def titles_sample():
    m = dict(MUESTRA)
    row = "| ventas | Las ventas | Ana Pérez | — | todos |\n"
    m[GUIA] = m[GUIA].replace(row, row + "| shared-memory | La memoria compartida | Ana Pérez | Luis Gómez | todos |\n")
    m[GUIA] = m[GUIA].replace("- Luis Gómez · sin cuenta\n", "- Luis Gómez · luis@muestra.mx\n")
    if "shared-memory" not in m[GUIA] or LUIS not in m[GUIA]:
        raise flow.Montaje("the sample's guia.md does not have the ventas row or Luis Gómez's line that this test changes")
    blocks = {"ventas": [], "shared-memory": []}
    for folder, title, line in TITLES:
        area = folder.split("/")[0]
        blocks[area].append(line)
        if folder != "ventas/portal" and folder != "ventas/campana":
            if PORTAL_MD.count("\n# Portal\n") != 1:
                raise flow.Montaje("the sample's ventas/portal/proyecto.md does not have «# Portal» exactly once")
            m[folder + "/proyecto.md"] = PORTAL_MD.replace("\n# Portal\n", f"\n# {title}\n")
            m[folder + "/decisiones.md"] = "# Decisiones\n"
            m[folder + "/sesiones.md"] = "# Sesiones\n"
    m[RONDA_FOLDER + "/proyecto.md"] = PORTAL_MD.replace("\n# Portal\n", f"\n# {RONDA}\n")
    m[RONDA_FOLDER + "/decisiones.md"] = "# Decisiones\n"
    m[RONDA_FOLDER + "/sesiones.md"] = "# Sesiones\n"
    blocks["shared-memory"].append(RONDA_LINE)
    m[AREA_VENTAS] = m[AREA_VENTAS] + "\n## Proyectos\n" + "\n".join(blocks["ventas"]) + "\n"
    m[AREA_SM] = ('---\nestado: vigente\nactualizado: 2026-11-20\naportacion: "La memoria compartida de la organización '
                  'de muestra."\nbasado_en: []\n---\n\n# Memoria compartida\n\n## Proyectos\n'
                  + "\n".join(blocks["shared-memory"]) + "\n")
    # A migrated root, as 1.22.1's counter asks: each area.md carries at its end a «## Quién participa» that says the
    # responsible and the collaborators are in guia.md's table of areas (the sample's area.md files lack the section)
    for path in (AREA_VENTAS, AREA_SM):
        m[path] = m[path].rstrip("\n") + "\n\n## Quién participa\n" + MIGRATED + "\n"
    return m


_TITLES_SAMPLE = []


def open_t(arguments, account=ANA, count=False):
    """The opening on the titles' sample (built once, inside the test)."""
    if not _TITLES_SAMPLE:
        _TITLES_SAMPLE.append(titles_sample())
    return abrir(arguments, account, sample=_TITLES_SAMPLE[0], count=count)


def minimal(account, problems):
    """The minimal opening without a project (decision shared-memory/plugin-memoria#2026-11-30): it opens no
    proyecto.md, and a line of what follows «=== RESPONSE» says «title» and «complete session» (a name the request uses
    and its list does not have is tried as a title with the complete opening)."""
    what = f"with {account}, no project, minimal"
    rc, output, read = open_t(["--minima"], account, count=True)
    if not sale_con_0(rc, output, what, problems):
        return
    if read is None:
        problems.append(f"{what}: the opening did not get to print how many proyecto.md it opened")
    elif read:
        problems.append(f"{what}: the opening opened {read} «proyecto.md» file(s), and it opens none")
    if "=== RESPONSE" not in output:
        problems.append(f"{what}: the opening printed no «=== RESPONSE» section")
        return
    after = output.split("=== RESPONSE", 1)[1].splitlines()
    if not any("title" in l.lower() and "complete session" in l.lower() for l in after):
        problems.append(f"{what}: no line after «=== RESPONSE» says «title» and «complete session»: "
                        f"{json.dumps(chr(10).join(after), ensure_ascii=False)[:500]}")


def project_list(output, what, problems):
    """The lines of the «=== PROJECTS BY AREA» section; None (with the reason) if there is none."""
    text = section(output, "=== PROJECTS BY AREA")
    if text is None:
        problems.append(f"{what}: the opening did not print the «=== PROJECTS BY AREA» section")
        return None
    return [l for l in text.splitlines() if l.strip()]


def line_of(lines, folder, what, problems):
    """The list's line that names the project's folder («shared-memory/product-design/»)."""
    found = [l for l in lines if folder + "/" in l]
    if not found:
        problems.append(f"{what}: no line of «PROJECTS BY AREA» names «{folder}/»: "
                        f"{json.dumps(lines, ensure_ascii=False)[:400]}")
        return None
    return found[0]


def with_title(lines, folder, title, what, problems):
    l = line_of(lines, folder, what, problems)
    if l is not None and title not in l:
        problems.append(f"{what}: the line of «{folder}/» does not carry its title «{title}»: {l.strip()[:200]}")


def opens(rc, output, folder, what, problems):
    """The opening exits with 0 and carries «=== PROJECT <folder>/proyecto.md». Returns that section's text or None."""
    if not sale_con_0(rc, output, what, problems):
        return None
    hdr = f"=== PROJECT {folder}/proyecto.md"
    if hdr not in headers(output):
        problems.append(f"{what}: the opening does not carry «{hdr}»; its sections are "
                        f"{json.dumps(headers(output), ensure_ascii=False)[:400]}")
        return None
    return section(output, hdr)


def does_not_open(rc, output, what, problems):
    """Exits with 0, as today with a folder that does not exist, and carries no «=== PROJECT <path>» section. Returns
    the RESPONSE or None."""
    if not sale_con_0(rc, output, what, problems):
        return None
    opened = [c for c in headers(output) if c.startswith("=== PROJECT ")]
    if opened:
        problems.append(f"{what}: the opening opens a project: {json.dumps(opened, ensure_ascii=False)}")
    return respuesta(output, what, problems)


def not_found(text, title, what, problems):
    """The RESPONSE says that «<title>» is not found and asks which one is opened, as today with a folder that does not
    exist."""
    if text is None:
        return
    for f in (f"«{title}»", "is not found", "which one is opened"):
        if f.lower() not in text.lower():
            problems.append(f"{what}: the RESPONSE does not say «{f}»: {json.dumps(text, ensure_ascii=False)[:500]}")


def scenarios(inf):
    # 4 · The list carries the board's title (approved again, shared-memory/plugin-memoria#2026-11-30), with Ana's
    #     account (who can read both areas). Complete without a project: each project's line names its folder and
    #     carries its title. Minimal: it opens no proyecto.md, and its answer says that a name the list does not have is
    #     tried as a title with the complete opening (minimal())
    problems = []
    rc, output = open_t([])
    if sale_con_0(rc, output, "no project, complete", problems):
        lines = project_list(output, "no project, complete", problems)
        for folder, title, _ in (TITLES if lines is not None else ()):
            with_title(lines, folder, title, "no project, complete", problems)
    minimal(ANA, problems)
    inf.escenario("The list carries the board's title", problems)

    # 5 · The opening finds a project by its title: «Platform» and «plugin» (in another case than «# Plugin») open their
    #     project, with the same «=== PROJECT» section as with the folder; with the folder, as today
    problems = []
    for title, folder in (("Platform", "shared-memory/product-design"), ("plugin", "shared-memory/plugin-memoria")):
        by_folder = opens(*open_t([folder]), folder, f"with «{folder}»", problems)
        by_title = opens(*open_t([title]), folder, f"with «{title}»", problems)
        if by_folder is not None and by_title is not None and by_folder != by_title:
            problems.append(f"with «{title}», the «=== PROJECT {folder}/proyecto.md» section is not the same as with "
                            f"«{folder}»")
    inf.escenario("The opening finds a project by its title", problems)

    # 6 · A title two projects share opens neither: «Website», that of ventas/sitio and that of shared-memory/website.
    #     Exits with 0, without «=== PROJECT <path>», and the RESPONSE names the two folders and asks to choose, without
    #     saying «is not found» (that belongs to a title that does not exist)
    problems = []
    text = does_not_open(*open_t(["Website"]), "with «Website»", problems)
    if text is not None:
        for folder in ("ventas/sitio", "shared-memory/website"):
            if folder not in text:
                problems.append(f"with «Website», the RESPONSE does not name «{folder}»: "
                                f"{json.dumps(text, ensure_ascii=False)[:500]}")
        if not any(f in text.lower() for f in ("which", "choose")):
            problems.append(f"with «Website», the RESPONSE does not ask to choose («which» or «choose»): "
                            f"{json.dumps(text, ensure_ascii=False)[:500]}")
        if "is not found" in text.lower():
            problems.append(f"with «Website», which two projects have, the RESPONSE says «is not found», as with a "
                            f"title that does not exist: {json.dumps(text, ensure_ascii=False)[:500]}")
    inf.escenario("A title two projects share opens neither", problems)

    # 7 · A title no project has: «Ventas», which is the area's title, not a project's. As today with a folder that does
    #     not exist: exits with 0, without «=== PROJECT <path>», and the RESPONSE says that «Ventas» is not found and
    #     asks which one is opened
    problems = []
    text = does_not_open(*open_t(["Ventas"]), "with «Ventas»", problems)
    not_found(text, "Ventas", "with «Ventas»", problems)
    inf.escenario("A title no project has", problems)

    # 8 · A restricted project the account cannot read is not found by its title: Luis, who collaborates in
    #     shared-memory but is not the responsible of «Ronda» (shared-memory/interno). In the list, its line stays as
    #     today, with its name and its responsible, and no line carries «Ronda»; with «Ronda», as a title that does not
    #     exist. Added: in Luis's complete list, the line of shared-memory/product-design carries «Platform» (without
    #     this the row would pass with a list with no title at all). In the minimal one, which carries no titles, that
    #     «Ronda» does not come out is empty by design
    problems = []
    for arguments, what in (([], "complete"), (["--minima"], "minimal")):
        rc, output = open_t(arguments, LUIS)
        if not sale_con_0(rc, output, f"with {LUIS}, no project, {what}", problems):
            continue
        lines = project_list(output, f"with {LUIS}, no project, {what}", problems)
        if lines is None:
            continue
        l = line_of(lines, RONDA_FOLDER, f"with {LUIS}, {what}", problems)
        if l is not None and "restringido: responsable Ana Pérez" not in l:
            problems.append(f"with {LUIS}, {what}: the line of «{RONDA_FOLDER}/» does not go on with «restringido: "
                            f"responsable Ana Pérez»: {l.strip()[:200]}")
        with_ronda = [x for x in lines if RONDA in x]
        if with_ronda:
            problems.append(f"with {LUIS}, {what}: the list shows the title «{RONDA}», which this account cannot read: "
                            f"{json.dumps(with_ronda, ensure_ascii=False)}")
        if what == "complete":
            with_title(lines, "shared-memory/product-design", "Platform", f"with {LUIS}, {what}", problems)
    text = does_not_open(*open_t([RONDA], LUIS), f"with {LUIS} and «{RONDA}»", problems)
    not_found(text, RONDA, f"with {LUIS} and «{RONDA}»", problems)
    inf.escenario("A restricted project the account cannot read is not found by its title", problems)


if __name__ == "__main__":   # P47_repository_question.py, P65 and P69 import abrir, respuesta, sale_con_0 and pasos from here
    flow.principal("P47", scenarios)
