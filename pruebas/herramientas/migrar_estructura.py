#!/usr/bin/env python3
# Not part of the plugin since 2.0.0 (P53): every root is up to date. It stays here only to build the tests' roots
# from the invented root of pruebas/tablero/raiz, which keeps the forms before 1.22.
"""Migra una raíz del método a la estructura de la 1.22, en lo que escribe la cuenta (skill session).

Uso: migrar_estructura.py <raiz> --cuenta <correo> [--plan] [--plugin X.Y.Z] [--nombre "Nombre Apellido"] [--sin-consola]
                           [--personas [--nombres "correo=Nombre Apellido,correo=?"] [--listado <archivo>]]

Con --personas (1.26) pasa además las personas a «Quién es quién» (sección «las personas», abajo en el código, y migracion.md, «Las
personas»): el responsable de contexto, guia.md con todas las áreas que lee; cada responsable, sus area.md, cuando guia.md
ya tiene el registro. Nadie pierde escritura: si alguien la perdería, no se migra guia.md y «personas.no_se_migra» dice qué y
dónde; una cuenta sin nombre conocido va en «personas.faltan_nombres» y se repite con --nombres («correo=?» la deja «? ·
correo»). «personas.atrasados» dice quién cerró sesión en 60 días con un plugin anterior. guia.md migrado lleva la sección
«Versión mínima del plugin» con la de la estructura (hoy 1.26.8), y si guia.md ya tenía el registro sin ella, se añade. Sin consola, --listado es
el archivo con las rutas de todos los proyecto.md de la raíz (de device_list_dir): sin todos en la copia, no se migra
guia.md. Como cerrar.py, por debajo de la versión mínima de la raíz no escribe nada y sale con 6.

Lo ofrece la apertura cuando abrir.py dice «ESTRUCTURA: ANTERIOR»; con el sí de la persona se corre una vez, sin --plan.
Con --plan no escribe nada y dice qué haría. Toca las áreas de las que la cuenta es responsable (la celda Cuenta de
guia.md, antes de «colabora:»); si es la del responsable de contexto, además guia.md y todas las demás áreas con carpeta,
restringidas incluidas (desde la 1.22.1: es quien administra la carpeta y su dueño en Drive, y así una raíz no queda a
medias por un responsable que no abre sesión), con la entrada de la bitácora de esos proyectos diciendo por quién. Lo
que no migra (un área sin carpeta) va a «pendientes» con su motivo. Cualquier otra cuenta deja las
áreas ajenas para su responsable, y una raíz mezclada funciona porque scripts y skills leen los dos nombres durante la 1.22.
Sin consola (la carpeta no está montada en la computadora) se corre en el contenedor sobre la copia que arma «espejo.py
migracion», con --sin-consola (la entrada de la bitácora lleva la marca), y lo que cambia se devuelve con espejo.py;
los renombrados de archivo los hace después el conector de Drive (skill session, migracion.md).

Lo que renombra (contrato, escribir.md, secciones 2, 3, 4 y 5), sin perder nada:
  guia.md       en la primera tabla de «## Áreas», la columna «Dueño» pasa a «Responsable» y se añade «Acceso»
                («Restringida» o «Abierta», por lo que dice «Quién la lee»). La celda «Quién la lee» se deja como está,
                también si empieza por «Restringida:», para que un plugin 1.21 siga viendo el área restringida mientras
                dure la 1.22; los lectores 1.22 ya la limpian. «enlaces.md» pasa a «inventario.md».
  area.md       «Panorama» y «Prioridades ahora» se juntan en «Estatus» (la fecha y la primera frase del Panorama en
                negrita, el resto detrás, las prioridades debajo de «Siguiente» y una línea por proyecto activo con la
                frase de su Estatus); si ya había un «Estatus» al lado, se queda el más reciente por fecha, las
                prioridades que falten se añaden a «Siguiente» y el otro bloque va a taller/estatus-anterior.md; «Dueño:»
                pasa a «Responsable:» en «Quién participa»; la línea de un entregable vigente se toma de su aportacion si
                la tiene; las secciones van en el orden de la 1.22 (Estatus, Qué es, Proyectos, Quién participa).
  proyecto.md   «En corto» pasa a «Estatus»; con un «Estatus» ya al lado, se queda el más reciente y el otro va al
                taller; sin «En corto», el Estatus nace con la fecha de `actualizado` y la primera frase de «Estado
                actual» en negrita; un proyecto cerrado lleva en su Estatus «Proyecto terminado el …» y cómo acabó.
                «Terminado significa» se suma a «Objetivo»; «Sí:» y «No:» de Alcance pasan a «Entra:» y «No entra:»;
                «Dueño:» pasa a «Responsable:» y sale «Consumen esto:», en «Quién participa»; «Estado actual» sale
                entero a taller/estado-anterior.md (en un proyecto cerrado se queda resumido en el Estatus y no se crea
                archivo); las secciones van en el orden de la 1.22 (Estatus, Objetivo, Alcance, Siguientes pasos, Quién
                participa).
  cabeceras     «afirma:» pasa a «aportacion:» en entregables/ y taller/, y en basado_en «fuentes/enlaces.md» pasa a
                «fuentes/inventario.md»; `actualizado` no se mueve, porque no cambia el contenido.
  archivos      fuentes/enlaces.md y restringido/enlaces.md pasan a inventario.md (si ya existe uno, no se pisa: se dice).
  sesiones.md   una entrada «## AAAA-MM-DD (migracion)» arriba en cada proyecto migrado, de una frase.

Cómo escribe: primero los archivos nuevos del taller y, solo si cada uno quedó escrito, su proyecto.md; la entrada de la
bitácora solo si su proyecto.md quedó escrito, y area.md al final, solo si todos los proyecto.md del área quedaron escritos
(la apertura da un área por migrada por su area.md: un fallo deja la pregunta en pie, y repetir el script lo completa); cada archivo se
relee y se vuelve a transformar en el momento de escribirlo, bajo un cerrojo por archivo, como cerrar.py, para no pisar
un cierre que llegue entre medias. No toca decisiones.md, las entradas ya escritas de sesiones.md, base/ ni lo que hay
dentro de fuentes/ y restringido/ salvo su inventario. La fecha es la del día en la zona horaria de guia.md. Repetirlo
no hace nada. Imprime un JSON compacto con, primero, lo que hay que mirar: «conflictos» (un inventario.md o un
estado-anterior.md que ya existían), «fallidos», «entradas» (los sesiones.md donde dejó su entrada, o la dejaría con
--plan), «resumen» (cuántos archivos por tipo de cambio), «areas», «ajenas» (las de otros responsables que migra el de
contexto), «guia», «pendientes» (las áreas de otras cuentas que no migra, con su motivo), «nuevos»
(los archivos del taller que crea), «renombrados» y, al final, «archivos» (ruta: cambios).
"""
import datetime, hashlib, json, os, pathlib, re, sys, tempfile, time

ESTE_PLUGIN = "1.32.5"   # la versión del plugin de este script: la pone release.sh, y con ella se compara la versión mínima de la raíz (1.26)
EN_USO_MIN = 120   # un proyecto ajeno tocado hace menos se deja: puede estar en sesión en otra computadora

# --- las marcas de la estructura anterior: la misma función en abrir.py; probar_migrar.py comprueba que coinciden ---
def marcas_anteriores(texto, tipo):
    """Qué marcas de la estructura de la 1.21 tiene un area.md («area») o un proyecto.md («proyecto»): las secciones
    viejas, y «Dueño:» o «Consumen esto:» solo dentro de «Quién participa», que es donde la migración las renombra."""
    secs = set(re.findall(r"^## (.+?)\s*$", texto or "", re.M))
    viejas = {"area": ("Panorama", "Prioridades ahora"), "proyecto": ("En corto", "Estado actual", "Terminado significa")}[tipo]
    out = [x for x in viejas if x in secs]
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", texto or "", re.M | re.S)
    q = m.group(1) if m else ""
    if re.search(r"^\s*[-*]?\s*\**\s*Due[ñn][oa]\s*\**\s*:", q, re.M):
        out.append("Dueño")
    if tipo == "proyecto" and re.search(r"^\s*[-*]?\s*\**\s*Consumen esto\s*\**\s*:", q, re.M):
        out.append("Consumen esto")
    return out
ARCHIVOS_ANTERIORES = ("fuentes/enlaces.md", "restringido/enlaces.md")

# --- quién escribe: «Quién es quién» y la tabla de áreas de guia.md, y la línea «Colabora:» de un proyecto ---
# Desde el paso 0 de la versión alojada vive en un solo sitio, el paquete context_core (packages/context-core del repo),
# que packages/context-core/inline.py mete aquí, ya en el repo y comprobado con --check, para que el script siga corriendo
# descargado suelto: la misma copia en los ocho scripts que lo usan. Con ella vienen también la regla de lo restringido
# (la celda «Quién la lee» y la fila entera de la tabla de áreas, una sola para la sesión, el tablero, los permisos y la
# migración desde la 1.25.3), el primer párrafo de guia.md y los registros con sus archivados; se importa
# solo lo que este script usa. context_core/compat.py devuelve lo mismo que las copias de la 1.25.1
# (packages/context-core/tests/test_compat.py y test_access.py).
# --- context_core: generated by packages/context-core/inline.py from packages/context-core/context_core; do not edit by hand ---
def _context_core():
    import sys as _s, types as _t
    _fp = {
    'language': '9e900919e12e7a17d2eef48ac8da0f72ea4a20ed11a31f1268ea2dfcfaecad64',
    'records': '074bd7a0994a2cdf904cfa82827c7f26b226caff14317513a01d1a2af6a34def',
    'rules': '11b5a591b02632ccf7f2fd2df551f16305ee58245e86f15e847f357e241ade45',
    'compat': '2d7b357ba25bef9e78c5ab08b995b5bbe0f86c6a504bbb84bf1739e16c4a8dab',
    'minimum': '6f201e7a41557d8fa840f17df7d3d239dbd1c9b926b179488ac6cce399246630',
    }
    _pkg, _todo = _s.modules.get("context_core"), list(_fp)
    if _pkg is not None:
        # already loaded (another script's region, or the installed package): only if it is this same code
        import hashlib as _h, importlib as _i
        _todo = []
        for _n in _fp:
            _m = _s.modules.get("context_core." + _n)
            if _m is None and getattr(_pkg, "__path__", None):
                _m = _i.import_module("context_core." + _n)
            if _m is None:
                _todo.append(_n); continue
            _got = getattr(_m, "__fingerprint__", None)
            if _got is None and getattr(_m, "__file__", None):
                with open(_m.__file__, encoding="utf-8") as _f:
                    _got = _h.sha256(_f.read().encode("utf-8")).hexdigest()
            if _got != _fp[_n]:
                raise ImportError("context_core." + _n + " is already loaded in this process from another version of the package"
                                  " than the one inlined in " + str(globals().get("__file__") or _s.argv[0]) + ": run each in its own process")
        if not _todo:
            return
    else:
        _pkg = _t.ModuleType("context_core"); _pkg.__path__ = []; _s.modules["context_core"] = _pkg
    _src = {
    'language': (
        '"""Language packs: how one language spells the method in the files.\n'
        '\n'
        'The record model has no language; a pack says how a root in that language names its reserved folders and files, its\n'
        'sections, the fields of its registers and the keys of its headers. A root has one language, chosen when it is set up and\n'
        "by default its owner's (decision of 2026-11-05: reserved names follow the root's language and existing roots keep their\n"
        'Spanish names). Spanish is the first and only complete pack; English comes with the language packs after area types.\n'
        '\n'
        'The words that decide what is restricted are here (review of 1.25.2, finding 9): the column names of the area table, the\n'
        'words of \xabAcceso\xbb and \xabQui\xe9n la lee\xbb, and the word that marks a project line, so a root in another language with its\n'
        'restricted area reads restricted. Not here yet, and still spelled inside `rules.py`: the fields of \xabQui\xe9n es qui\xe9n\xbb and\n'
        'the markers of the first paragraph of guia.md.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'from dataclasses import dataclass, field\n'
        'from typing import Optional\n'
        '\n'
        '__all__ = ["Pack", "ES", "PACKS", "pack"]\n'
        '\n'
        '\n'
        '@dataclass(frozen=True)\n'
        'class Pack:\n'
        '    code: str\n'
        '    # reserved folders and files\n'
        '    guide: str\n'
        '    method: str\n'
        '    area_file: str\n'
        '    project_file: str\n'
        '    decisions_file: str\n'
        '    sessions_file: str\n'
        '    base: str\n'
        '    premises_file: str\n'
        '    deliverables: str\n'
        '    workshop: str\n'
        '    sources: str\n'
        '    restricted: str\n'
        '    # sections, as their \xab## \xbb heading\n'
        '    status: str\n'
        '    status_legacy_project: tuple\n'
        '    status_legacy_area: tuple\n'
        '    priorities_legacy: str\n'
        '    steps: str\n'
        '    who: str\n'
        '    objective: str\n'
        '    done_means: str\n'
        '    scope: str\n'
        '    what: str\n'
        '    projects: str\n'
        '    areas: str\n'
        '    # the lines of \xabQui\xe9n participa\xbb and of guia.md\n'
        '    responsible_labels: tuple\n'
        '    consumers_label: str\n'
        '    context_owner_label: str\n'
        '    administrator_label: str\n'
        '    # what decides restricted (rules.area_is_restricted, rules.is_restricted_cell, rules.starts_restricted), as regular\n'
        '    # expressions matched case-insensitively. Area table columns: lowercase header text without \xab*_`\xbb, as written\n'
        '    area_columns: dict            # responsible, account, readers, access, what -> tuple of header names\n'
        '    people_columns: dict          # responsible, account, collaborates -> tuple of header names, as heading_key() leaves them\n'
        '    restricted_lead: str          # the word at the start of \xabAcceso\xbb or \xabQui\xe9n la lee\xbb that makes the area restricted\n'
        '    open_lead: str                # the word at the start of \xabAcceso\xbb that makes it open\n'
        '    restricted_inline: str        # the same word on its own elsewhere in \xabQui\xe9n la lee\xbb (\xabDirecci\xf3n (restringida)\xbb)\n'
        '    restricted_stem: str          # what a negation must precede to cancel restricted_inline\n'
        '    restricted_negations: tuple   # \xabnunca restringida\xbb, \xabantes restringida\xbb\n'
        "    restricted_line: str          # the word at the start of a project's index line (after its name) that makes it restricted\n"
        '    # Estatus bullets, as heading_key() leaves them\n'
        '    status_fields: dict = field(default_factory=dict)\n'
        '    finished_marker: str = ""\n'
        '    # decisiones.md: (lowercase prefix, record field)\n'
        '    decision_fields: tuple = ()\n'
        '    pending_confirmation: str = ""\n'
        '    challenge_title: str = ""\n'
        '    # sesiones.md\n'
        '    session_wrote: tuple = ()\n'
        '    session_published: tuple = ()\n'
        '    session_topic: tuple = ()\n'
        '    session_progress: tuple = ()\n'
        '    session_pending: tuple = ()\n'
        '    session_by: tuple = ()\n'
        '    # header keys\n'
        '    key_state: str = ""\n'
        '    key_updated: str = ""\n'
        '    key_based_on: str = ""\n'
        '    key_replaced_by: str = ""\n'
        '    key_contribution: tuple = ()\n'
        '    # how a writer spells what it writes (context_core.write): one canonical form per field, where reading accepts several\n'
        '    write_session: dict = field(default_factory=dict)     # topic, progress, wrote, published, by\n'
        '    write_decision: dict = field(default_factory=dict)    # decided_by, raised_by, why, discarded, challenges, responds_to, replaces, affects\n'
        '    write_status: dict = field(default_factory=dict)      # completed, next, to_decide, concern\n'
        '    writers: dict = field(default_factory=dict)           # plugin, server: the word before the version in \xabSesi\xf3n de\xbb\n'
        '    # guia.md: the section that declares the oldest plugin that may write in the root (1.26)\n'
        '    minimum_plugin: str = ""\n'
        '    # sesiones.md entries that are not sessions: \xab## AAAA-MM-DD (tarea)\xbb and the like. They tell what happened, and no\n'
        '    # reader counts them as a session (escribir.md, section 8). The last one is the maintenance trace (1.26.8), whose\n'
        '    # entry names what it fixed, the instant of the last real close and its own\n'
        '    non_session_tags: tuple = ()\n'
        '    maintenance_tag: str = ""\n'
        '    session_fixed: tuple = ()\n'
        '    session_last_close: tuple = ()                       # \xab\xdaltimo cierre:\xbb, the instant of the last real close\n'
        '    session_written: tuple = ()                          # \xabEscrita:\xbb, the instant the maintenance entry was written\n'
        '\n'
        '\n'
        'ES = Pack(\n'
        '    code="es",\n'
        '    guide="guia.md", method="metodo.md", area_file="area.md", project_file="proyecto.md",\n'
        '    decisions_file="decisiones.md", sessions_file="sesiones.md", base="base", premises_file="premisas.md",\n'
        '    deliverables="entregables", workshop="taller", sources="fuentes", restricted="restringido",\n'
        '    status="Estatus", status_legacy_project=("Estado actual", "En corto"), status_legacy_area=("Panorama",),\n'
        '    priorities_legacy="Prioridades ahora", steps="Siguientes pasos", who="Qui\xe9n participa", objective="Objetivo",\n'
        '    done_means="Terminado significa", scope="Alcance", what="Qu\xe9 es", projects="Proyectos", areas="\xc1reas",\n'
        '    responsible_labels=("responsable", "due\xf1o", "dueno", "due\xf1a"), consumers_label="consumen esto",\n'
        '    context_owner_label="Contexto com\xfan", administrator_label=r"Administra la carpeta(?: compartida)?(?: y pone o quita los accesos)?",\n'
        '    area_columns={"responsible": ("responsable", "due\xf1o", "dueno"), "account": ("cuenta", "colabora"),\n'
        '                  "readers": ("qui\xe9n la lee", "quien la lee"), "access": ("acceso",), "what": ("qu\xe9 es", "que es")},\n'
        '    people_columns={"responsible": ("responsable", "dueno", "duena"), "account": ("cuenta", "cuentas"),\n'
        '                    "collaborates": ("colabora", "colaboran", "colaboradores", "colaboradoras")},\n'
        '    restricted_lead=r"restringid[oa]s?", open_lead=r"abiert[oa]s?", restricted_inline=r"restringidas?",\n'
        '    restricted_stem="restringid", restricted_negations=("nada", "no", "nunca", "sin", "antes"),\n'
        '    restricted_line=r"restringid[oa]",\n'
        '    status_fields={"se completo": "completed", "siguiente": "next", "falta decidir": "to_decide", "preocupa": "concern"},\n'
        '    finished_marker="Proyecto terminado el",\n'
        '    decision_fields=(("decidi\xf3:", "decided_by"), ("decidio:", "decided_by"), ("por qu\xe9:", "why"), ("por que:", "why"),\n'
        '                     ("descartamos:", "discarded"), ("descartado:", "discarded"), ("afecta a:", "affects"),\n'
        '                     ("plante\xf3:", "raised_by"), ("planteo:", "raised_by"), ("cuestiona a:", "challenges"),\n'
        '                     ("responde a:", "responds_to"), ("reemplaza:", "replaces"), ("reemplaza a:", "replaces")),\n'
        '    pending_confirmation=r"\\(pendiente de confirma(r|ci\xf3n)\\)", challenge_title="cuestionamiento",\n'
        '    session_wrote=("escribi\xf3", "escribio"), session_published=("public\xf3", "publico"),\n'
        '    session_topic=("trabajamos en:", "tema:"), session_progress=("avances:",), session_pending=("pendiente:",),\n'
        '    session_by=("sesi\xf3n de:", "sesion de:"),\n'
        '    key_state="estado", key_updated="actualizado", key_based_on="basado_en", key_replaced_by="reemplazado_por",\n'
        '    key_contribution=("aportacion", "afirma"),\n'
        '    write_session={"topic": "Tema", "progress": "Avances", "wrote": "Escribi\xf3", "published": "Public\xf3", "by": "Sesi\xf3n de",\n'
        '                   "fixed": "Arregl\xf3", "last_close": "\xdaltimo cierre", "written": "Escrita"},\n'
        '    write_decision={"decided_by": "Decidi\xf3", "raised_by": "Plante\xf3", "why": "Por qu\xe9", "discarded": "Descartado",\n'
        '                    "challenges": "Cuestiona a", "responds_to": "Responde a", "replaces": "Reemplaza", "affects": "Afecta a"},\n'
        '    write_status={"completed": "Se complet\xf3", "next": "Siguiente", "to_decide": "Falta decidir", "concern": "Preocupa"},\n'
        '    writers={"plugin": "plugin", "server": "servidor"},\n'
        '    minimum_plugin="Versi\xf3n m\xednima del plugin",\n'
        '    non_session_tags=("tarea", "tablero", "migracion", "mantenimiento"), maintenance_tag="mantenimiento",\n'
        '    session_fixed=("arregl\xf3:", "arreglo:"), session_last_close=("\xfaltimo cierre:", "ultimo cierre:"), session_written=("escrita:",),\n'
        ')\n'
        '\n'
        'PACKS = {"es": ES}\n'
        '\n'
        '\n'
        'def pack(code: Optional[str]) -> Pack:\n'
        '    """The pack for a language code; Spanish when no code is given. A code with no pack is an error, not Spanish:\n'
        '    reading an English root with Spanish names would find nothing and look empty."""\n'
        '    c = (code or "es").lower()\n'
        '    if c not in PACKS:\n'
        '        raise ValueError(f"no language pack for {code!r} (have: {\', \'.join(sorted(PACKS))})")\n'
        '    return PACKS[c]\n'
    ),
    'records': (
        '"""The record model: what a Memoria root is made of, as types.\n'
        '\n'
        'Written down from what `generar_vista.py`, `abrir.py` and `cerrar.py` read today (hosted-stack.md, \xabTwo constraints to\n'
        'design in step 0\xbb). Every field says which file and which key or section it comes from, so a caller never needs the\n'
        'file to know what a record means. A record is what the method knows, not how a file spells it: the legacy spellings\n'
        '(1.21 \xabDue\xf1o\xbb, \xabEstado actual\xbb, \xabPrioridades ahora\xbb; 1.22 \xabCuenta\xbb column) land in the same fields as the current ones.\n'
        '\n'
        'Nothing here reads or writes: `parse` builds records from text and `load` from a root.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'from dataclasses import dataclass, field\n'
        'from typing import Optional\n'
        '\n'
        '__all__ = [\n'
        '    "Person", "PeopleRegistry", "AreaRow", "Premise", "Status", "DecisionRef", "Decision", "SessionEntry", "Step",\n'
        '    "Deliverable", "WorkshopFile", "IndexEntry", "Project", "Area", "Root",\n'
        ']\n'
        '\n'
        '\n'
        '# \u2500\u2500 people \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '@dataclass\n'
        'class Person:\n'
        '    """One line of \xabQui\xe9n es qui\xe9n\xbb in guia.md (1.25): \xab- Name \xb7 account \xb7 field \xb7 field\xbb."""\n'
        '    name: str                                   # "?" for an account that has no name yet\n'
        '    accounts: set[str] = field(default_factory=set)        # Claude accounts (a bare email, or \xabcuentas: a@, b@\xbb)\n'
        '    drive_accounts: set[str] = field(default_factory=set)  # \xaben Drive: x@\xbb\n'
        '    no_account: bool = False                    # \xabsin cuenta\xbb\n'
        '    unconfirmed: bool = False                   # \xabsin confirmar\xbb\n'
        '    aliases: list[str] = field(default_factory=list)       # \xabtambi\xe9n: Other Spelling\xbb\n'
        '    organization: str = ""                      # \xabde: Organization\xbb\n'
        '    left_on: str = ""                           # \xabbaja AAAA-MM-DD\xbb ("s\xed" when the date is missing); a person who left does not write\n'
        '    shared_with: str = ""                       # \xabcompartida con: Name\xbb\n'
        '    registered_by: str = ""                     # \xabregistra: Name\xbb\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class PeopleRegistry:\n'
        '    """\xabQui\xe9n es qui\xe9n\xbb. A name or an account on two lines belongs to nobody: it is dropped from the lookups."""\n'
        '    declared: bool = False                      # the section exists (roots before 1.25 have accounts in the area table)\n'
        '    people: list[Person] = field(default_factory=list)\n'
        '    by_name: dict[str, Person] = field(default_factory=dict)     # key: parse.name_key(name)\n'
        '    by_account: dict[str, Person] = field(default_factory=dict)  # key: lowercased email\n'
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class AreaRow:\n'
        '    """One row of the \xab\xc1reas\xbb table of guia.md: who answers for the area and who reads it."""\n'
        '    slug: str                                   # folder name, without the slash\n'
        '    what: str                                   # \xabQu\xe9 es\xbb\n'
        '    responsible: str                            # \xabResponsable\xbb (1.22+) or \xabDue\xf1o\xbb (1.21), as written\n'
        '    responsible_accounts: set[str] = field(default_factory=set)   # 1.21/1.22: the email before \xabcolabora:\xbb; 1.25: from the registry\n'
        '    collaborators: list[str] = field(default_factory=list)        # 1.25 \xabColabora\xbb names; earlier, emails after \xabcolabora:\xbb\n'
        '    collaborator_accounts: set[str] = field(default_factory=set)\n'
        '    readers: str = ""                           # \xabQui\xe9n la lee\xbb, as written\n'
        '    access: str = ""                            # \xabAcceso\xbb (1.22+): \xabAbierta\xbb / \xabRestringida\xbb; empty before 1.22\n'
        "    restricted: bool = False                    # decided by the method's rule, fail closed (parse.area_is_restricted)\n"
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Premise:\n'
        '    """One line of base/premisas.md: \xab- P1 \xb7 text \xb7 Confirm\xf3: Name \xb7 AAAA-MM-DD \xb7 Reemplaza P0\xbb."""\n'
        '    id: str                                     # "P1"\n'
        '    text: str\n'
        '    line: str                                   # the whole line, as the opening prints it\n'
        '    confirmed_by: str = ""\n'
        '    date: str = ""\n'
        '    replaces: Optional[str] = None\n'
        '\n'
        '\n'
        '# \u2500\u2500 project parts \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '@dataclass\n'
        'class Status:\n'
        '    """The \xabEstatus\xbb section of proyecto.md or area.md (1.22+), or what stands for it in older roots.\n'
        '\n'
        '    Current form:  \xabAAAA-MM-DD \xb7 **headline**\xbb then bullets \xabSe complet\xf3:\xbb, \xabSiguiente:\xbb, \xabFalta decidir:\xbb, \xabPreocupa:\xbb.\n'
        '    Legacy forms keep the whole text in `text` and leave the bullets empty: \xabEstado actual\xbb / \xabEn corto\xbb (projects,\n'
        '    1.21), \xabPanorama\xbb (areas, 1.21)."""\n'
        '    source: str                                 # the section it came from: "Estatus", "Estado actual", "En corto", "Panorama"\n'
        '    text: str                                   # the section as written\n'
        '    date: str = ""\n'
        '    headline: str = ""\n'
        '    completed: str = ""                         # \xabSe complet\xf3\xbb\n'
        '    next: list[str] = field(default_factory=list)   # \xabSiguiente\xbb, with its sub-bullets; for an area these are its priorities\n'
        '    to_decide: str = ""                         # \xabFalta decidir\xbb\n'
        '    concern: str = ""                           # \xabPreocupa\xbb\n'
        '    finished_on: str = ""                       # \xabProyecto terminado el AAAA-MM-DD\xbb: the project is closed\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class DecisionRef:\n'
        '    """A pointer to a decision or a premise, as \xabResponde a\xbb, \xabCuestiona a\xbb and \xabReemplaza\xbb write it."""\n'
        '    project: Optional[str]                      # "area--project", "premisa", or None when the text names no identifier\n'
        '    id: Optional[str]                           # "2026-10-15-2", "P3"\n'
        '    text: str                                   # as written\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Decision:\n'
        '    """One entry of decisiones.md: \xab## AAAA-MM-DD \xb7 title\xbb and its fields. Entries are never edited once written."""\n'
        '    id: str                                     # the date, plus -2, -3\u2026 counting from the oldest entry of that day; "" without a valid date\n'
        '    date: str\n'
        '    title: str\n'
        '    decided_by: str = ""                        # \xabDecidi\xf3\xbb\n'
        '    why: str = ""                               # \xabPor qu\xe9\xbb\n'
        '    discarded: str = ""                         # \xabDescartado\xbb / \xabDescartamos\xbb\n'
        '    affects: str = ""                           # \xabAfecta a\xbb, as written (paths and projects separated by \xab\xb7\xbb)\n'
        '    raised_by: str = ""                         # \xabPlante\xf3\xbb (challenges)\n'
        '    challenges: Optional[DecisionRef] = None    # \xabCuestiona a\xbb\n'
        '    responds_to: Optional[DecisionRef] = None   # \xabResponde a\xbb\n'
        '    replaces: Optional[DecisionRef] = None      # \xabReemplaza\xbb\n'
        '    pending_confirmation: bool = False          # \xabDecidi\xf3: Name (pendiente de confirmar)\xbb\n'
        '    kind: str = "decision"                      # "decision" or "challenge" (a \xabCuestiona a\xbb or a title \xabCuestionamiento: \u2026\xbb)\n'
        '    archived: bool = False                      # it comes from decisiones-AAAA.md, not the live file\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class SessionEntry:\n'
        '    """One entry of sesiones.md: \xab## AAAA-MM-DD\xbb and its fields."""\n'
        '    n: int                                      # position counting from the oldest entry: stable when entries are added on top\n'
        '    date: str\n'
        '    title: str                                  # the heading as written (sessions of the same day share it)\n'
        '    topic: str = ""                             # \xabTema\xbb / \xabTrabajamos en\xbb\n'
        '    progress: str = ""                          # \xabAvances\xbb\n'
        '    pending: str = ""                           # \xabPendiente\xbb (older roots)\n'
        '    by: str = ""                                # \xabSesi\xf3n de\xbb, without the plugin version\n'
        '    plugin_version: str = ""                    # \xab\xb7 plugin 1.25.1\xbb\n'
        '    server_version: str = ""                    # \xab\xb7 servidor 0.0.2\xbb: the entry was written by the hosted server\n'
        '    wrote: list[str] = field(default_factory=list)       # \xabEscribi\xf3\xbb, paths inside the project (restricted ones dropped)\n'
        '    published: list[str] = field(default_factory=list)   # \xabPublic\xf3\xbb\n'
        '    archived: bool = False\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Step:\n'
        '    """One bullet of \xabSiguientes pasos\xbb. The method writes owner and size in the text; the record keeps the text whole\n'
        '    and the dates it names, which is what the board and the close read."""\n'
        '    text: str\n'
        '    dates: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Deliverable:\n'
        '    """A file in the project\'s entregables/. Its header for .md files; for other formats only the name and the area index."""\n'
        '    file: str                                   # "hosted-path.md"\n'
        '    name: str                                   # stem\n'
        '    format: str                                 # extension without the dot\n'
        '    title: Optional[str] = None                 # the H1\n'
        '    state: Optional[str] = None                 # \xabestado\xbb: borrador, vigente, reemplazado\u2026\n'
        '    updated: Optional[str] = None               # \xabactualizado\xbb, else the date of its line in the area index\n'
        '    based_on: list[str] = field(default_factory=list)     # \xabbasado_en\xbb, paths from the root\n'
        '    replaced_by: Optional[str] = None           # \xabreemplazado_por\xbb\n'
        '    contribution: Optional[str] = None          # \xabaportacion\xbb (1.22+; \xabafirma\xbb before): one line on what it holds\n'
        '    description: str = ""                       # its line in the area\'s \xabProyectos\xbb index\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class WorkshopFile:\n'
        '    """A file in taller/. Workshop is never shown as current; the record holds only what the board lists."""\n'
        '    path: str                                   # relative to taller/\n'
        '    title: Optional[str] = None\n'
        '    updated: Optional[str] = None\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class IndexEntry:\n'
        '    """A project line of the \xabProyectos\xbb block of area.md, with its deliverable sub-lines."""\n'
        '    slug: str\n'
        '    description: str\n'
        '    restricted: bool = False                    # the description starts with \xabrestringido\xbb\n'
        '    deliverables: dict[str, dict] = field(default_factory=dict)   # stem -> {"description", "updated"}\n'
        '    notes: list[str] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Project:\n'
        '    """A project folder: proyecto.md, decisiones.md, sesiones.md, entregables/, taller/, fuentes/, restringido/."""\n'
        '    area: str\n'
        '    slug: str\n'
        '    restricted: bool = False                    # restricted projects keep only their index line: nothing inside is read\n'
        '    state: Optional[str] = None                 # proyecto.md \xabestado\xbb\n'
        '    updated: Optional[str] = None               # proyecto.md \xabactualizado\xbb\n'
        '    title: str = ""\n'
        '    objective: str = ""                         # \xabObjetivo\xbb\n'
        '    done_means: str = ""                        # \xabTerminado significa\xbb (older roots)\n'
        '    scope: str = ""                             # \xabAlcance\xbb\n'
        '    status: Optional[Status] = None\n'
        '    steps: list[Step] = field(default_factory=list)       # \xabSiguientes pasos\xbb\n'
        '    responsible: str = ""                       # \xabQui\xe9n participa\xbb: \xabResponsable:\xbb (1.22+) or \xabDue\xf1o:\xbb (1.21)\n'
        '    collaborators: list[str] = field(default_factory=list)   # \xabColabora:\xbb names (1.25) or \xabName (email)\xbb (1.22)\n'
        '    consumers: str = ""                         # \xabConsumen esto:\xbb (older roots)\n'
        '    decisions: list[Decision] = field(default_factory=list)  # newest first\n'
        '    sessions: list[SessionEntry] = field(default_factory=list)  # newest first\n'
        '    deliverables: list[Deliverable] = field(default_factory=list)\n'
        '    workshop: list[WorkshopFile] = field(default_factory=list)\n'
        '    index: Optional[IndexEntry] = None          # its line in area.md, if any\n'
        '    old_responses: list[DecisionRef] = field(default_factory=list)  # \xabResponde a\xbb of decision archives older than last year, not read whole\n'
        '    loaded: frozenset = frozenset()             # which parts load_project read (load.PARTS); empty: only its index line\n'
        '\n'
        '    @property\n'
        '    def key(self) -> str:\n'
        '        """The identifier the board and the queue use: "area--project"."""\n'
        '        return f"{self.area}--{self.slug}"\n'
        '\n'
        '    @property\n'
        '    def closed(self) -> bool:\n'
        '        return bool(self.status and self.status.finished_on)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Area:\n'
        '    """An area folder: area.md and its projects."""\n'
        '    slug: str\n'
        '    row: Optional[AreaRow] = None               # its row in guia.md; None for a folder the table does not name\n'
        '    restricted: bool = False\n'
        '    state: Optional[str] = None\n'
        '    updated: Optional[str] = None\n'
        '    title: str = ""\n'
        '    what: str = ""                              # \xabQu\xe9 es\xbb\n'
        '    status: Optional[Status] = None             # \xabEstatus\xbb (1.22+) or \xabPanorama\xbb\n'
        '    priorities: list[str] = field(default_factory=list)   # \xabSiguiente\xbb of the Estatus, or \xabPrioridades ahora\xbb (1.21)\n'
        '    responsible: str = ""                       # \xabQui\xe9n participa\xbb of area.md\n'
        '    index: dict[str, IndexEntry] = field(default_factory=dict)\n'
        '    projects: list[Project] = field(default_factory=list)\n'
        '\n'
        '\n'
        '@dataclass\n'
        'class Root:\n'
        '    """A whole root: the folder with guia.md and metodo.md at its first level."""\n'
        '    name: str\n'
        '    organization: str = ""                      # what goes before \xab\xb7\xbb in the H1 of guia.md\n'
        '    method_line: str = ""                       # first line of metodo.md: version and fingerprint\n'
        '    method_version: Optional[tuple[int, ...]] = None\n'
        '    method_fingerprint: Optional[str] = None\n'
        '    language: str = "es"                        # the root\'s language pack (language.py)\n'
        '    timezone: str = "America/Mexico_City"       # \xabZona horaria:\xbb of guia.md\n'
        '    context_owner: str = ""                     # \xabContexto com\xfan:\xbb (who answers for guia.md and base/)\n'
        '    administrator: str = ""                     # \xabAdministra la carpeta:\xbb\n'
        '    people: PeopleRegistry = field(default_factory=PeopleRegistry)\n'
        '    area_rows: list[AreaRow] = field(default_factory=list)\n'
        '    areas: list[Area] = field(default_factory=list)\n'
        '    premises: list[Premise] = field(default_factory=list)\n'
        '    warnings: list[str] = field(default_factory=list)\n'
        '\n'
        '    def area(self, slug: str) -> Optional[Area]:\n'
        '        return next((a for a in self.areas if a.slug == slug), None)\n'
        '\n'
        '    def project(self, key: str) -> Optional[Project]:\n'
        '        """By "area/project" or "area--project"."""\n'
        '        a, _, p = key.replace("--", "/").partition("/")\n'
        '        ar = self.area(a)\n'
        '        return next((x for x in ar.projects if x.slug == p), None) if ar else None\n'
        '\n'
        '    @property\n'
        '    def current_premises(self) -> list[Premise]:\n'
        '        replaced = {p.replaces for p in self.premises if p.replaces}\n'
        '        return [p for p in self.premises if p.id not in replaced]\n'
    ),
    'rules': (
        '"""The rules the plugin scripts share: who writes (the people registry, the area table\'s accounts, \xabColabora:\xbb), what is\n'
        "restricted, guia.md's first paragraph and the archived registers. Pure functions: no I/O, no globals, no clock.\n"
        '\n'
        'This is what `compat` reaches, and so what `inline.py` puts inside the scripts; the parsers of the other method files are\n'
        'in `parse`, which imports these and re-exports them. The words that decide restricted come from the language pack\n'
        '(review of 1.25.2, finding 9). `tests/test_compat.py` and `tests/test_access.py` compare these with the 1.25.1 rules\n'
        'frozen in `tests/reference/`.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import datetime\n'
        'import re\n'
        'import unicodedata\n'
        'from typing import Optional\n'
        '\n'
        'from .language import ES, Pack\n'
        'from .records import PeopleRegistry, Person\n'
        '\n'
        'EMAIL = re.compile(r"[\\w.+\'-]+@[\\w-]+(?:\\.[\\w-]+)*")\n'
        '_WORD_COLLABORATES = re.compile(r"\\bco-?labor\\w*\\s*:?", re.I)\n'
        '_LINE_COLLABORATES = re.compile(r"^\\s*[-*]?\\s*\\**\\s*colabora[n]?\\s*\\**\\s*:", re.I)\n'
        '\n'
        '\n'
        '# \u2500\u2500 names \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def name_key(n: str) -> str:\n'
        '    """How two names compare: NFC, lowercase, without bold, quotes or parentheses, spaces joined. An accent counts."""\n'
        '    n = unicodedata.normalize("NFC", n or "").replace("\xa0", " ")\n'
        '    n = re.sub(r"\\s*\\([^)]*\\)", "", re.sub(r"[*_`\xab\xbb\\"]", "", n))\n'
        '    return re.sub(r"\\s+", " ", n).strip(" .,;:").lower()\n'
        '\n'
        '\n'
        'def heading_key(t: str) -> str:\n'
        '    """A heading to compare: without accents (NFC or NFD), case or punctuation."""\n'
        '    t = "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")\n'
        '    return re.sub(r"\\s+", " ", re.sub(r"[^a-z ]", "", t.lower())).strip()\n'
        '\n'
        '\n'
        '# \u2500\u2500 restricted \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def is_restricted_cell(cell: str, lang: Pack = ES) -> bool:\n'
        '    """\xabQui\xe9n la lee\xbb declares the area restricted: the word at the start (\xabRestringida: \u2026\xbb), or \xabrestringida\xbb on its\n'
        '    own elsewhere (\xabDirecci\xf3n (restringida)\xbb) and not negated (\xabnunca restringida\xbb, \xabantes restringida\xbb)."""\n'
        '    c = cell or ""\n'
        '    if re.match(r"^[\\W_]*" + lang.restricted_lead + r"\\b", c, re.I):\n'
        '        return True\n'
        '    return bool(re.search(r"\\b" + lang.restricted_inline + r"\\b", c, re.I)) and not re.search(\n'
        '        r"\\b(?:" + "|".join(lang.restricted_negations) + r")\\s+(?:[^\\s]+\\s+)?" + lang.restricted_stem, c, re.I)\n'
        '\n'
        '\n'
        'def starts_restricted(line: str, lang: Pack = ES) -> bool:\n'
        '    """An index line \xab- `x/` \u2014 restringido: \u2026\xbb marks the project restricted."""\n'
        '    return bool(re.match(r"^[\\W_]*" + lang.restricted_line + r"\\b", line or "", re.I))\n'
        '\n'
        '\n'
        'def access_word(cell: str, lang: Pack = ES) -> Optional[bool]:\n'
        '    """What an \xabAcceso\xbb cell says: True for \xabRestringida\xbb, False for \xabAbierta\xbb, None for anything else (empty, unclear)."""\n'
        '    if re.match(r"^[\\W_]*" + lang.restricted_lead + r"\\b", cell or "", re.I):\n'
        '        return True\n'
        '    if re.match(r"^[\\W_]*" + lang.open_lead + r"\\b", cell or "", re.I):\n'
        '        return False\n'
        '    return None\n'
        '\n'
        '\n'
        'def _area_columns(header: list[str], lang: Pack = ES) -> dict:\n'
        '    n = [re.sub(r"[*_`]", "", x).strip().lower() for x in header]\n'
        '    default = {"responsible": 2, "account": 3, "readers": 4, "access": None, "what": 1}\n'
        '    return {k: next((i for i, x in enumerate(n) if x in names), default[k]) for k, names in lang.area_columns.items()}\n'
        '\n'
        '\n'
        'def area_is_restricted(cells: list[str], header: list[str], lang: Pack = ES) -> bool:\n'
        '    """Whether an area row of guia.md is restricted: the one rule that the opening, the board, the permissions check and the\n'
        '    migration use (verificar.sh reads only the \xabAcceso\xbb word, with access_word) (review of 1.25.2, finding 10). With an \xabAcceso\xbb column (1.22+), its word; otherwise,\n'
        '    or when it is empty or unclear, restricted if the table has a \xabColabora\xbb column (1.25: \xabQui\xe9n la lee\xbb no longer\n'
        '    carries \xabRestringida:\xbb, so it fails closed), and else the \xabQui\xe9n la lee\xbb rule. Same as area_restringida() in the\n'
        '    1.25.1 abrir.py, frozen in tests/reference/acceso_1_25_1.py."""\n'
        '    col = _area_columns(header, lang)\n'
        '    if col["access"] is not None and col["access"] < len(cells):\n'
        '        word = access_word(cells[col["access"]], lang)\n'
        '        if word is not None:\n'
        '            return word\n'
        '    if _people_columns(header, lang)["collaborates"] is not None:\n'
        '        return True\n'
        '    return is_restricted_cell(cells[col["readers"]] if col["readers"] < len(cells) else "", lang)\n'
        '\n'
        '\n'
        '# \u2500\u2500 people \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def people_registry(guia: str) -> PeopleRegistry:\n'
        '    """\xabQui\xe9n es qui\xe9n\xbb of guia.md. Same rules as registro_personas() in the scripts."""\n'
        '    lines, inside, declared = [], False, False\n'
        '    for l in unicodedata.normalize("NFC", guia or "").split("\\n"):\n'
        '        m = re.match(r"^\\s*#{2,3}\\s+(.*?)\\s*$", l)\n'
        '        if m:\n'
        '            inside = heading_key(m.group(1)) == "quien es quien"\n'
        '            declared = declared or inside\n'
        '        elif inside:\n'
        '            lines.append(l)\n'
        '    reg = PeopleRegistry(declared=declared)\n'
        '    two_names, two_accounts = set(), set()\n'
        '    for l in lines:\n'
        '        if not re.match(r"^\\s*[-*]\\s+\\S", l):\n'
        '            continue\n'
        '        fields = [c.strip() for c in re.split(r"\\s+\xb7\\s+", l.strip()[1:].strip()) if c.strip()]\n'
        '        if not fields:\n'
        '            continue\n'
        '        p = Person(name=re.sub(r"\\s*\\([^)]*\\)", "", re.sub(r"[*_`]", "", fields[0])).strip())\n'
        '        if EMAIL.fullmatch(p.name.lower()):\n'
        '            p.accounts.add(p.name.lower()); p.name = "?"\n'
        '        elif EMAIL.search(p.name):\n'
        '            reg.warnings.append(f"\xab{fields[0]}\xbb: el nombre y la cuenta van separados por \xab \xb7 \xbb")\n'
        '        for c in fields[1:]:\n'
        '            cl = c.lower()\n'
        '            if EMAIL.fullmatch(cl):\n'
        '                p.accounts.add(cl)\n'
        '            elif re.search(r"\\bbaja\\b", cl):\n'
        '                p.left_on = (re.search(r"20\\d\\d-\\d\\d-\\d\\d", c) or [""])[0] or "s\xed"\n'
        '            elif re.match(r"^cuentas?\\s*:", cl):\n'
        '                p.accounts |= set(EMAIL.findall(cl))\n'
        '            elif re.match(r"^(en\\s+)?(google\\s+)?drive\\s*:", cl):\n'
        '                p.drive_accounts |= set(EMAIL.findall(cl))\n'
        '            elif re.match(r"^sin\\s+cuenta\\b", cl):\n'
        '                p.no_account = True\n'
        '            elif re.match(r"^sin\\s+confirmar\\b", cl):\n'
        '                p.unconfirmed = True\n'
        '            elif re.match(r"^tambi[e\xe9]n\\s*:", cl):\n'
        '                p.aliases += [a.strip() for a in re.split(r"[,;]", c.split(":", 1)[1]) if a.strip()]\n'
        '            elif re.match(r"^de\\s*:", cl):\n'
        '                p.organization = c.split(":", 1)[1].strip()\n'
        '            elif re.match(r"^compartida\\s+con\\s*:", cl):\n'
        '                p.shared_with = c.split(":", 1)[1].strip()\n'
        '            elif re.match(r"^registra\\s*:", cl):\n'
        '                p.registered_by = c.split(":", 1)[1].strip()\n'
        '            else:\n'
        '                reg.warnings.append(f"\xab{p.name}\xbb: no se entiende \xab{c}\xbb (van un correo, \xabsin cuenta\xbb, \xaben Drive: correo\xbb, \xabtambi\xe9n: nombre\xbb, \xabde: organizaci\xf3n\xbb o \xabbaja AAAA-MM-DD\xbb)")\n'
        '        if p.no_account and p.accounts:\n'
        '            reg.warnings.append(f"\xab{p.name}\xbb dice \xabsin cuenta\xbb y lleva una cuenta: se queda la cuenta")\n'
        '            p.no_account = False\n'
        '        if not p.accounts and not p.no_account and not p.left_on:\n'
        '            reg.warnings.append(f"\xab{p.name}\xbb no lleva ni su cuenta ni \xabsin cuenta\xbb")\n'
        '        reg.people.append(p)\n'
        '        for n in ([p.name] if p.name != "?" else []) + p.aliases:\n'
        '            k = name_key(n)\n'
        '            if k in reg.by_name and reg.by_name[k] is not p:\n'
        '                two_names.add(k)\n'
        '                reg.warnings.append(f"\xab{n}\xbb est\xe1 dos veces: dos personas con el mismo nombre se distinguen con el segundo apellido o una inicial (mientras, ese nombre no es de nadie)")\n'
        '            reg.by_name.setdefault(k, p)\n'
        '        for c in p.accounts:\n'
        '            if c in reg.by_account and reg.by_account[c] is not p:\n'
        '                two_accounts.add(c)\n'
        '                reg.warnings.append(f"la cuenta {c} est\xe1 en dos l\xedneas (\xab{reg.by_account[c].name}\xbb y \xab{p.name}\xbb; mientras, no es de nadie)")\n'
        '            reg.by_account.setdefault(c, p)\n'
        '    for k in two_names:\n'
        '        reg.by_name.pop(k, None)\n'
        '    for c in two_accounts:\n'
        '        reg.by_account.pop(c, None)\n'
        '    return reg\n'
        '\n'
        '\n'
        'def find_person(name_or_account: str, reg: PeopleRegistry) -> Optional[Person]:\n'
        '    t = (name_or_account or "").strip()\n'
        '    if EMAIL.fullmatch(t.lower()):\n'
        '        return reg.by_account.get(t.lower())\n'
        '    return reg.by_name.get(name_key(t))\n'
        '\n'
        '\n'
        'def names_in(text: str, reg: Optional[PeopleRegistry] = None) -> list[str]:\n'
        '    """The names of a cell or line (\xabColabora: Ana Ruiz, Luis Mej\xeda\xbb), split by \xab,\xbb or \xab;\xbb, and by \xab y \xbb / \xab e \xbb only\n'
        '    when the whole piece is not a registered name."""\n'
        '    reg = reg or PeopleRegistry()\n'
        '    t = re.sub(r"^\\s*[-*]?\\s*\\**\\s*(?:colabora[n]?|lo leen?|responsable)\\s*\\**\\s*:\\s*\\**", "", text or "", flags=re.I)\n'
        '    t = re.sub(r"\\s*\\([^)]*\\)", "", t)\n'
        '    out: list[str] = []\n'
        '    for piece in re.split(r"[,;]", t):\n'
        '        piece = piece.strip(" .*")\n'
        '        if not piece or piece.lower() in ("\u2014", "-", "nadie", "ninguno", "ninguna"):\n'
        '            continue\n'
        '        if find_person(piece, reg) is not None or not re.search(r"\\s(?:y|e)\\s", piece):\n'
        '            out.append(piece)\n'
        '        else:\n'
        '            out += [x.strip(" .*") for x in re.split(r"\\s+(?:y|e)\\s+", piece) if x.strip(" .*")]\n'
        '    return out\n'
        '\n'
        '\n'
        'def accounts_of_names(text: str, reg: PeopleRegistry) -> tuple[set[str], list[str]]:\n'
        '    out, missing = set(), []\n'
        '    for n in names_in(text, reg):\n'
        '        p = find_person(n, reg)\n'
        '        if p is None:\n'
        '            missing.append(n)\n'
        '        elif not p.left_on:\n'
        '            out |= p.accounts\n'
        '    return out, missing\n'
        '\n'
        '\n'
        'def account_cell(cell: str) -> tuple[set[str], set[str], Optional[str]]:\n'
        '    """(responsible, collaborators, warning) of a \xabCuenta\xbb cell \xabresp@x \xb7 colabora: a@x, b@x\xbb (up to 1.24). Fails closed."""\n'
        '    text = (cell or "").lower()\n'
        '    parts = _WORD_COLLABORATES.split(text, maxsplit=1)\n'
        '    before = set(EMAIL.findall(parts[0]))\n'
        '    after = set(EMAIL.findall(parts[1])) if len(parts) > 1 else set()\n'
        '    warning = None\n'
        '    if len(before) > 1:\n'
        '        warning = "m\xe1s de un correo antes de \xabcolabora:\xbb; nadie es responsable hasta que se corrija"\n'
        '        before = set()\n'
        '    elif not before:\n'
        '        warning = "sin el correo del responsable"\n'
        '    elif len(parts) > 1 and not re.search(r"\\bcolabora\\s*:", text):\n'
        '        warning = "la palabra para quien colabora va escrita \xabcolabora:\xbb"\n'
        '    return before, after, warning\n'
        '\n'
        '\n'
        'def _people_columns(header: list[str], lang: Pack = ES) -> dict:\n'
        '    n = [heading_key(x) for x in header]\n'
        '    return {k: next((i for i, x in enumerate(n) if x in names), None) for k, names in lang.people_columns.items()}\n'
        '\n'
        '\n'
        'def row_accounts(header: list[str], cells: list[str], reg: PeopleRegistry) -> tuple[set[str], set[str], Optional[str]]:\n'
        '    """(responsible, collaborators, warning) of an area row: from the \xabCuenta\xbb emails up to 1.24, from the \xabColabora\xbb\n'
        '    names and the registry in 1.25. Same as fila_cuentas()."""\n'
        '    col = _people_columns(header)\n'
        '    cell = lambda i: cells[i] if i is not None and i < len(cells) else ""\n'
        '    if col["account"] is not None or col["collaborates"] is None:\n'
        '        return account_cell(cell(col["account"] if col["account"] is not None else 3))\n'
        '    if not reg.declared:\n'
        '        return set(), set(), "la tabla nombra a quien colabora por su nombre y guia.md no tiene \xabQui\xe9n es qui\xe9n\xbb"\n'
        '    resp = re.sub(r"\\s*\\((?=[a-z\xe1\xe9\xed\xf3\xfa\xf1`])[^)]*\\)", "", cell(col["responsible"] if col["responsible"] is not None else 2))\n'
        '    rn = names_in(resp, reg)\n'
        '    warnings, of = [], set()\n'
        '    if len(rn) > 1 and find_person(rn[0], reg) is not None:\n'
        '        warnings.append(f"en Responsable, lo que sigue a \xab{rn[0]}\xbb va en \xabQu\xe9 es\xbb")\n'
        '        rn = rn[:1]\n'
        '    if len(rn) != 1:\n'
        '        warnings.append("el responsable es una sola persona del registro" if rn else "sin responsable")\n'
        '    else:\n'
        '        p = find_person(rn[0], reg)\n'
        '        if p is None:\n'
        '            warnings.append(f"\xab{rn[0]}\xbb no est\xe1 en \xabQui\xe9n es qui\xe9n\xbb")\n'
        '        elif p.left_on:\n'
        '            warnings.append(f"\xab{p.name}\xbb est\xe1 de baja")\n'
        '        elif p.accounts:\n'
        '            of = set(p.accounts)\n'
        '        elif p.registered_by and find_person(p.registered_by, reg) and find_person(p.registered_by, reg).accounts:\n'
        '            of = set(find_person(p.registered_by, reg).accounts)\n'
        '        else:\n'
        '            warnings.append(f"\xab{p.name}\xbb no tiene cuenta: o la tiene, o su l\xednea dice \xabregistra: Nombre\xbb de quien escribe por ella")\n'
        '    co, missing = accounts_of_names(cell(col["collaborates"]), reg)\n'
        '    warnings += [f"\xab{n}\xbb (Colabora) no est\xe1 en \xabQui\xe9n es qui\xe9n\xbb" for n in missing]\n'
        '    return of, co - of, "; ".join(warnings) or None\n'
        '\n'
        '\n'
        'def provisional_people(who: str, reg: PeopleRegistry) -> list[tuple[str, str]]:\n'
        '    """[(name, email)] of \xabColabora: Name (email)\xbb for someone not in the registry: the provisional entry (1.25)."""\n'
        '    out: list[tuple[str, str]] = []\n'
        '    if not reg.declared:\n'
        '        return out\n'
        '    for l in (who or "").split("\\n"):\n'
        '        if _LINE_COLLABORATES.match(l):\n'
        '            for n, c in re.findall(r"([^,;(:]+?)\\s*\\(\\s*(" + EMAIL.pattern + r")\\s*\\)", l):\n'
        '                n = n.strip(" .*")\n'
        '                if find_person(n, reg) is None and c.lower() not in reg.by_account:\n'
        '                    out.append((n, c.lower()))\n'
        '    return out\n'
        '\n'
        '\n'
        'def collaborator_accounts(who: str, reg: Optional[PeopleRegistry] = None) -> set[str]:\n'
        '    """The accounts of the \xabColabora:\xbb lines of a project\'s \xabQui\xe9n participa\xbb. Same as colaboran_en()."""\n'
        '    reg = reg or PeopleRegistry()\n'
        '    out: set[str] = set()\n'
        '    for l in (who or "").split("\\n"):\n'
        '        if _LINE_COLLABORATES.match(l):\n'
        '            if reg.declared:\n'
        '                out |= accounts_of_names(l, reg)[0] | {c for _, c in provisional_people(l, reg)}\n'
        '            else:\n'
        '                out |= set(EMAIL.findall(l.lower()))\n'
        '    return out\n'
        '\n'
        '\n'
        '# \u2500\u2500 \xabContexto com\xfan\xbb \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'def context_owner_name(line: str) -> str:\n'
        '    """The name of \xabContexto com\xfan: Name\xbb, without the account in parentheses or what follows a comma, stop or dash."""\n'
        '    t = re.sub(r"\\s*\\([^)]*\\)", "", (line or "").split(":", 1)[-1])\n'
        '    return re.split(r",|\\.\\s|\\.$|\\s[\u2014\u2013-]\\s|;", t.strip())[0].strip()\n'
        '\n'
        '\n'
        'def context_owner_accounts(line: str, reg: PeopleRegistry) -> set[str]:\n'
        '    """The account in parentheses (up to 1.24) or the registry\'s for that name (1.25)."""\n'
        '    c = set(EMAIL.findall((line or "").split(":", 1)[-1].lower()))\n'
        '    if c:\n'
        '        return c\n'
        '    p = find_person(context_owner_name(line), reg)\n'
        '    return set(p.accounts) if p and not p.left_on else set()\n'
        '\n'
        '\n'
        'def name_of_account(account: str, reg: PeopleRegistry) -> str:\n'
        '    p = reg.by_account.get((account or "").lower())\n'
        '    return p.name if p and p.name != "?" else ""\n'
        '\n'
        '\n'
        "# \u2500\u2500 guia.md's first paragraph, and archived registers \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n"
        '\n'
        'ABOUT_THE_FOLDER = r"`(?:metodo|guia)\\.md`|plugin `memoria`|Aqu\xed solo est\xe1 lo nuestro"\n'
        '\n'
        '\n'
        'def drop_folder_talk(sentences: list[str], rx: str = ABOUT_THE_FOLDER) -> list[str]:\n'
        '    """The sentences of guia.md\'s first paragraph without what talks about the folder or the method. Of a sentence joined\n'
        '    by \xab;\xbb to one that does not, the other stays (not split by a \xab;\xbb in parentheses); within each part, what comes before\n'
        '    the comma, colon or dash that opens the folder talk stays if it has three words or more. Same as sin_carpeta()."""\n'
        '    out = []\n'
        '    for f in sentences:\n'
        '        if not re.search(rx, f):\n'
        '            out.append(f); continue\n'
        '        keep = []\n'
        '        for c in [c.strip() for c in re.split(r";(?![^()]*\\))", f)]:\n'
        '            m = re.search(rx, c) if c else None\n'
        '            if c and not m:\n'
        '                keep.append(c); continue\n'
        '            cuts = [s.start() for s in re.finditer(r"[,:\u2014](?![^()]*\\))", c[:m.start()] if m else "")]\n'
        '            t = c[:cuts[-1]].strip() if cuts else ""\n'
        '            if len(t.split()) >= 3 and not re.search(rx, t):\n'
        '                keep.append(t)\n'
        '        if keep:\n'
        '            t = "; ".join(keep); t = t[0].upper() + t[1:]\n'
        '            out.append(t if t[-1] in ".!?" else t + ".")\n'
        '    return out\n'
        '\n'
        '\n'
        'ARCHIVED = re.compile(r"^(sesiones|decisiones)-(20\\d\\d)(?:-(\\d+))?\\.md$")\n'
        '\n'
        '\n'
        'def archived_names(names: list[str], register: str, year) -> list[str]:\n'
        '    """Of the names in a project folder, the archives of a register (\xabsesiones\xbb or \xabdecisiones\xbb) from `year` - 1 on,\n'
        '    newest first. Older ones are not read whole (escribir.md, section 8)."""\n'
        '    seen = []\n'
        '    for n in names:\n'
        '        m = ARCHIVED.match(n)\n'
        '        if m and m.group(1) == register and int(m.group(2)) >= int(year) - 1:\n'
        '            seen.append((int(m.group(2)), int(m.group(3) or 1), n))\n'
        '    return [n for _, _, n in sorted(seen, reverse=True)]\n'
        '\n'
        '\n'
        'def with_archives(live: Optional[str], archives: list[Optional[str]]) -> tuple[str, int]:\n'
        '    """(text, entries of the live register): the live register followed by the entries of its archives, as if they had\n'
        '    not been archived, so every decision keeps its identifier. Same as con_archivados()."""\n'
        '    parts = [live or ""]\n'
        '    for t in archives:\n'
        '        m = re.search(r"^## ", t or "", re.M)\n'
        '        if m:\n'
        '            parts.append((t or "")[m.start():])\n'
        '    return "\\n\\n".join(p.strip("\\n") for p in parts if p.strip()) + "\\n", len(re.findall(r"^## ", live or "", re.M))\n'
        '\n'
        '\n'
        '\n'
        '# \u2500\u2500 entries of sesiones.md that are not sessions (1.26.8) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        '_PATTERNS: dict = {}\n'
        '\n'
        '\n'
        'def _patterns(lang: Pack) -> tuple:\n'
        '    """(any tag, the maintenance tag) compiled once per pack: is_session runs once per entry of every log read."""\n'
        '    k = id(lang)\n'
        '    if k not in _PATTERNS:\n'
        '        tags = "|".join(re.escape(x) for x in lang.non_session_tags)\n'
        '        _PATTERNS[k] = (re.compile(r"\\((?:" + tags + r")\\)", re.I), re.compile(r"\\(" + re.escape(lang.maintenance_tag) + r"\\)", re.I))\n'
        '    return _PATTERNS[k]\n'
        '\n'
        '\n'
        'def is_session(heading: str, lang: Pack = ES) -> bool:\n'
        '    """Whether a heading of sesiones.md (\xab## 2026-11-17 (tarea)\xbb, with or without \xab## \xbb) is a work session. The entries\n'
        '    of a scheduled task, the board, a migration and the maintenance trace tell what they did, but are not sessions: no\n'
        '    reader takes them as the last session, nor counts them, nor shows them among the recent ones."""\n'
        '    return not _patterns(lang)[0].search(heading or "")\n'
        '\n'
        '\n'
        'def is_maintenance(heading: str, lang: Pack = ES) -> bool:\n'
        '    return bool(_patterns(lang)[1].search(heading or ""))\n'
        '\n'
        '\n'
        'def _field(text: str, names: tuple) -> Optional[str]:\n'
        '    for l in (text or "").split("\\n"):\n'
        '        low = l.strip().lower()\n'
        '        for n in names:\n'
        '            if low.startswith(n):\n'
        '                return l.strip()[len(n):].strip()\n'
        '    return None\n'
        '\n'
        '\n'
        'def path_key(path: str) -> str:\n'
        '    """How two spellings of a path inside a project compare: \xab/\xbb separators, NFC (macOS and Drive may give NFD) and case\n'
        '    folded (disks that do not tell case apart)."""\n'
        '    return unicodedata.normalize("NFC", (path or "").replace("\\\\", "/").strip().strip("/")).casefold()\n'
        '\n'
        '\n'
        'def maintenance_files(entry: str, lang: Pack = ES) -> list[str]:\n'
        '    """The paths a maintenance entry says it fixed, inside the project: \xabArregl\xf3: taller/a.md (cabecera),\n'
        '    entregables/b.md (antes b.md)\xbb. What follows a path in parentheses is not a path."""\n'
        '    v = _field(entry, lang.session_fixed) or ""\n'
        '    out = []\n'
        '    for part in re.split(r",\\s*(?![^()]*\\))", v):\n'
        '        r = re.sub(r"\\s*\\(.*\\)\\s*$", "", part.strip()).strip().strip("`").strip().replace("\\\\", "/")\n'
        '        if r and r not in out:\n'
        '            out.append(r)\n'
        '    return out\n'
        '\n'
        '\n'
        'def _instant(value: Optional[str]) -> tuple:\n'
        '    """(readable, epoch seconds or None) of an ISO 8601 instant with its offset. \xabninguno\xbb reads as no instant; a value\n'
        '    without an offset does not read, because each reader would take it in its own zone."""\n'
        '    v = (value or "").split()[0] if (value or "").strip() else ""\n'
        '    if not v:\n'
        '        return False, None\n'
        '    if v.strip(".").lower() in ("ninguno", "ninguna"):\n'
        '        return True, None\n'
        '    try:\n'
        '        d = datetime.datetime.fromisoformat(v.replace("Z", "+00:00"))\n'
        '    except ValueError:\n'
        '        return False, None\n'
        '    return (True, d.timestamp()) if d.tzinfo is not None else (False, None)\n'
        '\n'
        '\n'
        'def maintenance_trace(entries: list[tuple[str, str]], log_mtime: Optional[float], lang: Pack = ES) -> tuple:\n'
        '    """(reference, discounted) for whoever compares file dates with the last close of a project (1.26.8).\n'
        '\n'
        '    `entries` are (heading, text) of sesiones.md newest first; `log_mtime` its modification time (epoch seconds). The\n'
        '    entries above the last real session that are not sessions ((tarea), (tablero), (migracion), (mantenimiento)) are\n'
        '    walked together. If a maintenance entry is among them, `reference` is the \xab\xdaltimo cierre\xbb of the newest one (the\n'
        '    instant of the last real close, carried from entry to entry) and `discounted` maps each file the maintenance entries\n'
        "    name (by path_key) to the instant until which it is discounted: its own entry's \xabEscrita\xbb plus a minute. A file that\n"
        "    changed after that is someone's work and keeps showing, whatever else writes the log later. Without a maintenance\n"
        '    entry above the last session, `reference` is `log_mtime` and nothing is discounted, as before 1.26.8. \xab\xdaltimo\n'
        '    cierre: ninguno\xbb gives None: there was no close. A value that does not read gives `log_mtime`, and an \xabEscrita\xbb that\n'
        '    does not read bounds its files by `log_mtime`."""\n'
        '    ref_set, ref = False, log_mtime\n'
        '    discounted: dict = {}\n'
        '    for head, text in entries:\n'
        '        if is_session(head, lang):\n'
        '            break\n'
        '        if not is_maintenance(head, lang):\n'
        '            continue\n'
        '        if not ref_set:\n'
        '            ok, ts = _instant(_field(text, lang.session_last_close))\n'
        '            ref, ref_set = (ts if ok else log_mtime), True\n'
        '        ok, written = _instant(_field(text, lang.session_written))\n'
        '        bound = (written if ok and written is not None else log_mtime)\n'
        '        for r in maintenance_files(text, lang):\n'
        '            k = path_key(r)\n'
        '            if bound is not None:\n'
        '                discounted[k] = max(discounted.get(k, 0), bound + 60)\n'
        '    return ref, discounted\n'
        '\n'
        '\n'
        'def discounted_file(path: str, seconds: Optional[float], discounted: dict) -> bool:\n'
        '    """Whether a file (path inside the project, its modification time) is a maintenance fix nobody changed since."""\n'
        '    b = discounted.get(path_key(path)) if discounted else None\n'
        '    return b is not None and seconds is not None and seconds <= b\n'
        '\n'
        '\n'
        'def project_finished(body: str, lang: Pack = ES) -> bool:\n'
        '    """\xabProyecto terminado el AAAA-MM-DD\xbb in the status section, under its 1.22 name or the older ones."""\n'
        '    for name in (lang.status,) + tuple(lang.status_legacy_project):\n'
        '        m = re.search(r"^##\\s+" + re.escape(name) + r"\\s*$(.*?)(?=^## |\\Z)", body or "", re.M | re.S)\n'
        '        if m and re.search(re.escape(lang.finished_marker) + r"\\s*20\\d\\d-\\d\\d-\\d\\d", m.group(1)):\n'
        '            return True\n'
        '    return False\n'
        '\n'
        '\n'
        '# \u2500\u2500 the people lines of \xabQui\xe9n participa\xbb (1.26) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'PEOPLE_LINE = re.compile(r"^\\s*[-*]?\\s*\\**\\s*(?:colabora[n]?|responsable|due[\xf1n][oa])\\s*\\**\\s*:", re.I)\n'
        '\n'
        '\n'
        'def people_lines(section: str) -> list[str]:\n'
        '    """The \xabResponsable:\xbb, \xabDue\xf1o:\xbb or \xabColabora:\xbb lines of a \xabQui\xe9n participa\xbb section. From 1.26 an area.md does not\n'
        '    carry them: who answers for an area and who collaborates in it is said only by guia.md."""\n'
        '    return [l for l in (section or "").split("\\n") if PEOPLE_LINE.match(l)]\n'
    ),
    'compat': (
        '"""The scripts\' Spanish names over the package, with the shapes they use today (dicts and tuples).\n'
        '\n'
        'The plugin scripts keep their Spanish until the language packs (decision of 2026-11-04). While each one moves onto the\n'
        'package, it imports these names in place of its own copy of the code, and nothing else in the script changes. A script\n'
        'that has moved no longer carries the copy; `packages/context-core/tests/test_compat.py` checks these return exactly what the copies do.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import pathlib\n'
        'import re\n'
        'from typing import Optional\n'
        '\n'
        'from . import rules\n'
        'from .records import PeopleRegistry, Person\n'
        '\n'
        '__all__ = ["SOBRE_LA_CARPETA", "sin_carpeta", "ARCHIVADO", "archivados_de", "con_archivados", "respuestas_viejas",\n'
        '           "restringida_celda", "area_restringida", "acceso_de", "CORREO", "PALABRA_COLABORA", "LINEA_COLABORA", "cuentas",\n'
        '           "clave_nombre", "registro_personas",\n'
        '           "persona", "nombres_de", "cuentas_de_nombres", "altas_provisionales", "columnas_personas", "fila_cuentas",\n'
        '           "nombre_contexto", "cuentas_contexto", "nombre_de", "colaboran_en", "personas_en_area",\n'
        '           "es_sesion", "es_mantenimiento", "arreglados", "rastro_mantenimiento", "descontado", "clave_ruta",\n'
        '           "proyecto_terminado"]\n'
        '\n'
        'CORREO = rules.EMAIL\n'
        'PALABRA_COLABORA = rules._WORD_COLLABORATES\n'
        'LINEA_COLABORA = rules._LINE_COLLABORATES\n'
        '\n'
        'cuentas = rules.account_cell\n'
        'clave_nombre = rules.name_key\n'
        'nombre_contexto = rules.context_owner_name\n'
        'es_sesion = rules.is_session\n'
        'es_mantenimiento = rules.is_maintenance\n'
        'arreglados = rules.maintenance_files\n'
        'rastro_mantenimiento = rules.maintenance_trace\n'
        'descontado = rules.discounted_file\n'
        'clave_ruta = rules.path_key\n'
        'proyecto_terminado = rules.project_finished\n'
        '\n'
        '\n'
        'def _persona(p: Person) -> dict:\n'
        '    return {"nombre": p.name, "cuentas": p.accounts, "drive": p.drive_accounts, "sin_cuenta": p.no_account,\n'
        '            "sin_confirmar": p.unconfirmed, "alias": p.aliases, "de": p.organization, "baja": p.left_on,\n'
        '            "compartida": p.shared_with, "registra": p.registered_by}\n'
        '\n'
        '\n'
        'class _Registro(dict):\n'
        '    """registro_personas()\'s dict, carrying the PeopleRegistry it was made from."""\n'
        '    registry: PeopleRegistry\n'
        '\n'
        '\n'
        'def _registro(reg: PeopleRegistry) -> _Registro:\n'
        '    dicts = {id(p): _persona(p) for p in reg.people}\n'
        '    r = _Registro(hay=reg.declared, personas=[dicts[id(p)] for p in reg.people],\n'
        '                  nombre={k: dicts[id(p)] for k, p in reg.by_name.items()},\n'
        '                  cuenta={k: dicts[id(p)] for k, p in reg.by_account.items()}, avisos=reg.warnings)\n'
        '    r.registry = reg\n'
        '    return r\n'
        '\n'
        '\n'
        'def _reg(reg) -> PeopleRegistry:\n'
        '    """Accepts what the scripts pass: the dict from registro_personas(), None or {}."""\n'
        '    return getattr(reg, "registry", None) or PeopleRegistry()\n'
        '\n'
        '\n'
        'def registro_personas(guia: str) -> dict:\n'
        '    return _registro(rules.people_registry(guia))\n'
        '\n'
        '\n'
        'def persona(nombre: str, reg) -> Optional[dict]:\n'
        '    """The person with that name, alias or account; None if missing or ambiguous."""\n'
        '    t = (nombre or "").strip()\n'
        '    if CORREO.fullmatch(t.lower()):\n'
        '        return (reg or {}).get("cuenta", {}).get(t.lower())\n'
        '    return (reg or {}).get("nombre", {}).get(clave_nombre(t))\n'
        '\n'
        '\n'
        'def nombres_de(texto: str, reg=None) -> list[str]:\n'
        '    return rules.names_in(texto, _reg(reg))\n'
        '\n'
        '\n'
        'def cuentas_de_nombres(texto: str, reg) -> tuple[set, list]:\n'
        '    return rules.accounts_of_names(texto, _reg(reg))\n'
        '\n'
        '\n'
        'def altas_provisionales(quien: str, reg) -> list:\n'
        '    return rules.provisional_people(quien, _reg(reg))\n'
        '\n'
        '\n'
        'def columnas_personas(cab: list) -> dict:\n'
        '    c = rules._people_columns(cab)\n'
        '    return {"responsable": c["responsible"], "cuenta": c["account"], "colabora": c["collaborates"]}\n'
        '\n'
        '\n'
        'def fila_cuentas(cab: list, celdas: list, reg) -> tuple:\n'
        '    return rules.row_accounts(cab, celdas, _reg(reg))\n'
        '\n'
        '\n'
        'def cuentas_contexto(linea: str, reg) -> set:\n'
        '    return rules.context_owner_accounts(linea, _reg(reg))\n'
        '\n'
        '\n'
        'def nombre_de(cuenta: str, reg) -> str:\n'
        '    return rules.name_of_account(cuenta, _reg(reg))\n'
        '\n'
        '\n'
        'def colaboran_en(quien: str, reg=None) -> set:\n'
        '    return rules.collaborator_accounts(quien, _reg(reg) if reg else None)\n'
        '\n'
        '\n'
        '# \u2500\u2500 el primer p\xe1rrafo de guia.md, los registros con sus archivados y la regla de lo restringido \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'SOBRE_LA_CARPETA = rules.ABOUT_THE_FOLDER\n'
        'sin_carpeta = rules.drop_folder_talk\n'
        'ARCHIVADO = rules.ARCHIVED\n'
        'restringida_celda = rules.is_restricted_cell\n'
        '\n'
        '\n'
        'def area_restringida(celdas: list, cab: list) -> bool:\n'
        '    """Whether a row of the area table is restricted, from the row and the table\'s header: the one rule (finding 10 of\n'
        '    the review of 1.25.2), the 1.25.1 abrir.py\'s area_restringida()."""\n'
        '    return rules.area_is_restricted(celdas, cab)\n'
        '\n'
        '\n'
        'def acceso_de(celda: str) -> Optional[bool]:\n'
        '    """\xabAcceso\xbb: True \xabRestringida\xbb, False \xabAbierta\xbb, None anything else."""\n'
        '    return rules.access_word(celda)\n'
        '\n'
        '\n'
        'def _nombres(carpeta) -> list:\n'
        '    try:\n'
        '        return [x.name for x in pathlib.Path(carpeta).iterdir()]\n'
        '    except OSError:\n'
        '        return []\n'
        '\n'
        '\n'
        'def archivados_de(carpeta, nombre, anio) -> list:\n'
        '    return rules.archived_names(_nombres(carpeta), nombre, anio)\n'
        '\n'
        '\n'
        'def con_archivados(carpeta, nombre, vivo, anio, leer_) -> tuple:\n'
        '    return rules.with_archives(vivo, [leer_(pathlib.Path(carpeta) / n) for n in archivados_de(carpeta, nombre, anio)])\n'
        '\n'
        '\n'
        'def respuestas_viejas(carpeta, anio, leer_) -> list:\n'
        '    """The \xabResponde a:\xbb lines of decision archives older than last year, which are not read whole."""\n'
        '    recientes = set(archivados_de(carpeta, "decisiones", anio))\n'
        '    out = []\n'
        '    for n in archivados_de(carpeta, "decisiones", 0):\n'
        '        if n not in recientes:\n'
        '            out += re.findall(r"^Responde a:[ \\t]*(.+)$", leer_(pathlib.Path(carpeta) / n) or "", re.M)\n'
        '    return out\n'
        '\n'
        '\n'
        '\n'
        'def personas_en_area(texto_area: str) -> list:\n'
        '    """Las l\xedneas \xabResponsable:\xbb, \xabDue\xf1o:\xbb o \xabColabora:\xbb de \xabQui\xe9n participa\xbb de un area.md, que la 1.26 quita."""\n'
        '    m = re.search(r"^## Qui\xe9n participa\\s*\\n(.*?)(?=^## |\\Z)", texto_area or "", re.M | re.S)\n'
        '    return rules.people_lines(m.group(1) if m else "")\n'
    ),
    'minimum': (
        '"""The minimum plugin version a root declares in guia.md (1.26): below it, a plugin reads but does not write.\n'
        '\n'
        'Its own module, so only the scripts that gate writing carry it (abrir.py, cerrar.py, migrar_estructura.py,\n'
        'aplicar_cambios.py, generar_vista.py; review of 1.26, finding on size). The English functions are the rule; the Spanish\n'
        'names at the end are what the scripts use, as `compat` does.\n'
        '\n'
        'The section is found tolerantly and read strictly, so that an error never opens the gate (review of 1.26): any heading\n'
        'level, case, accents, bold or a colon after the title still declare it; its version is the first thing in the title\n'
        'after the name or in its first paragraph, and anything else reads as unreadable, which closes writing. Two sections give\n'
        'the highest version, and an unreadable one closes.\n'
        '"""\n'
        'from __future__ import annotations\n'
        '\n'
        'import re\n'
        'import unicodedata\n'
        'from typing import Optional\n'
        '\n'
        'from .language import ES, Pack\n'
        '\n'
        '__all__ = ["version_tuple", "minimum_plugin_version", "plugin_may_write", "STRUCTURE_MINIMUM",\n'
        '           "VERSION_MINIMA_ESTRUCTURA", "RECETA_ACTUALIZAR", "puerta_de_escritura", "seccion_minima"]\n'
        '\n'
        '# the minimum the current structure needs: what the migration writes, and what an opening calls \xabbehind\xbb (1.26: \xabQui\xe9n es\n'
        '# qui\xe9n\xbb; 1.26.8: the maintenance entries of sesiones.md, which an older plugin would count as sessions). Every structure\n'
        '# change raises it with its migration\n'
        'STRUCTURE_MINIMUM = "1.26.8"\n'
        '\n'
        '_VERSION = re.compile(r"(?<![\\d.])(\\d+)\\.(\\d+)(?:\\.(\\d+))?(?!\\.?\\d)")\n'
        '_LEADING = re.compile(r"^[\\s*_`\xab\\"(]*(?:v(?:ersi[o\xf3]n)?\\s*)?(\\d+)\\.(\\d+)(?:\\.(\\d+))?(?!\\.?\\d)", re.I)\n'
        '\n'
        '\n'
        'def version_tuple(text: str) -> Optional[tuple]:\n'
        '    """\xab1.26\xbb or \xab1.26.0\xbb (the first version in `text`) as (1, 26, 0); None without one."""\n'
        '    m = _VERSION.search(text or "")\n'
        '    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None\n'
        '\n'
        '\n'
        'def _key(t: str) -> str:\n'
        '    t = "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")\n'
        '    return re.sub(r"\\s+", " ", re.sub(r"[^a-z0-9. ]", " ", t.lower())).strip()\n'
        '\n'
        '\n'
        'def _leading(text: str) -> Optional[tuple]:\n'
        '    m = _LEADING.match(text or "")\n'
        '    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None\n'
        '\n'
        '\n'
        'def minimum_plugin_version(guia: str, lang: Pack = ES) -> tuple[bool, Optional[tuple]]:\n'
        '    """(declared, version) from the section \xabVersi\xf3n m\xednima del plugin\xbb of guia.md. (False, None): no such section,\n'
        '    anyone may write. (True, None): a section whose version cannot be read, which nobody may write under until it is\n'
        '    fixed. A heading counts as the section when it says \xabm\xednima\xbb and \xabplugin\xbb (any case, accents, level or bold)."""\n'
        '    text = unicodedata.normalize("NFC", (guia or "").replace("\\r\\n", "\\n").replace("\\r", "\\n"))\n'
        '    name = _key(lang.minimum_plugin)\n'
        '    words = [w for w in name.split() if len(w) > 3]\n'
        '    heads = list(re.finditer(r"^[ \\t]*#{1,6}[ \\t]*(.*?)[ \\t#]*$", text, re.M))\n'
        '    found, versions = False, []\n'
        '    for i, h in enumerate(heads):\n'
        '        k = _key(h.group(1))\n'
        '        if not (k.startswith(name) or all(w in k for w in words[-2:])):\n'
        '            continue\n'
        '        found = True\n'
        '        body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]\n'
        '        rest = k[len(name):] if k.startswith(name) else ""\n'
        '        v = _leading(rest) if rest.strip() else None\n'
        '        if v is None:\n'
        '            first = next((b for b in re.split(r"\\n\\s*\\n", body.strip()) if b.strip()), "")\n'
        '            v = _leading(first)\n'
        '        if v is None:\n'
        '            return True, None\n'
        '        versions.append(v)\n'
        '    return (True, max(versions)) if found else (False, None)\n'
        '\n'
        '\n'
        'def plugin_may_write(plugin_version: str, guia: str, lang: Pack = ES) -> tuple[str, Optional[tuple]]:\n'
        '    """Whether a plugin may write in the root of this guia.md: ("ok", minimum or None), ("below", minimum),\n'
        '    ("unreadable", None) for a section with no readable version, or ("unknown", minimum) for a plugin version that does\n'
        '    not parse. Reading is never gated; only writing (decision of 2026-11-08)."""\n'
        '    declared, minimum = minimum_plugin_version(guia, lang)\n'
        '    if not declared:\n'
        '        return "ok", None\n'
        '    if minimum is None:\n'
        '        return "unreadable", None\n'
        '    mine = version_tuple(plugin_version)\n'
        '    if mine is None:\n'
        '        return "unknown", minimum\n'
        '    return ("ok" if mine >= minimum else "below"), minimum\n'
        '\n'
        '\n'
        '# \u2500\u2500 las mismas reglas con los nombres de los scripts \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n'
        '\n'
        'VERSION_MINIMA_ESTRUCTURA = STRUCTURE_MINIMUM\n'
        'RECETA_ACTUALIZAR = ("en la app de Claude, Customize \u2192 Plugins, el bot\xf3n Update del marketplace memoria-marketplace "\n'
        '                     "(en Claude Code, /plugin marketplace update memoria-marketplace), o pide ayuda a quien administra la carpeta")\n'
        '\n'
        '\n'
        'def seccion_minima(version: str = STRUCTURE_MINIMUM) -> str:\n'
        '    """La secci\xf3n que escribe la migraci\xf3n. Dice qu\xe9 no hacer, porque un plugin anterior a la 1.26 solo la lee como regla."""\n'
        '    return ("## Versi\xf3n m\xednima del plugin\\n"\n'
        '            f"{version}. Con un plugin anterior, esta carpeta se lee y se consulta, pero no se escribe nada: no se cierra sesi\xf3n, ni se "\n'
        '            "registran decisiones, ni se crean o cambian documentos, ni se pone al d\xeda el tablero; primero se actualiza el plugin. "\n'
        '            f"Para actualizar: {RECETA_ACTUALIZAR}.\\n")\n'
        '\n'
        '\n'
        'def puerta_de_escritura(version_plugin: str, guia: str) -> tuple:\n'
        '    """(puede escribir, versi\xf3n m\xednima como texto o None, motivo en llano o ""): la secci\xf3n \xabVersi\xf3n m\xednima del plugin\xbb\n'
        '    de guia.md frente a la versi\xf3n del plugin que corre. El motivo es lo que se le dice a la persona."""\n'
        '    estado, minima = plugin_may_write(version_plugin, guia)\n'
        '    txt = ".".join(map(str, minima)) if minima else None\n'
        '    if estado == "ok":\n'
        '        return True, txt, ""\n'
        '    if estado == "unreadable":\n'
        '        return False, None, ("La secci\xf3n \xabVersi\xf3n m\xednima del plugin\xbb de guia.md no dice qu\xe9 versi\xf3n: no se escribe nada en esta "\n'
        '                             "carpeta hasta que su primer p\xe1rrafo empiece por la versi\xf3n (por ejemplo \xab1.26.8.\xbb). La corrige el "\n'
        '                             "responsable de contexto, en su sesi\xf3n o a mano. Leer y consultar siguen funcionando.")\n'
        '    if estado == "unknown":\n'
        '        return False, txt, (f"No s\xe9 qu\xe9 versi\xf3n del plugin corre aqu\xed (\xab{version_plugin}\xbb) y esta carpeta pide la {txt} o una m\xe1s "\n'
        '                            "nueva para escribir: no se escribe nada. Leer y consultar siguen funcionando.")\n'
        '    return False, txt, (f"Tu plugin memoria es la {version_plugin} y esta carpeta pide la {txt} o una m\xe1s nueva para escribir: "\n'
        '                        "puedes leer y consultar, pero no se escribe nada (ni sesiones, ni decisiones, ni documentos, ni el tablero) "\n'
        '                        f"hasta que lo actualices: {RECETA_ACTUALIZAR}.")\n'
    ),
    }
    for _n in _todo:
        _m = _t.ModuleType("context_core." + _n); _m.__package__ = "context_core"; _m.__fingerprint__ = _fp[_n]
        _s.modules[_m.__name__] = _m
        exec(compile(_src[_n], "<context_core/" + _n + ".py>", "exec"), _m.__dict__)
        setattr(_pkg, _n, _m)
_context_core()
# --- end of context_core ---
from context_core.compat import (registro_personas, fila_cuentas, cuentas_contexto, nombre_de,  # noqa: E402
                                 restringida_celda, area_restringida, colaboran_en, cuentas, clave_nombre,
                                 nombre_contexto, CORREO, PALABRA_COLABORA, nombres_de, persona, personas_en_area, es_sesion)
from context_core.minimum import (minimum_plugin_version, puerta_de_escritura, seccion_minima,  # noqa: E402
                                  VERSION_MINIMA_ESTRUCTURA)
# --- fin de quién escribe ---




def quienes(celda):
    """«Restringida: dirección» → «Dirección»; «Dirección (restringida)» → «Dirección»; lo demás, tal cual."""
    t = celda or ""
    if not restringida_celda(t):
        return t.strip()
    if re.match(r"^[\W_]*restringid[oa]s?\b", t, re.I):
        t = re.sub(r"^[\W_]*restringid[oa]s?\b[*_»\"”'’\s]*", "", t, flags=re.I)
    else:
        t = re.sub(r"\s*[(\[—–,-]?\s*\brestringidas?\b\s*[)\]]?", "", t, flags=re.I)
    t = re.sub(r"^[:—–,-]\s*", "", t.strip())
    t = re.sub(r"^(?:la|lo)\s+leen\s+", "", t, flags=re.I)
    t = re.sub(r"^(?:a|al|para|solo|sólo|únicamente)\s+", "", t, flags=re.I).strip()
    m = re.fullmatch(r"\((.*)\)", t)
    t = (m.group(1) if m else t).strip()
    return (t[:1].upper() + t[1:]) if t else ""


def zona_horaria(raiz, defecto="America/Mexico_City"):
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


# ---------- leer y escribir ----------
def leer(p):
    b = p.read_bytes()
    t = b.decode("utf-8-sig")
    return t.replace("\r\n", "\n"), "\r\n" in t


def escribir(p, texto, crlf):
    if crlf:
        texto = texto.replace("\n", "\r\n")
    fd, tmp = tempfile.mkstemp(prefix="." + p.name + ".", suffix=".migrar-tmp", dir=p.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def partir(texto):
    """(cabecera con sus «---», prólogo hasta el primer «## » (el título), [(nombre, cuerpo)…])."""
    m = re.match(r"^---\n.*?\n---\n", texto, re.S)
    cab = m.group(0) if m else ""
    resto = texto[len(cab):]
    trozos = re.split(r"^(?=## )", resto, flags=re.M)
    prologo = trozos[0] if trozos and not trozos[0].startswith("## ") else ""
    secciones = []
    for t in trozos:
        if not t.startswith("## "):
            continue
        cabl, _, cuerpo = t.partition("\n")
        secciones.append((cabl[3:].strip(), cuerpo))
    return cab, prologo, secciones


def juntar(cab, prologo, secciones):
    out = cab + prologo
    if secciones and not out.endswith("\n\n"):
        out = out.rstrip("\n") + "\n\n"
    for i, (n, c) in enumerate(secciones):
        c = c.strip("\n")
        out += f"## {n}\n" + (c + "\n" if c else "") + ("\n" if i < len(secciones) - 1 else "")
    return out


def ordenar(secciones, orden):
    """Las secciones conocidas en el orden de la 1.22; las demás, después, en su orden de siempre."""
    conocidas = [s for n in orden for s in secciones if s[0] == n]
    otras = [s for s in secciones if s[0] not in orden]
    return conocidas + otras


def sec(secciones, nombre):
    return next((c for n, c in secciones if n == nombre), None)


def sin(secciones, *nombres):
    return [s for s in secciones if s[0] not in nombres]


def poner(secciones, nombre, cuerpo):
    if any(n == nombre for n, _ in secciones):
        return [(n, cuerpo if n == nombre else c) for n, c in secciones]
    return secciones + [(nombre, cuerpo)]


def clave_cabecera(texto, clave):
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return None
    v = re.search(r"^" + re.escape(clave) + r":[ \t]*(.*)$", m.group(1), re.M)
    if not v:
        return None
    v = v.group(1).strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        v = v[1:-1]
    return v or None


# ---------- las transformaciones ----------
FRASE = re.compile(r"^(.+?[.!?])(\s+|$)(.*)$", re.S)
FECHA_BLOQUE = re.compile(r"^\s*(20\d\d-\d\d-\d\d)\s*[·:—-]")


def fecha_bloque(cuerpo):
    m = FECHA_BLOQUE.match((cuerpo or "").strip())
    return m.group(1) if m else ""


def plantilla(t):
    """Un texto de plantilla sin rellenar («[Tres a cinco líneas…]»), que no es contenido."""
    return (t or "").strip().startswith("[")


def primera_frase(texto):
    """La primera frase de un texto, saltando las tablas, los encabezados y las viñetas que vayan delante; sin prosa, vacía."""
    parrafos = [x.strip() for x in re.split(r"\n\s*\n", (texto or "").strip()) if x.strip()]
    prosa = next((x for x in parrafos if not re.match(r"^(\||#|[-*]\s|\d+[.)]\s|```)", x)), "")
    if not prosa:
        return "", ""
    t = re.sub(r"\s*\n\s*", " ", prosa)
    mf = FRASE.match(t)
    return (mf.group(1), mf.group(3).strip()) if mf else (t, "")


def lista(cuerpo):
    """Las viñetas de un bloque, cada una en una línea (las continuaciones se pegan a la anterior)."""
    out = []
    for l in (cuerpo or "").split("\n"):
        t = l.strip()
        if not t:
            continue
        if re.match(r"^([-*]|\d+[.)])\s+", t):
            out.append(re.sub(r"^([-*]|\d+[.)])\s+", "", t))
        elif out:
            out[-1] += " " + t
        else:
            out.append(t)
    return out


def siguientes_de(estatus):
    """Las prioridades que cuelgan de «Siguiente» en un Estatus de área (sangradas debajo, o en la misma línea)."""
    out, dentro = [], False
    for l in (estatus or "").split("\n"):
        m = re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?\s*(.*)$", l, re.I)
        if m:
            dentro = True
            if m.group(1).strip():
                out.append(m.group(1).strip())
            continue
        if dentro and re.match(r"^\s{2,}[-*]\s+", l):
            out.append(re.sub(r"^\s+[-*]\s+", "", l).strip()); continue
        if dentro and l.strip():
            dentro = False
    return out


def con_siguientes(estatus, nuevas):
    """Añade debajo de «Siguiente» las prioridades que el Estatus no tiene (por su texto); crea la línea si no está."""
    faltan = [x for x in nuevas if x and x not in (estatus or "")]
    if not faltan:
        return estatus
    lineas = (estatus or "").rstrip("\n").split("\n")
    idx = next((k for k, l in enumerate(lineas) if re.match(r"^\s*[-*]\s*\**\s*Siguiente\s*:?\s*\**\s*:?", l, re.I)), None)
    if idx is None:
        # después de «Se completó» si está, si no después de la primera línea
        idx = next((k for k, l in enumerate(lineas) if re.match(r"^\s*[-*]\s*\**\s*Se completó", l, re.I)), 0)
        lineas[idx + 1:idx + 1] = ["- **Siguiente:**"]
        idx += 1
    fin = idx + 1
    while fin < len(lineas) and re.match(r"^\s{2,}[-*]\s+", lineas[fin]):
        fin += 1
    lineas[fin:fin] = [f"  - {x}" for x in faltan]
    return "\n".join(lineas) + "\n"


def estatus_area(panorama, prioridades, proyectos=()):
    """El Estatus del área desde el Panorama y las Prioridades ahora de la 1.21, más una línea por proyecto activo,
    sin inventar nada: una plantilla sin rellenar no cuenta."""
    lineas = []
    p = (panorama or "").strip()
    if p and not plantilla(p):
        m = re.match(r"^(20\d\d-\d\d-\d\d)\s*·\s*(.+)$", p, re.S)
        fecha, texto = (m.group(1), m.group(2).strip()) if m else (None, p)
        frase, resto = primera_frase(texto)
        lineas.append((f"{fecha} · " if fecha else "") + f"**{frase}**" + (f" {resto}" if resto else ""))
    prios = [x for x in lista(prioridades) if not plantilla(x)]
    if prios:
        lineas.append("- **Siguiente:**")
        lineas += [f"  - {x}" for x in prios]
    lineas += [f"- `{slug}/`: {frase}" for slug, frase in proyectos if frase]
    return "\n".join(lineas)


def frase_proyecto(texto_proyecto):
    """La frase de estado de un proyecto para la línea del área: la de su Estatus o «En corto»; sin ellos, la primera
    de «Estado actual». Vacía si no hay o es plantilla."""
    _, _, ss = partir(texto_proyecto or "")
    for n in ("Estatus", "En corto"):
        c = (sec(ss, n) or "").strip()
        if c and not plantilla(c):
            l0 = c.split("\n")[0]
            l0 = re.sub(r"^20\d\d-\d\d-\d\d\s*[·:—-]\s*", "", l0).strip()
            return re.sub(r"\*\*(.+?)\*\*", r"\1", l0).strip()
    c = (sec(ss, "Estado actual") or "").strip()
    return "" if not c or plantilla(c) else primera_frase(c)[0]


def mas_reciente(a, b):
    """De dos bloques de estatus, el de fecha más nueva en su primera línea; en empate o sin fechas, el primero."""
    return b if fecha_bloque(b) > fecha_bloque(a) else a


def migrar_area(texto, carpeta, cambios, proyectos=()):
    """(texto nuevo, bloque viejo que va al taller o None)."""
    cab, prologo, ss = partir(texto)
    pan, pri, est = sec(ss, "Panorama"), sec(ss, "Prioridades ahora"), sec(ss, "Estatus")
    aparte = None
    if pan is not None or pri is not None:
        nuevo_est = estatus_area(pan, pri, proyectos)
        if est is None:
            ss = sin(ss, "Panorama", "Prioridades ahora")
            if nuevo_est:
                ss = poner(ss, "Estatus", nuevo_est + "\n")
            cambios.append("Panorama y Prioridades ahora → Estatus")
        else:
            # ya había Estatus (un cierre 1.22 sobre el área sin migrar, o un Panorama escrito después con la 1.21):
            # se queda el más reciente, las prioridades que falten entran en «Siguiente» y el otro va al taller
            gana = mas_reciente(est, nuevo_est) if pan is not None and not plantilla(pan) else est
            pierde = nuevo_est if gana is est else est
            gana = con_siguientes(gana, [x for x in lista(pri) if not plantilla(x)] + siguientes_de(pierde))
            ss = sin(ss, "Panorama", "Prioridades ahora")
            ss = poner(ss, "Estatus", gana.rstrip("\n") + "\n")
            if pierde and pierde.strip() and pierde.strip() != gana.strip():
                aparte = pierde
            cambios.append("Panorama y Prioridades ahora fundidos en el Estatus" + (" (el bloque que no ganó, al taller)" if aparte else ""))
    q = sec(ss, "Quién participa")
    if q is not None and re.search(r"^\s*[-*]?\s*\**\s*Due[ñn][oa]\s*\**\s*:", q, re.M):
        ss = poner(ss, "Quién participa", re.sub(r"^(\s*[-*]?\s*\**\s*)Due[ñn][oa](\s*\**\s*:)", r"\1Responsable\2", q, flags=re.M))
        cambios.append("Dueño → Responsable")
    pr = sec(ss, "Proyectos")
    if pr is not None:
        nuevo = re.sub(r"(restringid[oa]\s*:\s*)due[ñn][oa](\s+)", r"\1responsable\2", pr, flags=re.I)
        actual, out = None, []
        for l in nuevo.split("\n"):
            m = re.match(r"^- `([^`/]+)/?`", l)
            if m:
                actual = m.group(1)
            me = re.match(r"^(\s+- )([\w.-]+)( — )(.*?)(\s·\s*actualizado\s+20\d\d-\d\d-\d\d.*)?$", l)
            if actual and me:
                f = carpeta / actual / "entregables" / (me.group(2) + ".md")
                try:
                    t_ = f.read_text(encoding="utf-8-sig").replace("\r\n", "\n") if f.is_file() else ""
                except OSError:
                    t_ = ""
                ap = clave_cabecera(t_, "aportacion") or clave_cabecera(t_, "afirma")
                if ap and ap != me.group(4).strip():
                    l = f"{me.group(1)}{me.group(2)}{me.group(3)}{ap}{me.group(5) or ''}"
            out.append(l)
        nuevo = "\n".join(out)
        if nuevo != pr:
            ss = poner(ss, "Proyectos", nuevo)
            cambios.append("bloque Proyectos: «responsable» en los restringidos y la línea de los entregables desde su aportacion")
    ss2 = ordenar(ss, ["Estatus", "Qué es", "Proyectos", "Quién participa"])
    if [n for n, _ in ss2] != [n for n, _ in ss]:
        cambios.append("secciones en el orden de la 1.22")
    nuevo = juntar(cab, prologo, ss2)
    return (nuevo if cambios else texto), aparte


def migrar_proyecto(texto, cambios, mover_estado=True):
    """(texto nuevo, lo que va a taller/estado-anterior.md o None). Con mover_estado=False, «Estado actual» se queda."""
    cab, prologo, ss = partir(texto)
    estado = sec(ss, "Estado actual")
    corto = sec(ss, "En corto")
    est = sec(ss, "Estatus")
    aparte = []
    if corto is not None:
        if est is None:
            ss = [("Estatus" if n == "En corto" else n, c) for n, c in ss]
            cambios.append("En corto → Estatus")
        else:
            gana = mas_reciente(est, corto)
            pierde = corto if gana is est else est
            ss = sin(ss, "En corto")
            ss = poner(ss, "Estatus", gana)
            if pierde.strip():
                aparte.append(("## Estatus que no ganó al fundir", pierde))
            cambios.append("En corto y Estatus fundidos (el más reciente se queda; el otro, al taller)")
    cerrado = re.search(r"Proyecto terminado el\s*(20\d\d-\d\d-\d\d)", estado or "")
    est_txt = (sec(ss, "Estatus") or "").strip()
    act = clave_cabecera(texto, "actualizado") or ""
    if cerrado and "Proyecto terminado el" not in est_txt:
        # un proyecto cerrado lo decía en «Estado actual»: el Estatus dice que terminó y cómo acabó, y conserva lo que
        # ya tuviera debajo; no se crea archivo en el taller
        f = cerrado.group(1)
        lineas = est_txt.split("\n") if est_txt else []
        l0 = lineas[0] if lineas else ""
        fecha = fecha_bloque(l0) or f
        l0 = re.sub(r"^20\d\d-\d\d-\d\d\s*[·:—-]\s*", "", l0).strip()
        l0 = re.sub(r"\*\*(.+?)\*\*", r"\1", l0).strip()
        resto_estado = re.sub(r"\s*\n\s*", " ", re.sub(r".*?Proyecto terminado el\s*20\d\d-\d\d-\d\d\.?\s*", "", (estado or "").strip(), count=1, flags=re.S)).strip()
        como = l0 or primera_frase(resto_estado)[0]
        primera = f"{fecha} · **Proyecto terminado el {f}.**" + (f" {como}" if como else "")
        ss = poner(ss, "Estatus", "\n".join([primera] + lineas[1:]) + "\n")
        cambios.append("«Proyecto terminado» pasa al Estatus")
        if mover_estado and estado is not None:
            ss = sin(ss, "Estado actual")
            cambios.append("Estado actual resumido en el Estatus")
        estado = None   # nada va al taller
    elif not est_txt and estado is not None and estado.strip() and not plantilla(estado):
        # sin «En corto»: un Estatus mínimo con la fecha de la cabecera y la primera frase del estado, que ya era público
        frase, _ = primera_frase(estado)
        ss = poner(ss, "Estatus", (f"{act} · " if act else "") + f"**{frase}**\n")
        cambios.append("Estatus mínimo desde la primera frase de Estado actual")
    term = sec(ss, "Terminado significa")
    if term is not None:
        t = re.sub(r"\s*\n\s*", " ", term.strip())
        obj = (sec(ss, "Objetivo") or "").strip()
        if t and not plantilla(t):
            obj = (obj + (" " if obj else "") + t).strip()
        ss = sin(ss, "Terminado significa")
        ss = poner(ss, "Objetivo", obj + "\n")
        cambios.append("Terminado significa → segunda frase de Objetivo")
    al = sec(ss, "Alcance")
    if al is not None:
        n = re.sub(r"^(\s*[-*]?\s*\**\s*)S[íi](\s*\**\s*:)", r"\1Entra\2", al, flags=re.M)
        n = re.sub(r"(^|[.;]\s+|\s{2,})(\s*[-*]?\s*\**\s*)No(\s*\**\s*:)", r"\1\2No entra\3", n, flags=re.M)
        if n != al:
            ss = poner(ss, "Alcance", n)
            cambios.append("Alcance: Sí/No → Entra/No entra")
    q = sec(ss, "Quién participa")
    if q is not None:
        n = re.sub(r"^(\s*[-*]?\s*\**\s*)Due[ñn][oa](\s*\**\s*:)", r"\1Responsable\2", q, flags=re.M)
        n = re.sub(r"^\s*[-*]?\s*\**\s*Consumen esto\s*\**\s*:.*\n?", "", n, flags=re.M)
        if n != q:
            ss = poner(ss, "Quién participa", n)
            cambios.append("Quién participa: Responsable, sin Consumen esto")
    if estado is not None and mover_estado:
        ss = sin(ss, "Estado actual")
        cambios.append("Estado actual → taller/estado-anterior.md")
        if estado.strip():
            aparte.insert(0, ("## Estado actual", estado))
    ss2 = ordenar(ss, ["Estatus", "Objetivo", "Alcance", "Siguientes pasos", "Quién participa"])
    if [n for n, _ in ss2] != [n for n, _ in ss]:
        cambios.append("secciones en el orden de la 1.22")
    nuevo = juntar(cab, prologo, ss2)
    nuevo = renombrar_inventario(nuevo)
    return (nuevo if cambios or nuevo != texto else texto), (aparte or None)


def renombrar_inventario(t):
    return re.sub(r"\b(fuentes|restringido)/enlaces\.md\b", r"\1/inventario.md", t)


def migrar_cabecera(texto):
    """«afirma:» → «aportacion:» y basado_en a fuentes/inventario.md, solo dentro de la cabecera."""
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    if not m:
        return texto
    c = m.group(1)
    n = re.sub(r"^afirma:", "aportacion:", c, flags=re.M) if not re.search(r"^aportacion:", c, re.M) else re.sub(r"^afirma:.*\n?", "", c, flags=re.M)
    n = renombrar_inventario(n)
    return texto if n == c else f"---\n{n}\n---\n" + texto[m.end():]


def columnas(cabecera):
    n_ = [re.sub(r"[*_`]", "", x).strip().lower() for x in cabecera]
    pos = lambda *ns: next((i for i, x in enumerate(n_) if x in ns), None)
    return {"resp": pos("responsable", "dueño", "dueno"), "dueno": pos("dueño", "dueno"), "cuenta": pos("cuenta"),
            "lee": pos("quién la lee", "quien la lee"), "acc": pos("acceso")}


def migrar_guia(texto, cambios):
    """Solo la primera tabla de «## Áreas»: «Dueño» → «Responsable» en el encabezado y la columna «Acceso» detrás de
    «Quién la lee», que se deja tal cual (con «Restringida:» si lo lleva, para los plugins 1.21)."""
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", texto, re.M | re.S)
    if not m:
        return texto
    lineas, col, out, en_tabla, tabla_hecha = m.group(1).split("\n"), None, [], False, False
    for l in lineas:
        if not l.startswith("|") or tabla_hecha:
            if en_tabla and not l.startswith("|"):
                tabla_hecha = True
            out.append(l); continue
        en_tabla = True
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if re.match(r"^\|[\s:|-]+\|?\s*$", l):
            out.append(l if col is None or col["ok"] else "|" + "|".join(["---"] * col["n"]) + "|"); continue
        if col is None:
            cc = columnas(c)
            col = {"lee": cc["lee"], "ok": cc["acc"] is not None or cc["lee"] is None, "n": len(c) + (1 if cc["acc"] is None and cc["lee"] is not None else 0)}
            if cc["dueno"] is not None:
                c[cc["dueno"]] = "Responsable"; cambios.append("guia.md: columna Dueño → Responsable")
            if cc["acc"] is None and cc["lee"] is not None:
                c.insert(cc["lee"] + 1, "Acceso"); cambios.append("guia.md: columna Acceso")
            out.append("| " + " | ".join(c) + " |"); continue
        if not col["ok"] and col["lee"] is not None and len(c) > col["lee"]:
            c.insert(col["lee"] + 1, "Restringida" if restringida_celda(c[col["lee"]]) else "Abierta")
        out.append("| " + " | ".join(c) + " |")
    nuevo = texto[:m.start(1)] + "\n".join(out) + texto[m.end(1):]
    n2 = renombrar_inventario(nuevo)
    if n2 != nuevo:
        cambios.append("guia.md: enlaces.md → inventario.md")
    return n2


def con_entrada_arriba(t, entrada):
    entrada = entrada.strip() + "\n"
    if entrada.strip() in t:
        return t
    m = re.search(r"^# .*\n", t, re.M)
    if m:
        i = m.end()
        resto = t[i:]
        j = re.search(r"^## ", resto, re.M)
        if j:
            prefacio = resto[:j.start()]
            prefacio = "\n" if not prefacio.strip() else prefacio.rstrip("\n") + "\n\n"
            return t[:i] + prefacio + entrada + "\n" + resto[j.start():]
        return t[:i] + "\n" + entrada + ("\n" + resto.lstrip("\n") if resto.strip() else "")
    return t.rstrip("\n") + "\n\n" + entrada


def cabecera_hoy(t, hoy):
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m:
        return t
    cab = re.sub(r"^actualizado:.*$", f"actualizado: {hoy}", m.group(1), count=1, flags=re.M)
    return f"---\n{cab}\n---\n" + t[m.end():]


def yaml_linea(t):
    """Una línea para una clave de cabecera entre comillas dobles: sin saltos y con las comillas escapadas."""
    return re.sub(r"\s*\n\s*", " ", (t or "")).replace("\\", "\\\\").replace('"', '\\"')


def archivo_taller(rel_p, titulo, act, bloques, nombre):
    """El archivo del taller que recibe lo que sale de un archivo vivo: cabecera, título y cada bloque con su encabezado."""
    cuerpo = "\n\n".join(f"{enc}\n\n{txt.strip()}" for enc, txt in bloques)
    return (f"---\nestado: borrador\nactualizado: {act}\n"
            f"aportacion: \"{yaml_linea(f'Lo que {nombre} decía antes de la 1.22 y salió de él al migrar; lo que siga valiendo va al Estatus o a Alcance.')}\"\n"
            f"basado_en:\n  - {rel_p}/{nombre}\n---\n\n# {titulo}: lo anterior a la 1.22\n\n{cuerpo}\n")


class Cerrojo:
    """Un cerrojo por archivo entre procesos de la misma computadora, el mismo que usa cerrar.py."""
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


def fecha_de(p):
    """Cuándo cambió p en la computadora (segundos). Con consola, su fecha de archivo; sin consola (--sin-consola, sobre la
    copia), la que registró espejo.py con device_list_dir, porque la de la copia es la de la traída; sin registro, None."""
    if SIN_CONSOLA:
        try:
            e = json.loads(pathlib.Path(str(RAIZ_COPIA).rstrip("/") + ".estado.json").read_text(encoding="utf-8"))
            r = e.get("registrados", {}).get(pathlib.Path(p).relative_to(RAIZ_COPIA).as_posix())
            return r["mtimeMs"] / 1000 if r else None
        except (OSError, ValueError, KeyError):
            return None
    try:
        return pathlib.Path(p).stat().st_mtime
    except OSError:
        return None
SIN_CONSOLA, RAIZ_COPIA = False, None


# ---------- main ----------
def raiz_en_consola(ruta):
    """La raíz en esta consola (1.25.3): la ruta tal cual si tiene guia.md; si no, la carpeta de $HOME/mnt que se llama
    como su último tramo o «<padre>--<tramo>», con guia.md, si hay exactamente una. Como abrir.py y el tablero."""
    p = pathlib.Path(ruta)
    if (p / "guia.md").exists():
        return p
    mnt = pathlib.Path(os.path.expanduser("~")) / "mnt"
    c = [d for d in (sorted(mnt.glob("*")) if mnt.is_dir() else []) if (d.name == p.name or d.name.endswith("--" + p.name)) and (d / "guia.md").exists()]
    return c[0] if len(c) == 1 else p



# ---------- las personas: «Quién es quién» (1.26) ----------
# La 1.25 lee las dos formas; la 1.26 pasa una raíz a la nueva (shared-memory/plugin-memoria/entregables/registro-de-personas.md,
# 3.5 y 3.6). La regla que manda: nadie pierde escritura ni lectura. Antes de escribir se calcula quién escribe en cada área, en
# guia.md y en cada proyecto con la forma vieja y con la nueva, con las mismas funciones que la sesión (context_core), y si
# alguien la pierde no se migra guia.md y se dice qué y dónde. «Quién la lee» no se toca hasta la 1.27: un plugin 1.19–1.21
# lee lo restringido ahí (revisión de la 1.26). Una cuenta sin nombre conocido no deja migrar guia.md hasta que se dé con
# --nombres (o «correo=?» para dejarla «? · correo», que conserva su escritura).

NOMBRE_CORREO = re.compile(r"([^,;(:|\n`*—–]+?)\s*\(\s*(" + CORREO.pattern + r")\s*\)")
LINEA_PERSONA = re.compile(r"^\s*[-*]?\s*\**\s*(?:colabora[n]?|responsable|due[ñn][oa])\s*\**\s*:", re.I)


def _tabla_areas(guia):
    """(cabecera, [(índice de línea en la sección, celdas)], match de la sección) de la primera tabla de «## Áreas»."""
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", guia, re.M | re.S)
    cab, filas, empezada = None, [], False
    for i, l in enumerate((m.group(1) if m else "").split("\n")):
        if not l.startswith("|"):
            if empezada:
                break
            continue
        empezada = True
        if re.match(r"^\|[\s:|-]+\|?\s*$", l):
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if cab is None:
            cab = c
        else:
            filas.append((i, c))
    return cab, filas, m


def _quien_responde(guia):
    m = re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", guia, re.M | re.S)
    return m.group(1) if m else ""


def _quien_participa(texto):
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", texto or "", re.M | re.S)
    return m.group(1) if m else ""


def personas_migradas(guia):
    """La guía ya tiene «Quién es quién» y su tabla, «Colabora»: las personas están en la forma de la 1.25."""
    cab = _tabla_areas(guia)[0] or []
    return registro_personas(guia)["hay"] and not any(re.sub(r"[*_`]", "", x).strip().lower() == "cuenta" for x in cab)


def escritura(guia, proyectos):
    """Quién escribe, como lo leen la sesión y el tablero: por área (responsable, colaboran, restringida), el contexto
    común y cada proyecto ({rel: cuentas de su «Colabora:»})."""
    reg = registro_personas(guia)
    cab, filas, _ = _tabla_areas(guia)
    areas = {}
    for _, c in filas:
        r, co, _ = fila_cuentas(cab, c, reg)
        areas[c[0].strip("`").rstrip("/")] = (frozenset(r), frozenset(co), area_restringida(c, cab))
    ctx = next((l for l in _quien_responde(guia).split("\n") if l.strip().lower().lstrip("-* ").startswith("contexto común")), "")
    ctx_c = set(cuentas_contexto(ctx, reg))
    if not ctx_c and not reg["hay"]:
        # como abrir.py en la forma vieja: sin cuenta entre paréntesis, la de las áreas cuyo responsable se llama igual
        n_ = clave_nombre(nombre_contexto(ctx))
        cc = columnas(cab or [])
        for _, c in filas:
            if n_ and cc["resp"] is not None and cc["resp"] < len(c) and clave_nombre(c[cc["resp"]]) == n_:
                ctx_c |= set(fila_cuentas(cab, c, reg)[0])
    return {"areas": areas, "contexto": frozenset(ctx_c),
            "proyectos": {rel: frozenset(colaboran_en(_quien_participa(tp), reg if reg["hay"] else None)) for rel, tp in proyectos.items()}}


def _matiz(celda):
    """Los paréntesis de una celda Responsable que no son una cuenta: «(de forma interina…)», «(Interino)», «(colabora X)»."""
    return [x for x in re.findall(r"\(([^)]*)\)", celda or "") if not CORREO.fullmatch(x.strip().lower())]


def registro_desde(guia, proyectos, nombres):
    """El registro que sale de la forma vieja: [[nombre o «?», [cuentas], cuenta de Drive o "", [alias], sin cuenta]], en
    el orden en que aparecen, y los avisos. El nombre de una cuenta sale del responsable de su fila (si la fila lleva un
    solo nombre y una sola cuenta antes de «colabora:»), del «(colabora Nombre, Nombre)» de esa celda emparejado en orden
    con las cuentas tras «colabora:», de «Nombre (correo)» en «Quién responde por qué» y en los «Colabora:» de los
    proyectos, o de --nombres. Un correo suelto en un «Colabora:» entra también, para que se pregunte su nombre. Dos
    grafías para una cuenta dan «?» y se preguntan; con --nombres, la que no se eligió queda como «también:»."""
    de, orden, avisos = {}, [], []
    def ver(c):
        c = c.lower()
        if c not in orden:
            orden.append(c)
        return c
    def par(n, c, donde):
        n = re.sub(r"[*_`]", "", n).strip(" :-—–")
        n = n if re.search(r"(?:^|\s)[A-ZÁÉÍÓÚÑ]\.$", n) else n.rstrip(" .")   # «Dani P.» conserva su punto
        if n and not CORREO.search(n) and not re.search(r"\s(?:y|e)\s|,", n):
            de.setdefault(ver(c), {}).setdefault(clave_nombre(n), (n, donde))
    cab, filas, _ = _tabla_areas(guia)
    cc = columnas(cab or [])
    sin_cuenta = []
    for _, c in filas:
        if cc["cuenta"] is None or cc["cuenta"] >= len(c):
            continue
        antes, despues, _ = cuentas(c[cc["cuenta"]])
        partes_ = PALABRA_COLABORA.split(c[cc["cuenta"]], maxsplit=1)
        orden_d = list(dict.fromkeys(x.lower() for x in CORREO.findall(partes_[1]))) if len(partes_) > 1 else []
        for x in sorted(antes) + orden_d:
            ver(x)
        resp = c[cc["resp"]] if cc["resp"] is not None and cc["resp"] < len(c) else ""
        limpio = re.sub(r"\s*\([^)]*\)", "", resp).strip()
        if len(antes) == 1:
            par(limpio, next(iter(antes)), f"responsable de {c[0]}")
        elif not antes and limpio and not CORREO.search(limpio) and not re.search(r"\s(?:y|e)\s|,", limpio):
            sin_cuenta.append(limpio)
        for mz in _matiz(resp):
            mm = re.match(r"^\s*colabora[n]?\s*:?\s*(.+)$", mz, re.I)
            if mm:
                ns = [x.strip(" .") for x in re.split(r",|\s+y\s+|\s+e\s+", mm.group(1)) if x.strip(" .")]
                if len(ns) == len(orden_d):
                    for n_, c_ in zip(ns, orden_d):
                        par(n_, c_, f"«(colabora …)» de {c[0]}")
    drive = {}
    for l in _quien_responde(guia).split("\n"):
        s = l.strip().lstrip("-* ")
        if re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
            for tramo in re.split(r"[,;·]|\s+y\s+", s.split(":", 1)[1].lower()):
                cs = CORREO.findall(tramo)
                if len(cs) == 2:
                    drive[ver(cs[0])] = cs[1]
                elif tramo.strip():
                    avisos.append(f"«En Drive:» no se entiende en «{tramo.strip()[:60]}»: esa cuenta de Drive no pasa al registro")
            continue
        if re.match(r"^\**\s*servidor\s*\**\s*:", s, re.I):
            continue   # la cuenta del servidor (1.26.1) no es una persona: no va a «Quién es quién»
        cs = CORREO.findall(s.lower())
        if len(cs) == 1 and ":" in s:
            par(nombre_contexto(s), ver(cs[0]), "Quién responde por qué")
    for rel, tp in sorted(proyectos.items()):
        for l in _quien_participa(tp).split("\n"):
            if LINEA_PERSONA.match(l):
                resto = l.split(":", 1)[1]
                for n, c in NOMBRE_CORREO.findall(resto):
                    par(n, c, rel)
                for c in CORREO.findall(NOMBRE_CORREO.sub("", resto)):
                    ver(c)
    elegidos = {c: n for c, n in (nombres or {}).items()}
    personas, por_nombre = [], {}
    for c in orden:
        ns = de.get(c, {})
        if c in elegidos:
            n = elegidos[c]
            alias = [v[0] for k, v in ns.items() if n != "?" and k != clave_nombre(n)]
        else:
            if len(ns) > 1:
                avisos.append(f"{c} sale con dos nombres ({', '.join(f'«{n}» en {d}' for n, d in ns.values())}): queda «?» hasta que digas cuál; el otro quedará como «también:»")
            n = next(iter(ns.values()))[0] if len(ns) == 1 else "?"
            alias = []
        k = clave_nombre(n) if n != "?" else None
        if k and k in por_nombre:
            por_nombre[k][1].append(c)   # la misma persona con dos cuentas
            por_nombre[k][3] += [a for a in alias if a not in por_nombre[k][3]]
        else:
            p_ = [n, [c], "", alias, False]
            personas.append(p_)
            if k:
                por_nombre[k] = p_
    for p_ in personas:
        p_[2] = next((drive[c] for c in p_[1] if c in drive and drive[c] not in p_[1]), "")
    for n in sin_cuenta:
        if clave_nombre(n) not in por_nombre:
            personas.append([n, [], "", [], True]); por_nombre[clave_nombre(n)] = personas[-1]
            avisos.append(f"«{n}» es responsable de un área sin cuenta: entra como «sin cuenta» y no escribe, como hasta ahora; si escribe alguien por ella, su línea lleva «registra: Nombre»")
    return personas, avisos


def faltan_nombres(personas, nombres):
    return [c for n, cs, *_ in personas if n == "?" for c in cs if (nombres or {}).get(c) != "?"]


def lineas_registro(personas):
    out = []
    for n, cs, d, alias, sin in personas:
        campos = [n] + cs + (["sin cuenta"] if sin else []) + ([f"en Drive: {d}"] if d else []) + ([f"también: {', '.join(alias)}"] if alias else [])
        out.append("- " + " · ".join(campos) + "\n")
    return "".join(out)


PARRAFO_AREAS = ("Responsable y Colabora llevan nombres de «Quién es quién», donde está la cuenta con la que cada persona trabaja con la IA: "
                 "es lo que permite comprobar quién escribe en cada área.")


def guia_con_personas(guia, personas):
    """guia.md en la forma de la 1.25, o None si no tiene la tabla de áreas: «Quién es quién» antes de «Cómo conectarte»,
    la columna «Cuenta» pasa a «Colabora» con nombres, el matiz del responsable va a «Qué es» (y si no hay «Qué es», el
    responsable se queda como estaba), el párrafo de debajo de la tabla que explicaba «Cuenta» dice dónde está ahora, y
    salen los correos de «Quién responde por qué» y la línea «En Drive:». «Quién la lee» no se toca. Al final, «Versión
    mínima del plugin»."""
    nombre_de_ = {c: n for n, cs, *_ in personas for c in cs if n != "?"}
    cab, filas, m = _tabla_areas(guia)
    if m is None or cab is None:
        return None
    cc = columnas(cab)
    lineas = m.group(1).split("\n")
    i_que = next((i for i, x in enumerate(cab) if re.sub(r"[*_`]", "", x).strip().lower() in ("qué es", "que es")), None)
    if cc["cuenta"] is not None:
        hdr = next(i for i, l in enumerate(lineas) if l.startswith("|"))
        cab2 = list(cab); cab2[cc["cuenta"]] = "Colabora"
        lineas[hdr] = "| " + " | ".join(cab2) + " |"
        for i, c in filas:
            c = list(c)
            nuevos = []
            if cc["cuenta"] < len(c):
                partes_ = PALABRA_COLABORA.split(c[cc["cuenta"]], maxsplit=1)
                orden_ = list(dict.fromkeys(x.lower() for x in CORREO.findall(partes_[1]))) if len(partes_) > 1 else []
                nuevos = [nombre_de_.get(x, x) for x in orden_]
                c[cc["cuenta"]] = ", ".join(nuevos)
            if cc["resp"] is not None and cc["resp"] < len(c):
                mz = _matiz(c[cc["resp"]])
                limpio = re.sub(r"\s*\([^)]*\)", "", c[cc["resp"]]).strip()
                # «(colabora X)» ya está en Colabora si sus nombres son los mismos; lo demás va a «Qué es»
                resto = [x for x in mz if not (re.match(r"^\s*colabora", x, re.I) and all(
                    any(clave_nombre(y) == clave_nombre(n_) for y in nuevos) for n_ in re.split(r",|\s+y\s+|\s+e\s+", re.sub(r"^\s*colabora[n]?\s*:?", "", x, flags=re.I)) if n_.strip()))]
                if not resto:
                    c[cc["resp"]] = limpio
                elif i_que is not None and i_que < len(c):
                    c[i_que] = c[i_que].rstrip(" .") + " (" + "; ".join(resto) + ")"
                    c[cc["resp"]] = limpio
            lineas[i] = "| " + " | ".join(c) + " |"
    # el párrafo que explicaba la columna «Cuenta» (en las plantillas 1.22–1.24, partido en varias líneas): entero
    out, saltar = [], False
    for l in lineas:
        if saltar:
            if not l.strip() or l.startswith(("|", "#")):
                saltar = False
                out.append(l)
            continue
        if re.match(r"^\s*(?:La cuenta es\b|La columna «?Cuenta»?)", l):
            out.append(PARRAFO_AREAS); saltar = True; continue
        out.append(l)
    t = guia[:m.start(1)] + "\n".join(out) + guia[m.end(1):]
    mq = re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", t, re.M | re.S)
    if mq:
        out = []
        for l in mq.group(1).split("\n"):
            s = l.strip().lstrip("-* ")
            if re.match(r"^(en\s+)?(google\s+)?drive\s*:", s, re.I):
                continue
            l = NOMBRE_CORREO.sub(lambda x: x.group(1) if clave_nombre(nombre_de_.get(x.group(2).lower(), "")) == clave_nombre(x.group(1)) else x.group(0), l)
            out.append(l)
        t = t[:mq.start(1)] + "\n".join(out) + t[mq.end(1):]
    if not registro_personas(t)["hay"]:
        sec_ = "## Quién es quién\n" + lineas_registro(personas) + "\n"
        mc = re.search(r"^##\s+(Cómo conectarte|Versión del método)\s*$", t, re.M)
        t = (t[:mc.start()] + sec_ + t[mc.start():]) if mc else (t.rstrip("\n") + "\n\n" + sec_)
    return con_version_minima(t)


def con_version_minima(t):
    """guia.md con «Versión mínima del plugin» de esta estructura: si ya pide esa o una más nueva, tal cual; si pide una
    anterior o no se deja leer, se reescribe la sección; si no la hay, al final. Lee como la puerta (context_core.minimum)."""
    declarada, v = minimum_plugin_version(t)
    if declarada and v is not None and v >= tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split(".")):
        return t
    if declarada:
        heads = list(re.finditer(r"^[ \t]*#{1,6}[ \t]*(.*?)[ \t#]*$", t, re.M))
        for i, h in enumerate(heads):
            if minimum_plugin_version(h.group(0) + "\n1.0.0\n")[0]:
                fin = heads[i + 1].start() if i + 1 < len(heads) else len(t)
                return t[:h.start()] + seccion_minima() + ("\n" if t[fin:].strip() else "") + t[fin:]
    return t.rstrip("\n") + "\n\n" + seccion_minima()


def proyecto_con_personas(tp, reg):
    """En «Quién participa» de un proyecto.md, «Nombre (correo)» queda «Nombre» cuando el registro da ese correo a ese
    nombre o a uno de sus «también:» (entonces con el nombre del registro), y un correo suelto pasa a su nombre; un alta
    provisional (alguien que no está en el registro) se queda."""
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", tp or "", re.M | re.S)
    if not m or not reg["hay"]:
        return tp
    def es_suyo(p_, n):
        return p_ and p_["nombre"] != "?" and clave_nombre(n) in {clave_nombre(x) for x in [p_["nombre"]] + list(p_.get("alias") or [])}
    def limpia(l):
        if not LINEA_PERSONA.match(l):
            return l
        et, resto = l.split(":", 1)
        def nc(x):
            p_ = reg["cuenta"].get(x.group(2).lower())
            if not es_suyo(p_, x.group(1)):
                return x.group(0)
            pre = re.match(r"^\s*", x.group(1)).group(0)
            return pre + p_["nombre"]
        resto = NOMBRE_CORREO.sub(nc, resto)
        def suelto(x):
            p_ = reg["cuenta"].get(x.group(0).lower())
            return p_["nombre"] if p_ and p_["nombre"] != "?" else x.group(0)
        resto = re.sub(r"(?<![(\w.+'-])" + CORREO.pattern + r"(?!\s*\))", suelto, resto)
        return et + ":" + resto
    cuerpo = "\n".join(limpia(l) for l in m.group(1).split("\n"))
    return tp[:m.start(1)] + cuerpo + tp[m.end(1):]


def area_con_personas(ta, reg):
    """(area.md, avisos): «Quién participa» sin las líneas «Responsable:», «Dueño:» o «Colabora:» que solo dicen nombres
    del registro, con una línea que dice dónde están; lo que sigue al nombre tras un punto («Consumen esta área…») se
    queda como línea propia. Una línea con algo más (un paréntesis, una persona de fuera, una frase pegada) se queda
    entera y se avisa: no se pierde nada."""
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", ta or "", re.M | re.S)
    if not m or not personas_en_area(ta):
        return ta, []
    resto, avisos, quitadas = [], [], 0
    for l in m.group(1).split("\n"):
        if not LINEA_PERSONA.match(l):
            resto.append(l); continue
        cola = re.split(r"(?<=[^\s.]{2})\.\s+(?=[A-ZÁÉÍÓÚÑ¿«`])", l.split(":", 1)[1].strip(), maxsplit=1)
        nombres_ = [x.strip(" .*") for x in re.split(r"[,;]", cola[0]) if x.strip(" .*")]
        if nombres_ and all(persona(n_, reg) is not None for n_ in nombres_) and "(" not in cola[0]:
            quitadas += 1
            if len(cola) > 1 and cola[1].strip():
                resto.append(cola[1].strip())
        else:
            resto.append(l)
            avisos.append(f"«{l.strip()[:80]}» lleva algo más que nombres de «Quién es quién»: se queda como está")
    if not quitadas:
        return ta, avisos
    cuerpo = "Responsable y colaboradores: en la tabla de áreas de guia.md.\n" + "\n".join(resto).strip("\n")
    fin = ta[m.end(1):]
    return (ta[:m.start(1)] + cuerpo.rstrip("\n") + "\n" + ("\n" + fin.lstrip("\n") if fin.strip() else "")), avisos


def diferencias(antes, despues):
    """(pierde, gana): lo que cambiaría de quién escribe. Una cuenta que gana escritura en un proyecto porque su
    «Colabora:» la nombraba sin correo y ahora el registro la reconoce va en «gana»: es lo que la línea quería decir, y
    se dice. Perder, nunca."""
    pierde, gana = [], []
    for s, (r, co, rs) in antes["areas"].items():
        r2, co2, rs2 = despues["areas"].get(s, (frozenset(), frozenset(), True))
        if r != r2 or co != co2:
            pierde.append(f"{s}: escribe {', '.join(sorted(r | co)) or 'nadie'} y pasaría a {', '.join(sorted(r2 | co2)) or 'nadie'} (su fila de la tabla de áreas)")
        if rs != rs2:
            pierde.append(f"{s}: pasaría de {'restringida' if rs else 'abierta'} a {'restringida' if rs2 else 'abierta'}")
    if antes["contexto"] != despues["contexto"]:
        pierde.append(f"contexto común: {', '.join(sorted(antes['contexto'])) or 'nadie'} pasaría a {', '.join(sorted(despues['contexto'])) or 'nadie'} («Contexto común» de guia.md)")
    for rel, a in antes["proyectos"].items():
        d = despues["proyectos"].get(rel, frozenset())
        if a - d:
            pierde.append(f"{rel}: dejarían de colaborar {', '.join(sorted(a - d))} (su línea «Colabora:» de proyecto.md)")
        if d - a:
            gana.append(f"{rel}: «Colabora:» nombraba sin su correo a quien ahora el registro reconoce ({', '.join(sorted(d - a))}): pasa a colaborar")
    return pierde, gana


def atrasados(raiz, hoy, dias, excluir):
    """[(nombre, versión)] de quienes cerraron sesión en algún proyecto en los últimos `dias` días con un plugin anterior a
    la estructura actual, por su última «Sesión de: Nombre · plugin X.Y.Z». Las entradas que no son sesiones («(migracion)»,
    «(tarea)», «(tablero)», «(mantenimiento)») no cuentan, ni las del servidor (no tiene plugin), y el nombre se corta en la primera coma. Solo se mira el principio de
    cada sesiones.md, donde están las entradas recientes. Devuelve también si faltó alguno (sin consola, la copia)."""
    desde = (datetime.date.fromisoformat(hoy) - datetime.timedelta(days=dias)).isoformat()
    minima = tuple(int(x) for x in VERSION_MINIMA_ESTRUCTURA.split("."))
    ult, faltan = {}, 0
    for pm in sorted(raiz.glob("*/*/proyecto.md")):
        try:
            with open(pm.parent / "sesiones.md", encoding="utf-8-sig", errors="replace") as f_:
                txt = f_.read(16384)
        except OSError:
            faltan += 1; continue
        for m in re.finditer(r"^## (20\d\d-\d\d-\d\d)([^\n]*)\n(.*?)(?=^## |\Z)", txt, re.M | re.S):
            if m.group(1) < desde:
                break
            if not es_sesion(m.group(2)):   # ni migraciones, ni tareas, ni el tablero, ni el mantenimiento (1.26.8)
                continue
            s = re.search(r"^Sesi[oó]n de:\s*(.+?)\s+·\s+plugin\s+(\d+(?:\.\d+)+)", m.group(3), re.M)
            if s:
                n = s.group(1).split(",")[0].strip()
                if n not in ult or m.group(1) > ult[n][0]:
                    ult[n] = (m.group(1), s.group(2))
    return sorted((n, v) for n, (f, v) in ult.items() if n not in excluir and tuple(int(x) for x in v.split(".")) < minima), faltan



def main(argv):
    if len(argv) < 2 or "--cuenta" not in argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    raiz = pathlib.Path(argv[1]) if "--sin-consola" in argv else raiz_en_consola(argv[1])
    global SIN_CONSOLA, RAIZ_COPIA
    SIN_CONSOLA, RAIZ_COPIA = "--sin-consola" in argv, raiz
    if not (raiz / "guia.md").is_file():
        print("La raíz es la carpeta con guia.md y metodo.md.", file=sys.stderr)
        return 2
    op = lambda k, d=None: argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else d
    cuenta = (op("--cuenta") or "").strip().lower()
    plan = "--plan" in argv
    version = op("--plugin", "1.22")
    tz = zona_horaria(raiz)
    hoy = datetime.datetime.now(tz).date().isoformat()

    guia, _ = leer(raiz / "guia.md")
    # la versión mínima del plugin de la raíz (1.26): por debajo, ni la migración escribe (revisión de la 1.26)
    _puede, _minima, _motivo = puerta_de_escritura(ESTE_PLUGIN, guia)
    if not _puede:
        print(json.dumps({"error": _motivo, "solo_lectura": True, "version_minima": _minima, "plugin": ESTE_PLUGIN}, ensure_ascii=False))
        return 6
    reg_ = registro_personas(guia)
    m = re.search(r"^##\s+Áreas\s*\n(.*?)(?=^##\s|\Z)", guia, re.M | re.S)
    areas, col = [], None
    for l in (m.group(1) if m else "").split("\n"):
        if not l.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", l):
            if col is not None and not l.startswith("|"):
                break   # solo la primera tabla de la sección
            continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if col is None:
            cc = columnas(c); cab_ = c
            col = {"resp": cc["resp"] if cc["resp"] is not None else 2, "cuenta": cc["cuenta"] if cc["cuenta"] is not None else 3}
            continue
        if len(c) > max(col.values()):
            # restringida con la regla de abrir.py, de context_core (arriba): «Acceso» si la hay; si no, o si no dice Abierta ni
            # Restringida, restringida con «Colabora» (1.25) y si no «Quién la lee». Hasta la 1.25.2 aquí faltaba lo de «Colabora»
            restr = area_restringida(c, cab_)
            _fc = fila_cuentas(cab_, c, reg_)
            areas.append({"slug": c[0].strip("`").rstrip("/"), "nombre": re.sub(r"\s*\([^)]*\)", "", c[col["resp"]]).strip(),
                          "responsables": _fc[0], "colaboran": _fc[1], "restringida": restr})
    ctx = ""
    for l in (re.search(r"^##\s+Quién responde por qué\s*\n(.*?)(?=^##\s|\Z)", guia, re.M | re.S) or [None, ""])[1].split("\n"):
        if l.strip().lower().lstrip("-* ").startswith("contexto común"):
            ctx = l
    # como abrir.py: la cuenta entre paréntesis en «Contexto común»; sin ella, la de las áreas cuyo responsable se llama igual
    cuenta_ctx = cuentas_contexto(ctx, reg_)
    nombre_ctx = re.sub(r"\s*\([^)]*\)", "", ctx.split(":", 1)[-1]).strip().rstrip(".").strip().lower()
    es_resp = cuenta in cuenta_ctx or (not cuenta_ctx and bool(nombre_ctx) and any(cuenta in a["responsables"] and a["nombre"].lower() == nombre_ctx for a in areas))
    propias = [a for a in areas if cuenta in a["responsables"]]
    nombre = op("--nombre") or nombre_de(cuenta, reg_) or (propias[0]["nombre"] if propias else cuenta)
    # el responsable de contexto migra todas las áreas con carpeta, también las de otros responsables y las restringidas
    # (1.22.1): es quien administra la carpeta y su dueño en Drive, y lo peor que puede pasar es que algo se quede sin migrar
    def motivo_ajena(a):
        return "sin carpeta en esta computadora" if not (raiz / a["slug"]).is_dir() else None
    mias = [a for a in areas if (cuenta in a["responsables"] and (raiz / a["slug"]).is_dir()) or (es_resp and cuenta not in a["responsables"] and not motivo_ajena(a))]
    salida = {"plan": plan, "hoy": hoy, "conflictos": [], "fallidos": [], "entradas": [], "resumen": {},
              "areas": [a["slug"] for a in mias], "ajenas": [a["slug"] for a in mias if cuenta not in a["responsables"]],
              "guia": False, "pendientes": [{"area": a["slug"], "motivo": motivo_ajena(a) if es_resp else "de otra cuenta: la migra su responsable"}
                                           for a in areas if a not in mias and cuenta not in a["responsables"]],
              "nuevos": [], "renombrados": [], "archivos": {}}
    # lo que se va a escribir: cada entrada es (ruta relativa, función texto→texto nuevo, o texto entero si es nuevo)
    # el orden importa: taller antes que proyecto.md, y la entrada de la bitácora al final
    tareas = []

    def anotar(rel, cambios):
        if cambios:
            salida["archivos"][rel] = cambios

    if es_resp:
        cambios = []
        nuevo = migrar_guia(guia, cambios)
        if nuevo != guia:
            salida["guia"] = True; anotar("guia.md", cambios)
            tareas.append(("guia.md", lambda t: migrar_guia(t, [])))

    for a in mias:
        carpeta = raiz / a["slug"]
        if not carpeta.is_dir():
            continue
        try:
            proyectos = sorted(d for d in carpeta.iterdir() if d.is_dir() and not d.name.startswith(".") and (d / "proyecto.md").is_file())
        except OSError as ex:
            salida["fallidos"].append({"ruta": a["slug"], "motivo": str(ex)}); continue
        # los proyectos declarados restringidos en el índice del área no llevan línea en su Estatus (contrato, sección 2)
        try:
            ta0, _ = leer(carpeta / "area.md")
        except (OSError, UnicodeDecodeError):
            ta0 = ""
        restringidos = set(re.findall(r"^- `([^`/]+)/?`\s*[—–:-]?\s*[\W_]*restringid[oa]\b", sec(partir(ta0)[2], "Proyectos") or "", re.M | re.I))
        frases, proy_area = [], []
        ajena = cuenta not in a["responsables"]
        en_uso = []
        for d in proyectos:
            rel_p = d.relative_to(raiz).as_posix()
            hecho = []
            try:
                tp, _ = leer(d / "proyecto.md")
            except (OSError, UnicodeDecodeError) as ex:
                salida["fallidos"].append({"ruta": rel_p + "/proyecto.md", "motivo": str(ex)}); continue
            # el cerrojo solo vale en esta computadora: en un área de otro responsable, un proyecto que alguien tocó hace
            # menos de EN_USO_MIN minutos puede estar abierto en otra máquina, y se deja para la siguiente apertura (1.22.2).
            # Solo si todavía tiene algo que migrar: lo ya migrado (también por esta misma migración hace un momento) no se
            # toca y no frena; y la fecha tiene que ser pasada: una futura es un reloj desfasado, y se dice aparte
            if ajena and (marcas_anteriores(tp[len(partir(tp)[0]):], "proyecto") or any((d / f).is_file() for f in ARCHIVOS_ANTERIORES)):
                reciente, futuro = [], []
                for n in ("proyecto.md", "sesiones.md"):
                    t = fecha_de(d / n)
                    if t is None:
                        continue
                    if t > time.time() + 60:
                        futuro.append(n)
                    elif time.time() - t < EN_USO_MIN * 60:
                        reciente.append(n)
                if reciente or futuro:
                    en_uso.append(f"{d.name} ({', '.join(reciente)}: cambió hace menos de {EN_USO_MIN} minutos)" if reciente
                                  else f"{d.name} ({', '.join(futuro)}: su fecha está en el futuro, un reloj desfasado)")
                    continue
            destino = d / "taller" / "estado-anterior.md"
            mover = not destino.exists()
            cambios = []
            nuevo, aparte = migrar_proyecto(tp, cambios, mover_estado=mover)
            if not mover and sec(partir(tp)[2], "Estado actual") is not None:
                salida["conflictos"].append({"ruta": rel_p + "/taller/estado-anterior.md", "motivo": "ya existía: «Estado actual» se queda en proyecto.md; lo demás se migró"})
            if nuevo != tp:
                anotar(rel_p + "/proyecto.md", cambios); hecho += cambios
                taller_rel = None
                if aparte:
                    act = clave_cabecera(tp, "actualizado") or hoy
                    titulo = (re.search(r"^# (.+)$", tp, re.M) or [None, d.name])[1]
                    taller_rel = rel_p + "/taller/estado-anterior.md"
                    tareas.append((taller_rel, archivo_taller(rel_p, titulo, act, aparte, "proyecto.md"))); salida["nuevos"].append(taller_rel)
                tareas.append((rel_p + "/proyecto.md", (lambda mv: (lambda t: migrar_proyecto(t, [], mover_estado=mv)[0]))(mover), taller_rel))
                proy_area.append(rel_p + "/proyecto.md")
            if not cerrado_en(tp) and d.name not in restringidos:
                fr = frase_proyecto(nuevo)
                if fr:
                    frases.append((d.name, fr))
            for sub in ("fuentes", "restringido"):
                v, n_ = d / sub / "enlaces.md", d / sub / "inventario.md"
                if v.is_file():
                    if n_.exists():
                        salida["conflictos"].append({"ruta": f"{rel_p}/{sub}/enlaces.md", "motivo": "ya hay un inventario.md al lado: no se pisa; juntarlos a mano"})
                    else:
                        salida["renombrados"].append([f"{rel_p}/{sub}/enlaces.md", f"{rel_p}/{sub}/inventario.md"]); hecho.append("inventario")
            for sub in ("entregables", "taller"):
                for dp, dn, fn in os.walk(d / sub):
                    dn[:] = [x for x in dn if not x.startswith(".")]
                    for f in fn:
                        if not f.endswith(".md") or f.startswith("."):
                            continue
                        p = pathlib.Path(dp) / f
                        rel = p.relative_to(raiz).as_posix()
                        try:
                            t, _ = leer(p)
                        except (OSError, UnicodeDecodeError) as ex:
                            salida["fallidos"].append({"ruta": rel, "motivo": str(ex)}); continue
                        if migrar_cabecera(t) != t:
                            anotar(rel, ["cabecera: afirma → aportacion, basado_en a inventario.md"]); hecho.append("cabecera")
                            tareas.append((rel, migrar_cabecera))
            if hecho:
                entrada = (f"## {hoy} (migracion)\nTema: la estructura del método pasa a la de la 1.22.\n"
                           f"Avances: secciones, claves y archivos renombrados por el plugin, sin cambiar contenido"
                           + ("; lo que salió de proyecto.md quedó en taller/estado-anterior.md" if any(k == rel_p + "/taller/estado-anterior.md" for k, *_ in tareas) else "")
                           + f".\nSesión de: {nombre}" + ("" if cuenta in a["responsables"] else f", responsable de contexto, por {a['nombre'] or 'el responsable del área'}")
                           + f" · plugin {version}" + (" · sin consola" if "--sin-consola" in argv else ""))
                # la entrada dice que se migró: solo si proyecto.md quedó escrito (si no, no se migró y no se registra)
                tareas.append((rel_p + "/sesiones.md#entrada", entrada, [rel_p + "/proyecto.md"] if rel_p + "/proyecto.md" in salida["archivos"] else None))
        pa = carpeta / "area.md"
        if en_uso:
            # sin todos sus proyectos, area.md no se migra: la pregunta vuelve y la siguiente apertura completa lo que falta
            salida["pendientes"].append({"area": a["slug"], "motivo": f"en uso: {'; '.join(en_uso)}; puede estar en sesión en otra computadora y se completa en la siguiente apertura"})
            salida["areas"].remove(a["slug"]); salida["ajenas"].remove(a["slug"])
        if pa.is_file() and not en_uso:
            try:
                ta, _ = leer(pa)
            except (OSError, UnicodeDecodeError) as ex:
                salida["fallidos"].append({"ruta": a["slug"] + "/area.md", "motivo": str(ex)}); continue
            cambios = []
            nuevo, aparte = migrar_area(ta, carpeta, cambios, frases)
            if nuevo != ta:
                anotar(a["slug"] + "/area.md", cambios)
                taller_rel = None
                if aparte:
                    # el bloque que no ganó va al taller del primer proyecto del área: el área no tiene taller propio
                    if proyectos:
                        dp0 = proyectos[0]
                        taller_rel = dp0.relative_to(raiz).as_posix() + "/taller/estatus-anterior-del-area.md"
                        if (raiz / taller_rel).exists():
                            salida["conflictos"].append({"ruta": taller_rel, "motivo": "ya existía: el bloque de estatus que no ganó no se guardó"}); taller_rel = None
                        else:
                            tareas.append((taller_rel, archivo_taller(a["slug"], a["slug"], clave_cabecera(ta, "actualizado") or hoy, [("## Estatus del área que no ganó al fundir", aparte)], "area.md"))); salida["nuevos"].append(taller_rel)
                    else:
                        salida["conflictos"].append({"ruta": a["slug"] + "/area.md", "motivo": "había dos bloques de estatus y el área no tiene proyectos donde guardar el que no ganó"})
                # area.md, que la apertura usa para dar el área por migrada, va al final y solo si todos sus proyectos
                # quedaron escritos: un proyecto que falló deja el área en la estructura anterior y la pregunta vuelve
                tareas.append((a["slug"] + "/area.md", (lambda cp, fr: (lambda t: migrar_area(t, cp, [], fr)[0]))(carpeta, frases), ([taller_rel] if taller_rel else []) + proy_area))

    # --- las personas (1.26): «Quién es quién» ---
    nombres = {}
    for par_ in (op("--nombres") or "").split(","):
        if "=" in par_:
            c_, n_ = par_.split("=", 1)
            if CORREO.fullmatch(c_.strip().lower()) and n_.strip():
                nombres[c_.strip().lower()] = n_.strip()
    sp = {"migrada": personas_migradas(guia)}
    reg_nuevo = None
    todos_proy = {}
    mias_slugs = {a["slug"] for a in mias}

    def ajeno_en_uso(rel_p):
        """Un proyecto de otro responsable tocado hace menos de EN_USO_MIN minutos: puede estar en sesión en otra computadora."""
        d = raiz / rel_p
        for n in ("proyecto.md", "sesiones.md"):
            t_ = fecha_de(d / n)
            if t_ is not None and (t_ > time.time() + 60 or time.time() - t_ < EN_USO_MIN * 60):
                return True
        return False

    if "--personas" in argv:
        for a in areas:
            try:
                ds = sorted(d for d in (raiz / a["slug"]).iterdir() if d.is_dir() and not d.name.startswith(".") and (d / "proyecto.md").is_file())
            except OSError:
                continue
            for d in ds:
                try:
                    todos_proy[d.relative_to(raiz).as_posix()] = leer(d / "proyecto.md")[0]
                except (OSError, UnicodeDecodeError):
                    pass
    if "--personas" not in argv:
        pass   # la estructura de la 1.22 sola: las personas se migran con su propia pregunta (migracion.md, «Las personas»)
    elif es_resp and not sp["migrada"]:
        salida["personas"] = sp
        incompleta = []
        if SIN_CONSOLA:
            # sin consola, la regla «nadie pierde escritura» solo vale si la copia tiene todos los proyectos (revisión de la 1.26)
            try:
                listados = [l.strip().strip("/") for l in pathlib.Path(op("--listado") or "").read_text(encoding="utf-8").split("\n") if l.strip().endswith("proyecto.md")]
            except OSError:
                listados = None
            incompleta = ["falta --listado con los proyecto.md de toda la raíz"] if listados is None else [x for x in listados if x[:-len("/proyecto.md")] not in todos_proy]
        g1 = migrar_guia(guia, [])
        personas_, avisos_ = registro_desde(g1, todos_proy, nombres)
        _yo = {nombre} | {a["nombre"] for a in areas if cuenta in a["responsables"]}
        atr, sin_ses = atrasados(raiz, hoy, 60, _yo)
        sp.update({"registro": lineas_registro(personas_), "faltan_nombres": faltan_nombres(personas_, nombres), "avisos": avisos_,
                   "atrasados": [f"{n} ({v})" for n, v in atr], **({"atrasados_incompleto": sin_ses} if sin_ses else {})})
        g2 = guia_con_personas(g1, personas_)
        if incompleta:
            sp["no_se_migra"] = ["sin consola, la copia no tiene todos los proyectos que hay que comprobar: " + ", ".join(incompleta[:8]) + ("…" if len(incompleta) > 8 else "")]
        elif g2 is None:
            sp["no_se_migra"] = ["guia.md no tiene la tabla de áreas: no hay de dónde sacar quién escribe"]
        elif sp["faltan_nombres"]:
            sp["no_se_migra"] = ["faltan los nombres de " + ", ".join(sp["faltan_nombres"]) + ": repite con --nombres correo=Nombre,correo=Nombre (o correo=? para dejarla «? · correo»)"]
        else:
            reg2 = registro_personas(g2)
            pierde, gana = diferencias(escritura(g1, todos_proy), escritura(g2, {r: proyecto_con_personas(x, reg2) for r, x in todos_proy.items()}))
            if pierde:
                sp["no_se_migra"] = ["cambiaría quién escribe: " + "; ".join(pierde)]
            else:
                sp["gana"] = gana
                reg_nuevo = reg2
                anotar("guia.md", salida["archivos"].get("guia.md", []) + ["guia.md: «Quién es quién», «Colabora» con nombres y la versión mínima del plugin " + VERSION_MINIMA_ESTRUCTURA])
                salida["guia"] = True
                tareas.append(("guia.md#personas", (lambda ps: (lambda x: guia_con_personas(x, ps) or x))(personas_)))
    elif sp["migrada"]:
        salida["personas"] = sp
        reg_nuevo = reg_
        if es_resp and con_version_minima(guia) != guia:
            # montada ya con «Quién es quién», o migrada a mano: falta que pida el plugin que la lee
            anotar("guia.md", salida["archivos"].get("guia.md", []) + ["guia.md: la versión mínima del plugin " + VERSION_MINIMA_ESTRUCTURA])
            salida["guia"] = True
            tareas.append(("guia.md#minima", con_version_minima))
            # quién se queda sin escribir hasta actualizar, para avisarle antes del sí (1.26.8: subir la mínima avisa igual)
            _yo = {nombre} | {a["nombre"] for a in areas if cuenta in a["responsables"]}
            atr, sin_ses = atrasados(raiz, hoy, 60, _yo)
            sp.update({"atrasados": [f"{n} ({v})" for n, v in atr], **({"atrasados_incompleto": sin_ses} if sin_ses else {})})
    else:
        salida["personas"] = {**sp, "no_se_migra": ["guia.md la migra el responsable de contexto; hasta entonces, nada de las personas"]}
    if reg_nuevo is not None:
        guia_dep = ["guia.md#personas"] if not sp["migrada"] else None
        sp.setdefault("avisos", [])
        for a in areas:
            if a["slug"] not in mias_slugs:
                continue
            ajena = cuenta not in a["responsables"]
            en_uso_area = False
            for rel_p, tp in sorted(todos_proy.items()):
                if not rel_p.startswith(a["slug"] + "/"):
                    continue
                nuevo = proyecto_con_personas(tp, reg_nuevo)
                if nuevo == tp:
                    continue
                if ajena and ajeno_en_uso(rel_p):
                    en_uso_area = True
                    salida["pendientes"].append({"area": a["slug"], "motivo": f"{rel_p}: en uso (cambió hace menos de {EN_USO_MIN} minutos); sus personas se migran en una apertura más tarde"})
                    continue
                antes_ = colaboran_en(_quien_participa(tp), reg_nuevo if sp["migrada"] else None)
                if antes_ - colaboran_en(_quien_participa(nuevo), reg_nuevo):
                    salida["pendientes"].append({"area": a["slug"], "motivo": f"{rel_p}: quitar los correos de «Colabora:» cambiaría quién escribe; se deja como está"})
                    continue
                anotar(rel_p + "/proyecto.md", salida["archivos"].get(rel_p + "/proyecto.md", []) + ["Quién participa: nombres de «Quién es quién», sin correos"])
                tareas.append((rel_p + "/proyecto.md#personas", (lambda rg: (lambda x: proyecto_con_personas(x, rg)))(reg_nuevo), guia_dep))
                entrada = (f"## {hoy} (migracion)\nTema: las personas pasan a «Quién es quién» de guia.md (1.26).\n"
                           f"Avances: los nombres de «Quién participa» sin sus correos, que viven en el registro; nadie pierde escritura.\n"
                           f"Sesión de: {nombre}" + ("" if not ajena else f", responsable de contexto, por {a['nombre'] or 'el responsable del área'}")
                           + f" · plugin {version}" + (" · sin consola" if SIN_CONSOLA else ""))
                tareas.append((rel_p + "/sesiones.md#entrada", entrada, [rel_p + "/proyecto.md#personas"]))
            pa_ = raiz / a["slug"] / "area.md"
            try:
                ta_ = leer(pa_)[0]
            except (OSError, UnicodeDecodeError):
                continue
            nuevo_a, av_a = area_con_personas(ta_, reg_nuevo)
            sp["avisos"] += [f"{a['slug']}/area.md: {x}" for x in av_a]
            if nuevo_a != ta_ and not en_uso_area:
                anotar(a["slug"] + "/area.md", salida["archivos"].get(a["slug"] + "/area.md", []) + ["Quién participa: responsable y colaboradores solo en guia.md"])
                tareas.append((a["slug"] + "/area.md#personas", (lambda rg: (lambda x: area_con_personas(x, rg)[0]))(reg_nuevo), guia_dep))

    resumen = {}
    for cambios in salida["archivos"].values():
        for c in cambios:
            resumen[c] = resumen.get(c, 0) + 1
    salida["resumen"] = resumen

    if plan:
        salida["entradas"] = [tarea[0][:-len("#entrada")] for tarea in tareas if tarea[0].endswith("#entrada")]
    else:
        escritos_ok = set()
        for tarea in tareas:
            rel, que = tarea[0], tarea[1]
            depende = tarea[2] if len(tarea) > 2 else None
            depende = [depende] if isinstance(depende, str) else (depende or [])
            falta = [x for x in depende if x not in escritos_ok]
            if falta:
                salida["fallidos"].append({"ruta": rel.split("#")[0], "motivo": f"no se escribió porque falló {', '.join(falta)}; nada se perdió, y repetir la migración lo completa"})
                salida["archivos"].pop(rel, None)
                continue
            try:
                if rel.endswith("#entrada"):
                    p = raiz / rel[:-len("#entrada")]
                    with Cerrojo(p):
                        t, c2 = leer(p)
                        escribir(p, cabecera_hoy(con_entrada_arriba(t, que), hoy), c2)
                    salida["entradas"].append(rel[:-len("#entrada")])
                elif isinstance(que, str):
                    p = raiz / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    escribir(p, que, False)
                    escritos_ok.add(rel)
                else:
                    p = raiz / rel.split("#")[0]   # «guia.md#personas»: el mismo archivo, otra tarea con su propia dependencia
                    with Cerrojo(p):
                        t, crlf = leer(p)   # se relee y se vuelve a transformar: lo que otro escribió entre medias se respeta
                        n = que(t)
                        if n != t:
                            escribir(p, n, crlf)
                    escritos_ok.add(rel)
            except (OSError, UnicodeDecodeError) as ex:
                salida["fallidos"].append({"ruta": rel.split("#")[0], "motivo": str(ex)})
        salida["nuevos"] = [r for r in salida["nuevos"] if r in escritos_ok]
        for viejo, nuevo in salida["renombrados"]:
            try:
                os.rename(raiz / viejo, raiz / nuevo)
            except OSError as ex:
                salida["fallidos"].append({"ruta": viejo, "motivo": str(ex)})
    print(json.dumps(salida, ensure_ascii=False))
    return 1 if salida["fallidos"] else 0


def cerrado_en(texto_proyecto):
    _, _, ss = partir(texto_proyecto or "")
    return any(re.search(r"Proyecto terminado el\s*20\d\d-\d\d-\d\d", sec(ss, n) or "") for n in ("Estatus", "Estado actual", "En corto"))


if __name__ == "__main__":
    sys.exit(main(sys.argv))
