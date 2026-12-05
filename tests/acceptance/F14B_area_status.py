#!/usr/bin/env python3
"""F14B · The area's status renders like the project's (esencial) (Juanjo's board comments, approved by Juanjo
Jiménez-Alfaro on 2026-12-04, «Sí», the six points of taller/comentarios-tablero-despues-de-p62.md; his answer of the
same day: «Siguiente» of the area is numbered now, and marking an area priority done is left for a piece of its own).

- (esencial) The area's status renders like the project's. Given an area whose `Estatus` follows writing.md section 2
  (date · **sentence**, then «- **Se completó:** …», «- **Siguiente:**» with sub-items one per line, «- **Falta
  decidir:** …», «- **Preocupa:** …», then one line per project «- `cuentas/`: how it goes»), the area page shows the
  date on the right, the lead sentence, the rows «Se completó», «Siguiente» (numbered), «Falta decidir» and «Preocupa»,
  and one line per project linked to its page. No literal «- **», backtick or date prefix is left in the text. The
  block is titled «Estatus».

Through paginaArea(D, slug, ver) of the «paginas» block of view.html, run with node (as P59 does) over the «D» of
P59_home_without_tabs.py with the area ventas given that Estatus here. No done mark of a priority is tested (Juanjo's
answer). This file also keeps inner(), the inner HTML of the elements that carry an attribute, which the other F14B_*
import.
Usage, from the repository root: python3 -I tests/acceptance/F14B_area_status.py (0 passes, 1 fails, 2 could not be
set up).
"""
import pathlib, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import P59_home_without_tabs as P59  # noqa: E402  (the sample «D», how the «paginas» block is run and how HTML is read)
import flow  # noqa: E402
import re  # noqa: E402

SENTENCE = "Dos cuentas grandes en marcha y la tarifa por decidir."
DONE = "la propuesta de Cliente Uno salió"
NEXT = ["Cerrar Cliente Uno, con Ana Prueba.", "Fijar la tarifa de mayoreo, con Beto Prueba.",
        "Preparar la visita a la planta."]
TO_DECIDE = "si la fase 2 lleva descuento, lo decide Ana Prueba"
WORRY = "que la llamada a Cliente Uno siga vencida"
PROJECT_LINES = {"ventas--cuentas": ("cuentas", "Propuesta enviada, falta la respuesta."),
                 "ventas--precios": ("precios", "En pausa hasta enero.")}
AREA_STATUS = (f"2026-12-02 · **{SENTENCE}**\n"
               f"- **Se completó:** {DONE}.\n"
               "- **Siguiente:**\n" + "".join(f"  - {t}\n" for t in NEXT)
               + f"- **Falta decidir:** {TO_DECIDE}.\n"
               f"- **Preocupa:** {WORRY}.\n"
               + "".join(f"- `{slug}/`: {line}\n" for slug, line in PROJECT_LINES.values()))
ROWS = ["Se completó", "Siguiente", "Falta decidir", "Preocupa"]
VOID = P59.VOID_TAGS


# ---------- what the F14B_* share ----------
def inner(h, attribute, value=None):
    """The inner HTML of each element of h that carries that attribute (with that value, if given), in order."""
    out = []
    opening = re.compile(r"<([a-zA-Z][\w-]*)\b([^>]*?\s" + re.escape(attribute) + r"""(?=[\s=/>])(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?[^>]*)>""")
    for m in opening.finditer(h or ""):
        v = next((g for g in (m.group(3), m.group(4), m.group(5)) if g is not None), "")
        if value is not None and P59.html.unescape(v) != value:
            continue
        tag = m.group(1).lower()
        if tag in VOID or m.group(0).endswith("/>"):
            out.append("")
            continue
        depth, pos = 1, m.end()
        for t in re.finditer(r"<(/?)" + re.escape(tag) + r"\b[^>]*>", h[pos:], re.I):
            depth += -1 if t.group(1) else 1
            if depth == 0:
                out.append(h[pos:pos + t.start()])
                break
        else:
            out.append(h[pos:])
    return out


def d_area_status():
    """P59's «D» with the area ventas carrying a writing.md-shaped Estatus."""
    D = P59.sample()
    D["areas"][0]["en_corto"] = AREA_STATUS
    return D


def status_section(problems, h, what):
    P59.check_order(problems, what, h, P59.H_AREA)
    if "Estatus" not in [t for t, _, _ in P59.headings(h)]:
        return None
    return P59.section(h, "Estatus")


def scenarios(inf):
    problems = []
    D = d_area_status()
    h = P59.html_of("paginaArea", [D, "ventas"], problems)
    if h is not None:
        s = status_section(problems, h, "the page of the area ventas")
        if s is not None:
            # the date on the right, in the block's header
            m = re.search(r"<h3\b[^>]*>\s*Estatus\s*</h3>\s*<small\b[^>]*>(.*?)</small>", h, re.S)
            if not m or P59.text_of(m.group(1)) != "2 dic":
                problems.append(f"the header of «Estatus» does not carry «2 dic» in its <small>: «{P59.text_of(m.group(1)) if m else 'no <small>'}»")
            # the lead sentence
            leads = re.findall(r"""<p\b[^>]*\bclass\s*=\s*["'][^"']*\blead\b[^"']*["'][^>]*>(.*?)</p\s*>""", s, re.S)
            if len(leads) != 1:
                problems.append(f"«Estatus» has {len(leads)} <p class=\"lead\"> (it must have one, with the sentence)")
            else:
                if SENTENCE not in P59.text_of(leads[0]):
                    problems.append(f"the lead of «Estatus» is «{P59.text_of(leads[0])[:120]}», not the sentence «{SENTENCE}»")
                if "**" in leads[0]:
                    problems.append("the lead of «Estatus» keeps the «**» of the bold")
            # the rows, in their order
            dl = re.search(r"""<dl\b[^>]*\bclass\s*=\s*["'][^"']*\best\b[^"']*["'][^>]*>(.*?)</dl\s*>""", s, re.S)
            if not dl:
                problems.append("«Estatus» has no <dl class=\"est\"> with its rows")
            else:
                pairs = re.findall(r"<dt\b[^>]*>(.*?)</dt\s*>\s*<dd\b[^>]*>(.*?)</dd\s*>", dl.group(1), re.S)
                dts = [P59.text_of(t) for t, _ in pairs]
                if dts != ROWS:
                    problems.append(f"the <dt> of «Estatus» are {dts}, not {ROWS}")
                dd = {P59.text_of(t): v for t, v in pairs}
                for row, expected in (("Se completó", DONE), ("Falta decidir", TO_DECIDE), ("Preocupa", WORRY)):
                    if row in dd and expected not in P59.text_of(dd[row]):
                        problems.append(f"the row «{row}» does not bring «{expected}»: «{P59.text_of(dd[row])[:120]}»")
                if "Siguiente" in dd:
                    ol = re.search(r"<ol\b[^>]*>(.*?)</ol\s*>", dd["Siguiente"], re.S)
                    if not ol:
                        problems.append("the row «Siguiente» does not hold an <ol>: its priorities are not numbered")
                    else:
                        lis = re.findall(r"""<li\b([^>]*)>(.*?)</li\s*>""", ol.group(1), re.S)
                        nums = [re.search(r"""data-prioridad\s*=\s*["']?(\d+)""", a) for a, _ in lis]
                        nums = [n.group(1) if n else None for n in nums]
                        if nums != ["1", "2", "3"]:
                            problems.append(f"the <li> of «Siguiente» carry data-prioridad {nums}, not [1, 2, 3]")
                        for i, (_, t) in enumerate(lis[:3]):
                            if NEXT[i] not in P59.text_of(t):
                                problems.append(f"priority {i + 1} is «{P59.text_of(t)[:80]}», not «{NEXT[i]}»")
            # one line per project, linked to its page
            for pid, (slug, line) in PROJECT_LINES.items():
                xs = inner(s, "data-estatus-proyecto", pid)
                if len(xs) != 1:
                    problems.append(f"«Estatus» has {len(xs)} elements data-estatus-proyecto=\"{pid}\" (it must have one)")
                    continue
                if not re.search(r"""data-go\s*=\s*["']p-""" + re.escape(pid) + r"""["']""", xs[0]):
                    problems.append(f"the line of {pid} does not link its page (data-go=\"p-{pid}\")")
                if line not in P59.text_of(xs[0]):
                    problems.append(f"the line of {pid} does not say how it goes («{line}»): «{P59.text_of(xs[0])[:120]}»")
            # nothing raw is left
            t = P59.text_of(s)
            for raw in ("- **", "**", "`"):
                if raw in t:
                    problems.append(f"the text of «Estatus» keeps a literal «{raw}»: «{t[:160]}»")
            if re.search(r">\s*2026-\d\d-\d\d", s) or t.startswith("2026-"):
                problems.append("an element of «Estatus» starts with the date prefix «2026-…»")
    # error case: an area with no Estatus
    D2 = P59.sample()
    D2["areas"][2]["panorama"] = None
    D2["areas"][2].pop("en_corto", None)
    h = P59.html_of("paginaArea", [D2, "personas"], problems)
    if h is not None:
        s = status_section(problems, h, "the page of the area personas (without Estatus)")
        if s is not None:
            if "Sin estatus todavía." not in P59.text_of(s):
                problems.append(f"an area without Estatus does not say «Sin estatus todavía.»: «{P59.text_of(s)[:120]}»")
            if re.search(r"<dl\b", s):
                problems.append("an area without Estatus still shows a <dl>")
    # Added (review of F14B, 2026-12-04): the generator also fills «prioridades» from the Estatus's «Siguiente»; the page
    # shows them once, in «Siguiente», and not again under «Prioridades»
    D3 = P59.sample()
    D3["areas"][0]["en_corto"] = AREA_STATUS
    D3["areas"][0]["prioridades"] = list(NEXT)
    h = P59.html_of("paginaArea", [D3, "ventas"], problems)
    if h is not None and re.search(r">\s*Prioridades\s*<", h):
        problems.append("with «Siguiente» in the Estatus, the area still shows its priorities again under «Prioridades»")
    inf.escenario("The area's status renders like the project's (esencial)", problems)


if __name__ == "__main__":   # the other F14B_* import inner() from here
    flow.principal("F14B", scenarios)
