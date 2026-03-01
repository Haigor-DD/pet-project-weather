
-- Создание схем
CREATE SCHEMA IF NOT EXISTS weather;
CREATE SCHEMA IF NOT EXISTS dds;

-- Таблица сырых данных (текущая погода)
CREATE TABLE IF NOT EXISTS weather.weather_raw (
    weather_id SERIAL PRIMARY KEY,
    city VARCHAR(50),
    dt_utc TIMESTAMP,
    temperature FLOAT4,
    humidity INT,
    wind_speed FLOAT4,
    created_at TIMESTAMP DEFAULT NOW()
);

-- НОВАЯ ТАБЛИЦА для исторических данных (2020-2024)
CREATE TABLE IF NOT EXISTS weather.weather_historical (
    weather_id SERIAL PRIMARY KEY,
    city VARCHAR(50),
    dt_utc TIMESTAMP,
    temperature FLOAT4,
    humidity INT,
    wind_speed FLOAT4,
    pressure INT,                -- дополнительное поле
    weather_main VARCHAR(50),     -- описание погоды (ясно, облачно и т.д.)
    source_request_date DATE,     -- дата, когда делали запрос (для отслеживания)
    created_at TIMESTAMP DEFAULT NOW()
);

-- Индекс для быстрого поиска по периоду
CREATE INDEX idx_historical_city_dt ON weather.weather_historical (city, dt_utc);

-- Справочник городов
CREATE TABLE IF NOT EXISTS dds.dim_city (
    city_id SERIAL PRIMARY KEY,
    city_name VARCHAR(50) UNIQUE
);

-- Таблица фактов (очищенные данные для текущей погоды)
CREATE TABLE IF NOT EXISTS dds.fact_weather (
    fact_id SERIAL PRIMARY KEY,
    city_id INT REFERENCES dds.dim_city(city_id),
    dt_utc TIMESTAMP,
    temperature FLOAT4,
    humidity INT,
    wind_speed FLOAT4,
    UNIQUE (city_id, dt_utc)
);

-- Таблица фактов для исторических данных (можно объединить, но для простоты создадим отдельную)
CREATE TABLE IF NOT EXISTS dds.fact_weather_historical (
    fact_id SERIAL PRIMARY KEY,
    city_id INT REFERENCES dds.dim_city(city_id),
    dt_utc TIMESTAMP,
    temperature FLOAT4,
    humidity INT,
    wind_speed FLOAT4,
    pressure INT,
    weather_main VARCHAR(50),
    UNIQUE (city_id, dt_utc)
);

-- Таблица логов качества данных
CREATE TABLE IF NOT EXISTS dds.data_quality_log (
    log_id SERIAL PRIMARY KEY,
    check_name VARCHAR(50),
    table_name VARCHAR(50),
    issue_count INT,
    check_time TIMESTAMP DEFAULT NOW()
);