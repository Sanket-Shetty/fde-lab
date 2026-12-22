"""Write supplier delivery lines as Avro: a row-based binary format with its schema inside."""
import json
from pathlib import Path

from fastavro import parse_schema, reader, writer

schema = parse_schema({
    "type": "record", "name": "DeliveryLine", "namespace": "freshcart.supplier",
    "fields": [
        {"name": "delivery_id", "type": "string"},
        {"name": "store_id", "type": "string"},
        {"name": "sku", "type": "string"},
        {"name": "qty", "type": "int"},
        {"name": "unit_price", "type": "double"},
    ],
})

raw = json.loads(Path("data/freshcart_raw/supplier/deliveries_2026-11-03.json").read_text())
lines = [
    {"delivery_id": d["delivery_id"], "store_id": d["store_id"], **item}
    for d in raw["deliveries"] for item in d["items"]
]
out = Path("data/clean/delivery_lines.avro")
with out.open("wb") as f:
    writer(f, schema, lines)
print(f"wrote {len(lines)} records, {out.stat().st_size} bytes")

with out.open("rb") as f:  # the reader needs no schema from us: it's in the file
    for rec in reader(f):
        print(rec)
