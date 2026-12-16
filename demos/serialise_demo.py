import json

from fde_lab.models import Order

o = Order.model_validate({"order_id": "1004", "order_date": "2026-11-01", "customer_id": "C003",
                          "store_id": "FC-03", "city": "Bangalore", "status": "delivered",
                          "amount": "413.00"})
print(o.model_dump())
print(o.model_dump(mode="json"))
print(o.model_dump_json())
print(o.model_dump(include={"order_id", "city"}))

schema = Order.model_json_schema()
print(list(schema["properties"]))
print(schema["required"])
print(json.dumps(schema["properties"]["store_id"]))
