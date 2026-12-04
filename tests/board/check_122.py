#!/usr/bin/env python3
"""The test root migrated to 1.22 gives the board the same as unmigrated: priorities, status, closed, owner and
aportacion. Usage: check_122.py <output unmigrated> <output migrated>."""
import json, pathlib, sys
A, B = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
j = lambda d, *r: json.loads((d.joinpath(*r)).read_text(encoding="utf-8"))
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1
print("The board on the root migrated to 1.22")
va, vb = j(A, "areas", "ventas.json"), j(B, "areas", "ventas.json")
ok(va["prioridades"] == vb["prioridades"] and len(vb["prioridades"]) == 2, "the area's priorities come from the Estatus's «Siguiente», the same as from «Prioridades ahora»")
ok(vb.get("panorama", {}).get("fecha") == va["panorama"]["fecha"] and vb["panorama"]["texto"].startswith("Ventas tiene") and "**" not in vb["panorama"]["texto"], "the lists' panorama comes from the Estatus, with its date and without asterisks")
ok(vb.get("en_corto", "").startswith("2026-10-03 · **Ventas"), "the area carries its whole Estatus for the page")
ha, hb = j(A, "proyectos", "archivo--historia.json"), j(B, "proyectos", "archivo--historia.json")
ok(ha["cerrado"] and hb["cerrado"], "a closed project stays closed: «Proyecto terminado» moved to the Estatus")
sa, sb = j(A, "proyectos", "operacion--soporte.json"), j(B, "proyectos", "operacion--soporte.json")
ok(sa["en_corto"] == sb["en_corto"] and sb["dueno"] == sa["dueno"] == "Ana Prueba", "En corto becomes Estatus as it is, and Responsable gives the same name as Dueño")
ok(not sb.get("terminado") and not sb.get("estado_actual") and not sb.get("consumen"), "without Terminado significa, Estado actual or Consumen esto")
ca, cb = j(A, "proyectos", "ventas--cuentas.json"), j(B, "proyectos", "ventas--cuentas.json")
ok(cb.get("en_corto", "").startswith("2026-10-01 · **En curso desde el 2026-09-01.**") and cb.get("estado_resumen") == "En curso desde el 2026-09-01." and (sb.get("sesiones") or [{}])[0].get("titulo", "").find("(migracion)") < 0, "a project that only had Estado actual arrives with a minimal Estatus and its status line; the (migracion) entry does not travel as a session")
ok("- `cuentas/`: En curso" in vb.get("en_corto", "") and "`precios/`" not in vb.get("en_corto", ""), "the area's Estatus carries one line per active project and none of the restricted ones")
pa = {z["archivo"]: z.get("afirma") for z in (ca.get("que_hay") or {}).get("piezas", [])} if ca.get("que_hay") else None
detail = lambda d: json.loads((d / "detalle" / "ventas--cuentas.json").read_text(encoding="utf-8")) if (d / "detalle" / "ventas--cuentas.json").exists() else {}
pieces = lambda d, p: {z["archivo"]: z.get("afirma") for z in ((detail(d).get("que_hay") or {}).get("piezas") or [])}
pb = pieces(B, cb); ea = pb.pop("estado-anterior.md", None)
ok(pieces(A, ca) == pb and any(v for v in pb.values()), "what each piece contributed («afirma») reads the same as «aportacion»")
ok(bool(ea) and "antes de la 1.22" in ea, "the Estado actual that left proyecto.md is in the workshop, with its aportacion")
pa_, pb_ = j(A, "areas", "personas.json"), j(B, "areas", "personas.json")
ok(pa_.get("restringido") == pb_.get("restringido") is True, "a restricted area stays restricted, now through the Acceso column")
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
