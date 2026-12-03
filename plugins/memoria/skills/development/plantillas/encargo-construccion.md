# Build brief

Written by the main session, the one that plans, when a phase is planned and the person accepts building it in separate sessions: one brief per session. Pieces go one after another by default; several sessions at once only when no two pieces touch the same file or contract and the time saved is more than writing the briefs and joining them. It goes as a note of the project (`taller/encargo-construccion-<phase>-<part>.md`), as a draft. Only the main session changes the plan and the decisions, and joins the pieces; the one that builds changes none of them. No field is left empty: what does not apply says «does not apply» and why.

# Build brief · [phase] · [part]

For a new session in **[building model]** with [the folder connected]. [If it can run at the same time as another: which one, and that they touch different files.] Decision: [identifier of the decision that planned the phase].

## What to read first
- [From the plan: the phase's «en llano» block and its pieces.]
- The repository's `CLAUDE.md` ([organisation/repository], connected with write access at opening).
- [Notes of the workshop the phase closes, only the part it touches.]

## Order
1. **Branch `[branch]`** from the version's branch, with its own draft pull request into it, so the same checks run and it is reviewed there.
2. **[Piece]**: [its scenarios and tests as its first commit, written by the `escenarios` subagent; then its code, which adds it to the list of active pieces]. [One piece per step, in the order they are built.] [Or: «technical piece, without scenarios».] [If the repository's control is from before the light path (no «ready_for_review» in its triggers), the scenarios go in their own «Escenarios · P..» pull request until the kit is updated.]
3. [Joining branches: which session joins which, and before what.]
4. [The review, the verification on the candidate by the verifying model with its result in the pull request, and who merges.]

## Files of this session
[The files and folders this session touches, and those it does not because they are another's. Two sessions at once never share a file.]

## Models
Builds: [the model chosen in the selector]. Reviews: the latest Opus. Verifies: a model that did not build (the latest Sonnet if Opus built, the latest Opus otherwise; without another, the same one in a clean context, said in its report), with the `verificador` subagent. Scenarios: the latest Opus. Consults: the latest Fable (the latest Opus if Fable built). The kit pins them (`plantillas/seccion-desarrollo.md`).

## Where to stop and ask [whoever accepts]
- [What goes outside the design or the plan.]
- [An approach that fails twice: propose moving the piece to the consultation model.]
- [A ceiling of size or calls, if there is one.]

## Hours
[Hours of session with AI per piece and in total.] Waits on [person]: [what waits on a person, apart].

## To start
[The sentence pasted in the new session, for example: «Retomamos [project]. Construye [phase] siguiendo taller/encargo-construccion-[phase]-[part].md».]
