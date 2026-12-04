# The «Desarrollo» section

It goes at the end of `proyecto.md`, after «Quién participa». The keys are written as they are, in Spanish, whatever the project's language. Paths are from the root; what does not exist yet says `por crear`. Several values are separated by ` · `.

```markdown
## Desarrollo
Repositorios: organización/repositorio · organización/otro

Diseño: area/proyecto/entregables/diseno.md

Prototipos: area/proyecto/entregables/prototipo.html · https://enlace-al-prototipo

Acepta: Nombre Apellido (correo, @usuario)

Construye: Nombre Apellido (correo, @usuario) · Otra Persona (correo, @usuario)

Audita: Nombre Apellido (correo, @usuario)

Recibe: Nombre Apellido (correo)

Administra: Nombre Apellido (correo, @usuario)
```

Each line is separated from the next by a blank line, so each one reads apart in `proyecto.md`. Each person is `Nombre Apellido (correo, @usuario)`; the GitHub user is left out if they have no account. Five keys are required: «Repositorios», «Diseño», «Prototipos», «Acepta» and «Construye». «Audita», «Recibe» and «Administra» are optional: without their line nothing is missing, and «Audita» may say `nadie`. «Prototipos» may say `no aplica` in a project with no screens (an API, a command-line tool).

**What lives at a fixed path.** The plan, the architecture and the follow-up have no line: they are `entregables/plan.md`, `entregables/arquitectura.md` and `entregables/seguimiento.md` of the project, and the configuration the audit reads, `entregables/configuracion.md`. A section from before 2.0.0 that still says «Plan:» or «Seguimiento:» keeps that path. Other lines of those sections («Paso a Prod», «Modelos», «Configuración de …» without a file) are ignored without error: whoever accepts merges, and the kit pins the models.

**The documents.** The **design** (`diseno.md`) and its **prototypes** are the base: the design says the objective, the scope, how it works, the rules and what is open, and the prototypes show it with real buttons, so the team discusses screens and not paragraphs. The **architecture** is generated from them and never edited by hand: when the design changes, it is generated again. The **plan** has the phases and the pieces only. The scenarios brief and the verification report are not saved as files: the verification's result goes in the pull request. A build brief, which a new session has to read, is a workshop note of the project.

**Models.** The kit pins them by family, always in the family's latest version, so a new version changes nothing here and a project does not choose them (tecnologia/metodologia-desarrollo#2026-12-01-5): the review in the latest Opus; the verification in a model that did not build (the latest Sonnet if Opus built, the latest Opus otherwise); the scenarios in the latest Opus; the consultation at the checkpoints in the latest Fable (the latest Opus if Fable built). Whoever builds chooses the building model in the selector. A model that is not available is said in the pull request and replaced, never waited for and never in silence (decisionbits-product/method#2026-12-02-22): the verification runs on another model that did not build, or on the same one in a clean context, and its report says which; the review and the scenarios, on the most capable available; only the consultation can be skipped, with its note.

**The follow-up** is computed on request, never at opening (`development` skill, `seguimiento.py`): each piece's state, what someone outside «Acepta» published, and the work merged outside the plan. Only the newest entry is kept, in `entregables/seguimiento.md`, which is created at the first follow-up. The audit of the configuration, also on request, is `auditoria.py`.

**What each role does**
- **Acepta:** approves the design, the prototypes, the plan and each piece's scenarios (or that a technical piece has none), decides at the checkpoints of the `CLAUDE.md`, reviews what is delicate (new dependencies, permissions, access, payments, personal data, database changes), uses what each phase delivered for real tasks and notes in the pull request what the scenarios missed, and merges: merging is the yes, also the step to Prod.
- **Construye:** builds with Claude, one piece after another by default, in the version's pull request, with the tests green and the review done.
- **Audita:** looks afterwards, whenever they want, at what was done: the design, the plan and the configuration. What they find goes to whoever accepts; it stops nothing. If the project has no audit, the line says `nadie` or is left out.
- **Recibe:** the person each phase is delivered to, for example the client. Optional: without it, nobody receives in writing.
- **Administra:** keeps the configuration (branch rules, secrets, environments) and the access to Prod, and deploys where deploying is a step apart from merging. The yes, merging or publishing, stays with whoever accepts. Optional: without the line, whoever accepts holds it; it covers whoever accepts without technical access (tecnologia/metodologia-desarrollo#2026-12-01-6).

One or two people may hold every role. The second pair of eyes comes from the process: the acceptance tests are written apart by a subagent before the piece's code exists, the verification is done by another session in another model, and the follow-up says what someone outside «Acepta» published.
