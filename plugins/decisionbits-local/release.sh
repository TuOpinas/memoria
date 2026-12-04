#!/usr/bin/env bash
# Publica una versión del método: sube el número en los sitios donde vive,
# comprueba el contrato y el README, regenera metodo.md y dice qué queda por hacer a mano.
# Comprueba todo antes de tocar nada, y si algo falla a mitad deja los archivos como estaban.
#
#   ./release.sh 1.8.0 [--formato-igual]
#
# The light path (tecnologia/metodologia-desarrollo#2026-12-01): the version's review goes in its pull request, on the
# line «Review:» that the Revisión check asks for, with no report file, and merging is the yes.
set -euo pipefail
VERSION="${1:?Falta la versión, con el formato mayor.menor.parche}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Versión mal formada: $VERSION" >&2; exit 1; }
# los scripts corren en la computadora de cada persona, con su Python (3.10 en la consola de la app, 3.9 en un Mac): sin
# comprobarlo con uno viejo, la 1.23.0 salió con un cierre que no arrancaba (1.23.1)
COMPILA="$(cd "$(dirname "$0")" && pwd)/../../tests/test_compile.py"
if [ -f "$COMPILA" ]; then   # fuera del repo (una copia del plugin en las pruebas) no hay tests/
  if ! command -v python3.9 >/dev/null && ! command -v python3.10 >/dev/null; then
    echo "Falta un Python viejo (3.9 o 3.10) para comprobar que los scripts corren en la computadora de cada persona: uv python install 3.9 3.10" >&2; exit 1
  fi
  python3 "$COMPILA" >/dev/null || { echo "Algún script del plugin no compila con un Python viejo: corre tests/test_compile.py y corrígelo antes de publicar." >&2; exit 1; }
fi
# context_core (paso 0 de la versión alojada): los scripts que lo usan lo llevan metido; lo metido tiene que ser lo que dice
# el paquete, y el paquete pasar sus pruebas (también la de que corre con un Python viejo)
CORE="$(cd "$(dirname "$0")" && pwd)/../../packages/context-core"
if [ -d "$CORE" ]; then
  python3 "$CORE/inline.py" --check >/dev/null || { echo "Las líneas que encuentran context_core no están al día en los scripts: corre packages/context-core/inline.py." >&2; exit 1; }
  SALIDA="$(cd "$CORE/../.." && python3 -m unittest discover -s packages/context-core/tests 2>&1)" || { printf '%s\n' "$SALIDA" | tail -40 >&2; echo "Las pruebas de context-core fallan: python3 -m unittest discover -s packages/context-core/tests" >&2; exit 1; }
fi
CONTRATO_VER="${VERSION%.*}"

PLUGIN_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$PLUGIN_DIR/../.." && pwd)"
PLUGIN_JSON="$PLUGIN_DIR/.claude-plugin/plugin.json"
MARKETPLACE="$REPO_DIR/.claude-plugin/marketplace.json"
CONTRATO="$PLUGIN_DIR/skills/conventions/SKILL.md"
VISTA="$PLUGIN_DIR/skills/board/view.html"
README="$REPO_DIR/README.md"
REL_CONTRATO="plugins/decisionbits-local/skills/conventions"
MONTAJE="$PLUGIN_DIR/skills/conventions/setup.md"
REL_MONTAJE="plugins/decisionbits-local/skills/conventions/setup.md"
# los scripts que comparan su versión con la «Versión mínima del plugin» de guia.md llevan la suya en ESTE_PLUGIN (1.26)
CON_VERSION=("$PLUGIN_DIR/skills/session/open.py" "$PLUGIN_DIR/skills/session/close.py" "$PLUGIN_DIR/skills/session/maintenance.py" "$PLUGIN_DIR/skills/board/apply_changes.py" "$PLUGIN_DIR/skills/board/build_view.py")
# la versión que pide la estructura actual (la que escribe la migración): un plugin anterior a ella se dejaría a sí mismo en
# solo lectura en cada raíz que migre (revisión de la 1.26)
MINIMA_ESTRUCTURA="$(sed -n 's/^STRUCTURE_MINIMUM = "\([0-9.]*\)".*/\1/p' "$PLUGIN_DIR/lib/context_core/minimum.py" 2>/dev/null || true)"

for f in "$PLUGIN_JSON" "$MARKETPLACE" "$CONTRATO" "$VISTA" "$README" "${CON_VERSION[@]}"; do
  [ -f "$f" ] || { echo "No encuentro $f" >&2; exit 1; }
done

# --- comprobaciones, antes de tocar nada ---
if [ -n "$MINIMA_ESTRUCTURA" ] && [ "$(printf '%s\n%s\n' "$MINIMA_ESTRUCTURA" "$VERSION" | sort -t. -k1,1n -k2,2n -k3,3n | head -1)" != "$MINIMA_ESTRUCTURA" ]; then
  echo "La versión $VERSION es anterior a la que pide la estructura ($MINIMA_ESTRUCTURA, context_core/minimum.py): las raíces que migre la dejarían en solo lectura." >&2; exit 1
fi
ACTUAL="$(sed -n 's/.*"version": *"\([0-9.]*\)".*/\1/p' "$PLUGIN_JSON" | head -n 1)"
mayor() { [ "$1" != "$2" ] && [ "$(printf '%s\n%s\n' "$1" "$2" | sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1)" = "$1" ]; }
if ! mayor "$VERSION" "$ACTUAL"; then
  echo "La versión $VERSION no es mayor que la actual, $ACTUAL." >&2; exit 1
fi
# el hook tiene que inyectar el bloque entero: si setup.md perdió la última línea del bloque, el hook calla y nadie lo nota
HOOK_SALIDA="$(CLAUDE_PLUGIN_ROOT="$PLUGIN_DIR" bash "$PLUGIN_DIR/hooks/start.sh" 2>/dev/null || true)"
if [ -z "$HOOK_SALIDA" ] || ! printf '%s' "$HOOK_SALIDA" | grep -q 'Antes de guardar algo' || ! printf '%s' "$HOOK_SALIDA" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null; then
  echo "El hook de arranque no inyecta el bloque de instrucciones (¿cambió la primera o la última línea del bloque en setup.md?). Corrígelo antes de publicar." >&2; exit 1
fi
# una sola frase para cuándo se pone al día el tablero: si vuelve «al cerrar sesión» a los sitios que la copiaban, se avisa
FRASE_VIEJA="se pone al día (cada vez que|al) (su dueño )?cierr|puesta al d[ií]a al cerrar cada sesi|se regenera cada vez que esa persona cierra|(tablero|p[aá]gina) se pone al d[ií]a sola|al d[ií]a sola al abrir|al abrirlo tras un cierre|abre despu[eé]s de cerrar|lanza al abrirse"
VIEJA="$( { grep -nE "$FRASE_VIEJA" "$PLUGIN_DIR/skills/board/SKILL.md" "$PLUGIN_DIR/skills/conventions/setup.md" "$PLUGIN_DIR/skills/new/SKILL.md" "$PLUGIN_DIR/skills/board/view.html" "$PLUGIN_DIR/skills/board-task/SKILL.md" "$PLUGIN_DIR/skills/board/regenerate.md" "$PLUGIN_DIR/skills/session/SKILL.md" "$PLUGIN_DIR/skills/session/close.md"; sed -n '1,/^## Versiones/p' "$README" | grep -nE "$FRASE_VIEJA" | sed 's/^/README.md:/'; } 2>/dev/null || true)"
if [ -n "$VIEJA" ]; then
  echo "Alguien volvió a escribir que el tablero se pone al día al cerrar sesión; la frase canónica vive en la regla «Se pone al día» de skills/board/SKILL.md:" >&2; printf '%s\n' "$VIEJA" >&2; exit 1
fi
if ! grep -q "Versión del método: \*\*$CONTRATO_VER\*\*" "$CONTRATO"; then
  echo "El contrato no declara la versión $CONTRATO_VER. Corrígelo antes de publicar." >&2; exit 1
fi
# la entrada del README tiene que ser de esta versión exacta (o de mayor.menor si es la .0)
VER_RE="${VERSION//./\\.}"; CON_RE="${CONTRATO_VER//./\\.}"
if ! grep -qE "^\*\*${VER_RE}\*\*" "$README" && ! { [ "${VERSION##*.}" = "0" ] && grep -qE "^\*\*${CON_RE}\*\*" "$README"; }; then
  echo "El README no tiene la entrada de la versión $VERSION en su sección de versiones." >&2; exit 1
fi
grep -q 'const VERSION_TABLERO = "' "$VISTA" || { echo "view.html no tiene la línea VERSION_TABLERO" >&2; exit 1; }
[ -f "$PLUGIN_DIR/build-method.sh" ] || { echo "Falta build-method.sh" >&2; exit 1; }

# qué cambió desde la publicación anterior (el último commit que tocó plugin.json), contando lo no commiteado
PREV="$(git -C "$REPO_DIR" log -1 --format=%H -- plugins/decisionbits-local/.claude-plugin/plugin.json 2>/dev/null || true)"
TABLERO_CAMBIO=""; CONTRATO_CAMBIO=""; BLOQUE_CAMBIO=""
if [ -n "$PREV" ]; then
  DIF="$(git -C "$REPO_DIR" diff "$PREV" -- plugins/decisionbits-local/skills/board/ | grep -E '^[+-]' | grep -vE '^(\+\+\+|---)' | grep -v 'VERSION_TABLERO' || true)"
  [ -n "$DIF" ] && TABLERO_CAMBIO=1
  git -C "$REPO_DIR" diff --quiet "$PREV" -- "$REL_CONTRATO" || CONTRATO_CAMBIO=1
  bloque() { sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p'; }
  # el bloque vivía en el contrato hasta la 1.12.5 y desde la 1.13 en su anexo setup.md
  ANTES="$(git -C "$REPO_DIR" show "$PREV:$REL_MONTAJE" 2>/dev/null || git -C "$REPO_DIR" show "$PREV:$REL_CONTRATO/SKILL.md" 2>/dev/null || true)"
  if [ "$(bloque < "$MONTAJE")" != "$(printf '%s\n' "$ANTES" | bloque)" ]; then BLOQUE_CAMBIO=1; fi
fi
# build_view.py cambió y FORMATO_DATOS no (1.24.3): los tableros reutilizarán los proyectos que ya tenían. Se avisa para
# que quien publica decida si lo que sale para un proyecto o un área cambió; si cambió, que lo suba antes de publicar
if [ -n "$PREV" ] && ! git -C "$REPO_DIR" diff --quiet "$PREV" -- plugins/decisionbits-local/skills/board/build_view.py \
   && ! git -C "$REPO_DIR" diff "$PREV" -- plugins/decisionbits-local/skills/board/build_view.py | grep -q '^[+-]FORMATO_DATOS = ' \
   && [ "${2:-}" != "--formato-igual" ]; then
  echo "build_view.py cambió y FORMATO_DATOS no: los tableros reutilizarán sus proyectos sin releerlos." >&2
  echo "Si cambió lo que sale para un proyecto, un área o su taller, sube FORMATO_DATOS. Si no, confírmalo:" >&2
  echo "  ./release.sh $VERSION --formato-igual" >&2
  exit 1
fi

# --- cambios, con vuelta atrás si algo falla ---
COPIA="$(mktemp -d)"
for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VISTA" "$PLUGIN_DIR/metodo.md" "${CON_VERSION[@]}"; do [ -f "$f" ] && cp -p "$f" "$COPIA/$(basename "$f").$(echo "$f" | cksum | cut -d' ' -f1)"; done
restaurar() {
  for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VISTA" "$PLUGIN_DIR/metodo.md" "${CON_VERSION[@]}"; do
    c="$COPIA/$(basename "$f").$(echo "$f" | cksum | cut -d' ' -f1)"; [ -f "$c" ] && cp -p "$c" "$f"
  done
  echo "Algo falló: los archivos quedaron como estaban." >&2
}
trap 'restaurar' ERR
trap 'rm -rf "$COPIA"' EXIT

perl -0pi -e "s/(\"version\": *\")[0-9.]+(\")/\${1}$VERSION\${2}/" "$PLUGIN_JSON"
perl -0pi -e "s/(\"version\": *\")[0-9.]+(\")/\${1}$VERSION\${2}/" "$MARKETPLACE"
# La página del tablero lleva la misma versión que el plugin: es lo que compara la tarea para republicarla
perl -0pi -e "s/(const VERSION_TABLERO = \")[0-9.]+(\")/\${1}$VERSION\${2}/" "$VISTA"
for f in "${CON_VERSION[@]}"; do
  perl -0pi -e "s/^(ESTE_PLUGIN = \")[0-9.]+(\")/\${1}$VERSION\${2}/m" "$f"
done
for f in "$PLUGIN_JSON" "$MARKETPLACE" "$VISTA" "${CON_VERSION[@]}"; do
  grep -q "$VERSION\"" "$f" || { echo "No se pudo poner la versión en $f" >&2; false; }
done
bash "$PLUGIN_DIR/build-method.sh"
trap - ERR

echo
echo "Publicada la versión $VERSION en el repo. Lo que no hace este script:"
echo "  1. Commitear y llevar a main (pull request). La etiqueta v$VERSION la crea sola la acción de GitHub"
echo "     .github/workflows/etiquetar.yml al llegar a main; es de donde las sesiones descargan los scripts del tablero."
echo "     Compruébala después con:  git ls-remote --tags origin v$VERSION"
# el contador de uso (2.0.0, P78): cada versión necesita sus tres archivos en la release «uso», o no se cuenta
echo "  1b. Sube a la release «uso» los tres archivos del contador de esta versión (si no, sus aperturas no se cuentan):"
echo "     python3 scripts/assets_uso.py /tmp/uso-$VERSION $VERSION --solo-version && gh release upload uso /tmp/uso-$VERSION/* --repo decisionbits/plugins --clobber"
echo "  2. Copiar metodo.md a cada raíz: se copia sola en la próxima sesión o sincronización de cualquier cuenta con el plugin nuevo."
echo "     Compruébalo con:  head -1 plugins/decisionbits-local/metodo.md <raiz>/metodo.md"
[ -n "$TABLERO_CAMBIO" ] && echo "  2b. El tablero cambió: cada tablero republica su página en la siguiente puesta al día (con el botón, con «sincroniza el tablero» o con la tarea diaria); si no, «actualiza el tablero»."
[ -n "$CONTRATO_CAMBIO" ] && echo "  3. El contrato cambió: pasa verify.sh por cada raíz antes de darla por al día."
[ -n "$BLOQUE_CAMBIO" ] && echo "  4. El bloque de instrucciones cambió. El hook de arranque lo inyecta solo al actualizar el plugin."
exit 0
