#!/usr/bin/env bash
# Tests the opening check (Stop hook): it never exits with an error; with no connected folders, on a failure, in the
# board's update or after an opening it says nothing; with connected folders and no opening it leaves a reminder, only
# once per conversation. The conversations are invented JSONL transcripts with the real shape of Claude's (no spaces,
# the folders notice inside a user message, the tool results).
# Usage: tests/hook/test_control.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
CONTROL="$HERE/../../plugins/decisionbits-local/hooks/control.sh"
failures=0
ok() { if [ "$1" = 0 ]; then echo "  bien  $2"; else echo "  FALLA $2"; failures=$((failures+1)); fi; }
tmp="$(mktemp -d)"; mkdir -p "$tmp/home-empty" "$tmp/home-code/mnt/Code" "$tmp/home-memory/mnt/Memoria TuOpinas"
touch "$tmp/home-memory/mnt/Memoria TuOpinas/guia.md" "$tmp/home-memory/mnt/Memoria TuOpinas/metodo.md" "$tmp/home-code/mnt/Code/README.md"
# pieces of conversation, with the shape of the real transcripts
question='{"type":"user","message":{"role":"user","content":[{"type":"text","text":"¿cómo cambio el plugin?"}]}}'
picked='{"type":"user","message":{"role":"user","content":[{"type":"text","text":"hola"},{"text":"<system-reminder>\nThe user picked these folders on their computer for this task:\n/Users/x/Code\n</system-reminder>","type":"text"}]}}'
pasted='{"type":"user","message":{"role":"user","content":[{"type":"text","text":"mira este aviso: The user picked these folders on their computer for this task"}]}}'
answer='{"type":"assistant","message":{"role":"assistant","content":[{"type":"text","text":"Respuesta."}]}}'
opening_txt='{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t1","type":"tool_result","content":"=== METODO (primera línea)\n# Método · versión 1.18.2"}]}}'
opening_list='{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t1","type":"tool_result","content":[{"type":"text","text":"=== METODO (primera línea)\n# Método"}]}]}}'
code='{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t2","type":"tool_result","content":"    80\tprint(\"=== METODO (primera línea)\")\n grep -Fq \"The user picked these folders on their computer\" [memoria-apertura]"}]}}'
looks='{"type":"assistant","message":{"role":"assistant","content":[{"type":"tool_use","id":"t3","name":"mcp__remote-devices__get_device_info","input":{}}]}}'
linked='{"type":"user","isMeta":true,"message":{"role":"user","content":"<system-reminder>\nThis session is now linked to one of the user\x27s computers.\n</system-reminder>"}}'
edited='{"type":"attachment","attachment":{"type":"edited_text_file","snippet":"MARCA=\x27[memoria-apertura]\x27"}}'
writes_marker='{"type":"assistant","message":{"role":"assistant","content":[{"type":"tool_use","name":"Write","input":{"content":"[memoria-apertura] … === METODO (primera línea)"}}]}}'
task='{"type":"user","message":{"role":"user","content":"Pon al día el tablero (completo) de la carpeta de memoria de TuOpinas. Trabaja en español."}}'
task_en='{"type":"user","message":{"role":"user","content":"Update the board (completo) of the memory folder of TuOpinas. Work in Spanish."}}'
conv() { local f="$tmp/$1.jsonl"; shift; printf '%s\n' "$@" > "$f"; echo "$f"; }
run() { # run <HOME> <transcript> [stop_hook_active] [last_assistant_message]: each transcript is a conversation (its name, the session_id)
  printf '{"session_id":"%s","transcript_path":"%s","hook_event_name":"Stop","stop_hook_active":%s,"last_assistant_message":"%s"}' "$(basename "$2" .jsonl)" "$2" "${3:-false}" "${4:-Respuesta.}" \
    | HOME="$1" CLAUDE_PLUGIN_DATA="$tmp/datos" bash "$CONTROL" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; }
silent() { [ "$(cat "$tmp/rc")" = 0 ] && [ ! -s "$tmp/out" ] && [ ! -s "$tmp/err" ]; }
reminds() { [ "$(cat "$tmp/rc")" = 0 ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1]))["hookSpecificOutput"]; assert d["hookEventName"]=="Stop" and d["additionalContext"].startswith("[memoria-apertura]")' "$tmp/out" 2>/dev/null; }

echo "The opening check"
run "$tmp/home-empty" "$(conv a "$question" "$answer")"; silent; ok $? "with no connected folders it says nothing (loose chat, phone, web)"
run "$tmp/home-empty" "$(conv a2 "$pasted" "$code" "$answer")"; silent; ok $? "with no folders, even if the conversation pastes or shows the folders notice's sentence, it says nothing"
run "$tmp/home-code" "$(conv b "$question" "$answer")"; silent; ok $? "with folders on the computer but no memory it says nothing"
run "$tmp/home-memory" "$(conv c "$question" "$answer")"; reminds; ok $? "with a connected memory (path with spaces) and no opening it leaves the reminder, without error"
grep -q 'minimal opening' "$tmp/out"; ok $? "and says what to do"
run "$tmp/home-empty" "$(conv d "$picked" "$answer")"; reminds; ok $? "in the cloud, with picked folders and no opening, it reminds to check them"
grep -q 'If no folder is one' "$tmp/out"; ok $? "and lets it go on if none is a memory"
# 1.24.8: get_device_info listed connected folders the console does not mount (Google Drive on Windows) and nobody looked at them
seen='{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t3","type":"tool_result","content":"{\"platform\":\"win32\",\"connectedFolders\":[\"G:\\\\Unidades compartidas\\\\Acme\"]}"}]}}'
run "$tmp/home-code" "$(conv d2 "$question" "$looks" "$seen" "$answer")"; reminds; ok $? "with connected folders the console does not mount, seen with get_device_info and no opening, it reminds"
listed='{"type":"assistant","message":{"role":"assistant","content":[{"type":"tool_use","id":"t4","name":"mcp__remote-devices__device_list_dir","input":{"path":"G:"}}]}}'
run "$tmp/home-code" "$(conv d3 "$question" "$looks" "$seen" "$listed" "$answer")"; silent; ok $? "if it also listed them and did not open, they are no memory: it says nothing"
run "$tmp/home-memory" "$(conv e "$question" "$opening_txt" "$answer")"; silent; ok $? "with an opening already done it says nothing"
run "$tmp/home-memory" "$(conv e2 "$question" "$opening_list" "$answer")"; silent; ok $? "also with the result in list form"
run "$tmp/home-memory" "$(conv e3 "$question" "$answer")" false "Memoria activa · TuOpinas · método 1.18.2"; silent; ok $? "the answer that ends has already opened, even if the transcript lags"
run "$tmp/home-memory" "$(conv e6 "$question" "$answer")" false "Decisionbits · TuOpinas · v2.0.0"; silent; ok $? "2.0.0's header, «Decisionbits»"
run "$tmp/home-memory" "$(conv e7 "$question" "$answer")" false 'Decisionbits \u00b7 TuOpinas \u00b7 v2.0.0'; silent; ok $? "and with the «·» escaped"
run "$tmp/home-memory" "$(conv e4 "$question" "$answer")" false "Memoria de trabajo · TuOpinas · v1.22.1"; silent; ok $? "also with 1.22.1's header, «Memoria de trabajo»"
run "$tmp/home-memory" "$(conv e5 "$question" "$answer")" false 'Memoria de trabajo \u00b7 TuOpinas \u00b7 v1.22.1'; silent; ok $? "and with the «·» escaped as json.dumps writes it"
f="$(conv f "$question" "$answer")"; run "$tmp/home-memory" "$f"; run "$tmp/home-memory" "$f"; silent; ok $? "it reminds only once per conversation"
run "$tmp/home-memory" "$(conv g "$question" "$writes_marker" "$code" "$edited" "$answer")"; reminds; ok $? "showing, writing or editing the plugin's code counts neither as an opening nor as a reminder"
run "$tmp/home-memory" "$(conv t "$linked" "$task" "$answer")"; silent; ok $? "in the board's update it says nothing, even if the linked-computer notice comes first"
run "$tmp/home-memory" "$(conv t2 "$linked" "$task_en" "$answer")"; silent; ok $? "nor with the task's prompt of 2.0.0, in English"
reads_task='{"type":"user","message":{"role":"user","content":[{"tool_use_id":"t9","type":"tool_result","content":"Pon al día el tablero ({{MODO}}) de la carpeta de memoria de {{ORGANIZACION}}."}]}}'
run "$tmp/home-memory" "$(conv t2 "$question" "$reads_task" "$answer")"; reminds; ok $? "reading the board task's prompt (when setting it up) is not mistaken for the task"
run "$tmp/home-empty" "$(conv d2 "$picked" "$looks" "$answer")"; silent; ok $? "in the cloud, if Claude already looked at the folders and did not open, there is no memory: it says nothing"
d3="$(conv d3 "$picked" "$answer")"; printf '{"session_id":"d3","transcript_path":"%s"}' "$d3" | HOME="$tmp/home-empty" CLAUDE_PLUGIN_DATA="/dev/null/no" bash "$CONTROL" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "if it cannot note that it already reminded, it does not remind (it would repeat)"
printf '{"transcript_path":"%s"}' "$(conv sin "$question" "$answer")" | HOME="$tmp/home-memory" CLAUDE_PLUGIN_DATA="$tmp/datos" bash "$CONTROL" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "without session_id it says nothing"
printf '{"session_id":"h0","transcript_path":"%s"}' "$(conv h0 "$question" "$answer")" | env -u HOME bash "$CONTROL" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "without HOME it does not fail"
run "$tmp/home-memory" "$(conv h "$question" "$answer")" true; silent; ok $? "what follows its own reminder is not looked at again"
run "$tmp/home-memory" "$tmp/no-existe.jsonl"; silent; ok $? "without the conversation's transcript it says nothing"
printf 'esto no es JSON' | HOME="$tmp/home-memory" bash "$CONTROL" >"$tmp/out" 2>"$tmp/err"; echo $? > "$tmp/rc"; silent; ok $? "with broken input it says nothing"
rm -rf "$tmp"
echo; if [ "$failures" = 0 ]; then echo "All good."; else echo "$failures failure(s)."; exit 1; fi
