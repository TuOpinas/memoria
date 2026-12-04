#!/usr/bin/env python3
"""P64 · Fewer skills (the piece's scenarios, from P64's brief and from row S6 of the simplification review).

- Four skills leave. Dado the plugin, Entonces `skills/migrar/`, `skills/entregable/`, `skills/revisar/` and
  `skills/donde-va/` no longer exist.
- Their instructions live once, as annexes. Dado `new` and `conventions`, Entonces `new/adopt.md` holds the adoption of
  a folder, and `conventions/deliverable.md`, `conventions/publish.md` and `conventions/placing.md` hold writing a
  deliverable, reviewing and publishing it, and placing what arrives; each skill's SKILL.md names its annexes.
- What people say still starts them. Dado each phrase that started one of the four skills, Cuando it is looked for in
  the description of the skill that now holds it (`new` for adopting, `conventions` for the other three), Entonces it is
  there, and the description fits in the 1,024 characters a skill's description may have.
- Nothing points to what left. Dado the plugin's files (skills, hooks, agents) and the README's list of skills, Entonces
  none of them sends to the four skills by name; `skills/session/` too, since P66 was joined.
- The start notice maps the old names. Dado `hooks/start.sh`, Entonces its map of old names says that `migrar` is now
  `new` and `entregable`, `revisar` and `donde-va` are `conventions`.

Usage, from the repository root: python3 -I tests/acceptance/P64_fewer_skills.py (0 passes, 1 fails, 2 not set up).
"""
import pathlib, re, sys, unicodedata

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLUGIN = REPO / "plugins" / "decisionbits-local"
SKILLS = PLUGIN / "skills"
LEAVING = ("migrar", "entregable", "revisar", "donde-va")
ANNEXES = {
    "new/adopt.md": ("migrar", ("manifest", "ADR", "origin")),
    "conventions/deliverable.md": ("entregable", ("basado_en", "aportacion", "borrador")),
    "conventions/publish.md": ("revisar", ("vigente", "blocking", "sweep")),
    "conventions/placing.md": ("donde-va", ("fuentes/", "taller/", "Claude outputs")),
}
PHRASES = {
    "new": ("migra esta carpeta", "trae esto al metodo", "adopta lo que hay en", "convierte estos documentos a la estructura"),
    "conventions": ("prepara el documento de", "necesito un documento con", "documenta lo que decidimos sobre",
                    "actualiza el entregable", "revisa", "esto esta listo", "que esta desactualizado", "pasalo a vigente",
                    "ya lo aprobo", "donde guardo esto", "ordena claude outputs"),
}
# How a skill is named from another file: «skill revisar», «`donde-va`», «migrar/SKILL.md», «memoria:entregable».
NAMES_ONE = re.compile(r"(?:skills?\s+`?(?:%(n)s)`?(?![\w-])|`(?:%(n)s)`|(?<![\w-])(?:%(n)s)/SKILL|(?:memoria|decisionbits-local):(?:%(n)s)(?![\w-]))"
                       % {"n": "|".join(re.escape(s) for s in LEAVING)}, re.I)


class SetupFailed(Exception):
    pass


def plain(t):
    t = unicodedata.normalize("NFKD", t)
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c))).lower()


def description(skill):
    f = SKILLS / skill / "SKILL.md"
    if not f.is_file():
        raise SetupFailed(f"{f} is missing")
    m = re.search(r"^description:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def leaving(p):
    for s in LEAVING:
        if (SKILLS / s).exists():
            p.append(f"skills/{s}/ still exists")


def annexes(p):
    for rel, (source, marks) in ANNEXES.items():
        f = SKILLS / rel
        if not f.is_file():
            p.append(f"skills/{rel} is missing (what {source} said)")
            continue
        t = f.read_text(encoding="utf-8")
        for m in marks:
            if m.lower() not in t.lower():
                p.append(f"skills/{rel} does not speak of «{m}»")
        skill = rel.split("/")[0]
        if pathlib.Path(rel).name not in (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8"):
            p.append(f"skills/{skill}/SKILL.md does not name its annex {pathlib.Path(rel).name}")


def phrases(p):
    for skill, fs in PHRASES.items():
        d = description(skill)
        if len(d) > 1024:
            p.append(f"the description of {skill} has {len(d)} characters, more than 1024")
        for x in fs:
            if x not in plain(d):
                p.append(f"the description of {skill} does not carry «{x}»")
    if "permisos" not in plain(description("conventions")):
        p.append("the description of conventions does not set aside «revisa los permisos», which is session's")


def nobody_names_them(p):
    def outside(f):
        rel = f.relative_to(PLUGIN).parts
        return rel[0] == "lib" or (rel[0] == "skills" and len(rel) > 2 and rel[1] in LEAVING)
    to_look = [f for f in PLUGIN.rglob("*") if f.is_file() and f.suffix in (".md", ".sh", ".py", ".html", ".json")
               and not outside(f)]
    for f in to_look:
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if NAMES_ONE.search(line):
                p.append(f"{f.relative_to(REPO)}:{i} names a skill that no longer exists")
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for line in readme.splitlines():
        if line.startswith("| `") and NAMES_ONE.search(line):
            p.append(f"README.md still lists {line.split('|')[1].strip()} as a skill")


def map_of_names(p):
    t = (PLUGIN / "hooks" / "start.sh").read_text(encoding="utf-8")
    m = re.search(r'^SOY="(.*)"$', t, re.M)
    soy = plain(m.group(1)) if m else ""
    if "migrar→new" not in soy:
        p.append("the start notice does not say migrar→new")
    if not re.search(r"entregable, revisar and donde-va→conventions", soy):
        p.append("the start notice does not say entregable, revisar and donde-va→conventions")


CASES = [
    ("Four skills leave", leaving),
    ("What they said lives once, as annexes", annexes),
    ("What people say still starts them", phrases),
    ("Nothing points to what left", nobody_names_them),
    ("The start notice maps the old names", map_of_names),
]


def main():
    failures = 0
    try:
        for title, case in CASES:
            problems = []
            case(problems)
            print(("PASA  " if not problems else "FALLA ") + title)
            for x in problems[:12]:
                print("      " + x)
            if len(problems) > 12:
                print(f"      … and {len(problems) - 12} more")
            failures += bool(problems)
    except SetupFailed as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not failures else "falla"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
