import hashlib
from pathlib import Path


DEFAULT_CHUNK_SIZE = 8 * 1024 * 1024


def calculate_sha256(
    file_path: Path,
    chunk_size: int = DEFAULT_CHUNK_SIZE
) -> str:
    #Tính SHA-256 theo chunks để hạn chế sử dụng RAM

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        while chunk := file.read(chunk_size):
            sha256.update(chunk)

    return sha256.hexdigest()