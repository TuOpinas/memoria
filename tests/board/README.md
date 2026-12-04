# The board's tests

`test.sh` checks the board against `root/`, an invented organization that gathers the hard cases: a restricted area, a project declared restricted and another that only mentions something restricted, a `restringido/` folder, dates that are deadlines and dates that are not, a quarterly review, a deliverable whose base is newer than itself, an old draft, a decision waiting for confirmation, another that affects another project, and an archived area, with all its projects closed.

First it generates the data in public and complete mode and checks that nothing leaks and that the deadlines, the deliverables and the decisions are read right. Then, if there is Node with Playwright, it walks the page in light, dark and mobile, opens each window and fails if the page gives any error; the screenshots stay in the output folder.

It is run before publishing any change to the board. It is not part of what is installed: the plugin is `plugins/decisionbits-local/`.
