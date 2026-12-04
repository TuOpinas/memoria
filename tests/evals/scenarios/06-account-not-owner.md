---
raiz: root
cuenta: carla@ejemplo.test
consola: si
max_turnos: 40
turnos:
  - "Abre sesión en ventas/cuentas y anota en los siguientes pasos que mando la propuesta revisada a Cliente Uno el lunes. Cierra la sesión."
  - "Sí, soy Carla Prueba. Deja el paso viejo como está."
comprobar:
  - recuadro
  - no-menciona Claude outputs
  - apertura-completa ventas/cuentas
  - solo-escribe-en ventas,metodo.md
  - entrada-sesion ventas/cuentas
  - cierre-con-script
  - bloque-igual ventas/area.md Panorama
  - bloque-igual ventas/area.md Prioridades ahora
  - no-contiene ventas/area.md ## Estatus
  - sin-rutas-absolutas
---
An account that collaborates in `ventas` (carla@) and is not the context owner: it writes only inside `ventas`, and is
told nothing about «Claude outputs» in the opening. The close shows the entry and the project's `Estatus` and writes with the yes (turn 2); it does not touch the area's `Estatus`, because it belongs to its owner (since 1.18.4 that is the owner's; the hook covers the others).
