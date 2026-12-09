from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.schemas.reviews import BRONZE_REVIEWS_SCHEMA
from src.schemas.reviews import SILVER_REVIEWS_SCHEMA


###### Input validation ###########
def validate_input_reviews(df: DataFrame) -> None:

    required_columns = BRONZE_REVIEWS_SCHEMA.fieldNames()

    # Kiểm tra đầy đủ các source columns
    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing Bronze columns: {missing_columns}"
        )

    # Kiểm tra data types, bao gồm nested schema
    for field in BRONZE_REVIEWS_SCHEMA.fields:
        actual_type = df.schema[field.name].dataType

        if actual_type != field.dataType:
            raise TypeError(
                f"Invalid type for {field.name}: "
                f"expected {field.dataType}, got {actual_type}"
            )

    # Kiểm tra lineage column do reader.py tạo
    if "_source_file" not in df.columns:
        raise ValueError("Missing lineage column: _source_file")

    if df.schema["_source_file"].dataType.simpleString() != "string":
        raise TypeError("_source_file must be string")

    # Kiểm tra dataset có ít nhất một record
    if df.limit(1).count() == 0:
        raise ValueError("Bronze reviews dataset is empty")


######## Output validation #####################

def validate_output_reviews(
    df: DataFrame,
    source_category: str,
) -> None:

    # 1. Kiểm tra columns và data types
    expected_columns = SILVER_REVIEWS_SCHEMA.fieldNames()

    if set(df.columns) != set(expected_columns):
        raise ValueError(
            f"Invalid Silver columns: expected {expected_columns}, got {df.columns}"
        )

    for field in SILVER_REVIEWS_SCHEMA.fields:
        actual_type = df.schema[field.name].dataType

        if actual_type.simpleString() != field.dataType.simpleString():
            raise TypeError(
                f"Invalid type for {field.name}: "
                f"expected {field.dataType}, got {actual_type}"
            )

    # 2. Kiểm tra các giá trị bắt buộc
    required_columns = [
        field.name
        for field in SILVER_REVIEWS_SCHEMA.fields
        if not field.nullable
    ]

    null_condition = F.lit(False)

    for column in required_columns:
        null_condition = null_condition | F.col(column).isNull()

    # 3. Kiểm tra business rules
    invalid_condition = (
        null_condition
        | (~F.col("rating").between(1.0, 5.0))
        | (F.isnan("rating"))
        | (F.col("helpful_vote") < 0)
        | (F.col("source_category") != source_category)
        | (~F.col("review_id").rlike("^[0-9a-f]{64}$"))
        | (F.col("title").rlike(r"(?U)^\s*$"))
        | (F.col("text").rlike(r"(?U)^\s*$"))
        | (F.size(F.array_distinct(F.col("images"))) != F.size(F.col("images")))
    )

    # 4. Kiểm tra dataset không rỗng và không có invalid records
    stats = df.agg(
        F.count("*").alias("total_records"),
        F.count(F.when(invalid_condition, 1)).alias("invalid_records"),
    ).first()

    if stats["total_records"] == 0:
        raise ValueError("Silver reviews dataset is empty")

    if stats["invalid_records"] > 0:
        raise ValueError(
            f"Silver validation failed: {stats['invalid_records']} invalid records"
        )

    # 5. Kiểm tra review_id unique
    duplicate_exists = (
        df.groupBy("review_id")
        .count()
        .filter(F.col("count") > 1)
        .limit(1)
        .count()
    )

    if duplicate_exists:
        raise ValueError("Duplicate review_id detected")

    print(f"Silver validation passed: {stats['total_records']} records")