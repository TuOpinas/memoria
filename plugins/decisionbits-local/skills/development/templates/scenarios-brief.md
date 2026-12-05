# Scenarios brief

Filled in by the session that builds before launching the `escenarios` subagent, which is not launched with an empty field: what does not apply says «does not apply» and why. It is not saved as a file: it goes in the launch itself.

## 1. Pieces and scenarios
[The pieces and their scenarios as whoever accepts approved them, in the piece's pull request or in the conversation. Not one word changes. One test per scenario, error cases too.]

## 2. What can be read
[The repository's `CLAUDE.md`, its acceptance tests folder and what field 5 names. Of the code, nothing else.]

## 3. How a test calls each piece, and what it checks
[The entry point (a command, a function, a route), what it returns and how each scenario falls on it. If the piece has no entry point yet, it is decided here: it is the first thing built.]

## 4. What is only seen on screen
[What the tests do not see and is left for the verification. The tests' summary says it in plain words.]

## 5. Materials for the examples
[The templates or sample data needed and where they are.]

## 6. Where the files go
[As «Acceptance tests» of the `CLAUDE.md` says: the files' names and how the runner runs them.]

## 7. Where the work is left
[One commit on the piece's branch, in a worktree of its own, without pushing and without touching the list of active pieces: the session that builds adds the piece to the list in the commit with its code.]

## 8. What it returns
[The list scenario → test, and the runner's output, where each test fails because the piece does not exist and not because of the sample or an import.]
