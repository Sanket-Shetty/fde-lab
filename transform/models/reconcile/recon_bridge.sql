-- The walk from our number to finance's number, one line per reason.
with lines as (
    select 1 as step, 'Our dashboard' as line, count(*) as orders, sum(app_inr) as inr
    from {{ ref('recon_orders') }}
    where app_inr <> 0
    union all
    select 2, reason, count(*), sum(difference)
    from {{ ref('recon_orders') }}
    where difference <> 0
    group by reason
    union all
    select 3, 'Finance, including GST', count(*), sum(finance_inr)
    from {{ ref('recon_orders') }}
    where finance_inr <> 0
)
select step, line, orders, inr from lines
