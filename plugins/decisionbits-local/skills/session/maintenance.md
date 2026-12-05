# The folder's maintenance

Annex of the `session` skill (1.26.6; the trail of the fixes, 1.26.8). Seven topics that whoever administers the folder looks at every week while the team starts, and every month once it works on its own: six of use (how the memory is being used) and the seventh, the structure (whether it follows the method). Looking only reads: two scripts and the explanation in plain words. Fixing is apart, with the list in front and the yes. It also schedules the review as a task that runs on its own.

## When

- «haz el mantenimiento de la carpeta», «¿quién está usando la memoria?», «revisa el arranque del equipo».
- «haz el mantenimiento de lo mío»: the same, cut down to what is the account's (below).
- «verifica la carpeta», «pasa verify.sh»: topic 7 only.
- «programa el mantenimiento», «pasa el mantenimiento a mensual» (or to weekly): «Scheduling it».
- From its scheduled task, which loads this skill with `maintenance-prompt.md`.

**Who looks and at what.** `maintenance.py` decides it with `--cuenta`, without the conversation judging it. The context owner's account, which administers the folder and reads everything (`conventions`, «Permissions in the shared folder»), looks at the whole root, also the restricted areas and projects: the answer is only for that person, like their board. Any other account does «el mantenimiento de lo mío»: the areas and projects where it is responsible or collaborates, which is where it writes (`writing.md`, prohibition 5), and of what is restricted only what it carries; the rest is not even named. It needs the computer's console: without a console (`conventions`, `no-console.md`) say in one line that it is done from a computer with the folder mounted.

## The seven topics

| Topic | What is looked at | If it shows up, who and what |
|---|---|---|
| 1. Adoption | Who closed a session in the window and who did not; the signatures that belong to no one in the register | Whoever administers: ten minutes with whoever did not open (almost always they lack a first project of their own, with an end and a date); an unknown signature, a «también:» in their line |
| 2. Status up to date | Projects with an Estatus older than their last session; areas, against their responsible's sessions | The responsible of each, when closing their next session |
| 3. Decisions waiting | Steps that name someone who does not carry the project, yours first | Yours, you; others', the person named or whoever carries the project |
| 4. Sync | Drive's copies in conflict («nota (1).md» beside «nota.md») | Whoever opens a session in that project: Claude joins the two versions (`close.md`, «Copies in conflict»). Nothing is deleted |
| 5. Work outside the memory | What changed after its project's last close, and projects with files and no session | The project's responsible, in their next session: ask who did it and register it |
| 6. Version and permissions | Each person's plugin in their last session | The person updates the plugin. Drive's permissions are not looked at here: the row says «no revisados» and, to whoever administers the folder, the permissions check is offered (`permissions.md`): what is restricted, who has access without being due and who lacks it |
| 7. Structure | `verify.sh`, and IN_VIEW of `maintenance.py` (2.0.0, P68): what is closed, archived or replaced and still in view, with where it goes | «Fix, with the yes», below; what is in IN_VIEW, «Out of view» |

Steps carry no date: of what waits, say where it is, not since when.

## How

1. **The scripts.** With Bash, in the container: `python3 "<PLUGIN>/prepare.py" '$HOME/memoria' skills/session/maintenance.py verify.sh` (for topic 7 alone, `verify.sh` and nothing more). With device_bash, on the computer, one single command: what goes after «DOWNLOAD » and ` && cd "$HOME/memoria" && python3 maintenance.py "<RAIZ>" --cuenta <correo> --dias <7 o 31> --plugin <VERSION> > mant.txt; echo "mantenimiento: $?"; bash verify.sh "<RAIZ>" > ver.txt; echo "verificar: $?"; cat mant.txt; head -60 ver.txt; echo "verificar: $(grep -c '^  ' ver.txt) hallazgos"`. If the download does not pass the check, once with RETRY; if it fails again, do not go on, and say so. RAIZ is `$HOME/mnt/<folder name>` (the ROOT line of `open.py` if the conversation has it). The output is bounded: each topic says how many more there are, and `--tema <NOMBRE>` gives one whole when the person asks for it.
   - `maintenance.py` exits with 0 if it looked, 1 if the root lacks `guia.md` (it is the first thing fixed) and 2 if the path is not a root or an argument is wrong: with 2, fix the path or the command, without telling the person.
   - `verify.sh`: 0 complies, 1 there are findings, 2 not a root.
   - Its ACCOUNT section says what the account looks at, and WRITING whether something can be fixed.
2. **What is shown.** A box «Decisionbits · mantenimiento · <fecha>» with one row per topic and, in each, in plain words, «bien», what is happening («Mayra y Saúl no han cerrado ninguna sesión») or «no revisado aquí» and why; never «bien» for what was not looked at. Below, only the topics with something, each with what has to be done and by whom, with people's names and dates and without names of sections, scripts or findings. What NOT_REVIEWED says, in one line. If everything is fine, the box and one line.
3. **For the others**, one sentence per person and topic, ready to send: for 1, «abre una sesión en un proyecto tuyo y ciérrala»; for 2 and 5, «abre sesión en <proyecto> y ciérrala al terminar»; for 4, «abre sesión en <proyecto>»; for 3, «decide <lo que espera>»; for everything together, «pide a Claude «haz el mantenimiento de lo mío»». Someone who does not administer is not told the name of a restricted project they do not carry.
4. **At the end**, if WRITING allows it and there is something the account fixes, the exact list of what is mechanical (path and what is created or written) and one question: «¿Arreglo esto?».

## Fix, with the yes

Only with the person's answer in the conversation; never on its own. Before: if more than an hour passed since it was looked at, repeat only `verify.sh` (the download and `bash verify.sh "<RAIZ>"`), not the topics of use. Load `writing.md` (and the whole of `conventions` to create or move). Fix only what the account writes according to ACCOUNT and WRITING: nothing if WRITING says «READ ONLY» or that nothing is fixed («nothing is fixed»). A finished project is not touched.

**Mechanical, with the yes to the list of step 4** (it holds only for that list):

| Finding of the structure | How |
|---|---|
| proyecto incompleto: falta una carpeta | `mkdir` of the empty folder |
| entregable vigente que no está en el bloque Proyectos; a project that already has its line and lacks a deliverable | `close.py --cuenta <correo>` without `sesion`, with `area.linea` (the one the project already has, as it is) and `area.entregables` with all its vigentes as `{"archivo": …}`. `close.py` is then downloaded (`prepare.py … skills/session/close.py`) |

**One by one, with its question**:

| Finding | How |
|---|---|
| proyecto que no está en el bloque Proyectos | first ask whether it is restricted: if so, «restringido: responsable Nombre.»; if not, a line from its `Objetivo`, which is shown |
| nombre que no está en «Quién es quién», persona de baja | if it is the same person with another name, «también: …» in their line; if it is someone else, their line with their account, which is asked; in `guia.md`, with an exact replacement. The context owner's |
| área del mapa sin carpeta | create it (skill `new`) or remove its row; of a restricted one, nothing. The context owner's |
| rows, columns or sections of `guia.md` badly written, «Cómo conectarte» with an old address, time zone, «falta en la raíz», `guia.md` missing | what the finding says, with an exact replacement or the file with its template (skill `new`). The context owner's |
| «Cómo conectarte» with the recipe of a root mounted before 2.0.0 | propose changing it for the line with the link to the guide, `https://decisionbits.com/docs/connect`, as in the template of `new`; the context owner changes it, and the maintenance never writes it on its own (`conventions/setup.md`). `verify.sh` only flags the recipe that installs from an old address, such as `TuOpinas/memoria` (the row above, P49); the one that installs from today's address is looked for by no script: it is seen when reading `guia.md` |
| copia en conflicto de Drive | it is topic 4: it is joined in that project's session |
| nombre de carpeta, nombre de archivo | first, look for what cites it; if a record or something of another area cites it, it is not renamed and that is said; if not, `mv -n` and its own citations are brought up to date. Inside a project, with its trail (below) |
| sin cabecera, cabecera sin estado, cabecera sin actualizado | `borrador` and `basado_en: []`, with its `actualizado` and the `aportacion`, which is asked; in `proyecto.md`, `area.md` or a record it is not touched and that is said. Inside a project, with its trail (below) |
| un nivel de agrupación de más, carpeta prohibida, loose files, «Claude outputs» | move up or move what is useful (skill `conventions`, annex `placing.md`); delete, only with the permission to delete and its yes: in the console, deleting is forever |
| inside a record (enlace wiki, ruta absoluta in `sesiones.md` or `decisiones.md`) | a record is not edited: say so and leave it |
| the rest | what the finding says, in plain words, and ask |

**Out of view** (2.0.0, P68; decisionbits-product/method#2026-12-02-7). IN_VIEW lists what is no longer in force and is still where it was: each closed project, each archived area (its row of `guia.md` says «Archivada el …») and each replaced deliverable, with where it goes (`<area>/_ARCHIVO/<proyecto>/`, `_ARCHIVO/<area>/`, `entregables/_ARCHIVO/`) and whether this account moves it or whose it is. A project is moved by whoever answers for the project (its «Responsable:»; without one, the area's), and an area or a deliverable by whoever answers for the area, as in `close.py`. An archived area with some project open comes out as «waits», naming its open projects, and does not move until all are closed or moved. What is in its place and in `_ARCHIVO` at once (a stray folder, returned by a session after another moved the project) comes out in one line «in two places» with both paths: nothing moves, and its responsible decides which stays and merges or renames the other (fixes 4, 5 and 8 of F13's review). An archived area whose row does not say «Archivada el AAAA-MM-DD.» (the earlier form, «Archivada: …», or an area that only archives its Estatus) comes out in one line «guia.md row» with the row proposed in the new form, the only one the board reads: the session writes it in `guia.md` with the yes of whoever answers for the common context (fix 11). It is shown grouped by responsible; what belongs to another account is only named, so it is asked of whoever carries it. With the person's yes to that list (it holds only for it), `maintenance.py "<RAIZ>" --cuenta <correo> --plugin <VERSION> --mover <ruta> --mover <ruta>…`, with each path by its usual name, on the computer, in one single device_bash: it writes one line MOVED or REJECTED for each and never moves what another account answers for. A move is a `rename` of the folder or the file, which keeps its limited access, its links and its history; it is never copied and deleted, and if one fails it stays in view and that is said. The first one raises «Versión mínima del plugin» of `guia.md` to the version that brings `_ARCHIVO`, because an earlier plugin does not look for it there. Nothing changes name or identifier: citations, «Afecta a» and `basado_en` stay as they are. The scheduled task only lists: moving always asks for the person's answer. In TuOpinas, today's 35 are moved this way with the 2.0.0 candidate, in a maintenance session.

Three findings of one same area folder with capitals or an accent («área del mapa sin carpeta», «carpeta de área que no está en guia.md» and «nombre de carpeta») are one: the folder is renamed, no other is created. At the end, `verify.sh` again, and say what is left.

**The trail in the log** (1.26.8). What is moved, renamed, given a header or has a citation brought up to date inside a project changes date; so that its next opening does not give it as work without a session, and whoever works there knows why it changed, each project with such fixes leaves an entry «## AAAA-MM-DD (mantenimiento)» in its `sesiones.md`. `close.py` writes it, never the conversation, and it needs the console: without it the fix is done anyway, without an entry, and that is said. Per project, with `cambios.json` the same in both calls:

```json
{"mantenimiento": {"nombre": "<NAME de la apertura>", "arreglos": [
  {"ruta": "taller/a.md", "que": "cabecera"},
  {"ruta": "entregables/b.md", "que": "movido", "de": "b.md"},
  {"ruta": "entregables/c.md", "que": "cita"}]}}
```

«ruta» is where the file ends up, in `entregables/` or `taller/`; «de», where it was («movido» or «renombrado»), anywhere in the project outside `restringido/`; «cita», a file that only had a citation brought up to date after renaming another.

1. Before fixing, `close.py "<RAIZ>" <area>/<proyecto> cambios.json --cuenta <correo> --comprobar`. What it returns in `con_trabajo_sin_sesion` changed after the last real close: it is someone's work that nobody registered, it is not fixed now and that is said («<archivo> lo cambió alguien sin sesión: se arregla cuando se registre»), and it leaves the list. With several projects, all the `--comprobar` in one single device_bash.
2. Fix what is left.
3. The same call without `--comprobar`, with the list of what was fixed (all the projects in one single device_bash). It writes «Arregló:», «Último cierre:» (the instant of the last real close, which is what the opening, the maintenance and the board compare with) and «Escrita:» (each file is discounted up to that time; if someone changes it afterwards, it comes out again). It refuses a file that does not exist or did not go through step 1. It is not a session: it does not rotate the log, does not notify the board and carries no closing box; in the maintenance's answer one line per project is enough.

`close.py` refuses it, writing nothing, if the account is neither responsible nor collaborates in the area or the project, if the project is finished (and then it is not fixed either), with a key it does not know, and if the root asks as a minimum for a plugin earlier than 1.26.8, because an old plugin would count the entry as a session. WRITING of `maintenance.py` already says so; in that case the fix is done anyway, without an entry. What is fixed outside a project (`area.md`, `guia.md`, a new folder) leaves no entry.

## Scheduling it

«Programa el mantenimiento», in the conversation of whoever administers the folder, in the app of the computer that has it mounted (checked first with a device_bash; without a console, it is not scheduled and that is said). It needs the «Claude Code Remote» connector (`ToolSearch` of `create_trigger`, `list_triggers` and `update_trigger`).

- **The person picks the cadence.** Suggest weekly while the team starts and monthly once it works on its own; ask, with that suggestion.
- **One task per organization.** With `list_triggers`, look for «Mantenimiento de la memoria <organización>». If it exists, do not create another.
- **Creating it.** `create_trigger`: that name, `CRON_TZ=<zona de guia.md> 40 12 * * 5` (Fridays at 12:40; the monthly one runs on the first of the month, its prompt decides it), tied to the computer (`requires_local_device`), with the absolute path of the root on this computer in `folders` (the one of `get_device_info`). Without a valid zone in `guia.md`, ask. The prompt is `maintenance-prompt.md`, beside this file, with `{{ORGANIZACION}}`, `{{CARPETA}}` (the folder's name under `$HOME/mnt/`), `{{CUENTA}}` (this account's e-mail), `{{ZONA}}`, `{{DIAS}}` (7 or 31) and `{{CADENCIA}}` (`semanal` or `mensual`) replaced, all at once. Creating it asks for an approval in the app.
- **Changing the cadence** is changing the prompt: `update_trigger` with the whole new prompt (`{{DIAS}}` and `{{CADENCIA}}` together). In a task tied to a computer it takes effect only when the person approves it in that computer's app; until then, say so, do not work around it. The same if `maintenance-prompt.md` changed with a version of the plugin.
- **Another computer.** The task cannot be moved to another computer. From the new one, with the root connected, create the task as above and turn off the old one with `update_trigger` and `enabled: false`; it is not deleted, so as not to lose its history.
- Say it in three lines: when it runs; that the computer has to be on with the app open at that time, and if it is not, it warns and retries until 18:00 that day; and which approval it got (the `permission_mode` of the result): if it is not automatic, that they set it to «Automatically approve» in the task's settings, because it runs scripts on the computer with nobody in front. That approval is for looking: fixing always asks for the person's answer.

**When the task runs** (its prompt follows this): steps 1 to 4 of «How», with the account and the folder of the prompt, without opening a session or writing anything; the list and «¿Arreglo esto?» stay waiting for the person to open that conversation and answer. If the computer does not respond, as with the board's task: a notice, «El mantenimiento de <organización> está esperando tu computadora: abre la app de Claude y lo corro en 15 minutos», a `send_later` to this same session in 15 minutes, and so on until 18:00 (the task's time), notifying only the first time; if at that time it is still not there, a last notice: «Hoy no corrió el mantenimiento de <organización>; pídelo cuando quieras: «haz el mantenimiento de la carpeta»». At the end, a notice: with something, «La memoria de <organización> tiene <n> cosas por atender: abre esta conversación»; with everything fine, «La memoria de <organización> está al día»; if it could not run for another reason (the download, the path, the account), «El mantenimiento de <organización> no corrió: <motivo>». The notices go with PushNotification (if it does not exist, SendUserMessage).
