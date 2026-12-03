#!/usr/bin/env python3
"""Monta una página de prueba: la página del tablero con una base falsa que trae lo generado.
Uso: montar.py <vista.html> <salida-del-generador> <página.html> [--cierres] [--lector]
--cierres: con dos cierres de sesión posteriores a la última sincronización, para probar que la página avisa con el botón y no lanza nada (1.19).
--lector: quien abre la página es un lector (ni dueño ni editor), y la cola y los cierres traen cosas de proyectos que
el tablero no muestra (restringidos o fuera del índice), escritas por una sesión sin filtrar: nada de eso debe verse."""
import json, glob, os, sys, datetime
# cierres posteriores a la sincronización pero no en el futuro: la página no cuenta una marca con la hora adelantada
_ahora = datetime.datetime.now(datetime.timezone.utc)
H1 = (_ahora + datetime.timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%MZ")
H2 = (_ahora + datetime.timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%MZ")
vista, salida, pagina = sys.argv[1:4]
D = {}
for f in glob.glob(os.path.join(salida, "*", "*.json")):
    D.setdefault(os.path.basename(os.path.dirname(f)), {})[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
# lo que en la vida real escriben la página y la tarea: dos cambios en la cola y un «por dónde empezar»
D["cambios"] = {
    "c1": {"tipo": "nota", "proyecto": "ventas--cuentas", "nota": "Cliente Uno pidió mover la llamada", "creado": "2026-10-02T10:00:00-06:00"},
    "c2": {"tipo": "hecho", "proyecto": "ventas--cuentas", "paso": "Preparar el contrato de Cliente Uno con la plantilla de propuesta.", "nota": None, "creado": "2026-10-02T11:00:00-06:00"},
    # una fecha que la sincronización dejó a propósito (de otra cuenta): el botón no la cuenta
    "c3": {"tipo": "fecha", "proyecto": "ventas--cuentas", "paso": "Llamar a Cliente Uno", "fecha_anterior": "2026-10-06", "fecha_nueva": "2026-10-30", "creado": "2026-10-02T12:00:00-06:00"},
    # lo que deja el barrido: una propuesta viva y una que el dueño descartó; no cuentan como «marcado aquí»
    "prop-paso-hecho-a1": {"tipo": "propuesta", "clase": "paso-hecho", "proyecto": "ventas--cuentas", "texto": "Quitar de «Siguientes pasos»: «PRUEBA-PROPUESTA-VIVA».", "por_que": "sesiones.md (2026-10-01) lo cuenta en Avances", "origen": "barrido", "estado": "pendiente", "creado": "2026-10-02T09:00:00-06:00"},
    "prop-estado-desfasado-b2": {"tipo": "propuesta", "clase": "estado-desfasado", "proyecto": "ventas--cuentas", "texto": "PRUEBA-PROPUESTA-DESCARTADA", "por_que": "x", "origen": "barrido", "estado": "descartada", "creado": "2026-10-02T09:05:00-06:00"},
}
# el tablero tiene su tarea del botón y la última sincronización retuvo c3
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
    # cierres anteriores a abrir la página y posteriores a la última sincronización, sin depender de cuánto tarde el
    # recorrido en llegar a esta prueba: cuentan los cierres de más de un minuto antes de abrirla
    _m = lambda n: (_ahora - datetime.timedelta(minutes=n)).strftime("%Y-%m-%dT%H:%MZ")
    D["meta"]["estado"]["sincronizado"] = _m(10)
    H1, H2 = _m(5), _m(4)
    D["cierres"] = {
        "ventas--cuentas--209901010900": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": H1, "cuenta": "ana@ejemplo.test"},
        "operacion--soporte--209901011000": {"proyecto": "operacion--soporte", "nombre": "Soporte", "hora": H2, "cuenta": "ana@ejemplo.test"},
        # uno ya recogido por una sincronización anterior: no cuenta
        "ventas--cuentas--200001010900": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": "2000-01-01T09:00-06:00", "cuenta": "ana@ejemplo.test"},
    }
pre = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "base-falsa.js"), encoding="utf-8").read().replace("__DATA__", json.dumps(D, ensure_ascii=False))
pre = pre.replace("__USER__", "isOwner:false, canEdit:false" if "--lector" in sys.argv else "isOwner:true, canEdit:true")
# la página como se publica desde la 1.24.5: la portada, con la base falsa delante, y su código en vista-<versión>.css y .js
sys.path.insert(0, os.path.dirname(os.path.abspath(vista)))
from datos import partir_vista, fuentes
partes, ver = partir_vista(open(vista, encoding="utf-8").read(), "Tablero")
for n, t in partes.items():
    if n != "index.html":
        open(os.path.join(os.path.dirname(os.path.abspath(pagina)), n), "w", encoding="utf-8").write(t)
# las fuentes, donde las deja la publicación (fuentes-<versión>/), para que las capturas salgan con ellas
import shutil
for f in fuentes(ver):
    destino = os.path.join(os.path.dirname(os.path.abspath(pagina)), f["as"])
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copyfile(f["path"], destino)
open(pagina, "w", encoding="utf-8").write("<script>\n" + pre + "\n</script>\n" + partes["index.html"])
