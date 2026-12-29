"""Tests for the archive confirmation workflow."""

import importlib
import sys
import unittest
from io import StringIO
from unittest.mock import MagicMock, patch

with patch.object(sys, "argv", ["gdrive_archive.py"]):
    gdrive_archive = importlib.import_module("gdrive_archive")


class ArchiveConfirmationTest(unittest.TestCase):
    """Verify that users can review files before archiving them."""

    def test_file_names_are_displayed_before_confirmation(self):
        """The confirmation prompt appears only after the file names."""
        files = [
            {"id": "one", "name": "first.txt"},
            {"id": "two", "name": "second.txt"},
        ]
        credentials = MagicMock()
        service = MagicMock()
        output = StringIO()

        def confirm(_prompt):
            displayed = output.getvalue()
            self.assertIn("first.txt", displayed)
            self.assertIn("second.txt", displayed)
            return ""

        with (
            patch.object(gdrive_archive.signal, "signal"),
            patch.object(gdrive_archive, "get_credentials", return_value=credentials),
            patch.object(gdrive_archive.discovery, "build", return_value=service),
            patch.object(gdrive_archive, "get_files", return_value=files),
            patch.object(gdrive_archive, "archive_files") as archive_files,
            patch("builtins.input", side_effect=confirm),
            patch("sys.stdout", output),
        ):
            gdrive_archive.main()

        archive_files.assert_called_once_with(service, files)

    def test_archive_files_updates_each_file(self):
        """Every selected file is moved to trash exactly once."""
        files = [
            {"id": "one", "name": "first.txt"},
            {"id": "two", "name": "second.txt"},
        ]
        service = MagicMock()

        gdrive_archive.archive_files(service, files)

        update = service.files.return_value.update
        self.assertEqual(update.call_count, 2)
        update.assert_any_call(fileId="one", body={"trashed": True})
        update.assert_any_call(fileId="two", body={"trashed": True})
        self.assertEqual(update.return_value.execute.call_count, 2)


if __name__ == "__main__":
    unittest.main()
