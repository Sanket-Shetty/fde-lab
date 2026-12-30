-- Look before you load: finance's file as plain text, nothing converted.
CREATE VIEW f AS SELECT * FROM read_csv('data/finance/2026-11/finance_sales_2026-11.csv', all_varchar = true);

SELECT Type, Currency, count(*) AS n, min(Gross) AS example FROM f GROUP BY ALL ORDER BY n DESC;

SELECT Branch, count(*) AS n FROM f GROUP BY ALL ORDER BY n DESC;

-- Every digit becomes 9, so only the shape is left.
SELECT regexp_replace("Order Ref", '[0-9]', '9', 'g') AS shape, count(*) AS n FROM f GROUP BY ALL ORDER BY n DESC;
