#!/usr/bin/env python3
"""P49 · The connection recipe with the plugin's address (scenarios approved: Juanjo Jiménez-Alfaro, 2026-11-30, in the plan).

- The old address is said. Dado a root whose «Cómo conectarte» in `guia.md` gives `TuOpinas/memoria` after «Escribe
  exactamente:» and after `/plugin marketplace add`; Cuando `verify.sh` runs; Entonces one finding on `guia.md` says
  that «Cómo conectarte» installs from `TuOpinas/memoria` and that the plugin's repository is `decisionbits/plugins`
- The current address says nothing. Dado a «Cómo conectarte» that gives `decisionbits/plugins`, in any case
  (`Decisionbits/Plugins`); Cuando `verify.sh` runs; Entonces there is no finding about the recipe
- Without a recipe, nothing new. Dado a `guia.md` without «Cómo conectarte», or with one that names no address; Cuando
  `verify.sh` runs; Entonces there is no finding about the recipe

By the brief's contract (field 3): the sample root tests/board/root/ is copied to a temporary directory, each case's
«## Cómo conectarte» section is put in its guia.md (before «## Versión del método» if there is one, or at the end) and
«bash plugins/decisionbits-local/verify.sh <copy>» is run, which exits with 0 or 1 (the sample carries other findings).
Each finding is a line «  <class>  <path>  (<detail>)». P49's is the line whose class contains «Cómo conectarte», with
path guia.md and whose text contains the old address and the plugin's, case-insensitive. «No finding about the recipe»
means no line of the output contains «Cómo conectarte». How each scenario is read is in RESUMEN.md.
Usage, from the repository's root: python3 -I tests/acceptance/P49_old_address.py (0 passes, 1 fails, 2 not set up).
"""
import json, pathlib, re, shutil, subprocess, sys

sys.dont_write_bytecode = True   # leaves no __pycache__ in the folder
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import flow  # noqa: E402  (only Informe, Montaje, principal and the temporary folder)

ROOT = pathlib.Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "tests" / "board" / "root"
VERIFY = ROOT / "plugins" / "decisionbits-local" / "verify.sh"
CLASS = "Cómo conectarte"
OLD = "TuOpinas/memoria"
PLUGIN_JSON = ROOT / "plugins" / "decisionbits-local" / ".claude-plugin" / "plugin.json"


def repository():
    """«owner/repository» of plugin.json's "repository": the plugin's address comes from there, not from this test."""
    if not PLUGIN_JSON.is_file():
        raise flow.Montaje(f"{PLUGIN_JSON.relative_to(ROOT)} is not there")
    url = json.loads(PLUGIN_JSON.read_text(encoding="utf-8")).get("repository")
    m = re.match(r"^https://github\.com/([^/\s]+/[^/\s]+?)/?$", url or "")
    if not m:
        raise flow.Montaje(f"plugin.json's «repository» is not https://github.com/<owner>/<repository>: {url!r}")
    return m.group(1)


PLUGIN = repository()


def recipe(step3, marketplace):
    """The section with the shape of the recipe the skill new writes (field 5 of the brief)."""
    return ("## Cómo conectarte\n\n"
            "1. Abre Claude Code en la carpeta de la organización.\n"
            "2. Añade el marketplace del plugin.\n"
            f"3. Escribe exactamente: `{step3}`\n\n"
            f"    /plugin marketplace add {marketplace}\n"
            "    /plugin install memoria@memoria-marketplace\n")


NO_ADDRESS = ("## Cómo conectarte\n\n"
              "Pide a quien administra la carpeta que te dé acceso y que te diga cómo instalar el plugin.\n")


def verify(section):
    """Copies the sample, puts the section in its guia.md (None: no section) and runs verify.sh. Returns (rc, output)."""
    if not SAMPLE.is_dir() or not (SAMPLE / "guia.md").is_file():
        raise flow.Montaje(f"the sample root {SAMPLE.relative_to(ROOT)} with its guia.md is not there")
    if not shutil.which("bash"):
        raise flow.Montaje("there is no bash")
    copy = flow._tmp("raiz", carpeta=True) / "raiz"
    shutil.copytree(SAMPLE, copy)
    guide = copy / "guia.md"
    text = guide.read_text(encoding="utf-8")
    if re.search(r"^##\s+Cómo conectarte", text, re.M):
        raise flow.Montaje("the sample's guia.md already carries «## Cómo conectarte»: these tests put their own")
    if section is not None:
        m = re.search(r"^## Versión del método", text, re.M)
        if m:
            text = text[:m.start()] + section + "\n" + text[m.start():]
        else:
            text = text.rstrip("\n") + "\n\n" + section
        guide.write_text(text, encoding="utf-8")
    r = subprocess.run(["bash", str(VERIFY), str(copy)], cwd=ROOT, capture_output=True, text=True,
                       errors="replace", stdin=subprocess.DEVNULL, timeout=240)
    return r.returncode, r.stdout + r.stderr


def about_the_recipe(output):
    return [l for l in output.splitlines() if CLASS in l]


def recipe_findings(output):
    """The finding lines («  <class>  <path>  (<detail>)») that name the recipe, before the first «Nota:»."""
    before = output.split("\nNota:", 1)[0]
    return [l for l in before.splitlines() if l.startswith("  ") and CLASS in l]


def exits_well(problems, what, rc, output):
    if rc not in (0, 1):
        last = " | ".join(l.strip() for l in output.splitlines() if l.strip())[-300:]
        problems.append(f"{what}: verify.sh exited with {rc}, not with 0 or 1 ({last})")
        return False
    if "Traceback" in output or not ("findings:" in output or "meets the contract" in output):
        last = " | ".join(l.strip() for l in output.splitlines() if l.strip())[-300:]
        problems.append(f"{what}: verify.sh did not finish its check ({last})")
        return False
    return True


def no_finding(problems, what, section):
    rc, output = verify(section)
    if exits_well(problems, what, rc, output):
        for l in about_the_recipe(output):
            problems.append(f"{what}: there is a line about the recipe: {l.strip()[:200]}")


def with_finding(problems, what, section, old):
    """Exactly one «Cómo conectarte» finding on guia.md, which names the old address and the plugin's."""
    rc, output = verify(section)
    if not exits_well(problems, what, rc, output):
        return
    lines = recipe_findings(output)
    if not lines:
        problems.append(f"{what}: no line of verify.sh's output contains «{CLASS}»")
        return
    if len(lines) > 1:
        problems.append(f"{what}: {len(lines)} lines contain «{CLASS}», not one: "
                        + " | ".join(l.strip()[:120] for l in lines))
    l = lines[0]
    parts = re.split(r"\s{2,}", l.strip(), maxsplit=2)
    if len(parts) < 2 or CLASS not in parts[0]:
        problems.append(f"{what}: the line is not a finding «  <class>  <path>  (<detail>)» with «{CLASS}» in the "
                        f"class: {l.strip()[:200]}")
        return
    if parts[1] != "guia.md":
        problems.append(f"{what}: the finding is about «{parts[1]}», not about guia.md: {l.strip()[:200]}")
    for d in (old, PLUGIN):
        if d.lower() not in l.lower():
            problems.append(f"{what}: the finding does not say «{d}»: {l.strip()[:200]}")


def scenarios(inf):
    # 1 · TuOpinas/memoria after «Escribe exactamente:» and after «/plugin marketplace add»: one finding on guia.md that
    #     says the two addresses
    problems = []
    with_finding(problems, "with TuOpinas/memoria in both places", recipe(OLD, OLD), OLD)
    inf.escenario("The old address is said", problems)

    # 2 · decisionbits/plugins, and Decisionbits/Plugins: no finding about the recipe. Added: with the old one, the
    #     finding comes out (without this the row would pass today, when there is no finding about the recipe with any
    #     address)
    problems = []
    no_finding(problems, "with decisionbits/plugins", recipe(PLUGIN, PLUGIN))
    no_finding(problems, "with Decisionbits/Plugins", recipe("Decisionbits/Plugins", "Decisionbits/Plugins"))
    with_finding(problems, "control: with TuOpinas/memoria", recipe(OLD, OLD), OLD)
    inf.escenario("The current address says nothing", problems)

    # 3 · guia.md without «Cómo conectarte», and with the section with no address: no finding about the recipe. Added:
    #     the same control as in 2
    problems = []
    no_finding(problems, "without «Cómo conectarte»", None)
    no_finding(problems, "with «Cómo conectarte» with no address", NO_ADDRESS)
    with_finding(problems, "control: with TuOpinas/memoria", recipe(OLD, OLD), OLD)
    inf.escenario("Without a recipe, nothing new", problems)


if __name__ == "__main__":
    flow.principal("P49", scenarios)
