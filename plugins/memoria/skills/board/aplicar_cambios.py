#!/usr/bin/env python3
"""Aplica a la raíz los cambios mecánicos de la cola de la Vista y reporta el resto.

La cola ("cambios" en la base de la página) trae siete tipos:
- fecha: cambio de fecha de un paso de «Siguientes pasos». Se aplica aquí, en la línea del paso.
- hecho: un paso marcado como hecho, con nota opcional. NO se aplica: cerrarlo bien pide
  quitar el paso, contar qué pasó en sesiones.md y a veces una decisión. Se reporta.
- nota: algo anotado para la próxima sesión. NO se aplica. Se reporta. Desde la 1.24, la de «Esperas a» lleva «espera» (a quién
  se esperaba) y, si era una decisión, «decision» (cuál); la sesión la registra como decisión de esa persona.
- prioridad: una prioridad del área marcada como cumplida o retirada. NO se aplica: area.md lo reescribe
  la sesión del responsable del área. Se reporta.
- corregir: quien usa el tablero dice que un paso no es lo que la vista cree (es rutina, es condicional, la fecha
  no es plazo, es decisión). NO se aplica: cambia dónde vive el paso o cómo se escribe, y eso es de sesión.
- respuesta (1.24): «Aceptar» o «Cuestionar» una decisión de otro proyecto que afecta a uno tuyo, desde «Decisiones que te
  afectan» o el registro. NO se aplica: un cuestionamiento es una entrada de decisiones.md y aceptar se cuenta en la bitácora,
  y las dos se escriben en la sesión del proyecto desde el que se registra («proyecto»). Se reporta. «decision» tiene que ser
  un identificador «area/proyecto#AAAA-MM-DD[-n]» y «valor», «aceptada» o «cuestionada».
- propuesta: algo que el barrido de la puesta al día (`barrido.py`) vio que una sesión olvidó. NO se aplica nunca aquí:
  la memoria propone y solo su responsable decide, en una sesión. Se reporta aparte, en "propuestas", como lo que se queda
  en la cola a propósito. Una que no cumple la forma (id de proyecto, línea única) va a "rechazados" y se borra.

Desde la 1.24.8 la página apunta en «por» la cuenta (correo) de quien marcó; falta en lo marcado antes, y entonces fue
quien montó el tablero. Pasa tal cual a "para_sesion".

Uso: aplicar_cambios.py <raiz> <cambios.json | carpeta con un JSON por cambio> --cuenta <correo> [--dry-run]
Solo toca las áreas cuya columna «Cuenta» en la tabla de áreas de guia.md lleva ese correo, como responsable o tras
«colabora:», y los proyectos cuya línea «Colabora:» de «Quién participa» lo lleva: la puesta al día corre con la
cuenta de quien la lanza y nadie escribe en el área de otro (contrato, prohibición 4). Las prioridades del área
son solo de su responsable: las que marca quien colabora se quedan para él.
Sin --cuenta no se aplica nada. Si guia.md declara una «Versión mínima del plugin» más nueva que la de este script (o no dice
cuál), no se aplica nada: imprime «SOLO LECTURA: <motivo>» y sale con 6 (1.26).
Salida: JSON por stdout con "aplicados" (ids que ya están en la carpeta y se pueden borrar
de la cola), "sin_match" (fechas cuyo paso ya no existe tal cual: se quedan para la sesión), "rechazados" (lo que no
cumple la forma: se borra de la cola y se dice en el resumen), "errores" (no se pudo escribir:
se quedan en la cola y se reintentan en la próxima corrida), "para_sesion" (lo que no es una fecha,
de las áreas y proyectos donde la cuenta es responsable o colabora) y "para_su_dueno" (lo demás: se queda en la cola
hasta que su responsable ponga al día su tablero o cierre una sesión; no se toca).
Una fecha aplicada no toca la fecha «actualizado» de la cabecera: es un cambio mecánico, no trabajo
sobre el proyecto, y moverla escondería en el tablero los plazos vencidos de los demás pasos.
La cola la escribe cualquier contribuidor del tablero, así que nada de ella se toma por bueno: el id del
proyecto tiene que ser «area--slug» con los nombres del contrato (minúsculas, dígitos y guiones), la ruta
resuelta tiene que quedar dentro de esa área, las fechas tienen que ser AAAA-MM-DD, y un paso o una nota
con saltos de línea no se aplica. Lo que no cumple va a "rechazados" y se borra de la cola.
"""
import sys, os, re, json, pathlib, datetime

ESTE_PLUGIN = "1.32.5"   # la versión del plugin de este script: la pone release.sh, y con ella se compara la versión mínima de la raíz (1.26)

RAIZ = pathlib.Path(sys.argv[1])
# 1.25.3: la carpeta cuelga de $HOME/mnt con el último tramo de su ruta como nombre, o con «<padre>--<tramo>» si otra
# carpeta conectada se llama igual. Si la ruta recibida no es la raíz, se busca ahí por nombre exacto (como abrir.py, sin
# adivinar entre varias); si tampoco, se para: antes daba «RAIZ ATRASADA» y un inventario vacío sin error, y aquí todo saldría rechazado y se borraría de la cola.
if not (RAIZ / "guia.md").exists() and "--desde-inventario" not in sys.argv:
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _cand = [d for d in (sorted(_mnt.glob("*")) if _mnt.is_dir() else []) if (d.name == RAIZ.name or d.name.endswith("--" + RAIZ.name)) and (d / "guia.md").exists()]
    if len(_cand) == 1:
        RAIZ = _cand[0]; sys.argv[1] = str(RAIZ)
if not (RAIZ / "guia.md").exists():
    print(f"ERROR: {RAIZ} no es la raíz: no tiene guia.md en su primer nivel. " + ("Vuelve a traer guia.md a la copia con device_stage_files." if "--desde-inventario" in sys.argv else "Pasa la carpeta de `ls $HOME/mnt/` que lo tiene."), file=sys.stderr)
    sys.exit(2)
try:
    with open(RAIZ / "guia.md", encoding="utf-8-sig") as _g:
        _g.read(1)
except OSError as _e:
    print(f"ERROR: guia.md de {RAIZ} no se deja leer ({_e.strerror or _e}): si vive en Drive, puede no estar descargado todavía. No se sigue.", file=sys.stderr)
    sys.exit(2)
ENTRADA = pathlib.Path(sys.argv[2])
DRY = "--dry-run" in sys.argv
CUENTA = (sys.argv[sys.argv.index("--cuenta") + 1] if "--cuenta" in sys.argv and len(sys.argv) > sys.argv.index("--cuenta") + 1 else "").strip().lower()

# --- quién escribe: «Quién es quién» y la tabla de áreas de guia.md, y la línea «Colabora:» de un proyecto ---
# Desde el paso 0 de la versión alojada vive en un solo sitio, el paquete context_core, y desde P58 una sola vez, como
# código normal, en lib/context_core del plugin (o en context_core/ junto al script cuando preparar.py lo descarga): las
# líneas de abajo, que escribe packages/context-core/inline.py, lo encuentran. Con él vienen también la regla de lo restringido
# (la celda «Quién la lee» y la fila entera de la tabla de áreas, una sola para la sesión, el tablero, los permisos y la
# migración desde la 1.25.3), el primer párrafo de guia.md y los registros con sus archivados; se importa
# solo lo que este script usa. context_core/compat.py devuelve lo mismo que las copias de la 1.25.1
# (packages/context-core/tests/test_compat.py y test_access.py).
# --- context_core: generated by packages/context-core/inline.py; finds the plugin's lib/context_core; do not edit by hand ---
# beside this script when preparar.py downloaded it, or the plugin's lib/ when it runs from the plugin; a context_core
# already loaded in this process (another of the plugin's scripts run in it) is the same copy, and is kept
import os as _cc_os, sys as _cc_sys
if "context_core" not in _cc_sys.modules:
    _cc_here = _cc_os.path.dirname(_cc_os.path.abspath(__file__))
    for _cc_dir in (_cc_here, _cc_os.path.join(_cc_here, "lib"), _cc_os.path.join(_cc_here, "..", "..", "lib")):
        if _cc_os.path.isfile(_cc_os.path.join(_cc_dir, "context_core", "__init__.py")):
            _cc_sys.path.insert(0, _cc_os.path.normpath(_cc_dir))
            break
    else:
        raise ImportError("context_core is neither beside " + _cc_here + " nor in the plugin's lib/: download it with preparar.py")
    del _cc_here, _cc_dir
del _cc_os, _cc_sys
# --- end of context_core ---
from context_core.compat import (registro_personas, fila_cuentas, colaboran_en, escriben_en)  # noqa: E402
from context_core.minimum import puerta_de_escritura  # noqa: E402
# --- fin de quién escribe ---

# la versión mínima del plugin de la raíz (1.26): con un plugin anterior no se aplica nada, ni con --dry-run. Sale con 6 y el
# motivo, y la puesta al día del tablero para ahí y lo dice (skill board-task)
try:
    _PUEDE, _MINIMA, _MOTIVO = puerta_de_escritura(ESTE_PLUGIN, (RAIZ / "guia.md").read_text(encoding="utf-8-sig"))
except OSError as _e:
    print(f"ERROR: guia.md de {RAIZ} no se deja leer ({_e.strerror or _e}). No se sigue.", file=sys.stderr)
    sys.exit(2)
if not _PUEDE:
    print(f"SOLO LECTURA: {_MOTIVO}", file=sys.stderr)
    sys.exit(6)

def mis_areas():
    """(áreas de las que la cuenta es responsable, áreas en las que colabora), según la tabla de áreas y «Quién es quién» de guia.md."""
    try:
        guia = (RAIZ / "guia.md").read_text(encoding="utf-8-sig")
    except OSError:
        return set(), set()
    m = re.search(r"^## Áreas\s*\n(.*?)(?=^## |\Z)", guia, re.S | re.M)
    if not m or not CUENTA:
        return set(), set()
    out, co, cab = set(), set(), None
    reg = registro_personas(guia)
    for l in m.group(1).split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        celdas = [c.strip() for c in l.strip().strip("|").split("|")]
        if cab is None:
            cab = celdas; continue
        # cuentas enteras, no subcadenas: «ana@» no es «diana@»; cinco columnas, como abrir.py y el generador; y por el
        # encabezado, no por la posición: desde la 1.25 la cuarta columna puede ser Colabora, con nombres
        if len(celdas) >= 5:
            de, cb, _ = fila_cuentas(cab, celdas, reg)
            if CUENTA in de:
                out.add(celdas[0].strip("`").rstrip("/"))
            elif CUENTA in cb:
                co.add(celdas[0].strip("`").rstrip("/"))
    return out, co

MIAS, COLABORA = mis_areas()

def colabora_en_proyecto(area, slug):
    """La cuenta figura en la línea «Colabora:» de «Quién participa» de ese proyecto."""
    try:
        tp = (RAIZ / area / slug / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        return False
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", tp, re.S | re.M)
    try:
        reg = registro_personas((RAIZ / "guia.md").read_text(encoding="utf-8-sig"))
    except OSError:
        reg = None
    return CUENTA in escriben_en(m.group(1) if m else "", reg)

def puede(t, c, area):
    """Las prioridades del área son de su responsable; lo demás lo escribe también quien colabora en el área o en el proyecto."""
    if not CUENTA or not area:
        return bool(CUENTA)
    if area in MIAS:
        return True
    if t == "prioridad":
        return False
    if area in COLABORA:
        return True
    a_, s_ = partes(c)
    return bool(a_) and colabora_en_proyecto(a_, s_)
REF_DEC = re.compile(r"[a-z0-9][a-z0-9-]*/[a-z0-9][a-z0-9-]*#20\d\d-\d\d-\d\d(?:-\d+)?", re.ASCII)   # area/proyecto#AAAA-MM-DD[-n]
NOMBRE = re.compile(r"[a-z0-9][a-z0-9-]*", re.ASCII)     # nombres de área y de proyecto, como el contrato (sección 6)
FECHA = re.compile(r"20[0-9]{2}-[0-9]{2}-[0-9]{2}", re.ASCII)

def nombre_ok(s):
    return isinstance(s, str) and NOMBRE.fullmatch(s) is not None     # fullmatch: un salto de línea final no pasa

def fecha_ok(s):
    if not (isinstance(s, str) and FECHA.fullmatch(s)):
        return False
    try:
        datetime.date.fromisoformat(s); return True        # 2026-02-30 no existe
    except ValueError:
        return False

def partes(c):
    """(area, slug) de un id «area--slug» bien formado; (None, None) si no lo es."""
    area, sep, slug = (c.get("proyecto") or "").partition("--") if isinstance(c.get("proyecto"), str) else ("", "", "")
    if not sep or not nombre_ok(area) or not nombre_ok(slug):
        return None, None
    return area, slug

def texto_de_una_linea(s):
    return isinstance(s, str) and s.strip() != "" and "\n" not in s and "\r" not in s

def cargar():
    docs = []
    if ENTRADA.is_dir():
        for p in sorted(ENTRADA.rglob("*.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            docs.append(d)
    else:
        d = json.loads(ENTRADA.read_text(encoding="utf-8"))
        docs = d if isinstance(d, list) else d.get("documents") or d.get("docs") or [d]
    out = []
    for d in docs:
        if "data" in d and isinstance(d["data"], dict):
            x = dict(d["data"]); x["id"] = d.get("id") or d.get("doc_id") or x.get("id")
        else:
            x = dict(d)
        if x.get("id"):
            out.append(x)
    return out

def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"^-\s*", "", s.strip()))

def aplicar_fecha(c):
    area, slug = partes(c)
    if not area:
        return "rechazados", f"id de proyecto mal formado: {c.get('proyecto')!r}"
    p = RAIZ / area / slug / "proyecto.md"
    try:
        dentro = p.resolve().is_relative_to((RAIZ / area).resolve())
    except (OSError, ValueError):
        dentro = False
    if not dentro:
        return "rechazados", f"la ruta sale del área: {area}/{slug}"
    if not p.exists():
        return "sin_match", f"no existe {area}/{slug}/proyecto.md"
    if not texto_de_una_linea(c.get("paso")):
        return "rechazados", "el cambio no dice a qué paso se refiere, o el paso trae saltos de línea"
    for k in ("fecha_anterior", "fecha_nueva"):
        if c.get(k) not in (None, "") and not fecha_ok(c.get(k)):
            return "rechazados", f"{k} no es una fecha AAAA-MM-DD que exista: {c.get(k)!r}"
    with open(p, encoding="utf-8", newline="") as fh:   # newline="" conserva los finales de línea del archivo
        texto = fh.read()
    m = re.search(r"(^## Siguientes pasos\s*\n)(.*?)(?=^## |\Z)", texto, re.S | re.M)
    if not m:
        return "sin_match", "proyecto.md sin sección Siguientes pasos"
    bloque = m.group(2)
    lineas = bloque.split("\n")
    ant, nue = c.get("fecha_anterior"), c.get("fecha_nueva")
    idx = next((i for i, l in enumerate(lineas) if norm(l) == norm(c["paso"])), None)
    if idx is None:
        # una corrida anterior pudo aplicarla y cortarse antes de vaciar la cola
        ya = {norm(c["paso"]).replace(ant, nue, 1)} if ant and nue else set()
        if nue and not ant: ya.add(norm(f"{nue}: " + norm(c["paso"])))
        if any(norm(l) in ya for l in lineas):
            return "aplicados", "ya estaba aplicada"
        return "sin_match", "el paso ya no está escrito igual"
    linea = lineas[idx]
    if ant and ant in linea:
        if nue:
            nueva = linea.replace(ant, nue, 1)
        else:
            nueva = re.sub(r"\s*(?:el|para el|antes del|hasta el)?\s*" + re.escape(ant) + r":?\s*", " ", linea, count=1)
            nueva = re.sub(r"\s{2,}", " ", nueva).rstrip()
    elif nue:
        cuerpo = re.sub(r"^(\s*-\s*)", "", linea)
        pref = re.match(r"^(\s*-\s*)", linea)
        nueva = (pref.group(1) if pref else "- ") + f"{nue}: " + cuerpo
    else:
        return "aplicados", "nada que cambiar"
    if nueva == linea:
        return "aplicados", "ya estaba así"
    lineas[idx] = nueva
    texto_nuevo = texto[:m.start(2)] + "\n".join(lineas) + texto[m.end(2):]
    if not DRY:
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write(texto_nuevo)
    return "aplicados", f"{linea.strip()}  →  {nueva.strip()}"

rep = {"aplicados": [], "sin_match": [], "rechazados": [], "errores": [], "para_sesion": [], "para_su_dueno": [], "propuestas": [],
       "cuenta": CUENTA, "mis_areas": sorted(MIAS), "colabora": sorted(COLABORA), "dry_run": DRY}
for c in cargar():
    t = c.get("tipo")
    area = partes(c)[0] or (c.get("area") if nombre_ok(c.get("area")) else "") or ""
    if t == "propuesta":
        # las escribe el barrido del plugin, no un contribuidor: no se aplican, no esperan a ningún responsable; se cuentan aparte
        if not partes(c)[0] or not texto_de_una_linea(c.get("texto")) or \
           any(c.get(k) not in (None, "") and not texto_de_una_linea(c.get(k)) for k in ("por_que", "clase", "ruta", "afirma")) or \
           (c.get("rutas") is not None and not (isinstance(c["rutas"], list) and c["rutas"] and all(texto_de_una_linea(r) for r in c["rutas"]))):
            rep["rechazados"].append({"id": c["id"], "detalle": "propuesta sin proyecto «area--slug», sin texto, o con saltos de línea"})
            continue
        rep["propuestas"].append(c["id"])
        continue
    if t == "respuesta" and (not partes(c)[0] or not REF_DEC.fullmatch(str(c.get("decision") or "")) or c.get("valor") not in ("aceptada", "cuestionada")):
        rep["rechazados"].append({"id": c["id"], "detalle": "respuesta sin proyecto «area--slug», sin identificador de decisión o con un valor que no es «aceptada» ni «cuestionada»"})
        continue
    if t == "respuesta":
        # la decisión tiene que existir: su proyecto y una entrada con esa fecha en sus decisiones (riesgos de la 1.24)
        _ap, _fe = str(c["decision"]).split("#", 1)
        _dd = RAIZ / _ap / "decisiones.md"
        try:
            _hay = _dd.is_file() and re.search(r"(?m)^##\s+" + re.escape(_fe[:10]) + r"\b", _dd.read_text(encoding="utf-8")) is not None
        except (OSError, UnicodeError):
            _hay = True   # no se pudo leer: que lo vea la sesión
        if not _hay and not list((RAIZ / _ap).glob("decisiones-*.md")):
            rep["rechazados"].append({"id": c["id"], "detalle": f"respuesta a una decisión que no está en la carpeta: {c['decision']}"})
            continue
    if t in ("fecha", "hecho", "nota", "corregir", "prioridad", "respuesta") and c.get("proyecto") and not partes(c)[0]:
        rep["rechazados"].append({"id": c["id"], "detalle": f"id de proyecto mal formado: {c.get('proyecto')!r}"})
        continue
    if t in ("fecha", "hecho", "nota", "corregir", "prioridad", "respuesta") and not puede(t, c, area):
        rep["para_su_dueno"].append({"id": c["id"], "tipo": t, "proyecto": c.get("proyecto"), "area": area,
                                     "detalle": "falta --cuenta" if not CUENTA else (f"las prioridades de {area} son de su responsable" if t == "prioridad" and area in COLABORA else f"el área {area or '?'} no es de {CUENTA}")})
        continue
    if t == "fecha":
        try:
            estado, detalle = aplicar_fecha(c)
        except (OSError, UnicodeError) as e:   # sin permiso de escritura, archivo sin descargar…
            estado, detalle = "errores", f"{type(e).__name__}: {e}"
        rep[estado].append({"id": c["id"], "proyecto": c.get("proyecto"), "detalle": detalle})
    elif t in ("hecho", "nota", "corregir", "prioridad", "respuesta"):
        if any(not texto_de_una_linea(c[k]) for k in ("paso", "nota", "propuesta", "texto", "porque", "titulo", "decidio", "espera", "decision", "por") if c.get(k) not in (None, "")):
            rep["rechazados"].append({"id": c["id"], "detalle": "paso, nota, propuesta, texto o porqué con saltos de línea"})
            continue
        rep["para_sesion"].append({k: c.get(k) for k in ("id", "tipo", "proyecto", "paso", "nota", "propuesta", "campo", "creado", "area", "indice", "texto", "por")} | ({k: c.get(k) for k in ("decision", "valor", "porque", "titulo", "decidio")} if t == "respuesta" else {})
                                   | ({k: c[k] for k in ("espera", "decision") if c.get(k)} if t == "nota" else {}))
    else:
        rep["sin_match"].append({"id": c["id"], "detalle": f"tipo desconocido: {t}"})
print(json.dumps(rep, ensure_ascii=False, indent=1))
