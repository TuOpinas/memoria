#!/usr/bin/env python3
"""Tests the development kit's warning in open.py (1.27; the five-key section, 2.0.0): only in a project with the «## Desarrollo» section, one line
per reason with the pieces it lacks, and a root without it sees nothing new (tecnologia/metodologia-desarrollo#2026-11-18-4
and #2026-11-19-2).

Use: python3 tests/session/test_development.py
Copies the made-up root of tests/board/root to a temporary folder, puts the section in ventas/cuentas and checks what
the opening warns about.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
OPEN = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def root():
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    shutil.copytree(HERE.parent / "board" / "root", r)
    return r


def open_(r, project="ventas/cuentas", account="ana@ejemplo.test"):
    p = subprocess.run([sys.executable, str(OPEN), str(r), project, "--cuenta", account], capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def warnings(o):
    m = re.search(r"=== WARNINGS\n(.*?)(?=\n=== |\Z)", o, re.S)
    return [l[2:] for l in (m.group(1) if m else "").split("\n") if l.startswith("- ")]


def kit(r, **lines):
    base = {"Repositorios": "acme/app", "Diseño": "por crear", "Prototipos": "por crear",
            "Acepta": "Ana Prueba (ana@ejemplo.test)", "Audita": "Beto Prueba (beto@ejemplo.test, @beto)",
            "Construye": "Ana Prueba (ana@ejemplo.test, @ana)"}
    base.update(lines)
    p = r / "ventas/cuentas/proyecto.md"
    p.write_text(p.read_text(encoding="utf-8").rstrip() + "\n\n## Desarrollo\n"
                 + "".join(f"{k}: {v}\n" for k, v in base.items() if v is not None), encoding="utf-8")


def kit_warnings(o):
    return [x for x in warnings(o) if x.startswith("Desarrollo")]


print("A root without development projects sees nothing new")
r = root()
c, o = open_(r)
ok(c == 0 and not kit_warnings(o) and "Desarrollo:" not in o, "ventas/cuentas without the section: no warning from the kit")
c, o = open_(r, "operacion/soporte")
ok(c == 0 and "Desarrollo:" not in o, "another project, neither")

print("Just created: everything to be created")
r = root()
kit(r)
c, o = open_(r)
a = kit_warnings(o)
ok(c == 0, "opens without an error")
ok(len(a) == 1 and "Diseño, Prototipos están por crear" in a[0], "the pieces to be created go in one single line")
ok("skills/development/templates/" in a[0], "and it says where the templates are")

print("With the kit set up; the keys from before 2.0.0 warn about nothing")
r = root()
E = "ventas/cuentas/entregables/"
kit(r, **{"Diseño": E + "diseno.md", "Prototipos": E + "prototipo.html · https://ejemplo.test/proto",
          "Paso a Prod": "release de GitHub", "Administra": "Beto Prueba (beto@ejemplo.test, @beto)", "Modelos": "por defecto",
          "Plan": "por crear", "Seguimiento": "por crear"})
for path in (E + "diseno.md", E + "prototipo.html"):
    (r / path).write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n\n# X\n", encoding="utf-8")
c, o = open_(r)
ok(c == 0 and not kit_warnings(o), "nothing missing: no warning from the kit")
ok("GitHub" not in "\n".join(warnings(o)), "the opening does not talk about GitHub")

print("A missing line, a file that does not exist and what cannot be looked at")
r = root()
kit(r, **{"Diseño": "ventas/cuentas/entregables/no-esta.md",
          "Prototipos": "personas/nomina/proto.html · ventas/cuentas/entregables/proto.html", "Acepta": None})
c, o = open_(r)
a = kit_warnings(o)
ok(any("Diseño (ventas/cuentas/entregables/no-esta.md), Prototipos (ventas/cuentas/entregables/proto.html) apuntan a un archivo que no existe" in x for x in a),
   "the files that do not exist, together in one line")
ok(any("Acepta no tiene su línea en la sección" in x for x in a), "a missing line")
ok(any("no se pudo comprobar" in x and "personas/nomina/proto.html" in x for x in a), "someone else's restricted area is not opened nor taken as missing")
ok(not any("personas/nomina/proto.html" in x and "no existe" in x for x in a), "and it does not come out as not existing")

print("What the section says and is not understood")
r = root()
kit(r, **{"Repositorios": "https://github.com/acme/app", "Construye": "Ana Prueba (ana en el correo)",
          "Diseño": "ventas/cuentas/taller/no-esta.md"})
c, o = open_(r)
a = kit_warnings(o)
ok(not any("Repositorios" in x and "vacía" in x for x in a), "a GitHub link in Repositorios is understood")
ok(any("en la sección" in x and "ana en el correo" in x for x in a), "a badly written person is reported")
ok(any("Diseño (ventas/cuentas/taller/no-esta.md) apunta a un archivo que no existe" in x for x in a),
   "the project's own taller is checked")
ok(not any("Acepta" in x for x in a), "the well written people do not come out")
r = root()
kit(r, **{"Repositorios": "acme/app, acme/web"})
a = kit_warnings(open_(r)[1])
ok(not any("Repositorios" in x and "vacía" in x for x in a) and any("acme/app, acme/web" in x for x in a),
   "a value that is not understood is reported once, without taking it as empty")
r = root()
kit(r, **{"Acepta": "por crear", "Diseño": "x/y.md", "Prototipos": "x/y.md"})
(r / "x").mkdir(); (r / "x/y.md").write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n", encoding="utf-8")
c, o = open_(r)
a = kit_warnings(o)
ok(any("Acepta está por crear." in x for x in a) and not any("plantillas" in x for x in a), "a role to be created is not sent templates")

print("The section after «Quién participa» does not change who writes")
c, o = open_(r, account="beto@ejemplo.test")
ok(re.search(r"=== ACCOUNT IN THE PROJECT\nbeto@ejemplo.test: (?!collaborates in this project)", o) is not None,
   "Beto, who is only in «Audita», does not become a collaborator in the project")

print("The repositories are connected on opening (1.29.1, P23)")


def repos_step(o):
    m = re.search(r"=== RESPONSE[^\n]*\n(.*?)(?=\n=== |\Z)", o, re.S)
    return [l for l in (m.group(1) if m else "").split("\n") if "Before working, connect each repository" in l]


r = root()
c, o = open_(r)
ok(c == 0 and not repos_step(o), "without the section, the RESPONSE asks to connect nothing")
kit(r, **{"Repositorios": "https://github.com/acme/app.git · acme/web"})
c, o = open_(r)
p_ = repos_step(o)
ok(c == 0 and len(p_) == 1 and "(acme/app · acme/web)" in p_[0], "one step, with each repository as organization/repository, also the one pasted as a link")
ok(p_ and "remotely" in p_[0] and "one line" in p_[0] and "reason" in p_[0], "says development is remote and how to report the one that could not be connected")
r = root()
kit(r, **{"Repositorios": "por crear"})
ok(not repos_step(open_(r)[1]), "with «Repositorios: por crear», nothing to connect")
c, o = open_(r, "ventas/cuentas", "beto@ejemplo.test")
ok(c == 0, "opens the same with another account")

print()
print("All good." if not failures else f"{failures} failure(s).")
sys.exit(1 if failures else 0)
