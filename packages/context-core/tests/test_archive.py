"""The reserved folder `_ARCHIVO` (2.0.0, P68): logical paths, where a reader looks, where a move goes, closure kinds."""
import os
import pathlib
import tempfile
import unittest

from context_core import archive as a


class Paths(unittest.TestCase):
    def test_logical_drops_archive(self):
        self.assertEqual(a.logical_path("ventas/_ARCHIVO/feria/x.md"), "ventas/feria/x.md")
        self.assertEqual(a.logical_path("_ARCHIVO/eventos/_ARCHIVO/feria"), "eventos/feria")

    def test_candidates_in_place_first(self):
        self.assertEqual(a.physical_candidates("ventas/feria")[:2], ["ventas/feria", "ventas/_ARCHIVO/feria"])
        self.assertEqual(a.physical_candidates("eventos"), ["eventos", "_ARCHIVO/eventos"])
        self.assertEqual(a.physical_candidates("eventos/area.md"), ["eventos/area.md", "_ARCHIVO/eventos/area.md"])
        self.assertIn("ventas/campana/entregables/_ARCHIVO/x.md", a.physical_candidates("ventas/campana/entregables/x.md"))
        self.assertEqual(a.physical_candidates("guia.md"), ["guia.md"])
        self.assertEqual(a.physical_candidates("base/contexto.md"), ["base/contexto.md"])

    def test_destinations(self):
        self.assertEqual(a.archive_destination("ventas/feria"), "ventas/_ARCHIVO/feria")
        self.assertEqual(a.archive_destination("eventos"), "_ARCHIVO/eventos")
        self.assertEqual(a.archive_destination("ventas/c/entregables/g/x.md"), "ventas/c/entregables/_ARCHIVO/g/x.md")
        self.assertEqual(a.archive_destination("_ARCHIVO/eventos/feria"), "_ARCHIVO/eventos/_ARCHIVO/feria")
        self.assertEqual(a.restore_destination("ventas/_ARCHIVO/feria"), "ventas/feria")
        with self.assertRaises(ValueError):
            a.archive_destination("ventas/_ARCHIVO/feria")

    def test_closure_kind(self):
        self.assertEqual(a.closure_kind("## Estatus\n2026-12-02 · **Proyecto terminado el 2026-12-02.**\n"), "finished")
        self.assertEqual(a.closure_kind("## Estatus\n2026-12-02 · **Proyecto archivado sin terminar el 2026-12-02.**\n"), "archived")
        self.assertIsNone(a.closure_kind("## Estatus\n2026-12-02 · **Sigue.**\n"))

    def test_area_row(self):
        self.assertTrue(a.area_row_archived("Archivada el 2026-10-15. Solo conserva…"))
        self.assertFalse(a.area_row_archived("Lo comercial"))

    def test_minimum(self):
        self.assertEqual(a.minimum_for_archive("1.32.5"), "1.32.5")
        self.assertEqual(a.minimum_for_archive("2.1.0"), "2.0.0")
        g = "# X\n\n## Versión mínima del plugin\n1.26.8. Con un plugin anterior…\n"
        self.assertIn("2.0.0. Con", a.with_minimum_at_least(g, "2.0.0"))
        self.assertEqual(a.with_minimum_at_least(g.replace("1.26.8", "2.1.0"), "2.0.0"), g.replace("1.26.8", "2.1.0"))
        self.assertIn("## Versión mínima del plugin\n2.0.0.", a.with_minimum_at_least("# X\n", "2.0.0"))


class OnDisk(unittest.TestCase):
    def test_resolve_and_move_is_a_rename(self):
        with tempfile.TemporaryDirectory() as d:
            r = pathlib.Path(d)
            (r / "ventas/feria/restringido").mkdir(parents=True)
            ino = os.stat(r / "ventas/feria").st_ino
            a.move(r, "ventas/feria", "ventas/_ARCHIVO/feria")
            self.assertEqual(os.stat(r / "ventas/_ARCHIVO/feria").st_ino, ino)
            self.assertEqual(a.resolve(r, "ventas/feria"), r / "ventas/_ARCHIVO/feria")
            (r / "ventas/feria").mkdir()
            with self.assertRaises(a.MoveRefused):
                a.move(r, "ventas/feria", "ventas/_ARCHIVO/feria")
            self.assertEqual([x[0] for x in a.project_dirs(r / "ventas")], ["feria", "feria"])

    def test_two_places_are_a_conflict(self):
        # fix 5 of F13's review: a stray folder beside the archived one is reported, not shadowed in silence
        with tempfile.TemporaryDirectory() as d:
            r = pathlib.Path(d)
            (r / "ventas/_ARCHIVO/feria").mkdir(parents=True)
            self.assertEqual(a.conflicts(r, "ventas/feria"), [])
            (r / "ventas/feria").mkdir()
            self.assertEqual(a.conflicts(r, "ventas/feria"), ["ventas/feria", "ventas/_ARCHIVO/feria"])
            self.assertEqual(a.conflicts(r, "ventas/feria/sesiones.md"), [])
            (r / "ventas/feria/sesiones.md").write_text("x")
            (r / "ventas/_ARCHIVO/feria/sesiones.md").write_text("y")
            self.assertEqual(a.conflicts(r, "ventas/feria/sesiones.md"),
                             ["ventas/feria/sesiones.md", "ventas/_ARCHIVO/feria/sesiones.md"])
            self.assertEqual(a.conflictos, a.conflicts)


class LeftOver(unittest.TestCase):
    def test_unused_helpers_are_gone(self):
        # fix 9 of F13's review: area_dirs, carpetas_de_areas and resolve's exists= had no caller
        for name in ("area_dirs", "carpetas_de_areas"):
            self.assertFalse(hasattr(a, name), name)
            self.assertNotIn(name, a.__all__)
        import inspect
        self.assertNotIn("exists", inspect.signature(a.resolve).parameters)


if __name__ == "__main__":
    unittest.main()
