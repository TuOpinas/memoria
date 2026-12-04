#!/usr/bin/env python3
"""P68 · Closed out of view (escenarios aprobados por Juanjo Jiménez-Alfaro el 2 de diciembre de 2026).

- Every reader finds what is archived (esencial): the opening, the copy, `ask`, the permissions check and the board.
  None of them reports a path in `_ARCHIVO` as missing.

Sobre una raíz ya archivada que la prueba escribe en una carpeta temporal: el proyecto cerrado `ventas/_ARCHIVO/feria/`
(con `restringido/` y «Colabora: Rosa Díaz»), el entregable reemplazado `ventas/campana/entregables/_ARCHIVO/viejo.md`
que cita el `basado_en` de `nuevo.md`, y el área archivada `_ARCHIVO/eventos/`. Corre open.py, mirror.py (listado y
rutas, sobre una copia como la del contenedor), permissions.py --plan y build_view.py, y lee ask/SKILL.md. Cómo se lee
cada lector está en RESUMEN.md, sección P68.
Uso, desde la raíz del repositorio: python3 -I tests/acceptance/P68_readers.py (0 pasa, 1 falla, 2 no se montó).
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
ASK = PLUGIN / "skills" / "ask" / "SKILL.md"


def archivada():
    """La raíz con lo cerrado ya fuera de la vista."""
    a = {"guia.md": guia((VENTAS, COMPRAS, EVENTOS)), "metodo.md": "# Método de trabajo · versión 1.0.0\n",
         "ventas/area.md": area_md("Ventas", [("campana", "la campaña de fin de año"), ("feria", "la feria de octubre")]),
         "compras/area.md": area_md("Compras", []),
         "_ARCHIVO/eventos/area.md": area_md("Eventos", [("feria2025", "la feria de 2025")],
                                             estatus="Área archivada el 2026-11-01. Ya no se organizan eventos propios.")}
    a.update(paquete("ventas/campana", "Campaña"))
    a.update(paquete("ventas/_ARCHIVO/feria", "Feria", colabora="Rosa Díaz",
                     estatus="2026-10-01 · **Proyecto terminado el 2026-10-01.** Se hizo la feria."))
    a["ventas/_ARCHIVO/feria/restringido/contratos.md"] = CABECERA + "# Contratos\n\nLo de los proveedores.\n"
    a.update(paquete("_ARCHIVO/eventos/feria2025", "Feria 2025",
                     estatus="2026-10-15 · **Proyecto terminado el 2026-10-15.** Se hizo."))
    a["ventas/campana/entregables/_ARCHIVO/viejo.md"] = (
        "---\nestado: reemplazado\nreemplazado_por: entregables/nuevo.md\nactualizado: 2026-11-25\n"
        "aportacion: el plan de la campaña, primera versión\nbasado_en: []\n---\n# Plan de la campaña\n\nLa primera versión.\n")
    a["ventas/campana/entregables/nuevo.md"] = (
        "---\nestado: vigente\nactualizado: 2026-11-25\naportacion: el plan de la campaña, segunda versión\n"
        "basado_en: [ventas/campana/entregables/viejo.md]\n---\n# Plan de la campaña, segunda versión\n\nParte de la primera.\n")
    return a


def dice_que_falta(out, *nombres):
    """Las líneas que dicen que algo de esos nombres no está."""
    return [l.strip() for l in (out or "").splitlines() if NO_ESTA.search(l) and any(n in l for n in nombres)]


def la_apertura(raiz, p):
    rc, out = corre(ABRIR, raiz, "ventas/feria", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"la apertura: open.py ventas/feria salió con {rc}: {corto(out)}")
    if not re.search(r"^=== PROJECT ventas/feria/proyecto\.md\s*$", out or "", re.M):
        p.append("la apertura: open.py ventas/feria no imprime «=== PROJECT ventas/feria/proyecto.md»")
    falta = dice_que_falta(out, "feria", "proyecto.md", "el proyecto")
    if falta:
        p.append(f"la apertura dice que ventas/feria no está: «{falta[0][:200]}»")
    rc, out = corre(ABRIR, raiz, "ventas/campana", "--cuenta", ANA, "--sin-fechas")
    if rc != 0:
        p.append(f"la apertura: open.py ventas/campana salió con {rc}: {corto(out)}")
    falta = dice_que_falta(bloque(out, "WARNINGS"), "viejo.md")
    if falta:
        p.append(f"la apertura de ventas/campana da por perdido viejo.md: «{falta[0][:200]}»")


def listado(raiz, carpeta):
    """El device_list_dir recursivo de una carpeta de la raíz, con nombres relativos a ella, guardado en un archivo."""
    base = raiz / carpeta
    entradas = []
    for f in sorted(base.rglob("*")):
        rel = f.relative_to(base).as_posix()
        e = {"name": rel, "type": "dir" if f.is_dir() else "file"}
        if f.is_file():
            e.update(size=f.stat().st_size, mtimeMs=1764000000000)
        if "/" in rel:
            e["depth"] = rel.count("/")
        entradas.append(e)
    archivo = raiz.parent / f"listado-{carpeta.replace('/', '-')}.json"
    archivo.write_text(json.dumps({"entries": entradas}), encoding="utf-8")
    return archivo, {e["name"] for e in entradas}


def la_copia(raiz, p):
    copia = raiz.parent / "copia" / "Prueba"
    (copia / "ventas").mkdir(parents=True)
    shutil.copy2(raiz / "guia.md", copia / "guia.md")
    shutil.copy2(raiz / "ventas" / "area.md", copia / "ventas" / "area.md")
    archivo, nombres = listado(raiz, "ventas")
    for n in ("_ARCHIVO/feria/proyecto.md", "_ARCHIVO/feria/decisiones.md", "_ARCHIVO/feria/sesiones.md",
              "campana/proyecto.md", "campana/decisiones.md", "campana/sesiones.md"):
        if n not in nombres:
            raise flow.Montaje(f"el listado de ventas/ de la muestra no trae {n}")
    rc, out = corre(ESPEJO, "listado", copia, "ventas", archivo)
    if rc != 0:
        p.append(f"la copia: mirror.py listado salió con {rc}: {corto(out)}")
        return
    pedidas = []
    for _ronda in range(8):   # por rondas, como la sesión: lo que existe se trae, lo que no se apunta con «falta»
        rc, out = corre(ESPEJO, "rutas", copia, "ventas/feria")
        if rc != 0:
            p.append(f"la copia: mirror.py rutas salió con {rc}: {corto(out)}")
            return
        rutas = [l.strip() for l in out.splitlines() if l.strip()]
        if rutas == ["COMPLETE"]:
            break
        pedidas += rutas
        for r in rutas:
            if (raiz / r).is_file():
                (copia / r).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(raiz / r, copia / r)
            else:
                corre(ESPEJO, "falta", copia, r)
    else:
        p.append(f"la copia: mirror.py rutas no llegó a COMPLETA en ocho rondas; lo último que pidió: {rutas[:5]}")
    if not any(r.startswith("ventas/_ARCHIVO/feria/") for r in pedidas):
        p.append(f"la copia: mirror.py rutas no pide nada de ventas/_ARCHIVO/feria/: pidió {pedidas[:12]}")
    viejas = [r for r in pedidas if r.startswith("ventas/feria/")]
    if viejas:
        p.append(f"la copia: mirror.py rutas pide {viejas[0]}, que no está (el proyecto vive en ventas/_ARCHIVO/feria/)")


def ask(p):
    if not ASK.is_file():
        raise flow.Montaje(f"no está {ASK.relative_to(REPO)}")
    if "_ARCHIVO" not in ASK.read_text(encoding="utf-8"):
        p.append("ask: skills/ask/SKILL.md no nombra _ARCHIVO, así que la consulta no sabe dónde está lo cerrado")


def los_permisos(raiz, p):
    rc, out = corre(PERMISOS, raiz, "--plan")
    if rc != 0:
        p.append(f"los permisos: permissions.py --plan salió con {rc}: {corto(out)}")
    lineas = [l.strip() for l in (out or "").splitlines()]
    if not any(l.startswith("- project ventas/feria/") for l in lineas):
        p.append("los permisos: --plan no lista el proyecto archivado como «project ventas/feria/»")
    if not any(l.startswith("- restricted folder ventas/feria/restringido/") for l in lineas):
        p.append("los permisos: --plan no lista «restricted folder ventas/feria/restringido/»")
    con = [l for l in lineas if "_ARCHIVO" in l]
    if con:
        p.append(f"los permisos: una línea de --plan nombra _ARCHIVO (como proyecto o carpeta sin declarar): «{con[0][:200]}»")
    falta = dice_que_falta(out, "feria", "eventos")
    if falta:
        p.append(f"los permisos: --plan da por perdido lo archivado: «{falta[0][:200]}»")


def el_tablero(raiz, p):
    sal = raiz.parent / "tablero"
    rc, out = corre(GENERADOR, raiz, sal)
    if rc != 0:
        p.append(f"el tablero: build_view.py salió con {rc}: {corto(out)}")
        return
    for rel, que in (("proyectos/ventas--feria.json", "el proyecto archivado"), ("areas/eventos.json", "el área archivada")):
        f = sal / rel
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError) as ex:
            p.append(f"el tablero no escribe {rel} ({que}): {ex}")
            continue
        if d.get("motivo") == "sin-carpeta":
            p.append(f"el tablero da {que} por «sin-carpeta» en {rel}")
        if rel.startswith("proyectos/") and d.get("cerrado") is not True:
            p.append(f"el tablero no marca ventas/feria como cerrado (\"cerrado\": {d.get('cerrado')!r}) en {rel}")


def escenarios(inf):
    for f in (ABRIR, ESPEJO, PERMISOS, GENERADOR):
        if not f.is_file():
            raise flow.Montaje(f"no está {f.relative_to(REPO)}")
    p = []
    la_apertura(raiz_nueva(archivada()), p)
    la_copia(raiz_nueva(archivada()), p)
    ask(p)
    los_permisos(raiz_nueva(archivada()), p)
    el_tablero(raiz_nueva(archivada()), p)
    inf.escenario("Every reader finds what is archived (esencial)", p)


if __name__ == "__main__":
    flow.principal("P68", escenarios)
