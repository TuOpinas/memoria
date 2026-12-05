#!/usr/bin/env python3
"""P62 · The rest in English · scenario 2 (esencial): a root in Spanish reads the same.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03; how the messages for Claude are treated, settled by him on 2026-12-04.

Given the test root of the board tests (`tests/board/root`, which was `pruebas/tablero/raiz`), when the minimal opening,
the full opening, a close and the board's data run on it, then the outputs are the ones of `version-2-0-0` before P62
except the box headers and the lines the pass translated.

How: `P62_reference.json` (key "outputs") holds what the pre-P62 scripts printed and wrote, made with
`python3 -I tests/acceptance/P62_spanish_root_reads_the_same.py --write-reference` on commit 9fa7fca. This test runs the
same calls, with the same arguments, on the scripts at their new paths, and compares:
- both outputs are normalized: the temporary folder, every ISO instant and the minute of a board mark, and the plugin's
  own version;
- every reference line that is the «old» of a pair in `P62_translations.json` becomes its «new» (pairs name lines as
  the reference stores them, already normalized);
- the box header lines («| Memoria de trabajo · … |», «| Decisionbits · … |») are dropped from both, and in the other
  lines the box's old name becomes the new one («Memoria · sesión cerrada» -> «Decisionbits · sesión cerrada»,
  «Memoria de trabajo · » -> «Decisionbits · »), since the close names its box inside an instruction;
- then they must be equal, line by line. Any other difference fails, and the test prints the diff.

The clock is fixed (2026-12-04 18:00 UTC, moving forward from there at real speed) by a small wrapper that runs each
script with `runpy`, so the dates the scripts compute (today, ages, the date written in guia.md) do not depend on the day
the test runs. Every file of the root copy gets the same modification time (2026-08-01 12:00 UTC), as probar.sh does.

Usage, from the repository root: python3 -I tests/acceptance/P62_spanish_root_reads_the_same.py (0 passes, 1 fails,
2 could not be set up).
"""
import difflib, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
TRANSLATIONS = HERE / "P62_translations.json"

# The two layouts. "old" is version-2-0-0 before P62 (only to write the reference); "new" is what P62 delivers.
LAYOUTS = {
    "old": {"plugin": "plugins/memoria", "open": "skills/session/abrir.py", "close": "skills/session/cerrar.py",
            "mirror": "espejo.py", "board": "skills/board/generar_vista.py", "root": "pruebas/tablero/raiz"},
    "new": {"plugin": "plugins/decisionbits-local", "open": "skills/session/open.py", "close": "skills/session/close.py",
            "mirror": "mirror.py", "board": "skills/board/build_view.py", "root": "tests/board/root"},
}
ACCOUNT = "ana@ejemplo.test"
PROJECT = "ventas/cuentas"
FILE_TIME = 1785585600          # 2026-08-01 12:00:00 UTC
CLOCK = 1796407200              # 2026-12-04 18:00:00 UTC (12:00 in America/Mexico_City)
CHANGES = {
    "sesion": "## 2026-12-04\nTema: el contrato de Cliente Uno.\nAvances: revisado con la plantilla.\n"
              "Sesión de: Ana Prueba con Decisionbits Local 2.0.0",
    "decisiones": ["## 2026-12-04 · Usar la plantilla de propuesta\nDecidió: Ana Prueba\nPor qué: ya existe y está vigente.\n"
                   "Descartado: escribir otra."],
}

# Runs a script with the clock fixed. argv: <clock epoch> <script> <args…>. Same isolation as «python3 -I script».
WRAPPER = r"""
import sys, time, runpy, datetime as _dt
_T0, _M0 = float(sys.argv[1]), time.monotonic()
def _now():
    return _T0 + (time.monotonic() - _M0)
_lt, _gt, _sf, _ct = time.localtime, time.gmtime, time.strftime, time.ctime
time.time = _now
time.time_ns = lambda: int(_now() * 1e9)
time.localtime = lambda s=None: _lt(_now() if s is None else s)
time.gmtime = lambda s=None: _gt(_now() if s is None else s)
time.strftime = lambda f, t=None: _sf(f, time.localtime() if t is None else t)
time.ctime = lambda s=None: _ct(_now() if s is None else s)
_RD, _RDT = _dt.date, _dt.datetime
class datetime(_RDT):
    @classmethod
    def now(cls, tz=None):
        return cls.fromtimestamp(_now(), tz)
    @classmethod
    def utcnow(cls):
        return cls.utcfromtimestamp(_now())
    @classmethod
    def today(cls):
        return cls.fromtimestamp(_now())
class date(_RD):
    @classmethod
    def today(cls):
        d = _RDT.fromtimestamp(_now())
        return cls(d.year, d.month, d.day)
datetime.__module__ = date.__module__ = "datetime"
_dt.datetime, _dt.date = datetime, date
script = sys.argv[2]
sys.argv = sys.argv[2:]
runpy.run_path(script, run_name="__main__")
"""

BOX = re.compile(r"^\s*\|\s*(Memoria de trabajo|Decisionbits) · .*\|\s*$")
INSTANT = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:[+-]\d{2}:?\d{2}|Z)?")
MARK = re.compile(r"(--)\d{12}\b")


class SetUp(Exception):
    pass


def paths(layout):
    l = LAYOUTS[layout]
    plugin = REPO / l["plugin"]
    return {"plugin": plugin, "open": plugin / l["open"], "close": plugin / l["close"], "mirror": plugin / l["mirror"],
            "board": plugin / l["board"], "root": REPO / l["root"]}


def missing(p):
    return [f"{k}: {v.relative_to(REPO)}" for k, v in p.items() if not v.exists()]


def tree_sha(folder):
    """One hash of the test root (names and bytes), so a changed sample is told apart from a changed script."""
    h = hashlib.sha256()
    for f in sorted(x for x in folder.rglob("*") if x.is_file()):
        h.update(f.relative_to(folder).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
    return h.hexdigest()


def plugin_version(plugin):
    try:
        return json.loads((plugin / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version") or ""
    except (OSError, ValueError):
        return ""


def environment(tmp, conversation):
    e = {k: v for k, v in os.environ.items()
         if k not in ("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE", "CI", "GITHUB_ACTIONS") and not k.startswith("DECISIONBITS_")}
    e["PATH"] = ":".join(p for p in e.get("PATH", "/usr/bin:/bin").split(":") if not p.startswith("/opt/cowork"))
    t = tmp / f"conversation-{conversation}"
    t.mkdir(exist_ok=True)
    (tmp / "home").mkdir(exist_ok=True)
    e.update(TMPDIR=str(t), TEMP=str(t), TMP=str(t), HOME=str(tmp / "home"), TZ="UTC", LC_ALL="C.UTF-8",
             DECISIONBITS_USO_URL="no")
    return e


def run(script, args, env):
    r = subprocess.run([sys.executable, "-I", "-c", WRAPPER, str(CLOCK), str(script), *map(str, args)], cwd=str(REPO),
                       stdin=subprocess.DEVNULL, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                       errors="replace", timeout=240)
    return r.returncode, r.stdout


def copy_root(src, dst):
    shutil.copytree(str(src), str(dst))
    for d, _, fs in os.walk(str(dst)):
        for f in fs:
            os.utime(os.path.join(d, f), (FILE_TIME, FILE_TIME))


def as_lines(text):
    """A JSON output is laid out one key per line (sorted), so a pair can name one line; any other output, as it is."""
    try:
        obj = json.loads(text)
    except ValueError:
        return text.splitlines()
    return json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=True).splitlines()


def produce(layout):
    """The four outputs of the scenario, as lists of normalized lines, and their exit codes."""
    p = paths(layout)
    gone = missing(p)
    if gone:
        return None, gone
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p62-"))
    try:
        root = tmp / "Prueba"
        copy_root(p["root"], root)
        env = environment(tmp, "1")
        out, codes = {}, {}
        rc, text = run(p["mirror"], ["instantanea", root], env)
        if rc != 0:
            raise SetUp(f"{p['mirror'].name} instantanea exited with {rc}: {text.strip()[-300:]}")
        codes["minima"], text = run(p["open"], [root, "--minima", "--cuenta", ACCOUNT, "--sin-fechas"], env)
        out["minima"] = text.splitlines()
        codes["completa"], text = run(p["open"], [root, PROJECT, "--cuenta", ACCOUNT, "--sin-fechas"], env)
        out["completa"] = text.splitlines()
        changes = tmp / "cambios.json"
        changes.write_text(json.dumps(CHANGES, ensure_ascii=False), encoding="utf-8")
        codes["cierre"], text = run(p["close"], [root, PROJECT, changes, "--cuenta", ACCOUNT, "--cualquier-fecha",
                                                 "--sin-fechas"], env)
        lines = as_lines(text)
        try:
            written = json.loads(text).get("escritos") or []
        except (ValueError, AttributeError):
            written = []
        for rel in sorted(written):
            f = root / rel
            lines.append(f"=== {rel} after the close")
            lines += f.read_text(encoding="utf-8").splitlines() if f.is_file() else ["(missing)"]
        out["cierre"] = lines
        board_root, board_out = tmp / "Tablero", tmp / "datos"
        copy_root(p["root"], board_root)
        codes["tablero"], text = run(p["board"], [board_root, board_out, "--version", "prueba", "--cuenta", ACCOUNT],
                                     environment(tmp, "2"))
        lines = text.splitlines()
        for f in sorted(board_out.rglob("*")) if board_out.is_dir() else []:
            if f.is_file():
                lines.append(f"=== {f.relative_to(board_out).as_posix()}")
                lines += as_lines(f.read_text(encoding="utf-8"))
        out["tablero"] = lines
        version = plugin_version(p["plugin"])
        for k in out:
            out[k] = [normalize(l, tmp, version) for l in out[k]]
        return {"outputs": out, "codes": codes}, []
    finally:
        shutil.rmtree(str(tmp), True)


def normalize(line, tmp, version):
    for t in sorted({str(tmp), os.path.realpath(str(tmp))}, key=len, reverse=True):
        line = line.replace(t, "<tmp>")
    line = INSTANT.sub("<instant>", line)
    line = MARK.sub(r"\1<minute>", line)
    if version:
        line = line.replace(version, "<plugin-version>")
    return line


# F14B (2026-12-04) raised the board's data format to 14 (the drawings and the design's text in the detail): the format's
# number and the fingerprint it enters change, and the reference keeps those of 13. What this scenario guards is the language,
# not the format, so both sides compare without those two values.
DATA_FORMAT = re.compile(r'("(?:formato_datos|huella)": ")[^"]*(")')


def without_data_format(lines):
    return [DATA_FORMAT.sub(r"\1<format>\2", l) for l in lines]


def without_boxes(lines):
    """Drops the box header lines, and in any other line takes the box's old name for its new one (the close names its
    box inside an instruction: «El recuadro «Memoria · sesión cerrada · 3 archivos» …»)."""
    return [l.replace("Memoria · sesión cerrada", "Decisionbits · sesión cerrada").replace("Memoria de trabajo · ",
                                                                                            "Decisionbits · ")
            for l in lines if not BOX.match(l)]


def load_pairs():
    try:
        pairs = json.loads(TRANSLATIONS.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        raise SetUp(f"{TRANSLATIONS.name} cannot be read: {ex}")
    if not isinstance(pairs, list) or not all(isinstance(x, list) and len(x) == 2 and all(isinstance(y, str) for y in x)
                                              for x in pairs):
        raise SetUp(f"{TRANSLATIONS.name} must be a JSON list of [old, new] pairs of strings")
    table = {}
    for old, new in pairs:
        if old in table and table[old] != new:
            raise SetUp(f"{TRANSLATIONS.name} gives two translations of «{old[:80]}»")
        table[old] = new
    return table


def write_reference():
    p = paths("old")
    result, gone = produce("old")
    if gone:
        raise SetUp("the pre-P62 layout is not here: " + "; ".join(gone))
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data["outputs"] = {"made_from": "version-2-0-0 at 9fa7fca, " + " ".join(LAYOUTS["old"][k] for k in ("open", "close", "board")),
                       "root_sha256": tree_sha(p["root"]), "codes": result["codes"], "lines": result["outputs"]}
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «outputs» in {REFERENCE.name}: " + ", ".join(f"{k} {len(v)} lines" for k, v in result["outputs"].items()))


def compare(problems):
    try:
        ref = json.loads(REFERENCE.read_text(encoding="utf-8"))["outputs"]
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «outputs»: {ex}")
    table = load_pairs()
    p = paths("new")
    result, gone = produce("new")
    if gone:
        problems.append("the new layout is not there yet: " + "; ".join(gone))
        return
    sha = tree_sha(p["root"])
    if sha != ref["root_sha256"]:
        problems.append(f"{LAYOUTS['new']['root']} is not the root the reference was made on (its bytes changed): a "
                        "difference below may come from the sample and not from the scripts")
    # The plugin's own version is normalized on both sides. The reference was made at 1.32.5, whose number it already
    # carries as «<plugin-version>», but it keeps literal «2.0.0» where the sample or a text names that version (the fixture's
    # «Sesión de: … 2.0.0», the close's «(2.0.0, P55)»): once the plugin is numbered 2.0.0, the «after» side turns those
    # into «<plugin-version>» and the reference must too (verification of F14's candidate, 2026-12-04).
    version = plugin_version(p["plugin"])
    for name, old_lines in ref["lines"].items():
        want = [table.get(l, l) for l in old_lines]
        if version:
            want = [l.replace(version, "<plugin-version>") for l in want]
        want = without_data_format(without_boxes(want))
        got = without_data_format(without_boxes(result["outputs"].get(name, [])))
        if result["codes"].get(name) != ref["codes"].get(name):
            problems.append(f"{name}: exits with {result['codes'].get(name)}, and before P62 with {ref['codes'].get(name)}")
        if want != got:
            diff = list(difflib.unified_diff(want, got, "before P62 (translated by the pairs)", "after P62", n=1, lineterm=""))
            changed = sum(1 for d in diff if d[:1] in "+-" and not d.startswith(("+++", "---")))
            problems.append(f"{name}: {changed} lines differ that no pair of {TRANSLATIONS.name} explains:")
            problems.extend("        " + d[:220] for d in diff[:60])
            if len(diff) > 60:
                problems.append(f"        … and {len(diff) - 60} more lines of diff")


CASES = [("A root in Spanish reads the same (esencial)", compare)]


def main():
    if "--write-reference" in sys.argv[1:]:
        try:
            write_reference()
        except SetUp as ex:
            print(f"Could not write the reference: {ex}")
            return 2
        return 0
    failures = 0
    try:
        for title, case in CASES:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
