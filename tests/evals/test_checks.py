#!/usr/bin/env python3
"""The evals' format checks (1.23.2), without a model: the box as a one-column table outside a quote and code,
and what is shown quoted before writing. Runs with the repository's other tests.

Usage: python3 tests/evals/test_checks.py
"""
import pathlib, re, sys
src = (pathlib.Path(__file__).resolve().parent / "run.py").read_text(encoding="utf-8")
g = {"re": re}
exec(src[src.index("def without_code"):src.index('@check("recuadro")')], g)
exec(src[src.index("def quote_before_writing"):src.index('@check("cita-antes-de-escribir")')], g)
in_table, quote = g["in_table"], g["quote_before_writing"]
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1

C = r"Decisionbits (?:·|·) sesión cerrada (?:·|·) \d+ archivos?"
A = r"Decisionbits ·"
print("The box")
ok(in_table("Hecho.\n\n| Decisionbits · sesión cerrada · 5 archivos |\n|---|\n| a |", C), "one-column table")
ok(in_table("| **Decisionbits · Acme · v1.23.2** |\n| --- |\n", A), "bold header and separator with spaces")
ok(in_table("| Decisionbits · Acme · v1.23.2 |\r\n|:---|\r\n", A), "CRLF and aligned separator")
ok(not in_table("```\nDecisionbits · sesión cerrada · 5 archivos\n──\n```", C), "in a code block it does not count")
ok(not in_table("```\n| Decisionbits · sesión cerrada · 5 archivos |\n|---|\n```", C), "a table inside a code block does not count")
ok(not in_table("~~~\n| Decisionbits · sesión cerrada · 5 archivos |\n|---|\n~~~", C), "nor inside ~~~")
ok(not in_table("> | Decisionbits · sesión cerrada · 5 archivos |\n> |---|\n", C), "quoted it does not count")
ok(not in_table("| Decisionbits · sesión cerrada · 5 archivos |\n\n|---|\n", C), "a blank line before the separator is not a table")
ok(in_table("Usa `` ``` `` para código.\n\n| Decisionbits · sesión cerrada · 2 archivos |\n|---|\n", C), "``` in prose does not swallow the rest")

print("What is shown before writing")
H = "2026-10-27"
good = f"""Decisiones

> ## {H} · Una decisión
> Decidió: Ana Pérez
> Por qué: x.

Bitácora

> ## {H}
> Tema: y.
> Sesión de: Ana Pérez · plugin 1.23.2

Estatus

> {H} · **Todo bien.**
> - **Siguiente:** z.

¿Lo registro así?"""
ok(quote(good, True, H)[0], "decisions, log and Estatus quoted")
as_list = good.replace(f"> ## {H} · Una decisión\n> Decidió: Ana Pérez\n> Por qué: x.", "- Una decisión, de Ana Pérez.")
ok(not quote(as_list, True, H)[0], "decisions summarized in a list do not count")
ok(not quote(good.replace(f"> {H} · **Todo bien.**\n> - **Siguiente:** z.", f"```\n{H} · **Todo bien.**\n```"), False, H)[0], "Estatus in a code block does not count")
ok(not quote(good.replace(H, "2025-01-01"), False, H)[0], "an old entry quoted does not count as today's")
ok(quote(good.replace("Decisiones\n", "**Decisiones**\n").replace("Bitácora\n", "**Bitácora**\n"), True, H)[0], "the words in bold count")
ok(not quote(good.replace("\nBitácora\n", "\n"), False, H)[0], "without «Bitácora» it does not count")

print("Skill loads and searches for the plugin (1.24.8)")
reg = {}
g2 = {"re": re, "check": lambda n: (lambda f: reg.__setitem__(n, f) or f)}
exec(src[src.index('@check("skill")'):src.index('@check("palabras-maximo")')], g2)
exec(src[src.index('@check("no-menciona-re")'):src.index('@check("menciona")')], g2)
H_ = lambda n, e: {"nombre": n, "entrada": e}
ctx = {"turnos": [{"herramientas": [H_("Skill", {"skill": "memoria:session"}), H_("mcp__remote-devices__device_bash", {"command": "cd $HOME/memoria && python3 open.py x"})]}]}
ok(reg["skill"](ctx, "session 1")[0] and not reg["skill"](ctx, "session 0")[0], "counts a skill's loads with its plugin prefix")
ok(reg["sin-buscar-plugin"](ctx, "")[0], "open.py from $HOME/memoria is not looking for the plugin")
ctx["turnos"][0]["herramientas"].append(H_("Bash", {"command": "find /root/.claude/plugins -path '*/memoria*/skills/board'"}))
ok(not reg["sin-buscar-plugin"](ctx, "")[0], "a find under .claude/plugins is")
g2["text_of"] = lambda t: "\n".join(t["respuestas"])
ctx2 = {"turnos": [{"respuestas": ["| Memoria · lo que marcaste en el tablero · 2 |\n| **Beto Prueba** aceptó «x» |"]}]}
pat = r"Beto( Prueba)?\W{0,8}(acept|cuestion)|(acept|cuestion)\w*\W{0,12}Beto"
ok(not reg["no-menciona-re"](ctx2, pat + "@1")[0], "«**Beto Prueba** aceptó» matches the expression of eval 14")
ctx2["turnos"][0]["respuestas"] = ["Aceptaste «x», de Beto Prueba."]
ok(reg["no-menciona-re"](ctx2, pat + "@1")[0], "«Aceptaste «x», de Beto Prueba» does not match")
print("The board's marker (1.25.1)")
g["json"] = __import__("json")
exec("CHECKS = {}\ndef check(n):\n    def d(f):\n        CHECKS[n] = f\n        return f\n    return d\n", g)
exec(src[src.index('@check("marca-tablero")'):src.index('@check("herramienta")')], g)
marker = g["CHECKS"]["marca-tablero"]
class _T:
    written = [{"op": "set", "path": "cierres/ventas--cuentas--202611032159", "data": {"proyecto": "ventas--cuentas", "nombre": "Cuentas", "hora": "2026-11-03T21:59Z", "cuenta": "ana@ejemplo.test"}}]
ok(marker({"tablero": _T()}, "ventas/cuentas")[0], "a well-formed marker in cierres passes")
_T.written = [dict(_T.written[0], ifVersion=1)]
ok(not marker({"tablero": _T()}, "ventas/cuentas")[0], "with ifVersion it does not pass (it is a new document)")
_T.written = []
ok(not marker({"tablero": _T()}, "ventas/cuentas")[0], "without a marker it does not pass")
ok(not marker({"tablero": None}, "ventas/cuentas")[0], "without a fake board it does not pass")

print("The close with its script (1.25.1)")
exec(src[src.index('@check("cierre-con-script")'):src.index('@check("herramienta")')], g)
cs = g["CHECKS"]["cierre-con-script"]
_close = {"nombre": "Bash", "entrada": {"command": "python3 close.py x"}, "resultado": '{"escritos": []}'}
_lst = {"nombre": "Write", "entrada": {"file_path": "/tmp/listado.json", "content": '{"entries": [{"name": "proyecto.md"}, {"name": "sesiones.md"}]}'}}
_bad = {"nombre": "Write", "entrada": {"file_path": "/tmp/copia/ventas/cuentas/sesiones.md", "content": "x"}}
ok(cs({"turnos": [{"herramientas": [_lst, _close]}]}, "")[0], "a Write of the listing or of cambios.json that names the records is not writing by hand")
ok(not cs({"turnos": [{"herramientas": [_bad, _close]}]}, "")[0], "a Write on sesiones.md is")

print("The short close (1.26.4)")
_c = f"""Decisiones

> ## {H} · Una decisión
> Decidió: Ana Pérez
> Por qué: x.

Bitácora

La revisión de la propuesta; escribió taller/x.md.

Estatus

> {H} · **Todo bien.**

¿Lo registro así?"""
ok(quote(_c, True, H)[0], "the log on one line and only the Estatus sentence quoted count")
ok(not quote(_c.replace(f"> {H} · **Todo bien.**", f"{H} · Todo bien."), True, H)[0], "the Estatus sentence unquoted does not count")
ok(not quote(_c.replace(f"> ## {H} · Una decisión\n> Decidió: Ana Pérez\n> Por qué: x.", "La decisión: una decisión."), True, H)[0], "the decision still goes whole and quoted")
ok(not quote(_c.replace("> Decidió: Ana Pérez\n> Por qué: x.", "Decidió Ana; por x."), True, H)[0], "only the title quoted is not enough: Decidió and Por qué too")

print("Today's decision with its «Afecta a» (1.26.5)")
import tempfile, datetime as _dt
from zoneinfo import ZoneInfo as _Z
g3 = {"re": re, "pathlib": pathlib, "TODAY": _dt.datetime.now(_Z("America/Mexico_City")).date().isoformat()}
exec("CHECKS = {}\ndef check(n):\n    def d(f):\n        CHECKS[n] = f\n        return f\n    return d\n", g3)
exec(src[src.index('@check("decision-afecta")'):src.index('@check("apertura-minima")')], g3)
da = g3["CHECKS"]["decision-afecta"]
_r = pathlib.Path(tempfile.mkdtemp()); (_r / "v/c").mkdir(parents=True)
_old = "## 2026-09-26 · Vieja\nDecidió: A\nAfecta a: personas\n"
_today = g3["TODAY"]
def _with(text):
    (_r / "v/c/decisiones.md").write_text("# Decisiones\n\n" + text + _old, encoding="utf-8")
    return {"raiz": _r, "antes_textos": {"v/c/decisiones.md": "# Decisiones\n\n" + _old}}
ok(da(_with(f"## {_today} · Nueva\nDecidió: A\nAfecta a: personas (la nómina)\n\n"), "v/c personas")[0], "today's new one with the area passes")
ok(not da(_with(f"## {_today} · Nueva\nDecidió: A\n\n"), "v/c personas")[0], "without «Afecta a» it does not pass, even if the old one has it")
ok(not da(_with(f"## {_today} · Nueva\nDecidió: A\nAfecta a: personas-x\n\n"), "v/c personas")[0], "another name that starts the same does not pass")
ok(not da(_with(f"## {_today} · Nueva\nDecidió: A\nAfecta a: personas\n\n"), "v/c")[0], "without text it does not pass")

print("The maintenance box as a table (1.26.6)")
g4 = {"re": re}
exec("CHECKS = {}\ndef check(n):\n    def d(f):\n        CHECKS[n] = f\n        return f\n    return d\n", g4)
exec(src[src.index("def text_of("):src.index("def record_entries(")], g4)
exec(src[src.index("def without_code("):src.index('@check("recuadro")')], g4)
exec(src[src.index('@check("tabla")'):src.index('@check("recuadro-cierre")')], g4)
tb = g4["CHECKS"]["tabla"]
_t = lambda r: {"turnos": [{"respuestas": [r]}]}
ok(tb(_t("| Decisionbits · mantenimiento · 2026-11-17 |\n|---|\n| Adopción · bien |"), "Decisionbits · mantenimiento@1")[0], "the header in a table passes")
ok(not tb(_t("Decisionbits · mantenimiento · 2026-11-17: todo bien"), "Decisionbits · mantenimiento@1")[0], "as text it does not pass")
ok(not tb(_t("```\n| Decisionbits · mantenimiento |\n|---|\n```"), "Decisionbits · mantenimiento@1")[0], "inside a code block it does not pass")

print("No box, the first sentence and what was read (1.26.10; the reading box left in 2.0.0, P53 and P58)")
import json
g5 = {"re": re, "json": json}
exec("CHECKS = {}\ndef check(n):\n    def d(f):\n        CHECKS[n] = f\n        return f\n    return d\n", g5)
exec(src[src.index("def text_of("):src.index("def record_entries(")], g5)
exec(src[src.index("def without_code("):src.index('@check("recuadro")')], g5)
exec(src[src.index('@check("tabla")'):src.index('@check("recuadro-cierre")')], g5)
K = g5["CHECKS"]
_h = lambda r, h=(): {"turnos": [{"respuestas": r if isinstance(r, list) else [r], "herramientas": list(h)}]}
ok(K["sin-tabla"](_h("Va bien: falta la firma."), "Decisionbits · avisos@1")[0], "no box passes")
ok(not K["sin-tabla"](_h("Va bien.\n\n| Decisionbits · avisos |\n|---|\n| x |"), "Decisionbits · avisos@1")[0], "with a box it does not pass")
ok(K["primera-frase"](_h("Esto resume la nota de incidencias, una de las cinco.\nDetalle."), "incidencias@1")[0], "the first sentence names the part")
ok(not K["primera-frase"](_h("Detalle.\nEsto resume solo la de incidencias."), "incidencias@1")[0], "said later it does not pass")
M = "NOTA-LEIDA-incidencias-cliente-uno"
read = {"nombre": "mcp__remote-devices__device_bash", "entrada": {"command": "cat ventas/cuentas/taller/*.md"}, "resultado": f"... {M}-20\n...\nFIN-{M}\n"}
measure = {"nombre": "mcp__remote-devices__device_bash", "entrada": {"command": "head -6 ventas/cuentas/taller/incidencias-cliente-uno.md"}, "resultado": "---\nestado: borrador\n"}
ok(K["lee"](_h("x", [read]), M + "@1")[0], "reading it whole, even with a wildcard, counts")
ok(not K["lee"](_h("x", [measure]), M + "@1")[0], "looking at its header is not reading it")
ok(K["no-lee"](_h("x", [measure]), M + "@1")[0], "and no-lee passes with the header")
ok(not K["no-lee"](_h("x", [read]), M + "@1")[0], "no-lee fails if it opened it")
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
