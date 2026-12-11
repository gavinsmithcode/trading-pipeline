"""Extract daily prices from Alpha Vantage and load them into MARKET_DB.RAW.STOCK_PRICES."""
import logging
import os
import time
from datetime import datetime, timezone

import requests

from snowflake_conn import get_connection

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger(__name__)

TICKERS = ['SPY', 'AAPL', 'TLT']
API_URL = 'https://www.alphavantage.co/query'
SECONDS_BETWEEN_CALLS = 15  # stays under 5 requests a minute

CREATE_SQL = '''
CREATE TABLE IF NOT EXISTS RAW.STOCK_PRICES (
    trade_date DATE,
    symbol     STRING,
    open       FLOAT,
    high       FLOAT,
    low        FLOAT,
    close      FLOAT,
    volume     NUMBER,
    loaded_at  TIMESTAMP_NTZ
)
'''


def fetch_daily(symbol: str) -> dict:
    params = {
        'function': 'TIME_SERIES_DAILY',
        'symbol': symbol,
        'outputsize': 'compact',  # latest 100 trading days, the free-tier maximum
        'apikey': os.environ['ALPHAVANTAGE_API_KEY'],
    }
    response = requests.get(API_URL, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()
    # Rate limits and bad keys come back as HTTP 200 with a message, not data
    if 'Time Series (Daily)' not in data:
        raise RuntimeError(f'No price data for {symbol}: {data}')
    return data


def parse_daily(symbol: str, payload: dict, loaded_at: datetime) -> list[tuple]:
    rows = []
    for trade_date, bar in payload['Time Series (Daily)'].items():
        rows.append((
            trade_date,
            symbol,
            float(bar['1. open']),
            float(bar['2. high']),
            float(bar['3. low']),
            float(bar['4. close']),
            int(bar['5. volume']),
            loaded_at,
        ))
    return rows


def load(symbol: str, rows: list[tuple]) -> None:
    """Replace this symbol's rows for the returned date range (idempotent)."""
    first_date = min(row[0] for row in rows)
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(CREATE_SQL)
        cur.execute('BEGIN')
        cur.execute(
            'DELETE FROM RAW.STOCK_PRICES WHERE symbol = %s AND trade_date >= %s',
            (symbol, first_date),
        )
        cur.executemany(
            'INSERT INTO RAW.STOCK_PRICES VALUES (%s, %s, %s, %s, %s, %s, %s, %s)', rows
        )
        cur.execute('COMMIT')


def main() -> None:
    loaded_at = datetime.now(timezone.utc).replace(tzinfo=None)
    for i, symbol in enumerate(TICKERS):
        if i > 0:
            time.sleep(SECONDS_BETWEEN_CALLS)
        rows = parse_daily(symbol, fetch_daily(symbol), loaded_at)
        load(symbol, rows)
        log.info('Loaded %d rows for %s', len(rows), symbol)


if __name__ == '__main__':
    main()