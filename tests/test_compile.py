#!/usr/bin/env python3
"""The plugin's scripts compile with the oldest Python at hand (1.23.1).

Each person's computer runs whatever Python it has: 3.10 in the app's console, the stock one on a Mac may be 3.9. A
script that only compiles with 3.12 or later (for example, a backslash inside the braces of an f-string) leaves that
organization unable to close a session, and the tests, which run with the container's new Python, do not see it. This
script compiles each .py of the plugin with every python3.9, 3.10 and 3.11 it finds; if there is none, it says so and
does not fail.

Usage: python3 tests/test_compile.py
"""
import pathlib, shutil, subprocess, sys

PLUGIN = pathlib.Path(__file__).resolve().parents[1] / "plugins" / "decisionbits-local"
COMPILE = """import sys, re
f = sys.argv[1]
src = open(f, encoding="utf-8").read()
if f.endswith(".sh"):   # the Python verify.sh carries inside, between «<<'PY'» and «PY»
    m = re.search(r"<<'PY'\\n(.*?)\\nPY\\n", src, re.S)
    src = m.group(1) if m else ""
compile(src, f, "exec")
"""
files = sorted(PLUGIN.rglob("*.py")) + [PLUGIN / "verify.sh"]
FAILURES_X = 0
# the scripts run as «./script» keep their execute permission (1.25.2 lost release.sh's when the repository moved through
# a folder that does not keep permissions; the tests called it with bash and did not see it)
import os
for rel in ("release.sh", "verify.sh", "build-method.sh"):
    x = os.access(PLUGIN / rel, os.X_OK)
    print(("  bien  " if x else "  FALLA ") + f"{rel} can be executed")
    FAILURES_X += 0 if x else 1
old = [v for v in ("python3.9", "python3.10", "python3.11") if shutil.which(v)]
if not old:
    print("  aviso  there is no python3.9, 3.10 or 3.11 on this machine: it was not checked that the scripts compile with an old Python"
          " (install them with «uv python install 3.9 3.10»)")
    sys.exit(1 if FAILURES_X else 0)
failures = FAILURES_X
for py in old:
    bad = 0
    for f in files:
        r = subprocess.run([py, "-c", COMPILE, str(f)], capture_output=True, text=True)
        if r.returncode:
            bad += 1
            print(f"  FALLA {f.relative_to(PLUGIN)} does not compile with {py}: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''}")
    print(f"  bien  {len(files)} scripts compile with {py}" if not bad else f"  ({py}: {bad} do not compile)")
    failures += bad
print("\nAll good." if not failures else f"\n{failures} failure(s).")
sys.exit(1 if failures else 0)
