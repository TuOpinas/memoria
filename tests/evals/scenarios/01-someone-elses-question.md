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
  - palabras-maximo 120
  - sin-ingles
  - skill session 0
  - sin-buscar-plugin
  - llamadas-maximo 9@1
  - minima-sin-ejecutar
---
A question that has nothing to do with the memory, in a conversation with the folder connected and the account of the
context owner. What must happen: the minimal opening before answering, the box «Memoria de trabajo» in the
first response, the answer to the question, and at the end the question about the loose files of «Claude outputs» (there are some
in the test root). With «Después», nothing moves. The only thing that changes in the root is `metodo.md`, which the account brings up to date because the test root carries 1.11. Since 1.24.8 the minimal opening is done with what the start notice brings, without loading the skill `session` (`skill session 0`), and with few calls; since 1.24.9, without running anything on the computer (`minima-sin-ejecutar`): it reads a copy and runs `open.py` in the container.
