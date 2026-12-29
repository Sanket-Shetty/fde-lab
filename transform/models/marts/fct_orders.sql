{{ config(materialized='incremental', unique_key='order_id') }}

select
    order_id,
    to_char(order_date, 'YYYYMMDD')::int as date_key,
    order_date,
    store_id,
    store_city,
    customer_id,
    order_status,
    amount_inr,
    updated_at
from {{ ref('int_orders_enriched') }}
{% if is_incremental() %}
-- Only rows changed since the newest one already in this table (a watermark).
-- coalesce: if this table is empty, max() is NULL and nothing would ever load.
where updated_at > (select coalesce(max(updated_at), '1970-01-01') from {{ this }})
{% endif %}
