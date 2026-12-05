import hashlib
import tempfile
import unittest
from pathlib import Path

from src.storage.local import LocalStorage


class TestLocalStorage(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.storage = LocalStorage(self.root / "lakehouse")

        self.source = self.root / "source.jsonl"
        self.content = b'{"asin": "B001", "rating": 5}\n'
        self.source.write_bytes(self.content)

        self.target = "bronze/products/all_beauty/test.jsonl"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_backend(self):
        self.assertEqual(self.storage.backend, "local")

    def test_upload(self):
        self.storage.upload(self.source, self.target)

        self.assertTrue(self.storage.exists(self.target))

        destination = self.storage.root_path / self.target
        self.assertEqual(destination.read_bytes(), self.content)

    def test_get_size(self):
        self.storage.upload(self.source, self.target)

        self.assertEqual(
            self.storage.get_size(self.target),
            len(self.content)
        )

    def test_get_checksum(self):
        self.storage.upload(self.source, self.target)

        expected = hashlib.sha256(self.content).hexdigest()

        self.assertEqual(
            self.storage.get_checksum(self.target),
            expected
        )

    def test_prevent_overwrite(self):
        self.storage.upload(self.source, self.target)

        with self.assertRaises(FileExistsError):
            self.storage.upload(self.source, self.target)

    def test_invalid_path(self):
        with self.assertRaises(ValueError):
            self.storage.exists("../../outside.jsonl")

    def test_missing_file(self):
        self.assertFalse(self.storage.exists(self.target))

    def test_failed_upload(self):
        missing_source = self.root / "missing.jsonl"

        with self.assertRaises(FileNotFoundError):
            self.storage.upload(missing_source, self.target)

        self.assertFalse(self.storage.exists(self.target))

        temp_files = list(
            self.storage.root_path.rglob("*.tmp")
        )

        self.assertEqual(temp_files, [])


if __name__ == "__main__":
    unittest.main()