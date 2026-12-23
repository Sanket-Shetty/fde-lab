"""SQLAlchemy: an engine with a connection pool, and named :parameters."""

import time

from sqlalchemy import create_engine, text

from fde_lab import config

engine = create_engine(config.SQLALCHEMY_URL, pool_size=5, max_overflow=2)

start = time.perf_counter()
for _ in range(200):
    with engine.connect() as conn:  # borrows a pooled connection, returns it at the end
        conn.execute(text("SELECT 1"))
print(f"200 queries through the pool: {time.perf_counter() - start:.2f} s")
print(engine.pool.status())

query = text("""
    SELECT s.city, count(*) AS orders, sum(o.amount) AS revenue
    FROM app.orders o JOIN app.stores s USING (store_id)
    WHERE o.status = :status
    GROUP BY s.city ORDER BY revenue DESC
""")
with engine.connect() as conn:
    for row in conn.execute(query, {"status": "delivered"}):
        print(row.city, row.orders, row.revenue)
