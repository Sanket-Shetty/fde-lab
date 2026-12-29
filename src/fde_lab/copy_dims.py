"""Full copy of the small tables: app.stores, app.customers -> stg (warehouse)."""

import logging

import psycopg

from fde_lab import config

log = logging.getLogger(__name__)

TABLES = {
    "stores": "store_id, city, opened_on",
    "customers": "customer_id, name, email, city, signup_date",
}


def copy_table(src: psycopg.Connection, wh: psycopg.Connection, table: str, cols: str) -> int:
    """Empty the warehouse table and refill it. The caller's transaction makes it safe."""
    wh.execute(f"DELETE FROM stg.{table}")
    with (
        src.cursor().copy(f"COPY (SELECT {cols} FROM app.{table}) TO STDOUT") as out,
        wh.cursor().copy(f"COPY stg.{table} ({cols}) FROM STDIN") as into,
    ):
        for chunk in out:
            into.write(chunk)
    row = wh.execute(f"SELECT count(*) FROM stg.{table}").fetchone()
    return row[0] if row else 0


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
        for table, cols in TABLES.items():
            log.info("%s: %d rows copied", table, copy_table(src, wh, table, cols))
