#!/usr/bin/env python3
"""P59 · Fixes of Juanjo's reading of F13's candidate, the board's pages (approved by Juanjo Jiménez-Alfaro on
2026-12-03, «Sí y opción A»; brief decisionbits-product/plugin/taller/encargo-arreglos-lectura-F13.md).

- Short lists. «Lo que sigue» shows 7 tasks, «Ahora» first, the rest behind «Ver las N»; the count stays in the header.
  «Lo decidido» (area and project) shows the 5 most recent, the rest behind «Ver todas (N)»; a decision with a long
  «Por qué» shows its first sentence and the rest behind «Ver más». The same cut of 7 for the other lists that can pass
  about 10: an area's projects and the documents of an area and of a project.
- Fonts of the design system, served by the board itself. Space Grotesk 700, Inter 400/500/600 and JetBrains Mono
  400/500 as woff2 files of the plugin (`skills/board/fonts/`, with the OFL notice), each with an @font-face by
  relative path and `font-display: swap`; `data.py pagina` publishes them beside the page, versioned like its css,
  and the css points to them there; nothing is loaded from outside.
- Sidebar. Each project carries its status dot (en curso, parado, en pausa, cerrado) with the word in a tooltip; no
  area carries a count; the board's age reads «hoy», «1 d» or «15 d»; the sync is an icon, not a button with a word;
  the 1.32.5 width (272px).
- Layout. The space under the breadcrumb is back (20px or more), the body is limited to the design system's container
  (1180px) and the long prose to its measure (36rem).

Superseded by F14B (Juanjo's board comments, 2026-12-04): the sidebar's states are now en curso, en riesgo, en pausa,
parado and terminado («cerrado» reads «terminado»; cuentas goes without its overdue steps
here, which would make it «en riesgo»). The layout's measure, after Juanjo's third round (2026-12-04): `main` up to about 1300px,
and the paragraphs of a section cut at about 90 characters; `.lead`, `.pq` and `dl.est dd` carry no max-width of their own.
The 20px under the breadcrumb stays.

Through the pure functions of the «paginas» block of view.html, run with node over the «D» of P59_home_without_tabs.py
changed here, through view.html as text and by running data.py pagina in a temporary folder.
Usage, from the repository root: python3 -I tests/acceptance/P59_f13_reading.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_home_without_tabs import *  # noqa: E402,F401,F403

DATA_PY = BOARD / "data.py"
FONTS = BOARD / "fonts"
FONT_FILES = {   # file: (family, weight)
    "space-grotesk-latin-700-normal.woff2": ("Space Grotesk", "700"),
    "inter-latin-400-normal.woff2": ("Inter", "400"),
    "inter-latin-500-normal.woff2": ("Inter", "500"),
    "inter-latin-600-normal.woff2": ("Inter", "600"),
    "jetbrains-mono-latin-400-normal.woff2": ("JetBrains Mono", "400"),
    "jetbrains-mono-latin-500-normal.woff2": ("JetBrains Mono", "500"),
}
NOW = [f"Tarea de ahora {i}" for i in range(1, 7)]
LATER = [f"Tarea de después {i}" for i in range(1, 7)]


# ---------- the «D» of these tests ----------
def d_lists():
    """P59's «D» with long lists: cuentas with 12 tasks («Después:» above, «Ahora:» below), 8 decisions and 9
    documents in force; ventas with 9 projects."""
    D = sample()
    p = D["proyectos"][0]
    p["pasos"] = ([{"texto": "Después:"}] + [{"texto": t} for t in LATER]
                  + [{"texto": "Ahora:"}] + [{"texto": t} for t in NOW])
    p["decisiones"] = [{"fecha": f"2026-11-{10 + i:02d}", "titulo": f"Decisión número {i}", "decidio": "Ana Prueba"}
                       for i in range(1, 9)]
    p["decisiones"][-1]["porque"] = ("La primera frase dice el porqué. La segunda lo explica más. La tercera cierra.")
    p["decisiones_total"] = 8
    p["entregables"] = [{"archivo": f"doc-{i}.md", "titulo": f"Documento {i}", "estado": "vigente",
                         "actualizado": f"2026-10-{i:02d}", "descripcion": "uno más"} for i in range(1, 10)]
    for i in range(1, 8):
        pid = f"ventas--extra-{i}"
        D["areas"][0]["proyectos"].append(pid)
        D["proyectos"].append({"id": pid, "area": "ventas", "slug": f"extra-{i}", "nombre": f"Extra {i}",
                               "objetivo": "Otro más.", "dueno": "Ana Prueba", "pasos": [], "en_corto": "2026-12-01 · Al día.",
                               "decisiones": [], "sesiones": [], "entregables": [],
                               "que_hay": {"taller": {"borrador": 0, "vigente": 0, "reemplazado": 0, "otros": 0}},
                               "escribe": True, "cerrado": False, "desarrollo": None, "ultima_sesion": "2026-12-01"})
    return D


def view_buttons(h, what):
    """[(attributes, text)] of the data-ver buttons of h."""
    return [(a, t) for a, t in elements(h, "data-ver") if a.get("data-ver") == what]


def short_list(problems, what, h, attribute, n_seen, total, view, button_text):
    seen = elements(h, attribute)
    if len(seen) != n_seen:
        problems.append(f"{what}: {len(seen)} elements {attribute}, not {n_seen}")
    b = view_buttons(h, view)
    if total > n_seen:
        if len(b) != 1 or b[0][1] != button_text:
            problems.append(f"{what}: the button data-ver=\"{view}\" is {[t for _, t in b]}, not «{button_text}»")
    elif b:
        problems.append(f"{what}: with everything in view, it still has the button data-ver=\"{view}\"")
    return seen


def lists(problems):
    D = d_lists()
    # «Lo que sigue»: 7 tasks, those of «Ahora» first
    h = html_of("paginaProyecto", [D, "ventas--cuentas"], problems)
    if h is not None:
        s = section(h, "Lo que sigue")
        rows = short_list(problems, "«Lo que sigue» of cuentas", s, "data-paso", 7, 12, "pasos", "Ver las 12")
        txt = [t for _, t in rows]
        expected = NOW + LATER[:1]
        if [any(e in t for t in txt[i:i + 1]) for i, e in enumerate(expected)] != [True] * len(expected):
            problems.append(f"«Lo que sigue» does not bring first the six of «Ahora» and then the first of «Después»: {txt}")
        st = text_of(s)
        if "Ahora" not in st or "Después" not in st or st.find("Ahora") > st.find("Después"):
            problems.append("«Lo que sigue» does not put the heading «Ahora» before «Después»")
        sh = re.search(r"<h3\b[^>]*>\s*Lo que sigue\s*</h3>\s*<small>(.*?)</small>", h, re.S)
        if not sh or "12 tareas" not in text_of(sh.group(1)):
            problems.append(f"the header of «Lo que sigue» does not say «12 tareas»: {text_of(sh.group(1)) if sh else 'no <small>'}")
        # «Lo decidido»: 5, the most recent first, and the one with a long «Por qué» with «Ver más»
        dec = section(h, "Lo decidido")
        ds = short_list(problems, "«Lo decidido» of cuentas", dec, "data-decision", 5, 8, "decisiones", "Ver todas (8)")
        if ds and "Decisión número 8" not in ds[0][1]:
            problems.append(f"«Lo decidido» does not start with the most recent: {ds[0][1]}")
        if "La primera frase dice el porqué." not in text_of(dec):
            problems.append("«Lo decidido» does not bring the first sentence of the long decision's reason")
        m = re.search(r"<details\b[^>]*>\s*<summary\b[^>]*>(.*?)</summary>(.*?)</details>", dec, re.S)
        if not m or text_of(m.group(1)) != "Ver más" or "La segunda lo explica más." not in text_of(m.group(2)):
            problems.append("the decision with a long reason does not keep the rest behind a «Ver más» (<details>)")
        elif "La primera frase dice el porqué." in text_of(m.group(2)):
            problems.append("«Ver más» repeats the first sentence, which is already in view")
        # documents
        docs = section(h, "Documentos")
        short_list(problems, "«Documentos» of cuentas", docs, "data-doc", 7, 9, "docs-lista", "Ver los 9")
    h = html_of("paginaProyecto", [D, "ventas--cuentas", {"pasos": True, "decisiones": True, "docs_todos": True}], problems)
    if h is not None:
        short_list(problems, "«Lo que sigue» with everything in view", section(h, "Lo que sigue"), "data-paso", 12, 12, "pasos", "")
        short_list(problems, "«Lo decidido» with everything in view", section(h, "Lo decidido"), "data-decision", 8, 8, "decisiones", "")
        short_list(problems, "«Documentos» with everything in view", section(h, "Documentos"), "data-doc", 9, 9, "docs-lista", "")
    # the area: projects, what was decided and documents
    h = html_of("paginaArea", [D, "ventas"], problems)
    if h is not None:
        short_list(problems, "«Proyectos» of ventas", section(h, "Proyectos"), "data-proyecto", 7, 9, "proyectos", "Ver los 9")
        short_list(problems, "«Lo decidido hace poco» of ventas", section(h, "Lo decidido hace poco"), "data-decision", 5, 8,
                   "decisiones", "Ver todas (8)")
        short_list(problems, "«Documentos» of ventas", section(h, "Documentos"), "data-doc", 7, 9, "docs-lista", "Ver los 9")
    h = html_of("paginaArea", [D, "ventas", {"proyectos": True, "decisiones": True, "docs_todos": True}], problems)
    if h is not None:
        short_list(problems, "«Proyectos» of ventas with everything", section(h, "Proyectos"), "data-proyecto", 9, 9, "proyectos", "")
        short_list(problems, "«Lo decidido hace poco» with everything", section(h, "Lo decidido hace poco"), "data-decision", 8, 8, "decisiones", "")
    # without headings and with few: nothing is cut
    D2 = sample()
    h = html_of("paginaProyecto", [D2, "ventas--cuentas"], problems)
    if h is not None:
        n = len([s for s in D2["proyectos"][0]["pasos"] if not str(s["texto"]).endswith(":")])
        short_list(problems, "«Lo que sigue» of the sample", section(h, "Lo que sigue"), "data-paso", min(7, n), n, "pasos",
                   f"Ver las {n}")
    return problems


def fonts(problems):
    t = page_text()
    for f, (fam, weight) in FONT_FILES.items():
        if not (FONTS / f).is_file():
            problems.append(f"the font {FONTS.relative_to(REPO)}/{f} is missing")
        faces = [m.group(0) for m in re.finditer(r"@font-face\s*\{[^}]*\}", t) if f in m.group(0)]
        if len(faces) != 1:
            problems.append(f"view.html has {len(faces)} @font-face with {f} (it must have one)")
            continue
        c = faces[0]
        if not re.search(r"url\(\s*[\"']?fonts/" + re.escape(f), c):
            problems.append(f"the @font-face of {f} does not point to fonts/{f} by relative path")
        if not re.search(r"font-family\s*:\s*[\"']?" + re.escape(fam), c) or not re.search(r"font-weight\s*:\s*" + weight, c):
            problems.append(f"the @font-face of {f} is not {fam} {weight}")
        if not re.search(r"font-display\s*:\s*swap", c):
            problems.append(f"the @font-face of {f} does not carry font-display: swap")
    lic = FONTS / "OFL.txt"
    if not lic.is_file() or "Open Font License" not in lic.read_text(encoding="utf-8", errors="replace"):
        problems.append(f"the OFL notice is not beside the fonts ({lic.relative_to(REPO)})")
    for var, fam in (("--display", "Space Grotesk"), ("--body", "Inter"), ("--mono", "JetBrains Mono")):
        m = re.search(re.escape(var) + r"\s*:\s*([^;]+);", t)
        if not m or not m.group(1).strip().strip("\"'").startswith(fam):
            problems.append(f"{var} does not start with {fam}: {m.group(1).strip() if m else 'it is missing'}")
    if re.search(r"url\(\s*[\"']?\s*(https?:)?//", t):
        problems.append("view.html loads a font from outside")
    # data.py pagina publishes them beside the page, with the version in their folder's name
    if not DATA_PY.is_file():
        raise flow.Montaje(f"{DATA_PY} is missing")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-fuentes-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = subprocess.run([sys.executable, "-I", str(DATA_PY), "pagina", str(VIEW), str(tmp / "pagina"), "--titulo", "Tablero Prueba"],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       errors="replace", timeout=60)
    if r.returncode != 0:
        problems.append(f"data.py pagina exited with {r.returncode}: {r.stderr.strip()[-200:]}")
        return problems
    try:
        published = {a["as"]: a["path"] for a in json.loads(r.stdout)["archivos"]}
    except (ValueError, KeyError, TypeError):
        problems.append(f"data.py pagina did not print its «archivos»: {r.stdout[:200]}")
        return problems
    view = re.search(r'const VERSION_TABLERO = "([0-9.]+)"', t).group(1)
    css = published.get(f"vista-{view}.css")
    for f in FONT_FILES:
        name = f"fuentes-{view}/{f}"
        if name not in published:
            problems.append(f"data.py pagina does not publish {name}: it publishes {sorted(published)}")
        elif not pathlib.Path(published[name]).is_file() or pathlib.Path(published[name]).read_bytes() != (FONTS / f).read_bytes():
            problems.append(f"{name} is not the plugin's font")
    if css:
        c = pathlib.Path(css).read_text(encoding="utf-8")
        if re.search(r"url\(\s*[\"']?fonts/", c) or f"fuentes-{view}/" not in c:
            problems.append(f"vista-{view}.css does not point to the fonts published in fuentes-{view}/")
    else:
        problems.append(f"data.py pagina does not publish vista-{view}.css")
    return problems


def sidebar(problems):
    D = sample()
    D["proyectos"][0]["ultima_sesion"] = "2026-12-01"                 # cuentas: en curso
    D["proyectos"][0]["pasos"] = []                                   # F14B: with its overdue steps it would be «en riesgo»
    D["proyectos"][2]["ultima_sesion"] = "2026-10-01"                 # soporte: parado (more than 30 days)
    D["proyectos"].append({"id": "ventas--viejo", "area": "ventas", "slug": "viejo", "nombre": "Viejo", "cerrado": True,
                           "pasos": [], "en_corto": "2026-09-01 · Proyecto terminado.", "decisiones": [], "sesiones": [],
                           "entregables": [], "escribe": True, "desarrollo": None, "ultima_sesion": "2026-09-01"})
    D["areas"][0]["proyectos"].append("ventas--viejo")
    D["verArchivado"] = True
    i = html_of("indice", [D, ""], problems)
    if i is not None:
        dots = {}
        for a, t in elements(i, "data-go"):
            if a.get("data-go", "").startswith("a-") and re.search(r"\d", t):
                problems.append(f"the area «{t}» carries a number in the sidebar: no counts per area")
        for m in re.finditer(r"""data-go="p-([^"]+)"(.*?)</button>""", i, re.S):
            tag = re.search(r"<[^>]*\bdata-estado-proyecto=[^>]*>", m.group(2))
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag.group(0))) if tag else {}
            if "data-tip" not in a:
                dots[m.group(1)] = None
                continue
            dots[m.group(1)] = (a["data-estado-proyecto"], html.unescape(a["data-tip"]))
        # F14B: «cerrado» → «terminado»
        for pid, expected_state in (("ventas--cuentas", "en curso"), ("ventas--precios", "en pausa"), ("operacion--soporte", "parado"),
                                    ("ventas--viejo", "terminado")):
            x = dots.get(pid)
            if not x:
                problems.append(f"{pid} does not carry its status dot (data-estado-proyecto with data-tip) in the sidebar")
            elif x[0] != expected_state or not x[1].lower().startswith(expected_state):
                problems.append(f"the dot of {pid} says {x}, not «{expected_state}» with the word in its tooltip")
    for synced, expected in (("2026-12-03T09:00:00-06:00", "hoy"), ("2026-12-02T18:00:00-06:00", "1 d"),
                             ("2026-11-18T08:00:00-06:00", "15 d")):
        r = run_js("edadTablero", [synced, TODAY], problems)
        if r != expected:
            problems.append(f"edadTablero({synced!r}, {TODAY!r}) gives {r!r}, not {expected!r}")
    t = page_text()
    m = re.search(r"function syncBtn\(\)\{(.*?)\n\}", t, re.S)
    if not m:
        problems.append("view.html has no syncBtn")
    else:
        if "sync-ico" not in m.group(1) or "edadTablero(" not in m.group(1):
            problems.append("syncBtn does not draw the sync icon with the board's age")
        if re.search(r"""[>?:]\s*["'`]Sincronizar["'`]""", m.group(1)):
            problems.append("syncBtn still draws the button with the word «Sincronizar»")
    if not re.search(r"\.app\{[^}]*grid-template-columns:\s*272px", t):
        problems.append("the sidebar does not have the 1.32.5 width (272px)")
    return problems


def layout(problems):
    t = page_text()
    m = re.search(r"\.crumb\{[^}]*margin-bottom:\s*(\d+)px", t)
    if not m or int(m.group(1)) < 20:
        problems.append(f"under the breadcrumb there are {m.group(1) if m else '?'}px: the 1.32.5 space is 20px or more")
    # Juanjo's third round (2026-12-04), superseding F14B's 75ch: the content uses the available width, up to about 1300px, and
    # long paragraphs inside a section are cut at about 90 characters a line
    m = re.search(r"(?m)^main\{[^}]*max-width:\s*(\d+)px", t)
    if not m or not 1200 <= int(m.group(1)) <= 1400:
        problems.append(f"main is not capped between 1200px and 1400px: {m.group(0)[-40:] if m else 'no max-width in px'}")
    m = re.search(r"(?m)^section p,section dd[^{]*\{max-width:\s*(\d+)ch", t)
    if not m or not 85 <= int(m.group(1)) <= 95:
        problems.append("the paragraphs of a section are not cut at about 90 characters (section p, section dd {max-width: 85–95ch})")
    for sel in (".lead", ".pq", "dl.est dd"):
        for rule in re.finditer(r"(?m)(?:^|\}|\s)([^{}]*?)\{([^}]*)\}", t):
            sels = [s.strip() for s in rule.group(1).split(",")]
            if sel in sels and re.search(r"(?<![\w-])max-width\s*:", rule.group(2)):
                problems.append(f"{sel} still carries its own max-width: the cap is on the content area")
                break
    return problems


def scenarios(inf):
    inf.escenario("Short lists", lists([]))
    inf.escenario("Fonts of the design system, served by the board", fonts([]))
    inf.escenario("Sidebar: status dots, the board's age, no counts", sidebar([]))
    inf.escenario("Breadcrumb spacing and the body's width", layout([]))   # the width superseded by F14B


if __name__ == "__main__":
    flow.principal("P59", scenarios)
