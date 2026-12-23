"""Three ways to insert 20,000 rows: one by one, executemany, COPY."""

import time

import psycopg

from fde_lab import config

rows = [(i, f"C{i % 40 + 1:03d}", i % 500 + 0.5) for i in range(20_000)]


def timed(label: str, conn: psycopg.Connection, load) -> None:
    conn.execute("TRUNCATE t")
    start = time.perf_counter()
    load(conn.cursor())
    secs = time.perf_counter() - start
    n = conn.execute("SELECT count(*) FROM t").fetchone()[0]
    print(f"{label:<12} {n:>6} rows  {secs:6.2f} s  {n / secs:>9,.0f} rows/s")


def one_by_one(cur: psycopg.Cursor) -> None:
    for row in rows:
        cur.execute("INSERT INTO t VALUES (%s, %s, %s)", row)


def many(cur: psycopg.Cursor) -> None:
    cur.executemany("INSERT INTO t VALUES (%s, %s, %s)", rows)


def copy(cur: psycopg.Cursor) -> None:
    with cur.copy("COPY t (order_id, customer_id, amount) FROM STDIN") as cp:
        for row in rows:
            cp.write_row(row)


with psycopg.connect(config.DATABASE_URL) as conn:
    conn.execute("CREATE TEMP TABLE t (order_id int, customer_id text, amount numeric)")
    timed("one by one", conn, one_by_one)
    timed("executemany", conn, many)
    timed("COPY", conn, copy)
