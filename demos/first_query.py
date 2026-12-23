"""Ask Postgres a question from Python with psycopg."""

import psycopg

from fde_lab import config

with psycopg.connect(config.DATABASE_URL) as conn:
    cur = conn.execute("SELECT count(*), sum(amount) FROM app.orders WHERE status = 'delivered'")
    print(cur.fetchone())

    cur = conn.execute("SELECT order_id, order_date, amount FROM app.orders ORDER BY order_id")
    for row in cur.fetchmany(3):
        print(row)
