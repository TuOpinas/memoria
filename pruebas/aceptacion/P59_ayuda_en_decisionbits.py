#!/usr/bin/env python3
"""P59 · Help on decisionbits.com (escenarios aprobados: Juanjo Jiménez-Alfaro, 2026-12-02).

- Help on decisionbits.com. The index carries one link to `https://decisionbits.com/docs/method`. There is no «?» and
  no help inside the page. The page loads no font, script or file from a third party.

Por indice(D, "") del bloque «paginas» de vista.html, corrido con node sobre el «D» de P59_inicio_sin_pestanas.py, y por
vista.html leída como texto.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_ayuda_en_decisionbits.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403

DE_FUERA = [(r"fonts\.googleapis", "fonts.googleapis"), (r"fonts\.gstatic", "fonts.gstatic"),
            (r"<link\b[^>]*\bhref\s*=\s*[\"']?\s*https?:", "un <link> a http"),
            (r"<script\b[^>]*\bsrc\s*=\s*[\"']?\s*https?:", "un <script src> a http"),
            (r"<img\b[^>]*\bsrc\s*=\s*[\"']?\s*https?:", "un <img src> a http"),
            (r"url\(\s*[\"']?\s*https?:", "un url( a http")]
AYUDA_DENTRO = [(r"data-help\b", "data-help"), (r"class\s*=\s*[\"']hq[\"']", "class=\"hq\""), (r"\brenderAyuda\b", "renderAyuda")]


def escenarios(inf):
    problemas = []
    D = muestra()
    i = html_de("indice", [D, ""], problemas)
    if i is not None:
        n = len(re.findall(r"""href\s*=\s*["']?""" + re.escape(DOCS) + r"""["'\s>]""", i))
        if n != 1:
            problemas.append(f"el índice trae {n} enlaces href=\"{DOCS}\" (tiene que traer uno)")
    t = pagina_texto()
    for patron, que in DE_FUERA:
        m = re.search(patron, t, re.I)
        if m:
            problemas.append(f"vista.html carga algo de fuera: {que} («{t[m.start():m.start() + 80]}»)")
    for patron, que in AYUDA_DENTRO:
        if re.search(patron, t):
            problemas.append(f"vista.html aún trae la ayuda dentro de la página: {que}")
    inf.escenario("Help on decisionbits.com", problemas)


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
