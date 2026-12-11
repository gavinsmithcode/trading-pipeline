-- Prices must be positive, and the low can never be above the high.
select *
from {{ ref('stg_stock_prices') }}
where close_price <= 0
   or low_price > high_price
   or close_price not between low_price and high_price