select
    customer_id,
    name as customer_name,
    lower(email) as email,
    city as customer_city,
    signup_date
from {{ source('app', 'customers') }}
