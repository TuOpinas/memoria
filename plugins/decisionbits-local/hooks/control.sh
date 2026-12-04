#!/usr/bin/env bash
# Opening control of the plugin memoria (Stop hook). When a response ends, if the conversation has a folder
# connected and the memory has not been opened yet, it reminds Claude, once per conversation.
#
# It never blocks with an error: when it steps in it exits with 0 and leaves the reminder as context
# (Stop's hookSpecificOutput.additionalContext, which continues the conversation without showing the person an error).
# It does nothing without connected folders, and on any doubt or failure it lets things pass silently. It steps in only if:
#   1. There is a connected memory: a root with guia.md and metodo.md under $HOME/mnt (the desktop app); or, in a
#      cloud session linked to the computer, the system notice that lists the folders the person picked
#      and Claude has not looked at them yet (get_device_info, device_list_dir): if it looked and did not open, there is no memory.
#   2. There was no opening: no tool result starting with what open.py prints, nor the line
#      «Decisionbits ·» (2.0.0; «Memoria de trabajo ·» until 1.32, «Memoria activa» until 1.22.0) in the response that just ended.
#   3. It is not the board's update (a scheduled task that is not a work session).
#   4. This control did not step in before in this conversation: it notes it in a stamp per conversation (session_id),
#      outside the folder; if it cannot note it, it does not step in, so as not to repeat itself.
# No python or jq: grep and sed (the start hook only uses python3, with a time limit, for the opening's download).
set -u
HOME="${HOME:-}"
INPUT="$(cat 2>/dev/null)" || exit 0
# what follows a reminder from this same control is not looked at again
printf '%s' "$INPUT" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true' && exit 0
# the response that just ended already opened (the transcript may lag behind)
printf '%s' "$INPUT" | grep -Eq 'Decisionbits (·|\\u00b7)|Memoria de trabajo (·|\\u00b7)|Memoria activa' && exit 0
T="$(printf '%s' "$INPUT" | sed -n 's/.*"transcript_path"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1)"
T="${T/#\~/$HOME}"
[ -n "$T" ] && [ -r "$T" ] || exit 0

MARK='[memoria-apertura]'
# 4. it already stepped in in this conversation
SID="$(printf '%s' "$INPUT" | sed -n 's/.*"session_id"[[:space:]]*:[[:space:]]*"\([A-Za-z0-9_.-]*\)".*/\1/p' | head -n 1)"
[ -n "$SID" ] || exit 0
STAMPS="${CLAUDE_PLUGIN_DATA:-${TMPDIR:-/tmp}/memoria-control-$(id -u 2>/dev/null || echo x)}"
STAMPS="${STAMPS%/}/memoria-control"
[ -e "$STAMPS/$SID" ] && exit 0
# 2. there was already an opening: a tool result that starts with open.py's header (showing its code does not count)
grep -Eq '"type":"tool_result","content":("|\[\{"type":"text","text":")=== METODO \(primera l' "$T" && exit 0
# 3. the board's update: its prompt, as the person's message (in a session linked to the computer,
#    the first user line is a system notice, not the prompt; reading task-prompt.md does not count)
grep '"type":"user"' "$T" | grep -v '"tool_result"' | grep -Eq '"(content|text)":"Pon al día el tablero \(' && exit 0

# 1. there are connected folders
LOCAL_ROOT=""
[ -n "$HOME" ] && for g in "$HOME"/mnt/*/guia.md; do
  [ -f "$g" ] && [ -f "$(dirname "$g")/metodo.md" ] && { LOCAL_ROOT=1; break; }
done
PICKED=""
grep -Fq '"text":"<system-reminder>\nThe user picked these folders on their computer' "$T" \
  && ! grep -Eq '"type":"tool_use","id":"[^"]*","name":"[^"]*(get_device_info|device_list_dir)"' "$T" && PICKED=1
# or get_device_info already listed connected folders the console does not mount (Google Drive on Windows, 1.24.8): it was
# checked that there are folders, not that none is a memory
[ -z "$LOCAL_ROOT$PICKED" ] && grep -Eq '\\"connectedFolders\\":\[\\"' "$T" && ! grep -Eq '"type":"tool_use","id":"[^"]*","name":"[^"]*(device_list_dir|device_stage_files)"' "$T" && PICKED=1
[ -n "$LOCAL_ROOT$PICKED" ] || exit 0

if [ -n "$LOCAL_ROOT" ]; then
  WHAT="Esta conversación tiene conectada una carpeta de memoria (con guia.md y metodo.md) y todavía no se abrió."
else
  WHAT="Esta conversación tiene carpetas conectadas y todavía no se comprobó si alguna es una carpeta de memoria (con guia.md y metodo.md en su primer nivel)."
fi
mkdir -p "$STAMPS" 2>/dev/null && : > "$STAMPS/$SID" 2>/dev/null || exit 0
TEXT="$MARK $WHAT Haz ahora la apertura mínima de memoria, como la trae el aviso de arranque; si ese aviso no la trajo, carga la skill session y lee su anexo minimal.md. Si ninguna carpeta lo es, basta con haberlo comprobado y no digas nada de esto. Si la abres, añade a tu respuesta lo que pide la sección RESPUESTA de open.py (el recuadro y sus preguntas, también la de la estructura, sola después del recuadro), menos «Responde a lo que se pidió», que ya está, y lo que cambie lo que ya respondiste; si la petición era trabajo de un proyecto, abre también su sesión. Este recordatorio no se repite en esta conversación."
j=$TEXT
j=${j//\\/\\\\}
j=${j//\"/\\\"}
printf '{"hookSpecificOutput":{"hookEventName":"Stop","additionalContext":"%s"}}\n' "$j"
exit 0
