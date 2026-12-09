from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.schemas.reviews import (
    BRONZE_REVIEWS_SCHEMA,
    SILVER_REVIEWS_SCHEMA,
)


def add_metadata(
    df: DataFrame,
    source_category: str,
) -> DataFrame:

    return (
        df.withColumn("source_category", F.lit(source_category))
        .withColumn("_processed_at", F.current_timestamp())
    )


def generate_review_id(df: DataFrame) -> DataFrame:

    source_columns = BRONZE_REVIEWS_SCHEMA.fieldNames()

    # Serialize 10 source fields theo thứ tự cố định
    canonical_content = F.to_json(
        F.struct(*[F.col(c) for c in source_columns]),
        options={"ignoreNullFields": "false"},
    )

    # Tạo deterministic SHA-256 identifier
    return df.withColumn(
        "review_id",
        F.sha2(canonical_content, 256),
    )


def deduplicate_reviews(df: DataFrame) -> DataFrame:

    return df.dropDuplicates(["review_id"])


def filter_invalid_ratings(df: DataFrame) -> DataFrame:
    return df.filter(F.col("rating").between(1.0, 5.0))


def normalize_text_fields(df: DataFrame) -> DataFrame:

    # Chuyển chuỗi rỗng hoặc chỉ chứa whitespace thành NULL
    for column in ["title", "text"]:
        df = df.withColumn(
            column,
            F.when(
                F.col(column).rlike(r"(?U)^\s*$"),
                F.lit(None).cast("string"),
            ).otherwise(F.trim(F.col(column))),
        )

    return df


def convert_timestamp(df: DataFrame) -> DataFrame:

    # Chuyển Unix milliseconds thành timestamp
    return (
        df.withColumn(
            "reviewed_at",
            F.timestamp_millis(F.col("timestamp")),
        )
        .drop("timestamp")
    )


def normalize_helpful_vote(df: DataFrame) -> DataFrame:

    return df.withColumn(
        "helpful_vote",
        F.when(
            F.col("helpful_vote") < 0,
            F.lit(None).cast("long"),
        ).otherwise(F.col("helpful_vote")),
    )


def deduplicate_images(df: DataFrame) -> DataFrame:

    return df.withColumn(
        "images",
        F.array_distinct(
            F.filter(
                F.coalesce(
                    F.col("images"),
                    F.array().cast("array<struct<attachment_type:string,large_image_url:string,medium_image_url:string,small_image_url:string>>"),
                ),
                lambda image: image.isNotNull(),
            )
        ),
    )

def transform_reviews(
    df: DataFrame,
    source_category: str,
) -> DataFrame:

    df = generate_review_id(df)
    df = deduplicate_reviews(df)
    df = filter_invalid_ratings(df)
    df = normalize_text_fields(df)
    df = convert_timestamp(df)
    df = normalize_helpful_vote(df)
    df = deduplicate_images(df)
    df = add_metadata(df, source_category)

    # Sắp xếp columns theo Silver Data Contract
    return df.select(*SILVER_REVIEWS_SCHEMA.fieldNames())