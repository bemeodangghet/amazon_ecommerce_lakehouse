import hashlib
import tempfile
import unittest
from pathlib import Path

from src.core.checksum import calculate_sha256


class TestChecksum(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

        self.content = b'{"asin": "B001", "rating": 5}\n'
        self.source = self.root / "source.jsonl"

        self.source.write_bytes(self.content)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_correct_checksum(self):
        expected = hashlib.sha256(self.content).hexdigest()

        self.assertEqual(
            calculate_sha256(self.source),
            expected
        )

    def test_identical_content(self):
        duplicate = self.root / "duplicate.jsonl"
        duplicate.write_bytes(self.content)

        self.assertEqual(
            calculate_sha256(self.source),
            calculate_sha256(duplicate)
        )

    def test_different_content(self):
        modified = self.root / "modified.jsonl"
        modified.write_bytes(b'{"asin": "B002"}\n')

        self.assertNotEqual(
            calculate_sha256(self.source),
            calculate_sha256(modified)
        )

    def test_multiple_chunks(self):
        # Buộc function đọc file qua nhiều chunks
        expected = hashlib.sha256(self.content).hexdigest()

        self.assertEqual(
            calculate_sha256(self.source, chunk_size=4),
            expected
        )

    def test_empty_file(self):
        empty = self.root / "empty.jsonl"
        empty.touch()

        self.assertEqual(
            calculate_sha256(empty),
            hashlib.sha256(b"").hexdigest()
        )

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            calculate_sha256(self.root / "missing.jsonl")

    def test_invalid_chunk_size(self):
        with self.assertRaises(ValueError):
            calculate_sha256(self.source, chunk_size=0)


if __name__ == "__main__":
    unittest.main()