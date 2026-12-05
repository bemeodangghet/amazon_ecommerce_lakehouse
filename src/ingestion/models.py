from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SourceFile:

    entity: str
    category: str
    source_file: str
    source_path: Path
    target_path: str
    file_size_bytes: int