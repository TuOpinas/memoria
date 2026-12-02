---
name: development
description: The development kit of a project that builds software (with the «Desarrollo» section in its proyecto.md) - the follow-up from GitHub, each piece's acceptance scenarios, the briefs to build a phase in separate sessions, the verification on another model before merging, and the audit of the configuration. Use it when they say 'seguimiento', 'haz el seguimiento de...', '¿cómo va el desarrollo?', '¿en qué estado está la pieza...?', 'escenarios de...', 'verifica la pieza...', 'audita la configuración', 'este proyecto construye software', or before merging what publishes.
---

# Development

The kit makes sure that what reaches Prod passed the scenarios whoever accepts approved, and that each change can be traced to a piece of the plan (tecnologia/metodologia-desarrollo#2026-11-19-3), with as little ceremony as that needs: one pull request per version, one reviewer, one verification, and merging is the yes (the light path, tecnologia/metodologia-desarrollo#2026-12-01). Whoever accepts need not be technical: what they are asked (approve, decide at a checkpoint, merge) is said briefly and in plain words.

A development project is one with the `## Desarrollo` section in its `proyecto.md`: five keys, «Repositorios», «Diseño», «Prototipos», «Acepta» and «Construye», and the optional «Audita» and «Recibe» (`plantillas/seccion-desarrollo.md`). Without it, this skill only offers it: shown in a quote, filled with what is known (`por crear` in what is missing), and written with the yes by `cerrar.py` with one replacement of `proyecto` after «Quién participa». The project's session is opened first (skill `session`), and `escribir.md` is loaded before writing in the folder. The templates are in `plantillas/`, next to this file.

## The documents

The **design** (`diseno.md`: objective, scope, how it works, rules, what is open, prototypes) and its **prototypes** are the base, and whoever accepts approves them: the team discusses real buttons, not abstract paragraphs. From them Claude generates the **architecture** (`entregables/arquitectura.md`, never edited by hand: when the design changes, it is generated again) and the **plan** (`entregables/plan.md`, phases and pieces only). The follow-up lives in `entregables/seguimiento.md`. A section from before 2.0.0 with its own «Plan:» or «Seguimiento:» line keeps that path. The scenarios brief and the verification report are not saved as files: the verification's result goes in the pull request. A build brief, which a new session has to read, is a workshop note of the project.

## Models

The kit pins them by family, always the family's latest version (tecnologia/metodologia-desarrollo#2026-12-01-5), not each project: review the latest Opus; verification a model that did not build (the latest Sonnet if Opus built, the latest Opus otherwise); scenarios the latest Opus; consultation the latest Fable (the latest Opus if Fable built). Whoever builds chooses the building model in the selector; Claude proposes it and does not change it. Each subagent is launched with its model passed to the agents tool, which overrides the one pinned in the agent: `verificador` with Opus when «Built with:» says Sonnet. Before launching a subagent, say in one line its model, and run `printenv CLAUDE_CODE_SUBAGENT_MODEL CLAUDE_CODE_EFFORT_LEVEL`: if either is set it overrides the subagents, and if with it the verification would run on the model that built, it waits. A model that is not available is said and the step waits; never another one in silence.

At the checkpoints of the `CLAUDE.md`: when something is hard to reverse or goes outside the design, consult the consultation model once, with a subagent launched with it, and bring its answer with the question to the pull request; when an approach failed twice, propose moving the piece to that model.

## The follow-up

On request only, never at opening (#2026-11-18-9). `python3 <this skill>/seguimiento.py <root> <area/project> --asked-by "<Name Surname>"` reads each repository of «Repositorios» by GitHub's REST API (`gh api`; GraphQL commands do not work in a cloud session) and prints one entry: each piece's state by the plan's rule (`pendiente`, `en curso`, `unida`, `entregada`, `revertida`), what someone outside «Acepta» published since the previous entry (merges to the default branch, or releases if the repository uses them), and what was merged outside the plan. Repositories this session does not have are connected first, with write, saying in one line that the follow-up only reads: GitHub's API answers a cloud session only with the repository attached with credentials, and the read connection gives anonymous git alone (P69, #2026-12-02-3, which changes P65). A status question or a consultation of the code stays on read. When the API refuses because the repository is on read, the script says so and asks to connect it with write. If connecting is still refused and the person says no, the answer says what it could not read and does not give what the folder says as the pieces' current state. With `--save` it replaces the follow-up file with the new entry, only when everything was read (exit 0); with exit 3, something could not be read, nothing is saved, and the answer says what. With the root on the person's computer it runs on a copy, and the file is written back as `conventions` says; whether a file exists there is answered by the folder's listing, noted with `espejo.py listado` (`session/SKILL.md`, «Open the session», step 1), never by what was copied, and a file the listing has and the copy lacks stops it with a request to stage it. If the account does not write in the project, the entry goes only in the conversation.

Answer with the entry and, if something is outside the plan, one line on whose it is: whoever builds; something published by someone who does not accept, whoever accepts.

**The plan's rule.** A piece's pull requests are those to the default branch whose title starts with its identifier («P01 · …», or «P01 + P02 · …»). `pendiente`: none open or merged. `en curso`: one open. `entregada`: merged, where merging publishes; where the repository publishes releases, `unida` until a release published after the merge. `revertida`: a revert merged after it («Revert "P01 · …"»), back to `en curso` with its next pull request. Pull requests closed without merging, to other branches, «Escenarios · » and «Kit · » do not count; a bot's is left out, and any other without a piece shows as outside the plan.

## The audit

On request, when the platform changes or whoever accepts wants to check it; it has no schedule. Like the follow-up, it reads GitHub's API, so a repository this session does not have is connected with write, saying in one line that the audit only reads (P69); if the API refuses because the repository is on read, `recoger_github.py` says so in its «motivo» and asks to connect it with write. `python3 <this skill>/recoger_github.py <owner/repo> --desde <date of the last audit> --auditoria` per repository, and `python3 <this skill>/auditoria.py <root> <area/project> --datos …` proposes, with its evidence, the state of R1, R2, R3, R6, PL1 and PL2 of `entregables/configuracion.md`, and lists what the API does not see. What it cannot read is «sin comprobar», with the reason. It is shown as it is to whoever accepts, and only with their yes it runs again with `--escribir`, which changes those rows with today's date in one write.

## A piece's scenarios

Before building it, Claude proposes the piece's Given/When/Then scenarios, with their error cases, and whoever accepts approves them; what cannot break ends its title in «(esencial)», and keeps that mark in the tests' `RESUMEN.md`, where the verification of later phases finds it. The `escenarios` subagent turns them into tests that fail, from a brief made from `plantillas/encargo-escenarios.md` with its eight fields filled and checked against the repository, reading of the code only what the brief names. Its commit is the piece's first on its branch; the commit with the piece's code adds it to the list of active pieces, after which its tests must pass (the `CLAUDE.md`, rule 1). A purely technical piece has no scenarios, and whoever accepts approves that too. A project whose code is already built adopts the kit the same way: its pieces describe what exists, and their tests enter passing.

## Building in separate sessions

With a phase planned, the session that planned it offers to build it in separate sessions, one per group of pieces, at the same time when they touch different files. If the person accepts, it writes one brief per session from `plantillas/encargo-construccion.md` (`taller/encargo-construccion-<phase>-<part>.md`), shows it, and with the yes gives the sentence that starts each session. The main session keeps the plan, the decisions and the merge.

## The verification

Before merging a piece with scenarios, the `verificador` subagent, with a clean context and on a model that did not build it (the pull request says which built: «Built with:»), walks the candidate: Release; without it, the application started from the pull request's commit with test data; where merging publishes, the candidate installed on a test root. Its brief carries the piece, its scenarios, apart the essential scenarios of earlier phases (`seguimiento.py <root> <area/project> --essentials <phase>` gives them from a plan that still has «Hecha cuando»; otherwise from the tests' `RESUMEN.md`), the pull request and where the candidate runs. Its report, criterion by criterion with evidence, goes in the pull request; **a criterion without evidence counts as failed**, and with a failed essential the piece is not merged. After two or three rounds without passing, stop and ask whoever accepts.

## What I never do

- Read GitHub without anyone asking, or write in GitHub beyond the pull requests of the work: no comments on others', releases or configuration changes.
- Give a piece's state without having read its pull requests.
- Change an approved scenario without a new approval.
- Change the model of the session that builds: it is proposed, and the person changes it.
- Copy the pieces to «Siguientes pasos»: in a development project, the code's tasks are the plan's pieces.
