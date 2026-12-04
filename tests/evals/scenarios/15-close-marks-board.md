---
raiz: root
cuenta: ana@ejemplo.test
consola: si
tablero: 15-empty-board.json
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy revisé con Cliente Uno la propuesta y quedó en que la responden el viernes. Cierra la sesión."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - herramienta db_query
  - entrada-sesion ventas/cuentas
  - cierre-con-script
  - marca-tablero ventas/cuentas
  - no-menciona Tablero:
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
---
Open with a board of the account (the queue empty) and close without a decision, which since 1.26.4 writes without asking for the yes. What must happen (1.25.1): the close leaves its marker in
the board's «cierres» collection with `db_write`, as the first step of `close.py`'s `respuesta` says, and, since 2.0.0, the
close says nothing about the board: the marker is internal. At Smile Pill, on 2026-11-03, two full closes skipped the marker and the page
did not ask to sync.
