"""The minimum plugin version a root declares in guia.md (1.26): below it, a plugin reads but does not write.

Its own module, so only the scripts that gate writing carry it (open.py, close.py, migrar_estructura.py,
apply_changes.py, build_view.py; review of 1.26, finding on size). The English functions are the rule; the Spanish
names at the end are what the scripts use, as `compat` does.

The section is found tolerantly and read strictly, so that an error never opens the gate (review of 1.26): any heading
level, case, accents, bold or a colon after the title still declare it; its version is the first thing in the title
after the name or in its first paragraph, and anything else reads as unreadable, which closes writing. Two sections give
the highest version, and an unreadable one closes.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Optional

from .language import ES, Pack

__all__ = ["version_tuple", "minimum_plugin_version", "plugin_may_write", "STRUCTURE_MINIMUM",
           "VERSION_MINIMA_ESTRUCTURA", "RECETA_ACTUALIZAR", "puerta_de_escritura", "seccion_minima",
           "REGISTER_URL", "INVITATION_LABEL", "invitation", "invited", "with_invitation_line", "mark_invitation_shown",
           "invitation_shown_to", "URL_REGISTRO", "ETIQUETA_INVITACION", "invitacion", "invitada", "con_invitacion",
           "marcar_invitacion", "invitacion_mostrada_a", "invitation_title", "invitacion_titulo"]

# the minimum the current structure needs: what the migration writes, and what an opening calls «behind» (1.26: «Quién es
# quién»; 1.26.8: the maintenance entries of sesiones.md, which an older plugin would count as sessions). Every structure
# change raises it with its migration
STRUCTURE_MINIMUM = "1.26.8"

_VERSION = re.compile(r"(?<![\d.])(\d+)\.(\d+)(?:\.(\d+))?(?!\.?\d)")
_LEADING = re.compile(r"^[\s*_`«\"(]*(?:v(?:ersi[oó]n)?\s*)?(\d+)\.(\d+)(?:\.(\d+))?(?!\.?\d)", re.I)


def version_tuple(text: str) -> Optional[tuple]:
    """«1.26» or «1.26.0» (the first version in `text`) as (1, 26, 0); None without one."""
    m = _VERSION.search(text or "")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None


def _key(t: str) -> str:
    t = "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9. ]", " ", t.lower())).strip()


def _leading(text: str) -> Optional[tuple]:
    m = _LEADING.match(text or "")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0)) if m else None


def minimum_plugin_version(guia: str, lang: Pack = ES) -> tuple[bool, Optional[tuple]]:
    """(declared, version) from the section «Versión mínima del plugin» of guia.md. (False, None): no such section,
    anyone may write. (True, None): a section whose version cannot be read, which nobody may write under until it is
    fixed. A heading counts as the section when it says «mínima» and «plugin» (any case, accents, level or bold)."""
    text = unicodedata.normalize("NFC", (guia or "").replace("\r\n", "\n").replace("\r", "\n"))
    name = _key(lang.minimum_plugin)
    words = [w for w in name.split() if len(w) > 3]
    heads = list(re.finditer(r"^[ \t]*#{1,6}[ \t]*(.*?)[ \t#]*$", text, re.M))
    found, versions = False, []
    for i, h in enumerate(heads):
        k = _key(h.group(1))
        if not (k.startswith(name) or all(w in k for w in words[-2:])):
            continue
        found = True
        body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        rest = k[len(name):] if k.startswith(name) else ""
        v = _leading(rest) if rest.strip() else None
        if v is None:
            first = next((b for b in re.split(r"\n\s*\n", body.strip()) if b.strip()), "")
            v = _leading(first)
        if v is None:
            return True, None
        versions.append(v)
    return (True, max(versions)) if found else (False, None)


def plugin_may_write(plugin_version: str, guia: str, lang: Pack = ES) -> tuple[str, Optional[tuple]]:
    """Whether a plugin may write in the root of this guia.md: ("ok", minimum or None), ("below", minimum),
    ("unreadable", None) for a section with no readable version, or ("unknown", minimum) for a plugin version that does
    not parse. Reading is never gated; only writing (decision of 2026-11-08)."""
    declared, minimum = minimum_plugin_version(guia, lang)
    if not declared:
        return "ok", None
    if minimum is None:
        return "unreadable", None
    mine = version_tuple(plugin_version)
    if mine is None:
        return "unknown", minimum
    return ("ok" if mine >= minimum else "below"), minimum


# ── the same rules with the scripts' names ───────────────────────────────────────────────────────────────────────

VERSION_MINIMA_ESTRUCTURA = STRUCTURE_MINIMUM
RECETA_ACTUALIZAR = ("en la app de Claude, Customize → Plugins, el botón Update del marketplace memoria-marketplace "
                     "(en Claude Code, /plugin marketplace update memoria-marketplace), o pide ayuda a quien administra la carpeta")


def seccion_minima(version: str = STRUCTURE_MINIMUM) -> str:
    """The section the migration writes. It says what not to do, because a plugin older than 1.26 reads it only as a rule."""
    return ("## Versión mínima del plugin\n"
            f"{version}. Con un plugin anterior, esta carpeta se lee y se consulta, pero no se escribe nada: no se cierra sesión, ni se "
            "registran decisiones, ni se crean o cambian documentos, ni se pone al día el tablero; primero se actualiza el plugin. "
            f"Para actualizar: {RECETA_ACTUALIZAR}.\n")


def puerta_de_escritura(plugin_version: str, guia: str) -> tuple:
    """(may write, minimum version as text or None, reason in plain words or ""): the section «Versión mínima del plugin»
    of guia.md against the version of the plugin that runs. The reason is what the person is told."""
    state, minimum = plugin_may_write(plugin_version, guia)
    txt = ".".join(map(str, minimum)) if minimum else None
    if state == "ok":
        return True, txt, ""
    if state == "unreadable":
        return False, None, ("La sección «Versión mínima del plugin» de guia.md no dice qué versión: no se escribe nada en esta "
                             "carpeta hasta que su primer párrafo empiece por la versión (por ejemplo «1.26.8.»). La corrige el "
                             "responsable de contexto, en su sesión o a mano. Leer y consultar siguen funcionando.")
    if state == "unknown":
        return False, txt, (f"No sé qué versión del plugin corre aquí («{plugin_version}») y esta carpeta pide la {txt} o una más "
                            "nueva para escribir: no se escribe nada. Leer y consultar siguen funcionando.")
    return False, txt, (f"Tu plugin memoria es la {plugin_version} y esta carpeta pide la {txt} o una más nueva para escribir: "
                        "puedes leer y consultar, pero no se escribe nada (ni sesiones, ni decisiones, ni documentos, ni el tablero) "
                        f"hasta que lo actualices: {RECETA_ACTUALIZAR}.")


# ── the invitation to register (2.0.0, P77; decisionbits-product/plugin#2026-12-03-3) ────────────────────────────────
# Once, to whoever answers for the context: when a root is mounted (skill `new`, which writes the line itself) and in the
# first opening after updating to 2.0.0. The plugin sends nothing: the invitation is a sentence with a link. The root
# remembers it with one line under «Versión mínima del plugin», where «Contador de uso:» lives, which `close.py` writes
# when the session that showed it closes; until then every opening of that account shows it again. Whether this
# conversation showed it is a marker in the system's temp folder, keyed by the root's path, as the usage counter's.

REGISTER_URL = "https://decisionbits.com/register"
INVITATION_LABEL = "Invitación a registrarse"
_INVITATION = {
    "es": ("Para enterarte de los arreglos de seguridad, las versiones nuevas y la versión alojada de Decisionbits, "
           "registra a {org} en " + REGISTER_URL + ". Es voluntario y el plugin no envía nada."),
    "en": ("To hear about security fixes, new versions and the hosted version of Decisionbits, register {org} at "
           + REGISTER_URL + ". It is optional, and the plugin sends nothing."),
}
# Shown as a box like the opening's and the close's (Juanjo, 2026-12-04: as a plain paragraph it got lost): a one-column
# Markdown table with this header and the invitation as its only row.
_INVITATION_TITLE = {"es": "Decisionbits · regístrate", "en": "Decisionbits · register"}
_INVITED = re.compile(r"^[ \t]*[-*]?[ \t]*\**[ \t]*invitaci[oó]n a registrarse[ \t]*\**[ \t]*:", re.M | re.I)


def invitation(org: str, lang: Pack = ES) -> str:
    """The invitation, in the root's language, with the organization's name: one sentence and a link, under two lines."""
    return _INVITATION.get(lang.code, _INVITATION["es"]).format(org=(org or "").strip() or "tu organización")


def invitation_title(lang: Pack = ES) -> str:
    """The header of the invitation's box, in the root's language."""
    return _INVITATION_TITLE.get(lang.code, _INVITATION_TITLE["es"])


def invited(guia: str) -> bool:
    """guia.md already says when the invitation was shown («Invitación a registrarse: AAAA-MM-DD», any case, a bullet or bold)."""
    return bool(_INVITED.search(guia or ""))


def with_invitation_line(guia: str, date: str, lang: Pack = ES) -> str:
    """guia.md with «Invitación a registrarse: <date>» on a line of its own at the end of «Versión mínima del plugin»,
    after its version and after a «Contador de uso:» line (right under the heading only when the section has no body and
    its version is in the title); without the section, at the end of guia.md. Unchanged when the line is already there."""
    if invited(guia):
        return guia
    line = f"{INVITATION_LABEL}: {date}"
    name = _key(lang.minimum_plugin)
    words = [w for w in name.split() if len(w) > 3]
    heads = list(re.finditer(r"^[ \t]*#{1,6}[ \t]*(.*?)[ \t#]*$", guia, re.M))
    for i, h in enumerate(heads):
        k = _key(unicodedata.normalize("NFC", h.group(1)))
        if not (k.startswith(name) or all(w in k for w in words[-2:])):
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(guia)
        before = guia[:end]
        kept = before.rstrip("\r\n")
        nl = "\r\n" if "\r\n" in guia else "\n"
        tail = before[len(kept):] or nl
        return kept + nl + line + tail + guia[end:]
    nl = "\r\n" if "\r\n" in guia else "\n"
    return (guia or "").rstrip("\r\n") + nl + nl + line + nl


def _invitation_marker(root) -> str:
    import hashlib, os, tempfile
    key = hashlib.sha256(os.path.abspath(str(root)).encode("utf-8")).hexdigest()[:20]
    return os.path.join(tempfile.gettempdir(), "decisionbits-invitacion-" + key)


def mark_invitation_shown(root, account: str) -> None:
    """This conversation's opening asked to show the invitation to `account`. Never raises."""
    import os
    try:
        fd = os.open(_invitation_marker(root), os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write((account or "").strip().lower())
    except OSError:
        pass


def invitation_shown_to(root, max_age=None) -> str:
    """The account an opening showed the invitation to, or «» if none. With `max_age` (seconds), only a marker written that
    recently: the temp folder of a computer of one's own outlives a conversation, and an older marker is taken as another
    conversation's, so the invitation shows again until a close records it."""
    import os, time
    path = _invitation_marker(root)
    try:
        if max_age is not None and time.time() - os.path.getmtime(path) > max_age:
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read().strip().lower()
    except OSError:
        return ""


URL_REGISTRO = REGISTER_URL
ETIQUETA_INVITACION = INVITATION_LABEL
invitacion = invitation
invitacion_titulo = invitation_title
invitada = invited
con_invitacion = with_invitation_line
marcar_invitacion = mark_invitation_shown
invitacion_mostrada_a = invitation_shown_to
