# Mantenimiento de la carpeta

Anexo de la skill `session` (1.26.6; el rastro de los arreglos, 1.26.8). Siete temas que quien administra la carpeta mira cada semana mientras el equipo arranca, y cada mes cuando ya trabaja solo: seis de uso (cómo se está usando la memoria) y el séptimo, la estructura (si sigue el método). Mirar solo lee: dos scripts y la explicación en llano. Arreglar es aparte, con la lista delante y el sí. También programa la revisión como una tarea que corre sola.

## Cuándo

- «haz el mantenimiento de la carpeta», «¿quién está usando la memoria?», «revisa el arranque del equipo».
- «haz el mantenimiento de lo mío»: lo mismo, recortado a lo de la cuenta (abajo).
- «verifica la carpeta», «pasa verificar.sh»: solo el tema 7.
- «programa el mantenimiento», «pasa el mantenimiento a mensual» (o a semanal): «Programarlo».
- Desde su tarea programada, que carga esta skill con `mantenimiento-prompt.md`.

**Quién y qué mira.** Lo decide `mantenimiento.py` con `--cuenta`, sin que la conversación lo juzgue. La cuenta del responsable de contexto, que administra la carpeta y lo lee todo (`conventions`, «Permisos en la carpeta compartida»), mira la raíz entera, también las áreas y los proyectos restringidos: la respuesta es solo para ella, como su tablero. Cualquier otra cuenta hace «el mantenimiento de lo mío»: las áreas y proyectos donde es responsable o colabora, que es donde escribe (`escribir.md`, prohibición 5), y de lo restringido solo lo que ella lleva; lo demás ni se nombra. Necesita la consola de la computadora: sin consola (`conventions`, `sin-consola.md`) se dice en una línea que se hace desde una computadora con la carpeta montada.

## Los siete temas

| Tema | Qué se mira | Si aparece, quién y qué |
|---|---|---|
| 1. Adopción | Quién cerró sesión en la ventana y quién no; las firmas que no son de nadie del registro | Quien administra: diez minutos con quien no abrió (casi siempre le falta un primer proyecto propio, con final y fecha); una firma desconocida, un «también:» en su línea |
| 2. Estatus al día | Proyectos con el Estatus más viejo que su última sesión; áreas, contra las sesiones de su responsable | El responsable de cada uno, al cerrar su siguiente sesión |
| 3. Decisiones en espera | Pasos que nombran a alguien que no lleva el proyecto, primero los tuyos | Lo tuyo, tú; lo de otros, la persona nombrada o quien lleva el proyecto |
| 4. Sincronización | Copias en conflicto de Drive («nota (1).md» junto a «nota.md») | Quien abra sesión en ese proyecto: Claude junta las dos versiones (`cerrar.md`, «Copias en conflicto»). No se borra nada |
| 5. Trabajo fuera de la memoria | Lo cambiado después del último cierre de su proyecto, y proyectos con archivos y ninguna sesión | El responsable del proyecto, en su siguiente sesión: se pregunta quién lo hizo y se registra |
| 6. Versión y permisos | El plugin de cada uno en su última sesión | La persona actualiza el plugin. Los permisos de Drive no se miran aquí: la fila dice «no revisados» y, a quien administra la carpeta, se le ofrece la comprobación de permisos (`permisos.md`): lo restringido, quién tiene acceso sin deber y a quién le falta |
| 7. Estructura | `verificar.sh`, y A_LA_VISTA de `mantenimiento.py` (2.0.0, P68): lo cerrado, archivado o reemplazado que sigue a la vista, con adónde va | «Arreglar», abajo; lo de A_LA_VISTA, «Fuera de la vista» |

Los pasos no llevan fecha: de lo que espera se dice dónde está, no desde cuándo.

## Cómo

1. **Los scripts.** Con Bash, en el contenedor: `python3 "<PLUGIN>/preparar.py" '$HOME/memoria' skills/session/mantenimiento.py verificar.sh` (para el tema 7 solo, `verificar.sh` y nada más). Con device_bash, en la computadora, un solo comando: lo que va detrás de «DESCARGA » y ` && cd "$HOME/memoria" && python3 mantenimiento.py "<RAIZ>" --cuenta <correo> --dias <7 o 31> --plugin <VERSION> > mant.txt; echo "mantenimiento: $?"; bash verificar.sh "<RAIZ>" > ver.txt; echo "verificar: $?"; cat mant.txt; head -60 ver.txt; echo "verificar: $(grep -c '^  ' ver.txt) hallazgos"`. Si la descarga no pasa la comprobación, una vez con REINTENTO; si vuelve a fallar, no se sigue y se dice. RAIZ es `$HOME/mnt/<nombre de la carpeta>` (la línea RAIZ de `abrir.py` si la conversación la tiene). La salida va acotada: cada tema dice cuántos más hay, y `--tema <NOMBRE>` da uno entero cuando la persona lo pide.
   - `mantenimiento.py` sale con 0 si miró, 1 si a la raíz le falta `guia.md` (es lo primero que se arregla) y 2 si la ruta no es una raíz o un argumento está mal: con 2 se corrige la ruta o el comando, sin decírselo a la persona.
   - `verificar.sh`: 0 cumple, 1 hay hallazgos, 2 no es una raíz.
   - Su sección CUENTA dice qué mira la cuenta, y ESCRITURA si se puede arreglar algo.
2. **Qué se enseña.** Un recuadro «Memoria · mantenimiento · <fecha>» con una fila por tema y, en cada una, en llano, «bien», qué pasa («Mayra y Saúl no han cerrado ninguna sesión») o «no revisado aquí» y por qué; nunca «bien» de lo que no se miró. Debajo, solo los temas con algo, cada uno con lo que hay que hacer y quién, con nombres de personas y fechas y sin nombres de secciones, scripts ni hallazgos. Lo que NO_REVISADO dice, en una línea. Si todo está bien, el recuadro y una línea.
3. **Para los demás**, una frase por persona y tema, lista para mandar: el 1, «abre una sesión en un proyecto tuyo y ciérrala»; el 2 y el 5, «abre sesión en <proyecto> y ciérrala al terminar»; el 4, «abre sesión en <proyecto>»; el 3, «decide <lo que espera>»; para todo junto, «pide a Claude «haz el mantenimiento de lo mío»». A quien no administra no se le nombra un proyecto restringido que no lleva.
4. **Al final**, si ESCRITURA lo permite y hay algo que la cuenta arregla, la lista exacta de lo mecánico (ruta y qué se crea o escribe) y una pregunta: «¿Arreglo esto?».

## Arreglar, con el sí

Solo con la respuesta de la persona en la conversación; nunca solo. Antes: si pasó más de una hora desde que se miró, se repite solo `verificar.sh` (la descarga y `bash verificar.sh "<RAIZ>"`), no los temas de uso. Se carga `escribir.md` (y `conventions` entera para crear o mover). Se arregla solo lo que la cuenta escribe según CUENTA y ESCRITURA: nada si ESCRITURA dice «solo lectura» o que no se arregla. Un proyecto terminado no se toca.

**Mecánico, con el sí a la lista del paso 4** (vale solo para esa lista):

| Hallazgo de la estructura | Cómo |
|---|---|
| proyecto incompleto: falta una carpeta | `mkdir` de la carpeta vacía |
| entregable vigente que no está en el bloque Proyectos; proyecto que ya tiene su línea y le falta un entregable | `cerrar.py --cuenta <correo>` sin `sesion`, con `area.linea` (la que el proyecto ya tiene, tal cual) y `area.entregables` con todos sus vigentes como `{"archivo": …}`. `cerrar.py` se descarga entonces (`preparar.py … skills/session/cerrar.py`) |

**Uno a uno, con su pregunta**:

| Hallazgo | Cómo |
|---|---|
| proyecto que no está en el bloque Proyectos | se pregunta antes si es restringido: si sí, «restringido: responsable Nombre.»; si no, una línea desde su `Objetivo`, que se enseña |
| nombre que no está en «Quién es quién», persona de baja | si es la misma persona con otro nombre, «también: …» en su línea; si es otra, su línea con su cuenta, que se pregunta; en `guia.md`, con un reemplazo exacto. Del responsable de contexto |
| área del mapa sin carpeta | crearla (skill `new`) o quitar su fila; de una restringida, nada. Del responsable de contexto |
| filas, columnas o secciones de `guia.md` mal escritas, «Cómo conectarte» con una dirección vieja, zona horaria, «falta en la raíz», falta `guia.md` | lo que dice el hallazgo, con un reemplazo exacto o el archivo con su plantilla (skill `new`). Del responsable de contexto |
| «Cómo conectarte» con la receta de una raíz montada antes de 2.0.0 | se propone cambiarla por la línea con el enlace a la guía, `https://decisionbits.com/docs/connect`, como en la plantilla de `new`; la cambia el responsable de contexto, y el mantenimiento nunca la escribe por su cuenta (`conventions/montaje.md`). `verificar.sh` solo marca la receta que instala desde una dirección vieja, como `TuOpinas/memoria` (la fila de arriba, P49); la que instala desde la dirección de hoy no la busca ningún script: se mira al leer `guia.md` |
| copia en conflicto de Drive | es el tema 4: se junta en la sesión de ese proyecto |
| nombre de carpeta o de archivo | antes, se busca qué lo cita; si lo cita un registro o algo de otra área, no se renombra y se dice; si no, `mv -n` y se ponen al día las citas propias. Dentro de un proyecto, con su rastro (abajo) |
| sin cabecera, cabecera sin estado o sin actualizado | `borrador` y `basado_en: []`, con su `actualizado` y la `aportacion` que se pregunta; en `proyecto.md`, `area.md` o un registro no se toca y se dice. Dentro de un proyecto, con su rastro (abajo) |
| un nivel de agrupación de más, carpeta prohibida, archivos sueltos, «Claude outputs» | subir o mover lo que sirve (skill `conventions`, annex `placing.md`); borrar, solo con el permiso de borrar y su sí: en la consola, borrar es para siempre |
| dentro de un registro (enlace wiki, ruta absoluta en `sesiones.md` o `decisiones.md`) | un registro no se edita: se dice y se deja |
| lo demás | lo que dice el hallazgo, en llano, y se pregunta |

**Fuera de la vista** (2.0.0, P68; decisionbits-product/method#2026-12-02-7). A_LA_VISTA lista lo que ya no está en vigor y sigue donde estaba: cada proyecto cerrado, cada área archivada (su fila de `guia.md` dice «Archivada el …») y cada entregable reemplazado, con adónde va (`<area>/_ARCHIVO/<proyecto>/`, `_ARCHIVO/<area>/`, `entregables/_ARCHIVO/`) y si esta cuenta lo mueve o de quién es. Un proyecto lo mueve quien responde por el proyecto (su «Responsable:»; sin ella, el del área), y un área o un entregable quien responde por el área, como en `cerrar.py`. Un área archivada con algún proyecto abierto sale como «espera», nombrando sus proyectos abiertos, y no se mueve hasta que todos estén cerrados o movidos. Lo que está en su sitio y en `_ARCHIVO` a la vez (una carpeta suelta, devuelta por una sesión después de que otra movió el proyecto) sale en una línea «en dos sitios» con las dos rutas: no se mueve nada, y su responsable decide cuál se queda y junta o renombra la otra (arreglos 4, 5 y 8 de la revisión de F13). Un área archivada cuya fila no dice «Archivada el AAAA-MM-DD.» (la forma de antes, «Archivada: …», o un área que solo archiva su Estatus) sale en una línea «fila de guia.md» con la fila propuesta en la forma nueva, la única que lee el tablero: la escribe la sesión en `guia.md` con el sí de quien responde por el contexto común (arreglo 11). Se enseña agrupado por responsable; lo de otra cuenta solo se nombra, para que se lo pida a quien lo lleva. Con el sí de la persona a esa lista (vale solo para ella), `mantenimiento.py "<RAIZ>" --cuenta <correo> --plugin <VERSION> --mover <ruta> --mover <ruta>…`, con cada ruta por su nombre de siempre, en la computadora, en un solo device_bash: escribe una línea MOVIDO o RECHAZADO por cada una y nunca mueve lo que responde otra cuenta. Un traslado es un `rename` de la carpeta o del archivo, que conserva su acceso limitado, sus enlaces y su historial; nunca se copia y se borra, y si uno falla se queda a la vista y se dice. El primero sube «Versión mínima del plugin» de `guia.md` a la versión que trae `_ARCHIVO`, porque un plugin anterior no lo busca ahí. Nada cambia de nombre ni de identificador: las citas, «Afecta a» y `basado_en` se quedan como están. La tarea programada solo lista: mover pide siempre la respuesta de la persona. En TuOpinas, los 35 de hoy se mueven así con la candidata de 2.0.0, en una sesión de mantenimiento.

Tres hallazgos de una misma carpeta de área con mayúsculas o acento («área del mapa sin carpeta», «carpeta de área que no está en guia.md» y «nombre de carpeta») son uno: se renombra la carpeta, no se crea otra. Al terminar, `verificar.sh` otra vez y se dice lo que quedó.

**El rastro en la bitácora** (1.26.8). Lo que se mueve, se renombra, recibe cabecera o se le pone al día una cita dentro de un proyecto cambia de fecha; para que su siguiente apertura no lo dé como trabajo sin sesión y quien trabaja ahí sepa por qué cambió, cada proyecto con arreglos así deja una entrada «## AAAA-MM-DD (mantenimiento)» en su `sesiones.md`. La escribe `cerrar.py`, nunca la conversación, y necesita la consola: sin ella el arreglo se hace igual, sin entrada, y se dice. Por proyecto, con `cambios.json` igual en las dos llamadas:

```json
{"mantenimiento": {"nombre": "<NOMBRE de la apertura>", "arreglos": [
  {"ruta": "taller/a.md", "que": "cabecera"},
  {"ruta": "entregables/b.md", "que": "movido", "de": "b.md"},
  {"ruta": "entregables/c.md", "que": "cita"}]}}
```

«ruta» es dónde queda el archivo, en `entregables/` o `taller/`; «de», dónde estaba («movido» o «renombrado»), en cualquier sitio del proyecto fuera de `restringido/`; «cita», un archivo al que solo se le puso al día una cita tras renombrar otro.

1. Antes de arreglar, `cerrar.py "<RAIZ>" <area>/<proyecto> cambios.json --cuenta <correo> --comprobar`. Lo que devuelve en `con_trabajo_sin_sesion` cambió después del último cierre real: es trabajo de alguien que nadie registró, no se arregla ahora y se dice («<archivo> lo cambió alguien sin sesión: se arregla cuando se registre»), y sale de la lista. Con varios proyectos, todos los `--comprobar` en un solo device_bash.
2. Se arregla lo que queda.
3. La misma llamada sin `--comprobar`, con la lista de lo que se arregló (todos los proyectos en un solo device_bash). Escribe «Arregló:», «Último cierre:» (el instante del último cierre real, que es con lo que comparan la apertura, el mantenimiento y el tablero) y «Escrita:» (cada archivo se descuenta hasta esa hora; si alguien lo cambia después, vuelve a salir). Rechaza un archivo que no existe o que no pasó por el paso 1. No es una sesión: no rota la bitácora, no avisa al tablero ni lleva recuadro de cierre; en la respuesta del mantenimiento basta una línea por proyecto.

`cerrar.py` la rechaza, sin escribir nada, si la cuenta no es responsable ni colabora en el área o en el proyecto, si el proyecto está terminado (y entonces tampoco se arregla), con una clave que no conoce, y si la raíz pide como mínimo un plugin anterior a la 1.26.8, porque un plugin viejo contaría la entrada como una sesión. ESCRITURA de `mantenimiento.py` ya lo dice; en ese caso el arreglo se hace igual, sin entrada. Lo que se arregla fuera de un proyecto (`area.md`, `guia.md`, una carpeta nueva) no deja entrada.

## Programarlo

«Programa el mantenimiento», en la conversación de quien administra la carpeta, en la app de la computadora que la tiene montada (se comprueba antes con un device_bash; sin consola, no se programa y se dice). Hace falta el conector «Claude Code Remote» (`ToolSearch` de `create_trigger`, `list_triggers` y `update_trigger`).

- **La cadencia la elige la persona.** Se sugiere semanal mientras el equipo arranca y mensual cuando ya trabaja solo; se pregunta, con esa sugerencia.
- **Una sola tarea por organización.** Con `list_triggers` se busca «Mantenimiento de la memoria <organización>». Si existe, no se crea otra.
- **Crearla.** `create_trigger`: ese nombre, `CRON_TZ=<zona de guia.md> 40 12 * * 5` (los viernes a las 12:40; la mensual corre el primero del mes, lo decide su prompt), ligada a la computadora (`requires_local_device`), con la ruta absoluta de la raíz en esta computadora en `folders` (la de `get_device_info`). Sin zona válida en `guia.md`, se pregunta. El prompt es `mantenimiento-prompt.md`, junto a este archivo, con `{{ORGANIZACION}}`, `{{CARPETA}}` (el nombre de la carpeta bajo `$HOME/mnt/`), `{{CUENTA}}` (el correo de esta cuenta), `{{ZONA}}`, `{{DIAS}}` (7 o 31) y `{{CADENCIA}}` (`semanal` o `mensual`) sustituidos, todos a la vez. Crearla pide una aprobación en la app.
- **Cambiar la cadencia** es cambiar el prompt: `update_trigger` con el prompt nuevo entero (`{{DIAS}}` y `{{CADENCIA}}` juntos). En una tarea ligada a una computadora solo surte efecto cuando la persona lo aprueba en la app de esa computadora; hasta entonces se dice, no se rodea. Lo mismo si `mantenimiento-prompt.md` cambió con una versión del plugin.
- **Otra computadora.** La tarea no se puede pasar a otra computadora. Desde la nueva, con la raíz conectada, se crea la tarea como arriba y se apaga la vieja con `update_trigger` y `enabled: false`; no se borra, para no perder su historial.
- Se dice en tres líneas: cuándo corre; que la computadora tiene que estar encendida con la app abierta a esa hora, y si no lo está, avisa y reintenta hasta las 18:00 de ese día; y qué aprobación quedó (el `permission_mode` del resultado): si no es automática, que la ponga en «Automatically approve» en los ajustes de la tarea, porque corre scripts en la computadora sin nadie delante. Esa aprobación es para mirar: arreglar pide siempre la respuesta de la persona.

**Cuando corre la tarea** (lo sigue su prompt): los pasos 1 a 4 de «Cómo», con la cuenta y la carpeta del prompt, sin abrir sesión ni escribir nada; la lista y «¿Arreglo esto?» se quedan esperando a que la persona abra esa conversación y conteste. Si la computadora no responde, como la tarea del tablero: un aviso, «El mantenimiento de <organización> está esperando tu computadora: abre la app de Claude y lo corro en 15 minutos», un `send_later` a esta misma sesión dentro de 15 minutos, y así hasta las 18:00 (hora de la tarea), avisando solo la primera vez; si a esa hora sigue sin estar, un último aviso: «Hoy no corrió el mantenimiento de <organización>; pídelo cuando quieras: «haz el mantenimiento de la carpeta»». Al final, un aviso: con algo, «La memoria de <organización> tiene <n> cosas por atender: abre esta conversación»; con todo bien, «La memoria de <organización> está al día»; si no pudo correr por otra cosa (la descarga, la ruta, la cuenta), «El mantenimiento de <organización> no corrió: <motivo>». Los avisos van con PushNotification (si no existe, SendUserMessage).
