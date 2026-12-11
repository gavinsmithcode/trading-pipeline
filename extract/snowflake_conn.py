"""Shared Snowflake connection used by every extract script."""
import os

import snowflake.connector
from dotenv import load_dotenv

# Reads .env when running locally. In Docker the variables already exist.
load_dotenv()


def get_connection():
    conn = snowflake.connector.connect(
        account=os.environ['SNOWFLAKE_ACCOUNT'],
        user=os.environ['SNOWFLAKE_USER'],
        private_key_file=os.environ['SNOWFLAKE_PRIVATE_KEY_PATH'],
        role='PIPELINE_ROLE',
    )
    # Set the session context explicitly. If the role lacks access,
    # these fail with a clear error instead of a confusing one later.
    cur = conn.cursor()
    cur.execute('USE WAREHOUSE PIPELINE_WH')
    cur.execute('USE DATABASE MARKET_DB')
    cur.execute('USE SCHEMA RAW')
    cur.close()
    return conn