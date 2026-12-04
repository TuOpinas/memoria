#!/usr/bin/env python3
"""F14B · The plan's cards (Juanjo's board comments, approved by Juanjo Jiménez-Alfaro on 2026-12-04).

- The plan's cards. A phase box opens a card with its objective, version, hours left out of total, pieces done out of
  total and the decisions blocking it. A piece box opens a card with what it delivers and for whom, its state, its pull
  request, its hours and «decisión pendiente» when it has one. A piece whose phase is missing says «<piece> no tiene
  fase en el plan: no sale en ninguna».

Through paginaProyecto(D, "ventas--portal", {}) and the new pure functions tarjetaFase(dv, fid) and tarjetaPieza(dv,
pid) of the «paginas» block of view.html, run with node as P59 and P61 do, over the development data by hand of
F14B_development_order.py (dv_full) and over what the generator really leaves when the plan has a piece without phase.
The phase's objective is its «en llano», or «Listo cuando» when that is empty (how the brief reads it); «for whom» is not
checked on its own: the piece's card brings «Qué entrega», which says it. The card opening is left to the eye.
Usage, from the repository root: python3 -I tests/acceptance/F14B_plan_cards.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from F14B_development_order import *  # noqa: E402,F401,F403  (P61's harness, dv_full, real_data, inner)

LOOSE = "H22a no tiene fase en el plan: no sale en ninguna"
LOOSE_WARNING = {"parte": "plan", "texto": "H22a es de la fase «», que no está en «Fases»: no sale en el tablero"}
LOOSE_PLAN = [(P05.PLAN, "| P03 · Pedido en línea | F2 |", "| H22a · Suelta |  | Algo suelto |\n| P03 · Pedido en línea | F2 |")]


def card(problems, function, dv, ident):
    h = P59.html_of(function, [dv, ident], problems)
    return None if h is None else (h, P59.text_of(h))


def check_loose(problems, h, what):
    s = P59.section(h, "Plan")
    xs = [(a.get("data-suelta"), t) for _, a, t in with_tag(s, "data-suelta")]
    if xs != [("H22a", LOOSE)]:
        problems.append(f"{what}: «Plan» has {xs} as data-suelta, not one H22a with «{LOOSE}»")
    if "«»" in P59.text_of(h) or "«»" in h:
        problems.append(f"{what}: the page says ««»» somewhere")


def scenarios(inf):
    problems = []
    dv = dv_full()
    h = page(dv, problems)
    if h is not None and "Plan" in [t for t, _, _ in P59.headings(h)]:
        s = P59.section(h, "Plan")
        phases = with_tag(s, "data-fase")
        if not phases:
            problems.append("«Plan» has no element data-fase")
        for tag, a, _ in phases:
            if tag != "button":
                problems.append(f"the phase {a.get('data-fase')} is a <{tag}>, not a <button> that opens its card")
        pieces = with_tag(s, "data-pieza")
        if not pieces:
            problems.append("«Plan» has no element data-pieza")
        for tag, a, _ in pieces:
            pid = a.get("data-pieza")
            if tag != "button" and not any(re.search(r"<button\b", x) for x in inner(s, "data-pieza", pid)):
                problems.append(f"the piece {pid} is a <{tag}> without a <button> that opens its card")
    elif h is not None:
        problems.append(f"the page of ventas--portal has no <h3> «Plan»: {[t for t, _, _ in P59.headings(h)]}")
    # the phase's card
    c = card(problems, "tarjetaFase", dv, "F3")
    if c is not None:
        _, t = c
        for e in ("El cliente arma su carrito y lo paga en línea.", "2.0.0", "faltan 6 h de 10 h", "1 de 2 piezas hechas",
                  "Si el envío se cobra aparte"):
            if e not in t:
                problems.append(f"the card of F3 does not say «{e}»: «{t[:200]}»")
        c = card(problems, "tarjetaFase", dv, "F4")
        if c is not None:
            _, t = c
            for e in ("P05 pasa", "2.1.0", "faltan 4 h de 4 h", "0 de 1 piezas hechas"):
                if e not in t:
                    problems.append(f"the card of F4 (no «en llano») does not say «{e}»: «{t[:200]}»")
            if "Si el envío se cobra aparte" in t:
                problems.append("the card of F4 brings a decision of a piece of F3")
    # the piece's card
    c = card(problems, "tarjetaPieza", dv, "P04")
    if c is not None:
        h4, t = c
        for e in ("El cliente paga con tarjeta", "en curso", "6 h", "decisión pendiente"):
            if e not in t:
                problems.append(f"the card of P04 does not say «{e}»: «{t[:200]}»")
        if "https://example.test/pr/9" in h4 and re.search(r"<a\b[^>]*href\s*=\s*[\"']https://example\.test/pr/9", h4):
            problems.append("the card of P04 links a pull request that is not on github.com")
        c = card(problems, "tarjetaPieza", dv, "P03")
        if c is not None:
            h3, t = c
            for e in ("El carrito guarda lo que el cliente elige", "unida", "4 h"):
                if e not in t:
                    problems.append(f"the card of P03 does not say «{e}»: «{t[:200]}»")
            links = [a for _, a, _ in with_tag(h3, "href") if a.get("href") == "https://github.com/muestra/portal/pull/7"]
            if len(links) != 1:
                problems.append("the card of P03 does not link its pull request https://github.com/muestra/portal/pull/7")
            if "decisión pendiente" in t:
                problems.append("the card of P03, without «Para antes», says «decisión pendiente»")
    # a piece without phase, by hand and from the generator
    dv = dv_full()
    dv["plan"]["piezas"].append({"id": "H22a", "nombre": "Suelta", "fase": "", "entrega": "Algo suelto", "estado": None,
                                 "fecha_estado": None, "escenarios": [], "horas": None, "para_antes": ""})
    dv["avisos"] = [dict(LOOSE_WARNING)]
    h = page(dv, problems)
    if h is not None:
        check_loose(problems, h, "by hand")
    _, d = real_data(problems, with_drawings=False, changes=LOOSE_PLAN)
    if d is not None:
        if LOOSE_WARNING not in (d.get("avisos") or []):
            raise flow.Montaje(f"the generator does not leave the warning the test starts from: {json.dumps(d.get('avisos'), ensure_ascii=False)[:200]}")
        h = page(d, problems)
        if h is not None:
            check_loose(problems, h, "from the generator")
    inf.escenario("The plan's cards", problems)


if __name__ == "__main__":
    flow.principal("F14B", scenarios)
