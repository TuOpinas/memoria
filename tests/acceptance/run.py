#!/usr/bin/env -S python3 -I
"""Runs the acceptance tests of one or several pieces.

Usage, from the repository root: python3 -I tests/acceptance/run.py P01 [P02 …]
As the control's own runner (.github/workflows/pruebas-aceptacion.yml): ./tests/acceptance/run.py <files>

With files, it writes one line per file, «PASA <path>», «FALLA <path>» or «NO_CORRIO <path>», which is what the
control reads, and exits with 0 if it could run them, whether they pass or not, and with 2 if none reached it. A
skipped test, one that could not be run or a file that is not a test of this folder (<piece>_<name>.py, loose in it)
is NO_CORRIO: it counts neither as passed nor as a test failure.

It runs, from this same process, each .py file of this folder whose name starts with «<PIECE>_», case-insensitive (P1 does
not take P10_…), each one with «python3 -I» and from the repository root. A script exits with 0 if it passes, 1 if it
fails and 77 if it is skipped, and its last line says the same: «RESULTADO: pasa», «RESULTADO: falla» or «RESULTADO:
saltada». It ends with the list of pieces that failed and, on the last line, «N pasan · M fallan · K saltadas», which
counts test files, not scenarios.

It exits with 0 if everything passes; with 1 if some test fails or is skipped; with 2 if a requested piece has no file or
a script could not be run: it did not start, it exited with another code (for example 2, which is how the ones in this
folder exit when they cannot be set up), it went over 5 minutes or it exited with 0, 1 or 77 without its «RESULTADO:»
line, which is what happens with a syntax error or a broken import. So a broken test does not count as one that fails.
The 2 wins over the 1.
"""
import os, pathlib, re, signal, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SKIPPED = 77
SAYS = {0: "pasa", 1: "falla", SKIPPED: "saltada"}
LIMIT = 300   # seconds per test file: a hung one comes out as «no se pudo ejecutar», with its name


def run_file(f):
    """Runs a test file and returns «pasa», «falla», «saltada» or the reason why it could not be run."""
    try:
        child = subprocess.Popen([sys.executable, "-I", str(f)], cwd=pathlib.Path.cwd(), stdin=subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
                                start_new_session=True)
        try:
            output, _ = child.communicate(timeout=LIMIT)
        except subprocess.TimeoutExpired:
            try:   # the whole group: also what the test launched
                os.killpg(child.pid, signal.SIGKILL)
            except OSError:
                pass
            output, _ = child.communicate()
            sys.stdout.write(output or "")
            return f"no se pudo ejecutar: pasó de {LIMIT} segundos"
    except OSError as e:
        return f"no se pudo ejecutar: {e}"
    rc = child.returncode
    sys.stdout.write(output)
    lines = [l.strip() for l in output.splitlines() if l.strip()]
    if rc not in SAYS:
        return f"no se pudo ejecutar (salió con {rc})"
    if not lines or lines[-1] != "RESULTADO: " + SAYS[rc]:
        return f"no se pudo ejecutar (salió con {rc} sin su línea «RESULTADO: {SAYS[rc]}»)"
    return SAYS[rc]


def control_files(args):
    """The control's own runner: one PASA, FALLA or NO_CORRIO line per file, and 0 if it could run them."""
    for a in args:
        f = pathlib.Path(a)
        is_test = (f.is_file() and f.resolve().parent == HERE and f.suffix == ".py"
                     and re.match(r"[A-Za-z]+[0-9]+[A-Za-z]?_.", f.name) is not None)
        if not is_test:
            print(f"== {a}: no es un archivo de prueba de {HERE.name}/ (<pieza>_<nombre>.py)")
            print(f"NO_CORRIO {a}")
            continue
        print(f"== {a}", flush=True)
        r = run_file(f)
        print("   " + r)
        print(("PASA " if r == "pasa" else "FALLA " if r == "falla" else "NO_CORRIO ") + a, flush=True)
    return 0


def _end(passed, failed, skipped, rc):
    print(f"{passed} pasan · {failed} fallan · {skipped} saltadas")
    return rc


def main(args):
    if not args:
        print(__doc__.strip().split("\n\n")[1])
        return _end(0, 0, 0, 2)
    if any(a.endswith(".py") for a in args):
        return control_files(args)
    pieces = []
    for a in args:
        if not re.fullmatch(r"[A-Za-z]+[0-9]+[A-Za-z]?", a):
            print(f"«{a}» no es un identificador de pieza (P01).")
            return _end(0, 0, 0, 2)
        p = re.sub(r"[a-z]+(?=[0-9])", lambda m: m.group(0).upper(), a)
        p = p[:-1] + p[-1].lower() if p[-1].isalpha() else p
        if p not in pieces:
            pieces.append(p)
    passed = failed = skipped = 0
    broken, failing_pieces, skipped_pieces, unrunnable = False, [], [], []
    for piece in pieces:
        files = sorted(p for p in HERE.iterdir()   # case-insensitive, like the control: p05_x.py is P05's
                          if p.is_file() and p.suffix == ".py" and p.name.lower().startswith(piece.lower() + "_"))
        if not files:
            print(f"== {piece}: no hay ningún archivo {piece}_*.py en {HERE.name}/")
            broken = True
            continue
        for f in files:
            print(f"== {piece} · {f.name}", flush=True)
            r = run_file(f)
            if r == "pasa":
                passed += 1
            elif r == "falla":
                failed += 1
                if piece not in failing_pieces:
                    failing_pieces.append(piece)
            elif r == "saltada":
                skipped += 1
                if piece not in skipped_pieces:
                    skipped_pieces.append(piece)
            else:
                broken = True
                unrunnable.append(f.name)
            print("   " + r)
    print()
    print("Piezas que fallan: " + (", ".join(failing_pieces) if failing_pieces else "ninguna"))
    if skipped_pieces:
        print("Piezas con pruebas saltadas: " + ", ".join(skipped_pieces))
    if unrunnable:
        print("No se pudieron ejecutar: " + ", ".join(unrunnable))
    return _end(passed, failed, skipped, 2 if broken else 1 if (failed or skipped) else 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
