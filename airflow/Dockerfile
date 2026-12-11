FROM apache/airflow:3.4.0

# A separate virtual environment for the pipeline, so dbt's and
# Snowflake's libraries never clash with Airflow's own.
RUN python -m venv /home/airflow/pipeline_venv \
 && /home/airflow/pipeline_venv/bin/pip install --no-cache-dir \
      requests python-dotenv snowflake-connector-python dbt-core dbt-snowflake