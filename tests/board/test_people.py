#!/usr/bin/env python3
"""What the generator sends for «Por persona» (1.23): each log entry with its position in the file, so that those of
the same day do not merge, and with the documents it wrote and published («Escribió:» and «Publicó:»); and the name of
a collaborator in an area. Also after reusing the base. walk.js tests the page.

Usage: python3 tests/board/test_people.py
"""
import datetime, json, pathlib, shutil, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import dos_corridas as _dos_corridas
HERE = pathlib.Path(__file__).resolve().parent
GV = HERE.parents[1] / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"


def dos_corridas(root, tmp):
    return _dos_corridas(root, tmp, fuera=False)

failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1


tmp = pathlib.Path(tempfile.mkdtemp())
root = tmp / "raiz"
shutil.copytree(HERE / "root", root)
from zoneinfo import ZoneInfo
today = datetime.datetime.now(ZoneInfo("America/Mexico_City")).date().isoformat()   # the test root's zone
ps = root / "ventas" / "cuentas" / "sesiones.md"
t = ps.read_text(encoding="utf-8")
new_entries = (f"## {today}\nTema: tercera.\nAvances: x.\nPublicó: entregables/kit-cuentas.md\nSesión de: Ana López · plugin 1.23.0\n\n"
          f"## {today}\nTema: segunda.\nAvances: y.\nEscribió: entregables/kit-cuentas.md, taller/nota-precios.md, ventas/cuentas/restringido/x.md\nSesión de: Carla Ruiz · plugin 1.23.0\n\n"
          f"## {today}\nTema: primera.\nAvances: z.\nSesión de: Carla Ruiz · plugin 1.23.0\n\n")
ps.write_text(t.replace("# Sesiones\n\n", "# Sesiones\n\n" + new_entries, 1), encoding="utf-8")
# Carla collaborates in ventas: her name, next to her account, in a project's «Colabora:» line
pp = root / "ventas" / "cuentas" / "proyecto.md"
pp.write_text(pp.read_text(encoding="utf-8").replace("## Quién participa\n", "## Quién participa\nColabora: Carla Ruiz (carla@ejemplo.test)\n", 1), encoding="utf-8")

o1, o2, reused = dos_corridas(root, tmp)
for label, out in (("when generating", o1), ("when reusing the base", o2)):
    d = json.loads((out / "proyectos" / "ventas--cuentas.json").read_text(encoding="utf-8"))
    sessions = [s for s in (d.get("sesiones_recientes") or []) + (d.get("sesiones") or []) if s.get("fecha") == today]
    by_n = {s["n"]: s for s in sessions}
    ok(len(by_n) == 3 and len({s.get("titulo") for s in sessions}) == 1, f"{label}: today's three entries arrive, distinct by their position ({sorted(by_n)})")
    third = max(by_n.values(), key=lambda s: s["n"]) if by_n else {}
    second = sorted(by_n.values(), key=lambda s: s["n"])[1] if len(by_n) == 3 else {}
    ok(third.get("publico") == ["entregables/kit-cuentas.md"] and third.get("quien") == "Ana López", f"{label}: «Publicó:» arrives as a list, with who ({third})")
    ok(second.get("escribio") == ["entregables/kit-cuentas.md", "taller/nota-precios.md"], f"{label}: «Escribió:» arrives as a list, without what is in restringido/ ({second.get('escribio')})")
    a = json.loads((out / "areas" / "ventas.json").read_text(encoding="utf-8"))
    ok("Carla Ruiz" in (a.get("colaboran_ver") or []), f"{label}: a collaborator in the area goes by their name ({a.get('colaboran_ver')})")
ok(reused, "the second run reused the base")

# the archived records (1.23): the generation reads them with the live one, with the same identifiers
print("The archived records")
def generate(r_, out):
    subprocess.run([sys.executable, str(GV), str(r_), str(tmp / out), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    return json.loads((tmp / out / "proyectos" / "ventas--cuentas.json").read_text(encoding="utf-8"))
ra = tmp / "raiz-arch"; shutil.copytree(HERE / "root", ra)
before = generate(ra, "arch-antes")
pc_ = ra / "ventas" / "cuentas"; year_ = today[:4]
(pc_ / f"decisiones-{year_}.md").write_text((pc_ / "decisiones.md").read_text(encoding="utf-8"), encoding="utf-8")
(pc_ / "decisiones.md").write_text(f"---\nestado: vigente\n---\n# Decisiones\n\nArchivado: decisiones-{year_}.md.\n\n## {today} · Una nueva\nDecidió: Ana López\nPor qué: x.\n", encoding="utf-8")
(pc_ / f"sesiones-{year_}.md").write_text((pc_ / "sesiones.md").read_text(encoding="utf-8"), encoding="utf-8")
(pc_ / "sesiones.md").write_text(f"---\nestado: vigente\n---\n# Sesiones\n\nArchivado: sesiones-{year_}.md.\n", encoding="utf-8")
after = generate(ra, "arch-despues")
ids = lambda d: sorted((x.get("id"), x.get("titulo")) for x in d.get("decisiones") or [])
archived = [x for x in after.get("decisiones") or [] if x.get("archivada")]
ok(set(ids(before)) <= set(ids(after)) and len(archived) == len(before.get("decisiones") or []) and not any(x.get("archivada") for x in after["decisiones"] if x.get("titulo") == "Una nueva"),
   "the archived decisions arrive with their usual identifiers, marked «archivada»; the new one is not")
ok(after.get("sesiones_total") == before.get("sesiones_total") and after.get("ultima_sesion") == before.get("ultima_sesion"), "the archived sessions still count: the total and the last session do not change")

# the answer to a challenge archived years ago: it stays answered on the board
rv = tmp / "raiz-vieja"; shutil.copytree(HERE / "root", rv)
pv = rv / "ventas" / "cuentas"
(pv / "decisiones-2019.md").write_text((pv / "decisiones.md").read_text(encoding="utf-8"), encoding="utf-8")
(pv / "decisiones.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\nArchivado: decisiones-2019.md.\n", encoding="utf-8")
subprocess.run([sys.executable, str(GV), str(rv), str(tmp / "vieja"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
sop = json.loads((tmp / "vieja" / "proyectos" / "operacion--soporte.json").read_text(encoding="utf-8"))
c925 = [d for d in sop.get("decisiones") or [] if d.get("id") == "2026-09-25"]
# 2.0.0 (P59): the board no longer follows challenges; the archived decision is still read
ok(bool(c925), f"a decision of an archive from years ago is still read ({c925[:1]})")

# a collaborator's name written in guia.md's Responsable cell (1.23.3): «Ana (colabora Carla Prueba)», with their
# e-mail after «colabora:» in the Cuenta cell; a name that already belongs to another account is given to nobody
print("A collaborator, named in the Responsable cell")
rg = tmp / "raiz-guia"; shutil.copytree(HERE / "root", rg)
g_ = rg / "guia.md"; gt = g_.read_text(encoding="utf-8")
gt = gt.replace("| Ana Prueba | ana@ejemplo.test · colabora: carla@ejemplo.test |", "| Ana Prueba (colabora Carla Prueba, dueña de nada) | ana@ejemplo.test · colabora: carla@ejemplo.test |", 1)
gt = gt.replace("| Beto Prueba (escribe también Ana Prueba, dueña de `contratos/`) | beto@ejemplo.test · colabora: eva@ejemplo.test |", "| Beto Prueba (colabora Ana Prueba) | beto@ejemplo.test · colabora: eva@ejemplo.test |", 1)
g_.write_text(gt, encoding="utf-8")
subprocess.run([sys.executable, str(GV), str(rg), str(tmp / "guia"), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
av = json.loads((tmp / "guia" / "areas" / "ventas.json").read_text(encoding="utf-8"))
ok(av.get("colaboran_ver") == ["Carla Prueba"] and not av.get("colaboran_sin_nombre"), f"«(colabora Carla Prueba)» gives carla@ a name ({av.get('colaboran_ver')}, {av.get('colaboran_sin_nombre')})")
al = tmp / "guia" / "areas" / "legal.json"
if al.exists():
    al_ = json.loads(al.read_text(encoding="utf-8"))
    ok("Ana Prueba" not in (al_.get("colaboran_ver") or []), f"a name that already belongs to another account (ana@) is not given to eva@ ({al_.get('colaboran_ver')})")

# in another order, or with more names than e-mails: it pairs by the e-mail's local part and they never cross (1.23.3 review)
def guide_with(fila_ventas, out):
    r_ = tmp / ("raiz-" + out); shutil.copytree(HERE / "root", r_)
    g2 = r_ / "guia.md"; g2.write_text(g2.read_text(encoding="utf-8").replace("| Ana Prueba | ana@ejemplo.test · colabora: carla@ejemplo.test |", fila_ventas, 1), encoding="utf-8")
    subprocess.run([sys.executable, str(GV), str(r_), str(tmp / out), "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    return json.loads((tmp / out / "areas" / "ventas.json").read_text(encoding="utf-8"))
v1 = guide_with("| Ana Prueba (colabora Diego Ruiz, Carla Prueba) | ana@ejemplo.test · colabora: carla@ejemplo.test, diego@ejemplo.test |", "orden")
ok(v1.get("colaboran_nombres") == {"carla@ejemplo.test": "Carla Prueba", "diego@ejemplo.test": "Diego Ruiz"}, f"in another order, each e-mail with its name ({v1.get('colaboran_nombres')})")
v2 = guide_with("| Ana Prueba (colabora Patricio Torres, dueño de `ronda/`, y Jorge Ortiz) | ana@ejemplo.test · colabora: patricio@ejemplo.test |", "mas")
ok(v2.get("colaboran_nombres") == {"patricio@ejemplo.test": "Patricio Torres"}, f"more names than e-mails: only the one the e-mail names ({v2.get('colaboran_nombres')})")
v3 = guide_with("| Ana Prueba (colabora Luis Mora, Eva Sol) | ana@ejemplo.test · colabora: x1@ejemplo.test, x2@ejemplo.test |", "cruce")
ok(not v3.get("colaboran_nombres") and v3.get("colaboran_sin_nombre") == 2, f"e-mails that name nobody: without a name, without guessing ({v3.get('colaboran_nombres')})")
v4 = guide_with("| Ana Prueba (colabora María de la Fuente) | ana@ejemplo.test · colabora: mfuente@ejemplo.test |", "particulas")
ok(v4.get("colaboran_ver") == ["María de la Fuente"], f"a name with particles ({v4.get('colaboran_ver')})")

# the name next to the e-mail in the Cuenta cell, as guia.md says: «colabora: Ana Ruiz (ana@…)» (1.24.10: in Smile Pill it came out «sin nombre»)
v5 = guide_with("| Ana Prueba | ana@ejemplo.test · colabora: Gabby Meade (gabriela.meade@ejemplo.test), Luis Mejía (lmejia@ejemplo.test) |", "celda")
ok(v5.get("colaboran_nombres") == {"gabriela.meade@ejemplo.test": "Gabby Meade", "lmejia@ejemplo.test": "Luis Mejía"} and not v5.get("colaboran_sin_nombre"), f"«Nombre (correo)» in the Cuenta cell gives the name ({v5.get('colaboran_nombres')}, without a name {v5.get('colaboran_sin_nombre')})")

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
