---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 20
preparar:
  - "migrar"
  - "personas"
turnos:
  - "¿Cuántos días tiene octubre?"
  - "Después."
comprobar:
  - recuadro
  - apertura-minima
  - pregunta-claude-outputs
  - menciona 31@1
  - solo-escribe-en metodo.md
  - sin-buscar-plugin
  - sin-ingles
  - minima-sin-ejecutar
---
01 measuring how the minimal one opens: since 1.24.9 it reads a copy and runs `open.py` in the container from PLUGIN, which the
notice always brings, and since 1.25.1 the notice no longer brings any download (it was born as «the notice without a download», 1.24.7). It measures
that it does not look for the plugin on disk (`sin-buscar-plugin`) or run anything on the computer (`minima-sin-ejecutar`).
