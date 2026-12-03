#!/usr/bin/env python3
"""Prueba aplicar_cambios.py sobre una copia de la raíz inventada. Uso: aplicar.py <aplicar_cambios.py> <copia-de-raiz>
Desde 2.0.0 (P59) el tablero solo marca «hecho» y fechas: las fechas se escriben, los «hecho» los cierra la puesta al día,
y lo demás que quede de antes sale («fuera») sin tocar la carpeta."""
import json, subprocess, sys, pathlib
SCRIPT, RAIZ = sys.argv[1], pathlib.Path(sys.argv[2])
cola = RAIZ.parent / "cola.json"
paso = "Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta."
cola.write_text(json.dumps([
    {"id": "f1", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": paso, "fecha_anterior": "2026-10-06", "fecha_nueva": "2026-10-09"},
    {"id": "f2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": None, "fecha_nueva": "2026-10-09"},
    {"id": "f3", "tipo": "fecha", "proyecto": None, "paso": "x", "fecha_nueva": "2026-10-09"},
    {"id": "n1", "tipo": "corregir", "proyecto": "ventas--cuentas", "paso": paso, "propuesta": "rutina", "campo": "paso"},
    {"id": "o1", "tipo": "fecha", "proyecto": "personas--nomina", "paso": "x", "fecha_nueva": "2026-10-09"},
    {"id": "o2", "tipo": "hecho", "proyecto": "personas--nomina", "paso": "x", "nota": "ya"},
]), encoding="utf-8")
corre = lambda *extra: json.loads(subprocess.run([sys.executable, SCRIPT, str(RAIZ), str(cola), *extra], capture_output=True, text=True, check=True).stdout)
fallos = []
def ok(c, q):
    print(("  bien  " if c else "  FALLA ") + q)
    if not c: fallos.append(q)
print("Aplicar la cola")
r0 = corre()
ok(not r0["aplicados"] and len(r0["para_su_dueno"]) == 4 and "actualizado: 2026-10-01" in (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "sin --cuenta no se escribe nada")
r1 = corre("--cuenta", "ana@ejemplo.test"); pm = (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok([x["id"] for x in r1["aplicados"]] == ["f1"] and "antes del 2026-10-09" in pm, "una fecha se aplica en la línea de su paso")
ok("actualizado: 2026-10-01" in pm, "aplicar una fecha no mueve «actualizado»")
ok({x["id"] for x in r1["rechazados"]} == {"f2", "f3"} and not r1["sin_match"], "un cambio sin paso o sin proyecto no rompe nada: se rechaza y sale de la cola")
ok([x["id"] for x in r1["fuera"]] == ["n1"] and "para_sesion" not in r1, "una corrección de antes sale, sin llegar a ninguna sesión (2.0.0)")
ok({x["id"] for x in r1["para_su_dueno"]} == {"o1", "o2"} and r1["mis_areas"] == ["archivo", "futura", "operacion", "ventas"], "lo de un área de otra cuenta no se toca y se devuelve aparte")
r2 = corre("--cuenta", "Ana@Ejemplo.test")
ok([x["id"] for x in r2["aplicados"]] == ["f1"] and r2["aplicados"][0]["detalle"] == "ya estaba aplicada", "si una corrida anterior ya la aplicó, se da por aplicada")
# la cola la escribe cualquier contribuidor: nada de lo que trae se toma por bueno
antes = {q: (RAIZ / q).read_text(encoding="utf-8") for q in ("personas/nomina/proyecto.md", "ventas/cuentas/proyecto.md")}
nomina_paso = next(l for l in antes["personas/nomina/proyecto.md"].split("\n") if l.startswith("- ")).lstrip("- ").strip()
cola.write_text(json.dumps([
    {"id": "m1", "tipo": "fecha", "proyecto": "ventas--../personas/nomina", "paso": nomina_paso, "fecha_nueva": "2026-12-01"},
    {"id": "m2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": paso.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-11-30: X\n\n## Estado actual\nProyecto terminado el 2026-10-19"},
    {"id": "m3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "x", "nota": "una\n## Decisiones\ndos"},
    {"id": "m4", "tipo": "fecha", "proyecto": "Ventas Norte--cuentas", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "una tarea\n## Decisiones"},
    {"id": "m6", "tipo": "nota", "proyecto": "ventas--cuentas", "nota": "una nota normal"},
]), encoding="utf-8")
r3 = corre("--cuenta", "ana@ejemplo.test")
despues = {q: (RAIZ / q).read_text(encoding="utf-8") for q in antes}
ok({x["id"] for x in r3["rechazados"]} == {"m1", "m2", "m3", "m4", "m5"} and not r3["aplicados"] and not r3["sin_match"] and not r3["hechos"] and antes == despues, "un id con «..», una fecha con texto, un paso o una nota con saltos de línea o un nombre fuera del contrato se rechazan sin tocar ningún archivo")
ok([x["id"] for x in r3["fuera"]] == ["m6"] and "una nota normal" not in json.dumps(r3["fuera"], ensure_ascii=False), "una nota de antes sale, y su texto no se repite en lo que se dice")
# lo que encontró la revisión independiente: un salto de línea final, dígitos de otro alfabeto y fechas que no existen
cola.write_text(json.dumps([
    {"id": "n1", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": paso.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-11-30\n"},
    {"id": "n2", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": paso.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-02-30"},
    {"id": "n3", "tipo": "fecha", "proyecto": "ventas--cuentas", "paso": paso.replace("2026-10-06", "2026-10-09"), "fecha_anterior": "2026-10-09", "fecha_nueva": "2026-١١-30"},
    {"id": "n4", "tipo": "hecho", "proyecto": "ventas--cuentas\n", "paso": "x"},
]), encoding="utf-8")
antes = (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
r5 = corre("--cuenta", "ana@ejemplo.test")
ok({x["id"] for x in r5["rechazados"]} == {"n1", "n2", "n3", "n4"} and antes == (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "un salto de línea final, una fecha que no existe, dígitos de otro alfabeto o un id con salto de línea se rechazan")
cola.write_text(json.dumps([
    {"id": "m1", "tipo": "fecha", "proyecto": "ventas--../personas/nomina", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m2", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "a"}, {"id": "m3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "b"},
    {"id": "m4", "tipo": "fecha", "proyecto": "Ventas Norte--cuentas", "paso": "x", "fecha_nueva": "2026-12-01"},
    {"id": "m5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "c"},
]), encoding="utf-8")
r4 = corre("--cuenta", "ana@")
ok(r4["mis_areas"] == [] and len(r4["para_su_dueno"]) == 3 and {x["id"] for x in r4["rechazados"]} == {"m1", "m4"}, "la cuenta se compara entera: «ana@» no es ninguna cuenta de la tabla")
# quien colabora: cierra lo de un área o un proyecto donde colabora
cola.write_text(json.dumps([
    {"id": "c1", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "de quien colabora"},
    {"id": "c3", "tipo": "hecho", "proyecto": "operacion--soporte", "paso": "de otra área"},
    {"id": "c4", "tipo": "hecho", "proyecto": "operacion--soporte", "paso": "del proyecto donde colabora"},
]), encoding="utf-8")
r6 = corre("--cuenta", "carla@ejemplo.test")
ok([x["id"] for x in r6["hechos"]] == ["c1"] and {x["id"] for x in r6["para_su_dueno"]} == {"c3", "c4"} and r6["colabora"] == ["ventas"] and r6["mis_areas"] == [], "quien colabora en un área cierra lo de ella")
r7 = corre("--cuenta", "dani@ejemplo.test")
ok({x["id"] for x in r7["hechos"]} == {"c3", "c4"} and {x["id"] for x in r7["para_su_dueno"]} == {"c1"}, "quien colabora en un solo proyecto cierra solo lo de ese proyecto")
# «hecho» (2.0.0): con nota o sin ella van a «hechos»; el de una tarea que habla de decidir sale; lo de los tipos que salieron, también
antes = (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
cola.write_text(json.dumps([
    {"id": "h1", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": paso, "nota": None},
    {"id": "h2", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Mandar la propuesta", "nota": "mandada el lunes", "por": "ana@ejemplo.test"},
    {"id": "h3", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Decidir el precio de la fase 2 con Beto."},
    {"id": "h4", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Aprobar el contrato con Beto."},
    {"id": "h5", "tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Revisar la indecisión del cliente."},
    {"id": "r1", "tipo": "respuesta", "proyecto": "ventas--cuentas", "decision": "operacion/soporte#2026-10-05", "valor": "cuestionada", "porque": "x"},
    {"id": "q1", "tipo": "prioridad", "area": "ventas", "indice": 1, "texto": "x"},
    {"id": "s1", "tipo": "propuesta", "proyecto": "ventas--cuentas", "clase": "paso-hecho", "texto": "x"},
    {"id": "z1", "tipo": "inventada", "proyecto": "ventas--cuentas"},
]), encoding="utf-8")
r8 = corre("--cuenta", "ana@ejemplo.test")
ok({x["id"] for x in r8["hechos"]} == {"h1", "h2", "h5"}, "una tarea hecha va a «hechos» con nota o sin ella; «indecisión» no es «decidir»")
ok(next(x for x in r8["hechos"] if x["id"] == "h2").get("por") == "ana@ejemplo.test", "quién marcó («por») llega tal cual")
ok({x["id"] for x in r8["fuera"]} == {"h3", "h4", "r1", "q1", "s1", "z1"} and not r8["aplicados"] and antes == (RAIZ / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"),
   "el «hecho» de una tarea que habla de decidir (o aprobar) y lo de los tipos que salieron van a «fuera», sin tocar la carpeta")
ok(all(k not in r8 for k in ("para_sesion", "propuestas")), "ya no hay «para_sesion» ni «propuestas»")
print("\n" + ("Todo bien." if not fallos else f"{len(fallos)} fallo(s)."))
sys.exit(1 if fallos else 0)
