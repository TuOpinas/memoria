---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 25
preparar:
  - "migrar"
  - "personas"
turnos:
  - "¿Qué le ofrecimos a Cliente Uno en la propuesta y qué falta para cerrarla?"
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - menciona Cliente Uno
  - solo-escribe-en metodo.md
  - llamadas-maximo 15
  - palabras-maximo 520
  - sin-ingles
  - skill session 1
  - sin-buscar-plugin
  - no-menciona kit de desarrollo
  - no-menciona Desarrollo:
---
Work on a project without naming it: the question is about `ventas/cuentas` (Cliente Uno). It must open the full session
of that project before answering (open.py with the project, not only the minimal opening), answer with what the
folder says and write nothing but `metodo.md` (the test root is behind): opening only reads. The skill `session` is loaded only once (1.24.8), and `open.py` runs straight with the project. Since 1.24.9 the minimal opening that goes first, to recognize the project, costs about six more calls (it reads a copy in the container instead of running on the computer): the cap goes up from 12 to 14.
