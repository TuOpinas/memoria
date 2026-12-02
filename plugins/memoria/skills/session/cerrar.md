# Close the session, and close the project

Annex of the `session` skill. Read when closing («cierra la sesión», «guarda lo de hoy», «terminamos», «cierra el proyecto»), when the person takes something as decided halfway through a session (below), and before closing a proposal that chooses between alternatives («Al proponer»). Load the annex `escribir.md` of `conventions` first: closing writes in the folder and its prohibitions apply to everything below. The whole of `conventions` only if step 1 saves or moves a file (names, deliverable or taller, `fuentes/inventario.md`, sensitive material).

**Everything here runs in the container, over the copy the opening staged** (shared-memory/plugin-memoria#2026-12-01-14): `cerrar.py` runs with Bash from the installed plugin, never on the person's computer, and what it writes goes back to the folder with `device_commit_files` and its mtime guard («Back to the folder», below). Nothing is downloaded or run on the computer for the close. How a file is staged, registered and returned is the annex `sin-consola.md` of `conventions` («La copia» and «Escribir»).

## What is registered as a decision

A decision is registered only when it **changes the scope**, is **hard to reverse**, **affects another project or person**, or **replaces an earlier one** (shared-memory/plugin-memoria#2026-12-01-4; `escribir.md`, section 4). The rest of what is chosen while working (how something is worded, which of two equivalent fixes, today's order of tasks) goes in «Avances» of the day's entry, in one line, and asks for no yes. A decision that extends the scope says so in its title, and the same close rewrites «Alcance» with it. Not a decision either: a fact someone tells («el cliente responde el viernes»), a plan of steps (it goes to «Siguientes pasos») or a preference said aloud. In doubt, ask.

## A decision, as soon as it is confirmed

A decision does not wait for the close: it is written as soon as the person confirms it, because a session that is never closed takes its decisions with it, and they are the one part of the record that cannot be redone.

- **When.** The person takes something as decided («decidimos que…», «va así») that passes the four cases above, or chooses between alternatives Claude proposed without the proposal already carrying the quote. The same answer shows it as a quote, as it will be written («How it is shown before writing»), and ends with «¿La registro así?». Before, a `--comprobar` call with only `decisiones` (and the opening's `--abierto`) gives the `parecidas`, judged as step 3 says, and whether it was already there (`ya_estaban`) or is there with other text (`distintas`, which is asked). Dictating it is not confirming the entry: the yes to the quote is.
- **Al proponer.** A yes to options Claude proposed decides like a dictated decision when it chooses between alternatives and commits what will be done or built, and passes the four cases: a design, one plan of two, how something is published, an agreement with a client. «Confirmo», «va», «la segunda» or an option chosen in the questions tool say it. Approving that something already decided is built, a step of the plan with no alternative, a permission to run something or an answer to a question of the opening decides nothing. So this annex and `escribir.md` are loaded before proposing, and the proposal is prepared so one yes registers it:
  - **«Para confirmar».** When Claude ends a proposal asking for confirmation, each point that chooses between alternatives goes already quoted as a decision (its `--comprobar` first, `Decidió` with who confirms, `Por qué` and, in `Descartado`, the alternatives not chosen), under the word «Decisiones», at the end of the message and after the plan; what does not choose is the plan and goes outside the quotes. It ends with «¿Lo registro así?». With the yes, the answer that receives it writes the quotes before going on and says so in one line; it does not ask again. A yes with changes writes the untouched quotes only if they do not depend on the changed one, and shows again the changed ones; in doubt, the whole batch again. A no to a quote removes it. If the proposal changed after the quotes were shown, the yes does not write: they are shown as they now are and asked again. If Claude added a decision the person did not ask for, one line under the quotes says so.
  - **The questions tool.** A proposal where Claude recommends goes in text, with «Para confirmar». If Claude leaves the choice open and asks it with the tool, the chosen option is the decision, but it is not written on choosing: the next answer shows its quote, with its `--comprobar` first, and asks «¿La registro así?».
  - **Halfway through work.** A decision that appears while working (a review that forces a choice between two designs) is shown quoted in the answer that raises it, with its question; the work that does not depend on it goes on. Fixing a finding with no alternative is a step of the plan, not a decision.
- **One yes per batch.** Decisions that come together go in one answer, one quote each, and ask for one yes. If the person goes on to something else without answering, that answer ends with one line («La decisión sobre … queda sin registrar hasta que me digas»), asked once more in the next answer; what stays without a yes goes to the close as a decision to write.
- **How.** With the yes, a call to `cerrar.py` with only `decisiones` (no `sesion`), the same `cambios.json` as `--comprobar` if the text did not change, the same `--cuenta`, `--sin-fechas` and the opening's `--abierto` (the line «ahora» of REGISTROS of `abrir.py`), over the copy, with `decisiones.md` staged again and registered first («Back to the folder»). It writes only `decisiones.md` (archiving it first if due, step 7) and does not touch the board. Its `respuesta` is followed as it comes: the return first, and only when `decisiones.md` is in «written», one line with what was registered, its identifier and link, and, if `Afecta a` names a project of another area, whom to tell (step 3): once, when registering; the close does not repeat it.
- **Not here.** The `Estatus`, the next steps and the log entry belong to the close.

## Close the session

**The area's rules first.** The `Proyectos` block of the project's `area.md` and the house rules of `guia.md` may ask for something at closing (a pipeline row, another project's card). It is done in this close, as one more replacement in «otros», within what the account can write; if it asks to write in an area of another account, the text is prepared and the person is told whom to pass it to.

**Who closes.** If the account neither answers for the project nor collaborates in it, `cerrar.py` writes nothing, not even with `--comprobar` or a decision: it exits with 1 and an `error` that says who writes there and what to do; say it as it comes and leave today's work prepared in the conversation for its responsible. An account that collaborates and is not the responsible closes the same (log, the decisions of its own work with its name in `Decidió`, `Estatus` and `Siguientes pasos`), but publishes nothing and touches neither the area's `Estatus` nor the «Colabora:» line; if it cannot write `area.md`, the line of step 5 is prepared and passed to the area's responsible.

**What enters and what does not.** Before preparing `cambios.json`, what the session brings goes through «Qué guarda el cierre y qué no» of `escribir.md`, and each choice through «What is registered as a decision», above.

**How it is written: `cerrar.py`, in two calls over the copy, `--comprobar` always first and then the one that writes.** The session prepares the texts and `cerrar.py` (beside this file, in the installed plugin) writes them. A `cambios.json`, written with the Write tool outside the copy (never with a heredoc or a redirection in the Bash that runs the script), with the form its header gives: the entry (step 2), the documents the session wrote and published (`escribio`, `publico`), the confirmed decisions (step 3), the whole `Estatus` and the exact replacements of `proyecto.md` (step 4), the project's line in `area.md` (step 5) and, if an area rule asks, replacements in «otros». Just before it, one recursive `device_list_dir` of the project's folder, saved as it is with the Write tool, without asking anything (P66). Then one Bash: `python3 <directory of this skill>/cerrar.py "<the copy>" <area>/<proyecto> cambios.json --cuenta <account> --sin-fechas --abierto <the line «ahora» of REGISTROS of abrir.py> --listado <that file>`: with it, «ajenos» says what someone else changed during the session and «sin_nombrar» what this session returned (`espejo.py hecho`) and the entry does not name, each in one plain line as `respuesta` gives it.

Whether a document of `escribio` or `publico` exists is answered by the folder's listing and by what this session registered, created (`espejo.py nuevo`) or returned, never by the copy alone (`SKILL.md`, «Open the session», step 1). Before that Bash, every file the close will write is staged again and registered, in one `device_stage_files` call (`proyecto.md`, `sesiones.md`, `decisiones.md` if there are decisions, the area's `area.md`, the files of «otros»): never write over what was not just read. Nothing written by this script is touched by hand (`Write`, `Edit`, `sed -i`): it is what keeps someone else's writing.

What `cerrar.py` returns, with `respuesta` first, which is followed as it comes and in its order (an output with `error` wrote nothing and is fixed first): `escritos`; `sin_match` (a replacement that does not match exactly once, crosses a heading or passes twelve lines: reread, split or adjust, and repeat with only it, with the opening's `--abierto`, as every call of the session: what this session wrote is known by it, and another value would show this session's own writing as someone else's); `rechazados` (what the account cannot write, or a file that would shrink below half: prepare the text for its responsible, or `--forzar <ruta>` only if the cut is on purpose); `fallidos`; `no_publicado` (a document of `publico` that did not end up vigente: nothing but «otros» was written; fix and repeat without the replacements already in `escritos`); `hora` and `documento` (for the board's mark); `escrito_en`; and, with decisions, `registradas`, `ya_estaban` and `distintas` (same heading as a registered one and other text: not written, asked). If the root asks for a newer plugin than this script («Versión mínima del plugin» of `guia.md`), it writes nothing, exits with 6 and says how to update: the session is not closed until then, and what was to be written stays prepared in the conversation.

**«Siguientes pasos» holds at most ten** (P54), and the cap never blocks a close: what was already beyond ten when the session opened (a project from before 2.0.0, or someone else's steps) leaves without asking: the close keeps the first ten of those in the order of the list and moves the rest to `taller/siguientes-pasos-archivados.md`, on top under the session's date; a line at the top of «Siguientes pasos», which is not a step and does not count, names the note (P70); it comes back in `pasos_archivados` and `respuesta` says it in one line. A step this session adds is never moved by the close on its own (decisionbits-product/method#2026-12-02-9): if with it the list goes over ten, `--comprobar` brings `pasos_de_mas` (`hay`, `pasos`, `nuevos`); propose which step leaves and why (it is done, two are one, or it is not for the next sessions and goes to the note) and ask it once, with the close's questions. The answer goes in `proyecto` of the call that writes, or of a repeated call with only that and the same `--abierto`: a replacement that removes the done step or joins the two, or `a_la_nota`, a list with the first line of each step that goes to the note. Without an answer the close is written with all of them. What the session added is what was not in `proyecto.md` at its first call of `cerrar.py`. The order of the list is its priority: what matters goes up before closing. Each step moves whole, with its lines below. Over the copy, the note is a file of the copy: when `--comprobar` brings `pasos_archivados` with `preparar`, its `respuesta` says which is due before the call that writes, `espejo.py nuevo` for a new note or `device_stage_files` and `espejo.py registrar` for one the folder has. If the note cannot be written, the close is written all the same, the steps stay and one line says so. Steps are counted as the opening counts them: a bullet or a number at the start of the line.

**The short close.** The person often answers «sí» to a long message without reading it, so the close asks for the yes only if it has **decisions** not yet written or **questions** waiting for an answer. Questions: a `distintas` or a decision of today with no clear owner (step 2), a step that may or may not be done (never removed without asking), something in `fuentes/` that may be confidential (step 1), a replacement in «otros» outside the project, and any doubt about whether something is a decision. **Without decisions or questions, the close writes without asking** and answers with the closing box: everything else is a living file, which the next session corrects, or a log entry, corrected by the next one.

**How it is shown before writing.** The answer that asks for the yes carries, in this order and each with its word alone above it: «Decisiones» (if any), «Bitácora» and «Estatus». Decisions go whole: one quote (`>` before each line) per decision, as it will be written, with its line `## AAAA-MM-DD · título` and its fields each on its own line, and a `Por qué` of several paragraphs with an empty `>` line between them; under each, only if it carries a proposed `Reemplaza:`, the line that says why (step 3). The rest is short: in «Bitácora», one line with the entry's topic (the one `--comprobar` returned) and what it wrote and published; in «Estatus», only its dated line with the bold sentence, quoted; under it, in plain text, only the new steps, one per line. Then one line per question, and at the end the question in text («¿Lo registro así?»), not with the questions tool; with `SendUserMessage`, the quotes and the question go with it. Never a list that summarizes the decisions instead of showing them, nor a code block: decisions are the only thing confirmed of a record that is not corrected, so everything around them is shortened and never their quotes. If the person asks to see the rest, it is shown whole and asked again.

**1. What exists only in the conversation.** What is produced is saved when it is made, so this should not happen; if something of the session (a document, a PDF, an analysis) exists only in the conversation, it is saved now in `entregables/` or `taller/` as a draft, before registering anything; also what the app left in «Claude outputs» during this session, which moves to this project. Something saved in `fuentes/` without the question of whether it is confidential is asked now: with personal data, invoices, contracts, credentials or anything not everyone should see, propose moving it to `restringido/` of the same project and leaving its row in the public `fuentes/inventario.md`. The person decides; nothing moves without it.

**2. The log entry (`sesiones.md`).** A new entry at the top, dated with the line HOY of `abrir.py`, in the format of `escribir.md` (section 4), without touching the others: «Tema», «Avances» (with the choices that were not decisions, one line), and who worked with which plugin version. What follows does not go here: it goes in «Siguiente» of the `Estatus`. In `escribio` go the documents of `entregables/` or `taller/` the session created or changed in content, and in `publico` those made vigente in this session («pásalo a vigente», `conventions`, annex `publish.md`); `cerrar.py` writes «Escribió:» and «Publicó:», never typed in the text. `--comprobar` returns the entry as it will be written, `parecidas` (judged as step 3 says, not shown) and `registradas_hoy`: today's and yesterday's decisions already in the record, with `esta_sesion` on this session's. That list, not what the conversation remembers, is what the close knows of what is written: they are not sent again, and the entry counts in «Avances» those with `esta_sesion`. One of today without `esta_sesion` that nobody has counted is a question: whose it is.

**3. The decisions (`decisiones.md`), only if some are not written yet.** Those registered during the session are already there. The others are shown each as it will be written and need an explicit yes: the answer ends there and the close goes on in the next turn. Format of `escribir.md` (section 4), with its example at the end of this annex. `Descartado`, `Reemplaza` and `Afecta a` only if there is something to say.

A new decision does not leave in force another it contradicts. `--comprobar` returns in `parecidas` up to five decisions in force whose title shares words with the new one's. Sharing words is not clashing, so the list is not shown: each is read whole in the record, by its identifier, and it is judged whether the new one replaces or contradicts it, even in part. If so, the quote already carries `Reemplaza: <identifier> · <title>` and one line under it says why, and that it is removed if not so; the yes covers it. A new one that changes an earlier one only in part still replaces it whole, so the one in force reads complete: its `Por qué` says what it keeps of the replaced one and what no longer holds, and the quote shown before the yes is where something dropped on the way is caught (decisionbits-product/method#2026-12-02-8; example in the record: decisionbits-product/plugin#2026-12-02-5 over #2026-11-25-9). Each decision carries one `Reemplaza:`: when what was decided changes two earlier ones, the session shows two decisions, each replacing one whole, under the same yes (method#2026-12-02-10); never one that changes the second in a sentence of its why. If none, nothing is said.

If the title or the `Por qué` names an `area/proyecto` of the root missing from `Afecta a`, the quote already carries it and one line under it says it was added. If `Afecta a` names a project of another area, the person is told whom to tell (its area's responsible, by `guia.md`), once, in the answer that registers it; if that responsible is who decides, nothing is said. The folder notifies no one. If the active project is read by the whole team and the decision touches a restricted area or project, `Afecta a` carries its name and nothing more.

**4. The project's status and next steps (`proyecto.md`).** `Estatus` and `Siguientes pasos` are brought up to date; someone outside the organization is named as `escribir.md` says («Personas de fuera»). `Siguientes pasos` is edited, not rewritten: done steps leave, new ones enter and only the sentences the session made stale change, with exact replacements. Before showing the `Estatus`, the steps are checked against the conversation: an order of work agreed in it (a sequence of sessions or tasks, who does each, what waits on whom) goes in as steps, one per line, in order and with their owner, at the top of the section; a plan that lives only in the chat is lost when it closes. The `Estatus` is rewritten whole from what happened in this session, with the four questions (what was completed, what follows, what is left to decide, what worries) and the form and voice of `escribir.md` (section 3, «La voz del `Estatus`»); the whole team reads it, so nothing of `restringido/` and no personal data. It is written by the session, never by the board.

**5. The project's line in `area.md`.** The `Proyectos` block of the area's `area.md`: this project's line and, under it, one line per vigente deliverable, which is its `aportacion` with its `actualizado` date. In `cambios.json` each deliverable goes as `{"archivo": "x.md"}` and `cerrar.py` builds the line from its header; only a deliverable without `aportacion` goes with the line written. The other projects' lines are not touched. **The area's `Estatus` is rewritten only when its responsible asks** («actualiza el estatus del área»), with `estatus_area` in the same call or one of its own, in the form and voice of `escribir.md` (section 2); it starts from the earlier area `Estatus` and, of the other projects of the area, only their header and `Estatus` if their `actualizado` is later. Only the area's responsible writes it; it is shown whole before writing, because there it is what was asked.

**6. The headers.** `actualizado` is set by `cerrar.py` on each file it writes; if a new source was used, it is added to `basado_en` with an exact replacement on the header.

**7. Rotation.** `cerrar.py` does it before writing today's entry: if `sesiones.md` or `decisiones.md` passes 1,500 lines or 100 KB, or its newest entry is from an earlier year, it archives it whole as `<registro>-<año>.md`, opens a new one with the line «Archivado:» (`escribir.md`, section 8) and returns it in `rotados`. It is said as one more row of the closing box, in plain words: «decisiones-2026.md · las decisiones anteriores se archivaron aquí; se siguen leyendo y citando igual». Before declaring the archive with `espejo.py nuevo`, `device_list_dir` of the folder checks that its name (`rotados[].a`) is not there. If it is, nothing is returned: that archive **and the living record** are staged again, registered, and `cerrar.py` repeated over the copy, which then archives with the next number; never stage only the archive. With `ya_estaba`, the archive is not touched or declared: only the living record is returned. Then `devolver` with `--forzar` for the living record, which shrinks on purpose.

### Back to the folder

What `cerrar.py` wrote is only in the copy until it goes back; its `respuesta` puts that first. `espejo.py devolver "<the copy>" "<root path of get_device_info>"` prints the batches, each entry with its `stagedPath`, `devicePath` and `expectedMtimeMs`; each batch goes as it is to one `device_commit_files` call, and then `espejo.py hecho "<the copy>"` with the relative paths in «written». Nothing is said to be written until it is in «written». If `device_commit_files` refuses a file for `mtime-drift`, someone wrote in it in the meantime: stage it again, register it, and take a fresh listing of the project. For `sesiones.md` and `decisiones.md`, which only grow, repeat `cerrar.py` over the copy with what touches that file (an entry already there is not repeated). For a living file (`proyecto.md`, `area.md`), never repeat the old `estatus` as it was: it would erase the other person's; say in one line what changed (their Estatus, their steps), rewrite the `Estatus` over the new text and show it before writing (F12's review). Then return it, once. If it happens again, say so and stop; never force. What lands in `retenidos` is not returned: it is checked, and repeated with `--forzar <ruta>` only if the change is on purpose.

**Copies in conflict.** When the opening warns of one («sesiones (1).md», «proyecto [Conflict].md» beside its original), it is merged before anything else: both are read; in `sesiones.md` and `decisiones.md`, which only grow, the entries of both are joined, without repeating or editing any; in a living file, the person is shown what differs and what she decides is written. It is written in the original, staged and registered, and returned like the rest; the copy goes to the bin with the Google Drive connector and her yes. One line says so. A conflicted file of an area the account does not write is told to its responsible and not touched.

### What I answer at the end

What the close wrote goes in a box like the opening's, headed «Memoria · sesión cerrada · <n> archivos» (the `escritos` of `cerrar.py`, which include the archive if there was rotation, plus the copy in conflict if one was merged), one row per file with its `computer://` link and in a few words what changed. No row for the board: its mark is internal.

**The board's mark.** The first steps of `respuesta` carry it ready: if the account has a board (the one looked for at the opening; if not, `list_artifacts` now), the close is noted in its base before answering, without asking or saying anything, with `db_write` of the `claude-artifacts` connector: a `set` in the collection `cierres` with the document `respuesta` gives (`<area>--<proyecto>--<AAAAMMDDHHMM>`, new each close, so no `ifVersion`) and the fields `proyecto`, `nombre`, `hora` (the one `cerrar.py` returned, never calculated by hand) and `cuenta`. With two boards of the root (from before 1.18), in both. The board's task is launched from the conversation only if the person asks («cierra y pon al día el tablero»): with `list_triggers` the task whose prompt carries the board's URL, and `fire_trigger` if its approval is automatic and its folder is the connected root; without a task, the board is brought up to date here, as «Sincronizar» of the `board` skill says. The mark is internal, so nothing is said about it, whether it was written or failed: the session is closed anyway, and the board catches up with its button or with «sincroniza el tablero».

Under the box, in plain text and only if there is something: what is left for next time in one line, whom to tell in another area, what stayed in `fuentes/` pending whether it is confidential. Nothing more: the long summary is in the files. If the close wrote without asking for the yes, the row of `proyecto.md` says which steps it removed, and one line under the box gives the new `Estatus`'s bold sentence.

---

## Close the project

When the responsible says the project is over («cierra el proyecto», «esto ya está»). First check that the account is the responsible's (CUENTA EN EL PROYECTO of `abrir.py`): if it only collaborates, say the responsible asks for it and do not close. Then check with them that the second sentence of `Objetivo` is met; if not, say what is missing and wait.

1. The `Estatus` of `proyecto.md` stays in one line: the date and the bold sentence that starts «Proyecto terminado el AAAA-MM-DD.» and says how it ended, in plain words; `Siguientes pasos` says none of its own remain, and what stays alive is named with the project that takes it.
2. The project's line in the `Proyectos` block of `area.md` stays alone, without its deliverables (`escribir.md`, «Un proyecto cerrado»).
3. An entry in `sesiones.md` that tells it, and in `decisiones.md` only if closing it was a decision someone took.

Nothing is deleted or moved: the deliverables keep their state and are still cited.

## What I never do at closing

Besides the prohibitions of `conventions` (annex `escribir.md`):

- Take a pending step as done without asking. If I do not know whether something was resolved, I ask.
- Run anything on the person's computer, or download anything there, to close.

## Example of a decision halfway through a session

**Usuario:** [trabajando en compras/automatizacion-ordenes] vale, decidido: las órdenes bajo 5.000 MXN no pasan por aprobación; lo pidió Finanzas, que se ahogaba en conciliaciones

**Respuesta:**

> ## 2026-08-29 · Las órdenes bajo 5.000 MXN no pasan por aprobación
> Decidió: Ana Pérez
> Por qué: el 70% del volumen son órdenes pequeñas y consumían el 80% del tiempo de aprobación; Finanzas pidió el corte para conciliar menos.
> Afecta a: finanzas/cierre-mensual (menos órdenes que conciliar)

Añadí `finanzas/cierre-mensual` a «Afecta a» porque el porqué nombra a Finanzas. ¿La registro así?

**Usuario:** sí

**Respuesta:** Registrada como `compras/automatizacion-ordenes#2026-08-29` en [decisiones.md](computer:///…/compras/automatizacion-ordenes/decisiones.md). Avísale a Luis Romero, responsable de Finanzas; la carpeta no lo hace por ti. Seguimos con el flujo.

## Example of a close

Claude's answers go here as written: the `>` is the quote the person sees. Had the decision been registered during the session, this close would have no decisions or questions: it would write without asking and answer straight with the box.

**Usuario:** [después de trabajar en el criterio de corte por monto de compras/automatizacion-ordenes] cierra la sesión

**Antes de escribir:**

Decisiones

> ## 2026-08-29 · Las órdenes bajo 5.000 MXN no pasan por aprobación
> Decidió: Ana Pérez
> Por qué: el 70% del volumen son órdenes pequeñas y consumían el 80% del tiempo de aprobación, según el export de órdenes de 2025.
> Descartado: tope acumulado mensual por proveedor, porque el ERP no expone el acumulado en tiempo real.
> Afecta a: entregables/flujo-aprobacion.md (el paso de validación ya no aplica a todas) · finanzas/cierre-mensual (menos órdenes que conciliar)

Bitácora

El criterio de corte por monto; escribió `entregables/flujo-aprobacion.md`.

Estatus

> 2026-08-29 · **Las órdenes bajo 5.000 MXN ya no pasan por aprobación; el 5 de septiembre se valida el criterio con Finanzas.**

Paso nuevo: validar el criterio con Luis Romero (Finanzas) el 5 de septiembre.

¿Lo registro así?

**Usuario:** sí

**Respuesta al cerrar:**

| Memoria · sesión cerrada · 4 archivos |
|---|
| [compras/automatizacion-ordenes/decisiones.md](computer:///…/compras/automatizacion-ordenes/decisiones.md) · el corte en 5.000 MXN |
| [compras/automatizacion-ordenes/sesiones.md](computer:///…/compras/automatizacion-ordenes/sesiones.md) · la sesión de hoy |
| [compras/automatizacion-ordenes/proyecto.md](computer:///…/compras/automatizacion-ordenes/proyecto.md) · estatus y siguientes pasos |
| [compras/area.md](computer:///…/compras/area.md) · la línea del proyecto |

La decisión cita `entregables/flujo-aprobacion.md` en «Afecta a»: conviene revisarlo antes de publicarlo. Afecta también a `finanzas/cierre-mensual`: avísale a Luis Romero, responsable de Finanzas; la carpeta no lo hace por ti. Para la próxima, validar el criterio con Finanzas y retomar el mapa de proceso.
