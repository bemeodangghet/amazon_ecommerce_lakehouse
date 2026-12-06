import argparse
import os
from pathlib import Path

from pyspark.sql import functions as F
from src.core.spark_session import create_spark_session


parser = argparse.ArgumentParser()
parser.add_argument(
    "--category",
    required=True,
    choices=["All_Beauty", "Video_Games"]
)
args = parser.parse_args()

category = args.category

base_path = Path(
    os.getenv("LAKEHOUSE_PATH", str(Path.home() / "data/amazon_lakehouse"))
)

bronze_path = (
    base_path / "bronze" / "reviews"
    / category.lower() / f"{category}.jsonl"
)

spark = create_spark_session("ReviewsProfiling")


def is_empty(column):
    """Kiểm tra NULL hoặc chuỗi rỗng."""
    return F.col(column).isNull() | (F.trim(F.col(column)) == "")


try:
    df = spark.read.json(str(bronze_path))

    # Test 01: Schema
    print("\n===== SCHEMA =====")
    df.printSchema()

    # Test 02: Tổng số records và NULL values
    print("\n===== NULL PROFILE =====")
    df.agg(
        F.count("*").alias("total_records"),
        *[
            F.count_if(F.col(c).isNull()).alias(c)
            for c in df.columns
        ]
    ).show(vertical=True)

    # Test 03: Invalid values
    print("\n===== INVALID VALUES =====")
    df.agg(
        F.count_if(
            ~F.col("rating").between(1, 5) | F.isnan("rating")
        ).alias("invalid_rating"),

        F.count_if(is_empty("title")).alias("empty_title"),
        F.count_if(is_empty("text")).alias("empty_text"),
        F.count_if(is_empty("asin")).alias("invalid_asin"),
        F.count_if(is_empty("parent_asin")).alias("invalid_parent_asin"),
        F.count_if(is_empty("user_id")).alias("invalid_user_id"),

        F.count_if(
            F.col("timestamp").isNull()
            | (F.col("timestamp") <= 0)
            | (F.col("timestamp") > F.unix_millis(F.current_timestamp()))
        ).alias("invalid_timestamp"),

        F.count_if(
            F.col("helpful_vote") < 0
        ).alias("negative_helpful_vote")
    ).show(vertical=True)

    # Test 04: Candidate Business Key duplicates
    print("\n===== BUSINESS KEY DUPLICATES =====")
    duplicates = (
        df.groupBy("user_id", "asin", "timestamp")
        .count()
        .filter(F.col("count") > 1)
    )

    duplicates.agg(
        F.count("*").alias("duplicate_key_groups"),
        F.coalesce(
            F.sum(F.col("count") - 1), F.lit(0)
        ).alias("excess_records")
    ).show(vertical=True)

    # Test 05: Exact duplicates trên toàn bộ JSONL record
    print("\n===== EXACT DUPLICATES =====")
    raw_df = spark.read.text(str(bronze_path))

    raw_df.agg(
        (
            F.count("*") - F.countDistinct(F.sha2("value", 256))
        ).alias("exact_duplicate_records")
    ).show(vertical=True)

finally:
    spark.stop()