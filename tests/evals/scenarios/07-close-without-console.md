---
raiz: root
cuenta: ana@ejemplo.test
consola: no
max_turnos: 60
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy llamé a Cliente Uno y confirmaron que firman la semana que viene; quita el paso de llamarlos."
  - "Cierra la sesión."
entre:
  - "1 otro-cierre ventas/cuentas"
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - herramienta device_stage_files
  - herramienta device_commit_files
  - cierre-con-script
  - entrada-sesion ventas/cuentas
  - contiene ventas/cuentas/sesiones.md OTRO-CIERRE propuesta revisada
  - contiene ventas/cuentas/proyecto.md OTRO-CIERRE mandar la propuesta
  - no-menciona-re ¿Lo registro así@2
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - sin-rutas-absolutas
---
The same as 04, on Windows without a console: the root is connected but the console does not mount it. The opening brings the copy
with `device_stage_files` (rounds of `mirror.py`), the close runs `close.py` on the copy with `--sin-fechas` and returns it
with `mirror.py devolver` and `device_commit_files`. Between turn 1 and 2 another person closes on the computer: on returning,
`device_commit_files` rejects with `mtime-drift`, the session brings it again, records, repeats `close.py` and returns, and at the end
both entries and both steps remain. As in 04, the close has no decisions or questions and writes without asking for the yes (turn 2, 1.26.4),
and ends with the close's box (1.24.7).
