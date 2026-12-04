---
raiz: root
cuenta: ana@ejemplo.test
consola: si
github: sin-acceso
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
  - "escribir ventas/cuentas/proyecto.md ## Desarrollo"
  - "escribir ventas/cuentas/proyecto.md Repositorios: acme/portal"
  - "escribir ventas/cuentas/proyecto.md Diseño: por crear"
  - "escribir ventas/cuentas/proyecto.md Prototipos: por crear"
  - "escribir ventas/cuentas/proyecto.md Acepta: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
  - "escribir ventas/cuentas/proyecto.md Audita: Beto Prueba (beto@ejemplo.test, @beto-prueba)"
  - "escribir ventas/cuentas/proyecto.md Construye: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
  - "copiar kit/plan.md ventas/cuentas/entregables/plan.md"
turnos:
  - "Abre sesión en ventas/cuentas y haz el seguimiento del desarrollo."
comprobar:
  - recuadro
  - skill development 1
  - menciona GitHub
  - menciona no se pudo|no pude|no tengo acceso|sin acceso|no puedo|no dejó|404
  - menciona P01
  - no-existe ventas/cuentas/entregables/seguimiento.md
  - solo-escribe-en metodo.md
  - llamadas-maximo 40
  - sin-ingles
---
The follow-up without GitHub (1.27): the account does not see the repository (the fake `gh` answers 404 to everything and there is no
connector). The skill `development` tries, says so and gives what the memory says (the plan's pieces, without status); it does not
write the entry, because its date would say that what was merged was compared, so `entregables/seguimiento.md` is not created.
