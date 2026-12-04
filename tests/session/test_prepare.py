#!/usr/bin/env python3
"""Tests prepare.py, which builds the call that brings the plugin's scripts to the computer, without network.

Use: python3 tests/session/test_prepare.py
"""
import os, pathlib, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
PLUGIN = HERE.parent.parent / "plugins" / "decisionbits-local"
PREP = PLUGIN / "prepare.py"
failures = 0


def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t)
    failures += 0 if c else 1


def prep(*a):
    r = subprocess.run([sys.executable, str(PREP), *a], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


print("prepare.py")
c, o, _ = prep("$HOME/memoria", "skills/session/open.py")
lines = dict(l.split(" ", 1) for l in o.strip().split("\n"))
ok(c == 0 and set(lines) == {"VERSION", "METHOD", "DOWNLOAD", "RETRY"}, "prints VERSION, METHOD, DOWNLOAD and RETRY (without METODO_DESCARGA since 1.25.1: the method is written with device_commit_files)")
ok('mkdir -p "$HOME/memoria"' in lines["DOWNLOAD"], "leaves $HOME unexpanded, in double quotes, so it expands on the computer")
ok("/v" + lines["VERSION"] + "/plugins/decisionbits-local/skills/session/open.py" in lines["DOWNLOAD"] and "/main/plugins/decisionbits-local/" in lines["RETRY"], "DOWNLOAD goes to the version's tag and RETRY to main")
# compressed (review of 1.25.2, finding 4): raw.githubusercontent.com serves gzip, and each script carries context_core
ok(all(l.count("curl -sfL --compressed ") == l.count("curl ") for l in (lines["DOWNLOAD"], lines["RETRY"])), "each download asks for the file compressed (curl --compressed)")
ok(lines["METHOD"] == (PLUGIN / "metodo.md").read_text(encoding="utf-8").split("\n")[0], "METHOD is the first line of the plugin's metodo.md")

tmp = pathlib.Path(tempfile.mkdtemp())
d = tmp / "destino"
c, o, _ = prep(str(d), "skills/session/open.py")
cmd = o.split("DOWNLOAD ", 1)[1].split("\n")[0]
d.mkdir()
shutil.copy(PLUGIN / "skills/session/open.py", d / "open.py")
shutil.copytree(PLUGIN / "lib" / "context_core", d / "context_core", ignore=shutil.ignore_patterns("__pycache__"))
# without network: curl points to a site that does not answer; if the file already matches, it is not called
env = dict(os.environ, PATH=str(tmp / "bin") + os.pathsep + os.environ["PATH"])
(tmp / "bin").mkdir()
(tmp / "bin" / "curl").write_text("#!/bin/sh\necho llamado >> \"%s\"\nexit 22\n" % (tmp / "curl.log"))
(tmp / "bin" / "curl").chmod(0o755)
r = subprocess.run(["bash", "-c", cmd + " && echo CORRE"], capture_output=True, text=True, env=env)
ok(r.returncode == 0 and "CORRE" in r.stdout and not (tmp / "curl.log").exists(), "a file already there with its fingerprint is not fetched again and what follows runs")
(d / "open.py").write_text("otro contenido\n")
r = subprocess.run(["bash", "-c", cmd + " && echo CORRE"], capture_output=True, text=True, env=env)
ok(r.returncode != 0 and "CORRE" not in r.stdout and (tmp / "curl.log").exists(), "a file that does not match is fetched and, if that fails, what follows does not run")
c, _, e = prep(str(d), "../memoria/prepare.py")
ok(c != 0, "rejects a path with ..")
c, _, e = prep(str(d), "skills/board/view.html", "skills/no-existe.py")
ok(c != 0, "rejects a path that is not in the plugin")
shutil.rmtree(tmp, ignore_errors=True)
print("\nAll good." if not failures else f"\n{failures} failures.")
sys.exit(1 if failures else 0)
