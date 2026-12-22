-- Apply customer changes to dim_customer. Safe to re-run for the same date.
-- Run: psql -d freshcart -v load_date=2026-11-03 -f sql/dw/scd2_customers.sql
BEGIN;

-- Type 1 (email): overwrite every version, no history kept
UPDATE dw.dim_customer AS d
SET email = c.email
FROM app.customers AS c
WHERE d.customer_id = c.customer_id
  AND d.email IS DISTINCT FROM c.email;

-- Type 2 (city): 1) close the current version...
UPDATE dw.dim_customer AS d
SET valid_to = :'load_date', is_current = false
FROM app.customers AS c
WHERE d.customer_id = c.customer_id
  AND d.is_current
  AND d.city <> c.city;

-- ...2) and insert a new current version (also picks up brand-new customers)
INSERT INTO dw.dim_customer (customer_id, name, email, city, signup_date, valid_from)
SELECT c.customer_id, c.name, c.email, c.city, c.signup_date,
       greatest(c.signup_date, :'load_date'::date)
FROM app.customers AS c
WHERE NOT EXISTS (SELECT 1 FROM dw.dim_customer AS d
                  WHERE d.customer_id = c.customer_id AND d.is_current);

COMMIT;
