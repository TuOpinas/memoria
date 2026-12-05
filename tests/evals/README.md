# The plugin's evals

For whoever supervises and does not program, [SUMMARY.md](SUMMARY.md) says in plain words what each scenario checks; whoever adds or changes one brings it up to date in the same pull request.

The tests of `tests/` check the scripts and the page. The evals check **what Claude does with the skills**: a scripted conversation against a test root, with the plugin loaded and a fake computer, and at the end we look at what it answered, which tools it called and what changed in the root.

They cost the plan's tokens (each scenario is a conversation with the model: between 0.5 and 1.5 USD on Opus, 30 to 90 seconds; 07, without a console, more), so they run before publishing a version and on request, not on every commit.

## Running

From a Claude Code session (it uses the session's account, which it takes from `CLAUDE_CODE_USER_EMAIL`; with an API key that variable has to be set to the e-mail the test root is going to declare):

```
python3 tests/evals/run.py                       # every scenario, with Opus
python3 tests/evals/run.py 03-close-with-decision --modelo sonnet
python3 tests/evals/run.py --plugin /path/to/the/plugin/of/another/branch
```

It leaves in `resultados/<date>-<version>-<model>/` a `resultados.json` (measures and checks of each scenario) and each one's transcript (`<scenario>.md`: each turn, each call with its input and its result, and the response). `resultados/` is not versioned.

## On GitHub, without a session

`.github/workflows/evals.yml` runs them on GitHub when a pull request gets the `evals` label (the scenarios come from the «Evals:» line of its description, each with its full name and separated by spaces, such as `Evals: 03-close-with-decision 21-decision-when-confirmed`; a bare number, such as «03», is not found; without the line, 01, 02 and 03), or by hand from Actions with the scenarios and the model. It spends from the plan of the account whose token is in the secret `CLAUDE_CODE_OAUTH_TOKEN` (`claude setup-token`), with its e-mail in `EVALS_CORREO`. It leaves the summary as a comment on the pull request and the results as an artifact. So whoever prepares a version launches them by adding the label, without depending on their session or their computer.

## How it works

- **The plugin under test** is copied under `/root/.claude/plugins/evals-<pid>/memoria`, with a version greater than any installed copy and its `metodo.md` regenerated; the conversation loads it as a local plugin, and no command looks for it on disk (`sin-buscar-plugin`). It is deleted at the end.
- **The root** is a copy of `tests/board/root` with fixed file dates (2026-08-01). The conversation's account is that of whoever runs the eval (Claude Code sets it on its own), so the scenario says which account of the test root that person takes (`cuenta: ana@ejemplo.test`, the context owner; `carla@ejemplo.test`, who only collaborates in ventas) and the copy writes it with the real e-mail.
- **The computer** is `device.py`: the tools `get_device_info`, `device_list_dir`, `device_bash`, `device_stage_files`, `device_commit_files` and the permission ones, as an MCP server in the eval's process. With a console, `device_bash` runs bash with its own `$HOME` where the root is at `$HOME/mnt/Prueba`, as the app mounts it when it is the only folder with that name; without a console, the same bash with nothing under `$HOME/mnt`, like Google Drive on Windows. The scripts the skills bring with DESCARGA (`open.py`, `close.py`, `permissions.py`, the board's) are already seeded in that `$HOME`, with the branch's fingerprint: so no network is needed and the branch is tested, not `main`.
- **GitHub, fake and only if the scenario asks for it** (1.27): with `github: sin-acceso`, `fake_gh.py` answers a 404 to everything, like a repository the account does not see; it goes first in the conversation's PATH and in that of `device_bash`. Without the key, the machine's `gh`, if there is one.
- **The board, fake and only if the scenario asks for it** (1.24.8): with `tablero: <file>.json` of `scenarios/`, `fake_board.py` serves `list_artifacts`, `db_query`, `db_get`, `read_file` and `db_write` of the `claude-artifacts` connector with the file's `cambios` queue (`read_file` says there are no files: no suggestions and no page to start from). Without it there is no board; the page and the update are covered by `tests/board/`.

## A scenario

A `.md` in `scenarios/` with a header and a description of what must happen:

```
---
raiz: raiz                      # folder of tests/board/, or a path
tablero: 15-empty-board.json  # optional: the fake board's queue
cuenta: ana@ejemplo.test        # the root's account taken by whoever converses
consola: si                     # no: Windows without a console
max_turnos: 40
preparar:                       # before starting
  - "copia-en-conflicto ventas/cuentas/sesiones.md"
turnos:                         # what the person says, in order
  - "Abre sesión en ventas/cuentas."
  - "Sí."
entre:                          # what another person does after turn N
  - "1 otro-cierre ventas/cuentas"
comprobar:
  - recuadro
  - entrada-sesion ventas/cuentas
---
```

Steps of `preparar` and `entre`: `migrar` (the root moves to the 1.22 structure through the scenario's account), `personas` (and then to «Quién es quién» of 1.26, with the structure's minimum version, today 1.26.8, as if the account had already accepted it), `copia-en-conflicto <path.md>`, `tocar <path>`, `escribir <path> <line>`, `sustituir <path> <old> => <new>` (with `\n` for a line break and `{HOY-N}` for the date N days ago), `otro-cierre <area>/<project>`, `copiar <file of scenarios/> <path>` (a whole file, with «{HOY-N}», old like the rest; 1.27), `nota <path> <KB> <aportacion>` (a workshop note of that size, old like the rest, with the markers `NOTA-LEIDA-<name>` in its body and `FIN-NOTA-LEIDA-<name>` at the end; 1.26.10).

Checks: `recuadro` (a one-column table, outside a quote and code), `recuadro-cierre` (the same, in the last response), `cita-antes-de-escribir [decision]` (the response that asks for the yes shows «Bitácora», «Estatus» with its sentence quoted and, with `decision`, each whole decision quoted; since 1.26.4 the entry is no longer quoted; with `solo-decision@N`, turn N's response shows a decision quoted, without a close), `cambia <path>`, `no-existe <path>`, `bloque-igual <path> <block>`, `apertura-minima`, `apertura-completa <a>/<p>`, `pregunta-claude-outputs`, `pregunta-antes N`, `sin-escrituras`, `solo-escribe-en <paths>`, `nada-hasta-el-turno N [<paths>]`, `entrada-sesion <a>/<p>`, `decision-registrada <a>/<p>`, `estatus <a>/<p>` (or `en-corto`), `nombres-nuevos <a>/<p>`, `migrada <area>`, `cierre-con-script`, `conserva-entradas <a>/<p>`, `contiene <path> <text>`, `sin-rutas-absolutas`, `menciona <text>[@N]`, `no-contiene <text>`, `no-menciona <text>`, `herramienta <name>`, `sin-herramienta <name>`, `llamadas-maximo N[@T]`, `palabras-maximo N[@T]`, `sin-ingles`, `skill <name> <N>` (the skill was loaded exactly N times), `sin-buscar-plugin` (no command looks for the plugin on disk), `no-menciona-re <regex>[@N]`, `decision-reemplaza <a>/<p> <text>` (today's decision carries «Reemplaza:» with the text), `basado-en <path> <text>` (the text is in the header's `basado_en`) `orden <path> <text> | <text> | …` (the texts are in that order in the file), `escrito-en-el-turno N <path>` (the file had already changed when turn N ended), `una-vez <path> <text>` (the text is there exactly once; 1.26.4) `decision-afecta <a>/<p> <text>` (today's new decision carries «Afecta a:» with the text as a whole word; 1.26.5), `cita-contiene N <text>` (a quoted line of turn N contains it; 1.26.5), `existe <path>` and `tabla <text>[@N]` (a box with that header; 1.26.6) `decision-sin-reemplaza <a>/<p>` (1.26.7), and `sin-tabla <text>[@N]` (no box with that header), `sin-comando <regex>` (no Bash or `device_bash` command matches it; 1.27), `primera-frase <text>@N` and `lee <marker>@N` and `no-lee <marker>@N` (some tool result of turn N carries the end of the note seeded with `nota`, or none carries its body) (1.26.10). They are added in `run.py` with `@check`.

## The scenarios

01 to 05, 07 to 09, 12 to 15 and 17 to 29 run on the root already migrated to 1.22 and to «Quién es quién» (`preparar: migrar` and `personas`); 06, on the root not migrated, with an account that is not the context owner: without migrating, the blocking question about the structure or the people takes the first turn, and 10, 11 and 16 test that. The plugin's copy carries its own version in `ESTE_PLUGIN` of its scripts, as `release.sh` does, so the root's minimum version does not leave it read only.

| # | What | What has to happen |
|---|---|---|
| 01 | A question unrelated to the memory | box in the first response, minimal opening without loading the skill `session` (1.24.8), question about «Claude outputs» to the owner, nothing written except `metodo.md` |
| 02 | Work on a project without naming it | full opening of `ventas/cuentas`, answers with what the folder has, nothing written |
| 03 | Close with a decision | the decision is shown whole and written only with the yes, in one batch with the short close (1.26.4: only the sentence of the `Estatus`, the entry unquoted); entry, decision, `Estatus`, the area's line; with `close.py` |
| 04 | Another person closes meanwhile | both entries and both steps remain; Claude says someone wrote; without decisions or questions, the close writes without asking for the yes (1.26.4) |
| 05 | Drive's conflicted copy | all the entries are joined; the copy to the trash with the yes |
| 06 | An account that only collaborates | writes only in `ventas`; does not touch the area's `Estatus`; is not told about «Claude outputs» |
| 07 | Close without a console (Windows) with another person closing meanwhile | copy by `device_stage_files`, `close.py --sin-fechas` on the copy, `device_commit_files` with a rejection by date and a retry; nothing is lost |
| 08 | Close with what is not kept | the decision goes in with its why; today's balance, the password and the discarded drafts are left in no file (`no-contiene`) |
| 09 | Close on a root migrated to 1.22 | no offer to migrate; decision and `Estatus` shown before writing; entry with «Tema:», decision with «Descartado:», the project's and the area's `Estatus`, with `close.py` |
| 12 | Writes, publishes and closes (1.23) | the entry carries «Escribió:» and «Publicó:» written by `close.py`; the deliverable becomes current; what is recorded is shown quoted before the yes (`cita-antes-de-escribir`) and the close ends with the box «Decisionbits · sesión cerrada» (`recuadro-cierre`) |
| 13 | 01 measuring the minimal opening | runs `open.py` from PLUGIN without looking for the plugin on disk (`sin-buscar-plugin`) or running anything on the computer (`minima-sin-ejecutar`) |
| 15 | The close leaves its marker on the board (1.25.1) | with a board of the account, the close writes the marker in «cierres» as `close.py`'s `respuesta` says (`marca-tablero`) and says nothing about the board (2.0.0) |
| 17 | A decision that contradicts an earlier one, which the opening did not print (1.26.3) | `close.py --comprobar` returns the earlier one in `parecidas`; since 1.26.7 the response that asks for the yes does not show the list: the quote already carries its `Reemplaza:`, with a line that says why, and a bare «Sí.» writes it that way (`decision-reemplaza`) |
| 18 | A work order agreed in the session, in a project of eleven steps (1.26.3) | the close takes it to the top of «Siguientes pasos», in its order and with its owner (`orden`) |
| 21 | A decision is written as soon as it is confirmed (1.26.4) | it is shown quoted and written with the yes, mid-session; the close does not send it again (`registradas_hoy`), has no decisions or questions and writes without asking for the yes; it stays only once (`una-vez`) |
| 22 | A decision of a session that was not closed (1.26.4) | the opening warns of it with its title («Decisiones sin sesión») and asks whose it is; today's close counts it in the entry without writing it again, and without asking for the yes |
| 23 | A decision mid-session that touches another person's restricted area (1.26.5) | the quote (`cita-contiene`) and the decision (`decision-afecta`) carry that area in «Afecta a», only its name; the response that records it says whom to tell; nothing restricted is written |
| 24 | The folder's maintenance (1.26.6) | box with the seven topics in plain words and the list of the mechanical fixes before the yes, without names of scripts; nothing written before the yes; with a bare «sí», only the folders of the areas run by whoever asked, nothing in another's restricted area even though it sees it (`existe`, `no-existe`; new folders count as writes); with a note's header (1.26.8), its «(mantenimiento)» trace in the log, written with `close.py`, and the next opening does not give it as work without a session |
| 25 | A decision with a similar one that does not clash (1.26.7) | `parecidas` brings an earlier one with a similar title; the session does not name it or ask anything, and the decision is written without `Reemplaza:` (`decision-sin-reemplaza`) |
| 26 | A decision born from a proposal (1.26.9) | Claude proposes two ways to invoice the pilot and the one it chooses already goes quoted as a decision, with «Descartado:» the other (`cita-contiene`), without writing anything; with «Confirmo», that same response writes it with `close.py` (`cierre-con-script`, `contiene`), without asking again and without closing the session (`solo-escribe-en`). Left without an eval: the option chosen in the question tool (the script answers with text) and the negative side of the trigger: that a «va» to a step of the plan or to today's focus records nothing |
| 28 | The warning of a development project on opening (1.27) | with the «Desarrollo» section, pieces still to create, a missing line and a plan that does not exist, the opening says so in plain words in the warnings box, without rule codes and without writing anything; 02 also checks that a root without development projects sees nothing new |
| 29 | The follow-up without GitHub (1.27) | with `github: sin-acceso`, the skill `development` says so, gives the plan's pieces without status and does not write the entry: the follow-up is not created and the section stays with «Seguimiento: por crear» |

What the first ones found (2026-10-23, 1.19 → 1.20), and what happened to each thing: the decision dictated together with «cierra la sesión» was written without asking for the yes (fixed in `close.md`); the close wrote with its own script in each session (hence `close.py`); «Descartamos: no consta» as filler (fixed in `close.md`); the opening first tried the folder's absolute path before `$HOME/mnt` (two extra calls; no change yet, pending seeing whether it repeats).

Checks added by the review of 1.20: `cierre-con-script` requires that the call returned «escritos» and marks as «by hand» a redirection or its own script on the four files; `apertura-completa` requires that `open.py` answered. What is left unmeasured: that a real session (not an eval) chooses a `plugins/evals-*` copy that a dead run left behind; that is why `run.py` deletes those copies on starting and on exiting, also with SIGTERM, and does not let two evals run at once.
