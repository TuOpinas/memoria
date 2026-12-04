#!/usr/bin/env python3
"""P62 · The rest in English · scenario 1 (esencial): behavior does not move.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: given version-2-0-0 before P62 and the branch after it, every active
piece's tests, the whole suite of «Cómo se prueba» and the evals' checks pass; no test changes beyond names, paths and
expected texts that the pass translated; the pull request lists each changed expected text.

What this test runs, from the repository root (it is heavy: about 100 seconds for the pieces and 90 for the job «session»
on 2026-12-04, under the runner's limit of 5 minutes per file):
1. every piece of `.github/active-pieces.txt` except P62, with the runner at its new path:
   `python3 -I tests/acceptance/run.py <pieces>`, which must exit with 0;
2. the suite of `.github/workflows/tests.yml` (`pruebas.yml` until P80), read from the file itself: the `run:` steps of its job «session», in
   order (its job «board», the browser walk of the board, runs in tests.yml on the same pull request and is left to it,
   so this file stays under the runner's limit of 5 minutes), each with bash -e from the repository root and `RUNNER_TEMP` set to a temporary folder, with the
   Python of the PATH only (CI runs them with 3.9, 3.10 and the current one). Left out: the job «secretos» (it installs
   detect-secrets from the network; CI runs it), the job «aviso», and the lines that install (`pip install`,
   `npm install`, `playwright install`: what they install is used if it is already there). Without Node and Playwright on
   the machine, the line that checks Playwright loads is left out too, and `probar.sh` skips the browser walk and says so;
   in CI both are there.
What it does not check: that no test changed beyond names, paths and translated texts (that is for the review and the pull
request, which lists each changed expected text), and the evals' checks (`tests/evals/`, which cost tokens and run with the
`evals` label before the yes).

Usage, from the repository root: python3 -I tests/acceptance/P62_behavior_does_not_move.py (0 passes, 1 fails).
"""
import os, pathlib, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
ACTIVE = REPO / ".github" / "active-pieces.txt"
RUNNER = REPO / "tests" / "acceptance" / "run.py"
WORKFLOW = REPO / ".github" / "workflows" / "tests.yml"
JOBS = ("session",)   # «board» (the browser walk, about 2 minutes) is left to tests.yml, which runs it on this pull request: with it this file passes the runner's 5 minutes
SKIP_LINE = re.compile(r"\b(pip install|npm install|playwright\"? install|/playwright\" install)")


def steps(text):
    """The run: blocks of the jobs in JOBS, in order, as (job, step name, script). A small reader of this workflow's
    shape: «jobs:», a job at two spaces, «- name:» and «run: |» or «run: <command>» under it."""
    out, job, name, in_jobs = [], None, "", False
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if re.match(r"^jobs:\s*$", line):
            in_jobs = True
        elif in_jobs and re.match(r"^  ([\w-]+):\s*$", line):
            job = re.match(r"^  ([\w-]+):", line).group(1)
        m_name = re.match(r"^\s*- name:\s*(.*)$", line)
        if m_name:
            name = m_name.group(1).strip()
        m = re.match(r"^(\s*)(?:- )?run:\s*(.*)$", line)
        if m and in_jobs and job in JOBS:
            indent, rest = len(m.group(1)), m.group(2)
            if rest.startswith("|") or rest.startswith(">"):
                block = []
                i += 1
                while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > indent):
                    block.append(lines[i])
                    i += 1
                pad = min((len(l) - len(l.lstrip()) for l in block if l.strip()), default=0)
                out.append((job, name, "\n".join(l[pad:] for l in block)))
                name = ""
                continue
            out.append((job, name, rest))
            name = ""
        i += 1
    return out


def tail(text, n=25):
    return "\n".join("        " + l for l in text.strip().splitlines()[-n:])


def behavior_does_not_move(problems):
    gone = [str(f.relative_to(REPO)) for f in (ACTIVE, RUNNER, WORKFLOW) if not f.is_file()]
    if gone:
        problems.append("the new layout is not there yet: " + ", ".join(gone))
        return
    pieces = [l.strip() for l in ACTIVE.read_text(encoding="utf-8").splitlines()
              if l.strip() and not l.lstrip().startswith("#") and l.strip().upper() != "P62"]
    t0 = time.time()
    r = subprocess.run([sys.executable, "-I", str(RUNNER), *pieces], cwd=str(REPO), stdin=subprocess.DEVNULL,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    print(f"      ({len(pieces)} active pieces in {time.time() - t0:.0f} s: «{r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''}»)")
    if r.returncode != 0:
        problems.append(f"the active pieces' tests exit with {r.returncode}:\n" + tail(r.stdout))
    found = steps(WORKFLOW.read_text(encoding="utf-8"))
    if not found:
        problems.append(f"no run: step found in the jobs {JOBS} of {WORKFLOW.relative_to(REPO)}")
    playwright = subprocess.run(["node", "-e", "require('playwright')"], stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL).returncode == 0 if shutil.which("node") else False
    if not playwright:
        print("      (no Node with Playwright here: the suite's check that it loads is left out, and probar.sh skips the "
              "browser walk, as it says)")
    with tempfile.TemporaryDirectory(prefix="aceptacion-p62-suite-") as tmp:
        env = dict(os.environ, RUNNER_TEMP=tmp, GITHUB_ENV=os.path.join(tmp, "github-env"))
        for job, name, script in found:
            kept = "\n".join(l for l in script.splitlines() if not SKIP_LINE.search(l)
                             and (playwright or "require('playwright')" not in l))
            if not kept.strip():
                continue
            t0 = time.time()
            r = subprocess.run(["bash", "-e", "-c", kept], cwd=str(REPO), stdin=subprocess.DEVNULL, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            print(f"      ({job} · {name or '(no name)'}: exit {r.returncode} in {time.time() - t0:.0f} s)")
            if r.returncode != 0:
                problems.append(f"the suite's step «{name}» of the job «{job}» exits with {r.returncode}:\n" + tail(r.stdout))


def main():
    problems = []
    behavior_does_not_move(problems)
    title = "Behavior does not move (esencial)"
    print(("PASA  " if not problems else "FALLA ") + title)
    for x in problems:
        print("      " + x)
    print("RESULTADO: " + ("pasa" if not problems else "falla"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
