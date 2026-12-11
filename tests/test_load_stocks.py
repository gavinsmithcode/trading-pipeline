from datetime import datetime

from load_stocks import parse_daily


def test_parse_daily_converts_types():
    payload = {'Time Series (Daily)': {'2026-12-01': {
        '1. open': '600.10', '2. high': '605.00', '3. low': '598.50',
        '4. close': '603.25', '5. volume': '41000000',
    }}}
    rows = parse_daily('SPY', payload, datetime(2026, 12, 2))
    assert rows == [('2026-12-01', 'SPY', 600.10, 605.00, 598.50, 603.25, 41000000, datetime(2026, 12, 2))]