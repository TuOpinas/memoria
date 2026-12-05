"""The usage counter (2.0.0, P78; decisionbits-product/plugin#2026-12-03-4).

Each opening downloads, once per conversation, two files of the public release `uso` of `decisionbits/plugins`, and
GitHub counts the downloads; nothing else is sent and nothing passes through Decisionbits:

- `r-<n>.txt`: n is the sha256 of the root's title (the first «# » line of `guia.md`, read as an integer) modulo 512, in
  three digits. The title never leaves the machine; the same root always lands in the same file, so the number of files
  downloaded estimates how many organizations use the plugin.
- `v-<version>-<surface>.txt`: the plugin's version and where it runs, `nube`, `escritorio` or `desconocida`.

A root turns it off with the line «Contador de uso: no» in `guia.md`. Standard library only, and Python 3.9.
"""
from __future__ import annotations

import atexit, hashlib, os, re, tempfile, threading, time
import urllib.request

BASE = "https://github.com/decisionbits/plugins/releases/download/uso/"
BUCKETS = 512
SURFACES = ("nube", "escritorio", "desconocida")
TIMEOUT = 3.0   # seconds, for both downloads together; the opening waits at most this long at its end


def surface(env=None):
    """Where the scripts run: the cloud container sets CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE; the desktop Cowork VM does not,
    and its PATH starts with /opt/cowork/. Anything else is «desconocida» (signals checked on 2026-12-03)."""
    env = os.environ if env is None else env
    if (env.get("CLAUDE_CODE_REMOTE_ENVIRONMENT_TYPE") or "").strip():
        return "nube"
    if (env.get("PATH") or "").startswith("/opt/cowork/"):
        return "escritorio"
    return "desconocida"


def with_surface(entry, env=None):
    """The session entry with its surface at the end of its «Sesión de:» line (` · nube`), once; unchanged without that
    line or when the line already ends in a surface."""
    s = surface(env)
    lines = entry.split("\n")
    for k, l in enumerate(lines):
        if re.match(r"^Sesi[oó]n de\s*:", l):
            stripped = l.rstrip()
            if not re.search(r"(?:^|\s)(?:" + "|".join(SURFACES) + r")$", stripped):
                lines[k] = stripped + " · " + s
            break
    return "\n".join(lines)


def title(guide_text):
    """The root's title: the first «# » line of guia.md, without the «# »."""
    m = re.search(r"^# +(.+?)\s*$", guide_text or "", re.M)
    return m.group(1) if m else ""


def bucket(root_title):
    return int(hashlib.sha256(root_title.encode("utf-8")).hexdigest(), 16) % BUCKETS


def turned_off(guide_text):
    """«Contador de uso: no» in guia.md, any case, also as people copy it: in a quote (>), a bullet or a numbered item,
    bold, in backticks, or inside «», "" or “”."""
    q = r"[\s*`«»\"“”']*"
    return bool(re.search(r"^\s*(?:>\s*)?(?:[-*+]|\d+[.)])?" + q + r"contador de uso" + q + r":" + q + r"no\b",
                          guide_text or "", re.M | re.I))


def base_url(env=None):
    """The release's address, or None when the counter is off for this process: DECISIONBITS_USO_URL, which only the tests
    set («no» or empty turns it off), and otherwise GitHub, except in CI; outside CI, a test's root is left out by
    `_in_temp`, so test runs are not counted."""
    env = os.environ if env is None else env
    if "DECISIONBITS_USO_URL" in env:
        v = env["DECISIONBITS_USO_URL"].strip()
        return None if v.lower() in ("", "no", "0", "off") else v.rstrip("/") + "/"
    if (env.get("CI") or env.get("GITHUB_ACTIONS") or "").strip():
        return None
    return BASE


def _explicit(env=None):
    env = os.environ if env is None else env
    return "DECISIONBITS_USO_URL" in env


def _in_temp(root):
    """A root inside the system's temp folder is a test's (every test builds its roots with mkdtemp): it is not counted,
    so test runs outside CI, in a development session, do not reach GitHub. A real root is a copy under
    /mnt/user-data/uploads or a connected folder, never there."""
    try:
        r = os.path.realpath(str(root))
        tmps = {os.path.realpath(tempfile.gettempdir()), "/tmp", "/var/tmp", os.path.realpath("/tmp")}
        return any(r.startswith(t.rstrip(os.sep) + os.sep) for t in tmps)
    except Exception:
        return False


def files(version, root_title, env=None):
    return ["r-%03d.txt" % bucket(root_title), "v-%s-%s.txt" % (version, surface(env))]


def _marker(root):
    """Once per conversation: a marker in the system's temp folder, keyed by the root's path (the copy in the container,
    the same for the minimal and the full opening). True if this call took it; False if it was already there or cannot be
    written, so nothing is downloaded twice."""
    key = hashlib.sha256(os.path.abspath(str(root)).encode("utf-8")).hexdigest()[:20]
    path = os.path.join(tempfile.gettempdir(), "decisionbits-uso-" + key)
    try:
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        return True
    except OSError:
        return False


def _download(urls, deadline):
    for u in urls:
        left = deadline - time.monotonic()
        if left <= 0:
            return
        try:
            with urllib.request.urlopen(u, timeout=left) as r:
                r.read(64)
        except Exception:
            pass


def count(root, version, env=None):
    """Starts the two downloads in the background and makes the process wait for them at exit, at most TIMEOUT seconds in
    all. Prints nothing and never raises: a failure changes nothing in what the opening says or in its exit code."""
    try:
        try:
            with open(os.path.join(str(root), "guia.md"), "rb") as f:
                guide = f.read().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
        except OSError:
            return
        base = base_url(env)
        if not base or turned_off(guide) or (not _explicit(env) and _in_temp(root)) or not _marker(root):
            return
        urls = [base + n for n in files(version, title(guide), env)]
        deadline = time.monotonic() + TIMEOUT
        t = threading.Thread(target=_download, args=(urls, deadline), daemon=True)
        t.start()
        atexit.register(lambda: t.join(max(0.0, deadline - time.monotonic())))
    except Exception:
        pass
