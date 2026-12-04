#!/usr/bin/env python3
"""The why of old decisions goes apart (1.19): of each project, the five most recent decisions and the challenges stay
whole, and the «porque» and «descartamos» of the others go to detalle/<project>.

Usage: python3 tests/board/test_texts.py
"""
import json, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent
T = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "board"
tmp = pathlib.Path(tempfile.mkdtemp()); R = tmp / "raiz"
shutil.copytree(HERE / "root", R)
dec = R / "archivo" / "historia" / "decisiones.md"
entries = "".join(f"## 2026-08-{d:02d} · Decisión de prueba {d}\nDecidió: Ana Prueba\nPor qué: PORQUE-{d} explica la decisión.\nDescartamos: DESCARTE-{d}.\nAfecta a: entregables/x.md\n\n" for d in range(20, 12, -1))
dec.write_text(dec.read_text(encoding="utf-8") + "\n" + entries, encoding="utf-8")
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1
print("The why of old decisions, apart")
subprocess.run([sys.executable, str(T / "build_view.py"), str(R), str(tmp / "s"), "--version", "prueba"], check=True, capture_output=True)
p = json.loads((tmp / "s/proyectos/archivo--historia.json").read_text())
ds = [d for d in p["decisiones"] if d.get("tipo") != "cuestionamiento"]
ok(len(ds) == 8 and all(d.get("porque") for d in ds[:5]) and not any(d.get("porque") or d.get("descartamos") for d in ds[5:]), "the five most recent stay whole; the others, without why or discarded options")
ok(all(d.get("texto_aparte") for d in ds[5:]) and all(d.get("titulo") and d.get("fecha") for d in ds), "the others keep title and date and say where their text is")
tx = json.loads((tmp / "s/detalle/archivo--historia.json").read_text())
ok(sorted(v["porque"] for v in tx["decisiones"].values()) == ["PORQUE-13 explica la decisión.", "PORQUE-14 explica la decisión.", "PORQUE-15 explica la decisión."], "their text goes to detalle/<project>")
vc = tmp / "s/detalle/ventas--cuentas.json"
ok(not vc.exists() or "decisiones" not in json.loads(vc.read_text()), "a project with five decisions or fewer does not split them")
pc = json.loads((tmp / "s/proyectos/ventas--cuentas.json").read_text())
dc = json.loads(vc.read_text()) if vc.exists() else {}
ok(len(pc.get("sesiones") or []) <= 1 and (not pc.get("sesiones_aparte") or len(dc.get("sesiones") or []) == pc["sesiones_aparte"]), "of the log the last session stays and the others go to the detail")
ok(("estado_actual" in pc) != bool(pc.get("estado_aparte")) and (not pc.get("estado_aparte") or dc.get("estado_actual")), "the full status either stays or goes to the detail, it is never lost")
idx = json.loads((tmp / "s/indice.json").read_text())
ok(any(i["coleccion"] == "detalle" for i in idx), "the index lists it to upload it")
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
