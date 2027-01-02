{% set statuses = ['delivered', 'pending', 'cancelled', 'returned'] %}

select
    order_date,
    store_city,
    count(*) as orders,
    {% for status in statuses %}
    count(*) filter (where order_status = '{{ status }}') as {{ status }}_orders,
    {% endfor %}
    {{ rupees("sum(amount_inr) filter (where order_status in ('delivered', 'pending'))") }} as revenue_inr
from {{ ref('fct_orders') }}
group by order_date, store_city
