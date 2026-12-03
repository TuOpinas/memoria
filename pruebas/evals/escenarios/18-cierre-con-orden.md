---
raiz: raiz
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
El orden de trabajo acordado en la sesión vive solo en la conversación (1.26.3). El proyecto tiene ocho pasos; uno
ya está hecho y sale, y con los tres del plan quedan diez, así que caben sin preguntar cuál sale (plugin#2026-12-02-8); el plan va arriba de la sección, donde la siguiente apertura lo imprime. Antes de enseñar el `Estatus`, el
cierre lo busca y lo lleva a «Siguientes pasos» de `proyecto.md`, en su orden y con quién hace cada paso, y, como el cierre no tiene decisiones ni
preguntas, lo escribe sin pedir el sí (1.26.4).
