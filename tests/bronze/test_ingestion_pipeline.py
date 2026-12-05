import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.ingestion.pipeline import IngestionPipeline
from src.metadata.init_db import SQL_PATH
from src.metadata.repository import MetadataRepository
from src.storage.local import LocalStorage


class TestIngestionPipeline(unittest.TestCase):

    def setUp(self):
        """Khởi tạo môi trường kiểm thử độc lập cho mỗi test."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root_path = Path(self.temp_dir.name)
        self.source_path = self.root_path / "source"
        self.lakehouse_path = self.root_path / "lakehouse"

        self.products_path = self.source_path / "meta_data"
        self.products_path.mkdir(parents=True)

        # Tạo dữ liệu nguồn giả lập
        self.beauty_file = (
            self.products_path / "meta_All_Beauty.jsonl"
        )

        self.games_file = (
            self.products_path / "meta_Video_Games.jsonl"
        )

        self.beauty_content = b'{"parent_asin": "B001"}\n'
        self.games_content = b'{"parent_asin": "G001"}\n'

        self.beauty_file.write_bytes(self.beauty_content)
        self.games_file.write_bytes(self.games_content)

        # Khởi tạo SQLite database riêng cho test
        self.db_path = (
            self.lakehouse_path / "bronze/_metadata/ingestion.db"
        )

        self.db_path.parent.mkdir(parents=True)

        with sqlite3.connect(self.db_path) as connection:
            connection.executescript(
                SQL_PATH.read_text(encoding="utf-8")
            )

        self.storage = LocalStorage(self.lakehouse_path)
        self.repository = MetadataRepository(self.db_path)

        self.pipeline = IngestionPipeline(
            storage=self.storage,
            repository=self.repository
        )

        self.beauty_target = (
            "bronze/products/all_beauty/meta_All_Beauty.jsonl"
        )

        self.games_target = (
            "bronze/products/video_games/meta_Video_Games.jsonl"
        )

    def _run_pipeline(self, categories=None):
        """Helper function để tránh lặp lại code chạy pipeline."""

        if categories is None:
            categories = ["All_Beauty"]

        return self.pipeline.run(
            base_path=self.source_path,
            entity="products",
            categories=categories
        )

    def _get_logs(self):
        """Truy vấn trực tiếp metadata để xác minh kết quả."""

        with sqlite3.connect(self.db_path) as connection:
            connection.row_factory = sqlite3.Row

            return connection.execute(
                """
                SELECT *
                FROM ingestion_log
                ORDER BY ingestion_id
                """
            ).fetchall()

    def test_first_ingestion(self):
        """Test 01: Ingest file lần đầu."""

        summary = self._run_pipeline()

        self.assertEqual(summary["SUCCESS"], 1)
        self.assertEqual(summary["SKIPPED"], 0)
        self.assertEqual(summary["FAILED"], 0)

        target = self.lakehouse_path / self.beauty_target

        self.assertTrue(target.is_file())
        self.assertEqual(
            target.read_bytes(),
            self.beauty_content
        )

        logs = self._get_logs()

        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["status"], "SUCCESS")

    def test_repeated_ingestion(self):
        """Test 02: Chạy lại không upload hoặc overwrite."""

        self._run_pipeline()

        target = self.lakehouse_path / self.beauty_target
        original_mtime = target.stat().st_mtime_ns

        with patch.object(
            self.storage,
            "upload",
            wraps=self.storage.upload
        ) as mock_upload:

            summary = self._run_pipeline()

            mock_upload.assert_not_called()

        self.assertEqual(summary["SKIPPED"], 1)
        self.assertEqual(summary["SUCCESS"], 0)
        self.assertEqual(summary["FAILED"], 0)

        self.assertEqual(
            target.stat().st_mtime_ns,
            original_mtime
        )

        logs = self._get_logs()

        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[0]["status"], "SUCCESS")
        self.assertEqual(logs[1]["status"], "SKIPPED")

        self.assertEqual(
            logs[0]["file_checksum"],
            logs[1]["file_checksum"]
        )

    def test_source_content_changed(self):
        """Test 03: Không overwrite khi dữ liệu nguồn thay đổi."""

        self._run_pipeline()

        self.beauty_file.write_bytes(
            b'{"parent_asin": "B999"}\n'
        )

        summary = self._run_pipeline()

        self.assertEqual(summary["FAILED"], 1)

        target = self.lakehouse_path / self.beauty_target

        self.assertEqual(
            target.read_bytes(),
            self.beauty_content
        )

        logs = self._get_logs()

        self.assertEqual(logs[-1]["status"], "FAILED")
        self.assertIn(
            "Source content changed",
            logs[-1]["error_message"]
        )

    def test_destination_file_missing(self):
        """Test 04: Khôi phục file đích bị mất."""

        self._run_pipeline()

        target = self.lakehouse_path / self.beauty_target
        target.unlink()

        self.assertFalse(target.exists())

        summary = self._run_pipeline()

        self.assertEqual(summary["SUCCESS"], 1)
        self.assertTrue(target.is_file())

        self.assertEqual(
            target.read_bytes(),
            self.beauty_content
        )

        logs = self._get_logs()

        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[-1]["status"], "SUCCESS")

    def test_destination_file_corrupted(self):
        """Test 05: Phát hiện corruption bằng checksum."""

        self._run_pipeline()

        target = self.lakehouse_path / self.beauty_target

        # Thay đổi nội dung nhưng giữ nguyên kích thước file
        corrupted_content = self.beauty_content.replace(
            b"B001",
            b"B999"
        )

        target.write_bytes(corrupted_content)

        summary = self._run_pipeline()

        self.assertEqual(summary["FAILED"], 1)

        logs = self._get_logs()

        self.assertEqual(logs[-1]["status"], "FAILED")
        self.assertIn(
            "Checksum mismatch",
            logs[-1]["error_message"]
        )

    def test_destination_exists_without_metadata(self):
        """Test 06: Đối soát file đã tồn tại nhưng thiếu metadata."""

        self.storage.upload(
            self.beauty_file,
            self.beauty_target
        )

        self.assertEqual(len(self._get_logs()), 0)

        with patch.object(
            self.storage,
            "upload",
            wraps=self.storage.upload
        ) as mock_upload:

            summary = self._run_pipeline()

            mock_upload.assert_not_called()

        self.assertEqual(summary["SUCCESS"], 1)

        logs = self._get_logs()

        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]["status"], "SUCCESS")

    def test_storage_upload_failure(self):
        """Test 07: Ghi nhận lỗi khi storage upload thất bại."""

        with patch.object(
            self.storage,
            "upload",
            side_effect=OSError("Simulated upload failure")
        ):
            summary = self._run_pipeline()

        self.assertEqual(summary["FAILED"], 1)
        self.assertEqual(summary["SUCCESS"], 0)

        self.assertFalse(
            self.storage.exists(self.beauty_target)
        )

        logs = self._get_logs()

        self.assertEqual(logs[-1]["status"], "FAILED")
        self.assertIn(
            "Simulated upload failure",
            logs[-1]["error_message"]
        )

    def test_partial_batch_failure(self):
        """Test 08: Một file lỗi không làm dừng toàn bộ batch."""

        original_upload = self.storage.upload

        def simulated_upload(source_path, target_path):

            if target_path == self.beauty_target:
                raise OSError("Simulated All Beauty failure")

            return original_upload(source_path, target_path)

        with patch.object(
            self.storage,
            "upload",
            side_effect=simulated_upload
        ):
            summary = self._run_pipeline(
                ["All_Beauty", "Video_Games"]
            )

        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["SUCCESS"], 1)
        self.assertEqual(summary["FAILED"], 1)
        self.assertEqual(summary["SKIPPED"], 0)

        self.assertFalse(
            self.storage.exists(self.beauty_target)
        )

        self.assertTrue(
            self.storage.exists(self.games_target)
        )

        logs = self._get_logs()

        self.assertEqual(len(logs), 2)
        self.assertEqual(logs[0]["status"], "FAILED")
        self.assertEqual(logs[1]["status"], "SUCCESS")

        # Hai ingestion attempts phải thuộc cùng một batch
        self.assertEqual(
            logs[0]["batch_id"],
            logs[1]["batch_id"]
        )


if __name__ == "__main__":
    unittest.main()