#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026; el caso «Added:»
lo decidió él el mismo día, en la sesión que encargó estas pruebas).

- A dormant project is offered three ways out: resume, pause with a review date, or archive without finishing. It is
  closed only with its responsible's decision, which says which steps are dropped and which pass to another project.
- Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el AAAA-MM-DD.»

Por open.py y close.py, como subprocesos, sobre una raíz pequeña escrita aquí en una carpeta temporal: `ventas/portal`,
con su última sesión hace 60 días, dos pasos abiertos y «Colabora: Rosa Díaz», y `ventas/pausado`, igual pero «en pausa».
Cómo se lee está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_stalled_project.py (0 pasa, 1 falla, 2 no se montó).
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
PORTAL, ARCHIVADO = "ventas/portal", "ventas/_ARCHIVO/portal"
PASOS = "- Paso A: diseñar las pantallas.\n- Paso B: elegir el proveedor del portal.\n"


def muestra():
    hace = hoy(60)
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("portal", "el portal de clientes"), ("pausado", "el catálogo impreso")]),
         "compras/area.md": area_md("Compras", [("proveedores", "los proveedores")])}
    a.update(paquete(PORTAL, "Portal", estatus=f"{hace} · **En marcha.** Falta diseñar y elegir proveedor.", pasos=PASOS,
                     colabora="Rosa Díaz", fecha=hace))
    a.update(paquete("ventas/pausado", "Catálogo", pasos=PASOS, fecha=hace,
                     estatus=f"{hace} · **Proyecto en pausa** hasta el 2027-02-01, fecha de revisión."))
    a.update(paquete("compras/proveedores", "Proveedores", responsable="Pedro Gil"))
    return a


def avisos(raiz, proyecto):
    rc, out = corre(ABRIR, raiz, proyecto, "--cuenta", ANA, "--sin-fechas")
    return rc, out, bloque(out, "WARNINGS")


def tres_salidas(linea):
    l = linea.lower()
    return ("retomar" in l and "pausa" in l and "fecha de revisión" in l and "archivar sin terminar" in l)


def se_ofrecen(p):
    raiz = raiz_nueva(muestra(), ABRIR)
    rc, out, av = avisos(raiz, PORTAL)
    if rc != 0:
        p.append(f"open.py {PORTAL} salió con {rc}: {corto(out)}")
    if not av:
        p.append(f"open.py {PORTAL} no imprime el bloque AVISOS")
    lineas = [l for l in av.splitlines() if tres_salidas(l)]
    if not lineas:
        p.append("ninguna línea de AVISOS de un proyecto parado 60 días ofrece las tres salidas: «retomar», «pausa» con "
                 "«fecha de revisión» y «archivar sin terminar»")
    elif not any("Ana Pérez" in l for l in lineas):
        p.append(f"la línea de las tres salidas no nombra a la responsable, Ana Pérez: «{lineas[0][:200]}»")
    rc, out, av = avisos(raiz, "ventas/pausado")
    if rc != 0:
        p.append(f"open.py ventas/pausado salió con {rc}: {corto(out)}")
    if any("archivar sin terminar" in l.lower() for l in av.splitlines()):
        p.append("un proyecto «en pausa» recibe la línea de las tres salidas")


def archivar(h, decisiones=None):
    c = {"sesion": sesion(h, "se archiva el portal sin terminar"),
         "proyecto": {"estatus": f"{h} · **Proyecto archivado sin terminar el {h}.** No hay presupuesto este año."}}
    if decisiones is not None:
        c["decisiones"] = decisiones
    return c


def decision(h, quien="Ana Pérez"):
    return [f"## {h} · Se archiva portal sin terminar\nDecidió: {quien}\n"
            "Por qué: se deja el paso A; el paso B pasa a compras/proveedores."]


def rechazado(p, que, cuenta, cambios):
    raiz = raiz_nueva(muestra(), CERRAR)
    antes = foto(raiz)
    rc, out, j = cerrar(raiz, PORTAL, cambios, cuenta)
    if rc == 0:
        p.append(f"{que}: close.py salió con 0; tenía que rechazarse")
    if not j.get("error"):
        p.append(f"{que}: el JSON no trae «error»: {corto(out)}")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"{que}: se escribió o movió algo: {', '.join(cambios[:6])}")


def con_su_decision(p):
    h = hoy()
    rechazado(p, "archivar sin terminar sin una decisión", ANA, archivar(h))
    rechazado(p, "archivar sin terminar desde la cuenta de quien colabora (rosa@prueba.mx), con una decisión", ROSA,
              archivar(h, decision(h, "Rosa Díaz")))
    raiz = raiz_nueva(muestra(), CERRAR)
    rc, out, j = cerrar(raiz, PORTAL, archivar(h, decision(h)), ANA)
    if rc != 0:
        p.append(f"con la decisión de la responsable, close.py salió con {rc}: {corto(out)}")
    if not (raiz / ARCHIVADO / "proyecto.md").is_file() or (raiz / PORTAL).exists():
        p.append(f"con la decisión de la responsable, el proyecto no quedó en {ARCHIVADO}/")
    dec = raiz / ARCHIVADO / "decisiones.md"
    if dec.is_file() and f"## {h} · Se archiva portal sin terminar" not in dec.read_text(encoding="utf-8"):
        p.append(f"la decisión que lo archiva no está en {ARCHIVADO}/decisiones.md")


def su_marca(p):
    raiz = raiz_nueva(muestra(), CERRAR)
    h = hoy()
    rc, out, j = cerrar(raiz, PORTAL, archivar(h, decision(h)), ANA)
    pm = raiz / ARCHIVADO / "proyecto.md"
    if rc != 0 or not pm.is_file():
        p.append(f"«Proyecto archivado sin terminar el {h}.» no se toma como cierre: salió con {rc} y no está "
                 f"{ARCHIVADO}/proyecto.md ({corto(out)})")
        return
    if not movido(j, PORTAL, ARCHIVADO):
        p.append(f"el JSON no trae «movidos» con {{de: {PORTAL}, a: {ARCHIVADO}}}: {j.get('movidos')!r}")
    if f"## Estatus\n{h} · **Proyecto archivado sin terminar el {h}.**" not in pm.read_text(encoding="utf-8"):
        p.append(f"el Estatus del proyecto archivado no lleva su marca «Proyecto archivado sin terminar el {h}.»")


def escenarios(inf):
    p = []
    se_ofrecen(p)
    con_su_decision(p)
    inf.escenario("A dormant project", p)
    p = []
    su_marca(p)
    inf.escenario("Added: archiving without finishing uses its own Estatus marker «Proyecto archivado sin terminar el "
                  "AAAA-MM-DD.»", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
