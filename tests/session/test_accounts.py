#!/usr/bin/env python3
"""Who writes: one single copy, context_core's, in the eight scripts, and the cases that cannot make anyone an owner.

Use: python3 tests/session/test_accounts.py
"""
import pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
PL = HERE.parent.parent / "plugins" / "decisionbits-local"
sites = [PL / "skills/session/open.py", PL / "skills/session/permissions.py", PL / "skills/session/close.py", PL / "skills/board/apply_changes.py", PL / "skills/board/build_view.py", PL / "verify.sh"]
failures = 0
def ok(c, t):
    global failures
    print(("  bien  " if c else "  FALLA ") + t); failures += 0 if c else 1
def block(p):
    t = p.read_text(encoding="utf-8")
    a = t.index("# --- quién escribe"); b = t.index("# --- fin de quién escribe ---")
    return t[a:b]
print("Who writes")
bs = [block(p) for p in sites]
# since step 0 of the hosted version the block does not carry the code: it puts context_core in (inline.py) and imports it.
# That the copy put in is the same in the eight and the package's is checked by inline.py --check (CI and release.sh)
ok(all("from context_core.compat import (" in b and "def registro_personas" not in b.split("# --- end of context_core ---")[1] for b in bs), "the eight scripts take who writes from context_core, without a copy of their own")
# open.py's block loads context_core; the cases test the package, which is what runs
exec(bs[0], {"re": re, "__file__": str(sites[0])}); cuentas, colaboran_en = sys.modules["context_core.compat"].cuentas, sys.modules["context_core.compat"].colaboran_en
ok(cuentas("ana@x.com")[:2] == ({"ana@x.com"}, set()) and cuentas("ana@x.com")[2] is None, "a single account is still the owner's, without a warning")
ok(cuentas("Ana@X.com · colabora: b@x.com, c+1@sub.x.com")[:2] == ({"ana@x.com"}, {"b@x.com", "c+1@sub.x.com"}), "owner and collaborators, without capitals, with «+» and subdomains")
for v in ("colaboradora:", "colaborador:", "colabora", "colaboran:", "Colaboración:", "co-labora:"):
    owners, collab, warning = cuentas(f"ana@x.com · {v} carla@x.com")
    ok(owners == {"ana@x.com"} and collab == {"carla@x.com"} and (v == "colaboran:" or warning), f"«{v}» does not make a collaborator an owner" + ("" if v == "colaboran:" else ", and warns"))
owners, collab, warning = cuentas("ana@x.com y luis@x.com")
ok(owners == set() and warning, "two e-mails without «colabora:»: nobody is owner, and it warns")
ok(cuentas("ana@")[0] == set(), "an incomplete account is nobody's")
ok(cuentas("o'brien@x.com")[0] == {"o'brien@x.com"} and cuentas("ana@empresa")[0] == {"ana@empresa"}, "e-mails with an apostrophe and domains without a dot")
q = "Dueño: Ana\nColabora: Dani (dani@x.com)\n- **Colabora:** Eva (eva@x.com)\nColabora : Fer (fer@x.com)\nConsumen esto: Luis (luis@x.com)"
ok(colaboran_en(q) == {"dani@x.com", "eva@x.com", "fer@x.com"}, "every «Colabora:» line, with a bullet, bold or a space; «Consumen esto» gives no permission")
met = (PL / "metodo.md").read_text(encoding="utf-8")
ok(not re.search(r"^#{3,} 20\d\d-", met, re.M), "metodo.md: the record examples keep their «## AAAA-MM-DD» inside the code blocks")
print("\n" + ("All good." if not failures else f"{failures} failure(s)."))
sys.exit(1 if failures else 0)
