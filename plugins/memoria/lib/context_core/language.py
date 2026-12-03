"""Language packs: how one language spells the method in the files.

The record model has no language; a pack says how a root in that language names its reserved folders and files, its
sections, the fields of its registers and the keys of its headers. A root has one language, chosen when it is set up and
by default its owner's (decision of 2026-11-05: reserved names follow the root's language and existing roots keep their
Spanish names). Spanish is the first and only complete pack; English comes with the language packs after area types.

The words that decide what is restricted are here (review of 1.25.2, finding 9): the column names of the area table, the
words of «Acceso» and «Quién la lee», and the word that marks a project line, so a root in another language with its
restricted area reads restricted. Not here yet, and still spelled inside `rules.py`: the fields of «Quién es quién» and
the markers of the first paragraph of guia.md.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

__all__ = ["Pack", "ES", "PACKS", "pack"]


@dataclass(frozen=True)
class Pack:
    code: str
    # reserved folders and files
    guide: str
    method: str
    area_file: str
    project_file: str
    decisions_file: str
    sessions_file: str
    base: str
    premises_file: str
    deliverables: str
    workshop: str
    sources: str
    restricted: str
    # sections, as their «## » heading
    status: str
    status_legacy_project: tuple
    status_legacy_area: tuple
    priorities_legacy: str
    steps: str
    who: str
    objective: str
    done_means: str
    scope: str
    what: str
    projects: str
    areas: str
    # the lines of «Quién participa» and of guia.md
    responsible_labels: tuple
    consumers_label: str
    context_owner_label: str
    administrator_label: str
    # what decides restricted (rules.area_is_restricted, rules.is_restricted_cell, rules.starts_restricted), as regular
    # expressions matched case-insensitively. Area table columns: lowercase header text without «*_`», as written
    area_columns: dict            # responsible, account, readers, access, what -> tuple of header names
    people_columns: dict          # responsible, account, collaborates -> tuple of header names, as heading_key() leaves them
    restricted_lead: str          # the word at the start of «Acceso» or «Quién la lee» that makes the area restricted
    open_lead: str                # the word at the start of «Acceso» that makes it open
    restricted_inline: str        # the same word on its own elsewhere in «Quién la lee» («Dirección (restringida)»)
    restricted_stem: str          # what a negation must precede to cancel restricted_inline
    restricted_negations: tuple   # «nunca restringida», «antes restringida»
    restricted_line: str          # the word at the start of a project's index line (after its name) that makes it restricted
    # Estatus bullets, as heading_key() leaves them
    status_fields: dict = field(default_factory=dict)
    finished_marker: str = ""
    # what is no longer in force (2.0.0, P68): the reserved folder, the Estatus of a project archived without finishing,
    # and how an archived area says so in its guia.md row («Qué es») and in its area.md Estatus
    archive: str = ""
    archived_marker: str = ""
    area_archived_row: str = ""
    area_archived_status: str = ""
    # decisiones.md: (lowercase prefix, record field)
    decision_fields: tuple = ()
    pending_confirmation: str = ""
    challenge_title: str = ""
    # sesiones.md
    session_wrote: tuple = ()
    session_published: tuple = ()
    session_topic: tuple = ()
    session_progress: tuple = ()
    session_pending: tuple = ()
    session_by: tuple = ()
    # header keys
    key_state: str = ""
    key_updated: str = ""
    key_based_on: str = ""
    key_replaced_by: str = ""
    key_contribution: tuple = ()
    # how a writer spells what it writes (context_core.write): one canonical form per field, where reading accepts several
    write_session: dict = field(default_factory=dict)     # topic, progress, wrote, published, by
    write_decision: dict = field(default_factory=dict)    # decided_by, raised_by, why, discarded, challenges, responds_to, replaces, affects
    write_status: dict = field(default_factory=dict)      # completed, next, to_decide, concern
    writers: dict = field(default_factory=dict)           # plugin, server: the word before the version in «Sesión de»
    # guia.md: the section that declares the oldest plugin that may write in the root (1.26)
    minimum_plugin: str = ""
    # sesiones.md entries that are not sessions: «## AAAA-MM-DD (tarea)» and the like. They tell what happened, and no
    # reader counts them as a session (escribir.md, section 8). The last one is the maintenance trace (1.26.8), whose
    # entry names what it fixed, the instant of the last real close and its own
    non_session_tags: tuple = ()
    maintenance_tag: str = ""
    session_fixed: tuple = ()
    session_last_close: tuple = ()                       # «Último cierre:», the instant of the last real close
    session_written: tuple = ()                          # «Escrita:», the instant the maintenance entry was written


ES = Pack(
    code="es",
    guide="guia.md", method="metodo.md", area_file="area.md", project_file="proyecto.md",
    decisions_file="decisiones.md", sessions_file="sesiones.md", base="base", premises_file="premisas.md",
    deliverables="entregables", workshop="taller", sources="fuentes", restricted="restringido",
    status="Estatus", status_legacy_project=("Estado actual", "En corto"), status_legacy_area=("Panorama",),
    priorities_legacy="Prioridades ahora", steps="Siguientes pasos", who="Quién participa", objective="Objetivo",
    done_means="Terminado significa", scope="Alcance", what="Qué es", projects="Proyectos", areas="Áreas",
    responsible_labels=("responsable", "dueño", "dueno", "dueña"), consumers_label="consumen esto",
    context_owner_label="Contexto común", administrator_label=r"Administra la carpeta(?: compartida)?(?: y pone o quita los accesos)?",
    area_columns={"responsible": ("responsable", "dueño", "dueno"), "account": ("cuenta", "colabora"),
                  "readers": ("quién la lee", "quien la lee"), "access": ("acceso",), "what": ("qué es", "que es")},
    people_columns={"responsible": ("responsable", "dueno", "duena"), "account": ("cuenta", "cuentas"),
                    "collaborates": ("colabora", "colaboran", "colaboradores", "colaboradoras")},
    restricted_lead=r"restringid[oa]s?", open_lead=r"abiert[oa]s?", restricted_inline=r"restringidas?",
    restricted_stem="restringid", restricted_negations=("nada", "no", "nunca", "sin", "antes"),
    restricted_line=r"restringid[oa]",
    status_fields={"se completo": "completed", "siguiente": "next", "falta decidir": "to_decide", "preocupa": "concern"},
    finished_marker="Proyecto terminado el",
    archive="_ARCHIVO", archived_marker="Proyecto archivado sin terminar el",
    area_archived_row="Archivada el", area_archived_status="Área archivada el",
    decision_fields=(("decidió:", "decided_by"), ("decidio:", "decided_by"), ("por qué:", "why"), ("por que:", "why"),
                     ("descartamos:", "discarded"), ("descartado:", "discarded"), ("afecta a:", "affects"),
                     ("planteó:", "raised_by"), ("planteo:", "raised_by"), ("cuestiona a:", "challenges"),
                     ("responde a:", "responds_to"), ("reemplaza:", "replaces"), ("reemplaza a:", "replaces")),
    pending_confirmation=r"\(pendiente de confirma(r|ción)\)", challenge_title="cuestionamiento",
    session_wrote=("escribió", "escribio"), session_published=("publicó", "publico"),
    session_topic=("trabajamos en:", "tema:"), session_progress=("avances:",), session_pending=("pendiente:",),
    session_by=("sesión de:", "sesion de:"),
    key_state="estado", key_updated="actualizado", key_based_on="basado_en", key_replaced_by="reemplazado_por",
    key_contribution=("aportacion", "afirma"),
    write_session={"topic": "Tema", "progress": "Avances", "wrote": "Escribió", "published": "Publicó", "by": "Sesión de",
                   "fixed": "Arregló", "last_close": "Último cierre", "written": "Escrita"},
    write_decision={"decided_by": "Decidió", "raised_by": "Planteó", "why": "Por qué", "discarded": "Descartado",
                    "challenges": "Cuestiona a", "responds_to": "Responde a", "replaces": "Reemplaza", "affects": "Afecta a"},
    write_status={"completed": "Se completó", "next": "Siguiente", "to_decide": "Falta decidir", "concern": "Preocupa"},
    writers={"plugin": "plugin", "server": "servidor"},
    minimum_plugin="Versión mínima del plugin",
    non_session_tags=("tarea", "tablero", "migracion", "mantenimiento"), maintenance_tag="mantenimiento",
    session_fixed=("arregló:", "arreglo:"), session_last_close=("último cierre:", "ultimo cierre:"), session_written=("escrita:",),
)

PACKS = {"es": ES}


def pack(code: Optional[str]) -> Pack:
    """The pack for a language code; Spanish when no code is given. A code with no pack is an error, not Spanish:
    reading an English root with Spanish names would find nothing and look empty."""
    c = (code or "es").lower()
    if c not in PACKS:
        raise ValueError(f"no language pack for {code!r} (have: {', '.join(sorted(PACKS))})")
    return PACKS[c]
