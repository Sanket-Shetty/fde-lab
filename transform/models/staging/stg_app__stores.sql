select
    store_id,
    city as store_city,
    opened_on
from {{ source('app', 'stores') }}
