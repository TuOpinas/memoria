#!/usr/bin/env python3
"""The change of year on the board (1.24.8): a project whose sesiones.md and decisiones.md were archived with the
previous year (`sesiones-<year-1>.md`, `decisiones-<year-1>.md`) and opened again, only with the «Archivado:» line. The
board still counts the previous year as if it had not been archived, the identifiers come out the same
(`#<year-1>-12-31-2`) and a project reused from the base (without changes) does not lose the decisions that fall outside
the last four weeks.

Usage: python3 tests/board/test_year.py
"""
import datetime, json, pathlib, shutil, subprocess, sys, tempfile
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import dos_corridas
HERE = pathlib.Path(__file__).resolve().parent
GV = HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
PID, FOLDER = "ventas--cuentas", "ventas/cuentas"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


# the generator's year: the test root says no zone, so it is Mexico City's
A = int(datetime.datetime.now(ZoneInfo("America/Mexico_City")).year) - 1
CAB = "---\nestado: vigente\nactualizado: {f}\n---\n\n# {t}\n"
DEC = f"""## {A}-12-31 · El piloto arranca en enero
Decidió: Ana Prueba
Por qué: el cliente cierra el año fiscal.
Afecta a: operacion/soporte

## {A}-12-31 · El piloto se cobra por mes
Decidió: Ana Prueba
Por qué: es lo que pidió compras.

## {A}-10-15 · Cliente Uno se atiende desde ventas
Decidió: Ana Prueba
Por qué: es la cuenta más grande.
"""
SES = f"""## {A}-12-31 (cierre del año)
Tema: el piloto.
Avances: dos decisiones.
Sesión de: Ana Prueba · plugin 1.24.7

## {A}-10-15
Tema: arranque.
Avances: plan.
Sesión de: Ana Prueba · plugin 1.24.7
"""


def make_root(archived):
    tmp = pathlib.Path(tempfile.mkdtemp())
    r = tmp / "raiz"; shutil.copytree(HERE / "root", r)
    pc = r / FOLDER
    if archived:
        (pc / f"decisiones-{A}.md").write_text(CAB.format(f=f"{A}-12-31", t="Decisiones") + "\n" + DEC, encoding="utf-8")
        (pc / f"sesiones-{A}.md").write_text(CAB.format(f=f"{A}-12-31", t="Sesiones") + "\n" + SES, encoding="utf-8")
        (pc / "decisiones.md").write_text(CAB.format(f=f"{A + 1}-01-02", t="Decisiones") + f"\nArchivado: decisiones-{A}.md\n", encoding="utf-8")
        (pc / "sesiones.md").write_text(CAB.format(f=f"{A + 1}-01-02", t="Sesiones") + f"\nArchivado: sesiones-{A}.md\n", encoding="utf-8")
    else:
        (pc / "decisiones.md").write_text(CAB.format(f=f"{A}-12-31", t="Decisiones") + "\n" + DEC, encoding="utf-8")
        (pc / "sesiones.md").write_text(CAB.format(f=f"{A}-12-31", t="Sesiones") + "\n" + SES, encoding="utf-8")
    return tmp, r


def project(out):
    return json.loads((out / "proyectos" / f"{PID}.json").read_text(encoding="utf-8"))


def generate(r, out):
    subprocess.run([sys.executable, str(GV), str(r), str(out), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    return project(out)


ids = lambda p: sorted(d.get("id") for d in p.get("decisiones") or [])
print("The change of year: archived records of the previous year")
t0, r0 = make_root(False)
t1, r1 = make_root(True)
try:
    p0, p1 = generate(r0, t0 / "sal"), generate(r1, t1 / "sal")
    ok(p1.get("sesiones_total") == p0.get("sesiones_total") == 2, f"the previous year's sessions are still counted ({p1.get('sesiones_total')})")
    ok(p1.get("decisiones_total") == p0.get("decisiones_total") == 3, f"the previous year's decisions are still counted ({p1.get('decisiones_total')})")
    ok(ids(p1) == ids(p0) == sorted([f"{A}-12-31", f"{A}-12-31-2", f"{A}-10-15"]), f"the identifiers come out the same, also #{A}-12-31-2 ({ids(p1)})")
    d2 = next((d for d in p1.get("decisiones") or [] if d.get("id") == f"{A}-12-31-2"), {})
    ok(d2.get("titulo") == "El piloto arranca en enero" and d2.get("archivada") is True and "operacion/soporte" in (d2.get("afecta") or ""),
       "the topmost of the day is the -2, marked as archived and with its «Afecta a»")
    ok(p1.get("ultima_sesion") == p0.get("ultima_sesion") == f"{A}-12-31", f"the last session is the previous year's ({p1.get('ultima_sesion')})")
    # the next update, without changes in the project: it is reused from the base and loses nothing
    o1, o2, reused = dos_corridas(r1, t1)
    q1, q2 = project(o1), project(o2)
    state = json.loads((o1 / "meta" / "estado.json").read_text(encoding="utf-8"))
    inv = json.loads(subprocess.run([sys.executable, str(GV), str(r1), "--inventario", "--sin-cambios", ",".join(state.get("huellas") or [])],
                                    capture_output=True, text=True, check=True).stdout)
    ok(reused and PID in (inv["inventario"].get("reusar") or []), "the second update reuses the project, with its archived records")
    ok(ids(q2) == ids(q1) == ids(p0) and q2.get("decisiones_total") == 3 and q2.get("sesiones_total") == 2,
       f"a reused project keeps the decisions outside the last four weeks ({ids(q2)})")
finally:
    shutil.rmtree(t0, ignore_errors=True); shutil.rmtree(t1, ignore_errors=True)
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
