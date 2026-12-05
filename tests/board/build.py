#!/usr/bin/env python3
"""Builds a test page: the board's page with a fake base that carries what was generated.
Usage: build.py <view.html> <generator-output> <page.html> [--cierres] [--lector]
--cierres: with two session closes after the last sync, to test that the page warns with the button and launches nothing (1.19).
--lector: whoever opens the page is a reader (neither owner nor editor), and the queue and the closes bring things of
projects the board does not show (restricted or outside the index), written by an unfiltered session: none of it must show."""
import json, glob, os, sys, datetime
# closes after the sync but not in the future: the page does not count a mark with a time ahead
_now = datetime.datetime.now(datetime.timezone.utc)
H1 = (_now + datetime.timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%MZ")
H2 = (_now + datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%MZ")
view, output, page = sys.argv[1:4]
D = {}
for f in glob.glob(os.path.join(output, "*", "*.json")):
    D.setdefault(os.path.basename(os.path.dirname(f)), {})[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
# what the page and the task write in real life: two changes in the queue and a «por dónde empezar»
D["cambios"] = {
    "c1": {"tipo": "nota", "proyecto": "ventas--cuentas", "nota": "Cliente Uno pidió mover la llamada", "creado": "2026-10-02T10:00:00-06:00"},
    "c2": {"tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Preparar el contrato de Cliente Uno con la plantilla de propuesta.", "nota": None, "creado": "2026-10-02T11:00:00-06:00"},
    # a date the sync left on purpose (of another account): the button does not count it
    "c3": {"tipo": "fecha", "proyecto": "ventas--cuentas", "paso": "Llamar a Cliente Uno", "fecha_anterior": "2026-10-06", "fecha_nueva": "2026-10-30", "creado": "2026-10-02T12:00:00-06:00"},
    # what the sweep leaves: a live proposal and one the owner discarded; they do not count as «marcado aquí»
    "prop-paso-hecho-a1": {"tipo": "propuesta", "clase": "paso-hecho", "proyecto": "ventas--cuentas", "texto": "Quitar de «Siguientes pasos»: «PRUEBA-PROPUESTA-VIVA».", "por_que": "sesiones.md (2026-10-01) lo cuenta en Avances", "origen": "barrido", "estado": "pendiente", "creado": "2026-10-02T09:00:00-06:00"},
    "prop-estado-desfasado-b2": {"tipo": "propuesta", "clase": "estado-desfasado", "proyecto": "ventas--cuentas", "texto": "PRUEBA-PROPUESTA-DESCARTADA", "por_que": "x", "origen": "barrido", "estado": "descartada", "creado": "2026-10-02T09:05:00-06:00"},
}
# the board has its button task and the last sync held c3
D.setdefault("meta", {}).setdefault("estado", {}).update({"tarea": "trig_prueba", "tarea_manual": True, "cola_retenida": ["c3"]})
D["enfoque"] = {"actual": {"generado": "2026-10-02", "criterios": ["prioridad del área", "cliente o dinero", "desbloquea"], "grupos": [
    {"titulo": "Cerrar Cliente Uno", "razon": "Es la primera prioridad de ventas y toca dinero. La sesión decide.", "sesion": "abre sesión en ventas/cuentas y cierra la propuesta de Cliente Uno",
     "pasos": [{"proyecto": "ventas--cuentas", "paso": "Llamar a Cliente Uno"}, {"proyecto": "operacion--soporte", "paso": "Abrir su canal de soporte"}]}]}}
if "--lector" in sys.argv:
    D["cambios"].update({
        "r1": {"tipo": "nota", "proyecto": "ventas--precios", "nota": "SECRETO-COLA margen de Cliente Uno al 40%", "creado": "2026-10-02T13:00:00-06:00"},
        "r2": {"tipo": "nota", "proyecto": "personas--nomina", "nota": "SECRETO-COLA el sueldo de Beto", "creado": "2026-10-02T13:10:00-06:00"},
        "r3": {"tipo": "nota", "area": "personas", "nota": "SECRETO-COLA panorama de personas", "creado": "2026-10-02T13:20:00-06:00"},
    })
    D["cierres"] = {
        "personas--nomina--209901010900": {"proyecto": "personas--nomina", "nombre": "SECRETO-TITULO Nómina", "hora": H1, "cuenta": "beto@ejemplo.test"},
        "ventas--cuentas--209901011000": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": H2, "cuenta": "ana@ejemplo.test"},
    }
if "--cierres" in sys.argv:
    # closes before opening the page and after the last sync, without depending on how long the walk takes to reach
    # this test: the closes more than a minute before opening it count
    _m = lambda n: (_now - datetime.timedelta(minutes=n)).strftime("%Y-%m-%dT%H:%MZ")
    D["meta"]["estado"]["sincronizado"] = _m(10)
    H1, H2 = _m(5), _m(4)
    D["cierres"] = {
        "ventas--cuentas--209901010900": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": H1, "cuenta": "ana@ejemplo.test"},
        "operacion--soporte--209901011000": {"proyecto": "operacion--soporte", "nombre": "Soporte", "hora": H2, "cuenta": "ana@ejemplo.test"},
        # one already picked up by an earlier sync: it does not count
        "ventas--cuentas--200001010900": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": "2000-01-01T09:00-06:00", "cuenta": "ana@ejemplo.test"},
    }
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake-base.js"), encoding="utf-8").read().replace("__DATA__", json.dumps(D, ensure_ascii=False).replace("</", "<\\/"))   # F14B: the drawings carry </script>
pre = pre.replace("__USER__", "isOwner:false, canEdit:false" if "--lector" in sys.argv else "isOwner:true, canEdit:true")
# the page as it is published since 1.24.5: the cover, with the fake base in front, and its code in vista-<version>.css and .js
sys.path.insert(0, os.path.dirname(os.path.abspath(view)))
from data import split_view, fonts
parts, ver = split_view(open(view, encoding="utf-8").read(), "Tablero")
for n, t in parts.items():
    if n != "index.html":
        open(os.path.join(os.path.dirname(os.path.abspath(page)), n), "w", encoding="utf-8").write(t)
# the fonts, where the publication leaves them (fuentes-<version>/), so the screenshots come out with them
fonts(ver, os.path.dirname(os.path.abspath(page)))
open(page, "w", encoding="utf-8").write("<script>\n" + pre + "\n</script>\n" + parts["index.html"])
