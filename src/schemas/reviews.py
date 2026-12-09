from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    LongType,
    BooleanType,
    TimestampType,
    ArrayType,
)

# Khai bao schema cho image
REVIEW_IMAGE_SCHEMA = StructType([
    StructField("attachment_type", StringType(), True),
    StructField("large_image_url", StringType(), True),
    StructField("medium_image_url", StringType(), True),
    StructField("small_image_url", StringType(), True),
])


# Khai bao bronze schema cho reviews
BRONZE_REVIEWS_SCHEMA = StructType([
    StructField("asin", StringType(), True),
    StructField("parent_asin", StringType(), True),
    StructField("user_id", StringType(), True),
    StructField("rating", DoubleType(), True),
    StructField("title", StringType(), True),
    StructField("text", StringType(), True),
    StructField("timestamp", LongType(), True),
    StructField("helpful_vote", LongType(), True),
    StructField("verified_purchase", BooleanType(), True),
    StructField("images", ArrayType(REVIEW_IMAGE_SCHEMA), True),
])


# Target review schema sau khi cleaning và transformation
SILVER_REVIEWS_SCHEMA = StructType([
    StructField("review_id", StringType(), False),
    StructField("asin", StringType(), False),
    StructField("parent_asin", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("rating", DoubleType(), False),
    StructField("title", StringType(), True),
    StructField("text", StringType(), True),
    StructField("reviewed_at", TimestampType(), False),
    StructField("helpful_vote", LongType(), True),
    StructField("verified_purchase", BooleanType(), False),
    StructField(
        "images",
        ArrayType(REVIEW_IMAGE_SCHEMA, containsNull=False),
        False,
    ),
    StructField("source_category", StringType(), False),
    StructField("_source_file", StringType(), False),
    StructField("_processed_at", TimestampType(), False),
])