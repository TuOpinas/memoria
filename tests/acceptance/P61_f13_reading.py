#!/usr/bin/env python3
"""P61 · Fixes of Juanjo's reading of F13's candidate, a development project's page (approved by Juanjo
Jiménez-Alfaro on 2026-12-03, «Sí y opción A»; brief decisionbits-product/plugin/taller/encargo-arreglos-lectura-F13.md).

- The development page shows its design. «Qué es» links the design document and the plan, from the paths of the
  «Desarrollo» section, like the board's other local documents (their path in the folder). A design written with English
  headings («Objective», «Scope» with its «Out of scope:» line, «Open», «Rules», «How it works») is read like the
  Spanish one, and nothing says «El diseño no tiene …» for a section that is there under its English name.
- Pieces link to their pull requests. When the follow-up recorded a piece's pull request (a «Pull request» column with
  «#n», «organización/repositorio#n» or the link), the generator carries its address and the piece's chip in «Fases y
  piezas» is a link to it, with today's tooltip (name, state and date); a piece without one stays a plain chip.

By running the board's generator over P61's sample root (from P05_readers.py) with the design and the follow-up
changed here, and paginaProyecto of the «paginas» block of view.html with node over P61's «D».

Superseded by F14B (Juanjo's board comments, 2026-12-04): «Qué es» links the design and no longer the plan (no plan
line and no plan path in the page); the section «Fases y piezas» is now «Plan»; and a piece's pull request is linked from
its card (tarjetaPieza), since the piece's box opens that card: the box keeps its tooltip.
Usage, from the repository root: python3 -I tests/acceptance/P61_f13_reading.py (0 passes, 1 fails, 2 could not be set
up).
"""
import pathlib, sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from P61_page_top_to_bottom import *  # noqa: E402,F401,F403  (what P61 shares)

# the sample's design with the headings in English, and «Scope» and «Open» added
IN_ENGLISH = [
    (P05.DISENO, "## Objetivo\n", "## Objective\n"),
    (P05.DISENO, "## Cómo funciona\n",
     "## Scope\n" + "".join(f"- {t}\n" for t in SCOPE) + f"\nOut of scope: {OUT_OF_SCOPE}\n\n## How it works\n"),
    (P05.DISENO, "## Reglas\n", "## Rules\n"),
    (P05.DISENO, "## Componentes\n", "## Open\n" + "".join(f"- {t}\n" for t in OPEN_ITEMS) + "\n## Componentes\n"),
]
SAMPLE_REPO = "muestra/portal"
PR_P01 = f"https://github.com/{SAMPLE_REPO}/pull/12"
PR_P02 = "https://github.com/otra/cosa/pull/14"
WITH_PR = [(P05.SEGUIMIENTO, "## 2026-11-20\n| Pieza | Estado |\n|---|---|\n| P01 | unida |\n| P02 | en curso |\n",
            "## 2026-11-20\n| Pieza | Estado | Pull request |\n|---|---|---|\n| P01 | unida | #12 |\n"
            f"| P02 | en curso | otra/cosa#14 |\n")]


def design_in_english(problems):
    d = development_data(*generate_in(root(IN_ENGLISH)), problems)
    if d is None:
        return
    P05.igual(problems, "diseno.objetivo («Objective»)", P05.saca(d, "diseno", "objetivo"), P05.OBJETIVO)
    P05.igual(problems, "diseno.alcance («Scope»)", P05.saca(d, "diseno", "alcance"), SCOPE)
    P05.igual(problems, "diseno.no_entra («Out of scope:»)", P05.saca(d, "diseno", "no_entra"), OUT_OF_SCOPE)
    P05.igual(problems, "diseno.abierto («Open»)", P05.saca(d, "diseno", "abierto"), OPEN_ITEMS)
    P05.igual(problems, "diseno.como_funciona («How it works»)", P05.saca(d, "diseno", "como_funciona"), P05.PASOS)
    rules = P05.saca(d, "diseno", "reglas")
    if not isinstance(rules, list) or [r.get("regla") for r in rules] != [r["regla"] for r in P05.REGLAS]:
        problems.append(f"diseno.reglas («Rules») is {json.dumps(rules, ensure_ascii=False)[:160]}")
    P05.igual(problems, "diseno.faltan (everything is there, in English)", P05.saca(d, "diseno", "faltan"), [])
    # the page: no «El diseño no tiene»
    h = P59.html_of("paginaProyecto", [d_with_development(d), PORTAL_ID, DEV_TAB], problems)
    if h is not None and "El diseño no tiene" in P59.text_of(P59.section(h, "Qué es")):
        problems.append("with the sections in English, «Qué es» still says «El diseño no tiene …»")


def design_documents(problems):
    h = P59.html_of("paginaProyecto", [d_with_development(dev_by_hand()), PORTAL_ID, DEV_TAB], problems)
    if h is None:
        return
    q = P59.section(h, "Qué es")
    docs = {a.get("data-doc-dev"): t for _, a, t in with_tag(q, "data-doc-dev")}
    if "plan" in docs:   # F14B: no line for the plan
        problems.append("«Qué es» still links the plan (data-doc-dev=\"plan\")")
    for k, path in (("diseno", P05.DISENO),):   # F14B: the plan's line is gone
        if k not in docs:
            problems.append(f"«Qué es» does not link the document «{k}» (data-doc-dev=\"{k}\"): it brings {sorted(x for x in docs if x)}")
        elif path not in docs[k]:
            problems.append(f"the link to the document «{k}» does not say its path in the folder ({path}): «{docs[k]}»")
    # without a plan in the sources, only the design
    dev = dev_by_hand()
    dev["fuentes"]["plan"] = None
    h = P59.html_of("paginaProyecto", [d_with_development(dev), PORTAL_ID, DEV_TAB], problems)
    if h is not None:
        ks = [a.get("data-doc-dev") for _, a, _ in with_tag(P59.section(h, "Qué es"), "data-doc-dev")]
        if ks != ["diseno"]:
            problems.append(f"without a plan, «Qué es» links {ks}, not only the design")


def pieces_with_pull_request(problems):
    # the generator: the follow-up's column «Pull request» arrives as each piece's «pr»
    d = development_data(*generate_in(root(WITH_PR)), problems)
    if d is not None:
        pieces = {z.get("id"): z for z in (P05.saca(d, "plan", "piezas") or []) if isinstance(z, dict)}
        P05.igual(problems, "P01.pr («#12» with the section's repository)", (pieces.get("P01") or {}).get("pr"), PR_P01)
        P05.igual(problems, "P02.pr («otra/cosa#14»)", (pieces.get("P02") or {}).get("pr"), PR_P02)
        if (pieces.get("P03") or {}).get("pr"):
            problems.append("P03, without a pull request in the follow-up, brings «pr»")
    d0 = development_data(*generate_in(root()), problems)   # without the column: no piece carries «pr»
    if d0 is not None and any(isinstance(z, dict) and z.get("pr") for z in (P05.saca(d0, "plan", "piezas") or [])):
        problems.append("without the column «Pull request», some piece brings «pr»")
    # the page: the chip of a piece with «pr» is a link that opens outside, with its tooltip; without «pr», it is not
    dev = dev_by_hand()
    pr = "https://github.com/muestra/portal/pull/7"
    for z in dev["plan"]["piezas"]:
        if z["id"] == "P03":
            z["pr"] = pr
    h = P59.html_of("paginaProyecto", [d_with_development(dev), PORTAL_ID, DEV_TAB], problems)
    if h is None:
        return
    chips = {a.get("data-pieza"): (tag, a) for tag, a, _ in with_tag(P59.section(h, "Plan"), "data-pieza")}   # F14B: «Plan»
    tag, a = chips.get("P03", (None, {}))
    if not all(x in (a.get("data-tip") or "") for x in ("P03", "Carrito", "unida")):
        problems.append(f"the chip of P03 lost its tooltip (name, state and date): «{a.get('data-tip')}»")
    # F14B: the link to the pull request is in the piece's card
    for pid, link in (("P03", pr), ("P04", None)):
        c = P59.html_of("tarjetaPieza", [dev, pid], problems)
        if c is None:
            break
        links = [x for _, x, _ in with_tag(c, "href") if "github.com" in (x.get("href") or "")]
        if link and not any(x.get("href") == link and x.get("target") == "_blank" and "noopener" in (x.get("rel") or "") for x in links):
            problems.append(f"the card of {pid}, with a pull request, has no link to {link} that opens outside")
        if not link and links:
            problems.append(f"the card of {pid}, without a pull request, links {links[0].get('href')}")


def scenarios(inf):
    p = []
    design_in_english(p)
    design_documents(p)
    inf.escenario("The development page shows its design", p)
    p = []
    pieces_with_pull_request(p)
    inf.escenario("Pieces link to their pull requests", p)


if __name__ == "__main__":
    flow.principal("P61", scenarios)
