#!/usr/bin/env python3
"""Tests apply_changes.py on a copy of the invented root. Usage: apply.py <apply_changes.py> <copy-of-root>
Since 2.0.0 (P59) the board only marks «hecho» and dates: the dates are written, the update closes the «hecho» ones,
and whatever else is left from before goes out («fuera») without touching the folder."""
import json, subprocess, sys, pathlib
SCRIPT, ROOT = sys.argv[1], pathlib.Path(sys.argv[2])
queue = ROOT.parent / "cola.json"
step = "Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta."
queue.write_text(json.dumps([
    {"id": "f1", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": step, "fecha_anterior": "2026-10-06", "fecha_nueva": "2026-10-09"},
    {"id": "f2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": None, "fecha_nueva": "2026-10-09"},
    {"id": "f3", "tipo": "fecha", "proyecto": None, "paso": "x", "fecha_nueva": "2026-10-09"},
    {"id": "n1", "tipo": "corregir", "proyecto": "ventas--cuentas", "paso": step, "propuesta": "rutina", "campo": "paso"},
    {"id": "o1", "tipo": "fecha", "proyecto": "personas--nomina", "paso": "x", "fecha_nueva": "2026-10-09"},
    {"id": "o2", "tipo": "hecho", "proyecto": "personas--nomina", "paso": "x", "nota": "ya"},
]), encoding="utf-8")
run = lambda *extra: json.loads(subprocess.run([sys.executable, SCRIPT, str(ROOT), str(queue), *extra], capture_output=True, text=True, check=True).stdout)
failures = []
def ok(c, q):
    print(("  bien  " if c else "  FALLA ") + q)
    if not c: failures.append(q)
print("Apply the queue")
r0 = run()
ok(not r0["aplicados"] and len(r0["para_su_dueno"]) == 4 and "actualizado: 2026-10-01" in (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "without --cuenta nothing is written")
r1 = run("--cuenta", "ana@ejemplo.test"); pm = (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok([x["id"] for x in r1["aplicados"]] == ["f1"] and "antes del 2026-10-09" in pm, "a date is applied on its step's line")
ok("actualizado: 2026-10-01" in pm, "applying a date does not move «actualizado»")
ok({x["id"] for x in r1["rechazados"]} == {"f2", "f3"} and not r1["sin_match"], "a change without step or without project breaks nothing: it is rejected and leaves the queue")
ok([x["id"] for x in r1["fuera"]] == ["n1"] and "para_sesion" not in r1, "a correction from before goes out, without reaching any session (2.0.0)")
ok({x["id"] for x in r1["para_su_dueno"]} == {"o1", "o2"} and r1["mis_areas"] == ["archivo", "futura", "operacion", "ventas"], "what belongs to another account's area is not touched and is returned separately")
r2 = run("--cuenta", "Ana@Ejemplo.test")
ok([x["id"] for x in r2["aplicados"]] == ["f1"] and r2["aplicados"][0]["detalle"] == "ya estaba aplicada", "if an earlier run already applied it, it counts as applied")
# any contributor writes the queue: nothing it brings is taken as good
before = {q: (ROOT / q).read_text(encoding="utf-8") for q in ("personas/nomina/proyecto.md", "ventas/cuentas/proyecto.md")}
payroll_step = next(l for l in before["personas/nomina/proyecto.md"].split("\n") if l.startswith("- ")).lstrip("- ").strip()
queue.write_text(json.dumps([
    {"id": "m1", "tipo": "fecha", "proyecto": "ventas--../personas/nomina", "paso": payroll_step, "fecha_nueva": "2026-12-01"},
    {"id": "m2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": step.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-11-30: X\n\n## Estado actual\nProyecto terminado el 2026-10-19"},
    {"id": "m3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "x", "nota": "una\n## Decisiones\ndos"},
    {"id": "m4", "tipo": "fecha", "proyecto": "Ventas Norte--cuentas", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "una tarea\n## Decisiones"},
    {"id": "m6", "tipo": "nota", "proyecto": "ventas--cuentas", "nota": "una nota normal"},
]), encoding="utf-8")
r3 = run("--cuenta", "ana@ejemplo.test")
after = {q: (ROOT / q).read_text(encoding="utf-8") for q in before}
ok({x["id"] for x in r3["rechazados"]} == {"m1", "m2", "m3", "m4", "m5"} and not r3["aplicados"] and not r3["sin_match"] and not r3["hechos"] and before == after, "an id with «..», a date with text, a step or a note with line breaks or a name outside the contract are rejected without touching any file")
ok([x["id"] for x in r3["fuera"]] == ["m6"] and "una nota normal" not in json.dumps(r3["fuera"], ensure_ascii=False), "a note from before goes out, and its text is not repeated in what is said")
# what the independent review found: a final line break, digits of another script and dates that do not exist
queue.write_text(json.dumps([
    {"id": "n1", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": step.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-11-30\n"},
    {"id": "n2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": step.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-02-30"},
    {"id": "n3", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": step.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-١١-30"},
    {"id": "n4", "tipo": "hecho", "proyecto": "ventas--cuentas\n", "paso": "x"},
]), encoding="utf-8")
before = (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
r5 = run("--cuenta", "ana@ejemplo.test")
ok({x["id"] for x in r5["rechazados"]} == {"n1", "n2", "n3", "n4"} and before == (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "a final line break, a date that does not exist, digits of another script or an id with a line break are rejected")
queue.write_text(json.dumps([
    {"id": "m1", "tipo": "fecha", "proyecto": "ventas--../personas/nomina", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m2", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "a"}, {"id": "m3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "b"},
    {"id": "m4", "tipo": "fecha", "proyecto": "Ventas Norte--cuentas", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "c"},
]), encoding="utf-8")
r4 = run("--cuenta", "ana@")
ok(r4["mis_areas"] == [] and len(r4["para_su_dueno"]) == 3 and {x["id"] for x in r4["rechazados"]} == {"m1", "m4"}, "the account is compared whole: «ana@» is no account of the table")
# a collaborator closes what belongs to an area or a project where they collaborate
queue.write_text(json.dumps([
    {"id": "c1", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "de quien colabora"},
    {"id": "c3", "tipo": "hecho", "proyecto": "operacion--soporte", "paso": "de otra área"},
    {"id": "c4", "tipo": "hecho", "proyecto": "operacion--soporte", "paso": "del proyecto donde colabora"},
]), encoding="utf-8")
r6 = run("--cuenta", "carla@ejemplo.test")
ok([x["id"] for x in r6["hechos"]] == ["c1"] and {x["id"] for x in r6["para_su_dueno"]} == {"c3", "c4"} and r6["colabora"] == ["ventas"] and r6["mis_areas"] == [], "a collaborator in an area closes what belongs to it")
r7 = run("--cuenta", "dani@ejemplo.test")
ok({x["id"] for x in r7["hechos"]} == {"c3", "c4"} and {x["id"] for x in r7["para_su_dueno"]} == {"c1"}, "a collaborator in a single project closes only what belongs to that project")
# «hecho» (2.0.0): with a note or without one they go to «hechos»; the one of a task that talks about deciding goes out; so does what belongs to the types that were removed
before = (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
queue.write_text(json.dumps([
    {"id": "h1", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": step, "nota": None},
    {"id": "h2", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Mandar la propuesta", "nota": "mandada el lunes", "por": "ana@ejemplo.test"},
    {"id": "h3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Decidir el precio de la fase 2 con Beto."},
    {"id": "h4", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Aprobar el contrato con Beto."},
    {"id": "h5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Revisar la indecisión del cliente."},
    {"id": "r1", "tipo": "respuesta", "proyecto": "ventas--cuentas", "decision": "operacion/soporte#2026-10-05", "valor": "cuestionada", "porque": "x"},
    {"id": "q1", "tipo": "prioridad", "area": "ventas", "indice": 1, "texto": "x"},
    {"id": "s1", "tipo": "propuesta", "proyecto": "ventas--cuentas", "clase": "paso-hecho", "texto": "x"},
    {"id": "z1", "tipo": "inventada", "proyecto": "ventas--cuentas"},
]), encoding="utf-8")
r8 = run("--cuenta", "ana@ejemplo.test")
ok({x["id"] for x in r8["hechos"]} == {"h1", "h2", "h5"}, "a done task goes to «hechos» with a note or without one; «indecisión» is not «decidir»")
ok(next(x for x in r8["hechos"] if x["id"] == "h2").get("por") == "ana@ejemplo.test", "who marked it («por») arrives as it is")
ok({x["id"] for x in r8["fuera"]} == {"h3", "h4", "r1", "q1", "s1", "z1"} and not r8["aplicados"] and before == (ROOT / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"),
   "the «hecho» of a task that talks about deciding (or approving) and what belongs to the types that were removed go to «fuera», without touching the folder")
ok(all(k not in r8 for k in ("para_sesion", "propuestas")), "there is no «para_sesion» nor «propuestas» any more")
print("\n" + ("All good." if not failures else f"{len(failures)} failure(s)."))
sys.exit(1 if failures else 0)
