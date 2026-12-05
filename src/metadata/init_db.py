import os
import sqlite3
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Đường dẫn file SQL khởi tạo
SQL_PATH = PROJECT_ROOT / "sql/init/001_ingestion_log.sql"

# Đường dẫn lưu trữ Lakehouse
LAKEHOUSE_PATH = Path(
    os.getenv(
        "LAKEHOUSE_PATH",
        str(Path.home() / "data/amazon_lakehouse")
    )
).expanduser()

# Đường dẫn SQLite database
DB_PATH = LAKEHOUSE_PATH / "bronze/_metadata/ingestion.db"


def init_db() -> None:

    # Tạo thư mục chứa database nếu chưa tồn tại
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Đọc SQL script
    sql_script = SQL_PATH.read_text(encoding="utf-8")

    # Kết nối SQLite, tự tạo database nếu chưa tồn tại
    connection = sqlite3.connect(DB_PATH)

    try:
        # Bật WAL để cải thiện khả năng đọc và ghi đồng thời
        connection.execute("PRAGMA journal_mode = WAL")

        # Thực thi SQL trong một transaction
        connection.executescript(
            "BEGIN;\n" + sql_script + "\nCOMMIT;"
        )

        print(f"Database initialized: {DB_PATH}")

    except Exception:
        connection.rollback()  # Rollback nếu xảy ra lỗi
        raise

    finally:
        connection.close()  # Luôn đóng database connection


if __name__ == "__main__":
    init_db()