
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
import logging
from pathlib import Path

from etl.extract import run_extract
from etl.transform import transform
from etl.load import run_load

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="twitter_data_pipeline",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,   # manual / trigger; set to '@daily' to run daily
    catchup=False,
    max_active_runs=1,
    tags=["example", "twitter"],
) as dag:

    def _extract(**context):
        # If you want to use Kaggle API programmatic download, set use_kaggle True and pass dataset identifier
        raw_path = run_extract(use_kaggle=False)  # change to True + dataset if you configured Kaggle API
        context['ti'].xcom_push(key="raw_path", value=raw_path)

    def _transform(**context):
        raw_path = context['ti'].xcom_pull(key="raw_path", task_ids="extract_task")
        processed_path = transform(raw_path)
        context['ti'].xcom_push(key="processed_path", value=processed_path)

    def _load(**context):
        processed_path = context['ti'].xcom_pull(key="processed_path", task_ids="transform_task")
        s3_uri = run_load(processed_path)
        context['ti'].xcom_push(key="s3_uri", value=s3_uri)

    extract_task = PythonOperator(
        task_id="extract_task",
        python_callable=_extract,
        provide_context=True,
    )

    transform_task = PythonOperator(
        task_id="transform_task",
        python_callable=_transform,
        provide_context=True,
    )

    load_task = PythonOperator(
        task_id="load_task",
        python_callable=_load,
        provide_context=True,
    )

    extract_task >> transform_task >> load_task
