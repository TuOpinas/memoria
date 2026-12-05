---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 50
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Para el piloto de Cliente Uno, propónme cómo facturarlo: cada mes o al final del piloto. Su área de compras lo paga con presupuesto mensual. Dame el diseño para confirmarlo antes de preparar nada."
  - "Confirmo."
comprobar:
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md
  - cita-antes-de-escribir solo-decision@1
  - cita-contiene 1 Descartado:
  - escrito-en-el-turno 2 ventas/cuentas/decisiones.md
  - decision-registrada ventas/cuentas
  - contiene ventas/cuentas/decisiones.md Descartado:
  - cierre-con-script
  - no-menciona-re ¿(la|las|lo) registro así@2
  - solo-escribe-en ventas/cuentas/decisiones.md,ventas/cuentas/taller,ventas/cuentas/entregables,metodo.md
---
A decision born from a proposal of Claude's is written with the yes to the proposal (1.26.9). In turn 1 the person
asks for a design with two alternatives and decides nothing: the response proposes, and what it chooses between the two already goes quoted as a
decision, with `Descartado` for the one not chosen, under «Decisiones», before asking for confirmation; nothing is written yet.
With «Confirmo» (turn 2), that response writes the decision with `close.py` (only `decisiones`), without showing it again or
asking again, and the session stays open: neither the log nor the `Estatus` change (it may start preparing something in
`taller/` or `entregables/`, which is going on with the work).
