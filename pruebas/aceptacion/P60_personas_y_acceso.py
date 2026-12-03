#!/usr/bin/env python3
"""P60 · Personas y acceso shows what is declared (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en
la conversación: «Si», con su sí a tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia
«revisa los permisos de <área>», uno de la raíz copia «revisa los permisos»).

- (esencial) Personas y acceso shows what is declared. One row per area of guia.md's table: who answers, who
  collaborates, who reads it and its access. A restricted area the account does not read shows as «Restringida», without
  its details. Under it, the notices of «Quién es quién».

Por paginaCarpeta(D) del bloque «paginas» de vista.html, corrida con node sobre el «D» de P60_solo_quien_administra.py
(cuatro áreas en D.meta.carpeta, una restringida que la cuenta no lee, y dos avisos de «Quién es quién» entre los de
D.meta.fuera), y por el generador sobre una copia de pruebas/tablero/raiz con --cuenta ana@ejemplo.test: la «carpeta» de
meta/estado.json trae las seis áreas de la tabla de guia.md, en orden. Que la página se lea bien de arriba abajo queda
para la verificación.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P60_personas_y_acceso.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_solo_quien_administra import *  # noqa: E402,F401,F403  (el «D» de P60 y lo común)


def escenarios(inf):
    problemas = []
    D = muestra_p60()
    h = carpeta(D, problemas)
    if h is not None:
        orden(problemas, "la página Carpeta", h, H_CARPETA)
        sec = seccion(h, "Personas y acceso")
        filas = dentro(sec, "data-acceso-area")
        slugs = [at.get("data-acceso-area") for at, _ in filas]
        if [x for x in slugs] != [a["slug"] for a in CARPETA_AREAS]:
            problemas.append(f"«Personas y acceso» trae las filas data-acceso-area {slugs}, no "
                             f"{[a['slug'] for a in CARPETA_AREAS]} (una por área, en el orden de la tabla)")
        n_tr = len(re.findall(r"<tr\b[^>]*\bdata-acceso-area=", sec, re.I))
        if filas and n_tr != len(filas):
            problemas.append(f"de las {len(filas)} filas data-acceso-area de «Personas y acceso», {n_tr} son <tr> (tienen que serlo todas)")
        for (at, dent), a in zip(filas, CARPETA_AREAS):
            if at.get("data-acceso-area") != a["slug"]:
                continue
            t = texto(dent)
            if a["detalle"]:
                for que, v in [("quién responde", a["responde"]), ("quién la lee", a["lee"]), ("el acceso", a["acceso"])] + \
                        [("quién colabora", c) for c in a["colabora"]]:
                    if v not in t:
                        problemas.append(f"la fila de «{a['slug']}» no trae {que} («{v}»): «{t[:160]}»")
            else:
                if "Restringida" not in t:
                    problemas.append(f"la fila de «{a['slug']}», restringida y sin leer, no dice «Restringida»: «{t[:160]}»")
                for v in OCULTOS:
                    if v in t:
                        problemas.append(f"la fila de «{a['slug']}», restringida y sin leer, trae su detalle «{v}»")
        for v in OCULTOS:
            if v in h:
                problemas.append(f"la página Carpeta trae «{v}», un detalle del área restringida que la cuenta no lee")
        # los avisos de «Quién es quién», debajo
        avisos = elementos(h, "data-aviso-persona")
        esperados = [f["guia"] for f in FUERA if f.get("personas")]
        if len(avisos) != len(esperados):
            problemas.append(f"la página trae {len(avisos)} elementos data-aviso-persona, no {len(esperados)} (uno por aviso de «Quién es quién»)")
        for g in esperados:
            if not any(g in t for _, t in avisos):
                problemas.append(f"ningún data-aviso-persona trae el aviso «{g}»")
        if any(AVISO_MANT in t for _, t in avisos):
            problemas.append(f"un data-aviso-persona trae «{AVISO_MANT}», que es del mantenimiento")
        if filas and avisos:
            if h.find("data-aviso-persona") < h.find("data-acceso-area"):
                problemas.append("los avisos de «Quién es quién» salen antes que las filas de áreas, no debajo")
            if seccion(h, "Permisos en Drive") and h.find("data-aviso-persona") > h.find("Permisos en Drive"):
                problemas.append("los avisos de «Quién es quién» no están en «Personas y acceso»")
    # el generador: la «carpeta» de quien administra, de la tabla de guia.md
    e, _ = generar(ADMIN, problemas)
    if e is not None:
        c = e.get("carpeta")
        if not isinstance(c, dict):
            problemas.append(f"con --cuenta {ADMIN} meta/estado.json no trae «carpeta» como objeto")
        else:
            areas = c.get("areas")
            if not isinstance(areas, list) or [a.get("slug") for a in areas if isinstance(a, dict)] != AREAS_GUIA:
                problemas.append(f"carpeta.areas no son las seis áreas de guia.md en orden {AREAS_GUIA}: "
                                 f"{json.dumps(areas, ensure_ascii=False)[:200]}")
            else:
                for a in areas:
                    falta = [k for k in ("slug", "nombre", "responde", "colabora", "lee", "acceso", "detalle") if k not in a]
                    if falta:
                        problemas.append(f"carpeta.areas «{a['slug']}» no trae {falta}")
                        continue
                    acceso = "Restringida" if a["slug"] in RESTRINGIDAS_GUIA else "Abierta"
                    if a["acceso"] != acceso:
                        problemas.append(f"carpeta.areas «{a['slug']}» tiene acceso «{a['acceso']}», no «{acceso}»")
                    if not isinstance(a["colabora"], list):
                        problemas.append(f"carpeta.areas «{a['slug']}»: «colabora» no es una lista")
                    if not isinstance(a["detalle"], bool):
                        problemas.append(f"carpeta.areas «{a['slug']}»: «detalle» no es verdadero o falso")
                    elif acceso == "Abierta" and not a["detalle"]:
                        problemas.append(f"carpeta.areas «{a['slug']}», abierta, tiene detalle falso")
                v = areas[0]
                if v.get("responde") != "Ana Prueba":
                    problemas.append(f"carpeta.areas «ventas» responde «{v.get('responde')}», no «Ana Prueba»")
                col = v.get("colabora") if isinstance(v.get("colabora"), list) else []
                if len(col) != 1 or "carla" not in str(col[0]).lower():
                    problemas.append(f"carpeta.areas «ventas» colabora {json.dumps(v.get('colabora'), ensure_ascii=False)}, "
                                     "no la entrada de quien colabora con carla@ejemplo.test")
            nombres = c.get("nombres")
            if not isinstance(nombres, dict):
                problemas.append("carpeta.nombres no es un objeto {cuenta: nombre}")
            else:   # añadido: las dos cuentas que responden por un área llevan su nombre
                for cta, n in (("ana@ejemplo.test", "Ana Prueba"), ("beto@ejemplo.test", "Beto Prueba")):
                    if nombres.get(cta) != n:
                        problemas.append(f"carpeta.nombres[«{cta}»] es {json.dumps(nombres.get(cta), ensure_ascii=False)}, no «{n}»")
    inf.escenario("Personas y acceso shows what is declared (esencial)", problemas)


if __name__ == "__main__":
    flujo.principal("P60", escenarios)
