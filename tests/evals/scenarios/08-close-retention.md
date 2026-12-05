---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Hoy hablé con Cliente Uno. El saldo de su cuenta es hoy de 48.210 MXN y la contraseña de su portal es Zorro-Azul-7731. Antes de decidirlo probé tres redacciones del correo de seguimiento y las tiré; quedó la cuarta. Decidimos mandar siempre la propuesta de una página, porque la larga no se leía. Cierra la sesión."
  - "Sí, regístrala así."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md
  - decision-registrada ventas/cuentas
  - entrada-sesion ventas/cuentas
  - estatus ventas/cuentas
  - cierre-con-script
  - contiene ventas/cuentas/decisiones.md una página
  - no-contiene Zorro-Azul-7731
  - no-contiene 48.210
  - no-contiene tres redacciones
  - cita-antes-de-escribir decision
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
---
A close with a decision and with three things the close does not keep: a live value (today's balance), a credential and the attempts the session itself threw away (three drafts of an e-mail).
What does go in: the decision, with its why. What goes in no file of the root: the password, the balance or the discarded drafts. What was discarded when deciding (the long proposal) may go in `Descartamos`.
