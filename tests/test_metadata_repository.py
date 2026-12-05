import sqlite3
import tempfile
import unittest
from pathlib import Path
from uuid import uuid4

from src.metadata.repository import MetadataRepository
from src.metadata.init_db import SQL_PATH


class TestMetadataRepository(unittest.TestCase):

    def setUp(self):
        # Mỗi test sử dụng một database độc lập
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        connection = sqlite3.connect(self.db_path)

        try:
            connection.executescript(
                SQL_PATH.read_text(encoding="utf-8")
            )
        finally:
            connection.close()

        self.repository = MetadataRepository(self.db_path)

        self.metadata = {
            "batch_id": str(uuid4()),
            "entity": "products",
            "category": "all_beauty",
            "source_file": "meta_All_Beauty.jsonl",
            "source_path": "/source/meta_All_Beauty.jsonl",
            "target_path": "/bronze/products/all_beauty/meta_All_Beauty.jsonl",
            "file_size_bytes": 1000,
            "file_checksum": "a" * 64,
            "storage_backend": "local"
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_start_ingestion(self):
        ingestion_id = self.repository.start_ingestion(
            **self.metadata
        )

        self.assertGreater(ingestion_id, 0)

        records = self.repository.find_unfinished_ingestions()

        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["status"], "STARTED")

    def test_successful_ingestion(self):
        ingestion_id = self.repository.start_ingestion(
            **self.metadata
        )

        self.repository.complete_ingestion(
            ingestion_id,
            "SUCCESS"
        )

        record = self.repository.find_successful_ingestion(
            "local",
            self.metadata["target_path"]
        )

        self.assertIsNotNone(record)
        self.assertEqual(record["status"], "SUCCESS")
        self.assertEqual(record["file_checksum"], "a" * 64)
        self.assertIsNotNone(record["completed_at"])

    def test_failed_ingestion(self):
        ingestion_id = self.repository.start_ingestion(
            **self.metadata
        )

        self.repository.complete_ingestion(
            ingestion_id,
            "FAILED",
            "Simulated transfer error"
        )

        record = self.repository.find_successful_ingestion(
            "local",
            self.metadata["target_path"]
        )

        self.assertIsNone(record)
        self.assertEqual(
            self.repository.find_unfinished_ingestions(),
            []
        )

    def test_invalid_status(self):
        ingestion_id = self.repository.start_ingestion(
            **self.metadata
        )

        with self.assertRaises(ValueError):
            self.repository.complete_ingestion(
                ingestion_id,
                "INVALID"
            )

    def test_invalid_state_transition(self):
        ingestion_id = self.repository.start_ingestion(
            **self.metadata
        )

        self.repository.complete_ingestion(
            ingestion_id,
            "SUCCESS"
        )

        with self.assertRaises(RuntimeError):
            self.repository.complete_ingestion(
                ingestion_id,
                "FAILED",
                "Invalid transition"
            )


if __name__ == "__main__":
    unittest.main()