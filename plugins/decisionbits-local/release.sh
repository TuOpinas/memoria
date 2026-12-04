#!/usr/bin/env bash
# Publishes a version of the method: raises the number in the places where it lives,
# checks the contract and the version's entry in CHANGELOG.md, regenerates metodo.md and says what is left to do by hand.
# It checks everything before touching anything, and if something fails halfway it leaves the files as they were.
#
#   ./release.sh 1.8.0 [--formato-igual]
#
# The light path (tecnologia/metodologia-desarrollo#2026-12-01): the version's review goes in its pull request, on the
# line «Review:» that the Revisión check asks for, with no report file, and merging is the yes.
set -euo pipefail
VERSION="${1:?The version is missing, as major.minor.patch}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Malformed version: $VERSION" >&2; exit 1; }
# the scripts run on each person's computer, with its Python (3.10 in the app's console, 3.9 on a Mac): without
# checking it with an old one, 1.23.0 went out with a close that did not start (1.23.1)
COMPILE="$(cd "$(dirname "$0")" && pwd)/../../tests/test_compile.py"
if [ -f "$COMPILE" ]; then   # outside the repo (a copy of the plugin in the tests) there is no tests/
  if ! command -v python3.9 >/dev/null && ! command -v python3.10 >/dev/null; then
    echo "An old Python (3.9 or 3.10) is missing to check that the scripts run on each person's computer: uv python install 3.9 3.10" >&2; exit 1
  fi
  python3 "$COMPILE" >/dev/null || { echo "Some script of the plugin does not compile with an old Python: run tests/test_compile.py and fix it before publishing." >&2; exit 1; }
fi
# context_core (step 0 of the hosted version): the scripts that use it carry it inlined; what is inlined has to be what the
# package says, and the package has to pass its tests (also the one that it runs with an old Python)
CORE="$(cd "$(dirname "$0")" && pwd)/../../packages/context-core"
if [ -d "$CORE" ]; then
  python3 "$CORE/inline.py" --check >/dev/null || { echo "The lines that find context_core are not up to date in the scripts: run packages/context-core/inline.py." >&2; exit 1; }
  OUTPUT="$(cd "$CORE/../.." && python3 -m unittest discover -s packages/context-core/tests 2>&1)" || { printf '%s\n' "$OUTPUT" | tail -40 >&2; echo "The tests of context-core fail: python3 -m unittest discover -s packages/context-core/tests" >&2; exit 1; }
fi
CONTRACT_VER="${VERSION%.*}"

PLUGIN_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$PLUGIN_DIR/../.." && pwd)"
PLUGIN_JSON="$PLUGIN_DIR/.claude-plugin/plugin.json"
MARKETPLACE="$REPO_DIR/.claude-plugin/marketplace.json"
CONTRACT="$PLUGIN_DIR/skills/conventions/SKILL.md"
VIEW="$PLUGIN_DIR/skills/board/view.html"
README="$REPO_DIR/README.md"
CHANGELOG="$REPO_DIR/CHANGELOG.md"
REL_CONTRACT="plugins/decisionbits-local/skills/conventions"
SETUP="$PLUGIN_DIR/skills/conventions/setup.md"
REL_SETUP="plugins/decisionbits-local/skills/conventions/setup.md"
# the scripts that compare their version with the «Versión mínima del plugin» of guia.md carry theirs in ESTE_PLUGIN (1.26)
WITH_VERSION=("$PLUGIN_DIR/skills/session/open.py" "$PLUGIN_DIR/skills/session/close.py" "$PLUGIN_DIR/skills/session/maintenance.py" "$PLUGIN_DIR/skills/board/apply_changes.py" "$PLUGIN_DIR/skills/board/build_view.py")
# the version the current structure requires (the one the migration writes): a plugin older than it would leave itself
# read-only in every root it migrates (review of 1.26)
MIN_STRUCTURE_VERSION="$(sed -n 's/^STRUCTURE_MINIMUM = "\([0-9.]*\)".*/\1/p' "$PLUGIN_DIR/lib/context_core/minimum.py" 2>/dev/null || true)"

for f in "$PLUGIN_JSON" "$MARKETPLACE" "$CONTRACT" "$VIEW" "$README" "$CHANGELOG" "${WITH_VERSION[@]}"; do
  [ -f "$f" ] || { echo "$f not found" >&2; exit 1; }
done

# --- checks, before touching anything ---
if [ -n "$MIN_STRUCTURE_VERSION" ] && [ "$(printf '%s\n%s\n' "$MIN_STRUCTURE_VERSION" "$VERSION" | sort -t. -k1,1n -k2,2n -k3,3n | head -1)" != "$MIN_STRUCTURE_VERSION" ]; then
  echo "Version $VERSION is older than the one the structure requires ($MIN_STRUCTURE_VERSION, context_core/minimum.py): the roots it migrates would leave it read-only." >&2; exit 1
fi
CURRENT="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$PLUGIN_JSON" | head -n 1)"
newer() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1)" = "$1" ]; }
if ! newer "$VERSION" "$CURRENT"; then
  echo "Version $VERSION is not greater than the current one, $CURRENT." >&2; exit 1
fi
# the hook has to inject the whole block: if setup.md lost the block's last line, the hook stays silent and nobody notices
HOOK_OUTPUT="$(CLAUDE_PLUGIN_ROOT="$PLUGIN_DIR" bash "$PLUGIN_DIR/hooks/start.sh" 2>/dev/null || true)"
if [ -z "$HOOK_OUTPUT" ] || ! printf '%s' "$HOOK_OUTPUT" | grep -q 'Antes de guardar algo' || ! printf '%s' "$HOOK_OUTPUT" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null; then
  echo "The start hook does not inject the instructions block (did the block's first or last line change in setup.md?). Fix it before publishing." >&2; exit 1
fi
# a single sentence for when the board is updated: if «al cerrar sesión» comes back to the places that copied it, it warns
OLD_PHRASE="se pone al día (cada vez que|al) (su dueño )?cierr|puesta al d[ií]a al cerrar cada sesi|se regenera cada vez que esa persona cierra|(tablero|p[aá]gina) se pone al d[ií]a sola|al d[ií]a sola al abrir|al abrirlo tras un cierre|abre despu[eé]s de cerrar|lanza al abrirse|(is|gets) (brought )?up to date (each time|every time|when) [^.]{0,40}clos|updated (each time|every time|when) [^.]{0,40}clos|(board|page) (is brought up to date|updates) (by )?itself|up to date by itself"
OLD_FOUND="$( { grep -nE "$OLD_PHRASE" "$PLUGIN_DIR/skills/board/SKILL.md" "$PLUGIN_DIR/skills/conventions/setup.md" "$PLUGIN_DIR/skills/new/SKILL.md" "$PLUGIN_DIR/skills/board/view.html" "$PLUGIN_DIR/skills/board-task/SKILL.md" "$PLUGIN_DIR/skills/board/regenerate.md" "$PLUGIN_DIR/skills/session/SKILL.md" "$PLUGIN_DIR/skills/session/close.md"; grep -nE "$OLD_PHRASE" "$README" | sed 's/^/README.md:/'; } 2>/dev/null || true)"
if [ -n "$OLD_FOUND" ]; then
  echo "Someone wrote again that the board is updated when a session closes; the canonical sentence lives in the rule «It is brought up to date when whoever set it up asks» («Se pone al día cuando quien lo montó lo pide») of skills/board/SKILL.md:" >&2; printf '%s\n' "$OLD_FOUND" >&2; exit 1
fi
if ! grep -q "Versión del método: \*\*$CONTRACT_VER\*\*" "$CONTRACT"; then
  echo "The contract does not declare version $CONTRACT_VER. Fix it before publishing." >&2; exit 1
fi
# the CHANGELOG entry has to be of this exact version (or of major.minor if it is the .0); until 1.32.5 it was in the README
VER_RE="${VERSION//./\\.}"; CONTRACT_RE="${CONTRACT_VER//./\\.}"
if ! grep -qE "^\*\*${VER_RE}\*\*" "$CHANGELOG" && ! { [ "${VERSION##*.}" = "0" ] && grep -qE "^\*\*${CONTRACT_RE}\*\*" "$CHANGELOG"; }; then
  echo "CHANGELOG.md has no entry for version $VERSION." >&2; exit 1
fi
grep -q 'const VERSION_TABLERO = "' "$VIEW" || { echo "view.html has no VERSION_TABLERO line" >&2; exit 1; }
[ -f "$PLUGIN_DIR/build-method.sh" ] || { echo "build-method.sh is missing" >&2; exit 1; }

# what changed since the previous release (the last commit that touched plugin.json), counting what is not committed
PREV="$(git -C "$REPO_DIR" log -1 --format=%H -- plugins/decisionbits-local/.claude-plugin/plugin.json 2>/dev/null || true)"
BOARD_CHANGED=""; CONTRACT_CHANGED=""; BLOCK_CHANGED=""
if [ -n "$PREV" ]; then
  DIFF="$(git -C "$REPO_DIR" diff "$PREV" -- plugins/decisionbits-local/skills/board/ | grep -E '^[+-]' | grep -vE '^(\+\+\+|---)' | grep -v 'VERSION_TABLERO' || true)"
  [ -n "$DIFF" ] && BOARD_CHANGED=1
  git -C "$REPO_DIR" diff --quiet "$PREV" -- "$REL_CONTRACT" || CONTRACT_CHANGED=1
  block() { sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p'; }
  # the block lived in the contract until 1.12.5 and since 1.13 in its annex setup.md
  BEFORE="$(git -C "$REPO_DIR" show "$PREV:$REL_SETUP" 2>/dev/null || git -C "$REPO_DIR" show "$PREV:$REL_CONTRACT/SKILL.md" 2>/dev/null || true)"
  if [ "$(block < "$SETUP")" != "$(printf '%s\n' "$BEFORE" | block)" ]; then BLOCK_CHANGED=1; fi
fi
# build_view.py changed and FORMATO_DATOS did not (1.24.3): the boards will reuse the projects they already had. It warns so
# that whoever publishes decides whether what comes out for a project or an area changed; if it did, they raise it before publishing
if [ -n "$PREV" ] && ! git -C "$REPO_DIR" diff --quiet "$PREV" -- plugins/decisionbits-local/skills/board/build_view.py \
   && ! git -C "$REPO_DIR" diff "$PREV" -- plugins/decisionbits-local/skills/board/build_view.py | grep -q '^[+-]FORMATO_DATOS = ' \
   && [ "${2:-}" != "--formato-igual" ]; then
  echo "build_view.py changed and FORMATO_DATOS did not: the boards will reuse their projects without reading them again." >&2
  echo "If what comes out for a project, an area or its workshop changed, raise FORMATO_DATOS. If not, confirm it:" >&2
  echo "  ./release.sh $VERSION --formato-igual" >&2
  exit 1
fi

# --- changes, rolled back if something fails ---
BACKUP="$(mktemp -d)"
for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VIEW" "$PLUGIN_DIR/metodo.md" "${WITH_VERSION[@]}"; do [ -f "$f" ] && cp -p "$f" "$BACKUP/$(basename "$f").$(echo "$f" | cksum | cut -d' ' -f1)"; done
restore() {
  for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VIEW" "$PLUGIN_DIR/metodo.md" "${WITH_VERSION[@]}"; do
    c="$BACKUP/$(basename "$f").$(echo "$f" | cksum | cut -d' ' -f1)"; [ -f "$c" ] && cp -p "$c" "$f"
  done
  echo "Something failed: the files were left as they were." >&2
}
trap 'restore' ERR
trap 'rm -rf "$BACKUP"' EXIT

perl -0pi -e "s/(\"version\": *\")[0-9.]+(\")/\${1}$VERSION\${2}/" "$PLUGIN_JSON"
perl -0pi -e "s/(\"version\": *\")[0-9.]+(\")/\${1}$VERSION\${2}/" "$MARKETPLACE"
# The board page carries the same version as the plugin: it is what the task compares to republish it
perl -0pi -e "s/(const VERSION_TABLERO = \")[0-9.]+(\")/\${1}$VERSION\${2}/" "$VIEW"
for f in "${WITH_VERSION[@]}"; do
  perl -0pi -e "s/^(ESTE_PLUGIN = \")[0-9.]+(\")/\${1}$VERSION\${2}/m" "$f"
done
for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VIEW" "${WITH_VERSION[@]}"; do
  grep -q "$VERSION\"" "$f" || { echo "Could not set the version in $f" >&2; false; }
done
bash "$PLUGIN_DIR/build-method.sh"
trap - ERR

echo
echo "Version $VERSION published in the repo. What this script does not do:"
echo "  1. Commit and take it to main (pull request). The tag v$VERSION is created by the GitHub action"
echo "     .github/workflows/etiquetar.yml on reaching main; it is where the sessions download the board's scripts from."
echo "     Check it afterwards with:  git ls-remote --tags origin v$VERSION"
# the usage counter (2.0.0, P78): each version needs its three files in the «uso» release, or it is not counted
echo "  1b. Upload to the «uso» release the three files of this version's counter (otherwise its openings are not counted):"
echo "     python3 scripts/usage_assets.py /tmp/uso-$VERSION $VERSION --solo-version && gh release upload uso /tmp/uso-$VERSION/* --repo decisionbits/plugins --clobber"
echo "  2. Copy metodo.md to each root: it is copied by itself at the next session or sync of any account with the new plugin."
echo "     Check it with:  head -1 plugins/decisionbits-local/metodo.md <root>/metodo.md"
[ -n "$BOARD_CHANGED" ] && echo "  2b. The board changed: each board republishes its page at its next update (with the button, with «sincroniza el tablero» or with the daily task); otherwise, «actualiza el tablero»."
[ -n "$CONTRACT_CHANGED" ] && echo "  3. The contract changed: run verify.sh on each root before taking it as up to date."
[ -n "$BLOCK_CHANGED" ] && echo "  4. The instructions block changed. The start hook injects it by itself when the plugin is updated."
exit 0
