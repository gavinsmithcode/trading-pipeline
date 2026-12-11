"""Daily market data pipeline: extract FX and stocks, then build and test dbt models."""
from datetime import timedelta

import pendulum
from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import DAG

PYTHON = '/home/airflow/pipeline_venv/bin/python'
DBT = '/home/airflow/pipeline_venv/bin/dbt'
DBT_ARGS = (
    '--project-dir /opt/airflow/market_dbt '
    '--profiles-dir /opt/airflow/market_dbt '
    '--target-path /tmp/dbt_target '
    '--log-path /tmp/dbt_logs'
)

default_args = {
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='market_pipeline',
    description='FX and stock prices into Snowflake, modelled with dbt',
    schedule='0 22 * * 1-5',  # 22:00 UK time, Monday to Friday, after US markets close
    start_date=pendulum.datetime(2026, 12, 1, tz='Europe/London'),
    catchup=False,             # don't run for every missed day since start_date
    default_args=default_args,
    tags=['portfolio', 'finance'],
) as dag:
    load_fx = BashOperator(
        task_id='load_fx',
        bash_command=f'cd /opt/airflow/extract && {PYTHON} load_fx.py --days 7',
    )
    load_stocks = BashOperator(
        task_id='load_stocks',
        bash_command=f'cd /opt/airflow/extract && {PYTHON} load_stocks.py',
    )
    dbt_run = BashOperator(task_id='dbt_run', bash_command=f'{DBT} run {DBT_ARGS}')
    dbt_test = BashOperator(task_id='dbt_test', bash_command=f'{DBT} test {DBT_ARGS}')

    # Both extracts run in parallel; dbt waits for both to succeed.
    [load_fx, load_stocks] >> dbt_run >> dbt_test
