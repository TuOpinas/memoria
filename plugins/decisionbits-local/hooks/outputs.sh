#!/usr/bin/env bash
# «Claude outputs» guard of the plugin memoria (PreToolUse and PostToolUse hooks). «Claude outputs» is the folder where
# the Claude app leaves what it produces on a connected folder; it is not part of the memory, nobody finds it and, in
# a shared folder, the whole team reads it.
#
#   PreToolUse (Write, Edit, MultiEdit, NotebookEdit): refuses writing into «Claude outputs» of a memory root (the
#     folder with guia.md and metodo.md that contains it) and says where it goes; also in $HOME/mnt/outputs when it is that
#     same folder. Moving files out of there («ordena Claude outputs») does not go through these tools and is left alone.
#   PostToolUse (Bash): if since the previous command something new appeared in «Claude outputs» of a root under
#     $HOME/mnt (created, or moved or copied there: also by change time), it tells Claude so it moves it to
#     its project, marking what the command named. What a command writes cannot be known beforehand; it is seen afterwards.
#     The first time in a conversation it looks at the last ten minutes. MCP tools (device_bash in a cloud session
#     linked to the computer) do not go through here: the opening remains, which lists what is loose.
#
# It never blocks with an error: it refuses with permissionDecision «deny», which Claude reads as a reason and not as a failure, and warns
# with additionalContext. Without a memory root, on any doubt or failure, it lets things pass silently. No python or jq:
# grep, sed and awk, like the other hooks. Without a console (Google Drive on Windows) there is no root under $HOME/mnt and it does
# nothing: the opening remains, which there looks at the folder with device_list_dir for every account (session skill).
set -u
HOME="${HOME:-}"
INPUT="$(cat 2>/dev/null)" || exit 0
EVENT="$(printf '%s' "$INPUT" | sed -n 's/.*"hook_event_name"[[:space:]]*:[[:space:]]*"\([A-Za-z]*\)".*/\1/p' | head -n 1)"
MARK='[memoria-salidas]'
WHERE="Guárdalo en su proyecto, en entregables/ o taller/ como borrador, y lo confidencial (contrato, propuesta con precio, currículum, datos de un cliente o de personas) en restringido/; si no está claro de qué proyecto es, pregúntalo, y si no es de ningún proyecto y la persona lo quiere para sí, pregúntale dónde lo quiere. Lo de paso va en el \$HOME de la consola, fuera de mnt/."

json() { # json <event> <text>: in PreToolUse, the refusal with its reason; in PostToolUse, context for Claude
  local j
  j="$(printf '%s' "$2" | tr -d '\000-\010\013-\037')"   # no control characters except tab and newline
  j=${j//\\/\\\\}; j=${j//\"/\\\"}; j=${j//$'\n'/\\n}; j=${j//$'\t'/ }
  if [ "$1" = PreToolUse ]; then
    printf '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"%s"}}\n' "$j"
  else
    printf '{"hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' "$1" "$j"
  fi
}

field() { # the first text value of a key of the input JSON
  printf '%s' "$INPUT" | grep -o "\"$1\"[[:space:]]*:[[:space:]]*\"[^\"]*\"" | head -n 1 | sed 's/.*:[[:space:]]*"\(.*\)"$/\1/'
}

find_outputs() { # the «Claude outputs» folders of the connected roots (the name, case-insensitive)
  OUTPUTS=()
  [ -n "$HOME" ] || return 0
  local g r d
  for g in "$HOME"/mnt/*/guia.md; do
    r="$(dirname "$g")"
    [ -f "$g" ] && [ -f "$r/metodo.md" ] || continue
    for d in "$r"/*/; do
      d="${d%/}"; [ -d "$d" ] || continue
      [ "$(basename "$d" | tr '[:upper:]' '[:lower:]')" = "claude outputs" ] && OUTPUTS+=("$d")
    done
  done
}

linked() { # is mnt/outputs one of those folders? The same inode, or, if the app mounts it separately, the same non-empty content
  [ -n "$HOME" ] && [ -d "$HOME/mnt/outputs" ] || return 1
  local d a b
  a="$(ls -A "$HOME/mnt/outputs" 2>/dev/null)"
  for d in ${OUTPUTS[@]+"${OUTPUTS[@]}"}; do
    [ "$HOME/mnt/outputs" -ef "$d" ] && return 0
    b="$(ls -A "$d" 2>/dev/null)"
    [ -n "$a" ] && [ "$a" = "$b" ] && return 0
  done
  return 1
}

case "$EVENT" in
PreToolUse)
  P="$(field file_path)"
  [ -n "$P" ] || P="$(field notebook_path)"
  [ -n "$P" ] || exit 0
  case "$P" in /*) ;; *) exit 0 ;; esac
  # «…/<root>/Claude outputs/…»: the folder before that segment has to be a memory root
  PARENT="$(printf '%s' "$P" | awk '{ i = index(tolower($0), "/claude outputs/"); if (i > 1) print substr($0, 1, i - 1) }')"
  IN_OUTPUTS=""
  [ -n "$PARENT" ] && [ -f "$PARENT/guia.md" ] && [ -f "$PARENT/metodo.md" ] && IN_OUTPUTS=1
  if [ -z "$IN_OUTPUTS" ] && [ -n "$HOME" ]; then
    case "$P" in "$HOME/mnt/outputs/"*) find_outputs; linked && IN_OUTPUTS=1 ;; esac
  fi
  [ -n "$IN_OUTPUTS" ] || exit 0
  json PreToolUse "$MARK No se escribe en «Claude outputs»: no es parte de la memoria, nadie lo encuentra y en una carpeta compartida la lee todo el equipo. $WHERE"
  ;;
PostToolUse)
  find_outputs
  [ ${#OUTPUTS[@]} -gt 0 ] || exit 0
  SID="$(field session_id | tr -cd 'A-Za-z0-9_.-')"
  [ -n "$SID" ] || exit 0
  STAMPS="${CLAUDE_PLUGIN_DATA:-${TMPDIR:-/tmp}/memoria-control-$(id -u 2>/dev/null || echo x)}"
  STAMPS="${STAMPS%/}/memoria-salidas"
  STAMP="$STAMPS/$SID"
  # the new stamp is set before looking, so nothing falls between the two; if it cannot be set, no warning (it would repeat)
  mkdir -p "$STAMPS" 2>/dev/null && : > "$STAMP.$$" 2>/dev/null || exit 0
  COMMAND="$(field command)"
  NEW_FILES=""
  for d in "${OUTPUTS[@]}"; do
    # by change time too: mv, cp -p or unzipping keep the modification time
    if [ -e "$STAMP" ]; then
      n="$(find "$d" -type f \( -newer "$STAMP" -o -cnewer "$STAMP" \) 2>/dev/null | head -n 40)"
    else
      n="$(find "$d" -type f \( -mmin -10 -o -cmin -10 \) 2>/dev/null | head -n 40)"
    fi
    pre="$(dirname "$d")/"
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      case "${f#"$d"/}" in .*|*/.*) continue ;; esac   # hidden files (.DS_Store, Drive temporaries) do not count
      line="${f#"$pre"}"
      b="$(basename "$f")"
      [ -n "$COMMAND" ] && case "$COMMAND" in *"$b"*) line="$line (nombrado en tu comando)" ;; esac
      NEW_FILES="$NEW_FILES$line"$'\n'
    done <<< "$n"
  done
  mv -f "$STAMP.$$" "$STAMP" 2>/dev/null || { rm -f "$STAMP.$$" 2>/dev/null; exit 0; }
  [ -n "$NEW_FILES" ] || exit 0
  LIST="$(printf '%s' "$NEW_FILES" | sed '/^$/d' | head -n 10 | sed 's/^/- /')"
  json PostToolUse "$MARK Acaba de aparecer en «Claude outputs», que no es parte de la memoria y en una carpeta compartida la lee todo el equipo:
$LIST
Lo que produjo esta conversación (lo nombrado en tu comando, o lo que sabes que hiciste) muévelo ahora a su proyecto, como dice el anexo placing.md de la skill conventions (lo de «Claude outputs»), y sigue: $WHERE Lo demás puede ser de otra conversación o de otra persona: no lo toques; si ya se dijo al abrir, no lo repitas."
  ;;
esac
exit 0
