from pathlib import Path

from pyspark.sql import SparkSession

from src.silver.reviews.reader import read_reviews
from src.silver.reviews.transform import transform_reviews
from src.silver.reviews.validation import (
    validate_input_reviews,
    validate_output_reviews,
)
from src.silver.reviews.writer import write_silver_reviews


def run_silver_reviews_pipeline(
    spark: SparkSession,
    bronze_path: str,
    silver_path: str,
    source_category: str,
) -> None:

    # Đảm bảo timestamp được xử lý theo UTC
    spark.conf.set("spark.sql.session.timeZone", "UTC")

    # 1. Đọc Bronze JSONL
    bronze_df = read_reviews(spark, bronze_path)

    # 2. Kiểm tra Bronze Data Contract
    validate_input_reviews(bronze_df)

    # 3. Transform Bronze thành Silver
    silver_df = transform_reviews(bronze_df, source_category)

    # 4. Kiểm tra Silver Data Contract
    validate_output_reviews(silver_df, source_category)

    # 5. Ghi Parquet theo category
    write_silver_reviews(silver_df, silver_path, source_category)

    # 6. Đọc lại category vừa ghi để kiểm tra
    output_path = Path(silver_path) / f"source_category={source_category}"

    written_df = (
        spark.read
        .option("basePath", silver_path)
        .parquet(str(output_path))
    )

    validate_output_reviews(written_df, source_category)

    print(f"Silver reviews pipeline completed: {source_category}")