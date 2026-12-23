"""The fix: a parameterised query. The value travels separately from the SQL."""

import sys

import psycopg

from fde_lab import config

customer_id = sys.argv[1]

with psycopg.connect(config.DATABASE_URL) as conn:
    rows = conn.execute(
        "SELECT customer_id, email FROM app.customers WHERE customer_id = %s",
        (customer_id,),  # a tuple, even for one value
    ).fetchall()
    print(len(rows), "row(s)", rows[:2])
