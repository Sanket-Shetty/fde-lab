"""Opening a connection is expensive. Reuse it."""

import time

import psycopg

from fde_lab import config

N = 200

start = time.perf_counter()
for _ in range(N):
    with psycopg.connect(config.DATABASE_URL) as conn:  # new connection every time
        conn.execute("SELECT 1")
print(f"{N} queries, new connection each: {time.perf_counter() - start:.2f} s")

start = time.perf_counter()
with psycopg.connect(config.DATABASE_URL) as conn:  # one connection, reused
    for _ in range(N):
        conn.execute("SELECT 1")
print(f"{N} queries, one connection:      {time.perf_counter() - start:.2f} s")
