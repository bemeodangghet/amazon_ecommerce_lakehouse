from pyspark.sql import SparkSession


def create_spark_session(
    app_name: str = "AmazonEcommerceLakehouse",
) -> SparkSession:
    spark = (
        SparkSession.builder
        .appName(app_name)
        .master("local[4]") #Cho phép 4 task chạy đồng thời trong local mode
        .config("spark.driver.memory", "3g") #Cấu hình bộ nhớ JVM của Driver
        .config("spark.sql.shuffle.partitions", "32") #Số partitions mặc định cho SQL shuffle
        .config("spark.sql.adaptive.enabled", "true") #Cho phép Spark tối ưu execution plan trong runtime (AQE)
        .config("spark.sql.session.timeZone", "UTC") #Chuẩn hóa múi giờ xử lý timestamp
        .getOrCreate() #Tái sử dụng session hiện có hoặc tạo mới
    )

    spark.sparkContext.setLogLevel("WARN")

    return spark