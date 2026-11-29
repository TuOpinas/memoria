#!/usr/bin/env python3
"""P43 · A release without the yes is said (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-28, en el plan).

- A release without «Aprobó:» that contains a piece. Dado «Paso a Prod: release de GitHub» and a published release with
  no «Aprobó:» line that contains P01's merge commit, Cuando the follow-up runs, Entonces point 6 says that release
  published P01 without the yes and who published it, and P01 stays `unida`.
- A line «Aprobó:» that is not a yes counts as none. Dado the same release whose body says «Aprobó: pendiente», Cuando
  the follow-up runs, Entonces it is said in the same way, as a step to Prod without the yes.
- A later release with the yes delivers it, and the earlier one is still said. Dado that release and a later one with
  «Aprobó: Ana Pérez, 2026-11-25» that also contains P01's commit, Cuando the follow-up runs, Entonces P01 is
  `entregada` with Ana Pérez's yes, and point 6 still names the earlier release as a step to Prod without the yes.
- Where Prod is not a release, nothing is said. Dado «Paso a Prod» that is not a release, Cuando the follow-up runs,
  Entonces no release is read and point 6 names no step to Prod without the yes.

Por el contrato del encargo (campo 3, decisión #2026-11-27-15): «el seguimiento corre» es recoger_github.py con el `gh`
falso de P06_seguimiento_por_script.py y, sobre su salida, seguimiento.py --json contra la raíz de muestra de P05. La
prueba mira «sin_si» y «piezas» del JSON: «sin_si» es la lista de releases publicados sin un sí válido que contienen el
commit de unión de alguna pieza, cada uno {"repo", "etiqueta", "piezas", "publico"}, con en «piezas» solo las que ningún
release anterior con sí entregó (decisión de Juanjo Jiménez-Alfaro). Y, con --guardar, que en la entrada guardada, entre
la línea que empieza por «6. Pasos a Prod» y la siguiente que empieza por «7.», salen la etiqueta y el login de quien publicó cada release sin
sí: solo esos identificadores (decisión de Juanjo Jiménez-Alfaro); cómo se lee la línea queda para la verificación.
Cómo se lee cada escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P43_release_sin_si.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P06_seguimiento_por_script import (flujo, REPOSITORIO, PROYECTO_MD, PASO_UNIR, SEGUIMIENTO,  # noqa: E402
                                        github, pr, seguimiento, estados_son, entrada_de_hoy, hoy, es)

P01_SHA, P02_SHA = "a" * 40, "b" * 40
QUIEN_PUBLICA = "luis"
OTRA_QUE_PUBLICA = "marta"


def prs():
    """P01 unida el 22 (su commit es el que contienen los releases) y P02 unida el 18, que ningún release contiene."""
    return [pr(21, "P01 · Lista de productos", "2026-11-22T10:00:00Z", sha=P01_SHA),
            pr(20, "P02 · Precios", "2026-11-18T10:00:00Z", ["src/precios.py"], sha=P02_SHA)]


def release(etiqueta, cuerpo, publicado, sha, autor=QUIEN_PUBLICA, borrador=False):
    """Un release como lo da GitHub, con quien lo publicó en «author»."""
    return {"tag_name": etiqueta, "name": etiqueta.lstrip("v"), "body": cuerpo, "draft": borrador,
            "published_at": None if borrador else publicado, "created_at": publicado, "target_commitish": "main",
            "author": {"login": autor, "type": "User"}, "sha": sha}


V100_SHA, V110_SHA, BORRADOR_SHA, V090_SHA, V101_SHA = "1" * 40, "2" * 40, "3" * 40, "4" * 40, "6" * 40
SIN_SI_V100 = {"repo": REPOSITORIO, "etiqueta": "v1.0.0", "piezas": ["P01"], "publico": QUIEN_PUBLICA}


def v100(cuerpo):
    return release("v1.0.0", cuerpo, "2026-11-23T12:00:00Z", V100_SHA)


def sin_si(problemas, j):
    """«sin_si» del JSON, cada elemento con sus cuatro claves (las demás no se miran); None si no está o no es lista."""
    if j is None:
        return None
    if "sin_si" not in j:
        problemas.append("el JSON de seguimiento.py --json no trae «sin_si»")
        return None
    s = j["sin_si"]
    if not isinstance(s, list):
        problemas.append(f"«sin_si» del JSON es {json.dumps(s, ensure_ascii=False)[:160]}, no una lista")
        return None
    return [{k: x.get(k) for k in ("repo", "etiqueta", "piezas", "publico")} if isinstance(x, dict) else x for x in s]


def es_lista(problemas, que, vista, esperada):
    """es() de P06, si la lista llegó (si no, el porqué ya está en problemas)."""
    if vista is not None:
        es(problemas, que, vista, esperada)


def punto6(problemas, r, rc, que):
    """Las líneas de la entrada de hoy del seguimiento guardado desde la que empieza por «6. Pasos a Prod» hasta la
    siguiente que empieza por «7.» (sin ella); None, con el porqué, si no hay entrada o no están las dos líneas."""
    if rc is None:
        return None
    entrada = entrada_de_hoy((r / SEGUIMIENTO).read_text(encoding="utf-8"))
    if not entrada.strip():
        problemas.append(f"{que}: el seguimiento guardado no tiene la entrada de hoy ({hoy()})")
        return None
    lineas = entrada.splitlines()
    i6 = [i for i, l in enumerate(lineas) if l.lstrip().startswith("6. Pasos a Prod")]
    i7 = [i for i in range(i6[0] + 1, len(lineas)) if lineas[i].lstrip().startswith("7.")] if i6 else []
    if not i7:
        problemas.append(f"{que}: la entrada guardada de hoy no tiene una línea que empieza por «6. Pasos a Prod» y "
                         "después otra por «7.»")
        return None
    return "\n".join(lineas[i6[0]:i7[0]])


def nombra(problemas, que, texto, si=(), no=()):
    """En el punto 6 guardado salen los identificadores de «si» y no sale ninguno de «no»."""
    if texto is None:
        return
    for x in si:
        if x not in texto:
            problemas.append(f"{que}: el punto 6 de la entrada guardada no nombra «{x}»: {texto.strip()[:300]!r}")
    for x in no:
        if x in texto:
            problemas.append(f"{que}: el punto 6 de la entrada guardada nombra «{x}», y no debe: {texto.strip()[:300]!r}")


def escenarios(inf):
    # 1 · Un release publicado sin «Aprobó:» que contiene el commit de P01: «sin_si» lo nombra, con sus piezas y quién
    #     lo publicó, y P01 sigue «unida». Añadido: un borrador sin «Aprobó:» que también contiene P01 no se nombra (no
    #     está publicado), y P02, unida y en ningún release, no sale en «piezas» del release. Añadido: un release
    #     publicado sin «Aprobó:» que no contiene ningún commit (v0.9.0) no se nombra. Añadido: con --guardar, el
    #     punto 6 nombra v1.0.0 y luis, y no los otros dos
    problemas = []
    gh = github(prs(), releases=[release("v1.1.0-rc", "Borrador.", "2026-11-24T12:00:00Z", BORRADOR_SHA, borrador=True),
                                 v100("Catálogo de productos."),
                                 release("v0.9.0", "Ajustes.", "2026-11-20T12:00:00Z", V090_SHA)],
                contiene={"v1.0.0": [P01_SHA], "v1.1.0-rc": [P01_SHA], "v0.9.0": []})
    r, _, rc, j = seguimiento(problemas, gh, guardar=True)
    es_lista(problemas, "«sin_si» con un release sin «Aprobó:»", sin_si(problemas, j), [SIN_SI_V100])
    if j is not None:
        estados_son(problemas, "«piezas» del JSON", j.get("piezas"), {"P01": "unida", "P02": "unida"})
    nombra(problemas, "con un release sin «Aprobó:»", punto6(problemas, r, rc, "con un release sin «Aprobó:»"),
           si=("v1.0.0", QUIEN_PUBLICA), no=("v1.1.0-rc", "v0.9.0"))
    inf.escenario("A release without «Aprobó:» that contains a piece", problemas)

    # 2 · El mismo release con «Aprobó: pendiente»: se dice igual. Añadido: con «Aprobó: Ana Pérez, 2026-11-25, en el
    #     plan» (la aprobación de los escenarios, no el sí del paso a Prod), también. Añadido: con --guardar, el punto 6
    #     nombra v1.0.0 y luis
    problemas = []
    for cuerpo in ("Catálogo de productos.\n\nAprobó: pendiente\n",
                   "Catálogo de productos.\n\nAprobó: Ana Pérez, 2026-11-25, en el plan\n"):
        gh = github(prs(), releases=[v100(cuerpo)], contiene={"v1.0.0": [P01_SHA]})
        r, _, rc, j = seguimiento(problemas, gh, guardar=True)
        linea = cuerpo.strip().splitlines()[-1]
        es_lista(problemas, f"«sin_si» con un release cuyo cuerpo dice «{linea}»", sin_si(problemas, j), [SIN_SI_V100])
        if j is not None:
            estados_son(problemas, f"«piezas» del JSON con «{linea}»", j.get("piezas"), {"P01": "unida"})
        que = f"con «{linea}»"
        nombra(problemas, que, punto6(problemas, r, rc, que), si=("v1.0.0", QUIEN_PUBLICA))
    inf.escenario("A line «Aprobó:» that is not a yes counts as none", problemas)

    # 3 · Ese release y uno posterior con «Aprobó: Ana Pérez, 2026-11-25» que también contiene P01: P01 «entregada», el
    #     sí de Ana Pérez en la entrada guardada, y «sin_si» sigue nombrando solo el anterior. Añadido: el punto 6
    #     guardado nombra v1.0.0 y luis. Añadido (decisión de Juanjo Jiménez-Alfaro): al revés, v1.0.0 con
    #     sí y después v1.0.1 sin sí, los dos con P01: P01 «entregada» y «sin_si» vacía (a v1.0.1 no le queda ninguna
    #     pieza que no hubiera entregado un release anterior con sí), y el punto 6 no nombra v1.0.1. Añadido: v1.0.0 con
    #     sí con P01 y después v1.0.1 sin sí, publicado por marta, con P01 y P02: P01 «entregada», P02 «unida», «sin_si»
    #     nombra v1.0.1 solo con P02, y el punto 6 nombra v1.0.1 y marta
    problemas = []
    gh = github(prs(), releases=[release("v1.1.0", "Catálogo y precios.\n\nAprobó: Ana Pérez, 2026-11-25\n",
                                         "2026-11-25T12:00:00Z", V110_SHA, autor="ana"),
                                 v100("Catálogo de productos.")],
                contiene={"v1.0.0": [P01_SHA], "v1.1.0": [P01_SHA]})
    r, _, rc, j = seguimiento(problemas, gh, guardar=True)
    es_lista(problemas, "«sin_si» con el release sin sí y otro posterior con sí", sin_si(problemas, j), [SIN_SI_V100])
    if j is not None:
        estados_son(problemas, "«piezas» del JSON", j.get("piezas"), {"P01": "entregada", "P02": "unida"})
    if rc is not None:
        if rc != 0:
            problemas.append(f"con todo leído, seguimiento.py --guardar salió con {rc}, no con 0")
        entrada = entrada_de_hoy((r / SEGUIMIENTO).read_text(encoding="utf-8"))
        if not entrada.strip():
            problemas.append(f"el seguimiento guardado no tiene la entrada de hoy ({hoy()})")
        elif not [l for l in entrada.splitlines() if "Ana Pérez" in l and "2026-11-25" in l]:
            problemas.append("ninguna línea de la entrada guardada dice que Ana Pérez dio el sí el 2026-11-25")
    que = "con el release sin sí y otro posterior con sí"
    nombra(problemas, que, punto6(problemas, r, rc, que), si=("v1.0.0", QUIEN_PUBLICA))
    gh = github(prs(), releases=[release("v1.0.1", "Arreglo del catálogo.", "2026-11-25T12:00:00Z", V101_SHA),
                                 v100("Catálogo de productos.\n\nAprobó: Ana Pérez, 2026-11-23\n")],
                contiene={"v1.0.0": [P01_SHA], "v1.0.1": [P01_SHA]})
    r, _, rc, j = seguimiento(problemas, gh, guardar=True)
    que = "con v1.0.0 con sí y después v1.0.1 sin sí, los dos con P01"
    es_lista(problemas, f"«sin_si» {que}", sin_si(problemas, j), [])
    if j is not None:
        estados_son(problemas, f"«piezas» del JSON {que}", j.get("piezas"), {"P01": "entregada"})
    nombra(problemas, que, punto6(problemas, r, rc, que), no=("v1.0.1",))
    gh = github(prs(), releases=[release("v1.0.1", "Catálogo y precios.", "2026-11-25T12:00:00Z", V101_SHA,
                                         autor=OTRA_QUE_PUBLICA),
                                 v100("Catálogo de productos.\n\nAprobó: Ana Pérez, 2026-11-23\n")],
                contiene={"v1.0.0": [P01_SHA], "v1.0.1": [P01_SHA, P02_SHA]})
    r, _, rc, j = seguimiento(problemas, gh, guardar=True)
    que = "con v1.0.0 con sí y P01 y después v1.0.1 sin sí con P01 y P02"
    es_lista(problemas, f"«sin_si» {que}", sin_si(problemas, j),
             [{"repo": REPOSITORIO, "etiqueta": "v1.0.1", "piezas": ["P02"], "publico": OTRA_QUE_PUBLICA}])
    if j is not None:
        estados_son(problemas, f"«piezas» del JSON {que}", j.get("piezas"), {"P01": "entregada", "P02": "unida"})
    nombra(problemas, que, punto6(problemas, r, rc, que), si=("v1.0.1", OTRA_QUE_PUBLICA))
    inf.escenario("A later release with the yes delivers it, and the earlier one is still said", problemas)

    # 4 · «Paso a Prod» que no es un release (unir el pull request de versión), con el mismo release sin «Aprobó:» en
    #     GitHub y el commit de P01 dentro: «sin_si» vacía. El pull request de versión lleva su sí, para que no haya
    #     ningún paso a Prod sin sí que decir (con este «Paso a Prod», unir sin sí es un paso así, y lo dice P06).
    #     Añadido: P01 «entregada», por el sí de su pull request de versión, no por el release. Añadido: con --guardar,
    #     el punto 6 no nombra v1.0.0. La prueba usa la versión más fuerte de «no release is read»: aunque lleguen
    #     releases, no se usan
    problemas = []
    version = [pr(31, "P01 · 1.2.0", "2026-11-22T10:00:00Z", sha=P01_SHA,
                  cuerpo="Lista de productos.\n\nAprobó: Ana Pérez, 2026-11-21\n")]
    gh = github(version, releases=[v100("Catálogo de productos.")], contiene={"v1.0.0": [P01_SHA]})
    r, _, rc, j = seguimiento(problemas, gh, [(PROYECTO_MD, "Paso a Prod: release de GitHub", PASO_UNIR)], guardar=True)
    es_lista(problemas, "«sin_si» con «Paso a Prod» que no es un release", sin_si(problemas, j), [])
    if j is not None:
        estados_son(problemas, "«piezas» del JSON", j.get("piezas"), {"P01": "entregada"})
    que = "con «Paso a Prod» que no es un release"
    nombra(problemas, que, punto6(problemas, r, rc, que), no=("v1.0.0",))
    inf.escenario("Where Prod is not a release, nothing is said", problemas)


if __name__ == "__main__":
    flujo.principal("P43", escenarios)
