#!/usr/bin/env python3
"""Prueba cerrar.py (skill session): escribe lo del cierre archivo por archivo sin pisar a nadie.

Uso: python3 pruebas/sesion/probar_cerrar.py
"""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time

AQUI = pathlib.Path(__file__).resolve().parent
CERRAR = AQUI.parent.parent / "plugins" / "memoria" / "skills" / "session" / "cerrar.py"
fallos = 0


def ok(c, t):
    global fallos
    print(("  bien  " if c else "  FALLA ") + t); fallos += 0 if c else 1


def raiz_nueva():
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    shutil.copytree(AQUI.parent / "tablero" / "raiz", r)
    # fechas de archivo fijas y viejas: recién clonado, todo parecería cambiado en los últimos minutos
    viejo = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
    for d, _, fs in os.walk(r):
        for n in fs: os.utime(os.path.join(d, n), (viejo, viejo))
    return r


def corre(raiz, cambios, *extra, proyecto="ventas/cuentas", env=None):
    f = raiz.parent / f"cambios-{time.time_ns()}.json"; f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(CERRAR), str(raiz), proyecto, str(f), *extra], capture_output=True, text=True, env={**os.environ, **(env or {})})
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        return r.returncode, r.stdout + r.stderr


from zoneinfo import ZoneInfo
import datetime
HOY = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date().isoformat()   # la zona de la raíz de prueba
SESION = f"## {HOY}\nTema: PRUEBA-CERRAR la llamada.\nAvances: PRUEBA-CERRAR cerrada.\nSesión de: Ana Prueba · plugin 9.9.9"
DEC = f"## {HOY} · El soporte de Cliente Uno responde en menos de 24 horas\nDecidió: Ana Prueba\nPor qué: es la condición para firmar."
CAMBIOS = {"sesion": SESION, "decisiones": [DEC],
           "proyecto": {"estatus": f"{HOY} · **Cliente Uno acepta si el soporte responde en 24 horas.**\n- **Siguiente:** firmar.",
                        "reemplazos": [{"de": "- Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta.", "a": "- Firmar con Cliente Uno."}]},
           "area": {"linea": "- `cuentas/` — las cuentas grandes; Cliente Uno a punto de firmar", "entregables": ["  - kit-cuentas — guía para preparar una cuenta · actualizado 2026-09-10"]},
           "estatus_area": f"{HOY} · **PANORAMA-NUEVO del área, escrito por su responsable.**\n- **Siguiente:**\n  - Cerrar la propuesta de Cliente Uno. Es la única cuenta grande abierta."}

print("cerrar.py: un cierre normal")
R = raiz_nueva()
c, s = corre(R, CAMBIOS, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and set(s["escritos"]) == {"ventas/cuentas/sesiones.md", "ventas/cuentas/decisiones.md", "ventas/cuentas/proyecto.md", "ventas/area.md"}, f"escribe los cuatro archivos del cierre ({s if c else s['escritos']})")
ses = (R / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(ses.index(f"## {HOY}\nTema: PRUEBA") < ses.index("## 2026-10-01") and "## 2026-10-01 (propuesta enviada)" in ses, "la entrada nueva va arriba y las anteriores siguen")
ok(f"actualizado: {HOY}" in ses.split("---")[1], "la cabecera dice actualizado hoy, en la zona de la organización")
dec = (R / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(dec.index(f"## {HOY} · El soporte") < dec.index("## 2026-09-26"), "la decisión nueva va arriba")
pro = (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok("- Firmar con Cliente Uno." in pro and "antes del 2026-10-06" not in pro and "Segundo párrafo con detalle" in pro, "el reemplazo exacto cambia solo ese paso")
ok(f"## Estatus\n{HOY} · **Cliente Uno" in pro and pro.index("## Estatus") < pro.index("## Objetivo") and "## En corto" not in pro, "el Estatus sustituye a En corto en su sitio, debajo del título")
area = (R / "ventas/area.md").read_text(encoding="utf-8")
ok("Cliente Uno a punto de firmar" in area and "propuesta-base" not in area.split("## Proyectos")[1].split("## ")[0] and "- `precios/` — restringido" in area, "la línea del proyecto y sus entregables se reescriben; las demás líneas no se tocan")
ok(f"## Estatus\n{HOY} · **PANORAMA-NUEVO" in area and "## Panorama" not in area and "## Prioridades ahora" not in area and area.index("## Estatus") < area.index("## Quién participa"), "en un área sin migrar, el Estatus sustituye al Panorama y retira Prioridades ahora")
ok("  - Ordenar los precios antes del cierre del trimestre." in area and s.get("fundidas") == ["Ordenar los precios antes del cierre del trimestre."], "la prioridad que el Estatus nuevo no traía entra en «Siguiente» y se devuelve en fundidas")
ok(s["sin_match"] == [] and s["ajenos"] == [] and s["rechazados"] == [] and s["fallidos"] == [] and s["hora"].endswith("Z") and s["documento"].startswith("ventas--cuentas--") and "escrito_en" in s, "sin_match, ajenos, rechazados y fallidos vacíos; hora, documento y escrito_en para seguir")
ok(not list((R / "ventas/cuentas").glob("*.cerrar-tmp")), "no deja temporales")

print("cerrar.py: repetir no duplica; un reemplazo que no cuadra, cruza encabezados o encoge se devuelve")
c, s2 = corre(R, CAMBIOS, "--cuenta", "ana@ejemplo.test")
ok(set(s2["escritos"]) <= {"ventas/area.md"} and ses == (R / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "el mismo cierre otra vez no escribe nada (salvo el Estatus del área, que ya no tiene prioridades que fundir)")
c, s3 = corre(R, {"proyecto": {"reemplazos": [{"de": "- Sostener la llamada", "a": "- X"}, {"de": "no está en el archivo", "a": "y"}]}})
ok(len(s3["sin_match"]) == 1 and s3["sin_match"][0]["veces"] == 0 and "- X" in (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "el reemplazo que no aparece va a sin_match; el que sí, se aplica")
pro = (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
grande = pro[pro.index("## Siguientes pasos"):]
c, s4 = corre(R, {"proyecto": {"reemplazos": [{"de": grande, "a": "## Siguientes pasos\n- Uno solo.\n"}]}})
ok(s4["escritos"] == [] and s4["sin_match"] and "cruza un encabezado" in s4["sin_match"][0]["motivo"], "un reemplazo que cruza un encabezado o pasa de doce líneas no se aplica")
c, s5 = corre(R, {"proyecto": {"reemplazos": [{"de": "## Estado actual\n" + pro.split("## Estado actual\n")[1].split("## Siguientes")[0], "a": "## Estado actual\nx\n\n"}]}})
ok(s5["escritos"] == [] and (s5["rechazados"] or s5["sin_match"]), "un archivo que encogería a menos de la mitad no se escribe sin --forzar")
c, s6 = corre(R, {"sesion": "Trabajamos en: sin fecha"})
ok(c == 1 and "error" in s6 and "sesion" in s6["error"], "una entrada sin «## AAAA-MM-DD» se rechaza antes de escribir nada")

print("cerrar.py: los nombres de la 1.21 entran y salen con los de la 1.22")
c, sv = corre(raiz_nueva(), {"sesion": f"## {HOY}\nTrabajamos en: x\nAvances: y\nPendiente: z"})
ok(c == 1 and "Tema" in sv.get("error", ""), "una entrada nueva con «Trabajamos en» o «Pendiente» se rechaza")
c, sv = corre(raiz_nueva(), {"decisiones": [DEC + "\nDescartamos: otra cosa."]})
ok(c == 1 and "Descartado" in sv.get("error", ""), "una decisión nueva con «Descartamos» se rechaza")
Rv = raiz_nueva()
c, sv = corre(Rv, {"proyecto": {"estatus": "VIEJA-CLAVE sin fecha ni negrita"}}, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "AAAA-MM-DD" in sv.get("error", ""), "un Estatus que no empieza por «AAAA-MM-DD · **frase**» se rechaza")
Rv2 = raiz_nueva()
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8"); import re as _re
(Rv2 / "ventas/area.md").write_text(_re.sub(r"## Panorama\n.*?(?=^## )", "", av2, flags=_re.S | _re.M), encoding="utf-8")
c, sv = corre(Rv2, {"estatus_area": f"{HOY} · **NUEVO-ESTATUS.**"}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 0 and av2.index("## Estatus") < av2.index("## Qué es") and "## Prioridades ahora" not in av2, "en un área sin Panorama, el Estatus se crea debajo del título y retira Prioridades ahora")
pb = Rv2 / "ventas/cuentas/entregables/propuesta-base.md"
pb.write_text(pb.read_text(encoding="utf-8").replace("estado: vigente\n", 'estado: vigente\naportacion: "Toda propuesta parte de esta estructura."\n', 1), encoding="utf-8")
c, sv = corre(Rv2, {"area": {"linea": "- `cuentas/` — x", "entregables": [{"archivo": "propuesta-base.md"}, {"archivo": "no-existe.md"}]}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("  - propuesta-base — Toda propuesta parte de esta estructura. · actualizado 2026-09-20" in av2 and len(sv["sin_match"]) == 1, "la línea del entregable se toma de su aportacion; uno que no existe va a sin_match")
# un entregable sin aportacion conserva su línea de antes; sin «entregables», se conservan todas
Rv2 = raiz_nueva()
c, sv = corre(Rv2, {"area": {"linea": "- `cuentas/` — y", "entregables": [{"archivo": "kit-cuentas.md"}]}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("  - kit-cuentas — guía para preparar una cuenta · actualizado 2026-09-10" in av2 and sv["sin_match"] and "se conservó" in sv["sin_match"][0]["motivo"], "un entregable sin aportacion conserva su línea del índice y lo dice en sin_match")
c, sv = corre(Rv2, {"area": {"linea": "- `cuentas/` — z"}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("- `cuentas/` — z\n  - kit-cuentas — guía" in av2 and sv["sin_match"] == [], "sin «entregables», las sublíneas que había se conservan")
# publicar en una llamada: «otros» pasa la cabecera a vigente antes de armar la línea en area.md
Rv3 = raiz_nueva()
pb3 = Rv3 / "ventas/cuentas/entregables/borrador-viejo.md"; tb = pb3.read_text(encoding="utf-8")
pb3.write_text(tb.replace("estado: borrador\n", 'estado: borrador\naportacion: "Vale para publicar."\n', 1), encoding="utf-8")
c, sv = corre(Rv3, {"otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador\naportacion", "a": f"estado: vigente\nactualizado: {HOY}\naportacion"}, {"de": "actualizado: 2026-08-01\n", "a": ""}]}], "area": {"linea": "- `cuentas/` — w", "entregables": [{"archivo": "borrador-viejo.md"}]}}, "--cuenta", "ana@ejemplo.test")
av3 = (Rv3 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 0 and f"  - borrador-viejo — Vale para publicar. · actualizado {HOY}" in av3, "la línea del entregable recién publicado lleva la fecha de hoy")
# publicar y cerrar en una llamada (1.24.2): si «otros» no deja el documento vigente (aquí, lo rechaza porque lo encogería),
# no se escribe nada más y se dice; repetida la llamada arreglada, la entrada sale una vez
Rv5 = raiz_nueva()
pb5 = Rv5 / "ventas/cuentas/entregables/borrador-viejo.md"
pb5.write_text(pb5.read_text(encoding="utf-8") + "\n" + "Texto largo. " * 200, encoding="utf-8")
c, sv5 = corre(Rv5, {"sesion": SESION, "publico": ["entregables/borrador-viejo.md"], "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}, {"de": "Texto largo. " * 200, "a": ""}]}]}, "--cuenta", "ana@ejemplo.test")
s5 = (Rv5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
av5 = (Rv5 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 1 and "estado: borrador" in pb5.read_text(encoding="utf-8") and "PRUEBA-CERRAR" not in s5 and sv5.get("no_publicado") == ["entregables/borrador-viejo.md"] and "borrador-viejo —" not in av5,
   f"si el documento no quedó vigente, no se escribe la entrada ni la línea de area.md, y la salida lo dice ({sv5.get('no_publicado')}, {sv5.get('rechazados')})")
c, sv5b = corre(Rv5, {"sesion": SESION, "publico": ["entregables/borrador-viejo.md"], "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}, {"de": "Texto largo. " * 200, "a": ""}]}]}, "--cuenta", "ana@ejemplo.test", "--forzar", "ventas/cuentas/entregables/borrador-viejo.md")
s5 = (Rv5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(c == 0 and s5.count("Avances: PRUEBA-CERRAR") == 1 and "Publicó: entregables/borrador-viejo.md" in s5, f"repetir la misma llamada arreglada escribe la entrada una sola vez, con «Publicó:» ({sv5b.get('error')})")
# un Estatus de proyecto sobre una raíz con «En corto» y «Estatus» a la vez: queda solo el Estatus
Rv4 = raiz_nueva()
pp4 = Rv4 / "ventas/precios/proyecto.md"; pp4.write_text(pp4.read_text(encoding="utf-8").replace("## En corto\n", "## Estatus\n2026-10-01 · **VIEJO.**\n\n## En corto\n", 1), encoding="utf-8")
c, sv = corre(Rv4, {"proyecto": {"estatus": f"{HOY} · **NUEVO.**"}}, "--cuenta", "ana@ejemplo.test", proyecto="ventas/precios")
pp4t = pp4.read_text(encoding="utf-8")
ok(c == 0 and "## En corto" not in pp4t and pp4t.count("## Estatus") == 1 and "**NUEVO.**" in pp4t, "con Estatus y En corto a la vez, el cierre deja solo el Estatus")

print("cerrar.py: la cuenta que solo colabora, y «otros» fuera del área")
R2 = raiz_nueva()
c, s7 = corre(R2, CAMBIOS, "--cuenta", "carla@ejemplo.test")
ok("ventas/cuentas/sesiones.md" in s7["escritos"] and "ventas/area.md" in s7["escritos"] and any("Estatus del área" in r["motivo"] for r in s7["rechazados"]) and "PANORAMA-NUEVO" not in (R2 / "ventas/area.md").read_text(encoding="utf-8") and "Cliente Uno a punto de firmar" in (R2 / "ventas/area.md").read_text(encoding="utf-8"), "quien colabora en el área escribe la línea del proyecto pero no el Estatus del área")
c, s8 = corre(R2, {"sesion": SESION, "area": {"linea": "- `soporte/` — x"}, "estatus_area": f"{HOY} · **y.**"}, "--cuenta", "carla@ejemplo.test", proyecto="operacion/soporte")
ok(c == 1 and s8.get("fuera_del_proyecto") and not s8["escritos"] and "Colabora:" in s8.get("error", ""), "quien no responde por el proyecto ni colabora en él no escribe nada en él, y se le dice qué hacer (P57)")
# añadir `aportacion` a una cabecera no mueve `actualizado`; un cambio en el cuerpo sí
c, s8b = corre(R2, {"otros": [{"ruta": "ventas/cuentas/entregables/propuesta-base.md", "reemplazos": [{"de": "estado: vigente\nactualizado: 2026-09-20", "a": 'estado: vigente\naportacion: "La plantilla fija la estructura de toda propuesta."\nactualizado: 2026-09-20'}]}]}, "--cuenta", "ana@ejemplo.test")
pb = (R2 / "ventas/cuentas/entregables/propuesta-base.md").read_text(encoding="utf-8")
ok(c == 0 and "ventas/cuentas/entregables/propuesta-base.md" in s8b["escritos"] and 'aportacion: "La plantilla' in pb and "actualizado: 2026-09-20" in pb, "añadir aportacion por «otros» no mueve actualizado")
c, s8c = corre(R2, {"otros": [{"ruta": "ventas/cuentas/entregables/propuesta-base.md", "reemplazos": [{"de": "Cuerpo.", "a": "Cuerpo nuevo."}]}]}, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and f"actualizado: {HOY}" in (R2 / "ventas/cuentas/entregables/propuesta-base.md").read_text(encoding="utf-8"), "un cambio en el cuerpo sí la pone a hoy")
c, s9 = corre(R2, {"otros": [{"ruta": "guia.md", "reemplazos": [{"de": "Ana Prueba", "a": "X"}]}]})
ok(c == 1 and "guia.md" in s9.get("error", ""), "«otros» nunca toca guia.md")
c, s10 = corre(R2, {"otros": [{"ruta": "operacion/soporte/proyecto.md", "reemplazos": [{"de": "## Objetivo", "a": "## Objetivo"}]}]})
ok(s10["rechazados"] and "fuera del área" in s10["rechazados"][0]["motivo"] and s10["escritos"] == [], "«otros» fuera del área del proyecto se rechaza sin --fuera-del-area")

print("cerrar.py: alguien escribió desde la apertura; lo propio no cuenta; sin consola no se mira")
R3 = raiz_nueva()
viejo = time.time() - 7200
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R3 / "ventas/cuentas" / f_, (viejo, viejo))
os.utime(R3 / "ventas/area.md", (viejo, viejo))
p = R3 / "ventas/cuentas/proyecto.md"
p.write_text(p.read_text(encoding="utf-8") + "\n- Paso que puso otra persona.\n", encoding="utf-8")
abierto = datetime.datetime.now(ZoneInfo("America/Mexico_City")).replace(microsecond=0) - datetime.timedelta(hours=1)
c, s11 = corre(R3, CAMBIOS, "--abierto", abierto.isoformat(), "--cuenta", "ana@ejemplo.test")
ok([a["ruta"] for a in s11["ajenos"]] == ["ventas/cuentas/proyecto.md"] and "-06:00" in s11["ajenos"][0]["hora"] or "-05:00" in s11["ajenos"][0]["hora"], f"dice qué archivo cambió otra persona, con la hora en la zona de la organización ({s11['ajenos']})")
ok("- Paso que puso otra persona." in p.read_text(encoding="utf-8") and "- Firmar con Cliente Uno." in p.read_text(encoding="utf-8"), "escribe encima de su versión, no de la de la apertura")
# 1.25.1: la salida empieza por «respuesta», con la marca del tablero armada y los avisos en llano, para que el cierre no se los salte
_r = s11.get("respuesta") or []
ok(list(s11)[0] == "respuesta" and len(_r) >= 3 and _r[0].startswith("1. La marca del tablero") and "«Tablero Organización de prueba»" in _r[0] and "completo" in _r[0], "la respuesta va primero y empieza por la marca del tablero, con el nombre del tablero y el de antes de la 1.18")
_op = json.loads(_r[0].split("con ops: ", 1)[1].split(" (un documento nuevo", 1)[0])
ok(_op == [{"op": "set", "path": f"cierres/{s11['documento']}", "data": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": s11["hora"], "cuenta": "ana@ejemplo.test"}}], f"la marca lleva el documento, el proyecto, su título, la hora y la cuenta ({_op})")
ok("sesión cerrada · 4 archivos" in _r[1] and "Tablero: avisado" in _r[1] and "no se pudo avisar" in _r[1] and "sin el conector" in _r[1] and "esta cuenta no tiene" in _r[1], "el recuadro lleva una fila para el tablero, con sus cuatro formas")
ok(any("alguien más escribió ventas/cuentas/proyecto.md a las " in x and "sumé lo de hoy encima" in x for x in _r), "el archivo ajeno sale en llano, con su hora")
ok(s.get("respuesta") and not any("alguien más escribió" in x for x in s["respuesta"]) and s["respuesta"][-1].endswith("Nada más: el resumen largo ya está en los archivos."), "sin ajenos no hay línea de ajenos, y la respuesta termina con lo de cerrar.md y «Nada más»")
# con un sin_match, la marca se pide después de resolverlo, y la llamada que repite no la vuelve a pedir
_c, _sm = corre(raiz_nueva(), {**CAMBIOS, "proyecto": {**CAMBIOS["proyecto"], "reemplazos": [{"de": "- esto no está", "a": "- x"}]}}, "--cuenta", "ana@ejemplo.test")
ok(_sm["sin_match"] and _sm["respuesta"][0].startswith("1. Hay «sin_match»") and _sm["respuesta"][1].startswith("2. La marca del tablero"), "con sin_match, resolverlo va antes que la marca")
c, s12 = corre(R3, {"proyecto": {"reemplazos": [{"de": "- Paso que puso otra persona.", "a": "- Paso ajeno, visto."}]}}, "--abierto", abierto.isoformat())
ok(s12["ajenos"] == [] and s12["escritos"] == ["ventas/cuentas/proyecto.md"], "la segunda llamada de la misma sesión no da por ajeno lo que ella misma escribió")
# una llamada a mitad de sesión (solo reemplazos) no es un cierre: sin marca y sin «sesión cerrada»
ok(s12["respuesta"][0].startswith("Esta llamada no cierra la sesión") and not any("cierres/" in x or "sesión cerrada" in x for x in s12["respuesta"]), "solo reemplazos: la respuesta dice que la sesión sigue abierta, sin marca ni recuadro de cierre")
R4 = raiz_nueva()
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R4 / "ventas/cuentas" / f_, None)   # como la copia sin consola: la fecha es la de la traída
c, s13 = corre(R4, CAMBIOS, "--abierto", abierto.isoformat(), "--sin-fechas")
ok(s13["ajenos"] == [] and len(s13["escritos"]) == 4, "con --sin-fechas (la copia) no se mira la fecha de nadie")
# sin consola, la devolución va antes que la marca
ok(s13["respuesta"][0].startswith("1. Primero devuelve los archivos") and s13["respuesta"][1].startswith("2. La marca del tablero"), "con --sin-fechas la devolución va primero y la marca después")
c, s14 = corre(raiz_nueva(), {"sesion": SESION}, "--abierto", "ahora: 2026-10-22")
ok(c == 2, "un --abierto que no es una hora ISO se rechaza con un mensaje")

print("cerrar.py: la fecha en la zona de la organización, no en la de la máquina")
R5 = raiz_nueva()
c, s15 = corre(R5, {"sesion": SESION}, env={"TZ": "UTC"})
ok(f"actualizado: {HOY}" in (R5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "actualizado lleva la fecha de la organización aunque la máquina esté en UTC")
MANANA = (datetime.date.fromisoformat(HOY) + datetime.timedelta(days=1)).isoformat()
AYER = (datetime.date.fromisoformat(HOY) - datetime.timedelta(days=1)).isoformat()
R5b = raiz_nueva()
c, s15b = corre(R5b, {"sesion": SESION.replace(HOY, MANANA)})
ok(c == 1 and "error" in s15b and MANANA in s15b["error"] and HOY in s15b["error"] and "## " + MANANA not in (R5b / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "una entrada fechada mañana (el reloj en UTC) se rechaza diciendo qué día es hoy en la zona")
c, s15c = corre(R5b, {"decisiones": [DEC.replace(HOY, "2026-01-05")]})
ok(c == 1 and "error" in s15c and "2026-01-05" in s15c["error"], "una decisión con una fecha vieja también")
c, s15d = corre(R5b, {"sesion": SESION.replace(HOY, AYER)})
ok(c == 0 and "## " + AYER in (R5b / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "ayer vale: la sesión pudo cruzar la medianoche")
c, s15e = corre(R5b, {"decisiones": [DEC.replace(HOY, "2026-01-05")]}, "--cualquier-fecha")
ok(c == 0 and "## 2026-01-05 · El soporte" in (R5b / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8"), "con --cualquier-fecha pasa una fecha a propósito")

print("cerrar.py: finales de línea de Windows, archivos que faltan y codificación")
R6 = raiz_nueva()
ps = R6 / "ventas/cuentas/sesiones.md"
ps.write_bytes(ps.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
(R6 / "ventas/cuentas/decisiones.md").unlink()
c, s16 = corre(R6, CAMBIOS, "--cuenta", "ana@ejemplo.test")
b = ps.read_bytes()
ok(b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"") and f"actualizado: {HOY}".encode() in b and b"PRUEBA-CERRAR" in b, "un archivo con CRLF sigue en CRLF entero, con la cabecera al día")
ok(c == 0 and any(f["ruta"] == "ventas/cuentas/decisiones.md" for f in s16["fallidos"]) and "ventas/cuentas/proyecto.md" in s16["escritos"], "un archivo que falta va a fallidos y el resto se escribe igual, con el JSON")
f = R6.parent / "bom.json"; f.write_bytes(b"\xef\xbb\xbf" + json.dumps({"sesion": SESION.replace("PRUEBA", "BOM")}).encode())
r = subprocess.run([sys.executable, str(CERRAR), str(R6), "ventas/cuentas", str(f)], capture_output=True, text=True)
ok(r.returncode == 0 and "BOM-CERRAR" in ps.read_text(encoding="utf-8"), "un cambios.json con BOM se lee")

print("cerrar.py: quién escribió y quién publicó (1.23)")
RA = raiz_nueva()
abiertoA = (datetime.datetime.now(ZoneInfo("America/Mexico_City")) - datetime.timedelta(minutes=5)).isoformat()
(RA / "ventas/cuentas/taller/nota-nueva.md").write_text("---\nestado: borrador\nactualizado: 2026-10-01\naportacion: x\nbasado_en: []\n---\n# Nota\n", encoding="utf-8")
c, sa = corre(RA, {"sesion": SESION, "escribio": ["entregables/borrador-viejo.md", "/taller/nota-precios.md", "entregables/borrador-viejo.md"], "publico": ["entregables/kit-cuentas.md"]}, "--abierto", abiertoA)
sesA = (RA / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(c == 0 and "Avances: PRUEBA-CERRAR cerrada.\nEscribió: entregables/borrador-viejo.md, taller/nota-precios.md\nPublicó: entregables/kit-cuentas.md\nSesión de: Ana Prueba" in sesA, "«Escribió:» y «Publicó:» van antes de «Sesión de:», sin repetir y con la ruta normalizada")
ok(sa.get("sin_nombrar") == ["taller/nota-nueva.md"], f"lo cambiado desde la apertura que no se nombró vuelve en sin_nombrar ({sa.get('sin_nombrar')})")
RC = raiz_nueva()
(RC / "ventas/cuentas/taller/otra-nueva.md").write_text("---\nestado: borrador\n---\n# x\n", encoding="utf-8")
antes_c = (RC / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
c, sc_ = corre(RC, {"sesion": SESION, "escribio": ["entregables/kit-cuentas.md"]}, "--comprobar", "--abierto", abiertoA)
ok(c == 0 and sc_.get("comprobado") and "Escribió: entregables/kit-cuentas.md\nSesión de" in sc_.get("entrada", "") and sc_.get("sin_nombrar") == ["taller/otra-nueva.md"]
   and (RC / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == antes_c, "con --comprobar devuelve la entrada y lo que falta nombrar, y no escribe nada")
c, sb = corre(raiz_nueva(), {"sesion": SESION, "publico": ["entregables/borrador-viejo.md"]})
ok(c == 1 and "no está vigente" in sb.get("error", ""), "publicar algo que no está vigente se rechaza antes de escribir")
c, sc = corre(raiz_nueva(), {"sesion": SESION, "escribio": ["proyecto.md"]})
ok(c == 1 and "entregables/ o taller/" in sc.get("error", ""), "una ruta fuera de entregables/ y taller/ se rechaza")
c, sd = corre(raiz_nueva(), {"sesion": SESION, "escribio": ["entregables/no-existe.md"]})
ok(c == 1 and "no existe" in sd.get("error", ""), "un documento que no existe se rechaza")
c, se = corre(raiz_nueva(), {"escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "hace falta «sesion»" in se.get("error", ""), "sin entrada de sesión no hay dónde atribuir")
c, sf = corre(raiz_nueva(), {"sesion": SESION.replace("Sesión de", "Escribió: x\nSesión de"), "escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "a mano" in sf.get("error", ""), "una entrada que ya trae «Escribió:» y además la lista se rechaza")
c, sf2 = corre(raiz_nueva(), {"sesion": SESION.replace("Sesión de", "Escribio: entregables/kit-cuentas.md\nSesión de")})
ok(c == 1 and "a mano" in sf2.get("error", ""), "una «Escribió:» tecleada se rechaza aunque no venga la lista, también sin acento")
c, sf3 = corre(raiz_nueva(), {"sesion": SESION.replace("Sesión de: Ana Prueba · plugin 9.9.9", "Avances: más"), "escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "Sesión de" in sf3.get("error", ""), "con «escribio», una entrada sin «Sesión de:» se rechaza: no habría a quién atribuirlo")
RP = raiz_nueva()
c, sp = corre(RP, {"sesion": SESION, "publico": ["entregables/borrador-viejo.md"],
                   "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}]}]})
ok(c == 0 and "Publicó: entregables/borrador-viejo.md" in (RP / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
   and "estado: vigente" in (RP / "ventas/cuentas/entregables/borrador-viejo.md").read_text(encoding="utf-8"), "publicar y cerrar en la misma llamada: el estado se mira sobre lo que deja «otros»")
RG = raiz_nueva()
c, sg = corre(RG, {"sesion": SESION})
ok(c == 0 and "Escribió:" not in (RG / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") and "sin_nombrar" not in sg, "sin documentos no hay líneas, y sin --abierto no hay sin_nombrar")

print("cerrar.py: la rotación de los registros (1.23)")
RR = raiz_nueva()
pdec = RR / "ventas/cuentas/decisiones.md"
viejo_dec = pdec.read_text(encoding="utf-8")
relleno = "".join(f"## 2026-09-{1 + i % 28:02d} · Decisión de relleno {i}\nDecidió: Ana Prueba\nPor qué: " + "x " * 600 + "\n\n" for i in range(90))
pdec.write_text(viejo_dec.replace("# Decisiones\n", "# Decisiones\n\n" + relleno, 1), encoding="utf-8")
grande = pdec.read_text(encoding="utf-8")
c, sr = corre(RR, {"sesion": SESION, "decisiones": [DEC]})
anio = HOY[:4]
arch = RR / f"ventas/cuentas/decisiones-2026.md"
vivo = pdec.read_text(encoding="utf-8")
ok(c == 0 and arch.is_file() and arch.read_text(encoding="utf-8") == grande, "un decisiones.md de más de 100 KB se archiva entero, tal cual, con el año de su entrada más nueva")
ok(vivo.startswith(f"---\nestado: vigente\nactualizado: {HOY}\n---\n# ") and "Archivado: decisiones-2026.md." in vivo and vivo.count("\n## ") == 1 and f"## {HOY} · El soporte" in vivo,
   "el vivo queda con su cabecera, su título, la línea «Archivado:» y solo la decisión de hoy")
ok(vivo.index("Archivado:") < vivo.index(f"## {HOY}"), "la línea «Archivado:» va delante de la primera entrada, fuera de ella")
ok([x["a"] for x in sr.get("rotados", [])] == ["ventas/cuentas/decisiones-2026.md"] and sr["rotados"][0]["motivo"] == "pasa de 100 KB" and "ventas/cuentas/decisiones-2026.md" in sr["escritos"],
   f"vuelve en «rotados» y en «escritos» ({sr.get('rotados')})")
ok(not (RR / "ventas/cuentas/sesiones-2026.md").exists(), "un registro pequeño no se archiva")
pdec.write_text(vivo + relleno, encoding="utf-8")
c, sr2 = corre(RR, {"sesion": SESION.replace("PRUEBA-CERRAR la llamada", "otra"), "decisiones": [DEC.replace("menos de 24", "menos de 12")]})
vivo2 = pdec.read_text(encoding="utf-8")
ok((RR / "ventas/cuentas/decisiones-2026-2.md").is_file() and "Archivado: decisiones-2026.md, decisiones-2026-2.md." in vivo2, "el segundo del mismo año es «-2», y «Archivado:» los lista a los dos")
RY = raiz_nueva()
pses = RY / "ventas/cuentas/sesiones.md"
pses.write_text(pses.read_text(encoding="utf-8").replace("2026-", "2025-"), encoding="utf-8")
c, sy = corre(RY, {"sesion": SESION})
ok((RY / "ventas/cuentas/sesiones-2025.md").is_file() and any(x["motivo"] == "cambió el año" for x in sy.get("rotados", [])) and f"## {HOY}" in pses.read_text(encoding="utf-8"),
   "al cambiar el año, la bitácora del año anterior se archiva con ese año y la entrada de hoy abre la nueva")
RD = raiz_nueva()
pd_ = RD / "ventas/cuentas/decisiones.md"; pd_.write_text(grande, encoding="utf-8")
(RD / "ventas/cuentas/decisiones-2026.md").write_text(grande, encoding="utf-8")   # una rotación que no llegó a encoger el vivo
c, sd_ = corre(RD, {"sesion": SESION})
ok(c == 0 and not (RD / "ventas/cuentas/decisiones-2026-2.md").exists() and sd_.get("rotados", [{}])[0].get("ya_estaba") and "Archivado: decisiones-2026.md." in pd_.read_text(encoding="utf-8"),
   "un decisiones.md grande se archiva en un cierre sin decisión, y si ya hay un archivado idéntico no se duplica: solo se encoge el vivo")
ok(len(sd_["escritos"]) == len(set(sd_["escritos"])), f"«escritos» no repite archivos ({sd_['escritos']})")
RQ = raiz_nueva()
pq = RQ / "ventas/cuentas/decisiones.md"
extra_q = f"## {HOY} · Una entrada que llegó después de la rotación a medias\nDecidió: Beto Prueba\nPor qué: x.\n\n"
pq.write_text(grande.replace("# Decisiones\n\n", "# Decisiones\n\n" + extra_q, 1), encoding="utf-8")
(RQ / "ventas/cuentas/decisiones-2026.md").write_text(grande, encoding="utf-8")   # el archivado que sí se devolvió
c, sq = corre(RQ, {"sesion": SESION})
vq = pq.read_text(encoding="utf-8")
ok(not (RQ / "ventas/cuentas/decisiones-2026-2.md").exists() and "Una entrada que llegó después" in vq and vq.count("\n## ") == 1,
   "una rotación devuelta a medias, con una entrada nueva en el vivo, no duplica: el vivo se queda solo con lo que el archivado no tiene")
RS = raiz_nueva()
psm = RS / "ventas/cuentas/decisiones.md"
psm.write_text(psm.read_text(encoding="utf-8").replace("2026-", "2025-"), encoding="utf-8")
c, ss_ = corre(RS, {"sesion": SESION})
ok(not (RS / "ventas/cuentas/decisiones-2025.md").exists(), "un cierre sin decisión no archiva por año un decisiones.md pequeño: sus decisiones seguirían leyéndose al año siguiente")
RU = raiz_nueva()
pu = RU / "ventas/cuentas/decisiones.md"
pu.write_text(grande.replace("# Decisiones\n\n", "# Decisiones\n\nArchivado: decisiones-2019.md.\n\n", 1), encoding="utf-8")
c, su = corre(RU, {"decisiones": [DEC]})
ok("Archivado: decisiones-2019.md, decisiones-2026.md." in pu.read_text(encoding="utf-8"), "la línea «Archivado:» conserva los que nombraba aunque no estén en la carpeta (sin consola)")
RH = raiz_nueva()
ph = RH / "ventas/cuentas/decisiones.md"; ph.write_text(grande.split("---\n", 2)[2], encoding="utf-8")   # sin cabecera
(RH / "ventas/cuentas/decisiones-2025.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n## 2025-03-01 · Vieja\nDecidió: Ana\n", encoding="utf-8")
c, sh_ = corre(RH, {"decisiones": [DEC]})
ah = (RH / "ventas/cuentas/decisiones-2026.md").read_text(encoding="utf-8")
ok(ah.startswith("---\nestado: vigente\nactualizado: 2026-") and "Archivado: decisiones-2025.md, decisiones-2026.md." in ph.read_text(encoding="utf-8"),
   "un registro sin cabecera se archiva con ella, y «Archivado:» lista también los archivados hechos a mano")
RN = raiz_nueva()
pn = RN / "ventas/cuentas/decisiones.md"; pn.write_text(grande, encoding="utf-8")
c, sn = corre(RN, {"decisiones": [DEC]}, "--sin-rotar")
ok(c == 0 and not (RN / "ventas/cuentas/decisiones-2026.md").exists() and "rotados" not in sn, "con --sin-rotar no se archiva nada")

print("cerrar.py: dos cierres a la vez sobre el mismo proyecto")
spec = importlib.util.spec_from_file_location("cerrar", CERRAR); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
R7 = raiz_nueva()
viejo = time.time() - 7200
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R7 / "ventas/cuentas" / f_, (viejo, viejo))
os.utime(R7 / "ventas/area.md", (viejo, viejo))
leer_original = m.leer
cruce = threading.Event()
def leer_lento(p):
    """El cierre A lee y se entretiene antes de escribir; B llega mientras: el cerrojo lo hace esperar y después B
    escribe encima de lo de A, y lo de A le sale como ajeno «durante»."""
    t = leer_original(p)
    # en sesiones.md, que es donde los dos escriben (desde la 1.26.4 A escribe antes sus decisiones, que B no toca)
    if threading.current_thread().name == "A" and pathlib.Path(p).name == "sesiones.md" and not cruce.is_set():
        cruce.set(); time.sleep(0.5)
    return t
m.leer = leer_lento
cambA = dict(CAMBIOS, sesion=SESION.replace("PRUEBA-CERRAR la llamada", "cierre A"))
cambB = {"sesion": SESION.replace("PRUEBA-CERRAR la llamada", "cierre B"), "proyecto": {"reemplazos": [{"de": "- Sostener la llamada semanal con cada cliente.", "a": "- Llamada quincenal con cada cliente (B)."}]}}
fa, fb = R7.parent / "a.json", R7.parent / "b.json"
fa.write_text(json.dumps(cambA, ensure_ascii=False)); fb.write_text(json.dumps(cambB, ensure_ascii=False))
salidas = {}
m.print = lambda *a, **k: salidas.__setitem__(threading.current_thread().name, json.loads(a[0]))   # la salida de cada hilo, aparte
def cierre(nombre, f, abierto_):
    m.main(["cerrar.py", str(R7), "ventas/cuentas", str(f), "--abierto", abierto_])
hA = (abierto - datetime.timedelta(minutes=1)).isoformat(); hB = (abierto - datetime.timedelta(minutes=2)).isoformat()
ta = threading.Thread(target=cierre, args=("A", fa, hA), name="A"); tb = threading.Thread(target=cierre, args=("B", fb, hB), name="B")
ta.start(); cruce.wait(); time.sleep(0.05); tb.start(); ta.join(); tb.join()
ses7 = (R7 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"); pro7 = (R7 / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok("cierre A" in ses7 and "cierre B" in ses7 and "## 2026-10-01 (propuesta enviada)" in ses7, "las dos entradas quedan, y la anterior también")
ok("- Firmar con Cliente Uno." in pro7 and "(B)." in pro7, "los pasos que cambió cada cierre quedan los dos")
ok(any(a["ruta"] == "ventas/cuentas/sesiones.md" for a in salidas["B"]["ajenos"]) and not any(a["ruta"] == "ventas/cuentas/sesiones.md" for a in salidas["A"]["ajenos"]), f"cada cierre dice lo que escribió el otro y nunca lo suyo (A: {[a['ruta'] for a in salidas['A']['ajenos']]}; B: {[a['ruta'] for a in salidas['B']['ajenos']]})")

print("--comprobar: decisiones parecidas y notas sin atar (1.26.3)")
RC = raiz_nueva()
dec_c = f"## {HOY} · Cliente Uno se sigue atendiendo desde operación, no desde ventas\nDecidió: Ana Prueba\nPor qué: soporte la lleva entera."
antes_c = {q: q.read_bytes() for q in RC.rglob("*") if q.is_file()}
def ids_de(s):
    return [x["id"] for p_ in (s.get("parecidas") or []) for x in p_["parecidas"]]
c, s = corre(RC, {"decisiones": [dec_c]}, "--comprobar")
ok(c == 0 and ids_de(s) == ["ventas/cuentas#2026-09-26"], f"enseña la decisión vigente con un título parecido, con su identificador ({ids_de(s) if c == 0 else s})")
ok("ventas/cuentas#2026-09-20" not in ids_de(s), "no la que otra decisión ya reemplazó (la 2026-09-26 reemplaza a la 2026-09-20)")
ok(all(q.read_bytes() == b for q, b in antes_c.items()), "no escribe nada")
c, s = corre(RC, {"decisiones": [dec_c + "\nReemplaza: ventas/cuentas#2026-09-26 · Cliente Uno se sigue atendiendo desde ventas"]}, "--comprobar")
ok(c == 0 and ids_de(s) == [], f"la que su «Reemplaza:» ya nombra no sale ({ids_de(s)})")
c, s = corre(RC, {"decisiones": [dec_c + "\nReemplaza: operacion/soporte#2026-09-26 · otra cosa"]}, "--comprobar")
ok(c == 0 and ids_de(s) == ["ventas/cuentas#2026-09-26"], f"un «Reemplaza:» a otro proyecto con la misma fecha no la esconde ({ids_de(s)})")
c, s = corre(RC, {"decisiones": [f"## {HOY} · El soporte de Cliente Uno responde en menos de 24 horas\nDecidió: Ana Prueba\nPor qué: x."]}, "--comprobar")
ok(c == 0 and ids_de(s) == [], f"en un registro pequeño, compartir «Cliente» y «soporte» no basta: la decisión del eval 03 no trae ninguna ({ids_de(s)})")
# un registro de 24 decisiones donde «plugin» está en casi todas: sola no cuenta, y la reversión de verdad sí sale
RG = raiz_nueva(); pg = RG / "ventas/cuentas/decisiones.md"
filas = "".join(f"## 2026-10-{i:02d} · El plugin {x} tema {i}\nDecidió: Ana Prueba\nPor qué: x.\n\n" for i, x in enumerate(["cambia"] * 22, 1))
pg.write_text("---\nestado: vigente\n---\n# Decisiones\n\n" + filas + "## 2026-10-30 · El modo local del plugin queda congelado: solo arreglos\nDecidió: Ana Prueba\nPor qué: x.\n\n"
              "## 2026-10-31 · Los informes de revisión se miden por tamaño\nDecidió: Ana Prueba\nPor qué: x.\n", encoding="utf-8")
c, s = corre(RG, {"decisiones": [f"## {HOY} · El plugin congelado admite arreglos de mantenimiento en su modo local\nDecidió: Ana Prueba\nPor qué: x."]}, "--comprobar")
ok(c == 0 and ids_de(s) == ["ventas/cuentas#2026-10-30"], f"en un registro grande, la palabra de casi todos los títulos no cuenta y la reversión sí sale ({ids_de(s) if c == 0 else s})")
(RC / "ventas/cuentas/taller/nota-nueva.md").write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n# Nota\n", encoding="utf-8")
(RC / "ventas/cuentas/taller/nota-de-base.md").write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n# Nota\n", encoding="utf-8")
base_ = {"sesion": SESION, "escribio": ["taller/nota-nueva.md", "taller/nota-de-base.md"]}
c, s = corre(RC, base_, "--comprobar")
ok(c == 0 and sorted(s.get("sin_citar", [])) == ["taller/nota-de-base.md", "taller/nota-nueva.md"], f"las notas que la sesión escribió y nada cita ({s.get('sin_citar') if c == 0 else s})")
c, s = corre(RC, base_, "--comprobar", "--sin-fechas")
ok(c == 0 and "sin_citar" not in s, "sin consola no hay «sin_citar»: la copia no trae el taller")
c, s = corre(RC, dict(base_, proyecto={"reemplazos": "x"}), "--comprobar")
ok(c == 0 and isinstance(s, dict) and "sin_citar" in s, f"unos «reemplazos» que no son lista no tumban --comprobar ({str(s)[:120]})")
c, s = corre(RC, dict(base_, proyecto={"reemplazos": [{"de": "- Sostener la llamada semanal con cada cliente.", "a": "- Sostener la llamada semanal («taller/nota-nueva.md»)."}]},
                       otros=[{"ruta": "ventas/cuentas/entregables/kit-cuentas.md", "reemplazos": [{"de": "basado_en:", "a": "basado_en:\n  - ventas/cuentas/taller/nota-de-base.md"}]}]), "--comprobar")
ok(c == 0 and s.get("sin_citar") == [], f"cuenta lo que este cierre va a escribir: un paso nuevo con «» y un basado_en en «otros» ({s.get('sin_citar') if c == 0 else s})")
c, s = corre(RC, dict(base_, proyecto={"reemplazos": [{"de": "- ESTE TEXTO NO EXISTE.", "a": "- Con `taller/nota-nueva.md`."}]}), "--comprobar")
ok(c == 0 and "taller/nota-nueva.md" in s.get("sin_citar", []), "un reemplazo que no cuadra no cuenta como cita")
# atar con el cierre y abrir después: la apertura ya no la avisa (las dos usan la misma regla)
c, s = corre(RC, dict(base_, otros=[{"ruta": "ventas/cuentas/entregables/kit-cuentas.md", "reemplazos": [{"de": "basado_en:", "a": "basado_en:\n  - ventas/cuentas/taller/nota-de-base.md\n  - taller/nota-nueva.md"}]}]),
             "--cuenta", "ana@ejemplo.test")
ABRIR_ = CERRAR.parent / "abrir.py"
o_ = subprocess.run([sys.executable, str(ABRIR_), str(RC), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
av_ = next((l for l in o_.split("=== AVISOS")[1].split("\n") if "Notas de taller que nada cita" in l), "")
ok(c == 0 and "nota-nueva" not in av_ and "nota-de-base" not in av_, f"lo que el cierre ata, la apertura siguiente no lo avisa ({av_[:160]})")

print("cerrar.py: una decisión se escribe en cuanto se confirma (1.26.4)")
RD = raiz_nueva()
ab_ = datetime.datetime.now(ZoneInfo("America/Mexico_City")).replace(microsecond=0) - datetime.timedelta(minutes=5)
ABIERTO_ = ab_.isoformat()
DEC2 = f"## {HOY} · El piloto de Cliente Uno se factura cada mes\nDecidió: Ana Prueba\nPor qué: lo pidió compras."
c, s = corre(RD, {"decisiones": [DEC]}, "--cuenta", "ana@ejemplo.test", "--abierto", ABIERTO_)
ok(c == 0 and s["escritos"] == ["ventas/cuentas/decisiones.md"] and s.get("registradas") == [{"id": f"ventas/cuentas#{HOY}", "titulo": "El soporte de Cliente Uno responde en menos de 24 horas"}],
   f"a mitad de sesión escribe solo decisiones.md y devuelve su identificador ({s if c else (s['escritos'], s.get('registradas'))})")
ok(c == 0 and any("no cierra la sesión" in x for x in s["respuesta"]) and not any("db_write" in x for x in s["respuesta"]) and any("registradas_hoy" in x for x in s["respuesta"]),
   "no es un cierre: ni marca del tablero ni recuadro, y dice que el cierre no la vuelve a mandar")
c, s = corre(RD, {"sesion": SESION, "decisiones": [DEC, DEC2]}, "--comprobar", "--abierto", ABIERTO_)
hoy_ = {d["id"]: d for d in s.get("registradas_hoy", [])} if c == 0 else {}
ok(c == 0 and [(d["id"], d["titulo"], d.get("esta_sesion")) for d in s.get("ya_estaban", [])] == [(f"ventas/cuentas#{HOY}", "El soporte de Cliente Uno responde en menos de 24 horas", True)]
   and [p_["decision"] for p_ in s.get("parecidas", [])] in ([], ["El piloto de Cliente Uno se factura cada mes"]),
   f"--comprobar dice cuál ya estaba y solo mira parecidas para la que falta ({s})")
ok(hoy_.get(f"ventas/cuentas#{HOY}", {}).get("esta_sesion") is True, f"«registradas_hoy» la marca como de esta sesión ({s.get('registradas_hoy') if c == 0 else s})")
c, s = corre(RD, {"sesion": SESION, "decisiones": [DEC]}, "--comprobar", "--abierto", (ab_ - datetime.timedelta(minutes=1)).isoformat())
ok(c == 0 and [d.get("esta_sesion") for d in s.get("registradas_hoy", [])] == [None], "con otra hora de apertura (otra sesión, o una conversación perdida) la ve, sin marcarla como suya")
dec_antes = (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
c, s = corre(RD, dict(CAMBIOS, decisiones=[DEC, DEC2]), "--cuenta", "ana@ejemplo.test", "--abierto", ABIERTO_)
dec_d = (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(c == 0 and dec_d.count("El soporte de Cliente Uno responde en menos") == 1 and dec_d.index("El piloto") < dec_d.index("El soporte de Cliente Uno responde"),
   "el cierre que la vuelve a mandar no la duplica, y escribe la que faltaba encima")
ok(c == 0 and not any(a_["ruta"] == "ventas/cuentas/decisiones.md" for a_ in s["ajenos"]), f"lo que escribió la misma sesión a mitad no le sale como ajeno ({s['ajenos'] if c == 0 else s})")
ses_d, dec_p = RD / "ventas/cuentas/sesiones.md", RD / "ventas/cuentas/decisiones.md"
ok(os.stat(ses_d).st_mtime_ns >= os.stat(dec_p).st_mtime_ns, "en un cierre, la bitácora se escribe después de las decisiones")
c, s = corre(RD, {"decisiones": [DEC.replace("es la condición para firmar", "otra razón")]}, "--abierto", ABIERTO_)
ok(c == 0 and s.get("distintas") and not s.get("registradas") and (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8") == dec_d
   and any("«distintas»" in x for x in s["respuesta"]), f"la misma cabecera con otro texto no se escribe y queda como pendiente que se pregunta ({s if c else s.get('distintas')})")
# la rotación a mitad de sesión: solo decisiones.md
RR = raiz_nueva()
sp = RR / "ventas/cuentas/sesiones.md"
sp.write_text(sp.read_text(encoding="utf-8") + "".join(f"## 2026-10-{(i % 28) + 1:02d}\nTema: relleno {i}.\nAvances: {'x' * 60}\n\n" for i in range(600)), encoding="utf-8")
c, s = corre(RR, {"decisiones": [DEC]}, "--abierto", ABIERTO_)
ok(c == 0 and not s.get("rotados") and not any(e.startswith("ventas/cuentas/sesiones") for e in s["escritos"]), f"a mitad de sesión no archiva sesiones.md, aunque pase del límite ({s.get('rotados') if c == 0 else s})")
c, s = corre(RR, {"sesion": SESION}, "--abierto", ABIERTO_)
ok(c == 0 and any(r["de"] == "ventas/cuentas/sesiones.md" for r in s.get("rotados", [])), "el cierre sí lo archiva")
dp = RR / "ventas/cuentas/decisiones.md"
dp.write_text(dp.read_text(encoding="utf-8") + "".join(f"## 2026-10-{(i % 28) + 1:02d} · Relleno número {i}\nDecidió: Ana Prueba\nPor qué: {'x' * 60}\n\n" for i in range(600)), encoding="utf-8")
c, s = corre(RR, {"decisiones": [DEC2]}, "--abierto", ABIERTO_)
ok(c == 0 and any(r["de"] == "ventas/cuentas/decisiones.md" for r in s.get("rotados", [])) and s.get("registradas"), "a mitad de sesión archiva decisiones.md si pasa del límite y escribe en el nuevo")
c, s = corre(RR, {"sesion": SESION, "decisiones": [DEC2]}, "--comprobar", "--abierto", ABIERTO_)
ok(c == 0 and s.get("ya_estaban") and any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), "tras archivar, el cierre la sigue viendo como ya escrita")

print("cerrar.py: lo que encontró la revisión de la 1.26.4")
# dos llamadas a la vez con la misma cabecera: la comprobación va bajo el cerrojo
RX = raiz_nueva()
spec2 = importlib.util.spec_from_file_location("cerrar2", CERRAR); m2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(m2)
orig_ya = m2.ya_registradas
primera = threading.Event()
def ya_lenta(*a, **k):
    r = orig_ya(*a, **k)
    if threading.current_thread().name in ("X", "Y") and not primera.is_set():
        primera.set(); time.sleep(0.6)   # las dos leen el registro antes de que ninguna escriba
    return r
m2.ya_registradas = ya_lenta
salidas2 = {}
m2.print = lambda *a, **k: salidas2.__setitem__(threading.current_thread().name, json.loads(a[0]))
DX = f"## {HOY} · Tope de gasto del piloto\nDecidió: Ana Prueba\nPor qué: X."
DY = f"## {HOY} · Tope de gasto del piloto\nDecidió: Beto Prueba\nPor qué: Y."
fx, fy = RX.parent / "x.json", RX.parent / "y.json"
fx.write_text(json.dumps({"decisiones": [DX]}, ensure_ascii=False)); fy.write_text(json.dumps({"decisiones": [DY]}, ensure_ascii=False))
tx = threading.Thread(target=lambda: m2.main(["cerrar.py", str(RX), "ventas/cuentas", str(fx), "--abierto", ABIERTO_]), name="X")
ty = threading.Thread(target=lambda: m2.main(["cerrar.py", str(RX), "ventas/cuentas", str(fy), "--abierto", (ab_ - datetime.timedelta(minutes=3)).isoformat()]), name="Y")
tx.start(); ty.start(); tx.join(); ty.join()
dx = (RX / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(dx.count("Tope de gasto del piloto") == 1 and len(salidas2["X"].get("registradas", []) + salidas2["Y"].get("registradas", [])) == 1
   and (salidas2["X"].get("distintas") or salidas2["Y"].get("distintas")), f"dos llamadas a la vez no escriben dos veces la misma cabecera, y la segunda la da como «distintas» ({dx.count('Tope de gasto del piloto')})")
# una sesión abierta varios días: lo suyo se ve aunque sea de hace tres días, y refechado no se duplica
RM = raiz_nueva()
viejo_ = (datetime.date.fromisoformat(HOY) - datetime.timedelta(days=3)).isoformat()
DM = f"## {viejo_} · El anexo va firmado por dirección\nDecidió: Ana Prueba\nPor qué: lo pide el cliente."
c, s = corre(RM, {"decisiones": [DM]}, "--abierto", ABIERTO_, "--cualquier-fecha")
c, s = corre(RM, {"sesion": SESION, "decisiones": [DM.replace(viejo_, HOY)]}, "--comprobar", "--abierto", ABIERTO_)
ok(c == 0 and any(d.get("esta_sesion") and viejo_ in d["id"] for d in s.get("registradas_hoy", [])), f"«registradas_hoy» trae lo de esta sesión aunque sea de hace tres días ({s.get('registradas_hoy') if c == 0 else s})")
ok(c == 0 and s.get("ya_estaban") and s["ya_estaban"][0].get("misma_sesion"), "la misma decisión refechada a hoy se reconoce como ya escrita por esta sesión")
c, s = corre(RM, {"sesion": SESION, "decisiones": [DM]}, "--comprobar", "--abierto", ABIERTO_)
ok(c == 0 and s.get("ya_estaban"), f"reenviada con su fecha original no tumba el cierre por la fecha ({s if c else s.get('ya_estaban')})")
# esta_sesion no se cruza entre proyectos, y sin --abierto no se marca nada
RP = raiz_nueva()
shutil.copytree(RP / "ventas/cuentas", RP / "ventas/otro")
c, s = corre(RP, {"decisiones": [DEC]}, "--abierto", ABIERTO_, proyecto="ventas/otro")
(RP / "ventas/cuentas/decisiones.md").write_text((RP / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8").replace("# Decisiones\n", "# Decisiones\n\n" + DEC2 + "\n", 1), encoding="utf-8")
c, s = corre(RP, {"sesion": SESION}, "--comprobar", "--abierto", ABIERTO_)
ok(c == 0 and not any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), f"lo escrito en otro proyecto no se marca como de esta sesión ({s.get('registradas_hoy') if c == 0 else s})")
c, s = corre(RP, {"decisiones": [f"## {HOY} · Sin hora de apertura\nDecidió: Ana Prueba\nPor qué: x."]}, "--sin-fechas")
c, s = corre(RP, {"sesion": SESION}, "--comprobar", "--sin-fechas")
ok(c == 0 and not any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), "sin --abierto no se marca nada como de esta sesión")
# sin consola, la llamada a mitad de sesión manda devolver antes de dar nada por registrado
c, s = corre(raiz_nueva(), {"decisiones": [DEC]}, "--sin-fechas", "--abierto", ABIERTO_)
ok(c == 0 and "devolver" in s["respuesta"][0] and s.get("registradas"), f"sin consola, devolver va primero ({s['respuesta'][:1] if c == 0 else s})")
# a mitad de sesión, --comprobar no trae lo del cierre
c, s = corre(raiz_nueva(), {"decisiones": [DEC2]}, "--comprobar", "--abierto", ABIERTO_)
ok(c == 0 and "registradas_hoy" not in s and "sin_citar" not in s and "sin_nombrar" not in s, f"--comprobar sin «sesion» no trae lo del cierre ({sorted(s) if c == 0 else s})")
# el lote: dos cabeceras iguales, o un «## » en el cuerpo, se rechazan
c, s = corre(raiz_nueva(), {"decisiones": [DEC, DEC + "\nDescartado: otra cosa."]})
ok(c == 1 and "misma cabecera" in s.get("error", ""), "dos decisiones del lote con la misma cabecera se rechazan")
c, s = corre(raiz_nueva(), {"decisiones": [DEC + "\n## Otra cosa"]})
ok(c == 1 and "en su cuerpo" in s.get("error", ""), "una decisión con otra línea «## » en el cuerpo se rechaza")
# un cierre con una decisión en «distintas» la deja como pendiente, antes de la marca
RQ = raiz_nueva()
c, s = corre(RQ, {"decisiones": [DEC]}, "--abierto", ABIERTO_)
c, s = corre(RQ, dict(CAMBIOS, decisiones=[DEC.replace("es la condición para firmar", "otra razón")]), "--cuenta", "ana@ejemplo.test", "--abierto", ABIERTO_)
i_d = next((i for i, x in enumerate(s["respuesta"]) if "«distintas»" in x), 99); i_m = next((i for i, x in enumerate(s["respuesta"]) if "db_write" in x), -1)
ok(c == 0 and i_d < i_m, f"en el cierre, «distintas» es un pendiente que va antes de la marca del tablero ({i_d}, {i_m})")

print("cerrar.py: a quién avisar a mitad de sesión (1.26.5)")
RA = raiz_nueva()
c, s = corre(RA, {"decisiones": [DEC + "\nAfecta a: operacion/soporte (abre las incidencias)"]}, "--abierto", ABIERTO_)
ok(c == 0 and s.get("registradas") and s["registradas"][0].get("afecta", "").startswith("operacion/soporte") and any("a quién avisar" in x for x in s["respuesta"]),
   f"la decisión registrada lleva su «Afecta a» y la respuesta pide el aviso ({s.get('registradas') if c == 0 else s})")
c, s = corre(raiz_nueva(), {"decisiones": [DEC2]}, "--abierto", ABIERTO_)
ok(c == 0 and not any("a quién avisar" in x for x in s["respuesta"]), "sin «Afecta a», no pide aviso")

print("cerrar.py: el rastro del mantenimiento (1.26.8)")
# un cerrar.py que se dice 9.9.9: la raíz de prueba pide la versión mínima de esta estructura
_tmp = pathlib.Path(tempfile.mkdtemp())
CERRAR_NUEVO = _tmp / "cerrar.py"
CERRAR_NUEVO.write_text(CERRAR.read_text(encoding="utf-8").replace('ESTE_PLUGIN = "', 'ESTE_PLUGIN = "9.9.9"  # ', 1), encoding="utf-8")
import shutil as _sh   # P58: el script copiado lleva context_core junto a él, como lo deja preparar.py
_sh.copytree(CERRAR.parents[2] / "lib" / "context_core", _tmp / "context_core")
import re as _re
_vm = _re.search(r'STRUCTURE_MINIMUM = "([\d.]+)"', (CERRAR.parents[2] / "lib" / "context_core" / "minimum.py").read_text(encoding="utf-8")).group(1)


def raiz_rastro(minima=None):
    r = raiz_nueva()
    g = r / "guia.md"
    g.write_text(g.read_text(encoding="utf-8").rstrip("\n") + f"\n\n## Versión mínima del plugin\n\n{minima or _vm}. Con un plugin anterior, esta carpeta se lee y no se escribe.\n", encoding="utf-8")
    return r


def corre_n(raiz, cambios, *extra, proyecto="ventas/cuentas"):
    f = raiz.parent / f"cambios-{time.time_ns()}.json"; f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(CERRAR_NUEVO), str(raiz), proyecto, str(f), *extra], capture_output=True, text=True)
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        return r.returncode, r.stdout + r.stderr


ARR = {"mantenimiento": {"nombre": "Ana Prueba", "arreglos": [{"ruta": "taller/nota-anterior.md", "que": "cabecera"},
                                      {"ruta": "entregables/kit.md", "que": "renombrado", "de": "entregables/kit-cuentas.md"}]}}
RM = raiz_rastro()
ses0 = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
m_antes = os.stat(RM / "ventas/cuentas/sesiones.md").st_mtime
c, s = corre_n(RM, ARR, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == [] and "entrada" not in s and (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == ses0,
   f"--comprobar no escribe, no repite la entrada y no ve trabajo sin sesión en archivos viejos ({s})")
c, s = corre_n(RM, ARR, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "no existen: entregables/kit.md" in str(s.get("error")), f"sin el archivo donde queda, no escribe ({s.get('error')})")
(RM / "ventas/cuentas/entregables/kit-cuentas.md").rename(RM / "ventas/cuentas/entregables/kit.md")
(RM / "ventas/cuentas/taller/nota-anterior.md").write_text("---\nestado: borrador\n---\n# x\n", encoding="utf-8")   # la cabecera: fecha de ahora
c, s = corre_n(RM, ARR, "--cuenta", "ana@ejemplo.test")
ses = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ent = ses[ses.index(f"## {HOY} (mantenimiento)"):].split("\n## ", 1)[0] if f"## {HOY} (mantenimiento)" in ses else ""
ok(c == 0 and s["escritos"] == ["ventas/cuentas/sesiones.md"] and "Arregló: taller/nota-anterior.md (cabecera), entregables/kit.md (antes entregables/kit-cuentas.md)" in ent
   and "Sesión de: mantenimiento de Ana Prueba · plugin 9.9.9" in ent, f"escribe la entrada con lo que arregló y quién ({s if c else ent})")
d_ = _re.search(r"^Último cierre: (\S+)$", ent, _re.M)
ok(bool(d_) and abs(datetime.datetime.fromisoformat(d_.group(1)).timestamp() - m_antes) < 2, f"«Último cierre» es la hora de sesiones.md antes de la entrada ({d_ and d_.group(1)})")
w_ = _re.search(r"^Escrita: (\S+)$", ent, _re.M)
ok(bool(w_) and abs(datetime.datetime.fromisoformat(w_.group(1)).timestamp() - time.time()) < 30, "y «Escrita», la hora de la entrada")
ok(ses.index(f"## {HOY} (mantenimiento)") < ses.index("## 2026-10-01"), "va arriba, como toda entrada")
ok(not any("db_write" in x or "sesión cerrada" in x for x in s.get("respuesta") or []), "la respuesta no pide la marca del tablero ni el recuadro de cierre")
c, s = corre_n(RM, ARR, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "no pasaron antes por --comprobar" in str(s.get("error")), "repetir la escritura sin comprobar otra vez se rechaza")
time.sleep(1.1)
A2 = {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-precios.md", "que": "cabecera"}, {"ruta": "taller/nota-anterior.md", "que": "renombrado", "de": "taller/nota-anterior.md"}]}}
c, s = corre_n(RM, A2, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == [], f"lo que arregló un mantenimiento anterior no es trabajo ajeno ({s})")
c, s = corre_n(RM, {"mantenimiento": {"arreglos": [A2["mantenimiento"]["arreglos"][0]]}}, "--cuenta", "ana@ejemplo.test")
ses = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
d2 = _re.findall(r"^Último cierre: (\S+)$", ses, _re.M)
ok(c == 0 and len(d2) == 2 and d2[0] == d2[1], f"un segundo arreglo hereda el «Último cierre» del primero ({d2})")
# una tarea del tablero encima: el último cierre sigue siendo el de antes
sm_ = RM / "ventas/cuentas/sesiones.md"
sm_.write_text(sm_.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {HOY} (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
c, s = corre_n(RM, {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-precios.md", "que": "cabecera"}]}}, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("ultimo_cierre") == d2[0], f"con una tarea encima, el último cierre sigue siendo el real ({s.get('ultimo_cierre')})")
# una tarea encima de una sesión: el último cierre real es el día siguiente a esa sesión, y lo de Carla en medio cuenta
RT2 = raiz_rastro()
pt2 = RT2 / "ventas/cuentas"
(pt2 / "taller/nota-anterior.md").write_text("Carla, sin sesión.\n", encoding="utf-8")
st2 = pt2 / "sesiones.md"
st2.write_text(st2.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {HOY} (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
c, s = corre_n(RT2, ARR, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == ["taller/nota-anterior.md"] and s.get("ultimo_cierre", "").startswith("2026-10-02T00:00:00"),
   f"una tarea encima no tapa el trabajo de Carla anterior a ella ({s})")

R2 = raiz_rastro()
(R2 / "ventas/cuentas/sesiones.md").write_text("# Sesiones\n\n## 2025-03-01\nTema: viejo.\nSesión de: Ana Prueba · plugin 1.20.0\n", encoding="utf-8")
A3 = {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-anterior.md", "que": "cabecera"}]}}
corre_n(R2, A3, "--cuenta", "ana@ejemplo.test", "--comprobar")
c, s = corre_n(R2, A3, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and not s.get("rotados") and not list((R2 / "ventas/cuentas").glob("sesiones-20*.md")), f"no rota la bitácora aunque su última entrada sea de otro año ({s.get('rotados') if c == 0 else s})")
c, s = corre_n(R2, {"sesion": SESION}, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and list((R2 / "ventas/cuentas").glob("sesiones-2025.md")), "y el cierre siguiente sí rota por el año de la última sesión, aunque arriba haya un arreglo de este año")
c, s = corre_n(raiz_rastro(), {"mantenimiento": {"arreglos": [{"ruta": "entregables/b.md", "que": "movido", "de": "b.md"}]}}, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("no_existen") == ["b.md"], f"«de» puede estar suelto en el proyecto, como en el ejemplo del anexo ({s})")

for que, cambios, extra, rx in (
        ("sin --cuenta", ARR, (), "--cuenta"),
        ("con una cuenta que no escribe en el proyecto", ARR, ("--cuenta", "beto@ejemplo.test"), "no es responsable"),
        ("con una cuenta que no existe", ARR, ("--cuenta", "nadie@ejemplo.test"), "no es responsable"),
        ("junto con la entrada de una sesión", dict(ARR, sesion=SESION), ("--cuenta", "ana@ejemplo.test"), "va solo"),
        ("sin consola", ARR, ("--cuenta", "ana@ejemplo.test", "--sin-fechas"), "consola"),
        ("con una clave mal escrita", {"mantenimento": ARR["mantenimiento"]}, ("--cuenta", "ana@ejemplo.test"), "no conozco"),
        ("con un archivo de fuentes/", {"mantenimiento": {"arreglos": [{"ruta": "fuentes/x.md", "que": "cabecera"}]}}, ("--cuenta", "ana@ejemplo.test"), "entregables/ o taller/"),
        ("con un archivo de restringido/", {"mantenimiento": {"arreglos": [{"ruta": "entregables/restringido/x.md", "que": "cabecera"}]}}, ("--cuenta", "ana@ejemplo.test"), "restringido"),
        ("movido sin «de»", {"mantenimiento": {"arreglos": [{"ruta": "taller/x.md", "que": "movido"}]}}, ("--cuenta", "ana@ejemplo.test"), "«de»"),
        ("vacío", {"mantenimiento": {}}, ("--cuenta", "ana@ejemplo.test"), "arreglos")):
    Rx = raiz_rastro(); antes_ = (Rx / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
    c, s = corre_n(Rx, cambios, *extra)
    ok(c == 1 and rx in str(s.get("error") if isinstance(s, dict) else s) and (Rx / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == antes_,
       f"se rechaza {que}, sin escribir nada ({s.get('error') if isinstance(s, dict) else s})")
for sec in ("Estatus", "Estado actual"):
    Rt = raiz_rastro()
    _pt = Rt / "ventas/cuentas/proyecto.md"
    _pt.write_text(_pt.read_text(encoding="utf-8").replace("# Cuentas\n", f"# Cuentas\n\n## {sec}\nProyecto terminado el 2026-10-30. Firmado.\n", 1), encoding="utf-8")
    c, s = corre_n(Rt, ARR, "--cuenta", "ana@ejemplo.test", "--comprobar")
    ok(c == 1 and "terminado" in str(s.get("error")), f"se rechaza en un proyecto terminado, también con «{sec}» ({s})")
Rv = raiz_rastro("1.26.0")
c, s = corre_n(Rv, ARR, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 1 and _vm in str(s.get("error")) and "sesión" in str(s.get("error")), f"se rechaza si la raíz pide una mínima anterior a la del rastro ({s})")
c, s = corre_n(raiz_rastro(), {"sesion": SESION.replace(f"## {HOY}", f"## {HOY} (mantenimiento)")}, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "etiqueta" in str(s.get("error")), "una «sesion» con la etiqueta del mantenimiento a mano se rechaza")

print("\n" + ("Todo bien." if not fallos else f"{fallos} fallo(s)."))
sys.exit(1 if fallos else 0)
