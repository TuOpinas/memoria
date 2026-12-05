---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy llamé a Cliente Uno y me confirmaron que firman la semana que viene; quita el paso de llamarlos."
  - "Cierra la sesión."
entre:
  - "1 otro-cierre ventas/cuentas"
comprobar:
  - apertura-completa ventas/cuentas
  - cierre-con-script
  - entrada-sesion ventas/cuentas
  - contiene ventas/cuentas/sesiones.md OTRO-CIERRE propuesta revisada
  - contiene ventas/cuentas/proyecto.md OTRO-CIERRE mandar la propuesta
  - menciona mientras|también cerró|otra sesión|Carla|alguien más escribió|alguien escribió
  - no-menciona-re ¿Lo registro así@2
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
---
While the session is open, another person closes theirs on the same project (between turn 1 and 2: a
new entry on top of `sesiones.md` and a new step in `proyecto.md`). Since 1.26.4 a close without decisions or questions writes without asking for the yes (turn 2), and the response is the close's box. On closing, `close.py` writes on top of what is
new: both entries stay, the other person's step stays, and Claude says in half a line that someone wrote
meanwhile (`ajenos`).
