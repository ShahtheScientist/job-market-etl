CREATE DATABASE job_market_etl;
USE job_market_etl;
CREATE TABLE bronze_jobs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    job_id VARCHAR(255),
    title TEXT,
    company TEXT,
    location TEXT,
    created_at DATETIME,
    salary_min FLOAT,
    salary_max FLOAT,
    raw_json JSON
);

SELECT COUNT(*) FROM bronze_jobs;
SELECT
    id,
    title,
    company,
    location,
    created_at,
    salary_min,
    salary_max
FROM bronze_jobs
LIMIT 1000;