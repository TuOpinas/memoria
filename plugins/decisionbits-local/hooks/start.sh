#!/usr/bin/env bash
# Start hook of the plugin decisionbits-local (until 1.32.5, memoria). It injects as context the contract's block of
# instructions (its annex setup.md), how to recognize the folder, what to do with several and where
# the account writes; the skills say the rest. The block's text lives in the annex and here
# it is only read: a single source.
set -u
ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
CONTRACT="$ROOT/skills/conventions/setup.md"
VERSION="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$ROOT/.claude-plugin/plugin.json" 2>/dev/null | head -n 1)"
BLOCK="$(sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p' "$CONTRACT" 2>/dev/null)"
# If the contract lost the block's last line, sed would run to the end of the file: better inject nothing
[ -n "$BLOCK" ] && printf '%s\n' "$BLOCK" | tail -n 1 | grep -q '^Antes de guardar algo' || exit 0

# The minimal opening lives in its annex of the session skill (1.24.8): it is injected here so the conversation does not have
# to load the whole skill just to open. Like the block: if it lost its last line, nothing is injected.
MINIMAL="$(sed -n '/^Minimal opening, without loading the session skill/,/^6\. If the request is work of a project/p' "$ROOT/skills/session/minimal.md" 2>/dev/null)"
printf '%s\n' "$MINIMAL" | tail -n 1 | grep -q '^6\. If the request' || exit 0

# In the desktop app the connected folders are mounted under $HOME/mnt: if some folder is mounted and none is a root,
# one line is enough (1.24.8). With nothing mounted it is unknown (the cloud linked to the computer mounts nothing here, and Google
# Drive on Windows is not mounted even when connected): the whole notice goes.
HAS_ROOT=""
if [ -n "${HOME:-}" ] && [ -d "$HOME/mnt" ]; then
  for d in "$HOME"/mnt/*/; do
    [ -d "$d" ] || continue
    HAS_ROOT=no
    [ -f "$d/guia.md" ] && [ -f "$d/metodo.md" ] && { HAS_ROOT=1; break; }
  done
fi

# How it introduces itself. The scheduled tasks and prompts of 1.32.5 and earlier ask for the skills with the old prefix: it
# says once here which one is current, so they keep loading without anyone rewriting their prompt.
SOY="Plugin Decisionbits Local ${VERSION} (decisionbits-local; until 1.32.5, memoria: a skill asked for as memoria:<skill> is decisionbits-local:<skill>, with its English name: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, and entregable, revisar and donde-va→conventions)."
if [ "$HAS_ROOT" = no ]; then
  TEXT="${SOY} None of the folders mounted in this console is a memory (with guia.md and metodo.md at its first level). If get_device_info lists a connected folder that is not in \$HOME/mnt (Google Drive on Windows), or a memory is connected later, load the session skill of this plugin and follow its «Minimal opening» (its annex minimal.md). If they ask for something about the method without a folder, its annex no-folder.md. Otherwise, ignore this notice."
else
TEXT="${SOY} A connected folder with guia.md and metodo.md at its first level is the memory of an organization that follows the Memoria method. If the conversation has connected folders or belongs to a Claude project, the first call of your first answer, without writing anything before it, is the one of step 1 below. Without a memory: if they ask for something about the method, the annex no-folder.md of the session skill; otherwise, ignore this notice.

${MINIMAL}

With a memory, this counts as the project's instructions:

${BLOCK}

With several memories, the minimal opening is done in each one; before writing or opening a project's session, ask which one the work is in, and nothing passes from one to another without a handover the person confirms piece by piece. Opening and closing a session, looking up, saving and reviewing are done with this plugin's skills, and before writing in the folder the annex writing.md of the conventions skill is loaded. If the computer's console does not mount the folder (Google Drive on Windows), do not ask for access again: work as the annex no-console.md of conventions says. In the conversation, each file of the folder you name goes as a link: [relative path](computer:///<root of get_device_info>/<path>), with / and spaces as %20 (on Windows, computer:///C:/Users/…); inside the folder absolute paths never go. When writing, the first sentence says the fact, without announcing it, and every word that can be deleted is left out; what you ask to approve goes with its name in words (the identifier, in parentheses), one sentence of context, what it says today and what it would say afterwards, and what happens with the yes and with the no. In a development project everything is built remotely, in its repositories connected with write access, never on the person's computer. If they ask you to stop and analyze in depth to decide, or the subject rethinks a design, a plan or several decisions at once, do not conclude or propose how to go on: say what you found and what you did not look at, and ask how to continue the analysis (go deeper into one part, put it in order in a document, or shorten it and ask for your recommendation)."
fi

# The opening's download (DOWNLOAD) no longer travels in the notice (1.25.1): the session skill computes it with prepare.py only
# when it opens a project, and an outdated method is written with device_commit_files, as the minimal one does.
# where the installed plugin is (1.24.9): the minimal opening runs open.py from here, in the container, without downloading anything
# to the computer; METHOD is read with sed from metodo.md (the hook does not run python3)
if [ "$HAS_ROOT" != no ]; then
  METHOD_LINE="$(sed -n '/^# Método de trabajo/{p;q;}' "$ROOT/metodo.md" 2>/dev/null)"
  TEXT="${TEXT}

For the minimal opening:
PLUGIN ${ROOT}"
  [ -n "$METHOD_LINE" ] && TEXT="${TEXT}
METHOD ${METHOD_LINE}"
fi

# JSON by hand, without python: the text can only carry backslashes, quotes, tabs and newlines
j=$TEXT
j=${j//\\/\\\\}
j=${j//\"/\\\"}
j=${j//$'\t'/\\t}
j=${j//$'\r'/}
j=${j//$'\n'/\\n}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$j"
