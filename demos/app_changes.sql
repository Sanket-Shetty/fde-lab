-- Meanwhile, in the app: on 3 Nov 2026 two customers update their profiles.
-- The app database simply overwrites the row; the old values are gone.
UPDATE app.customers SET city = 'Bengaluru' WHERE customer_id = 'C034';     -- moved
UPDATE app.customers SET email = 'user19@mail.com' WHERE customer_id = 'C019';  -- added email
SELECT customer_id, city, email FROM app.customers WHERE customer_id IN ('C019', 'C034');
