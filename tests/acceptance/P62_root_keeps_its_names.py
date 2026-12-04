#!/usr/bin/env python3
"""P62 · The rest in English · scenario 3 (esencial): a root keeps its names.

Approved by Juanjo Jiménez-Alfaro on 2026-12-03: the reserved names, the keys a root reads and the files the templates
create in a root are byte-for-byte the same.

How: `P62_reference.json` (key "root") holds, from version-2-0-0 before P62 (commit 9fa7fca):
- every field of the Spanish pack `ES` of `lib/context_core/language.py` (reserved folders and files, sections, register
  fields, header keys, the words that decide what is restricted), and the codes of `PACKS`;
- the SHA-256 of each template file that lands in a root: the two of `skills/new/plantillas/` and, of
  `skills/development/plantillas/`, `configuracion.md`, `diseno.md`, `plan.md`, `arquitectura.md` and
  `seccion-desarrollo.md`;
- the fenced blocks of `skills/new/SKILL.md`, which the session writes into a root (`guia.md`, `base/contexto.md`,
  `base/sistemas.md`, an `area.md`, the first entry of `sesiones.md`).
The test loads `language.py` from the new plugin folder and compares the pack field by field; finds each template, by its
bytes, in the new templates folder of its skill (TEMPLATES below: the name inside may change), except that three of them
may cite the plugin's scripts by their new names and nothing else (SCRIPT_RENAMES, P79); and requires each old
fenced block to be, byte for byte, a fenced block of the new `skills/new/SKILL.md`.

Written with `python3 -I tests/acceptance/P62_root_keeps_its_names.py --write-reference` on the pre-P62 layout.

Usage, from the repository root: python3 -I tests/acceptance/P62_root_keeps_its_names.py (0 passes, 1 fails, 2 could not
be set up).
"""
import dataclasses, hashlib, importlib.util, json, pathlib, re, sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
REFERENCE = HERE / "P62_reference.json"
OLD_PLUGIN = REPO / "plugins" / "memoria"
NEW_PLUGIN = REPO / "plugins" / "decisionbits-local"
LANGUAGE = "lib/context_core/language.py"
# old template (path in the plugin) -> the folder of the new plugin where it must be found by its bytes
TEMPLATES = {
    "skills/new/plantillas/brief.md": "skills/new/templates",
    "skills/new/plantillas/comparativo.md": "skills/new/templates",
    "skills/development/plantillas/configuracion.md": "skills/development/templates",
    "skills/development/plantillas/diseno.md": "skills/development/templates",
    "skills/development/plantillas/plan.md": "skills/development/templates",
    "skills/development/plantillas/arquitectura.md": "skills/development/templates",
    "skills/development/plantillas/seccion-desarrollo.md": "skills/development/templates",
}
# P79 (decisionbits-product/plugin#2026-12-04): three of those templates cite the plugin's scripts by their names after
# P62. Each may differ from its pre-P62 bytes only by these replacements, old -> new; nothing else in it may change.
SCRIPT_RENAMES = {
    "skills/development/plantillas/configuracion.md": [("`auditoria.py`", "`audit.py`")],
    "skills/development/plantillas/arquitectura.md": [("`dibujos.py`", "`drawings.py`")],
    "skills/development/plantillas/seccion-desarrollo.md": [("`seguimiento.py`", "`follow_up.py`"),
                                                            ("`auditoria.py`", "`audit.py`")],
}
NEW_SKILL = "skills/new/SKILL.md"
FENCE = re.compile(r"^```[^\n]*\n(.*?)^```", re.M | re.S)


class SetUp(Exception):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def renamed_from(data, renames, digest):
    """True if `data` is the pre-P62 template of `digest` with every old name replaced by its new one, and nothing else."""
    text = data.decode("utf-8", errors="strict")
    for o, n in renames:
        if o in text or n not in text:
            return False
        text = text.replace(n, o)
    return sha(text.encode("utf-8")) == digest


def load_pack(plugin):
    f = plugin / LANGUAGE
    if not f.is_file():
        return None
    name = "p62_language_" + plugin.name.replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, str(f))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod          # dataclasses looks the module up while building the class
    spec.loader.exec_module(mod)
    return {"ES": json.loads(json.dumps(dataclasses.asdict(mod.ES), ensure_ascii=False)), "PACKS": sorted(mod.PACKS)}


def fenced(text):
    return FENCE.findall(text)


def write_reference():
    pack = load_pack(OLD_PLUGIN)
    if pack is None:
        raise SetUp(f"no {OLD_PLUGIN / LANGUAGE}")
    templates = {}
    for rel in TEMPLATES:
        f = OLD_PLUGIN / rel
        if not f.is_file():
            raise SetUp(f"no {f}")
        templates[rel] = sha(f.read_bytes())
    blocks = fenced((OLD_PLUGIN / NEW_SKILL).read_text(encoding="utf-8"))
    try:
        data = json.loads(REFERENCE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data["root"] = {"made_from": "version-2-0-0 at 9fa7fca, plugins/memoria", "pack": pack, "templates": templates,
                    "new_skill_blocks": blocks}
    REFERENCE.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote «root» in {REFERENCE.name}: {len(pack['ES'])} pack fields, {len(templates)} templates, {len(blocks)} blocks")


def reference():
    try:
        return json.loads(REFERENCE.read_text(encoding="utf-8"))["root"]
    except (OSError, ValueError, KeyError) as ex:
        raise SetUp(f"{REFERENCE.name} has no «root»: {ex}")


def same_pack(problems, ref):
    pack = load_pack(NEW_PLUGIN)
    if pack is None:
        problems.append(f"there is no {(NEW_PLUGIN / LANGUAGE).relative_to(REPO)} yet")
        return
    if pack["PACKS"] != ref["pack"]["PACKS"]:
        problems.append(f"the packs are {pack['PACKS']}, and before P62 {ref['pack']['PACKS']}")
    old, new = ref["pack"]["ES"], pack["ES"]
    for k in sorted(set(old) | set(new)):
        if k not in new:
            problems.append(f"ES.{k} is gone (it was {json.dumps(old[k], ensure_ascii=False)[:120]})")
        elif k not in old:
            problems.append(f"ES.{k} is new: {json.dumps(new[k], ensure_ascii=False)[:120]}")
        elif old[k] != new[k]:
            problems.append(f"ES.{k} changed: {json.dumps(old[k], ensure_ascii=False)[:120]} -> "
                            f"{json.dumps(new[k], ensure_ascii=False)[:120]}")


def same_templates(problems, ref):
    for rel, digest in sorted(ref["templates"].items()):
        folder = NEW_PLUGIN / TEMPLATES[rel]
        if not folder.is_dir():
            problems.append(f"{rel}: there is no {folder.relative_to(REPO)} yet")
            continue
        renames = SCRIPT_RENAMES.get(rel, [])
        found = [f for f in sorted(folder.rglob("*")) if f.is_file() and sha(f.read_bytes()) == digest]
        if renames:
            found = [f for f in sorted(folder.rglob("*")) if f.is_file() and renamed_from(f.read_bytes(), renames, digest)]
        if not found:
            what = "its bytes" if not renames else "its bytes with only " + ", ".join(f"{o} -> {n}" for o, n in renames)
            problems.append(f"{rel}: no file of {folder.relative_to(REPO)} has {what} (sha256 {digest[:12]}…)")


def same_blocks(problems, ref):
    f = NEW_PLUGIN / NEW_SKILL
    if not f.is_file():
        problems.append(f"there is no {f.relative_to(REPO)} yet")
        return
    now = fenced(f.read_text(encoding="utf-8"))
    for i, block in enumerate(ref["new_skill_blocks"], 1):
        if block not in now:
            first = block.strip().splitlines()[0] if block.strip() else ""
            problems.append(f"fenced block {i} of {NEW_SKILL} («{first[:60]}») is not, byte for byte, a block of the new one")


def keeps_its_names(problems):
    ref = reference()
    same_pack(problems, ref)
    same_templates(problems, ref)
    same_blocks(problems, ref)


CASES = [("A root keeps its names (esencial)", keeps_its_names)]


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
        for title, case in CASES:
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
