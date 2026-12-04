#!/usr/bin/env python3
"""P61 · Data model and architecture as pages (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) Data model and architecture as pages. When the `development` skill generates the architecture, it writes
  the data model and the architecture as one HTML page each, beside `arquitectura.md`, and the board links them like a
  prototype. A sync that does not regenerate the architecture does not touch them.

Por drawings.py de la skill development (python3 -I plugins/decisionbits-local/skills/development/drawings.py <raíz> <área/proyecto>,
y con --datos) sobre la raíz de muestra de P05_readers.py en una carpeta, y por el generador del tablero corrido después
sobre esa misma raíz: lo que escribe en desarrollo/ventas--portal.json y si toca las dos páginas. Que los dibujos se vean
bien queda para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P61_drawings_as_pages.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (lo común de P61)
import json, re  # noqa: E402

ENTIDADES = list(P05.ENTIDADES)
DE_ARQUITECTURA = list(P05.COMPONENTES) + list(P05.INFRAESTRUCTURA)
PROTOS_DIBUJO = [{"nombre": "Modelo de datos", "ruta": PAGINA_DATOS}, {"nombre": "Arquitectura", "ruta": PAGINA_ARQ}]


def datos_embebidos(html_texto):
    """El JSON de <script type="application/json" id="datos">…</script>, o None."""
    m = re.search(r"""<script\b(?=[^>]*\btype\s*=\s*["']application/json["'])(?=[^>]*\bid\s*=\s*["']datos["'])[^>]*>"""
                  r"(.*?)</script\s*>", html_texto, re.S | re.I)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError:
        return None


def nombra(datos, nombres):
    """Los nombres que no aparecen como valor de texto en los datos."""
    textos = set()

    def anda(x):
        if isinstance(x, dict):
            for v in x.values():
                anda(v)
        elif isinstance(x, list):
            for v in x:
                anda(v)
        elif isinstance(x, str):
            textos.add(x)
    anda(datos)
    return [n for n in nombres if n not in textos]


def revisa_paginas(r, problemas, donde):
    """Las dos páginas que dejó drawings.py en la raíz r: existen y llevan sus datos con lo de la muestra."""
    for ruta, nombres, que in ((PAGINA_DATOS, ENTIDADES, "las entidades"), (PAGINA_ARQ, DE_ARQUITECTURA,
                                                                           "los componentes y la infraestructura")):
        p = r / ruta
        if not p.is_file():
            problemas.append(f"{donde}: drawings.py no escribió {ruta}")
            continue
        d = datos_embebidos(p.read_text(encoding="utf-8", errors="replace"))
        if d is None:
            problemas.append(f"{donde}: {ruta} no lleva sus datos en un <script type=\"application/json\" id=\"datos\"> que se pueda leer")
            continue
        faltan = nombra(d, nombres)
        if faltan:
            problemas.append(f"{donde}: los datos de {ruta} no nombran {que} {faltan}")


def escenarios(inf):
    problemas = []
    if hay_dibujos(problemas):
        # 1 · con las tablas en el diseño (como en la muestra): las dos páginas junto a arquitectura.md
        r = raiz()
        rc, out, err = dibujos(r)
        if rc != 0:
            problemas.append(f"drawings.py sobre ventas/portal salió con {rc}, no con 0: {ultimas(out + err)}")
        else:
            for nombre in ("modelo-de-datos.html", "arquitectura.html"):
                if nombre not in out:
                    problemas.append(f"drawings.py no dice la ruta de {nombre}: «{ultimas(out)}»")
            revisa_paginas(r, problemas, "con las tablas en el diseño")
            # el tablero las enlaza como un prototipo, y la sincronización no las toca
            antes = {k: v for k, v in foto(r).items() if k in (PAGINA_DATOS, PAGINA_ARQ)}
            d = datos_de_desarrollo(*generar_en(r), problemas)
            if d is not None:
                protos = P05.saca(d, "prototipos")
                for esperado in PROTOS_DIBUJO:
                    if not isinstance(protos, list) or esperado not in protos:
                        problemas.append(f"tras drawings.py, prototipos es {json.dumps(protos, ensure_ascii=False)[:200]}, "
                                         f"sin {json.dumps(esperado, ensure_ascii=False)}")
            despues = {k: v for k, v in foto(r).items() if k in (PAGINA_DATOS, PAGINA_ARQ)}
            for ruta in antes:
                if ruta not in despues:
                    problemas.append(f"la sincronización borró {ruta}")
                elif despues[ruta][0] != antes[ruta][0]:
                    problemas.append(f"la sincronización cambió el contenido de {ruta}")
                elif despues[ruta][1] != antes[ruta][1]:
                    problemas.append(f"la sincronización volvió a escribir {ruta} (cambió su fecha de modificación)")
        # 2 · añadido: con las tablas en arquitectura.md y no en el diseño, lo mismo
        r = raiz(sin_tablas_tecnicas(), {ARQUITECTURA: arquitectura_md()})
        rc, out, err = dibujos(r)
        if rc != 0:
            problemas.append(f"con las tablas en arquitectura.md, drawings.py salió con {rc}, no con 0: {ultimas(out + err)}")
        else:
            revisa_paginas(r, problemas, "con las tablas en arquitectura.md")
        # 3 · --datos: imprime el JSON de las dos páginas y no escribe nada
        r = raiz()
        antes = foto(r)
        rc, out, err = dibujos(r, PORTAL, "--datos")
        if rc != 0:
            problemas.append(f"drawings.py --datos salió con {rc}, no con 0: {ultimas(out + err)}")
        else:
            try:
                j = json.loads(out)
            except ValueError:
                j = None
                problemas.append(f"drawings.py --datos no imprime un JSON: «{out.strip()[:120]}»")
            if j is not None:
                if not isinstance(j, dict) or sorted(j) != ["arquitectura", "modelo-de-datos"]:
                    problemas.append(f"drawings.py --datos imprime las claves {sorted(j) if isinstance(j, dict) else type(j).__name__}, "
                                     "no [arquitectura, modelo-de-datos]")
                else:
                    if nombra(j["modelo-de-datos"], ENTIDADES):
                        problemas.append(f"--datos: «modelo-de-datos» no nombra {nombra(j['modelo-de-datos'], ENTIDADES)}")
                    if nombra(j["arquitectura"], DE_ARQUITECTURA):
                        problemas.append(f"--datos: «arquitectura» no nombra {nombra(j['arquitectura'], DE_ARQUITECTURA)}")
        if foto(r) != antes:
            problemas.append("drawings.py --datos escribió o cambió archivos de la raíz")
        # 4 · los casos de error: sin «Desarrollo» o sin tablas técnicas, sale con 2 y no escribe nada
        for r, proyecto, que in ((raiz(), "ventas/campana", "un proyecto sin la sección «Desarrollo»"),
                                 (raiz(sin_tablas_tecnicas()), PORTAL, "un diseño sin tablas técnicas")):
            antes = foto(r)
            rc, out, err = dibujos(r, proyecto)
            if rc != 2:
                problemas.append(f"con {que}, drawings.py salió con {rc}, no con 2: {ultimas(out + err)}")
            if foto(r) != antes:
                problemas.append(f"con {que}, drawings.py escribió o cambió archivos de la raíz")
    inf.escenario("Data model and architecture as pages (esencial)", problemas)
    problemas = []
    if hay_dibujos(problemas):
        # verificación de la candidata de F13: con el proyecto ya en ventas/_ARCHIVO/portal, las páginas van junto a su
        # arquitectura.md de ahí, y no empiezan una carpeta suelta ventas/portal/ (que lo dejaría en dos sitios)
        r = raiz()
        (r / "ventas" / "_ARCHIVO").mkdir(exist_ok=True)
        (r / PORTAL).rename(r / "ventas" / "_ARCHIVO" / "portal")
        rc, out, err = dibujos(r)
        if rc != 0:
            problemas.append(f"con ventas/portal en _ARCHIVO, drawings.py salió con {rc}, no con 0: {ultimas(out + err)}")
        if (r / PORTAL).exists():
            problemas.append("con ventas/portal en _ARCHIVO, drawings.py creó la carpeta suelta ventas/portal/")
        for ruta in (PAGINA_DATOS, PAGINA_ARQ):
            archivada = ruta.replace("ventas/portal/", "ventas/_ARCHIVO/portal/", 1)
            if rc == 0 and not (r / archivada).is_file():
                problemas.append(f"con ventas/portal en _ARCHIVO, drawings.py no escribió {archivada}")
    inf.escenario("Verification of F13's candidate: an archived project's pages go beside its architecture", problemas)


if __name__ == "__main__":
    flow.principal("P61", escenarios)
