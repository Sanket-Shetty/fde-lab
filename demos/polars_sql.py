"""The same query with polars."""

import polars as pl
from sqlalchemy import create_engine

from fde_lab import config

engine = create_engine(config.SQLALCHEMY_URL)

df = pl.read_database(
    "SELECT order_id, order_date, store_id, status, amount FROM app.orders",
    connection=engine,
)
for name, dtype in df.schema.items():
    print(f"{name:<11} {dtype}")

delivered = df.filter(pl.col("status") == "delivered")
print(delivered.group_by("store_id").agg(pl.col("amount").sum()).sort("store_id"))
