#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026).

- Moving what exists (esencial). One pass of the maintenance lists what is closed, archived or replaced and still in
  view, and moves each one only with its responsible's yes. It moves nothing of an area whose responsible is another
  account.

Por maintenance.py (el bloque `=== A_LA_VISTA` y `--mover`, que es el sí), como subproceso, sobre una raíz pequeña escrita
aquí en una carpeta temporal con cuatro cosas aún a la vista: el proyecto cerrado `ventas/feria`, el entregable
reemplazado `ventas/campana/entregables/viejo.md`, el área archivada `eventos/` (de Ana Pérez) y el proyecto cerrado
`compras/licitacion` (del área de Pedro Gil). Corre con la cuenta de Ana Pérez. Cómo se lee está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_maintenance_moves.py (0 pasa, 1 falla, 2 no se montó).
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
# lo que está a la vista y adónde va
A_LA_VISTA = [("ventas/feria", "ventas/_ARCHIVO/feria"),
              ("ventas/campana/entregables/viejo.md", "ventas/campana/entregables/_ARCHIVO/viejo.md"),
              ("eventos", "_ARCHIVO/eventos"),
              ("compras/licitacion", "compras/_ARCHIVO/licitacion")]


def muestra():
    a = {"guia.md": guia((VENTAS, COMPRAS, EVENTOS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año"), ("feria", "la feria de octubre")]),
         "compras/area.md": area_md("Compras", [("licitacion", "la licitación de papelería")]),
         "eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                    estatus="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(paquete("ventas/campana", "Campaña"))
    a.update(paquete("ventas/feria", "Feria", estatus="2026-10-01 · **Proyecto terminado el 2026-10-01.** Se hizo la feria."))
    a.update(paquete("eventos/feria2025", "Feria 2025", estatus="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    a.update(paquete("compras/licitacion", "Licitación", responsable="Pedro Gil",
                     estatus="2026-10-20 · **Proyecto terminado el 2026-10-20.** Se adjudicó."))
    a["ventas/campana/entregables/viejo.md"] = (
        "---\nestado: reemplazado\nreemplazado_por: entregables/nuevo.md\nactualizado: 2026-11-25\n"
        "aportacion: el plan de la campaña, primera versión\nbasado_en: []\n---\n# Plan de la campaña\n\nLa primera versión.\n")
    a["ventas/campana/entregables/nuevo.md"] = (
        "---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan de la campaña, segunda versión\n"
        "basado_en: [ventas/campana/entregables/viejo.md]\n---\n# Plan de la campaña, segunda versión\n\nParte de la primera.\n")
    return a


def mant(raiz, *mover):
    args = [MANTENIMIENTO, raiz, "--cuenta", ANA, "--hoy", hoy()]
    for m in mover:
        args += ["--mover", m]
    return corre(*args)


def lista(p):
    raiz = raiz_nueva(muestra(), MANTENIMIENTO)
    antes = foto(raiz)
    rc, out = mant(raiz)
    if rc != 0:
        p.append(f"maintenance.py salió con {rc}: {corto(out)}")
    b = bloque(out, "A_LA_VISTA")
    if not b:
        p.append("maintenance.py no imprime el bloque «=== A_LA_VISTA»")
    else:
        lineas = b.splitlines()[1:]
        for de, a in A_LA_VISTA:
            suyas = [l for l in lineas if re.search(r"(^|[\s`(])" + re.escape(de) + r"(?![\w.-])", l) and a in l]
            if not suyas:
                p.append(f"A_LA_VISTA no lista {de} con su destino {a}")
            elif de == "compras/licitacion" and "Pedro Gil" not in suyas[0]:
                p.append(f"A_LA_VISTA no dice que compras/licitacion es de Pedro Gil (no se mueve desde esta cuenta): "
                         f"«{suyas[0].strip()[:200]}»")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"sin --mover se movió o escribió algo: {', '.join(cambios[:6])}")


def mueve_con_el_si(p):
    raiz = raiz_nueva(muestra(), MANTENIMIENTO)
    rc, out = mant(raiz, "ventas/feria", "ventas/campana/entregables/viejo.md")
    if rc != 0:
        p.append(f"--mover ventas/feria --mover …/viejo.md salió con {rc}: {corto(out)}")
    lineas = (out or "").splitlines()
    for de, a in A_LA_VISTA[:2]:
        if f"MOVIDO {de} -> {a}" not in lineas and not any(l.startswith(f"MOVIDO {de} -> {a}") for l in lineas):
            p.append(f"no imprime «MOVIDO {de} -> {a}»")
        if (raiz / de).exists() or not (raiz / a).exists():
            p.append(f"{de} no quedó en {a}")
    for de, a in A_LA_VISTA[2:]:
        if not (raiz / de).exists() or (raiz / a).exists():
            p.append(f"se movió {de}, que nadie pidió mover")


def rechaza(p):
    raiz = raiz_nueva(muestra(), MANTENIMIENTO)
    antes = foto(raiz)
    rc, out = mant(raiz, "compras/licitacion")
    if not any(l.startswith("RECHAZADO compras/licitacion") for l in (out or "").splitlines()):
        p.append(f"--mover compras/licitacion desde la cuenta de Ana no imprime «RECHAZADO compras/licitacion»: {corto(out)}")
    if rc == 0:
        p.append("--mover compras/licitacion desde la cuenta de Ana salió con 0")
    if not (raiz / "compras" / "licitacion" / "proyecto.md").is_file():
        p.append("compras/licitacion, del área de Pedro Gil, ya no está en su sitio")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"--mover compras/licitacion movió o escribió algo: {', '.join(cambios[:6])}")
    raiz = raiz_nueva(muestra(), MANTENIMIENTO)
    antes = foto(raiz)
    rc, out = mant(raiz, "ventas/campana")
    if not any(l.startswith("RECHAZADO ventas/campana") for l in (out or "").splitlines()):
        p.append(f"--mover ventas/campana (abierto) no imprime «RECHAZADO ventas/campana»: {corto(out)}")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"--mover ventas/campana (abierto) movió o escribió algo: {', '.join(cambios[:6])}")


def escenarios(inf):
    p = []
    lista(p)
    mueve_con_el_si(p)
    rechaza(p)
    inf.escenario("Moving what exists (esencial)", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
