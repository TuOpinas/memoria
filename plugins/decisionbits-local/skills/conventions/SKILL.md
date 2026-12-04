---
name: conventions
description: The method's contract - folder structure, file headers, states, how the root is read, what is public and what is restricted - with its annexes for writing a deliverable, reviewing and publishing it, and placing what arrives. Read it before creating or changing any file in an organization's memory, and when they ask how something is organized, where it goes, what a state means or who writes where. Also when they say 'prepara el documento de...', 'necesito un documento con...', 'documenta lo que decidimos sobre...', 'actualiza el entregable X' (deliverable.md); 'revisa X', '¿esto está listo?', '¿qué está desactualizado?', 'pásalo a vigente', 'ya lo aprobó...' (publish.md; not 'revisa los permisos', which is session); '¿dónde guardo esto?', 'ordena Claude outputs', a document or link pasted without saying where, or a loose file at the root (placing.md).
---

# Conventions

The method's base contract. If a skill contradicts something here or in its annexes, the contract wins. Seven annexes live beside this file. `writing.md` gathers what is needed to write (the structure of `area.md` and `proyecto.md`, the formats of the records, the header, rotation and prohibitions) and is loaded before any writing in the folder; to close a session or write an area's `Estatus` it is enough, and to create, save or publish a document, move, migrate or set up, this file is loaded too. The next three are read only when needed: `roots.md` (several roots, handovers, the record of a migration), `setup.md` (setup, publishing, the instructions block, programmers) and `no-console.md` (how to read and write when the root is connected but the computer's shell does not see it). Three hold work that people ask for by name, and each is read when its phrase comes (2.0.0, P64): `deliverable.md` (creating or updating a deliverable), `publish.md` (reviewing a deliverable, sweeping what fell out of date, publishing from `borrador` to `vigente`) and `placing.md` (where what arrives goes, and tidying «Claude outputs»).

Versión del método: **1.32**

## 1. The three layers of ownership

| Layer | Who answers for it | What it holds |
|---|---|---|
| The plugin and `metodo.md` | Only the method's owner | How the work is done. The same in every organization |
| `guia.md` and `base/` | A single context owner | Who the organization is, how it is organized, what systems it uses, what rules of its own it has |
| Each area | The area's owner | The real work |

Nobody answers for anything outside their layer, and nobody asks for writing in someone else's layer. An area reads `base/` and `metodo.md` and never changes them. The skills write on behalf of whoever uses them and respect the same layers. A layer does not change because something is restricted: an area's owner also owns what is restricted inside it.

### Who types, and where outside material comes in

Answering for a file and writing it are two different things. **What is in a working folder is written by the AI in session**: `guia.md`, `base/`, the `area.md` and `proyecto.md` files, the records and the deliverables. People decide what each file says and ask for it; the AI is the one that types. `metodo.md` is no exception: a script triggered from a session generates it.

That is where the folder's value comes from: everything inside came in through the method and someone answered for it. As soon as material comes in that nobody put there on purpose (a store an application writes on its own, a file copied by hand, an index kept apart), the folder stops being reliable and the AI reads noise as if it were context.

**The one door for material that comes from outside is `fuentes/`**, that of the project it belongs to. Outside means what the project's team did not produce: an export, a third party's PDF, a transcript, a document a client sent. It goes into `fuentes/`, it is not edited, and whatever is built with it is written apart and cites it.

Formats the AI cannot type, a presentation or a spreadsheet, are the exception to who writes, not to where things come in: the project's team builds them with its tool and they are its product; if they came from outside they come in through `fuentes/` like any other material. Section 3 gives the details.

**What is produced for a project is saved in its folder as soon as it exists**, not when the session closes: a document, a PDF, a proposal or an analysis goes to `entregables/`, or to `taller/` if it does not leave the project, with `estado: borrador`, even if it still needs polishing, and even if another tool made it and not the annex `deliverable.md`. What lives only in the conversation is lost with it and nobody else sees it. Closing the session is recording what happened, not saving what was done. For the same reason, a scheduled task that writes in the folder anything more than the dates of steps leaves its line in the project's `sesiones.md`, with «(tarea)» in the title: otherwise its work looks like a session nobody closed. The same for the folder's maintenance when it moves, renames or puts a header on something inside a project, with «(mantenimiento)» (1.26.8, `writing.md`, section 8).

**«Claude outputs» is not part of the memory.** It is the folder where the Claude app saves on its own what it produces when it works on a connected folder. What is there has no project, nobody finds it and the board does not see it as anyone's work. What is made for a project is saved directly in that project; if the app left it in «Claude outputs», it is moved to its project as soon as it exists. The session that produced it collects it when closing; the opening of each conversation of the context owner lists what is left and proposes placing it (the others are not told at the opening), and it is also tidied with the phrase «ordena Claude outputs» (annex `placing.md`). With the plugin, a hook does not let Claude write there and says where it goes, and if something shows up anyway (a command, the app itself) it asks to move it at that moment; without a console, when the folder is not mounted on the computer, what is left is the close of the session that produced it and the opening of the context owner. `verify.sh` and the board count the files still there.

No working folder hosts an application's data store. The application writes it on its own, it grows by itself and nobody answers for what is inside.

Migration is the declared exception. The material adopted when migrating does not come from outside: it is the organization's own earlier work, and it goes where it belongs with `estado: borrador` and with whatever traceability can be rebuilt, except what its owner at the origin asks to publish when migrating. What at the origin was already input material comes in through `fuentes/` as in any project. The annex `adopt.md` of the skill `new` gives the details.

It is a rule, not a lock. Nothing stops anyone from opening a file and editing it by hand, and sometimes that has to be done; detecting what came in by another path is the sweep's job (annex `publish.md`). Ownership does not change: whoever answers for a file is still its owner; what changes is the hand that writes.

The root is the folder that holds `guia.md`, `metodo.md` and `base/`. No instruction of the method uses absolute paths, because each user has the folder synced in a different place.

**The folder is read and written through its copy on the computer**, with the connected folder's tools, and never through a Google Drive connector or another cloud service, neither to search nor to write, even if it is connected. Through the connector the structure, the headers and the files' dates cannot be seen, and what is written that way can end up in another format or out of place. If the folder is not among the connected ones, ask to add it. **The one exception is reading without a folder:** a session with no folder connected, such as one from the phone or the web, may read a root that lives in Google Drive through the Drive connector, by levels as always, and writes nothing in it; what comes out of that session is given to the person as text to paste in the next session with the folder connected, which is the one that records it (skill `session`, annex `no-folder.md`). With the folder connected, the connector is not used for the memory, with one exception: **without a console** (the folder is connected but the computer's shell does not mount it, as happens with Google Drive on Windows), reading and writing are done with the tools that fetch and write files, and the only things that go through the connector are creating folders, moving, renaming and sending to the trash (and locating what is moved), which those tools do not do; never reading or writing content. How to tell and how to work that way is in the annex `no-console.md`. The connector also serves to read the folder's permissions and compare them with what the root declares, in the context owner's session, and to apply what that leaves (sharing as «Lector» or «Colaborador», marking limited access) in the session of whoever administers and with their yes (skill `session`, annex `permissions.md`), and for what is not the memory, such as a document someone shares; if that enters the memory, it does so through `fuentes/`.

### Who is responsible

**The default owner of a new area or project is the person whose account opens the session.** Their name is proposed when creating, and the only question is whether it is assigned to someone else at that moment. An area or a project without an owner with first and last name is not created.

Each person's account appears only once in `guia.md`, in «Quién es quién» (below), and everything else names them by their name: the areas table, «Contexto común», the projects. That is what makes it possible to check, and not just assume, that whoever asks to publish is the project's owner. If the account's identity is not available, for example with another model reading `metodo.md`, ask for the name and note whom the request comes from.

### Who collaborates

An area has a single owner, but more people can write in it: **those who collaborate**. They are declared by name in the «Colabora» column of the areas table in `guia.md`, separated by commas, and they hold for the whole area, including projects that do not exist yet. Whoever collaborates in a single project, and not in the whole area, is declared in `Quién participa` of that `proyecto.md`, with a line `Colabora: Nombre Apellido, Nombre Apellido`. The context owner writes the table; the session of the area's owner writes the project's line.

If someone who is going to collaborate in a project is not yet in «Quién es quién», the area's owner does not wait: they write `Colabora: Nombre Apellido (correo)`, with the account in parentheses. This is the **provisional registration**: that person writes in the project from now on, and the permissions review, the board and `verificar` tell the context owner, who adds their line to «Quién es quién» and leaves only the name in the project. Outside «Quién es quién», it is the only place in the folder where an account goes, together with the e-mail of an account without a name (below).

| Can | The owner | Whoever collaborates |
|---|---|---|
| Open and close sessions in the projects where they collaborate, and write their log | yes | yes |
| Save drafts in `entregables/`, `taller/` and `fuentes/` | yes | yes |
| Record the decisions of their own work, with their name in `Decidió` | yes | yes |
| Bring the project's `Estatus` and `Siguientes pasos` up to date when closing | yes | yes |
| Publish a deliverable as `vigente` | yes | no |
| Write the area's `Estatus` | yes | no |
| Create or close a project, or declare who collaborates in it | yes | no |

A decision of whoever collaborates counts like any other. If the owner disagrees, they replace it with a decision of their own, never edit it. In Drive, whoever collaborates in the area has write access to the area's folder; whoever collaborates in a project, only to that project's folder.

**Two people in the same project do not close a session at the same time.** The folder does not lock anyone: if two closes write at once, the second can overwrite the first. That is why the close compares, before writing, the time of the last write of `proyecto.md`, `decisiones.md` and `sesiones.md` with the one it saw when opening, and if it changed, it rereads and adds its part to what it found (skill `session`, annex `close.md`). It reduces the risk, it does not remove it: what another person wrote and the shared folder has not yet brought down to this computer is not seen.

Nor does the folder stop whoever collaborates from editing a project's `Colabora:` line, because they write in the same folder. The skills do not touch it from their session; what really decides who writes is the shared folder's permissions.

### Quién es quién

Each person of the root appears **only once** in the «Quién es quién» section of `guia.md`, with a line `- Nombre Apellido · cuenta@`. The account is the Claude one and is the person's identity; the name is how the rest of the folder names them, exactly as written here. Two names are compared ignoring case, with spaces collapsed and with accents made equal on Mac and on Windows; without the accent it is not the same name. The context owner writes the section, and the opening does not print it: the scripts read it, and the session receives its account's name, which is the one in «Sesión de:».

A line may carry, after it, separated by «·»:

| Marker | What it says |
|---|---|
| `cuentas: a@…, b@…` | the same person works with two Claude accounts |
| `en Drive: otra@…` | they enter Drive with another account; it also works for someone who does not use Claude and only reads |
| `sin cuenta` | they belong to the organization and do not use Claude yet: they write nowhere. They cannot own an area, except with `registra: Nombre`, the person who writes for them |
| `sin confirmar` | a new line whose account has not opened a session yet; the context owner removes it when that person opens theirs (their opening reminds them). The permissions review does not share the folder with them without saying so |
| `también: Otra Grafía` | another name of the same person (a nickname, a surname that changed) |
| `de: Organización` | someone from outside who works with Claude in this root (a consultant, a partner) |
| `baja AAAA-MM-DD` | no longer here: does not write. **The line is never deleted**, because the records still name them |
| `compartida con: Nombre` | two people use the same account; the close asks who worked |

`? · cuenta@` is an account whose name is not known: it writes where the table puts its e-mail, in Responsable or in Colabora, and `verificar` flags it until it is completed. Any other loose e-mail in the table gives no write access: only what is in «Quién es quién» counts, and a name or an account written on two lines belongs to nobody until it is fixed. An account goes on a single line. Two people with the same name are told apart by the second surname or an initial, and whoever arrives later carries the mark. People from outside who do not work with Claude in the root do not go here: they are written «Nombre Apellido (Organización)» (`writing.md`, «People from outside»).

In the living files (the areas table, «Contexto común», «Quién participa» of open projects and the line of a restricted project in `area.md`) a name that is not in «Quién es quién» is an error that `verificar` flags, and it gives access to nothing. In the records (`decisiones.md`, `sesiones.md`) it is not checked: they are not edited, and they also name whoever has left.

### Independence between roots

Work is done in one root at a time: with more than one connected, ask which one before reading or writing, each write says in which root it is made, and switching roots is announced. Nothing written in a root uses facts from another, nor from the plugin's repo, except through a handover the person asks for and confirms piece by piece; and the plugin's repo keeps no facts of any organization. What a handover is and where the record of a migration lives is in `roots.md`, beside this file, which is read with more than one root connected, when a handover is asked for and when migrating.

### Permissions in the shared folder

They hold for any folder system (Drive, OneDrive, iCloud…); the usual example is Drive, where limited access is set from the web.

- Read access to the whole root for the whole team, except what is restricted.
- Write access to an area's folder only for its owner and those who collaborate in it, and to a project's folder, also for those who collaborate in that project (section 1, «Who collaborates»).
- Write access to `guia.md` and `base/` only for the context owner. The AI writes both, and can only do so in that person's session; from another area's session it prepares the text and hands it over.
- Administering the shared folder belongs to whoever runs the organization, or to a person of their full trust, and to nobody else. It is a single person, the main administrator: they administer the folder, answer for the context and are its owner in Drive (owner in «Mi unidad», manager in a shared drive). They read everything, including what is restricted. Whoever administers can remove any restriction, so everything that follows rests on that list. `permissions.py` (skill `session`, «revisa los permisos») warns if `guia.md` names two people, if they are not the owner in Drive or if they do not read a restricted area.

### What is restricted

What the whole team cannot read is marked on the folder that holds it, right where it already is, with Drive's limited access: that folder stops inheriting the permissions from above and only whoever is added to it gets in. There is no separate shared folder, no mirrors, no alternative paths. An organization has a single shared folder.

Restriction is done in three places and no others:

| What | Where it is marked |
|---|---|
| A whole area | The area's folder |
| A whole project, inside an area the whole team does read | The project's folder |
| Part of a project | `<proyecto>/restringido/` |

What decides where each thing goes is who can read it, not what it is about: it does not matter whether it is a client account, human resources, finance or legal.

**A project is not split.** It stays one, with one owner, one `proyecto.md`, one `decisiones.md` and one `sesiones.md`. What the whole team cannot read goes to `restringido/`, **a flat folder** with its own `inventario.md`. It does not repeat the project's folders inside. If it matters whether one of its files is a deliverable or workshop material, its row in that `inventario.md` says so.

The public `fuentes/inventario.md` keeps the row that says that material exists and where it is, never what it says. Without it nobody knows there is something or whom to ask, which is the same thing the method seeks by leaving a restricted folder's name visible.

**Where it escalates.** `proyecto.md`, `decisiones.md` and `sesiones.md` never go into `restringido/`. If what has to be hidden is a decision, the status or the objective, the project cannot be split: it is restricted whole.

**The name is visible.** Whoever has no access sees the folder in grey, with its name, and a button to request access that reaches whoever administers. That is why the folder inside a project is always called `restringido` and does not say what it is about. Areas and projects are still listed in `guia.md` and in `area.md` with their name and their owner, restricted or not: the team has to be able to know they exist and whom to ask for access; what it cannot do is read them. And they say so: a restricted area carries «Restringida» in its «Acceso» column of `guia.md`, and one the whole team reads, «Abierta»; the «Quién la lee» column says, with names from «Quién es quién», who reads it without writing in it (its owner, those who collaborate and whoever administers always read it), or «Todo el equipo» if it is open. Who reads a restricted project and its `restringido/` is said by a line `Lo lee: Nombre, Nombre` in `Quién participa` of its `proyecto.md`; without it, its owner, those who collaborate and whoever administers. A restricted project starts its line in the `Proyectos` block of its `area.md` with that word: `` - `slug/` — restringido: … ``. Saying in the line that part of the project is in `restringido/` does not declare it restricted. It is the only thing that lets someone who can read it see that something is restricted, for example the tool that generates a board with the account of whoever administers the folder.

If an organization needs not even an area's name to be visible, or needs whoever administers the shared folder not to see something, that case is solved with a separate shared folder and written in the rules of its own in `guia.md`.

Only whoever administers the shared folder can set and remove limited access. They do it from the web, or Claude applies it in their session with the Google Drive connector, with their yes to the exact list of changes (skill `session`, annex `permissions.md`). No other skill does it: they say which folder must be limited and for whom, and wait.

### Sensitive material inside a project the whole team reads

A file with personal data, billing, contracts or credentials is not saved in `fuentes/`: it is saved in `restringido/` of the same project, and the public `fuentes/inventario.md` keeps a row with what it is, where it is and what to keep in mind when using it. It does not force restricting the whole project.

The AI takes part in that decision. When a skill detects signs of sensitive information in a material (names together with RFC, CURP or NSS, billing per client, contracts, passwords, health data, salaries), it says so and proposes taking it to `restringido/`. The user decides whether it is. Nothing is moved without the user confirming it.

That material is read like `fuentes/`: it is private to the project and is not cited in `basado_en` except through its row in `inventario.md`.

## 2. Structure

```
RAIZ/
  guia.md
  metodo.md
  base/
    contexto.md
    glosario.md
    sistemas.md
  <area>/
    area.md
    <proyecto>/
      proyecto.md
      decisiones.md
      sesiones.md
      entregables/
      taller/
      fuentes/
        inventario.md   (opcional)
      restringido/      (opcional: lo que no puede leer todo el equipo)
        inventario.md
    _ARCHIVO/           (los proyectos cerrados del área)
  _ARCHIVO/             (las áreas archivadas)
```

Inside a project, `entregables/_ARCHIVO/` keeps the replaced deliverables.

### What is no longer in force, out of sight

The folder has to serve whoever opens it without Claude, to look at something or after leaving the product, and what that person sees has to be in force (decisionbits-product/method#2026-12-02-7, plugin 2.0.0). That is why what no longer is goes to a reserved folder, `_ARCHIVO`:

- **A closed project** goes to `<area>/_ARCHIVO/<proyecto>/` when it closes («Proyecto terminado el …» or «Proyecto archivado sin terminar el …», `writing.md`). Reopening it is putting the folder back in its place.
- **An archived area** goes to `_ARCHIVO/<area>/` in the root when all its projects are closed or were moved. It keeps its row in the areas table of `guia.md`, which is what says who writes and the only authority that it is archived: its «Qué es» starts with «Archivada el AAAA-MM-DD.», and the `Estatus` of its `area.md` with «Área archivada el AAAA-MM-DD.» and says where what was still alive went.
- **A replaced deliverable** goes to its project's `entregables/_ARCHIVO/` in the same act that replaces it, with its grouping folder if it had one.

`_ARCHIVO` **counts in no path and in no identifier**: `area/proyecto`, the decisions' identifiers, «Afecta a» and `basado_en` stay as they were written. Whoever reads a path looks for it in its place and, if it is not there, in the `_ARCHIVO` that applies (section 12); a citation of `entregables/x.md` is resolved that way. Nothing is deleted or renamed when moved, and a move is always a change of place of the same folder or the same file, never a copy: that way it keeps its limited access, its links and its history. What is in view is moved by the session close (a project that closes, a deliverable that is replaced) and by the folder's maintenance (what was already closed, archived or replaced), always with its owner's yes. The first move raises the root's «Versión mínima del plugin» to the version that brings `_ARCHIVO`, because an earlier plugin does not look for it there.

Since an archived name still owns its citations, it is not reused: no project is created with the name of one in `<area>/_ARCHIVO/`, nor a deliverable with that of one in `entregables/_ARCHIVO/`, and nothing is closed or replaced whose place in the archive is already taken.

Three levels: area, project, the project's folder. A fourth level means there were two projects there, with one exception: inside `entregables/`, `taller/` and `fuentes/` **one** grouping level is allowed when there is enough material that the list stops being readable; the subfolder's name follows the naming convention and carries no phase number. Before creating it, it is worth trying with the subject at the front of the file's name, which groups the same in the listing and adds no level. `restringido/` allows none: it is flat.

`guia.md` belongs to the organization and to it alone: what the folder is, what areas there are with their owner, those who collaborate, who reads them and their access, who answers for the context, who administers the shared folder, who is who (each person's name and account), the house's own rules and a line with the link to the guide for connecting, `https://decisionbits.com/docs/connect`, and its time zone in a line «Zona horaria:» if it is not Mexico City's, the one the session's and the board's dates use. Its title is «<Organización> · esta carpeta», and **the organization's name**, the one the start notice and the board use, is what comes before the «·». Nothing that is the same in any organization goes there: that lives in `metodo.md`, which the plugin generates and nobody edits, and which carries this contract and the index of skills so that they also work with another model or for whoever opens the folder without the plugin.

### The files of `base/`

| File | What it holds |
|---|---|
| `contexto.md` | Who the organization is, cross-cutting criteria, what data is sensitive |
| `glosario.md` | The house's vocabulary: acronyms, internal names, what each thing means |
| `sistemas.md` | A table with four columns: system, what for, who gives access, before using it |

They are read on demand, not when opening a session: `glosario.md` when the house's vocabulary appears, `sistemas.md` when the work touches a system, `contexto.md` when the question is about the organization.

An organization's own rules have no file: they go in `guia.md`, where everything of its own lives. They are the ones this contract cannot foresee, such as an additional kind of data that counts as confidential, a naming convention for the areas or vocabulary worth fixing before everyone writes it differently. They cannot change or contradict anything this document says; if one does, this document wins and the context owner is warned.

The method's two templates, brief and comparison, live in the plugin, inside the skill `new`. They are not copied to the root.

### Structure of `area.md`

Fixed, because several skills read and write in it. It is in `writing.md`, beside this file, with what each section says: the `Estatus`, the `Proyectos` block, which is the area's context index, and `Quién participa`, where the owner lives.

## 3. The files of a project

| File | Type | What it holds |
|---|---|---|
| `proyecto.md` | Living | Status, objective, scope, next steps, who takes part |
| `decisiones.md` | Record | What was decided, when, why, what was discarded and what it affects |
| `sesiones.md` | Record | What was worked on each day and what moved forward |
| `entregables/` | Living | The project's product, in any state |
| `taller/` | Living | What the team writes to reach the product and is not the product |
| `fuentes/` | Immutable | Raw inputs: exports, PDFs, transcripts, unclassified material |
| `fuentes/inventario.md` | Record | A table of what came from outside and does not live in the folder, and of what is in `restringido/`: rows are added, existing ones are not edited. It exists only if there are rows |

The three files at the project's root and the three folders always exist, even if empty. `sesiones.md` is mandatory and the session-close skill writes it, not the user.

### What separates a deliverable from the workshop

A project produces two things and only one leaves it. The test for each file fits in one question: **can I give it to someone outside the project?** If the answer is yes, it is a deliverable. If it is no, it is workshop.

`entregables/` is what another area can consume once it is in force. `taller/` is everything else the team wrote to get there: the inventory that had to be drawn up, the notes of a conversation, the intermediate analysis, the diagnosis a proposal comes from, the framing of a piece of work that was absorbed. It belongs to the house, it was written in session and nobody will read it outside the project.

The sequence orders them without having to think: **`fuentes/` is what comes in, `taller/` is where the work is done, `entregables/` is what goes out.**

The workshop has no state of its own and no drafts folder: its files carry the same header as any other, almost always in `borrador`.

**No records are opened** in the workshop. The project's decisions and sessions, including those that happen while working in there, go to `decisiones.md` and `sesiones.md`, which belong to the whole project. The only record-shaped thing that can live in the workshop is material adopted from elsewhere, frozen, to which no entries are added.

There is no drafts folder. A half-done deliverable lives in `entregables/` with `estado: borrador`, and what is not anything yet lives in the conversation until it deserves to be a file.

There is no separate folder for binaries. A presentation made directly in PowerPoint or Keynote, a spreadsheet made in Excel or Numbers, a PDF nobody generated from text: what decides where it goes is who produced it. If the project's team made it, with whatever hands, it is its product and goes to `entregables/` with a name in lowercase and hyphens, like any other deliverable. If it came from outside, it comes in through `fuentes/` even if the project will use it as it is, and then the deliverable is the document that cites it. It carries no header of its own because the format does not allow one; its state and what it was built from are noted in the `decisiones.md` entry that produced it, or in the project's `Estatus`. The place where the organization's root lives already previews these formats, so there is no need to take them out of the structure to see them.

### Structure of `proyecto.md`

Fixed, because several skills write in it. It is in `writing.md`, beside this file, with the `Estatus`, for whoever will not read further, and with what changes when the project closes.

### Reserved names exist only in their place

`proyecto.md`, `decisiones.md`, `sesiones.md` and `area.md` exist only where the method puts them. Anything adopted that brings them is renamed to what it really is, because a file called `proyecto.md` promises to be alive and a `decisiones.md` promises to be a record that only grows and nobody edits, and out of their place neither is true.

The case that asks for it most is a project folded into another, when two pieces of work stop being different and become the same. Its framing goes into `taller/` as one more document. Its records **are merged** with those of the receiving project, or with each other if several are absorbed at once, copying the entries as they are and adding to each heading where they came from; none is edited. What is never done is leaving five logs living side by side inside a folder: nobody opens them and they compete with the living record. The rest of its material is placed by the usual rules, and what is absorbed keeps its content and its dates: what is lost is its machinery, and that is the intention.

### Structure of `fuentes/inventario.md`

```markdown
| Qué es | Enlace | Qué tener presente |
|---|---|---|
| Documentación del ERP | https://… | Versión 2024, puede estar desfasada |
| Nómina del equipo, 2026 | `restringido/nomina-2026.xlsx` | Solo el total agregado sale a un entregable |
```

## 4. Living or record, never both

A living file is rewritten and reflects the present; a record only grows, with new entries on top, and earlier ones are never edited. The formats of `decisiones.md` and `sesiones.md`, an entry's identifier, and the notice between areas are in `writing.md`.

### Structure of `guia.md`

The sections of `guia.md` go in this order and with these names, which `open.py`, `permissions.py`, the board and `verify.sh` read (1.23; the template with its gaps is in the skill `new`):

```markdown
# <Organización> · esta carpeta

<Organización> es <a qué se dedica y para quién, en una o dos frases>.

<Un párrafo sobre la carpeta: que es su memoria de trabajo y que el método está en metodo.md.>

## Áreas
| Área | Qué es | Responsable | Colabora | Quién la lee | Acceso |

## Quién responde por qué
Contexto común (`guia.md` y `base/`): Nombre Apellido
Administra la carpeta compartida y pone o quita los accesos: Nombre Apellido
Servidor: org-<id>@<proyecto>.iam.gserviceaccount.com   (solo si la organización usa el servidor de la memoria)
Cada área, su responsable de la tabla de arriba.
Zona horaria: America/Mexico_City   (solo si no es la de Ciudad de México)

## Reglas propias de la casa      (solo si las hay)

## Quién es quién
- Nombre Apellido · cuenta@

## Cómo conectarte

Se hace una sola vez y lleva unos 15 minutos: sigue la guía en
https://decisionbits.com/docs/connect

## Versión del método

## Versión mínima del plugin      (solo si una migración la escribió)
```

**The first paragraph says what the organization is and does not talk about the folder**: it is what the board shows at the top of Inicio, and while it still has the template's gap or talks about the method, the board does not show it and Mantenimiento asks the context owner for it. «Responsable» carries a single name from «Quién es quién», clean: a nuance («de forma interina») goes in «Qué es». «Colabora» carries names separated by commas, or nothing (section 1, «Who collaborates»). «Acceso» is «Abierta» or «Restringida» (section 1, «What is restricted»). The labels of «Quién responde por qué» start as here, which is how the scripts read them. «Servidor:» carries the service account with which the memory server writes in the organization's shared drive, on behalf of whoever enters it: one per organization, and it gives permissions to nobody, because who writes where is decided by the server with this same `guia.md`. In Drive it has «Gestor de contenido» on the whole drive and nothing more, and `permissions.py` checks it (1.26.1). It does not go in «Quién es quién», which is for people. Whoever enters the server with an account other than the Claude one also carries it in «cuentas:» on their line, because with that account they work with the AI (`· cuentas: a@claude, b@drive · en Drive: b@drive`).

## 5. Header

Every `.md` starts with a header of `estado` (`borrador`, `vigente` or `reemplazado`) and `actualizado`, and in `entregables/` and `taller/` also `aportacion` (a line with what the piece contributes) and `basado_en`, except `guia.md`, `metodo.md` and the content of `fuentes/`. What each file carries and what each state means is in `writing.md`.

## 6. Names

Lowercase, hyphens instead of spaces, no accents or eñes, no dates or version numbers, no phase or stage numbers. `flujo-aprobacion.md`, not `Flujo de Aprobación v2 FINAL.md` nor `fase1-flujo-aprobacion.md`.

**A number that identifies the subject does go in** (1.23): that of a standard, a contract, an order, a model or the version of something that is not the file, when each file is a different document and not a version of the same one. `revision-de-calidad-1-22-5.md` is the report of the review of version 1.22.5 and does not change when 1.22.6 comes out, which has its own report; `nom-035.md` or `contrato-4512.md` name their subject. The test: if when the next one comes out the previous one still holds as it is, it is another subject and the number goes in; if the new one replaces the previous one, it is a version and it does not: the file is edited or marked `reemplazado`. Many files of the same kind are grouped in a subfolder (section 2), like `taller/revisiones-de-calidad/`.

A file's name is stable for its whole life. The shared folder (Drive, OneDrive…) keeps the version history, the header keeps the state and `proyecto.md` tells the order of the phases.

**`_ARCHIVO` is the only exception** (section 2): it starts with an underscore and is in capitals so that it sorts at the top in Finder, in Windows Explorer and in Drive, and is not mistaken for an area, a project or a document. It exists only in the root, in an area and inside `entregables/`, and is part of no path and no identifier. In SharePoint its order was not checked, and it may land among the living folders (gap accepted by Juanjo Jiménez-Alfaro on 2026-12-02).

Area and project folders follow the same rule, and for one more reason: a reference `area/proyecto#AAAA-MM-DD` in `Afecta a` or `Reemplaza` only resolves with names like these. `Ventas Norte/cuentas` is found by nobody, and without an error.

### The name of a shared folder

The root is a shared folder and its name is seen in Drive, so that one does carry capitals and spaces: `Acme`. Only letters, numbers, spaces and hyphens, and the accents and eñes the proper name brings. No other sign, because that name is typed by hand many times and an odd sign is copied wrong. If an organization already has a folder with such a sign, propose renaming it; the method does not depend on the name, because no instruction uses absolute paths.

## 7. What is public

A project's public surface is `entregables/` and `decisiones.md`. It is what another area can read to build on, and only if the deliverable is `vigente`. `area.md` and `proyecto.md` are also read from outside, because they are the index that leads to that surface, and of `sesiones.md`, each entry's header (below).

**A project is public** when its area is not «Restringida» in `guia.md` (section 1, «What is restricted»), its line in the `Proyectos` block of its `area.md` does not start with «restringido» and that line exists. Outside its area, nothing leaves a project that is not public but its name and its owner. The board does not apply this criterion: it belongs to one person, is not shared and shows everything its account reads (since 1.18 there is no public board).

The body of `sesiones.md`, `taller/`, `fuentes/` and everything restricted are private workshop. Nobody outside the area reads them or cites them in `basado_en`. A deliverable does cite its own project's workshop, which is where it came from.

The `taller/` also has a public part: **its inventory**, which is each file's header (`estado`, `actualizado`, `aportacion`, `basado_en`, `reemplazado_por`) and its title. It says what there is, in what state and what each piece supports, without telling how it was reached, and it is what the board shows in «Qué hay» to whoever reads the area (decision 2026-10-23). The body stays private: nobody outside the area reads it, cites it or copies it. That is why the `aportacion` line of a workshop file, like its title, carries nothing restricted or personal.

`sesiones.md` has a public part: each entry's header, which is the date, the title and the «Tema» line. It says what the project is moving without telling how, and it is what another area and `ask` can read of someone else's log. The rest of the entry is the body and stays private workshop. What another area needs to know about a project is meant to be read without the log: its `Estatus`, its decisions and its deliverables in force, and its area's `Estatus`.

Within the same area, a deliverable may cite in `basado_en` a source from another project of the area, always the original and never a copy: an export lives in a single `fuentes/` and the others cite it by its path. Between areas no sources are cited, only deliverables in force and decisions.

### What is restricted is cited in one direction only

A restricted file may cite in `basado_en` whatever it wants of what the whole team does read: deliverables in force, decisions, `base/`. The other way round, never. Nothing the whole team reads cites, names or summarizes a restricted file, because whoever reads it will not be able to open it and because the citation itself already tells something of what is inside. The only exception is the row in `fuentes/inventario.md`, which says that a material exists and where it is, not what it says.

The same holds for `Afecta a`: a restricted decision may point to any project, and a decision the whole team reads points to a restricted area or project by its name, which is already listed, never to one of its files.

What is learned inside a restricted area comes back to the common memory **rewritten, not moved**: it is published as a deliverable of its own in a project the whole team reads, with what serves for next time and without the data, figures or names it came from. A restricted file never leaves where it is; a lesson does change place, and it does so by being written anew.

## 8. Rotation

Records that grow too much (by lines or by size) or change year are archived with the year in the name, and the opening and the board keep reading this year's and last year's archives together with the living one: in `writing.md`.

## 9. What does not exist in this system

What the prohibitions (`writing.md`, section 10) and the rest of the contract already exclude is not repeated here. Besides, these do not exist:

- A `metodo/` folder inside the root. The method lives in the plugin and in `metodo.md`
- The board inside the root. The page that shows the whole folder, its database, its scripts and its task live outside, in the account of the person who set it up; it is derived from the root and never its source, and it does not even leave its link in the root
- Folders called `varios`, `otros`, `temp` or `borrador`
- A file per decision
- Wiki links `[[asi]]`, proprietary callouts, `.canvas` files
- Any file the user has to fill in by hand
- `AGENTS.md` or any instructions file for the AI inside the root. The instructions are the skills, the plugin's start notice and `guia.md`
- Absolute paths inside any file
- The method's state kept in the model's memory or in Claude's project memory: it is per person, not shared, not visible and can contradict a file without anyone noticing. If a fact matters, it is in a `.md`

## 10. Prohibitions

They hold for every skill, are not repeated in any and are in `writing.md`, which is loaded before any writing.

## 11. Updating the method

The method is updated by publishing a new version of the plugin, and each root receives its `metodo.md` on its own, from the first account with the newest plugin that opens a session or brings a board up to date. Nobody edits `metodo.md` inside an organization's folder. The full rule (when it is copied, by whom, what happens without permission), how a version is published and how a root is verified are in `setup.md`, beside this file.

**When a version changes the structure**, its notes say how each root is brought up to date. Since 2.0.0 the plugin carries no migration of earlier forms, because every root is on today's: old entries of the records keep their names and are read as they are. Adopting a folder with another structure is the skill `new` (annex `adopt.md`).

**The minimum plugin version** (1.26). `guia.md` carries the section «Versión mínima del plugin»: its first paragraph starts with the oldest plugin version that can write in the root and goes on with what happens with an earlier one and how to update. With an earlier plugin the folder is read and looked up, but nothing is written: no sessions, no decisions, no documents, no board. Since 1.26 the scripts enforce it (the opening opens read-only and says how to update; the close and the board's update refuse); up to 1.25.8, which do not know the section, they read it in `guia.md` at the full opening and follow it as a house rule. That second path is soft: it does not reach the minimal opening nor the scheduled board update of an earlier plugin, which keeps applying its queue until it is updated, and it depends on the model obeying it. An error in the section closes writing, never opens it: a misspelled title still counts as the section, and if its first paragraph does not start with the version, nobody writes until the context owner fixes it (their session can do it with a single change). Each structure change raises the number; a version that only adds behavior does not touch it. 1.26.8 raises it to 1.26.8: the «(mantenimiento)» entries of the log are a new form, and an earlier plugin would count them as sessions. `close.py` does not write those entries in a root that asks for an earlier version.

## 12. How it is read

Never is everything read, and `base/` is almost never read. At the opening, just enough is loaded to know what exists and where each thing is; the rest comes in when the day's work asks for it, and by its name.

**Level 0, always, and nothing more than this.** Three short reads:

1. The first line of `metodo.md`, for the root's version and fingerprint.
2. All of `guia.md`, except «Quién es quién», which the scripts read. It is the map: what areas there are, who answers for each and who collaborates, who keeps the context, who administers the folder and the house's own rules. It fits on one screen.
3. The `Proyectos` block of the `area.md` concerned. It says what projects there are and what deliverables in force each one has.

With that it is already known what exists, whose it is and where it is. Everything else is asked for by its name. One exception (1.32.3): to list the projects without knowing which one is opened, or to find one by its title, the full opening reads the first «# » of each readable `proyecto.md`; the minimal one opens none.

**The minimal opening**, in the first answer of any conversation with the folder connected even if no project is worked on, reads less than level 0: the first line of `metodo.md`, the title and the areas table of `guia.md` (without printing it), one line per project of each area, and how many loose files there are in «Claude outputs» and how recent the last one is. Without all of `guia.md`: it comes in with level 0 as soon as a project is opened (skill `session`).

**Level 1, of the active project, once it is known which one.** `proyecto.md`, with its first ten next steps; the five most recent entries of `decisiones.md`; the three most recent of `sesiones.md`; the headers of `entregables/`, never their body; and the inventory of what was not printed, with its size: how many more entries the records have, the notes of `taller/` by their header and the rows of `fuentes/inventario.md`. For the opening's warnings, the `actualizado` date of `base/contexto.md` and the headers of what the deliverables cite in `basado_en` are also looked at, without opening them. The opening does not read the board: what is marked on it («hecho» and a new date) is applied to the folder by its update (skill `board`).

**Level 2, on demand, each with its trigger.**

| Read | When |
|---|---|
| `base/glosario.md` | an acronym or internal name appears that is not understood |
| `base/sistemas.md` | the work touches a system |
| `base/contexto.md` | the question is about the organization, or something that leaves the project is going to be written |
| all of `area.md` | the question is about the area and not about a project |
| `decisiones.md` with its archives of this year and last year (`decisiones-<año>.md`), complete | a deliverable is going to be written or reviewed |
| A deliverable's body | the question asks for its content and knowing it exists is not enough |
| A file of `taller/` | how the deliverable was reached is needed, and the deliverable is not enough |
| A file of `fuentes/` | the day's work asks for it, by its name |

On a complex question the session considers other areas and projects, and says what it did not read.

**What is in `_ARCHIVO`** (section 2) is read by its usual name: a path is looked for in its place and, if it is not there, in `<area>/_ARCHIVO/`, in the root's `_ARCHIVO/` or in `entregables/_ARCHIVO/`. Being there is not being missing, and nothing takes it as lost: it is closed, archived or replaced. What is in `entregables/_ARCHIVO/` never counts as in force.

No level is skipped: a deliverable's body is not opened without having seen its header, nor a project without having seen its area's `Proyectos` block. And reading stops at the first level that answers: if `guia.md` already says who handles something, reading ends there.

The only operation that goes through the whole root is the search for the `Afecta a:` lines that name the active project, when opening a session. It searches for a line pattern, it reads no files, and restricted folders without access fail and are skipped.

If the path leads to a restricted folder without access, the read fails. That is not an error or a gap: say which area or project it is and who its owner is, and stop there. Do not deduce what is inside from the folders' names, nor take for granted that there is nothing.

## 13. Setup

The whole root is connected, never an area's folder: `guia.md`, `metodo.md` and `base/` live in the root and reading crosses areas. Each person works from their account, and where they write comes from their row in `guia.md`, as owner or as collaborator, and from the projects' `Colabora:` line. The plugin brings a start notice that injects the instructions in each session, so nobody pastes anything into the Claude project. The board is optional and personal (skill `board`). Setup in detail, the instructions block for whoever uses another model without the plugin and what holds for programmers are in `setup.md`, beside this file.
