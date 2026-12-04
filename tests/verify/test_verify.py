#!/usr/bin/env python3
"""Tests verify.sh: area.md's owner is no longer compared with guia.md (1.25), and Drive's conflicting copies.

Usage: python3 tests/verify/test_verify.py
"""
import pathlib, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import guia_122

HERE = pathlib.Path(__file__).resolve().parent
VER = HERE.parent.parent / "plugins" / "decisionbits-local" / "verify.sh"
tmp = pathlib.Path(tempfile.mkdtemp())
R = tmp / "raiz"
shutil.copytree(HERE.parent / "board" / "root", R)
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def different_owner():
    out = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True).stdout
    return [l for l in out.split("\n") if "responsable distinto" in l and "ventas" in l]


print("verify.sh: area.md's owner")
a = R / "ventas" / "area.md"
t = a.read_text(encoding="utf-8")
m = re.search(r"^Dueñ[oa]: *(.+?)\s*$", t, re.M)
name = re.split(r"\.(?:\s|$)", m.group(1))[0]
ok(not different_owner(), "the test root does not give the finding")
a.write_text(t.replace(m.group(0), f"Dueño: {name}. Consume esta área cualquier conversación comercial."), encoding="utf-8")
ok(not different_owner(), "a sentence after the name does not count as another owner")
a.write_text(t.replace(m.group(0), "Dueño: Otra Persona. Consume esta área cualquier conversación comercial."), encoding="utf-8")
ok(not different_owner(), "another name neither: since 1.25 verify does not compare area.md with the table, which is the only source (the false warnings of Ctrl+ and Escuela Fácil, 2026-11-02)")
a.write_text(t, encoding="utf-8")
print("verify.sh: Drive's conflicting copies")
import shutil as _sh
_sh.copy(R / "ventas" / "cuentas" / "decisiones.md", R / "ventas" / "cuentas" / "decisiones [Conflict].md")
(R / "ventas" / "cuentas" / "fuentes").mkdir(exist_ok=True)
(R / "ventas" / "cuentas" / "fuentes" / "contrato (1).md").write_text("x", encoding="utf-8")
out = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True).stdout
cf = [l for l in out.split("\n") if "copia en conflicto" in l]
ok(len(cf) == 1 and "decisiones [Conflict].md" in cf[0], f"marks the copy with its original beside it, and only that one ({len(cf)})")
print("verify.sh: the aportacion key (afirma until 1.21) is counted and does not block")
def without_afirma():
    r = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
    m = re.search(r"Nota: (\d+) archivos? de entregables/ y taller/ sin `aportacion:`", r.stdout)
    return (int(m.group(1)) if m else 0), r.returncode, r.stdout
old = lambda t: int((re.search(r"Nota: (\d+) archivos? con la estructura de la 1\.21", t) or [0, 0])[1])
n0, rc0, o0 = without_afirma()
old0 = old(o0)
ok(n0 > 0, f"the test root, without afirma in its deliverables and workshop, says so ({n0})")
# in a fixed order and one that does not have the line yet: rglob does not sort the same in every Python version (1.23.1's review)
ent = next(p for p in sorted(R.rglob("*.md")) if "/entregables/" in str(p).replace("\\", "/") and p.read_text(encoding="utf-8").startswith("---")
           and "estado: reemplazado" not in p.read_text(encoding="utf-8") and not re.search(r"^(aportacion|afirma):", p.read_text(encoding="utf-8"), re.M))
tx = ent.read_text(encoding="utf-8")
ent.write_text(tx.replace("\nactualizado:", '\naportacion: "Una cosa que el documento aporta."\nactualizado:', 1), encoding="utf-8")
n1, rc1, _ = without_afirma()
ok(n1 == n0 - 1, f"a deliverable with afirma stops being counted ({n0} → {n1})")
ok(rc1 == rc0, "it does not change the exit code: it does not block")
ent.write_text(tx.replace("\nactualizado:", '\naportacion: ""\nactualizado:', 1), encoding="utf-8")
n2, _, _ = without_afirma()
ok(n2 == n0, "an empty afirma counts as without afirma")
ent.write_text(tx.replace("\nactualizado:", '\nafirma: "La clave vieja también vale."\nactualizado:', 1), encoding="utf-8")
n3, rc3, o3 = without_afirma()
ok(n3 == n0 - 1 and rc3 == rc0 and old(o3) == old0 + 1, f"the old key afirma is valid, and counts as the old structure without blocking ({old0} → {old(o3)})")
ent.write_text(tx, encoding="utf-8")
print("verify.sh: the 1.21 structure is counted and does not block; the 1.22 one is read")
r = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
ok(re.search(r"Nota: \d+ archivos con la estructura de la 1\.21", r.stdout) and "guia.md (columnas" in r.stdout, "the test root, not migrated, says so in a note")
g = R / "guia.md"; gt = g.read_text(encoding="utf-8")
g.write_text(gt.replace("| Área | Qué es | Dueño | Cuenta | Quién la lee |\n|---|---|---|---|---|", "| Área | Qué es | Responsable | Cuenta | Quién la lee | Acceso |\n|---|---|---|---|---|---|"), encoding="utf-8")
r2 = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
ok("columnas de menos" in r2.stdout and "hacen falta 6" in r2.stdout, "with «Acceso» in the header, a row of five columns is marked")
g.write_text(guia_122(gt, legal="Ana y Beto").replace("| Todo el equipo | Abierta |\n", "| Todo el equipo | Quizá |\n", 1), encoding="utf-8")
r3 = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
ok("columna Acceso sin «Abierta» ni «Restringida»" in r3.stdout and "guia.md (columnas" not in r3.stdout and "columnas de menos" not in r3.stdout, "a value that is neither Abierta nor Restringida is marked; guia.md no longer counts as old")
g.write_text(gt, encoding="utf-8")
print("verify.sh: an .html without charset is warned of and does not block")
h1, h2 = ent.parent / "con-charset.html", ent.parent / "sin-charset.html"
h1.write_text('<!doctype html><html><head><META CHARSET="UTF-8"><title>x</title></head><body>á</body></html>', encoding="utf-8")
h2.write_text('<!doctype html><html><head><title>x</title></head><body>á</body></html>', encoding="utf-8")
r0 = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
h1.unlink()
r = subprocess.run(["bash", str(VER), str(R)], capture_output=True, text=True)
count = lambda t: int((re.search(r"Nota: (\d+) archivos? \.html sin `<meta charset", t) or [0, 0])[1])
ok(count(r0.stdout) == count(r.stdout) and "sin-charset.html" in r.stdout and "con-charset.html" not in r0.stdout, "it counts only the .html without the tag, ignoring case")
ok(r.returncode == rc0, "it does not change the exit code")
h2.unlink()
shutil.rmtree(tmp, ignore_errors=True)
print("verify.sh: the prose after a name in «Quién participa» is not another person (1.26.6)")
from common import raiz_migrada
RQ, _ = raiz_migrada()
MIG_ = HERE.parent / "tools" / "migrate_structure.py"
subprocess.run([sys.executable, str(MIG_), str(RQ), "--cuenta", "ana@ejemplo.test", "--personas", "--plugin", "1.26.0",
                "--nombres", "carla@ejemplo.test=Carla Prueba,eva@ejemplo.test=Eva Prueba"], capture_output=True, text=True)
pq = RQ / "ventas" / "cuentas" / "proyecto.md"
tq = pq.read_text(encoding="utf-8")
tq = re.sub(r"(## Quién participa\n)(.*?)(?=\n## |\Z)", lambda m_: m_.group(1) + "Responsable: Ana Prueba (ventas), de forma provisional, dueña del plan y de los precios.\nColabora: Persona Desconocida\n", tq, flags=re.S)
pq.write_text(tq, encoding="utf-8")
outq = subprocess.run(["bash", str(VER), str(RQ)], capture_output=True, text=True).stdout
lq = [l for l in outq.split("\n") if "Quién es quién" in l and "ventas/cuentas" in l]
ok(not any("provisional" in l or "dueña" in l or "precios" in l for l in lq), f"«, de forma provisional» and «, dueña del plan…» do not come out as names ({lq})")
ok(any("Persona Desconocida" in l for l in lq), "a real name that is not in the register does come out")

for line_, missing_ in (("Responsable: Ana Prueba y Mayra Ruiz", "Mayra Ruiz"), ("Responsable: Ana Prueba, Mayra Ruiz", "Mayra Ruiz"),
                       ("Responsable: Ana Lopes, provisional", "Ana Lopes")):
    tq2 = re.sub(r"(## Quién participa\n)(.*?)(?=\n## |\Z)", lambda m_: m_.group(1) + line_ + "\n", tq, flags=re.S)
    pq.write_text(tq2, encoding="utf-8")
    outq2 = subprocess.run(["bash", str(VER), str(RQ)], capture_output=True, text=True).stdout
    ok(any(missing_ in l and "ventas/cuentas" in l for l in outq2.split("\n")), f"«{line_}»: {missing_} comes out as a missing name")
pq.write_text(tq, encoding="utf-8")
(RQ / "guia.md").rename(RQ / "guia (1).md")
rq_ = subprocess.run(["bash", str(VER), str(RQ)], capture_output=True, text=True)
ok(rq_.returncode == 1 and "falta guia.md" in rq_.stdout, f"a root with metodo.md and without guia.md is a finding, not a 2 ({rq_.returncode})")
(RQ / "guia (1).md").rename(RQ / "guia.md")
rq_ = subprocess.run(["bash", str(VER), str(RQ / "ventas")], capture_output=True, text=True)
ok(rq_.returncode == 2, f"a path that is not a root exits with 2 ({rq_.returncode})")

print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
