-- From our number to theirs, biggest step first.
SELECT line, orders, inr FROM analytics.recon_bridge ORDER BY step, abs(inr) DESC;
