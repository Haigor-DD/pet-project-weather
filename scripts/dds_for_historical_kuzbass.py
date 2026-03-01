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

def transfer_historical_to_dds():
    conn = psycopg2.connect(**DB_CONFIG)
    with conn.cursor() as cur:
        # Выбираем все записи из historical, которых ещё нет в fact_historical
        cur.execute("""
            SELECT h.city, h.dt_utc, h.temperature, h.humidity, h.wind_speed, h.pressure, h.weather_main
            FROM weather.weather_historical h
            LEFT JOIN dds.fact_weather_historical f ON f.city_id = (
                SELECT city_id FROM dds.dim_city WHERE city_name = h.city
            ) AND f.dt_utc = h.dt_utc
            WHERE f.fact_id IS NULL
        """)
        rows = cur.fetchall()

        inserted = 0
        for city, dt_utc, temp, hum, wind, pressure, weather_main in rows:
            cur.execute("SELECT city_id FROM dds.dim_city WHERE city_name = %s", (city,))
            city_id_row = cur.fetchone()
            if not city_id_row:
                print(f"City {city} not found in dim_city, skipping")
                continue
            city_id = city_id_row[0]

            cur.execute("""
                INSERT INTO dds.fact_weather_historical (city_id, dt_utc, temperature, humidity, wind_speed, pressure, weather_main)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (city_id, dt_utc) DO NOTHING
            """, (city_id, dt_utc, temp, hum, wind, pressure, weather_main))
            inserted += 1

        conn.commit()
        print(f"Transferred {inserted} historical records to dds.fact_weather_historical")
    conn.close()

if __name__ == "__main__":
    transfer_historical_to_dds()