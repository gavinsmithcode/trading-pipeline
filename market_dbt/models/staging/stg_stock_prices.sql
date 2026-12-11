select
    trade_date,
    upper(symbol)            as symbol,
    open::number(18, 4)      as open_price,
    high::number(18, 4)      as high_price,
    low::number(18, 4)       as low_price,
    close::number(18, 4)     as close_price,
    volume::number(38, 0)    as volume,
    loaded_at
from {{ source('raw', 'stock_prices') }}
qualify row_number() over (
    partition by trade_date, symbol
    order by loaded_at desc
) = 1