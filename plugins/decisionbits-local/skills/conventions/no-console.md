# Without a console

Annex of the contract (`conventions`, section 1). It says how the root is read and written when it is connected but the computer's shell does not see it. It happens to a Google Drive for desktop drive on Windows, with a letter (G:) or hanging from a folder: the app does not mount it in its shell even though the folder is connected and has access. The tools that list, fetch and write files do reach it, and with them work goes on as with a console: opening and closing a session, saving, creating areas and projects, moving material, the board. It is slower and costs more tokens, nothing else. Any skill reads it as soon as it knows there is no console, before reading or writing in the folder.

**Opening and closing a session always go this way**, with a console or without it (shared-memory/plugin-memoria#2026-12-01-14, skill `session`): «The copy» and «Writing», below, are how they stage, register and return files. What follows about knowing whether there is a console is for the other skills.

## How to know

Once per conversation, the first time the folder is needed, with the computer's tools already loaded (`ToolSearch`, if they are deferred): `device_bash` with `ls "$HOME/mnt/"`, looking for the root's folder (the one with `guia.md` and `metodo.md`; its name is the last segment of its path on the computer, sometimes with the name of the folder above in front). If it is there, there is a console and nothing in this annex applies. There is no console if it is not there even though `get_device_info` gives it as connected (the tool usually adds that it could not be mounted), or if after looking for it the conversation has no `device_bash` but does have `device_stage_files`.

- Access to the folder is not asked for again: it already has it. The person is not asked to change anything in Drive, to add the folder again or to do anything by hand.
- It is said only once, in one line: «Tu computadora no deja abrir la carpeta desde la consola de Claude (pasa con Google Drive en Windows); trabajo igual, algo más lento.» And work goes on.
- It is not saved anywhere: each conversation checks it again, so the day the console mounts the folder the usual path comes back without anyone doing anything.

## The copy

Work is done on a copy of what is needed, in the conversation's container:

- **The root's path on the computer** is the one `get_device_info` gives (`connectedFolders`). Every call uses that path plus the file's relative path.
- **Fetch**: `device_stage_files`, up to 50 files per call. If a file in the list does not exist, depending on the app's version the tool rejects the whole call (it is repeated without it) or returns it with `error` and fetches the rest: both cases are fine. It leaves them in `/mnt/user-data/uploads/<carpeta>/<ruta relativa>`; that folder, «the copy», is the part of the first `stagedPath` that comes before the relative path. It is read with the container's file tools. What does not arrive is treated as with a console, where what the account cannot read does not come down to the computer either: what is inside is not assumed. The copy is named like the folder in the conversation, which is not always the root's name: until the first `stagedPath` is in hand, it is not taken as known.
- **List**: `device_list_dir` on the folder needed, recursive only if needed (it reaches five levels and 2,000 entries; deeper, the subfolder is listed). The files' real dates are in their `mtimeMs`: those of the copy are when it was fetched.
- **`mirror.py`**, at the plugin's root (`../..` from any skill's directory), keeps the copy and its state: what to fetch to open (`rutas`, and `falta` for what does not exist), what is going to be written (`registrar`, `nuevo`), what to return (`devolver`) and what was written (`hecho`). Its header says how it is used. As soon as the copy is complete, `mirror.py instantanea "<la copia>"`: that way it warns of anything that changes without being registered.
- **The plugin's scripts** (`open.py`, `close.py`, `permissions.py`, `build_view.py`, `apply_changes.py`) run in the container, from the installed plugin, on the copy. Nothing is downloaded. `open.py`, `close.py` and `build_view.py` take `--sin-fechas`, because the copy's dates say nothing.
- **The outputs.** What is returned goes through an outputs folder (`/mnt/project-files/` in a project conversation); `mirror.py hecho` empties it as soon as nothing is pending, and nothing from `restringido/` is left there.

## Writing

Only what was registered when fetched or declared new is returned: a file of the copy may be old, half done or empty, and writing it on top would erase the real one.

1. **Before writing in a file that exists**, it is fetched (again, if it was fetched more than a few minutes ago or if this session already returned it: nothing is ever written over what has not been read) and registered with what `device_stage_files` gave: `mirror.py registrar "<la copia>" <ruta> <mtimeMs> <bytes>`. If it exits with 3, the file has not arrived whole yet: wait a few seconds and repeat.
2. **A new file**: first, `device_list_dir` of its folder confirms it does not exist (if it exists, it is case 1), and it is declared with `mirror.py nuevo "<la copia>" <ruta>`.
3. **It is written in the copy**, with the container's file tools, with all the rules of `writing.md`.
4. **It is returned**: `mirror.py devolver "<la copia>" "<ruta de la raíz en la computadora>"` prints the batches, each entry with its `stagedPath`, its `devicePath` and, if it is not new, its `expectedMtimeMs`. Each batch goes as is to one call of `device_commit_files`, which creates the missing folders. Then, `mirror.py hecho "<la copia>"` with the relative paths of what the tool wrote (`written`). What comes out in `retenidos` (an empty `.md`, one that lost its header or one that shrinks to less than half) is not returned: it is reviewed, and only if the change is on purpose is it repeated with `--forzar <ruta>`. What comes out in `sin_registrar` changed in the copy without being registered: it is registered or declared, as in 1 or 2, and returned again.
5. **If it rejects a file for its date**, someone wrote in it meanwhile. This session's work is in the `stagedPath` that `devolver` gave: the file is fetched again, registered, a new listing is taken and this session's work is added to what is there: in `sesiones.md` and `decisiones.md`, which only grow, by repeating `close.py` on the copy with what concerns that file (an entry already there is not repeated); in a living file (`proyecto.md`, `area.md`), never with the earlier `estatus`, which would erase the other person's: say what changed, rewrite the `Estatus` on top of what is new and show it before writing it (`close.md`, «Back to the folder»). It is returned once. If it happens again, say so and stop. It is never forced.

An empty folder cannot be returned: it appears with its first file. If the structure asks for it empty (the three folders of a new project), it is created with the connector, as below.

## Moving, renaming and sending to the trash

The computer's tools do not move, do not delete and do not create empty folders. Without a console, this is done with the Google Drive connector, and it is, with the permissions (`permissions.md` of `session`), the only thing a session with the folder connected uses it for: to locate files and folders, create folders, move, rename and send to the trash; never to read or write content. Before moving something this session changed, it is returned; after moving it, it is moved the same way in the copy.

- **The root in Drive**: `search_files` with `title = 'guia.md'` and `excludeContentSnippets`; it is the parent folder (`parentId`) of the one with the same size as the folder's `guia.md` and a `metodo.md` beside it (`parentId = '<id>' and title = 'metodo.md'`). If in doubt between two, ask. Its id holds for the whole conversation.
- **Each file or folder**, segment by segment from the root: `parentId = '<id del tramo anterior>' and title = '<tramo>'`.
- **Move or rename**: `update_file` with `parentId` (the destination folder) and, if the name changes, `title`. The file is the same: it keeps its history and its permissions. A destination folder that does not exist is created first with `create_file` and the folder type.
- **Send to the trash**, only where the method allows deleting and with the person's yes: `trash_file`. It stays in Drive's trash.
- **Afterwards**, the change takes a while to reach the computer: it is checked with `device_list_dir` of the folders touched, retrying a few times, and nothing is written in them until it arrives. The other way round, a file this session just returned may not be in Drive yet: if `search_files` does not find it, wait and retry, never create another. If writing is enough (a file this session creates), it is written straight in its place and nothing is moved.
- **Without the Google Drive connector** nothing can be moved. Say in one line that it needs connecting and offer to do it (`SuggestConnectors`, which leaves it one click away); meanwhile, go on with the rest. The person is never asked to move files by hand.

## What the board lacks without a console

Without file dates, the board of a person without a console does not inventory the `taller/` in «Qué hay» (the copy never fetches it), does not warn of work without a session (the session gives it when opening the project), gives no date to a deliverable that does not carry one in its header (those that are not .md show without a date) and does not count what is in «Claude outputs». The rest is the same.
