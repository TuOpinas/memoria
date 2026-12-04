#!/usr/bin/env python3
"""P60 · Por poner al día (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in the conversation: «Si», with his yes
to take the path of each permissions line from its «de quién»: a change of an area copies «revisa los permisos de
<área>», one of the root copies «revisa los permisos»).

- Por poner al día. It shows steps with a date overdue by more than 14 days and not done: five in view and «y N más».
  Under them, the maintenance's notices.

Through paginaCarpeta(D) of the «paginas» block of view.html, run with node over the «D» of P60_only_the_administrator.py
(today 2026-12-03): in ventas--margenes, where the account does not write, six steps overdue by more than 14 days (one
through a board mark «fecha») and, not showing, one overdue by exactly 14, a recent one, one marked done, one a mark
«fecha» takes into the future, a heading with a date and one without a date; an old step in a closed project and
another in a restricted one; and those of ventas--cuentas, overdue by 14 days or less. The maintenance's notices are
the entries of D.meta.fuera without «personas».
Usage, from the repository root: python3 -I tests/acceptance/P60_to_bring_up_to_date.py (0 passes, 1 fails, 2 could
not be set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403


def scenarios(inf):
    problems = []
    D = sample_p60()
    h = folder(D, problems)
    if h is not None:
        sec = section(h, "Por poner al día")
        if not sec:
            problems.append("the Carpeta page does not bring the section «Por poner al día»")
        rows = elements(sec, "data-vencida")
        if len(rows) != 5:
            problems.append(f"«Por poner al día» shows {len(rows)} elements data-vencida, not five (there are {len(IN_ORDER)} overdue)")
        for i, ((_, t), expected) in enumerate(zip(rows, IN_ORDER[:5])):
            if expected not in t:
                problems.append(f"overdue step {i + 1} is not «{expected}» (from the oldest to the newest): «{t[:100]}»")
                break
        more = elements(sec, "data-mas")
        rest = len(IN_ORDER) - 5
        if len(more) != 1:
            problems.append(f"«Por poner al día» brings {len(more)} elements data-mas (it must bring one)")
        else:
            if more[0][0].get("data-mas") != str(rest):
                problems.append(f"data-mas is «{more[0][0].get('data-mas')}», not «{rest}»")
            if f"y {rest} más" not in more[0][1]:
                problems.append(f"the element data-mas does not say «y {rest} más»: «{more[0][1]}»")
        t = text_of(sec)
        for step_ in NOT_SHOWN:
            if step_ in t:
                problems.append(f"«Por poner al día» brings «{step_}», which is not overdue by more than 14 days or does not count")
        # the maintenance's notices, below
        notices = elements(h, "data-aviso-mant")
        maint = [f for f in OUT_ENTRIES if not f.get("personas")]
        if len(notices) != len(maint):
            problems.append(f"the page brings {len(notices)} elements data-aviso-mant, not one per maintenance notice ({len(maint)})")
        for f in maint:
            what = f.get("guia") or f["carpeta"]
            if not any(what in x for _, x in notices):
                problems.append(f"no data-aviso-mant brings «{what}»")
        for f in OUT_ENTRIES:
            if f.get("personas") and any(f["guia"] in x for _, x in notices):
                problems.append(f"a data-aviso-mant brings «{f['guia']}», which belongs to «Quién es quién»")
        if notices and rows and sec.find("data-aviso-mant") < sec.find("data-vencida"):
            problems.append("the maintenance's notices are not below the overdue steps in «Por poner al día»")
    # with four overdue: the four and no «y N más»
    D = sample_p60()
    m = next(p for p in D["proyectos"] if p["id"] == "ventas--margenes")
    m["pasos"] = [s for s in m["pasos"] if s["texto"] not in (OVERDUE_D, OVERDUE_E)]
    h = folder(D, problems)
    if h is not None:
        sec = section(h, "Por poner al día")
        n = len(elements(sec, "data-vencida"))
        if n != 4:
            problems.append(f"with four overdue, «Por poner al día» shows {n} elements data-vencida, not four")
        if elements(sec, "data-mas"):
            problems.append("with four overdue, «Por poner al día» still brings data-mas")
    inf.escenario("Por poner al día", problems)


if __name__ == "__main__":
    flow.principal("P60", scenarios)
