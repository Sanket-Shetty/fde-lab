from pydantic import ValidationError

from fde_lab.models import Order

row = {"order_id": "1101", "order_date": "2026-11-04", "customer_id": "C010",
       "store_id": "FC-01", "city": " MUMBAI ", "status": "Delivered", "amount": "1,250.00"}
o = Order.model_validate(row)
print(o)
print(o.status, o.is_revenue)

for change in [{"city": "Chennai"}, {"status": "refunded"}, {"amount": "abc"},
               {"store_id": "FC-02"}, {"store_id": "FC-09"}]:
    try:
        Order.model_validate({**row, **change})
    except ValidationError as err:
        e = err.errors()[0]
        print(change, "->", e["msg"])

try:
    o.amount = 0
except ValidationError as err:
    print(err.errors()[0]["msg"])
