#!/usr/bin/env python3
"""What the organization is (1.22.4): guia.md's first paragraph comes out at the top of Inicio only if it talks about the
organization. With the old template's paragraph or with an unfilled slot it does not come out, and Mantenimiento asks for
it; the sentences about the method or its files are removed.

Usage: python3 tests/board/test_what_it_is.py
"""
import json, pathlib, shutil, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import dos_corridas as _dos_corridas
HERE = pathlib.Path(__file__).resolve().parent
GV = HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


def dos_corridas(root, tmp):
    return _dos_corridas(root, tmp, fuera=True)


def generate(paragraph, twice=False, open_=False):
    tmp = pathlib.Path(tempfile.mkdtemp())
    root = tmp / "raiz"; shutil.copytree(HERE / "root", root)
    g = (root / "guia.md").read_text(encoding="utf-8")
    title, rest = g.split("\n", 1)
    old = rest.strip().split("\n\n", 1)
    (root / "guia.md").write_text(title + "\n\n" + paragraph + "\n\n" + old[1], encoding="utf-8")
    subprocess.run([sys.executable, str(GV), str(root), str(tmp / "out"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    if twice:   # the second run reuses the base: «fuera» comes from meta/estado (1.22.4 review, finding 1)
        _, o2, reused = dos_corridas(root, tmp)
        m = json.loads((o2 / "meta" / "estado.json").read_text(encoding="utf-8")); m["_reuso"] = reused
        if not reused: m["fuera"] = m.get("fuera", []) + [{"que_es": True}] * 9   # without reusing, the test tests nothing: it fails
    else:
        m = json.loads((tmp / "out" / "meta" / "estado.json").read_text(encoding="utf-8"))
    if open_:
        r = subprocess.run([sys.executable, str(HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "session" / "open.py"), str(root), "--minima", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True)
        m["_abrir"] = r.stdout
    m = m.get("data", m)
    shutil.rmtree(tmp)
    if open_:
        return m
    return m.get("que_es", ""), [f for f in m.get("fuera", []) if f.get("que_es")]


print("What the organization is, at the top of Inicio")
q, f = generate("Esta carpeta es la memoria de trabajo de Acme, la empresa de Ana: cada área documenta aquí sus proyectos.")
ok(q == "" and len(f) == 1, "the old template's paragraph does not come out, and Mantenimiento asks to write it")
q, f = generate("Acme es [a qué se dedica y para quién, en una o dos frases].")
ok(q == "" and len(f) == 1, "with the template's slot unfilled, neither")
q, f = generate("Acme fabrica muebles para oficinas en Monterrey; el mapa de la carpeta está en `guia.md`. Esto lo aplica el plugin `memoria`.")
ok(q == "Acme fabrica muebles para oficinas en Monterrey." and not f, f"from a sentence joined with «;» to another about the folder, what is about the organization stays (1.22.5) ({q!r})")
q, f = generate("Acme fabrica muebles para oficinas en Monterrey, como explica `guia.md`.")
ok(q == "Acme fabrica muebles para oficinas en Monterrey." and not f, f"without «;», from the sentence that names the folder, what is about the organization stays (1.24.8) ({q!r})")
m_ = generate("Acme fabrica muebles para oficinas en Monterrey, como explica `guia.md`.", open_=True)
ok("no dice qué es la organización" not in m_.get("_abrir", ""), "and the opening does not ask to write it (1.24.8)")
q, f = generate("Acme fabrica [muebles](https://acme.test) para oficinas en Monterrey.")
ok(q.startswith("Acme fabrica") and not f, "a link is not a template slot")
q, f = generate("Esta carpeta es la memoria de los asuntos de Ana: su casa y su familia. Sigue el método del plugin `memoria`, porque la ventaja es la misma. Cómo se trabaja está en `metodo.md` y no hace falta leerlo.")
ok(q == "Esta carpeta es la memoria de los asuntos de Ana: su casa y su familia." and not f, "the sentences about the method and its files do not come out; the rest does")
q, f = generate("**Acme** fabrica muebles para oficinas en Monterrey.")
ok(q.startswith("Acme fabrica") and not f, "bold does not hide the paragraph")
q, f = generate("Acme vende [sic] muebles y cita a [Bodegas][1].")
ok(q.startswith("Acme vende") and not f, "«[sic]» or a reference link are not template slots")
q, f = generate("Cómo se trabaja está en `metodo.md`, que no hace falta leer.")
ok(q == "" and len(f) == 1, "if it only had sentences about the method, it stays empty and is asked for")
q, f = generate("Esta carpeta es la memoria de trabajo de Acme: cada área documenta aquí sus proyectos.", twice=True)
ok(len(f) == 1, f"when reusing the base, the warning is not duplicated ({len(f)})")

m_ = generate("Esta carpeta es la memoria de trabajo de Acme: cada área documenta aquí sus proyectos.", open_=True)
ok("no dice qué es la organización" in m_.get("_abrir", ""), "the opening tells it to whoever answers for the context")
print("Outside people, as data (1.22.4)")
import ast, re
_src = GV.read_text(encoding="utf-8"); _ns = {"re": re}
for n in ast.parse(_src).body:
    if any(isinstance(t, ast.Name) and t.id in ("_PART", "OUTSIDE_PERSON", "NOT_A_PERSON", "NAMES_LIKE_VERBS", "ALWAYS_THING", "THING_OR_SURNAME") for t in getattr(n, "targets", [])):
        exec(compile(ast.Module([n], []), str(GV), "exec"), _ns)
_names = ("_PART", "OUTSIDE_PERSON", "NOT_A_PERSON")
for n in ast.parse(_src).body:
    if isinstance(n, ast.FunctionDef) and n.name == "outside_person":
        exec(compile(ast.Module([n], []), str(GV), "exec"), _ns)
pf = lambda t: [x["nombre"] for x in (_ns["outside_person"](m.group(1), m.group(2)) for m in _ns["OUTSIDE_PERSON"].finditer(t)) if x]
ok(pf("Esperar la firma de Agustín Torres (Escuela Fácil) antes del viernes") == ["Agustín Torres"], "«Nombre Apellido (Organización)» is an outside person")
ok(pf("Migrar el Sistema Nuevo Contable antes del cierre") == [], "a few capitalized words are not a person")
ok(pf("Hablar con Ana María de la Fuente (Acme)") == ["Ana María de la Fuente"], "with particles in the surname")
ok(pf("Revisar con Luis Romero (luis@acme.test)") == [] and pf("Cierre de Finanzas (2026-10-03)") == [], "neither an account nor a date in parentheses make an organization")
ok(pf("Enviar la Propuesta Técnica (Escuela Fácil)") == [] and pf("Revisar el Contrato Marco (Acme)") == [], "a document with its client in parentheses is not a person")
ok(pf("Esperar de Agustín Torres (Escuela Fácil)") == ["Agustín Torres"], "a verb in front does not stick to the name")
ok(pf("Pilar de la Fuente (Acme)") == ["Pilar de la Fuente"] and pf("Javier de Dios (Acme)") == ["Javier de Dios"], "a name that ends like a verb is still a name")
ok(pf("Carlos Mesa (Banco Azul)") == ["Carlos Mesa"], "a surname that is also a thing does not rule out the person")
ok(pf("Esperar Visto Bueno de Juan Pérez (Acme)") == ["Juan Pérez"] and pf("Revisar el Diagrama de Flujo (Acme)") == [] and pf("La Secretaría de Hacienda (SAT)") == [], "the things in front are removed, and a thing alone is nobody")
ok(pf("Configurar Salesforce Service Cloud (Acme)") == [] and pf("Migrar a Google Workspace (Banco Azul)") == [] and pf("Esperar a Ana Centeno (Acme)") == ["Ana Centeno"], "a tool with its client in parentheses is not a person (1.22.5)")
ok(pf("Contratar Microsoft Dynamics (Acme)") == [] and pf("Instalar Zendesk Sell (Acme)") == [] and pf("Llamar a Jordi Sales (Editorial Club)") == ["Jordi Sales"] and pf("Esperar de Ana Bot (Acme)") == ["Ana Bot"], "a surname that is also a product word is still a person, except right after a verb (1.22.5)")
ok(pf("Decidir los envíos a destiempo (Coordinador de Campo (Abril del Castillo y Juanjo, con Marco Herrero))") == [] and pf("Revisar con Ana Centeno (Acme, con Beto Prueba)") == [], "in parentheses goes an organization, not a list of people (1.24)")
ok(pf("Esperar la carta de Rosa Pérez (Secretaría de Hacienda y Crédito Público)") == ["Rosa Pérez"], "an organization with «y» in its name is still an organization (1.24's risks)")
done_rx = _ns.get("RE_DONE")
if done_rx is None:
    import re as _re
    for _l in GV.read_text(encoding="utf-8").split("\n"):
        if _l.startswith(("_NOT_SUBJECT", "RE_DONE", "RE_TASK_FOLLOWS", "_PREFIX", "NAMES_LIKE_VERBS")): exec(_l, {"re": _re, **_ns}, _ns)
    done_rx = _ns["RE_DONE"]
ok(bool(done_rx.match("Juanjo activó el plan Odoo Estándar")) and bool(done_rx.match("Agustín Torres firmó el acuerdo")) and bool(done_rx.match("Se mandó la propuesta")), "a line that tells what already happened is recognized (1.24)")
import re as _re2
def is_done(x):   # like naturaleza(), without the date
    l_ = _ns["_PREFIX"](x); w0 = (l_.split() or [""])[0].strip(",.;:")
    infinitive = bool(_re2.fullmatch(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñü]+(?:ar|er|ir)(?:l[oa]s?|le|les|se)?", w0)) and w0 not in _ns["NAMES_LIKE_VERBS"]
    return not infinitive and bool(done_rx.match(l_)) and not _ns["RE_TASK_FOLLOWS"].search(l_)
ok(is_done("Javier envió el acta") and is_done("Óscar Pérez firmó el NDA") and is_done("Luis Aguilar entregó el plan"), "a name that ends like an infinitive does not prevent recognizing a fact (1.24's second round)")
ok(not is_done("Luis Mejía envió el contrato: revisarlo antes del 2026-11-03") and not is_done("Si Agustín aprobó la propuesta, mandar el contrato") and not is_done("Consultar buró de crédito") and not is_done("Ya se pidió el acceso; esperar respuesta de Ana Centeno (Acme)"), "what goes on with a task, comes after «si» or starts with an infinitive is not a past fact (1.24's review)")
ok(not done_rx.match("Llamar a Ana Centeno") and not done_rx.match("Ana Prueba pide a Beto el contrato") and not done_rx.match("Esperar a que Salvador mande el acta"), "a task with an infinitive or in the present is still a task")
print("Names that stay when reusing the base (1.22.4 review, finding 5)")
tmp = pathlib.Path(tempfile.mkdtemp()); root = tmp / "raiz"; shutil.copytree(HERE / "root", root)
pp = root / "ventas" / "cuentas" / "proyecto.md"
t = pp.read_text(encoding="utf-8").replace("Dueño: Ana Prueba\n", "Dueño: Ana Prueba\nColabora: Carla Prueba (carla@ejemplo.test)\n")
t = t.replace("## Siguientes pasos\n", "## Siguientes pasos\n- Esperar la firma de Agustín Torres (Escuela Fácil) para cerrar el piloto.\n")
pp.write_text(t, encoding="utf-8")
_o1, _o2, reused = dos_corridas(root, tmp)
ok(reused, "the second run really reuses projects and «fuera»")
a1 = json.loads((tmp / "o1" / "areas" / "ventas.json").read_text(encoding="utf-8")); a2 = json.loads((tmp / "o2" / "areas" / "ventas.json").read_text(encoding="utf-8"))
ok(a1.get("colaboran_ver") == ["Carla Prueba"] and a2.get("colaboran_ver") == ["Carla Prueba"], f"a collaborator keeps their name when reusing ({a1.get('colaboran_ver')} → {a2.get('colaboran_ver')})")
pc = json.loads((tmp / "o1" / "proyectos" / "ventas--cuentas.json").read_text(encoding="utf-8"))
ok({"nombre": "Agustín Torres", "organizacion": "Escuela Fácil"} in (pc.get("personas_fuera") or []), "the step leaves the outside person with their organization")
ok("carla@" not in json.dumps(pc), "and the project does not carry the e-mail")
shutil.rmtree(tmp)
print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
