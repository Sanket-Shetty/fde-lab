SELECT reason, count(*) AS orders, sum(difference) AS inr
FROM analytics.recon_orders GROUP BY reason ORDER BY abs(sum(difference)) DESC;
