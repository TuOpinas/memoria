#!/usr/bin/env python3
"""Tests permissions.py against the made-up root of tests/board/root and some made-up Drive permissions.

Use: python3 tests/session/test_permissions.py
"""
import json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import guia_122
HERE = pathlib.Path(__file__).resolve().parent
P = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "permissions.py"
R = HERE.parent / "board" / "root"
failures = 0
def ok(c, t):
    global failures
    print(("  ok    " if c else "  FAIL  ") + t); failures += 0 if c else 1
def run(drive):
    f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(drive))
    r = subprocess.run([sys.executable, str(P), str(R), "--drive", str(f)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr
u = lambda e, r: {"email": e, "role": r}
BASE = [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "reader"), u("eva@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader")]
def good_drive():
    return {"raiz": {"permisos": BASE},
            "areas": {"ventas": {"permisos": BASE[:1] + [u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "fileOrganizer")], "limitada": False},
                      "personas": {"permisos": [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "fileOrganizer")], "limitada": True},
                      "operacion": {"permisos": BASE, "limitada": False}, "futura": None, "legal": None,
                      "archivo": {"permisos": BASE, "limitada": False}},
            "proyectos": {"ventas/margenes": {"permisos": [], "limitada": True}, "ventas/precios": {"permisos": [], "limitada": True},
                          "operacion/soporte": {"permisos": BASE[:4] + [u("dani@ejemplo.test", "fileOrganizer")], "limitada": False}},
            "restringidos": {"ventas/cuentas": {"permisos": [], "limitada": True}}}

print("Drive permissions against what is declared")
c, o = subprocess.run([sys.executable, str(P), str(R), "--plan"], capture_output=True, text=True).returncode, ""
r = subprocess.run([sys.executable, str(P), str(R), "--plan"], capture_output=True, text=True).stdout
ok("area personas/ (declared restricted)" in r and "restricted folder ventas/cuentas/restringido/" in r and "project operacion/soporte/ (with «Colabora:»)" in r, "the plan names areas, projects with collaborators or restricted ones and restringido/ folders")
c, o = run(good_drive())
ok(c == 0 and "Todo cuadra" in o and "Para cambiar" not in o and "No se pudo mirar personas/bonos/" in o, "with the permissions the folder declares, everything matches, and it says what it could not look at")
d = good_drive(); d["raiz"]["permisos"] = [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "fileOrganizer"), u("carla@ejemplo.test", "reader"), u("eva@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader")]
c, o = run(d)
ok("beto@ejemplo.test tiene el rol de Drive «Gestor de contenido» en toda la carpeta" in o and "Cámbiale el rol de Drive a «Lector» en la raíz y dale el rol de Drive «Gestor de contenido» solo en la carpeta de personas, legal" in o, "someone who writes in the whole drive without administering it: lower them to Lector and give them their area")
d = good_drive(); d["areas"]["ventas"]["permisos"][2] = u("carla@ejemplo.test", "writer")
c, o = run(d)
ok("carla@ejemplo.test (colabora en ventas) tiene el rol de Drive «Colaborador»" in o and "cámbialo a «Gestor de contenido»" in o, "«Colaborador» in the area: does not allow moving or deleting")
# someone who writes in an area without being declared: the role is named as Drive's, and if they must write, «Colaborador» is not enough (1.24)
d = good_drive(); d["areas"]["operacion"]["permisos"] = BASE[:4] + [u("eva@ejemplo.test", "writer")]
c, o = run(d)
ok("eva@ejemplo.test puede escribir en operacion (rol de Drive «Colaborador») y guia.md no lo declara" in o and "súbele el rol a «Gestor de contenido» en esa carpeta" in o, "the «Si sí» of someone who writes without being declared says «Colaborador» is not enough")
d = good_drive(); d["areas"]["operacion"]["permisos"] = BASE[:4] + [u("eva@ejemplo.test", "fileOrganizer")]
c, o = run(d)
ok("eva@ejemplo.test puede escribir en operacion (rol de Drive «Gestor de contenido»)" in o and "súbele el rol" not in o, "with «Gestor de contenido» it does not ask to raise it")
d = good_drive(); d["areas"]["ventas"]["permisos"][2] = u("carla@ejemplo.test", "reader")
c, o = run(d)
ok("carla@ejemplo.test (colabora en ventas) no puede escribir en su área (tiene el rol de Drive «Lector»)" in o, "a collaborator without editing in their area")
d = good_drive(); d["areas"]["ventas"]["permisos"].append(u("eva@ejemplo.test", "fileOrganizer"))
c, o = run(d)
ok("eva@ejemplo.test puede escribir en ventas" in o, "someone who writes in an area without belonging to it")
d = good_drive(); d["areas"]["personas"]["limitada"] = False
c, o = run(d)
ok("El área personas/ está declarada restringida en guia.md, pero en Drive no tiene acceso limitado" in o, "area declared restricted without limited access")
d = good_drive(); d["areas"]["operacion"]["limitada"] = True
c, o = run(d)
ok("El área operacion/ tiene acceso limitado en Drive, pero guia.md no la declara restringida" in o, "limited access without declaring it")
d = good_drive(); d["restringidos"]["ventas/cuentas"]["limitada"] = False
c, o = run(d)
ok("La carpeta restringido/ de ventas/cuentas no tiene acceso limitado" in o, "restringido/ folder without limited access")
d = good_drive(); d["proyectos"]["operacion/soporte"]["permisos"][-1] = u("dani@ejemplo.test", "reader")
c, o = run(d)
ok("dani@ejemplo.test colabora en operacion/soporte pero no puede escribir en su carpeta" in o, "a collaborator in a project without editing in its folder")
d = good_drive(); d["raiz"]["permisos"] = [x for x in BASE if x["email"] != "eva@ejemplo.test"]
c, o = run(d)
ok("eva@ejemplo.test" not in o, "someone who only collaborates in a restricted area is not asked for access to the root")
d = good_drive(); d["raiz"]["permisos"] = [x for x in BASE if x["email"] != "carla@ejemplo.test"]
c, o = run(d)
ok("carla@ejemplo.test aparece en guia.md o en un proyecto, pero no tiene acceso a la carpeta" in o, "someone listed in guia.md without access to the folder")
import shutil
g = good_drive(); g["raiz"]["permisos"] = BASE + [{"email": "equipo@ejemplo.test", "role": "fileOrganizer", "type": "group"}, {"role": "reader", "type": "domain", "domain": "ejemplo.test"}]
c, o = run(g)
ok("El grupo equipo@ejemplo.test tiene el rol de Drive «Gestor de contenido»" in o and "la lee todo el dominio ejemplo.test" in o, "a group that writes and a domain that reads are seen, not dropped")
g["raiz"]["permisos"] = [x for x in g["raiz"]["permisos"] if x.get("email") != "carla@ejemplo.test"]
c, o = run(g)
ok("carla@ejemplo.test aparece en guia.md o en un proyecto y no figura con su correo" in o and "puede entrar por un grupo" in o, "with a group or a domain in the root, someone not listed is not asked to be shared with: it asks to check")
g = good_drive(); g["raiz"]["permisos"] = BASE + [{"role": "writer", "type": "anyone"}]
c, o = run(g)
ok("está abierta a cualquiera con el enlace con el rol de Drive «Colaborador»" in o, "«cualquiera con el enlace» that writes is a change, not a silence")
R3 = pathlib.Path(tempfile.mkdtemp()) / "root"; shutil.copytree(R, R3)
gm = R3 / "guia.md"; gm.write_text(gm.read_text().replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: Juanjo").replace("| ana@ejemplo.test · colabora: carla@ejemplo.test |", "| ana@ejemplo.test, carla@ejemplo.test |", 1))
d = good_drive(); d["areas"]["ventas"]["permisos"] = BASE[:1] + [u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "fileOrganizer")]
f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(d))
o3 = subprocess.run([sys.executable, str(P), str(R3), "--drive", str(f)], capture_output=True, text=True).stdout
ok("No se sabe la cuenta de quien administra la carpeta («Juanjo»" in o3 and "ana@ejemplo.test" in o3.split("se tomó por administrador")[1].split("\n")[0], "without the account of whoever administers, it says who was taken as administrator")
ok("La fila del área ventas/ en guia.md no se deja leer" in o3 and "cámbiale el rol de Drive a «Lector» ahí" not in o3 and "corrige la fila antes de tocar su rol" in o3, "a Cuenta cell that cannot be read tells nobody to be lowered: it asks to fix it")
d = good_drive(); d["areas"]["personas"]["limitada"] = False
c, o = run(d)
ok("aquí no se sabe la cuenta de dirección" in o and "=== ACCIONES" not in o, "what is restricted without limits is reported with who keeps access, and no changes are prepared to apply (P57)")
my_drive = {"raiz": {"permisos": [u("ana@ejemplo.test", "owner"), u("carla@ejemplo.test", "reader"), u("beto@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader")]},
      "areas": {"ventas": {"permisos": [u("ana@ejemplo.test", "owner"), u("carla@ejemplo.test", "writer")], "limitada": False}}}
c, o = run(my_drive)
ok("«Mi unidad»" in o and "carla@ejemplo.test (colabora en ventas)" not in o, "in «Mi unidad», «Editor» is the right role to write in the area")
# what Smile Pill's board taught on 2026-10-23: the Claude account is not the Drive one, the owner «, de forma
# provisional», and an area whose cell says «Sin cuenta de Claude: registra …»
R4 = pathlib.Path(tempfile.mkdtemp()) / "root"; shutil.copytree(R, R4)
gm = R4 / "guia.md"; g = gm.read_text()
g = g.replace("| `ventas/` | Clientes, propuestas y precios | Ana Prueba | ana@ejemplo.test · colabora: carla@ejemplo.test |",
              "| `ventas/` | Clientes, propuestas y precios | Ana Prueba, de forma provisional | ana@ejemplo.test · colabora: carla@ejemplo.test |", 1)
g = g.replace("| `operacion/` | Área de soporte y entregas | Ana Prueba | ana@ejemplo.test |", "| `operacion/` | Área de soporte y entregas | Gabi Prueba | Sin cuenta de Claude: registra Ana Prueba |", 1)
g = g.replace("Administra la carpeta: Ana Prueba", "Administra la carpeta compartida y pone o quita los accesos: Ana Prueba, de forma provisional. Hoy vive en otra unidad.\nEn Drive: ana@ejemplo.test es ana@empresa.test")
gm.write_text(g)
BASE4 = [u("ana@empresa.test", "organizer"), u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "reader"), u("eva@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader"), u("gabi@empresa.test", "reader")]
d = good_drive(); d["raiz"]["permisos"] = BASE4
d["areas"]["ventas"] = {"permisos": BASE4[:1] + [u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "fileOrganizer")], "limitada": False}
d["areas"]["operacion"] = {"permisos": BASE4 + [u("gabi@empresa.test", "fileOrganizer")], "limitada": False}
d["areas"]["futura"] = {"permisos": BASE4, "limitada": False}; d["areas"]["archivo"] = {"permisos": BASE4, "limitada": False}
d = json.loads(json.dumps(d).replace("ana@ejemplo.test", "ana@empresa.test"))
f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(d))
o4 = subprocess.run([sys.executable, str(P), str(R4), "--drive", str(f)], capture_output=True, text=True).stdout
ok("ana@ejemplo.test" not in o4 and "No se sabe la cuenta de quien administra" not in o4, "«En Drive:» translates the Claude account to the Drive one: neither «sin acceso» nor an unknown administrator")
ok("Para cambiar" not in o4, f"with the Drive account declared and the owner «, de forma provisional», nothing to change ({[l for l in o4.split(chr(10)) if l.startswith('- ')][:3]})")
ok("gabi@empresa.test escribe en operacion" in o4 and "el área no declara ninguna cuenta" in o4 and "si es su responsable Gabi Prueba" in o4, "someone who writes in an area without a declared account goes to «Para comprobar», with the owner by name")
d["areas"]["ventas"]["permisos"][0] = u("ana@empresa.test", "reader")
f.write_text(json.dumps(d)); o5 = subprocess.run([sys.executable, str(P), str(R4), "--drive", str(f)], capture_output=True, text=True).stdout
ok("ana@empresa.test (responsable en ventas) no puede escribir en su área (tiene el rol de Drive «Lector»): dale" in o5, "the sentence for someone who cannot write in their area is well formed")
# «En Drive:» with « y », reversed, badly written; and the Claude account that is also in Drive
def with_line(line, drive):
    R5 = pathlib.Path(tempfile.mkdtemp()) / "root"; shutil.copytree(R4, R5)
    g5 = R5 / "guia.md"; g5.write_text(g5.read_text().replace("En Drive: ana@ejemplo.test es ana@empresa.test", line))
    f5 = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f5.write_text(json.dumps(drive))
    return subprocess.run([sys.executable, str(P), str(R5), "--drive", str(f5)], capture_output=True, text=True).stdout
d2 = dict(d); d2["areas"]["ventas"]["permisos"][0] = u("ana@empresa.test", "organizer")
o6 = with_line("En Drive: ana@ejemplo.test es ana@empresa.test y beto@ejemplo.test es beto@ejemplo.test", d2)
ok("Para cambiar" not in o6, "«En Drive:» accepts « y » between pairs")
o7 = with_line("En Drive: ana@empresa.test es ana@ejemplo.test", d2)
ok("está al revés" in o7 and "compártesela" not in o7.split("Para comprobar")[0], "a reversed line is warned about and sharing blindly is not asked")
o8 = with_line("En Drive: ana@ejemplo.test ana@empresa.test; beto", d2)
ok("no da dos correos" in o8 and "compártesela" not in o8.split("Para comprobar")[0], "a stretch that does not give two e-mails is warned about, without asking to share")
d3 = json.loads(json.dumps(d2)); d3["raiz"]["permisos"].append(u("ana@ejemplo.test", "organizer"))
o9 = with_line("En Drive: ana@ejemplo.test es ana@empresa.test", d3)
ok("ana@ejemplo.test tiene" not in o9 and "Para cambiar" not in o9, "the Claude account that is also in Drive is the same person, not someone undeclared")
print("The 1.22 guia.md: «Acceso» and «Responsable»")
BASE[:] = [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "reader"), u("eva@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader")]   # the tests above touch it
import shutil as _sh
R22 = pathlib.Path(tempfile.mkdtemp()) / "root"; _sh.copytree(R, R22)
g = R22 / "guia.md"; t = g.read_text(encoding="utf-8")
t = guia_122(t, personas="Beto Prueba")
g.write_text(t, encoding="utf-8")
f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(good_drive()))
o22 = subprocess.run([sys.executable, str(P), str(R22), "--drive", str(f)], capture_output=True, text=True).stdout
ok("Todo cuadra" in o22 and "Para cambiar" not in o22, "with «Acceso», the same permissions match the same")
d = good_drive(); d["areas"]["personas"]["limitada"] = False; f.write_text(json.dumps(d))
o22 = subprocess.run([sys.executable, str(P), str(R22), "--drive", str(f)], capture_output=True, text=True).stdout
ok("personas/ está declarada restringida en guia.md, pero en Drive no tiene acceso limitado" in o22, "an area «Restringida» in «Acceso» without limited access in Drive is warned about")
d = good_drive(); d["areas"]["ventas"]["limitada"] = True; f.write_text(json.dumps(d))
o22 = subprocess.run([sys.executable, str(P), str(R22), "--drive", str(f)], capture_output=True, text=True).stdout
ok("pon «Restringida» en su columna «Acceso»" in o22, "and the other way round, it is told to mark it in «Acceso»")
print("The main administrator (1.22.2)")
import shutil as _sh2
def run_on(root, drive):
    f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(drive))
    r = subprocess.run([sys.executable, str(P), str(root), "--drive", str(f)], capture_output=True, text=True)
    return r.stdout + r.stderr
RD = pathlib.Path(tempfile.mkdtemp()) / "root"; _sh2.copytree(R, RD)
(RD / "guia.md").write_text((RD / "guia.md").read_text(encoding="utf-8").replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: Beto Prueba"), encoding="utf-8")
ok("son personas distintas" not in run_on(RD, good_drive()), "how guia.md is written is not this check's business (P57): two people in «Quién responde por qué» is said by the opening")
d = good_drive(); d["areas"]["personas"]["permisos"] = [u("beto@ejemplo.test", "fileOrganizer")]
ok("no lee el área restringida" not in run(d)[1], "the drive's administrator inherits access to what is restricted: no warning even if the connector does not list it")
d["raiz"]["permisos"][0] = u("ana@ejemplo.test", "fileOrganizer")
ok("ana@ejemplo.test administra la carpeta y no lee el área restringida personas/" in run(d)[1], "if they are not the drive's administrator and are not in the restricted area, it is said")
d["areas"]["personas"]["permisos"].append({"email": "direccion@ejemplo.test", "role": "reader", "type": "group"})
o_ = run(d)[1]
ok("no lee el área restringida" not in o_ and "puede entrar por un grupo (direccion@ejemplo.test)" in o_, "with a group in the area, it is a note to check, not a finding")
d = good_drive(); d["raiz"]["permisos"] = [u("ana@ejemplo.test", "writer"), u("zoe@ejemplo.test", "owner")] + BASE[1:]
ok("en Drive no es su propietario" in run(d)[1], "in «Mi unidad», whoever administers has to be the owner")

print("A person with two accounts, and the server's account (1.26.1)")
BASE[0] = u("ana@ejemplo.test", "organizer")   # a test above changed it in the shared list
from common import raiz_125
R125, _ = raiz_125()
g125 = R125 / "guia.md"
g125.write_text(g125.read_text(encoding="utf-8").replace("- Ana Prueba · ana@ejemplo.test\n", "- Ana Prueba · cuentas: ana@ejemplo.test, ana@otra.test · en Drive: ana@ejemplo.test\n"), encoding="utf-8")
ok("cuentas: ana@ejemplo.test, ana@otra.test" in g125.read_text(encoding="utf-8"), "(the test root carries Ana with two accounts)")
o = run_on(R125, good_drive())
ok("son personas distintas" not in o and "ana@otra.test" not in o, "two accounts of the same person in «Quién es quién»: one single person, and the Drive one is the one compared")
SA = "org-prueba@proyecto.iam.gserviceaccount.com"
d = good_drive(); d["raiz"]["permisos"] = BASE + [u(SA, "fileOrganizer")]
o = run_on(R125, d)
ok(SA + " tiene el rol de Drive «Gestor de contenido» en toda la carpeta" in o and "«Servidor: " + SA + "»" in o, "an undeclared service account: it asks, with the hint to declare it as the server")
g125.write_text(g125.read_text(encoding="utf-8").replace("Administra la carpeta: Ana Prueba", "Administra la carpeta: Ana Prueba\nServidor: " + SA + " · escribe en nombre de quien entra"), encoding="utf-8")
o = run_on(R125, d)
ok("Para cambiar" not in o and "La cuenta del servidor es " + SA in o, "declared as the server and with «Gestor de contenido» in the drive: nothing to change, neither in the root nor in the areas, and it is named")
d["raiz"]["permisos"][-1] = u(SA, "organizer")
ok("le basta «Gestor de contenido»" in run_on(R125, d), "with «Administrador», that it be lowered")
d["raiz"]["permisos"][-1] = u(SA, "reader")
ok("el servidor no puede guardar ni cerrar sesiones" in run_on(R125, d), "with «Lector», that it be raised")
d["raiz"]["permisos"] = BASE
ok("invítala como «Gestor de contenido»" in run_on(R125, d), "declared and not in the drive, that it be invited")

d["raiz"]["permisos"] = []
o = run_on(R125, d)
ok("invítala" not in o, "without the root's permissions it does not ask to invite the server's account")
# what is not the server's account is not silenced (review of 1.26.1)
def with_server(line):
    g = g125.read_text(encoding="utf-8"); i = g.index("Servidor: ")
    g125.write_text(g[:i] + line + g[g.index("\n", i):], encoding="utf-8")
d = good_drive(); d["raiz"]["permisos"] = BASE + [u(SA, "fileOrganizer"), u("externo@gmail.com", "fileOrganizer")]
with_server("Servidor: " + SA + " · lo lleva externo@gmail.com")
o = run_on(R125, d)
ok("externo@gmail.com tiene el rol de Drive «Gestor de contenido» en toda la carpeta" in o, "another e-mail in the «Servidor:» line is reviewed like anyone")
with_server("Servidor: beto@ejemplo.test")
d = good_drive(); d["raiz"]["permisos"] = [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "fileOrganizer")] + BASE[2:]
o = run_on(R125, d)
ok("beto@ejemplo.test tiene el rol de Drive «Gestor de contenido» en toda la carpeta" in o, "a person of the folder declared as the server is still reviewed")
with_server("Servidor: " + SA)
g125.write_text(g125.read_text(encoding="utf-8").replace("Servidor: " + SA, "Servidor: " + SA + "\nServidor: externo@gmail.com"), encoding="utf-8")
d = good_drive(); d["raiz"]["permisos"] = BASE + [u(SA, "fileOrganizer"), u("externo@gmail.com", "fileOrganizer")]
ok("externo@gmail.com tiene el rol de Drive" in run_on(R125, d), "two «Servidor:» lines: the second does not count")
g125.write_text(g125.read_text(encoding="utf-8").replace("\nServidor: externo@gmail.com", ""), encoding="utf-8")
d = {"raiz": {"permisos": [u("ana@ejemplo.test", "owner"), u(SA, "writer")]}, "areas": {}, "proyectos": {}, "restringidos": {}}
o = run_on(R125, d)
ok("«Mi unidad»" in o and SA + " tiene el rol de Drive «Editor» en toda la carpeta" in o and "conserva «Gestor de contenido»" not in o, "in «Mi unidad» the declared account is reviewed like any other, without the shared drive's hint")
# whoever administers with two accounts without «· en Drive:» is not left unreviewed
g125.write_text(g125.read_text(encoding="utf-8").replace(" · en Drive: ana@ejemplo.test", ""), encoding="utf-8")
d = good_drive(); d["raiz"]["permisos"] = [u("ana@ejemplo.test", "fileOrganizer")] + BASE[1:]
o = run_on(R125, d)
ok("dale el rol de Drive «Administrador»" in o, "whoever administers with two accounts and only one in Drive: that one is looked at")
d["raiz"]["permisos"] = [u("ana@ejemplo.test", "fileOrganizer"), u("ana@otra.test", "reader")] + BASE[1:]
ok("tiene varias cuentas" in run_on(R125, d), "with both in Drive and without «· en Drive:», it asks to say which one they enter with")

print("Whose each change is (P57)")
d = good_drive(); d["areas"]["ventas"]["permisos"][2] = u("carla@ejemplo.test", "writer"); d["raiz"]["permisos"] = [x for x in BASE if x["email"] != "dani@ejemplo.test"]
c, o = run(d)
_groups = o.split("Para cambiar en Drive")[1].split("Para comprobar")[0] if "Para cambiar en Drive" in o else ""
_root = _groups.split("De quien administra la carpeta (Ana Prueba):")[1].split("\nDel área")[0] if "De quien administra la carpeta (Ana Prueba):" in _groups else ""
_sales = _groups.split("Del área ventas/")[1] if "Del área ventas/" in _groups else ""
ok("dani@ejemplo.test" in _root and "carla@ejemplo.test" not in _root, "what is the root's goes to whoever administers the folder, by name")
ok("carla@ejemplo.test (colabora en ventas)" in _sales and "(responde " in _sales.split("\n")[0], "what is an area's goes to its owner, by name")
f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(d))
j = json.loads(subprocess.run([sys.executable, str(P), str(R), "--drive", str(f), "--tablero"], capture_output=True, text=True).stdout)
ok(len(j["de_quien"]) == len(j["cambios"]) and "acciones" not in j and any(x.startswith("del área ventas/") for x in j["de_quien"]), "in the board's JSON, each change with whose it is, and without actions")

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
