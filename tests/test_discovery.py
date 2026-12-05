import tempfile
import unittest
from pathlib import Path

from src.ingestion.discovery import discover_files


class TestDiscovery(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_dir.name)

        products = self.base_path / "meta_data"
        reviews = self.base_path / "review"

        products.mkdir()
        reviews.mkdir()

        (products / "meta_All_Beauty.jsonl").write_bytes(b"{}\n")
        (products / "meta_Video_Games.jsonl").write_bytes(b"{}\n")
        (reviews / "All_Beauty.jsonl").write_bytes(b"{}\n")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_discover_products(self):
        files = discover_files(
            self.base_path,
            "products",
            ["All_Beauty", "Video_Games"]
        )

        self.assertEqual(len(files), 2)
        self.assertEqual(files[0].category, "all_beauty")
        self.assertEqual(files[0].entity, "products")

        self.assertEqual(
            files[0].target_path,
            "bronze/products/all_beauty/meta_All_Beauty.jsonl"
        )

        self.assertEqual(files[0].file_size_bytes, 3)

    def test_discover_reviews(self):
        files = discover_files(
            self.base_path,
            "reviews",
            ["All_Beauty"]
        )

        self.assertEqual(len(files), 1)

        self.assertEqual(
            files[0].target_path,
            "bronze/reviews/all_beauty/All_Beauty.jsonl"
        )

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            discover_files(
                self.base_path,
                "products",
                ["Electronics"]
            )

    def test_invalid_entity(self):
        with self.assertRaises(ValueError):
            discover_files(
                self.base_path,
                "unknown",
                ["All_Beauty"]
            )

    def test_invalid_category(self):
        with self.assertRaises(ValueError):
            discover_files(
                self.base_path,
                "products",
                ["../../outside"]
            )

    def test_duplicate_category(self):
        with self.assertRaises(ValueError):
            discover_files(
                self.base_path,
                "products",
                ["All_Beauty", "All_Beauty"]
            )


if __name__ == "__main__":
    unittest.main()