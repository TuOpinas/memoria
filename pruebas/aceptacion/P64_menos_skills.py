#!/usr/bin/env python3
"""P64 · Fewer skills (escenarios de la pieza, del encargo de P64 y de la fila S6 de la revisión de simplificación).

- Four skills leave. Dado the plugin, Entonces `skills/migrar/`, `skills/entregable/`, `skills/revisar/` and
  `skills/donde-va/` no longer exist.
- Their instructions live once, as annexes. Dado `new` and `conventions`, Entonces `new/adopt.md` holds the adoption of
  a folder, and `conventions/deliverable.md`, `conventions/publish.md` and `conventions/placing.md` hold writing a
  deliverable, reviewing and publishing it, and placing what arrives; each skill's SKILL.md names its annexes.
- What people say still starts them. Dado each phrase that started one of the four skills, Cuando it is looked for in
  the description of the skill that now holds it (`new` for adopting, `conventions` for the other three), Entonces it is
  there, and the description fits in the 1,024 characters a skill's description may have.
- Nothing points to what left. Dado the plugin's files (skills, hooks, agents) and the README's list of skills, Entonces
  none of them sends to the four skills by name; `skills/session/` is left out until P66, which owns it, is joined.
- The start notice maps the old names. Dado `hooks/arranque.sh`, Entonces its map of old names says that `migrar` is now
  `new` and `entregable`, `revisar` and `donde-va` are `conventions`.

Uso, desde la raíz del repositorio: python3 -I pruebas/aceptacion/P64_menos_skills.py (0 pasa, 1 falla, 2 no se montó).
"""
import pathlib, re, sys, unicodedata

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
REPO = AQUI.parents[1]
PLUGIN = REPO / "plugins" / "memoria"
SKILLS = PLUGIN / "skills"
SALEN = ("migrar", "entregable", "revisar", "donde-va")
ANEXOS = {
    "new/adopt.md": ("migrar", ("manifest", "ADR", "origin")),
    "conventions/deliverable.md": ("entregable", ("basado_en", "aportacion", "borrador")),
    "conventions/publish.md": ("revisar", ("vigente", "blocking", "sweep")),
    "conventions/placing.md": ("donde-va", ("fuentes/", "taller/", "Claude outputs")),
}
FRASES = {
    "new": ("migra esta carpeta", "trae esto al metodo", "adopta lo que hay en", "convierte estos documentos a la estructura"),
    "conventions": ("prepara el documento de", "necesito un documento con", "documenta lo que decidimos sobre",
                    "actualiza el entregable", "revisa", "esto esta listo", "que esta desactualizado", "pasalo a vigente",
                    "ya lo aprobo", "donde guardo esto", "ordena claude outputs"),
}
# Cómo se nombra una skill desde otro archivo: «skill revisar», «`donde-va`», «migrar/SKILL.md», «memoria:entregable».
NOMBRA = re.compile(r"(?:skills?\s+`?(?:%(n)s)`?(?![\w-])|`(?:%(n)s)`|(?<![\w-])(?:%(n)s)/SKILL|(?:memoria|decisionbits-local):(?:%(n)s)(?![\w-]))"
                    % {"n": "|".join(re.escape(s) for s in SALEN)}, re.I)


class Montaje(Exception):
    pass


def llano(t):
    t = unicodedata.normalize("NFKD", t)
    return re.sub(r"\s+", " ", "".join(c for c in t if not unicodedata.combining(c))).lower()


def descripcion(skill):
    f = SKILLS / skill / "SKILL.md"
    if not f.is_file():
        raise Montaje(f"no está {f}")
    m = re.search(r"^description:\s*(.+)$", f.read_text(encoding="utf-8"), re.M)
    return m.group(1).strip() if m else ""


def salen(p):
    for s in SALEN:
        if (SKILLS / s).exists():
            p.append(f"skills/{s}/ sigue existiendo")


def anexos(p):
    for rel, (de, marcas) in ANEXOS.items():
        f = SKILLS / rel
        if not f.is_file():
            p.append(f"falta skills/{rel} (lo que decía {de})")
            continue
        t = f.read_text(encoding="utf-8")
        for m in marcas:
            if m.lower() not in t.lower():
                p.append(f"skills/{rel} no habla de «{m}»")
        skill = rel.split("/")[0]
        if pathlib.Path(rel).name not in (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8"):
            p.append(f"skills/{skill}/SKILL.md no nombra su anexo {pathlib.Path(rel).name}")


def frases(p):
    for skill, fs in FRASES.items():
        d = descripcion(skill)
        if len(d) > 1024:
            p.append(f"la descripción de {skill} tiene {len(d)} caracteres, más de 1024")
        for x in fs:
            if x not in llano(d):
                p.append(f"la descripción de {skill} no lleva «{x}»")
    if "permisos" not in llano(descripcion("conventions")):
        p.append("la descripción de conventions no aparta «revisa los permisos», que es de session")


def nadie_los_nombra(p):
    def fuera(f):
        rel = f.relative_to(PLUGIN).parts
        return rel[0] == "lib" or (rel[0] == "skills" and len(rel) > 2 and rel[1] in ("session",) + SALEN)
    mirar = [f for f in PLUGIN.rglob("*") if f.is_file() and f.suffix in (".md", ".sh", ".py", ".html", ".json")
             and not fuera(f)]
    for f in mirar:
        for i, linea in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if NOMBRA.search(linea):
                p.append(f"{f.relative_to(REPO)}:{i} nombra una skill que ya no existe")
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    for linea in readme.splitlines():
        if linea.startswith("| `") and NOMBRA.search(linea):
            p.append(f"README.md lista todavía {linea.split('|')[1].strip()} como skill")


def mapa_de_nombres(p):
    t = (PLUGIN / "hooks" / "arranque.sh").read_text(encoding="utf-8")
    m = re.search(r'^SOY="(.*)"$', t, re.M)
    soy = llano(m.group(1)) if m else ""
    if "migrar→new" not in soy:
        p.append("el aviso de arranque no dice migrar→new")
    if not re.search(r"entregable, revisar y donde-va→conventions", soy):
        p.append("el aviso de arranque no dice entregable, revisar y donde-va→conventions")


CASOS = [
    ("Cuatro skills salen", salen),
    ("Lo que decían vive una vez, como anexos", anexos),
    ("Lo que la gente dice las sigue arrancando", frases),
    ("Nada manda a lo que salió", nadie_los_nombra),
    ("El aviso de arranque traduce los nombres de antes", mapa_de_nombres),
]


def main():
    fallos = 0
    try:
        for titulo, caso in CASOS:
            problemas = []
            caso(problemas)
            print(("PASA  " if not problemas else "FALLA ") + titulo)
            for x in problemas[:12]:
                print("      " + x)
            if len(problemas) > 12:
                print(f"      … y {len(problemas) - 12} más")
            fallos += bool(problemas)
    except Montaje as ex:
        print(f"No se montó: {ex}")
        print("RESULTADO: no corrió")
        return 2
    print("RESULTADO: " + ("pasa" if not fallos else "falla"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
