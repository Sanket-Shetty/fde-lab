-- Current version of each customer, from the snapshot.
select
    customer_id,
    name as customer_name,
    lower(email) as email,
    city as customer_city,
    dbt_valid_from as current_since
from {{ ref('customers_snapshot') }}
where dbt_valid_to is null
