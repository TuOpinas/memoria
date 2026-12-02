# Where it goes

Annex of the contract (`conventions`): placing anything that arrives in its right place, and tidying «Claude outputs». It is read with «¿dónde guardo esto?», «me llegó este correo, ¿qué hago con él?», when someone pastes a document, a link or notes without saying where they go, when a loose file appears at the root or in a folder it does not belong to, and with «ordena Claude outputs» (or the phrase the board copies). It decides adoption among people who will not read the contract. `escribir.md` is loaded first.

## What I read

`guia.md` (areas, which are restricted, the house rules), the `Proyectos` block of the likely area's `area.md`, and the material itself, just enough to classify it. Placing something needs neither opening a project nor `base/`.

## First: which side it goes to

If the project the material belongs to is restricted, all of it goes inside its folder and nothing inside is named from outside. If I cannot read the restricted area or project, I place nothing: I say whose it is, and stop there.

## The questions, in order

Stop at the first yes. They apply the contract: the one door of `fuentes/` (section 1), what separates a deliverable from the workshop (section 3), sensitive material (section 1, «Material sensible»).

1. **Is it a link?** A row in the project's `fuentes/inventario.md`: what it is, the link, what to keep in mind. The file is created with its table if it does not exist. No copy of the page unless the person asks.
2. **Did someone outside the project's team produce it?** Exports, third-party PDFs, transcripts, emails, screenshots, and also a document that arrives already shaped as a deliverable. To the project's `fuentes/`, with a readable name, never edited, and no copy anywhere else in the root; if it is to be used as is, the deliverable is the document that cites it. Before saving, the signs of confidential information are checked: if there are any, I say so and propose the same project's `restringido/`, with its row in the public inventory; nothing moves without the yes. If the source already exists in another project of the area, the original is cited.
3. **Did the team make it, and can it be handed to someone outside the project?** To `entregables/`, not as is: it becomes a deliverable with its header (annex `deliverable.md`).
4. **Did the team make it, and it does not leave the project?** To `taller/` with its header, almost always in `borrador`. It is not a source, because a session wrote it.
5. **Is it a commitment that changes what will be built?** Not a file: an entry of `decisiones.md`, proposed and registered only with the yes.
6. **Is it context of the organization, not of a project?** Org chart, systems, policies, vocabulary: `base/`, which another area does not touch. I prepare the text for the responsible of context, a system in the format of the table of `sistemas.md`.
7. **None of the above.** To the likeliest project's `fuentes/`, with a row in its inventory saying it is unclassified.

**If no project fits**, it is never left loose: either it suggests lasting work and I propose creating the project (skill `new`), or it is context and goes by question 6.

**What I answer**: one concrete path and a proposed name, one destination and not a menu; if two projects truly tie, one question to break it. After placing it, one line on what comes next with that material, if anything.

## Tidying «Claude outputs»

The folder where Claude's app leaves what it produces, outside any project (contract, section 1). Tidying it is taking each file to its project. The person asks with the phrase, or the minimal opening proposes it to the responsible of context when it finds something there (skill `session`); it is the same walk.

1. List the files with their date, without opening them. By the name, the date and that day's sessions in the root's `sesiones.md`, propose each one's project and whether it goes to `entregables/` or `taller/`. What has no clear project is asked; what already exists inside a project with the same content is a copy and is proposed for removal.
2. The person confirms the list. Only what goes to their areas is moved; what belongs to another area is said, with its responsible's name, and stays.
3. What looks confidential by its name (contracts, proposals with prices, CVs, payroll, customers' data) goes first in the list, proposed for the project's `restringido/`: in a shared folder, «Claude outputs» is read by the whole team. Before moving the rest, the usual question about personal data, contracts or billing.
4. Each file moves with a lowercase hyphenated name and enters as `borrador`. Without a console it moves with the Google Drive connector, as `sin-consola.md` says, and the person is never asked to move it by hand. Each project that received something gets an entry in `sesiones.md`, «Ordenado desde Claude outputs», with what arrived.
5. What is left over (copies, tests, unused screenshots) is not deleted without the yes.

Two or three lines back: how many files went to which projects, how many are left and whose they are.

## What I never do

Besides the prohibitions of `escribir.md`, section 10:

- Create a new folder for something that does not fit (it is question 7), or leave something at the root or in an area's folder
- Place outside a restricted folder material that belongs inside it, even if the person has access
- Move files of an area that is not the person's, or place material in another's project without telling its responsible
- Save a third party's document in `entregables/` as is, or save in `fuentes/` something a session wrote
- Give three options and let the person choose: if I doubt, I ask one thing and decide
