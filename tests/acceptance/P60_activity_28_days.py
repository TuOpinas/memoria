#!/usr/bin/env python3
"""P60 · Activity covers 28 days (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in the conversation:
«Si», with his yes to take the path of each permissions line from its «de quién»: a change of an area copies «revisa los
permisos de <área>», one of the root copies «revisa los permisos»).

- (esencial) Activity covers 28 days. Por persona: sessions, decisions, documents written and published, and the strip
  of days with a session. Por área: the same, with the projects that had movement. Always the last 28 days, with no
  selector; an older session does not count, and the name comes from «Quién es quién».

Through paginaCarpeta(D) of the «paginas» block of view.html, run with node over the «D» of P60_only_the_administrator.py
(today 2026-12-03, window from 2026-11-06 to 2026-12-03): sessions in sesiones_recientes of three projects, one on the
window's first day and another the day before (outside), three that are not sessions («(tablero)», «(mantenimiento)»,
«(tarea)», and one «(migracion)»), two on the same day; decisions in the window and one outside; and a session and a
decision noted under an account of «Quién es quién», which show with its name. That the strip and the bars look right
is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P60_activity_28_days.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys, datetime, json

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403


def window():
    today = datetime.date.fromisoformat(TODAY)
    return [(today - datetime.timedelta(days=WINDOW_DAYS - 1 - i)).isoformat() for i in range(WINDOW_DAYS)]


def check_counts(problems, what, at, expected):
    for k, v in expected.items():
        if at.get("data-" + k) != str(v):
            problems.append(f"{what} has data-{k}=«{at.get('data-' + k)}», not «{v}»")


def scenarios(inf):
    problems = []
    D = sample_p60()
    h = folder(D, problems)
    if h is not None:
        if re.search(r"<select\b", h, re.I) or elements(h, "data-periodo"):
            problems.append("the Carpeta page has a period selector (<select> or data-periodo)")
        # Por persona
        sec = section(h, "Actividad por persona")
        if not sec:
            problems.append("the Carpeta page does not bring the section «Por persona»")
        people = inside(sec, "data-persona")
        names = [at.get("data-persona") for at, _ in people]
        if sorted(names) != sorted(BY_PERSON):
            problems.append(f"«Por persona» brings data-persona {names}, not {sorted(BY_PERSON)} (one per person with "
                            "activity, with their name from «Quién es quién»)")
        for cta in NAMES:
            if cta in names:
                problems.append(f"«Por persona» brings «{cta}» by their account, not by their name")
        days = window()
        for at, dent in people:
            n = at.get("data-persona")
            if n in BY_PERSON:
                check_counts(problems, f"the person «{n}»", at, BY_PERSON[n])
            cells = [a.get("data-dia") for a, _ in elements(dent, "data-dia")]
            if len(cells) != WINDOW_DAYS:
                problems.append(f"the strip of «{n}» has {len(cells)} days data-dia, not {WINDOW_DAYS}")
            elif cells != days:
                problems.append(f"the strip of «{n}» does not go from {days[0]} to {days[-1]}: {cells[0]} … {cells[-1]}")
        # Por área
        sec = section(h, "Actividad por área")
        if not sec:
            problems.append("the Carpeta page does not bring the section «Por área»")
        areas = elements(sec, "data-act-area")
        slugs = [at.get("data-act-area") for at, _ in areas]
        if sorted(slugs) != sorted(BY_AREA):
            problems.append(f"«Por área» brings data-act-area {slugs}, not {sorted(BY_AREA)} (one per area that is read)")
        for at, _ in areas:
            s = at.get("data-act-area")
            if s in BY_AREA:
                check_counts(problems, f"the area «{s}»", at, BY_AREA[s])
    # a session from 28 days ago alone gives no activity
    D = sample_p60()
    for p in D["proyectos"]:
        p["sesiones"], p["sesiones_recientes"], p["decisiones"] = [], [], []
    D["proyectos"][0]["sesiones_recientes"] = [{"fecha": "2026-11-05", "titulo": "Sesión vieja", "quien": "Zoe Antigua",
                                                "escribio": ["a.md"], "publico": []}]
    h = folder(D, problems)
    if h is not None:
        if any(at.get("data-persona") == "Zoe Antigua" for at, _ in elements(h, "data-persona")):
            problems.append("a person whose only session is from 28 days ago shows in «Por persona»")
        for at, _ in elements(h, "data-act-area"):
            if at.get("data-ses") not in (None, "0"):
                problems.append(f"with only a session from 28 days ago, the area «{at.get('data-act-area')}» counts data-ses={at.get('data-ses')}")
    # the name comes from «Quién es quién» (decided by Juanjo, option A): the generator resolves it and the page does not
    # get the account. Three signatures of the same person («Ana», her account and her name) all show as «Ana Prueba».
    ago = (datetime.date.today() - datetime.timedelta(days=3)).isoformat()

    def signatures(root):
        f = root / "ventas" / "cuentas" / "sesiones.md"
        t = f.read_text(encoding="utf-8")
        new_entries = "".join(f"## {ago} (firma {i})\nTrabajamos en: firmas.\nAvances: nada.\nSesión de: {q} · plugin 2.0.0\n\n"
                              for i, q in enumerate(("Ana", "ana@ejemplo.test", "Ana Prueba"), 1))
        f.write_text(t.replace("# Sesiones\n\n", "# Sesiones\n\n" + new_entries, 1), encoding="utf-8")
    _, output = generate(ADMIN, problems, signatures)
    if output is not None:
        pj = output / "proyectos" / "ventas--cuentas.json"
        d = json.loads(pj.read_text(encoding="utf-8")) if pj.is_file() else {}
        d = d.get("data", d)
        q = {s.get("titulo"): s.get("quien") for s in (d.get("sesiones") or []) + (d.get("sesiones_recientes") or [])
             if str(s.get("titulo", "")).startswith(ago + " (firma")}
        if len(q) != 3 or set(q.values()) != {"Ana Prueba"}:
            problems.append(f"Ana's three signatures («Ana», ana@ejemplo.test, «Ana Prueba») show as {q}, not all three «Ana Prueba»")
    inf.escenario("Activity covers 28 days (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P60", scenarios)
