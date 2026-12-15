import json
from pathlib import Path

data = json.loads(Path("data/freshcart_raw/supplier/deliveries_2026-11-03.json").read_text())
print(type(data), list(data))
print(data["supplier"], len(data["deliveries"]))
first = data["deliveries"][0]
print(first["items"][1]["sku"])

lines = [
    {"delivery_id": d["delivery_id"], "store_id": d["store_id"], **item}
    for d in data["deliveries"]
    for item in d["items"]
]
print(len(lines))
print(lines[0])
print(json.dumps({"rows": len(lines), "ok": True}))
print(json.dumps(lines[0], indent=2))
