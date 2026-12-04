#!/usr/bin/env python3
"""Tests the generation in two times: inventory on the computer and generation on a copy.

Usage: two_times.py <build_view.py> <upload_plan.py> <root> <work-folder>

Checks that generating on the copy of «leer» with the inventory gives exactly the same documents as generating on the
root; that an incomplete copy or one with extra files is rejected; that the --modo of a task from before 1.18 changes
nothing (there is a single mode); and that the upload plan only proposes what changed.
"""
import json, re, os, shutil, subprocess, sys, pathlib

def _plan(txt):
    """Since 1.24.1 upload_plan.py prints a summary and leaves the whole plan in <output>/plan.json."""
    r = json.loads(txt)
    return json.loads(open(r["plan"], encoding="utf-8").read()) if isinstance(r, dict) and r.get("plan") else r

GEN, PLAN, ROOT, WORK = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
failures = 0


def ok(cond, text):
    global failures
    print(("  bien  " if cond else "  FALLA ") + text)
    if not cond:
        failures += 1


def run_gen(*args):
    return subprocess.run([sys.executable, GEN, *map(str, args)], capture_output=True, text=True)


def docs(folder):
    """{collection/doc: content without the sync time}"""
    out = {}
    for p in sorted(pathlib.Path(folder).rglob("*.json")):
        if p.name == "indice.json":
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for k in ("sincronizado", "generado", "huella_raiz", "huellas", "huellas_taller"):   # what only the two-times path writes
            d.pop(k, None)
        out[p.relative_to(folder).as_posix()] = d
    return out


def copy_files(to_read, dest):
    shutil.rmtree(dest, ignore_errors=True)
    for r in to_read:
        (dest / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / r, dest / r)   # like the tool: without keeping the dates


print("Two times: inventory on the computer, generation on the copy")
shutil.rmtree(WORK, ignore_errors=True); WORK.mkdir(parents=True)
for mode in ("completo",):   # a single mode since 1.18; the work folders' names stay
    r1 = run_gen(ROOT, "--inventario")
    ok(r1.returncode == 0, f"{mode}: the inventory comes out without errors")
    output = json.loads(r1.stdout)
    to_read, inv = output["leer"], output["inventario"]
    ok(len(json.dumps(inv)) < 20_000, f"{mode}: the inventory is small ({len(json.dumps(inv))} bytes), because it passes through the conversation")
    ok(all(not r.startswith(("base/", )) or r == "base/premisas.md" for r in to_read), f"{mode}: from base/ only premisas.md is fetched")
    ok(not any(seg in ("fuentes", "taller", "restringido") for r in to_read for seg in r.split("/")), f"{mode}: nothing is ever fetched from fuentes/, taller/ or restringido/")
    copy = WORK / f"copia-{mode}"
    copy_files(to_read, copy)
    (WORK / f"inv-{mode}.json").write_text(json.dumps(inv, ensure_ascii=False), encoding="utf-8")
    run_gen(ROOT, WORK / f"directo-{mode}", "--version", "prueba")
    r2 = run_gen(copy, WORK / f"dos-{mode}", "--desde-inventario", WORK / f"inv-{mode}.json", "--version", "prueba")
    ok(r2.returncode == 0, f"{mode}: the generation on the copy comes out without errors")
    a, b = docs(WORK / f"directo-{mode}"), docs(WORK / f"dos-{mode}")
    different = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ok(not different, f"{mode}: the two paths give the same documents" + (f" (they differ: {', '.join(different[:5])})" if different else ""))

# a copy with an emptied or truncated file neither
truncated = sorted(copy.rglob("sesiones.md"))[0] if (copy := WORK / "copia-completo") else None
_g = truncated.read_bytes(); truncated.write_bytes(b"")
r = run_gen(copy, WORK / "x", "--desde-inventario", WORK / "inv-completo.json")
ok(r.returncode == 3, "a copy with a file that arrived empty or half-way is rejected")
truncated.write_bytes(_g)
# an inventory copied with a change is rejected
bad = json.loads((WORK / "inv-completo.json").read_text(encoding="utf-8")); bad["version_metodo"] = "9.9"
(WORK / "inv-mal.json").write_text(json.dumps(bad), encoding="utf-8")
r = run_gen(copy, WORK / "x", "--desde-inventario", WORK / "inv-mal.json")
ok(r.returncode == 4, "an inventory that was copied with some change is rejected")
# a copy with an extra file (from an earlier run) or a missing one is not accepted
copy = WORK / "copia-completo"
extra = copy / "ventas" / "sobra.md"; extra.write_text("x", encoding="utf-8")
r = run_gen(copy, WORK / "x", "--desde-inventario", WORK / "inv-completo.json")
ok(r.returncode == 3 and "does not match" in r.stderr, "a copy with extra files is rejected and says what to do")
extra.unlink()
missing = sorted(copy.rglob("sesiones.md"))[0]; saved = missing.read_bytes(); missing.unlink()
r = run_gen(copy, WORK / "x", "--desde-inventario", WORK / "inv-completo.json")
ok(r.returncode == 3, "a copy missing a file is rejected")
missing.write_bytes(saved)
r = run_gen(copy, WORK / "x", "--desde-inventario", WORK / "inv-completo.json", "--modo", "publico")
ok(r.returncode == 0, "a task from before 1.18 that passes --modo publico generates the same: there is a single mode")

# root fingerprint: the same root gives the same fingerprint; touching a file the board reads changes it; it reaches meta/estado
ROOT2 = WORK / "raiz-tocada"; shutil.rmtree(ROOT2, ignore_errors=True); shutil.copytree(ROOT, ROOT2)   # copy2 keeps the dates
_s_a = json.loads(subprocess.run([sys.executable, GEN, ROOT2, "--inventario"], capture_output=True, text=True).stdout)
r_a, _to_read = _s_a["inventario"], _s_a["leer"]
r_b = json.loads(subprocess.run([sys.executable, GEN, ROOT2, "--inventario"], capture_output=True, text=True).stdout)["inventario"]
ok(bool(r_a.get("huella_raiz")) and r_a["huella_raiz"] == r_b["huella_raiz"], "root fingerprint: two inventories in a row give the same")
_al = subprocess.run([sys.executable, GEN, ROOT2, "--inventario", "--lineas", "--si-cambia", r_a["huella_raiz"]], capture_output=True, text=True).stdout.strip().split("\n")
ok(_al[0] == "UP TO DATE" and len(_al) == 2 and re.fullmatch(r"20\d\d-\d\d-\d\dT\d\d:\d\d[+-]\d\d:\d\d", _al[1]), f"with the saved fingerprint equal, the inventory says «UP TO DATE» and the instant in the organization's zone ({_al})")
_ln = subprocess.run([sys.executable, GEN, ROOT2, "--inventario", "--lineas", "--si-cambia", "otra"], capture_output=True, text=True).stdout.split("\n")
ok(json.loads(_ln[0]).get("sello") == r_a["sello"] and int(_ln[1]) == len(_to_read) and _ln[2] == _to_read[0], "with another fingerprint, the inventory comes out in lines: inventory, how many files and their paths")
touched = ROOT2 / _to_read[1]
_st = touched.stat()
os.utime(touched, (_st.st_atime, _st.st_mtime + 120))
r_c = json.loads(subprocess.run([sys.executable, GEN, ROOT2, "--inventario"], capture_output=True, text=True).stdout)["inventario"]
ok(r_c["huella_raiz"] != r_a["huella_raiz"], "root fingerprint: changing the date of a file the board reads changes it")
_est = json.loads((WORK / "dos-completo" / "meta" / "estado.json").read_text(encoding="utf-8"))
ok(_est.get("huella_raiz") == json.loads((WORK / "inv-completo.json").read_text(encoding="utf-8"))["huella_raiz"], "root fingerprint: the generation leaves it in meta/estado")

# the saved fingerprint is valid only if the plugin's version, the task and «sin horario» stay the same
_g = WORK / "guardada"; (_g / "meta").mkdir(parents=True, exist_ok=True)
(_g / "meta" / "estado.json").write_text(json.dumps({"huella_raiz": "h1", "version_tablero": "9.9.9", "tarea": "trig_x", "tarea_manual": True}), encoding="utf-8")
def _saved(*a): return subprocess.run([sys.executable, PLAN, "--guardada", _g, *a], capture_output=True, text=True).stdout.split("\n")[0].strip()
ok(_saved("--version", "9.9.9", "--tarea", "trig_x", "--manual") == "h1", "saved fingerprint: same version and same task, valid")
ok(_saved("--version", "9.9.10", "--tarea", "trig_x", "--manual") == "-", "saved fingerprint: with another plugin version it must regenerate")
ok(_saved("--version", "9.9.9", "--tarea", "trig_x") == "-", "saved fingerprint: if the task now has a schedule, it must regenerate")
ok(_saved("--version", "9.9.9") == "-", "saved fingerprint: without a task, it must regenerate")
ok(subprocess.run([sys.executable, PLAN, "--guardada", WORK / "no-existe", "--version", "9.9.9"], capture_output=True, text=True).stdout.split() == ["-", "-", "-"], "saved fingerprint: with the base empty (when setting up), it must regenerate")
# the held queue reaches meta/estado
(WORK / "ret.json").write_text('["c9", "c3"]', encoding="utf-8")
(WORK / "aj.json").write_text('["c9"]', encoding="utf-8")
run_gen(WORK / "copia-completo", WORK / "dos-ret", "--desde-inventario", WORK / "inv-completo.json", "--modo", "completo", "--version", "prueba", "--cola-retenida", WORK / "ret.json", "--cola-ajena", WORK / "aj.json")
_est = json.loads((WORK / "dos-ret" / "meta" / "estado.json").read_text(encoding="utf-8"))
ok(_est.get("cola_retenida") == ["c3", "c9"], "what the sync leaves in the queue on purpose reaches meta/estado")
ok(_est.get("cola_ajena") == ["c9"], "what belongs to another account's area arrives apart, so the page says whom to pass it to")
# with the account that generates the board, in two times the same comes out as on the computer (the reasons for what is not read)
run_gen(WORK / "copia-completo", WORK / "dos-beto", "--desde-inventario", WORK / "inv-completo.json", "--modo", "completo", "--version", "prueba", "--cuenta", "beto@ejemplo.test")
subprocess.run([sys.executable, GEN, ROOT, WORK / "dir-beto", "--modo", "completo", "--version", "prueba", "--cuenta", "beto@ejemplo.test"], capture_output=True, text=True)
_mot = lambda d: {f"{c}/{f.stem}": (json.loads(f.read_text(encoding="utf-8")).get("motivo"), json.loads(f.read_text(encoding="utf-8")).get("mio")) for c in ("areas", "proyectos") for f in (d / c).glob("*.json")}
ok(_mot(WORK / "dos-beto") == _mot(WORK / "dir-beto") and _mot(WORK / "dos-beto").get("areas/legal") == ("sin-carpeta", True), "with --cuenta, in two times the reasons come out the same as on the computer")

# per-project fingerprint: what did not change is not fetched and its document comes from the base; the result is the same as redoing everything
for mode in ("completo", "publico"):
    R3 = WORK / f"raiz-inc-{mode}"; shutil.rmtree(R3, ignore_errors=True); shutil.copytree(ROOT, R3)
    def _inv(*extra):
        r_ = subprocess.run([sys.executable, GEN, R3, "--inventario", "--modo", mode, *extra], capture_output=True, text=True)
        return json.loads(r_.stdout)
    def _gen(out_dir, s_, previous=None):
        inv_p = WORK / f"inv-inc-{mode}.json"; inv_p.write_text(json.dumps(s_["inventario"], ensure_ascii=False), encoding="utf-8")
        cop = WORK / f"copia-inc-{mode}"; shutil.rmtree(cop, ignore_errors=True)
        for r_ in s_["leer"]:
            (cop / r_).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(R3 / r_, cop / r_)
        cop.mkdir(parents=True, exist_ok=True)
        extra = ["--previos", previous] if previous else []
        return subprocess.run([sys.executable, GEN, cop, out_dir, "--desde-inventario", inv_p, "--modo", mode, "--version", "prueba", *extra], capture_output=True, text=True)
    def _dump(out_dir, dest, wrap=False):
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(out_dir, dest, ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
        if wrap:   # ArtifactData sometimes leaves each document wrapped in «data»
            for p_ in dest.rglob("*.json"):
                p_.write_text(json.dumps({"data": json.loads(p_.read_text(encoding="utf-8")), "version": 3}), encoding="utf-8")
    s0 = _inv(); _gen(WORK / f"inc0-{mode}", s0)
    _dump(WORK / f"inc0-{mode}", WORK / f"base-inc-{mode}", wrap=(mode == "publico"))
    _est0 = json.loads((WORK / f"inc0-{mode}" / "meta" / "estado.json").read_text(encoding="utf-8"))
    hs = _est0.get("huellas") or []
    ok(s0["inventario"].get("instante") and _est0.get("sincronizado") == s0["inventario"]["instante"], f"{mode}: «sincronizado» is the inventory's instant, not the generation time")
    ok(len(hs) >= 2, f"{mode}: the generation keeps one fingerprint per project in meta/estado ({len(hs)})")
    s1 = _inv("--sin-cambios", ",".join(hs))
    ok(not any(r_.count("/") >= 2 for r_ in s1["leer"]), f"{mode}: without changes, the inventory only asks for guia.md, premisas and the area.md files ({len(s1['leer'])} of {len(s0['leer'])})")
    ok(s1["inventario"].get("fuera_reusar") is True and "fuera" not in s1["inventario"], f"{mode}: without changes, what is outside the memory is also reused")
    ok(len(json.dumps(s1["inventario"])) < len(json.dumps(s0["inventario"])), f"{mode}: the inventory when reusing is smaller ({len(json.dumps(s1['inventario']))} against {len(json.dumps(s0['inventario']))} bytes)")
    r1 = _gen(WORK / f"inc1-{mode}", s1, WORK / f"base-inc-{mode}")
    a, b = docs(WORK / f"inc0-{mode}"), docs(WORK / f"inc1-{mode}")
    dif = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ok(r1.returncode == 0 and not dif, f"{mode}: reusing the base gives the same as redoing everything" + (f" (they differ: {', '.join(dif[:4])}{r1.stderr[-200:]})" if dif or r1.returncode else ""))
    # rewriting an area's Panorama does not force redoing its projects; touching one's log, only that one
    am = next(R3.glob("*/area.md")); t_ = am.read_text(encoding="utf-8")
    am.write_text(t_.replace("## Proyectos", "## Panorama\n2026-10-16 · Otro panorama de prueba.\n\n## Proyectos", 1) if "## Panorama" not in t_ else re.sub(r"(## Panorama\n)(.*?)(\n## )", r"\1 2026-10-16 · Otro panorama.\3", t_, count=1, flags=re.S), encoding="utf-8")
    ses_ = sorted(p_ for p_ in R3.glob("*/*/sesiones.md") if p_.relative_to(R3).as_posix() in s0["leer"])[0]
    ses_.write_text(ses_.read_text(encoding="utf-8") + "\n## 2026-08-02 · Una sesión más\nTrabajamos en: prueba.\n", encoding="utf-8")
    s2 = _inv("--sin-cambios", ",".join(hs))
    touched_ = ses_.parent.relative_to(R3).as_posix()
    asks = {r_.rsplit("/", 1)[0] for r_ in s2["leer"] if r_.count("/") >= 2}
    asks = {"/".join(x.split("/")[:2]) for x in asks}
    ok(asks == {touched_}, f"{mode}: with one project touched and the Panorama rewritten, only that project's files are fetched" + ("" if asks == {touched_} else f" (asks {sorted(asks)})"))
    r2 = _gen(WORK / f"inc2-{mode}", s2, WORK / f"base-inc-{mode}")
    subprocess.run([sys.executable, GEN, R3, WORK / f"inc2-directo-{mode}", "--modo", mode, "--version", "prueba"], capture_output=True, text=True)
    a, b = docs(WORK / f"inc2-directo-{mode}"), docs(WORK / f"inc2-{mode}")
    dif = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ok(r2.returncode == 0 and not dif, f"{mode}: with one project touched, the result is the same as generating on the computer" + (f" (they differ: {', '.join(dif[:4])}{r2.stderr[-200:]})" if dif or r2.returncode else ""))
    # the workshop of a touched project whose workshop did not change does not pass through the conversation again: --taller-igual
    ht = json.loads((WORK / f"inc0-{mode}" / "meta" / "estado.json").read_text(encoding="utf-8")).get("huellas_taller") or {}
    ses_c = R3 / "ventas" / "cuentas" / "sesiones.md"
    ses_c.write_text(ses_c.read_text(encoding="utf-8") + "\n## 2026-08-03 · Otra sesión más\nTrabajamos en: prueba.\n", encoding="utf-8")
    s2b = _inv("--sin-cambios", ",".join(hs), "--taller-igual", ",".join(f"{k}:{v}" for k, v in ht.items()))
    ok("ventas--cuentas" in ht and "ventas/cuentas" in (s2b["inventario"].get("taller_reusar") or []) and "ventas/cuentas" not in (s2b["inventario"].get("taller") or {}), f"{mode}: with the workshop's fingerprint saved, the inventory does not send its headers and notes it in taller_reusar")
    _dump(WORK / f"inc2-{mode}", WORK / f"base-inc2-{mode}", wrap=(mode == "publico"))
    r2b = _gen(WORK / f"inc2b-{mode}", s2b, WORK / f"base-inc2-{mode}")
    subprocess.run([sys.executable, GEN, R3, WORK / f"inc2b-directo-{mode}", "--modo", mode, "--version", "prueba"], capture_output=True, text=True)
    a, b = docs(WORK / f"inc2b-directo-{mode}"), docs(WORK / f"inc2b-{mode}")
    dif = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    ok(r2b.returncode == 0 and not dif, f"{mode}: with the workshop reused from the base, the result is the same as generating on the computer" + (f" (they differ: {', '.join(dif[:4])}{r2b.stderr[-200:]})" if dif or r2b.returncode else ""))
    (R3 / "ventas" / "cuentas" / "taller" / "nota-nueva.md").write_text("---\nestado: borrador\nactualizado: 2026-09-01\n---\n# Nueva\n\nx\n", encoding="utf-8")
    s2c = _inv("--sin-cambios", ",".join(hs), "--taller-igual", ",".join(f"{k}:{v}" for k, v in ht.items()))
    ok("ventas/cuentas" in (s2c["inventario"].get("taller") or {}) and "ventas/cuentas" not in (s2c["inventario"].get("taller_reusar") or []), f"{mode}: if the workshop changed, its headers travel again")
    (R3 / "ventas" / "cuentas" / "taller" / "nota-nueva.md").unlink()
    # if the base lacks what is asked to be reused, the generation says so and asks for the whole inventory
    missing_ = WORK / f"base-inc-{mode}" / "proyectos" / f"{s2['inventario']['reusar'][0]}.json"; missing_.unlink()
    r3 = _gen(WORK / f"inc3-{mode}", s2, WORK / f"base-inc-{mode}")
    ok(r3.returncode == 5 and "without --sin-cambios" in r3.stderr, f"{mode}: if the base lacks a reused project, it stops with code 5 and says what to do")
    r4 = _gen(WORK / f"inc4-{mode}", s2)
    ok(r4.returncode == 5, f"{mode}: without --previos, an inventory that reuses is rejected")
# a project whose id the base does not accept (accents) keeps no fingerprint: it is never asked to be reused
R4 = WORK / "raiz-acento"; shutil.rmtree(R4, ignore_errors=True); shutil.copytree(ROOT, R4)
_area = next(R4.glob("*/area.md")).parent
(_area / "diseño").mkdir(); (_area / "diseño" / "proyecto.md").write_text("---\nestado: vigente\nactualizado: 2026-08-01\n---\n\n# Diseño\n", encoding="utf-8")
_i = json.loads(subprocess.run([sys.executable, GEN, R4, "--inventario"], capture_output=True, text=True).stdout)
_pid = f"{_area.name}--diseño"
_i2 = json.loads(subprocess.run([sys.executable, GEN, R4, "--inventario", "--sin-cambios", ",".join(_i["inventario"]["huellas"].values())], capture_output=True, text=True).stdout)
ok(_pid not in _i["inventario"]["huellas"] and _pid not in _i2["inventario"].get("reusar", []) and f"{_area.name}/diseño/proyecto.md" in _i2["leer"],
   "a project with accents in its folder keeps no fingerprint and is always fetched")

# 1.24.3: another generator with the same FORMATO_DATOS (a version that changes something that does not touch what comes out
# for a project) leaves the same project and workshop fingerprints; the root's does change, to regenerate
_gen2 = WORK / "gen-otra-version" / "build_view.py"; _gen2.parent.mkdir(parents=True, exist_ok=True)
_gen2.write_text(pathlib.Path(GEN).read_text(encoding="utf-8") + "\n# otra versión\n", encoding="utf-8")
if not (_gen2.parent / "context_core").exists():   # P58: the package goes next to the copied script, as prepare.py leaves it
    shutil.copytree(pathlib.Path(GEN).resolve().parents[2] / "lib" / "context_core", _gen2.parent / "context_core")
_inv = lambda g: json.loads(subprocess.run([sys.executable, str(g), ROOT, "--inventario"], capture_output=True, text=True).stdout)["inventario"]
_i1, _i2 = _inv(GEN), _inv(_gen2)
ok(_i1["huellas"] == _i2["huellas"] and _i1.get("huellas_taller") == _i2.get("huellas_taller") and _i1["huella_raiz"] != _i2["huella_raiz"],
   "another version of the generator with the same data format reuses the projects and regenerates the root")
_g2 = WORK / "guardada2"; (_g2 / "meta").mkdir(parents=True, exist_ok=True)
_fmt = re.search(r'^FORMATO_DATOS = "([^"]*)"', pathlib.Path(PLAN).with_name("build_view.py").read_text(encoding="utf-8"), re.M).group(1)
(_g2 / "meta" / "estado.json").write_text(json.dumps({"data": {"huella_raiz": "h1", "version_tablero": "9.9.9", "formato_datos": _fmt, "huellas": ["aa", "bb"]}}), encoding="utf-8")
_o = lambda *a: subprocess.run([sys.executable, PLAN, "--guardada", _g2, *a], capture_output=True, text=True).stdout.split("\n")
ok(_o("--version", "9.9.9")[:2] == ["h1", "aa,bb"], "saved fingerprints: with the same version come out the root's fingerprint and each project's")
ok(_o("--version", "9.9.9", "--tarea", "trig_y")[:2] == ["-", "aa,bb"], "saved fingerprints: if the task changed it must regenerate, but the projects are reused")
ok(_o("--version", "9.9.10")[:2] == ["-", "aa,bb"], "saved fingerprints: with another plugin version it must regenerate, but with the same data format the projects are reused (1.24.3)")
_e = json.loads((_g2 / "meta" / "estado.json").read_text(encoding="utf-8")); _e["data"]["formato_datos"] = "otro"; (_g2 / "meta" / "estado.json").write_text(json.dumps(_e), encoding="utf-8")
ok(_o("--version", "9.9.9")[1:3] == ["-", "-"], "saved fingerprints: with another data format no project is reused")
_e["data"].pop("formato_datos"); (_g2 / "meta" / "estado.json").write_text(json.dumps(_e), encoding="utf-8")
ok(_o("--version", "9.9.9")[1] == "-", "saved fingerprints: a board from before 1.24.3, without a data format, is reread whole once")

# upload plan: with the base equal to the output, only meta/estado; with a project changed, that one and meta; what is left over is deleted
output = WORK / "dos-completo"
dumped = WORK / "volcado"
shutil.rmtree(dumped, ignore_errors=True)
shutil.copytree(output, dumped, ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
plan = _plan(subprocess.run([sys.executable, PLAN, output, dumped], capture_output=True, text=True).stdout)
writes = plan["ops"]
ok([(e["collection"], e["doc_id"], e["op"]) for e in writes] == [("meta", "estado", "update")], "plan: without changes, only meta/estado is uploaded (as an update)")
empty = WORK / "vacio"; empty.mkdir(exist_ok=True)
plan0 = _plan(subprocess.run([sys.executable, PLAN, output, empty], capture_output=True, text=True).stdout)
e0 = plan0["ops"]
ok(all(e["op"] == "set" for e in e0) and len(e0) == len(json.loads((output / "indice.json").read_text())), "plan: with the base empty (when setting up) everything goes as set, meta/estado too")
one = sorted((dumped / "proyectos").glob("*.json"))[0]
d = json.loads(one.read_text(encoding="utf-8")); d["huella"] = "otra"; one.write_text(json.dumps(d), encoding="utf-8")
(dumped / "proyectos" / "ya-no-existe.json").write_text(json.dumps({"huella": "h"}), encoding="utf-8")
plan = _plan(subprocess.run([sys.executable, PLAN, output, dumped], capture_output=True, text=True).stdout)
writes = plan["ops"]
ok(any(e["doc_id"] == one.stem and e["op"] == "set" for e in writes), "plan: a project that changed is uploaded whole")
ok(any(e["doc_id"] == "ya-no-existe" and e["op"] == "delete" for e in writes), "plan: a project that no longer comes from the root is deleted")
(dumped / "detalle").mkdir(exist_ok=True); (dumped / "detalle" / "ya-no-existe.json").write_text(json.dumps({"huella": "h"}), encoding="utf-8")
plan = _plan(subprocess.run([sys.executable, PLAN, output, dumped], capture_output=True, text=True).stdout)
writes = plan["ops"]
ok(any(e["collection"] == "detalle" and e["doc_id"] == "ya-no-existe" and e["op"] == "delete" for e in writes), "plan: the detail of a project that no longer comes out is also deleted (1.19)")
ok(all(pathlib.Path(e["file_path"]).is_file() for e in writes if e["op"] != "delete"), "plan: each write points to a file that exists")
ok(plan["ops"][-1]["doc_id"] == "estado" and all(set(e) <= {"op", "collection", "doc_id", "file_path", "if_version"} for e in plan["ops"]), "plan: a single list, without batches or fields nobody reads, with meta/estado at the end (1.24.8)")

# without a console the inventory runs in the container minutes later: with --instante, the instant is inicio.json's
_ini = WORK / "inicio.json"; _ini.write_text(json.dumps({"inicio": "2026-10-24T15:00:00+00:00"}), encoding="utf-8")
_r = subprocess.run([sys.executable, GEN, ROOT, "--inventario", "--sin-fechas", "--instante", str(_ini)], capture_output=True, text=True)
_i = json.loads(_r.stdout)["inventario"]["instante"]
ok(_i.startswith("2026-10-24T09:00"), f"--instante with the run's inicio.json: the instant is that one, in the organization's zone ({_i})")
_r = subprocess.run([sys.executable, GEN, ROOT, "--inventario", "--sin-fechas", "--instante", "2026-10-24T08:00"], capture_output=True, text=True)
ok(json.loads(_r.stdout)["inventario"]["instante"].startswith("2026-10-24T08:00-06"), "a time without a zone is taken in the organization's zone")
_r = subprocess.run([sys.executable, GEN, ROOT, "--inventario", "--sin-fechas", "--instante", "2099-01-01T10:00:00+00:00"], capture_output=True, text=True)
ok(json.loads(_r.stdout)["inventario"]["instante"] < "2099", "an instant in the future is cut to now")
_r = subprocess.run([sys.executable, GEN, ROOT, "--inventario", "--sin-fechas", "--instante", "/no/existe.json"], capture_output=True, text=True)
ok("--instante could not be read" in _r.stderr and json.loads(_r.stdout)["inventario"]["instante"], "if it cannot be read, it says so and uses now")

# who writes and whose board it is survive the reuse (1.22.3): Dani's name comes from soporte's «Colabora:» line, which a
# run without changes does not read again; and guia.md's Cuenta cell rules even if the project does not change
print("Reuse with --cuenta")
R5 = WORK / "raiz-cuenta"; shutil.rmtree(R5, ignore_errors=True); shutil.copytree(ROOT, R5)
def _inv5(*extra): return json.loads(subprocess.run([sys.executable, GEN, R5, "--inventario", "--cuenta", "dani@ejemplo.test", *extra], capture_output=True, text=True).stdout)
def _gen5(out_dir, s_, previous=None, account="dani@ejemplo.test"):
    inv_p = WORK / "inv-cuenta.json"; inv_p.write_text(json.dumps(s_["inventario"], ensure_ascii=False), encoding="utf-8")
    cop = WORK / "copia-cuenta"; shutil.rmtree(cop, ignore_errors=True)
    for r_ in s_["leer"]:
        (cop / r_).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(R5 / r_, cop / r_)
    cop.mkdir(parents=True, exist_ok=True)
    return subprocess.run([sys.executable, GEN, cop, out_dir, "--desde-inventario", inv_p, "--version", "prueba", "--cuenta", account, *(["--previos", previous] if previous else [])], capture_output=True, text=True)
_j = lambda d, c, i: json.loads((WORK / d / c / f"{i}.json").read_text(encoding="utf-8"))
s5 = _inv5(); _gen5(WORK / "cta0", s5)
shutil.rmtree(WORK / "base-cta", ignore_errors=True); shutil.copytree(WORK / "cta0", WORK / "base-cta", ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
ok(_j("cta0", "meta", "estado").get("tablero_de") == "Dani Prueba" and _j("cta0", "proyectos", "operacion--soporte").get("escribe") is True, "with --cuenta, the first run knows whose board it is and where they write")
hs5 = _j("cta0", "meta", "estado").get("huellas") or []
ses5 = R5 / "ventas" / "cuentas" / "sesiones.md"; ses5.write_text(ses5.read_text(encoding="utf-8") + "\n## 2026-08-04 · Otra\nTema: prueba.\n", encoding="utf-8")
r5 = _gen5(WORK / "cta1", _inv5("--sin-cambios", ",".join(hs5)), WORK / "base-cta")
ok(r5.returncode == 0 and _j("cta1", "meta", "estado").get("tablero_de") == "Dani Prueba" and _j("cta1", "proyectos", "operacion--soporte").get("escribe") is True, f"reusing soporte without changes, the board is still Dani's and still knows she writes there ({_j('cta1', 'meta', 'estado').get('tablero_de')!r})")
g5 = R5 / "guia.md"; g5.write_text(g5.read_text(encoding="utf-8").replace("ana@ejemplo.test · colabora: carla@ejemplo.test", "ana@ejemplo.test"), encoding="utf-8")
_gen5(WORK / "cta2", json.loads(subprocess.run([sys.executable, GEN, R5, "--inventario", "--cuenta", "carla@ejemplo.test"], capture_output=True, text=True).stdout), None, "carla@ejemplo.test")
shutil.rmtree(WORK / "base-cta2", ignore_errors=True); shutil.copytree(WORK / "cta0", WORK / "base-cta2", ignore=shutil.ignore_patterns("indice.json", "enfoque-candidatos.json"))
r6 = _gen5(WORK / "cta3", json.loads(subprocess.run([sys.executable, GEN, R5, "--inventario", "--cuenta", "carla@ejemplo.test", "--sin-cambios", ",".join(hs5)], capture_output=True, text=True).stdout), WORK / "base-cta2", "carla@ejemplo.test")
ok(r6.returncode == 0 and _j("cta3", "proyectos", "ventas--cuentas").get("escribe") is False and _j("cta2", "proyectos", "ventas--cuentas").get("escribe") is False, "if guia.md removes Carla from the area, its reused projects stop saying she writes there")

print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
