#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026; el caso «Added:»
lo decidió él el mismo día, en la sesión que encargó estas pruebas).

- Replacing a deliverable moves it (esencial). The act that replaces a deliverable moves it to `entregables/_ARCHIVO/`.
  A citation to `entregables/x.md` resolves there. The board does not count it as in force.
- Added: a move whose destination already exists is refused.

Por close.py (el reemplazo va en «otros»), verify.sh y el generador del tablero (build_view.py), como subprocesos,
sobre una raíz pequeña escrita aquí en una carpeta temporal. Cómo se lee cada caso está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_replace_moves.py (0 pasa, 1 falla, 2 no se montó).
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
PROYECTO = "ventas/campana"
VIEJO = f"{PROYECTO}/entregables/viejo.md"
ARCHIVADO = f"{PROYECTO}/entregables/_ARCHIVO/viejo.md"


def muestra():
    a = {"guia.md": guia(), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año")]),
         "compras/area.md": area_md("Compras", [])}
    a.update(paquete(PROYECTO, "Campaña"))
    a[VIEJO] = ("---\nestado: vigente\nactualizado: 2026-11-20\naportacion: el plan de la campaña, primera versión\n"
                "basado_en: []\n---\n# Plan de la campaña\n\nLa primera versión del plan.\n")
    a[f"{PROYECTO}/entregables/nuevo.md"] = ("---\nestado: vigente\nactualizado: 2026-11-25\n"
                                             "aportacion: el plan de la campaña, segunda versión\n"
                                             f"basado_en: [{VIEJO}]\n---\n# Plan de la campaña, segunda versión\n\n"
                                             "Parte de la primera.\n")
    return a


def reemplazo(h):
    return {"otros": [{"ruta": VIEJO, "reemplazos": [{"de": "estado: vigente",
                                                      "a": "estado: reemplazado\nreemplazado_por: entregables/nuevo.md"}]}],
            "sesion": sesion(h, "el plan nuevo reemplaza al viejo")}


def reemplazar_mueve(p):
    raiz = raiz_nueva(muestra(), CERRAR, VERIFICAR, GENERADOR)
    rc, out, j = cerrar(raiz, PROYECTO, reemplazo(hoy()))
    if rc != 0:
        p.append(f"el cierre que reemplaza salió con {rc}, no con 0: {corto(out)}")
    a = raiz / ARCHIVADO
    if not a.is_file():
        p.append(f"tras reemplazarlo, no existe {ARCHIVADO}")
    elif not re.search(r"^estado: reemplazado\s*$", a.read_text(encoding="utf-8"), re.M):
        p.append(f"{ARCHIVADO} no lleva «estado: reemplazado»")
    if (raiz / VIEJO).exists():
        p.append(f"tras reemplazarlo, {VIEJO} sigue a la vista")
    if not movido(j, VIEJO, ARCHIVADO):
        p.append(f"el JSON no trae «movidos» con {{de: {VIEJO}, a: {ARCHIVADO}}}: {j.get('movidos')!r}")
    # la cita de nuevo.md (basado_en: …/entregables/viejo.md) no se da por rota
    rc, out = corre(VERIFICAR, raiz, programa="bash")
    if rc not in (0, 1):
        p.append(f"verify.sh salió con {rc}, no con 0 o 1: {corto(out)}")
    rotas = [l for l in (out or "").splitlines() if "viejo.md" in l and (NO_ESTA.search(l) or re.search(r"rot[ao]|inexistente", l, re.I))]
    if rotas:
        p.append(f"verify.sh da por perdida o rota la cita a viejo.md: «{rotas[0].strip()[:200]}»")
    # el tablero no lo cuenta como vigente
    sal = raiz.parent / "tablero"
    rc, out = corre(GENERADOR, raiz, sal)
    if rc != 0:
        p.append(f"build_view.py salió con {rc}, no con 0: {corto(out)}")
        return
    f = sal / "proyectos" / "ventas--campana.json"
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        p.append(f"no se lee proyectos/ventas--campana.json del tablero: {ex}")
        return
    vigentes = [e for e in d.get("entregables") or []
                if isinstance(e, dict) and "viejo" in (str(e.get("nombre")), str(e.get("archivo")).replace(".md", ""))
                and e.get("estado") == "vigente"]
    if vigentes:
        p.append(f"el tablero cuenta viejo como vigente: {vigentes[0]}")
    if d.get("entregables_vigentes") != 1:
        p.append(f"el tablero da entregables_vigentes {d.get('entregables_vigentes')!r}, no 1 (solo nuevo)")


def destino_ocupado(p):
    a = muestra()
    a[ARCHIVADO] = ("---\nestado: reemplazado\nreemplazado_por: entregables/otro.md\nactualizado: 2026-10-01\n"
                    "aportacion: un plan anterior\nbasado_en: []\n---\n# Un plan anterior\n")
    raiz = raiz_nueva(a, CERRAR)
    antes = foto(raiz)
    rc, out, j = cerrar(raiz, PROYECTO, reemplazo(hoy()))
    if rc == 0:
        p.append(f"con {ARCHIVADO} ya ocupado, el reemplazo salió con 0: tenía que rechazarse")
    if not j.get("error"):
        p.append(f"el JSON no trae «error»: {corto(out)}")
    cambios = distinto(antes, foto(raiz))
    if cambios:
        p.append(f"con el destino ocupado se escribió o movió algo: {', '.join(cambios[:6])}")


def escenarios(inf):
    p = []
    reemplazar_mueve(p)
    inf.escenario("Replacing a deliverable moves it (esencial)", p)
    p = []
    destino_ocupado(p)
    inf.escenario("Added: a move whose destination already exists is refused", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
