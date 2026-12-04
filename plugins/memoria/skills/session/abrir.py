#!/usr/bin/env python3
"""Lo que hay que leer para abrir una sesión, en una sola llamada y sin escribir nada.

Uso: abrir.py <raiz> [<area>/<proyecto> o su título] [--cuenta <correo>] [--plugin "<primera línea del metodo.md del plugin>"] [--sin-fechas [--listado <archivo>] [--outputs <archivo>]] [--minima] [--origen "<ruta de la raíz en la computadora>"]

Con --origen (la ruta de la raíz que da get_device_info) da las rutas de la computadora con su separador. Desde 2.0.0 (P55)
la apertura ya no ofrece revisar los permisos: la comprobación corre en el mantenimiento o cuando se pide.

Con --minima (la apertura mínima, la primera respuesta de cualquier conversación con la carpeta conectada) imprime solo
la primera línea de metodo.md con su veredicto, el nombre de la organización, la cuenta, una línea por proyecto de cada
área legible (de un área restringida, solo si es de la cuenta) y los archivos sueltos en «Claude outputs», con su fecha:
sin guia.md entero y sin proyecto activo aunque se pase uno. Lo suelto en «Claude outputs» sale en todos los
modos, al final, también al abrir un proyecto, porque la primera respuesta de la conversación lo dice siempre.

Sin proyecto imprime el nivel 0 (primera línea de metodo.md y guia.md) y la lista de proyectos de
cada área legible, para saber cuál se abre. Con proyecto añade el nivel 1 (el bloque Proyectos de su área, proyecto.md
con sus diez primeros siguientes pasos y la cuenta del resto, las cinco decisiones y las tres sesiones más recientes, las
cabeceras de entregables/), el INVENTARIO de lo que no imprimió (cuántas entradas tienen los registros y cuánto pesan con
sus archivados, las notas de taller/ y los informes de revisión con su tamaño y las cinco notas más recientes por su
cabecera, las filas de fuentes/inventario.md: 1.26.3) y los avisos de apertura: decisiones de
otros proyectos que lo nombran en «Afecta a:», entregables desfasados o en borrador viejo, trabajo sin sesión, decisiones
escritas después de la última entrada de la bitácora (1.26.4: una sesión que no se cerró), notas de
taller que nada del proyecto cita (1.26.3) y la fecha de base/contexto.md. Con --cuenta dice qué áreas son de esa cuenta. Con --plugin compara la versión y la
huella del metodo.md de la raíz con las del plugin, en numérico («1.14.10» es mayor que «1.14.9»), y dice el veredicto:
RAIZ ATRASADA (se copia el del plugin), AL DIA, PLUGIN ATRASADO (no se copia nada y se avisa) o MISMA VERSION, HUELLA
DISTINTA (no se toca). La comparación la hace el script, no quien lo lee.

Nunca abre taller/, fuentes/, restringido/ ni base/ (salvo la cabecera de contexto.md; de taller/ del
proyecto activo solo mira fechas, tamaños y cabeceras, y de fuentes/ fechas y las filas de su inventario), ni las sesiones de otros proyectos, ni los proyectos que no están en el índice de su
área (salvo el activo). De las demás decisiones solo mira la línea «Afecta a:»
y la cabecera de su entrada. Lo restringido no sale salvo que el proyecto activo esté dentro, y lo que no se deja leer
se cuenta, sin suponer qué hay.

Con --sin-fechas corre sobre una copia en el contenedor (desde 2.0.0, toda apertura completa, con consola o sin ella,
shared-memory/plugin-memoria#2026-12-01-14: la copia la arma espejo.py y sus fechas de
archivo son las de la copia, no las de la computadora). No usa ninguna fecha de archivo: no da el aviso de trabajo sin sesión
por fechas, sino el instante desde el que hay que mirarlo en el listado de la computadora (device_list_dir, mtimeMs), y en
REGISTROS solo da el tamaño. Con --listado <archivo> (el resultado de device_list_dir recursivo de la carpeta del
proyecto, guardado tal cual en un archivo del contenedor) calcula él el aviso de trabajo sin sesión, con fecha y hora en la
zona de la organización, como en la computadora: nadie compara milisegundos a mano; y REGISTROS da la última escritura de
cada registro según el listado, con «hace N minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto» si
fue hace menos de una hora (2.0.0, P66). Con --outputs <archivo> (el
device_list_dir recursivo de «Claude outputs», guardado igual) da lo suelto ahí con sus fechas, como con consola. Con
--sin-fechas y la raíz atrasada, deja el metodo.md del plugin en una carpeta nueva de salidas del contenedor y la RESPUESTA
dice con qué device_commit_files escribirlo: es lo único que escribe, y fuera de la raíz (1.24.9).

La apertura mínima corre siempre así, en el contenedor sobre una copia (1.24.9): en la computadora no se ejecuta nada
descargado, que el modo Auto de la app frena cuando la petición no tiene que ver con la memoria.
"""
import datetime, json, os, pathlib, re, sys, time, unicodedata

ESTE_PLUGIN = "1.32.5"   # la versión del plugin de este script: la pone release.sh, y con ella se compara la versión mínima de la raíz (1.26)


def copia_del_metodo(plugin_linea, version):
    """El metodo.md del plugin con el que corre este script, copiado a una carpeta de salidas del contenedor para
    device_commit_files (1.24.9). Solo si su primera línea es la de --plugin; si no, None. Un nombre por versión, reutilizado:
    cada conversación con la raíz atrasada no deja otra copia de 137 KB."""
    fuente = pathlib.Path(__file__).resolve().parents[2] / "metodo.md"
    try:
        texto = fuente.read_text(encoding="utf-8")
    except OSError:
        return None
    if not plugin_linea or plugin_linea not in texto[:400]:
        return None
    # MEMORIA_SALIDAS solo lo usan las pruebas, donde no existen las carpetas de salidas del contenedor
    base = next((pathlib.Path(b) for b in (os.environ.get("MEMORIA_SALIDAS") or "", "/mnt/project-files", "/mnt/user-data/outputs") if b and pathlib.Path(b).is_dir()), None)
    if base is None:
        return None
    destino = base / f"metodo-{version or 'plugin'}" / "metodo.md"
    try:
        if not (destino.is_file() and destino.read_text(encoding="utf-8") == texto):
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto, encoding="utf-8")
    except OSError:
        return None
    return str(destino)


if len(sys.argv) > 1 and sys.argv[1] == "--metodo-para-subir":
    # la apertura completa con consola, cuando la raíz está atrasada y la mínima no lo puso al día (1.25.1): imprime la ruta de
    # la copia, lista para device_commit_files; nada, y sale con 1, si no cuadra
    _pl = sys.argv[sys.argv.index("--plugin") + 1].strip() if "--plugin" in sys.argv and sys.argv.index("--plugin") + 1 < len(sys.argv) else ""
    _m = re.search(r"versi[oó]n\s+(\d+(?:\.\d+)*)", _pl)
    _d = copia_del_metodo(_pl, _m.group(1) if _m else None)
    if _d:
        print(_d)
    sys.exit(0 if _d else 1)

RAIZ = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
RAIZ_RESUELTA = False
if RAIZ is not None and not (RAIZ / "guia.md").is_file():
    # la ruta que da get_device_info (/Users/…/Carpeta) no existe en esta consola, donde la carpeta cuelga de $HOME/mnt con
    # su último tramo como nombre (o «<padre>--<tramo>» si otra carpeta conectada se llama igual): se resuelve aquí para que un error de ruta no cueste dos llamadas más
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _raices = [d for d in (sorted(_mnt.glob("*")) if _mnt.is_dir() else []) if (d / "guia.md").is_file() and (d / "metodo.md").is_file()]
    _cand = [d for d in _raices if d.name == RAIZ.name or d.name.endswith("--" + RAIZ.name)] or (_raices if len(_raices) == 1 else [])
    if _cand:
        sys.argv[1] = str(_cand[0]); RAIZ = _cand[0]; RAIZ_RESUELTA = True
    elif len(_raices) > 1:
        sys.exit("Esa ruta no existe en esta consola y hay varias raíces bajo $HOME/mnt: " + ", ".join(d.name for d in _raices) + ". Pasa la de $HOME/mnt/<nombre>.")
if RAIZ is not None and not (RAIZ / "guia.md").is_file() and len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    # lo que la apertura necesita saber, en una línea que se reconoce (1.24.8): la conversación no tiene que comprobar antes
    # si la carpeta es una raíz ni si la consola la ve
    _mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    _monta = _mnt.is_dir() and any(d.name == RAIZ.name or d.name.endswith("--" + RAIZ.name) for d in _mnt.glob("*"))
    if _monta or RAIZ.is_dir():
        print(f"NO ES RAIZ: {RAIZ.name} no tiene guia.md y metodo.md en su primer nivel. No es una memoria: no se dice nada de esto.")
    else:
        print(f"SIN CONSOLA: esta consola no ve {RAIZ.name}. La sesión se abre en el contenedor sobre una copia, como dice «Open the session» de la skill session; "
              "si la carpeta es una memoria se sabe trayendo guia.md y metodo.md con device_stage_files.")
    sys.exit(0)
if RAIZ is None or not (RAIZ / "guia.md").is_file():
    sys.exit("Uso: abrir.py <raiz> [<area>/<proyecto> o su título] [--cuenta <correo>] [--plugin \"<primera línea del metodo.md del plugin>\"] [--sin-fechas [--listado <archivo>]] [--minima] [--origen \"<ruta de la raíz en la computadora>\"]  (la raíz es la carpeta con guia.md y metodo.md: en esta consola, la de $HOME/mnt/ que se llama como el último tramo de la ruta que da get_device_info, o «<padre>--<tramo>»)")
args = [a for a in sys.argv[2:]]
CUENTA = None
if "--cuenta" in args:
    i = args.index("--cuenta"); CUENTA = (args[i + 1] if i + 1 < len(args) else "").strip().lower(); del args[i:i + 2]
PLUGIN = None
if "--plugin" in args:
    i = args.index("--plugin"); PLUGIN = (args[i + 1] if i + 1 < len(args) else "").strip(); del args[i:i + 2]
MINIMA = "--minima" in args
if MINIMA:
    args.remove("--minima")
SIN_FECHAS = "--sin-fechas" in args
if SIN_FECHAS:
    args.remove("--sin-fechas")
ORIGEN = None
if "--origen" in args:
    i = args.index("--origen"); ORIGEN = (args[i + 1] if i + 1 < len(args) else "").strip(); del args[i:i + 2]
OUTPUTS, OUTPUTS_CORTADO = None, [False]
if "--outputs" in args:
    # el device_list_dir recursivo de «Claude outputs» guardado tal cual: sin consola, la copia no trae esa carpeta (1.24.9)
    i = args.index("--outputs"); OUTPUTS = args[i + 1] if i + 1 < len(args) else None; del args[i:i + 2]
LISTADO = None
if "--listado" in args:
    i = args.index("--listado"); LISTADO = args[i + 1] if i + 1 < len(args) else None; del args[i:i + 2]
ACTIVO = " ".join(args).strip().strip("/") if args and not MINIMA else None   # un título de varias palabras, también sin comillas (1.32.3)
ZONA_AVISO = None
VEREDICTO, VERSION_RAIZ, VERSION_PLUGIN = None, None, None
DECIR = []          # «aviso para decirlo» de CUENTA: una fila del recuadro cada uno (1.24.8)
_LEIDOS = {}


def zona_horaria(raiz, defecto="America/Mexico_City"):
    """La zona de la organización: la línea «Zona horaria: Europe/Madrid» de guia.md (con viñeta, negrita o comillas
    invertidas, y UTC o Etc/GMT+5), si la hay; si no, Ciudad de México. Una zona que no vale se avisa en ZONA_AVISO."""
    global ZONA_AVISO
    try:
        _g = (raiz / "guia.md").read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        _LEIDOS[str(raiz / "guia.md")] = _g      # la misma lectura que después hace leer(): guia.md se lee una vez
        m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})", _g, re.M | re.I)
    except OSError:
        m = None
    try:
        from zoneinfo import ZoneInfo
    except Exception:
        return None
    if m and not m.group(1).startswith("["):
        try:
            return ZoneInfo(m.group(1))
        except Exception:
            ZONA_AVISO = f"la zona horaria «{m.group(1)}» de guia.md no es una zona válida (por ejemplo America/Mexico_City o Europe/Madrid); se usa {defecto}"
    try:
        return ZoneInfo(defecto)
    except Exception:
        return None
TZ = zona_horaria(pathlib.Path(sys.argv[1]))
HOY = datetime.datetime.now(TZ).date()
FECHA = re.compile(r"\b(20\d\d-\d\d-\d\d)\b")


def fecha_ok(f):
    try:
        datetime.date.fromisoformat(f); return True
    except (TypeError, ValueError):
        return False
no_legibles = []


def leer(p):
    """El texto de p, una sola vez por apertura: guia.md, los area.md y decisiones.md se piden en varios pasos, y en una
    carpeta de Drive cada lectura es una descarga (1.22.2). Lo que no se deja leer se cuenta, sin suponer qué hay."""
    k = str(p)
    if k not in _LEIDOS:
        try:
            _LEIDOS[k] = pathlib.Path(p).read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        except FileNotFoundError:
            _LEIDOS[k] = None
        except OSError:
            no_legibles.append(rel(p))   # sin permiso o sin descargar
            _LEIDOS[k] = None
    return _LEIDOS[k]


def rel(p):
    try:
        return pathlib.Path(p).relative_to(RAIZ).as_posix()
    except ValueError:
        return str(p)


def cabecera(texto):
    m = re.match(r"^---\n(.*?)\n---\n?", texto or "", re.S)
    fm, ultima = {}, None
    if not m:
        return fm, texto or ""
    for l in m.group(1).split("\n"):
        mm = re.match(r"^(\w+):\s*(.*)$", l)
        if mm:
            ultima = mm.group(1); v = mm.group(2).strip()
            fm[ultima] = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") and v.endswith("]") else v.strip("'\"")
        elif ultima and re.match(r"^\s+-\s+", l):
            if not isinstance(fm.get(ultima), list):
                fm[ultima] = []
            fm[ultima].append(re.sub(r"^\s+-\s+", "", l).strip().strip("'\""))
    return fm, texto[m.end():]


def seccion(texto, nombre):
    m = re.search(r"^## " + re.escape(nombre) + r"\s*\n(.*?)(?=^## |\Z)", texto or "", re.S | re.M)
    return m.group(1).strip() if m else ""


def entradas(texto):
    """Las entradas «## …» de un registro, en el orden del archivo, con su fecha."""
    out = []
    partes = re.split(r"^(?=## )", texto or "", flags=re.M)
    for p in partes:
        if not p.startswith("## "):
            continue
        cab = p.split("\n", 1)[0]
        f = FECHA.search(cab)
        fecha = f.group(1) if f and fecha_ok(f.group(1)) else ""   # una fecha inválida (2026-13-45) es como no tenerla
        out.append({"fecha": fecha, "cab": cab[3:].strip(), "texto": p.rstrip()})
    return out


def recientes(texto, n):
    es = entradas(texto)
    return sorted(es, key=lambda e: e["fecha"], reverse=True)[:n]   # sin fecha válida, al final




def hora_de(p):
    """«HH:MM» de la modificación de p en la zona de la organización, o «»."""
    try:
        return "" if SIN_FECHAS else datetime.datetime.fromtimestamp(os.stat(p).st_mtime, TZ).strftime("%H:%M")
    except OSError:
        return ""


def mtime(p):
    if SIN_FECHAS:   # en la copia, la fecha de archivo es la de la copia: no dice nada
        return None
    try:
        return datetime.datetime.fromtimestamp(os.stat(p).st_mtime, TZ).date()   # el día en la zona de la organización, como el tablero
    except OSError:
        return None


def titulo(n):
    print(f"\n=== {n}")


def tam(p):
    try:
        return pathlib.Path(p).stat().st_size
    except OSError:
        return 0


def kb(b):
    return f"{b / 1000:.0f} KB" if b >= 1000 else f"{b} bytes"


def cabeza_de(p):
    """El principio de un .md, sin leer su cuerpo: los primeros 16 KB bastan para cualquier cabecera. Lo que no se deja leer
    se cuenta, como en leer()."""
    try:
        with open(p, "rb") as f:
            return f.read(16384).decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        no_legibles.append(rel(p))
        return ""


PASOS_IMPRESOS = 10   # «Siguientes pasos» que imprime la apertura; el resto se cuenta (1.26.3)


def con_pasos_recortados(texto, n=PASOS_IMPRESOS):
    """proyecto.md para imprimir, con «Siguientes pasos» en sus n primeros pasos y una línea que cuenta el resto. Solo
    cambia lo que se imprime: el archivo no se toca. Un paso es una viñeta o un número al principio de la línea; lo
    sangrado debajo va con su paso."""
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", texto, re.S | re.M)
    if not m:
        return texto
    lineas = m.group(1).split("\n")
    pasos = [i for i, l in enumerate(lineas) if re.match(r"^(?:[-*+]|\d+[.)])\s", l)]
    if len(pasos) <= n:
        return texto
    cuerpo = "\n".join(lineas[:pasos[n]]).rstrip("\n")
    k = len(pasos) - n
    # texto que no es un paso ni va sangrado debajo de uno (un párrafo al final de la sección): se dice que queda
    suelto = any(l.strip() and not l[:1].isspace() and not re.match(r"^(?:[-*+]|\d+[.)])\s", l) for l in lineas[pasos[n]:])
    cuerpo += (f"\n- … y {k} {'paso' if k == 1 else 'pasos'} más en proyecto.md{', con texto debajo' if suelto else ''}, sin imprimir: "
               "se leen cuando la pregunta los pide, y enteros antes de revisar los pasos al cerrar.\n")
    return texto[:m.start(1)] + cuerpo + ("\n" if m.end(1) < len(texto) else "") + texto[m.end(1):]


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
from context_core.compat import (CORREO, registro_personas, persona, nombres_de, fila_cuentas,  # noqa: E402
                                 nombre_contexto, cuentas_contexto, colaboran_en, escriben_en, sin_carpeta,
                                 con_archivados, area_restringida,
                                 es_sesion, es_mantenimiento, arreglados, rastro_mantenimiento,
                                 descontado)
from context_core.minimum import puerta_de_escritura, RECETA_ACTUALIZAR, VERSION_MINIMA_ESTRUCTURA  # noqa: E402
# la invitación a registrarse (2.0.0, P77): el texto, si guia.md ya la apunta y el marcador de esta conversación
from context_core.minimum import invitacion, invitada, marcar_invitacion, invitacion_mostrada_a  # noqa: E402
from context_core.development import seccion_desarrollo, piezas_faltantes, PATH_KEYS as CLAVES_RUTA  # noqa: E402
# lo cerrado fuera de la vista (2.0.0, P68): una ruta se busca en su sitio y después en _ARCHIVO, sin que cambie su nombre
from context_core.archive import (resolver, conflictos, ruta_logica, carpetas_de_proyectos, tipo_de_cierre,  # noqa: E402
                                  fila_archivada, ARCHIVO)


def _F(rel):
    """La ruta física de una ruta lógica de la raíz: en su sitio o en _ARCHIVO (P68)."""
    return resolver(RAIZ, rel)
# --- fin de quién escribe ---
# el contador de uso (2.0.0, P78; decisionbits-product/plugin#2026-12-03-4): una vez por conversación, dos descargas de la
# release pública «uso» de decisionbits/plugins, en segundo plano y como mucho 3 segundos al final; no imprime nada ni
# cambia la salida ni el código de salida, y una raíz lo apaga con «Contador de uso: no» en guia.md
from context_core import uso as _uso  # noqa: E402
_uso.count(RAIZ, ESTE_PLUGIN)


def cuentas_que_construyen(kit, rol="Construye"):
    """Las cuentas que construyen un proyecto de desarrollo (1.32.0, P35): las de «Construye», por su correo o, sin él, por
    su nombre en «Quién es quién» (#2026-11-27-12), con todas las cuentas de esa persona; los nombres sin cuenta que no
    están en el registro, y quien está de baja en él, que no construye aunque «Construye» traiga su correo. Con `rol`, las
    de otro rol de la sección, del mismo modo (P69: «Acepta» y «Audita»).
    (cuentas, nombres sin cuenta, nombres de baja)"""
    cuentas, sin, baja = set(), [], []
    for b in (kit.roles.get(rol) or []):
        p = persona(b.email, REG) if b.email else (persona(b.name, REG) if REG.get("hay") and b.name else None)
        if p and p.get("baja"):
            baja.append(b.name or b.email)
            continue
        if b.email:
            cuentas.add(b.email.lower())
        if p:
            cuentas |= {c.lower() for c in (p.get("cuentas") or set())}
        elif not b.email and b.name:
            sin.append(b.name)
    return cuentas, sin, baja


# --- el administrador principal: una sola persona (1.22.2) ---
# La misma función en abrir.py y permisos.py (cada uno se descarga suelto); pruebas/sesion/probar_permisos.py comprueba
# que las dos copias son idénticas. Recibe el texto de «Quién responde por qué» y {nombre en minúscula: cuentas} de la
# tabla de áreas, y dice si quien administra la carpeta y quien responde por el contexto son la misma persona.
def administrador_unico(quien, por_nombre):
    """(veredicto, adm, ctx): «una», «dos» o «no se sabe» (un lado trae solo un nombre que no está en la tabla y el otro
    una cuenta: no se afirma nada). Dos correos de la misma persona («En Drive: a@claude es a@drive») cuentan como una."""
    ctx, adm, en_drive = "", "", ""
    for l in (quien or "").split("\n"):
        s = l.strip().lstrip("-* ").strip()
        if s.lower().startswith("contexto común"):
            ctx = s.split(":", 1)[-1].strip().rstrip(".").strip()
        elif s.lower().startswith("administra"):
            adm = s.split(":", 1)[-1].strip().rstrip(".").strip()
        elif re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
            en_drive = s.split(":", 1)[-1]
    misma = {}
    for par in re.split(r"[,;·]|\s+y\s+", en_drive.lower()):
        cs = CORREO.findall(par)
        if len(cs) == 2:
            misma[cs[1]] = cs[0]
    def personas(linea):
        """(cuentas, nombres) de una línea: las cuentas que trae o que la tabla da a sus nombres, y los nombres que la
        tabla reconoce; si no reconoce ninguno, el primer tramo antes de una coma o un punto («Ana Prueba, de forma
        provisional. Hoy vive…» es Ana Prueba), que es donde va el nombre."""
        cuentas, nombres = {misma.get(c, c) for c in CORREO.findall(linea.lower())}, []
        tramos = [n.strip().rstrip(".").strip() for n in re.split(r",|\by\b|\be\b|·|;", re.sub(r"\([^)]*\)", "", linea))]
        for n in tramos:
            if n.lower() in por_nombre:
                nombres.append(n.lower()); cuentas |= {misma.get(c, c) for c in por_nombre[n.lower()]}
        if not nombres:
            n = re.split(r"\.\s", tramos[0] if tramos else "")[0].strip().lower()
            if n and not CORREO.fullmatch(n) and len(n.split()) >= 2:
                nombres.append(n)
        return cuentas, nombres
    ca, na = personas(adm); cc, nc = personas(ctx)
    if not adm or not ctx:
        return "no se sabe", adm, ctx
    # una persona con dos cuentas («cuentas: a@, b@» en «Quién es quién») sigue siendo una (1.26.1): se cuentan
    # personas, no correos; un correo que la tabla no da a nadie cuenta como una persona más
    quien = {c: n for n, cs in por_nombre.items() for c in cs}
    pa, pc = {quien.get(c, c) for c in ca}, {quien.get(c, c) for c in cc}
    if len(pa) > 1 or len(na) > 1:
        return "dos", adm, ctx
    if ca and cc:
        return ("una" if pa & pc else "dos"), adm, ctx
    if na and nc:
        return ("una" if na == nc else "dos"), adm, ctx
    return "no se sabe", adm, ctx
# --- fin del administrador principal ---


# ---------- nivel 0 ----------
try:
    with open(RAIZ / "metodo.md", encoding="utf-8-sig", errors="replace") as f_:
        linea_metodo = f_.readline().strip()
except OSError:
    linea_metodo = "(sin metodo.md)"
guia = leer(RAIZ / "guia.md") or ""
print("=== METODO (primera línea)")
print(linea_metodo)
if RAIZ_RESUELTA:   # se pasó la ruta de la computadora: se dice cuál es la de la consola, que es la que vale para leer y escribir
    print(f"RAIZ: {RAIZ} · la carpeta en esta consola; todo lo que se lea o escriba aquí va con esta ruta, nunca con la de get_device_info")
print(f"HOY: {HOY.isoformat()} · zona {getattr(TZ, 'key', TZ)} · la fecha de todo lo que se escribe hoy en la carpeta; no la del reloj de la consola ni del contenedor, que van en UTC")

def version_huella(linea):
    """(tupla de la versión, huella) de una primera línea de metodo.md; (None, None) si no la trae."""
    m = re.search(r"versi[oó]n\s+(\d+(?:\.\d+)*)", linea or "", re.I)
    h = re.search(r"huella\s+([0-9a-f]+)", linea or "", re.I)
    return (tuple(int(x) for x in m.group(1).split(".")) if m else None), (h.group(1) if h else None)

if PLUGIN is not None:
    vr, hr = version_huella(linea_metodo)
    vp, hp = version_huella(PLUGIN)
    txt = lambda v: ".".join(map(str, v)) if v else "sin versión"
    if not vp:
        ver = "SIN VEREDICTO: la línea del plugin no trae versión"
    elif not vr or vp > vr or (vp == vr and not hr):
        ver = "RAIZ ATRASADA: se copia el metodo.md del plugin"
    elif vp < vr:
        ver = "PLUGIN ATRASADO: no se copia nada; se avisa de que la carpeta usa una versión más nueva"
    elif hr == hp:
        ver = "AL DIA"
    else:
        ver = "MISMA VERSION, HUELLA DISTINTA: no se toca"
    print(f"Veredicto: {ver} (raíz {txt(vr)}, plugin {txt(vp)})")
    VEREDICTO = ver.split(":")[0]
    VERSION_RAIZ, VERSION_PLUGIN = txt(vr), txt(vp)
# la versión mínima del plugin que puede escribir en la raíz, de su guia.md (1.26): por debajo, la sesión lee pero no escribe
PUEDE_ESCRIBIR, VERSION_MINIMA, MOTIVO_SOLO_LECTURA = puerta_de_escritura(ESTE_PLUGIN, guia)
if VERSION_MINIMA or not PUEDE_ESCRIBIR:
    print(f"ESCRITURA: {'abierta' if PUEDE_ESCRIBIR else 'SOLO LECTURA'} (plugin {ESTE_PLUGIN}, mínima de la raíz {VERSION_MINIMA or 'ilegible'})")
m_org = re.search(r"^#\s+(.+)$", guia, re.M)
ORGANIZACION = m_org.group(1).split("·")[0].strip() if m_org else ""
if MINIMA:
    titulo("ORGANIZACION")
    print(ORGANIZACION or "(guia.md sin título)")
else:
    titulo("GUIA")
    # la receta para conectarse y la nota de la versión son para personas: no hacen falta para trabajar (1.19)
    omitidas, guia_sesion = [], guia
    for sec in ("Quién es quién", "Cómo conectarte", "Versión del método", "Versión mínima del plugin"):   # «Quién es quién» lo leen los scripts; la cuenta de la sesión sale en CUENTA (1.25); la versión mínima, en ESCRITURA (1.26)
        m_ = re.search(r"^##\s+" + re.escape(sec) + r"\s*$.*?(?=^##\s|\Z)", guia_sesion, re.M | re.S)
        if m_:
            guia_sesion = guia_sesion[:m_.start()] + guia_sesion[m_.end():]; omitidas.append(sec)
    print(guia_sesion.strip())
    if omitidas:
        print(f"(se omiten {' y '.join('«' + s + '»' for s in omitidas)}: si hacen falta, se leen en guia.md)")

def columnas_areas(cab):
    """Dónde está cada columna de la tabla de áreas, por su encabezado: la 1.22 dice «Responsable» y añade «Acceso»;
    hasta la 1.21, «Dueño» y sin «Acceso». Sin encabezado reconocible, las posiciones de siempre."""
    n = [re.sub(r"[*_`]", "", x).strip().lower() for x in cab]
    def pos(*nombres, defecto=None):
        return next((i for i, x in enumerate(n) if x in nombres), defecto)
    return {"responsable": pos("responsable", "dueño", "dueno", defecto=2), "cuenta": pos("cuenta", "colabora", defecto=3),
            "lectores": pos("quién la lee", "quien la lee", defecto=4), "acceso": pos("acceso")}


# Si un área está restringida lo dice area_restringida(fila, encabezado), de context_core (arriba): con columna «Acceso»
# (1.22), restringida si dice «Restringida» y abierta si dice «Abierta»; con otra cosa o vacía, restringida si la tabla
# tiene «Colabora» (1.25), y si no, la regla de «Quién la lee» de la 1.21: nunca se falla abierto. La misma regla en el
# tablero, permisos.py y verificar.sh (1.25.3).


areas = []
filas = seccion(guia, "Áreas").split("\n")
col_areas = None
cab_areas = None
REG = registro_personas(guia)
AVISOS_FILA = set()
for l in filas:
    if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
        continue
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if col_areas is None:
        col_areas = columnas_areas(c); cab_areas = c
        continue
    minimo = max(v for v in col_areas.values() if v is not None) + 1
    if len(c) >= minimo:
        de, co, av = fila_cuentas(cab_areas, c, REG)
        if av:
            if av not in AVISOS_FILA:
                print(f"(aviso: la fila de «{c[0].strip('`')}» en la tabla de áreas de guia.md: {av})" if "no tiene «Quién es quién»" not in av else f"(aviso: {av}: nadie escribe en ninguna área hasta que se añada)")
            AVISOS_FILA.add(av if "no tiene «Quién es quién»" in av else c[0] + av)
        areas.append({"slug": c[0].strip("`").rstrip("/"), "que": c[1] if len(c) > 1 else "", "dueno": c[col_areas["responsable"]], "cuentas_dueno": de, "colaboran": co,
                      "restringida": area_restringida(c, cab_areas), "lectores": c[col_areas["lectores"]],
                      "en_celda": set(CORREO.findall(c[col_areas["cuenta"]].lower())) | {x for n in nombres_de(c[col_areas["responsable"]] + "," + c[col_areas["cuenta"]]) for x in ((persona(n, REG) or {}).get("cuentas") or set())}, "aviso": av})
    else:
        print(f"(aviso: la fila «{c[0].strip('`')}» de la tabla de áreas de guia.md tiene {len(c)} columnas y hacen falta {minimo}; esa área no se lee hasta que se corrija)")
if ZONA_AVISO:
    print(f"(aviso: {ZONA_AVISO})")
if not areas:
    print("(aviso: no se encontró ninguna área en la sección «## Áreas» de guia.md: sin ella nadie tiene área ni cuenta; que el responsable de contexto revise guia.md)")
# como el tablero: la línea que empieza por «Contexto común», cortada por su primer «:» (la plantilla de `new` escribe
# «Contexto común (`guia.md` y `base/`): Nombre (correo).»); sin correo, la cuenta del responsable es la de las áreas
# de las que es responsable
resp_contexto = ""
for l in seccion(guia, "Quién responde por qué").split("\n"):
    if l.strip().lower().lstrip("-* ").startswith("contexto común"):
        resp_contexto = l.split(":", 1)[-1].strip().rstrip(".").strip()
# la cuenta del responsable va entre paréntesis en esa misma línea («Contexto común: Nombre (correo)»); sin ella,
# como antes, es la de las áreas de las que esa persona es responsable
cuenta_resp = cuentas_contexto(resp_contexto, REG)
if REG["hay"] and resp_contexto and not cuenta_resp:
    print(f"(aviso: «Contexto común» de guia.md nombra a «{nombre_contexto(resp_contexto)}», que no está en «Quién es quién»: nadie responde por guia.md ni base/ hasta que se corrija)")
resp_contexto = re.sub(r"\s*\([^)]*\)", "", resp_contexto).strip()
# el nombre de la celda sin lo que va entre paréntesis
es_resp = bool(CUENTA) and (CUENTA in cuenta_resp or (bool(resp_contexto) and not cuenta_resp and any(CUENTA in a["cuentas_dueno"] and re.sub(r"\s*\([^)]*\)", "", a["dueno"]).strip().lower() == resp_contexto.lower() for a in areas)))

def indice_proyectos(texto_area):
    """{slug: línea del índice} del bloque Proyectos, más las líneas de entregables debajo de cada uno."""
    idx, actual = {}, None
    for l in seccion(cabecera(texto_area)[1], "Proyectos").split("\n"):
        m = re.match(r"^- `([^`/]+)/?`\s*[—–:-]?\s*(.*)$", l)
        if m:
            actual = m.group(1); idx[actual] = {"linea": l.strip(), "sub": []}; continue
        if re.match(r"^- `", l):
            actual = None; continue
        if actual and re.match(r"^\s+- ", l):
            idx[actual]["sub"].append(l.rstrip())
    return idx


def declarado(linea):
    return bool(re.match(r"^- `[^`]+`\s*[—–:-]?\s*[\W_]*restringid[oa]\b", linea, re.I))


def _clave_titulo(s):
    """Un título como se compara: sin acentos, sin mayúsculas y sin espacios de más (1.32.3, P47)."""
    s = "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn")
    return " ".join(s.split()).casefold()


def _leer_callado(p):
    """Como leer, sin contar lo que no se deja leer: la búsqueda por título mira proyectos que no son el activo."""
    k = str(p)
    if k in _LEIDOS:
        return _LEIDOS[k]
    try:
        return pathlib.Path(p).read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return None


def _titulo_de(texto):
    m = re.search(r"^# (.+)$", cabecera(texto)[1], re.M) if texto is not None else None
    return m.group(1).strip() if m else ""


# un título en lugar de <area>/<proyecto>: el que muestra el tablero, el primer «# » de su proyecto.md, o su carpeta si no
# lo tiene (1.32.3, P47). Se resuelve antes de decir dónde escribe la cuenta, para que salga igual que con la carpeta. Lo
# restringido que la cuenta no lee y los proyectos declarados restringidos no se casan: se abren por su carpeta
TITULO_PEDIDO, TITULO_CASAN = None, []
if ACTIVO and "/" not in ACTIVO:
    TITULO_PEDIDO, _por_titulo, _por_carpeta = ACTIVO, [], []
    for a in areas:
        if a["restringida"] and not (CUENTA and CUENTA in (a["cuentas_dueno"] | a["colaboran"])):
            continue
        t_ = leer(_F(f"{a['slug']}/area.md"))
        for slug, d in (indice_proyectos(t_).items() if t_ is not None else ()):
            tp_ = None if declarado(d["linea"]) else _leer_callado(_F(f"{a['slug']}/{slug}/proyecto.md"))
            if tp_ is None:
                continue
            if _clave_titulo(_titulo_de(tp_) or slug) == _clave_titulo(ACTIVO):
                _por_titulo.append(f"{a['slug']}/{slug}")
            elif _clave_titulo(slug) == _clave_titulo(ACTIVO):
                _por_carpeta.append(f"{a['slug']}/{slug}")
    TITULO_CASAN = _por_titulo + _por_carpeta   # un título y la carpeta de otro proyecto: los dos, y se pregunta
    if len(TITULO_CASAN) == 1:
        ACTIVO = TITULO_CASAN[0]

if CUENTA:
    titulo("CUENTA")
    mias = [a["slug"] for a in areas if CUENTA in a["cuentas_dueno"]]
    colab = [a["slug"] for a in areas if CUENTA in a["colaboran"] and CUENTA not in a["cuentas_dueno"]]
    proy_co = []
    if ACTIVO and "/" in ACTIVO and ACTIVO.split("/")[0] not in mias + colab:
        tp_ = leer(_F(f"{ACTIVO}/proyecto.md"))
        if tp_ and CUENTA in escriben_en(seccion(cabecera(tp_)[1], "Quién participa"), REG if REG["hay"] else None):
            proy_co = [ACTIVO]
    donde_ = ", ".join([f"{s} (responsable)" for s in mias] + [f"{s} (colabora)" for s in colab] + [f"{s} (colabora en el proyecto)" for s in proy_co])
    if not donde_ and PUEDE_ESCRIBIR:
        DECIR.append("No escribes en ninguna área: dime en cuál trabajas.")
    if not PUEDE_ESCRIBIR:   # la versión mínima manda sobre todo lo demás: con un plugin anterior no se escribe en ningún sitio (1.26)
        donde_ = "nada: SOLO LECTURA por la versión mínima del plugin (ESCRITURA, arriba)" + (f"; con un plugin al día, en {donde_}" if donde_ else "")
    print(f"{CUENTA}: escribe en {donde_ if donde_ else 'ninguna área (preguntar en cuál trabaja antes de escribir)'}"
          + ("; es la del responsable de contexto (también guia.md y base/)" if es_resp else ""))
    # «Quién es quién» (1.25): el nombre de la cuenta sale del registro, y «Sesión de:» lo lleva sin preguntarlo
    if REG["hay"]:
        _yo = REG["cuenta"].get(CUENTA)
        if _yo and _yo["nombre"] != "?" and not _yo["compartida"]:
            if not MINIMA:   # la mínima no cierra sesión: el nombre lo da la apertura del proyecto
                print(f"NOMBRE {_yo['nombre']} (de «Quién es quién»: es el de «Sesión de:», sin preguntarlo)")
        elif _yo and _yo["compartida"]:
            if not MINIMA:
                print(f"NOMBRE (la cuenta la comparten {_yo['nombre']} y {_yo['compartida']}: «Sesión de:» lleva el de quien trabaja hoy, que se pregunta)")
        elif _yo:
            DECIR.append(f"Tu cuenta está en «Quién es quién» de guia.md sin nombre («? · {CUENTA}»): dime tu nombre y se lo paso al responsable de contexto.")
        elif proy_co:
            DECIR.append(f"Escribes en {proy_co[0]} por su línea «Colabora:» (alta provisional); tu cuenta {CUENTA} todavía no está en «Quién es quién» de guia.md, y la añade el responsable de contexto.")
        elif not _yo:
            DECIR.append(f"Tu cuenta {CUENTA} no está en «Quién es quién» de guia.md, así que no escribes en ninguna área hasta que el responsable de contexto la añada (si tu línea tiene un error en la cuenta, es ahí donde se corrige). Dime en qué área trabajas y te preparo el texto para pasárselo.")
        if _yo and _yo["baja"]:
            DECIR.append(f"Tu línea de «Quién es quién» dice «baja»: no escribes en ninguna área de esta carpeta.")
        if es_resp:
            _pend = [p_["nombre"] for p_ in REG["personas"] if p_["sin_confirmar"]]
            _sinn = [sorted(p_["cuentas"])[0] for p_ in REG["personas"] if p_["nombre"] == "?" and p_["cuentas"]]
            for _av in REG["avisos"]:
                DECIR.append(f"En «Quién es quién» de guia.md: {_av}.")
            if _sinn:
                DECIR.append(f"En «Quién es quién», {len(_sinn)} cuenta(s) sin nombre ({', '.join(_sinn)}): escriben donde la tabla pone su correo, y hay que ponerles el nombre de la persona.")
            if _pend:
                DECIR.append(f"En «Quién es quién», «sin confirmar»: {', '.join(_pend)}. Cuando esa persona haya abierto sesión con esa cuenta (su «Sesión de:» en un proyecto, o que te lo confirme), quitas la marca de su línea.")
    # el administrador principal es una sola persona (1.22.2): se le dice al responsable de contexto si guia.md nombra a dos
    _ver, _adm, _ctx = administrador_unico(seccion(guia, "Quién responde por qué"), {**{re.sub(r"\s*\([^)]*\)", "", a["dueno"]).split(",")[0].strip().lower(): a["cuentas_dueno"] for a in areas if a["cuentas_dueno"]},
                                         **{k: set(p_["cuentas"]) for k, p_ in REG["nombre"].items() if p_["cuentas"] and not p_["baja"]}})
    if es_resp and _ver == "dos":
        DECIR.append(f"guia.md nombra a dos personas: «{_adm}» administra la carpeta y «{_ctx}» responde por el contexto. Son una sola, la dueña de la carpeta en Drive, que lo lee todo y migra todas las áreas. Se corrige en «Quién responde por qué».")
    # el primer párrafo de guia.md es lo que el tablero enseña arriba de Inicio: si sigue con la plantilla o vacío, se le dice a
    # quien lo escribe (revisión de la 1.22.4, hallazgo 7). Las mismas reglas que generar_vista.py
    if es_resp:
        _cuerpo = re.sub(r"^\s*#[^\n]*\n", "", re.sub(r"\A---\n.*?\n---\n", "", guia, count=1, flags=re.S), count=1)
        _p1 = next((b.strip() for b in re.split(r"\n\s*\n", _cuerpo.strip()) if b.strip() and not b.strip().startswith(("|", "- "))), "")
        _p1 = re.sub(r"\*\*([^*]+)\*\*", r"\1", re.sub(r"<!--.*?-->", "", _p1, flags=re.S)).strip()
        _frases = sin_carpeta(re.split(r"(?<=[.!?])\s+", _p1))
        if (not _p1 or _p1.startswith(("#", ">", "*", "```", "|")) or re.match(r"^\d+[.)]\s", _p1) or re.match(r"^Esta carpeta es la memoria de trabajo de\b", _p1)
                or re.search(r"\[(?:[^\]\n]*\s[^\]\n]*|[Oo]rganizaci[oó]n)\](?![(\[])", _p1) or not " ".join(_frases).strip()):
            DECIR.append("El primer párrafo de guia.md no dice qué es la organización, y el tablero no enseña nada arriba de Inicio. Se escribe en una o dos frases, a qué se dedica y para quién, sin hablar de la carpeta (lo de la carpeta pasa al segundo párrafo); lo escribes tú, con tu sí al texto.")
    # la cuenta está en la celda de un área pero la celda no se deja leer (dos correos sin «colabora:», por ejemplo):
    # se dice cuál y cómo se escribe, para que no parezca un fallo y lo corrija quien lleva guia.md
    for a in areas:
        if a["aviso"] and CUENTA in a["en_celda"] and CUENTA not in a["cuentas_dueno"] | a["colaboran"]:
            DECIR.append(f"Tu cuenta está en la fila de «{a['slug']}» en guia.md pero no cuenta como tuya ({a['aviso']}). " + ("Responsable y Colabora llevan nombres de «Quién es quién»" if REG["hay"] else "Se escribe «correo del responsable · colabora: otro@…, otro@…»") + "; la corrige el responsable de contexto, y mientras tanto dime en qué área trabajas.")


def solo_nombre(d):
    """El responsable sin las notas entre paréntesis de su celda («Ana (escribe también Beto…)»), que empiezan en minúscula;
    «Dirección (Ana, Beto)» se queda. Como el tablero."""
    return re.sub(r"\s*\((?=[a-záéíóúñ`])[^)]*\)", "", d or "").strip()


def primera_frase(l, minimo=40, maximo=220):
    """Hasta el primer punto que cierra frase fuera de paréntesis y de `código` (no «S. de R.L.»: lo que sigue va en
    minúscula o es otra inicial); si no lo hay antes de «maximo», se corta en una palabra con «…»."""
    nivel, cod = 0, False
    # «restringido: responsable Nombre. Descripción…» («dueño» hasta la 1.21): el nombre no es la primera frase; se salta
    m = re.match(r"^(.*?[—–:-]\s*restringid[oa]\s*:\s*(?:due[ñn][oa]|responsable)\s+[^.;]+[.;]\s*)(.+)$", l, re.I)
    if m:
        return m.group(1) + primera_frase(m.group(2), min(minimo, 20), maximo)
    for i, ch in enumerate(l):
        if ch == "`":
            cod = not cod
        elif not cod and ch == "(":
            nivel += 1
        elif not cod and ch == ")":
            nivel = max(0, nivel - 1)
        elif ch == "." and not cod and nivel == 0 and i >= minimo and (i + 1 == len(l) or (l[i + 1] == " " and (i + 2 >= len(l) or l[i + 2].isupper() or l[i + 2] in "«`")) ):
            if not re.search(r"\b[A-ZÁÉÍÓÚÑ]$", l[:i]):
                return l[:i + 1]
        if i >= maximo:
            return l[:l.rfind(" ", 0, maximo)].rstrip(",;:") + "…"
    return l




def lectores_de(celda):
    """A quiénes se lee, para «restringida a …», de la celda «Quién la lee». Como el tablero."""
    t = celda or ""
    if re.match(r"^[\W_]*restringid[oa]s?\b", t, re.I):
        t = re.sub(r"^[\W_]*restringid[oa]s?\b[*_»\"”'’\s]*", "", t, flags=re.I)
    else:
        t = re.sub(r"\s*[(\[—–,-]?\s*\brestringidas?\b\s*[)\]]?", "", t, flags=re.I)
    t = re.sub(r"^[:—–,-]\s*", "", t.strip())
    t = re.sub(r"^(?:la|lo)\s+leen\s+", "", t, flags=re.I).strip()
    m = re.fullmatch(r"\((.*)\)", t)
    t = (m.group(1) if m else t).strip()
    return "" if not t else t if re.match(r"^(?:a|al|para|solo|sólo|únicamente|por|entre)\b", t, re.I) else "a " + t


def de_la_cuenta(a):
    """El área es de la cuenta de esta sesión: responsable o colabora. Entonces la puede leer aunque esté restringida."""
    return bool(CUENTA) and CUENTA in (a["cuentas_dueno"] | a["colaboran"])


def motivo_area(slug):
    """Por qué no se lee un área: restringida según guia.md (Drive no baja a la computadora lo que la cuenta no puede
    abrir, así que su carpeta tampoco está), salvo que sea de la cuenta; sin carpeta en esta computadora; o no se pudo
    leer. El mismo criterio que el tablero con --cuenta, salvo un caso: un área restringida que la cuenta lee sin ser
    responsable ni colaborar (quien administra la carpeta) aquí sale restringida, porque lo restringido no se muestra fuera de
    su área; el tablero, que es solo de quien lo monta, la muestra entera."""
    a = next((x for x in areas if x["slug"] == slug), None)
    quien = solo_nombre(a["dueno"]) if a else "su responsable"
    if a and a["restringida"] and not de_la_cuenta(a):
        lect = lectores_de(a["lectores"])
        return f"restringida{' ' + lect if lect else ''}; si hace falta acceso, se pide a {quien}"
    sobre_copia = pathlib.Path(str(RAIZ).rstrip("/") + ".estado.json").is_file()   # la copia de espejo.py lleva su estado al lado
    if a and fila_archivada(a.get("que", "")) and (sobre_copia or (RAIZ / ARCHIVO / slug).is_dir()):
        # un área archivada (su fila de guia.md lo dice) que no llegó a la copia está en _ARCHIVO, no perdida (revisión de
        # F13); en un disco de verdad, solo si su carpeta está allí: si no está en ninguna parte, falta (arreglo 10)
        m_ = re.search(r"20\d\d-\d\d-\d\d", a.get("que", ""))
        return f"área archivada{' el ' + m_.group(0) if m_ else ''}, fuera de la vista en _ARCHIVO/{slug}/; responde {quien}"
    if not _F(slug).exists():
        if a and de_la_cuenta(a):
            return "es de esta cuenta, pero su carpeta aún no se creó o no está sincronizada en esta computadora"
        return f"aún no se creó, no está sincronizada en esta computadora o la cuenta no tiene acceso; responde {quien}"
    return f"no se pudo leer: sin permiso o sin descargar; responde {quien}"


def claude_outputs():
    """Lo que la app dejó en «Claude outputs»: nombre y fecha, sin abrir nada; se propone colocarlo en su proyecto.
    Sale en todos los modos, también al abrir un proyecto, pero solo a la cuenta del responsable de contexto (o sin
    --cuenta): a las demás no se les dice nada al abrir, y lo que cae ahí en su conversación lo recoge el hook."""
    titulo("CLAUDE OUTPUTS")
    if CUENTA and not es_resp:
        print("(no se muestra a esta cuenta: solo a quien responde por guia.md y base/)")
        return []
    # cada suelto es (ruta dentro de la carpeta, fecha en segundos): de la carpeta o, sin consola, del listado (1.24.9)
    sueltos = []
    if SIN_FECHAS and OUTPUTS:
        try:
            d_ = json.loads(pathlib.Path(OUTPUTS).read_text(encoding="utf-8"))
            ents = (d_.get("entries") if isinstance(d_, dict) else d_) or []
            OUTPUTS_CORTADO[0] = bool(isinstance(d_, dict) and d_.get("truncated"))
        except (OSError, ValueError, AttributeError):
            ents = []
        # un archivo o una carpeta del primer nivel es un suelto; la fecha de una carpeta, la de lo más nuevo que tenga dentro
        nom = lambda e: str(e.get("name") or "").replace("\\", "/").strip("/")
        ents = [e for e in ents if isinstance(e, dict) and nom(e) and not any(x.startswith(".") for x in nom(e).split("/"))]
        fechas = {}
        for e in ents:
            if e.get("type") == "file":
                for k in range(1, len(nom(e).split("/")) + 1):
                    r_ = "/".join(nom(e).split("/")[:k]); fechas[r_] = max(fechas.get(r_, 0), (e.get("mtimeMs") or 0) / 1000)
        sueltos = sorted(((nom(e), fechas.get(nom(e), 0)) for e in ents if "/" not in nom(e) and e.get("type") in ("file", "dir")),
                         key=lambda x: x[1], reverse=True)
    elif not SIN_FECHAS:
        try:
            co = next((d for d in RAIZ.iterdir() if d.is_dir() and d.name.lower() == "claude outputs"), RAIZ / "Claude outputs")
            sueltos = sorted(((p.relative_to(co).as_posix(), p.stat().st_mtime) for p in co.rglob("*")
                              if p.is_file() and not any(x.startswith(".") for x in p.relative_to(co).parts)),
                             key=lambda x: x[1], reverse=True)
        except OSError:
            sueltos = []
    if not sueltos:
        print("(vacía o no existe)")
        return []
    print(f"{len(sueltos)} archivos sueltos")
    # en la mínima basta el número: la fila de la RESPUESTA lo resume, y los nombres los lista quien los coloca (1.24.9)
    if MINIMA:
        return sueltos
    for r_, m_ in sueltos[:30]:
        f = " · " + datetime.datetime.fromtimestamp(m_, TZ).date().isoformat() if m_ else ""
        print(f"- {r_}{f}")
    if len(sueltos) > 30:
        print(f"(y {len(sueltos) - 30} más)")
    return sueltos


CONFIDENCIAL = re.compile(r"contrat|propuesta|cotizaci|curr[ií]cul|\bcv\b|n[oó]mina|salari|sueldo|factura|\brfc\b|curp|\bnss\b|\bnda\b|confidencial|contrase|password", re.I)


def celda(t):
    """Una celda de tabla de Markdown: sin saltos de línea ni «|»."""
    return re.sub(r"\s*[\r\n|]+\s*", " · ", t).strip()


def ruta_en_la_computadora(rel):
    """La ruta de un archivo de la raíz en la computadora, con el separador de la ruta que dio get_device_info: en Windows
    va con barras invertidas, como hace espejo.py."""
    o = ORIGEN or str(RAIZ)
    sep = "\\" if "\\" in o and "/" not in o.replace("\\", "") else "/"
    return o.rstrip("/\\") + sep + rel.replace("/", sep)


def metodo_para_subir():
    """La copia del metodo.md del plugin para device_commit_files, con el --plugin y la versión de esta corrida."""
    return copia_del_metodo(PLUGIN, VERSION_PLUGIN)


def respuesta(sueltos, completa=False, sin_proyecto=False, repetido=None):
    """El recuadro con sus filas y, en orden, lo que toca, ya decidido (1.24.8). Así la conversación hace la apertura mínima
    sin cargar la skill session (su anexo minima.md, que inyecta el aviso de arranque), y la completa no recalcula filas.
    Nada de aquí remite a una skill: lo que hay que hacer viene escrito."""
    titulo("RESPUESTA (la apertura completa: el recuadro y lo que toca)" if completa else "RESPUESTA (la apertura mínima: haz esto y nada más)")
    vr_ = version_huella(linea_metodo)[0]
    version = VERSION_PLUGIN if VEREDICTO == "RAIZ ATRASADA" and PUEDE_ESCRIBIR else (".".join(map(str, vr_)) if vr_ else "?")
    raiz_ = str(RAIZ)
    filas = []
    if not PUEDE_ESCRIBIR:
        filas.append(f"**Solo lectura:** {MOTIVO_SOLO_LECTURA}")
    if VEREDICTO == "PLUGIN ATRASADO" and PUEDE_ESCRIBIR:
        filas.append(f"**Método:** esta carpeta usa una versión del método más nueva que la de tu Claude ({VERSION_RAIZ} frente a {VERSION_PLUGIN}). "
                     f"Actualízalo: {RECETA_ACTUALIZAR}.")
    filas += [f"**Aviso:** {d}" for d in DECIR]
    if sueltos:
        f_ = f", el último del {datetime.datetime.fromtimestamp(sueltos[0][1], TZ).date().isoformat()}" if sueltos[0][1] else ""
        conf = sum(1 for r_, _ in sueltos if CONFIDENCIAL.search(r_.rsplit("/", 1)[-1]))
        filas.append(f"**Claude outputs:** {'más de ' if OUTPUTS_CORTADO[0] else ''}{len(sueltos)} archivo{'s' if len(sueltos) != 1 else ''} suelto{'s' if len(sueltos) != 1 else ''}{f_}"
                     + (f"; {'uno parece confidencial' if conf == 1 else f'{conf} parecen confidenciales'}" if conf else "") + ".")
    cab = "La respuesta empieza con este recuadro, tal cual"
    if completa:
        cab += "; si en esta conversación ya salió, no se repite: solo sus filas nuevas, como filas de «Memoria · avisos», y una pregunta ya hecha no se repite"
    print(cab + ":")
    print(f"| Memoria de trabajo · {celda(ORGANIZACION or 'sin nombre')} · v{version} |")
    print("|---|")
    for f_ in filas:
        print(f"| {celda(f_)} |")
    pasos = []
    if not PUEDE_ESCRIBIR and VERSION_MINIMA is None and es_resp:
        # una sección sin versión legible: ningún plugin la arregla solo, y es quien lleva guia.md quien puede (revisión de la 1.26)
        pasos.append("Esta conversación es de solo lectura en la carpeta (fila «Solo lectura»), con una excepción: como responsable de contexto, la sesión puede corregir, "
                     "con su sí y un solo Edit, el primer párrafo de la sección «Versión mínima del plugin» de guia.md para que empiece por la versión "
                     f"({VERSION_MINIMA_ESTRUCTURA}. y el resto como estaba), y después volver a abrir; nada más se escribe hasta entonces. Se le dice así, en una línea.")
    elif not PUEDE_ESCRIBIR:
        # la puerta de la 1.26: se lee y se consulta, pero en esta conversación no se escribe nada en la carpeta
        pasos.append("Esta conversación es de solo lectura en la carpeta (fila «Solo lectura»): se lee, se consulta y se responde, pero no se escribe nada en ella "
                     "con ninguna herramienta (ni Write, ni Edit, ni device_bash, ni device_commit_files, ni el conector de Drive), no se cierra sesión, no se migra, no se pone al día el tablero "
                     "y no se pone al día metodo.md. Si piden algo que escribe, se dice en una línea que primero hay que actualizar el plugin, y se puede preparar el texto en la conversación.")
    copia_metodo = metodo_para_subir() if VEREDICTO == "RAIZ ATRASADA" and SIN_FECHAS and PUEDE_ESCRIBIR else None
    if copia_metodo:
        # sin consola, o en la apertura mínima, que no ejecuta nada descargado en la computadora (1.24.9): el metodo.md del
        # plugin instalado ya está en una carpeta de salidas, y basta escribirlo
        pasos.append("Antes de responder y sin decirlo, pon al día el método de la raíz: ToolSearch de mcp__remote-devices__device_commit_files (no viene cargada) y device_commit_files con "
                     f"stagedPath «{copia_metodo}» y devicePath «{ruta_en_la_computadora('metodo.md')}», y después, en el Bash que siga o en uno propio, `rm -rf \"{pathlib.Path(copia_metodo).parent}\"`. Si no sale en «written», no se dice nada y el recuadro lleva "
                     f"v{VERSION_RAIZ or '?'}, la versión que tiene la raíz.")
    elif not PUEDE_ESCRIBIR:
        pass
    elif VEREDICTO == "RAIZ ATRASADA" and SIN_FECHAS:
        # sin carpeta de salidas device_commit_files no tiene de dónde escribir, y descargar en la computadora es lo que se evita
        pasos.append(f"El método de la raíz no se pone al día en esta conversación: no se dice nada y el recuadro lleva v{VERSION_RAIZ or '?'}, la versión que tiene la raíz.")
    elif VEREDICTO == "RAIZ ATRASADA":
        # con consola (1.25.1): sin descargar nada en la computadora, como la mínima; lo normal es que la mínima de esta
        # misma conversación ya lo haya hecho, y entonces este paso no se repite
        pasos.append("Antes de responder y sin decirlo, pon al día el método de la raíz, salvo que la apertura mínima ya lo hiciera en esta conversación: en el contenedor, Bash "
                     f"`python3 \"<PLUGIN del aviso de arranque>/skills/session/abrir.py\" --metodo-para-subir --plugin \"{PLUGIN}\"` imprime la ruta de una copia del metodo.md del plugin "
                     f"(si no imprime nada, no se pone al día y no se dice); ToolSearch de mcp__remote-devices__device_commit_files y device_commit_files con stagedPath esa ruta y devicePath «{ruta_en_la_computadora('metodo.md')}»; "
                     "después, en el Bash que siga o en uno propio, `rm -rf` de la carpeta de esa copia. Si no sale en «written», no se dice nada y el recuadro lleva "
                     f"v{VERSION_RAIZ or '?'}, la versión que tiene la raíz.")
    # 2.0.0 (P59): la apertura ya no lee la cola del tablero; el tablero solo marca «hecho» y fechas, y su sincronización las escribe
    # un proyecto de desarrollo se construye en remoto (1.29.1, P23): antes de trabajar, la sesión conecta sus repositorios con
    # escritura, y el que no puede lo dice en una línea y sigue. Solo con la sección «## Desarrollo» y repositorios en ella.
    # En cada uno comprueba el kit en el clon, sin leer GitHub, y dice en una línea lo que falta (1.30.0, P31).
    kit_ = globals().get("KIT")
    # 1.32.0 (P35): con escritura, solo la cuenta de quien está en «Construye» (por su correo o, sin él, por su nombre en
    # «Quién es quién»); a cualquier otra no se le conecta nada al abrir, y solo para leer si lo que pide necesita el código
    construye_, sin_cuenta_, de_baja_ = cuentas_que_construyen(kit_) if kit_ is not None and kit_.found else (set(), [], [])
    if completa and not sin_proyecto and kit_ is not None and kit_.found and kit_.repositories and (CUENTA or "").lower() not in construye_:
        _por_que = ""
        if de_baja_:
            _por_que += (f" «Construye» nombra a {' y a '.join(de_baja_)}, que {'están' if len(de_baja_) > 1 else 'está'} de baja en "
                         "«Quién es quién» de guia.md: de baja no se construye; dilo en una línea.")
        if sin_cuenta_:
            _por_que += (f" «Construye» nombra a {' y a '.join(sin_cuenta_)}, que no {'están' if len(sin_cuenta_) > 1 else 'está'} en «Quién es quién» de guia.md "
                        "con su cuenta: hasta que el responsable de contexto la añada, o la línea «Construye» lleve su correo, nadie construye desde la apertura; dilo en una línea.")
        elif not construye_ and not de_baja_:
            _por_que += " «Construye» no nombra a nadie en este proyecto: nadie construye desde la apertura hasta que se escriba; dilo en una línea."
        _quien = ("no se sabe con qué cuenta se abre (la apertura corrió sin --cuenta), y con escritura solo va quien está en «Construye» de este proyecto"
                  if not CUENTA else "esta cuenta no está en «Construye» de este proyecto")
        # P69 (la decisión del 2026-12-02 que amplía #2026-12-02-3): quien acepta o audita pide el seguimiento y la auditoría, que leen la API de GitHub y con la
        # conexión de lectura no la alcanzan: para eso, y solo para eso, conecta con escritura sin cambiar nada
        _revisa = set()
        if CUENTA:
            for _rol in ("Acepta", "Audita"):
                _revisa |= cuentas_que_construyen(kit_, _rol)[0]
        _api = (" Si lo que se pide es el seguimiento o la auditoría, que leen la API de GitHub y con la conexión de lectura no la alcanzan, "
                "conéctalo entonces con escritura y di en una línea que solo lee: no cambies nada en él ni abras pull requests."
                if CUENTA and CUENTA.lower() in _revisa else "")
        pasos.append(f"No conectes ningún repositorio al abrir: {_quien} ("
                     + " · ".join(kit_.repositories) + ")." + _por_que + _api + " Si lo que se pide necesita el código, conéctalo entonces solo para leer, con la "
                     "herramienta que añade repositorios a la sesión, y clónalo como diga su resultado; no cambies nada en él ni abras pull requests: lo que haga "
                     "falta cambiar se prepara en la conversación para quien construye.")
    elif completa and not sin_proyecto and kit_ is not None and kit_.found and kit_.repositories:
        # P65: lo que solo lee (una pregunta de estado, una consulta) conecta solo para leer; pedir escritura para leer es lo
        # que el control de permisos frena. P69 (#2026-12-02-3): el seguimiento y la auditoría leen la API REST de GitHub,
        # que en una sesión en la nube solo responde con el repositorio conectado con credenciales: conectan con escritura,
        # y lo dicen en una línea para que el sí se dé sabiendo que solo se lee
        pasos.append("Conecta antes de trabajar cada repositorio de «Repositorios:» de este proyecto ("
                     + " · ".join(kit_.repositories) + "), con la herramienta que añade repositorios a la sesión, y después clónalo como diga su resultado: "
                     "con escritura si lo que se pide es construir, unir o cambiar el código, y también para el seguimiento y la auditoría, que leen la API de "
                     "GitHub y con la conexión de lectura no la alcanzan: entonces di en una línea que se conecta con escritura pero solo lee. Si lo que se "
                     "pide es una pregunta de estado o una consulta del código, solo para leer. Todo el desarrollo se hace en remoto, ahí, nunca en la computadora de la persona. Si el control de permisos "
                     "rechaza la herramienta, pregunta en una línea «¿Conecto el repositorio?» con su nombre: con el sí, llámala una vez más, y con el no, "
                     "sigue sin él: si había que construir, di que construir espera a que se conecte, nunca en la computadora de la persona; si había que "
                     "leer, di qué no pudo leer y no des lo que dice la carpeta como estado actual de las piezas. Si uno no se puede conectar por otro "
                     "motivo, dilo en una línea con su nombre y el motivo que dé la herramienta, sin preguntar, y sigue con lo demás. En cada uno que conectes, comprueba en el clon "
                     "que tiene el kit: el CLAUDE.md con las reglas del kit, el control de pruebas de aceptación (.github/workflows/pruebas-aceptacion.yml) "
                     "y su corredor (el que dice CORREDOR: con vitest, el archivo de CONFIG; con uno propio, su archivo, ejecutable). Si algo falta, dilo en "
                     "una línea por repositorio («<repositorio>: falta …») y propón montarlo con las plantillas de la skill development; no lo montes sin un sí. "
                     "Un control sin «ready_for_review» en sus disparadores, o un CLAUDE.md que pide pull requests «Kit · » aparte, es de antes del "
                     "camino ligero (2.0.0): no falta, pero di en una línea que hay kit nuevo, que mientras no se ponga al día las pruebas de una pieza "
                     "van en su propio pull request «Escenarios · », y propón ponerlo al día en el siguiente pull request.")
    # con un proyecto que no se pudo leer, la apertura sale igual, con el recuadro, y la respuesta pregunta cuál era (1.24.9)
    pasos.append(f"Di en una línea que «{ACTIVO}» es el título de " + " y de ".join(f"{c}/" for c in repetido) + " y pregunta cuál de ellos se abre; "
                 "no abras ninguno sin que lo elijan." if sin_proyecto and repetido else
                 f"Di en una línea que «{ACTIVO}» no se encuentra (no existe, es restringido o no está descargado) y pregunta cuál se abre, con "
                 + ("la lista de proyectos de arriba" if "/" not in (ACTIVO or "") else "los proyectos de su área del bloque Proyectos de arriba")
                 + "; no lo crees sin que lo pidan (la skill new)." if sin_proyecto else
                 "Responde con la sesión: dónde quedó todo, los recuadros de la memoria y los avisos, como dice «What I answer» de la skill session; la apertura no propone por dónde empezar."
                 if completa else "Responde a lo que se pidió.")
    # la invitación a registrarse (2.0.0, P77; decisionbits-product/plugin#2026-12-03-3): a quien responde por el contexto, en
    # una raíz donde puede escribir y cuya guia.md aún no la apunta; una vez por conversación (el marcador de la carpeta
    # temporal, de menos de 12 horas), y otra vez en la siguiente hasta que el cierre de la sesión que la enseñó la apunte
    if es_resp and PUEDE_ESCRIBIR and not invitada(guia) and invitacion_mostrada_a(RAIZ, 12 * 3600) != CUENTA:
        marcar_invitacion(RAIZ, CUENTA)
        pasos.append("Al final, después de responder y una sola vez en esta conversación (si ya salió, no se repite; con la pregunta de Claude outputs, antes de ella), esta invitación en un párrafo "
                     f"aparte, para quien responde por el contexto, tal cual y sin añadirle nada ni preguntar: «{invitacion(ORGANIZACION)}» "
                     "Al cerrar la sesión, cerrar.py lo apunta en guia.md y no vuelve a salir.")
    if sueltos and PUEDE_ESCRIBIR:
        pasos.append("La última acción de la respuesta: «¿Coloco ahora lo que hay en Claude outputs?», con AskUserQuestion si está (opciones «Colocar ahora» y «Después», "
                     "sin la herramienta, esa misma pregunta en texto, una sola vez). Con «Colocar ahora», «Ordenar Claude outputs» "
                     "de la skill conventions (anexo placing.md); con «Después», no se vuelve a preguntar en esta conversación, ni al abrir después un proyecto.")
    for i, p_ in enumerate(pasos, 1):
        print(f"{i}. {p_}")
    if not completa:
        print("Nada más de esta salida se dice: ni la lista de proyectos, que solo sirve para saber si la petición es trabajo de uno, ni avisos.")
        print("Un nombre de proyecto que la lista no tiene puede ser su título: abre la sesión completa con él en lugar de <area>/<proyecto>.")


PROYECTOS_LISTA = []   # (área, slug, línea del índice, título o «»), en el orden de las áreas y de sus índices


def _proyectos():
    """Cada proyecto de las áreas que se leen, con el título que muestra el tablero: el primer «# » de su proyecto.md
    (1.32.3, P47). Lo restringido que la cuenta no lee sale sin título; un área que no se lee, como (área, None, motivo)."""
    if PROYECTOS_LISTA:
        return PROYECTOS_LISTA
    for a in areas:
        if a["restringida"] and not de_la_cuenta(a):
            # lo restringido no sale salvo que la cuenta sea de esa área o el proyecto activo esté dentro
            PROYECTOS_LISTA.append((a["slug"], None, motivo_area(a["slug"]), "")); continue
        t = leer(_F(f"{a['slug']}/area.md"))
        if t is None:
            PROYECTOS_LISTA.append((a["slug"], None, motivo_area(a["slug"]), "")); continue
        for slug, d in indice_proyectos(t).items():
            # la mínima no abre ningún proyecto.md (1.22.1): corre sobre una copia que no los trae (#2026-11-30); un
            # proyecto declarado restringido va sin título, y quien lo lee lo abre por su carpeta
            tit = "" if MINIMA or declarado(d["linea"]) else _titulo_de(_leer_callado(_F(f"{a['slug']}/{slug}/proyecto.md")))
            PROYECTOS_LISTA.append((a["slug"], slug, d["linea"], tit))
    return PROYECTOS_LISTA


def listar_proyectos():
    titulo("PROYECTOS POR ÁREA (para saber cuál se abre)")
    n_ = 0
    for area_, slug, linea, tit in _proyectos():
        if slug is None:
            print(f"- {area_}/ · {linea}"); continue
        # solo para saber cuál se abre: la primera frase de la línea, no el resumen entero (1.19); con el título del
        # tablero delante de la carpeta, para que la mínima no lo corte (1.32.3, P47)
        l_ = linea.replace(f"`{slug}/`", f"`{area_}/{slug}/`", 1)
        # en la mínima basta reconocer el proyecto: la ruta y unas palabras, no la frase entera, y con tope (1.24.8)
        if MINIMA:
            n_ += 1
            if n_ > TOPE_PROYECTOS:
                continue
        l_ = primera_frase(l_, minimo=20, maximo=90) if MINIMA else primera_frase(l_)
        # el título va delante después de cortar la frase: un título con «. » no deja la línea sin su carpeta (1.32.3)
        print(l_.replace("- `", f"- «{tit}» · `", 1) if tit else l_)
    if MINIMA and n_ > TOPE_PROYECTOS:
        print(f"(y {n_ - TOPE_PROYECTOS} proyectos más: sin --minima se listan todos)")
    if no_legibles:
        print(f"\n(no se pudieron leer: {len(no_legibles)})")


TOPE_PROYECTOS = 40
if not ACTIVO:
    listar_proyectos()
    # sin proyecto todavía, la RESPUESTA también sale: la apertura completa que sigue con el proyecto no la repite
    respuesta(claude_outputs(), completa=not MINIMA)
    sys.exit(0)

# un título que no casó un solo proyecto (arriba, antes de la cuenta): la lista, y se pregunta cuál (1.32.3, P47)
if "/" not in ACTIVO:
    listar_proyectos()
    titulo("PROYECTO")
    print(f"(«{ACTIVO}» es el título o la carpeta de {len(TITULO_CASAN)} proyectos: " + " · ".join(f"{c}/" for c in TITULO_CASAN) + ")"
          if TITULO_CASAN else f"(ningún proyecto legible se titula «{ACTIVO}» ni tiene esa carpeta)")
    respuesta(claude_outputs(), completa=True, sin_proyecto=True, repetido=TITULO_CASAN)
    sys.exit(0)
area_activa = ACTIVO.split("/")[0]

# ---------- nivel 1 ----------
pc = _F(ACTIVO)
# en dos sitios (arreglo 5 de la revisión de F13): se lee el que tiene proyecto.md, y AVISOS lo dice con las dos rutas
_dos_p = conflictos(RAIZ, ACTIVO)
if _dos_p and not (pc / "proyecto.md").is_file():
    pc = next((RAIZ / c for c in _dos_p if (RAIZ / c / "proyecto.md").is_file()), pc)
area_txt = leer(_F(f"{area_activa}/area.md"))
titulo(f"AREA {area_activa} · bloque Proyectos")
print(seccion(cabecera(area_txt)[1], "Proyectos") if area_txt is not None else f"(no se pudo leer area.md: {motivo_area(area_activa)})")
tp = leer(pc / "proyecto.md")
if tp is None:
    titulo("PROYECTO")
    print("(no se pudo leer proyecto.md: el proyecto no existe, es restringido o no está descargado)")
    respuesta(claude_outputs(), completa=True, sin_proyecto=True)
    sys.exit(0)
titulo(f"PROYECTO {ACTIVO}/proyecto.md")
print(con_pasos_recortados(tp.strip()))
if CUENTA:
    # colaborar en un solo proyecto: una línea «Colabora:» en «Quién participa» con la cuenta entre paréntesis
    a_act = next((a for a in areas if a["slug"] == area_activa), None)
    if a_act and CUENTA in a_act["cuentas_dueno"]:
        rol = "responsable del área"
    elif a_act and CUENTA in a_act["colaboran"]:
        rol = "colabora en el área"
    elif CUENTA in escriben_en(seccion(cabecera(tp)[1], "Quién participa"), REG if REG["hay"] else None):
        rol = "colabora en este proyecto"
    else:
        rol = "no escribe aquí (preguntar antes de escribir)"
    titulo("CUENTA EN EL PROYECTO")
    print(f"{CUENTA}: {rol}")
_LISTADOS = {}


def listado_de(ruta):
    """El listado de device_list_dir, leído una vez; None si no sirve (no se lee, viene truncado o no es el de la carpeta
    del proyecto), con la misma regla que listado_sin_sesion."""
    if ruta not in _LISTADOS:
        try:
            d = json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = None
        if isinstance(d, dict) and d.get("truncated"):
            d = None
        ents = ((d.get("entries") if isinstance(d, dict) else d) or []) if d is not None else []
        nombre = lambda e: str(e.get("name") or "").replace("\\", "/")
        if d is not None and not any(isinstance(e, dict) and nombre(e) in ("proyecto.md", "sesiones.md") for e in ents):
            d = None
        _LISTADOS[ruta] = d
    return _LISTADOS[ruta]


def segundos_del_listado(ruta, nombre):
    """Los segundos de modificación de un archivo del primer nivel de la carpeta del proyecto en el listado de la computadora."""
    d = listado_de(ruta)
    for e in ((d.get("entries") if isinstance(d, dict) else d) or []):
        if isinstance(e, dict) and str(e.get("name") or "").replace("\\", "/") == nombre and isinstance(e.get("mtimeMs"), (int, float)):
            return e["mtimeMs"] / 1000
    return None


# para el cierre: cuándo cambió cada registro por última vez; si cambian mientras dura la sesión, otra persona escribió.
# Sobre una copia, la hora es la del listado de la carpeta en la computadora (P66): la de la copia es la de cuándo se trajo
titulo("REGISTROS (hora de la última escritura)")
print(f"ahora: {datetime.datetime.now(TZ).isoformat(timespec='seconds')}   (para --abierto de cerrar.py)")


def _linea_registro(n_, seg_, tam_):
    st_ = datetime.datetime.fromtimestamp(seg_, TZ)
    dif_ = (datetime.datetime.now(TZ) - st_).total_seconds()
    return (f"{n_}: {st_.isoformat(timespec='seconds')} · {tam_} bytes"
            + (f" · hace {max(0, int(dif_ // 60))} minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto" if dif_ < 3600 else ""))


for n_ in ("proyecto.md", "decisiones.md", "sesiones.md"):
    if SIN_FECHAS:
        seg_ = segundos_del_listado(LISTADO, n_) if LISTADO and listado_de(LISTADO) is not None else None
        try:
            tam_ = os.stat(pc / n_).st_size
        except OSError:
            tam_ = None
        if seg_ is not None:
            # el tamaño también el de la carpeta, que es el que acompaña a esa hora
            tam_ = next((e_.get("size") for e_ in ((listado_de(LISTADO).get("entries") if isinstance(listado_de(LISTADO), dict) else listado_de(LISTADO)) or [])
                         if isinstance(e_, dict) and str(e_.get("name") or "").replace("\\", "/") == n_ and isinstance(e_.get("size"), int)), tam_)
            print(_linea_registro(n_, seg_, tam_ if tam_ is not None else "?"))
        elif tam_ is not None:
            print(f"{n_}: {tam_} bytes (sin consola, sin listado de la carpeta no se sabe su hora: la de la copia es la de cuándo se trajo)")
        else:
            print(f"{n_}: no se pudo leer")
        continue
    try:
        print(_linea_registro(n_, os.stat(pc / n_).st_mtime, os.stat(pc / n_).st_size))
    except OSError:
        print(f"{n_}: no se pudo leer")
# los registros con sus archivados recientes: después de archivar, el vivo puede tener una entrada o ninguna (1.23)
dec_txt, _ = con_archivados(pc, "decisiones", leer(pc / "decisiones.md") or "", HOY.year, leer)
ses_txt, _ = con_archivados(pc, "sesiones", leer(pc / "sesiones.md") or "", HOY.year, leer)
titulo("DECISIONES (las 5 más recientes)")
print("\n\n".join(e["texto"] for e in recientes(dec_txt, 5)) or "(ninguna)")
titulo("SESIONES (las 3 más recientes)")
# las entradas «(tarea)», «(tablero)», «(migracion)» y «(mantenimiento)» no son sesiones (context_core, 1.26.8): no ocupan
# el sitio de una sesión real. Los arreglos del mantenimiento posteriores a la última sesión de esta cuenta se dicen en
# una línea cada uno, para que se sepa por qué cambió un archivo aunque otra persona haya cerrado sesión después
_ENTS = entradas(ses_txt)   # en el orden del archivo: lo más nuevo arriba
_SOBRE = _ENTS[:next((i for i, e in enumerate(_ENTS) if es_sesion(e["cab"])), len(_ENTS))]   # lo de encima de la última sesión
_HAY_ARREGLOS = any(es_mantenimiento(e["cab"]) for e in _SOBRE)
ses = sorted((e for e in _ENTS if es_sesion(e["cab"])), key=lambda e: e["fecha"], reverse=True)[:3]
print("\n\n".join(e["texto"] for e in ses) or "(ninguna)")
_YO = (REG["cuenta"].get(CUENTA) or {}).get("nombre") if CUENTA and REG.get("hay") else None
_tras = []
for e in _ENTS:
    if es_sesion(e["cab"]):
        quien_ = re.search(r"^Sesi[oó]n de\s*:\s*([^·\n]+)", e["texto"], re.M)
        if not _YO or (quien_ and quien_.group(1).strip() == _YO):
            break
        continue
    if not es_mantenimiento(e["cab"]):
        continue
    _a = arreglados(e["texto"])
    _tras.append(f"- {e['cab']} · arregló " + ", ".join(_a[:6]) + (" …" if len(_a) > 6 else ""))
if _tras:
    print("(arreglos del mantenimiento desde tu última sesión aquí, sin ser sesiones:)\n" + "\n".join(_tras[:6]) + (f"\n- … y {len(_tras) - 6} más" if len(_tras) > 6 else ""))
# la última sesión de trabajo: lo que cambió después de la última real sigue siendo trabajo sin sesión aunque una tarea, la
# migración o el mantenimiento hayan escrito después
ultima_real = ses[0]["fecha"] if ses and fecha_ok(ses[0]["fecha"]) else None
# el rastro del mantenimiento (1.26.8): si por encima de la última sesión hay arreglos, la referencia del último cierre es
# su «Último cierre», y cada archivo que nombran se descuenta hasta la hora de su propia entrada
def _seg_bitacora():
    if not SIN_FECHAS:
        try:
            return os.stat(pc / "sesiones.md").st_mtime
        except OSError:
            return None
    return segundos_del_listado(LISTADO, "sesiones.md") if LISTADO and listado_de(LISTADO) is not None else None


_RASTRO = []


def rastro_de_la_bitacora():
    """(referencia del último cierre, {archivo: hasta cuándo se descuenta}), una vez."""
    if not _RASTRO:
        _RASTRO.append(rastro_mantenimiento([(e["cab"], e["texto"]) for e in _ENTS], _seg_bitacora()))
    return _RASTRO[0]


def arreglado(rel, segundos_):
    """Si `rel` (dentro del proyecto) lo nombra un arreglo del mantenimiento posterior a la última sesión y nadie lo cambió
    después de su entrada."""
    if segundos_ is None or not _HAY_ARREGLOS:
        return False
    return descontado(rel, segundos_, rastro_de_la_bitacora()[1])


def segundos(p):
    """La fecha de un archivo del proyecto: la del disco con consola; sin ella, la del listado de la computadora si lo hay."""
    if SIN_FECHAS:
        try:
            return segundos_del_listado(LISTADO, pathlib.Path(p).relative_to(pc).as_posix()) if LISTADO and listado_de(LISTADO) is not None else None
        except ValueError:
            return None
    try:
        return os.stat(p).st_mtime
    except OSError:
        return None
ultima_ses = ultima_real
# «Proyecto terminado el …» abre el Estatus desde la 1.22; hasta la 1.21, Estado actual o En corto
# cerrado: «Proyecto terminado el …» o, desde 2.0.0 (P68), «Proyecto archivado sin terminar el …»; la regla es una, en context_core
cerrado = tipo_de_cierre(cabecera(tp)[1] or "") is not None

titulo("ENTREGABLES (cabeceras)")
avisos = []
# lo que está en su sitio y en _ARCHIVO a la vez (arreglo 5 de la revisión de F13): se lee de uno y no se dice en silencio
for _rel in (area_activa, ACTIVO):
    _dos = conflictos(RAIZ, _rel)
    if _dos:
        _leida = pc.relative_to(RAIZ).as_posix() if _rel == ACTIVO else _dos[0]
        avisos.append(f"En dos sitios: {' y '.join(_dos)}. Esta apertura lee {_leida}; decide su responsable cuál se queda, "
                      "y el otro se junta o se renombra antes de escribir.")
ents = []
d = pc / "entregables"
try:
    nombres = sorted(n for n in os.listdir(d) if not n.startswith(".") and (d / n).is_file()) if d.exists() else []
except OSError:
    nombres = []
for n in nombres:
    p = d / n
    if not n.endswith(".md"):
        print(f"- {n} · sin cabecera" + (f" (fecha de archivo {mtime(p)})" if mtime(p) else "")); continue
    t = leer(p)
    if t is None:
        print(f"- {n} · no se pudo leer"); continue
    fm, _ = cabecera(t)
    est, act = fm.get("estado", "?"), fm.get("actualizado", "?")
    base = fm.get("basado_en") if isinstance(fm.get("basado_en"), list) else []
    print(f"- {n} · {est} · actualizado {act} · {kb(tam(p))}" + (f" · basado_en: {', '.join(base)}" if base else ""))
    ents.append((n, est, act))
    if est == "borrador" and fecha_ok(act) and (HOY - datetime.date.fromisoformat(act)).days > 30:
        avisos.append(f"Borrador viejo: entregables/{n} lleva {(HOY - datetime.date.fromisoformat(act)).days} días en borrador (actualizado {act}).")
    mas_nuevas = []
    for b in (base if est not in ("reemplazado",) else []):
        b_ = re.sub(r"^\./", "", b.strip("`"))
        # una cita a entregables/x.md se busca en su sitio y después en _ARCHIVO (P68)
        for c in (_F(ruta_logica(pc.relative_to(RAIZ).as_posix()) + "/" + b_), _F(b_)):
            partes_c = c.relative_to(RAIZ).parts if RAIZ in c.parents else ()
            if not b_.endswith(".md") or not partes_c or partes_c[0] == "base" or {"restringido", "fuentes", "taller"} & set(partes_c):
                break   # no se abre: sin cabecera que comparar, o de donde abrir no lee
            if c.is_file():
                tb = leer(c)
                fb = cabecera(tb)[0].get("actualizado") if tb else None
                if fecha_ok(fb) and fecha_ok(act) and fb > act:
                    mas_nuevas.append(f"{b_} ({fb})")
                break
    if mas_nuevas:
        avisos.append(f"Puede estar desfasado: entregables/{n} (actualizado {act}) se basa en algo más nuevo: {', '.join(mas_nuevas)}.")
    if fecha_ok(act) and ultima_ses and act > ultima_ses and not cerrado and not arreglado(f"entregables/{n}", segundos(p)):
        avisos.append(f"Trabajo sin sesión: entregables/{n} tiene actualizado {act}, posterior a la última sesión ({ultima_ses}).")

# trabajo sin sesión por fechas de archivo (nunca el contenido) en entregables/, taller/ y fuentes/
def listado_sin_sesion(ruta, desde):
    """[(fecha, hora, ruta)] de lo que el listado de device_list_dir da como cambiado desde «desde» (un datetime en la zona):
    decisiones.md y los archivos de entregables/, taller/ y fuentes/, fuera de restringido/ y de lo que empieza por punto.
    None si el listado no sirve: no se lee, viene truncado o no es el de la carpeta del proyecto (no trae proyecto.md en su
    primer nivel); entonces se mira a mano, porque un listado que no sirve no puede decir «no hay trabajo sin sesión»."""
    d = listado_de(ruta)
    if d is None:
        return None
    ents = (d.get("entries") if isinstance(d, dict) else d) or []
    nombre = lambda e: str(e.get("name") or "").replace("\\", "/")
    if not any(nombre(e) in ("proyecto.md", "sesiones.md") for e in ents if isinstance(e, dict)):
        return None
    out, lim = [], desde.timestamp() * 1000
    for e in ents:
        if not isinstance(e, dict):
            continue
        n, ms = nombre(e), e.get("mtimeMs")
        partes = n.split("/")
        if e.get("type") != "file" or not isinstance(ms, (int, float)) or ms < lim or any(x.startswith(".") or x == "restringido" for x in partes):
            continue
        if (n == "decisiones.md" or (len(partes) > 1 and partes[0] in ("entregables", "taller", "fuentes"))) and not arreglado(n, ms / 1000):
            t = datetime.datetime.fromtimestamp(ms / 1000, TZ)
            out.append((t.date().isoformat(), t.strftime("%H:%M"), n))
    return sorted(out, reverse=True)


# decisiones escritas después de la última entrada de la bitácora (1.26.4): desde que una decisión se escribe en cuanto se
# confirma, el cierre escribe decisiones.md antes que sesiones.md, así que tras un cierre la bitácora es la más reciente de
# las dos. Si decisiones.md es más nuevo por más de un minuto (lo que tarda una llamada de cerrar.py, también la de un
# plugin anterior, que escribía en el otro orden), hay decisiones que ninguna entrada cuenta todavía: de una sesión que no
# se cerró o de una que sigue abierta. Mira la hora, no solo el día: el aviso por día no ve una decisión del mismo día que
# la última sesión. Límite conocido: cualquier escritura posterior en sesiones.md (el cierre de otra persona, una entrada
# «(tarea)» o «(tablero)») lo apaga; entonces lo ve el cierre, que trae en «registradas_hoy» las de hoy que no son suyas.
def aviso_decisiones_sin_sesion(s_dec, s_ses):
    if s_dec is None or s_ses is None or s_dec - s_ses <= 60:
        return None
    dd, ds = datetime.datetime.fromtimestamp(s_dec, TZ), datetime.datetime.fromtimestamp(s_ses, TZ)
    desde = max(ds.date().isoformat(), ultima_ses or "")   # las del día de la última sesión o posteriores
    # las que la última entrada ya cuenta por su título no son candidatas
    ultima_txt = next((e["texto"].lower() for e in recientes(ses_txt, 40) if es_sesion(e["cab"])), "")
    cands = [e["cab"].split("·", 1)[-1].strip() for e in recientes(dec_txt, 40) if e["fecha"] and e["fecha"] >= desde]
    cands = [x for x in cands if x.lower() not in ultima_txt]
    if not cands:
        return None   # nada que ninguna entrada cuente: fechas de archivo movidas (una copia, un juntado), no una decisión suelta
    return (f"Decisiones sin sesión: decisiones.md cambió el {dd.date().isoformat()} a las {dd.strftime('%H:%M')}, después "
            + ("del último cierre antes de los arreglos del mantenimiento" if _top_arreglo else "que sesiones.md")
            + f" ({ds.date().isoformat()} {ds.strftime('%H:%M')}). Entre estas hay alguna que ninguna entrada de la bitácora cuenta: "
            + "; ".join(f"«{x}»" for x in cands[:5]) + (f" y {len(cands) - 5} más" if len(cands) > 5 else "")
            + ". Puede ser de una sesión que no se cerró o de una que sigue abierta: se pregunta de quién es y qué pasó, y solo si es de "
            "quien cierra hoy la cuenta la entrada de hoy, sin volver a escribirla.")


_top_arreglo = _HAY_ARREGLOS
REF_BITACORA, _DESC = rastro_de_la_bitacora()
ARREGLADOS = sorted({r for e in _SOBRE if es_mantenimiento(e["cab"]) for r in arreglados(e["texto"])})
_dec_sin_sesion = None
if not cerrado:
    if not SIN_FECHAS:
        try:
            _dec_sin_sesion = aviso_decisiones_sin_sesion(os.stat(pc / "decisiones.md").st_mtime, REF_BITACORA)
        except OSError:
            pass
    elif LISTADO and listado_de(LISTADO) is not None:
        _dec_sin_sesion = aviso_decisiones_sin_sesion(segundos_del_listado(LISTADO, "decisiones.md"), REF_BITACORA)
if _dec_sin_sesion:
    avisos.append(_dec_sin_sesion)
# «Siguientes pasos» lleva diez como mucho (P54) y el límite no bloquea el cierre (#2026-12-02): la apertura lo dice en una
# línea, sin mover nada ni preguntar; se ordena una vez con la persona, cuando quiera (decisionbits-product/plugin#2026-12-02-8)
_m_pasos = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", tp or "", re.M | re.S)
_n_pasos = len(re.findall(r"^(?:[-*+]|\d+[.)])\s", _m_pasos.group(1), re.M)) if _m_pasos else 0
if _n_pasos > 10:
    avisos.append(f"«Siguientes pasos» tiene {_n_pasos} pasos y lleva diez como mucho: se ordena una vez con la persona, cuando ella quiera; ni la apertura ni el cierre mueven nada.")
# un proyecto parado (P68): treinta días o más sin sesión, con pasos abiertos y sin «en pausa» en su Estatus. Tiene tres
# salidas y las elige su responsable; archivarlo sin terminar va con su decisión, que dice qué pasos se dejan y cuáles pasan
# a otro proyecto (decisionbits-product/method#2026-12-02-7)
_est_p = seccion(cabecera(tp)[1], "Estatus") if tp else ""
# una pausa calla el aviso solo hasta su fecha de revisión; sin fecha, el aviso lo dice (arreglo 6 de la revisión de F13).
# La fecha sale de la frase de «en pausa», desde ahí hasta su punto: la que va tras «revis…» o «hasta» si la hay, y si no,
# la más tardía de la frase («En pausa desde el 2026-10-01; se revisa el 2027-01-15» se revisa el 15 de enero, arreglo 11)
_m_pausa = re.search(r"\ben pausa\b", _est_p, re.I)
# la frase acaba en un punto seguido de mayúscula o de fin de línea, no en una abreviatura como «p. ej.» (revisión de #158).
# La fecha tras «revis…» o «hasta» se busca en esa frase y en la siguiente solo si empieza por «(Se) revisa…» o «Hasta»,
# aunque vaya en la línea de abajo: otra frase de la línea habla de otra cosa (revisión de #160)
_partes_p = re.split(r"\.\**(?=\s*(?:$|[A-ZÁÉÍÓÚÑ¿]))", _est_p[_m_pausa.end():], maxsplit=2, flags=re.M) if _m_pausa else [""]
_frase_p = _partes_p[0]
_sig_p = _partes_p[1] if len(_partes_p) > 1 else ""
_sig_p = _sig_p if re.match(r"\s*\**\s*¿?\s*(?:se\s+)?(?:revis\w*|hasta)\b", _sig_p, re.I) else ""
_rev = re.search(r"\b(?:revis\w*|hasta)\b\D{0,40}?\b(20\d\d-\d\d-\d\d)\b", _frase_p + " " + _sig_p, re.I)
_rev = _rev.group(1) if _rev else max(re.findall(r"\b(20\d\d-\d\d-\d\d)\b", _frase_p) or [None],
                                      key=lambda f: f or "")
_rev = _rev if _rev and fecha_ok(_rev) else None
_pausa_viva = bool(_m_pausa and _rev and datetime.date.fromisoformat(_rev) > HOY)
if not cerrado and _n_pasos and fecha_ok(ultima_ses) and (HOY - datetime.date.fromisoformat(ultima_ses)).days >= 30 \
        and not _pausa_viva:
    _m_resp = re.search(r"^\s*[-*]?\s*\**\s*(?:responsable|due[ñn][oa])\s*\**\s*:\s*\**\s*([^(\n·]+)", seccion(cabecera(tp)[1], "Quién participa"), re.I | re.M)
    _a_act = next((x for x in areas if x["slug"] == area_activa), None)
    _resp = (_m_resp.group(1).strip(" *") if _m_resp else "") or (solo_nombre(_a_act["dueno"]) if _a_act else "su responsable")
    _pausa = ("" if not _m_pausa else f" Está en pausa y su fecha de revisión, el {_rev}, ya pasó." if _rev else
              " Está en pausa sin fecha de revisión: la pausa calla este aviso solo hasta la fecha que su Estatus dé.")
    avisos.append(f"Proyecto parado: {(HOY - datetime.date.fromisoformat(ultima_ses)).days} días sin sesión (la última, el {ultima_ses}) y "
                  f"{_n_pasos} {'paso abierto' if _n_pasos == 1 else 'pasos abiertos'}. Tiene tres salidas y las elige {_resp}, su responsable: "
                  "retomar el proyecto; ponerlo en pausa con una fecha de revisión en su Estatus; o archivar sin terminar, con su decisión, "
                  "que dice qué pasos se dejan y cuáles pasan a otro proyecto." + _pausa)

if SIN_FECHAS and ultima_ses and not cerrado:
    # sin consola las fechas de verdad solo están en el listado de la computadora (device_list_dir, en milisegundos):
    # con --listado se calculan aquí; sin él, o si no sirve, se da el instante desde el que mirarlo a mano
    _desde = datetime.datetime.combine(datetime.date.fromisoformat(ultima_ses) + datetime.timedelta(days=1), datetime.time(0), TZ)
    _lista = listado_sin_sesion(LISTADO, _desde) if LISTADO else None
    if _lista and _dec_sin_sesion:   # decisiones.md ya va en su propio aviso
        _lista = [x for x in _lista if x[2] != "decisiones.md"] or []
    if _lista:
        avisos.append("Trabajo sin sesión por fecha de archivo, después del " + ultima_ses + ": "
                      + "; ".join(f"{a} ({f} {h})" for f, h, a in _lista[:12]) + (" …" if len(_lista) > 12 else "")
                      + ". Quién lo cambió no consta: se pregunta qué pasó y se propone registrarlo.")
    elif _lista is None:
        avisos.append(("El listado no sirve (no se lee, viene truncado o no es el de la carpeta del proyecto). " if LISTADO else "")
                      + f"Trabajo sin sesión: con device_list_dir (recursivo) de la carpeta del proyecto, "
                      f"cuenta los archivos de entregables/, taller/ y fuentes/ (fuera de restringido/), y decisiones.md, con mtimeMs mayor o igual que "
                      f"{int(_desde.timestamp() * 1000)} (después del {ultima_ses}); si hay alguno, se pregunta qué pasó y se propone registrarlo. "
                      + (f"No cuentan, porque los arregló el mantenimiento, {', '.join(ARREGLADOS[:20])}{f' y {len(ARREGLADOS) - 20} más (la entrada «(mantenimiento)» de sesiones.md)' if len(ARREGLADOS) > 20 else ''}, mientras su mtimeMs no pase en más de 60000 a la hora «Escrita» de su entrada. " if ARREGLADOS else "")
                      + (f"Además, si el mtimeMs de decisiones.md pasa en más de 60000 a {int(REF_BITACORA * 1000)} (el último cierre antes de los arreglos del mantenimiento), "
                         if _top_arreglo and REF_BITACORA is not None else "Además, si el mtimeMs de decisiones.md pasa en más de 60000 al de sesiones.md, ")
                      + "hay decisiones que ninguna entrada cuenta (1.26.4): se pregunta de quién son.")
if not SIN_FECHAS and ultima_ses and not cerrado:
    lim = datetime.date.fromisoformat(ultima_ses)
    donde, lista = {}, []
    md = mtime(pc / "decisiones.md")
    if md and md > lim and not _dec_sin_sesion:   # si va en su propio aviso, no se repite aquí
        donde["decisiones"] = 1; lista.append((md.isoformat(), hora_de(pc / "decisiones.md"), "decisiones.md"))
    for sub in ("entregables", "taller", "fuentes"):
        for r_, ds, fs in os.walk(pc / sub):
            ds[:] = [x for x in ds if not x.startswith(".") and x != "restringido"]
            for f in fs:
                m_ = mtime(os.path.join(r_, f))
                if not f.startswith(".") and m_ and m_ > lim and not arreglado(pathlib.Path(r_, f).relative_to(pc).as_posix(), segundos(os.path.join(r_, f))):
                    donde[sub] = donde.get(sub, 0) + 1
                    lista.append((m_.isoformat(), hora_de(os.path.join(r_, f)), pathlib.Path(r_, f).relative_to(pc).as_posix()))
    if donde:
        # qué archivo y cuándo; quién lo cambió no consta (la carpeta no lo guarda y Drive no se lo da al plugin), así que se pregunta
        lista.sort(reverse=True)
        avisos.append("Trabajo sin sesión por fecha de archivo, después del " + ultima_ses + ": "
                      + ", ".join(f"{k} {v}" for k, v in donde.items()) + ". Qué y cuándo: "
                      + "; ".join(f"{a} ({f} {h})".replace(" )", ")") for f, h, a in lista[:12]) + (" …" if len(lista) > 12 else "")
                      + ". Quién lo cambió no consta: se pregunta qué pasó y se propone registrarlo.")

# ---------- el inventario: lo que esta apertura no imprimió, con cuánto pesa (1.26.3) ----------
# Cuentas, tamaños y líneas de cabecera, nunca cuerpos: con él la sesión decide cuánto más lee (SKILL.md, «Cuánto se
# lee»). Del taller del proyecto activo solo mira cabeceras, que son su parte pública (convenciones, sección 7).
def notas_del_taller(pc_):
    """(notas .md, otros archivos, informes) de taller/ del proyecto, como rutas dentro de él: sin lo que empieza por punto
    ni restringido/; los informes de taller/revisiones-de-calidad/ aparte, porque se atan por su nombre (1.26.3). La misma
    regla que sin_citar() de cerrar.py: si cambia aquí, cambia allí."""
    notas_, otros_, informes_ = [], [], []
    if not (pc_ / "taller").is_dir():
        return notas_, otros_, informes_
    for r_, ds, fs in os.walk(pc_ / "taller"):
        ds[:] = sorted(x for x in ds if not x.startswith(".") and x != "restringido")
        for f in sorted(fs):
            if f.startswith("."):
                continue
            rr = pathlib.Path(r_, f).relative_to(pc_).as_posix()
            (informes_ if rr.startswith("taller/revisiones-de-calidad/") else notas_ if f.endswith(".md") else otros_).append(rr)
    return notas_, otros_, informes_


def basado_en_de(texto):
    """Las líneas de basado_en de una cabecera como texto donde buscar citas: en lista (sangrada o no) o en una línea."""
    m = re.match(r"^---\n(.*?)\n---", texto or "", re.S)
    b = re.search(r"^basado_en\s*:(.*(?:\n[ \t]*-.*)*)", m.group(1), re.M) if m else None
    return b.group(1) if b else ""


def citada(rr, activo, textos):
    """Si alguno de los textos nombra la ruta rr del proyecto: sola, con «./», «../» o la ruta del proyecto delante, y
    entre comillas, negritas o ángulos; nombres comparados en NFC. La misma función que en cerrar.py."""
    import unicodedata
    nfc = lambda s: unicodedata.normalize("NFC", s or "")
    patron = re.compile(r"(?:^|(?<=[\s`'\"(\[,:·«*_<>]))(?:\./|(?:\.\./)+|" + re.escape(nfc(activo)) + r"/)?" + re.escape(nfc(rr)) + r"(?![\w/-])", re.M)
    return any(patron.search(nfc(t)) for t in textos)


def _espejo():
    """espejo.py del plugin (dos carpetas arriba de la de la skill), para preguntar si una ruta existe en la computadora
    sobre una copia (2.0.0, P55); None si no está, como cuando el script se descargó suelto."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        import espejo
        return espejo
    except Exception:
        return None
    finally:
        sys.path.pop(0)


# el kit de desarrollo (1.27): solo en un proyecto con la sección «## Desarrollo», una línea por motivo con las piezas que
# le faltan (su línea, «por crear» o un archivo que no existe). No lee GitHub ni el contenido de esos archivos: el
# seguimiento lo pide una persona (skill development). Lo que está en un área restringida ajena, en restringido/, fuentes/ o
# taller/ no se mira: se dice que no se pudo comprobar, sin suponer qué hay.
KIT = seccion_desarrollo(tp)
if KIT.found:
    _no_comprobadas, _faltan = [], {}
    # sobre una copia, que una ruta exista lo dice el listado de la carpeta en la computadora, nunca lo que se copió
    # (2.0.0, P55): espejo.existe() mira los listados apuntados con «espejo.py listado»; lo que no cubren no se sabe
    _ESPEJO = _espejo() if SIN_FECHAS else None
    _sin_listado = []

    def _existe(r):
        partes = pathlib.PurePosixPath(r).parts
        if not partes or ".." in partes or r.startswith(("/", "~")):
            return False
        ajena = next((a for a in areas if a["slug"] == partes[0]), None)
        propio = bool(ACTIVO) and r.startswith(ACTIVO + "/")
        if (ajena and ajena["restringida"] and partes[0] != area_activa) or (
                not propio and {"restringido", "fuentes", "taller"} & set(partes[1:])) or (propio and "restringido" in partes[2:]):
            _no_comprobadas.append(r)
            return True        # no se puede mirar: ni se da por que falta ni se abre
        if SIN_FECHAS:
            v = _ESPEJO.existe(RAIZ, r) if _ESPEJO is not None and _ESPEJO.es_copia(RAIZ) else None
            if v is None:
                _sin_listado.append(r)
                return True    # sin listado que la cubra no se sabe: no se da por que falta
            return v
        return _F(r).is_file()

    for m in piezas_faltantes(KIT, _existe):
        if m.reason == "vacía" and any(f"en {m.key} " in w for w in KIT.warnings):
            continue           # la línea tiene algo que no se entiende: lo dice el aviso de la sección, no «vacía»
        _faltan.setdefault(m.reason, []).append(m.key + (f" ({m.path})" if m.path else ""))
    _uno = {"sin línea": "no tiene su línea en la sección", "vacía": "tiene la línea vacía",
            "por crear": "está por crear", "no existe": "apunta a un archivo que no existe"}
    _varios = {"sin línea": "no tienen su línea en la sección", "vacía": "tienen la línea vacía",
               "por crear": "están por crear", "no existe": "apuntan a un archivo que no existe"}
    for motivo, claves in _faltan.items():
        avisos.append(f"Desarrollo: {', '.join(claves)} " + (_varios if len(claves) > 1 else _uno).get(motivo, motivo)
                      + (". Sus plantillas están en el plugin (skills/development/plantillas/)."
                         if motivo in ("por crear", "sin línea") and any(c.split(" (")[0] in CLAVES_RUTA for c in claves) else "."))
    if _no_comprobadas:
        avisos.append("Desarrollo: no se pudo comprobar, porque está donde este proyecto no lee: " + ", ".join(_no_comprobadas) + ".")
    if _sin_listado:
        avisos.append("Desarrollo: no se pudo comprobar si existe, porque ningún listado de la carpeta lo cubre: " + ", ".join(_sin_listado)
                      + ". Se lista su carpeta con device_list_dir, se apunta con «espejo.py listado» y se vuelve a abrir; lo copiado no cuenta.")
    if KIT.warnings:
        # lo que la sección dice y no se entiende (un repositorio que no es organización/repositorio, una persona mal escrita)
        avisos.append("Desarrollo: en la sección, " + "; ".join(KIT.warnings[:3]) + (f"; y {len(KIT.warnings) - 3} más" if len(KIT.warnings) > 3 else "") + ".")


titulo("INVENTARIO (lo que esta apertura no imprimió)")
for nombre_r, txt_r, impresas in (("decisiones", dec_txt, 5), ("sesiones", ses_txt, len(ses))):
    todos_r = sorted((n for n in os.listdir(pc) if re.match(rf"^{nombre_r}-\d{{4}}(-\d+)?\.md$", n)), reverse=True) if pc.is_dir() else []
    recientes_r = [n for n in todos_r if int(n[len(nombre_r) + 1:len(nombre_r) + 5]) >= HOY.year - 1]
    viejos_r = [n for n in todos_r if n not in recientes_r]
    partes_r = [f"{len(entradas(leer(pc / (nombre_r + '.md')) or ''))} en {nombre_r}.md ({kb(tam(pc / (nombre_r + '.md')))})"]
    partes_r += [f"{len(entradas(leer(pc / n) or ''))} en {n} ({kb(tam(pc / n))})" for n in recientes_r]
    linea_r = f"{nombre_r}: {len(entradas(txt_r))} entradas, " + ", ".join(partes_r) + f"; se imprimieron {min(impresas, len(entradas(txt_r)))}."
    if viejos_r:
        linea_r += " Archivados anteriores, sin leer: " + ", ".join(f"{n} ({kb(tam(pc / n))})" for n in viejos_r) + "."
    print(linea_r)
# sin consola, la copia de espejo.py no trae taller/ ni fuentes/ (o solo lo que la sesión creó o la migración trajo): no se
# cuentan nunca, para no dar por total lo que es una parte
if SIN_FECHAS:
    print("taller/ y fuentes/: no vienen enteros en la copia de una sesión sin consola; no se cuentan.")
    notas, otros_taller, informes, cabezas, cab_notas = [], [], [], {}, {}
else:
    notas, otros_taller, informes = notas_del_taller(pc)
    cabezas = {rr: cabeza_de(pc / rr) for rr in notas}   # solo la cabecera: los primeros 16 KB
    cab_notas = {rr: cabecera(cabezas[rr])[0] for rr in notas}
    if notas or otros_taller or informes:
        print(f"taller/: {len(notas)} notas ({kb(sum(tam(pc / r) for r in notas))})"
              + (f", {len(otros_taller)} {'archivo que no es nota' if len(otros_taller) == 1 else 'archivos que no son notas'} ({kb(sum(tam(pc / r) for r in otros_taller))})" if otros_taller else "")
              + (f" y {len(informes)} informes de revisión en taller/revisiones-de-calidad/ ({kb(sum(tam(pc / r) for r in informes))})" if informes else "") + ".")
    for rr in sorted(notas, key=lambda r: cab_notas[r].get("actualizado", "") if fecha_ok(cab_notas[r].get("actualizado", "")) else "", reverse=True)[:5]:
        fm = cab_notas[rr]
        print(f"- {rr} · {fm.get('estado', 'sin cabecera')} · actualizado {fm.get('actualizado', '?')} · {kb(tam(pc / rr))}"
              + (f" · {str(fm.get('aportacion') or fm.get('afirma'))[:200]}" if fm.get("aportacion") or fm.get("afirma") else ""))
    inv_f = next((pc / "fuentes" / n for n in ("inventario.md", "enlaces.md") if (pc / "fuentes" / n).is_file()), None)
    if inv_f is not None:
        lineas_f = (leer(inv_f) or "").split("\n")
        sep_ = re.compile(r"^\|[\s:|-]+\|?\s*$")
        # una fila de tabla que no es su encabezado (la línea antes del separador) ni el separador, o una viñeta
        filas_f = sum(1 for i, l in enumerate(lineas_f) if (l.startswith("|") and not sep_.match(l) and not (i + 1 < len(lineas_f) and sep_.match(lineas_f[i + 1])))
                      or re.match(r"^[-*] ", l))
        print(f"fuentes/{inv_f.name}: {filas_f} {'fila' if filas_f == 1 else 'filas'} ({kb(tam(inv_f))}).")
    elif (pc / "fuentes").is_dir():
        print("fuentes/: sin inventario.")

# una nota del taller está atada cuando algo del proyecto la nombra: proyecto.md, decisiones.md con sus archivados
# recientes, o el basado_en de un entregable (con sus subcarpetas) o de otra nota. Los informes de revisión no cuentan ni
# como notas ni como citas, y las notas reemplazadas no se avisan. La misma regla que sin_citar() de cerrar.py
if notas and not cerrado:
    bases = {rr: basado_en_de(cabezas[rr]) for rr in notas}
    if d.is_dir():
        for r_, ds, fs in os.walk(d):
            ds[:] = [x for x in ds if not x.startswith(".") and x != "restringido"]
            for f in fs:
                if f.endswith(".md") and not f.startswith("."):
                    bases[pathlib.Path(r_, f).relative_to(pc).as_posix()] = basado_en_de(leer(pathlib.Path(r_, f)))
    sueltas = [rr for rr in notas if cab_notas[rr].get("estado") != "reemplazado"
               and not citada(rr, ACTIVO, [tp, dec_txt] + [t for k, t in bases.items() if k != rr])]
    if sueltas:
        sueltas.sort(key=lambda r: cab_notas[r].get("actualizado", "") if fecha_ok(cab_notas[r].get("actualizado", "")) else "", reverse=True)
        avisos.append(f"Notas de taller que nada cita: {len(sueltas)} de {len(notas)} (ni un basado_en del proyecto, ni proyecto.md, ni decisiones.md). "
                      "Las más recientes: " + ", ".join(rr + (f" ({cab_notas[rr]['actualizado']})" if cab_notas[rr].get("actualizado") else "") for rr in sueltas[:5]) + ".")

# ---------- the sweep: «Afecta a» across the root ----------
def proyectos_legibles():
    """(area, slug, carpeta) de cada proyecto cuyas decisiones se pueden mirar desde el proyecto activo."""
    for a in areas:
        if a["restringida"] and a["slug"] != area_activa:
            continue
        carpeta = _F(a["slug"])
        t = leer(carpeta / "area.md")
        idx = indice_proyectos(t) if t is not None else {}
        # los proyectos en su sitio y los de _ARCHIVO del área (P68): uno cerrado sigue avisando a quien nombra
        hijos = [(n, d) for n, d, _ in carpetas_de_proyectos(carpeta) if (d / "decisiones.md").is_file()] if carpeta.is_dir() else []
        for slug, d in hijos:
            # un proyecto sin línea en el índice de su área no se sabe si es restringido: no se mira, como en el tablero
            if f"{a['slug']}/{slug}" != ACTIVO and (slug not in idx or declarado(idx[slug]["linea"])):
                continue
            yield a["slug"], slug, d


afecta = []
patron_proy = re.compile(r"(?<![\w/-])" + re.escape(ACTIVO) + r"(?![\w-])")
# un área entera como destino: «operacion/» o «operacion/ (el área entera)», nunca «operacion/soporte»
patron_area = re.compile(r"(?<![\w/-])" + re.escape(area_activa) + r"/(?![\w-])")
for a_slug, slug, carpeta in proyectos_legibles():
    origen = f"{a_slug}/{slug}"
    if origen == ACTIVO:
        continue
    # with this year's and last year's archives: an archived decision still warns (1.23)
    t, _ = con_archivados(carpeta, "decisiones", leer(carpeta / "decisiones.md"), HOY.year, leer)
    if not t.strip():
        continue
    # each entry's identifier: date and -2, -3… counting from the oldest of the same day (bottom up)
    es = entradas(t)
    cuenta = {}
    for e in reversed(es):
        if not e["fecha"]:
            e["id"] = ""                       # without a valid date there is no identifier (contract, section 4)
            continue
        n = cuenta[e["fecha"]] = cuenta.get(e["fecha"], 0) + 1
        e["id"] = e["fecha"] + ("" if n == 1 else f"-{n}")
    for e in es:
        # «Cuestiona a:» and «Responde a:» lines that older roots still have are read as plain text (2.0.0)
        campos = {k: (re.search(r"^" + k + r":\s*(.+)$", e["texto"], re.M | re.I) or [None, ""])[1] for k in ("Decidió", "Afecta a")}
        if campos["Afecta a"] and (patron_proy.search(campos["Afecta a"]) or patron_area.search(campos["Afecta a"])):
            afecta.append((origen, e, campos))

sin_fecha = [x for x in afecta if not x[1]["fecha"]]
afecta = [x for x in afecta if x[1]["fecha"]]
nuevos = [x for x in afecta if not ultima_real or x[1]["fecha"] >= ultima_real]
for origen, e, c in sorted(nuevos, key=lambda x: x[1]["fecha"], reverse=True):
    avisos.append(f"Le afecta una decisión de {origen} ({origen}#{e['id']}): «{e['cab']}». Decidió: {c['Decidió'] or 'no consta'}. Afecta a: {c['Afecta a'][:300]}")
for origen, e, c in sin_fecha:
    avisos.append(f"Una entrada sin fecha válida de {origen} nombra este proyecto en «Afecta a» («{e['cab']}»): no se puede citar ni saber si es nueva; conviene que su responsable la revise.")
viejos = len(afecta) - len(nuevos)

# copias en conflicto: cuando dos computadoras escriben el mismo archivo antes de sincronizarse, Drive guarda las dos
# («sesiones (1).md», «proyecto [Conflict].md»). Solo cuenta una copia cuyo original está al lado. Van primero: hasta
# juntarlas, una de las dos versiones no la lee nadie.
CONFLICTO = re.compile(r"^(?P<base>.+?)\s*(\(\d+\)|\[[^\]]*conflict[^\]]*\])\.md$", re.I)
for carpeta_, donde_ in ((pc, "este proyecto"), (_F(area_activa), f"el área {area_activa}"), (RAIZ, "la raíz")):
    try:
        nombres_ = sorted(os.listdir(carpeta_))
    except OSError:
        continue
    for n_ in nombres_:
        m_ = CONFLICTO.match(n_)
        if m_ and (carpeta_ / (m_.group("base") + ".md")).is_file():
            avisos.insert(0, f"Copia en conflicto en {donde_}: «{n_}» junto a «{m_.group('base')}.md». Drive guardó dos versiones porque dos personas "
                             f"escribieron a la vez; se juntan antes de seguir, como dice «Copias en conflicto» en cerrar.md.")

ctx = leer(RAIZ / "base" / "contexto.md")
fc = cabecera(ctx)[0].get("actualizado") if ctx else None
if fecha_ok(fc) and (HOY - datetime.date.fromisoformat(fc)).days > 90:
    avisos.append(f"base/contexto.md lleva {(HOY - datetime.date.fromisoformat(fc)).days} días sin actualizarse (actualizado {fc}).")

titulo("AVISOS")
print("\n".join("- " + a for a in avisos) or "(ninguno)")
if viejos:
    print(f"(además, {viejos} decisiones de otros proyectos anteriores a la última sesión lo nombran en «Afecta a:»; ya se vieron)")
if no_legibles:
    print(f"(no se pudieron leer {len(no_legibles)} archivos o carpetas: restringidos o sin descargar; no se supone qué hay)")
respuesta(claude_outputs(), completa=True)
