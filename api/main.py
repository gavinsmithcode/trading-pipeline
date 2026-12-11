"""A small read-only API over the moving-averages mart."""
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from snowflake.connector import DictCursor

# Reuse the same connection helper as the extract scripts
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'extract'))
from snowflake_conn import get_connection  # noqa: E402

ALLOWED_SYMBOLS = {'SPY', 'AAPL', 'TLT'}

app = FastAPI(title='Market data API')
app.add_middleware(
    CORSMiddleware,
    allow_origins=['http://localhost:5173'],  # the Vite dev server
    allow_methods=['GET'],
)

SQL = '''
SELECT trade_date, close_price, ma_7d, ma_30d
FROM MARKET_DB.ANALYTICS.FCT_MOVING_AVERAGES
WHERE symbol = %s
ORDER BY trade_date DESC
LIMIT %s
'''


def to_float(value):
    return None if value is None else float(value)


@app.get('/prices/{symbol}')
def prices(symbol: str, days: int = 90):
    symbol = symbol.upper()
    if symbol not in ALLOWED_SYMBOLS:
        raise HTTPException(status_code=404, detail=f'Unknown symbol {symbol}')
    with get_connection() as conn, conn.cursor(DictCursor) as cur:
        cur.execute(SQL, (symbol, days))
        rows = cur.fetchall()
    # Snowflake returns upper-case column names; oldest first suits a chart
    return [
        {
            'date': row['TRADE_DATE'].isoformat(),
            'close': to_float(row['CLOSE_PRICE']),
            'ma_7d': to_float(row['MA_7D']),
            'ma_30d': to_float(row['MA_30D']),
        }
        for row in reversed(rows)
    ]