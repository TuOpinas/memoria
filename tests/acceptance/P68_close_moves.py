#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026; los casos «Added:»
los decidió él el mismo día, en la sesión que encargó estas pruebas).

- Closing a project moves it (esencial). It goes to `<area>/_ARCHIVO/<proyecto>/`, and its `area/proyecto` and the
  identifiers of its decisions do not change. Opening a session on it finds it, and reopening moves it back.
- Added: the first move into `_ARCHIVO` raises the root's «Versión mínima del plugin».
- Added: a move whose destination already exists is refused.

Por close.py y open.py (plugins/decisionbits-local/skills/session/), como subprocesos con «python3 -I», sobre una raíz pequeña escrita
aquí en una carpeta temporal. Cómo se lee cada caso está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_close_moves.py (0 pasa, 1 falla, 2 no se montó).
"""
import atexit, datetime, itertools, json, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True   # no deja __pycache__ en la carpeta
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import flow  # noqa: E402  (solo Informe, Montaje y principal)

REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SESION = PLUGIN / "skills" / "session"
CERRAR, ABRIR, MANTENIMIENTO, PERMISOS = (SESION / n for n in ("close.py", "open.py", "maintenance.py", "permissions.py"))
ESPEJO, VERIFICAR = PLUGIN / "mirror.py", PLUGIN / "verify.sh"
GENERADOR = PLUGIN / "skills" / "board" / "build_view.py"
ANA, PEDRO, ROSA = "ana@prueba.mx", "pedro@prueba.mx", "rosa@prueba.mx"
CABECERA = "---\nestado: vigente\nactualizado: 2026-11-20\n---\n"
# lo que dice un lector cuando no encuentra algo
NO_ESTA = re.compile(r"no existe|no se encuentra|no se pudo leer|sin carpeta|no está|no hay carpeta|does not exist|is not found|could not be read", re.I)
_n = itertools.count(1)

VENTAS = ("ventas", "Las ventas", "Ana Pérez")
COMPRAS = ("compras", "Las compras", "Pedro Gil")
EVENTOS = ("eventos", "Archivada el 2026-11-01. Los eventos de la casa", "Ana Pérez")


# ---------- la raíz de muestra (la de P57 y P66, con la tabla de áreas de hoy: columna «Acceso») ----------
def hoy(menos=0):
    """El día de hoy (o de hace «menos» días) en la zona de la organización, como lo calcula close.py."""
    try:
        from zoneinfo import ZoneInfo
        d = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date()
    except Exception as ex:   # sin zoneinfo o sin tzdata no se puede calcular la fecha del cierre
        raise flow.Montaje(f"no se carga la zona America/Mexico_City: {ex}")
    return (d - datetime.timedelta(days=menos)).isoformat()


def guia(areas=(VENTAS, COMPRAS), extra=""):
    filas = "".join(f"| {a} | {q} | {r} | — | abierta |\n" for a, q, r in areas)
    return (CABECERA + "# Prueba · esta carpeta\n\n## Qué es\nUna organización de prueba.\n\n## Áreas\n"
            "| Área | Qué lleva | Responsable | Colabora | Acceso |\n|---|---|---|---|---|\n" + filas +
            "\n## Quién responde por qué\n- Contexto común: Ana Pérez (ana@prueba.mx).\n\n"
            "## Quién es quién\n- Ana Pérez · ana@prueba.mx\n- Pedro Gil · pedro@prueba.mx\n- Rosa Díaz · rosa@prueba.mx\n"
            + extra)


def area_md(titulo, proyectos, estatus="2026-11-20 · **En marcha.**"):
    lineas = "".join(f"- `{p}/` — {d}\n" for p, d in proyectos)
    return CABECERA + f"# {titulo}\n\n## Estatus\n{estatus}\n\n## Proyectos\n{lineas}"


def paquete(ruta, titulo, estatus="2026-11-20 · **Empezado.**", pasos="- Escribir el plan.\n", responsable="Ana Pérez",
            colabora=None, fecha="2026-11-20"):
    """Un proyecto entero: proyecto.md, decisiones.md, sesiones.md y sus carpetas (las claves que acaban en «/»)."""
    cab = CABECERA.replace("2026-11-20", fecha)
    quien = f"Responsable: {responsable}\n" + (f"Colabora: {colabora}\n" if colabora else "")
    return {
        f"{ruta}/proyecto.md": cab + f"# {titulo}\n\n## Estatus\n{estatus}\n\n## Objetivo\nHacer {titulo.lower()}.\n\n"
                               f"## Siguientes pasos\n{pasos}\n## Quién participa\n{quien}",
        f"{ruta}/decisiones.md": cab + f"# Decisiones\n\n## {fecha} · Se hace {titulo.lower()}\nDecidió: {responsable}\n"
                                 "Por qué: hace falta.\n",
        f"{ruta}/sesiones.md": cab + f"# Sesiones\n\n## {fecha}\nTema: arranque.\nAvances: empezado.\n"
                               f"Sesión de: {responsable} · plugin 2.0.0\n",
        f"{ruta}/entregables/": None, f"{ruta}/taller/": None, f"{ruta}/fuentes/": None,
    }


def raiz_nueva(archivos, *scripts):
    """Escribe la raíz en una carpeta temporal nueva. «scripts»: los que el caso corre, que tienen que estar."""
    for f in scripts:
        if not f.is_file():
            raise flow.Montaje(f"no está {f.relative_to(REPO)}")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="aceptacion-p68-"))
    atexit.register(shutil.rmtree, tmp, True)
    raiz = tmp / "raiz"
    raiz.mkdir()
    for ruta, texto in archivos.items():
        p = raiz / ruta
        if ruta.endswith("/"):
            p.mkdir(parents=True, exist_ok=True)
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(texto, encoding="utf-8")
    return raiz


def foto(raiz):
    """Cada archivo y carpeta de la raíz con su contenido: para ver que no se escribió ni movió nada."""
    return {p.relative_to(raiz).as_posix() + ("/" if p.is_dir() else ""): (None if p.is_dir() else p.read_bytes())
            for p in sorted(raiz.rglob("*"))}


def distinto(antes, despues):
    """Las rutas que aparecieron, desaparecieron o cambiaron de contenido entre dos fotos."""
    return sorted(k for k in set(antes) | set(despues) if k not in antes or k not in despues or antes[k] != despues[k])


# ---------- correr los scripts ----------
def corre(*args, programa=None):
    """Corre un script del plugin con «python3 -I» (o con «bash» si programa="bash") desde la raíz del repositorio."""
    cmd = ["bash", *map(str, args)] if programa == "bash" else [sys.executable, "-I", *map(str, args)]
    try:
        r = subprocess.run(cmd, cwd=str(REPO), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, errors="replace", timeout=180)
    except subprocess.TimeoutExpired:
        return None, "pasó de 180 segundos"
    return r.returncode, r.stdout


def ultimo_json(out):
    try:
        j = json.loads((out or "").strip().splitlines()[-1])
        return j if isinstance(j, dict) else {}
    except (ValueError, IndexError):
        return {}


def cerrar(raiz, proyecto, cambios, cuenta=ANA):
    f = raiz.parent / f"cambios-{next(_n)}.json"
    f.write_text(json.dumps(cambios, ensure_ascii=False), encoding="utf-8")
    rc, out = corre(CERRAR, raiz, proyecto, f, "--cuenta", cuenta, "--cualquier-fecha", "--sin-rotar")
    return rc, out, ultimo_json(out)


def sesion(h, tema="el cierre", quien="Ana Pérez"):
    return f"## {h}\nTema: {tema}.\nAvances: hecho.\nSesión de: {quien} · plugin 2.0.0"


def movido(j, de, a):
    return any(isinstance(m, dict) and m.get("de") == de and m.get("a") == a for m in (j.get("movidos") or []))


def encabezados(p):
    return re.findall(r"^## \d{4}-\d{2}-\d{2} · .*$", p.read_text(encoding="utf-8"), re.M) if p.is_file() else None


def bloque(out, nombre):
    """El bloque «=== NOMBRE …» de una salida, hasta el siguiente «=== »."""
    m = re.search(r"^=== " + re.escape(nombre) + r".*?(?=^=== |\Z)", out or "", re.M | re.S)
    return m.group(0) if m else ""


def corto(out):
    """Lo último que dijo un script: del JSON de close.py, su «error» o lo que escribió y movió."""
    j = ultimo_json(out or "")
    if j:
        return (f"error «{str(j['error'])[:300]}»" if j.get("error")
                else f"escritos {j.get('escritos')!r}, movidos {j.get('movidos')!r}")
    return " | ".join(l for l in (out or "").strip().splitlines()[-3:])[:400]


# ---------- los casos ----------
PROYECTO, ARCHIVADO = "ventas/campana", "ventas/_ARCHIVO/campana"


def muestra(guia_extra=""):
    a = {"guia.md": guia(extra=guia_extra), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete(PROYECTO, "Campaña"))
    a[f"{PROYECTO}/decisiones.md"] = (CABECERA + "# Decisiones\n\n## 2026-11-25 · El plan va por correo\nDecidió: Ana Pérez\n"
                                      "Por qué: llega a más gente.\n\n## 2026-11-20 · Se hace la campaña\nDecidió: Ana Pérez\n"
                                      "Por qué: hace falta.\n")
    return a


def cierre(h):
    return {"sesion": sesion(h, "el cierre de la campaña"),
            "proyecto": {"estatus": f"{h} · **Proyecto terminado el {h}.** Cumplió su objetivo."}}


def cerrar_mueve(p):
    h = hoy()
    raiz = raiz_nueva(muestra(), CERRAR, ABRIR)
    antes = encabezados(raiz / PROYECTO / "decisiones.md")
    rc, out, j = cerrar(raiz, PROYECTO, cierre(h))
    if rc != 0:
        p.append(f"el cierre salió con {rc}, no con 0: {corto(out)}")
    pm = raiz / ARCHIVADO / "proyecto.md"
    if not pm.is_file():
        p.append(f"tras cerrar, no existe {ARCHIVADO}/proyecto.md")
    elif f"**Proyecto terminado el {h}.**" not in pm.read_text(encoding="utf-8"):
        p.append(f"{ARCHIVADO}/proyecto.md no lleva el Estatus nuevo («Proyecto terminado el {h}.»)")
    if (raiz / PROYECTO).exists():
        p.append(f"tras cerrar, {PROYECTO} sigue a la vista")
    if not movido(j, PROYECTO, ARCHIVADO):
        p.append(f"el JSON no trae «movidos» con {{de: {PROYECTO}, a: {ARCHIVADO}}}: {j.get('movidos')!r}")
    despues = encabezados(raiz / ARCHIVADO / "decisiones.md")
    if despues != antes:
        p.append(f"los encabezados «## fecha · título» de decisiones.md cambiaron o no están en {ARCHIVADO}: {despues!r}")
    # la apertura lo encuentra por su area/proyecto de siempre
    rc, out = corre(ABRIR, raiz, PROYECTO, "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py {PROYECTO} salió con {rc}: {corto(out)}")
    if not re.search(r"^=== PROJECT ventas/campana/proyecto\.md\s*$", out or "", re.M):
        p.append("la apertura no imprime «=== PROJECT ventas/campana/proyecto.md» (la ruta lógica, sin _ARCHIVO)")
    falta = [l for l in (out or "").splitlines() if NO_ESTA.search(l) and re.search(r"campana|proyecto", l)]
    if falta:
        p.append(f"la apertura dice que el proyecto no está: «{falta[0][:200]}»")
    # reabrir lo devuelve a la vista: un Estatus que no empieza por una marca de cierre
    rc, out, j = cerrar(raiz, PROYECTO, {"sesion": sesion(h, "se retoma la campaña"),
                                         "proyecto": {"estatus": f"{h} · **Se retoma el proyecto.** Hay una segunda campaña."}})
    if rc != 0:
        p.append(f"reabrir salió con {rc}, no con 0: {corto(out)}")
    if not (raiz / PROYECTO / "proyecto.md").is_file():
        p.append(f"tras reabrir, no existe {PROYECTO}/proyecto.md")
    if (raiz / ARCHIVADO).exists():
        p.append(f"tras reabrir, {ARCHIVADO} sigue existiendo")
    if not movido(j, ARCHIVADO, PROYECTO):
        p.append(f"reabrir no trae «movidos» con {{de: {ARCHIVADO}, a: {PROYECTO}}}: {j.get('movidos')!r}")


def version(texto):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", texto or "")
    return tuple(int(x) for x in m.groups()) if m else None


def minima(raiz):
    """La versión con la que empieza el primer párrafo de la sección «Versión mínima del plugin» de guia.md, o None."""
    m = re.search(r"^## Versión mínima del plugin[ \t]*\n+[ \t]*(\d+\.\d+\.\d+)",
                  (raiz / "guia.md").read_text(encoding="utf-8"), re.M)
    return version(m.group(1)) if m else None


def sube_la_minima(p):
    if not CERRAR.is_file():
        raise flow.Montaje(f"no está {CERRAR.relative_to(REPO)}")
    m = re.search(r'^ESTE_PLUGIN\s*=\s*"(\d+\.\d+\.\d+)"', CERRAR.read_text(encoding="utf-8"), re.M)
    if not m:
        raise flow.Montaje("close.py no tiene la línea ESTE_PLUGIN = \"x.y.z\" que pone release.sh")
    esperada = min((2, 0, 0), version(m.group(1)))
    texto = ".".join(map(str, esperada))
    h = hoy()
    for caso, extra in (("sin la sección", ""),
                        ("con una más baja (1.26.0)",
                         "\n## Versión mínima del plugin\n1.26.0. Con un plugin anterior, esta carpeta se lee y se consulta, "
                         "pero no se escribe nada.\n")):
        raiz = raiz_nueva(muestra(extra), CERRAR)
        rc, out, j = cerrar(raiz, PROYECTO, cierre(h))
        if rc != 0 or not (raiz / ARCHIVADO).is_dir():
            p.append(f"{caso}: el cierre no movió el proyecto a {ARCHIVADO} (salió con {rc}): {corto(out)}")
        v = minima(raiz)
        if v != esperada:
            p.append(f"{caso}: tras el primer movimiento a _ARCHIVO, guia.md no dice «Versión mínima del plugin» {texto} "
                     f"(el mínimo de 2.0.0 y ESTE_PLUGIN de close.py): dice {'.'.join(map(str, v)) if v else 'nada'}")


def destino_ocupado(p):
    a = muestra()
    a[f"{ARCHIVADO}/proyecto.md"] = (CABECERA + "# Campaña de 2025\n\n## Estatus\n"
                                     "2025-12-20 · **Proyecto terminado el 2025-12-20.**\n")
    raiz = raiz_nueva(a, CERRAR)
    antes = foto(raiz)
    rc, out, j = cerrar(raiz, PROYECTO, cierre(hoy()))
    if rc == 0:
        p.append(f"con {ARCHIVADO}/ ya ocupado, el cierre salió con 0: tenía que rechazarse")
    if not j.get("error"):
        p.append(f"el JSON no trae «error»: {corto(out)}")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"con el destino ocupado se escribió o movió algo: {', '.join(cambios[:6])}")


def escenarios(inf):
    p = []
    cerrar_mueve(p)
    inf.escenario("Closing a project moves it (esencial)", p)
    p = []
    sube_la_minima(p)
    inf.escenario("Added: the first move into _ARCHIVO raises the root's «Versión mínima del plugin»", p)
    p = []
    destino_ocupado(p)
    inf.escenario("Added: a move whose destination already exists is refused", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
