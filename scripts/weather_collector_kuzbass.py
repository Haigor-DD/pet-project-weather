import requests
import psycopg2
import time
import os
from datetime import datetime, timezone

# Загрузка переменных окружения (если используется .env)
from dotenv import load_dotenv
load_dotenv()

API_KEY = os.getenv('OPENWEATHER_API_KEY', '991dc878b3e9ef3d16a6d1fe1ff435c3')

# Список городов (должен совпадать с dds.dim_city)
CITIES = [
    "Kemerovo",
    "Novokuznetsk",
    "Mezhdurechensk",
    "Prokopyevsk",
    "Leninsk-Kuznetsky",
    "Kiselyovsk",
    "Yurga",
    "Belovo",
    "Anzhero-Sudzhensk",
    "Tashtagol",
    "Osinniki",
    "Myski",
    "Topki",
    "Polysayevo",
    "Kaltan",
    "Mariinsk",
    "Tayga"
]

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'host.docker.internal'),
    "port": os.getenv('POSTGRES_PORT', '5437'),
    "database": os.getenv('POSTGRES_DB', 'postgres'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD', '123')
}

def get_weather_data(city):
    """Получает данные о погоде для одного города"""
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    try:
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            data = r.json()
            return {
                "city": city,
                "dt_utc": datetime.fromtimestamp(data["dt"], tz=timezone.utc),
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "wind_speed": data["wind"]["speed"]
            }
        else:
            print(f"Error for {city}: {r.status_code}")
            return None
    except Exception as e:
        print(f"Exception for {city}: {e}")
        return None

def save_to_db(records):
    if not records:
        return
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        for rec in records:
            cur.execute("""
                INSERT INTO weather.weather_raw (city, dt_utc, temperature, humidity, wind_speed)
                VALUES (%s, %s, %s, %s, %s);
            """, (rec["city"], rec["dt_utc"], rec["temperature"], rec["humidity"], rec["wind_speed"]))
        conn.commit()
        cur.close()
        conn.close()
        print(f"Saved {len(records)} records")
    except Exception as e:
        print(f"Database error: {e}")

def main():
    all_data = []
    for city in CITIES:
        print(f"Fetching {city}...")
        data = get_weather_data(city)
        if data:
            all_data.append(data)
        time.sleep(1)  # Пауза между запросами
    if all_data:
        save_to_db(all_data)

if __name__ == "__main__":
    main()