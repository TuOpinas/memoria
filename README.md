# Memoria

Marketplace with the plugin `decisionbits-local` («Decisionbits Local», `memoria` until 1.32.5): the organization's memory. A working method and per-project documentation that AI reads and teams build on.

The skills write and maintain a shared folder structure (Drive, OneDrive, iCloud or any other), with sessions, decisions and deliverables in Markdown, so that the folder serves as the memory AI reads before it helps anyone.

It is maintained by [Decisionbits](https://github.com/decisionbits), a brand of TuOpinas, which uses it in its own working memory and in those of the organizations it works with.

What the plugin writes in an organization's folder, and what it says to people, is in Spanish; its code, its skills and this repository are in English. Where this README shows what a person types or sees, it keeps the Spanish in quotes, with its meaning beside it.

## Install

It needs the Claude desktop app with Cowork (macOS 14 or later, or Windows 10 version 2004 or later), a paid plan, and a computer that can reach GitHub (github.com and raw.githubusercontent.com): the folder's maintenance, the review of its permissions and the board download their scripts from there, and each opening downloads the two files of the usage counter. Opening and closing a session download nothing else. Anthropic's checker says whether a computer will do before anything is installed.

On Windows, a Google Drive for desktop folder (the G: drive, or wherever it is mounted) connects the same way, but Claude's console does not mount it: those computers work without a console, on a copy, with the whole method available and somewhat slower. To move files they need the Google Drive connector turned on in Claude.

In the app, in Cowork: Customize › Plugins, the arrow on the Add button › Add marketplace › Add from a repository. Type `decisionbits/plugins`, leave Sync automatically on and select Sync. Then, in the Discover tab, find Decisionbits Local and select Add. In some versions you need to check in Add › Manage marketplaces that `memoria-marketplace` shows as Synced. With Sync automatically, new versions arrive by themselves. If you installed it under its former name, `memoria`, install Decisionbits Local as above; if `memoria` still appears among your plugins, remove it. The step-by-step recipe for each person, with the board, is the section «Cómo conectarte» («How to connect») that the `new` skill writes in each `guia.md`.

For advanced users, by command (in Claude Code or in the app):

```
/plugin marketplace add decisionbits/plugins
/plugin install decisionbits-local@memoria-marketplace
```

To try it locally before publishing, from the repository's folder:

```
/plugin marketplace add .
/plugin install decisionbits-local@memoria-marketplace
```

In a Claude Team or Enterprise organization, the owner can distribute the plugin to every user without each one installing it.

## What it includes

| Skill | What for |
|---|---|
| `conventions` | The base contract: structure, headers, states, how the folder is read, what is public, what is restricted; and, as annexes, creating or updating a deliverable, reviewing and publishing it, and placing what arrives |
| `session` | Opening and closing a work session on a project |
| `new` | Setting up what is missing: the organization's root, an area or a project; and, as an annex, adopting a folder that came from another structure, without deleting the originals |
| `ask` | Answering what the organization already knows, without writing anything |
| `review` | An in-depth quality review of a project, a deliverable, a development or the whole folder, against its objective and with independent reviewers; it includes the folder's audit |
| `development` | The kit of a project that builds software: the follow-up from GitHub, each piece's acceptance scenarios and the verification by a model that did not build it before the piece is accepted, with its templates |
| `board` | Setting up and maintaining a personal page that shows the whole folder, brought up to date when whoever set it up asks, with the help inside |
| `board-task` | The steps of the board's update, loaded by its scheduled task; not used in a conversation |

The plugin also brings the method's two templates (brief and comparison), inside the `new` skill; the development kit's templates, inside the `development` skill, with its scripts for the follow-up (`follow_up.py`) and the audit (`collect_github.py` and `audit.py`); that skill's two subagents in `agents/` (`scenarios` and `verifier`, each with its model); the generated file `metodo.md`; and three scripts:

| Script | What for |
|---|---|
| `build-method.sh` | Generates `metodo.md` from the contract and the index of skills |
| `release.sh <version>` | Prepares a version: first checks the version, the contract and the version's entry in `CHANGELOG.md`, then raises the number, regenerates `metodo.md` and says what is left to do by hand; if something fails, it leaves everything as it was |
| `verify.sh <root>` | Checks a whole root against the contract without writing anything: structure, names, headers and indexes |

Outside the plugin, and so outside what gets installed, `tests/board/test.sh` tests the plugin against an invented organization: the board (that nothing restricted leaks, that deadlines and deliverables are read right, the queue and, with Node and Playwright, that the page shows no errors in light, dark and mobile), the session's opening in one call and the close with `close.py` (`tests/session/`), and the hooks (`tests/hook/`). It runs before any version is published. Apart from that, `tests/evals/` runs scripted conversations with the plugin loaded and a fake computer, and checks what Claude does with the skills (opening, closing, confirming a decision, two people on the same project, a copy in conflict); it costs tokens, so it runs before publishing and when asked (its README says how).

## How it is used with an organization

Each organization has a root in a shared folder (Drive, OneDrive, iCloud…) synced to the computer, self-contained, with `guia.md` (the guide), `metodo.md` (the method) and `base/`, and one folder per area. The `new` skill sets it up.

The line between the root's two files is what belongs to the organization and what is the same everywhere. `guia.md` belongs only to the organization and fits on one screen: which areas there are with their owner and their account, who maintains the context, who administers the shared folder, the house rules and the recipe for connecting. `metodo.md` is generated by the plugin and nobody edits it: it gathers the contract and the index of skills, so that they also work with Gemini or with whoever opens the folder without the plugin.

The root is read by levels and never whole. On opening only three things come in: the first line of `metodo.md`, `guia.md` and the area's `Proyectos` («Projects») block. With that it is already known what exists, whose it is and where it is; `base/` and everything else come in on demand, each with its trigger.

The version number lives in the plugin and in the first line of `metodo.md`. When a session opens or a board is brought up to date they are compared, and if the root fell behind, the first account with the newer plugin copies the plugin's `metodo.md` without asking.

## What is restricted

What the whole team may not read stays where it is and is marked with Drive's limited access, which turns off permission inheritance on that folder: only those added to it get in. An organization has a single shared folder. There is no separate drive and no mirrors.

A whole area, a whole project, or only part of a project can be restricted. In the third case the project is not split: it is still one, with one owner and one record, and what the whole team may not read lives in its `restringido/` («restricted») folder, with its row in the public `fuentes/inventario.md` («sources/inventory»). If what has to be hidden is a decision, the status or the objective, the whole project is restricted.

Whoever has no access sees the folder greyed out, with its name, and a button to ask for access that reaches whoever administers. Areas and projects are listed in `guia.md` and in `area.md` whether they are restricted or not: the team knows they exist and whom to ask for access, but does not read them. Citing goes one way only: what is restricted cites what the whole team reads, never the other way round, and what is learned comes out rewritten, without the data or the names of where it came from.

The model rests on one condition: administering the shared folder belongs to whoever runs the organization or to someone they fully trust, because whoever administers can remove any restriction. If something also has to be hidden from them, that organization opens a separate shared folder and writes it in the house rules of `guia.md`.

Claude takes part: when it places material, adopts a folder, writes a deliverable or closes the session, if it detects signs of sensitive information in a material, it says so and proposes moving it to `restringido/`. The user decides, and nothing moves without their confirmation. Limited access is set and removed by whoever administers the folder on Drive's website, or by Claude in their session once they approve the exact list («aplica los permisos» («apply the permissions»), since 1.19).

## Status and support

The method is alive: it changes often, and each version says in [CHANGELOG.md](CHANGELOG.md) what has to be done in each root. Support: support@decisionbits.com and this repository's [issues](https://github.com/decisionbits/plugins/issues). It is provided as is, without warranty (MIT, see «License») and with no commitment of versions or compatibility. Whoever installs it answers for their folder and for their Drive's permissions. Privacy policy of the plugin: https://decisionbits.com/privacy/local.

**The plugin sends nothing of your folder to Decisionbits.** It has no server or connector of ours: it reads and writes `.md` files in the folder you connect, with the tools of your own Claude account, and you can read here everything that runs. Since 2.0.0, opening a session downloads two one-byte files from a public release of this repository so that GitHub counts installs and use. Nothing of the folder goes with them but a number from 0 to 511 computed from its title, from which the title cannot be recovered; like any download, GitHub sees the address it comes from. A root can turn it off (the plugin's [README](plugins/decisionbits-local/README.md#usage-counter) says how).

Issues are welcome and contributions follow `CONTRIBUTING.md`; there is no commitment to answer or to a timeline.

## License

MIT, see `LICENSE`. You may use, adapt and redistribute it, also for commercial purposes, as long as you keep TuOpinas's copyright notice; the license excludes every warranty and all liability. The TuOpinas name and its logo are outside the license: do not use them to present an adaptation as if it were ours. If you adapt it for another organization, citing it is appreciated. Whatever someone contributes comes in under this same license (`CONTRIBUTING.md`).

## Versions

In [CHANGELOG.md](CHANGELOG.md): entries from 2.0.0 on are in English; earlier ones are in Spanish, as they were published.
