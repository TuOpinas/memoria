#!/usr/bin/env python3
"""Tests mirror.py and the no-console mode of open.py and of the board's generator against the made-up root.

Use: python3 tests/session/test_mirror.py
Simulates device_stage_files by copying from the root to a copy what mirror.py asks for, round by round; checks that open.py
--sin-fechas on the copy says the same as open.py on the root (except the file dates), that the board's inventory
without dates does not change by touching dates and does by touching content, and that devolver only takes out what changed.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

HERE = pathlib.Path(__file__).resolve().parent
PLUGIN = HERE.parent.parent / "plugins" / "decisionbits-local"
MIRROR, OPEN = PLUGIN / "mirror.py", PLUGIN / "skills" / "session" / "open.py"
BUILD = PLUGIN / "skills" / "board" / "build_view.py"
tmp = pathlib.Path(tempfile.mkdtemp())
R, C = tmp / "raiz", tmp / "uploads" / "Raiz Prueba"
shutil.copytree(HERE.parent / "board" / "root", R)
old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for d, _, fs in os.walk(R):
    for f in fs:
        os.utime(os.path.join(d, f), (old, old))
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


print("No console: the root's copy (mirror.py)")
ACTIVE = "ventas/cuentas"
rounds, asked = 0, []
while rounds < 6:
    rc, out, err = run(MIRROR, "rutas", C, ACTIVE)
    if rc != 0 or out.strip() == "COMPLETE":
        break
    rounds += 1
    for r in out.split():
        asked.append(r)
        if (R / r).is_file():
            (C / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(R / r, C / r)
        else:   # device_stage_files rejects the call for a file that does not exist: it is noted and repeated without it
            run(MIRROR, "falta", C, r)
ok(out.strip() == "COMPLETE" and rounds == 3, f"three rounds and COMPLETE (rounds: {rounds})")
ok(not any(re.search(r"(^|/)(fuentes|taller|restringido)/", r) for r in asked), "asks for nothing from fuentes/, taller/ or restringido/")
ok("ventas/cuentas/decisiones.md" in asked and "ventas/area.md" in asked, "asks for area.md and the projects' records")
ok(not any(r.startswith("ventas/oculto/") for r in asked), "does not ask for a project that is not in its area's index")
# in the same conversation: opening another project asks only for its own; and what belongs to the project being opened, if it arrived a while ago, again
_, out2, _ = run(MIRROR, "rutas", C, "operacion/soporte")
ok(sorted(out2.split()) == ["operacion/soporte/proyecto.md", "operacion/soporte/sesiones.md"], f"another project in the same conversation asks only for its own ({out2.split()})")
for r in ("guia.md", "ventas/area.md", "ventas/cuentas/proyecto.md", "ventas/cuentas/decisiones.md", "ventas/cuentas/sesiones.md", "operacion/soporte/decisiones.md"):
    os.utime(C / r, (time.time() - 3600, time.time() - 3600))
_, out3, _ = run(MIRROR, "rutas", C, ACTIVE)
ok(sorted(out3.split()) == sorted(["guia.md", "ventas/area.md", "ventas/cuentas/proyecto.md", "ventas/cuentas/decisiones.md", "ventas/cuentas/sesiones.md"]),
   f"what belongs to the project being opened, brought more than ten minutes ago, is asked for again; the rest is not ({out3.split()})")
for r in out3.split():
    shutil.copy(R / r, C / r)
# the active project's deliverables' headers are brought from its listing
for f in (R / ACTIVE / "entregables").iterdir():
    if not f.is_file():
        continue      # a subfolder of entregables is not brought without a console (the board counts it, does not list it)
    (C / ACTIVE / "entregables").mkdir(parents=True, exist_ok=True)
    shutil.copy(f, C / ACTIVE / "entregables" / f.name)

# permissions without a console: the proyecto.md of each project in the index, and permissions.py on the copy sees the same as on the root
PERM = PLUGIN / "skills" / "session" / "permissions.py"
rp, asked_p = 0, []
while rp < 4:
    rc, outp, _ = run(MIRROR, "permisos", C)
    if rc != 0 or outp.strip() == "COMPLETE":
        break
    rp += 1
    for r in outp.split():
        asked_p.append(r)
        if (R / r).is_file():
            (C / r).parent.mkdir(parents=True, exist_ok=True); shutil.copy(R / r, C / r)
        else:
            run(MIRROR, "falta", C, r)
ok(outp.strip() == "COMPLETE" and rp == 1 and "operacion/soporte/proyecto.md" in asked_p and "personas/bonos/proyecto.md" in asked_p, f"«permisos» asks for the proyecto.md of each project in the index in one round ({rp})")
_, plan_root, _ = run(PERM, R, "--plan"); _, plan_copy, _ = run(PERM, C, "--plan")
norm = lambda o: sorted(l for l in o.split("\n") if l.startswith("- ") and not l.startswith("- restricted folder "))   # the restringido/ ones are looked up in Drive
ok(norm(plan_root) == norm(plan_copy) and "project operacion/soporte/ (with «Colabora:»)" in plan_copy, "permissions.py --plan on the copy sees the same projects as on the root")

print("No console: open.py on the copy")
_, o_root, _ = run(OPEN, R, ACTIVE, "--cuenta", "ana@ejemplo.com")
rc, o_copy, err = run(OPEN, C, ACTIVE, "--cuenta", "ana@ejemplo.com", "--sin-fechas")
ok(rc == 0, "open.py --sin-fechas runs on the copy" + (f": {err[-300:]}" if rc else ""))


def without_dates(t):
    t = re.sub(r"=== RECORDS.*?(?====)", "", t, flags=re.S)
    # «Claude outputs» without a console is not in the copy: it is looked at with device_list_dir (it comes last, in every mode)
    t = re.sub(r"=== CLAUDE OUTPUTS.*", "", t, flags=re.S)
    # taller/ and fuentes/ do not come in the copy (1.26.3): without a console the inventory does not count them nor warn of loose notes
    t = re.sub(r"^(taller/|fuentes/|- taller/).*\n?", "", t, flags=re.M)
    t = re.sub(r"^- (\S+\.md) · (\S+) · actualizado (\S+) · [^·\n]+", r"- \1 · \2 · actualizado \3", t, flags=re.M)   # the copy's size may differ
    return [l for l in t.split("\n") if "Trabajo sin sesión" not in l and "fecha de archivo" not in l and "Notas de taller que nada cita" not in l]


ok(without_dates(o_root) == without_dates(o_copy), "says the same as on the computer, except the file dates")
ok("taller/ and fuentes/: they do not come whole in the copy" in o_copy and "Notas de taller que nada cita" not in o_copy, "without a console it says the taller is not counted and does not give the loose notes warning (1.26.3)")
ok("mtimeMs mayor o igual que" in o_copy, "gives the instant from which to look for work without a session in the listing")
ok("bytes (without a console" in o_copy and not re.search(r"proyecto\.md: 20\d\d-", o_copy), "RECORDS without the copy's time")
# --listado: device_list_dir's listing of the project's folder, as it is; open.py works out the work without a session
import datetime as _dt
_lst = tmp / "listado.json"
_now = int(_dt.datetime.now().timestamp() * 1000); _old = 1_600_000_000_000
_lst.write_text(json.dumps({"entries": [{"name": "proyecto.md", "type": "file", "size": 9, "mtimeMs": _old}, {"name": "entregables", "type": "dir"}, {"name": "entregables/nuevo.md", "type": "file", "size": 9, "mtimeMs": _now},
                                         {"name": "taller/viejo.md", "type": "file", "size": 9, "mtimeMs": _old},
                                         {"name": "restringido/oculto.md", "type": "file", "size": 9, "mtimeMs": _now},
                                         {"name": "decisiones.md", "type": "file", "size": 9, "mtimeMs": _now}]}), encoding="utf-8")
rc, o_lst, err = run(OPEN, C, ACTIVE, "--cuenta", "ana@ejemplo.com", "--sin-fechas", "--listado", _lst)
warn = o_lst.split("=== WARNINGS")[1] if "=== WARNINGS" in o_lst else ""
ok(rc == 0 and "Trabajo sin sesión por fecha de archivo" in warn and "entregables/nuevo.md (" in warn and "decisiones.md (" in warn and "taller/viejo.md" not in warn and "oculto" not in warn and "mtimeMs" not in warn,
   "with --listado, the work without a session comes out worked out, with date and time, without restringido/ or what came before" + (f": {err[-200:]}" if rc else ""))
for bad, what in (({"entries": [{"name": "entregables/nuevo.md", "type": "file", "mtimeMs": _now}]}, "without proyecto.md: it is another folder's listing"),
                  ({"entries": [{"name": "proyecto.md", "type": "file", "mtimeMs": _old}], "truncated": True}, "truncated")):
    _lst.write_text(json.dumps(bad), encoding="utf-8")
    _, o_bad, _ = run(OPEN, C, ACTIVE, "--cuenta", "ana@ejemplo.com", "--sin-fechas", "--listado", _lst)
    ok("El listado no sirve" in o_bad and "mtimeMs mayor o igual que" in o_bad, f"a listing that is no use ({what}) does not stay silent: it is looked at by hand")

print("No console: the board's inventory without dates")
T = tmp / "tablero"
shutil.copytree(R, T, ignore=shutil.ignore_patterns())
inv = lambda: json.loads(run(BUILD, T, "--inventario", "--modo", "publico", "--sin-fechas")[1])["inventario"]
i1 = inv()
for d, _, fs in os.walk(T):
    for f in fs:
        os.utime(os.path.join(d, f), None)   # like a new copy: every date, from now
i2 = inv()
ok(i1["huella_raiz"] == i2["huella_raiz"] and i1["huellas"] == i2["huellas"], "the copy's dates do not change the fingerprints")
ok(not i2.get("sin_sesion"), "without dates there is no made-up work without a session")
p = T / ACTIVE / "proyecto.md"
p.write_text(p.read_text(encoding="utf-8").replace("a", "e", 1), encoding="utf-8")   # same size, other content
i3 = inv()
ok(i3["huella_raiz"] != i2["huella_raiz"] and i3["huellas"].get("ventas--cuentas") != i2["huellas"].get("ventas--cuentas"),
   "a change of content of the same size does change the fingerprint")

print("No console: the whole board on the copy")
# the copy the no-console update builds, from the listing: the .md outside fuentes/, taller/, restringido/ and base/
# (except base/premisas.md) and all of entregables/; with dates from now, as device_stage_files leaves them
(R / ACTIVE / "entregables" / "contrato firmado.pdf").write_bytes(b"%PDF-1.4 prueba")   # a deliverable that is not .md
TC = tmp / "copia-tablero"
markers = []
for d, ds, fs in os.walk(R):
    for f in fs:
        r = (pathlib.Path(d) / f).relative_to(R).as_posix()
        parts = r.split("/")
        if set(parts[:-1]) & {"fuentes", "taller", "restringido"} or (parts[0] == "base" and r != "base/premisas.md"):
            continue
        if f.endswith(".md"):
            (TC / r).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(R / r, TC / r)
        elif parts[-2] == "entregables":      # the top-level ones; a subfolder of entregables is not listed without a console
            markers.append(r)
(tmp / "marcas.txt").write_text("\n".join(markers), encoding="utf-8")
run(MIRROR, "marcadores", TC, tmp / "marcas.txt")
ok(all((TC / r).is_file() and (TC / r).stat().st_size == 0 for r in markers), f"the deliverables that are not .md, as empty markers ({len(markers)})")
ok(len(markers) == 1, "the test PDF comes out as a marker")


def docs(folder):
    out = {}
    for q in sorted(pathlib.Path(folder).rglob("*.json")):
        if q.name in ("indice.json", "enfoque-candidatos.json"):
            continue
        d = json.loads(q.read_text(encoding="utf-8"))
        for k in ("sincronizado", "generado", "huella_raiz", "huellas", "huella"):
            d.pop(k, None)
        out[q.relative_to(folder).as_posix()] = d
    return out


for mode in ("publico", "completo"):
    rc, out, err = run(BUILD, TC, "--inventario", "--modo", mode, "--sin-fechas")
    result = json.loads(out) if rc == 0 else {"leer": [], "inventario": {}}
    ok(rc == 0, f"{mode}: the inventory runs on the copy" + (f": {err[-300:]}" if rc else ""))
    sub = tmp / f"sub-{mode}"
    for r in result["leer"]:
        (sub / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TC / r, sub / r)
    (tmp / f"inv-{mode}.json").write_text(json.dumps(result["inventario"], ensure_ascii=False), encoding="utf-8")
    rc, _, err = run(BUILD, sub, tmp / f"out-{mode}", "--desde-inventario", tmp / f"inv-{mode}.json", "--modo", mode, "--version", "prueba", "--sin-fechas")
    ok(rc == 0, f"{mode}: generates from that inventory" + (f": {err[-300:]}" if rc else ""))
    rc, _, err = run(BUILD, R, tmp / f"directo-{mode}", "--modo", mode, "--version", "prueba", "--sin-fechas")
    a_, b_ = docs(tmp / f"out-{mode}"), docs(tmp / f"directo-{mode}")
    ok(a_ == b_ and len(a_) > 3, f"{mode}: the same comes out as on the root ({len(a_)} documents)")

print("No console: devolver only what is registered or new, without overwriting")
run(MIRROR, "instantanea", C)
WIN = "C:\\Users\\Ana\\Drive\\Unidades compartidas\\Raiz"
dev = lambda *x: json.loads(run(MIRROR, "devolver", C, WIN, "--salidas", tmp / "salidas", *x)[1])
d = dev()
ok(d["lotes"] == [] and d["retenidos"] == [] and d["sin_registrar"] == [], "without changes it returns nothing")
S, P, G = f"{ACTIVE}/sesiones.md", f"{ACTIVE}/proyecto.md", "guia.md"
for r in (S, P, G):
    run(MIRROR, "registrar", C, r, "1790000000123", (C / r).stat().st_size)
rc, _, err = run(MIRROR, "registrar", C, S, "1790000000123", "999999")
ok(rc == 3, "registrar exits with 3 if the file has not yet arrived whole")
run(MIRROR, "registrar", C, S, "1790000000123", (C / S).stat().st_size)
(C / S).write_text((C / S).read_text(encoding="utf-8") + "\nx\n", encoding="utf-8")
(C / G).write_text("", encoding="utf-8")                                    # emptied by mistake
(C / P).write_text("# corto\n", encoding="utf-8")                          # loses its header and shrinks
(C / ACTIVE / "decisiones.md").write_text("tocado sin registrar\n", encoding="utf-8")
(C / ACTIVE / "taller").mkdir(parents=True, exist_ok=True)
(C / ACTIVE / "taller" / "nota.md").write_text("---\nestado: borrador\n---\nnueva\n", encoding="utf-8")
(C / ACTIVE / "taller" / "otra.md").write_text("sin declarar\n", encoding="utf-8")
run(MIRROR, "nuevo", C, f"{ACTIVE}/taller/nota.md")
d = dev()
ent = [x for l in d["lotes"] for x in l]
rels = sorted(x["rel"] for x in ent)
ok(rels == [S, f"{ACTIVE}/taller/nota.md"], f"returns what is registered and changed and what is declared new ({rels})")
ok(next(x for x in ent if x["rel"] == S).get("expectedMtimeMs") == 1790000000123 and "expectedMtimeMs" not in next(x for x in ent if x["rel"].endswith("nota.md")),
   "with the date that protects what another person wrote, except in what is new")
held = {x["rel"]: x["motivo"] for x in d["retenidos"]}
ok(set(held) == {G, P} and "is empty" in held[G], f"holds back the emptied .md and the one that loses its header ({held})")
ok(f"{ACTIVE}/decisiones.md" in d["sin_registrar"] and f"{ACTIVE}/taller/otra.md" in d["sin_registrar"], "warns of what changed without being registered and does not return it")
ok(all(x["devicePath"].startswith(WIN + "\\ventas\\cuentas\\") for x in ent), "the path on the computer with the root's separator (Windows)")
ok(all(pathlib.Path(x["stagedPath"]).is_file() for x in ent), "each file in a new outputs folder")
d2 = dev("--forzar", P)
ok(any(x["rel"] == P for l in d2["lotes"] for x in l), "with --forzar it does return what was held back")
run(MIRROR, "hecho", C, S, f"{ACTIVE}/taller/nota.md", P)
d3 = dev()
ok(not any(x["rel"] in (S, P) for l in d3["lotes"] for x in l), "what was written stops being registered: it must be brought again before writing again")
run(MIRROR, "hecho", C, G)
ok(not any(pathlib.Path(tmp / "salidas").glob("espejo-*")), "with nothing pending, deletes its outputs folders")
rc, _, _ = run(MIRROR, "nuevo", C, "../fuera.md")
ok(rc != 0, "does not accept paths that leave the root")

print("No console: the archived records (1.23)")
R2, C2 = tmp / "raiz2", tmp / "uploads2" / "Raiz Prueba"
shutil.copytree(R, R2)
year = time.strftime("%Y")
d2 = R2 / "ventas/cuentas/decisiones.md"
(R2 / f"ventas/cuentas/decisiones-{year}.md").write_text(d2.read_text(encoding="utf-8"), encoding="utf-8")
d2.write_text(f"---\nestado: vigente\n---\n# Decisiones\n\nArchivado: decisiones-2019.md, decisiones-{year}.md, decisiones-{year}-2.md.\n", encoding="utf-8")
asked2, rounds2 = [], 0
while rounds2 < 8:
    rc, out, err = run(MIRROR, "rutas", C2, ACTIVE)
    if rc != 0 or out.strip() == "COMPLETE":
        break
    rounds2 += 1
    for r in out.split():
        asked2.append(r)
        if (R2 / r).is_file():
            (C2 / r).parent.mkdir(parents=True, exist_ok=True); shutil.copy(R2 / r, C2 / r)
        else:
            run(MIRROR, "falta", C2, r)
ok(out.strip() == "COMPLETE" and f"ventas/cuentas/decisiones-{year}.md" in asked2 and "ventas/cuentas/decisiones-2019.md" not in asked2,
   f"a fourth round brings the archived ones of this year and the previous one that «Archivado:» names, and not the old ones ({[r for r in asked2 if '-20' in r]})")
o2 = subprocess.run([sys.executable, str(OPEN), str(C2), ACTIVE, "--sin-fechas"], capture_output=True, text=True).stdout
# with the listing of the project's folder, also the archived ones «Archivado:» does not name, of any year
(R2 / "ventas/cuentas/decisiones-2018.md").write_text("---\nestado: vigente\n---\n# Decisiones\n\n## 2018-01-01 · Vieja\nDecidió: Ana\nResponde a: operacion/soporte#2018-01-01\n", encoding="utf-8")
lst = tmp / "listado.json"
lst.write_text(json.dumps({"entries": [{"name": n.name, "type": "file", "mtimeMs": 1} for n in (R2 / "ventas/cuentas").iterdir() if n.is_file()]}), encoding="utf-8")
_, out4, _ = run(MIRROR, "rutas", C2, ACTIVE, "--listado", lst)
ok(out4.split() == ["ventas/cuentas/decisiones-2018.md"], f"with --listado it asks for the missing archived ones, of any year, even if «Archivado:» does not name them ({out4.split()})")
ok("(none)" not in o2.split("=== DECISIONS")[1].split("=== SESSIONS")[0], "and the no-console opening sees the archived decisions")

print("The fourth round's year, in the organization's zone (1.24.2)")
import importlib.util as _iu, datetime as _dt2
from zoneinfo import ZoneInfo as _ZI
_sp = _iu.spec_from_file_location("mirror_mod", MIRROR); _mm = _iu.module_from_spec(_sp)
_argv = sys.argv; sys.argv = ["mirror.py"]
try:
    _sp.loader.exec_module(_mm)
except SystemExit:
    pass
sys.argv = _argv
_c = pathlib.Path(tempfile.mkdtemp())
for _z in ("Pacific/Kiritimati", "Pacific/Pago_Pago"):
    (_c / "guia.md").write_text(f"# X · esta carpeta\n\nZona horaria: {_z}\n", encoding="utf-8")
    ok(_mm.organization_year(_c) == _dt2.datetime.now(_ZI(_z)).year, f"with «Zona horaria: {_z}» the year is that zone's")
(_c / "guia.md").write_text("# X · esta carpeta\n", encoding="utf-8")
ok(_mm.organization_year(_c) == _dt2.datetime.now(_ZI("America/Mexico_City")).year, "without the line, Mexico City's")

print("The development kit's files (1.27)")
_pk = ("# P\n\n## Quién participa\nResponsable: Ana\n\n## Desarrollo\nRepositorios: acme/app\nDiseño: otra/area/entregables/diseno.md\n"
       "- **Plan:** `ventas/x/entregables/plan.md`\nConfiguración de plataforma: por crear\nDISENO: no/vale/dos.md\nSeguimiento: ../fuera.md\n"
       "Prototipos: ventas/x/proto.html · https://ejemplo.test/p\n\n## Otra\nPlan: no.md\n")
ok(_mm.kit_paths(_pk) == ["otra/area/entregables/diseno.md", "ventas/x/entregables/plan.md", "ventas/x/proto.html"],
   "brings the section's paths, without «por crear», without leaving the root, without the repeated key and without what is in another section")
# the same reading as context_core/development.py, which open.py uses: what one sees and the other does not would, without a console,
# come out as a file that does not exist
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "plugins" / "decisionbits-local" / "lib"))
from context_core import development as _dev
for _name, _text in (
        ("the normal form", _pk),
        ("the heading in lower case", _pk.replace("## Desarrollo", "## desarrollo")),
        ("a path as a link", _pk.replace("Diseño: otra/area/entregables/diseno.md", "Diseño: [el diseño](otra/area/entregables/diseno.md)")),
        ("a file that is not .md", _pk.replace("diseno.md", "diseno.pdf")),
        ("an example in a code block before", _pk.replace("## Quién participa", "```\n## Desarrollo\nPlan: ejemplo.md\n```\n\n## Quién participa")),
        ("two spaces in the heading", _pk.replace("## Desarrollo", "##  Desarrollo")),
        ("a comment with the key before", _pk.replace("Repositorios: acme/app", "<!-- Diseño: x.md -->\nRepositorios: acme/app")),
        ("\\r line breaks", _pk.replace("\n", "\r")),
        ("a hard space in the heading", _pk.replace("## Desarrollo", "##\u00a0Desarrollo"))):
    _s = _dev.development_section(_text)
    _expected = [v for k, v in _s.paths.items() if v != _dev.TO_BUILD and ".." not in v.split("/")] + \
        [v for v in _s.prototypes if "://" not in v and ".." not in v.split("/")]
    ok(sorted(_mm.kit_paths(_text)) == sorted(_expected), f"the same reading as context_core: {_name}")
ok(_mm.kit_paths("# P\n\n## Quién participa\nResponsable: Ana\n") == [], "without the section, nothing")

print()
print("All good." if not failures else f"{failures} failures.")
shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if failures else 0)
