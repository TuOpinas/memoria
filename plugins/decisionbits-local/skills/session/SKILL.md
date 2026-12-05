---
name: session
description: "Opens and closes work sessions on a project. Use it when they say 'abre sesion', 'retomamos X', 'en que quedamos con...', 'cierra la sesion', 'guarda lo de hoy', 'terminamos' or 'cierra el proyecto', and when a project's responsible asks about theirs: '¿como va X?', '¿en que estatus esta X?', '¿que falta en X?', and for an area: '¿como va el area X?', 'actualiza el estatus del area'. Also the shared folder's permissions: 'revisa los permisos', 'aplica los permisos', '¿quien puede escribir donde?'; and the folder's maintenance: 'haz el mantenimiento de la carpeta', 'programa el mantenimiento'."
---

# Session

Open and close a work session on a project. This file is what opening needs, and opening only reads. The rest lives in annexes beside this file, read when due:

- `minimal.md`: the minimal opening. The start notice injects it into every conversation, without loading this skill.
- `close.md`: registering a decision as soon as it is confirmed, proposing so that one yes registers it, closing the session and the project.
- `no-folder.md`: opening or consulting with no folder connected, reading the root in Drive.
- `permissions.md`: the one check of Drive's permissions against what the root declares («revisa los permisos»), and how changes are applied with the Google Drive connector and the yes of whoever administers.
- `maintenance.md`: the folder's maintenance in seven topics, fixing what is one's own with the yes and scheduling it («haz el mantenimiento de la carpeta», «programa el mantenimiento»), with the trail of its fixes in each project's log.

Opening only reads. Before writing anything in the folder, load the annex `writing.md` of `conventions`, even for one line; to save a document, move something or create, the whole of `conventions`.

**One path, in the container** (shared-memory/plugin-memoria#2026-12-01-14). The full opening and the close work like the minimal opening: the files they read are staged into the container with `device_stage_files`, `open.py` and `close.py` run there with Bash from the installed plugin, and what is written goes back to the folder with `device_commit_files` and its mtime guard. Nothing is downloaded or run on the person's computer for them, with or without a console. How a file is staged, registered and returned: the annex `no-console.md` of `conventions`.

## When

**Open**: «abre sesión en compras», «retomamos X», «¿en qué quedamos con X?», or any work on an existing project even if it is not named («guíame en el paso 4», «cambia el plugin para que…», «a un usuario le sale este error…», something for a client that has its project). It opens before answering, without asking. The answer starts with what was asked, and the opening takes a few lines, only what changes what is going to be done. Also when the responsible of a project asks about it («¿cómo va X?», «¿qué falta en X?»): responsible is whoever is the area's Responsable in the table of `guia.md` or `Responsable` in its `proyecto.md`; anyone else asking is `ask`. An area's status («¿cómo va el área X?») is answered from the `Estatus` of its `area.md`, **which is rewritten only when its responsible asks** («actualiza el estatus del área»), with step 5 of `close.md`. If they only asked, there is nothing to close.

**During the session, a decision**: when the person takes something as decided and it passes the four cases of «What is registered as a decision» of `close.md` (it changes the scope, is hard to reverse, affects another project or person, or replaces an earlier one), it does not wait for the close: load `close.md` and `writing.md`, show it quoted as it will be written, and with the yes `close.py` writes it without closing the session. Several together, one yes. A yes to options Claude proposed decides too when it chooses between alternatives and commits what will be built (`close.md`, «When proposing»). The rest of what is chosen goes in «Avances» at closing.

**The root** is the connected folder with `guia.md` and `metodo.md` at its first level, by the path `get_device_info` gives. Never say there is no folder without having listed them; with none, `no-folder.md`. With more than one root, ask which one is worked in, and the session stays in it. If the project is not clear, ask; never assume the last one used.

## Minimal opening

The conversation does it with what the start notice brings, without this skill: it lists the root, stages a copy of what it reads and runs `open.py --minima` in the container. It is followed here when the notice was the short one or brought no PLUGIN: read `minimal.md`, beside this file, with `<directory of this skill>/../..` as PLUGIN and the first line of its `metodo.md` as METHOD; what the RESPONSE section of `open.py` says is what is done. Never in a scheduled task.

## Open the session

### What I read, and in how many calls

`open.py`, beside this file, reads at once what section 12 of `conventions` says and writes nothing. It never opens the body of `taller/` or `fuentes/`, nor `restringido/`; of other projects it looks only at the lines `Afecta a:`, and what is restricted does not come out unless the active project is inside.

1. **The copy, by rounds.** With Bash, `python3 <PLUGIN>/mirror.py rutas "<the copy>" <area>/<proyecto> --listado <file>` prints what to stage, one path per line, or COMPLETE; `device_stage_files` with `<root path of get_device_info>/<path>` of each line, up to 50 per call (if the call is refused because a file does not exist, note it with `mirror.py falta "<the copy>" <path>` and repeat without it), until it says COMPLETE. The copy is `/mnt/user-data/uploads/<folder>`, its exact name from the first `stagedPath`; it is reused in the same conversation, and what was staged more than ten minutes ago is staged again. Before the first round, `device_list_dir` recursive of the project's folder, saved as it is in a file of the container with the Write tool (never a heredoc or a redirection in a Bash that carries the plugin's path: the app asks for permission); `--listado` takes that file, which also brings every archive and the `.md` of `entregables/`. A closed project is in `<area>/_ARCHIVO/<proyecto>/` and an archived area in `_ARCHIVO/<area>/` (2.0.0, P68): if the project's folder is not in its place, list it there, and note the listing with that folder; every script takes the project by its usual name, `<area>/<proyecto>`, and finds it. A `.md` in that listing with « (1)» or «[Conflict]» in its name beside its original is a copy in conflict and goes first (`close.md`).
   **Whether a path exists is answered by the folder's listing, never by what was copied.** Each `device_list_dir` saved for the copy is noted with `python3 <PLUGIN>/mirror.py listado "<the copy>" <its folder, relative to the root> <that file>`: first the project's, and then, once `proyecto.md` is in the copy, one recursive listing of each folder `mirror.py carpetas "<the copy>" <area>/<proyecto>` prints (in a development project, those its «Desarrollo» section points to outside the project). `open.py`, `close.py` and the follow-up's `follow_up.py` ask those listings: a path no listing covers is said as not checked, never as missing.
2. **The project by its name.** The project goes by its folder, `<area>/<proyecto>`. If the request names it with other words (the board's title, such as «Platform», or the folder alone) and the list of the minimal opening does not show which it is, stage the `proyecto.md` of each project of the list and pass the name as it is: `open.py` finds it by that title or that folder. Without a project (it prints `guia.md` and the list) only when it is truly unknown.
3. **The script.** One Bash only with `python3 <directory of this skill>/open.py "<the copy>" <area>/<proyecto> --cuenta <account> --plugin "<the METHOD line without «METHOD »>" --sin-fechas --listado <that file> --origen "<root path of get_device_info>" --outputs <file>`, with `--outputs` the `device_list_dir` of «Claude outputs» saved the same way (the minimal opening's, if it is already in the container). With `--listado`, the warning of work without a session comes with date and time in the organization's zone, without comparing `mtimeMs` by hand, and RECORDS gives each record's last write from the listing: under an hour, «hace N minutos: si no fue esta cuenta, otra persona trabaja ahora en el proyecto», said in one line when the last write was not this account's (P66). Then `mirror.py instantanea "<the copy>"`. Its RESPONSE section says what to do with the method, the structure and «Claude outputs»; what the minimal opening already did or asked in this conversation is not repeated.
4. **The repositories**, in a development project: development is done remotely, never on the person's computer. Before working, the session connects each repository of «Repositorios:» only if the account is of whoever is in «Construye», as the RESPONSE says: with write access to build, merge or change the code, and also for the follow-up and the audit, which read GitHub's API and do not reach it on the read connection, saying in one line that they only read (P69); only to read for a status question or a consultation of the code (P65). If the permission check refuses, ask in one line «¿Conecto el repositorio?» and with the yes try once more; with the no, go on without it: if it had to build, say building waits; if it had to read, say what could not be read and do not give the folder as the pieces' current state. One that could not connect for another reason is said in one line, and the rest goes on. To any other account nothing is connected at the opening, and only for reading if what it asks needs the code; whoever is in «Acepta» or «Audita» connects with write for a follow-up or an audit, saying in one line that it only reads and changing nothing (P69).

What the minimal opening did not load goes in one ToolSearch at the start: `device_list_dir`, `device_stage_files` and `device_commit_files`. The opening reads nothing from the board: since 2.0.0 the board only marks a task done or a new date, and its sync writes both (P59).

**What is read after the opening.** The INVENTORY and DELIVERABLES sections of `open.py` say what the opening did not print and how much it weighs, and Claude reads what each question needs, staging it first. The copy does not bring `taller/` or `fuentes/`: `device_list_dir` of the project's taller gives their names and sizes, and if it was not looked at, the answer says the taller could not be counted, never that nothing in it bears on the question. **On a complex question the session considers other areas and projects, and says what it did not read.**

## What I answer

The opening is a few calls in a row, with no messages between them, and the answer comes whole at the end. With SendUserMessage, everything before a questions tool goes with it.

**The box.** The first time in the conversation, the answer starts with the box the RESPONSE section of `open.py` brings, as it is: a one-column Markdown table headed «Decisionbits · <organización> · v<versión>» and only the rows that ask for something. If it already came out, it is not repeated, nor a question already asked. Every table of the memory follows the same rule: never a code block or a drawn box, and its cells without line breaks or «|» (changed to «·»).

Then these blocks, in this order and without long headings.

**Where everything stands.** Four or five lines: the objective in one sentence, what was done in the last session and what follows. If SESSIONS brings fixes of the maintenance since your last session here, one plain sentence: what it fixed and when. If the session opened on a question of status, this block is the answer and starts with the `Estatus`, saying whether there were sessions after its date.

**What comes from the memory goes in boxes**, to tell it from what Claude writes: one table per block headed «Decisionbits · <qué es>», with no count: the rows under it already say how many (the close's box keeps its number of files), one row per item with what it says and where it comes from. What Claude says goes below, in plain text. Only those with something: the warnings.

**Warnings**: box «Decisionbits · avisos», one row per line of the WARNINGS section of `open.py`, in its order and in plain words. A copy in conflict is merged before going on (`close.md`); work without a session is asked about and proposed for today's entry, with who did it in «Sesión de:»; «Decisiones sin sesión» are already registered: not written again, and today's entry says they were taken in a session that was not closed. In a development project, the lines «Desarrollo: …» say which piece of the kit is missing, in plain words. The opening never reads GitHub. Without warnings, it is not said that there are none.

**The method and the structure** are settled by the RESPONSE, without comparing by hand. With «ROOT BEHIND», whoever opens, the plugin's `metodo.md` is written without asking or saying it, as the RESPONSE says: from a copy made in the container, with `device_commit_files`; if that copy does not come out, it is not brought up to date in this conversation and nothing is said.

**The invitation to register** (2.0.0, P77). When the RESPONSE asks for it, it goes after the answer, in a paragraph of its own, as it comes and once in the conversation; it asks nothing and is not mentioned again. The close of that session records it in `guia.md` (`close.md`).

**The opening proposes no focus** (shared-memory/plugin-memoria#2026-12-01-4). It answers what was asked, says where things stand and what waits on someone, and stops there: no list of options for today and no question of where to start. If the person asked only to resume, the answer ends with where things stand and the first task of «Siguientes pasos», as a fact, not a proposal.

**When a deep analysis is asked for.** If the person asks to stop and analyse in depth to decide herself («analiza a fondo», «frena», «quiero decidir con todo a la vista»), or the topic reopens a design, a plan or several decisions at once, the answer does not conclude: it does not recommend, propose a plan or next steps, ask for decisions, or change the project's documents with what was analysed. It gives what it found, separating facts from its own reading, and says what was left unread. It ends asking how to go on: go deeper into one part, put it in a document, or cut it short and ask for a recommendation. Claude recommends when the person asks or when the matter is simple.

## What I never do at opening

- Touch `proyecto.md`, `sesiones.md`, `decisiones.md` or `area.md` by hand during the session (`sed`, `Write`, `Edit`): `close.py` writes there, over the copy; a decision as soon as the person confirms it, the rest at closing or earlier if the person wants to see it written (`close.md`).
- Download or run anything on the person's computer to open or close.
- Give someone as a warning a decision read in a restricted folder their project does not belong to.
- Infer what is in a folder that cannot be read: say what it is and whose, and stop there.
- Write anything in a root whose «Versión mínima del plugin» is newer than this plugin (row «Solo lectura» of the box): it is read and consulted, and what would be written is prepared in the conversation until the person updates.

## Example of an opening

Claude's answer goes here as it is written.

**Usuario:** retomamos automatización de órdenes

| Decisionbits · Acme · v1.24.8 |
|---|

El proyecto busca quitar aprobaciones manuales en compras de bajo monto. La última sesión, el 14 de agosto, terminaste las entrevistas con Ana y con Finanzas y quedó pendiente decidir el criterio de corte.

| Decisionbits · avisos |
|---|
| Finanzas registró el 20 de agosto que el cierre pasa al día 3 y marca este proyecto como afectado · decidió Luis Romero. |
| El mapa de proceso lleva 41 días en borrador, esperando a Ana. |

Lo siguiente en «Siguientes pasos» es cerrar el criterio de corte por monto, que espera Finanzas.
