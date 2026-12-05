import argparse
import logging
import os
from pathlib import Path

from src.ingestion.pipeline import IngestionPipeline
from src.metadata.init_db import init_db, DB_PATH, LAKEHOUSE_PATH
from src.metadata.repository import MetadataRepository
from src.storage.local import LocalStorage


def main() -> int:

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    parser = argparse.ArgumentParser(
        description="Amazon Bronze Ingestion"
    )

    parser.add_argument(
        "--entity",
        required=True,
        choices=["products", "reviews"]
    )

    parser.add_argument(
        "--categories",
        nargs="+",
        required=True
    )

    args = parser.parse_args()

    source_path = Path(
        os.environ["AMAZON_DATA_PATH"]
    ).expanduser()

    init_db()

    # Khởi tạo dependencies cho pipeline
    storage = LocalStorage(LAKEHOUSE_PATH)
    repository = MetadataRepository(DB_PATH)

    pipeline = IngestionPipeline(
        storage=storage,
        repository=repository
    )

    summary = pipeline.run(
        base_path=source_path,
        entity=args.entity,
        categories=args.categories
    )

    # Exit code khác 0 nếu batch có file thất bại
    return 1 if summary["FAILED"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())