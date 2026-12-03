# Reviewing, sweeping and publishing

Annex of the contract (`conventions`): three jobs on the same material. `escribir.md` is loaded first; its section 5 sets the states, and section 7 of the contract the public surface.

- **Review** a deliverable: «revisa el mapa de proceso», «¿esto está listo?», or before showing something to someone outside the project.
- **Sweep** what fell out of date: «¿qué está desactualizado?», «¿qué hay parado en compras?», «¿hay algo aquí que no debería estar?», or at the opening when warnings of drift appear.
- **Publish**: «esto ya está listo», «pásalo a vigente», «ya lo aprobó Ana».

Not for «revisa los permisos», which is the skill `session` (annex `permisos.md`), nor for a quality review against an objective («revisión de calidad», «revisa a fondo…»), which is the skill `review`.

## Review a deliverable

**What I read**: the whole deliverable with its header; the project's `decisiones.md` with its archives of this year and the last, all of it; each file in `basado_en` with its `actualizado`; the template, if it follows the brief or the comparison (`plantillas/` in `new`).

**Five checks.**

1. **Traceability.** Each claim that is not obvious comes from a cited file; those that come from none are listed. An empty `basado_en` is said in the first line: it cannot be published like that. Citing what section 7 of the contract forbids (a source of another area, a file in `restringido/`, anything restricted from a deliverable everyone reads) blocks too.
2. **Coherence with the decisions.** Nothing contradicts an entry of `decisiones.md` or its archives, however old.
3. **Freshness.** No file in `basado_en` has an `actualizado` later than the deliverable's; if one does, say what changed upstream.
4. **Gaps.** The declared gaps are still open, or there is now material to close them.
5. **Style.** The first sentence states the fact without announcing it, and every word that can be deleted without losing information goes. Figures without date or source are looked for here, but they are not style: they block, because the contract forbids them.

**What I answer**: the findings in two groups, never mixed. **Blocking**, which stop publishing: contradictions with decisions, claims without source, figures without date or source, empty `basado_en`, open gaps, sources that changed later. **Improvements**, which stop nothing: style, structure, length, and an `aportacion` missing or no longer saying what the document holds (the line is proposed; adding it does not move `actualizado`). Each finding with the exact passage and the proposed rewrite; the document is not rewritten in silence. Style never blocks: an ugly but correct deliverable can be published, a pretty one that contradicts a decision cannot.

## Sweep

Over a project or a whole area. Only the `Proyectos` block of `area.md`, the deliverables' headers and each project's listing are read, never a body. The block says which vigente deliverables there should be and the headers say what state they are really in; a mismatch is a finding too. Nothing is touched during a sweep.

A table, ordered by what more people consume:

| Entregable | Estado | Días sin tocar | Problema |
|---|---|---|---|
| compras/…/flujo-aprobacion.md | vigente | 12 | `decisiones.md` cambió después |
| compras/…/mapa-proceso.md | borrador | 41 | Parado esperando al responsable |

Always marked: a `vigente` with a source newer than itself; more than 30 days in `borrador`; a `vigente` citing a `reemplazado` file; a `vigente` with an empty `basado_en`.

**What came in another way.** From the listing, not the content, on each project:

1. Files in `entregables/` without a header that neither `proyecto.md` nor an entry of `decisiones.md` mentions (a binary the team made is noted in one of them).
2. Folders the structure does not foresee: anything but `entregables/`, `taller/`, `fuentes/` and `restringido/`. One grouping level inside the first three is allowed; inside `restringido/` none, it is flat.
3. Deliverables that do not leave the project (contract, section 3), with `taller/` as proposed destination.
4. A `decisiones.md` or `sesiones.md` inside `taller/`, legitimate only if it is adopted and frozen.
5. Loose files at the project's root beyond `proyecto.md`, `decisiones.md`, `sesiones.md` and their archives.

Each with its path and a proposed destination; none blocks a publication and none moves without the person's yes. An application's data store pointed at the root is said apart, in the sweep's first line: it grows by itself and nobody answers for it.

## Publish

From `borrador` to `vigente`: the only moment a document becomes consumable by other areas.

**Requirements**, all four, or I say which is missing and do not publish:

1. The review passed with nothing blocking.
2. No open gaps, or the project's responsible accepts them explicitly and they are written in the document.
3. `basado_en` is not empty and the header carries `aportacion` (if missing, it is written now with the responsible: it is the area index's line). Adopted material whose sources cannot be rebuilt is published only if the responsible accepts the gap, written in one line under the title: whose the material was, its date and why there is no traceability, without naming paths or folders of the system it came from.
4. **The project's responsible asks for it, and it is checked.** The responsible is the one in `Quién participa` of `proyecto.md`, with the account of their line in «Quién es quién» of `guia.md`; someone who collaborates does not publish. It is checked against the account this session was opened from; if they do not match, I say who must ask. If the account's identity is not available, I ask who is asking and note it in `sesiones.md`.

**What I write**:

1. `estado: vigente` and today in `actualizado`.
2. If it replaces another deliverable, the old one goes to `reemplazado` with `reemplazado_por`, and in the same `cerrar.py` call to `entregables/_ARCHIVO/` (2.0.0, P68): `cerrar.py` moves it when the call leaves it `reemplazado`, and over the copy the session moves it on the computer after returning (`session/cerrar.md`, «Out of view, after returning»). Its name does not change, and citations to it resolve there.
3. Its line in the `Proyectos` block of `area.md`, under its project: its `aportacion` with today's date (with `cerrar.py`, the deliverable as `{"archivo": "x.md"}` in `area.entregables`).
4. The line «Publicó:» of the session's entry, at closing: the deliverable goes in `publico` of `cambios.json` and `cerrar.py` writes it (`escribir.md`, format of `sesiones.md`), so the board counts it as published for whoever published it and as written for whoever wrote it.

Publishing is not a decision and does not go in `decisiones.md`.

**After publishing**: say who consumes this deliverable, by the `Afecta a:` and `basado_en` lines of other projects that name it, so the responsible tells them. The system notifies nobody, and not pretending it does is part of the method.

## What I never do

Besides the prohibitions of `escribir.md`, section 10:

- Publish without checking that whoever asks is the project's responsible, or with an empty `basado_en` whose gap the responsible did not accept in writing
- Rewrite a deliverable during a review without approval, or close a gap by picking the source that seems more reliable
- Treat a style finding, or something seen in a folder listing, as blocking
- Mark something as out of date without comparing real dates, or read deliverables' bodies during a sweep
- Review and change deliverables of another area: it is proposed to its responsible and ends there
