"""The usage counter's switch in guia.md (P78): «Contador de uso: no» turns it off however a person copies the line, and
nothing else does."""
import pathlib, sys, unittest

CORE = pathlib.Path(__file__).resolve().parents[1]
LIB = CORE.parent.parent / "plugins" / "decisionbits-local" / "lib"
sys.path[:0] = [str(LIB)]

from context_core import usage  # noqa: E402


class TurnedOff(unittest.TestCase):
    def test_turns_it_off(self):
        for line in ["Contador de uso: no", "contador de uso: NO", "- **Contador de uso:** no", "* Contador de uso: no",
                     "«Contador de uso: no»", "“Contador de uso: no”", '"Contador de uso: no"',
                     "`Contador de uso: no`", "> Contador de uso: no", "1. Contador de uso: no",
                     "**Contador de uso**: `no`"]:
            with self.subTest(line=line):
                self.assertTrue(usage.turned_off("# Org\n\nTexto.\n\n" + line + "\n"))

    def test_leaves_it_on(self):
        for text in ["", "# Org\n", "Contador de uso: sí", "Contador de uso: nosotros", "El contador de uso: no lo apagues",
                     "Texto con Contador de uso: no en medio"]:
            with self.subTest(text=text):
                self.assertFalse(usage.turned_off(text))


if __name__ == "__main__":
    unittest.main()
