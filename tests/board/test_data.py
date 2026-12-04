#!/usr/bin/env python3
"""data.py (1.24.1): the board's data go as published files and come back from them without losing anything; the base
keeps only what is small (what is marked, the closes, the publication's mark)."""
import json, pathlib, subprocess, sys, tempfile, shutil

HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "board"
GEN, PLAN, DATA, VIEW = (BOARD / n for n in ("build_view.py", "upload_plan.py", "data.py", "view.html"))
failures = []


def ok(c, q):
    print(("  bien  " if c else "  FALLA ") + q)
    if not c:
        failures.append(q)


def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def read(p):
    return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))


tmp = pathlib.Path(tempfile.mkdtemp())
try:
    root = tmp / "raiz"; shutil.copytree(HERE / "root", root)
    t1 = tmp / "t1"
    print("The first publication, without files yet")
    # in two times, like the update: the inventory gives the root's fingerprint
    rc, out, err = run(GEN, root, "--inventario")
    inv = json.loads(out)
    copy = tmp / "copia"
    for r in inv["leer"]:
        (copy / r).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(root / r, copy / r)
    (tmp / "inv.json").write_text(json.dumps(inv["inventario"], ensure_ascii=False), encoding="utf-8")
    rc, _, err = run(GEN, copy, t1 / "salida", "--desde-inventario", tmp / "inv.json", "--version", "prueba")
    ok(rc == 0, f"it is generated ({err[-200:]})")
    # a 1.24.0 board: what is marked, the whole suggestions in the base (one accepted, one pending), a close
    jl = lambda f, docs: (f.parent.mkdir(parents=True, exist_ok=True), f.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in docs) + "\n", encoding="utf-8"))
    old_doc = lambda id_, status, v: {"data": {"tipo": "propuesta", "clase": "decision-sin-registrar", "proyecto": "ventas--cuentas", "texto": f"T {id_}", "por_que": "p", "origen": "barrido", "creado": "2026-10-02T09:00-06:00", "estado": status}, "id": id_, "updatedAt": "x", "version": v}
    jl(t1 / "cola.jsonl", [{"count": 3, "nextCursor": ""},
                           {"data": {"tipo": "nota", "proyecto": "ventas--cuentas", "nota": "n", "creado": "2026-10-03T10:00-06:00"}, "id": "c1", "updatedAt": "x", "version": 1},
                           old_doc("prop-decision-sin-registrar-acep", "aceptada", 2), old_doc("prop-decision-sin-registrar-pend", "pendiente", 1)])
    jl(t1 / "cierres.jsonl", [{"data": {"proyecto": "ventas--cuentas", "hora": "2000-01-01T09:00Z", "cuenta": "a@b.c"}, "id": "ventas--cuentas--200001010900", "version": 1}])
    rc, out, err = run(DATA, "base", t1, "--primera-vez", "--cola", t1 / "cola.jsonl", "--cierres", t1 / "cierres.jsonl", "--publicado", t1 / "no-hay.jsonl")
    ok(rc == 0 and out == "", f"step 1a prints nothing: the task reads five lines from the scripts that follow ({out!r} {err[-200:]})")
    ok((t1 / "cola" / "c1.json").exists() and (t1 / "cola" / "prop-decision-sin-registrar-acep.json").exists(), "in 1a the queue carries everything, also the marks of old suggestions: they go out and are deleted (2.0.0)")
    rc, out, err = run(DATA, "pendientes", t1)
    ok(rc == 0 and out.strip() == "3", f"«pendientes» counts everything in the queue, of any type ({out!r})")
    rc, out, err = run(PLAN, "--guardada", t1 / "base", "--version", "prueba")
    ok(rc == 0 and out.splitlines()[0] == "-", "without files it must regenerate")
    rc, out, err = run(DATA, "base", t1, "--sin-archivos")
    ok(rc == 0 and out == "", f"step e without files ({err[-200:]})")
    accepted = read(t1 / "cola" / "prop-decision-sin-registrar-acep.json")
    ok(accepted["version"] == 2, "an old suggestion's mark stays in the queue with its version, to delete it (2.0.0)")
    rc, out, err = run(PLAN, t1 / "salida", t1 / "base", "--cierres", t1 / "cierres")
    ok(rc == 0 and "ops" not in json.loads(out) and (t1 / "salida" / "plan.json").exists(), "the plan goes to plan.json and only the summary passes through the conversation")
    rc, out, err = run(DATA, "publicar", t1)
    ok(rc != 0 and "--vista" in err, "the first time it is not published without the page: the old one cannot read the files")
    rc, out, err = run(DATA, "publicar", t1, "--vista", VIEW)
    ok(rc == 0, f"it is published ({err[-300:]})")
    res = json.loads(out) if rc == 0 else {"archivos": [], "base": []}
    names = [a["as"] for a in res["archivos"]]
    det_areas = sorted({p.stem.split("--")[0] for p in (t1 / "salida" / "detalle").glob("*.json")})
    pro_areas = sorted({p.stem.split("--")[0] for p in (t1 / "salida" / "proyectos").glob("*.json")})
    VER = __import__("re").search(r'VERSION_TABLERO = "([^"]+)"', VIEW.read_text(encoding="utf-8")).group(1)
    # the design system's fonts go with the page, in fuentes-<version>/ (fixes from F13's reading)
    FONTS = [f"fuentes-{VER}/{f.name}" for f in sorted((BOARD / "fonts").glob("*.woff2"))] + [f"fuentes-{VER}/OFL.txt"]
    ok(len(FONTS) == 7, f"the skill brings the board's six fonts and their OFL notice ({FONTS})")
    ok(names == ["index.html", f"vista-{VER}.css", f"vista-{VER}.js"] + FONTS + ["datos/estado.json", "datos/tablero.json"] + [f"datos/proyectos/{a}.json" for a in pro_areas] + [f"datos/detalle/{a}.json" for a in det_areas],
       f"the first time come out the page, the three files, their fonts, the projects (1.24.4) and the detail (1.24.2) of each area ({names})")
    ok(read(t1 / "publicar" / "datos" / "estado.json").get("detalle_areas") == det_areas, "estado.json says which areas have their detail file")
    page = (t1 / "publicar" / "index.html").read_text(encoding="utf-8")
    st = read(t1 / "publicar" / "datos" / "estado.json")
    ok(f"<title>Tablero {st.get('organizacion')}</title>" in page, "the page carries its organization's title, taken from meta/estado")
    ok(len(page.encode()) < 4000 and f'<script src="vista-{VER}.js"></script>' in page and "<style>" not in page and "const VERSION_TABLERO" not in page,
       f"the page is a short cover that loads its code separately (1.24.5: {len(page.encode())} bytes)")
    _js = (t1 / "publicar" / f"vista-{VER}.js").read_text(encoding="utf-8")
    ok(f'const VERSION_TABLERO = "{VER}"' in _js and "<script" not in _js and "</style>" not in (t1 / "publicar" / f"vista-{VER}.css").read_text(encoding="utf-8"),
       "the code and the styles come out whole and without tags")
    board = read(t1 / "publicar" / "datos" / "tablero.json")
    gen_projects = {p.stem for p in (t1 / "salida" / "proyectos").glob("*.json")}
    _pro = {k: v for a in pro_areas for k, v in read(t1 / "publicar" / "datos" / "proyectos" / f"{a}.json").items()}
    ok("proyectos" not in board and read(t1 / "publicar" / "datos" / "estado.json").get("proyectos_areas") == pro_areas, "tablero.json no longer carries the projects, and estado.json says which areas have their file (1.24.4)")
    ok(set(_pro) == gen_projects and set(board["areas"]) == {p.stem for p in (t1 / "salida" / "areas").glob("*.json")}, "tablero.json brings all the areas and all the generated projects")
    ok(st.get("huella_raiz") and st.get("publicado_id") and (st.get("pagina_actualizada") or {}).get("version") == "prueba", "estado.json brings the fingerprint, the publication's mark and the page's version")
    ok(not (t1 / "publicar" / "datos" / "propuestas.json").exists() and "datos/propuestas.json" in res.get("quitar", []), "there is no suggestions file any more, and the publication removes the old one (2.0.0)")
    batches = res["base"]
    ok(batches and batches[0] == [{"op": "set", "path": f"publicado/{st['publicado_id']}", "data": {"sincronizado": st["sincronizado"]}}], f"the publication's mark goes alone and first ({batches[:1]})")
    ops = [o for l in batches for o in l]
    ok(not any(o["path"].startswith("cambios/") for o in ops), "the publication does not touch the queue: what goes out is deleted by step 3 of queue.md")
    ok({"op": "delete", "path": "cierres/ventas--cuentas--200001010900", "ifVersion": 1} in ops, "the closes already picked up are deleted with their version")
    ok(all(len(l) <= 50 for l in batches), "the base's writes go in batches of 50 at most")

    print("The next update, from the published files")
    pub = t1 / "publicar" / "datos"
    DET = [f"detalle:{p.stem}={p}" for p in sorted((pub / "detalle").glob("*.json"))]
    PRO = [f"proyectos:{p.stem}={p}" for p in sorted((pub / "proyectos").glob("*.json"))]
    t2 = tmp / "t2"
    jl(t2 / "cola.jsonl", [{"data": {"tipo": "propuesta", "estado": "aplicada", "proyecto": "ventas--cuentas", "clase": "decision-sin-registrar"}, "id": "prop-decision-sin-registrar-acep", "version": 3}])
    jl(t2 / "publicado.jsonl", [{"data": {"sincronizado": st["sincronizado"]}, "id": st["publicado_id"], "version": 1}, {"data": {"sincronizado": "x"}, "id": "p20000101", "version": 4}])
    rc, out, err = run(DATA, "base", t2, f"estado={pub / 'estado.json'}", "--cola", t2 / "cola.jsonl", "--cierres", t2 / "no-hay.jsonl", "--publicado", t2 / "publicado.jsonl")
    ok(rc == 0 and out == "", f"step 1a from the files ({err[-200:]})")
    rc, out, err = run(PLAN, "--guardada", t2 / "base", "--version", "prueba")
    ok(rc == 0 and out.splitlines()[0] == st["huella_raiz"], "with what was published, the saved fingerprint says the board is still valid")
    # up to date: only meta/estado changes, and nothing is published
    shutil.copytree(t1 / "salida", t2 / "salida-dia")
    rc, out, err = run(PLAN, "--cierre", t2 / "base", t2 / "salida", "--sincronizado", "2026-10-31T09:00-06:00", "--cierres", t2 / "cierres")
    ok(rc == 0, f"plan up to date ({err[-200:]})")
    rc, out, err = run(DATA, "publicar", t2)
    res = json.loads(out) if rc == 0 else {"archivos": None, "base": []}
    ok(rc == 0 and res["archivos"] == [], f"an up-to-date run publishes nothing ({res.get('archivos')} {err[-200:]})")
    ops = [o for l in res["base"] for o in l]
    mark = next((o for o in ops if o["op"] == "set"), {})
    ok(mark.get("data", {}).get("solo_estado") is True and mark["data"].get("sincronizado") == "2026-10-31T09:00-06:00" and mark["data"].get("publicado_id") == st["publicado_id"],
       "its mark carries the time, says only the state changed and which publication it counts on")
    ok({"op": "delete", "path": "publicado/p20000101", "ifVersion": 4} in ops and {"op": "delete", "path": f"publicado/{st['publicado_id']}", "ifVersion": 1} in ops,
       "the earlier marks are deleted with the version read, not with an invented one")
    ok(ops and ops[-1]["path"].startswith("publicado/") and res["base"][0][0]["op"] == "set", "the new mark goes first and the old ones at the end, in their own batch")
    # a regeneration that changes no document but does change the root's fingerprint publishes estado.json: otherwise the next one would regenerate again
    t4 = tmp / "t4"; shutil.copytree(t2, t4)
    rc, out, err = run(DATA, "base", t4, f"tablero={pub / 'tablero.json'}", *PRO, *DET)
    pl = {"ops": [{"op": "update", "collection": "meta", "doc_id": "estado", "file_path": str(t4 / "e.json")}]}
    (t4 / "e.json").write_text(json.dumps({"huella_raiz": "otra-huella", "sincronizado": "2026-10-31T10:00-06:00"}), encoding="utf-8")
    shutil.rmtree(t4 / "salida", ignore_errors=True); (t4 / "salida").mkdir(); (t4 / "salida" / "plan.json").write_text(json.dumps(pl), encoding="utf-8")
    rc, out, err = run(DATA, "publicar", t4)
    res = json.loads(out) if rc == 0 else {"archivos": []}
    ok(rc == 0 and [a["as"] for a in res["archivos"]] == ["datos/estado.json"] and read(t4 / "publicar" / "datos" / "estado.json")["huella_raiz"] == "otra-huella",
       f"a regeneration with the new fingerprint and the same documents publishes estado.json ({res.get('archivos')} {err[-200:]})")
    # a regeneration: step e brings the three files; the accepted one a close applied is withdrawn
    for x in ("salida",): shutil.rmtree(t2 / x, ignore_errors=True)
    rc, out, err = run(DATA, "base", t2, f"tablero={pub / 'tablero.json'}", *PRO, *DET)
    ok(rc == 0, f"step e with the files ({err[-200:]})")
    shutil.copytree(t2 / "salida-dia", t2 / "salida"); (t2 / "salida" / "plan.json").unlink(missing_ok=True)
    rc, out, err = run(PLAN, t2 / "salida", t2 / "base")
    focus = t2 / "enfoque.json"; focus.write_text(json.dumps({"generado": "2026-10-02", "grupos": [{"titulo": "G"}]}), encoding="utf-8")
    (t2 / "salida" / "meta" / "estado-enfoque.json").write_text(json.dumps({"huella_candidatos": "hc-nueva"}), encoding="utf-8")
    rc, out, err = run(DATA, "publicar", t2, "--enfoque", focus)
    res = json.loads(out) if rc == 0 else {"archivos": [], "base": []}
    ok(rc == 0, f"the regeneration is published ({err[-300:]})")
    names = [a["as"] for a in res["archivos"]]
    ok(not any(n.startswith("datos/detalle/") for n in names) and "index.html" not in names and "datos/estado.json" in names, f"what did not change is not published again ({names})")
    board2 = read(t2 / "publicar" / "datos" / "tablero.json"); st2 = read(t2 / "publicar" / "datos" / "estado.json")
    ok(board2["enfoque"]["grupos"][0]["titulo"] == "G" and st2.get("huella_candidatos") == "hc-nueva", "«Por dónde empezar» goes into tablero.json and its fingerprint into estado.json")
    ok("proyectos" not in board2 and not any(n.startswith("datos/proyectos") for n in names), "only «Por dónde empezar» changed: no projects file is published again")

    print("The split page (1.24.5)")
    _ep = t2 / "base" / "meta" / "estado.json"; _eo = _ep.read_text(encoding="utf-8")
    _e = json.loads(_eo); _d = _e.get("data", _e) if isinstance(_e.get("data"), dict) else _e
    _d["pagina_actualizada"] = {"version": VER}; _ep.write_text(json.dumps(_e), encoding="utf-8")
    rc, out, err = run(DATA, "publicar", t2, "--enfoque", focus, "--portada", VIEW)
    n3 = [a["as"] for a in json.loads(out)["archivos"]] if rc == 0 else []
    ok(rc == 0 and n3[0] == "index.html" and not any(n.startswith("vista-") for n in n3) and "datos/estado.json" in n3,
       f"with the old tools, --portada adds only the cover, which already loads the published code ({n3})")
    _ep = t2 / "base" / "meta" / "estado.json"; _eo = _ep.read_text(encoding="utf-8")
    _e = json.loads(_eo); _d = _e.get("data", _e) if isinstance(_e.get("data"), dict) else _e
    rc, out, err = run(DATA, "partida", t2)
    for v_, r_ in (("1.24.4", "no"), ("1.24.5", "si"), ("1.24.10", "si"), ("1.25.0", "si")):
        _d["pagina_actualizada"] = {"version": v_}; _ep.write_text(json.dumps(_e), encoding="utf-8")
        rc, out, err = run(DATA, "partida", t2)
        ok(rc == 0 and out.strip() == r_, f"«partida» compares as numbers: a {v_} page is «{r_}» ({out.strip()} {err[-150:]})")
    _d["pagina_actualizada"] = {"version": "1.0.0"}; _ep.write_text(json.dumps(_e), encoding="utf-8")
    rc, out, err = run(DATA, "publicar", t2, "--enfoque", focus, "--portada", VIEW)
    ok(rc != 0 and "--vista" in err, "--portada does not go out if the published page is of another version: it would load code that is not there")
    rc, out, err = run(DATA, "publicar", t2, "--enfoque", focus, "--vista", VIEW)
    r4 = json.loads(out) if rc == 0 else {}
    prev = "1.0.0"
    _ep.write_text(_eo, encoding="utf-8")
    ok(rc == 0 and f"vista-{VER}.js" in [a["as"] for a in r4.get("archivos", [])]
       and {f"vista-{prev}.css", f"vista-{prev}.js"} | {x.replace(f"fuentes-{VER}/", f"fuentes-{prev}/") for x in FONTS} <= set(r4.get("quitar") or [])
       and set(FONTS) <= {a["as"] for a in r4.get("archivos", [])},
       f"with --vista this version's code goes out with its fonts and the previous one's is removed, fonts included ({prev} → {VER}: {r4.get('quitar')})")
    rc, out, err = run(DATA, "publicar", t2, "--vista", VIEW, "--portada", VIEW)
    ok(rc != 0 and "only one" in err, "--vista and --portada do not go together")
    _old = t2 / "estado-vieja.json"
    _old.write_text(json.dumps({"organizacion": "Ana & Co", "version_tablero": "1.24.3", "pagina_actualizada": {"version": "1.24.3"}, "publicado_id": "x"}), encoding="utf-8")
    rc, out, err = run(DATA, "partir", _old, VIEW, t2 / "partir")
    r5 = json.loads(out) if rc == 0 else {}
    e5 = read(t2 / "partir" / "datos" / "estado.json") if rc == 0 else {}
    ok(rc == 0 and r5.get("partida") is False and [a["as"] for a in r5["archivos"]] == ["index.html", f"vista-{VER}.css", f"vista-{VER}.js"] + FONTS + ["datos/estado.json"]
       and e5.get("pagina_actualizada", {}).get("version") == VER and e5.get("pagina_actualizada", {}).get("desde") == "1.24.3"
       and e5.get("publicado_id") == "x" and r5.get("titulo") == "Tablero Ana & Co",
       f"«partir» splits a one-piece page and notes its version in estado.json without touching the rest ({err[-200:]})")
    _old.write_text(json.dumps({"organizacion": "X", "version_tablero": "1.24.10", "pagina_actualizada": {"version": "1.24.10"}}), encoding="utf-8")
    rc, out, err = run(DATA, "partir", _old, VIEW, t2 / "partir")
    ok(rc == 0 and json.loads(out) == {"partida": True}, "and with the page already split it does nothing")
    _old.write_text(json.dumps({"organizacion": "X", "version_tablero": "1.24.3"}), encoding="utf-8")
    for dest in ("", ".", "relativo", "/", str(pathlib.Path.cwd())):
        rc, out, err = run(DATA, "partir", _old, VIEW, dest)
        ok(rc != 0 and "absolute" in err, f"«partir» does not accept «{dest}» as output: it empties it before writing")
    _old.write_text("{}", encoding="utf-8")
    rc, out, err = run(DATA, "partir", _old, VIEW, t2 / "partir")
    ok(rc != 0 and "organizacion" in err, "«partir» does not publish an estado.json without organization or version")
    rc, out, err = run(DATA, "pagina", VIEW, t2 / "pagina", "--titulo", "Tablero <Ana & Co>")
    ok(rc == 0 and [a["as"] for a in json.loads(out)["archivos"]] == ["index.html", f"vista-{VER}.css", f"vista-{VER}.js"] + FONTS
       and "<title>Tablero &lt;Ana &amp; Co&gt;</title>" in (t2 / "pagina" / "index.html").read_text(encoding="utf-8"),
       "«pagina», when setting up, leaves the three files and the fonts, with the title escaped")

    print("The detail, one file per area (1.24.2)")
    rc, out, err = run(DATA, "rutas", t4)
    ok(rc == 0 and json.loads(out) == ["datos/tablero.json"] + [f"datos/proyectos/{a}.json" for a in pro_areas] + [f"datos/detalle/{a}.json" for a in det_areas], f"«rutas» says what to bring in step e ({out.strip()[:200]})")
    def with_plan(t, ops):
        shutil.rmtree(t / "salida", ignore_errors=True); (t / "salida").mkdir()
        batch = []
        for i, (op, col, doc, data) in enumerate(ops):
            e = {"op": op, "collection": col, "doc_id": doc}
            if data is not None:
                f = t / f"op{i}.json"; f.write_text(json.dumps({"id": doc, "data": data}), encoding="utf-8"); e["file_path"] = str(f)
            batch.append(e)
        (t / "salida" / "plan.json").write_text(json.dumps({"ops": batch}), encoding="utf-8")
        rc, out, err = run(DATA, "publicar", t)
        return rc, (json.loads(out) if rc == 0 else {"archivos": [], "base": []}), err
    pid1 = next(p.stem for p in (t1 / "salida" / "detalle").glob("*.json"))
    a1 = pid1.split("--")[0]
    t5 = tmp / "t5"; shutil.copytree(t2, t5)
    run(DATA, "base", t5, f"tablero={pub / 'tablero.json'}", *PRO, *DET)
    rc, res, err = with_plan(t5, [("set", "detalle", pid1, {"estado_actual": "CAMBIADO"})])
    names = [x["as"] for x in res["archivos"]]
    ok(rc == 0 and [n for n in names if n.startswith("datos/detalle")] == [f"datos/detalle/{a1}.json"] and [q for q in res.get("quitar", []) if q != "datos/propuestas.json"] == ["datos/detalle.json"]
       and [n for n in names if n.startswith("datos/proyectos")] == [],
       f"if a project's detail changes, only its area's file is published ({names} {err[-200:]})")
    t5b = tmp / "t5b"; shutil.copytree(t2, t5b)
    run(DATA, "base", t5b, f"tablero={pub / 'tablero.json'}", *PRO, *DET)
    _pd = dict(_pro[pid1], nombre="CAMBIADO")
    rc, res, err = with_plan(t5b, [("set", "proyectos", pid1, _pd)])
    names = [x["as"] for x in res["archivos"]]
    ok(rc == 0 and [n for n in names if n.startswith("datos/proyectos")] == [f"datos/proyectos/{a1}.json"] and "datos/tablero.json" not in names
       and read(t5b / "publicar" / "datos" / "proyectos" / f"{a1}.json")[pid1]["nombre"] == "CAMBIADO",
       f"if a project changes, only its area's projects file is published, without tablero.json (1.24.4) ({names} {err[-200:]})")
    # two versions of the plugin on the same board: if tablero.json brings the projects again, those rule and the
    # per-area files are remade from them (1.24.4's review)
    t5c = tmp / "t5c"; shutil.copytree(t2, t5c)
    mixed_board = tmp / "tablero-mixto.json"; _pm = {k: dict(v, nombre="DE-TABLERO") for k, v in _pro.items()}
    mixed_board.write_text(json.dumps({**read(pub / "tablero.json"), "proyectos": _pm}), encoding="utf-8")
    run(DATA, "base", t5c, f"tablero={mixed_board}", *PRO, *DET)
    rc, res, err = with_plan(t5c, [])
    _f = read(t5c / "publicar" / "datos" / "proyectos" / f"{a1}.json") if (t5c / "publicar" / "datos" / "proyectos" / f"{a1}.json").exists() else {}
    ok(rc == 0 and _f and all(v.get("nombre") == "DE-TABLERO" for v in _f.values()), f"if tablero.json brings the projects, those rule and not the per-area files ({err[-200:]})")
    others = [a for a in det_areas if a != a1]
    if others:
        removed = [p.stem for p in (t1 / "salida" / "detalle").glob("*.json") if p.stem.split("--")[0] == others[0]]
        t6 = tmp / "t6"; shutil.copytree(t2, t6)
        run(DATA, "base", t6, f"tablero={pub / 'tablero.json'}", *PRO, *DET)
        rc, res, err = with_plan(t6, [("delete", "detalle", x, None) for x in removed])
        ok(rc == 0 and [q for q in res.get("quitar", []) if q != "datos/propuestas.json"] == [f"datos/detalle/{others[0]}.json", "datos/detalle.json"] and others[0] not in read(t6 / "publicar" / "datos" / "estado.json").get("detalle_areas", []),
           f"the file of an area left without detail is removed when publishing ({res.get('quitar')} {err[-200:]})")
    # a 1.24.1 board: a single datos/detalle.json
    single = tmp / "detalle-uno.json"
    single.write_text(json.dumps({p.stem: read(p).get("data", read(p)) for p in (t1 / "salida" / "detalle").glob("*.json")}), encoding="utf-8")
    old_state = tmp / "estado-viejo.json"; ev = read(pub / "estado.json"); ev.pop("detalle_areas", None); ev.pop("proyectos_areas", None); old_state.write_text(json.dumps(ev), encoding="utf-8")
    t7 = tmp / "t7"; t7.mkdir()
    run(DATA, "base", t7, f"estado={old_state}", "--cola", t7 / "no.jsonl", "--cierres", t7 / "no.jsonl", "--publicado", t7 / "no.jsonl")
    rc, out, err = run(DATA, "rutas", t7)
    ok(rc == 0 and json.loads(out)[-1] == "datos/detalle.json", f"in a 1.24.1 board, «rutas» asks for the single detalle.json ({out.strip()})")
    old_board = tmp / "tablero-viejo.json"; old_board.write_text(json.dumps({**read(pub / "tablero.json"), "proyectos": _pro}), encoding="utf-8")
    rc, out, err = run(DATA, "base", t7, f"tablero={old_board}", f"detalle={single}")
    ok(rc == 0, f"step e accepts the 1.24.1 detalle.json ({err[-200:]})")
    rc, res, err = with_plan(t7, [])
    names = [x["as"] for x in res["archivos"]]
    ok(rc == 0 and [n for n in names if n.startswith("datos/detalle")] == [f"datos/detalle/{a}.json" for a in det_areas] and [q for q in res.get("quitar", []) if q != "datos/propuestas.json"] == ["datos/detalle.json"]
       and [n for n in names if n.startswith("datos/proyectos")] == [f"datos/proyectos/{a}.json" for a in pro_areas] and "proyectos" not in read(t7 / "publicar" / "datos" / "tablero.json")
       and read(t7 / "publicar" / "datos" / "estado.json").get("detalle_areas") == det_areas and read(t7 / "publicar" / "datos" / "estado.json").get("proyectos_areas") == pro_areas,
       f"in the first regeneration the detail and the projects are split by area and the 1.24.1 detalle.json is removed, even if nothing changes ({names} {res.get('quitar')} {err[-200:]})")
    # step e has to bring all the detail the board has
    t8 = tmp / "t8"; shutil.copytree(t2, t8)
    rc, out, err = run(DATA, "base", t8, f"tablero={pub / 'tablero.json'}", *PRO, *DET[1:])
    ok(rc != 0 and "Step e lacks details" in err, f"if the detail of an area the board has is missing, step e stops ({err[-200:]})")
    rc, out, err = run(DATA, "base", t8, f"tablero={pub / 'tablero.json'}", *PRO, *DET[1:], DET[0].split("=")[0] + "=-")
    ok(rc == 0, f"one read_file said does not exist is passed as detalle:<area>=- ({err[-200:]})")
    rc, res, err = with_plan(t8, [])
    ok(rc == 0 and "aviso_detalle" in res, f"and if its projects are left without detail, publishing warns of it ({res.get('aviso_detalle')} {err[-200:]})")
    t9 = tmp / "t9"; t9.mkdir()
    run(DATA, "base", t9, f"estado={old_state}", "--cola", t9 / "no.jsonl", "--cierres", t9 / "no.jsonl", "--publicado", t9 / "no.jsonl")
    rc, out, err = run(DATA, "base", t9, f"tablero={pub / 'tablero.json'}")
    ok(rc != 0 and "detalle=" in err, f"a 1.24.1 board without its detalle.json in step e stops ({err[-200:]})")

    print("What cannot be done")
    t3 = tmp / "t3"
    rc, out, err = run(DATA, "base", t3, f"estado={pub / 'estado.json'}", "--cola", t3 / "no.jsonl", "--cierres", t3 / "no.jsonl", "--publicado", t3 / "no.jsonl")
    ok(rc == 0, "a query that left no file counts as empty")
    shutil.copytree(t1 / "salida", t3 / "salida")
    rc, out, err = run(DATA, "publicar", t3)
    ok(rc != 0 and "step e" in err, "a plan that regenerates without having brought the files stops, instead of publishing an empty board")
    jl(t3 / "mala.jsonl", [{"data": {"tipo": "nota"}, "id": "c1", "version": 1}]); (t3 / "mala.jsonl").write_text('{"data": {"tipo": "nota"}, "id": "c1", "version": 1}\n{"data": {"tipo": "no', encoding="utf-8")
    rc, out, err = run(DATA, "base", t3, f"estado={pub / 'estado.json'}", "--cola", t3 / "mala.jsonl")
    ok(rc == 2 and "copy them again" in err, "a badly copied line stops the step and asks to repeat the copy")
    rc, out, err = run(DATA, "base", t3, "estado=/no/existe.json")
    ok(rc != 0 and "not found" in err, "a downloaded file that is not there is said")
    jl(t3 / "grande.jsonl", [{"id": "c9", "version": 1, "tooLarge": True}])
    rc, out, err = run(DATA, "base", t3, f"estado={pub / 'estado.json'}", "--cola", t3 / "grande.jsonl")
    ok(rc == 2 and not (t3 / "cola" / "c9.json").exists(), "a document the query brings without a body does not enter as an empty change (it would be deleted)")

    print("The task's prompt, compared by the script (1.25.4)")
    template = BOARD / "task-prompt.md"
    slots = {"ORGANIZACION": "Acme \"$2025\"", "RUTA_RAIZ": "/Users/ana/Mi Drive/Acme `x`", "URL": "https://claude.ai/artifact/x", "MODO": "completo"}
    hj = tmp / "huecos.json"; hj.write_text(json.dumps(slots, ensure_ascii=False), encoding="utf-8")
    live = template.read_text(encoding="utf-8")
    for k, v in slots.items():
        live = live.replace("{{" + k + "}}", v)
    pv = tmp / "prompt.txt"
    def compare(content, h=hj):
        pv.write_text(content, encoding="utf-8")
        return run(DATA, "prompt", pv, template, h)
    rc, out, err = compare("\n" + live.replace("\n", "  \r\n") + "\n\n")
    ok(rc == 0 and out.strip() == "false", "the same prompt, with spaces and line breaks of another platform, is not marked outdated")
    rc, out, err = compare(json.dumps(live, ensure_ascii=False)[1:-1])
    ok(rc == 0 and out.strip() == "false", "the prompt copied from the JSON with the line breaks written as \\n neither")
    import unicodedata
    rc, out, err = compare(unicodedata.normalize("NFD", live))
    ok(rc == 0 and out.strip() == "false", "the accents in another Unicode form neither")
    rc, out, err = compare(live.replace("board-task", "board"))
    ok(rc == 0 and out.strip() == "true" and "differs at line" in err, "a different prompt is marked outdated and says where")
    other = tmp / "otra.json"; other.write_text(json.dumps(dict(slots, ORGANIZACION="Otra")), encoding="utf-8")
    rc, out, err = compare(live, other)
    ok(rc == 0 and out.strip() == "true", "a prompt of another organization is marked outdated")
    pv.unlink()
    rc, out, err = run(DATA, "prompt", pv, template, hj)
    ok(rc == 2 and not out.strip(), "without the saved prompt, it exits with 2 and prints nothing")
    pv.write_text(live, encoding="utf-8")
    rc, out, err = run(DATA, "prompt", pv, tmp / "no.md", hj)
    ok(rc == 2 and not out.strip(), "without the template, the same")
    bad = tmp / "malo.json"; bad.write_text('{"ORGANIZACION": "Acme"}', encoding="utf-8")
    rc, out, err = run(DATA, "prompt", pv, template, bad)
    ok(rc == 2 and "four slots" in err, "huecos.json without the four values, the same")
    rc, out, err = run(DATA, "prompt", pv, template)
    ok(rc == 2 and not out.strip(), "with the wrong arguments, the same")
    pv.write_bytes(b"\xff\xfe no es utf-8")
    rc, out, err = run(DATA, "prompt", pv, template, hj)
    ok(rc == 2 and not out.strip(), "a prompt that is not UTF-8, the same")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("\nAll good." if not failures else f"\n{len(failures)} failure(s).")
sys.exit(1 if failures else 0)
