
import os
import shutil
from pathlib import Path
from uuid import uuid4

from src.core.checksum import (
    calculate_sha256,
    DEFAULT_CHUNK_SIZE
)

from src.storage.base import BaseStorage


class LocalStorage(BaseStorage):

    CHUNK_SIZE = DEFAULT_CHUNK_SIZE

    def __init__(self, root_path: Path):
        self.root_path = root_path.expanduser().resolve()
        self.root_path.mkdir(parents=True, exist_ok=True)

    @property
    def backend(self) -> str:
        return "local"

    def _resolve_path(self, target_path: str) -> Path:
        """Ngăn target path truy cập ra ngoài storage root."""

        path = (self.root_path / target_path).resolve()

        if not path.is_relative_to(self.root_path):
            raise ValueError(f"Invalid target path: {target_path}")

        return path

    def exists(self, target_path: str) -> bool:
        return self._resolve_path(target_path).is_file()

    def upload(
        self,
        source_path: Path,
        target_path: str
    ) -> None:
        """Truyền file theo chunks và không overwrite file đích."""

        destination = self._resolve_path(target_path)
        destination.parent.mkdir(parents=True, exist_ok=True)

        if destination.exists():
            raise FileExistsError(destination)

        temp_path = destination.with_name(
            f".{destination.name}.{uuid4().hex}.tmp"
        )

        try:
            with source_path.open("rb") as source:
                with temp_path.open("xb") as target:
                    shutil.copyfileobj(
                        source,
                        target,
                        length=self.CHUNK_SIZE
                    )

                    target.flush()
                    os.fsync(target.fileno())

            # Publish file hoàn chỉnh, không overwrite file đã tồn tại
            os.link(temp_path, destination)

        finally:
            temp_path.unlink(missing_ok=True)

    def get_size(self, target_path: str) -> int:
        return self._resolve_path(target_path).stat().st_size
    
    #Tính checksum của file trong local storage.
    def get_checksum(self, target_path: str) -> str:

        return calculate_sha256(
            self._resolve_path(target_path),
            self.CHUNK_SIZE
        )