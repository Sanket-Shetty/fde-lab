-- One row per order. Rename and tidy only: no joins, no business rules.
select
    order_id,
    order_date,
    customer_id,
    store_id,
    status as order_status,
    amount as amount_inr,
    updated_at
from {{ source('app', 'orders') }}
