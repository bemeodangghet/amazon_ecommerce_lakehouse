from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F

from src.schemas.reviews import BRONZE_REVIEWS_SCHEMA


def read_reviews(
    spark: SparkSession,
    source_path: str,
) -> DataFrame:

    # Đọc JSONL bằng explicit schema
    df = (
        spark.read
        .schema(BRONZE_REVIEWS_SCHEMA)
        .option("mode", "FAILFAST")
        .json(source_path)
    )

    # Ghi nhận đường dẫn file nguồn phục vụ data lineage
    return df.withColumn(
        "_source_file",
        F.input_file_name()
    )