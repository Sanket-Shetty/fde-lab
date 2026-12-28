-- One row per day. Change the range with: dbt run --vars '{end_date: 2026-12-31}'
select
    to_char(d, 'YYYYMMDD')::int as date_key,
    d::date as calendar_date,
    to_char(d, 'Dy') as day_name,
    extract(isodow from d) in (6, 7) as is_weekend
from generate_series(
    date '{{ var("start_date", "2026-11-01") }}',
    date '{{ var("end_date", "2026-11-30") }}',
    interval '1 day'
) as d
