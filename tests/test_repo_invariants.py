"""Release and packaging rules that used to live as prose in the agent instructions."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "timesheetorg"


def literal(path, name):
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(f"{name} not found in {path}")


class ReleaseIdentityTests(unittest.TestCase):
    def test_version_lives_only_in_version_py(self):
        version = literal(APP / "version.py", "VERSION")
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        sources = [p for pattern in ("*.py", "*.spec", "*.bat", "*.ps1", "*.yml") for p in ROOT.rglob(pattern)
                   if ".git" not in p.parts and "tests" not in p.parts and p.name != "version.py"
                   and not {".scratch", "build", "dist"} & set(p.parts)]
        quoted = re.compile(r"""["']v?%s["']""" % re.escape(version))
        offenders = [str(p.relative_to(ROOT)) for p in sources if quoted.search(p.read_text(encoding="utf-8", errors="ignore"))]
        self.assertEqual(offenders, [], "bump timesheetorg/version.py only; read VERSION instead of hard-coding it")

    def test_release_uploads_the_asset_the_updater_downloads(self):
        exe = literal(APP / "version.py", "EXECUTABLE_NAME")
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn(f"files: timesheetorg/dist/{exe}", workflow, "the updater downloads version.EXECUTABLE_NAME")

    def test_release_tag_must_match_version(self):
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn('test "$GITHUB_REF_NAME" = "v$version"', workflow)


class PackagingTests(unittest.TestCase):
    def test_every_imported_qt_module_is_bundled(self):
        spec = ast.parse((APP / "timetracker.spec").read_text(encoding="utf-8"))
        call = next(n for n in ast.walk(spec) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Analysis")
        lists = {k.arg: {e.value for e in k.value.elts if isinstance(e, ast.Constant)}
                 for k in call.keywords if k.arg in ("hiddenimports", "excludes") and isinstance(k.value, ast.List)}
        imported = set()
        for source in APP.glob("*.py"):
            for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("PyQt5.Qt"):
                    imported.add(node.module)
                elif isinstance(node, ast.ImportFrom) and node.module == "PyQt5":
                    imported.update(f"PyQt5.{a.name}" for a in node.names if a.name.startswith("Qt"))
        self.assertEqual(sorted(imported - lists["hiddenimports"]), [], "add to hiddenimports in timetracker.spec")
        self.assertEqual(sorted(imported & lists["excludes"]), [], "remove from excludes in timetracker.spec")

    def test_main_installs_excepthook(self):
        tree = ast.parse((APP / "timesheet_tracker_New_v9.py").read_text(encoding="utf-8"))
        main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main")
        targets = [ast.unparse(t) for n in ast.walk(main) if isinstance(n, ast.Assign) for t in n.targets]
        self.assertIn("sys.excepthook", targets, "without a hook, PyQt5 aborts the exe (0xC0000409, nothing logged) when a slot raises")


if __name__ == "__main__":
    unittest.main()
