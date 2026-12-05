import re
from pathlib import Path

from src.ingestion.models import SourceFile


ENTITY_DIRECTORIES = {
    "products": "meta_data",
    "reviews": "review"
}

 # Tìm file nguồn theo entity và categories được chỉ định
def discover_files(
    base_path: Path,
    entity: str,
    categories: list[str]
) -> list[SourceFile]:
   

    if entity not in ENTITY_DIRECTORIES:
        raise ValueError(f"Unsupported entity: {entity}")

    base_path = base_path.expanduser().resolve()
    source_directory = base_path / ENTITY_DIRECTORIES[entity]

    if not source_directory.is_dir():
        raise FileNotFoundError(source_directory)

    discovered_files = []
    seen_categories = set()

    for category in categories:

        if not re.fullmatch(r"[A-Za-z0-9_]+", category):
            raise ValueError(f"Invalid category: {category}")

        normalized_category = category.lower()

        if normalized_category in seen_categories:
            raise ValueError(f"Duplicate category: {category}")

        seen_categories.add(normalized_category)

        # Xác định tên file theo entity
        if entity == "products":
            filename = f"meta_{category}.jsonl"
        else:
            filename = f"{category}.jsonl"

        source_path = source_directory / filename

        if not source_path.is_file():
            raise FileNotFoundError(source_path)

        # Storage key dùng chung cho local và cloud
        target_path = (
            f"bronze/{entity}/{normalized_category}/{filename}"
        )

        discovered_files.append(
            SourceFile(
                entity=entity,
                category=normalized_category,
                source_file=filename,
                source_path=source_path,
                target_path=target_path,
                file_size_bytes=source_path.stat().st_size
            )
        )

    return discovered_files