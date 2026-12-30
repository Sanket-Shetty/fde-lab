-- Every voucher with its order: from a fix, from the reference, or found by its details.
with found as (
    select s.voucher_no, min(o.order_id) as order_id
    from {{ ref('stg_finance__sales') }} as s
    inner join {{ ref('finance_customer_map') }} as m on s.account_no = m.account_no
    inner join {{ ref('fct_orders') }} as o
        on m.customer_id = o.customer_id
        and s.store_id = o.store_id
        and s.posted_day = o.order_date
        and abs(s.gross_inr - o.amount_inr) <= 1
    where s.order_id is null
    group by s.voucher_no
    having count(*) = 1  -- two possible orders? then don't guess
)
select
    s.*,
    coalesce(x.order_id, s.order_id, f.order_id) as matched_order_id,
    case
        when x.order_id is not null then 'fixed by a person'
        when s.order_id is not null then 'order number'
        when f.order_id is not null then 'customer, store, day, amount'
        else 'no order'
    end as matched_by
from {{ ref('stg_finance__sales') }} as s
left join {{ ref('finance_order_fixes') }} as x on s.voucher_no = x.voucher_no
left join found as f on s.voucher_no = f.voucher_no
