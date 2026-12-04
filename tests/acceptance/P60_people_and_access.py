#!/usr/bin/env python3
"""P60 · Personas y acceso shows what is declared (esencial) (scenarios approved: Juanjo Jiménez-Alfaro, 2026-12-02, in
the conversation: «Si», with his yes to take the path of each permissions line from its «de quién»: a change of an area
copies «revisa los permisos de <área>», one of the root copies «revisa los permisos»).

- (esencial) Personas y acceso shows what is declared. One row per area of guia.md's table: who answers, who
  collaborates, who reads it and its access. A restricted area the account does not read shows as «Restringida», without
  its details. Under it, the notices of «Quién es quién».

Through paginaCarpeta(D) of the «paginas» block of view.html, run with node over the «D» of P60_only_the_administrator.py
(four areas in D.meta.carpeta, one restricted that the account does not read, and two notices of «Quién es quién» among
those of D.meta.fuera), and through the generator over a copy of tests/board/root with --cuenta ana@ejemplo.test: the
«carpeta» of meta/estado.json brings the six areas of guia.md's table, in order. That the page reads well top to bottom
is left to the verification.
Usage, from the repository root: python3 -I tests/acceptance/P60_people_and_access.py (0 passes, 1 fails, 2 could not
be set up).
"""
import pathlib, sys, re, json

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P60_only_the_administrator import *  # noqa: E402,F401,F403  (P60's «D» and what is shared)


def scenarios(inf):
    problems = []
    D = sample_p60()
    h = folder(D, problems)
    if h is not None:
        check_order(problems, "the Carpeta page", h, H_FOLDER)
        sec = section(h, "Personas y acceso")
        rows = inside(sec, "data-acceso-area")
        slugs = [at.get("data-acceso-area") for at, _ in rows]
        if [x for x in slugs] != [a["slug"] for a in FOLDER_AREAS]:
            problems.append(f"«Personas y acceso» brings the rows data-acceso-area {slugs}, not "
                            f"{[a['slug'] for a in FOLDER_AREAS]} (one per area, in the table's order)")
        n_tr = len(re.findall(r"<tr\b[^>]*\bdata-acceso-area=", sec, re.I))
        if rows and n_tr != len(rows):
            problems.append(f"of the {len(rows)} rows data-acceso-area of «Personas y acceso», {n_tr} are <tr> (all must be)")
        for (at, dent), a in zip(rows, FOLDER_AREAS):
            if at.get("data-acceso-area") != a["slug"]:
                continue
            t = text_of(dent)
            if a["detalle"]:
                for what, v in [("who answers", a["responde"]), ("who reads it", a["lee"]), ("the access", a["acceso"])] + \
                        [("who collaborates", c) for c in a["colabora"]]:
                    if v not in t:
                        problems.append(f"the row of «{a['slug']}» does not bring {what} («{v}»): «{t[:160]}»")
            else:
                if "Restringida" not in t:
                    problems.append(f"the row of «{a['slug']}», restricted and not read, does not say «Restringida»: «{t[:160]}»")
                for v in HIDDEN:
                    if v in t:
                        problems.append(f"the row of «{a['slug']}», restricted and not read, brings its detail «{v}»")
        for v in HIDDEN:
            if v in h:
                problems.append(f"the Carpeta page brings «{v}», a detail of the restricted area the account does not read")
        # the notices of «Quién es quién», below
        notices = elements(h, "data-aviso-persona")
        expected_all = [f["guia"] for f in OUT_ENTRIES if f.get("personas")]
        if len(notices) != len(expected_all):
            problems.append(f"the page brings {len(notices)} elements data-aviso-persona, not {len(expected_all)} (one per notice of «Quién es quién»)")
        for g in expected_all:
            if not any(g in t for _, t in notices):
                problems.append(f"no data-aviso-persona brings the notice «{g}»")
        if any(MAINT_NOTICE in t for _, t in notices):
            problems.append(f"a data-aviso-persona brings «{MAINT_NOTICE}», which belongs to the maintenance")
        if rows and notices:
            if h.find("data-aviso-persona") < h.find("data-acceso-area"):
                problems.append("the notices of «Quién es quién» come before the rows of areas, not below")
            if section(h, "Permisos en Drive") and h.find("data-aviso-persona") > h.find("Permisos en Drive"):
                problems.append("the notices of «Quién es quién» are not in «Personas y acceso»")
    # the generator: the «carpeta» of whoever administers, from guia.md's table
    e, _ = generate(ADMIN, problems)
    if e is not None:
        c = e.get("carpeta")
        if not isinstance(c, dict):
            problems.append(f"with --cuenta {ADMIN} meta/estado.json does not bring «carpeta» as an object")
        else:
            areas = c.get("areas")
            if not isinstance(areas, list) or [a.get("slug") for a in areas if isinstance(a, dict)] != GUIDE_AREAS:
                problems.append(f"carpeta.areas are not the six areas of guia.md in order {GUIDE_AREAS}: "
                                f"{json.dumps(areas, ensure_ascii=False)[:200]}")
            else:
                for a in areas:
                    missing = [k for k in ("slug", "nombre", "responde", "colabora", "lee", "acceso", "detalle") if k not in a]
                    if missing:
                        problems.append(f"carpeta.areas «{a['slug']}» does not bring {missing}")
                        continue
                    access = "Restringida" if a["slug"] in GUIDE_RESTRICTED else "Abierta"
                    if a["acceso"] != access:
                        problems.append(f"carpeta.areas «{a['slug']}» has access «{a['acceso']}», not «{access}»")
                    if not isinstance(a["colabora"], list):
                        problems.append(f"carpeta.areas «{a['slug']}»: «colabora» is not a list")
                    if not isinstance(a["detalle"], bool):
                        problems.append(f"carpeta.areas «{a['slug']}»: «detalle» is not true or false")
                    elif access == "Abierta" and not a["detalle"]:
                        problems.append(f"carpeta.areas «{a['slug']}», open, has detalle false")
                v = areas[0]
                if v.get("responde") != "Ana Prueba":
                    problems.append(f"carpeta.areas «ventas» responde «{v.get('responde')}», not «Ana Prueba»")
                col = v.get("colabora") if isinstance(v.get("colabora"), list) else []
                if col != ["sin nombre en «Quién es quién»"]:   # carla@ has no name in the sample, and her account does not travel
                    problems.append(f"carpeta.areas «ventas» colabora {json.dumps(v.get('colabora'), ensure_ascii=False)}, "
                                    "not [«sin nombre en «Quién es quién»»] for whoever collaborates as carla@ejemplo.test")
            # the board carries no e-mails (decided by Juanjo, option A): «carpeta» brings no account
            if "@" in json.dumps(c, ensure_ascii=False):
                problems.append("carpeta brings accounts in clear: " + ", ".join(sorted(set(re.findall(r"[\w.+-]+@[\w.-]+", json.dumps(c, ensure_ascii=False)))))[:200])
    inf.escenario("Personas y acceso shows what is declared (esencial)", problems)


if __name__ == "__main__":
    flow.principal("P60", scenarios)
