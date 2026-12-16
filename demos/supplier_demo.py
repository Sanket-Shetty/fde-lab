from pathlib import Path
from zoneinfo import ZoneInfo

from fde_lab.models import SupplierFile

raw = Path("data/freshcart_raw/supplier/deliveries_2026-11-03.json").read_text()
sf = SupplierFile.model_validate_json(raw)
print(sf.supplier, len(sf.deliveries), sf.generated_at.tzinfo)

ist = ZoneInfo("Asia/Kolkata")
for d in sf.deliveries:
    total = sum(item.value for item in d.items)
    local = d.delivered_at.astimezone(ist)
    print(d.delivery_id, d.store_id, local.strftime("%d %b %H:%M"), len(d.items), total)

first = sf.deliveries[0].items[0]
print(type(first).__name__, first.sku, first.value)
