#!/usr/bin/env python3
"""upload_plan.py: what closes the run goes in the last batch with meta/estado, without anyone writing a time (1.21)."""
import json, re, pathlib, subprocess, sys, tempfile, shutil, datetime

def _plan(txt):
    """Since 1.24.1 upload_plan.py prints a summary and leaves the whole plan in <output>/plan.json."""
    r = json.loads(txt)
    return json.loads(open(r["plan"], encoding="utf-8").read()) if isinstance(r, dict) and r.get("plan") else r
HERE = pathlib.Path(__file__).resolve().parent
BOARD = HERE.parent.parent / "plugins" / "decisionbits-local" / "skills" / "board"
PLAN, PREPARE = BOARD / "upload_plan.py", BOARD.parent.parent / "prepare.py"
failures = []
def ok(c, m):
    print(("  bien  " if c else "  FALLA ") + m)
    if not c: failures.append(m)
def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t, encoding="utf-8")
def run(*a):
    r = subprocess.run([sys.executable, *map(str, a)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr

tmp = pathlib.Path(tempfile.mkdtemp())
try:
    print("prepare.py --trabajo leaves the work folder ready")
    work = tmp / "trabajo"; write(work / "base" / "viejo.json", "{}")
    rc, out, err = run(PREPARE, "$HOME/tablero", "skills/board/build_view.py", "--trabajo", work)
    start = json.loads((work / "inicio.json").read_text(encoding="utf-8")) if (work / "inicio.json").exists() else {}
    ok(rc == 0 and out.startswith("VERSION ") and not (work / "base").exists() and start.get("inicio"), f"empties the base, writes inicio.json and still prints VERSION ({err[-120:]})")
    # a start 7 minutes ago, so that the duration shows
    write(work / "inicio.json", json.dumps({"inicio": (datetime.datetime.now().astimezone() - datetime.timedelta(minutes=7)).isoformat(timespec="seconds")}))

    print("upload_plan.py --cierre: the up-to-date run")
    base = tmp / "base"; write(base / "meta" / "estado.json", json.dumps({"data": {"huella_raiz": "h1", "zona": "America/Mexico_City", "huellas": ["a"]}, "version": 4}))
    closes = tmp / "cierres" / "cierres"      # as ArtifactData leaves it with out_dir: <out_dir>/<collection>/<id>.json
    synced = "2026-09-01T18:30-06:00"
    write(closes / "c-vieja.json", json.dumps({"data": {"hora": "2026-09-01T18:00-06:00"}, "version": 1}))
    write(closes / "c-igual.json", json.dumps({"data": {"hora": "2026-09-02T00:30:00Z"}, "version": 2}))     # the same instant, in another zone
    write(closes / "c-nueva.json", json.dumps({"data": {"hora": "2026-09-01T18:45-06:00"}, "version": 3}))   # later: it stays
    write(closes / "c-futura.json", json.dumps({"data": {"hora": "2099-01-01T00:00-06:00"}, "version": 5}))  # wrongly set
    write(tmp / "ret.json", '["c9"]'); write(tmp / "aj.json", "[]")
    rc, out, err = run(PLAN, "--cierre", base, tmp / "salida", "--sincronizado", synced, "--cierres", closes.parent, "--inicio", work / "inicio.json",
                         "--llamadas", "9", "--retenidos", tmp / "ret.json", "--ajenos", tmp / "aj.json", "--pagina", '{"version": "1.21.0", "desde": "1.20.1"}', "--tarea-desfasada", "false")
    res = _plan(out) if rc == 0 else {}
    batch = res.get("ops") or []
    meta = json.loads((tmp / "salida" / "meta" / "estado.json").read_text(encoding="utf-8")) if rc == 0 else {}
    ok(rc == 0 and batch and batch[-1] == {"op": "update", "collection": "meta", "doc_id": "estado", "file_path": str((tmp / "salida" / "meta" / "estado.json").resolve())}, f"ends in meta/estado as an update without if_version ({err[-200:]})")
    ok(sorted((e["doc_id"], e["if_version"]) for e in batch[:-1] if e["op"] == "delete" and e["collection"] == "cierres") == [("c-futura", 5), ("c-igual", 2), ("c-vieja", 1)], "deletes the marks earlier than or equal to the sync (compared as instants) and those of the future, with their if_version; the later one stays")
    ok(meta.get("sincronizado") == synced and meta.get("cola_retenida") == ["c9"] and meta.get("cola_ajena") == [] and meta.get("llamadas") == 9 and meta.get("pagina_actualizada", {}).get("desde") == "1.20.1" and re.fullmatch(r"20\d\d-\d\d-\d\d", meta["pagina_actualizada"].get("fecha", "")) and meta.get("tarea_desfasada") is False, "meta/estado carries the sync the inventory printed, the queue, the calls and the page with its date set by the script")
    ok(6.5 <= (meta.get("duracion_min") or 0) <= 8, f"the duration comes from inicio.json ({meta.get('duracion_min')} min)")
    ok("huella_raiz" not in meta and "huellas" not in meta, "it does not touch the fingerprints: it is a partial update")
    rc2, out2, _ = run(PLAN, "--cierre", tmp / "base-vacia", tmp / "salida2", "--sincronizado", synced)
    ok(rc2 == 0 and _plan(out2)["ops"][-1]["op"] == "set" and json.loads((tmp / "salida2/meta/estado.json").read_text())["cola_retenida"] == [], "without base or queue files, meta/estado goes as a set with the queue empty")

    print("upload_plan.py when regenerating: the closes and what closes go in the last batch, and it says whether the focus changed")
    out_dir = tmp / "sal"
    write(out_dir / "meta" / "estado.json", json.dumps({"organizacion": "x", "sincronizado": synced, "zona": "America/Mexico_City", "huella_candidatos": "cand-nueva"}))
    write(out_dir / "meta" / "enfoque-candidatos.json", json.dumps({"huella": "cand-nueva", "grupos": []}))
    write(out_dir / "indice.json", json.dumps([{"coleccion": "meta", "doc_id": "estado", "archivo": "meta/estado.json", "bytes": 10, "huella": "h"}]))
    write(base / "meta" / "estado.json", json.dumps({"data": {"huella_raiz": "h1", "zona": "America/Mexico_City", "huella_candidatos": "cand-vieja"}, "version": 4}))
    rc, out, err = run(PLAN, out_dir, base, "--cierres", closes.parent, "--inicio", work / "inicio.json", "--llamadas", "14", "--pagina", '{"version": "1.21.0"}')
    res = json.loads(out) if rc == 0 else {}
    last = (_plan(out).get("ops") or []) if rc == 0 else []
    meta = json.loads((out_dir / "meta" / "estado.json").read_text(encoding="utf-8"))
    ok(rc == 0 and last[-1]["collection"] == "meta" and [e["doc_id"] for e in last if e["collection"] == "cierres"] == ["c-futura", "c-igual", "c-vieja"], f"the closes' deletes go right before meta/estado, at the end ({err[-200:]})")
    ok(meta.get("llamadas") == 14 and meta.get("pagina_actualizada", {}).get("version") == "1.21.0" and meta["pagina_actualizada"].get("fecha") and 6.5 <= (meta.get("duracion_min") or 0) <= 8 and meta.get("sincronizado") == synced, "the generator's meta/estado gains the calls, the duration and the page, and keeps the sync it stamped")
    ok(res.get("enfoque_cambio") is True and set(res) == {"enfoque_cambio", "enfoque_meta", "escrituras", "no_se_suben", "plan"}, "it says the focus changed when the candidates' fingerprint is not the base's")
    ok(meta.get("huella_candidatos") == "cand-vieja" and json.loads(pathlib.Path(res["enfoque_meta"]).read_text())["huella_candidatos"] == "cand-nueva", "the new fingerprint does not go up with meta/estado: it leaves it apart so step 6 writes it with the focus")
    write(base / "meta" / "estado.json", json.dumps({"data": {"huella_raiz": "h1", "zona": "America/Mexico_City", "huella_candidatos": "cand-nueva"}, "version": 4}))
    rc, out, _ = run(PLAN, out_dir, base)
    ok(json.loads(out).get("enfoque_cambio") is False and not any(e["collection"] == "cierres" for e in _plan(out)["ops"]), "with the same fingerprint the focus need not be renewed; without --cierres it deletes nothing")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("\n" + ("All good." if not failures else f"{len(failures)} failure(s)."))
sys.exit(1 if failures else 0)
