from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from historical_weather_collector import collect_seasonal_data
from dds_for_historical_kuzbass import transfer_historical_to_dds

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 1),
    'email_on_failure': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=10),
}

dag = DAG(
    'kuzbass_historical_weather_load',
    default_args=default_args,
    description='Load historical weather data for Kuzbass (2020-2024, Apr-Oct)',
    schedule_interval=None,  # только ручной запуск
    catchup=False
)

# Можно разбить по годам для лучшего контроля, но для простоты сделаем одной задачей
collect_task = PythonOperator(
    task_id='collect_historical',
    python_callable=collect_seasonal_data,
    op_kwargs={
        'years': [2020, 2021, 2022, 2023, 2024],
        'month_start': 4,
        'month_end': 10
    },
    dag=dag
)

transfer_task = PythonOperator(
    task_id='transfer_to_dds',
    python_callable=transfer_historical_to_dds,
    dag=dag
)

collect_task >> transfer_task