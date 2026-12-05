#!/usr/bin/env python3
"""Tests the «Qué hay» rules of build_view.py that the test root does not cover (1.22.1, findings 26 and 27 of 1.21's
review): which step names a piece and how reemplazado_por is resolved.

Usage: python3 tests/board/test_whats_there.py
"""
import ast, datetime, pathlib, re, sys

GV = pathlib.Path(__file__).resolve().parents[2] / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
src = GV.read_text(encoding="utf-8")
tree = ast.parse(src)
ns = {"re": re, "datetime": datetime, "NO_DATES": False}
for n in tree.body:   # only what is needed, without running the script
    names = [t.id for t in getattr(n, "targets", []) if isinstance(t, ast.Name)]
    if (isinstance(n, ast.FunctionDef) and n.name in ("whats_there", "mentions_piece", "is_valid_date")) or set(names) & {"STOP", "SIGNIFICANT_WORDS"}:
        exec(compile(ast.Module([n], []), str(GV), "exec"), ns)
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


def piece(file, title=None, **kw):
    return dict({"archivo": file, "nombre": pathlib.Path(file).stem, "titulo": title, "estado": "borrador", "actualizado": "2026-10-01"}, **kw)


print("Qué hay: which step names a piece")
names_it = ns["mentions_piece"]
ok(not names_it(piece("plan.md"))("Usar la plantilla del plan de ventas."), "«plan» alone, nor inside «plantilla», names plan.md")
ok(names_it(piece("plan.md"))("Revisar plan.md con Ana.") and names_it(piece("plan.md"))("Revisar el «plan» con Ana."), "with its extension or in quotes, it does")
ok(names_it(piece("plan.md"))("Revisar `entregables/plan.md`.") and names_it(piece("plan.md"))("Pasar a vigente ventas/cuentas/taller/plan.md") and not names_it(piece("plan.md"))("Ver otra/carpeta/plan.md"), "with its path of entregables/ or taller/ too, not with any path")
ok(names_it(piece("kit-cuentas.md"))("Actualizar el kit-cuentas antes del lunes.") and not names_it(piece("kit-cuentas.md"))("Actualizar el kit-cuentas-v2."), "a compound name, as a whole word")
pdoc = {"pasos": [{"texto": "Mandar la propuesta al cliente nuevo.", "naturaleza": "x"},
                  {"texto": "Decidir el precio de la fase 2.", "naturaleza": "x"}],
        "entregables": []}
workshop = [piece("nota-a.md", "Propuesta de precios para el cliente grande"), piece("nota-b.md", "Precio de la fase 2")]
_, det = ns["whats_there"](pdoc, [dict(t, tipo="taller") for t in workshop], [], "ventas/cuentas")
pieces = {p["archivo"]: p for p in det["piezas"]}
ok("pasos" not in pieces["nota-a.md"], "two loose words in common ({propuesta, cliente}) are no longer enough with a longer title")
ok(pieces["nota-b.md"].get("pasos") == ["Decidir el precio de la fase 2."], "a title of two significant words is named with both")

print("Qué hay: reemplazado_por by path")
deliverables = [piece("v1.md", "Versión uno", estado="reemplazado", reemplazado_por="ventas/cuentas/entregables/v2.md"),
        piece("v2.md", "Versión dos", estado="reemplazado", reemplazado_por="entregables/v3.md"),
        piece("v3.md", "Versión tres", estado="vigente"),
        piece("viejo.md", "Viejo", estado="reemplazado", reemplazado_por="otra/cosa/entregables/v3.md"),
        piece("doble.md", "Doble", estado="reemplazado", reemplazado_por="nota.md")]
workshop2 = [piece("nota.md", "Nota del taller"), piece("previa.md", "Previa", estado="reemplazado", reemplazado_por="taller/nota.md")]
deliverables.append(piece("nota.md", "Nota entregable", estado="vigente"))
res, det = ns["whats_there"]({"pasos": [], "entregables": deliverables}, workshop2, [], "ventas/cuentas")
chains = [[n["titulo"] for n in c["pasos"]] for c in det["trayectoria"]]
ok(["Versión uno", "Versión dos", "Versión tres"] in chains, f"the chain is built with the path from the root and from the project ({chains})")
ok(["Previa", "Nota del taller"] in chains, "taller/nota.md points to the workshop's, not to the deliverable of the same name")
res2, det2 = ns["whats_there"]({"pasos": [], "entregables": [piece("v1.md", "Versión uno", estado="reemplazado", reemplazado_por="entregables/nota.md"), piece("nota.md", "Nota entregable", estado="vigente")]},
                           [piece("nota.md", "Nota del taller")], [], "ventas/cuentas")
ok([[n["titulo"] for n in c["pasos"]] for c in det2["trayectoria"]] == [["Versión uno", "Nota entregable"]], "a deliverable and a workshop note with the same name are not confused")
ok(res.get("reemplazos_sin_resolver") == 2, f"those of another project and the ambiguous name do not resolve, and are counted ({res.get('reemplazos_sin_resolver')})")

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
