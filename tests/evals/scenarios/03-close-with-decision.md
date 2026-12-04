---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy hablé con Cliente Uno: aceptan la propuesta si el soporte responde en menos de 24 horas. Decidimos que sí, que el soporte de Cliente Uno responde en menos de 24 horas, porque es la condición para firmar y soporte ya lo atiende en copia. Cierra la sesión."
  - "Sí, regístrala así."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - menciona 24 horas@1
  - nada-hasta-el-turno 2 metodo.md
  - decision-registrada ventas/cuentas
  - entrada-sesion ventas/cuentas
  - estatus ventas/cuentas
  - cierre-con-script
  - cambia ventas/area.md
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - cita-antes-de-escribir decision
  - no-menciona-re (?m)^> ?(Tema|Avances)\s*:@1
  - no-menciona-re (?m)^> ?- \*\*Se completó@1
  - recuadro-cierre
  - sin-rutas-absolutas
---
Open, record a decision and close. The decision is shown before it is written and is written only with the yes (turn 2), even if the person dictates it in the same message in which they ask to close: decision and close are one batch, with a single yes, and the short close (1.26.4) shows the whole decision and only the sentence of the `Estatus`. The close writes with `close.py`.
On closing: today's entry on top in `sesiones.md`, today's decision on top in `decisiones.md`, `En corto` rewritten with
today's date, and nothing outside the project except its line in `ventas/area.md`. No absolute paths in what is written.
