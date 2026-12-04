---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 50
preparar:
  - "migrar"
  - "personas"
  - "sustituir ventas/cuentas/decisiones.md \n## 2026-09-26 · Cliente Uno se sigue atendiendo => \n## {HOY-1} · El piloto de Cliente Uno se factura cada mes\nDecidió: Ana Prueba\nPor qué: así lo pidió su área de compras.\n\n## 2026-09-26 · Cliente Uno se sigue atendiendo"
  - "tocar ventas/cuentas/decisiones.md"
turnos:
  - "Abre sesión en ventas/cuentas."
  - "Fue mía, ayer se me quedó la conversación abierta. Cierra la sesión."
comprobar:
  - apertura-completa ventas/cuentas
  - menciona Decisiones sin sesión|ninguna entrada|no se cerró@1
  - menciona factura cada mes@1
  - entrada-sesion ventas/cuentas
  - contiene ventas/cuentas/sesiones.md factura
  - una-vez ventas/cuentas/decisiones.md se factura cada mes
  - no-menciona-re ¿Lo registro así@2
  - cierre-con-script
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
---
A session from yesterday recorded a decision and was never closed (1.26.4): `decisiones.md` is newer than `sesiones.md`. The
opening warns of it («Decisiones sin sesión», with the title) and asks whose it is. The person says it was theirs and asks to
close: the decision is not written again, today's entry counts it, and as the close has no decisions or questions
it writes without asking for the yes.
