"""Read FreshCart order CSV exports."""

import csv
import logging
from collections import Counter
from pathlib import Path

log = logging.getLogger(__name__)


def read_orders(folder: Path) -> list[dict]:
    rows = []
    for path in sorted(folder.glob("orders_*.csv")):
        with path.open(newline="") as f:
            batch = list(csv.DictReader(f))
        log.info("read %d rows from %s", len(batch), path.name)
        rows.extend(batch)
    return rows


def count_by(rows: list[dict], column: str) -> Counter:
    return Counter(row[column].strip().lower() for row in rows)


if __name__ == "__main__":
    rows = read_orders(Path("data/freshcart_raw/orders"))
    print(count_by(rows, "status"))
