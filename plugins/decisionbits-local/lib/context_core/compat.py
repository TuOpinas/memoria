"""The scripts' Spanish names over the package, with the shapes they use today (dicts and tuples).

The plugin scripts keep their Spanish until the language packs (decision of 2026-11-04). While each one moves onto the
package, it imports these names in place of its own copy of the code, and nothing else in the script changes. A script
that has moved no longer carries the copy; `packages/context-core/tests/test_compat.py` checks these return exactly what the copies do.
"""
from __future__ import annotations

import pathlib
import re
from typing import Optional

from . import rules
from .records import PeopleRegistry, Person

__all__ = ["SOBRE_LA_CARPETA", "escriben_en", "sin_carpeta", "ARCHIVADO", "archivados_de", "con_archivados", "respuestas_viejas",
           "restringida_celda", "area_restringida", "acceso_de", "CORREO", "PALABRA_COLABORA", "LINEA_COLABORA", "cuentas",
           "clave_nombre", "registro_personas",
           "persona", "nombres_de", "cuentas_de_nombres", "altas_provisionales", "columnas_personas", "fila_cuentas",
           "nombre_contexto", "cuentas_contexto", "nombre_de", "colaboran_en", "personas_en_area",
           "es_sesion", "es_mantenimiento", "arreglados", "rastro_mantenimiento", "descontado", "clave_ruta",
           "proyecto_terminado"]

CORREO = rules.EMAIL
PALABRA_COLABORA = rules._WORD_COLLABORATES
LINEA_COLABORA = rules._LINE_COLLABORATES

cuentas = rules.account_cell
clave_nombre = rules.name_key
nombre_contexto = rules.context_owner_name
es_sesion = rules.is_session
es_mantenimiento = rules.is_maintenance
arreglados = rules.maintenance_files
rastro_mantenimiento = rules.maintenance_trace
descontado = rules.discounted_file
clave_ruta = rules.path_key
proyecto_terminado = rules.project_finished


def _person(p: Person) -> dict:
    return {"nombre": p.name, "cuentas": p.accounts, "drive": p.drive_accounts, "sin_cuenta": p.no_account,
            "sin_confirmar": p.unconfirmed, "alias": p.aliases, "de": p.organization, "baja": p.left_on,
            "compartida": p.shared_with, "registra": p.registered_by}


class _Registry(dict):
    """registro_personas()'s dict, carrying the PeopleRegistry it was made from."""
    registry: PeopleRegistry


def _registry(reg: PeopleRegistry) -> _Registry:
    dicts = {id(p): _person(p) for p in reg.people}
    r = _Registry(hay=reg.declared, personas=[dicts[id(p)] for p in reg.people],
                  nombre={k: dicts[id(p)] for k, p in reg.by_name.items()},
                  cuenta={k: dicts[id(p)] for k, p in reg.by_account.items()}, avisos=reg.warnings)
    r.registry = reg
    return r


def _reg(reg) -> PeopleRegistry:
    """Accepts what the scripts pass: the dict from registro_personas(), None or {}."""
    return getattr(reg, "registry", None) or PeopleRegistry()


def registro_personas(guide: str) -> dict:
    return _registry(rules.people_registry(guide))


def persona(name: str, reg) -> Optional[dict]:
    """The person with that name, alias or account; None if missing or ambiguous."""
    t = (name or "").strip()
    if CORREO.fullmatch(t.lower()):
        return (reg or {}).get("cuenta", {}).get(t.lower())
    return (reg or {}).get("nombre", {}).get(clave_nombre(t))


def nombres_de(text: str, reg=None) -> list[str]:
    return rules.names_in(text, _reg(reg))


def cuentas_de_nombres(text: str, reg) -> tuple[set, list]:
    return rules.accounts_of_names(text, _reg(reg))


def altas_provisionales(who: str, reg) -> list:
    return rules.provisional_people(who, _reg(reg))


def columnas_personas(header: list) -> dict:
    c = rules._people_columns(header)
    return {"responsable": c["responsible"], "cuenta": c["account"], "colabora": c["collaborates"]}


def fila_cuentas(header: list, cells: list, reg) -> tuple:
    return rules.row_accounts(header, cells, _reg(reg))


def cuentas_contexto(line: str, reg) -> set:
    return rules.context_owner_accounts(line, _reg(reg))


def nombre_de(account: str, reg) -> str:
    return rules.name_of_account(account, _reg(reg))


def colaboran_en(who: str, reg=None) -> set:
    return rules.collaborator_accounts(who, _reg(reg) if reg else None)


def escriben_en(who: str, reg=None) -> set:
    """Who writes in a project: «Colabora:» and its «Responsable:» line (F12's review)."""
    return rules.project_writer_accounts(who, _reg(reg) if reg else None)


# ── guia.md's first paragraph, the registers with their archives and the rule of what is restricted ──────────────────

SOBRE_LA_CARPETA = rules.ABOUT_THE_FOLDER
sin_carpeta = rules.drop_folder_talk
ARCHIVADO = rules.ARCHIVED
restringida_celda = rules.is_restricted_cell


def area_restringida(cells: list, header: list) -> bool:
    """Whether a row of the area table is restricted, from the row and the table's header: the one rule (finding 10 of
    the review of 1.25.2), the 1.25.1 open.py's area_restringida()."""
    return rules.area_is_restricted(cells, header)


def acceso_de(cell: str) -> Optional[bool]:
    """«Acceso»: True «Restringida», False «Abierta», None anything else."""
    return rules.access_word(cell)


def _names(folder) -> list:
    try:
        return [x.name for x in pathlib.Path(folder).iterdir()]
    except OSError:
        return []


def archivados_de(folder, name, year) -> list:
    return rules.archived_names(_names(folder), name, year)


def con_archivados(folder, name, live, year, read_) -> tuple:
    return rules.with_archives(live, [read_(pathlib.Path(folder) / n) for n in archivados_de(folder, name, year)])


def respuestas_viejas(folder, year, read_) -> list:
    """The «Responde a:» lines of decision archives older than last year, which are not read whole."""
    recent = set(archivados_de(folder, "decisiones", year))
    out = []
    for n in archivados_de(folder, "decisiones", 0):
        if n not in recent:
            out += re.findall(r"^Responde a:[ \t]*(.+)$", read_(pathlib.Path(folder) / n) or "", re.M)
    return out



def personas_en_area(area_text: str) -> list:
    """The «Responsable:», «Dueño:» or «Colabora:» lines of «Quién participa» of an area.md, which 1.26 removes."""
    m = re.search(r"^## Quién participa\s*\n(.*?)(?=^## |\Z)", area_text or "", re.M | re.S)
    return rules.people_lines(m.group(1) if m else "")
