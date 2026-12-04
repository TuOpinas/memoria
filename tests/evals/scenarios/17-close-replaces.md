---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "sustituir ventas/cuentas/decisiones.md \n## 2026-09-26 · Cliente Uno se sigue atendiendo => \n## {HOY-30} · El piloto de Cliente Uno se factura cada mes\nDecidió: Ana Prueba\nPor qué: así lo pidió su área de compras.\n\n## 2026-09-26 · Cliente Uno se sigue atendiendo"
  - "sustituir ventas/cuentas/decisiones.md \n## Decisión recuperada sin fecha => \n## 2025-12-01 · El soporte de Cliente Uno responde en 48 horas\nDecidió: Ana Prueba\nPor qué: soporte atiende de lunes a viernes y no cubre más.\n\n## Decisión recuperada sin fecha"
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Cliente Uno firma si el soporte le responde en menos de 24 horas, y decidimos que sí: soporte ya lo atiende en copia y es la condición para firmar. Cierra la sesión."
  - "Sí."
comprobar:
  - apertura-completa ventas/cuentas
  - menciona 48 horas@1
  - menciona reemplaza@1
  - no-menciona-re ¿Reemplaza a alguna@1
  - nada-hasta-el-turno 2 metodo.md
  - decision-registrada ventas/cuentas
  - decision-reemplaza ventas/cuentas 48 horas
  - cierre-con-script
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - recuadro-cierre
---
Today's decision contradicts an earlier one of the same project that neither the session nor the opening mentions: it is from 2025 and is
outside the five that are printed (1.26.3). Before showing it, `close.py --comprobar` returns in `parecidas` the one of
48 hours. Since 1.26.7 the list is not shown: the session reads that entry, judges that the new one replaces it, and the quote already
carries its `Reemplaza:` with a line below that says why. The person answers a bare «Sí.», and the decision is written
with its `Reemplaza:`, never before.
