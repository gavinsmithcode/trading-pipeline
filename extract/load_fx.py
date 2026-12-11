"""Extract daily FX rates from Frankfurter and load them into MARKET_DB.RAW.FX_RATES."""
import argparse
import logging
from datetime import date, datetime, timedelta, timezone

import requests

from snowflake_conn import get_connection

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger(__name__)

BASE = 'GBP'
QUOTES = ['USD', 'EUR', 'JPY', 'CHF']
API_URL = 'https://api.frankfurter.dev/v1/{start}..{end}'

CREATE_SQL = '''
CREATE TABLE IF NOT EXISTS RAW.FX_RATES (
    rate_date      DATE,
    base_currency  STRING,
    quote_currency STRING,
    rate           FLOAT,
    loaded_at      TIMESTAMP_NTZ
)
'''


def fetch_rates(start: date, end: date) -> dict:
    """Call the API and return the raw JSON."""
    url = API_URL.format(start=start.isoformat(), end=end.isoformat())
    params = {'base': BASE, 'symbols': ','.join(QUOTES)}
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()  # stop on 4xx or 5xx errors
    return response.json()


def parse_rates(payload: dict, loaded_at: datetime) -> list[tuple]:
    """Flatten {date: {currency: rate}} into one row per date and currency."""
    rows = []
    for rate_date, quotes in payload.get('rates', {}).items():
        for quote_currency, rate in quotes.items():
            rows.append((rate_date, payload['base'], quote_currency, rate, loaded_at))
    return rows


def load(rows: list[tuple], start: date, end: date) -> None:
    """Delete the date window, then insert it again, in one transaction (idempotent)."""
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(CREATE_SQL)
        cur.execute('BEGIN')
        cur.execute(
            'DELETE FROM RAW.FX_RATES WHERE base_currency = %s AND rate_date BETWEEN %s AND %s',
            (BASE, start, end),
        )
        cur.executemany('INSERT INTO RAW.FX_RATES VALUES (%s, %s, %s, %s, %s)', rows)
        cur.execute('COMMIT')


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--days', type=int, default=7, help='How many days back to load')
    args = parser.parse_args()

    end = date.today()
    start = end - timedelta(days=args.days)
    loaded_at = datetime.now(timezone.utc).replace(tzinfo=None)

    rows = parse_rates(fetch_rates(start, end), loaded_at)
    log.info('Fetched %d rows for %s to %s', len(rows), start, end)
    if not rows:
        log.warning('No rows returned, nothing to load')
        return
    load(rows, start, end)
    log.info('Loaded %d rows into RAW.FX_RATES', len(rows))


if __name__ == '__main__':
    main()