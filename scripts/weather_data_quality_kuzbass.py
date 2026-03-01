import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'host.docker.internal'),
    "port": os.getenv('POSTGRES_PORT', '5437'),
    "database": os.getenv('POSTGRES_DB', 'postgres'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD', '123')
}

def check_nulls():
    conn = psycopg2.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        cur.execute("""
            SELECT COUNT(*) FROM dds.fact_weather
            WHERE temperature IS NULL OR humidity IS NULL OR wind_speed IS NULL
        """)
        null_count = cur.fetchone()[0]
        if null_count > 0:
            cur.execute("""
                INSERT INTO dds.data_quality_log (check_name, table_name, issue_count)
                VALUES (%s, %s, %s)
            """, ('NULL check', 'dds.fact_weather', null_count))
            conn.commit()
            print(f"Found {null_count} NULL records")
    conn.close()

def check_duplicates():
    conn = psycopg2.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        # Проверка дубликатов по (city_id, dt_utc)
        cur.execute("""
            SELECT COUNT(*) - COUNT(DISTINCT (city_id, dt_utc))
            FROM dds.fact_weather
        """)
        dup_count = cur.fetchone()[0]
        if dup_count > 0:
            cur.execute("""
                INSERT INTO dds.data_quality_log (check_name, table_name, issue_count)
                VALUES (%s, %s, %s)
            """, ('Duplicate check', 'dds.fact_weather', dup_count))
            conn.commit()
            print(f"Found {dup_count} duplicate records")
    conn.close()

if __name__ == "__main__":
    check_nulls()
    check_duplicates()