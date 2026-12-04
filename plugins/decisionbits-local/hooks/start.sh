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
MINIMAL="$(sed -n '/^Apertura mínima, sin cargar la skill session/,/^6\. Si la petición es trabajo de un proyecto/p' "$ROOT/skills/session/minimal.md" 2>/dev/null)"
printf '%s\n' "$MINIMAL" | tail -n 1 | grep -q '^6\. Si la petición' || exit 0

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
SOY="Plugin Decisionbits Local ${VERSION} (decisionbits-local; hasta la 1.32.5, memoria: una skill pedida como memoria:<skill> es decisionbits-local:<skill>, con su nombre en inglés: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, y entregable, revisar y donde-va→conventions)."
if [ "$HAS_ROOT" = no ]; then
  TEXT="${SOY} Ninguna de las carpetas montadas en esta consola es una memoria (con guia.md y metodo.md en su primer nivel). Si get_device_info lista una carpeta conectada que no está en \$HOME/mnt (Google Drive en Windows), o se conecta una memoria más tarde, carga la skill session de este plugin y sigue su «Apertura mínima» (su anexo minimal.md). Si piden algo del método sin carpeta, su anexo no-folder.md. Si no, ignora este aviso."
else
TEXT="${SOY} Una carpeta conectada con guia.md y metodo.md en su primer nivel es la memoria de una organización que sigue el método Memoria. Si la conversación tiene carpetas conectadas o es de un proyecto de Claude, la primera llamada de tu primera respuesta, sin escribir nada antes, es la del paso 1 de abajo. Sin memoria: si piden algo del método, el anexo no-folder.md de la skill session; si no, ignora este aviso.

${MINIMAL}

Con memoria, esto vale como instrucciones del proyecto:

${BLOCK}

Con varias memorias, la apertura mínima se hace en cada una; antes de escribir o de abrir la sesión de un proyecto se pregunta en cuál se trabaja, y nada pasa de una a otra sin un traspaso que la persona confirma pieza a pieza. Abrir y cerrar sesión, consultar, guardar y revisar se hacen con las skills de este plugin, y antes de escribir en la carpeta se carga el anexo writing.md de la skill conventions. Si la consola de la computadora no monta la carpeta (Google Drive en Windows), no pidas acceso otra vez: se trabaja como dice el anexo no-console.md de convenciones. En la conversación, cada archivo de la carpeta que nombras va como enlace: [ruta relativa](computer:///<raíz de get_device_info>/<ruta>), con / y los espacios como %20 (en Windows, computer:///C:/Users/…); dentro de la carpeta nunca van rutas absolutas. Al redactar, la primera frase dice el hecho, sin anunciarlo, y sobra toda palabra que se pueda borrar; lo que pides aprobar va con su nombre en palabras (el identificador, entre paréntesis), una frase de contexto, qué dice hoy y qué diría después, y qué pasa con el sí y con el no. En un proyecto de desarrollo todo se construye en remoto, en sus repositorios conectados con escritura, nunca en la computadora de la persona. Si te piden parar y analizar a fondo para decidir, o el tema replantea un diseño, un plan o varias decisiones a la vez, no concluyas ni propongas cómo avanzar: di lo que encontraste y lo que no miraste, y pregunta cómo seguir el análisis (profundizar en una parte, ordenarlo en un documento, o acortarlo y pedir tu recomendación)."
fi

# The opening's download (DESCARGA) no longer travels in the notice (1.25.1): the session skill computes it with prepare.py only
# when it opens a project, and an outdated method is written with device_commit_files, as the minimal one does.
# where the installed plugin is (1.24.9): the minimal opening runs open.py from here, in the container, without downloading anything
# to the computer; METODO is read with sed from metodo.md (the hook does not run python3)
if [ "$HAS_ROOT" != no ]; then
  METHOD_LINE="$(sed -n '/^# Método de trabajo/{p;q;}' "$ROOT/metodo.md" 2>/dev/null)"
  TEXT="${TEXT}

Para la apertura mínima:
PLUGIN ${ROOT}"
  [ -n "$METHOD_LINE" ] && TEXT="${TEXT}
METODO ${METHOD_LINE}"
fi

# JSON by hand, without python: the text can only carry backslashes, quotes, tabs and newlines
j=$TEXT
j=${j//\\/\\\\}
j=${j//\"/\\\"}
j=${j//$'\t'/\\t}
j=${j//$'\r'/}
j=${j//$'\n'/\\n}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$j"
