-- Every synced order must reach fct_orders. Returns the ones that didn't.
select
    s.order_id,
    s.store_id
from {{ source('app', 'orders') }} as s
left join {{ ref('fct_orders') }} as f on s.order_id = f.order_id
where f.order_id is null
