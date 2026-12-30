-- Finance's vouchers in our words: our store IDs, order IDs, Indian days and rupees.
with typed as (
    select
        voucher_no,
        type as voucher_type,
        branch,
        account_no,
        currency,
        substring(order_ref from '(\d{4,})\s*$')::bigint as order_id,  -- 'ORD 1005' -> 1005
        to_timestamp(posted_at_utc, 'DD/MM/YYYY HH24:MI')::timestamp at time zone 'UTC' as posted_at,
        replace(net, ',', '')::numeric as net,
        replace(gross, ',', '')::numeric as gross
    from {{ source('finance', 'finance_sales') }}
    where voucher_no <> 'TOTAL'  -- the last line of the file is a sum, not a sale
)
select
    t.voucher_no,
    t.voucher_type,
    t.posted_at,
    (t.posted_at at time zone 'Asia/Kolkata')::date as posted_day,  -- the day in India
    b.store_id,
    t.account_no,
    t.order_id,
    t.currency,
    t.gross as gross_original,
    round(t.net * case when t.currency = 'INR' then 1 else fx.inr_per_unit end, 2) as net_inr,
    round(t.gross * case when t.currency = 'INR' then 1 else fx.inr_per_unit end, 2) as gross_inr
from typed as t
left join {{ ref('finance_branch_map') }} as b on t.branch = b.branch
left join {{ ref('fx_rates') }} as fx
    on t.currency = fx.currency
    and (t.posted_at at time zone 'Asia/Kolkata')::date = fx.rate_date
