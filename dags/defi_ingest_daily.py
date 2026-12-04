import logging
import time
from datetime import datetime, timedelta

import clickhouse_connect
from airflow.decorators import dag, task
from airflow.operators.bash import BashOperator

from ingestion.coingecko_adapter import CoinGeckoAdapter
from ingestion.defillama_adapter import DefiLlamaAdapter

logger = logging.getLogger(__name__)

default_args = {
    "owner": "data_engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


@dag(
    dag_id="defi_ingest_daily",
    default_args=default_args,
    schedule_interval="0 3 * * *",
    start_date=datetime(2024, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["defi", "ingestion"],
)
def defi_ingest_pipeline():

    @task
    def extract_tvl_history():
        # Подключаемся к ClickHouse, чтобы взять список слагов
        ch = clickhouse_connect.get_client(
            host="clickhouse", port=8123, username="default", password="clickhouse"
        )
        result = ch.query("SELECT slug FROM dim_protocol LIMIT 100")
        slugs = [row[0] for row in result.result_rows]

        logger.info(f"Начинаем загрузку TVL для {len(slugs)} протоколов")

        adapter = DefiLlamaAdapter(raw_data_dir="/opt/airflow/data/raw")
        for idx, slug in enumerate(slugs):
            try:
                adapter.fetch_tvl_history(slug)
                logger.info(f"[{idx + 1}/{len(slugs)}] OK: {slug}")
            except Exception as e:
                logger.warning(f"[{idx + 1}/{len(slugs)}] FAILED: {slug} - {e}")
            # Пауза 0.3 секунды, чтобы не превысить лимиты API
            time.sleep(0.3)

    @task
    def extract_prices():
        adapter = CoinGeckoAdapter(raw_data_dir="/opt/airflow/data/raw")
        adapter.fetch_prices(
            ["ethereum", "bitcoin"], date=datetime.now().strftime("%Y-%m-%d")
        )
        logger.info("Цены извлечены")

    # Задача загрузки сырых данных в ClickHouse
    load_raw = BashOperator(
        task_id="load_raw_to_clickhouse",
        bash_command="python /opt/airflow/scripts/load_raw_to_clickhouse.py",
    )

    # Задачи dbt
    dbt_run_staging = BashOperator(
        task_id="dbt_run_staging",
        bash_command="cd /opt/airflow/dbt_project && dbt run --select staging --target docker --profiles-dir .",
    )

    dbt_test_staging = BashOperator(
        task_id="dbt_test_staging",
        bash_command="cd /opt/airflow/dbt_project && dbt test --select staging --target docker --profiles-dir .",
    )

    dbt_run_marts = BashOperator(
        task_id="dbt_run_marts",
        bash_command="cd /opt/airflow/dbt_project && dbt run --select marts --target docker --profiles-dir .",
    )

    t2 = extract_tvl_history()
    t3 = extract_prices()

    # Порядок: извлечение TVL -> загрузка в базу -> dbt
    [t2, t3] >> load_raw >> dbt_run_staging >> dbt_test_staging >> dbt_run_marts


defi_dag = defi_ingest_pipeline()
