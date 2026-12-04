#!/usr/bin/env python3
"""F14B · The mark (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- The mark. The Decisionbits wordmark closes the sidebar and links to decisionbits.com in a new tab. The favicon
  carries it. Nothing goes before the title.

Through indice(D, "") of the «paginas» block of view.html, run with node over the «D» of P59_home_without_tabs.py as P59
does; through view.html as text (its icon, and the <h1> the index is drawn with); and by running data.py pagina in a
temporary folder, as P59_f13_reading.py does. The wordmark is not required to be an inline <svg> (P61_drawing_outside_the_
board allows at most two <svg> in view.html: the session that builds draws it with a CSS mask from a data: URI); it is
an element with role="img" and aria-label «Decisionbits». How it looks is left to the eye.
Usage, from the repository root: python3 -I tests/acceptance/F14B_the_mark.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import P59_home_without_tabs as P59  # noqa: E402
from F14B_area_status import inner  # noqa: E402
import flow  # noqa: E402
import atexit, json, re, shutil, subprocess, tempfile  # noqa: E402

SITE = "https://decisionbits.com"
DATA_PY = P59.BOARD / "data.py"
ICON = re.compile(r"""<link\b(?=[^>]*\brel\s*=\s*["']?(?:shortcut\s+)?icon\b)[^>]*\bhref\s*=\s*["']?([^"'\s>]+)""", re.I)
OUTSIDE = re.compile(r"""(\ssrc\s*=\s*["']?\s*(https?:)?//)|(url\(\s*["']?\s*(https?:)?//)""", re.I)


def check_icon(problems, text, where):
    icons = ICON.findall(text)
    if len(icons) != 1:
        problems.append(f"{where} has {len(icons)} <link rel=\"icon\"> (it must have one)")
    elif not icons[0].startswith("data:image/svg+xml"):
        problems.append(f"the icon of {where} is «{icons[0][:60]}», not a data:image/svg+xml URI")


def scenarios(inf):
    problems = []
    i = P59.html_of("indice", [P59.sample(), ""], problems)
    if i is not None:
        items = re.findall(r"<li\b([^>]*)>(.*?)</li\s*>", i, re.S)
        last = items[-1][1] if items else ""
        logo = re.search(r"<a\b([^>]*\bdata-logo\b[^>]*)>", last)
        if not logo:
            problems.append(f"the index's last item is not the mark <a data-logo …>: «{P59.text_of(last)[:80]}»")
        else:
            a = dict((k, v) for k, v in re.findall(r"""([\w-]+)\s*=\s*["']([^"']*)["']""", logo.group(1)))
            if a.get("href") != SITE or a.get("target") != "_blank" or "noopener" not in a.get("rel", "").split():
                problems.append(f"the mark is <a {logo.group(1).strip()}>, not href=\"{SITE}\" target=\"_blank\" rel=\"noopener\"")
            content = (inner(last, "data-logo") or [""])[0]
            if not re.search(r"""<[a-zA-Z][^>]*\brole\s*=\s*["']img["'][^>]*\baria-label\s*=\s*["']Decisionbits["']"""
                             r"""|<[a-zA-Z][^>]*\baria-label\s*=\s*["']Decisionbits["'][^>]*\brole\s*=\s*["']img["']""", content):
                problems.append("the mark holds no element role=\"img\" aria-label=\"Decisionbits\"")
            if OUTSIDE.search(last):
                problems.append("the mark loads something from outside (a src= or url( to http)")
            if len(items) < 2 or not re.search(r"""\bclass\s*=\s*["'][^"']*\bsep\b""", items[-2][0]):
                problems.append("the mark does not come after a separator (<li class=\"sep\">)")
        n = len(re.findall(r"""href\s*=\s*["']https?://(?:www\.)?decisionbits\.com""", i))
        if n != 2:
            problems.append(f"the index has {n} links to decisionbits.com: it must have two, the mark and the help")
    t = P59.page_text()
    check_icon(problems, t, "view.html")
    # nothing before the organization's name in the index's <h1>
    m = re.search(r"<h1\b[^>]*>(.*?)\$\{esc\(org\)\}", t, re.S)
    if not m:
        problems.append("view.html does not draw the index's <h1> with the organization's name")
    elif re.sub(r"<[^>]*>", "", m.group(1)).strip() or re.search(r"<(svg|img|i)\b", m.group(1)) or "data-logo" in m.group(1):
        problems.append(f"something goes before the organization's name in the <h1>: «{m.group(1)[:80]}»")
    # data.py pagina publishes the page with its icon
    if not DATA_PY.is_file():
        raise flow.Montaje(f"{DATA_PY} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-f14b-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = subprocess.run([sys.executable, "-I", str(DATA_PY), "pagina", str(P59.VIEW), str(tmp / "pagina"), "--titulo", "Tablero X"],
                       cwd=str(P59.REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       errors="replace", timeout=60)
    if r.returncode != 0:
        problems.append(f"data.py pagina exited with {r.returncode}: {r.stderr.strip()[-200:]}")
    else:
        try:
            published = {a["as"]: a["path"] for a in json.loads(r.stdout)["archivos"]}
        except (ValueError, KeyError, TypeError):
            raise flow.Montaje(f"data.py pagina did not print its «archivos»: {r.stdout[:200]}")
        if "index.html" not in published:
            problems.append(f"data.py pagina does not publish index.html: {sorted(published)}")
        else:
            check_icon(problems, pathlib.Path(published["index.html"]).read_text(encoding="utf-8"), "the published index.html")
    inf.escenario("The mark", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
