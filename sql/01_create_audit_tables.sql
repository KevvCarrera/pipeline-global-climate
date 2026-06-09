-- 01_create_audit_tables.sql
CREATE DATABASE IF NOT EXISTS climate_dwh;
USE climate_dwh;

-- Tabla para registrar cada ejecución del pipeline
CREATE TABLE IF NOT EXISTS etl_execution_log (
    execution_id INT AUTO_INCREMENT PRIMARY KEY,
    run_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    pipeline_step VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL, -- 'STARTED', 'SUCCESS', 'FAILED'
    rows_processed INT DEFAULT 0,
    error_message TEXT,
    start_time DATETIME NOT NULL,
    end_time DATETIME
);
