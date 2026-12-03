# Método de trabajo · versión 1.32.5 · huella fc39ffe · generado desde el plugin memoria, no se edita a mano

Esta carpeta es una memoria de trabajo: cada área documenta aquí sus proyectos y la IA la lee antes de ayudar. Esta página basta para trabajar en ella sin el plugin, con Gemini, con otra IA o a mano. Lo propio de esta organización (áreas, responsables, quién es quién, reglas de la casa, zona horaria) está en `guia.md`. El método completo: https://decisionbits.com/docs/method

## Cómo está ordenada

```
guia.md            de la organización: áreas, responsables, quién es quién, reglas de la casa
metodo.md          esta página; llega sola con cada versión y no se edita
base/              contexto.md, glosario.md, sistemas.md: se leen cuando hacen falta
<area>/
  area.md          Estatus del área y la lista de sus proyectos
  <proyecto>/
    proyecto.md    vivo: Estatus, Objetivo, Alcance, Siguientes pasos, Quién participa
    decisiones.md  registro: qué se decidió, por qué y a qué afecta
    sesiones.md    registro: en qué se trabajó cada día
    entregables/   lo que el proyecto produce para otros
    taller/        lo que se escribe para llegar ahí
    fuentes/       lo que llegó de fuera, tal cual
    restringido/   lo que no lee todo el equipo (si existe)
  _ARCHIVO/        los proyectos cerrados del área
_ARCHIVO/          las áreas archivadas
```

Un `.md` empieza con su cabecera (`estado`, `actualizado` y, en `entregables/` y `taller/`, `aportacion` y `basado_en`), salvo `guia.md`, `metodo.md` y lo de `fuentes/`. `estado` es `borrador`, `vigente` o `reemplazado` (con `reemplazado_por`).

## Lo que no se rompe

- **Cada quien escribe en lo suyo.** En un área escribe su responsable y quien está en «Colabora» de `guia.md`; en un proyecto, también quien está en su línea «Colabora:». `guia.md` y `base/` son del responsable de contexto. Fuera de eso no se escribe: se le pasa el texto a quien responde.
- **Los registros solo crecen.** En `decisiones.md` y `sesiones.md` las entradas nuevas van arriba y las anteriores no se editan, ni para una errata. Una decisión que cambia otra lleva `Reemplaza:`.
- **Nada se registra sin el sí de quien decide**, y nada pasa a `vigente` sin que lo pida el responsable del proyecto.
- **Lo restringido no sale.** Una carpeta que no se deja leer no se adivina, y nada que lee todo el equipo nombra ni resume un archivo restringido.
- **Las fechas son las del día en la zona horaria de la organización**, `AAAA-MM-DD`; no la de un servidor en UTC.
- **Nombres**: minúsculas, guiones, sin acentos, sin fechas ni versiones (`flujo-aprobacion.md`). Sin carpetas `varios`, `otros`, `temp` ni `borrador`, sin rutas absolutas, sin archivos de instrucciones para la IA.
- **Un entregable superado no se borra**: pasa a `reemplazado` y a `entregables/_ARCHIVO/`. Ninguna cifra sin fecha ni fuente; un hueco se marca como hueco.
- **Lo que ya no está en vigor sale de la vista, sin cambiar de nombre.** Un proyecto cerrado va a `<area>/_ARCHIVO/`, un área archivada a `_ARCHIVO/` de la raíz (con su fila en `guia.md`) y un entregable reemplazado a `entregables/_ARCHIVO/`, moviendo la carpeta o el archivo, nunca copiándolo. `_ARCHIVO` no cuenta en ninguna ruta ni identificador: una cita se busca en su sitio y después ahí.

## Abrir

Lee `guia.md`, el `area.md` del área y el `proyecto.md` del proyecto: su `Estatus` y sus `Siguientes pasos` dicen dónde quedó. Luego las tres entradas más nuevas de su `sesiones.md` y las cinco de su `decisiones.md`, y busca en los `decisiones.md` de la carpeta las líneas `Afecta a:` que nombren este proyecto o su área: son avisos de otros. Lo demás, solo cuando la pregunta lo pide.

## Decidir

Se registra como decisión solo lo que cambia el `Alcance` del proyecto, es difícil de revertir, afecta a otro proyecto o persona, o reemplaza una anterior; lo demás va en `Avances` de la sesión. En cuanto quien decide lo confirma, se escribe arriba de `decisiones.md`:

```
## AAAA-MM-DD · La decisión en una frase
Decidió: Nombre Apellido
Por qué: …
Descartado: …                (si lo hay)
Reemplaza: area/proyecto#AAAA-MM-DD · su título   (si la hay)
Afecta a: entregables/x.md · otra-area/proyecto (qué le cambia)
```

Una decisión se cita como `area/proyecto#AAAA-MM-DD`; si hay más de una ese día, la de más abajo es la primera y las siguientes llevan `-2`, `-3`. Si afecta a otra área, se avisa a su responsable: la carpeta no notifica a nadie.

## Cerrar

1. Arriba de `sesiones.md`:
   ```
   ## AAAA-MM-DD
   Tema: en qué se trabajó, en una línea
   Avances: …
   Escribió: entregables/x.md, taller/y.md
   Sesión de: Nombre Apellido · sin plugin
   ```
2. En `proyecto.md`, el `Estatus` se reescribe: una línea `AAAA-MM-DD · **lo último que se completó y lo que sigue**` y debajo `Se completó`, `Siguiente`, `Falta decidir` y `Preocupa`. Se ponen al día los `Siguientes pasos`, diez como mucho y por orden de prioridad (lo hecho sale; un paso nuevo que no cabe se pesa contra los que hay: se propone cuál sale, con su motivo, y se pregunta; lo que se deja para más adelante va, con el sí, a una nota de `taller/`), y la `actualizado` de la cabecera.
3. Relee cada archivo justo antes de escribirlo: otra persona puede haberlo cambiado.
