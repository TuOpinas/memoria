#!/usr/bin/env python3
"""P61 · Data model and architecture as pages (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02).

- (esencial) Data model and architecture as pages. When the `development` skill generates the architecture, it writes
  the data model and the architecture as one HTML page each, beside `arquitectura.md`, and the board links them like a
  prototype (since F14B: shows them apart, in «Dibujos del diseño técnico»). A sync that does not regenerate the architecture does not touch them.

Through drawings.py of the skill development (python3 -I plugins/decisionbits-local/skills/development/drawings.py
<root> <area/project>, and with --datos) over the sample root of P05_readers.py in a folder, and through the board's
generator run afterwards over that same root: what it writes in desarrollo/ventas--portal.json and whether it touches
the two pages. That the drawings look right is left to the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P61_drawings_as_pages.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares)
import json, re  # noqa: E402

ENTITIES = list(P05.ENTIDADES)
FROM_ARCHITECTURE = list(P05.COMPONENTES) + list(P05.INFRAESTRUCTURA)
DRAWING_PROTOS = [{"nombre": "Modelo de datos", "ruta": DATA_PAGE}, {"nombre": "Arquitectura", "ruta": ARCH_PAGE}]


def embedded_data(html_text):
    """The JSON of <script type="application/json" id="datos">…</script>, or None."""
    m = re.search(r"""<script\b(?=[^>]*\btype\s*=\s*["']application/json["'])(?=[^>]*\bid\s*=\s*["']datos["'])[^>]*>"""
                  r"(.*?)</script\s*>", html_text, re.S | re.I)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except ValueError:
        return None


def missing_names(data, names):
    """The names that do not appear as a text value in the data."""
    texts = set()

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, str):
            texts.add(x)
    walk(data)
    return [n for n in names if n not in texts]


def check_pages(r, problems, where):
    """The two pages drawings.py left in the root r: they exist and carry their data with what is in the sample."""
    for path, names, what in ((DATA_PAGE, ENTITIES, "the entities"), (ARCH_PAGE, FROM_ARCHITECTURE,
                                                                      "the components and the infrastructure")):
        p = r / path
        if not p.is_file():
            problems.append(f"{where}: drawings.py did not write {path}")
            continue
        d = embedded_data(p.read_text(encoding="utf-8", errors="replace"))
        if d is None:
            problems.append(f"{where}: {path} does not carry its data in a <script type=\"application/json\" id=\"datos\"> that can be read")
            continue
        missing = missing_names(d, names)
        if missing:
            problems.append(f"{where}: the data of {path} do not name {what} {missing}")


def scenarios(inf):
    problems = []
    if has_drawings(problems):
        # 1 · with the tables in the design (as in the sample): the two pages beside arquitectura.md
        r = root()
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"drawings.py over ventas/portal exited with {rc}, not with 0: {last_lines(out + err)}")
        else:
            for name in ("modelo-de-datos.html", "arquitectura.html"):
                if name not in out:
                    problems.append(f"drawings.py does not say the path of {name}: «{last_lines(out)}»")
            check_pages(r, problems, "with the tables in the design")
            # the board shows them (since F14B, in «dibujos» and no longer as prototypes: point 5a of Juanjo's comments,
            # 2026-12-04, F14B_drawings_in_place.py), and the sync does not touch them
            before = {k: v for k, v in snapshot(r).items() if k in (DATA_PAGE, ARCH_PAGE)}
            d = development_data(*generate_in(r), problems)
            if d is not None:
                drawn = [{"nombre": x.get("nombre"), "ruta": x.get("ruta")} for x in (P05.saca(d, "dibujos") or []) if isinstance(x, dict)]
                for expected in DRAWING_PROTOS:
                    if expected not in drawn:
                        problems.append(f"after drawings.py, dibujos is {json.dumps(drawn, ensure_ascii=False)[:200]}, "
                                        f"without {json.dumps(expected, ensure_ascii=False)}")
            after = {k: v for k, v in snapshot(r).items() if k in (DATA_PAGE, ARCH_PAGE)}
            for path in before:
                if path not in after:
                    problems.append(f"the sync deleted {path}")
                elif after[path][0] != before[path][0]:
                    problems.append(f"the sync changed the content of {path}")
                elif after[path][1] != before[path][1]:
                    problems.append(f"the sync wrote {path} again (its modification time changed)")
        # 2 · added: with the tables in arquitectura.md and not in the design, the same
        r = root(without_technical_tables(), {ARCHITECTURE: architecture_md()})
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"with the tables in arquitectura.md, drawings.py exited with {rc}, not with 0: {last_lines(out + err)}")
        else:
            check_pages(r, problems, "with the tables in arquitectura.md")
        # 3 · --datos: prints the JSON of the two pages and writes nothing
        r = root()
        before = snapshot(r)
        rc, out, err = drawings(r, PORTAL, "--datos")
        if rc != 0:
            problems.append(f"drawings.py --datos exited with {rc}, not with 0: {last_lines(out + err)}")
        else:
            try:
                j = json.loads(out)
            except ValueError:
                j = None
                problems.append(f"drawings.py --datos does not print a JSON: «{out.strip()[:120]}»")
            if j is not None:
                if not isinstance(j, dict) or sorted(j) != ["arquitectura", "modelo-de-datos"]:
                    problems.append(f"drawings.py --datos prints the keys {sorted(j) if isinstance(j, dict) else type(j).__name__}, "
                                    "not [arquitectura, modelo-de-datos]")
                else:
                    if missing_names(j["modelo-de-datos"], ENTITIES):
                        problems.append(f"--datos: «modelo-de-datos» does not name {missing_names(j['modelo-de-datos'], ENTITIES)}")
                    if missing_names(j["arquitectura"], FROM_ARCHITECTURE):
                        problems.append(f"--datos: «arquitectura» does not name {missing_names(j['arquitectura'], FROM_ARCHITECTURE)}")
        if snapshot(r) != before:
            problems.append("drawings.py --datos wrote or changed files of the root")
        # 4 · the error cases: without «Desarrollo» or without technical tables, it exits with 2 and writes nothing
        for r, project, what in ((root(), "ventas/campana", "a project without the section «Desarrollo»"),
                                 (root(without_technical_tables()), PORTAL, "a design without technical tables")):
            before = snapshot(r)
            rc, out, err = drawings(r, project)
            if rc != 2:
                problems.append(f"with {what}, drawings.py exited with {rc}, not with 2: {last_lines(out + err)}")
            if snapshot(r) != before:
                problems.append(f"with {what}, drawings.py wrote or changed files of the root")
    inf.escenario("Data model and architecture as pages (esencial)", problems)
    problems = []
    if has_drawings(problems):
        # verification of F13's candidate: with the project already in ventas/_ARCHIVO/portal, the pages go beside its
        # arquitectura.md there, and do not start a loose folder ventas/portal/ (which would leave it in two places)
        r = root()
        (r / "ventas" / "_ARCHIVO").mkdir(exist_ok=True)
        (r / PORTAL).rename(r / "ventas" / "_ARCHIVO" / "portal")
        rc, out, err = drawings(r)
        if rc != 0:
            problems.append(f"with ventas/portal in _ARCHIVO, drawings.py exited with {rc}, not with 0: {last_lines(out + err)}")
        if (r / PORTAL).exists():
            problems.append("with ventas/portal in _ARCHIVO, drawings.py created the loose folder ventas/portal/")
        for path in (DATA_PAGE, ARCH_PAGE):
            archived = path.replace("ventas/portal/", "ventas/_ARCHIVO/portal/", 1)
            if rc == 0 and not (r / archived).is_file():
                problems.append(f"with ventas/portal in _ARCHIVO, drawings.py did not write {archived}")
    inf.escenario("Verification of F13's candidate: an archived project's pages go beside its architecture", problems)


if __name__ == "__main__":
    flow.principal("P61", scenarios)
