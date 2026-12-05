import logging

from src.metadata.repository import MetadataRepository
from src.storage.base import BaseStorage


logger = logging.getLogger(__name__)


class IngestionRecovery:

    def __init__(
        self,
        storage: BaseStorage,
        repository: MetadataRepository
    ):
        self.storage = storage
        self.repository = repository

    def _inspect_target(self, record: dict) -> tuple[str, str | None]:
        """Kiểm tra file đích dựa trên metadata đã lưu."""

        target_path = record["target_path"]

        if not self.storage.exists(target_path):
            return "FAILED", "Recovery: destination file missing"

        actual_size = self.storage.get_size(target_path)

        if actual_size != record["file_size_bytes"]:
            return "FAILED", "Recovery: file size mismatch"

        actual_checksum = self.storage.get_checksum(target_path)

        if actual_checksum != record["file_checksum"]:
            return "FAILED", "Recovery: checksum mismatch"

        return "SUCCESS", None

    def recover(self) -> dict:
        """Đối soát các ingestion attempts chưa hoàn thành."""

        records = self.repository.find_unfinished_ingestions()

        summary = {
            "total": 0,
            "SUCCESS": 0,
            "FAILED": 0,
            "DEFERRED": 0
        }

        for record in records:

            # Chỉ recovery records thuộc backend hiện tại
            if record["storage_backend"] != self.storage.backend:
                continue

            summary["total"] += 1
            ingestion_id = record["ingestion_id"]

            try:
                status, error_message = self._inspect_target(record)

            except Exception:
                # Giữ STARTED nếu chưa thể xác minh storage
                summary["DEFERRED"] += 1

                logger.exception(
                    "Recovery deferred | ingestion_id=%s",
                    ingestion_id
                )

                continue

            self.repository.complete_ingestion(
                ingestion_id,
                status,
                error_message
            )

            summary[status] += 1

            logger.info(
                "Recovery | ingestion_id=%s | %s",
                ingestion_id,
                status
            )

        logger.info("Recovery summary: %s", summary)

        return summary