"""The development kit's reading (1.27): the «Desarrollo» section and the missing pieces
(tecnologia/metodologia-desarrollo#2026-11-18-4 and #2026-11-19-2)."""
import pathlib, re, sys, unicodedata, unittest

CORE = pathlib.Path(__file__).resolve().parents[1]
LIB = CORE.parent.parent / "plugins" / "decisionbits-local" / "lib"   # the package lives inside the plugin since P58
sys.path[:0] = [str(LIB)]

from context_core import development as dev, dev_view, parse  # noqa: E402

PROYECTO = """---
estado: vigente
actualizado: 2026-12-01
---

# Servidor

## Estatus
2026-12-01 · **En curso.**

## Quién participa
Responsable: Ana Pérez (shared-memory)
Colabora: Ana López (ana@acme.mx)

## Desarrollo
Repositorios: decisionbits/work-memory · `TuOpinas/memoria`
Diseño: shared-memory/product-design/entregables/diseno.md
Prototipos: shared-memory/product-design/entregables/prototipo.html · https://claude.ai/artifact/abc
Acepta: Luisa Gómez (luisa@ejemplo.test)
Construye: Ana Pérez (ana@ejemplo.test, @ana-perez) · Ana López (ana@acme.mx, @analopez)
Audita: Ana Pérez (ana@ejemplo.test, @ana-perez)
"""

# a section from before 2.0.0, as plugin-memoria and product-design have it today
VIEJA = """## Desarrollo
Repositorios: decisionbits/plugins
Configuración de plataforma: shared-memory/plugin-memoria/entregables/configuracion.md
Configuración de repositorios: shared-memory/plugin-memoria/entregables/configuracion.md
Diseño: shared-memory/plugin-memoria/entregables/diseno.md
Plan: shared-memory/plugin-memoria/entregables/plan.md
Seguimiento: por crear
Paso a Prod: unir el pull request de versión, con el sí
Acepta: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx, @juanjo-jimenez-alfaro)
Audita: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx, @juanjo-jimenez-alfaro)
Construye: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx, @juanjo-jimenez-alfaro)
Administra: Juanjo Jiménez-Alfaro (juanjo@tuopinas.mx, @juanjo-jimenez-alfaro)
Modelos: por defecto
"""


def strip_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


class Section(unittest.TestCase):
    def test_reads_every_line(self):
        s = dev.seccion_desarrollo(PROYECTO)
        self.assertTrue(s.found)
        self.assertEqual(s.repositories, ["decisionbits/work-memory", "TuOpinas/memoria"])
        self.assertEqual(s.paths, {dev.DESIGN: "shared-memory/product-design/entregables/diseno.md"})
        self.assertEqual(s.prototypes, ["shared-memory/product-design/entregables/prototipo.html", "https://claude.ai/artifact/abc"])
        self.assertEqual([p.name for p in s.roles["Construye"]], ["Ana Pérez", "Ana López"])
        self.assertEqual(s.roles["Construye"][1].user, "analopez")
        self.assertEqual(s.roles["Audita"][0].email, "ana@ejemplo.test")
        self.assertEqual(s.unknown, [])
        self.assertEqual(s.warnings, [])

    def test_fixed_paths_with_the_project(self):
        s = dev.development_section(PROYECTO, "shared-memory/product-design")
        self.assertEqual(s.paths[dev.PLAN], "shared-memory/product-design/entregables/plan.md")
        self.assertEqual(s.paths[dev.ARCHITECTURE], "shared-memory/product-design/entregables/arquitectura.md")
        self.assertEqual(s.paths[dev.FOLLOW_UP], "shared-memory/product-design/entregables/seguimiento.md")
        self.assertEqual(s.paths[dev.PLATFORM], "shared-memory/product-design/entregables/configuracion.md")
        self.assertEqual(sorted(s.defaults), sorted(dev.FIXED_PATHS))

    def test_old_lines_keep_their_path_and_other_keys_are_ignored(self):
        s = dev.development_section(VIEJA.replace("Plan: shared-memory/plugin-memoria/entregables/plan.md",
                                                  "Plan: shared-memory/product-design/entregables/development-plan.md"),
                                    "shared-memory/plugin-memoria")
        self.assertEqual(s.paths[dev.PLAN], "shared-memory/product-design/entregables/development-plan.md")
        self.assertEqual(s.paths[dev.FOLLOW_UP], "shared-memory/plugin-memoria/entregables/seguimiento.md")   # «por crear»
        self.assertIn(dev.FOLLOW_UP, s.defaults)
        self.assertNotIn(dev.PLAN, s.defaults)
        self.assertEqual(s.warnings, [])
        self.assertEqual(s.unknown, ["Paso a Prod: unir el pull request de versión, con el sí",
                                     "Modelos: por defecto"])
        # P67 (tecnologia/metodologia-desarrollo#2026-12-01-6): «Administra» is an optional role again
        self.assertEqual([x.email for x in s.roles["Administra"]], ["juanjo@tuopinas.mx"])

    def test_person_without_github_user(self):
        p = dev.seccion_desarrollo(PROYECTO).roles["Acepta"][0]
        self.assertEqual((p.name, p.email, p.user), ("Luisa Gómez", "luisa@ejemplo.test", ""))

    def test_keys_without_accents_nfd_and_case(self):
        cases = {
            "sin acentos": strip_accents(PROYECTO),
            "NFD": unicodedata.normalize("NFD", PROYECTO),
            "mayúsculas": PROYECTO.replace("Diseño:", "DISEÑO:").replace("Prototipos:", "prototipos:"),
            "viñetas y negrita": PROYECTO.replace("Diseño:", "- **Diseño:**").replace("Acepta:", "* Acepta:"),
        }
        for name, text in cases.items():
            with self.subTest(name):
                s = dev.development_section(text)
                self.assertTrue(s.found)
                self.assertEqual(len(s.present), 6, s.unknown)
                self.assertTrue(s.paths[dev.DESIGN].endswith(strip_accents("diseno.md")))

    def test_no_section_is_not_development(self):
        text = PROYECTO.split("## Desarrollo")[0]
        s = dev.development_section(text, "a/b")
        self.assertFalse(s.found)
        self.assertEqual(s.paths, {})
        self.assertEqual(dev.missing_pieces(s, lambda p: False), [])

    def test_prototypes_no_aplica(self):
        # F11's review: a project with no screens (an API, a CLI) says «no aplica», and nothing is missing
        import re as _re
        texto = _re.sub(r"^Prototipos:.*$", "Prototipos: no aplica", PROYECTO, flags=_re.M)
        s = dev.development_section(texto)
        self.assertEqual(s.prototypes, [])
        self.assertNotIn(dev.PROTOTYPES, [m.key for m in dev.missing_pieces(s, lambda p: True)])

    def test_duplicates(self):
        s = dev.development_section(PROYECTO + "Diseño: otra/ruta.md\n")
        self.assertEqual(s.paths[dev.DESIGN], "shared-memory/product-design/entregables/diseno.md")
        self.assertTrue(any("dos veces" in w for w in s.warnings))

    def test_github_link_in_repositories(self):
        s = dev.development_section(PROYECTO.replace("decisionbits/work-memory", "https://github.com/decisionbits/work-memory.git"))
        self.assertEqual(s.repositories, ["decisionbits/work-memory", "TuOpinas/memoria"])
        self.assertEqual(s.warnings, [])

    def test_bad_values_warn(self):
        s = dev.development_section(PROYECTO.replace("decisionbits/work-memory", "work-memory")
                                    .replace("(luisa@ejemplo.test)", "(luisa en ejemplo)"))
        self.assertEqual(s.repositories, ["TuOpinas/memoria"])
        self.assertTrue(any("work-memory" in w for w in s.warnings))
        self.assertTrue(any("luisa en ejemplo" in w for w in s.warnings))

    def test_section_stops_at_next_heading_and_ignores_fences(self):
        text = PROYECTO + "\n## Otra\nDiseño: no/es/de/aqui.md\n"
        self.assertEqual(dev.development_section(text).paths[dev.DESIGN], "shared-memory/product-design/entregables/diseno.md")
        fenced = PROYECTO.replace("## Desarrollo", "```\n## Desarrollo\nDiseño: ejemplo.md\n```\n\n## Desarrollo", 1)
        self.assertEqual(dev.development_section(fenced).paths[dev.DESIGN], "shared-memory/product-design/entregables/diseno.md")

    def test_quien_participa_does_not_take_the_section(self):
        # open.py, close.py and verify.sh cut «Quién participa» at the next «## » (the doubt of the kit's first
        # review): a «Desarrollo» after it does not leak its people into the project's collaborators
        resp, coll, _, raw = parse.who_takes_part(parse.frontmatter(PROYECTO)[1])
        self.assertEqual(resp, "Ana Pérez")
        self.assertNotIn("Construye", raw)
        self.assertNotIn("analopez", raw)
        self.assertEqual(parse.section(PROYECTO, "Quién participa").count("\n"), 1)


class Missing(unittest.TestCase):
    EXIST = {"shared-memory/product-design/entregables/diseno.md", "shared-memory/product-design/entregables/prototipo.html"}

    def missing(self, text, exist=None):
        exist = self.EXIST if exist is None else exist
        return [(m.key, m.reason) for m in dev.piezas_faltantes(dev.seccion_desarrollo(text), lambda p: p in exist)]

    def test_complete(self):
        self.assertEqual(self.missing(PROYECTO), [])

    def test_an_old_section_is_only_told_about_its_prototypes(self):
        exist = {"shared-memory/plugin-memoria/entregables/diseno.md"}
        self.assertEqual(self.missing(VIEJA, exist), [("Prototipos", "sin línea")])

    def test_cases(self):
        cases = [
            ("diseño ausente", PROYECTO.replace("Diseño: shared-memory/product-design/entregables/diseno.md\n", ""), None,
             [("Diseño", "sin línea")]),
            ("diseño que no está", PROYECTO, self.EXIST - {"shared-memory/product-design/entregables/diseno.md"},
             [("Diseño", "no existe")]),
            ("prototipo que no está; un enlace no se comprueba", PROYECTO,
             self.EXIST - {"shared-memory/product-design/entregables/prototipo.html"}, [("Prototipos", "no existe")]),
            ("prototipos por crear", PROYECTO.replace(
                "Prototipos: shared-memory/product-design/entregables/prototipo.html · https://claude.ai/artifact/abc",
                "Prototipos: por crear"), None, [("Prototipos", "por crear")]),
            ("rol vacío", PROYECTO.replace("Acepta: Luisa Gómez (luisa@ejemplo.test)", "Acepta:"), None,
             [("Acepta", "vacía")]),
            ("repositorios por crear", PROYECTO.replace("Repositorios: decisionbits/work-memory · `TuOpinas/memoria`",
                                                        "Repositorios: Por Crear"), None, [("Repositorios", "por crear")]),
        ]
        for name, text, exist, want in cases:
            with self.subTest(name):
                self.assertEqual(self.missing(text, exist), want)

    def test_audit_and_receives_are_optional(self):
        # «Audita: nadie» is a value; «Audita» and «Recibe» count neither without their line nor empty (2.0.0)
        audit = "Audita: Ana Pérez (ana@ejemplo.test, @ana-perez)"
        for nobody in ("nadie", "Nadie", "NADIE"):
            with self.subTest(nobody):
                text = PROYECTO.replace(audit, f"Audita: {nobody}")
                self.assertEqual(dev.seccion_desarrollo(text).roles["Audita"], [])
                self.assertEqual(self.missing(text), [])
        self.assertEqual(self.missing(PROYECTO.replace(audit, "Audita:")), [])
        self.assertEqual(self.missing(PROYECTO.replace(audit + "\n", "")), [])
        self.assertEqual(self.missing(PROYECTO + "Recibe:\n"), [])
        s = dev.seccion_desarrollo(PROYECTO + "Recibe: Ana López (ana@cliente.mx)\n")
        self.assertEqual([(p.name, p.email) for p in s.roles["Recibe"]], [("Ana López", "ana@cliente.mx")])
        # «nadie» is only Audita's: in another role it is read as written
        self.assertEqual(dev.seccion_desarrollo(PROYECTO + "Recibe: nadie\n").roles["Recibe"][0].name, "nadie")


class FollowUpView(unittest.TestCase):
    """The board with the fixed follow-up path: no file yet is «no follow-up», not an error (2.0.0, P52)."""

    def test_no_follow_up_yet(self):
        s = dev.development_section(PROYECTO, "shared-memory/product-design")
        v = dev_view.development_view(s, lambda p: None)
        self.assertIn({"parte": "seguimiento", "texto": "aún no hay seguimiento: las piezas salen sin estado"}, v["avisos"])
        self.assertFalse(any(a["parte"] == "seguimiento" and "no se pudo leer" in a["texto"] for a in v["avisos"]))

    def test_the_architecture_carries_the_tables(self):
        # 2.0.0: the design keeps what it is for, and its architecture the tables the drawings read
        s = dev.development_section(PROYECTO, "shared-memory/product-design")
        design = "# Diseño\n\n## Objetivo\nUno.\n"
        arch = ("---\nestado: vigente\n---\n\n# Arquitectura\n\n## Componentes\n| Componente | Qué hace | Dónde vive | Conecta con |\n"
                "|---|---|---|---|\n| API | sirve | a/b | |\n")
        files = {s.paths[dev.DESIGN]: design, s.paths[dev.ARCHITECTURE]: arch}
        v = dev_view.development_view(s, files.get)
        self.assertEqual([c["nombre"] for c in v["diseno"]["componentes"]], ["API"])
        self.assertEqual(v["diseno"]["objetivo"], "Uno.")


class PieceIdentifier(unittest.TestCase):
    """A piece whose identifier ends in a letter (review of 1.30.0, finding 3): read as its own piece."""
    PLAN = ("## Fases\n| Fase | Qué podrá hacer quién | Versión | Listo cuando |\n|---|---|---|---|\n| F1 · Uno | x | 1.0.0 | x |\n\n"
            "## Piezas\n| Pieza | Fase | Qué entrega |\n|---|---|---|\n| P02 · Lista | F1 | a |\n| P02a · Filtro | F1 | b |\n\n"
            "## Hecha cuando\n### P02 · Lista\nAprobó: Ana Pérez, 2026-11-20\n- **Lista** se ve\n\n"
            "### P02a · Filtro\nAprobó: pendiente\n- **Filtro** filtra\n")

    def test_p02a(self):
        plan, warnings = dev_view.read_plan(self.PLAN)
        self.assertEqual(warnings, [])
        self.assertEqual([p["id"] for p in plan["piezas"]], ["P02", "P02a"])
        self.assertEqual(plan["fases"][0]["piezas"], ["P02", "P02a"])
        p02, p02a = plan["piezas"]
        self.assertEqual([e["titulo"] for e in p02["escenarios"]], ["Lista"])
        self.assertEqual([e["titulo"] for e in p02a["escenarios"]], ["Filtro"])
        self.assertEqual(p02a["aprobo"], "")
        seg = "## 2026-11-25\n| Pieza | Estado |\n|---|---|\n| p02A | En curso |\n"
        self.assertEqual(dev_view.read_follow_up(seg), ("2026-11-25", {"P02a": "En curso"}))
        self.assertTrue(re.fullmatch(dev_view.PIECE_ID, "H22a"))



if __name__ == "__main__":
    unittest.main()
