#!/usr/bin/env python3
"""Tests close.py (skill session): writes the close's content file by file without overwriting anyone.

Use: python3 tests/session/test_close.py
"""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, time

HERE = pathlib.Path(__file__).resolve().parent
CLOSE = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "session" / "close.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


def new_root():
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    shutil.copytree(HERE.parent / "board" / "root", r)
    # fixed, old file dates: freshly cloned, everything would look changed in the last few minutes
    old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
    for d, _, fs in os.walk(r):
        for n in fs: os.utime(os.path.join(d, n), (old, old))
    return r


def run(root, changes, *extra, project="ventas/cuentas", env=None):
    f = root.parent / f"cambios-{time.time_ns()}.json"; f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(CLOSE), str(root), project, str(f), *extra], capture_output=True, text=True, env={**os.environ, **(env or {})})
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        return r.returncode, r.stdout + r.stderr


from zoneinfo import ZoneInfo
import datetime
TODAY = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date().isoformat()   # the test root's zone
SESSION = f"## {TODAY}\nTema: PRUEBA-CERRAR la llamada.\nAvances: PRUEBA-CERRAR cerrada.\nSesión de: Ana Prueba · plugin 9.9.9"
DEC = f"## {TODAY} · El soporte de Cliente Uno responde en menos de 24 horas\nDecidió: Ana Prueba\nPor qué: es la condición para firmar."
CHANGES = {"sesion": SESSION, "decisiones": [DEC],
           "proyecto": {"estatus": f"{TODAY} · **Cliente Uno acepta si el soporte responde en 24 horas.**\n- **Siguiente:** firmar.",
                        "reemplazos": [{"de": "- Llamar a Cliente Uno antes del 2026-10-06 para cerrar la propuesta.", "a": "- Firmar con Cliente Uno."}]},
           "area": {"linea": "- `cuentas/` — las cuentas grandes; Cliente Uno a punto de firmar", "entregables": ["  - kit-cuentas — guía para preparar una cuenta · actualizado 2026-09-10"]},
           "estatus_area": f"{TODAY} · **PANORAMA-NUEVO del área, escrito por su responsable.**\n- **Siguiente:**\n  - Cerrar la propuesta de Cliente Uno. Es la única cuenta grande abierta."}

print("close.py: a normal close")
R = new_root()
c, s = run(R, CHANGES, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and set(s["escritos"]) == {"ventas/cuentas/sesiones.md", "ventas/cuentas/decisiones.md", "ventas/cuentas/proyecto.md", "ventas/area.md"}, f"writes the close's four files ({s if c else s['escritos']})")
ses = (R / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(ses.index(f"## {TODAY}\nTema: PRUEBA") < ses.index("## 2026-10-01") and "## 2026-10-01 (propuesta enviada)" in ses, "the new entry goes on top and the earlier ones remain")
ok(f"actualizado: {TODAY}" in ses.split("---")[1], "the header says updated today, in the organization's zone")
dec = (R / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(dec.index(f"## {TODAY} · El soporte") < dec.index("## 2026-09-26"), "the new decision goes on top")
pro = (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok("- Firmar con Cliente Uno." in pro and "antes del 2026-10-06" not in pro and "Segundo párrafo con detalle" in pro, "the exact replacement changes only that step")
ok(f"## Estatus\n{TODAY} · **Cliente Uno" in pro and pro.index("## Estatus") < pro.index("## Objetivo") and "## En corto" not in pro, "the Estatus replaces En corto in its place, below the title")
area = (R / "ventas/area.md").read_text(encoding="utf-8")
ok("Cliente Uno a punto de firmar" in area and "propuesta-base" not in area.split("## Proyectos")[1].split("## ")[0] and "- `precios/` — restringido" in area, "the project's line and its deliverables are rewritten; the other lines are not touched")
ok(f"## Estatus\n{TODAY} · **PANORAMA-NUEVO" in area and "## Panorama" not in area and "## Prioridades ahora" not in area and area.index("## Estatus") < area.index("## Quién participa"), "in an unmigrated area, the Estatus replaces the Panorama and removes Prioridades ahora")
ok("  - Ordenar los precios antes del cierre del trimestre." in area and s.get("fundidas") == ["Ordenar los precios antes del cierre del trimestre."], "the priority the new Estatus did not bring goes into «Siguiente» and is returned in fundidas")
ok(s["sin_match"] == [] and s["ajenos"] == [] and s["rechazados"] == [] and s["fallidos"] == [] and s["hora"].endswith("Z") and s["documento"].startswith("ventas--cuentas--") and "escrito_en" in s, "sin_match, ajenos, rechazados and fallidos empty; hora, documento and escrito_en to go on")
ok(not list((R / "ventas/cuentas").glob("*.cerrar-tmp")), "leaves no temporary files")

print("close.py: repeating does not duplicate; a replacement that does not match, crosses headings or shrinks is returned")
c, s2 = run(R, CHANGES, "--cuenta", "ana@ejemplo.test")
ok(set(s2["escritos"]) <= {"ventas/area.md"} and ses == (R / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "the same close again writes nothing (except the area's Estatus, which no longer has priorities to merge)")
c, s3 = run(R, {"proyecto": {"reemplazos": [{"de": "- Sostener la llamada", "a": "- X"}, {"de": "no está en el archivo", "a": "y"}]}})
ok(len(s3["sin_match"]) == 1 and s3["sin_match"][0]["veces"] == 0 and "- X" in (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8"), "the replacement that does not appear goes to sin_match; the one that does, is applied")
pro = (R / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
big = pro[pro.index("## Siguientes pasos"):]
c, s4 = run(R, {"proyecto": {"reemplazos": [{"de": big, "a": "## Siguientes pasos\n- Uno solo.\n"}]}})
ok(s4["escritos"] == [] and s4["sin_match"] and "cruza un encabezado" in s4["sin_match"][0]["motivo"], "a replacement that crosses a heading or goes over twelve lines is not applied")
c, s5 = run(R, {"proyecto": {"reemplazos": [{"de": "## Estado actual\n" + pro.split("## Estado actual\n")[1].split("## Siguientes")[0], "a": "## Estado actual\nx\n\n"}]}})
ok(s5["escritos"] == [] and (s5["rechazados"] or s5["sin_match"]), "a file that would shrink to less than half is not written without --forzar")
c, s6 = run(R, {"sesion": "Trabajamos en: sin fecha"})
ok(c == 1 and "error" in s6 and "sesion" in s6["error"], "an entry without «## AAAA-MM-DD» is rejected before writing anything")

print("close.py: the names of 1.21 go in and come out with those of 1.22")
c, sv = run(new_root(), {"sesion": f"## {TODAY}\nTrabajamos en: x\nAvances: y\nPendiente: z"})
ok(c == 1 and "Tema" in sv.get("error", ""), "a new entry with «Trabajamos en» or «Pendiente» is rejected")
c, sv = run(new_root(), {"decisiones": [DEC + "\nDescartamos: otra cosa."]})
ok(c == 1 and "Descartado" in sv.get("error", ""), "a new decision with «Descartamos» is rejected")
Rv = new_root()
c, sv = run(Rv, {"proyecto": {"estatus": "VIEJA-CLAVE sin fecha ni negrita"}}, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "AAAA-MM-DD" in sv.get("error", ""), "an Estatus that does not start with «AAAA-MM-DD · **frase**» is rejected")
Rv2 = new_root()
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8"); import re as _re
(Rv2 / "ventas/area.md").write_text(_re.sub(r"## Panorama\n.*?(?=^## )", "", av2, flags=_re.S | _re.M), encoding="utf-8")
c, sv = run(Rv2, {"estatus_area": f"{TODAY} · **NUEVO-ESTATUS.**"}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 0 and av2.index("## Estatus") < av2.index("## Qué es") and "## Prioridades ahora" not in av2, "in an area without Panorama, the Estatus is created below the title and removes Prioridades ahora")
pb = Rv2 / "ventas/cuentas/entregables/propuesta-base.md"
pb.write_text(pb.read_text(encoding="utf-8").replace("estado: vigente\n", 'estado: vigente\naportacion: "Toda propuesta parte de esta estructura."\n', 1), encoding="utf-8")
c, sv = run(Rv2, {"area": {"linea": "- `cuentas/` — x", "entregables": [{"archivo": "propuesta-base.md"}, {"archivo": "no-existe.md"}]}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("  - propuesta-base — Toda propuesta parte de esta estructura. · actualizado 2026-09-20" in av2 and len(sv["sin_match"]) == 1, "the deliverable's line is taken from its aportacion; one that does not exist goes to sin_match")
# a deliverable without aportacion keeps its earlier line; without «entregables», all are kept
Rv2 = new_root()
c, sv = run(Rv2, {"area": {"linea": "- `cuentas/` — y", "entregables": [{"archivo": "kit-cuentas.md"}]}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("  - kit-cuentas — guía para preparar una cuenta · actualizado 2026-09-10" in av2 and sv["sin_match"] and "se conservó" in sv["sin_match"][0]["motivo"], "a deliverable without aportacion keeps its index line and says so in sin_match")
c, sv = run(Rv2, {"area": {"linea": "- `cuentas/` — z"}}, "--cuenta", "ana@ejemplo.test")
av2 = (Rv2 / "ventas/area.md").read_text(encoding="utf-8")
ok("- `cuentas/` — z\n  - kit-cuentas — guía" in av2 and sv["sin_match"] == [], "without «entregables», the existing sub-lines are kept")
# publish in one call: «otros» turns the header to vigente before building the line in area.md
Rv3 = new_root()
pb3 = Rv3 / "ventas/cuentas/entregables/borrador-viejo.md"; tb = pb3.read_text(encoding="utf-8")
pb3.write_text(tb.replace("estado: borrador\n", 'estado: borrador\naportacion: "Vale para publicar."\n', 1), encoding="utf-8")
c, sv = run(Rv3, {"otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador\naportacion", "a": f"estado: vigente\nactualizado: {TODAY}\naportacion"}, {"de": "actualizado: 2026-08-01\n", "a": ""}]}], "area": {"linea": "- `cuentas/` — w", "entregables": [{"archivo": "borrador-viejo.md"}]}}, "--cuenta", "ana@ejemplo.test")
av3 = (Rv3 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 0 and f"  - borrador-viejo — Vale para publicar. · actualizado {TODAY}" in av3, "the line of the just-published deliverable carries today's date")
# publish and close in one call (1.24.2): if «otros» does not leave the document vigente (here, it rejects it because it would shrink it),
# nothing else is written and it says so; with the fixed call repeated, the entry comes out once
Rv5 = new_root()
pb5 = Rv5 / "ventas/cuentas/entregables/borrador-viejo.md"
pb5.write_text(pb5.read_text(encoding="utf-8") + "\n" + "Texto largo. " * 200, encoding="utf-8")
c, sv5 = run(Rv5, {"sesion": SESSION, "publico": ["entregables/borrador-viejo.md"], "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}, {"de": "Texto largo. " * 200, "a": ""}]}]}, "--cuenta", "ana@ejemplo.test")
s5 = (Rv5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
av5 = (Rv5 / "ventas/area.md").read_text(encoding="utf-8")
ok(c == 1 and "estado: borrador" in pb5.read_text(encoding="utf-8") and "PRUEBA-CERRAR" not in s5 and sv5.get("no_publicado") == ["entregables/borrador-viejo.md"] and "borrador-viejo —" not in av5,
   f"if the document did not end vigente, neither the entry nor the area.md line is written, and the output says so ({sv5.get('no_publicado')}, {sv5.get('rechazados')})")
c, sv5b = run(Rv5, {"sesion": SESSION, "publico": ["entregables/borrador-viejo.md"], "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}, {"de": "Texto largo. " * 200, "a": ""}]}]}, "--cuenta", "ana@ejemplo.test", "--forzar", "ventas/cuentas/entregables/borrador-viejo.md")
s5 = (Rv5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(c == 0 and s5.count("Avances: PRUEBA-CERRAR") == 1 and "Publicó: entregables/borrador-viejo.md" in s5, f"repeating the same fixed call writes the entry only once, with «Publicó:» ({sv5b.get('error')})")
# a project Estatus on a root with «En corto» and «Estatus» at once: only the Estatus remains
Rv4 = new_root()
pp4 = Rv4 / "ventas/precios/proyecto.md"; pp4.write_text(pp4.read_text(encoding="utf-8").replace("## En corto\n", "## Estatus\n2026-10-01 · **VIEJO.**\n\n## En corto\n", 1), encoding="utf-8")
c, sv = run(Rv4, {"proyecto": {"estatus": f"{TODAY} · **NUEVO.**"}}, "--cuenta", "ana@ejemplo.test", project="ventas/precios")
pp4t = pp4.read_text(encoding="utf-8")
ok(c == 0 and "## En corto" not in pp4t and pp4t.count("## Estatus") == 1 and "**NUEVO.**" in pp4t, "with Estatus and En corto at once, the close leaves only the Estatus")

print("close.py: the account that only collaborates, and «otros» outside the area")
R2 = new_root()
c, s7 = run(R2, CHANGES, "--cuenta", "carla@ejemplo.test")
ok("ventas/cuentas/sesiones.md" in s7["escritos"] and "ventas/area.md" in s7["escritos"] and any("Estatus del área" in r["motivo"] for r in s7["rechazados"]) and "PANORAMA-NUEVO" not in (R2 / "ventas/area.md").read_text(encoding="utf-8") and "Cliente Uno a punto de firmar" in (R2 / "ventas/area.md").read_text(encoding="utf-8"), "a collaborator in the area writes the project's line but not the area's Estatus")
c, s8 = run(R2, {"sesion": SESSION, "area": {"linea": "- `soporte/` — x"}, "estatus_area": f"{TODAY} · **y.**"}, "--cuenta", "carla@ejemplo.test", project="operacion/soporte")
ok(c == 1 and s8.get("fuera_del_proyecto") and not s8["escritos"] and "Colabora:" in s8.get("error", ""), "someone who neither answers for the project nor collaborates in it writes nothing in it, and is told what to do (P57)")
# adding `aportacion` to a header does not move `actualizado`; a change in the body does
c, s8b = run(R2, {"otros": [{"ruta": "ventas/cuentas/entregables/propuesta-base.md", "reemplazos": [{"de": "estado: vigente\nactualizado: 2026-09-20", "a": 'estado: vigente\naportacion: "La plantilla fija la estructura de toda propuesta."\nactualizado: 2026-09-20'}]}]}, "--cuenta", "ana@ejemplo.test")
pb = (R2 / "ventas/cuentas/entregables/propuesta-base.md").read_text(encoding="utf-8")
ok(c == 0 and "ventas/cuentas/entregables/propuesta-base.md" in s8b["escritos"] and 'aportacion: "La plantilla' in pb and "actualizado: 2026-09-20" in pb, "adding aportacion through «otros» does not move actualizado")
c, s8c = run(R2, {"otros": [{"ruta": "ventas/cuentas/entregables/propuesta-base.md", "reemplazos": [{"de": "Cuerpo.", "a": "Cuerpo nuevo."}]}]}, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and f"actualizado: {TODAY}" in (R2 / "ventas/cuentas/entregables/propuesta-base.md").read_text(encoding="utf-8"), "a change in the body does set it to today")
c, s9 = run(R2, {"otros": [{"ruta": "guia.md", "reemplazos": [{"de": "Ana Prueba", "a": "X"}]}]})
ok(c == 1 and "guia.md" in s9.get("error", ""), "«otros» never touches guia.md")
c, s10 = run(R2, {"otros": [{"ruta": "operacion/soporte/proyecto.md", "reemplazos": [{"de": "## Objetivo", "a": "## Objetivo"}]}]})
ok(s10["rechazados"] and "fuera del área" in s10["rechazados"][0]["motivo"] and s10["escritos"] == [], "«otros» outside the project's area is rejected without --fuera-del-area")

print("close.py: someone wrote since the opening; one's own does not count; without a console it is not looked at")
R3 = new_root()
old = time.time() - 7200
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R3 / "ventas/cuentas" / f_, (old, old))
os.utime(R3 / "ventas/area.md", (old, old))
p = R3 / "ventas/cuentas/proyecto.md"
p.write_text(p.read_text(encoding="utf-8") + "\n- Paso que puso otra persona.\n", encoding="utf-8")
opened = datetime.datetime.now(ZoneInfo("America/Mexico_City")).replace(microsecond=0) - datetime.timedelta(hours=1)
c, s11 = run(R3, CHANGES, "--abierto", opened.isoformat(), "--cuenta", "ana@ejemplo.test")
ok([a["ruta"] for a in s11["ajenos"]] == ["ventas/cuentas/proyecto.md"] and "-06:00" in s11["ajenos"][0]["hora"] or "-05:00" in s11["ajenos"][0]["hora"], f"says which file another person changed, with the time in the organization's zone ({s11['ajenos']})")
ok("- Paso que puso otra persona." in p.read_text(encoding="utf-8") and "- Firmar con Cliente Uno." in p.read_text(encoding="utf-8"), "writes on top of their version, not the opening's")
# 1.25.1: the output starts with «respuesta», with the board's mark built and the warnings in plain words, so the close does not skip them
_r = s11.get("respuesta") or []
ok(list(s11)[0] == "respuesta" and len(_r) >= 3 and _r[0].startswith("1. The board's mark") and "«Tablero Organización de prueba»" in _r[0] and "completo" in _r[0], "the response goes first and starts with the board's mark, with the board's name and the one from before 1.18")
_op = json.loads(_r[0].split("with ops: ", 1)[1].split(" (a new document", 1)[0])
ok(_op == [{"op": "set", "path": f"cierres/{s11['documento']}", "data": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": s11["hora"], "cuenta": "ana@ejemplo.test"}}], f"the mark carries the document, the project, its title, the time and the account ({_op})")
ok("sesión cerrada · 4 archivos" in _r[1] and "Tablero:" not in _r[1] and "none for the board" in _r[1], "the box carries no row for the board: its mark is internal (2.0.0, P55)")
ok(any("alguien más escribió ventas/cuentas/proyecto.md a las " in x and "sumé lo de hoy encima" in x for x in _r), "the other person's file comes out in plain words, with its time")
ok(s.get("respuesta") and not any("alguien más escribió" in x for x in s["respuesta"]) and s["respuesta"][-1].endswith("Nothing more: the long summary is already in the files."), "without ajenos there is no ajenos line, and the response ends with close.md's part and «Nada más»")
# with a sin_match, the mark is asked for after resolving it, and the repeating call does not ask for it again
_c, _sm = run(new_root(), {**CHANGES, "proyecto": {**CHANGES["proyecto"], "reemplazos": [{"de": "- esto no está", "a": "- x"}]}}, "--cuenta", "ana@ejemplo.test")
ok(_sm["sin_match"] and _sm["respuesta"][0].startswith("1. There is «sin_match»") and _sm["respuesta"][1].startswith("2. The board's mark"), "with sin_match, resolving it goes before the mark")
c, s12 = run(R3, {"proyecto": {"reemplazos": [{"de": "- Paso que puso otra persona.", "a": "- Paso ajeno, visto."}]}}, "--abierto", opened.isoformat())
ok(s12["ajenos"] == [] and s12["escritos"] == ["ventas/cuentas/proyecto.md"], "the second call of the same session does not take as someone else's what it wrote itself")
# a mid-session call (replacements only) is not a close: without a mark and without «sesión cerrada»
ok(s12["respuesta"][0].startswith("This call does not close the session") and not any("cierres/" in x or "sesión cerrada" in x for x in s12["respuesta"]), "replacements only: the response says the session is still open, without a mark or close box")
R4 = new_root()
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R4 / "ventas/cuentas" / f_, None)   # like the no-console copy: the date is the one of the fetch
c, s13 = run(R4, CHANGES, "--abierto", opened.isoformat(), "--sin-fechas")
ok(s13["ajenos"] == [] and len(s13["escritos"]) == 4, "with --sin-fechas (the copy) nobody's date is looked at")
# without a console, the return goes before the mark
ok(s13["respuesta"][0].startswith("1. First return the files") and s13["respuesta"][1].startswith("2. The board's mark"), "with --sin-fechas the return goes first and the mark after")
c, s14 = run(new_root(), {"sesion": SESSION}, "--abierto", "ahora: 2026-10-22")
ok(c == 2, "an --abierto that is not an ISO time is rejected with a message")

print("close.py: the date in the organization's zone, not the machine's")
R5 = new_root()
c, s15 = run(R5, {"sesion": SESSION}, env={"TZ": "UTC"})
ok(f"actualizado: {TODAY}" in (R5 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "actualizado carries the organization's date even if the machine is in UTC")
TOMORROW = (datetime.date.fromisoformat(TODAY) + datetime.timedelta(days=1)).isoformat()
YESTERDAY = (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=1)).isoformat()
R5b = new_root()
c, s15b = run(R5b, {"sesion": SESSION.replace(TODAY, TOMORROW)})
ok(c == 1 and "error" in s15b and TOMORROW in s15b["error"] and TODAY in s15b["error"] and "## " + TOMORROW not in (R5b / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "an entry dated tomorrow (the clock in UTC) is rejected saying what day it is today in the zone")
c, s15c = run(R5b, {"decisiones": [DEC.replace(TODAY, "2026-01-05")]})
ok(c == 1 and "error" in s15c and "2026-01-05" in s15c["error"], "a decision with an old date too")
c, s15d = run(R5b, {"sesion": SESSION.replace(TODAY, YESTERDAY)})
ok(c == 0 and "## " + YESTERDAY in (R5b / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"), "yesterday counts: the session may have crossed midnight")
c, s15e = run(R5b, {"decisiones": [DEC.replace(TODAY, "2026-01-05")]}, "--cualquier-fecha")
ok(c == 0 and "## 2026-01-05 · El soporte" in (R5b / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8"), "with --cualquier-fecha a date on purpose passes")

print("close.py: Windows line endings, missing files and encoding")
R6 = new_root()
ps = R6 / "ventas/cuentas/sesiones.md"
ps.write_bytes(ps.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
(R6 / "ventas/cuentas/decisiones.md").unlink()
c, s16 = run(R6, CHANGES, "--cuenta", "ana@ejemplo.test")
b = ps.read_bytes()
ok(b"\r\n" in b and b"\n" not in b.replace(b"\r\n", b"") and f"actualizado: {TODAY}".encode() in b and b"PRUEBA-CERRAR" in b, "a file with CRLF stays all CRLF, with the header up to date")
ok(c == 0 and any(f["ruta"] == "ventas/cuentas/decisiones.md" for f in s16["fallidos"]) and "ventas/cuentas/proyecto.md" in s16["escritos"], "a missing file goes to fallidos and the rest is written anyway, with the JSON")
f = R6.parent / "bom.json"; f.write_bytes(b"\xef\xbb\xbf" + json.dumps({"sesion": SESSION.replace("PRUEBA", "BOM")}).encode())
r = subprocess.run([sys.executable, str(CLOSE), str(R6), "ventas/cuentas", str(f)], capture_output=True, text=True)
ok(r.returncode == 0 and "BOM-CERRAR" in ps.read_text(encoding="utf-8"), "a cambios.json with a BOM is read")

print("close.py: who wrote and who published (1.23)")
RA = new_root()
openedA = (datetime.datetime.now(ZoneInfo("America/Mexico_City")) - datetime.timedelta(minutes=5)).isoformat()
(RA / "ventas/cuentas/taller/nota-nueva.md").write_text("---\nestado: borrador\nactualizado: 2026-10-01\naportacion: x\nbasado_en: []\n---\n# Nota\n", encoding="utf-8")
c, sa = run(RA, {"sesion": SESSION, "escribio": ["entregables/borrador-viejo.md", "/taller/nota-precios.md", "entregables/borrador-viejo.md"], "publico": ["entregables/kit-cuentas.md"]}, "--abierto", openedA)
sesA = (RA / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ok(c == 0 and "Avances: PRUEBA-CERRAR cerrada.\nEscribió: entregables/borrador-viejo.md, taller/nota-precios.md\nPublicó: entregables/kit-cuentas.md\nSesión de: Ana Prueba" in sesA, "«Escribió:» and «Publicó:» go before «Sesión de:», without repeats and with the path normalized")
ok(sa.get("sin_nombrar") == ["taller/nota-nueva.md"], f"what changed since the opening and was not named comes back in sin_nombrar ({sa.get('sin_nombrar')})")
RC = new_root()
(RC / "ventas/cuentas/taller/otra-nueva.md").write_text("---\nestado: borrador\n---\n# x\n", encoding="utf-8")
before_c = (RC / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
c, sc_ = run(RC, {"sesion": SESSION, "escribio": ["entregables/kit-cuentas.md"]}, "--comprobar", "--abierto", openedA)
ok(c == 0 and sc_.get("comprobado") and "Escribió: entregables/kit-cuentas.md\nSesión de" in sc_.get("entrada", "") and sc_.get("sin_nombrar") == ["taller/otra-nueva.md"]
   and (RC / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == before_c, "with --comprobar it returns the entry and what is left to name, and writes nothing")
c, sb = run(new_root(), {"sesion": SESSION, "publico": ["entregables/borrador-viejo.md"]})
ok(c == 1 and "is not vigente" in sb.get("error", ""), "publishing something that is not vigente is rejected before writing")
c, sc = run(new_root(), {"sesion": SESSION, "escribio": ["proyecto.md"]})
ok(c == 1 and "entregables/ or taller/" in sc.get("error", ""), "a path outside entregables/ and taller/ is rejected")
c, sd = run(new_root(), {"sesion": SESSION, "escribio": ["entregables/no-existe.md"]})
ok(c == 1 and "does not exist" in sd.get("error", ""), "a document that does not exist is rejected")
c, se = run(new_root(), {"escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "«sesion» is needed" in se.get("error", ""), "without a session entry there is nowhere to attribute")
c, sf = run(new_root(), {"sesion": SESSION.replace("Sesión de", "Escribió: x\nSesión de"), "escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "typed by hand" in sf.get("error", ""), "an entry that already brings «Escribió:» and also the list is rejected")
c, sf2 = run(new_root(), {"sesion": SESSION.replace("Sesión de", "Escribio: entregables/kit-cuentas.md\nSesión de")})
ok(c == 1 and "typed by hand" in sf2.get("error", ""), "a typed «Escribió:» is rejected even without the list, also without the accent")
c, sf3 = run(new_root(), {"sesion": SESSION.replace("Sesión de: Ana Prueba · plugin 9.9.9", "Avances: más"), "escribio": ["entregables/kit-cuentas.md"]})
ok(c == 1 and "Sesión de" in sf3.get("error", ""), "with «escribio», an entry without «Sesión de:» is rejected: there would be no one to attribute it to")
RP = new_root()
c, sp = run(RP, {"sesion": SESSION, "publico": ["entregables/borrador-viejo.md"],
                   "otros": [{"ruta": "ventas/cuentas/entregables/borrador-viejo.md", "reemplazos": [{"de": "estado: borrador", "a": "estado: vigente"}]}]})
ok(c == 0 and "Publicó: entregables/borrador-viejo.md" in (RP / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
   and "estado: vigente" in (RP / "ventas/cuentas/entregables/borrador-viejo.md").read_text(encoding="utf-8"), "publish and close in the same call: the state is checked on what «otros» leaves")
RG = new_root()
c, sg = run(RG, {"sesion": SESSION})
ok(c == 0 and "Escribió:" not in (RG / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") and "sin_nombrar" not in sg, "without documents there are no lines, and without --abierto there is no sin_nombrar")

print("close.py: the rotation of the records (1.23)")
RR = new_root()
pdec = RR / "ventas/cuentas/decisiones.md"
old_dec = pdec.read_text(encoding="utf-8")
filler = "".join(f"## 2026-09-{1 + i % 28:02d} · Decisión de relleno {i}\nDecidió: Ana Prueba\nPor qué: " + "x " * 600 + "\n\n" for i in range(90))
pdec.write_text(old_dec.replace("# Decisiones\n", "# Decisiones\n\n" + filler, 1), encoding="utf-8")
big = pdec.read_text(encoding="utf-8")
c, sr = run(RR, {"sesion": SESSION, "decisiones": [DEC]})
year = TODAY[:4]
archived = RR / f"ventas/cuentas/decisiones-2026.md"
live = pdec.read_text(encoding="utf-8")
ok(c == 0 and archived.is_file() and archived.read_text(encoding="utf-8") == big, "a decisiones.md over 100 KB is archived whole, as it is, with the year of its newest entry")
ok(live.startswith(f"---\nestado: vigente\nactualizado: {TODAY}\n---\n# ") and "Archivado: decisiones-2026.md." in live and live.count("\n## ") == 1 and f"## {TODAY} · El soporte" in live,
   "the live one keeps its header, its title, the «Archivado:» line and only today's decision")
ok(live.index("Archivado:") < live.index(f"## {TODAY}"), "the «Archivado:» line goes before the first entry, outside it")
ok([x["a"] for x in sr.get("rotados", [])] == ["ventas/cuentas/decisiones-2026.md"] and sr["rotados"][0]["motivo"] == "pasa de 100 KB" and "ventas/cuentas/decisiones-2026.md" in sr["escritos"],
   f"comes back in «rotados» and in «escritos» ({sr.get('rotados')})")
ok(not (RR / "ventas/cuentas/sesiones-2026.md").exists(), "a small record is not archived")
pdec.write_text(live + filler, encoding="utf-8")
c, sr2 = run(RR, {"sesion": SESSION.replace("PRUEBA-CERRAR la llamada", "otra"), "decisiones": [DEC.replace("menos de 24", "menos de 12")]})
live2 = pdec.read_text(encoding="utf-8")
ok((RR / "ventas/cuentas/decisiones-2026-2.md").is_file() and "Archivado: decisiones-2026.md, decisiones-2026-2.md." in live2, "the second of the same year is «-2», and «Archivado:» lists both")
RY = new_root()
pses = RY / "ventas/cuentas/sesiones.md"
pses.write_text(pses.read_text(encoding="utf-8").replace("2026-", "2025-"), encoding="utf-8")
c, sy = run(RY, {"sesion": SESSION})
ok((RY / "ventas/cuentas/sesiones-2025.md").is_file() and any(x["motivo"] == "cambió el año" for x in sy.get("rotados", [])) and f"## {TODAY}" in pses.read_text(encoding="utf-8"),
   "when the year changes, the previous year's log is archived with that year and today's entry opens the new one")
RD = new_root()
pd_ = RD / "ventas/cuentas/decisiones.md"; pd_.write_text(big, encoding="utf-8")
(RD / "ventas/cuentas/decisiones-2026.md").write_text(big, encoding="utf-8")   # a rotation that did not get to shrink the live one
c, sd_ = run(RD, {"sesion": SESSION})
ok(c == 0 and not (RD / "ventas/cuentas/decisiones-2026-2.md").exists() and sd_.get("rotados", [{}])[0].get("ya_estaba") and "Archivado: decisiones-2026.md." in pd_.read_text(encoding="utf-8"),
   "a big decisiones.md is archived in a close without a decision, and if an identical archived one exists it is not duplicated: only the live one shrinks")
ok(len(sd_["escritos"]) == len(set(sd_["escritos"])), f"«escritos» does not repeat files ({sd_['escritos']})")
RQ = new_root()
pq = RQ / "ventas/cuentas/decisiones.md"
extra_q = f"## {TODAY} · Una entrada que llegó después de la rotación a medias\nDecidió: Beto Prueba\nPor qué: x.\n\n"
pq.write_text(big.replace("# Decisiones\n\n", "# Decisiones\n\n" + extra_q, 1), encoding="utf-8")
(RQ / "ventas/cuentas/decisiones-2026.md").write_text(big, encoding="utf-8")   # the archived one that was returned
c, sq = run(RQ, {"sesion": SESSION})
vq = pq.read_text(encoding="utf-8")
ok(not (RQ / "ventas/cuentas/decisiones-2026-2.md").exists() and "Una entrada que llegó después" in vq and vq.count("\n## ") == 1,
   "a half-returned rotation, with a new entry in the live one, does not duplicate: the live one keeps only what the archived one lacks")
RS = new_root()
psm = RS / "ventas/cuentas/decisiones.md"
psm.write_text(psm.read_text(encoding="utf-8").replace("2026-", "2025-"), encoding="utf-8")
c, ss_ = run(RS, {"sesion": SESSION})
ok(not (RS / "ventas/cuentas/decisiones-2025.md").exists(), "a close without a decision does not archive a small decisiones.md by year: its decisions would still be read the next year")
RU = new_root()
pu = RU / "ventas/cuentas/decisiones.md"
pu.write_text(big.replace("# Decisiones\n\n", "# Decisiones\n\nArchivado: decisiones-2019.md.\n\n", 1), encoding="utf-8")
c, su = run(RU, {"decisiones": [DEC]})
ok("Archivado: decisiones-2019.md, decisiones-2026.md." in pu.read_text(encoding="utf-8"), "the «Archivado:» line keeps the ones it named even if they are not in the folder (without a console)")
RH = new_root()
ph = RH / "ventas/cuentas/decisiones.md"; ph.write_text(big.split("---\n", 2)[2], encoding="utf-8")   # without a header
(RH / "ventas/cuentas/decisiones-2025.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n## 2025-03-01 · Vieja\nDecidió: Ana\n", encoding="utf-8")
c, sh_ = run(RH, {"decisiones": [DEC]})
ah = (RH / "ventas/cuentas/decisiones-2026.md").read_text(encoding="utf-8")
ok(ah.startswith("---\nestado: vigente\nactualizado: 2026-") and "Archivado: decisiones-2025.md, decisiones-2026.md." in ph.read_text(encoding="utf-8"),
   "a record without a header is archived with one, and «Archivado:» also lists the archived ones made by hand")
RN = new_root()
pn = RN / "ventas/cuentas/decisiones.md"; pn.write_text(big, encoding="utf-8")
c, sn = run(RN, {"decisiones": [DEC]}, "--sin-rotar")
ok(c == 0 and not (RN / "ventas/cuentas/decisiones-2026.md").exists() and "rotados" not in sn, "with --sin-rotar nothing is archived")

print("close.py: two closes at once on the same project")
spec = importlib.util.spec_from_file_location("close_mod", CLOSE); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
R7 = new_root()
old = time.time() - 7200
for f_ in ("proyecto.md", "sesiones.md", "decisiones.md"):
    os.utime(R7 / "ventas/cuentas" / f_, (old, old))
os.utime(R7 / "ventas/area.md", (old, old))
read_original = m.read
crossing = threading.Event()
def slow_read(p):
    """Close A reads and lingers before writing; B arrives meanwhile: the lock makes it wait and then B
    writes on top of A's content, and A's content comes out to it as someone else's «during»."""
    t = read_original(p)
    # in sesiones.md, which is where both write (since 1.26.4 A writes its decisions first, which B does not touch)
    if threading.current_thread().name == "A" and pathlib.Path(p).name == "sesiones.md" and not crossing.is_set():
        crossing.set(); time.sleep(0.5)
    return t
m.read = slow_read
cambA = dict(CHANGES, sesion=SESSION.replace("PRUEBA-CERRAR la llamada", "cierre A"))
cambB = {"sesion": SESSION.replace("PRUEBA-CERRAR la llamada", "cierre B"), "proyecto": {"reemplazos": [{"de": "- Sostener la llamada semanal con cada cliente.", "a": "- Llamada quincenal con cada cliente (B)."}]}}
fa, fb = R7.parent / "a.json", R7.parent / "b.json"
fa.write_text(json.dumps(cambA, ensure_ascii=False)); fb.write_text(json.dumps(cambB, ensure_ascii=False))
outputs = {}
m.print = lambda *a, **k: outputs.__setitem__(threading.current_thread().name, json.loads(a[0]))   # each thread's output, apart
def close_(name, f, opened_):
    m.main(["close.py", str(R7), "ventas/cuentas", str(f), "--abierto", opened_])
hA = (opened - datetime.timedelta(minutes=1)).isoformat(); hB = (opened - datetime.timedelta(minutes=2)).isoformat()
ta = threading.Thread(target=close_, args=("A", fa, hA), name="A"); tb = threading.Thread(target=close_, args=("B", fb, hB), name="B")
ta.start(); crossing.wait(); time.sleep(0.05); tb.start(); ta.join(); tb.join()
ses7 = (R7 / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8"); pro7 = (R7 / "ventas/cuentas/proyecto.md").read_text(encoding="utf-8")
ok("cierre A" in ses7 and "cierre B" in ses7 and "## 2026-10-01 (propuesta enviada)" in ses7, "both entries remain, and the earlier one too")
ok("- Firmar con Cliente Uno." in pro7 and "(B)." in pro7, "the steps each close changed both remain")
ok(any(a["ruta"] == "ventas/cuentas/sesiones.md" for a in outputs["B"]["ajenos"]) and not any(a["ruta"] == "ventas/cuentas/sesiones.md" for a in outputs["A"]["ajenos"]), f"each close says what the other wrote and never its own (A: {[a['ruta'] for a in outputs['A']['ajenos']]}; B: {[a['ruta'] for a in outputs['B']['ajenos']]})")

print("--comprobar: similar decisions and untied notes (1.26.3)")
RC = new_root()
dec_c = f"## {TODAY} · Cliente Uno se sigue atendiendo desde operación, no desde ventas\nDecidió: Ana Prueba\nPor qué: soporte la lleva entera."
before_c = {q: q.read_bytes() for q in RC.rglob("*") if q.is_file()}
def ids_of(s):
    return [x["id"] for p_ in (s.get("parecidas") or []) for x in p_["parecidas"]]
c, s = run(RC, {"decisiones": [dec_c]}, "--comprobar")
ok(c == 0 and ids_of(s) == ["ventas/cuentas#2026-09-26"], f"shows the vigente decision with a similar title, with its identifier ({ids_of(s) if c == 0 else s})")
ok("ventas/cuentas#2026-09-20" not in ids_of(s), "not the one another decision already replaced (2026-09-26 replaces 2026-09-20)")
ok(all(q.read_bytes() == b for q, b in before_c.items()), "writes nothing")
c, s = run(RC, {"decisiones": [dec_c + "\nReemplaza: ventas/cuentas#2026-09-26 · Cliente Uno se sigue atendiendo desde ventas"]}, "--comprobar")
ok(c == 0 and ids_of(s) == [], f"the one its «Reemplaza:» already names does not come out ({ids_of(s)})")
c, s = run(RC, {"decisiones": [dec_c + "\nReemplaza: operacion/soporte#2026-09-26 · otra cosa"]}, "--comprobar")
ok(c == 0 and ids_of(s) == ["ventas/cuentas#2026-09-26"], f"a «Reemplaza:» to another project with the same date does not hide it ({ids_of(s)})")
c, s = run(RC, {"decisiones": [f"## {TODAY} · El soporte de Cliente Uno responde en menos de 24 horas\nDecidió: Ana Prueba\nPor qué: x."]}, "--comprobar")
ok(c == 0 and ids_of(s) == [], f"in a small record, sharing «Cliente» and «soporte» is not enough: eval 03's decision brings none ({ids_of(s)})")
# a record of 24 decisions where «plugin» is in almost all: alone it does not count, and the real reversal does come out
RG = new_root(); pg = RG / "ventas/cuentas/decisiones.md"
rows = "".join(f"## 2026-10-{i:02d} · El plugin {x} tema {i}\nDecidió: Ana Prueba\nPor qué: x.\n\n" for i, x in enumerate(["cambia"] * 22, 1))
pg.write_text("---\nestado: vigente\n---\n# Decisiones\n\n" + rows + "## 2026-10-30 · El modo local del plugin queda congelado: solo arreglos\nDecidió: Ana Prueba\nPor qué: x.\n\n"
              "## 2026-10-31 · Los informes de revisión se miden por tamaño\nDecidió: Ana Prueba\nPor qué: x.\n", encoding="utf-8")
c, s = run(RG, {"decisiones": [f"## {TODAY} · El plugin congelado admite arreglos de mantenimiento en su modo local\nDecidió: Ana Prueba\nPor qué: x."]}, "--comprobar")
ok(c == 0 and ids_of(s) == ["ventas/cuentas#2026-10-30"], f"in a big record, the word of almost every title does not count and the reversal does come out ({ids_of(s) if c == 0 else s})")
(RC / "ventas/cuentas/taller/nota-nueva.md").write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n# Nota\n", encoding="utf-8")
(RC / "ventas/cuentas/taller/nota-de-base.md").write_text("---\nestado: borrador\nactualizado: 2026-11-01\n---\n# Nota\n", encoding="utf-8")
base_ = {"sesion": SESSION, "escribio": ["taller/nota-nueva.md", "taller/nota-de-base.md"]}
c, s = run(RC, base_, "--comprobar")
ok(c == 0 and "sin_citar" not in s, "--comprobar no longer asks about loose notes: without «sin_citar» (2.0.0, P55)")
c, s = run(RC, dict(base_, proyecto={"reemplazos": "x"}), "--comprobar")
ok(c == 0 and isinstance(s, dict) and s.get("comprobado"), f"«reemplazos» that are not a list do not bring down --comprobar ({str(s)[:120]})")
# tie with the close and open afterwards: the opening no longer warns of it (both use the same rule)
c, s = run(RC, dict(base_, otros=[{"ruta": "ventas/cuentas/entregables/kit-cuentas.md", "reemplazos": [{"de": "basado_en:", "a": "basado_en:\n  - ventas/cuentas/taller/nota-de-base.md\n  - taller/nota-nueva.md"}]}]),
             "--cuenta", "ana@ejemplo.test")
OPEN_ = CLOSE.parent / "open.py"
o_ = subprocess.run([sys.executable, str(OPEN_), str(RC), "ventas/cuentas", "--cuenta", "ana@ejemplo.test"], capture_output=True, text=True).stdout
warn_ = next((l for l in o_.split("=== WARNINGS")[1].split("\n") if "Notas de taller que nada cita" in l), "")
ok(c == 0 and "nota-nueva" not in warn_ and "nota-de-base" not in warn_, f"what the close ties, the next opening does not warn of ({warn_[:160]})")

print("close.py: a decision is written as soon as it is confirmed (1.26.4)")
RD = new_root()
ab_ = datetime.datetime.now(ZoneInfo("America/Mexico_City")).replace(microsecond=0) - datetime.timedelta(minutes=5)
OPENED_ = ab_.isoformat()
DEC2 = f"## {TODAY} · El piloto de Cliente Uno se factura cada mes\nDecidió: Ana Prueba\nPor qué: lo pidió compras."
c, s = run(RD, {"decisiones": [DEC]}, "--cuenta", "ana@ejemplo.test", "--abierto", OPENED_)
ok(c == 0 and s["escritos"] == ["ventas/cuentas/decisiones.md"] and s.get("registradas") == [{"id": f"ventas/cuentas#{TODAY}", "titulo": "El soporte de Cliente Uno responde en menos de 24 horas"}],
   f"mid-session it writes only decisiones.md and returns its identifier ({s if c else (s['escritos'], s.get('registradas'))})")
ok(c == 0 and any("does not close the session" in x for x in s["respuesta"]) and not any("db_write" in x for x in s["respuesta"]) and any("registradas_hoy" in x for x in s["respuesta"]),
   "it is not a close: neither the board's mark nor the box, and it says the close does not send it again")
c, s = run(RD, {"sesion": SESSION, "decisiones": [DEC, DEC2]}, "--comprobar", "--abierto", OPENED_)
today_ = {d["id"]: d for d in s.get("registradas_hoy", [])} if c == 0 else {}
ok(c == 0 and [(d["id"], d["titulo"], d.get("esta_sesion")) for d in s.get("ya_estaban", [])] == [(f"ventas/cuentas#{TODAY}", "El soporte de Cliente Uno responde en menos de 24 horas", True)]
   and [p_["decision"] for p_ in s.get("parecidas", [])] in ([], ["El piloto de Cliente Uno se factura cada mes"]),
   f"--comprobar says which one was already there and only looks for similar ones for the missing one ({s})")
ok(today_.get(f"ventas/cuentas#{TODAY}", {}).get("esta_sesion") is True, f"«registradas_hoy» marks it as this session's ({s.get('registradas_hoy') if c == 0 else s})")
c, s = run(RD, {"sesion": SESSION, "decisiones": [DEC]}, "--comprobar", "--abierto", (ab_ - datetime.timedelta(minutes=1)).isoformat())
ok(c == 0 and [d.get("esta_sesion") for d in s.get("registradas_hoy", [])] == [None], "with another opening time (another session, or a lost conversation) it sees it, without marking it as its own")
dec_before = (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
c, s = run(RD, dict(CHANGES, decisiones=[DEC, DEC2]), "--cuenta", "ana@ejemplo.test", "--abierto", OPENED_)
dec_d = (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(c == 0 and dec_d.count("El soporte de Cliente Uno responde en menos") == 1 and dec_d.index("El piloto") < dec_d.index("El soporte de Cliente Uno responde"),
   "the close that sends it again does not duplicate it, and writes the missing one on top")
ok(c == 0 and not any(a_["ruta"] == "ventas/cuentas/decisiones.md" for a_ in s["ajenos"]), f"what the same session wrote midway does not come out to it as someone else's ({s['ajenos'] if c == 0 else s})")
ses_d, dec_p = RD / "ventas/cuentas/sesiones.md", RD / "ventas/cuentas/decisiones.md"
ok(os.stat(ses_d).st_mtime_ns >= os.stat(dec_p).st_mtime_ns, "in a close, the log is written after the decisions")
c, s = run(RD, {"decisiones": [DEC.replace("es la condición para firmar", "otra razón")]}, "--abierto", OPENED_)
ok(c == 0 and s.get("distintas") and not s.get("registradas") and (RD / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8") == dec_d
   and any("«distintas»" in x for x in s["respuesta"]), f"the same heading with another text is not written and stays as a pending item that is asked about ({s if c else s.get('distintas')})")
# rotation mid-session: only decisiones.md
RR = new_root()
sp = RR / "ventas/cuentas/sesiones.md"
sp.write_text(sp.read_text(encoding="utf-8") + "".join(f"## 2026-10-{(i % 28) + 1:02d}\nTema: relleno {i}.\nAvances: {'x' * 60}\n\n" for i in range(600)), encoding="utf-8")
c, s = run(RR, {"decisiones": [DEC]}, "--abierto", OPENED_)
ok(c == 0 and not s.get("rotados") and not any(e.startswith("ventas/cuentas/sesiones") for e in s["escritos"]), f"mid-session it does not archive sesiones.md, even if over the limit ({s.get('rotados') if c == 0 else s})")
c, s = run(RR, {"sesion": SESSION}, "--abierto", OPENED_)
ok(c == 0 and any(r["de"] == "ventas/cuentas/sesiones.md" for r in s.get("rotados", [])), "the close does archive it")
dp = RR / "ventas/cuentas/decisiones.md"
dp.write_text(dp.read_text(encoding="utf-8") + "".join(f"## 2026-10-{(i % 28) + 1:02d} · Relleno número {i}\nDecidió: Ana Prueba\nPor qué: {'x' * 60}\n\n" for i in range(600)), encoding="utf-8")
c, s = run(RR, {"decisiones": [DEC2]}, "--abierto", OPENED_)
ok(c == 0 and any(r["de"] == "ventas/cuentas/decisiones.md" for r in s.get("rotados", [])) and s.get("registradas"), "mid-session it archives decisiones.md if over the limit and writes in the new one")
c, s = run(RR, {"sesion": SESSION, "decisiones": [DEC2]}, "--comprobar", "--abierto", OPENED_)
ok(c == 0 and s.get("ya_estaban") and any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), "after archiving, the close still sees it as already written")

print("close.py: what the review of 1.26.4 found")
# two calls at once with the same heading: the check goes under the lock
RX = new_root()
spec2 = importlib.util.spec_from_file_location("close_mod2", CLOSE); m2 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(m2)
orig_already = m2.already_recorded
first = threading.Event()
def slow_already(*a, **k):
    r = orig_already(*a, **k)
    if threading.current_thread().name in ("X", "Y") and not first.is_set():
        first.set(); time.sleep(0.6)   # both read the record before either writes
    return r
m2.already_recorded = slow_already
outputs2 = {}
m2.print = lambda *a, **k: outputs2.__setitem__(threading.current_thread().name, json.loads(a[0]))
DX = f"## {TODAY} · Tope de gasto del piloto\nDecidió: Ana Prueba\nPor qué: X."
DY = f"## {TODAY} · Tope de gasto del piloto\nDecidió: Beto Prueba\nPor qué: Y."
fx, fy = RX.parent / "x.json", RX.parent / "y.json"
fx.write_text(json.dumps({"decisiones": [DX]}, ensure_ascii=False)); fy.write_text(json.dumps({"decisiones": [DY]}, ensure_ascii=False))
tx = threading.Thread(target=lambda: m2.main(["close.py", str(RX), "ventas/cuentas", str(fx), "--abierto", OPENED_]), name="X")
ty = threading.Thread(target=lambda: m2.main(["close.py", str(RX), "ventas/cuentas", str(fy), "--abierto", (ab_ - datetime.timedelta(minutes=3)).isoformat()]), name="Y")
tx.start(); ty.start(); tx.join(); ty.join()
dx = (RX / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8")
ok(dx.count("Tope de gasto del piloto") == 1 and len(outputs2["X"].get("registradas", []) + outputs2["Y"].get("registradas", [])) == 1
   and (outputs2["X"].get("distintas") or outputs2["Y"].get("distintas")), f"two calls at once do not write the same heading twice, and the second gives it as «distintas» ({dx.count('Tope de gasto del piloto')})")
# a session open for several days: its own is seen even if from three days ago, and re-dated it is not duplicated
RM = new_root()
old_ = (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=3)).isoformat()
DM = f"## {old_} · El anexo va firmado por dirección\nDecidió: Ana Prueba\nPor qué: lo pide el cliente."
c, s = run(RM, {"decisiones": [DM]}, "--abierto", OPENED_, "--cualquier-fecha")
c, s = run(RM, {"sesion": SESSION, "decisiones": [DM.replace(old_, TODAY)]}, "--comprobar", "--abierto", OPENED_)
ok(c == 0 and any(d.get("esta_sesion") and old_ in d["id"] for d in s.get("registradas_hoy", [])), f"«registradas_hoy» brings this session's even if from three days ago ({s.get('registradas_hoy') if c == 0 else s})")
ok(c == 0 and s.get("ya_estaban") and s["ya_estaban"][0].get("misma_sesion"), "the same decision re-dated to today is recognized as already written by this session")
c, s = run(RM, {"sesion": SESSION, "decisiones": [DM]}, "--comprobar", "--abierto", OPENED_)
ok(c == 0 and s.get("ya_estaban"), f"sent again with its original date it does not bring down the close for the date ({s if c else s.get('ya_estaban')})")
# esta_sesion does not cross between projects, and without --abierto nothing is marked
RP = new_root()
shutil.copytree(RP / "ventas/cuentas", RP / "ventas/otro")
c, s = run(RP, {"decisiones": [DEC]}, "--abierto", OPENED_, project="ventas/otro")
(RP / "ventas/cuentas/decisiones.md").write_text((RP / "ventas/cuentas/decisiones.md").read_text(encoding="utf-8").replace("# Decisiones\n", "# Decisiones\n\n" + DEC2 + "\n", 1), encoding="utf-8")
c, s = run(RP, {"sesion": SESSION}, "--comprobar", "--abierto", OPENED_)
ok(c == 0 and not any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), f"what was written in another project is not marked as this session's ({s.get('registradas_hoy') if c == 0 else s})")
c, s = run(RP, {"decisiones": [f"## {TODAY} · Sin hora de apertura\nDecidió: Ana Prueba\nPor qué: x."]}, "--sin-fechas")
c, s = run(RP, {"sesion": SESSION}, "--comprobar", "--sin-fechas")
ok(c == 0 and not any(d.get("esta_sesion") for d in s.get("registradas_hoy", [])), "without --abierto nothing is marked as this session's")
# without a console, the mid-session call says to return before taking anything as recorded
c, s = run(new_root(), {"decisiones": [DEC]}, "--sin-fechas", "--abierto", OPENED_)
ok(c == 0 and "devolver" in s["respuesta"][0] and s.get("registradas"), f"without a console, devolver goes first ({s['respuesta'][:1] if c == 0 else s})")
# mid-session, --comprobar does not bring the close's part
c, s = run(new_root(), {"decisiones": [DEC2]}, "--comprobar", "--abierto", OPENED_)
ok(c == 0 and "registradas_hoy" not in s and "sin_citar" not in s and "sin_nombrar" not in s, f"--comprobar without «sesion» does not bring the close's part ({sorted(s) if c == 0 else s})")
# the batch: two equal headings, or a «## » in the body, are rejected
c, s = run(new_root(), {"decisiones": [DEC, DEC + "\nDescartado: otra cosa."]})
ok(c == 1 and "same heading" in s.get("error", ""), "two decisions of the batch with the same heading are rejected")
c, s = run(new_root(), {"decisiones": [DEC + "\n## Otra cosa"]})
ok(c == 1 and "in its body" in s.get("error", ""), "a decision with another «## » line in the body is rejected")
# a close with a decision in «distintas» leaves it as pending, before the mark
RQ = new_root()
c, s = run(RQ, {"decisiones": [DEC]}, "--abierto", OPENED_)
c, s = run(RQ, dict(CHANGES, decisiones=[DEC.replace("es la condición para firmar", "otra razón")]), "--cuenta", "ana@ejemplo.test", "--abierto", OPENED_)
i_d = next((i for i, x in enumerate(s["respuesta"]) if "«distintas»" in x), 99); i_m = next((i for i, x in enumerate(s["respuesta"]) if "db_write" in x), -1)
ok(c == 0 and i_d < i_m, f"in the close, «distintas» is a pending item that goes before the board's mark ({i_d}, {i_m})")

print("close.py: whom to tell mid-session (1.26.5)")
RA = new_root()
c, s = run(RA, {"decisiones": [DEC + "\nAfecta a: operacion/soporte (abre las incidencias)"]}, "--abierto", OPENED_)
ok(c == 0 and s.get("registradas") and s["registradas"][0].get("afecta", "").startswith("operacion/soporte") and any("whom to tell" in x for x in s["respuesta"]),
   f"the recorded decision carries its «Afecta a» and the response asks for the notice ({s.get('registradas') if c == 0 else s})")
c, s = run(new_root(), {"decisiones": [DEC2]}, "--abierto", OPENED_)
ok(c == 0 and not any("whom to tell" in x for x in s["respuesta"]), "without «Afecta a», it asks for no notice")

print("close.py: the maintenance's trail (1.26.8)")
# a close.py that calls itself 9.9.9: the test root asks for this structure's minimum version
_tmp = pathlib.Path(tempfile.mkdtemp())
CLOSE_NEW = _tmp / "close.py"
CLOSE_NEW.write_text(CLOSE.read_text(encoding="utf-8").replace('ESTE_PLUGIN = "', 'ESTE_PLUGIN = "9.9.9"  # ', 1), encoding="utf-8")
import shutil as _sh   # P58: the copied script carries context_core beside it, as prepare.py leaves it
_sh.copytree(CLOSE.parents[2] / "lib" / "context_core", _tmp / "context_core")
import re as _re
_vm = _re.search(r'STRUCTURE_MINIMUM = "([\d.]+)"', (CLOSE.parents[2] / "lib" / "context_core" / "minimum.py").read_text(encoding="utf-8")).group(1)


def trail_root(minimum=None):
    r = new_root()
    g = r / "guia.md"
    g.write_text(g.read_text(encoding="utf-8").rstrip("\n") + f"\n\n## Versión mínima del plugin\n\n{minimum or _vm}. Con un plugin anterior, esta carpeta se lee y no se escribe.\n", encoding="utf-8")
    return r


def run_n(root, changes, *extra, project="ventas/cuentas"):
    f = root.parent / f"cambios-{time.time_ns()}.json"; f.write_text(json.dumps(changes, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, str(CLOSE_NEW), str(root), project, str(f), *extra], capture_output=True, text=True)
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        return r.returncode, r.stdout + r.stderr


FIXES = {"mantenimiento": {"nombre": "Ana Prueba", "arreglos": [{"ruta": "taller/nota-anterior.md", "que": "cabecera"},
                                      {"ruta": "entregables/kit.md", "que": "renombrado", "de": "entregables/kit-cuentas.md"}]}}
RM = trail_root()
ses0 = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
m_before = os.stat(RM / "ventas/cuentas/sesiones.md").st_mtime
c, s = run_n(RM, FIXES, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == [] and "entrada" not in s and (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == ses0,
   f"--comprobar does not write, does not repeat the entry and sees no work without a session in old files ({s})")
c, s = run_n(RM, FIXES, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "do not exist: entregables/kit.md" in str(s.get("error")), f"without the file where it ends up, it does not write ({s.get('error')})")
(RM / "ventas/cuentas/entregables/kit-cuentas.md").rename(RM / "ventas/cuentas/entregables/kit.md")
(RM / "ventas/cuentas/taller/nota-anterior.md").write_text("---\nestado: borrador\n---\n# x\n", encoding="utf-8")   # the header: date of now
c, s = run_n(RM, FIXES, "--cuenta", "ana@ejemplo.test")
ses = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
ent = ses[ses.index(f"## {TODAY} (mantenimiento)"):].split("\n## ", 1)[0] if f"## {TODAY} (mantenimiento)" in ses else ""
ok(c == 0 and s["escritos"] == ["ventas/cuentas/sesiones.md"] and "Arregló: taller/nota-anterior.md (cabecera), entregables/kit.md (antes entregables/kit-cuentas.md)" in ent
   and "Sesión de: mantenimiento de Ana Prueba · plugin 9.9.9" in ent, f"writes the entry with what it fixed and who ({s if c else ent})")
d_ = _re.search(r"^Último cierre: (\S+)$", ent, _re.M)
ok(bool(d_) and abs(datetime.datetime.fromisoformat(d_.group(1)).timestamp() - m_before) < 2, f"«Último cierre» is sesiones.md's time before the entry ({d_ and d_.group(1)})")
w_ = _re.search(r"^Escrita: (\S+)$", ent, _re.M)
ok(bool(w_) and abs(datetime.datetime.fromisoformat(w_.group(1)).timestamp() - time.time()) < 30, "and «Escrita», the entry's time")
ok(ses.index(f"## {TODAY} (mantenimiento)") < ses.index("## 2026-10-01"), "goes on top, like every entry")
ok(not any("db_write" in x or "sesión cerrada" in x for x in s.get("respuesta") or []), "the response asks for neither the board's mark nor the close box")
c, s = run_n(RM, FIXES, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "did not go through --comprobar first" in str(s.get("error")), "repeating the write without checking again is rejected")
time.sleep(1.1)
A2 = {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-precios.md", "que": "cabecera"}, {"ruta": "taller/nota-anterior.md", "que": "renombrado", "de": "taller/nota-anterior.md"}]}}
c, s = run_n(RM, A2, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == [], f"what an earlier maintenance fixed is not someone else's work ({s})")
c, s = run_n(RM, {"mantenimiento": {"arreglos": [A2["mantenimiento"]["arreglos"][0]]}}, "--cuenta", "ana@ejemplo.test")
ses = (RM / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
d2 = _re.findall(r"^Último cierre: (\S+)$", ses, _re.M)
ok(c == 0 and len(d2) == 2 and d2[0] == d2[1], f"a second fix inherits the first's «Último cierre» ({d2})")
# a board task on top: the last close is still the earlier one
sm_ = RM / "ventas/cuentas/sesiones.md"
sm_.write_text(sm_.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {TODAY} (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
c, s = run_n(RM, {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-precios.md", "que": "cabecera"}]}}, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("ultimo_cierre") == d2[0], f"with a task on top, the last close is still the real one ({s.get('ultimo_cierre')})")
# a task on top of a session: the last real close is the day after that session, and Carla's work in between counts
RT2 = trail_root()
pt2 = RT2 / "ventas/cuentas"
(pt2 / "taller/nota-anterior.md").write_text("Carla, sin sesión.\n", encoding="utf-8")
st2 = pt2 / "sesiones.md"
st2.write_text(st2.read_text(encoding="utf-8").replace("# Sesiones\n", f"# Sesiones\n\n## {TODAY} (tarea)\nTema: lo marcado como hecho en el tablero.\n", 1), encoding="utf-8")
c, s = run_n(RT2, FIXES, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("con_trabajo_sin_sesion") == ["taller/nota-anterior.md"] and s.get("ultimo_cierre", "").startswith("2026-10-02T00:00:00"),
   f"a task on top does not cover Carla's work before it ({s})")

R2 = trail_root()
(R2 / "ventas/cuentas/sesiones.md").write_text("# Sesiones\n\n## 2025-03-01\nTema: viejo.\nSesión de: Ana Prueba · plugin 1.20.0\n", encoding="utf-8")
A3 = {"mantenimiento": {"arreglos": [{"ruta": "taller/nota-anterior.md", "que": "cabecera"}]}}
run_n(R2, A3, "--cuenta", "ana@ejemplo.test", "--comprobar")
c, s = run_n(R2, A3, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and not s.get("rotados") and not list((R2 / "ventas/cuentas").glob("sesiones-20*.md")), f"does not rotate the log even if its last entry is from another year ({s.get('rotados') if c == 0 else s})")
c, s = run_n(R2, {"sesion": SESSION}, "--cuenta", "ana@ejemplo.test")
ok(c == 0 and list((R2 / "ventas/cuentas").glob("sesiones-2025.md")), "and the next close does rotate by the last session's year, even if there is a fix from this year on top")
c, s = run_n(trail_root(), {"mantenimiento": {"arreglos": [{"ruta": "entregables/b.md", "que": "movido", "de": "b.md"}]}}, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 0 and s.get("no_existen") == ["b.md"], f"«de» can be loose in the project, as in the annex's example ({s})")

for what, changes, extra, rx in (
        ("without --cuenta", FIXES, (), "--cuenta"),
        ("with an account that does not write in the project", FIXES, ("--cuenta", "beto@ejemplo.test"), "is neither responsible"),
        ("with an account that does not exist", FIXES, ("--cuenta", "nadie@ejemplo.test"), "is neither responsible"),
        ("together with a session's entry", dict(FIXES, sesion=SESSION), ("--cuenta", "ana@ejemplo.test"), "goes alone"),
        ("without a console", FIXES, ("--cuenta", "ana@ejemplo.test", "--sin-fechas"), "console"),
        ("with a misspelled key", {"mantenimento": FIXES["mantenimiento"]}, ("--cuenta", "ana@ejemplo.test"), "do not know"),
        ("with a file from fuentes/", {"mantenimiento": {"arreglos": [{"ruta": "fuentes/x.md", "que": "cabecera"}]}}, ("--cuenta", "ana@ejemplo.test"), "entregables/ or taller/"),
        ("with a file from restringido/", {"mantenimiento": {"arreglos": [{"ruta": "entregables/restringido/x.md", "que": "cabecera"}]}}, ("--cuenta", "ana@ejemplo.test"), "restringido"),
        ("moved without «de»", {"mantenimiento": {"arreglos": [{"ruta": "taller/x.md", "que": "movido"}]}}, ("--cuenta", "ana@ejemplo.test"), "«de»"),
        ("empty", {"mantenimiento": {}}, ("--cuenta", "ana@ejemplo.test"), "arreglos")):
    Rx = trail_root(); before_ = (Rx / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8")
    c, s = run_n(Rx, changes, *extra)
    ok(c == 1 and rx in str(s.get("error") if isinstance(s, dict) else s) and (Rx / "ventas/cuentas/sesiones.md").read_text(encoding="utf-8") == before_,
       f"rejected {what}, without writing anything ({s.get('error') if isinstance(s, dict) else s})")
for sec in ("Estatus", "Estado actual"):
    Rt = trail_root()
    _pt = Rt / "ventas/cuentas/proyecto.md"
    _pt.write_text(_pt.read_text(encoding="utf-8").replace("# Cuentas\n", f"# Cuentas\n\n## {sec}\nProyecto terminado el 2026-10-30. Firmado.\n", 1), encoding="utf-8")
    c, s = run_n(Rt, FIXES, "--cuenta", "ana@ejemplo.test", "--comprobar")
    ok(c == 1 and "finished" in str(s.get("error")), f"rejected in a finished project, also with «{sec}» ({s})")
Rv = trail_root("1.26.0")
c, s = run_n(Rv, FIXES, "--cuenta", "ana@ejemplo.test", "--comprobar")
ok(c == 1 and _vm in str(s.get("error")) and "session" in str(s.get("error")), f"rejected if the root asks for a minimum older than the trail's ({s})")
c, s = run_n(trail_root(), {"sesion": SESSION.replace(f"## {TODAY}", f"## {TODAY} (mantenimiento)")}, "--cuenta", "ana@ejemplo.test")
ok(c == 1 and "label" in str(s.get("error")), "a «sesion» with the maintenance's label by hand is rejected")

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
