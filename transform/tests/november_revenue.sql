-- November is closed, and finance agreed to this number. If it moves, somebody changed the logic.
with november as (
    select sum(revenue_inr) as revenue_inr
    from {{ ref('mart_store_day') }}
    where order_date between '2026-11-01' and '2026-11-30'
)
select * from november where revenue_inr is distinct from 596401.36
