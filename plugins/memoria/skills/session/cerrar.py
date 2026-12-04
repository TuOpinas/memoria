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

«Siguientes pasos» lleva diez tareas como mucho (2.0.0, P54), pero el límite nunca bloquea un cierre
(shared-memory/plugin-memoria#2026-12-02): un cierre que deja más se escribe igual, con la entrada y las decisiones, y
vuelve con «pasos_de_mas» (cuántas deja), que la respuesta dice en una línea, sin preguntar ni mover nada; --comprobar lo
dice sin escribir. Pesar un paso nuevo contra los diez es de la sesión, antes del cierre (cerrar.md; el límite como regla
de escritura, decisionbits-product/plugin#2026-12-02-8). Se cuenta como la apertura: cada viñeta o número al principio de
la línea. Una decisión a mitad de sesión no lo mira.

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

La invitación a registrarse (2.0.0, P77): un cierre con «sesion» y --cuenta, cuando una apertura de esta conversación (el
marcador de la carpeta temporal, de menos de 12 horas, como en abrir.py) le enseñó la invitación a esa cuenta, que es la de quien responde por el contexto, y
guia.md aún no la apunta, escribe en guia.md la línea «Invitación a registrarse: AAAA-MM-DD» con la fecha de hoy en la
zona de la organización, al final de la sección «Versión mínima del plugin» (sin ella, al final de guia.md), y nada más.
guia.md va entonces en «escritos», y se registra antes de esta llamada como los archivos del proyecto.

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
# la invitación a registrarse (2.0.0, P77): el cierre de la sesión que la enseñó la apunta en guia.md
from context_core.minimum import invitada, con_invitacion, invitacion_mostrada_a  # noqa: E402
# lo cerrado fuera de la vista (2.0.0, P68): un proyecto cerrado va a <area>/_ARCHIVO/, un entregable reemplazado a
# entregables/_ARCHIVO/, y nada de eso cambia su ruta lógica ni sus identificadores
from context_core.archive import (resolver, conflictos, destino_archivo, destino_vuelta, tipo_de_cierre, en_archivo,  # noqa: E402
                                  mover, MovimientoRechazado, ARCHIVO, con_minima, minima_para_archivo)
from context_core.compat import cuentas_de_nombres  # noqa: E402
from context_core.rules import with_archives  # noqa: E402
from context_core import uso as _uso  # noqa: E402   # la superficie de «Sesión de:» (2.0.0, P78)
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
    escribe, duenos, _ = escribe_en_proyecto(raiz, area, resolver(raiz, activo), guia, cuenta)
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


def con_superficie(entrada):
    """La superficie donde corrió la sesión (nube, escritorio o desconocida) al final de su línea «Sesión de:» (2.0.0, P78):
    así la raíz sabe dónde corrieron sus sesiones sin preguntar a GitHub."""
    return _uso.with_surface(entrada)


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

    def cambiar(self, p, f):
        """Lee, cambia con f y escribe solo si el archivo sigue igual que al leerlo; si no, repite sobre lo nuevo."""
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
                    if len(nuevo) < len(t) / 2 and rel not in self.forzar:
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
    if "/" not in activo or not (raiz / "guia.md").is_file() or not resolver(raiz, activo).is_dir():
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
    pd, pa = resolver(raiz, activo), resolver(raiz, f"{area}/area.md")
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
    # un proyecto en su sitio y en _ARCHIVO a la vez (una carpeta suelta): la apertura lee uno y este script escribiría en
    # el otro; no se escribe nada hasta que su responsable decida cuál se queda (arreglo 11 de la revisión de F13)
    _dos = conflictos(raiz, activo)
    if _dos:
        _con_p = next((raiz / d for d in _dos if (raiz / d / "proyecto.md").is_file()), raiz / _dos[0])
        _reg = registro_personas(_guia) or {}
        _de = ", ".join(((_reg.get("cuenta") or {}).get(x) or {}).get("nombre") or x
                        for x in sorted(responsables_del_proyecto(raiz, area, _con_p, _guia))) or "su responsable"
        print(json.dumps({"error": f"{activo} está en dos sitios, {' y '.join(_dos)}: la apertura lee uno y el cierre "
                                   f"escribiría en el otro, así que no se escribió nada. Lo resuelve {_de}, que responde "
                                   "por él: decide cuál se queda, y el otro se junta o se renombra; después se cierra",
                          "en_dos_sitios": _dos, **s}, ensure_ascii=False)); return 1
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
    # «Siguientes pasos» lleva diez como mucho (P54), y el límite nunca bloquea (#2026-12-02): el cierre se escribe y
    # vuelve con «pasos_de_mas», que la respuesta dice en una línea sin preguntar; una decisión a mitad de sesión no lo mira
    _pr = cambios.get("proyecto") or {}
    if not malos and (_pr.get("estatus") or _pr.get("reemplazos")):
        _rs = [r for r in _pr.get("reemplazos") or [] if isinstance(r, dict)] if isinstance(_pr.get("reemplazos"), list) else []
        _tp = con_reemplazos(texto_de(pd / "proyecto.md"), _rs, [], "")
        _n = tareas(_tp)
        if _n > MAX_TAREAS:
            s["pasos_de_mas"] = _n
    # lo cerrado fuera de la vista (P68): qué se mueve al escribir, comprobado antes de escribir nada
    _cuenta = (opciones["--cuenta"] or "").strip().lower()
    _sin_mover = []
    movimientos = [] if malos else planear_movimientos(raiz, activo, pd, cambios, otros, _guia, _cuenta, malos, listado, _sin_mover)
    if _sin_mover:
        s["sin_mover"] = _sin_mover
    if malos:
        print(json.dumps({"error": "; ".join(malos), **s}, ensure_ascii=False)); return 1
    if ya_estaban:
        s["ya_estaban"] = ya_estaban
    if distintas:
        s["distintas"] = distintas
    if comprobar:
        # antes de enseñar la entrada: lo que se escribiría y lo que cambió desde la apertura sin nombrarse, sin escribir nada
        out = {"comprobado": True, **({"entrada": con_superficie(con_autoria(ses, escribio, publico))} if ses else {})}
        if decisiones:
            out["parecidas"] = parecidas(activo, dec_, decisiones)
        out.update({k: s[k] for k in ("ya_estaban", "distintas", "pasos_de_mas") if s.get(k)})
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
        p = resolver(raiz, r)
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
        entrada = con_superficie(con_autoria(ses, escribio, publico))
        c.cambiar(pd / "sesiones.md", lambda t, sm: con_entrada_arriba(t, entrada))
    # 4. proyecto.md: Estatus entero (sustituye a «En corto» si la raíz no se migró) y reemplazos exactos en lo demás
    pr = cambios.get("proyecto") or {}
    estatus = pr.get("estatus")
    if estatus or pr.get("reemplazos"):
        def f_pro(t, sm):
            t0 = t
            t = con_reemplazos(t, pr.get("reemplazos"), sm, c.rel(pd / "proyecto.md"))
            if estatus:
                t = con_bloque(t, "Estatus", estatus, alias=("En corto",))
            return t, t != t0
        c.cambiar(pd / "proyecto.md", f_pro)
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
    # la invitación a registrarse (2.0.0, P77): si una apertura de esta conversación se la enseñó a esta cuenta, que es la de
    # quien responde por el contexto (la apertura solo se la enseña a esa), el cierre lo apunta en guia.md, bajo «Versión
    # mínima del plugin», con la fecha de hoy en la zona de la organización; solo esa línea, y solo al cerrar
    if ses and cuenta and invitacion_mostrada_a(raiz, 12 * 3600) == cuenta and not invitada(_guia):
        c.cambiar(raiz / "guia.md", lambda t, sm: (lambda n: (n, n != t))(con_invitacion(t, c.hoy)))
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
    if movimientos:
        hacer_movimientos(raiz, movimientos, s, sin_fechas, c)
    ahora = datetime.datetime.now(datetime.timezone.utc)
    s["hora"] = ahora.strftime("%Y-%m-%dT%H:%MZ")
    s["documento"] = f"{area}--{slug}--{ahora.strftime('%Y%m%d%H%M')}"
    s["escrito_en"] = datetime.datetime.now(tz).isoformat(timespec="seconds")
    # «respuesta» va primero (1.25.1): lo que la conversación hace con esta salida, en el momento en que la lee, con la marca
    # del tablero ya armada; hasta la 1.25.0 ese paso vivía al final de cerrar.md y un cierre lo dejó sin hacer
    print(json.dumps({"respuesta": respuesta(s, raiz, pd, area, slug, cuenta, bool(ses), sin_fechas, listado is not None), **s}, ensure_ascii=False))
    return 0


# ---------- lo cerrado fuera de la vista (2.0.0, P68) ----------
def responsables_del_proyecto(raiz, area, pd, guia):
    """Las cuentas que responden por el proyecto: las de su línea «Responsable:» de «Quién participa», y si no tiene, las
    del responsable de su área en guia.md. Archivar sin terminar es solo de ellas (P68)."""
    try:
        tp = (pd / "proyecto.md").read_text(encoding="utf-8-sig")
    except OSError:
        tp = ""
    quien = re.search(r"^## Qui[eé]n participa\s*$(.*?)(?=^## |\Z)", tp, re.M | re.S)
    m = re.search(r"^\s*[-*]?\s*\**\s*(?:responsable|due[ñn][oa])\s*\**\s*:\s*(.+)$", quien.group(1) if quien else "", re.I | re.M)
    if m:
        cuentas_, _ = cuentas_de_nombres(m.group(1), registro_personas(guia))
        if cuentas_:
            return set(cuentas_)
    return celda_cuenta(raiz, area)[0]


def destino_ocupado(raiz, rel_pd, dest, listado=None):
    """Si el destino de un traslado ya existe: en la raíz que se dio y, sobre una copia (que rara vez trae _ARCHIVO), en
    la computadora, según el listado de la carpeta del proyecto (--listado) y los listados apuntados en la copia
    (espejo.py listado). Revisión de F13: mirar solo la copia dejaba que el `mv` de la computadora anidara la carpeta
    (`_ARCHIVO/<p>/<p>/`) o pisara el entregable archivado antes."""
    if (raiz / dest).exists():
        return True
    if listado and dest.startswith(rel_pd + "/"):
        dentro = dest[len(rel_pd) + 1:]
        if any(n == dentro or n.startswith(dentro + "/") for n, _, _ in listado):
            return True
    es = _espejo()
    if es is not None and es.es_copia(raiz):
        try:
            return es._existe_fisica(raiz, dest) is True
        except Exception:
            return False
    return False


def destino_sin_saber(raiz, dest):
    """Sobre una copia, la carpeta que listar sin recursive para saber si el destino de un proyecto existe en la
    computadora, si ningún listado apuntado lo dice; None si se sabe o no es una copia. El destino de un proyecto cae
    fuera de su carpeta, así que --listado no lo cubre (arreglo 10 de la revisión de F13: sin esto, el cierre se escribía
    y solo el `test -e` de la receta rechazaba el traslado, y el proyecto quedaba cerrado pero a la vista)."""
    if (raiz / dest).exists():
        return None
    es = _espejo()
    if es is None or not es.es_copia(raiz):
        return None
    try:
        if es._existe_fisica(raiz, dest) is not None:
            return None
    except Exception:
        return None
    return dest.rsplit("/", 1)[0]


def planear_movimientos(raiz, activo, pd, cambios, otros, guia, cuenta, malos, listado=None, sin_mover=None):
    """Los traslados que dejará esta llamada, comprobados antes de escribir: [(de, a, qué)] en rutas físicas relativas a
    la raíz, los entregables antes que el proyecto. Un destino que ya existe, en la copia o en la computadora, es un error
    (dos con el mismo nombre se quedarían con las citas del otro); archivar sin terminar pide la cuenta de su responsable
    y una decisión en la llamada. Un proyecto lo mueve quien responde por él y un entregable quien responde por su área,
    como en el mantenimiento (arreglo 8 de la revisión de F13): con otra cuenta, lo escrito se escribe y el traslado va a
    «sin_mover», y el mantenimiento se lo propone a su responsable. Reabrir es la excepción: solo trae algo a la vista, y
    el proyecto vuelve con cualquier cuenta que escribe en él (arreglo 11)."""
    out = []
    sin_mover = sin_mover if sin_mover is not None else []
    area = activo.split("/", 1)[0]
    reg = registro_personas(guia)

    def nombre_de(cuentas_):
        ns = [((reg or {}).get("cuenta", {}).get(c) or {}).get("nombre") or c for c in sorted(cuentas_)]
        return ", ".join(ns) or "su responsable"
    rel_pd = pd.relative_to(raiz).as_posix()
    ocupado = lambda d: destino_ocupado(raiz, rel_pd, d, listado)
    # un entregable que esta llamada deja «reemplazado» va a su entregables/_ARCHIVO/
    for r, o in otros:
        p = resolver(raiz, r)
        rel = p.relative_to(raiz).as_posix()
        partes = rel.split("/")
        if "entregables" not in partes[:-1] or en_archivo(rel):
            continue
        a_ = "\n".join(str((x or {}).get("a", "")) for x in o.get("reemplazos") or [] if isinstance(x, dict))
        if not re.search(r"^estado:\s*reemplazado\s*$", a_, re.M):
            continue
        dest = destino_archivo(rel)
        if ocupado(dest):
            malos.append(f"{r} se reemplaza y su sitio en el archivo, {dest}, ya está ocupado: dos con el mismo nombre se quedarían "
                         "con las citas del otro; se renombra uno antes (lo decide su responsable)")
            continue
        de_area = celda_cuenta(raiz, area)[0]
        if not cuenta or cuenta not in de_area:
            sin_mover.append({"ruta": rel, "de_quien": nombre_de(de_area)})
            continue
        out.append((rel, dest, "entregable"))
    estatus = (cambios.get("proyecto") or {}).get("estatus")
    if not estatus:
        return out
    tipo = tipo_de_cierre("## Estatus\n" + estatus.strip() + "\n")
    # archivado es el proyecto con su propio _ARCHIVO delante, como en destino_archivo: uno abierto dentro de un área
    # archivada (_ARCHIVO/<área>/<p>) no se reabre al cerrar una sesión (arreglo 4 de la revisión de F13)
    archivado = rel_pd.split("/")[-2:-1] == [ARCHIVO]
    de_proyecto = responsables_del_proyecto(raiz, area, pd, guia)
    if tipo == "archived":
        if not cuenta or cuenta not in de_proyecto:
            malos.append("archivar un proyecto sin terminar es de su responsable: hace falta --cuenta con la suya")
        if not [d for d in cambios.get("decisiones") or [] if isinstance(d, str) and d.strip()]:
            malos.append("archivar un proyecto sin terminar va con la decisión de su responsable en la misma llamada, que dice "
                         "qué pasos se dejan y cuáles pasan a otro proyecto")
    if tipo and not archivado:
        dest = destino_archivo(rel_pd)
        # con una cuenta que no moverá el proyecto, el traslado va a «sin_mover» y el destino no hace falta saberlo: no se
        # rechaza por no tener su listado (arreglo 12 de la revisión de F13)
        mueve = bool(cuenta) and cuenta in de_proyecto
        lista = destino_sin_saber(raiz, dest) if mueve else None
        if lista:
            malos.append(f"{activo} se cierra y no se sabe si {dest} ya existe en la computadora: antes de la llamada, "
                         f"device_list_dir sin recursive de {lista} (si no existe, de {lista.rsplit('/', 1)[0]}) y "
                         "espejo.py listado; no se escribió nada")
        elif ocupado(dest):
            malos.append(f"{activo} se cierra y su sitio en el archivo, {dest}, ya está ocupado: dos proyectos con el mismo nombre "
                         "en un área se quedarían con las citas y los identificadores del otro; no se escribió nada")
        elif not mueve:
            sin_mover.append({"ruta": rel_pd, "de_quien": nombre_de(de_proyecto)})
        else:
            out.append((rel_pd, dest, "proyecto"))
    elif not tipo and archivado:
        dest = destino_vuelta(rel_pd)
        lista = destino_sin_saber(raiz, dest) if cuenta else None
        if lista:
            malos.append(f"{activo} se reabre y no se sabe si {dest} ya existe en la computadora: antes de la llamada, "
                         f"device_list_dir sin recursive de {lista} (si no existe, de {lista.rsplit('/', 1)[0]}) y "
                         "espejo.py listado; no se escribió nada")
        elif ocupado(dest):
            malos.append(f"{activo} se reabre y su sitio, {dest}, ya está ocupado: no se escribió nada")
        elif not cuenta:
            # sin cuenta no se sabe quién reabre: el traslado queda para quien escribe en el proyecto, como al cerrar
            # (revisión de #158)
            sin_mover.append({"ruta": rel_pd, "de_quien": nombre_de(de_proyecto)})
        else:
            # reabrir solo trae algo a la vista: vuelve con cualquier cuenta que escribe en el proyecto, porque un proyecto
            # abierto en _ARCHIVO no lo propone el mantenimiento (arreglo 11 de la revisión de F13)
            out.append((rel_pd, dest, "proyecto"))
    return out


def hacer_movimientos(raiz, movimientos, s, sin_fechas, c):
    """Los traslados, al final, cuando ya está todo escrito en su sitio: si uno falla, lo escrito queda a la vista y el
    mantenimiento lo encuentra (nunca al revés). Sobre la copia (--sin-fechas) no se mueve nada: van en «mover», y la
    sesión los hace en la computadora después de devolver lo escrito, y en la copia con espejo.py mover. El primero sube
    la versión mínima de la raíz (Juanjo Jiménez-Alfaro, 2026-12-02)."""
    hechos, pendientes = [], []
    for de, a, _ in movimientos:
        if sin_fechas:
            pendientes.append({"de": de, "a": a}); continue
        try:
            mover(raiz, de, a)
            hechos.append({"de": de, "a": a})
        except (MovimientoRechazado, OSError) as ex:
            s["fallidos"].append({"ruta": de, "motivo": f"no se movió a {a}: {ex}; queda a la vista, y el mantenimiento lo propone"})
    if hechos:
        s["movidos"] = hechos
    if pendientes:
        s["mover"] = pendientes
    # cualquier traslado a un _ARCHIVO, también el de un entregable agrupado (entregables/_ARCHIVO/<grupo>/x.md)
    if (hechos or pendientes) and any(en_archivo(a) for a in [x["a"] for x in hechos + pendientes]):
        def f_guia(t, sm):
            n = con_minima(t, minima_para_archivo(ESTE_PLUGIN))
            return n, n != t
        c.cambiar(raiz / "guia.md", f_guia)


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
                f"Último cierre: {txt}\nEscrita: {iso(time.time())}\nSesión de: mantenimiento de {nombre} · plugin {ESTE_PLUGIN} · {_uso.surface()}")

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
    if s.get("pasos_de_mas"):
        # el límite es una regla de escritura de la sesión (decisionbits-product/plugin#2026-12-02-8): el cierre lo dice y
        # no pregunta ni mueve nada; se ordena una vez con la persona, cuando quiera
        llano.append(f"Siguientes pasos queda con {s['pasos_de_mas']} tareas y lleva diez como mucho; se ordena una vez con la persona, cuando quiera")
    for m in s.get("movidos") or []:
        if en_archivo(m["a"]):
            llano.append(f"{m['de']} pasó a {m['a']}, fuera de la vista; su ruta y sus identificadores no cambian")
        else:
            llano.append(f"{m['de']} vuelve a la vista, en {m['a']}: se reabrió; su ruta y sus identificadores no cambian")
    for m in s.get("sin_mover") or []:
        llano.append(f"{m['ruta']} queda a la vista: lo mueve {m['de_quien']}, que responde por él, y el mantenimiento se lo propone")
    if s.get("mover"):
        # sobre la copia (P68): primero se devuelve lo escrito, en su sitio; después se mueve en la computadora y en la copia
        pasos.append("Después de devolver lo escrito (con todo en «written»), mueve en la computadora, por este orden: "
                     + "; ".join(f"«{m['de']}» a «{m['a']}»" for m in s["mover"])
                     + ". Cada uno solo si su destino no existe en la computadora: con su consola, "
                     "`test -e \"<a>\"` primero y, si existe, no se mueve y se dice; si no, `mkdir -p` de la carpeta de "
                     "destino y `mv -n \"<de>\" \"<a>\"` (nunca copiar y borrar: se pierden el acceso limitado, los enlaces "
                     "y el historial). Sin consola, con el conector de Google Drive: si la carpeta «_ARCHIVO» ya tiene un "
                     "elemento con ese nombre, no se mueve y se dice; si no, se mueve el elemento a «_ARCHIVO» (si no existe, "
                     "se crea). Si un traslado falla o su destino está ocupado, no se repite de otra forma: queda a la vista y "
                     "se dice. Después, `espejo.py mover <copia> <de> <a>` solo por cada uno que se movió.")
    for a in s.get("ajenos") or []:
        h = (a.get("hora") or "")[11:16]
        llano.append(f"alguien más escribió {a['ruta']} {'mientras cerrábamos' if a.get('durante') else 'a las ' + h}; sumé lo de hoy encima"
                     if a.get("durante") or not con_listado else f"alguien más escribió {a['ruta']} a las {h}, mientras trabajábamos")
    for r in s.get("sin_nombrar") or []:
        llano.append(f"{r} lo devolvió esta sesión y la entrada no lo nombra en «Escribió:»" if con_listado
                     else f"{r} cambió desde que abrimos y no lo escribió esta sesión")
    for d in s.get("ya_estaban") or []:
        if not d.get("esta_sesion"):   # lo que escribió esta misma sesión es lo normal: no se dice
            llano.append(f"la decisión «{d['titulo']}» ya estaba registrada ({d['id']}); no la escribí otra vez")
    pendientes = [(k, txt) for k, txt in (("distintas", "una decisión con la misma cabecera que una ya registrada y otro texto, que no se escribió: se pregunta si es la misma (y entonces no se hace nada), otra decisión (va con otro título) o una corrección (va con su «Reemplaza:»)"),
                                          ("sin_match", "un reemplazo que no cuadró"),
                                          ("rechazados", "lo que esta cuenta no puede escribir"), ("fallidos", "un archivo que no se pudo escribir")) if s.get(k)]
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
        if llano:
            pasos.append("Además, en una línea cada uno: " + " · ".join(f"«{x}»" for x in llano) + ".")
        return pasos
    n = 1
    if sin_fechas:
        pasos.append(f"{n}. Primero devuelve los archivos a la computadora, como dice «Back to the folder» de cerrar.md: `espejo.py devolver` y device_commit_files; si uno vuelve por mtime-drift, otra persona lo cambió: se trae, se registra y se toma un listado nuevo; con sesiones.md o decisiones.md, que solo crecen, se repite cerrar.py con lo que toca a ese archivo (una entrada que ya está no se repite); con proyecto.md o area.md, nunca con el estatus de antes: se dice en una línea qué cambió (su Estatus, sus pasos), el Estatus se reescribe sobre lo nuevo y se enseña antes de escribirlo. Solo con todos en «written» sigue lo de abajo."); n += 1
    for k, txt in pendientes:
        pasos.append(f"{n}. Hay «{k}» ({txt}): se resuelve como dice cerrar.md, repitiendo la llamada solo con eso y con el --abierto de la apertura (como todas las de la sesión; otro valor haría pasar lo de esta sesión por ajeno). Esa llamada no vuelve a pedir la marca (no lleva la entrada): la marca de abajo se escribe una vez, después de resolverlo."); n += 1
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
