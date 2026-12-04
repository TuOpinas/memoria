#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-11-30, en el plan).

- One address in one place. Dado the repository in the plugin's `plugin.json`; Cuando the tests run; Entonces the
  address `verify.sh` compares with is the same, so moving the repository again changes both or fails

Por el contrato del encargo (campo 3): plugins/decisionbits-local/verify.sh tiene exactamente una línea
«REPO_PLUGIN = "<dueño>/<repositorio>"», y su valor es igual, sin distinguir mayúsculas, al final de la ruta de
"repository" de plugins/decisionbits-local/.claude-plugin/plugin.json («https://github.com/<dueño>/<repositorio>»). De verify.sh
solo se busca esa línea. Cómo se lee el escenario está en RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P49_one_address.py (0 pasa, 1 falla, 2 no se montó).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (solo Informe, Montaje y principal)

RAIZ = pathlib.Path(__file__).resolve().parents[2]
VERIFICAR = RAIZ / "plugins" / "decisionbits-local" / "verify.sh"
PLUGIN_JSON = RAIZ / "plugins" / "decisionbits-local" / ".claude-plugin" / "plugin.json"
LINEA = re.compile(r'^\s*REPO_PLUGIN = "([^"/\s]+/[^"/\s]+)"\s*(#.*)?$')


def repositorio():
    """«dueño/repositorio» de "repository" de plugin.json; si no se puede leer, la prueba no se monta."""
    if not PLUGIN_JSON.is_file():
        raise flow.Montaje(f"no está {PLUGIN_JSON.relative_to(RAIZ)}")
    url = json.loads(PLUGIN_JSON.read_text(encoding="utf-8")).get("repository")
    m = re.match(r"^https://github\.com/([^/\s]+/[^/\s]+?)/?$", url or "")
    if not m:
        raise flow.Montaje(f"«repository» de plugin.json no es https://github.com/<dueño>/<repositorio>: {url!r}")
    return m.group(1)


def escenarios(inf):
    # 4 · Exactamente una línea REPO_PLUGIN = "<dueño>/<repositorio>" en verify.sh, con el valor del repositorio de
    #     plugin.json, sin distinguir mayúsculas
    problemas = []
    esperado = repositorio()
    if not VERIFICAR.is_file():
        problemas.append(f"no está {VERIFICAR.relative_to(RAIZ)}")
    else:
        lineas = VERIFICAR.read_text(encoding="utf-8").splitlines()
        con_nombre = [l for l in lineas if "REPO_PLUGIN" in l]
        asignan = [m.group(1) for l in lineas for m in [LINEA.match(l)] if m]
        if not asignan:
            problemas.append("verify.sh no tiene ninguna línea «REPO_PLUGIN = \"<dueño>/<repositorio>\"»"
                             + (f" (las que nombran REPO_PLUGIN: {' | '.join(l.strip()[:80] for l in con_nombre)})"
                                if con_nombre else ""))
        elif len(asignan) > 1:
            problemas.append(f"verify.sh tiene {len(asignan)} líneas «REPO_PLUGIN = …», no una: {', '.join(asignan)}")
        else:
            if asignan[0].lower() != esperado.lower():
                problemas.append(f"REPO_PLUGIN de verify.sh es «{asignan[0]}» y el repositorio de plugin.json es "
                                 f"«{esperado}»")
    inf.escenario("One address in one place", problemas)


if __name__ == "__main__":
    flow.principal("P49", escenarios)
