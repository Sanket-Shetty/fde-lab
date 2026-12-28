select
    store_id,
    store_city,
    opened_on
from {{ ref('stg_app__stores') }}
