#!/usr/bin/env python3
"""P60 · Permisos en Drive shows the last check (esencial) (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02, en la
conversación: «Si», con su sí a tomar la ruta de cada línea de permisos de su «de quién»: un cambio de un área copia
«revisa los permisos de <área>», uno de la raíz copia «revisa los permisos»).

- (esencial) Permisos en Drive shows the last check. With meta/permisos in the base: its date, each change on one line
  with whose it is, and «Arreglar con Claude», which copies «revisa los permisos de <ruta>»; under them, what to check.
  Without meta/permisos: it says there is no check yet and offers to copy «revisa los permisos». The page never reads
  Drive by itself.

Por paginaCarpeta(D) del bloque «paginas» de view.html, corrida con node sobre el «D» de P60_only_the_administrator.py:
con D.permisos (lo que imprime permissions.py --tablero, con «revisado»: tres cambios, uno de ventas/, uno de operacion/ y
uno de quien administra, y dos cosas por comprobar) y con D.permisos null. Que la página no lee Drive se mira en
view.html como texto (ninguna API de Google Drive) y en el bloque «paginas» (ningún fetch). Que «Arreglar con Claude»
copie de verdad al pulsarlo queda para la verificación.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P60_permissions_in_drive.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403

ARREGLAR = "Arreglar con Claude"
DRIVE = [("googleapis.com", r"googleapis\.com"), ("drive.google", r"drive\.google"), ("gapi", r"\bgapi\b")]


def escenarios(inf):
    problemas = []
    # con meta/permisos
    h = carpeta(muestra_p60(), problemas)
    if h is not None:
        sec = seccion(h, "Permisos en Drive")
        if not sec:
            problemas.append("la página Carpeta no trae la sección «Permisos en Drive»")
        rev = [at.get("data-revisado") for at, _ in elementos(h, "data-revisado")]
        if rev != [REVISADO]:
            problemas.append(f"la página trae data-revisado {rev}, no uno con la fecha del último chequeo ({REVISADO})")
        lineas = dentro(sec, "data-permiso")
        if len(lineas) != len(PERMISOS["cambios"]):
            problemas.append(f"«Permisos en Drive» trae {len(lineas)} elementos data-permiso, no uno por cambio ({len(PERMISOS['cambios'])})")
        else:
            for (at, dent), cambio, de, copia in zip(lineas, PERMISOS["cambios"], PERMISOS["de_quien"], COPIAS):
                t = texto(dent)
                if cambio not in t:
                    problemas.append(f"la línea data-permiso «{cambio}» no trae su texto: «{t[:160]}»")
                if de not in t:
                    problemas.append(f"la línea data-permiso «{cambio}» no dice de quién es («{de}»): «{t[:160]}»")
                botones = [(a, x) for a, x in elementos(dent, "data-copia") if ARREGLAR in x]
                if len(botones) != 1:
                    problemas.append(f"la línea data-permiso «{cambio}» trae {len(botones)} botones «{ARREGLAR}» (tiene que traer uno)")
                elif botones[0][0].get("data-copia") != copia:
                    problemas.append(f"«{ARREGLAR}» de «{cambio}» ({de}) copia «{botones[0][0].get('data-copia')}», no «{copia}»")
        comp = elementos(sec, "data-comprobar")
        if len(comp) != len(PERMISOS["comprobar"]):
            problemas.append(f"«Permisos en Drive» trae {len(comp)} elementos data-comprobar, no uno por cosa a comprobar ({len(PERMISOS['comprobar'])})")
        for c in PERMISOS["comprobar"]:
            if not any(c in t for _, t in comp):
                problemas.append(f"ningún data-comprobar trae «{c}»")
        if lineas and comp and sec.find("data-comprobar") < sec.find("data-permiso"):
            problemas.append("lo que hay que comprobar sale antes que los cambios, no debajo")
    # sin meta/permisos
    h = carpeta(muestra_p60(permisos=False), problemas)
    if h is not None:
        sec = seccion(h, "Permisos en Drive")
        if not sec:
            problemas.append("sin meta/permisos, la página Carpeta no trae la sección «Permisos en Drive»")
        if elementos(h, "data-permiso"):
            problemas.append("sin meta/permisos, la página trae elementos data-permiso")
        if elementos(h, "data-revisado"):
            problemas.append("sin meta/permisos, la página trae data-revisado")
        copias = [at.get("data-copia") for at, _ in elementos(sec, "data-copia")]
        if "revisa los permisos" not in copias:
            problemas.append(f"sin meta/permisos, «Permisos en Drive» no ofrece copiar «revisa los permisos» (sus data-copia: {copias})")
    # la página no lee Drive por su cuenta
    t = pagina_texto()
    for que, patron in DRIVE:
        m = re.search(patron, t)
        if m:
            problemas.append(f"view.html nombra una API de Google Drive, «{que}»: «{t[max(0, m.start() - 30):m.end() + 30]}»")
    b = bloque(problemas, "paginaCarpeta")
    if b is not None and re.search(r"\bfetch\s*\(", b):
        problemas.append("el bloque «paginas» llama a fetch")
    inf.escenario("Permisos en Drive shows the last check (esencial)", problemas)


if __name__ == "__main__":
    flow.principal("P60", escenarios)
