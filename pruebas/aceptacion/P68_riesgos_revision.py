#!/usr/bin/env python3
"""P68 · Fixes of F13's review: the risks and improvements (arreglos 4 a 8 de la revisión de F13, aprobados por Juanjo
Jiménez-Alfaro el 3 de diciembre de 2026, en taller/encargo-arreglos-revision-F13.md).

- An area is archived only with every project closed or moved. The maintenance lists an archived area with an open
  project as waiting, naming it, and does not move it; closing a session on a project inside an archived area does not
  break.
- A stray folder never shadows the archived one in silence. A stray `ventas/campana/` beside `ventas/_ARCHIVO/campana/`
  is said by the opening, the maintenance and verificar.sh, with both paths.
- A pause has its review date. A stopped project «en pausa» is silent only until the date its Estatus gives; with no
  date, the notice says the pause has none.
- Archiving a grouped deliverable raises the minimum version.
- The same responsible decides in both places. A closed project is moved by its project's responsible, in the
  maintenance and in the close; a deliverable by its area's.

Por cerrar.py, abrir.py, mantenimiento.py y verificar.sh (plugins/memoria/), como subprocesos con «python3 -I», sobre
raíces pequeñas escritas aquí, con las piezas de P68_cerrar_mueve.py. Cómo se lee cada caso está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P68_riesgos_revision.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, re, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flujo  # noqa: E402
from P68_cerrar_mueve import (CERRAR, ABRIR, MANTENIMIENTO, VERIFICAR, ANA, ROSA, CABECERA, VENTAS, COMPRAS,  # noqa: E402
                              EVENTOS, hoy, guia, area_md, paquete, raiz_nueva, foto, distinto, corre, cerrar, sesion,
                              bloque, corto, version, minima)

TRAZA = re.compile(r"Traceback|ValueError|Error:", re.I)


def mantenimiento(raiz, cuenta=ANA, *extra):
    return corre(MANTENIMIENTO, raiz, "--cuenta", cuenta, "--hoy", hoy(), *extra)


def lineas_con(texto, *trozos):
    return [l for l in (texto or "").splitlines() if all(t in l for t in trozos)]


# ---------- 4 · un área se archiva solo con todo cerrado ----------
def area_con_abierto():
    a = {"guia.md": guia((VENTAS, COMPRAS, EVENTOS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", []), "compras/area.md": area_md("Compras", []),
         "eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025"), ("expo", "la expo de primavera")],
                                    estatus="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(paquete("eventos/feria2025", "Feria", estatus="2025-12-20 · **Proyecto terminado el 2025-12-20.**"))
    a.update(paquete("eventos/expo", "Expo"))
    return a


def area_espera(p):
    raiz = raiz_nueva(area_con_abierto(), MANTENIMIENTO)
    rc, out = mantenimiento(raiz)
    vista = bloque(out, "A_LA_VISTA")
    if not vista:
        p.append(f"mantenimiento.py no imprime A_LA_VISTA (salió con {rc}): {corto(out)}")
    if lineas_con(vista, "área archivada", "eventos ->", "lo mueves tú"):
        p.append("A_LA_VISTA da eventos por movible con eventos/expo abierto: «%s»" % lineas_con(vista, "eventos ->")[0][:200])
    if not [l for l in vista.splitlines() if "eventos" in l and "expo" in l and re.search(r"espera|abiert", l, re.I)]:
        p.append(f"A_LA_VISTA no dice que eventos espera a su proyecto abierto, expo: «{vista.strip()[:300]}»")
    antes = foto(raiz)
    rc, out = mantenimiento(raiz, ANA, "--mover", "eventos")
    if rc == 0:
        p.append("--mover eventos, con eventos/expo abierto, salió con 0")
    if not re.search(r"^RECHAZADO eventos\b", out or "", re.M):
        p.append(f"--mover eventos no imprime «RECHAZADO eventos»: {corto(out)}")
    cambios = [c for c in distinto(antes, foto(raiz)) if c.startswith(("eventos", "_ARCHIVO"))]
    if cambios:
        p.append(f"--mover eventos con un proyecto abierto movió algo: {', '.join(cambios[:4])}")


def cerrar_en_area_archivada(p):
    a = area_con_abierto()
    a = {(k.replace("eventos/", "_ARCHIVO/eventos/", 1) if k.startswith("eventos/") else k): v for k, v in a.items()}
    raiz = raiz_nueva(a, CERRAR)
    h = hoy()
    rc, out, j = cerrar(raiz, "eventos/expo", {"sesion": sesion(h, "la expo"),
                                               "proyecto": {"estatus": f"{h} · **En marcha.** Se sigue."}})
    if rc != 0 or TRAZA.search(out or "") and not j:
        p.append(f"cerrar una sesión de eventos/expo, dentro de _ARCHIVO/eventos, salió con {rc}: {corto(out)}")
    if j.get("error"):
        p.append(f"cerrar una sesión de eventos/expo trae «error»: {str(j['error'])[:200]}")
    s = raiz / "_ARCHIVO/eventos/expo/sesiones.md"
    if not s.is_file() or "Tema: la expo." not in s.read_text(encoding="utf-8"):
        p.append("la entrada de la sesión no quedó en _ARCHIVO/eventos/expo/sesiones.md")
    if j.get("movidos") or j.get("mover"):
        p.append(f"una sesión que no cierra el proyecto movió algo: {j.get('movidos') or j.get('mover')!r}")


# ---------- 5 · una carpeta suelta nunca tapa la archivada en silencio ----------
def suelta():
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/_ARCHIVO/campana", "Campaña", estatus="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    # la suelta: lo que devolvió una sesión después de que otra movió el proyecto
    a["ventas/campana/sesiones.md"] = CABECERA + "# Sesiones\n\n## 2026-11-25\nTema: tarde.\nAvances: nada.\nSesión de: Ana Pérez\n"
    return a


def dice_las_dos(texto):
    return [l for l in (texto or "").splitlines() if "ventas/_ARCHIVO/campana" in l
            and re.search(r"(?<![_A-Z/])ventas/campana(?!\w)", l.replace("ventas/_ARCHIVO/campana", ""))]


def suelta_se_dice(p):
    raiz = raiz_nueva(suelta(), ABRIR, MANTENIMIENTO, VERIFICAR)
    rc, out = corre(ABRIR, raiz, "ventas/campana", "--cuenta", ANA, "--sin-fechas")
    if not dice_las_dos(bloque(out, "AVISOS")):
        p.append(f"AVISOS de abrir.py ventas/campana no nombra ventas/campana y ventas/_ARCHIVO/campana en una línea "
                 f"(salió con {rc}): «{bloque(out, 'AVISOS').strip()[:300]}»")
    rc, out = mantenimiento(raiz)
    if not dice_las_dos(out):
        p.append(f"mantenimiento.py no nombra ventas/campana y ventas/_ARCHIVO/campana en una línea: {corto(out)}")
    rc, out = corre(VERIFICAR, raiz, programa="bash")
    if not dice_las_dos(out):
        p.append(f"verificar.sh no señala campana en su sitio y en _ARCHIVO/ a la vez: {corto(out)}")


# ---------- 6 · una pausa tiene su fecha de revisión ----------
PASOS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def pausas():
    hace = hoy(60)
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("vencida", "el catálogo"), ("sinfecha", "el folleto"), ("viva", "el cartel")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/vencida", "Catálogo", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **Proyecto en pausa** hasta el {hoy(5)}, fecha de revisión."))
    a.update(paquete("ventas/sinfecha", "Folleto", pasos=PASOS, fecha=hace, estatus=f"{hace} · **Proyecto en pausa.**"))
    a.update(paquete("ventas/viva", "Cartel", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **Proyecto en pausa** hasta el 2099-01-01, fecha de revisión."))
    return a


def pausa_con_fecha(p):
    raiz = raiz_nueva(pausas(), ABRIR)
    for proyecto, que, prueba in (
            ("ventas/vencida", f"la fecha de revisión ({hoy(5)}) ya pasó", lambda l: hoy(5) in l),
            ("ventas/sinfecha", "la pausa no tiene fecha de revisión",
             lambda l: re.search(r"sin fecha de revisi[oó]n|no tiene fecha de revisi[oó]n|no lleva fecha", l, re.I))):
        rc, out = corre(ABRIR, raiz, proyecto, "--cuenta", ANA, "--sin-fechas")
        av = [l for l in bloque(out, "AVISOS").splitlines() if "parado" in l.lower()]
        if not av:
            p.append(f"{proyecto} ({que}): AVISOS no trae el aviso de proyecto parado (salió con {rc})")
        elif not any(prueba(l) for l in av):
            p.append(f"{proyecto}: el aviso no dice que {que}: «{av[0][:220]}»")
    rc, out = corre(ABRIR, raiz, "ventas/viva", "--cuenta", ANA, "--sin-fechas")
    if any("parado" in l.lower() for l in bloque(out, "AVISOS").splitlines()):
        p.append("ventas/viva, en pausa hasta el 2099-01-01, recibe el aviso de proyecto parado")


# ---------- 7 · archivar un entregable agrupado sube la mínima ----------
def agrupado_sube(p):
    viejo = "ventas/campana/entregables/planes/viejo.md"
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña")]), "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/campana", "Campaña"))
    a[viejo] = CABECERA + "# El plan viejo\n\nTexto.\n"
    raiz = raiz_nueva(a, CERRAR)
    m = re.search(r'^ESTE_PLUGIN\s*=\s*"(\d+\.\d+\.\d+)"', CERRAR.read_text(encoding="utf-8"), re.M)
    if not m:
        raise flujo.Montaje("cerrar.py no tiene la línea ESTE_PLUGIN")
    esperada = min((2, 0, 0), version(m.group(1)))
    rc, out, j = cerrar(raiz, "ventas/campana", {
        "otros": [{"ruta": viejo,
                   "reemplazos": [{"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
        "sesion": sesion(hoy(), "el plan nuevo")})
    destino = raiz / "ventas/campana/entregables/_ARCHIVO/planes/viejo.md"
    if rc != 0 or not destino.is_file():
        p.append(f"el reemplazo de entregables/planes/viejo.md no lo movió a entregables/_ARCHIVO/planes/ (salió con {rc}): {corto(out)}")
    v = minima(raiz)
    if v != esperada:
        p.append(f"tras archivar un entregable agrupado, guia.md no dice «Versión mínima del plugin» "
                 f"{'.'.join(map(str, esperada))}: dice {'.'.join(map(str, v)) if v else 'nada'}")


# ---------- 8 · el mismo responsable decide en los dos sitios ----------
def de_rosa():
    g = guia().replace("| ventas | Las ventas | Ana Pérez | — |", "| ventas | Las ventas | Ana Pérez | Rosa Díaz |")
    a = {"guia.md": g, "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("portal", "el portal"), ("campana", "la campaña")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete("ventas/portal", "Portal", responsable="Rosa Díaz",
                     estatus="2026-11-20 · **Proyecto terminado el 2026-11-20.**"))
    a.update(paquete("ventas/campana", "Campaña", responsable="Rosa Díaz"))
    a["ventas/campana/entregables/viejo.md"] = CABECERA + "# El plan viejo\n\nTexto.\n"
    return a


def mismo_responsable(p):
    raiz = raiz_nueva(de_rosa(), MANTENIMIENTO, CERRAR)
    if "Rosa Díaz |" not in (raiz / "guia.md").read_text(encoding="utf-8"):
        raise flujo.Montaje("la fila de ventas no lleva a Rosa Díaz en Colabora")
    # el mantenimiento: el proyecto cerrado de Rosa lo mueve Rosa, no Ana
    rc, out = mantenimiento(raiz)
    l = lineas_con(bloque(out, "A_LA_VISTA"), "ventas/portal ->")
    if not l or "Rosa Díaz" not in l[0]:
        p.append(f"A_LA_VISTA (cuenta de Ana) no dice que ventas/portal lo mueve Rosa Díaz: «{l[0][:200] if l else 'sin línea'}»")
    rc, out = mantenimiento(raiz, ANA, "--mover", "ventas/portal")
    if (raiz / "ventas/_ARCHIVO/portal").exists() or not re.search(r"^RECHAZADO ventas/portal\b", out or "", re.M):
        p.append(f"Ana, responsable del área y no del proyecto, movió ventas/portal o no se rechazó: {corto(out)}")
    rc, out = mantenimiento(raiz, ROSA, "--mover", "ventas/portal")
    if not (raiz / "ventas/_ARCHIVO/portal").is_dir():
        p.append(f"Rosa, responsable del proyecto, no movió ventas/portal (salió con {rc}): {corto(out)}")
    # el cierre: el entregable lo mueve quien responde por el área (Ana), no Rosa
    rc, out, j = cerrar(raiz, "ventas/campana", {
        "otros": [{"ruta": "ventas/campana/entregables/viejo.md",
                   "reemplazos": [{"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
        "sesion": sesion(hoy(), "el plan nuevo", "Rosa Díaz")}, ROSA)
    if rc != 0:
        p.append(f"el reemplazo de Rosa salió con {rc}: {corto(out)}")
    if (raiz / "ventas/campana/entregables/_ARCHIVO/viejo.md").exists() or j.get("movidos"):
        p.append("el reemplazo de Rosa, que no responde por el área, movió viejo.md a _ARCHIVO")
    if "Ana Pérez" not in (out or ""):
        p.append("el cierre de Rosa no dice que viejo.md queda a la vista hasta que lo mueva Ana Pérez")
    # y el cierre del proyecto de Rosa desde la cuenta de Ana, que no responde por él: se escribe y no se mueve
    raiz = raiz_nueva(de_rosa(), CERRAR)
    h = hoy()
    rc, out, j = cerrar(raiz, "ventas/campana", {"sesion": sesion(h, "el cierre"),
                                                 "proyecto": {"estatus": f"{h} · **Proyecto terminado el {h}.**"}}, ANA)
    if rc != 0:
        p.append(f"el cierre de Ana de ventas/campana salió con {rc}: {corto(out)}")
    if (raiz / "ventas/_ARCHIVO/campana").exists():
        p.append("Ana cerró ventas/campana, cuyo responsable es Rosa Díaz, y el proyecto se movió a _ARCHIVO")
    elif "Rosa Díaz" not in (out or ""):
        p.append(f"el cierre de Ana no dice que ventas/campana queda a la vista hasta que lo mueva Rosa Díaz: {corto(out)}")


def escenarios(inf):
    for titulo, f in (
            ("Fixes of F13's review: an area is archived only with every project closed or moved", (area_espera, cerrar_en_area_archivada)),
            ("Fixes of F13's review: a stray folder never shadows the archived one in silence", (suelta_se_dice,)),
            ("Fixes of F13's review: a pause has its review date", (pausa_con_fecha,)),
            ("Fixes of F13's review: archiving a grouped deliverable raises the minimum version", (agrupado_sube,)),
            ("Fixes of F13's review: the same responsible decides in both places", (mismo_responsable,))):
        p = []
        for g in f:
            g(p)
        inf.escenario(titulo, p)


if __name__ == "__main__":
    flujo.principal("P68", escenarios)
