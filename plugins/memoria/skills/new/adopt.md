# Adopting a folder that already exists

Annex of `new`: bringing into the method a folder organized another way (another documentation system, an inherited project folder, a repository with ADRs and logs). Read only when someone asks to bring a folder in: «migra esta carpeta», «trae esto al método», «adopta lo que hay en la carpeta del cliente X», «convierte estos documentos a la estructura», or when a folder with files like `ADR-004.md`, `00-contexto.md`, `AGENTS.md`, `sesion-2026-03-12.md` or numbered folders appears. The new structure is built beside the origin, the originals stay untouched, and it ends with a manifest. The contract is loaded whole, with `escribir.md` and `raices.md` (where the manifest lives, and how to work with two roots connected).

It is long work: done project by project, each closed before the next.

## What I read first

1. `guia.md` and the destination's `area.md`: which projects exist, so as not to duplicate.
2. `base/glosario.md` and the house rules, to name things as the house does.
3. The origin, in layers: the list of files with size and date, then its indexes or context files (`README`, `00-contexto`, `AGENTS.md`), and only last each document's body.

## The steps

Each document is placed by the contract's questions (annex `placing.md`), with the exceptions below: adoption is the declared exception to the one door of `fuentes/` (contract, section 1), because what is adopted is the organization's own earlier work.

1. **Inventory.** A table of everything in the origin: path, what it is in one line, last change, and what it becomes (record, deliverable, workshop, source, organization context, not brought). Shown and corrected with the person before anything moves; a file nobody recognizes is asked, not guessed. Files with signs of confidential information go in a block apart, each proposed for its project's `restringido/` with its row in the public inventory, and the person decides file by file; until then they stay in the origin and appear as pending in the manifest.
2. **Mapping to projects.** Each group of files goes to a project, existing or new. First, whether the destination is restricted: then the whole destination is that folder, and writing needs access to it; an origin that mixes restricted and open material is two migrations. A new project is created with this skill, with its responsible by name and surname. Two pieces of work in one folder are two projects, and so is a fourth level of folders. Reserved names do not survive (contract, section 3), and a project of the method folded into another merges its records with the receiver's, editing no entry.
3. **Decisions.** Each ADR or decision file becomes an entry of `decisiones.md` in the method's format (`escribir.md`, section 4), marked `Decidió: Nombre Apellido (pendiente de confirmar)`; its responsible confirms it later with a new entry. If nobody knows who decided, «no consta», and it is a gap in the manifest. An ADR's analysis (options, tables, figures) does not fit in the entry: it becomes a deliverable, with the template `comparativo.md` if it compares options, cited in `Afecta a`.
4. **Sessions.** Every session log of the origin is consolidated into the project's one `sesiones.md`: an entry `## AAAA-MM-DD` per log, dated from its name or content, newest first, with the old body kept below as it was and its headings lowered to `###`. The format changes, never what it said. A date that cannot be known is the file's, and the heading says `(fecha aproximada)`.
5. **Deliverables and workshop.** By the test of section 3; almost everything adopted is workshop (inventories, meeting notes, intermediate analyses, project contexts). Both carry `aportacion`, taken from the conclusion, and `basado_en`, `[]` when nothing can be traced (annex `publish.md` asks for it before publishing). They enter in `borrador`, unless whoever migrates was the material's responsible in the origin and asks explicitly, which `sesiones.md` records. A deliverable with `[]` says in one line under its title whose the material was, its date and why there is no traceability, never the origin's paths or folders. A binary of the origin enters `entregables/` without a header, its state noted in `proyecto.md`; if someone outside the organization made it, it goes to `fuentes/`.
6. **Long documents.** A long context file is not brought whole as a deliverable: its dated figures and open items go to the project's `Estatus` and «Siguientes pasos», or the area's «Siguiente» if its responsible approves, and the whole file goes frozen to `taller/`.
7. **Sources.** What was already input in the origin follows the normal rule: exports, PDFs, transcripts, emails, screenshots to `fuentes/` with a lowercase hyphenated name, loose links to `fuentes/inventario.md`, and a source already in another project of the area is cited, not copied.
8. **Names and links.** Everything is renamed by section 6 of the contract (no numeric prefixes, dates, versions or phases). Then each internal link is rewritten to the new path; one pointing to something not brought becomes a sentence saying what it pointed to and that it stayed in the origin. Wiki links `[[así]]` become normal links.
9. **What is not brought**, each with its reason in a line: instruction files for the AI (`AGENTS.md`, the folder's `CLAUDE.md`, prompts), replaced by the skills and `guia.md`; hand-kept indexes, replaced by the `Proyectos` block; `.canvas` files, the old system's templates, empty folders, drafts nobody recognizes, duplicates.
10. **Close.** The project's line and, under it, that of each vigente deliverable (its `aportacion`; with `cerrar.py`, each as `{"archivo": "x.md"}`) in the `Proyectos` block of `area.md`, and an entry in the project's `sesiones.md` saying it was migrated, from where and on what day.

## The manifest

Three blocks and nothing else, per project when it goes project by project: **what was brought** (one line per origin file, with its new path and what it is now), **what was left** (step 9, with each reason), **what stayed a gap** (decisions without who decided, empty `basado_en`, figures without date, links to what does not exist, responsibles to confirm, each with the path where it is marked).

It is saved as a deliverable in the root of whoever migrated, in their project of the relation with that organization; with two roots connected, the change of root is announced before writing it (`raices.md`). It does not enter the migrated root: it tells the provider's work and speaks of the origin system, which its team never used. What does enter there are the recovered decisions pending confirmation and the rows of confidential material left out of reach.

## What I never do

Besides the prohibitions of `escribir.md`, section 10:

- Delete, move or change a file of the origin: it is copied, and stays as it was until the person decides
- Migrate without showing the inventory and the mapping first
- Summarize or rewrite a session log while consolidating it, or invent the date of an entry
- Bring `AGENTS.md`, hand-kept indexes, numeric prefixes or anything else the contract excludes (section 9)
- Take out of a restricted folder a file that belongs inside, write in the manifest what a restricted file said (only how many went and to which folder), or leave in the migrated root any trace of the origin system: its paths, folder names, vocabulary or the manifest
