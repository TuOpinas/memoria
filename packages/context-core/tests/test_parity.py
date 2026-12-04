"""The package parses like the scripts. Takes the functions out of build_view.py (the board's generator, the widest
reader of the method), runs them and the package on every file of the test root in its three forms, and compares.
When a script moves onto the package (step 0, task 3) its copy goes away and this test keeps the other copies honest
until they go too. What the scripts already take from the package (who writes, the restricted cell and row, the first
paragraph, the archives) is compared with its 1.25.1 copy in test_compat.py and test_access.py, not here."""
import pathlib, re, sys, unittest, unicodedata, datetime, os

CORE = pathlib.Path(__file__).resolve().parents[1]
LIB = CORE.parent.parent / "plugins" / "decisionbits-local" / "lib"   # the package lives inside the plugin since P58
REPO = CORE.parent.parent
sys.path[:0] = [str(LIB), str(REPO / "tests")]

from context_core import parse  # noqa: E402
import common  # noqa: E402

GEN = REPO / "plugins" / "decisionbits-local" / "skills" / "board" / "build_view.py"
NAMES = ["fecha_valida", "fechas_en", "frontmatter", "seccion", "bullets", "clave_nombre", "_titulo", "cuentas",
         "registro_personas", "persona", "nombres_de", "restringida_celda", "prioridades_area", "parse_decisiones",
         "ref_decision", "parse_sesiones", "parse_indice_proyectos", "colaboran_en", "cuentas_de_nombres",
         "altas_provisionales"]


REF = pathlib.Path(__file__).resolve().parent / "reference" / "quien_escribe_1_25_1.py"
WHO = {"clave_nombre", "_titulo", "cuentas", "registro_personas", "persona", "nombres_de", "colaboran_en",
       "cuentas_de_nombres", "altas_provisionales", "restringida_celda"}
RULES = pathlib.Path(__file__).resolve().parent / "reference" / "reglas_1_25_1.py"


def script_functions():
    """The parsing functions of build_view.py, and «quién escribe» from its 1.25.1 copy (the scripts now take it from
    the package, so comparing against them would compare the package with itself)."""
    src = GEN.read_text(encoding="utf-8")
    from context_core import rules
    # what the board's parser already takes from the package (1.26.8: the maintenance trace)
    ns = {"re": re, "unicodedata": unicodedata, "datetime": datetime, "os": os,
          "es_mantenimiento": rules.is_maintenance, "arreglados": rules.maintenance_files}
    exec(REF.read_text(encoding="utf-8"), ns)
    exec(RULES.read_text(encoding="utf-8"), ns)
    for n in NAMES:
        if n not in WHO:
            exec(re.search(rf"^def {n}\(.*?(?=^\S)", src, re.M | re.S).group(0), ns)
    return ns


S = script_functions()
ROOTS = {}


def setUpModule():
    ROOTS["1.21"] = common.RAIZ
    ROOTS["1.22"] = common.raiz_migrada()[0]
    ROOTS["1.25"] = common.raiz_125()[0]


def files(root, name):
    return [p for p in root.rglob(name) if "restringido" not in p.parts]


def ref_tuple(r):
    return (r.project, r.id) if r and r.project else None


class Parity(unittest.TestCase):
    def test_decisions(self):
        for v, root in ROOTS.items():
            for f in files(root, "decisiones*.md"):
                t = f.read_text(encoding="utf-8")
                old, new = S["parse_decisiones"](t), parse.decisions(t)
                with self.subTest(form=v, file=str(f.relative_to(root))):
                    self.assertEqual([(d["id"], d["fecha"], d["titulo"], d["decidio"], d["porque"], d["descartamos"],
                                       d["afecta"], d.get("tipo", "decision").replace("cuestionamiento", "challenge"),
                                       bool(d.get("por_confirmar"))) for d in old],
                                     [(d.id, d.date, d.title, d.decided_by, d.why, d.discarded, d.affects, d.kind,
                                       d.pending_confirmation) for d in new])
                    self.assertEqual([S["ref_decision"](d.get("responde", ""))[0] and S["ref_decision"](d["responde"]) for d in old],
                                     [ref_tuple(d.responds_to) for d in new])

    def test_sessions(self):
        for v, root in ROOTS.items():
            for f in files(root, "sesiones*.md"):
                t = f.read_text(encoding="utf-8")
                old, new = S["parse_sesiones"](t), parse.sessions(t)
                with self.subTest(form=v, file=str(f.relative_to(root))):
                    self.assertEqual([(e["n"], e["fecha"], e["titulo"], e["trabajamos"], e["avances"], e["pendiente"],
                                       e.get("quien", ""), e.get("escribio", []), e.get("publico", [])) for e in old],
                                     [(e.n, e.date, e.title, e.topic, e.progress, e.pending, e.by, e.wrote, e.published)
                                      for e in new])

    def test_area_index_and_priorities(self):
        for v, root in ROOTS.items():
            for f in files(root, "area.md"):
                t = f.read_text(encoding="utf-8")
                old, new = S["parse_indice_proyectos"](t), parse.project_index(t)
                with self.subTest(form=v, file=str(f.relative_to(root))):
                    self.assertEqual({k: (x["descripcion"], {s: (e["descripcion"], e["actualizado"]) for s, e in x["entregables"].items()}, x["notas"]) for k, x in old.items()},
                                     {k: (x.description, {s: (e["description"], e["updated"]) for s, e in x.deliverables.items()}, x.notes) for k, x in new.items()})
                    self.assertEqual(S["prioridades_area"](parse.frontmatter(t)[1]), parse.area_priorities(parse.frontmatter(t)[1]))

    def test_frontmatter(self):
        for v, root in ROOTS.items():
            for f in files(root, "*.md"):
                t = f.read_text(encoding="utf-8")
                with self.subTest(form=v, file=str(f.relative_to(root))):
                    self.assertEqual(S["frontmatter"](t), parse.frontmatter(t))


if __name__ == "__main__":
    unittest.main()
