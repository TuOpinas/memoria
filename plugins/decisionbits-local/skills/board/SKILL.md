---
name: board
description: Sets up, updates and syncs a person's board over their organization's folder, a page that shows the whole folder (areas, projects, status, decisions, next steps) generated from the files and brought up to date when whoever set it up asks, with the page's button or with 'sincroniza el tablero'. Use it when they say 'monta el tablero', 'monta mi tablero', 'quiero ver la carpeta sin abrirla', 'actualiza el tablero', 'sincroniza el tablero', 'regenera la vista', 'pon el tablero al dia cada manana', 'pon el boton de sincronizar', 'cambie de computadora' or ask why the board does not show something.
---

# Board

A page that shows the organization's folder without opening it, generated from its files. Before writing in the folder, load the annex `writing.md` of `conventions`, whose prohibitions apply to everything that follows; setting it up, and a sync with an empty queue that only updates `metodo.md` (an exact copy of the plugin's), do not need it.

Five rules that do not change:

- **The board belongs to one person.** Each person sets it up from their account, over the connected root, and it runs with their permissions: what that account does not read comes out as «restringido», and what its update writes in the folder it writes with their permissions. It shows everything that account reads, also what is restricted and the log, so it is not shared: whoever wants to see it sets up their own.
- **The folder is the source.** The board reads the root's public surface (`guia.md`, the `area.md` files and, of each project, `proyecto.md`, `decisiones.md`, `sesiones.md` and the headers of `entregables/` and of `taller/`), and, of a development project, whole, the design, the plan and the follow-up its section names (1.28.0; since 2.0.0, P61, neither the architecture nor the data's detail: the drawings are separate pages). It never opens `fuentes/`, `restringido/` or `base/`; of `taller/` it reads only header and title, and of `fuentes/` and `taller/` it looks at the dates, to warn about work without a session.
- **The board does not write in the folder.** From it one only marks a task done or a new date (2.0.0, P59); both wait in the page's queue and the update writes them, only in the areas and projects where the account that launches it is the owner or collaborates; what belongs to another area waits in the queue, and the board says whom to pass it to. A task that talks about deciding is not marked done: it is decided in a session of the project. Everything else (notes, corrections, priorities, answers, suggestions) is worked on in a session, not on the board.
- **It is brought up to date when whoever set it up asks («Se pone al día cuando quien lo montó lo pide»).** That is the sentence, and it is the same in the contract, in the recipe of `new`, in the README and in the help. Closing a session launches nothing (each update spends from the plan): it leaves its mark in the collection `cierres` of the base, and the page, when opened, warns with a dot on the button «Sincronizar ahora» about the closes it does not show yet. That button, beside the organization's name, launches the board's task (without a schedule, created when setting it up); «sincroniza el tablero» also works. Running it every morning is optional and is created only if they ask.
- **It lives outside the root.** The page, its data files, its base, the scripts and the task belong to the account of whoever set it up. Nothing goes into the folder, not even a link: the board is found by its name, which is fixed, among the account's artifacts.

## What it shows

A single board per person and root: everything their account reads; what it does not read comes out with its name and its owner. Inicio, each area and each project are one page each, without tabs, read from top to bottom (2.0.0, P59, decisionbits-product/plugin#2026-12-01-6): Inicio says how each area is doing, what is yours (seven in view) and where to start; an area, its summary, its projects, what was decided recently and its documents; a project, its status, what follows, what was decided, its documents (the current ones first, the drafts with a selector and the taller as a number) and its latest sessions. A development project continues with «Qué es» (from its design: objective, scope, how it works, rules and what is open, and a line with what a design from before 2.0.0 lacks), «Prototipos» and «Fases y piezas» (each piece with its state from the last follow-up and its date; the closed phases, in one line), and a code icon in the index (2.0.0, P61). The data model and the architecture are not drawn on the board: they are two pages the skill development writes beside the architecture when generating it, and the board links them like a prototype only if they exist; a sync never touches them. Whoever administers the folder (the line «Administra» of `guia.md`) sees on their own board one more page, «Carpeta» (P60): the people and the access the guide declares, the last review of the Drive permissions, what has been overdue for more than two weeks with the maintenance's warnings, and the activity of the last 28 days by person and by area. The help lives on decisionbits.com, linked in the index. «Tarea» is the page's word for each line of «Siguientes pasos».

In the skill's folder: `view.html` (the page) and `fuentes/` (its fonts, with the OFL notice), the scripts (`build_view.py`, `upload_plan.py`, `data.py`, `apply_changes.py`), the update's annexes (`queue.md`, `regenerate.md` and `judgment.md`), `task-prompt.md` (the task's prompt) and `task.md`, which only redirects tasks with the prompt from before 1.24.9. The update's steps are the skill `board-task`, which the scheduled task loads; in a session they are read from `../board-task/SKILL.md` from this directory. None of this is copied to the root.

## When

**Set up**: "monta el tablero", "monta mi tablero", "quiero ver la carpeta entera sin abrirla". «Monta el tablero completo» or «el público», from someone who knew the earlier versions, sets up this same one, and one line says there is only one now.

**Update**: "actualiza el tablero", or when the board shows that its page and the plugin run different versions.

**Sync**: "sincroniza el tablero", "regenera la vista", "lo que marqué no aparece en la carpeta". It is the update by hand; the same one the page's button launches.

**Daily task**: "pon el tablero al día cada mañana". Only when they ask for it. The button already comes with the board; "pon el botón de sincronizar" on a board that does not have it is «Update».

If more than one root is connected, ask which one. A session sets up a single board.

## Before setting up

Four checks, and at the first one that fails say what is missing and stop:

1. **The connected root is complete**: it has `guia.md` and `metodo.md` in its first level. If only an area's folder is connected, the board cannot be set up.
2. **There is not one already** of this root in this account (`list_artifacts`, or `Artifact` with `list`, and `list_triggers`): «Tablero <organization>» (or its name from before 1.18, below). If there is, offer to update or sync it.
3. **The account has what is needed**: the board's tools (the connector `claude-artifacts`, or the earlier ones, `Artifact` and `ArtifactData`: «WHERE EVERYTHING IS» of the skill `board-task`), with the database, user and connector capabilities, `device_stage_files` and `device_commit_files`. It is checked with `ToolSearch`; whatever is missing is named.
4. **The computer is available** and the root connected. With a console, the root is seen in `$HOME/mnt/` of the shell, and if it does not appear it is requested with `device_request_folder_access` by its path. If the shell says it could not mount it, it is «NO CONSOLE» of the skill `board-task`: nothing is requested and it is set up anyway, over a copy.

## Set up

**1. Publish the page.** `python3 <skill directory>/data.py pagina <skill directory>/view.html <scratchpad>/pagina --titulo "Tablero <organization>"` (<organization>: what comes before the «·» in the title of `guia.md`) leaves the front page `index.html` and its code in `vista-<version>.css` and `.js`, and names the design system's fonts, which are published from the skill's `fuentes/` as `fuentes-<version>/…`. It is published as a new artifact with the icon `dashboard` and that title: `publish_files`, without `slug`, with the «archivos» it printed exactly as they are; or `Artifact`, with `index.html` as `file_path` and the rest in `files`. And this capabilities declaration, identical for every board (with the connector, `mcp__claude-artifacts__declare_capabilities` right after publishing; with `Artifact`, in the same publication):

```
db: reglas [{path: "", read: "view", write: "admin"}, {path: "cambios", read: "view", write: "interact"}]
user: {}
mcp: servers [{server: "Claude Code Remote", tools: ["fire_trigger"]}]
```

With that, whoever set it up sees it, acts from it and launches the sync; the task and the editors write the base. The rule of `cambios` stays the same in all of them so that none has to be published again with other capabilities.

**2. The button's task.** It is always created, without a schedule, as «The button's task and the daily one» below says, and its id is passed to the generator in step 3 with `--manual`; if the person also asks for it to run every morning, it is created with a schedule instead of without. Creating it asks for an approval in the app, which is part of setting up. If the connector «Claude Code Remote» is missing, it is set up anyway, with the button off saying the connector is missing, and that is said in one line.

**3. Generate.** Steps 0, 1 and 5 of the skill `board-task` and `regenerate.md` exactly as they are (the starting version is the one the publication of step 1 returned; without a console, with its «NO CONSOLE»), as the first time (`--primera-vez`, `--sin-archivos`). No document passes through the conversation.

**4. The first «Por dónde empezar», and publish.** Step 6 of `regenerate.md` (how, in `judgment.md`), before publishing: otherwise the page comes out without that section until the next update. Then, PUBLISH of the skill `board-task`, with `--vista` and `--enfoque`.

**5. Check.** Open the artifact (`Artifact` with `open`, or give the link) and see that it paints the root with its areas.

### What I answer when done

Four lines, without recapping the steps:

- What was set up: the board, with what it shows.
- **When it is brought up to date:** when whoever set it up asks, with the button beside the organization's name or with «sincroniza el tablero», with the computer on and the app open; when opened it warns about the closed sessions it does not show yet. If several people write in that root, offer the daily task in one line.
- **It is not shared:** it shows everything their account reads, also what is restricted; whoever wants to see it sets up their own.
- **The help** is on decisionbits.com, linked at the foot of the index.

## Update

With a new version of the plugin, **the chain is automatic**: the next update runs with the new plugin, sees that the page is of another version and republishes it at the same URL (step 1d of the skill `board-task`). The task loads the skill of the installed plugin (`task-prompt.md`), so each version changes what it does without anyone approving anything; only if that short prompt changes does Inicio mark it and ask for «actualiza el tablero» once.

«Actualiza el tablero», by hand or when the task asks for it:

1. Find the artifact by its name with `list_artifacts` (or `Artifact` `list`): «Tablero <organization>» (or its name from before 1.18).
2. The new page goes in the sync of step 4, together with the data (step 1d of the skill `board-task`): it is not published alone. What was marked, the focus and the corrections survive.
3. If the board has no task, create the button's one as in step 2 of setting up. If it has one, compare its prompt with `task-prompt.md` substituted, with the MODO its prompt already says, with `data.py prompt` as in step 1d of `board-task` (prompt and slots with Write), never by hand. If it changed, ask to rewrite it with `update_trigger`; in a task bound to a computer it only takes effect when the person approves it in the app of that computer, and until then that is said, not worked around. Never delete the task to create another: its history and its computer are lost.
4. Sync once (below) so that `meta/estado` carries the new version.

**I changed computers.** The task is bound to the computer where it was created and to the root's path on it, and `update_trigger` changes neither the one nor `folders` (1.26.6). From a conversation of the app on the new computer, with the root connected: find the task by its name (`list_triggers`), create another as in «The button's task and the daily one», with this computer's path, turn the old one off with `update_trigger` and `enabled: false` (it is not deleted: it keeps its history) and sync once passing the new id to the generator. If only the path changed on the same computer, it is enough to change `{{RUTA_RAIZ}}` in the prompt with `update_trigger` and approve it in the app.

## The boards from before 1.18

Up to 1.17 there were two modes, public and complete; each board moves to the current one on its own in its next update, and its task, with the earlier name and prompt, is not touched. They are called «Tablero <organization> completo», and their prompt says MODO `publico` or `completo`, which is not changed. **Whoever had both** of the same root is left with two identical boards: when opening a session, setting up, syncing or updating, say it once and propose keeping the one that was complete and deleting the other (the one that carries `paso_a_completo`, or `modo: publico` if it was not updated yet) with its task, `Artifact` with `delete` and `delete_trigger`, only with their yes; if they say no, do not propose it again in that conversation.

## Sync

The update in this session, with the root connected: steps 0 to 8 of `../board-task/SKILL.md` exactly as they are, with their annexes when they ask for them and their «WITHOUT ASKING ANYONE FOR ANYTHING», with the session's account in `--cuenta` (MODO, the one of its task's prompt, or `completo`; 1c is skipped if this session already updated `metodo.md` when opening). The task's id, if there is one, is found with `list_triggers` (the active one whose prompt carries the board's URL). It is useful when another person worked in the folder or when there are tasks marked as done or new dates that should not wait for the next update.

## The button's task and the daily one

It is the same scheduled task in both cases, with or without a schedule, and in both the page has the button «Sincronizar ahora». The connector «Claude Code Remote» is needed; it is checked with `ToolSearch`.

- **Only the button**, the usual one: created when setting up, without `cron_expression` or `run_once_at`, so it only runs when pressed.
- **Every morning**, if they ask for it: Monday to Friday at a morning hour that is not on the hour (9:35 if they do not say otherwise).

With `create_trigger`: name «Regenerar tablero <organization>», bound to the computer (`requires_local_device`) and with the root's folder in `folders`. The prompt is `task-prompt.md` with its four slots substituted: `{{ORGANIZACION}}`, `{{RUTA_RAIZ}}` (the absolute path of the root on the computer), `{{URL}}` (the artifact's) and `{{MODO}}`, always `completo`. If there is already a task of that board, propose changing it as in step 3 of «Update». Then sync once passing its id to the generator, with `--manual` if it has no schedule, and the button turns on.

When done, two things are said. **The task's model:** it is born with that of the session that creates it and is only changed in its settings, in the app; Opus is advisable. **The computer on:** with the button, on and with the app open when it is pressed; every morning, if it is off at that hour, it warns and retries until one in the afternoon.

## The plugin's files on the computer

The computer does not see the plugin, and each session starts with its VM's `$HOME` empty. There are two cases:

- **`metodo.md`, when bringing a root up to date** (`session` when opening, and step 1c of the skill `board-task`): it goes directly. Copy the one of the plugin in use (`../../metodo.md` from the skill directory; never search for other copies with `find`) to an outputs folder of the container (`/mnt/project-files/` if it exists; if not, `/mnt/user-data/outputs/`), `metodo-<version>/metodo.md`, one per version, which is reused (`open.py --metodo-para-subir` makes it and checks it: the content does not change within a version, so an earlier copy is the same). Write it over the root's with `device_commit_files` (`stagedPath`: that copy; `devicePath`: the root's path from `get_device_info` plus `/metodo.md`) and check that the root says the new version: with a console, with `head -1`; without one, bringing it with `device_stage_files`. If it does not say it, repeat once with another folder. If that tool is not there or refuses the write, download it as below (destination `$HOME/tablero`) and copy it from there, already checked.
- **The scripts that run on the computer** (`open.py`, `close.py`, `permissions.py` and `maintenance.py` of `session`, `verify.sh`; `build_view.py` and `apply_changes.py` of this skill) cannot go to the root, so they are downloaded. Without a console nothing is downloaded: they run in the container, over the copy.

**The download, always the same.** Never paste a file's content into a command. With Bash, in the container, `python3 <plugin root>/prepare.py '<destination>' <paths inside the plugin>` (the plugin root is `../..` from any skill; the destination, `$HOME/tablero` or `$HOME/memoria`, in single quotes). It prints VERSION, METHOD and two commands for `device_bash`: DOWNLOAD brings the files from the public repository at the installed version and checks them; RETRY, the same with `main`. Use what comes after the label and its space, followed by ` && <what is run>`. If that does not match either, copy the file with a heredoc with a single-quoted delimiter and check it with `sha256sum`. A file that does not match is never used, and the destination is always outside the root.

## What I never do

Besides the prohibitions of `conventions` (annex `writing.md`):

- Pass the content of the board's documents through the conversation (with `cat`, pasted or as `data`).
- Write anything of the board in the root (not the link, nor scripts, nor outputs, nor the queue): only the mechanical part of the queue goes into the folder.
- Set up a board without saying it is not shared.
- Close from the board a task that talks about deciding: it is decided in a session of the project.
- Share the board, or tell someone how to share it.

## Example

**User:** monta el tablero

**Answer:**

> Montado. «Tablero Acme», con las 4 áreas y los 11 proyectos de la carpeta (`legal/` solo con nombre y responsable: tu cuenta no la lee) y «Por dónde empezar» con tres grupos.
>
> Se pone al día cuando quieras, con el botón junto a «Acme», arriba a la izquierda; al abrirlo, un punto en ese botón te avisa si hay sesiones que aún no muestra. En Acme escriben cinco personas: si quieres ver lo de los demás cada mañana sin pulsar nada, puedo hacer que corra solo de lunes a viernes. Muestra todo lo que lee tu cuenta, así que es solo para ti: quien quiera uno, que lo monte. La ayuda está en decisionbits.com, enlazada en el índice.
