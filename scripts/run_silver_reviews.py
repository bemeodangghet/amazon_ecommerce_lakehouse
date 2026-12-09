import argparse

from src.core.spark_session import create_spark_session
from src.silver.reviews.pipeline import run_silver_reviews_pipeline


def main():
    parser = argparse.ArgumentParser(
        description="Run Silver Reviews Pipeline"
    )

    parser.add_argument(
        "--category",
        required=True,
        choices=["all_beauty", "video_games"],
    )

    parser.add_argument(
        "--lakehouse-path",
        default="/home/cvaxp/data/amazon_lakehouse",
    )

    args = parser.parse_args()

    category_files = {
        "all_beauty": "All_Beauty.jsonl",
        "video_games": "Video_Games.jsonl",
    }

    bronze_path = (
        f"{args.lakehouse_path}/bronze/reviews/"
        f"{args.category}/{category_files[args.category]}"
    )

    silver_path = f"{args.lakehouse_path}/silver/reviews"

    spark = create_spark_session("SilverReviewsPipeline")

    try:
        run_silver_reviews_pipeline(
            spark=spark,
            bronze_path=bronze_path,
            silver_path=silver_path,
            source_category=args.category,
        )
    finally:
        spark.stop()


if __name__ == "__main__":
    main()