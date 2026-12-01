#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-30, en el plan).

- The old address is said. Dado a root whose «Cómo conectarte» in `guia.md` gives `TuOpinas/memoria` after «Escribe
  exactamente:» and after `/plugin marketplace add`; Cuando `verificar.sh` runs; Entonces one finding on `guia.md` says
  that «Cómo conectarte» installs from `TuOpinas/memoria` and that the plugin's repository is `decisionbits/plugins`
- The current address says nothing. Dado a «Cómo conectarte» that gives `decisionbits/plugins`, in any case
  (`Decisionbits/Plugins`); Cuando `verificar.sh` runs; Entonces there is no finding about the recipe
- Without a recipe, nothing new. Dado a `guia.md` without «Cómo conectarte», or with one that names no address; Cuando
  `verificar.sh` runs; Entonces there is no finding about the recipe

Por el contrato del encargo (campo 3): se copia la raíz de muestra pruebas/tablero/raiz/ a un directorio temporal, se
pone en su guia.md la sección «## Cómo conectarte» de cada caso (antes de «## Versión del método» si existe, o al
final) y se corre «bash plugins/memoria/verificar.sh <copia>», que sale con 0 o 1 (la muestra trae otros hallazgos).
Cada hallazgo es una línea «  <clase>  <ruta>  (<detalle>)». El de P49 es la línea cuya clase contiene «Cómo
conectarte», con ruta guia.md y cuyo texto contiene la dirección vieja y la del plugin, sin distinguir mayúsculas. «No
hay hallazgo de la receta» es que ninguna línea de la salida contenga «Cómo conectarte». Cómo se lee cada escenario
está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P49_direccion_vieja.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, re, shutil, subprocess, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flujo  # noqa: E402  (solo Informe, Montaje, principal y la carpeta temporal)

RAIZ = pathlib.Path(__file__).resolve().parents[2]
MUESTRA = RAIZ / "pruebas" / "tablero" / "raiz"
VERIFICAR = RAIZ / "plugins" / "memoria" / "verificar.sh"
CLASE = "Cómo conectarte"
VIEJA = "TuOpinas/memoria"
PLUGIN_JSON = RAIZ / "plugins" / "memoria" / ".claude-plugin" / "plugin.json"


def repositorio():
    """«dueño/repositorio» de "repository" de plugin.json: la dirección del plugin sale de ahí, no de esta prueba."""
    if not PLUGIN_JSON.is_file():
        raise flujo.Montaje(f"no está {PLUGIN_JSON.relative_to(RAIZ)}")
    url = json.loads(PLUGIN_JSON.read_text(encoding="utf-8")).get("repository")
    m = re.match(r"^https://github\.com/([^/\s]+/[^/\s]+?)/?$", url or "")
    if not m:
        raise flujo.Montaje(f"«repository» de plugin.json no es https://github.com/<dueño>/<repositorio>: {url!r}")
    return m.group(1)


PLUGIN = repositorio()


def receta(paso3, marketplace):
    """La sección con la forma de la receta que escribe la skill nuevo (campo 5 del encargo)."""
    return ("## Cómo conectarte\n\n"
            "1. Abre Claude Code en la carpeta de la organización.\n"
            "2. Añade el marketplace del plugin.\n"
            f"3. Escribe exactamente: `{paso3}`\n\n"
            f"    /plugin marketplace add {marketplace}\n"
            "    /plugin install memoria@memoria-marketplace\n")


SIN_DIRECCION = ("## Cómo conectarte\n\n"
                 "Pide a quien administra la carpeta que te dé acceso y que te diga cómo instalar el plugin.\n")


def verificar(seccion):
    """Copia la muestra, pone la sección en su guia.md (None: sin sección) y corre verificar.sh. Devuelve (rc, salida)."""
    if not MUESTRA.is_dir() or not (MUESTRA / "guia.md").is_file():
        raise flujo.Montaje(f"no está la raíz de muestra {MUESTRA.relative_to(RAIZ)} con su guia.md")
    if not shutil.which("bash"):
        raise flujo.Montaje("no hay bash")
    copia = flujo._tmp("raiz", carpeta=True) / "raiz"
    shutil.copytree(MUESTRA, copia)
    guia = copia / "guia.md"
    texto = guia.read_text(encoding="utf-8")
    if re.search(r"^##\s+Cómo conectarte", texto, re.M):
        raise flujo.Montaje("la guia.md de la muestra ya trae «## Cómo conectarte»: estas pruebas ponen la suya")
    if seccion is not None:
        m = re.search(r"^## Versión del método", texto, re.M)
        if m:
            texto = texto[:m.start()] + seccion + "\n" + texto[m.start():]
        else:
            texto = texto.rstrip("\n") + "\n\n" + seccion
        guia.write_text(texto, encoding="utf-8")
    r = subprocess.run(["bash", str(VERIFICAR), str(copia)], cwd=RAIZ, capture_output=True, text=True,
                       errors="replace", stdin=subprocess.DEVNULL, timeout=240)
    return r.returncode, r.stdout + r.stderr


def de_la_receta(salida):
    return [l for l in salida.splitlines() if CLASE in l]


def hallazgos_de_la_receta(salida):
    """Las líneas de hallazgo («  <clase>  <ruta>  (<detalle>)») que nombran la receta, antes de la primera «Nota:»."""
    antes = salida.split("\nNota:", 1)[0]
    return [l for l in antes.splitlines() if l.startswith("  ") and CLASE in l]


def sale_bien(problemas, que, rc, salida):
    if rc not in (0, 1):
        ultimas = " | ".join(l.strip() for l in salida.splitlines() if l.strip())[-300:]
        problemas.append(f"{que}: verificar.sh salió con {rc}, no con 0 o 1 ({ultimas})")
        return False
    if "Traceback" in salida or not ("hallazgos:" in salida or "cumple el contrato" in salida):
        ultimas = " | ".join(l.strip() for l in salida.splitlines() if l.strip())[-300:]
        problemas.append(f"{que}: verificar.sh no terminó su revisión ({ultimas})")
        return False
    return True


def sin_hallazgo(problemas, que, seccion):
    rc, salida = verificar(seccion)
    if sale_bien(problemas, que, rc, salida):
        for l in de_la_receta(salida):
            problemas.append(f"{que}: hay una línea sobre la receta: {l.strip()[:200]}")


def con_hallazgo(problemas, que, seccion, vieja):
    """Exactamente un hallazgo «Cómo conectarte» sobre guia.md, que nombra la dirección vieja y la del plugin."""
    rc, salida = verificar(seccion)
    if not sale_bien(problemas, que, rc, salida):
        return
    lineas = hallazgos_de_la_receta(salida)
    if not lineas:
        problemas.append(f"{que}: ninguna línea de la salida de verificar.sh contiene «{CLASE}»")
        return
    if len(lineas) > 1:
        problemas.append(f"{que}: {len(lineas)} líneas contienen «{CLASE}», no una: "
                         + " | ".join(l.strip()[:120] for l in lineas))
    l = lineas[0]
    partes = re.split(r"\s{2,}", l.strip(), maxsplit=2)
    if len(partes) < 2 or CLASE not in partes[0]:
        problemas.append(f"{que}: la línea no es un hallazgo «  <clase>  <ruta>  (<detalle>)» con «{CLASE}» en la "
                         f"clase: {l.strip()[:200]}")
        return
    if partes[1] != "guia.md":
        problemas.append(f"{que}: el hallazgo es sobre «{partes[1]}», no sobre guia.md: {l.strip()[:200]}")
    for d in (vieja, PLUGIN):
        if d.lower() not in l.lower():
            problemas.append(f"{que}: el hallazgo no dice «{d}»: {l.strip()[:200]}")


def escenarios(inf):
    # 1 · TuOpinas/memoria tras «Escribe exactamente:» y tras «/plugin marketplace add»: un hallazgo sobre guia.md que
    #     dice las dos direcciones
    problemas = []
    con_hallazgo(problemas, "con TuOpinas/memoria en los dos sitios", receta(VIEJA, VIEJA), VIEJA)
    inf.escenario("The old address is said", problemas)

    # 2 · decisionbits/plugins, y Decisionbits/Plugins: ningún hallazgo de la receta. Añadido: con la vieja, el hallazgo
    #     sale (sin esto la fila pasaría hoy, que no hay hallazgo de la receta con ninguna dirección)
    problemas = []
    sin_hallazgo(problemas, "con decisionbits/plugins", receta(PLUGIN, PLUGIN))
    sin_hallazgo(problemas, "con Decisionbits/Plugins", receta("Decisionbits/Plugins", "Decisionbits/Plugins"))
    con_hallazgo(problemas, "control: con TuOpinas/memoria", receta(VIEJA, VIEJA), VIEJA)
    inf.escenario("The current address says nothing", problemas)

    # 3 · guia.md sin «Cómo conectarte», y con la sección sin ninguna dirección: ningún hallazgo de la receta. Añadido:
    #     el mismo control que en el 2
    problemas = []
    sin_hallazgo(problemas, "sin «Cómo conectarte»", None)
    sin_hallazgo(problemas, "con «Cómo conectarte» sin dirección", SIN_DIRECCION)
    con_hallazgo(problemas, "control: con TuOpinas/memoria", receta(VIEJA, VIEJA), VIEJA)
    inf.escenario("Without a recipe, nothing new", problemas)


if __name__ == "__main__":
    flujo.principal("P49", escenarios)
