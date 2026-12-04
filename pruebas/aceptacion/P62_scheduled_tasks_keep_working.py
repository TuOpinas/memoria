#!/usr/bin/env python3
"""P62 · The rest in English · scenario 5: the scheduled tasks keep working.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: a board task and a maintenance task saved with 2.0.0 cite only existing
files. For one saved before, the pull request says what happens; the brief chose «the old name stays readable for one
version and points to the new one»: `skills/session/mantenimiento.md` stays as a short file that points to
`maintenance.md`, and the board task's prompt cites only the skill `decisionbits-local:board-task`.

How:
- «Saved with 2.0.0»: the new `skills/session/maintenance-prompt.md` and `skills/board/task-prompt.md`. Every backticked
  name ending in .py, .sh, .md, .html or .json is a file of the plugin (a bare name, by its file name; a path, by the end of
  the path), and every `decisionbits-local:<skill>` is a skill of the plugin (`skills/<skill>/SKILL.md`), whose name in
  `.claude-plugin/plugin.json` is `decisionbits-local`. The board prompt names no file, and no skill but `board-task`.
- «Saved before»: the two pre-P62 prompts, as they are in version-2-0-0 at 9fa7fca, are data in P62_reference.json
  (key "old_prompts"): a task keeps the text it was saved with. Their skills exist; the maintenance one cites
  `mantenimiento.md`, and `skills/session/mantenimiento.md` exists, is short (at most 15 lines) and names `maintenance.md`,
  which exists beside it.

Usage, from the repository root: python3 -I pruebas/aceptacion/P62_scheduled_tasks_keep_working.py (0 passes, 1 fails,
2 could not be set up). `--write-reference` stores the pre-P62 prompts.
"""
import json, pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
OLD = REPO / "plugins" / "memoria"
NEW = REPO / "plugins" / "decisionbits-local"
OLD_PROMPTS = {"maintenance": "skills/session/mantenimiento-prompt.md", "board": "skills/board/tarea-prompt.md"}
NEW_PROMPTS = {"maintenance": "skills/session/maintenance-prompt.md", "board": "skills/board/task-prompt.md"}
POINTER, ANNEX = "skills/session/mantenimiento.md", "skills/session/maintenance.md"
FILE = re.compile(r"`([^`\n]*?\.(?:py|sh|md|html|json))`")
SKILL = re.compile(r"decisionbits-local:([a-z][a-z0-9-]*)")


class SetUp(Exception):
    pass


def write_reference():
    data = {}
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    prompts = {}
    for k, rel in OLD_PROMPTS.items():
        f = OLD / rel
        if not f.is_file():
            raise SetUp(f"no {f}")
        prompts[k] = f.read_text(encoding="utf-8")
    data["old_prompts"] = {"made_from": "version-2-0-0 at 9fa7fca", "texts": prompts}
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «old_prompts» in {REFERENCE.name}")


def old_prompts():
    try:
        return json.loads(REFERENCE.read_text(encoding="utf-8"))["old_prompts"]["texts"]
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «old_prompts»: {ex}")


def plugin_files():
    return [f.relative_to(NEW).as_posix() for f in NEW.rglob("*") if f.is_file()]


def resolves(name, files):
    tail = "/".join(p for p in name.split("/") if p not in ("", ".", ".."))
    return any(f == tail or f.endswith("/" + tail) for f in files)


def plugin_name():
    try:
        return json.loads((NEW / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("name")
    except (OSError, ValueError):
        return None


def check_prompt(problems, what, text, files):
    for name in FILE.findall(text):
        if not resolves(name, files):
            problems.append(f"{what} cites `{name}`, which is no file of the plugin")
    for skill in SKILL.findall(text):
        if not (NEW / "skills" / skill / "SKILL.md").is_file():
            problems.append(f"{what} loads `decisionbits-local:{skill}`, and there is no skills/{skill}/SKILL.md")
    return set(FILE.findall(text)), set(SKILL.findall(text))


def tasks_keep_working(problems):
    old = old_prompts()
    if not NEW.is_dir():
        problems.append(f"the new layout is not there yet: there is no {NEW.relative_to(REPO)}")
        return
    files = plugin_files()
    if plugin_name() != "decisionbits-local":
        problems.append(f"the plugin's name in .claude-plugin/plugin.json is {plugin_name()!r}, so "
                        "`decisionbits-local:<skill>` would not load")
    # saved with 2.0.0
    for k, rel in NEW_PROMPTS.items():
        f = NEW / rel
        if not f.is_file():
            problems.append(f"there is no {f.relative_to(REPO)} yet")
            continue
        names, skills = check_prompt(problems, rel, f.read_text(encoding="utf-8"), files)
        if k == "board":
            if names:
                problems.append(f"{rel} names files ({sorted(names)}); it must cite only `decisionbits-local:board-task`")
            if skills != {"board-task"}:
                problems.append(f"{rel} loads {sorted(skills)}; it must load only `decisionbits-local:board-task`")
        if k == "maintenance" and not skills:
            problems.append(f"{rel} loads no skill of decisionbits-local")
    # saved before 2.0.0
    for k, text in old.items():
        check_prompt(problems, f"the {k} prompt saved before P62", text, files)
    if "mantenimiento.md" not in old["maintenance"]:
        raise SetUp("the stored pre-P62 maintenance prompt does not cite mantenimiento.md: the reference is not the one this test expects")
    pointer = NEW / POINTER
    if not pointer.is_file():
        problems.append(f"{POINTER} is gone: a maintenance task saved before 2.0.0 follows «su anexo `mantenimiento.md`»")
    else:
        text = pointer.read_text(encoding="utf-8")
        if "maintenance.md" not in text:
            problems.append(f"{POINTER} does not name maintenance.md")
        if len(text.splitlines()) > 15:
            problems.append(f"{POINTER} has {len(text.splitlines())} lines: it should be a short pointer to maintenance.md")
    if not (NEW / ANNEX).is_file():
        problems.append(f"there is no {ANNEX}, the annex the pointer and the new prompt lead to")


def main():
    if "--write-reference" in sys.argv[1:]:
        try:
            write_reference()
        except SetUp as ex:
            print(f"Could not write the reference: {ex}")
            return 2
        return 0
    failures = 0
    try:
        for title, case in [("The scheduled tasks keep working", tasks_keep_working)]:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems:
                print("      " + x)
            failures += bool(problems)
    except SetUp as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
