#!/usr/bin/env python3
"""P47 · «base», titles and the repository question: los escenarios 4 a 8, los títulos al abrir (escenarios aprobados:
Juanjo Jiménez-Alfaro, 2026-11-29, en el plan).

- The list carries the board's title (aprobado otra vez: shared-memory/plugin-memoria#2026-11-30, Juanjo
  Jiménez-Alfaro, 2026-11-30). Dado a root whose `shared-memory/product-design/proyecto.md` is titled «Platform» and
  `shared-memory/plugin-memoria/proyecto.md` «Plugin», Cuando the complete opening runs without a project, Entonces each
  project's line carries its title as the board shows it beside its folder: «Platform» (`shared-memory/product-design/`);
  the minimal opening opens no proyecto.md, and its answer says that a name the request uses and its list does not have
  is tried as a title with the complete opening.
- The opening finds a project by its title. Dado that root, Cuando the opening runs with «Platform», or «plugin» in
  another case, in place of `area/proyecto`, Entonces it opens `shared-memory/product-design`, or
  `shared-memory/plugin-memoria`, as if given its folder; `area/proyecto` still works as today.
- A title two projects share opens neither. Dado two projects titled «Website» in different areas, Cuando the opening
  runs with «Website», Entonces it opens neither, says the title is in both and names their folders, and asks which one.
- A title no project has. Dado no project titled «Ventas», Cuando the opening runs with «Ventas», Entonces it says
  «Ventas» is not found and asks which project opens, with the list, as it does today with a folder that does not exist.
- A restricted project the account cannot read is not found by its title. Dado a restricted project this account cannot
  read, Cuando the opening lists projects or is given that project's title, Entonces its title is neither shown nor
  matched; its line stays as today, with only its name and its responsible.

Por la apertura de sesión (plugins/memoria/skills/sesion/abrir.py) con --cuenta, como P23 y P35, sobre la raíz de muestra
de P05_lectores.py escrita en una carpeta temporal, con un área «shared-memory» añadida (TITULOS, abajo), y lo que
imprime: la sección «=== PROYECTOS POR ÁREA», la sección «=== PROYECTO <ruta>» y la «=== RESPUESTA». Que la
conversación lo diga así queda para la verificación: lo dice RESUMEN.md.
Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P47_titulos.py (0 pasa, 1 falla, 2 no se montó).
P47_pregunta_del_repositorio.py importa de aquí cómo se abre y se lee la apertura.
"""
import atexit, json, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from P05_lectores import MUESTRA, flujo  # noqa: E402  (la raíz de muestra, una sola copia; flujo: Informe, principal y Montaje)

REPO = AQUI.parents[1]
ABRIR = REPO / "plugins" / "memoria" / "skills" / "sesion" / "abrir.py"
ANA, LUIS = "ana@muestra.mx", "luis@muestra.mx"   # Ana responde por las dos áreas; Luis colabora solo en shared-memory


# Cuenta los proyecto.md que abre la apertura, como pruebas/sesion/probar_abrir.py en «En una raíz migrada, la apertura
# mínima no baja a los proyectos (1.22.1)»: un audit hook de «open» en el mismo proceso, que corre abrir.py con runpy.
# Imprime al final una línea propia (LEIDOS) y el código de salida de la apertura (SALIDA), que abrir() separa de lo demás
LEIDOS, SALIDA = "@@P47-LEIDOS@@ ", "@@P47-SALIDA@@ "
CONTAR = (
    "import os, sys, runpy\n"
    "n = [0]\n"
    "def h(ev, args):\n"
    "    if ev == 'open' and args and isinstance(args[0], (str, bytes, os.PathLike)):\n"
    "        if os.path.basename(os.fsdecode(args[0])) == 'proyecto.md': n[0] += 1\n"
    "sys.addaudithook(h)\n"
    "sys.argv = sys.argv[1:]\n"
    "cod = 0\n"
    "try:\n    runpy.run_path(sys.argv[0], run_name='__main__')\n"
    "except SystemExit as e:\n    cod = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)\n"
    "sys.stdout.flush()\n"
    f"print({LEIDOS!r} + str(n[0]))\n"
    f"print({SALIDA!r} + str(cod))\n")


def abrir(argumentos, cuenta, cambios=(), muestra=None, contar=False):
    """Escribe la muestra (MUESTRA si no se da otra) en una carpeta temporal, le hace los cambios (ruta, texto que está una
    sola vez, texto nuevo) y corre la apertura del plugin con esos argumentos tras la raíz y «--cuenta», desde la raíz del
    repositorio. Devuelve (código de salida, salida); con contar=True, (código de salida, salida, proyecto.md abiertos)."""
    if not ABRIR.is_file():
        raise flujo.Montaje(f"no está la apertura de sesión en {ABRIR}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p47-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    for ruta, texto in (muestra or MUESTRA).items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    for ruta, viejo, nuevo in cambios:
        p = raiz / ruta
        texto = p.read_text(encoding="utf-8")
        if texto.count(viejo) != 1:
            raise flujo.Montaje(f"{ruta} de la muestra no tiene una sola vez «{viejo.strip()[:60]}»")
        p.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
    # sin tope propio: lo pone correr.py, que corta la corrida entera y la da por no corrida (2), no por fallada
    previo = [sys.executable, "-I", "-c", CONTAR] if contar else [sys.executable, "-I"]
    r = subprocess.run(previo + [str(ABRIR), str(raiz)] + list(argumentos) + ["--cuenta", cuenta],
                       cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace")
    if not contar:
        return r.returncode, r.stdout
    lineas, leidos, cod = [], None, None
    for l in r.stdout.splitlines():
        if l.startswith(LEIDOS):
            leidos = int(l[len(LEIDOS):])
        elif l.startswith(SALIDA):
            cod = int(l[len(SALIDA):])
        else:
            lineas.append(l)
    if leidos is None or cod is None:
        ultimas = [l for l in r.stdout.splitlines() if l.strip()][-3:]
        raise flujo.Montaje(f"la apertura con el contador de proyecto.md no terminó (salió con {r.returncode}): "
                            f"{' | '.join(ultimas)}")
    return cod, "\n".join(lineas), leidos


def seccion(salida, empieza):
    """El texto de la primera sección cuya línea «=== …» empieza así, hasta la siguiente «=== » o el final; None si no
    la hay."""
    dentro, out = False, []
    for l in (salida or "").splitlines():
        if l.startswith("=== "):
            if dentro:
                break
            dentro = l.startswith(empieza)
            continue
        if dentro:
            out.append(l)
    return "\n".join(out) if dentro else None


def cabeceras(salida):
    return [l for l in (salida or "").splitlines() if l.startswith("=== ")]


def sale_con_0(rc, salida, que, problemas):
    if rc != 0:
        ultimas = [l for l in (salida or "").splitlines() if l.strip()][-3:]
        problemas.append(f"{que}: la apertura salió con {rc}, no con 0: {' | '.join(ultimas)}")
        return False
    return True


def respuesta(salida, que, problemas):
    texto = seccion(salida, "=== RESPUESTA")
    if texto is None:
        problemas.append(f"{que}: la apertura no imprimió ninguna sección «=== RESPUESTA»")
    return texto


def pasos(texto):
    """Los pasos numerados de la RESPUESTA: cada uno desde su línea «N. » hasta la siguiente o el final."""
    out = []
    for l in (texto or "").splitlines():
        if re.match(r"^\s*\d+\.\s", l):
            out.append(l.strip())
        elif out and l.strip():
            out[-1] += "\n" + l.strip()
    return out


# ---------- la muestra de los títulos: MUESTRA con un área shared-memory y cinco proyectos más ----------
GUIA, AREA_VENTAS, AREA_SM = "guia.md", "ventas/area.md", "shared-memory/area.md"
PORTAL_MD = MUESTRA["ventas/portal/proyecto.md"]
# (carpeta, título: el primer «# » de su proyecto.md, línea del bloque «Proyectos» de su area.md). Las descripciones no
# contienen el título, para que la línea lo lleve solo si la apertura lo pone
TITULOS = (
    ("ventas/portal", "Portal", "- `portal/` — Los pedidos en línea"),
    ("ventas/campana", "Campaña", "- `campana/` — La campaña de fin de año"),
    ("ventas/sitio", "Website", "- `sitio/` — Las páginas de la tienda"),
    ("shared-memory/product-design", "Platform", "- `product-design/` — El diseño de producto"),
    ("shared-memory/plugin-memoria", "Plugin", "- `plugin-memoria/` — La memoria del método"),
    ("shared-memory/website", "Website", "- `website/` — Las páginas de la organización"),
)
# El restringido: «# Ronda», en una carpeta que no se llama como su título, responsable Ana; Luis no puede leerlo
RONDA, RONDA_CARPETA = "Ronda", "shared-memory/interno"
RONDA_LINEA = "- `interno/` — restringido: responsable Ana Pérez. Lo interno de la organización"


MIGRADA = "Responsable y colaboradores: en la tabla de áreas de guia.md."


def muestra_titulos():
    m = dict(MUESTRA)
    fila = "| ventas | Las ventas | Ana Pérez | — | todos |\n"
    m[GUIA] = m[GUIA].replace(fila, fila + "| shared-memory | La memoria compartida | Ana Pérez | Luis Gómez | todos |\n")
    m[GUIA] = m[GUIA].replace("- Luis Gómez · sin cuenta\n", "- Luis Gómez · luis@muestra.mx\n")
    if "shared-memory" not in m[GUIA] or LUIS not in m[GUIA]:
        raise flujo.Montaje("guia.md de la muestra no tiene la fila de ventas o la línea de Luis Gómez que esta prueba cambia")
    bloques = {"ventas": [], "shared-memory": []}
    for carpeta, titulo, linea in TITULOS:
        area = carpeta.split("/")[0]
        bloques[area].append(linea)
        if carpeta != "ventas/portal" and carpeta != "ventas/campana":
            if PORTAL_MD.count("\n# Portal\n") != 1:
                raise flujo.Montaje("ventas/portal/proyecto.md de la muestra no tiene una sola vez «# Portal»")
            m[carpeta + "/proyecto.md"] = PORTAL_MD.replace("\n# Portal\n", f"\n# {titulo}\n")
            m[carpeta + "/decisiones.md"] = "# Decisiones\n"
            m[carpeta + "/sesiones.md"] = "# Sesiones\n"
    m[RONDA_CARPETA + "/proyecto.md"] = PORTAL_MD.replace("\n# Portal\n", f"\n# {RONDA}\n")
    m[RONDA_CARPETA + "/decisiones.md"] = "# Decisiones\n"
    m[RONDA_CARPETA + "/sesiones.md"] = "# Sesiones\n"
    bloques["shared-memory"].append(RONDA_LINEA)
    m[AREA_VENTAS] = m[AREA_VENTAS] + "\n## Proyectos\n" + "\n".join(bloques["ventas"]) + "\n"
    m[AREA_SM] = ('---\nestado: vigente\nactualizado: 2026-11-20\naportacion: "La memoria compartida de la organización '
                  'de muestra."\nbasado_en: []\n---\n\n# Memoria compartida\n\n## Proyectos\n'
                  + "\n".join(bloques["shared-memory"]) + "\n")
    # Una raíz migrada, como pide el contador de la 1.22.1: cada area.md dice en su «## Quién participa» que el
    # responsable y los colaboradores están en la tabla de áreas de guia.md (si no tiene la sección, va al final)
    for ruta in (AREA_VENTAS, AREA_SM):
        if "## Quién participa\n" in m[ruta]:
            if MIGRADA not in m[ruta]:
                m[ruta] = m[ruta].replace("## Quién participa\n", "## Quién participa\n" + MIGRADA + "\n", 1)
        else:
            m[ruta] = m[ruta].rstrip("\n") + "\n\n## Quién participa\n" + MIGRADA + "\n"
    return m


_MUESTRA_TITULOS = []


def abrir_t(argumentos, cuenta=ANA, contar=False):
    """La apertura sobre la muestra de los títulos (se arma una vez, dentro de la prueba)."""
    if not _MUESTRA_TITULOS:
        _MUESTRA_TITULOS.append(muestra_titulos())
    return abrir(argumentos, cuenta, muestra=_MUESTRA_TITULOS[0], contar=contar)


def minima(cuenta, problemas):
    """La apertura mínima sin proyecto (decisión shared-memory/plugin-memoria#2026-11-30): no abre ningún proyecto.md, y
    una línea de lo que sigue a «=== RESPUESTA» dice «título» y «sesión completa» (un nombre que la petición usa y su
    lista no tiene se prueba como título con la apertura completa)."""
    que = f"con {cuenta}, sin proyecto, mínima"
    rc, salida, leidos = abrir_t(["--minima"], cuenta, contar=True)
    if not sale_con_0(rc, salida, que, problemas):
        return
    if leidos:
        problemas.append(f"{que}: la apertura abrió {leidos} archivo(s) «proyecto.md», y no abre ninguno")
    if "=== RESPUESTA" not in salida:
        problemas.append(f"{que}: la apertura no imprimió ninguna sección «=== RESPUESTA»")
        return
    despues = salida.split("=== RESPUESTA", 1)[1].splitlines()
    if not any("título" in l.lower() and "sesión completa" in l.lower() for l in despues):
        problemas.append(f"{que}: ninguna línea después de «=== RESPUESTA» dice «título» y «sesión completa»: "
                         f"{json.dumps(chr(10).join(despues), ensure_ascii=False)[:500]}")


def lista(salida, que, problemas):
    """Las líneas de la sección «=== PROYECTOS POR ÁREA»; None (con el porqué) si no la hay."""
    texto = seccion(salida, "=== PROYECTOS POR ÁREA")
    if texto is None:
        problemas.append(f"{que}: la apertura no imprimió la sección «=== PROYECTOS POR ÁREA»")
        return None
    return [l for l in texto.splitlines() if l.strip()]


def linea_de(lineas, carpeta, que, problemas):
    """La línea de la lista que nombra la carpeta del proyecto («shared-memory/product-design/»)."""
    con = [l for l in lineas if carpeta + "/" in l]
    if not con:
        problemas.append(f"{que}: ninguna línea de «PROYECTOS POR ÁREA» nombra «{carpeta}/»: "
                         f"{json.dumps(lineas, ensure_ascii=False)[:400]}")
        return None
    return con[0]


def con_titulo(lineas, carpeta, titulo, que, problemas):
    l = linea_de(lineas, carpeta, que, problemas)
    if l is not None and titulo not in l:
        problemas.append(f"{que}: la línea de «{carpeta}/» no lleva su título «{titulo}»: {l.strip()[:200]}")


def abre(rc, salida, carpeta, que, problemas):
    """La apertura sale con 0 y trae «=== PROYECTO <carpeta>/proyecto.md». Devuelve el texto de esa sección o None."""
    if not sale_con_0(rc, salida, que, problemas):
        return None
    cab = f"=== PROYECTO {carpeta}/proyecto.md"
    if cab not in cabeceras(salida):
        problemas.append(f"{que}: la apertura no trae «{cab}»; sus secciones son "
                         f"{json.dumps(cabeceras(salida), ensure_ascii=False)[:400]}")
        return None
    return seccion(salida, cab)


def no_abre(rc, salida, que, problemas):
    """Sale con 0, como hoy con una carpeta que no existe, y no trae ninguna sección «=== PROYECTO <ruta>». Devuelve la
    RESPUESTA o None."""
    if not sale_con_0(rc, salida, que, problemas):
        return None
    abiertas = [c for c in cabeceras(salida) if c.startswith("=== PROYECTO ")]
    if abiertas:
        problemas.append(f"{que}: la apertura abre un proyecto: {json.dumps(abiertas, ensure_ascii=False)}")
    return respuesta(salida, que, problemas)


def no_se_encuentra(texto, titulo, que, problemas):
    """La RESPUESTA dice que «<título>» no se encuentra y pregunta cuál se abre, como hoy con una carpeta que no existe."""
    if texto is None:
        return
    for f in (f"«{titulo}»", "no se encuentra", "cuál se abre"):
        if f.lower() not in texto.lower():
            problemas.append(f"{que}: la RESPUESTA no dice «{f}»: {json.dumps(texto, ensure_ascii=False)[:500]}")


def escenarios(inf):
    # 4 · La lista lleva el título del tablero (aprobado otra vez, shared-memory/plugin-memoria#2026-11-30), con la
    #     cuenta de Ana (que puede leer las dos áreas). Completa sin proyecto: la línea de cada proyecto nombra su carpeta
    #     y lleva su título. Mínima: no abre ningún proyecto.md, y su respuesta dice que un nombre que la lista no tiene se
    #     prueba como título con la apertura completa (minima())
    problemas = []
    rc, salida = abrir_t([])
    if sale_con_0(rc, salida, "sin proyecto, completa", problemas):
        lineas = lista(salida, "sin proyecto, completa", problemas)
        for carpeta, titulo, _ in (TITULOS if lineas is not None else ()):
            con_titulo(lineas, carpeta, titulo, "sin proyecto, completa", problemas)
    minima(ANA, problemas)
    inf.escenario("The list carries the board's title", problemas)

    # 5 · La apertura encuentra un proyecto por su título: «Platform» y «plugin» (en otra caja que «# Plugin») abren su
    #     proyecto, con la misma sección «=== PROYECTO» que con la carpeta; con la carpeta, como hoy
    problemas = []
    for titulo, carpeta in (("Platform", "shared-memory/product-design"), ("plugin", "shared-memory/plugin-memoria")):
        por_carpeta = abre(*abrir_t([carpeta]), carpeta, f"con «{carpeta}»", problemas)
        por_titulo = abre(*abrir_t([titulo]), carpeta, f"con «{titulo}»", problemas)
        if por_carpeta is not None and por_titulo is not None and por_carpeta != por_titulo:
            problemas.append(f"con «{titulo}», la sección «=== PROYECTO {carpeta}/proyecto.md» no es la misma que con "
                             f"«{carpeta}»")
    inf.escenario("The opening finds a project by its title", problemas)

    # 6 · Un título de dos proyectos no abre ninguno: «Website», el de ventas/sitio y el de shared-memory/website. Sale
    #     con 0, sin «=== PROYECTO <ruta>», y la RESPUESTA nombra las dos carpetas y pide elegir, sin decir «no se
    #     encuentra» (eso es de un título que no existe)
    problemas = []
    texto = no_abre(*abrir_t(["Website"]), "con «Website»", problemas)
    if texto is not None:
        for carpeta in ("ventas/sitio", "shared-memory/website"):
            if carpeta not in texto:
                problemas.append(f"con «Website», la RESPUESTA no nombra «{carpeta}»: "
                                 f"{json.dumps(texto, ensure_ascii=False)[:500]}")
        if not any(f in texto.lower() for f in ("cuál", "elige", "elegir")):
            problemas.append(f"con «Website», la RESPUESTA no pide elegir («cuál», «elige» o «elegir»): "
                             f"{json.dumps(texto, ensure_ascii=False)[:500]}")
        if "no se encuentra" in texto.lower():
            problemas.append(f"con «Website», que tienen dos proyectos, la RESPUESTA dice «no se encuentra», como con un "
                             f"título que no existe: {json.dumps(texto, ensure_ascii=False)[:500]}")
    inf.escenario("A title two projects share opens neither", problemas)

    # 7 · Un título que ningún proyecto tiene: «Ventas», que es el título del área, no de un proyecto. Como hoy con una
    #     carpeta que no existe: sale con 0, sin «=== PROYECTO <ruta>», y la RESPUESTA dice que «Ventas» no se encuentra
    #     y pregunta cuál se abre
    problemas = []
    texto = no_abre(*abrir_t(["Ventas"]), "con «Ventas»", problemas)
    no_se_encuentra(texto, "Ventas", "con «Ventas»", problemas)
    inf.escenario("A title no project has", problemas)

    # 8 · Un restringido que la cuenta no puede leer no se encuentra por su título: Luis, que colabora en shared-memory
    #     pero no es el responsable de «Ronda» (shared-memory/interno). En la lista, su línea sigue como hoy, con su
    #     nombre y su responsable, y ninguna línea lleva «Ronda»; con «Ronda», como un título que no existe. Añadido: en
    #     la lista completa de Luis, la línea de shared-memory/product-design lleva «Platform» (sin esto la fila pasaría
    #     con una lista sin ningún título); en la mínima, lo del escenario 4 (minima()) en lugar de «Platform»
    problemas = []
    for argumentos, que in (([], "completa"), (["--minima"], "mínima")):
        rc, salida = abrir_t(argumentos, LUIS)
        if not sale_con_0(rc, salida, f"con {LUIS}, sin proyecto, {que}", problemas):
            continue
        lineas = lista(salida, f"con {LUIS}, sin proyecto, {que}", problemas)
        if lineas is None:
            continue
        l = linea_de(lineas, RONDA_CARPETA, f"con {LUIS}, {que}", problemas)
        if l is not None and "restringido: responsable Ana Pérez" not in l:
            problemas.append(f"con {LUIS}, {que}: la línea de «{RONDA_CARPETA}/» no sigue con «restringido: "
                             f"responsable Ana Pérez»: {l.strip()[:200]}")
        con_ronda = [x for x in lineas if RONDA in x]
        if con_ronda:
            problemas.append(f"con {LUIS}, {que}: la lista muestra el título «{RONDA}», que esta cuenta no puede leer: "
                             f"{json.dumps(con_ronda, ensure_ascii=False)}")
        if que == "completa":
            con_titulo(lineas, "shared-memory/product-design", "Platform", f"con {LUIS}, {que}", problemas)
    minima(LUIS, problemas)
    texto = no_abre(*abrir_t([RONDA], LUIS), f"con {LUIS} y «{RONDA}»", problemas)
    no_se_encuentra(texto, RONDA, f"con {LUIS} y «{RONDA}»", problemas)
    inf.escenario("A restricted project the account cannot read is not found by its title", problemas)


if __name__ == "__main__":   # P47_pregunta_del_repositorio.py importa de aquí abrir, seccion, respuesta y pasos
    flujo.principal("P47", escenarios)
