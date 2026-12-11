-- One clean row per date and currency pair.
-- QUALIFY keeps only the most recent load if a row ever arrives twice.
select
    rate_date,
    base_currency,
    quote_currency,
    base_currency || quote_currency as currency_pair,
    rate::number(18, 6)             as rate,
    loaded_at
from {{ source('raw', 'fx_rates') }}
qualify row_number() over (
    partition by rate_date, base_currency, quote_currency
    order by loaded_at desc
) = 1