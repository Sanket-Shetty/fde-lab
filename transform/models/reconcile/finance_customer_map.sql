-- One row per finance account: the app customer behind it. A person's decision wins.
select
    m.account_no,
    coalesce(d.customer_id, case when m.status = 'auto' then m.customer_id end) as customer_id,
    case when d.account_no is not null then 'person' else m.method end as decided_by
from {{ source('ref', 'customer_map') }} as m
left join {{ ref('finance_customer_decisions') }} as d on m.account_no = d.account_no
