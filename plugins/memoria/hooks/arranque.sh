#!/usr/bin/env bash
# Hook de arranque del plugin decisionbits-local (hasta la 1.32.5, memoria). Inyecta como contexto el bloque de instrucciones
# del contrato (su anexo montaje.md), cómo reconocer la carpeta, qué hacer con varias y dónde
# escribe la cuenta; lo demás lo dicen las skills. El texto del bloque vive en el anexo y aquí
# solo se lee: una sola fuente.
set -u
RAIZ="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
CONTRATO="$RAIZ/skills/conventions/montaje.md"
VERSION="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$RAIZ/.claude-plugin/plugin.json" 2>/dev/null | head -n 1)"
BLOQUE="$(sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p' "$CONTRATO" 2>/dev/null)"
# Si el contrato perdió la línea final del bloque, sed llegaría hasta el final del archivo: mejor no inyectar nada
[ -n "$BLOQUE" ] && printf '%s\n' "$BLOQUE" | tail -n 1 | grep -q '^Antes de guardar algo' || exit 0

# La apertura mínima vive en su anexo de la skill session (1.24.8): se inyecta aquí para que la conversación no tenga que
# cargar la skill entera solo para abrir. Igual que el bloque: si perdió su última línea, no se inyecta nada.
MINIMA="$(sed -n '/^Apertura mínima, sin cargar la skill session/,/^6\. Si la petición es trabajo de un proyecto/p' "$RAIZ/skills/session/minima.md" 2>/dev/null)"
printf '%s\n' "$MINIMA" | tail -n 1 | grep -q '^6\. Si la petición' || exit 0

# En la app de escritorio las carpetas conectadas están montadas en $HOME/mnt: si hay alguna montada y ninguna es una raíz,
# basta una línea (1.24.8). Sin nada montado no se sabe (la nube enlazada a la computadora no monta nada aquí, y Google
# Drive en Windows no se monta aunque esté conectado): va el aviso entero.
HAY_RAIZ=""
if [ -n "${HOME:-}" ] && [ -d "$HOME/mnt" ]; then
  for d in "$HOME"/mnt/*/; do
    [ -d "$d" ] || continue
    HAY_RAIZ=no
    [ -f "$d/guia.md" ] && [ -f "$d/metodo.md" ] && { HAY_RAIZ=1; break; }
  done
fi

# Cómo se presenta. Las tareas programadas y los prompts de la 1.32.5 y anteriores piden las skills con el prefijo viejo: se
# dice una vez aquí cuál es el de ahora, para que sigan cargando sin que nadie reescriba su prompt.
SOY="Plugin Decisionbits Local ${VERSION} (decisionbits-local; hasta la 1.32.5, memoria: una skill pedida como memoria:<skill> es decisionbits-local:<skill>, con su nombre en inglés: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, y entregable, revisar y donde-va→conventions)."
if [ "$HAY_RAIZ" = no ]; then
  TEXTO="${SOY} Ninguna de las carpetas montadas en esta consola es una memoria (con guia.md y metodo.md en su primer nivel). Si get_device_info lista una carpeta conectada que no está en \$HOME/mnt (Google Drive en Windows), o se conecta una memoria más tarde, carga la skill session de este plugin y sigue su «Apertura mínima» (su anexo minima.md). Si piden algo del método sin carpeta, su anexo sin-carpeta.md. Si no, ignora este aviso."
else
TEXTO="${SOY} Una carpeta conectada con guia.md y metodo.md en su primer nivel es la memoria de una organización que sigue el método Memoria. Si la conversación tiene carpetas conectadas o es de un proyecto de Claude, la primera llamada de tu primera respuesta, sin escribir nada antes, es la del paso 1 de abajo. Sin memoria: si piden algo del método, el anexo sin-carpeta.md de la skill session; si no, ignora este aviso.

${MINIMA}

Con memoria, esto vale como instrucciones del proyecto:

${BLOQUE}

Con varias memorias, la apertura mínima se hace en cada una; antes de escribir o de abrir la sesión de un proyecto se pregunta en cuál se trabaja, y nada pasa de una a otra sin un traspaso que la persona confirma pieza a pieza. Abrir y cerrar sesión, consultar, guardar y revisar se hacen con las skills de este plugin, y antes de escribir en la carpeta se carga el anexo escribir.md de la skill conventions. Si la consola de la computadora no monta la carpeta (Google Drive en Windows), no pidas acceso otra vez: se trabaja como dice el anexo sin-consola.md de convenciones. En la conversación, cada archivo de la carpeta que nombras va como enlace: [ruta relativa](computer:///<raíz de get_device_info>/<ruta>), con / y los espacios como %20 (en Windows, computer:///C:/Users/…); dentro de la carpeta nunca van rutas absolutas. Al redactar, la primera frase dice el hecho, sin anunciarlo, y sobra toda palabra que se pueda borrar; lo que pides aprobar va con su nombre en palabras (el identificador, entre paréntesis), una frase de contexto, qué dice hoy y qué diría después, y qué pasa con el sí y con el no. En un proyecto de desarrollo todo se construye en remoto, en sus repositorios conectados con escritura, nunca en la computadora de la persona. Si te piden parar y analizar a fondo para decidir, o el tema replantea un diseño, un plan o varias decisiones a la vez, no concluyas ni propongas cómo avanzar: di lo que encontraste y lo que no miraste, y pregunta cómo seguir el análisis (profundizar en una parte, ordenarlo en un documento, o acortarlo y pedir tu recomendación)."
fi

# La descarga de la apertura (DESCARGA) ya no viaja en el aviso (1.25.1): la skill session la calcula con preparar.py solo
# cuando abre un proyecto, y el método atrasado se escribe con device_commit_files, como hace la mínima.
# dónde está el plugin instalado (1.24.9): la apertura mínima corre abrir.py desde aquí, en el contenedor, sin descargar nada
# a la computadora; METODO se lee con sed de metodo.md (el hook no corre python3)
if [ "$HAY_RAIZ" != no ]; then
  METODO_L="$(sed -n '/^# Método de trabajo/{p;q;}' "$RAIZ/metodo.md" 2>/dev/null)"
  TEXTO="${TEXTO}

Para la apertura mínima:
PLUGIN ${RAIZ}"
  [ -n "$METODO_L" ] && TEXTO="${TEXTO}
METODO ${METODO_L}"
fi

# JSON a mano, sin python: el texto solo puede traer barras, comillas, tabuladores y saltos de línea
j=$TEXTO
j=${j//\\/\\\\}
j=${j//\"/\\\"}
j=${j//$'\t'/\\t}
j=${j//$'\r'/}
j=${j//$'\n'/\\n}
printf '{"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":"%s"}}\n' "$j"
