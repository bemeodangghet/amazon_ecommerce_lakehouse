from abc import ABC, abstractmethod
from pathlib import Path


class BaseStorage(ABC):
    """Định nghĩa interface chung cho các storage backend."""

    @property
    @abstractmethod
    def backend(self) -> str:
        pass

    @abstractmethod
    def exists(self, target_path: str) -> bool:
        pass

    @abstractmethod
    def upload(
        self,
        source_path: Path,
        target_path: str
    ) -> None:
        pass

    @abstractmethod
    def get_size(self, target_path: str) -> int:
        pass

    @abstractmethod
    def get_checksum(self, target_path: str) -> str:
        pass