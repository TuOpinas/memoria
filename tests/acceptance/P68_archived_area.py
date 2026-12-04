#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026).

- An archived area moves to `_ARCHIVO/` at the root and keeps its row in `guia.md`.

Dos raíces pequeñas escritas aquí en una carpeta temporal. En una el área `eventos` ya está en `_ARCHIVO/eventos/` (su fila
de guia.md empieza «Archivada el 2026-11-01.» y su area.md tiene el Estatus «Área archivada el 2026-11-01.», con un proyecto
cerrado, `feria2025`): verify.sh no dice que el área no tenga carpeta y open.py abre `eventos/feria2025`. En la otra
`eventos/` sigue en la raíz y `maintenance.py --mover eventos` la mueve. Cómo se lee está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_archived_area.py (0 pasa, 1 falla, 2 no se montó).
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
def muestra(donde):
    """La raíz con el área eventos archivada en guia.md; su carpeta en «donde» («_ARCHIVO/eventos» o «eventos»)."""
    a = {"guia.md": guia((VENTAS, COMPRAS, EVENTOS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", []),
         f"{donde}/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                     estatus="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(paquete("ventas/campana", "Campaña"))
    a.update(paquete(f"{donde}/feria2025", "Feria 2025", estatus="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    return a


def fila(raiz):
    return [l for l in (raiz / "guia.md").read_text(encoding="utf-8").splitlines()
            if re.match(r"^\|\s*eventos\s*\|", l)]


def se_lee_archivada(p):
    raiz = raiz_nueva(muestra("_ARCHIVO/eventos"), VERIFICAR, ABRIR)
    rc, out = corre(VERIFICAR, raiz, programa="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh salió con {rc}, no con 0 o 1: {corto(out)}")
    sin = [l.strip() for l in (out or "").splitlines() if re.search(r"\beventos\b", l) and NO_ESTA.search(l)]
    if sin:
        p.append(f"verify.sh dice que el área eventos no tiene carpeta: «{sin[0][:200]}»")
    rc, out = corre(ABRIR, raiz, "eventos/feria2025", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"open.py eventos/feria2025 salió con {rc}: {corto(out)}")
    if not re.search(r"^=== PROJECT eventos/feria2025/proyecto\.md\s*$", out or "", re.M):
        p.append("open.py eventos/feria2025 no imprime «=== PROJECT eventos/feria2025/proyecto.md»")
    falta = [l.strip() for l in (out or "").splitlines()
             if NO_ESTA.search(l) and re.search(r"eventos|feria2025|area\.md|proyecto\.md|el proyecto", l)]
    if falta:
        p.append(f"la apertura dice que eventos o su proyecto no está: «{falta[0][:200]}»")


def no_es_un_area(p):
    """Más allá del escenario (lectura del 3 para verify.sh): verify.sh no toma _ARCHIVO por un área (sin
    area.md) ni por un nombre de carpeta mal puesto."""
    raiz = raiz_nueva(muestra("_ARCHIVO/eventos"), VERIFICAR)
    rc, out = corre(VERIFICAR, raiz, programa="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh salió con {rc}, no con 0 o 1: {corto(out)}")
    malas = [l.strip() for l in (out or "").splitlines()
             if re.search(r"(^|\s)_ARCHIVO(\s|/|$)", l) and re.search(r"área sin area\.md|nombre de carpeta|no es un proyecto", l)]
    if malas:
        p.append(f"verify.sh da _ARCHIVO como un área o una carpeta mal nombrada: «{malas[0][:200]}»")


def se_mueve(p):
    raiz = raiz_nueva(muestra("eventos"), MANTENIMIENTO)
    rc, out = corre(MANTENIMIENTO, raiz, "--cuenta", ANA, "--hoy", hoy(), "--mover", "eventos")
    if rc != 0:
        p.append(f"maintenance.py --mover eventos salió con {rc}: {corto(out)}")
    if not any(l.startswith("MOVIDO eventos -> _ARCHIVO/eventos") for l in (out or "").splitlines()):
        p.append(f"maintenance.py no imprime una línea «MOVIDO eventos -> _ARCHIVO/eventos»: {corto(out)}")
    if not (raiz / "_ARCHIVO" / "eventos" / "area.md").is_file():
        p.append("tras moverla, no existe _ARCHIVO/eventos/area.md")
    if not (raiz / "_ARCHIVO" / "eventos" / "feria2025" / "proyecto.md").is_file():
        p.append("tras moverla, no existe _ARCHIVO/eventos/feria2025/proyecto.md")
    if (raiz / "eventos").exists():
        p.append("tras moverla, eventos/ sigue en la raíz")
    filas = fila(raiz)
    if not filas or "Archivada el 2026-11-01." not in filas[0]:
        p.append(f"guia.md ya no tiene la fila de eventos con «Archivada el 2026-11-01.»: {filas!r}")


def escenarios(inf):
    p = []
    se_lee_archivada(p)
    se_mueve(p)
    inf.escenario("An archived area", p)
    p = []
    no_es_un_area(p)
    inf.escenario("Beyond the scenario: verify.sh does not take _ARCHIVO for an area", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
