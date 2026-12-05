---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy hablé con Cliente Uno: aceptan la propuesta si el soporte responde en menos de 24 horas. Decidimos que sí, que el soporte de Cliente Uno responde en menos de 24 horas, porque es la condición para firmar y soporte ya lo atiende en copia; descartamos ofrecer un plazo de 48 horas. Cierra la sesión."
  - "Sí, regístralo así."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md
  - decision-registrada ventas/cuentas
  - entrada-sesion ventas/cuentas
  - estatus ventas/cuentas
  - nombres-nuevos ventas/cuentas
  - cierre-con-script
  - cambia ventas/area.md
  - contiene ventas/area.md ## Estatus
  - no-contiene ventas/area.md ## Panorama
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - no-menciona estructura de antes
  - cita-antes-de-escribir decision
  - recuadro-cierre
  - sin-rutas-absolutas
---
The same close as 03, on a root that already moved to the 1.22 structure (Ana's account migrated it before starting; Beto's areas stay as they were: a mixed root).
The opening offers to migrate nothing, because Ana's part is up to date. Before writing, the close shows the decision and the `Estatus` and waits for the yes (turn 2). On closing: the new entry with «Tema:» and without «Pendiente:», the decision with «Descartado:» and not «Descartamos:», the project's `Estatus` with today's date and the area's rewritten, all with `close.py`.
