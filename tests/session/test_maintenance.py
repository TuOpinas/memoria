#!/usr/bin/env python3
"""Tests maintenance.py (skill session, annex maintenance.md, 1.26.6): the six usage topics, without writing, with the
other scripts' rules for what is restricted and for people (review of 1.26.6, second round).

Use: python3 tests/session/test_maintenance.py
"""
import datetime, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import raiz_migrada

HERE = pathlib.Path(__file__).resolve().parent
MAINT = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "maintenance.py"
MIG = HERE.parent / "tools" / "migrate_structure.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8")


def append(p, after, text):
    t = p.read_text(encoding="utf-8")
    assert after in t, (p, after)
    p.write_text(t.replace(after, after + text, 1), encoding="utf-8")


R, _ = raiz_migrada()
subprocess.run([sys.executable, str(MIG), str(R), "--cuenta", "ana@ejemplo.test", "--personas", "--plugin", "1.26.0",
                "--nombres", "carla@ejemplo.test=Carla Prueba,eva@ejemplo.test=Eva Prueba"], capture_output=True, text=True)
G = R / "guia.md"
append(G, "- Dani Prueba · dani@ejemplo.test", "\n- Mariana Ruiz · mariana@ejemplo.test · también: Mari\n- Saúl Prueba · saul@ejemplo.test · baja 2026-09-01\n")
# an area with «Acceso» in bold: restricted all the same, as in open.py
g = G.read_text(encoding="utf-8")
g = g.replace("| `personas/` | Nómina y contratos del equipo | Beto Prueba |  | Restringida: dirección | Restringida |",
              "| `personas/` | Nómina y contratos del equipo | Beto Prueba |  | dirección | **Restringida** |")
G.write_text(g, encoding="utf-8")

old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for f in R.rglob("*"):
    os.utime(f, (old, old))
VC = R / "ventas/cuentas"
append(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16\nTema: x.\nAvances: y.\nSesión de: Carla Prueba · plugin 1.25.0 · sin consola\n"
       "\n## 2026-11-15\nTema: x.\nSesión de: Mari · plugin 1.26.6\n")
append(VC / "proyecto.md", "## Siguientes pasos\n", "- Que Beto firme el anexo de nómina.\n- Revisar con Ana el margen.\n- Llamar a Mariana Ruiz por el contrato.\n")
append(R / "ventas/precios/proyecto.md", "## Siguientes pasos\n", "- SECRETO-PRECIOS: que Carla Prueba apruebe el 40 %.\n")
append(R / "personas/nomina/proyecto.md", "## Siguientes pasos\n", "- SECRETO-NOMINA: que Eva Prueba firme el finiquito.\n")
write(VC / "taller/nota (1).md", "x")
write(VC / "taller/nota.md", "x")
write(VC / "taller/resolucion-de-conflictos.md", "x")
write(VC / "fuentes/contrato (2).pdf", "x")
for f in list(R.rglob("*")):
    if f.stat().st_mtime > old + 1:
        os.utime(f, (old, old))
from zoneinfo import ZoneInfo
MX = ZoneInfo("America/Mexico_City")
last = datetime.datetime(2026, 11, 16, 17, 0, tzinfo=MX).timestamp()
os.utime(VC / "sesiones.md", (last, last))
# a file from the evening of the close's day, after it: in UTC it is already «tomorrow», in the organization's zone it is not
late = write(VC / "taller/nota-nueva.md", "---\nestado: borrador\n---\n# x\n") or (VC / "taller/nota-nueva.md")
t_ = datetime.datetime(2026, 11, 16, 19, 30, tzinfo=MX).timestamp()   # 01:30 on the 17th in UTC
os.utime(late, (t_, t_))
# a finished project with a session this week: counts for adoption
DH = R / "archivo/historia"
append(DH / "sesiones.md", "# Sesiones\n", "\n## 2026-11-14\nTema: cierre.\nSesión de: Dani Prueba · plugin 1.26.5\n")
# an old root's challenges (2.0.0 no longer reads them): they must not break anything
OS = R / "operacion/soporte"
write(R / "ventas/cuentas/decisiones-2026.md", "---\nestado: vigente\n---\n# Decisiones archivadas\n\n## 2026-10-06 · Mantenemos el precio\nDecidió: x.\nResponde a: operacion/soporte#2026-10-03\n")
append(OS / "decisiones.md", "# Decisiones\n", "\n## 2026-11-12 · Cuestionamiento: segundo\nPlanteó: Ana Prueba.\nCuestiona a: ventas/cuentas#2026-09-21\n"
       "\n## 2026-11-12 · Cuestionamiento: primero\nPlanteó: Ana Prueba.\nCuestiona a: ventas/cuentas#2026-09-21\n")
append(VC / "decisiones.md", "# Decisiones\n", "\n## 2026-11-13 · Respondemos al segundo\nDecidió: x.\nResponde a: operacion/soporte#2026-11-12-2\n")
for f in (R / "ventas/cuentas/decisiones-2026.md", OS / "decisiones.md", VC / "decisiones.md"):
    os.utime(f, (old, old))

before = {p: p.stat().st_mtime for p in R.rglob("*") if p.is_file()}
run = lambda *a: subprocess.run([sys.executable, str(MAINT), str(R), "--hoy", "2026-11-17", "--plugin", "1.26.6", *a], capture_output=True, text=True)
r = run("--cuenta", "ana@ejemplo.test")
o = r.stdout
sec = lambda o, n: o.split("=== " + n)[1].split("\n=== ")[0] if "=== " + n in o else ""

print("maintenance.py: the context owner looks at the whole root")
ok(r.returncode == 0, f"runs on the test root ({r.stderr[-300:]})")
ok("administers the folder" in sec(o, "ACCOUNT"), "the context owner's account is recognized")
ok("SECRETO-NOMINA" in o and "SECRETO-PRECIOS" in o, "what is restricted is looked at: whoever administers reads it all")
ad = sec(o, "ADOPTION")
ok("Carla Prueba · last session on 2026-11-16 in ventas/cuentas · plugin 1.25.0 (older than yours, 1.26.6)" in ad, "a «sin consola» session counts, with its plugin")
ok("Mariana Ruiz · last session on 2026-11-15" in ad, "a session signed with the alias counts for its person")
ok("Ana Prueba · last session on 2026-11-15" not in ad and "Ana Prueba · last session on 2026-11-16" not in ad, "Mariana's session is not counted for Ana")
ok("Dani Prueba · last session on 2026-11-14 in archivo/historia" in ad, "a finished project's session counts for adoption")
ok("Saúl" not in ad.split("not counted")[0] and "«baja»: Saúl Prueba" in ad, "someone marked «baja» does not come out as without sessions")
ok("«Ana López»" in ad, "a signature that is nobody's in the register is reported")
es = sec(o, "WAITING")
ok("waits for Beto Prueba" in es and "Que Beto firme" in es, "a step with a unique first name is recognized")
ok("waits for Ana Prueba" not in es, "Ana runs ventas/cuentas: a step that names her does not wait for her «in other people's projects»")
ok("waiting for you" not in es, "nothing waits for the account here")
ok("=== CUESTIONAMIENTOS" not in o and "Cuestiona a" not in o, "challenges left in 2.0.0: an old root's «Cuestiona a:» and «Responde a:» lines are read as plain text, with no block of their own")
cf = sec(o, "CONFLICTS")
ok("nota (1).md" in cf and "resolucion-de-conflictos" not in cf and "contrato (2).pdf" not in cf, f"only conflicted copies with their original beside them ({cf.strip()})")
ss = sec(o, "NO_SESSION")
ok("nota-nueva.md · changed on 2026-11-16 at 19:30" in ss, f"the date goes in the organization's zone, not in UTC ({ss.strip()[:200]})")
ok("personas/nomina" not in ss, "what a migration writes is not work without a session")
ok("revisa los permisos" in sec(o, "NOT_REVIEWED"), "the permissions are reported as not reviewed")
ok(all(p.stat().st_mtime == m for p, m in before.items()), "writes nothing")

print("maintenance.py: another account, only its own")
r = run("--cuenta", "carla@ejemplo.test")
o = r.stdout
ok(r.returncode == 0 and "does not administer the folder" in sec(o, "ACCOUNT") and "ventas (collaborates)" in sec(o, "ACCOUNT"), "the account says what is its own")
ok("SECRETO-PRECIOS" not in o and "SECRETO-NOMINA" not in o and "nomina" not in o and "precios" not in o, "nothing restricted it does not run: neither steps nor names")
ok("the areas that are not this account's" in sec(o, "NOT_REVIEWED"), "says the rest is reviewed by whoever administers")

print("maintenance.py: arguments and paths")
r = subprocess.run([sys.executable, str(MAINT), "/tmp/no-es-una-raiz-xyz", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True)
ok(r.returncode == 2 and "Not a root" in r.stdout, "a path that is not a root exits with 2")
for a in (["--cuenta", "ana@ejemplo.test", "--dias", "siete"], ["--cuenta", "ana@ejemplo.test", "--hoy", "17/11/2026"], ["--dias", "7"], ["--cuenta"]):
    r = subprocess.run([sys.executable, str(MAINT), str(R), *a], capture_output=True, text=True)
    ok(r.returncode == 2 and "Traceback" not in r.stderr, f"{' '.join(a)}: clear message and exit 2")
r = run("--cuenta", "ana@ejemplo.test", "--tope", "1")
ok("… and " in r.stdout and "--tema" in r.stdout, "with many, each topic is capped and says how many more")

print("The maintenance's trail (1.26.8)")
fixed_ = write(VC / "taller/arreglada.md", "---\nestado: borrador\nactualizado: 2026-11-16\nbasado_en: []\n---\n# x\n") or (VC / "taller/arreglada.md")
t_fixed = datetime.datetime(2026, 11, 16, 19, 50, tzinfo=MX).timestamp()
os.utime(fixed_, (t_fixed, t_fixed))
append(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16 (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: taller/arreglada.md (cabecera)\n"
       "Último cierre: " + datetime.datetime.fromtimestamp(last, MX).isoformat(timespec="seconds") + "\nEscrita: "
       + datetime.datetime(2026, 11, 16, 19, 55, tzinfo=MX).isoformat() + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n")
t_entry = datetime.datetime(2026, 11, 16, 20, 0, tzinfo=MX).timestamp()
os.utime(VC / "sesiones.md", (t_entry, t_entry))
ss = sec(run("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" not in ss, f"what the maintenance fixed does not count ({ss.strip()[:300]})")
ok("nota-nueva.md · changed on 2026-11-16 at 19:30" in ss and "last close (2026-11-16)" in ss, "another person's work after the last real close still comes out, even if the log is newer")
t_other = datetime.datetime(2026, 11, 16, 21, 0, tzinfo=MX).timestamp()
os.utime(fixed_, (t_other, t_other))
ss = sec(run("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" in ss, "if someone changes it after the fix, it comes out again")
# a second fix, of another file and later, does not cover again what Carla changed after the first
append(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16 (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: taller/otra.md (cabecera)\n"
       "Último cierre: " + datetime.datetime.fromtimestamp(last, MX).isoformat(timespec="seconds") + "\nEscrita: "
       + datetime.datetime(2026, 11, 16, 22, 0, tzinfo=MX).isoformat() + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n")
os.utime(VC / "sesiones.md", (t_other + 3600, t_other + 3600))
ss = sec(run("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" in ss and "nota-nueva.md" in ss, "a second fix does not cover what another person changed after the first")
append(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-17 (tarea)\nTema: lo marcado como hecho en el tablero.\n")
os.utime(VC / "sesiones.md", (t_other + 7200, t_other + 7200))
ss = sec(run("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("nota-nueva.md" in ss and "last close (2026-11-16)" in ss, "a task on top neither: the last close is still the real one")
adoption_ = sec(run("--cuenta", "ana@ejemplo.test", "--tema", "ADOPCION").stdout, "ADOPTION")
ok("mantenimiento de Ana" not in adoption_ and "Ana Prueba · last session on 2026-11-16" not in adoption_, f"the entry does not count as anybody's session in adoption ({adoption_.strip()[:300]})")
G.rename(R / "guia (1).md")
r = run("--cuenta", "ana@ejemplo.test")
ok(r.returncode == 1 and "guia.md is missing" in r.stdout, "a root that lost guia.md says so, it does not stay silent")
(R / "guia (1).md").rename(G)

print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
