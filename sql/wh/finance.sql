-- Finance's monthly export, loaded as it is: every column is text (chapter 17).
-- Run from the repo root: psql -d freshcart_wh -f sql/wh/finance.sql   (safe to re-run)
CREATE SCHEMA IF NOT EXISTS raw;  -- files from others, unchanged
CREATE SCHEMA IF NOT EXISTS ref;  -- maps between systems

CREATE TABLE IF NOT EXISTS raw.finance_sales (
    voucher_no text, type text, posted_at_utc text, branch text, account_no text,
    order_ref text, currency text, net text, gst text, gross text
);
CREATE TABLE IF NOT EXISTS raw.finance_customers (
    account_no text, account_name text, phone text, email text, city text
);
-- Which app customer is behind each finance account? Filled by fde-match.
CREATE TABLE IF NOT EXISTS ref.customer_map (
    account_no  text PRIMARY KEY,
    customer_id text,            -- our best guess, or NULL
    method      text NOT NULL,   -- phone, email, name or none
    score       integer NOT NULL,
    status      text NOT NULL    -- auto, review or no match
);

TRUNCATE raw.finance_sales, raw.finance_customers;
\copy raw.finance_sales FROM 'data/finance/2026-11/finance_sales_2026-11.csv' WITH (FORMAT csv, HEADER)
\copy raw.finance_customers FROM 'data/finance/2026-11/finance_customers.csv' WITH (FORMAT csv, HEADER)
