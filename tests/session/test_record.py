#!/usr/bin/env python3
"""«Quién es quién» (1.25): the register of people, and a root in the 1.25 form gives
each account exactly the same as the same root in the 1.22 form (the Cuenta cell with e-mails).

Use: python3 tests/session/test_record.py
"""
import json, pathlib, re, subprocess, sys, tempfile, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from common import raiz_migrada, raiz_125
PL = pathlib.Path(__file__).resolve().parents[2] / "plugins" / "decisionbits-local"
OPEN, PERM, VERIFY = PL / "skills/session/open.py", PL / "skills/session/permissions.py", PL / "verify.sh"
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1

print("The register of people")
# open.py takes it from context_core (step 0 of the hosted version): these cases test the package, which is what runs, as
# it goes inside the script
t = (PL / "skills/session/open.py").read_text(encoding="utf-8")
exec(t[t.index("# --- quién escribe"):t.index("# --- fin de quién escribe ---")], {"re": re, "__file__": str(PL / "skills/session/open.py")})
ns = vars(sys.modules["context_core.compat"])
R_ = ns["registro_personas"]; F = ns["fila_cuentas"]; C = ns["colaboran_en"]
G = """## Quién es quién
- Juanjo Jiménez-Alfaro · jjalfaro@me.com · de: TuOpinas
- **Gabby Meade** · gabriela.meade@smilepill.mx · también: Gabriela Meade
- Marco Herrero · marco.herrero@smilepill.mx · en Drive: mherrero@gmail.com
- Fabiola Davó · sin cuenta · registra: Marco Herrero
- ? · eva@smilepill.mx
- Luis Mejía · lmejia@smilepill.mx · baja 2026-10-15
- Sara Doble · cuentas: sara@a.mx, sara@b.mx
- Pepa Sola · sin cuenta
## Otra
- Nadie · nadie@x.mx
"""
r = R_(G)
ok(r["hay"] and len(r["personas"]) == 8 and not r["avisos"], "eight lines, without warnings, and what follows another section does not count")
ok(r["cuenta"]["eva@smilepill.mx"]["nombre"] == "?" and ns["nombre_de"]("EVA@smilepill.mx", r) == "", "«?» is an account without a name: it writes, but has no name")
ok(ns["persona"]("gabriela  meade", r)["nombre"] == "Gabby Meade", "an alias resolves to the same person, without capitals or double spaces")
nfd = unicodedata.normalize("NFD", "Fabiola Davó")
ok(ns["persona"](nfd, r) is not None and ns["persona"]("Fabiola Davo", r) is None, "the accent written in NFD (Mac) is the same; without the accent, it is not")
header = ["Área", "Qué es", "Responsable", "Colabora", "Quién la lee", "Acceso"]
ok(F(header, ["a", "", "Gabby Meade", "Marco Herrero, Luis Mejía", "", "Abierta"], r) == ({"gabriela.meade@smilepill.mx"}, {"marco.herrero@smilepill.mx"}, None), "owner and collaborator by name; someone marked «baja» does not write")
owners, collab, warning = F(header, ["a", "", "Fabiola Davó (interina)", "", "", "Abierta"], r)
ok(owners == {"marco.herrero@smilepill.mx"} and warning is None, "an owner «sin cuenta» with «registra:» writes through the account of whoever records")
ok(F(header, ["a", "", "Pepa Sola", "", "", ""], r)[0] == set() and "no tiene cuenta" in F(header, ["a", "", "Pepa Sola", "", "", ""], r)[2], "an owner «sin cuenta» without «registra:» lets nobody write, and warns")
ok(F(header, ["a", "", "Nadie Nunca", "Otro", "", ""], r)[0] == set() and "Otro" in F(header, ["a", "", "Nadie Nunca", "Otro", "", ""], r)[2], "a name that is not there is nobody (fails closed), and it says which")
ok(F(header, ["a", "", "Sara Doble", "", "", ""], r)[0] == {"sara@a.mx", "sara@b.mx"}, "a person with two accounts is owner with both")
ok(F(header, ["a", "", "Gabby Meade", "", "", ""], R_(""))[2] and F(header, ["a", "", "Gabby Meade", "", "", ""], R_(""))[0] == set(), "the new table without «Quién es quién»: nobody writes, and it warns")
ok(F(["Área", "Qué es", "Responsable", "Cuenta", "Quién la lee", "Acceso"], ["a", "", "X", "x@a.mx · colabora: y@a.mx", "", ""], r)[:2] == ({"x@a.mx"}, {"y@a.mx"}), "with the Cuenta column, as always (even if there is a register)")
ok(F(["a", "b", "c", "d", "e"], ["a", "", "X", "x@a.mx", ""], r)[0] == {"x@a.mx"}, "without a recognizable header, the fourth column as Cuenta")
ok(C("Responsable: Gabby Meade (diseño)\nColabora: Marco Herrero, Nuevo Tipo (nuevo@x.mx)\nLo lee: Sara Doble", r) == {"marco.herrero@smilepill.mx", "nuevo@x.mx"}, "«Colabora:» by name and the provisional addition «Nombre (correo)»; «Lo lee:» gives no writing")
ok(C("Colabora: Marco Herrero (marco.herrero@smilepill.mx)") == {"marco.herrero@smilepill.mx"} and C("Colabora: Marco Herrero") == set(), "without a register, «Colabora:» only counts with the e-mail, as up to 1.24")
for warn_, guide_ in [("dos veces", "## Quién es quién\n- Ana · a@x.mx\n- Ana · b@x.mx\n"), ("dos líneas", "## Quién es quién\n- Ana · a@x.mx\n- Beto · a@x.mx\n"),
                ("no lleva", "## Quién es quién\n- Ana\n"), ("no se entiende", "## Quién es quién\n- Ana · a@x.mx · jefa\n")]:
    ok(any(warn_ in x for x in R_(guide_)["avisos"]), f"warns: {warn_}")

print("\nThe same root in the 1.22 form and in the 1.25 form")
R2, _ = raiz_migrada(); R5, _ = raiz_125()
def account_of(root, c, *extra):
    o = subprocess.run([sys.executable, str(OPEN), str(root), *extra, "--cuenta", c], capture_output=True, text=True).stdout
    m = re.search(r"^=== ACCOUNT\n(.*?)(?=^===|\Z)", o, re.M | re.S)
    return (m.group(1) if m else ""), o
for c in ["ana@ejemplo.test", "beto@ejemplo.test", "carla@ejemplo.test", "eva@ejemplo.test", "dani@ejemplo.test"]:
    a2, _ = account_of(R2, c); a5, o5 = account_of(R5, c)
    l2 = re.search(r"^" + re.escape(c) + r": .*$", a2, re.M); l5 = re.search(r"^" + re.escape(c) + r": .*$", a5, re.M)
    ok(l2 and l5 and l2.group(0) == l5.group(0), f"{c}: writes in the same ({l5.group(0)[len(c)+2:] if l5 else '—'})")
    if c != "dani@ejemplo.test":
        ok(re.search(r"^NAME \S", a5, re.M) is not None, f"{c}: the opening says its name, for «Sesión de:»")
_, o5 = account_of(R5, "dani@ejemplo.test", "operacion/soporte")
_, o2 = account_of(R2, "dani@ejemplo.test", "operacion/soporte")
ok(("operacion/soporte (collaborates in the project)" in o5) == ("operacion/soporte (collaborates in the project)" in o2) and "operacion/soporte (collaborates in the project)" in o5, "someone who collaborates only in a project, by their name in «Colabora:»")
_, ox = account_of(R5, "nadie@ejemplo.test")
ok("no está en «Quién es quién»" in ox, "an account that is not in the register: the opening says so (and where to fix it)")
g = (R5 / "guia.md").read_text(encoding="utf-8")
(R5 / "guia.md").write_text(g.replace("| Eva Prueba |", "| eva@ejemplo.test |").replace("- Eva Prueba · eva@ejemplo.test", "- ? · eva@ejemplo.test\n- Zoe Nueva · zoe@ejemplo.test · sin confirmar"), encoding="utf-8")
_, oa = account_of(R5, "ana@ejemplo.test")
ok("sin nombre (eva@ejemplo.test)" in oa and "«sin confirmar»: Zoe Nueva" in oa, "the context owner is told the accounts without a name and the «sin confirmar» lines")
_, oe = account_of(R5, "eva@ejemplo.test")
ok("legal (collaborates)" in oe and "sin nombre" in oe, "«? · cuenta» still writes, and that person is asked for their name")
(R5 / "guia.md").write_text(g, encoding="utf-8")

print("\nDrive permissions, the same in both forms")
def drive():
    u = lambda e, r: {"email": e, "role": r}
    B = [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "reader"), u("eva@ejemplo.test", "reader"), u("dani@ejemplo.test", "reader")]
    return {"raiz": {"permisos": B}, "areas": {"ventas": {"permisos": B[:1] + [u("beto@ejemplo.test", "reader"), u("carla@ejemplo.test", "fileOrganizer")], "limitada": False},
            "personas": {"permisos": [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "fileOrganizer")], "limitada": True},
            "operacion": {"permisos": B, "limitada": False}, "legal": {"permisos": [u("ana@ejemplo.test", "organizer"), u("beto@ejemplo.test", "reader")], "limitada": False},
            "archivo": {"permisos": B, "limitada": False}}, "proyectos": {}, "restringidos": {}}
f = pathlib.Path(tempfile.mkdtemp()) / "drive.json"; f.write_text(json.dumps(drive()))
q2 = subprocess.run([sys.executable, str(PERM), str(R2), "--drive", str(f)], capture_output=True, text=True).stdout
q5 = subprocess.run([sys.executable, str(PERM), str(R5), "--drive", str(f)], capture_output=True, text=True).stdout
ok(q2.strip() and q2 == q5, "permissions.py says exactly the same" + ("" if q2 == q5 else ":\n" + "\n".join(f"      1.22 {a}\n      1.25 {b}" for a, b in zip(q2.split("\n"), q5.split("\n")) if a != b)))
pl5 = subprocess.run([sys.executable, str(PERM), str(R5), "--plan"], capture_output=True, text=True).stdout
pm = R5 / "operacion/soporte/proyecto.md"; tp = pm.read_text(encoding="utf-8")
pm.write_text(tp.replace("Colabora: Dani Prueba", "Colabora: Dani Prueba, Fede Nuevo (fede@ejemplo.test)"), encoding="utf-8")
pl6 = subprocess.run([sys.executable, str(PERM), str(R5), "--plan"], capture_output=True, text=True).stdout
ok("ALTA" not in pl6 and "project operacion/soporte/ (with «Colabora:»)" in pl6, "the permissions plan no longer lists the provisional additions: it is how the register is written, not a permission (P57); verify.sh reports them")
o_ = subprocess.run([sys.executable, str(OPEN), str(R5), "--cuenta", "fede@ejemplo.test", "operacion/soporte"], capture_output=True, text=True).stdout
ok("operacion/soporte (collaborates in the project)" in o_, "and meanwhile that person already writes in the project")
v6 = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
ok("Fede Nuevo (fede@ejemplo.test) colabora en" in v6 and "nombre que no está en «Quién es quién»" not in v6, "verify leaves it as a note, not as an error")
pm.write_text(tp.replace("Colabora: Dani Prueba", "Colabora: Dani Prueba, Fabi"), encoding="utf-8")
v7 = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
ok("nombre que no está en «Quién es quién»" in v7 and "«Fabi»" in v7, "a name that is not in the register, in an open project: verify points it out")
pm.write_text(tp, encoding="utf-8")

print("\nverify")
v2 = subprocess.run(["bash", str(VERIFY), str(R2)], capture_output=True, text=True).stdout
v5 = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
h = lambda s: sorted(l for l in s.split("\n") if l.startswith("  "))
ok(h(v2) == h(v5), "gives the same findings in both forms" + ("" if h(v2) == h(v5) else ": " + str(sorted(set(h(v2)) ^ set(h(v5))))))
g5 = (R5 / "guia.md").read_text(encoding="utf-8")
(R5 / "guia.md").write_text(g5.replace("| Carla Prueba |", "| Carla Pruebas |").replace("- Beto Prueba · beto@ejemplo.test", "- Beto Prueba · beto@ejemplo.test\n- Beto Prueba · otra@ejemplo.test\n- ? · x@ejemplo.test\n- Pepa Sola · sin cuenta"), encoding="utf-8")
v8 = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
ok("fila de la tabla de áreas que no se deja leer" in v8 and "Carla Pruebas" in v8, "a name in the table that is not in the register")
ok("dos veces" in v8 and "cuenta sin nombre en «Quién es quién»" in v8 and "Pepa Sola no tiene cuenta" in v8, "repeated names and accounts without a name are findings; «sin cuenta», a note")
(R5 / "guia.md").write_text(g5.split("## Quién es quién")[0], encoding="utf-8")
v9 = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
ok("guia.md sin «Quién es quién»" in v9, "the table with Colabora and without a register")
(R5 / "guia.md").write_text(g5, encoding="utf-8")

print("\nThe board, the same in both forms")
GV = PL / "skills/board/build_view.py"
def board(root, c):
    out = pathlib.Path(tempfile.mkdtemp()) / "t"
    subprocess.run([sys.executable, str(GV), str(root), str(out), "--cuenta", c, "--version", "prueba"], check=True, stdout=subprocess.DEVNULL)
    j = lambda *a: json.loads((out.joinpath(*a[:-1]) / (a[-1] + ".json")).read_text(encoding="utf-8"))
    return out, j
for c in ["ana@ejemplo.test", "beto@ejemplo.test", "carla@ejemplo.test", "eva@ejemplo.test", "dani@ejemplo.test"]:
    o2_, j2 = board(R2, c); o5_, j5 = board(R5, c)
    key = lambda j: ([(x.stem, j("areas", x.stem).get("escribe"), j("areas", x.stem).get("motivo")) for x in sorted((o2_ / "areas").glob("*.json"))],
                       [(x.stem, j("proyectos", x.stem).get("escribe"), j("proyectos", x.stem).get("motivo")) for x in sorted((o2_ / "proyectos").glob("*.json"))],
                       j("meta", "estado").get("soy_contexto"))
    ok(key(j2) == key(j5), f"{c}: writes and sees the same in each area and each project")
    t5 = j5("meta", "estado").get("tablero_de"); t2 = j2("meta", "estado").get("tablero_de")
    ok(t5 == {"ana": "Ana Prueba", "beto": "Beto Prueba", "carla": "Carla Prueba", "eva": "Eva Prueba", "dani": "Dani Prueba"}[c.split("@")[0]], f"{c}: the board knows whose it is from the register ({t5}; with the Cuenta cell, «{t2}»)")
v_ = j5("areas", "ventas")
ok(v_.get("colaboran_ver") == ["Carla Prueba"] and not any("@" in x for x in v_.get("colaboran") or []) and not v_.get("colaboran_nombres") and not v_.get("colaboran_sin_nombre"),
   "a collaborator comes out by their name, and the area's data carries nobody's e-mail")
ok(j5("meta", "estado").get("registro") is True and j2("meta", "estado").get("registro") is False, "the page knows whether the root has «Quién es quién»")
ok(not [f for f in j5("meta", "estado").get("fuera", []) if f.get("personas")], "with nothing to fix in the register, Mantenimiento says nothing")
(R5 / "guia.md").write_text(g.replace("- Eva Prueba · eva@ejemplo.test", "- ? · eva@ejemplo.test").replace("| Eva Prueba |", "| eva@ejemplo.test |"), encoding="utf-8")
_, jx = board(R5, "ana@ejemplo.test")
ok(any(f.get("personas") and "eva@ejemplo.test" in f.get("guia", "") for f in jx("meta", "estado").get("fuera", [])), "a «?» account comes out in Mantenimiento, to give it a name")
(R5 / "guia.md").write_text(g, encoding="utf-8")

print("\nThe scheduled update, the same in both forms")
AC = PL / "skills/board/apply_changes.py"
_src = AC.read_text(encoding="utf-8"); _src = _src[:_src.index("MINE, COLLABORATES = my_areas()")]
def mine(root, c):
    _a = sys.argv; sys.argv = ["x", str(root), "/dev/null", "--cuenta", c]
    try:
        n_ = {"__name__": "x"}; exec(compile(_src, "apply_changes.py", "exec"), n_); return n_["my_areas"]()
    finally:
        sys.argv = _a
for c in ["ana@ejemplo.test", "beto@ejemplo.test", "carla@ejemplo.test", "eva@ejemplo.test"]:
    ok(mine(R2, c) == mine(R5, c) and any(mine(R5, c)), f"apply_changes.py: {c} is owner and collaborates in the same ({mine(R5, c)})")

_cs = (PL / "skills/session/close.py").read_text(encoding="utf-8")
_nc = {"__name__": "x"}; exec(compile(_cs.split("\nif __name__")[0], "close.py", "exec"), _nc)
for a_ in ["ventas", "legal", "personas", "operacion"]:
    ok(_nc["celda_cuenta"](R2, a_) == _nc["celda_cuenta"](R5, a_) and _nc["celda_cuenta"](R5, a_)[0], f"close.py: who writes the Estatus of {a_} is the same ({_nc['celda_cuenta'](R5, a_)})")
print("\nWhat the review of 1.25 found: nothing gives writing to whoever should not have it")
g0 = (R5 / "guia.md").read_text(encoding="utf-8"); pm = R5 / "operacion/soporte/proyecto.md"; tp0 = pm.read_text(encoding="utf-8")
def with_(guide=None, proj=None):
    (R5 / "guia.md").write_text(guide if guide is not None else g0, encoding="utf-8"); pm.write_text(proj if proj is not None else tp0, encoding="utf-8")
def line(c, *extra):
    a_, o_ = account_of(R5, c, *extra)
    m_ = re.search(r"^" + re.escape(c) + r": .*$", a_, re.M)
    return (m_.group(0) if m_ else ""), o_
with_(g0.replace("- Dani Prueba · dani@ejemplo.test", "- Dani Prueba · dani@ejemplo.test · baja 2026-10-15"), tp0.replace("Colabora: Dani Prueba", "Colabora: Dani Prueba (dani@ejemplo.test)"))
ok("no area" in line("dani@ejemplo.test", "operacion/soporte")[0], "someone marked «baja» does not write even if their e-mail is still beside their name in the project")
with_(g0.replace("- Dani Prueba · dani@ejemplo.test", "- Dani Prueba · dani@ejemplo.test · dado de baja el 2026-10-15"))
ok("no area" in line("dani@ejemplo.test", "operacion/soporte")[0], "the «baja» written another way («dado de baja el…») also counts")
with_(None, tp0.replace("Colabora: Dani Prueba", "Colabora: Carla Prueba (intrusa@otro.test)"))
ok("no area" in line("intrusa@otro.test", "operacion/soporte")[0], "an e-mail beside the name of someone in the register gives no writing to that e-mail")
v_ = subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout
ok("intrusa" not in v_, "and verify does not take it for a provisional addition")
with_(g0.replace("| Carla Prueba |", "| Carla Prueba, zzz@otra.test |"))
ok("ventas" not in line("zzz@otra.test")[0], "a loose e-mail in Colabora that is not in the register gives no writing")
with_(g0.replace("- Carla Prueba · carla@ejemplo.test", "- Carla Ortega y Gasset · carla@ejemplo.test").replace("| Carla Prueba |", "| Carla Ortega y Gasset |"))
ok("ventas (collaborates)" in line("carla@ejemplo.test")[0], "a name with « y » stays whole if it is so in the register")
with_(g0.replace("- Eva Prueba · eva@ejemplo.test", "- Eva Prueba · eva@ejemplo.test\n- Ana Prueba · otra@ejemplo.test"))
ok("ventas" not in line("ana@ejemplo.test")[0] and "ventas" not in line("otra@ejemplo.test")[0], "a name on two lines is nobody's (fails closed)")
q_ = subprocess.run([sys.executable, str(PERM), str(R5), "--drive", str(f)], capture_output=True, text=True).stdout
ok("otra@ejemplo.test figura" not in q_, "and the permissions review proposes nothing for the second line")
with_(g0.replace("| Eva Prueba | Ana Prueba y Beto Prueba | Restringida |", "| Eva Prueba | Ana Prueba y Beto Prueba |  |"))
_, o_ = account_of(R5, "carla@ejemplo.test"); ok("legal/ · restringida" in o_ or "legal · restringida" in o_ or re.search(r"legal/?\s*·\s*restringid", o_), "with «Colabora», an empty Acceso leaves the area restricted, not open")
with_(g0.replace("Contexto común: Ana Prueba", "Contexto común: Ana Prueba, que también administra la carpeta"))
ok("the context owner's" in line("ana@ejemplo.test")[0], "«Contexto común» with a tag after the comma still recognizes who answers for it")
with_(g0.replace("Contexto común: Ana Prueba", "Contexto común: Ana Pruebas"))
ok("nadie responde por guia.md" in account_of(R5, "ana@ejemplo.test")[1] and "«Ana Pruebas», en «Contexto común»" in subprocess.run(["bash", str(VERIFY), str(R5)], capture_output=True, text=True).stdout, "a «Contexto común» that is not in the register: the opening and verify say so")
for t_ in ("## Quién es Quién", "### Quién es quién", "## Quien es quien:"):
    with_(g0.replace("## Quién es quién", t_))
    ok("ventas (collaborates)" in line("carla@ejemplo.test")[0], f"the register is recognized with «{t_}»")
with_(g0.replace("| Colabora |", "| Colaboradores |"))
ok("ventas (collaborates)" in line("carla@ejemplo.test")[0], "and the «Colaboradores» column")
with_(g0.replace("| Ana Prueba | Carla Prueba |", "| Ana Prueba, interina | Carla Prueba |"))
l_, o_ = line("ana@ejemplo.test"); ok("ventas (owner)" in l_ and "va en «Qué es»" in o_, "a nuance after the comma in Responsable: still owner, and it says where the nuance goes")
with_(None, tp0.replace("Colabora: Dani Prueba", "Colabora: Dani Prueba, Fede Nuevo (fede@ejemplo.test)"))
_, o_ = account_of(R5, "fede@ejemplo.test", "operacion/soporte")
ok("alta provisional" in o_ and "no escribes en ninguna área" not in o_, "someone who enters by provisional addition hears they write in the project, not that they do not write")
with_()
ok(not re.search(r"^NAME", account_of(R5, "ana@ejemplo.test", "--minima")[0], re.M), "the minimal opening does not print NAME (it does not close a session)")
n_ = ns
ok(n_["fila_cuentas"](["Área", "Qué es", "Quién la lee", "Acceso", "Responsable", "Colabora"], ["a", "b", "c"], n_["registro_personas"](g0))[0] == set(), "a short row breaks nothing")
o3, j3 = board(R5, "ana@ejemplo.test")
_base = pathlib.Path(tempfile.mkdtemp()) / "t2"
with_(g0.replace("- Eva Prueba · eva@ejemplo.test", "- Eva Prueba · intrusa@otra.test"))
subprocess.run([sys.executable, str(GV), str(R5), str(_base), "--cuenta", "ana@ejemplo.test", "--version", "prueba", "--previos", str(o3)], check=True, stdout=subprocess.DEVNULL)
_e = json.loads((_base / "meta" / "estado.json").read_text(encoding="utf-8"))
_e = _e.get("data", _e)
ok(_e.get("registro_cambios") == ["Eva Prueba"] and any("Eva Prueba" in x.get("guia", "") and x.get("personas") for x in _e.get("fuera", [])), "the board of whoever answers for the context says which line of «Quién es quién» changed")
ok("intrusa" not in json.dumps(_e), "without putting the account in clear in the page's data")
with_(g0.replace("- Dani Prueba · dani@ejemplo.test", "- Dani Prueba · dani@ejemplo.test\n- Fabiola Davó · sin cuenta · registra: Dani Prueba").replace("| `operacion/` | Área de soporte y entregas | Ana Prueba |", "| `operacion/` | Área de soporte y entregas | Fabiola Davó |"))
_, jd = board(R5, "dani@ejemplo.test")
ok(jd("meta", "estado").get("tablero_de") == "Dani Prueba" and jd("areas", "operacion").get("escribe") is True, "the board of whoever records for another person is theirs, with their name from the register, and writes in that area")
with_()

print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
