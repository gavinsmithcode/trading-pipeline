from datetime import datetime

from load_fx import parse_rates

LOADED_AT = datetime(2026, 12, 3)


def test_parse_rates_makes_one_row_per_date_and_currency():
    payload = {
        'base': 'GBP',
        'rates': {
            '2026-12-01': {'USD': 1.27, 'EUR': 1.18},
            '2026-12-02': {'USD': 1.28, 'EUR': 1.19},
        },
    }
    rows = parse_rates(payload, LOADED_AT)
    assert len(rows) == 4
    assert ('2026-12-01', 'GBP', 'USD', 1.27, LOADED_AT) in rows


def test_parse_rates_handles_no_rates():
    assert parse_rates({'base': 'GBP', 'rates': {}}, LOADED_AT) == []