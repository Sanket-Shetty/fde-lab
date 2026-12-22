"""Schema evolution: read an old (v1) Avro file with a newer (v2) schema."""
from fastavro import parse_schema, reader

v2 = parse_schema({
    "type": "record", "name": "DeliveryLine", "namespace": "freshcart.supplier",
    "fields": [
        {"name": "delivery_id", "type": "string"},
        {"name": "sku", "type": "string"},
        {"name": "qty", "type": "int"},
        {"name": "batch_no", "type": ["null", "string"], "default": None},  # new in v2
    ],  # store_id and unit_price dropped in v2
})

with open("data/clean/delivery_lines.avro", "rb") as f:
    for rec in list(reader(f, reader_schema=v2))[:2]:
        print(rec)
