"""Load FreshCart data into Postgres: COPY into a temp table, then upsert. One transaction."""

import csv
import logging
from dataclasses import dataclass
from pathlib import Path

import psycopg
from psycopg import sql

from fde_lab import config

log = logging.getLogger(__name__)

Row = tuple[str | None, ...]


@dataclass(frozen=True)
class Table:
    name: str  # table in the app schema
    path: str  # CSV file under data/
    columns: dict[str, str]  # table column -> CSV column
    key: str  # primary key: used to de-duplicate and to upsert


# Parents first: orders reference customers and stores.
TABLES = [
    Table(
        "stores",
        "freshcart_raw/stores.csv",
        {"store_id": "store_id", "city": "city", "opened_on": "opened"},
        "store_id",
    ),
    Table(
        "customers",
        "freshcart_raw/customers.csv",
        {c: c for c in ["customer_id", "name", "email", "city", "signup_date"]},
        "customer_id",
    ),
    Table(
        "orders",
        "clean/orders_clean.csv",
        {c: c for c in ["order_id", "order_date", "customer_id", "store_id", "status", "amount"]},
        "order_id",
    ),
]


def read_rows(path: Path, columns: dict[str, str]) -> list[Row]:
    """CSV rows as tuples in table-column order. Empty strings become NULL."""
    with path.open(newline="", encoding="utf-8") as f:
        return [tuple(row[c] or None for c in columns.values()) for row in csv.DictReader(f)]


def upsert(conn: psycopg.Connection, table: Table, rows: list[Row]) -> tuple[int, int]:
    """COPY rows into a temp table, then insert new keys and update existing ones."""
    target = sql.Identifier("app", table.name)
    stage = sql.Identifier(f"stage_{table.name}")
    cols = sql.SQL(", ").join(map(sql.Identifier, table.columns))
    key = sql.Identifier(table.key)
    others = [c for c in table.columns if c != table.key]
    updates = sql.SQL(", ").join(
        sql.SQL("{0} = EXCLUDED.{0}").format(sql.Identifier(c)) for c in others
    )

    conn.execute(
        sql.SQL("CREATE TEMP TABLE {} (LIKE {} INCLUDING DEFAULTS) ON COMMIT DROP").format(
            stage, target
        )
    )
    with conn.cursor().copy(sql.SQL("COPY {} ({}) FROM STDIN").format(stage, cols)) as copy:
        for row in rows:
            copy.write_row(row)

    result = conn.execute(
        sql.SQL("""
        INSERT INTO {target} ({cols})
        SELECT DISTINCT ON ({key}) {cols} FROM {stage} ORDER BY {key}
        ON CONFLICT ({key}) DO UPDATE SET {updates}
        RETURNING (xmax = 0) AS inserted
    """).format(target=target, cols=cols, key=key, stage=stage, updates=updates)
    ).fetchall()
    inserted = sum(1 for (new,) in result if new)
    return inserted, len(result) - inserted


def load(url: str, data_dir: Path = Path("data")) -> dict[str, tuple[int, int]]:
    """Load every table in one transaction: all of them, or none."""
    counts = {}
    with psycopg.connect(url) as conn:
        for table in TABLES:
            rows = read_rows(data_dir / table.path, table.columns)
            counts[table.name] = upsert(conn, table, rows)
    return counts


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    for name, (inserted, updated) in load(config.DATABASE_URL).items():
        log.info("%-9s inserted=%-3d updated=%d", name, inserted, updated)
