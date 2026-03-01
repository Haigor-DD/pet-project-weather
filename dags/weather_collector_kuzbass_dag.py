from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import os
import importlib.util

# Абсолютный путь к файлу скрипта внутри контейнера
script_path = '/opt/airflow/scripts/weather_collector_kuzbass.py'

# Загружаем модуль из файла
spec = importlib.util.spec_from_file_location('weather_collector_kuzbass', script_path)
weather_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(weather_module)

# Получаем функцию main
collect_main = weather_module.main

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'kuzbass_weather_collector',
    default_args=default_args,
    description='Collect current weather data for Kuzbass cities every hour',
    schedule_interval='@hourly',
    catchup=False
)

collect_task = PythonOperator(
    task_id='collect_weather',
    python_callable=collect_main,
    dag=dag
)