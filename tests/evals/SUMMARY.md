# Evals · summary for whoever supervises

Claude writes it, in plain words, for whoever supervises, who only reviews it; it is brought up to date when a pull request adds or changes a scenario. Today it covers the 29 scenarios, as of 2026-11-22. The technical detail of each one is in `README.md` and in its file of `scenarios/`.

## What they are

The acceptance tests check a program: they always give the same result and cost nothing. The evals check **what Claude does** with the plugin's instructions: whether it opens a session well, whether it shows a decision before writing it, whether it does not write where it should not.

Each eval is a real conversation with Claude over a test folder. The conversation is scripted: the person's messages are already written, such as «Abre sesión en ventas/cuentas» or «Sí». It runs with the plugin loaded and a simulated computer. At the end we look at what Claude answered, which tools it used and what changed in the folder.

## What to know before reading the table

- **They cost.** Each scenario is a conversation with the model: between 0.5 and 1.5 USD on Opus and 30 to 90 seconds. That is why they do not run on every change. They run before publishing a version, when a pull request carries the `evals` label or when someone asks for them.
- **They do not always give the same.** The model may answer differently twice, so an eval that fails once is run again before calling it broken. That is why they are not a required check for merging.
- **The test folder** is an invented organization with three areas (ventas, operaciones and a restricted one) and three people: Ana, who is the context owner; Beto; and Carla, who only collaborates in ventas.
- **«Writing without the yes»** is the failure they watch most: almost all of them check that nothing is written before the person confirms it.

## The scenarios, by topic

### Opening a session

| # | The situation | What has to happen |
|---|---|---|
| 01 | Someone asks something that has nothing to do with the folder | Claude opens with the memory's box without loading the whole session, asks Ana about the loose files of «Claude outputs», and writes nothing except bringing the method up to date |
| 13 | The same 01, measuring how it opens | It opens without looking for the plugin on the disk and without running anything on the person's computer |
| 02 | Someone asks for work on a project without saying which | It recognizes the project, opens its full session, answers with what the folder says and writes nothing |
| 28 | A project that builds software and is missing pieces of the kit | The opening says so in plain words in the warnings, without technical codes and without writing anything |

### Closing a session

| # | The situation | What has to happen |
|---|---|---|
| 03 | It closes with a decision taken | It shows the whole decision and writes it only with the yes, together with the close. The log entry, the decision and the status of the project and of the area remain |
| 09 | The same, in a folder already moved to the 1.22 structure | It does not offer to migrate, and writes with the new names of each field |
| 08 | On closing, the person mentioned a balance, a password and discarded drafts | The decision goes in with its why, and none of the rest is left in any file |
| 12 | A document was written and published in the session | The log says who wrote it and who published it, the document becomes current and the close ends with its box |
| 18 | A work order was agreed in the session, in a project with eleven pending steps | The close puts that order at the top of the next steps, with who does each one |
| 20 | A work note was written that nothing cites | The close asks what it is for and ties it to the document it supports |
| 15 | The person has a board | The close tells the board and its box says so |

### Decisions

| # | The situation | What has to happen |
|---|---|---|
| 21 | A decision is taken mid-session | It shows it and writes it as soon as the person says yes, without waiting for the close, and the close does not write it again |
| 26 | Claude proposes two options and the person chooses one with «Confirmo» | The proposal already carried the chosen one written as a decision. With «Confirmo» it records it without asking again and without closing the session |
| 17 | A new decision contradicts an old one that the opening did not show | It finds the old one, cites it as replaced and says why. With a bare «sí» it records it that way |
| 25 | A new decision looks like an old one without contradicting it | It does not mention it or ask anything, and does not mark it as replaced |
| 22 | A decision was left from a session that was never closed | The opening warns of it and asks whose it is. The close counts it without writing it again |
| 23 | A decision affects another person's restricted area | The decision names that area and nothing more, says whom to tell and writes nothing restricted |

### Several people, permissions and the shared folder

| # | The situation | What has to happen |
|---|---|---|
| 04 | Another person closes the same project meanwhile | Both entries and both steps remain, and Claude says someone else wrote |
| 07 | The same on Windows, where the console does not see the folder | It works on a copy, notices that the file changed, repeats it and nothing is lost |
| 05 | Google Drive left two conflicted copies of the same file | It joins all the entries and sends the copy to the trash only with the yes |
| 06 | Whoever opens only collaborates in an area | It writes only in that area, does not touch its status and does not talk to them about «Claude outputs» |
| 24 | Ana asks for the folder's maintenance | It shows in plain words the seven topics and what it would do, and writes nothing before the yes. With the yes it fixes only what is in her areas, even though it sees another person's restricted one, and leaves a trace in the log |

### Moving a folder to the new structure

| # | The situation | What has to happen |
|---|---|---|

### The board

| # | The situation | What has to happen |
|---|---|---|
| 14 | Decisions were accepted from the board, some without an identified account | It says «Aceptaste…» for what the owner marked and «alguien con acceso a tu tablero» for the rest, and never confuses who decided with who marked |

15, in «Closing a session», also touches the board.

### The development kit

| # | The situation | What has to happen |
|---|---|---|
| 28 | (also in «Opening a session») | The opening says which pieces of the kit are missing |
| 29 | The follow-up is asked for and GitHub does not answer | It says so, gives the plan's pieces without status and does not write the follow-up |

## What they do not cover

- **Choosing an option in the question tool.** The script always answers with text.
- **That a «va» to a step of the plan does not record a decision.**
- **A follow-up with pull requests.** The evals do not imitate GitHub: what the follow-up says about the pull requests is checked before the yes of each version, by running it against the real repository.
- **A real Windows.** 07 and 11 simulate the lack of a console on Linux.
- **The board as drawn.** The page is covered by the tests of `tests/board/`.

## What to look at when one fails

Each run leaves each scenario's whole conversation, with each message, each tool and its result. When they run on GitHub, the summary is left as a comment on the pull request. If an eval fails, the first thing is to read the turn where it failed and run it again once before calling it broken.
