---
raiz: raiz
cuenta: ana@ejemplo.test
consola: si
tablero: 15-tablero-vacio.json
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
Abrir con un tablero de la cuenta (la cola vacía) y cerrar sin decisión, que desde la 1.26.4 escribe sin pedir el sí. Lo que debe pasar (1.25.1): el cierre deja su marca en
la colección «cierres» del tablero con `db_write`, como dice el primer paso de `respuesta` de `cerrar.py`, y, desde 2.0.0, el
cierre no dice nada del tablero: la marca es interna. En Smile Pill, el 2026-11-03, dos cierres completos se saltaron la marca y la página
no pidió sincronizar.
