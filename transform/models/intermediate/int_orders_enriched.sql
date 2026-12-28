-- Orders with the city of the store that served them.
select
    o.*,
    s.store_city
from {{ ref('stg_app__orders') }} as o
inner join {{ ref('stg_app__stores') }} as s on o.store_id = s.store_id
