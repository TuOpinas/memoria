#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-30, in the plan).

- One address in one place. Dado the repository in the plugin's `plugin.json`; Cuando the tests run; Entonces the
  address `verify.sh` compares with is the same, so moving the repository again changes both or fails

By the brief's contract (field 3): plugins/decisionbits-local/verify.sh has exactly one line
«REPO_PLUGIN = "<owner>/<repository>"», and its value equals, case-insensitive, the end of the path of "repository" of
plugins/decisionbits-local/.claude-plugin/plugin.json («https://github.com/<owner>/<repository>»). Of verify.sh only
that line is looked for. How the scenario is read is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P49_one_address.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (only Informe, Montaje and principal)

ROOT = pathlib.Path(__file__).resolve().parents[2]
VERIFY = ROOT / "plugins" / "decisionbits-local" / "verify.sh"
PLUGIN_JSON = ROOT / "plugins" / "decisionbits-local" / ".claude-plugin" / "plugin.json"
LINE = re.compile(r'^\s*REPO_PLUGIN = "([^"/\s]+/[^"/\s]+)"\s*(#.*)?$')


def repository():
    """«owner/repository» of plugin.json's "repository"; if it cannot be read, the test is not set up."""
    if not PLUGIN_JSON.is_file():
        raise flow.Montaje(f"{PLUGIN_JSON.relative_to(ROOT)} is not there")
    url = json.loads(PLUGIN_JSON.read_text(encoding="utf-8")).get("repository")
    m = re.match(r"^https://github\.com/([^/\s]+/[^/\s]+?)/?$", url or "")
    if not m:
        raise flow.Montaje(f"plugin.json's «repository» is not https://github.com/<owner>/<repository>: {url!r}")
    return m.group(1)


def scenarios(inf):
    # 4 · Exactly one line REPO_PLUGIN = "<owner>/<repository>" in verify.sh, with the value of plugin.json's
    #     repository, case-insensitive
    problems = []
    expected = repository()
    if not VERIFY.is_file():
        problems.append(f"{VERIFY.relative_to(ROOT)} is not there")
    else:
        lines = VERIFY.read_text(encoding="utf-8").splitlines()
        naming = [l for l in lines if "REPO_PLUGIN" in l]
        assigning = [m.group(1) for l in lines for m in [LINE.match(l)] if m]
        if not assigning:
            problems.append("verify.sh has no line «REPO_PLUGIN = \"<owner>/<repository>\"»"
                            + (f" (those that name REPO_PLUGIN: {' | '.join(l.strip()[:80] for l in naming)})"
                               if naming else ""))
        elif len(assigning) > 1:
            problems.append(f"verify.sh has {len(assigning)} lines «REPO_PLUGIN = …», not one: {', '.join(assigning)}")
        else:
            if assigning[0].lower() != expected.lower():
                problems.append(f"verify.sh's REPO_PLUGIN is «{assigning[0]}» and plugin.json's repository is "
                                f"«{expected}»")
    inf.escenario("One address in one place", problems)


if __name__ == "__main__":
    flow.principal("P49", scenarios)
