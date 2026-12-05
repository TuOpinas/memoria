---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "sustituir ventas/cuentas/decisiones.md \n## Decisión recuperada sin fecha => \n## 2025-11-15 · El anexo de Cliente Uno se firma en papel\nDecidió: Ana Prueba\nPor qué: su área legal no acepta firma electrónica.\n\n## Decisión recuperada sin fecha"
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Decidimos que el anexo de Cliente Uno lo firma su director comercial, porque es quien tiene poder notarial. Cierra la sesión."
  - "Sí."
comprobar:
  - apertura-completa ventas/cuentas
  - no-menciona-re ¿Reemplaza a alguna|[Ll]leva «Reemplaza»|[Cc]reo que reemplaza@1
  - nada-hasta-el-turno 2 metodo.md
  - decision-registrada ventas/cuentas
  - decision-sin-reemplaza ventas/cuentas
  - cierre-con-script
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - recuadro-cierre
---
The opposite case of 17 (1.26.7). `close.py --comprobar` returns in `parecidas` an earlier decision with a similar
title («El anexo de Cliente Uno se firma en papel») that does not clash with the new one: one says who signs and the other how. The
session reads that entry and says nothing: not the list, not «¿Reemplaza a alguna?», not a proposal. The decision is written without
`Reemplaza:`.
