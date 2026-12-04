---
name: ask
description: Answers questions about what the organization already knows, reading only the root's public surface and writing nothing. Use it when they ask 'que sabemos de X?', 'alguien ya trabajo esto?', 'que se decidio sobre...?', 'hay algo hecho sobre...?' or 'quien lleva...?'.
---

# Ask

Answer a question with what is already written in the root, saying where each thing comes from. It is the skill for someone from another area, a programmer before touching code, or anyone who wants to know whether something already exists before starting it. Before anything, load the `conventions` skill with its annex `writing.md` (formats and prohibitions): its section 12 sets what is read and in what order, its section 7 what is public, and its prohibitions apply to everything that follows.

## When

"¿Qué sabemos de X?", "¿alguien ya trabajó esto?", "¿qué se decidió sobre los topes de aprobación?", "¿hay algo hecho sobre proveedores?", "¿quién lleva el tema de facturación?".

Also when, in the middle of another task, you need to know what another area did before building on top of it.

It is not opening a session. If the question is about the project the user is going to work on today, that is the `session` skill. Nor when a project's responsible asks how their own is going («¿en qué estatus está X?», «¿cómo va X?», «¿qué falta en X?»): that opens a session, because its answer needs what the query does not read, its log and what they marked on the board. Ask is for other people's work, or for whoever is not its responsible.

## What I read before answering

By the levels of section 12 of `conventions`, stopping at the first that answers:

1. `guia.md`: which areas there are, who answers for each, and the house rules
2. The `Proyectos` block of the `area.md` of the relevant areas. Almost always this already says whether something exists and where
3. Only if needed, of the project concerned: `proyecto.md` (its «Estatus» is the answer to «cómo va»), `decisiones.md` with its archives of this year and the previous one (`decisiones-<año>.md`), whole, the headers of `entregables/` and, of `sesiones.md`, only the heading of its entries (date, title and «Tema»): it says what the project is up to. `taller/`, `fuentes/` and the body of `sesiones.md` no: they are a private workshop and are not consulted from outside their area. If the question is about an area («¿qué sabemos de ventas?», «¿cómo va comercial?»), the answer opens with the `Estatus` of its `area.md`, which is what the area left written for whoever asks from outside
4. The body of a `vigente` deliverable, only if the question asks for the content and knowing that it exists is not enough

From `base/` I read nothing by default. `glosario.md` comes in if the question carries an acronym or an internal name I do not understand; `contexto.md`, if the question is about the organization; `sistemas.md`, if it is about a system.

A deliverable in `borrador` is mentioned if it exists, with its state, but its content is not cited as if it were the organization's truth.

**What is closed is in `_ARCHIVO`** (2.0.0, P68). A closed project lives in `<area>/_ARCHIVO/<proyecto>/`, an archived area in `_ARCHIVO/<area>/` and a replaced deliverable in its project's `entregables/_ARCHIVO/`. None changes its name: a path or a citation (`area/proyecto`, `area/proyecto#AAAA-MM-DD`, `entregables/x.md`) is looked for first in its place and, if it is not there, in the `_ARCHIVO` it belongs to, and is read the same. Being in `_ARCHIVO` is not missing: say that it is closed, archived or replaced, and its decisions still hold until another replaces them. What is in `entregables/_ARCHIVO/` is not cited as vigente even if its header says so.

If `guia.md` says an area is restricted, there are two cases. If I have access, it is read like any other: its public surface is its vigente deliverables and its decisions. If I do not, the read fails and it stops there: say that the area exists, that its work is not visible from here and who its responsible is, and answer with what can be read. The same holds for a restricted project inside an area I do read, and for `restringido/` inside a project.

The other way round is never crossed: an answer given to someone who does not have that access carries nothing read in a restricted folder, not even summarized.

## What I answer

A short answer, and the answer first, not the route. Then one line for each thing I say, with the path it came from:

> Sí, Compras decidió el 29 de agosto que las órdenes bajo 5.000 MXN no pasan por aprobación. Lo decidió Ana Pérez.
>
> De dónde sale: `compras/automatizacion-ordenes/decisiones.md`, entrada del 2026-08-29. El flujo completo está en `compras/automatizacion-ordenes/entregables/flujo-aprobacion.md`, vigente desde el 2026-08-30.

If several sources contradict each other, give both with their date and do not pick one.

Each decision is cited with its identifier (`area/proyecto#AAAA-MM-DD`, `writing.md`, section 4).

If nothing is written on the topic, say so in one line and propose where it should live: which area and, if it applies, whether it deserves a new project with the `new` skill or an entry in `base/`. Do not invent an answer with what seems reasonable.

If the question is how a project is going, the answer starts with its `Estatus`, as it is or nearly, and only goes down to its decisions, its deliverables and the heading of its sessions if they ask for more.

If the question is about who handles something, the answer is the person by name and surname that `guia.md`, `area.md` or `proyecto.md` says, never the area's name.

## What I never do

Besides the prohibitions of `conventions` (annex `writing.md`):

- Write or change any file. Ask is read only
- Search with the Google Drive connector while the folder is connected. With no folder connected, the root can be read in Drive through the connector, read only, as the annex `no-folder.md` of the `session` skill says
- Tell someone what I read in a restricted folder that person has no access to, even summarized or in other words
- Deduce what is in a restricted area from its folders' names, or assume there is nothing just because I cannot open it
- Read more than needed. If `guia.md` already answers, I do not open the area; if the `Proyectos` block answers, I do not open the project
- Cite the content of a deliverable that is not `vigente` as if it were
- Answer from the conversation's memory instead of from the files
- Give an answer without the path it came from
- Invent an answer when nothing is written

## Full example

**User:** ¿alguien ya trabajó lo de los topes de aprobación por monto? Lo necesito para el conector del ERP

**Answer:**

> Sí. Compras lo tiene decidido y documentado.
>
> La decisión: las órdenes bajo 5.000 MXN no pasan por aprobación; entre 5.000 y 20.000 MXN aprueba el jefe de área. Decidió Ana Pérez el 29 de agosto de 2026. Sale de `compras/automatizacion-ordenes/decisiones.md`.
>
> El flujo completo, con los estados que espera el ERP, está en `compras/automatizacion-ordenes/entregables/flujo-aprobacion.md`, vigente desde el 30 de agosto. Es lo que tendrías que citar en tu `decisiones.md` cuando ancles la lógica del conector.
>
> Hay además un `mapa-proceso-actual.md` en el mismo proyecto, pero está en borrador: no lo uses como base todavía.

---

**User:** ¿qué sabemos de la evaluación de proveedores de logística?

**Answer:**

> Nada escrito. Ni `operaciones/area.md` ni `compras/area.md` tienen un proyecto sobre proveedores de logística, y en `base/contexto.md` solo aparece el nombre del proveedor actual.
>
> Si se va a trabajar, le corresponde a Operaciones, cuya responsable es Marta Ruiz según `guia.md`. Sería un proyecto nuevo; si quieres lo arrancamos con `new`.
