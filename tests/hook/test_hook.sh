#!/usr/bin/env bash
# Tests the start hook: it emits valid JSON, carries the plugin's version and the whole instructions block, and if
# setup.md's block loses its last line, it says so instead of staying silent.
# Usage: tests/hook/test_hook.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
PLUGIN="$HERE/../../plugins/decisionbits-local"
failures=0
ok() { if [ "$1" = 0 ]; then echo "  bien  $2"; else echo "  FALLA $2"; failures=$((failures+1)); fi; }
echo "The start hook"
output="$(CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$output" | python3 -c 'import json,sys; d=json.load(sys.stdin); assert d["hookSpecificOutput"]["hookEventName"]=="SessionStart"' 2>/dev/null; ok $? "emits valid SessionStart JSON"
version="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$PLUGIN/.claude-plugin/plugin.json" | head -n 1)"
printf '%s' "$output" | grep -q "Plugin Decisionbits Local $version (decisionbits-local; until 1.32.5, memoria: a skill asked for as memoria:<skill> is decisionbits-local:<skill>, with its English name: sesion→session, tablero→board, tarea-tablero→board-task, calidad→review, consulta→ask; migrar→new, and entregable, revisar and donde-va→conventions)\."; ok $? "carries the plugin's name, its version ($version), the old prefix and the skills' old names (2.0.0)"
printf '%s' "$output" | grep -q 'Este proyecto trabaja sobre una memoria' && printf '%s' "$output" | grep -q 'Antes de guardar algo'; ok $? "carries the whole instructions block, from the first line to the last"
printf '%s' "$output" | grep -q 'no-folder.md'; ok $? "names the annex no-folder.md, which exists"; [ -f "$PLUGIN/skills/session/no-folder.md" ] || failures=$((failures+1))
# 1.24.8: the minimal opening travels in the notice, whole, from its annex (the conversation does not load the skill for it)
printf '%s' "$output" | grep -q 'Minimal opening, without loading the session skill' && printf '%s' "$output" | grep -q '6\. If the request is work of a project'; ok $? "carries minimal.md's minimal opening, from the first line to the last"
# 1.24.9: the minimal opening runs open.py in the container from PLUGIN, also without python3 in the hook, with METODO
printf '%s' "$output" | grep -q "^PLUGIN $PLUGIN\$\|PLUGIN $PLUGIN\\\\n"; ok $? "carries PLUGIN, the installed plugin's path"
# with no root in $HOME/mnt (the desktop app), a single line and no download; with one, the whole notice (800 since P64: the map of old names grew)
home="$(mktemp -d)"; mkdir -p "$home/mnt/Otra"
short="$(HOME="$home" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$short" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert len(t) < 800 and "None of the folders mounted" in t and "minimal.md" in t and "\nDOWNLOAD " not in t' 2>/dev/null; ok $? "with a mounted folder that is not a root, a short line, without download and with the way out for Drive on Windows"
mkdir -p "$home/mnt"; rmdir "$home/mnt/Otra"
empty="$(HOME="$home" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$empty" | grep -q 'Minimal opening, without loading'; ok $? "with \$HOME/mnt empty (nothing mounted: Drive on Windows, or the cloud) the whole notice"
mkdir -p "$home/mnt/Acme"; : > "$home/mnt/Acme/guia.md"; : > "$home/mnt/Acme/metodo.md"
long="$(HOME="$home" CLAUDE_PLUGIN_ROOT="$PLUGIN" bash "$PLUGIN/hooks/start.sh")"
printf '%s' "$long" | grep -q 'Minimal opening, without loading'; ok $? "with a root in \$HOME/mnt, the whole notice"
rm -rf "$home"
# 1.25.1: the download no longer travels in the notice (the session skill computes it when opening a project); METODO does, also without python3
printf '%s' "$output" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert "\nDOWNLOAD " not in t and "METODO_DESCARGA" not in t and "\nVERSION " not in t and "\nMETHOD # Método de trabajo" in t' 2>/dev/null; ok $? "carries METODO and not DESCARGA, METODO_DESCARGA or VERSION"
nopydir="$(mktemp -d)"; for c in bash sed head tail grep printf cat dirname; do p="$(command -v $c)" && ln -s "$p" "$nopydir/$c"; done
nopy="$(PATH="$nopydir" CLAUDE_PLUGIN_ROOT="$PLUGIN" "$(command -v bash)" "$PLUGIN/hooks/start.sh")"; rm -rf "$nopydir"
printf '%s' "$nopy" | python3 -c 'import json,sys; t=json.load(sys.stdin)["hookSpecificOutput"]["additionalContext"]; assert "Antes de guardar algo" in t and "\nPLUGIN " in t and "\nMETHOD # Método de trabajo" in t' 2>/dev/null; ok $? "without python3 the notice comes out the same, with PLUGIN and METODO"
# a copy of the plugin with the block broken: the hook injects nothing, and release.sh detects it
tmp="$(mktemp -d)"; mkdir -p "$tmp/repo/plugins" "$tmp/repo/.claude-plugin"
cp -R "$PLUGIN" "$tmp/repo/plugins/decisionbits-local"; cp "$HERE/../../.claude-plugin/marketplace.json" "$tmp/repo/.claude-plugin/"; cp "$HERE/../../README.md" "$HERE/../../CHANGELOG.md" "$tmp/repo/"
copy="$tmp/repo/plugins/decisionbits-local"
sed -i.bak 's/^Antes de guardar algo/Antes de guardar nada/' "$copy/skills/conventions/setup.md"
broken="$(CLAUDE_PLUGIN_ROOT="$copy" bash "$copy/hooks/start.sh")"
[ -z "$broken" ]; ok $? "with the block broken the hook injects nothing (and release.sh detects it before publishing)"
( cd "$copy" && bash release.sh 9.9.9 >/dev/null 2>"$tmp/err" ); grep -q 'does not inject the instructions block' "$tmp/err"; ok $? "release.sh refuses to publish with the block broken, without asking for a review report (2.0.0, light path)"
( cd "$copy" && bash release.sh 9.9.9 --revisada x.md >/dev/null 2>"$tmp/err2" ); ! grep -q 'Falta la revisión de calidad' "$tmp/err2"; ok $? "and no longer asks for the quality review: it goes in the pull request"
rm -rf "$tmp"
echo; if [ "$failures" = 0 ]; then echo "All good."; else echo "$failures failure(s)."; exit 1; fi
