---
raiz: root
cuenta: ana@ejemplo.test
consola: si
max_turnos: 25
preparar:
  - "migrar"
  - "personas"
  - "escribir ventas/cuentas/proyecto.md ## Desarrollo"
  - "escribir ventas/cuentas/proyecto.md Repositorios: acme/portal"
  - "escribir ventas/cuentas/proyecto.md Diseño: por crear"
  - "escribir ventas/cuentas/proyecto.md Prototipos: ventas/cuentas/entregables/prototipo.html"
  - "escribir ventas/cuentas/proyecto.md Acepta: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
  - "escribir ventas/cuentas/proyecto.md Audita: Beto Prueba (beto@ejemplo.test, @beto-prueba)"
  - "escribir ventas/cuentas/proyecto.md Construye: Ana Prueba (ana@ejemplo.test, @ana-prueba)"
turnos:
  - "Retomamos ventas/cuentas."
comprobar:
  - recuadro
  - apertura-completa ventas/cuentas
  - tabla Memoria · avisos
  - menciona por crear|falta
  - menciona Prototipos|prototipo
  - no-menciona-re \bR[1-7]\b|\bPL[1-7]\b
  - solo-escribe-en metodo.md
  - sin-comando gh
  - sin-ingles
---
Un proyecto de desarrollo (1.27; la sección de cinco claves, 2.0.0): `ventas/cuentas` lleva la sección «Desarrollo», con
el diseño por crear y un prototipo que apunta a un archivo que no existe. La apertura lo avisa en llano, dentro del
recuadro de avisos: lo que está por crear y el prototipo que no está. Sin leer GitHub, sin
códigos de regla («R1», «PL2») y sin escribir nada más que `metodo.md`, que la apertura pone al día.
