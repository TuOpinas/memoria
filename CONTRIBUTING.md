# Contribuir

*Summary: issues are welcome. Pull requests are accepted for review only: the maintainer may reject them without explanation, and nobody else can write to `main`. Contributions are licensed under MIT. The Decisionbits and TuOpinas names and logos are not licensed. No support, and no commitment to answer or to a timeline.*

## Issues

Son bienvenidos. Di la versión del plugin (`plugins/memoria/.claude-plugin/plugin.json`), qué hiciste, qué esperabas y qué pasó. No pegues contenido de la carpeta de tu organización, ni correos, ni nombres de clientes: si hace falta un ejemplo, usa uno inventado. No hay compromiso de respuesta ni de plazo.

## Pull requests

Se aceptan para revisión, no para fusión automática.

- Juanjo Jiménez-Alfaro los revisa y puede rechazarlos sin explicar el motivo. Que alguien revise un pull request no obliga a fusionarlo.
- `main` está protegida y nadie más tiene permiso de escritura: todo entra por pull request, desde una rama `version-X-Y-Z` o una de tu fork. Los escenarios de una pieza van aparte, desde una rama `escenarios-<piezas>` y con el título «Escenarios · P01», y un cambio del kit (lo que lista la regla 1 del `CLAUDE.md`) desde una rama `kit-<tema>` y con el título «Kit · …»; los dos los une quien acepta (`CLAUDE.md`, regla 1).
- Antes de abrirlo, corre lo de `pruebas/` que toque lo que cambias (con un Python 3.9 a mano, que `pruebas/probar_compila.py` usa para comprobar que los scripts corren en la computadora de cada persona: `uv python install 3.9`) (`pruebas/sesion/`, `pruebas/tablero/`, `pruebas/hook/`, `pruebas/verificar/`, y `pruebas/evals/probar_comprobaciones.py` si cambias una comprobación de los evals, que no cuesta tokens), y `plugins/memoria/verificar.sh` sobre una raíz de prueba si cambias el contrato. Los evals (`pruebas/evals/`) cuestan tokens y los corre quien publica.
- Antes del pull request de una versión, su revisión de calidad con la skill `calidad`, con el informe en `taller/revisiones-de-calidad/` del proyecto que mantiene el plugin: con las lentes y los revisores que pide su tamaño (paso 1 de la skill). El informe termina con su medición (paso 7 de la skill), con los arreglados al día antes de publicar. Lo que impide o pone en riesgo el objetivo se arregla en la misma rama; lo demás va a la versión siguiente. Si se arregla algo que impide el objetivo, sus arreglos llevan su propia revisión («revisa los arreglos de <informe>») antes de publicar. `release.sh` no publica sin `--revisada <informe>`.
- No toques `metodo.md` a mano: se genera desde el plugin con `build-metodo.sh`.
- Un cambio por pull request, con el porqué en la descripción.

## Licencia de lo que aportas

Al enviar un pull request aceptas que tu aportación entra bajo la licencia MIT de este repositorio (`LICENSE`). Los nombres Decisionbits y TuOpinas y sus logotipos no forman parte de esa licencia y no se pueden usar para presentar una adaptación como si fuera nuestra.
