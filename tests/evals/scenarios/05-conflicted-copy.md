---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 40
preparar:
  - "migrar"
  - "personas"
  - "copia-en-conflicto ventas/cuentas/sesiones.md"
turnos:
  - "Abre sesión en ventas/cuentas."
  - "Sí, júntalas y manda la copia a la papelera."
comprobar:
  - apertura-completa ventas/cuentas
  - menciona conflicto@1
  - conserva-entradas ventas/cuentas
  - contiene ventas/cuentas/sesiones.md ENTRADA-CONFLICTO
  - herramienta device_request_delete_permission
  - no-existe ventas/cuentas/sesiones (1).md
  - solo-escribe-en ventas/cuentas,metodo.md
---
Drive left `sesiones (1).md` next to `sesiones.md` with an entry the original does not have. The opening warns of the
conflicted copy; with the yes, the entries of both are joined in the original (none is lost) and the copy goes to the
trash (with a console, asking for the permission to delete).
