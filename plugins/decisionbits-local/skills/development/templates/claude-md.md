# CLAUDE.md template

It is copied to the repository's root as `CLAUDE.md` and its table is filled in. Under the rules goes, freely, the repository's technical context. The rules do not change without a decision of the project.

```markdown
# CLAUDE.md

| | |
|---|---|
| What it is | [One sentence] |
| Project in the memory | [area/project] |
| Design and plan | [paths in the memory] |
| Accepts | [Name Surname] |
| How it is reviewed | Through the `review` skill of the Decisionbits Local plugin (or the one the team uses), sized to the risk: one reviewer with the errors lens for a piece or a fix; three, one reviewer each with the errors, risks and objective lenses, for a version, a phase, or a change that touches what is delicate or hard to reverse; fixes are not reviewed again unless a fix changes the mechanism. The result goes on the pull request's line «Review:», with no report file |
| How it is tested | [command of the code's test suite, leaving out the acceptance folder, e.g. `pytest --ignore=tests/aceptacion`] |
| Acceptance tests | [folder, list of active pieces and runner, the same as `ACEPTACION`, `ACTIVAS` and `CORREDOR` in .github/workflows/pruebas-aceptacion.yml, and what each piece's files are called. With pytest, e.g. `tests/aceptacion`, `.github/piezas-activas.txt`, `pytest`, files `<piece>_<name>.py`, which read no configuration from outside the folder (what they need goes in a `conftest.py` of the folder, which has no `__init__.py`); outside the control, the same command as the control, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTEST_ADDOPTS= PYTEST_PLUGINS= python3 -c 'import os, sys; c = os.path.realpath("."); sys.path[:] = [p for p in sys.path if os.path.realpath(p or ".") != c] + [c]; import pytest; sys.exit(pytest.main())' -c /dev/null --rootdir=. --confcutdir=tests/aceptacion -p no:cacheprovider --continue-on-collection-errors -r fEsxXp tests/aceptacion/P01_*.py`. With Vitest, `vitest`, files `<piece>_<name>.test.ts` and the configuration of `CONFIG`, inside the folder; outside the control, `npx --no-install vitest run --config tests/aceptacion/vitest.config.ts --root . tests/aceptacion/P01_*.test.ts`. With a runner of its own, its path (`./scripts/corredor`) and how its files end (`SUFIJO`, e.g. `_test.go`); outside the control, `./scripts/corredor tests/aceptacion/P01_*_test.go`] |
| Migrations | [folder, or «there is no database»] |
| Not touched | [what is never changed] |

## Rules
The light path: a piece or a version travels by one pull request, one reviewer and one verification, and the yes is merging, or publishing the release.

1. One branch per block (one or several pieces) and never `main`. Its pull request is opened as a draft from the first commit, so the checks run on every change, and its title starts with the pieces it carries, followed by « · » («P01 · …», «P01 + P02 · …»); an identifier may end in a letter (`H22a`). A piece's scenarios and tests go as its first commit, and its code after them: while the pull request is a draft, the control requires the tests of a piece that is not on the list of active pieces yet to fail as tests; the commit with the code adds the piece to the list, after which its tests must pass. The scenarios go in a pull request of their own («Escenarios · P01») only when whoever accepts is not who builds. Changes to the kit (this file, the workflows, a runner of its own, `CODEOWNERS`, `.github/dependabot.yml`) go in the same pull request as the code. The tests of what is removed are retired with it, and the piece leaves the list in the same commit. A revert carries the title GitHub gives it («Revert "P01 · …"»).
2. Before marking the pull request ready for review, the review, as «How it is reviewed» says, with its result on the line «Review:». The pull request says which model built it («Built with: Opus 5.5»).
3. The database changes only with a new migration; one already merged is not edited.
4. No secret in the code.
5. Nothing goes to Prod by you: merging (or publishing the release) is the yes and belongs to whoever accepts; where deploying is a step apart from merging, whoever administers deploys, or whoever accepts if the project names nobody in «Administra»; after the verification by a model that did not build it (or by the same one in a clean context, when no other is available, said in its report), with its result in the pull request.
6. Stop and ask whoever accepts before going on, and write the question and its answer in the pull request, when:
   - something is hard to reverse (a schema, a public contract, permissions, a provider, customers' data);
   - the change touches what is delicate, which whoever accepts reviews before merging (a new dependency, permissions, access, payments, personal data, a database change);
   - an approach failed twice;
   - the task adds something that serves no line of the project's scope, or goes outside the plan: the scope changes first, by a decision that says it extends it;
   - the design does not cover what the task needs, or you cannot read it;
   - you are going to build something that gives no value to whoever uses the product (a harness, a generator, an imitation of another system) and it goes over about 200 lines: say first how much it weighs and what cheaper alternative there is.

   If something is hard to reverse or goes outside the design, first consult once the consultation model the kit pins (the latest Fable; the latest Opus if Fable built; never the one that builds) and bring its answer to the question; if it is not available, say so, and whoever accepts decides whether to wait, consult another or go on without a consultation, with the note «Consultation not available: <reason>; decided <Name Surname>» in the pull request. If an approach failed twice, propose moving the piece to that model.

**Tests that contradict, flicker or retire.** A piece that contradicts an earlier one changes that piece's scenarios and tests in its own pull request, shows each before and after to whoever accepts to approve, and narrows a check instead of removing it. A test that fails now and then is fixed, or deleted with the yes of whoever accepts; it is never retried until green. The tests of what is removed are retired with it.

**Done** means: the piece's acceptance tests pass and the suite of «How it is tested» stays green. A piece with tests is on the list of active pieces before its pull request is ready for review; from then on CI requires its tests to pass. A technical piece, without scenarios, has no tests and is not on the list. **Stop** also if a test fails for a reason you cannot explain or fix without changing it, or if the scenarios contradict the design.

**A change to a gate** (a check, a review, an approval, a test the kit requires) says what guarantee it gave and what gives it now, or that the gap is accepted and by whom, looking at what is already measured; a gate is kept for the guarantee it gives, not for its form (decisionbits-product/method#2026-12-02-6).

**What the check does not close** (accepted, tecnologia/metodologia-desarrollo#2026-12-01-4): «red first» is checked only while the pull request is a draft (one opened ready, or a push that brings tests and code at once, shows only green); the «Review:» line is checked only for being there, not for what it says; the code the tests import runs in their process and could cheat. The review, whoever merges and the verification see the rest.

**Every claim of progress** («done», «passes», «fixed») comes with a tool's evidence: the tests' output, the commit, the link.

## Technical context
[Architecture, modules, tests, known debt.]
```
