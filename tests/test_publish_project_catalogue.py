import csv
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "Projects" / "publish_project_catalogue.ps1"


class PublishCatalogueTests(unittest.TestCase):
    def test_publish_waits_for_a_reader_to_release_the_catalogue(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "Export.csv"
            source.write_text('Project No - Title\n12345 - Updated bridge\n')
            target = root / "project_aliases.json"
            target.write_text('{"12345-": "Original bridge"}')
            with target.open("rb") as reader:
                release = threading.Timer(2, reader.close)
                release.start()
                try:
                    result = subprocess.run(
                        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
                         "-CsvPath", str(source), "-CataloguePath", str(target)],
                        capture_output=True, text=True, timeout=20,
                    )
                finally:
                    release.join()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Updated bridge"})
            backup = next((root / "Backups").glob("*.json"))
            self.assertEqual(json.loads(backup.read_text()), {"12345-": "Original bridge"})
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_persistent_reader_lock_preserves_catalogue_and_reports_how_to_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            source = root / "Export.csv"
            source.write_text('Project No - Title\n12345 - Updated bridge\n')
            target = root / "project_aliases.json"
            target.write_text('{"12345-": "Original bridge"}')
            with target.open("rb"):
                result = subprocess.run(
                    ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
                     "-CsvPath", str(source), "-CataloguePath", str(target)],
                    capture_output=True, text=True, timeout=20,
                )
            self.assertNotEqual(result.returncode, 0)
            diagnostic = " ".join(result.stderr.split())
            self.assertIn("The project catalogue is still in use", diagnostic)
            self.assertIn("previous catalogue has been kept", diagnostic)
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Original bridge"})
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_batch_uses_newest_download_and_accepts_dragged_path_with_spaces(self):
        with tempfile.TemporaryDirectory(prefix="catalogue workflow ") as tmp:
            root = Path(tmp)
            projects = root / "Projects"
            projects.mkdir()
            shutil.copy2(SCRIPT, projects / SCRIPT.name)
            batch = root / "Update projects.bat"
            shutil.copy2(SCRIPT.parents[1] / batch.name, batch)
            downloads = root / "Downloads"
            downloads.mkdir()
            older = downloads / "Export_old.csv"
            newer = downloads / "Export_new.csv"
            older.write_text('Project No - Title\n12345 - Older name\n')
            newer.write_text('Project No - Title\n12345 - Newest name\n')
            os.utime(older, (100, 100))
            env = dict(os.environ, USERPROFILE=str(root))
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", "call", str(batch)], input="", capture_output=True,
                text=True, env=env, timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            target = projects / "project_aliases.json"
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Newest name"})
            dragged = downloads / "A chosen export.csv"
            dragged.write_text('Project No - Title\n12345 - Chosen name\n')
            result = subprocess.run(
                ["cmd.exe", "/d", "/c", "call", str(batch), str(dragged)], input="", capture_output=True,
                text=True, env=env, timeout=20,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Chosen name"})

    def test_publish_refresh_and_invalid_input_preserve_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "Export.csv"
            target = root / "Projects" / "project_aliases.json"

            def publish(titles):
                with source.open("w", encoding="utf-8-sig", newline="") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(["Project No - Title", "Budget Total"])
                    writer.writerows((title, "1234") for title in titles)
                return subprocess.run(
                    ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT),
                     "-CsvPath", str(source), "-CataloguePath", str(target)],
                    capture_output=True, text=True, timeout=20,
                )

            result = publish(["12345 - Bridge", "23456 - School"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Bridge", "23456-": "School"})
            result = publish(["12345 - Updated bridge"])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(target.read_text()), {"12345-": "Updated bridge", "23456-": "School"})
            backup = next((target.parent / "Backups").glob("*.json"))
            self.assertEqual(json.loads(backup.read_text()), {"12345-": "Bridge", "23456-": "School"})
            previous = target.read_bytes()
            for invalid in (["Broken row"], ["12345 - First", "12345 - Conflicting"], []):
                result = publish(invalid)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(target.read_bytes(), previous)


if __name__ == "__main__":
    unittest.main()
