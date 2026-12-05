CREATE TABLE IF NOT EXISTS ingestion_log (

    ingestion_id INTEGER PRIMARY KEY, 
    batch_id TEXT NOT NULL, 
    entity TEXT NOT NULL
        CHECK (entity IN ('products', 'reviews')),

    category TEXT NOT NULL, 
    source_file TEXT NOT NULL, 
    source_path TEXT NOT NULL, 
    target_path TEXT NOT NULL, 
    file_size_bytes INTEGER NOT NULL
        CHECK (file_size_bytes >= 0),
    file_checksum TEXT NOT NULL
        CHECK (
            length(file_checksum) = 64
            AND file_checksum NOT GLOB '*[^0-9a-f]*'
        ), -- SHA-256 dạng hexadecimal
    storage_backend TEXT NOT NULL
        CHECK (storage_backend IN ('local', 's3', 'adls')),
    status TEXT NOT NULL
        CHECK (
            status IN ('STARTED', 'SUCCESS', 'SKIPPED', 'FAILED')
        ),
    started_at TEXT NOT NULL, 
    completed_at TEXT, 
    error_message TEXT, 

    -- Kiểm tra tính nhất quán của trạng thái
    CHECK (
        (status = 'STARTED' AND completed_at IS NULL)
        OR
        (status != 'STARTED' AND completed_at IS NOT NULL)
    ),

    -- FAILED bắt buộc phải có thông tin lỗi
    CHECK (
        (status = 'FAILED' AND error_message IS NOT NULL)
        OR
        (status != 'FAILED' AND error_message IS NULL)
    )
) STRICT;

-- Tăng tốc kiểm tra file đã ingest thành công
CREATE INDEX IF NOT EXISTS idx_ingestion_lookup
ON ingestion_log (
    storage_backend,
    target_path,
    file_checksum
)
WHERE status = 'SUCCESS';

-- Tăng tốc truy vấn theo batch
CREATE INDEX IF NOT EXISTS idx_ingestion_batch
ON ingestion_log (batch_id);


-- Tăng tốc tìm các ingestion chưa hoàn thành
CREATE INDEX IF NOT EXISTS idx_ingestion_status
ON ingestion_log (status);