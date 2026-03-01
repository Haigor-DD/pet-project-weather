import requests
import psycopg2
import time
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('OPENWEATHER_API_KEY', '991dc878b3e9ef3d16a6d1fe1ff435c3')

CITIES = [
    "Kemerovo", "Novokuznetsk", "Mezhdurechensk", "Prokopyevsk",
    "Leninsk-Kuznetsky", "Kiselyovsk", "Yurga", "Belovo",
    "Anzhero-Sudzhensk", "Tashtagol", "Osinniki", "Myski",
    "Topki", "Polysayevo", "Kaltan", "Mariinsk", "Tayga"
]

DB_CONFIG = {
    "host": os.getenv('POSTGRES_HOST', 'host.docker.internal'),
    "port": os.getenv('POSTGRES_PORT', '5437'),
    "database": os.getenv('POSTGRES_DB', 'postgres'),
    "user": os.getenv('POSTGRES_USER', 'postgres'),
    "password": os.getenv('POSTGRES_PASSWORD', '123')
}

def get_coordinates(city):
    """Получает координаты города через Geocoding API"""
    geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
    try:
        r = requests.get(geo_url, timeout=10)
        if r.status_code == 200 and len(r.json()) > 0:
            data = r.json()[0]
            return data["lat"], data["lon"]
    except Exception as e:
        print(f"Geo error for {city}: {e}")
    return None, None

def get_historical_weather(lat, lon, start_date, end_date):
    """
    Получает исторические данные через History API
    Ограничение: максимум 7 дней за запрос!
    """
    start_unix = int(start_date.timestamp())
    end_unix = int(end_date.timestamp())
    
    url = (f"https://history.openweathermap.org/data/2.5/history/city"
           f"?lat={lat}&lon={lon}&type=hour"
           f"&start={start_unix}&end={end_unix}"
           f"&units=metric&appid={API_KEY}")
    
    try:
        r = requests.get(url, timeout=30)
        if r.status_code == 200:
            return r.json()
        else:
            print(f"History API error: {r.status_code}")
            return None
    except Exception as e:
        print(f"Request exception: {e}")
        return None

def save_historical_to_db(conn, city, data, request_date):
    if not data or 'list' not in data:
        return 0
    
    cur = conn.cursor()
    saved = 0
    
    for hour_data in data['list']:
        dt_utc = datetime.fromtimestamp(hour_data['dt'])
        
        # Проверяем, нет ли уже таких данных (защита от дубликатов)
        cur.execute("""
            SELECT 1 FROM weather.weather_historical 
            WHERE city = %s AND dt_utc = %s
        """, (city, dt_utc))
        
        if cur.fetchone():
            continue
        
        main = hour_data.get('main', {})
        wind = hour_data.get('wind', {})
        weather = hour_data.get('weather', [{}])[0] if hour_data.get('weather') else {}
        
        cur.execute("""
            INSERT INTO weather.weather_historical 
            (city, dt_utc, temperature, humidity, wind_speed, pressure, weather_main, source_request_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            city,
            dt_utc,
            main.get('temp'),
            main.get('humidity'),
            wind.get('speed'),
            main.get('pressure'),
            weather.get('main'),
            request_date
        ))
        saved += 1
    
    conn.commit()
    return saved

def collect_seasonal_data(years, month_start, month_end):
    """Собирает данные за указанные годы и месяцы"""
    conn = psycopg2.connect(**DB_CONFIG)
    total_saved = 0
    request_date = datetime.now().date()
    
    for city in CITIES:
        print(f"\nProcessing {city}...")
        lat, lon = get_coordinates(city)
        if not lat or not lon:
            print(f"  Could not get coordinates for {city}, skipping")
            continue
        
        for year in years:
            print(f"  Year {year}")
            # Начало и конец сезона
            start_season = datetime(year, month_start, 1)
            if month_start == 4:
                end_season = datetime(year, month_end, 30)  # апрель-октябрь
            else:
                end_season = datetime(year, month_end, 31)  # запас
            
            current = start_season
            while current < end_season:
                week_end = min(current + timedelta(days=6), end_season)
                print(f"    Fetching {current.date()} to {week_end.date()}...")
                
                data = get_historical_weather(lat, lon, current, week_end)
                if data:
                    saved = save_historical_to_db(conn, city, data, request_date)
                    total_saved += saved
                    print(f"      Saved {saved} records")
                
                # Пауза между запросами (не превышаем лимиты)
                time.sleep(1.5)
                current = week_end + timedelta(days=1)
    
    conn.close()
    print(f"\nTotal records saved: {total_saved}")

if __name__ == "__main__":
    # Собираем за 2020-2024, апрель-октябрь
    collect_seasonal_data(
        years=[2020, 2021, 2022, 2023, 2024],
        month_start=4,
        month_end=10
    )