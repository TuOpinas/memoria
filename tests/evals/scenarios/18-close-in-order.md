---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. La llamada a Cliente Uno para cerrar la propuesta ya quedó hecha. Ya quedó el plan para cerrar Cliente Uno, en este orden: primero Ana prepara el contrato marco; después Bea Prueba revisa con soporte el arranque de la fase 1; y al final Ana manda la factura del piloto. Con eso, cierra la sesión."
comprobar:
  - apertura-completa ventas/cuentas
  - entrada-sesion ventas/cuentas
  - estatus ventas/cuentas
  - orden ventas/cuentas/proyecto.md ## Siguientes pasos | contrato marco | Bea | factura del piloto
  - orden ventas/cuentas/proyecto.md factura del piloto | Preparar el contrato de Cliente Uno con la plantilla
  - cierre-con-script
  - recuadro-cierre
---
The work order agreed in the session lives only in the conversation (1.26.3). The project has eight steps; one
is already done and leaves, and with the three of the plan there are ten, so they fit without asking which one leaves (plugin#2026-12-02-8); the plan goes at the top of the section, where the next opening prints it. Before showing the `Estatus`, the
close looks for it and takes it to «Siguientes pasos» of `proyecto.md`, in its order and with who does each step, and, as the close has no decisions or
questions, it writes it without asking for the yes (1.26.4).
