#!/usr/bin/env python3
"""P59 · Fixes of Juanjo's reading of F13's candidate, the board's pages (aprobados por Juanjo Jiménez-Alfaro el
2026-12-03, «Sí y opción A»; encargo decisionbits-product/plugin/taller/encargo-arreglos-lectura-F13.md).

- Short lists. «Lo que sigue» shows 7 tasks, «Ahora» first, the rest behind «Ver las N»; the count stays in the header.
  «Lo decidido» (area and project) shows the 5 most recent, the rest behind «Ver todas (N)»; a decision with a long
  «Por qué» shows its first sentence and the rest behind «Ver más». The same cut of 7 for the other lists that can pass
  about 10: an area's projects and the documents of an area and of a project.
- Fonts of the design system, served by the board itself. Space Grotesk 700, Inter 400/500/600 and JetBrains Mono
  400/500 as woff2 files of the plugin (`skills/board/fuentes/`, with the OFL notice), each with an @font-face by
  relative path and `font-display: swap`; `datos.py pagina` publishes them beside the page, versioned like its css,
  and the css points to them there; nothing is loaded from outside.
- Sidebar. Each project carries its status dot (en curso, parado, en pausa, cerrado) with the word in a tooltip; no
  area carries a count; the board's age reads «hoy», «1 d» or «15 d»; the sync is an icon, not a button with a word;
  the 1.32.5 width (272px).
- Layout. The space under the breadcrumb is back (20px or more), the body is limited to the design system's container
  (1180px) and the long prose to its measure (36rem).

Por las funciones puras del bloque «paginas» de vista.html, corridas con node sobre el «D» de P59_inicio_sin_pestanas.py
cambiado aquí, por vista.html como texto y corriendo datos.py pagina en una carpeta temporal.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P59_lectura_f13.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P59_inicio_sin_pestanas import *  # noqa: E402,F401,F403

DATOS = BOARD / "datos.py"
FUENTES = BOARD / "fuentes"
ARCHIVOS_FUENTE = {   # archivo: (familia, peso)
    "space-grotesk-latin-700-normal.woff2": ("Space Grotesk", "700"),
    "inter-latin-400-normal.woff2": ("Inter", "400"),
    "inter-latin-500-normal.woff2": ("Inter", "500"),
    "inter-latin-600-normal.woff2": ("Inter", "600"),
    "jetbrains-mono-latin-400-normal.woff2": ("JetBrains Mono", "400"),
    "jetbrains-mono-latin-500-normal.woff2": ("JetBrains Mono", "500"),
}
AHORA = [f"Tarea de ahora {i}" for i in range(1, 7)]
DESPUES = [f"Tarea de después {i}" for i in range(1, 7)]


# ---------- el «D» de estas pruebas ----------
def d_listas():
    """El «D» de P59 con listas largas: cuentas con 12 tareas («Después:» arriba, «Ahora:» debajo), 8 decisiones y 9
    documentos vigentes; ventas con 9 proyectos."""
    D = muestra()
    p = D["proyectos"][0]
    p["pasos"] = ([{"texto": "Después:"}] + [{"texto": t} for t in DESPUES]
                  + [{"texto": "Ahora:"}] + [{"texto": t} for t in AHORA])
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


def ver_boton(h, que):
    """[(atributos, texto)] de los botones data-ver de h."""
    return [(a, t) for a, t in elementos(h, "data-ver") if a.get("data-ver") == que]


def lista_corta(problemas, que, h, atributo, n_vistos, total, ver, texto_boton):
    vistos = elementos(h, atributo)
    if len(vistos) != n_vistos:
        problemas.append(f"{que}: {len(vistos)} elementos {atributo}, no {n_vistos}")
    b = ver_boton(h, ver)
    if total > n_vistos:
        if len(b) != 1 or b[0][1] != texto_boton:
            problemas.append(f"{que}: el botón data-ver=\"{ver}\" es {[t for _, t in b]}, no «{texto_boton}»")
    elif b:
        problemas.append(f"{que}: con todo a la vista, aún trae el botón data-ver=\"{ver}\"")
    return vistos


def listas(problemas):
    D = d_listas()
    # «Lo que sigue»: 7 tareas, las de «Ahora» primero
    h = html_de("paginaProyecto", [D, "ventas--cuentas"], problemas)
    if h is not None:
        s = seccion(h, "Lo que sigue")
        filas = lista_corta(problemas, "«Lo que sigue» de cuentas", s, "data-paso", 7, 12, "pasos", "Ver las 12")
        txt = [t for _, t in filas]
        esperado = AHORA + DESPUES[:1]
        if [any(e in t for t in txt[i:i + 1]) for i, e in enumerate(esperado)] != [True] * len(esperado):
            problemas.append(f"«Lo que sigue» no trae primero las seis de «Ahora» y luego la primera de «Después»: {txt}")
        st = texto(s)
        if "Ahora" not in st or "Después" not in st or st.find("Ahora") > st.find("Después"):
            problemas.append("«Lo que sigue» no pone el encabezado «Ahora» antes que «Después»")
        sh = re.search(r"<h3\b[^>]*>\s*Lo que sigue\s*</h3>\s*<small>(.*?)</small>", h, re.S)
        if not sh or "12 tareas" not in texto(sh.group(1)):
            problemas.append(f"la cabecera de «Lo que sigue» no dice «12 tareas»: {texto(sh.group(1)) if sh else 'sin <small>'}")
        # «Lo decidido»: 5, la más reciente primero, y la de «Por qué» largo con «Ver más»
        dec = seccion(h, "Lo decidido")
        ds = lista_corta(problemas, "«Lo decidido» de cuentas", dec, "data-decision", 5, 8, "decisiones", "Ver todas (8)")
        if ds and "Decisión número 8" not in ds[0][1]:
            problemas.append(f"«Lo decidido» no empieza por la más reciente: {ds[0][1]}")
        if "La primera frase dice el porqué." not in texto(dec):
            problemas.append("«Lo decidido» no trae la primera frase del porqué de la decisión larga")
        m = re.search(r"<details\b[^>]*>\s*<summary\b[^>]*>(.*?)</summary>(.*?)</details>", dec, re.S)
        if not m or texto(m.group(1)) != "Ver más" or "La segunda lo explica más." not in texto(m.group(2)):
            problemas.append("la decisión de porqué largo no guarda el resto tras un «Ver más» (<details>)")
        elif "La primera frase dice el porqué." in texto(m.group(2)):
            problemas.append("«Ver más» repite la primera frase, que ya está a la vista")
        # documentos
        docs = seccion(h, "Documentos")
        lista_corta(problemas, "«Documentos» de cuentas", docs, "data-doc", 7, 9, "docs-lista", "Ver los 9")
    h = html_de("paginaProyecto", [D, "ventas--cuentas", {"pasos": True, "decisiones": True, "docs_todos": True}], problemas)
    if h is not None:
        lista_corta(problemas, "«Lo que sigue» con todo a la vista", seccion(h, "Lo que sigue"), "data-paso", 12, 12, "pasos", "")
        lista_corta(problemas, "«Lo decidido» con todo a la vista", seccion(h, "Lo decidido"), "data-decision", 8, 8, "decisiones", "")
        lista_corta(problemas, "«Documentos» con todo a la vista", seccion(h, "Documentos"), "data-doc", 9, 9, "docs-lista", "")
    # el área: proyectos, lo decidido y documentos
    h = html_de("paginaArea", [D, "ventas"], problemas)
    if h is not None:
        lista_corta(problemas, "«Proyectos» de ventas", seccion(h, "Proyectos"), "data-proyecto", 7, 9, "proyectos", "Ver los 9")
        lista_corta(problemas, "«Lo decidido hace poco» de ventas", seccion(h, "Lo decidido hace poco"), "data-decision", 5, 8,
                    "decisiones", "Ver todas (8)")
        lista_corta(problemas, "«Documentos» de ventas", seccion(h, "Documentos"), "data-doc", 7, 9, "docs-lista", "Ver los 9")
    h = html_de("paginaArea", [D, "ventas", {"proyectos": True, "decisiones": True, "docs_todos": True}], problemas)
    if h is not None:
        lista_corta(problemas, "«Proyectos» de ventas con todo", seccion(h, "Proyectos"), "data-proyecto", 9, 9, "proyectos", "")
        lista_corta(problemas, "«Lo decidido hace poco» con todo", seccion(h, "Lo decidido hace poco"), "data-decision", 8, 8, "decisiones", "")
    # sin encabezados y con pocas: nada se corta
    D2 = muestra()
    h = html_de("paginaProyecto", [D2, "ventas--cuentas"], problemas)
    if h is not None:
        n = len([s for s in D2["proyectos"][0]["pasos"] if not str(s["texto"]).endswith(":")])
        lista_corta(problemas, "«Lo que sigue» de la muestra", seccion(h, "Lo que sigue"), "data-paso", min(7, n), n, "pasos",
                    f"Ver las {n}")
    return problemas


def fuentes(problemas):
    t = pagina_texto()
    for f, (fam, peso) in ARCHIVOS_FUENTE.items():
        if not (FUENTES / f).is_file():
            problemas.append(f"no está la fuente {FUENTES.relative_to(REPO)}/{f}")
        caras = [m.group(0) for m in re.finditer(r"@font-face\s*\{[^}]*\}", t) if f in m.group(0)]
        if len(caras) != 1:
            problemas.append(f"vista.html trae {len(caras)} @font-face con {f} (tiene que traer uno)")
            continue
        c = caras[0]
        if not re.search(r"url\(\s*[\"']?fuentes/" + re.escape(f), c):
            problemas.append(f"el @font-face de {f} no apunta a fuentes/{f} por ruta relativa")
        if not re.search(r"font-family\s*:\s*[\"']?" + re.escape(fam), c) or not re.search(r"font-weight\s*:\s*" + peso, c):
            problemas.append(f"el @font-face de {f} no es {fam} {peso}")
        if not re.search(r"font-display\s*:\s*swap", c):
            problemas.append(f"el @font-face de {f} no lleva font-display: swap")
    lic = FUENTES / "OFL.txt"
    if not lic.is_file() or "Open Font License" not in lic.read_text(encoding="utf-8", errors="replace"):
        problemas.append(f"no está el aviso de la OFL junto a las fuentes ({lic.relative_to(REPO)})")
    for var, fam in (("--display", "Space Grotesk"), ("--body", "Inter"), ("--mono", "JetBrains Mono")):
        m = re.search(re.escape(var) + r"\s*:\s*([^;]+);", t)
        if not m or not m.group(1).strip().strip("\"'").startswith(fam):
            problemas.append(f"{var} no empieza por {fam}: {m.group(1).strip() if m else 'no está'}")
    if re.search(r"url\(\s*[\"']?\s*(https?:)?//", t):
        problemas.append("vista.html carga una fuente de fuera")
    # datos.py pagina las publica junto a la página, con la versión en el nombre de su carpeta
    if not DATOS.is_file():
        raise flujo.Montaje(f"no está {DATOS}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p59-fuentes-"))
    atexit.register(shutil.rmtree, tmp, True)
    r = subprocess.run([sys.executable, "-I", str(DATOS), "pagina", str(VISTA), str(tmp / "pagina"), "--titulo", "Tablero Prueba"],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                       errors="replace", timeout=60)
    if r.returncode != 0:
        problemas.append(f"datos.py pagina salió con {r.returncode}: {r.stderr.strip()[-200:]}")
        return problemas
    try:
        arch = {a["as"]: a["path"] for a in json.loads(r.stdout)["archivos"]}
    except (ValueError, KeyError, TypeError):
        problemas.append(f"datos.py pagina no imprimió sus «archivos»: {r.stdout[:200]}")
        return problemas
    ver = re.search(r'const VERSION_TABLERO = "([0-9.]+)"', t).group(1)
    css = arch.get(f"vista-{ver}.css")
    for f in ARCHIVOS_FUENTE:
        nombre = f"fuentes-{ver}/{f}"
        if nombre not in arch:
            problemas.append(f"datos.py pagina no publica {nombre}: publica {sorted(arch)}")
        elif not pathlib.Path(arch[nombre]).is_file() or pathlib.Path(arch[nombre]).read_bytes() != (FUENTES / f).read_bytes():
            problemas.append(f"{nombre} no es la fuente del plugin")
    if css:
        c = pathlib.Path(css).read_text(encoding="utf-8")
        if re.search(r"url\(\s*[\"']?fuentes/", c) or f"fuentes-{ver}/" not in c:
            problemas.append(f"vista-{ver}.css no apunta a las fuentes publicadas en fuentes-{ver}/")
    else:
        problemas.append(f"datos.py pagina no publica vista-{ver}.css")
    return problemas


def lateral(problemas):
    D = muestra()
    D["proyectos"][0]["ultima_sesion"] = "2026-12-01"                 # cuentas: en curso
    D["proyectos"][2]["ultima_sesion"] = "2026-10-01"                 # soporte: parado (más de 30 días)
    D["proyectos"].append({"id": "ventas--viejo", "area": "ventas", "slug": "viejo", "nombre": "Viejo", "cerrado": True,
                           "pasos": [], "en_corto": "2026-09-01 · Proyecto terminado.", "decisiones": [], "sesiones": [],
                           "entregables": [], "escribe": True, "desarrollo": None, "ultima_sesion": "2026-09-01"})
    D["areas"][0]["proyectos"].append("ventas--viejo")
    D["verArchivado"] = True
    i = html_de("indice", [D, ""], problemas)
    if i is not None:
        puntos = {}
        for a, t in elementos(i, "data-go"):
            if a.get("data-go", "").startswith("a-") and re.search(r"\d", t):
                problemas.append(f"el área «{t}» lleva un número en el lateral: sin cuentas por área")
        for m in re.finditer(r"""data-go="p-([^"]+)"(.*?)</button>""", i, re.S):
            tag = re.search(r"<[^>]*\bdata-estado-proyecto=[^>]*>", m.group(2))
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag.group(0))) if tag else {}
            if "data-tip" not in a:
                puntos[m.group(1)] = None
                continue
            puntos[m.group(1)] = (a["data-estado-proyecto"], html.unescape(a["data-tip"]))
        for pid, est in (("ventas--cuentas", "en curso"), ("ventas--precios", "en pausa"), ("operacion--soporte", "parado"),
                         ("ventas--viejo", "cerrado")):
            x = puntos.get(pid)
            if not x:
                problemas.append(f"{pid} no lleva su punto de estado (data-estado-proyecto con data-tip) en el lateral")
            elif x[0] != est or not x[1].lower().startswith(est):
                problemas.append(f"el punto de {pid} dice {x}, no «{est}» con la palabra en su tooltip")
    for sinc, esperado in (("2026-12-03T09:00:00-06:00", "hoy"), ("2026-12-02T18:00:00-06:00", "1 d"),
                           ("2026-11-18T08:00:00-06:00", "15 d")):
        r = correr("edadTablero", [sinc, HOY], problemas)
        if r != esperado:
            problemas.append(f"edadTablero({sinc!r}, {HOY!r}) da {r!r}, no {esperado!r}")
    t = pagina_texto()
    m = re.search(r"function syncBtn\(\)\{(.*?)\n\}", t, re.S)
    if not m:
        problemas.append("vista.html no tiene syncBtn")
    else:
        if "sync-ico" not in m.group(1) or "edadTablero(" not in m.group(1):
            problemas.append("syncBtn no pinta el icono de sincronizar con la edad del tablero")
        if re.search(r"""[>?:]\s*["'`]Sincronizar["'`]""", m.group(1)):
            problemas.append("syncBtn aún pinta el botón con la palabra «Sincronizar»")
    if not re.search(r"\.app\{[^}]*grid-template-columns:\s*272px", t):
        problemas.append("el lateral no tiene el ancho de la 1.32.5 (272px)")
    return problemas


def maqueta(problemas):
    t = pagina_texto()
    m = re.search(r"\.crumb\{[^}]*margin-bottom:\s*(\d+)px", t)
    if not m or int(m.group(1)) < 20:
        problemas.append(f"bajo las migas quedan {m.group(1) if m else '?'}px: el espacio de la 1.32.5 es de 20px o más")
    for sel in ("main", "footer"):
        m = re.search(r"(?m)^" + sel + r"\{[^}]*max-width:\s*([0-9a-z.]+)", t)
        if not m or m.group(1) != "1180px":
            problemas.append(f"{sel} no se limita al «container» del sistema de diseño (1180px): {m.group(1) if m else 'sin max-width'}")
    for sel in (".lead", ".meta"):
        m = re.search(r"(?m)^" + re.escape(sel) + r"\{[^}]*max-width:\s*([0-9a-z.]+)", t)
        if not m or m.group(1) != "36rem":
            problemas.append(f"{sel} no se limita al «measure» del sistema de diseño (36rem)")
    return problemas


def escenarios(inf):
    inf.escenario("Short lists", listas([]))
    inf.escenario("Fonts of the design system, served by the board", fuentes([]))
    inf.escenario("Sidebar: status dots, the board's age, no counts", lateral([]))
    inf.escenario("Breadcrumb spacing and the body's width", maqueta([]))


if __name__ == "__main__":
    flujo.principal("P59", escenarios)
