#!/usr/bin/env python3
"""The maintenance's trace in the board (1.26.8): a «(mantenimiento)» entry on top of the log does not pass for the
last session, does not count as a session, and its work without a session compares with the last entry that is not a
fix, discounting only what the entry names. With the direct generation and with the computer's inventory.

Usage: python3 tests/board/test_maintenance.py
"""
import datetime, json, os, pathlib, shutil, subprocess, sys, tempfile, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import dos_corridas
HERE = pathlib.Path(__file__).resolve().parent
GV = HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
PID, FOLDER = "ventas--cuentas", "ventas/cuentas"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


tmp = pathlib.Path(tempfile.mkdtemp())
R = tmp / "raiz"; shutil.copytree(HERE / "root", R)
old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for d, _, fs in os.walk(R):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
pc = R / FOLDER
TODAY = datetime.date.today().isoformat()
now = time.time()
(pc / "taller/nota-anterior.md").write_text("---\nestado: borrador\nactualizado: " + TODAY + "\nbasado_en: []\n---\n# Nota\n", encoding="utf-8")
os.utime(pc / "taller/nota-anterior.md", (now - 3700, now - 3700))
(pc / "taller/nota-precios.md").write_text("Carla, sin sesión.\n", encoding="utf-8")
os.utime(pc / "taller/nota-precios.md", (now - 4000, now - 4000))
sm = pc / "sesiones.md"
sm.write_text(sm.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {TODAY} (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\n"
              "Arregló: taller/nota-anterior.md (cabecera)\nÚltimo cierre: 2026-10-01T18:00:00-06:00\nEscrita: "
              + datetime.datetime.fromtimestamp(now - 3600).astimezone().isoformat(timespec="seconds") + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n", 1), encoding="utf-8")
os.utime(sm, (now - 3600, now - 3600))


def project(out):
    return json.loads((out / "proyectos" / f"{PID}.json").read_text(encoding="utf-8"))


try:
    subprocess.run([sys.executable, str(GV), str(R), str(tmp / "sal"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    p = project(tmp / "sal")
    ok(p.get("ultima_sesion") == "2026-10-01", f"the last session is the real one, not the fix ({p.get('ultima_sesion')})")
    ok(p.get("sesiones_total") == 2, f"the fix does not count as a session ({p.get('sesiones_total')})")
    ok(not any("(mantenimiento)" in (s.get("titulo") or "") for s in (p.get("sesiones_recientes") or []) + (p.get("sesiones") or [])), "it neither enters the recent activity nor travels as a session")
    ok((p.get("arreglos") or [{}])[0].get("arreglo") == ["taller/nota-anterior.md"] and not any("_texto" in s for s in p.get("sesiones") or []),
       f"it goes apart, for the Registro, without its whole text ({p.get('arreglos')})")
    ss = p.get("sin_sesion") or {}
    files = [x["archivo"] for x in ss.get("lista") or []]
    ok("taller/nota-precios.md" in files and "taller/nota-anterior.md" not in files and ss.get("desde") == "2026-10-01",
       f"the work without a session compares with the last entry that is not a fix and discounts only what is named ({ss})")
    o1, _, _ = dos_corridas(R, tmp)
    p2 = project(o1)
    files2 = [x["archivo"] for x in (p2.get("sin_sesion") or {}).get("lista") or []]
    ok("taller/nota-precios.md" in files2 and "taller/nota-anterior.md" not in files2 and p2.get("ultima_sesion") == "2026-10-01",
       f"the same with the computer's inventory ({files2})")
    sm.write_text(sm.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {TODAY} (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
    os.utime(sm, (now - 3500, now - 3500))
    subprocess.run([sys.executable, str(GV), str(R), str(tmp / "sal3"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    p3 = project(tmp / "sal3"); files4 = [x["archivo"] for x in (p3.get("sin_sesion") or {}).get("lista") or []]
    ok("taller/nota-anterior.md" not in files4 and "taller/nota-precios.md" in files4, f"with a task on top, the same ({files4})")
    os.utime(pc / "taller/nota-anterior.md", (now - 10, now - 10))
    subprocess.run([sys.executable, str(GV), str(R), str(tmp / "sal2"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    files3 = [x["archivo"] for x in (project(tmp / "sal2").get("sin_sesion") or {}).get("lista") or []]
    ok("taller/nota-anterior.md" in files3, "if someone changes what was fixed afterwards, it comes out again")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
