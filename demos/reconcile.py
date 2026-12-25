"""Compare every order between the app (source) and the warehouse."""

import psycopg

from fde_lab import config

QUERY = "SELECT order_id, status, amount FROM {} ORDER BY order_id"
with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
    source = {r[0]: r[1:] for r in src.execute(QUERY.format("app.orders"))}
    warehouse = {r[0]: r[1:] for r in wh.execute(QUERY.format("stg.orders"))}

print("rows: source", len(source), "warehouse", len(warehouse))
print("only in warehouse (deleted at source?):", sorted(warehouse.keys() - source.keys()))
print("only in source (never synced?):", sorted(source.keys() - warehouse.keys()))
for key in sorted(source.keys() & warehouse.keys()):
    if source[key] != warehouse[key]:
        print(f"different: {key} source={source[key][1]} warehouse={warehouse[key][1]}")
