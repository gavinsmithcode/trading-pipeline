with prices as (
    select * from {{ ref('stg_stock_prices') }}
),

with_previous as (
    select
        trade_date,
        symbol,
        close_price,
        lag(close_price) over (partition by symbol order by trade_date) as previous_close
    from prices
)

select
    symbol || '|' || to_varchar(trade_date)                          as price_id,
    trade_date,
    symbol,
    close_price,
    previous_close,
    round((close_price / nullif(previous_close, 0) - 1) * 100, 4)   as daily_return_pct
from with_previous