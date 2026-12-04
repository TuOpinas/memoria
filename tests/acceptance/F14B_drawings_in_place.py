#!/usr/bin/env python3
"""F14B · Drawings and documents open in place (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on
2026-12-04).

- Drawings and documents open in place. The sync embeds `modelo-de-datos.html` and `arquitectura.html` when they
  exist. Each opens in a modal (`iframe` `srcdoc`, nothing loaded from outside), with «Abrir en página nueva». The
  design opens rendered in the same modal. A project without drawings shows no section.

From two sides: the board's generator (build_view.py) over P61's sample root after drawings.py wrote the two pages,
and what it leaves in desarrollo/ventas--portal.json («dibujos», each with its page, byte for byte, in a file of its own
paginas/<pagina>.json since Juanjo's second round of 2026-12-04, which the page brings when it is opened, and
«diseno_texto»); and the page: paginaProyecto(D, "ventas--portal", {}) and the new pure functions modalDibujo(dv, nombre)
and modalDiseno(dv) of the «paginas» block of view.html, run with node as P59 and P61 do. The modal opening and closing
(Esc, a click outside, ×), the iframe painting the drawing and the blob page of «Abrir en página nueva» are left to
the eye.
Usage, from the repository root: python3 -I tests/acceptance/F14B_drawings_in_place.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from F14B_development_order import *  # noqa: E402,F401,F403  (P61's harness, dv_full, real_data, inner)

H_DRAWINGS = "Dibujos del diseño técnico"


def front_matter_off(t):
    m = re.match(r"---\n.*?\n---\n", t, re.S)
    return t[m.end():] if m else t


def page_html(r, x):
    """The page of a drawing as the board gets it: since the second round of Juanjo's comments (2026-12-04) it travels in a
    file of its own, paginas/<pagina>.json of the generator's output, which the page brings only when it is opened."""
    if x.get("html"):
        return x["html"]
    outs = sorted(r.parent.glob("salida-*"), key=lambda q: q.stat().st_mtime)
    f = (outs[-1] / "paginas" / f"{x.get('pagina')}.json") if outs and x.get("pagina") else None
    return json.loads(f.read_text(encoding="utf-8")).get("html") if f is not None and f.is_file() else None


def check_modal_drawing(problems, dv, name, html_expected, what):
    before = len(problems)
    m = P59.html_of("modalDibujo", [dv, name, html_expected], problems)
    if m is None:
        return len(problems) == before
    n = len(re.findall(r"<iframe\b", m, re.I))
    if n != 1:
        problems.append(f"modalDibujo({what}, «{name}») has {n} <iframe> (it must have one)")
    frames = with_tag(m, "srcdoc")
    if len(frames) != 1 or frames[0][0] != "iframe":
        problems.append(f"modalDibujo({what}, «{name}») has no <iframe srcdoc=…>")
    else:
        a = frames[0][1]
        if a.get("srcdoc") != html_expected:
            problems.append(f"the srcdoc of «{name}» is not the drawing's page as it is ({len(a.get('srcdoc') or '')} characters, "
                            f"the page has {len(html_expected)})")
        if "sandbox" not in a:
            problems.append(f"the <iframe> of «{name}» has no sandbox")
    if re.search(r"""\ssrc\s*=\s*["']?\s*(https?:)?//""", m, re.I):
        problems.append(f"modalDibujo(«{name}») loads something from outside (a src= to http)")
    b = [(tag, t) for tag, _, t in with_tag(m, "data-abrir-pagina")]
    if len(b) != 1 or b[0][0] != "button" or "Abrir en página nueva" not in b[0][1]:
        problems.append(f"modalDibujo(«{name}») has no button «Abrir en página nueva» data-abrir-pagina: {b}")
    return True


def check_modal_design(problems, dv, what, heading, item):
    m = P59.html_of("modalDiseno", [dv], problems)
    if m is None:
        return
    if not re.search(r"<h[1-6]\b[^>]*>\s*" + re.escape(heading) + r"\s*</h[1-6]\s*>", m):
        problems.append(f"modalDiseno({what}) does not render «## {heading}» as a heading <h…>")
    if not any(item in x for x in lis(m)):
        problems.append(f"modalDiseno({what}) does not render the list item «{item}» as an <li>")
    if re.search(r"<iframe\b", m, re.I):
        problems.append(f"modalDiseno({what}) uses an <iframe>: the design opens rendered")
    for raw in ("## ", "**"):
        if raw in P59.text_of(m):
            problems.append(f"modalDiseno({what}) leaves a raw «{raw}»")


def scenarios(inf):
    problems = []
    # the generator: with the two pages, «dibujos» and «diseno_texto»
    r, d = real_data(problems)
    if d is not None:
        dib = d.get("dibujos")
        expected = [{"nombre": n, "ruta": p} for n, p in zip(DRAWING_NAMES, (DATA_PAGE, ARCH_PAGE))]
        if not isinstance(dib, list) or [{"nombre": x.get("nombre"), "ruta": x.get("ruta")} for x in dib if isinstance(x, dict)] != expected:
            problems.append(f"desarrollo/ventas--portal.json carries dibujos {json.dumps(dib, ensure_ascii=False)[:200]}, "
                            f"not {json.dumps(expected, ensure_ascii=False)} with their html")
        else:
            for x, path in zip(dib, (DATA_PAGE, ARCH_PAGE)):
                if page_html(r, x) != (r / path).read_text(encoding="utf-8"):
                    problems.append(f"the html of «{x.get('nombre')}» is not {path} byte for byte")
        full = (r / P05.DISENO).read_text(encoding="utf-8")
        dt = d.get("diseno_texto")
        if not isinstance(dt, str) or dt.strip() not in (full.strip(), front_matter_off(full).strip()):
            problems.append(f"diseno_texto is {json.dumps(dt, ensure_ascii=False)[:120]}, not the design's markdown")
        # the page: one button per drawing, and their modals
        h = page(d, problems)
        if h is not None:
            if H_DRAWINGS not in [t for t, _, _ in P59.headings(h)]:
                problems.append(f"with the two pages, the page has no <h3> «{H_DRAWINGS}»")
            else:
                s = P59.section(h, H_DRAWINGS)
                for n in DRAWING_NAMES:
                    if not re.search(r"""<button\b[^>]*\bdata-dibujo\s*=\s*["']""" + re.escape(n) + r"""["']""", s):
                        problems.append(f"«{H_DRAWINGS}» has no button data-dibujo=\"{n}\"")
        if isinstance(dib, list) and len(dib) == 2 and all(isinstance(x, dict) for x in dib):
            for x in dib:
                if not check_modal_drawing(problems, d, x.get("nombre"), page_html(r, x) or "", "the generator's data"):
                    break
        check_modal_design(problems, d, "the generator's data", "Objetivo", SCOPE[0])
    # by hand: the srcdoc carries the escaped page (quotes and &), and the design with bold
    for x in DRAWINGS_BY_HAND:
        if not check_modal_drawing(problems, dv_full(), x["nombre"], x["html"], "by hand"):
            break
    check_modal_design(problems, dv_full(), "by hand", "Objetivo", "Pedir en línea")
    # without the two pages: no «dibujos» and no section
    _, d0 = real_data(problems, with_drawings=False)
    if d0 is not None:
        if d0.get("dibujos") not in (None, []):
            problems.append(f"without the two pages, dibujos is {json.dumps(d0.get('dibujos'), ensure_ascii=False)[:120]}")
        h = page(d0, problems)
        if h is not None and H_DRAWINGS in [t for t, _, _ in P59.headings(h)]:
            problems.append(f"without the two pages, the page still has the <h3> «{H_DRAWINGS}»")
    inf.escenario("Drawings and documents open in place", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
