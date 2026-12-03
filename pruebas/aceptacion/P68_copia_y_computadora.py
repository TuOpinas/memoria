#!/usr/bin/env python3
"""P68 · Closed out of view, over the copy (arreglos de la revisión de F13, aprobados por Juanjo Jiménez-Alfaro el 3 de
diciembre de 2026).

- A move on the computer never nests a folder or overwrites a file. Over the copy, the destination is checked against
  the folder's listing as well as the copy: one that exists on the computer and not in the copy is refused before
  planning, writing nothing. The recipe the close returns moves only if the destination does not exist, and never with a
  bare `mv`.
- Over the copy, the opening finds what is archived (P68's scenario 3, esencial). A copy built round by round, as the
  session builds it, without listing the area up front: the archived area comes out as archived, never as missing, and
  a closed project's decision warns the project it affects.

Reutiliza la raíz de muestra de P68_lectores.py. Corre cerrar.py --sin-fechas (con --listado y con el listado sin recursive de
<area>/_ARCHIVO apuntado por espejo.py listado, como la sesión sobre la copia), espejo.py rutas por rondas y abrir.py, como subprocesos.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P68_copia_y_computadora.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, re, shutil, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P68_lectores import *  # noqa: E402,F401,F403  (la raíz de muestra y cómo se corren los scripts)
from P68_lectores import flujo  # noqa: E402

CAMPANA = "ventas/campana"
VIEJO = f"{CAMPANA}/entregables/viejo.md"
MV_SUELTO = re.compile(r"`mv`|(?<![\w-])mv (?!-n\b)")


def muestra_campana():
    """ventas/campana con viejo.md a la vista y nada en ningún _ARCHIVO."""
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete(CAMPANA, "Campaña"))
    a[VIEJO] = ("---\nestado: vigente\nactualizado: 2026-11-20\naportacion: el plan, primera versión\nbasado_en: []\n---\n"
                "# Plan\n\nLa primera versión.\n")
    a[f"{CAMPANA}/entregables/nuevo.md"] = ("---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan, segunda "
                                            f"versión\nbasado_en: [{VIEJO}]\n---\n# Plan 2\n\nParte de la primera.\n")
    return a


def entradas_de(nombres):
    """Un device_list_dir recursivo hecho a mano: los nombres (relativos a la carpeta listada), sus carpetas incluidas."""
    out, dirs = [], set()
    for n in nombres:
        partes = n.split("/")
        for i in range(1, len(partes)):
            dirs.add("/".join(partes[:i]))
        out.append({"name": n, "type": "file", "size": 10, "mtimeMs": 1764000000000, **({"depth": n.count("/")} if "/" in n else {})})
    out += [{"name": d, "type": "dir", **({"depth": d.count("/")} if "/" in d else {})} for d in sorted(dirs)]
    return out


def guarda_listado(raiz, nombre, nombres):
    f = raiz.parent / f"listado-{nombre}.json"
    f.write_text(json.dumps({"entries": entradas_de(nombres)}), encoding="utf-8")
    return f


def cerrar_copia(raiz, cambios, *extra):
    f = raiz.parent / "cambios-copia.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, CAMPANA, f, "--cuenta", ANA, "--cualquier-fecha", "--sin-rotar", "--sin-fechas", *extra)
    return rc, out, ultimo_json(out)


def reemplazo():
    return {"otros": [{"ruta": VIEJO, "reemplazos": [
        {"de": "estado: vigente", "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
            "sesion": sesion(hoy(), "el plan nuevo reemplaza al viejo")}


def cierre():
    return {"proyecto": {"estatus": f"{hoy()} · **Proyecto terminado el {hoy()}.** Se hizo la campaña."},
            "sesion": sesion(hoy(), "cierre de la campaña")}


def proyecto_en_la_copia():
    """Los archivos del proyecto en su sitio, como device_list_dir de ventas/campana (relativos a ella)."""
    return ["proyecto.md", "decisiones.md", "sesiones.md", "entregables/viejo.md", "entregables/nuevo.md"]


def destino_en_la_computadora(p):
    # 1. un entregable: entregables/_ARCHIVO/viejo.md existe en la computadora (el listado del cierre) y no en la copia
    raiz = raiz_nueva(muestra_campana(), CERRAR)
    lst = guarda_listado(raiz, "campana", proyecto_en_la_copia() + ["entregables/_ARCHIVO/viejo.md"])
    antes = foto(raiz)
    rc, out, j = cerrar_copia(raiz, reemplazo(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"con entregables/_ARCHIVO/viejo.md en el listado de la computadora y no en la copia, el reemplazo no se "
                 f"rechazó (salió con {rc}): {corto(out)}")
    elif "_ARCHIVO/viejo.md" not in str(j.get("error")):
        p.append(f"el rechazo no nombra el destino ocupado: {corto(out)}")
    if j.get("mover"):
        p.append(f"con el destino ocupado, el cierre planea mover: {j.get('mover')!r}")
    if distinto(antes, foto(raiz)):
        p.append(f"con el destino ocupado en la computadora se escribió algo: {distinto(antes, foto(raiz))[:6]}")
    # 2. un proyecto: ventas/_ARCHIVO/campana existe según el listado sin recursive de ventas/_ARCHIVO, el que la sesión
    # toma antes de la llamada que cierra (cerrar.md; arreglo 10 de la revisión de F13)
    raiz = raiz_nueva(muestra_campana(), CERRAR, ESPEJO)
    lv = raiz.parent / "listado-ventas-archivo.json"
    lv.write_text(json.dumps({"entries": [{"name": "campana", "type": "dir"}]}), encoding="utf-8")
    rc, out = corre(ESPEJO, "listado", raiz, "ventas/_ARCHIVO", lv)
    if rc != 0:
        raise flujo.Montaje(f"espejo.py listado salió con {rc}: {corto(out)}")
    lst = guarda_listado(raiz, "campana", proyecto_en_la_copia())
    antes = foto(raiz)
    rc, out, j = cerrar_copia(raiz, cierre(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"con ventas/_ARCHIVO/campana en la computadora y no en la copia, el cierre no se rechazó (salió con {rc}): "
                 f"{corto(out)}")
    if distinto(antes, foto(raiz)):
        p.append(f"con el proyecto ya en el archivo de la computadora se escribió algo: {distinto(antes, foto(raiz))[:6]}")


def receta(p):
    raiz = raiz_nueva(muestra_campana(), CERRAR)
    lst = guarda_listado(raiz, "campana", proyecto_en_la_copia())
    rc, out, j = cerrar_copia(raiz, reemplazo(), "--listado", lst)
    if rc != 0 or not j.get("mover"):
        p.append(f"el reemplazo sobre la copia salió con {rc} o sin «mover»: {corto(out)}")
        return
    texto = json.dumps(j.get("respuesta"), ensure_ascii=False)
    suelto = MV_SUELTO.search(texto)
    if suelto:
        p.append(f"la receta de mover lleva un `mv` suelto: «…{texto[max(0, suelto.start() - 120):suelto.end() + 60]}…»")
    if "mv -n" not in texto:
        p.append("la receta de mover no usa `mv -n`")
    if not re.search(r"test -e", texto):
        p.append("la receta no mira antes con `test -e` si el destino existe")
    md = (SESION / "cerrar.md").read_text(encoding="utf-8")
    m = re.search(r"\*\*Out of view, after returning\*\*.*?(?=\n\n)", md, re.S)
    if not m:
        raise flujo.Montaje("cerrar.md no tiene «Out of view, after returning»")
    suelto = MV_SUELTO.search(m.group(0))
    if suelto:
        p.append(f"cerrar.md, «Out of view, after returning», lleva un `mv` suelto: «…{m.group(0)[max(0, suelto.start() - 100):suelto.end() + 40]}…»")
    if "test -e" not in m.group(0) or "mv -n" not in m.group(0):
        p.append("cerrar.md, «Out of view, after returning», no dice `test -e` y `mv -n`")
    if not re.search(r"connector[^.]*already[^.]*(name|item)|already holds", m.group(0)):
        p.append("cerrar.md no dice que, con el conector de Drive, no se mueve si _ARCHIVO ya tiene un elemento con ese nombre")


def con_afecta():
    """La raíz de P68_lectores con una decisión de feria, cerrada, que afecta a ventas/campana y es posterior a su sesión."""
    a = archivada()
    a["ventas/_ARCHIVO/feria/decisiones.md"] += ("\n## 2026-11-26 · La campaña usa la lista de la feria\nDecidió: Ana Pérez\n"
                                                  "Por qué: ya está depurada.\nAfecta a: ventas/campana\n")
    return a


def copia_por_rondas(raiz, activo, p):
    """La copia como la arma la sesión: el listado de la carpeta del proyecto, y rondas de espejo.py rutas en que lo que
    existe se trae y lo que no se apunta con «falta». Sin listar el área antes."""
    copia = raiz.parent / "copia" / "Prueba"
    copia.mkdir(parents=True)
    archivo, _ = listado(raiz, activo)
    rc, out = corre(ESPEJO, "listado", copia, activo, archivo)
    if rc != 0:
        raise flujo.Montaje(f"espejo.py listado salió con {rc}: {corto(out)}")
    pedidas = []
    for _ronda in range(12):
        rc, out = corre(ESPEJO, "rutas", copia, activo, "--listado", archivo)
        if rc != 0:
            p.append(f"espejo.py rutas salió con {rc}: {corto(out)}")
            return copia, pedidas
        rutas = [l.strip() for l in out.splitlines() if l.strip()]
        if rutas == ["COMPLETA"]:
            break
        pedidas += rutas
        for r in rutas:
            if (raiz / r).is_file():
                (copia / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(raiz / r, copia / r)
            else:
                corre(ESPEJO, "falta", copia, r)
    else:
        p.append(f"espejo.py rutas no llegó a COMPLETA en doce rondas; lo último que pidió: {rutas[:5]}")
    return copia, pedidas


def apertura_sobre_la_copia(p):
    raiz = raiz_nueva(con_afecta(), ABRIR, ESPEJO)
    copia, pedidas = copia_por_rondas(raiz, CAMPANA, p)
    if "ventas/_ARCHIVO/feria/decisiones.md" not in pedidas:
        p.append(f"las rondas no piden ventas/_ARCHIVO/feria/decisiones.md cuando ventas/feria/decisiones.md falta: pidieron {pedidas}")
    if "_ARCHIVO/eventos/area.md" not in pedidas:
        p.append(f"las rondas no piden _ARCHIVO/eventos/area.md cuando eventos/area.md falta: pidieron {pedidas}")
    rc, out = corre(ABRIR, copia, CAMPANA, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"abrir.py sobre la copia salió con {rc}: {corto(out)}")
    if not re.search(r"Le afecta una decisión de ventas/feria", bloque(out, "AVISOS")):
        p.append(f"la decisión de ventas/feria, cerrada, no avisa a ventas/campana: AVISOS dice «{bloque(out, 'AVISOS')[:400]}»")
    # el área archivada que no llegó a la copia (la mínima no trae _ARCHIVO) sale como archivada, nunca como que falta
    copia2 = raiz.parent / "copia2" / "Prueba"
    (copia2 / "ventas").mkdir(parents=True)
    (copia2 / "compras").mkdir(parents=True)
    for r in ("guia.md", "metodo.md", "ventas/area.md", "compras/area.md"):
        shutil.copy2(raiz / r, copia2 / r)
    corre(ESPEJO, "falta", copia2, "eventos/area.md")
    rc, out = corre(ABRIR, copia2, "--minima", "--cuenta", ANA, "--sin-fechas")
    lineas = [l for l in (out or "").splitlines() if "eventos" in l]
    if rc != 0:
        p.append(f"abrir.py --minima sobre la copia salió con {rc}: {corto(out)}")
    malas = [l for l in lineas if re.search(r"aún no se creó|no está sincronizada|no se pudo leer", l)]
    if malas:
        p.append(f"el área archivada eventos sale como que falta: «{malas[0].strip()[:200]}»")
    if not any(re.search(r"archivada", l, re.I) for l in lineas):
        p.append(f"el área archivada eventos no sale como archivada: {[l.strip()[:120] for l in lineas]}")


def escenarios(inf):
    for f in (CERRAR, ABRIR, ESPEJO):
        if not f.is_file():
            raise flujo.Montaje(f"no está {f.relative_to(REPO)}")
    p = []
    destino_en_la_computadora(p)
    receta(p)
    inf.escenario("Fixes of F13's review: a move on the computer never nests a folder or overwrites a file", p)
    p = []
    apertura_sobre_la_copia(p)
    inf.escenario("Fixes of F13's review: over the copy, the opening finds what is archived (esencial)", p)


if __name__ == "__main__":
    flujo.principal("P68", escenarios)
