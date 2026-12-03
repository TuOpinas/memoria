#!/usr/bin/env python3
"""P68 · Fix 10 of F13's review: what the review of the first three fixes (#154) left (arreglos aprobados por Juanjo
Jiménez-Alfaro el 3 de diciembre de 2026).

- A project's destination is checked before planning. Over the copy, a close or a reopening whose destination no noted
  listing covers is refused, writing nothing, and the refusal names the folder to list; with the non-recursive listing
  of `<area>/_ARCHIVO` (or of `<area>`, when it has no `_ARCHIVO`) noted, the close plans the move or refuses it as the
  listing says. `cerrar.md` says to take that listing before the call.
- A truly missing archived area keeps the old wording: on a real disk, an archived row whose folder is in neither place
  is not said to be out of view in `_ARCHIVO`.
- One round less for an archived area's projects: the rounds never ask `<area>/_ARCHIVO/<p>/` when the area itself is
  archived.
- `session/SKILL.md` gives no number of rounds.

Reutiliza la raíz de muestra de P68_lectores.py y lo de P68_copia_y_computadora.py. Corre cerrar.py, abrir.py y
espejo.py como subprocesos.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P68_revision_154.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, re, shutil, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P68_lectores import *  # noqa: E402,F401,F403
from P68_lectores import flujo  # noqa: E402
from P68_copia_y_computadora import (CAMPANA, muestra_campana, guarda_listado, cerrar_copia, cierre,  # noqa: E402
                                     proyecto_en_la_copia, copia_por_rondas, con_afecta)


def lista_plana(raiz, nombre, entradas):
    """Un device_list_dir sin recursive hecho a mano: [(nombre, tipo)]."""
    f = raiz.parent / f"plano-{nombre}.json"
    f.write_text(json.dumps({"entries": [{"name": n, "type": t} for n, t in entradas]}), encoding="utf-8")
    return f


def apunta(raiz, carpeta, archivo):
    rc, out = corre(ESPEJO, "listado", raiz, carpeta, archivo)
    if rc != 0:
        raise flujo.Montaje(f"espejo.py listado {carpeta} salió con {rc}: {corto(out)}")


def copia_con_estado(raiz):
    """La raíz de muestra como copia de espejo.py: con su estado al lado, el listado de la carpeta del proyecto apuntado."""
    lst = guarda_listado(raiz, "campana", proyecto_en_la_copia())
    apunta(raiz, CAMPANA, lst)
    return lst


def destino_antes_de_planear(p):
    # 1. sin ningún listado que cubra ventas/_ARCHIVO: se rechaza sin escribir y se dice qué carpeta listar
    raiz = raiz_nueva(muestra_campana(), CERRAR, ESPEJO)
    lst = copia_con_estado(raiz)
    antes = foto(raiz)
    rc, out, j = cerrar_copia(raiz, cierre(), "--listado", lst)
    if rc == 0 or not j.get("error"):
        p.append(f"sobre la copia, sin listado de ventas/_ARCHIVO, el cierre no se rechazó (salió con {rc}, mover "
                 f"{j.get('mover')!r}): {corto(out)}")
    elif "ventas/_ARCHIVO" not in str(j.get("error")):
        p.append(f"el rechazo no dice que hay que listar ventas/_ARCHIVO: {str(j.get('error'))[:300]}")
    if distinto(antes, foto(raiz)):
        p.append(f"sin saber si el destino existe se escribió algo: {distinto(antes, foto(raiz))[:6]}")
    # 2. con el listado sin recursive de ventas/_ARCHIVO, que tiene campana: se rechaza (el caso 2 de la revisión)
    raiz = raiz_nueva(muestra_campana(), CERRAR, ESPEJO)
    lst = copia_con_estado(raiz)
    apunta(raiz, "ventas/_ARCHIVO", lista_plana(raiz, "archivo-ventas", [("campana", "dir"), ("feria", "dir")]))
    antes = foto(raiz)
    rc, out, j = cerrar_copia(raiz, cierre(), "--listado", lst)
    if rc == 0 or not j.get("error") or "ventas/_ARCHIVO/campana" not in str(j.get("error")):
        p.append(f"con ventas/_ARCHIVO/campana en el listado sin recursive de ventas/_ARCHIVO, el cierre no se rechazó por "
                 f"el destino (salió con {rc}): {corto(out)}")
    if distinto(antes, foto(raiz)):
        p.append(f"con el destino ocupado se escribió algo: {distinto(antes, foto(raiz))[:6]}")
    # 3. con el listado sin recursive de ventas/_ARCHIVO sin campana: el cierre planea el traslado
    raiz = raiz_nueva(muestra_campana(), CERRAR, ESPEJO)
    lst = copia_con_estado(raiz)
    apunta(raiz, "ventas/_ARCHIVO", lista_plana(raiz, "archivo-ventas", [("feria", "dir")]))
    rc, out, j = cerrar_copia(raiz, cierre(), "--listado", lst)
    if rc != 0 or not any("ventas/_ARCHIVO/campana" in json.dumps(m, ensure_ascii=False) for m in j.get("mover") or []):
        p.append(f"con ventas/_ARCHIVO libre de campana, el cierre no planea el traslado (salió con {rc}): {corto(out)}")
    # 4. ventas no tiene _ARCHIVO: el listado sin recursive de ventas basta para saber que el destino está libre
    raiz = raiz_nueva(muestra_campana(), CERRAR, ESPEJO)
    lst = copia_con_estado(raiz)
    apunta(raiz, "ventas", lista_plana(raiz, "ventas", [("area.md", "file"), ("campana", "dir")]))
    rc, out, j = cerrar_copia(raiz, cierre(), "--listado", lst)
    if rc != 0 or not j.get("mover"):
        p.append(f"con ventas sin _ARCHIVO según su listado, el cierre no planea el traslado (salió con {rc}): {corto(out)}")
    # cerrar.md dice que se tome ese listado antes de la llamada que cierra o reabre
    md = (SESION / "cerrar.md").read_text(encoding="utf-8")
    if not re.search(r"<area>/_ARCHIVO`?[^.\n]*(not recursive|non-recursive|without recursive)|"
                     r"(not recursive|non-recursive|without recursive)[^.\n]*<area>/_ARCHIVO", md):
        p.append("cerrar.md no dice que, antes de cerrar o reabrir sobre la copia, se lista sin recursive <area>/_ARCHIVO")


def area_que_falta(p):
    # en un disco de verdad, un área archivada en guia.md que no está ni en su sitio ni en _ARCHIVO no sale «fuera de la vista»
    a = archivada()
    for k in [k for k in a if k.startswith("_ARCHIVO/eventos/")]:
        del a[k]
    raiz = raiz_nueva(a, ABRIR)
    rc, out = corre(ABRIR, raiz, "--minima", "--cuenta", ANA)
    lineas = [l.strip() for l in (out or "").splitlines() if "eventos" in l]
    if rc != 0:
        p.append(f"abrir.py --minima salió con {rc}: {corto(out)}")
    malas = [l for l in lineas if "fuera de la vista" in l]
    if malas:
        p.append(f"un área archivada que no está en ninguna parte sale como «fuera de la vista en _ARCHIVO»: «{malas[0][:200]}»")
    # y en un disco donde está en _ARCHIVO, sí
    raiz = raiz_nueva(archivada(), ABRIR)
    shutil.rmtree(raiz / "_ARCHIVO" / "eventos" / "feria2025")
    (raiz / "_ARCHIVO" / "eventos" / "area.md").unlink()
    rc, out = corre(ABRIR, raiz, "--minima", "--cuenta", ANA)
    lineas = [l.strip() for l in (out or "").splitlines() if "eventos" in l]
    if not any("_ARCHIVO" in l or re.search(r"archivada", l, re.I) for l in lineas):
        p.append(f"un área archivada cuya carpeta está en _ARCHIVO no sale como archivada: {lineas[:3]}")


def una_ronda_menos(p):
    raiz = raiz_nueva(con_afecta(), ABRIR, ESPEJO)
    _copia, pedidas = copia_por_rondas(raiz, CAMPANA, p)
    de_mas = [r for r in pedidas if r.startswith("eventos/_ARCHIVO/")]
    if de_mas:
        p.append(f"con eventos archivada, las rondas piden {de_mas[0]} antes de _ARCHIVO/eventos/")
    if not any(r.startswith("_ARCHIVO/eventos/feria2025/") for r in pedidas):
        p.append(f"las rondas no piden _ARCHIVO/eventos/feria2025/: pidieron {pedidas}")


def sin_numero_de_rondas(p):
    md = (SESION / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"(three|four|two|five) rounds", md)
    if m:
        p.append(f"session/SKILL.md da un número de rondas: «{md[max(0, m.start() - 60):m.end() + 40]}»")


def escenarios(inf):
    for f in (CERRAR, ABRIR, ESPEJO):
        if not f.is_file():
            raise flujo.Montaje(f"no está {f.relative_to(REPO)}")
    p = []
    destino_antes_de_planear(p)
    inf.escenario("Fix 10 of F13's review: over the copy, a project's destination is checked before planning", p)
    p = []
    area_que_falta(p)
    inf.escenario("Fix 10 of F13's review: a truly missing archived area keeps the old wording", p)
    p = []
    una_ronda_menos(p)
    sin_numero_de_rondas(p)
    inf.escenario("Fix 10 of F13's review: one round less for an archived area's projects", p)


if __name__ == "__main__":
    flujo.principal("P68", escenarios)
