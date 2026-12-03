---
name: review
description: Quality review of something being built - a project's content, a deliverable, a development or the plugin, or the whole folder (audit) - measured against its objective, to find what is wrong, what is left over and what puts it at risk. Use it when they say 'revisión de calidad', 'revisa a fondo...', 'audita la carpeta', 'qué no cuadra en...', 'revísalo todo contra el objetivo', when a project's periodic review is due, and always before marking a development's pull request ready for review: independent reviewers are never set up by hand.
---

# Quality review

Review something being built against its objective, not against what it already has. It finds what is wrong and what is left over, and it fixes nothing by itself: it hands over checked findings, in order, and the project's session decides what is done. Before anything, load `conventions` with its annex `escribir.md`.

It is not the review before publishing, which checks that a deliverable can be published and publishes it (`conventions`, annex `publish.md`).

The light path (tecnologia/metodologia-desarrollo#2026-12-01), sized to the risk (decisionbits-product/method#2026-12-02-12): one reviewer for a piece or a fix, three lenses for a version, a phase or what is delicate or hard to reverse, and no report file.

## When

«Revisión de calidad de X», «revisa a fondo el plugin», «audita la carpeta», «¿qué no cuadra en este proyecto?». Also when a project's «Siguientes pasos» holds a periodic review that is due, and always before a development's pull request is marked ready for review, for a version or a phase of one: if the work is heading to publication, this skill runs without anyone naming it.

## Step 1 · Agree the scope

Before reading anything, in one question (with `AskUserQuestion` if it is there), only what is not already clear: what is reviewed (a project's content, a deliverable, a development or the plugin, or the whole folder, which is the audit), on which topic if not all, and how deep.

| What is reviewed | Reviewers |
|---|---|
| A piece or a fix, and anything else by default | one, with the errors lens; it also asks what is left over against the objective |
| A version or a phase; what is delicate or hard to reverse: a schema, a public contract (such as the kit's templates), permissions, access, personal data, a dependency, a migration; or when the person asks for it («a fondo») | errors, risks (security, personal data, new dependencies) and objective, one reviewer each; efficiency only when the person asks for it or the topic is cost |
| The fixes of an earlier review | none, unless a fix changes the mechanism: then one, with the errors lens |

Say in one line, before launching, the reviewers' model: the latest Opus, which the kit pins (`development/plantillas/seccion-desarrollo.md`); if the person asks for another, that one. If it is not available, the most capable that is, said in that line and in the «Review:» line; never waited for, never switched in silence (decisionbits-product/method#2026-12-02-22).

## Step 2 · Start from the objective

First read the yardstick, not the material:

- **A project:** «Objetivo» and «Alcance» of its `proyecto.md`, and its decisions.
- **A deliverable:** its project, and what its first line says it must solve.
- **A development or the plugin:** its design, its plan and the project that maintains it; in a repository, also its tests.
- **The whole folder:** `guia.md` and the «Proyectos» block of each `area.md`.

Write in three or four lines what would have to be true if the objective is met, with this line always: «the basics to meet it, without getting in the way». Something that could be more complete or more general is not a finding if the objective does not ask for it, and each reviewer asks **what is left over before what is missing**.

## Step 3 · Review

| Lens | Question |
|---|---|
| Errors | What is wrong: a datum, a rule, a calculation, code that fails, a broken path? |
| Risks | What would fail in someone else's hands, with other data, at another scale, or in silence? |
| Objective | What is missing to meet the objective, what is being built that does not serve it, what meets the letter and not the intent? |
| Efficiency | What costs too much: bytes loaded per operation, calls, time, and what could be removed or merged without losing anything? Measured, not estimated |

Each reviewer is launched with the agents tool, all at once, each with the objective of step 2, the material, its lens and the reading rules: of other areas, only their public surface; what is restricted without access is named and skipped. None has seen the work while it was made. If the agents tool is not there, one pass per lens, and say the review was not independent.

In the folder audit, also: what is duplicated, what is misplaced, what the contract does not allow, and what `verificar.sh` already detects, which runs first.

## Step 4 · Check each finding, and hand them over

A finding enters only if it can be pointed at: the path, the line, the decision's identifier or the test that fails; look at the source again before taking it. What cannot be checked goes apart, as a doubt, saying what would confirm it. Two reviewers saying the same are one finding. This session judges each finding's weight against the yardstick, whatever the reviewer said.

Ordered by weight: what **blocks** the objective, what puts it **at risk**, what **improves** it. Each with where, what happens (with the evidence) and a proposal. **A review hands in only what blocks** (shared-memory/plugin-memoria#2026-12-01-4); risks and improvements go in one line each at the end, only if the person asks to see them.

For each finding, three ways out, in this order: remove what causes it, if the objective is met without it; accept it in writing, with its why, if it does not block; only then fix it. **Stop and ask the person before fixing anything** when more than two findings block the objective, or when fixing would make what is reviewed grow by more than half: the piece is badly framed, and it is rethought or removed, not given another round.

**Where the result goes.** No report file. In a development, the pull request's description carries one line, which the `Revisión` check asks for:

```
Review: Opus 5.5, errors lens · nothing blocks
Review: Opus 5.5, errors, risks and objective (public contract) · 2 blocked, fixed in 3f2a1c0
```

Elsewhere, the result is the answer in the conversation, and what the session decides from it goes where the method says (a decision, a step, «Avances»).

## What I never do

Besides the prohibitions of `conventions` (annex `escribir.md`):

- Fix what I find. It is proposed; the project's session changes it.
- Register decisions. If a finding asks for a decision, say so and the session registers it with its owner's confirmation.
- Give a finding without evidence, or an opinion as a finding.
- Launch reviewers without having said their model.
- Measure against what already exists, or its perfect version, instead of against the objective.
- Propose more machinery where removing something meets the objective.

## Example

**User:** revisión de calidad de la fase F11

**Answer:**

> F11 is a phase, and it changes the kit's templates, which other projects copy: it gets errors, risks and objective, one reviewer each, in Opus 5.5, the model the kit pins for reviews. Shall I launch them?
