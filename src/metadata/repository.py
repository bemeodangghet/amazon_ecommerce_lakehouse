import sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator


class MetadataRepository:

    def __init__(self, db_path: Path):
        self.db_path = db_path

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Quản lý connection và transaction tự động."""

        connection = sqlite3.connect(
            self.db_path,
            timeout=30
        )

        connection.row_factory = sqlite3.Row

        try:
            yield connection
            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def start_ingestion(
        self,
        batch_id: str,
        entity: str,
        category: str,
        source_file: str,
        source_path: str,
        target_path: str,
        file_size_bytes: int,
        file_checksum: str,
        storage_backend: str
    ) -> int:
        """Đăng ký một lần ingestion với trạng thái STARTED."""

        query = """
            INSERT INTO ingestion_log (
                batch_id,
                entity,
                category,
                source_file,
                source_path,
                target_path,
                file_size_bytes,
                file_checksum,
                storage_backend,
                status,
                started_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'STARTED', ?)
        """

        with self._connect() as connection:
            cursor = connection.execute(
                query,
                (
                    batch_id,
                    entity,
                    category,
                    source_file,
                    source_path,
                    target_path,
                    file_size_bytes,
                    file_checksum,
                    storage_backend,
                    self._utc_now()
                )
            )

            return cursor.lastrowid

    def complete_ingestion(
        self,
        ingestion_id: int,
        status: str,
        error_message: str | None = None
    ) -> None:
        """Kết thúc ingestion bằng một trạng thái hợp lệ."""

        if status not in {"SUCCESS", "FAILED", "SKIPPED"}:
            raise ValueError(f"Invalid final status: {status}")

        if status == "FAILED" and not error_message:
            raise ValueError("FAILED status requires an error message")

        if status != "FAILED" and error_message is not None:
            raise ValueError("Only FAILED status accepts an error message")

        query = """
            UPDATE ingestion_log
            SET
                status = ?,
                completed_at = ?,
                error_message = ?
            WHERE ingestion_id = ?
              AND status = 'STARTED'
        """

        with self._connect() as connection:
            cursor = connection.execute(
                query,
                (
                    status,
                    self._utc_now(),
                    error_message,
                    ingestion_id
                )
            )

            # Ngăn cập nhật lại ingestion đã kết thúc
            if cursor.rowcount != 1:
                raise RuntimeError(
                    f"Cannot complete ingestion: {ingestion_id}"
                )

    def find_successful_ingestion(
        self,
        storage_backend: str,
        target_path: str
    ) -> dict | None:
        """Tìm lần ingestion thành công gần nhất tại target."""

        query = """
            SELECT *
            FROM ingestion_log
            WHERE storage_backend = ?
              AND target_path = ?
              AND status = 'SUCCESS'
            ORDER BY ingestion_id DESC
            LIMIT 1
        """

        with self._connect() as connection:
            row = connection.execute(
                query,
                (storage_backend, target_path)
            ).fetchone()

            return dict(row) if row else None

    def find_unfinished_ingestions(self) -> list[dict]:
        """Tìm các ingestion vẫn đang ở trạng thái STARTED."""

        query = """
            SELECT *
            FROM ingestion_log
            WHERE status = 'STARTED'
            ORDER BY ingestion_id
        """

        with self._connect() as connection:
            rows = connection.execute(query).fetchall()

            return [dict(row) for row in rows]