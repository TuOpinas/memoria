#!/usr/bin/env python3
"""P08 · Board's Desarrollo tab: summary and plan (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-23, in the plan).

The seven scenarios of «Hecha cuando», one by one: the summary and the plan as a board, a phase's detail, a piece's,
each source's date, without a follow-up, with the pieces table unreadable, and the «Desarrollo» mark.

Through the single entry of F2's four pieces: the board generator on P05_readers.py's sample root, and what it
writes in desarrollo/ventas--portal.json and in proyectos/. What is only seen on screen (columns, cards, the click that
opens the detail, the mark wherever the project is listed) is left for the verification: RESUMEN.md says so.
Usage, from the repository root: python3 -I tests/acceptance/P08_development_tab.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P05_readers import *  # noqa: E402,F401,F403  (the sample, how the generator is run and what the sample says: one single copy)


def summary(d, problems):
    """The tab's summary: objective, «Cómo funciona» in order and rules."""
    igual(problems, "the objective", saca(d, "diseno", "objetivo"), OBJETIVO)
    igual(problems, "«Cómo funciona», in order", saca(d, "diseno", "como_funciona"), PASOS)
    igual(problems, "the rules", saca(d, "diseno", "reglas"), REGLAS)


def scenarios(rep):
    # 1 · The tab shows the summary and the plan as a board: one column per phase, in order, with its pieces, and the
    #     state from the last follow-up and its date
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        summary(d, problems)
        igual(problems, "the board's columns (phases in order, with their pieces)",
              [(saca(f, "id"), saca(f, "piezas")) for f in saca(d, "plan", "fases") or []], [(f[0], f[6]) for f in FASES])
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        for pid in PIEZAS:
            if pid not in seen:
                problems.append(f"there is no card for {pid}")
        for pid, state in ULTIMO.items():
            igual(problems, f"the state of {pid}'s card", saca(seen, pid, "estado"), state)
        igual(problems, "the follow-up's date", saca(d, "fuentes", "seguimiento", "fecha"), FECHA_ULTIMO)
        if avisos(d, "plan"):   # with the whole plan there is nothing to warn about it (the opposite, in scenario 6)
            problems.append(f"there are warnings about the plan with the whole plan: {json.dumps(avisos(d, 'plan'), ensure_ascii=False)}")
    rep.escenario("The tab shows the summary and the plan as a board", problems)

    # 2 · A phase opens its detail: in plain words, who can do what, version and «Listo cuando»
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        seen = por_clave(saca(d, "plan", "fases"), "id")
        for fid, _, who_can, version, done, plain, _ in FASES:
            f = seen.get(fid)
            if f is None:
                problems.append(f"phase {fid} is missing")
                continue
            for field, expected in (("que_podra", who_can), ("version", version), ("listo_cuando", done)):
                igual(problems, f"«{field}» of {fid}", f.get(field), expected)
            if not isinstance(f.get("en_llano"), str) or plain not in f["en_llano"]:   # the sentence; it may carry more
                problems.append(f"«en_llano» of {fid} does not carry «{plain}»")
    rep.escenario("A phase opens its detail", problems)

    # 3 · A piece opens its detail: what it delivers, its scenarios and who approved them
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        for pid, (_, _, delivers, approved, scens) in PIEZAS.items():
            p = seen.get(pid)
            if p is None:
                problems.append(f"piece {pid} is missing")
                continue
            for field, expected in (("entrega", delivers), ("aprobo", approved)):
                igual(problems, f"«{field}» of {pid}", p.get(field), expected)
            shown = p.get("escenarios") or []
            igual(problems, f"the titles of {pid}'s scenarios", [saca(e, "titulo") for e in shown],
                  [t for t, _ in scens])
            for (title, lines), e in zip(scens, shown):
                text = saca(e, "texto") or ""
                for line in lines:
                    if not isinstance(text, str) or line not in text:
                        problems.append(f"the text of {pid}'s scenario «{title}» does not carry «{line}»")
    rep.escenario("A piece opens its detail", problems)

    # 4 · Each source says its date: the design's, the plan's and the follow-up's
    problems = []
    d = pestana(*generar(), problems)
    if d is not None:
        for part, field, date in (("diseno", "actualizado", FECHA_DISENO), ("plan", "actualizado", FECHA_PLAN),
                                  ("seguimiento", "fecha", FECHA_ULTIMO)):
            f = saca(d, "fuentes", part)
            if not isinstance(f, dict):
                problems.append(f"«fuentes.{part}» is {json.dumps(f)}")
                continue
            igual(problems, f"the date of «fuentes.{part}»", f.get(field), date)
    rep.escenario("Each source says its date", problems)

    # 5 · Without a follow-up the plan is still shown: «Seguimiento: por crear» and without the file
    problems = []
    d = pestana(*generar([(PROYECTO_MD, f"Seguimiento: {SEGUIMIENTO}", "Seguimiento: por crear")], [SEGUIMIENTO]),
                problems)
    if d is not None:
        sources = saca(d, "fuentes")
        if not isinstance(sources, dict) or "seguimiento" not in sources or sources["seguimiento"] is not None:
            problems.append(f"«fuentes.seguimiento» is not null: {json.dumps(saca(sources, 'seguimiento'), ensure_ascii=False)}")
        seen = por_clave(saca(d, "plan", "piezas"), "id")
        igual(problems, "the plan's pieces", sorted(seen), sorted(PIEZAS))
        igual(problems, "the plan's phases", [saca(f, "id") for f in saca(d, "plan", "fases") or []], [f[0] for f in FASES])
        for pid, p in seen.items():
            if p.get("estado") is not None or p.get("fecha_estado") is not None:
                problems.append(f"{pid} carries a state with no follow-up: {p.get('estado')!r}, {p.get('fecha_estado')!r}")
        if not avisos(d, "seguimiento"):
            problems.append("no warning of the «seguimiento» part says there is no follow-up yet")
    rep.escenario("Without a follow-up the plan is still shown", problems)

    # 6 · What cannot be read is said, and the rest is drawn: the plan's pieces table, unreadable
    problems = []
    table = ("| Pieza | Fase | Qué entrega |\n|---|---|---|\n"
             "| P01 · Lista de productos | F1 | La tienda muestra todos los productos con su categoría |\n"
             "| P02 · Precios | F1 | Cada producto muestra su precio vigente |\n"
             "| P03 · Pedido en línea | F2 | El cliente arma un pedido y lo paga |\n")
    d = pestana(*generar([(PLAN, table, "Pieza, fase y qué entrega: P01 en F1, P02 en F1 y P03 en F2.\n")]), problems)
    if d is not None:
        if not avisos(d, "plan"):
            problems.append(f"no warning of the «plan» part says its pieces table could not be read: "
                            f"warnings = {json.dumps(saca(d, 'avisos'), ensure_ascii=False)}")
        summary(d, problems)
    rep.escenario("What cannot be read is said, and the rest is drawn", problems)

    # 7 · Development projects carry a mark: the portal (with the section) does, the campaign (without it) does not
    problems = []
    rc, output, out = generar()
    if rc != 0:
        problems.append(f"the board generator exited with {rc}, not 0")
    else:
        with_s, without_s = leer(out, "proyectos", PORTAL), leer(out, "proyectos", CAMPANA)
        if with_s is None or without_s is None:
            problems.append("proyectos/ventas--portal.json or proyectos/ventas--campana.json is missing")
        else:
            if with_s.get("desarrollo") is not True:
                problems.append(f"the portal, with «## Desarrollo», does not carry the mark: «desarrollo» is {with_s.get('desarrollo')!r}")
            if without_s.get("desarrollo", False) is not False:
                problems.append(f"the campaign, without the section, carries the mark: «desarrollo» is {without_s.get('desarrollo')!r}")
        if leer(out, "desarrollo", PORTAL) is None:
            problems.append(f"the portal has no tab: there is no desarrollo/{PORTAL}.json")
        if (out / "desarrollo" / f"{CAMPANA}.json").exists():
            problems.append(f"the campaign, without the section, has a tab: there is desarrollo/{CAMPANA}.json")
    rep.escenario("Development projects carry a mark", problems)


flow.principal("P08", scenarios)
