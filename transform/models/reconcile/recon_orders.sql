-- App and finance side by side, one row per order, each difference with one reason.
{% set in_month = "a.order_date >= '" ~ var('month', '2026-11-01') ~ "'::date and a.order_date < '"
    ~ var('month', '2026-11-01') ~ "'::date + interval '1 month'" %}
with finance as (
    select
        coalesce(matched_order_id::text, voucher_no) as recon_key,
        matched_order_id as order_id,
        count(*) filter (where voucher_type = 'SALE') as sales,
        max(gross_inr) as one_sale,
        sum(gross_inr) as finance_inr
    from {{ ref('int_finance_sales_matched') }}
    group by 1, 2
),

app as (
    select
        a.*,
        {{ in_month }} as in_month,
        case when a.order_status = 'delivered' and {{ in_month }}
            then coalesce(a.amount_inr, 0) else 0 end as app_inr
    from {{ ref('fct_orders') }} as a
)

select
    coalesce(f.recon_key, a.order_id::text) as recon_key,
    a.order_date,
    a.store_id,
    a.order_status,
    coalesce(a.app_inr, 0) as app_inr,
    coalesce(f.finance_inr, 0) as finance_inr,
    coalesce(f.finance_inr, 0) - coalesce(a.app_inr, 0) as difference,
    case
        when f.recon_key is null then 'not posted by finance'
        when f.order_id is null then 'sale outside the app'
        when a.order_id is null then 'order not in the app'
        when not a.in_month then 'another month in India'
        when a.order_status = 'pending' then 'billed, but still pending'
        when a.order_status = 'returned' then 'returned, no credit note'
        when a.amount_inr is null then 'no amount in the app'
        when abs(f.finance_inr - a.app_inr) <= 1 then 'match'  -- paise lost in USD rounding
        when f.sales > 1 and f.finance_inr = f.sales * f.one_sale then 'posted twice'
        else 'amounts differ'
    end as reason
from finance as f
full outer join app as a on f.order_id = a.order_id
where coalesce(f.finance_inr, 0) <> 0 or coalesce(a.app_inr, 0) <> 0
