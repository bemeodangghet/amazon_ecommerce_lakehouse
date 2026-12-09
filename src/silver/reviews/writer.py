from pathlib import Path
from pyspark.sql import DataFrame


def write_silver_reviews(df: DataFrame, silver_path: str, source_category: str,) -> None:

    # Chỉ ghi đè partition của category đang xử lý
    output_path = (
        Path(silver_path)
        / f"source_category={source_category}"
    )

    (
        df.drop("source_category")
        .write
        .mode("overwrite")
        .parquet(str(output_path))
    )