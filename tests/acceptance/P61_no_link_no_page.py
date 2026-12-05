#!/usr/bin/env python3
"""P61 · No link if no page (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- No link if no page. A project whose architecture has not been regenerated since this piece shows no link to those
  pages, and nothing is broken.

Through the board's generator over the sample root of P05_readers.py with an arquitectura.md (header and technical
tables) and without the two HTML pages, and through paginaProyecto(D, "ventas--portal") of the «paginas» block of
view.html, run with node over P59's «D» with the development data that generator left.
Usage, from the repository root: python3 -I tests/acceptance/P61_no_link_no_page.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares)

FROM_DRAWING = ("Modelo de datos", "Arquitectura")


def scenarios(inf):
    problems = []
    r = root(files={ARCHITECTURE: architecture_md()})
    d = development_data(*generate_in(r), problems)
    if d is not None:
        protos = P05.saca(d, "prototipos")
        if not isinstance(protos, list):
            problems.append(f"prototipos is {json.dumps(protos, ensure_ascii=False)[:120]}, not a list")
        else:
            for p in protos:
                if isinstance(p, dict) and (p.get("nombre") in FROM_DRAWING
                                            or str(p.get("ruta", "")).endswith(("modelo-de-datos.html", "arquitectura.html"))):
                    problems.append(f"without the pages, prototipos brings {json.dumps(p, ensure_ascii=False)}")
        for path in (DATA_PAGE, ARCH_PAGE):
            if (r / path).exists():
                problems.append(f"the generator wrote {path}: only the skill development writes the pages")
        h = P59.html_of("paginaProyecto", [d_with_development(d), PORTAL_ID, DEV_TAB], problems)
        if h is not None:
            if "Prototipos" not in [t for t, _, _ in P59.headings(h)]:
                problems.append("the page of ventas--portal has no <h3> «Prototipos»: it is not a development project's page")
            for _, a, _ in with_tag(h, "data-proto"):
                if a.get("data-proto") in FROM_DRAWING:
                    problems.append(f"the page of ventas--portal links «{a.get('data-proto')}», which does not exist")
            if re.search(r"""href\s*=\s*["'][^"']*(modelo-de-datos|arquitectura)\.html""", h):
                problems.append("the page of ventas--portal carries a link to modelo-de-datos.html or arquitectura.html")
    inf.escenario("No link if no page", problems)


if __name__ == "__main__":
    flow.principal("P61", scenarios)
