#!/usr/bin/env python3
"""Tests open.py (the session opening in one call) against the made-up root of tests/board/root.

Use: python3 tests/session/test_open.py
Copies the root to a temporary folder with fixed file dates (everything from 2026-08-01 except a deliverable touched today),
like the board's test.sh, and checks what comes out and, above all, what must not come out.
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import guia_122, raiz_migrada

HERE = pathlib.Path(__file__).resolve().parent
OPEN = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
tmp = pathlib.Path(tempfile.mkdtemp())
R = tmp / "raiz"
shutil.copytree(HERE.parent / "board" / "root", R)
old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for d, _, fs in os.walk(R):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
os.utime(R / "ventas/cuentas/entregables/kit-cuentas.md", None)
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def open_(*a):
    r = subprocess.run([sys.executable, str(OPEN), str(R), *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def open_without_root(*a):
    r = subprocess.run([sys.executable, str(OPEN), *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


print("Open a session in one call")
c, o = open_()
ok(c == 0 and "=== METHOD" in o and "=== GUIDE" in o and "PREMISAS" not in o, "without a project: level 0 (method and guide); premises left in 2.0.0, base/premisas.md is not read")
ok("`ventas/cuentas/`" in o and "`operacion/soporte/`" in o, "without a project: lists each area's projects as area/project")
ok("personas/ · restringida" in o and "nomina" not in o, "without a project: of a restricted area only its name and its owner")
ok("futura/ · aún no se creó, no está sincronizada en esta computadora o la cuenta no tiene acceso; responde Ana Prueba" in o, "an area of the map without a folder says the three causes and who answers for it")

print("Minimal opening")
c, o = open_("--minima", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "=== METHOD" in o and "=== ORGANIZATION\nOrganización de prueba" in o, "carries the method's version and the organization's name")
ok("=== GUIDE" not in o and "Quién responde" not in o, "without the whole guia.md")
ok("`ventas/cuentas/`" in o and "personas/ · restringida" in o and "nomina" not in o, "one line per project; of someone else's restricted area, only its name")
ok("legal/ · restringida a Ana Prueba y Beto Prueba; si hace falta acceso, se pide a Beto Prueba" in o, "someone else's restricted area without a folder comes out restricted, with who reads it and the owner without their notes")
ok("=== CLAUDE OUTPUTS" in o and "2 loose files" in o and "propuesta-NOMBRE-SUELTO.pdf" not in o, "counts what is loose in «Claude outputs», without opening it or listing the names in the minimal one (1.24.9)")
c, o = open_()
ok("=== CLAUDE OUTPUTS" in o and "propuesta-NOMBRE-SUELTO.pdf" in o, "without a project it also lists what is loose in «Claude outputs»")
c, o = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("=== CLAUDE OUTPUTS" in o and "2 archivos sueltos" in o and o.rindex("=== CLAUDE OUTPUTS") > o.index("=== WARNINGS"),
   "on opening a project it also lists what is loose in «Claude outputs», at the end (the first answer always says it)")
c, o = open_("ventas/cuentas", "--minima", "--cuenta", "ana@ejemplo.test")
ok("=== PROJECT " not in o and "=== WARNINGS" not in o, "with a project passed, the minimal one does not open it")
c, o = open_("--minima", "--cuenta", "beto@ejemplo.test")
ok("`personas/nomina/`" in o and "`personas/sueldos/`" in o, "of a restricted area of the account, its projects")
ok("legal/ · es de esta cuenta, pero su carpeta aún no se creó" in o, "a restricted area of the account without a folder: it does not call it restricted to its owner")
ok("=== CLAUDE OUTPUTS\n(not shown to this account" in o and "propuesta-NOMBRE-SUELTO.pdf" not in o,
   "to an account that is not the context owner's it does not list «Claude outputs»")
c, o = open_("--minima", "--cuenta", "eva@ejemplo.test")
ok("legal/ · es de esta cuenta, pero su carpeta aún no se creó" in o, "nor to someone who collaborates in it")
c, o = open_("legal/contratos", "--cuenta", "beto@ejemplo.test")
ok("area.md could not be read: es de esta cuenta, pero su carpeta aún no se creó" in o, "on opening a project, the same reason as the board with the account")
ok("=== DECISIONS" not in o and "=== SESSIONS" not in o, "without a project no record is read")

c, o = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "=== PROJECT ventas/cuentas/proyecto.md" in o, "with a project: its proyecto.md")
dec = o.split("=== DECISIONS")[1].split("=== SESSIONS")[0]
ok(sum(1 for l in dec.split("\n") if l.startswith("## ")) == 5, "the five most recent decisions and no more")
ses = o.split("=== SESSIONS")[1].split("=== DELIVERABLES")[0]
ok(sum(1 for l in ses.split("\n") if l.startswith("## ")) <= 3, "at most three sessions")
ok("SECRETO-RESTRINGIDO" not in o, "the content of restringido/ never comes out")
ok("ana@ejemplo.test: writes in ventas (owner), operacion (owner)" in o and "the context owner's" in o, "says where the account writes and whether it answers for the context")
ok("Cuestionamiento" not in o.split("=== WARNINGS")[1] and "premisa P" not in o.split("=== WARNINGS")[1], "challenges and premises left in 2.0.0: an old root's «Cuestiona a:» lines give no warning and no error")
ok("Borrador viejo: entregables/borrador-viejo.md" in o, "warns of the draft older than 30 days")
ok("Puede estar desfasado: entregables/kit-cuentas.md" in o, "warns of the deliverable with a base newer than itself")
ok("Trabajo sin sesión" in o and "kit-cuentas.md" in o, "warns of the work without a session")
import re as _re
ok(bool(_re.search(r"Qué y cuándo: .*kit-cuentas\.md \(20\d\d-\d\d-\d\d \d\d:\d\d\)", o)) and "Quién lo cambió no consta" in o, "says which file changed, with date and time, and that who is not recorded")
ok("=== ACCOUNT IN THE PROJECT\nana@ejemplo.test: owner of the area" in o and "=== RECORDS" in o and "sesiones.md: 20" in o, "says the account's role in the project and each record's time")
c, oc = open_("ventas/cuentas", "--cuenta", "carla@ejemplo.test")
ok("carla@ejemplo.test: writes in ventas (collaborates)" in oc and "carla@ejemplo.test: collaborates in the area" in oc and "the context owner's" not in oc, "a collaborator in the area writes in it, without being its owner or answering for the context")
c, od = open_("operacion/soporte", "--cuenta", "dani@ejemplo.test")
ok("dani@ejemplo.test: writes in operacion/soporte (collaborates in the project)" in od and "dani@ejemplo.test: collaborates in this project" in od, "a collaborator in a single project writes in that project and in no area")
c, ob = open_("ventas/cuentas", "--cuenta", "beto@ejemplo.test")
ok("beto@ejemplo.test: does not write here" in ob, "an account of another area does not write in this project")
c, oa = open_("ventas/cuentas", "--cuenta", "carla@")
ok("carla@: writes in no area" in oa, "the collaborator's account is also compared whole")
c, o3 = open_("ventas/cuentas")
ok("=== ACCOUNT" not in o3, "without an account, no areas of its own")

c, o = open_("operacion/soporte")
warn = o.split("=== WARNINGS")[1]
ok("Le afecta una decisión de ventas/cuentas" in warn, "warns of other projects' decisions that name it in «Afecta a:» since its last work session (a «(tarea)» entry does not count as a session)")
ok("Decisión recuperada" not in o and "TRABAJO-CUENTAS" not in o, "of other projects it reads neither whole sessions nor whole decisions")
c, o = open_("ventas/precios")
ok(c == 0, "a project declared restricted that the account can read opens")
c, o = open_("ventas/no-existe")
ok("proyecto.md could not be read" in o, "a project that does not exist is reported and it stops")
ok("=== RESPONSE" in o and "| Decisionbits ·" in o and "«ventas/no-existe» is not found" in o and "la cola del tablero" not in o, "and even so it prints the RESPONSE with the box, which asks which one it was, without the board's queue (1.24.9)")
c, o = open_("cuentas")
ok(c == 0 and "=== PROJECT ventas/cuentas/proyecto.md" in o, "a name without an area opens the project that carries that title, «Cuentas» (1.32.3, P47)")
c, o = open_("compras")
ok(c == 0 and "«compras» is not found" in o and "=== PROJECT " not in o,
   "a name without an area that is no project's title does not open: it is reported and asked about (1.32.3, P47)")
c, o = open_("Soporte", "--cuenta", "dani@ejemplo.test")
ok("dani@ejemplo.test: writes in operacion/soporte (collaborates in the project)" in o,
   "by the title, someone who collaborates only in the project writes in it, as by the folder (1.32.3)")
_cs = R / "ventas/cuentas/proyecto.md"; _cs_old = _cs.read_text(encoding="utf-8")
_cs.write_text(_cs_old.replace("\n# Cuentas\n", "\n# Cuentas Grandes\n", 1), encoding="utf-8")
c, o = open_("Cuentas", "grandes")
ok(c == 0 and "=== PROJECT ventas/cuentas/proyecto.md" in o, "a title of several words also opens without quotes (1.32.3)")
c, o = open_("cuentas")
ok(c == 0 and "=== PROJECT ventas/cuentas/proyecto.md" in o, "with no title that matches, a project's folder alone opens it (1.32.3)")
_sp = R / "operacion/soporte/proyecto.md"; _sp_old = _sp.read_text(encoding="utf-8")
_sp.write_text(_sp_old.replace("\n# Soporte\n", "\n# cuentas\n", 1), encoding="utf-8")
c, o = open_("cuentas")
ok(c == 0 and "=== PROJECT " not in o and "operacion/soporte/" in o and "ventas/cuentas/" in o and "is not found" not in o,
   "a project's title that is another one's folder opens neither: it asks which (1.32.3)")
_cs.write_text(_cs_old.replace("\n# Cuentas\n", "\n# Las cuentas por cobrar de la organización. Segunda parte del cierre\n", 1), encoding="utf-8")
c, o = open_()
ok(any("«Las cuentas por cobrar de la organización. Segunda parte del cierre»" in l and "`ventas/cuentas/`" in l for l in o.splitlines()),
   "a long title with «. » does not leave the list's line without its folder (1.32.3)")
_cs.write_text(_cs_old, encoding="utf-8"); _sp.write_text(_sp_old, encoding="utf-8")
# cases the review of 1.14.8 found, on the same copy
(R / "ventas/oculto/decisiones.md").write_text((R / "ventas/oculto/decisiones.md").read_text(encoding="utf-8")
    + "\n## 2026-10-15 · Algo de un proyecto fuera del índice\nDecidió: Ana Prueba\nPor qué: prueba.\nAfecta a: operacion/soporte (SECRETO-OCULTO)\n", encoding="utf-8")
c, o = open_("operacion/soporte")
ok("SECRETO-OCULTO" not in o, "a decision of a project that is not in its area's index does not come out in the warnings")
g = (R / "guia.md").read_text(encoding="utf-8")
(R / "guia.md").write_text(g.replace("Contexto común: Ana Prueba", "Contexto común (`guia.md` y `base/`): Ana Prueba."), encoding="utf-8")
c, o = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("the context owner's" in o, "recognizes the context owner with the line the new template writes")
# what the quality review of 1.14.10 found, on the same copy
d = (R / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
(R / "ventas/cuentas/decisiones.md").write_text(d.replace("# Decisiones\n", "# Decisiones\n\n## 2026-13-45 · Fecha inválida\nDecidió: Ana Prueba\nPor qué: prueba.\nAfecta a: operacion/soporte\n", 1), encoding="utf-8")
c, o = open_("ventas/cuentas")
dec = o.split("=== DECISIONS")[1].split("=== SESSIONS")[0]
ok("2026-13-45" not in dec.split("## ")[1], "an entry with an invalid date is not sorted as the most recent")
c, o = open_("operacion/soporte")
warn = o.split("=== WARNINGS")[1]
ok("#2026-13-45" not in warn and "Una entrada sin fecha válida de ventas/cuentas" in warn, "an entry without a valid date has no identifier: it is warned about as such, not cited nor taken as seen")
for pl, expected in (("1.14.10 · huella f8f19e3", "ROOT BEHIND"), ("1.11.0 · huella", "ROOT BEHIND"), ("1.10.9 · huella abc", "PLUGIN BEHIND")):
    c, o = open_("--plugin", f"# Método de trabajo · versión {pl}")
    ok(f"Verdict: {expected}" in o, f"numeric version verdict: plugin {pl.split(' ')[0]} against root 1.11.0 without fingerprint → {expected}")
(R / "metodo.md").write_text("# Método de trabajo · versión 1.14.9 · huella f8f19e3 · x\n", encoding="utf-8")
c, o = open_("--plugin", "# Método de trabajo · versión 1.14.9 · huella f8f19e3")
ok("Verdict: UP TO DATE" in o, "same version and same fingerprint: UP TO DATE")
c, o = open_("--plugin", "# Método de trabajo · versión 1.14.9 · huella 000000")
ok("Verdict: SAME VERSION, DIFFERENT FINGERPRINT" in o, "same version with another fingerprint: not touched")
print("The minimal opening's response, already decided (1.24.8)")
PL = "# Método de trabajo · versión 99.0.0 · huella abc1234"
_, o = open_("--minima", "--cuenta", "ana@ejemplo.test", "--plugin", PL, "--origen", "/Users/ana/Library/CloudStorage/GoogleDrive-ana@ejemplo.test/Shared drives/Prueba")
r_ = o.split("=== RESPONSE")[1] if "=== RESPONSE" in o else ""
ok(r_.startswith(" (the minimal opening") and o.rindex("=== RESPONSE") > o.rindex("=== CLAUDE OUTPUTS"), "the minimal one ends with its RESPONSE")
ok("| Decisionbits · Organización de prueba · v99.0.0 |\n|---|" in r_, "the box with the organization and the version that will remain after copying metodo.md")
ok("**Claude outputs:** 2 archivos sueltos" in r_ and "uno parece confidencial" in r_, "the «Claude outputs» row, with what looks confidential by its name")
ok("--metodo-para-subir" in r_ and "device_commit_files" in r_ and "METODO_DESCARGA" not in r_ and "Permisos de Drive" not in r_ and "¿Coloco ahora lo que hay en Claude outputs?" in r_, "the steps: copy the method without downloading anything (1.25.1), without offering the permissions (2.0.0) and the final question")
ok(r_.index("--metodo-para-subir") < r_.index("Answer what was asked") < r_.index("¿Coloco ahora"), "in order: before answering, answering, and at the end")
ok("ventas/cuentas" not in r_, "the response does not repeat the list of projects")
_, o = open_("--minima", "--cuenta", "beto@ejemplo.test", "--plugin", "# Método de trabajo · versión 1.0.0 · huella abc1234")
r_ = o.split("=== RESPONSE")[1]
ok("Claude outputs" not in r_ and "metodo-para-subir" not in r_ and "Permisos" not in r_, "to another account, with the plugin behind: without Claude outputs, without copying and without permissions")
ok("**Método:** esta carpeta usa una versión del método más nueva que la de tu Claude" in r_, "the plugin behind is a row of the box")
_, o = open_("--minima", "--cuenta", "nadie@ejemplo.test")
ok("No escribes en ninguna área: dime en cuál trabajas." in o.split("=== RESPONSE")[1], "an account without an area says so in a row")
_, o = open_("--minima", "--cuenta", "ana@ejemplo.test")
ok(all(len(l) <= 140 for l in o.split("=== PROJECTS BY AREA")[1].split("=== CLAUDE")[0].splitlines()), "in the minimal one, each project in a short line")

# a folder that is not a root, or that the console does not see: it says so in one line, without the conversation checking it first
nr_ = tmp / "no-raiz"; nr_.mkdir()
r_ = subprocess.run([sys.executable, str(OPEN), str(nr_), "--minima"], capture_output=True, text=True)
ok(r_.returncode == 0 and r_.stdout.startswith("NOT A ROOT:"), "a folder without guia.md or metodo.md: «NOT A ROOT», without an error")
r_ = subprocess.run([sys.executable, str(OPEN), "/Users/nadie/Documents/Otra", "--minima"], capture_output=True, text=True, env={**os.environ, "HOME": str(tmp / "casa-sin-mnt")})
ok(r_.returncode == 0 and r_.stdout.startswith("NO CONSOLE:") and "container" in r_.stdout and "sin-consola-sesion" not in r_.stdout, "a folder the console does not see: «NO CONSOLE» and that the session opens in the container (2.0.0)")
_, o = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("la cola del tablero" not in o.split("=== RESPONSE")[1] and "queue.md" not in o.split("=== RESPONSE")[1], "the full opening no longer looks at the board's queue (2.0.0, P59)")

print("The opening in the container")
G = "/Users/ana/Library/CloudStorage/GoogleDrive-ana@ejemplo.test/Shared drives/Prueba"
_, o = open_("--minima", "--cuenta", "ana@ejemplo.test", "--origen", G)
ok("PERMISOS:" not in o, "the opening no longer offers to review the permissions (2.0.0, P55)")
# the minimal opening in the container (1.24.9): with the «Claude outputs» listing it gives its row with a date, and with the root
# behind it leaves the plugin's metodo.md in an outputs folder and asks to write it with device_commit_files
import json as _json, tempfile as _tf
_d = pathlib.Path(_tf.mkdtemp())
(_d / "co.json").write_text(_json.dumps({"entries": [{"name": "propuesta-x.pdf", "type": "file", "mtimeMs": 1793600000000},
                                                     {"name": "sub", "type": "dir"}, {"name": ".DS_Store", "type": "file", "mtimeMs": 1}]}), encoding="utf-8")
_pl = (OPEN.parents[2] / "metodo.md").read_text(encoding="utf-8").split("\n", 1)[0]
_outputs = _d / "salidas"; _outputs.mkdir(); os.environ["MEMORIA_SALIDAS"] = str(_outputs)
_, o = open_("--minima", "--sin-fechas", "--cuenta", "ana@ejemplo.test", "--plugin", _pl, "--origen", "/Users/ana/Prueba", "--outputs", str(_d / "co.json"))
ok("**Claude outputs:** 2 archivos sueltos, el último del 2026-11-0" in o and "uno parece confidencial" in o, "without a console, with --outputs, the «Claude outputs» row carries its date and counts top-level files and folders, without the hidden ones (1.24.9)")
_r = re.search(r"devicePath «([^»]+)»", open_("--minima", "--sin-fechas", "--cuenta", "ana@ejemplo.test", "--plugin", _pl, "--origen", "C:\\Users\\ana\\Mi unidad\\Prueba\\")[1])
ok(bool(_r) and _r.group(1) == "C:\\Users\\ana\\Mi unidad\\Prueba\\metodo.md", f"on Windows, devicePath with backslashes (1.24.9) ({_r.group(1) if _r else None})")
_m = re.search(r"stagedPath «([^»]+)» and devicePath «/Users/ana/Prueba/metodo.md»", o)
ok(bool(_m) and pathlib.Path(_m.group(1)).read_text(encoding="utf-8").startswith(_pl), "and with the root behind it asks for device_commit_files of the plugin's metodo.md, already copied (1.24.9)")
ok("METODO_DESCARGA" not in o.split("=== RESPONSE")[1] and "metodo-para-subir" not in o.split("=== RESPONSE")[1], "without downloading anything on the computer")
# the same path for the full opening with a console (1.25.1): --metodo-para-subir prints the copy's path, and nothing if it does not match
_c, _o2 = open_without_root("--metodo-para-subir", "--plugin", _pl)
ok(_c == 0 and _o2.strip() == (_m.group(1) if _m else "") and pathlib.Path(_o2.strip()).is_file(), "--metodo-para-subir prints the same copy of the plugin's metodo.md (1.25.1)")
_c, _o3 = open_without_root("--metodo-para-subir", "--plugin", "# Método de trabajo · versión 0.0.1 · huella 0000000")
ok(_c == 1 and not _o3.strip(), "and with another first line it prints nothing and exits with 1")
if _m:
    shutil.rmtree(pathlib.Path(_m.group(1)).parent, ignore_errors=True)
os.environ.pop("MEMORIA_SALIDAS", None); shutil.rmtree(_d, ignore_errors=True)

print("Warnings between areas and the context owner (1.16)")
c, o_soporte = open_("operacion/soporte", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "Respondieron tu cuestionamiento" not in o_soporte.split("=== WARNINGS")[1], "an old «Responde a:» is plain text: no warning")
dec = R / "ventas/cuentas/decisiones.md"
t_ = dec.read_text(encoding="utf-8"); i_ = t_.index("\n## ") + 1
dec.write_text(t_[:i_] + "## 2026-10-12 · Todo soporte recibe copia de las propuestas\nDecidió: Ana Prueba\nPor qué: prueba.\nAfecta a: operacion/ (el área entera)\n\n## 2026-10-11 · Otra que no es para soporte\nDecidió: Ana Prueba\nPor qué: prueba.\nAfecta a: operacionx/ · operacion/soportex\n\n" + t_[i_:], encoding="utf-8")
c, oa_ = open_("operacion/soporte", "--cuenta", "ana@ejemplo.test")
warn_ = oa_.split("=== WARNINGS")[1]
ok("ventas/cuentas#2026-10-12" in warn_ and "ventas/cuentas#2026-10-11" not in warn_, "a decision that points to the whole area warns in its projects; a similar name does not")
g = R / "guia.md"
g.write_text(re.sub(r"^Contexto común.*$", "Contexto común (`guia.md` y `base/`): Carla Prueba (carla@ejemplo.test).\nZona horaria: Asia/Tokyo", g.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
c, or_ = open_("ventas/cuentas", "--cuenta", "carla@ejemplo.test")
ok(c == 0 and "it is the context owner's" in or_, "the context owner with their account in «Contexto común» is recognized even if they own no area")
c, on_ = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("zona horaria" not in on_.split("=== GUIDE")[0] + on_.split("=== GUIDE")[-1].split("\n")[0], "a valid zone does not warn")
g.write_text(g.read_text(encoding="utf-8").replace("Zona horaria: Asia/Tokyo", "- **Zona horaria:** `Europe/Madridd`"), encoding="utf-8")
c, oz_ = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok(c == 0 and "(aviso: la zona horaria «Europe/Madridd» de guia.md no es una zona válida" in oz_, "a badly written zone, even with a bullet, bold and quotes, is warned about and the usual one is used")
ok("es la del responsable de contexto" not in on_, "with an account in «Contexto común», owning an area with the same name is no longer enough")
print("Two e-mails in the Cuenta cell, without «colabora:» (what Escuela Fácil reported)")
g_ = (R / "guia.md").read_text(encoding="utf-8")
row_ = next(l for l in g_.split("\n") if l.startswith("| `ventas/`"))
cs_ = row_.split("|"); cs_[4] = " carla@ejemplo.test, agustin@ejemplo.test "
(R / "guia.md").write_text(g_.replace(row_, "|".join(cs_)), encoding="utf-8")
c, oc_ = open_("--cuenta", "agustin@ejemplo.test")
ok(c == 0 and "agustin@ejemplo.test: writes in no area" in oc_, "fails closed: nobody owns an area with two e-mails without «colabora:»")
ok("está en la fila de «ventas»" in oc_.split("=== RESPONSE")[1] and "colabora: otro@" in oc_, "and says so, with how to write it, to the account in that cell, as a row of the RESPONSE")
c, ob_ = open_("--cuenta", "nadie@ejemplo.test")
ok("está en la celda Cuenta" not in ob_, "an account that is not in the cell is not told")
(R / "guia.md").write_text(g_, encoding="utf-8")
print("Drive conflict copies")
c, oa_ = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
ok("Copia en conflicto" not in oa_, "without copies, there is no warning")
shutil.copy(R / "ventas/cuentas/sesiones.md", R / "ventas/cuentas/sesiones (1).md")
shutil.copy(R / "ventas/area.md", R / "ventas/area [Conflict].md")
(R / "ventas/cuentas/notas (1).md").write_text("x", encoding="utf-8")   # without the original beside it: not a conflict
c, oa_ = open_("ventas/cuentas", "--cuenta", "ana@ejemplo.test")
warn_ = oa_.split("=== WARNINGS")[1]
ok("«sesiones (1).md» junto a «sesiones.md»" in warn_ and "«area [Conflict].md» junto a «area.md»" in warn_, "warns of the project's copy and the area's")
ok("notas (1).md" not in warn_, "a copy without its original beside it does not count")
ok(warn_.strip().split("\n")[1].lstrip("- ").startswith("Copia en conflicto"), "and it goes first")
for f_ in ("ventas/cuentas/sesiones (1).md", "ventas/area [Conflict].md", "ventas/cuentas/notas (1).md"):
    (R / f_).unlink()
print("The 1.22 guia.md: «Responsable» and the «Acceso» column")
g = R / "guia.md"; g_old = g.read_text(encoding="utf-8")
new = guia_122(g_old)
g.write_text(new, encoding="utf-8")
c, o = open_("--cuenta", "ana@ejemplo.test")
ok(c == 0 and "personas/ · restringida a Dirección" in o and "nomina" not in o and "futura/ · es de esta cuenta" in o, "with «Acceso», what is restricted comes from that column and «Quién la lee» says to whom")
ok("(aviso: la fila" not in o and "ana@ejemplo.test: writes in ventas (owner)" in o, "six-column rows are read and «Responsable» counts as «Dueño»")
ok("=== ESTRUCTURA" not in o and "ANTERIOR" not in o and "Migrar ahora" not in o, "old forms left in 2.0.0: the opening neither detects them nor offers a migration")
g.write_text(new.replace("| Dirección | Restringida |", "| Restringida: dirección |  |"), encoding="utf-8")
c, o = open_("--cuenta", "carla@ejemplo.test", "--minima")
ok("personas/ · restringida" in o and "nomina" not in o, "an empty «Acceso» cell does not open the area: the «Quién la lee» rule applies")
g.write_text(g_old, encoding="utf-8")
c, o = open_("--minima")
ok(c == 0 and "=== ESTRUCTURA" not in o, "without --cuenta, neither")
print("The minimal opening does not go down to the projects (1.22.1)")
RM, _ = raiz_migrada()
_code = (
    "import sys, runpy\n"
    "n = [0]\n"
    "def h(ev, args):\n"
    "    if ev == 'open' and str(args[0]).endswith('proyecto.md'): n[0] += 1\n"
    "sys.addaudithook(h)\n"
    "sys.argv = [sys.argv[1], sys.argv[2], '--minima', '--cuenta', 'ana@ejemplo.test']\n"
    "try:\n    runpy.run_path(sys.argv[0], run_name='__main__')\n"
    "except SystemExit: pass\n"
    "print('LEIDOS', n[0])\n")
o = subprocess.run([sys.executable, "-c", _code, str(OPEN), str(RM)], capture_output=True, text=True).stdout
ok("LEIDOS 0" in o, "without opening any proyecto.md, also in an area without Estatus (archivo/)" + ("" if "LEIDOS 0" in o else f" ({o.splitlines()[-1:]})"))
print("The main administrator is one single person (1.22.2)")
RX = pathlib.Path(tempfile.mkdtemp()) / "raiz"; shutil.copytree(HERE.parent / "board" / "root", RX)
(RX / "guia.md").write_text((RX / "guia.md").read_text(encoding="utf-8").replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: Beto Prueba"), encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(RX), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("guia.md nombra a dos personas" in o, "if guia.md names another person to administer, the context owner is told")
o = subprocess.run([sys.executable, str(OPEN), str(HERE.parent / "board" / "root"), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("nombra a dos personas" not in o, "and if it is the same, not")
for adm_, ctx_, expected_two in (("Ana Prueba (lleva también ventas, personas)", "Contexto común: Ana Prueba", False),
                            ("ana@ejemplo.test", "Contexto común: Ana Prueba", False),
                            ("ana.drive@gmail.com", "Contexto común: Ana Prueba (ana@ejemplo.test).\nEn Drive: ana@ejemplo.test es ana.drive@gmail.com", False),
                            ("Beto Prueba (con ayuda de ana@ejemplo.test)", "Contexto común: Ana Prueba", True),
                            ("Ana Prueba y, como suplente, Beto Prueba", "Contexto común: Ana Prueba", True)):
    (RX / "guia.md").write_text((HERE.parent / "board" / "root" / "guia.md").read_text(encoding="utf-8").replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: " + adm_).replace("Contexto común: Ana Prueba", ctx_), encoding="utf-8")
    o = subprocess.run([sys.executable, str(OPEN), str(RX), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
    ok(("nombra a dos personas" in o) == expected_two, f"«{adm_}» against «{ctx_.split(chr(10))[0]}»: {'two' if expected_two else 'one'}")
# a person with two accounts in «Quién es quién» is still one, with either of the two in the line (1.26.1)
sys.path.insert(0, str(HERE.parent)); from common import raiz_125 as _r125
R2C, _ = _r125(); _g = R2C / "guia.md"
_g.write_text(_g.read_text(encoding="utf-8").replace("- Ana Prueba · ana@ejemplo.test\n", "- Ana Prueba · cuentas: ana@ejemplo.test, ana@otra.test · en Drive: ana@otra.test\n").replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: Ana Prueba (ana@otra.test)"), encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(R2C), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("nombra a dos personas" not in o, "a person's second account in «Administra la carpeta»: one single person")
print("The archived records (1.23)")
RA = tmp / "raiz-archivada"
shutil.copytree(HERE.parent / "board" / "root", RA)
for d, _, fs in os.walk(RA):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
pc_ = RA / "ventas/cuentas"
year_ = time.strftime("%Y")
(pc_ / f"decisiones-{year_}.md").write_text((pc_ / "decisiones.md").read_text(encoding="utf-8"), encoding="utf-8")
(pc_ / "decisiones-2020.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n## 2020-01-02 · DECISION-DE-2020\nDecidió: Ana Prueba\nPor qué: vieja.\nAfecta a: operacion/soporte\n", encoding="utf-8")
(pc_ / "decisiones.md").write_text(f"---\nestado: vigente\n---\n# Decisiones\n\nArchivado: decisiones-{year_}.md.\n", encoding="utf-8")
for f in ("decisiones.md", f"decisiones-{year_}.md", "decisiones-2020.md"):
    os.utime(pc_ / f, (old, old))
o = subprocess.run([sys.executable, str(OPEN), str(RA), "operacion/soporte"], capture_output=True, text=True).stdout
ok("Le afecta una decisión de ventas/cuentas" in o.split("=== WARNINGS")[1] and "DECISION-DE-2020" not in o, "a decision archived this year still warns whoever it names in «Afecta a:»; the one from years ago is not read")
o = subprocess.run([sys.executable, str(OPEN), str(RA), "ventas/cuentas"], capture_output=True, text=True).stdout
dec_ = o.split("=== DECISIONS")[1].split("=== SESSIONS")[0]
ok("(none)" not in dec_ and "## 2026-" in dec_, "the most recent decisions come out even if the live record was just archived")

print("The change of year (1.24.8)")
# on January 1st: the previous year's record was already archived and its last day has two entries. The second is still
# «-2», comes out as new for whoever has not opened a session since then and its warning cites the identifier with the old year
RY = tmp / "raiz-anio"
shutil.copytree(HERE.parent / "board" / "root", RY)
prev_ = str(int(time.strftime("%Y")) - 1)
pv_ = RY / "ventas/cuentas"
(pv_ / f"decisiones-{prev_}.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n"
    f"## {prev_}-12-31 · LA-SEGUNDA-DEL-DIA\nDecidió: Ana Prueba\nPor qué: cierre de año.\nAfecta a: operacion/soporte (cambia el horario)\n\n"
    f"## {prev_}-12-31 · LA-PRIMERA-DEL-DIA\nDecidió: Ana Prueba\nPor qué: cierre de año.\n", encoding="utf-8")
(pv_ / "decisiones.md").write_text(f"---\nestado: vigente\n---\n# Decisiones\n\nArchivado: decisiones-{prev_}.md.\n", encoding="utf-8")
ps_ = RY / "operacion/soporte/sesiones.md"
ps_.write_text(re.sub(r"## 20\d\d-", f"## {int(prev_) - 1}-", ps_.read_text(encoding="utf-8")), encoding="utf-8")
for d, _, fs in os.walk(RY):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
o = subprocess.run([sys.executable, str(OPEN), str(RY), "operacion/soporte"], capture_output=True, text=True).stdout
warn_ = o.split("=== WARNINGS")[1]
ok(f"ventas/cuentas#{prev_}-12-31-2" in warn_ and "LA-SEGUNDA-DEL-DIA" in warn_, "the decision of December 31st, already archived, warns as new and with its «-2» of the previous year")
ok("LA-PRIMERA-DEL-DIA" not in warn_, "the first of the day, which does not name the project, does not warn")

print("The first paragraph of guia.md with the folder's part in the same sentence (1.24.8)")
# without «;»: what says what the organization is stays and it is not asked to be written; if the sentence only talks about the folder, it is
RP = tmp / "raiz-parrafo"; shutil.copytree(HERE.parent / "board" / "root", RP)
gp_ = (RP / "guia.md").read_text(encoding="utf-8")
for p1_, asks in (("Acme fabrica muebles para oficinas en Monterrey, como explica `guia.md`.", False),
                  ("Sigue el método del plugin `memoria`, porque la ventaja es la misma.", True)):
    (RP / "guia.md").write_text(gp_.replace("Raíz inventada para probar el tablero. Ningún dato es real.", p1_), encoding="utf-8")
    o = subprocess.run([sys.executable, str(OPEN), str(RP), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
    ok(("no dice qué es la organización" in o) == asks, f"«{p1_[:40]}…»: {'asked to write it' if asks else 'not asked'}")

print("The inventory, the cap on next steps and the uncited notes (1.26.3)")
RI = tmp / "raiz-inventario"; shutil.copytree(HERE.parent / "board" / "root", RI)
pi_ = RI / "ventas/cuentas"
pro_ = (pi_ / "proyecto.md").read_text(encoding="utf-8")
steps_ = "".join(f"- PASO-{i:02d} del plan.\n  detalle sangrado del paso {i:02d}\n" for i in range(1, 15))
(pi_ / "proyecto.md").write_text(re.sub(r"(## Siguientes pasos\n)(.*?)(?=\n## |\Z)", lambda m_: m_.group(1) + steps_, pro_, flags=re.S), encoding="utf-8")
(pi_ / "decisiones-2019.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n## 2019-01-01 · VIEJA\nDecidió: Ana Prueba\n", encoding="utf-8")
(pi_ / "taller" / "revisiones-de-calidad").mkdir()
(pi_ / "taller" / "revisiones-de-calidad" / "revision-de-calidad-1-0-0.md").write_text("---\nestado: vigente\n---\n# Informe\n", encoding="utf-8")
(pi_ / "taller" / "nota-citada.md").write_text("---\nestado: borrador\nactualizado: 2026-09-30\naportacion: CITADA-EN-PROYECTO\n---\n# x\n", encoding="utf-8")
(pi_ / "proyecto.md").write_text((pi_ / "proyecto.md").read_text(encoding="utf-8").replace("## Siguientes pasos\n", "## Siguientes pasos\n- Leer `taller/nota-citada.md` antes de seguir.\n"), encoding="utf-8")
(pi_ / "fuentes").mkdir()
(pi_ / "fuentes" / "inventario.md").write_text("# Inventario\n\n| Archivo | Qué es |\n|---|---|\n| a.pdf | uno |\n| b.pdf | dos |\n", encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(RI), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
pr_ = o.split("=== PROJECT")[1].split("=== ACCOUNT IN THE PROJECT")[0]
ok("PASO-09" in pr_ and "PASO-10" not in pr_ and "detalle sangrado del paso 09" in pr_, "the opening prints ten steps (with each one's indented part) and not the eleventh")
ok("and 5 more steps in proyecto.md" in pr_ and "## Quién participa" in pr_, "counts the steps it did not print and goes on with the next section")
ok("PASO-14" in (pi_ / "proyecto.md").read_text(encoding="utf-8"), "the file is not touched")
inv_ = o.split("=== INVENTORY")[1].split("=== WARNINGS")[0]
ok("decisiones: 5 entries" in inv_ and "decisiones-2019.md" in inv_ and "VIEJA" not in o, "counts the decisions and names the old archived one without reading it")
ok("taller/: 4 notes" in inv_ and "1 file that is not a note" in inv_ and "1 review reports" in inv_, f"counts the notes and, apart, the review reports ({inv_.strip()[:200]})")
ok("CITADA-EN-PROYECTO" in inv_ and "fuentes/inventario.md: 2 rows" in inv_ and "decisiones: 5 entries, 5 in decisiones.md" in inv_, "gives the recent notes' contribution and the rows of the fuentes inventory")
warn_ = o.split("=== WARNINGS")[1]
loose_ = next((l for l in warn_.split("\n") if "Notas de taller que nada cita" in l), "")
ok(loose_ and "nota-citada" not in loose_ and "revision-de-calidad" not in loose_ and "nota-anterior" not in loose_,
   f"a note cited in proyecto.md, the review reports and the replaced ones are not loose notes ({loose_[:160]})")
ok("taller/borradores/nota-sub.md" in loose_, "a note in a subfolder that nothing cites, is")
ok("boceto.xlsx" not in loose_, "a file that is not a note is not warned about as loose")
# the ways of citing that the opening and the close must read the same (review of 1.26.3, findings 3 and 4)
(pi_ / "entregables" / "anexos" / "con-base.md").write_text("---\nestado: borrador\nactualizado: 2026-10-01\nbasado_en:\n- ventas/cuentas/taller/n-sub.md\n---\n# x\n", encoding="utf-8")
(pi_ / "taller" / "revisiones-de-calidad" / "revision-de-calidad-1-0-0.md").write_text("---\nestado: vigente\nbasado_en:\n  - taller/n-informe.md\n---\n# Informe\n", encoding="utf-8")
for n_ in ("n-sub", "n-informe", "n-comillas", "n-negrita", "n-relativa"):
    (pi_ / "taller" / f"{n_}.md").write_text("---\nestado: borrador\nactualizado: 2026-10-01\n---\n# x\n", encoding="utf-8")
(pi_ / "proyecto.md").write_text((pi_ / "proyecto.md").read_text(encoding="utf-8").replace("## Siguientes pasos\n", "## Siguientes pasos\n- Leer «taller/n-comillas.md» y **taller/n-negrita.md**, como dice ../taller/n-relativa.md.\n"), encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(RI), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
loose_ = next((l for l in o.split("=== WARNINGS")[1].split("\n") if "Notas de taller que nada cita" in l), "")
ok(all(x not in loose_ for x in ("n-sub", "n-comillas", "n-negrita", "n-relativa")), f"a deliverable in a subfolder, «», ** and ../ count as a citation ({loose_[:200]})")
ok("n-informe" in loose_, "a review report does not cite: the note only it names is still loose")
o_ = subprocess.run([sys.executable, str(OPEN), str(RI), "ventas/margenes", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("Notas de taller que nada cita" not in o_ and "=== INVENTORY" in o_, "a project without taller gives no warning and has its inventory")

print("Decisions written after the log's last entry (1.26.4)")
import json as _json
RS = tmp / "raiz-sin-cierre"; shutil.copytree(HERE.parent / "board" / "root", RS)
ps_ = RS / "ventas/cuentas"
now_ = time.time()
for d, _, fs in os.walk(RS):
    for f in fs:
        os.utime(os.path.join(d, f), (now_ - 7200, now_ - 7200))
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("Decisiones sin sesión" not in o, "with the log and the decisions at the same time there is no warning")
os.utime(ps_ / "decisiones.md", (now_ - 7200 + 30, now_ - 7200 + 30))
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("Decisiones sin sesión" not in o, "half a minute later neither: it is what a close of an earlier plugin takes, which wrote the decisions at the end")
dp_ = ps_ / "decisiones.md"
dp_.write_text(dp_.read_text(encoding="utf-8").replace("# Decisiones\n", "# Decisiones\n\n## 2099-01-01 · DECISION-SUELTA de la sesión sin cerrar\nDecidió: Ana Prueba\nPor qué: x.\n", 1), encoding="utf-8")
os.utime(dp_, (now_ - 600, now_ - 600))
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
warn_ = o.split("=== WARNINGS")[1]
line_ = next((l for l in warn_.split("\n") if "Decisiones sin sesión" in l), "")
ok(line_ and "DECISION-SUELTA" in line_ and "Cliente Uno se atiende desde ventas" not in line_, f"a decision written after the log is warned about, with its title and without the earlier ones ({line_[:200]})")
ok(not re.search(r"Trabajo sin sesión por fecha de archivo[^\n]*decisiones", warn_), "it is not repeated in the warning of work without a session by day")
# without a console, with the computer's listing
lst_ = tmp / "listado.json"
lst_.write_text(_json.dumps({"entries": [{"name": "proyecto.md", "type": "file", "mtimeMs": (now_ - 7200) * 1000},
                                          {"name": "sesiones.md", "type": "file", "mtimeMs": (now_ - 7200) * 1000},
                                          {"name": "decisiones.md", "type": "file", "mtimeMs": (now_ - 600) * 1000}]}), encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test", "--sin-fechas", "--listado", str(lst_)], capture_output=True, text=True).stdout
ok("Decisiones sin sesión" in o.split("=== WARNINGS")[1] and "DECISION-SUELTA" in o, "without a console, with the listing, the same warning")
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test", "--sin-fechas"], capture_output=True, text=True).stdout
ok("Decisiones sin sesión" not in o, "without a console and without a listing it does not guess")
lst2_ = tmp / "listado-truncado.json"
lst2_.write_text(_json.dumps({"truncated": True, "entries": _json.loads(lst_.read_text(encoding="utf-8"))["entries"]}), encoding="utf-8")
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test", "--sin-fechas", "--listado", str(lst2_)], capture_output=True, text=True).stdout
ok("Decisiones sin sesión:" not in o and "60000" in o, "a truncated listing is not used, and the manual text says to compare the two dates")
# the one the last entry already tells is not a candidate; if none is left, there is no warning
sp_ = ps_ / "sesiones.md"
sp_.write_text(sp_.read_text(encoding="utf-8").replace("# Sesiones\n", "# Sesiones\n\n## 2099-01-01\nTema: x.\nAvances: se decidió «DECISION-SUELTA de la sesión sin cerrar».\n", 1), encoding="utf-8")
os.utime(sp_, (now_ - 7200, now_ - 7200))
o = subprocess.run([sys.executable, str(OPEN), str(RS), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
ok("Decisiones sin sesión" not in o, "a decision the last entry already tells is not warned about (file dates moved)")

print("The maintenance's trail (1.26.8)")
import datetime as _dt
RM = tmp / "raiz-mantenimiento"; shutil.copytree(HERE.parent / "board" / "root", RM)
pm_ = RM / "ventas/cuentas"
now_ = time.time()
for d, _, fs in os.walk(RM):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
T0 = now_ - 7200   # the last real close
os.utime(pm_ / "sesiones.md", (T0, T0))
# the maintenance puts a header on a note and changes a deliverable's date, and leaves its entry
(pm_ / "taller/nota-anterior.md").write_text("---\nestado: borrador\nactualizado: " + _dt.date.today().isoformat() + "\nbasado_en: []\n---\n# Nota\n", encoding="utf-8")
os.utime(pm_ / "taller/nota-anterior.md", (now_ - 3700, now_ - 3700))
bv_ = pm_ / "entregables/borrador-viejo.md"
bv_.write_text(bv_.read_text(encoding="utf-8").replace("actualizado: 2026-08-01", "actualizado: 2099-01-01"), encoding="utf-8")
os.utime(bv_, (now_ - 3700, now_ - 3700))
since_ = _dt.datetime.fromtimestamp(T0).astimezone().isoformat(timespec="seconds")
written_ = _dt.datetime.fromtimestamp(now_ - 3600).astimezone().isoformat(timespec="seconds")
sm_ = pm_ / "sesiones.md"
sm_.write_text(sm_.read_text(encoding="utf-8").replace("# Sesiones\n", "# Sesiones\n\n## 2099-01-01 (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\n"
               "Arregló: taller/nota-anterior.md (cabecera), entregables/borrador-viejo.md (cabecera)\nÚltimo cierre: " + since_ + "\nEscrita: " + written_ + "\nSesión de: mantenimiento de Ana Prueba · plugin 1.26.8\n", 1), encoding="utf-8")
os.utime(sm_, (now_ - 3600, now_ - 3600))


def open_m(*extra):
    return subprocess.run([sys.executable, str(OPEN), str(RM), "ventas/cuentas", "--cuenta", "ana@ejemplo.test", *extra], capture_output=True, text=True).stdout


o = open_m()
warn_ = o.split("=== WARNINGS")[1].split("\n=== ")[0]
_ts = "\n".join(l for l in warn_.split("\n") if "Trabajo sin sesión" in l)
ok("nota-anterior" not in _ts and "borrador-viejo" not in _ts, "what the maintenance fixed does not come out as work without a session: " + " | ".join(l for l in warn_.split("\n") if "nota-anterior" in l or "borrador-viejo" in l))
ses_ = o.split("=== SESSIONS")[1].split("\n=== ")[0]
ok("## 2099-01-01 (mantenimiento)" not in ses_ and "## 2026-10-01 (propuesta enviada)" in ses_, "the entry does not take a session's place among the three recent ones")
ok("maintenance fixes since your last session" in ses_ and "2099-01-01 (mantenimiento) · fixed taller/nota-anterior.md" in ses_, f"but it says in one line what it fixed ({ses_[-300:]})")
# a board task on top of the fix does not undo it
sm_.write_text(sm_.read_text(encoding="utf-8").replace("# Sesiones\n", "# Sesiones\n\n## 2099-01-02 (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
os.utime(sm_, (now_ - 3500, now_ - 3500))
o = open_m()
_ts = "\n".join(l for l in o.split("=== WARNINGS")[1].split("\n") if "Trabajo sin sesión" in l)
ok("nota-anterior" not in _ts and "borrador-viejo" not in _ts, f"with a task on top, what was fixed still does not come out ({_ts[:300]})")
# without a console, with the listing: the deliverable given a header does not come out either
lst_e = tmp / "listado-e.json"
lst_e.write_text(_json.dumps({"entries": [{"name": "proyecto.md", "type": "file", "mtimeMs": old * 1000},
                                           {"name": "sesiones.md", "type": "file", "mtimeMs": (now_ - 3500) * 1000},
                                           {"name": "decisiones.md", "type": "file", "mtimeMs": old * 1000},
                                           {"name": "entregables/borrador-viejo.md", "type": "file", "mtimeMs": (now_ - 3700) * 1000},
                                           {"name": "taller/nota-anterior.md", "type": "file", "mtimeMs": (now_ - 3700) * 1000}]}), encoding="utf-8")
o = open_m("--sin-fechas", "--listado", str(lst_e))
_ts = "\n".join(l for l in o.split("=== WARNINGS")[1].split("\n") if "Trabajo sin sesión" in l)
ok("borrador-viejo" not in _ts and "nota-anterior" not in _ts, f"without a console, with the listing, the deliverable given a header does not come out ({_ts[:300]})")
# Carla's work after the last real close: a note the maintenance does not name and a decision without a session
(pm_ / "taller/nota-precios.md").write_text("Carla, sin sesión.\n", encoding="utf-8")
os.utime(pm_ / "taller/nota-precios.md", (now_ - 3000, now_ - 3000))
dm_ = pm_ / "decisiones.md"
dm_.write_text(dm_.read_text(encoding="utf-8").replace("# Decisiones\n", "# Decisiones\n\n## 2099-01-01 · DECISION-DE-CARLA sin cerrar\nDecidió: Carla Prueba\nPor qué: x.\n", 1), encoding="utf-8")
os.utime(dm_, (now_ - 5000, now_ - 5000))   # after the last close, before the maintenance's entry
o = open_m()
warn_ = o.split("=== WARNINGS")[1].split("\n=== ")[0]
ok("taller/nota-precios.md" in warn_, "another person's work the entry does not name still comes out")
ok("Decisiones sin sesión" in warn_ and "DECISION-DE-CARLA" in warn_, f"and their decision without a session too, even if the log is newer ({warn_[:400]})")
os.utime(pm_ / "taller/nota-anterior.md", (now_ - 100, now_ - 100))   # someone changes it after the fix
o = open_m()
ok("taller/nota-anterior.md" in "\n".join(l for l in o.split("=== WARNINGS")[1].split("\n") if "Trabajo sin sesión" in l), "a fixed file someone changed afterwards comes out again")
# without a console, with the listing
lst_m = tmp / "listado-m.json"
lst_m.write_text(_json.dumps({"entries": [{"name": "proyecto.md", "type": "file", "mtimeMs": old * 1000},
                                           {"name": "sesiones.md", "type": "file", "mtimeMs": (now_ - 3600) * 1000},
                                           {"name": "decisiones.md", "type": "file", "mtimeMs": (now_ - 5000) * 1000},
                                           {"name": "taller/nota-anterior.md", "type": "file", "mtimeMs": (now_ - 3700) * 1000},
                                           {"name": "taller/nota-precios.md", "type": "file", "mtimeMs": (now_ - 3000) * 1000}]}), encoding="utf-8")
o = open_m("--sin-fechas", "--listado", str(lst_m))
warn_ = o.split("=== WARNINGS")[1].split("\n=== ")[0]
_ts = "\n".join(l for l in warn_.split("\n") if "Trabajo sin sesión" in l)
ok("nota-precios" in _ts and "nota-anterior" not in _ts and "DECISION-DE-CARLA" in warn_, f"without a console, with the listing, the same ({warn_[:400]})")
o = open_m("--sin-fechas")
warn_ = o.split("=== WARNINGS")[1].split("\n=== ")[0]
ok("No cuentan, porque los arregló el mantenimiento" in warn_ and str(int(T0 * 1000))[:9] in warn_, "without a listing, the manual text says what to discount and which time to compare the decisions with")

shutil.rmtree(tmp, ignore_errors=True)
print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
