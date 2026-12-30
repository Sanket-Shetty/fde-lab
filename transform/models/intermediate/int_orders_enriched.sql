-- Orders with the city of the store that served them.
-- left join: an order must never vanish because its store is missing.
select
    o.*,
    coalesce(s.store_city, 'Unknown') as store_city
from {{ ref('stg_app__orders') }} as o
left join {{ ref('stg_app__stores') }} as s on o.store_id = s.store_id
