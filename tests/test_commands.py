"""Focused tests for project source backup and restore."""
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import skills.commands as commands


class ProjectCodeBackupTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.project_root = Path(self.temp_dir.name)
        self.backup_dir = self.project_root / "backups"
        self.project_root_patch = patch.object(
            commands, "PROJECT_ROOT", self.project_root
        )
        self.backup_dir_patch = patch.object(
            commands, "BACKUP_DIR", str(self.backup_dir)
        )
        self.project_root_patch.start()
        self.backup_dir_patch.start()
        self.addCleanup(self.project_root_patch.stop)
        self.addCleanup(self.backup_dir_patch.stop)

    def test_backup_restores_all_project_sources_and_skips_environment(self):
        source_dir = self.project_root / "core"
        source_dir.mkdir()
        entry = self.project_root / "main.py"
        module = source_dir / "module.py"
        entry.write_text("VALUE = 1\n", encoding="utf-8")
        module.write_text("VALUE = 2\n", encoding="utf-8")
        environment = self.project_root / ".venv"
        environment.mkdir()
        (environment / "ignored.py").write_text("IGNORE = True\n", encoding="utf-8")

        archive_path = Path(commands.create_project_code_backup())
        with zipfile.ZipFile(archive_path) as archive:
            self.assertEqual(set(archive.namelist()), {"main.py", "core/module.py"})

        entry.write_text("VALUE = 10\n", encoding="utf-8")
        module.write_text("VALUE = 20\n", encoding="utf-8")
        commands.restore_last_project_code_backup()

        self.assertEqual(entry.read_text(encoding="utf-8"), "VALUE = 1\n")
        self.assertEqual(module.read_text(encoding="utf-8"), "VALUE = 2\n")

    def test_restore_rejects_archive_paths_outside_project(self):
        self.backup_dir.mkdir()
        malicious_archive = self.backup_dir / "pet_code_backup_99999999.zip"
        for member_name in ("../outside.py", r"..\outside_windows.py"):
            with zipfile.ZipFile(malicious_archive, "w") as archive:
                archive.writestr(member_name, "VALUE = 1\n")

            with self.assertRaises(ValueError):
                commands.restore_last_project_code_backup()

        self.assertFalse((self.project_root.parent / "outside.py").exists())
        self.assertFalse((self.project_root.parent / "outside_windows.py").exists())


if __name__ == "__main__":
    unittest.main()
