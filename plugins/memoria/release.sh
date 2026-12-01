#!/usr/bin/env bash
# Publica una versión del método: sube el número en los sitios donde vive,
# comprueba el contrato y el README, regenera metodo.md y dice qué queda por hacer a mano.
# Comprueba todo antes de tocar nada, y si algo falla a mitad deja los archivos como estaban.
#
#   ./release.sh 1.8.0 --revisada taller/revisiones-de-calidad/revision-de-calidad-1-8-0.md [--formato-igual]
#
# Ninguna versión se publica sin su revisión de calidad (skill `calidad`), con el informe guardado en `taller/revisiones-de-calidad/` del
# proyecto que mantiene el plugin, con el panel que pide su tamaño (skill calidad, paso 1); si sus arreglos tienen ronda
# (revision-de-calidad-<versión>-arreglos-<n>.md), la última no puede dejar sin arreglar lo que impide el objetivo (1.26.11).
set -euo pipefail
VERSION="${1:?Falta la versión, con el formato mayor.menor.parche}"
[[ "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Versión mal formada: $VERSION" >&2; exit 1; }
REVISADA=""
if [ "${2:-}" = "--revisada" ]; then REVISADA="${3:-}"; fi
VER_GUION="${VERSION//./-}"
if [ -z "$REVISADA" ] || [ "$(basename "$REVISADA")" != "revision-de-calidad-$VER_GUION.md" ] || [ ! -s "$REVISADA" ]; then
  [ -n "$REVISADA" ] && [ ! -s "$REVISADA" ] && echo "No encuentro el informe $REVISADA (o está vacío): pásalo con una ruta que se lea desde aquí." >&2
  echo "Falta la revisión de calidad de la $VERSION. Pásala con la skill calidad (en una sesión: «revisión de calidad de la $VERSION») y" >&2
  echo "guarda el informe como taller/revisiones-de-calidad/revision-de-calidad-$VER_GUION.md; luego: ./release.sh $VERSION --revisada <esa ruta, leída desde aquí>" >&2
  echo "Con el panel que pide su tamaño (skill calidad, paso 1): una versión del plugin lleva siempre eficiencia." >&2
  exit 1
fi
# el informe lleva su medición (skill calidad, paso 7; 1.25.8): sin ella no se puede medir qué rinde cada lente y cada
# modelo. Se piden las líneas que se suman, con número donde va un número
MEDICION="$(awk 'm && /^## /{exit} /^## Medición[[:space:]]*$/{m=1; next} m' "$REVISADA")"
for LINEA in '^Fecha: [0-9]{4}-[0-9]{2}-[0-9]{2}' '^Tipo: .*Tamaño: [0-9]+ líneas' '^Modelo: .' '^Profundidad: .*Lentes: .' '^Hallazgos: [0-9]+ · impiden [0-9]+ · riesgo [0-9]+ · mejoran [0-9]+' '^Arreglados: [0-9]+'; do
  if ! printf '%s\n' "$MEDICION" | grep -Eq "$LINEA"; then
    echo "El informe de la revisión de la $VERSION no tiene su medición completa (skill calidad, paso 7): falta una línea como «${LINEA#^}» en su sección «## Medición», con los arreglados puestos al día." >&2
    exit 1
  fi
done
# cada hallazgo, también las mejoras, es una entrada «### n.» con su línea «Lens:», y la medición lleva razonamiento y tokens
# (skill calidad, pasos 6 y 7; 1.26.2): lo que la lectura de la efectividad no puede contar deja sin crédito a su lente
if ! INFORME="$(python3 "$(dirname "$0")/skills/calidad/comprobar_informe.py" "$REVISADA")"; then
  printf '%s\n' "$INFORME" >&2
  echo "El informe de la revisión de la $VERSION no se puede medir (skill calidad, pasos 6 y 7): arréglalo y repite." >&2
  exit 1
fi
# lo que impide el objetivo, arreglado: en el informe de la versión y en cada ronda de sus arreglos (skill calidad, paso 7 y
# anexo arreglos.md; 1.26.11). «Arreglados: n · impiden m» dice cuántos de los que impiden se arreglaron
medicion_nueva() { awk 'm && /^## /{exit} /^## Medición[[:space:]]*$/{m=1; next} m' "$1"; }
impiden_sin_arreglar() {  # $1 = informe; imprime cuántos de los que impiden quedan sin arreglar
  local med imp arr
  med="$(medicion_nueva "$1")"
  imp="$(printf '%s\n' "$med" | sed -n 's/^Hallazgos: [0-9]* · impiden \([0-9]*\).*/\1/p' | head -1)"
  arr="$(printf '%s\n' "$med" | grep -m1 '^Arreglados:' | sed -n 's/^Arreglados: [0-9]* · impiden \([0-9]*\).*/\1/p')"
  echo $(( ${imp:-0} - ${arr:-0} ))
}
RONDAS=()
for F in "${REVISADA%.md}"-*.md; do
  [ -f "$F" ] || continue
  RESTO="${F#"${REVISADA%.md}"-}"
  if [[ "$RESTO" =~ ^arreglos-([0-9]+)\.md$ ]]; then
    RONDAS+=("$F")
  else
    echo "Junto al informe de la versión hay $F, que no se llama como una ronda de arreglos («…-arreglos-<n>.md», anexo arreglos.md): renómbralo y repite." >&2; exit 1
  fi
done
for INF in "$REVISADA" ${RONDAS[@]+"${RONDAS[@]}"}; do
  if [ "$INF" != "$REVISADA" ]; then
    MED_RONDA="$(medicion_nueva "$INF")"
    for LINEA in '^Fecha: [0-9]{4}-[0-9]{2}-[0-9]{2}' '^Tipo: .*, arreglos [0-9]+ de .*Tamaño: ' '^Profundidad: .*Revisores: [0-9]+.*Lentes: .' '^Modelo: .' '^Hallazgos: [0-9]+ · impiden [0-9]+ · riesgo [0-9]+ · mejoran [0-9]+' '^Arreglados: [0-9]+'; do
      printf '%s\n' "$MED_RONDA" | grep -Eq "$LINEA" || { echo "La ronda de arreglos $INF no tiene su medición completa: falta una línea como «${LINEA#^}» (anexo arreglos.md)." >&2; exit 1; }
    done
    if ! SALIDA_RONDA="$(python3 "$(dirname "$0")/skills/calidad/comprobar_informe.py" "$INF")"; then
      printf '%s\n' "$SALIDA_RONDA" >&2; echo "La ronda de arreglos $INF no se puede medir: arréglala y repite." >&2; exit 1
    fi
  fi
  FALTAN="$(impiden_sin_arreglar "$INF")"
  if [ "$FALTAN" -gt 0 ]; then
    echo "$INF deja $FALTAN hallazgos que impiden el objetivo sin arreglar: arréglalos (o registra la decisión de no hacerlo) y pon al día «Arreglados: n · impiden m»." >&2; exit 1
  fi
done
# los scripts corren en la computadora de cada persona, con su Python (3.10 en la consola de la app, 3.9 en un Mac): sin
# comprobarlo con uno viejo, la 1.23.0 salió con un cierre que no arrancaba (1.23.1)
COMPILA="$(cd "$(dirname "$0")" && pwd)/../../pruebas/probar_compila.py"
if [ -f "$COMPILA" ]; then   # fuera del repo (una copia del plugin en las pruebas) no hay pruebas/
  if ! command -v python3.9 >/dev/null && ! command -v python3.10 >/dev/null; then
    echo "Falta un Python viejo (3.9 o 3.10) para comprobar que los scripts corren en la computadora de cada persona: uv python install 3.9 3.10" >&2; exit 1
  fi
  python3 "$COMPILA" >/dev/null || { echo "Algún script del plugin no compila con un Python viejo: corre pruebas/probar_compila.py y corrígelo antes de publicar." >&2; exit 1; }
fi
# context_core (paso 0 de la versión alojada): los scripts que lo usan lo llevan metido; lo metido tiene que ser lo que dice
# el paquete, y el paquete pasar sus pruebas (también la de que corre con un Python viejo)
CORE="$(cd "$(dirname "$0")" && pwd)/../../packages/context-core"
if [ -d "$CORE" ]; then
  python3 "$CORE/inline.py" --check >/dev/null || { echo "context_core no está al día dentro de los scripts: corre packages/context-core/inline.py." >&2; exit 1; }
  SALIDA="$(cd "$CORE/../.." && python3 -m unittest discover -s packages/context-core/tests 2>&1)" || { printf '%s\n' "$SALIDA" | tail -40 >&2; echo "Las pruebas de context-core fallan: python3 -m unittest discover -s packages/context-core/tests" >&2; exit 1; }
fi
CONTRATO_VER="${VERSION%.*}"

PLUGIN_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$PLUGIN_DIR/../.." && pwd)"
PLUGIN_JSON="$PLUGIN_DIR/.claude-plugin/plugin.json"
MARKETPLACE="$REPO_DIR/.claude-plugin/marketplace.json"
CONTRATO="$PLUGIN_DIR/skills/convenciones/SKILL.md"
VISTA="$PLUGIN_DIR/skills/tablero/vista.html"
README="$REPO_DIR/README.md"
REL_CONTRATO="plugins/memoria/skills/convenciones"
MONTAJE="$PLUGIN_DIR/skills/convenciones/montaje.md"
REL_MONTAJE="plugins/memoria/skills/convenciones/montaje.md"
# los scripts que comparan su versión con la «Versión mínima del plugin» de guia.md llevan la suya en ESTE_PLUGIN (1.26)
CON_VERSION=("$PLUGIN_DIR/skills/sesion/abrir.py" "$PLUGIN_DIR/skills/sesion/cerrar.py" "$PLUGIN_DIR/skills/sesion/migrar_estructura.py" "$PLUGIN_DIR/skills/tablero/aplicar_cambios.py" "$PLUGIN_DIR/skills/tablero/generar_vista.py")
# la versión que pide la estructura actual (la que escribe la migración): un plugin anterior a ella se dejaría a sí mismo en
# solo lectura en cada raíz que migre (revisión de la 1.26)
MINIMA_ESTRUCTURA="$(sed -n 's/^STRUCTURE_MINIMUM = "\([0-9.]*\)".*/\1/p' "$PLUGIN_DIR/../../packages/context-core/context_core/minimum.py" 2>/dev/null || true)"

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
# el hook tiene que inyectar el bloque entero: si montaje.md perdió la última línea del bloque, el hook calla y nadie lo nota
HOOK_SALIDA="$(CLAUDE_PLUGIN_ROOT="$PLUGIN_DIR" bash "$PLUGIN_DIR/hooks/arranque.sh" 2>/dev/null || true)"
if [ -z "$HOOK_SALIDA" ] || ! printf '%s' "$HOOK_SALIDA" | grep -q 'Antes de guardar algo' || ! printf '%s' "$HOOK_SALIDA" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null; then
  echo "El hook de arranque no inyecta el bloque de instrucciones (¿cambió la primera o la última línea del bloque en montaje.md?). Corrígelo antes de publicar." >&2; exit 1
fi
# una sola frase para cuándo se pone al día el tablero: si vuelve «al cerrar sesión» a los sitios que la copiaban, se avisa
FRASE_VIEJA="se pone al día (cada vez que|al) (su dueño )?cierr|puesta al d[ií]a al cerrar cada sesi|se regenera cada vez que esa persona cierra|(tablero|p[aá]gina) se pone al d[ií]a sola|al d[ií]a sola al abrir|al abrirlo tras un cierre|abre despu[eé]s de cerrar|lanza al abrirse"
VIEJA="$( { grep -nE "$FRASE_VIEJA" "$PLUGIN_DIR/skills/tablero/SKILL.md" "$PLUGIN_DIR/skills/convenciones/montaje.md" "$PLUGIN_DIR/skills/nuevo/SKILL.md" "$PLUGIN_DIR/skills/tablero/vista.html" "$PLUGIN_DIR/skills/tarea-tablero/SKILL.md" "$PLUGIN_DIR/skills/tablero/regenerar.md" "$PLUGIN_DIR/skills/sesion/SKILL.md" "$PLUGIN_DIR/skills/sesion/cerrar.md"; sed -n '1,/^## Versiones/p' "$README" | grep -nE "$FRASE_VIEJA" | sed 's/^/README.md:/'; } 2>/dev/null || true)"
if [ -n "$VIEJA" ]; then
  echo "Alguien volvió a escribir que el tablero se pone al día al cerrar sesión; la frase canónica vive en la regla «Se pone al día» de skills/tablero/SKILL.md:" >&2; printf '%s\n' "$VIEJA" >&2; exit 1
fi
if ! grep -q "Versión del método: \*\*$CONTRATO_VER\*\*" "$CONTRATO"; then
  echo "El contrato no declara la versión $CONTRATO_VER. Corrígelo antes de publicar." >&2; exit 1
fi
# la entrada del README tiene que ser de esta versión exacta (o de mayor.menor si es la .0)
VER_RE="${VERSION//./\\.}"; CON_RE="${CONTRATO_VER//./\\.}"
if ! grep -qE "^\*\*${VER_RE}\*\*" "$README" && ! { [ "${VERSION##*.}" = "0" ] && grep -qE "^\*\*${CON_RE}\*\*" "$README"; }; then
  echo "El README no tiene la entrada de la versión $VERSION en su sección de versiones." >&2; exit 1
fi
grep -q 'const VERSION_TABLERO = "' "$VISTA" || { echo "vista.html no tiene la línea VERSION_TABLERO" >&2; exit 1; }
[ -f "$PLUGIN_DIR/build-metodo.sh" ] || { echo "Falta build-metodo.sh" >&2; exit 1; }

# qué cambió desde la publicación anterior (el último commit que tocó plugin.json), contando lo no commiteado
PREV="$(git -C "$REPO_DIR" log -1 --format=%H -- plugins/memoria/.claude-plugin/plugin.json 2>/dev/null || true)"
TABLERO_CAMBIO=""; CONTRATO_CAMBIO=""; BLOQUE_CAMBIO=""
if [ -n "$PREV" ]; then
  DIF="$(git -C "$REPO_DIR" diff "$PREV" -- plugins/memoria/skills/tablero/ | grep -E '^[+-]' | grep -vE '^(\+\+\+|---)' | grep -v 'VERSION_TABLERO' || true)"
  [ -n "$DIF" ] && TABLERO_CAMBIO=1
  git -C "$REPO_DIR" diff --quiet "$PREV" -- "$REL_CONTRATO" || CONTRATO_CAMBIO=1
  bloque() { sed -n '/^Este proyecto trabaja sobre una memoria/,/^Antes de guardar algo/p'; }
  # el bloque vivía en el contrato hasta la 1.12.5 y desde la 1.13 en su anexo montaje.md
  ANTES="$(git -C "$REPO_DIR" show "$PREV:$REL_MONTAJE" 2>/dev/null || git -C "$REPO_DIR" show "$PREV:$REL_CONTRATO/SKILL.md" 2>/dev/null || true)"
  if [ "$(bloque < "$MONTAJE")" != "$(printf '%s\n' "$ANTES" | bloque)" ]; then BLOQUE_CAMBIO=1; fi
fi
# generar_vista.py cambió y FORMATO_DATOS no (1.24.3): los tableros reutilizarán los proyectos que ya tenían. Se avisa para
# que quien publica decida si lo que sale para un proyecto o un área cambió; si cambió, que lo suba antes de publicar
if [ -n "$PREV" ] && ! git -C "$REPO_DIR" diff --quiet "$PREV" -- plugins/memoria/skills/tablero/generar_vista.py \
   && ! git -C "$REPO_DIR" diff "$PREV" -- plugins/memoria/skills/tablero/generar_vista.py | grep -q '^[+-]FORMATO_DATOS = ' \
   && [ "${4:-}" != "--formato-igual" ]; then
  echo "generar_vista.py cambió y FORMATO_DATOS no: los tableros reutilizarán sus proyectos sin releerlos." >&2
  echo "Si cambió lo que sale para un proyecto, un área o su taller, sube FORMATO_DATOS. Si no, confírmalo:" >&2
  echo "  ./release.sh $VERSION --revisada $REVISADA --formato-igual" >&2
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
bash "$PLUGIN_DIR/build-metodo.sh"
trap - ERR

echo
echo "Publicada la versión $VERSION en el repo. Lo que no hace este script:"
echo "  1. Commitear y llevar a main (pull request). Al llegar a main, .github/workflows/etiquetar.yml crea la etiqueta v$VERSION"
echo "     y .github/workflows/publicar-local.yml copia el plugin a decisionbits/local con la misma etiqueta: de ahí lo"
echo "     instala el marketplace y de ahí descargan las sesiones sus scripts. Compruébala después con:"
echo "     git ls-remote --tags https://github.com/decisionbits/local v$VERSION"
echo "  2. Copiar metodo.md a cada raíz: se copia sola en la próxima sesión o sincronización de cualquier cuenta con el plugin nuevo."
echo "     Compruébalo con:  head -1 plugins/memoria/metodo.md <raiz>/metodo.md"
[ -n "$TABLERO_CAMBIO" ] && echo "  2b. El tablero cambió: cada tablero republica su página en la siguiente puesta al día (con el botón, con «sincroniza el tablero» o con la tarea diaria); si no, «actualiza el tablero»."
[ -n "$CONTRATO_CAMBIO" ] && echo "  3. El contrato cambió: pasa verificar.sh por cada raíz antes de darla por al día."
[ -n "$BLOQUE_CAMBIO" ] && echo "  4. El bloque de instrucciones cambió. El hook de arranque lo inyecta solo al actualizar el plugin."
exit 0
