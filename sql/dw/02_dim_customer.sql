-- dim_customer: SCD Type 2 (keeps history of city changes). First load only.
-- Run: psql -d freshcart -f sql/dw/02_dim_customer.sql
DROP TABLE IF EXISTS dw.dim_customer CASCADE;
CREATE TABLE dw.dim_customer (
    customer_key int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,  -- one per VERSION
    customer_id  text NOT NULL,                                  -- natural key
    name         text NOT NULL,
    email        text,          -- Type 1: corrections overwrite every version
    city         text NOT NULL, -- Type 2: a change creates a new version
    signup_date  date NOT NULL,
    valid_from   date NOT NULL,
    valid_to     date NOT NULL DEFAULT '9999-12-31',
    is_current   boolean NOT NULL DEFAULT true,
    UNIQUE (customer_id, valid_from)
);
INSERT INTO dw.dim_customer (customer_id, name, email, city, signup_date, valid_from)
SELECT customer_id, name, email, city, signup_date, signup_date
FROM app.customers
ORDER BY customer_id;
