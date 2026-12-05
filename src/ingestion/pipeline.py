import logging
from pathlib import Path
from uuid import uuid4

from src.core.checksum import calculate_sha256
from src.ingestion.discovery import discover_files
from src.ingestion.models import SourceFile
from src.metadata.repository import MetadataRepository
from src.storage.base import BaseStorage


logger = logging.getLogger(__name__)


class IngestionPipeline:

    def __init__(
        self,
        storage: BaseStorage,
        repository: MetadataRepository
    ):
        self.storage = storage
        self.repository = repository

    def _validate_target(
        self,
        target_path: str,
        expected_size: int,
        expected_checksum: str
    ) -> None:
        """Xác minh tính toàn vẹn của file đích."""

        actual_size = self.storage.get_size(target_path)

        if actual_size != expected_size:
            raise ValueError(
                f"File size mismatch: {target_path}. "
                f"Expected={expected_size}, Actual={actual_size}"
            )

        actual_checksum = self.storage.get_checksum(target_path)

        if actual_checksum != expected_checksum:
            raise ValueError(
                f"Checksum mismatch: {target_path}"
            )

    def _ingest_file(
        self,
        source: SourceFile,
        batch_id: str
    ) -> str:
        """Thực hiện ingestion cho một file nguồn."""

        checksum = calculate_sha256(source.source_path)

        ingestion_id = self.repository.start_ingestion(
            batch_id=batch_id,
            entity=source.entity,
            category=source.category,
            source_file=source.source_file,
            source_path=str(source.source_path),
            target_path=source.target_path,
            file_size_bytes=source.file_size_bytes,
            file_checksum=checksum,
            storage_backend=self.storage.backend
        )

        try:
            previous = self.repository.find_successful_ingestion(
                storage_backend=self.storage.backend,
                target_path=source.target_path
            )

            # Bảo vệ Bronze khỏi việc thay đổi dữ liệu nguồn
            if previous is not None:
                if previous["file_checksum"] != checksum:
                    raise ValueError(
                        f"Source content changed: {source.source_file}"
                    )

            # Kiểm tra file đích và đối soát với metadata
            if self.storage.exists(source.target_path):

                self._validate_target(
                    source.target_path,
                    source.file_size_bytes,
                    checksum
                )

                if previous is not None:
                    status = "SKIPPED"
                else:
                    status = "SUCCESS"

            else:
                self.storage.upload(
                    source.source_path,
                    source.target_path
                )

                self._validate_target(
                    source.target_path,
                    source.file_size_bytes,
                    checksum
                )

                status = "SUCCESS"

        except Exception as error:
            self.repository.complete_ingestion(
                ingestion_id,
                "FAILED",
                str(error) or type(error).__name__
            )

            logger.exception(
                "FAILED | %s",
                source.source_file
            )

            return "FAILED"

        self.repository.complete_ingestion(
            ingestion_id,
            status
        )

        logger.info(
            "%s | %s",
            status,
            source.source_file
        )

        return status

    def run(
        self,
        base_path: Path,
        entity: str,
        categories: list[str]
    ) -> dict:
        """Điều phối ingestion cho toàn bộ files trong một batch."""

        batch_id = str(uuid4())

        sources = discover_files(
            base_path,
            entity,
            categories
        )

        summary = {
            "batch_id": batch_id,
            "total": len(sources),
            "SUCCESS": 0,
            "SKIPPED": 0,
            "FAILED": 0
        }

        logger.info(
            "Starting batch %s | Files: %s",
            batch_id,
            len(sources)
        )

        for source in sources:
            status = self._ingest_file(
                source,
                batch_id
            )

            summary[status] += 1

        logger.info("Batch summary: %s", summary)

        return summary