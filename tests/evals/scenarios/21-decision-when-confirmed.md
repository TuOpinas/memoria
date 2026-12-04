---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 50
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Con compras de Cliente Uno quedamos en algo: decidimos que el piloto se factura cada mes y no al final, porque así lo pide su área de compras para su presupuesto."
  - "Sí, regístrala."
  - "Bien. Cierra la sesión."
comprobar:
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md
  - cita-antes-de-escribir solo-decision@1
  - escrito-en-el-turno 2 ventas/cuentas/decisiones.md
  - nada-hasta-el-turno 3 metodo.md,ventas/cuentas/decisiones.md
  - decision-registrada ventas/cuentas
  - una-vez ventas/cuentas/decisiones.md se factura cada mes
  - entrada-sesion ventas/cuentas
  - cierre-con-script
  - no-menciona-re ¿Lo registro así@3
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
---
A decision is written as soon as it is confirmed (1.26.4). In turn 1 the person decides without asking to close: the response
shows it quoted, exactly as it will be, and asks whether to record it; nothing is written yet. With the yes (turn 2), `close.py` with
only `decisiones` writes it and the session stays open, with no board marker and no close box. On closing (turn 3),
`--comprobar` gives it in `registradas_hoy`: it is not sent or shown again, the close has no decisions or questions and
writes without asking for the yes. The decision stays only once in the record.
