#!/usr/bin/env python3
"""The board's data between its published files, the base and the update's working folders (1.24.1).

Since 1.24.1, what the update generates from the folder (areas, projects, detail, «Por dónde empezar» and meta/estado)
goes as files of the board itself, published together with the page:

  datos/estado.json      meta/estado
  datos/tablero.json     {"areas": {id: doc}, "resumenes": {id: doc}, "enfoque": doc | null}   (up to 1.24.3, also "proyectos")
  datos/proyectos/<área>.json  {id: doc}  each area's projects (1.24.4): only the area that changed is published
  (datos/propuestas.json, the sweep's suggestions, left in 2.0.0 with it: the next publication removes it)
  datos/detalle/<área>.json  {id: doc}   what the page fetches on entering a project, one file per area (1.24.2;
                                       in 1.24.1 it was a single datos/detalle.json, which is still read and removed on publishing)

The base keeps only the small things written daily: what is marked on the page («cambios»: since 2.0.0, «hecho» and
a new date; anything of other types left from before is reported and deleted by the update), the session closes («cierres»), the permissions («meta/permisos») and one
mark per publication («publicado»). The files are read and published from disk; only what comes from the
base goes through the conversation, and it fits in one call.

Usage, in the order of the update:
  data.py base <trabajo> (estado=<archivo> | --primera-vez) --cola <cola.jsonl> --cierres <cierres.jsonl> --publicado <publicado.jsonl>
      Step 1a. Empties and builds <trabajo>/base/meta/estado.json, <trabajo>/cola/ (everything «cambios» brings: apply_changes.py
      separates what is written from what leaves), <trabajo>/cierres/ and <trabajo>/publicado.json. The .jsonl files are the JSON lines
      the tool returned, as they are (a file that is missing or empty is a query with no documents). --primera-vez:
      the board has no files yet (read_file said datos/estado.json does not exist); nothing else counts as a first time.
      Prints nothing; exits with 2 if some line could not be read (the copy is repeated).
  data.py base <trabajo> (tablero=<archivo> [proyectos:<área>=<archivo> …] [detalle:<área>=<archivo> …] [detalle=<archivo>] | --sin-archivos)
      Step e, when regenerating. Builds <trabajo>/base/<colección>/<id>.json, which build_view.py --previos and upload_plan.py read
      (a propuestas=… from a prompt older than 2.0.0 is accepted and not read). The detail goes with one detalle:<área>=… for each
      datos/detalle/<área>.json file the board has (those «data.py rutas» lists; one read_file said does not exist, detalle:<área>=-),
      and detalle=… if it still has the datos/detalle.json of 1.24.1; the projects, likewise, with proyectos:<área>=… (a board older
      than 1.24.4 carries them inside tablero.json); if any is missing, it stops. --sin-archivos, on the first time. Prints nothing.
  data.py publicar <trabajo> [--vista <view.html> | --portada <view.html>] [--enfoque <enfoque.json>]
      Applies <trabajo>/salida/plan.json (upload_plan.py) to what was fetched and leaves in <trabajo>/publicar/ the files that
      change. Prints a JSON with «archivos» (the {"as", "path"} list that goes as it is to the publication; empty if there is
      nothing to publish), «base» (batches of writes shaped like db_write, sent afterwards, in order, one at a
      time), «quitar» if there is any (the files the publication deletes: the detail or projects of an area that no longer has
      them and the datos/detalle.json of 1.24.1) and, if there is one, «aviso». Of the detail, only the areas that changed go out. With --vista the page goes in the same publication, with the organization's title that
      meta/estado gives, split in three (1.24.5): index.html, a short cover page, and vista-<versión>.css and .js, and «quitar»
      carries those of the previous version; with them go the design system's fonts, in fuentes-<versión>/ (the woff2 files and
      the OFL notice from the skill's fonts folder, which the css asks for there), and «quitar» also carries those of the previous version; the
      first time it is required, because the earlier page cannot read the files.
      --portada: only index.html, if there is something else to publish (the older tools always ask for the page). With --enfoque
      (the «Por dónde empezar» the model wrote), it goes into tablero.json and the candidates' new fingerprint into
      estado.json. If the only thing that changes is meta/estado (a run that was already up to date), it does not publish: the base's mark carries the time
      and what the footer and the button show.
  data.py pagina <view.html> <directorio> --titulo "Tablero <organización>"
      When setting up (1.24.5): leaves in <directorio> the page split in three and prints «archivos», which go as they are to the
      publication, with the fonts and their OFL notice in fuentes-<versión>/.
  data.py partida <trabajo>
      Step 1a, with the older tools (1.24.5): «si» if the published page is already split, «no» if it is still the
      single-piece one, which those tools cannot replace (they would have to read it whole).
  data.py partir <estado.json> <view.html> <directorio>
      1.24.6: from a session with the connector, splits once the page of a board that still has it in a single piece.
      With the page already split it prints {"partida": true}; otherwise it leaves the cover page, its code and estado.json with the
      page's new version, and prints «archivos» (they go as they are to publish_files) and «titulo».
  data.py rutas <trabajo>
      Step e (1.24.2): prints on one line the JSON list of the files to fetch with read_file (tablero.json,
      the projects and the detail of each area the board has; the single detalle.json if it is from 1.24.1).
  data.py pendientes <trabajo>
      Step 1a (2.0.0): how many documents the queue (<trabajo>/cola) brings, of any type: what is neither «hecho» nor
      a date must also be reported and deleted.
  data.py prompt <prompt de la tarea> <task-prompt.md> <huecos.json>
      1.25.4: compares the board task's prompt (the `derived_state.prompt` of list_triggers, saved as it is
      with the Write tool) with task-prompt.md with its four slots replaced by those of huecos.json
      ({"ORGANIZACION": …, "RUTA_RAIZ": …, "URL": …, "MODO": …}, also written with Write: so no copied value goes
      in the command), not counting trailing spaces nor empty lines at the start or end. Prints «true» if the
      task is out of date and «false» if it matches: that is what goes in --tarea-desfasada. Exits with 2, printing nothing, if
      some file is missing, is not UTF-8 or huecos.json does not bring all four.
It reads and writes nothing in the memory folder.
"""
import sys, json, pathlib, re, html, shutil, time

FILE_COLS = ("areas", "proyectos", "resumenes")
ID_VALIDO = re.compile(r"^(?!\.\.?$)[A-Za-z0-9_\-.~:@+]{1,200}$")   # what the base accepts as a document id
READ_CAP = 3_500_000      # read_file fetches at most 4 MiB per call: the warning comes before reaching it
MARK_FIELDS = ("estado", "aceptada", "descartada", "por")
UP_TO_DATE_FIELDS = ("sincronizado", "duracion_min", "llamadas", "cola_retenida", "cola_ajena")


def _json(p):
    try:
        return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None


def _data(d):
    return d.get("data", d) if isinstance(d, dict) and isinstance(d.get("data"), dict) else (d if isinstance(d, dict) else None)


def _write(p, obj):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


def _clear(p):
    p = pathlib.Path(p)
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()


def _lines(p):
    """The documents of a query to the base: one JSON line per document, as the tool returns them
    ({"data", "id", "version", ...}); also a JSON list. Tags and the summary line (count,
    nextCursor) are skipped. A file that does not exist is an empty query. Returns (documents, lines not understood)."""
    try:
        txt = pathlib.Path(p).read_text(encoding="utf-8").strip() if p else ""
    except OSError:
        txt = ""
    if not txt:
        return [], 0
    if txt.startswith("["):
        try:
            return [_norm(x) for x in json.loads(txt) if _norm(x)], 0
        except ValueError:
            pass
    docs, bad = [], 0
    for l in txt.splitlines():
        l = l.strip()
        if not l.startswith("{"):
            continue
        try:
            d = json.loads(l)
        except ValueError:
            bad += 1; continue
        if isinstance(d, dict) and ("count" in d or "nextCursor" in d or "notice" in d) and "data" not in d:
            continue            # the query's summary line
        n = _norm(d)
        if n:
            docs.append(n)
        else:
            bad += 1
    return docs, bad


def _norm(d):
    """A base document as {"id", "version", "data"}: accepts id, doc_id or path («collection/id»)."""
    if not isinstance(d, dict):
        return None
    id_ = d.get("id") or d.get("doc_id") or (str(d.get("path") or "").rsplit("/", 1)[-1] or None)
    if not id_ or not ID_VALIDO.match(str(id_)):
        return None
    if not isinstance(d.get("data"), dict):
        return None             # no body (the query left it out for size): not taken as an empty change
    return {"id": str(id_), "version": d.get("version"), "data": _data(d["data"])}


def _options(args, names, flag_names):
    vals, flags, files = {}, set(), {}
    i = 0
    while i < len(args):
        a = args[i]
        if a in names:
            if i + 1 >= len(args):
                sys.exit(f"{a} has no value.")
            vals[a] = args[i + 1]; i += 2; continue
        if a in flag_names:
            flags.add(a); i += 1; continue
        k, _, v = a.partition("=")
        kind_ = k.split(":", 1)[0] if k.startswith(("detalle:", "proyectos:")) else None
        area = k.split(":", 1)[1] if kind_ else None
        if (k not in ("estado", "tablero", "propuestas", "detalle") and not (area and ID_VALIDO.match(area))) or not v:
            sys.exit(f"I do not understand «{a}»: the files go as estado=<path>, tablero=<path>, propuestas=<path>, detalle:<área>=<path> "
                     "and proyectos:<área>=<path> (one per area, 1.24.2 and 1.24.4) or detalle=<path> (the only one of a 1.24.1 board).")
        name = f"{kind_}/{area}.json" if area else f"{k}.json"
        if area and v == "-":
            files.setdefault(f"{kind_}_areas", {})[area] = None     # read_file said «no file at»: the area has no file
            i += 1; continue
        if not pathlib.Path(v).exists():
            sys.exit(f"{v} not found: pass the path where the tool saved datos/{name}.")
        d = _json(v)
        if not isinstance(d, dict):
            sys.exit(f"{v} is not the JSON of datos/{name}: fetch it again.")
        if area:
            files.setdefault(f"{kind_}_areas", {})[area] = d
        else:
            files[k] = d
        i += 1
    return vals, flags, files


def base(work, args):
    work = pathlib.Path(work)
    vals, flags, files = _options(args, ("--cola", "--cierres", "--publicado"), ("--primera-vez", "--sin-archivos"))
    b = work / "base"
    if "estado" in files or "--primera-vez" in flags:
        # step 1a: start from scratch, also when repeating the run after a conflict
        for x in (b, work / "cola", work / "cierres", work / "marcas.json", work / "marcas-sobran.json", work / "publicado.json", work / "publicar"):
            _clear(x)
        b.mkdir(parents=True, exist_ok=True)
        if "estado" in files:
            _write(b / "meta" / "estado.json", {"id": "estado", "data": _data(files["estado"]) or {}})
        else:
            (b / ".primera-vez").write_text("1", encoding="utf-8")
        bad = 0
        docs, m = _lines(vals.get("--cola")); bad += m
        # since 2.0.0 everything goes to the queue, also the marks on suggestions from before: apply_changes.py puts them in «fuera»
        for d in docs:
            _write(work / "cola" / f"{d['id']}.json", d)
        (work / "cola").mkdir(parents=True, exist_ok=True)
        docs, m = _lines(vals.get("--cierres")); bad += m
        for d in docs:
            _write(work / "cierres" / f"{d['id']}.json", d)
        docs, m = _lines(vals.get("--publicado")); bad += m
        _write(work / "publicado.json", [{"id": d["id"], "version": d["version"]} for d in docs])
        if bad:
            sys.stderr.write(f"{bad} line(s) of the base could not be read: copy them again as they are, changing nothing.\n")
            sys.exit(2)
        return
    if not (files or "--sin-archivos" in flags):
        sys.exit("Nothing to build: pass estado=… or --primera-vez (step 1a), or tablero=… detalle=… or --sin-archivos (step e).")
    # step e: what the regeneration published
    if not ((b / "meta" / "estado.json").exists() or (b / ".primera-vez").exists()):
        sys.exit("Step 1a is missing: run «data.py base <trabajo> estado=…» first (or --primera-vez).")
    if (b / ".primera-vez").exists() and files:
        sys.exit("It is the first time (the board had no datos/estado.json): step e goes with --sin-archivos.")
    if not (b / ".primera-vez").exists() and "--sin-archivos" in flags:
        sys.exit("The board has datos/estado.json: step e brings tablero.json and the detail.")
    if files and "tablero" not in files:
        sys.exit("Step e brings tablero=… and the detail: detalle:<área>=… for each area that has its file, or detalle=… if the board is a 1.24.1 one.")
    if files:
        # the detail fetched has to be the one the board has: without one, the publication would take it as empty and the
        # page would lose the detail of that area's projects that did not change (review of 1.24.2)
        state_ = _data(_json(b / "meta" / "estado.json")) or {}
        expected = state_.get("detalle_areas")
        brought = files.get("detalle_areas") or {}
        if isinstance(expected, list):
            missing = [a_ for a_ in expected if a_ not in brought]
            if missing:
                sys.exit("Step e lacks details: " + ", ".join(f"detalle:{a_}=<path>" for a_ in missing) + " («data.py rutas» lists them; "
                         "if read_file said one does not exist, pass it as detalle:<área>=-).")
        elif "detalle" not in files:
            sys.exit("This board still has the 1.24.1 detail: step e also brings detalle=<path of datos/detalle.json> («data.py rutas» says so).")
        # the projects, likewise since 1.24.4 (datos/proyectos/<área>.json); before, they went inside tablero.json
        expected_p = state_.get("proyectos_areas")
        if isinstance(expected_p, list):
            missing = [a_ for a_ in expected_p if a_ not in (files.get("proyectos_areas") or {})]
            if missing:
                sys.exit("Step e lacks projects: " + ", ".join(f"proyectos:{a_}=<path>" for a_ in missing) + " («data.py rutas» lists them; "
                         "if read_file said one does not exist, pass it as proyectos:<área>=-).")
    for x in FILE_COLS + ("detalle", "propuestas", "enfoque"):   # «propuestas»: what a run from before 2.0.0 left
        _clear(b / x)
    tab = dict(files.get("tablero") or {})
    # each area's projects (1.24.4) are merged with those tablero.json brings (an older board carries them inside)
    tab_single = bool(tab.get("proyectos"))
    # if tablero.json brings the projects (a version older than 1.24.4 published it, perhaps after a newer one), those
    # win: any per-area files would be older, and they are removed on publishing (review of 1.24.4)
    if files.get("proyectos_areas") and not tab_single:
        tab["proyectos"] = dict(tab.get("proyectos") or {})
        for _a, d_ in files["proyectos_areas"].items():
            tab["proyectos"].update(d_ or {})
    _write(b / ".proyectos-archivos.json", {"uno": tab_single, "areas": sorted(a_ for a_, d_ in (files.get("proyectos_areas") or {}).items() if d_ is not None),
                                            "vacias": sorted(a_ for a_, d_ in (files.get("proyectos_areas") or {}).items() if d_ is None)})
    for col in FILE_COLS:
        for id_, d in (tab.get(col) or {}).items():
            if isinstance(d, dict):
                _write(b / col / f"{id_}.json", {"id": id_, "data": d})
    if isinstance(tab.get("enfoque"), dict):
        _write(b / "enfoque" / "actual.json", {"id": "actual", "data": tab["enfoque"]})
    # the detail, per area since 1.24.2 (datos/detalle/<área>.json) or whole in a 1.24.1 board (datos/detalle.json):
    # both are {project: doc}. Which files there were is noted, to remove on publishing those no longer needed
    det = dict(files.get("detalle") or {})
    for _a, d_ in (files.get("detalle_areas") or {}).items():
        det.update(d_ or {})
    for id_, d in det.items():
        if isinstance(d, dict):
            _write(b / "detalle" / f"{id_}.json", {"id": id_, "data": d})
    _write(b / ".detalle-archivos.json", {"uno": "detalle" in files, "areas": sorted(a_ for a_, d_ in (files.get("detalle_areas") or {}).items() if d_ is not None),
                                          "vacias": sorted(a_ for a_, d_ in (files.get("detalle_areas") or {}).items() if d_ is None)})
    (b / ".con-archivos").write_text("1", encoding="utf-8")



def _load(b, col):
    d = b / col
    out = {}
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        v = _data(_json(p))
        if isinstance(v, dict):
            out[p.stem] = v
    return out


def _by_area(det):
    """{area: {project: doc}}: the detail split by each project's area (its id is <area>--<project>)."""
    out = {}
    for pid, d in (det or {}).items():
        out.setdefault(str(pid).split("--", 1)[0], {})[pid] = d
    return out


def _batches(ops, n=50):
    return [ops[i:i + n] for i in range(0, len(ops), n)]


def split_view(txt, title):
    """The page in three files (1.24.5): a short cover page, index.html, which loads the code from vista-<version>.css and
    vista-<version>.js. The older tools do not publish a page without having read the published one whole, and the
    single-piece one (about 390 KB) does not fit in a run; the cover page does. The name carries the version so the browser does not
    serve the old code with a new cover page. Returns ({name: text}, version)."""
    if not txt.startswith("<title>Tablero</title>"):
        sys.exit("view.html does not start with <title>Tablero</title>: is it the plugin's?")
    m = re.search(r'const VERSION_TABLERO = "([0-9][0-9.]*)"', txt)
    i_st, f_st = txt.find("<style>\n"), txt.find("</style>")
    i_sc, f_sc = txt.find("<script>\n"), txt.rfind("</script>")
    if not m or min(i_st, f_st, i_sc, f_sc) < 0 or not (i_st < f_st < i_sc < f_sc) or txt.count("<script>") != 1:
        sys.exit("view.html does not have the expected shape (one <style>, one <script> and VERSION_TABLERO): I do not split it.")
    ver = m.group(1)
    head = txt[:i_st].replace("<title>Tablero</title>", f"<title>{html.escape(title)}</title>", 1)
    body = txt[f_st + len("</style>"):i_sc]
    # no <!DOCTYPE>, as view.html always had: with it the page would switch to standards mode and heights and lines would change
    cover = (head + f'<link rel="stylesheet" href="vista-{ver}.css">\n' + body.strip("\n") + "\n\n"
             + f'<script src="vista-{ver}.js"></script>\n')
    # the fonts go apart, in fuentes-<version>/, like the css and the js: the css asks for them there (fixes of the F13 reading)
    css = txt[i_st + len("<style>\n"):f_st].replace('url("fonts/', f'url("fuentes-{ver}/')
    return {"index.html": cover, f"vista-{ver}.css": css,
            f"vista-{ver}.js": txt[i_sc + len("<script>\n"):f_sc]}, ver


FONTS = pathlib.Path(__file__).resolve().parent / "fonts"


def fonts(ver, dest):
    """The design system's fonts (Space Grotesk, Inter and JetBrains Mono, woff2) and their OFL notice, copied to
    <dest>/fuentes-<version>/ to publish them beside the page from the working folder, like the css and the js
    (publish_files may reject a path outside it): [{"as": "fuentes-<version>/<file>", "path": …}]. Without
    the fonts in the skill (a half-installed plugin), it stops."""
    import shutil
    ns = sorted(f.name for f in FONTS.glob("*.woff2")) if FONTS.is_dir() else []
    if not ns or not (FONTS / "OFL.txt").is_file():
        sys.exit(f"The board's fonts are not in {FONTS}: the plugin is incomplete; I do not publish a page without them.")
    d = pathlib.Path(dest) / f"fuentes-{ver}"
    d.mkdir(parents=True, exist_ok=True)
    out = []
    for n in ns + ["OFL.txt"]:
        shutil.copyfile(FONTS / n, d / n)
        out.append({"as": f"fuentes-{ver}/{n}", "path": str((d / n).resolve())})
    return out


def publish(work, args):
    work = pathlib.Path(work)
    vals, flags, opt_files = _options(args, ("--vista", "--portada", "--enfoque"), ())
    if vals.get("--vista") and vals.get("--portada"):
        sys.exit("--vista already carries the cover page: pass only one of the two.")
    if opt_files:
        sys.exit("publicar takes no files: they are built with «data.py base».")
    b, out_dir, pub = work / "base", work / "salida", work / "publicar"
    plan = _json(out_dir / "plan.json")
    if not isinstance(plan, dict):
        sys.exit("<trabajo>/salida/plan.json is missing: run upload_plan.py first.")
    first = (b / ".primera-vez").exists()
    if not first and not (b / "meta" / "estado.json").exists():
        sys.exit("What is published is missing: run «data.py base <trabajo> estado=…» first (or --primera-vez if the board has no files).")
    if first and not vals.get("--vista"):
        sys.exit("The first time the page goes with the data: add --vista <skill directory>/view.html.")
    with_files = first or (b / ".con-archivos").exists()
    before = {"estado": None if first else _data(_json(b / "meta" / "estado.json")),
              "tablero": {**{c: _load(b, c) for c in FILE_COLS}, "enfoque": _data(_json(b / "enfoque" / "actual.json"))} if with_files else None,
              "detalle": _load(b, "detalle") if with_files else None}
    now = json.loads(json.dumps(before))
    state = dict(before["estado"] or {})
    mark_ops, not_fetched = [], []
    for e in plan.get("ops") or []:
        col, doc, op = e.get("collection"), e.get("doc_id"), e.get("op")
        data = _data(_json(e["file_path"])) if e.get("file_path") else None
        if op in ("set", "update") and data is None:
            sys.exit(f"I cannot read {e.get('file_path')} ({col}/{doc}): run the generation again.")
        if col == "meta" and doc == "estado":
            state = dict(state, **data) if op == "update" else dict(data)
            continue
        if col == "cierres" and op == "delete":
            if e.get("if_version") is not None:
                mark_ops.append({"op": "delete", "path": f"cierres/{doc}", "ifVersion": e["if_version"]})
            continue
        if not with_files:
            not_fetched.append(f"{col}/{doc}"); continue
        if col in FILE_COLS:
            if op == "delete":
                now["tablero"][col].pop(doc, None)
            else:
                now["tablero"][col][doc] = data
        elif col == "detalle":
            if op == "delete":
                now["detalle"].pop(doc, None)
            else:
                now["detalle"][doc] = data
        elif col == "enfoque":
            now["tablero"]["enfoque"] = None if op == "delete" else data
        else:
            sys.exit(f"The plan brings a write I do not know how to do: {op} {col}/{doc}.")
    if not_fetched:
        sys.exit("The plan changes " + ", ".join(not_fetched[:5]) + " without the board's files having been fetched: it is a regeneration, and it needs step e.")
    focus = vals.get("--enfoque")
    if focus:
        if not with_files:
            sys.exit("«Por dónde empezar» is renewed when regenerating, with the files fetched in step e.")
        e_ = _json(focus)
        if not isinstance(e_, dict) or not isinstance(e_.get("grupos"), list):
            sys.exit(f"{focus} does not have the shape of «Por dónde empezar» («grupos» is missing).")
        now["tablero"]["enfoque"] = e_
        h = _json(out_dir / "meta" / "estado-enfoque.json")
        if isinstance(h, dict) and h.get("huella_candidatos"):
            state["huella_candidatos"] = h["huella_candidatos"]
    view = vals.get("--vista")
    # the version of the published page, so the next run does not have to read it
    if not isinstance(state.get("pagina_actualizada"), dict) and state.get("version_tablero") and (view or not first):
        state["pagina_actualizada"] = {"version": state["version_tablero"]}
    synced = state.get("sincronizado")
    # the id carries the inventory's minute and the run's instant: two updates in the same minute do not share a mark
    mark = "p" + re.sub(r"[^0-9]", "", str(synced))[:12] + "-" + format(int(time.time() * 1000) % 10**8, "08d") if synced else None
    previous = [x for x in (_json(work / "publicado.json") or []) if isinstance(x, dict) and x.get("id")]
    changed = {k for k in ("tablero", "detalle") if now[k] is not None and (first or now[k] != before[k])}
    # which detail files the board has (1.24.2), so that step e of the next run knows which to fetch
    # («data.py rutas»); a board still on the detalle.json of 1.24.1 does not carry it until its detail changes
    # a board still on the single detalle.json of 1.24.1 moves to one file per area on its first regeneration,
    # whether its detail changes or not: otherwise that file could grow unnoticed until it cannot be fetched (review of 1.24.2)
    prev_det = _json(b / ".detalle-archivos.json") or {}
    if with_files and now["detalle"] is not None and prev_det.get("uno"):
        changed.add("detalle")
    by_a = _by_area(now["detalle"]) if now["detalle"] is not None else {}
    if with_files and now["detalle"] is not None:
        state["detalle_areas"] = sorted(by_a)
    # the projects, one file per area (1.24.4): tablero.json keeps areas, summaries and «Por dónde empezar»
    prev_pro = _json(b / ".proyectos-archivos.json") or {}
    pro_a = _by_area(now["tablero"]["proyectos"]) if now["tablero"] is not None else {}
    pro_a0 = _by_area((before["tablero"] or {}).get("proyectos") or {})
    _without_projects = lambda t: {k: v for k, v in (t or {}).items() if k != "proyectos"}
    if "tablero" in changed:
        changed.discard("tablero")
        if first or prev_pro.get("uno") or _without_projects(now["tablero"]) != _without_projects(before["tablero"]):
            changed.add("tablero")
        if first or prev_pro.get("uno") or pro_a != pro_a0:
            changed.add("proyectos")
    elif with_files and now["tablero"] is not None and prev_pro.get("uno"):
        changed.update({"tablero", "proyectos"})       # a board from before 1.24.4 is split on its first regeneration
    if with_files and now["tablero"] is not None:
        state["proyectos_areas"] = sorted(pro_a)
    # 2.0.0 (F14B): the HTML pages of the folder (drawings and prototypes) go one file each, datos/paginas/<fingerprint>.json,
    # which the page brings only when one is opened. They are never fetched back: meta/estado keeps their names
    # («paginas»), only those not published yet go out, and those no project names any more are removed
    had_pages = set((before["estado"] or {}).get("paginas") or [])
    new_pages, gone_pages = [], []
    if with_files and now["detalle"] is not None:
        named = set()
        for d_ in now["detalle"].values():
            dv_ = (d_ or {}).get("desarrollo") if isinstance(d_, dict) else None
            for x_ in ((dv_ or {}).get("dibujos") or []) + ((dv_ or {}).get("prototipos") or []):
                if isinstance(x_, dict) and isinstance(x_.get("pagina"), str) and re.fullmatch(r"[0-9a-f]{16}", x_["pagina"]):
                    named.add(x_["pagina"])
        new_pages = sorted(n_ for n_ in named if first or n_ not in had_pages)
        missing = [n_ for n_ in new_pages if not (out_dir / "paginas" / f"{n_}.json").is_file()]
        if missing:
            sys.exit(f"The detail names pages the generation did not write ({', '.join(missing[:3])}): run the generation again.")
        gone_pages = sorted(had_pages - named)
        state["paginas"] = sorted(named)
    elif had_pages:
        state["paginas"] = sorted(had_pages)
    # only the time: nothing in the files or in meta/estado changed except the run's fields (a regeneration that leaves
    # the root's new fingerprint does publish estado.json, or the next one would regenerate again)
    rest = lambda e: {k: v for k, v in (e or {}).items() if k not in UP_TO_DATE_FIELDS + ("publicado_id",)}
    state_only = not view and not changed and not first and rest(state) == rest(before["estado"])
    if not state_only:
        state["publicado_id"] = mark
    now["estado"] = state
    _clear(pub)
    pub.mkdir(parents=True, exist_ok=True)
    files = []

    def emit(name, obj):
        _write(pub / "datos" / name, obj)
        files.append({"as": f"datos/{name}", "path": str((pub / "datos" / name).resolve())})

    remove = [f"datos/paginas/{n_}.json" for n_ in gone_pages]
    for n_ in new_pages:
        _write(pub / "datos" / "paginas" / f"{n_}.json", _json(out_dir / "paginas" / f"{n_}.json"))
        files.append({"as": f"datos/paginas/{n_}.json", "path": str((pub / "datos" / "paginas" / f"{n_}.json").resolve())})
    if not state_only:
        emit("estado.json", state)
        if "tablero" in changed:
            emit("tablero.json", _without_projects(now["tablero"]))
        # the suggestions left with the sweep in 2.0.0: their file is removed (removing what does not exist gives no error)
        if with_files:
            remove.append("datos/propuestas.json")
        if "proyectos" in changed:
            had_p = set(prev_pro.get("areas") or [])
            for a_, d_ in sorted(pro_a.items()):
                if first or prev_pro.get("uno") or a_ not in had_p or d_ != pro_a0.get(a_):
                    emit(f"proyectos/{a_}.json", d_)
            remove += [f"datos/proyectos/{a_}.json" for a_ in sorted(had_p - set(pro_a))]
        if "detalle" in changed:
            # one file per area (1.24.2): only the areas whose detail changed go out, and those that no longer have one are
            # removed, along with the single detalle.json of 1.24.1
            by_a0 = _by_area(before["detalle"] or {})
            had = set(prev_det.get("areas") or [])
            for a_, d_ in sorted(by_a.items()):
                if first or a_ not in had or d_ != by_a0.get(a_):
                    emit(f"detalle/{a_}.json", d_)
            # the detalle.json of 1.24.1 always goes: if an earlier publication did not remove it, this one does (removing what
            # does not exist gives no error)
            remove += [f"datos/detalle/{a_}.json" for a_ in sorted(had - set(by_a))] + ["datos/detalle.json"]
    cover = vals.get("--portada")
    if view or (cover and files):
        # --portada: only index.html, for the older tools, which ask for the page on every publication (the page's version
        # does not change, so the code it loads is already published); with nothing else to publish, it does not go out
        org = str(state.get("organizacion") or "").strip()
        parts, ver = split_view(pathlib.Path(view or cover).read_text(encoding="utf-8"), ("Tablero " + org).strip())
        names = list(parts) if view else ["index.html"]
        if view:
            files[0:0] = fonts(ver, pub)
        for n in reversed(names):
            (pub / n).write_text(parts[n], encoding="utf-8")
            files.insert(0, {"as": n, "path": str((pub / n).resolve())})
        prev_ver = page_version(before["estado"])
        if cover and prev_ver and prev_ver != ver:
            sys.exit(f"The published page is {prev_ver} and this cover page loads the code of {ver}, which is not published: it goes with --vista.")
        if view and prev_ver and prev_ver != ver:
            # the previous version's fonts, by the names of the current ones (removing what does not exist gives no error)
            remove += [f"vista-{prev_ver}.css", f"vista-{prev_ver}.js"] + [x["as"].replace(f"fuentes-{ver}/", f"fuentes-{prev_ver}/", 1)
                                                                         for x in fonts(ver, pub)]
    # the base, in batches that do not drag each other: first this publication's mark (a new document, which cannot
    # clash with anything), then what this run deletes with the versions it read, and last the old marks
    base_ops = []
    if mark and not any(x["id"] == mark for x in previous):
        mark_data = {"sincronizado": synced}
        if state_only:
            # with the publication this run took as good: if the page shows another, it has to reload
            mark_data.update({k: state[k] for k in UP_TO_DATE_FIELDS if k in state}, solo_estado=True, publicado_id=state.get("publicado_id"))
        base_ops.append([{"op": "set", "path": f"publicado/{mark}", "data": mark_data}])
    base_ops += _batches(mark_ops)
    base_ops += _batches([{"op": "delete", "path": f"publicado/{x['id']}", "ifVersion": x["version"]}
                          for x in previous if x["id"] != mark and x.get("version") is not None])
    result = {"archivos": files, "base": base_ops}
    if remove:
        result["quitar"] = remove
    if files:
        # the artifact's name: the publication passes it as «title» if get_artifact's is different (« completo», from before 1.18)
        result["titulo"] = ("Tablero " + str(state.get("organizacion") or "").strip()).strip()
    # step e fetches tablero and each area's detail in calls of at most 4 MiB: each file is checked
    _size = lambda o: len(json.dumps(o, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    sizes = {f"datos/{k}.json": _size(_without_projects(now[k]) if k == "tablero" else now[k]) for k in ("tablero",) if now[k] is not None}
    sizes.update({f"datos/proyectos/{a_}.json": _size(d_) for a_, d_ in pro_a.items()})
    sizes.update({f"datos/detalle/{a_}.json": _size(d_) for a_, d_ in by_a.items()})
    too_big = [f"{k} ({v // 1024} KB)" for k, v in sizes.items() if v > READ_CAP]
    if not too_big and sum(sizes.values()) > READ_CAP:
        # each one fits, but step e fetches them together: it will be split into two or more calls (review of 1.24.2)
        result["aviso_llamadas"] = f"What step e brings adds up to {sum(sizes.values()) // 1024} KB: the next regeneration fetches it in two or more read_file calls. No need to say so."
    no_detail = sorted(pid for pid in ((now["tablero"] or {}).get("proyectos") or {}) if str(pid).split("--", 1)[0] in set(prev_det.get("vacias") or [])
                       and pid not in (now["detalle"] or {})) if with_files and now["tablero"] else []
    no_projects = sorted(a_ for a_ in (prev_pro.get("vacias") or []) if a_ not in pro_a) if with_files else []
    if no_projects:
        result["aviso_proyectos"] = ("Left without projects: " + ", ".join(no_projects) + ": their area was passed as proyectos:<área>=- and none "
                                     "was regenerated. If read_file did not say the file does not exist, do not publish: repeat from step e with it.")
    if no_detail:
        result["aviso_detalle"] = ("Left without detail: " + ", ".join(no_detail[:5]) + (" and more" if len(no_detail) > 5 else "") + ": their area was passed as "
                                   "detalle:<área>=- and they were not regenerated. If read_file did not say the file does not exist, do not publish: repeat from step e with it.")
    if too_big:
        result["aviso"] = ("Over 3.5 MB, and the next update may not be able to fetch it (read_file takes 4 MiB per "
                           "call): " + ", ".join(too_big) + ". Say so in the summary: that file is too big to fetch, and it has to be split in the plugin's next version (tell whoever maintains it).")
    print(json.dumps(result, ensure_ascii=False, indent=1))


def pending(work):
    """Step 1a (2.0.0): how many documents the queue brings, of any type."""
    d = pathlib.Path(work) / "cola"
    print(len(list(d.glob("*.json"))) if d.is_dir() else 0)


def paths(work):
    """Step e: the files to fetch, as a JSON list of paths for read_file (paths), from step 1a's
    meta/estado: tablero.json, the projects of each area «proyectos_areas» lists (1.24.4) and the detail of each
    area «detalle_areas» lists; without that key (a 1.24.1 board), the single detalle.json."""
    st = _data(_json(pathlib.Path(work) / "base" / "meta" / "estado.json"))
    if not isinstance(st, dict):
        sys.exit("Step 1a is missing (or it is the first time, which brings nothing: --sin-archivos).")
    det, pro = st.get("detalle_areas"), st.get("proyectos_areas")
    r = (["datos/tablero.json"]
         + ([f"datos/proyectos/{a}.json" for a in pro if ID_VALIDO.match(str(a))] if isinstance(pro, list) else [])
         + ([f"datos/detalle/{a}.json" for a in det if ID_VALIDO.match(str(a))] if isinstance(det, list) else ["datos/detalle.json"]))
    print(json.dumps(r, ensure_ascii=False))


def page_version(state):
    e = state or {}
    pa = e.get("pagina_actualizada") if isinstance(e.get("pagina_actualizada"), dict) else {}
    return str(pa.get("version") or e.get("version_tablero") or "")


def _num(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)) if v else ()


def is_split(work):
    """«si» if the published page is already split (1.24.5 or later), «no» if it is the single-piece one; compared as numbers, not as
    text («1.24.10» is later than «1.24.5»). The run with the older tools checks it in step 1a."""
    e = _data(_json(pathlib.Path(work) / "base" / "meta" / "estado.json"))
    v = page_version(e if isinstance(e, dict) else None)
    print("si" if _num(v) >= (1, 24, 5) else "no")


def _org_today(e):
    """Today's date in the organization's time zone, with the UTC offset of the last sync (which writes it in that
    zone); without it, UTC. Never the container's clock as it is, which in the afternoon already says tomorrow."""
    import datetime
    m = re.search(r"([+-])(\d{2}):?(\d{2})$", str(e.get("sincronizado") or ""))
    off = datetime.timedelta(hours=int(m.group(2)), minutes=int(m.group(3))) * (1 if m and m.group(1) == "+" else -1) if m else datetime.timedelta(0)
    return (datetime.datetime.now(datetime.timezone.utc) + off).date().isoformat()


def split_page(state_json, view, dest):
    """Splits once the page of a board that still has it in a single piece (1.24.6), from a session with the
    claude-artifacts connector, which publishes without reading the page. Reads datos/estado.json as read_file fetched it. If the page is already
    split it prints {"partida": true} and nothing else; otherwise it leaves in <dest> the cover page, its code and estado.json with the
    page's new version (so the runs without the connector go on by themselves) and prints «archivos» and «titulo»."""
    e = _data(_json(pathlib.Path(state_json)))
    if not isinstance(e, dict):
        sys.exit(f"I cannot read {state_json} as the board's datos/estado.json.")
    if not e.get("organizacion") or not e.get("version_tablero"):
        sys.exit(f"{state_json} brings neither organizacion nor version_tablero: it does not look like a board's estado.json; I do not split it.")
    d = pathlib.Path(dest)
    if not str(dest).strip() or not d.is_absolute() or d.resolve() in [pathlib.Path.cwd().resolve(), *pathlib.Path.cwd().resolve().parents] \
            or d.resolve() == pathlib.Path.home().resolve() or len(d.resolve().parts) < 3:
        sys.exit(f"The output directory has to be a new one, with an absolute path, like <scratchpad>/partir (not «{dest}»): it is emptied before writing.")
    if _num(page_version(e)) >= (1, 24, 5):
        print(json.dumps({"partida": True}))
        return
    title = ("Tablero " + str(e.get("organizacion") or "").strip()).strip()
    parts, ver = split_view(pathlib.Path(view).read_text(encoding="utf-8"), title)
    e = dict(e, pagina_actualizada={**(e.get("pagina_actualizada") if isinstance(e.get("pagina_actualizada"), dict) else {}),
                                    "version": ver, "desde": page_version(e) or None, "fecha": _org_today(e)})
    _clear(d)
    d.mkdir(parents=True, exist_ok=True)
    files = []
    for n, t in parts.items():
        (d / n).write_text(t, encoding="utf-8")
        files.append({"as": n, "path": str((d / n).resolve())})
    files += fonts(ver, d)
    _write(d / "datos" / "estado.json", e)
    files.append({"as": "datos/estado.json", "path": str((d / "datos" / "estado.json").resolve())})
    print(json.dumps({"partida": False, "archivos": files, "titulo": title}, ensure_ascii=False))


def page(view, dest, title):
    d = pathlib.Path(dest)
    d.mkdir(parents=True, exist_ok=True)
    parts, ver = split_view(pathlib.Path(view).read_text(encoding="utf-8"), title.strip() or "Tablero")
    files = []
    for n, t in parts.items():
        (d / n).write_text(t, encoding="utf-8")
        files.append({"as": n, "path": str((d / n).resolve())})
    files += fonts(ver, d)
    print(json.dumps({"archivos": files}, ensure_ascii=False))



def _trimmed(txt):
    import unicodedata
    if "\n" not in txt.strip() and "\\n" in txt:   # copied from the JSON with the line breaks written as \n: decoded
        try:
            txt = json.loads('"' + txt.strip().strip('"') + '"')
        except ValueError:
            pass
    txt = unicodedata.normalize("NFC", txt.replace("\r\n", "\n"))
    return "\n".join(l.rstrip() for l in txt.strip("\n").split("\n"))


SLOTS = ("ORGANIZACION", "RUTA_RAIZ", "URL", "MODO")


def prompt(live, template, slots_file):
    try:
        v = pathlib.Path(live).read_text(encoding="utf-8")
        p = pathlib.Path(template).read_text(encoding="utf-8")
        h = json.loads(pathlib.Path(slots_file).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERROR: could not read {getattr(e, 'filename', None) or e}", file=sys.stderr)
        sys.exit(2)
    if not isinstance(h, dict) or not all(isinstance(h.get(k), str) and h.get(k) for k in SLOTS):
        print(f"ERROR: {slots_file} does not bring the four slots ({', '.join(SLOTS)})", file=sys.stderr)
        sys.exit(2)
    for k in SLOTS:
        p = p.replace("{{" + k + "}}", h[k])
    a, b = _trimmed(v).split("\n"), _trimmed(p).split("\n")
    if a == b:
        print("false")
        return
    n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    print(f"differs at line {n + 1}: task «{a[n] if n < len(a) else ''}» · plugin «{b[n] if n < len(b) else ''}»", file=sys.stderr)
    print("true")


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "rutas":
        paths(a[1])
    elif len(a) == 2 and a[0] == "partida":
        is_split(a[1])
    elif len(a) == 2 and a[0] == "pendientes":
        pending(a[1])
    elif len(a) >= 2 and a[0] == "base":
        base(a[1], a[2:])
    elif len(a) >= 2 and a[0] == "publicar":
        publish(a[1], a[2:])
    elif len(a) == 4 and a[0] == "partir":
        split_page(a[1], a[2], a[3])
    elif len(a) == 4 and a[0] == "prompt":
        prompt(*a[1:])
    elif a and a[0] == "prompt":
        print("ERROR: data.py prompt <the task's prompt> <task-prompt.md> <huecos.json>", file=sys.stderr)
        sys.exit(2)
    elif len(a) == 5 and a[0] == "pagina" and a[3] == "--titulo":
        page(a[1], a[2], a[4])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
