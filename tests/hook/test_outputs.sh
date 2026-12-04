#!/usr/bin/env bash
# Tests the «Claude outputs» guard (PreToolUse and PostToolUse hooks): it never exits with an error; it refuses writing
# into «Claude outputs» of a memory root (and into mnt/outputs when it is that folder) and lets writing anywhere else;
# after a tool it warns of what newly appeared there, once per file, and stays silent without a root or on a failure.
# Usage: tests/hook/test_outputs.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
OUTPUTS="$HERE/../../plugins/decisionbits-local/hooks/outputs.sh"
failures=0
ok() { if [ "$1" = 0 ]; then echo "  bien  $2"; else echo "  FALLA $2"; failures=$((failures+1)); fi; }
tmp="$(mktemp -d)"
M="$tmp/home/mnt/Memoria TuOpinas"; C="$tmp/home/mnt/Code"
mkdir -p "$M/Claude outputs" "$M/ventas/cuentas/entregables" "$C/Claude outputs" "$tmp/empty" "$tmp/linked/mnt/Memoria" "$tmp/loose/mnt/Memoria/claude outputs" "$tmp/loose/mnt/outputs"
touch "$M/guia.md" "$M/metodo.md" "$tmp/linked/mnt/Memoria/guia.md" "$tmp/linked/mnt/Memoria/metodo.md" "$tmp/loose/mnt/Memoria/guia.md" "$tmp/loose/mnt/Memoria/metodo.md"
mkdir -p "$tmp/mounted/mnt/Memoria/Claude outputs" "$tmp/mounted/mnt/outputs"; touch "$tmp/mounted/mnt/Memoria/guia.md" "$tmp/mounted/mnt/Memoria/metodo.md" "$tmp/mounted/mnt/Memoria/Claude outputs/a.pdf" "$tmp/mounted/mnt/outputs/a.pdf"
mkdir -p "$tmp/linked/mnt/Memoria/Claude outputs"; ln -s "$tmp/linked/mnt/Memoria/Claude outputs" "$tmp/linked/mnt/outputs"
run() { # run <HOME> <json>
  printf '%s' "$2" | HOME="$1" CLAUDE_PLUGIN_DATA="$tmp/datos" bash "$OUTPUTS" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; }
pre() { run "$1" "{\"session_id\":\"s1\",\"hook_event_name\":\"PreToolUse\",\"tool_name\":\"$2\",\"tool_input\":{\"$3\":\"$4\",\"content\":\"x\"}}"; }
post() { run "$1" "{\"session_id\":\"$2\",\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"${3:-ls}\"},\"tool_response\":{}}"; }
silent() { [ "$(cat "$tmp/rc")" = 0 ] && [ ! -s "$tmp/out" ] && [ ! -s "$tmp/err" ]; }
refuses() { [ "$(cat "$tmp/rc")" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1]))["hookSpecificOutput"]; assert d["hookEventName"]=="PreToolUse" and d["permissionDecision"]=="deny" and d["permissionDecisionReason"].startswith("[memoria-salidas]")' "$tmp/out" 2>/dev/null; }
warns() { [ "$(cat "$tmp/rc")" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1]))["hookSpecificOutput"]; assert d["hookEventName"]=="PostToolUse" and d["additionalContext"].startswith("[memoria-salidas]") and sys.argv[2] in d["additionalContext"]' "$tmp/out" "$1" 2>/dev/null; }

echo "Before writing"
pre "$tmp/home" Write file_path "$M/Claude outputs/propuesta.pdf"; refuses; ok $? "refuses writing into the memory's «Claude outputs» (path with spaces), without error"
grep -q 'restringido/' "$tmp/out" && grep -q 'outside mnt/' "$tmp/out"; ok $? "and says where it goes, what is confidential and what is temporary"
pre "$tmp/home" Edit file_path "$M/claude OUTPUTS/notas.md"; refuses; ok $? "ignoring case, also when editing"
pre "$tmp/home" NotebookEdit notebook_path "$M/Claude outputs/a.ipynb"; refuses; ok $? "and in a notebook"
pre "$tmp/home" Write file_path "$M/ventas/cuentas/entregables/propuesta.md"; silent; ok $? "lets writing into a project"
pre "$tmp/home" Write file_path "$C/Claude outputs/x.py"; silent; ok $? "lets writing into «Claude outputs» of a folder that is not a memory"
pre "$tmp/home" Write file_path "$tmp/home/x/Claude outputs/y.md"; silent; ok $? "nor in a path whose folder is not a root"
pre "$tmp/home" Write file_path "relativa/Claude outputs/y.md"; silent; ok $? "a relative path is not judged"
pre "$tmp/linked" Write file_path "$tmp/linked/mnt/outputs/informe.pdf"; refuses; ok $? "refuses mnt/outputs when it is the memory's «Claude outputs»"
pre "$tmp/mounted" Write file_path "$tmp/mounted/mnt/outputs/b.pdf"; refuses; ok $? "and when the app mounts it separately with the same content"
pre "$tmp/loose" Write file_path "$tmp/loose/mnt/outputs/borrador.py"; silent; ok $? "lets mnt/outputs when it is another folder (the temporary one)"
pre "$tmp/empty" Write file_path "$M/Claude outputs/x.md"; refuses; ok $? "the path rules even if the root is not under this HOME"
run "$tmp/home" '{"hook_event_name":"PreToolUse","tool_name":"Write","tool_input":{}}'; silent; ok $? "without a path it says nothing"

echo "After a tool"
post "$tmp/empty" p0; silent; ok $? "with no connected memory it says nothing"
post "$tmp/home" p1; silent; ok $? "with nothing new it says nothing"
sleep 1; echo x > "$M/Claude outputs/cv.pdf"; echo y > "$C/Claude outputs/ajeno.txt"
post "$tmp/home" p1; warns "Claude outputs/cv.pdf"; ok $? "warns of what is new in the memory's «Claude outputs»"
! grep -q 'ajeno.txt' "$tmp/out"; ok $? "and not of what appears in another folder"
grep -q 'do not touch it' "$tmp/out" && grep -q 'ask them where they want it' "$tmp/out"; ok $? "and says not to touch what this conversation did not produce"
post "$tmp/home" p1; silent; ok $? "does not repeat the same file"
post "$tmp/home" p2; warns "cv.pdf"; ok $? "a new conversation looks at the last ten minutes"
# (what has been there for more than ten minutes cannot be made in a test without changing the system time: the opening gives it)
touch -t 202601010000 "$M/Claude outputs/viejo.pdf"; post "$tmp/home" p3; post "$tmp/home" p3; ! grep -q viejo.pdf "$tmp/out"; ok $? "what was already warned of in a conversation does not come up again in it"
touch -t 202601010000 "$tmp/movido.pdf"; sleep 1; mv "$tmp/movido.pdf" "$M/Claude outputs/"; post "$tmp/home" p1 'mv movido.pdf x'; warns "movido.pdf (named in your command)"; ok $? "warns of what was moved there even if it keeps its date, and marks what the command named"
sleep 1; echo r > "$M/Claude outputs/$(printf 'raro\r.pdf')"; post "$tmp/home" p1; warns "raro.pdf"; ok $? "a name with control characters does not break the JSON"
mkdir -p "$M/Claude outputs/.oculta"; sleep 1; echo z > "$M/Claude outputs/.DS_Store"; echo z > "$M/Claude outputs/.oculta/a"; post "$tmp/home" p1; silent; ok $? "what is hidden does not count"
sleep 1; echo z > "$tmp/loose/mnt/Memoria/claude outputs/b.md"; post "$tmp/loose" s1; warns "claude outputs/b.md"; ok $? "finds the folder ignoring case"
run "$tmp/home" '{"hook_event_name":"PostToolUse","tool_name":"Bash"}'; silent; ok $? "without session_id it says nothing"
printf '{"session_id":"z","hook_event_name":"PostToolUse"}' | HOME="$tmp/home" CLAUDE_PLUGIN_DATA="/dev/null/no" bash "$OUTPUTS" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "if it cannot note how far it looked, it does not warn (it would repeat)"

echo "Odd inputs"
printf 'esto no es JSON' | HOME="$tmp/home" bash "$OUTPUTS" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "with broken input it says nothing"
printf '{"session_id":"h","hook_event_name":"PostToolUse"}' | env -u HOME bash "$OUTPUTS" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "without HOME it does not fail"
run "$tmp/home" '{"session_id":"s","hook_event_name":"Stop"}'; silent; ok $? "another event says nothing"
rm -rf "$tmp"
echo; if [ "$failures" = 0 ]; then echo "All good."; else echo "$failures failure(s)."; exit 1; fi
