"""All or nothing: a transaction from Python."""

import psycopg

from fde_lab import config

INSERT = "INSERT INTO app.orders (customer_id, store_id, amount) VALUES (%s, %s, %s)"


def count_orders() -> int:
    with psycopg.connect(config.DATABASE_URL) as conn:
        return conn.execute("SELECT count(*) FROM app.orders").fetchone()[0]


print("orders before:", count_orders())
try:
    with psycopg.connect(config.DATABASE_URL) as conn:  # commits only if the block succeeds
        conn.execute(INSERT, ("C001", "FC-01", 120))
        print("first insert OK")
        conn.execute(INSERT, ("C001", "FC-01", -5))  # breaks CHECK (amount >= 0)
except psycopg.errors.CheckViolation as err:
    print("failed:", err.diag.message_primary)
print("orders after: ", count_orders())
