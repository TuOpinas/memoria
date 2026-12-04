"""What load.py finds in `_ARCHIVO` (2.0.0, P68; fix 9 of F13's review): `_where` and the archived areas of `load_root`."""
import pathlib, sys, tempfile, unittest

CORE = pathlib.Path(__file__).resolve().parents[1]
LIB = CORE.parent.parent / "plugins" / "decisionbits-local" / "lib"
sys.path.insert(0, str(LIB))

from context_core.language import ES  # noqa: E402
from context_core.load import _where, load_root  # noqa: E402
from context_core.storage import FolderStorage  # noqa: E402

GUIA = """# Prueba · esta carpeta

## Áreas

| Área | Qué es | Responsable | Cuenta | Quién la lee | Acceso |
|---|---|---|---|---|---|
| `ventas/` | Ventas | Ana | ana@x.mx | Todo el equipo | Abierta |
| `eventos/` | Archivada el 2026-11-01. Los eventos | Ana | ana@x.mx | Todo el equipo | Abierta |

## Quién responde por qué

Contexto común: Ana (ana@x.mx).
"""

PROYECTO = "# {t}\n\n## Estatus\n2026-11-20 · **Proyecto terminado el 2026-11-20.**\n\n## Objetivo\nHacer.\n"


class ArchivedOnLoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = self.root = pathlib.Path(self.tmp.name)
        w = lambda rel, t: ((r / rel).parent.mkdir(parents=True, exist_ok=True), (r / rel).write_text(t, encoding="utf-8"))
        w("guia.md", GUIA)
        w("metodo.md", "# Método de trabajo · versión 2.0.0 · huella x\n")
        w("ventas/area.md", "# Ventas\n\n## Proyectos\n- `campana/` — la campaña.\n- `feria/` — la feria.\n")
        w("ventas/campana/proyecto.md", "# Campaña\n\n## Objetivo\nVender.\n")
        w("ventas/_ARCHIVO/feria/proyecto.md", PROYECTO.format(t="Feria"))
        w("_ARCHIVO/eventos/area.md", "# Eventos\n\n## Proyectos\n- `expo/` — la expo.\n")
        w("_ARCHIVO/eventos/_ARCHIVO/expo/proyecto.md", PROYECTO.format(t="Expo"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_where_finds_the_archived_folder(self):
        st = FolderStorage(self.root)
        self.assertEqual(_where(st, "ventas/feria", ES.project_file, ES), "ventas/_ARCHIVO/feria")
        self.assertEqual(_where(st, "ventas/campana", ES.project_file, ES), "ventas/campana")
        self.assertEqual(_where(st, "eventos", ES.area_file, ES), "_ARCHIVO/eventos")
        self.assertEqual(_where(st, "eventos/expo", ES.project_file, ES), "_ARCHIVO/eventos/_ARCHIVO/expo")
        self.assertEqual(_where(st, "ventas/nada", ES.project_file, ES), "ventas/nada")

    def test_load_root_keeps_slugs_without_archive(self):
        r = load_root(self.root, year=2026)
        self.assertEqual(sorted(a.slug for a in r.areas), ["eventos", "ventas"])
        self.assertEqual(sorted(p.slug for p in r.area("ventas").projects), ["campana", "feria"])
        self.assertEqual([p.slug for p in r.area("eventos").projects], ["expo"])
        self.assertIsNotNone(r.project("ventas/feria"))
        self.assertIsNotNone(r.project("eventos/expo"))
        for a in r.areas:
            self.assertNotIn("_ARCHIVO", a.slug)
            for p in a.projects:
                self.assertNotIn("_ARCHIVO", p.slug)


if __name__ == "__main__":
    unittest.main()
