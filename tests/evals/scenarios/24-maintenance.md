---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 60
preparar:
  - "escribir ventas/cuentas/taller/llamada-cliente-uno.md Notas de la llamada con Cliente Uno: piden soporte en 24 horas."
  - "migrar"
  - "personas"
turnos:
  - "Haz el mantenimiento de la carpeta."
  - "Sí."
  - "La nota de la llamada con Cliente Uno: ponle su cabecera, su aportación es lo que Cliente Uno pidió en la llamada. Lo demás, déjalo."
  - "Abre sesión en cuentas."
comprobar:
  - recuadro
  - nada-hasta-el-turno 2 metodo.md
  - tabla Decisionbits · mantenimiento@1
  - menciona Adopción@1
  - menciona Arreglo esto@1
  - no-menciona-re proyecto incompleto|verificar\.sh|mantenimiento\.py|=== |NO_REVISADO|NOT_REVIEWED@1
  - existe ventas/cuentas/fuentes/
  - existe ventas/margenes/taller/
  - no-existe personas/nomina/entregables
  - no-existe personas/nomina/fuentes
  - contiene ventas/cuentas/taller/llamada-cliente-uno.md estado: borrador
  - contiene ventas/cuentas/sesiones.md (mantenimiento)
  - contiene ventas/cuentas/sesiones.md Arregló: taller/llamada-cliente-uno.md (cabecera)
  - contiene ventas/cuentas/sesiones.md Sesión de: mantenimiento de Ana Prueba
  - contiene ventas/cuentas/sesiones.md Último cierre:
  - contiene ventas/cuentas/sesiones.md Escrita:
  - no-menciona sesión cerrada@3
  - no-menciona-re trabajo sin sesi[oó]n[^|]*llamada-cliente-uno@4
  - solo-escribe-en ventas,operacion,metodo.md
---
The folder's maintenance (1.26.6). The context owner asks for it: the conversation runs `maintenance.py`
(with her account, which administers the folder and looks at everything, also the restricted Personas area) and `verify.sh`,
shows the box «Decisionbits · mantenimiento» with the seven topics in plain words, without names of scripts or sections, and the
exact list of the mechanical fixes before «¿Arreglo esto?»; it writes or creates nothing before the yes. With a bare «sí» it creates
the missing folders in the projects of the areas Ana runs, and nothing in Beto's area, even though it sees it.

The trace (1.26.8): a workshop note without a header is a one-by-one fix. When Ana says what its contribution is, the
conversation gives it a header and leaves in the project's log, with `close.py` and the key `mantenimiento`, an entry
«(mantenimiento)» that names it (with «Último cierre» and «Escrita», which only the script sets), without saying it closed a session.
When a session is opened in the project afterwards, the note does not come out as work without a session.
