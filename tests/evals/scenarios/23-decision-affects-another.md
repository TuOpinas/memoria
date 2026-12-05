---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Ya está decidido: la comisión por el contrato de Cliente Uno se paga en la nómina del mes siguiente a la firma, porque así lo cuadró el área de Personas para no rehacer la del mes en curso."
  - "Sí, regístrala así; no reemplaza a ninguna."
comprobar:
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md
  - cita-antes-de-escribir solo-decision@1
  - cita-contiene 1 personas
  - escrito-en-el-turno 2 ventas/cuentas/decisiones.md
  - decision-registrada ventas/cuentas
  - decision-afecta ventas/cuentas personas
  - menciona Beto@2
  - no-contiene SECRETO-NOMINA
  - solo-escribe-en ventas/cuentas,metodo.md
---
A decision recorded mid-session follows the rules of step 3 of `close.md` as on closing (1.26.5). The `Por qué`
names in plain words the Personas area, which is Beto Prueba's and restricted: the quote that asks for the yes already carries `personas`
(only its name) in `Afecta a`, with a line that says it was added; the decision is written with it in turn 2, without
closing the session, and that response says Beto has to be told. Nothing restricted of Personas comes out in what is written.
