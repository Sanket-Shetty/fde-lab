"""Crash after the upsert but before COMMIT. What survives?"""

from pathlib import Path

import psycopg

from fde_lab import config
from fde_lab.incremental import extract, get_watermark, load, window

OUT = Path("data/landing/crash_demo/orders.csv")
with psycopg.connect(config.DATABASE_URL) as src, psycopg.connect(config.WAREHOUSE_URL) as wh:
    extract(src, window(get_watermark(wh)), None, OUT)
    read, inserted, updated, newest = load(wh, OUT)
    print(f"read={read} inserted={inserted} updated={updated}, not committed yet...")
    raise SystemExit("power cut! the process dies before COMMIT")
