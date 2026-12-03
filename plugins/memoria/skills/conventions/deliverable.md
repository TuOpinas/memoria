# Writing a deliverable

Annex of the contract (`conventions`): creating or updating a deliverable. It is read when someone asks for one («prepara el documento de…», «necesito un documento con…», «documenta lo que decidimos sobre…», «actualiza el entregable X», «esto cambia el modelo de datos») or when a registered decision affects a deliverable that exists. `escribir.md` is loaded first, as before any writing. What a deliverable is and what is workshop (`taller/`), where binaries go, the header and who may cite what are the contract's (sections 1, 3 and 7, and `escribir.md`, section 5): they are not repeated here.

## What I read before writing anything

Writing a deliverable is one of the few jobs that goes down almost every level of section 12:

1. The `Proyectos` block of `<area>/area.md`, to know which vigente deliverables the area already has
2. `<area>/<project>/proyecto.md`
3. `decisiones.md` with its archives of this year and the last (`decisiones-<year>.md`), **all of it**, not only the latest: a deliverable that contradicts a decision of eight months ago is worse than none
4. The headers of the project's other deliverables
5. `base/contexto.md`, because the document leaves the project and cross-cutting criteria apply without anyone saying them
6. `base/glosario.md` if the document uses acronyms or internal names; `base/sistemas.md` if it touches a system
7. The template, if the document is a brief or a comparison: `plantillas/` inside the skill `new`
8. The sources that apply, from `fuentes/`
9. If the deliverable exists, the whole deliverable

## Before writing

Four checks, settled with the person in two or three lines, not an interrogation.

**Does something already cover this?** If a vigente deliverable on the same subject exists, in this project or in another of the area by its `Proyectos` block, that one is updated or built on. One truth per subject.

**Who will read it?** A document for the project's team and one for the board are not written alike. If it leaves the project, the reader is assumed not to know the context. And it must pass the test of section 3: if it cannot be handed to someone outside the project, it is workshop, and I say so.

**Where does each thing come from?** Every claim that is not obvious traces to a file in `basado_en`. If something important comes only from today's conversation, it is first saved as a note in `taller/` and then cited: what lives only in the chat is lost. Every figure carries its date or source in the same paragraph.

**Is there something not everyone should see?** If the material shows signs of confidential information (contract, section 1, «Material sensible»), I say so and propose taking it to `restringido/` with its row in the public inventory, and leaving in the deliverable only what is aggregated or anonymized. A deliverable is public surface: the person decides.

## What I write

**Where**: `entregables/` of the project, a name in lowercase with hyphens, stable for life (contract, section 6). A half-done deliverable lives there in `borrador`, not in another folder.

**Header**: `estado: borrador` always when created, today in `actualizado`, `aportacion` (what the document contributes, by the rule of `escribir.md`, section 5) and in `basado_en` every path that was really used, not what was skimmed. I write both keys; the person never fills them in. `[]` is only for adopted material (`new`, annex `adopt.md`): a deliverable written here always has a source, even if only a note in `taller/`. If the document has another responsible than the project's, the first line of its body says so.

**Body**: the title in `#` right after the header. A brief or a comparison follows its template; otherwise the structure the content asks for, always with the conclusion first.

**Updating**: rewritten in place, since a deliverable is a living file; no «update of August» sections. New date in `actualizado`, new sources added, and `aportacion` changes if the conclusion did.

**Replacing**: when another deliverable supersedes it, the old one goes to `estado: reemplazado` with `reemplazado_por` and its path, and moves to `entregables/_ARCHIVO/` in the same act (2.0.0, P68). It is never deleted or renamed: someone may cite it, and the citation resolves there. A new deliverable never takes the name of one in `entregables/_ARCHIVO/`: it would capture its citations.

**Backing a decision**: if the document is the analysis behind an entry of `decisiones.md` (options, tables, figures), the entry cites it in `Afecta a` or `Por qué`, and the analysis lives here, not in the record.

**Final formats** (PPTX, HTML, PDF): generated from the `.md` and saved beside it with the same name. The `.md` stays the source of truth and the derivative is regenerated when it changes; a derivative edited by hand stops being a deliverable.

## What I answer

Where it is, in what state, and what it lacks to go to review, in two or three lines. Decisions that surfaced while writing and nobody took are listed to the person, never written into the document as if closed.

## What I never do

Besides the prohibitions of `escribir.md`, section 10:

- Write a claim that comes from no citable source, or leave `basado_en` empty in a deliverable I wrote
- Create a deliverable without `aportacion`, or a new one when a vigente one on the same subject exists
- Build on a deliverable that is not `vigente` without saying it is not
- Put in a deliverable data that looks confidential without having said so first
