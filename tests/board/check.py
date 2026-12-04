#!/usr/bin/env python3
"""Checks what build_view.py generates on the invented root of raiz/.
Usage: check.py <output> <output-with-old-mode> <output-of-a-board-that-was-public>. Exits with 1 if something fails.
Since 1.18 there is a single mode: everything the account reads. The tasks set up before pass --modo publico or
completo, and the same must come out."""
import json, subprocess, glob, os, sys

def load(d):
    D = {}
    for f in glob.glob(os.path.join(d, "*", "*.json")):
        D.setdefault(os.path.basename(os.path.dirname(f)), {})[os.path.basename(f)[:-5]] = json.load(open(f, encoding="utf-8"))
    return D

full, old, migrated = load(sys.argv[1]), load(sys.argv[2]), load(sys.argv[3])
text = lambda D: json.dumps(D, ensure_ascii=False)
failures = []
def ok(cond, what):
    print(("  bien  " if cond else "  FALLA ") + what)
    if not cond: failures.append(what)

print("A single mode: everything the account reads")
ok("SECRETO-PRECIOS" in text(full) and "SECRETO-NOMINA" in text(full) and "SECRETO-MARGENES" in text(full), "what is declared restricted and the account reads comes out")
ok("SECRETO-OCULTO" in text(full), "a project that is not in its area's index comes out")
ok("SECRETO-RESTRINGIDO" not in text(full), "it never reads the restringido/ folders")
ok("SECRETO-PANORAMA" in text(full), "the Panorama of a restricted area the account reads")
ok(full["areas"]["ventas"].get("colaboran") == ["carla@ejemplo.test"], "a collaborator in an area: with their account")
ok(full["proyectos"]["operacion--soporte"].get("colaboran") == ["Dani Prueba"] and "dani@" not in text(full) and "quien" not in full["proyectos"]["operacion--soporte"], "a collaborator in a project: their name, without their account, and without the raw section")
ok("AVANCE-CUENTAS" in text(full) and "SECRETO-CUERPO" in text(full), "the whole log")
ok(full["meta"]["estado"]["modo"] == "completo", "meta/estado says «completo»")
ok("raiz" not in full["meta"]["estado"], "the folder's path is not kept (on Drive it carries the e-mail)")
without_time = lambda D: {c: {k: ({kk: vv for kk, vv in v.items() if kk != "sincronizado"} if c == "meta" and k == "estado" else v) for k, v in D[c].items()} for c in D}
ok(without_time(old) == without_time(full), "a task from before 1.18 that passes --modo publico generates exactly the same")
ok("paso_a_completo" not in full["meta"]["estado"] and migrated["meta"]["estado"].get("paso_a_completo") == full["meta"]["estado"]["snapshot"], "a board that was public carries the date it started showing everything; a new one does not")

print("What Claude left outside the projects")
fc = full["meta"]["estado"].get("fuera", [])
ok(len(fc) == 1 and fc[0]["de_claude"] and fc[0]["archivos"] == 2, "the files of «Claude outputs» are counted")
ok(any("NOMBRE-SUELTO" in n["nombre"] for n in fc[0].get("nombres", [])), "with their names")
ok("Claude outputs" not in full["areas"], "«Claude outputs» does not come out as an area")

print("Deadlines")
steps = {s["texto"][:30]: s for s in full["proyectos"]["ventas--cuentas"]["pasos"]}
def step(start): return next(v for k, v in steps.items() if k.startswith(start))
ok(step("Llamar a Cliente Uno")["fecha"] == "2026-10-06", "«antes del» is a deadline")
ok(step("Confirmar las decisiones")["fecha"] is None, "«registradas el … y el …» is not a deadline")
ok(step("Tras la publicación")["fecha"] is None, "«tras la publicación del …:» is not a deadline")
rev = step("Revisión trimestral")
ok(rev["fecha"] is None and rev.get("revisar") == "2026-10-01", "a periodic review carries a review date, not a due date")
ok(step("Sostener")["naturaleza"] == "rutina", "«Sostener…» is a routine")
ok(step("Decidir")["naturaleza"] == "decision", "«Decidir…» is a decision")
ok(step("Esperar")["naturaleza"] == "espera", "«Esperar…» is a wait")

print("Reading the folder")
ok(len(full["areas"]) == 6 and "operacion" in full["areas"], "an area whose description says «Área» is not lost")
ok(full["proyectos"]["archivo--historia"]["cerrado"] and full["areas"]["archivo"]["legible"], "an area with all its projects closed is read whole (the page treats it as archived)")
ok(full["meta"]["estado"].get("tarea_manual") is False, "without --tarea there is no task, neither with a button nor daily")
ok(full["areas"]["futura"]["legible"] is False and full["areas"]["futura"]["motivo"] == "sin-carpeta", "an area of the map without a folder is marked «sin carpeta», not restricted")
ok(full["areas"]["personas"]["legible"], "an area declared «Restringida» that the account reads is read")
ok(full["areas"]["legal"]["legible"] is False and full["areas"]["legal"]["motivo"] == "restringido", "an area declared «Restringida» that is not on the computer comes out restricted, not «sin carpeta» (Drive does not download what the account cannot open)")
ok(full["areas"]["futura"]["restringido"] is False, "«restringida» only counts at the start of «Quién la lee»: «Todo el equipo, nada restringido» is not")
bon, sue, sec = (full["proyectos"].get(x, {}) for x in ("personas--bonos", "personas--sueldos", "ventas--secreto"))
ok(bon.get("motivo") == "sin-carpeta", "a project without a folder inside a restricted area the account reads comes out «sin carpeta», not restricted")
ok(sue.get("motivo") == "restringido" and sue.get("descripcion") == "sueldos individuales, solo Beto y Ana", "a project declared restricted inside a restricted area the account reads comes out restricted, with its line")
ok(sec.get("motivo") == "restringido" and sec.get("descripcion") == "un acuerdo con un socio", "«**restringido**:» in the index also declares it, and the word does not stay in the line")
ron = full["proyectos"].get("ventas--ronda", {})
ok(ron.get("legible") is False and ron.get("motivo") == "restringido" and ron.get("descripcion") == "dueño Beto Prueba. Ronda de inversión, solo dirección", "a project declared restricted that is not on the computer comes out restricted, with its public index line and without the word")
sop = full["proyectos"]["operacion--soporte"]
ok(sop["ultima_sesion"] == "2026-08-15", "a «(tarea)» entry of the log does not count as a session")
ok(any(s_.get("fecha") == "2026-08-20" for s_ in sop["pasos"]), "an overdue deadline is not hidden because the task moved «actualizado»")
ok(any(s_.get("fecha") == "2026-06-30" for s_ in sop["pasos"]), "a deadline more than 30 days before the last session is still a deadline: it is overdue, not context")

print("Deliverables and decisions")
ents = {e["nombre"]: e for e in full["proyectos"]["ventas--cuentas"]["entregables"]}
ok(ents["kit-cuentas"]["titulo"] == "Kit para preparar una cuenta", "the title comes from the body")
ok(ents["kit-cuentas"]["descripcion"].startswith("guía para preparar"), "the description comes from the area's index even if the name has hyphens")
ok(ents["kit-cuentas"].get("basado_en", [])[:1] == ["ventas/cuentas/entregables/propuesta-base.md"], "basado_en is read as a list")
ok(ents["propuesta-base"].get("basado_en") == [], "basado_en empty inline («[]»)")
decs = full["proyectos"]["ventas--cuentas"]["decisiones"]
ok(sorted(d["titulo"][:20] for d in decs if d.get("por_confirmar")) == ["Decisión recuperada ", "La propuesta de Clie"], "it is marked pending confirmation only with the marker in «Decidió», not for mentioning it in the why")
ok(next(d for d in decs if d["titulo"].startswith("Decisión recuperada"))["id"] == "" and all(d["id"] for d in decs if d["fecha"]), "an entry without a date has no identifier and does not shift the others")
ok(full["proyectos"]["operacion--soporte"]["estado_cabecera"] == "borrador", "proyecto.md's estado reaches the page")
ok((full["proyectos"]["operacion--soporte"].get("en_corto") or "").startswith("2026-10-05 · **Terminamos"), "proyecto.md's «En corto» reaches the page, with its date")
ok(not full["proyectos"]["ventas--cuentas"].get("en_corto"), "a project without «En corto» does not invent it")

print("Identifiers; without premises or challenges (2.0.0, P59)")
ok("premisas" not in full["meta"]["estado"] and "cuestionamientos" not in full["meta"]["estado"], "meta/estado no longer carries premises or challenges")
id_of = lambda t: next(d["id"] for d in decs if d["titulo"].startswith(t))
ok(id_of("La propuesta de Cliente Uno") == "2026-09-21" and id_of("El anexo de Cliente Uno") == "2026-09-21-2", "two decisions on the same day: the oldest without a suffix and the next with -2")
ok(all("huella" in d for D in (full,) for c in ("areas", "proyectos") for d in D[c].values()) and not any(x["doc_id"] == "enfoque-candidatos" for x in json.load(open(os.path.join(sys.argv[2], "indice.json"), encoding="utf-8"))) and full["meta"]["enfoque-candidatos"].get("huella"), "each document carries its fingerprint; the focus candidates carry theirs and do not go to the base")
ok("cuestionamientos_abiertos" not in full["proyectos"]["ventas--cuentas"], "the project no longer carries the count of open challenges, which the page does not read (1.22.5)")
ok(full["proyectos"]["operacion--soporte"]["decisiones_total"] == 0, "a challenge does not count as a decision")
pan = full["areas"]["ventas"].get("panorama") or {}
ok(pan.get("fecha") == "2026-10-03" and pan.get("texto", "").startswith("Ventas tiene"), "the area's panorama is read with its date")
ok(full["areas"]["operacion"].get("panorama") is None, "an area without a panorama does not invent one")

ok(not ({"sesiones_fechas", "sesiones_registro", "consumen"} & set(full["proyectos"]["ventas--cuentas"])), "without the sessions' dates, the register's total or «Consumen esto», which the page does not read (1.22.5)")

print("Work without a session")
ss = full["proyectos"]["ventas--cuentas"].get("sin_sesion")
ok(bool(ss) and ss.get("donde") == {"entregables": 1}, "a deliverable touched after the last session is warned of, and only that one")
ok(not full["proyectos"]["operacion--soporte"].get("sin_sesion"), "a project without changes since its last session is not warned of")
ok(bool(ss) and [x["archivo"] for x in ss.get("lista", [])] == ["entregables/kit-cuentas.md"] and all(ss["lista"][0].get(k) for k in ("fecha", "hora")), "it says which file changed and when, with date and time")
ok(all(not x["archivo"].startswith("fuentes/") or x["archivo"] == "fuentes/…" for x in ss.get("lista", [])), "from fuentes/ the file's name never comes out; from the workshop it does, it is a public inventory")
ok(full["proyectos"]["ventas--cuentas"]["sesiones"][0].get("quien") == "Ana López", "who closed each session travels without the plugin's version")

print("Qué hay: the workshop's inventory, pieces and trajectory")
qh = full["proyectos"]["ventas--cuentas"].get("que_hay") or {}
ok(qh.get("taller") == {"borrador": 2, "vigente": 0, "reemplazado": 1, "otros": 1} and qh.get("decisiones") == 4, "the summary counts the workshop's pieces by status and the decisions")
ok("cadenas" not in qh and (qh.get("ultimo_giro") or {}).get("fecha") == "2026-09-26", "it gives the last turn of the replacement chains")
ok(full["proyectos"]["ventas--cuentas"].get("que_hay_aparte") is True, "the pieces and the trajectory go to the detail")
detq = json.load(open(os.path.join(sys.argv[1], "detalle", "ventas--cuentas.json"), encoding="utf-8")).get("que_hay") or {}
pieces = {x["archivo"]: x for x in detq.get("piezas", [])}
ok(pieces.get("nota-precios.md", {}).get("tipo") == "taller" and pieces["nota-precios.md"].get("afirma", "").startswith("El precio de la fase 2") and "citada" not in pieces["nota-precios.md"], "from the workshop the header travels: estado and afirma")
ok(pieces.get("nota-precios.md", {}).get("pasos") == ["Decidir el precio de la fase 2 de Cliente Uno."] and "dias" not in pieces["nota-precios.md"], "the piece knows which step names it; the days in draft are computed by the page, they do not travel")
ok(pieces.get("kit-cuentas.md", {}).get("decisiones_despues") == 4 and "ultima_decision_despues" not in pieces["kit-cuentas.md"], "it counts the decisions after the piece's last update")
ok(pieces.get("boceto.xlsx", {}).get("formato") == "xlsx" and "afirma" not in pieces["boceto.xlsx"], "what is not .md comes in with its name and its date, without a header")
ok(pieces.get("borradores/nota-sub.md", {}).get("estado") == "borrador" and qh["taller"]["borrador"] == 2, "a piece in a subfolder of the workshop comes in with its path «sub/nota.md»")
ok(qh.get("entregables_en_subcarpetas") == 1, "the files in subfolders of entregables are counted even if they are not listed")
trajectory = detq.get("trayectoria", [])
ok([c["de"] for c in trajectory] == ["decisiones", "taller"] and [n["fecha"] for n in trajectory[0]["pasos"]] == ["2026-09-20", "2026-09-26"] and [n["titulo"] for n in trajectory[1]["pasos"]] == ["Primer cálculo del precio", "Precio de la fase 2"], "the trajectory comes from «Reemplaza:» and from reemplazado_por, from old to new")
# 1.22.3: who cites whom, the recent sessions and what the organization is
cu = json.load(open(os.path.join(sys.argv[1], "proyectos", "ventas--cuentas.json"), encoding="utf-8"))
ok(cu.get("citado_por") == 1 and {e["archivo"]: e.get("citado_por") for e in cu["entregables"]}.get("propuesta-base.md") == 1, "a deliverable cited from another project knows it, and so does its project")
so = json.load(open(os.path.join(sys.argv[1], "proyectos", "operacion--soporte.json"), encoding="utf-8"))
ok("citado_por" not in so, "a project nobody cites does not carry the count")
ok(all(set(x) <= {"fecha", "titulo", "quien", "trabajamos"} and len(x.get("trabajamos", "")) <= 220 for x in cu.get("sesiones_recientes", [])), "the recent sessions travel light: date, title, who and topic")
ok(not ({(x.get("fecha"), x.get("titulo")) for x in cu.get("sesiones_recientes", [])} & {(x.get("fecha"), x.get("titulo")) for x in cu.get("sesiones", [])}), "the recent ones do not repeat the session that already travels in «sesiones» (1.22.4)")
me = json.load(open(os.path.join(sys.argv[1], "meta", "estado.json"), encoding="utf-8"))
ok(me.get("que_es", "").startswith("Raíz inventada para probar el tablero"), "what the organization is comes from the guide's first paragraph")
leak = subprocess.run(["grep", "-rl", "TALLER-PRIVADO", sys.argv[1]], capture_output=True, text=True).stdout
ok(not leak, "the workshop's body comes out in no document")

print("\n" + ("All good." if not failures else f"{len(failures)} failure(s)."))
sys.exit(1 if failures else 0)
