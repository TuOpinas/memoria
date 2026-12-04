#!/usr/bin/env python3
"""F14B · The sync indicator (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- The sync indicator. Given pending closes, the dot shows, and the tooltip starts with «Hace falta sincronizar:», the
  count and how long ago. Given none, no dot, and the tooltip says «Al día: sincronizado hace …».

Through the new pure function estadoSync(x) of the «paginas» block of view.html, run with node (as P59 does), with
x = {cierres, marcas, desfase, sincronizado, ahora, falta} and its answer {pend, rojo, tip}; and through view.html as
text: syncBtn calls it, and the dot's CSS is large enough to be seen, with a ring, and has a red variant. Added beyond
the scenario: a page and data of different versions («desfase») alone is also «Hace falta sincronizar».
Usage, from the repository root: python3 -I tests/acceptance/F14B_sync_indicator.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import P59_home_without_tabs as P59  # noqa: E402
import flow  # noqa: E402
import json, re  # noqa: E402

NOW = "2026-12-03T09:00:00-06:00"


def x(cierres=0, marcas=0, desfase=False, sincronizado=NOW):
    return {"cierres": cierres, "marcas": marcas, "desfase": desfase, "sincronizado": sincronizado, "ahora": NOW, "falta": ""}


CASES = [   # (what, x, pend, rojo or None, the tooltip starts with, it contains, exactly)
    ("two closes, a day ago", x(cierres=2, sincronizado="2026-12-02T09:00:00-06:00"), True, False,
     "Hace falta sincronizar:", ["2 sesiones cerradas", "hace 1 día"], None),
    ("one close, eight days ago", x(cierres=1, sincronizado="2026-11-25T09:00:00-06:00"), True, True,
     "Hace falta sincronizar:", ["1 sesión cerrada"], None),
    ("nothing pending, three hours ago", x(sincronizado="2026-12-03T06:00:00-06:00"), False, None,
     None, [], "Al día: sincronizado hace 3 horas."),
    ("two marks of the page", x(marcas=2, sincronizado="2026-12-03T07:00:00-06:00"), True, None,
     "Hace falta sincronizar:", ["2 marcas"], None),
    ("added: page and data of different versions", x(desfase=True, sincronizado="2026-12-03T07:00:00-06:00"), True, None,
     "Hace falta sincronizar:", [], None),
]


def scenarios(inf):
    problems = []
    for what, arg, pend, rojo, starts, contains, exactly in CASES:
        before = len(problems)
        r = P59.run_js("estadoSync", [arg], problems)
        if len(problems) > before:
            break   # the function is missing: once is enough
        if not isinstance(r, dict) or not isinstance(r.get("tip"), str):
            problems.append(f"estadoSync({what}) returned {json.dumps(r, ensure_ascii=False)[:120]}, not {{pend, rojo, tip}}")
            continue
        tip = r["tip"]
        if r.get("pend") is not pend:
            problems.append(f"estadoSync({what}) gives pend {r.get('pend')!r}, not {pend!r}")
        if rojo is not None and r.get("rojo") is not rojo:
            problems.append(f"estadoSync({what}) gives rojo {r.get('rojo')!r}, not {rojo!r}")
        if starts and not tip.startswith(starts):
            problems.append(f"the tooltip of {what} does not start with «{starts}»: «{tip}»")
        for c in contains:
            if c not in tip:
                problems.append(f"the tooltip of {what} does not say «{c}»: «{tip}»")
        if exactly is not None and tip != exactly:
            problems.append(f"the tooltip of {what} is «{tip}», not «{exactly}»")
    t = P59.page_text()
    m = re.search(r"function syncBtn\(\)\{(.*?)\n\}", t, re.S)
    if not m:
        problems.append("view.html has no syncBtn")
    elif "estadoSync(" not in m.group(1):
        problems.append("syncBtn does not call estadoSync(: the tooltip and the dot do not come from it")
    rule = re.search(r"\.sync-ico\.pend::after\s*\{([^}]*)\}", t)
    if not rule:
        problems.append("view.html has no rule .sync-ico.pend::after for the dot")
    else:
        c = rule.group(1)
        for prop in ("width", "height"):
            v = re.search(r"(?<![\w-])" + prop + r"\s*:\s*(\d+(?:\.\d+)?)px", c)
            if not v or float(v.group(1)) < 8:
                problems.append(f"the dot's {prop} is {v.group(1) + 'px' if v else 'not in px'}: it must be 8px or more")
        if not (re.search(r"box-shadow\s*:[^;]*\b2px\b", c) or re.search(r"(?<![\w-])border\s*:\s*2px\b", c)):
            problems.append(f"the dot has no 2px ring (box-shadow or border of 2px): «{c.strip()}»")
    if not re.search(r"\.sync-ico\.rojo\b|\.pend\.rojo\b|\.rojo\.pend\b", t):
        problems.append("view.html has no rule .sync-ico.rojo (or .pend.rojo) for the red dot")
    inf.escenario("The sync indicator", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
