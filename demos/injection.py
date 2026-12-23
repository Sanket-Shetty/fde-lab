"""SQL injection: why you never build SQL with f-strings."""

import sys

import psycopg

from fde_lab import config

customer_id = sys.argv[1]  # imagine this came from a web form or an API call

with psycopg.connect(config.DATABASE_URL) as conn:
    # BAD: the input is pasted into the SQL text
    query = f"SELECT customer_id, email FROM app.customers WHERE customer_id = '{customer_id}'"
    print("SQL:", query)
    cur = conn.execute(query)
    rows = cur.fetchall() if cur.description else []
    print(len(rows), "row(s)", rows[:2])
