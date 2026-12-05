import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.core.checksum import calculate_sha256
from src.ingestion.recovery import IngestionRecovery
from src.metadata.init_db import SQL_PATH
from src.metadata.repository import MetadataRepository
from src.storage.local import LocalStorage


class TestIngestionRecovery(unittest.TestCase):

    def setUp(self):
        """Khởi tạo môi trường recovery test độc lập."""

        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.root_path = Path(self.temp_dir.name)
        self.lakehouse_path = self.root_path / "lakehouse"

        self.source_file = self.root_path / "meta_All_Beauty.jsonl"
        self.content = b'{"parent_asin": "B001"}\n'

        self.source_file.write_bytes(self.content)

        self.target_path = (
            "bronze/products/all_beauty/meta_All_Beauty.jsonl"
        )

        self.db_path = (
            self.lakehouse_path / "bronze/_metadata/ingestion.db"
        )

        self.db_path.parent.mkdir(parents=True)

        connection = sqlite3.connect(self.db_path)

        try:
            connection.executescript(
                SQL_PATH.read_text(encoding="utf-8")
            )
        finally:
            connection.close()

        self.storage = LocalStorage(self.lakehouse_path)
        self.repository = MetadataRepository(self.db_path)

        self.recovery = IngestionRecovery(
            storage=self.storage,
            repository=self.repository
        )

    def _create_started_record(self):
        """Mô phỏng ingestion bị gián đoạn ở trạng thái STARTED."""

        return self.repository.start_ingestion(
            batch_id="test-recovery-batch",
            entity="products",
            category="all_beauty",
            source_file=self.source_file.name,
            source_path=str(self.source_file),
            target_path=self.target_path,
            file_size_bytes=self.source_file.stat().st_size,
            file_checksum=calculate_sha256(self.source_file),
            storage_backend=self.storage.backend
        )

    def _get_record(self, ingestion_id):
        """Đọc trực tiếp metadata của ingestion attempt."""

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row

        try:
            return connection.execute(
                """
                SELECT *
                FROM ingestion_log
                WHERE ingestion_id = ?
                """,
                (ingestion_id,)
            ).fetchone()

        finally:
            connection.close()

    def test_recover_valid_destination(self):
        """Test 01: File hợp lệ nhưng metadata vẫn STARTED."""

        ingestion_id = self._create_started_record()

        self.storage.upload(
            self.source_file,
            self.target_path
        )

        summary = self.recovery.recover()

        self.assertEqual(summary["SUCCESS"], 1)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "SUCCESS")
        self.assertIsNotNone(record["completed_at"])
        self.assertIsNone(record["error_message"])

    def test_recover_missing_destination(self):
        """Test 02: Process bị gián đoạn trước khi upload."""

        ingestion_id = self._create_started_record()

        summary = self.recovery.recover()

        self.assertEqual(summary["FAILED"], 1)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "FAILED")

        self.assertIn(
            "destination file missing",
            record["error_message"]
        )

    def test_recover_checksum_mismatch(self):
        """Test 03: File đích sai nội dung nhưng cùng kích thước."""

        ingestion_id = self._create_started_record()

        self.storage.upload(
            self.source_file,
            self.target_path
        )

        target = self.lakehouse_path / self.target_path

        target.write_bytes(
            self.content.replace(b"B001", b"B999")
        )

        summary = self.recovery.recover()

        self.assertEqual(summary["FAILED"], 1)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "FAILED")

        self.assertIn(
            "checksum mismatch",
            record["error_message"]
        )

    def test_recover_size_mismatch(self):
        """Test 04: File đích bị thiếu hoặc thừa dữ liệu."""

        ingestion_id = self._create_started_record()

        self.storage.upload(
            self.source_file,
            self.target_path
        )

        target = self.lakehouse_path / self.target_path
        target.write_bytes(b"{}")

        summary = self.recovery.recover()

        self.assertEqual(summary["FAILED"], 1)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "FAILED")

        self.assertIn(
            "file size mismatch",
            record["error_message"]
        )

    def test_storage_unavailable(self):
        """Test 05: Không thể truy cập storage."""

        ingestion_id = self._create_started_record()

        with patch.object(
            self.storage,
            "exists",
            side_effect=OSError("Storage unavailable")
        ):
            summary = self.recovery.recover()

        self.assertEqual(summary["DEFERRED"], 1)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "STARTED")
        self.assertIsNone(record["completed_at"])

    def test_no_unfinished_records(self):
        """Test 06: Không có records cần recovery."""

        summary = self.recovery.recover()

        self.assertEqual(
            summary,
            {
                "total": 0,
                "SUCCESS": 0,
                "FAILED": 0,
                "DEFERRED": 0
            }
        )

    def test_ignore_completed_records(self):
        """Test 07: Không thay đổi records đã hoàn thành."""

        ingestion_id = self._create_started_record()

        self.repository.complete_ingestion(
            ingestion_id,
            "SUCCESS"
        )

        original = dict(self._get_record(ingestion_id))

        summary = self.recovery.recover()

        self.assertEqual(summary["total"], 0)

        current = dict(self._get_record(ingestion_id))

        self.assertEqual(original, current)

    def test_repeated_recovery(self):
        """Test 08: Recovery có tính idempotent."""

        ingestion_id = self._create_started_record()

        self.storage.upload(
            self.source_file,
            self.target_path
        )

        first = self.recovery.recover()
        second = self.recovery.recover()

        self.assertEqual(first["SUCCESS"], 1)
        self.assertEqual(second["total"], 0)

        record = self._get_record(ingestion_id)

        self.assertEqual(record["status"], "SUCCESS")


if __name__ == "__main__":
    unittest.main()