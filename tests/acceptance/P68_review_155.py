#!/usr/bin/env python3
"""P68 · Fix 11 of F13's review: what the review of fixes 4 to 9 (#155) left (arreglos aprobados por Juanjo
Jiménez-Alfaro el 3 de diciembre de 2026, en taller/encargo-arreglos-revision-F13.md).

- Reopening from another account. A reopening («En marcha» over `ventas/_ARCHIVO/campana`) brings the project back into
  view whatever the account, because it only brings something into view; its line says it is back in view, never that
  it «queda a la vista» for the maintenance to propose, nor that it went out of view. Tried with two accounts: Ana, who
  answers for the area and not for the project, and Rosa, who answers for the project.
- The writer and a stray folder. With a stray `ventas/campana/` beside `ventas/_ARCHIVO/campana/`, the close refuses and
  writes nothing, naming both paths and whose it is to resolve.
- The pause's date. The review date is the one after «revis…» or «hasta» when there is one, else the latest date in the
  sentence: «En pausa desde el <hace 60 días>; se revisa el 2099-01-01» stays silent.
- The archived area's old wording. A `guia.md` row in the old form («Archivada: …») or an area archived only through its
  `area.md` Estatus: the maintenance proposes rewriting the row as «Archivada el AAAA-MM-DD. …», with the yes of whoever
  answers for the common context.

Por close.py, open.py y maintenance.py (plugins/decisionbits-local/skills/session/), como subprocesos con «python3 -I», sobre
raíces pequeñas escritas aquí, con las piezas de P68_close_moves.py. Cómo se lee cada caso está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_review_155.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flow  # noqa: E402
from P68_close_moves import (CERRAR, ABRIR, MANTENIMIENTO, ANA, ROSA, CABECERA, VENTAS, COMPRAS,  # noqa: E402
                              hoy, guia, area_md, paquete, raiz_nueva, foto, distinto, corre, cerrar, sesion, bloque,
                              corto, ultimo_json)


# ---------- reabrir desde otra cuenta ----------
def archivado_de_rosa():
    g = guia().replace("| ventas | Las ventas | Ana Pérez | — |", "| ventas | Las ventas | Ana Pérez | Rosa Díaz |")
    a = {"guia.md": g, "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/_ARCHIVO/campana", "Campaña", responsable="Rosa Díaz",
                     estatus="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    return a


def reabre(p, cuenta, quien):
    raiz = raiz_nueva(archivado_de_rosa(), CERRAR)
    if "Rosa Díaz |" not in (raiz / "guia.md").read_text(encoding="utf-8"):
        raise flow.Montaje("la fila de ventas no lleva a Rosa Díaz en Colabora")
    h = hoy()
    rc, out, j = cerrar(raiz, "ventas/campana", {"sesion": sesion(h, "la reapertura", quien),
                                                 "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, cuenta)
    if rc != 0:
        p.append(f"la reapertura de {quien} salió con {rc}: {corto(out)}")
        return
    if not (raiz / "ventas/campana/proyecto.md").is_file() or (raiz / "ventas/_ARCHIVO/campana").exists():
        p.append(f"la reapertura de {quien} dejó el proyecto abierto en ventas/_ARCHIVO/campana")
    if j.get("sin_mover"):
        p.append(f"la reapertura de {quien} deja el traslado en «sin_mover»: {j['sin_mover']!r}")
    # solo lo que la respuesta dice de este proyecto: la receta general habla de «queda a la vista» para otros casos
    texto = " ".join(f for x in (j.get("respuesta") or []) for f in re.split(r"(?<=[.;])\s+", str(x)) if "campana" in f and "vista" in f)
    if re.search(r"queda a la vista|el mantenimiento se lo propone", texto):
        p.append(f"la respuesta de la reapertura de {quien} dice que el proyecto queda a la vista para el mantenimiento: «{texto[:300]}»")
    if re.search(r"campana[^.;]*fuera de la vista", texto):
        p.append(f"la respuesta de la reapertura de {quien} dice que el proyecto pasó fuera de la vista: «{texto[:300]}»")
    if not re.search(r"campana[^.;]*(vuelve|volvió|de vuelta)[^.;]*a la vista", texto):
        p.append(f"la respuesta de la reapertura de {quien} no dice que ventas/campana vuelve a la vista: «{texto[:300]}»")


def reabrir_otra_cuenta(p):
    reabre(p, ANA, "Ana Pérez")    # responde por el área, no por el proyecto
    reabre(p, ROSA, "Rosa Díaz")   # responde por el proyecto


def reabrir_sin_cuenta_o_desde_fuera(p):
    """Review of #158: without --cuenta the reopening writes but leaves the move in «sin_mover»; from an account that
    does not write in the project it is refused, with nothing moved or written."""
    raiz = raiz_nueva(archivado_de_rosa(), CERRAR)
    h = hoy()
    f = raiz.parent / "cambios-sin-cuenta.json"
    f.write_text(json.dumps({"sesion": sesion(h, "la reapertura", "Ana Pérez"),
                             "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, "ventas/campana", f, "--cualquier-fecha", "--sin-rotar")
    j = ultimo_json(out)
    if rc != 0:
        p.append(f"la reapertura sin --cuenta salió con {rc}: {corto(out)}")
    if not (raiz / "ventas/_ARCHIVO/campana/proyecto.md").is_file() or (raiz / "ventas/campana").exists():
        p.append("la reapertura sin --cuenta movió el proyecto fuera de ventas/_ARCHIVO")
    if rc == 0 and not j.get("sin_mover"):
        p.append(f"la reapertura sin --cuenta no deja el traslado en «sin_mover»: {corto(out)}")
    raiz = raiz_nueva(archivado_de_rosa(), CERRAR)
    antes = foto(raiz)
    rc, out, j = cerrar(raiz, "ventas/campana", {"sesion": sesion(h, "la reapertura", "Fuera"),
                                                 "proyecto": {"estatus": f"{h} · **En marcha.** Se retoma."}}, "fuera@ejemplo.com")
    if rc == 0:
        p.append("la reapertura desde una cuenta que no escribe en el proyecto salió con 0")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"la reapertura desde una cuenta que no escribe en el proyecto escribió o movió algo: {', '.join(cambios[:4])}")


# ---------- el cierre y una carpeta suelta ----------
def suelta():
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/_ARCHIVO/campana", "Campaña", estatus="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    a["ventas/campana/sesiones.md"] = CABECERA + "# Sesiones\n\n## 2026-11-25\nTema: tarde.\nAvances: nada.\nSesión de: Ana Pérez\n"
    return a


def cierre_con_suelta(p):
    raiz = raiz_nueva(suelta(), CERRAR)
    antes = foto(raiz)
    h = hoy()
    rc, out, j = cerrar(raiz, "ventas/campana", {"sesion": sesion(h, "tarde")})
    if rc == 0:
        p.append("cerrar ventas/campana con una carpeta suelta junto a la archivada salió con 0")
    err = str(j.get("error") or out or "")
    if "ventas/_ARCHIVO/campana" not in err or not re.search(r"(?<![_A-Z/])ventas/campana(?!\w)", err.replace("ventas/_ARCHIVO/campana", "")):
        p.append(f"el rechazo no nombra ventas/campana y ventas/_ARCHIVO/campana: {err[:300]}")
    if "Ana Pérez" not in err:
        p.append(f"el rechazo no dice a quién le toca resolverlo (Ana Pérez): {err[:300]}")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"con la carpeta suelta, el cierre escribió o movió algo: {', '.join(cambios[:4])}")
    # review of #158: the maintenance's trail entry is refused too, writing nothing
    rc, out, j = cerrar(raiz, "ventas/campana", {"mantenimiento": {"nombre": "Ana Pérez",
                                                                   "arreglos": [{"ruta": "taller/a.md", "que": "cabecera"}]}})
    if rc == 0:
        p.append("el rastro del mantenimiento con una carpeta suelta junto a la archivada salió con 0")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"con la carpeta suelta, el rastro del mantenimiento escribió o movió algo: {', '.join(cambios[:4])}")


# ---------- la fecha de la pausa ----------
PASOS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def pausas():
    hace = hoy(60)
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("revisa", "el catálogo"), ("tramo", "el folleto"), ("vencida", "el cartel"),
                                              ("abrev", "el volante"), ("sigue", "la lona"),
                                              ("lineas", "el póster"), ("otra", "la manta")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/revisa", "Catálogo", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** desde el {hace}; se revisa el 2099-01-15."))
    a.update(paquete("ventas/tramo", "Folleto", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** del {hace} al 2099-01-15."))
    a.update(paquete("ventas/abrev", "Volante", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** p. ej. por vacaciones del equipo; se revisa el 2099-01-15."))
    a.update(paquete("ventas/sigue", "Lona", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** desde el {hace}. Se revisa el 2099-01-15."))
    a.update(paquete("ventas/lineas", "Póster", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** desde el {hace}.\nSe revisa el 2099-01-15."))
    a.update(paquete("ventas/otra", "Manta", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** desde el {hace}. La revisión del contrato vence el 2099-06-30."))
    a.update(paquete("ventas/vencida", "Cartel", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **En pausa** desde el {hace}; se revisa el {hoy(5)}."))
    return a


def fecha_de_la_pausa(p):
    raiz = raiz_nueva(pausas(), ABRIR)
    for proyecto, que in (("ventas/revisa", "se revisa el 2099-01-15"), ("ventas/tramo", "va del hace 60 días al 2099-01-15"),
                          ("ventas/abrev", "lleva «p. ej.» y se revisa el 2099-01-15"),
                          ("ventas/sigue", "dice en la frase siguiente que se revisa el 2099-01-15"),
                          ("ventas/lineas", "dice en la línea de abajo que se revisa el 2099-01-15")):
        rc, out = corre(ABRIR, raiz, proyecto, "--cuenta", ANA, "--sin-fechas")
        if not bloque(out, "WARNINGS") and rc != 0:
            p.append(f"open.py {proyecto} salió con {rc}: {corto(out)}")
        if any("parado" in l.lower() for l in bloque(out, "WARNINGS").splitlines()):
            p.append(f"{proyecto}, en pausa que {que}, recibe el aviso de proyecto parado")
    # una frase siguiente que habla de otra cosa no da la fecha de la pausa (revisión de #160)
    rc, out = corre(ABRIR, raiz, "ventas/otra", "--cuenta", ANA, "--sin-fechas")
    if not [l for l in bloque(out, "WARNINGS").splitlines() if "parado" in l.lower()]:
        p.append("ventas/otra, en pausa sin fecha de revisión (la frase siguiente habla del contrato), no recibe el aviso de proyecto parado")
    rc, out = corre(ABRIR, raiz, "ventas/vencida", "--cuenta", ANA, "--sin-fechas")
    av = [l for l in bloque(out, "WARNINGS").splitlines() if "parado" in l.lower()]
    if not av:
        p.append(f"ventas/vencida, cuya revisión ({hoy(5)}) ya pasó, no recibe el aviso de proyecto parado (salió con {rc})")
    elif hoy(5) not in av[0]:
        p.append(f"el aviso de ventas/vencida no da su fecha de revisión, {hoy(5)}: «{av[0][:220]}»")


# ---------- la forma vieja de un área archivada ----------
def formas_viejas():
    areas = (VENTAS, COMPRAS, ("eventos", "Archivada: 2026-10-01. Los eventos de la casa", "Ana Pérez"),
             ("ferias", "Las ferias del año", "Ana Pérez"))
    a = {"guia.md": guia(areas), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", []), "compras/area.md": area_md("Compras", []),
         "eventos/area.md": area_md("Eventos", []),
         "ferias/area.md": area_md("Ferias", [], estatus="Área archivada el 2026-11-01. Ya no se va a ferias.")}
    return a


def forma_vieja(p):
    raiz = raiz_nueva(formas_viejas(), MANTENIMIENTO)
    antes = foto(raiz)
    rc, out = corre(MANTENIMIENTO, raiz, "--cuenta", ANA, "--hoy", hoy())
    for area, fecha in (("eventos", "2026-10-01"), ("ferias", "2026-11-01")):
        l = [x for x in (out or "").splitlines() if area in x and "guia.md" in x and f"Archivada el {fecha}" in x]
        if not l:
            p.append(f"maintenance.py no propone reescribir la fila de {area} en guia.md como «Archivada el {fecha}. …» "
                     f"(salió con {rc}): {corto(out)}")
        elif "Ana Pérez" not in l[0]:
            p.append(f"la propuesta para {area} no dice que va con el sí de Ana Pérez, que responde por el contexto: «{l[0][:250]}»")
    if [x for x in (out or "").splitlines() if "ventas" in x and "guia.md" in x and "Archivada el" in x]:
        p.append("maintenance.py propone archivar la fila de ventas, que no está archivada")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"el mantenimiento sin --mover escribió algo: {', '.join(cambios[:4])}")


def escenarios(inf):
    for titulo, f in (
            ("Fix 11 of F13's review: a reopening moves back whatever the account", (reabrir_otra_cuenta,)),
            ("Review of #158: a reopening without an account or from outside the project does not move it",
             (reabrir_sin_cuenta_o_desde_fuera,)),
            ("Fix 11 of F13's review: the close refuses beside a stray folder", (cierre_con_suelta,)),
            ("Fix 11 of F13's review: the pause's review date", (fecha_de_la_pausa,)),
            ("Fix 11 of F13's review: the maintenance proposes the new form of an archived area's row", (forma_vieja,))):
        p = []
        for g in f:
            g(p)
        inf.escenario(titulo, p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
