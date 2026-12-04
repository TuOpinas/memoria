---
name: new
description: Da de alta lo que falte en la memoria de la organizacion: monta la raiz si la carpeta no tiene guia.md, crea el area si no existe y crea el paquete completo de un proyecto. Usala cuando digan 'nuevo proyecto', 'arranca un proyecto para...', 'necesito documentar esto como proyecto', 'nueva area', 'crea el area de...', 'monta la carpeta de...', 'nueva organizacion', 'arranca el metodo para este cliente', o cuando se trabaje en algo que todavia no tiene carpeta, y para sumar a alguien: 'añade a X como colaborador del area...' o 'de este proyecto'. Also to adopt a folder organized another way, without deleting the originals (annex adopt.md): 'migra esta carpeta', 'trae esto al método', 'adopta lo que hay en...', 'convierte estos documentos a la estructura', or a folder with ADRs, session logs or numbered folders.
---

# Nuevo

Dar de alta lo que falte, de fuera hacia dentro: la raíz de la organización, el área, el proyecto. La skill detecta en qué nivel está la carpeta conectada y empieza por ahí. Antes de nada se carga `conventions` con su anexo `escribir.md`, y al montar una raíz también su anexo `montaje.md`, que dice cómo se conecta cada persona: sus prohibiciones aplican a todo lo que sigue.

## Cuándo

"Nuevo proyecto", "arranca un proyecto para X", "necesito documentar esto como proyecto", "nueva área", "crea el área de operaciones", "monta la carpeta de Acme", "nueva organización", "arranca el método para este cliente", o cuando alguien empieza a trabajar en algo que todavía no tiene carpeta. También para sumar a alguien: «añade a Tania como colaboradora del área de tecnología», «añade a Luis como colaborador de este proyecto» (abajo, «Sumar a quien colabora»).

También cuando una conversación de trabajo lleva veinte minutos sobre algo que no existe en ninguna carpeta. En ese caso se propone crear el proyecto, no se crea sin avisar.

## Qué leo antes de escribir nada

1. La carpeta conectada: si tiene `guia.md`. Si no lo tiene, falta la raíz y se empieza por el nivel 1. Si tiene documentos de otra estructura, se para y se propone adoptarla (anexo `adopt.md`, junto a este archivo) después de montar la raíz
2. `guia.md`: qué áreas hay, quién responde por cada una, y las reglas propias de la casa. Si el área del responsable no está, falta el área y se pasa por el nivel 2
3. El bloque `Proyectos` del `area.md` que toca: qué proyectos hay ya, para no duplicar
4. El nombre de la carpeta conectada: si trae algún signo que no sea letra, número, espacio o guion, se dice y se propone renombrarla antes de seguir. Un nombre que no se puede teclear se copia mal y se escribe distinto cada vez

Nada más. Dar algo de alta no necesita abrir `base/` ni ningún proyecto.

Si el proyecto se parece a uno existente, se dice antes de crear nada. Dos proyectos sobre el mismo tema son la forma más rápida de romper el sistema. Lo mismo con un área parecida a otra.

## El responsable

**El responsable por defecto es quien abre la sesión.** Se propone su nombre y su cuenta, y solo se pregunta si en este momento se asigna a otra persona:

> Lo creo contigo como responsable, o dime de quién es.

Si la identidad de la cuenta no está disponible, se pregunta el nombre y apellido y se espera: un área o un proyecto sin responsable no se crea.

Las demás preguntas de cada nivel se hacen juntas, en una sola tanda, en lenguaje llano. Nadie tiene que saber qué es un alcance ni un entregable para responderlas. Si el usuario responde a medias, se crea igual con lo que haya y lo que falta queda marcado como hueco.

## Sumar a quien colabora

Quien escribe en un área o en un proyecto sin ser su responsable (`conventions`, sección 1, «Quién colabora»). Se pide el nombre y apellido y la cuenta con la que trabaja con la IA; sin cuenta no se declara, porque es lo que permite saber quién escribe. Una sola frase hace todo: «añade a [nombre] con [correo] como colaborador de [área o proyecto]».

**Con «Quién es quién» en `guia.md`** (las raíces montadas desde la 1.25):

- **En toda un área**: si la persona no está en «Quién es quién», se añade su línea, `- Nombre Apellido · correo@… · sin confirmar`; y su nombre va en la columna «Colabora» de esa área, con una coma si ya había alguien. Las dos cosas en la misma sesión, la del responsable de contexto; desde otra sesión se prepara el texto y se le pasa.
- **En un solo proyecto**: en `Quién participa` de su `proyecto.md`, la línea `Colabora: Nombre Apellido`, o la persona al final de la que ya hay. Si no está en «Quién es quién», va con su cuenta, `Nombre Apellido (correo)`: es el alta provisional, que la deja escribir desde ya; el responsable de contexto pasa su línea al registro y quita el correo del proyecto (la revisión de permisos, el tablero y `verificar` se lo recuerdan). Solo lo escribe la sesión del responsable del área.
- **Cambiar la cuenta de alguien** es cambiar su línea de «Quién es quién», y nada más; **darle de baja**, añadirle `· baja AAAA-MM-DD`, nunca borrar la línea, y quitar su nombre de la tabla y de los proyectos abiertos. Otro nombre para la misma persona va como `· también: …`.

- **Cambiar el responsable de un área**: «[nombre] con [correo] es el responsable del área [área]» cambia el Responsable de su fila, en la sesión del responsable de contexto, y deja a quienes colaboraban como estaban; si la persona no está en «Quién es quién», se añade su línea en la misma sesión.

En los tres casos se recuerda en una línea el permiso que falta en la carpeta compartida («Gestor de contenido» en la carpeta del área, o solo en la del proyecto; «Editor» si la carpeta está en «Mi unidad»), que pone quien administra la carpeta; cuando diga que ya lo puso, se ofrece comprobarlo (skill `session`, anexo `permisos.md`); y que en el tablero, «Sumar a un compañero», está el mensaje para mandarle a esa persona.

---

# Nivel 1. La raíz

Solo si la carpeta no tiene `guia.md`. Se hace una vez por organización.

Antes de montar, se mira dónde vive la carpeta. Si va a ser compartida y está en Google Drive, se recomienda una unidad compartida de la organización y se explica en dos líneas por qué, y cómo dar los permisos, como dice «La carpeta en Google Drive» en `montaje.md`; si la organización no tiene Google Workspace, una carpeta de «Mi unidad» de quien administra. Se avisa de que en Windows una unidad compartida se transmite y no se copia al disco, para probarlo en una computadora antes de sumar al equipo. Y se dice que todo el que vaya a trabajar en ella necesita el plugin `memoria` 1.25 o posterior: la raíz nace con «Quién es quién», y un plugin anterior no sabría quién escribe en cada área.

## Las cuatro preguntas

1. ¿Cómo se llama la organización, y a qué se dedica y para quién, en una o dos frases?
2. ¿Quién mantiene el contexto común, la parte de quién sois y qué usáis? Por defecto, quien abre la sesión
3. ¿Qué sistemas usáis a diario? Nombre y para qué, aunque sea una lista rápida
4. ¿Hay ya una primera área con la que empezar, y de quién es?

Y una más, que se pregunta siempre porque de ella cuelga todo lo restringido: ¿quién administra la carpeta compartida? Tiene que ser el responsable de la organización o una persona de su total confianza, porque quien administra puede quitar cualquier restricción; y es la misma persona que responde por el contexto y la dueña de la carpeta en Drive (contrato, sección 1, «Permisos en la carpeta compartida»). Si contestan dos nombres distintos, se dice que es una sola persona y se pregunta cuál. Y la zona horaria de la organización, si no es la de Ciudad de México (por ejemplo, Europe/Madrid): va en la línea «Zona horaria:» de `guia.md`; si nadie la dice, se escribe America/Mexico_City.

## Qué escribo y dónde

**1. `guia.md`.** Es lo único de la raíz que es de la organización, y cabe en una pantalla. No lleva cabecera de método y no repite nada de `metodo.md`. Su primer párrafo dice qué es la organización y no habla de la carpeta: es lo que el tablero enseña arriba de Inicio, y si sigue con el hueco de la plantilla, el tablero no lo enseña y lo pide en Mantenimiento:

```markdown
# [Organización] · esta carpeta

[Organización] es [a qué se dedica y para quién, en una o dos frases].

Esta carpeta es su memoria de trabajo: cada área documenta aquí sus proyectos, y la IA
la lee antes de ayudar a cualquiera. Cómo se trabaja está en `metodo.md`, que no hace
falta leer: lo aplica el plugin `decisionbits-local` cuando trabajas con Claude. Aquí solo está lo nuestro.

## Áreas

| Área | Qué es | Responsable | Colabora | Quién la lee | Acceso |
|---|---|---|---|---|---|
| `comercial/` | … | Nombre Apellido |  | Todo el equipo | Abierta |
| `nordia/` | … | Nombre Apellido | Otro Nombre | Nombre Apellido | Restringida |

Cada persona va por su nombre, el de «Quién es quién» (abajo), donde está su cuenta. Quien
escribe en un área sin ser su responsable va en «Colabora»: abre y cierra sesión y registra las
decisiones de su trabajo; publicar y el estatus del área, con sus prioridades, son de su
responsable. «Acceso» dice si el área la lee todo el equipo («Abierta») o solo quien está en
«Quién la lee» («Restringida»), además de quien escribe en ella y quien administra la carpeta.

## Quién responde por qué

Contexto común (`guia.md` y `base/`): [nombre y apellido].
Administra la carpeta compartida y pone o quita los accesos: [nombre y apellido].
Cada área, su responsable de la tabla de arriba.
Zona horaria: [la de la organización; si nadie la dice, America/Mexico_City]

## Reglas propias de la casa

[Solo si las hay. Lo que el método no puede prever porque es nuestro: un tipo de dato
que aquí cuenta como confidencial, una convención de nombres, vocabulario que conviene
fijar. No pueden contradecir `metodo.md`; si alguna lo hace, manda `metodo.md`.]

## Quién es quién

- [nombre y apellido] · [correo con el que trabaja con la IA]

Una línea por persona, y una sola vez: el resto de la carpeta la nombra por su nombre. Si entra
a Drive con otra cuenta, `· en Drive: otra@…`; si no usa Claude todavía, `· sin cuenta`; si ya
no está, `· baja AAAA-MM-DD` (la línea no se borra). Lo escribe quien mantiene el contexto común.

## Cómo conectarte

Se hace una sola vez y lleva unos 15 minutos: sigue la guía en
https://decisionbits.com/docs/connect

## Versión del método
La primera línea de `metodo.md` dice cuál corre esta carpeta. Se pone al día sola la
primera vez que alguien con una versión nueva del plugin abre sesión o pone al día su tablero.

## Versión mínima del plugin
[La versión que pide la estructura, con el párrafo que dice qué pasa con un plugin anterior y cómo actualizar.]
Invitación a registrarse: AAAA-MM-DD
```

**2. `metodo.md`.** Copia exacta del `metodo.md` del plugin, que está en la raíz de la carpeta del plugin, dos niveles por encima de esta skill, escrita en la raíz como dice «Los archivos del plugin en la computadora» en la skill `board` (directo desde el plugin con `device_commit_files`, nunca pegada). No se edita ni una línea: su primera línea lleva la versión y es lo que `session` compara al abrir.

**3. `base/contexto.md`.** Esqueleto con las secciones y cada una con su hueco marcado, para que el responsable de contexto las rellene en su primera sesión:

```markdown
---
estado: borrador
actualizado: AAAA-MM-DD
---

# [Organización]

## Quién es
[Hueco: qué hace la organización, para quién, tamaño, dónde opera]

## Cómo se organiza
[Hueco: áreas, quién responde por cada una, cómo se decide]

## Criterios transversales
[Hueco: lo que aplica a todo proyecto sin que nadie lo diga. Presupuesto, plazos, idioma, formato de los documentos, quién firma]

## Datos sensibles
[Hueco: qué tipos de datos se restringen, qué áreas no puede leer todo el equipo, qué no se cita en entregables, qué no se comparte fuera del área]
```

**4. `base/glosario.md`.** Cabecera, título y una lista vacía con el formato `término: qué significa`. Si el usuario dio siglas o nombres internos al responder, se meten ya.

**5. `base/sistemas.md`.** Cabecera, título y la tabla con sus cuatro columnas, con las filas de la pregunta 3 si las hubo:

```markdown
| Sistema | Para qué | Quién da acceso | Antes de usarlo |
|---|---|---|---|
```

**6. La primera área**, si la hay, por el nivel 2. Si no la hay, la tabla de áreas de `guia.md` queda con una fila que dice que todavía no hay ninguna.

Nada más. No se crea carpeta de plantillas, ni archivo de reglas propias en `base/`: las dos plantillas del método viven en el plugin, y las reglas propias van en `guia.md`, que ya tiene su sección.

## Qué respondo al terminar

Tres o cuatro líneas: qué se creó, quién responde por qué, y los siguientes pasos. Permisos en Drive (lectura de la raíz para todo el equipo, escritura en `guia.md` y `base/` para el responsable de contexto, escritura en cada área para su responsable, y administrar la carpeta solo quien se nombró), y rellenar `contexto.md` en una primera sesión con el responsable. Si había documentos de otra estructura, se recuerda que el siguiente paso es adoptarlos (anexo `adopt.md`).

Después, en un párrafo aparte y una sola vez, la invitación a registrarse, para quien responde por el contexto (si no es quien monta, con su nombre delante), tal cual: «Para enterarte de los arreglos de seguridad, las versiones nuevas y la versión alojada de Decisionbits, registra a [Organización] en https://decisionbits.com/register. Es voluntario y el plugin no envía nada.» No se pregunta nada ni se vuelve a mencionar: la línea «Invitación a registrarse:» que el montaje escribe en `guia.md` hace que la apertura no la repita (2.0.0, P77, decisionbits-product/plugin#2026-12-03-3).

El tablero se sugiere para la segunda sesión, no para esta: sobre una carpeta recién montada dice poco. Cuando ya haya un área con un proyecto y una sesión cerrada, «monta el tablero» enseña algo.

Si quien monta la raíz mantiene el método para otros, se recuerda además abrir en su propia raíz un proyecto con el nombre de esta organización: ahí va el registro de la relación, qué se entregó, cuándo y con qué versión, y si hubo migración, su reporte. Del contenido del trabajo de la organización no entra nada.

---

# Nivel 2. El área

Solo si el área del responsable no está en `guia.md`.

Antes de crearla se dice en una línea: un área es una capa de propiedad nueva, con un responsable que responde por todo lo que hay dentro, y conviene que lo sepa el responsable de contexto. Si el usuario confirma, se sigue.

## Las cuatro preguntas

1. ¿De quién es el área? Por defecto, de quien abre la sesión
2. ¿Qué es el área, en dos o tres líneas?
3. ¿Qué tiene entre manos ahora? Tres a cinco prioridades
4. ¿La puede leer todo el equipo, o solo quien trabaja en ella?

## Qué escribo y dónde

**1. La carpeta**, con nombre en minúsculas y guiones, en la raíz. Sin número delante. Si ya hay un área con ese nombre en `_ARCHIVO/` de la raíz (un área archivada, 2.0.0, P68), se propone otro.

**2. `area.md`**, con la estructura fija de `escribir.md`, sección 2:

```markdown
---
estado: vigente
actualizado: 2026-09-01
---

# Operaciones

## Estatus
2026-09-01 · **Arrancamos Operaciones.**
- **Siguiente:**
  - [Las prioridades que dijo el usuario, de tres a cinco, una por línea]

## Qué es
[Lo que dijo el usuario, en dos o tres líneas]

## Proyectos
[Vacío. Lo escriben esta skill al crear un proyecto y el cierre de sesión]

## Quién participa
Responsable y colaboradores: en la tabla de áreas de guia.md.
```

Una raíz nueva se monta con «Quién es quién» y, al final de `guia.md`, la sección «Versión mínima del plugin» con la versión que pide su estructura (hoy la 1.26.8: el rastro del mantenimiento). Debajo de su párrafo, en una línea suya, «Invitación a registrarse: AAAA-MM-DD» con la fecha de hoy en la zona de la organización: la invitación a registrarse sale en la respuesta del montaje (abajo), y esa línea hace que ninguna apertura la repita (2.0.0, P77).

El `Estatus` nace con la fecha de hoy, una frase y las prioridades; lo reescribe el cierre de cada sesión en el área.

**3. La fila del área en la tabla de `guia.md`**, con su responsable, quienes colaboran, quién la lee y su acceso («Abierta» o «Restringida»); con «Quién es quién», por sus nombres, y quien no esté en él se añade con su cuenta en la misma sesión (`· sin confirmar`). La escribe la sesión del responsable de contexto; desde la de otra persona se prepara la fila y se le pasa, y el área existe igual mientras tanto.

Nada más: ni proyectos vacíos, ni plantillas, ni un `README`.

## Si el área es restringida

La carpeta y su `area.md` se crean igual, en su sitio de la raíz, y su fila en `guia.md` lleva «Restringida» en «Acceso» y en «Quién la lee», a quiénes. Lo que cambia es el permiso, y esta skill no lo pone: se dice qué carpeta hay que limitar y con acceso para quién (lo aplica quien administra desde la web, o Claude en su sesión con «aplica los permisos», anexo `permisos.md` de `session`), y se avisa de que hasta que no se haga, lo que hay dentro lo lee todo el equipo. Ponerle el acceso limitado a una carpeta lo hace quien administra la carpeta compartida, desde la web de Drive.

Un área que ya existe no se convierte en restringida por las buenas: se dice qué carpeta habría que limitar y se espera confirmación, porque cambia quién ve qué y eso lo decide su responsable.

## Qué respondo al terminar

Dos líneas: qué se creó, dónde, y de quién es, más el recordatorio de que su responsable necesita permiso de escritura sobre la carpeta en Drive y, si el área es restringida, que alguien tiene que ponerle el acceso limitado. Eso no lo da la skill.

---

# Nivel 3. El proyecto

## Las cinco preguntas

1. ¿Qué problema resuelve y para quién?
2. ¿Cómo sabremos que está terminado, o, si no termina, cada cuánto se revisa?
3. ¿De quién es? Por defecto, de quien abre la sesión
4. ¿Qué entra y qué no?
5. ¿Qué material ya existe? Documentos, exports, correos, grabaciones, enlaces

Y una más, en la misma conversación y sin tecnicismos: **¿el proyecto construye software?** (una aplicación, un servidor, un sitio con código propio). Si la respuesta es sí, es un proyecto de desarrollo (1.27, paso 8).

Un proyecto a medio encuadrar es mejor que una conversación sin carpeta.

## Qué escribo y dónde

**1. La carpeta**, con nombre en minúsculas y guiones, sin número de fase ni de etapa, dentro del área del responsable. Antes, `device_list_dir` del área: si el nombre ya está en el área o en su `_ARCHIVO/` (un proyecto cerrado, 2.0.0, P68), se propone otro, porque el archivado sigue siendo dueño de sus citas y de los identificadores de sus decisiones. Si el proyecto entero no lo puede leer todo el equipo y su área sí, se dice que hay que limitar el acceso a esta carpeta y quién tiene que hacerlo, y su línea en el bloque `Proyectos` del área empieza por «restringido: responsable Nombre.» y sigue con la descripción. Si solo una parte no lo puede leer, el proyecto se crea normal y esa parte va a `restringido/`.

**2. `proyecto.md`**, con la estructura fija de `escribir.md`, sección 3. Se rellena con las respuestas: `Objetivo` lleva las dos frases (para qué y cuándo termina o cada cuánto se revisa), `Alcance` lo que entra y lo que no, `Quién participa` al responsable, `Estatus` la fecha de hoy, su frase («Arrancamos <proyecto>; lo primero es …») y la línea «Siguiente», sin «Se completó»; y `Siguientes pasos` recoge lo que salga de la conversación de arranque. Las secciones sin respuesta se dejan con el hueco marcado, nunca se borran ni se rellenan con supuestos.

**3. `decisiones.md`**, con cabecera y solo el título. Vacío de entradas: cada una se registra en cuanto se confirma (`session`, `cerrar.md`).

**4. `sesiones.md`**, con la entrada de arranque:

```markdown
## 2026-08-29
Tema: arranque del proyecto.
Avances: encuadre definido con Ana Pérez.
Sesión de: Ana Pérez · plugin <la versión del plugin>
```

**5. Las tres carpetas** `entregables/`, `taller/` y `fuentes/`, vacías. Sin consola en la computadora se crean con el conector de Google Drive (anexo `sin-consola.md` de `conventions`); sin el conector, aparecen con su primer archivo.

**6. El material existente** se mueve a `fuentes/` con nombres legibles, si el usuario lo tiene a mano. Si no, queda como siguiente paso. Los enlaces van a `fuentes/inventario.md`, una fila por enlace; ese archivo solo se crea si hay filas. Antes de guardar cada archivo se mira si trae indicios de información confidencial (la lista está en `conventions`, sección 1, «Material sensible»); si los trae, se dice y se propone llevarlo a `restringido/` con su fila en el `inventario.md` público. El usuario decide.

**7. La línea del proyecto en el bloque `Proyectos` de `area.md`**: `` `nombre-del-proyecto/` — qué es ``, sin entregables debajo porque todavía no hay ninguno vigente. Es lo único que se toca de `area.md`.

**8. Si construye software**, la sección `## Desarrollo` al final de `proyecto.md`, después de `Quién participa`, con la forma de `escribir.md` (sección 3, «Un proyecto de desarrollo»): sus cinco claves («Repositorios», «Diseño», «Prototipos», «Acepta», «Construye») con lo que ya se sepa (las personas como `Nombre Apellido (correo, @usuario)`) o `por crear`. Después se ofrece, en una línea, crear el diseño desde la plantilla del plugin (`skills/development/plantillas/diseno.md`) en `entregables/diseno.md`, como borrador con su `aportacion`, y poner su ruta en la sección; la arquitectura y el plan se generan del diseño y sus prototipos cuando estén aprobados (skill `development`). El `CLAUDE.md` y la configuración no se crean aquí.

## Qué respondo al terminar

El nombre de la carpeta creada y el primer siguiente paso. Dos líneas; en un proyecto de desarrollo, una más con lo que falta del kit y quién lo crea.

---

## Lo que nunca hago

Además de las prohibiciones de `conventions` (anexo `escribir.md`):

- Crear un área sin decir antes que es una decisión organizativa
- Montar la raíz encima de una carpeta con documentos sin avisar de que después toca adoptarlos (anexo `adopt.md`)
- Editar `metodo.md` al copiarlo, o montar la raíz en una carpeta donde una aplicación escribe sola
- Rellenar `contexto.md` con lo que parece razonable para una organización de ese tipo
- Crear entregables vacíos "para ir rellenando", o `fuentes/inventario.md` sin filas
- Inventar alcance, plazos o participantes que nadie mencionó
- Crear un proyecto en un área que no es la del responsable
- Crear un área restringida sin su fila en `guia.md`, o dar por restringida una carpeta cuyo acceso limitado nadie ha puesto todavía
- Proponer para una carpeta compartida un nombre con signos fuera de letras, números, espacios y guiones
- Proponer restringir un área existente sin que su responsable lo haya confirmado
- Tocar de `area.md` o de `guia.md` algo que no sea la línea o la fila nueva
- Duplicar un proyecto o un área existente sin avisar antes

---

## Ejemplo completo

**Usuario:** vamos a arrancar un proyecto para automatizar las órdenes de compra

**Respuesta:**

> En `guia.md` está Compras con Ana Pérez como responsable, y en su bloque `Proyectos` hay dos que no se parecen, así que solo falta el proyecto. Cuatro preguntas y lo creo, contigo como responsable salvo que me digas otra cosa:
>
> 1. ¿Qué problema resuelve y para quién?
> 2. ¿Cómo sabremos que está terminado?
> 3. ¿Qué entra y qué no?
> 4. ¿Qué material ya existe?

**Usuario:** las aprobaciones manuales tardan días y frenan a operaciones. Terminado cuando las órdenes bajo cierto monto se aprueben solas en el ERP. La responsable es Ana Pérez. Entran las órdenes de compra nacionales; las de importación no. Tengo un export de órdenes del último año, la grabación de la reunión con Ana, el enlace a la documentación del ERP y un Excel con los sueldos del equipo para calcular el tope.

**Respuesta:**

> Creado `compras/automatizacion-ordenes/` con el paquete completo, con Ana Pérez como responsable, y su línea en `compras/area.md`. El enlace del ERP ya está en `fuentes/inventario.md`.
>
> El Excel de sueldos trae nombres con salario, así que no lo guardo en `fuentes/`. Si lo confirmas, va a `restringido/` de este proyecto y dejo su fila en `inventario.md` con la nota de que a los entregables solo sale el total agregado. ¿Lo tratamos como confidencial?

**Usuario:** sí

**Respuesta:**

> Hecho. Queda por meter el export y la grabación en `fuentes/`; pásamelos cuando puedas y los coloco con nombres legibles.

---

**Usuario:** vamos a abrir un área para la cuenta de un cliente nuevo, pero eso no lo puede ver todo el mundo

**Respuesta:**

> Un área es una capa de propiedad nueva: alguien responde por todo lo que hay dentro, y conviene que lo sepa el responsable de contexto. Cuatro preguntas y la creo, contigo como responsable salvo que me digas otra cosa:
>
> 1. ¿Qué es el área, en dos o tres líneas?
> 2. ¿Qué tiene entre manos ahora?
> 3. Me dices que no la puede leer todo el equipo, así que la carpeta se crea aquí y hay que ponerle el acceso limitado. ¿Quién entra?

**Usuario:** la responsable es Marta Ruiz. Es la cuenta del cliente: campañas, automatizaciones y lo que nos pidan. Ahora mismo la revisión de automatizaciones. Entra la gente que ya trabaja en ella

**Respuesta:**

> Creada la carpeta del área con su `area.md`, con Marta Ruiz como responsable, y su fila en `guia.md`: nombre, responsable y «Restringida» en «Acceso», y su línea en «Quién es quién», para que el equipo sepa que existe y a quién pedir acceso. Falta lo único que no puedo hacer yo: que quien administra la carpeta compartida le ponga el acceso limitado desde la web de Drive, con Marta y quien decidas. Hasta entonces la lee todo el equipo.
>
> Y una cosa más que no hace la skill: darle a Marta escritura sobre esa carpeta en Drive.

---

**Usuario:** monta la carpeta para Acme, que empezamos con ellos el lunes

**Respuesta:**

> La carpeta conectada no tiene `guia.md`, así que monto la raíz desde cero. Cinco preguntas:
>
> 1. ¿El nombre es Acme, o tiene otro nombre completo?
> 2. ¿Quién mantiene el contexto común? Por defecto, tú
> 3. ¿Quién administra la carpeta compartida? Tiene que ser el responsable de la organización o alguien de su total confianza: puede quitar cualquier restricción, y es quien lleva el contexto y la dueña de la carpeta en Drive
> 4. ¿Qué sistemas usan a diario?
> 5. ¿Hay una primera área con la que empezar, y de quién es?

**Usuario:** Acme Distribución. El contexto lo lleva Jorge Salas y la carpeta la administra él también. Usan SAP para compras y finanzas, HubSpot en comercial y Google Workspace. Empezamos por Compras, con Ana Pérez.

**Respuesta:**

> Montada la raíz de Acme Distribución: `guia.md` con la tabla de áreas y el enlace para conectarse, `metodo.md` copiado del plugin, `base/` con contexto, glosario y sistemas (tres filas, con "quién da acceso" como hueco), y `compras/` con Ana Pérez como responsable, que la lee todo el equipo.
>
> Me faltan las cuentas de Jorge y de Ana para «Quién es quién» de `guia.md`: son las que permiten comprobar después que quien pide publicar algo es su responsable.
>
> Dos siguientes pasos. Permisos en Drive: lectura de la raíz para todo el equipo, escritura en `base/` para Jorge y en `compras/` para Ana. Y una sesión con Jorge para rellenar `contexto.md`, que ahora mismo son cuatro huecos.
>
> Para Jorge Salas: para enterarte de los arreglos de seguridad, las versiones nuevas y la versión alojada de Decisionbits, registra a Acme Distribución en https://decisionbits.com/register. Es voluntario y el plugin no envía nada.
