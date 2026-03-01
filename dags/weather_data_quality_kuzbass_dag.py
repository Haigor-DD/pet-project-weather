from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from weather_data_quality_kuzbass import check_nulls, check_duplicates
from dds_for_weather_kuzbass import transfer_to_dds

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2026, 3, 1),
    'email_on_failure': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'kuzbass_weather_dds_quality',
    default_args=default_args,
    description='Data quality checks and transfer to DDS (every 3 hours)',
    schedule_interval='*/3 * * * *',
    catchup=False
)

check_nulls_task = PythonOperator(
    task_id='check_nulls',
    python_callable=check_nulls,
    dag=dag
)

check_duplicates_task = PythonOperator(
    task_id='check_duplicates',
    python_callable=check_duplicates,
    dag=dag
)

transfer_task = PythonOperator(
    task_id='transfer_to_dds',
    python_callable=transfer_to_dds,
    dag=dag
)

# Запускаем проверки параллельно, затем перенос
[check_nulls_task, check_duplicates_task] >> transfer_task