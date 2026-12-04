"""What the tests share: the invented root of tests/board/root in its 1.22 form.

guia_122(texto) turns the areas table of its guia.md into the 1.22 one («Responsable» and the «Acceso» column), with the
same areas and accounts; raiz_migrada() copies the root to a temporary folder and really migrates it with
migrate_structure.py, as Ana's account (context owner: it migrates everything her folder lets her read). So no test builds
its own 1.22 version by hand.
"""
import json, os, pathlib, shutil, subprocess, sys, tempfile, time

PRUEBAS = pathlib.Path(__file__).resolve().parent
RAIZ = PRUEBAS / "board" / "root"
MIG = PRUEBAS / "tools" / "migrate_structure.py"   # out of the plugin since 2.0.0 (P53): a test tool


def guia_122(texto, personas="Dirección", legal="Ana Prueba y Beto Prueba"):
    """The areas table of the test guia.md, with «Responsable» and «Acceso»; «Quién la lee» of the two restricted areas
    now says only who reads it (personas and legal, by default «Dirección» and «Ana Prueba y Beto Prueba»)."""
    return (texto.replace("| Área | Qué es | Dueño | Cuenta | Quién la lee |\n|---|---|---|---|---|",
                          "| Área | Qué es | Responsable | Cuenta | Quién la lee | Acceso |\n|---|---|---|---|---|---|")
            .replace("| Todo el equipo |\n", "| Todo el equipo | Abierta |\n")
            .replace("| Todo el equipo, nada restringido |", "| Todo el equipo, nada restringido | Abierta |")
            .replace("| Restringida: dirección |", f"| {personas} | Restringida |")
            .replace("| Restringida: Ana Prueba y Beto Prueba |", f"| {legal} | Restringida |"))


PERSONAS_125 = {"ana@ejemplo.test": "Ana Prueba", "beto@ejemplo.test": "Beto Prueba", "carla@ejemplo.test": "Carla Prueba",
                "eva@ejemplo.test": "Eva Prueba", "dani@ejemplo.test": "Dani Prueba"}


def guia_125(texto, extra=""):
    """The 1.22 guia.md (the output of guia_122 or of the migration) in its 1.25 form: «Quién es quién» with one line per
    person, and the table with «Colabora» and names instead of «Cuenta» with e-mails. The same areas and the same people,
    so what each account can do must come out the same in both forms. «Dirección» (a group) becomes Beto Prueba: since
    1.25 «Quién la lee» carries people from the register. extra goes at the end of the register."""
    import re as _re
    names = lambda cell: ", ".join(PERSONAS_125[c] for c in _re.findall(r"[\w.+-]+@[\w.-]+", cell))
    out, in_table, header = [], False, None
    for l in texto.split("\n"):
        if l.startswith("| Área |"):
            header = [x.strip() for x in l.strip().strip("|").split("|")]
            i = header.index("Cuenta"); header[i] = "Colabora"; out.append("| " + " | ".join(header) + " |"); in_table = True; continue
        if in_table and l.startswith("|") and not _re.match(r"^\|[\s:|-]+\|?\s*$", l):
            c = [x.strip() for x in l.strip().strip("|").split("|")]
            i = header.index("Colabora")
            parts = c[i].split("colabora:")
            c[i] = names(parts[1]) if len(parts) > 1 else ""
            c = [_re.sub(r"^Restringida:\s*", "", x.replace("Dirección", "Beto Prueba").replace("dirección", "Beto Prueba")) for x in c]
            out.append("| " + " | ".join(c) + " |"); continue
        if in_table and not l.startswith("|"):
            in_table = False
        out.append(l)
    t = "\n".join(out)
    register = "## Quién es quién\n" + "".join(f"- {n} · {c}\n" for c, n in PERSONAS_125.items()) + extra + "\n"
    t = _re.sub(r"\s*\(([\w.+-]+@[\w.-]+)\)", "", t)   # «Contexto común: Name (e-mail)» keeps only the name
    return t.rstrip("\n") + "\n\n" + register


def raiz_125(cuenta="ana@ejemplo.test", nombre="Ana Prueba"):
    """The root migrated to 1.22 and then brought to the 1.25 form (guia.md and the «Colabora:» lines with names)."""
    import re as _re
    r, out = raiz_migrada(cuenta, nombre)
    g = r / "guia.md"; g.write_text(guia_125(g.read_text(encoding="utf-8")), encoding="utf-8")
    for pm in r.rglob("proyecto.md"):
        t = pm.read_text(encoding="utf-8")
        t2 = _re.sub(r"(?m)^(\s*[-*]?\s*\**\s*Colabora[n]?\s*\**\s*:.*)$", lambda m: _re.sub(r"\s*\([\w.+-]+@[\w.-]+\)", "", m.group(1)), t)
        if t2 != t:
            pm.write_text(t2, encoding="utf-8")
    return r, out


def raiz_migrada(cuenta="ana@ejemplo.test", nombre="Ana Prueba"):
    """A copy of the test root migrated to 1.22 with the real script; returns (path, the script's output)."""
    r = pathlib.Path(tempfile.mkdtemp()) / "raiz"
    shutil.copytree(RAIZ, r)
    # fixed dates, as in test.sh and raiz_nueva(): with the checkout's date, the migration would take as «in use» (touched
    # less than two hours ago) any project of someone else's area, and the root would not be migrated whole
    old = time.mktime((2026, 8, 1, 12, 0, 0, 0, 0, -1))
    for f in r.rglob("*"):
        os.utime(f, (old, old))
    p = subprocess.run([sys.executable, str(MIG), str(r), "--cuenta", cuenta, "--nombre", nombre, "--plugin", "1.22.1"],
                       capture_output=True, text=True)
    return r, json.loads(p.stdout)


GV = PRUEBAS.parent / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"


def dos_corridas(raiz, tmp, fuera=False):
    """Like the real update: inventory and generation on the copy, and a second run that reuses the base.
    Returns (first, second, whether it reused something); with fuera=True, «reused» also requires what is outside the
    projects. Used by test_what_it_is.py and test_people.py (each had its own copy before)."""
    def run(out, previous=None, unchanged=None):
        a = [sys.executable, str(GV), str(raiz), "--inventario"] + (["--sin-cambios", unchanged] if unchanged else [])
        inv = json.loads(subprocess.run(a, capture_output=True, text=True, check=True).stdout)
        ip = tmp / f"inv-{out}.json"; ip.write_text(json.dumps(inv["inventario"]), encoding="utf-8")
        cop = tmp / f"copia-{out}"
        for r_ in inv["leer"]:
            (cop / r_).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(raiz / r_, cop / r_)
        cop.mkdir(exist_ok=True)
        subprocess.run([sys.executable, str(GV), str(cop), str(tmp / out), "--desde-inventario", str(ip), "--version", "prueba"]
                       + (["--previos", str(previous)] if previous else []), check=True, stdout=subprocess.DEVNULL)
        return inv
    run("o1")
    state = json.loads((tmp / "o1" / "meta" / "estado.json").read_text(encoding="utf-8"))
    inv = run("o2", tmp / "o1", ",".join(state.get("huellas") or []))
    reused = bool(inv["inventario"].get("reusar")) and (not fuera or bool(inv["inventario"].get("fuera_reusar")))
    return tmp / "o1", tmp / "o2", reused
