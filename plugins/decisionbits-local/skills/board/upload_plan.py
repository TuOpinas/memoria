#!/usr/bin/env python3
"""What changes on the board, without bringing any document into the conversation (since 1.24.1 data.py publicar applies it).

Usage: upload_plan.py <salida-del-generador> <volcado-de-la-base> [--cierres <volcado de «cierres»>]
                    [--inicio <trabajo>/inicio.json] [--llamadas <n>] [--pagina '<json de pagina_actualizada>']
                    [--tarea-desfasada true|false]
     upload_plan.py --guardada <volcado-de-la-base> --version <versión del plugin> [--tarea <id>] [--manual]
     upload_plan.py --cierre <volcado-de-la-base> <carpeta de salida> --sincronizado <instante que imprimió el inventario>
                    [--cierres …] [--inicio …] [--llamadas …] [--pagina …] [--tarea-desfasada …]
                    [--retenidos <retenidos.json>] [--ajenos <ajenos.json>]

What closes the update goes with meta/estado, at the end, and nobody writes a time by hand:
  --cierres   the dump of the «cierres» collection (the marks each session close leaves): those whose `hora` is earlier
              than or equal to this run's `sincronizado` and those whose `hora` is later than now (wrongly set) go as
              «delete», with their if_version; the others stay, as they come from a close this run may not have seen.
  --inicio    the inicio.json that prepare.py --trabajo left: the run's `duracion_min` comes from it.
  --llamadas  how many tool calls the run took (counted by whoever runs it); stored as it is.
  --pagina    the pagina_actualizada field the versions step writes; --tarea-desfasada, its field.
With --cierre (the board was already up to date: there was no generation) it writes <salida>/meta/estado.json with only what changes
(«sincronizado», the one the inventory printed in the organization's time zone, `cola_retenida`, `cola_ajena`, the duration,
the calls, the page) and plans the «delete»s of cierres and meta/estado as «update» (without if_version: only this
run writes those fields). The root's and the projects' fingerprints are not touched.

With --guardada it plans nothing: it prints three lines. The first, the root fingerprint the last update saved
if the board is still valid as it is (same plugin version, same task, same «sin horario»), or «-» if it must
regenerate. The second, each project's fingerprints it saved (comma-separated, for the inventory's --sin-cambios)
if the base's documents are from this same plugin version, or «-» if none is valid. The third, the
workshop fingerprints of each project (pid:fingerprint, comma-separated, for the inventory's --taller-igual), or «-».

<volcado-de-la-base> is the folder where data.py base left what was published (since 1.24.1; before, ArtifactData with out_dir)
(<volcado>/areas/*.json, <volcado>/proyectos/*.json, <volcado>/meta/estado.json).
It compares fingerprints and leaves in <salida>/plan.json «ops»: the list of writes data.py publicar applies (it builds
the base's batches itself), each one {op, collection, doc_id, file_path} and, in a «delete» that carries it, «if_version».
meta/estado always goes, at the end, as «update» (or «set» if the base is empty). The base's documents that no longer come
from the root go as «delete». Since 2.0.0 it plans nothing in «cambios»: the sweep and its proposals left.
It prints only what the task reads: «enfoque_cambio» and «enfoque_meta» (step 6), «escrituras» (how many), «no_se_suben» (what
cannot be published: a doc_id with spaces or accents, a document too large; it is said in the summary, and the rest
is uploaded anyway) and «plan» (the path of plan.json).
It writes nothing to the base.
"""
import sys, json, pathlib, re, hashlib

if "--guardada" in sys.argv:
    def _arg(n):
        return sys.argv[sys.argv.index(n) + 1] if n in sys.argv and len(sys.argv) > sys.argv.index(n) + 1 else None
    p = pathlib.Path(_arg("--guardada")) / "meta" / "estado.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        d = d.get("data", d) if isinstance(d, dict) else {}
    except (OSError, ValueError):
        d = {}
    task = _arg("--tarea")
    valid = (bool(d.get("huella_raiz")) and d.get("version_tablero") == _arg("--version")
            and (d.get("tarea") or None) == task and bool(d.get("tarea_manual")) == (bool(task) and "--manual" in sys.argv))
    print(d["huella_raiz"] if valid else "-")
    # the base's documents can be reused if a generator with the same data format made them (FORMATO_DATOS of
    # build_view.py, beside this file), even from another plugin version (1.24.3); the task does not count for a project
    try:
        _fm = re.search(r'^FORMATO_DATOS = "([^"]*)"', (pathlib.Path(__file__).with_name("build_view.py")).read_text(encoding="utf-8"), re.M)
    except OSError:
        _fm = None
    same = bool(_fm) and d.get("formato_datos") == _fm.group(1)
    hs = d.get("huellas") if same else None
    print(",".join(hs) if isinstance(hs, list) and hs else "-")
    # third line: each project's workshop fingerprints, for the inventory's --taller-igual (same criterion)
    ht = d.get("huellas_taller") if same else None
    print(",".join(f"{k}:{v}" for k, v in sorted(ht.items())) if isinstance(ht, dict) and ht else "-")
    sys.exit(0)

import datetime
# what the base accepts as doc_id and the reading of a base JSON: those of data.py, beside this file (both
# run only in the container)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from data import ID_VALIDO, _json, _data as _base_data


def _opt(n, default=None):
    return sys.argv[sys.argv.index(n) + 1] if n in sys.argv and len(sys.argv) > sys.argv.index(n) + 1 else default


def _data(d):
    return _base_data(d) or {}


def _zone(name):
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name or "America/Mexico_City")
    except Exception:
        return datetime.timezone.utc


def close_extras(synced, zone):
    """The meta/estado fields that close the run, and the «delete»s of cierres. `synced` carries a time zone."""
    fields = {}
    start = _json(_opt("--inicio"))
    now = datetime.datetime.now(_zone(zone))
    if start and start.get("inicio"):
        try:
            t0 = datetime.datetime.fromisoformat(start["inicio"])
            fields["duracion_min"] = round(max(0, (now - t0).total_seconds()) / 60, 1)
        except ValueError:
            pass
    if _opt("--llamadas") and _opt("--llamadas").isdigit():
        fields["llamadas"] = int(_opt("--llamadas"))
    if _opt("--pagina"):
        try:
            page = json.loads(_opt("--pagina"))
            if isinstance(page, dict):
                page.setdefault("fecha", now.date().isoformat())     # the script sets the date, in the organization's time zone
                fields["pagina_actualizada"] = page
        except ValueError:
            pass
    if _opt("--tarea-desfasada") in ("true", "false"):
        fields["tarea_desfasada"] = _opt("--tarea-desfasada") == "true"
    deletes = []
    d = pathlib.Path(_opt("--cierres")) if _opt("--cierres") else None
    try:
        t_synced = datetime.datetime.fromisoformat(synced) if synced else None
    except ValueError:
        t_synced = None
    # the tool leaves each document in <out_dir>/<collection>/<id>.json: go down one level
    for p in sorted(d.rglob("*.json")) if d and d.is_dir() else []:
        raw = _json(p)
        dd = _data(raw)
        try:
            h = datetime.datetime.fromisoformat(str(dd.get("hora", "")).replace("Z", "+00:00"))   # Python < 3.11 does not read «…Z»
            if h.tzinfo is None:
                h = h.replace(tzinfo=now.tzinfo)
        except ValueError:
            h = None
        out = h is None or (t_synced is not None and h <= t_synced) or h > now
        if out and ID_VALIDO.match(p.stem):
            e = {"op": "delete", "collection": "cierres", "doc_id": p.stem}
            if isinstance(raw, dict) and raw.get("version") is not None:
                e["if_version"] = raw["version"]
            deletes.append(e)
    return fields, deletes


if "--cierre" in sys.argv:
    i = sys.argv.index("--cierre")
    DUMP, OUT = pathlib.Path(sys.argv[i + 1]).resolve(), pathlib.Path(sys.argv[i + 2]).resolve()
    base_state = _data(_json(DUMP / "meta" / "estado.json") or {})
    synced = _opt("--sincronizado") or datetime.datetime.now(_zone(base_state.get("zona"))).isoformat(timespec="minutes")
    fields, deletes = close_extras(synced, base_state.get("zona"))
    fields["sincronizado"] = synced
    for k, f in (("cola_retenida", _opt("--retenidos")), ("cola_ajena", _opt("--ajenos"))):
        v = _json(f) if f else None
        fields[k] = v if isinstance(v, list) else []
    (OUT / "meta").mkdir(parents=True, exist_ok=True)
    (OUT / "meta" / "estado.json").write_text(json.dumps(fields, ensure_ascii=False, indent=1), encoding="utf-8")
    ops = deletes + [{"op": "update" if base_state else "set", "collection": "meta", "doc_id": "estado", "file_path": str(OUT / "meta" / "estado.json")}]
    (OUT / "plan.json").write_text(json.dumps({"ops": ops}, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"plan": str(OUT / "plan.json")}, ensure_ascii=False))
    sys.exit(0)

OUT = pathlib.Path(sys.argv[1]).resolve()
DUMP = pathlib.Path(sys.argv[2]).resolve()
COLLECTIONS = ("areas", "proyectos", "detalle")   # those the generator regenerates whole; «cambios» and «enfoque» are not touched here
LIMIT = 3_500_000                                                    # what data.py can fetch back in one file (read_file: 4 MiB)


def fingerprint_in_base(col, doc):
    p = DUMP / col / f"{doc}.json"
    if not p.exists():
        return None, False
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, True
    d = d.get("data", d) if isinstance(d, dict) else {}
    return d.get("huella"), True


# what closes the run goes into meta/estado before planning
_meta_p = OUT / "meta" / "estado.json"
_meta_d = _json(_meta_p) or {}
_fields, _close_deletes = close_extras(_meta_d.get("sincronizado"), _meta_d.get("zona"))
if _fields:
    _meta_d.update(_fields)
    _meta_p.write_text(json.dumps(_meta_d, ensure_ascii=False, indent=1), encoding="utf-8")
# «Por dónde empezar» is renewed only if the candidates changed: today's fingerprint against the one the base saved
_cand = _json(OUT / "meta" / "enfoque-candidatos.json") or {}
_base_meta = _data(_json(DUMP / "meta" / "estado.json") or {})
focus_changed = bool(_cand.get("huella")) and _cand.get("huella") != _base_meta.get("huella_candidatos")
if focus_changed:
    # step 6 writes the new fingerprint in meta/estado together with the «set» of enfoque/actual, not this upload: if step 6
    # does not get to run, the next run sees the change again and renews «Por dónde empezar»
    _meta_d["huella_candidatos"] = _base_meta.get("huella_candidatos")
    if _meta_d["huella_candidatos"] is None:
        _meta_d.pop("huella_candidatos", None)
    _meta_p.write_text(json.dumps(_meta_d, ensure_ascii=False, indent=1), encoding="utf-8")
    (OUT / "meta" / "estado-enfoque.json").write_text(json.dumps({"huella_candidatos": _cand.get("huella")}, ensure_ascii=False), encoding="utf-8")

index = json.loads((OUT / "indice.json").read_text(encoding="utf-8"))
writes, emitted, invalid, too_big = [], set(), [], []
for it in index:
    col, doc = it["coleccion"], it["doc_id"]
    emitted.add((col, doc))
    if not ID_VALIDO.match(doc):
        invalid.append(f"{col}/{doc}"); continue      # folder with spaces or accents: the base does not accept it
    if (col, doc) == ("meta", "estado"):
        it["bytes"] = _meta_p.stat().st_size      # it changed when what closes the run was added
    if it["bytes"] > LIMIT:
        too_big.append(f"{col}/{doc}"); continue
    h, exists = fingerprint_in_base(col, doc)
    is_meta = (col, doc) == ("meta", "estado")
    if not is_meta and exists and h == it["huella"]:
        continue
    writes.append({"op": "update" if (is_meta and exists) else "set", "collection": col, "doc_id": doc,
                   "file_path": str(OUT / it["archivo"])})

deletes = []
# a «Qué hay» summary is deleted when its project no longer comes from the root (review 1.22.4, finding 11); the others stay
# even if this run does not rewrite them
_projects = {doc for col, doc in emitted if col == "proyectos"
             and not ((_data(_json(OUT / "proyectos" / f"{doc}.json")) or {}).get("restringido") or (_data(_json(OUT / "proyectos" / f"{doc}.json")) or {}).get("cerrado"))}
_sum_dir = DUMP / "resumenes"
for p in sorted(_sum_dir.glob("*.json")) if _sum_dir.exists() else []:
    if p.stem not in _projects and ("resumenes", p.stem) not in emitted and ID_VALIDO.match(p.stem):
        _r = _json(p)
        deletes.append({"op": "delete", "collection": "resumenes", "doc_id": p.stem, **({"if_version": _r["version"]} if isinstance(_r, dict) and _r.get("version") is not None else {})})
for col in COLLECTIONS:
    d = DUMP / col
    for p in sorted(d.glob("*.json")) if d.exists() else []:
        if (col, p.stem) not in emitted and ID_VALIDO.match(p.stem):
            deletes.append({"op": "delete", "collection": col, "doc_id": p.stem})

# meta/estado goes last (since 1.24.1 data.py publicar builds the base's batches: here the order no longer splits anything)
_meta = [e for e in writes if (e["collection"], e["doc_id"]) == ("meta", "estado")]
order = [e for e in writes if e not in _meta]
order += deletes + _close_deletes + _meta
# the whole plan goes to <salida>/plan.json, which data.py publicar applies (1.24.1): only what is read goes through the conversation
(OUT / "plan.json").write_text(json.dumps({"ops": order}, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"enfoque_cambio": focus_changed, "enfoque_meta": str(OUT / "meta" / "estado-enfoque.json") if focus_changed else None,
                  "escrituras": len(order), "no_se_suben": {"id_no_valido": invalid, "demasiado_grandes": too_big},
                  "plan": str(OUT / "plan.json")}, ensure_ascii=False))
