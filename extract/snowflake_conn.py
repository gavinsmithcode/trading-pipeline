"""Shared Snowflake connection used by every extract script."""
import os

import snowflake.connector
from dotenv import load_dotenv

# Reads .env when running locally. In Docker the variables already exist.
load_dotenv()


def get_connection():
    return snowflake.connector.connect(
        account=os.environ['SNOWFLAKE_ACCOUNT'],
        user=os.environ['SNOWFLAKE_USER'],
        private_key_file=os.environ['SNOWFLAKE_PRIVATE_KEY_PATH'],
        role='PIPELINE_ROLE',
        warehouse='PIPELINE_WH',
        database='MARKET_DB',
        schema='RAW',
    )