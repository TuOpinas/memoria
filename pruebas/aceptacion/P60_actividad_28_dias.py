#!/usr/bin/env python3
"""P60 · Activity covers 28 days (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en la conversación:
«Si», con su sí a tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia «revisa los
permisos de <área>», uno de la raíz copia «revisa los permisos»).

- (esencial) Activity covers 28 days. Por persona: sessions, decisions, documents written and published, and the strip
  of days with a session. Por área: the same, with the projects that had movement. Always the last 28 days, with no
  selector; an older session does not count, and the name comes from «Quién es quién».

Por paginaCarpeta(D) del bloque «paginas» de vista.html, corrida con node sobre el «D» de P60_solo_quien_administra.py
(hoy 2026-12-03, ventana del 2026-11-06 al 2026-12-03): sesiones en sesiones_recientes de tres proyectos, una el primer
día de la ventana y otra el día antes (fuera), tres que no son sesiones («(tablero)», «(mantenimiento)», «(tarea)», y una
«(migracion)»), dos el mismo día; decisiones en la ventana y una fuera; y una sesión y una decisión apuntadas a una cuenta
de «Quién es quién», que salen con su nombre. Que la tira y las barras se vean bien queda para la verificación.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P60_actividad_28_dias.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys, datetime, json

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_solo_quien_administra import *  # noqa: E402,F401,F403


def ventana():
    hoy = datetime.date.fromisoformat(HOY)
    return [(hoy - datetime.timedelta(days=VENTANA_DIAS - 1 - i)).isoformat() for i in range(VENTANA_DIAS)]


def cuentas(problemas, que, at, esperado):
    for k, v in esperado.items():
        if at.get("data-" + k) != str(v):
            problemas.append(f"{que} tiene data-{k}=«{at.get('data-' + k)}», no «{v}»")


def escenarios(inf):
    problemas = []
    D = muestra_p60()
    h = carpeta(D, problemas)
    if h is not None:
        if re.search(r"<select\b", h, re.I) or elementos(h, "data-periodo"):
            problemas.append("la página Carpeta trae un selector de periodo (<select> o data-periodo)")
        # Por persona
        sec = seccion(h, "Por persona")
        if not sec:
            problemas.append("la página Carpeta no trae la sección «Por persona»")
        personas = dentro(sec, "data-persona")
        nombres = [at.get("data-persona") for at, _ in personas]
        if sorted(nombres) != sorted(POR_PERSONA):
            problemas.append(f"«Por persona» trae data-persona {nombres}, no {sorted(POR_PERSONA)} (una por persona con "
                             "actividad, con su nombre de «Quién es quién»)")
        for cta in NOMBRES:
            if cta in nombres:
                problemas.append(f"«Por persona» trae a «{cta}» por su cuenta, no por su nombre")
        dias = ventana()
        for at, dent in personas:
            n = at.get("data-persona")
            if n in POR_PERSONA:
                cuentas(problemas, f"la persona «{n}»", at, POR_PERSONA[n])
            celdas = [a.get("data-dia") for a, _ in elementos(dent, "data-dia")]
            if len(celdas) != VENTANA_DIAS:
                problemas.append(f"la tira de «{n}» tiene {len(celdas)} días data-dia, no {VENTANA_DIAS}")
            elif celdas != dias:
                problemas.append(f"la tira de «{n}» no va del {dias[0]} al {dias[-1]}: {celdas[0]} … {celdas[-1]}")
        # Por área
        sec = seccion(h, "Por área")
        if not sec:
            problemas.append("la página Carpeta no trae la sección «Por área»")
        areas = elementos(sec, "data-act-area")
        slugs = [at.get("data-act-area") for at, _ in areas]
        if sorted(slugs) != sorted(POR_AREA):
            problemas.append(f"«Por área» trae data-act-area {slugs}, no {sorted(POR_AREA)} (una por área que se lee)")
        for at, _ in areas:
            s = at.get("data-act-area")
            if s in POR_AREA:
                cuentas(problemas, f"el área «{s}»", at, POR_AREA[s])
    # una sesión de hace 28 días sola no da actividad
    D = muestra_p60()
    for p in D["proyectos"]:
        p["sesiones"], p["sesiones_recientes"], p["decisiones"] = [], [], []
    D["proyectos"][0]["sesiones_recientes"] = [{"fecha": "2026-11-05", "titulo": "Sesión vieja", "quien": "Zoe Antigua",
                                                "escribio": ["a.md"], "publico": []}]
    h = carpeta(D, problemas)
    if h is not None:
        if any(at.get("data-persona") == "Zoe Antigua" for at, _ in elementos(h, "data-persona")):
            problemas.append("una persona cuya única sesión es de hace 28 días sale en «Por persona»")
        for at, _ in elementos(h, "data-act-area"):
            if at.get("data-ses") not in (None, "0"):
                problemas.append(f"con solo una sesión de hace 28 días, el área «{at.get('data-act-area')}» cuenta data-ses={at.get('data-ses')}")
    # el nombre sale de «Quién es quién» (decidido por Juanjo, opción A): el generador lo resuelve y la página no recibe la
    # cuenta. Tres firmas de la misma persona («Ana», su cuenta y su nombre) salen las tres como «Ana Prueba».
    hace = (datetime.date.today() - datetime.timedelta(days=3)).isoformat()

    def firmas(raiz):
        f = raiz / "ventas" / "cuentas" / "sesiones.md"
        t = f.read_text(encoding="utf-8")
        nuevas = "".join(f"## {hace} (firma {i})\nTrabajamos en: firmas.\nAvances: nada.\nSesión de: {q} · plugin 2.0.0\n\n"
                         for i, q in enumerate(("Ana", "ana@ejemplo.test", "Ana Prueba"), 1))
        f.write_text(t.replace("# Sesiones\n\n", "# Sesiones\n\n" + nuevas, 1), encoding="utf-8")
    _, salida = generar(ADMIN, problemas, firmas)
    if salida is not None:
        pj = salida / "proyectos" / "ventas--cuentas.json"
        d = json.loads(pj.read_text(encoding="utf-8")) if pj.is_file() else {}
        d = d.get("data", d)
        q = {s.get("titulo"): s.get("quien") for s in (d.get("sesiones") or []) + (d.get("sesiones_recientes") or [])
             if str(s.get("titulo", "")).startswith(hace + " (firma")}
        if len(q) != 3 or set(q.values()) != {"Ana Prueba"}:
            problemas.append(f"las tres firmas de Ana («Ana», ana@ejemplo.test, «Ana Prueba») salen como {q}, no las tres «Ana Prueba»")
    inf.escenario("Activity covers 28 days (esencial)", problemas)


if __name__ == "__main__":
    flujo.principal("P60", escenarios)
