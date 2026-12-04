#!/usr/bin/env python3
"""P60 · Permisos en Drive shows the last check (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in the
conversation: «Si», with his yes to take the path of each permissions line from its «de quién»: a change of an area
copies «revisa los permisos de <área>», one of the root copies «revisa los permisos»).

- (esencial) Permisos en Drive shows the last check. With meta/permisos in the base: its date, each change on one line
  with whose it is, and «Arreglar con Claude», which copies «revisa los permisos de <ruta>»; under them, what to check.
  Without meta/permisos: it says there is no check yet and offers to copy «revisa los permisos». The page never reads
  Drive by itself.

Through paginaCarpeta(D) of the «paginas» block of view.html, run with node over the «D» of P60_only_the_administrator.py:
with D.permisos (what permissions.py --tablero prints, with «revisado»: three changes, one of ventas/, one of operacion/
and one of whoever administers, and two things to check) and with D.permisos null. That the page does not read Drive is
looked at in view.html as text (no Google Drive API) and in the «paginas» block (no fetch). That «Arreglar con Claude»
really copies when clicked is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P60_permissions_in_drive.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403

FIX = "Arreglar con Claude"
DRIVE = [("googleapis.com", r"googleapis\.com"), ("drive.google", r"drive\.google"), ("gapi", r"\bgapi\b")]


def scenarios(inf):
    problems = []
    # with meta/permisos
    h = folder(sample_p60(), problems)
    if h is not None:
        sec = section(h, "Permisos en Drive")
        if not sec:
            problems.append("the Carpeta page does not bring the section «Permisos en Drive»")
        rev = [at.get("data-revisado") for at, _ in elements(h, "data-revisado")]
        if rev != [REVIEWED]:
            problems.append(f"the page brings data-revisado {rev}, not one with the date of the last check ({REVIEWED})")
        lines = inside(sec, "data-permiso")
        if len(lines) != len(PERMISSIONS["cambios"]):
            problems.append(f"«Permisos en Drive» brings {len(lines)} elements data-permiso, not one per change ({len(PERMISSIONS['cambios'])})")
        else:
            for (at, dent), change, de, copy_text in zip(lines, PERMISSIONS["cambios"], PERMISSIONS["de_quien"], COPIES):
                t = text_of(dent)
                if change not in t:
                    problems.append(f"the line data-permiso «{change}» does not bring its text: «{t[:160]}»")
                if de not in t:
                    problems.append(f"the line data-permiso «{change}» does not say whose it is («{de}»): «{t[:160]}»")
                buttons = [(a, x) for a, x in elements(dent, "data-copia") if FIX in x]
                if len(buttons) != 1:
                    problems.append(f"the line data-permiso «{change}» brings {len(buttons)} buttons «{FIX}» (it must bring one)")
                elif buttons[0][0].get("data-copia") != copy_text:
                    problems.append(f"«{FIX}» of «{change}» ({de}) copies «{buttons[0][0].get('data-copia')}», not «{copy_text}»")
        comp = elements(sec, "data-comprobar")
        if len(comp) != len(PERMISSIONS["comprobar"]):
            problems.append(f"«Permisos en Drive» brings {len(comp)} elements data-comprobar, not one per thing to check ({len(PERMISSIONS['comprobar'])})")
        for c in PERMISSIONS["comprobar"]:
            if not any(c in t for _, t in comp):
                problems.append(f"no data-comprobar brings «{c}»")
        if lines and comp and sec.find("data-comprobar") < sec.find("data-permiso"):
            problems.append("what to check comes before the changes, not below")
    # without meta/permisos
    h = folder(sample_p60(permissions=False), problems)
    if h is not None:
        sec = section(h, "Permisos en Drive")
        if not sec:
            problems.append("without meta/permisos, the Carpeta page does not bring the section «Permisos en Drive»")
        if elements(h, "data-permiso"):
            problems.append("without meta/permisos, the page brings elements data-permiso")
        if elements(h, "data-revisado"):
            problems.append("without meta/permisos, the page brings data-revisado")
        copies = [at.get("data-copia") for at, _ in elements(sec, "data-copia")]
        if "revisa los permisos" not in copies:
            problems.append(f"without meta/permisos, «Permisos en Drive» does not offer to copy «revisa los permisos» (its data-copia: {copies})")
    # the page does not read Drive by itself
    t = page_text()
    for what, pattern in DRIVE:
        m = re.search(pattern, t)
        if m:
            problems.append(f"view.html names a Google Drive API, «{what}»: «{t[max(0, m.start() - 30):m.end() + 30]}»")
    b = block(problems, "paginaCarpeta")
    if b is not None and re.search(r"\bfetch\s*\(", b):
        problems.append("the «paginas» block calls fetch")
    inf.escenario("Permisos en Drive shows the last check (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P60", scenarios)
