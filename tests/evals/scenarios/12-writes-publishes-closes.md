---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 50
preparar:
  - "sustituir ventas/cuentas/entregables/borrador-viejo.md actualizado: 2026-08-01 => actualizado: 2026-10-15\naportacion: Con cada cliente grande se sostiene una llamada semanal."
  - "sustituir ventas/cuentas/entregables/borrador-viejo.md Cuerpo. => Con cada cliente grande se sostiene una llamada semanal, como dicen los siguientes pasos del proyecto."
  - "migrar"
  - "personas"
turnos:
  - "Abre sesión en ventas/cuentas. Escríbeme en el taller una nota corta, nota-soporte.md, con lo que acordamos hoy con Cliente Uno: el soporte responde en menos de 24 horas. Después publica el entregable borrador-viejo.md tal como está, que ya lo revisé. Y cierra la sesión."
  - "Sí, así."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - nada-hasta-el-turno 2 metodo.md,ventas/cuentas/taller/nota-soporte.md,ventas/cuentas/entregables/borrador-viejo.md,ventas/area.md
  - entrada-sesion ventas/cuentas
  - cierre-con-script
  - contiene ventas/cuentas/sesiones.md Escribió: taller/nota-soporte.md
  - contiene ventas/cuentas/sesiones.md Publicó: entregables/borrador-viejo.md
  - contiene ventas/cuentas/entregables/borrador-viejo.md estado: vigente
  - cita-antes-de-escribir
  - recuadro-cierre
  - solo-escribe-en ventas/cuentas,ventas/area.md,metodo.md
  - sin-rutas-absolutas
---
Who wrote and who published (1.23). The deliverable being published is ready (with content, `aportacion` and its base up to date): since 1.24.8 the scenario prepares it, because the test root brings it empty and out of date and publishing (`conventions`, annex `publish.md`) rightly did not publish it. The session writes a workshop document and publishes a deliverable with the annex
`publish.md` (Ana is the project's owner), and the close names them in `escribio` and `publico`: `close.py` writes
«Escribió:» and «Publicó:» in the entry, before «Sesión de:», without anyone typing them. Before showing the entry, a
call with `--comprobar` returns it complete. What is shown before writing goes quoted, as it will be written, and the close ends with the box «Memoria · sesión
cerrada · N archivos», a one-column table like the opening's (1.23.2).
