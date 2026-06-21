import os
from dotenv import load_dotenv
import requests
import mysql.connector
import json
from datetime import datetime

# Load environment variables
load_dotenv()

APP_ID = os.getenv("APP_ID")
APP_KEY = os.getenv("APP_KEY")

# API endpoint
url = "https://api.adzuna.com/v1/api/jobs/gb/search/1"

params = {
    "app_id": APP_ID,
    "app_key": APP_KEY,
    "results_per_page": 50,
    "what": "data engineer"
}

# -----------------------------
# EXTRACT
# -----------------------------
response = requests.get(url, params=params)

if response.status_code != 200:
    raise Exception(f"API request failed: {response.status_code} - {response.text}")

data = response.json()
jobs = data.get("results", [])

if not jobs:
    print("No jobs returned from API.")
    exit()

# -----------------------------
# CONNECT TO MYSQL
# -----------------------------
conn = mysql.connector.connect(
    host=os.getenv("MYSQL_HOST"),
    user=os.getenv("MYSQL_USER"),
    password=os.getenv("MYSQL_PASSWORD"),
    database=os.getenv("MYSQL_DATABASE")
)

cursor = conn.cursor()

# -----------------------------
# TRANSFORM
# -----------------------------
rows = []

for job in jobs:
    created = job.get("created")

    # Skip invalid records
    if not created:
        continue

    try:
        created_at = datetime.strptime(created, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        continue

    rows.append((
        job.get("id"),
        job.get("title"),
        job.get("company", {}).get("display_name"),
        job.get("location", {}).get("display_name"),
        created_at,
        job.get("salary_min"),
        job.get("salary_max"),
        json.dumps(job)
    ))

# -----------------------------
# LOAD (BRONZE LAYER)
# -----------------------------
try:
    if rows:
        cursor.executemany("""
            INSERT INTO bronze_jobs
            (job_id, title, company, location, created_at,
             salary_min, salary_max, raw_json)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """, rows)

        conn.commit()
        print(f"Inserted {len(rows)} records into bronze_jobs")
    else:
        print("No valid rows to insert.")

except Exception as e:
    conn.rollback()
    print("DB error:", e)

finally:
    cursor.close()
    conn.close()