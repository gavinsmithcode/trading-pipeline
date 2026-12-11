-- Windows count trading days, not calendar days.
-- An average is null until the window is full, so early rows don't mislead.
with prices as (
    select * from {{ ref('stg_stock_prices') }}
),

windows as (
    select
        trade_date,
        symbol,
        close_price,
        avg(close_price) over (partition by symbol order by trade_date
                               rows between 6 preceding and current row)  as avg_7d,
        count(*)         over (partition by symbol order by trade_date
                               rows between 6 preceding and current row)  as days_7d,
        avg(close_price) over (partition by symbol order by trade_date
                               rows between 29 preceding and current row) as avg_30d,
        count(*)         over (partition by symbol order by trade_date
                               rows between 29 preceding and current row) as days_30d
    from prices
)

select
    symbol || '|' || to_varchar(trade_date)                    as price_id,
    trade_date,
    symbol,
    close_price,
    case when days_7d = 7   then round(avg_7d, 4)  end         as ma_7d,
    case when days_30d = 30 then round(avg_30d, 4) end         as ma_30d,
    case
        when days_30d < 30 then null
        when avg_7d > avg_30d then 'above'
        else 'below'
    end                                                        as short_vs_long_trend
from windows
