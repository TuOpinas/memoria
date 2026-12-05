#!/usr/bin/env bash
# Tests the board against the invented root of raiz/. It touches no real root and nothing of what is installed.
# 1. Generates the data and checks leaks, deadlines, deliverables and decisions (Python only).
# 2. If there is Node with Playwright, builds the pages and walks them in light, dark and mobile, with screenshots.
# Usage: tests/board/test.sh [output-folder]   (by default, a temporary folder)
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
BOARD="$HERE/../../plugins/decisionbits-local/skills/board"
OUT="${1:-$(mktemp -d)}"
VERSION="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$BOARD/../../.claude-plugin/plugin.json" 2>/dev/null | head -n 1)"
mkdir -p "$OUT/capturas"
# copy of the root with fixed file dates: everything from 2026-08-01 except a deliverable touched today,
# to test the work-without-a-session warning without depending on when the repository was cloned
rm -rf "$OUT/raiz"; cp -R "$HERE/root" "$OUT/raiz"
python3 - "$OUT/raiz" <<'PY'
import os, sys, time
old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
for d, _, fs in os.walk(sys.argv[1]):
    for f in fs: os.utime(os.path.join(d, f), (old, old))
os.utime(os.path.join(sys.argv[1], "ventas/cuentas/entregables/kit-cuentas.md"), None)
PY
# 1.25.3: a path that is not the root stops dead (code 2 and «is not the root»), in the two scripts that run on the
# computer; with a valid queue, so that apply_changes.py does not fail earlier for something else
mkdir -p "$OUT/no-raiz"; printf '[]' > "$OUT/cola-vacia.json"
set +e
python3 "$BOARD/build_view.py" "$OUT/no-raiz" --inventario --lineas >/dev/null 2>"$OUT/err1"; c1=$?
python3 "$BOARD/apply_changes.py" "$OUT/no-raiz" "$OUT/cola-vacia.json" >/dev/null 2>"$OUT/err2"; c2=$?
set -e
if [ $c1 -ne 2 ] || [ $c2 -ne 2 ] || ! grep -q "is not the root" "$OUT/err1" || ! grep -q "is not the root" "$OUT/err2"; then echo "MAL: a folder without guia.md does not stop dead ($c1, $c2)"; exit 1; fi
echo "  bien  a path that is not the root stops dead, without an empty inventory or a deleted queue"
# and the computer's path (/Users/…/Memoria/Prueba) resolves by itself under $HOME/mnt, with the bare name or with «--»
for NAME in Prueba Memoria--Prueba; do
  rm -rf "$OUT/home"; mkdir -p "$OUT/home/mnt"; cp -R "$HERE/root" "$OUT/home/mnt/$NAME"
  if ! HOME="$OUT/home" python3 "$BOARD/build_view.py" "/Users/alguien/Memoria/Prueba" --inventario --lineas >/dev/null 2>&1; then echo "MAL: the computer's path did not resolve to \$HOME/mnt/$NAME"; exit 1; fi
done
rm -rf "$OUT/home"
echo "  bien  the computer's path resolves to the folder of \$HOME/mnt, with its name or with «--»"
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/completo" --version "${VERSION:-prueba}" >/dev/null
# a task set up before 1.18 passes --modo publico: the same comes out, the single-mode board
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/viejo" --modo publico --version "${VERSION:-prueba}" >/dev/null
# a board that was public, when updated with 1.18: says so for a week on Inicio
mkdir -p "$OUT/base-publica/meta"; printf '%s' '{"id":"estado","data":{"modo":"publico","organizacion":"Prueba"},"version":3}' > "$OUT/base-publica/meta/estado.json"
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/migrado" --previos "$OUT/base-publica" --version "${VERSION:-prueba}" >/dev/null
python3 "$HERE/check.py" "$OUT/completo" "$OUT/viejo" "$OUT/migrado"
# with the account that generates the board: a restricted area or project that is its own and is missing on the
# computer does not tell it «pídeselo a ti»: it comes out «sin carpeta»
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/beto" --cuenta beto@ejemplo.test --version "${VERSION:-prueba}" >/dev/null
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/ana" --cuenta ana@ejemplo.test --version "${VERSION:-prueba}" >/dev/null
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/eva" --cuenta eva@ejemplo.test --version "${VERSION:-prueba}" >/dev/null
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/carla" --cuenta carla@ejemplo.test --version "${VERSION:-prueba}" >/dev/null
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/dani" --cuenta dani@ejemplo.test --version "${VERSION:-prueba}" >/dev/null
python3 - "$OUT" <<'PY2'
import json, sys, os
m = lambda d, c, i: json.load(open(os.path.join(sys.argv[1], d, c, i + ".json"), encoding="utf-8")).get("motivo")
cases = [(m("beto", "areas", "legal") == "sin-carpeta", "a restricted area of the account that generates the board, without a folder, comes out «sin carpeta»"),
         (m("beto", "proyectos", "ventas--ronda") == "restringido", "a restricted project of someone else's area stays restricted"),
         (m("ana", "proyectos", "ventas--ronda") == "sin-carpeta", "a restricted project of the account's area (owner), without a folder, comes out «sin carpeta»"),
         (m("ana", "areas", "legal") == "restringido", "someone else's restricted area stays restricted"),
         (m("eva", "areas", "legal") == "sin-carpeta", "a collaborator in a restricted area without a folder sees it «sin carpeta»"),
         (m("eva", "proyectos", "ventas--ronda") == "restringido", "a restricted project of someone else's area stays restricted for a collaborator in another"),
         (m("carla", "proyectos", "ventas--ronda") == "restringido", "a restricted project of the area where the account only collaborates stays restricted: what is restricted inside belongs to the owner")]
j = lambda d, c, i: json.load(open(os.path.join(sys.argv[1], d, c, i + ".json"), encoding="utf-8"))
cases += [(j("ana", "proyectos", "ventas--cuentas").get("escribe") is True and j("ana", "meta", "estado").get("tablero_de") == "Ana Prueba", "Ana's board knows it is hers and that she writes in her area (1.22.3)"),
          (j("beto", "proyectos", "ventas--cuentas").get("escribe") is False, "in a project of another area, Beto's board does not write: it accepts no proposals from there"),
          ("escribe" not in j("completo", "proyectos", "ventas--cuentas"), "without --cuenta it is not known who writes, and it is not said"),
          (j("carla", "meta", "estado").get("tablero_de") == "" and j("carla", "proyectos", "ventas--cuentas").get("escribe") is True, "someone who only collaborates and has no name in the folder: the board belongs to nobody else (the owner does not come out), and it does know where they write"),
          (j("eva", "meta", "estado").get("tablero_de") == "", "nor does the owner slip in with their note in parentheses"),
          (j("dani", "meta", "estado").get("tablero_de") == "Dani Prueba" and j("dani", "proyectos", "operacion--soporte").get("escribe") is True, "a collaborator in a project has the name their «Colabora:» line gives")]
# 1.24.8: the account that sets up the board, for «por» of what its owner marks, and the areas where it is owner or collaborates
cases += [(j("ana", "meta", "estado").get("cuenta") == "ana@ejemplo.test" and j("completo", "meta", "estado").get("cuenta") == "", "the board knows the account of whoever sets it up, and without --cuenta it stays empty (1.24.8)"),
          (j("ana", "areas", "ventas").get("escribe") is True and j("carla", "areas", "ventas").get("escribe") is True and j("beto", "areas", "ventas").get("escribe") is False and "escribe" not in j("completo", "areas", "ventas"), "the area says whether the account is its owner or collaborates in it (1.24.8)")]
for c, q in cases: print(("  bien  " if c else "  FALLA ") + q)
sys.exit(0 if all(c for c, _ in cases) else 1)
PY2
# the page's texts for what is not read, with real cells
node "$HERE/texts.js" "$BOARD/view.html"
python3 "$HERE/parity.py" "$BOARD/../.."
# a task without a schedule: the board knows it, so as not to expect it to update every morning
python3 "$BOARD/build_view.py" "$OUT/raiz" "$OUT/manual" --tarea trig_prueba --manual --version "${VERSION:-prueba}" >/dev/null
python3 - "$OUT/manual/meta/estado.json" <<'PY'
import json, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
ok = m.get("tarea") == "trig_prueba" and m.get("tarea_manual") is True
print(("  bien  " if ok else "  FALLA ") + "a task without a schedule (--manual) is marked as such")
sys.exit(0 if ok else 1)
PY
# in two times (inventory on the computer, generation on the copy) exactly the same comes out
python3 "$HERE/two_times.py" "$BOARD/build_view.py" "$BOARD/upload_plan.py" "$OUT/raiz" "$OUT/dos-tiempos"
rm -rf "$OUT/raiz-cola"; cp -R "$OUT/raiz" "$OUT/raiz-cola"
python3 "$HERE/apply.py" "$BOARD/apply_changes.py" "$OUT/raiz-cola"
python3 "$HERE/test_plan.py"
# the board's data as published files (1.24.1)
python3 "$HERE/test_data.py"
python3 "$HERE/test_whats_there.py"
python3 "$HERE/test_what_it_is.py"
# the change of year: archived records of the previous year (1.24.8)
python3 "$HERE/test_year.py"
# the session opening in one call (skill session, open.py), against the same invented root
python3 "$HERE/../session/test_open.py"
python3 "$HERE/../session/test_accounts.py"
# without a console on the computer: the root's copy in the container (mirror.py) and the scripts without file dates
python3 "$HERE/../session/test_mirror.py"
# verify.sh: area.md's owner by name, and Drive's conflicting copies
python3 "$HERE/../verify/test_verify.py"
python3 "$HERE/../session/test_prepare.py"
# Drive's permissions against what is declared (skill session, permissions.py)
python3 "$HERE/../session/test_permissions.py"
# the close writes with close.py, file by file and without overwriting anyone (1.20)
python3 "$HERE/../session/test_close.py"
# the page with each project's detail apart (1.19): how many texts are fetched and when
python3 "$HERE/test_texts.py"
# «Por persona» (1.23): sessions of the same day, «Escribió:» and «Publicó:», a collaborator in an area
python3 "$HERE/test_people.py"
# the scripts compile with an old Python, the one each person's computer may have (1.23.1)
python3 "$HERE/../test_compile.py"
# the start hook: valid JSON, version, whole block, and that release.sh stops if the block breaks
bash "$HERE/../hook/test_hook.sh"
bash "$HERE/../hook/test_control.sh"
bash "$HERE/../hook/test_outputs.sh"
python3 "$HERE/build.py" "$BOARD/view.html" "$OUT/completo" "$OUT/completo.html"
python3 "$HERE/build.py" "$BOARD/view.html" "$OUT/completo" "$OUT/completo-cierres.html" --cierres
python3 "$HERE/build.py" "$BOARD/view.html" "$OUT/migrado" "$OUT/migrado.html"
# the same root migrated to the 1.22 structure by Ana's account (mixed root: Beto's stays as it was)
rm -rf "$OUT/raiz-122"; cp -R "$OUT/raiz" "$OUT/raiz-122"
python3 "$HERE/../tools/migrate_structure.py" "$OUT/raiz-122" --cuenta ana@ejemplo.test >/dev/null
python3 "$BOARD/build_view.py" "$OUT/raiz-122" "$OUT/estructura" --version "${VERSION:-prueba}" >/dev/null
python3 "$HERE/check_122.py" "$OUT/completo" "$OUT/estructura"
python3 "$HERE/build.py" "$BOARD/view.html" "$OUT/estructura" "$OUT/estructura.html"
# F14B: a root with a development project (that of the acceptance tests of P61), its drawings and its page, for the walk
# of the development section: the design and the drawings open in the modal, and the plan's cards
python3 "$HERE/dev_root.py" "$OUT"
python3 "$HERE/build.py" "$BOARD/view.html" "$OUT/desarrollo" "$OUT/desarrollo.html"
if command -v node >/dev/null && node -e "require('playwright')" 2>/dev/null; then
  node "$HERE/walk.js" "$OUT" "$OUT/capturas"
  echo "Screenshots in $OUT/capturas"
else
  echo "No Node with Playwright: the page walk was skipped. The test pages are in $OUT (completo.html)."
fi
