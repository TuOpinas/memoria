"""The lines inline.py puts in the scripts (P58): each script finds the one copy of context_core, in the plugin's lib/ or
beside it when preparar.py downloaded it, and never an installed context_core first. Each case runs in its own Python."""
import os, pathlib, shutil, subprocess, sys, tempfile, unittest

CORE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE))

import inline  # noqa: E402

PY = "import context_core, sys; print(context_core.__file__)"


def script(at: pathlib.Path, body: str = PY, shell: bool = False) -> pathlib.Path:
    at.parent.mkdir(parents=True, exist_ok=True)
    at.write_text(inline.region(shell) + "\n" + body + "\n", encoding="utf-8")
    return at


def run(path, *, pythonpath="", env_extra=None, stdin=False):
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": pythonpath, **(env_extra or {})}
    if stdin:
        r = subprocess.run([sys.executable, "-"], input=path.read_text(encoding="utf-8"), capture_output=True, text=True,
                           cwd=tempfile.gettempdir(), env=env)
    else:
        r = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, cwd=tempfile.gettempdir(), env=env)
    return r.returncode, r.stdout + r.stderr


class Lines(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_every_script_is_up_to_date(self):
        self.assertEqual(inline.main(["--check"]), 0)
        for p in inline.SCRIPTS:
            t = p.read_text(encoding="utf-8")
            with self.subTest(script=p.name):
                self.assertEqual(t.count(inline.BEGIN), 1)
                self.assertNotIn("exec(compile(", t)      # no copy of the package travels inside a script any more

    def test_from_the_plugin(self):
        # a skill's script, two levels under the plugin, takes lib/
        plugin = self.tmp / "plugin"
        shutil.copytree(inline.PACKAGE, plugin / "lib" / "context_core")
        rc, out = run(script(plugin / "skills" / "session" / "x.py"))
        self.assertEqual(rc, 0, out)
        self.assertIn(str(plugin / "lib" / "context_core"), out)

    def test_downloaded_alone(self):
        # preparar.py puts context_core/ beside the script
        dest = self.tmp / "memoria"
        shutil.copytree(inline.PACKAGE, dest / "context_core")
        rc, out = run(script(dest / "abrir.py"))
        self.assertEqual(rc, 0, out)
        self.assertIn(str(dest / "context_core"), out)

    def test_verificar_reads_its_folder_from_the_shell(self):
        root = self.tmp / "plugin"
        shutil.copytree(inline.PACKAGE, root / "lib" / "context_core")
        src = script(self.tmp / "stdin.py", shell=True)
        rc, out = run(src, stdin=True, env_extra={"CONTEXT_CORE_DIR": str(root)})
        self.assertEqual(rc, 0, out)
        self.assertIn(str(root / "lib" / "context_core"), out)

    def test_missing_says_how_to_get_it(self):
        rc, out = run(script(self.tmp / "solo" / "abrir.py"))
        self.assertNotEqual(rc, 0)
        self.assertIn("download it with preparar.py", out)

    def test_an_installed_context_core_never_wins(self):
        other = self.tmp / "site"
        (other / "context_core").mkdir(parents=True)
        (other / "context_core" / "__init__.py").write_text("raise SystemExit('the installed one loaded')\n")
        dest = self.tmp / "memoria"
        shutil.copytree(inline.PACKAGE, dest / "context_core")
        rc, out = run(script(dest / "abrir.py"), pythonpath=str(other))
        self.assertEqual(rc, 0, out)
        self.assertNotIn("installed one", out)

    def test_real_scripts_import_from_the_plugin(self):
        # the session's scripts run from the repository as they will from the installed plugin
        for p in inline.SCRIPTS:
            if p.suffix != ".py":
                continue
            with self.subTest(script=p.name):
                r = subprocess.run([sys.executable, "-c",
                                    "import runpy, sys; sys.argv = ['x', '--help']; "
                                    f"src = open({str(p)!r}, encoding='utf-8').read(); "
                                    "a = src.index('# --- context_core'); b = src.index('# --- end of context_core ---'); "
                                    f"exec(compile(src[a:b], {str(p)!r}, 'exec'), {{'__file__': {str(p)!r}}}); "
                                    "import context_core.compat; print(context_core.__file__)"],
                                   capture_output=True, text=True, cwd=tempfile.gettempdir(),
                                   env={"PATH": "/usr/bin:/bin"})
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue(r.stdout.strip().startswith(str(inline.PACKAGE)), r.stdout)

    def test_unlisted_scripts_are_caught(self):
        self.assertEqual(inline.unlisted(), [])


if __name__ == "__main__":
    unittest.main()
