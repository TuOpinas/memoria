#!/usr/bin/env python3
"""Escribe lo que deja un cierre de sesión (skill session, anexo cerrar.md), archivo por archivo y sin pisar a nadie.

La skill prepara los textos; este script los escribe. De cada archivo hace leer → cambiar → escribir bajo un cerrojo por
archivo, y comprueba justo antes de escribir que el archivo sigue como lo leyó (misma fecha, tamaño y contenido); si cambió
entre medias, vuelve a leerlo y aplica el cambio sobre lo nuevo (compare-and-swap). Así, dos cierres sobre el mismo
proyecto a la vez no se pierden una entrada ni un paso: cada entrada va encima de lo que haya, y cada reemplazo se aplica
sobre la versión que está en el disco. Lo que otra persona escribió desde que se abrió la sesión se dice (--abierto).

Uso:
  cerrar.py <raiz> <area>/<proyecto> <cambios.json> [--cuenta <correo>] [--abierto <hora ISO de la línea «ahora» de abrir.py>]
            [--sin-fechas [--listado <device_list_dir recursivo de la carpeta del proyecto>]] [--forzar <ruta>]... [--fuera-del-area <ruta>]... [--cualquier-fecha] [--sin-rotar] [--comprobar]

cambios.json, todo opcional:
  {"sesion": "## AAAA-MM-DD\\nTema: …\\nAvances: …\\nSesión de: Nombre · plugin X.Y.Z",
   "decisiones": ["## AAAA-MM-DD · Título\\nDecidió: …\\nPor qué: …\\nDescartado: …", …],
   "escribio": ["entregables/x.md", "taller/y.md"], "publico": ["entregables/z.md"],
   "proyecto": {"estatus": "texto entero del bloque Estatus, sin el encabezado: «AAAA-MM-DD · **frase**» y sus viñetas",
                "reemplazos": [{"de": "texto exacto viejo", "a": "texto nuevo"}, …]},
   "area": {"linea": "- `slug/` — descripción",
            "entregables": [{"archivo": "x.md"}, "  - nombre — línea ya escrita · actualizado AAAA-MM-DD", …]},
   "estatus_area": "texto entero del bloque Estatus de area.md, sin el encabezado, con las prioridades debajo de «Siguiente»",
   "otros": [{"ruta": "<relativa a la raíz, dentro del área del proyecto>", "reemplazos": [{"de": "…", "a": "…"}]}, …]}

Se escriben solo los nombres de la 1.22, también en una raíz sin migrar: el bloque Estatus va debajo del título y retira un
«En corto» o un «Panorama» que haya; en un área, retira también «Prioridades ahora», y las prioridades que no estén ya en el
Estatus nuevo se añaden debajo de «Siguiente» (vuelven en «fundidas»), para que no se pierda ninguna; sin ninguno de los
viejos, el Estatus se crea debajo del título. Cada Estatus tiene que empezar por «AAAA-MM-DD · **…**». Una entrada nueva con
«Trabajamos en:», «Pendiente:» o «Descartamos:» se rechaza: los registros viejos se quedan como están, pero lo nuevo se
escribe con «Tema:» y «Descartado:». Un entregable dado como {"archivo": "x.md"} se escribe en area.md como
«  - x — <su aportacion> · actualizado <su fecha>», leídas de su cabecera en entregables/ (o «afirma», si la cabecera aún
no se migró); sin ninguna de las dos, se conserva la línea que ese entregable ya tenía en el bloque y va en «sin_match». Si
«entregables» no viene, las líneas que había debajo del proyecto se conservan: el índice nunca pierde un entregable por un
cierre. «otros» se escribe antes que area.md, para que la línea de un entregable que se publica en la misma llamada lleve
la fecha nueva.

«escribio» y «publico» son los documentos que la sesión escribió (creó o cambió en su contenido) y los que publicó (pasó a
vigente con «pásalo a vigente», skill conventions, anexo publish.md), con su ruta dentro del proyecto. Van a la entrada de la sesión como «Escribió: …» y
«Publicó: …», justo antes de «Sesión de:», cada una solo si trae algo; así el tablero atribuye cada documento a quien lo
escribió y a quien lo publicó (escribir.md, formato de sesiones.md). Cada ruta tiene que estar en entregables/ o taller/ del
proyecto y existir; lo que se publica, en entregables/ y vigente. Con --abierto, la salida trae en «sin_nombrar» los
documentos de entregables/ y taller/ que cambiaron desde que se abrió y no van en ninguna de las dos listas, para que la
sesión diga si son suyos: no se atribuyen solos, porque pudo escribirlos otra persona. Con --comprobar no se escribe nada:
se validan la forma y la autoría (no los reemplazos ni los permisos) y se devuelven «entrada» (la entrada tal como quedaría, con sus líneas) y «sin_nombrar», para enseñar lo que toque
completa antes de pedir el sí. Desde la 1.26.3 devuelve además, sin escribir nada: «parecidas», por cada decisión nueva
que tiene alguna, hasta cinco decisiones del proyecto (con sus archivados de este año y del anterior) cuyo título comparte
dos palabras con significado o más con el suyo, con su identificador, para que la sesión lea cada una y juzgue si la
nueva la reemplaza (cerrar.md, paso 3; desde la 1.26.7 la lista no se enseña; no salen las que ya reemplazó otra). Desde
2.0.0 (P55) no devuelve «sin_citar»: el cierre ya no pregunta por las notas sueltas del taller. Una «Escribió:» o «Publicó:» tecleada en «sesion» se rechaza, y con «escribio» o «publico»
la entrada tiene que llevar «Sesión de: Nombre».

Una decisión se escribe en cuanto se confirma (1.26.4): una llamada con «decisiones» y sin «sesion» las escribe a mitad de
sesión, sin marca del tablero, y devuelve en «registradas» sus identificadores (que se apuntan también en el estado de /tmp
de esta sesión, por raíz y --abierto). Una decisión cuya cabecera «## fecha · título» ya está en el registro o en sus
archivados de este año y del anterior no se escribe otra vez: va en «ya_estaban» o, si su texto es otro, en «distintas»
(tampoco se escribe; el registro no se edita). --comprobar devuelve además «registradas_hoy»: las decisiones de hoy y de
ayer que ya están, con «esta_sesion» si las escribió esta sesión, para que el cierre no dependa de lo que la conversación
recuerda. Las decisiones se escriben antes que la entrada de la bitácora: tras un cierre, sesiones.md es el más reciente de
los dos, y abrir.py avisa cuando decisiones.md es más nuevo (una decisión escrita en una sesión que no se cerró).

Antes de escribir una entrada en sesiones.md o en decisiones.md, si el registro pasa de 1.500 líneas o de 100 KB, o su
entrada más nueva es de un año anterior, se archiva entero como «<registro>-<año>.md» (si ya existe, «-2», «-3»…) y el vivo
queda con su cabecera, su título y la línea «Archivado:»; la entrada de hoy va en el nuevo. Vuelve en «rotados» (de, a,
motivo, entradas). Una llamada sin «sesion» solo mira decisiones.md (1.26.4). --sin-rotar lo evita. abrir.py y el tablero leen los archivados de este año y del anterior junto al vivo.

«Siguientes pasos» lleva diez tareas como mucho (2.0.0, P54), y el límite nunca bloquea un cierre: un cierre que deja más
se escribe igual, con la entrada y las decisiones. Lo que ya pasaba de diez cuando la sesión abrió (un proyecto de antes
de la 2.0.0, o pasos de otra persona) sale sin preguntar: el cierre se queda con las diez primeras de esas tareas por el
orden de la lista y mueve el resto a taller/siguientes-pasos-archivados.md, arriba y debajo de «## <fecha de la sesión>»
(P70); la nota la nombra una línea al principio de «Siguientes pasos», que no es una tarea ni cuenta entre las diez (el
paso que la nombraba en la primera ronda se cambia por esa línea en cuanto el cierre escribe proyecto.md). Una tarea que esta sesión añade no la mueve nunca el cierre por su cuenta (decisionbits-product/method#2026-12-02-9):
si con ella la lista pasa de diez, vuelve «pasos_de_mas» ({"hay", "tope", "pasos", "nuevos"}), también con --comprobar, y
«respuesta» pide proponer cuál sale y por qué y preguntarlo una vez con las preguntas del cierre. Con la respuesta se
repite la llamada solo con eso en «proyecto»: un reemplazo que quita o junta tareas, o «a_la_nota», la lista de las
primeras líneas de las tareas que van a la nota. Qué es de esta sesión: las tareas que no estaban en proyecto.md en la
primera llamada de la sesión (raíz y --abierto), que se guarda con el estado de la sesión; sin --abierto, las que no
están en el disco al empezar la llamada. Cada tarea se mueve entera, con sus líneas de debajo. La nota nueva lleva la cabecera de una nota del taller; la que ya existe
no pierde nada. Vuelve en «pasos_archivados» ({"nota", "movidos"}); --comprobar lo dice sin escribir. Si la nota no se
puede escribir, el cierre se escribe igual, las tareas se quedan, la nota va en «fallidos» y «pasos_sin_archivar» lo dice.
Las tareas cuentan como movidas solo si proyecto.md se escribe: si se rechaza o falla, la nota vuelve a como estaba (la
nueva se borra), las tareas se quedan y «pasos_sin_archivar» lo dice con «por»: «proyecto». Lo que la misma llamada mueve
a la nota no cuenta para la comprobación de encoger a menos de la mitad (arreglos de la revisión de F12). Segunda ronda:
una tarea cuyo bloque ya está en la nota no se añade otra vez y sale de proyecto.md igual; la nota vuelve byte a byte, y
solo si sigue con la huella entera que le dejó esta llamada y proyecto.md tiene todavía esas tareas; sobre una copia, lo
que las tareas movidas quitan de proyecto.md se apunta en su estado («a_la_nota») para que «espejo.py devolver» no lo
cuente como encoger.
Sobre una copia (espejo.py), la nota se escribe solo si se registró o se declaró nueva antes de la llamada: --comprobar
dice en «respuesta» cuál de las dos toca («preparar»: nuevo, registrar o listado). Se cuenta como la apertura: cada viñeta
o número al principio de la línea. Una decisión a mitad de sesión no lo mira.

Antes de escribir nada se comprueba todo: «sesion» empieza por «## AAAA-MM-DD» y cada decisión por «## AAAA-MM-DD · », y esa
fecha es hoy o ayer en la zona horaria de guia.md (la línea HOY de abrir.py), nunca la del reloj de la consola o del
contenedor, que van en UTC y por la tarde ya dicen mañana; una fecha distinta a propósito pasa solo con --cualquier-fecha;
cada ruta de «otros» está dentro del área del proyecto (fuera, solo con --fuera-del-area y nunca guia.md, base/ ni
restringido/). Con --cuenta, el Estatus del área lo escribe solo su responsable (la celda Cuenta de guia.md) y la línea del
proyecto en area.md, el responsable o quien colabora en el área; lo que no toca va en «rechazados». Cada entrada de registro va
arriba del todo, debajo del título; una igual que ya esté no se repite. Un reemplazo cuyo texto viejo no aparece
exactamente una vez, cruza un encabezado «## » o pasa de doce líneas no se aplica y vuelve en «sin_match». Un archivo que
encogería a menos de la mitad no se escribe salvo con --forzar <ruta>. `actualizado` de la cabecera se pone a hoy (salvo cuando lo único que cambia es la cabecera, como añadir `aportacion`) (en la
zona horaria de guia.md) en cada archivo escrito; los finales de línea se conservan como estaban.

El rastro del mantenimiento (1.26.8) va solo en su llamada, con {"mantenimiento": {"arreglos": [{"ruta": …, "que":
"cabecera|movido|renombrado|cita", "de": …}]}} y --cuenta, primero con --comprobar y después sin él: escribe una entrada
«## AAAA-MM-DD (mantenimiento)» con «Arregló:», «Último cierre:» y «Escrita:», que no es una sesión (sin rotación, sin
marca del tablero, sin recuadro de cierre). Lo que comprueba y por qué está en rastro(), abajo. Una «sesion» con una
etiqueta de las que no son sesiones en su cabecera se rechaza, y una clave que no es de las de arriba, también: un nombre
mal escrito no se pierde en silencio.

Lo primero, antes que todo lo demás (1.26): si guia.md tiene la sección «Versión mínima del plugin» y este script es de un
plugin anterior a esa versión (ESTE_PLUGIN, que pone release.sh), o la sección no dice qué versión, no escribe nada, ni con
--comprobar: imprime el JSON con «error» (el motivo en llano, con cómo actualizar), «solo_lectura», «version_minima» y
«plugin», y sale con 6.

Imprime siempre un JSON: «escritos», «sin_match», «rechazados», «fallidos» (un archivo que no se pudo leer o escribir, con
el motivo), «ajenos» (archivos que alguien cambió desde --abierto, con la hora; también los que cambiaron mientras este
cierre escribía; nunca los que este mismo cierre escribió), «reintentos», «hora» (ahora, ISO 8601 en minutos UTC, para la
marca del tablero), «documento» (el id de esa marca) y «escrito_en» (la hora de esta escritura; una llamada que se repite lleva el
--abierto de la apertura, como todas las de la sesión); y, si alguno de «publico» no quedó vigente tras los reemplazos de «otros», «no_publicado» con
esas rutas y un «error»: no se escribe la entrada ni lo demás (solo «otros» y, si tocaba, la rotación de los registros), y la
llamada se repite arreglada, sin los reemplazos de «otros» que ya salieron en «escritos» (1.24.2). Con --sin-fechas (sobre la copia del contenedor, el camino de la sesión desde 2.0.0: la copia lleva la fecha de cuándo se trajo) «ajenos» va vacío,
salvo con --listado (2.0.0, P66): el device_list_dir recursivo de la carpeta del proyecto tomado justo antes de esta llamada,
guardado tal cual en un archivo. Con él y --abierto, lo que cambió en la computadora desde que se abrió va en «ajenos» si
esta sesión no lo devolvió, y en «sin_nombrar» (solo de entregables/ y taller/, solo al cerrar) si lo devolvió y la entrada
no lo nombra. Lo devuelto lo dice lo que la sesión escribió, no la hora: «espejo.py hecho» apunta cuándo y con qué tamaño
devolvió cada archivo, y un archivo es de esta sesión si el listado le da ese tamaño y una hora no más de dos minutos
posterior a esa devolución. Un listado que no se lee, viene truncado o no es el de la carpeta del proyecto no cuenta.
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys
import tempfile
import time

ESTE_PLUGIN = "1.32.5"   # la versión del plugin de este script: la pone release.sh, y con ella se compara la versión mínima de la raíz (1.26)
INTENTOS = 5
MAX_LINEAS_REEMPLAZO = 12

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
from context_core.compat import (registro_personas, fila_cuentas, con_archivados, archivados_de,  # noqa: E402
                                 colaboran_en, escriben_en, nombre_de, es_sesion, es_mantenimiento, rastro_mantenimiento,
                                 descontado, clave_ruta, proyecto_terminado)
from context_core.minimum import puerta_de_escritura, VERSION_MINIMA_ESTRUCTURA  # noqa: E402
from context_core.rules import with_archives  # noqa: E402
# los cambios sobre el texto viven en context_core.write desde la 1.25.5: el servidor escribe con las mismas funciones
from context_core.write import (with_header_today as cabecera_hoy, only_header_changed as solo_cabecera,  # noqa: E402
                                with_entry_on_top as con_entrada_arriba, without_block as sin_bloque, with_block,
                                ROTATE_LINES as LIMITE_LINEAS, ROTATE_BYTES as LIMITE_BYTES, rotation_reason,
                                plan_rotation)
# la rotación de los registros (escribir.md, sección 8) vive en context_core.write desde la 1.26, como en el servidor;
# aquí quedan el cerrojo, la creación del archivado sin pisar nada y la escritura del vivo
MOTIVOS_ROTACION = {"lines": f"pasa de {LIMITE_LINEAS} líneas", "bytes": f"pasa de {LIMITE_BYTES // 1000} KB", "year": "cambió el año"}


def con_bloque(t, nombre, cuerpo, antes_de=None, alias=()):
    return with_block(t, nombre, cuerpo, before=antes_de, aliases=alias)
# --- fin de quién escribe ---


def zona_horaria(raiz, defecto="America/Mexico_City"):
    """La zona de la organización, como la lee abrir.py: la línea «Zona horaria:» de guia.md; si no, Ciudad de México."""
    try:
        m = re.search(r"^\s*[-*]?\s*\**\s*zona horaria\s*\**\s*:\s*\**\s*`?\s*([A-Za-z0-9_+-]+(?:/[A-Za-z0-9_+-]+){0,2})",
                      (raiz / "guia.md").read_text(encoding="utf-8-sig"), re.M | re.I)
    except OSError:
        m = None
    try:
        from zoneinfo import ZoneInfo
    except Exception:
        return None
    for z in ([m.group(1)] if m and not m.group(1).startswith("[") else []) + [defecto]:
        try:
            return ZoneInfo(z)
        except Exception:
            continue
    return None


def escribe_en_proyecto(raiz, area, pd, guia, cuenta):
    """(escribe, responsables, texto de proyecto.md): si la cuenta responde por el proyecto o colabora en él, por la
    tabla de áreas de guia.md (responsable o «Colabora» del área) y las líneas «Responsable:» y «Colabora:» de su «Quién
    participa» (P57, y la revisión de F12)."""
    reg = registro_personas(guia)
    duenos, colab = celda_cuenta(raiz, area)
    try:
        tp = (pd / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        tp = ""
    quien = re.search(r"^## Qui[eé]n participa\s*$(.*?)(?=^## |\Z)", tp, re.M | re.S)
    # la línea «Responsable:» del proyecto también escribe (revisión de F12): quien responde por un proyecto puede no estar
    # en la fila de su área; la regla es una, en context_core (escriben_en), y la usan la apertura, el cierre y el tablero
    escribe = cuenta in duenos | colab | escriben_en(quien.group(1) if quien else "", reg if reg.get("hay") else None)
    return escribe, duenos, tp


def fuera_del_proyecto(raiz, activo, guia, cuenta):
    """El motivo en llano por el que esta cuenta no escribe en el proyecto, o None si escribe (P57). Leer sigue abierto:
    esto solo para lo que cerrar.py escribiría. Sin cuenta no se sabe quién escribe, y no se rechaza."""
    if not cuenta:
        return None
    area = activo.split("/", 1)[0]
    escribe, duenos, _ = escribe_en_proyecto(raiz, area, raiz / activo, guia, cuenta)
    if escribe:
        return None
    reg = registro_personas(guia)
    nombres = sorted({nombre_de(d, reg) or d for d in duenos})
    quienes = (" y ".join(nombres) + f", que responde{'n' if len(nombres) > 1 else ''} por {area}") if nombres \
        else f"quien responde por {area} en la tabla de áreas de guia.md"
    return (f"{cuenta} no responde por {activo} ni colabora en él, así que no escribe aquí: escribe {quienes}, y quien "
            f"colabora en el área o en el proyecto. Para trabajar aquí, pide a {nombres[0] if nombres else 'su responsable'} "
            "que te añada en «Colabora:» del proyecto; o pásale lo de hoy para que lo registre. Leer sí puedes. "
            "No se escribió nada")


def celda_cuenta(raiz, area):
    """(responsables, colaboran) del área según la tabla de guia.md: la celda Cuenta hasta la 1.24, Responsable y
    Colabora por «Quién es quién» desde la 1.25."""
    try:
        guia = (raiz / "guia.md").read_text(encoding="utf-8-sig")
    except OSError:
        return set(), set()
    m = re.search(r"^##\s+Áreas\s*$(.*?)(?=^##\s|\Z)", guia, re.M | re.S)
    cab, reg = None, registro_personas(guia)
    for l in (m.group(1) if m else "").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if cab is None:   # las columnas por su encabezado; sin él, la cuarta como Cuenta, como siempre
            cab = c; continue
        if c[0].strip("`").rstrip("/") == area:
            de, co, _ = fila_cuentas(cab, c, reg)
            return de, co
    return set(), set()


# ---------- leer y escribir ----------
def leer(p):
    with open(p, "rb") as f:
        b = f.read()
    st = os.stat(p)
    t = b.decode("utf-8-sig", errors="replace")
    crlf = "\r\n" in t
    return t.replace("\r\n", "\n"), (st.st_mtime_ns, st.st_size, hashlib.sha1(b).hexdigest()), crlf


def igual(p, firma):
    try:
        st = os.stat(p)
    except OSError:
        return False
    if (st.st_mtime_ns, st.st_size) != firma[:2]:
        return False
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest() == firma[2]


def escribir(p, texto, crlf):
    """Escribe en un temporal único al lado y lo pone en su sitio: nadie lee un archivo a medias."""
    if crlf:
        texto = texto.replace("\n", "\r\n")
    fd, tmp = tempfile.mkstemp(prefix="." + p.name + ".", suffix=".cerrar-tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return os.stat(p).st_mtime_ns


def escribir_crudo(p, b):
    """Como escribir(), con los bytes tal cual: devuelve un archivo a como estaba, con su BOM y sus finales de línea."""
    fd, tmp = tempfile.mkstemp(prefix="." + p.name + ".", suffix=".cerrar-tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(b)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return os.stat(p).st_mtime_ns


class Cerrojo:
    """Un cerrojo por archivo entre procesos de la misma computadora (en el /tmp que comparten las conversaciones)."""
    def __init__(self, p):
        h = hashlib.sha1(str(pathlib.Path(p).resolve()).encode()).hexdigest()[:16]
        self.ruta = os.path.join(tempfile.gettempdir(), f"memoria-cerrar-{h}.lock")
        self.f = None
    def __enter__(self):
        try:
            import fcntl
            self.f = open(self.ruta, "a+")
            fcntl.flock(self.f, fcntl.LOCK_EX)
        except Exception:
            self.f = None
        return self
    def __exit__(self, *a):
        if self.f:
            try:
                import fcntl
                fcntl.flock(self.f, fcntl.LOCK_UN)
            except Exception:
                pass
            self.f.close()


# ---------- los cambios sobre el texto ----------
MAX_TAREAS = 10   # «Siguientes pasos» lleva diez como mucho (P54, shared-memory/plugin-memoria#2026-12-01-4)


def tareas(t):
    """Las tareas de «Siguientes pasos»: cada línea de primer nivel que empieza por una viñeta o un número, como las
    cuenta la apertura (abrir.py, con_pasos_recortados)."""
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", t or "", re.M | re.S)
    return len(re.findall(r"^(?:[-*+]|\d+[.)])\s", m.group(1), re.M)) if m else 0


# Lo que pasa de diez sale a una nota del taller (P70, decisionbits-product/plugin#2026-12-02-4): el cierre se queda con los
# primeros por el orden de la lista, mueve el resto sin preguntar y un paso nombra la nota
NOTA_PASOS = "taller/siguientes-pasos-archivados.md"
_PASO = re.compile(r"^(?:[-*+]|\d+[.)])\s")


def bloques_de_pasos(t):
    """«Siguientes pasos» partido en (inicio, fin, cabeza, [bloques], cola): cada bloque es una tarea con sus líneas de
    debajo (continuaciones, subviñetas) hasta la tarea siguiente, para moverla entera; la cola, las líneas en blanco del
    final. None si no hay sección."""
    m = re.search(r"^## Siguientes pasos[ \t]*\n(.*?)(?=^## |\Z)", t or "", re.M | re.S)
    if not m:
        return None
    lineas = m.group(1).split("\n")
    inicios = [i for i, l in enumerate(lineas) if _PASO.match(l)]
    if not inicios:
        return m.start(1), m.end(1), m.group(1), [], ""
    fin = len(lineas)
    while fin > inicios[-1] + 1 and not lineas[fin - 1].strip():
        fin -= 1
    bloques = ["\n".join(lineas[a:b]) for a, b in zip(inicios, inicios[1:] + [fin])]
    return m.start(1), m.end(1), "\n".join(lineas[:inicios[0]]), bloques, "\n".join(lineas[fin:])


# La nota la nombra una línea al principio de «Siguientes pasos», que no es un paso ni cuenta entre los diez (tercera
# ronda de P70). El paso que la nombraba (primera ronda) se vuelve esa línea
LINEA_NOTA = (f"Los pasos que no caben en esta lista están, por fecha, en `{NOTA_PASOS}`: siguen pendientes; "
              "para traer uno de vuelta, se sube aquí.")
_PASO_VIEJO_NOTA = re.compile(r"^[-*+]\s+Los pasos que no cabían en esta lista\b")


def es_paso_de_la_nota(bloque):
    """El paso que la primera ronda de P70 generaba para nombrar la nota: no es una tarea, no cuenta y el cierre lo
    cambia por la línea. Cualquier otro paso que hable de la nota es un paso como los demás."""
    return bool(_PASO_VIEJO_NOTA.match(bloque)) and "siguientes-pasos-archivados.md" in bloque


def huella_de_paso(bloque):
    """Un paso, para saber si ya estaba cuando la sesión abrió: su texto sin contar espacios ni saltos."""
    return hashlib.sha1(re.sub(r"\s+", " ", bloque).strip().encode("utf-8")).hexdigest()[:16]


def huellas_de_pasos(t):
    b = bloques_de_pasos(t)
    return [huella_de_paso(x) for x in b[3]] if b else []


def primera_linea(bloque):
    return bloque.split("\n", 1)[0].strip()


def reparto_de_pasos(t, al_abrir, pedidos=()):
    """Qué pasa con «Siguientes pasos» de t (proyecto.md como lo dejaría el cierre), sabiendo los pasos que el proyecto
    tenía cuando la sesión abrió («al_abrir», sus huellas) y los que la persona mandó a la nota («pedidos», la primera
    línea de cada uno). Devuelve (a_la_nota, elegidos, sin_paso, de_mas):
    - a_la_nota: los bloques que salen a la nota, en el orden de la lista: los pedidos, y de los que ya estaban al abrir,
      los que van después de los MAX_TAREAS primeros. La nota la nombra una línea que no es un paso: no cuenta. Un paso que la sesión añadió no sale nunca por su cuenta (decisionbits-product/method#2026-12-02-9);
    - elegidos: cuántos de ellos pidió la persona;
    - sin_paso: los pedidos que no son la primera línea de ningún paso;
    - de_mas: None, o {"hay", "tope", "pasos", "nuevos"} si después de eso la lista sigue pasando de diez: es la pregunta."""
    b = bloques_de_pasos(t)
    if not b:
        return [], 0, [str(p) for p in pedidos], None
    bloques = b[3]
    es_nota = [es_paso_de_la_nota(x) for x in bloques]
    elegidos, sin_paso = set(), []
    for p in pedidos:
        q = str(p).strip()
        i = next((i for i, x in enumerate(bloques) if i not in elegidos and not es_nota[i]
                  and q and (primera_linea(x) == q or x.strip() == q)), None)
        if i is None:
            sin_paso.append(q)
        else:
            elegidos.add(i)
    abiertos = set(al_abrir or [])
    resto = [i for i in range(len(bloques)) if i not in elegidos and not es_nota[i]]
    viejos = [i for i in resto if huella_de_paso(bloques[i]) in abiertos]
    nuevos = [i for i in resto if i not in set(viejos)]
    solos = viejos[MAX_TAREAS:]
    salen = sorted(elegidos | set(solos))
    quedan = [i for i in resto if i not in set(solos)]
    total = len(quedan)
    de_mas = None
    if total > MAX_TAREAS:
        de_mas = {"hay": total, "tope": MAX_TAREAS, "pasos": [primera_linea(bloques[i]) for i in quedan],
                  "nuevos": [primera_linea(bloques[i]) for i in quedan if i in set(nuevos)]}
    return [bloques[i] for i in salen], len(elegidos), sin_paso, de_mas


def texto_de_mas(de_mas, escrito):
    """La línea de «respuesta» que pide la pregunta de los pasos (P70, segunda ronda): una, y nunca bloquea."""
    n = de_mas["hay"]
    que = (f"«Siguientes pasos» quedó con {n} y lleva diez como mucho" if escrito
           else f"«Siguientes pasos» quedaría con {n} y lleva diez como mucho")
    return (f"{que}: un paso nuevo se pesa contra los que hay, y el cierre no saca ninguno por su cuenta. Propón cuál sale y por qué "
            "(ya está hecho, son dos que son uno, o no es para las próximas sesiones y va a la nota), y pregúntalo una vez, con las "
            "preguntas del cierre; el paso nuevo no es el que se queda fuera sin esa pregunta. Con la respuesta, "
            + ("repite la llamada solo con eso en «proyecto» y con el mismo --abierto" if escrito else "la llamada que escribe lo lleva en «proyecto»")
            + ": un reemplazo que quita el paso hecho o junta los dos, o «a_la_nota» con la primera línea de cada paso que va a "
            "la nota del taller. "
            "Sin respuesta, el cierre queda escrito con todos y la próxima apertura lo avisa.")


def sin_pasos_archivados(t, movidos):
    """El texto con los bloques de «movidos» fuera de «Siguientes pasos», sin el paso viejo que nombraba la nota y, si
    salió alguno de los dos, con la línea que nombra la nota entre el encabezado y el primer paso, una sola vez. Solo
    quita lo que de verdad se escribió en la nota: si otro cambió la lista entre medias, lo que no está se queda."""
    b = bloques_de_pasos(t)
    if not b:
        return t
    ini, fin, cabeza, bloques, cola = b
    quedan, quitados = [], 0
    pend = list(movidos or [])
    for x in bloques:
        if x in pend:
            pend.remove(x); quitados += 1
        elif es_paso_de_la_nota(x):
            quitados += 1
        else:
            quedan.append(x)
    if not quitados:
        return t
    if "siguientes-pasos-archivados.md" not in cabeza:
        cabeza = (cabeza.rstrip("\n") + "\n" if cabeza.strip() else "") + LINEA_NOTA + "\n"
    cuerpo = cabeza.rstrip("\n") + "\n" + ("\n" + "\n".join(quedan) + "\n" if quedan else "") + (cola if cola else "")
    if not cuerpo.endswith("\n"):
        cuerpo += "\n"
    return t[:ini] + cuerpo + t[fin:]


def ya_en_la_nota(t, bloque):
    """Si la nota ya tiene ese paso entero: sus mismas líneas, desde el principio de una línea y sin más líneas sangradas
    debajo (que serían de otro paso más largo)."""
    x = (bloque or "").rstrip("\n")
    return bool(x.strip()) and re.search(r"^" + re.escape(x) + r"[ \t]*(?:\n(?![ \t]+\S)|\Z)", t or "", re.M) is not None


def nota_con_pasos(t, fecha, movidos, activo):
    """La nota del taller con los pasos de hoy arriba, debajo de «## fecha»: nueva (t vacío) con su cabecera de nota del
    taller (escribir.md, sección 5), o la que ya había, sin tocar lo de antes. Un paso cuyo bloque ya está en la nota no
    se añade otra vez (el cierre repetido después de que proyecto.md no llegara a la carpeta): sale de proyecto.md igual
    (segunda ronda de los arreglos de la revisión de F12). Si ya los tiene todos, devuelve la nota tal cual."""
    movidos = [x for x in movidos if not ya_en_la_nota(t, x)]
    if not movidos:
        return t
    bloque = "\n".join(x.rstrip("\n") for x in movidos) + "\n"
    if not (t or "").strip():
        return (f"---\nestado: borrador\nactualizado: {fecha}\n"
                "aportacion: \"Los siguientes pasos que el cierre de sesión sacó de proyecto.md al pasar de diez: siguen pendientes, los más recientes arriba.\"\n"
                f"basado_en:\n  - {activo}/proyecto.md\n---\n\n# Siguientes pasos archivados\n\n"
                "Los pasos que no cabían en «Siguientes pasos» de proyecto.md, que lleva diez como mucho. El cierre de sesión los "
                "mueve aquí por el orden de la lista: siguen pendientes. Para traer uno de vuelta, se sube a proyecto.md.\n\n"
                f"## {fecha}\n{bloque}")
    m = re.search(rf"^## {re.escape(fecha)}[ \t]*\n", t, re.M)
    primero = re.search(r"^## ", t, re.M)
    if m and primero and m.start() == primero.start():   # otro cierre de hoy: lo nuevo arriba del mismo día
        return t[:m.end()] + bloque + t[m.end():]
    if primero:
        return t[:primero.start()] + f"## {fecha}\n{bloque}\n" + t[primero.start():]
    return t.rstrip("\n") + f"\n\n## {fecha}\n{bloque}"


def con_reemplazos(t, reemplazos, sin_match, ruta):
    for r in reemplazos or []:
        de, a = r.get("de", ""), r.get("a", "")
        n = t.count(de) if de else 0
        if n != 1:
            sin_match.append({"ruta": ruta, "de": de[:120], "veces": n, "motivo": "no aparece exactamente una vez"}); continue
        if re.search(r"^## ", de, re.M) or de.count("\n") >= MAX_LINEAS_REEMPLAZO:
            sin_match.append({"ruta": ruta, "de": de[:120], "veces": n, "motivo": "cruza un encabezado o pasa de doce líneas: parte el reemplazo"}); continue
        t = t.replace(de, a)
    return t


def clave_cabecera(texto, clave):
    """El valor de una clave de la cabecera YAML, sin comillas; None si no está."""
    m = re.match(r"^---\n(.*?)\n---\n", texto.replace("\r\n", "\n"), re.S)
    if not m:
        return None
    v = re.search(r"^" + re.escape(clave) + r":[ \t]*(.*)$", m.group(1), re.M)
    if not v:
        return None
    v = v.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1].replace('\\"', '"')
    return v or None


def sublineas_de(t, slug):
    """{nombre: línea} de los entregables que el bloque Proyectos ya lista debajo de un proyecto."""
    m = re.search(r"^## Proyectos\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    out, dentro = {}, False
    for l in (m.group(1) if m else "").split("\n"):
        if re.match(r"^- `" + re.escape(slug) + r"/?`", l):
            dentro = True; continue
        if dentro and l.startswith("  "):
            mm = re.match(r"^\s+-\s+([\w.-]+)", l)
            if mm:
                out[mm.group(1)] = l.rstrip()
            continue
        dentro = False
    return out


def lineas_entregables(pd, entregables, sin_match, rel, existentes):
    """Las líneas de los entregables para area.md: un texto se deja tal cual; {"archivo": "x.md"} se arma con la
    aportacion y la fecha de su cabecera (sección 2 de escribir.md: la línea es su aportacion). Si no se puede armar,
    se conserva la línea que ese entregable ya tenía: el índice nunca pierde una por un cierre."""
    fuera = []
    for e in entregables or []:
        if isinstance(e, str):
            fuera.append(e); continue
        nombre = str((e or {}).get("archivo", "")).replace("\\", "/").strip("/")
        nombre = nombre[len("entregables/"):] if nombre.startswith("entregables/") else nombre
        tallo = pathlib.PurePosixPath(nombre).stem if nombre else ""
        p = pd / "entregables" / nombre
        if not nombre or ".." in nombre.split("/") or not p.is_file():
            sin_match.append({"ruta": rel, "de": f"(entregable {nombre or '?'})", "veces": 0, "motivo": "no existe en entregables/" + ("; se conservó su línea de antes" if tallo in existentes else "")})
            if tallo in existentes:
                fuera.append(existentes[tallo])
            continue
        try:
            texto = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            texto = ""
        aporta = clave_cabecera(texto, "aportacion") or clave_cabecera(texto, "afirma")
        fecha = clave_cabecera(texto, "actualizado")
        if not aporta:
            sin_match.append({"ruta": rel, "de": f"(entregable {nombre})", "veces": 0, "motivo": "no tiene aportacion en la cabecera" + ("; se conservó su línea de antes" if tallo in existentes else ": pásale la línea escrita")})
            if tallo in existentes:
                fuera.append(existentes[tallo])
            continue
        fuera.append(f"  - {tallo} — {aporta}" + (f" · actualizado {fecha}" if fecha else ""))
    return fuera


def prioridades_viejas(t):
    """Las viñetas de «Prioridades ahora» (hasta la 1.21), para no perder ninguna al escribir el Estatus del área."""
    m = re.search(r"^## Prioridades ahora\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    out = []
    for l in (m.group(1) if m else "").split("\n"):
        x = l.strip()
        if re.match(r"^([-*]|\d+[.)])\s+", x):
            out.append(re.sub(r"^([-*]|\d+[.)])\s+", "", x))
        elif x and out:
            out[-1] += " " + x
    return [x for x in out if not x.startswith("[")]


def con_siguientes(estatus, nuevas):
    """Añade debajo de «Siguiente» las prioridades que el Estatus no trae (por su texto). Devuelve (texto, añadidas)."""
    faltan = [x for x in nuevas if x and x not in estatus]
    if not faltan:
        return estatus, []
    lineas = estatus.rstrip("\n").split("\n")
    idx = next((k for k, l in enumerate(lineas) if re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?", l, re.I)), None)
    if idx is None:
        idx = next((k for k, l in enumerate(lineas) if re.match(r"^\s*[-*]\s*\**\s*Se completó", l, re.I)), 0)
        lineas[idx + 1:idx + 1] = ["- **Siguiente:**"]; idx += 1
    fin = idx + 1
    while fin < len(lineas) and re.match(r"^\s{2,}[-*]\s+", lineas[fin]):
        fin += 1
    lineas[fin:fin] = [f"  - {x}" for x in faltan]
    return "\n".join(lineas) + "\n", faltan


def con_linea_proyecto(t, slug, linea, entregables):
    """En el bloque Proyectos de area.md: la línea del proyecto y las de sus entregables, sin tocar las demás."""
    m = re.search(r"^## Proyectos\s*\n(.*?)(?=^## |\Z)", t, re.M | re.S)
    if not m:
        return t, False
    bloque = m.group(1).split("\n")
    nuevo = [linea.rstrip()] + [e.rstrip() for e in entregables or []]
    i = next((k for k, l in enumerate(bloque) if re.match(r"^- `" + re.escape(slug) + r"/?`", l)), None)
    if i is None:
        ultimo = max((k for k, l in enumerate(bloque) if l.startswith("- `") or l.startswith("  - ")), default=-1)
        bloque[ultimo + 1:ultimo + 1] = nuevo
    else:
        j = i + 1
        while j < len(bloque) and bloque[j].startswith("  "):
            j += 1
        bloque[i:j] = nuevo
    return t[:m.start(1)] + "\n".join(bloque) + t[m.end(1):], True


def _espejo():
    """espejo.py del plugin (dos carpetas arriba de la de la skill); None si no está, como cuando el script se descargó suelto."""
    try:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
        import espejo
        return espejo
    except Exception:
        return None
    finally:
        sys.path.pop(0)


def existe_en_la_carpeta(pd, r):
    """Sobre una copia de espejo.py, si la ruta r del proyecto existe en la computadora (True/False), o None si no se sabe;
    fuera de una copia, None (manda el disco)."""
    raiz = pd.parent.parent
    es = _espejo()
    if es is None or not es.es_copia(raiz):
        return None
    return es.existe(raiz, f"{pd.parent.name}/{pd.name}/{r}")


def preparar_nota(raiz, activo):
    """Sobre una copia (P70), qué le falta a la nota de los pasos archivados para que el cierre la escriba y se devuelva:
    «nuevo» si la carpeta no la tiene y no se declaró (espejo.py nuevo), «registrar» si la carpeta la tiene y no se trajo y
    registró, «listado» si ningún listado dice si está. None si está lista o si no es una copia (manda el disco)."""
    es = _espejo()
    if es is None or not es.es_copia(raiz):
        return None
    rel = f"{activo}/{NOTA_PASOS}"
    try:
        e = es.estado(raiz)
        if rel in (e.get("registrados") or {}) or rel in (e.get("nuevos") or []):
            return None
        v = es.existe(raiz, rel)
    except Exception:
        return "listado"
    return "nuevo" if v is False else "registrar" if v is True else "listado"


def texto_preparar(prep, activo, n):
    """La línea de «respuesta» que dice qué le falta a la nota sobre una copia, antes de la llamada que escribe (P70)."""
    rel = f"{activo}/{NOTA_PASOS}"
    que = {"nuevo": f"la carpeta no la tiene: decláralo con `espejo.py nuevo \"<la copia>\" {rel}`",
           "registrar": f"la carpeta ya la tiene: tráela con device_stage_files y regístrala con `espejo.py registrar \"<la copia>\" {rel} <mtimeMs> <bytes>`",
           "listado": f"ningún listado dice si la carpeta la tiene: toma el device_list_dir recursivo de la carpeta del proyecto, apúntalo con `espejo.py listado`, y según diga, `espejo.py nuevo` o device_stage_files y `espejo.py registrar` de {rel}"}[prep]
    return (f"«Siguientes pasos» pasa de diez y el cierre moverá {n} paso{'s' if n != 1 else ''} a {NOTA_PASOS}: antes de la llamada que escribe, "
            f"{que}. Si no se hace, el cierre se escribe igual y los pasos se quedan en proyecto.md.")


def archivar_pasos(c, pd, activo, movidos, preparar, fecha, s):
    """Escribe los pasos de más en la nota del taller y devuelve (los que quedaron en ella, deshacer); ([], None) si no se
    pudo, y entonces los pasos se quedan en proyecto.md y «pasos_sin_archivar» lo dice (P70, escenario 5). Sobre una
    copia, solo si la nota está registrada o declarada nueva: si no, no se devolvería (espejo.py). deshacer() devuelve la
    nota a como estaba (la borra si la creó esta llamada) cuando proyecto.md no se llega a escribir: los pasos no quedan
    en los dos sitios (arreglos de la revisión de F12). Devuelve True si la nota quedó como estaba."""
    p = pd / NOTA_PASOS
    rel = c.rel(p)
    def no_se_pudo(motivo):
        s.pop("pasos_archivados", None)
        s["pasos_sin_archivar"] = {"nota": NOTA_PASOS, "quedan": None, "motivo": motivo}
        if not any(f.get("ruta") == rel for f in s["fallidos"]):
            s["fallidos"].append({"ruta": rel, "motivo": motivo})
        return [], None
    def firma_escrita():
        """La huella entera de la nota como la dejó esta llamada (fecha, tamaño y contenido); None si ya no es la suya."""
        try:
            firma = leer(p)[1]
        except OSError:
            return None
        return firma if firma[0] == c.propios.get(rel) else None
    def deshacer_con(previo, firma):
        """previo: None si la nota la creó esta llamada, o sus bytes de antes, tal cual (con su BOM y sus finales de línea)."""
        def deshacer():
            if firma is None:
                return False
            try:
                with Cerrojo(p):
                    if not igual(p, firma):
                        return False   # alguien la cambió después (fecha, tamaño o contenido): no se pisa
                    if previo is None:
                        os.unlink(p)
                    else:
                        c.propios[rel] = escribir_crudo(p, previo)
            except OSError:
                return False
            if previo is None:
                c.propios.pop(rel, None)
            if rel in c.salida["escritos"]:
                c.salida["escritos"].remove(rel)
            return True
        return deshacer
    if preparar:
        return no_se_pudo({"nuevo": "en la copia no se declaró nueva (espejo.py nuevo)",
                           "registrar": "la carpeta ya la tiene y no se trajo ni se registró en la copia",
                           "listado": "ningún listado dice si la carpeta la tiene"}[preparar])
    escritos_antes = len(c.salida["fallidos"])
    try:
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            with Cerrojo(p):
                fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL)   # nunca encima de una nota que apareció entre medias
                with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                    f.write(nota_con_pasos("", fecha, movidos, activo))
            c.propios[rel] = os.stat(p).st_mtime_ns
            c.salida["escritos"].append(rel)
            return list(movidos), deshacer_con(None, firma_escrita())
    except FileExistsError:
        pass
    except OSError as ex:
        return no_se_pudo(f"{type(ex).__name__}: {ex}")
    previo = {}
    def f_nota(t, sm):
        # los bytes de antes, para devolverla tal cual; si no son los que cambiar() leyó, su comprobación falla y repite
        try:
            b = p.read_bytes()
        except OSError:
            b = None
        previo["b"] = b if b is not None and b.decode("utf-8-sig", errors="replace").replace("\r\n", "\n") == t else None
        nuevo = nota_con_pasos(t, fecha, movidos, activo)
        previo["igual"] = nuevo == t
        return nuevo, nuevo != t
    if c.cambiar(p, f_nota):
        return list(movidos), deshacer_con(previo.get("b"), firma_escrita() if previo.get("b") is not None else None)
    if previo.get("igual"):   # la nota ya tenía todos: no se escribe, y los pasos salen de proyecto.md igual
        return list(movidos), (lambda: True)
    del c.salida["fallidos"][escritos_antes:]
    return no_se_pudo("no se pudo escribir")


def siguen_en_proyecto(p, movidos):
    """Si proyecto.md tiene todavía todos esos pasos: solo entonces quitarlos de la nota no pierde ninguno."""
    try:
        b = bloques_de_pasos(leer(p)[0])
    except OSError:
        return False
    pend = list(b[3]) if b else []
    for x in movidos:
        if x not in pend:
            return False
        pend.remove(x)
    return True


def apuntar_en_la_copia(raiz, rel, n):
    """Sobre una copia de espejo.py, apunta en su estado los bytes que los pasos movidos a la nota quitan de proyecto.md:
    «devolver» los descuenta de su comprobación de encoger, como cambiar() aquí, y no retiene proyecto.md mientras
    devuelve la nota (segunda ronda de los arreglos de la revisión de F12). Si no se puede apuntar, «devolver» retiene los
    dos, que no deja los pasos en dos sitios."""
    es = _espejo()
    if n <= 0 or es is None or not es.es_copia(raiz):
        return
    try:
        e = es.estado(raiz)
        reg = (e.get("registrados") or {}).get(rel)
        if reg is not None:
            reg["a_la_nota"] = int(reg.get("a_la_nota") or 0) + n
            es.guarda(raiz, e)
    except Exception:
        pass


def rutas_documento(lista, pd, que, malos, publicar=False, otros_de=None):
    """Normaliza las rutas de «escribio» o «publico»: relativas al proyecto, dentro de entregables/ o taller/, existentes.
    Lo publicado, en entregables/ y con `estado: vigente`, mirado sobre el texto que dejarán los reemplazos de «otros» de
    esta misma llamada (publicar y cerrar en una sola llamada). Lo que no cumple va a «malos» y no se escribe nada."""
    if lista is None:
        return []
    if not isinstance(lista, list):
        malos.append(f"«{que}» va como lista de rutas"); return []
    fuera = []
    for r in lista:
        r = str(r or "").replace("\\", "/").strip().strip("/")
        partes = r.split("/")
        if not r or ".." in partes or partes[0] not in ("entregables", "taller") or len(partes) < 2:
            malos.append(f"«{que}» lleva «{r or '(vacío)'}»: va la ruta dentro del proyecto, en entregables/ o taller/"); continue
        if publicar and partes[0] != "entregables":
            malos.append(f"«{que}» lleva «{r}»: solo se publica lo de entregables/"); continue
        p = pd / r
        # sobre una copia (2.0.0, P55) lo dice la computadora: lo registrado, lo nuevo, lo devuelto y el listado de la
        # carpeta, nunca lo que se copió; sin nada que lo cubra, la copia (la sesión lo escribió ahí)
        v = existe_en_la_carpeta(pd, r)
        if v is False or (v is None and not p.is_file()):
            malos.append(f"«{que}» lleva «{r}», que no existe en el proyecto" + (" (según el listado de la carpeta en la computadora)" if v is False else "")); continue
        if publicar and not p.is_file():
            malos.append(f"«{que}» lleva «{r}», que existe en la carpeta pero no en la copia: tráelo con device_stage_files y repite"); continue
        if publicar and r.endswith(".md"):
            try:
                texto_ = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
                texto_ = con_reemplazos(texto_, (otros_de or {}).get(r), [], r)
                estado = clave_cabecera(texto_, "estado")
            except (OSError, UnicodeDecodeError):
                estado = None
            if estado != "vigente":
                malos.append(f"«{que}» lleva «{r}», que no está vigente: se publica antes de cerrar («pásalo a vigente», skill conventions)"); continue
        if r not in fuera:
            fuera.append(r)
    return fuera


def con_autoria(entrada, escribio, publico):
    """Pone «Escribió:» y «Publicó:» en la entrada, justo antes de «Sesión de:» (al final si no la tiene)."""
    extra = ([f"Escribió: {', '.join(escribio)}"] if escribio else []) + ([f"Publicó: {', '.join(publico)}"] if publico else [])
    if not extra:
        return entrada
    lineas = entrada.strip("\n").split("\n")
    i = next((k for k, l in enumerate(lineas) if re.match(r"^Sesi[oó]n de\s*:", l)), len(lineas))
    lineas[i:i] = extra
    return "\n".join(lineas)


def sin_nombrar(pd, abierto, nombrados):
    """Documentos de entregables/ y taller/ cambiados desde que se abrió la sesión y que no van en las listas."""
    out = []
    for sub in ("entregables", "taller"):
        base = pd / sub
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(pd).as_posix()
            if not p.is_file() or any(x.startswith(".") for x in rel.split("/")) or rel in nombrados:
                continue
            try:
                if p.stat().st_mtime > abierto:
                    out.append(rel)
            except OSError:
                pass
    return out


MARGEN_DEVUELTO = 120   # segundos: el reloj de la computadora y el del contenedor pueden no coincidir del todo


def del_listado(ruta):
    """[(ruta dentro del proyecto, segundos, bytes)] de los archivos del device_list_dir recursivo de la carpeta del
    proyecto, o None si no sirve: no se lee, viene truncado o no es el de la carpeta del proyecto (sin proyecto.md ni
    sesiones.md en su primer nivel), con la misma regla que abrir.py."""
    try:
        d = json.loads(pathlib.Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(d, dict) and (d.get("truncated") or d.get("skeleton")):
        return None
    ents = [e for e in ((d.get("entries") if isinstance(d, dict) else d) or []) if isinstance(e, dict)]
    nombre = lambda e: str(e.get("name") or "").replace("\\", "/").strip("/")
    if not any(nombre(e) in ("proyecto.md", "sesiones.md") for e in ents):
        return None
    out = []
    for e in ents:
        n, ms = nombre(e), e.get("mtimeMs")
        if not n or e.get("type") == "dir" or not isinstance(ms, (int, float)) or any(x.startswith(".") for x in n.split("/")):
            continue
        out.append((n, ms / 1000, e.get("size") if isinstance(e.get("size"), int) else None))
    return out


def devueltos_en(raiz):
    """{ruta desde la raíz: {cuando, bytes}} de lo que esta sesión devolvió a la carpeta (espejo.py hecho); {} fuera de una copia."""
    es = _espejo()
    if es is None or not es.es_copia(raiz):
        return {}
    try:
        return dict(es.estado(raiz).get("devueltos_en") or {})
    except Exception:
        return {}


def cambios_del_listado(raiz, activo, listado, abierto, tz):
    """(ajenos, propios) desde el listado: lo cambiado en la computadora después de --abierto. Es de esta sesión si lo
    devolvió ella y el listado le da el tamaño que devolvió y una hora que no pasa en más de MARGEN_DEVUELTO a la de la
    devolución; lo demás es de otra persona, con su hora."""
    devueltos, ajenos, propios = devueltos_en(raiz), [], set()
    for n, seg, tam in listado:
        if seg <= abierto:
            continue
        rel = f"{activo}/{n}"
        d = devueltos.get(rel)
        if isinstance(d, dict) and (tam is None or tam == d.get("bytes")) and seg <= (d.get("cuando") or 0) + MARGEN_DEVUELTO:
            propios.add(n)
        else:
            ajenos.append({"ruta": rel, "hora": datetime.datetime.fromtimestamp(seg, tz).isoformat(timespec="minutes")})
    return sorted(ajenos, key=lambda a: a["ruta"]), propios


def sin_nombrar_del_listado(propios, nombrados):
    """Lo de entregables/ y taller/ que esta sesión devolvió y la entrada no nombra."""
    return sorted(r for r in propios if r.split("/")[0] in ("entregables", "taller") and r not in nombrados)


# ---------- lo que --comprobar enseña además (1.26.3): decisiones parecidas y notas del taller sin atar ----------
# Solo lee: la sesión lo juzga (las parecidas) o lo enseña (las notas) y la persona decide. Nada de esto cambia lo que se escribe.
VACIAS = set("""
para como pero cada sino desde hasta entre sobre tras solo toda todo todas todos este esta estos estas otro otra otros
otras mismo misma cuando donde porque sigue siguen queda quedan puede pueden debe deben hace hacen tiene tienen sera
estan antes despues ahora nunca siempre tambien menos mucho cual cuales quien nada algo segun aunque mientras dentro
fuera bajo luego cuyo cuya sean esta eso esos esas aqui alli ellos ellas nuestro nuestra unos unas desde
with from that this these those into only when where which what have does each every stays goes before after until
than then there their them they will would also more less over under about once still both like same just must""".split())


def palabras(texto):
    """Las palabras con significado de un título: en minúsculas, sin acentos, de cuatro letras o más, sin las vacías, sin
    la «s» final y en sus seis primeras letras, para que «decisión» y «decisiones» o «change» y «changes» se encuentren.
    Basta para proponer candidatas: quien decide es la persona."""
    import unicodedata
    t = "".join(c for c in unicodedata.normalize("NFKD", (texto or "").lower()) if not unicodedata.combining(c))
    out = set()
    for w in re.findall(r"[a-z0-9]+", t):
        if len(w) < 4 or w.isdigit() or w in VACIAS:
            continue
        if w.endswith("s") and len(w) > 4:
            w = w[:-1]
        out.add(w[:6])   # «decisión» y «decisiones», «change» y «changes»: la raíz basta para encontrar candidatas
    return out


def texto_de(p):
    try:
        return p.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def entradas_con_id(texto):
    """Las entradas de un registro con su identificador, como abrir.py: la fecha y -2, -3… contando desde la más antigua
    del mismo día; sin fecha válida, sin identificador."""
    es = []
    for parte in re.split(r"^(?=## )", texto or "", flags=re.M):
        if not parte.startswith("## "):
            continue
        cab = parte.split("\n", 1)[0][3:].strip()
        f = re.search(r"\b(20\d\d-\d\d-\d\d)\b", cab)
        fecha = ""
        if f:
            try:
                datetime.date.fromisoformat(f.group(1)); fecha = f.group(1)
            except ValueError:
                pass
        es.append({"fecha": fecha, "titulo": re.sub(r"^20\d\d-\d\d-\d\d\s*·\s*", "", cab), "texto": parte.strip()})
    cuenta = {}
    for e in reversed(es):
        if not e["fecha"]:
            e["id"] = ""
            continue
        n = cuenta[e["fecha"]] = cuenta.get(e["fecha"], 0) + 1
        e["id"] = e["fecha"] + ("" if n == 1 else f"-{n}")
    return es


def cabeza(entrada):
    """«## AAAA-MM-DD · Título» de una entrada, con los espacios juntos: lo que dice si dos entradas son la misma decisión."""
    return re.sub(r"\s+", " ", (entrada or "").strip().split("\n", 1)[0]).strip()


def titulo_de(entrada):
    """El título de una decisión sin su fecha, en minúsculas y con los espacios juntos."""
    return re.sub(r"\s+", " ", re.sub(r"^##\s*20\d\d-\d\d-\d\d\s*·\s*", "", cabeza(entrada))).strip().lower()


def ya_registradas(entradas, nuevas, activo, propias):
    """(pendientes, ya_estaban, distintas) de las decisiones nuevas frente a las entradas del registro con sus archivados
    (1.26.4). Desde que una decisión se escribe en cuanto se confirma, el cierre puede volver a mandarla (tras una
    compactación, o porque la conversación no recuerda que ya salió):
    - una con la misma cabecera «## fecha · título» y el mismo texto que una del registro va en «ya_estaban»;
    - con la misma cabecera y otro texto, en «distintas»: no se escribe (el registro no se edita) y el cierre lo pregunta;
    - con el mismo título que una que escribió esta misma sesión (en «propias», con su proyecto), aunque lleve otra fecha
      (una sesión abierta varios días que la refecha), en «ya_estaban» con «misma_sesion».
    Se compara con todas las entradas de esa cabecera, no solo la primera."""
    por_cabeza, por_titulo = {}, {}
    for e in entradas:
        por_cabeza.setdefault(cabeza(e["texto"]), []).append(e)
        if e["id"] and f"{activo}#{e['id']}" in propias:
            por_titulo.setdefault(titulo_de(e["texto"]), e)
    norm = lambda x: re.sub(r"\s+", " ", x or "").strip()
    pend, ya, dist = [], [], []
    for d in nuevas or []:
        if not isinstance(d, str):
            pend.append(d); continue
        mismas = por_cabeza.get(cabeza(d)) or []
        igual_ = next((e for e in mismas if norm(e["texto"]) == norm(d)), None)
        if igual_:
            ya.append({"id": f"{activo}#{igual_['id']}", "titulo": igual_["titulo"],
                       **({"esta_sesion": True} if f"{activo}#{igual_['id']}" in propias else {})})
        elif mismas:
            dist.append({"id": f"{activo}#{mismas[0]['id']}", "titulo": mismas[0]["titulo"]})
        elif titulo_de(d) in por_titulo:
            e = por_titulo[titulo_de(d)]
            ya.append({"id": f"{activo}#{e['id']}", "titulo": e["titulo"], "esta_sesion": True, "misma_sesion": True})
        else:
            pend.append(d)
    return pend, ya, dist


def de_hoy(activo, entradas, fechas, propias):
    """Las decisiones del registro (con sus archivados) de hoy y de ayer en la zona de la organización, y las que escribió
    esta misma sesión sea cual sea su fecha (una sesión abierta varios días), con su identificador; «esta_sesion» en las de
    esta sesión (el estado de /tmp, por raíz y hora de apertura, con el proyecto en el identificador). Es lo que el cierre
    sabe de lo ya escrito sin depender de lo que la conversación recuerda (1.26.4)."""
    out = []
    for e in entradas:
        if not e["id"]:
            continue
        ide = f"{activo}#{e['id']}"
        if e["fecha"] in fechas or ide in propias:
            out.append({"id": ide, "titulo": e["titulo"], **({"esta_sesion": True} if ide in propias else {})})
    return out


def referencias(linea):
    """(proyecto o None, identificador) de lo que nombra una línea «Reemplaza:» en su primer tramo: «area/proyecto#AAAA-MM-DD»,
    «#AAAA-MM-DD» o, en registros viejos, «AAAA-MM-DD»; sin proyecto es este mismo."""
    primero = (linea or "").split(" · ")[0]
    return [(m.group(1), m.group(2)) for m in re.finditer(r"(?:([a-z0-9][\w.-]*/[a-z0-9][\w.-]*)#|#)?(20\d\d-\d\d-\d\d(?:-\d+)?)", primero)]


def parecidas(activo, texto, nuevas):
    """Para cada decisión nueva, hasta cinco del proyecto (el registro con sus archivados de este año y del anterior) cuyo
    título comparte con el suyo dos palabras con significado o más, de la que más comparte a la que menos, pesando más las
    palabras raras en el registro. No cuentan las palabras de demasiados títulos (de más de uno de cada cinco con veinte
    decisiones o más; de más de la mitad con cuatro a diecinueve), ni salen las que ya reemplazó otra decisión o las que su
    propio «Reemplaza:» nombra. Para preguntar si la nueva reemplaza a alguna."""
    import math
    es = [e for e in entradas_con_id(texto) if e["id"]]
    ya = set()   # identificadores de este proyecto que alguna decisión ya reemplazó
    for e in es:
        for linea in re.findall(r"^Reemplaza\s*:\s*(.+)$", e["texto"], re.M | re.I):
            ya |= {i for p, i in referencias(linea) if p in (None, activo)}
    pal = {e["id"]: palabras(e["titulo"]) for e in es}
    df = {}
    for ws in pal.values():
        for w in ws:
            df[w] = df.get(w, 0) + 1
    n = len(es)
    def distingue(w):
        return n < 4 or (df[w] * 2 <= n if n < 20 else df[w] * 5 <= n)
    out = []
    for d in nuevas or []:
        if not isinstance(d, str):
            continue
        titulo_d = re.sub(r"^## 20\d\d-\d\d-\d\d\s*·\s*", "", d.strip().split("\n", 1)[0]).strip()
        mias = palabras(titulo_d)
        nombra = {i for linea in re.findall(r"^Reemplaza\s*:\s*(.+)$", d, re.M | re.I) for p, i in referencias(linea) if p in (None, activo)}
        cands = []
        for e in es:
            if e["texto"] == d.strip() or e["id"] in ya or e["id"] in nombra:
                continue
            comunes = {w for w in mias & pal[e["id"]] if distingue(w)}
            if len(comunes) >= 2:
                cands.append((sum(math.log(1 + n / df[w]) for w in comunes), e["fecha"], e))
        cands.sort(key=lambda x: (x[0], x[1]), reverse=True)
        if cands:
            out.append({"decision": titulo_d, "parecidas": [{"id": f"{activo}#{e['id']}", "titulo": e["titulo"]} for _, _, e in cands[:5]]})
    return out


def nombres_en(carpeta):
    """Los nombres de los archivos de una carpeta, para las funciones de rotación del paquete, que no leen el disco."""
    try:
        return [x.name for x in carpeta.iterdir()]
    except OSError:
        return []


# ---------- un archivo ----------
class Cierre:
    def __init__(self, raiz, tz, abierto, sin_fechas, forzar):
        self.raiz, self.tz, self.abierto, self.sin_fechas, self.forzar = raiz, tz, abierto, sin_fechas, forzar
        self.hoy = datetime.datetime.now(tz).date().isoformat()
        self.salida = {"escritos": [], "sin_match": [], "rechazados": [], "fallidos": [], "ajenos": [], "reintentos": 0}
        self.vistos = set()
        # lo que este mismo cierre (u otra llamada suya en esta sesión) escribió, para no darlo por ajeno: el estado va
        # por raíz y por sesión (la hora de apertura), así otra sesión en la misma computadora no lo hereda
        h = hashlib.sha1(f"{raiz.resolve()}|{abierto}".encode()).hexdigest()[:16]
        self.estado = pathlib.Path(tempfile.gettempdir()) / f"memoria-cerrar-{h}.json"
        try:
            self.propios = json.loads(self.estado.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.propios = {}

    def rel(self, p):
        return p.relative_to(self.raiz).as_posix()

    def hora(self, ns):
        return datetime.datetime.fromtimestamp(ns / 1e9, self.tz).isoformat(timespec="minutes")

    def ajeno(self, rel, firma, durante=False):
        if self.sin_fechas or any(a["ruta"] == rel for a in self.salida["ajenos"]):
            return
        propio = self.propios.get(rel) == firma[0]
        if durante or (self.abierto and firma[0] / 1e9 > self.abierto and not propio):
            self.salida["ajenos"].append({"ruta": rel, "hora": self.hora(firma[0]), **({"durante": True} if durante else {})})

    def cambiar(self, p, f, descuento=None):
        """Lee, cambia con f y escribe solo si el archivo sigue igual que al leerlo; si no, repite sobre lo nuevo.
        descuento: un dict en el que f deja en «n» los caracteres que salen a propósito a otro archivo (los pasos que la
        misma llamada mueve a la nota del taller): no cuentan para la comprobación de encoger a menos de la mitad."""
        rel = self.rel(p)
        try:
            with Cerrojo(p):
                for intento in range(INTENTOS):
                    t, firma, crlf = leer(p)
                    if rel not in self.vistos:
                        self.ajeno(rel, firma)
                    elif intento:
                        self.ajeno(rel, firma, durante=True)
                    self.vistos.add(rel)
                    sin_match = []
                    nuevo, hubo = f(t, sin_match)
                    if not hubo or nuevo == t:
                        self.salida["sin_match"] += sin_match
                        return False
                    # un cambio que se queda dentro de la cabecera (añadir o corregir `aportacion`, por ejemplo) no mueve
                    # `actualizado`: la fecha dice cuándo cambió lo que el documento sostiene, no su cabecera (escribir.md, sección 5)
                    if not solo_cabecera(t, nuevo):
                        nuevo = cabecera_hoy(nuevo, self.hoy)
                    if len(nuevo) < (len(t) - (descuento or {}).get("n", 0)) / 2 and rel not in self.forzar:
                        self.salida["rechazados"].append({"ruta": rel, "motivo": f"encogería de {len(t)} a {len(nuevo)} caracteres; si es a propósito, --forzar {rel}"})
                        return False
                    if igual(p, firma):
                        ns = escribir(p, nuevo, crlf)
                        self.propios[rel] = ns
                        self.salida["sin_match"] += sin_match
                        self.salida["reintentos"] += intento
                        self.salida["escritos"].append(rel)
                        return True
                    time.sleep(0.05 * (intento + 1))
            self.salida["fallidos"].append({"ruta": rel, "motivo": "el archivo cambió cinco veces seguidas mientras se escribía"})
        except (OSError, UnicodeDecodeError) as ex:
            self.salida["fallidos"].append({"ruta": rel, "motivo": f"{type(ex).__name__}: {ex}"})
        return False

    def rotar(self, p, nombre, por_anio=True):
        """Archiva el registro antes de escribir en él si toca (escribir.md, sección 8): lo que se archiva y cómo queda el
        vivo lo dice context_core.write.plan_rotation (1.26, el mismo que el servidor); aquí, bajo el mismo cerrojo que las
        escrituras, se crea el archivado sin pisar ninguno y se encoge el vivo solo si no cambió. Si ya hay un archivado
        idéntico (una rotación que no llegó a encoger el vivo), no se duplica. Si el vivo cambia entre medias o no se puede
        escribir, el archivado recién creado se borra y no queda nada a medias."""
        rel = self.rel(p)
        try:
            # una mirada rápida, sin cerrojo: por el tamaño, y si es pequeño, su texto (que entonces cabe en 100 KB)
            if os.stat(p).st_size <= LIMITE_BYTES:
                with open(p, "rb") as f_:
                    if not rotation_reason(f_.read().decode("utf-8-sig", errors="replace"), self.hoy, por_anio):
                        return
            with Cerrojo(p):
                t, firma, crlf = leer(p)
                leer_archivado = lambda n: (p.parent / n).read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
                plan = plan_rotation(t, nombre, self.hoy, nombres_en(p.parent), leer_archivado, por_anio)
                if not plan:
                    return
                if rel not in self.vistos:
                    self.ajeno(rel, firma); self.vistos.add(rel)
                creado = None
                if plan.archive_text is not None:
                    creado = p.parent / plan.archive
                    fd = os.open(creado, os.O_WRONLY | os.O_CREAT | os.O_EXCL)   # nunca encima de un archivado que ya existe
                    with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
                        f.write(plan.archive_text.replace("\n", "\r\n") if crlf else plan.archive_text)
                try:
                    if not igual(p, firma):
                        raise OSError("el registro cambió mientras se archivaba; se archiva en el próximo cierre")
                    self.propios[rel] = escribir(p, plan.live, crlf)
                except OSError:
                    if creado:
                        creado.unlink(missing_ok=True)
                    raise
                if creado:
                    self.propios[self.rel(creado)] = os.stat(creado).st_mtime_ns
                    self.salida["escritos"].append(self.rel(creado))
                self.salida["escritos"].append(rel)
                self.salida.setdefault("rotados", []).append({"de": rel, "a": self.rel(p.parent / plan.archive), "motivo": MOTIVOS_ROTACION[plan.reason],
                                                             "entradas": plan.entries, **({"ya_estaba": True} if plan.archive_text is None else {})})
        except (OSError, UnicodeDecodeError) as ex:
            self.salida["fallidos"].append({"ruta": rel, "motivo": f"al archivar: {ex}"})

    def guardar_estado(self):
        """Funde con lo que otra llamada de la misma sesión guardó mientras tanto, bajo el cerrojo del propio estado: dos
        llamadas a la vez no se borran lo suyo (revisión de la 1.26.4)."""
        try:
            with Cerrojo(self.estado):
                try:
                    actual = json.loads(self.estado.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    actual = {}
                dec = sorted(set(actual.get("#decisiones") or []) | set(self.propios.get("#decisiones") or []))
                actual.update(self.propios)
                if dec:
                    actual["#decisiones"] = dec
                self.estado.write_text(json.dumps(actual), encoding="utf-8")
        except OSError:
            pass


def limpiar_temporales(pd, pa):
    for d in (pd, pa):
        try:
            for x in d.iterdir():
                if x.name.endswith(".cerrar-tmp") and time.time() - x.stat().st_mtime > 60:
                    x.unlink()
        except OSError:
            pass


# ---------- main ----------
def main(argv):
    if len(argv) < 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    raiz, activo = pathlib.Path(argv[1]), argv[2].strip("/")
    opciones, args = {"--cuenta": None, "--abierto": None, "--listado": None}, argv[4:]
    sin_fechas, forzar, fuera = "--sin-fechas" in args, set(), set()
    cualquier_fecha = "--cualquier-fecha" in args
    sin_rotar = "--sin-rotar" in args
    comprobar = "--comprobar" in args
    i = 0
    while i < len(args):
        a = args[i]
        if a in opciones and i + 1 < len(args):
            opciones[a] = args[i + 1]; i += 2
        elif a == "--forzar" and i + 1 < len(args):
            forzar.add(args[i + 1].strip("/")); i += 2
        elif a == "--fuera-del-area" and i + 1 < len(args):
            fuera.add(args[i + 1].strip("/")); i += 2
        elif a in ("--sin-fechas", "--cualquier-fecha", "--sin-rotar", "--comprobar"):
            i += 1
        else:
            print(f"No entiendo «{a}».", file=sys.stderr); return 2
    if "/" not in activo or not (raiz / "guia.md").is_file() or not (raiz / activo).is_dir():
        print("Uso: cerrar.py <raiz> <area>/<proyecto> <cambios.json>", file=sys.stderr); return 2
    try:
        cambios = json.loads(pathlib.Path(argv[3]).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        print(f"No se pudo leer cambios.json: {ex}", file=sys.stderr); return 2
    tz = zona_horaria(raiz)
    abierto = None
    if opciones["--abierto"]:
        v = opciones["--abierto"].strip().replace("Z", "+00:00")
        try:
            dt = datetime.datetime.fromisoformat(v)
        except ValueError:
            print("--abierto va con la hora de la línea «ahora» de REGISTROS de abrir.py (ISO 8601)", file=sys.stderr); return 2
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=tz)
        abierto = dt.timestamp()
    area, slug = activo.split("/", 1)
    pd, pa = raiz / activo, raiz / area / "area.md"
    c = Cierre(raiz, tz, abierto, sin_fechas, forzar)
    s = c.salida
    # sobre una copia, lo que cambió en la carpeta lo dice su listado (P66); sin él, o si no sirve, nada se adivina
    listado = del_listado(opciones["--listado"]) if opciones["--listado"] and sin_fechas else None
    ajenos_l, propios_l = cambios_del_listado(raiz, activo, listado, abierto, tz) if listado is not None and abierto else ([], set())

    # --- todo se comprueba antes de escribir nada ---
    # la versión mínima del plugin de la raíz (1.26): con un plugin anterior no se escribe nada, ni con --comprobar se da por bueno
    try:
        _guia = (raiz / "guia.md").read_text(encoding="utf-8-sig")
    except OSError as ex:
        print(json.dumps({"error": f"guia.md no se deja leer ({ex.strerror or ex}): no se escribe nada", **s}, ensure_ascii=False)); return 1
    _puede, _minima, _motivo = puerta_de_escritura(ESTE_PLUGIN, _guia)
    if not _puede:
        print(json.dumps({"error": _motivo, "solo_lectura": True, "version_minima": _minima, "plugin": ESTE_PLUGIN, **s}, ensure_ascii=False)); return 6
    _claves = {"sesion", "decisiones", "escribio", "publico", "proyecto", "area", "estatus_area", "otros", "mantenimiento"}
    if not isinstance(cambios, dict):
        print(json.dumps({"error": "cambios.json es un objeto con sus claves; no se escribió nada", **s}, ensure_ascii=False)); return 1
    if set(cambios) - _claves:
        print(json.dumps({"error": "cambios.json lleva claves que no conozco: " + ", ".join(f"«{k}»" for k in sorted(set(cambios) - _claves))
                          + " (van " + ", ".join(sorted(_claves)) + "). No se escribió nada", **s}, ensure_ascii=False)); return 1
    _fuera = fuera_del_proyecto(raiz, activo, _guia, (opciones["--cuenta"] or "").strip().lower()) \
        if "mantenimiento" not in cambios else None
    if _fuera:
        print(json.dumps({"error": _fuera, "fuera_del_proyecto": True, **s}, ensure_ascii=False)); return 1
    if "mantenimiento" in cambios:
        return rastro(raiz, activo, cambios, c, tz, _guia, _minima, (opciones["--cuenta"] or "").strip().lower(), comprobar, sin_fechas)
    malos = []
    ses = cambios.get("sesion")
    if ses and not es_sesion(ses.strip().split("\n", 1)[0]):
        malos.append("«sesion» lleva en su cabecera una etiqueta de las entradas que no son sesiones («(tarea)», «(tablero)», «(migracion)», «(mantenimiento)»): "
                     "la del mantenimiento la escribe este script con «mantenimiento»; una sesión va sin etiqueta")
    if ses and not re.match(r"^## \d{4}-\d{2}-\d{2}", ses.strip()):
        malos.append("«sesion» tiene que empezar por «## AAAA-MM-DD»")
    for d in cambios.get("decisiones") or []:
        if not isinstance(d, str) or not re.match(r"^## \d{4}-\d{2}-\d{2} · \S", d.strip()):
            malos.append("cada decisión tiene que empezar por «## AAAA-MM-DD · Título»")
        elif re.search(r"^## ", d.strip().split("\n", 1)[1] if "\n" in d.strip() else "", re.M):
            malos.append("una decisión no lleva otra línea «## » en su cuerpo: el registro la partiría en dos entradas")
    _cabezas = [cabeza(d) for d in cambios.get("decisiones") or [] if isinstance(d, str)]
    if len(_cabezas) != len(set(_cabezas)):
        malos.append("dos decisiones del lote llevan la misma cabecera «## fecha · título»: si son dos decisiones, cada una con su título")
    # las que ya están en el registro salen antes de mirar fechas (1.26.4): una decisión de esta sesión registrada hace días
    # no tumba el cierre por su fecha. El registro con sus archivados se lee una vez, solo si hace falta: hay decisiones o
    # es --comprobar
    _hoy = datetime.datetime.now(tz).date()
    estado_sesion = abierto is not None   # sin hora de apertura no se sabe qué es de esta sesión: no se marca nada como suyo
    propias = {x for x in (c.propios.get("#decisiones") or []) if "#" in x} if estado_sesion else set()
    _arch = []
    dec_, dec_entradas = "", []
    decisiones, ya_estaban, distintas = [], [], []
    if not malos and (cambios.get("decisiones") or comprobar):
        _arch = [texto_de(pd / n) or None for n in archivados_de(pd, "decisiones", _hoy.year)]
        dec_ = with_archives(texto_de(pd / "decisiones.md"), _arch)[0]
        dec_entradas = entradas_con_id(dec_)
        decisiones, ya_estaban, distintas = ya_registradas(dec_entradas, cambios.get("decisiones") or [], activo, propias)
    # la fecha de cada entrada es la del día en la zona de la organización: hoy, o ayer si la sesión cruzó la medianoche
    if not malos and not cualquier_fecha:
        hoy = datetime.datetime.now(tz).date()
        validas = {hoy.isoformat(), (hoy - datetime.timedelta(days=1)).isoformat()}
        for que, e in [("«sesion»", ses)] + [("una decisión", d) for d in decisiones]:
            if not e:
                continue
            f = e.strip()[3:13]
            if f not in validas:
                malos.append(f"{que} lleva la fecha {f} y hoy es {hoy.isoformat()} en {getattr(tz, 'key', tz)} (la línea HOY de abrir.py): "
                             "las fechas de la carpeta van en la zona de la organización, no en la del reloj de la consola o del contenedor; "
                             "si la fecha es a propósito, --cualquier-fecha")
    # lo nuevo se escribe con los nombres de la 1.22; los registros viejos no se tocan
    if ses and re.search(r"^(Trabajamos en|Pendiente)\s*:", ses, re.M):
        malos.append("«sesion» va con «Tema:» y sin «Pendiente:» (lo que sigue va en «Siguiente» del Estatus)")
    for d in cambios.get("decisiones") or []:
        if re.search(r"^Descartamos\s*:", d, re.M):
            malos.append("una decisión lleva «Descartado:», no «Descartamos:»")
    for que, e in (("«estatus»", (cambios.get("proyecto") or {}).get("estatus")), ("«estatus_area»", cambios.get("estatus_area"))):
        if e and not re.match(r"^\s*20\d\d-\d\d-\d\d\s*·\s*\*\*.+?\*\*", e.strip(), re.S):
            malos.append(f"{que} empieza por «AAAA-MM-DD · **frase**», como dice escribir.md")
    # los reemplazos de «otros» sobre documentos de este proyecto, por su ruta dentro de él: publicar (estado: vigente) y
    # cerrar pueden ir en la misma llamada
    otros_de = {}
    for o in cambios.get("otros") or []:
        r_ = str((o or {}).get("ruta", "")).replace("\\", "/").strip("/")
        if r_.startswith(activo + "/"):
            otros_de.setdefault(r_[len(activo) + 1:], []).extend(o.get("reemplazos") or [])
    escribio = rutas_documento(cambios.get("escribio"), pd, "escribio", malos)
    publico = rutas_documento(cambios.get("publico"), pd, "publico", malos, publicar=True, otros_de=otros_de)
    if (escribio or publico) and not ses:
        malos.append("«escribio» y «publico» van en la entrada de la sesión: hace falta «sesion»")
    # quién escribió y quién publicó solo los pone el script: una línea tecleada no se acepta, venga o no la lista
    if ses and re.search(r"^(Escribi[oó]|Public[oó])\s*:", ses, re.M):
        malos.append("«sesion» trae «Escribió:» o «Publicó:» escritos a mano: van solo en «escribio» y «publico», y los escribe el script")
    if ses and (escribio or publico) and not re.search(r"^Sesi[oó]n de\s*:\s*[^\s·]", ses, re.M):
        malos.append("con «escribio» o «publico», la entrada lleva «Sesión de: Nombre Apellido»: sin nombre no hay a quién atribuirlos")
    otros = []
    for o in cambios.get("otros") or []:
        r = str(o.get("ruta", "")).replace("\\", "/").strip("/")
        partes = r.split("/")
        dentro = r.startswith(area + "/")
        if not r or ".." in partes or r.startswith("/") or r in ("guia.md", "metodo.md") or partes[0] == "base" or "restringido" in partes:
            malos.append(f"«otros» no puede tocar {r or '(sin ruta)'}")
        elif not dentro and r not in fuera:
            s["rechazados"].append({"ruta": r, "motivo": "fuera del área del proyecto; solo con --fuera-del-area cuando una regla del área lo pide"})
        else:
            otros.append((r, o))
    # «Siguientes pasos» lleva diez como mucho (P54), y el límite nunca bloquea: lo que pasa de diez sale a una nota del
    # taller sin preguntar (P70, #2026-12-02-4); una decisión a mitad de sesión no lo mira
    # Lo que ya pasaba de diez al abrir sale solo; un paso que esta sesión añade es una pregunta (segunda ronda,
    # decisionbits-product/method#2026-12-02-9). Los pasos «al abrir» son los de la primera llamada de la sesión
    _pr = cambios.get("proyecto") or {}
    _t_pro = texto_de(pd / "proyecto.md")
    al_abrir = huellas_de_pasos(_t_pro)
    if estado_sesion and not malos:
        _guardados = c.propios.get("#pasos_al_abrir")
        _guardados = _guardados if isinstance(_guardados, dict) else {}
        if isinstance(_guardados.get(activo), list):
            al_abrir = _guardados[activo]
        else:
            c.propios["#pasos_al_abrir"] = {**_guardados, activo: al_abrir}
            c.guardar_estado()
    pedidos = _pr.get("a_la_nota")
    if pedidos is not None and not (isinstance(pedidos, list) and all(isinstance(x, str) and x.strip() for x in pedidos)):
        malos.append("«a_la_nota» de «proyecto» va como lista con la primera línea de cada paso que sale a la nota")
        pedidos = None
    a_archivar, preparar, elegidos_nota = [], None, 0
    if not malos and (_pr.get("estatus") or _pr.get("reemplazos") or pedidos):
        _rs = [r for r in _pr.get("reemplazos") or [] if isinstance(r, dict)] if isinstance(_pr.get("reemplazos"), list) else []
        a_archivar, elegidos_nota, _sin_paso, _de_mas = reparto_de_pasos(con_reemplazos(_t_pro, _rs, [], ""), al_abrir, pedidos or [])
        for q in _sin_paso:
            s["sin_match"].append({"ruta": c.rel(pd / "proyecto.md"), "de": q[:120], "veces": 0,
                                   "motivo": "«a_la_nota»: no es la primera línea de ningún paso de «Siguientes pasos»"})
        if a_archivar:
            s["pasos_archivados"] = {"nota": NOTA_PASOS, "movidos": len(a_archivar)}
            preparar = preparar_nota(raiz, activo)
            if preparar:
                s["pasos_archivados"]["preparar"] = preparar
        if _de_mas:
            s["pasos_de_mas"] = _de_mas
    if malos:
        print(json.dumps({"error": "; ".join(malos), **s}, ensure_ascii=False)); return 1
    if ya_estaban:
        s["ya_estaban"] = ya_estaban
    if distintas:
        s["distintas"] = distintas
    if comprobar:
        # antes de enseñar la entrada: lo que se escribiría y lo que cambió desde la apertura sin nombrarse, sin escribir nada
        out = {"comprobado": True, **({"entrada": con_autoria(ses, escribio, publico)} if ses else {})}
        if decisiones:
            out["parecidas"] = parecidas(activo, dec_, decisiones)
        out.update({k: s[k] for k in ("ya_estaban", "distintas", "pasos_archivados", "pasos_de_mas", "sin_match") if s.get(k)})
        _prep = (s.get("pasos_archivados") or {}).get("preparar")
        if _prep:
            out["respuesta"] = [texto_preparar(_prep, activo, s["pasos_archivados"]["movidos"])]
        if s.get("pasos_de_mas"):
            out["respuesta"] = (out.get("respuesta") or []) + [texto_de_mas(s["pasos_de_mas"], False)]
        # lo de abajo es del cierre: una comprobación a mitad de sesión (sin «sesion») no lo trae (1.26.4)
        if ses:
            # lo ya registrado hoy o ayer, y lo de esta sesión de cualquier fecha: el cierre no lo vuelve a mandar (1.26.4)
            out["registradas_hoy"] = de_hoy(activo, dec_entradas, {_hoy.isoformat(), (_hoy - datetime.timedelta(days=1)).isoformat()}, propias)
            if abierto and not sin_fechas:
                out["sin_nombrar"] = sin_nombrar(pd, abierto, set(escribio) | set(publico))
            elif listado is not None and abierto:
                out["sin_nombrar"] = sin_nombrar_del_listado(propios_l, set(escribio) | set(publico))
        if ajenos_l:
            out["ajenos"] = ajenos_l
        print(json.dumps(out, ensure_ascii=False)); return 0
    cuenta = (opciones["--cuenta"] or "").strip().lower()
    duenos, colaboran = celda_cuenta(raiz, area) if cuenta else (set(), set())
    puede_area = not cuenta or cuenta in duenos | colaboran
    puede_estatus_area = not cuenta or cuenta in duenos
    limpiar_temporales(pd, pa)

    # 9. la rotación, antes de escribir: un registro que pasa de 1.500 líneas o de 100 KB, o de otro año, se archiva y la
    # entrada de hoy abre el nuevo (1.23: antes la hacía la sesión a mano)
    # Se miran los dos registros en todo cierre que escribe en uno de ellos: un decisiones.md grande se archiva aunque hoy no
    # haya decisión (revisión de la 1.23, hallazgo 4)
    # Por el año, solo el registro en el que se escribe: archivar por año las únicas decisiones de un proyecto quieto en un
    # cierre sin decisión las sacaría de lo que se lee al año siguiente (revisión de la 1.23, segunda vuelta)
    # Una llamada a mitad de sesión, que solo trae decisiones (1.26.4), no archiva sesiones.md: no escribe en él
    if not sin_rotar and (ses or decisiones):
        for nombre_, escribe in (("sesiones", bool(ses)), ("decisiones", bool(decisiones))):
            if nombre_ == "sesiones" and not ses:
                continue
            if (pd / f"{nombre_}.md").is_file():
                c.rotar(pd / f"{nombre_}.md", nombre_, por_anio=escribe)
    # otros archivos del área, por reemplazos exactos. Van antes de la entrada de sesiones.md (1.24.2): al publicar y cerrar
    # en una llamada, el «estado: vigente» del documento se escribe primero, y si no se pudo, la entrada no dice «Publicó:»
    # de un borrador (revisión de la 1.23.0, segunda vuelta)
    for r, o in otros:
        p = raiz / r
        if not p.is_file():
            s["fallidos"].append({"ruta": r, "motivo": "no existe"}); continue
        def f_otro(t, sm, o=o, r=r):
            n = con_reemplazos(t, o.get("reemplazos"), sm, r)
            return n, n != t
        c.cambiar(p, f_otro)
    def _vigente_ya(r):
        if not r.endswith(".md"):
            return True
        try:
            return clave_cabecera((pd / r).read_text(encoding="utf-8-sig").replace("\r\n", "\n"), "estado") == "vigente"
        except (OSError, UnicodeDecodeError):
            return False
    # si algo de «publico» no quedó vigente, no se escribe nada más (ni la entrada, ni la línea del entregable en area.md):
    # se dice, se arregla lo de «otros» y se repite la misma llamada, que escribe la entrada entera una sola vez (1.24.2)
    _quedo_borrador = [x for x in publico if not _vigente_ya(x)]
    if _quedo_borrador:
        s["no_publicado"] = _quedo_borrador
        print(json.dumps({"error": "no quedó vigente lo que se publica: " + ", ".join(_quedo_borrador) + ". No se escribió la entrada ni lo demás; "
                          "arregla el reemplazo de «otros» (mira «sin_match» y «rechazados») y repite la llamada sin los reemplazos de «otros» "
                          "que ya se escribieron (los archivos de «escritos»)", **s}, ensure_ascii=False))
        return 1
    # 3. decisiones.md, antes que la entrada (1.26.4): así, tras un cierre, sesiones.md es el más reciente de los dos, y una
    # decisión escrita a mitad de sesión en una sesión que nunca se cerró deja decisiones.md más nuevo, que es lo que
    # abrir.py avisa. De la más antigua a la más nueva, para que la última quede arriba
    if decisiones:
        # la comprobación de lo ya registrado se repite aquí, bajo el cerrojo y sobre lo que está en el disco: dos llamadas a
        # la vez (dos personas, o dos conversaciones) no escriben dos veces la misma decisión. Si esta llamada archivó el
        # registro, los archivados se vuelven a leer
        if any(r["de"].endswith("/decisiones.md") for r in s.get("rotados") or []):
            _arch = [texto_de(pd / n) or None for n in archivados_de(pd, "decisiones", _hoy.year)]
        hecho = {}
        def f_dec(t, sm):
            pend, ya2, dist2 = ya_registradas(entradas_con_id(with_archives(t, _arch)[0]), decisiones, activo, propias)
            hecho.update(ya=ya2, dist=dist2, pend=pend)
            hubo = False
            for d in pend:
                t, h = con_entrada_arriba(t, d); hubo = hubo or h
            hecho["texto"] = t
            return t, hubo
        if c.cambiar(pd / "decisiones.md", f_dec):
            norm_ = lambda x: re.sub(r"\s+", " ", x or "").strip()
            puestas = {norm_(d) for d in hecho.get("pend") or [] if isinstance(d, str)}
            s["registradas"] = [{"id": f"{activo}#{e['id']}", "titulo": e["titulo"],
                                 **{k_: m_.group(1).strip() for k_, m_ in (("afecta", re.search(r"^Afecta a\s*:\s*(.+)$", e["texto"], re.M)),) if m_}}
                                for e in entradas_con_id(with_archives(hecho["texto"], _arch)[0])
                                if e["id"] and norm_(e["texto"]) in puestas]
            if estado_sesion:
                c.propios["#decisiones"] = sorted(propias | {r["id"] for r in s["registradas"]})
        # lo que otra llamada escribió mientras tanto se dice como lo de antes
        for k_, v_ in (("ya_estaban", hecho.get("ya")), ("distintas", hecho.get("dist"))):
            nuevos_ = [x for x in v_ or [] if x["id"] not in {y["id"] for y in s.get(k_) or []}]
            if nuevos_:
                s[k_] = (s.get(k_) or []) + nuevos_
    # 2. sesiones.md
    if ses:
        entrada = con_autoria(ses, escribio, publico)
        c.cambiar(pd / "sesiones.md", lambda t, sm: con_entrada_arriba(t, entrada))
    # 4. proyecto.md: Estatus entero (sustituye a «En corto» si la raíz no se migró) y reemplazos exactos en lo demás
    pr = cambios.get("proyecto") or {}
    estatus = pr.get("estatus")
    # 4a. lo que pasa de diez va antes a la nota del taller (P70): proyecto.md solo pierde los pasos que la nota ya tiene
    #     y se da por movido solo si proyecto.md se escribe: si no, la nota vuelve a como estaba (arreglos de la revisión de F12)
    movidos, deshacer_nota = archivar_pasos(c, pd, activo, a_archivar, preparar, (ses or "").strip()[3:13] or c.hoy, s) if a_archivar else ([], None)
    if estatus or pr.get("reemplazos") or movidos:
        quita = {"n": 0, "b": 0, "nl": 0}
        def f_pro(t, sm):
            t0 = t
            t = con_reemplazos(t, pr.get("reemplazos"), sm, c.rel(pd / "proyecto.md"))
            if estatus:
                t = con_bloque(t, "Estatus", estatus, alias=("En corto",))
            t1 = t
            t = sin_pasos_archivados(t, movidos)   # y el paso viejo que nombraba la nota se vuelve la línea
            quita["n"] = max(0, len(t1) - len(t)) if movidos else 0   # lo que va a la nota no es encoger
            quita["b"] = len(t1.encode("utf-8")) - len(t.encode("utf-8")) if movidos else 0
            quita["nl"] = t1.count("\n") - t.count("\n") if movidos else 0
            return t, t != t0
        escrito_pro = False
        try:   # pase lo que pase con proyecto.md, también una excepción que cambiar() no atrapa, la nota no se queda con los pasos
            escrito_pro = c.cambiar(pd / "proyecto.md", f_pro, quita)
        finally:
            if movidos and not escrito_pro:
                rel_nota = c.rel(pd / NOTA_PASOS)
                s.pop("pasos_archivados", None)
                siguen = siguen_en_proyecto(pd / "proyecto.md", movidos)
                if siguen and deshacer_nota and deshacer_nota():
                    s["pasos_sin_archivar"] = {"nota": NOTA_PASOS, "quedan": None, "motivo": "proyecto.md no se escribió", "por": "proyecto"}
                else:
                    # la nota no se toca si proyecto.md ya no tiene todos esos pasos: quitarlos de ella los perdería
                    s["pasos_sin_archivar"] = {"nota": NOTA_PASOS, "quedan": None, "por": "proyecto", "duplicados" if siguen else "revisar": True,
                                               "motivo": "proyecto.md no se escribió y la nota cambió después: no se pudo devolverla a como estaba" if siguen else
                                                         "proyecto.md no se escribió aquí y ya no tiene todos esos pasos: la nota se queda con ellos"}
                    s["fallidos"].append({"ruta": rel_nota, "motivo": "proyecto.md no se escribió y la nota ya tenía los pasos: quedan en los dos sitios; quítalos de la nota a mano" if siguen else
                                          "proyecto.md no se escribió aquí y ya no tiene todos los pasos que fueron a la nota: mira que cada uno esté en un solo sitio"})
                movidos = []
        if movidos:
            try:
                crlf = leer(pd / "proyecto.md")[2]
            except OSError:
                crlf = False
            apuntar_en_la_copia(raiz, c.rel(pd / "proyecto.md"), quita["b"] + (quita["nl"] if crlf else 0))
    if movidos and elegidos_nota:
        s["pasos_elegidos"] = elegidos_nota
    if s.get("pasos_sin_archivar"):
        s["pasos_sin_archivar"]["quedan"] = tareas(texto_de(pd / "proyecto.md"))
        if s.get("pasos_de_mas"):
            s["pasos_de_mas"]["hay"] = s["pasos_sin_archivar"]["quedan"]
    # 5 y 10. area.md: la línea del proyecto (con las de sus entregables) y el Estatus del área
    ar = cambios.get("area") or {}
    if ar.get("linea") and not puede_area:
        s["rechazados"].append({"ruta": c.rel(pa), "motivo": f"la línea del proyecto en area.md la escribe el responsable del área o quien colabora en ella; {cuenta} no está en su fila de la tabla de áreas de guia.md: pásasela al responsable"})
        ar = {}
    est_area = cambios.get("estatus_area")
    if est_area and not puede_estatus_area:
        s["rechazados"].append({"ruta": c.rel(pa), "motivo": f"el Estatus del área lo escribe solo su responsable; {cuenta} no lo es"})
        est_area = None
    if ar.get("linea") or est_area:
        def f_area(t, sm):
            t0 = t
            if ar.get("linea"):
                existentes = sublineas_de(t, slug)
                lineas = lineas_entregables(pd, ar.get("entregables"), sm, c.rel(pa), existentes) if "entregables" in ar else list(existentes.values())
                t, ok = con_linea_proyecto(t, slug, ar["linea"], lineas)
                if not ok:
                    sm.append({"ruta": c.rel(pa), "de": "(bloque Proyectos)", "veces": 0, "motivo": "area.md no tiene bloque «## Proyectos»: la línea no se escribió"})
            if est_area:
                # las prioridades de un «Prioridades ahora» que el Estatus nuevo no traiga entran en «Siguiente»; después
                # se retiran «Panorama» y «Prioridades ahora»: desde la 1.22 el Estatus es la única sección de estatus
                est, fundidas = con_siguientes(est_area.strip() + "\n", prioridades_viejas(t))
                if fundidas:
                    s["fundidas"] = s.get("fundidas", []) + fundidas
                t = con_bloque(t, "Estatus", est, alias=("Panorama", "Prioridades ahora"))
            return t, t != t0
        c.cambiar(pa, f_area)
    c.guardar_estado()
    s["escritos"] = list(dict.fromkeys(s["escritos"]))   # un archivo, una vez, aunque lo escriban la rotación y la entrada
    if abierto and not sin_fechas and ses:   # a mitad de sesión no: lo que la sesión escribió solo se nombra al cerrar (1.26.4)
        propios = {e[len(activo) + 1:] for e in s["escritos"] if e.startswith(activo + "/")}
        s["sin_nombrar"] = sin_nombrar(pd, abierto, set(escribio) | set(publico) | propios)
    elif listado is not None and abierto and ses:
        s["sin_nombrar"] = sin_nombrar_del_listado(propios_l, set(escribio) | set(publico))
    for a in ajenos_l:
        if not any(x["ruta"] == a["ruta"] for x in s["ajenos"]):
            s["ajenos"].append(a)
    ahora = datetime.datetime.now(datetime.timezone.utc)
    s["hora"] = ahora.strftime("%Y-%m-%dT%H:%MZ")
    s["documento"] = f"{area}--{slug}--{ahora.strftime('%Y%m%d%H%M')}"
    s["escrito_en"] = datetime.datetime.now(tz).isoformat(timespec="seconds")
    # «respuesta» va primero (1.25.1): lo que la conversación hace con esta salida, en el momento en que la lee, con la marca
    # del tablero ya armada; hasta la 1.25.0 ese paso vivía al final de cerrar.md y un cierre lo dejó sin hacer
    print(json.dumps({"respuesta": respuesta(s, raiz, pd, area, slug, cuenta, bool(ses), sin_fechas, listado is not None), **s}, ensure_ascii=False))
    return 0


# ---------- el rastro del mantenimiento (1.26.8) ----------
ARREGLOS = ("cabecera", "movido", "renombrado", "cita")
MAX_ARREGLOS = 100


def rastro(raiz, activo, cambios, c, tz, guia, minima, cuenta, comprobar, sin_fechas):
    """La entrada «## AAAA-MM-DD (mantenimiento)» de un proyecto: lo que el mantenimiento de la carpeta movió, renombró,
    cabeceó o puso al día en sus citas dentro de él (sesion, anexo mantenimiento.md). No es una sesión: no rota, no pide
    la marca del tablero, no lleva recuadro de cierre y no va con nada más. La escribe este script, nunca la conversación,
    en dos llamadas por proyecto:

        {"mantenimiento": {"nombre": "Nombre de la apertura", "arreglos": [{"ruta": "taller/a.md", "que": "cabecera"},
                           {"ruta": "entregables/b.md", "que": "movido", "de": "b.md"}]}}

    «ruta» es dónde queda el archivo, dentro de entregables/ o taller/ del proyecto; «de», solo con «movido» o
    «renombrado», dónde estaba, en cualquier sitio del proyecto fuera de restringido/; «cita» es un archivo al que solo se
    le puso al día una cita tras un renombre. «nombre» solo cuenta si «Quién es quién» no da el de la cuenta.

    1. Con --comprobar, antes de arreglar: devuelve «con_trabajo_sin_sesion», los archivos de la lista que ya cambiaron
       después del último cierre real (trabajo de alguien que nadie registró, que no se arregla hasta que se registre), y
       guarda la fecha de cada uno en el estado de esta computadora.
    2. Sin --comprobar, después de arreglar: escribe la entrada con «Arregló:», «Último cierre:» (el instante del último
       cierre real: la fecha de sesiones.md si lo de arriba es una sesión; el «Último cierre» de la entrada del
       mantenimiento más nueva si la hay por encima de la última sesión; si lo de arriba es una tarea, el principio del
       día siguiente a la última sesión, como compara la apertura) y «Escrita:» (este instante). Cada archivo tiene que
       existir y haber pasado por el paso 1 sin ser trabajo sin sesión.

    Se rechaza (código 1, nada escrito) sin --cuenta o con una cuenta que no escribe en el proyecto, en un proyecto
    terminado, con otras claves en la misma llamada, sin consola (--sin-fechas: la copia no tiene las fechas de verdad) y
    en una raíz cuya versión mínima es anterior a la de esta estructura: un plugin viejo la contaría como una sesión."""
    s = c.salida
    area, slug = activo.split("/", 1)
    pd = raiz / activo
    malos = []
    otras = [k for k in cambios if k != "mantenimiento"]
    if otras:
        malos.append("«mantenimiento» va solo en su llamada: sin " + ", ".join(f"«{k}»" for k in otras))
    if sin_fechas:
        malos.append("el rastro del mantenimiento necesita la consola de la computadora: sin ella las fechas son las de la copia "
                     "y no se sabe qué cambió después del último cierre. Se arregla igual, sin entrada, y se dice")
    m = cambios.get("mantenimiento")
    arreglos = (m or {}).get("arreglos") if isinstance(m, dict) else None
    if not isinstance(arreglos, list) or not arreglos:
        malos.append("«mantenimiento» lleva «arreglos»: una lista con {\"ruta\", \"que\"} y «de» si se movió o renombró")
        arreglos = []
    if len(arreglos) > MAX_ARREGLOS:
        malos.append(f"más de {MAX_ARREGLOS} arreglos en un proyecto: se parten en varias llamadas")
    partes = []

    def limpia(x):
        return str(x or "").replace("\\", "/").strip().strip("/")
    for a in arreglos:
        if not isinstance(a, dict):
            malos.append("cada arreglo es un objeto con «ruta» y «que»"); continue
        r, que, de = limpia(a.get("ruta")), a.get("que"), limpia(a.get("de"))
        if que not in ARREGLOS:
            malos.append(f"«que» de {r or '(sin ruta)'} es «cabecera», «movido», «renombrado» o «cita»"); continue
        if que in ("movido", "renombrado") and not de:
            malos.append(f"{r or '(sin ruta)'}: «{que}» lleva «de», la ruta de antes"); continue
        tr = r.split("/")
        if not r or ".." in tr or tr[0] not in ("entregables", "taller") or "restringido" in tr or len(tr) < 2:
            malos.append(f"{r or '(sin ruta)'}: «ruta» va dentro de entregables/ o taller/ del proyecto, fuera de restringido/ "
                         "(lo demás se arregla igual, sin entrada)"); continue
        if de and (".." in de.split("/") or "restringido" in de.split("/")):
            malos.append(f"{de}: «de» va dentro del proyecto, fuera de restringido/"); continue
        if re.search(r"[,()\n]", r + de):
            malos.append(f"{r}: una ruta con coma, paréntesis o salto de línea no se puede nombrar en la entrada"); continue
        partes.append((r, que, de if que in ("movido", "renombrado") else ""))
    if not cuenta:
        malos.append("el rastro del mantenimiento va con --cuenta: solo lo escribe quien escribe en el proyecto")
    else:
        escribe, _, tp = escribe_en_proyecto(raiz, area, pd, guia, cuenta)
        if not escribe:
            malos.append(f"{cuenta} no es responsable ni colabora en {area} ni en este proyecto: el rastro lo escribe quien arregla lo suyo")
        if proyecto_terminado(tp):
            malos.append("el proyecto está terminado: no se toca, y su bitácora tampoco")
    v = tuple(int(x) for x in minima.split(".")) if minima else ()
    if v < tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split(".")):
        malos.append(f"la raíz pide como mínimo el plugin {minima or '(ninguno)'} y el rastro necesita que pida la {VERSION_MINIMA_ESTRUCTURA}: "
                     "con un plugin anterior la entrada contaría como una sesión. Lo sube el responsable de contexto (en su apertura o en "
                     "su mantenimiento); hasta entonces el arreglo se hace sin entrada y se dice")
    if not (pd / "sesiones.md").is_file():
        malos.append("el proyecto no tiene sesiones.md: no hay bitácora donde dejar el rastro")
    if malos:
        print(json.dumps({"error": "; ".join(malos), **s}, ensure_ascii=False)); return 1
    zona = tz or datetime.timezone.utc   # sin base de zonas, en UTC y con su desfase: cada lector lo entiende igual
    hoy = datetime.datetime.now(zona).date().isoformat()
    nombre = nombre_de(cuenta, registro_personas(guia)) or re.sub(r"[\n·]", " ", str((m or {}).get("nombre") or "")).strip()[:80] or cuenta

    def iso(ts):
        return datetime.datetime.fromtimestamp(ts, zona).isoformat(timespec="seconds")

    def entradas_de(t):
        return [(x.split("\n", 1)[0][3:].strip(), x) for x in re.split(r"^(?=## )", t or "", flags=re.M) if x.startswith("## ")]

    def referencia(t):
        """(texto de «Último cierre», segundos o None, descontados): el último cierre real, como lo leen los lectores."""
        es = entradas_de(t)
        try:
            log = os.stat(pd / "sesiones.md").st_mtime
        except OSError:
            log = None
        ref, desc = rastro_mantenimiento(es, log)
        if any(es_mantenimiento(h) for h, _ in es[:next((i for i, (h, _) in enumerate(es) if es_sesion(h)), len(es))]):
            mm = next(re.search(r"^[ÚU]ltimo cierre\s*:\s*(\S+)", x, re.M | re.I) for h, x in es if es_mantenimiento(h))
            return (mm.group(1) if mm else (iso(ref) if ref else "ninguno")), ref, desc
        if not es or es_sesion(es[0][0]):
            return (iso(log) if log is not None else "ninguno"), log, desc
        # lo de arriba es una tarea, el tablero o una migración: la hora del último cierre real ya no está en la fecha del
        # archivo; vale el principio del día siguiente a la última sesión, que es como compara la apertura
        ult = next((x for h, x in es if es_sesion(h) and re.match(r"\d{4}-\d{2}-\d{2}", h)), None)
        if not ult:
            return "ninguno", None, desc
        d = datetime.date.fromisoformat(ult[3:13]) + datetime.timedelta(days=1)
        ts = datetime.datetime.combine(d, datetime.time(0), zona).timestamp()
        return iso(ts), ts, desc

    def antes_de(r, q, d):
        return d if q in ("movido", "renombrado") else r

    actual = texto_de(pd / "sesiones.md")
    txt_ref, ref, desc = referencia(actual)
    vistos = c.propios.setdefault("#mantenimiento", {}).setdefault(activo, {})
    if comprobar:
        sin_ses, no_esta = [], []
        for r, q, d in partes:
            x = antes_de(r, q, d)
            try:
                mt = os.stat(pd / x).st_mtime
            except OSError:
                no_esta.append(x); continue
            if not descontado(x, mt, desc) and (ref is None or mt > ref + 60):
                sin_ses.append(x)
            vistos[clave_ruta(x)] = mt
        c.guardar_estado()
        print(json.dumps({"comprobado": True, "con_trabajo_sin_sesion": sin_ses, **({"no_existen": no_esta} if no_esta else {}),
                          "ultimo_cierre": txt_ref, "arreglos": len(partes)}, ensure_ascii=False)); return 0
    faltan, ajenos, no_esta = [], [], []
    for r, q, d in partes:
        if not (pd / r).is_file():
            no_esta.append(r); continue
        x = antes_de(r, q, d)
        mt = vistos.get(clave_ruta(x))
        if mt is None:
            faltan.append(x)
        elif not descontado(x, mt, desc) and (ref is None or mt > ref + 60):
            ajenos.append(x)
    if faltan or ajenos or no_esta:
        print(json.dumps({"error": "; ".join(y for y in (
            ("no existen: " + ", ".join(no_esta) + " (la entrada nombra el archivo como queda)") if no_esta else "",
            ("no pasaron antes por --comprobar: " + ", ".join(faltan)) if faltan else "",
            ("ya eran trabajo sin sesión de alguien al comprobar, no se nombran: " + ", ".join(ajenos)) if ajenos else "") if y)
            + ". No se escribió la entrada; se repite sin esos o después de --comprobar", **s}, ensure_ascii=False)); return 1
    lista = ", ".join(f"{r} ({'antes ' + d if d else q})" for r, q, d in partes)

    def entrada(t):
        txt, _, _ = referencia(t)
        return (f"## {hoy} (mantenimiento)\nTema: arreglos del mantenimiento de la carpeta.\nArregló: {lista}\n"
                f"Último cierre: {txt}\nEscrita: {iso(time.time())}\nSesión de: mantenimiento de {nombre} · plugin {ESTE_PLUGIN}")

    c.cambiar(pd / "sesiones.md", lambda t, sm: con_entrada_arriba(t, entrada(t)))
    s["escritos"] = list(dict.fromkeys(s["escritos"]))
    if s["escritos"]:
        for r, q, d in partes:
            vistos.pop(clave_ruta(antes_de(r, q, d)), None)
        c.guardar_estado()
    s["escrito_en"] = datetime.datetime.now(zona).isoformat(timespec="seconds")
    if s["escritos"]:
        print(json.dumps({"respuesta": ["Rastro escrito: no es una sesión ni se cierra nada (mantenimiento.md, paso 3)."], **s}, ensure_ascii=False))
        return 0
    print(json.dumps({"respuesta": ["No se escribió la entrada (mira «fallidos»): dilo en una línea; el arreglo está hecho y su próxima apertura lo dará como trabajo sin sesión."], **s}, ensure_ascii=False))
    return 1


def respuesta(s, raiz, pd, area, slug, cuenta, cierre, sin_fechas, con_listado=False):
    """Qué hace la conversación con esta salida, en orden. Es un cierre solo si esta llamada escribió la entrada de la
    bitácora: entonces van la devolución (sin consola), lo pendiente (sin_match, rechazados, fallidos), la marca del tablero
    y el recuadro de cierre con su fila del tablero. Una llamada a mitad de sesión (solo reemplazos) no es un cierre: no deja
    marca ni dice «sesión cerrada»: una llamada a mitad de sesión con solo reemplazos o con solo decisiones (1.26.4). Los avisos
    de «ajenos» y «sin_nombrar» van en llano en los dos casos, y «distintas» es un pendiente que se pregunta. Los textos de la
    carpeta no mandan aquí: solo se cita el título del proyecto, para la marca."""
    def titulo(p, defecto):
        try:
            texto = leer(p)[0]
        except OSError:
            return defecto
        m = re.search(r"^#\s+(.+)$", texto, re.M)
        return (m.group(1).split("·")[0].strip() if m else defecto) or defecto
    pasos = []
    llano = []
    for a in s.get("ajenos") or []:
        h = (a.get("hora") or "")[11:16]
        llano.append(f"alguien más escribió {a['ruta']} {'mientras cerrábamos' if a.get('durante') else 'a las ' + h}; sumé lo de hoy encima"
                     if a.get("durante") or not con_listado else f"alguien más escribió {a['ruta']} a las {h}, mientras trabajábamos")
    for r in s.get("sin_nombrar") or []:
        llano.append(f"{r} lo devolvió esta sesión y la entrada no lo nombra en «Escribió:»" if con_listado
                     else f"{r} cambió desde que abrimos y no lo escribió esta sesión")
    if s.get("pasos_archivados") and any(str(e).endswith("/proyecto.md") for e in s.get("escritos") or []):
        _n = s["pasos_archivados"]["movidos"]
        _e = s.get("pasos_elegidos") or 0
        if _e >= _n:
            llano.append(f"moví a {NOTA_PASOS} {_n} paso{'s' if _n != 1 else ''}, {'los' if _n != 1 else 'el'} que se eligió sacar, y una línea al principio de la lista la nombra")
        else:
            llano.append(f"la lista de pasos ya pasaba de diez al abrir: moví {_n} paso{'s' if _n != 1 else ''}, los últimos de los que había, a {NOTA_PASOS}, y una línea al principio de la lista la nombra")
    if s.get("pasos_sin_archivar"):
        _q = s["pasos_sin_archivar"]
        if _q.get("duplicados"):
            llano.append(f"«Siguientes pasos» se quedan como estaban ({_q.get('quedan')}) porque proyecto.md no se escribió, pero {NOTA_PASOS} cambió entre medias y ya los tiene: quedan en los dos sitios hasta quitarlos de la nota")
        elif _q.get("revisar"):
            llano.append(f"proyecto.md no se escribió aquí y alguien cambió sus pasos entre medias ({_q.get('quedan')} ahora): {NOTA_PASOS} se queda con los que recibió, para no perder ninguno; mira que cada paso esté en un solo sitio")
        elif _q.get("por") == "proyecto":
            llano.append(f"«Siguientes pasos» se quedan como estaban ({_q.get('quedan')}): proyecto.md no se escribió, así que no moví ninguno y {NOTA_PASOS} se queda como estaba; el próximo cierre lo intenta otra vez")
        else:
            llano.append(f"«Siguientes pasos» se quedan como estaban ({_q.get('quedan')}): no se pudo escribir {NOTA_PASOS} ({_q.get('motivo')}), así que no moví ninguno; el próximo cierre lo intenta otra vez")
    for d in s.get("ya_estaban") or []:
        if not d.get("esta_sesion"):   # lo que escribió esta misma sesión es lo normal: no se dice
            llano.append(f"la decisión «{d['titulo']}» ya estaba registrada ({d['id']}); no la escribí otra vez")
    pendientes = [(k, txt) for k, txt in (("distintas", "una decisión con la misma cabecera que una ya registrada y otro texto, que no se escribió: se pregunta si es la misma (y entonces no se hace nada), otra decisión (va con otro título) o una corrección (va con su «Reemplaza:»)"),
                                          ("sin_match", "un reemplazo que no cuadró"),
                                          ("rechazados", "lo que esta cuenta no puede escribir"), ("fallidos", "un archivo que no se pudo escribir")) if s.get(k)]
    # la nota de los pasos que no se pudo escribir ya la dice su línea en llano: no es un pendiente que se repite (P70)
    _otros_fallidos = [f for f in s.get("fallidos") or [] if not str(f.get("ruta", "")).endswith(NOTA_PASOS)]
    pendientes = [(k, txt) for k, txt in pendientes if k != "fallidos" or _otros_fallidos]
    if not cierre:
        if sin_fechas and s.get("escritos"):
            # sin consola lo escrito está solo en la copia: hasta devolverlo no está registrado (revisión de la 1.26.4)
            pasos.append("Primero devuelve los archivos a la computadora, como dice «Back to the folder» de cerrar.md: `espejo.py devolver` y device_commit_files (con la rotación, si hubo «rotados»). Hasta que todos salgan en «written» no está escrito: no se dice que quedó registrado.")
        if s.get("escritos"):
            pasos.append("Esta llamada no cierra la sesión (no escribió la entrada de la bitácora): di en una línea qué quedó escrito, con el enlace computer:// de cada archivo de «escritos», y la sesión sigue abierta. Sin marca del tablero y sin recuadro de cierre.")
        else:
            pasos.append("Esta llamada no escribió nada nuevo y no cierra la sesión: dilo en media línea si hace falta, y la sesión sigue abierta.")
        if s.get("registradas"):
            pasos.append("Quedaron registradas " + ", ".join(r["id"] for r in s["registradas"]) + ": al cerrar no se vuelven a mandar (el cierre las ve en «registradas_hoy» de --comprobar, aunque la conversación ya no las recuerde). Las siguientes llamadas de esta sesión llevan el mismo --abierto de la apertura, no «escrito_en».")
            if any(r.get("afecta") for r in s["registradas"]):
                pasos.append("En la misma respuesta, a quién avisar (cerrar.md, paso 3): por cada «afecta» que nombra un proyecto de otra área, su responsable según guia.md. Una vez, ahora; el cierre no lo repite. Si el responsable es quien decide, no se dice.")
        for k, txt in pendientes:
            pasos.append(f"Hay «{k}» ({txt}): se resuelve como dice cerrar.md.")
        if s.get("pasos_de_mas"):
            pasos.append(texto_de_mas(s["pasos_de_mas"], True))
        if llano:
            pasos.append("Además, en una línea cada uno: " + " · ".join(f"«{x}»" for x in llano) + ".")
        return pasos
    n = 1
    if sin_fechas:
        pasos.append(f"{n}. Primero devuelve los archivos a la computadora, como dice «Back to the folder» de cerrar.md: `espejo.py devolver` y device_commit_files; si uno vuelve por mtime-drift, otra persona lo cambió: se trae, se registra y se toma un listado nuevo; con sesiones.md o decisiones.md, que solo crecen, se repite cerrar.py con lo que toca a ese archivo (una entrada que ya está no se repite); con proyecto.md o area.md, nunca con el estatus de antes: se dice en una línea qué cambió (su Estatus, sus pasos), el Estatus se reescribe sobre lo nuevo y se enseña antes de escribirlo (revisión de F12). Solo con todos en «written» sigue lo de abajo."); n += 1
    for k, txt in pendientes:
        pasos.append(f"{n}. Hay «{k}» ({txt}): se resuelve como dice cerrar.md, repitiendo la llamada solo con eso y con el --abierto de la apertura (como todas las de la sesión; otro valor haría pasar lo de esta sesión por ajeno). Esa llamada no vuelve a pedir la marca (no lleva la entrada): la marca de abajo se escribe una vez, después de resolverlo."); n += 1
    if s.get("pasos_de_mas"):
        pasos.append(f"{n}. " + texto_de_mas(s["pasos_de_mas"], True)); n += 1
    nombre = titulo(pd / "proyecto.md", slug)
    org = titulo(raiz / "guia.md", "<organización>")
    marca = {"op": "set", "path": f"cierres/{s['documento']}",
             "data": {"proyecto": f"{area}--{slug}", "nombre": nombre, "hora": s["hora"], "cuenta": cuenta or ""}}
    pasos.append(
        f"{n}. La marca del tablero, antes de responder: la persona pidió cerrar la sesión y avisar al tablero es parte del cierre, así que se escribe sin preguntar. db_write del conector claude-artifacts (ToolSearch de mcp__claude-artifacts__db_write si no está cargada) "
        f"en el tablero de esta cuenta que se buscó al abrir, «Tablero {org}» (o «Tablero {org} completo», el nombre de antes de la 1.18; si no se buscó, list_artifacts ahora), con ops: "
        f"{json.dumps([marca], ensure_ascii=False)} (un documento nuevo: sin ifVersion). Con dos tableros de la raíz, en los dos. Sin el conector en esta conversación, o sin tablero, no se escribe nada. La marca es interna: no se dice ni si se escribió ni si falló (2.0.0, P55); el tablero se pone al día igual con su botón."); n += 1
    pasos.append(
        f"{n}. El recuadro «Memoria · sesión cerrada · {len(s['escritos'])} archivo{'s' if len(s['escritos']) != 1 else ''}» (uno más si se juntó una copia en conflicto): una fila por archivo de «escritos» con su enlace computer:// y qué cambió, "
        "y ninguna para el tablero: su marca es interna."); n += 1
    if llano:
        pasos.append(f"{n}. Debajo del recuadro, en texto normal y en una línea cada uno: " + " · ".join(f"«{x}»" for x in llano) + "."); n += 1
    pasos.append(f"{n}. Debajo también, solo si hay algo, lo que dice «What I answer at the end» de cerrar.md: qué queda para la próxima en una línea, a quién avisar de otra área por un «Afecta a:» y lo que quedó en fuentes/ pendiente de decidir si es confidencial. Nada más: el resumen largo ya está en los archivos.")
    return pasos


if __name__ == "__main__":
    sys.exit(main(sys.argv))
