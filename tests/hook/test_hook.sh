#!/usr/bin/env bash
# Prueba el hook de arranque: emite JSON válido, lleva la versión del plugin y el bloque de instrucciones entero,
# y si el bloque de setup.md pierde su última línea, lo dice en vez de callar.
# Uso: tests/hook/test_hook.sh
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="$AQUI/../../plugins/decisionbits-local"
fallos=0
ok() { if [ "$1" = 0 ]; then echo "  bien  $2"; else echo "  FALLA $2"; fallos=$((fallos+1)); fi; }
echo "El hook de arranque"
salida="$(CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$salida" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["hookSpecificOutput"]["hookEventName"]=="SessionStart"' 2>/dev/null; ok $? "emite JSON válido de SessionStart"
version="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$PLUGIN/.claude-plugin/plugin.json" | head -n 1)"
printf '%s' "$salida" | grep -q "Plugin Decisionbits Local $version (decisionbits-local; until 1.32.5, memoria: a skill asked for as memoria:<skill> is decisionbits-local:<skill>, with its English name: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, and entregable, revisar and donde-va→conventions)\."; ok $? "lleva el nombre del plugin, su versión ($version), el prefijo de antes y los nombres de antes de las skills (2.0.0)"
printf '%s' "$salida" | grep -q 'Este proyecto trabaja sobre una memoria' && printf '%s' "$salida" | grep -q 'Antes de guardar algo'; ok $? "lleva el bloque de instrucciones entero, de la primera a la última línea"
printf '%s' "$salida" | grep -q 'no-folder.md'; ok $? "nombra el anexo no-folder.md, que existe"; [ -f "$PLUGIN/skills/session/no-folder.md" ] || fallos=$((fallos+1))
# 1.24.8: la apertura mínima viaja en el aviso, entera, desde su anexo (la conversación no carga la skill para ella)
printf '%s' "$salida" | grep -q 'Minimal opening, without loading the session skill' && printf '%s' "$salida" | grep -q '6\. If the request is work of a project'; ok $? "lleva la apertura mínima de minimal.md, de la primera a la última línea"
# 1.24.9: la apertura mínima corre open.py en el contenedor desde PLUGIN, también sin python3 en el hook, con METODO
printf '%s' "$salida" | grep -q "^PLUGIN $PLUGIN\$\|PLUGIN $PLUGIN\\\\n"; ok $? "lleva PLUGIN, la ruta del plugin instalado"
# sin ninguna raíz en $HOME/mnt (la app de escritorio), una sola línea y sin descarga; con una, el aviso entero (800 desde P64: el mapa de nombres de antes creció)
casa="$(mktemp -d)"; mkdir -p "$casa/mnt/Otra"
corto="$(HOME="$casa" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$corto" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert len(t) < 800 and "None of the folders mounted" in t and "minimal.md" in t and "\nDOWNLOAD " not in t' 2>/dev/null; ok $? "con una carpeta montada que no es raíz, una línea corta, sin descarga y con la salida para Drive en Windows"
mkdir -p "$casa/mnt"; rmdir "$casa/mnt/Otra"
vacio="$(HOME="$casa" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$vacio" | grep -q 'Minimal opening, without loading'; ok $? "con \$HOME/mnt vacío (nada montado: Drive en Windows, o la nube) el aviso entero"
mkdir -p "$casa/mnt/Acme"; : > "$casa/mnt/Acme/guia.md"; : > "$casa/mnt/Acme/metodo.md"
largo="$(HOME="$casa" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$largo" | grep -q 'Minimal opening, without loading'; ok $? "con una raíz en \$HOME/mnt, el aviso entero"
rm -rf "$casa"
# 1.25.1: la descarga ya no viaja en el aviso (la skill session la calcula al abrir un proyecto); METODO sí, y sin python3 igual
printf '%s' "$salida" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert "\nDOWNLOAD " not in t and "METODO_DESCARGA" not in t and "\nVERSION " not in t and "\nMETHOD # Método de trabajo" in t' 2>/dev/null; ok $? "lleva METODO y no lleva DESCARGA, METODO_DESCARGA ni VERSION"
sinpy="$(mktemp -d)"; for c in bash sed head tail grep printf cat dirname; do p="$(command -v $c)" && ln -s "$p" "$sinpy/$c"; done
nopy="$(PATH="$sinpy" CLAUDE_PLUGIN_ROOT="$PLUGIN" "$(command -v bash)" "$PLUGIN/hooks/start.sh")"; rm -rf "$sinpy"
printf '%s' "$nopy" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert "Antes de guardar algo" in t and "\nPLUGIN " in t and "\nMETHOD # Método de trabajo" in t' 2>/dev/null; ok $? "sin python3 el aviso sale igual, con PLUGIN y METODO"
# copia del plugin con el bloque roto: el hook no inyecta nada, y release.sh lo detecta
tmp="$(mktemp -d)"; mkdir -p "$tmp/repo/plugins" "$tmp/repo/.claude-plugin"
cp -R "$PLUGIN" "$tmp/repo/plugins/decisionbits-local"; cp "$AQUI/../../.claude-plugin/marketplace.json" "$tmp/repo/.claude-plugin/"; cp "$AQUI/../../README.md" "$tmp/repo/"
copia="$tmp/repo/plugins/decisionbits-local"
sed -i.bak 's/^Antes de guardar algo/Antes de guardar nada/' "$copia/skills/conventions/setup.md"
roto="$(CLAUDE_PLUGIN_ROOT="$copia" bash "$copia/hooks/start.sh")"
[ -z "$roto" ]; ok $? "con el bloque roto el hook no inyecta nada (y release.sh lo detecta antes de publicar)"
( cd "$copia" && bash release.sh 9.9.9 >/dev/null 2>"$tmp/err" ); grep -q 'does not inject the instructions block' "$tmp/err"; ok $? "release.sh se niega a publicar con el bloque roto, sin pedir informe de revisión (2.0.0, camino ligero)"
( cd "$copia" && bash release.sh 9.9.9 --revisada x.md >/dev/null 2>"$tmp/err2" ); ! grep -q 'Falta la revisión de calidad' "$tmp/err2"; ok $? "y ya no pide la revisión de calidad: va en el pull request"
rm -rf "$tmp"
echo; if [ "$fallos" = 0 ]; then echo "Todo bien."; else echo "$fallos fallo(s)."; exit 1; fi
