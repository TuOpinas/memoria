#!/usr/bin/env python3
"""Prueba maintenance.py (skill session, anexo maintenance.md, 1.26.6): los seis temas de uso, sin escribir, con las
reglas de los demás scripts para lo restringido y las personas (revisión de la 1.26.6, segunda vuelta).

Uso: python3 tests/session/test_maintenance.py
"""
import datetime, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import raiz_migrada

AQUI = pathlib.Path(__file__).resolve().parent
MANT = AQUI.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "maintenance.py"
MIG = AQUI.parent / "tools" / "migrate_structure.py"
fallos = 0


def ok(c, t):
    global fallos
    print(("  bien  " if c else "  FALLA ") + t); fallos += 0 if c else 1


def escribir(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(t, encoding="utf-8")


def anadir(p, despues, texto):
    t = p.read_text(encoding="utf-8")
    assert despues in t, (p, despues)
    p.write_text(t.replace(despues, despues + texto, 1), encoding="utf-8")


R, _ = raiz_migrada()
subprocess.run([sys.executable, str(MIG), str(R), "--cuenta", "ana@ejemplo.test", "--personas", "--plugin", "1.26.0",
                "--nombres", "carla@ejemplo.test=Carla Prueba,eva@ejemplo.test=Eva Prueba"], capture_output=True, text=True)
G = R / "guia.md"
anadir(G, "- Dani Prueba · dani@ejemplo.test", "\n- Mariana Ruiz · mariana@ejemplo.test · también: Mari\n- Saúl Prueba · saul@ejemplo.test · baja 2026-09-01\n")
# un área con «Acceso» en negrita: restringida igual, como en open.py
g = G.read_text(encoding="utf-8")
g = g.replace("| `personas/` | Nómina y contratos del equipo | Beto Prueba |  | Restringida: dirección | Restringida |",
              "| `personas/` | Nómina y contratos del equipo | Beto Prueba |  | dirección | **Restringida** |")
G.write_text(g, encoding="utf-8")

viejo = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for f in R.rglob("*"):
    os.utime(f, (viejo, viejo))
VC = R / "ventas/cuentas"
anadir(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16\nTema: x.\nAvances: y.\nSesión de: Carla Prueba · plugin 1.25.0 · sin consola\n"
       "\n## 2026-11-15\nTema: x.\nSesión de: Mari · plugin 1.26.6\n")
anadir(VC / "proyecto.md", "## Siguientes pasos\n", "- Que Beto firme el anexo de nómina.\n- Revisar con Ana el margen.\n- Llamar a Mariana Ruiz por el contrato.\n")
anadir(R / "ventas/precios/proyecto.md", "## Siguientes pasos\n", "- SECRETO-PRECIOS: que Carla Prueba apruebe el 40 %.\n")
anadir(R / "personas/nomina/proyecto.md", "## Siguientes pasos\n", "- SECRETO-NOMINA: que Eva Prueba firme el finiquito.\n")
escribir(VC / "taller/nota (1).md", "x")
escribir(VC / "taller/nota.md", "x")
escribir(VC / "taller/resolucion-de-conflictos.md", "x")
escribir(VC / "fuentes/contrato (2).pdf", "x")
for f in list(R.rglob("*")):
    if f.stat().st_mtime > viejo + 1:
        os.utime(f, (viejo, viejo))
from zoneinfo import ZoneInfo
MX = ZoneInfo("America/Mexico_City")
ultimo = datetime.datetime(2026, 11, 16, 17, 0, tzinfo=MX).timestamp()
os.utime(VC / "sesiones.md", (ultimo, ultimo))
# un archivo de la tarde del día del cierre, después de él: en UTC ya es «mañana», en la zona de la organización no
tarde = escribir(VC / "taller/nota-nueva.md", "---\nestado: borrador\n---\n# x\n") or (VC / "taller/nota-nueva.md")
t_ = datetime.datetime(2026, 11, 16, 19, 30, tzinfo=MX).timestamp()   # 01:30 del 17 en UTC
os.utime(tarde, (t_, t_))
# un proyecto terminado con una sesión de esta semana: cuenta para la adopción
DH = R / "archivo/historia"
anadir(DH / "sesiones.md", "# Sesiones\n", "\n## 2026-11-14\nTema: cierre.\nSesión de: Dani Prueba · plugin 1.26.5\n")
# an old root's challenges (2.0.0 no longer reads them): they must not break anything
OS = R / "operacion/soporte"
escribir(R / "ventas/cuentas/decisiones-2026.md", "---\nestado: vigente\n---\n# Decisiones archivadas\n\n## 2026-10-06 · Mantenemos el precio\nDecidió: x.\nResponde a: operacion/soporte#2026-10-03\n")
anadir(OS / "decisiones.md", "# Decisiones\n", "\n## 2026-11-12 · Cuestionamiento: segundo\nPlanteó: Ana Prueba.\nCuestiona a: ventas/cuentas#2026-09-21\n"
       "\n## 2026-11-12 · Cuestionamiento: primero\nPlanteó: Ana Prueba.\nCuestiona a: ventas/cuentas#2026-09-21\n")
anadir(VC / "decisiones.md", "# Decisiones\n", "\n## 2026-11-13 · Respondemos al segundo\nDecidió: x.\nResponde a: operacion/soporte#2026-11-12-2\n")
for f in (R / "ventas/cuentas/decisiones-2026.md", OS / "decisiones.md", VC / "decisiones.md"):
    os.utime(f, (viejo, viejo))

antes = {p: p.stat().st_mtime for p in R.rglob("*") if p.is_file()}
corre = lambda *a: subprocess.run([sys.executable, str(MANT), str(R), "--hoy", "2026-11-17", "--plugin", "1.26.6", *a], capture_output=True, text=True)
r = corre("--cuenta", "ana@ejemplo.test")
o = r.stdout
sec = lambda o, n: o.split("=== " + n)[1].split("\n=== ")[0] if "=== " + n in o else ""

print("maintenance.py: el responsable de contexto mira la raíz entera")
ok(r.returncode == 0, f"corre sobre la raíz de prueba ({r.stderr[-300:]})")
ok("administers the folder" in sec(o, "ACCOUNT"), "la cuenta del responsable de contexto se reconoce")
ok("SECRETO-NOMINA" in o and "SECRETO-PRECIOS" in o, "lo restringido se mira: quien administra lo lee todo")
ad = sec(o, "ADOPTION")
ok("Carla Prueba · last session on 2026-11-16 in ventas/cuentas · plugin 1.25.0 (older than yours, 1.26.6)" in ad, "una sesión «sin consola» cuenta, con su plugin")
ok("Mariana Ruiz · last session on 2026-11-15" in ad, "una sesión firmada con el alias cuenta para su persona")
ok("Ana Prueba · last session on 2026-11-15" not in ad and "Ana Prueba · last session on 2026-11-16" not in ad, "la sesión de Mariana no se le cuenta a Ana")
ok("Dani Prueba · last session on 2026-11-14 in archivo/historia" in ad, "la sesión de un proyecto terminado cuenta para la adopción")
ok("Saúl" not in ad.split("not counted")[0] and "«baja»: Saúl Prueba" in ad, "quien está de baja no sale como sin sesiones")
ok("«Ana López»" in ad, "una firma que no es de nadie del registro se dice")
es = sec(o, "WAITING")
ok("waits for Beto Prueba" in es and "Que Beto firme" in es, "un paso con el nombre de pila único se reconoce")
ok("waits for Ana Prueba" not in es, "Ana lleva ventas/cuentas: un paso que la nombra no le espera «en proyectos de otros»")
ok("waiting for you" not in es, "a la cuenta no le espera nada aquí")
ok("=== CUESTIONAMIENTOS" not in o and "Cuestiona a" not in o, "challenges left in 2.0.0: an old root's «Cuestiona a:» and «Responde a:» lines are read as plain text, with no block of their own")
cf = sec(o, "CONFLICTS")
ok("nota (1).md" in cf and "resolucion-de-conflictos" not in cf and "contrato (2).pdf" not in cf, f"solo copias en conflicto con su original al lado ({cf.strip()})")
ss = sec(o, "NO_SESSION")
ok("nota-nueva.md · changed on 2026-11-16 at 19:30" in ss, f"la fecha va en la zona de la organización, no en UTC ({ss.strip()[:200]})")
ok("personas/nomina" not in ss, "lo que escribe una migración no es trabajo sin sesión")
ok("revisa los permisos" in sec(o, "NOT_REVIEWED"), "los permisos se dicen como no revisados")
ok(all(p.stat().st_mtime == m for p, m in antes.items()), "no escribe nada")

print("maintenance.py: otra cuenta, solo lo suyo")
r = corre("--cuenta", "carla@ejemplo.test")
o = r.stdout
ok(r.returncode == 0 and "does not administer the folder" in sec(o, "ACCOUNT") and "ventas (collaborates)" in sec(o, "ACCOUNT"), "la cuenta dice qué es suyo")
ok("SECRETO-PRECIOS" not in o and "SECRETO-NOMINA" not in o and "nomina" not in o and "precios" not in o, "nada restringido que no lleve: ni pasos ni nombres")
ok("the areas that are not this account's" in sec(o, "NOT_REVIEWED"), "dice que lo demás lo revisa quien administra")

print("maintenance.py: argumentos y rutas")
r = subprocess.run([sys.executable, str(MANT), "/tmp/no-es-una-raiz-xyz", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True)
ok(r.returncode == 2 and "Not a root" in r.stdout, "una ruta que no es raíz sale con 2")
for a in (["--cuenta", "ana@ejemplo.test", "--dias", "siete"], ["--cuenta", "ana@ejemplo.test", "--hoy", "17/11/2026"], ["--dias", "7"], ["--cuenta"]):
    r = subprocess.run([sys.executable, str(MANT), str(R), *a], capture_output=True, text=True)
    ok(r.returncode == 2 and "Traceback" not in r.stderr, f"{' '.join(a)}: mensaje claro y salida 2")
r = corre("--cuenta", "ana@ejemplo.test", "--tope", "1")
ok("… and " in r.stdout and "--tema" in r.stdout, "con muchos, cada tema se acota y dice cuántos más")

print("El rastro del mantenimiento (1.26.8)")
arr_ = escribir(VC / "taller/arreglada.md", "---\nestado: borrador\nactualizado: 2026-11-16\nbasado_en: []\n---\n# x\n") or (VC / "taller/arreglada.md")
t_arr = datetime.datetime(2026, 11, 16, 19, 50, tzinfo=MX).timestamp()
os.utime(arr_, (t_arr, t_arr))
anadir(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16 (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: taller/arreglada.md (cabecera)\n"
       "Último cierre: " + datetime.datetime.fromtimestamp(ultimo, MX).isoformat(timespec="seconds") + "\nEscrita: "
       + datetime.datetime(2026, 11, 16, 19, 55, tzinfo=MX).isoformat() + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n")
t_ent = datetime.datetime(2026, 11, 16, 20, 0, tzinfo=MX).timestamp()
os.utime(VC / "sesiones.md", (t_ent, t_ent))
ss = sec(corre("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" not in ss, f"lo que arregló el mantenimiento no cuenta ({ss.strip()[:300]})")
ok("nota-nueva.md · changed on 2026-11-16 at 19:30" in ss and "last close (2026-11-16)" in ss, "el trabajo de otra persona después del último cierre real sigue saliendo, aunque la bitácora sea más nueva")
t_otra = datetime.datetime(2026, 11, 16, 21, 0, tzinfo=MX).timestamp()
os.utime(arr_, (t_otra, t_otra))
ss = sec(corre("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" in ss, "si alguien lo cambia después del arreglo, vuelve a salir")
# un segundo arreglo, de otro archivo y más tarde, no vuelve a tapar lo que Carla cambió después del primero
anadir(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-16 (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: taller/otra.md (cabecera)\n"
       "Último cierre: " + datetime.datetime.fromtimestamp(ultimo, MX).isoformat(timespec="seconds") + "\nEscrita: "
       + datetime.datetime(2026, 11, 16, 22, 0, tzinfo=MX).isoformat() + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n")
os.utime(VC / "sesiones.md", (t_otra + 3600, t_otra + 3600))
ss = sec(corre("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("arreglada.md" in ss and "nota-nueva.md" in ss, "un segundo arreglo no tapa lo que otra persona cambió después del primero")
anadir(VC / "sesiones.md", "# Sesiones\n", "\n## 2026-11-17 (tarea)\nTema: lo marcado como hecho en el tablero.\n")
os.utime(VC / "sesiones.md", (t_otra + 7200, t_otra + 7200))
ss = sec(corre("--cuenta", "ana@ejemplo.test", "--tema", "SIN_SESION").stdout, "NO_SESSION")
ok("nota-nueva.md" in ss and "last close (2026-11-16)" in ss, "una tarea encima tampoco: el último cierre sigue siendo el real")
ad_ = sec(corre("--cuenta", "ana@ejemplo.test", "--tema", "ADOPCION").stdout, "ADOPTION")
ok("mantenimiento de Ana" not in ad_ and "Ana Prueba · last session on 2026-11-16" not in ad_, f"la entrada no cuenta como sesión de nadie en la adopción ({ad_.strip()[:300]})")
G.rename(R / "guia (1).md")
r = corre("--cuenta", "ana@ejemplo.test")
ok(r.returncode == 1 and "guia.md is missing" in r.stdout, "una raíz que perdió guia.md lo dice, no se calla")
(R / "guia (1).md").rename(G)

print("\nTodo bien." if not fallos else f"\n{fallos} fallos.")
sys.exit(1 if fallos else 0)
