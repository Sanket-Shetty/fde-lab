from datetime import date

from pydantic import BaseModel, ValidationError


class Order(BaseModel):
    order_id: int
    order_date: date
    city: str
    amount: float | None = None


o = Order(order_id="1001", order_date="2026-11-01", city="Mumbai", amount="215.00")
print(o)
print(type(o.order_id).__name__, type(o.order_date).__name__, o.amount)

try:
    Order(order_id="abc", order_date="2026-13-01", city="Pune")
except ValidationError as err:
    print(err)
