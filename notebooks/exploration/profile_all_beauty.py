from src.core.spark_session import create_spark_session
from pyspark.sql import functions as F
from pyspark.sql.types import StringType, ArrayType



spark = create_spark_session("AllBeautyProfiling")

# Enable case-sensitive column resolution
spark.conf.set("spark.sql.caseSensitive", "true")

base_path = "/mnt/c/Users/cvaxp/OneDrive/Desktop/Amazon_ecommerce_datalake"

# Load JSONL datasets
reviews = spark.read.json(f"{base_path}/review/All_Beauty.jsonl")
products = spark.read.json(f"{base_path}/meta_data/meta_All_Beauty.jsonl")

# Count records
print("Reviews count:", reviews.count())
print("Products count:", products.count())

# Inspect selected columns
reviews.select(
    "user_id",
    "asin",
    "parent_asin",
    "rating",
    "timestamp",
).show(5, truncate=False)

products.select(
    "parent_asin",
    "title",
    "price",
    "average_rating",
).show(5, truncate=False)



# Inspect input partitions
print("Reviews partitions:", reviews.rdd.getNumPartitions())
print("Products partitions:", products.rdd.getNumPartitions())

def profile_nulls(df):
    return df.select([
        F.count(F.when(F.col(c).isNull(), 1)).alias(c)
        for c in df.columns
    ])

print("Reviews null values:")
profile_nulls(reviews).show(vertical=True)

print("Products null values:")
profile_nulls(products).show(vertical=True)


def profile_empty_values(df):
    expressions = []

    for field in df.schema.fields:
        column = F.col(field.name)

        # Detect empty or whitespace-only strings
        if isinstance(field.dataType, StringType):
            condition = F.trim(column) == ""

        # Detect empty arrays
        elif isinstance(field.dataType, ArrayType):
            condition = F.size(column) == 0

        else:
            continue

        expressions.append(
            F.count(F.when(condition, 1)).alias(field.name)
        )

    return df.select(*expressions)


print("Reviews empty values:")
profile_empty_values(reviews).show(vertical=True)

print("Products empty values:")
profile_empty_values(products).show(vertical=True)

# Count exact duplicate records
def count_duplicates(df):
    return df.count() - df.distinct().count()


print("Reviews exact duplicates:", count_duplicates(reviews))
print("Products exact duplicates:", count_duplicates(products))

# Detect duplicate product identifiers
product_duplicates = (
    products.groupBy("parent_asin")
    .count()
    .filter(F.col("count") > 1)
)

print("Duplicate product keys:", product_duplicates.count())

product_duplicates.show(10, truncate=False)

spark.stop()