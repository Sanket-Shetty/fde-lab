import csv
from pathlib import Path

path = Path("data/freshcart_raw/orders/orders_2026-11-04.csv")
line = path.read_text().splitlines()[1]
print(line.split(","))
with path.open(newline="") as f:
    rows = list(csv.DictReader(f))
print(rows[0])
print(len(rows), "rows")
