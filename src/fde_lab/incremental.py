"""Incremental, idempotent sync: app.orders (source) -> stg.orders (warehouse).

Timestamp-based CDC: read rows whose updated_at is past the watermark, land
them raw, upsert them, and move the watermark, all in one transaction.
"""

import argparse
import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

import psycopg

from fde_lab import config

log = logging.getLogger(__name__)

SOURCE = "app.orders"
COLUMNS = ["order_id", "order_date", "customer_id", "store_id", "status", "amount", "updated_at"]
COLS = ", ".join(COLUMNS)
LOOKBACK = timedelta(minutes=5)  # re-read a little: catches slow commits
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)  # "never synced": the first run is a full load


def window(watermark: datetime, since: datetime | None = None) -> datetime:
    """Read rows with updated_at after this. A backfill passes its own start."""
    return since if since is not None else watermark - LOOKBACK


def get_watermark(wh: psycopg.Connection) -> datetime:
    row = wh.execute("SELECT watermark FROM etl.watermarks WHERE source = %s", [SOURCE]).fetchone()
    return row[0] if row else EPOCH


def check_schema(src: psycopg.Connection) -> None:
    """Fail loudly if a column we need is gone; warn about new ones we ignore."""
    found = {
        r[0]
        for r in src.execute(
            "SELECT column_name FROM information_schema.columns"
            " WHERE table_schema = 'app' AND table_name = 'orders'"
        ).fetchall()
    }
    if missing := set(COLUMNS) - found:
        raise RuntimeError(f"schema drift: source lost columns {sorted(missing)}")
    if extra := found - set(COLUMNS) - {"created_at"}:
        log.warning("schema drift: new source columns %s (not synced)", sorted(extra))


def extract(src: psycopg.Connection, since: datetime, until: datetime | None, out: Path) -> None:
    """COPY changed rows from the source into a CSV file, unchanged: the raw layer."""
    out.parent.mkdir(parents=True, exist_ok=True)
    query = f"SELECT {COLS} FROM app.orders WHERE updated_at > %s"
    params: list[datetime] = [since]
    if until is not None:
        query += " AND updated_at <= %s"
        params.append(until)
    with (
        out.open("wb") as f,
        src.cursor().copy(
            f"COPY ({query} ORDER BY updated_at) TO STDOUT WITH (FORMAT csv, HEADER)", params
        ) as copy,
    ):
        for chunk in copy:
            f.write(chunk)


UPSERT = f"""
INSERT INTO stg.orders AS t ({COLS})
SELECT DISTINCT ON (order_id) {COLS} FROM stage ORDER BY order_id, updated_at DESC
ON CONFLICT (order_id) DO UPDATE SET
    order_date = EXCLUDED.order_date, customer_id = EXCLUDED.customer_id,
    store_id = EXCLUDED.store_id, status = EXCLUDED.status, amount = EXCLUDED.amount,
    updated_at = EXCLUDED.updated_at, _synced_at = now()
WHERE t.updated_at <= EXCLUDED.updated_at                -- never go back in time
  AND (t.order_date, t.customer_id, t.store_id, t.status, t.amount, t.updated_at)
      IS DISTINCT FROM (EXCLUDED.order_date, EXCLUDED.customer_id, EXCLUDED.store_id,
                        EXCLUDED.status, EXCLUDED.amount, EXCLUDED.updated_at)
RETURNING (xmax = 0) AS inserted
"""

SAVE_WATERMARK = """
INSERT INTO etl.watermarks (source, watermark, rows_read) VALUES (%s, %s, %s)
ON CONFLICT (source) DO UPDATE SET
    watermark = GREATEST(etl.watermarks.watermark, EXCLUDED.watermark),  -- never backwards
    last_run_at = now(), rows_read = EXCLUDED.rows_read
"""


def load(wh: psycopg.Connection, path: Path) -> tuple[int, int, int, datetime | None]:
    """Stage the CSV, upsert it. Returns (rows read, inserted, updated, newest updated_at)."""
    wh.execute("CREATE TEMP TABLE stage (LIKE stg.orders INCLUDING DEFAULTS) ON COMMIT DROP")
    with (
        path.open("rb") as f,
        wh.cursor().copy(f"COPY stage ({COLS}) FROM STDIN WITH (FORMAT csv, HEADER)") as copy,
    ):
        copy.write(f.read())
    read, newest = wh.execute("SELECT count(*), max(updated_at) FROM stage").fetchone() or (0, None)
    result = wh.execute(UPSERT).fetchall()
    inserted = sum(1 for (new,) in result if new)
    return read, inserted, len(result) - inserted, newest


def sync(since: datetime | None = None, until: datetime | None = None) -> None:
    run_dir = (
        Path(config.LANDING_DIR) / "app_orders" / f"run={datetime.now(UTC):%Y-%m-%dT%H%M%S.%fZ}"
    )  # unique per run
    with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
        check_schema(src)
        old = get_watermark(wh)
        start = window(old, since)
        log.info("watermark %s, reading updated_at > %s", old.isoformat(), start.isoformat())
        extract(src, start, until, run_dir / "orders.csv")
        read, inserted, updated, newest = load(wh, run_dir / "orders.csv")
        wh.execute(SAVE_WATERMARK, [SOURCE, newest or old, read])  # same transaction as the upsert
    log.info(
        "read=%d inserted=%d updated=%d unchanged=%d -> %s",
        read,
        inserted,
        updated,
        read - inserted - updated,
        run_dir,
    )


def main() -> None:
    logging.basicConfig(level=config.LOG_LEVEL, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Sync changed orders into the warehouse.")
    parser.add_argument("--since", type=datetime.fromisoformat, help="backfill from (local time)")
    parser.add_argument("--until", type=datetime.fromisoformat, help="backfill up to")
    args = parser.parse_args()
    since = args.since.astimezone() if args.since else None  # naive = this computer's zone
    until = args.until.astimezone() if args.until else None
    sync(since, until)
