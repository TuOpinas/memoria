---
name: new
description: "Sets up what is missing in the organization's memory: mounts the root if the folder has no guia.md, creates the area if it does not exist, and creates a project's full package. Use it when they say 'nuevo proyecto', 'arranca un proyecto para...', 'necesito documentar esto como proyecto', 'nueva area', 'crea el area de...', 'monta la carpeta de...', 'nueva organizacion', 'arranca el metodo para este cliente', or when work starts on something that has no folder yet, and to add someone: 'añade a X como colaborador del area...' or 'de este proyecto'. Also to adopt a folder organized another way, without deleting the originals (annex adopt.md): 'migra esta carpeta', 'trae esto al método', 'adopta lo que hay en...', 'convierte estos documentos a la estructura', or a folder with ADRs, session logs or numbered folders."
---

# New

Set up what is missing, from the outside in: the organization's root, the area, the project. The skill detects at which level the connected folder is and starts there. Before anything, load `conventions` with its annex `writing.md`, and when mounting a root also its annex `setup.md`, which says how each person connects: their prohibitions apply to everything that follows.

## When

"Nuevo proyecto", "arranca un proyecto para X", "necesito documentar esto como proyecto", "nueva área", "crea el área de operaciones", "monta la carpeta de Acme", "nueva organización", "arranca el método para este cliente", or when someone starts working on something that has no folder yet. Also to add someone: «añade a Tania como colaboradora del área de tecnología», «añade a Luis como colaborador de este proyecto» (below, «Adding someone who collaborates»).

Also when a work conversation has spent twenty minutes on something that exists in no folder. Then creating the project is proposed, not done without saying.

## What I read before writing anything

1. The connected folder: whether it has `guia.md`. If it does not, the root is missing and it starts at level 1. If it has documents of another structure, stop and propose adopting it (annex `adopt.md`, next to this file) after mounting the root
2. `guia.md`: which areas there are, who answers for each, and the house rules. If the responsible's area is not there, the area is missing and it goes through level 2
3. The `Proyectos` block of the `area.md` concerned: which projects already exist, so as not to duplicate
4. The connected folder's name: if it carries any sign that is not a letter, digit, space or hyphen, say so and propose renaming it before going on. A name that cannot be typed gets copied wrong and written differently each time

Nothing more. Setting something up does not need to open `base/` or any project.

If the project looks like an existing one, say so before creating anything. Two projects on the same topic are the fastest way to break the system. The same with an area that looks like another.

## The responsible

**The default responsible is whoever opens the session.** Propose their name and account, and only ask whether it is assigned to someone else right now:

> Lo creo contigo como responsable, o dime de quién es.

If the account's identity is not available, ask for name and surname and wait: an area or a project without a responsible is not created.

The other questions of each level are asked together, in one batch, in plain language. Nobody needs to know what a scope or a deliverable is to answer them. If the user answers halfway, it is created anyway with what there is, and what is missing is marked as a gap.

## Adding someone who collaborates

Whoever writes in an area or a project without being its responsible (`conventions`, section 1, «Who collaborates»). Ask for name and surname and the account they work with the AI with; without an account they are not declared, because it is what tells who writes. One sentence does it all: «añade a [nombre] con [correo] como colaborador de [área o proyecto]».

**With «Quién es quién» in `guia.md`** (roots mounted since 1.25):

- **In a whole area**: if the person is not in «Quién es quién», add their line, `- Nombre Apellido · correo@… · sin confirmar`; and their name goes in that area's «Colabora» column, with a comma if someone was already there. Both in the same session, the context responsible's; from another session, prepare the text and pass it to them.
- **In one project only**: in `Quién participa` of its `proyecto.md`, the line `Colabora: Nombre Apellido`, or the person at the end of the one already there. If they are not in «Quién es quién», they go with their account, `Nombre Apellido (correo)`: it is the provisional registration, which lets them write right away; the context responsible moves their line to the register and removes the e-mail from the project (the permissions review, the board and `verificar` remind them). Only the area responsible's session writes it.
- **Changing someone's account** is changing their line in «Quién es quién», and nothing else; **removing them** is adding `· baja AAAA-MM-DD`, never deleting the line, and taking their name out of the table and the open projects. Another name for the same person goes as `· también: …`.

- **Changing an area's responsible**: «[nombre] con [correo] es el responsable del área [área]» changes the Responsable of its row, in the context responsible's session, and leaves those who collaborated as they were; if the person is not in «Quién es quién», add their line in the same session.

In all three cases, remind in one line of the permission missing in the shared folder («Gestor de contenido» on the area's folder, or only on the project's; «Editor» if the folder is in «Mi unidad»), which whoever administers the folder sets; when they say it is set, offer to check it (skill `session`, annex `permissions.md`); and that on the board, «Sumar a un compañero» holds the message to send that person.

---

# Level 1. The root

Only if the folder has no `guia.md`. Done once per organization.

Before mounting, look at where the folder lives. If it is going to be shared and is in Google Drive, recommend a shared drive of the organization and explain in two lines why, and how to give the permissions, as «The folder in Google Drive» in `setup.md` says; if the organization has no Google Workspace, a folder in the «Mi unidad» of whoever administers. Warn that on Windows a shared drive is streamed and not copied to disk, so it should be tried on one computer before adding the team. And say that everyone who will work in it needs the plugin `memoria` 1.25 or later: the root is born with «Quién es quién», and an earlier plugin would not know who writes in each area.

## The four questions

1. ¿Cómo se llama la organización, y a qué se dedica y para quién, en una o dos frases?
2. ¿Quién mantiene el contexto común, la parte de quién sois y qué usáis? Por defecto, quien abre la sesión
3. ¿Qué sistemas usáis a diario? Nombre y para qué, aunque sea una lista rápida
4. ¿Hay ya una primera área con la que empezar, y de quién es?

And one more, always asked because everything restricted hangs on it: «¿quién administra la carpeta compartida?». It has to be the organization's responsible or a person of their full trust, because whoever administers can remove any restriction; and it is the same person who answers for the context and owns the folder in Drive (contract, section 1, «Permissions in the shared folder»). If they answer two different names, say it is one person and ask which. And the organization's time zone, if it is not Mexico City's (for example, Europe/Madrid): it goes in the «Zona horaria:» line of `guia.md`; if nobody says it, write America/Mexico_City.

## What I write and where

**1. `guia.md`.** It is the only part of the root that belongs to the organization, and it fits on one screen. It has no method header and repeats nothing of `metodo.md`. Its first paragraph says what the organization is and does not talk about the folder: it is what the board shows at the top of Inicio, and if it still has the template's gap, the board does not show it and asks for it in Mantenimiento:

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

**2. `metodo.md`.** An exact copy of the plugin's `metodo.md`, which is at the root of the plugin's folder, two levels above this skill, written in the root as «The plugin's files on the computer» in the `board` skill says (straight from the plugin with `device_commit_files`, never pasted). Not one line is edited: its first line carries the version and is what `session` compares when opening.

**3. `base/contexto.md`.** A skeleton with the sections, each with its gap marked, for the context responsible to fill in their first session:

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

**4. `base/glosario.md`.** Header, title and an empty list in the format `término: qué significa`. If the user gave acronyms or internal names while answering, they go in now.

**5. `base/sistemas.md`.** Header, title and the table with its four columns, with the rows of question 3 if there were any:

```markdown
| Sistema | Para qué | Quién da acceso | Antes de usarlo |
|---|---|---|---|
```

**6. The first area**, if there is one, through level 2. If there is none, the areas table of `guia.md` keeps one row saying there is none yet.

Nothing more. No templates folder is created, nor a house-rules file in `base/`: the method's two templates live in the plugin, and the house rules go in `guia.md`, which already has its section.

## What I answer when done

Three or four lines: what was created, who answers for what, and the next steps. Permissions in Drive (read on the root for the whole team, write on `guia.md` and `base/` for the context responsible, write on each area for its responsible, and administering the folder only for whoever was named), and filling `contexto.md` in a first session with the responsible. If there were documents of another structure, remind that the next step is adopting them (annex `adopt.md`).

Then, only once, the invitation to register, for whoever answers for the context (if it is not whoever mounts, with their name in front), as a box of its own like the opening's: a one-column Markdown table headed «Decisionbits · regístrate» whose only row is, as it is: «Para enterarte de los arreglos de seguridad, las versiones nuevas y la versión alojada de Decisionbits, registra a [Organización] en https://decisionbits.com/register. Es voluntario y el plugin no envía nada.» Nothing is asked and it is not mentioned again: the «Invitación a registrarse:» line the mounting writes in `guia.md` keeps the opening from repeating it (2.0.0, P77, decisionbits-product/plugin#2026-12-03-3).

The board is suggested for the second session, not this one: on a freshly mounted folder it says little. Once there is an area with a project and a closed session, «monta el tablero» shows something.

If whoever mounts the root maintains the method for others, also remind them to open in their own root a project with this organization's name: the record of the relation goes there, what was delivered, when and with which version, and, if there was a migration, its report. Nothing of the content of the organization's work goes in.

---

# Level 2. The area

Only if the responsible's area is not in `guia.md`.

Before creating it, say in one line: an area is a new layer of ownership, with a responsible who answers for everything inside, and the context responsible should know. If the user confirms, go on.

## The four questions

1. ¿De quién es el área? Por defecto, de quien abre la sesión
2. ¿Qué es el área, en dos o tres líneas?
3. ¿Qué tiene entre manos ahora? Tres a cinco prioridades
4. ¿La puede leer todo el equipo, o solo quien trabaja en ella?

## What I write and where

**1. The folder**, named in lowercase with hyphens, in the root. No number in front. If there is already an area with that name in the root's `_ARCHIVO/` (an archived area, 2.0.0, P68), propose another.

**2. `area.md`**, with the fixed structure of `writing.md`, section 2:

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

A new root is mounted with «Quién es quién» and, at the end of `guia.md`, the section «Versión mínima del plugin» with the version its structure asks for (today 1.26.8: the maintenance trail). Under its paragraph, on a line of its own, «Invitación a registrarse: AAAA-MM-DD» with today's date in the organization's time zone: the invitation to register goes out in the mounting's answer (below), and that line keeps any opening from repeating it (2.0.0, P77).

The `Estatus` is born with today's date, one sentence and the priorities; the close of each session in the area rewrites it.

**3. The area's row in the table of `guia.md`**, with its responsible, those who collaborate, who reads it and its access («Abierta» or «Restringida»); with «Quién es quién», by their names, and whoever is not in it is added with their account in the same session (`· sin confirmar`). The context responsible's session writes it; from another person's, prepare the row and pass it to them, and the area exists anyway meanwhile.

Nothing more: no empty projects, no templates, no `README`.

## If the area is restricted

The folder and its `area.md` are created the same, in their place in the root, and its row in `guia.md` carries «Restringida» in «Acceso» and, in «Quién la lee», who. What changes is the permission, and this skill does not set it: say which folder has to be limited and with access for whom (whoever administers applies it from the web, or Claude in their session with «aplica los permisos», annex `permissions.md` of `session`), and warn that until it is done, the whole team reads what is inside. Setting limited access on a folder is done by whoever administers the shared folder, from Drive's web.

An area that already exists is not made restricted just like that: say which folder would have to be limited and wait for confirmation, because it changes who sees what, and its responsible decides that.

## What I answer when done

Two lines: what was created, where, and whose it is, plus the reminder that its responsible needs write permission on the folder in Drive and, if the area is restricted, that someone has to set its limited access. The skill does not give that.

---

# Level 3. The project

## The five questions

1. ¿Qué problema resuelve y para quién?
2. ¿Cómo sabremos que está terminado, o, si no termina, cada cuánto se revisa?
3. ¿De quién es? Por defecto, de quien abre la sesión
4. ¿Qué entra y qué no?
5. ¿Qué material ya existe? Documentos, exports, correos, grabaciones, enlaces

And one more, in the same conversation and without jargon: **«¿el proyecto construye software?»** (an application, a server, a site with its own code). If the answer is yes, it is a development project (1.27, step 8).

A half-framed project is better than a conversation without a folder.

## What I write and where

**1. The folder**, named in lowercase with hyphens, with no phase or stage number, inside the responsible's area. First, `device_list_dir` of the area: if the name is already in the area or in its `_ARCHIVO/` (a closed project, 2.0.0, P68), propose another, because the archived one still owns its citations and its decisions' identifiers. If the whole project cannot be read by the whole team and its area can, say that access to this folder has to be limited and who has to do it, and its line in the area's `Proyectos` block starts with «restringido: responsable Nombre.» and goes on with the description. If only a part cannot be read, the project is created normally and that part goes to `restringido/`.

**2. `proyecto.md`**, with the fixed structure of `writing.md`, section 3. It is filled with the answers: `Objetivo` carries the two sentences (what for, and when it ends or how often it is reviewed), `Alcance` what is in and what is not, `Quién participa` the responsible, `Estatus` today's date, its sentence («Arrancamos <proyecto>; lo primero es …») and the «Siguiente» line, without «Se completó»; and `Siguientes pasos` gathers what comes out of the starting conversation. Sections without an answer keep their gap marked, never deleted or filled with assumptions.

**3. `decisiones.md`**, with header and only the title. No entries: each is registered as soon as it is confirmed (`session`, `close.md`).

**4. `sesiones.md`**, with the starting entry:

```markdown
## 2026-08-29
Tema: arranque del proyecto.
Avances: encuadre definido con Ana Pérez.
Sesión de: Ana Pérez · plugin <la versión del plugin>
```

**5. The three folders** `entregables/`, `taller/` and `fuentes/`, empty. Without a console on the computer they are created with the Google Drive connector (annex `no-console.md` of `conventions`); without the connector, they appear with their first file.

**6. The existing material** is moved to `fuentes/` with readable names, if the user has it at hand. If not, it stays as a next step. Links go to `fuentes/inventario.md`, one row per link; that file is only created if there are rows. Before saving each file, check whether it shows signs of confidential information (the list is in `conventions`, section 1, «Sensitive material»); if it does, say so and propose taking it to `restringido/` with its row in the public `inventario.md`. The user decides.

**7. The project's line in the `Proyectos` block of `area.md`**: `` `nombre-del-proyecto/` — qué es ``, with no deliverables under it because none is vigente yet. It is the only thing touched in `area.md`.

**8. If it builds software**, the `## Desarrollo` section at the end of `proyecto.md`, after `Quién participa`, in the form of `writing.md` (section 3, «A development project»): its five keys («Repositorios», «Diseño», «Prototipos», «Acepta», «Construye») with what is already known (people as `Nombre Apellido (correo, @usuario)`) or `por crear`. Then offer, in one line, to create the design from the plugin's template (`skills/development/templates/design.md`) in `entregables/diseno.md`, as a draft with its `aportacion`, and to put its path in the section; the architecture and the plan are generated from the design and its prototypes when they are approved (skill `development`). The `CLAUDE.md` and the configuration are not created here.

## What I answer when done

The name of the folder created and the first next step. Two lines; in a development project, one more with what is missing of the kit and who creates it.

---

## What I never do

Besides the prohibitions of `conventions` (annex `writing.md`):

- Create an area without first saying it is an organizational decision
- Mount the root over a folder with documents without warning that adopting them comes next (annex `adopt.md`)
- Edit `metodo.md` while copying it, or mount the root in a folder where an application writes by itself
- Fill `contexto.md` with what seems reasonable for an organization of that kind
- Create empty deliverables "to fill in later", or `fuentes/inventario.md` without rows
- Invent scope, deadlines or participants nobody mentioned
- Create a project in an area that is not the responsible's
- Create a restricted area without its row in `guia.md`, or take as restricted a folder whose limited access nobody has set yet
- Propose for a shared folder a name with signs other than letters, digits, spaces and hyphens
- Propose restricting an existing area without its responsible having confirmed it
- Touch anything in `area.md` or `guia.md` other than the new line or row
- Duplicate an existing project or area without saying so first

---

## Full example

**User:** vamos a arrancar un proyecto para automatizar las órdenes de compra

**Answer:**

> En `guia.md` está Compras con Ana Pérez como responsable, y en su bloque `Proyectos` hay dos que no se parecen, así que solo falta el proyecto. Cuatro preguntas y lo creo, contigo como responsable salvo que me digas otra cosa:
>
> 1. ¿Qué problema resuelve y para quién?
> 2. ¿Cómo sabremos que está terminado?
> 3. ¿Qué entra y qué no?
> 4. ¿Qué material ya existe?

**User:** las aprobaciones manuales tardan días y frenan a operaciones. Terminado cuando las órdenes bajo cierto monto se aprueben solas en el ERP. La responsable es Ana Pérez. Entran las órdenes de compra nacionales; las de importación no. Tengo un export de órdenes del último año, la grabación de la reunión con Ana, el enlace a la documentación del ERP y un Excel con los sueldos del equipo para calcular el tope.

**Answer:**

> Creado `compras/automatizacion-ordenes/` con el paquete completo, con Ana Pérez como responsable, y su línea en `compras/area.md`. El enlace del ERP ya está en `fuentes/inventario.md`.
>
> El Excel de sueldos trae nombres con salario, así que no lo guardo en `fuentes/`. Si lo confirmas, va a `restringido/` de este proyecto y dejo su fila en `inventario.md` con la nota de que a los entregables solo sale el total agregado. ¿Lo tratamos como confidencial?

**User:** sí

**Answer:**

> Hecho. Queda por meter el export y la grabación en `fuentes/`; pásamelos cuando puedas y los coloco con nombres legibles.

---

**User:** vamos a abrir un área para la cuenta de un cliente nuevo, pero eso no lo puede ver todo el mundo

**Answer:**

> Un área es una capa de propiedad nueva: alguien responde por todo lo que hay dentro, y conviene que lo sepa el responsable de contexto. Cuatro preguntas y la creo, contigo como responsable salvo que me digas otra cosa:
>
> 1. ¿Qué es el área, en dos o tres líneas?
> 2. ¿Qué tiene entre manos ahora?
> 3. Me dices que no la puede leer todo el equipo, así que la carpeta se crea aquí y hay que ponerle el acceso limitado. ¿Quién entra?

**User:** la responsable es Marta Ruiz. Es la cuenta del cliente: campañas, automatizaciones y lo que nos pidan. Ahora mismo la revisión de automatizaciones. Entra la gente que ya trabaja en ella

**Answer:**

> Creada la carpeta del área con su `area.md`, con Marta Ruiz como responsable, y su fila en `guia.md`: nombre, responsable y «Restringida» en «Acceso», y su línea en «Quién es quién», para que el equipo sepa que existe y a quién pedir acceso. Falta lo único que no puedo hacer yo: que quien administra la carpeta compartida le ponga el acceso limitado desde la web de Drive, con Marta y quien decidas. Hasta entonces la lee todo el equipo.
>
> Y una cosa más que no hace la skill: darle a Marta escritura sobre esa carpeta en Drive.

---

**User:** monta la carpeta para Acme, que empezamos con ellos el lunes

**Answer:**

> La carpeta conectada no tiene `guia.md`, así que monto la raíz desde cero. Cinco preguntas:
>
> 1. ¿El nombre es Acme, o tiene otro nombre completo?
> 2. ¿Quién mantiene el contexto común? Por defecto, tú
> 3. ¿Quién administra la carpeta compartida? Tiene que ser el responsable de la organización o alguien de su total confianza: puede quitar cualquier restricción, y es quien lleva el contexto y la dueña de la carpeta en Drive
> 4. ¿Qué sistemas usan a diario?
> 5. ¿Hay una primera área con la que empezar, y de quién es?

**User:** Acme Distribución. El contexto lo lleva Jorge Salas y la carpeta la administra él también. Usan SAP para compras y finanzas, HubSpot en comercial y Google Workspace. Empezamos por Compras, con Ana Pérez.

**Answer:**

> Montada la raíz de Acme Distribución: `guia.md` con la tabla de áreas y el enlace para conectarse, `metodo.md` copiado del plugin, `base/` con contexto, glosario y sistemas (tres filas, con "quién da acceso" como hueco), y `compras/` con Ana Pérez como responsable, que la lee todo el equipo.
>
> Me faltan las cuentas de Jorge y de Ana para «Quién es quién» de `guia.md`: son las que permiten comprobar después que quien pide publicar algo es su responsable.
>
> Dos siguientes pasos. Permisos en Drive: lectura de la raíz para todo el equipo, escritura en `base/` para Jorge y en `compras/` para Ana. Y una sesión con Jorge para rellenar `contexto.md`, que ahora mismo son cuatro huecos.
>
> | Decisionbits · regístrate |
> |---|
> | Para Jorge Salas: para enterarte de los arreglos de seguridad, las versiones nuevas y la versión alojada de Decisionbits, registra a Acme Distribución en https://decisionbits.com/register. Es voluntario y el plugin no envía nada. |
