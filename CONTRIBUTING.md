# Contributing

*Summary: issues are welcome. Pull requests are accepted for review only: the maintainer may reject them without explanation, and nobody else can write to `main`. Contributions are licensed under MIT. The TuOpinas name and logo are not licensed. Support: support@decisionbits.com and this repository's issues, with no commitment to a timeline.*

## Issues

They are welcome. Give the plugin's version (`plugins/decisionbits-local/.claude-plugin/plugin.json`), what you did, what you expected and what happened. Do not paste content of your organization's folder, nor e-mails, nor names of clients: if an example is needed, use an invented one. They are answered when possible, with no commitment to a timeline; for help, support@decisionbits.com works too.

## Pull requests

They are accepted for review, not for automatic merging.

- Juanjo Jiménez-Alfaro reviews them and may reject them without explaining why. That someone reviews a pull request does not oblige anyone to merge it.
- `main` is protected and nobody else has write permission: everything goes in by pull request, from a `version-X-Y-Z` branch or one of your fork. The pull request is opened as a draft from the first commit: a piece's tests go first and its code after them, and the kit's changes go with the code (`CLAUDE.md`, rule 1).
- Before opening it, run what in `tests/` touches what you change (with a Python 3.9 at hand, which `tests/test_compile.py` uses to check that the scripts run on each person's computer: `uv python install 3.9`) (`tests/session/`, `tests/board/`, `tests/hook/`, `tests/verify/`, and `tests/evals/test_checks.py` if you change one of the evals' checks, which costs no tokens), and `plugins/decisionbits-local/verify.sh` on a test root if you change the contract. The evals (`tests/evals/`) cost tokens and whoever publishes runs them.
- Before marking it ready for review, its review with the `review` skill: one reviewer looking for errors, or three if it touches something delicate or hard to reverse. The result goes on the «Review:» line of the description, with no report file. What blocks the objective is fixed on the same branch; the fixes are not reviewed again unless they change the mechanism.
- Do not touch `metodo.md` by hand: it is generated from the plugin with `build-method.sh`.
- One change per pull request, with the why in the description.

## License of what you contribute

By sending a pull request you accept that your contribution comes in under this repository's MIT license (`LICENSE`). The TuOpinas name and its logo are not part of that license and cannot be used to present an adaptation as if it were ours.
