-- Daily percentage change per currency pair.
with rates as (
    select * from {{ ref('stg_fx_rates') }}
),

with_previous as (
    select
        rate_date,
        currency_pair,
        rate,
        lag(rate) over (partition by currency_pair order by rate_date) as previous_rate
    from rates
)

select
    currency_pair || '|' || to_varchar(rate_date)            as fx_rate_id,
    rate_date,
    currency_pair,
    rate,
    previous_rate,
    round((rate / nullif(previous_rate, 0) - 1) * 100, 4)   as pct_change
from with_previous