# Writing in the folder

Annex of the contract (`conventions`). It gathers what is needed to write in a project and in its area: the structure of `area.md` and of `proyecto.md`, the formats of the records, the header, the rotation and the prohibitions. It is loaded before any writing in the folder. To close a session, register a decision mid-session (1.26.4) or write an area's `Estatus`, this annex is enough; to create an area or a project, save or publish a document, move material, migrate or set up a root, the whole contract is loaded as well (`SKILL.md`, beside this file). If the folder is connected but the computer's shell does not see it, writing also follows the annex `no-console.md`, beside this file, which is read before the first writing. The sections carry the number they have in the contract, and those cited without being here (1, 6, 7, 11, 12) are the contract's.

## 2. Structure of `area.md`

Fixed, because several skills read and write in it. It answers the same questions as the project and in the same order: how it is going, what it is, what it holds, who. The order of the sections is this one at both levels; a missing section is created in its place.

```markdown
# [Nombre del área]

## Estatus
AAAA-MM-DD · **[Cómo está el área, en una frase.]**
- **Se completó:** [lo terminado en el área desde el estatus anterior]
- **Siguiente:**
  - [una prioridad del área, con quién; de tres a cinco, una por línea]
- **Falta decidir:** [qué, y quién lo decide]
- **Preocupa:** [lo que puede salir mal]
- `nombre-del-proyecto/`: [cómo va, en una frase]

## Qué es
[Dos o tres líneas]

## Proyectos
- `nombre-del-proyecto/` — qué es
  - nombre-del-entregable — [su aportacion] · actualizado AAAA-MM-DD

## Quién participa
Responsable y colaboradores: en la tabla de áreas de guia.md.
```

`Estatus` is the area's executive summary, with the structure and the voice of the project's `Estatus` (section 3): the date it was written, the sentence in bold, «Se completó» and «Siguiente» always, «Falta decidir» and «Preocupa» only if they have something, and then one line per active project of the area, which says how it is going, not what it is (the `Proyectos` block says that). «Siguiente» holds the area's priorities, one per line under it, in order: they are rewritten in each `Estatus`, so they do not grow old; the board numbers them and lets them be marked done. Closed projects get no line, and restricted ones neither: nothing is said of them beyond their name, which is already in `Proyectos`. Since the whole team reads `area.md`, in the folder and on each one's board, it carries nothing from `restringido/` and no personal data, even if the session that writes it read them. `new` writes it first when creating the area, with the date and only «Siguiente», and it is rewritten by the close of a session in that area, or by a session when its responsible asks «actualiza el estatus del área»; it is rewritten whole each time and carries no history: what happened is in the projects' records. If it does not exist, the area has no status yet; it is not written by hand.

The `Proyectos` block is the area's context index: one line per project and, under it, one line per `vigente` deliverable. The deliverable's line says what its key `aportacion` says (section 5), copied as is, so the index and the document do not say two different things; if the deliverable lacks it, it carries a line on what it is until it has one. A closed project takes only its line, without breakdown. The line of a restricted project starts with «restringido: responsable Nombre.» and goes on with its description (`` - `ronda/` — restringido: responsable Beto Prueba. Ronda de inversión ``): the name is the only thing whoever cannot read it sees, and the board and the opening take it from there. It is written by the session close, the publication of a deliverable and the creation of projects, not by a person, and `verify.sh` warns if a project or a vigente deliverable is missing. No tool regenerates it: the projects' descriptions are what make the index useful, and a list rebuilt from file names says less than the one there was. It is the first thing any skill reads before opening a file of the area.

`Quién participa` does not repeat the responsible or the collaborators: the areas table of `guia.md` says it, and that is what decides who writes (1.26). It carries the line «Responsable y colaboradores: en la tabla de áreas de guia.md.» and, under it, what is not in the table (who consumes the area, an outside person the team works with, `Nombre Apellido (Organización)`).

## 3. Structure of `proyecto.md`

Fixed, because several skills write in it:

```markdown
# [Nombre del proyecto]

## Estatus
AAAA-MM-DD · **[Lo último que se completó, y lo que sigue y cuándo.]**
- **Se completó:** [lo terminado desde el estatus anterior, con su fecha, y para qué sirve ya]
- **Siguiente:** [hasta tres pasos, cada uno con quién y para cuándo]
- **Falta decidir:** [qué, y quién lo decide]
- **Preocupa:** [lo que puede salir mal]

## Objetivo
[Dos frases. Qué problema resuelve y para quién; y cuándo termina, concreto y comprobable, o cada cuánto se revisa si no termina.]

## Alcance
Entra: [para qué es el proyecto, en pocas líneas]
No entra: [lo que queda fuera]

## Siguientes pasos
- [Diez tareas como mucho]

## Quién participa
Responsable: [nombre] ([área])
Colabora: [nombre y apellido], solo si alguien colabora en este proyecto sin colaborar en el área
Lo lee: [nombre y apellido], solo si el proyecto, o su restringido/, lo lee alguien que no escribe en él
```

The names are those of «Quién es quién» in `guia.md` (contract, section 1). Someone who collaborates and is not there yet goes as `Nombre Apellido (correo)`, the provisional registration: they write from now on, and the responsible of context moves them to the register.

The sections go in this order, the same pattern as the area (section 2): how it is going, what it is, what it holds, who.

**The scope is short and fixed** (shared-memory/plugin-memoria#2026-12-01-4). «Alcance» says what the project is for, in a few lines, and everything else is checked against it: a piece, a suggestion or a review finding says which line of the scope it serves, and what serves none is «outside the scope». It changes only by a decision that says it extends it, shown before going on (section 4).

**«Siguientes pasos» holds at most ten tasks**: the next ones, not every idea, in order of priority. What is done leaves and two that are one become one. A new task is always weighed against the ten that exist (decisionbits-product/method#2026-12-02-9): when it does not fit, the session proposes which one leaves, with its reason (it is done, two are one, or it is for later), and asks once; it never leaves the new one out on its own. What leaves for later goes, with the yes, to a note in the project's `taller/`, written like any other document; no task names it. A project already beyond ten is put in order with the person, when they want; until then only a new task is weighed, and it enters in place of one the session proposes to take out. The cap never blocks a close.

Each line of `Siguientes pasos` is a **tarea**: that is what it is called when talking with the person, on the board and in what is written outside that section (1.24); the section keeps its name.

`Estatus` and `Siguientes pasos` are the only two sections the session close rewrites. The rest changes little and only at the responsible's request.

`Estatus` is the status for whoever will not read further: the first thing the board shows and what Claude answers when someone asks how it is going. The session close writes it from what happened in the session, and replaces it whole each time. If the close asks for the yes (because it brings decisions or questions), it shows it with its bold sentence, and whole if asked; if not, it writes it without asking (`session`, `close.md`, «The short close», 1.26.4). It answers four questions: what was completed, what comes next, what is left to decide and what is a concern. Five lines at most. The first starts with the date it is written and goes on with the sentence in bold: the last thing completed and the next thing that happens and when, in a person's language, not a file's. «Se completó» and «Siguiente» always go (if nothing was completed in the session, «Se completó» says the last thing finished and when; when a project starts, only «Siguiente»); «Falta decidir» and «Preocupa», only if they have something. Each line, of one or two sentences, with people's names and absolute dates («el 19 de octubre», never «el lunes»), without paths or identifiers. What does not apply is left out: «nada» is not written. The whole team reads it, in the folder and on each one's board: it carries nothing from `restringido/` and no personal data, not even in «Preocupa». It is not a history: what happened is in `sesiones.md` and in `decisiones.md`, and lasting context (where something lives, since when work is done this way) goes to `Alcance` or to a file in `taller/`. A project without `Estatus` is still valid: its next close writes it.

`Responsable`, in `Quién participa`, answers for the whole project: for its deliverables and its decisions, and is the one who asks to publish. Whoever collaborates registers the decisions of their own work, and the responsible can replace them (section 1, «Who collaborates»). If a given document has another responsible, the first line of that document's body says so, not the header.

Who consumes a project is said by the `Afecta a:` and `basado_en` lines that name it.

### A development project (1.27)

A project that builds software carries at the end of `proyecto.md`, after `Quién participa`, the optional section `## Desarrollo` (2.0.0, tecnologia/metodologia-desarrollo#2026-12-01-2). Its presence is the mark: with it, the opening says what the development kit is missing (skill `development`), and a project without it sees nothing new. One line per key, in this order, each separated from the next by a blank line:

```markdown
## Desarrollo
Repositorios: organización/repositorio · organización/otro

Diseño: area/proyecto/entregables/diseno.md

Prototipos: area/proyecto/entregables/prototipo.html · https://enlace

Acepta: Nombre Apellido (correo, @usuario)

Construye: Nombre Apellido (correo, @usuario) · Otra Persona (correo, @usuario)

Audita: Nombre Apellido (correo, @usuario)

Recibe: Nombre Apellido (correo)
```

- **The keys** are written as they are, in Spanish, whatever the project's language, and compared without accents or case; several values are separated by ` · `. Five are required («Repositorios», «Diseño», «Prototipos», «Acepta», «Construye»); «Audita» (which may say `nadie`) and «Recibe» are optional. Something is missing when its line is missing, says `por crear` or its file does not exist; a prototype may be a link. Any other key is ignored without error.
- **What lives at a fixed path** has no line: the plan, the architecture and the follow-up are `entregables/plan.md`, `entregables/arquitectura.md` and `entregables/seguimiento.md` of the project, and the configuration the audit reads, `entregables/configuracion.md`. A section from before 2.0.0 that still says «Plan:» or «Seguimiento:» keeps that path.
- **Each person** is `Nombre Apellido (correo, @usuario)`, without the GitHub user if they have no account. They may be someone outside «Quién es quién»: these lines give no permission to write, which `guia.md` and `Quién participa` still give.
- **The roles**: whoever accepts approves the design, the prototypes, the plan and each piece's scenarios, decides at the checkpoints, reviews what is delicate and merges, and merging is the yes; whoever builds builds with Claude, by blocks of pieces in a pull request; whoever audits looks afterwards and stops nothing; whoever receives is who each phase is delivered to. One or two people may hold every role (tecnologia/metodologia-desarrollo#2026-11-19-5).

The section is written by the person, by the `new` skill when creating the project, or by the `development` skill with a yes; never by the close. In a development project the code's tasks are the plan's **pieces**: they are not copied to `Siguientes pasos`, which stays for what is not code. The kit's templates are in `skills/development/templates/` of the plugin.

### A closed project

When what the second sentence of `Objetivo` says is fulfilled, the responsible asks for it and the `Estatus` is left in one line, the date and the bold sentence, which starts with **«Proyecto terminado el AAAA-MM-DD.»** and says how it ended. From then on the project does not evolve: its files keep the state they have, its `Siguientes pasos` says no task of its own is left, and its folder moves to `<area>/_ARCHIVO/<proyecto>/` (contract, section 2; plugin 2.0.0).

A project that will not meet its objective is closed too, without staying in view forever: **«Proyecto archivado sin terminar el AAAA-MM-DD.»**. It is one of the three ways out of a stalled project (thirty days or more without a session, with open steps and without «en pausa»), which its responsible chooses: take it up again; pause it, with «en pausa», the reason and a review date in its `Estatus`; or archive it unfinished. The third belongs only to its responsible and goes with their decision, in the same writing, which says which steps are dropped and which move to which project. For everything else it counts as closed.

What changes is the index. In the `Proyectos` block of its `area.md` **a closed project takes one line and does not break down its deliverables**, and the area's `Estatus` gives it no line. Whoever needs the detail opens its `proyecto.md`.

A closed project is not deleted or taken out of the root: it moves to its area's `_ARCHIVO` without changing its name. It is still cited by its `area/proyecto`, its vigente deliverables are still consumed and its `decisiones.md` still explains why things are as they are. Reopening it is putting its folder back in its place, with an `Estatus` that no longer closes it.

### Timeframes: in time of work with AI

When how long something takes is said («para cuándo» in `Siguiente`, a work proposal, a plan), it is estimated in the time it really costs working with the AI, in sessions or in hours, not in what a team of people would take without it: building, drafting or reviewing something bounded almost always fits in one session. What lengthens a job is what waits for a person (to test, approve, answer, sign or do something in another tool), and that is said apart, with who and since when. When in doubt, give what fits in the next session and what is left waiting for someone, without inventing dates. In `Siguiente`, «para cuándo» is the date of the next planned session if there is one, and if not, «cuando <persona> <haga X>»; never an estimated end date.

### The voice of the `Estatus`

It is read by someone short of time who will not open anything else, in the project and in the area. The first sentence states the fact, it does not announce it, and every word that can be deleted without losing information goes. People with names, absolute dates, no adjectives and no paths. The first sentence does not start with the name of the area or the project, which is already in the title of everything that shows it, and does not say «hoy», «ayer» or «esta semana»: it is read days later, and the date already goes in front. To write a `Estatus`, this paragraph is enough.

### People from outside

A person from outside the organization (from a client, a supplier, a partner) is written «Nombre Apellido (Organización)»: at least once in the `Estatus` or in `Siguientes pasos` of the project that names them, and always in `Decidió:` when they decide. After that, in the same text, their name is enough. It is the only way the board recognizes them and groups them by organization in «Con otros»: it does not guess people from capital letters, so «Ana Ruiz» without parentheses does not show, and «Sistema Nuevo Contable» is nobody. Someone from the organization is written with first name and surname, without parentheses; an e-mail never goes in these texts. If their organization is not on record, ask: it is not invented.

### What the close keeps and what it does not

It holds as well for a decision registered mid-session (1.26.5): it goes through this filter before being shown.

**Always**: the session's entry; the confirmed decisions, with their why and what was discarded; `Estatus` and `Siguientes pasos` up to date; the state of each deliverable that was touched (its header and its row in `area.md`).

**Never**:
- A **live value**: what changes without anyone editing the memory (a balance, a list price, how many records a system holds, a ticket's state). It is looked up at its source when needed; a figure that is kept carries date and source (prohibition 13).
- What **can be looked up in a source**: where it is gets cited, it is not copied.
- **Credentials**, nor personal data the work does not need.
- What the session itself **tried and discarded without reaching a decision**: an attempt, a draft thrown away, an error fixed in the same conversation. What was discarded when deciding does go, in `Descartado`.

When in doubt whether something deserves to stay, ask; nothing is kept just in case.

## 4. Living or record, never both

**A living file is rewritten** and always reflects the present. Nobody needs to read its history to understand it.

**A record only grows.** New entries go on top and earlier ones are never edited, not even to correct. If a decision changes, a new entry is added with the line `Reemplaza:` pointing to the earlier one.

A record never lives inside a living file, because the first rewrite erases it.

**The date of an entry, and that of `actualizado`, is the day's in the organization's time zone** («Zona horaria:» of `guia.md`; the TODAY line of `open.py`), not that of the console's or the container's clock, which run in UTC and in the afternoon already say tomorrow. An entry dated tomorrow puts the record out of order: it stays above today's entries written afterwards, and `close.py` rejects it.

### Format of `decisiones.md`

One for all projects:

```markdown
## AAAA-MM-DD · Título que dice la decisión en una frase
Decidió: Nombre Apellido
Por qué: … (puede ser más de un párrafo)
Descartado: …
Reemplaza: area/proyecto#AAAA-MM-DD · su título
Afecta a: entregables/x.md · otra-area/proyecto (qué le cambia, en media línea)
```

**What is registered as a decision** (shared-memory/plugin-memoria#2026-12-01-4). A decision is registered only when it changes the scope, is hard to reverse, affects another project or person, or replaces an earlier one. The rest of what is chosen while working (how a text is worded, which of two equivalent fixes, the order of today's tasks) goes in «Avances» of the day's log entry, in one line, and is not shown for a yes. A decision that extends the scope says so in its title, and the same close rewrites «Alcance» with it.

The lines go in this order and only those with something to say are there: `Descartado`, `Reemplaza` and `Afecta a` are optional. `Afecta a` always goes last, because it is the one that warns other projects.

A decision that replaces an earlier one adds `Reemplaza: <identificador de la sustituida> · <su título>` (the earlier one is not edited: it stays in the record). Each decision carries one `Reemplaza:`: what changes two earlier decisions is registered as two, each replacing one whole (decisionbits-product/method#2026-12-02-10). One that changes an earlier one only in part replaces it whole too, and its `Por qué` says what it keeps of the replaced one and what no longer holds (method#2026-12-02-8); a decision is never changed by a sentence in another's why. To disagree with another project's decision, its responsible is told and, if they change it, they register a decision that replaces it. Entries of older roots with `Cuestiona a:`, `Responde a:` or `Planteó:` stay as they are and are read as plain text.

**Identifier of an entry.** Each entry of `decisiones.md` is cited as `area/proyecto#AAAA-MM-DD`, the date of its heading. If that day has more than one in the same `decisiones.md`, the oldest is `#AAAA-MM-DD` and the next ones `#AAAA-MM-DD-2`, `-3`, counting from the lowest, which is the oldest. It is deduced from the record: it is not written in the heading, and since entries are neither edited nor reordered, it never changes. An entry without a valid date in its heading has no identifier and cannot be cited. Within the same project `#AAAA-MM-DD` is enough.

When someone from outside the organization decides (a client, a supplier, a partner), `Decidió: Nombre Apellido (Organización)` («People from outside», section 3): the board separates those who decide from inside and from outside, and groups the outside ones by organization.

A decision recovered when migrating that nobody has confirmed yet carries `Decidió: Nombre Apellido (pendiente de confirmar)`. Its responsible confirms it with a new entry that accepts it or changes it; the recovered one is not edited.

An entry has just enough to understand what was decided and why without opening anything else. The analysis behind the decision (options, tables, figures) does not go in the entry: it goes to a deliverable of the project and the entry cites it in `Afecta a` or in `Por qué`.

`Afecta a` carries paths relative to the project for what is inside it, and `area/proyecto` when the decision touches another project of the root, or `area/` when it touches a whole area, which warns in any of its projects. Each destination may take after it a short parenthesis with the concrete consequence; without it, whoever receives the warning knows something concerns them but not what. Destinations are separated with `·` and the line is not split.

### Format of `sesiones.md`

```markdown
## AAAA-MM-DD
Tema: …
Avances: …
Escribió: entregables/arquitectura.md, taller/guia-fase-1.md
Publicó: entregables/mapa-epicas.md
Sesión de: Nombre Apellido · plugin 1.23.0
```

`Tema` says what was worked on, in one line: it is the entry's public header (contract, section 7). «Escribió:» lists the documents of `entregables/` and `taller/` the session created or changed in content, and «Publicó:» those it moved to `vigente` (annex `publish.md`), with their path inside the project and separated by commas; each line, only if it brings something. `close.py` writes them from what the session tells it, and nobody types them: the board counts each document as written for whoever wrote it and as published for whoever published it, even if they are two people. Entries before 1.23 do not carry them and stay that way: what they wrote or published is attributed to nobody. Published is only what an entry says in «Publicó:»; a vigente deliverable that changed without any entry naming it is counted apart, without assuming who. The last line says who worked and with which version of the plugin; the name is the one of the NAME line of `open.py`, which takes it from «Quién es quién», and it is asked only if that line does not give it. It belongs to the body, like «Avances», and does not leave the area. What comes next does not go in the entry: «Siguiente» of the `Estatus` says it, and the same close rewrites it. Entries before 1.16 do not carry «Sesión de:»; they stay that way.

New entries on top. Four kinds of entry tell what they did, but are not sessions, and nobody counts them as such or puts them in place of the last session: `## AAAA-MM-DD (tarea)` (a scheduled task that writes in the folder), `(tablero)`, `(migracion)` (the structure migration) and `(mantenimiento)` (what the folder's maintenance fixes inside a project, 1.26.8; only `close.py` writes it, annex `maintenance.md` of `session`). No session carries one of these labels in its heading.

### History rule

Entries written before adopting this format are left as they are; the format applies from the next entry. The exception is migration: a record just created when migrating is converted, because nobody has consumed it yet.

### Notice between areas

The folder notifies nobody. That is why `Afecta a` may name projects of other areas: when a session opens, the `decisiones.md` files of the root are searched for `Afecta a:` lines that name the active project or its whole area (`area/`). It is a search for a line pattern, not a reading of files, and it is the only operation that walks the whole root at the opening. When registering a decision that affects another area, mid-session or at the close, the user is reminded to tell its responsible.

## 5. Header

Every `.md` starts with a header of these keys and no others, with two exceptions: `guia.md` and `metodo.md`, which are made to be read with nothing in front and start straight with the title, and the content of `fuentes/`, which is material and is not edited, so adding a header to it would be editing it. The `inventario.md` of `fuentes/` does carry it, because we write that one.

```yaml
---
estado: vigente
actualizado: 2026-08-29
aportacion: "El tope de 5.000 MXN deja fuera las compras recurrentes."
basado_en:
  - base/contexto.md
  - compras/automatizacion-ordenes/fuentes/entrevista-ana.md
---
```

Right after it goes the title in `#`, so whoever opens the file without a renderer sees what it is about on the first readable line.

| File | `estado` | `actualizado` | `aportacion` and `basado_en` |
|---|---|---|---|
| `entregables/` and `taller/` | yes (in the workshop, almost always `borrador`) | yes | yes, both required |
| `proyecto.md`, `base/` | yes | yes | no |
| `area.md`, `decisiones.md`, `sesiones.md`, the `inventario.md` files | always `vigente` | yes | no |

`area.md` and the records carry `vigente` from their creation and do not change it: they are index and record, not something that gets published. What moves from `borrador` to `vigente` is the rest.

**estado**, three values and nothing else:

- `borrador`: cannot be consumed yet. It does not matter whether it is half done, finished and waiting for the responsible, or adopted from elsewhere without review
- `vigente`: approved, it can be built on
- `reemplazado`: superseded. It requires one more key, `reemplazado_por`, with the path of the substitute. A replaced deliverable moves to `entregables/_ARCHIVO/` in the same writing (contract, section 2)

The move to `vigente` is always asked for explicitly by the project's responsible and has requirements: the annex `publish.md`, beside this file, applies them. Nothing else changes that state on its own. Whether a draft is half done or finished is said in the `Estatus` of `proyecto.md`.

**actualizado**: a date in `AAAA-MM-DD` format, that of the last real change of content, in the organization's time zone (section 4).

**aportacion**: one line that says what the piece contributes to what the project knew, not what it is about: «El tope de 5.000 MXN deja fuera las compras recurrentes», not «Análisis de compras». It holds for any piece: an analysis says its conclusion, a guide what it lets you do, a template what it is for. It is what lets you see, without opening the document, what a project holds and whether it still holds, and it is the vigente deliverable's line in the `Proyectos` block of `area.md` (section 2). A single line of up to about 200 characters, without line breaks, in quotes if it has a colon. The skill writes it, like `basado_en`; the board's sweep proposes a line for each file without one, and whoever writes in the project accepts those that work, in their session or all at once from their board. Everyone who reads the area reads it, on the board, even if the workshop's body is private, so it carries the rule of the `Estatus`: nothing from `restringido/` and no personal data. Adding or changing `aportacion` without touching the content does not move `actualizado`: that date is the last change of content, and moving it would hide what grew old against a decision or against its base.

**basado_en**: paths relative to the root of everything used to write the file. It is what lets a piece be detected as out of date when something upstream changes. The skill writes it, not the person. If nothing but the conversation was used, or the material was adopted without traceability, the empty list `[]` goes; publication (annex `publish.md`) asks for it complete before publishing an adopted deliverable.

Both keys are required in what is created in `entregables/` and `taller/`; in what already existed without them, `verify.sh` counts them and the sweep proposes the `aportacion`. No other file carries them: not the records, nor `area.md`, nor `proyecto.md`, nor `base/`, nor `fuentes/`.

There is no responsible key. An area's lives in the areas table of `guia.md`; a project's, in `Quién participa` of its `proyecto.md`. If a given document has another responsible, the first line of its body says so.

Keys go without accents or eñes.

## 8. Rotation

When `sesiones.md` or `decisiones.md` goes past about 1,500 lines or 100 KB, or its newest entry is from an earlier year, it is archived whole in the same folder with the year of its newest entry in the name (`decisiones-2026.md`; if another is needed in the same year, `decisiones-2026-2.md`) and a new one is opened with its header, its title and an «Archivado:» line listing its archives, for whoever opens it without the plugin. Size counts because long entries fill a record well before reaching the lines (1.23), and a large record is what costs most to read at the opening and when bringing the board up to date. It is the only exception to names without dates: the year is what tells the archived record from the living one. `close.py` does it before writing today's entry, without asking.

Archiving hides nothing: the opening and the board read, beside the living record, its archives of this year and the last, as if they had not been archived. An archived decision still warns whoever it names in `Afecta a` and each entry keeps its identifier (`area/proyecto#AAAA-MM-DD-n`), which carries the year and says which archive to look in. Those of earlier years are not read whole: what supports an old decision is already in `Alcance` or in the `Estatus`, and whoever cites it looks for it by its year. An archive is not edited, like the record it came from.

## 10. Prohibitions

They hold for every skill and are not repeated in any. Each skill adds its own, those of its concrete work.

1. Do not mark anything as `vigente`. Only publication does it (annex `publish.md`), and only when the project's responsible asks for it; and the adoption of a folder (skill `new`, annex `adopt.md`), with what its responsible at the origin asks to publish when adopting it. `area.md` and the records are born `vigente` (section 5), and so is a development project's follow-up, which is written like a record, each entry above the previous one (1.27).
2. Do not edit an entry already written in `decisiones.md` or `sesiones.md`, not even to fix a typo. A record only grows.
3. Do not register a decision the user did not confirm in this session, except those recovered when migrating, which enter marked «pendiente de confirmar» (section 4).
4. Do not write in `guia.md`, in `base/`, in `metodo.md` or in the folder of an area of which the account is neither responsible nor collaborator. From another area's session the text is prepared and handed to whoever answers for it. The exceptions: the responsible of context's session writes `guia.md` and `base/`, and `metodo.md` is brought up to date by any account with the newest plugin (section 11).
5. Do not touch files outside the active project, except that project's line and those of its vigente deliverables in the `Proyectos` block of its `area.md`, the `Estatus` of that `area.md` at session close or when its responsible asks, what is mechanical that the board's update writes in the projects where the account is responsible or collaborates: dates of steps and facts marked from the board (skill `board`), never in another account's, and the fixes of the folder's maintenance in the areas and projects where the account is responsible or collaborates, with its yes (skill `session`, annex `maintenance.md`, 1.26.6). The area's `Estatus` belongs only to its responsible.
6. Do not read the body of `taller/`, `fuentes/`, the restricted material of another area, nor the body of its `sesiones.md`: of another's log only the date, the title and «Tema» of each entry; of another's workshop only the header and the title of each file, its inventory (section 7). They are a private workshop and answer to nobody outside.
7. Do not write in a file the whole team reads the path or the content of something restricted, even summarized. Outward go only the name of the area or the project, which are already listed, and the row of `inventario.md`.
8. Do not save in `fuentes/` material with signs of confidential information without having said so and asked first, nor move anything to `restringido/` without the user confirming it.
9. Do not save outside `fuentes/` material that came from outside the project's team, even if it arrives finished and ready to use.
10. Do not copy to this `fuentes/` a source that already exists in another project of the area. The original is cited by its path.
11. Do not create an area or a project without a responsible with first name and surname.
12. Do not fill a gap with a reasonable assumption. A gap is marked as a gap, and "no consta" is a valid answer.
13. Do not write a figure without date or source.
14. Do not put a phase number, date or version of the file itself in the name of a file or a folder. The exceptions: the record archived by year (section 8) and a number that identifies the subject, when each file is a different document and not a version of the same one (contract, section 6).
15. Do not create folders the structure does not foresee, nor an `AGENTS.md` or another instructions file for the AI, nor an index by hand, nor a drafts folder, nor write absolute paths in any file.
16. Do not leave an application's data store inside the root, nor point an application to write there.
17. Do not delete a superseded deliverable. It moves to `reemplazado` with `reemplazado_por` and to `entregables/_ARCHIVO/`, without changing its name, because someone may have it cited: the citation still resolves there.
18. Do not bring into an organization's root any fact that comes from another root, not even to compare, except by a handover the person asked for and confirmed piece by piece (section 1, «Independence between roots»).
19. Do not keep the method's state in the model's memory or in Claude's project memory. If a fact matters, it goes to a `.md` of the folder.
20. Do not leave in `entregables/` what cannot leave the project. If I cannot give it to anyone outside, it goes to `taller/`.
21. Do not open a `decisiones.md` or a `sesiones.md` inside `taller/`. The project's records are those at its root.
22. Do not leave inside the root a script, an output or a temporary file, nor work in `/tmp` of the computer's console, which every conversation shares: what is passing goes in the console's `$HOME`, which is this conversation's, outside `mnt/` (what is there are the person's folders, and `mnt/outputs` may be the root's «Claude outputs»), or in the container, and a file this conversation did not write is never run.
23. Do not save in the folder an `.html` without `<meta charset="utf-8">` in its `<head>`. Opened from the folder, the browser has nobody to tell it the encoding and the accents come out broken («Ã©»); published as an artifact it looks fine, and that is why the fault goes unnoticed until someone opens the file.
