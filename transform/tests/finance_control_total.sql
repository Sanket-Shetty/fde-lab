-- The vouchers we loaded must add up to the TOTAL line in finance's own file.
{{ config(tags=['monthly']) }}
with ours as (
    select sum(net_inr) as net, sum(gross_inr) as gross from {{ ref('stg_finance__sales') }}
),
theirs as (
    select replace(net, ',', '')::numeric as net, replace(gross, ',', '')::numeric as gross
    from {{ source('finance', 'finance_sales') }}
    where voucher_no = 'TOTAL'
)
select ours.*, theirs.net as their_net, theirs.gross as their_gross
from ours cross join theirs
where ours.net <> theirs.net or ours.gross <> theirs.gross
