-- FreshCart app release 2.0 (the app team runs this, not you):
-- orders get an updated_at column that the app sets on every change.
ALTER TABLE app.orders ADD COLUMN updated_at timestamptz;
-- Existing rows: pretend each was last touched at 22:00 IST on its order date.
UPDATE app.orders SET updated_at = (order_date + time '22:00') AT TIME ZONE 'Asia/Kolkata';
ALTER TABLE app.orders
    ALTER COLUMN updated_at SET NOT NULL,
    ALTER COLUMN updated_at SET DEFAULT now();
CREATE INDEX orders_updated_at_idx ON app.orders (updated_at);
